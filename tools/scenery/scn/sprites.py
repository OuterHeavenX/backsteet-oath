"""Frames cut out of the game's character atlases (Pillow only)."""
import hashlib
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS = os.path.join(HERE, '..', '..', 'game', 'assets', 'sprites', 'chars')
_j, _im = {}, {}
SHARP = 0            # above 0: people are drawn anew at this density (tools/art2/chars/pose.py) instead of being cut out of the sheets. make.py card sets it


def meta(cid):
    if cid not in _j:
        with open(os.path.join(CHARS, cid + '.json')) as fh:
            _j[cid] = json.load(fh)
    return _j[cid]


def frame(cid, anim='idle', i=0):
    """(picture, foot x, foot y) in texels of density 2"""
    j = meta(cid)
    if cid not in _im:
        _im[cid] = Image.open(os.path.join(CHARS, cid + '.png')).convert('RGBA')
    a = j['anims'].get(anim) or j['anims']['idle']
    f = j['frames'][a['frames'][i % len(a['frames'])]]
    x, y, w, h = f[:4]
    ox, oy = (-f[4], -f[5]) if len(f) > 5 else (w / 2, h)
    return _im[cid].crop((x, y, x + w, y + h)), ox, oy


def count(cid, anim='idle'):
    """number of frames of an animation"""
    j = meta(cid)
    return len((j['anims'].get(anim) or j['anims']['idle'])['frames'])


def changed(pose):
    """what the files of a pose with changes are called"""
    return '_' + hashlib.md5(json.dumps(pose, sort_keys=True).encode()).hexdigest()[:8] if pose else ''


def sharp(cid, anim='idle', i=0, pose=None):
    """(picture, foot x, foot y, density): out of the sheets of the game, or for the photographs drawn anew as sharp as they need it; only then
    pose = {'expr': 'laugh', ..} changes something about the drawing (tools/art2/chars/rig.py, DEFAULT_POSE)"""
    if not SHARP:
        return (*frame(cid, anim, i), 2)
    from .core import CACHE
    tool = os.path.join(HERE, '..', 'art2', 'chars')
    more = json.dumps(pose, sort_keys=True) if pose else ''
    p = os.path.join(CACHE, 'sharp', f'{cid}_{anim}_{i}{changed(pose)}_{SHARP}.png')
    if not os.path.exists(p) or os.path.getmtime(p) < max(os.path.getmtime(os.path.join(tool, f)) for f in os.listdir(tool) if f.endswith('.py')):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        q = f'{p[:-4]}.{os.getpid()}.png'                                # two pictures may want the same person at the same time
        subprocess.run([sys.executable, os.path.join(tool, 'pose.py'), cid, anim, str(i), str(SHARP), q] + ([more] if more else []), check=True, stdout=subprocess.DEVNULL)
        os.replace(q[:-4] + '.json', p[:-4] + '.json')
        os.replace(q, p)
    with open(p[:-4] + '.json') as fh:
        m = json.load(fh)
    return Image.open(p).convert('RGBA'), m['ox'], m['oy'], m['den']


def redress(im, seed):
    """the same person in other clothes: turns the hue of everything that is not skin, hair, white or outline"""
    import numpy as np
    r = np.random.default_rng(seed * 7919 + 13)
    a = np.asarray(im, np.float32) / 255
    rgb, mx, mn = a[..., :3], a[..., :3].max(-1), a[..., :3].min(-1)
    d = np.maximum(mx - mn, 1e-5)
    h = np.where(mx == rgb[..., 0], ((rgb[..., 1] - rgb[..., 2]) / d) % 6, np.where(mx == rgb[..., 1], (rgb[..., 2] - rgb[..., 0]) / d + 2, (rgb[..., 0] - rgb[..., 1]) / d + 4)) * 60
    sat = np.where(mx > 0, d / np.maximum(mx, 1e-5), 0)
    keep = ((h > 8) & (h < 42) & (sat > .22)) | (mx < .22) | ((sat < .12) & (mx > .82))
    top = np.arange(a.shape[0])[:, None] < a.shape[0] * .30                       # head: hats and hair stay as they are
    keep = keep | (top & (sat < .35))
    t1, t2 = r.uniform(40, 320), r.uniform(40, 320)
    low = np.arange(a.shape[0])[:, None] > a.shape[0] * .60                       # trousers turn by themselves
    h2 = (h + np.where(low, t2, t1)) % 360
    s2 = np.clip(np.where(sat < .2, r.uniform(.25, .5), sat * r.uniform(.6, 1.)), 0, 1)
    v2 = mx * r.uniform(.85, 1.1)
    k = lambda n: (n + h2 / 60) % 6
    f = lambda n: v2 - v2 * s2 * np.clip(np.minimum(k(n), 4 - k(n)), 0, 1)
    new = np.stack([f(5), f(3), f(1)], -1)
    out = np.where(keep[..., None], rgb, np.clip(new, 0, 1))
    return Image.fromarray((np.concatenate([out, a[..., 3:]], -1) * 255 + .5).astype('uint8'))
