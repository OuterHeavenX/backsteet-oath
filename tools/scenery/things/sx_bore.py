"""Nico as the inspectors draw him, for the notice board of the bore (make.py thing sx_bore [names]). 14 x 18 units each.

drawing_1   a potato with a scarf
drawing_2   two ears and a yellow jacket; somebody has asked whether he has two ears
drawing_3   quite good, signed INSP. 14"""
import math

from kit import under as ul
from kit.arch import *
from scn.all import *

INK, RED, YEL, BLU, SKIN = '#2c2a34', '#c8382e', '#f0b82c', '#3a5c9a', '#e8b48a'


@ul.drawn
def sheet(n=1, w=224, h=288):
    p = ul.Pen(w, h, (0, 0, 0, 0))
    p.poly([(6, 10), (w - 8, 5), (w - 4, h - 8), (9, h - 5)], ('#f2e8cc', '#efe2c0', '#f6eed8')[n - 1])
    p.poly([(w - 34, h - 7), (w - 4, h - 38), (w - 28, h - 32)], '#d8c8a0')          # a corner has come up
    if n == 1:
        p.ell(112, 128, 60, 72, '#b88a54')                                            # the potato
        p.line([(112 + 60 * math.cos(t / 8), 128 + 72 * math.sin(t / 8)) for t in range(52)], INK, 6)
        for x, y in ((80, 160), (142, 176), (150, 92), (74, 100)):
            p.ell(x, y, 5, 4, '#7a5430')
        p.ell(94, 116, 7, 9, INK)
        p.ell(130, 114, 7, 9, INK)
        p.arc(112, 132, 24, 17, 25, 155, INK, 6)
        p.line([(56, 172), (90, 190), (134, 190), (168, 170)], RED, 19)                # and the scarf
        p.line([(150, 184), (166, 214), (160, 236)], RED, 17)
        for x in (84, 100, 116, 132):
            p.line([(x, 66), (x + (x - 110) * .5, 42)], INK, 6)
        p.line([(94, 198), (88, 238), (76, 240)], INK, 6)
        p.line([(128, 198), (134, 238), (146, 240)], INK, 6)
        p.text('HIM?', 'PermanentMarker', 32, 112, 262, INK, 110)
    elif n == 2:
        for s in (-1, 1):                                                              # two ears, and no mistake
            p.ell(112 + s * 54, 88, 24, 30, SKIN, INK, 6)
            p.arc(112 + s * 54, 88, 11, 15, 0, 300, INK, 4)
        p.ell(112, 88, 42, 46, SKIN, INK, 6)
        p.poly([(68, 74), (78, 32), (92, 54), (106, 24), (120, 52), (138, 28), (142, 56), (158, 70), (112, 60)], '#4a2c4c')
        p.line([(70, 70), (154, 70)], RED, 10)
        for x in (96, 128):
            p.ell(x, 92, 5, 7, INK)
        p.line([(98, 114), (126, 112)], INK, 5)
        p.poly([(66, 140), (158, 140), (172, 218), (52, 218)], YEL)
        p.line([(66, 140), (158, 140), (172, 218), (52, 218), (66, 140)], INK, 6)
        p.line([(112, 142), (112, 216)], INK, 5)
        for s in (-1, 1):
            p.line([(112 + s * 48, 150), (112 + s * 82, 184)], YEL, 18)
            p.ell(112 + s * 86, 190, 9, 9, SKIN, INK, 4)
            p.line([(112 + s * 22, 220), (112 + s * 24, 250)], BLU, 20)
        p.line([(30, 40), (52, 66)], RED, 5)                                           # somebody has counted
        p.line([(194, 40), (172, 66)], RED, 5)
        p.text('1', 'PermanentMarker', 34, 24, 30, RED)
        p.text('2', 'PermanentMarker', 34, 200, 30, RED)
    else:
        p.poly([(62, 210), (74, 172), (102, 160), (136, 160), (160, 174), (172, 210)], YEL)   # head and shoulders, three quarters
        p.poly([(98, 162), (118, 190), (140, 162), (130, 148), (104, 148)], '#f0ead8')
        p.line([(62, 210), (74, 172), (102, 160), (118, 190), (138, 160), (160, 174), (172, 210)], INK, 4)
        p.poly([(80, 88), (82, 118), (94, 142), (116, 154), (138, 142), (150, 114), (150, 84)], SKIN)
        p.line([(80, 88), (82, 118), (94, 142), (116, 154), (138, 142), (150, 114), (150, 84)], INK, 4)
        p.poly([(82, 124), (94, 143), (116, 155), (106, 130), (92, 100)], '#c88e68')
        p.ell(77, 106, 8, 13, SKIN, INK, 4)
        p.poly([(70, 88), (52, 60), (78, 64), (74, 34), (98, 54), (112, 24), (124, 52), (150, 32), (148, 58), (174, 58), (156, 86), (120, 76)], '#4a2c4c')
        p.line([(80, 74), (98, 58), (106, 40)], '#7a4a78', 4)
        p.line([(124, 60), (140, 46)], '#7a4a78', 4)
        p.line([(74, 86), (114, 80), (156, 84)], RED, 12)
        p.line([(156, 84), (182, 76), (190, 88)], RED, 7)
        for x in (110, 136):
            p.ell(x, 108, 6, 5, '#ffffff', INK, 3)
            p.ell(x + 1, 108, 3, 4, INK)
        p.line([(100, 98), (116, 97)], INK, 5)
        p.line([(130, 96), (146, 98)], INK, 5)
        p.line([(126, 108), (130, 122), (122, 124)], INK, 3)
        p.line([(110, 136), (122, 138), (136, 131)], INK, 4)
        for k in range(6):                                                            # pencil, laid on with patience
            p.line([(66 + k * 7, 206), (78 + k * 7, 180)], '#c08a1c', 2)
        p.text('INSP. 14', 'PermanentMarker', 30, 150, 246, INK, 104)
        p.line([(100, 266), (198, 262)], INK, 3)
    p.ell(112, 13, 8, 8, '#8a2a24')
    p.ell(110, 11, 4, 4, '#e8604c')
    return p.done()


def drawing(n):
    def f(K, i):
        d = D(K.y)
        g = geo.card(sheet(n), X(K.u), Z(K.y - 9, d), X(14), 18 / 26.63, d, rough=.9, glow=.35, name='drawing %d solid sharp' % n)
        return g
    return f


THINGS = {'drawing_%d' % n: dict(fn=drawing(n), room='sx_bore', u=1555, y=214, cell=(-9, 9, -21, 3), cut=True) for n in (1, 2, 3)}
