"""Weapons of A Hundred Lamps: what the inspectors and the circus leave lying about. Like items_a4.py, loaded by gen_items.py."""
import math
import os

import numpy as np
from PIL import Image

from vec import hx, mix, bez, rot_pts, ell_pts, INK, F_COND_B, Layer, ASSETS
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
    tin, paint = hx('#8f9ab0'), hx('#f4f1e6')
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
    it.part(run, paint, sh_off=1.2, li_off=1.0, li=WHITE)
    it.spec(13, 11.4, 3.2, .8, .8)
    return it.done(), (15, 4), (28, 18)          # by its handle


def w_tuna():
    """Brenda. Forty pounds, held by the tail, one eye on whoever is holding her. Be nice."""
    it = Item(84, 42)
    L = it.L
    back, belly, fin, gold = hx('#2f5690'), hx('#dfe8f0'), hx('#24406e'), hx('#f2bc34')
    # the crescent of the tail, behind both hands
    it.part(L.poly(bez((13.6, 20.2), (9, 16), (7.6, 9), (3.4, 4.6)) + bez((3.4, 4.6), (10.4, 7.0), (14.4, 13), (18, 18.6)) + bez((18, 23.4), (14.4, 29), (10.6, 34.6), (3.8, 37.0)) + bez((3.8, 37.0), (7.8, 32), (9.4, 26), (13.6, 21.8))), fin, sh_off=1.2, li_off=.9)
    # second dorsal and anal fin, long and yellow, and the row of finlets
    it.part(L.poly([(40.5, 9.4)] + bez((40.5, 9.4), (36, 6), (32.6, 3.6), (28.6, 3.0)) + bez((28.6, 3.0), (32.4, 7), (33.4, 9.6), (34, 11.6))), gold, sh_off=.9, li_off=.6)
    it.part(L.poly([(41, 32.0)] + bez((41, 32.0), (36, 35.4), (33, 38), (28.4, 39.0)) + bez((28.4, 39.0), (32, 35), (33.4, 32.4), (34, 30.2))), gold, sh_off=.9, li_off=.6)
    for x, y0, y1 in ((20.4, 17.0, 25.0), (24.0, 15.2, 26.8), (27.8, 13.4, 28.6)):
        it.part(L.poly([(x + 2.4, y0 + .8), (x - 1.6, y0 - 2.8), (x - .2, y0 + 1.4)]), gold, sh_off=0, li_off=0)
        it.part(L.poly([(x + 2.4, y1 - .8), (x - 1.6, y1 + 2.8), (x - .2, y1 - 1.4)]), gold, sh_off=0, li_off=0)
    it.part(L.poly([(61, 5.6)] + bez((61, 5.6), (55, .6), (52, .8), (48.6, 1.2)) + bez((48.6, 1.2), (49, 4), (46, 6.4), (43, 8.4))), fin, sh_off=1.0, li_off=.6)
    top = bez((14, 19.0), (28, 12), (42, 4.4), (58, 4.6)) + bez((58, 4.6), (69, 5), (76, 12.4), (80.2, 19.4))
    low = bez((79.2, 22.6), (74, 30), (66, 36.6), (56, 36.6)) + bez((56, 36.6), (42, 36.6), (28, 28.6), (14, 23.0))
    body = it.part(L.poly(top + low), back, sh_off=0, li_off=1.2)
    line = bez((14, 21.6), (30, 20.6), (44, 18.4), (58, 18.8)) + bez((58, 18.8), (68, 19), (74, 21), (80, 21.8))
    under = L.poly(line + low) * body
    it.part(under, belly, contour=False, sh_off=4.2, li_off=0)
    L.fill(L.stroke([(x, y - .7) for x, y in line], 1.7) * body, hx('#6fa3cf'))
    L.fill(L.stroke([(x, y + .9) for x, y in line], .9) * body, WHITE, .85)
    for i in range(6):                                                                         # the light on her side
        L.fill(L.stroke([(33 + i * 5, 25.2 + (i % 2) * 1.6), (35.4 + i * 5, 24.8 + (i % 2) * 1.6)], .7) * under, hx('#9fb4c8'), .8)
    it.spec(52, 8.4, 9, 1.1, .6, -2)
    # gill, fin at her side
    it.line(bez((64.6, 9.6), (60.4, 15), (60.6, 25), (65, 30.6)), 1.2, hx('#1c2c50'))
    it.part(L.poly([(60, 21.4)] + bez((60, 21.4), (52, 19.8), (45, 21.4), (39.4, 26.2)) + bez((39.4, 26.2), (48, 26.6), (55, 26), (59.6, 25.2))), hx('#37649c'), sh_off=1.1, li_off=.8)
    # her opinion
    it.line(bez((79.6, 21.4), (76.6, 22.6), (74, 24.2), (72, 27.0)), 1.3, hx('#1a1a30'))
    it.line(bez((73.4, 28.6), (72, 28.0), (71, 27.2), (70.6, 25.8)), .8, hx('#7f8ea6'))
    it.part(L.circle(70, 15.6, 4.5), hx('#fdf8ea'), sh_off=0, li_off=0, ink=INK)
    L.fill(L.circle(68.0, 15.9, 2.35), hx('#1a1222'))                                             # looks back along her own side
    L.fill(L.circle(67.4, 15.0, .8), WHITE)
    it.line([(65.4, 11.6), (70.0, 10.5), (74.4, 12.6)], 1.8, hx('#1c2c50'))
    # the price is still on her
    it.line(bez((21, 23.6), (22.4, 27), (23.4, 28.4), (25.0, 29.2)), .8, hx('#f0e6cc'))
    it.part(L.poly(rot_pts([(20.2, 29.0), (32.8, 29.0), (32.8, 37.0), (20.2, 37.0)], 7, 26.5, 33)), hx('#fbf0d0'), sh_off=0, li_off=0, ink=INK)
    L.fill(L.text('40', F_COND_B, 8.6, 26.5, 33.1), hx('#b82c2c'))
    big = Layer(88, 48, L.ss)                                                                  # room for the line around her
    big.over(L, 2, 3)
    big.outline(2.0, INK)
    return big.image(), (17, 24), (80, 24)


def w_mail_sack():
    """The sack that was painted for the tunnel (tools/scenery/things), as big as it lies there, so that it does not change when he lifts it."""
    im = Image.open(os.path.join(ASSETS, 'bg2', '_things', 'mail_sack.webp')).convert('RGBA')      # density 4
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS), (25, 32), (44, 28)


WEAPONS = {f.__name__[2:]: f for f in (w_signal_pole, w_hatbox, w_cream_pie, w_sausages, w_bucket_paint, w_tuna, w_mail_sack)}
