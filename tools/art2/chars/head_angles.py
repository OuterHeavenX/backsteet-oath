#!/usr/bin/env python3
"""Writes how far each head is tilted into the packed sheets (a third number in "head": degrees, + = the crown leans the way the
figure looks), without drawing anything again. Hats need it (game/scripts/core/actor.gd, wear_hat). gen_chars2.py writes it by itself.

Usage: python3 tools/art2/chars/head_angles.py [id ..]          without ids: every sheet of game/assets/sprites/chars
Every solved head is compared with the place the sheet knows: a sheet whose poses have changed since is left alone and named.
"""
import json
import os
import sys

import gen_chars2 as G
from rig import solve


def tilt(cid):
    p = os.path.join(G.OUT_SPR, cid + '.json')
    js = json.load(open(p))
    if 'pair' in js or not js.get('head') or cid in ('biscuit', 'ball'):
        return None
    spec = G.spec_for(cid)
    b, A = G.body_for(spec), G.anims_for(spec)
    n = len(js['head'])
    out, k, worst = [None] * n, 0, 0.
    for name in [a for a in G.FIGHTER_ORDER if a in A]:
        for q in A[name]['frames']:
            if k >= n:
                return 'more poses than pictures'
            s = solve(q, b)
            x, y = js['head'][k][:2]
            worst = max(worst, abs(s.head_c[0] * G.DEN - x), abs(s.head_c[1] * G.DEN - y))
            out[k] = [x, y, round(float(s.head_ang), 1)]
            k += 1
    if k != n:
        return f'{n} pictures, {k} poses'
    if worst > .3:
        return f'a head is {worst:.1f} away from its place'
    js['head'] = out
    with open(p, 'w') as fh:
        json.dump(js, fh, separators=(',', ':'))
    return ''


if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(G.OUT_SPR) if f.endswith('.json'))
    done = 0
    for cid in ids:
        try:
            r = tilt(cid)
        except (KeyError, StopIteration, SystemExit) as e:
            r = f'no such person in the specs ({e!r})'
        if r == '':
            done += 1
        elif r:
            print(cid, r)
    print(done, 'sheets know how their heads are tilted')
