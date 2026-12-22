"""Act IV: food, papers and keepsakes. Drawn like the icons of gen_icons.py, which loads this file."""
import numpy as np

from gen_icons import (icon, new, fin, steam, plate, bowl, cup, book, paper, jacket, weapon_icon, REG, WHITE, CREAM)
from items_a4 import WEAPONS
from vec import hx, mix, bez, rot_pts, ell_pts, star_pts, F_BUNGEE, F_COND_B, INK

BRASS, ROSE, SKY, NAVY, RED, PURPLE = hx('#e0b04c'), hx('#e88a9c'), hx('#5ab0dc'), hx('#2a4a7a'), hx('#d8402e'), hx('#6a3a9a')
FUR = hx('#98accc')

for _w in WEAPONS:
    REG['w_' + _w] = weapon_icon(_w)


# ------------------------------------------------------------------------------------------------ food
@icon('salt_taffy')
def _():
    it = new()
    L = it.L
    for x, y, r, c in ((10, 21, -24, ROSE), (21.5, 20, 22, hx('#f4e6c8')), (16, 11, 6, hx('#9ad4c0'))):
        for s in (-1, 1):
            it.part(L.poly(rot_pts([(x + s * 4.2, y), (x + s * 9, y - 3.2), (x + s * 8, y), (x + s * 9, y + 3.2)], r, x, y)), mix(c, WHITE, .4))
        it.part(L.poly(rot_pts([(x - 5, y - 3.6), (x + 5, y - 3.6), (x + 5, y + 3.6), (x - 5, y + 3.6)], r, x, y)), c)
        for k in (-2.4, 1.2):
            L.fill(L.stroke(rot_pts([(x + k, y - 3), (x + k + 1.6, y + 3)], r, x, y), .9), mix(c, INK, .28), .8)
    return fin(it)


@icon('lemon_ice')
def _():
    it = new()
    L = it.L
    it.part(L.poly([(8, 15), (24, 15), (20.4, 29), (11.6, 29)]), hx('#f6efe0'))
    for k in range(4):
        L.fill(L.poly([(9 + k * 4, 15), (11 + k * 4, 15), (12.4 + k * 2.4, 29), (11.4 + k * 2.4, 29)]), RED, .85)
    for x, y, r in ((11.4, 12.6, 5), (20.4, 12.6, 5), (16, 8, 5.4)):
        it.part(L.circle(x, y, r), hx('#f8e46a'))
        L.fill(L.circle(x - 1.6, y - 1.8, 1.3), WHITE, .85)
    it.part(L.poly(ell_pts(25, 9, 4.4, 4.4, a0=-60, a1=120)), hx('#f4d43a'))
    L.fill(L.poly(ell_pts(25, 9, 2.9, 2.9, a0=-60, a1=120)), hx('#fdf4b0'))
    return fin(it)


@icon('funnel_cake')
def _():
    it = new()
    L = it.L
    plate(it, 16, 23, 14, 5)
    for p in (bez((5, 20), (8, 8), (26, 9), (27, 20)), bez((6, 21), (13, 27), (22, 27), (27, 20)), bez((8, 16), (16, 22), (24, 12)), bez((7, 21), (16, 11), (25, 22)),
              bez((10, 12), (16, 18), (21, 25))):
        it.part(L.stroke(p, 3), hx('#e0a048'))
    rng = np.random.RandomState(3)
    for _ in range(34):
        x, y = rng.uniform(7, 25), rng.uniform(11, 25)
        L.fill(L.circle(x, y, rng.uniform(.35, .8)), WHITE, .95)
    return fin(it)


@icon('fried_clams')
def _():
    it = new()
    L = it.L
    it.part(L.poly([(4, 16), (28, 16), (25, 28), (7, 28)]), hx('#f4ead2'))
    for k in range(5):
        L.fill(L.poly([(5 + k * 5, 16), (7.4 + k * 5, 16), (8.6 + k * 4, 28), (7 + k * 4, 28)]), SKY, .85)
    for x, y, r in ((8, 14, 20), (24, 14, -20), (13, 11, -14), (20, 10.4, 12), (16.4, 14.4, 0)):
        pts = ell_pts(x, y, 5, 3.8, rot=r)
        it.part(L.poly(pts), hx('#dc9440'))
        L.fill(L.poly(ell_pts(x - .8, y - 1, 2.4, 1.2, rot=r)), hx('#f4c878'), .9)
    it.part(L.poly(ell_pts(27, 20, 4, 3, rot=-30)), hx('#f4d43a'))
    return fin(it)


@icon('strongwoman_stew')
def _():
    it = new()
    L = it.L
    bowl(it, hx('#9a4a24'), bowl_col=hx('#4a5a78'), rim_y=17, depth=10)
    for x, y, c in ((10, 16.4, '#e8903a'), (15, 18, '#d8c070'), (20.6, 16.6, '#7a9a3a'), (23.6, 17.8, '#e8903a')):
        it.part(L.ellipse(x, y, 2, 1.3), hx(c), sh_off=.6, li_off=.4)
    it.part(L.rect(15, 2.4, 17.2, 15.6, r=1), hx('#d4dae4'))                       # the spoon stands up by itself
    it.part(L.ellipse(16.1, 4, 2.6, 3.4), hx('#d4dae4'))
    steam(L, (8, 24), y0=12, h=7)
    return fin(it)


@icon('staff_soup')
def _():
    it = new()
    L = it.L
    bowl(it, hx('#e89a3a'), bowl_col=hx('#f0ece2'), rim_y=17, depth=10, food_hi=hx('#f8c878'))
    L.fill(L.ellipse(19, 17.6, 1.6, .9), hx('#4a8a3a'))
    L.fill(L.ellipse(13, 18.4, 1.2, .7), hx('#4a8a3a'))
    steam(L, (11, 16, 21), y0=12.5, h=8)
    return fin(it)


@icon('night_coffee')
def _():
    it = new()
    L = it.L
    m = L.circle(23, 9, 6)
    it.part(np.clip(m - L.circle(26, 7, 5.4), 0, 1), hx('#f4dc7a'))                # a moon over the cup
    cup(it, 6, 20, 14, 28, hx('#3a4670'), liquid=hx('#3a1e12'))
    L.fill(L.stroke([(9.4, 20), (11, 21.2), (12.6, 20)], .9), hx('#f4dc7a'))       # its eyes are open, barely
    L.fill(L.stroke([(14.4, 20), (16, 21.2), (17.6, 20)], .9), hx('#f4dc7a'))
    steam(L, (10, 15), y0=11, h=7)
    return fin(it)


@icon('wedding_cake')
def _():
    it = new()
    L = it.L
    plate(it, 16, 26.6, 13.6, 3)
    for x0, x1, y0, y1 in ((5, 27, 18, 26), (8.6, 23.4, 11, 18.4), (12, 20, 5.6, 11.4)):
        it.part(L.rect(x0, y0, x1, y1, r=1.2), hx('#fbf4ea'))
        n = int((x1 - x0) / 2.7)
        for k in range(n):
            L.fill(L.circle(x0 + 1.4 + k * (x1 - x0 - 2.8) / max(1, n - 1), y0 + 1.4, 1.1), ROSE)
    it.part(L.poly([(20, 26), (27, 18.6), (27, 26)]), hx('#d8a45c'), contour=False)   # somebody has been at it
    L.fill(L.stroke([(25.6, 9), (22.8, 21)], 1), hx('#c8d0dc'))
    for k in (-1, 0, 1):
        L.fill(L.stroke([(22.6 + k * 1.1, 21), (21.8 + k * 1.1, 24.4)], .6), hx('#c8d0dc'))
    it.part(L.rect(13.6, 1.8, 15.4, 5.6, r=.6), INK, contour=False)                # one figure left on top
    L.fill(L.circle(14.5, 1.8, 1.1), hx('#e8b890'))
    return fin(it)


@icon('beef_ends')
def _():
    it = new()
    L = it.L
    plate(it, 16, 24, 14, 4.6)
    for x, y, r in ((21, 18, 14), (12, 17.4, -10)):
        it.part(L.poly(ell_pts(x, y, 7.6, 5.4, rot=r)), hx('#6a3220'))
        L.fill(L.poly(ell_pts(x + .4, y + .4, 5.8, 3.8, rot=r)), hx('#c0584a'))
        L.fill(L.poly(ell_pts(x + .6, y + .6, 3.2, 1.8, rot=r)), hx('#e08a78'), .9)
    L.fill(L.stroke(bez((6, 23), (14, 26), (26, 23.6)), 1.6), hx('#4a2414'), .8)
    steam(L, (12, 20), y0=10.6, h=6)
    return fin(it)


@icon('one_olive')
def _():
    it = new()
    L = it.L
    plate(it, 16, 21, 14.4, 6.4)
    L.fill(np.clip(L.ellipse(16, 20.4, 11.8, 4.8) - L.ellipse(16, 20.4, 11, 4.2), 0, 1), hx('#d8b050'))
    it.part(L.ellipse(16, 18.4, 3, 2.7), hx('#7a9a3a'))
    L.fill(L.circle(17.4, 17.6, .9), RED)
    L.fill(L.circle(14.8, 17.2, .7), WHITE, .9)
    return fin(it)


# ------------------------------------------------------------------------------------------------ papers
@icon('clearance_order')
def _():
    it = new()
    L = it.L
    paper(it, 6, 3, 26, 28, col=hx('#fbf6ea'), rot=3, lines=False)
    L.fill(L.rect(9, 6, 23, 8.6), hx('#3a3a48'))
    for y in (11.4, 14, 16.6):
        L.fill(L.rect(9, y, 22.4 - (y % 2) * 3, y + .8), hx('#9a94a0'))
    L.fill(L.stroke([(9.4, 24), (12, 22.6), (13.4, 24.4), (17, 22.4)], .8), hx('#2a3a6a'))
    it.part(L.poly(star_pts(20.6, 22.4, 4.6, 3.8, 12)), hx('#b8282e'))
    it.part(L.poly([(18.6, 25.6), (20, 30), (20.8, 27.4), (23, 29.6), (22.8, 25.4)]), hx('#d8404a'))
    return fin(it)


@icon('pier_licence')
def _():
    it = new()
    L = it.L
    paper(it, 4, 5, 28, 27, col=hx('#ecd8a4'), rot=-3, lines=False)
    fr = np.clip(L.rect(6, 7, 26, 25) - L.rect(7, 8, 25, 24), 0, 1)
    L.fill(fr, hx('#8a6a3a'))
    wh = np.clip(L.circle(16, 14.4, 4.6) - L.circle(16, 14.4, 3.7), 0, 1)          # the wheel, engraved
    L.fill(wh, NAVY)
    for k in range(6):
        a = np.pi * k / 6
        L.fill(L.stroke([(16 - 4.2 * np.cos(a), 14.4 - 4.2 * np.sin(a)), (16 + 4.2 * np.cos(a), 14.4 + 4.2 * np.sin(a))], .5), NAVY)
    L.fill(L.text('1928', F_COND_B, 5.4, 12.6, 21.8, anchor='mm'), NAVY)
    it.part(L.circle(22, 21.6, 2.7), RED)
    return fin(it)


@icon('georgie_ticket')
def _():
    it = new()
    L = it.L
    paper(it, 8, 3, 25, 29, col=hx('#f0e2ba'), rot=5, lines=False)
    L.fill(L.text('3', F_BUNGEE, 9, 16.8, 9, anchor='mm'), hx('#3a5a8a'))
    for y in (15, 17.8, 20.6):
        L.fill(L.stroke(rot_pts([(11, y), (20, y)], 5, 16, 16), .7), hx('#8a7a60'))
    L.fill(L.text('15c', F_COND_B, 5.4, 19, 24.6, anchor='mm'), hx('#3a3a48'))
    it.part(L.poly(rot_pts([(6, 17), (27, 17), (27, 22), (6, 22)], -16, 16, 19)), hx('#f0e2ba'), contour=False)
    L.fill(L.text('PAID', F_BUNGEE, 6, 16, 19.4, anchor='mm'), RED, .92)
    return fin(it)


@icon('rook_note')
def _():
    it = new()
    L = it.L
    paper(it, 5, 6, 27, 26, col=hx('#efe8d6'), rot=-7, lines=False)
    L.fill(L.stroke(rot_pts([(16, 6), (16, 26)], -7, 16, 16), .6), hx('#b8ac94'))
    for k, w in enumerate((8, 7, 8)):
        L.fill(L.stroke(rot_pts([(7.4, 10 + k * 3.4), (7.4 + w, 9.6 + k * 3.4)], -7, 16, 16), .8), hx('#5a5a66'), .85)
    ar = rot_pts([(25, 20), (13, 20), (13, 17), (7.6, 21.4), (13, 25.6), (13, 22.6), (25, 22.6)], -7, 16, 18)     # ask what is west
    L.fill(L.poly(ar), hx('#4a4a58'), .9)
    return fin(it)


@icon('fortune_card')
def _():
    it = new()
    L = it.L
    for r, c in ((-16, hx('#d8b46a')), (0, hx('#e8c87a')), (14, hx('#f4e2b0'))):
        it.part(L.poly(rot_pts([(8, 5), (24, 5), (24, 27), (8, 27)], r, 16, 24)), c)
    q = lambda p: rot_pts(p, 14, 16, 24)
    it.part(L.poly(q(ell_pts(16, 14, 4.4, 4))), hx('#a8743e'))                     # the walrus knows
    for s in (-1, 1):
        L.fill(L.poly(q([(16 + s * 1.2, 15.4), (16 + s * 2.4, 15.4), (16 + s * 1.7, 20)])), WHITE)
        L.fill(L.circle(*q([(16 + s * 1.7, 12.6)])[0], .65), INK)
    L.fill(L.stroke(q([(10.4, 23.4), (21.6, 23.4)]), .9), PURPLE)
    return fin(it)


@icon('ink_ribbon')
def _():
    it = new()
    L = it.L
    it.part(L.rect(3, 11, 29, 24, r=5), hx('#3a3a46'))
    for x in (9.4, 22.6):
        it.part(L.circle(x, 17.4, 5), PURPLE)
        L.fill(np.clip(L.circle(x, 17.4, 3.4) - L.circle(x, 17.4, 2.9), 0, 1), mix(PURPLE, WHITE, .35))
        it.part(L.circle(x, 17.4, 1.7), hx('#d4dae4'))
    L.fill(L.stroke(bez((9.4, 12.4), (16, 6.4), (22.6, 12.4)), 1.5), PURPLE)
    L.fill(L.poly(bez((24, 27), (26.4, 24), (28.4, 27.6)) + bez((28.4, 27.6), (26, 31), (24, 27))), PURPLE)
    return fin(it)


@icon('velvet_mail')
def _():
    it = new()
    L = it.L
    for dx, dy, r, c in ((-1.6, -4, -12, '#e6d2ae'), (1.4, -1, 8, '#f0dfc0'), (0, 3, -3, '#faf0da')):
        P = lambda p: rot_pts([(x + dx, y + dy) for x, y in p], r, 16, 16)
        it.part(L.poly(P([(5, 10), (27, 10), (27, 24), (5, 24)])), hx(c))
        L.fill(L.stroke(P([(5, 10), (16, 18), (27, 10)]), .8), hx('#a8906a'))
    it.part(L.poly(rot_pts([(22, 14.6), (26, 14.6), (26, 19), (22, 19)], -3, 16, 16)), hx('#8a3a5a'))
    L.fill(L.stroke(bez((3, 21), (16, 26.6), (29, 19)), 1.3), hx('#6a2a4a'))       # tied with plum wool
    L.fill(L.stroke(bez((14, 24), (10, 29), (13, 30)), 1.1), hx('#6a2a4a'))
    return fin(it)


@icon('organ_roll')
def _():
    it = new()
    L = it.L
    sheet = L.poly([(8, 9), (25, 9), (25, 24), (23, 28), (8, 26)])
    it.part(sheet, hx('#f2e6c4'))
    rng = np.random.RandomState(11)
    for k in range(6):
        for j in range(5):
            if rng.rand() < .62:
                x, y = 9.6 + k * 2.6, 13.4 + j * 2.5
                L.fill(L.rect(x, y, x + 1.1, y + rng.choice([.9, 1.7])) * sheet, hx('#4a3a2a'))
    it.part(L.rect(5, 4.6, 28, 11, r=3), hx('#e8d6a8'))
    for x in (3.4, 27.2):
        it.part(L.rect(x, 3.6, x + 2.6, 12, r=1), hx('#8a4a2a'))
    L.fill(L.stroke(bez((11, 24.6), (15, 23), (21, 25)), .8), PURPLE)
    return fin(it)


@icon('band_photo')
def _():
    it = new()
    L = it.L
    P = lambda p: rot_pts(p, -4, 16, 16)
    it.part(L.poly(P([(3, 6), (29, 6), (29, 26), (3, 26)])), hx('#f4ecda'))
    pic = L.poly(P([(5, 8), (27, 8), (27, 23), (5, 23)]))
    L.lin(pic, hx('#c8a47a'), hx('#7a5a4a'), (0, 8), (0, 23))
    for x, c, h in ((7.6, '#f0e8d8', 9), (11.2, '#f0e8d8', 10), (16, '#e47a92', 11), (20.4, '#f0e8d8', 10), (24, '#f0e8d8', 9.4)):
        L.fill(L.poly(P([(x - 1.9, 23), (x - 1.6, 23 - h + 4), (x + 1.6, 23 - h + 4), (x + 1.9, 23)])) * pic, hx(c))
        hc = P([(x, 23 - h + 2.4)])[0]
        L.fill(L.circle(hc[0], hc[1], 1.55) * pic, hx('#5a3a2a') if x == 16 else hx('#8a6048'))
        L.fill(L.circle(hc[0] + .3, hc[1] + .4, 1.0) * pic, hx('#e0b088'))
    return fin(it)


@icon('photo_strip')
def _():
    it = new()
    L = it.L
    P = lambda p: rot_pts(p, 7, 16, 16)
    it.part(L.poly(P([(10, 1.6), (22, 1.6), (22, 30.4), (10, 30.4)])), hx('#fbf7ee'))
    looks = ((0, 0), (.4, -.3), (-.5, .2), (1.5, .5))
    for k in range(4):
        y0 = 3 + k * 6.8
        cell = L.poly(P([(11.4, y0), (20.6, y0), (20.6, y0 + 5.8), (11.4, y0 + 5.8)]))
        L.lin(cell, hx(('#f0c0a0', '#e8b0b8', '#c8b0d8', '#f0a8a0')[k]), hx('#8a6a8a'), (0, y0), (0, y0 + 6))
        dx, dy = looks[k]
        for x, hair, coat in ((14 + dx, '#241c2c', '#e8b030'), (18.2 - (dx if k == 3 else 0), '#7a3420', '#3a5a9a')):
            c = P([(x, y0 + 2.7 + dy)])[0]
            b = P([(x, y0 + 5.6)])[0]
            L.fill(L.ellipse(b[0], b[1], 2, 1.5) * cell, hx(coat))
            L.fill(L.circle(c[0], c[1], 1.6) * cell, hx(hair))
            L.fill(L.circle(c[0] + (.3 if x < 16 else -.3), c[1] + .4, 1.05) * cell, hx('#e0a880'))
    return fin(it)


# ------------------------------------------------------------------------------------------------ keepsakes and gear
@icon('ride_token')
def _():
    it = new()
    L = it.L
    it.part(L.circle(16, 16, 12.4), BRASS, sh_off=2)
    L.fill(np.clip(L.circle(16, 16, 10.4) - L.circle(16, 16, 9.6), 0, 1), mix(BRASS, INK, .45))
    wh = np.clip(L.circle(16, 14.6, 5.4) - L.circle(16, 14.6, 4.4), 0, 1)
    L.fill(wh, mix(BRASS, INK, .6))
    for k in range(4):
        a = np.pi * k / 4 + .3
        L.fill(L.stroke([(16 - 5 * np.cos(a), 14.6 - 5 * np.sin(a)), (16 + 5 * np.cos(a), 14.6 + 5 * np.sin(a))], .8), mix(BRASS, INK, .6))
    L.fill(L.text('1 RIDE', F_COND_B, 4.8, 16, 22.6, anchor='mm'), mix(BRASS, INK, .7))
    L.fill(L.poly(ell_pts(10.4, 9.4, 3, 1.4, rot=-42)), hx('#fff4c8'), .9)
    return fin(it)


@icon('the_record')
def _():
    it = new()
    L = it.L
    it.part(L.circle(16, 16, 13.2), hx('#26222e'), li=hx('#5a5468'))
    for r in (11.6, 9.8, 8):
        L.fill(np.clip(L.circle(16, 16, r) - L.circle(16, 16, r - .4), 0, 1), hx('#4a4458'), .9)
    for a in (-35, 145):
        L.fill(L.poly(rot_pts([(16, 16), (28, 14), (28, 18)], a, 16, 16)) * L.circle(16, 16, 12.4), hx('#8a84a0'), .45)
    it.part(L.circle(16, 16, 5.6), hx('#f4ead2'))
    for y, w in ((13.8, 2.6), (15, 0), (18.4, 3)):
        if w:
            L.fill(L.stroke(bez((16 - w, y), (16, y - 1), (16 + w, y + .2)), .7), hx('#c03a5a'))
    L.fill(L.circle(16, 16, 1), INK)
    return fin(it)


@icon('walrus_plush')
def _():
    it = new()
    L = it.L
    dark, pale = mix(FUR, INK, .16), mix(FUR, WHITE, .62)
    for s in (-1, 1):                                                              # flippers and feet
        it.part(L.poly(ell_pts(16 + s * 10, 24, 4.6, 2.6, rot=s * 32)), dark)
        it.part(L.poly(ell_pts(16 + s * 4.6, 29, 3.6, 1.7)), dark)
    it.part(L.ellipse(16, 23.6, 8.8, 6.4), FUR, sh_off=1.6)
    it.part(L.poly([(9.4, 20.4), (22.6, 20.4), (18, 25.6), (16, 23.4), (14, 25.6)]), RED)    # red neckerchief
    it.part(L.ellipse(16, 14, 9.6, 8), FUR, sh_off=1.4)
    for s in (-1, 1):
        it.part(L.ellipse(16 + s * 3.7, 17.8, 4.2, 3.2), pale, sh_off=.8)
        L.fill(L.ellipse(16 + s * 5, 12.2, 1.35, 1.6), INK)
        L.fill(L.circle(16 + s * 5 - .45, 11.6, .5), WHITE)
        for kx, ky in ((2.6, 17), (4.6, 16.8), (3.4, 18.8), (5.6, 18.6)):
            L.fill(L.circle(16 + s * kx, ky, .38), hx('#3a4a68'))
    L.fill(L.ellipse(16, 14.7, 1.9, 1.3), INK)
    it.part(L.poly(ell_pts(17, 6.4, 5.4, 4, a0=180, a1=360)), hx('#fbf7ee'))       # white cap, navy band
    it.part(L.poly([(11.2, 5.4), (22.6, 5.4), (23, 7.8), (11, 7.8)]), NAVY)
    return fin(it)


@icon('medal_belt')
def _():
    it = new()
    L = it.L
    for x, c in ((5.4, '#d4dae4'), (10.4, '#e0b04c'), (21.6, '#c87a3a'), (26.6, '#d4dae4')):
        L.fill(L.poly([(x - 1.7, 15), (x + 1.7, 15), (x + 1.2, 21), (x - 1.2, 21)]), SKY if c != '#c87a3a' else ROSE)
        it.part(L.circle(x, 22.8, 2.6), hx(c), sh_off=.7)
    it.part(L.stroke(bez((0.6, 9.6), (10, 14.4), (22, 14.4), (31.4, 9.6)), 6.6), hx('#8a2438'))
    L.fill(L.stroke(bez((1.4, 8), (10, 12.2), (22, 12.2), (30.6, 8)), .6), BRASS)
    L.fill(L.stroke(bez((1.4, 12), (10, 16.6), (22, 16.6), (30.6, 12)), .6), BRASS)
    it.part(L.circle(16, 14, 7.2), BRASS, sh_off=1.6)
    L.fill(L.poly(star_pts(16, 14, 5.2, 2.3, 5)), mix(BRASS, INK, .55))
    return fin(it)


@icon('white_gloves')
def _():
    it = new()
    L = it.L
    for dx, dy, f in ((-4, -2.4, -1), (3.4, 2, 1)):
        X = lambda x: 16 + dx + f * x
        for k, (x, h) in enumerate(((-4.6, 12), (-1.7, 14), (1.2, 13.4), (4, 11.4))):
            it.part(L.stroke([(X(x), 18 + dy), (X(x * 1.12), 18 + dy - h + 3)], 2.9), hx('#f8f6f2'))
        it.part(L.stroke([(X(5), 20 + dy), (X(9), 13.6 + dy)], 3), hx('#f8f6f2'))
        it.part(L.rect(min(X(-6), X(5.6)), 15 + dy, max(X(-6), X(5.6)), 24 + dy, r=2.4), hx('#f8f6f2'), contour=False)
        it.part(L.rect(min(X(-5.6), X(5.2)), 23 + dy, max(X(-5.6), X(5.2)), 26.6 + dy, r=.8), hx('#e6e2da'))
        L.fill(L.circle(X(0), 24.8 + dy, .9), BRASS)
    return fin(it)


@icon('harold_monocle')
def _():
    it = new()
    L = it.L
    chain = bez((20, 20), (30, 24), (22, 31), (12, 28))
    for k in range(0, len(chain), 2):
        L.fill(L.circle(*chain[k], 1.0), BRASS)
    it.part(np.clip(L.circle(14, 13, 10) - L.circle(14, 13, 7.4), 0, 1), BRASS)
    gl = L.circle(14, 13, 7.6)
    L.lin(gl, hx('#d8f0f4'), hx('#8ac0d0'), (8, 6), (20, 20), .85)
    L.fill(L.poly(rot_pts([(9, 9), (20, 9), (20, 11), (9, 11)], -40, 14, 13)) * gl, WHITE, .8)
    L.fill(L.poly(rot_pts([(9, 13), (20, 13), (20, 14), (9, 14)], -40, 14, 13)) * gl, WHITE, .6)
    it.part(L.circle(22, 20, 1.8), BRASS)
    return fin(it)


@icon('nana_cardigan')
def _():
    it = new()

    def em(L):
        for y in (13.5, 17, 20.5):
            L.fill(L.circle(16.9, y, .95), hx('#f0d8a8'))
        for k in range(7):                                                         # cable stitch
            for x in (9.2, 22):
                L.fill(L.stroke([(x, 11 + k * 2), (x + 1.4, 12 + k * 2)], .6), hx('#b06a92'), .9)
        L.fill(L.rect(7.4, 18.4, 12.4, 22.6) * 1.0, hx('#6a2a4a'), .55)            # a pocket with a handkerchief
        L.fill(L.poly([(8.4, 18.4), (10, 15.8), (11.6, 18.4)]), hx('#faf0da'))
    jacket(it, hx('#8a3a62'), hx('#6a2a4a'), em)
    return fin(it)


@icon('window_lamp')
def _():
    it = new()
    L = it.L
    L.fill(L.blur(L.ellipse(16, 12, 14, 11), 3.0), hx('#ffd888'), .5)
    it.part(L.poly([(10.6, 4), (21.4, 4), (26, 16), (6, 16)]), hx('#f4c060'))
    for k in range(5):
        L.fill(L.stroke([(11.6 + k * 2.2, 4.4), (8 + k * 4, 15.6)], .6), hx('#d8843a'), .8)
    for k in range(7):
        L.fill(L.circle(7 + k * 3, 16.6, 1.0), hx('#c04a5a'))
    it.part(L.poly(bez((14.4, 17), (10.4, 22), (14, 26)) + bez((18, 26), (21.6, 22), (17.6, 17))), hx('#5a8aa0'))
    it.part(L.rect(10.6, 26, 21.4, 28.8, r=1), hx('#8a5a34'))
    L.fill(L.stroke([(20, 17), (20, 21.4)], .5), BRASS)
    return fin(it)


IDS = ('salt_taffy lemon_ice funnel_cake fried_clams strongwoman_stew staff_soup night_coffee wedding_cake beef_ends one_olive clearance_order pier_licence '
       'georgie_ticket rook_note fortune_card ink_ribbon velvet_mail organ_roll band_photo photo_strip ride_token the_record walrus_plush medal_belt '
       'white_gloves harold_monocle nana_cardigan window_lamp').split() + ['w_' + w for w in WEAPONS]
