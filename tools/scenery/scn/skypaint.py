"""Painted skies (numpy only): colour bands, heaped clouds lit by the sun, thin streaks, stars, smoke. All of them repeat in x."""
import math
import random

import numpy as np
from scipy import ndimage as nd

from . import post


def pnoise(W, H, cx, cy, rng):
    """smooth noise 0..1 that repeats in x; cx, cy = cells across the picture"""
    cx, cy = max(2, int(cx)), max(2, int(cy))
    g = rng.random((cy + 3, cx))
    g = np.concatenate([g[:, -2:], g, g[:, :3]], 1)
    yy = np.linspace(1, cy + 1 - 1e-6, H)
    xx = np.linspace(2, cx + 2, W, endpoint=False)
    return np.clip(nd.map_coordinates(g, np.meshgrid(yy, xx, indexing='ij'), order=3, mode='nearest'), 0, 1).astype(np.float32)


def fractal(W, H, cx, cy, rng, n=5, k=.55):
    out, a, t = np.zeros((H, W), np.float32), 1., 0.
    for i in range(n):
        out += a * pnoise(W, H, cx * 2 ** i, cy * 2 ** i, rng)
        t += a
        a *= k
    return out / t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bands(H, y0, den, stops):
    """vertical colour run through [(screen line, colour), ...]"""
    y = y0 + (np.arange(H) + .5) / den
    ys = [s[0] for s in stops]
    cs = np.stack([post.rgbf(s[1]) for s in stops])
    return np.stack([np.interp(y, ys, cs[:, i]) for i in range(3)], -1).astype(np.float32)


class Sky:
    """canvas = Sky(W, y0, y1, den, seed); add things from back to front; canvas.done() returns the picture"""

    def __init__(s, W, y0, y1, den, seed=1):
        s.W, s.y0, s.y1, s.den = W, y0, y1, den
        s.w, s.h = int(round(W * den)), int(round((y1 - y0) * den))
        s.r, s.np = random.Random(seed), np.random.default_rng(seed)
        s.a = np.zeros((s.h, s.w, 3), np.float32)
        s.yy = (y0 + (np.arange(s.h, dtype=np.float32) + .5) / den)[:, None]
        s.xx = ((np.arange(s.w, dtype=np.float32) + .5) / den)[None, :]

    def grade(s, stops, wobble=6.):
        n = fractal(s.w, s.h, 3, 2, s.np, 3) - .5
        c = np.stack([post.rgbf(q[1]) for q in stops])
        y = s.yy + n * wobble
        for i in range(3):
            s.a[..., i] = np.interp(y, [q[0] for q in stops], c[:, i])
        return s

    def mix(s, color, k):
        s.a += (post.rgbf(color) - s.a) * np.clip(k, 0, 1)[..., None]
        return s

    def add(s, color, k):
        s.a = s.a + (1 - s.a) * post.rgbf(color) * np.clip(k, 0, 1)[..., None]
        return s

    def _dx(s, x):
        return (s.xx - x + s.W / 2) % s.W - s.W / 2

    def glow(s, x, y, rx, ry, color, k=.6, p=1.5):
        """wide light, for example around a low sun or over a neon street"""
        d = np.sqrt((s._dx(x) / rx) ** 2 + ((s.yy - y) / ry) ** 2)
        return s.add(color, k * np.clip(1 - d, 0, 1) ** p)

    def disc(s, x, y, r, color, edge=.8, craters=None):
        d = np.hypot(s._dx(x), s.yy - y)
        s.mix(color, 1 - smooth(r - edge, r + edge, d))
        if craters:
            for _ in range(9):
                a, q = s.r.uniform(0, 6.28), r * .75 * s.r.random() ** .5
                e = np.hypot(s._dx(x + q * math.cos(a)), s.yy - y - q * math.sin(a))
                s.mix(craters, .35 * (1 - smooth(r * .08, r * s.r.uniform(.14, .3), e)) * (d < r))
        return s

    def stars(s, n=260, y1=120, color='#fff4e0', big=.12):
        for _ in range(n):
            x, y = s.r.uniform(0, s.W), s.y0 + (y1 - s.y0) * s.r.random() ** 1.4
            q, b = (.55 if s.r.random() > big else .95), s.r.uniform(.25, 1.) * (1 - .6 * (y - s.y0) / (y1 - s.y0))
            i, j = int((y - s.y0) * s.den), int(x * s.den)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if 0 <= i + dy < s.h:
                        k = b * math.exp(-(dx * dx + dy * dy) / (q * s.den / 1.6) ** 2)
                        c = s.a[i + dy, (j + dx) % s.w]
                        c += (1 - c) * post.rgbf(color) * k
        return s

    def streaks(s, y0, y1, color, k=.5, cells=(3, 10), cover=.5, soft=.25, slope=0.):
        """thin high cloud, drawn out by the wind"""
        n = fractal(s.w, s.h, cells[0], cells[1], s.np, 6, .62)
        if slope:
            sh = ((s.yy[:, 0] - y0) * slope * s.den).astype(int)
            n = np.stack([np.roll(n[i], sh[i]) for i in range(s.h)])
        e = smooth(y0, y0 + (y1 - y0) * .3, s.yy) * (1 - smooth(y1 - (y1 - y0) * .35, y1, s.yy))
        return s.mix(color, k * smooth(1 - cover, 1 - cover + soft, n) * e)

    def haze(s, y0, y1, color, k=.6):
        return s.mix(color, k * smooth(y0, y1, s.yy) * np.ones((1, s.w), np.float32))

    def cloud(s, x, y, w, h, light, shade, rim=None, sun=(-.62, -.50, .60), alpha=1., deep=None, puffs=None, flat=.22, rough=1.):
        """heap of cloud with its flat base at line y; w, h in units. A height field of merged puffs, lit once, so it reads as one mass"""
        r, den = s.r, s.den
        L = np.array(sun, np.float32) / np.linalg.norm(sun)
        lc, sc, rc, dc = post.rgbf(light), post.rgbf(shade), post.rgbf(rim or light), post.rgbf(deep or shade)
        m = h * .5
        X0, X1 = int((x - w / 2 - m) * den), int((x + w / 2 + m) * den)
        Y0, Y1 = int((y - h * 1.25 - s.y0) * den), int((y + h * .16 - s.y0) * den)
        nx, ny = X1 - X0, Y1 - Y0
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        ux, uy = (xx + .5) / den, (yy + .5) / den + s.y0
        n1 = fractal(nx, ny, max(3, w / (h * .30)), 4, s.np, 4, .6) - .5
        n2 = fractal(nx, ny, max(4, w / (h * .12)), 9, s.np, 4, .6) - .5
        ux2, uy2 = ux + n1 * h * .34 * rough, uy + n2 * h * .26 * rough          # bends the round puffs into billows
        lobes = [(r.uniform(-.7, .7), r.uniform(.5, 1.), r.uniform(.20, .46)) for _ in range(r.randint(2, 4))]

        def top(t):
            return h * max(.12, max(b * math.exp(-((t - a_) / c) ** 2) for a_, b, c in lobes)) * (1 - abs(t) ** 4)
        S = np.zeros((ny, nx), np.float32)
        kk = 7. / h

        def puff(px, py, q):
            R = q * 1.02
            i0, i1 = np.searchsorted(uy[:, 0], [py - R - h * .3, py + R + h * .3])
            j0, j1 = np.searchsorted(ux[0], [px - R - h * .3, px + R + h * .3])
            if i1 <= i0 or j1 <= j0:
                return
            d = ((ux2[i0:i1, j0:j1] - px) ** 2 + (uy2[i0:i1, j0:j1] - py) ** 2) / (q * q)
            S[i0:i1, j0:j1] += np.expm1(kk * q * np.sqrt(np.clip(1 - d, 0, 1)))
        n = puffs or int(16 + w / 5)
        for i in range(n):
            t = (i + r.random()) / n * 2 - 1
            H, v = top(t), r.random()
            q = h * r.uniform(.17, .30) * (1 - .5 * abs(t) ** 3)
            puff(x + t * w / 2, y - q * .35 - v * max(H - q, 0), q)
        for i in range(int(n * 1.6)):                       # smaller heads along the upper edge
            t = r.uniform(-.95, .95)
            q = h * r.uniform(.07, .13)
            puff(x + t * w / 2, y - max(top(t) - q * r.uniform(.2, 1.4), q), q)
        F = np.log1p(S) / kk
        F = F + (n2 * .10 + n1 * .08) * h * (F > .02 * h)
        G = nd.gaussian_filter(F, .5 * den)
        gy, gx = np.gradient(G, 1 / den)
        G2 = nd.gaussian_filter(F, h * .07 * den)
        gy2, gx2 = np.gradient(G2, 1 / den)
        nxv, nyv = -(gx * .55 + gx2 * .75), -(gy * .55 + gy2 * .75)
        ln = np.sqrt(nxv ** 2 + nyv ** 2 + .8)
        lam = (nxv * L[0] + nyv * L[1] + .9 * L[2]) / ln
        hgt = np.clip((y - uy) / h, 0, 1)
        g = smooth(.02, .95, lam * .72 + hgt * .40 + n2 * .22)
        col = sc + (lc - sc) * g[..., None]
        col = col + (rc - col) * (smooth(.70, .98, lam + n2 * .2) * smooth(.10, .55, hgt) * .75)[..., None]
        col = col + (dc - col) * (smooth(flat, 0, hgt) * .7)[..., None]
        al = smooth(h * .015, h * .085, F) * (1 - smooth(-1.3, 1.6, uy - y - n1 * h * .12)) * alpha
        i0, i1 = max(Y0, 0), min(Y1, s.h)
        j = np.arange(X0, X1) % s.w
        al, col = al[i0 - Y0:i1 - Y0], col[i0 - Y0:i1 - Y0]
        b = s.a[i0:i1][:, j]
        s.a[i0:i1, j] = b + (col - b) * al[..., None]
        return s

    def bank(s, y, n, w, h, light, shade, jitter=10., x0=None, **k):
        """n clouds side by side with their base near line y"""
        off = s.r.uniform(0, s.W) if x0 is None else x0
        for i in range(n):
            s.cloud((off + (i + s.r.uniform(-.25, .25)) * s.W / n) % s.W, y + s.r.uniform(-jitter, jitter), s.r.uniform(*w), s.r.uniform(*h), light, shade, **k)
        return s

    def plume(s, x, y, h, lean, w0, w1, light, shade, alpha=.8, n=60):
        """smoke column from a stack: rises h units and leans"""
        r = s.r
        L = (-.6, -.5)
        for i in range(n):
            t = i / n
            q = w0 + (w1 - w0) * t ** .8
            px, py = x + lean * t ** 1.6 + r.gauss(0, q * .25), y - h * t + r.gauss(0, q * .2)
            dx, dy = s._dx(px) / q, (s.yy - py) / q
            d = np.sqrt(dx * dx + dy * dy)
            m = (1 - smooth(.55, 1.05, d)) * alpha * (1 - t) ** .7 * .8
            g = smooth(-.6, .8, dx * L[0] + dy * L[1])
            c = post.rgbf(shade) + (post.rgbf(light) - post.rgbf(shade)) * g[..., None]
            s.a += (c - s.a) * m[..., None]
        return s

    def done(s, brush=1.6, paint=.75, grain=.012):
        """brush strokes over everything, wrapped so that the edges still meet"""
        p = int(24 * s.den)
        a = np.concatenate([s.a[:, -p:], s.a, s.a[:, :p]], 1).astype(np.float32)
        q = post.strokes(a, max(1., brush * s.den / 2 + .4), np.zeros(a.shape[:2], np.float32))
        a = a + (q - a) * paint
        a = a[:, p:-p] + (s.np.random((s.h, s.w, 1)).astype(np.float32) - .5) * grain
        return np.concatenate([np.clip(a, 0, 1), np.ones((s.h, s.w, 1), np.float32)], -1).astype(np.float32)
