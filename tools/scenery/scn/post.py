"""Ink and paint: turns Blender's linear passes into the finished illustrated picture (numpy and numba only, no bpy).

Order: haze by distance -> bloom -> exposure and tone curve -> grade -> brush strokes -> ink lines -> light sharpening.
Everything is tuned in screen units, so a density 1 preview and a density 3 final look the same.
"""
import numpy as np
from numba import njit, prange
from scipy import ndimage as nd

LOOK = dict(
    exposure=1.0, white=6.0, sat=1.10, contrast=1.06,
    lift='#0c0a18', gain='#fffaf2',            # colour of the darkest and of the brightest tone
    shadow_tint='#3a3470', light_tint='#ffcf90', tint=.10,   # split toning strength
    bloom=.45, bloom_at=1.3,                   # glow around lamps, threshold in linear light
    haze=0., haze_color='#e8a088', haze_from=6., haze_to=40.,  # metres behind the facade plane
    paint=.62, brush=1.25,                     # brush size in units
    ink='#1a1020', ink_a=.80, ink_w=.52, ink_tint=.30,
    sharpen=.35,
)


def load(path):
    import OpenEXR
    ch = {}
    for part in OpenEXR.File(path, separate_channels=True).parts:
        for k, c in part.channels.items():
            ch[k] = np.array(c.pixels, dtype=np.float32)
    return ch


def size(path):
    """(width, height) of a kept render without reading its pixels"""
    import OpenEXR
    lo, hi = OpenEXR.File(path, separate_channels=True, header_only=True).parts[0].header['dataWindow']
    return int(hi[0] - lo[0]) + 1, int(hi[1] - lo[1]) + 1


def save(path, ch):
    """writes channels as `load` returned them, in the layout Blender uses: one part per pass"""
    import OpenEXR
    parts = {}
    for k, v in ch.items():
        half = any(w in k for w in ('.Combined.', '.Noisy Image.', '.Diffuse Color.', '.Emission.'))
        parts.setdefault(k.rsplit('.', 1)[0], {})[k] = np.ascontiguousarray(v, np.float16 if half else np.float32)
    head = lambda n: dict(name=n, compression=OpenEXR.ZIPS_COMPRESSION, type=OpenEXR.scanlineimage)
    OpenEXR.File([OpenEXR.Part(head(n), c, n) for n, c in parts.items()]).write(path)


def lay(ch, new, x, y, feather):
    """puts the freshly rendered channels `new` into the picture `ch` with their corner at texel (x, y). Colour runs into the old
    picture over `feather` texels, except along the picture's own border; depth and object numbers change in the middle of that seam.
    Returns how much the two differ along the seam: more than about .03 means that the old picture is of an older set"""
    k0 = next(iter(ch))
    H, W = ch[k0].shape
    h, w = new[k0].shape
    xx, yy = np.arange(w) + .5, np.arange(h) + .5
    m = np.ones((h, w), np.float32)
    for inside, d, across in ((x > 0, xx, True), (x + w < W, w - xx, True), (y > 0, yy, False), (y + h < H, h - yy, False)):
        if inside:
            f = np.clip(d / feather, 0, 1).astype(np.float32)
            m = np.minimum(m, f[None, :] if across else f[:, None])
    seam = m < 1
    hard = m > .5
    old = {k: v[y:y + h, x:x + w] for k, v in ch.items()}
    ids = next(k for k in ch if 'Object Index' in k)
    a, b = np.round(old[ids]).astype(np.int64), np.round(new[ids]).astype(np.int64)
    name, top = {}, int(np.round(ch[ids]).max()) + 1                    # a set with one object more numbers everything behind it differently
    for i in np.unique(b):
        v, n = np.unique(a[(b == i) & seam], return_counts=True)
        if not n.size:
            v, n = np.unique(a[b == i], return_counts=True)
            if n.max() < .5 * n.sum():
                v = np.array([top])
                top += 1
        name[i] = int(v[n.argmax()] if v.size > 1 else v[0])
    now = np.zeros_like(new[ids])
    for i, j in name.items():
        now[b == i] = j
    rgb = [k for k in ch if '.Combined.' in k and k[-1] in 'RGB']
    off = max(float(np.abs(np.minimum(old[k], 1.5) - np.minimum(new[k], 1.5))[seam].mean()) for k in rgb) if seam.any() else 0.
    for k in ch:
        v = now if k == ids else new[k]
        old[k][:] = np.where(hard, v, old[k]) if ('Object Index' in k or 'Depth' in k) else old[k] * (1 - m) + v * m
    return off


def _pick(ch, name, comps):
    return np.stack([ch[[k for k in ch if k.endswith('.' + name + '.' + c)][0]] for c in comps], -1)


def passes(path):
    ch = load(path)
    c = _pick(ch, 'Combined', 'RGBA')
    a = np.clip(c[..., 3], 0, 1)
    out = dict(rgb=c[..., :3] / np.maximum(a, 1e-3)[..., None], a=a, nrm=_pick(ch, 'Normal', 'XYZ'),
               oid=np.round(ch[[k for k in ch if 'Object Index' in k][0]]).astype(np.int32),
               dep=ch[[k for k in ch if k.endswith('Depth.Z') or k.endswith('Depth.V')][0]],
               emi=_pick(ch, 'Emission', 'RGB').max(-1), alb=_pick(ch, 'Diffuse Color', 'RGB'))
    return out


def clean(p, den):
    """Depth and object number come from the first light path only. Where that one bounced off a window pane they describe the
    glass and not the room behind it: single wrong pixels that would turn into blotches of ink. The averaged normal is shorter
    than 1 behind glass, which tells where to look; the glass is always nearer than the room, so wrong pixels are pits."""
    if p.get('clean'):
        return
    p['clean'] = True
    n = np.linalg.norm(p['nrm'], axis=-1)
    d, solid = p['dep'], p['a'] > .5
    pane = nd.binary_dilation(solid & (n < .985) & (n > .3), iterations=1)
    k = 5 if den >= 2 else 3
    bad = pane & (nd.grey_closing(np.where(solid, d, d[solid].max() if solid.any() else 0), size=(k, k), mode='nearest') - d > .04)
    if bad.any() and not bad.all():
        i = nd.distance_transform_edt(bad, return_distances=False, return_indices=True)
        p['dep'], p['oid'] = d[i[0], i[1]], p['oid'][i[0], i[1]]


def rgbf(c):
    c = c.lstrip('#')
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def to_lin(c):
    v = rgbf(c)
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4).astype(np.float32)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, 12.92 * x, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055).astype(np.float32)


LW = np.array([.2126, .7152, .0722], np.float32)


def lum(x):
    return x @ LW


def blur(x, s):
    return nd.gaussian_filter(x, (s, s, 0) if x.ndim == 3 else s, mode='nearest', truncate=3.)


def _bigblur(x, s):
    """wide blur on a quarter-size copy"""
    k = max(1, int(s / 6))
    if k == 1:
        return blur(x, s)
    H, W = x.shape[:2]
    h, w = (H + k - 1) // k, (W + k - 1) // k
    p = np.pad(x, ((0, h * k - H), (0, w * k - W), (0, 0)), 'edge').reshape(h, k, w, k, -1).mean((1, 3))
    p = blur(p, s / k)
    yy, xx = (np.arange(H) + .5) / k - .5, (np.arange(W) + .5) / k - .5
    y0, x0 = np.clip(np.floor(yy).astype(int), 0, h - 1), np.clip(np.floor(xx).astype(int), 0, w - 1)
    y1, x1 = np.minimum(y0 + 1, h - 1), np.minimum(x0 + 1, w - 1)
    fy, fx = np.clip(yy - y0, 0, 1).astype(np.float32)[:, None, None], np.clip(xx - x0, 0, 1).astype(np.float32)[None, :, None]
    a = p[y0][:, x0] * (1 - fx) + p[y0][:, x1] * fx
    b = p[y1][:, x0] * (1 - fx) + p[y1][:, x1] * fx
    return a * (1 - fy) + b * fy


def tone(rgb, L):
    """exposure and curve: hue is kept in the mids, very bright colours lean to white like film"""
    x = np.maximum(rgb, 0) * L['exposure']
    w2 = L['white'] ** 2
    l = lum(x)[..., None]
    ld = l * (1 + l / w2) / (1 + l)
    y = .6 * x * (ld / np.maximum(l, 1e-5)) + .4 * x * (1 + x / w2) / (1 + x)
    g = lum(y)[..., None]
    y = g + (y - g) * L['sat']
    over = np.clip(y.max(-1, keepdims=True) - 1, 0, 1)          # too bright a hue bleeds into white instead of clipping
    y = y * (1 - over) + np.clip(y, 0, 1) * over
    v = srgb(y)
    c = L['contrast']
    v = np.clip((v - .42) * c + .42, 0, 1)
    v = rgbf(L['lift']) * (1 - v) + v * rgbf(L['gain']) if L['lift'] else v
    t = L['tint']
    if t:
        g = lum(v)[..., None]
        sh, hi = rgbf(L['shadow_tint']), rgbf(L['light_tint'])
        v = v + t * ((1 - g) ** 2 * (sh - lum(sh)) + g ** 1.5 * (hi - lum(hi)))
    return np.clip(v, 0, 1).astype(np.float32)


# ---------------------------------------------------------------------------------------------- brush strokes
@njit(parallel=True, fastmath=True, cache=True)
def _aniso(img, ang, ani, keep, r):
    """anisotropic Kuwahara: each pixel takes the calmest of eight sectors of an ellipse that follows the edge"""
    H, W, _ = img.shape
    out = np.empty_like(img)
    R = int(np.ceil(r * 1.6))
    for y in prange(H):
        m = np.empty((8, 3), np.float32)
        s = np.empty((8, 3), np.float32)
        w = np.empty(8, np.float32)
        for x in range(W):
            if keep[y, x] > .98:
                out[y, x] = img[y, x]
                continue
            A = ani[y, x]
            c, n = np.cos(ang[y, x]), np.sin(ang[y, x])
            a, b = r * (1 + .6 * A), r / (1 + .8 * A)
            m[:] = 0
            s[:] = 0
            w[:] = 0
            for dy in range(-R, R + 1):
                yy = min(max(y + dy, 0), H - 1)
                for dx in range(-R, R + 1):
                    u, v = (c * dx + n * dy) / a, (-n * dx + c * dy) / b
                    q = u * u + v * v
                    if q > 1:
                        continue
                    xx = min(max(x + dx, 0), W - 1)
                    g = np.exp(-2.2 * q)
                    if dx == 0 and dy == 0:
                        for k in range(8):
                            w[k] += g * .125
                            for i in range(3):
                                t = img[yy, xx, i]
                                m[k, i] += g * .125 * t
                                s[k, i] += g * .125 * t * t
                        continue
                    k = int((np.arctan2(v, u) + np.pi) * 1.2732395) & 7
                    w[k] += g
                    for i in range(3):
                        t = img[yy, xx, i]
                        m[k, i] += g * t
                        s[k, i] += g * t * t
            o0 = o1 = o2 = tot = 0.
            for k in range(8):
                if w[k] < 1e-6:
                    continue
                va = 0.
                for i in range(3):
                    m[k, i] /= w[k]
                    va += abs(s[k, i] / w[k] - m[k, i] * m[k, i])
                f = 1. / (1. + (np.sqrt(va) * 42.) ** 6)
                tot += f
                o0 += f * m[k, 0]
                o1 += f * m[k, 1]
                o2 += f * m[k, 2]
            if tot < 1e-9:
                out[y, x] = img[y, x]
            else:
                kp = keep[y, x]
                out[y, x, 0] = o0 / tot * (1 - kp) + img[y, x, 0] * kp
                out[y, x, 1] = o1 / tot * (1 - kp) + img[y, x, 1] * kp
                out[y, x, 2] = o2 / tot * (1 - kp) + img[y, x, 2] * kp
    return out


def strokes(img, r, keep):
    g = lum(img)
    gx, gy = nd.gaussian_filter(g, 1., order=(0, 1)), nd.gaussian_filter(g, 1., order=(1, 0))
    s = max(1., r * .9)
    E, F, G_ = nd.gaussian_filter(gx * gx, s), nd.gaussian_filter(gx * gy, s), nd.gaussian_filter(gy * gy, s)
    d = np.sqrt((E - G_) ** 2 + 4 * F * F)
    l1, l2 = .5 * (E + G_ + d), .5 * (E + G_ - d)
    ang = (.5 * np.arctan2(2 * F, E - G_) + np.pi / 2).astype(np.float32)
    ani = np.where(l1 + l2 > 1e-9, (l1 - l2) / np.maximum(l1 + l2, 1e-9), 0).astype(np.float32)
    return _aniso(img, ang, ani, keep.astype(np.float32), float(r))


# ---------------------------------------------------------------------------------------------- ink
def ink(p, den, L):
    dep, nrm, oid, a = p['dep'], p['nrm'], p['oid'], p['a']
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-4)       # behind glass the averaged normal is too short
    solid = a > .5
    far = (dep[solid].max() + 5) if solid.any() else 1e3
    d = np.where(solid, dep, far).astype(np.float32)

    def sh(x, dy, dx):
        return np.roll(x, (-dy, -dx), (0, 1))
    d2 = np.zeros_like(d)
    nn = np.zeros_like(d)
    ob = np.zeros_like(d)
    al = np.zeros_like(d)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        d2 = np.maximum(d2, np.abs(sh(d, dy, dx) + sh(d, -dy, -dx) - 2 * d))      # second difference: slopes give no line
        nn = np.maximum(nn, 1 - np.clip((sh(nrm, dy, dx) * nrm).sum(-1), -1, 1))
        ob = np.maximum(ob, (sh(oid, dy, dx) != oid).astype(np.float32))
        al = np.maximum(al, np.abs(sh(a, dy, dx) - a))
    k = np.maximum.reduce([np.clip((d2 - .05) / .25, 0, 1) * .85, np.clip((nn - .25) / .6, 0, 1) * .55,
                           ob * np.clip((d2 - .02) / .06, 0, 1), np.clip(al * 1.4, 0, 1)])
    k *= 1 - nd.maximum_filter((oid == 0).astype(np.float32), 3)
    k *= 1 - .92 * np.clip(nd.maximum_filter(np.clip(p['emi'] / 2., 0, 1), int(1.5 * den) | 1), 0, 1)
    crowd = nd.gaussian_filter(k, 2.5 * den)
    k *= 1 - .78 * np.clip((crowd - .20) / .32, 0, 1)                             # gratings and leaves: fewer lines
    s = L['ink_w'] * den / 2
    return np.clip(nd.gaussian_filter(k, s) * (1.15 + .8 * s), 0, 1)


# ---------------------------------------------------------------------------------------------- all together
def process(p, den, look=None, facade=None):
    """p = passes(...). Returns float RGBA 0..1 in sRGB, not premultiplied. facade = camera distance of the wall plane"""
    L = dict(LOOK, **(look or {}))
    clean(p, den)
    a, rgb = p['a'], p['rgb'].copy()
    if L['haze']:
        base = facade if facade is not None else 120.
        t = np.clip((p['dep'] - base - L['haze_from']) / (L['haze_to'] - L['haze_from']), 0, 1) * L['haze'] * (a > .01)
        t = t * (1 - .8 * np.clip(p['emi'], 0, 1))
        rgb = rgb * (1 - t[..., None]) + to_lin(L['haze_color']) * t[..., None]
    if L['bloom']:
        hot = np.minimum(np.maximum(rgb * L['exposure'] - L['bloom_at'], 0), 8) * a[..., None] / L['exposure']
        u = den
        rgb = rgb + L['bloom'] * (.45 * blur(hot, 1.4 * u) + .35 * _bigblur(hot, 5. * u) + .30 * _bigblur(hot, 15. * u))
    img = tone(rgb, L)
    sharp = nd.gaussian_filter((p['oid'] >= 4096).astype(np.float32), .4 * den)
    keep = np.clip(sharp * 1.6, 0, 1)
    if L['paint'] and den >= 1:
        q = strokes(img, max(1., L['brush'] * den / 2 + .4), keep)
        img = img + (q - img) * L['paint']
    if L['sharpen']:
        img = np.clip(img + (img - blur(img, .6 * den / 2 + .2)) * L['sharpen'], 0, 1)
    k = ink(p, den, L) * L['ink_a']
    g = lum(img)
    k = k * (1 - .8 * np.clip((g - .80) / .2, 0, 1))                              # light burns lines away
    ic = rgbf(L['ink'])
    t = ic * (1 - L['ink_tint'] * .6) + img * L['ink_tint']                       # a line is a darker version of what it sits on
    img = img * (1 - k[..., None]) + t * k[..., None]
    return np.concatenate([np.clip(img, 0, 1), a[..., None]], -1).astype(np.float32)


def to8(o):
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


def over(top, bottom):
    a = top[..., 3:]
    return np.concatenate([top[..., :3] * a + bottom[..., :3] * (1 - a), a + bottom[..., 3:] * (1 - a)], -1)


def light_map(p, den, y0, look, blur_u=9.):
    """light falling on the ground (picture divided by surface colour), as grey-ish RGB, same framing as the picture"""
    flat_ = (p['nrm'][..., 2] > .9) & (p['a'] > .9)
    alb = np.maximum(p['alb'], .03)
    e = np.minimum(p['rgb'] / alb, 12.) * flat_[..., None]
    w = flat_.astype(np.float32)
    s = blur_u * den
    return _bigblur(e, s) / np.maximum(_bigblur(w[..., None], s), 1e-3), w


def diff_patch(base, new, den, thr=.035, grow=1.5, feather=1.5, fade=(0, 0, 0, 0)):
    """pixels of `new` that differ from `base`, as an RGBA patch with a soft edge; returns (rgba, (x, y, w, h), mask) or None.
    Things that changed are cut out sharply; where only the light is a little different the patch gets thinner with the
    difference, so no edge shows. fade = (left, right, top, bottom) texels over which it runs out at the border of the region"""
    d = np.abs(new[..., :3] * new[..., 3:] - base[..., :3] * base[..., 3:]).max(-1) + np.abs(new[..., 3] - base[..., 3])
    m = nd.gaussian_filter(d, .6 * den) > thr
    m = nd.binary_opening(m, iterations=max(1, int(.5 * den)))
    if not m.any():
        return None
    m = nd.binary_dilation(m, iterations=int(round(grow * den)))
    m = nd.binary_closing(np.pad(m, 8), iterations=int(round(2 * den)))[8:-8, 8:-8]
    k = np.clip(nd.gaussian_filter(m.astype(np.float32), feather * den / 2) * 1.15, 0, 1)
    s = np.clip((nd.gaussian_filter(d, 2.5 * den) - .008) / .022, 0, 1)
    k = np.maximum(k, s * s * (3 - 2 * s))
    H, W = k.shape
    xx, yy = np.arange(W) + .5, np.arange(H) + .5
    for n, a, horizontal in zip(fade, (xx, W - xx, yy, H - yy), (True, True, False, False)):
        if n > 0:
            f = np.clip(a / n, 0, 1)
            f = (f * f * (3 - 2 * f)).astype(np.float32)
            k = k * (f[None, :] if horizontal else f[:, None])
    k = k.astype(np.float32)
    ys, xs = np.where(k > .01)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = new.copy()
    out[..., 3] *= k
    return out[y0:y1, x0:x1], (int(x0), int(y0), int(x1 - x0), int(y1 - y0)), k


def soft(o, s):
    """out-of-focus version of a sprite (blurs colour and edge together); s in texels"""
    pm = np.concatenate([o[..., :3] * o[..., 3:], o[..., 3:]], -1)
    b = nd.gaussian_filter(pm, (s, s, 0))
    a = np.clip(b[..., 3:], 0, 1)
    return np.concatenate([np.clip(b[..., :3] / np.maximum(a, 1e-3), 0, 1), a], -1).astype(np.float32)
