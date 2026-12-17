#!/usr/bin/env python3
"""BACKSTREET OATH -- Rosie's Records with the shutter up (Tess Navarro's story). Deterministic; Pillow + numpy only.

Kettle Street's base art shows Rosie's Records boarded up (oq.closed_shop). Once Nico has met Tess (flag tess_met)
the shop is open. This renders oq_kettle twice, once as rooms.json has it and once with that block drawn by
records.record_shop, crops the open version to the box where the two differ, and registers it in
oq_kettle/room.json as a layer right after "base" with "requires": "tess_met" (docs/visual/ASSET_CONTRACT_V2.md
section 2). story.gd calls room.vis.refresh_state() when the shutter goes up, so it changes on screen.

gen_env2.py runs this again whenever it regenerates oq_kettle (that rewrites room.json and clears the PNGs).
Afterwards let Godot import the PNGs and run tools/art2/optimize_textures.py as usual.

Usage: python3 tools/art2/env/records_front.py [--preview DIR]
"""
import argparse
import copy
import json
import os
import sys

if os.environ.get('PYTHONHASHSEED') != '0':
    os.environ['PYTHONHASHSEED'] = '0'
    os.execv(sys.executable, [sys.executable] + sys.argv)

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import gen_env2   # noqa: E402

ROOM = 'oq_kettle'
ROOM_DIR = os.path.join(gen_env2.OUT_BG, ROOM)
LAYER = 'rosie_open'
D = gen_env2.D
PAD = 2   # texels around the changed box


def render(rooms, enc, meta, open_shop):
    rr = copy.deepcopy(rooms)
    if open_shop:
        for f in rr[ROOM]['facades']:
            if f['kind'] == 'closed_shop':
                f['kind'] = 'record_shop'
    R, img = gen_env2.build_room(ROOM, rr, enc, meta)
    return np.asarray(img.convert('RGBA')).astype(np.int16)


def register(x_tx, y_tx):
    path = os.path.join(ROOM_DIR, 'room.json')
    js = json.load(open(path))
    layers = [L for L in js['layers'] if L.get('name') != LAYER]
    at = [i for i, L in enumerate(layers) if L.get('name') == 'base'][0] + 1
    e = {"name": LAYER, "files": [f'spacer_{x_tx}.png', f'{LAYER}.png'], "parallax": 1.0, "y": y_tx / D,
         "repeat": False, "requires": "tess_met"}
    js['layers'] = layers[:at] + [e] + layers[at:]
    with open(path, 'w') as f:
        json.dump(js, f, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', default='')
    a = ap.parse_args()
    rooms, enc = gen_env2.load()
    meta = json.load(open(gen_env2.V1_PROPS))
    closed = render(rooms, enc, meta, False)
    opened = render(rooms, enc, meta, True)
    diff = np.abs(closed - opened).max(axis=2) > 2
    ys, xs = np.nonzero(diff)
    if len(xs) == 0:
        raise SystemExit('record_shop and closed_shop rendered the same; nothing to do')
    x0 = max(int(xs.min()) - PAD, 0)
    x1 = min(int(xs.max()) + PAD + 1, opened.shape[1])
    y0 = max(int(ys.min()) - PAD, 0)
    y1 = min(int(ys.max()) + PAD + 1, opened.shape[0])
    crop = Image.fromarray(opened[y0:y1, x0:x1].astype(np.uint8), 'RGBA')
    for fn in os.listdir(ROOM_DIR):
        if fn.startswith('spacer_') and fn.endswith('.png'):
            os.remove(os.path.join(ROOM_DIR, fn))
    crop.save(os.path.join(ROOM_DIR, f'{LAYER}.png'), optimize=True)
    Image.new('RGBA', (x0, 1), (0, 0, 0, 0)).save(os.path.join(ROOM_DIR, f'spacer_{x0}.png'))
    register(x0, y0)
    print(f"{ROOM}: {LAYER}.png {crop.width}x{crop.height} tx at ({x0}, {y0}) tx = ({x0 / D}, {y0 / D}) u, "
          f"requires tess_met")
    if a.preview:
        os.makedirs(a.preview, exist_ok=True)
        pad = 40
        bx0, bx1 = max(x0 - pad, 0), min(x1 + pad, opened.shape[1])
        both = np.concatenate([closed[:, bx0:bx1], opened[:, bx0:bx1]], axis=1).astype(np.uint8)
        Image.fromarray(both, 'RGBA').save(os.path.join(a.preview, 'rosie_front_compare.png'))


if __name__ == '__main__':
    main()
