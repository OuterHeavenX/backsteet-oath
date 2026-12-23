"""What only the photographs of the ending need (cards/<id>.py, make.py card)."""
import numpy as np

import bpy


def clear(x0, x1, what='person'):
    """takes the people (or whatever else has `what` in its name) out of a room between the screen columns x0 and x1"""
    from .core import U
    n = 0
    for o in list(bpy.data.objects):
        if what in o.name and o.type == 'MESH' and o.data.vertices:
            c = sum((o.matrix_world @ v.co).x for v in o.data.vertices) / len(o.data.vertices)
            if x0 <= U(c) <= x1:
                bpy.data.objects.remove(o)
                n += 1
    return n


def move(name, dx=0., dz=0., k=1., dy=0.):
    """shifts everything whose name begins with `name` by metres and makes it k times as large round its own middle: a card in a window that would hide a face"""
    n = 0
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.type == 'MESH' and o.data.vertices:
            v = [q.co.copy() for q in o.data.vertices]
            c = sum(v[1:], v[0]) / len(v)
            for q, w in zip(o.data.vertices, v):
                q.co = c + (w - c) * k
                q.co.x, q.co.y, q.co.z = q.co.x + dx, q.co.y + dy, q.co.z + dz
            n += 1
    return n


def shift(name, box, dx=0., dy=0., dz=0.):
    """moves one thing that was built together with others: every point of the meshes called `name` that lies in box = (x0, x1, y0, y1, z0, z1), metres"""
    n = 0
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.type == 'MESH':
            for q in o.data.vertices:
                p = o.matrix_world @ q.co
                if box[0] <= p.x <= box[1] and box[2] <= p.y <= box[3] and box[4] <= p.z <= box[5]:
                    q.co.x, q.co.y, q.co.z = q.co.x + dx, q.co.y + dy, q.co.z + dz
                    n += 1
    return n


def dim(x0, x1, k, y0=-99., y1=99.):
    """multiplies the lamps that hang between x0 and x1 (metres; y0, y1 = depth) by k; the sun and the sky are left alone"""
    n = 0
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type != 'SUN' and x0 <= o.location.x <= x1 and y0 <= o.location.y <= y1:
            o.data.energy *= k
            n += 1
    return n


def finish(a, warm=.045, fade=.035, vignette=.17, sat=.97):
    """float RGB 0..1 -> the same as a print: a little warmer, the darkest tones not quite black, corners a little darker"""
    a = a[..., :3].astype(np.float32)
    H, W = a.shape[:2]
    g = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    a = g + (a - g) * sat
    a = a * (1 + warm * np.array([1., .25, -1.], np.float32) * np.clip(g * 1.6, 0, 1))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx + .5) / W * 2 - 1) ** 2 + ((yy + .5) / H * 2 - 1) ** 2) / np.sqrt(2)
    a = a * (1 - vignette * np.clip((r - .45) / .55, 0, 1)[..., None] ** 1.6)
    return np.clip(np.array([.095, .07, .11], np.float32) * fade / .08 * (1 - a) + a, 0, 1)


def only_light(a, boxes, x0, y0, den, feather=1.6):
    """RGBA: the picture where a light shines (rectangles in units), see-through everywhere else"""
    from scipy.ndimage import gaussian_filter
    m = np.zeros(a.shape[:2], np.float32)
    for q in boxes:
        m[max(0, round((q[2] - y0) * den)):round((q[3] - y0) * den), max(0, round((q[0] - x0) * den)):round((q[1] - x0) * den)] = 1
    m = np.clip(gaussian_filter(m, feather * den) * 2 - .5, 0, 1)
    return np.concatenate([a[..., :3], m[..., None]], -1)
