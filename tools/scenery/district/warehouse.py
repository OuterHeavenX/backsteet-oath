"""Warehouse: night at the port. Green-blue dark, floodlights in the haze, a moon behind thin cloud, red lamps on the cranes, a ship
that is lit from end to end. The same port as Floodgate, further along the quay, with the storm gone."""
from scn import core, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk, skyport as sp

SUN = (.62, .70, -1.15)
LOOK = dict(exposure=1.22, white=4.8, sat=1.08, contrast=1.10, lift='#050d12', gain='#f2fff8',
            shadow_tint='#0d3a4a', light_tint='#dcffdc', tint=.13, bloom=.75, bloom_at=1.1, ink='#060e14')
META = dict(rim=dict(color='#c4ffe0', dir=[.5, .9], strength=.44), cast_shadow=dict(dir=rig.cast_dir(SUN), alpha=.16),
            grade=dict(lift='#08110e', gain='#eefff4', saturation=1.0, contrast=1.05, vignette=.24),
            clouds=dict(files=list(map('../_life/cloud2_{}.webp'.format, 'abcdef')), density=2, count=4, y=[-8, 44], speed=[2.0, 5.0], parallax=.08, tint='#24424e', alpha=.45))
LIGHTMAP = dict(level=.78, tint=(.95, 1.02, 1.0))


def light(K):
    """blue-green night with a hard white-green floodlight from the upper left, as from a mast behind the viewer"""
    rig.sky('#1f4654', '#3f6f6c', '#1c2c30', 1.0)
    line = K.mod.SHADE(K) if hasattr(K.mod, 'SHADE') else rig.skyline(-100, K.W + 100, 96, K.rng, rise=(0, 40))
    rig.sun(SUN, 2.9, '#cfeee0', 2.2, line, getattr(K.mod, 'SUNLIT', ()))


# ---------------------------------------------------------------------------------------------- behind the street
def _layer(name, parallax, veil=None, **look):
    f = f'../_district/warehouse_{name}.webp'
    d = dict(name=name, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True)
    if veil:
        look['haze_color'] = sp.seen(veil, dict(LOOK, **look))
        d['look'] = look
    else:
        d['painted'] = True
    return d


LAYERS = [
    _layer('sky', .05),
    _layer('far', .2, '#24504e', exposure=1.2, white=4.6, haze=.62, haze_from=-3., haze_to=14., paint=.7, ink_a=.35),
    _layer('mid2', .4, '#1c4246', exposure=1.2, white=4.6, haze=.46, haze_from=-3., haze_to=13., ink_a=.5),
    _layer('mid', .62, '#14343a', exposure=1.2, white=4.8, haze=.28, haze_from=-2., haze_to=13., ink_a=.75),
]


def pick(*names):
    """LAYERS = warehouse.pick('sky', 'far', 'mid2') in a room that needs only these layers"""
    return [q for q in LAYERS if q['name'] in names]


def sky(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 21)
    s.grade([(-28, '#071a22'), (10, '#0c2a33'), (46, '#154048'), (80, '#2a5f5e'), (104, '#4f8a74'), (118, '#86a67c'), (130, '#5f8a74'), (150, '#2c5a56'), (260, '#16363a')], 5.)
    s.stars(150, 70, '#e8fff4', .10)
    s.glow(250, 118, 420, 60, '#ffcf8a', .34)
    s.glow(760, 118, 260, 46, '#ffc07a', .22)
    s.glow(452, 14, 190, 120, '#9fe0cc', .34, 1.7)
    s.glow(452, 14, 62, 52, '#dcfff0', .55, 1.5)
    s.disc(452, 14, 13.5, '#f6fff0', .7, '#c8dccb')
    sp.deck(s, 74, '#11323a', '#2a5a5c', '#9cc4a0', edge=10, torn=1., size=(150, 20), soft=5, high=26, under=.6, y1=48, alpha=.72)
    sp.deck(s, 34, '#0e2b34', '#3a6f70', '#bfe8d0', edge=9, torn=1.1, size=(210, 24), soft=7, high=30, under=.75, y1=8, alpha=.66, light=(0., -1.))
    s.streaks(-30, 26, '#8fc8b8', .34, (3, 18), .46, .22)
    s.haze(92, 150, '#5f8f78', .35)
    return s.done()


def _air(K, k=.55, sunp=1.1):
    rig.sky('#1c4650', '#5a8f7c', '#142a2c', k)
    rig.sun((.55, .8, -.9), sunp, '#c8f0e0', 3.)                 # the moon


def far(K):
    """the harbour at night: complete on its own down to the lower edge (pick('sky', 'far'))"""
    _air(K, .6)
    sp.sea(K, 118, c='#0c2f36', far='#2f625c', deep='#041418', spark='#7fb8a4', wave=.9, dash=.35, mirror=.5, shine=1.5, sx=452, sw=2.6, glint='#dcfff0')
    st = sk.Strip(K, 29, .30)
    st.at(512, sp.shorelights, w=1024, top=109, n=120, y=11.6, mirror=2.2)
    st.at(214, sp.container_ship, w=250, y=9.4, lit=.85, c='#22424e')
    st.at(486, sp.lighthouse, top=52, y=8.6, k=.42, beam=.8, power=6.)
    st.at(508, sp.breakwater, w=130, y=8.4, k=.42, beacon='#50ff90')
    for x, w, top, kind in ((640, 44, 62, 'step'), (676, 34, 46, 'slab'), (706, 40, 68, 'glass'), (784, 36, 54, 'spire'), (818, 46, 72, 'slab'), (856, 38, 60, 'step')):
        st.at(x, sk.tower, w=w, top=top, kind=kind, y=11.8 + (x % 3) * .2, on=.6)
    st.at(746, sp.headquarters, w=38, top=34, y=11.5, k=.36, lit=.6)
    st.at(964, sk.bridge, top=52, deck=98, span=150, k=.34, y=10.6)
    st.at(560, sp.buoy, y=4.6, k=.42, lean=.1)
    st.build()


def mid2(K):
    """further quays of the port, floodlit: what rises above the sheds is cranes, masts and a silo; feet at line 128"""
    _air(K, .6, 1.4)
    st = sk.Strip(K, 41, .44)
    st.at(96, sp.gantry, top=-14, y=9.0, k=.48, c='#3f7a74', no=11)
    st.at(300, sp.floodmast, top=-2, y=8.6, k=.52)
    st.at(420, sp.silos, w=132, top=8, y=9.6, k=.48, c='#a8b0a4', label='ALDER GRAIN')
    st.at(596, sp.gantry, top=-8, y=9.4, k=.46, c='#3f7a74', boom='up', no=12)
    st.at(724, sp.gantry, top=-6, y=9.2, k=.46, c='#a8603c', no=13, side=-1)
    st.at(860, sp.floodmast, top=4, y=8.6, k=.52)
    st.at(210, sp.containers, w=190, rows=5, y=8.8, k=.44)
    st.at(640, sp.port_shed, w=150, top=96, y=8.9, k=.44, label='PIER 12', lit=.6)
    st.at(900, sp.containers, w=230, rows=5, y=8.8, k=.44)
    st.at(512, sp.quay_lamps, w=1024, n=8, y=8.2, k=.44, mirror=3., edge=7.5)
    st.build()
    q = G('quay2')
    sp.quay(q, X(512), K.rng, .44, y=7.6, wall='#3c4c4c', deck='#4a5a58', cope='#5f706c', weed='#1c342c')
    q.build()


def mid(K):
    """the near quay at night: a ship that is being unloaded, floodlight masts, stacks; quay edge at line 149, water from 158 down"""
    _air(K, .62, 1.6)
    sp.sea(K, 126, near=402, c='#0c2c34', far='#1f4c4c', deep='#041216', spark='#6fa898', wave=1., dash=.22, mirror=.55, scale=1.)
    q = G('quay')
    sp.quay(q, X(512), K.rng, .62, y=7.5, wall='#3a4a4a', deck='#46565a', cope='#5c6e6c', weed='#1a3029', deep=1.8)
    q.build()
    st = sk.Strip(K, 14, .62)
    st.at(110, sp.containers, w=180, rows=7, y=8.4)
    st.at(256, sp.floodmast, top=-16, y=8.2, k=.66)
    st.at(420, sp.gantry, top=-26, y=8.3, c='#3f8078', no=9, label='BELLWETHER')
    st.at(660, sp.port_shed, w=180, top=92, y=8.6, label='PIER 11', lit=.6)
    st.at(792, sp.floodmast, top=-10, y=8.2, k=.66)
    st.at(900, sp.containers, w=170, rows=6, y=8.5)
    st.at(560, sp.quay_lamps, w=1024, n=7, y=7.9, mirror=3.6)
    st.at(540, sp.container_ship, w=420, y=5.4, k=.62, lit=.85, c='#1f3f4c', tiers=4)
    st.at(60, sp.workboat, w=84, kind='tug', y=6.2, lit=1., label='LOU')
    st.build()
