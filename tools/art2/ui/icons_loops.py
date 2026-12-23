"""A Hundred Lamps: prizes of the fair, the board of the Night Calls, the ring and the line under the harbor. Drawn like the icons of
gen_icons.py, which loads this file."""
import math

import numpy as np

from gen_icons import icon, new, fin, REG, WHITE, CREAM
from vec import hx, mix, bez, rot_pts, ell_pts, star_pts, INK

BRASS, RED, PINK, NAVY, GREEN, STEEL = hx('#e0b04c'), hx('#d8402e'), hx('#f08ab0'), hx('#2a4a7a'), hx('#1f6a4e'), hx('#b8c4d4')
SKIN, SKIN2, YELLOW, NIGHT = hx('#e0a070'), hx('#b87850'), hx('#ffd860'), hx('#3a3f6a')
_before = set(REG)


def disc_ring(L, x, y, r, w):
    return np.clip(L.circle(x, y, r) - L.circle(x, y, r - w), 0, 1)


def fist(it, x, y, s, col, sleeve, flip=1):
    """A fist from the side, knuckles to the right (flip -1: to the left); s = half its height."""
    L = it.L
    q = lambda pts: [(x + flip * a * s, y + b * s) for a, b in pts]
    it.part(L.poly(q([(-2.3, -.62), (-.8, -.62), (-.8, .72), (-2.3, .72)])), sleeve)
    it.part(L.poly(q([(-1.0, -.8), (-.2, -1.0), (.7, -.96), (1.05, -.6), (1.1, .5), (.7, .96), (-.4, .98), (-1.0, .7)])), col)
    for k in (-.48, .0, .48):
        L.fill(L.stroke(q([(.02, k), (1.02, k)]), .9), mix(col, INK, .6))
    L.fill(L.stroke(q([(-.7, -.42), (.0, -.48), (.05, .5)]), .9), mix(col, INK, .45))


def tophat(it, x, y, s, rot=0, col=NIGHT, band=RED):
    L = it.L
    q = lambda pts: rot_pts([(x + a * s, y + b * s) for a, b in pts], rot, x, y)
    it.part(L.poly(q([(-.62, 0), (-.72, -1.35), (.72, -1.35), (.62, 0)])), col)
    L.fill(L.poly(q([(-.64, -.08), (-.66, -.42), (.66, -.42), (.64, -.08)])), band)
    it.part(L.poly(q([(-1.12, -.12), (1.12, -.12), (1.12, .16), (-1.12, .16)])), col, sh_off=.6, li_off=.5)


# ------------------------------------------------------------------------------------------------ prizes
@icon('p_string')
def _():
    it = new()
    L = it.L
    loop = bez((8, 14), (3, 24), (8, 29.5), (16, 29.5)) + bez((16, 29.5), (24, 29.5), (29, 24), (24, 14))
    it.part(L.stroke(loop, 2.0), hx('#f4f0e6'), sh_off=.5, li_off=.3)
    tophat(it, 16, 15, 8.4, -4)
    return fin(it)


@icon('p_pass')
def _():
    it = new()
    L = it.L
    r = lambda pts: rot_pts(pts, -9, 16, 16)
    card = it.part(L.poly(r([(3, 7), (29, 7), (29, 25), (3, 25)])), hx('#3f62a8'))
    L.fill(L.poly(r([(3, 20.4), (29, 20.4), (29, 25), (3, 25)])) * card, hx('#f2e8d2'))
    moon = np.clip(L.circle(11, 14.4, 5) - L.circle(13.6, 12.8, 4.4), 0, 1)
    L.fill(moon, YELLOW)
    for x, y in ((14.4, 10.8), (15.4, 16)):
        L.fill(L.poly(star_pts(x, y, 1.2, .5, 4)), WHITE)
    bus = L.poly(r([(17.6, 11), (27, 11), (27, 17.4), (17.6, 17.4)]))
    L.fill(bus, WHITE)
    for x in (18.6, 21.4, 24.2):
        L.fill(L.poly(r([(x, 12), (x + 2, 12), (x + 2, 14.2), (x, 14.2)])), hx('#3f62a8'))
    for x in (20, 24.8):
        L.fill(L.circle(*r([(x, 17.6)])[0], 1.3), INK)
    L.fill(L.stroke(r([(6, 22.8), (18, 22.8)]), 1.0), hx('#8a8070'))
    return fin(it)


@icon('p_thermos')
def _():
    it = new()
    L = it.L
    it.part(L.poly([(5.6, 6), (16.4, 6), (16.4, 15.6), (13.4, 18.4), (13.8, 21), (16.4, 23.4), (16.4, 26.8), (14.8, 29), (7.2, 29), (5.6, 26.8)]), hx('#c23a34'))
    L.fill(L.rect(5.6, 11.6, 16.4, 14), CREAM)
    it.part(L.rect(6.4, 2.6, 15.6, 7.6, r=1.4), STEEL)
    L.fill(L.poly([(15.4, 16.4), (13.4, 18.4), (13.8, 21), (15.4, 22.6), (11.6, 21), (11.2, 18.2)]), hx('#7a2030'))     # the dent
    L.fill(L.stroke([(7.6, 16.4), (7.6, 25.6)], 1.2), hx('#f08a74'), .9)
    h = np.clip(L.ellipse(28, 23.6, 2.8, 3.2) - L.ellipse(28, 23.6, 1.3, 1.7), 0, 1)
    it.part(h, STEEL, sh_off=.5, li_off=.4)
    it.part(L.poly([(18.4, 19), (28.2, 19), (27, 29), (19.6, 29)]), STEEL)
    it.part(L.ellipse(23.3, 19, 4.9, 1.7), hx('#5a3018'), sh_off=.4, li_off=0)
    for x in (21.8, 25):
        L.fill(L.stroke(bez((x, 15.8), (x - 2, 13), (x + 1, 10)), 1.2), WHITE, .9)
    return fin(it)


@icon('p_pocket')
def _():
    it = new()
    L = it.L
    body = it.part(L.poly([(4.6, 7), (27.4, 7), (27.4, 23), (16, 29), (4.6, 23)]), hx('#5a7ab8'))
    st = [(6.6, 13), (6.6, 21.8), (16, 26.8), (25.4, 21.8), (25.4, 13)]
    for (a, b), (c, d) in zip(st, st[1:]):
        n = max(3, int(math.hypot(c - a, d - b) / 2.4))
        for k in range(n):
            t0, t1 = k / n, (k + .55) / n
            L.fill(L.stroke([(a + (c - a) * t0, b + (d - b) * t0), (a + (c - a) * t1, b + (d - b) * t1)], .9) * body, YELLOW)
    it.part(L.poly([(3.6, 4), (28.4, 4), (28.4, 10), (16, 16.6), (3.6, 10)]), hx('#6f90cc'))
    it.part(L.circle(16, 11.2, 3.0), BRASS, sh_off=.8, li_off=.6)
    for x, y in ((15, 11.2), (17, 11.2)):
        L.fill(L.circle(x, y, .55), INK)
    return fin(it)


# ------------------------------------------------------------------------------------------------ the board of the calls
@icon('phone')
def _():
    it = new()
    L = it.L
    r = lambda pts: rot_pts(pts, -38, 16, 15)
    for k in range(4):
        L.fill(L.dil(disc_ring(L, 15.0 + k * 3.8, 26.6 - k * .5, 2.7, 1.3), .7), INK)
        L.fill(disc_ring(L, 15.0 + k * 3.8, 26.6 - k * .5, 2.7, 1.3), hx('#f08a74'))
    it.part(L.poly(r(bez((3.4, 14), (6, 5), (26, 5), (28.6, 14)) + bez((23.6, 15), (22, 10.6), (10, 10.6), (8.4, 15)))), hx('#e03a30'))
    for x in (6, 26):
        it.part(L.poly(r([(x - 4.4, 13), (x + 4.4, 13), (x + 3.8, 18.6), (x - 3.8, 18.6)])), hx('#e03a30'))
        it.part(L.poly(r([(x - 4.6, 17.6), (x + 4.6, 17.6), (x + 4.0, 20), (x - 4.0, 20)])), hx('#8a2430'), sh_off=.4, li_off=0)
    return fin(it)


@icon('nc_clear')
def _():
    it = new()
    L = it.L
    it.part(L.poly([(10, 22), (22.6, 22), (23.6, 30), (9, 30)]), hx('#e8b83c'))                    # his yellow sleeve
    it.part(L.poly([(6.6, 9), (25, 9), (26, 17), (23, 23.4), (10, 23.4), (6.4, 18)]), SKIN)
    for k in range(4):
        it.part(L.rect(6.2 + k * 4.9, 4.4 + (0.9 if k in (0, 3) else 0), 11.4 + k * 4.9, 14.6, r=2.3), SKIN, sh_off=1.0, li_off=.8)
    it.part(L.poly(ell_pts(14.6, 17.4, 7.2, 2.9, rot=8)), mix(SKIN, WHITE, .1), sh_off=.9)
    return fin(it)


@icon('nc_shutter')
def _():
    it = new()
    L = it.L
    it.part(L.rect(3, 6, 29, 29), hx('#8a5a44'))
    L.fill(L.rect(6, 8, 26, 29), hx('#ffcf62'))
    it.part(L.rect(11, 22, 21, 29), hx('#7a4a30'), sh_off=.6, li_off=.4)                           # a counter in the light
    sh = it.part(L.rect(6, 7, 26, 18.6), STEEL, sh_off=0, li_off=0)
    for k in range(4):
        L.fill(L.rect(6, 8.8 + k * 2.6, 26, 9.9 + k * 2.6) * sh, hx('#73809c'))
    it.part(L.rect(5.4, 17.4, 26.6, 19.8, r=.6), hx('#94a2ba'), sh_off=.5, li_off=.4)
    it.part(L.rect(14, 18.8, 18, 21.2, r=.8), INK, contour=False, li_off=0)
    it.part(L.rect(2.4, 2.8, 29.6, 8, r=1.4), hx('#c8443a'))
    return fin(it)


@icon('nc_paint')
def _():
    it = new()
    L = it.L
    r = lambda pts: rot_pts(pts, 42, 16, 14)
    it.part(L.poly(r([(14.2, -3), (17.8, -3), (18.4, 9), (13.6, 9)])), hx('#d8924a'))
    it.part(L.poly(r([(10.4, 8.4), (21.6, 8.4), (21.6, 13.6), (10.4, 13.6)])), STEEL)
    it.part(L.poly(r([(10.4, 13.4), (21.6, 13.4), (22.4, 19), (18.6, 23.6), (15.6, 21.4), (13, 24), (9.8, 19)])), hx('#38a4d8'))
    it.part(L.poly(bez((23.4, 20.4), (28.6, 27), (25.8, 29.6), (23.4, 29.6)) + bez((23.4, 29.6), (21, 29.6), (18.2, 27), (23.4, 20.4))), hx('#38a4d8'), sh_off=1.0)
    L.fill(L.ellipse(22.2, 26.4, .8, 1.4), WHITE, .9)
    return fin(it)


@icon('nc_chase')
def _():
    it = new()
    L = it.L
    r = lambda pts: rot_pts(pts, -14, 19, 17)
    it.part(L.poly(r([(10, 9), (17, 8), (19, 12), (26, 15), (30, 18), (30, 21), (9.6, 21)])), RED)
    it.part(L.poly(r([(9, 20.4), (30.6, 20.4), (29.6, 24), (9.6, 24)])), CREAM, sh_off=.8)
    L.fill(L.poly(r([(11, 19.6), (15, 13.4), (17, 14), (14, 19.6)])), WHITE)
    for k in range(3):
        L.fill(L.stroke(r([(18.6 + k * 2.2, 12.2 + k * 1.0), (17.4 + k * 2.2, 14.6 + k * .9)]), 1.0), WHITE)
    for y, x0, x1 in ((13, 2, 7.4), (18, 1.6, 8), (23, 3, 8.8)):
        it.part(L.stroke([(x0 + 1, y), (x1, y)], 1.7), WHITE, sh_off=.3, li_off=0)
    return fin(it)


@icon('nc_duel')
def _():
    it = new()
    L = it.L
    fist(it, 9.2, 19, 5.8, SKIN, hx('#e8b83c'))
    fist(it, 22.8, 19, 5.8, SKIN2, hx('#5a4a8a'), -1)
    for a, b in (((16, 9.6), (16, 3.6)), ((11.6, 10.4), (8.6, 5.6)), ((20.4, 10.4), (23.4, 5.6))):
        it.part(L.stroke([a, b], 2.0), YELLOW, sh_off=.4, li_off=0)
    return fin(it)


@icon('nc_dark')
def _():
    it = new()
    L = it.L
    it.part(np.clip(L.circle(16, 12.6, 9.6) + L.poly([(9.6, 18), (22.4, 18), (20, 24), (12, 24)]), 0, 1), hx('#6f7a98'), li=hx('#a8b4cc'), sh=hx('#4c5474'))
    L.fill(L.stroke([(13.4, 23), (12.4, 14.4), (14.4, 16.4), (15.4, 13.2)], 1.0), INK)                # the wire has snapped
    L.fill(L.stroke([(18.6, 23), (19.6, 14.4), (17.8, 17)], 1.0), INK)
    it.part(L.rect(11.8, 23, 20.2, 28.4, r=1), STEEL)
    for y in (24.8, 26.8):
        L.fill(L.stroke([(12, y + .5), (20, y - .4)], .8), hx('#5a6684'))
    it.part(L.rect(14, 28, 18, 30, r=.8), hx('#4a4458'), sh_off=.3, li_off=0)
    return fin(it)


@icon('nc_walk')
def _():
    it = new()
    L = it.L
    for x, y, c, s in ((5.8, 23.0, hx('#f4e2b8'), 1), (12.4, 9.4, hx('#f4e2b8'), 1), (20.0, 23.4, PINK, .92), (26.2, 10.4, PINK, .92)):
        r = lambda pts: rot_pts([(x + a * s, y + b * s) for a, b in pts], 10, x, y)
        L.fill(L.dil(np.clip(L.poly(r(ell_pts(0, -2.4, 2.7, 3.9, n=30))) + L.poly(r(ell_pts(0, 4.2, 2.0, 1.8, n=24))), 0, 1), 1.0), INK)
        it.part(L.poly(r(ell_pts(0, -2.4, 2.7, 3.9, n=30))), c, contour=False, sh_off=.9, li_off=.6)
        it.part(L.poly(r(ell_pts(0, 4.2, 2.0, 1.8, n=24))), c, contour=False, sh_off=.6, li_off=.5)
    return fin(it)


@icon('nc_carry')
def _():
    it = new()
    L = it.L
    it.part(L.rect(8, 10.6, 24, 18.6, r=1.2), hx('#f6c8d4'))
    L.fill(L.rect(8, 14.4, 24, 16), hx('#a85a48'))
    for x in (9.8, 13, 16, 19, 22.2):
        L.fill(L.ellipse(x, 11.6, 1.7, 1.9), WHITE)
    it.part(L.circle(16, 7.4, 2.4), RED, sh_off=.7, li_off=.5)
    it.part(L.ellipse(16, 19.2, 11.4, 1.7), hx('#e8eef2'), sh_off=.4, li_off=.3)
    for s in (-1, 1):
        q = lambda pts: [(16 + s * a, b) for a, b in pts]
        it.part(L.poly(q([(9.4, 24), (13.8, 21.6), (15.2, 28), (10.4, 30)])), hx('#e8b83c'))
        it.part(L.poly(q([(1.6, 20.8), (10.6, 20.8), (13.2, 18), (14.6, 19.4), (13, 25), (8.6, 26.6), (2, 23.8)])), SKIN)
    return fin(it)


@icon('nc_haul')
def _():
    it = new()
    L = it.L
    frame = [(5.6, 3.4), (9.4, 3.8), (15, 25.4), (28, 25.4)]
    it.part(L.stroke(frame, 2.4), hx('#4a86c8'), sh_off=.6, li_off=.5)
    r = lambda pts: rot_pts(pts, -14, 20, 16)
    for x0, y0, x1, y1, c in ((14.4, 14, 26.4, 23.4, hx('#cf9552')), (14.6, 5.4, 24.4, 13.4, hx('#e0ac68'))):
        it.part(L.poly(r([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])), c)
        m = (x0 + x1) / 2
        L.fill(L.poly(r([(m - 1.2, y0), (m + 1.2, y0), (m + 1.2, y1), (m - 1.2, y1)])), hx('#f4dca8'))
    it.part(L.circle(13.6, 26, 4.2), hx('#3c3a4c'))
    it.part(L.circle(13.6, 26, 1.7), STEEL, sh_off=.4, li_off=.3)
    return fin(it)


@icon('nc_hat')
def _():
    it = new()
    tophat(it, 12.2, 24.4, 9.4, -8)
    L = it.L
    it.part(L.poly([(23.6, 4), (29.4, 4), (28, 17), (25, 17)]), YELLOW)
    it.part(L.circle(26.4, 21.4, 2.3), YELLOW, sh_off=.8, li_off=.6)
    return fin(it)


@icon('nc_odd')
def _():
    it = new()
    L = it.L
    path = bez((8.4, 11), (8, 2), (24.4, 1.6), (24, 11)) + bez((24, 11), (23.6, 16.4), (16.2, 15.6), (16, 22.4))[1:]
    d = [0.0]
    for a, b in zip(path, path[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    coil = []
    for t in np.linspace(0, d[-1], 260):                                                               # a telephone cord, wound up
        i = min(len(path) - 2, max(0, int(np.searchsorted(d, t)) - 1))
        (ax, ay), (bx, by) = path[i], path[i + 1]
        u = (t - d[i]) / max(1e-6, d[i + 1] - d[i])
        n = math.hypot(bx - ax, by - ay) or 1
        w = 2.3 * math.sin(t * 2.0)
        coil.append((ax + (bx - ax) * u - (by - ay) / n * w, ay + (by - ay) * u + (bx - ax) / n * w))
    L.fill(L.stroke(path, 5.4), hx('#7a2030'))
    it.part(L.stroke(coil, 1.5), hx('#f0584a'), contour=False, sh_off=.4, li_off=.4)
    it.part(L.circle(16, 27.4, 2.6), hx('#f0584a'), sh_off=.8, li_off=.6)
    return fin(it)


@icon('heat')
def _():
    it = new()
    L = it.L
    out = bez((17, 2.4), (18, 9), (27, 12), (26, 21)) + bez((26, 21), (25, 28), (20, 30), (16, 30)) + bez((16, 30), (10, 30), (6, 26), (6, 20)) + bez((6, 20), (6, 15), (9.6, 13), (10, 8.6)) + \
        bez((10, 8.6), (12.4, 10), (12.6, 12), (12.8, 13)) + bez((12.8, 13), (16.4, 10), (17, 6), (17, 2.4))
    it.part(L.poly(out), hx('#f0602c'))
    L.fill(L.poly(bez((17.4, 12), (18, 17), (23, 18), (22, 24)) + bez((22, 24), (21, 28.4), (11, 28.6), (10, 23)) + bez((10, 23), (10, 19), (12.6, 19), (13, 16.4)) + bez((13, 16.4), (15.6, 16.4), (17, 14), (17.4, 12))), hx('#ffb63c'))
    L.fill(L.poly(bez((16.4, 19), (17, 22), (20, 23), (18.8, 26.4)) + bez((18.8, 26.4), (17, 28.6), (13, 28), (13, 25)) + bez((13, 25), (13.4, 22), (16, 22), (16.4, 19))), hx('#fff2a8'))
    return fin(it)


@icon('bell')
def _():
    it = new()
    L = it.L
    it.part(L.rect(4, 24, 28, 28.6, r=1.6), hx('#6a4030'))
    it.part(L.poly(ell_pts(16, 23.4, 11, 13, a0=180, a1=360, n=40)), BRASS, sh_off=2.4, li_off=1.4)
    L.fill(L.stroke(ell_pts(16, 23.4, 7.8, 9.6, a0=200, a1=250, n=12), 1.5), WHITE, .9)
    it.part(L.rect(4.4, 22, 27.6, 24.8, r=1.2), BRASS, sh_off=.6, li_off=.5)
    it.part(L.rect(14.8, 7.4, 17.2, 11), BRASS, sh_off=.3, li_off=.3)
    it.part(L.ellipse(16, 7, 3.6, 2.0), hx('#e8e2d4'), sh_off=.6, li_off=.4)
    for a, b in (((5.2, 9.6), (2.8, 7.2)), ((26.8, 9.6), (29.2, 7.2))):
        it.part(L.stroke([a, b], 1.6), YELLOW, sh_off=.3, li_off=0)
    return fin(it)


@icon('ticket')
def _():
    it = new()
    L = it.L
    r = lambda pts: rot_pts(pts, -20, 16, 16)
    m = L.poly(r([(2.4, 8.6), (29.6, 8.6), (29.6, 23.4), (2.4, 23.4)]))
    for x in (2.4, 29.6):
        m = np.clip(m - L.circle(*r([(x, 16)])[0], 2.6), 0, 1)
    it.part(m, PINK)
    fr = r([(6.6, 10.8), (25.4, 10.8), (25.4, 21.2), (6.6, 21.2)])
    L.fill(L.stroke(fr, .9, closed=True) * m, hx('#a83468'))
    L.fill(L.poly(star_pts(*r([(13.4, 16)])[0], 4.4, 1.9, 5, rot=-20)), hx('#fff4d8'))
    for k in range(4):
        a = r([(20.6, 11.4 + k * 2.6), (20.6, 12.8 + k * 2.6)])
        L.fill(L.stroke(a, .9), hx('#a83468'))
    return fin(it)


@icon('lamp')
def _():
    it = new()
    L = it.L
    it.part(L.stroke([(9, 29), (9, 9)], 2.4, cap=False), hx('#46705e'), sh_off=.6, li_off=.5)
    it.part(L.stroke(bez((9, 9.6), (9, 3.4), (15, 3.2), (20, 4.6)), 2.2), hx('#46705e'), sh_off=.6, li_off=.5)
    it.part(L.rect(5.6, 26.6, 12.4, 30, r=.8), hx('#46705e'), sh_off=.6, li_off=.5)
    it.part(L.poly([(16.6, 10), (18.4, 4.8), (23, 4.8), (24.8, 10)]), hx('#46705e'), sh_off=.8, li_off=.6)
    it.part(L.poly(ell_pts(20.7, 10, 3.5, 3.0, a0=0, a1=180)), hx('#fff2b0'), sh_off=0, li_off=0)

    def light(L):
        cone = L.poly([(17.4, 13), (24, 13), (30.6, 30), (13.4, 30)])
        L.under(L.blur(cone, .5), hx('#ffdc6a'), .72)
        L.under(L.blur(L.circle(20.7, 11, 8), 1.6), hx('#ffdc6a'), .5)
    return fin(it, light)


# ------------------------------------------------------------------------------------------------ the ring and the line
@icon('star_a')
def _():
    it = new()
    L = it.L
    pts = star_pts(16, 16.6, 14.2, 6.6, 5)
    st = it.part(L.poly(pts), hx('#e0383c'), sh_off=0, li_off=0)
    for k in range(5):                                                                                  # each point half red, half cream, like the drum he stands on
        tip = min(pts, key=lambda q: abs(math.degrees(math.atan2(q[1] - 16.6, q[0] - 16)) - ((-90 + 72 * k + 180) % 360 - 180)))
        i = pts.index(tip)
        L.fill(L.poly([(16, 16.6), tip, pts[(i + 1) % len(pts)]]) * st, hx('#fbeed0'))
    it.part(L.circle(16, 16.6, 4.6), BRASS, sh_off=1.2, li_off=.8)
    L.fill(L.circle(14.8, 15.2, 1.1), WHITE, .95)
    return fin(it)


def shell(L, x, y, s, col, line):
    q = lambda pts: [(x + a * s, y + b * s) for a, b in pts]
    fan = [(math.cos(math.radians(a)) * (1.0 + .07 * abs(math.sin(math.radians((a - 180) * 4)))), math.sin(math.radians(a)) * 1.04) for a in range(192, 349, 3)]
    m = L.poly(q([(-.24, .52)] + fan + [(.24, .52)]))
    m = np.clip(m + L.poly(q([(-.46, .78), (-.24, .42), (.24, .42), (.46, .78)])), 0, 1)
    L.fill(m, col)
    for a in (216, 243, 270, 297, 324):
        L.fill(L.stroke(q([(0, .40), (math.cos(math.radians(a)) * .86, math.sin(math.radians(a)) * .86)]), .9) * m, line)
    return m


@icon('sea_line')
def _():
    it = new()
    L = it.L
    it.part(L.circle(16, 16, 13.8), hx('#f2f0e4'), sh_off=1.2, li_off=.8)
    it.part(L.circle(16, 16, 11.6), GREEN, sh_off=1.4, li_off=1.0)
    shell(L, 16, 17, 8.2, WHITE, GREEN)
    L.fill(L.poly(ell_pts(26.4, 22.6, 1.7, 1.1, rot=-60)), hx('#8a5a3a'))                              # the enamel has met a suitcase
    return fin(it)


@icon('depth')
def _():
    it = new()
    L = it.L
    it.part(L.poly([(11.8, 2.6), (20.2, 2.6), (20.2, 15.6), (26.8, 15.6), (16, 29.6), (5.2, 15.6), (11.8, 15.6)]), hx('#ffd050'))
    for y, c in ((8, hx('#4ab4e0')), (21.4, hx('#2a7ab8'))):
        for x0, x1 in ((1.6, 10.6), (21.4, 30.4)):
            if y > 20:
                x0, x1 = (1.6, 8.0) if x0 < 5 else (24.0, 30.4)
            w = [(x0 + (x1 - x0) * k / 20.0, y + 1.5 * math.sin(k / 20.0 * 2 * math.pi)) for k in range(21)]
            it.part(L.stroke(w, 2.3), c, sh_off=.5, li_off=.5)
    return fin(it)


@icon('inspector_badge')
def _():
    it = new()
    L = it.L
    pts = bez((16, 1.8), (20, 5.4), (24, 5.6), (27.6, 4.6)) + bez((27.6, 4.6), (29, 18), (25, 26), (16, 30.4)) + bez((16, 30.4), (7, 26), (3, 18), (4.4, 4.6)) + bez((4.4, 4.6), (8, 5.6), (12, 5.4), (16, 1.8))
    b = it.part(L.poly(pts), BRASS, sh_off=2.0, li_off=1.3)
    dark = hx('#6a3c1c')
    shell(L, 16, 11.6, 5.8, hx('#fff0c0'), hx('#9a6428'))
    from vec import F_BUNGEE
    L.fill(L.text('4', F_BUNGEE, 11.4, 16, 22, anchor='mm') * b, dark)
    return fin(it)


IDS = [i for i in REG if i not in _before]
