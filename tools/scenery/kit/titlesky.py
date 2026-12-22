"""Evening skies in perspective, for pictures with a real lens: a ceiling of cloud that runs away towards the sun, lit from below.
    a = sky(900, 480, 2, horizon=330, vp=545, sun=(520, 268), kind='sea')   # float picture, h x w x 3
Pure numpy; about ten seconds at density 2."""
import math

import numpy as np
from scipy import ndimage as nd

from scn import post


def _rgb(c):
    return np.array(post.rgbf(c), np.float32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(v, *stops):
    c, x = np.stack([_rgb(q) for _, q in stops]), [q for q, _ in stops]
    return np.stack([np.interp(v, x, c[:, i]) for i in range(3)], -1).astype(np.float32)


def steps(v, n, soft=.25):
    """a few flat tones with short passages between them, the way gouache is laid on"""
    f = np.clip(v, 0, 1) * n
    i = np.floor(f)
    return (i + smooth(.5 - soft, .5 + soft, f - i)) / n


def _hash(i, j, seed):
    h = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + seed * 69069 * 1973) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff).astype(np.float32) / 65535.


def vnoise(x, y, seed):
    i, j = np.floor(x), np.floor(y)
    f, g = x - i, y - j
    f, g = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10)
    a, b, c, d = _hash(i, j, seed), _hash(i + 1, j, seed), _hash(i, j + 1, seed), _hash(i + 1, j + 1, seed)
    return (a + (b - a) * f) * (1 - g) + (c + (d - c) * f) * g


def fbm(x, y, seed, n, k, px, size):
    """octaves of noise; the fine ones fade where one of their waves would be smaller than three pixels. px = world metres per pixel"""
    s = np.zeros_like(x)
    w = 0.
    a = 1.
    for o in range(n):
        q = 2. ** o
        see = np.clip(size / q / (3. * px) - .3, 0, 1)
        s += a * (vnoise(x * q + 17.3 * o, y * q - 9.1 * o, seed + o) - .5) * see
        w += a
        a *= k
    return s / w * 2.


def ceiling(X, Y, vp, horizon, focal, high, size, stretch, seed, cover, soft, octaves=6, den=2, drift=(0., 0.), swirl=.5):
    """thickness 0..1 of a flat layer of cloud `high` metres above the eye, at every point of the picture"""
    t = np.maximum(horizon - Y, .6) / focal
    far = high / t
    side = (X - vp) / focal * far
    px = far / focal / den * np.maximum(1., .35 / t * .5)
    u, v = side / size + drift[0], far / size / stretch + drift[1]
    bend = fbm(u * .5, v * .5, seed + 40, 2, .5, px, size * 2)
    n = fbm(u + bend * swirl, v + bend * swirl * .6, seed, octaves, .56, px, size)
    lanes = fbm(u * .32 + 3.1, v * .75, seed + 80, 3, .5, px, size * 2)
    return smooth(cover, cover + soft, n + lanes * .55), n, far


def lit_from(T, H, X, Y, sun, den, reach=1., k=1.5):
    """light that arrives from the low sun through the cloud (1 = free), and how far every billow turns to it"""
    dx, dy = sun[0] - X, sun[1] - Y
    ln = np.sqrt(dx * dx + dy * dy) + 1e-3
    dx, dy = dx / ln, dy / ln
    ii, jj = np.mgrid[0:T.shape[0], 0:T.shape[1]].astype(np.float32)
    grow = np.clip(ln / 170., .12, 1.7)                                   # clouds near the horizon are small in the picture
    tau = np.zeros_like(T)
    for a, b in ((1.5, 1.2), (3.5, 2.), (7., 2.8), (12., 3.6), (19., 4.4), (28., 5.)):
        a = a * reach * den * grow
        tau += nd.map_coordinates(T, (ii + dy * a, jj + dx * a), order=1, mode='nearest') * b
    a = 5. * den * grow
    face = H - nd.map_coordinates(H, (ii + dy * a, jj + dx * a), order=1, mode='nearest')
    return np.exp(-tau * k / 6.), np.clip(.5 + face * 1.7, 0, 1)


PAL = {
    # the evening before anything has been won: heavier, redder
    'shut': dict(air=((0, '#ffe9a6'), (26, '#ffc565'), (62, '#ff9448'), (112, '#f0645a'), (176, '#bb4a80'), (250, '#74408e'), (330, '#413488'), (430, '#2a2864')),
                 cloud=((0., '#3f2f6c'), (.18, '#5a3a7e'), (.36, '#8a4486'), (.54, '#c85476'), (.70, '#f07a58'), (.85, '#ffae54'), (1., '#ffe6a0')),
                 veil='#ff9a74', cover=.02),
    # afterwards: the same sky swept clean
    'sea': dict(air=((0, '#fff2bc'), (26, '#ffd684'), (62, '#ffae6a'), (112, '#f98a80'), (176, '#d470a0'), (250, '#8e62b4'), (330, '#5452a8'), (430, '#353f88')),
                cloud=((0., '#5a4a92'), (.18, '#7654a0'), (.36, '#a862a8'), (.54, '#e07898'), (.70, '#fb9a7e'), (.85, '#ffc87c'), (1., '#fff0c0')),
                veil='#ffb898', cover=.09),
}


def sky(W, H, den, horizon, vp, sun, kind='shut', focal=600., seed=5):
    P = PAL[kind]
    w, h = int(W * den), int(H * den)
    X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) / den, (np.arange(h, dtype=np.float32) + .5) / den)
    d = np.sqrt(((X - sun[0]) * .62) ** 2 + ((Y - sun[1]) * 1.12) ** 2)
    low = np.clip((horizon - Y) / 60., 0, 1)
    a = ramp(d * (.80 + .20 * low), *P['air'])
    rng = np.random.default_rng(seed)
    grain = nd.zoom(rng.random((h // 24 + 2, w // 24 + 2)).astype(np.float32), 24, order=3)[:h, :w] - .5
    a *= (1 + grain[..., None] * .035)

    def into(c, k):
        a[:] = a + (c - a) * np.clip(k, 0, 1)[..., None]
    # high thin ice, combed out by the wind
    T, n, far = ceiling(X, Y, vp, horizon, focal, 900., 420., 3.4, seed + 3, .02, .55, 6, den, (2.2, .4), .9)
    into(_rgb(P['veil']), T * .42 * smooth(8, 60, horizon - Y))
    # the ceiling itself: rows of cloud with holes, burning along every edge that looks at the sun
    T, n, far = ceiling(X, Y, vp, horizon, focal, 300., 172., 1.55, seed + 11, P['cover'], .30, 6, den, (.35, .1))
    fade = smooth(3, 26, horizon - Y)
    T *= fade
    Hh = nd.gaussian_filter(T * (.55 + .9 * np.clip(n + .35, 0, 1)), .8 * den)
    l, face = lit_from(T, Hh, X, Y, sun, den, 1.0, 1.35)
    near = 1 - smooth(60, 420, d)
    v = l * .62 + (face - .34) * .95 + (1 - T) * .20 + near * .16 - .04
    v = steps(v * (.72 + .34 * near), 7, .34)
    into(ramp(v, *P['cloud']), smooth(.10, .55, T) * .96)
    # the sun: a disc, its halo and the light in the air round it
    r = np.hypot(X - sun[0], Y - sun[1])
    for rad, c, k, p in ((330, '#ff8a4a', .30, 2.), (150, '#ffb45c', .42, 2.), (62, '#ffdf96', .62, 1.7)):
        q = k * np.clip(1 - r / rad, 0, 1) ** p
        a[:] = a + (1 - a) * _rgb(c) * q[..., None]
    into(_rgb('#fffbe6'), 1 - smooth(15.2, 16.6, r))
    return np.clip(a, 0, 1)


# ------------------------------------------------------------------------------------------ the wheel, the pier, the light in the air
Q = 4                                                          # drawn this much larger, then shrunk
BULBS = ('#ffe6a8', '#ff9ac8', '#a4ecff')


def _canvas(w, h, den):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (int(w * den * Q), int(h * den * Q)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), den * Q


def _down(im):
    from PIL import Image
    a = np.asarray(im, np.float32) / 255
    a[..., :3] *= a[..., 3:]
    h, w = a.shape[0] // Q, a.shape[1] // Q
    a = a[:h * Q, :w * Q].reshape(h, Q, w, Q, 4).mean((1, 3))
    a[..., :3] /= np.maximum(a[..., 3:], 1e-4)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


def _bulb(im, x, y, r, c, k, halo=3.4):
    """a lamp with its own little fog"""
    n = int(r * halo) + 2
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32)
    d = np.hypot(xx - (x % 1), yy - (y % 1))
    al = np.clip(1 - d / (r * halo), 0, 1) ** 2.2 * .55 * k + (1 - smooth(r * .8, r * 1.15, d))
    c = np.array(post.rgbf(c), np.float32)
    core = (1 - smooth(r * .3, r, d))[..., None]
    from PIL import Image
    q = np.dstack([np.clip(c * (1 - core) + core * np.array([1, .98, .9]), 0, 1), np.clip(al, 0, 1)])
    im.alpha_composite(Image.fromarray((q * 255).astype(np.uint8), 'RGBA'), (int(x) - n, int(y) - n))


def wheel_rim(r, den, lit, iron='#46285a', edge='#ff9a5a'):
    """the turning part, centred; sun on the left while it stands still, bulbs when it runs"""
    pad = 5
    im, g, q = _canvas(2 * (r + pad), 2 * (r + pad), den)
    c = (r + pad) * q
    P = lambda a, k: (c + r * k * q * math.cos(a), c + r * k * q * math.sin(a))
    n = 32
    for k, w in ((1., 1.25), (.91, .8), (.46, .7)):
        g.ellipse([c - r * k * q, c - r * k * q, c + r * k * q, c + r * k * q], outline=iron, width=max(1, int(w * q)))
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        g.line([P(a, 1.), P(b, .91)], fill=iron, width=max(1, int(.42 * q)))
    for i in range(16):
        a = 2 * math.pi * i / 16
        for o in (-.018, .018):
            g.line([(c, c), P(a + o, 1.)], fill=iron, width=max(1, int(.48 * q)))
    if not lit:                                                 # the low sun catches the iron on its side
        for i in range(60):
            a = math.pi * (.62 + .76 * i / 59)
            g.line([P(a, 1.012), P(a + .045, 1.012)], fill=edge, width=max(1, int(.5 * q)))
    g.ellipse([c - 2.6 * q, c - 2.6 * q, c + 2.6 * q, c + 2.6 * q], fill='#c8784a' if not lit else '#ffd890', outline=iron, width=int(.6 * q))
    if lit:
        for i in range(16):
            a = 2 * math.pi * i / 16
            for j, k in enumerate((.22, .34, .58, .70, .82)):
                _bulb(im, *P(a, k), .55 * q, BULBS[(i + j) % 3], .8)
        for i in range(64):
            _bulb(im, *P(2 * math.pi * (i + .5) / 64, 1.), .62 * q, BULBS[i // 2 % 3], 1.)
    return _down(im)


def wheel_legs(r, below, den, lit, iron='#46285a'):
    """what stands still: two pairs of legs and the platform; hub at (r + 5, 5)"""
    im, g, q = _canvas(2 * (r + 5), below + 5, den)
    c, y = (r + 5) * q, 5 * q
    for sd in (-1, 1):
        g.line([(c, y), (c + sd * r * .60 * q, y + below * q)], fill=iron, width=int(1.7 * q))
        g.line([(c, y), (c + sd * r * .34 * q, y + below * q)], fill=iron, width=int(.9 * q))
    for t in (.42, .74):
        g.line([(c - r * .60 * t * q, y + below * t * q), (c + r * .60 * t * q, y + below * t * q)], fill=iron, width=int(.7 * q))
    if lit:
        for sd in (-1, 1):
            for i in range(1, 11):
                t = i / 11
                _bulb(im, c + sd * r * .60 * t * q, y + below * t * q, .6 * q, '#ffe2a0', .9)
    return _down(im)


def gondola(c, den, lit, size=6.4):
    """hangs from the point (size * .9, 1)"""
    im, g, q = _canvas(size * 1.8, size * 2., den)
    x, s = size * .9 * q, size * q
    dk = tuple(int(v * 150) for v in post.rgbf(c))
    g.line([(x, q), (x - s * .40, s * .62)], fill='#46285a', width=max(1, int(.4 * q)))
    g.line([(x, q), (x + s * .40, s * .62)], fill='#46285a', width=max(1, int(.4 * q)))
    g.polygon([(x - s * .62, s * .62), (x, s * .22), (x + s * .62, s * .62)], fill=c)
    g.rectangle([x - s * .40, s * .62, x + s * .40, s * 1.0], fill='#ffdc90' if lit else '#6a3a5e')
    g.pieslice([x - s * .50, s * .52, x + s * .50, s * 1.46], 0, 180, fill=dk)
    g.rectangle([x - s * .50, s * .94, x + s * .50, s * 1.03], fill=c)
    return _down(im)


def rays(size, seed=3):
    """beams of a low sun, white on nothing, centred: laid over the picture by the game, turning very slowly"""
    from PIL import Image
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / (size / 2) - 1 + 1 / size
    r, a = np.hypot(xx, yy), np.arctan2(yy, xx)
    rng = np.random.default_rng(seed)
    f = np.zeros_like(a)
    for n in (5, 9, 14, 23, 37):
        f += np.sin(a * n + rng.uniform(0, 6.28)) / math.sqrt(n)
    f = smooth(.15, 1.0, f)
    al = f * np.clip(1 - r, 0, 1) ** 1.6 * smooth(.03, .22, r)
    o = np.full((size, size, 4), 255, np.uint8)
    o[..., 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(o, 'RGBA')


def beyond(im, den, horizon, sun, wheel, kind, vp=545):
    """what lies between the end of the street and the sky, painted into the sky picture: the sea with the sun's road, the pier"""
    if kind != 'sea':
        return im
    a = np.asarray(im.convert('RGB'), np.float32) / 255
    h, w = a.shape[:2]
    X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) / den, (np.arange(h, dtype=np.float32) + .5) / den)
    below = Y - horizon
    n = vnoise(X * .30 / np.maximum(below, 1.) * 6, 60 / np.maximum(below, .8), 3)
    sea = ramp(np.abs(X - sun[0]) / 260 + (n - .5) * .5, (0, '#ffd890'), (.25, '#f08a78'), (.6, '#a0609a'), (1., '#5a4a92'))
    road = np.exp(-((X - sun[0]) / (10 + below * 1.4)) ** 2) * smooth(.35, .6, n)
    sea = sea + (np.array([1, .96, .78]) - sea) * road[..., None]
    a = np.where((below > 0)[..., None], sea, a)
    from PIL import Image
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    o, g, q = _canvas(300, 80, den)                             # the pier: x 440.., its deck a little over the horizon
    ox, oy = 440, horizon - 70
    P = lambda x, y: ((x - ox) * q, (y - oy) * q)
    deck = horizon - 3.5
    for x in range(446, 740, 9):
        g.line([P(x, deck), P(x, horizon + 8)], fill='#4a2f62', width=int(.8 * q))
    g.rectangle([*P(444, deck - 1.2), *P(740, deck + 1.2)], fill='#5a3a6e')
    # helter-skelter on the left, the round roof of the carousel on the right
    g.polygon([P(462, deck), P(466, deck - 34), P(474, deck - 34), P(478, deck)], fill='#f0dcc0')
    for i in range(5):
        y = deck - 4 - i * 6.4
        g.line([P(461 + i * .7, y), P(479 - i * .7, y - 3.4)], fill='#d8483c', width=int(1.7 * q))
    g.polygon([P(464, deck - 34), P(470, deck - 44), P(476, deck - 34)], fill='#d8483c')
    g.line([P(470, deck - 44), P(470, deck - 49)], fill='#4a2f62', width=int(.5 * q))
    g.polygon([P(470, deck - 49), P(476, deck - 47.4), P(470, deck - 45.8)], fill='#ffd070')
    cx, cy = 497, deck - 13
    for i in range(8):
        t0, t1 = -1 + i / 4, -1 + (i + 1) / 4
        g.polygon([P(cx, cy - 13), P(cx + 15 * t0, cy + 1.5 * (1 - t0 * t0)), P(cx + 15 * t1, cy + 1.5 * (1 - t1 * t1))], fill=('#f4e2c4', '#d8483c')[i % 2])
    g.rectangle([*P(cx - 13, cy + 1), *P(cx + 13, deck)], fill='#ffc870')
    for i in range(7):
        g.line([P(cx - 12 + i * 4, cy), P(cx - 12 + i * 4, deck)], fill='#b8643c', width=int(.7 * q))
    g.line([P(cx, cy - 13), P(cx, cy - 19)], fill='#4a2f62', width=int(.5 * q))
    g.polygon([P(cx, cy - 19), P(cx + 6, cy - 17.4), P(cx, cy - 15.8)], fill='#5ac0d0')
    for i in range(12):
        t = i / 11
        _bulb(o, *P(cx - 15 + 30 * t, cy + 1.6 * (1 - (2 * t - 1) ** 2)), .6 * q, BULBS[i % 3], .9)
    for i in range(33):                                         # bulbs along the rail
        _bulb(o, *P(446 + i * 9, deck - 6 + 1.6 * math.cos(i * 2.1)), .62 * q, BULBS[i % 3], 1.)
    im.alpha_composite(_down(o), (int(ox * den), int(oy * den)))
    return im


if __name__ == '__main__':
    import sys
    from PIL import Image
    for kind in ('shut', 'sea'):
        o = sky(900, 480, 1.5, 330, 545, (520, 268), kind)
        Image.fromarray((o * 255).astype(np.uint8)).save(sys.argv[1] + f'_{kind}.png')
