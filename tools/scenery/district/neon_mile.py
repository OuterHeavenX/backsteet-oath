"""Neon Mile: a wet night. The signs are the light: low clouds glow magenta over the city, windows and roof signs as far as one can see.
The moon is only a pale place in the cloud. Greyline's tower stands uptown and has a layer of its own, which only some rooms show."""
import math

from scn import core, geo, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk, skyport as sp, skyworks as sw

SUN = (.42, .80, -1.)                                         # the moon, hardly there
LOOK = dict(exposure=1.12, white=6.5, sat=1.14, contrast=1.07, lift='#0b0a20', gain='#f6fbff',
            shadow_tint='#3b2c86', light_tint='#ffb4dc', tint=.10, bloom=.62, bloom_at=1.15, ink='#120b20')
META = dict(rim=dict(color='#ff78c8', dir=[.35, .8], strength=.52), cast_shadow=dict(dir=[0, .3], alpha=.06),
            grade=dict(lift='#0a0716', gain='#f8f4ff', saturation=1.04, contrast=1.04, vignette=.24),
            clouds=dict(files=list(map('../_life/cloud2_{}.webp'.format, 'abcdef')), density=2, count=4, y=[-14, 36], speed=[1.5, 4.0], parallax=.08, tint='#7a3f94', alpha=.42))
LIGHTMAP = dict(level=.80, tint=(1.0, .98, 1.04))
WASH = ('#ff7ac0', '#7ad4ff', '#ffc890', '#c49cff')           # signs across the road, softened


def light(K, k=1., wash=WASH):
    """dim violet sky and a soft light from the signs across the road (wash = their colours, one every 300 units), so that people read
    everywhere. The rest is done by the signs of the room"""
    rig.sky('#2632a0', '#7a429e', '#46305f', .82 * k)
    sun(SUN, 1.15 * k, '#96a4ff', 9.)
    n = max(1, round(K.W / 300)) if wash else 0
    for i in range(n):
        geo.light('AREA', (X(K.W * (i + .5) / n), -10., 3.6), 350 * k, wash[i % len(wash)], 5.5, (math.radians(85), 0, 0), 3.)


# ---------------------------------------------------------------------------------------------- behind the street
def _layer(name, parallax, veil=None, **look):
    f = f'../_district/neon_mile_{name}.webp'
    d = dict(name=name, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True)
    if veil:
        look['haze_color'] = sp.seen(veil, dict(LOOK, **look))
        d['look'] = look
    else:
        d['painted'] = True
    return d


FAR = dict(exposure=1.05, haze=.62, haze_from=-3., haze_to=14., paint=.7, ink_a=.30, bloom=.5)
LAYERS = [
    _layer('sky', .05),
    _layer('far', .2, '#6a3a8c', **FAR),
    _layer('mid2', .4, '#4c2e7a', exposure=.98, haze=.48, haze_from=-3., haze_to=13., ink_a=.5, bloom=.5),
    _layer('mid', .62, '#34255e', exposure=.96, haze=.26, haze_from=-2., haze_to=13., ink_a=.75, bloom=.5),
]
UPTOWN = _layer('uptown', .21, '#6a3a8c', **dict(FAR, haze=.40))
MOODS = dict(uptown=dict(LAYERS=LAYERS[:2] + [UPTOWN] + LAYERS[2:]))   # only so that `make.py layer neon_mile all` paints it too


def pick(*names):
    """LAYERS = neon_mile.pick('sky', 'far', 'uptown', 'mid2', 'mid'): 'uptown' adds the lit tower of the Greyline company (far away at x 420
    of its layer) for the rooms where the story wants it seen; the standard LAYERS leave it out"""
    return [q for q in MOODS['uptown']['LAYERS'] if q['name'] in names]


def sky(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 52)
    s.grade([(-28, '#0e1040'), (8, '#191850'), (40, '#2c2068'), (68, '#4a2a80'), (92, '#77378f'), (112, '#a24592'), (134, '#84357f'), (180, '#4a2360'), (260, '#26163f')])
    s.stars(70, 30, '#dfe4ff', .10)
    s.glow(560, -6, 210, 96, '#8f9cf0', .40, 1.6)
    s.glow(560, -4, 60, 34, '#dfe6ff', .42, 1.5)
    sp.deck(s, 66, '#1f1b54', '#51307e', '#d0589e', edge=13, torn=1., size=(170, 26), soft=5, high=54, under=.85, y1=24, alpha=.80, light=(.1, 1.))
    sp.deck(s, 22, '#17164a', '#38286c', '#93489a', edge=11, torn=1.1, size=(230, 28), soft=7, high=36, under=.8, y1=-14, alpha=.70, light=(-.1, 1.))
    s.glow(250, 104, 330, 62, '#ff4ab0', .34)
    s.glow(610, 106, 260, 50, '#38b8e8', .26)
    s.glow(900, 104, 300, 56, '#ff7a4a', .26)
    s.streaks(56, 112, '#f07ab8', .30, (3, 16), .44, .25)
    s.haze(92, 150, '#9a3f8c', .35)
    return s.done()


def _air(K, k=.9):
    """moon from above, magenta and cyan from the streets below"""
    rig.sky('#2a349e', '#8c469e', '#5a2f6c', k)
    sun((.5, .8, -1.), .9, '#98a4ff', 6.)
    sun((-.75, .75, .16), .85, '#ff5ab4', 16.)
    sun((.85, .55, .12), .45, '#46c8ff', 16.)


def far(K):
    """midtown over the roofs: a sea of windows, beams that search the clouds, the television needle, red lamps"""
    _air(K, 1.0)
    st = sk.Strip(K, 77, .30)
    st.scatter(sw.night_tower, 30, (7, 12), w=[26, 32, 40, 48], top=[56, 66, 74, 82, 90, 62], kind=['slab', 'step', 'slab', 'glass'], lamp=False, on=.20, glow=.62, cell=1.35)
    for x, w, t, kd, o in ((70, 58, 22, 'deco', dict(crown='#ffb468')), (150, 44, 42, 'glass', {}), (206, 50, 34, 'slab', dict(neon=sw.MAGENTA)), (300, 40, 30, 'step', {}),
                           (366, 46, 48, 'round', {}), (486, 60, 28, 'step', {}), (548, 42, 46, 'slab', dict(neon=sw.CYAN)), (616, 52, 8, 'needle', dict(crown=sw.MAGENTA)),
                           (690, 48, 40, 'round', {}), (760, 62, 14, 'deco', dict(crown=sw.CYAN)), (836, 44, 38, 'slab', {}), (904, 52, 30, 'glass', dict(neon=sw.VIOLET)), (978, 46, 44, 'step', {})):
        st.at(x, sw.night_tower, w=w, top=t, kind=kd, y=5. + (x % 5) * .3, **dict(dict(on=.15 if kd == 'glass' else .27, glow=.8, cell=1.35), **o))
    st.at(262, sw.searchlights, y=9., h=8., n=2, spread=.42, a=.26, z=sk.ztop(80, 9.))
    st.at(870, sw.searchlights, y=9., h=8., n=1, spread=.5, a=.24, z=sk.ztop(76, 9.))
    st.at(430, sw.aerial_mast, top=10, y=6., k=.36)
    st.build()


def uptown(K):
    """the Greyline tower alone: taller than everything, cold white where all the others are pink"""
    _air(K, 1.0)
    st = sk.Strip(K, 7, .36)
    st.at(420, sw.crown_tower, w=30, top=-8, y=5., z=-3.)
    st.build()


def mid2(K):
    """the next avenue: the MIRAMAR, the HOTEL CORONET with its last dancers, signs that sell sleep, coffee and tyres, the elevated"""
    _air(K, .95)
    st = sk.Strip(K, 63, .44)
    st.row(sw.night_tower, (46, 84), k=.44, gaps=.25, gap=(8, 22), top=(52, 98), back=(1.5, 3.), kind=['slab', 'step', 'slab', 'glass', 'step', 'slab', 'round'], cell=1.25, on=.34, glow=.85)
    st.at(150, sw.cinema_tower, w=84, top=10, y=.8, k=.5, power=24.)
    st.at(436, sw.roof_hotel, w=132, top=42, y=.6, k=.5, power=10.)
    st.at(316, sw.roof_sign, w=92, top=50, y=.9, kind='owl', k=.46, legs=.9, power=12.)
    st.at(612, sw.roof_sign, w=100, top=36, y=1.0, kind='hush', k=.46, legs=.9, power=12.)
    st.at(866, sw.roof_sign, w=96, top=44, y=1.0, kind='tires', k=.46, legs=.9, power=12.)
    st.at(734, sw.night_tower, w=70, top=20, kind='deco', y=1.6, crown=sw.VIOLET, cell=1.1)
    st.at(988, sw.night_tower, w=62, top=30, kind='step', y=1.6, neon=sw.MAGENTA, cell=1.1)
    st.at(512, sw.el_viaduct, w=1024, deck=132, span=74, y=-.8, k=.5, train=230, at=.62, z=-4.)
    st.at(230, sw.blade_sign, top=84, label='GYM', y=.4, k=.5)
    st.at(540, sw.blade_sign, top=76, label='EATS', y=.4, k=.5, c=sw.YELLOW, c2=sw.MAGENTA)
    st.build()


def mid(K):
    """the houses right behind the street: people who cannot sleep over so much light; laundry, water tanks, one sign from its back"""
    _air(K, .9)
    br = [brick(a, b, w=.19, h=.075) for a, b in (('#5a3a56', '#482e4a'), ('#4c3a62', '#3c2e52'), ('#643c50', '#502f44'), ('#46406a', '#38345a'))]
    st = sk.Strip(K, 15, .62)
    st.row(sk.tenement, (96, 164), gaps=.25, gap=(10, 26), top=[96, 84, 110, 104, 90, 118], back=[0, .5, 1.1, 1.7], mat=br, lit=.42, clutter=.8, fire=.6, frame='#8a7ea0', trim=stone('#7a6c94'),
           colors=('#ffb45c', '#ffc880', '#ff9e50', '#7ad0ff', '#ff7ac0', '#ffd9a0'))
    st.at(262, sw.roof_sign, w=128, top=36, y=.25, kind='gin', legs=1.0, lit=.9, power=20.)
    st.at(716, sw.roof_sign, w=126, top=44, y=.25, kind='text', legs=1.0, lit=.85, power=20.)
    st.at(486, sw.roof_sign, w=84, top=62, y=1.6, back=True, legs=1.1, c2=sw.CYAN)
    st.at(560, sk.tank, y=2.0, z=sk.ztop(100), size=1.1, label='JAZZ', c='#6a5a78')
    st.at(930, sk.tank, y=2.0, z=sk.ztop(104), size=1.05, c='#5a5a80')
    st.at(110, sw.blade_sign, top=86, label='ROOMS', y=-.3)
    st.at(636, sw.blade_sign, top=92, label='PAWN', y=-.3, c=sw.YELLOW, c2=sw.RED)
    st.at(880, sw.blade_sign, top=84, label='BILLIARDS', y=-.3, c=sw.CYAN, c2=sw.VIOLET, size=.24)
    st.at(360, sk.washing, w=96, top=96, y=.4)
    st.at(820, sk.wires, w=520, top=72, y=-.6, n=3, sag=.7)
    st.build()
