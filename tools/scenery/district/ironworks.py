"""Ironworks: the last ember of dusk. Slate-blue air and cold steel against one hot colour, the furnaces. The sun is gone but for a line on
the horizon to the right; smoke is lit from below. MARTHA stands in the row behind the street, RUTH behind her."""
from scn import core, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk, skyport as sp, skyworks as sw

SUN = (-1.5, .80, -.92)
LOOK = dict(exposure=1.12, white=5.4, sat=1.08, contrast=1.08, lift='#0a0f1c', gain='#fdf8f2',
            shadow_tint='#2a4272', light_tint='#ffb272', tint=.12, bloom=.60, bloom_at=1.15, ink='#10121e')
META = dict(rim=dict(color='#ff9450', dir=[-1.0, .2], strength=.50), cast_shadow=dict(dir=rig.cast_dir(SUN), alpha=.13),
            grade=dict(lift='#080a12', gain='#fbf6f0', saturation=1.0, contrast=1.04, vignette=.22),
            clouds=dict(files=list(map('../_life/cloud2_{}.webp'.format, 'abcdef')), density=2, count=5, y=[-8, 46], speed=[1.5, 4.0], parallax=.08, tint='#64708e', alpha=.5))
LIGHTMAP = dict(level=.84, tint=(.98, .99, 1.03))


def light(K):
    """cold evening sky, a weak wide light from the upper left that gives steel its shape, and the ember from the right, which only touches
    what stands high (SHADE and SUNLIT of a room move it). Everything warm below that comes from lamps and furnaces of the room"""
    rig.sky('#4a6596', '#8c7e96', '#45475a', 1.30)
    sun((.45, .85, -1.), 1.35, '#a8c0ea', 9.)
    line = K.mod.SHADE(K) if hasattr(K.mod, 'SHADE') else rig.skyline(-100, K.W + 100, 92, K.rng, rise=(0, 34))
    rig.sun(SUN, 7., '#ff8a48', 1.6, line, getattr(K.mod, 'SUNLIT', ()))


# ---------------------------------------------------------------------------------------------- behind the street
def _layer(name, parallax, veil=None, **look):
    f = f'../_district/ironworks_{name}.webp'
    d = dict(name=name, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True)
    if veil:
        look['haze_color'] = sp.seen(veil, dict(LOOK, **look))
        d['look'] = look
    else:
        d['painted'] = True
    return d


LAYERS = [
    _layer('sky', .05),
    _layer('far', .2, '#58678f', exposure=1.12, haze=.72, haze_from=-3., haze_to=13., paint=.7, ink_a=.30),
    _layer('mid2', .4, '#465a86', exposure=1.10, haze=.52, haze_from=-3., haze_to=13., ink_a=.5),
    _layer('mid', .62, '#364b76', exposure=1.12, haze=.30, haze_from=-2., haze_to=13., ink_a=.75),
]


def pick(*names):
    """LAYERS = ironworks.pick('sky', 'far') in a room that needs only these layers"""
    return [q for q in LAYERS if q['name'] in names]


def sky(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 33)
    s.grade([(-28, '#1b2b4b'), (8, '#263c61'), (38, '#3a5178'), (62, '#505f85'), (84, '#675f80'), (102, '#7d6780'), (120, '#87697a'), (150, '#6a5c70'), (260, '#3c4058')])
    s.glow(600, 116, 470, 46, '#f0702e', .52, 1.5)
    s.glow(618, 118, 330, 15, '#ffc070', .72, 1.2)
    s.streaks(-30, 44, '#6f86b0', .34, (2, 10), .50, .32, .2)
    s.streaks(40, 112, '#e07a52', .46, (2, 18), .46, .20)
    v = dict(sun=(.62, .60, .45), rough=1.1, flat=.30)
    for x, h, ln, w1 in ((222, 112, -120, 30), (262, 92, -104, 24), (470, 98, -110, 26), (884, 124, -132, 34), (930, 98, -104, 26)):   # smoke of works beyond the hill
        s.plume(x, 118, h, ln, 5, w1, '#2f4164', '#7c6276', .46, 90)
        s.plume(x + 5, 119, h * .62, ln * .50, 4, w1 * .55, '#4a5474', '#c87a62', .30, 60)
    for x, y, w, h, a in ((830, 62, 330, 32, .88), (300, 44, 380, 28, .76), (560, 86, 250, 18, .88), (80, 80, 260, 24, .84)):   # low cloud, lit from below on the right
        s.cloud(x, y, w, h, '#b0726c', '#35476c', rim='#ff9a66', deep='#d47c58', alpha=a, **v)
    s.haze(98, 150, '#8a6474', .30)
    return s.done()


def _air(K, k=1.15, ember=6.):
    rig.sky('#4c6ca4', '#728ab2', '#3c4660', k)
    sun((.5, .8, -.9), 1.2, '#a4bce8', 9.)
    rig.sun((-1.0, .55, -.30), ember, '#ff8c50', 2.4)


def far(K):
    """the other works across the river plain: cooling towers, a furnace nobody sees the name of, the church of St. Barbara, tips"""
    _air(K, 1.2, 6.5)
    sw.yard(K, 120, c='#4a4e62', tracks=(), wet=.52)
    st = sk.Strip(K, 23, .30)
    for x, w, t in ((676, 78, 38), (752, 70, 46), (818, 62, 54)):
        st.at(x, sw.cooling_tower, w=w, top=t, y=10.8, label=None, steam=.82)
    st.at(282, sw.blast_furnace, top=30, y=10.2, label=None, stoves=4, power=20.)
    st.at(478, sw.gasometer, w=78, top=62, y=10.6, label=None)
    st.at(568, sw.slag_heap, w=170, top=88, y=10.8, train=False, glow=.8, power=15.)
    st.at(1000, sw.slag_heap, w=240, top=76, y=11., train=False, glow=0.)
    st.at(128, sk.church, top=44, k=.36, y=10.4, c='#8a8490')
    for x, t, kd in ((36, 40, 'brick'), (64, 52, 'steel'), (404, 46, 'brick'), (428, 58, 'brick'), (892, 34, 'brick'), (918, 48, 'steel')):
        st.at(x, sw.stack, top=t, y=10.4, kind=kd, z=0., k=.36)
    for x, w, t in ((90, 150, 106), (408, 130, 102), (916, 170, 104)):
        st.at(x, sw.saw_halls, w=w, top=t, y=9.8, label=None)
    st.at(196, sw.terrace, w=110, top=112, y=9.4, k=.26, smoke=0.)
    st.at(620, sw.terrace, w=150, top=114, y=9.4, k=.26, smoke=0.)
    st.at(780, sw.pipe_bridge, w=200, top=112, y=9.2, label=None)
    st.build()


def mid2(K):
    """the heavy end of the works: RUTH, the coke ovens under their coal tower, the long conveyor that crosses the sky"""
    _air(K, 1.15, 5.6)
    sw.yard(K, 124, k=.44, tracks=(140, 152), c='#39465e')
    st = sk.Strip(K, 57, .44)
    st.at(214, sw.blast_furnace, top=2, y=9.2, side=-1, label='RUTH', power=60.)
    st.at(470, sw.conveyor, w=310, top=34, low=122, y=9.0, label='ORE')
    st.at(806, sw.coke_ovens, w=250, top=64, y=8.6, power=18.)
    for x, t, l in ((332, 12, None), (356, 22, None), (964, -4, 'BIW')):
        st.at(x, sw.stack, top=t, y=9.8, z=0., label=l, k=.5)
    st.at(434, sw.saw_halls, w=190, top=98, y=8.4, label='FORGE')
    st.at(1000, sw.saw_halls, w=150, top=92, y=8.6, label=None)
    st.at(662, sw.slag_heap, w=270, top=66, y=10.4, power=40.)
    st.at(930, sw.flare_stack, top=30, y=9.4)
    st.at(560, sw.yard_lamps, w=1024, n=8, y=7.4, h=1.7)
    st.build()


def mid(K):
    """the yard behind the street: MARTHA on the day shift, the rolling mill, a gasholder, the terrace where they all live; hot iron on the
    rails. Feet of the houses at line 144, rails at 160 to 203"""
    _air(K, 1.2, 5.4)
    sw.yard(K, 126, c='#39445c', tracks=(160, 178, 203))
    st = sk.Strip(K, 91, .62)
    st.at(508, sw.blast_furnace, top=-14, y=8.4, label='MARTHA', power=95.)
    st.at(170, sw.saw_halls, w=300, top=84, y=8.2, label='ROLLING MILL No. 2')
    st.at(340, sw.stack, top=-8, y=9.2, z=0., label='BELLWETHER', w=.26)
    st.at(772, sw.gasometer, w=120, top=54, y=8.8)
    st.at(912, sw.terrace, w=212, top=98, y=8.2, n=6, step=.05)
    st.at(18, sw.stack, top=26, y=9.6, z=0., kind='steel', w=.17)
    st.at(700, sw.pipe_bridge, w=200, top=118, y=7.2)
    st.at(150, sk.tank, y=9.4, z=sk.ztop(92, 9.4), label='MILL 2', size=1.05)
    st.at(560, sw.ladle_train, y=D(178), n=3, power=22.)
    st.at(960, sw.ladle_train, y=D(160), n=2, kind='hopper', flip=True, k=.56)
    st.at(512, sw.yard_lamps, w=1024, n=6, y=D(190), h=1.8, power=6.)
    st.build()
