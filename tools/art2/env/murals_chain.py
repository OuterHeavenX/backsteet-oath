#!/usr/bin/env python3
"""BACKSTREET OATH -- Kiki's four district murals (side-quest chain "Bellwether in Colour"). Deterministic;
Pillow + numpy only.

One story-gated overlay per wall (docs/SIDE_CHAINS.md), each registered as a layer right after "base" in its
room.json with "requires": "quest:paintN=done" (docs/visual/ASSET_CONTRACT_V2.md section 2):
  paint1  iy_foundry   Bay 2's corrugated wall        IRON HEARTS: a steelworker, the furnace, the stacks
  paint2  nm_arcade    the Saints' tag wall            STARLIGHT NEVER SLEEPS: the Neon Mile at night
  paint3  fr_dockgate  Greyline's PRIVATE PROPERTY     BELLWETHER ISN'T FOR SALE: Gus's boat, the bay
                       hoarding
  paint4  ul_station   a tiled bay at Kessler St.      STILL RUNNING: Otis's train out of the tunnel
While Nico holds the street, chains.gd uncovers the mural strip by strip, left to right, as the paint meter fills
(and shows a wall begun earlier as far as Kiki got); once the part is done the layer simply follows the quest state.

The paint is multiplied by the wall already painted in base_*.png (ribs, tiles, mortar, the baked light), so a
wall still reads as that wall. Re-run this after regenerating any of the four rooms with gen_env2.py (that rewrites
room.json and clears the room's PNGs), then let Godot import the PNGs and run tools/art2/optimize_textures.py.

Usage: python3 tools/art2/env/murals_chain.py [--only paint1,paint3] [--preview DIR]
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from raster import Canvas, C, mix, blur, value_noise   # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BG = os.path.join(ROOT, 'game', 'assets', 'bg2')
LEDGER = os.path.join(ROOT, 'docs', 'assets', 'MURALS_CHAIN.md')
D = 2
INK = C('#2a1c30')
CREAM = C('#f4e8cc')


# ============================================================================ 1. IRON HEARTS (Ironworks)
def iron(cv, W, H, rng):
    cv.vgrad(0, 0, W, H, [C('#6a2418'), C('#d8501c'), C('#ff9a2a'), C('#ffd060')])
    cx, cy = W * 0.5, H * 0.56
    for k in range(18):                                   # furnace rays
        a0 = k * math.pi / 9
        a1 = a0 + math.pi / 18
        r = W
        cv.fill_poly([(cx, cy), (cx + math.cos(a0) * r, cy + math.sin(a0) * r), (cx + math.cos(a1) * r, cy + math.sin(a1) * r)],
                     C('#fff0a0'), a=0.16)
    cv.ellipse(cx, cy, 30, 30, C('#fff4c0'), a=0.5)
    # the works along the bottom: stacks, a crane, smoke
    sil = C('#2a1620')
    base_y = H - 22
    cv.rect(0, base_y, W, 22, sil)
    for (x, w, h) in ((8, 7, 34), (20, 5, 26), (142, 8, 40), (156, 5, 28), (168, 6, 22)):
        cv.rect(x, base_y - h, w, h, sil)
        cv.rect(x - 1, base_y - h, w + 2, 2.2, sil)
        for j in range(3):
            cv.ellipse(x + w / 2 + j * 3.4, base_y - h - 4 - j * 4.2, 3.6 + j * 1.4, 2.6 + j, CREAM, a=0.55 - j * 0.12)
    cv.line([(36, base_y), (36, base_y - 30), (70, base_y - 30)], 1.6, sil)
    cv.line([(36, base_y - 22), (44, base_y - 30)], 1.0, sil)
    cv.line([(64, base_y - 30), (64, base_y - 18)], 0.6, sil)
    cv.rect(61.5, base_y - 18, 5, 3, sil)
    for x in range(0, int(W), 9):                         # lit windows in the long shed
        cv.rect(x + 2, base_y + 6, 4, 2.4, C('#ffb040'), a=0.85)
    # the steelworker: shoulders, overalls, face, hard hat with goggles, a big moustache
    sx = cx
    cv.fill_poly([(sx - 34, H), (sx - 30, H - 26), (sx - 12, H - 38), (sx + 12, H - 38), (sx + 30, H - 26), (sx + 34, H)],
                 C('#2f5aa0'), ink=INK, iw=1.2)
    cv.fill_poly([(sx - 10, H - 38), (sx, H - 28), (sx + 10, H - 38)], C('#e8dcc4'), ink=INK, iw=0.8)
    for s in (-1, 1):
        cv.rect(sx + s * 14 - 2.5, H - 37, 5, 20, C('#24487e'), ink=INK, iw=0.6)
        cv.ellipse(sx + s * 14, H - 20, 1.8, 1.8, C('#e8c050'))
    cv.ellipse(sx, H - 52, 15, 17, C('#d8996a'), ink=INK, iw=1.2)
    cv.ellipse(sx - 15, H - 51, 3, 4.5, C('#c8865a'), ink=INK, iw=0.8)
    cv.ellipse(sx + 15, H - 51, 3, 4.5, C('#c8865a'), ink=INK, iw=0.8)
    for s in (-1, 1):
        cv.ellipse(sx + s * 6, H - 54, 1.4, 1.9, INK)
        cv.line([(sx + s * 3, H - 58.5), (sx + s * 9.5, H - 59.5)], 1.0, INK)
    cv.fill_poly([(sx - 11, H - 45), (sx - 3, H - 48), (sx, H - 46.5), (sx + 3, H - 48), (sx + 11, H - 45), (sx + 7, H - 42.5),
                  (sx, H - 44), (sx - 7, H - 42.5)], C('#4a2a1c'), ink=INK, iw=0.6)
    cv.line([(sx - 4, H - 39.5), (sx, H - 38.6), (sx + 4, H - 39.5)], 0.8, INK)
    cv.fill_poly([(sx - 19, H - 63), (sx - 16, H - 74), (sx - 6, H - 80), (sx + 6, H - 80), (sx + 16, H - 74), (sx + 19, H - 63)],
                 C('#f4c430'), ink=INK, iw=1.2)
    cv.rect(sx - 22, H - 64, 44, 4, C('#e0a820'), ink=INK, iw=1.0)
    cv.line([(sx, H - 80), (sx, H - 64)], 1.2, C('#fff0a0'))
    for s in (-1, 1):
        cv.ellipse(sx + s * 6.5, H - 69, 5, 3.6, C('#3a4250'), ink=INK, iw=0.8)
        cv.ellipse(sx + s * 6.5, H - 69, 3.4, 2.2, C('#a8e0f0'))
        cv.ellipse(sx + s * 5.5, H - 69.8, 1.0, 0.7, C('#ffffff'))
    # tongs holding a glowing ingot in front of him
    cv.line([(sx - 40, H - 8), (sx - 8, H - 30)], 1.6, C('#3a3a44'))
    cv.line([(sx - 36, H - 4), (sx - 6, H - 26)], 1.6, C('#3a3a44'))
    cv.radial(sx - 4, H - 28, 16, 12, C('#fff0a0'), a=0.6, mode='add')
    cv.fill_poly([(sx - 10, H - 33), (sx + 4, H - 31), (sx + 6, H - 24), (sx - 8, H - 26)], C('#fff6d0'), ink=C('#ff8a2a'), iw=1.0)
    for _ in range(70):                                   # sparks
        a = rng.random() * math.tau
        r0 = 6 + rng.random() * 30
        r1 = r0 + 1.5 + rng.random() * 3
        ox, oy = sx - 2, H - 28
        cv.line([(ox + math.cos(a) * r0, oy + math.sin(a) * r0 * 0.8), (ox + math.cos(a) * r1, oy + math.sin(a) * r1 * 0.8)],
                0.55, C('#fff0a0') if rng.random() < 0.6 else C('#ffb040'))
    # the ribbon and the words
    cv.fill_poly([(18, 6), (162, 6), (156, 13), (162, 20), (18, 20), (24, 13)], C('#c8302a'), ink=INK, iw=1.0)
    cv.text('IRON HEARTS', 'sign', 10.5, W / 2, 13.4, CREAM, anchor='mm', ink=INK, iw=0.9, tracking=0.6)
    cv.text('BELLWETHER WORKS', 'cond', 4.6, W / 2, 25.5, C('#fff0c8'), anchor='mm', ink=INK, iw=0.5, tracking=0.8)
    cv.text("KIKI '88", 'cond', 4.0, W - 4, H - 3, CREAM, anchor='rs')


# ============================================================================ 2. STARLIGHT NEVER SLEEPS (Neon Mile)
def neon(cv, W, H, rng):
    cv.vgrad(0, 0, W, H, [C('#1a0a30'), C('#3a1458'), C('#5a1a6a')])
    for _ in range(70):
        cv.ellipse(rng.random() * W, rng.random() * H * 0.6, 0.35, 0.35, C('#f0e8ff'), a=0.8)
    cv.ellipse(296, 9, 5, 5, C('#fff4c0'))
    cv.ellipse(298.4, 7.8, 4.4, 4.4, C('#2e1048'))
    pink, cyan, yellow, lime = C('#ff4ab0'), C('#3ae8ff'), C('#ffe23a'), C('#9aff4a')
    # skyline with lit windows, neon outlines
    x = 0.0
    k = 0
    while x < W:
        w = 10 + rng.random() * 14
        h = 12 + rng.random() * 18
        cv.rect(x, H - h, w, h, C('#22103a'), ink=[pink, cyan, lime][k % 3], iw=0.7)
        for wy in np.arange(H - h + 3, H - 3, 4.2):
            for wx in np.arange(x + 2, x + w - 3, 3.6):
                if rng.random() < 0.45:
                    cv.rect(wx, wy, 1.6, 2.0, [yellow, cyan, pink][int(rng.random() * 3)], a=0.9)
        x += w + 1.5
        k += 1
    # the Starlight's marquee
    mx = 18
    cv.fill_poly([(mx, H - 8), (mx + 10, H - 24), (mx + 50, H - 24), (mx + 60, H - 8)], C('#2a0e40'), ink=yellow, iw=1.0)
    for j in range(13):
        cv.ellipse(mx + 6 + j * 4, H - 22, 0.8, 0.8, yellow)
        cv.ellipse(mx + 6 + j * 4, H - 9.6, 0.8, 0.8, yellow)
    cv.text('STARLIGHT', 'sign', 5.2, mx + 30, H - 15.6, pink, anchor='mm', ink=C('#ffffff'), iw=0.4, tracking=0.4)
    # a sax player under the stars
    px = 100
    cv.ellipse(px, H - 30, 3.4, 3.8, C('#1a0a28'), ink=cyan, iw=0.7)
    cv.fill_poly([(px - 6, H), (px - 5, H - 18), (px - 3, H - 26), (px + 3, H - 26), (px + 5, H - 18), (px + 6, H)],
                 C('#1a0a28'), ink=cyan, iw=0.7)
    cv.line([(px + 2, H - 23), (px + 6, H - 14), (px + 9, H - 12), (px + 11, H - 15)], 1.4, yellow)
    cv.ellipse(px + 11.4, H - 16, 2.0, 1.4, yellow)
    for j in range(4):                                    # notes
        nx, ny = px + 16 + j * 7, H - 24 - (j % 2) * 5
        cv.ellipse(nx, ny, 1.3, 1.0, [pink, cyan, lime, yellow][j])
        cv.line([(nx + 1.1, ny), (nx + 1.1, ny - 4.2)], 0.5, [pink, cyan, lime, yellow][j])
    # the words, painted over what the Saints left
    cv.text('STARLIGHT NEVER SLEEPS', 'sign', 11.5, 212, H * 0.42, pink, anchor='mm', ink=cyan, iw=1.0, tracking=0.5)
    cv.line([(140, H * 0.42 + 8.5), (284, H * 0.42 + 8.5)], 1.0, yellow)
    cv.text("KIKI", 'cond', 4.0, W - 3, H - 2.5, lime, anchor='rs')


# ============================================================================ 3. BELLWETHER ISN'T FOR SALE (Floodgate)
def flood(cv, W, H, rng):
    cv.vgrad(0, 0, W, H * 0.55, [C('#f8d49a'), C('#f4b080'), C('#9ad0d8')])
    cv.ellipse(250, H * 0.5, 8, 8, C('#fff4c8'), a=0.9)
    cv.rect(0, H * 0.5, W, H * 0.5, C('#2c8a8c'))
    cv.rect(0, H * 0.75, W, H * 0.25, C('#1f6a74'), a=0.7)
    for j in range(5):                                    # wave crests, scalloped
        y = H * 0.56 + j * 2.6
        pts = [(x, y + 0.9 * math.sin(x * 0.35 + j)) for x in np.linspace(0, W, 120)]
        cv.line(pts, 0.55, C('#bff0e4'), a=0.8 - j * 0.1)
    # the lighthouse on the breakwater
    cv.fill_poly([(8, H * 0.55), (30, H * 0.55), (28, H * 0.62), (10, H * 0.62)], C('#5a5a64'))
    cv.fill_poly([(15, H * 0.55), (17, H * 0.08), (21, H * 0.08), (23, H * 0.55)], C('#f4ece0'), ink=INK, iw=0.6)
    for yy in (0.2, 0.36):
        cv.rect(15.6, H * yy, 6.8, H * 0.07, C('#c8302e'))
    cv.rect(16, H * 0.02, 6, H * 0.07, C('#fff0a0'), ink=INK, iw=0.5)
    cv.fill_poly([(22, H * 0.05), (60, H * -0.1), (60, H * 0.22)], C('#fff6c8'), a=0.35)
    # Gus's boat, a line in the water
    bx = 78
    cv.fill_poly([(bx, H * 0.5), (bx + 30, H * 0.5), (bx + 26, H * 0.66), (bx + 4, H * 0.66)], C('#c8302e'), ink=INK, iw=0.7)
    cv.rect(bx + 4, H * 0.5 - 0.6, 22, 1.2, C('#f4ece0'))
    cv.rect(bx + 14, H * 0.26, 9, H * 0.24, C('#f4ece0'), ink=INK, iw=0.6)
    cv.rect(bx + 16, H * 0.31, 5, H * 0.08, C('#8ac8e0'))
    cv.line([(bx + 6, H * 0.5), (bx + 2, H * 0.08), (bx - 10, H * 0.62)], 0.4, C('#2a2230'))
    cv.text('GUS', 'cond', 3.0, bx + 8, H * 0.6, C('#f4ece0'), anchor='mm')
    # gulls
    for (gx, gy) in ((120, 5), (132, 8), (300, 6), (312, 4), (60, 4)):
        cv.line([(gx - 2.6, gy), (gx - 1.2, gy - 1.2), (gx, gy), (gx + 1.2, gy - 1.2), (gx + 2.6, gy)], 0.55, C('#2a2a3a'))
    # the floodgate holding the water back
    fx = 322
    cv.rect(fx, H * 0.18, 34, H * 0.5, C('#6a7480'), ink=INK, iw=0.7)
    for j in range(4):
        cv.rect(fx + 2 + j * 8, H * 0.22, 6, H * 0.42, C('#8a949e'), ink=INK, iw=0.4)
    cv.rect(fx - 2, H * 0.12, 38, 2.6, C('#4a525c'))
    # the words
    cv.text("BELLWETHER ISN'T FOR SALE", 'sign', 8.6, 210, H * 0.34, C('#fff8e8'), anchor='mm', ink=C('#1a3a5a'), iw=0.9,
            tracking=0.5)
    cv.text('KIKI', 'cond', 3.4, W - 2, H - 1.6, C('#fff8e8'), anchor='rs')


# ============================================================================ 4. STILL RUNNING (the Underline)
def under(cv, W, H, rng):
    cv.rect(0, 0, W, H, C('#1a2a2a'))
    cx, cy = W / 2, H * 0.46
    for k in range(9, 0, -1):                             # the tunnel, ring by ring
        r = 6 + k * 9.5
        col = mix(C('#06090c'), C('#34524a'), k / 9)
        cv.ellipse(cx, cy, r * 1.15, r, col)
    cv.radial(cx, cy, 70, 55, C('#fff0b0'), a=0.35, mode='add')
    # rails converging on the tunnel
    for s in (-1, 1):
        cv.fill_poly([(cx + s * 8, cy + 18), (cx + s * 10, cy + 18), (cx + s * 64, H), (cx + s * 52, H)], C('#8a8e9a'))
    for j in range(6):
        y = cy + 22 + j * j * 1.6
        hw = 12 + (y - cy) * 1.1
        cv.rect(cx - hw, y, hw * 2, 1.2 + j * 0.3, C('#4a3a2a'))
    # the train: a 1930s car face, headlights on, Otis in the window
    tx, ty, tw, th = cx - 28, cy - 30, 56, 52
    cv.rect(tx, ty, tw, th, C('#7a1e24'), ink=INK, iw=1.2)
    cv.fill_poly([(tx, ty + 6), (tx + 8, ty - 4), (tx + tw - 8, ty - 4), (tx + tw, ty + 6)], C('#8a2a2e'), ink=INK, iw=1.0)
    cv.rect(tx + 6, ty - 2, tw - 12, 7, C('#1a1418'), ink=INK, iw=0.6)
    cv.text('KESSLER ST', 'cond', 4.8, cx, ty + 1.6, C('#ffd060'), anchor='mm')
    cv.rect(tx + 6, ty + 9, tw - 12, 20, C('#cfe8e8'), ink=INK, iw=0.9)
    # Otis: cap, grey moustache, waving
    ox, oy = cx - 6, ty + 21
    cv.ellipse(ox, oy, 6, 7, C('#a86e48'), ink=INK, iw=0.6)
    cv.fill_poly([(ox - 7, oy - 4), (ox - 6, oy - 10), (ox + 6, oy - 10), (ox + 7, oy - 4)], C('#1e2a4a'), ink=INK, iw=0.6)
    cv.rect(ox - 8, oy - 5, 16, 1.6, C('#14203a'))
    cv.ellipse(ox, oy - 7.6, 1.4, 1.0, C('#e8c050'))
    for s in (-1, 1):
        cv.ellipse(ox + s * 2.4, oy - 1.2, 0.7, 0.9, INK)
    cv.fill_poly([(ox - 4.6, oy + 2), (ox, oy + 0.8), (ox + 4.6, oy + 2), (ox + 3, oy + 3.6), (ox - 3, oy + 3.6)], C('#e8e4dc'))
    cv.line([(ox + 9, oy + 8), (ox + 12, oy - 2)], 2.0, C('#1e2a4a'))
    cv.ellipse(ox + 12.5, oy - 3.6, 2.2, 2.4, C('#a86e48'), ink=INK, iw=0.5)
    # bumper, number, headlights and their beams
    cv.rect(tx - 3, ty + th - 6, tw + 6, 4, C('#3a3a44'), ink=INK, iw=0.8)
    cv.text('4', 'sign', 6, cx, ty + 37, C('#ffd060'), anchor='mm', ink=INK, iw=0.5)
    for s in (-1, 1):
        hx_ = cx + s * 18
        cv.fill_poly([(hx_, ty + 38), (hx_ + s * 40, H), (hx_ - s * 10, H)], C('#fff6c8'), a=0.25)
        cv.ellipse(hx_, ty + 38, 4.4, 4.4, C('#fff4c0'), ink=INK, iw=0.8)
        cv.radial(hx_, ty + 38, 10, 10, C('#fff0a0'), a=0.6, mode='add')
    # a mosaic frame in the station's own tile colours, and the words
    for x in np.arange(0, W, 4):
        for (y, c) in ((0, '#2a6a5a'), (H - 4, '#2a6a5a')):
            cv.rect(x + 0.3, y + 0.3, 3.4, 3.4, C(c) if int(x / 4) % 2 else C('#e8dcc4'))
    for y in np.arange(4, H - 4, 4):
        for x in (0, W - 4):
            cv.rect(x + 0.3, y + 0.3, 3.4, 3.4, C('#2a6a5a') if int(y / 4) % 2 else C('#e8dcc4'))
    cv.rect(12, H - 18, W - 24, 11, C('#e8dcc4'), ink=INK, iw=0.8)
    cv.text('STILL RUNNING', 'sign', 8.4, W / 2, H - 12.4, C('#2a6a5a'), anchor='mm', tracking=0.8)
    cv.text('LINE 4 - SINCE 1931', 'cond', 4.2, W / 2, 10.5, C('#ffd060'), anchor='mm', ink=INK, iw=0.4, tracking=0.6)
    cv.text('KIKI', 'cond', 3.6, W - 6, H - 20, C('#e8dcc4'), anchor='rs')


# ============================================================================ walls
# Texel boxes in each room's base art (x, y, w, h), measured from base_*.png.
WALLS = {
    'paint1': dict(room='iy_foundry', box=(2350, 110, 360, 230), fn=iron, seed=31,
                   what="IRON HEARTS: a steelworker with a glowing ingot, the furnace and the stacks"),
    'paint2': dict(room='nm_arcade', box=(1880, 333, 630, 87), fn=neon, seed=32, tex=(1890, 336, 260, 84),
                   what="STARLIGHT NEVER SLEEPS: the Neon Mile skyline, the Starlight's marquee and a sax player"),
    'paint3': dict(room='fr_dockgate', box=(1280, 200, 720, 58), fn=flood, seed=33, flat=0.92, keep='fence',
                   what="BELLWETHER ISN'T FOR SALE: the lighthouse, Gus's boat and the floodgate, over Greyline's hoarding"),
    'paint4': dict(room='ul_station', box=(1222, 92, 438, 200), fn=under, seed=34, tex=(1450, 160, 200, 130),
                   what="STILL RUNNING: Otis waving from a Line 4 car coming out of the tunnel"),
}


def full_base(room):
    js = json.load(open(os.path.join(BG, room, 'room.json')))
    base = [L for L in js['layers'] if L['name'] == 'base'][0]
    ims = [Image.open(os.path.join(BG, room, f)).convert('RGBA') for f in base['files']]
    out = Image.new('RGBA', (sum(i.width for i in ims), max(i.height for i in ims)))
    x = 0
    for i in ims:
        out.alpha_composite(i, (x, 0))
        x += i.width
    return out


def tiled(patch, w, h):
    """A clean patch of wall, mirror-tiled to w x h, for walls whose own pixels carry lettering that must not
    show through the paint (the Saints' tag, the CLOSED sign)."""
    a = np.asarray(patch.convert('RGB'))
    row = np.concatenate([a, a[:, ::-1]], axis=1)
    tile = np.concatenate([row, row[::-1]], axis=0)
    reps = (h // tile.shape[0] + 1, w // tile.shape[1] + 1, 1)
    return Image.fromarray(np.tile(tile, reps)[:h, :w], 'RGB')


def fence_keep(wall):
    """Dock Gate: the barbed wire and fence-post tops in front of the hoarding (grey and dark, in its lower part),
    but not Greyline's red PRIVATE PROPERTY or the logo box, which are painted over."""
    b = np.asarray(wall.convert('RGB'), np.float32) / 255.0
    lum = (b * np.array([0.299, 0.587, 0.114], np.float32)).sum(axis=2)
    grey = (b.max(axis=2) - b.min(axis=2)) < 0.09
    m = (grey & (lum < 0.55)).astype(np.float32)
    m[:38] = 0
    m[:, 20:115] = 0                     # the GREYLINE logo box
    post = m[:, 424:431].copy()          # PRIVATE PROPERTY (its anti-aliased red reads as grey), but not the post in it
    m[:, 360:480] = 0
    m[:, 424:431] = post
    return np.clip(blur(m, 0.6) * 1.4, 0, 1)


def on_wall(paint, wall, seed, flat=None, keep=None):
    """Multiplies the paint by the wall's own light and texture, with a rough painted edge. flat: a plain board,
    no texture, at this brightness. keep: a mask of things in front of the wall that stay unpainted."""
    p = np.asarray(paint, np.float32) / 255.0
    b = np.asarray(wall.convert('RGB'), np.float32) / 255.0
    lum = (b * np.array([0.299, 0.587, 0.114], np.float32)).sum(axis=2)
    if flat is not None:
        k = np.full(lum.shape, flat, np.float32)
    else:
        soft = blur(lum, 6)
        texture = np.clip(lum / np.maximum(soft, 1e-4), 0.78, 1.12)
        light = np.clip(soft / max(1e-4, float(np.median(soft))), 0.55, 1.12) ** 0.6
        k = (0.2 + 0.8 * texture) * light
    h, w = lum.shape
    wear = 0.9 + 0.1 * value_noise(w, h, 9, seed + 1, octaves=2)        # thin patches show as lighter paint, not holes
    rgb = p[..., :3] * (k * wear)[..., None]
    h, w = lum.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    rough = value_noise(w, h, 5, seed, octaves=2) * 3.2
    mask = np.clip((edge - rough) / 1.2, 0, 1)
    alpha = p[..., 3] * mask
    if keep is not None:
        alpha *= 1 - keep
    out = np.concatenate([np.clip(rgb, 0, 1), alpha[..., None]], axis=2)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


MAX_TX = 2048     # no texture wider than this (web and mobile GPUs; tests/unit_tests.gd checks every bg2 tile)


def spacers(x):
    """Transparent 1-px-high spacers that add up to x texels, none wider than MAX_TX."""
    out = []
    while x > 0:
        out.append(min(x, MAX_TX))
        x -= out[-1]
    return out


def register(room, name, x, y, gate):
    path = os.path.join(BG, room, 'room.json')
    js = json.load(open(path))
    layers = [L for L in js['layers'] if L.get('name') != name]
    at = [i for i, L in enumerate(layers) if L.get('name') == 'base'][0] + 1
    e = {"name": name, "files": [f'spacer_{n}.png' for n in spacers(x)] + [f'{name}.png'], "parallax": 1.0, "y": y / D,
         "repeat": False}
    e.update(gate)
    js['layers'] = layers[:at] + [e] + layers[at:]
    with open(path, 'w') as f:
        json.dump(js, f, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--preview', default='')
    a = ap.parse_args()
    want = [q for q in a.only.split(',') if q] or list(WALLS)
    rows = []
    for qid in WALLS:
        cfg = WALLS[qid]
        x, y, w, h = cfg['box']
        name = f'mural_{qid}'
        rows.append((qid, cfg, name))
        if qid not in want:
            continue
        base = full_base(cfg['room'])
        wall = base.crop((x, y, x + w, y + h))
        surface = wall
        if 'tex' in cfg:
            tx, ty, tw, th = cfg['tex']
            surface = tiled(base.crop((tx, ty, tx + tw, ty + th)), w, h)
        cv = Canvas(w / D, h / D, D)
        cfg['fn'](cv, w / D, h / D, np.random.default_rng(cfg['seed']))
        keep = fence_keep(wall) if cfg.get('keep') == 'fence' else None
        im = on_wall(cv.to_image(), surface, cfg['seed'], cfg.get('flat'), keep)
        rdir = os.path.join(BG, cfg['room'])
        im.save(os.path.join(rdir, f'{name}.png'), optimize=True)
        for n in spacers(x):
            Image.new('RGBA', (n, 1), (0, 0, 0, 0)).save(os.path.join(rdir, f'spacer_{n}.png'))
        stale = os.path.join(rdir, f'spacer_{x}.png')
        if x > MAX_TX and os.path.exists(stale):
            os.remove(stale)      # from before spacers were split
            if os.path.exists(stale + '.import'):
                os.remove(stale + '.import')
        register(cfg['room'], name, x, y, {"requires": f"quest:{qid}=done"})
        print(f"{cfg['room']}: {name}.png {w}x{h} tx at ({x}, {y}), requires quest:{qid}=done")
        if a.preview:
            os.makedirs(a.preview, exist_ok=True)
            pad = 60
            shot = base.crop((x - pad, max(0, y - pad), x + w + pad, min(base.height, y + h + pad))).copy()
            shot.alpha_composite(im, (pad, y - max(0, y - pad)))
            shot.save(os.path.join(a.preview, f'{name}.png'))
    with open(LEDGER, 'w') as f:
        f.write("# Kiki's district murals (Bellwether in Colour)\n\n"
                "Generated by `tools/art2/env/murals_chain.py` (deterministic, Pillow + numpy, the project's own raster kit).\n"
                "Project-original art; the only outside material is the OFL typefaces already shipped with the game.\n\n"
                "| File | Size | Shown when | What it is |\n|---|---|---|---|\n")
        for qid, cfg, name in rows:
            x, y, w, h = cfg['box']
            f.write(f"| `game/assets/bg2/{cfg['room']}/{name}.png` | {w}x{h} tx at ({x}, {y}) | `requires quest:{qid}=done` "
                    f"| {cfg['what']} |\n")
        f.write("\nEach is a layer after `base` in its room's `room.json`, placed with transparent `spacer_<x>.png` files (none wider than 2048 tx). While Nico "
                "holds the street, `chains.gd` uncovers the mural strip by strip, left to right, as the paint meter fills. The "
                "paint is multiplied by the wall in `base_*.png`, so re-run the script after regenerating any of these rooms "
                "with `gen_env2.py` (which does this itself).\n")


if __name__ == '__main__':
    main()
