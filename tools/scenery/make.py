#!/usr/bin/env python
"""Builds the scenery of Backstreet Oath.

  python make.py room oq_kettle                          quick look at the whole room (density 1)
  python make.py room oq_kettle --view 300 700 --d 2     closer look at x 300..700
  python make.py room oq_kettle --state rosie_open       the room in a story state
  python make.py room bw_midway@open                     one of the room's complete pictures (MOODS: fair open, night, sunrise)
  python make.py room oq_kettle --final                  full quality, writes game/assets/bg2/oq_kettle
  python make.py room oq_kettle --post                   repeats the paint step on the last final render, writes the files
  python make.py room oq_kettle --redo auto              the same, with what has changed in the set drawn anew first (a sign that got other
                                                         words: seconds instead of minutes); --redo "330,380,60,96" = this rectangle
  python make.py layer old_quarter far [--final]         one skyline layer of a district ("all" = every layer)
  python make.py props crate bench [--final]             shared prop sprites (no names = all of them)
  python make.py card tuck_back [--final]                a photograph for the ending cards (cards/<id>.py)
  python make.py thing uptown tram_back [--final]        single things the scenes move about (things/<group>.py)
  python make.py clouds [--final]                        the white clouds that drift over every sky
  python make.py sheet kit.arch windows doors            contact sheets of kit parts: functions sheet_<name>(K) in a module
  python make.py api [kit.arch ..]                       every function a room file can use
  python make.py lint rooms.oq_kettle                    misspelt names, without rendering

Pictures for looking at land in tools/scenery/out/.
"""
import argparse
import fcntl
import importlib
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.append(os.path.join(HERE, '..', 'content'))
import tables  # noqa: E402
OUT = os.environ.get('SCENERY_OUT', os.path.join(HERE, 'out'))
os.makedirs(OUT, exist_ok=True)
T0 = time.time()


def say(*a):
    print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)


class Slot:
    """at most SCENERY_SLOTS renders at a time on this machine, the others wait their turn"""

    def __init__(s, n=int(os.environ.get('SCENERY_SLOTS', 2))):
        s.n = n

    def __enter__(s):
        from scn.core import CACHE
        waited = False
        while True:
            for i in range(s.n):
                s.f = open(os.path.join(CACHE, f'slot{i}.lock'), 'w')
                try:
                    fcntl.flock(s.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    return s
                except BlockingIOError:
                    s.f.close()
            if not waited:
                say('waiting for a free render slot')
                waited = True
            time.sleep(1.)

    def __exit__(s, *a):
        s.f.close()


# ---------------------------------------------------------------------------------------------- rendering helpers
def shoot(K, box, den, spp, name=None, look=None):
    """renders the screen rectangle box = (x0, x1, y0, y1) and paints it; returns (rgba, passes)"""
    from scn import core, post
    path = name or os.path.join(core.CACHE, f'tmp_{os.getpid()}.exr')
    core.camera(*box, den, spp)
    core.render(path)
    p = post.passes(path)
    if not name:
        os.remove(path)
    return post.process(p, den, dict(K.look, **(look or {})), facade=120.), p


def snap(box, den):
    """grows a rectangle to whole units so patches line up with the base texel for texel"""
    return math.floor(box[0]), math.ceil(box[1]), math.floor(box[2]), math.ceil(box[3])


def want(K, key, default=None):
    """a setting of the room, the most particular one wins: this mood in the room file, this mood in the district file, the room file,
    the district file. Dictionaries (LOOK, META, LIGHTMAP) are laid over each other"""
    mood = lambda o: getattr(o, 'MOODS', {}).get(K.mood, {}) if K.mood else {}
    found = [d for d in (vars(K.dist).get(key), vars(K.mod).get(key), mood(K.dist).get(key), mood(K.mod).get(key)) if d is not None]
    if isinstance(default, dict):
        return {k: v for d in found for k, v in d.items()}
    return found[-1] if found else default


def light_of(K):
    """the function that lights this room in this mood (rooms import a function called light from the toolbox, that one does not count)"""
    for o in (K.mod, K.dist):
        fn = getattr(o, 'MOODS', {}).get(K.mood, {}).get('light') if K.mood else None
        if fn:
            return fn
    own = vars(K.mod).get('light')
    return own if getattr(own, '__module__', '') == K.mod.__name__ else K.dist.light


def stage_of(rid, state=None, mood=None):
    """an empty stage in the light of a room"""
    from scn import core
    mod = importlib.import_module('rooms.' + rid)
    data = tables.rooms(os.path.join(core.GAME, 'data')).get(rid) or mod.DATA
    dist = importlib.import_module('district.' + getattr(mod, 'DISTRICT', data['district']))
    foot = getattr(mod, 'FOOT', 196. if rid.startswith('int_') else 214.)
    K = core.begin(rid, data['width'], foot, state)
    K.data, K.dist, K.mod, K.mood = data, dist, mod, mood
    if mood and mood not in getattr(mod, 'MOODS', {}):
        sys.exit(f'{rid} has no mood {mood!r}, only {list(getattr(mod, "MOODS", {}))}')
    K.look = want(K, 'LOOK', {})
    light_of(K)(K)
    return K


def load_room(rid, state=None, props=True, mood=None):
    K = stage_of(rid, state, mood)
    K.mod.build(K)
    if props:
        from kit import props as kp
        kp.place(K)
    return K


def span(K):
    """painted width: narrow rooms get extra wall on both sides for wide screens"""
    pad = getattr(K.mod, 'PAD', max(0, math.ceil((860 - K.W) / 2)))
    return -pad, K.W + pad


# ---------------------------------------------------------------------------------------------- commands
def cmd_room(a):
    from PIL import Image
    from scn import core, geo, out, post
    a.id, _, a.mood = a.id.partition('@')
    a.mood = a.mood or None
    if a.parts:
        return some_parts(a)
    a.post = a.post or bool(a.redo)
    if a.final or a.post:
        return final_room(a)
    K = load_room(a.id, a.state, not a.noprops, a.mood)
    say(f'built {len(core.bpy.data.objects)} objects')
    sx0, sx1 = span(K)
    y0, y1 = a.y or (out.Y0, out.Y1)
    boxes = [(*(a.view or (sx0, sx1)), y0, y1)]
    if a.looks:                                             # several close-ups from one built set, joined into one picture
        boxes = [tuple(float(v) for v in q.split(',')) for q in a.looks.split()]
        boxes = [q if len(q) == 4 else (*q, y0, y1) for q in boxes]
    if a.front:
        for q in K.fg:                                      # pieces in front of the fight, where they were built (not darkened, no parallax)
            for o in q['objects']:
                o.hide_render = False
    if not a.raw:
        geo.show_props(K, True)
        for q in K.sprites:                                 # things that move are separate pictures in the game
            for o in q['objects']:
                o.hide_render = False
        for q in K.anims:
            q['fn'](0)
    lay = want(K, 'LAYERS', [])

    def picture(x0, x1, y0, y1):
        with Slot():
            img, p = shoot(K, (x0, x1, y0, y1), a.d, a.spp)
        say('rendered')
        im = out.backdrop(lay, x0, x1, y0, y1, a.d, x0)
        im.alpha_composite(Image.fromarray(post.to8(img)))
        im = out.glows(im, [g for g in K.glows if not g.get('front')], x0, y0, a.d)
        if not a.nopeople:
            step = max(170, (x1 - x0) / 5)
            who = getattr(K.mod, 'PREVIEW', ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'tess'])
            x, i = x0 + step * .5, 0
            while x < x1 - 20:
                out.actor(im, who[i % len(who)], x, (300, 246, 322, 262)[i % 4], x0, y0, a.d, 'idle', 0, i % 2 == 1)
                x += step
                i += 1
        if a.guides:
            out.guides(im, x0, y0, a.d, K.data.get('walk', (218, 344)))
        return im

    ims = [picture(*q) for q in boxes]
    im = ims[0] if len(ims) == 1 else out.sheet(ims)
    f = os.path.join(OUT, a.o or f'{a.id}{"@" + a.mood if a.mood else ""}{"_" + a.state if a.state else ""}{"_%d" % boxes[0][0] if a.view or a.looks else ""}.png')
    im.convert('RGB').save(f)
    say(f, im.size)


def some_parts(a):
    """moving parts (K.sprite), foreground pieces (K.front) and props (prop_<number in rooms.json>) of a room that is already finished, drawn anew by name;
    everything else in its folder stays. Their renders take the place of the kept ones, or the next --redo would bring the old pictures back"""
    from scn import core, geo, out, post
    den, folder = a.d if a.d != 1 else 3, os.path.join(core.GAME, 'assets', 'bg2', a.id, a.mood or '')
    os.makedirs(os.path.join(core.CACHE, 'final'), exist_ok=True)
    exr = lambda n: os.path.join(core.CACHE, 'final', f'{a.id}{"@" + a.mood if a.mood else ""}__{n}.exr')
    f = os.path.join(folder, 'room.json')
    with open(f) as fh:
        data = json.load(fh)
    K = load_room(a.id, mood=a.mood)
    geo.show_props(K, False)
    left = set(a.parts.split(','))
    for q in K.sprites + K.fg:
        if q['name'] not in left:
            continue
        left.discard(q['name'])
        near = 'at' in q
        d = 2 if near else den
        undo = geo.only(q['objects'])
        b = snap(geo.bounds(q['objects'], pad=2), d)
        with Slot():
            pic, _ = shoot(K, b, d, a.spp, None if near else exr('sp_' + q['name']), dict(exposure=K.look.get('exposure', 1.) * q.get('dark', .55), bloom=.2) if near else None)
        undo()
        if q.get('soft'):
            pic = post.soft(pic, q['soft'] * 2)
        n = out.sprite(pic, folder, f'{"fg" if near else "sp"}_{q["name"]}')
        if near:
            data['fg'] = [e for e in data['fg'] if e['file'] != n] + [
                dict(file=n, x=round(x + (b[0] + b[1]) / 2 - q['ox'], 2), y=out.front_y(round(y + b[3] - q['oy'], 2), pic, 2), parallax=q['parallax'], fade=q['fade'], density=2, **q['gate']) for x, y in q['at']]
        else:
            e = dict(type=q['type'], file=n, x=round(q['x'], 2), y=round(q['y'], 2), pivot=[round((q['x'] - b[0]) * den, 1), round((q['y'] - b[2]) * den, 1)], density=den, **out.pieces(pic), **q['more'])
            i = next((i for i, o in enumerate(data['life']) if o.get('file') == n), None)
            if i is None:
                data['life'].append(e)
            else:
                data['life'][i] = e
        say(n, pic.shape)
    for i, q in sorted(K.props.items()):
        if f'prop_{i}' not in left:
            continue
        left.discard(f'prop_{i}')
        undo = geo.only_prop(K, i)
        b = snap(geo.bounds(q['objects'], pad=2), den)
        with Slot():
            pic, _ = shoot(K, b, den, a.spp, exr(f'prop{i}'))
        undo()
        out.save(pic, os.path.join(folder, f'prop_{i}.webp'))
        data['props'][str(i)] = dict(file=f'prop_{i}.webp', x=round(b[0] - q['x'], 3), y=round(b[2] - q['y'], 3), density=den)
        say(f'prop_{i}', pic.shape)
    with open(f, 'w') as fh:
        fh.write(json.dumps(data, indent=1) + '\n')
    if left:
        sys.exit('no such part: ' + ', '.join(sorted(left)))


def cmd_card(a):
    """a photograph for the ending cards, 1280 x 800 pixels in game/assets/cards: tools/scenery/cards/<id>.py (README, "Photographs")"""
    import numpy as np
    from PIL import Image
    from scn import core, geo, out, photo, post, sprites
    mod = importlib.import_module('cards.' + a.id)
    x0, x1, y0, y1 = mod.VIEW
    if abs((x1 - x0) / (y1 - y0) - 1.6) > .003:
        sys.exit(f'VIEW must be 16 : 10; {x1 - x0:g} wide wants {(x1 - x0) / 1.6:g} high')
    W = 1280 if a.final else round(640 * a.d / 80) * 80
    den = W / (x1 - x0)
    if not a.rough:
        sprites.SHARP = min(24, max(4, math.ceil(1280 / (x1 - x0))))                 # always as in the final picture: drawn once, then kept
    if hasattr(mod, 'ROOM'):
        rid, _, mood = mod.ROOM.partition('@')
        K = load_room(rid, getattr(mod, 'STATE', None), getattr(mod, 'PROPS', True), mood or None)
        mod.dress(K)
    else:
        d = importlib.import_module('district.' + mod.DISTRICT)
        K = core.begin('card_' + a.id, getattr(mod, 'WIDTH', x1), getattr(mod, 'FOOT', 214.), None)
        K.data, K.dist, K.mod, K.mood = dict(width=K.W, props=[], district=mod.DISTRICT), d, mod, getattr(mod, 'MOOD', None)
        K.look = want(K, 'LOOK', {})
        light_of(K)(K)
        mod.build(K)
    look = dict(post.LOOK, **K.look)
    K.look = dict(K.look, ink_w=look['ink_w'] * .62, brush=look['brush'] * .6)       # seen closer than a room: finer lines and strokes
    K.look.update(getattr(mod, 'LOOK', {}))
    geo.show_props(K, True)
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False
    for q in K.anims:
        q['fn'](getattr(mod, 'FRAMES', {}).get(q['name'], 0))
    say(f'built {len(core.bpy.data.objects)} objects')
    with Slot():
        img, _ = shoot(K, mod.VIEW, den, a.spp)
    im = out.backdrop(getattr(mod, 'LAYERS', None) or want(K, 'LAYERS', []), x0, x1, y0, y1, den, (x0 + x1) / 2 - 320)
    im.alpha_composite(Image.fromarray(post.to8(img)))
    im = out.glows(im, K.glows, x0, y0, den)
    pic = photo.finish(np.asarray(im.convert('RGB'), np.float32) / 255, **getattr(mod, 'PRINT', {}))
    if a.final:
        f = os.path.join(core.GAME, 'assets', 'cards', a.id + '.webp')
        say(f, out.save(pic, f) // 1024, 'KB')
        if hasattr(mod, 'LIGHT'):
            out.save(photo.only_light(pic, mod.LIGHT, x0, y0, den), f[:-5] + '_light.webp')
    im = Image.fromarray(post.to8(pic))
    if a.guides:
        im = im.convert('RGBA')
        out.guides(im, x0, y0, den)
        im = im.convert('RGB')
    f = os.path.join(OUT, a.o or f'card_{a.id}.png')
    im.save(f)
    say(f, im.size)


def final_room(a):
    """everything the game needs for one room, or for one of its moods (a complete set of pictures in a folder of its own)"""
    from scn import core, geo, glints, listing, out, post
    den, spp = a.d if a.d != 1 else 3, a.spp        # 8 samples and the denoiser look the same as 16 (compared on a shop front)
    who = a.id + ('@' + a.mood if a.mood else '')
    folder = out.fresh_folder(os.path.join(core.CACHE, 'new', who))         # takes the place of the room's folder when all is done
    keep = os.path.join(core.CACHE, 'final')
    os.makedirs(keep, exist_ok=True)
    exr = lambda n: os.path.join(keep, f'{who}__{n}.exr')

    given = [tuple(float(v) for v in q.split(',')) for q in (a.redo or '').split() if q != 'auto']
    notes = {}                                                          # state -> (rectangles, separate pictures) to draw anew
    lst = lambda K: os.path.join(keep, f'{who}__set_{K.state or "base"}.json.gz')

    def look_up(K):
        """compares the set with the list that was written when it was last drawn, and writes the new list"""
        if a.post and not a.redo:
            return
        now = listing.of(K)
        if a.redo and 'auto' in a.redo.split():
            if K.state and not os.path.exists(lst(K)) and not os.path.exists(exr('state_' + K.state)):
                say(f'{K.state}: a new state, drawn as a whole')
                notes[K.state] = given, []
                done.append((lst(K), now))
                return
            if not os.path.exists(lst(K)):
                sys.exit(f'{who}: no list of the set as it was; write one with the older version of its files: make.py listing {who}')
            boxes, parts, lamps = listing.compare(listing.load(lst(K)), now)
            say(f'{K.state or "base"}: {len(boxes)} places changed {[tuple(round(v) for v in q) for q in boxes]}, separate pictures {parts}' + (f', {lamps} LAMPS CHANGED: better render the whole room' if lamps else ''))
            notes[K.state] = given + boxes, parts
        elif a.redo:
            notes[K.state] = given, []
        done.append((lst(K), now))
    done = []

    def mend(K, name, box):
        """draws what changed anew inside a kept render, wherever that shows it"""
        ch = None
        redo, parts = notes.get(K.state, ((), ()))
        own = name[len(K.state) + 1:] if K.state and name.startswith(K.state + '_') else name
        if own in parts:
            os.remove(exr(name))
            return
        if own.startswith(('prop', 'sp_')):                             # alone in their pictures, the set around them does not show
            return
        for x0, x1, y0, y1 in redo:
            b = snap((max(x0 - 6, box[0]), min(x1 + 6, box[1]), max(y0 - 6, box[2]), min(y1 + 6, box[3])), den)
            if b[1] - b[0] < 7 or b[3] - b[2] < 7:                       # not in this picture, or only its seam
                continue
            tmp = os.path.join(core.CACHE, f'redo_{os.getpid()}.exr')
            with Slot():
                core.camera(*b, den, spp)
                core.render(tmp)
            ch = ch or post.load(exr(name))
            off = post.lay(ch, post.load(tmp), round((b[0] - box[0]) * den), round((b[2] - box[2]) * den), 5 * den)
            os.remove(tmp)
            say(f'  {name}: {b} drawn anew, seam {off:.3f}' + ('  DOES NOT FIT: render the whole room' if off > .03 else ''))
        if ch:
            post.save(exr(name), ch)

    def kept(name, box):
        """is there a render of exactly this region? One from before the region changed is of no use any more"""
        if not os.path.exists(exr(name)):
            return False
        want_px = round((box[1] - box[0]) * den), round((box[3] - box[2]) * den)
        if post.size(exr(name)) == want_px:
            return True
        say(f'  {name}: the kept render has another size, drawn anew')
        os.remove(exr(name))
        return False

    def take(K, name, box, look=None):
        if a.redo and kept(name, box):
            mend(K, name, box)
        if a.post and kept(name, box):
            return post.process(post.passes(exr(name)), den, dict(K.look, **(look or {})), facade=120.), None
        with Slot():
            return shoot(K, box, den, spp, exr(name), look)

    K = load_room(a.id, mood=a.mood)
    look_up(K)
    masks = glints.masks(K)
    sx0, sx1 = span(K)
    box = (sx0, sx1, out.Y0, out.Y1)
    geo.show_props(K, False)
    img, p = take(K, 'base', box)
    p = p or post.passes(exr('base'))
    say('base done', img.shape)
    files, size = out.tiles(img, folder, 'base')
    light = want(K, 'LIGHTMAP', {})
    out.light_png(p, den, sx0, out.Y0, K.W, K.look, os.path.join(folder, 'light.png'), walk=K.data.get('walk', (218, 344)), **light)
    layers = [{k: v for k, v in L.items() if k not in ('look', 'painted', 'width', 'to', 'foot', 'fn')} for L in want(K, 'LAYERS', [])]
    layers.append(dict(name='base', files=files, parallax=1.0, x=sx0, y=out.Y0, density=den, repeat=False))

    def cut(full, b):
        return full[round((b[2] - out.Y0) * den):round((b[3] - out.Y0) * den), round((b[0] - sx0) * den):round((b[1] - sx0) * den)]

    def clamp(region, pad=0):
        b = snap((region[0] - pad, region[1] + pad, region[2] - pad, region[3] + pad), den)
        return max(b[0], sx0), min(b[1], sx1), max(b[2], out.Y0), min(b[3], out.Y1)

    PAD = 8         # units rendered around every patch: ink and bloom need neighbours, and light runs out there without an edge

    def patch(K2, name, region, full, look=None):
        """renders a region in its present condition; returns (dict(file, x, y) of what differs from `full`, the whole new picture)"""
        b = clamp(region, PAD)
        new, _ = take(K2, name, b, look)
        fade = [PAD * den if inside else 0 for inside in (b[0] > sx0, b[1] < sx1, b[2] > out.Y0, b[3] < out.Y1)]
        r = post.diff_patch(cut(full, b), new, den, fade=fade)
        if r is None:
            say('  nothing changes in', name)
            return None, None
        pic, (px, py, pw, ph), k = r
        f = name + '.webp'
        wide = {}
        if name.startswith('state_') and pw > out.TILE:                   # the picture of a whole street half: in pieces, like the base
            wide = dict(files=out.tiles(pic, folder, name)[0])
        else:
            out.save(pic, os.path.join(folder, f))
        after = full.copy()
        old = cut(after, b)
        old[:] = old * (1 - k[..., None]) + new * k[..., None]
        return dict(file=f, x=round(b[0] + px / den, 3), y=round(b[2] + py / den, 3), density=den, **wide), after

    made = {}               # name of the story state (None = the base) -> {name of the moving part: its entry in room.json}

    def moving(K, full, life, gate, skip=()):
        """lamps that fail, neon that blinks, things that move: small pictures over the base"""
        n = [0, 0, 0]
        mine = made.setdefault(K.state, {})
        pre = f'{K.state}_' if K.state else ''
        for q in K.flickers:
            if q['name'] in skip:
                continue
            q['off']()
            r, _ = patch(K, pre + 'off_' + q['name'], q['region'], full)
            q['on']()
            if r:
                life.append(dict(type='flicker', name=q['name'], pattern=q['pattern'], **r, **q['more'], **gate))
                mine[q['name']] = life[-1]
                n[0] += 1
        for q in K.anims:
            if q['name'] in skip:
                continue
            cells, b = [], clamp(q['region'], 4)
            for i in range(q['frames']):
                q['fn'](i)
                pic, _ = take(K, f'{pre}an_{q["name"]}_{i}', b)
                cells.append(pic)
            q['fn'](-1 if q['extra'] else 0)
            life.append(dict(type='anim', **out.atlas(cells, cut(full, b), den, os.path.join(folder, f'{pre}an_{q["name"]}.webp'), b, extra=q['extra']), fps=q['fps'], **{**(dict(name=q['name']) if 'acts' in q['more'] else {}), **gate, **q['more']}))
            mine[q['name']] = life[-1]
            n[1] += 1
        for q in K.sprites:
            if q['name'] in skip:
                continue
            undo = geo.only(q['objects'])
            b = snap(geo.bounds(q['objects'], pad=2), den)
            pic, _ = take(K, pre + 'sp_' + q['name'], b)
            undo()
            f = out.sprite(pic, folder, f'{pre}sp_{q["name"]}')
            life.append(dict(type=q['type'], file=f, x=round(q['x'], 2), y=round(q['y'], 2), pivot=[round((q['x'] - b[0]) * den, 1), round((q['y'] - b[2]) * den, 1)], density=den, **out.pieces(pic), **{**(dict(name=q['name']) if q['type'] == 'still' else {}), **q['more'], **gate}))
            mine[q['name']] = life[-1]
            n[2] += 1
        say('%d flickers, %d animations, %d moving sprites' % tuple(n))

    # ---- props lit by this room
    props = {}
    for i, q in sorted(K.props.items()):
        if q.get('shared'):
            continue
        undo = geo.only_prop(K, i)
        b = snap(geo.bounds(q['objects'], pad=2), den)
        pic, _ = take(K, f'prop{i}', b)
        undo()
        f = f'prop_{i}.webp'
        size += out.save(pic, os.path.join(folder, f))
        props[str(i)] = dict(file=f, x=round(b[0] - q['x'], 3), y=round(b[2] - q['y'], 3), density=den)
    say(len(props), 'props')
    # ---- foreground pieces, drawn in front of the fight
    fg = []
    for q in K.fg:
        undo = geo.only(q['objects'])
        b = snap(geo.bounds(q['objects'], pad=2), 2)
        with Slot():
            pic, _ = shoot(K, b, 2, spp, None, dict(exposure=K.look.get('exposure', 1.) * q.get('dark', .55), bloom=.2))
        undo()
        if q.get('soft'):
            pic = post.soft(pic, q['soft'] * 2)
        f = f'fg_{q["name"]}.webp'
        size += out.save(pic, os.path.join(folder, f))
        cx = (b[0] + b[1]) / 2
        for x, y in q['at']:
            e = dict(file=f, x=round(x + cx - q['ox'], 2), y=out.front_y(round(y + b[3] - q['oy'], 2), pic, 2), parallax=q['parallax'], fade=q['fade'], density=2)
            e.update(q['gate'])
            fg.append(e)
    say(len(fg), 'foreground pieces')
    life = list(K.life)
    moving(K, img, life, {})
    named = {q['name'] for q in K.flickers + K.anims + K.sprites}
    # ---- story states: requires / unless as in rooms.json; over = name of the state this one is painted on top of
    from scn import records
    plain = records.lists(K)
    meta0 = dict(glows=list(K.glows), ambient=list(K.ambient), reflect=list(K.reflect), life=life)
    states, fulls = {n: st for n, st in want(K, 'STATES', {}).items() if a.mood in st.get('moods', (a.mood,))}, {}
    for name, st in states.items():
        K2 = load_room(a.id, name, mood=a.mood)
        look_up(K2)
        masks.update(glints.masks(K2, K))
        geo.show_props(K2, False)
        over = st.get('over')
        r, full = patch(K2, 'state_' + name, st['region'], fulls.get(over, img))
        if r is None:
            continue
        fulls[name] = full
        gate = {k: st[k] for k in ('requires', 'unless', 'entry') if k in st}
        layers.append(dict(name=name, files=r.get('files') or [r['file']], parallax=1.0, x=r['x'], y=r['y'], density=den, repeat=False, **gate))
        records.add_state(meta0, plain, K2, st, states)
        # moving parts of the picture underneath stop where this state looks different, and those it redraws itself take over
        here = {q['name'] for q in K2.flickers + K2.anims + K2.sprites}
        if 'requires' in gate:
            gone = [e for part, e in made.get(None, {}).items() if part not in here] + (list(made.get(over, {}).values()) if over else [])
            for e in gone:
                e['unless'] = records.either(e.get('unless'), gate['requires'])
                e.update(entry=True) if st.get('entry') else None
        moving(K2, full, life, gate, named)
        say('state', name)
    records.write(meta0)
    glints.save(masks, folder)
    life = meta0['life']
    base_meta = {k: v for k, v in meta0.items() if k != 'life'}
    meta = dict(room=a.id, width=int(K.W), art=3, density=den, layers=out.stack(layers, folder), fg=fg, lightmap=dict(file='light.png', cell=8))
    meta.update(want(K, 'META', {}))
    meta.update(base_meta, props=props, life=life)
    moods = [dict(name=n, **{k: m[k] for k in ('requires', 'unless') if k in m}) for n, m in getattr(K.mod, 'MOODS', {}).items()]
    if moods and not a.mood:
        meta['moods'] = moods
    from scn import relight
    relight.run(folder, meta, say)
    out.dump(os.path.join(folder, 'room.json'), meta)
    total = sum(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder) if f.endswith(('.webp', '.png')))
    out.swap_room(folder, os.path.join(out.BG, a.id, a.mood or ''), keep=getattr(K.mod, 'KEEP', ()))
    main = os.path.join(out.BG, a.id, 'room.json')
    if a.mood and os.path.exists(main):                     # the main picture knows the list of the others
        with open(main) as fh:
            old = json.load(fh)
        if old.get('art') == 3 and old.get('moods') != moods:
            out.dump(main, dict(old, moods=moods))
    for f, pieces in done:
        listing.save(f, pieces)
    say(f'{who}: written, {total / 1024:.0f} KB')


def cmd_records(a):
    """lamps, smoke, mirrors on the ground and small life of finished rooms, worked out anew from their files (scn/records.py). Nothing is drawn;
    `--final` writes room.json and where the glints of the water may show (scn/glints.py). All rooms without a name"""
    from scn import glints, out, records
    for who in a.names or sorted(os.listdir(out.BG)):
        rid, _, mood = who.partition('@')
        if _meta(os.path.join(out.BG, rid)).get('art') != 3:
            continue
        mod = importlib.import_module('rooms.' + rid)
        for m in [mood] if mood else [None] + list(getattr(mod, 'MOODS', {})):
            folder = os.path.join(out.BG, rid, m or '')
            meta = _meta(folder)
            if not meta:
                continue
            K = load_room(rid, mood=m)
            masks = glints.masks(K)
            states = {n: st for n, st in want(K, 'STATES', {}).items() if m in st.get('moods', (m,))}
            drawn = {l.get('name') for l in meta['layers']}
            plain, new = records.lists(K), records.lists(K)
            for n, st in states.items():
                if n in drawn:
                    K2 = load_room(rid, n, mood=m)
                    masks.update(glints.masks(K2, K))
                    records.add_state(new, plain, K2, st, states)
            records.write(new)
            made = [e for e in meta['life'] if records.painted(e)]                      # pictures of moving parts: only a render makes them
            new['life'] = [e for e in new['life'] if not records.painted(e)] + made
            odd = []
            for key in records.KEYS:
                was, now = [records.whole(e) for e in meta.get(key, [])], [records.whole(e) for e in new[key]]
                gone, more = list(was), []
                for e in now:
                    gone.remove(e) if e in gone else more.append(e)
                odd += [f'   {key} - {e}' for e in gone] + [f'   {key} + {e}' for e in more]
                if gone or more:
                    meta[key] = new[key]
            say(rid + ('@' + m if m else ''), f'{len(odd)} lines differ' if odd else 'as it should be')
            print(*odd, sep='\n') if odd else None
            if a.final:
                glints.save(masks, folder)
                out.dump(os.path.join(folder, 'room.json'), meta) if odd else None


def cmd_listing(a):
    """writes down what stands where in finished rooms (scn/listing.py), for `room <id> --redo auto` after a change. `room --final` does it by itself"""
    from scn import core, listing
    for who in a.names:
        rid, _, mood = who.partition('@')
        mod = importlib.import_module('rooms.' + rid)
        for m in [mood] if mood else [None] + list(getattr(mod, 'MOODS', {})):
            K = load_room(rid, mood=m)
            name = rid + ('@' + m if m else '')
            states = [None] + [n for n, st in want(K, 'STATES', {}).items() if m in st.get('moods', (m,))]
            for s in states:
                K = load_room(rid, s, mood=m) if s else K
                pieces = listing.of(K)
                listing.save(os.path.join(core.CACHE, 'final', f'{name}__set_{s or "base"}.json.gz'), pieces)
                say(name, s or 'base', sum(map(len, pieces.values())), 'pieces')


def cmd_relight(a):
    """lamps that fail, painted over something the story has changed since: kept as dimming that runs out softly (see scn/relight.py). Without
    --final it only lists them. `room --final` and `--redo` do it by themselves"""
    from scn import out, relight
    for who in a.names or sorted(os.listdir(out.BG)):
        rid, _, mood = who.partition('@')
        for sub in [mood] if mood else [''] + [m['name'] for m in _meta(os.path.join(out.BG, rid)).get('moods', [])]:
            folder = os.path.join(out.BG, rid, sub)
            meta = _meta(folder)
            if meta.get('art') != 3:
                continue
            if a.final:
                if relight.run(folder, meta, lambda s: say(rid + ('@' + sub if sub else '') + s)):
                    out.dump(os.path.join(folder, 'room.json'), meta)
            else:
                for e, over, _, g in relight.ghosts(folder, meta):
                    say(f"{rid + ('@' + sub if sub else ''):20s} {e.get('name', e['file']):14s} over {', '.join(n for n, _ in over)}  {g:.0f} u2")
                for e, _, edge, fades in relight.boxes(folder, meta):
                    say(f"{rid + ('@' + sub if sub else ''):20s} {e.get('name', e['file']):14s} ends in a box, {edge:.0f} grey levels; ought to run out over {' '.join('%.0f' % q for q in fades)}")


def _meta(folder):
    f = os.path.join(folder, 'room.json')
    if not os.path.exists(f):
        return {}
    with open(f) as fh:
        return json.load(fh)


def cmd_api(a):
    """prints every function a room file can use, with its arguments and what it does"""
    import ast
    mods = a.modules or ['scn.core', 'scn.geo', 'scn.shade', 'scn.rig', 'scn.skypaint', 'kit.arch', 'kit.street', 'kit.props', 'kit.skyline', 'kit.art2d'] + sorted(
        'kit.' + f[:-3] for f in os.listdir(os.path.join(HERE, 'kit')) if f.endswith('.py') and f[:-3] not in ('arch', 'street', 'props', 'skyline', 'art2d', '__init__', 'swatches'))
    for m in mods:
        src = open(os.path.join(HERE, *m.split('.')) + '.py').read()
        tree = ast.parse(src)
        print(f'\n==== {m}: {(ast.get_docstring(tree) or "").strip()}')

        def show(f, ind):
            if f.name.startswith('_') and f.name != '__init__':
                return
            args = ast.unparse(f.args)
            doc = ' '.join((ast.get_docstring(f) or '').split())
            print(f'{ind}{f.name}({args})' + (f'  -- {doc}' if doc else ''))
        for n in tree.body:
            if isinstance(n, ast.FunctionDef):
                show(n, '')
            elif isinstance(n, ast.ClassDef):
                doc = ' '.join((ast.get_docstring(n) or '').split())
                print(f'class {n.name}' + (f'  -- {doc}' if doc else ''))
                for q in n.body:
                    if isinstance(q, ast.FunctionDef):
                        show(q, '    .')
            elif isinstance(n, ast.Assign) and n.lineno and all(isinstance(t, ast.Name) and t.id.isupper() for t in n.targets):
                v = ast.unparse(n.value)
                print(f'{", ".join(t.id for t in n.targets)} = {v if len(v) < 160 else v[:157] + "..."}')


def cmd_lint(a):
    """names that do not exist anywhere, found without rendering"""
    import builtins
    import symtable
    bad = 0
    for m in a.modules:
        src = open(os.path.join(HERE, *m.split('.')) + '.py').read()
        names = set(vars(importlib.import_module(m))) | set(dir(builtins))
        todo = [symtable.symtable(src, m, 'exec')]
        while todo:
            t = todo.pop()
            todo += t.get_children()
            for q in t.get_symbols():
                if q.is_referenced() and q.is_global() and not q.is_assigned() and q.get_name() not in names:      # (assigned: the i of a list at the top of a file)
                    print(f'{m}: {q.get_name()} is unknown (in {t.get_name()}, line {t.get_lineno()})')
                    bad += 1
    say('clean' if not bad else f'{bad} unknown names')
    sys.exit(1 if bad else 0)


def cmd_clouds(a):
    """white clouds that drift over every sky; a room tints them (room.json "clouds": tint)"""
    import numpy as np
    from PIL import Image
    from scn import out, post
    from scn.skypaint import Sky
    folder = os.path.join(out.GAME, 'assets', 'bg2', '_life') if a.final else os.path.join(HERE, 'out')
    shapes = [('a', 250, 58, 3), ('b', 190, 40, 7), ('c', 120, 26, 11), ('d', 300, 46, 19), ('e', 160, 52, 23), ('f', 90, 18, 31)]
    for name, w, h, seed in shapes:
        W, y1, den = w * 1.5 + 60, h * 1.35 + 16, 2
        pics = []
        for bg in ('#000000', '#ffffff'):               # the same cloud on black and on white: the difference is its transparency
            c = Sky(W, 0, y1, den, seed)
            c.a[:] = post.rgbf(bg)
            c.cloud(W / 2, h * 1.2 + 6, w, h, '#ffffff', '#b7b2cc', rim='#ffffff', deep='#8f8ab0', alpha=1.)
            pics.append(c.a.copy())
        al = np.clip(1 - (pics[1] - pics[0]).mean(-1), 0, 1)
        rgb = np.where(al[..., None] > .004, pics[0] / np.maximum(al[..., None], .004), 1.)
        im = np.concatenate([np.clip(rgb, 0, 1), al[..., None]], -1)
        ys, xs = np.where(al > .01)
        im = im[max(ys.min() - 1, 0):ys.max() + 2, max(xs.min() - 1, 0):xs.max() + 2]
        if a.final:
            out.save(im, os.path.join(folder, f'cloud2_{name}.webp'))
        else:
            Image.fromarray((im * 255 + .5).astype('uint8')).save(os.path.join(folder, f'cloud2_{name}.png'))
        say(name, im.shape)


def cmd_life(a):
    """animals, cars and trains the game moves about (kit/life.py): frames side by side in _life/<name>.webp, density 3.
    LIFE = {name: dict(fn=f(K, i), cell=(x0, x1, y0, y1), frames=n)}; the thing stands at x 0 with its feet or wheels on y 214 and
    looks to the right"""
    import numpy as np
    from PIL import Image
    from kit import life as kl
    from scn import core, out, post, rig
    base = importlib.import_module('district.old_quarter')
    for name, e in kl.LIFE.items():
        if a.names and name not in a.names:
            continue
        den, spp, cells = (3, max(a.spp, 16), []) if a.final else (a.d, a.spp, [])
        for i in range(e.get('frames', 1)):
            K = core.begin('life ' + name, 640, 214.)
            K.look = dict(base.LOOK, **e.get('look', {}))
            rig.sky('#8a92c0', '#d8bcb0', '#6c6070', 1.7)               # soft, slightly warm: every district can tint it
            rig.sun((1.25, .92, -1.), 5., '#ffd2a0', 6.)
            e['fn'](K, i)
            with Slot():
                img, _ = shoot(K, e['cell'], den, spp)
            cells.append(img)
        sheet = np.concatenate(cells, 1)
        if a.final:
            size = out.save(sheet, os.path.join(out.BG, '_life', name + '.webp'))
            say(name, sheet.shape, f'{size / 1024:.0f} KB')
        im = Image.new('RGBA', (sheet.shape[1], sheet.shape[0]), (112, 100, 140, 255))
        im.alpha_composite(Image.fromarray(post.to8(sheet)))
        im.convert('RGB').save(os.path.join(OUT, f'life_{name}.png'))
        say(os.path.join(OUT, f'life_{name}.png'), im.size)


def cmd_thing(a):
    """single things that a scene of the game moves about, puts down or takes away: things/<group>.py holds
    THINGS = {name: dict(fn=f(K, i), room='up_incline' or 'bw_midway@open', cell=(x0, x1, y0, y1), u=, y=, frames=1, den=3, look={})}.
    fn builds the thing with its foot at K.u, K.y (screen units, D(K.y) is its depth) in the light of that room, where nothing else stands;
    cell is the picture's frame, measured from the foot (up is negative). The preview lays it over out/<room>_full.png if there is one.
    --final writes game/assets/bg2/_things/<name>.webp and its line in things.json; the game draws it with SpriteLib.draw_thing()"""
    import numpy as np
    from PIL import Image
    from scn import out, post
    mod = importlib.import_module('things.' + a.id)
    folder, shots = os.path.join(out.BG, '_things'), []
    for name, e in mod.THINGS.items():
        if a.names and name not in a.names:
            continue
        den, spp = (e.get('den', 3), max(a.spp, 12)) if a.final else (a.d, a.spp)
        rid, _, mood = e['room'].partition('@')
        cells, c = [], e['cell']
        for i in range(e.get('frames', 1)):
            K = stage_of(rid, None, mood or None)
            K.look = dict(K.look, **e.get('look', {}))
            K.u, K.y = e.get('u', K.W / 2), e.get('y', 250.)
            e['fn'](K, i)
            box = snap((K.u + c[0], K.u + c[1], K.y + c[2], K.y + c[3]), den)
            with Slot():
                cells.append(shoot(K, box, den, spp)[0])
        seen = np.max([q[..., 3] for q in cells], 0) > .01
        if not seen.any():
            sys.exit(f'{name}: nothing to be seen; is it inside its cell?')
        ys, xs = np.where(seen)
        if (min(xs.min(), ys.min()) < 1 or xs.max() > seen.shape[1] - 2 or ys.max() > seen.shape[0] - 2) and not e.get('cut'):
            say(f'{name}: touches the edge of its cell, give it more room')
        x0, x1, y0, y1 = max(xs.min() - 1, 0), min(xs.max() + 2, seen.shape[1]), max(ys.min() - 1, 0), min(ys.max() + 2, seen.shape[0])
        cells = [q[y0:y1, x0:x1] for q in cells]
        ox, oy = (K.u - box[0]) * den - x0, (K.y - box[2]) * den - y0
        if a.final:
            os.makedirs(folder, exist_ok=True)
            size = out.save(np.concatenate(cells, 1), os.path.join(folder, name + '.webp'))
            with open(os.path.join(folder, 'things.json'), 'a+') as fh:              # several of us may be at it
                fcntl.flock(fh, fcntl.LOCK_EX)
                fh.seek(0)
                every = json.loads(fh.read() or '{}')
                every[name] = dict(w=int(x1 - x0), h=int(y1 - y0), ox=round(float(ox), 2), oy=round(float(oy), 2), den=den, frames=len(cells))
                fh.seek(0)
                fh.truncate()
                fh.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(every[k])}' for k in sorted(every)) + '\n}\n')
            say(name, cells[0].shape, len(cells), 'frames', f'{size / 1024:.0f} KB')
        full = os.path.join(HERE, 'out', e['room'] + '_full.png')
        w, h, pad = x1 - x0, y1 - y0, round(40 * den)
        for q in cells[:8]:
            im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (112, 100, 140, 255))
            if os.path.exists(full):
                bg = Image.open(full).convert('RGBA')
                k = bg.height / (out.Y1 - out.Y0)
                gx, gy = (K.u - (ox + pad) / den + (bg.width / k - K.W) / 2) * k, (K.y - (oy + pad) / den - out.Y0) * k
                im.alpha_composite(bg.transform(im.size, Image.AFFINE, (k / den, 0, gx, 0, k / den, gy), Image.BILINEAR))
            im.alpha_composite(Image.fromarray(post.to8(q)), (pad, pad))
            shots.append(im.convert('RGB'))
    rows, x = [[]], 0
    for im in shots:                                                    # as many beside each other as fit into 1600 pixels
        if x and x + im.width > 1600:
            rows.append([])
            x = 0
        rows[-1].append(im)
        x += im.width + 6
    sheet = Image.new('RGB', (max(sum(q.width + 6 for q in r) for r in rows), sum(max(q.height for q in r) + 6 for r in rows)))
    y = 0
    for r in rows:
        x = 0
        for q in r:
            sheet.paste(q, (x, y))
            x += q.width + 6
        y += max(q.height for q in r) + 6
    f = os.path.join(OUT, a.o or f'thing_{a.id}.png')
    sheet.save(f)
    say(f, sheet.size)


def cmd_layer(a):
    from PIL import Image
    from scn import core, out, post
    dist = importlib.import_module('district.' + a.id)
    sets = [(None, dist.LAYERS)] + [(m, d['LAYERS']) for m, d in getattr(dist, 'MOODS', {}).items() if 'LAYERS' in d]
    every = {}                                               # function name -> (mood, layer, all layers of that mood)
    for m, lays in sets:
        for L in lays:
            every.setdefault(L.get('fn', L['name']), (m, L, lays))
    names = list(every) if a.name == 'all' else [a.name]
    for n in names:
        mood, L, lays = every[n]
        den = L.get('density', 2) if a.final else a.d
        W = L['width']
        y0 = L.get('y', out.Y0)
        y1 = L.get('to', out.Y1)
        fn = getattr(dist, n)
        if L.get('painted'):
            img = fn(W, y0, y1, den)
        else:
            K = core.begin(f'{a.id}_{n}', W, L.get('foot', 214.))
            K.mood = mood
            K.look = {**getattr(dist, 'LOOK', {}), **getattr(dist, 'MOODS', {}).get(mood, {}).get('LOOK', {}), **L.get('look', {})}
            fn(K)
            with Slot():
                img, _ = shoot(K, (0, W, y0, y1), den, a.spp if not a.final else max(a.spp, 16))
        if a.final:
            size = out.save(img, os.path.join(out.BG, '_district', os.path.basename(L['file'])))
            say(n, img.shape, f'{size / 1024:.0f} KB')
        else:
            os.makedirs(out.DRAFTS, exist_ok=True)
            Image.fromarray(post.to8(img)).save(os.path.join(out.DRAFTS, os.path.splitext(os.path.basename(L['file']))[0] + '.png'))
        f = os.path.join(OUT, f'{a.id}_{n}.png')
        bg = out.backdrop([M for M in lays if M.get('parallax', 0) < L.get('parallax', 0)], 0, W, y0, y1, den)
        bg.alpha_composite(Image.fromarray(post.to8(img)))
        bg.convert('RGB').save(f)
        say(f)


def cmd_props(a):
    from kit import props as kp
    kp.make(a, OUT, say, shoot, Slot)


def cmd_sheet(a):
    """contact sheets of a kit module: every function sheet_<name>(K). Optional attributes: fn.size = (width, y0, y1), fn.foot = 196.
    (inside rooms), fn.district = 'canal_market', fn.light = f(K), fn.look = dict(...)"""
    from PIL import Image
    from scn import core, out, post
    mod = importlib.import_module(a.id)
    fns = [n for n in dir(mod) if n.startswith('sheet_') and (not a.names or n[6:] in a.names)]
    for n in fns:
        fn = getattr(mod, n)
        W, y0, y1 = getattr(fn, 'size', (640, out.Y0, 360))
        K = core.begin(n, W, getattr(fn, 'foot', 214.))
        d = importlib.import_module('district.' + (a.district or getattr(fn, 'district', 'old_quarter')))
        K.look = dict(getattr(d, 'LOOK', {}), **getattr(fn, 'look', {}))
        K.dist, K.data, K.mod = d, dict(width=W, props=[]), mod
        (getattr(fn, 'light', None) or d.light)(K)
        fn(K)
        x0, x1 = a.view or (0, W)
        with Slot():
            img, _ = shoot(K, (x0, x1, y0, y1), a.d, a.spp)
        im = Image.new('RGBA', (img.shape[1], img.shape[0]), (112, 100, 140, 255))
        im.alpha_composite(Image.fromarray(post.to8(img)))
        if a.guides:
            out.guides(im, x0, y0, a.d)
        f = os.path.join(OUT, f'{a.id.replace(".", "_")}_{n[6:]}.png')
        im.convert('RGB').save(f)
        say(f, im.size)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p):
        p.add_argument('--d', type=float, default=1, help='texels per unit (1 quick, 2 clear, 3 final)')
        p.add_argument('--spp', type=int, default=8, help='samples per texel')
        p.add_argument('--final', action='store_true')
        p.add_argument('--guides', action='store_true')
        p.add_argument('--view', type=float, nargs=2)
        p.add_argument('-o')
    p = sub.add_parser('room')
    p.add_argument('--looks', help='several close-ups in one go: "x0,x1,y0,y1 x0,x1,y0,y1"')
    p.add_argument('id')
    p.add_argument('--state')
    p.add_argument('--y', type=float, nargs=2)
    p.add_argument('--post', action='store_true')
    p.add_argument('--redo', help='a finished room again, but only what changed is drawn anew: auto = finds it by itself, or rectangles "x0,x1,y0,y1 .."')
    p.add_argument('--raw', action='store_true', help='base only, without the props')
    p.add_argument('--noprops', action='store_true')
    p.add_argument('--front', action='store_true', help='also shows the foreground pieces (K.front)')
    p.add_argument('--parts', help='with --final: only these moving or foreground parts of a finished room, by name: barge_cab,rail')
    p.add_argument('--nopeople', action='store_true')
    common(p)
    p = sub.add_parser('card')
    p.add_argument('id')
    p.add_argument('--rough', action='store_true', help='people as in the sheets of the game: quicker, for the first tries')
    common(p)
    p = sub.add_parser('thing')
    p.add_argument('id')
    p.add_argument('names', nargs='*')
    common(p)
    p = sub.add_parser('layer')
    p.add_argument('id')
    p.add_argument('name')
    common(p)
    p = sub.add_parser('props')
    p.add_argument('names', nargs='*')
    common(p)
    p = sub.add_parser('api')
    p.add_argument('modules', nargs='*')
    p = sub.add_parser('relight')
    p.add_argument('names', nargs='*')
    p.add_argument('--final', action='store_true')
    p = sub.add_parser('records')
    p.add_argument('names', nargs='*')
    p.add_argument('--final', action='store_true')
    p = sub.add_parser('listing')
    p.add_argument('names', nargs='+')
    p = sub.add_parser('lint')
    p.add_argument('modules', nargs='+')
    p = sub.add_parser('clouds')
    p.add_argument('--final', action='store_true')
    p = sub.add_parser('life')
    p.add_argument('names', nargs='*')
    common(p)
    p = sub.add_parser('sheet')
    p.add_argument('id')
    p.add_argument('names', nargs='*')
    p.add_argument('--district')
    common(p)
    a = ap.parse_args()
    if getattr(a, 'd', None) is not None and a.d == int(a.d):
        a.d = int(a.d)
    globals()['cmd_' + a.cmd](a)


if __name__ == '__main__':
    main()
