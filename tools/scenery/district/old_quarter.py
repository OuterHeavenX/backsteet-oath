"""Old Quarter: the end of a hot day. Upper floors glow amber, the street already lies in blue shade, shop windows are on."""
from scn import core, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk

SUN = (1.25, .92, -1.)
LOOK = dict(exposure=1.05, white=6.5, sat=1.12, contrast=1.08, lift='#0e0a1c', gain='#fffaf0',
            shadow_tint='#38407c', light_tint='#ffc878', tint=.10, bloom=.5, ink='#170f22')
META = dict(rim=dict(color='#ffb070', dir=[1.0, .25], strength=.45), cast_shadow=dict(dir=rig.cast_dir(SUN), alpha=.2),
            grade=dict(lift='#0a0812', gain='#fffaf0', saturation=1.02, contrast=1.02, vignette=.18),
            clouds=dict(files=['../_life/cloud2_%s.webp' % c for c in 'abcdef'], density=2, count=6, y=[14, 74], speed=[2.0, 5.0], parallax=.08, tint='#ffd2bc', alpha=.8))
LIGHTMAP = dict(level=.86, tint=(1.03, 1., .97))


def light(K):
    rig.sky('#6a7ab8', '#c8a8b0', '#5c5266', 1.35)
    line = K.mod.SHADE(K) if hasattr(K.mod, 'SHADE') else rig.skyline(-100, K.W + 100, 118, K.rng)
    rig.sun(SUN, 11., '#ffa860', 1.4, line, getattr(K.mod, 'SUNLIT', ()))


# ---------------------------------------------------------------------------------------------- behind the street
D_ = '../_district/old_quarter_'
LAYERS = [
    dict(name='sky', file=D_ + 'sky.webp', files=[D_ + 'sky.webp'], width=1024, parallax=.05, y=-28, to=388, density=2, painted=True, repeat=True),
    dict(name='far', file=D_ + 'far.webp', files=[D_ + 'far.webp'], width=1024, parallax=.2, y=-28, to=388, density=2, repeat=True,
         look=dict(haze=.80, haze_color='#d8a2b0', haze_from=-26., haze_to=16., paint=.7, ink_a=.35, exposure=1.0)),
    dict(name='mid2', file=D_ + 'mid2.webp', files=[D_ + 'mid2.webp'], width=1024, parallax=.4, y=-28, to=388, density=2, repeat=True,
         look=dict(haze=.62, haze_color='#c88ea6', haze_from=-14., haze_to=16., ink_a=.55)),
    dict(name='mid', file=D_ + 'mid.webp', files=[D_ + 'mid.webp'], width=1024, parallax=.62, y=-28, to=388, density=2, repeat=True,
         look=dict(haze=.42, haze_color='#a87c9c', haze_from=-8., haze_to=14., ink_a=.75)),
]


def sky(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 7)
    s.grade([(-28, '#3f62b8'), (6, '#6884cc'), (38, '#a99ad0'), (68, '#e8a8b4'), (98, '#ffbe94'), (150, '#ffd3a0'), (260, '#f0b49a')])
    s.glow(300, 140, 520, 120, '#ffb860', .35)
    s.streaks(-28, 60, '#ffd8c8', .42, (2, 12), .5, .3)
    s.streaks(10, 110, '#ffe4c0', .45, (3, 22), .42, .2)
    s.bank(66, 4, (150, 240), (46, 70), '#ffe2c4', '#8f86bc', 14, deep='#c79ab4', rim='#fff6e4', alpha=.96)
    s.bank(96, 6, (110, 190), (26, 42), '#ffd6ae', '#b48cb0', 9, deep='#eab0a0', rim='#fff0d4', alpha=.94)
    s.bank(118, 9, (70, 130), (12, 22), '#ffd9ac', '#d69aa4', 6, deep='#f8bc98', alpha=.9)
    s.haze(90, 170, '#ffc79c', .55)
    return s.done()


def _air(K, top='#7a78c0', horizon='#ffb48c', bottom='#6a5468', k=1.2, sunp=6.):
    rig.sky(top, horizon, bottom, k)
    rig.sun((1.0, .85, -.62), sunp, '#ffae6a', 2.5)


def far(K):
    _air(K, k=1.3, sunp=5.5)
    st = sk.Strip(K, 21, .3)
    st.scatter(sk.tower, 26, (6, 14), w=[26, 34, 44, 56], top=[34, 22, 44, 52, 12, 30])
    st.scatter(sk.tower, 24, (0, 6), w=[34, 44, 58, 70], top=[58, 66, 74, 48, 40, 62])
    st.at(188, sk.tower, w=52, top=-6, kind='spire', y=3)
    st.at(620, sk.tower, w=64, top=4, kind='step', y=4)
    st.at(655, sk.tower, w=40, top=-2, kind='glass', y=7)
    st.at(884, sk.church, top=26, k=.42, y=1)
    st.at(430, sk.mast, top=-14, k=.5, y=5, w=.5)
    st.at(760, sk.bridge, top=34, deck=86, span=220, k=.4, y=9)
    st.at(310, sk.smokestack, top=36, k=.34, y=2)
    st.at(334, sk.smokestack, top=44, k=.34, y=2.4)
    st.build()


def mid2(K):
    _air(K, k=1.15, sunp=6.5)
    st = sk.Strip(K, 8, .44)
    st.row(sk.tenement, (58, 112), k=.44, gaps=.45, gap=(14, 46), top=(40, 92), back=(0, 2.2), lit=.42, fire=.25, clutter=1.3)
    st.at(150, sk.billboard, k=.5, top=30, w=92, label='ORBIT RADIO  1620 AM', bg='#3a5a86', y=2.5, h=1.7)
    st.at(560, sk.billboard, k=.5, top=22, w=84, label="HARMON'S BREAD", bg='#c8583a', y=2.5, h=1.6)
    st.at(840, sk.tank, k=.55, y=1.2, z=sk.ztop(66), label='41')
    st.at(392, sk.tank, k=.5, y=1.6, z=sk.ztop(72))
    st.at(700, sk.crane, k=.5, top=4, y=5, c='#d8943a')
    st.at(980, sk.smokestack, k=.42, top=24, y=4)
    st.build()


def mid(K):
    rig.sky('#6a70b8', '#e8a48c', '#54465c', 1.15)
    rig.sun((1.1, .9, -.72), 8., '#ffaa64', 1.8)
    st = sk.Strip(K, 5, .62)
    st.row(sk.tenement, (104, 176), gaps=.30, gap=(16, 44), top=[92, 76, 104, 114, 84, 98, 120], back=[0, .5, 1.1, 1.7], lit=.46, clutter=1.5, fire=.5)
    st.at(180, sk.billboard, top=34, w=108, label='KETTLE SOAP', bg='#b84a38', y=2.3, h=1.9)
    st.at(700, sk.billboard, top=44, w=100, label='CANAL FERRY  25c', bg='#2c6a70', y=2.3, h=1.6)
    st.at(498, sk.tank, y=2.0, z=sk.ztop(92), label='WARD 6', size=1.15)
    st.at(884, sk.tank, y=2.0, z=sk.ztop(98), size=1.05)
    st.at(350, sk.washing, w=104, top=90, y=.4)
    st.at(790, sk.washing, w=96, top=94, y=.3, n=8)
    st.at(590, sk.wires, w=560, top=70, y=-.6, n=3, sag=.7)
    st.build()
