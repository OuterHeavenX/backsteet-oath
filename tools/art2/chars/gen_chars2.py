#!/usr/bin/env python3
"""BACKSTREET OATH -- v2 character generator (density 2, packed atlases).

Deterministic, offline: Python 3 + Pillow + numpy. Character identities come
from the v1 spec tables (tools/art/gen_characters.py); bodies, poses, faces and
rendering are new (see docs/assets/CHARACTERS_V2.md and
docs/visual/ASSET_CONTRACT_V2.md section 1).

Usage:
  python3 tools/art2/chars/gen_chars2.py --only nico,duke [--preview DIR] [--jobs 4]
  python3 tools/art2/chars/gen_chars2.py --benchmark
  python3 tools/art2/chars/gen_chars2.py --all
  python3 tools/art2/chars/gen_chars2.py --portraits nico,dot   (portraits only)
  python3 tools/art2/chars/gen_chars2.py --pair nico,tess       (a couple in one picture: dance, hug, kiss ... pair.py)
  python3 tools/art2/chars/gen_chars2.py --only nico --redraw phone,wave   (a few animations again or for the first time, the rest stays)
"""
import argparse
import json
import math
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np                       # noqa: E402
from PIL import Image                    # noqa: E402

from raster import Canvas                # noqa: E402
from rig import body_for, solve, NORMAL  # noqa: E402
from draw import Frame, Look, V1         # noqa: E402
import poses                             # noqa: E402
import wear                              # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT_SPR = os.path.join(ROOT, 'game', 'assets', 'sprites', 'chars')
OUT_POR = os.path.join(ROOT, 'game', 'assets', 'portraits2')
DEN = 2
PAD = 8                    # transparent padding between packed rects and to the atlas edge (>= 6 tx)

BENCHMARK = ['nico', 'dogs_brawler', 'dogs_flanker', 'duke', 'dot', 'towna', 'townd']
BENCH_PORTRAITS = ['nico', 'dot', 'duke', 'dogs']

# v2 spec extensions (bosses read bigger; everything else inherits v1 identity)
EXT = {
    'duke': dict(boss_scale=1.06),
    'otto': dict(boss_scale=1.04),
    'rook': dict(boss_scale=1.03),
    'rook_p2': dict(boss_scale=1.03),
    'yard_brawler': dict(wear=('mallet_hand',)), 'yard_heavy': dict(wear=('mallet_hand',)), 'saints_flanker': dict(wear=('mallet_hand',)),     # on the ladders at the arch
}

FIGHTER_ORDER = ['idle', 'walk', 'run', 'jump', 'land', 'punch_a', 'punch_b', 'punch_c', 'kick', 'kick_c',
                 'jump_kick', 'jump_punch', 'run_punch', 'dropkick', 'guard', 'hurt_high', 'hurt_low', 'hurt_back',
                 'knockdown', 'getup', 'dizzy', 'pickup', 'carry', 'carry_walk', 'throw', 'swing', 'sweep',
                 'rising_kick', 'slam', 'victory', 'talk', 'cower', 'spin_kick', 'slide', 'uppercut'] + \
    poses.SCENE_ORDER      # the quiet scenes: sit, wave, lean ... (README.md); appended, so older frames keep their numbers

SPRINGS = {           # k, damping, gain, clamp (u)
    'hair': (0.34, 0.52, 1.7, 5.0),
    'tails': (0.16, 0.30, 1.0, 9.0),
    'hem': (0.28, 0.48, 1.0, 4.0),
    'chain': (0.20, 0.36, 1.0, 4.0),
}


import specs_extra                       # noqa: E402
GANGS = set(V1.GANG_NAMES) | set(specs_extra.EXTRA_GANGS)
GANG_PORTRAIT = dict(V1.GANG_PORTRAIT, **specs_extra.EXTRA_GANG_PORTRAIT)


def spec_for(cid):
    s = dict(V1.CHAR_BY_ID[cid] if cid in V1.CHAR_BY_ID else specs_extra.EXTRA_BY_ID[cid])
    s.update(EXT.get(cid, {}))
    return s


GANG_STYLE = {'brawler': 'brawler', 'flanker': 'flanker', 'blocker': 'blocker', 'heavy': 'heavy', 'weapon': 'weapon',
              'thrower': 'thrower'}
STORY_STYLE = {'nico': 'hero', 'mara': 'hero', 'eli': 'hero', 'benny': 'brawler', 'price': 'blocker', 'duke': 'heavy',
               'otto': 'heavy', 'jett': 'flanker', 'rhea': 'weapon', 'sabine': 'weapon', 'lou': 'thrower',
               'rook': 'hero', 'rook_p2': 'brawler', 'kowal': 'weapon', 'mae': 'hero'}
SIG = {'duke': 'duke', 'otto': 'otto', 'grays_heavy': 'sergeant', 'jett': 'jett', 'rhea': 'rhea', 'lou': 'lou',
       'sabine': 'sabine', 'rook': 'rook', 'rook_p2': 'rook_p2', 'kowal': 'kowal', 'mae': 'mae'}


wear.load()                              # what single groups of people wear and do (wear.py)
STORY_STYLE.update(wear.STYLE)
SIG.update(wear.SIG)
FIGHTER_ORDER += [n for n in dict.fromkeys(wear.ORDER) if n not in FIGHTER_ORDER]      # several people may know the same pose


def style_for(cid):
    if '_' in cid and cid.split('_', 1)[0] in GANGS:
        return GANG_STYLE.get(cid.split('_', 1)[1], 'brawler')
    return STORY_STYLE.get(cid, 'hero')


def acts_as(cid):
    """An outfit moves like the person who wears it: tess_fair has the poses, the style and the techniques of tess."""
    base = cid.split('_')[0]
    return base if base in poses.FULL_CAST + poses.SMALL_CAST else cid


def anims_for(spec):
    who = acts_as(spec['id'])
    if spec.get('civilian'):
        A = poses.civilian_anims()
    else:
        A = poses.fighter_anims(style_for(who), SIG.get(who), techniques=who == 'nico')
    if who in poses.FULL_CAST + poses.SMALL_CAST:
        A.update(poses.scene_anims(who))
    if spec['id'] in wear.ANIMS:
        A = wear.ANIMS[spec['id']](A) or A
    return A


# ----------------------------------------------------------------------------- secondary motion

def secondary(A, solved, leg_r):
    """Spring-lagged drag vectors per frame for hair / tails / hem / chain. A['drag'] scales them (scene anims)."""
    n = len(solved)
    amount = A.get('drag', 1.0)
    vel = A.get('vel') or [(0.0, 0.0)] * n
    loop = A.get('loop', False)
    out = [dict() for _ in range(n)]
    for key, (k, d, gain, clamp) in SPRINGS.items():
        # driver: head for hair/tails, hip for hem/chain
        travel = [0.0, 0.0]
        targets = []
        cycles = 3 if loop else 1
        for c in range(cycles):
            for i in range(n):
                s = solved[i]
                travel[0] += vel[i][0] * leg_r
                travel[1] += vel[i][1] * leg_r
                p = s.head_c if key in ('hair', 'tails') else s.hip
                targets.append((p[0] + travel[0], p[1] + travel[1], i, c))
        x = [targets[0][0], targets[0][1]]
        v = [0.0, 0.0]
        for (tx, ty, i, c) in targets:
            for _ in range(2):                    # two sub-steps per frame
                ax = k * (tx - x[0]) - d * v[0]
                ay = k * (ty - x[1]) - d * v[1]
                v[0] += ax
                v[1] += ay
                x[0] += v[0]
                x[1] += v[1]
            if c == cycles - 1:
                dx, dy = (x[0] - tx) * gain, (x[1] - ty) * gain
                L = math.hypot(dx, dy)
                if L > clamp:
                    dx, dy = dx * clamp / L, dy * clamp / L
                out[i][key] = (dx * amount, dy * amount)
    return out


# ----------------------------------------------------------------------------- rendering

def canvas_bounds(b):
    h = b['stand_hip'] + b['torso'] + b['neck'] + b['R'] * 2.2
    s = h / 48.0
    return (-46 * s, -70 * s, 46 * s, 6 * s)


def pose_bounds(s, b):
    """Tight world-unit canvas bounds for a solved pose (aligned to the texel grid)."""
    R = b['R']
    pts = [s.hip, s.neck_base, s.sh_n, s.sh_f, s.elb_n, s.elb_f, s.wr_n, s.wr_f, s.fist_n, s.fist_f,
           s.knee_n, s.knee_f, s.ank_n, s.ank_f, s.hj_n, s.hj_f]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    hx, hy = s.head_c
    xs += [hx - R * 2.6, hx + R * 1.8]
    ys += [hy - R * 2.7, hy + R * 1.6]
    if s.pose.get('bounds'):                    # room for a prop that stands beside the figure
        xs += [s.pose['bounds'][0], s.pose['bounds'][2]]
        ys += [s.pose['bounds'][1], s.pose['bounds'][3]]
    m = 7.0 * max(1.0, b['w'])
    x0 = math.floor((min(xs) - m) * 2) / 2.0
    x1 = math.ceil((max(xs) + m) * 2) / 2.0
    y0 = math.floor((min(ys) - m) * 2) / 2.0
    y1 = math.ceil((max(max(ys), 0.0) + 4.0) * 2) / 2.0
    return x0, y0, x1, y1


def render_frame(args):
    cid, name, idx = args
    spec = spec_for(cid)
    b = body_for(spec)
    look = Look(spec)
    A = anims_for(spec)[name]
    leg_r = b['stand_hip'] / (NORMAL['thigh'] + NORMAL['shin'] + NORMAL['ankle'])
    solved = [solve(p, b) for p in A['frames']]
    sec = secondary(A, solved, leg_r)
    s = solved[idx]
    x0, y0, x1, y1 = pose_bounds(s, b)
    cv = Canvas(x0, y0, x1, y1, den=DEN)
    Frame(cv, look, s, sec[idx]).render()
    cv.finish()
    img = cv.downsample()
    ox, oy = cv.origin_tx()
    a = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(a > 0)
    if xs.min() <= 0 or ys.min() <= 0 or xs.max() >= img.width - 1:
        print('WARNING clipped frame', cid, name, idx, file=sys.stderr)
    x_0, x_1 = max(xs.min() - 1, 0), min(xs.max() + 2, img.width)
    y_0, y_1 = max(ys.min() - 1, 0), min(ys.max() + 2, img.height)
    crop = img.crop((x_0, y_0, x_1, y_1))
    p = s.pose
    hand = [round(s.fist_n[0] * DEN, 1), round(s.fist_n[1] * DEN, 1), round(float(p['wang']), 1),
            0 if (p['near_arm_back'] or p.get('near_arm_under') or p.get('weapon_behind')) else 1]
    if p.get('carry_pt'):                       # hands left and right of a big hat: what is carried lies between them, above it
        hand[:2] = [round(p['carry_pt'][0] * DEN, 1), round(p['carry_pt'][1] * DEN, 1)]
    head = [round(s.head_c[0] * DEN, 1), round(s.head_c[1] * DEN, 1), round(float(s.head_ang), 1)]
    meta = dict(ox=int(x_0 - round(ox)), oy=int(y_0 - round(oy)), hand=hand, head=head,
                feet=[(s.ank_n[0], s.ank_n[1]), (s.ank_f[0], s.ank_f[1])], lift=(p['lift_n'] or p['fn'][1] < -0.6,
                                                                                   p['lift_f'] or p['ff'][1] < -0.6))
    return (name, idx, crop.tobytes(), crop.size, meta)


def pack(sizes, width):
    """Shelf packer with PAD spacing. Returns positions and atlas height."""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0]))
    pos = [None] * len(sizes)
    x, y, shelf_h = PAD, PAD, 0
    for i in order:
        w, h = sizes[i]
        if x + w + PAD > width:
            x = PAD
            y += shelf_h + PAD
            shelf_h = 0
        pos[i] = (x, y)
        x += w + PAD
        shelf_h = max(shelf_h, h)
    return pos, y + shelf_h + PAD


def anim_entry(a, drawn):
    """JSON entry of one animation. 'seq' = the order the drawn frames are shown in (they may come back), 'loop_from' = the
    step a loop returns to: the steps before it play once (actor.gd)."""
    e = {'frames': [drawn[k] for k in a['seq']] if 'seq' in a else drawn, 'fps': a.get('fps', 12), 'loop': bool(a.get('loop', False))}
    if a.get('loop_from'):
        e['loop_from'] = a['loop_from']
    return e


def _reuse(cid, jobs, redraw):
    """The pictures already in the packed sheet, for a rebuild that only draws some animations (--redraw), also new ones:
    ({(name, index): (image, meta)}, the palette of the sheet); an animation with another number of pictures than before is drawn."""
    p = os.path.join(OUT_SPR, cid)
    if not redraw or not os.path.exists(p + '.json'):
        return {}, None
    js = json.load(open(p + '.json'))
    src = Image.open(p + '.png')
    im, done = src.convert('RGBA'), {}
    for n in dict.fromkeys(j[1] for j in jobs):
        old = sorted(set(js['anims'][n]['frames'])) if n in js['anims'] and n not in redraw else []
        if len(old) != sum(j[1] == n for j in jobs):
            if n not in redraw:
                print('%s: %s is not in the sheet like this, drawn' % (cid, n))
            continue
        for i, k in enumerate(old):
            x, y, w, h, ox, oy = js['frames'][k]
            done[n, i] = (im.crop((x, y, x + w, y + h)), dict(ox=ox, oy=oy, hand=js['hand'][k], head=js['head'][k]))
    return done, np.unique(np.asarray(im).reshape(-1, 4), axis=0) if src.mode == 'P' else None


def _in_palette(atlas, pal):
    """The atlas in the colours the sheet had: pictures taken over stay the same to the bit, new ones get the nearest colours."""
    a = np.asarray(atlas)
    cols, inv = np.unique(a.reshape(-1, 4), axis=0, return_inverse=True)
    pre = lambda c: np.concatenate([c[:, :3] * (c[:, 3:] / 255.0), c[:, 3:]], axis=1)
    dist = lambda B: np.concatenate([((A[i:i + 4096, None] - B[None]) ** 2).sum(-1) for i in range(0, len(A), 4096)])
    A, count = pre(cols.astype(float)), np.bincount(inv.reshape(-1))
    while len(pal) < 256:                       # places the sheet left empty go to the new colours that are missed most
        miss = dist(pre(pal.astype(float))).min(1) * count
        if miss.max() <= 0:
            break
        pal = np.concatenate([pal, cols[miss.argmax()][None]])
    for _ in range(24):                         # a full one: a colour nobody would miss (its neighbour is as good) makes room for one that is not there
        P = pre(pal.astype(float))
        d = dist(P)
        miss = d.min(1) * count
        if d.min(1).max() < 200.0 or miss.max() < 2000.0:
            break
        use = np.bincount(d.argmin(1), weights=count, minlength=len(pal))
        gap = ((P[:, None] - P[None]) ** 2).sum(-1) + np.eye(len(P)) * 1e9
        cost = gap.min(1) * use
        if cost.min() > miss.max() * 0.25:
            break
        pal[cost.argmin()] = cols[np.where(d.min(1) >= 200.0, miss, 0.0).argmax()]
    near = dist(pre(pal.astype(float))).argmin(1)
    out = Image.fromarray(near[inv.reshape(-1)].reshape(a.shape[:2]).astype(np.uint8), 'P')
    out.putpalette(pal.astype(np.uint8).tobytes(), 'RGBA')
    return out


def build_character(cid, pool, preview=None, redraw=()):
    t0 = time.time()
    spec = spec_for(cid)
    b = body_for(spec)
    A = anims_for(spec)
    civ = bool(spec.get('civilian'))
    names = [n for n in FIGHTER_ORDER if n in A]
    jobs = [(cid, n, i) for n in names for i in range(len(A[n]['frames']))]
    done, pal = _reuse(cid, jobs, redraw)
    for (name, idx, data, size, meta) in pool.map(render_frame, [j for j in jobs if j[1:] not in done], chunksize=2):
        done[name, idx] = (Image.frombytes('RGBA', size, data), meta)
    frames, metas, anim_frames = [], [], {n: [] for n in names}
    for (_, name, idx) in jobs:
        img, meta = done[name, idx]
        anim_frames[name].append(len(frames))
        frames.append(img)
        metas.append(meta)
    sizes = [f.size for f in frames]
    width = 1024
    pos, H = pack(sizes, width)
    if H > 2048:
        width = 2048
        pos, H = pack(sizes, width)
    H = int(math.ceil(H / 8.0) * 8)
    atlas = Image.new('RGBA', (width, H), (0, 0, 0, 0))
    for f, p in zip(frames, pos):
        atlas.alpha_composite(f, p)
    leg_r = b['stand_hip'] / (NORMAL['thigh'] + NORMAL['shin'] + NORMAL['ankle'])
    anims = {}
    for n in names:
        a = A[n]
        e = anim_entry(a, anim_frames[n])
        if 'stride' in a:
            e['stride'] = round(a['stride'] * leg_r, 2)
        if 'contact' in a:
            e['contact'] = a['contact']
        anims[n] = e
    if civ:
        # civilians never attack: alias attack keys to the talk gesture (contact on the gesture frame)
        for k in poses.ALIAS_ATTACKS:
            if k not in anims:
                anims[k] = {'frames': anims['talk']['frames'][:3], 'fps': 10, 'loop': False, 'contact': 1}
    # v1 compatibility alias
    anims['hurt'] = dict(anims['hurt_high'])
    # standing crown height incl. hair: top of the relaxed 'talk' frame (trim margin is 1 tx)
    height = int(-metas[anim_frames['talk'][0]]['oy'] - 1)
    js = {
        'id': cid, 'version': 2, 'density': DEN, 'height': height,
        'frames': [[p[0], p[1], f.size[0], f.size[1], m['ox'], m['oy']] for f, p, m in zip(frames, pos, metas)],
        'hand': [m['hand'] for m in metas],
        'head': [m['head'] for m in metas],
        'anims': anims,
    }
    os.makedirs(OUT_SPR, exist_ok=True)
    if pal is not None and len(pal) <= 256:
        atlas = _in_palette(atlas, pal)
    atlas.save(os.path.join(OUT_SPR, cid + '.png'), optimize=True)
    with open(os.path.join(OUT_SPR, cid + '.json'), 'w') as fh:
        json.dump(js, fh, separators=(',', ':'))
    # numeric foot-plant check
    drift = foot_drift(A, metas, anim_frames, leg_r)
    dt = time.time() - t0
    print('%-14s %3d frames  atlas %dx%d  %.1fs  drift(tx) %s' % (cid, len(frames), width, H, dt,
                                                                   ' '.join('%s=%.2f' % kv for kv in drift.items())))
    if preview:
        make_previews(cid, frames, metas, anim_frames, anims, preview)
    return js


def _dog_frame(args):
    name, idx = args
    import dog
    A = dog.anims()
    cv = dog.render(A[name]['frames'][idx], den=DEN)
    img = cv.downsample()
    ox, oy = cv.origin_tx()
    a = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(a > 0)
    x_0, x_1 = max(xs.min() - 1, 0), min(xs.max() + 2, img.width)
    y_0, y_1 = max(ys.min() - 1, 0), min(ys.max() + 2, img.height)
    if xs.min() <= 0 or ys.min() <= 0 or xs.max() >= img.width - 1:
        print('WARNING clipped frame biscuit', name, idx, file=sys.stderr)
    crop = img.crop((x_0, y_0, x_1, y_1))
    p = A[name]['frames'][idx]
    return (name, idx, crop.tobytes(), crop.size, dict(ox=int(x_0 - round(ox)), oy=int(y_0 - round(oy))))


def build_dog(pool, preview=None):
    import dog
    t0 = time.time()
    A = dog.anims()
    names = ['idle', 'walk', 'sit', 'bark']
    jobs = [(n, i) for n in names for i in range(len(A[n]['frames']))]
    results = pool.map(_dog_frame, jobs)
    frames, metas, anim_frames = [], [], {n: [] for n in names}
    for (name, idx, data, size, meta) in results:
        anim_frames[name].append(len(frames))
        frames.append(Image.frombytes('RGBA', size, data))
        metas.append(meta)
    pos, H = pack([f.size for f in frames], 512)
    H = int(math.ceil(H / 8.0) * 8)
    atlas = Image.new('RGBA', (512, H), (0, 0, 0, 0))
    for f, p in zip(frames, pos):
        atlas.alpha_composite(f, p)
    anims = {}
    for n in names:
        e = {'frames': anim_frames[n], 'fps': A[n]['fps'], 'loop': bool(A[n].get('loop', False))}
        for k in ('stride', 'contact'):
            if k in A[n]:
                e[k] = A[n][k]
        anims[n] = e
    anims['run'] = dict(anims['walk'])
    height = max(-m['oy'] - 1 for m in metas[:len(anim_frames['idle'])])
    js = {'id': 'biscuit', 'version': 2, 'density': DEN, 'height': int(height),
          'frames': [[p[0], p[1], f.size[0], f.size[1], m['ox'], m['oy']] for f, p, m in zip(frames, pos, metas)],
          'hand': [[0, -20, 0, 1] for _ in frames], 'head': [[22, -36] for _ in frames], 'anims': anims}
    atlas.save(os.path.join(OUT_SPR, 'biscuit.png'), optimize=True)
    with open(os.path.join(OUT_SPR, 'biscuit.json'), 'w') as fh:
        json.dump(js, fh, separators=(',', ':'))
    print('%-14s %3d frames  atlas %dx%d  %.1fs' % ('biscuit', len(frames), 512, H, time.time() - t0))
    if preview:
        make_previews('biscuit', frames, [dict(m, hand=[0, 0, 0, 1]) for m in metas], anim_frames, anims, preview,
                      names=names)
    return js


def _crop(cv, label):
    """Downsample and trim a finished canvas -> (image bytes, size, frame offset from the anchor)."""
    img = cv.downsample()
    ox, oy = cv.origin_tx()
    a = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(a > 0)
    if xs.min() <= 0 or ys.min() <= 0 or xs.max() >= img.width - 1:
        print('WARNING clipped frame', label, file=sys.stderr)
    x_0, x_1 = max(xs.min() - 1, 0), min(xs.max() + 2, img.width)
    y_0, y_1 = max(ys.min() - 1, 0), min(ys.max() + 2, img.height)
    crop = img.crop((x_0, y_0, x_1, y_1))
    return crop.tobytes(), crop.size, dict(ox=int(x_0 - round(ox)), oy=int(y_0 - round(oy)))


def _pair_frame(args):
    who, name, idx = args
    import pair
    specs = [spec_for(c) for c in pair.ARM.get(who, who)]
    bodies = [body_for(s) for s in specs]
    A = pair.anims()[name]
    secs = []
    for i, key in enumerate('ab'):              # hair and cloth of each of them follow their own movement
        leg_r = bodies[i]['stand_hip'] / (NORMAL['thigh'] + NORMAL['shin'] + NORMAL['ankle'])
        solved = [pair.solve_pair((f['a'], f['b']), bodies)[i] for f in A['frames']]
        secs.append(secondary(A, solved, leg_r)[idx])
    cv, solved = pair.render(A['frames'][idx], [Look(s) for s in specs], bodies, secs, pose_bounds, DEN, Frame)
    data, size, meta = _crop(cv, 'pair %s %s %d' % ('+'.join(who), name, idx))
    q = A['frames'][idx]['a']
    hx, hy = solved[0].head_c
    meta['head'] = [round((q['x'] + hx) * DEN, 1), round(hy * DEN, 1)]
    return (name, idx, data, size, meta)


PAIRS = [('nico', 'tess'), ('nico', 'tess_fair'), ('eli', 'mara'), ('nico', 'georgina')]        # couples built by --all


def build_pair(who, pool, preview=None):
    """Two people in one picture (pair.py): pair_<a>_<b>.png/.json in the atlas format of any other character. Each
    animation also says where the two are in the picture (spots, units from the middle), so the game can keep them on their
    own sides."""
    import pair
    t0 = time.time()
    cid = 'pair_%s_%s' % who
    A = pair.anims()
    names = pair.rows(who)
    results = pool.map(_pair_frame, [(who, n, i) for n in names for i in range(len(A[n]['frames']))], chunksize=1)
    frames, metas, anim_frames = [], [], {n: [] for n in names}
    for (name, idx, data, size, meta) in results:
        anim_frames[name].append(len(frames))
        frames.append(Image.frombytes('RGBA', size, data))
        metas.append(meta)
    pos, H = pack([f.size for f in frames], 1024)
    H = int(math.ceil(H / 8.0) * 8)
    atlas = Image.new('RGBA', (1024, H), (0, 0, 0, 0))
    for f, p in zip(frames, pos):
        atlas.alpha_composite(f, p)
    anims = {n: dict(anim_entry(A[n], anim_frames[n]), spots=list(A[n]['spots'])) for n in names}
    for n in names:                             # 'then' = (animation, times): what they go on doing by themselves, without a new call
        if 'then' in A[n]:
            on, k = A[n]['then']
            anims[n].update(loop=True, loop_from=len(anims[n]['frames']))
            anims[n]['frames'] = anims[n]['frames'] + [f for f in anim_frames[on] for _ in range(k)]
    anims['idle'] = dict(anims[names[0]])       # every sheet has these two; nobody walks in an embrace
    if 'walk' in names:
        anims['walk']['stride'] = A['walk']['stride']
    else:
        anims['walk'] = dict(anims['idle'], stride=30.0)
    js = {'id': cid, 'version': 2, 'density': DEN, 'height': int(-metas[0]['oy'] - 1), 'pair': list(who),
          'frames': [[p[0], p[1], f.size[0], f.size[1], m['ox'], m['oy']] for f, p, m in zip(frames, pos, metas)],
          'hand': [[0, -40, 0, 1] for _ in frames], 'head': [m['head'] for m in metas], 'anims': anims}
    atlas.save(os.path.join(OUT_SPR, cid + '.png'), optimize=True)
    with open(os.path.join(OUT_SPR, cid + '.json'), 'w') as fh:
        json.dump(js, fh, separators=(',', ':'))
    print('%-14s %3d frames  atlas %dx%d  %.1fs' % (cid, len(frames), 1024, H, time.time() - t0))
    if preview:
        make_previews(cid, frames, metas, anim_frames, anims, preview, names=names)
    return js


def add_pair_rows(who, pool, names):
    """New rows below the pictures a couple already has (--pair a,b --redraw row): the old pictures stay where they are and as they are, to the bit."""
    import pair
    cid = 'pair_%s_%s' % who
    p, A = os.path.join(OUT_SPR, cid), pair.anims()
    js, src = json.load(open(p + '.json')), Image.open(p + '.png')
    names = [n for n in names if n not in js['anims']]
    got = pool.map(_pair_frame, [(who, n, i) for n in names for i in range(len(A[n]['frames']))], chunksize=1)
    old = src.convert('RGBA')
    pos, H = pack([r[3] for r in got], old.width)
    atlas = Image.new('RGBA', (old.width, int(math.ceil((old.height + H - PAD) / 8.0) * 8)), (0, 0, 0, 0))
    atlas.paste(old, (0, 0))
    drawn = {n: [] for n in names}
    for (name, idx, data, size, m), (x, y) in zip(got, pos):
        y += old.height - PAD
        atlas.paste(Image.frombytes('RGBA', size, data), (x, y))
        drawn[name].append(len(js['frames']))
        js['frames'].append([x, y, size[0], size[1], m['ox'], m['oy']])
        js['hand'].append([0, -40, 0, 1])
        js['head'].append(m['head'])
    for n in names:
        js['anims'][n] = dict(anim_entry(A[n], drawn[n]), spots=list(A[n]['spots']))
    if src.mode == 'P':
        atlas = _in_palette(atlas, np.unique(np.asarray(old).reshape(-1, 4), axis=0))
    same = np.array_equal(np.asarray(atlas.convert('RGBA'))[:old.height], np.asarray(old))
    atlas.save(p + '.png', optimize=True)
    with open(p + '.json', 'w') as fh:
        json.dump(js, fh, separators=(',', ':'))
    print('%-14s +%d frames %s  atlas %dx%d  old pictures %s' % (cid, len(got), names, *atlas.size, 'the same to the bit' if same else 'CHANGED'))


def foot_drift(A, metas, anim_frames, leg_r):
    """Max world-x drift (tx) of a planted foot across consecutive planted frames."""
    out = {}
    for n in ('walk', 'run', 'carry_walk', 'stroll', 'stroll_hold', 'stroll_hold_back'):
        idxs = anim_frames.get(n, [])
        if not idxs or 'feet' not in metas[idxs[0]]:            # not there, or taken over from the old sheet
            continue
        stride = A[n]['stride'] * leg_r
        k = len(idxs)
        worst = 0.0
        for side in (0, 1):
            for i in range(k):
                j = (i + 1) % k
                mi, mj = metas[idxs[i]], metas[idxs[j]]
                if mi['lift'][side] or mj['lift'][side]:
                    continue
                xi = mi['feet'][side][0] + i * stride / k
                xj = mj['feet'][side][0] + (i + 1) * stride / k
                worst = max(worst, abs(xj - xi) * DEN)
        out[n] = worst
    return out


# ----------------------------------------------------------------------------- previews

def make_previews(cid, frames, metas, anim_frames, anims, outdir, names=None):
    os.makedirs(outdir, exist_ok=True)
    z = 2
    cellw = max(f.size[0] for f in frames) + 8
    cellh = max(f.size[1] for f in frames) + 8
    # contact sheet: one row per anim, frames placed by anchor on a ground line
    names = names or [n for n in FIGHTER_ORDER if n in anim_frames]
    maxn = max(len(anim_frames[n]) for n in names)
    cw, ch = 120, 150
    sheet = Image.new('RGBA', (cw * maxn + 90, ch * len(names)), (104, 106, 116, 255))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(sheet)
    for r, n in enumerate(names):
        dr.text((4, r * ch + 4), n, fill=(255, 255, 255, 255))
        gy = r * ch + 128
        dr.line([(90, gy), (sheet.width, gy)], fill=(80, 82, 90, 255))
        for c, fi in enumerate(anim_frames[n]):
            f, m = frames[fi], metas[fi]
            ax = 90 + c * cw + cw // 2
            sheet.alpha_composite(f, (ax + m['ox'], gy + m['oy']))
            if anims[n].get('contact') == c:
                dr.rectangle([90 + c * cw + 2, r * ch + 2, 90 + (c + 1) * cw - 2, r * ch + ch - 2], outline=(255, 200, 60, 255))
    sheet.save(os.path.join(outdir, '%s_sheet.png' % cid))
    # animated GIFs per anim (2x, grey + dark panels)
    for n in names:
        idxs = anim_frames[n]
        W, H = 200, 150
        imgs = []
        dur = int(1000 / max(anims[n].get('fps', 12), 1))
        for fi in idxs:
            f, m = frames[fi], metas[fi]
            pan = Image.new('RGBA', (W * 2, H), (110, 112, 122, 255))
            pan.paste((28, 26, 36, 255), (W, 0, W * 2, H))
            for k in range(2):
                pan.alpha_composite(f, (k * W + W // 2 + m['ox'], 130 + m['oy']))
            imgs.append(pan.resize((W * 2 * z, H * z), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
        imgs[0].save(os.path.join(outdir, '%s_%s.gif' % (cid, n)), save_all=True, append_images=imgs[1:],
                     duration=dur, loop=0)


# ----------------------------------------------------------------------------- portraits

PEXPR = ['neutral', 'happy', 'angry', 'surprised', 'sad']       # the order dialogue_box.gd (EMOTIONS) counts on
IN_LOVE = ('nico', 'tess')                                      # these two, in whatever they wear, have 'tender' as well


def portrait_exprs(cid):
    return PEXPR + ['tender'] if cid.split('_')[0] in IN_LOVE else PEXPR


def render_portrait(cid):
    import portrait
    return portrait.render(spec_for(cid), portrait_exprs(cid))


def build_portraits(ids):
    os.makedirs(OUT_POR, exist_ok=True)
    import portrait
    for cid in ids:
        src = GANG_PORTRAIT.get(cid, cid)          # gang portraits (dogs, rats ...) use their v1 model
        strip = wear.PORTRAIT[cid](portrait_exprs(cid)) if cid in wear.PORTRAIT else portrait.render(spec_for(src), portrait_exprs(cid))
        strip.save(os.path.join(OUT_POR, cid + '.png'), optimize=True)
        print('portrait', cid, strip.size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--benchmark', action='store_true')
    ap.add_argument('--new', action='store_true', help='v2-only ids (specs_extra.py) + their portraits')
    ap.add_argument('--portraits', default=None)
    ap.add_argument('--no-portraits', action='store_true')
    ap.add_argument('--pair', default='', help='two ids in one picture, e.g. nico,tess (several: nico,tess;nico_fair,tess_fair)')
    ap.add_argument('--redraw', default='', help='with --only: draw just these animations again and take the others over from the sheet '
                                                 'as it is (after a change to a few poses; not after a change to draw.py or a look)')
    ap.add_argument('--preview', default=None)
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    v1dir = os.path.join(ROOT, 'game', 'assets', 'sprites', 'characters')
    v1por = os.path.join(ROOT, 'game', 'assets', 'portraits')
    if a.all:
        ids = sorted(f[:-5] for f in os.listdir(v1dir) if f.endswith('.json')) + [c['id'] for c in specs_extra.EXTRA]
        pids = sorted(f[:-4] for f in os.listdir(v1por) if f.endswith('.png')) + list(specs_extra.EXTRA_PORTRAITS)
    elif a.new:
        ids = [c['id'] for c in specs_extra.EXTRA]
        pids = list(specs_extra.EXTRA_PORTRAITS)
    elif a.benchmark:
        ids, pids = BENCHMARK, BENCH_PORTRAITS
    else:
        ids = [x for x in a.only.split(',') if x]
        pids = []
    if a.portraits is not None:
        pids = [x for x in a.portraits.split(',') if x]
        ids = [] if not a.only else ids
    with Pool(a.jobs) as pool:
        for cid in ids:
            if cid == 'biscuit':
                build_dog(pool, a.preview)
            else:
                build_character(cid, pool, a.preview, [n for n in a.redraw.split(',') if n])
        for who in [tuple(w.split(',')) for w in a.pair.split(';') if w] or (PAIRS if a.all else []):
            if a.redraw:
                add_pair_rows(who, pool, [n for n in a.redraw.split(',') if n])
            else:
                build_pair(who, pool, a.preview)
    if pids and not a.no_portraits:
        build_portraits(pids)


if __name__ == '__main__':
    main()
