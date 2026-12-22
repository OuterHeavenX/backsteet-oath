"""Floodgate: a storm at the end of the day. Teal-grey light from a low ceiling of cloud, one torn bright edge on the horizon,
sodium lamps as the only warmth. Everything is wet. The rain itself is drawn by the game (weather: rain in rooms.json)."""
from scn import core, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk, skyport as sp

SUN = (.28, .40, -1.)
LOOK = dict(exposure=1.12, white=5.2, sat=1.04, contrast=1.10, lift='#081418', gain='#f2fbf8',
            shadow_tint='#1a4654', light_tint='#e8f4dc', tint=.12, bloom=.6, ink='#0b161c')
META = dict(rim=dict(color='#b4ecf2', dir=[.3, 1.0], strength=.42), cast_shadow=dict(dir=rig.cast_dir(SUN), alpha=.10),
            grade=dict(lift='#081211', gain='#ecfaf6', saturation=.98, contrast=1.04, vignette=.22),
            clouds=dict(files=list(map('../_life/cloud2_{}.webp'.format, 'abcdef')), density=2, count=7, y=[-6, 52], speed=[6.0, 12.0], parallax=.08, tint='#5f7c84', alpha=.6))
LIGHTMAP = dict(level=.82, tint=(.97, 1.0, 1.04))


def light(K):
    """grey light from the whole ceiling of cloud with a soft push from the upper left; lamps have to bring the warmth"""
    rig.sky('#6f949c', '#b4ccc6', '#3f4c4e', 1.45)
    line = K.mod.SHADE(K) if hasattr(K.mod, 'SHADE') else None
    rig.sun(SUN, 2.6, '#d8eef0', 32., line, getattr(K.mod, 'SUNLIT', ()))


# ---------------------------------------------------------------------------------------------- behind the street
def _layer(name, parallax, veil=None, **look):
    f = f'../_district/floodgate_{name}.webp'
    d = dict(name=name, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True)
    if veil:
        look['haze_color'] = sp.seen(veil, dict(LOOK, **look))
        d['look'] = look
    else:
        d['painted'] = True
    return d


LAYERS = [
    _layer('sky', .05),
    _layer('far', .2, '#93aaa0', exposure=1.25, white=4.2, haze=.66, haze_from=-3., haze_to=14., paint=.7, ink_a=.30),
    _layer('mid2', .4, '#78928f', exposure=1.2, white=4.4, haze=.50, haze_from=-3., haze_to=13., ink_a=.5),
    _layer('mid', .62, '#5b7678', exposure=1.15, white=4.8, haze=.32, haze_from=-2., haze_to=13., ink_a=.75),
]


def pick(*names):
    """LAYERS = floodgate.pick('sky', 'far') in a room that looks out on the open river: only these layers"""
    return [q for q in LAYERS if q['name'] in names]


def sky(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 9)
    s.grade([(-28, '#20363e'), (30, '#38545a'), (70, '#6b8a84'), (88, '#c4cca8'), (102, '#fff0b8'), (112, '#ffdf9e'), (121, '#dfd0a0'), (140, '#8fa69c'), (260, '#4f6c70')], 5.)
    s.glow(300, 108, 420, 34, '#fff4c4', .55)
    sp.deck(s, 99, '#587674', '#86a096', '#ffe6ae', edge=7, torn=.8, size=(70, 14), soft=2.5, high=30, under=1., y1=80)
    sp.deck(s, 84, '#3a585d', '#68867f', '#f2e0ac', edge=11, torn=.7, size=(110, 26), soft=3, high=44, under=.95)
    sp.rainveil(s, 640, 210, 78, 119, '#6d8a88', .80)
    sp.rainveil(s, 935, 150, 80, 119, '#6d8a88', .62)
    sp.deck(s, 58, '#2a454d', '#547479', '#cfd4b0', edge=15, torn=.6, size=(190, 44), soft=4, high=62, under=.8)
    sp.deck(s, 22, '#1a2e37', '#41616a', '#8fa9a2', edge=20, torn=.5, size=(300, 64), soft=6, high=80, under=.7)
    s.haze(110, 150, '#8aa39c', .55)
    return s.done()


def _air(K, k=1.1, sunp=2.2):
    rig.sky('#6d9098', '#d8d8b8', '#40524f', k)
    rig.sun((-.35, -.75, -.9), sunp * .5, '#ffe9b4', 20.)          # the torn edge of the sky, from behind the buildings
    rig.sun((.3, .45, -1.), sunp, '#cfe6ea', 30.)


def far(K):
    """the river mouth in the storm: complete on its own down to the lower edge (pick('sky', 'far')); mean waterline 118"""
    _air(K)
    sp.sea(K, 118, c='#2c5a60', far='#7e9a94', deep='#12343c', spark='#b8d0c4', foam=.55, wave=1.5, dash=.35, mirror=.42, scale=.8)
    st = sk.Strip(K, 17, .30)
    st.at(200, sp.container_ship, w=236, y=9.6, lit=.5, c='#2c4a58')
    st.at(446, sp.lighthouse, top=48, y=8.4, k=.42, beam=.9, power=5.)
    st.at(480, sp.breakwater, w=150, y=8.2, k=.42, spray=1.0, beacon='#50ff90')
    for x, w, top, kind in ((610, 44, 60, 'step'), (646, 34, 44, 'slab'), (676, 40, 66, 'glass'), (752, 36, 52, 'spire'), (786, 46, 70, 'slab'), (824, 38, 58, 'step'), (584, 30, 78, 'slab'), (858, 44, 80, 'slab')):
        st.at(x, sk.tower, w=w, top=top, kind=kind, y=11.6 + (x % 3) * .2)
    st.at(714, sp.headquarters, w=38, top=34, y=11.3, k=.36)
    st.at(720, sp.hillside, w=330, top=104, y=10.8, k=.22, green=('#3f5a50', '#5f7a62'), ground='#50685c', lit=.25)
    st.at(950, sk.bridge, top=52, deck=98, span=150, k=.34, y=10.6)
    st.at(330, sp.buoy, y=4.6, k=.42, c='#b8443a', lamp='#ff5040', lean=.3)
    st.at(560, sp.workboat, w=40, kind='trawler', y=6.6, lit=1.)
    st.at(20, sp.shorelights, w=240, top=108, n=26, ground='#4a6460', y=11.4)
    st.build()


def mid2(K):
    """further quays of the port: cranes, silos, tanks, a freighter; feet of the buildings at line 128"""
    _air(K, 1.05, 2.4)
    st = sk.Strip(K, 23, .44)
    st.at(128, sp.gantry, top=-4, y=9.0, k=.46, c='#a8503c', no=4)
    st.at(286, sp.gantry, top=6, y=9.6, k=.44, c='#a8503c', boom='up', no=5)
    st.at(520, sp.silos, w=130, top=28, y=9.4, k=.46)
    st.at(700, sp.oil_tanks, w=120, top=92, n=3, y=9.0, k=.44)
    st.at(884, sp.gantry, top=2, y=9.2, k=.44, c='#4f7680', side=-1, no=7)
    st.at(210, sp.containers, w=210, rows=4, y=8.8, k=.44)
    st.at(410, sp.port_shed, w=130, top=96, y=8.9, k=.44, label='PIER 4', lit=.3)
    st.at(810, sp.containers, w=120, rows=3, y=8.7, k=.44)
    st.at(985, sp.port_shed, w=110, top=98, y=8.8, k=.44, label=None, lit=.4)
    st.at(330, sp.freighter, w=190, y=7.0, k=.44, lit=.5)
    st.at(560, sp.quay_lamps, w=960, n=7, y=8.2, k=.44)
    st.build()
    q = G('quay2')
    sp.quay(q, X(512), K.rng, .44, y=7.6, wall='#5f6a6a', deck='#6a7474', cope='#7f8a88', weed='#2f4a40')
    q.build()


def mid(K):
    """the near container quay: its edge at line 149, the feet of stacks and sheds at 143, water from 158 down"""
    _air(K, 1.05, 2.6)
    sp.sea(K, 126, near=402, c='#23505a', far='#4a6c70', deep='#0c2c34', spark='#a8c4bc', foam=.5, wave=1.5, dash=.3, mirror=.46, scale=1.)
    q = G('quay')
    sp.quay(q, X(512), K.rng, .62, y=7.5, wall='#5c6664', deck='#66706e', cope='#7c8886', weed='#2c4a3e', deep=1.8)
    q.build()
    st = sk.Strip(K, 6, .62)
    st.at(70, sp.containers, w=170, rows=5, y=8.4)
    st.at(236, sp.gantry, top=-20, y=8.3, c='#b8503a', no=2, label='RIVERLINE')
    st.at(470, sp.port_shed, w=190, top=98, y=8.6, label='PIER 9', lit=.55)
    st.at(650, sp.containers, w=130, rows=3, y=8.4)
    st.at(724, sp.jib_crane, top=16, y=8.2, c='#3f7a80', lit=1.)
    st.at(860, sp.containers, w=150, rows=6, y=8.5)
    st.at(972, sp.harbour_tower, top=2, y=8.7)
    st.at(560, sp.quay_lamps, w=1024, n=8, y=7.9, mirror=3.4)
    st.at(400, sp.workboat, w=84, kind='tug', y=6.4, lit=1., label='BIG LOU')
    st.at(800, sp.workboat, w=74, kind='trawler', y=6.5, lit=1., label='ROSALIND', flip=True)
    st.build()
