"""Canal Market: late on a summer afternoon, gold and teal. High sun from the upper left, clear shadows, washed colours, sea air."""
from scn import core, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk, skyport as sp

SUN = (1.0, .78, -1.42)
LOOK = dict(exposure=1.05, white=4.6, sat=1.10, contrast=1.05, lift='#0b1820', gain='#fffcf2',
            shadow_tint='#1f6078', light_tint='#ffe09a', tint=.12, bloom=.35, ink='#13222c')
META = dict(rim=dict(color='#ffe6b0', dir=[1.0, .3], strength=.42), cast_shadow=dict(dir=rig.cast_dir(SUN), alpha=.26),
            grade=dict(lift='#06100f', gain='#fff9ea', saturation=1.04, contrast=1.03, vignette=.14),
            clouds=dict(files=list(map('../_life/cloud2_{}.webp'.format, 'abcdef')), density=2, count=6, y=[4, 66], speed=[2.5, 6.0], parallax=.08, tint='#fff8ec', alpha=.9))
LIGHTMAP = dict(level=.95, tint=(1.02, 1.01, .98))


def light(K):
    rig.sky('#5a9cc8', '#cfe6e4', '#8c8672', 1.55)
    line = K.mod.SHADE(K) if hasattr(K.mod, 'SHADE') else None
    rig.sun(SUN, 9.5, '#ffeccc', 1.0, line, getattr(K.mod, 'SUNLIT', ()))


# ---------------------------------------------------------------------------------------------- behind the street
def _layer(name, parallax, veil=None, **look):
    f = f'../_district/canal_market_{name}.webp'
    d = dict(name=name, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True)
    if veil:
        look['haze_color'] = sp.seen(veil, dict(LOOK, **look))
        d['look'] = look
    else:
        d['painted'] = True
    return d


LAYERS = [
    _layer('sky', .05),
    _layer('far', .2, '#d2e4d8', exposure=1.35, white=3.2, haze=.66, haze_from=-2., haze_to=15., paint=.7, ink_a=.30),
    _layer('mid2', .4, '#c2dcd8', exposure=1.25, white=3.6, haze=.44, haze_from=-2., haze_to=14., ink_a=.5),
    _layer('mid', .62, '#b0d2d4', exposure=1.12, white=4.2, haze=.24, haze_from=0., haze_to=14., ink_a=.75),
]


def pick(*names):
    """LAYERS = canal_market.pick('sky', 'far') in a room that looks out on the open sea: only these layers"""
    return [q for q in LAYERS if q['name'] in names]


def sky(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 12)
    s.grade([(-28, '#1c6a9c'), (8, '#2d88b2'), (44, '#58b0c6'), (78, '#9ad2d0'), (104, '#dfe6cc'), (124, '#fbe3b0'), (150, '#f6dcae'), (260, '#e8d2aa')])
    s.glow(210, 128, 560, 110, '#ffdf9a', .32)
    s.streaks(-28, 34, '#eaf6f2', .34, (2, 13), .46, .34, .25)
    v = dict(veil='#f6e2b6', rim='#fffef8')
    sp.cumulus(s, 905, 114, 270, 86, '#fff5de', '#7cb0c0', '#c4d8cc', **v)
    sp.cumulus(s, 575, 116, 300, 70, '#fff3d8', '#86b9c4', '#cadcca', **v)
    sp.cumulus(s, 262, 114, 350, 124, '#fff8e8', '#73a9bf', '#b9d3cc', towers=[(-.12, 1., .26), (.28, .70, .24), (-.52, .46, .24), (.68, .34, .30)], **v)
    sp.cumulus(s, 748, 118, 170, 40, '#fff0ce', '#98c4c6', '#d4deca', **v)
    s.haze(98, 150, '#fbe6ba', .45)
    return s.done()


def _air(K, k=1.3, sunp=6.5):
    rig.sky('#5f9fc4', '#d8e8dc', '#7c8a80', k)
    rig.sun((1.0, .8, -1.2), sunp, '#ffe8bc', 1.6)


def far(K):
    """open water with the far shore: complete on its own down to the lower edge, for rooms on the sea (pick('sky', 'far'))"""
    _air(K)
    sp.sea(K, 118, c='#0f7a84', far='#6fbcba', deep='#0a5560', spark='#e6f7e2', shine=2.2, sx=300, sw=8., dash=.5, mirror=.30)
    st = sk.Strip(K, 31, .30)
    st.at(135, sp.hillside, w=330, top=96, y=11.1)
    st.at(128, sp.ironworks, w=170, top=58, y=10.9, k=.34)
    st.at(452, sk.wheel_, top=95, k=.16, y=11.6, lit=False, spokes=12)
    st.at(498, sk.coaster, top=104, w=74, k=.2, y=11.6)
    st.at(470, sp.hillside, w=190, top=110, y=11.3, k=.2)
    st.at(334, sp.freighter, w=126, y=10.2)
    st.at(640, sp.breakwater, w=190, y=9.6, k=.42, beacon='#ff5040')
    st.at(592, sp.lighthouse, top=56, y=9.7, k=.42)
    st.at(880, sp.arch_bridge, top=84, deck=104, span=92, n=3, y=9.6, k=.36)
    for u, w, y in ((236, 17, 8.6), (268, 13, 9.6), (522, 21, 7.6), (560, 14, 9.0), (742, 26, 6.6), (60, 24, 6.2), (704, 14, 9.2), (404, 12, 10.2)):
        st.at(u, sp.sailboat, w=w, y=y)
    st.at(410, sp.buoy, y=5.4, k=.4)
    st.build()


def mid2(K):
    """the old town behind the canal front: dome, clock tower, smaller houses, masts of the yacht basin"""
    _air(K, 1.25, 7.5)
    st = sk.Strip(K, 9, .44)
    st.row(sp.gable_house, (40, 62), y=8.4, k=.44, gaps=.16, gap=(6, 26), top=[58, 72, 50, 66, 80, 62], lit=.05, boxes=.1, shop=False, back=[0, 0, .5])
    st.at(330, sp.dome_church, top=-6, w=150, y=9.6, k=.5)
    st.at(706, sk.tank, y=9.3, z=sk.ztop(66, 9.3), k=.5, label='7')
    st.at(860, sp.masts, w=120, n=7, y=6.6, k=.44)
    st.at(560, sk.trees, w=90, h=1.5, y=8.2, k=.5, c=('#5f9a58', '#a8c06a'))
    st.build()
    q = G('quay2')
    sp.quay(q, X(512), K.rng, .44, y=7.4)
    q.build()


def mid(K):
    """the front along the canal: quay edge at line 149, feet of the houses at 143, water from 158 down"""
    _air(K, 1.3, 9.)
    sp.sea(K, 126, near=402, c='#1a7f86', far='#4f9f9c', deep='#0c4e58', spark='#d8f2e4', shine=.0, dash=.35, mirror=.46, wave=.8)
    q = G('quay')
    sp.quay(q, X(512), K.rng, .62, y=7.5)
    q.build()
    st = sk.Strip(K, 4, .62)
    row = [(31, 62, 44, 'bell', '#e2a84e', {}), (90, 56, 58, 'step', '#c8705a', {}), (156, 76, 66, 'eaves', '#ecdcb4', {}), (222, 56, 36, 'neck', '#8fae88', dict(hoist='barrel', shop=False)),
           (612, 58, 60, 'spout', '#d9785e', {}), (668, 54, 42, 'step', '#e8c48c', {}), (722, 54, 70, 'flat', '#7fa8a6', {}),
           (898, 56, 50, 'bell', '#dcb09a', dict(hoist='piano')), (950, 48, 66, 'eaves', '#b9574a', {}), (999, 50, 38, 'step', '#a9b98c', {})]
    for x, w, top, kind, c, o in row:
        st.at(x, sp.gable_house, w=w, top=top, kind=kind, c=c, y=8.2, **o)
    st.at(410, sp.market_hall, w=236, top=44, y=8.4)
    st.at(556, sp.clock_tower, w=36, top=2, y=8.5)
    st.at(808, sp.hoist_house, w=106, top=46, y=8.3, label='BELL & SONS CHANDLERS', c='#b0604a')
    st.at(272, sk.trees, w=40, h=1.6, y=8.1, k=.62, c=('#4f8f52', '#a4c060'))
    st.at(400, sp.parasols, w=150, n=4, y=7.75)
    st.at(700, sp.parasols, w=60, n=2, y=7.75)
    st.at(300, sp.workboat, w=110, kind='barge', y=6.4)
    st.at(860, sp.workboat, w=70, kind='trawler', y=6.5, label='TWO SISTERS')
    st.at(560, sp.workboat, w=104, kind='ferry', y=6.0)
    st.at(760, sp.masts, w=60, n=3, y=6.7)
    st.at(60, sk.washing, w=60, top=100, y=8.0)
    st.build()
