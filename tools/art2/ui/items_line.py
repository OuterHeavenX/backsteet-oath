"""Weapons of A Hundred Lamps: what the inspectors and the circus leave lying about. Like items_a4.py, loaded by gen_items.py."""
import math

import numpy as np

from vec import hx, mix, bez, rot_pts, ell_pts, INK, F_COND_B
from gen_items import Item, WHITE


def w_signal_pole():
    """The pole of the signalwoman, as in insp_weapon.png and reed.png (chars/wear_line.py, pole): 55 units, the lamp 3.5 below the tip."""
    it = Item(120, 22)
    L = it.L
    x0, tip, y = 3.0, 113.0, 11.0
    wood, brass, iron = hx('#c08a4e'), hx('#d8a838'), hx('#3a3a54')
    it.part(L.poly([(x0, y - 1.8), (tip - 10, y - 1.6), (tip - 10, y + 1.6), (x0, y + 1.8)]), wood, sh_off=1.0, li_off=.7)
    for x in (18, 46, 71):
        it.line([(x, y + .3), (x + 12, y)], .4, hx('#7a4a2a'), a=.6)
    for x in (x0 + 2.4, tip - 18):
        it.part(L.rect(x - 2.6, y - 2.3, x + 2.6, y + 2.3, r=.4), brass, sh_off=.9, li_off=.7)
    ring = bez((tip, y - 2.4), (tip + 5.4, y - 2.6), (tip + 5.4, y + 2.6), (tip, y + 2.4))
    it.line(ring, 3.0, hx('#1a1826'))
    it.line(ring, 1.4, hx('#8a8cae'))
    it.part(np.clip(L.poly([(tip - 12.8, y - 5.4), (tip - 1.6, y - 5.0), (tip - 1.6, y + 5.4), (tip - 12.8, y + 5.8)]) + L.poly([(tip - 2, y - 6.6), (tip - 2, y + 7), (tip + 2, y + 2.8), (tip + 2, y - 2.6)]), 0, 1), iron, sh_off=1.4)
    it.part(L.circle(tip - 7, y + .4, 4.7), brass, sh_off=1.0)
    it.part(L.circle(tip - 7, y + .4, 3.5), hx('#ff4a38'), sh_off=1.2, li_off=1.0, sh=hx('#a81e3e'), li=hx('#ffb09a'))
    L.fill(L.circle(tip - 8.2, y - .9, 1.0), (255, 250, 238))
    return it.done(), (31, 11), (113, 11)


def w_hatbox():
    it = Item(44, 40)
    L = it.L
    rose, cream = hx('#f0a8b8'), hx('#fff4e4')
    it.line(bez((13, 9), (15, -1), (29, -1), (31, 9)), 2.6, hx('#5a3a44'))
    it.line(bez((13, 9), (15, -1), (29, -1), (31, 9)), 1.2, hx('#f8e8c8'))
    body = np.clip(L.rect(4.6, 14, 39.4, 32) + L.ellipse(22, 32, 17.4, 5), 0, 1)
    it.part(body, rose, sh_off=3.2, li_off=1.2)
    for x in (9.4, 16.6, 27.4, 34.6):
        L.fill(L.rect(x - 1.4, 14, x + 1.4, 38) * body, cream, .75)
    lid = np.clip(L.rect(2.8, 10, 41.2, 16) + L.ellipse(22, 16, 19.2, 4.6) + L.ellipse(22, 10, 19.2, 4.6), 0, 1)
    it.part(lid, mix(rose, hx('#c85a7a'), .35), sh_off=1.6)
    it.part(L.ellipse(22, 9.8, 17.8, 3.8), rose, contour=False, sh_off=0, li_off=.7)
    lab = it.part(L.ellipse(22, 26.6, 7.4, 5.6), cream, sh_off=.8)                                     # whose hat it is, roughly
    hat = np.clip(L.rect(18.8, 22.8, 25.2, 27.8, r=.6) + L.ellipse(22, 28.2, 5.6, 1.2), 0, 1) * lab
    L.fill(hat, hx('#4a3a6a'))
    L.fill(L.rect(18.8, 26, 25.2, 27.2) * lab, hx('#e04a3a'))
    return it.done(), (22, 25), (40, 21)


def w_cream_pie():
    it = Item(40, 32)
    L = it.L
    it.part(L.poly([(3.4, 21), (36.6, 21), (32, 28.6), (8, 28.6)]), hx('#aab4c4'), sh_off=1.6)
    crust = [(3.0 + 34.0 * i / 60, 19.6 - .9 * abs(math.sin(i / 60 * math.pi * 8))) for i in range(61)]
    it.part(L.poly(crust + [(37, 22.6), (3, 22.6)]), hx('#dc9a4c'), sh_off=1.0)
    cream = hx('#fffaf0')
    for x, y, rx, ry in ((20, 17, 14.6, 4.2), (10.4, 15.6, 5.2, 4.0), (29.6, 15.6, 5.2, 4.0), (20, 14.0, 9.6, 5.0), (20.4, 9.2, 6.2, 4.2)):
        it.part(L.ellipse(x, y, rx, ry), cream, contour=y in (17, 15.6, 14.0, 9.2), sh_off=1.6, li_off=0, sh=hx('#cfc4dc'), ink=hx('#8a7a94'))
    it.line(bez((15, 14.6), (20, 17.4), (26.6, 13.4)), .8, hx('#cfc4dc'))
    it.part(L.circle(20.6, 5.2, 3.0), hx('#d8283a'), sh_off=.9, li_off=0)
    L.fill(L.circle(19.6, 4.2, .9), WHITE)
    it.line(bez((21, 2.8), (22, 1.2), (24.6, 1.6)), .8, hx('#5a7a34'))
    return it.done(), (20, 24), (37, 19)


def w_sausages():
    it = Item(80, 22)
    L = it.L
    c = [(9.6, 8.6, 24), (24.2, 13.2, -14), (39.4, 9.0, 16), (54.6, 13.4, -18), (69.6, 9.0, 18)]
    joints = [(2.6, 5.2), (17.0, 12.4), (31.8, 11.0), (47.0, 11.6), (62.0, 11.0), (77.2, 11.8)]
    for x, y in joints:
        it.line([(x - 1.6, y), (x + 1.6, y)], 1.6, hx('#f4e2c0'))
    for i, (x, y, r) in enumerate(c):
        m = L.poly(rot_pts(bez((x - 8.0, y), (x - 7, y - 4.8), (x + 7, y - 4.8), (x + 8.0, y)) + bez((x + 8.0, y), (x + 7, y + 4.4), (x - 7, y + 4.4), (x - 8.0, y)), r, x, y))
        it.part(m, hx('#c8523a') if i % 2 == 0 else hx('#b8442f'), sh_off=1.5, li_off=.8)
        L.fill(L.stroke(rot_pts([(x - 3.6, y - 1.7), (x + 1.8, y - 2.1)], r, x, y), 1.1), hx('#ffc8a0'), .9)
    for x, y in joints[1:-1]:                                                                          # tied with string, as it should be
        it.line([(x - .3, y - 1.8), (x + .3, y + 1.8)], 1.3, hx('#f4e2c0'))
    return it.done(), (6, 7), (77, 11)


def w_bucket_paint():
    """Paint for the wall. It never gets there."""
    it = Item(40, 38)
    L = it.L
    tin, paint = hx('#aeb8c8'), hx('#ff8a2e')
    it.line(bez((5.4, 11), (8, -3.6), (32, -3.6), (34.6, 11)), 2.2, hx('#4a5064'))
    it.line(bez((5.4, 11), (8, -3.6), (32, -3.6), (34.6, 11)), .9, hx('#d8e0ec'))
    body = np.clip(L.poly([(4.4, 11.6), (35.6, 11.6), (32, 32.4), (8, 32.4)]) + L.ellipse(20, 32.4, 12, 2.8), 0, 1)
    it.part(body, tin, sh_off=3.0)
    for y in (17, 27):
        L.fill(L.stroke([(4 + .15 * y, y)] + bez((4 + .15 * y, y), (20, y + 5), (36 - .15 * y, y)), .8) * body, hx('#6a7488'))
    it.part(L.ellipse(20, 11.6, 16, 5.2), mix(tin, WHITE, .3), sh_off=0, li_off=0)
    it.part(L.ellipse(20, 12.2, 13.8, 3.9), paint, contour=False, sh_off=-1.2, li_off=0)
    run = L.poly([(8, 13.8)] + bez((8, 13.8), (7.8, 24), (10, 24.4)) + bez((10, 24.4), (12, 24), (12, 19)) + bez((12, 19), (13, 17.6), (14, 19.6)) + bez((14, 19.6), (14, 30.4), (16.4, 30.4)) + bez((16.4, 30.4), (18.8, 30), (18.6, 20))
                 + bez((18.6, 20), (20, 18.6), (21.4, 20)) + bez((21.4, 20), (21.8, 25), (23.4, 24.8)) + bez((23.4, 24.8), (25.2, 24.4), (25.4, 15.4)) + [(24, 14.4), (16, 15.4)])
    it.part(run, paint, sh_off=1.2, li_off=1.0, li=hx('#ffd08a'))
    it.spec(13, 11.4, 3.2, .8, .8)
    return it.done(), (20, 23), (36, 19)


WEAPONS = {f.__name__[2:]: f for f in (w_signal_pole, w_hatbox, w_cream_pie, w_sausages, w_bucket_paint)}
