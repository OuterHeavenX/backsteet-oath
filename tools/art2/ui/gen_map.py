"""The city map of the map screen (ui2/map.png, density 2) and its pins (ui2/map.json).

An inked tourist map on old paper: every district has its own little houses, the sea lies in the west.
Called by gen_ui_extra.py (`python3 tools/art2/ui/gen_ui_extra.py map`).
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gen_ui
from gen_ui import BRASS_LI, brass_line, rivet
from vec import F_BUNGEE, F_COND_B, INK, WHITE, Layer, bez, blur, hx, mix, star_pts

W, H, SS = 960, 520, 4
# pins, in texels of the picture
PIN = {'old_quarter': (196, 222), 'canal_market': (330, 304), 'ironworks': (470, 196), 'neon_mile': (612, 266),
       'floodgate': (738, 342), 'warehouse': (856, 414), 'underline': (664, 412), 'uptown': (756, 134), 'boardwalk': (78, 264)}
CHAIN = ['old_quarter', 'canal_market', 'ironworks', 'neon_mile', 'floodgate', 'warehouse']
TINT = {'old_quarter': '#f08a6a', 'canal_market': '#5ac8b8', 'ironworks': '#f0a050', 'neon_mile': '#b87ad8',
        'floodgate': '#7a9ad8', 'warehouse': '#a89a8a', 'uptown': '#d8b84a'}
SIZE = {'old_quarter': (80, 62), 'uptown': (82, 56)}
COAST = bez((108, 0), (84, 60), (118, 150), n=30) + bez((118, 150), (128, 200), (112, 262), n=20) + \
    bez((112, 262), (100, 320), (124, 372), n=20) + bez((124, 400), (96, 440), (138, 520), n=24)


def river_y(x):
    return 374 + 16 * math.sin(x / 140.0) - (x / 960.0) * 20


def _road(a, b, lift=18):
    return bez(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - lift), b, n=30)


ROADS = [_road(PIN[a], PIN[b]) for a, b in zip(CHAIN, CHAIN[1:])]
LANES = [bez(PIN['neon_mile'], (668, 170), PIN['uptown'], n=30), bez(PIN['old_quarter'], (150, 246), (112, 250), n=16)]


class Pen:
    """Small inked drawings, four times as fine as the picture."""

    def __init__(self):
        self.im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    @staticmethod
    def c(col, a=1.0):
        col = hx(col) if isinstance(col, str) else col
        return (int(col[0]), int(col[1]), int(col[2]), int(255 * a))

    def poly(self, pts, col, ink=.9, a=1.0):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=self.c(col, a))
        if ink:
            self.d.line(p + [p[0], p[1]], fill=self.c(INK), width=max(1, round(ink * SS)), joint='curve')

    def rect(self, x0, y0, x1, y1, col, ink=.9, a=1.0):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, ink, a)

    def line(self, pts, col=INK, w=.8, a=1.0):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=self.c(col, a), width=max(1, round(w * SS)), joint='curve')

    def dot(self, x, y, r, col, ink=0., a=1.0):
        b = [(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS]
        self.d.ellipse(b, fill=self.c(col, a) if col is not None else None, outline=self.c(INK) if ink else None, width=max(1, round(ink * SS)))

    def ring(self, x, y, r, col, w):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], outline=self.c(col), width=round(w * SS))

    def text(self, s, x, y, size, col, font=F_COND_B, halo=None, spacing=0):
        f = ImageFont.truetype(font, int(size * SS))
        if spacing:
            total = sum(f.getlength(ch) + spacing * SS for ch in s) - spacing * SS
            cx = x * SS - total / 2
            for ch in s:
                self.d.text((cx, y * SS), ch, font=f, fill=self.c(col), anchor='lm', stroke_width=round((halo or 0) * SS), stroke_fill=self.c('#f3e7cb'))
                cx += f.getlength(ch) + spacing * SS
        else:
            self.d.text((x * SS, y * SS), s, font=f, fill=self.c(col), anchor='mm', stroke_width=round((halo or 0) * SS), stroke_fill=self.c('#f3e7cb'))

    # ---- houses: (x, y) is the middle of the foot
    def windows(self, x0, y0, x1, y1, nx, ny, col='#3a2c3c', lit=None, r=None):
        for i in range(nx):
            for j in range(ny):
                cx, cy = x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny
                c = lit if lit and r is not None and r.random() < .45 else col
                self.rect(cx - .7, cy - .9, cx + .7, cy + .9, c, 0)

    def house(self, x, y, w, h, wall, roof, r):
        self.rect(x - w / 2, y - h, x + w / 2, y, wall)
        self.poly([(x - w / 2 - .8, y - h), (x - w / 4, y - h - w * .42), (x + w / 4 + 1, y - h - w * .42), (x + w / 2 + .8, y - h)], roof)
        self.rect(x + w * .1, y - h - w * .42 - 2.4, x + w * .1 + 1.7, y - h - w * .3, '#6a3a34', .6)
        self.windows(x - w / 2 + .8, y - h + .6, x + w / 2 - .8, y - .8, max(2, int(w / 3.4)), max(1, int(h / 4.4)))

    def block(self, x, y, w, h, wall, r, lit=None, tank=False, cap='#4a3a44'):
        side = mix(hx(wall) if isinstance(wall, str) else wall, INK, .32)
        self.poly([(x + w / 2, y - h), (x + w / 2 + 2.6, y - h - 2), (x + w / 2 + 2.6, y - 2), (x + w / 2, y)], side)
        self.poly([(x - w / 2, y - h), (x - w / 2 + 2.6, y - h - 2), (x + w / 2 + 2.6, y - h - 2), (x + w / 2, y - h)], cap)
        self.rect(x - w / 2, y - h, x + w / 2, y, wall)
        self.windows(x - w / 2 + .7, y - h + 1, x + w / 2 - .7, y - .8, max(2, int(w / 3)), max(1, int(h / 3.6)), lit=lit, r=r)
        if tank:
            for s in (-1.4, 1.4):
                self.line([(x + s, y - h - 1), (x + s, y - h - 3.4)], w=.6)
            self.rect(x - 2, y - h - 6.6, x + 2, y - h - 3.2, '#8a5a3a', .7)
            self.poly([(x - 2.4, y - h - 6.6), (x, y - h - 8.6), (x + 2.4, y - h - 6.6)], '#5a3a2c', .7)

    def tree(self, x, y, s=1., col='#7a9a56'):
        self.line([(x, y), (x, y - 2.4 * s)], '#5a3a2c', .8)
        self.dot(x, y - 4 * s, 2.5 * s, col, .7)
        self.dot(x - .7 * s, y - 4.7 * s, .9 * s, mix(hx(col), WHITE, .35))

    def boat(self, x, y, s, hull, sail=None):
        self.poly([(x - 6 * s, y - 2 * s), (x + 6 * s, y - 2 * s), (x + 4 * s, y + 1.4 * s), (x - 4.4 * s, y + 1.4 * s)], hull)
        if sail:
            self.line([(x, y - 2 * s), (x, y - 11 * s)], w=.7)
            self.poly([(x + .6 * s, y - 10.6 * s), (x + 5.4 * s, y - 3 * s), (x + .6 * s, y - 3 * s)], sail)
            self.poly([(x - .6 * s, y - 8.8 * s), (x - 4 * s, y - 3 * s), (x - .6 * s, y - 3 * s)], sail)
        else:
            self.rect(x - 2 * s, y - 5 * s, x + 2.4 * s, y - 2 * s, '#f4ead2')
            self.rect(x + .2 * s, y - 7.4 * s, x + 1.7 * s, y - 5 * s, '#d8402e', .6)
        self.line([(x - 7 * s, y + 2.4 * s), (x - 2 * s, y + 3 * s), (x + 3 * s, y + 2.2 * s), (x + 7 * s, y + 2.8 * s)], WHITE, .7, .8)


def _paper():
    L = Layer(W, H, ss=2)
    X, Y = L.coords()
    r = np.random.default_rng(9)
    nb = np.kron(r.random((H // 8 + 2, W // 8 + 2)).astype(np.float32), np.ones((16, 16), np.float32))[:L.H, :L.W]
    nb = blur(nb, 12)
    fine = blur(r.random((L.H, L.W)).astype(np.float32), 1.2)
    vig = np.clip(np.sqrt(((X - W / 2) / (W / 2)) ** 2 + ((Y - H / 2) / (H / 2)) ** 2), 0, 1.5)
    shade = (0.92 + 0.12 * nb - 0.12 * vig ** 2 + .22 * (fine - .5))[..., None]
    L.fill_rgb(L.full(), (np.array(hx('#efe2c4'), np.float32) / 255 * shade * np.array([1.0, 0.98, 0.94], np.float32)).astype(np.float32))
    # water: the sea in the west, the river, the bay in the south-east, the canal
    sea = L.poly([(-4, -4)] + COAST + [(-4, 524)])
    top = [(x, river_y(x)) for x in range(110, 961, 8)]
    river = L.poly(top + [(x, y + 26 + 6 * math.sin(x / 90.0)) for x, y in top][::-1])
    bay = L.poly(bez((776, 520), (800, 446), (900, 440)) + [(960, 426), (960, 520)])
    canal = L.stroke(bez((330, 318), (334, 350), (322, 384)), 9)
    water = np.clip(sea + river + bay + canal, 0, 1)
    sand = np.clip(L.dil(sea, 7) - sea, 0, 1)
    L.fill(sand, hx('#f4dca0'), .95)
    L.fill(np.clip(L.dil(sand + sea, 1.2) - np.clip(sand + sea, 0, 1), 0, 1), hx('#b08a50'), .7)
    L.fill(L.dil(np.clip(river + bay + canal, 0, 1), 2.4), hx('#6a8a98'), .85)
    L.fill(L.dil(sea, 1.4), hx('#6a8a98'), .8)
    L.lin(water, hx('#9ad4e4'), hx('#5a9ac0'), (0, 60), (0, 520))
    for d, a in ((5, .4), (10, .3), (16, .2)):                                      # shore lines, as on sea charts
        inner = L.ero(water, d)
        L.fill(np.clip(inner - L.ero(inner, 1.0), 0, 1), hx('#e8fafc'), a)
    for k in range(17):
        y0 = 26 + k * 30
        L.fill(L.stroke([(x, y0 + 2.4 * math.sin(x / 7.0 + k)) for x in range(14 + (k % 3) * 18, 60 + (k % 4) * 12, 3)], .8) * L.ero(sea, 6), WHITE, .5)
    for k in range(6):
        y0 = 380 + k * 22
        L.fill(L.stroke([(x, y0 + 3 * math.sin(x / 20.0 + k)) for x in range(120, 961, 6)], .9) * water * (1 - sea), WHITE, .32)
    # stains and folds
    for cx, cy, rr in ((420, 452, 44), (838, 236, 36), (560, 92, 30)):
        L.fill(L.blur(L.circle(cx, cy, rr), 10), hx('#c8a878'), .16)
        L.fill(np.clip(L.circle(cx, cy, rr) - L.circle(cx, cy, rr - 2.2), 0, 1), hx('#b89060'), .16)
    for x in (320, 640):
        L.fill(L.rect(x - 1, 0, x + 1, H), hx('#c8b08a'), .45)
        L.fill(L.rect(x + 1, 0, x + 3, H), WHITE, .22)
    L.fill(L.rect(0, 259, W, 261), hx('#c8b08a'), .45)
    L.fill(L.rect(0, 261, W, 263), WHITE, .22)
    # districts: a wash of colour and streets
    for n, (d, col) in enumerate(TINT.items()):
        cx, cy = PIN[d]
        rx, ry = SIZE.get(d, (86, 64))
        rot = (8, -6, 5, 9, -8, 6, -4)[n]
        blob = L.ellipse(cx, cy, rx, ry, rot=rot) * (1 - water)
        c = hx(col)
        L.fill(blob, c, .34)
        L.fill(np.clip(blob - L.ero(blob, 2.4), 0, 1), mix(c, INK, .4), .6)
        for gx in np.arange(cx - rx + 8, cx + rx, 20):
            L.fill(L.stroke([(gx - 5, cy - ry), (gx + 5, cy + ry)], 1.6) * blob, WHITE, .4)
        for gy in np.arange(cy - ry + 9, cy + ry, 17):
            L.fill(L.stroke([(cx - rx, gy + 4), (cx + rx, gy - 4)], 1.6) * blob, WHITE, .4)
    # railway, roads, lanes
    rail = bez((236, 172), (330, 108), (440, 158), n=60)
    for i in range(0, 60, 2):
        L.fill(L.stroke(rail[i:i + 2], 3), hx('#3a2a2a'))
    for i in range(0, 61, 3):
        x, y = rail[i]
        L.fill(L.stroke([(x, y - 5), (x, y + 5)], 1.4), hx('#3a2a2a'))
    for lane in LANES:
        m = L.stroke(lane, 4.6)
        L.fill(L.dil(m, 1.6), hx('#8a5a2a'), .9)
        L.fill(m, hx('#f0d090'))
    route = [p for a in ROADS for p in a]
    m = L.stroke(route, 7)
    L.fill(L.dil(m, 2), hx('#8a5a2a'), .9)
    L.fill(m, hx('#e8b868'))
    for i in range(0, len(route) - 1, 6):
        L.fill(L.stroke(route[i:i + 3], 1.6), hx('#8a5a2a'), .6)
    # the Underline: dashed below ground, faint where it passes beneath the river
    ul = bez((612, 266), (602, 434), (722, 458), (738, 342), n=90)
    line = hx('#9a2a52')
    for i in range(0, 90, 3):
        seg = L.stroke(ul[i:i + 2], 4.2)
        a = .45 if water[int(ul[i][1] * L.ss) % L.H, int(ul[i][0] * L.ss) % L.W] > .5 else 1.
        L.fill(np.clip(L.dil(seg, 1.4) - seg, 0, 1), INK, .8 * a)
        L.fill(seg, line, a)
    for bx in (262, 520, 690):                                                      # bridges
        yb = river_y(bx)
        br = L.rect(bx - 7, yb - 8, bx + 7, yb + 40)
        L.fill(L.dil(br, 2), INK)
        L.fill(br, hx('#a89078'))
        for yy in np.arange(yb - 6, yb + 38, 5):
            L.fill(L.rect(bx - 7, yy, bx + 7, yy + 1.1), hx('#6a5646'))
    return L, water


def _busy(x, y, pad=8):
    """Is something else here already: a road, a pin, its name?"""
    for px, py in PIN.values():
        if abs(x - px) < 13 and abs(y - 3 - py) < 13 or abs(x - px) < 60 and py + 4 < y < py + 37:
            return True
    for road in ROADS + LANES:
        for px, py in road[::2]:
            if abs(x - px) < pad + 2 and py - 5 < y < py + pad + 9:
                return True
    return False


def _town(P, water):
    r = np.random.default_rng(41)
    todo = []
    for n, d in enumerate(TINT):
        cx, cy = PIN[d]
        rx, ry = SIZE.get(d, (86, 64))
        rot = math.radians((8, -6, 5, 9, -8, 6, -4)[n])
        for gy in np.arange(cy - ry + 13, cy + ry - 1, 15.5 if d != 'uptown' else 17):
            x = cx - rx + 9
            while x < cx + rx - 8:
                w = r.uniform(9, 14)
                X, Y = x + w / 2, gy + r.uniform(-1.6, 1.6)
                x += w + r.uniform(2.6, 6)
                u, v = X - cx, Y - 5 - cy
                u, v = u * math.cos(rot) + v * math.sin(rot), -u * math.sin(rot) + v * math.cos(rot)
                if (u / (rx - 7)) ** 2 + (v / (ry - 6)) ** 2 > 1 or _busy(X, Y) or r.random() < .07:
                    continue
                if any(water[min(water.shape[0] - 1, int(yy * 2)), min(water.shape[1] - 1, int(xx * 2))] > .2
                       for xx in (X - w / 2 - 2, X + w / 2 + 3) for yy in (Y + 3, Y - 6)):
                    continue
                todo.append((Y, d, X, w))
    pick = lambda *a: a[int(r.integers(len(a)))]
    for Y, d, X, w in sorted(todo):
        q = r.random()
        if d == 'old_quarter':
            if q < .1:
                P.tree(X, Y)
            elif q < .5:
                P.house(X, Y, w, r.uniform(6, 9), pick('#d8805e', '#c86a4e', '#e8a070', '#d89a7a'), pick('#7a3a34', '#5a4458', '#8a4a3a'), r)
            else:
                P.block(X, Y, w * .85, r.uniform(9, 15), pick('#c8664a', '#d8805e', '#b85a48', '#e0a884'), r, tank=q > .84)
        elif d == 'canal_market':
            if q < .3:
                a = pick('#e8483a', '#f0a030', '#2a9a94', '#4a7ac8')
                P.rect(X - w / 2 + 1, Y - 5, X + w / 2 - 1, Y, '#c8a878')
                P.poly([(X - w / 2, Y - 8), (X + w / 2, Y - 8), (X + w / 2 + 1, Y - 4), (X - w / 2 - 1, Y - 4)], a)
                for k in range(2):
                    P.rect(X - w / 4 + k * w / 2 - 1, Y - 7.6, X - w / 4 + k * w / 2 + 1, Y - 4.4, '#f8f0e0', 0)
            elif q < .4:
                P.tree(X, Y, col='#5aa07a')
            else:
                P.house(X, Y, w, r.uniform(5, 9), pick('#8ad0bc', '#f0dca8', '#f4b890', '#a8d8d0'), pick('#2a7a7a', '#c05a3a', '#3a5a7a'), r)
        elif d == 'ironworks':
            if q < .4:
                n = 3
                for k in range(n):
                    x0 = X - w / 2 + k * w / n
                    P.poly([(x0, Y), (x0, Y - 9), (x0 + w / n, Y - 5.6), (x0 + w / n, Y)], pick('#a8644a', '#8a5a4a'))
            elif q < .72:
                P.rect(X - 1.6, Y - r.uniform(14, 21), X + 1.6, Y, '#b8684a')
                P.rect(X - w / 2, Y - 6, X + w / 2, Y, '#c88a5a')
            elif q < .86:
                P.rect(X - w / 2 + 1, Y - 9, X + w / 2 - 1, Y, '#98a0a8')
                P.poly([(X - w / 2 + 1, Y - 9), (X, Y - 12), (X + w / 2 - 1, Y - 9)], '#c0c8cc')
            else:
                P.block(X, Y, w, r.uniform(7, 10), '#d8a060', r)
        elif d == 'neon_mile':
            h = r.uniform(10, 21)
            P.block(X, Y, w * .8, h, pick('#7a4a9a', '#5a3a8a', '#9a5aa8', '#4a4a9a'), r, lit='#ffe27a')
            if q < .4:
                P.rect(X - w * .4 - 2.6, Y - h + 1, X - w * .4, Y - h + 9, pick('#ff4ab0', '#4ae0ff', '#f8e040'), .7)
        elif d == 'floodgate':
            if q < .12:
                P.tree(X, Y, .9, '#6a9080')
            elif q < .3:
                P.dot(X, Y - 5, 5, '#a8b8c8', .9)
                P.dot(X, Y - 5, 1.6, '#5a6a8a')
            else:
                P.house(X, Y, w, r.uniform(5, 8), pick('#a8bcd8', '#c8d0dc', '#8aa0c4'), pick('#3a4a6a', '#5a6a8a', '#4a5a72'), r)
        elif d == 'warehouse':
            P.rect(X - w / 2 - 1, Y - 7, X + w / 2 + 1, Y, pick('#b8a898', '#a08c7c', '#c0b4a0'))
            P.poly([(X - w / 2 - 2, Y - 7), (X, Y - 11), (X + w / 2 + 2, Y - 7)], pick('#6a5a54', '#7a6458', '#54505a'))
            P.rect(X - 2, Y - 5, X + 2, Y, '#4a3a3a', .6)
        else:                                                                       # uptown: slim, tall, trees between them
            if q < .26:
                P.tree(X - 3, Y, .95, '#8aa85a')
                P.tree(X + 3, Y + .6, .8, '#7a9a56')
            elif q < .4:
                P.house(X, Y, w * .9, 7, '#f4e4c0', '#6a3a5a', r)
            else:
                h = r.uniform(13, 25)
                P.block(X, Y, w * .66, h, pick('#f0dca0', '#e4c884', '#fbeec8', '#d8c090'), r, lit='#6a5aa0', cap='#c8a040')
                if q > .8:
                    P.line([(X + 1, Y - h - 2), (X + 1, Y - h - 8)], w=.8)


def _pier(P):
    y = 250
    for x in np.arange(33, 112, 6.4):                                                # piles
        P.line([(x, y), (x, y + 9)], '#5a4234', 1.3)
    P.line([(30, y + 6), (112, y + 6)], '#5a4234', .7)
    P.poly([(28, y - 3.4), (118, y - 5), (122, y + 1.4), (28, y + 2)], '#d8a868')
    for x in np.arange(33, 118, 4):
        P.line([(x, y - 4), (x + .8, y + 1.6)], '#a87a48', .5)
    # the wheel
    cx, cy, R = 48, y - 27, 20
    P.line([(cx, cy), (cx - 9, y - 3)], w=2.2)
    P.line([(cx, cy), (cx + 9, y - 3)], w=2.2)
    P.line([(cx, cy), (cx - 9, y - 3)], '#5ab0dc', 1.1)
    P.line([(cx, cy), (cx + 9, y - 3)], '#5ab0dc', 1.1)
    for k in range(12):
        a = math.pi * k / 6 + .1
        P.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], '#8a5a5a', .7)
    P.ring(cx, cy, R + .7, INK, 2.6)
    P.ring(cx, cy, R, '#e8605a', 1.2)
    P.ring(cx, cy, R * .62, '#b85a5a', .8)
    for k in range(12):
        a = math.pi * k / 6 + .1
        x1, y1 = cx + R * math.cos(a), cy + R * math.sin(a)
        P.dot(x1, y1 + 2.2, 2.4, ('#f4c84a', '#f4ead2', '#5ab0dc')[k % 3], .7)
    P.dot(cx, cy, 2.6, '#f4c84a', .8)
    # tents, the carousel, the arch
    for x, w, h, c in ((79, 13, 10, '#e8605a'), (94, 9, 8, '#5ab0dc')):
        P.rect(x - w / 2, y - 3.6 - h * .5, x + w / 2, y - 3.6, '#f8ecd0')
        P.poly([(x - w / 2 - 1.6, y - 3.6 - h * .5), (x, y - 5 - h * 1.25), (x + w / 2 + 1.6, y - 3.6 - h * .5)], c)
        P.poly([(x - w * .16, y - 3.6 - h * .5), (x, y - 5 - h * 1.25), (x + w * .16, y - 3.6 - h * .5)], '#f8ecd0', .5)
        P.line([(x, y - 5 - h * 1.25), (x, y - 9 - h * 1.25)], w=.7)
        P.poly([(x, y - 9 - h * 1.25), (x + 4, y - 7.6 - h * 1.25), (x, y - 6.4 - h * 1.25)], '#f4c84a', .5)
    for x in (105, 115):
        P.rect(x - 1.2, y - 17, x + 1.2, y - 4, '#f4ead2', .7)
    P.poly([(102, y - 17), (110, y - 22.5), (118, y - 17), (118, y - 14), (102, y - 14)], '#8a3a5a')
    P.dot(110, y - 17.4, 1.5, '#f4c84a')


def _sights(P):
    for k in range(3):                                                              # Kettle Street's row, bigger than the rest
        x = 172 + k * 14
        P.house(x, 163, 12, 10, '#c8563e', '#4a2c38', None)
    x, y = 508, 146                                                                 # the furnace
    P.poly([(x, y), (x, y - 14), (x + 11, y - 8), (x + 11, y - 14), (x + 22, y - 8), (x + 22, y - 14), (x + 33, y - 8), (x + 33, y)], '#8a4a3a')
    P.rect(x + 24, y - 33, x + 30, y - 8, '#a85a42')
    P.rect(x + 24, y - 30, x + 30, y - 27, '#f0e0c0', .6)
    for k in range(4):
        P.dot(x + 28 + k * 6, y - 38 - k * 5.4, 3.4 + k * 1.3, '#a8a09c', .7, .85)
    P.rect(x + 3, y - 4.6, x + 9, y, '#ffb040', .7)
    s = star_pts(620, 206, 15, 6.4, 5)                                              # the marquee star
    P.poly(s, '#ff4ab0', 1.4)
    P.poly(star_pts(620, 206, 8, 3.4, 5), '#ffe0f0', 0)
    x, y = 770, 292                                                                 # the flood gate
    for k in (0, 26):
        P.rect(x + k, y - 24, x + k + 8, y + 2, '#6a7aa0', 1.2)
        P.rect(x + k - 1.4, y - 27, x + k + 9.4, y - 24, '#8a9ac0', 1.)
    P.rect(x + 8, y - 20, x + 26, y - 15, '#8a9ac0', 1.)
    P.rect(x + 9.6, y - 13, x + 24.4, y + 2, '#4a5a80', 1.)
    P.line([(x + 17, y - 15), (x + 17, y + 2)], '#a8b8d8', .9)
    x, y = 876, 366                                                                 # the harbour crane
    P.line([(x, y), (x, y - 34)], w=4.4)
    P.line([(x, y), (x, y - 34)], '#e8a030', 2.4)
    P.line([(x - 8, y - 32), (x + 34, y - 34)], w=4.)
    P.line([(x - 8, y - 32), (x + 34, y - 34)], '#e8a030', 2.)
    P.line([(x + 28, y - 33), (x + 28, y - 16)], w=.9)
    P.rect(x + 22, y - 16, x + 34, y - 9, '#5a8aa8')
    P.line([(x, y - 41), (x + 34, y - 34)], w=.8)
    P.line([(x, y - 41), (x, y - 33)], w=1.6)
    # uptown: hill strokes and the Crown tower, taller than anything else
    for k in range(17):
        a = math.pi * (.08 + .84 * k / 16)
        x, y = 756 + 92 * math.cos(a), 134 + 66 * math.sin(a)
        P.line([(x, y), (x + 5 * math.cos(a), y + 7 * math.sin(a) + 2)], '#8a6a3a', .9, .8)
    x, y = 790, 118
    P.block(x, y, 13, 52, '#f4dc90', np.random.default_rng(5), lit='#6a5aa0', cap='#d8a848')
    P.block(x + .4, y - 52, 9, 9, '#fbeec8', np.random.default_rng(6), cap='#d8a848')
    P.poly([(x - 5, y - 63), (x - 6.4, y - 72), (x - 2.6, y - 67.4), (x + .8, y - 75), (x + 4.2, y - 67.4), (x + 8, y - 72), (x + 6.6, y - 63)], '#f4c030', 1.)
    # boats and a warning to seafarers
    P.boat(44, 124, 1.15, '#d8605a', '#fbf4e4')
    P.boat(74, 330, .95, '#4a7ac8')
    P.boat(896, 486, 1.15, '#8a4a3a')
    P.boat(838, 500, .8, '#4a7ac8', '#fbf4e4')
    P.boat(420, river_y(420) + 15, .7, '#e8a030')
    x, y = 58, 428
    P.poly([(x - 17, y + 7), (x - 14, y - 6), (x - 5, y - 11), (x + 5, y - 11), (x + 14, y - 5), (x + 18, y + 7)], '#98826c', 1.2)
    P.dot(x, y - 11, 8.4, '#a8917a', 1.2)
    for s in (-1, 1):
        P.dot(x + s * 2.9, y - 7.6, 3.4, '#cbb89f', .9)
        P.dot(x + s * 3.4, y - 13.4, 1.0, INK)
        P.poly([(x + s * 1.4, y - 5), (x + s * 3.6, y - 5), (x + s * 2.6, y + 3)], '#fbf7ee', .7)
    P.dot(x, y - 10, 1.2, INK)
    P.ring(x + 3.4, y - 13.4, 2.6, '#d8a830', .8)
    for k in (-1, 1):
        P.line([(x - 24, y + 8 + k), (x - 12, y + 10 + k), (x, y + 8 + k), (x + 12, y + 10 + k), (x + 24, y + 8 + k)], WHITE, .9, .9)
    P.text('HERE BE', x + 2, y + 20, 9, '#3a5a72', spacing=.8)
    P.text('WALRUSES', x + 2, y + 30, 9, '#3a5a72', spacing=.8)
    P.text('THE SEA', 52, 60, 11, '#3a6a86', spacing=1.6)
    for x, y in ((390, 442), (440, 462), (560, 452), (240, 446), (300, 470), (600, 484), (720, 480), (180, 470), (420, 90), (560, 120), (300, 226), (410, 262), (540, 330)):
        for k in range(3):
            P.tree(x + k * 6, y + (k % 2) * 3, 1.1, ('#8aa85a', '#7a9a56', '#98b068')[k])
    for x, y in ((210, 60), (270, 44), (330, 66), (640, 60), (580, 44)):             # hills of the hinterland
        P.poly([(x - 20, y + 8), (x - 8, y - 6), (x + 2, y - 10), (x + 12, y - 4), (x + 24, y + 8)], '#d8c898', .9)
        for k in range(4):
            P.line([(x + 4 + k * 4, y - 6 + k * 2.6), (x + 9 + k * 4, y + 5)], '#a8905a', .7)
    # the Underline's sign
    x, y = PIN['underline']
    P.dot(x, y, 12.6, INK)
    P.dot(x, y, 11, '#9a2a52')
    P.dot(x, y, 6.2, '#f6ecd6')
    P.rect(x - 15, y - 3, x + 15, y + 3, '#2a3a6a', 1.6)
    P.text('UNDERLINE', x, y + 24, 13, '#9a2a52', halo=1.6, spacing=1.2)


def _frame():
    L = Layer(W, H, ss=2)
    cx, cy = 890, 82
    ring = np.clip(L.circle(cx, cy, 30) - L.circle(cx, cy, 26), 0, 1)
    L.fill(L.circle(cx, cy, 28), hx('#f6ead0'), .55)
    L.fill(L.dil(ring, 1.5), INK)
    brass_line(L, ring)
    for k in range(16):
        a = math.pi * k / 8
        L.fill(L.stroke([(cx + 21 * math.cos(a), cy + 21 * math.sin(a)), (cx + 25 * math.cos(a), cy + 25 * math.sin(a))], .8), INK, .8)
    for pts, col in (([(cx + 26, cy), (cx, cy + 5), (cx, cy - 5)], '#8a7a6a'), ([(cx - 26, cy), (cx, cy + 5), (cx, cy - 5)], '#8a7a6a'),
                     ([(cx, cy + 40), (cx + 7, cy), (cx - 7, cy)], '#3a2a2a'), ([(cx, cy - 40), (cx + 7, cy), (cx - 7, cy)], '#d8402e')):
        m = L.poly(pts)
        L.fill(L.dil(m, 1.4), INK)
        L.fill(m, hx(col))
    L.fill(L.circle(cx, cy, 3), BRASS_LI)
    for k in range(4):
        L.fill(L.rect(176 + k * 24, 490, 200 + k * 24, 496), INK if k % 2 == 0 else WHITE)
    s = L.rect(176, 490, 272, 496)
    L.fill(np.clip(L.dil(s, 1.4) - s, 0, 1), INK)
    # title scroll
    band = L.poly(bez((444, 22), (520, 30), (596, 22)) + bez((596, 50), (520, 58), (444, 50)))
    for s in (-1, 1):
        t = L.poly([(520 + s * 70, 30), (520 + s * 96, 27), (520 + s * 88, 41), (520 + s * 96, 55), (520 + s * 70, 54)])
        L.fill(L.dil(t, 1.4), INK)
        L.fill(t, hx('#c89a5a'))
    L.fill(L.dil(band, 1.6), INK)
    L.lin(band, hx('#fbf0d4'), hx('#e8d0a0'), (0, 24), (0, 56))
    L.fill(L.text('BELLWETHER', F_BUNGEE, 17, 520, 40.4, anchor='mm', spacing=.6), hx('#8a2438'))
    border = np.clip(L.rect(0, 0, W, H) - L.rect(10, 10, W - 10, H - 10), 0, 1)
    L.fill(border, hx('#5a3a2a'))
    L.fill(np.clip(L.rect(10, 10, W - 10, H - 10) - L.rect(14, 14, W - 14, H - 14), 0, 1), hx('#c8a878'))
    for x, y in ((12, 12), (W - 12, 12), (12, H - 12), (W - 12, H - 12)):
        rivet(L, x, y, 4.5)
    return L.image()


def map_art():
    L, water = _paper()
    im = L.image().convert('RGBA')
    P = Pen()
    _town(P, water)
    _pier(P)
    _sights(P)
    im.alpha_composite(P.im.resize((W, H), Image.LANCZOS))
    im.alpha_composite(_frame())
    gen_ui.reg('map', im, note='City map (480x260 units): seven districts, the Underline, the sea and the pier. '
               'Pins are in ui2/map.json (texels of this image).')
    meta = {'_meta': {'density': 2, 'doc': 'District pins in texels of ui2/map.png.'}}
    meta.update({d: list(p) for d, p in PIN.items()})
    with open(os.path.join(gen_ui.OUT, 'map.json'), 'w') as fh:
        json.dump(meta, fh, indent=1)
    gen_ui.write_meta()
