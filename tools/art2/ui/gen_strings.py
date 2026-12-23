"""The strings of lights that hang over the streets once lamps burn again (docs/AFTER_HOURS.md, Strings of lights).

assets/lamps/str_<place>.png, density 3: one bay of 160 units, 480 x 132 texels, dark in the upper half, burning in the lower one.
The ends meet: bay hangs beside bay from brackets on the walls. The lamps are those of the lamp map (gen_lamps.py), made small.

Usage: python3 tools/art2/ui/gen_strings.py [--sheet out.png]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import gen_lamps
from vec import ASSETS, FONT_DIR, INK, WHITE, Layer, ell_pts, hx, mix, rot_pts, save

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


# ---------------------------------------------------------------- what somebody has mended (docs/after_hours/6_art.md, section 8)
def shrunk(L, high):
    im = L.image()
    return im.resize((round(128 * high / 112.0), round(128 * high / 112.0)), Image.LANCZOS)


def lantern(on, high):
    """the paper lantern of gen_lamps without the patch: only one of the four has been through a winter"""
    L = Layer(128, 128, 3)
    gl = gen_lamps
    gl.wire(L, 18)
    red = hx('#d8342c') if on else hx('#6a2a34')
    body = L.poly(ell_pts(64, 62, 42, 33))
    if on:
        L.rad(body, hx('#ffe08a'), red, 64, 66, 46, gamma=1.1)
    else:
        L.lin(body, mix(red, WHITE, .12), mix(red, INK, .45), (30, 34), (96, 96))
    for k in (-3, -2, -1, 0, 1, 2, 3):
        rx = 42 * math.sin((k + 4) / 8 * math.pi - math.pi / 2)
        L.fill(L.stroke([(64 + rx * math.cos(t), 62 + 33 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 24)], 1.6) * body, mix(red, INK, .5), .62)
    for y0, y1, w in ((25, 34, 17), (90, 99, 17)):
        L.cel(L.rect(64 - w, y0, 64 + w, y1, 3), gl.IRON, sh_off=3, li_off=2)
    L.fill(L.rect(47, 32, 81, 34.4), gl.BRASS)
    L.fill(L.stroke([(64, 98), (64, 122)], 7), hx('#d8a83c') if on else hx('#7a6238'))
    for x in (60.4, 64, 67.6):
        L.fill(L.stroke([(x, 104), (x, 124)], 1.3), hx('#8a6420'), .8)
    gl.glint(L, 42, 52, 4, 12, 20, .32)
    L.outline(3.2)
    if on:
        gl.halo(L, 64, 62, 64, hx('#ff5a34'), .62)
    return shrunk(L, high)


def safety_lamp(on, high, number):
    """a miner's lamp from below the ground: a hook, a cap with holes, a chimney of wire mesh, a short glass, its number in chalk"""
    L, gl = Layer(128, 128, 3), gen_lamps
    brass, dark = hx('#d09a40'), hx('#3a3242')
    L.fill(L.stroke([(57, 7), (60, 0), (68, 0), (71, 7), (66, 13), (64, 21)], 5), brass)
    L.cel(L.poly([(50, 20), (78, 20), (84, 32), (44, 32)]), brass, sh_off=6, li_off=3)
    for x in (54, 64, 74):
        L.fill(L.circle(x, 27, 2.2), INK)
    mesh = L.rect(47, 32, 81, 60)
    L.lin(mesh, hx('#a08c78') if on else hx('#6c6670'), hx('#6a5a58') if on else hx('#48444e'), (47, 40), (81, 50))
    if on:
        L.fill(L.blur(L.ellipse(64, 60, 13, 15), 6) * mesh, hx('#ffe0a0'), .9)
    for i in range(-9, 10):
        for d in (-1, 1):
            L.fill(L.stroke([(64 + i * 6 - 14 * d, 32), (64 + i * 6 + 14 * d, 60)], 1.7) * mesh, INK, .75)
    glass = L.rect(44, 60, 84, 90, 4)
    if on:
        gl.glow(L, glass, 64, 76, 30, hx('#a8d2ff'), hx('#ffffff'))
        L.fill(L.poly([(64, 62), (70, 77), (64, 87), (58, 77)]), hx('#ffe08a'))
    else:
        L.lin(glass, mix(gl.GLASS, WHITE, .16), mix(gl.GLASS, INK, .3), (46, 60), (82, 90))
        L.fill(L.rect(62, 80, 66, 90), hx('#8a7a68'))
    gl.glint(L, 51, 72, 2.6, 9, 0, .45)
    for x in (42, 86):
        L.fill(L.stroke([(x, 30), (x, 92)], 4.4), mix(brass, INK, .2))
    L.cel(L.rect(41, 57, 87, 62.5, 1.5), brass, sh_off=2, li_off=2)
    L.cel(L.rect(37, 89, 91, 120, 5), brass, sh_off=6, li_off=3)
    L.fill(L.rect(41, 93.5, 87, 116, 3), dark)
    L.fill(L.text(str(number), os.path.join(FONT_DIR, 'BarlowCondensed-Bold.ttf'), 27, 64, 105, 'mm', stroke=.7), hx('#f4f0e4'), .95)
    L.outline(3)
    if on:
        gl.halo(L, 64, 74, 62, hx('#a8d4ff'), .62)
    return shrunk(L, high)


def dented(pic):
    """something heavy has gone past"""
    q = 4
    a, (w, h) = np.asarray(pic.resize((pic.width * q, pic.height * q), Image.LANCZOS)), pic.size
    yy, xx = np.mgrid[0:h * q, 0:w * q].astype(np.float32) / q
    k = np.exp(-((yy - h * .56) / (h * .13)) ** 2) * np.clip((xx - w * .42) / (w * .30), 0, 1)
    sx, sy = np.clip((xx + k * w * .13) * q, 0, w * q - 1).astype(int), np.clip((yy + k * h * .03) * q, 0, h * q - 1).astype(int)
    return Image.fromarray(a[sy, sx], 'RGBA').resize((w, h), Image.LANCZOS)


def one_dark_point(lit, dark):
    """the gas never got into the last corner: the right arm of the star"""
    w, h = lit.size
    m = Image.new('L', (w * 4, h * 4), 0)
    c = (w * 2.06, h * 4 * 70 / 128)
    ImageDraw.Draw(m).polygon([(c[0] + w * .34, c[1] - h * .74), (w * 4, c[1] - h * 1.5), (w * 4, c[1] + h * .2), (c[0] + w * .60, c[1] + h * .10)], fill=255)
    return Image.composite(dark, lit, m.resize((w, h), Image.LANCZOS))


def knotted(pic):
    """the ring has been in the harbor since 1971"""
    w, h = pic.size
    pic.paste((0, 0, 0, 0), (0, 0, w, round(h * .115)))
    L, c, r = Layer(w, h, 4), w / 2, hx('#b89a6a')
    for q, b in (([(c - 3, -1), (c + 3.5, 5), (c - 2.5, 9.5)], 3.4), ([(c + 3, -1), (c - 3.5, 5), (c + 2.5, 9.5)], 3.4), ([(c - 5.6, 4.2), (c + 5.6, 5.6)], 4.2), ([(c + 5, 6), (c + 9, 12)], 2.6)):
        L.fill(L.stroke(q, b + 2.2), INK)
        L.fill(L.stroke(q, b), r)
        L.fill(L.stroke([(x - .3, y - .6) for x, y in q], b * .3), mix(r, WHITE, .5), .8)
    pic.alpha_composite(L.image())
    return pic


def extras(L, place, on):
    """on the cord itself"""
    if place == 'ironworks':                                                # a carabiner where a link has gone
        x, y = W * .5, y_at(W * .5)
        L.fill(L.rect(x - 9, y - 6.4, x + 9, y + 6.4, 6), INK)
        L.fill(L.rect(x - 7.4, y - 4.8, x + 7.4, y + 4.8, 4.8), hx('#d8583a'))
        L.erase(L.rect(x - 4.8, y - 2.2, x + 4.8, y + 2.2, 2.2))
        L.fill(L.stroke([(x - 3, y + 3.5), (x + 4, y + 3.5)], 1.7), hx('#f0ece4'))
        L.fill(L.stroke([(x - 5, y - 3.8), (x + 3, y - 3.8)], .9), hx('#ffc0a0'))
    if place == 'boardwalk':
        cols = [hx(c) for c in ('#e8604a', '#4aa8c8', '#f0c040', '#6cb868')]
        for i in range(4):
            x = (i * 3 + 2) * W / 12
            y, y2 = y_at(x - 7), y_at(x + 7)
            col = cols[i] if on else mix(cols[i], INK, .30)
            f = L.poly([(x - 7.5, y), (x + 7.5, y2), (x + 1.4 - i % 2 * 2.6, max(y, y2) + 19)])
            L.fill(L.dil(f, 1.6), INK)
            L.fill(f, col)
            L.fill(L.poly([(x - 7.5, y), (x - 1, y), (x + 1.4 - i % 2 * 2.6, max(y, y2) + 19)]), mix(col, WHITE, .3), .7)
            L.fill(L.stroke([(x - 7.5, y + .5), (x + 7.5, y2 + .5)], 2.6), hx('#f4ead8') if on else hx('#a8a0a4'))


def bay(place, on):
    kind, n, high, how = BAYS[place]
    L = Layer(W, H, 3)
    rope(L, how)
    bracket(L, how == 'brass')
    extras(L, place, on)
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
        if place == 'old_quarter' and i == 5:                               # Dot had no other
            pic = lamp(kind, on, high * 1.32, hx('#ffd884') if on else hx('#fff0c8'))
        elif place == 'canal_market' and i != 2:
            pic = lantern(on, high)
        elif place == 'ironworks' and i == 1:
            pic = dented(pic)
        elif place == 'neon_mile' and on and i == 2:
            pic = one_dark_point(pic, lamp(kind, False, high))
        elif place == 'underline':
            pic = safety_lamp(on, high, (4, 8, 11, 12, 27)[i])
        elif place == 'floodgate' and i == 1:
            pic = knotted(pic)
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
