"""The strings of lights that hang over the streets once lamps burn again (docs/AFTER_HOURS.md, Strings of lights).

assets/lamps/str_<place>.png, density 3: one bay of 160 units, 480 x 132 texels, dark in the upper half, burning in the lower one.
The ends meet: bay hangs beside bay from brackets on the walls. The lamps are those of the lamp map (gen_lamps.py), made small.

Usage: python3 tools/art2/ui/gen_strings.py [--sheet out.png]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops

import gen_lamps
from vec import ASSETS, INK, Layer, hx, mix, save

W, H, SAG = 480, 132, 34
Y0 = 12                                   # of the wire at a bracket
IRON, TIN, BRASS = hx('#2c2836'), hx('#7d7a86'), hx('#b98a3c')

# place: kind of lamp (gen_lamps.KINDS), how many, texels high, wire, extra
BAYS = {
    'old_quarter': (0, 9, 34, 'wire'),
    'canal_market': (1, 4, 58, 'rope'),
    'ironworks': (2, 4, 56, 'chain'),
    'neon_mile': (3, 3, 62, 'wire'),
    'underline': (4, 5, 50, 'cable'),
    'floodgate': (5, 3, 62, 'rope'),
    'uptown': (6, 4, 50, 'brass'),
    'boardwalk': (7, 12, 32, 'wire'),
}
FAIR = [hx(c) for c in ('#ffe28a', '#ff7a8a', '#8ad8ff', '#a8f08a')]
NEON = [None, hx('#5ad8ff'), hx('#ffe05a')]


def y_at(x):
    """of the wire: it hangs through"""
    t = x / W * 2 - 1
    return Y0 + SAG * (1 - t * t)


def rope(L, how):
    pts = [(x, y_at(x)) for x in np.linspace(-6, W + 6, 90)]
    if how == 'chain':
        n = 60
        for i in range(n):
            x = (i + .5) * W / n
            a = math.degrees(math.atan2(y_at(x + 1) - y_at(x - 1), 2))
            L.fill(L.ellipse(x, y_at(x), 5.2, 2.9 if i % 2 else 1.6, a), INK)
            L.fill(L.ellipse(x, y_at(x), 3.6, 1.6 if i % 2 else .8, a), TIN)
        return
    w, col = {'wire': (3.2, IRON), 'rope': (4.6, hx('#6a5a44')), 'cable': (5.4, hx('#24222c')), 'brass': (4, BRASS)}[how]
    L.fill(L.stroke(pts, w + 2.2), INK)
    L.fill(L.stroke(pts, w), col)
    L.fill(L.stroke([(x, y - w * .22) for x, y in pts], max(.8, w * .22)), mix(col, (255, 255, 255), .45), .7)
    if how == 'rope':
        for i in range(80):
            x = (i + .5) * W / 80
            L.fill(L.stroke([(x - 1.4, y_at(x) + 1.8), (x + 1.4, y_at(x) - 1.8)], 1), mix(col, INK, .5), .6)
    if how == 'cable':
        for x in range(24, W, 48):
            L.fill(L.rect(x - 4, y_at(x) - 5, x + 4, y_at(x) + 5, 1.5), TIN)
            L.fill(L.rect(x - 4, y_at(x) + 2, x + 4, y_at(x) + 5, 1.5), mix(TIN, INK, .5))


def bracket(L, brass=False):
    """half of it at either end, so that two bays make a whole one: an arm, a porcelain knob, two turns of wire"""
    col = BRASS if brass else IRON
    for x in (0, W):
        L.fill(L.rect(x - 4.5, -4, x + 4.5, Y0 + 4, 2), INK)
        L.fill(L.rect(x - 2.6, -4, x + 2.6, Y0 + 2, 1), mix(col, (255, 255, 255), .2))
        L.fill(L.ellipse(x, Y0 + 3, 9, 8), INK)
        L.fill(L.ellipse(x, Y0 + 3, 7, 6), hx('#e4ddd0'))
        L.fill(L.rect(x - 7, Y0 + 2, x + 7, Y0 + 4.6), hx('#8c7f74'))


def lamp(kind, on, high, tint=None):
    L = Layer(128, 128, 3)
    gen_lamps.KINDS[kind](L, on)
    im = L.image()
    k = high / 112.0
    im = im.resize((round(128 * k), round(128 * k)), Image.LANCZOS)
    if tint:
        r, g, b, a = im.split()
        im = Image.merge('RGBA', [ImageChops.multiply(c, Image.new('L', im.size, t)) for c, t in zip((r, g, b), tint)] + [a])
    return im


def bay(place, on):
    kind, n, high, how = BAYS[place]
    L = Layer(W, H, 3)
    rope(L, how)
    bracket(L, how == 'brass')
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    under = L.image()
    im.alpha_composite(under)
    rng = np.random.RandomState(5)
    for i in range(n):
        x = (i + .5) * W / n
        tint = FAIR[i % 4] if place == 'boardwalk' and on else (NEON[i % 3] if place == 'neon_mile' and on else None)
        if place == 'neon_mile' and tint:
            # another tube, another gas: the pink of the star turned towards it
            a = lamp(kind, on, high)
            lum = a.convert('L')
            c = Image.merge('RGBA', [lum.point(lambda v, t=t: min(255, int(v * .35 + v * t / 255 * 1.05))) for t in tint] + [a.getchannel('A')])
            pic = c
        else:
            pic = lamp(kind, on, high, tint)
        tilt = float(rng.uniform(-5, 5)) if place not in ('uptown', 'neon_mile') else 0
        pic = pic.rotate(tilt, Image.BICUBIC, center=(pic.width / 2, 0))
        im.alpha_composite(pic, (max(0, round(x - pic.width / 2)), max(0, round(y_at(x) - 1))), (0, 0))
    return im


def strip(place):
    out = Image.new('RGBA', (W, H * 2), (0, 0, 0, 0))
    out.paste(bay(place, False), (0, 0))
    out.paste(bay(place, True), (0, H))
    return out


def main():
    folder = os.path.join(ASSETS, 'lamps')
    os.makedirs(folder, exist_ok=True)
    pics = []
    for p in BAYS:
        im = strip(p)
        pics.append(im)
        f = os.path.join(folder, 'str_%s.png' % p)
        save(im, f)
        print(p, os.path.getsize(f) // 1024, 'KB')
    if '--sheet' in sys.argv:
        out = Image.new('RGBA', (W * 4, H * 4), hx('#2a2440') + (255,))
        for i, im in enumerate(pics):
            out.alpha_composite(im, (W * (i % 4), H * 2 * (i // 4)))
        out.convert('RGB').save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__':
    main()
