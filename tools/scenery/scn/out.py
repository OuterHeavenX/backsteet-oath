"""From finished pictures to the files the game reads: WebP tiles, light map, patches, room.json, previews."""
import json
import os
import re

import numpy as np
from PIL import Image, ImageDraw

from . import post

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(os.path.abspath(os.path.join(HERE, '..', '..')), 'game')
BG = os.path.join(GAME, 'assets', 'bg2')
DRAFTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', '_layers')      # previews of skyline layers
Y0, Y1 = -28, 388            # painted height in units: 16:10 screens show a little more than 0..360
TILE = 2046                  # texels; 682 units at density 3, so joints fall on whole units
QUALITY = 95                 # master files; Godot stores them again as lossy WebP at IMPORT_Q
IMPORT_Q = .82

_IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="%s"

[params]

compress/mode=%d
compress/high_quality=false
compress/lossy_quality=%s
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
"""


def res(path):
    return 'res://' + os.path.relpath(path, GAME).replace(os.sep, '/')


def write_import(path, mode=1, q=IMPORT_Q):
    """import settings for a picture; an existing file keeps its uid"""
    f = path + '.import'
    if os.path.exists(f):
        with open(f) as fh:
            t = fh.read()
        if 'compress/mode=%d\n' % mode in t and 'mipmaps/generate=false' in t:
            return
    with open(f, 'w') as fh:
        fh.write(_IMPORT % (res(path), mode, q))


def save(img, path, q=QUALITY, lossless=False):
    """img = float RGBA or RGB array, or a PIL picture"""
    if not isinstance(img, Image.Image):
        a = post.to8(img)
        if a.shape[2] == 4 and a[..., 3].min() == 255:
            a = a[..., :3]
        img = Image.fromarray(a)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f'{path}.{os.getpid()}'          # whoever reads the old picture at this moment (a preview, the game) goes on reading it
    if path.endswith('.webp'):
        if lossless:
            img.save(tmp, 'WEBP', lossless=True, quality=100, method=6)
        else:
            img.save(tmp, 'WEBP', quality=q, method=6, alpha_quality=100)
        os.replace(tmp, path)
        write_import(path, 0 if lossless else 1)
    else:
        img.save(tmp, 'PNG', optimize=True)
        os.replace(tmp, path)
        write_import(path, 0)
    return os.path.getsize(path)


def tiles(img, folder, name):
    """cuts a wide picture into tiles the engine can load; returns the file names"""
    H, W = img.shape[:2]
    if H > 2048:
        raise SystemExit(f'{name}: {H} texels high, the limit is 2048')
    n, files, size = 0, [], 0
    for x in range(0, W, TILE):
        f = f'{name}_{n}.webp'
        size += save(img[:, x:x + TILE], os.path.join(folder, f))
        files.append(f)
        n += 1
    return files, size


def sprite(img, folder, name):
    """a moving part as <name>.webp. One wider than a tile is cut into <name>_0.webp, <name>_1.webp ..; its entry then says into how many (pieces(), room_life.gd
    _part), or a layer shows them (`files`), as the town below the big wheel does. Returns the (first) file name"""
    if img.shape[1] > TILE:
        return tiles(img, folder, name)[0][0]
    if img.shape[0] > 2048:                                  # higher than a tile: one above the other, see stack()
        for n, y in enumerate(range(0, img.shape[0], TILE)):
            save(img[y:y + TILE], os.path.join(folder, f'{name}_v{n}.webp'))
        return name + '_v0.webp'
    save(img, os.path.join(folder, name + '.webp'))
    return name + '.webp'


def pieces(img):
    """what the entry of a moving part needs to know about a picture sprite() has cut"""
    return dict(pieces=-(-img.shape[1] // TILE)) if img.shape[1] > TILE else {}


def front_y(y, pic, den, edge=360.):
    """`y` (lower edge of the picture) for a piece in front of the fight. When only its rim would look into a 16:9 picture (0..360) it reads as a hole in the
    ground: such a piece moves up until most of it shows (railings and broad solid things less), but never so far that its foot comes into the picture"""
    a = np.asarray(pic)[..., 3]
    a = a > (.24 if a.dtype.kind == 'f' else 60)
    rows, cols = np.where(a.any(1))[0], np.where(a.any(0))[0]
    if not len(rows):
        return y
    top, foot = y - (a.shape[0] - rows[0]) / den, y - (a.shape[0] - 1 - rows[-1]) / den
    if foot < edge:                                          # hangs into the picture from above, or stands in it
        return y
    high, wide = foot - top, (cols[-1] - cols[0]) / den
    solid = a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1].mean() > .7
    want = min(22. if wide > 150 else 32., (.5 if solid and wide > 70 else .85) * high)
    return round(float(y - min(max(0., want - (edge - top)), max(0., foot - edge - 1))), 2)


def stack(layers, folder):
    """A layer that shows a moving part higher than a tile (31 floors of a lift shaft) becomes several layers of the same name, one above the other:
    the engine moves layers by their name, so they stay together"""
    res = []
    for L in layers:
        name = os.path.splitext((L.get('files') or [''])[0])[0]
        n, y = 0, L.get('y', 0)
        while name and os.path.exists(os.path.join(folder, f'{name}_v{n}.webp')):
            f = f'{name}_v{n}.webp'
            with Image.open(os.path.join(folder, f)) as im:
                high = im.size[1]
            res.append(dict(L, file=f'../{L["file"].split("/")[-2]}/{f}' if '/' in L.get('file', '') else f, files=[f], y=round(y, 3)))
            y += high / L['density']
            n += 1
        if n == 0:
            res.append(L)
    return res


def hem(shape, den, wide=3.5, first=.7):
    """1 inside, falling to 0 at the rim: light that reaches farther than the region of a moving part must not end there like cut with scissors"""
    h, w = shape
    y, x = np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32)
    f = lambda q, n: np.clip((np.minimum(q, n - 1 - q) / den - first) / wide, 0, 1)
    q = np.minimum(f(y, h)[:, None], f(x, w)[None, :])
    return q * q * (3 - 2 * q)


def resew(path, cell, cols, frames, den, wide=3.5):
    """the same for a finished picture of a moving part: every side of its cells where the picture runs into the rim. Returns those sides"""
    im = np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255
    (w, h), sides = cell, []
    A = [im[(i // cols) * h:(i // cols + 1) * h, (i % cols) * w:(i % cols + 1) * w, 3] for i in range(frames)]
    q = np.ones((h, w), np.float32)
    ramp = lambda n: (lambda r: r * r * (3 - 2 * r))(np.clip(((np.arange(n, dtype=np.float32) - 1) / den - .7) / wide, 0, 1))
    for nm, edge, k in (('top', lambda a: a[2], ramp(h)[:, None]), ('bottom', lambda a: a[-3], ramp(h)[::-1, None]),
                        ('left', lambda a: a[:, 2], ramp(w)[None, :]), ('right', lambda a: a[:, -3], ramp(w)[None, ::-1])):
        if max(float((edge(a) > .75).sum()) for a in A) > 5 * den:
            q, sides = q * k, sides + [nm]
    if sides:
        for a in A:
            a *= q
        save(im, path)
    return sides


def atlas(cells, base, den, path, box, thr=.035, extra=False):
    """packs the frames of an animated patch into one picture, cropped to what moves (extra: to what the base does not show).
    Returns the entry for room.json"""
    from scipy import ndimage as nd
    m = np.zeros(base.shape[:2], bool)
    ref = base if extra else cells[0]
    for c in cells[0 if extra else 1:]:
        m |= nd.gaussian_filter(np.abs(c[..., :3] * c[..., 3:] - ref[..., :3] * ref[..., 3:]).max(-1) + np.abs(c[..., 3] - ref[..., 3]), .6 * den) > thr
    if not m.any():
        m[:] = True
    m = nd.binary_dilation(nd.binary_opening(m, iterations=1), iterations=int(2 * den))
    k = np.clip(nd.gaussian_filter(m.astype(np.float32), .8 * den) * 1.2, 0, 1) * hem(m.shape, den)
    ys, xs = np.where(k > .01)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    w, h = x1 - x0 + 2, y1 - y0 + 2                       # one empty texel around every cell
    cols = max(1, min(len(cells), 2046 // w))
    rows = (len(cells) + cols - 1) // cols
    if rows * h > 2048:
        raise SystemExit(f'{path}: animation too large ({cols}x{rows} cells of {w}x{h} texels)')
    sheet = np.zeros((rows * h, cols * w, 4), np.float32)
    for i, c in enumerate(cells):
        q = c[y0:y1, x0:x1].copy()
        q[..., 3] *= k[y0:y1, x0:x1]
        yy, xx = (i // cols) * h + 1, (i % cols) * w + 1
        sheet[yy:yy + h - 2, xx:xx + w - 2] = q
    save(sheet, path)
    return dict(file=os.path.basename(path), x=round(box[0] + (x0 - 1) / den, 3), y=round(box[2] + (y0 - 1) / den, 3), density=den,
                cell=[int(w), int(h)], cols=int(cols), frames=len(cells))


def fresh_folder(path):
    """an empty working folder inside .cache"""
    os.makedirs(path, exist_ok=True)
    for f in os.listdir(path):
        os.remove(os.path.join(path, f))
    return path


def swap_room(new, folder, keep=()):
    """the finished files take the place of the old ones in one go, so the game never sees half a room. Pictures an earlier build wrote
    (old PNG art included) go, except names in `keep`; a picture that keeps its name keeps its .import file and so its uid"""
    os.makedirs(folder, exist_ok=True)
    fresh = [f for f in os.listdir(new) if not f.endswith('.import')]
    for f in os.listdir(folder):
        base = f[:-7] if f.endswith('.import') else f
        if base.endswith(('.png', '.webp')) and base not in keep and base not in fresh:
            os.remove(os.path.join(folder, f))
    for f in sorted(fresh, key=lambda f: f == 'room.json'):
        note = os.path.join(new, f + '.import')
        if os.path.exists(note):
            with open(note) as fh:
                write_import(os.path.join(folder, f), int(re.search(r'compress/mode=(\d)', fh.read()).group(1)))
            os.remove(note)
        os.replace(os.path.join(new, f), os.path.join(folder, f))


def light_png(p, den, x0, y0, W, look, path, level=.8, strength=.62, tint=(1., 1., 1.), walk=(218, 344), cell=8, floor=.47):
    """light.png: what the light of the painted room does to the people standing in it. 204 = unchanged.
    level = mean brightness in the walk band (1 = unchanged, night rooms about .72); floor = nobody gets darker than this"""
    e, w = post.light_map(p, den, y0, look)
    W = int(round(W))
    cw, ch = (W + cell - 1) // cell, 360 // cell
    out = np.zeros((ch, cw, 3), np.float32)
    H_, W_ = e.shape[:2]
    for j in range(ch):
        yy = int(np.clip(((min(max(j * cell + cell / 2, walk[0] + 4), walk[1] - 4)) - y0) * den, 0, H_ - 1))
        xs = np.clip(((np.arange(cw) * cell + cell / 2 - x0) * den).astype(int), 0, W_ - 1)
        out[j] = e[yy, xs]
    band = out[walk[0] // cell:walk[1] // cell + 1]
    m = post.lum(band).mean()
    k = out / max(m, 1e-4)
    g = post.lum(k)[..., None]
    k = g + (k - g) * .45                                    # keep only part of the colour of the light
    k = np.power(np.maximum(k, .05), strength) * level * np.asarray(tint, np.float32)
    im = np.clip(np.maximum(k, floor * np.asarray(tint, np.float32)) * 204, 96, 250)
    Image.fromarray(im.astype(np.uint8)).save(path)
    write_import(path, 0)
    return im


# ---------------------------------------------------------------------------------------------- previews
def backdrop(layers, x0, x1, y0, y1, den, view_left=None):
    """sky and skyline layers the way the engine shows them with the left screen edge at view_left"""
    W, H = round((x1 - x0) * den), round((y1 - y0) * den)
    im = Image.new('RGBA', (W, H), (92, 84, 120, 255))
    vl = x0 if view_left is None else view_left
    for L in layers:
        f = os.path.join(BG, L['file'].replace('../', '')) if not os.path.isabs(L['file']) else L['file']
        if not os.path.exists(f):
            f = os.path.join(DRAFTS, os.path.splitext(os.path.basename(f))[0] + '.png')          # the last preview of that layer
        if not os.path.exists(f):
            continue
        t = Image.open(f).convert('RGBA')
        k = den * L['width'] / t.width if L.get('width') else den / L.get('density', 2)
        t = t.resize((max(1, round(t.width * k)), max(1, round(t.height * k))), Image.LANCZOS)
        y = round((L.get('y', 0) - y0) * den)
        if L.get('repeat', True):
            x, step = -(round(vl * L.get('parallax', 0) * den) % t.width) + round((vl - x0) * den) % t.width - t.width, t.width
        else:                                                    # a single picture, such as the far wheel, stands at its own x
            x, step = round((L.get('x', 0) - vl * L.get('parallax', 0) + vl - x0) * den), W + t.width
        while x < W:
            im.alpha_composite(t, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0))) if x + t.width > 0 and y + t.height > 0 else None
            x += step
    return im


def actor(im, cid, x, y, x0, y0, den, anim='idle', i=0, flip=False):
    from .sprites import sharp
    p, ox, oy, d = sharp(cid, anim, i)
    t = p.transpose(Image.FLIP_LEFT_RIGHT) if flip else p
    if flip:
        ox = p.width - ox
    k = den / d
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    cx, cy = (x - x0) * den, (y - y0) * den
    ImageDraw.Draw(sh).ellipse((cx - 13 * den, cy - 4.2 * den, cx + 13 * den, cy + 4.2 * den), fill=(12, 8, 24, 95))
    im.alpha_composite(sh)
    t = t.resize((max(1, round(t.width * k)), max(1, round(t.height * k))), Image.LANCZOS)
    px, py = round(cx - ox * k), round(cy - oy * k)
    im.alpha_composite(t, (max(px, 0), max(py, 0)), (max(-px, 0), max(-py, 0)))


def glows(im, gl, x0, y0, den):
    """the engine's soft lamp discs ("screen" blending that cannot clip)"""
    a = np.asarray(im.convert('RGB'), np.float32) / 255
    H, W = a.shape[:2]
    for g in gl:
        r, cx, cy = g['r'] * den, (g['x'] - x0) * den, (g['y'] - y0) * den
        ax0, ax1, ay0, ay1 = max(0, int(cx - r)), min(W, int(cx + r) + 1), max(0, int(cy - r)), min(H, int(cy + r) + 1)
        if ax1 <= ax0 or ay1 <= ay0:
            continue
        yy, xx = np.mgrid[ay0:ay1, ax0:ax1]
        d = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1) ** 2 * g['energy']
        c = post.rgbf(g['color'])
        s = a[ay0:ay1, ax0:ax1]
        a[ay0:ay1, ax0:ax1] = s + (1 - s) * c * d[..., None]
    return Image.fromarray(post.to8(a)).convert('RGBA')


def guides(im, x0, y0, den, walk=(218, 344)):
    """ruler: x every 50 units, the lines y 0, 120 (top of a phone screen), 360 and the walk band"""
    d = ImageDraw.Draw(im)
    W, H = im.size
    for y, c in ((0, '#ffffff'), (120, '#50ffb0'), (walk[0], '#ffd040'), (walk[1], '#ffd040'), (360, '#ffffff')):
        yy = (y - y0) * den
        d.line((0, yy, W, yy), fill=c, width=1)
        d.text((2, yy + 1), str(y), fill=c)
    x = int(np.ceil(x0 / 50) * 50)
    while (x - x0) * den < W:
        xx = (x - x0) * den
        d.line((xx, 0, xx, 6 * den), fill='#ffffff')
        d.text((xx + 2, 0), str(x), fill='#ffffff')
        x += 50
    return im


def sheet(ims, width=1600, gap=6):
    """several pictures on one sheet: side by side while there is room, then the next row; numbered from left to right"""
    rows, row, w = [], [], 0
    for im in ims:
        if row and w + im.width > width:
            rows.append(row)
            row, w = [], 0
        row.append(im)
        w += im.width + gap
    rows.append(row)
    W = max(sum(i.width + gap for i in r) - gap for r in rows)
    H = sum(max(i.height for i in r) + gap for r in rows) - gap
    o, y, n = Image.new('RGB', (W, H), '#101014'), 0, 0
    d = ImageDraw.Draw(o)
    for r in rows:
        x = 0
        for im in r:
            o.paste(im.convert('RGB'), (x, y))
            n += 1
            d.text((x + 4, y + 2), str(n), fill='#ffffff', stroke_width=2, stroke_fill='#000000')
            x += im.width + gap
        y += max(i.height for i in r) + gap
    return o


def dump(path, meta):
    meta = {k: v for k, v in meta.items() if v is not None}                     # META of a room: clouds=None takes the clouds of its district away
    with open(path, 'w') as fh:
        json.dump(meta, fh, indent=1, default=lambda n: round(n.item(), 4))   # a number out of numpy
        fh.write('\n')
