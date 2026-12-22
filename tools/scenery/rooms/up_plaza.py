"""Greyline Plaza: the black mirror.

The picture: a floor of black granite under a skin of water, at the edge of a hill where the world stops. Station, flags, pavilion, jets, a steel moon and
the foot of the tower stand on their own heads in it, and so does everybody who walks here. To the left low and polite, to the right a cliff.
The light: the last cobalt of the sky from the left, a breath of apricot over the edge, cold white slots in the paving nobody can find the lamp of. One place
is warm, and nobody has invited it: the brick wall with the kitchen hatch.
`late` (Tess has the switchboard): the fountain is off and still, the slots are out, half the tower sleeps; steam and light only at DELIVERIES, and
in the dark pavilion the smallest light of the whole quarter: the truck in LOADING BAY 4 has its headlamps on.
`act4_done`: children in the fountain, their shoes on the rim, a paper boat; `toy_pier`: somebody has put a pier on the model.

Small stories
* Six flags, one flag. They turn together in the same second.
* WET STONE. PLEASE HOVER. Beside it the machine that brushes shoes: SOLES ONLY.
* The Grand Crescent: a white city, people without faces, and where Kettle Street is a grey ramp, LOADING BAY 4. PLEASE DO NOT BREATHE ON THE FUTURE;
  just there, at the height of a child, somebody has breathed on it and drawn a small house. On the roof spikes against pigeons, and a nest built of them.
* The coin telescope: THE VIEW IS EXTRA.
* The fountain: NO WISHING. The basin is full of coins; the net and the bucket for the wishes stand beside it. Late: THE WATER WENT HOME.
  After the end the children have crossed out the NO.
* A young tree in a corset of steel. One branch got out: it grows towards the kitchen.
* SOUP. STILL SOUP. From the door a wet wheel track with drops of soup wobbles across the whole plaza: one wheel has opinions.
* The steel moon behind the pond: UNTITLED. PAID FOR. A pigeon has understood it.
* The hedge is clipped to a sales chart: growth. (projected). The gardener's ladder still leans on the last quarter, golf balls stick in all of them.
* On the tower a man cleans windows; one of them smiles now."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import uptown
from kit import art2d
from kit import marble as ms
from kit import props_a4
from kit import skyport as sp
from kit import skyworks as sw
from kit import street as st
from kit.arch import *
from scn import geo
from scn.all import *
from scn.shade import Sh, cached

PREVIEW = ['nico', 'desk_brawler', 'tess', 'desk_heavy', 'mara']
LOOK = dict(uptown.LOOK)
META = dict(uptown.META)
LIGHTMAP = dict(uptown.LIGHTMAP, level=.86, floor=.60)
LAYERS = uptown.pick('blue', 'sky', 'city_below', 'cloud')
FIRM, CAPS, HAND, COLD, KITCHEN = ms.FIRM, ms.CAPS, ms.HAND, ms.COLD, ms.KITCHEN
NAVY, PAPER = '#26304a', '#f4f6fa'
STATES = dict(act4_done=dict(region=(744, 1132, 78, 316), requires='act4_done', moods=(None,)),
              toy_pier=dict(region=(536, 610, 142, 266), requires='act4_done', moods=(None,)))


def late(K):
    return K.mood == 'late'


def back_light(k, c):
    """what is left of the day comes over the edge and draws the upper rims"""
    o = sun((.35, -.90, -.34), k, c, 12.)
    o.visible_glossy = False


def light(K):
    uptown.light(K, 1., .95)
    back_light(1.1, '#ffc49a')


def light_late(K):
    uptown.light_late(K, 1., .85)
    back_light(.35, '#b080ff')
    for u, y, w in ((1228, 262, 330), (1180, 250, 160)):              # the open kitchen reaches far over the wet stone
        o = geo.light('AREA', (X(u), D(236), 2.7), w, KITCHEN, 1.2)
        o.visible_glossy = False
        geo.aim(o, (X(u), D(y + 30), 0.))


MOODS = dict(late=dict(uptown.HOURS['late'], requires='a4_bell_out & !act4_done', light=light_late, LAYERS=uptown.pick('late', 'sky', 'city_below', 'cloud'),
                       LIGHTMAP=dict(uptown.LATE_MAP, floor=.72), STATES={}))


class own:
    """a part with its own dice, so that a state or an hour cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


# ================================================================================================= helpers and pictures
def words(t, x, z, h, c=NAVY, y=-.02, font=CAPS, width=None, e=None):
    return geo.text(t, x, z, h, emit(c, *e) if e else flat(c, .5), font, y=y, ext=.003, bev=0, name='t sharp', width=width)


def sign(g, u, y, rows, w=1.0, h=.46, top=1.12, c=PAPER, ink=NAVY, font=CAPS, post=True):
    """a polite sign on a steel post: rows of words that can be read from the other side of the plaza"""
    x, d, t = X(u), D(y), ms.tin()
    if post:
        g.lathe([(.17, 0), (.175, .015), (.03, .04), (.02, .07), (.02, top - .02)], x, d + .1, 0, t, 18)
    g.box(x - w / 2 - .025, x + w / 2 + .025, d + .03, d + .07, top - h - .025, top + .025, t)
    g.box(x - w / 2, x + w / 2, d + .02, d + .03, top - h, top, flat(c, .5))
    for i, r in enumerate(rows):
        q = h / len(rows)
        words(r, x, top - (i + .5) * q, q * .66, ink, d + .015, font, min(w * .90, len(r) * q * .40))


@art2d.cached
def breath_png(w=220, h=200):
    """breath on glass, and what a finger drew into it: a house with smoke, a sun, a nose"""
    a = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(a)
    d.ellipse((26, 26, w - 26, h - 24), fill=165)
    a = a.filter(ImageFilter.GaussianBlur(15))
    d = ImageDraw.Draw(a)
    d.line([(66, 146), (66, 98), (98, 70), (130, 98), (130, 146), (66, 146)], fill=8, width=8, joint='curve')
    d.line([(90, 146), (90, 118), (106, 118), (106, 146)], fill=8, width=7)
    d.line([(118, 82), (118, 60), (126, 52), (120, 42)], fill=8, width=6)
    d.ellipse((150, 62, 176, 88), outline=8, width=7)
    im = Image.new('RGBA', (w, h), '#eef6ff')
    im.putalpha(a)
    return im


@art2d.cached
def smile_png(w=200, h=160):
    """soap on a window, and a face in it"""
    a = Image.new('L', (w, h), 0)
    d, r = ImageDraw.Draw(a), random.Random(4)
    for _ in range(80):
        x, y, q = r.uniform(12, w - 12), r.uniform(12, h - 12), r.uniform(12, 28)
        d.ellipse((x - q, y - q, x + q, y + q), fill=r.randrange(150, 215))
    a = a.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(a)
    for x in (72, 128):
        d.ellipse((x - 9, 40, x + 9, 66), fill=0)
    d.arc((48, 36, 152, 126), 20, 160, fill=0, width=13)
    im = Image.new('RGBA', (w, h), '#f4faff')
    im.putalpha(a)
    return im


@art2d.cached
def fair_png(w=260, h=200):
    """the cook's daughter has drawn what one sees from up here: a pier with a wheel"""
    im = Image.new('RGBA', (w, h), '#f6f0dc')
    d, r = ImageDraw.Draw(im), random.Random(6)
    for i in range(16):
        d.line((8, 160 + i * 2.4, w - 8, 158 + i * 2.4 + r.uniform(-3, 3)), fill='#4a8ad0', width=3)
    d.line((24, 142, w - 20, 138), fill='#8a5a34', width=10)
    for x in range(40, w - 20, 32):
        d.line((x, 142, x + 3, 172), fill='#8a5a34', width=6)
    d.ellipse((132, 22, 232, 122), outline='#e0483a', width=8)
    for i in range(4):
        a = i * math.pi / 4 + .2
        d.line((182 - 48 * math.cos(a), 72 - 48 * math.sin(a), 182 + 48 * math.cos(a), 72 + 48 * math.sin(a)), fill='#e0483a', width=4)
    d.line((182, 72, 156, 138), fill='#3a6ab0', width=6)
    d.line((182, 72, 210, 138), fill='#3a6ab0', width=6)
    d.polygon([(44, 100), (76, 66), (108, 100)], fill='#f0b83c')
    d.rectangle((52, 100, 100, 138), outline='#d86a9a', width=7)
    d.ellipse((14, 12, 48, 46), fill='#f8c840')
    d.ellipse((126, 4, 138, 16), fill='#e08aa8')
    return im


@art2d.cached
def wishing_png(done=False, w=330, h=110):
    im = Image.new('RGBA', (w, h), '#f4f6fa')
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, w - 5, h - 5), outline='#26304a', width=5)
    d.text((w / 2, h / 2), 'NO WISHING', font=art2d.fit(d, 'NO WISHING', CAPS, w * .88, 92), fill='#26304a', anchor='mm')
    if done:                                                          # red crayon, held in a fist
        for a in ((20, 26, 92, 88), (18, 84, 94, 24), (22, 56, 94, 50)):
            d.line(a, fill='#e0402c', width=10)
    return im


@art2d.cached
def gone_png(w=320, h=124):
    """a sheet of kitchen paper pinned over the enamel"""
    im = Image.new('RGBA', (w, h), '#f2e8cc')
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('THE WATER', 'WENT HOME.')):
        d.text((w / 2, 34 + i * 54), t, font=art2d.fit(d, t, HAND, w * .92, 54), fill='#5a2430', anchor='mm')
    for x in (12, w - 13):
        d.ellipse((x - 6, 6, x + 6, 18), fill='#c8402c')
    return im


@cached
def blackwater(c='#171924', w=1.8, d=5.2):
    """polished granite slabs under a skin of water: a clear mirror at the wall that melts only slowly towards the viewer"""
    s = Sh('blackwater')
    uv, base = s.uv(), lin(c)
    r, j = s.bricks(uv, w, d, .012, .5, .2)
    n, f = s.noise(uv, .45, 4, .55), s.noise(uv, 38., 2, .8)
    col = s.mix(r, [q * .72 for q in base], [q * 1.45 for q in base])
    col = s.mix(.25, col, s.times(col, s.mix(f, (.5,) * 3, (1.7,) * 3)))
    col = s.mix(s.mul(j, .75), col, [q * .3 for q in base])
    film = s.smooth(n, .40, .22)                                      # islands that are only damp
    away = s.smooth(s.xyz(s.pos())[1], -1.5, -14.)
    rough = s.add(s.mixf(film, .045, .20), s.mul(away, .085))
    u = s.xyz(uv)
    rip = s.noise(s.vec(u[0], s.mul(u[1], .35)), 4., 2)
    return s.pbr(col, rough, spec=.38, normal=s.bump(s.sub(s.mul(rip, .22), s.mul(j, .5)), .035, .012))


# ================================================================================================= the floor
def floor(K):
    g = G('ground')
    g.box(X(-120), X(K.W + 120), D(404), .3, -.4, 0, blackwater())
    g.box(X(1300), X(1500), .3, 4.9, -.4, 0, ms.black('#2a2d3c', .55))            # the terrace of the moon
    g.build()
    ms.mirror_sky(K)
    K.puddle(0, 216, K.W, 128, .30)
    g, t = G('bands noink flat'), ms.black('#2b2f40', .14)
    for u in (296, 730, 1142, 1450, 1694):                            # narrow bands of a paler granite between the parts of the plaza
        g.quadz(X(u - 5), X(u + 5), D(400), D(221), .003, t)
    g.quadz(X(-120), X(K.W + 120), D(352.4), D(350.2), .004, ms.black('#3a4056', .3))
    g.build()
    # wheel track with soup: from DELIVERIES to the Atrium
    r, wet, g = random.Random(12), stone('#2c3040', .46, .1, .2, False, .02), G('track noink flat')
    way = [(1240 + 12 * i, 224 + 38 * min(1, i / 9) ** .7 + 4.5 * math.sin(i * .62) * min(1, i / 8)) for i in range(57)]
    ms._ribbon(g, way, .0, .55, .005, wet)
    ms._ribbon(g, [(u + 3, y + 6.5 + .8 * math.sin(i * 2.3)) for i, (u, y) in enumerate(way)], .0, .42, .005, wet)
    soup = flat('#8c5630', .25)
    for i in range(13):
        u, y = way[3 + i * 4]
        g.lathe([(r.uniform(.035, .085), 0), (0, .004)], X(u + r.uniform(-5, 5)), D(y + r.uniform(1, 6)), .007, soup, 10)
    g.build()


# ================================================================================================= x 0..290: you have arrived
def arrival(K):
    n = len(K.glows)
    with grab() as o:
        ms.station(K, 0, 290, 'upper')
    if late(K):                                                       # the last car has gone, only the night light in the hall is on
        geo.switch(o)[0]()
        del K.glows[n:]
        ms.bulb(X(174), 1.6, 1.9, 26, '#8fa0ff', .3)
    ms.flags(K, (40, 88, 136, 184, 232, 280), top=22)
    living('passenger', 'townd', X(174), 1.3, 0., anim='idle', n=4, fps=3, clip=(156, 192, 153, 206), wait=[2, 5], dress=4, k=.96)
    g = G('arrival')
    g.box(X(186), X(196), 1.2, 1.5, 0, .42, wood('#8a5a3a'))
    sign(g, 128, 217.5, ('WET STONE.', 'PLEASE HOVER.'), 1.42, .62, 1.22)
    # the brush for shoes
    x, d, t = X(62), D(217), ms.tin()
    g.box(x - .46, x + .46, d + .02, d + .42, 0, .10, ms.black())
    g.box(x - .42, x + .42, d + .22, d + .42, .10, .50, t)
    for s_ in (-1, 1):
        g.box(x + s_ * .43 - .03, x + s_ * .43 + .03, d + .02, d + .42, .10, .56, t)
    g.box(x - .46, x + .46, d + .20, d + .42, .50, .56, t)
    g.tube([(x + .40, d + .36, .5), (x + .40, d + .36, 1.10), (x - .40, d + .36, 1.10), (x - .40, d + .36, .5)], .022, ms.gilt(), 8)
    g.box(x - .40, x + .40, d + .33, d + .35, .74, 1.04, flat(PAPER, .5))
    words('SOLES ONLY', x, .89, .20, NAVY, d + .325, CAPS, .70)
    g.build()
    obs = []
    for i in range(3):
        q = G('brush noink')
        for s_, c in ((-.20, '#2a2430'), (.20, '#a8743c')):
            q.lathe([(.13, -.16), (.15, -.12), (.15, .12), (.13, .16), (0, .16)], x + s_, d + .12, .27, flat(c, .9), 16)
            for k in range(6):
                v = (k + i / 3) / 6 * math.pi
                q.box(x + s_ - .15 * math.cos(v) - .012, x + s_ - .15 * math.cos(v) + .012, d - .035, d - .03, .15, .39, flat(shade(c, .35), .9))
        obs.append(q.build())

    def pose(k):
        for j, o in enumerate(obs):
            o.hide_render = j != k
    if late(K):
        pose(0)
    else:
        K.anim('brush', (44, 80, 200, 216), 3, 10, pose, wait=[2, 6], runs=8)


# ================================================================================================= x 300..700: the future
def resident(g, x, d, k=1., lady=False, pram=False):
    """a life-size person of plaster, as the model has them: a body, a head, nothing on it"""
    m, z = flat('#f4f6fc', .5), .15
    if lady:
        g.lathe([(.10, 0), (.10, .45 * k), (.27, .46 * k), (.16, .98 * k), (.20, 1.28 * k), (.07, 1.42 * k), (.06, 1.50 * k)], x, d, z, m, 20)
    else:
        for s_ in (-.09, .09):
            g.tube([(x + s_, d, z), (x + s_ * .9, d, z + .80 * k)], [.065, .085], m, 10)
        g.lathe([(.17, .76 * k), (.18, 1.0 * k), (.23, 1.34 * k), (.08, 1.46 * k), (.06, 1.54 * k)], x, d, z, m, 20)
    g.ball(x, d, z + 1.66 * k, .135, m, 18, rz=.165)
    for s_ in (-1, 1):
        e = (x + .42, z + .92 * k) if pram else (x + s_ * .26, z + .74 * k)
        g.tube([(x + s_ * .20, d - .03, z + 1.30 * k), (x + s_ * .27, d - .05, z + 1.04 * k), (e[0], d - .12, e[1])], [.055, .05, .04], m, 8)
    if pram:
        q = x + .78
        g.slab([(q - .30, z + .42), (q + .26, z + .42), (q + .34, z + .72), (q - .34, z + .72)], d - .24, d + .14, m)
        g.ring(q + .04, 0, z + .72, 0., .32, d - .24, d + .14, m, 20, 0, math.pi * .55)
        g.tube([(q - .30, d - .12, z + .66), (q - .42, d - .12, z + .92)], .022, m, 6)
        for w_ in (-.2, .2):
            g.ring(q + w_, 0, z + .17, .10, .15, d - .26, d - .22, m, 18)


def valve(K):
    """the brass valve between station and pavilion: Mara gives it half a turn in passing and the fountain coughs (velvet.gd)"""
    g, x, d, brass, red = G('valve'), X(297), D(222), flat('#e0a63c', .28, .6), flat('#c8382e', .4)
    g.tube([(x, d + .05, 0.), (x, d + .05, .52)], .048, ms.tin(), 10)
    g.tube([(x, d + .05, .28), (x, d + .60, .28)], .038, ms.tin(), 8)
    g.lathe([(.09, 0), (.09, .025), (.055, .045)], x, d + .05, 0., ms.tin(), 14)
    g.lathe([(.072, 0), (.082, .04), (.082, .10), (.06, .13), (0, .13)], x, d + .05, .46, brass, 14)
    g.ring(x, 0, .58, .128, .165, d - .065, d - .035, red, 24)
    for i in range(4):
        v = .5 + i * math.pi / 2
        g.tube([(x, d - .05, .58), (x + .135 * math.cos(v), d - .05, .58 + .135 * math.sin(v))], .015, red, 5)
    g.lathe([(.028, 0), (.028, .025), (0, .03)], x, d - .075, .565, brass, 10)
    g.build()


def future(K):
    ms.pavilion(K, 300, 700, toy=K.state == 'toy_pier')
    g, t = G('future'), ms.tin()
    sign(g, 624, 217.5, ('PLEASE DO NOT', 'BREATHE ON', 'THE FUTURE'), 1.12, .74, 1.36)
    geo.card(breath_png(), X(653), 1.34, .98, .90, y=.045, glow=.35, name='card noink')
    zt = Z(127, -.35)                                                 # spikes along the edge of the roof, and who lives in them
    for i in range(132):
        u = 296 + i * 3.1
        if not 418 < u < 436:
            g.tube([(X(u), -.12, zt), (X(u + (1.2 if i % 2 else -1.2)), -.12, zt + .17)], .009, t, 3, False)
    x, r = X(427), random.Random(8)
    for i in range(46):
        a = r.uniform(0, 6.28)
        g.tube([(x + .28 * math.cos(a), -.1 + .14 * math.sin(a), zt + r.uniform(.02, .16)), (x + .30 * math.cos(a + .9), -.1 + .14 * math.sin(a + .9), zt + r.uniform(.02, .20))], .010, t if i % 3 else wood('#8a6a48'), 3, False)
    st.pigeon(g, 427, -.12, zt + .10)
    resident(g, X(350), 1.5, 1.04)
    resident(g, X(367), 1.8, .98, True)
    sign(g, 359, 211.0, ('YOU,', 'LATER.'), .86, .52, .74)
    # a card on the chair of the man who explains it
    q = X(300) + 1.0
    g.box(q - .19, q + .19, 1.12, 1.13, .68, 1.02, flat(PAPER, .6))
    for i, w in enumerate(('ALREADY', 'EXPLAINED')):
        words(w, q, .93 - .15 * i, .10, NAVY, 1.115, CAPS, .33)
    g.build()
    if late(K):                                                       # nobody has switched it off
        x, d, z = X(500) + X(200) * .5 - X(200) * .23 + .24, .85, .66
        with grab() as o:
            g = G('headlamps noink')
            for s_ in (.45, .53):
                g.ball(x + .235, d + s_, z + .08, .026, emit('#ffd890', 9, 5), 8)
            g.build()
            ms.bulb(x + .45, d + .40, z + .16, 6, '#ffc870', .04)
        K.flicker('truck', (540, 606, 160, 196), o, 'blink', period=2.4, duty=.6)
        K.glow(U(x + .4), SY(z, d) - 3, 24, '#ffc870', .20, link='truck')


# ================================================================================================= x 700..1150: water
def view(K):
    g = G('telescope')
    props_a4.p_telescope(g, X(716), D(217), {})
    g.build()
    g = G('extra')
    sign(g, 741, 217.5, ('THE VIEW', 'IS EXTRA.'), .92, .56, 1.20)
    g.build()


def child(name, who, u, k, anim, dress, d=.35, flip=False, live=True, fps=5):
    z = .34
    if live:
        living(name, who, X(u), d, z, anim=anim, n=6, fps=fps, k=k, dress=dress, flip=flip)
    else:
        person(who, X(u), d, z, anim=anim, i=2, k=k, dress=dress, flip=flip)


def water(K):
    done, L = K.state == 'act4_done', late(K)
    a0 = len(K.anims)
    ms.fountain(K, 760, 1120, groups=3 if done else 4, boat=done, apart=True)
    if done:                                                          # jets with children between them are other pictures
        for q in K.anims[a0:]:
            q['name'] = 'play_' + q['name']
    g, r, au = G('wishes'), random.Random(21), flat('#f0b848', .3, .4)
    gold = emit('#ffcf5a', 1.2, 1.1) if not L else flat('#c89a48', .3)
    for i in range(54):                                               # forbidden, and done all the same
        g.lathe([(.055, 0), (.055, .008), (0, .008)], X(r.uniform(768, 1112)), r.uniform(-.06, .5), .504, gold, 9)
    x, d = X(940), -.10
    for s_ in (-.50, .50):
        g.tube([(x + s_, d + .03, .48), (x + s_, d + .03, .70)], .02, ms.tin(), 6)
    g.box(x - .74, x + .74, d + .0, d + .035, .62, 1.10, ms.tin())
    geo.card(wishing_png(done), x, .86, 1.42, .46, y=d - .004, glow=.15, name='card sharp')
    if L:
        geo.card(gone_png(), x, .855, 1.34, .52, y=d - .03, rot=-.035, glow=.32, name='card sharp')
    x, d = X(1106), D(217.5)                                          # net and bucket of the man who takes the wishes out
    g.lathe([(.15, 0), (.20, .34), (.21, .35), (.19, .34), (.17, .30), (0, .30)], x, d + .1, 0, ms.tin(), 18)
    for i in range(16):
        v = r.uniform(0, 6.28)
        g.lathe([(.035, 0), (.035, .01), (0, .01)], x + .12 * math.cos(v), d + .1 + .1 * math.sin(v), .31 + .004 * i, au, 8)
    g.tube([(x - .30, d + .06, .02), (x - .62, d + .20, 1.72)], .016, wood('#b08a58'), 6)
    g.ring(x - .67, 0, 1.92, .17, .195, d + .19, d + .21, ms.tin(), 20)
    for i in range(5):
        g.tube([(x - .82 + .075 * i, d + .2, 1.98), (x - .72 + .035 * i, d + .2, 1.62)], .006, flat('#dfe6f2'), 3, False)
    if done:
        shoes = ('#e8503c', '#f0b83c', '#4aa0b8', '#7a58b0', '#58a858')
        for i, c in enumerate(shoes):                                 # five pairs on the rim, one shoe has fallen
            q = X(806 + i * 15 + (110 if i > 2 else 0))
            for s_ in (-.07, .07):
                if (i, s_) != (3, .07):
                    g.box(q + s_ - .045, q + s_ + .045, -.13, .06, .50, .56, flat(c, .7))
                    g.box(q + s_ - .04, q + s_ + .04, -.04, .06, .56, .62, flat(shade(c, .2), .7))
        g.box(X(966), X(970), D(221), D(219), .0, .07, flat(shoes[3], .7))
    g.build()
    if done:
        child('kid_a', 'towna', 880, .62, 'victory', 5)
        child('kid_b', 'townc', 1000, .58, 'jump', 9, flip=True, fps=4)
        child('kid_c', 'townb', 1100, .66, 'talk', 3, live=False, flip=True)
        child('kid_d', 'townd', 782, .56, 'run', 6, live=False)
        for u in (880, 1000):
            K.add_ambient('water_shimmer', u - 16, 190, w=32, h=12, rate=3)
    # the slots before the basin
    ms.slots(K, (805, 895, 985, 1075), w=40)


def sky_things(K):
    """two beams that feel their way over the clouds, and an airship with a message"""
    for i, (u, q, s_) in enumerate(((742, .40, 1), (1318, -.34, -1))):
        with grab() as o:
            x, y, z, h = X(u), 3.0, Z(122, 3.0), 5.4
            a, b, w_ = math.sin(q), math.cos(q), h * .10
            sw._quad('beam noink flat', [(x + a * h + b * w_, y, z + b * h - a * w_), (x + a * h - b * w_, y, z + b * h + a * w_), (x - b * w_, y, z + a * w_), (x + b * w_, y, z - a * w_)],
                     sw._film(sw._beampic('#d8e4ff', .07, .92, .85), .24 if not late(K) else .34))
        K.sprite(f'beam{i}', 'sway', u, 122, o, amp=7 * s_, speed=.22 + .05 * i)
    if late(K):
        return
    with grab() as o:
        g, x, z = G('airship'), X(930), Z(44, 3.2)
        g.lathe([(0, -1.62), (.22, -1.52), (.40, -1.20), (.50, -.70), (.53, -.10), (.50, .50), (.38, 1.10), (.20, 1.50), (0, 1.66)], 0, 0, 0, paint('#c4cede', .5, .05, .05), 28)
        g.v[:] = [(x + p[2], 3.2 + p[1], z + p[0]) for p in g.v]
        for a, b in ((.16, .62), (-.16, -.62)):
            g.slab([(x - 1.62, z + b), (x - 1.18, z + b * .62), (x - 1.18, z + a), (x - 1.56, z + a)][::1 if a < 0 else -1], 3.18, 3.22, flat('#59657e', .7))
        g.box(x - .30, x + .36, 3.10, 3.30, z - .68, z - .52, flat('#59657e', .6))
        g.box(x - .26, x + .32, 3.09, 3.10, z - .64, z - .57, emit('#ffe2b0', 3, 1.8))
        g.ball(x - 1.64, 3.2, z, .035, emit('#ff4a40', 5, 3), 8)
        g.v[:] = [(x + (p[0] - x) * 1.3, 3.2 + (p[1] - 3.2) * 1.3, z + (p[2] - z) * 1.3) for p in g.v]
        words('LOOK UP TO US', x + .04, z + .02, .30, NAVY, 2.49, CAPS, 2.45)
        g.build()
    K.sprite('airship', 'drift', 930, 44, o, to=[210, -12], period=90, bob=[1.5, 7, 1])


# ================================================================================================= x 1120..1450: the kitchen, the pond, the moon
def kitchen(K):
    L = late(K)
    ms.corset_tree(K, 1135)
    f = ms.service_wall(K, 1150, 1300, cook=None)
    z0 = f.z(180)
    living('cook', 'towna', X(1184) + .32, .86, z0 - .90, anim='talk', n=4, fps=4, clip=(1163, 1205, 151, 180), wait=[3, 8], k=.80, dress=6, flip=True)
    g, lf = G('branch noink'), leaf('#58a050', '#96d070')              # the branch that got out has smelt the soup
    pts = [(X(1141), -.16, 2.15), (X(1149), -.36, 2.34), (X(1158), -.42, 2.38), (X(1166), -.44, 2.30)]
    g.tube(pts, [.034, .028, .02, .012], wood('#7a5a44'), 6)
    for i, (px, py, pz) in enumerate(pts[1:]):
        g.leaves(px, py, pz - .10, .15, .30, lf, 16, .085)
    for px, pz in ((X(1160), 2.50), (X(1168), 2.34)):
        g.ball(px, -.52, pz, .055, flat('#ffc0d4', .7), 8)
    g.build()
    # beside the door: a drawing, and what is on tonight
    geo.card(fair_png(), X(1281), Z(171), .98, .76, y=-.03, rot=.05, name='card sharp')
    geo.card(art2d.label('RING. WAIT. EAT.', '#f2ead4', '#8a3428', w=300, h=80), X(1281), Z(190), 1.02, .28, y=-.03, name='card sharp')
    st.leaves_(K, 1140, 224, 7, 16)
    K.add_ambient('drip', 1160, 96, w=6, h=4, rate=.5)
    if L:
        K.add_ambient('steam', 1222, 150, w=40, h=14, rate=6)
        K.add_ambient('steam', 1172, 196, w=26, h=8, rate=4)
        K.glow(1236, 200, 110, KITCHEN, .24)
        K.glow(1236, 268, 90, KITCHEN, .12)
        g = G('open door noink')
        g.box(X(1239.4), X(1240.6), -.012, -.004, .06, 1.88, emit('#ffb868', 1.6, 1.7))
        g.box(X(1223), X(1257), -.030, -.022, .005, .04, emit('#ffb868', 1.6, 2.))
        for u in (1228, 1250.5):
            g.quad(X(u - 4.6), X(u + 4.6), Z(182.5), Z(175), -.05, emit('#ffc070', 2, 1.7))
        g.build()
        for u, y, rad, q in ((1182, 128, 1.5, .42), (1206, 96, 1.7, .26), (1244, 178, 1.9, .34), (1170, 62, 1.2, .18)):          # steam with the light in it
            sp.halo(X(u), Z(y), rad, '#ffb878', q, -.75, p=1.5)
        obs = []
        for k in range(4):                                            # moths: the only guests
            q, r = G('moths noink'), random.Random(40 + k)
            for _ in range(4):
                v, e = r.uniform(0, 6.28), r.uniform(.12, .42)
                px, pz = X(1268) + e * math.cos(v), Z(147) + e * math.sin(v)
                for s_ in (-1, 1):
                    q.poly([(px, -.6, pz), (px + s_ * .05, -.6, pz + .035), (px + s_ * .045, -.6, pz - .03)], emit('#fff0d0', 1, 1.5))
            obs.append(q.build())

        def pose(k):
            for j, o in enumerate(obs):
                o.hide_render = j != k
        K.anim('moths', (1252, 1284, 130, 164), 4, 6, pose)


def moon(K):
    """the art of the place, behind the pond: a crescent of steel, twice as high as a man"""
    L, x, d = late(K), X(1428), 3.05
    g, t, zc, R, c = G('moon'), metal('#d4dcea', .42, 0., .04, .75, True), 3.12, 1.86, .95
    g.box(x - .92, x + .92, d - .45, d + .45, 0, .94, ms.white('#d8dde8'))
    words('UNTITLED.', x, .73, .27, NAVY, d - .456, CAPS, 1.36)
    words('PAID FOR.', x, .45, .20, '#5a6688', d - .456, CAPS, 1.0)
    g.box(x - .34, x + .34, d - .20, d + .20, .94, 1.30, ms.black('#2c2f3e'))
    n, tip = 44, math.radians(50)
    r2 = math.hypot(R * math.cos(tip) - c, R * math.sin(tip))
    t2 = math.atan2(R * math.sin(tip), R * math.cos(tip) - c)
    A = [(x + R * math.cos(tip + (2 * math.pi - 2 * tip) * i / n), zc + R * math.sin(tip + (2 * math.pi - 2 * tip) * i / n)) for i in range(n + 1)]
    B = [(x + c + r2 * math.cos(t2 + (2 * math.pi - 2 * t2) * i / n), zc + r2 * math.sin(t2 + (2 * math.pi - 2 * t2) * i / n)) for i in range(n + 1)]
    cool = emit('#dcebff', 3, 1.7) if not L else flat('#4a4668', .4)
    for i in range(n):
        (a, b), (a2, b2), (p, q), (p2, q2) = A[i], A[i + 1], B[i], B[i + 1]
        g.poly([(a, d - .19, b), (a2, d - .19, b2), (p2, d - .19, q2), (p, d - .19, q)], t)
        g.poly([(a, d - .19, b), (a, d + .19, b), (a2, d + .19, b2), (a2, d - .19, b2)], t, True)
        g.poly([(p, d - .19, q), (p2, d - .19, q2), (p2, d + .19, q2), (p, d + .19, q)], cool if 3 < i < n - 4 else t)
    st.pigeon(g, U(A[0][0]) - 5, d, A[0][1] + .02)
    g.build()
    if not L:
        sp.halo(x + .5, zc, 1.9, '#bcd4ff', .26, d + .4, p=1.5)
        K.glow(1444, SY(zc, d), 54, '#cfe0ff', .10)
        o = geo.light('AREA', (x - .4, d - 1.9, .3), 90, '#dfeaff', 1.6, (math.radians(140), 0, 0), .3)
        o.visible_glossy = False
    ms.pond(K, 1310, 1400)


# ================================================================================================= x 1450..1700: growth
BARS = (1.05, 1.40, 1.25, 1.75, 2.05, 1.90, 2.45, 2.95, 3.50)


def growth(K):
    """a hedge that has been cut to last year's figures, and to next year's"""
    L, r = late(K), random.Random(17)
    g, lf, lf2 = G('trough'), leaf('#1f3d38', '#35604c'), leaf('#3c6450', '#6c9470')
    u0, u1, z0 = 1452, 1698, .74
    g.box(X(u0), X(u1), .0, 1.0, 0, z0, ms.black('#262a38'))
    g.box(X(u0), X(u1), -.02, 1.02, z0 - .05, z0, ms.tin())
    words('growth.', X(1520), .37, .42, '#dfe8f8', -.012, FIRM, 1.9, e=(1.6, 1.1) if not L else None)
    words('(projected)', X(1620), .33, .26, '#a4b4d4', -.012, FIRM, 1.9)
    g.build()
    g, w = G('hedge noink'), (u1 - u0 - 8) / len(BARS)
    for i, h in enumerate(BARS):
        a, b = X(u0 + 4 + i * w) + .03, X(u0 + 4 + (i + 1) * w) - .06
        m = (a + b) / 2
        g.box(a, b, .14, .86, z0, z0 + h, lf)
        for _ in range(int(h * 95)):                                  # leaves, clipped flat
            p, q, v, e = r.uniform(a, b), z0 + r.uniform(.02, h), r.uniform(0, 6.28), r.uniform(.035, .062)
            c, s_ = e * math.cos(v), e * math.sin(v)
            g.poly([(p + c, .135, q + s_), (p - s_ * .5, .115, q + c * .5), (p - c, .128, q - s_), (p + s_ * .5, .105, q - c * .5)], lf2 if r.random() < .30 + .35 * (q - z0) / h else lf)
        for _ in range(int(h * 26)):
            s_ = r.choice((-1, 1))
            g.leaves(m + s_ * (b - a) * .5, .16, z0 + r.uniform(0, h), .03, .04, r.choice((lf, lf2)), 1, .06)
        for _ in range(9):
            g.leaves(r.uniform(a, b), .16, z0 + h - .02, .03, .05, lf2, 1, .06)
    m = X(u0 + 4 + 2.5 * w)                                           # one shoot in a bad quarter has ideas
    g.tube([(m, .3, z0 + BARS[2]), (m + .08, .3, z0 + BARS[2] + .30), (m + .02, .3, z0 + BARS[2] + .52)], .012, lf2, 4)
    g.ball(m + .02, .28, z0 + BARS[2] + .56, .085, flat('#f07a98', .7), 10)
    g.ball(m + .02, .20, z0 + BARS[2] + .56, .035, flat('#ffd860', .7), 8)
    g.build()
    g, wh = G('garden things'), flat('#f8fafc', .4)
    for i, q in ((1, .7), (3, 1.2), (4, .8), (6, 1.9), (6, .9), (8, 2.2), (7, 1.5)):                                           # golf balls
        g.ball(X(u0 + 4 + (i + r.uniform(.3, .7)) * w), .13, z0 + q, .062, wh, 10)
    xa, xb, zt, wd = X(1652), X(1680), z0 + BARS[8] - .1, wood('#c09a60')
    for s_ in (-.17, .17):                                            # the ladder leans on the best quarter
        g.tube([(xa + s_, -.10, z0 + .02), (xb - .16 + s_, .08, zt)], .026, wd, 6)
    for i in range(10):
        q = (i + .6) / 10
        g.tube([(xa - .17 + (xb - .16 - xa) * q, -.10 + .18 * q, z0 + (zt - z0) * q), (xa + .17 + (xb - .16 - xa) * q, -.10 + .18 * q, z0 + (zt - z0) * q)], .019, wd, 5)
    q = X(1666)
    for s_ in (-1, 1):                                                # his shears, his hat
        g.tube([(q + .32 * s_ * .4, .4, z0 + BARS[7] + .03), (q - s_ * .10, .4, z0 + BARS[7] + .34)], .018, flat('#d84a3c', .5), 5)
    g.lathe([(.26, 0), (.25, .02), (.13, .03), (.12, .15), (0, .17)], X(1686), .42, z0 + BARS[8] + .02, flat('#e0c078', .9), 18)
    g.build()
    ms.slots(K, (1497, 1545, 1595, 1645), w=26)
    if not L:
        for u in (1500, 1590, 1670):
            o = geo.light('AREA', (X(u), -.9, .12), 60, COLD, 2.2, (math.radians(128), 0, 0), .2)
            o.visible_glossy = False


# ================================================================================================= x 1700..1920: the cliff
def tower(K):
    L = late(K)
    ms.tower_foot(K, 1700, 1920)
    g, t = G('cradle'), ms.tin()
    x0, x1, d, z = X(1731), X(1784), -.95, Z(80, -.95)                # two ropes, a basket, a man with a sponge
    for x in (x0 + .1, x1 - .1):
        g.tube([(x, d + .3, z), (x, d + .3, z + 6)], .012, flat('#1a1c28'), 4)
    g.box(x0, x1, d, d + .6, z, z + .07, t)
    for q in (.45, .85):
        g.tube([(x0, d, z + q), (x1, d, z + q)], .022, paint('#e0a83c', .4, .2, .2), 6)
    for i in range(5):
        x = x0 + (x1 - x0) * i / 4
        g.tube([(x, d, z), (x, d, z + .85)], .020, paint('#e0a83c', .4, .2, .2), 6)
    g.box(x0, x1, d - .01, d + .01, z + .07, z + .24, paint('#e0a83c', .4, .2, .2))
    g.lathe([(.12, 0), (.15, .28), (0, .27)], x1 - .3, d + .3, z + .07, flat('#4a90b8', .6), 14)
    g.build()
    geo.card(smile_png(), X(1799), Z(60), .78, .66, y=-.06, glow=.4, name='card noink')
    if not L:
        living('cleaner', 'townb', X(1752), d + .3, z + .07, anim='talk', n=4, fps=3, clip=(1734, 1772, 30, 80), wait=[1, 4], k=.84, dress=7)
        bulb_ = ms.bulb(X(1760), -1.9, z + 1.2, 26, '#e4eeff', .3)
    with grab() as o:                                                 # somebody upstairs cannot decide about the light
        g = G('office noink')
        g.quad(X(1868), X(1888), Z(76), Z(58), -.03, emit('#ffe0b0', 2, 1.15))
        g.quad(X(1874), X(1880), Z(76), Z(65), -.036, flat('#2a3050', .9))
        g.ball(X(1877), -.03, Z(63), .10, flat('#2a3050', .9), 10)
        g.build()
    K.flicker('office', (1864, 1892, 52, 80), o, 'slow', every=[5, 11])
    g = G('wipe')
    x = X(1810)
    g.box(x - .66, x + .66, -.07, -.04, 1.06, 1.86, t)
    g.box(x - .63, x + .63, -.08, -.07, 1.09, 1.83, flat(PAPER, .5))
    for i, w in enumerate(('PLEASE', 'WIPE', 'EVERYTHING.')):
        words(w, x, 1.70 - .24 * i, .19, NAVY, -.084, CAPS, min(1.14, .088 * len(w)))
    g.build()
    g = G('golf')                                                     # what the gentlemen practise with
    x, dd = X(1712), D(218)
    g.box(x - .40, x + .52, dd - .06, dd + .5, 0, .03, flat('#3f8058', .95))
    g.lathe([(.14, 0), (.18, .26), (.17, .26), (.13, .02), (0, .02)], x - .14, dd + .25, .03, ms.gilt(), 14)
    r = random.Random(3)
    for i in range(15):
        g.ball(x - .14 + r.uniform(-.11, .11), dd + .25 + r.uniform(-.08, .08), .24 + .008 * i, .045, flat('#f8fafc', .4), 8)
    g.build()
    ms.slots(K, (1714, 1810, 1906), w=24)


# ================================================================================================= in front
def front(K):
    d, dk, au, y = D(396), flat('#1a1e34', .5), flat('#5c5442', .4), 396
    lf = leaf('#1c3a3c', '#2c5450')
    with grab() as o:
        g = G('fg ball')
        x = X(330)
        g.box(x - .62, x + .62, d, d + .9, 0, .95, dk)
        g.ball(x, d + .4, 1.75, .78, lf, 22)
        g.leaves(x, d + .3, 1.02, .80, 1.45, lf, 240, .10)
        g.build()
    K.front('balltree', [(330, y), (1360, y)], o, parallax=1.2, soft=.5)
    with grab() as o:
        g = G('fg rope')
        for u in (40, 128):
            g.lathe([(.34, 0), (.35, .05), (.08, .14), (.05, .2), (.05, 1.3), (.11, 1.35), (.11, 1.5), (.06, 1.55), (.11, 1.66), (0, 1.78)], X(u), d, 0, au, 24)
        g.tube([(X(40) + X(88) * k / 16, d - .05, 1.42 - .60 * (1 - (k / 8 - 1) ** 2)) for k in range(17)], .085, flat('#4a2036', .8), 10)
        g.build()
    K.front('rope', [(84, y), (1010, y)], o, parallax=1.2, soft=.5)
    with grab() as o:                                                 # a golf bag, waiting for its gentleman
        g, x = G('fg golf'), X(1800)
        g.tube([(x, d, 0), (x + .34, d + .1, 1.62)], [.30, .36], dk, 18)
        g.tube([(x - .04, d - .33, .35), (x + .10, d - .40, .9), (x + .22, d - .33, 1.35)], .05, au, 6)
        for a, b, k in ((-.16, 2.35, 0), (.05, 2.62, 1), (.24, 2.25, 0), (.40, 2.48, 1)):
            q = x + .34 + a
            g.tube([(x + .30 + a * .5, d + .1, 1.5), (q, d + .1, b)], .022, au, 5)
            if k:
                g.ball(q - .06, d + .1, b + .05, .13, flat('#5a2446', .8), 10)
            else:
                g.box(q - .20, q + .03, d + .05, d + .12, b - .02, b + .12, au)
        g.build()
    K.front('golfbag', [(1800, y)], o, parallax=1.2, soft=.5)


def build(K):
    with own(K, 1):
        floor(K)
    ms.edge(K, 0, 1920, gaps=((0, 290), (296, 704), (756, 1300), (1306, 1404), (1450, 1920)))
    with own(K, 2):
        arrival(K)
    with own(K, 3):
        future(K)
        view(K)
        valve(K)
    with own(K, 4):
        water(K)
        sky_things(K)
    with own(K, 5):
        kitchen(K)
        moon(K)
    with own(K, 6):
        growth(K)
    with own(K, 7):
        tower(K)
    ms.slots(K, (330, 420, 580, 670), w=40)
    front(K)
    uptown.pier_open(K)                                               # far down there, since the night of the fair
