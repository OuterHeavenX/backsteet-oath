"""Canal Market: late on a summer afternoon, gold and teal. High sun from the upper left, clear shadows, washed colours, sea air.

There is a second hour, quarter past one on a warm night without wind: the market sleeps, the water does not. Every lamp lies on the canal as a long
trembling stripe (kit.water.trail), and that is the brightest thing in the picture. The game asks for it with requires='night'.

    MOODS = dict(night=dict(requires='night', LAYERS=canal_market.pick('sky', 'far', hour='night')))    # in a room file; light, LOOK, META come from here
    canal_market.fall(K, awake=(543,))      # first line of build(): puts the kits to sleep, awake = the windows where somebody is up
    if K.asleep: ...                        # and what the room itself does differently at night"""
from scn import core, geo, rig
from scn.all import *
from scn.skypaint import Sky
from kit import skyline as sk, skyport as sp
from kit import art2d, water as wt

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


def night(K):
    """moonlight from the upper left, deep blue green air, and under every lamp post of the room a wide warm pool on the ground, soft enough to fight in"""
    rig.sky('#2458a8', '#2f8496', '#24505c', .66)
    rig.sun((.62, .74, -1.25), 1.15, '#a4d6f0', 5.)
    for p in K.data.get('props', []):
        if p['type'] == 'lamp_post':
            pool(p['x'])


def pool(u, y=250, power=1900, color='#ffb45c', wide=96, high=6.4):
    """a warm pool of lamplight on the ground around screen point (u, y); it touches the ground, not the walls"""
    o = geo.light('SPOT', (X(u), D(y), high), power, color, .5, (0, 0, 0), spot=wide)
    o.visible_glossy, o.data.spot_blend = False, 1.
    return o


def fall(K, awake=()):
    """first line of a room's build(): at night the kits put out shops and most bulbs, rope tarpaulins over the stalls and send everybody home"""
    K.asleep, K.awake = K.mood == 'night', awake
    return K.asleep


def moon(K, x, y, r=9., parallax=.05):
    """the moon, a day before it is full. It hangs in every room by itself, so that it can stand over its road on the water"""
    d = 14.
    with geo.grab() as o:
        sp.halo(X(x), Z(y, d), r * 4.6 / core.S, '#9fd8dc', .34, d, 1.9)
        sp.halo(X(x), Z(y, d), r * 2. / core.S, '#ffe9b8', .55, d - .02, 1.5)
        q = geo.card(_moon(), X(x), Z(y, d), 2 * r / core.S, 2 * r / core.S * 1.05, y=d - .04, glow=1.5, name='moon noink flat')
        q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    K.sprite('moon', 'drift', x, y, o, to=[0, 0], period=60., parallax=parallax)


@art2d.cached
def _moon(q=240):
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGB', (q, q), '#ffeec4')
    d = ImageDraw.Draw(im)
    for x, y, a, b in ((.36, .34, .17, .13), (.58, .28, .11, .09), (.62, .52, .15, .12), (.34, .60, .12, .15), (.52, .74, .13, .07), (.24, .46, .06, .06)):
        d.ellipse(((x - a) * q, (y - b) * q, (x + a) * q, (y + b) * q), fill='#ecd09a')
    im = im.filter(ImageFilter.GaussianBlur(5))
    m = Image.new('L', (q, q), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((3, 3, q - 4, q - 4), fill=255)
    s_ = Image.new('L', (q, q), 0)                                                  # a day before full: a thin rest of shadow at the right
    ImageDraw.Draw(s_).ellipse((-26, -8, q - 22, q + 7), fill=255)
    m = Image.composite(m, Image.new('L', (q, q), 0), s_).filter(ImageFilter.GaussianBlur(1.4))
    im.putalpha(m)
    return im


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


def _dark(name, parallax, veil=None, **look):
    """the same layer at night: canal_market_<name>_night.webp, painted by <name>_night()"""
    base, mine = dict(LOOK), NIGHT_LOOK
    globals()['LOOK'] = mine                                                      # _layer works out the haze with the LOOK of its hour
    try:
        d = _layer(name + '_night', parallax, veil, **look)
    finally:
        globals()['LOOK'] = base
    return dict(d, name=name, fn=name + '_night')


NIGHT_LOOK = dict(exposure=1.16, white=6.0, sat=1.12, contrast=1.05, lift='#071a26', gain='#fffaf0', shadow_tint='#15566e', light_tint='#ffcc88', tint=.12, bloom=.60, bloom_at=1.15, ink='#0a1720')
NIGHT_LAYERS = [
    _dark('sky', .05),
    _dark('far', .2, '#1f5c74', exposure=1.15, haze=.58, haze_from=-2., haze_to=15., paint=.7, ink_a=.30, bloom=.6),
    _dark('mid2', .4, '#194a64', exposure=1.08, haze=.42, haze_from=-2., haze_to=14., ink_a=.5, bloom=.6),
    _dark('mid', .62, '#143c54', exposure=1.08, haze=.20, haze_from=0., haze_to=14., ink_a=.75, bloom=.6),
]


def pick(*names, hour='day'):
    """LAYERS = canal_market.pick('sky', 'far') in a room that looks out on the open sea: only these layers"""
    return [q for q in (LAYERS if hour == 'day' else NIGHT_LAYERS) if q['name'] in names]


MOODS = dict(night=dict(
    light=night, LOOK=NIGHT_LOOK, LAYERS=NIGHT_LAYERS,
    META=dict(rim=dict(color='#ffd08a', dir=[-.2, .6], strength=.50), cast_shadow=dict(dir=[.1, .3], alpha=.16),
              grade=dict(lift='#04101a', gain='#fff8ea', saturation=1.05, contrast=1.03, vignette=.20),
              clouds=dict(META['clouds'], density=1, count=3, y=[2, 44], speed=[.8, 1.8], tint='#2c6480', alpha=.55)),
    LIGHTMAP=dict(level=.88, floor=.66, tint=(1.0, 1.0, 1.0))))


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


# ---------------------------------------------------------------------------------------------- the same view after midnight
def sky_night(W, y0, y1, den):
    s = Sky(W, y0, y1, den, 12)
    s.grade([(-28, '#0a2148'), (10, '#0e3058'), (46, '#15486c'), (80, '#1f6880'), (108, '#358a90'), (124, '#5aa598'), (150, '#3f8c8c'), (260, '#1c5666')])
    s.stars(150, 92, '#fff2d8', .14)
    s.glow(300, 126, 330, 52, '#ffc878', .30)                                     # the town never gets quite dark
    s.glow(780, 126, 260, 44, '#ffb870', .22)
    s.streaks(-6, 60, '#5fa8b8', .26, (2, 12), .40, .30, .12)
    v = dict(veil='#2f7484', rim='#86bcc0')
    sp.cumulus(s, 905, 116, 270, 58, '#3f7f92', '#1b4d68', '#2a667c', **v)
    sp.cumulus(s, 250, 116, 320, 74, '#47889a', '#194964', '#2a667c', towers=[(-.12, 1., .26), (.28, .70, .24), (-.52, .46, .24)], **v)
    s.haze(100, 150, '#6fb0a0', .34)
    return s.done()


def _dark_air(K, k=.62, sunp=1.2):
    rig.sky('#1f4f9c', '#2f8496', '#1c4654', k)
    rig.sun((.62, .74, -1.2), sunp, '#a4d6f0', 4.)


BLACK = dict(c='#0c3e48', far='#226672', deep='#051c26', spark='#4c9298')          # the canal and the harbor without the sun


def far_night(K):
    """the open water at night: riding lights, the works over there that never sleep, the lighthouse, the long bridge like a string of beads"""
    _dark_air(K)
    sp.sea(K, 118, shine=0., sx=300, sw=8., dash=.26, mirror=.26, **BLACK)
    st = sk.Strip(K, 31, .30)
    st.at(135, sp.hillside, w=330, top=96, y=11.1, lit=.16, green=('#2f5a50', '#48765a'), ground='#2f5a50')
    st.at(128, sp.ironworks, w=170, top=58, y=10.9, k=.34, glow=1.3)
    st.at(452, sk.wheel_, top=95, k=.16, y=11.6, lit=False, spokes=12, c='#3f6a7a', cars=('#4a5a6a',))
    st.at(498, sk.coaster, top=104, w=74, k=.2, y=11.6, c='#3f6a7a', rail='#4a5a6a')
    st.at(470, sp.hillside, w=190, top=110, y=11.3, k=.2, lit=.12, green=('#2f5a50', '#48765a'), ground='#2f5a50')
    st.at(334, sp.freighter, w=126, y=10.2, lit=.45)
    st.at(640, sp.breakwater, w=190, y=9.6, k=.42, beacon='#ff5040')
    st.at(592, sp.lighthouse, top=56, y=9.7, k=.42, power=5.)
    st.at(880, sp.arch_bridge, top=84, deck=104, span=92, n=3, y=9.6, k=.36)
    for u, w, y in ((236, 17, 8.6), (560, 14, 9.0), (742, 26, 6.6), (60, 24, 6.2)):
        st.at(u, sp.sailboat, w=w, y=y, sails=False)
    st.at(410, sp.buoy, y=5.4, k=.4)
    st.build()
    sp.halo(X(592), Z(60, 9.4), 1.5, '#ffe0a0', .85, 9.4, 1.8)
    z = sp.WL
    for u, y, l, w, c in ((592, 124, 58, 9, '#ffd078'), (640 + 90, 125, 26, 5, '#ff5a40'), (100, 121, 44, 9, '#ff9a4a'), (128, 121, 52, 10, '#ff9040'), (160, 121, 40, 8, '#ff9a4a'), (300, 122, 34, 6, '#ffd890'),
                         (334, 122, 40, 7, '#ffd890'), (366, 122, 30, 5, '#ff7050'), (410, 141, 26, 5, '#70ffa8'), (782, 124, 30, 5, '#ffcf80'), (834, 124, 34, 5, '#ffcf80'), (880, 124, 32, 5, '#ffcf80'),
                         (926, 124, 36, 5, '#ffcf80'), (972, 124, 30, 5, '#ffcf80')):
        wt.trail(u, y, y + l, w, c, z=z)


def mid2_night(K):
    """the old town asleep: roofs against the haze, a few people who read, one clock"""
    _dark_air(K)
    st = sk.Strip(K, 9, .44)
    st.row(sp.gable_house, (40, 62), y=8.4, k=.44, gaps=.16, gap=(6, 26), top=[58, 72, 50, 66, 80, 62], lit=.09, boxes=.1, shop=False, back=[0, 0, .5])
    st.at(330, sp.dome_church, top=-6, w=150, y=9.6, k=.5)
    st.at(706, sk.tank, y=9.3, z=sk.ztop(66, 9.3), k=.5, label='7')
    st.at(860, sp.masts, w=120, n=7, y=6.6, k=.44)
    st.at(560, sk.trees, w=90, h=1.5, y=8.2, k=.5, c=('#2f5f4c', '#4f8058'))
    st.at(512, sp.quay_lamps, w=1024, n=7, y=7.5, k=.44, kind='globe', z=0., glow=.8)
    st.build()
    q = G('quay2')
    sp.quay(q, X(512), K.rng, .44, y=7.4)
    q.build()


LAMPS = [38, 126, 208, 300, 378, 452, 520, 596, 676, 752, 846, 930, 992]           # the lamps along the canal front


def mid_night(K):
    """the front along the canal: thirteen lamps, and what they do to the water"""
    _dark_air(K, .62, 1.3)
    sp.sea(K, 126, near=402, shine=.0, dash=.22, mirror=.28, wave=.6, **BLACK)
    q = G('quay')
    sp.quay(q, X(512), K.rng, .62, y=7.5)
    q.build()
    st = sk.Strip(K, 4, .62)
    row = [(31, 62, 44, 'bell', '#e2a84e', {}), (90, 56, 58, 'step', '#c8705a', {}), (156, 76, 66, 'eaves', '#ecdcb4', {}), (222, 56, 36, 'neck', '#8fae88', dict(hoist='barrel', shop=False)),
           (612, 58, 60, 'spout', '#d9785e', {}), (668, 54, 42, 'step', '#e8c48c', {}), (722, 54, 70, 'flat', '#7fa8a6', {}),
           (898, 56, 50, 'bell', '#dcb09a', dict(hoist='piano')), (950, 48, 66, 'eaves', '#b9574a', {}), (999, 50, 38, 'step', '#a9b98c', {})]
    for x, w, top, kind, c, o in row:
        st.at(x, sp.gable_house, w=w, top=top, kind=kind, c=c, y=8.2, lit=.10, **dict(o, shop=False))
    st.at(410, sp.market_hall, w=236, top=44, y=8.4, time=(1, 15), lamp=.05)
    st.at(556, sp.clock_tower, w=36, top=2, y=8.5, time=(1, 15), lit=True)
    st.at(808, sp.hoist_house, w=106, top=46, y=8.3, label='BELL & SONS CHANDLERS', c='#b0604a', lit=.05, night=True)
    st.at(272, sk.trees, w=40, h=1.6, y=8.1, k=.62, c=('#2f5f4c', '#4f8058'))
    st.at(300, sp.workboat, w=110, kind='barge', y=6.4)
    st.at(860, sp.workboat, w=70, kind='trawler', y=6.5, label='TWO SISTERS', lit=.6)
    st.at(560, sp.workboat, w=104, kind='ferry', y=6.0)
    st.at(760, sp.masts, w=60, n=3, y=6.7)
    st.at(60, sk.washing, w=60, top=100, y=8.0)
    for u in LAMPS:
        st.at(u, sp.quay_lamps, w=1, n=1, y=7.62, kind='globe', glow=.95, h=1.25)
    st.build()
    for i, u in enumerate(LAMPS):
        geo.light('POINT', (X(u), 7.35, 1.25), 55, '#ffb860', .1).visible_glossy = False
        wt.trail(u, 152, 212 + 9 * (i % 3), 15 + 3 * (i % 2), z=sp.WL, e=4.2)
    wt.trail(858, 162, 206, 8, '#ff5a44', z=sp.WL)                                # the trawler's red mast lamp
    wt.trail(556, 172, 214, 9, '#ffe9b0', a=.6, z=sp.WL)                          # the lit clock
