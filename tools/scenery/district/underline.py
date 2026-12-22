"""Underline: no hour. A low green dark under the city with one wide soft light from the front, so that people on the floor read everywhere;
tubes, bulbs and fires of the room make the islands in it. No sky, no clouds, nothing behind the wall."""
from scn import core, geo, rig
from scn.all import *

SUN = (.05, .80, -1.)                                         # stands for the front light: rooms that ask for a direction get one
LOOK = dict(exposure=1.12, white=5.5, sat=1.04, contrast=1.11, lift='#080f10', gain='#fff4ec',
            shadow_tint='#28505a', light_tint='#ffcc98', tint=.10, bloom=.52, bloom_at=1.15, ink='#0a1114')
META = dict(rim=dict(color='#ffd8a0', dir=[.15, .9], strength=.34), cast_shadow=dict(dir=[0, .3], alpha=.14),
            grade=dict(lift='#060c0b', gain='#fff9ee', saturation=.96, contrast=1.05, vignette=.30))
LIGHTMAP = dict(level=.80, tint=(1.0, 1.0, .98))
LAYERS = []


def pick(*names):
    """there is nothing behind the walls down here"""
    return []


def light(K, k=1., key=1., air='#62808a', low='#4a4b4d', front='#fbe2d6'):
    """green air from all sides and soft panels over the viewer's head that look at the foot of the wall (one per 640 units). k = all of it,
    key = the front light alone: a darker room says light(K, key=.7) in its own light(K). The panels are not mirrored in wet floors"""
    rig.sky(air, air, low, .40 * k)
    n = max(1, round(K.W / 640))
    w = X(K.W) / n
    for i in range(n):
        o = geo.light('AREA', (w * (i + .5), -17., 13.), 1060 * k * key * w / X(640), front, w * 1.15, size_y=5.)
        o.visible_glossy = False
        geo.aim(o, (w * (i + .5), -3., .4))
