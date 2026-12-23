"""Backstreet Oath scenery: units, camera, render set-up and the room record.

World space is metres: X to the right, Y into the screen, Z up. The facade plane is Y = 0 and its foot (Z = 0) is the
screen line `foot` (214 for streets, 196 for interiors). The camera is orthographic, pitched down 18 degrees, at 28
screen units per metre, so a 48 unit character is 1.8 m tall and one storey is about 3.2 m.

Everything a room file writes is in SCREEN UNITS where that is natural (x along the street, y down the screen) and in
METRES for depth and size of things. Conversions: X(u), Z(y, d), D(y), and back: U(x), SY(z, d).
"""
import math
import os
import random

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
GAME = os.path.join(REPO, 'game')
CACHE = os.environ.get('SCENERY_CACHE', os.path.join(HERE, '.cache'))
os.makedirs(CACHE, exist_ok=True)

S = 28.0                      # screen units per metre
PITCH = 18.0
TH = math.radians(PITCH)
CT, ST = math.cos(TH), math.sin(TH)
TT = math.tan(TH)


class _Proj:
    foot = 214.0


P = _Proj()


def X(u):
    """screen x (units) -> metres"""
    return u / S


def U(x):
    return x * S


def Z(y, d=0.0):
    """height in metres of a point that shows at screen y and stands `d` metres behind the facade plane"""
    return ((P.foot - y) / S - d * ST) / CT


def SY(z, d=0.0):
    """screen y of a point z metres up and d metres behind the facade plane"""
    return P.foot - S * (z * CT + d * ST)


def D(y, z=0.0):
    """depth (Y in metres, negative = towards the viewer) of a ground point that shows at screen y"""
    return ((P.foot - y) / S - z * CT) / ST


def lin(c):
    """'#rrggbb' or (r, g, b) in sRGB -> linear"""
    if isinstance(c, str):
        c = c.lstrip('#')
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c[:3])


def hexmix(a, b, t):
    t = min(1., max(0., t))
    pa = [int(a.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    pb = [int(b.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


def shade(c, k):
    """k < 0 darkens towards ink, k > 0 lightens towards cream"""
    return hexmix(c, '#1a1220', -k) if k < 0 else hexmix(c, '#fff4e0', k)


# ---------------------------------------------------------------------------------------------- the current room
class Set:
    """What a room file fills in: geometry goes straight into Blender, everything else is recorded here."""

    def __init__(s, room, width, foot=214.0, state=None, seed=None):
        s.room, s.W, s.foot, s.state = room, float(width), float(foot), state
        s.rng = random.Random(seed if seed is not None else sum(ord(c) * (i + 7) for i, c in enumerate(room)))
        s.glows, s.life, s.ambient, s.reflect, s.fg = [], [], [], [], []
        s.anims, s.sprites, s.flickers = [], [], []
        s.look = {}
        s.mood = None         # name of one of the room's other complete pictures (MOODS), None = the main one
        s.asleep = False      # after midnight: the kits put out shops and most bulbs, rope tarpaulins over the stalls and send everybody home
        s.awake = ()          # the windows (their x) where somebody is up all the same
        s.props = {}          # index in rooms.json -> dict(objects, x, y, shared)
        s.collect = None      # list that receives every new object while set (see grab)

    # ---- engine records (all in screen units)
    def glow(s, x, y, r, color, energy=0.2, flicker='none', rim=None, **k):
        g = dict(x=round(x, 1), y=round(y, 1), r=round(r, 1), color=color, energy=round(energy, 3), flicker=flicker)
        if rim is not None:
            g['rim'] = rim
        g.update(k)
        s.glows.append(g)

    def add_life(s, type_, **k):
        s.life.append(dict(type=type_, **k))

    def add_ambient(s, type_, x, y, **k):
        s.ambient.append(dict(type=type_, x=round(x, 1), y=round(y, 1), **k))

    def puddle(s, x, y, w, h, alpha=.22):
        """people are mirrored faintly inside this rectangle (paint something wet or shiny there)"""
        s.reflect.append(dict(rect=[round(x, 1), round(y, 1), round(w, 1), round(h, 1)], alpha=alpha))

    # ---- parts that are rendered on their own
    def front(s, name, at, objects, parallax=1.2, fade=True, dark=.5, soft=0., **gate):
        """foreground piece in front of the fight, built where it stands: at = [(x, y), ...] in units, the first one is
        where `objects` were built. dark = exposure factor, soft = blur in units. Not part of the base picture."""
        for o in objects:
            o.hide_render = True
        s.fg.append(dict(name=name, at=at, ox=at[0][0], oy=at[0][1], objects=objects, parallax=parallax, fade=fade, dark=dark, soft=soft, gate=gate))

    def flicker(s, name, region, objects, pattern='buzz', **more):
        """`objects` (from grab) hold lamps and glowing materials that sometimes go out inside region (x0, x1, y0, y1).
        pattern: buzz (failing neon), blink (period, duty, phase), chase (n steps), slow (a room that switches its light)"""
        from . import geo
        off, on = geo.switch(objects)
        s.flickers.append(dict(name=name, region=region, off=off, on=on, pattern=pattern, more=more))

    def anim(s, name, region, frames, fps, fn, extra=False, **more):
        """fn(i) poses the scene for frame i (0 = the pose in the base picture); region is rendered once per frame.
        more: mode='loop'|'pingpong', wait=[a, b] seconds between runs, runs=1 (how often it plays before it rests), sync=False.
        extra: not part of the base picture (fn(-1) hides it), so requires / unless can make it come and go"""
        s.anims.append(dict(name=name, region=region, frames=frames, fps=fps, fn=fn, extra=extra, more=more))
        fn(-1 if extra else 0)

    def sprite(s, name, type_, x, y, objects, **more):
        """a separate moving picture hung at (x, y): type sway (amp, speed), spin (speed, squash), drift (to, speed, wait, bob)"""
        for o in objects:
            o.hide_render = True
        s.sprites.append(dict(name=name, type=type_, x=x, y=y, objects=objects, more=more))


K = None        # current Set


def cur():
    return K


def begin(room, width, foot=214.0, state=None, seed=None):
    """empties Blender and opens a new room record"""
    global K
    bpy.ops.wm.read_factory_settings(use_empty=True)
    P.foot = float(foot)
    K = Set(room, width, foot, state, seed)
    from . import shade as _sh, geo as _g
    _sh.reset_cache()
    _g.reset_ids()
    return K


# ---------------------------------------------------------------------------------------------- camera and render
def camera(x0, x1, y0, y1, density, samples=12, threads=0, passes=True):
    """frames screen units x0..x1, y0..y1. The same room always projects to the same pixels for a given density."""
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .02
    c.adaptive_min_samples = min(samples, 8)
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_prefilter = 'ACCURATE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 5, 2, 2, 3
    c.transparent_max_bounces = 24
    c.sample_clamp_indirect, c.sample_clamp_direct = 3.0, 0
    c.caustics_reflective = c.caustics_refractive = False
    c.use_light_tree = True
    c.seed = 7
    r.film_transparent = True
    r.use_persistent_data = False
    if threads:
        r.threads_mode, r.threads = 'FIXED', threads
    else:
        r.threads_mode = 'AUTO'
    w, h = x1 - x0, y1 - y0
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(w * density), round(h * density), 100
    cam = sc.camera.data if sc.camera else bpy.data.cameras.new('cam')
    ob = sc.camera or bpy.data.objects.new('cam', cam)
    if not sc.camera:
        sc.collection.objects.link(ob)
        sc.camera = ob
    cam.type, cam.ortho_scale, cam.clip_start, cam.clip_end = 'ORTHO', max(w, h) / S, .1, 600
    up, fw = Vector((0, ST, CT)), Vector((0, CT, -ST))
    ob.location = Vector(((x0 + x1) / 2 / S, 0, 0)) + up * ((P.foot - (y0 + y1) / 2) / S) - fw * 120
    ob.rotation_euler = (math.radians(90) - TH, 0, 0)
    vl = sc.view_layers[0]
    if passes:
        vl.use_pass_normal = vl.use_pass_z = vl.use_pass_object_index = True
        vl.use_pass_diffuse_color = vl.use_pass_emit = True
    return sc


def lightgroup(name):
    """a named light group; its light can be taken out of the finished picture (flicker, power cuts)"""
    vl = bpy.context.scene.view_layers[0]
    for g in vl.lightgroups:
        if g.name == name:
            return name
    g = vl.lightgroups.add()
    g.name = name
    return name


def render(path):
    sc = bpy.context.scene
    f = sc.render.image_settings
    if hasattr(f, 'media_type'):
        f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format, f.color_depth, f.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'ZIPS'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path
