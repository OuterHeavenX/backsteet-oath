"""Where the engine's moving glints may show: only where the camera sees water.

`wt.live_water` names a rectangle; whatever stands before the water in it (a hut, a boat, a truss, a railing) would glint as well, because the engine
draws the glints over the finished picture. `masks` looks from the camera into the set, four rays per unit, and leaves a small grey picture for every
rectangle that asks for one (`mask=True`): white = water. The soft sparks (`water_shimmer`) get a list of places on the water."""
import os
import random

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

from . import out
from .core import CT, P, S, ST

N = 2                          # rays per unit in each direction


def _is_water(o):
    return o.name.split('.')[0] == 'water' or o.name.startswith('foam')          # not 'water steps', which are stone


def see(x, y, w, h):
    """array (h, w) 0..1: how much of every unit is water"""
    sc, vl = bpy.context.scene, bpy.context.view_layer
    away = [o for o in sc.objects if (o.hide_render or not o.visible_camera) and not o.hide_viewport]      # moving parts, foreground, mirrored shapes
    for o in away:
        o.hide_viewport = True
    vl.update()
    dg, fw, up = bpy.context.evaluated_depsgraph_get(), Vector((0, CT, -ST)), Vector((0, ST, CT))
    a = np.zeros((h * N, w * N), np.float32)
    for j in range(h * N):
        row = up * ((P.foot - (y + (j + .5) / N)) / S) - fw * 120
        for i in range(w * N):
            hit = sc.ray_cast(dg, row + Vector(((x + (i + .5) / N) / S, 0, 0)), fw)
            a[j, i] = hit[0] and _is_water(hit[4])
    for o in away:
        o.hide_viewport = False
    vl.update()
    return a.reshape(h, N, w, N).mean((1, 3))


def masks(K, base=None):
    """fills in `mask` and `at` of the live water of K and returns {file: grey picture}. base = the room without its story state: what it has too, stays the same thing"""
    pics, key = {}, lambda e: (e['type'], tuple(e.get('rect') or (e['x'], e['y'], e['w'], e['h'])))
    old = {key(e): e for e in (base.life + base.ambient if base else []) if e['type'] in ('water', 'water_shimmer')}
    seen = {}

    def look(r):
        r = (int(r[0]), int(r[1]), int(r[2]), int(r[3]))
        if r not in seen:
            seen[r] = see(*r)
        return seen[r]
    for e in K.life:
        if e['type'] == 'water' and e.get('mask') is True:
            if key(e) in old:
                e['mask'] = old[key(e)]['mask']
                continue
            e['mask'] = f'water_{K.state + "_" if K.state else ""}{len(pics)}.png'
            pics[e['mask']] = (np.clip(look(e['rect']) * 2 - 1, 0, 1) * 255).astype(np.uint8)      # a unit that is half railing does not glint
    for e in K.ambient:
        if e['type'] == 'water_shimmer' and e.get('at') is True:
            if key(e) in old:
                e['at'] = old[key(e)]['at']
                continue
            ys, xs = np.nonzero(look((e['x'], e['y'], e['w'], e['h'])) >= 1)
            r = random.Random(3)
            e['at'] = [v for i in sorted(r.sample(range(len(xs)), min(60, len(xs)))) for v in (int(xs[i]), int(ys[i]))]
    return pics


def save(pics, folder):
    for f, a in pics.items():
        out.save(Image.fromarray(a), os.path.join(folder, f))
