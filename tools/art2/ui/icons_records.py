"""The record shelf of Line 4: twenty discs (a black disc, a label in two colors, a fat letter, one tiny picture) and the seven sleeves
that the fair sells for tickets. 40 x 40 units at density 4. Loaded by icons_line.py."""
import math

import numpy as np

from gen_icons import REG
from vec import hx, mix, bez, star_pts, ell_pts, rot_pts, INK
from line_kit import U, wave


class Tiny:
    """The picture on the lower half of a label: x -7 to 7, y -4 to 4, drawn in the colors of the label."""
    def __init__(self, L, x, y, on, k=1.0):
        self.L, self.x, self.y, self.on, self.k = L, x, y, on, k

    def q(self, pts):
        return [(self.x + a * self.k, self.y + b * self.k) for a, b in pts]

    def poly(self, pts, col, sh=.5):
        m = self.L.poly(self.q(pts)) * self.on
        self.L.bare(m, col, sh, 0) if sh else self.L.fill(m, col)

    def ell(self, x, y, rx, ry, col, sh=.4, rot=0):
        m = self.L.ellipse(self.x + x * self.k, self.y + y * self.k, rx * self.k, ry * self.k, rot) * self.on
        self.L.bare(m, col, sh, 0) if sh else self.L.fill(m, col)

    def line(self, pts, w, col):
        self.L.fill(self.L.stroke(self.q(pts), w * self.k) * self.on, col)


def black(L, x=20, y=20, r=19.0):
    disc = L.circle(x, y, r)
    L.fill(disc, hx('#201c28'))
    for k in range(6):
        q = r - 1.1 - k * .95
        L.fill(np.clip(L.circle(x, y, q) - L.circle(x, y, q - .3), 0, 1), hx('#3c3648') if k != 3 else hx('#0f0c14'))
    X, Y = L.coords()
    ang = np.degrees(np.arctan2(Y - y, X - x))
    for a, w, s in ((-128, 17, .42), (52, 15, .24)):                                               # the lamp turns with every record
        d = np.abs((ang - a + 180) % 360 - 180)
        L.fill(np.clip(1 - d / w, 0, 1) * disc, hx('#b8b4d0'), s)
    L.fill(np.clip(disc - L.shift(disc, .6, .7), 0, 1), hx('#6a6480'), .8)
    return disc


def disc(letter, a, b, ink=None):
    """Upper half in color `a` with the letter in `b`, lower half in `b` with the picture in `a`."""
    a, b = hx(a), hx(b)

    def reg(fn):
        def make():
            L = U(40, 40, 4, 4)
            black(L)
            L.fill(L.circle(20, 20, 13.5), hx('#0f0c14'))
            lab = L.circle(20, 20, 13.0)
            L.fill(lab, a)
            low = lab * L.rect(0, 20.9, 40, 40)
            L.fill(low, b)
            L.fill(np.clip(lab - L.circle(20, 20, 12.3), 0, 1) * (1 - L.rect(0, 20.9, 40, 40)), b)
            L.fill(np.clip(lab - L.circle(20, 20, 12.3), 0, 1) * L.rect(0, 20.9, 40, 40), a)
            L.fill(L.shift(L.text(letter, slab, 13.2, 20, 14.1, 'mm'), .5, .6) * lab, mix(a, INK, .62), .8)
            L.fill(L.text(letter, slab, 13.2, 20, 14.1, 'mm') * lab, ink or b)
            fn(Tiny(L, 20, 27.0, lab, 1.12), a, b)
            L.fill(lab * L.poly([(4, 4), (18, 4), (6, 34)]), (255, 255, 255), .10)
            L.fill(L.circle(20, 20.9, 1.35), mix(a, INK, .5))
            L.fill(L.circle(20, 20.9, .95), hx('#0f0c14'))
            L.outline(.9, INK)
            return L.image()
        REG['disc_' + letter.lower()] = make
        return fn
    return reg


from line_kit import F  # noqa: E402
slab = F['slab']


@disc('A', '#d8342c', '#1e1a24', ink=(255, 240, 220))
def _(t, a, b):
    for s in (-1, 1):                                                                              # two mouths, both open
        t.poly([(s * x, y) for x, y in bez((6.6, -2.6), (4.2, -4.4), (1.0, -.4)) + bez((1.0, .3), (4.2, 5.0), (6.6, 2.6))], a, .5)
        t.poly([(s * x, y) for x, y in bez((5.8, -1.7), (4.0, -2.8), (2.0, 0)) + bez((2.0, 0), (4.0, 3.2), (5.8, 1.8))], hx('#5a1020'), 0)
        t.poly([(s * x, y) for x, y in [(5.4, -1.5), (4.0, -2.0), (3.0, -1.1), (5.6, -.7)]], (255, 255, 255), 0)


@disc('B', '#f8c230', '#2f56a0')
def _(t, a, b):
    for x, y in ((-3.6, -.3), (3.4, .6)):
        t.poly([(x + (3.3 + .5 * math.sin(3 * k / 20 * math.pi + x)) * math.cos(k * math.pi / 20), y + (2.7 + .4 * math.sin(k * .5 + x)) * math.sin(k * math.pi / 20)) for k in range(40)], hx('#fffaf0'), .5)
        t.ell(x - .1, y - .2, 1.5, 1.35, a, .45)
        t.ell(x - .6, y - .7, .45, .35, (255, 255, 255), 0)


def heel(t, x, y, k, col, sole, flip=1, rot=0.0):
    """A shoe with a heel, toe to the right (flip -1: to the left), about 8 k wide."""
    f = lambda pts: [(x + flip * a, y + b) for a, b in rot_pts([(p[0] * k, p[1] * k) for p in pts], rot, 0, 0)]
    t.poly(f([(-3.7, 3.0), (-3.0, 3.0), (-2.2, .4), (-3.8, -.2)]), sole, 0)
    t.poly(f(bez((-4.0, -2.8), (-2.6, -2.0), (-1.4, .0)) + bez((-1.4, .0), (.6, 1.6), (2.4, 1.1)) + bez((2.4, 1.1), (4.4, 1.4), (4.4, 3.0)) + [(.8, 3.0)] + bez((.8, 3.0), (-1.4, 1.2), (-3.4, .9)) + bez((-3.4, .9), (-4.4, .0), (-4.0, -2.8))), col, .5)


@disc('C', '#f08030', '#6a1c34', ink=(255, 236, 200))
def _(t, a, b):
    heel(t, -3.0, -1.0, .78, a, hx('#ffd0a0'), 1, -12)                                              # one, two
    heel(t, 3.0, 1.0, .78, hx('#ffd0a0'), a, -1, -12)


@disc('D', '#8a8a96', '#f4b8c8', ink=(255, 240, 244))
def _(t, a, b):
    t.poly([(-.1, -3.9), (-2.4, -3.9), (-4.2, .2), (-.1, .2)], a, .6)                              # his half
    t.poly([(-.1, .2), (-.9, .2), (-.9, 2.6), (-2.6, 3.4), (-2.6, 4.0), (-.1, 4.0)], hx('#5c5c6a'), 0)
    for k in range(4):                                                                             # hers was there
        t.line([(.9, -3.6 + k * 1.9), (.9, -2.8 + k * 1.9)], .4, hx('#c07890'))
    for p in ([(1.6, -3.8), (2.4, -3.8)], [(2.9, -2.6), (3.4, -1.4)], [(3.9, -.4), (4.0, .2)], [(2.6, .2), (1.8, .2)]):
        t.line(p, .4, hx('#c07890'))


@disc('E', '#7a4ab0', '#f6ead0')
def _(t, a, b):
    t.poly([(-6, 1.6)] + bez((-6, 1.6), (-6.2, -.8), (-4.4, -.8)) + bez((-4.4, -.8), (-1.8, .8), (.4, -1.0)) + bez((.4, -1.0), (1.2, -3.0), (3.6, -1.6)) + bez((3.6, -1.6), (6.6, .4), (6.0, 2.0)) + [(6, 2.8), (-6, 2.8)], a, .6)
    t.poly([(-6.2, 2.5), (6.2, 2.5), (6.0, 3.4), (-6.0, 3.4)], hx('#c8a070'), 0)
    t.poly(bez((.2, -.9), (-1.0, .4), (.8, 1.8)) + bez((4.6, 1.6), (4.6, -.4), (3.0, -1.6)) + bez((3.0, -1.6), (1.4, -2.6), (.2, -.9)), hx('#a878d8'), .3)
    t.ell(1.8, -2.4, 1.3, 1.1, hx('#fffaf0'), .4)


@disc('F', '#2f8a54', '#fbf8ee')
def _(t, a, b):
    t.poly([(-2.2, -3.9), (-1.0, -3.9), (-.8, .4), (-2.0, .4)], a, 0)
    t.poly([(-2.2, .1), (2.6, .1), (3.0, 1.3), (-2.2, 1.3)], a, .4)
    for x, d in ((-1.8, -.3), (2.4, .4)):
        t.line([(x, 1.3), (x + d, 4.0)], .9, a)
    t.line([(-.9, -3.0), (-.9, 0)], .3, hx('#1a5a38'))
    t.line([(-6.4, 4.0), (6.4, 4.0)], .5, hx('#b8c8b8'))


@disc('I', '#26305e', '#ffd84a')
def _(t, a, b):
    for k in range(9):                                                                             # a sheep. It is counting.
        w = k * 2 * math.pi / 9
        t.ell(1.1 + 3.4 * math.cos(w), -.2 + 1.9 * math.sin(w), 1.5, 1.4, (255, 252, 244), .3)
    t.ell(1.1, -.2, 3.6, 2.2, (255, 252, 244), 0)
    for x in (-.8, 3.2):
        t.line([(x, 2.4), (x, 4.0)], .8, a)
    t.ell(-3.4, -.6, 2.0, 2.4, a, .4)
    for x in (-4.3, -2.6):
        t.ell(x, -1.1, .95, 1.05, (255, 255, 255), 0)
        t.ell(x + .05, -1.0, .38, .42, INK, 0)


@disc('J', '#28b0c4', '#d8302c', ink=(255, 246, 230))
def _(t, a, b):
    t.poly([(-5.4, 3.9), (-4.5, 3.9), (-3.6, .8), (-5.6, .2)], hx('#104a58'), 0)                     # one heel, at full speed
    t.poly(bez((-6.0, -3.4), (-4.0, -2.2), (-2.4, .2)) + bez((-2.4, .2), (.6, 2.4), (3.4, 1.9)) + bez((3.4, 1.9), (6.4, 2.2), (6.6, 3.9)) + [(1.6, 3.9)] + bez((1.6, 3.9), (-1.8, 1.8), (-5.0, 1.6)) + bez((-5.0, 1.6), (-6.4, .4), (-6.0, -3.4)), a, .6)
    t.line(bez((-3.6, -1.4), (-1.6, -2.6), (-.6, .8)), .6, a)
    for y, x in ((-2.0, 1.6), (-.4, 3.4)):
        t.line([(x, y), (x + 3.4, y)], .45, hx('#ffd0b8'))


@disc('L', '#6e4428', '#e8b84a')
def _(t, a, b):
    skin = hx('#f0c090')
    t.poly([(-6.8, .8), (-3.6, .4), (-3.6, 3.4), (-6.8, 3.6)], a, .3)
    t.poly([(-3.8, .6)] + bez((-3.8, .6), (-1.6, -.4), (-.4, .4)) + bez((.2, .8), (3.4, .4), (6.4, .3)) + bez((6.4, .3), (7.0, 1.4), (5.6, 1.6)) + bez((5.6, 1.6), (4.8, 3.4), (1.0, 3.6)) + [(-3.8, 3.3)], skin, .6)
    t.poly(bez((-2.0, .2), (-1.6, -2.2), (-.2, -2.0)) + bez((-.2, -2.0), (.4, -1.6), (-.4, .6)), skin, .3)
    for x in (2.0, 3.6, 5.0):
        t.line([(x, .7), (x + .7, 1.4)], .3, hx('#a86840'))


@disc('M', '#e88a9c', '#6e4430', ink=(255, 246, 236))
def _(t, a, b):
    t.poly([(-1.7, -2.6), (1.7, -2.6), (2.0, -.6), (4.6, 0), (4.0, 4.0), (-4.0, 4.0), (-4.6, 0), (-2.0, -.6)], a, .5)
    t.line([(-1.7, -2.6), (-1.1, -3.9), (1.1, -3.9), (1.7, -2.6)], .5, a)
    t.line([(-6.8, .6), (-4.4, -.2), (4.4, -.2), (6.8, .6)], .7, a)
    t.poly([(-1.8, 1.0), (1.8, 1.0), (1.6, 3.0), (-1.6, 3.0)], hx('#fff0e6'), 0)
    t.poly([(0, 2.7), (-.9, 1.8), (-.5, 1.3), (0, 1.6), (.5, 1.3), (.9, 1.8)], hx('#d8342c'), 0)


@disc('N', '#1f7f80', '#ffd23c')
def _(t, a, b):
    t.poly([(-1.4, -2.6), (-7.6, -4.6), (-7.6, 3.6), (-1.4, 1.6)], hx('#fff6c4'), 0)
    t.poly([(-1.2, -2.9), (2.4, -2.2), (4.2, -1.0), (4.2, .8), (2.4, 2.0), (-1.2, 2.7)], a, .6)
    t.ell(-1.2, -.1, 1.1, 2.8, hx('#fffdf0'), 0)
    t.poly([(1.2, 2.0), (2.8, 2.0), (3.4, 4.0), (.6, 4.0)], hx('#14504f'), 0)


@disc('O', '#cc2f2c', '#f8ecd0')
def _(t, a, b):
    t.line(bez((2.8, -.8), (5.8, -1.4), (5.4, 1.0), (2.4, 2.0)), .9, a)
    t.poly([(-3.6, -1.6), (3.4, -1.6)] + bez((3.4, -1.6), (3.2, 2.6), (1.4, 2.8)) + [(-1.6, 2.8)] + bez((-1.6, 2.8), (-3.4, 2.6), (-3.6, -1.6)), a, .7)
    t.ell(-.1, -1.6, 3.4, .7, hx('#4a2618'), 0)
    t.line([(-4.8, 3.6), (4.6, 3.6)], .8, a)
    for x in (-1.4, 1.2):
        t.line(bez((x, -2.7), (x - .9, -3.3), (x + .3, -4.2)), .45, hx('#c8a890'))


@disc('P', '#d8302c', '#f8f5ee')
def _(t, a, b):
    blue = hx('#2c4e9a')
    t.L.fill(t.L.rect(0, 20.9, 40, 22.6) * t.on, blue)
    g, gd = hx('#f0b83a'), hx('#a8702a')                                                             # the tuba in it
    t.line(ell_pts(-.2, 1.1, 2.9, 2.2), 1.5, g)
    t.line([(2.6, 1.6), (2.6, -1.8)], 1.6, g)
    t.poly([(1.0, -3.7), (6.4, -3.7), (3.6, -1.0), (1.8, -1.0)], g, .5)
    t.ell(3.7, -3.6, 2.9, .7, gd, 0)
    for x in (-1.4, -.1, 1.2):
        t.line([(x, -1.6), (x, .8)], .6, gd)
    t.line([(-3.0, .6), (-4.8, -1.6), (-5.8, -1.6)], .7, g)


@disc('Q', '#f6f4ee', '#e6e4e0', ink=(255, 255, 255))
def _(t, a, b):
    w, g = (255, 255, 255), hx('#a8a8b4')
    t.L.fill(t.L.shift(t.L.rect(18.9, 22.6, 21.1, 28.4, r=1.1), .4, .5), g)
    t.poly([(-3.0, 1.0), (2.8, 1.0), (3.2, 4.4), (-3.0, 4.4)], w, .6)
    t.ell(0, -3.0, 1.15, 1.2, w, .3)
    t.poly([(-1.15, -3.0), (1.15, -3.0), (1.15, 1.6), (-1.15, 1.6)], w, .3)
    t.line([(1.2, -3.0), (1.2, 1.0)], .4, g)
    for y in (2.1, 3.2):
        t.line([(1.2, y), (3.0, y)], .35, g)
    t.line([(-6.0, -1.2), (-3.0, -1.2)], .5, g)
    t.line([(3.0, -1.2), (6.0, -1.2)], .5, g)


@disc('R', '#51607a', '#d4dce6')
def _(t, a, b):
    t.poly([(0, -4.0)] + bez((0, -4.0), (3.4, .4), (2.6, 2.0)) + bez((2.6, 2.0), (1.6, 4.0), (0, 4.0)) + bez((0, 4.0), (-1.6, 4.0), (-2.6, 2.0)) + bez((-2.6, 2.0), (-3.4, .4), (0, -4.0)), hx('#4a86c8'), .7)
    t.ell(-1.0, 1.4, .5, 1.1, (255, 255, 255), 0, 20)
    for x in (-5.4, 5.0):
        t.line([(x + .5, -1.8), (x - .3, .8)], .6, a)


@disc('S', '#6cb6e4', '#e8bc4c', ink=(255, 252, 236))
def _(t, a, b):
    t.ell(0, .3, 4.4, 3.7, (255, 253, 246), .5)
    t.ell(0, .2, 3.1, 2.6, a, 0)
    t.ell(-.8, -.1, 1.5, 1.2, hx('#a85a34'), .4)
    t.ell(1.3, .9, 1.2, .8, hx('#6aa84a'), .3)
    t.line([(-6.0, -2.4), (-6.0, 3.6)], .6, (255, 253, 246))
    for x in (-6.6, -5.4):
        t.line([(x, -3.4), (x, -1.6)], .4, (255, 253, 246))
    t.line([(-6.6, -1.6), (-5.4, -1.6)], .4, (255, 253, 246))
    t.line([(6.0, -3.2), (6.0, 3.6)], .8, (255, 253, 246))


@disc('U', '#7a8038', '#e8883a', ink=(255, 238, 200))
def _(t, a, b):
    t.poly([(-5.4, -3.2)] + bez((-5.4, -3.2), (0, -2.8), (5.4, -3.2)) + [(5.8, 1.4), (-5.8, 1.4)], a, .5)
    t.poly([(-7.0, -1.0), (-4.8, -1.0), (-4.8, 3.0), (-7.0, 3.0)], a, .4)
    t.poly([(4.8, -1.0), (7.0, -1.0), (7.0, 3.0), (4.8, 3.0)], a, .4)
    t.poly([(-4.8, .4)] + bez((-4.8, .4), (-2.4, .2), (-1.6, 1.4)) + bez((-1.6, 1.4), (0, 2.7), (1.6, 1.4)) + bez((1.6, 1.4), (2.4, .2), (4.8, .4)) + [(4.8, 3.0), (-4.8, 3.0)], hx('#a4aa58'), .3)
    t.line(bez((-1.7, 1.3), (0, 2.8), (1.7, 1.3)), .5, hx('#484c1c'))
    for x in (-6.0, 6.0):
        t.line([(x, 3.0), (x, 4.0)], .8, hx('#5a2c18'))


@disc('W', '#fbfaf6', '#7c88a0', ink=hx('#8a94a8'))
def _(t, a, b):
    skin = hx('#e8a878')
    heel(t, -2.4, 1.2, .82, hx('#dfe3ec'), hx('#38425c'), 1, 62)                                     # shoes in one hand: it was a long evening
    heel(t, .8, 1.4, .82, a, hx('#38425c'), 1, 78)
    t.poly([(7.4, -4.8), (7.8, -2.2), (3.6, -1.6), (3.2, -4.0)], hx('#38425c'), .3)
    t.ell(1.6, -2.6, 2.3, 1.45, skin, .5)
    for x in (.4, 1.5, 2.6):
        t.line([(x, -2.5), (x - .1, -1.4)], .35, hx('#8a5030'))


@disc('T', '#efe6cc', '#efe6cc', ink=hx('#efe6cc'))
def _(t, a, b):
    L = t.L                                                                                        # a blank label, tape, ballpoint
    blank = L.circle(20, 20, 13)
    L.fill(blank, hx('#efe6cc'))
    L.fill(np.clip(blank - L.circle(20, 20, 12.4), 0, 1), hx('#c8b890'))
    tape = L.poly(rot_pts([(7.4, 9.8), (32.6, 9.8), (32.6, 18.2), (7.4, 18.2)], -5, 20, 14))
    L.fill(L.shift(tape, .4, .6) * L.circle(20, 20, 19), INK, .4)
    L.fill(tape, hx('#fffdf2'))
    L.fill(np.clip(tape - L.shift(tape, 0, -.7), 0, 1), hx('#d8d0b8'))
    L.word('TESS, 9', 'marker', 6.0, 20, 14.1, hx('#2a48b4'), rot=-5, on=tape)
    t.poly(rot_pts([(-.8, -.6), (.8, -.6), (.5, 5.0), (-.5, 5.0)], 38, 0, 0), hx('#3a3648'), .3)
    x, y = rot_pts([(0, -1.6)], 38, 0, 0)[0]
    t.ell(x, y, 2.0, 2.3, hx('#aab2c0'), .6, 38)
    for d in (-.8, 0, .8):
        t.line(rot_pts([(-1.6, -1.6 + d), (1.6, -1.6 + d)], 38, 0, 0), .25, hx('#5a6070'))
    t.line(bez((-2.9, 3.6), (-5.6, 5.4), (-6.2, 2.6)), .5, hx('#3a3648'))
    for r in (3.4, 4.8):
        t.line([(x + r * math.cos(math.radians(k)), y + r * math.sin(math.radians(k))) for k in range(-35, 25, 6)], .5, hx('#d8342c'))


@disc('K', '#1f6a48', '#e8bc4c')
def _(t, a, b):
    t.line(bez((-2.6, -1.0), (0, -5.2), (2.6, -1.0)), .7, a)
    t.poly([(2.2, .2), (5.6, -2.0), (6.2, -1.2), (2.8, 2.6)], a, .3)
    t.poly([(-2.0, -1.2), (2.0, -1.2)] + bez((2.0, -1.2), (4.2, .8), (3.4, 3.4)) + [(-3.4, 3.4)] + bez((-3.4, 3.4), (-4.2, .8), (-2.0, -1.2)), a, .7)
    t.poly([(-6.6, 1.4), (-4.4, 1.4), (-4.4, 2.6), (-6.6, 2.6)], a, .3)                             # its cap, taken off
    t.ell(-5.5, .9, .55, .55, a, 0)
    t.poly([(-7.0, 2.6), (-4.0, 2.6), (-4.0, 3.3), (-7.0, 3.3)], a, 0)
    t.ell(-1.6, 1.0, .5, .9, hx('#7ac09a'), 0, 20)


# ------------------------------------------------------------------------------------------------ the seven sleeves
def sleeve(name, base):
    def reg(fn):
        def make():
            L = U(40, 40, 4, 4)
            black(L, 23.0, 20.4, 15.6)
            card = L.rect(1.4, 2.6, 34.4, 37.6, r=.6)
            L.fill(L.shift(card, 1.0, .3) * L.circle(23, 20.4, 15.6), hx('#0c0a10'), .6)
            L.fill(np.clip(L.dil(card, .5) - card, 0, 1), INK)
            L.fill(card, base)
            fn(L, card)
            edge = np.clip(card - L.shift(card, -.55, -.55), 0, 1)
            L.fill(edge, INK, .32)
            L.fill(np.clip(card - L.shift(card, .45, .45), 0, 1), (255, 250, 235), .38)
            worn = np.clip(L.circle(24.5, 20.2, 14.2) - L.circle(24.5, 20.2, 13.7), 0, 1) * card       # the record has worn a ring into the card
            L.fill(worn, (255, 250, 235), .13)
            L.outline(.9, INK)
            return L.image()
        REG['rec_' + name] = make
        return fn
    return reg


@sleeve('marquee', '#1c1626')
def _(L, c):
    pink, hot = hx('#ff7ac4'), hx('#fff0f8')
    L.rad(c, hx('#5a2450'), hx('#1c1626'), 18, 20, 20)
    pts = [(4.2 + 27.4 * i / 7, y) for y in (5.4, 34.8) for i in range(8)] + [(x, 5.4 + 29.4 * i / 8) for x in (4.2, 31.6) for i in range(1, 8)]
    glow = np.zeros_like(L.a)
    for x, y in pts:
        glow = np.maximum(glow, L.circle(x, y, 1.6))
    L.add(L.blur(glow, .9) * c, pink, .65)
    for i, (x, y) in enumerate(pts):
        L.fill(L.circle(x, y, 1.25), pink)
        L.fill(L.circle(x - .25, y - .3, .62), hot)
    for word, y, s in (('MARQUEE', 14.6, 5.5), ('NIGHTS', 21.2, 7.2)):
        L.fill(L.shift(L.text(word, F['lime'], s, 17.9, y, 'mm'), .5, .5) * c, hx('#a02874'))
        L.fill(L.text(word, F['lime'], s, 17.9, y, 'mm') * c, hx('#fff0f8'))
    L.fill(L.poly(star_pts(17.9, 29, 3.4, 1.5, 5)), hx('#ffd84a'))


@sleeve('tide', '#2f8a80')
def _(L, c):
    L.lin(c, hx('#7fd0b8'), hx('#175a5c'), (0, 10), (0, 37))
    L.fill(L.rect(0, 0, 40, 9.5) * c, hx('#f2e2b8'))
    L.fill(L.poly([(0, 14)] + wave(0, 40, 10.6, .7, 4) + [(40, 14)]) * c, hx('#7fd0b8'))
    L.line(wave(0, 40, 10.4, .7, 4), .6, (255, 255, 250), c)
    L.word('LOW TIDE', 'bebas', 7.0, 17.9, 6.6, hx('#1f5a58'), spacing=.8)
    L.fill(L.poly([(0, 34)] + wave(0, 36, 33.4, .5, 1.5) + [(36, 40), (0, 40)]) * c, hx('#c8b078'))
    L.fill(L.ellipse(17.6, 34.2, 9.4, 1.0) * c, hx('#8a7448'))
    boot = L.poly([(12.4, 15.0), (20.2, 14.6), (20.0, 25.4)] + bez((20.0, 25.4), (26.6, 26.6), (27.2, 32.2)) + [(27.0, 33.6), (11.8, 33.6), (12.6, 26)])
    L.part(boot, '#7a4a30', 1.4, .5)
    L.fill(L.poly([(11.8, 32.2), (27.3, 32.2), (27.0, 33.9), (11.8, 33.9)]), hx('#3a2430'))
    L.part(L.ellipse(16.3, 14.8, 3.9, 1.2), '#4a2a26', .2, 0)
    for y in (18, 20.6, 23.2):
        L.line([(17.0, y), (20.0, y + .7)], .6, hx('#f0d8a0'))
    L.part(L.poly(bez((24.6, 18.4), (27.8, 15.6), (30.6, 18.4)) + [(32.6, 16.8), (32.4, 20.2), (30.6, 18.8)] + bez((30.6, 18.8), (27.8, 21.2), (24.6, 18.4))), '#ffa040', .5, .2)
    L.fill(L.circle(26.6, 18.0, .4), INK)
    for x, y, r in ((21.6, 12.8, .7), (22.8, 15.4, .5), (6.6, 20, .8), (8, 15.6, .5)):
        L.fill(np.clip(L.circle(x, y, r) - L.circle(x, y, r - .28), 0, 1), (255, 255, 255))
    L.line(bez((5.4, 34), (3.2, 29), (6.4, 26), (5.0, 22.4)), 1.0, hx('#2a7a4c'), c)


@sleeve('rail', '#5a3826')
def _(L, c):
    L.lin(c, hx('#6e4630'), hx('#4a2c20'), (0, 2), (30, 38))
    L.fill(L.poly([(25.4, 0), (27.0, 0), (13.4, 40), (9.4, 40)]) * c, hx('#2c1814'), .5)
    L.fill(L.poly([(24.6, 0), (25.8, 0), (12.0, 40), (8.6, 40)]) * c, hx('#fffaf0'))
    L.word('THIRD', 'bebas', 7.6, 4.0, 9.0, hx('#e8c08a'), 'lm', spacing=.5)
    L.word('RAIL', 'bebas', 7.6, 32.4, 32.6, hx('#e8c08a'), 'rm', spacing=.5)


def horse(L, x, y, k, flip, coat, mane):
    q = lambda pts: [(x + flip * a * k, y + b * k) for a, b in pts]
    for i in range(5):
        L.part(L.ellipse(*q([(-3.2 - i * .85, -5.0 + i * 2.6)])[0], 2.1 * k, 1.9 * k), mane, .4, .2)
    L.part(L.poly(q([(-6.4, 11)] + bez((-6.4, 11), (-6.2, 0), (-2.6, -5.4)) + [(-2.6, -8.6), (-.8, -6.6)] + bez((-.8, -6.6), (3.0, -4.6), (6.4, -.6)) + bez((6.4, -.6), (7.4, 1.0), (5.8, 1.2)) + [(2.2, .4), (4.8, 3.0)] + bez((4.8, 3.0), (3.4, 4.6), (1.2, 2.6)) + bez((1.2, 2.6), (2.0, 6.6), (4.0, 11)))), coat, .9, .4)
    L.fill(L.poly(q([(2.4, .5), (5.6, 1.1), (4.6, 2.8)])), hx('#8a2438'))
    L.line(q(bez((-.2, -3.6), (.9, -4.8), (2.0, -3.4))), .55, INK)                                     # eyes shut, high note
    L.line(q([(-.6, 1.4), (1.8, -2.0), (4.6, .2)]), .7, hx('#d8302c'))
    L.fill(L.circle(*q([(-.6, 1.2)])[0], .8), hx('#ffd84a'))


@sleeve('ladies', '#f4c860')
def _(L, c):
    for k in range(12):
        a = math.radians(k * 30 + 6)
        L.fill(L.poly([(17.9, 21), (17.9 + 40 * math.cos(a), 21 + 40 * math.sin(a)), (17.9 + 40 * math.cos(a + .26), 21 + 40 * math.sin(a + .26))]) * c, hx('#f8e0a0'))
    keep = L.a.copy()
    horse(L, 10.4, 27.6, .98, 1, hx('#fbf6ec'), hx('#e87a9c'))
    horse(L, 25.6, 27.6, .98, -1, hx('#5a4a78'), hx('#5ac0c0'))
    L.fill(L.rect(1.4, 3.4, 34.4, 12.2) * c, hx('#b0283a'))
    L.word('BOTH LADIES', 'rye', 4.35, 17.9, 7.8, hx('#ffe6a0'))
    L.c *= keep[..., None]; L.a *= keep
    for x in (17.9,):
        L.fill(L.ellipse(x - .9, 19.2, 1.1, .85, -18), hx('#5a2438'))
        L.fill(L.rect(x - .15, 14.8, x + .4, 19.2), hx('#5a2438'))
        L.fill(L.poly([(x - .15, 14.8), (x + 2.2, 16.2), (x + 2.0, 17.4), (x - .1, 16.0)]), hx('#5a2438'))


@sleeve('morning', '#ffb468')
def _(L, c):
    L.lin(c, hx('#7ab4d8'), hx('#ffc078'), (0, 2), (0, 26))
    L.add(L.blur(L.circle(20, 20, 9), 2) * c, hx('#ffd070'), .4)
    L.fill(L.circle(20, 20, 8.0) * c, hx('#ffe88a'))
    L.fill(L.circle(20, 20, 6.8) * c, hx('#fff6c8'))
    far = L.poly([(0, 28), (5, 28), (5, 25.4), (10, 25.4), (10, 28.6), (26, 28.6), (26, 24.6), (31, 24.6), (31, 27), (36, 27), (36, 40), (0, 40)]) * c
    L.fill(far, hx('#a8688a'))
    L.fill(L.poly([(1, 38), (1, 32.6), (13, 29.0), (36, 33.4), (36, 38)]) * c, hx('#4a3058'))
    ch = L.rect(16.4, 13.6, 23.6, 33) * c
    L.part(ch, '#a8452e', 1.4, .5)
    for i, y in enumerate((17.4, 20.0, 22.6, 25.2, 27.8, 30.4)):
        L.fill(L.rect(16.4, y, 23.6, y + .4) * ch, hx('#6a2430'))
        L.fill(L.rect(18.4 + 2.6 * (i % 2), y, 18.8 + 2.6 * (i % 2), y + 2.6) * ch, hx('#6a2430'))
    L.part(L.rect(15.4, 12.0, 24.6, 14.8, r=.3), '#c85a3a', .6, .3)
    L.word('Bellwether,', 'oleo', 6.0, 3.0, 7.0, hx('#fffaf0'), 'lm')
    L.word('Morning', 'oleo', 6.0, 3.0, 35.0, hx('#ffe08a'), 'lm')


@sleeve('floors', '#24405a')
def _(L, c):
    L.lin(c, hx('#2f5a78'), hx('#1a2c44'), (0, 3), (0, 38))
    for i in range(16):
        L.fill(L.rect(3.2, 4.4 + i * 2.1, 7.4, 5.4 + i * 2.1) * c, hx('#ffd860') if i in (2, 7, 12) else hx('#4a7490'))
    L.fill(L.text('31', F['slab'], 13, 21.6, 10.4, 'mm'), hx('#f8ecd0'))
    L.fill(L.text('1', F['slab'], 9, 21.6, 33, 'mm'), hx('#f8ecd0'))
    L.part(np.clip(L.poly([(21.6, 16.6), (26.8, 22.0), (16.4, 22.0)]) + L.rect(19.8, 21.8, 23.4, 28.4), 0, 1), '#e8b43a', .7, .4)


def chair(L, x, y, k, flip, col):
    q = lambda pts: [(x + flip * a * k, y + b * k) for a, b in pts]
    for p in ([(-3, -9), (-3, 5)], [(3, 0), (3.6, 5)], [(-1.4, .4), (-1.4, 4.4)], [(1.6, .4), (1.8, 4.4)]):
        L.fill(L.stroke(q(p), 1.9 * k), INK)
    for p in ([(-3, -9), (-3, 5)], [(3, 0), (3.6, 5)]):
        L.fill(L.stroke(q(p), 1.0 * k), col)
    L.part(L.poly(q([(-3.6, -8.8), (-2.0, -8.8), (-1.8, -4.6), (-3.4, -4.6)])), col, .3, .2, .4)
    L.part(L.poly(q([(-3.6, -1), (3.4, -1), (4.0, .7), (-3.6, .7)])), col, .4, .3, .4)


@sleeve('waltz', '#e88a9c')
def _(L, c):
    L.lin(c, hx('#5a4a90'), hx('#ffb07a'), (0, 2), (0, 26))
    L.fill(L.circle(17.9, 25.4, 5.6) * c, hx('#ffe6a0'))
    for x, y in ((6, 14.4), (30, 13.6), (12, 16.6), (26.4, 17.2)):
        L.fill(L.poly(star_pts(x, y, .9, .35, 4)), (255, 250, 230))
    L.word('Walk Me West', 'script', 5.7, 17.9, 7.6, hx('#fff6e4'))
    L.word('FOR PIANO', 'cond', 3.0, 17.9, 12.0, hx('#ffe0c8'), spacing=.5)
    L.fill(L.rect(1, 29.0, 35, 32.4) * c, hx('#3a2a4e'))
    L.fill(L.rect(1, 28.2, 35, 29.4) * c, hx('#6a4a78'))
    chair(L, 11.2, 24.0, .84, 1, hx('#d8503a'))
    chair(L, 24.6, 24.0, .84, -1, hx('#3f8ab0'))
    L.fill(L.rect(1, 32.2, 35, 38) * c, hx('#fffaf0'))
    for i in range(12):
        x = 1.4 + i * 2.75
        L.fill(L.rect(x - .15, 32.2, x + .15, 38) * c, hx('#8a8090'))
        if i % 7 not in (0, 3):
            L.fill(L.rect(x - .8, 32.2, x + .8, 35.4) * c, hx('#1c1626'))
