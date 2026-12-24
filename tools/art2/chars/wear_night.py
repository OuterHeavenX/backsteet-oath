"""The hats of the Night Calls (hats.py makes a picture of each): eight stubborn men wear the first ones, the people who get help the others.

Units as in wear_prizes.py: head radius (14.63 texels), y = 0 the middle of the head where T = on_head(f, 0, 0), otherwise the hat's lower edge.
LOOSE holds pictures that sit on no head (a layer of the burger on the street, a candle's flame), EXTRA what else goes into hats.json.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from draw import GOLD, METAL, Mat, catmull, cloth, ellipse_pts, ribbon
from wear_prizes import arc, on_head, prize, written

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'game', 'assets', 'fonts', 'ofl', 'Barlow-Bold.ttf')
R0 = 14.63                       # texels in a head radius
ROOM = {}                        # kind -> (left and right, up, down): how much of the picture round the head a big one needs, in radii
LOOSE = {}                       # id -> (function(f), width, height) in units of the game
EXTRA = {}

INKY = (52, 36, 52)
WHITE = Mat((248, 247, 243), (192, 200, 220), (255, 255, 255))
PAPER = Mat((236, 230, 214), (186, 180, 180), (252, 249, 240))


def loose(name, w, h):
    def reg(fn):
        LOOSE[name] = (fn, w, h)
        return fn
    return reg


def ell(x, y, rx, ry, ang=0.0, n=28, a0=0.0, a1=2 * math.pi):
    return ellipse_pts(x, y, rx, ry, math.radians(ang), n, a0, a1)


def smooth(pts, closed=True, n=5):
    return catmull(pts, closed, n)


class Pen:
    """One inked group of a hat, in hat units."""
    def __init__(self, f, T, line_tx=1.0, occlude=0.0):
        self.T, self.R, self.g = T, f.R, f.cv.group(line_tx=line_tx, occlude=occlude)

    def m(self, *polys):
        return self.g.mask(polys=[self.T(p) for p in polys])

    def fill(self, what, mat, sh=0.16, hi=0.10, on=None):
        """what: a mask or a list of points; on: only there (a mask), True = only on what this group has already."""
        m = what if isinstance(what, np.ndarray) else self.m(what)
        if on is not None:
            m = m * ((self.g.img_a > 0.5) if on is True else on)
        return self.g.fill(m, cloth(mat) if isinstance(mat, str) else mat, shade=sh * self.R, hi=hi * self.R)

    def flat(self, what, rgb, a=1.0, free=False):
        m = what if isinstance(what, np.ndarray) else self.m(what)
        self.g.paint_flat(m if free else m * (self.g.img_a > 0.5), rgb, a)

    def line(self, pts, w, rgb, a=1.0, free=False, closed=False):
        self.g.line(self.T(pts), w, rgb, a, closed=closed, clip_to_group=not free)

    def done(self):
        self.g.commit()


def lettering(pen, word, x0, y0, x1, y1):
    """The mask of a word that fills this rectangle of the hat."""
    fo = ImageFont.truetype(FONT, 160)
    bx = fo.getbbox(word)
    im = Image.new('L', (bx[2] - bx[0], bx[3] - bx[1]), 0)
    ImageDraw.Draw(im).text((-bx[0], -bx[1]), word, font=fo, fill=255)
    if written(0, 1)(0):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    cv = pen.g.cv
    (ax, ay), (bx_, by), (cx, cy) = [cv.P(p) for p in pen.T([(x0, y0), (x1, y0), (x0, y1)])]
    M = np.array([[(bx_ - ax) / im.width, (cx - ax) / im.height, ax], [(by - ay) / im.width, (cy - ay) / im.height, ay], [0, 0, 1]], float)
    q = np.linalg.inv(M)
    return np.asarray(im.transform((cv.W, cv.H), Image.AFFINE, tuple(q[:2].ravel()), Image.BILINEAR), np.float32) / 255.0


# ------------------------------------------------------------------------------------------------ the burger
BUN, FOAM = Mat((236, 160, 70), (190, 104, 48), (255, 206, 120)), Mat((250, 224, 160), (222, 180, 110), (255, 242, 200))
LEAF, LEAF2 = Mat((112, 196, 70), (54, 140, 62), (184, 232, 110)), Mat((156, 220, 96), (92, 176, 72), (206, 242, 140))
MEAT, CHEESE = Mat((132, 70, 46), (88, 42, 40), (178, 104, 66)), Mat((255, 206, 50), (230, 150, 32), (255, 236, 130))
SMILE = (214, 44, 44)
SAG = 0.42
HOLE, FACE = (0.36, 0.20, 1.16, 1.08), (0.40, 0.22, 0.96, 0.90)


def wall(w, yt, yb, sag=SAG, n=25):
    return arc(-w, yt, w, yt, sag, n) + arc(w, yb, -w, yb, sag, n)


def ruffle(w, y, sag, amp, waves, ph=0.0, n=140):
    out = []
    for i in range(n):
        t = i / (n - 1.0)
        a = math.pi * (1 - t)
        out.append((w * math.cos(a), y + sag * math.sin(a) + amp * math.sin(ph + t * waves * 2 * math.pi) + amp * 0.4 * math.sin(1.0 + t * waves * 3.4 * math.pi)))
    return out


def burger(layers):
    """4 = all of it, 3 = without the top bun, 2 = without the lettuce too, 1 = the lower bun alone."""
    def draw(f, mat):
        T = on_head(f, 0.10, 0.0)
        p = Pen(f, T)
        hole, face = p.m(ell(*HOLE, n=40)), p.m(ell(*FACE, n=40))
        head = p.m(ell(-0.03, 0.05, 1.11, 1.10, n=40), [(-1.14, 0.1), (-1.14, -4), (1.08, -4), (1.08, 0.1)])       # what is behind him, once the lid is off
        cut = (1 - hole) if layers == 4 else (1 - np.maximum(face, head))
        if layers == 4:
            p.fill(hole * (1 - face), Mat((96, 52, 48), (70, 36, 44), (96, 52, 48)), 0.1, 0.0)
            p.done()
        # from below upwards: the lower bun
        p = Pen(f, T)
        bun = wall(2.92, 1.26, 1.62) [:25] + smooth([(2.92, 1.26), (2.90, 1.72), (2.45, 2.12), (1.2, 2.46), (0, 2.56), (-1.2, 2.46), (-2.45, 2.12), (-2.90, 1.72), (-2.92, 1.26)], False, 5)
        if layers == 1:
            p.fill(p.m(ell(0, 1.26, 2.92, SAG, n=60)) * cut, FOAM, 0.0, 0.0)
            p.flat(p.m(ell(0.0, 1.26, 1.50, 0.26)) * cut, FOAM.shadow)
        p.fill(p.m(bun) * cut, BUN, 0.34, 0.12)
        for x in np.linspace(-2.6, 2.6, 17):                                             # the seam
            y = 1.98 + 0.42 * math.sqrt(max(0.0, 1 - (x / 2.95) ** 2)) - 0.10
            p.line([(x - 0.08, y), (x + 0.08, y)], 1.0, BUN.shadow)
        p.done()
        if layers >= 2:
            p = Pen(f, T)
            if layers == 2:
                p.fill(p.m(ell(0, 0.74, 2.90, SAG, n=60)) * cut, CHEESE, 0.0, 0.0)
                p.flat(p.m(ell(0, 0.74, 1.50, 0.27)) * cut, CHEESE.shadow)
            p.fill(p.m(wall(2.90, 0.74, 1.30)) * cut, MEAT, 0.16, 0.10)
            for x, y in ((-2.5, 1.22), (-1.9, 1.40), (-1.1, 1.52), (0.9, 1.56), (1.7, 1.42), (2.4, 1.26)):
                p.flat(ell(x, y, 0.13, 0.07), MEAT.shadow)
            p.done()
            p = Pen(f, T)                                                                 # the cheese lets its corners hang
            ch = arc(-2.98, 0.60, 2.98, 0.60, SAG, 25) + [(2.98, 0.84)] + arc(2.98, 0.84, 1.95, 1.10, 0.0, 3)
            ch += [(1.55, 1.52), (1.0, 1.25), (-0.55, 1.28), (-1.35, 1.72), (-1.95, 1.10), (-2.98, 0.84)]
            p.fill(p.m(ch) * cut, CHEESE, 0.10, 0.06)
            p.done()
        if layers >= 3:
            p = Pen(f, T)
            if layers == 3:
                p.fill(p.m(ruffle(3.1, 0.28, -SAG, 0.07, 9) + ruffle(3.1, 0.28, SAG, 0.0, 9)[::-1]) * cut, LEAF2, 0.0, 0.0)
                for x in (-2.5, -2.0, -1.5, 1.5, 2.0, 2.5):
                    p.line([(x * 0.8, 0.28 + 0.1), (x, 0.28 - 0.12)], 0.9, LEAF.base)
            p.fill(p.m(arc(-3.12, 0.16, 3.12, 0.16, SAG, 25) + ruffle(3.12, 0.62, SAG, 0.10, 9)[::-1]) * cut, LEAF, 0.13, 0.09)
            for x in np.linspace(-2.8, 2.8, 12):
                y = 0.22 + SAG * math.sqrt(max(0.0, 1 - (x / 3.12) ** 2))
                p.line([(x, y), (x + 0.06, y + 0.24)], 0.9, LEAF.light)
            p.done()
        if layers == 4:
            p = Pen(f, T)
            dome = smooth([(-2.94, 0.18), (-3.02, -0.70), (-2.55, -1.75), (-1.45, -2.56), (0, -2.84), (1.45, -2.56), (2.55, -1.75), (3.02, -0.70), (2.94, 0.18)], False, 7)
            dm = p.m(dome + arc(2.94, 0.18, -2.94, 0.18, SAG, 25))
            teeth = ((2.02, -2.42, 0.42), (2.46, -1.92, 0.42), (2.86, -1.46, 0.40), (2.9, -2.4, 0.8))
            bite = p.m(*[ell(x, y, r, r) for x, y, r in teeth])
            rim = p.m(*[ell(x - 0.10, y + 0.10, r + 0.12, r + 0.12) for x, y, r in teeth])
            p.fill(dm * cut * (1 - bite), BUN, 0.42, 0.16)
            p.fill(rim * dm * cut * (1 - bite), FOAM, 0.06, 0.0)
            seam = ell(HOLE[0], HOLE[1], HOLE[2] + 0.17, HOLE[3] + 0.16, n=44)            # stitched round the hole
            for i in range(0, 44, 2):
                if seam[i][1] < 0.45:
                    p.line([seam[i], seam[(i + 1) % 44]], 1.0, BUN.shadow)
            for x, y, a in ((-0.35, -2.50, 10), (0.75, -2.46, -30), (-1.35, -2.16, 40), (-2.02, -1.52, 60), (-1.30, -1.52, 20), (-2.52, -0.86, 75), (-1.95, -0.62, 40), (-2.5, -0.1, 70),
                            (2.55, -0.70, -60), (2.02, -0.22, -30), (2.6, 0.0, -70), (1.95, -1.25, -20)):
                p.line([(x - 0.09 * math.cos(math.radians(a)), y + 0.09 * math.sin(math.radians(a))), (x + 0.09 * math.cos(math.radians(a)), y - 0.09 * math.sin(math.radians(a)))], 2.4,
                       (255, 244, 206))
            for x in (-0.28, 0.92):                                                       # the smile of the house, just above his own face
                p.flat(ell(x, -1.98, 0.13, 0.19), SMILE)
            sm = [(-0.66 + 1.96 * i / 16.0, -1.62 + 0.40 * math.sin(math.pi * i / 16.0)) for i in range(17)]
            p.flat(ribbon(sm, [0.05 + 0.10 * math.sin(math.pi * i / 16.0) for i in range(17)]), SMILE)
            p.done()
    return draw


for n_, name_ in ((4, 'burger'), (3, 'burger_3'), (2, 'burger_2'), (1, 'burger_1')):
    prize(name_, '#eca046')(burger(n_))
    ROOM['p_' + name_] = (3.7, 3.3, 3.1)


@loose('burger_bun', 46, 16)
def burger_bun(f):
    p = Pen(f, on_head(f, 0, 0))
    dome = smooth([(-2.6, 0.62), (-2.96, 0.32), (-2.92, -0.12), (-2.2, -0.70), (0, -0.98), (2.2, -0.70), (2.92, -0.12), (2.96, 0.32), (2.6, 0.62), (1.4, 0.88), (0, 0.96), (-1.4, 0.88)], True, 6)
    dm = p.m(dome)
    teeth = ((1.95, -0.86, 0.30), (2.35, -0.60, 0.30), (2.75, -0.36, 0.28), (2.6, -0.9, 0.5))
    bite = p.m(*[ell(x, y, r, r * 0.8) for x, y, r in teeth])
    rim = p.m(*[ell(x - 0.12, y + 0.10, r + 0.12, r * 0.8 + 0.10) for x, y, r in teeth])
    p.fill(dm * (1 - bite), BUN, 0.22, 0.10)
    p.fill(rim * dm * (1 - bite), FOAM, 0.05, 0.0)
    for x, y in ((-0.5, -0.72), (0.5, -0.76), (-1.4, -0.52), (-2.0, -0.12), (1.3, -0.46), (-2.4, 0.3), (2.3, 0.18), (-1.3, -0.08), (1.75, -0.02)):
        p.line([(x - 0.10, y + 0.02), (x + 0.10, y - 0.02)], 2.0, (255, 244, 206))
    for x in (-0.5, 0.6):
        p.flat(ell(x, -0.10, 0.12, 0.14), SMILE)
    sm = [(-0.85 + 1.8 * i / 16.0, 0.18 + 0.34 * math.sin(math.pi * i / 16.0)) for i in range(17)]
    p.flat(ribbon(sm, [0.05 + 0.08 * math.sin(math.pi * i / 16.0) for i in range(17)]), SMILE)
    p.done()


@loose('burger_lettuce', 46, 16)
def burger_lettuce(f):
    p = Pen(f, on_head(f, 0, 0))
    ring = lambda rx, ry, amp, w, y=0.0: [((rx + amp * math.sin(w * a)) * math.cos(a), y + (ry + 0.6 * amp * math.sin(w * a + 0.8)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 160)]
    p.fill(ring(2.86, 0.70, 0.10, 15, 0.22), LEAF, 0.12, 0.08)
    p.fill(ring(2.80, 0.66, 0.12, 13, -0.14), LEAF, 0.10, 0.10)
    p.fill(ring(2.10, 0.42, 0.12, 11, -0.18), LEAF2, 0.0, 0.0)
    for a in np.linspace(0.2, 2 * math.pi + 0.2, 15)[:-1]:
        p.line([(1.2 * math.cos(a), -0.18 + 0.22 * math.sin(a)), (2.5 * math.cos(a + 0.05), -0.16 + 0.56 * math.sin(a + 0.05))], 1.0, LEAF.light)
    p.line([(-1.9, -0.24), (-0.6, -0.14), (0.8, -0.22), (1.9, -0.12)], 1.6, (222, 246, 170))
    p.done()


@loose('burger_patty', 46, 16)
def burger_patty(f):
    T = on_head(f, 0, 0)
    p = Pen(f, T)
    p.fill(p.m(ell(0, -0.16, 2.90, 0.70, 0, 60), ell(0, 0.26, 2.90, 0.68, 0, 60), [(-2.90, -0.16), (2.90, -0.16), (2.90, 0.26), (-2.90, 0.26)]), MEAT, 0.16, 0.0)
    p.fill(ell(0, -0.16, 2.90, 0.70, 0, 60), Mat((156, 86, 56), MEAT.shadow, (196, 122, 80)), 0.0, 0.08)
    for x, y in ((-2.45, 0.42), (-1.5, 0.70), (0.2, 0.74), (1.2, 0.72), (2.3, 0.46), (-2.4, -0.2), (2.45, -0.16)):
        p.flat(ell(x, y, 0.14, 0.07), MEAT.shadow)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-2.5, 0.05), (-0.45, -0.86), (0.2, -0.86), (2.55, -0.30), (2.62, -0.12), (0.75, 0.56), (0.45, 0.80), (0.15, 0.56), (-2.45, 0.20)], True, 3), CHEESE, 0.10, 0.08)
    for x, y, r in ((-0.9, -0.12, 0.20), (0.5, -0.46, 0.15), (1.2, -0.10, 0.17), (0.1, 0.20, 0.13)):
        p.flat(ell(x, y, r, r * 0.5), CHEESE.shadow)
    p.done()


# ------------------------------------------------------------------------------------------------ the admiral of the Tin Rats
@prize('admiral', '#ece6d6')
def admiral(f, mat):
    """Two points, one bridge: folded from the paper of the day the bridge was in it."""
    T = on_head(f, 0.0, -0.40, 1.0, -5.0)
    p = Pen(f, T)                                                                         # the back leaf
    p.fill(smooth([(-1.92, -0.52), (-1.1, -1.30), (-0.35, -2.02), (0.0, -2.22), (0.40, -2.02), (1.15, -1.30), (1.95, -0.56), (1.0, -0.2), (-1.0, -0.2)], True, 4), PAPER.darker(0.10), 0.2, 0.08)
    for y in (-1.98, -1.84, -1.70, -1.56):
        p.line([(-1.0, y + 0.06), (1.0, y)], 0.7, (150, 146, 152))
    p.done()
    p = Pen(f, T)                                                                         # the turned-up front, longer than the head at both ends
    front = [(-2.02, -0.66), (-1.30, -1.06), (-0.55, -1.44), (0.0, -1.58), (0.55, -1.44), (1.30, -1.06), (2.04, -0.70)] + \
        smooth([(2.04, -0.70), (1.62, -0.16), (0.95, 0.08), (0.0, 0.16), (-0.95, 0.10), (-1.60, -0.12), (-2.02, -0.66)], False, 5)
    p.fill(front, PAPER, 0.16, 0.07)
    p.flat(lettering(p, 'BRIDGE', -1.26, -0.76, 1.26, -0.14), INKY)
    p.line(arc(-1.30, 0.0, 1.3, -0.02, 0.10), 0.8, (140, 136, 146))
    for y, w in ((-0.90, 1.32), (-1.04, 1.06), (-1.18, 0.78)):
        for a, b in ((-w, -0.10), (0.06, w * 0.55)):
            p.line([(a, y), (b, y)], 0.8, (140, 136, 146))
    p.done()
    p = Pen(f, T, 0.9)                                                                    # the cockade: a strip in pleats, coloured with a crayon
    c = (0.98, -1.32)
    rose = [(c[0] + (0.46 if i % 2 else 0.38) * math.cos(i * math.pi / 10), c[1] + (0.46 if i % 2 else 0.38) * math.sin(i * math.pi / 10)) for i in range(20)]
    p.fill([(c[0] - 0.10, c[1] + 0.2), (c[0] - 0.30, c[1] + 0.78), (c[0] - 0.02, c[1] + 0.66), (c[0] + 0.16, c[1] + 0.80), (c[0] + 0.24, c[1] + 0.2)], PAPER, 0.06, 0.0)
    p.fill(rose, PAPER, 0.08, 0.06)
    p.flat(ell(c[0], c[1], 0.30, 0.30), (218, 58, 56))
    p.flat(ell(c[0], c[1], 0.15, 0.15), (58, 98, 170))
    p.done()


# ------------------------------------------------------------------------------------------------ the shift whistle of the Yard
def hardhat(f, T, mat, ridge=True, w=1.0):
    p = Pen(f, T)
    dome = smooth([(-1.12 * w, 0.04), (-1.14 * w, -0.42), (-0.82 * w, -0.98), (0.0, -1.18), (0.84 * w, -0.96), (1.14 * w, -0.40), (1.12 * w, 0.04)], False, 6)
    p.fill(dome + arc(1.12 * w, 0.04, -1.12 * w, 0.04, 0.12), mat, 0.26, 0.12)
    if ridge:
        for x in (-0.62, 0.62):
            p.line(smooth([(x * 0.34, -1.12), (x * 0.86, -0.80), (x, -0.44)], False, 5), 1.2, mat.shadow)
    p.done()
    if ridge:
        p = Pen(f, T)
        p.fill(smooth([(-0.24, 0.10), (-0.22, -1.10), (0.0, -1.27), (0.22, -1.10), (0.24, 0.10)], False, 4), mat, 0.10, 0.09)
        p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.52 * w, -0.06), (-1.0, -0.04), (-0.4, 0.05), (0.4, 0.05), (1.10 * w, -0.06), (1.62 * w, -0.04), (1.70 * w, 0.12), (1.10 * w, 0.20), (0.3, 0.29), (-0.5, 0.29), (-1.1, 0.22), (-1.54 * w, 0.12)], True, 4),
           mat, 0.09, 0.07)
    p.done()


def whistle(on):
    def draw(f, mat):
        T = on_head(f, -0.02, -0.46, 1.0, -4.0)
        brass = Mat((226, 172, 62), (158, 98, 38), (255, 232, 146))
        if on:
            p = Pen(f, T)
            for q in ([(0.30, -1.70), (0.96, -2.20), (1.30, -1.72), (0.30, -1.52)], [(-0.30, -1.70), (-0.96, -2.20), (-1.30, -1.78), (-0.30, -1.52)]):
                p.fill(q, WHITE, 0.0, 0.0)
            puffs = ((-0.55, -2.40, 0.40), (-1.05, -2.62, 0.42), (-1.55, -2.50, 0.30), (0.55, -2.46, 0.42), (1.08, -2.72, 0.50), (1.68, -2.62, 0.36), (0.0, -2.90, 0.42), (-0.55, -2.92, 0.36), (0.55, -3.02, 0.38),
                     (-1.20, -2.10, 0.36), (1.22, -2.12, 0.38), (-1.62, -1.98, 0.22), (1.68, -2.0, 0.24))
            m = p.m(*[ell(x, y, r, r) for x, y, r in puffs])
            p.fill(m, WHITE, 0.18, 0.0)
            for x, y, r in puffs[1:5]:
                p.line(ell(x, y, r * 0.62, r * 0.62, 0, 14, math.pi * 0.9, math.pi * 1.7), 1.0, WHITE.shadow)
            p.done()
        p = Pen(f, T)                                                                      # foot, pipe, bell with its mouth, cap
        p.fill([(-0.13, -1.0), (-0.13, -1.40), (0.13, -1.40), (0.13, -1.0)], brass, 0.08, 0.06)
        p.fill(smooth([(-0.36, -1.02), (-0.34, -1.20), (0.34, -1.20), (0.36, -1.02)], True, 3), brass, 0.08, 0.05)
        p.done()
        p = Pen(f, T)
        body = [(-0.34, -1.36), (-0.34, -2.20)] + ell(0, -2.20, 0.34, 0.26, 0, 14, math.pi, 2 * math.pi) + [(0.34, -2.20), (0.34, -1.36)]
        p.fill(body, brass, 0.18, 0.10)
        p.flat([(-0.34, -1.72), (0.34, -1.72), (0.24, -1.54), (-0.24, -1.54)], INKY)                 # the mouth
        p.line([(-0.34, -2.02), (0.34, -2.02)], 1.0, brass.shadow)
        p.fill(ell(0, -2.50, 0.11, 0.11), brass, 0.05, 0.04)
        p.done()
        p = Pen(f, T, 0.8)                                                                 # the lever, and the chain he pulls
        p.fill([(-0.10, -1.42), (-1.06, -1.64 if not on else -1.40), (-1.08, -1.52 if not on else -1.28), (-0.10, -1.28)], METAL, 0.05, 0.04)
        p.done()
        p = Pen(f, T, 0.7)
        y0 = -1.52 if not on else -1.28
        n = 8
        for i in range(n):
            t = i / (n - 1.0)
            x, y = -1.10 - 0.38 * math.sin(math.pi * 0.55 * t), y0 + (1.96 if not on else 2.1) * t
            p.fill(ell(x, y, 0.07 if i % 2 else 0.11, 0.15), METAL if i % 2 else METAL.darker(0.25), 0.05, 0.03)
        p.fill(p.m(ell(x, y + 0.34, 0.24, 0.24)) * (1 - p.m(ell(x, y + 0.34, 0.11, 0.11))), '#d8323c', 0.06, 0.05)
        p.done()
        hardhat(f, T, mat)
    return draw


prize('whistle', '#f8c828')(whistle(False))
prize('whistle_on', '#f8c828')(whistle(True))
ROOM['p_whistle_on'] = (2.5, 4.4, 2.0)


# ------------------------------------------------------------------------------------------------ the mirror ball of the Chrome Saints
def mirror(shut):
    def draw(f, mat):
        T = on_head(f, 0.06, -0.14, 1.0, 0.0)
        r = 1.50
        win = [(0.02, -0.22), (1.18, -0.26), (1.20, 0.66), (0.04, 0.72)]
        grow = lambda q, d: [(x + (d if x > 0.6 else -d), y + (d if y > 0.2 else -d)) for x, y in q]
        p = Pen(f, T)                                                                      # the hook it hung from
        p.fill([(-0.22, -1.42), (-0.16, -1.66), (0.16, -1.66), (0.22, -1.42)], METAL, 0.08, 0.05)
        p.fill(p.m(ell(0, -1.80, 0.19, 0.19)) * (1 - p.m(ell(0, -1.80, 0.08, 0.08))), METAL, 0.05, 0.04)
        p.done()
        p = Pen(f, T)
        open_ = 1.0 if shut else 1 - p.m(win)
        ball = p.m(ell(0, 0, r, r, 0, 60)) * open_
        p.fill(ball, Mat((74, 84, 130), (52, 54, 96), (120, 130, 176)), 0.0, 0.0)
        tones = {'silver': (222, 230, 244), 'white': (255, 255, 255), 'blue': (104, 172, 238), 'deep': (72, 104, 190), 'pink': (246, 148, 200), 'rose': (196, 92, 164), 'dim': (142, 152, 190)}
        rnd = np.random.RandomState(8)
        quads = {k: [] for k in tones}
        rows = 10
        tilt = math.radians(14)
        def at(la, lo):
            x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
            return (r * x, r * (y * math.cos(tilt) - z * math.sin(tilt) * -1 * 0.6) * 1.0, z)
        for i in range(-1, rows + 3):
            la0, la1 = -math.pi / 2 + math.pi * i / rows, -math.pi / 2 + math.pi * (i + 1) / rows
            mid = (la0 + la1) / 2
            n = max(4, int(round(2 * rows * math.cos(mid)))) if abs(mid) < math.pi / 2 else 0
            for j in range(n):
                g0, g1 = 2 * math.pi * (j + 0.09) / n, 2 * math.pi * (j + 0.91) / n
                d = (la1 - la0) * 0.09
                q = [at(la0 + d, g0), at(la0 + d, g1), at(la1 - d, g1), at(la1 - d, g0)]
                if min(v[2] for v in q) < -0.05:
                    continue
                cx, cy = sum(v[0] for v in q) / 4 / r, sum(v[1] for v in q) / 4 / r
                li = -0.62 * cx - 0.72 * cy + rnd.uniform(-0.42, 0.42)
                hue = rnd.rand()
                if li > 0.55:
                    k = 'white' if hue < 0.4 else 'silver'
                elif li > -0.1:
                    k = 'silver' if hue < 0.40 else 'blue' if hue < 0.72 else 'pink'
                else:
                    k = 'deep' if hue < 0.42 else 'rose' if hue < 0.66 else 'dim' if hue < 0.86 else 'blue'
                quads[k].append([v[:2] for v in q])
        for k, qs in quads.items():
            if qs:
                p.flat(p.m(*qs) * ball, tones[k])
        p.done()
        steel = Mat((206, 212, 228), (120, 126, 160), (255, 255, 255))
        p = Pen(f, T, 0.9)
        if shut:
            p.fill(grow(win, 0.10), steel, 0.08, 0.06)
            p.flat(grow(win, -0.02), (74, 84, 130))
            for i in range(4):
                for j in range(3):
                    x, y = 0.05 + i * 0.285, -0.20 + j * 0.295
                    p.flat([(x + 0.02, y + 0.02), (x + 0.265, y + 0.02), (x + 0.265, y + 0.275), (x + 0.02, y + 0.275)], tones[('blue', 'pink', 'silver', 'deep', 'silver', 'blue', 'white', 'rose', 'dim', 'silver', 'deep', 'pink')[(i * 5 + j * 3) % 12]])
            p.fill(ell(1.02, 0.24, 0.10, 0.10), GOLD, 0.04, 0.03)
        else:
            p.fill(p.m(grow(win, 0.11)) * (1 - p.m(win)), steel, 0.05, 0.05)
        p.done()
        if not shut:                                                                       # the lid stands open over his brow
            p = Pen(f, T, 0.9)
            lid = [(-0.02, -0.34), (1.24, -0.38), (1.52, -0.86), (0.18, -0.84)]
            p.fill(lid, steel, 0.07, 0.05)
            for i in range(4):
                a, b = 0.10 + i * 0.21, 0.10 + (i + 0.8) * 0.21
                u = lambda s, t: (lid[0][0] + (lid[1][0] - lid[0][0]) * s + (lid[3][0] - lid[0][0]) * t, lid[0][1] + (lid[3][1] - lid[0][1]) * t - 0.04 * s)
                for j in range(2):
                    p.flat([u(a, 0.14 + j * 0.40), u(b, 0.14 + j * 0.40), u(b, 0.46 + j * 0.40), u(a, 0.46 + j * 0.40)], tones[('pink', 'silver', 'blue', 'white', 'blue', 'rose', 'silver', 'deep')[i * 2 + j]])
            p.done()
        p = Pen(f, T, 0.0)
        for x, y, s in ((-0.80, -0.78, 0.42), (0.52, -1.18, 0.26), (-1.05, 0.42, 0.24)):
            p.flat([(x, y - s), (x + s * 0.17, y - s * 0.17), (x + s, y), (x + s * 0.17, y + s * 0.17), (x, y + s), (x - s * 0.17, y + s * 0.17), (x - s, y), (x - s * 0.17, y - s * 0.17)], (255, 255, 255), free=True)
        p.done()
    return draw


prize('mirror', '#c8d4ec')(mirror(False))
prize('mirror_shut', '#c8d4ec')(mirror(True))


# ------------------------------------------------------------------------------------------------ nine candles on the Moles' helmet
CANDLES = ((-1.62, 0.00, 0.62), (-1.26, 0.06, 0.42), (-0.80, -1.16, 0.66), (-0.40, -1.10, 0.84), (0.00, -1.18, 0.60), (0.42, -1.10, 0.92), (0.82, -1.16, 0.70), (1.28, 0.06, 0.52), (1.64, 0.00, 0.72))
CT = (0.0, -0.46, 1.0, -3.0)
WAX = Mat((250, 244, 226), (212, 196, 184), (255, 255, 252))


@prize('candles', '#3f7288')
def candles(f, mat):
    """Nine candles, one for every year he sat down there. The helmet is somewhere underneath."""
    T = on_head(f, *CT)
    hardhat(f, T, mat, False, 1.12)
    p = Pen(f, T)                                                                           # so much wax: a cake, flat on top, running down in tongues
    icing = smooth([(-1.20, -1.06), (-0.7, -1.24), (0.0, -1.29), (0.7, -1.24), (1.20, -1.06), (1.27, -0.60)], False, 5) + \
        smooth([(1.27, -0.60), (1.24, -0.12), (1.08, -0.08), (0.98, -0.40), (0.80, -0.38), (0.72, -0.02), (0.54, 0.0), (0.46, -0.34), (0.26, -0.32), (0.18, -0.16), (0.02, -0.16), (-0.06, -0.36),
                (-0.24, -0.34), (-0.34, 0.04), (-0.52, 0.04), (-0.60, -0.36), (-0.80, -0.38), (-0.90, -0.14), (-1.06, -0.14), (-1.14, -0.36), (-1.26, -0.40), (-1.27, -0.70)], False, 5)
    p.fill(icing, WAX, 0.13, 0.06)
    p.fill(ell(0.0, -1.09, 1.12, 0.17), Mat((255, 253, 244), (226, 212, 200), (255, 255, 255)), 0.0, 0.0)
    p.line(ell(0.0, -1.09, 1.12, 0.17, 0, 20, 0.1, math.pi - 0.1), 1.0, WAX.shadow)
    p.done()
    p = Pen(f, T, 0.9)                                                                      # the clip of the lamp he no longer needs
    p.fill([(0.66, 0.02), (1.02, -0.02), (1.02, -0.30), (0.66, -0.26)], GOLD, 0.06, 0.05)
    p.done()
    for x, y, h in CANDLES:
        p = Pen(f, T, 0.9)
        p.line([(x, y - h), (x + 0.02, y - h - 0.15)], 1.2, INKY, free=True)
        q = 0.135
        p.fill([(x - q, y + 0.03), (x - q, y - h + 0.05), (x - q * 0.5, y - h), (x + q * 0.4, y - h - 0.02), (x + q, y - h + 0.06), (x + q, y + 0.03)], WAX, 0.08, 0.05)
        p.fill(smooth([(x - q - 0.05, y + 0.06), (x - q, y - 0.06), (x + q, y - 0.06), (x + q + 0.06, y + 0.06)], True, 3), WAX, 0.0, 0.0)
        p.done()


def _wicks():
    a = math.radians(CT[3])
    out = []
    for x, y, h in CANDLES:
        y = y - h - 0.15
        out.append([round((CT[0] + x * math.cos(a) - y * math.sin(a)) * R0, 1), round((CT[1] + x * math.sin(a) + y * math.cos(a)) * R0, 1)])
    return out


EXTRA['wicks'] = _wicks()                    # texels of the picture, seen from the middle of the head, like the picture's own corner


def flame(tip, w, h):
    def draw(f):
        p = Pen(f, on_head(f, 0, 0), 0.0)
        p.fill(smooth([(0, 0.42), (-w, 0.18), (-w * 0.72, -0.12), (tip * 0.4 - 0.05, -h * 0.6), (tip, -h), (tip * 0.5 + w * 0.55, -h * 0.35), (w, 0.16)], True, 5), Mat((255, 150, 40), (240, 104, 40), (255, 190, 70)), 0.05, 0.0)
        p.flat(smooth([(0, 0.36), (-w * 0.55, 0.18), (tip * 0.3, -h * 0.38), (w * 0.55, 0.16)], True, 5), (255, 232, 120))
        p.flat(ell(0, 0.22, w * 0.26, 0.10), (255, 255, 240))
        p.done()
    return draw


for i_, (t_, w_, h_) in enumerate(((0.02, 0.23, 0.52), (0.16, 0.22, 0.44), (-0.12, 0.25, 0.60))):
    loose('candle_flame_%d' % i_, 6, 9)(flame(t_, w_, h_))


# ------------------------------------------------------------------------------------------------ the corporal of the Grays
@prize('corporal', '#75804c')
def corporal(f, mat):
    """A traffic cone that has joined up: army green over the orange, two stripes, a chin strap."""
    T = on_head(f, 0.0, -0.36, 1.0, 1.0)
    orange = cloth('#f2672a')
    p = Pen(f, T, 0.8)                                                                      # the strap, from ear to chin
    strap = smooth([(-0.50, -0.06), (-0.34, 0.62), (0.02, 1.00), (0.40, 1.20), (0.80, 1.14)], False, 6)
    p.fill(ribbon(strap, [0.12] * len(strap)), Mat((96, 66, 48), (60, 42, 44), (142, 104, 72)), 0.05, 0.05)
    p.fill([(-0.24, 0.66), (0.04, 0.54), (0.16, 0.82), (-0.10, 0.94)], GOLD, 0.05, 0.05)
    p.done()
    p = Pen(f, T)
    body = [(-1.10, -0.02), (-0.36, -2.36)] + arc(-0.36, -2.36, 0.34, -2.40, -0.10, 5) + [(1.10, -0.02)]
    m = p.fill(body + arc(1.10, -0.02, -1.10, -0.02, 0.16), mat, 0.32, 0.12)
    p.fill([(-0.6, -2.70), (0.6, -2.70), (0.6, -2.12), (0.36, -2.00), (0.22, -2.08), (0.04, -1.94), (-0.12, -2.06), (-0.3, -1.98), (-0.6, -2.08)], orange, 0.0, 0.08, on=m > 0.5)       # the paint did not reach
    for q in ([(-0.98, -0.42), (-0.74, -0.52), (-0.66, -0.34), (-0.92, -0.22)], [(0.56, -1.62), (0.80, -1.50), (0.72, -1.36), (0.58, -1.44)]):
        p.fill(q, orange, 0.0, 0.0, on=m > 0.5)
    chalk = (255, 222, 96)
    for y, d in ((-1.06, 0.0), (-0.56, 0.05)):                                               # by hand, and not on the same day
        w = 0.54 + (y + 1.06) * 0.34
        p.line([(-w + 0.04, y + 0.06 + d), (0.05, y - 0.34), (w + 0.08, y + 0.14 - d)], 4.4, chalk)
    p.line([(0.42, -0.60), (0.43, -0.26)], 1.6, chalk)                                       # a drip
    p.done()
    p = Pen(f, T)
    foot = smooth([(-1.62, -0.16), (-1.54, -0.26), (-0.9, -0.20), (0.9, -0.20), (1.56, -0.26), (1.66, -0.14), (1.66, 0.06), (1.54, 0.16), (0.6, 0.30), (-0.6, 0.30), (-1.52, 0.16), (-1.62, 0.06)], True, 3)
    p.fill(p.m(foot) * (1 - p.m(ell(0, -0.20, 1.08, 0.13))), orange, 0.10, 0.07)
    p.done()


# ------------------------------------------------------------------------------------------------ a lobster at home
@prize('lobster', '#34405e')
def lobster(f, mat):
    """The hat came out of the harbor, and so did its tenant."""
    T = on_head(f, 0.0, -0.44, 1.0, -4.0)
    wet = (150, 186, 214)
    red = Mat((232, 62, 44), (166, 30, 46), (255, 132, 96))
    p = Pen(f, T)
    body = [(-0.96, 0.0), (-0.92, -0.8), (-1.02, -1.62)] + arc(-1.02, -1.62, 1.04, -1.70, -0.12) + [(0.94, -0.8), (0.98, 0.0)]
    p.fill(body + arc(0.98, 0.0, -0.96, 0.0, 0.14), mat, 0.26, 0.10)
    p.line([(-0.74, -1.40), (-0.70, -0.62)], 1.8, wet, 0.9)
    p.fill(arc(-1.0, -0.06, 1.0, -0.10, 0.14) + arc(1.0, -0.34, -1.0, -0.30, 0.14), '#4c9a68', 0.08, 0.05, on=True)                        # seaweed for a ribbon
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.58, -0.30), (-1.22, -0.06), (-0.4, 0.06), (0.5, 0.04), (1.24, -0.10), (1.62, -0.34), (1.66, -0.12), (1.28, 0.14), (0.5, 0.28), (-0.4, 0.28), (-1.28, 0.18), (-1.62, -0.06)], True, 4), mat, 0.08, 0.07)
    p.done()
    p = Pen(f, T, 0.8)                                                                       # drops at the brim
    for x, y in ((-1.36, 0.36), (1.42, 0.34)):
        p.fill(smooth([(x, y - 0.22), (x + 0.11, y + 0.02), (x, y + 0.14), (x - 0.11, y + 0.02)], True, 4), Mat((168, 214, 240), (110, 160, 206), (240, 250, 255)), 0.05, 0.0)
    p.done()
    p = Pen(f, T, 0.0)                                                                       # feelers
    for sg in (-1, 1):
        p.line(smooth([(sg * 0.12, -1.72), (sg * 0.30, -2.34), (sg * 0.22, -2.90)], False, 6), 1.5, red.shadow, free=True)
    p.done()
    p = Pen(f, T, 0.9)                                                                       # legs round the crown
    for sg in (-1, 1):
        for y in (-1.22, -1.02, -0.82):
            p.line([(sg * 0.2, y), (sg * 0.58, y - 0.06), (sg * 0.74, y + 0.16)], 1.9, red.base, free=True)
    p.done()
    for sg in (-1, 1):                                                                       # arms, and the claws over the edge of the hat
        p = Pen(f, T)
        arm = smooth([(sg * 0.22, -1.42), (sg * 0.66, -1.58), (sg * 0.98, -1.86)], False, 5)
        p.fill(ribbon(arm, [0.24] * len(arm)), red, 0.08, 0.06)
        p.done()
        p = Pen(f, T)
        c = [(0.80, -1.72), (0.70, -2.12), (0.82, -2.62), (1.10, -2.80), (1.20, -2.42), (1.30, -2.34), (1.46, -2.70), (1.66, -2.34), (1.52, -1.90), (1.16, -1.62)]
        p.fill(smooth([(sg * x, y + (0.0 if sg > 0 else 0.10)) for x, y in c], True, 4), red, 0.16, 0.11)
        p.done()
    p = Pen(f, T)                                                                            # tail, fan on the brim
    for x, a in ((-0.30, 24), (0.30, -24), (0.0, 0)):
        p.fill(ell(x, -0.12, 0.17, 0.27, a), red, 0.07, 0.06)
    p.fill(smooth([(-0.30, -0.96), (0.30, -0.96), (0.27, -0.56), (0.16, -0.26), (-0.16, -0.26), (-0.27, -0.56)], True, 3), red, 0.10, 0.07)
    for y in (-0.78, -0.58, -0.40):
        p.line(arc(-0.30, y - 0.04, 0.30, y - 0.04, 0.08), 1.1, red.shadow)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-0.34, -0.94), (-0.40, -1.34), (-0.24, -1.72), (0.0, -1.86), (0.24, -1.72), (0.40, -1.34), (0.34, -0.94), (0.0, -0.86)], True, 5), red, 0.14, 0.10)
    p.line([(0, -1.34), (0, -0.92)], 1.0, red.shadow)
    p.done()
    p = Pen(f, T, 0.8)                                                                       # eyes: it is quite content
    for sg in (-1, 1):
        p.fill(ell(sg * 0.21, -1.78, 0.16, 0.17), WHITE, 0.0, 0.0)
        p.flat([(sg * 0.21 - 0.2, -2.0), (sg * 0.21 + 0.2, -2.0), (sg * 0.21 + 0.2, -1.80), (sg * 0.21 - 0.2, -1.80)], red.base)
        p.flat(ell(sg * 0.21 + 0.03, -1.74, 0.07, 0.07), INKY)
    p.done()


# ------------------------------------------------------------------------------------------------ the swan of the Desk
@prize('swan', '#f6f6f4')
def swan(f, mat):
    """Table twelve's napkin, starched, folded and not amused."""
    T = on_head(f, 0.0, -0.40, 1.0, -2.0)
    linen = Mat((247, 248, 250), (184, 198, 222), (255, 255, 255))
    back = Mat((222, 230, 242), (166, 182, 212), (247, 249, 252))
    fold = (140, 158, 194)
    for q in ([(-0.35, -0.7), (-0.52, -2.44), (0.34, -0.7)], [(-0.5, -0.6), (-1.14, -2.18), (0.05, -0.7)], [(-0.7, -0.4), (-1.66, -1.76), (-0.2, -0.6)]):           # the tail, three pleats
        p = Pen(f, T)
        p.fill(q, back, 0.12, 0.07)
        p.line([q[1], ((q[0][0] + q[2][0]) / 2, -0.6)], 1.0, fold)
        p.done()
    p = Pen(f, T)                                                                             # the neck: one long fold with a beak
    neck = smooth([(0.66, -0.30), (1.16, -0.92), (1.10, -1.52), (0.72, -1.96), (0.74, -2.44), (1.10, -2.66), (1.34, -2.56)], False, 6)
    n = len(neck)
    p.fill(ribbon(neck, [0.66 - 0.36 * i / (n - 1.0) for i in range(n)]), linen, 0.13, 0.06)
    p.fill([(0.90, -2.86), (1.34, -2.90), (1.98, -2.34), (1.30, -2.38), (1.04, -2.36), (0.80, -2.60)], linen, 0.09, 0.05)
    p.line([(0.92, -2.80), (1.02, -2.40)], 1.0, fold)
    p.fill([(1.50, -2.80), (2.04, -2.32), (1.46, -2.36)], Mat((244, 168, 60), (204, 112, 44), (255, 206, 110)), 0.05, 0.0)
    p.flat(ell(1.28, -2.64, 0.07, 0.08), INKY)
    p.done()
    p = Pen(f, T)                                                                             # the body: two wings folded over each other
    p.fill([(-1.86, -0.92), (-1.0, -1.28), (0.1, -1.20), (1.30, -1.26), (1.66, -0.62), (1.62, 0.02)] + arc(1.62, 0.02, -1.36, 0.08, 0.20) + [(-1.72, -0.40)], linen, 0.20, 0.08)
    p.fill([(-1.86, -0.92), (-1.0, -1.28), (0.1, -1.20), (0.92, 0.16), (-0.2, 0.22), (-1.36, 0.10), (-1.72, -0.40)], linen, 0.20, 0.08)
    for a, b in (((-1.40, -0.92), (0.36, 0.02)), ((-1.62, -0.62), (-0.30, 0.10))):
        p.line([a, b], 1.1, fold)
    p.line(arc(1.62, -0.10, -1.42, -0.04, 0.20), 1.2, (214, 74, 74))                          # the restaurant's red thread
    p.done()


# ------------------------------------------------------------------------------------------------ the people who get help
@prize('flowers', '#ffffff')
def flowers(f, mat):
    T = on_head(f, 0.0, -0.42, 1.0, -5.0)
    p = Pen(f, T)
    p.fill(arc(-1.12, -0.22, 1.12, -0.26, 0.16) + arc(1.12, 0.0, -1.12, 0.06, 0.16), Mat((88, 156, 78), (48, 104, 70), (146, 202, 104)), 0.07, 0.05)
    for x, a in ((-0.95, 40), (-0.45, -30), (0.05, 40), (0.55, -30), (1.0, 40)):
        p.fill(ell(x, -0.28 if a > 0 else 0.20, 0.24, 0.11, a), Mat((112, 180, 88), (60, 122, 76), (160, 214, 116)), 0.04, 0.0)
    p.done()
    for x, y, r, t in ((-1.04, -0.10, 0.31, 0), (1.06, -0.14, 0.31, 20), (-0.54, 0.02, 0.36, 14), (0.56, 0.0, 0.36, 30), (0.01, 0.06, 0.40, 0)):
        p = Pen(f, T, 0.9)
        petal = [ell(x + r * 0.62 * math.cos(math.radians(t + k * 72)), y + r * 0.62 * math.sin(math.radians(t + k * 72)), r * 0.52, r * 0.52, 0, 12) for k in range(5)] + [ell(x, y, r * 0.5, r * 0.5, 0, 12)]
        p.fill(p.m(*petal), WHITE, 0.07, 0.0)
        p.flat(ell(x, y, r * 0.36, r * 0.36), (250, 196, 60))
        p.done()


@prize('dagger', '#2c2a38')
def dagger(f, mat):
    """In at one ear, out at the other: from the second act."""
    T = on_head(f, 0.0, -0.46, 1.0, -6.0)
    red = (206, 32, 44)
    p = Pen(f, T)                                                                             # the point
    p.fill([(0.94, -0.30), (1.62, -0.28), (2.06, -0.08), (1.62, 0.10), (0.94, 0.10)], METAL, 0.08, 0.07)
    p.line([(0.94, -0.10), (1.84, -0.09)], 1.0, METAL.shadow)
    p.flat([(1.84, -0.40), (2.2, -0.40), (2.2, 0.2), (1.70, 0.2), (1.76, -0.02)], red)
    p.done()
    p = Pen(f, T, 0.8)
    p.fill(smooth([(1.84, 0.10), (2.02, 0.48), (1.84, 0.66), (1.66, 0.48)], True, 4), Mat(red, (150, 20, 44), (255, 120, 110)), 0.05, 0.05)
    p.done()
    p = Pen(f, T)                                                                             # hilt and guard
    p.fill([(-1.02, -0.30), (-1.30, -0.28), (-1.30, 0.12), (-1.02, 0.14)], METAL, 0.06, 0.05)
    p.fill([(-1.36, -0.24), (-1.84, -0.22), (-1.84, 0.10), (-1.36, 0.10)], Mat((130, 62, 48), (86, 38, 44), (184, 102, 66)), 0.07, 0.05)
    p.fill(ell(-1.92, -0.06, 0.17, 0.20), GOLD, 0.06, 0.05)
    p.fill([(-1.26, -0.62), (-1.42, -0.62), (-1.44, 0.46), (-1.28, 0.46)], GOLD, 0.05, 0.05)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.10, -0.24, 1.08, -0.28, 0.14) + arc(1.10, 0.02, -1.10, 0.06, 0.14), mat, 0.07, 0.06)
    p.done()


@prize('headscarf', '#d8485a')
def headscarf(f, mat):
    T = on_head(f, 0.0, 0.0, 1.0, 0.0)
    p = Pen(f, T)
    outer = smooth([(0.72, -0.98), (0.0, -1.32), (-0.80, -1.12), (-1.22, -0.40), (-1.24, 0.40), (-0.86, 1.02), (-0.10, 1.30), (0.50, 1.34), (0.62, 1.12), (0.10, 0.92), (-0.20, 0.42), (-0.16, -0.16), (0.14, -0.46),
                    (0.66, -0.52), (1.02, -0.50), (1.02, -0.72)], True, 5)
    p.fill(outer, mat, 0.24, 0.12)
    for x, y in ((-0.02, -0.98), (0.52, -0.78), (-0.52, -0.72), (-0.92, -0.32), (-0.42, -0.22), (-0.74, 0.18), (-1.06, 0.18), (-0.46, 0.56), (-0.84, 0.66), (-0.30, 0.98), (0.10, 1.12)):
        p.flat(ell(x, y, 0.10, 0.10, 0, 12), (255, 246, 232))
    p.line(smooth([(0.72, 1.02), (0.22, 0.86), (-0.10, 0.40), (-0.06, -0.12), (0.20, -0.38), (0.66, -0.44), (1.0, -0.44)], False, 5), 1.2, mat.light)
    p.done()
    p = Pen(f, T)                                                                             # the knot and its two ends
    p.fill(smooth([(0.52, 1.22), (0.18, 1.52), (0.12, 1.86), (0.42, 1.74), (0.62, 1.38)], True, 4), mat, 0.08, 0.06)
    p.fill(smooth([(0.62, 1.24), (0.94, 1.44), (1.10, 1.80), (0.76, 1.78), (0.56, 1.42)], True, 4), mat, 0.08, 0.06)
    p.fill(ell(0.58, 1.28, 0.17, 0.15), mat, 0.06, 0.06)
    p.done()


@prize('goodhat', '#6c3f86')
def goodhat(f, mat):
    """For weddings, funerals and the bank."""
    T = on_head(f, 0.0, -0.46, 1.0, -9.0)
    p = Pen(f, T)                                                                              # feather
    q = smooth([(-0.50, -0.50), (-0.96, -0.96), (-1.52, -1.24), (-1.96, -1.14), (-2.10, -0.94), (-1.80, -1.52), (-1.22, -1.62), (-0.66, -1.24), (-0.30, -0.66)], True, 5)
    p.fill(q, Mat((242, 196, 92), (200, 138, 62), (255, 230, 158)), 0.09, 0.06)
    p.line(smooth([(-0.42, -0.62), (-0.92, -1.22), (-1.50, -1.40), (-2.0, -1.10)], False, 5), 1.0, (180, 118, 60))
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-0.98, 0.0), (-0.96, -0.52), (-0.66, -0.92), (0.0, -0.94), (0.66, -0.98), (0.96, -0.56), (0.98, 0.0)], False, 6) + arc(0.98, 0.0, -0.98, 0.0, 0.12), mat, 0.20, 0.10)
    p.fill(arc(-1.0, -0.06, 1.0, -0.10, 0.14) + arc(1.0, -0.36, -1.0, -0.32, 0.14), '#f0a0b8', 0.06, 0.05, on=True)
    p.done()
    p = Pen(f, T, 0.0)                                                                         # the veil: a net over the eyes, no more
    net = p.m(smooth([(0.04, 0.10), (1.16, 0.0), (1.12, 0.52), (0.84, 0.80), (0.36, 0.80), (0.04, 0.54)], True, 4))
    p.g.paint_flat(net, (70, 46, 92), 0.24)
    for k in range(-5, 9):
        for sg in (-1, 1):
            a = k * 0.31
            ln = p.g.mask(lines=[(T([(a if sg > 0 else a + 1.0, 0.0), (a + 1.0 if sg > 0 else a, 1.0)]), 0.075 * p.R)])
            p.g.paint_flat(ln * net, (62, 38, 84), 0.9)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.62, 0.12), (-1.10, -0.06), (-0.4, 0.02), (0.5, 0.0), (1.20, -0.16), (1.72, -0.20), (1.76, -0.04), (1.20, 0.12), (0.5, 0.24), (-0.4, 0.26), (-1.12, 0.26), (-1.64, 0.28)], True, 4), mat, 0.08, 0.07)
    p.done()
    p = Pen(f, T, 0.9)
    for k in range(6):
        p.fill(ell(-0.44 + 0.21 * math.cos(k * math.pi / 3), -0.22 + 0.21 * math.sin(k * math.pi / 3), 0.17, 0.17, 0, 12), '#f7c8d4', 0.05, 0.0)
    p.fill(ell(-0.44, -0.22, 0.12, 0.12), '#d8485a', 0.03, 0.03)
    p.done()


@prize('woolcap', '#3c78c0')
def woolcap(f, mat):
    T = on_head(f, -0.04, -0.42, 1.0, -7.0)
    cream = Mat((250, 238, 208), (206, 180, 160), (255, 252, 236))
    p = Pen(f, T)
    pom = [(-0.10 + (0.46 if i % 2 else 0.36) * math.cos(i * math.pi / 11), -1.46 + (0.46 if i % 2 else 0.36) * math.sin(i * math.pi / 11)) for i in range(22)]
    p.fill(smooth(pom, True, 2), '#e2453a', 0.14, 0.09)
    p.done()
    p = Pen(f, T)
    m = p.fill(smooth([(-1.12, 0.02), (-1.14, -0.44), (-0.82, -0.98), (0.0, -1.22), (0.80, -0.98), (1.12, -0.46), (1.10, 0.0)], False, 6) + arc(1.10, 0, -1.12, 0.02, 0.12), mat, 0.24, 0.10)
    for a, b in ((-1.32, -0.96), (-0.72, -0.46)):
        p.fill(arc(-1.3, b, 1.3, b, 0.14) + arc(1.3, a, -1.3, a, 0.14), cream, 0.20, 0.0, on=m > 0.5)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.20, -0.24, 1.18, -0.28, 0.14) + arc(1.20, 0.10, -1.20, 0.14, 0.14), '#e2453a', 0.09, 0.07)
    for i in range(12):
        x = -1.02 + i * 0.186
        y = -0.18 + 0.14 * math.sin(math.pi * (x + 1.2) / 2.4)
        p.line([(x, y), (x + 0.01, y + 0.24)], 1.0, (166, 38, 52))
    p.done()
    p = Pen(f, T, 0.0)                                                                          # an end of wool his aunt forgot
    p.line(smooth([(-1.10, 0.10), (-1.26, 0.40), (-1.12, 0.62), (-1.24, 0.80)], False, 5), 1.8, (226, 69, 58), free=True)
    p.done()


@prize('flatcap', '#8f8468')
def flatcap(f, mat):
    T = on_head(f, 0.0, -0.42, 1.0, -4.0)
    p = Pen(f, T)
    m = p.fill(smooth([(-1.12, 0.04), (-1.28, -0.34), (-1.02, -0.74), (-0.30, -0.98), (0.56, -0.94), (1.22, -0.56), (1.42, -0.22), (1.10, 0.0), (0.0, 0.12)], True, 5), mat, 0.20, 0.10)
    for k in range(-8, 9):                                                                       # a check, thick as porridge
        p.line([(k * 0.36 - 0.5, -1.2), (k * 0.36 + 0.3, 0.3)], 0.9, mat.shadow, 0.75)
        p.line([(k * 0.36 + 0.5, -1.2), (k * 0.36 - 0.3, 0.3)], 0.9, (196, 178, 132), 0.8)
    p.line([(-1.16, -0.40), (-0.30, -0.66), (0.5, -0.62), (1.20, -0.30)], 1.0, mat.shadow, 0.9)
    p.fill(ell(-0.18, -0.96, 0.13, 0.08), mat.darker(0.2), 0.03, 0.0)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(0.10, 0.06), (0.70, -0.06), (1.20, -0.20), (1.66, 0.04), (1.74, 0.20), (1.40, 0.20), (0.80, 0.18), (0.30, 0.22)], True, 4), mat.darker(0.18), 0.08, 0.06)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.12, -0.10, 0.30, 0.04, 0.05) + arc(0.30, 0.22, -1.10, 0.10, 0.05), mat.darker(0.12), 0.05, 0.04)
    p.done()


@prize('minercap', '#6e4a34')
def minercap(f, mat):
    """Leather, older than the pit. The lamp eats carbide and still smells of it."""
    T = on_head(f, 0.0, -0.44, 1.0, -4.0)
    p = Pen(f, T)
    p.fill(smooth([(-1.12, 0.04), (-1.14, -0.40), (-0.86, -0.84), (0.0, -1.0), (0.84, -0.84), (1.12, -0.42), (1.10, 0.02)], False, 6) + arc(1.10, 0.02, -1.12, 0.04, 0.12), mat, 0.24, 0.12)
    for x in (-0.55, 0.10):
        p.line(smooth([(x * 0.3, -1.0), (x, -0.5), (x * 1.1, 0.1)], False, 5), 1.1, mat.shadow)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(0.20, 0.12), (0.80, 0.0), (1.12, -0.10), (1.66, 0.10), (1.72, 0.34), (1.24, 0.34), (0.7, 0.30), (0.30, 0.30)], True, 4), mat.darker(0.25), 0.07, 0.06)
    p.fill(arc(-1.16, -0.16, 1.14, -0.20, 0.14) + arc(1.14, 0.02, -1.16, 0.08, 0.14), mat.darker(0.15), 0.05, 0.04)
    p.done()
    p = Pen(f, T)                                                                                # water tank, carbide box, reflector
    p.fill([(0.56, -0.86), (0.96, -0.86), (1.0, -0.12), (0.52, -0.12)], GOLD, 0.12, 0.07)
    p.line([(0.52, -0.46), (1.0, -0.46)], 1.2, GOLD.shadow)
    p.fill([(0.66, -1.04), (0.86, -1.04), (0.86, -0.86), (0.66, -0.86)], GOLD, 0.05, 0.03)
    p.done()
    p = Pen(f, T)
    p.fill(ell(1.18, -0.56, 0.40, 0.50, 0, 24), Mat((222, 160, 60), (156, 98, 42), (255, 226, 140)), 0.10, 0.08)
    p.flat(ell(1.21, -0.56, 0.27, 0.35, 0, 20), (222, 230, 240))
    p.flat(ell(1.16, -0.68, 0.13, 0.15, 0, 20), (255, 255, 255))
    p.fill(ell(1.24, -0.56, 0.09, 0.10, 0, 12), GOLD, 0.03, 0.02)
    p.done()


# ------------------------------------------------------------------------------------------------ A Hundred Lamps: out of the hatboxes, and on people who asked for none of it
STRAW = Mat((238, 200, 116), (190, 142, 78), (255, 234, 170))
NAVY = Mat((44, 56, 104), (28, 34, 72), (92, 110, 168))


@prize('major_cap', '#4a5a86')
def major_cap(f, mat):
    """An officer's cap. He is a dog; he has outranked his keeper for years (room.gd wears it at .62)."""
    T = on_head(f, 0.0, -0.42, 1.0, -7.0)
    p = Pen(f, T)
    p.fill(smooth([(-1.12, -0.34), (-1.76, -0.72), (-1.80, -0.98), (-1.36, -1.20), (0.0, -1.42), (0.80, -1.58), (1.60, -1.40), (1.92, -1.06), (1.80, -0.78), (1.12, -0.36)], True, 5), mat, 0.20, 0.11)
    p.line(smooth([(-1.72, -0.84), (-0.5, -0.82), (0.7, -0.90), (1.84, -0.94)], False, 5), 1.2, (216, 60, 58))
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.18, -0.44, 1.18, -0.46, 0.13) + arc(1.16, 0.04, -1.16, 0.04, 0.13), Mat((200, 48, 46), (140, 26, 44), (238, 100, 88)), 0.14, 0.06)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(0.04, 0.10), (0.66, 0.0), (1.20, -0.08), (1.70, 0.16), (1.72, 0.34), (1.20, 0.28), (0.60, 0.30), (0.14, 0.26)], True, 4), Mat((40, 36, 50), (22, 18, 30), (130, 134, 162)), 0.06, 0.08)
    p.line(arc(0.02, 0.02, 1.24, -0.12, 0.10), 1.8, (238, 190, 74))
    p.done()
    p = Pen(f, T)                                                                              # the badge is a bone
    x, y = 0.66, -0.60
    p.fill(p.m([(x - 0.24, y - 0.09), (x + 0.24, y - 0.09), (x + 0.24, y + 0.09), (x - 0.24, y + 0.09)], *[ell(x + s * 0.27, y + t * 0.11, 0.14, 0.14, 0, 12) for s in (-1, 1) for t in (-1, 1)]), GOLD, 0.06, 0.05)
    p.done()


@prize('bonnet', '#eac474')
def bonnet(f, mat):
    """Straw, green ribbon, three cherries. Somebody has had one bite, and thought better of it."""
    T = on_head(f, 0.0, 0.0, 1.0, 0.0)
    leaf = Mat((70, 160, 92), (36, 104, 74), (140, 212, 130))
    p = Pen(f, T)                                                                              # the ribbon down the cheek
    p.fill(ribbon(smooth([(-0.42, -0.30), (-0.30, 0.40), (0.02, 0.94), (0.46, 1.24)], False, 6), [0.17] * len(smooth([(-0.42, -0.30), (-0.30, 0.40), (0.02, 0.94), (0.46, 1.24)], False, 6))), leaf, 0.07, 0.05)
    p.done()
    p = Pen(f, T)                                                                              # crown, back of the head
    crown = p.fill(smooth([(0.10, -1.22), (-0.56, -1.44), (-1.20, -1.10), (-1.50, -0.40), (-1.38, 0.36), (-0.94, 0.66), (-0.50, 0.42), (-0.20, -0.40)], True, 6), mat, 0.26, 0.12)
    for k in range(4):
        p.line(smooth([(-0.10 - k * 0.32, -1.36 + k * 0.05), (-0.62 - k * 0.24, -0.46), (-0.66 - k * 0.20, 0.52 - k * 0.06)], False, 6), 0.9, mat.shadow, 0.8)
    p.done()
    p = Pen(f, T)                                                                              # the brim, a scoop round the face: braided across, lace along the edge
    back = smooth([(-0.62, 0.92), (-0.92, 0.20), (-0.76, -0.62), (-0.30, -1.24), (0.24, -1.62)], False, 6)
    front = smooth([(-0.06, 0.98), (-0.10, 0.36), (0.12, -0.24), (0.56, -0.78), (1.16, -1.22)], False, 6)
    far = smooth([(0.24, -1.62), (0.66, -1.98), (1.16, -2.02), (1.38, -1.66), (1.16, -1.22)], False, 5)
    m = p.fill(back + far + front[::-1], mat, 0.10, 0.13)
    n = len(back)
    for i in range(1, n, 3):
        j = min(len(front) - 1, i * len(front) // n)
        p.line([back[i], front[j]], 1.0, mat.shadow, 0.85)
    for q in ([(0.24, -1.62), (1.16, -1.22)], [(0.40, -1.76), (1.32, -1.46)], [(0.62, -1.94), (1.38, -1.66)]):
        p.line(q, 1.0, mat.shadow, 0.85)
    p.done()
    p = Pen(f, T, 0.8)
    edge = front + smooth([(1.16, -1.22), (1.38, -1.66), (1.16, -2.02)], False, 5)[1:]
    p.fill(p.m(*[ell(x, y, 0.15, 0.15, 0, 12) for x, y in edge[::2]]), WHITE, 0.06, 0.0)
    p.done()
    p = Pen(f, T)                                                                              # ribbon between crown and brim
    rb = smooth([(-0.84, 0.70), (-1.02, 0.10), (-0.82, -0.66), (-0.36, -1.24), (0.22, -1.62)], False, 6)
    p.fill(ribbon(rb, [0.26] * len(rb)), leaf, 0.10, 0.06)
    p.done()
    p = Pen(f, T, 0.9)                                                                         # bow under the chin
    for q in ([(0.50, 1.26), (0.10, 1.06), (-0.10, 1.40), (0.14, 1.62)], [(0.56, 1.26), (0.96, 1.02), (1.20, 1.30), (0.98, 1.56)], [(0.50, 1.30), (0.18, 1.72), (0.30, 1.96), (0.50, 1.86)], [(0.58, 1.30), (0.84, 1.68), (0.76, 1.94), (0.56, 1.84)]):
        p.fill(smooth(q, True, 4), leaf, 0.07, 0.05)
    p.fill(ell(0.54, 1.28, 0.15, 0.14), leaf, 0.05, 0.05)
    p.done()
    p = Pen(f, T)
    for x, y in ((-0.30, -1.78), (-0.92, -1.46), (-0.72, -1.94)):
        p.line(smooth([(x, y), (x + 0.10, y - 0.22), (-0.40, -2.18)], False, 4), 1.4, (70, 120, 60), free=True)
    p.fill(smooth([(-0.42, -2.20), (-0.02, -2.38), (0.20, -2.12), (-0.10, -2.04)], True, 4), leaf, 0.05, 0.04)
    p.done()
    for i, (x, y) in enumerate(((-0.92, -1.46), (-0.30, -1.70), (-0.70, -1.86))):
        p = Pen(f, T)
        m = p.m(ell(x, y, 0.30, 0.30, 0, 18))
        if i == 1:
            m = m * (1 - p.m(ell(x + 0.26, y - 0.14, 0.17, 0.17, 0, 14)))
        p.fill(m, Mat((222, 40, 56), (150, 18, 52), (255, 120, 120)), 0.10, 0.05)
        if i == 1:
            p.flat(ell(x + 0.26, y - 0.14, 0.23, 0.23, 0, 14), (255, 206, 150))
        p.flat(ell(x - 0.10, y - 0.12, 0.07, 0.06, 0, 10), (255, 255, 255))
        p.done()


ROOM['p_bonnet'] = (2.5, 3.6, 3.0)


@prize('fez', '#c8302e')
def fez(f, mat):
    T = on_head(f, -0.02, -0.52, 1.0, -8.0)
    p = Pen(f, T)
    p.fill([(-1.04, 0.0), (-0.78, -1.62)] + arc(-0.78, -1.62, 0.78, -1.62, -0.12) + [(1.04, 0.0)] + arc(1.04, 0.0, -1.04, 0.0, 0.18), mat, 0.30, 0.12)
    p.line(arc(-0.80, -1.58, 0.80, -1.58, 0.14), 1.2, mat.shadow)
    p.done()
    p = Pen(f, T)                                                                              # the cord, and a tassel that is always half a turn late
    cord = smooth([(0.02, -1.64), (-0.40, -1.72), (-0.92, -1.56), (-1.14, -1.10), (-1.18, -0.74)], False, 6)
    p.fill(ribbon(cord, [0.11] * len(cord)), GOLD, 0.04, 0.04)
    p.fill(ell(0.02, -1.68, 0.15, 0.12), GOLD, 0.04, 0.04)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.32, -0.74), (-1.04, -0.74), (-0.96, -0.10), (-1.14, 0.0), (-1.32, -0.06), (-1.48, -0.02)], True, 3), GOLD, 0.10, 0.06)
    p.fill(ell(-1.18, -0.76, 0.19, 0.15), Mat((222, 160, 60), (156, 98, 42), (255, 226, 140)), 0.05, 0.05)
    for x in (-1.32, -1.20, -1.08):
        p.line([(x + 0.02, -0.60), (x, -0.10)], 0.8, GOLD.shadow)
    p.done()


@prize('rain_umbrella', '#d8443c')
def rain_umbrella(f, mat):
    """Both hands free. It was that, or a sensible coat."""
    T = on_head(f, 0.0, -0.40, 1.0, -4.0)
    wood = Mat((150, 92, 52), (102, 58, 44), (204, 146, 92))
    p = Pen(f, T)                                                                              # the handle runs down the cheek and hooks under the chin
    q = smooth([(-0.42, -0.10), (-0.40, 0.70), (-0.16, 1.32), (0.36, 1.62), (0.86, 1.44)], False, 6)
    p.fill(ribbon(q, [0.10] * len(q)), Mat((214, 150, 92), (158, 98, 66), (246, 196, 136)), 0.03, 0.03)
    p.done()
    p = Pen(f, T)
    p.fill([(-0.10, -2.4), (0.10, -2.4), (0.10, -0.42), (-0.10, -0.42)], METAL, 0.05, 0.05)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.12, -0.26, 1.12, -0.30, 0.14) + arc(1.12, 0.02, -1.12, 0.06, 0.14), wood, 0.07, 0.06)
    p.fill(smooth([(-0.30, -0.14), (-0.22, -0.50), (0.22, -0.50), (0.30, -0.14)], True, 3), wood, 0.07, 0.05)
    p.done()
    cream = Mat((252, 240, 214), (212, 190, 176), (255, 252, 240))
    w, yr, yt = 2.70, -1.30, -2.66
    top = [(w * math.cos(math.pi * (1 - i / 40.0)), yr + (yt - yr) * math.sin(math.pi * i / 40.0) ** 0.86) for i in range(41)]
    xs = [-2.70, -2.16, -0.92, 0.92, 2.16, 2.70]
    rim = []
    for a, b in zip(xs[::-1], xs[::-1][1:]):
        rim += arc(a, yr, b, yr, -0.17 if abs(a - b) > 0.7 else -0.10, 9)
    p = Pen(f, T)
    p.fill(arc(-2.5, yr - 0.1, 2.5, yr - 0.1, 0.22) + [(0, -1.8)], mat.darker(0.45), 0.0, 0.0)               # the inside
    p.done()
    p = Pen(f, T)
    m = p.fill(top + rim, mat, 0.30, 0.13)
    for a, b in ((-2.16, -0.92), (0.92, 2.16)):
        side = arc(0.0, yt, b, yr, 0.0, 2)
        k = lambda x: smooth([(0.0, yt - 0.02), (x * 0.66, yt + 0.34), (x, yr + 0.1)], False, 8)
        p.fill(k(a) + k(b)[::-1], cream, 0.22 if a > 0 else 0.0, 0.08, on=m > 0.5)
    for x in xs[1:-1]:
        p.line(smooth([(0.0, yt - 0.02), (x * 0.66, yt + 0.34), (x, yr + 0.05)], False, 8), 0.9, (120, 40, 52), 0.8)
    p.done()
    p = Pen(f, T)
    p.fill([(-0.07, yt + 0.06), (0.0, yt - 0.42), (0.07, yt + 0.06)], METAL, 0.03, 0.03)
    p.done()
    p = Pen(f, T, 0.9)                                                                         # one drop, on its way to somebody else
    p.fill(smooth([(2.62, -1.10), (2.74, -0.80), (2.62, -0.68), (2.50, -0.80)], True, 4), Mat((132, 200, 240), (84, 150, 210), (220, 244, 255)), 0.04, 0.04)
    p.done()


ROOM['p_rain_umbrella'] = (3.4, 4.6, 2.2)


@prize('feather_hat', '#7c44a4')
def feather_hat(f, mat):
    """One feather. It points at whoever is complaining, which is always somebody else."""
    T = on_head(f, 0.0, -0.46, 1.0, -5.0)
    plume = Mat((104, 206, 190), (48, 140, 150), (190, 246, 226))
    p = Pen(f, T)
    p.fill(smooth([(-0.98, 0.04), (-1.06, -0.62), (-0.70, -1.10), (0.0, -1.02), (0.62, -1.16), (1.02, -0.66), (0.98, 0.04)], True, 6), mat, 0.24, 0.11)
    p.line(smooth([(-0.52, -0.98), (-0.10, -0.76), (0.44, -1.0)], False, 5), 1.1, mat.shadow)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.04, -0.44, 1.04, -0.48, 0.14) + arc(1.02, -0.06, -1.02, -0.02, 0.14), Mat((60, 40, 84), (40, 24, 60), (112, 82, 142)), 0.08, 0.06)
    p.done()
    p = Pen(f, T)                                                                              # the feather: up, over, and forward like a finger
    quill = smooth([(-0.60, -0.24), (-0.96, -1.12), (-0.62, -2.10), (0.34, -2.62), (1.40, -2.46), (2.34, -1.86)], False, 8)
    n = len(quill)
    wd = [0.10 + 0.62 * math.sin(math.pi * min(1.0, (i / (n - 1.0)) * 1.02)) ** 0.7 for i in range(n)]
    left, right = [], []
    for i in range(n):
        a, b = quill[max(0, i - 1)], quill[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        j = 0.07 * (1 if i % 4 < 2 else -1)
        left.append((quill[i][0] - nx * (wd[i] * 0.62 + j), quill[i][1] - ny * (wd[i] * 0.62 + j)))
        right.append((quill[i][0] + nx * (wd[i] * 0.62 + j), quill[i][1] + ny * (wd[i] * 0.62 + j)))
    p.fill(left + right[::-1], plume, 0.14, 0.09)
    for i in range(4, n - 4, 4):
        for s in (left, right):
            p.line([quill[i - 2], (quill[i][0] * 0.25 + s[i][0] * 0.75, quill[i][1] * 0.25 + s[i][1] * 0.75)], 0.8, plume.shadow, 0.8)
    p.line(quill, 1.6, (246, 252, 240))
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.98, -0.20), (-1.30, -0.16), (-0.5, 0.0), (0.5, 0.0), (1.30, -0.18), (1.96, -0.40), (2.06, -0.22), (1.36, 0.12), (0.5, 0.28), (-0.5, 0.28), (-1.36, 0.12), (-2.0, -0.02)], True, 5), mat, 0.09, 0.08)
    p.done()
    p = Pen(f, T)
    p.fill(ell(-0.62, -0.26, 0.24, 0.24), GOLD, 0.07, 0.06)
    p.flat(ell(-0.62, -0.26, 0.12, 0.12), (216, 60, 90))
    p.done()


ROOM['p_feather_hat'] = (3.0, 4.6, 2.0)


@prize('sailor', '#f8f7f3')
def sailor(f, mat):
    T = on_head(f, 0.0, -0.44, 1.0, -8.0)
    p = Pen(f, T)                                                                              # the ends of the ribbon, in a wind of their own
    for q in ([(-1.06, -0.30), (-1.50, 0.02), (-1.66, 0.56), (-1.40, 0.66), (-1.24, 0.20), (-0.98, 0.0)], [(-1.06, -0.30), (-1.72, -0.24), (-2.10, 0.10), (-1.92, 0.34), (-1.54, 0.06), (-1.0, -0.02)]):
        p.fill(smooth(q, True, 4), NAVY, 0.07, 0.05)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.12, -0.36), (-1.58, -0.72), (-1.54, -0.96), (-1.10, -1.10), (0.0, -1.18), (1.10, -1.14), (1.56, -0.98), (1.60, -0.74), (1.12, -0.38)], True, 5), WHITE, 0.18, 0.08)
    p.line(smooth([(-1.50, -0.82), (-0.5, -0.74), (0.6, -0.76), (1.52, -0.86)], False, 5), 0.9, WHITE.shadow)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.20, -0.52, 1.20, -0.54, 0.12) + arc(1.18, 0.04, -1.18, 0.06, 0.12), NAVY, 0.10, 0.05)
    p.flat(lettering(p, 'HOLLOWAY, J.', -1.06, -0.28, 1.08, 0.02), (255, 232, 160))
    p.done()
    p = Pen(f, T, 0.9)
    p.fill(ell(0.0, -1.20, 0.20, 0.13), Mat((216, 60, 58), (150, 28, 44), (255, 130, 116)), 0.05, 0.05)
    p.done()


@prize('fox_fur', '#dc7a34')
def fox_fur(f, mat):
    """A fox who looks sorry. He is not the only one."""
    T = on_head(f, 0.0, 0.0, 1.0, 0.0)
    cream = Mat((252, 238, 212), (212, 184, 164), (255, 252, 240))
    p = Pen(f, T)                                                                              # the tail, over the far shoulder
    tail = [(-0.96, 1.02), (-1.62, 1.14), (-2.02, 1.70), (-1.96, 2.40), (-1.60, 2.86), (-1.24, 2.44), (-1.16, 1.90), (-0.78, 1.52)]
    m = p.fill(smooth(tail, True, 6), mat, 0.18, 0.10)
    p.fill([(-2.3, 2.30), (-1.92, 2.16), (-1.70, 2.34), (-1.46, 2.14), (-1.0, 2.34), (-1.0, 3.1), (-2.3, 3.1)], cream, 0.10, 0.05, on=m > 0.5)
    p.done()
    p = Pen(f, T)                                                                              # round the neck
    p.fill(smooth([(-1.24, 1.12), (-0.90, 0.84), (-0.40, 1.04), (0.20, 1.18), (0.80, 1.10), (1.20, 1.26), (1.24, 1.62), (0.70, 1.80), (0.0, 1.86), (-0.70, 1.66), (-1.20, 1.46)], True, 5), mat, 0.18, 0.10)
    for x in (-0.80, -0.34, 0.16, 0.62):
        p.line([(x, 1.16), (x - 0.10, 1.38), (x + 0.02, 1.52)], 0.9, mat.shadow)
    p.done()
    p = Pen(f, T)                                                                              # one paw
    p.fill(smooth([(0.02, 1.62), (0.34, 1.62), (0.34, 2.34), (0.18, 2.54), (0.0, 2.34)], True, 4), Mat((92, 54, 48), (60, 36, 42), (136, 88, 70)), 0.08, 0.05)
    p.done()
    p = Pen(f, T)                                                                              # ears, hanging
    for q in ([(0.62, 1.62), (0.42, 1.86), (0.46, 2.18), (0.76, 1.98)], [(1.40, 1.58), (1.72, 1.74), (1.76, 2.06), (1.44, 1.94)]):
        p.fill(smooth(q, True, 4), Mat((92, 54, 48), (60, 36, 42), (136, 88, 70)), 0.06, 0.05)
    p.done()
    p = Pen(f, T)
    m = p.fill(smooth([(0.58, 1.66), (1.04, 1.44), (1.52, 1.62), (1.62, 2.06), (1.36, 2.42), (1.18, 2.80), (0.98, 2.80), (0.76, 2.42), (0.50, 2.08)], True, 5), mat, 0.12, 0.08)
    p.fill(smooth([(0.46, 2.10), (0.80, 2.24), (1.02, 2.12), (1.08, 2.0), (1.16, 2.12), (1.36, 2.24), (1.68, 2.08), (1.40, 2.60), (1.18, 2.90), (0.96, 2.90), (0.72, 2.54)], True, 4), cream, 0.07, 0.0, on=m > 0.5)
    p.flat(ell(1.08, 2.76, 0.15, 0.11), INKY)
    for x, s in ((0.84, -1), (1.32, 1)):
        p.flat(ell(x, 2.06, 0.15, 0.16), (255, 255, 255))
        p.flat(ell(x + 0.02, 2.11, 0.09, 0.10), INKY)
        p.line([(x + s * 0.20, 1.98), (x - s * 0.12, 1.80)], 1.6, (92, 54, 48))                        # the brows say it all
    p.done()


ROOM['p_fox_fur'] = (2.8, 2.6, 3.9)


@prize('brass_helmet', '#eab448')
def brass_helmet(f, mat):
    """Polished every Friday since 1951. There has been no fire on a Friday."""
    T = on_head(f, 0.0, -0.44, 1.0, -4.0)
    brass = Mat((234, 180, 68), (166, 102, 42), (255, 240, 168))
    p = Pen(f, T, 0.9)                                                                         # the strap ends in his mouth
    q = smooth([(-0.46, 0.0), (-0.30, 0.56), (0.10, 0.96), (0.56, 1.08), (0.92, 0.94)], False, 6)
    p.fill(ribbon(q, [0.085] * len(q)), Mat((214, 150, 92), (158, 98, 66), (246, 196, 136)), 0.03, 0.03)
    p.done()
    p = Pen(f, T)                                                                              # the long neck of it
    p.fill(smooth([(-0.80, -0.20), (-1.30, -0.12), (-1.86, 0.36), (-1.90, 0.60), (-1.40, 0.56), (-0.90, 0.30), (-0.50, 0.12)], True, 5), brass, 0.10, 0.08)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-1.16, 0.06), (-1.20, -0.46), (-0.88, -1.02), (0.0, -1.24), (0.86, -1.02), (1.16, -0.48), (1.12, 0.02)], False, 6) + arc(1.12, 0.02, -1.16, 0.06, 0.13), brass, 0.28, 0.13)
    p.line(smooth([(-0.84, -0.40), (-0.70, -0.80), (-0.36, -1.02)], False, 5), 3.0, (255, 252, 226))
    p.done()
    p = Pen(f, T)                                                                              # the comb: a dragon for beginners
    p.fill(smooth([(-1.14, -0.60), (-1.06, -1.20), (-0.40, -1.66), (0.34, -1.72), (0.90, -1.46), (1.12, -1.10), (0.82, -1.08), (0.10, -1.34), (-0.60, -1.12), (-0.92, -0.62)], True, 5), brass, 0.10, 0.09)
    for x, y in ((-0.72, -1.22), (-0.32, -1.44), (0.10, -1.52), (0.50, -1.44)):
        p.line([(x, y), (x + 0.05, y + 0.18)], 1.0, brass.shadow)
    p.done()
    p = Pen(f, T)
    p.fill(smooth([(-0.10, 0.12), (0.60, 0.0), (1.12, -0.12), (1.76, 0.06), (1.80, 0.24), (1.20, 0.22), (0.60, 0.26), (0.0, 0.30)], True, 4), brass, 0.07, 0.08)
    p.done()
    p = Pen(f, T)                                                                              # the plate
    p.fill([(0.30, -0.94), (0.72, -1.06), (1.08, -0.88), (1.10, -0.40), (0.74, -0.06), (0.34, -0.36)], Mat((206, 48, 48), (146, 26, 46), (244, 112, 98)), 0.09, 0.07)
    p.flat(lettering(p, '1', 0.60, -0.80, 0.84, -0.32), (255, 236, 176))
    p.done()


@prize('headband88', '#f8f7f3')
def headband88(f, mat):
    """Number 88. He is still running."""
    T = on_head(f, 0.0, -0.52, 1.0, -6.0)
    p = Pen(f, T)
    for q in ([(-1.04, -0.10), (-1.52, 0.02), (-1.78, 0.42), (-1.54, 0.54), (-1.26, 0.26), (-0.98, 0.18)], [(-1.04, -0.10), (-1.60, -0.30), (-2.0, -0.18), (-1.92, 0.08), (-1.50, 0.02), (-1.0, 0.14)]):
        p.fill(smooth(q, True, 4), WHITE, 0.07, 0.04)
    p.done()
    p = Pen(f, T)
    p.fill(arc(-1.10, -0.42, 1.10, -0.44, 0.15) + arc(1.12, 0.20, -1.12, 0.20, 0.15), WHITE, 0.11, 0.05)
    red = (212, 44, 46)
    for y in (-0.36, 0.14):
        p.line(arc(-1.12, y, 1.12, y - 0.01, 0.15), 1.5, red)
    p.flat(lettering(p, '88', 0.12, -0.18, 0.78, 0.18), red)
    p.done()


@prize('buttonhole', '#ffffff')
def buttonhole(f, mat):
    """Fresh since two o'clock. It is now eleven."""
    T = on_head(f, 0.12, 1.92, 0.78, 8.0)
    leaf = Mat((88, 156, 78), (48, 104, 70), (146, 202, 104))
    p = Pen(f, T, 0.9)
    p.line([(0.0, 0.1), (0.10, 0.72)], 2.4, (70, 128, 66), free=True)
    for q in ([(0.02, 0.24), (-0.46, 0.20), (-0.58, 0.46), (-0.16, 0.50)], [(0.04, 0.30), (0.46, 0.14), (0.62, 0.36), (0.26, 0.54)]):
        p.fill(smooth(q, True, 4), leaf, 0.05, 0.04)
    p.done()
    p = Pen(f, T, 0.9)
    pet = [ell(0.24 * math.cos(k * math.pi / 3), -0.06 + 0.24 * math.sin(k * math.pi / 3), 0.22, 0.22, 0, 12) for k in range(6)]
    p.fill(p.m(*pet), WHITE, 0.08, 0.0)
    p.line(ell(0.02, -0.06, 0.20, 0.18, 0, 14, 0.4, 4.6), 0.9, WHITE.shadow)
    p.fill(ell(0.0, -0.06, 0.11, 0.11), Mat((250, 206, 80), (212, 150, 50), (255, 236, 150)), 0.03, 0.02)
    p.done()


ROOM['p_buttonhole'] = (2.5, 2.6, 3.6)


@prize('paper_crown', '#f0be3c')
def paper_crown(f, mat):
    """Out of a cracker. Everybody at the table is a king until the washing up."""
    T = on_head(f, 0.0, -0.46, 1.0, -9.0)
    foil = Mat((246, 196, 66), (196, 136, 46), (255, 236, 150))
    p = Pen(f, T)                                                                              # the far side, inside
    p.fill([(-1.30, -0.50), (-1.10, -1.24), (-0.62, -0.72), (-0.10, -1.40), (0.42, -0.72), (0.98, -1.30), (1.32, -0.52)] + arc(1.30, -0.2, -1.30, -0.2, 0.0), foil.darker(0.28), 0.0, 0.0)
    p.done()
    p = Pen(f, T)
    pts = [(-1.36, 0.02), (-1.62, -1.16), (-1.02, -0.62), (-0.62, -1.52), (-0.20, -0.58), (0.26, -1.62), (0.62, -0.60), (1.08, -1.46), (1.22, -0.62), (1.70, -1.12), (1.38, 0.0)]
    m = p.fill(pts + arc(1.38, 0.0, -1.36, 0.02, 0.18), foil, 0.20, 0.10)
    p.fill(arc(-1.5, -0.24, 1.5, -0.26, 0.18) + arc(1.5, -0.10, -1.5, -0.08, 0.18), Mat((214, 60, 84), (150, 30, 66), (250, 130, 140)), 0.0, 0.0, on=m > 0.5)
    for x, y in ((-0.62, -0.72), (0.26, -0.78), (1.06, -0.74)):
        p.flat([(x, y - 0.18), (x + 0.13, y), (x, y + 0.18), (x - 0.13, y)], (70, 160, 200))
    p.line([(-0.20, -0.58), (-0.24, 0.14)], 1.1, foil.shadow)                                      # it came folded
    p.line([(0.62, -0.60), (0.64, 0.14)], 1.1, foil.light)
    p.done()


@prize('plumber', '#f4f5f6')
def plumber(f, mat):
    """Five firms. All of them were sorry to see him go."""
    T = on_head(f, 0.0, -0.46, 1.0, -4.0)
    hardhat(f, T, mat)
    p = Pen(f, T, 0.8)
    for x, y, a, w, h, c in ((-0.66, -0.40, -12, 0.27, 0.19, (44, 110, 190)), (0.66, -0.30, 8, 0.28, 0.20, (222, 62, 52)), (-0.42, -0.84, 14, 0.18, 0.18, (246, 196, 60)), (0.62, -0.78, -8, 0.20, 0.15, (70, 160, 92)), (-0.96, -0.08, 6, 0.15, 0.13, (240, 130, 50))):
        k = on_head(f, 0.0, -0.46, 1.0, -4.0)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in (((-w, -h), (w, -h), (w, h), (-w, h)) if c != (246, 196, 60) else ell(0, 0, w, h, 0, 16))]
        p.fill(q, Mat(c, tuple(int(v * 0.7) for v in c), tuple(min(255, int(v * 1.2) + 20) for v in c)), 0.05, 0.0)
    p.done()
    p = Pen(f, T, 0.0)                                                                          # a drop, a wrench, a pipe, a tap: enough to know the trade
    p.flat(smooth([(-0.66, -0.55), (-0.56, -0.36), (-0.66, -0.27), (-0.76, -0.36)], True, 4), (255, 255, 255), free=True)
    for q in ([(0.46, -0.32), (0.86, -0.27)], [(0.60, -0.40), (0.60, -0.22)], [(0.52, -0.80), (0.72, -0.76)]):
        p.line(q, 1.6, (255, 255, 255), free=True)
    p.done()
