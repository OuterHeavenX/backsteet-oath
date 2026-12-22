"""What stands where in a set, piece by piece. Two versions of a room can be compared with it, and only what changed is drawn anew
(make.py room <id> --redo auto): another word on a sign costs seconds then instead of the minutes of a whole street.

A piece is described by its shape in the world, its materials (every number of their node trees, and what is inside their picture files)
and, for letters, by the words. The list lies beside the kept renders in .cache/final."""
import gzip
import hashlib
import json
import os

import bpy
import numpy as np

from . import geo

_files = {}


def _r(v):
    if isinstance(v, (str, bool, int)) or v is None:
        return v
    if isinstance(v, float):
        return round(v, 4)
    try:
        return [_r(x) for x in v]
    except TypeError:
        return str(type(v))


def _file(path):
    path = bpy.path.abspath(path)
    if path not in _files:
        with open(path, 'rb') as fh:
            _files[path] = hashlib.md5(fh.read()).hexdigest()[:10]
    return _files[path]


def _material(m, known):
    if m is None:
        return '-'
    if m.name not in known:
        d = [_r(m.pass_index)]
        for n in (m.node_tree.nodes if m.use_nodes and m.node_tree else ()):
            e = [n.bl_idname, [_r(i.default_value) for i in n.inputs if hasattr(i, 'default_value')], [_r(getattr(n, k)) for k in ('operation', 'blend_type', 'interpolation', 'extension', 'uv_map', 'attribute_name') if hasattr(n, k)]]
            if getattr(n, 'image', None):
                e.append(_file(n.image.filepath) if n.image.filepath else [n.image.name, *n.image.size])
            if hasattr(n, 'color_ramp'):
                e.append([[_r(c.position), _r(c.color)] for c in n.color_ramp.elements])
            d.append(e)
        known[m.name] = hashlib.md5(json.dumps(d).encode()).hexdigest()[:10]
    return known[m.name]


def _piece(o, known):
    d = o.data
    where = _r([x for row in o.matrix_world for x in row])
    if o.type == 'LIGHT':
        return ['light', d.type, _r(d.energy), _r(d.color), where, [_r(getattr(d, k)) for k in ('shape', 'size', 'size_y', 'spot_size', 'spot_blend', 'angle', 'shadow_soft_size') if hasattr(d, k)]]
    mats = [_material(m, known) for m in getattr(d, 'materials', ())]
    if o.type == 'MESH':
        v = np.empty(len(d.vertices) * 3, np.float32)
        d.vertices.foreach_get('co', v)
        n = np.empty(len(d.polygons), np.int32)
        d.polygons.foreach_get('material_index', n)
        uv = np.empty(0, np.float32)
        if d.uv_layers:
            uv = np.empty(len(d.loops) * 2, np.float32)
            d.uv_layers[0].uv.foreach_get('vector', uv)
        return ['mesh', where, mats, *(hashlib.md5(x.tobytes()).hexdigest()[:10] for x in (np.round(v, 4) + 0., n, np.round(uv, 3) + 0.))]
    if o.type == 'FONT':
        return ['text', where, mats, d.body, d.font.name if d.font else '', _r([d.size, d.extrude, d.bevel_depth]), d.align_x]
    if o.type == 'CURVE':
        return ['curve', where, mats, _r(d.bevel_depth), [[_r(list(p.co)) for p in (s.bezier_points or s.points)] for s in d.splines]]
    return [o.type, where]


def of(K):
    """{'': pieces of the picture itself, 'prop3', 'sp_flag' ..: pieces that have a picture of their own}; a piece = [mark, x0, x1, y0, y1]"""
    bpy.context.view_layer.update()
    own = {o.name: f'prop{i}' for i, q in K.props.items() for o in q['objects']}
    own.update({o.name: 'sp_' + q['name'] for q in K.sprites for o in q['objects']})
    own.update({o.name: 'fg_' + q['name'] for q in K.fg for o in q['objects']})
    known, res = {}, {}
    for o in bpy.context.scene.objects:
        if o.type in ('CAMERA', 'EMPTY'):
            continue
        mark = hashlib.md5(json.dumps(_piece(o, known)).encode()).hexdigest()[:12]
        b = [round(float(v), 1) for v in geo.bounds([o], pad=0)] if o.type != 'LIGHT' else ['light', o.name]
        res.setdefault(own.get(o.name, ''), []).append([mark, *b])
    return res


def save(path, pieces):
    with gzip.open(path + f'.{os.getpid()}', 'wt') as fh:
        json.dump(pieces, fh)
    os.replace(path + f'.{os.getpid()}', path)


def load(path):
    with gzip.open(path, 'rt') as fh:
        return json.load(fh)


def compare(old, new, pad=3.):
    """(rectangles of the picture that changed, names of the separate pictures that changed, how many lamps changed)"""
    from collections import Counter

    def left(a, b):
        n = Counter(q[0] for q in b)
        out = []
        for q in a:
            if n[q[0]] > 0:
                n[q[0]] -= 1
            else:
                out.append(q)
        return out
    diff = left(old.get('', []), new.get('', [])) + left(new.get('', []), old.get('', []))
    lamps = sum(q[1] == 'light' for q in diff)
    boxes = [[q[1] - pad, q[2] + pad, q[3] - pad, q[4] + pad] for q in diff if q[1] != 'light']
    joined = True
    while joined:                                           # rectangles that touch become one
        joined = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]:
                    boxes[i] = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])]
                    del boxes[j]
                    joined = True
                    break
            if joined:
                break
    parts = [k for k in {*old, *new} if k and (left(old.get(k, []), new.get(k, [])) or left(new.get(k, []), old.get(k, [])))]
    return boxes, sorted(parts), lamps
