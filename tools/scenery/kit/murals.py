"""Kiki's four big walls (side quest "Bellwether in Colour"): Bay 2, Arcade Row, Dock Gate, Kessler Street.

Two halves:
* the pictures, in her hand: poster colours in flat shapes, thick ink, the rays of a big sun, small people with round heads, KIKI '88 in the
  corner. A `Sheet` is measured in world units from the upper left corner of the wall, so a letter of 15 is 15 units high in the game.
* `coat()`, the way they get onto a wall: a copy of the wall's own material with the picture brushed over it. Ribs, joints, screws and grout stay
  where they are, the light of the room falls on it, and where there is no paint the wall itself looks out.

    path = iron_hearts()                                    # a PNG in .cache/, drawn once
    coat(brick(...), path, (x0, x1, y0, y1), d)             # a material for a thin sheet just in front of that wall
"""
import contextlib
import hashlib
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import art2d
from scn.all import *
from scn.shade import Sh, image

INK = '#1b1424'
BOLD, SLAB, CAPS, HAND, DECO = 'BowlbyOne-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf', 'Righteous-Regular.ttf'
with open(__file__, 'rb') as _f:
    V = hashlib.md5(_f.read()).hexdigest()[:8]                  # any change in this file draws the walls again


# ================================================================================================= points and colours
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)


def mix(a, b, t):
    return tuple(round(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))


def curve(pts, closed=False, n=10):
    """a soft line through all the points"""
    P = [tuple(p) for p in pts]
    if len(P) < 3:
        return P
    Q = [P[-1]] + P + [P[0], P[1]] if closed else [P[0]] + P + [P[-1]]
    out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(len(b))))
    return out if closed else out + [P[-1]]


def oval(cx, cy, rx, ry=None, rot=0., a0=0., a1=360., n=60):
    ry, c, s_ = rx if ry is None else ry, math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n + (a1 - a0 < 360)):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s_, cy + x * s_ + y * c))
    return out


def slab(x0, y0, x1, y1, r=0., rot=0.):
    """rectangle with round corners"""
    if r <= 0:
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    else:
        P = [p for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)) for p in oval(cx, cy, r, r, 0, a, a + 90, 8)]
    return turn(P, rot, (x0 + x1) / 2, (y0 + y1) / 2) if rot else P


def star(cx, cy, r0, r1, n=4, rot=0.):
    return [(cx + (r1 if i % 2 else r0) * math.sin(math.pi * i / n + rot), cy - (r1 if i % 2 else r0) * math.cos(math.pi * i / n + rot)) for i in range(2 * n)]


def heart(cx, cy, w, h):
    out = []
    for i in range(72):
        t = math.tau * i / 72
        out.append((cx + w / 2 * math.sin(t) ** 3, cy - h / 28.5 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.6)))
    return out


def move(pts, dx, dy=0.):
    return [(x + dx, y + dy) for x, y in pts]


def turn(pts, a, cx, cy):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c) for x, y in pts]


def flip(pts, cx):
    return [(2 * cx - p[0], *p[1:]) for p in pts][::-1]


def along(pts):
    """base line for letters(): distance from the middle of the line -> (x, y, angle)"""
    L = [0.]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.dist(a, b))

    def at(u):
        q = min(max(u + L[-1] / 2, 0.), L[-1] - 1e-6)
        i = next(k for k in range(1, len(L)) if L[k] >= q)
        a, b, t = pts[i - 1], pts[i], (q - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return at


def _swell(m, r):
    """a mask grown by r pixels, round"""
    if r < .5:
        return m
    out = m
    for q in ((r,) if r < 5 else (r * .5, r)):
        for i in range(28):
            out = ImageChops.lighter(out, ImageChops.offset(m, round(q * math.cos(i * math.tau / 28)), round(q * math.sin(i * math.tau / 28))))
    return out


# ================================================================================================= the sheet
class Sheet:
    """a wall to paint on, w x h world units. Drawn twice as fine as needed; done() brushes the border, lets the paint run and thins it.
    glow=True keeps a second picture of what shines by itself: the g= of every call says how much of its colour does"""

    def __init__(s, w, h, q=6, bg='#ffffff', seed=1, glow=False, ss=2):
        s.w, s.h, s.q, s.ss, s.k, s.g = w, h, q, ss, q * ss, 0.
        z = (round(w * s.k), round(h * s.k))
        s.im, s.gl, s.r = Image.new('RGB', z, bg), Image.new('RGB', z) if glow else None, random.Random(seed)
        s.bind()

    def bind(s):
        s.pens = [(ImageDraw.Draw(s.im), None)] + ([(ImageDraw.Draw(s.gl), 1)] if s.gl else [])

    def col(s, c, lamp, g):
        return rgb(c) if lamp is None else tuple(round(v * (s.g if g is None else g)) for v in rgb(c))

    @contextlib.contextmanager
    def clip(s, pts):
        """what is drawn in here stays inside the outline"""
        keep, gl = s.im, s.gl
        s.im, s.gl = keep.copy(), gl.copy() if gl else None
        s.bind()
        yield
        m = Image.new('L', keep.size)
        ImageDraw.Draw(m).polygon([(x * s.k, y * s.k) for x, y in pts], fill=255)
        keep.paste(s.im, (0, 0), m)
        if gl:
            gl.paste(s.gl, (0, 0), m)
        s.im, s.gl = keep, gl
        s.bind()

    def fill(s, pts, c, g=None):
        P = [(x * s.k, y * s.k) for x, y in pts]
        for d, lamp in s.pens:
            d.polygon(P, fill=s.col(c, lamp, g))

    def line(s, pts, w=1., c=INK, g=None):
        P, W = [(x * s.k, y * s.k) for x, y in pts], max(1, round(w * s.k))
        for d, lamp in s.pens:
            q = s.col(c, lamp, g)
            d.line(P, fill=q, width=W, joint='curve')
            for x, y in (P[0], P[-1]):
                d.ellipse((x - W / 2, y - W / 2, x + W / 2, y + W / 2), fill=q)

    def limb(s, pts, ws, c, ink=1., inkc=INK, g=None, inkg=None, n=10, soft=True):
        """a thick line that swells and tapers: ws = its width at every point. ink = line around it"""
        ws = list(ws) if isinstance(ws, (list, tuple)) else [ws] * len(pts)
        P = curve([(*p, w) for p, w in zip(pts, ws)], n=n) if soft and len(pts) > 2 else [(*p, w) for p, w in zip(pts, ws)]
        for add, col, gg in ((ink, inkc, inkg), (0., c, g)) if ink else ((0., c, g),):
            for d, lamp in s.pens:
                q, last = s.col(col, lamp, gg), None
                for x, y, w in P:
                    r, x, y = (max(.05, w / 2) + add) * s.k, x * s.k, y * s.k
                    d.ellipse((x - r, y - r, x + r, y + r), fill=q)
                    if last:
                        dx, dy = x - last[0], y - last[1]
                        L = math.hypot(dx, dy)
                        if L > .5:
                            nx, ny = -dy / L, dx / L
                            d.polygon([(last[0] + nx * last[2], last[1] + ny * last[2]), (x + nx * r, y + ny * r), (x - nx * r, y - ny * r), (last[0] - nx * last[2], last[1] - ny * last[2])], fill=q)
                    last = (x, y, r)

    def brush(s, pts, w, c=INK, ends=(.25, .15), g=None, n=10):
        """one stroke of a pointed brush"""
        m = len(pts)
        e = lambda t: ends[0] + (1 - ends[0]) * min(1., t / .4) if t < .5 else ends[1] + (1 - ends[1]) * min(1., (1 - t) / .4)
        s.limb(pts, [w * e(i / max(1, m - 1)) for i in range(m)], c, 0., g=g, n=n)

    def shape(s, pts, c, ink=1., inkc=INK, dark=None, at=(1.4, 1.2), lit=None, la=(.9, .9), g=None, inkg=None):
        """flat shape with its ink line; dark / lit = second colours on the side away from the light and towards it (from the upper left)"""
        if dark is None and lit is None:
            s.fill(pts, c, g)
        else:
            with s.clip(pts):
                s.fill(pts, lit or c, g)
                P = move(pts, *la) if lit else pts
                with s.clip(P):
                    s.fill(P, dark or c, g)
                    s.fill(move(pts, -at[0], -at[1]), c, g)
        if ink:
            s.line(list(pts) + [pts[0]], ink, inkc, inkg)

    def rays(s, cx, cy, n, c, r=460., a0=0., share=.5, g=None):
        for i in range(n):
            a, b = a0 + math.tau * i / n, a0 + math.tau * (i + share) / n
            s.fill([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos((a + b) / 2) * 1.05, cy + r * math.sin((a + b) / 2) * 1.05), (cx + r * math.cos(b), cy + r * math.sin(b))], c, g)

    # ---- letters
    def letters(s, t, font, cap, path, c, ink=1.2, inkc=INK, squash=1., gap=0., drop=None, outer=None, shine=None, g=None, inkg=None, jig=0., cols=None, fat=0.):
        """painted words, letter by letter. cap = height of a capital in units; path(u) = (x, y, angle) of the base line, see along();
        c = colour or hard bands [(down to this share of the height, colour), ...]; drop = (dx, dy, colour) a solid shadow; outer = (width, colour, glow)
        a second line outside the ink; shine = colour of a glint along the upper left edges; jig = how much the letters dance; cols = {index: c}"""
        k = s.k
        f0 = art2d.font(font, 1000)
        f = art2d.font(font, round(cap * k * 1000 / -f0.getbbox('H', anchor='ls')[1]))
        ends = [f.getlength(t[:i]) * squash + i * gap * k for i in range(len(t) + 1)]
        mid, out, work = (ends[-1] - gap * k) / 2, [], []
        for i, ch in enumerate(t):
            if ch == ' ':
                continue
            u = ((ends[i] + ends[i + 1] - gap * k) / 2 - mid) / k
            x, y, a = path(u)
            wv = s.r.uniform(-1, 1) * jig
            y, a = y + wv, a + s.r.uniform(-3, 3) * jig
            aw = f.getlength(ch)
            pad = (ink + (outer[0] if outer else 0.) + 1.) * k
            W, H = int(aw + cap * k * .6), int(2 * (cap * 1.35 * k + pad))
            m = Image.new('L', (W, H))
            ImageDraw.Draw(m).text((W / 2, H / 2), ch, font=f, fill=255, anchor='ms')
            m = m.resize((max(2, round(W * squash)), H), Image.LANCZOS)
            S_ = int(math.hypot(m.width, H) + 2 * pad)
            q = Image.new('L', (S_, S_))
            q.paste(m, ((S_ - m.width) // 2, (S_ - H) // 2))
            work.append((_swell(q, fat * k) if fat else q, x, y, a, (cols or {}).get(i, c), S_))
            out.append((ch, x, y, a, aw * squash / k))

        def put(m, x, y, a, col, gg):
            m = m.rotate(-a, Image.BICUBIC) if a else m
            for im, lamp in ((s.im, None),) + (((s.gl, 1),) if s.gl else ()):
                im.paste(s.col(col, lamp, gg) if not isinstance(col, list) else s._bands(m.size, col, cap, a, lamp, gg), (round(x * k - m.width / 2), round(y * k - m.height / 2)), m)
        grown = [_swell(w[0], ink * k) for w in work]
        if outer:
            for w, m in zip(work, grown):
                m = _swell(m, outer[0] * k)
                if drop:
                    put(m, w[1] + drop[0], w[2] + drop[1], w[3], drop[2], 0.)
            for w, m in zip(work, grown):
                put(_swell(m, outer[0] * k), w[1], w[2], w[3], outer[1], outer[2])
        elif drop:
            for w, m in zip(work, grown):
                for j in range(1, 5):
                    put(m, w[1] + drop[0] * j / 4, w[2] + drop[1] * j / 4, w[3], drop[2], 0.)
        for w, m in zip(work, grown):
            put(m, w[1], w[2], w[3], inkc, inkg)
        for w in work:
            put(w[0], w[1], w[2], w[3], w[4], g)
            if shine:
                e = cap * k * .055
                small = ImageChops.invert(_swell(ImageChops.invert(w[0]), e))
                put(ImageChops.subtract(small, ImageChops.offset(small, round(e * .9), round(e * 1.1))), w[1], w[2], w[3], shine, g)
        return out

    def _bands(s, size, bands, cap, a, lamp, g):
        im = Image.new('RGB', size)
        d, (W, H) = ImageDraw.Draw(im), size
        y, top = 0, H / 2 - cap * s.k
        for e, c in bands:
            y2 = H if e >= 1 else top + cap * s.k * e
            d.rectangle((0, y, W, y2), fill=s.col(c, lamp, g))
            y = y2
        return im.rotate(-a, Image.BICUBIC, fillcolor=s.col(bands[-1][1], lamp, g)) if a else im

    def text(s, t, font, cap, cx, cy, c, ink=0., inkc=INK, rot=0., squash=1., gap=0., g=None, inkg=None, w=None, drop=None):
        """a small line of words round the point (cx, cy); w = never wider than this"""
        f = art2d.font(font, 1000)
        L = (f.getlength(t) * squash / -f.getbbox('H', anchor='ls')[1]) * cap + gap * (len(t) - 1)
        if w and L > w:
            squash *= w / L
        co, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        bx, by = cx - si * cap / 2, cy + co * cap / 2
        return s.letters(t, font, cap, lambda u: (bx + u * co, by + u * si, rot), c, ink, inkc, squash, gap, drop, g=g, inkg=inkg)

    # ---- small people
    def folk(s, x, y, h, coat='#d8402e', legs='#2f3a5a', skin='#c88a5a', hair='#2a2028', arms=((-9, 34), (9, 34)), hat=None, hatc='#ffc81e', dress=False, long_=False,
             look=0., ink=.7, inkc=INK, inkg=None, beard=None, specs=False, mouth='smile', sit=False, shoes='#241a2a', belt=None, over=None):
        """one of Kiki's people: x middle, y feet, h height. arms = (left, right) hand measured from the shoulder in hundredths of the height, None = none; look -1..1.
        hat = hard, cap, beanie, bun, sou, band, scarf, beret, brim. Returns where the hands, the head and the hat are"""
        k = h / 100
        P = lambda a, b: (x + a * k, y + b * k)
        up = 24 if sit else 0                                                        # sitting: the body comes down, the legs hang
        dk = mix(coat, INK, .28)
        if long_:
            s.shape(curve([P(-19, -96 + up), P(0, -110 + up), P(19, -96 + up), P(22, -66 + up), P(12, -58 + up), P(-12, -58 + up), P(-22, -66 + up)], True), hair, ink, inkc, inkg=inkg)
        if sit:
            for a in (-9, 9):
                s.limb([P(a, 0), P(a, 19)], 11 * k, legs, ink * .8, inkc, inkg=inkg)
                s.fill(oval(*P(a + look * 3, 21), 8.5 * k, 4.4 * k), shoes)
        elif dress:
            for a in (-7, 7):
                s.limb([P(a, -30 + up), P(a, -4 + up)], 6 * k, skin, ink * .8, inkc, inkg=inkg)
                s.fill(oval(*P(a + look * 3, -2 + up), 6.5 * k, 3.6 * k), shoes)
        else:
            for a in (-8.5, 8.5):
                s.limb([P(a, -34 + up), P(a, -5 + up)], 12 * k, legs, ink * .8, inkc, inkg=inkg)
                s.fill(oval(*P(a + look * 3, -2.5 + up), 8.5 * k, 4.4 * k), shoes)
        body = curve([P(-16, -73 + up), P(0, -76 + up), P(16, -73 + up), P(27, -22 + up), P(0, -18 + up), P(-27, -22 + up)], True) if dress else slab(*P(-20, -75 + up), *P(20, -28 + up), 8 * k)
        s.shape(body, coat, ink, inkc, dark=dk, at=(5 * k, 1.5 * k), inkg=inkg)
        if sit:
            s.shape(slab(*P(-19, -13), *P(19, 4), 6 * k), legs, ink, inkc, inkg=inkg), s.line([P(0, -9), P(0, 3)], ink, inkc)
        if belt:
            s.fill([P(-19, -39 + up), P(19, -39 + up), P(19, -33 + up), P(-19, -33 + up)], belt)
        if over:
            over(P, k, up)
        hands = []
        for sd, a in zip((-1, 1), arms):
            sh = P(sd * 17, -67 + up)
            if a is None:
                hands.append(sh)
                continue
            hd = (sh[0] + a[0] * k, sh[1] + a[1] * k)
            el = ((sh[0] + hd[0]) / 2 + sd * 5 * k * (1 if a[1] > -8 else .7), (sh[1] + hd[1]) / 2 + (3 if a[1] > -8 else 5) * k)
            s.limb([sh, el, hd], 10.5 * k, coat, ink, inkc, inkg=inkg)
            s.shape(oval(*hd, 6.6 * k), skin, ink * .8, inkc, inkg=inkg)
            hands.append(hd)
        hx, hy = x + look * 2.5 * k, y + (-88 + up) * k
        s.shape(oval(hx, hy, 17.5 * k, 18.5 * k), skin, ink, inkc, dark=mix(skin, '#7a2c20', .28), at=(4.5 * k, 2.5 * k), inkg=inkg)
        q = lambda a, b: (hx + a * k, hy + b * k)
        if hat in (None, 'band', 'bun'):
            s.fill([q(-18.5, 1)] + curve([q(-18.5, 0), q(-15, -14), q(0, -21), q(15, -14), q(18.5, 0)]) + [q(13, -6), q(2 + look * 6, -9), q(-13, -6)], hair)
        if hat == 'bun':
            s.shape(oval(*q(0, -24), 8 * k), hair, ink, inkc, inkg=inkg)
        if beard:
            s.fill(curve([q(-15, 4), q(-6, 5), q(0, 3), q(6, 5), q(15, 4), q(9, 17), q(0, 21), q(-9, 17)], True), beard)
        for a in (-6.5, 6.5):
            s.fill(oval(*q(a + look * 5.5, 0), 2.5 * k, 3.1 * k), INK, 0.)
        if specs:
            for a in (-6.5, 6.5):
                s.line(oval(*q(a + look * 5.5, 0), 5.6 * k) + [q(a + look * 5.5 + 5.6, 0)], 1.4 * k, INK)
        if mouth == 'smile':
            s.line(oval(*q(look * 5.5, 4), 6.5 * k, 5.5 * k, 0, 25, 155, 10), 2. * k, INK if beard is None else '#fff4d8')
        elif mouth == 'open':
            s.fill(oval(*q(look * 5.5, 9), 4.2 * k, 5. * k), '#7a1c28')
        for a in (-11.5, 11.5):
            s.fill(oval(*q(a + look * 4, 6), 2.8 * k, 2.1 * k), mix(skin, '#ff5a4a', .5))
        dome = curve([q(-19, -5), q(-17, -17), q(0, -26), q(17, -17), q(19, -5)])
        if hat == 'hard':
            s.shape(dome, hatc, ink, inkc, dark=mix(hatc, '#8a3a10', .35), at=(4 * k, 0), inkg=inkg)
            s.shape(slab(*q(-24 + look * 3, -8), *q(24 + look * 3, -3), 2.4 * k), hatc, ink, inkc, inkg=inkg)
        elif hat == 'cap':
            s.shape(curve([q(-19, -5), q(-18, -16), q(-2, -23), q(17, -17), q(19, -5)]), hatc, ink, inkc, inkg=inkg)
            s.shape(curve([q(-6 + look * 16, -8), q(8 + look * 20, -9), q(16 + look * 22, -4), q(4 + look * 18, -3)], True), mix(hatc, INK, .3), ink * .8, inkc, inkg=inkg)
        elif hat == 'beanie':
            s.shape(dome, hatc, ink, inkc, inkg=inkg)
            s.shape(slab(*q(-20, -9), *q(20, -2), 3 * k), mix(hatc, '#ffffff', .35), ink * .8, inkc, inkg=inkg)
            s.shape(oval(*q(0, -28), 5 * k), mix(hatc, '#ffffff', .35), ink * .8, inkc, inkg=inkg)
        elif hat == 'sou':
            s.shape(dome, hatc, ink, inkc, inkg=inkg)
            s.shape(curve([q(-26, 1), q(-18, -8), q(0, -10), q(18, -8), q(28, 0), q(18, -2), q(0, -5), q(-18, -2)], True), hatc, ink, inkc, inkg=inkg)
        elif hat == 'band':
            s.shape([q(-18.5, -10), q(18.5, -10), q(18.5, -4), q(-18.5, -4)], hatc, ink * .7, inkc, inkg=inkg)
        elif hat == 'scarf':
            s.shape(curve([q(-19, 2), q(-17, -16), q(0, -23), q(17, -16), q(19, 2), q(12, -7), q(0, -10), q(-12, -7)], True), hatc, ink, inkc, inkg=inkg)
            s.shape([q(17, 0), q(27, 3), q(20, 9)], hatc, ink * .8, inkc, inkg=inkg)
        elif hat == 'beret':
            s.shape(curve([q(-20, -7), q(-23, -16), q(-4, -26), q(18, -20), q(19, -8), q(0, -10)], True), hatc, ink, inkc, inkg=inkg)
        elif hat == 'brim':
            s.shape(slab(*q(-13, -29), *q(13, -8), 3 * k), hatc, ink, inkc, inkg=inkg)
            s.shape(oval(*q(0, -8), 26 * k, 4.4 * k), hatc, ink, inkc, inkg=inkg)
        return dict(l=hands[0], r=hands[1], head=(hx, hy), top=q(0, -27), k=k)

    # ---- paint on a wall
    def done(s, edge=(2., 2., 2., 2.), rough=3., drips=(), spots=0, dots=('#ffffff',), thin=.5, keep=(), grain=.05, upright=False, part='paint', seed=5, extra=None, calm=None):
        """the finished picture: a border of brush strokes, thin patches where the wall looks through, runs and spots.
        edge = how far from left, top, right, bottom the paint begins, rough = how ragged; drips = (x, y, length, width[, colour]); keep = (x0, y0, x1, y1)
        rectangles that stay solid; upright = brushed up and down; extra(pen, scale) = what is painted beyond the border of the picture;
        calm = (y0, y1, k): from y0 down to y1 the light goes down to k, because people stand there"""
        W, H, q = round(s.w * s.q), round(s.h * s.q), s.q
        rg = np.random.default_rng(seed)

        def cloud(cx, cy):
            """soft noise 0..1 with cells of cx x cy units"""
            nx, ny = max(1, round(cx * q)), max(1, round(cy * q))
            a = Image.fromarray((rg.random((H // ny + 4, W // nx + 4)) * 255).astype('uint8'))
            return np.asarray(a.resize((a.width * nx, a.height * ny), Image.BICUBIC).crop((nx, ny, nx + W, ny + H))).astype('f4') / 255
        im = s.im.resize((W, H), Image.LANCZOS)
        a = np.asarray(im).astype('f4')
        hair = cloud(.35, 9.) if upright else cloud(9., .35)
        strokes = cloud(2.2, 30.) if upright else cloud(30., 2.2)
        blot = cloud(16., 13.)
        a = a * (1 + grain * (hair - .5) * 1.6 + grain * (strokes - .5) * 1.4 + grain * (blot - .5) * 1.2)[..., None]
        yy, xx = np.mgrid[0:H, 0:W].astype('f4') / q
        st = lambda v, lo, hi: np.clip((v - lo) / (hi - lo), 0, 1)
        low = 1 - (1 - calm[2]) * st(yy, calm[0], calm[1])[..., None] if calm else 1.
        a = a * (low if part != 'glow' else 1.)
        cov = np.ones((H, W), 'f4')
        rows, columns = cloud(60., 2.1), cloud(2.1, 60.)                              # every stroke of the brush ends somewhere else
        wave_x, wave_y = cloud(13., 60.), cloud(60., 13.)
        for dist, e, n1, n2 in ((xx, edge[0], rows, wave_y), (s.w - xx, edge[2], 1 - rows, wave_y), (yy, edge[1], columns, wave_x), (s.h - yy, edge[3], 1 - columns, wave_x)):
            e = e + rough * (n1 * .75 + n2 * .55 - .45)
            cov = np.minimum(cov, st(dist, e - .15, e + .35))
            dry = st(dist, e + 5.5, e)                                              # towards the border the brush runs dry
            cov = np.minimum(cov, 1 - .85 * st(dry * .62 + hair * .75, .92, 1.08))
        if thin:
            t = st(cloud(20., 15.) * .7 + cloud(6., 5.) * .3 + (hair - .5) * .5, .74, .90) * thin
            for x0, y0, x1, y1 in keep:
                t = t * (1 - st(xx, x0 - 3, x0) * st(x1 + 3 - xx, 0, 3) * st(yy, y0 - 3, y0) * st(y1 + 3 - yy, 0, 3))
            cov = cov * (1 - t)
        out = Image.fromarray(np.dstack([np.clip(a, 0, 255), cov * 255]).astype('uint8'), 'RGBA')
        lay = Image.new('RGBA', (W * 2, H * 2))
        d, z, px = ImageDraw.Draw(lay), 2 * q, im.load()
        for x, y, L, w, *c in drips:
            c = rgb(c[0]) if c else px[min(W - 1, max(0, int(x * q))), min(H - 1, max(0, int((y - .8) * q)))]
            w2 = w * .62
            d.polygon([((x - w * 1.3) * z, (y - .6) * z), ((x + w * 1.3) * z, (y - .6) * z), ((x + w2 / 2) * z, (y + w * 1.6) * z), ((x + w2 / 2) * z, (y + L) * z), ((x - w2 / 2) * z, (y + L) * z), ((x - w2 / 2) * z, (y + w * 1.6) * z)], fill=c)
            d.ellipse(((x - w / 2) * z, (y + L - w * .5) * z, (x + w / 2) * z, (y + L + w * .7) * z), fill=c)
            d.ellipse(((x - w * .28) * z, (y + L - w * .1) * z, (x - w * .02) * z, (y + L + w * .3) * z), fill=mix(c, '#ffffff', .55))
        r = random.Random(seed)
        for _ in range(spots):
            sd, e = r.randrange(4), abs(r.gauss(0, 2.2))
            x, y = ((e, r.uniform(0, s.h)), (s.w - e, r.uniform(0, s.h)), (r.uniform(0, s.w), e), (r.uniform(0, s.w), s.h - e))[sd]
            p = r.uniform(.25, .75) * (1.5 if r.random() < .12 else 1)
            d.ellipse(((x - p) * z, (y - p) * z, (x + p) * z, (y + p) * z), fill=rgb(r.choice(dots)))
        if extra:
            extra(d, z)
        lay = lay.resize((W, H), Image.LANCZOS)
        if part == 'glow':
            m = np.asarray(s.gl.resize((W, H), Image.LANCZOS)).astype('f4') * low * cov[..., None] * (1 - np.asarray(lay)[..., 3:].astype('f4') / 255)
            return Image.fromarray(np.clip(m, 0, 255).astype('uint8'))
        out.alpha_composite(lay)
        return out

    def sign(s, x, y, c='#fff4d8', cap=5.4, rot=-3., ink=.9, g=None):
        s.text("KIKI '88", HAND, cap, x, y, c, ink, rot=rot, g=g)


# ================================================================================================= onto the wall
def coat(mat, path, rect, d=0., relief=.5, ref='#808080', rough=.5, glow=None, power=1., body=1., bricks=None):
    """a copy of the wall's own material with the picture painted over it, for a thin sheet just in front of that wall (or its ribs once more).
    Bumps, joints and lost pieces are the wall's; its light and dark come through the paint by `relief` (ref = the colour that counts as neither);
    where there is no paint the sheet is see-through. rect = x0, x1, y0, y1 of the picture in world units on a wall at depth d; glow = picture of what
    shines by itself, power = how much, body = how much of the room's light the paint gives back (ultraviolet colours: little);
    bricks = (length, height) of the bricks underneath in metres: pale mortar does not show through by itself, so its joints are drawn into the paint"""
    m = mat.copy()
    m.name = 'mural'
    s = Sh.__new__(Sh)
    s.m, s.t, s._uv, s._pos = m, m.node_tree, None, None
    Sh.idx += 1
    m.pass_index = Sh.idx
    b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')
    x0, x1, z0, z1, p = X(rect[0]), X(rect[1]), Z(rect[3], d), Z(rect[2], d), s.xyz(s.pos())
    uv = s.vec(s.ma('DIVIDE', s.sub(p[0], x0), x1 - x0), s.ma('DIVIDE', s.sub(p[2], z0), z1 - z0))

    def pic(f):
        n = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
        n.image = image(f)
        s.set(n.inputs[0], uv)
        return n.outputs
    col, cover = pic(path)[:2]
    old, k = b.inputs['Base Color'], 1.
    if old.links and relief:
        bw = s.n('ShaderNodeRGBToBW')
        s.set(bw.inputs[0], old.links[0].from_socket)
        r = lin(ref)
        k = s.mn(s.mx(s.ma('DIVIDE', bw.outputs[0], .2126 * r[0] + .7152 * r[1] + .0722 * r[2]), .30), 1.35)
        k = s.mixf(relief, 1., k)
    if bricks:
        r, j = s.bricks(s.warp(s.uv(), 9., .018, 2), *bricks)                     # the same call as in scn.shade.brick()
        k = s.mul(k, s.mul(s.sub(1., s.mul(j, .62)), s.mixf(r, .84, 1.12)))
    col = s.times(col, s.mul(k, body))
    s.set(old, col)
    for n, v in (('Roughness', rough), ('Metallic', 0.)):
        for l in list(b.inputs[n].links):
            s.t.links.remove(l)
        b.inputs[n].default_value = v
    s.set(b.inputs['Alpha'], cover)
    if glow:
        s.set(b.inputs['Emission Color'], s.times(pic(glow)[0], k))
        b.inputs['Emission Strength'].default_value = power
        m.cycles.emission_sampling = 'NONE'
    return m


def spread(rect, d, mat, name='mural sharp flat'):
    """the thin sheet for a flat wall: 12 mm in front of it"""
    g = G(name)
    g.quad(X(rect[0]), X(rect[1]), Z(rect[3], d - .012), Z(rect[2], d - .012), d - .012, mat)
    return g.build()


# ================================================================================================= 1. IRON HEARTS, 180 x 148 (Bay 2)
FURNACE, AMBER, SUN, PALE, CREAM, BLUE, NAVY, PLUM = '#f0641c', '#ffa028', '#ffd23c', '#fff0b4', '#fff6dc', '#1f5cb4', '#17336e', '#4a2250'
SKIN, SKIN2, BROWN = '#e6a878', '#c67c50', '#5a2a16'


def _works(s, x, base, sd):
    """the works on one side: stacks, a saw-tooth roof, a furnace; sd = -1 left, 1 right"""
    X_ = lambda a: x + sd * a
    lit, wall, dark = '#ffd84a', '#6a2c5e', PLUM
    for a, w, top, bands in ((10, 9, 28, 3), (24, 6.5, 44, 0)):                       # stacks
        P = [(X_(a - w / 2), base), (X_(a - w * .40), top), (X_(a + w * .40), top), (X_(a + w / 2), base)]
        s.shape(P, wall, 1.1, dark='#4a2250', at=(2.4 * sd, 0))
        s.shape(slab(min(X_(a - w * .56), X_(a + w * .56)), top - 1.6, max(X_(a - w * .56), X_(a + w * .56)), top + 1.8), wall, .9)
        for b in range(bands):
            with s.clip(P):
                s.fill(slab(x - 60, top + 5 + b * 6, x + 60, top + 8 + b * 6), CREAM if b % 2 == 0 else '#e0342a')
        s.line(P + [P[0]], 1.1)
    P = [(X_(0), base)] + [q for i in range(5) for q in ((X_(i * 11), 76), (X_(i * 11 + 2), 64), (X_(i * 11 + 11), 76))] + [(X_(55), base)]
    s.shape(P, dark, 1.1)                                                            # the long shed
    for i in range(5):
        s.shape([(X_(i * 11 + 3.2), 68.4), (X_(i * 11 + 8.6), 74.6), (X_(i * 11 + 3.2), 74.6)], lit, .6)


def _puff(s, x, y, r, c=CREAM):
    s.shape(curve([(x - r, y + r * .3), (x - r * .75, y - r * .55), (x - r * .1, y - r * .9), (x + r * .7, y - r * .6), (x + r * 1.05, y + r * .2), (x + r * .4, y + r * .75), (x - r * .5, y + r * .75)], True), c, .9, dark='#f0c8a0', at=(r * .35, r * .35))


def _ingot(s, x, y, a):
    s.shape(turn(star(x, y, 15.5, 9.5, 12), a, x, y), '#ffc23a', 0)
    P = turn([(x - 10.5, y + 4.4), (x - 8.2, y - 4.2), (x + 8.2, y - 4.2), (x + 10.5, y + 4.4)], a, x, y)
    s.shape(P, '#ff5a14', 1.2)
    s.fill(turn([(x - 8.2, y + 3.), (x - 7., y - 3.), (x + 7., y - 3.), (x + 8.2, y + 3.)], a, x, y), '#ffd23c')
    s.fill(turn([(x - 6., y + 1.2), (x - 5.4, y - 2.2), (x + 4.6, y - 2.2), (x + 4.6, y + 1.2)], a, x, y), '#fffbe2')


def _hank(s, cx=90.):
    """larger than life. The moustache is from the old crew photograph over his counter; the paper hat stays on, under the helmet"""
    M = lambda P: [(2 * cx - p[0], *p[1:]) for p in P]
    # white T-shirt, thick forearms, the apron
    body = curve([(cx, 77), (cx + 16, 80), (cx + 33, 86), (cx + 39, 100), (cx + 38, 124), (cx + 40, 150), (cx - 40, 150), (cx - 38, 124), (cx - 39, 100), (cx - 33, 86), (cx - 16, 80)], True)
    s.shape(body, '#f7f6f0', 1.5, dark='#bcc8de', at=(3.4, 1.))
    for sd in (-1, 1):
        s.line([(cx + sd * 13, 80), (cx + sd * 19, 104)], 7.6)
        s.line([(cx + sd * 13, 80), (cx + sd * 19, 104)], 5.4, '#f6dea0')
    s.shape(curve([(cx - 21, 102), (cx, 103.5), (cx + 21, 102), (cx + 24, 124), (cx + 27, 150), (cx - 27, 150), (cx - 24, 124)], True), '#f6dea0', 1.3, dark='#dfb46a', at=(3., 0))
    for x, y, r in ((cx - 15, 109, 1.5), (cx - 17, 113.5, .9), (cx + 17.5, 122, 1.7)):               # stew. Since Monday
        s.fill(oval(x, y, r * 1.2, r), '#c8742c')
    # hair, ears, face
    for P in ([(cx - 26, 40), (cx - 29.5, 47), (cx - 26.5, 54), (cx - 28, 60), (cx - 21, 62), (cx - 18, 40)],):
        for Q in (P, M(P)):
            s.shape(curve(Q, True), BROWN, 1.2)
    for sd in (-1, 1):
        s.shape(oval(cx + sd * 24.6, 54, 4.2, 6.2), SKIN2, 1.2)
        s.line(curve([(cx + sd * 25.6, 51.2), (cx + sd * 23.4, 53), (cx + sd * 25, 56)]), .8)
    face = curve([(cx - 23, 38), (cx - 24, 52), (cx - 22, 64), (cx - 15.5, 75), (cx - 6, 80.4), (cx + 6, 80.4), (cx + 15.5, 75), (cx + 22, 64), (cx + 24, 52), (cx + 23, 38)], True)
    s.shape(face, SKIN, 1.5, dark=SKIN2, at=(3.6, 1.6))
    with s.clip(face):
        s.fill(curve([(cx - 26, 66), (cx - 14, 69), (cx, 66), (cx + 14, 69), (cx + 26, 66), (cx + 20, 88), (cx - 20, 88)], True), '#bd8564')       # he shaves on Sundays
        for sd in (-1, 1):
            s.fill(oval(cx + sd * 15.5, 61, 5., 3.7), '#f08a62')
    s.line(curve([(cx - 6, 75), (cx, 76.6), (cx + 6, 75)]), 1.4, '#7a2c20')
    # eyes, turned to heaven like a saint's
    for sd in (-1, 1):
        e = oval(cx + sd * 9.6, 51.4, 5.4, 5.8)
        s.shape(e, '#ffffff', 1.1)
        with s.clip(e):
            s.fill(oval(cx + sd * 9.6 + .4, 49.4, 3.5, 3.7), '#7a4420')
            s.fill(oval(cx + sd * 9.6 + .4, 49.2, 2., 2.2), INK)
            s.fill(oval(cx + sd * 9.6 - .8, 47.8, 1.05), '#ffffff')
        s.line(oval(cx + sd * 9.6, 51.4, 5.4, 5.8, 0, 190, 350, 20), 1.5)
        s.line(curve([(cx + sd * 5.4, 58.4), (cx + sd * 9.6, 59.4), (cx + sd * 13.8, 58)]), .7, '#a05a3a')
        s.limb([(cx + sd * 3.6, 44.4), (cx + sd * 9, 42.4), (cx + sd * 17, 44.8)], [2.6, 3.8, 1.8], '#4a1e10', .3)
    # the moustache of all moustaches
    spine = [(cx, 64.5), (cx + 9, 66.4), (cx + 21, 70), (cx + 33, 69.6), (cx + 42, 62.5), (cx + 44.6, 53.6), (cx + 40.4, 47.6), (cx + 35.4, 50.4), (cx + 37.2, 54.8)]
    ws = [6.5, 11., 11.4, 8.6, 5.6, 3.9, 2.9, 2.3, 1.6]
    for Q in (spine, M(spine)):
        s.limb(Q, ws, '#6e3018', 1.5)
    for Q in (spine, M(spine)):
        s.limb(Q, ws, '#6e3018', 0)
        sg = 1 if Q is spine else -1
        for off, c, a, b, w in ((-2.6, '#b8602c', 1, 6, 1.5), (.1, '#8f4420', 1, 6, 1.1), (2.6, '#4a1c10', 1, 5, 1.4)):
            s.brush([(p[0] + sg * off * .15, p[1] + off * ws[i] / 11.4) for i, p in list(enumerate(Q))[a:b]], w, c, (.2, .1))
    s.shape(curve([(cx - 6.8, 61.5), (cx - 5.2, 56.5), (cx - 2.8, 53), (cx + 2.8, 53), (cx + 5.2, 56.5), (cx + 6.8, 61.5), (cx + 3.4, 65), (cx - 3.4, 65)], True), '#ee9468', 1.2, dark='#cf6a48', at=(1.8, 1.4))
    s.fill(oval(cx - 2.2, 57.6, 1.7, 1.2, -30), '#ffd2b0')
    # the paper hat of the canteen, and over it the helmet with the goggles
    s.shape(curve([(cx - 24.6, 43), (cx - 25, 37), (cx, 34), (cx + 25, 37), (cx + 24.6, 43), (cx, 40.6)], True), '#ffffff', 1.1)
    for i in range(-5, 6):
        s.line([(cx + i * 4.4, 38.4 + abs(i) * .3), (cx + i * 4.4, 40.4 + abs(i) * .34)], .5, '#aab4c8')
    dome = curve([(cx - 27, 36.5), (cx - 26.4, 28), (cx - 20.5, 20.6), (cx - 10, 16.8), (cx, 15.8), (cx + 10, 16.8), (cx + 20.5, 20.6), (cx + 26.4, 28), (cx + 27, 36.5)])
    s.shape(dome, '#ffcc18', 1.5, dark='#e8900c', at=(5., 0), lit='#fff08a', la=(1.6, 1.5))
    s.shape(curve([(cx - 4.4, 37), (cx - 4., 24), (cx - 2.6, 15.6), (cx + 2.6, 15.6), (cx + 4., 24), (cx + 4.4, 37)]), '#ffe04a', 1.)
    s.shape(curve([(cx - 32.5, 36.4), (cx - 27, 34), (cx, 32), (cx + 27, 34), (cx + 32.5, 36.4), (cx + 27, 39.4), (cx, 37.8), (cx - 27, 39.4)], True), '#ffcc18', 1.4, dark='#e8900c', at=(0, 1.6))
    s.limb([(cx - 26.4, 30), (cx - 12, 27.4), (cx, 26.8), (cx + 12, 27.4), (cx + 26.4, 30)], 4.4, '#7a3a24', 1.)
    for sd in (-1, 1):
        x, y = cx + sd * 10.8, 27.
        s.shape(oval(x, y, 9.), '#c8862a', 1.4, dark='#8a5418', at=(1.6, 1.4), lit='#ffd86a', la=(1.2, 1.2))
        g = oval(x, y, 6.4)
        s.shape(g, '#36c0c8', 1.1)
        with s.clip(g):
            s.fill(oval(x, y + 6.4, 9, 5.), '#ff8a1e')                                 # the furnace, twice
            for a, b in ((-3.4, 3.2), (.2, 4.6), (3.6, 2.6)):
                s.fill(curve([(x + a - 1.5, y + 3.), (x + a, y + 2.6 - b), (x + a + 1.5, y + 3.)]), '#ffe06a')
            s.fill(turn([(x - 5, y - 4.6), (x - 2.6, y - 5.8), (x - 5., y + .6), (x - 6.4, y - .8)], 0, x, y), '#eaffff')
        s.line(g + [g[0]], 1.1)
    s.limb([(cx - 2., 26.6), (cx, 25.8), (cx + 2., 26.6)], 2.2, '#c8862a', .8)


def _fist(s, x, y, sd):
    """a hand like a shovel round something upright"""
    s.shape(curve([(x - 7.4, y - 5), (x - 2, y - 7.4), (x + 5, y - 6.8), (x + 8, y - 1), (x + 6.6, y + 6.4), (x - 1, y + 8), (x - 7.4, y + 5.4)], True), SKIN, 1.4, dark=SKIN2, at=(2., 1.4))
    for i in range(3):
        s.line(curve([(x - 6.8 + 1.4 * sd, y - 2.6 + i * 3.5), (x - .6 + 1.4 * sd, y - 3. + i * 3.5), (x + 3.4 + 1.4 * sd, y - 2. + i * 3.5)]), .9)
    s.shape(oval(x - 1.6 * sd, y - 7., 4.6, 2.7, -14 * sd), SKIN, 1.1)


@art2d.cached
def _iron(v):
    s = Sheet(180, 148, 8, FURNACE, 3)
    cx, cy = 90, 53
    s.rays(cx, cy, 22, '#ff8a22', a0=.06)
    with s.clip(oval(cx, cy, 71, 69)):
        s.fill(oval(cx, cy, 75), AMBER)
        s.rays(cx, cy, 22, SUN, a0=.06)
    for sd in (-1, 1):
        _works(s, 90 + sd * 92, 104, -sd)
    _puff(s, 19, 23, 6.), _puff(s, 27.5, 15, 7.6), _puff(s, 41, 9.5, 5.4)
    for x, y, w in ((158, 36, 7.), (152, 26.5, 9.5), (160.5, 13.5, 14.)):              # one of the stacks is in love
        s.shape(heart(x, y, w, w * .9), CREAM, 1., dark='#f0c8a0', at=(1.2, 1.))
    _puff(s, 173, 21, 5.4)
    # the gear for a halo
    n, P = 22, []
    for i in range(n):
        a = math.tau * i / n
        for r, e in ((46.6, -.5), (51.4, -.29), (51.4, .29), (46.6, .5)):
            b = a + e * math.tau / n * .92
            P.append((cx + r * math.cos(b), cy + r * math.sin(b)))
    s.shape(P, '#ffc21c', 1.6, dark='#e8860e', at=(2.2, 2.))
    s.shape(oval(cx, cy, 37.6), '#fff0ae', 1.3)
    with s.clip(oval(cx, cy, 37.6)):
        s.rays(cx, cy, 22, '#ffffff', a0=.06)
    s.line(oval(cx, cy, 37.6) + [(cx + 37.6, cy)], 1.3)
    s.letters('BELLWETHER WORKS', BOLD, 5.3, along(oval(cx, cy, 39.6, 39.6, 0, 196, 344, 80)), '#8a1c22', 0, gap=.82)
    # forearms
    for sd in (-1, 1):
        s.limb([(cx + sd * 48, 113), (cx + sd * 62, 119), (cx + sd * 66, 106), (cx + sd * 56, 78)], [15, 17.5, 18.5, 12.5], SKIN, 1.5)
        s.brush([(cx + sd * (72.6 if sd > 0 else 60), 108), (cx + sd * (69.6 if sd > 0 else 56.6), 98), (cx + sd * (63.6 if sd > 0 else 51.6), 86)], 3.2, SKIN2)
        s.limb([(cx + sd * 30, 95), (cx + sd * 49, 113.5)], [23, 22], '#f7f6f0', 1.5)
    _hank(s, cx)
    # tongs with the ingot, and the soup ladle out of the canteen, full of iron
    for P in ([(31, 82), (32.6, 60), (39, 44), (41.6, 35), (36.4, 28.5)], [(40, 82), (39.4, 60), (34, 45), (28.6, 37), (30.5, 28.5)]):
        s.limb(P, [2.6, 2.8, 3., 2.8, 2.2], '#5f7394', 1.1)
    s.shape(oval(36.6, 49.4, 2.5), '#c4d2e8', 1.)
    _ingot(s, 34, 27, -12)
    _fist(s, 35.4, 70.5, 1)
    s.limb([(145.5, 88), (145.5, 58), (146.4, 42)], [3.2, 3.2, 3.2], '#8ea2c0', 1.1)
    s.limb([(159.6, 38.4), (161.8, 41), (162, 50), (161.8, 61)], [3., 4.4, 2.6, 4.2], '#ff7a18', 1.)
    s.limb([(160, 38.8), (161.8, 42), (162, 52)], [1.4, 2., 1.], '#ffe680', 0)
    s.shape(curve([(137.6, 37), (139, 45), (146, 50.6), (154.4, 50.6), (161, 45), (162.4, 37)]), '#6f84a6', 1.4, dark='#46587a', at=(3., 1.))
    s.shape(oval(150, 37, 12.6, 3.8), '#ff7a18', 1.3)
    s.fill(oval(149, 36.6, 9.4, 2.3), '#ffe04a'), s.fill(oval(147.4, 36.2, 5., 1.2), '#fffbe2')
    _fist(s, 145.6, 70.5, -1)
    for x, y, r in ((20, 14, 2.2), (47, 17, 2.6), (52, 28, 1.6), (18, 36, 1.7), (136, 24, 2.4), (166.5, 31, 1.6), (166.5, 68, 1.7), (156, 58, 1.5)):
        s.fill(star(x, y, r * 1.5, r * .5, 4), '#fffbe2')
    # the heart
    s.shape(star(cx, 113.6, 20.5, 14.5, 16, .1), '#ff9a24', 0), s.shape(star(cx, 113.6, 16.5, 12., 16), SUN, 0)
    s.shape(heart(cx, 113.4, 25, 22.5), '#d8261a', 1.5), s.fill(heart(cx, 113., 21, 18.6), '#ff7a18')
    s.fill(heart(cx - .5, 112.4, 15.6, 13.4), SUN), s.fill(heart(cx - 1.2, 111.8, 9., 7.6), '#fffbe2')
    # the ribbon
    mid = curve([(4, 87.6), (32, 91.2), (62, 90.4), (90, 89), (118, 90.4), (148, 91.2), (176, 87.6)])
    for sd in (-1, 1):
        T = [(90 + sd * 66, 91), (90 + sd * 88, 90), (90 + sd * 83, 99.4), (90 + sd * 88, 109), (90 + sd * 66, 107.4)]
        s.shape(T, NAVY, 1.4)
    R_ = [(x, y - 11) for x, y in mid] + [(x, y + 11) for x, y in mid[::-1]]
    s.shape(R_, BLUE, 1.6, dark=NAVY, at=(0, 3.))
    s.line([(x, y - 8.8) for x, y in mid[2:-2]], .7, '#8ed0ff'), s.line([(x, y + 8.8) for x, y in mid[2:-2]], .7, '#8ed0ff')
    s.letters('IRON HEARTS', BOLD, 15.2, along([(x, y + 7.7) for x, y in mid]), [(.52, CREAM), (1, SUN)], 1.3, drop=(1.3, 1.6, INK), gap=.25, jig=.35)
    # somebody has to wax it
    y = 61.4
    f = s.folk(123.5, y + 1.6, 17, '#2f7a4c', '#3a3a5a', hat='hard', hatc='#ffffff', arms=((-6, 30), (24, -26)), look=.8, ink=.6)
    s.line([f['r'], (131.6, 46.4)], .8), s.shape(slab(129.6, 44.6, 133.8, 47.2, .6, -20), '#ffffff', .6)
    s.line([(50.4, 79.4), (44.2, 53.6)], .9), s.line([(54.6, 79.4), (48.2, 52.8)], .9)
    for i in range(7):
        s.line([(50 - i * .9, 77 - i * 3.6), (53.9 - i * .9, 76.8 - i * 3.6)], .7)
    f = s.folk(49.8, 70.4, 17, '#d8402e', '#3a3a5a', skin='#8a5434', hat='hard', hatc='#5ac8e8', arms=((-10, -34), (12, 4)), look=-.4, ink=.6)
    # the crew, trays first
    s.fill(slab(-2, 139, 182, 150), '#7a2a3a')
    stew = lambda x, y, w=9.: (s.shape(slab(x - w, y, x + w, y + 1.9, .8), '#c8d2de', .6), s.shape(curve([(x - 4, y - 3.6), (x + 4, y - 3.6), (x + 2.6, y), (x - 2.6, y)]), '#ffffff', .6), s.fill(oval(x, y - 3.6, 3.7, 1.2), '#ff8a1e'), s.brush([(x - .8, y - 5.4), (x + .8, y - 7.6), (x - .6, y - 10)], .9, CREAM))
    s.folk(8, 143.0, 27, '#e8a020', hat='hard', hatc='#e0342a', arms=((-4, 30), (16, 14)), look=.5), stew(13.6, 128.0, 6.5)
    s.folk(26, 143.4, 31, '#c8322a', skin='#8a5434', hat='scarf', hatc='#ffd23c', arms=((-12, 18), (12, 18)), look=.3), stew(26, 130.6)
    s.folk(44, 143.0, 25, '#3a86c8', skin='#f0c090', hat='hard', hatc='#ffffff', arms=((-10, 6), (14, 6)), look=.6, beard='#d8d4cc'), stew(46, 127.0, 6.5)
    s.folk(60.5, 143.4, 29, '#3a9a5a', skin='#c88a5a', hat='hard', hatc='#ffc81e', arms=((-10, 24), (20, -8)), look=.8)
    s.folk(121, 143.4, 30, '#e87a2a', skin='#f0c090', hair='#a84a20', hat='bun', arms=((-18, -10), (10, 26)), look=-.8, dress=True)
    s.folk(137, 143.0, 21, '#8a4ab0', skin='#8a5434', hat='hard', hatc='#ffc81e', arms=((-12, 10), (12, 10)), look=-.6), stew(136.5, 133.4, 6.)
    s.folk(151, 143.4, 32, '#2a6ab0', skin='#c88a5a', hat='hard', hatc='#e0342a', arms=((-14, 12), (12, 28)), look=-.6, beard='#3a2418'), stew(147, 127.8, 6.5)
    # what the canteen has on today
    s.shape(curve([(72, 128), (71, 138), (77, 146.5), (103, 146.5), (109, 138), (108, 128)]), '#46506e', 1.5, dark='#2c3450', at=(4., 0), lit='#7c8cb0', la=(1.4, 0))
    s.shape(oval(90, 128, 18.6, 4.4), '#ff7a18', 1.4), s.fill(oval(88.8, 127.8, 14, 2.8), SUN), s.fill(oval(86, 127.4, 7, 1.4), '#fffbe2')
    s.text('IRON STEW', BOLD, 5.8, 90, 138, CREAM, .6, w=32)
    s.sign(160.4, 136.6, rot=-7, cap=5.2)
    return s.done((1.5, 1.5, 1.5, 3.), 3., [(13, 107, 11, 1.7, NAVY), (45, 101.4, 12, 1.6, NAVY), (127, 101.6, 9, 1.4, NAVY), (147, 102, 15, 1.7, NAVY), (99.4, 120, 7, 1.3, '#ff7a18'), (82, 118, 6, 1.1, '#ff7a18'), (168, 106, 8, 1.4, NAVY)], 60, (FURNACE, SUN, BLUE, CREAM, FURNACE), .45,
                  [(40, 12, 140, 104), (4, 76, 176, 102), (68, 98, 112, 130)], .06, upright=True, seed=11)


def iron_hearts():
    """Bay 2, 180 x 148 units: Saint Hank of the canteen, his crew, and the best thing Kiki has ever painted"""
    return _iron(V)


# ================================================================================================= 2. STARLIGHT NEVER SLEEPS, 315 x 75 (Arcade Row)
NIGHT, VIOLET, MAG, PINK, ORANGE, YELLOW, LIME, CYAN, SKY, WHITE = '#170b40', '#35187c', '#6a2098', '#ff3fa8', '#ff8a2a', '#fff04a', '#b4ff3c', '#38f0ff', '#3f7aff', '#fdf4ff'


def _note(s, x, y, k, c, two=False):
    for i in range(2 if two else 1):
        s.fill(oval(x + i * 5.4 * k, y - i * .8 * k, 1.9 * k, 1.4 * k, -20), c, 1.)
        s.line([(x + (1.6 + i * 5.4) * k, y - i * .8 * k), (x + (1.6 + i * 5.4) * k, y - (6.4 + i * .8) * k)], .75 * k, c, 1.)
    s.line([(x + 1.6 * k, y - 6.4 * k), (x + (7 if two else 4.) * k, y - (7.2 if two else 4.8) * k)], 1.5 * k, c, 1.)


def _moon(s, x, y, r):
    """the only one in this street who would like to go to bed"""
    k = r / 14
    P = lambda a, b: (x + a * k, y + b * k)
    s.fill(oval(x, y, r * 1.34), '#4a2a9c', .12)
    s.shape(oval(x, y, r), '#fff2a6', 1.2, CYAN, dark='#ffc45a', at=(3.4 * k, 2.4 * k), g=.72, inkg=1.)
    for a, b, q in ((-9, 5, 1.6), (8.4, 7.4, 1.3), (-6, 10, 1.)):
        s.fill(oval(*P(a, b), q * k, q * k * .8), '#f0c060', .5)
    for sd in (-1, 1):
        s.brush([P(sd * 9, -2.4), P(sd * 5.8, -.2), P(sd * 2.6, -2.2)], 1.5 * k, INK)
        s.brush([P(sd * 9.4, -6.8), P(sd * 6, -8.4), P(sd * 3., -7)], 1.1 * k, INK)
        s.fill(oval(*P(sd * 9.4, 2.8), 2.1 * k, 1.4 * k), '#ff7ab0', .7)
    s.shape(oval(*P(0, 6.6), 4.1 * k, 5.2 * k), '#4a1040', .9, INK, g=.05)
    s.fill(oval(*P(0, 9.6), 2.8 * k, 1.9 * k), PINK, .7)
    s.fill([P(11.4, -.4), P(12.8, 2.6), P(10.6, 2.8)], CYAN, .9)                      # a tear, from the yawning
    cap = curve([P(-13.6, -5.4), P(-9, -13.5), P(2, -19), P(12, -16), P(17.6, -7), P(18.4, -.4), P(14.6, -6.4), P(8.6, -9.4), P(0, -9.8), P(-7, -8.6)], True)
    s.shape(cap, PINK, 1., INK, dark='#c81e86', at=(2 * k, 1.4 * k), g=.6)
    s.limb([P(-14.2, -4.6), P(-7, -8.6), P(1, -9.8), P(9, -9), P(14, -6)], 3. * k, WHITE, .8, g=.6)
    s.shape(star(*P(18.2, 1.6), 4.4 * k, 2. * k, 5), YELLOW, .7, INK, g=1.)


def _cat(s, x, y, h):
    """in charge of the night. x, y = where it sits"""
    k = h / 20
    P = lambda a, b: (x + a * k, y + b * k)
    s.limb([P(5, -2), P(11, -1), P(12.5, 4), P(10, 8.5)], [2.6 * k, 2.4 * k, 2.2 * k, 1.8 * k], '#2c1660', .75, CYAN, inkg=1.)
    s.shape(curve([P(-6, 0), P(-6.4, -6), P(-3.4, -11), P(3.4, -11), P(6.4, -6), P(6, 0)], True), '#2c1660', .8, CYAN, inkg=1.)
    s.shape(curve([P(-7.4, -11.5), P(-6.8, -15)]) + [P(-6.6, -21.4), P(-2.6, -17.8), P(2.6, -17.8), P(6.6, -21.4)] + curve([P(6.8, -15), P(7.4, -11.5), P(4, -7.6), P(-4, -7.6)]), '#2c1660', .8, CYAN, inkg=1.)
    for sd in (-1, 1):
        s.shape([P(sd * .7, -14.8), P(sd * 7.8, -15.2), P(sd * 7., -11.4), P(sd * 4, -10.4), P(sd * 1.2, -11.8)], PINK, .75, YELLOW, g=.9, inkg=1.)
        s.fill([P(sd * 2.2 - .6, -14), P(sd * 2.2 + 1., -14), P(sd * 2.2 + .2, -12.2)], WHITE, 1.)
        s.line([P(sd * 3, -9.2), P(sd * 9.4, -8.6)], .5, WHITE, .8)
    s.fill([P(-1.1, -10), P(1.1, -10), P(0, -8.8)], PINK, 1.)
    s.shape(oval(*P(-2.6, -.4), 2.5 * k, 1.5 * k), '#3a2078', .6, CYAN, inkg=.9), s.shape(oval(*P(2.8, -.4), 2.5 * k, 1.5 * k), '#3a2078', .6, CYAN, inkg=.9)


@art2d.cached
def _starlight(v, part):
    s = Sheet(315, 75, 7, NIGHT, 4, glow=True)
    r, s.g = random.Random(12), .05
    s.rays(219, 19, 30, '#22105a', a0=.05)
    s.fill([(-2, 36)] + curve([(0, 35), (50, 31), (120, 37), (180, 32), (250, 37), (317, 31)]) + [(317, 80), (-2, 80)], VIOLET)
    s.fill([(-2, 50)] + curve([(0, 48), (60, 45), (130, 50), (200, 45), (270, 49), (317, 44)]) + [(317, 80), (-2, 80)], MAG)
    for i in range(64):
        x, y, q = r.uniform(3, 312), r.uniform(2, 36), r.choice((.5, .6, .8, 1.5, 2.2))
        s.fill(star(x, y, q, q * .3, 4) if q > 1 else oval(x, y, q * .7, None, n=10), r.choice((WHITE, WHITE, '#ffd0f0', '#c0f4ff')), .9)
    # the skyline, every edge a tube
    x, i = -5., 0
    while x < 318:
        w, top = r.uniform(11, 19), r.uniform(29, 45)
        c = (CYAN, PINK, LIME, '#a86aff', ORANGE)[i % 5]
        P = [(x, 80), (x, top), (x + w, top), (x + w, 80)] if i % 3 else [(x, 80), (x, top + 4), (x + w * .28, top + 4), (x + w * .28, top), (x + w * .72, top), (x + w * .72, top + 4), (x + w, top + 4), (x + w, 80)]
        s.shape(P, '#241058', .6, c, inkg=.8)
        for b in range(int(top + 7), 70, 5):
            for a in range(int((w - 3) / 3.6)):
                if r.random() < .5:
                    s.fill(slab(x + 2.4 + a * 3.6, b, x + 4.4 + a * 3.6, b + 2.7), r.choice((YELLOW, '#ffb84a', CYAN, PINK)), .6)
        x, i = x + w + .8, i + 1
    s.fill(slab(-2, 70.4, 317, 77), '#12082e')                                        # the street, wet as ever
    for _ in range(70):
        x, y = r.uniform(0, 312), r.uniform(71.4, 74.6)
        s.line([(x, y), (x + r.uniform(3, 10), y)], .6, r.choice((PINK, CYAN, YELLOW, '#a86aff')), .5)
    # the Starlight
    s.shape(slab(10, 40, 114, 71), '#4a1a8e', 1., PINK, inkg=.9)
    for a in (16, 92):
        s.shape(slab(a, 48.5, a + 16, 66), '#22104e', .8, CYAN, inkg=.9)
        s.fill(slab(a + 2, 50.5, a + 14, 64), PINK if a < 50 else LIME, .5)
        s.shape(star(a + 8, 57, 5.6, 2.4, 5), YELLOW, 0, g=.8)
    s.shape(slab(42, 47, 82, 71), '#ffe06a', .9, ORANGE, g=.6, inkg=1.)
    for a in (43.6, 63):
        s.shape(slab(a, 49, a + 17.4, 71), '#ff9a3a', .7, INK, g=.45), s.fill(oval(a + 8.7, 56, 4.6, 5.), '#fff4b0', .8)
    s.shape([(3, 33), (121, 33), (116, 46.6), (8, 46.6)], '#ff2f9a', 1.1, INK, dark='#b0187a', at=(0, 2.), g=.55)
    s.shape([(9, 35.4), (115, 35.4), (112, 44.2), (12, 44.2)], '#fff6c0', .8, INK, g=.72)
    s.text('OPEN TILL THE MOON GOES HOME', CAPS, 6.1, 62, 39.9, '#5a1080', 0, gap=.45, w=96, g=0.)
    for i in range(30):
        s.fill(oval(5 + i * 3.93, 34.2, .8, None, n=12), YELLOW, 1.), s.fill(oval(9.6 + i * 3.62, 45.4, .8, None, n=12), YELLOW, 1.)
    s.g = .34
    kw = dict(ink=.75, inkg=.9)
    s.folk(20, 71.6, 21, PINK, '#3a2a8a', '#e8a8c8', '#3a1450', arms=((-8, 26), (18, -22)), look=.5, inkc=CYAN, hat='bun', dress=True, **kw)
    s.folk(33, 71.8, 22.5, LIME, '#2a2a7a', '#8a4a8a', '#1a0a30', arms=((-14, 20), (9, 30)), look=.4, inkc=PINK, hat='beret', hatc=ORANGE, **kw)
    s.folk(98, 71.8, 21.5, ORANGE, '#3a2a8a', '#c87ab0', '#1a0a30', arms=((-12, 24), (16, -24)), look=-.5, inkc=CYAN, hat='brim', hatc=SKY, **kw)
    s.folk(110, 71.6, 20, CYAN, '#4a2a9a', '#e8a8c8', '#ff8a2a', arms=((-16, -6), (10, 26)), look=-.5, inkc=PINK, long_=True, **kw)
    # a roof, a lamp on him, and the man with the saxophone
    s.fill(oval(129, 30, 17.5), '#5a3ae0', .30), s.fill(oval(129, 30, 14.5), '#7a5aff', .42)
    s.shape(slab(117.6, 46.6, 141.4, 71), '#2a125e', .9, CYAN, inkg=.9)
    s.shape(slab(115.8, 44.6, 143.2, 47.4, .6), '#4a2a9c', .8, CYAN, inkg=.9)
    for a, b in ((121, 51), (128, 51), (135, 51), (121, 59), (135, 59), (128, 66)):
        s.fill(slab(a, b, a + 3.4, b + 4.4), (YELLOW, PINK)[(a + b) % 2], .7)
    f = s.folk(126.6, 45, 36, SKY, '#241a6a', '#8a4a8a', '#1a0a30', arms=((26, 10), (8, 20)), look=.7, inkc=PINK, hat='brim', hatc=PINK, mouth='', ink=.9, inkg=1.)
    s.limb([(130.6, 15.6), (134.4, 17.4), (136.4, 24), (135.8, 32.4), (138.8, 36), (143.2, 32.6), (145.2, 26.6)], [1.4, 1.8, 2.6, 3.8, 5., 5.6, 8.2], YELLOW, .9, INK, g=.95)
    s.fill(oval(145.8, 25.8, 4.1, 1.7, -28), '#ff9a2a', .8)
    for i in range(4):
        s.fill(oval(136.4 - i * .1, 23 + i * 2.7, .75, None, n=12), PINK, 1.)
    s.shape(oval(*f['l'], 2.5), '#8a4a8a', .7, PINK, inkg=1.), s.shape(oval(134.4, 30.4, 2.5), '#8a4a8a', .7, PINK, inkg=1.)
    # who dances
    cols = (PINK, CYAN, YELLOW, LIME, ORANGE)
    for j, (y0, y1) in enumerate(((64.6, 67.2), (67.2, 70.4), (70.4, 75))):
        for i in range(9):
            q = lambda a, y: 175 + (a - 4.5) * (7.4 + (y - 64.6) * .22)
            s.shape([(q(i, y0), y0), (q(i + 1, y0), y0), (q(i + 1, y1), y1), (q(i, y1), y1)], cols[(i * 2 + j * 3) % 5], .5, INK, g=.5)
    s.line([(173.5, 28), (173.5, 33)], .6, WHITE, .8)
    s.shape(oval(173.5, 37.6, 5.2), '#c8d8ff', .8, INK, g=.7)
    with s.clip(oval(173.5, 37.6, 5.2)):
        for i in range(-3, 4):
            s.line([(166, 37.6 + i * 1.9), (181, 37.6 + i * 1.9)], .4, '#4a3ab0', .2), s.line(curve([(173.5 + i * 2.1, 32), (173.5 + i * 2.6, 37.6), (173.5 + i * 2.1, 43.4)]), .4, '#4a3ab0', .2)
        s.fill(slab(170, 34, 172.4, 36.4), WHITE, 1.)
    for a, b, q in ((165, 34.6, 2.6), (182.4, 41.2, 2.2), (181.4, 33.6, 1.6)):
        s.fill(star(a, b, q, q * .28, 4), WHITE, 1.)
    s.folk(152, 72.6, 27, '#a86aff', '#ff3fa8', '#c87ab0', '#1a0a30', arms=((-22, -16), (20, -20)), look=.6, inkc=LIME, **kw)
    s.folk(170, 73, 27.5, LIME, skin='#e8a8c8', hair=ORANGE, arms=((-20, -26), (18, -30)), look=.3, inkc=PINK, dress=True, long_=True, **kw)
    s.folk(190.5, 73.2, 30, '#fff4fa', '#fff4fa', '#8a4a8a', '#1a0a30', arms=((-14, 26), (24, -36)), look=.6, inkc=CYAN, hat='band', hatc=ORANGE, belt=PINK, **kw)
    # the moon, the cat, the cab
    _moon(s, 218, 18.6, 12.6)
    B = [(203.6, 70)] + curve([(203.4, 65), (205.6, 61.4), (212, 60.4)]) + curve([(219, 52.8), (223, 51.2), (239, 51.2), (243.6, 53)]) + curve([(250.6, 60.4), (259, 61.6), (262, 64.4), (262.4, 70)])
    s.shape(B, '#ffd21c', 1., INK, dark='#ff9a1a', at=(0, 2.4), g=.5)
    for P in ([(213.8, 60.6), (220.4, 53.8), (229.6, 53.2), (229.6, 60.6)], [(232.4, 53.2), (239.4, 53.2), (242.8, 54.6), (248, 60.6), (232.4, 60.6)]):
        s.shape(P, '#3a1a7a', .8, INK, g=.4)
    for a, c, h_, m in ((224.6, '#e8a8c8', PINK, 'bun'), (240, '#c87ab0', SKY, 'cap')):
        with s.clip(slab(212, 50, 250, 60.6)):
            s.folk(a, 70.4, 17, h_, skin=c, arms=(None, None), look=.6, hat=m, hatc=h_, ink=.5)
    for i in range(29):
        s.fill(slab(204.6 + i * 2, 62.4 + (i % 2) * 1.7, 206.6 + i * 2, 64.1 + (i % 2) * 1.7), '#1a0a30', 0.)
    s.line([(231, 53), (231, 69)], .6, INK), s.line([(233.6, 66.6), (236.6, 66.6)], .7, INK)
    s.shape(oval(261, 65.2, 1.5, 2.1), WHITE, .7, INK, g=1.), s.fill([(262.6, 64.4), (278, 61), (278, 71), (262.6, 67)], '#c88aff', .45)
    for a in (216, 249):
        s.shape(oval(a, 70, 4.7), '#12082e', .8, PINK, inkg=.9), s.fill(oval(a, 70, 2.1), CYAN, .9)
    s.shape(slab(233.6, 47.4, 244.6, 51.4, 1.), YELLOW, .8, INK, g=1.), s.text('TAXI', CAPS, 2.9, 239.1, 49.5, INK, g=0.)
    _cat(s, 224.4, 51.2, 15.)
    # a Saint. He has come to complain and stays to take pictures
    f = s.folk(270.5, 72, 28, '#7a4aff', '#241a6a', '#c87ab0', '#1a0a30', arms=((2, -16), (-2, -16)), look=-.7, inkc=CYAN, hat='beanie', hatc=CYAN, mouth='', **kw)
    s.shape(slab(262.4, 44.6, 270.8, 50.2, .8), '#22104e', .7, WHITE, inkg=.8), s.shape(oval(265, 47.5, 1.9), CYAN, .5, WHITE, g=.9, inkg=.8)
    s.fill(star(260.6, 42.4, 6.4, 1.8, 8), WHITE, 1.)
    # hole 7 of Glow Golf
    s.shape([(278.6, 71.6), (282, 44.6), (291.2, 44.6), (294.6, 71.6)], WHITE, .9, INK, dark='#b8a0ff', at=(2.6, 0), g=.5)
    for y in (50.4, 56.2):
        with s.clip([(278.6, 71.6), (282, 44.6), (291.2, 44.6), (294.6, 71.6)]):
            s.fill(slab(276.6, y, 296.6, y + 2.6), PINK, .8)
    s.shape(curve([(281, 45), (286.6, 38), (292.2, 45)]), ORANGE, .8, INK, g=.7)
    for a in range(4):
        q = lambda P: turn(P, a * 90 + 24, 286.6, 44.4)
        s.shape(q([(287, 43.6), (287, 31.8), (291.4, 31.8), (289.8, 43.6)]), LIME, .7, INK, g=.85), s.line(q([(286.8, 44.4), (286.8, 31.4)]), .9, INK)
    s.fill(oval(286.6, 44.4, 1.5), YELLOW, 1.)
    s.shape(oval(286.6, 71.6, 4.4, 5.6, 0, 180, 360), '#12082e', .7, INK)
    s.shape(slab(278.2, 61.2, 295, 67.4, .5, -5), YELLOW, .7, INK, g=.9), s.text('RIGGED', CAPS, 4.4, 286.6, 64.4, '#a01060', rot=-5, g=0.)
    s.fill(oval(276.6, 71.2, 1.7), WHITE, 1.)
    # the words
    kw = dict(fat=.32, gap=1.9, ink=1.15, inkc='#10062a', outer=(.95, CYAN, 1.), shine=WHITE, g=.92, inkg=0., jig=.5)
    fill = [(.36, YELLOW), (.70, ORANGE), (1, PINK)]
    for t, P in (('STARLIGHT', [(8, 27.6), (60, 26.4), (118, 28.6)]), ('NEVER', [(140, 28.4), (174, 26.8), (208, 28.2)]), ('SLEEPS', [(232, 28.2), (270, 26.6), (311, 27.4)])):
        A = along(curve(P, n=24))
        s.letters(t, CAPS, 19.6, A, NIGHT, 3.2, NIGHT, gap=1.9, g=0., inkg=0.)
        s.letters(t, CAPS, 19.6, A, fill, **kw)
    for a, b, k, c, two in ((149, 7.4, .8, LIME, False), (158.6, 6.2, .75, CYAN, True), (138, 9, .7, PINK, False), (171, 6.6, .7, YELLOW, False)):
        _note(s, a, b, k, c, two)
    s.text('KIKI', HAND, 4.5, 303.4, 61.4, LIME, .7, '#10062a', rot=-8, g=1., inkg=0.), s.text("'88", HAND, 4.2, 304.4, 67.8, LIME, .7, '#10062a', rot=-8, g=1., inkg=0.)
    return s.done((3., 1.2, 2., 1.2), 2.6, [(24, 71, 7, 1.2, PINK), (64, 47, 9, 1.1, '#ff2f9a'), (6.5, 46, 8, 1., '#ff2f9a'), (167, 29.6, 6, 1., CYAN), (252, 29.6, 8, 1.1, CYAN), (295, 29.4, 6, 1., CYAN), (201, 72, 5, 1.1, LIME)], 46, (PINK, CYAN, YELLOW, LIME),
                  .35, [(4, 4, 311, 47), (198, 0, 265, 60)], .05, part=part, seed=23, calm=(38, 72, .62))


def starlight(part='paint'):
    """Arcade Row, 315 x 75 units: the Neon Mile at midnight in ultraviolet colours. part='glow' = only what shines in the dark"""
    return _starlight(V, part)


# ================================================================================================= 3. BELLWETHER ISN'T FOR SALE, 360 x 129 (Dock Gate)
def _gull(s, x, y, k=1., sd=1, up=1.):
    """on the wing"""
    P = lambda a, b: (x + sd * a * k, y + b * k)
    w = curve([P(-10, -4.6 * up), P(-5, -5.6 * up), P(-.6, -1.2), P(4, -6. * up), P(9.6, -5.4 * up), P(4.6, -2.4), P(1.6, 1.4), P(-2.4, 1.2), P(-5, -2.4)], True)
    s.shape(w, '#ffffff', .85), s.fill([P(-10, -4.6 * up), P(-6.6, -5.4 * up), P(-6.4, -3.6 * up)], INK), s.fill([P(9.8, -5.5 * up), P(6.6, -6 * up), P(6.6, -4. * up)], INK)
    s.shape(oval(*P(.4, .8), 4. * k, 1.9 * k, 8 * sd), '#ffffff', .8), s.shape([P(4., .2), P(7.2, 1.2), P(4, 2.)], '#ff9a1e', .5)
    s.fill(oval(*P(2.8, .3), .5 * k), INK)


def _perch(s, x, y, k=1., sd=1):
    """a gull that has sat down; y = under its feet"""
    P = lambda a, b: (x + sd * a * k, y + b * k)
    for a in (-1, 1):
        s.line([P(a, 0), P(a, -3)], .7 * k, '#ff9a1e')
    s.shape(curve([P(-7.4, -4.4), P(-2, -7.4), P(2, -8.4), P(2.6, -11.6), P(5.2, -12.6), P(7, -10.4), P(6, -6.4), P(2.6, -2.8), P(-2.6, -2.6)], True), '#ffffff', .85, dark='#c0d4e4', at=(.8 * sd, 1.2))
    s.fill(curve([P(-7.4, -4.4), P(-2, -7.2), P(1, -5.6), P(-2.4, -4.)], True), '#8aa0b4')
    s.shape([P(6.6, -11.2), P(10., -9.8), P(6.6, -9.2)], '#ff9a1e', .5), s.fill(oval(*P(5., -10.6), .6 * k), INK)


def _breaker(s, x, y, h, c='#0f8aa0', c2='#0a5f80'):
    """a wave with a temper, leaning to the right"""
    k = h / 40
    P = lambda a, b: (x + a * k, y + b * k)
    back = curve([P(-44, 6), P(-30, -8), P(-16, -28), P(4, -39.5), P(20, -36), P(27, -27)])
    front = curve([P(27, -27), P(17, -29.5), P(8, -25), P(5, -13), P(11, 6)])
    body = back + front
    s.shape(body, c, 1.4, dark=c2, at=(4 * k, 0))
    with s.clip(body):
        for e, q in ((7, 1.5), (13, 1.3), (19, 1.1)):
            s.line(move(back, e * k * .55, e * k * .8), q, '#7fe0dc')
    foam = [P(-19, -26), P(-11, -33), P(-2, -38.5), P(8, -40.5), P(17, -38.6), P(24, -34), P(28.4, -27.6), P(24, -26), P(18.4, -28.6)]
    for (a, b), q in zip(foam, (2.6, 3.4, 4.2, 4.6, 4.6, 4.2, 3.2, 2.4, 2.6)):
        s.fill(oval(a, b, (q + 1.1) * k + .2, None, n=20), INK)
    for (a, b), q in zip(foam, (2.6, 3.4, 4.2, 4.6, 4.6, 4.2, 3.2, 2.4, 2.6)):
        s.fill(oval(a, b, q * k, None, n=20), '#ffffff')
    for a, b, q in ((32, -21, 1.3), (35, -29, 1.), (29.6, -15, .9), (25, -19.6, 1.)):
        s.shape(oval(*P(a, b), q * k, None, n=16), '#ffffff', .6)


def _scales(s, y, c, c2, off, r=9.6, step=17., x0=-10, x1=372):
    """one row of the sea: scallops with foam on them, the way she did them on the market wall, only wetter"""
    x = x0 + off
    while x < x1:
        s.shape(oval(x, y + r, r + .4, r), c, .95)
        s.line(oval(x, y + r, r - 2.3, r - 2.3, 0, 180, 360, 24), 1.5, '#f0fff4'), s.fill(oval(x, y + r, r - 5., r - 5.), c2)
        x += step


def _gus(s, x, y):
    """Gus Pereira on the deck he should have had all along: flat cap, orange vest, a moustache like a wharf broom. y = deck"""
    s.limb([(x - 9, y - 11.6), (x - 18.4, y - 14.6), (x - 20.6, y - 27)], [6.4, 6., 5.4], '#3f7ac0', 1.1)
    s.limb([(x + 9.4, y - 11), (x + 17, y - 6.4), (x + 21, y - 12.6)], [6.4, 6., 5.2], '#3f7ac0', 1.1)
    s.shape(slab(x - 12.4, y - 16, x + 12.4, y + 3, 5.4), '#3f7ac0', 1.2)
    with s.clip(slab(x - 12.4, y - 16, x + 12.4, y + 3, 5.4)):
        for sd in (-1, 1):
            s.shape([(x + sd * 3.4, y - 17), (x + sd * 11, y - 17), (x + sd * 11.6, y + 4), (x + sd * 1., y + 4)], '#ff7a1e', 1.)
            s.fill([(x + sd * 2.2, y - 5), (x + sd * 12, y - 5), (x + sd * 12, y - 2.4), (x + sd * 1.9, y - 2.4)], '#fff04a')
    s.shape([(x - 3.6, y - 16.4), (x + 3.6, y - 16.4), (x, y - 11)], '#ffffff', .8)
    for hx, hy in ((x - 21, y - 30.4), (x + 21.6, y - 14.6)):
        s.shape(oval(hx, hy, 3.7, 3.9), '#cf9064', 1.)
    for a in (-34, -8, 18):                                                         # the hand that waves
        s.limb([(x - 21, y - 31.4), (x - 21 + 6.4 * math.sin(math.radians(a)), y - 31.4 - 6.4 * math.cos(math.radians(a)))], [2.2, 1.8], '#cf9064', .8, soft=False)
    s.fill(oval(x - 21, y - 30.8, 3., 3.1), '#cf9064')
    s.shape(curve([(x + 16.6, y - 18.6), (x + 27.4, y - 18.6), (x + 25., y - 13.6), (x + 19., y - 13.6)]), '#ffffff', 1.), s.fill(oval(x + 22, y - 18.6, 5., 1.3), '#ffe9a8')   # the chowder got even better
    s.brush([(x + 20.8, y - 20.6), (x + 22.6, y - 23), (x + 20.8, y - 25.6)], 1.2, '#ffffff'), s.brush([(x + 24, y - 20.6), (x + 25.8, y - 22.6), (x + 24.2, y - 24.6)], 1.1, '#ffffff')
    hx, hy = x, y - 24.
    s.shape(curve([(hx - 9.6, hy - 4), (hx - 10.4, hy + 2), (hx - 7, hy + 7), (hx + 7, hy + 7), (hx + 10.4, hy + 2), (hx + 9.6, hy - 4)], True), '#b4aeb8', 1.1)
    s.shape(oval(hx, hy, 8.6, 9.), '#cf9064', 1.2, dark='#aa6a44', at=(1.8, 1.))
    for sd in (-1, 1):
        s.shape(oval(hx + sd * 3.3, hy - .8, 2.3, 2.6), '#ffffff', .7), s.fill(oval(hx + sd * 3.3 - .3, hy - .6, 1.25, 1.45), INK)
        s.limb([(hx + sd * 1.6, hy - 4.6), (hx + sd * 5.6, hy - 4.2)], [1.5, 1.1], '#6e6674', 0, soft=False), s.fill(oval(hx + sd * 6., hy + 2.4, 1.6, 1.2), '#f0805a')
    s.line(oval(hx, hy + 4.6, 3.2, 2.6, 0, 20, 160, 10), 1.1, '#7a1c28')
    for sd in (-1, 1):
        s.limb([(hx, hy + 3.), (hx + sd * 3.6, hy + 3.4), (hx + sd * 7.4, hy + 5.4)], [3., 3.8, 1.4], '#d6d0da', .8)
    for sd in (-1, 1):
        s.limb([(hx, hy + 3.), (hx + sd * 3.6, hy + 3.4), (hx + sd * 7.4, hy + 5.4)], [3., 3.8, 1.4], '#d6d0da', 0)
    s.shape(oval(hx, hy + 1.2, 1.9, 1.7), '#dc9870', .8)
    s.shape(curve([(hx - 9.8, hy - 4.4), (hx - 9.4, hy - 9), (hx - 2, hy - 12.4), (hx + 7, hy - 10.6), (hx + 10.2, hy - 5.4)]) + [(hx, hy - 6)], '#96602e', 1.2, dark='#6e4420', at=(2., 0))
    s.shape(curve([(hx - 8.6, hy - 5.), (hx, hy - 7.6), (hx + 8.8, hy - 5.8), (hx + 10.6, hy - 3.2), (hx, hy - 4.6)], True), '#7c4c24', 1.)


@art2d.cached
def _not_for_sale(v, under):
    s = Sheet(360, 129, 6, '#ffb23a', 6)
    old = (Image.open(under).convert('RGB') if under else Image.new('RGB', (1800, 645), '#d8e4e4')).resize(s.im.size, Image.LANCZOS)
    r = random.Random(9)
    sx, sy = 182, 50
    s.rays(sx, sy, 34, '#ffc94e', a0=.04)
    with s.clip(oval(sx, sy, 112, 62)):
        s.fill(oval(sx, sy, 120), '#ffd65e'), s.rays(sx, sy, 34, '#ffe690', a0=.04)
    s.shape(oval(sx, sy, 33), '#fff6cc', 2.2, '#ff8a2e')
    for x, y, q in ((23, 11.4, 6.6), (62, 6.4, 3.6), (300, 6.6, 3.6), (338, 11.4, 6.8)):      # clouds that do as they like
        P = [(x + a * q, y + b * q, e * q) for a, b, e in ((-1.7, 0, .62), (-.8, -.42, .95), (.5, -.3, .85), (1.5, .06, .58), (-.2, .12, .8))]
        for add, c, dy in ((.95, INK, 0.), (0., '#ffd9a8', 0.), (-.5, '#ffffff', -.6)):
            for a, b, e in P:
                s.fill(oval(a, b + dy, e + add, None, n=28), c)
    # the far shore and the lighthouse
    s.shape(curve([(-4, 58), (20, 53.6), (60, 55), (100, 52.6), (150, 55), (150, 62), (-4, 62)]), '#4aa67a', .9), s.shape(curve([(214, 62), (214, 55), (250, 52), (290, 55), (330, 52.6), (366, 56), (366, 62)]), '#4aa67a', .9)
    for a, b in (((31, 40.6), 1), ((31, 40.6), -1)):
        s.fill([a, (a[0] + b * 96, a[1] - 7), (a[0] + b * 96, a[1] + 9)], '#fffbe0')
    s.shape(curve([(12, 66), (18, 59.6), (26, 57.6), (38, 58), (46, 61), (52, 67)]), '#7a6a8a', 1.2, dark='#54466a', at=(3, 0))
    T = [(25.6, 60), (27.6, 45), (34.4, 45), (36.4, 60)]
    s.shape(T, '#ffffff', 1.2)
    with s.clip(T):
        for y in (45, 51, 57):
            s.fill(slab(20, y, 42, y + 3.), '#e8262e')
    s.line(T + [T[0]], 1.2), s.shape(slab(25.4, 43.2, 36.6, 45.4, .6), '#ffffff', .9), s.shape(slab(28.2, 37.6, 33.8, 43.4), '#fff04a', .9), s.shape(curve([(27, 38), (31, 33.6), (35, 38)]), '#e8262e', 1.)
    # the words, for reading from the water
    mid = curve([(6, 35.4), (94, 27.6), (180, 25.), (266, 27.6), (354, 35.4)], n=30)
    t = "BELLWETHER ISN'T FOR SALE"
    white, red = [(.55, '#ffffff'), (1, '#ffeaa6')], [(.55, '#ff5a34'), (1, '#e01c26')]
    s.letters(t, BOLD, 18.2, along(mid), white, 1.75, NAVY, .822, .55, drop=(1.5, 2.2, NAVY), jig=.45, cols={i: red for i in range(11, 16)})
    # three towers of Greyline's are still standing. In the water, with rings, and reduced
    _scales(s, 57.4, '#25b4b4', '#5fd8d0', 0)
    for i, (x, w, top) in enumerate(((302.6, 16.4, 41.6), (323.6, 13.8, 38.6), (340.6, 15.4, 43.4))):
        P = [(x, top), (x + w, top), (x + w, 64), (x, 64)]
        s.fill(P, '#eef0ea')
        M = Image.new('L', s.im.size)
        ImageDraw.Draw(M).rectangle((x * s.k, (top + 12.4) * s.k, (x + w) * s.k, 57.4 * s.k), fill=255)
        s.im.paste(old, (0, 0), M), s.bind()
        s.fill([(x + w - 3.4, top), (x + w, top), (x + w, 64), (x + w - 3.4, 64)], '#c2ced6')
        s.line(P + [P[0]], 1.3), s.line([(x - 1., top), (x + w + 1., top)], 2.2)
        c = x + w / 2 - .8
        for sd in (-1, 1):
            s.shape(oval(c + sd * 3., top + 5.6, 2.5, 2.9), '#ffffff', .9), s.fill(oval(c + sd * 3. - 1., top + 5., 1.2, 1.4), INK), s.line([(c + sd * 1.2, top + 1.7), (c + sd * 4.8, top + 2.7)], .9)
        s.line(curve([(c - 3.6, top + 11.4), (c - 1.8, top + 9.9), (c, top + 11.2), (c + 1.8, top + 9.9), (c + 3.6, top + 11.4)]), 1.1)
        c, ring = x + w / 2, oval(x + w / 2, 62.6, w / 2 + 4.4, 4.4)
        s.shape(ring, '#ffffff', 1.1)
        with s.clip(ring):
            for a in range(4):
                b = math.radians(a * 90 + 20 + i * 14)
                s.fill([(c, 62.6), (c + 30 * math.cos(b), 62.6 + 16 * math.sin(b)), (c + 30 * math.cos(b + .7), 62.6 + 16 * math.sin(b + .7))], '#ff4a3a')
        with s.clip([(x - 1, 50), (x + w + 1, 50), (x + w + 1, 62.4), (x - 1, 62.4)]):
            s.fill([(x, 56), (x + w, 56), (x + w, 62), (x, 62)], '#eef0ea'), s.fill([(x + w - 3.4, 56), (x + w, 56), (x + w, 62), (x + w - 3.4, 62)], '#c2ced6'), s.line([(x, 50), (x, 62), (x + w, 62), (x + w, 50)], 1.2)
    _perch(s, 332, 38., .72, -1)
    _breaker(s, 280, 74, 37), _breaker(s, 98, 72, 28, '#1698a8', '#0c6a86')
    _scales(s, 64.4, '#159ca8', '#48c8c8', 8.5)
    # RED LADY
    s.limb([(189, 60), (189, 31)], [2.2, 1.6], '#b87a3e', 1., soft=False), s.shape([(189.6, 32), (196, 33.4), (193, 35.6), (196, 38), (189.6, 39.4)], '#1f5cb4', .8)
    s.shape(slab(197, 37, 221, 60), '#fff0c8', 1.3, dark='#e8c890', at=(2.6, 0)), s.shape(slab(193.6, 33.2, 224.4, 37.8, 1.4), BLUE, 1.2)
    for a in (199.6, 210.6):
        s.shape(slab(a, 40.4, a + 8, 48, .8), '#8fe4f4', 1.), s.fill([(a + 1.4, 47), (a + 4.4, 41.4), (a + 6., 41.4), (a + 3., 47)], '#ffffff')
    s.shape(oval(209, 53.6, 3.8), '#ffffff', .9), s.shape(oval(209, 53.6, 1.7), '#fff0c8', .8)
    for a in range(4):
        s.fill(turn([(208.2, 49.9), (209.8, 49.9), (209.8, 51.8), (208.2, 51.8)], 45 + a * 90, 209, 53.6), '#e8262e')
    s.limb([(216, 33), (216, 28.6)], [2.4, 2.4], '#5a5468', .8, soft=False)
    _gus(s, 163.4, 63.6)
    H = curve([(127, 53), (146, 58.2), (170, 60), (200, 58), (222, 53.6), (240, 46.6)]) + curve([(240, 46.6), (235, 60), (226, 77)]) + [(139, 77)] + curve([(139, 77), (131.4, 66), (127, 53)])
    s.shape(H, '#e8242c', 1.6, dark='#b0141e', at=(0, 4.4))
    with s.clip(H):
        s.fill([(120, 71.4), (246, 71.4), (246, 80), (120, 80)], '#16406e'), s.line([(120, 71.2), (246, 71.2)], 1.2, '#ffffff')
    s.line(H + [H[0]], 1.6)
    s.limb([(126.6, 52.6), (146, 57.8), (170, 59.6), (200, 57.6), (222, 53.2), (240.6, 46)], 2.6, '#ffc870', 1.1)
    s.text('RED LADY', 'Rye-Regular.ttf', 6., 210, 64.2, '#fff4d4', .55, '#7a0c16', rot=-7, w=39)
    s.line(curve([(133, 60.6), (150, 62.6), (170, 63), (186, 62)]), .6, '#fff4d4')         # PRIVATE PROPERTY, cut up and sewn together again
    for i, c in enumerate('PARTY'):
        x, y = 138.6 + i * 10.4, 61.6 + (.8 if i in (1, 2, 3) else 0)
        s.shape([(x - 4.4, y), (x + 4.4, y), (x + 4.4, y + 9.6), (x, y + 8.4), (x - 4.4, y + 9.6)], '#fff8e4', .8), s.text(c, SLAB, 5.8, x, y + 4.4, '#d8242c')
    _scales(s, 73, '#0f7f98', '#2fb0bc', 0), _scales(s, 80.4, '#0b6284', '#1f94ac', 8.5)
    for x, y, k, sd, u in ((58, 47.6, .78, 1, 1.), (120, 41.6, .62, -1, .7), (246, 44, .8, -1, 1.), (6, 38, .6, 1, .8), (270, 36, .55, 1, 1.)):
        _gull(s, x, y, k, sd, u)
    # the quay, and everybody on it doing what the sign forbids
    s.shape(slab(-3, 91.6, 363, 100), '#ffd48a', 1.3)
    for i in range(18):
        s.line([(8 + i * 21, 92), (8 + i * 21, 100)], .8, '#a86a3a')
    y = 94.
    f = s.folk(17, y, 26, '#ffd23c', '#3a5a8a', '#e8b088', hat='sou', hatc='#ffc81e', arms=((16, 12), (18, -4)), look=.7, beard='#ffffff')
    s.line(curve([(20, 84), (30, 72), (47, 61)]), 1.1, '#7a4a24'), s.line([(47, 61), (48.4, 72.4)], .5), s.shape(curve([(46.4, 72), (50, 72), (50, 76), (54, 77.4), (53.6, 79.4), (46.4, 79.4)], True), '#8a5a3a', .8)
    s.folk(35, y, 17, '#3aa0d8', skin='#8a5434', hat='band', hatc='#ffffff', arms=((-8, 24), (16, -26)), look=.8)
    f = s.folk(66, y, 26, '#e8387a', skin='#8a5434', hat='scarf', hatc='#ffd23c', arms=((-10, 32), (14, 28)), look=-.5, dress=True)
    s.shape([(f['r'][0] - 3, 87), (f['r'][0] + 4, 87), (f['r'][0] + 3.2, 94), (f['r'][0] - 2.2, 94)], '#a8c0d0', .8), s.shape(oval(f['r'][0] + .6, 86.4, 2.8, 1.3, -30), '#ff9a4a', .6)
    s.folk(84, y, 28, '#2a4a8a', '#3a3a4a', '#c88a5a', hat='cap', hatc='#2a3a5a', arms=((-12, 24), (18, -26)), look=.4, beard='#5a3a28')
    s.folk(103, y, 23, '#ffffff', '#5a8ad0', '#f0c8a0', '#8a4ab8', hat='beanie', hatc='#ff6fae', arms=((-12, 22), (20, -22)), look=.6, over=lambda P, k, up: s.fill([P(-14, -58), P(14, -58), P(18, -28), P(-18, -28)], '#5a8ad0'))   # she signs with her hat
    s.line([(109.6, 84), (114.6, 70.6)], .9, '#c89a5a'), s.shape(slab(109.4, 67.4, 119, 71, 1.2, -14), '#ff4a3a', .8)
    s.shape(slab(147, 80.4, 217, 92.6, 3.4), '#3fa85c', 1.2, dark='#2a7a48', at=(0, 3))        # the sofa. It has been on its way for years
    for i, (x, h, c, l, sk, kw) in enumerate(((161, 19.5, '#b04ac0', '#5a4a8a', '#f0c8a0', dict(hat='bun', hair='#e8e4ec', specs=True, arms=((6, 26), (-6, 26)))),
                                               (182, 20.5, '#ff8a2a', '#3a4a6a', '#8a5434', dict(hat='brim', hatc='#fff0c8', arms=((-14, 20), (18, -4)))),
                                               (203, 16.5, '#38b0c8', '#7a4a3a', '#c88a5a', dict(hat='cap', hatc='#e8262e', arms=((-16, -22), (16, -22)))))):
        s.folk(x, 89.6, h, c, l, sk, sit=True, look=(i - 1) * -.5, **kw)
    s.shape(slab(143, 82, 150, 95, 2.6), '#57c474', 1.2), s.shape(slab(214, 82, 221, 95, 2.6), '#57c474', 1.2)
    f = s.folk(249, y, 25, '#ff5a3a', '#3a4a7a', '#8a5434', long_=True, arms=((14, -14), (16, -18)), look=.9)
    s.limb([(253.6, 72.6), (260, 69.4), (268, 65.4)], [2.4, 3., 4.2], '#e8b02c', .9, soft=False)
    s.folk(277, y, 27, '#3a9a5a', '#4a3a2a', '#e8b088', '#5a3a1c', arms=((-3, -20), (3, -20)), look=.4, beard='#5a3a1c'), s.folk(277, y - 24.6, 14, '#ffd23c', skin='#e8b088', hair='#c86a2a', arms=((-18, -16), (18, -16)), look=.5, sit=True)
    f = s.folk(298, y, 25, '#8a5ad0', skin='#c88a5a', hair='#ffffff', hat='brim', hatc='#ff6fae', arms=((10, -14), (4, -14)), look=.6, dress=True)
    s.shape(slab(295.6, 70.4, 300, 73, .8), '#3a3a4a', .6), s.shape(slab(301, 70.4, 305, 73, .8), '#3a3a4a', .6)
    x = 321                                                                                  # she has put him in again. With the cape
    s.shape(curve([(x - 3, 75.6), (x - 15, 77), (x - 13, 82), (x - 17, 87), (x - 9, 91), (x + 4, 88)], True), '#e8262e', .9)
    s.folk(x, y, 28, '#d8302e', '#3a62a8', '#9a6038', '#1c1622', arms=((-12, 28), (20, -30)), look=.4, hat='band', hatc='#ff3a2a', over=lambda P, k, up: (s.fill([P(-19, -72), P(-7, -72), P(-7, -30), P(-19, -30)], '#26222e'), s.fill([P(7, -72), P(19, -72), P(19, -30), P(7, -30)], '#26222e')))
    for a in range(5):
        s.shape([(x - 5 + a * 2.2, 66.6), (x - 5.4 + a * 2.7, 60.6 + abs(a - 2) * .9), (x - 2.4 + a * 2.2, 66.6)], '#1c1622', 0)
    s.folk(345, y, 25, '#28466e', '#28466e', '#e8b088', hat='cap', hatc='#ffffff', arms=((8, -15), (-4, -15)), look=-.6, beard='#ffffff'), s.shape(slab(338, 70.6, 344.6, 73.4, .8), '#3a3a4a', .7)
    s.limb([(224, 92.6), (225, 86), (231, 85.4), (233.6, 81)], [3.6, 6., 5.2, 5.2], '#a86a3a', .9), s.shape(oval(236.4, 80.4, 3., 2.), '#a86a3a', .8), s.fill(oval(238.6, 79.8, .9), INK), s.fill(oval(232.4, 82, 1.5, 3., 14), '#6a3a1e')
    s.limb([(222.6, 87), (219, 82.6), (221.4, 79.6)], [1.8, 1.4, 1.1], '#a86a3a', .7)
    s.shape(slab(307.4, 53.6, 333.6, 63.2, 1.2, -7), '#ffe23a', 1.1), s.text('REDUCED', CAPS, 6.6, 320.6, 58.4, '#d81c26', rot=-7, w=22.6), s.line([(332, 55.), (336.6, 51)], .8)

    def answer(d, z):
        """the lower strip stays Greyline's, all but three words of it"""
        q, f = random.Random(4), art2d.font(CAPS, 9.4 * z)
        for cx, a in ((62, 'FISHING'), (180, 'SITTING'), (298, 'LOOKING AT THE SEA')):
            w = d.textlength('NO ' + a, font=f) / z
            n, l = d.textlength('NO ', font=f) / z, cx - w / 2
            d.text((l * z + n * z, 102 * z), a, font=f, fill=rgb('#ffe23a'), anchor='lm', stroke_width=round(.14 * z), stroke_fill=rgb('#ffe23a'))
            for y0, y1 in ((105.4, 98.8),):
                P = [(l - 2.4 + (n + 2.) * i / 9, y0 + (y1 - y0) * i / 9 + q.uniform(-.2, .2)) for i in range(10)]
                for (a0, b0), (a1, b1) in zip(P, P[1:]):
                    d.line((a0 * z, b0 * z, a1 * z, b1 * z), fill=rgb('#ff3a2e'), width=round(1.7 * z))
                for a0, b0 in P:
                    d.ellipse(((a0 - .85) * z, (b0 - .85) * z, (a0 + .85) * z, (b0 + .85) * z), fill=rgb('#ff3a2e'))
            d.line(((l + n) * z, 109 * z, (l + w) * z, (108.4) * z), fill=rgb('#ffe23a'), width=round(.9 * z))
        f = art2d.font(HAND, 7.4 * z)
        d.text((336 * z, 118.4 * z), "KIKI '88", font=f, fill=rgb('#fff4d8'), anchor='mm')
    top = s.done((1.6, 1.4, 4.6, 29.6), 2.6, [(40, 99, 7, 1.2, '#ffd48a'), (112, 99, 12, 1.4, '#ff4a3a'), (143, 99, 6, 1., '#ffd48a'), (228, 99, 9, 1.3, '#ffd48a'), (254, 99, 5, 1.1, '#ffd48a'), (347, 99, 12, 1.3, '#ffd48a')], 0,
                 thin=.36, keep=[(4, 4, 356, 40), (126, 26, 242, 80), (-9, 56, 369, 100)], grain=.05, seed=31, extra=answer)
    base = old.resize(top.size, Image.LANCZOS).convert('RGBA')
    base.alpha_composite(top)
    a = Image.new('RGBA', base.size)                                                 # eight sheets of board and what holds them
    e, q = ImageDraw.Draw(a), s.q
    for i in range(1, 8):
        x = i * 45 * q
        e.line((x, 0, x, 97 * q), fill=(24, 20, 40, 165), width=4), e.line((x + 4, 0, x + 4, 97 * q), fill=(255, 255, 255, 105), width=2)
        for y in range(6, 97, 14):
            for sx in (-2.2, 2.2):
                e.ellipse((x + (sx - .55) * q, (y - .55) * q, x + (sx + .55) * q, (y + .55) * q), fill=(40, 30, 50, 105)), e.ellipse((x + (sx - .42) * q, (y - .5) * q, x + (sx + .1) * q, y * q), fill=(255, 255, 255, 110))
    for i in range(8):
        e.rectangle((i * 45 * q + 2, 0, (i + 1) * 45 * q - 2, 97 * q), fill=(20, 16, 40, (0, 16, 5, 22, 9, 0, 18, 7)[i]))
    base.alpha_composite(a)
    return base


def not_for_sale(under):
    """Dock Gate, 360 x 129 units: the bay as it is, over the sign as it was. under = the picture on the hoarding; its last strip stays, corrected"""
    return _not_for_sale(V, under)


# ================================================================================================= 4. STILL RUNNING, 219 x 100 (Kessler Street)
WINE, WINE2, BONE, MOSS, OCHRE, BRASS = '#c4283a', '#861a2a', '#fff7dc', '#2a9c74', '#ffbc34', '#f2ae24'
STONE = (2.128, 2.024)                                          # half a station tile: her stones keep to the grout that is there


def _stones(s, x0, y0, nx, ny, f, sw=STONE[0], sh=STONE[1], gap=.17):
    """a field of small square stones. f(x, y, i, j) = colour or None"""
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i * sw, y0 + j * sh
            c = f(x + sw / 2, y + sh / 2, i, j)
            if c:
                q, v = s.r.uniform(-.06, .06), s.r.uniform(-.12, .12)
                s.fill([(x + gap, y + gap + q), (x + sw - gap, y + gap - q), (x + sw - gap + q, y + sh - gap), (x + gap - q, y + sh - gap)], mix(c, '#ffffff' if v > 0 else INK, abs(v)))


def _arcs(s, cx, cy, rx, ry, rows, f, a0=180., a1=360., sw=2.35, sh=2.1, gap=.18):
    """rows of stones that follow an arch, from the ellipse rx, ry outwards"""
    for j in range(rows):
        r0, r1 = j * sh + gap, (j + 1) * sh - gap
        n = max(3, round(math.radians(a1 - a0) * (rx + ry + 2 * r0) / 2 / sw))
        for i in range(n):
            a, b = (math.radians(a0 + (a1 - a0) * (i + e + (.5 * (j % 2) if a1 - a0 >= 360 else 0)) / n) for e in (.07, .93))
            m = (a + b) / 2
            c = f(cx + (rx + r0 + 1) * math.cos(m), cy + (ry + r0 + 1) * math.sin(m), i, j)
            if c:
                v = s.r.uniform(-.13, .13)
                s.fill([(cx + (rx + r) * math.cos(e), cy + (ry + r) * math.sin(e)) for r, e in ((r0, a), (r0, b), (r1, b), (r1, a))], mix(c, '#ffffff' if v > 0 else INK, abs(v)))


def _otis(s, x, y):
    """Otis at the cab window: the little cap, the white moustache, the glove. x, y = middle of his face"""
    s.limb([(x + 4, y + 17), (x + 14.6, y + 12), (x + 18.4, y - .6)], [9.4, 8.4, 6.6], '#8f5a34', 1.2)
    s.limb([(x - 8, y + 18), (x - 9.6, y + 26)], [8.6, 7.6], '#8f5a34', 1.2, soft=False)
    s.shape(curve([(x - 10.6, y + 28), (x - 12, y + 16), (x - 6, y + 10.6), (x + 5, y + 10.6), (x + 11, y + 16), (x + 10, y + 28)], True), '#8f5a34', 1.3, dark='#6a3e22', at=(2., 0))
    s.shape([(x - 4.4, y + 10), (x + 4.4, y + 10), (x + 1.4, y + 27), (x - 1.4, y + 27)], '#ffffff', .9), s.shape([(x - 1.5, y + 11.4), (x + 1.5, y + 11.4), (x + 1.7, y + 21), (x, y + 24), (x - 1.7, y + 21)], '#1f4a9a', .7)
    gx, gy = x + 19.4, y - 5.4                                                       # the motorman's glove
    s.shape([(gx - 4, gy + 3), (gx + 3.4, gy + 4.4), (gx + 3.4, gy + 8), (gx - 4.8, gy + 6.6)], OCHRE, 1.)
    for a, L in ((-34, 6.4), (-12, 8.), (9, 8.), (29, 7.)):
        s.limb([(gx, gy), (gx + L * math.sin(math.radians(a)), gy - L * math.cos(math.radians(a)))], [3., 2.7], '#ffffff', .95, soft=False)
    s.limb([(gx - 1, gy + 1.6), (gx - 7, gy - .8)], [3., 2.6], '#ffffff', .95, soft=False)
    s.shape(oval(gx, gy + .4, 4.3, 4.5), '#ffffff', .95), s.fill(oval(gx - .1, gy - .8, 3.6, 3.7), '#ffffff')
    for sd in (-1, 1):
        s.shape(oval(x + sd * 9., y + 1.4, 3.2, 5.6), '#ffffff', 1.), s.shape(oval(x + sd * 10.4, y + 2., 2., 2.9), '#7c4a2e', .9)
    s.shape(oval(x, y + .6, 9.4, 10.4), '#9a6040', 1.3, dark='#74432a', at=(2., 1.1))
    for sd in (-1, 1):
        s.shape(oval(x + sd * 3.7, y - .6, 2.6, 3.), '#ffffff', .8), s.fill(oval(x + sd * 3.7 + .3, y - .3, 1.45, 1.7), INK), s.fill(oval(x + sd * 3.7 - .3, y - .9, .5), '#ffffff')
        s.limb([(x + sd * 1.8, y - 4.9), (x + sd * 6.2, y - 4.3)], [1.7, 1.2], '#ffffff', .3, soft=False), s.fill(oval(x + sd * 6.6, y + 3.4, 1.8, 1.3), '#d0704a')
    s.shape(curve([(x - 4.4, y + 5.4), (x + 4.4, y + 5.4), (x + 3, y + 8.6), (x - 3, y + 8.6)], True), '#6a1c22', .8), s.fill(slab(x - 2.8, y + 5.4, x + 2.8, y + 6.9), '#ffffff')
    for e in (1, 0):
        for sd in (-1, 1):
            s.limb([(x, y + 4.), (x + sd * 3.6, y + 4.2), (x + sd * 7.4, y + 5.2)], [2.8, 3.3, 1.2], '#ffffff', .8 * e)
    s.shape(oval(x, y + 2., 2.1, 1.8), '#b0704a', .8)
    s.shape(curve([(x - 9.6, y - 6.), (x - 10.2, y - 13), (x, y - 15.4), (x + 10.2, y - 13), (x + 9.6, y - 6.)]) + curve([(x + 9.6, y - 6.), (x, y - 8.), (x - 9.6, y - 6.)]), '#2350a8', 1.3, dark='#17336e', at=(2.2, 0), lit='#5a8ae0', la=(0, 1.3))
    s.shape(curve([(x - 9.8, y - 6.2), (x, y - 8.4), (x + 9.8, y - 6.2), (x + 8, y - 3.6), (x, y - 5.), (x - 8, y - 3.6)], True), '#122a5c', 1.)
    s.shape(oval(x, y - 10.8, 2.5), '#ffd23c', .9)


def _lamp(s, x, y, r):
    """a headlamp, ringed in brass that somebody polishes"""
    s.fill(star(x, y, r * 1.62, r * 1.2, 16, .1), '#ffe27a'), s.fill(star(x, y, r * 1.42, r * 1.16, 16, .3), '#fffbe0')
    s.shape(oval(x, y, r), BRASS, 1.3, dark='#a86a10', at=(1.5, 1.4), lit='#fff2a0', la=(1.2, 1.2))
    s.line(oval(x, y, r - 1.3, None, 0, 150, 285, 20), .8, '#fffbe0')
    for a in range(8):
        s.fill(oval(x + (r - 1.4) * math.cos(a * math.pi / 4 + .4), y + (r - 1.4) * math.sin(a * math.pi / 4 + .4), .5, None, n=10), '#7a4a0c')
    s.shape(oval(x, y, r - 2.8), '#ffffff', 1.), s.fill(oval(x, y + .6, r - 4.4), '#fff6b8')
    for a in (-1.6, 1.6):
        s.line([(x + a, y - r + 4.), (x + a, y + r - 4.)], .45, '#e8c860')
    s.fill(star(x - r * .72, y - r * .72, 4., .9, 4, .3), '#ffffff')


@art2d.cached
def _still_running(v):
    s = Sheet(219, 100, 8, '#0c1b20', 8)
    ox, oy, (sw, sh) = 1.87, 1.27, STONE
    cx, cy = 109.4, 80.
    # what lies in the corners, the arch with the words, the tunnel
    _stones(s, ox, oy, 101, 40, lambda x, y, i, j: MOSS if (x - cx) ** 2 / 98 ** 2 + (y - cy) ** 2 / 69 ** 2 > 1 and y < 82 else None)
    lamps = ((76, 75.5), (120, 75.5))

    def deep(x, y, i, j):
        lx, ly = lamps[0] if x < 98 else lamps[1]
        d, a = math.hypot(x - lx, y - ly), math.atan2(y - ly, x - lx)
        c = mix('#12363e', '#3aa88a', min(1., max(0., (math.hypot(x - 98, y - 62) - 24) / 74)) ** .8)
        if (j // 2) % 5 == 4:
            c = mix(c, '#0a1c22', .5)                                                 # every tenth row a rib of the tunnel
        if math.floor(a / math.tau * 26 + .3) % 2 == 0:
            c = mix(c, '#fff0a0', max(0., 1.08 - d / 150))
        return c
    arch = oval(cx, cy, 81, 52, 0, 180, 360, 80) + [(cx + 81, 95), (cx - 81, 95)]
    with s.clip(arch):
        _arcs(s, 98, 62, 14, 14, 50, deep, 0, 360, 2.6, 2.3)
    ring = lambda x, y, i, j: OCHRE if j in (0, 7) else BONE if j in (1, 6) and i % 2 else '#a82232'
    _arcs(s, cx, cy, 81, 52, 8, ring, sh=2.25)
    for sd in (-1, 1):
        _stones(s, *((ox + 4 * sw, 80) if sd < 0 else (cx + 81.2, 80)), 8, 6, lambda x, y, i, j: OCHRE if (i in (0, 7)) else BONE if i in (1, 6) and j % 2 else '#a82232')
    for q in (0, 18):
        s.line([(cx - 81 - q, 92)] + oval(cx, cy, 81 + q, 52 + q, 0, 180, 360, 80) + [(cx + 81 + q, 92)], 1.3)
    s.letters('STILL RUNNING', BOLD, 14.8, along(oval(cx, cy, 82.6, 53.9, 0, 200, 340, 160)), [(.56, '#ffffff'), (1, '#ffe6a4')], 1.2, squash=.87, gap=.5, drop=(.9, 1.4, INK))
    # LINE 4, and a clock that has stood at 11:58 for seventeen years. Here it is a minute later
    for x in (24.6, 194.2):
        s.shape(oval(x, 23.4, 12.6), BRASS, 1.3, dark='#a86a10', at=(1.4, 1.3), lit='#fff2a0', la=(1, 1))
    s.shape(oval(24.6, 23.4, 10.6), '#1c4690', 1.), s.text('LINE', BOLD, 5., 24.6, 18.8, BONE, .4, w=17.6), s.text('4', BOLD, 9.4, 24.6, 27.4, '#ffd23c', .7)
    s.shape(oval(194.2, 23.4, 10.6), '#fffbe8', 1.)
    for a in range(12):
        c_, s_ = math.sin(a * math.pi / 6), -math.cos(a * math.pi / 6)
        s.line([(194.2 + 9.2 * c_, 23.4 + 9.2 * s_), (194.2 + (7. if a % 3 == 0 else 8.) * c_, 23.4 + (7. if a % 3 == 0 else 8.) * s_)], 1. if a % 3 == 0 else .6)
    s.line([(194.2, 23.4), (194.0, 18.2)], 1.7), s.line([(194.2, 23.4), (193.3, 15.4)], 1., '#c81e2c'), s.fill(oval(194.2, 23.4, 1.3), INK)
    s.shape(slab(184.4, 37.4, 204, 44.6, .8), INK, .9, BRASS), s.text('11:59', CAPS, 5.2, 194.2, 41, '#ffe23a', gap=.3)
    # the signal is green, and somebody with a suitcase has waited long enough
    s.line([(42, 94), (42, 60)], 2.6), s.line([(42, 94), (42, 60)], 1.2, '#8a96a8')
    s.fill(star(42, 63.6, 11, 5.6, 12), '#5af08a'), s.shape(slab(36.6, 47.4, 47.4, 69.4, 5.), '#26323a', 1.2)
    s.shape(oval(42, 53.4, 3.2), '#5a2024', .8), s.shape(oval(42, 63.6, 3.6), '#8affa8', .8), s.fill(oval(41.2, 62.8, 1.5), '#ffffff')
    s.limb([(55.4, 88), (61, 90.6), (59, 84), (63, 82)], [1.5, 1.2, 1., .7], '#e8a0a0', .7)
    s.shape(curve([(47.4, 91.6), (47.6, 84), (51.4, 79.4), (55.6, 83.4), (57, 91.6)], True), '#a8a0b4', 1., dark='#7e7690', at=(1.4, 0))
    s.shape(oval(48.4, 73.4, 2.5), '#e8a0a0', .9), s.shape(oval(54.6, 73.2, 2.5), '#e8a0a0', .9)
    s.shape(curve([(46, 79.6), (48.6, 75), (54, 75), (56.6, 79), (53.6, 82.6), (48.4, 82.6)], True), '#a8a0b4', 1.)
    s.fill(oval(49.4, 78.2, .9), INK), s.fill(oval(53.2, 78.2, .9), INK), s.fill(oval(51.2, 80.4, 1.2, .9), '#e84a5a')
    s.shape(slab(38.8, 86.4, 47.4, 92.8, .8), '#c87a34', .9), s.line([(41.4, 86.4), (41.4, 84.8), (44.8, 84.8), (44.8, 86.4)], .8)
    # the train: her side first, running back into the dark
    vx, vy = 206., 66.
    pt = lambda x, y: (x, vy + (y - vy) * (vx - x) / (vx - 134.))
    band = lambda x0, x1, y0, y1: [pt(x0, y0), pt(x1, y0), pt(x1, y1), pt(x0, y1)]
    s.shape(band(134, 191, 34.6, 88), WINE2, 1.3), s.fill(band(134, 191, 45.6, 65.4), '#e8d2a0'), s.line([pt(134, 45.6), pt(191, 45.6)], .8), s.line([pt(134, 65.4), pt(191, 65.4)], .8)
    s.line([pt(134, 74), pt(191, 74)], .8, OCHRE)
    zx = lambda k: 206 - 72 / (1 + .42 * k)
    for i, c in ((1, '#3aa0d8'), (2, '#e8387a'), (3, '#ffb02e'), (4, '#5ac46a'), (5, '#ffffff'), (6, '#8a5ad0')):
        x0, x1 = zx(i + .12), zx(i + .86)
        s.shape(band(x0, x1, 48.4, 63.4), '#ffe48a', .8)
        q = (vx - (x0 + x1) / 2) / 72
        x, y = (x0 + x1) / 2, vy + (57 - vy) * q
        with s.clip(band(x0, x1, 40, 63.4)):
            s.shape(oval(x, y + 9.4 * q, 6.4 * q, 6 * q), c, .6), s.shape(oval(x, y, 4.3 * q, 4.7 * q), ('#8a5434', '#f0c8a0', '#c88a5a')[i % 3], .6)
        s.limb([(x + 3 * q, y + 7 * q), (x + 9 * q, y - 1 * q), (x + 8.4 * q, y - 9 * q)], [3.4 * q, 3. * q, 2.6 * q], c, .55)
    # her face: maroon and cream, like a good suit
    F = [(62, 88.6), (62, 45)] + curve([(62, 45), (64.4, 38), (72, 33), (84, 30.2), (98, 29.2), (112, 30.2), (124, 33), (131.6, 38), (134, 45)]) + [(134, 88.6)]
    s.shape(F, WINE, 1.7, dark=WINE2, at=(3., 0), lit='#e84a54', la=(1.6, 1.4))
    s.shape([(62.6, 45.6), (133.4, 45.6), (133.4, 65.8), (62.6, 65.8)], BONE, 1.1, dark='#e8cf96', at=(2.6, 0))
    for y in (68.6, 85.):
        s.line([(63.4, y), (132.6, y)], .9, OCHRE)
    s.shape(slab(75.4, 34.8, 120.6, 43.8, 1.4), INK, 1.1, BRASS), s.text("SORRY WE'RE LATE", CAPS, 5.6, 98, 39.4, '#ffe23a', gap=.25, w=41.4)
    for x, c in ((69.4, '#5af08a'), (126.6, '#ff5a4a')):
        s.shape(oval(x, 40.6, 2.3), c, .9), s.fill(oval(x - .6, 40, .8), '#ffffff')
    W = ((66, 47.8, 85, 63.6), (88.6, 46.8, 107.4, 63.6), (111, 47.8, 130, 63.6))
    for a, b, c, d in W:
        s.shape(slab(a, b, c, d, 1.6), '#ffd45a', 1.2)
    kw = dict(arms=(None, None), ink=.75)
    with s.clip(slab(*W[0], 1.6)):
        s.folk(71, 87, 31, '#2a9a6a', skin='#f0c8a0', hair='#a84a20', hat='brim', hatc='#2a9a6a', look=.3, **kw), s.folk(80.6, 81.4, 25, '#ff8a2a', skin='#8a5434', hat='cap', hatc='#3a86c8', look=.4, **kw)
    with s.clip(slab(*W[1], 1.6)):
        s.folk(97.6, 87.6, 34, '#ffffff', skin='#f0c8a0', hair='#8a4ab8', hat='beanie', hatc='#ff6fae', arms=((-16, -10), None), ink=.75)
    # who is driving, if Otis waves? One of the Moles. He has always wanted to
    with s.clip(slab(*W[2], 1.6)):
        s.shape(curve([(111, 66), (112.4, 60), (120.4, 58), (128.4, 60), (130, 66)], True), '#e07a2a', .9)
        s.shape(curve([(114.4, 57), (115.6, 52.6), (120.4, 51), (125.2, 52.6), (126.4, 57), (123.4, 61.4), (117.4, 61.4)], True), '#4a3a4e', 1.)
        s.shape(curve([(115.2, 54), (116, 50.2), (120.4, 48.4), (124.8, 50.2), (125.6, 54)]), '#ffc81e', .9), s.shape(oval(120.4, 50.8, 1.8), '#ffffff', .7)
        s.shape(oval(120.4, 58.4, 2., 1.6), '#ff7a90', .7)
        for a in (-2.8, 2.8):
            s.line(oval(120.4 + a, 55.6, 1.2, 1., 0, 190, 350, 8), .8, '#ffffff')
    for a, b, c, d in W:
        s.line(slab(a, b, c, d, 1.6) + [slab(a, b, c, d, 1.6)[0]], 1.2), s.line([(a + 2., d - 2.4), (a + 6., b + 2.4)], .9, '#fffbe0')
    s.shape(oval(98, 76.8, 8.4), BRASS, 1.1, dark='#a86a10', at=(1.2, 1.1), lit='#fff2a0', la=(.9, .9)), s.shape(oval(98, 76.8, 6.6), BONE, .9), s.text('4', SLAB, 8.6, 98, 76.8, WINE)
    s.shape(slab(59, 86.4, 137, 90.4, 1.), '#5a6a78', 1.2, dark='#3a4854', at=(0, 1.4))
    s.shape([(66, 90.4), (130, 90.4), (137, 97.6), (59, 97.6)], '#26323a', 1.2)
    for i in range(9):
        s.line([(69 + i * 7.25, 90.8), (63.6 + i * 8.6, 97.2)], 1.1, '#8a9aa8')
    s.shape(slab(92, 88, 104, 95, 1.6), '#3a4854', 1.1), s.shape(oval(98, 91.4, 2.3), '#12181c', .7, '#8a9aa8')
    for x, y in lamps:
        _lamp(s, x, y, 9.2)
    _otis(s, 147.4, 54.6)
    # the frame, stone by stone: the colours of the station
    n, m = 101, 48

    def rim(x, y, i, j):
        e = min(i, j, n - 1 - i, m - 1 - j)
        if e > 3:
            return None
        k = i if min(j, m - 1 - j) == e and min(j, m - 1 - j) <= min(i, n - 1 - i) else j
        if e in (0, 3):
            return BONE if e == 0 else OCHRE
        z = k % 10
        return BONE if z in (4, 5) and e in (1, 2) else OCHRE if z in (3, 6) else MOSS if (k // 10) % 2 else WINE
    for a, b, c, d in ((ox, oy, n, 4), (ox, oy + (m - 4) * sh, n, 4), (ox, oy + 4 * sh, 4, m - 8), (ox + (n - 4) * sw, oy + 4 * sh, 4, m - 8)):
        s.fill(slab(a, b, a + c * sw, b + d * sh), '#12262a')
    _stones(s, ox, oy, n, m, rim)
    s.line([(ox + 4 * sw, oy + 4 * sh), (ox + (n - 4) * sw, oy + 4 * sh), (ox + (n - 4) * sw, oy + (m - 4) * sh), (ox + 4 * sw, oy + (m - 4) * sh), (ox + 4 * sw, oy + 4 * sh)], 1.1)
    # and she comes out over the edge of it
    s.shape([(66, 90.4), (130, 90.4), (138, 98.8), (58, 98.8)], '#26323a', 1.4)
    for i in range(9):
        s.line([(69 + i * 7.25, 91.4), (62.8 + i * 8.8, 98.2)], 1.3, '#9aaab8')
    s.shape(slab(59, 86.4, 137, 91., 1.), '#5a6a78', 1.2, dark='#3a4854', at=(0, 1.4)), s.shape(slab(91.6, 87.6, 104.4, 96, 1.6), '#3a4854', 1.1), s.shape(oval(98, 91.8, 2.5), '#12181c', .7, '#9aaab8')
    s.sign(191, 85.4, BONE, 5., -5)
    return s.done((1., .8, 1., .8), 1.1, [(33, 97.6, 1.6, 1.)], 0, thin=.30, keep=[(58, 4, 180, 98), (10, 8, 210, 46)], grain=.045, seed=41)


def still_running():
    """Kessler Street, 219 x 100 units: car 4 in maroon and cream, straight at us, and Otis waving. He always waved"""
    return _still_running(V)
