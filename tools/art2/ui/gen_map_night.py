"""The city by night for the lamp map (docs/AFTER_HOURS.md): ui2/map_night.png, all lamps out, and ui2/map_lit.png, all of them on.

Both are the tourist map of gen_map.py, house for house, so whoever knows the one finds the way on the other. The game shows the
dark one and lets the lit one shine through around every lamp that burns (scripts/ui/lamp_menu.gd).

Usage: python3 tools/art2/ui/gen_map_night.py [<folder to write to instead of game/assets/ui2>]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

import gen_map as gm
import gen_ui
from gen_map import H, LANES, PIN, ROADS, SS, W, Pen
from vec import Layer, bez, blur, hx, star_pts

WARM, AMBER, COOL = hx('#ffd98a'), hx('#ffb347'), hx('#bfe4ff')
NEON = (hx('#ff4ab0'), hx('#4ae0ff'), hx('#f8e040'))


class NightPen(Pen):
    """Draws what the day pen draws and remembers every window, so that somebody can switch the light on behind it."""

    def __init__(self):
        super().__init__()
        self.panes = []

    def windows(self, x0, y0, x1, y1, nx, ny, col='#3a2c3c', lit=None, r=None):
        for i in range(nx):
            for j in range(ny):
                self.panes.append((x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny))
                if lit and r is not None:
                    r.random()                                     # the same dice as by day: the same houses
        super().windows(x0, y0, x1, y1, nx, ny, '#1c1630')

    def text(self, *_a, **_k):
        """The names stand on the lamps' own sheet (ui/lamp_menu.gd): they light up with the place that is chosen."""


def arr(im):
    return np.asarray(im, np.float32) / 255


def grade(rgb, dark, light, keep=.3, gamma=1.):
    """a picture by moonlight: its brightness runs from `dark` to `light`, and a little of its own colour stays"""
    lum = np.clip(rgb @ np.array([.30, .55, .15], np.float32), 0, 1)[..., None] ** gamma
    a, b = np.array(hx(dark), np.float32) / 255, np.array(hx(light), np.float32) / 255
    out = a + (b - a) * lum
    tint = rgb / np.maximum(lum, .08)
    return np.clip(out * (1 - keep) + out * tint * keep, 0, 1)


def soft(m, r):
    return blur(m.astype(np.float32), r)


def glow_layer():
    """three planes of light, twice as fine as the picture"""
    return np.zeros((H * 2, W * 2, 3), np.float32)


def disc(g, x, y, r, col, a=1.):
    x0, x1, y0, y1 = int(max(0, (x - r) * 2 - 1)), int(min(W * 2, (x + r) * 2 + 2)), int(max(0, (y - r) * 2 - 1)), int(min(H * 2, (y + r) * 2 + 2))
    if x1 <= x0 or y1 <= y0:
        return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt((X / 2 + .25 - x) ** 2 + (Y / 2 + .25 - y) ** 2)
    m = np.clip(r - d + .5, 0, 1)[..., None] * a
    g[y0:y1, x0:x1] = np.maximum(g[y0:y1, x0:x1], m * np.array(col, np.float32) / 255)


def along(pts, step):
    """points every `step` texels on a polyline"""
    out, left = [], step / 2
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        while left <= d:
            out.append((x0 + (x1 - x0) * left / d, y0 + (y1 - y0) * left / d))
            left += step
        left -= d
    return out


def half(g):
    return (g[0::2, 0::2] + g[1::2, 0::2] + g[0::2, 1::2] + g[1::2, 1::2]) / 4


def build():
    L, water = gm._paper()
    paper = arr(L.image().convert('RGB'))
    wet = half(water[:H * 2, :W * 2, None])[..., 0]
    P = NightPen()
    gm._town(P, water)
    gm._pier(P)
    gm._sights(P)
    town = arr(P.im.resize((W, H), Image.LANCZOS))
    frame = arr(gm._frame())
    # ---- dark
    land = grade(paper, '#06061a', '#2b2b50', .26, 1.25)
    sea = grade(paper, '#050f24', '#1c4168', .12, 1.35)
    dark = land * (1 - wet[..., None]) + sea * wet[..., None]
    houses = grade(town[..., :3], '#070512', '#4f4b78', .42, 1.05)
    # the moon stands over the sea: a paler path on the water, the west walls a little brighter
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    path = np.exp(-((X - 40 - 6 * np.sin(Y / 9)) / 17) ** 2) * wet * (.10 + .08 * np.sin(Y * 1.1) ** 2)
    dark = dark + path[..., None] * np.array([.6, .8, 1.], np.float32)
    a = town[..., 3:]
    night = dark * (1 - a) + houses * a
    # ---- lit: the day's own colours come back near the lamps
    g = glow_layer()
    r = np.random.default_rng(17)
    for x, y in P.panes:
        q = r.random()
        if q < .8:
            c = WARM if q < .56 else (AMBER if q < .70 else COOL)
            disc(g, x, y, 1.05, c, .72 + .28 * r.random())
    lamps, side = [], []
    for road in ROADS:
        lamps += [(x, y + s * 5.4) for i, (x, y) in enumerate(along(road, 11)) for s in ((-1,) if i % 2 else (1,))]
    for lane in LANES:
        lamps += along(lane, 10)
    for d in ('old_quarter', 'canal_market', 'ironworks', 'neon_mile', 'floodgate', 'warehouse', 'uptown'):
        cx, cy = PIN[d]
        rx, ry = gm.SIZE.get(d, (86, 64))
        for gx in np.arange(cx - rx + 8, cx + rx, 20):
            for gy in np.arange(cy - ry + 9, cy + ry, 17):
                if ((gx - cx) / (rx - 9)) ** 2 + ((gy - cy) / (ry - 8)) ** 2 < 1 and wet[int(np.clip(gy, 0, H - 1)), int(np.clip(gx, 0, W - 1))] < .2:
                    side.append((gx + r.uniform(-2.4, 2.4), gy + r.uniform(-1.8, 1.8)))
    for x, y in lamps:
        disc(g, x, y, 1.45, hx('#fff0c0'))
    for x, y in side:                                              # the small streets have fewer and weaker ones
        if r.random() < .86:
            disc(g, x, y, 1.1, hx('#ffd998'), .88)
    # the pier: rail bulbs, the wheel's rim, the tents, the arch
    for x in np.arange(31, 121, 4.5):
        disc(g, x, 244.6, 1.15, hx('#fff0c0'))
    for k in range(24):
        an = math.pi * k / 12
        disc(g, 48 + 20.4 * math.cos(an), 223 + 20.4 * math.sin(an), 1.35, (hx('#ffe28a'), hx('#ff8a6a'), hx('#8adcff'))[k % 3])
    for k in range(12):
        an = math.pi * k / 6 + .1
        for t in (.35, .6, .82):
            disc(g, 48 + 20 * t * math.cos(an), 223 + 20 * t * math.sin(an), .7, hx('#ffd98a'), .8)
    for cx, w, h in ((79, 13, 10), (94, 9, 8)):
        for t in np.linspace(0, 1, 5):
            for s in (-1, 1):
                disc(g, cx + s * t * (w / 2 + 1.6), 245 - h * 1.25 + t * h * .75, .95, hx('#ffe9b0'))
    disc(g, 110, 232.6, 2.2, hx('#ffe28a'))
    # the star over the mile, the furnace, the crane's lamp, the lights on the flood gate, boats
    star = np.zeros((H * 2, W * 2), np.float32)
    lay = Layer(W, H, ss=2)
    star = lay.poly(star_pts(620, 206, 15, 6.4, 5))[..., None] * np.array(NEON[0], np.float32) / 255
    g = np.maximum(g, star)
    disc(g, 514, 143.6, 3.2, hx('#ffb040'))
    disc(g, 876, 325, 1.8, hx('#ff6a4a'))
    for x in (774, 800):
        disc(g, x, 264, 1.6, hx('#ff6a4a'))
    for x, y in ((44, 122), (74, 327), (896, 482), (838, 498), (420, gm.river_y(420) + 12)):
        disc(g, x, y, 1.3, WARM)
    r2 = np.random.default_rng(5)
    cx, cy = PIN['neon_mile']
    for k in range(26):
        an, q = r2.random() * 6.283, math.sqrt(r2.random())
        x, y = cx + 72 * q * math.cos(an), cy + 50 * q * math.sin(an)
        if wet[int(y), int(x)] < .2:
            disc(g, x, y, 1.5, NEON[k % 3], .95)
    small = half(g)
    halo = np.stack([soft(small[..., c], 5) for c in range(3)], -1) * 3.2 + np.stack([soft(small[..., c], 17) for c in range(3)], -1) * 6.4
    halo = halo / (1 + .62 * halo)                                   # many lamps close together do not burn a hole
    base = paper * (1 - a) + town[..., :3] * a
    strength = np.clip(halo.max(-1, keepdims=True) * 1.5, 0, 1)
    warmed = base * np.array([.92, .66, .46], np.float32) * strength + base * halo * .55
    lit = night * (1 - .7 * strength) + warmed * .72
    lit = lit + halo * np.array([.16, .11, .07], np.float32)
    spark = np.clip(small * 1.25, 0, 1)
    lit = 1 - (1 - np.clip(lit, 0, 1)) * (1 - spark)
    # their light on the water
    down = np.zeros_like(small)
    for k in range(1, 9):
        down[k * 2:] += small[:-k * 2] * (1 - k / 9) * (.5 + .5 * ((k * 7) % 3 == 0))
    lit = 1 - (1 - np.clip(lit, 0, 1)) * (1 - np.clip(np.stack([soft(down[..., c], 1.2) for c in range(3)], -1) * wet[..., None] * .8, 0, 1))
    # words in pale ink
    T = Pen()
    T.text('THE SEA', 52, 60, 11, '#a9c6e2', spacing=1.6)
    T.text('HERE BE', 60, 448, 9, '#a9c6e2', spacing=.8)
    T.text('WALRUSES', 60, 458, 9, '#a9c6e2', spacing=.8)
    words = arr(T.im.resize((W, H), Image.LANCZOS))
    night, lit = (x * (1 - words[..., 3:] * .9) + words[..., :3] * words[..., 3:] * .9 for x in (night, lit))
    # the frame, the scroll and the compass are the same on both: a lamp near the edge must not light them up
    f = frame[..., 3:]
    brass = np.clip(frame[..., :3] * np.array([.80, .72, .72], np.float32), 0, 1)
    night, lit = (x * (1 - f) + brass * f for x in (night, lit))
    return night, lit


def main():
    night, lit = build()
    out = sys.argv[1] if len(sys.argv) > 1 else None
    for name, a, note in (('map_night', night, 'The city map by night, every lamp out (960x520 texels = 480x260 units).'),
                          ('map_lit', lit, 'The same with every lamp lit; the lamp map shows it around the lamps that burn.')):
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGB')
        if out:
            os.makedirs(out, exist_ok=True)
            im.save(os.path.join(out, name + '.png'))
        else:
            gen_ui.reg(name, im.convert('RGBA'), note=note)
    if not out:
        gen_ui.write_meta()


if __name__ == '__main__':
    main()
