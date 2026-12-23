"""The ten kinds of lamp of the lamp map (docs/AFTER_HOURS.md): ui2/lamps.png, dark in the upper row, burning in the lower one.

One cell is 128 texels square; the lamp hangs from its upper edge. The order is "lamp" in data/after/lamps.json, places.
The fair's bulbs (7) are white, because the game gives them one of four colours.

Usage: python3 tools/art2/ui/gen_lamps.py [<folder to write to instead of game/assets/ui2>]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

from vec import ASSETS, INK, Layer, ell_pts, hx, mix, rot_pts, save, star_pts

N, SS = 128, 3
BRASS, TIN, IRON, WHITE = hx('#c99a48'), hx('#8d8a94'), hx('#3a3644'), (255, 255, 255)
GLASS = hx('#4a4a60')              # glass nobody has lit


def wire(L, y1, col=INK):
    L.fill(L.stroke([(64, -2), (64, y1)], 4), col)


def halo(L, cx, cy, r, col, a=.5):
    X, Y = L.coords()
    d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2) / r
    L.under(np.clip(1 - d, 0, 1) ** 2.2, col, a)


def glow(L, m, cx, cy, r, col, core=WHITE):
    """glass with a light in it: white in the middle, the lamp's colour at the rim"""
    L.rad(m, core, col, cx, cy, r, gamma=1.25)


def glint(L, x, y, w, h, rot=-28, a=.5):
    L.fill(L.ellipse(x, y, w, h, rot), WHITE, a)


def bulb(L, on):
    wire(L, 20)
    glass = np.maximum(L.circle(64, 74, 28), L.poly([(50, 34), (78, 34), (86, 58), (42, 58)]))
    if on:
        glow(L, glass, 64, 74, 34, hx('#ffb43c'), hx('#fff8e0'))
        L.fill(L.stroke([(56, 66), (60, 76), (64, 66), (68, 76), (72, 66)], 2.6), WHITE)
    else:
        L.lin(glass, mix(GLASS, WHITE, .16), mix(GLASS, INK, .3), (44, 40), (84, 104))
        L.fill(L.stroke([(57, 48), (57, 64), (60, 74), (64, 66), (68, 74), (71, 64), (71, 48)], 1.8), hx('#8a7a68'), .9)
    glint(L, 53, 66, 4, 11)
    sock = L.rect(48, 17, 80, 41, 4)
    L.cel(sock, TIN, sh_off=6, li_off=3)
    for y in (24, 31):
        L.fill(L.rect(48, y, 80, y + 2.4), mix(TIN, INK, .5), .8)
    L.outline(3.2)
    if on:
        halo(L, 64, 74, 62, hx('#ffc65c'), .62)


def lantern(L, on):
    wire(L, 18)
    red = hx('#d8342c') if on else hx('#6a2a34')
    body = L.poly(ell_pts(64, 62, 42, 33))
    if on:
        L.rad(body, hx('#ffe08a'), red, 64, 66, 46, gamma=1.1)
    else:
        L.lin(body, mix(red, WHITE, .12), mix(red, INK, .45), (30, 34), (96, 96))
    for k in (-3, -2, -1, 0, 1, 2, 3):                            # the ribs
        rx = 42 * math.sin((k + 4) / 8 * math.pi - math.pi / 2)
        L.fill(L.stroke([(64 + rx * math.cos(t), 62 + 33 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 24)], 1.6) * body, mix(red, INK, .5), .62)
    patch = L.poly(rot_pts([(72, 62), (90, 62), (90, 76), (72, 76)], 14, 81, 69)) * body
    L.fill(patch, hx('#ffb46a') if on else hx('#8a4a3c'), .85)
    for s in (0, 1, 2):
        L.fill(L.stroke(rot_pts([(74 + s * 7, 59), (77 + s * 7, 64)], 14, 81, 69), 1.5), hx('#f0dcb0'), .9)
    for y0, y1, w in ((25, 34, 17), (90, 99, 17)):
        L.cel(L.rect(64 - w, y0, 64 + w, y1, 3), IRON, sh_off=3, li_off=2)
    L.fill(L.rect(47, 32, 81, 34.4), BRASS)
    L.fill(L.stroke([(64, 98), (64, 122)], 7), hx('#d8a83c') if on else hx('#7a6238'))
    for x in (60.4, 64, 67.6):
        L.fill(L.stroke([(x, 104), (x, 124)], 1.3), hx('#8a6420'), .8)
    glint(L, 42, 52, 4, 12, 20, .32)
    L.outline(3.2)
    if on:
        halo(L, 64, 62, 64, hx('#ff5a34'), .62)


def cage(L, on):
    L.fill(L.stroke([(64, -2), (64, 8), (72, 14), (64, 22)], 4.4), TIN)
    glass = L.rect(44, 48, 84, 102, 19)
    if on:
        glow(L, glass, 64, 72, 34, hx('#ff9c2c'), hx('#fff4d0'))
    else:
        L.lin(glass, mix(GLASS, WHITE, .14), mix(GLASS, INK, .35), (46, 50), (84, 100))
    glint(L, 54, 66, 3.4, 12, 0, .4)
    L.cel(L.poly([(48, 20), (80, 20), (90, 48), (38, 48)]), hx('#e0a02c') if on else hx('#8a6a34'), sh_off=7, li_off=3)
    L.fill(L.rect(36, 45, 92, 51, 3), IRON)
    for x in (42, 53, 64, 75, 86):                                # the wire
        k = (x - 64) / 22
        L.fill(L.stroke([(64 + 24 * k, 49), (64 + 25 * k, 88), (64 + 12 * k, 112)], 3), IRON)
    for y, w in ((66, 25.5), (86, 25.5)):
        L.fill(L.stroke([(64 - w, y), (64 + w, y)], 3), IRON)
    L.fill(L.circle(64, 113, 5), IRON)
    L.outline(2.8)
    if on:
        halo(L, 64, 74, 62, hx('#ffa03a'), .62)


def neon(L, on):
    wire(L, 22)
    pink = hx('#ff4ab0')
    pts = star_pts(64, 70, 44, 20, 5, rot=0)
    if on:
        L.fill(L.stroke(pts, 13, True), mix(pink, INK, .5), .55)
        L.fill(L.stroke(pts, 8.4, True), pink)
        L.fill(L.stroke(pts, 3.4, True), hx('#ffe6f6'))
    else:
        L.fill(L.stroke(pts, 9.4, True), INK)
        L.fill(L.stroke(pts, 6.4, True), hx('#75707e'))
        L.fill(L.stroke([(x - 1, y - 1.2) for x, y in pts], 1.6, True), hx('#b6b2c0'), .7)
    inner = star_pts(64, 70, 23, 10.5, 5, rot=0)
    if on:
        L.fill(L.stroke(inner, 5, True), hx('#4ae0ff'))
        L.fill(L.stroke(inner, 2, True), WHITE)
    else:
        L.fill(L.stroke(inner, 6, True), INK)
        L.fill(L.stroke(inner, 3.6, True), hx('#6c7480'))
    for x, y in ((64, 26), (30, 104), (98, 104)):
        L.fill(L.rect(x - 4, y - 3, x + 4, y + 4, 1.5), IRON)
    if on:
        halo(L, 64, 70, 64, pink, .62)
    else:
        L.outline(1.6)


def miner(L, on):
    L.fill(L.stroke([(64, -2), (64, 6)], 4.4), TIN)
    L.fill(L.stroke([(64 + 13 * math.cos(t), 17 + 12 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], 4), BRASS)
    L.cel(L.poly([(50, 28), (78, 28), (84, 48), (44, 48)]), BRASS, sh_off=6, li_off=3)
    glass = L.rect(46, 48, 82, 92, 5)
    if on:
        glow(L, glass, 64, 74, 34, hx('#8ec8ff'), hx('#ffffff'))
        L.fill(L.poly([(64, 54), (72, 76), (64, 88), (56, 76)]), hx('#fff0b0'))
    else:
        L.lin(glass, mix(GLASS, WHITE, .16), mix(GLASS, INK, .3), (46, 48), (82, 92))
        L.fill(L.rect(61, 78, 67, 92), hx('#8a7a68'))
    glint(L, 53, 66, 3, 13, 0, .45)
    for x in (45, 83):
        L.fill(L.stroke([(x, 46), (x, 95)], 4.6), mix(BRASS, INK, .25))
    L.cel(L.rect(40, 90, 88, 116, 6), BRASS, sh_off=7, li_off=3)
    L.fill(L.rect(40, 98, 88, 101), mix(BRASS, INK, .5), .8)
    L.fill(L.circle(64, 109, 4), hx('#f0d890'))
    L.outline(3)
    if on:
        halo(L, 64, 72, 62, hx('#a8d4ff'), .62)


def ship(L, on):
    L.fill(L.stroke([(64 + 15 * math.cos(t), 18 + 15 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 24)], 4), BRASS)
    L.fill(L.stroke([(64, -2), (64, 5)], 4.4), INK)
    L.cel(L.poly([(54, 16), (74, 16), (88, 38), (40, 38)]), BRASS, sh_off=7, li_off=3)
    glass = L.poly([(42, 38), (86, 38), (92, 68), (86, 98), (42, 98), (36, 68)])
    if on:
        glow(L, glass, 64, 68, 40, hx('#3cc8ae'), hx('#f0fff8'))
    else:
        L.lin(glass, mix(hx('#3c5a60'), WHITE, .14), mix(hx('#3c5a60'), INK, .4), (40, 40), (88, 98))
    for y in (47, 56, 66, 76, 86):                                # a lens for the harbour is cut in rings
        L.fill(L.stroke([(36, y), (92, y)], 1.6) * glass, WHITE if on else hx('#8ab0b0'), .5)
    glint(L, 48, 62, 3, 15, 4, .4)
    for x0, x1 in ((42, 36), (64, 64), (86, 92)):
        L.fill(L.stroke([(x0, 38), (x1, 68), (x0, 98)], 3.6), mix(BRASS, INK, .2))
    L.fill(L.stroke([(35, 68), (93, 68)], 3.6), mix(BRASS, INK, .2))
    L.cel(L.rect(38, 97, 90, 114, 5), BRASS, sh_off=6, li_off=3)
    L.outline(3)
    if on:
        halo(L, 64, 68, 63, hx('#6ae8cc'), .6)


def globe(L, on):
    wire(L, 14)
    m = L.circle(64, 74, 38)
    if on:
        glow(L, m, 60, 70, 46, hx('#ffd9a0'), hx('#ffffff'))
    else:
        L.lin(m, hx('#a2a0b0'), hx('#54506a'), (38, 44), (92, 108))
    moon = np.clip(L.circle(66, 74, 19) - L.circle(75, 69, 17), 0, 1)
    L.fill(moon, hx('#fffaf0') if not on else hx('#e8a860'), .8 if on else .42)
    glint(L, 47, 56, 6, 12, 34, .55)
    L.cel(L.rect(48, 14, 80, 30, 4), BRASS, sh_off=5, li_off=3)
    L.cel(L.rect(43, 28, 85, 39, 4), BRASS, sh_off=4, li_off=2)
    L.outline(3)
    if on:
        halo(L, 64, 74, 64, hx('#ffe6c4'), .6)


def fair(L, on):
    wire(L, 26)
    m = L.circle(64, 78, 29)
    if on:
        L.rad(m, WHITE, hx('#dcdcdc'), 64, 78, 34, gamma=1.4)
    else:
        L.lin(m, hx('#8c8a96'), hx('#3e3a4c'), (44, 56), (86, 104))
    glint(L, 53, 67, 5, 9, 34, .6)
    L.cel(L.rect(47, 26, 81, 52, 5), hx('#e8e2d8') if on else hx('#76727e'), sh_off=6, li_off=3)
    L.fill(L.rect(47, 33, 81, 36), INK, .5)
    L.fill(L.rect(47, 41, 81, 44), INK, .5)
    L.outline(3.2)
    if on:
        halo(L, 64, 78, 62, WHITE, .62)


def ring(L, on):
    wire(L, 12)
    red, gold = (hx('#d83440'), hx('#f0c050')) if on else (hx('#5e2a3a'), hx('#7e6844'))
    L.fill(L.poly(star_pts(64, 66, 54, 40, 12, rot=0)), gold)
    L.cel(L.circle(64, 66, 38), red, sh_off=6, li_off=3)
    for k in range(12):
        a = k * math.pi / 6
        x, y = 64 + 32 * math.cos(a), 66 + 32 * math.sin(a)
        L.fill(L.circle(x, y, 3.4), hx('#fff2c4') if on else hx('#8c8292'))
    m = L.circle(64, 66, 19)
    if on:
        glow(L, m, 64, 66, 24, hx('#ffb8a0'), WHITE)
    else:
        L.lin(m, mix(GLASS, WHITE, .2), mix(GLASS, INK, .3), (50, 50), (80, 84))
    glint(L, 57, 59, 3.4, 6, 34, .6)
    L.outline(3)
    if on:
        halo(L, 64, 66, 64, hx('#ff8a7a'), .62)


def signal(L, on):
    L.fill(L.rect(56, -2, 72, 16), IRON)
    L.cel(L.rect(26, 14, 102, 118, 18), hx('#2c2a36'), sh_off=8, li_off=3)
    m = L.circle(64, 70, 29)
    L.fill(L.circle(64, 70, 34), INK)
    if on:
        glow(L, m, 64, 70, 36, hx('#22c878'), hx('#eafff2'))
    else:
        L.lin(m, hx('#3e6654'), hx('#1c3430'), (44, 48), (84, 92))
    for r in (12, 20):
        L.fill(np.clip(L.circle(64, 70, r) - L.circle(64, 70, r - 1.6), 0, 1), WHITE if on else hx('#7aa890'), .42)
    glint(L, 53, 58, 5, 9, 34, .5)
    hood = np.clip(L.poly(ell_pts(64, 66, 40, 40, a0=180, a1=360)) - L.circle(64, 72, 33), 0, 1)
    L.cel(hood, hx('#3a3846'), sh_off=4, li_off=3)
    L.outline(3)
    if on:
        halo(L, 64, 70, 64, hx('#5affaa'), .6)


KINDS = [bulb, lantern, cage, neon, miner, ship, globe, fair, ring, signal]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ASSETS, 'ui2')
    im = Image.new('RGBA', (N * len(KINDS), N * 2), (0, 0, 0, 0))
    for i, f in enumerate(KINDS):
        for on in (0, 1):
            L = Layer(N, N, SS)
            f(L, bool(on))
            im.paste(L.image(), (i * N, on * N))
    save(im, os.path.join(out, 'lamps.png'))
    print(os.path.join(out, 'lamps.png'), im.size, os.path.getsize(os.path.join(out, 'lamps.png')) // 1024, 'KB')


if __name__ == '__main__':
    main()
