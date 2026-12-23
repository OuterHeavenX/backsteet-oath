"""Lamps that fail, over parts of a room that the story has changed.

`off_<name>.webp` shows a corner of the room with one lamp out. It is painted over the main picture, so where a story state lies under it
(a door that now stands open, a sign that is gone) it would bring back a trace of the old picture each time the lamp goes out. Such a
flicker is therefore kept as pure dimming: how much darker every texel gets. The engine multiplies it (room.json: "dim": true) with
whatever is there at that moment. Nothing is rendered for this; it works from the finished files.

The picture of a lamp ends somewhere, its light does not. The pictures of lamps that light a wall therefore run out softly over RUN units before
their border (run_out), dimming or not."""
import os

import numpy as np
from PIL import Image
from scipy import ndimage as nd

from . import out

DARK = .02          # texels darker than this say little about how much light they lose
RUN = 45.           # units over which the light of a lamp that is out runs out before the border of its picture
WIDE, SEEN = 90, 6.     # a picture at least so many units wide and high lights a wall; so many grey levels at its edge are seen as a box
LUM = np.float32((.3, .59, .11))


def _file(folder, f):
    p = os.path.normpath(os.path.join(folder, f))
    if os.path.exists(p):
        return p
    if f.startswith('../'):
        return os.path.join(out.BG, f[3:])
    return os.path.join(os.path.dirname(os.path.normpath(folder)), f)       # a mood may name a file of its room


def _read(folder, f):
    with Image.open(_file(folder, f)) as im:
        return np.asarray(im.convert('RGBA')).astype(np.float32) / 255


def _under(folder, layers, box, den):
    """what the given layers (files side by side) show in box = (x, y, w, h), x and y in units, w and h in texels: premultiplied RGBA"""
    x, y, w, h = box
    pic = np.zeros((h, w, 4), np.float32)
    for L in layers:
        at = round(((L.get('x') or 0) - x) * den)
        top = round(((L.get('y') or 0) - y) * den)
        for f in L['files']:
            p = _read(folder, f)
            ph, pw = p.shape[:2]
            x0, x1, y0, y1 = max(0, at), min(w, at + pw), max(0, top), min(h, top + ph)
            if x1 > x0 and y1 > y0:
                q = p[y0 - top:y1 - top, x0 - at:x1 - at]
                a = q[..., 3:]
                pic[y0:y1, x0:x1] = pic[y0:y1, x0:x1] * (1 - a) + np.concatenate([q[..., :3] * a, a], -1)
            at += pw
    return pic


def _gate(e):
    return e.get('requires') or '', e.get('unless') or ''


def _apart(e, L):
    """the lamp and the state are never seen together"""
    (r, u), (R, U) = _gate(e), _gate(L)
    parts = lambda s, by: {t.strip() for t in s.split(by) if t.strip()}
    return bool(R and parts(R, '|') <= parts(u, '|') or U and parts(U, '&') <= parts(r, '&'))


def ghosts(folder, meta, least=2.):
    """[(entry, the states it is painted over, the picture it was painted on, square units of ghost)] for the flickers that need it"""
    den = meta.get('density', 3)
    here = [L for L in meta['layers'] if L.get('files') and L.get('parallax', 1.0) == 1.0 and L.get('density', 2) == den]
    base = [L for L in here if L['name'] == 'base']
    states = [L for L in here if any(_gate(L))]
    found = []
    for e in meta['life']:
        if e['type'] != 'flicker' or e.get('dim') or e.get('parallax', 1.0) != 1.0 or e.get('density', 2) != den or 'file' not in e:
            continue
        own = [L for L in states if L.get('requires') and L['requires'] == e.get('requires') or _gate(L) == _gate(e)]    # the state it belongs to
        near = [L for L in states if L not in own and not _apart(e, L)]
        if not near:
            continue
        p = _read(folder, e['file'])
        h, w = p.shape[:2]
        box = (e['x'], e['y'], w, h)
        under = _under(folder, base + own, box, den)
        worst, over = 0., []
        for L in near:
            s = _under(folder, [L], box, den)
            solid = s[..., 3] > .5
            if solid.any():
                d = np.abs(s[..., :3] / np.maximum(s[..., 3:], 1e-3) - under[..., :3]).max(-1)
                g = float((p[..., 3] * solid * d).sum()) / den / den
                if g > least:
                    over.append((L['name'], s))
                    worst = max(worst, g)
        if over:
            found.append((e, over, under, worst))
    return found


def _step(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def dimming(p, under, over=(), den=3):
    """the picture of the lamp out (RGBA), what it lies on and the states that may lie there instead (premultiplied RGBA) -> how much light
    is left (RGB), and where (A). Under a state only the soft fall of the light counts, no edges of what stood there before; and what is
    brighter there than the old picture has a light of its own"""
    k = p[..., 3] * np.clip((under[..., 3] - .9) / .1, 0, 1)                 # not over the open sky
    new, old = under[..., :3] * (1 - k[..., None]) + p[..., :3] * k[..., None], under[..., :3]
    left = np.clip((p[..., :3] + DARK) / (old + DARK), 0, 1)
    if over:
        s = 2.5 * den
        blur = lambda x, s=s: nd.gaussian_filter(x, (s, s, 0) if x.ndim == 3 else s)
        soft = np.clip((blur(new) + DARK) / (blur(old) + DARK), 0, 1).mean(-1, keepdims=True)
        lum = lambda x: x @ np.float32((.3, .59, .11))
        there, own = np.zeros_like(k), np.zeros_like(k)
        for s in over:
            see = s[..., :3] + old * (1 - s[..., 3:])
            wide = lambda m: np.clip(blur(nd.grey_dilation(m, size=(int(2 * den) | 1,) * 2), .5 * den), 0, 1)
            gain = np.clip((blur(see) + DARK) / (blur(old) + DARK), .4, 2.5)            # the same wall in a little more light is no change
            other = np.abs(see - old).max(-1) / (np.maximum(see, old).max(-1) + .15)
            there = np.maximum(there, wide(_step(np.abs(see - old * gain).max(-1), .06, .14) * _step(other, .14, .28)) * _step(nd.gaussian_filter(other, .4 * den), .05, .12))
            more = (blur(lum(see), .8 * den) + DARK) / (blur(lum(old), .8 * den) + DARK)
            own = np.maximum(own, _step(more, 1.15, 1.8) * nd.gaussian_filter(_step(np.abs(see - old).max(-1), .04, .10), .8 * den))
        own = np.clip(own * 1.3, 0, 1)
        there = np.maximum(there, own)
        soft = soft + (1 - soft) * own[..., None]
        left = left * (1 - there[..., None]) + soft * there[..., None]
    return np.concatenate([left, k[..., None]], -1).astype(np.float32)


def run_out(k, loss, den=3):
    """k = where the picture of a lamp that is out covers the lit one, loss = how much light is missing there (both 0..1). A ceiling lamp lights far
    more than its picture shows, and the eight units of fade every picture has (make.py, patch) leave the straight edges of a box, on a pale floor
    most of all. So the picture runs out over RUN units on each side. Where the lamp itself hangs nearer to a side than that, it runs out between
    the lamp and the border: the lamp still goes out. Done twice it changes nothing.
    -> (the new k, the grey levels of 255 it changed most, the grey levels at which half of a side ended before, units of fade left, right, top, bottom)"""
    h, w = k.shape
    core = nd.gaussian_filter(loss * (k > .5), .7 * den)
    ys, xs = np.where(core >= .5 * max(core.max(), 1e-3))                   # the lamp, and what hangs right in its light
    if not len(ys):
        return k, 0., 0., [8.] * 4
    x, y = np.arange(w) + .5, np.arange(h) + .5
    fades = [float(np.clip(q / den, 8., RUN)) for q in (xs.min(), w - 1 - xs.max(), ys.min(), h - 1 - ys.max())]
    a, b, c, d = (n * den for n in fades)
    window = (_step(y, 0, c) * _step(h - y, 0, d))[:, None] * (_step(x, 0, a) * _step(w - x, 0, b))[None, :]
    new = np.minimum(k, window).astype(np.float32)
    n, dark = 9 * den, k * loss * 255
    edge = max(float(np.median(q)) for q in (dark[n:-n, n:n + den], dark[n:-n, -n - den:-n], dark[-n - den:-n, n:-n])) if min(h, w) > 3 * n else 0.
    return new, float(((k - new) * loss).max() * 255), edge, fades


def boxes(folder, meta, least=2.):
    """[(entry, its picture as it ought to be, grey levels at the edge, fades)] for the lamps whose light visibly ends at the edges of a box: those kept
    as dimming, and of the others the ones that light a piece of wall (WIDE units each way). Small signs and bulbs in a row are left alone"""
    den = meta.get('density', 3)
    here = [L for L in meta['layers'] if L.get('files') and L.get('parallax', 1.0) == 1.0 and L.get('density', 2) == den]
    found = []
    for e in meta['life']:
        if e['type'] != 'flicker' or 'file' not in e or e.get('parallax', 1.0) != 1.0 or e.get('density', 2) != den:
            continue
        p = _read(folder, e['file'])
        h, w = p.shape[:2]
        if not e.get('dim') and min(h, w) < WIDE * den:
            continue
        under = _under(folder, [L for L in here if L['name'] == 'base' or any(_gate(L)) and _gate(L) == _gate(e)], (e['x'], e['y'], w, h), den)[..., :3]
        loss = np.clip((under * (1 - p[..., :3]) if e.get('dim') else under - p[..., :3]) @ LUM, 0, 1)
        k, much, edge, fades = run_out(p[..., 3], loss, den)
        if much > least and edge > SEEN:
            found.append((e, np.concatenate([p[..., :3], k[..., None]], -1), edge, fades))
    return found


def run(folder, meta, say=print):
    """turns the flickers of a finished folder that lie over story states into dimming, and lets the light of every wide lamp run out softly;
    returns how many pictures it wrote"""
    den = meta.get('density', 3)
    todo = [(e, [n for n, _ in over], dimming(_read(folder, e['file']), under, [s for _, s in over], den), g) for e, over, under, g in ghosts(folder, meta)]
    for e, over, pic, g in todo:
        out.save(pic, os.path.join(folder, e['file']))
        e['dim'] = True
        say(f"  {e.get('name', e['file'])} lies over {', '.join(over)} ({g:.0f} u2): kept as dimming")
    soft = boxes(folder, meta)
    for e, pic, edge, fades in soft:
        out.save(pic, _file(folder, e['file']))
        say(f"  {e.get('name', e['file'])} ended in a box ({edge:.0f} grey levels): runs out over {' '.join('%.0f' % q for q in fades)} units left, right, top, bottom")
    return len(todo) + len(soft)
