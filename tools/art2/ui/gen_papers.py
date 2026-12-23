#!/usr/bin/env python3
"""A Hundred Lamps, everything made of paper, and the sky over the Neon Mile.

  python3 gen_papers.py [name ...]     (all without a name; names: papers letters stars, or one file's name)

  game/assets/papers/paper_*.webp   large, density 3: somebody holds them up while people talk about them
  game/assets/icons2/letter_N.png   28 x 18 units at density 4: one envelope, twelve hands, twelve marks
  game/assets/fx2/stars.webp        640 x 240 units at density 2: the lamps of a town that are out for a minute

What the game writes itself stays blank; FIELDS says where (units from the picture's upper left corner)."""
import math
import os
import sys

import numpy as np
from PIL import Image

from vec import ASSETS, hx, mix, bez, rot_pts, ell_pts, star_pts, blur, INK
from line_kit import U, F, wave, turn

INK_BLUE, SEPIA, PLUM, LINE_BLUE, STAMP_RED = hx('#2a3f7c'), hx('#5a3a26'), hx('#7a4a68'), hx('#35609c'), hx('#c8322a')
FIELDS = {
    'paper_letter': {'address': [92, 66, 226, 124]},
    'paper_reply': {'text': [18, 20, 160, 142], 'below the stamp': [18, 64, 226, 142]},
    'paper_note': {'text': [14, 40, 186, 106]},
    'paper_program': {'names': [[20, 74 + 17 * i, 140, 88 + 17 * i] for i in range(6)], 'evening': [96, 44, 142, 60]},
}


# ------------------------------------------------------------------------------------------------ paper
def noise(L, step, seed):
    """Soft noise, -1 to 1, with grains of `step` units."""
    r = np.random.default_rng(seed)
    n = max(2, int(L.h / step) + 2), max(2, int(L.w / step) + 2)
    im = Image.fromarray((r.random(n) * 255).astype(np.uint8)).resize((L.W, L.H), Image.BICUBIC)
    return np.asarray(im, np.float32) / 127.5 - 1


def shade(L, m, k):
    """Lightens or darkens what lies there: k is a field, -1 to 1."""
    k = k * m
    dark, light = np.array([70, 40, 50], np.float32) / 255, np.array([255, 252, 238], np.float32) / 255
    for f, col in ((np.clip(-k, 0, 1), dark), (np.clip(k, 0, 1), light)):
        a = L.a[..., None]
        L.c = L.c * (1 - f[..., None]) + col * a * f[..., None]


def outline_pts(x0, y0, x1, y1, seed, rough=.22, corners=(1.2, 1.2, 1.2, 1.2)):
    """The edge of a sheet that has been handled: four corners of different softness, and nothing quite straight."""
    r = np.random.default_rng(seed)
    pts = []
    cs = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        a, b, c = cs[i - 1], cs[i], cs[(i + 1) % 4]
        k = corners[i]
        u = lambda p: ((p[0] - b[0]) / math.dist(p, b), (p[1] - b[1]) / math.dist(p, b))
        ua, uc = u(a), u(c)
        pts += bez((b[0] + ua[0] * k, b[1] + ua[1] * k), b, (b[0] + uc[0] * k, b[1] + uc[1] * k), n=8)
        n = max(3, int(math.dist(b, c) / 7))
        for j in range(1, n):
            t = j / n
            q = rough * (r.random() - .5) * 2
            pts.append((b[0] + (c[0] - b[0]) * t + uc[1] * q, b[1] + (c[1] - b[1]) * t + uc[0] * q))
    return pts


def sheet(L, pts, col, seed=1, fibers=160, age=.5, lie=1.6, cloud=.055):
    """A sheet with its shadow on whatever it lies on, its fibers, its age. Returns its mask."""
    r = np.random.default_rng(seed)
    m = L.poly(pts)
    sh = L.blur(L.shift(m, lie * .55, lie), lie * .55)
    L.fill(sh, hx('#140c18'), .42)
    L.fill(np.clip(L.dil(m, .55) - m, 0, 1), mix(hx(col) if isinstance(col, str) else col, INK, .74))
    L.fill(m, col)
    shade(L, m, noise(L, 26, seed) * cloud + noise(L, 6, seed + 1) * .035 + noise(L, .8, seed + 2) * .03)
    lines = np.zeros_like(L.a)
    white = lines.copy()
    for i in range(fibers):
        x, y, a, n = r.random() * L.w, r.random() * L.h, r.random() * 6.28, 1.2 + r.random() * 3.2
        p = bez((x, y), (x + n * .5 * math.cos(a) + (r.random() - .5) * 2, y + n * .5 * math.sin(a) + (r.random() - .5) * 2), (x + n * math.cos(a), y + n * math.sin(a)), n=6)
        q = [(int(px * L.ss), int(py * L.ss)) for px, py in p]
        from PIL import ImageDraw
        if i == 0:
            ims = [Image.new('L', (L.W, L.H), 0) for _ in range(2)]
            ds = [ImageDraw.Draw(im) for im in ims]
        ds[i % 2].line(q, fill=255, width=max(1, int(.22 * L.ss)))
    if fibers:
        shade(L, m, np.asarray(ims[1], np.float32) / 255 * .16 - np.asarray(ims[0], np.float32) / 255 * .13)
    inner = L.blur(m, 4.5) if min(L.w, L.h) > 40 else L.blur(m, 1.5)                                  # brown from the edge inwards
    shade(L, m, -np.clip(1 - inner, 0, 1) * age * (1 + .5 * noise(L, 9, seed + 3)))
    edge = np.clip(m - L.shift(m, .55, .6), 0, 1)
    shade(L, m, edge * .55 - np.clip(m - L.shift(m, -.5, -.6), 0, 1) * .32)
    return m


def fold(L, m, p0, p1, deep=1.0, wide=9.0, worn=.5, seed=3):
    """A crease from p0 to p1: one side turns to the lamp, the other away; where it was opened often the color is gone."""
    X, Y = L.coords()
    d = math.dist(p0, p1)
    s = ((X - p0[0]) * (p1[1] - p0[1]) - (Y - p0[1]) * (p1[0] - p0[0])) / d
    s = s + noise(L, 5, seed) * .18
    shade(L, m, deep * (np.exp(-np.clip(s, 0, None) / wide) * (s > 0) * -.13 + np.exp(np.clip(s, None, 0) / wide) * (s <= 0) * .16))
    shade(L, m, -.34 * deep * np.exp(-((s - .35) / .32) ** 2) + .5 * deep * np.exp(-((s + .25) / .3) ** 2))
    if worn:
        shade(L, m, np.clip(noise(L, 1.6, seed + 1) - .1, 0, 1) * np.exp(-(s / 1.1) ** 2) * worn)


def print_on(L, m, mask, col, a=.92, seed=5, wear=.35):
    """Ink that sits in the paper: here and there it did not take."""
    k = 1 - np.clip(noise(L, 1.1, seed) * .6 + noise(L, 7, seed + 1) * .5 - .42, 0, 1) * wear * 2
    L.fill(np.clip(mask, 0, 1) * m * np.clip(k, 0, 1), col, a)


def postmark(L, m, x, y, r, col, a=.75, lines=True, x1=None, big=True):
    ring = np.clip(L.circle(x, y, r) - L.circle(x, y, r - r * .055), 0, 1)
    if big:
        ring += np.clip(L.circle(x, y, r * .62) - L.circle(x, y, r * .585), 0, 1)
        word = 'BELLWETHER'
        for i, ch in enumerate(word):
            an = (i - (len(word) - 1) / 2) * 17.5
            px, py = x + r * .79 * math.sin(math.radians(an)), y - r * .79 * math.cos(math.radians(an))
            g = L.text(ch, F['cond'], r * .34, px, py, 'mm')
            im = Image.fromarray((g * 255).astype(np.uint8)).rotate(-an, Image.BICUBIC, center=(px * L.ss, py * L.ss))
            ring = np.maximum(ring, np.asarray(im, np.float32) / 255)
        for k in (-1, 1):
            ring = np.maximum(ring, L.poly(star_pts(x + k * r * .55, y + r * .56, r * .1, r * .045, 5)))
        ring = np.maximum(ring, L.text('AUG 31', F['cond'], r * .40, x, y - r * .16, 'mm'))
        ring = np.maximum(ring, L.text('1939', F['cond'], r * .40, x, y + r * .22, 'mm'))
        ring = np.maximum(ring, L.text('6 PM', F['cond'], r * .2, x, y + r * .80, 'mm'))
    if lines:
        for i in range(6):
            yy = y + (i - 2.5) * r * .27
            x0 = x + math.sqrt(max(0, r * r - (yy - y) ** 2)) + r * .1
            ring = np.maximum(ring, L.stroke(wave(x0, x1 or x + r * 3.4, yy, r * .07, 2.6, i * .3), r * (.055 if big else .11)))
    print_on(L, m, ring, col, a, seed=17, wear=.6 if big else .0)


def stamp3(L, x, y, w, seed=0, value='3', col=PLUM, flip=False, night=False):
    """Three cents, plum: a train comes out of a wave. `value` 15: the pier, deep blue."""
    h = w * 1.18
    S = lambda pts: [(x + (w - a * w if flip else a * w), y + (h - b * h if flip else b * h)) for a, b in pts]
    paper = L.poly(S([(0, 0), (1, 0), (1, 1), (0, 1)]))
    n = 9
    holes = np.zeros_like(L.a)
    rr = w / n * .30
    for i in range(n + 1):
        for a, b in ((i / n, 0), (i / n, 1), (0, i / n), (1, i / n)):
            holes = np.maximum(holes, L.circle(*S([(a, b)])[0], rr))
    m = np.clip(paper - holes, 0, 1)
    L.fill(L.blur(L.shift(m, w * .02, w * .03), w * .03), INK, .35)
    L.fill(m, hx('#f8f0dc'))
    pic = L.poly(S([(.1, .09), (.9, .09), (.9, .91), (.1, .91)]))
    L.fill(pic, col)
    li, lo = mix(col, hx('#fff0e0'), .72), mix(col, INK, .45)
    sea = L.poly(S([(.1, .60)] + [(.1 + .8 * i / 40, .58 + .025 * math.sin(i * .9)) for i in range(41)] + [(.9, .80), (.1, .80)])) * pic
    for i in range(5):                                                                              # the sky, engraved
        L.fill(L.stroke(S([(.1, .16 + i * .055), (.9, .16 + i * .055)]), w * .012) * pic, li, .5)
    if value == '3':
        L.fill(L.circle(*S([(.70, .27)])[0], w * .10), li)
        L.fill(sea, lo)
        L.fill(L.poly(S([(.16, .70)] + bez((.16, .70), (.10, .34), (.44, .28)) + bez((.44, .28), (.58, .30), (.54, .40)) + bez((.54, .40), (.36, .40), (.44, .70)))) * pic, li)      # the wave
        L.fill(L.poly(S([(.34, .70), (.40, .50), (.60, .44), (.80, .46), (.86, .56), (.86, .72), (.34, .74)])) * pic, lo)
        L.fill(L.poly(S([(.36, .69), (.42, .52), (.60, .465), (.78, .48), (.835, .57), (.835, .69)])) * pic, hx('#f4dcc0'))
        for a in (.47, .575, .68):
            L.fill(L.poly(S([(a, .52), (a + .075, .505), (a + .075, .595), (a, .605)])) * pic, lo)
        L.fill(L.circle(*S([(.81, .625)])[0], w * .035), hx('#ffe08a'))
        for i in range(3):
            L.fill(L.stroke(S([(.12 + .8 * j / 30, .74 + i * .03 + .012 * math.sin(j + i)) for j in range(31)]), w * .014) * pic, li, .8)
    else:
        L.fill(sea, lo)
        for a in (.24, .36, .48, .60):
            L.fill(L.stroke(S([(a, .54), (a, .74)]), w * .025), li)
        L.fill(L.poly(S([(.16, .50), (.72, .50), (.72, .55), (.16, .55)])), li)
        L.fill(L.poly(S([(.46, .50), (.46, .38), (.56, .28), (.66, .38), (.66, .50)])), li)
        L.fill(L.circle(*S([(.27, .27)])[0], w * .07), li)
    if not flip:
        L.fill(L.text(value, F['slab'], h * (.15 if w > 12 else .19), x + w * (.76 if w > 12 else .5), y + h * .845, 'mm'), hx('#fff4e0'))
        if w > 12:
            L.fill(L.text('CENTS', F['cond'], h * .10, x + w * .40, y + h * .855, 'mm'), hx('#fff4e0'))
            L.fill(L.text('BELLWETHER', F['cond'], h * .075, x + w * .5, y + h * .128, 'mm', w * .012), hx('#fff4e0'))
    else:
        t = L.text(value, F['slab'], h * .17, x + w * .71, y + h * .155, 'mm')
        im = Image.fromarray((t * 255).astype(np.uint8)).rotate(180, center=((x + w * .71) * L.ss, (y + h * .155) * L.ss))
        L.fill(np.asarray(im, np.float32) / 255, hx('#fff4e0'))
    return m


# ------------------------------------------------------------------------------------------------ Ticket No. 1
def ticket(hole=False):
    L = U(132, 58, 3, 3)
    m = sheet(L, outline_pts(2.4, 1.8, 128.6, 54.6, 4, .12, (2.8, 2.2, 5.0, 3.2)), '#eddcb0', 40, 420, .36, 1.7)
    waves = np.zeros_like(L.a)                                                                      # the frame: the sea, all the way round
    for k, a in ((0, .75), (2.1, .45)):
        for y in (5.6 + k, 50.8 - k):
            waves = np.maximum(waves, L.stroke(wave(6 + k, 125 - k, y, .85, 17, 0 if k == 0 else 1.6, 340), a))
        for x in (6.2 + k, 124.8 - k):
            waves = np.maximum(waves, L.stroke([(px, py) for py, px in wave(5.6 + k, 50.8 - k, x, .85, 6, 0, 160)], a))
    print_on(L, m, waves, LINE_BLUE, .92, 7, .5)
    ink = lambda t, f, s, x, y, col=LINE_BLUE, an='mm', sp=0.0, seed=9: print_on(L, m, L.text(t, F[f], s, x, y, an, sp), col, .95, seed, .32)
    ink('LINE 4. SEA EXTENSION.', 'bebas', 5.8, 52, 12.6, sp=.75)
    ink('LAMPLIGHT PIER', 'lime', L.fit('LAMPLIGHT PIER', 'lime', 10, 78), 52, 19.8, mix(LINE_BLUE, INK, .45), sp=.15)
    print_on(L, m, L.rect(12, 24.8, 92, 25.3), LINE_BLUE, .9, 3)
    ink('GOOD FOR ONE CHILD, ONE WAY', 'cond', 5.3, 52, 29.0, sp=.4)
    ink('SEPTEMBER 2, 1939', 'bebas', 5.0, 12.4, 35.0, an='lm', sp=.4)
    ink('15 CENTS', 'bebas', 5.0, 91.6, 35.0, an='rm', sp=.4)
    print_on(L, m, L.rect(12, 48.0, 92, 48.35), LINE_BLUE, .7, 3)
    for x in (95.0, 96.4):                                                                          # the part with the number
        print_on(L, m, np.maximum.reduce([L.rect(x, y, x + .5, y + 1.2) for y in np.arange(9.6, 47, 2.2)]), LINE_BLUE, .8, 4)
    ink('No.', 'abril', 8.4, 109.4, 13.6, STAMP_RED)
    ink('1', 'abril', 27, 109.4, 28.4, STAMP_RED, seed=22)
    # her name, in ink, by the man at the window
    nm = L.text('Miss G. Crane', F['script'], 11.2, 52, 41.9, 'mm')
    im = Image.fromarray((nm * 255).astype(np.uint8)).rotate(1.6, Image.BICUBIC, center=(52 * L.ss, 41.9 * L.ss))
    nm = np.asarray(im, np.float32) / 255
    L.fill(L.blur(nm, .5) * m, INK_BLUE, .16)
    L.fill(nm * m * (.86 + .14 * noise(L, 3, 8)), hx('#1f2f66'), .96)
    fold(L, m, (65.6, -2), (64.6, 60), 1.1, 11, .85, 12)                                            # folded once, smoothed out many times
    fold(L, m, (128, 40), (114, 56), .55, 3, .3, 14)                                                 # the corner that went into the pocket first
    X, Y = L.coords()
    shade(L, m, -.13 * np.exp(-(((X - 24) / 9) ** 2 + ((Y - 47) / 6) ** 2)) * (1 + noise(L, 2, 31)))   # a thumb, small, 1939
    shade(L, m, .05 * np.clip(1 - np.hypot(X - 30, Y - 8) / 60, 0, 1))
    if hole:                                                                                        # punched on the way, in the shape of a fish
        fx, fy = 109.0, 44.2
        fish = np.clip(L.poly(bez((fx - 6.4, fy), (fx - 1.6, fy - 4.6), (fx + 3.0, fy)) + bez((fx + 3.0, fy), (fx - 1.6, fy + 4.6), (fx - 6.4, fy))) + L.poly([(fx + 1.8, fy), (fx + 6.0, fy - 3.0), (fx + 5.0, fy), (fx + 6.0, fy + 3.0)]), 0, 1)
        fish = np.clip(fish - L.poly([(fx - 6.8, fy + .2), (fx - 4.6, fy + .1), (fx - 6.6, fy + 1.3)]), 0, 1)
        rim = np.clip(L.dil(fish, .5) - fish, 0, 1)
        L.fill(rim, hx('#fff8e2'), .9)
        L.fill(rim * np.clip(L.shift(fish, -.4, -.5), 0, 1), hx('#6a4a30'), .7)
        L.erase(fish)
        L.under(np.clip(fish - L.shift(fish, .7, .9), 0, 1), hx('#140c18'), .5)                        # the thickness of the card
    return L.image()


# ------------------------------------------------------------------------------------------------ the envelope of 1939
def envelope(back=False):
    L = U(260, 160, 3, 2)
    m = sheet(L, outline_pts(3, 2.6, 256, 155, 9, .22, (1.6, 1.8, 2.2, 8.5)), '#e4cd9c', 60, 900, .42, 2.0)
    X, Y = L.coords()
    if not back:
        # seams of the back show through
        for p in ([(3, 155), (112, 72), (256, 155)], [(3, 3), (129, 92), (256, 3)]):
            shade(L, m, -.07 * L.blur(L.stroke(p, 1.4), .6))
        stamp3(L, 211, 11, 34)
        postmark(L, m, 158, 35, 24, hx('#2c2836'), .78, x1=223)
        for y in (80, 97, 114):                                                                      # three lines, faint, for whoever cannot write straight
            print_on(L, m, L.rect(92, y + 4.5, 226, y + 4.8), hx('#8a6a4a'), .35, 3)
        print_on(L, m, L.text('FIRST MAIL TO THE SEA', F['bebas'], 7.4, 14, 15, 'lm', .6), LINE_BLUE, .85, 6)
        print_on(L, m, L.stroke(wave(14, 78, 21.6, .9, 9, 0, 160), .7), LINE_BLUE, .8, 6)
    else:
        shade(L, m, noise(L, 40, 71) * .05)
        body = L.poly([(3, 155), (118, 70), (142, 70), (256, 155)]) * m
        shade(L, m, .05 * body - .22 * L.blur(L.stroke([(3, 155), (118, 70), (142, 70), (256, 155)], .8), .5))
        flap = L.poly([(3, 2.6)] + bez((3, 2.6), (60, 52), (118, 91)) + bez((118, 91), (129.5, 98), (141, 91)) + bez((141, 91), (200, 52), (256, 2.6)))
        shade(L, m, -.5 * L.blur(L.shift(flap, .8, 1.8), 1.4) * (1 - flap))
        L.fill(np.clip(L.dil(flap, .4) - flap, 0, 1) * m * (Y > 4.6), hx('#6a4c30'), .8)
        shade(L, flap * m, .10 - .0009 * Y + noise(L, 18, 77) * .04)
        shade(L, flap * m, .4 * np.clip(L.shift(flap, 0, -.9) * 0 + flap - L.shift(flap, 0, -.8), 0, 1))
        shade(L, m, -.10 * L.blur(L.stroke([(60, 45), (118, 85.6), (141, 85.6), (200, 45)], 2.0), 1.2))     # where the gum is
        # the vignette: a small train under a big wave, and the promise
        ink = lambda k, col=LINE_BLUE, a=.9: print_on(L, m, k, col, a, 33, .4)
        ink(L.text('FIRST MAIL TO THE SEA.', F['lime'], 11.2, 129.5, 117.5, 'mm', .3), mix(LINE_BLUE, INK, .35))
        ink(L.text('THE BEARER RIDES FREE ON OPENING DAY.', F['cond'], 7.4, 129.5, 129.0, 'mm', .55))
        ink(L.stroke(wave(66, 193, 137.4, 1.1, 14, 0, 300), .9))
        ink(L.stroke(wave(82, 177, 141.4, 1.1, 10.5, 1.4, 260), .6))
        for k in (-1, 1):
            ink(L.poly(star_pts(129.5 + k * 75, 128.6, 2.6, 1.1, 5)), STAMP_RED)
        g = L.rect(96, 20, 163, 60)                                                                    # on the flap
        w = L.poly([(100, 58)] + bez((100, 58), (96, 24), (122, 20)) + bez((122, 20), (133, 21), (130, 31)) + bez((130, 31), (118, 27), (118, 40)) + bez((118, 40), (118, 52), (124, 58)))
        ink(w)
        for r in range(3):
            L.fill(L.stroke(bez((104 + r * 4, 57), (101 + r * 4.4, 32 + r * 3), (121 + r, 24.6 + r * 2.4)), .7) * m, hx('#e8d4a8'), .9)
        tr = L.poly([(118, 57), (122, 44), (134, 40.4), (150, 41), (157, 47), (157, 57)])
        ink(np.clip(tr - np.maximum.reduce([L.rect(x, 45.4, x + 5, 50.4, r=.6) for x in (126.5, 134, 141.5)]) - L.circle(152.6, 52.4, 1.7), 0, 1), mix(LINE_BLUE, INK, .3))
        ink(L.rect(100, 58.4, 160, 59.2))
    # water that did not get in: one corner has gone soft (lower left), and the paper is a little wavy
    d = np.hypot((X - 3) * .9, (Y - 155) * 1.05) + noise(L, 7, 81) * 3.4
    shade(L, m, -.16 * np.clip(1 - d / 40, 0, 1) ** .5 * (d < 40) - .22 * np.exp(-((d - 39) / 1.1) ** 2))
    fold(L, m, (3, 133), (27, 155), .6, 5, .5, 83)
    shade(L, m, .055 * np.sin((X + .4 * Y) / 13 + noise(L, 30, 91) * 1.6))
    fold(L, m, (201, -3), (204, 163), .22, 14, .1, 85)
    return L.image()


def reply():
    """The cream card of Miss Crane, with a stamp of 1988. The text is the game's."""
    L = U(240, 160, 3, 2)
    m = sheet(L, outline_pts(3, 2.6, 236, 155, 21, .08, (2.4, 2.4, 2.8, 2.4)), '#f7eed6', 100, 420, .14, 2.0, .022)
    X, Y = L.coords()
    edge = np.clip(m - L.ero(m, 1.5), 0, 1)                                                            # gilt, most of it gone
    left = np.clip(noise(L, 9, 101) * 1.1 + noise(L, 2.2, 102) * .7 + .25, 0, 1)
    L.fill(edge * left, hx('#c8963a'), .9)
    L.fill(edge * left * (noise(L, 5, 103) > .25), hx('#ffe6a0'), .8)
    fr = np.clip(L.rect(7.6, 7.2, 231.4, 150.4, r=1) - L.rect(8.1, 7.7, 230.9, 149.9, r=1), 0, 1)
    print_on(L, m, fr, hx('#b08a4a'), .6, 11)
    # stamp of 1988: the big wheel, twenty-five cents
    x, y, w, h = 194, 14, 30, 36
    holes = np.zeros_like(L.a)
    for i in range(10):
        for q in ((x + w * i / 9, y), (x + w * i / 9, y + h)):
            holes = np.maximum(holes, L.circle(*q, .95))
        for q in ((x, y + h * i / 9), (x + w, y + h * i / 9)):
            holes = np.maximum(holes, L.circle(*q, 1.1))
    st = np.clip(L.rect(x, y, x + w, y + h) - holes, 0, 1)
    L.fill(L.blur(L.shift(st, .5, .8), .7), INK, .35)
    L.fill(st, (255, 253, 246))
    pic = L.rect(x + 2.6, y + 2.6, x + w - 2.6, y + h - 2.6)
    L.lin(pic, hx('#2e4a8c'), hx('#f0906a'), (0, y), (0, y + h))
    cx, cy = x + w / 2, y + 15.4
    for r, t in ((9.4, .9), (7.6, .45)):
        L.fill(np.clip(L.circle(cx, cy, r) - L.circle(cx, cy, r - t), 0, 1), hx('#fff2d0'))
    for i in range(12):
        a = i * math.pi / 6 + .1
        L.fill(L.stroke([(cx, cy), (cx + 9.2 * math.cos(a), cy + 9.2 * math.sin(a))], .35), hx('#fff2d0'))
        L.fill(L.circle(cx + 9.4 * math.cos(a), cy + 9.4 * math.sin(a), 1.15), (hx('#ffd84a'), hx('#ff6a5a'), hx('#7ae0d0'))[i % 3])
    for s in (-1, 1):
        L.fill(L.stroke([(cx, cy), (cx + s * 6, y + 29.4)], .9), hx('#fff2d0'))
    L.fill(L.rect(x + 2.6, y + 28.8, x + w - 2.6, y + h - 2.6), hx('#3a2a50'))
    L.word('25', 'slab', 5.0, x + 8.4, y + 31.2, hx('#ffe6a0'))
    L.word('BELLWETHER', 'cond', 2.9, x + 19.0, y + 31.3, hx('#ffe6a0'))
    postmark(L, m, 178, 40, 13, hx('#2c2836'), .5, x1=222, big=False)
    L.word('1988', 'cond', 7, 178, 40, hx('#2c2836'), a=.55)
    fold(L, m, (118, -2), (119, 162), .45, 16, .25, 105)
    return L.image()


def note():
    """A message of the line: telegram green, capitals; the inspectors write as they speak. The text is the game's."""
    L = U(200, 120, 3, 2)
    e = outline_pts(3, 2.6, 196, 115, 33, .15, (1.4, 1.4, 1.8, 1.4))
    r = np.random.default_rng(5)                                                                      # torn off the block at the top
    top = [(3 + 193 * i / 90, 2.6 + (.9 * r.random() if i % 2 else 0)) for i in range(91)]
    m = sheet(L, top + [p for p in e if p[1] > 6], '#b9d3a4', 120, 520, .34, 2.0)
    g, dark = hx('#2f6a4c'), hx('#1d4b3d')
    for i in range(33):
        L.erase(L.circle(6.4 + i * 5.86, 6.3, .55))
    k = lambda q, c=g, a=.9: print_on(L, m, q, c, a, 41, .35)
    k(L.rect(10, 10.6, 189, 26.4, r=1.2), dark)
    L.word('LINE 4', 'deco', 11.5, 15, 18.7, hx('#e2efcf'), 'lm', a=.95)
    L.word('MESSAGE', 'bebas', 10.4, 184, 19.1, hx('#e2efcf'), 'rm', a=.95, spacing=1.4)
    x, y = 99, 18.5                                                                                    # the shell of the line
    for i in range(7):
        a = math.radians(-90 + (i - 3) * 23)
        L.fill(L.poly([(x, y + 4.4), (x + 7.4 * math.cos(a - .16), y + 3.6 + 7.4 * math.sin(a - .16)), (x + 8.0 * math.cos(a), y + 3.6 + 8.0 * math.sin(a)), (x + 7.4 * math.cos(a + .16), y + 3.6 + 7.4 * math.sin(a + .16))]), hx('#e2efcf'), .95)
    k(np.clip(L.rect(10, 30, 189, 109, r=1) - L.rect(10.6, 30.6, 188.4, 108.4, r=1), 0, 1))
    for i in range(4):
        k(L.rect(14, 53 + i * 15.6, 185, 53.4 + i * 15.6), g, .45)
    k(L.text('PLEASE READ STANDING.', F['cond'], 4.2, 185, 33.9, 'rm', .3))
    k(L.text('FORM 12. KEEP DRY.', F['cond'], 4.2, 14, 33.9, 'lm', .3))
    fold(L, m, (-2, 60.5), (202, 61.5), .8, 12, .35, 45)
    fold(L, m, (133, -2), (132, 122), .4, 10, .2, 47)
    return L.image()


def program():
    """The tent's program: yellow, red ink, and every evening one letter too many. The names are the game's."""
    L = U(160, 214, 3, 2)
    m = sheet(L, outline_pts(3, 2.6, 156, 209, 51, .2, (2, 3.4, 2.4, 1.8)), '#f8cf4c', 140, 620, .30, 2.0)
    red, deep = hx('#c8281e'), hx('#7a1418')
    k = lambda q, c=red, a=.95, s=61: print_on(L, m, q, c, a, s, .4)
    k(np.clip(L.rect(8, 8, 151, 203.6, r=2) - L.rect(9.8, 9.8, 149.2, 201.8, r=1.4), 0, 1))
    k(np.clip(L.rect(11, 11, 148, 200.6, r=1.2) - L.rect(11.5, 11.5, 147.5, 200.1, r=1.2), 0, 1))
    for w, x, y, an in (('THE BIG TOP', 79.5, 22.6, 0), ('PROGRAM', 72.0, 40.4, 0), ('M', 135.6, 41.2, 13)):       # one letter too many, every evening
        q = L.text(w, F['rye'], 17.5, x, y, 'mm', .4 if an == 0 else 0.0)
        if an:
            q = np.asarray(Image.fromarray((q * 255).astype(np.uint8)).rotate(-an, Image.BICUBIC, center=(x * L.ss, y * L.ss)), np.float32) / 255
        k(L.shift(q, .9, 1.0), deep, .85, 63)
        k(q, red, 1, 65)
    k(L.text('THIS EVENING, NO.', F['cond'], 7.2, 92, 53.2, 'rm', .3), deep)
    k(L.rect(96, 58.6, 142, 59.2), deep)
    for i in range(6):                                                                                # six lines for six names
        y = 88 + 17 * i
        k(L.poly(star_pts(15.8, y - 6, 2.3, 1.0, 5)))
        d = np.zeros_like(L.a)
        for x in np.arange(20.5, 143, 2.1):
            d = np.maximum(d, L.circle(x, y, .34))
        k(d, deep)
    k(L.rect(20, 65.4, 139, 66.0)); k(L.poly([(79.5, 63), (82.5, 65.7), (79.5, 68.4), (76.5, 65.7)]))
    # a lion who has read it already
    k(L.poly([(12, 200), (12, 184)] + [(12 + 136 * i / 8 + (0 if j else 0), 184 + (5 if j else 0)) for i in range(9) for j in (0,)] + [(148, 200)]) * L.rect(11.5, 184, 147.5, 200.1), red)
    L.word('HATS WILL BE RETURNED.', 'cond', 8.2, 79.5, 192.4, hx('#ffe28a'), spacing=.5)
    fold(L, m, (-2, 105), (162, 107), .9, 14, .5, 67)
    fold(L, m, (80, -2), (79, 216), .55, 12, .4, 69)
    X, Y = L.coords()
    d = np.hypot(X - 130, Y - 178) + noise(L, 6, 73) * 1.0                                               # somebody put a paper cup on it
    shade(L, m, -.20 * np.exp(-((d - 13) / .8) ** 2) * (.6 + .4 * noise(L, 14, 75)))
    return L.image()


# ------------------------------------------------------------------------------------------------ twelve letters
def hand(L, m, lines, font, size, col, x=8.2, y=9.4, step=2.9, rot=0.0, jit=0.0, seed=0, a=1.0, squash=1.0, most=21.5):
    r = np.random.default_rng(seed)
    for i, t in enumerate(lines):
        yy = y + i * step
        size = L.fit(t, font, size, most)
        if jit:
            cx = x
            for ch in t:
                L.word(ch, font, size, cx, yy + (r.random() - .5) * jit, col, 'lm', a, rot + (r.random() - .5) * jit * 14, on=m)
                cx += L.wide(ch, font, size) * squash
        else:
            L.word(t, font, size, x, yy, col, 'lm', a, rot, on=m)


def letter(n):
    L = U(28, 18, 4, 5)
    tint = {7: '#f0e6c8', 11: '#e8dcb8'}.get(n, '#e4cd9c')
    m = L.poly(outline_pts(1.4, 1.4, 26.6, 16.6, 70 + n, .05, (.7, .7, .8, 1.6)))
    L.fill(m, tint)
    shade(L, m, noise(L, 6, n) * .06 + noise(L, .5, n + 40) * .03)
    shade(L, m, -.09 * L.stroke([(1.4, 1.8), (14, 10.4), (26.6, 1.8)], .35))
    X, Y = L.coords()
    d = np.hypot(X - 1.4, Y - 16.6) + noise(L, 1.6, n + 60) * .5
    if n != 11:
        shade(L, m, -.15 * (d < 4.4) * np.clip(1 - d / 4.4, 0, 1) ** .5 - .16 * np.exp(-((d - 4.3) / .2) ** 2))
    shade(L, m, .5 * np.clip(m - L.shift(m, .35, .4), 0, 1) - .3 * np.clip(m - L.shift(m, -.5, -.6), 0, 1))
    k = lambda q, col, a=1.0: L.fill(np.clip(q, 0, 1) * m, col, a)
    dark = hx('#2c2836')
    if n == 11:
        stamp3(L, 19.8, 2.4, 5.2, value='15', col=hx('#1f3f88'))
    else:
        stamp3(L, 19.8, 2.4, 5.2, flip=n == 8)
    if n not in (8, 10):
        postmark(L, m, 15.0, 5.0, 2.7, dark, .55, x1=22.4, big=False)
    if n == 1:                                                                                      # the Board of Health owns a stamp, and an opinion
        hand(L, m, ['MISS D. KESSLER', '37 KETTLE ST.'], 'cond', 3.5, hx('#6a3a9c'), 3.4, 10.4, 3.6, 0, .28, 1)
        q = L.text('URGENT', F['stencil'], 3.4, 8.8, 5.1, 'mm') + np.clip(L.rect(2.3, 2.9, 14.9, 7.3, r=.4) - L.rect(2.75, 3.35, 14.45, 6.85, r=.2), 0, 1)
        im = Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).rotate(7, Image.BICUBIC, center=(8.6 * L.ss, 5 * L.ss))
        k(np.asarray(im, np.float32) / 255, hx('#e8608c'), .9)
    elif n == 2:                                                                                    # typed; the e jumps
        for i, t in enumerate(('Motorman Bell', 'Line 4')):
            for j, ch in enumerate(t):
                L.word(ch, 'type', 2.75, 3.0 + j * 1.27, 9.8 + i * 3.3 - (.8 if ch == 'e' else 0), hx('#1e1a2a'), 'lm', on=m)
        t = L.ellipse(22.2, 12.6, 2.9, 3.7, 24)                                                         # and a thumb with oil on it
        k(t, hx('#2a2024'), .55)
        for i in range(4):
            q = np.clip(L.ellipse(22.2, 12.9, 2.5 - i * .66, 3.2 - i * .84, 24) - L.ellipse(22.2, 12.9, 2.24 - i * .66, 2.94 - i * .84, 24), 0, 1)
            k(q * t, hx('#d8b888'), .75)
    elif n == 3:                                                                                    # pencil, pressed hard
        hand(L, m, ['BEN', 'BRICKROW LANE'], 'marker', 3.6, hx('#3c3c46'), 3.0, 9.0, 4.2, 0, .3, 3, squash=.93, most=20)
        dust = np.clip(noise(L, .7, 5) * .7 + noise(L, 2.2, 6) * .5 + .25, 0, 1)
        f = np.exp(-((X - 21.4 - .16 * (Y - 9)) / 1.9) ** 2)
        k(f * dust, (255, 255, 255), 1.0)
        shade(L, m, -.4 * np.exp(-((X - 21.4 - .16 * (Y - 9)) / .16) ** 2))
    elif n == 4:                                                                                    # schoolboy script; the dot on the i is a flower
        L.word('Miss Vera', 'script', 5.6, 3.4, 10.0, hx('#24428c'), 'lm', on=m)
        L.word('6 Velvet Street', 'script', 3.3, 3.8, 14.0, hx('#24428c'), 'lm', on=m)
        x, y = 8.2, 7.1
        L.fill(L.circle(x, y, 1.55), tint)
        for i in range(5):
            a = i * 1.2566
            k(L.circle(x + .95 * math.sin(a), y - .95 * math.cos(a), .72), hx('#e84a6a'))
        k(L.circle(x, y, .55), hx('#ffd84a'))
    elif n == 5:                                                                                    # violet ink, thin nerves, and the ring of a medicine glass
        hand(L, m, ['The Pharmacist', 'Marquee Strip'], 'oleo', 3.2, hx('#8a3ab8'), 3.0, 10.0, 3.5, most=13.2)
        q = np.clip(L.circle(20.6, 12.0, 3.7) - L.circle(20.6, 12.0, 3.05), 0, 1)
        k(q * np.clip(.8 + .5 * noise(L, 2, 8), 0, 1), hx('#7a4a24'), .8)
        k(L.circle(20.6, 12.0, 3.05), hx('#a06a30'), .16)
    elif n == 6:                                                                                    # a carpenter's hand
        hand(L, m, ['BIANCHI', '& SON, FISH'], 'rock', 2.3, hx('#7a4420'), 3.0, 9.4, 4.0, -1, most=14.5)
        s = L.poly(bez((18.2, 13.2), (18.4, 9.0), (21.6, 9.2)) + bez((21.6, 9.2), (25.0, 9.8), (24.4, 13.4)) + bez((24.4, 13.4), (21.4, 16.8), (18.2, 13.2)))
        L.fill(np.clip(L.dil(s, .35) - s, 0, 1) * m, hx('#3a5a78'))                                       # one scale. The eel's
        L.lin(s * m, hx('#e0fbff'), hx('#78a8d0'), (19, 9), (23.6, 15))
        for i in range(3):
            k(L.stroke(bez((19.2 + i * .5, 13.4 - i * .4), (21.4, 10.6 + i * 1.5), (23.8 - i * .4, 13.4 - i * .3)), .28) * s, hx('#4a7098'))
        k(L.ellipse(20.4, 10.8, .8, .5, -30), (255, 255, 255))
    elif n == 7:                                                                                    # printed, and proud of it
        L.word('The Canteen', 'abril', L.fit('The Canteen', 'abril', 4, 14.2), 3.0, 10.2, hx('#23202c'), 'lm', on=m)
        L.word('Foundry Yard', 'abril', L.fit('Foundry Yard', 'abril', 3, 13), 3.0, 13.9, hx('#23202c'), 'lm', on=m)
        sx, sy = 21.6, 11.8
        seal = L.poly([(sx + (3.7 + .35 * (i % 2)) * math.cos(i * math.pi / 16), sy + (3.7 + .35 * (i % 2)) * math.sin(i * math.pi / 16)) for i in range(32)])
        L.fill(np.clip(L.dil(seal, .3) - seal, 0, 1), hx('#5a3410'))
        L.bare(seal, '#e8b43a', .6, .4)
        L.fill(np.clip(L.circle(sx, sy, 2.9) - L.circle(sx, sy, 2.65), 0, 1), hx('#a86e20'))
        q = lambda p: turn(p, 38, sx, sy)
        L.fill(L.stroke(q([(sx, sy - 2.2), (sx, sy + .4)]), .55), hx('#6a3c14'))
        L.fill(L.stroke(q([(sx - .6, sy - 2.2), (sx + .6, sy - 2.2)]), .5), hx('#6a3c14'))
        L.fill(L.poly(q([(sx - .95, sy + .2), (sx + .95, sy + .2), (sx + .8, sy + 1.6), (sx, sy + 2.4), (sx - .8, sy + 1.6)])), hx('#6a3c14'))
    elif n == 8:                                                                                    # generous, with other people's money
        L.word('Mrs. O. Vance', 'pacifico', L.fit('Mrs. O. Vance', 'pacifico', 4.5, 16.4), 2.7, 7.4, hx('#1f2f66'), 'lm', rot=-9, on=m)
        q = np.clip(L.rect(8.6, 10.6, 25.4, 15.4, r=.3) - L.rect(9.0, 11.0, 25.0, 15.0, r=.2), 0, 1) + L.text('POSTAGE DUE', F['cond'], 2.9, 17, 12.1, 'mm', .1) + L.text('3 CENTS', F['cond'], 2.4, 17, 14.1, 'mm', .1)
        im = Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).rotate(4, Image.BICUBIC, center=(17 * L.ss, 13 * L.ss))
        k(np.asarray(im, np.float32) / 255, hx('#d02a24'), .95)
    elif n == 9:                                                                                    # round, careful, corrected
        L.word("Strand's Circus", 'lobster', L.fit("Strand's Circus", 'lobster', 3.7, 13.2), 11.8, 9.3, hx('#2a5a6a'), 'lm', on=m)
        L.word('wherever it is', 'lobster', 2.7, 11.8, 13.0, hx('#2a5a6a'), 'lm', on=m)
        k(L.stroke([(12.0, 14.8), (13.2, 14.4), (14.4, 14.9), (15.8, 14.4)], .3), hx('#2a5a6a'))
        k(L.stroke([(20.2, 14.7), (21.6, 14.6), (22.8, 14.8)], .3), hx('#2a5a6a'))
        x, y, wax, mane, br = 4.9, 10.6, hx('#f8b830'), hx('#e0601c'), hx('#5a2a14')                    # Edwin's lion, in crayon
        k(L.stroke(bez((9.6, 12.4), (12.0, 13.4), (11.0, 10.4)), .55), wax); k(L.circle(11.0, 10.2, .7), mane)
        k(L.ellipse(7.4, 12.8, 2.9, 1.5), wax)
        for q in (5.2, 6.6, 8.4, 9.6):
            k(L.stroke([(q, 13.4), (q, 15.4)], .75), wax)
        for i in range(15):
            a = i * math.pi / 7.5
            k(L.stroke([(x + 1.4 * math.cos(a), y + 1.4 * math.sin(a)), (x + 2.7 * math.cos(a + .25), y + 2.7 * math.sin(a + .25))], .85), mane)
        for e in (-1, 1):
            k(L.circle(x + e * 1.35, y - 1.45, .62), wax)
        k(L.circle(x, y, 1.75), wax)
        for e in (-1, 1):
            k(L.circle(x + e * .68, y - .45, .27), br)
            for d in (0, .5):
                k(L.stroke([(x + e * .7, y + .55 + d * .6), (x + e * 1.9, y + .4 + d)], .16), br)
        k(L.poly([(x - .42, y + .1), (x + .42, y + .1), (x, y + .6)]), br)
        k(L.stroke(bez((x - .7, y + .8), (x - .3, y + 1.3), (x, y + .6)) + bez((x, y + .6), (x + .3, y + 1.3), (x + .7, y + .8)), .24), br)
    elif n == 10:                                                                                   # a window, a rocket, a lie
        win = L.rect(3.0, 10.2, 14.6, 15.0, r=.8)
        L.fill(np.clip(L.dil(win, .35) - win, 0, 1), hx('#8a6a3a'))
        L.fill(win, hx('#fbfaf4'))
        L.word('Masters Pereira', 'type', L.fit('Masters Pereira', 'type', 2, 10.4), 3.6, 11.9, hx('#2c2836'), 'lm', on=win)
        L.word('Floodgate Road', 'type', L.fit('Masters Pereira', 'type', 2, 10.4), 3.6, 13.7, hx('#2c2836'), 'lm', on=win)
        L.fill(win * L.poly([(3, 10), (7, 10), (4.4, 15), (3, 15)]), hx('#a8d8f0'), .5)
        q = lambda p: turn(p, 34, 20.4, 11.4)
        k(L.poly(q([(19.4, 14.0), (21.4, 14.0), (20.4, 18.0)])), hx('#ffb020'))
        for s in (-1, 1):
            k(L.poly(q([(20.4 + s * 1.0, 11.6), (20.4 + s * 2.4, 14.4), (20.4 + s * .9, 13.8)])), hx('#2a5aa8'))
        r = L.poly(q(bez((20.4, 6.0), (22.4, 8.4), (21.6, 14.0)) + bez((19.2, 14.0), (18.4, 8.4), (20.4, 6.0))))
        L.fill(np.clip(L.dil(r, .3) - r, 0, 1) * m, INK)
        k(r, hx('#e0382c'))
        k(L.circle(*q([(20.4, 9.8)])[0], .7), hx('#d8f4ff'))
        L.word('IT WORKS', 'bungee', L.fit('IT WORKS', 'bungee', 3.1, 14.6), 2.6, 6.2, hx('#e0382c'), 'lm', rot=-6, on=m)
    elif n == 11:                                                                                   # as if drawn with a ruler
        for i, t in enumerate(('MISS B. STRAND', 'THE CAROUSEL')):
            L.word(t, 'poiret', L.fit('MISS B. STRAND', 'poiret', 3.4, 16.4), 3.4, 10.2 + i * 3.3, hx('#182c70'), 'lm', on=m)
            L.word(t, 'poiret', L.fit('MISS B. STRAND', 'poiret', 3.4, 16.4), 3.6, 10.2 + i * 3.3, hx('#182c70'), 'lm', on=m)
            k(L.rect(3.4, 11.7 + i * 3.3, 20.4, 11.85 + i * 3.3), hx('#182c70'))
        x, y = 24.0, 13.9                                                                              # a corner turned over: something is on the back
        for p in ([(26.6, 11.2), (26.6, 16.6), (21.2, 16.6)],):
            L.erase(L.poly([(26.9, 11.2), (26.9, 16.9), (21.2, 16.9)]))
        c = L.poly([(26.5, 11.3), (21.3, 16.5), (21.7, 11.7)])
        L.fill(np.clip(L.dil(c, .3) - c, 0, 1) * L.a, hx('#5a4428'))
        L.fill(c, hx('#f8f0d8'))
        L.word('NOT YET', 'cond', 1.9, 23.0, 13.0, hx('#182c70'), rot=-45, on=c)
    elif n == 12:                                                                                   # two lines in pencil, rubbed out, and the name of the sender is a window
        for y in (10.7, 14.4):
            k(L.rect(3.0, y, 21, y + .22) * np.clip(.6 + noise(L, 1.4, 4), 0, 1), hx('#8a8078'), .8)
            shade(L, m, .10 * L.rect(2.6, y - .5, 21.6, y + .8))
        hand(L, m, ['WHOEVER LIVES', 'IN MY ROOM'], 'brush', 3.6, hx('#2a55b0'), 3.0, 9.4, 3.7, 0, .4, 12, squash=.98, most=17)
        x, y = 2.9, 2.6
        L.fill(L.rect(x, y, x + 5.0, y + 4.6), hx('#ffe48a'))
        for p in ([(x, y), (x + 5.0, y + .1), (x + 4.9, y + 4.6), (x + .1, y + 4.5), (x, y)], [(x + 2.5, y), (x + 2.5, y + 4.5)], [(x, y + 2.2), (x + 5, y + 2.3)], [(x - .6, y + 4.9), (x + 5.7, y + 4.8)]):
            k(L.stroke(p, .5), hx('#2a55b0'))
    L.outline(.85, INK)
    return L.image()


# ------------------------------------------------------------------------------------------------ the sky over the Neon Mile
def stars():
    """A town's lamps that are out for a minute: they stand where windows stood, closest over the strip, and a soft band goes through."""
    W, H = 1280, 480
    r = np.random.default_rng(1988)
    a = np.zeros((H, W), np.float32)
    c = np.zeros((H, W, 3), np.float32)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    mid = lambda x: 330 - .235 * x + 26 * np.sin(x / 210)
    soft = lambda step, s: np.asarray(Image.fromarray((np.random.default_rng(s).random((int(H / step) + 2, int(W / step) + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    d = (ys - mid(xs)) / 62
    cloud = np.exp(-d * d) * (.35 + .9 * soft(70, 1) * soft(28, 2) + .25 * soft(9, 3))
    rift = np.exp(-((ys - mid(xs) - 10 - 14 * np.sin(xs / 90)) / 13) ** 2) * np.clip(soft(48, 4) * 1.7 - .5, 0, 1)
    band = np.clip(cloud * (1 - .75 * rift), 0, 1) * .36 * np.clip((ys - 0) / 40 + .4, 0, 1)
    tint = np.stack([150 + 70 * soft(120, 5), 150 + 40 * soft(90, 6), 222 + 20 * soft(80, 7)], -1) / 255

    def dot(x, y, rad, col, k, glow=0.0):
        n = int(rad * (5 if glow else 2) + 3)
        x0, x1, y0, y1 = max(0, int(x) - n), min(W, int(x) + n + 1), max(0, int(y) - n), min(H, int(y) + n + 1)
        if x0 >= x1 or y0 >= y1:
            return
        q = np.hypot(xs[y0:y1, x0:x1] - x, ys[y0:y1, x0:x1] - y)
        m = np.clip(rad + .5 - q, 0, 1) * k
        if glow:
            m = np.maximum(m, glow * np.exp(-(q / (rad * 1.9)) ** 2))
        mix_(x0, x1, y0, y1, m, col)

    def mix_(x0, x1, y0, y1, m, col):
        A = a[y0:y1, x0:x1]
        out = m + A * (1 - m)
        c[y0:y1, x0:x1] = (np.asarray(col, np.float32) / 255 * m[..., None] + c[y0:y1, x0:x1] * (A * (1 - m))[..., None]) / np.maximum(out, 1e-4)[..., None]
        a[y0:y1, x0:x1] = out

    a[:] = band
    c[:] = tint
    warm = [(255, 226, 160), (255, 240, 208), (255, 208, 140), (236, 240, 255), (200, 220, 255), (255, 196, 176)]
    pw = [.24, .26, .12, .2, .13, .05]
    n = 0
    while n < 2300:                                                                                     # many small ones, most of them in the band
        x, y = r.random() * W, r.random() * H
        if r.random() > .20 + .8 * math.exp(-((y - mid(x)) / 66) ** 2):
            continue
        n += 1
        dot(x, y, .35 + .5 * r.random() ** 2, warm[r.choice(6, p=pw)], .30 + .6 * r.random())
    for k in range(46):                                                                                 # windows, one over the other, as they stood in the houses: every third is out
        x, y = 20 + r.random() * (W - 40), 20 + r.random() * (H - 60)
        for i in range(3):
            for j in range(2):
                if r.random() < .5:
                    dot(x + j * 7 + r.random() * .8, y + i * 9 + r.random() * .8, .75, warm[r.choice(3)], .62)
    for k in range(210):
        dot(r.random() * W, r.random() * H, .9 + .55 * r.random(), warm[r.choice(6, p=pw)], .95, .22)
    big = []
    while len(big) < 15:                                                                                 # and a few that used to be street lamps
        x, y = 40 + r.random() * (W - 80), 24 + r.random() * (H - 90)
        if all(math.hypot(x - u, y - v) > 130 for u, v in big):
            big.append((x, y))
    for i, (x, y) in enumerate(big):
        s, col = 2.0 + 1.1 * r.random(), warm[(0, 1, 3, 0, 5)[i % 5]]
        n = 34
        x0, x1, y0, y1 = max(0, int(x) - n), min(W, int(x) + n + 1), max(0, int(y) - n), min(H, int(y) + n + 1)
        u, v = np.abs(xs[y0:y1, x0:x1] - x), np.abs(ys[y0:y1, x0:x1] - y)
        ln = s * 6.2
        ray = np.maximum(np.clip(1 - v / (1.15 * np.clip(1 - u / ln, .001, 1)), 0, 1) * (u < ln), np.clip(1 - u / (1.15 * np.clip(1 - v / ln, .001, 1)), 0, 1) * (v < ln))
        mix_(x0, x1, y0, y1, .34 * np.exp(-(np.hypot(u, v) / (s * 4.2)) ** 2), col)
        mix_(x0, x1, y0, y1, np.clip(ray * 1.2, 0, 1) * .9, col)
        dot(x, y, s, (255, 252, 240), 1.0)
    a[a < .012] = 0
    c[a == 0] = 0
    return Image.fromarray(np.dstack([np.clip(c, 0, 1) * 255, np.clip(a, 0, 1) * 255]).round().astype(np.uint8), 'RGBA')


PAPERS = {'paper_ticket': ticket, 'paper_ticket_hole': lambda: ticket(True), 'paper_letter': envelope, 'paper_letter_back': lambda: envelope(True), 'paper_reply': reply, 'paper_note': note, 'paper_program': program}


def main(want):
    for k, fn in PAPERS.items():
        if not want or k in want or 'papers' in want:
            p = os.path.join(ASSETS, 'papers', k + '.webp')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            im = fn()
            im.save(p, quality=92, alpha_quality=100, method=6)
            print(k, im.size, os.path.getsize(p) // 1024, 'K')
    for n in range(1, 13):
        if not want or 'letter_%d' % n in want or 'letters' in want:
            letter(n).save(os.path.join(ASSETS, 'icons2', 'letter_%d.png' % n), optimize=True)
    if not want or 'stars' in want:
        p = os.path.join(ASSETS, 'fx2', 'stars.webp')
        im = stars()
        im.save(p, quality=90, alpha_quality=100, method=6)
        print('stars', im.size, os.path.getsize(p) // 1024, 'K')


if __name__ == '__main__':
    main(sys.argv[1:])
