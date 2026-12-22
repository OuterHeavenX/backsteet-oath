"""The Hill Incline: a drawing room on rails, and a third of it has no roof.

The picture: a summer car open to the evening. Two thirds of it lie under blue and cream canvas, full of brass, hat boxes and lamplight: GUESTS, GUESTS. Over
STAFF somebody has saved the canvas: bare ribs, and in that hole stands the whole sky, the tower, and at the top of the ride the sea with the dead wheel. Who
travels behind has the view. Behind the rail the hill goes past at arm's length: gardens, then roofs, then the lit city.
The light: cobalt from the open sky, a cool patch of it on the floor of STAFF; under the canvas warm lanterns that swing. Nothing else is warm but kitchens.

The layers (the game sinks them by 90, 48 and 22 during the ride, see game/scripts/act4/velvet.gd): gardens .62, roofs .40, skyline .12 (= city_below of the
district). They are the district's pictures, hung lower or higher here: at the bottom one sees a garden wall and a terrace, at the top the roofs' ridges, over
them the city's lights, and through the hole in the canvas horizon, pier and wheel. What stands on them as K.sprite 'still' or 'sway' with the same parallax
sinks with them.

Small stories, from the left
* NEXT STOP: UP. The map of the line on the ceiling has three stations: DOWN, TEA, UP.
* A parasol on hooks: IN CASE OF SUN. A square of the canvas has been mended with the stripes lying down.
* A brass telescope, VIEW 50c. Over in STAFF hang two cardboard tubes on a string: VIEW. FREE.
* The valve wheel at x 310: MORE HILL, LESS HILL.
* The velvet bench stands on a real carpet behind a real rope: ONE GUEST AT A TIME. The plank stands on a carpet drawn with chalk; the boards behind it say
  ROOM FOR ONE MORE.
* HER HATS: seven boxes. HIS HAT: one hook.
* A cat asleep on the canvas: from below one sees a dent with stripes. Its head hangs over the edge and watches a balloon that has come up from the pier.
* PARCELS travel outside, in a net on the wrong side of the rail.
* CANVAS: GUESTS ONLY. One umbrella for all of STAFF, tied to the beam. A nest on the beam, three beaks: STAFF, TOO.
* A rose in a brass vase on each post of the guests, a dandelion in a jam jar on the post of the staff.
* LOST PROPERTY over the driver: one riding boot, a tiara, a bear who is not worried.
* The driver's kettle lives on the rail. The dial knows DOWN, TEA and UP.
* On the hill: BEWARE OF THE GUESTS over the dog that cannot believe it; the other shoe of the swimming pool; a pear tree with its arms held out, one pear
  bitten; pyjamas; a peacock on a hedge."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import uptown
from kit import art2d
from kit import marble as ms
from kit import skyport as sp
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh, cached

PREVIEW = ['nico', 'desk_brawler', 'desk_flanker', 'desk_heavy', 'desk_thrower']
LOOK = dict(uptown.LOOK, exposure=1.10, sat=1.12, bloom=.55)
META = dict(uptown.META, cast_shadow=dict(dir=[.12, .28], alpha=.14))
LIGHTMAP = dict(level=.86, floor=.60, tint=(1., 1., 1.02))
CUT, DRV = 560, 820                                           # the canvas ends at the first post and begins again at the second
POSTS = [40 + 130 * i for i in range(7)]
CAPS, HAND = ms.CAPS, ms.HAND
ZE, ZF = Z(100), Z(118)
CREAM, INK, BLUE = '#f1e8d2', '#2a2036', '#2c4a94'


def _layers():
    """the district's layers, hung for this ride: the city higher (its horizon belongs into the hole in the canvas), the roofs lower (they come up late)"""
    out = []
    for q in uptown.pick('blue', 'sky', 'city_below', 'tower', 'roofs', 'gardens'):
        dy = dict(sky=-24, city_below=-46, tower=15, roofs=70, gardens=0)[q['name']]
        q = dict(q, y=q['y'] + dy, to=q['to'] + dy)
        if q['name'] == 'city_below':
            q['name'] = 'skyline'
        out.append(q)
    return out


LAYERS = _layers()


def light(K):
    uptown.light(K, .84, .80)


# ================================================================================================= helpers
def onc(v):
    """depth and height of the canvas where the screen line is v (the ceiling leans over us)"""
    lo, hi = 0., 1.
    f = lambda t: (.10 - 1.5 * t ** 1.6, ZE + .04 + 5.6 * t)
    for _ in range(30):
        t = (lo + hi) / 2
        d, z = f(t)
        if SY(z, d) > v:
            lo = t
        else:
            hi = t
    return f(lo)


def plate(g, u, v, w, h, t, d=-.06, c='#3a2414', m=None, k=.66, font=CAPS):
    """a plate given in screen units: middle (u, v), w x h"""
    ms._plate(g, X(u), Z(v, d), w / S, h / (S * CT), t, d, c, m, font, k)


GROUP = dict(beware='wall1', pear='wall1', private='wall2', othershoe='wall2', gardendoor='wall3', jacket='wall3', washline='wall4', alsoprivate='wall4', aerial0='ridge1', aerial1='ridge1', rooftom='ridge1')
SHARED = {}


def far(K, name, par, d, lines, kind='still', at=None, **more):
    """a thing that belongs to a far layer: it moves and sinks with the layer of that parallax. lines(g, P) builds it; P(u, v, dd) = screen point to metres"""
    with grab() as o:
        g = G(name + ' flat')
        lines(g, lambda u, v, dd=0.: (X(u), d + dd, Z(v, d + dd)))
        g.build()
    if name in GROUP:                                         # still things that hang near each other share one picture
        SHARED.setdefault((GROUP[name], par), []).extend(o)
        return
    x, y = at or (geo.bounds(o)[0], geo.bounds(o)[2])
    K.sprite(name, kind, x, y, o, parallax=par, **more)


# ================================================================================================= canvas
@cached
def canvas_(turn=False):
    """old striped canvas from below: bellies between the ribs, seams, lamplight near the lanterns, night further up"""
    s = Sh('canvas_')
    p = s.xyz(s.pos())
    k = s.gt(s.fract(s.ma('DIVIDE', p[2] if turn else p[0], .5803571 * (.6 if turn else 1))), .5)
    c = s.mix(k, lin('#2f5cb4'), lin('#f0e4c6'))
    n = s.noise(s.vec(p[0], 0., s.mul(p[2], .5)), 1.4, 5)
    c = s.times(c, s.mix(n, (.60,) * 3, (1.14,) * 3))
    bay = s.fract(s.ma('DIVIDE', s.add(p[0], -40 / S), 130 / S))
    belly = s.ma('SINE', s.mul(bay, math.pi))                 # 0 at a rib, 1 in the middle
    c = s.times(c, s.smooth(belly, 0., .75, .52, 1.12))
    off = s.add(bay, -.5)                                     # the cloth sags between the cross tubes: shade hangs in arcs
    w = s.fract(s.ma('DIVIDE', s.add(s.add(p[2], s.mul(s.mul(off, off), 1.5)), -(ZE + .04 + 1.79) - .2), 1.9))
    c = s.times(c, s.smooth(w, 0., .55, .60, 1.12))
    c = s.times(c, s.smooth(w, .86, 1., 1., .66))
    seam = s.gt(s.fract(s.ma('DIVIDE', p[2], 1.32)), .975)
    c = s.mix(s.mul(seam, .35), c, lin('#1c2440'))
    c = s.times(c, s.mix(s.smooth(p[2], 3.4, 5.4, 0., 1.), lin('#ffe2b0'), (1., 1., 1.)))
    return s.pbr(s.times(c, s.smooth(p[2], 4.2, 8.4, 1.10, .34)), .95)


def ceiling(K):
    g, br, W = G('ribs noink'), ms.gilt(), K.W
    a, b = X(-200), X(W + 200)
    cv = canvas_()

    def f(x, t):
        q = (U(x) - 40) / 130 % 1.
        return x, .10 - 1.5 * t ** 1.6 + .22 * math.sin(math.pi * q) * math.sin(math.pi * min(t * 1.2, 1)), ZE + .04 + 5.6 * t
    for i, (u0, u1) in enumerate(((-200, CUT), (DRV, W + 200))):
        c = G(f'canvas{i} flat')
        c.sheet(lambda s_, t: f(X(u0 + (u1 - u0) * s_), t), 90, 14, cv)
        c.build()
    rib = lambda u, r=.030, dx=0.: [(X(u) + dx, -.03 - 1.5 * t ** 1.6, ZE + .04 + 5.6 * t) for t in (i / 14 for i in range(15))]
    for u in POSTS:
        g.tube(rib(u), .030, br, 6)
    for t in (.32, .66):
        g.tube([(a, -.05 - 1.5 * t ** 1.6, ZE + .04 + 5.6 * t), (b, -.05 - 1.5 * t ** 1.6, ZE + .04 + 5.6 * t)], .022, br, 6)
    # the cut: a hem with eyelets, laced to the last rib
    rope, hem = cloth('#cbb88e'), cloth('#d8cba8')
    for u, sd in ((CUT, 1), (DRV, -1)):
        pts = rib(u, dx=sd * .02)
        g.tube([(x, y - .02, z) for x, y, z in pts], .055, hem, 6)
        for i in range(1, 13):
            x, y, z = pts[i]
            g.tube([(x - sd * .16, y - .07, z), (x + sd * .06, y - .09, z + .05), (x - sd * .16, y - .07, z + .10)], .013, rope, 4)
    r = random.Random(3)
    for u in (598, 655, 742, 781):                            # and the cords it once was tied with, over STAFF
        l = r.uniform(.25, .6)
        d, z = .02 - 1.5 * .32 ** 1.6, ZE + .04 + 5.6 * .32
        g.tube([(X(u), d - .03, z), (X(u) + .03, d - .04, z - l * .6), (X(u) - .02, d - .04, z - l)], .011, rope, 4)
    # a mended square: the stripes lie down
    d, z = onc(62)
    x = X(196)
    t = cloth('#8a90a8')
    p = G('patch flat')
    p.box(x - .55, x + .55, d - .16, d - .13, z - .42, z + .48, canvas_(True))
    for i in range(12):
        q = i / 11
        for e in (-.42, .48):
            p.box(x - .55 + 1.1 * q - .02, x - .55 + 1.1 * q + .02, d - .175, d - .165, z + e - .05, z + e + .05, t)
        for e in (-.55, .55):
            p.box(x + e - .05, x + e + .05, d - .175, d - .165, z - .42 + .9 * q - .014, z - .42 + .9 * q + .014, t)
    p.build()
    g.build()


@art2d.cached
def _line_map(v=3):
    """the map of the line: three stations"""
    im = Image.new('RGB', (560, 250), '#efe4c8')
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 549, 239), outline='#2c4a94', width=6)
    f = art2d.font('BebasNeue-Regular.ttf', 62)
    pts = [(80, 196), (280, 146), (480, 96)]
    for i in range(18):                                       # the hill and somebody's trees
        x = 40 + i * 28
        y = 228 - (x - 40) * .22
        d.ellipse((x - 14, y - 18, x + 14, y + 16), fill='#7fa088')
    d.line(pts, fill='#b8324a', width=14)
    for (x, y), t in zip(pts, ('DOWN', 'TEA', 'UP')):
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill='#fffaf0', outline='#2a2036', width=7)
        d.text((x, y - 52), t, font=f, fill='#2a2036', anchor='mm')
    return im


def under_canvas(K):
    """what the guests have over their heads"""
    g, br = G('overhead'), ms.gilt()
    # the map
    d, z = onc(58)
    d -= .30
    x, w, h = X(105), 88 / S, 40 / (S * CT)
    g.box(x - w / 2 - .06, x + w / 2 + .06, d + .01, d + .06, z - h / 2 - .06, z + h / 2 + .06, br)
    card(_line_map(), x, z, w, h, y=d, name='map sharp')
    for sd in (-1, 1):
        g.tube([(x + sd * w * .4, d + .03, z + h / 2), (x + sd * w * .4, d + .10, z + h / 2 + .7)], .012, br, 5)
    # the parasol
    d, z = onc(80)
    d -= .34
    x0, x1 = X(250), X(292)
    pk, lace = cloth('#e8a8b0'), cloth('#f6ecdc')
    xs = X(214)
    g.tube([(xs, d, z), (x1 + .06, d, z)], .020, wood('#7a4a30'), 8)
    g.tube([(xs, d, z), (xs - .08, d, z + .04), (xs - .10, d, z + .14), (xs - .03, d, z + .18)], .026, wood('#7a4a30'), 8)
    pts = [(X(230) + (x1 - X(230)) * i / 12, d, z - .02 * math.sin(i * .9)) for i in range(13)]        # rolled up, not very well
    g.tube(pts, [.030, .085, .125, .145, .150, .145, .132, .118, .102, .084, .064, .042, .020], pk, 16)
    for i in range(1, 11):                                    # its stripe goes round and round
        a_, b_ = pts[i], pts[i + 1]
        q = [.085, .125, .145, .150, .145, .132, .118, .102, .084, .064, .042][i - 1] + .006
        g.tube([(a_[0], d - q * .96, a_[2] - q * .35), (a_[0] + .09, d - q, a_[2] + q * .1), (b_[0] + .02, d - q * .8, a_[2] + q * .66)], .017, lace, 4)
    g.tube([(X(231.5), d - .02, z - .11), (X(231.5), d - .10, z), (X(231.5), d - .02, z + .11)], .03, cloth('#8c2f58'), 6)
    for u in (222, 284):
        g.tube([(X(u), d + .16, z + .34), (X(u), d - .02, z - .20), (X(u) + .06, d - .16, z - .18), (X(u) + .06, d - .16, z - .06)], .016, br, 6)
    plate(g, 256, 93.4, 52, 7.6, 'IN CASE OF SUN', d - .1)
    # HER HATS
    d, z = onc(94)
    d -= .1
    z += .06
    for q in (0, -.18, -.36, -.54):
        g.tube([(X(308), d + q, z), (X(424), d + q, z)], .016, br, 6)
    g.tube([(X(306), d - .56, z + .16), (X(426), d - .56, z + .16)], .016, br, 6)
    for u in (308, 346, 385, 424):
        g.tube([(X(u), d + .02, z), (X(u), d - .56, z), (X(u), d - .56, z + .16)], .014, br, 6)
        g.tube([(X(u), d + .02, z), (X(u), d + .04, z + .6)], .012, br, 5)
    cols = ('#8c2f58', '#e8dcc0', '#4d78c0', '#d8a0ac', '#5a8a7a', '#efe6d2', '#c84a4a')
    y = d - .30
    spots = [(321, 0, 11.5, 15), (346.5, 0, 12.5, 12), (373, 0, 12, 17), (397, 0, 10, 13), (341, 1, 10, 13), (366, 2, 9, 11), (395, 3, 7.5, 9)]
    top = {}
    for i, (u, lv, rr, hh) in enumerate(spots):
        base = {0: z + .02, 1: z + .02 + 12.7 / 26.63, 2: z + .02 + 17.7 / 26.63, 3: z + .02 + 13.7 / 26.63}[lv]
        c, r_, h_ = cols[i], rr / S, hh / 26.63
        g.lathe([(0, 0), (r_ * .95, 0), (r_ * .95, h_ * .74)], X(u), y, base, cloth(c), 28)
        g.lathe([(r_ * 1.02, h_ * .68), (r_ * 1.02, h_), (r_ * .97, h_ + .02), (0, h_ + .02)], X(u), y, base, cloth(hexmix(c, '#ffffff', .25) if i != 1 else '#b8475f'), 28)
        g.box(X(u) - .03, X(u) + .03, y - r_ - .012, y - r_ + .03, base, base + h_ * .68, cloth('#f4ead4' if i % 2 == 0 else '#8c2f58'))
        for sd in (-1, 1):                                    # a bow
            g.ball(X(u) + sd * .07, y - r_ * .5, base + h_ + .06, .07, cloth('#f4ead4' if i % 2 == 0 else '#8c2f58'), 8, rz=.045)
    plate(g, 366, 94.6, 38, 7.6, 'HER HATS', d - .84)
    d2, z2 = onc(76)                                          # his
    d2 -= .22
    g.tube([(X(462), d2 + .16, z2 + .10), (X(462), d2 - .08, z2 + .10), (X(462), d2 - .12, z2 + .18)], .016, br, 6)
    hat = cloth('#4a4454')
    g.lathe([(.0, .20), (.13, .20), (.16, .15), (.17, .0), (.28, -.02), (.29, -.05), (.0, -.05)], X(462), d2 - .16, z2 + .0, hat, 24)
    g.lathe([(.174, .05), (.176, .0)], X(462), d2 - .16, z2 + .0, cloth('#8c2f58'), 24)
    plate(g, 462, 89, 31, 7.2, 'HIS HAT', d2 - .1)
    d, z = onc(89)                                            # over the driver: what guests leave behind
    d -= .1
    for q in (0, -.22, -.44):
        g.tube([(X(838), d + q, z), (X(904), d + q, z)], .016, br, 6)
    for u in (838, 904):
        g.tube([(X(u), d + .04, z + .7), (X(u), d + .02, z), (X(u), d - .46, z)], .014, br, 5)
    y, z, bt, tan = d - .24, z + .02, flat('#3a2a30', .5), flat('#b8844e', .9)
    g.tube([(X(849), y, z + .62), (X(849), y, z + .16)], .115, bt, 12)                                                        # one riding boot
    g.tube([(X(849), y, z + .10), (X(849) - .30, y - .02, z + .08)], [.115, .075], bt, 10)
    g.lathe([(.122, .0), (.122, .10)], X(849), y, z + .54, flat('#a8683c', .6), 14)
    x = X(868)                                                # a bear, not worried
    g.ball(x, y, z + .20, .17, tan, 14, rz=.19)
    g.ball(x, y - .02, z + .50, .145, tan, 14)
    g.ball(x, y - .15, z + .46, .06, flat('#e8d0a0', .9), 10)
    g.ball(x, y - .21, z + .48, .022, bt, 6)
    for sd in (-1, 1):
        g.ball(x + sd * .11, y, z + .63, .055, tan, 10)
        g.ball(x + sd * .055, y - .145, z + .545, .018, bt, 6)
        g.ball(x + sd * .12, y - .16, z + .08, .075, tan, 10)
        g.ball(x + sd * .18, y - .06, z + .28, .06, tan, 10, rz=.10)
    x = X(890)                                                # and a tiara
    g.ball(x, y, z + .10, .27, cloth('#8c2f58'), 16, rz=.10)
    for k in range(7):
        a = (k - 3) * .42
        g.tube([(x + .20 * math.sin(a), y - .20 * math.cos(a) * .5, z + .18), (x + .22 * math.sin(a), y - .2 * math.cos(a) * .5, z + .30 + .13 * math.cos(a))], .014, flat('#f4e6b0', .3), 4)
        g.ball(x + .22 * math.sin(a), y - .2 * math.cos(a) * .5, z + .32 + .13 * math.cos(a), .028, emit('#e8f4ff', 1.8, 1.3), 6)
    plate(g, 871, 92.6, 60, 7.6, 'LOST PROPERTY', d - .50)
    g.build()


@art2d.cached
def _dent(v=2):
    """what a sleeping cat does to a canvas, seen from below: a belly, a chin, four paws"""
    im = Image.new('L', (780, 400), 0)
    d = ImageDraw.Draw(im)
    d.ellipse((110, 90, 660, 300), fill=225)
    d.ellipse((96, 40, 646, 262), fill=52)
    for x, y in ((210, 262), (300, 288), (500, 290), (590, 262)):
        d.ellipse((x - 38, y - 28, x + 38, y + 40), fill=235)
        d.ellipse((x - 34, y - 34, x + 30, y + 24), fill=60)
    im = im.filter(ImageFilter.GaussianBlur(9))
    out = Image.new('RGBA', im.size, (14, 18, 52, 0))
    out.putalpha(im)
    return out


def cat(K):
    """somebody lies on the canvas: a dent with stripes, four paws, and over the edge a head"""
    dd = onc(26)[0] - .12                                     # upright in front of the leaning cloth
    card(_dent(), X(520), Z(46, dd), 78 / S, 40 / (S * CT), y=dd, name='dent noink flat')
    fur, dk, wh = flat('#c8783a', .9), flat('#8a4a24', .9), flat('#f4ead8', .9)
    d, z = onc(43)
    d -= .30
    x = X(565)
    g = G('cat')
    g.ball(x - .12, d + .08, z + .10, .30, fur, 18, rz=.22)
    g.ball(x + .10, d - .10, z, .235, fur, 22, rz=.21)
    for sd in (-1, 1):
        q = x + .10 + sd * .14
        g.slab([(q - .075, z + .13), (q + .075, z + .13), (q + sd * .035, z + .33)], d - .13, d - .06, fur)
        g.slab([(q - .035, z + .15), (q + .035, z + .15), (q + sd * .025, z + .27)], d - .145, d - .135, flat('#e8a8a0', .9))
        g.ball(x + .10 + sd * .05, d - .315, z - .075, .062, wh, 10, rz=.045)
        for k in (-1, 0, 1):
            g.tube([(x + .10 + sd * .10, d - .33, z - .07 + k * .02), (x + .10 + sd * .30, d - .33, z - .06 + k * .05)], .006, wh, 3)
    for k in (-1, 0, 1):
        g.box(x + .10 + k * .06 - .012, x + .10 + k * .06 + .012, d - .30, d - .22, z + .10, z + .20, dk)
    g.ball(x + .10, d - .36, z - .035, .024, flat('#d86a70', .5), 8)
    for u in (-.05, .24):                                     # paws over the edge
        g.ball(x + u + .02, d - .22, z - .24, .075, wh, 10, rz=.085)
    g.build()
    P = []
    for k in range(2):                                        # it blinks
        e = G(f'cateyes{k} noink')
        for sd in (-1, 1):
            q = x + .10 + sd * .085
            if k == 0:
                e.ball(q, d - .31, z + .045, .042, emit('#d8e070', 1.6, 1.2), 12, rz=.045)
                e.ball(q + .008, d - .35, z + .045, .015, flat('#141018', .3), 8, rz=.036)
            else:
                e.box(q - .045, q + .045, d - .345, d - .33, z + .030, z + .045, dk)
        P.append(e.build())

    def pose(i):
        for j, ob in enumerate(P):
            ob.hide_render = j != i % 2
    K.anim('catblink', (558, 580, 32, 50), 2, 5, pose, wait=[2.5, 7.])
    with grab() as o:
        t = G('cattail')
        tx, td, tz = X(553), onc(56)[0] - .22, onc(56)[1]
        t.tube([(tx, td + .1, tz + .10), (tx + .02, td, tz - .12), (tx - .03, td, tz - .40), (tx - .12, td, tz - .62), (tx - .24, td, tz - .66)], .050, fur, 8)
        t.ball(tx - .25, td, tz - .655, .056, wh, 8)
        t.build()
    K.sprite('cattail', 'sway', 553, SY(tz + .10, td), o, amp=7, speed=.42)


# ================================================================================================= STAFF: the hole in the roof
def open_roof(K):
    g, br = G('overstaff'), ms.gilt()
    dark, y = cloth('#23233a'), -.10
    # the umbrella: one for all
    x, zt = X(637), Z(41, y)
    n = 8
    zb = zt - .52
    rim = [(x + 1.12 * math.sin(math.pi * (k / n - .5)), y - .34 * math.cos(math.pi * (k / n - .5)), zb + .03 * (k % 2)) for k in range(n + 1)]
    for k in range(n):
        a, b = rim[k], rim[k + 1]
        c = cloth('#33344e' if k != 5 else '#8c6a4a')
        m = lambda p, t: (x + (p[0] - x) * math.sin(t * 1.5708), y + (p[1] - y) * math.sin(t * 1.5708), zb + (zt - zb) * math.cos(t * 1.5708) + (p[2] - zb) * t)
        for i in range(6):
            t0, t1 = i / 6, (i + 1) / 6
            q = [m(a, t1), m(b, t1), m(b, t0), m(a, t0)]
            g.poly(q if i else q[:3], c, True)
        g.tube([m(a, t / 6) for t in range(1, 7)], .012, flat('#10121e', .4), 4)
        g.ball(*a, .022, br, 6)
    g.tube([(x, y, zt - .03), (x, y, ZE + .10), (x, y, ZE - .30), (x + .05, y, ZE - .37), (x + .12, y, ZE - .36), (x + .15, y, ZE - .28)], .020, wood('#7a4a30'), 8)
    g.tube([(x, y, zt - .02), (x, y, zt + .10)], .014, br, 6)
    for i in range(4):
        g.ring(x, 0, ZE + .07 + i * .035, .020, .045, y - .045, y - .02, cloth('#cbb88e'), 10)
    d = onc(84)[0] - .24                                      # on the last piece of canvas; the hole itself stays free for the wheel on the horizon
    plate(g, 519, 89.6, 54, 14.4, 'CANVAS FOR\nGUESTS ONLY', d, k=.72)
    # the nest
    xn, zn = X(703), ZE + .10
    r = random.Random(8)
    tw = [wood(c, tone=.2) for c in ('#8a6a44', '#a88454', '#6a4e34')]
    g.lathe([(0, 0), (.17, .0), (.25, .10), (.27, .20), (.22, .21), (.17, .12), (0, .10)], xn, -.10, zn, tw[0], 18)
    for i in range(46):
        a, q = r.random() * 6.28, r.uniform(.02, .20)
        rr = .20 + .32 * q
        b = a + r.uniform(.5, 1.1)
        g.tube([(xn + rr * math.cos(a), -.10 + rr * math.sin(a), zn + q), (xn + (rr + .03) * math.cos((a + b) / 2), -.10 + (rr + .03) * math.sin((a + b) / 2), zn + q + r.uniform(-.03, .04)), (xn + rr * math.cos(b), -.10 + rr * math.sin(b), zn + q)], .010, r.choice(tw), 3)
    plate(g, 736, 92.3, 41, 8, 'STAFF, TOO', -.10)
    g.build()
    P = []
    hd, bk = flat('#4a4660', .9), flat('#f0b040', .6)
    for k in range(3):
        e = G(f'chicks{k} noink')
        for i, dx in enumerate((-.13, .01, .14)):
            up = (0., .10, .05)[(k + i) % 3]
            z = zn + .24 + up
            e.lathe([(.07, -.18), (.06, 0)], xn + dx, -.12, z, hd, 8)
            e.ball(xn + dx, -.14, z + .02, .078, hd, 12)
            for sd in (-1, 1):
                e.ball(xn + dx + sd * .042, -.20, z + .045, .016, flat('#f8f4e8', .4), 6)
            o_ = .05 if up > .03 else .012
            e.slab([(xn + dx - .035, z + .005 + o_), (xn + dx, z - .01 + o_), (xn + dx + .035, z + .005 + o_), (xn + dx, z + .055 + o_)], -.235, -.215, bk)
            e.slab([(xn + dx - .035, z + .0 - o_ * .5), (xn + dx, z - .045 - o_ * .5), (xn + dx + .035, z + .0 - o_ * .5), (xn + dx, z + .008 - o_ * .5)], -.235, -.215, flat('#d86a4a', .6))
        P.append(e.build())

    def pose(i):
        for j, ob in enumerate(P):
            ob.hide_render = j != i % 3
    K.anim('chicks', (690, 716, 78, 100), 3, 4, pose, wait=[2., 6.])
    # a balloon that has come up from the pier
    with grab() as o:
        b = G('balloon')
        x, d, z = X(776), -.2, Z(46, -.2)
        b.lathe([(0, -.36), (.06, -.33), (.20, -.17), (.285, .04), (.26, .20), (.15, .31), (0, .345)], x, d, z, paint('#d8344a', .25, 0., .1), 26)
        b.ball(x - .10, d - .22, z + .14, .05, emit('#ffe8e0', 1.4, 1.1), 8, rz=.08)
        b.lathe([(.0, 0), (.035, -.04)], x, d, z - .35, flat('#b02a3e', .5), 8)
        b.tube([(x, d, z - .38), (x + .05, d, z - .72), (x - .03, d, z - 1.05), (x + .03, d, z - 1.36)], .009, flat('#e8e0d0', .8), 4)
        b.box(x - .13, x + .19, d - .02, d - .01, z - 1.56, z - 1.34, flat('#f4ecd8', .9))
        b.build()
        geo.text('PIER', x + .03, z - 1.45, .15, flat('#2a4a6a', .8), CAPS, y=d - .025, ext=.001, bev=0, name='tag sharp')
    K.sprite('balloon', 'drift', 776, 46, o, to=[5, -4], period=11, bob=[3.5, 5.2, 4])


# ================================================================================================= what swings from the beam
def hanging(K):
    br = ms.gilt()
    for i, u in enumerate((105, 235, 365, 495, 625, 755)):
        x, zt = X(u), ZF - .06
        with grab() as o:
            h = G('lantern')
            h.tube([(x, -.12, zt + .20), (x, -.12, zt)], .008, br, 5)
            if u < CUT:
                h.lathe([(0, .10), (.05, .06), (.13, 0), (.13, -.02)], x, -.12, zt - .10, br, 14)
                h.lathe([(.095, 0), (.11, .10), (.095, .20)], x, -.12, zt - .32, emit('#ffd08a', 5, 2.1), 14)
                h.lathe([(0, -.04), (.11, -.02), (.12, .01), (.09, .02)], x, -.12, zt - .33, br, 14)
                for k in range(6):
                    t = k * 1.047
                    h.tube([(x + .118 * math.cos(t), -.12 + .118 * math.sin(t), zt - .33), (x + .125 * math.cos(t), -.12 + .125 * math.sin(t), zt - .11)], .007, br, 4)
            elif u == 625:                                    # a candle in a jam jar
                h.tube([(x - .08, -.12, zt - .12), (x, -.12, zt), (x + .08, -.12, zt - .12)], .008, iron(), 4)
                h.lathe([(.075, 0), (.09, -.03), (.09, -.22), (.0, -.23)], x, -.12, zt - .10, flat('#8aa8b4', .2), 14)
                h.lathe([(.07, 0), (.07, .13)], x, -.215, zt - .30, emit('#ffb050', 4, 2.0), 10)
                h.lathe([(.094, 0), (.094, .035)], x, -.12, zt - .125, flat('#c84a4a', .5), 14)
            else:                                             # a bare bulb
                h.lathe([(.045, 0), (.045, .11)], x, -.12, zt - .12, flat('#2a2430', .5), 10)
                h.ball(x, -.12, zt - .20, .080, emit('#ffe0a0', 5, 2.2), 14, rz=.095)
            h.build()
        K.sprite(f'lantern{i}', 'sway', u, SY(zt + .20, -.12), o, amp=2.6, speed=.55 + .07 * (i % 3))
        K.glow(u, SY(zt - .22, -.12), 74 if u < CUT else 50, '#ffc880', .18 if u < CUT else .11, 'flicker' if u == 625 else 'none')
        if u < CUT:
            ms.bulb(x, -1.5, 2.5, 74, '#ffc684', .45)
            ms.bulb(x, -1.9, ZE + .75, 46, '#ffc27a', .4)
        else:
            ms.bulb(x, -1.2, 2.4, 20, '#ffc684', .4)
    v = G('fringeend noink')                                  # the kit's fringe ends at x 947, the car does not
    for k in range(18):
        x0, x1 = X(950 + 7.75 * k), X(950 + 7.75 * (k + 1))
        pts = [(x0, -.06, ZE + .02), (x0, -.06, ZF + .20)] + [((x0 + x1) / 2 - math.cos(t * .628) * (x1 - x0) / 2, -.06, ZF + .20 - .15 * math.sin(t * .628)) for t in range(1, 5)] + [(x1, -.06, ZF + .20), (x1, -.06, ZE + .02)]
        v.poly(pts, flat('#3a62b0' if k % 2 else '#f2ead6', .9))
        v.tube([((x0 + x1) / 2, -.07, ZF + .05), ((x0 + x1) / 2, -.07, ZF - .03)], .018, flat('#e8b84a', .6), 5)
    v.build()
    vel, rope, gold = cloth('#8c2f58'), cloth('#b8a47a'), cloth('#d8a83a')
    for i, u in enumerate((74, 268, 462, 590, 662)):
        x, zt, st_ = X(u), ZF + .05, u > CUT
        with grab() as o:
            h = G('strap')
            m, l = (rope, .30) if st_ else (vel, .34)
            h.tube([(x, -.10, zt + .12), (x, -.10, zt - l)], .016 if st_ else .026, m, 6)
            h.tube([(x + .115 * math.sin(k * .5236), -.10, zt - l - .13 + .13 * math.cos(k * .5236)) for k in range(13)], .016 if st_ else .028, m if st_ else br, 7)
            if not st_:
                h.lathe([(.028, 0), (.045, -.10), (0, -.10)], x, -.10, zt - l + .03, gold, 10)
            elif u == 662:                                    # a mitten, in case its owner comes back
                h.ball(x + .02, -.12, zt - l - .36, .075, cloth('#c84a4a'), 10, rz=.11)
                h.ball(x + .09, -.12, zt - l - .33, .035, cloth('#c84a4a'), 8, rz=.05)
                h.box(x - .05, x + .09, -.16, -.08, zt - l - .27, zt - l - .22, cloth('#f0e6d0'))
            h.build()
        K.sprite(f'strap{i}', 'sway', u, SY(zt + .12, -.10), o, amp=3.6, speed=.50 + .06 * (i % 4))
    with grab() as o:                                         # NEXT STOP: UP
        h, d = G('nextstop'), -.12
        for u in (120, 158):
            h.tube([(X(u), d, ZF + .16), (X(u), d, Z(125, d))], .009, br, 5)
        h.box(X(114), X(164), d - .01, d + .03, Z(143.4, d), Z(123.6, d), br)
        h.box(X(115), X(163), d - .02, d - .01, Z(142.4, d), Z(124.6, d), paint(BLUE, .35, .05, .1))
        h.build()
        geo.text('NEXT STOP', X(139), Z(129.3, d), .235, flat(CREAM, .6), CAPS, y=d - .026, ext=.002, bev=0, name='next sharp')
        geo.text('UP', X(139), Z(137.4, d), .31, flat('#ffd27a', .6), CAPS, y=d - .026, ext=.002, bev=0, name='up sharp')
    K.sprite('nextstop', 'sway', 139, SY(ZF + .16, -.12), o, amp=1.6, speed=.44)


# ================================================================================================= at the rail
def vase(g, u, staff=False):
    x, z = X(u) + .13, 1.95
    br, lf = ms.gilt(), leaf('#3a7a4a', '#5a9a5a')
    if staff:
        g.lathe([(0, 0), (.065, 0), (.07, .02), (.07, .16), (.058, .18)], x, -.12, z, flat('#9ab8bc', .15), 14)
        g.tube([(x - .16, -.05, z + .13), (x, -.20, z + .13), (x + .02, -.05, z + .13)], .008, cloth('#cbb88e'), 4)
        g.tube([(x, -.12, z + .1), (x + .02, -.13, z + .34)], .009, lf, 4)
        g.ball(x + .02, -.13, z + .37, .065, flat('#f2c838', .8), 12, rz=.045)
        return
    g.lathe([(0, -.12), (.018, -.10), (.03, 0), (.065, .20), (.075, .22)], x, -.12, z, br, 14)
    g.tube([(x - .13, -.02, z + .08), (x, -.10, z + .08)], .012, br, 5)
    g.tube([(x, -.12, z + .2), (x + .03, -.13, z + .42)], .010, lf, 4)
    g.leaves(x + .02, -.13, z + .24, .10, .16, lf, 14, .06)
    c = flat('#c8344e', .8)
    g.ball(x + .03, -.13, z + .45, .062, c, 12)
    for k in range(5):
        g.ball(x + .03 + .042 * math.cos(k * 1.256), -.15 + .03 * math.sin(k * 1.256), z + .44, .042, flat('#e04a62', .8), 8, rz=.05)


def rail(K):
    g, br = G('atrail'), ms.gilt()
    vase(g, 170)
    vase(g, 430)
    vase(g, 690, True)
    # the telescope that wants money
    x, d = X(243), -.14
    g.lathe([(.13, 0), (.13, .03), (.05, .08), (.045, .95), (.08, 1.0)], x, d, 0, paint(BLUE, .35, .1, .2), 16)
    g.box(x - .10, x + .10, d - .08, d + .08, .98, 1.14, br)
    g.box(x - .02, x + .02, d - .095, d - .08, 1.03, 1.10, flat('#141018', .4))
    q = [(x - .34, d + .04, 1.20), (x - .10, d + .04, 1.235), (x + .12, d + .04, 1.27), (x + .40, d + .04, 1.31)]
    g.tube([q[0], q[1]], .040, br, 14)
    g.tube([q[1], q[2]], .056, paint(BLUE, .3, .1, .2), 14)
    g.tube([q[2], q[3]], .078, br, 14)
    plate(g, 243, 202, 33, 8, 'VIEW 50c', -.24)
    # the valve wheel (x 310)
    x, d, z = X(310), -.22, .92
    g.tube([(x, d + .02, z), (x, -.02, z), (x, -.02, .1)], .034, br, 8)
    red = paint('#c23a3a', .3, .1, .2)
    g.lathe([(.205, -.022), (.235, 0), (.205, .022), (.178, 0), (.205, -.022)], x, d - .02, z, red, 26, 'y')
    for k in range(5):
        a = k * 1.2566 + .3
        g.tube([(x, d - .02, z), (x + .20 * math.sin(a), d - .02, z + .20 * math.cos(a))], .016, red, 5)
    g.ball(x, d - .03, z, .045, br, 10)
    plate(g, 283, 203.5, 31, 13, 'MORE HILL\nLESS HILL', -.055, '#f4ead0', flat('#2c3c78', .4), .74)
    # the velvet bench: rope, carpet, plate
    for u in (324, 396):
        g.lathe([(.12, 0), (.125, .015), (.115, .03), (.03, .06), (.018, .09), (.018, .78), (.032, .80), (.032, .86), (.015, .88), (.038, .92), (.030, .955), (0, .965)], X(u), D(219.5), 0, br, 18)
    y0 = D(219.5)
    g.tube([(X(324) + X(72) * i / 20, y0, .82 - .22 * (1 - (i / 10 - 1) ** 2)) for i in range(21)], .028, cloth('#8c2f58'), 8)
    plate(g, 360, 186.6, 60, 8, 'ONE GUEST AT A TIME', y0 - .06)
    # parcels, outside
    x, d = X(500), .34
    for i, (a, b, w, h, c) in enumerate(((-.42, .0, .40, .34, '#b8895a'), (.02, .0, .44, .26, '#c89a68'), (.40, .0, .26, .42, '#a87a4c'), (-.10, .30, .34, .22, '#d0a878'))):
        g.box(x + a - w / 2, x + a + w / 2, d - .16, d + .16, 1.0 + b, 1.0 + b + h, cloth(c))
        s_ = flat('#f0e4c8' if i != 1 else '#c84a4a', .8)
        g.box(x + a - .012, x + a + .012, d - .168, d - .16, 1.0 + b, 1.0 + b + h, s_)
        g.box(x + a - w / 2, x + a + w / 2, d - .172, d - .165, 1.0 + b + h * .52, 1.0 + b + h * .52 + .024, s_)
    net = cloth('#e0d4b4')
    for k in range(12):
        a, b = x - .72 + k * .12, x - .72 + (k + 1) * .12
        for j in range(3):
            g.tube([(a, d - .20, .98 + j * .13), (b, d - .20, .98 + (j + 1) * .13)], .008, net, 3)
            g.tube([(b, d - .20, .98 + j * .13), (a, d - .20, .98 + (j + 1) * .13)], .008, net, 3)
    g.tube([(x - .74, d - .20, 1.38), (x + .74, d - .20, 1.38)], .022, br, 6)
    for e in (-.74, .74):
        g.tube([(x + e, d - .20, 1.38), (x + e, d - .20, .96), (x + e, .05, .90)], .018, br, 6)
    plate(g, 500, 202.5, 60, 9, 'PARCELS OUTSIDE', -.06)
    # STAFF: two tubes on a string, and the boards behind the plank
    tb = cloth('#b8946a')
    x, d = X(742), -.14
    g.tube([(x - .22, -.05, 1.0), (x - .10, d, .80), (x + .10, d, .80), (x + .22, -.05, 1.0)], .008, cloth('#e0d4b4'), 4)
    for e in (-.075, .075):
        g.lathe([(.068, -.10), (.068, .10)], x + e, d - .02, .74, tb, 14, 'z')
        g.lathe([(.0, 0), (.055, 0)], x + e, d - .02, .845, flat('#2a2028', .8), 12, 'z')
    g.box(x - .15, x + .15, d - .10, d - .092, .70, .76, flat('#d8d8c8', .7))
    # the driver's own: a kettle on the rail
    x, d = X(806), -.12
    g.box(x - .24, x + .24, d - .14, d + .14, 1.02, 1.05, br)
    g.tube([(x - .20, d + .1, 1.02), (x, .04, .86), (x + .20, d + .1, 1.02)], .014, br, 5)
    ke = paint('#c84a3a', .3, .1, .2)
    g.lathe([(0, 0), (.13, 0), (.15, .05), (.12, .16), (.05, .20), (.05, .22), (0, .24)], x - .04, d, 1.10, ke, 20)
    g.tube([(x - .15, d, 1.17), (x - .24, d, 1.27)], .024, ke, 7)
    g.tube([(x - .13, d, 1.27), (x - .10, d, 1.42), (x + .02, d, 1.42), (x + .05, d, 1.27)], .014, flat('#2a2430', .5), 6)
    g.lathe([(.06, 0), (.07, .05)], x - .04, d, 1.05, emit('#5a8aff', 2., 1.4), 10)
    g.lathe([(0, 0), (.04, 0), (.055, .09)], x + .17, d - .04, 1.05, flat('#f0ead8', .4), 12)
    plate(g, 105, 202.5, 62, 8.4, 'GUESTS MAY ADMIRE', -.06)
    g.build()
    ch = flat('#efe8d8', .9)
    geo.text('ROOM FOR ONE MORE', X(722), Z(203.4, -.02), .19, ch, HAND, y=-.02, ext=.002, bev=0, name='more sharp')
    t = G('tally noink flat')
    for i in range(4):                                        # fifty years, in fives
        for k in range(4):
            t.box(X(577 + i * 10 + k * 1.7), X(577.6 + i * 10 + k * 1.7), -.014, -.006, Z(207), Z(199.6), ch)
        t.poly([(X(575.8 + i * 10), -.016, Z(205.6)), (X(584 + i * 10), -.016, Z(200.8)), (X(584 + i * 10), -.016, Z(199.9)), (X(575.8 + i * 10), -.016, Z(204.7))], ch)
    t.build()
    with grab() as o:                                         # the tag at the tubes
        h, x = G('freetag'), X(771)
        h.tube([(x, -.09, .98), (x, -.09, .90)], .008, cloth('#e0d4b4'), 4)
        h.box(X(757.5), X(784.5), -.10, -.09, Z(206.6, -.1), Z(192, -.1), flat('#e8dcc0', .9))
        h.build()
        for r_, (q, v) in enumerate((('VIEW.', 196), ('FREE.', 202.6))):
            geo.text(q, x, Z(v, -.1), .21, flat('#a83246' if r_ else INK, .8), CAPS, y=-.105, ext=.001, bev=0, name=f'free{r_} sharp')
    K.sprite('freetag', 'sway', 771, SY(.98, -.09), o, amp=2.2, speed=.6)


def small_gate(g, u0, u1, d=0., z=0., h=1.05):
    """the folding gate, folded away: the game draws it when it shuts"""
    b, c = ms.gilt(), X((u0 + u1) / 2)
    for i in range(6):
        x = c - .15 + i * .06
        g.tube([(x, d - .06 - .02 * (i % 2), z + .02), (x, d - .06 - .02 * (i % 2), z + h)], .017, b, 6)
        if i < 5:
            for j in range(5):
                q = z + .10 + j * .19
                g.tube([(x, d - .09, q), (x + .06, d - .09, q + .14)], .008, b, 4)
                g.tube([(x, d - .085, q + .14), (x + .06, d - .085, q)], .008, b, 4)
    g.box(c - .19, c + .19, d - .13, d - .02, z + h, z + h + .05, b)
    g.lathe([(.05, 0), (.06, .04), (.0, .10)], c, d - .07, z + h + .05, b, 12)


# ================================================================================================= floor
@art2d.cached
def _chalk_rug(v=2):
    im = Image.new('RGBA', (560, 260), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(4)
    c = (238, 232, 220, 215)

    def ln(a, b, w=5):
        n = 24
        p = [(a[0] + (b[0] - a[0]) * i / n + r.uniform(-1.6, 1.6), a[1] + (b[1] - a[1]) * i / n + r.uniform(-1.6, 1.6)) for i in range(n + 1)]
        d.line(p, fill=c, width=w)
    for m in (30, 54):
        x0, y0, x1, y1 = m + 14, m, 546 - m, 260 - m
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            ln(a, b)
    for i in range(12):                                       # tassels
        y = 34 + i * 17.5
        ln((44, y), (16, y + 5), 4)
        ln((516, y), (546, y + 5), 4)
    for i in range(3):
        x = 160 + i * 120
        for a, b in (((x, 80), (x + 46, 130)), ((x + 46, 130), (x, 180)), ((x, 180), (x - 46, 130)), ((x - 46, 130), (x, 80))):
            ln(a, b, 4)
    return im


@art2d.cached
def _rug(v=2):
    im = Image.new('RGB', (560, 260), '#6e2748')
    d = ImageDraw.Draw(im)
    for m, c in ((14, '#d8b070'), (22, '#4a1c3c'), (48, '#d8b070'), (54, '#7c2f50')):
        d.rectangle((m, m, 559 - m, 259 - m), fill=c)
    for i in range(3):
        x = 160 + i * 120
        d.polygon([(x, 74), (x + 50, 130), (x, 186), (x - 50, 130)], fill='#d8b070')
        d.polygon([(x, 92), (x + 34, 130), (x, 168), (x - 34, 130)], fill='#33507e')
    return im


@art2d.cached
def _moon_floor(v=4):
    """light of the open sky on the boards, with the ribs' shadows; soft"""
    im = Image.new('L', (640, 420), 0)
    d = ImageDraw.Draw(im)
    d.polygon([(70, 0), (520, 0), (630, 420), (180, 420)], fill=74)
    for a in (292,):
        d.polygon([(a - 8, 0), (a + 8, 0), (a + 122, 420), (a + 104, 420)], fill=24)
    for y in (130, 300):
        d.rectangle((0, y, 640, y + 16), fill=34)
    d.ellipse((150, 40, 330, 110), fill=22)                   # the umbrella
    im = im.filter(ImageFilter.GaussianBlur(9))
    k = Image.linear_gradient('L').resize((640, 420)).point(lambda q: int(255 * max(0., 1 - (q / 255) ** 1.6 * 1.02)))
    a = Image.composite(im, Image.new('L', im.size, 0), k)
    out = Image.new('RGBA', im.size, (150, 186, 255, 0))
    out.putalpha(a)
    return out


@art2d.cached
def _dim(v=2):
    """a soft dark band: under the wall and where the canvas keeps the sky out"""
    im = Image.new('RGBA', (64, 256), (14, 16, 44, 0))
    im.putalpha(Image.linear_gradient('L').resize((64, 256)).point(lambda q: int(120 * (1 - q / 255) ** 1.8)))
    return im


@art2d.cached
def _boards(v=3):
    """every board has aged by itself; darker towards the viewer; shadows of the posts"""
    W, H = 1960, 700
    a, r = Image.new('L', (W, H), 0), random.Random(21)
    d = ImageDraw.Draw(a)
    for i in range(76):
        x = i * 26
        d.rectangle((x, 0, x + 25, H), fill=int(max(0, r.gauss(13, 13))))
        if r.random() < .55:                                  # some have an end, with two nails
            q = r.randint(120, H - 60)
            d.rectangle((x, q, x + 25, q + 4), fill=62)
            for y in (q - 15, q + 13):
                d.ellipse((x + 11, y, x + 14, y + 8), fill=58)
    sh = Image.new('L', (W, H), 0)
    e = ImageDraw.Draw(sh)
    for i in range(7):
        x = 80 + 260 * i
        e.polygon([(x - 7, 0), (x + 7, 0), (x + 150, 420), (x + 118, 420)], fill=54)
    k = Image.linear_gradient('L').resize((W, H))
    sh = Image.composite(Image.new('L', (W, H), 0), sh.filter(ImageFilter.GaussianBlur(6)), k.point(lambda q: min(255, int(q * 1.7))))
    front_ = k.point(lambda q: int(72 * max(0., q / 255 - .52) / .48))
    a = Image.merge('RGB', (a, sh, front_))
    import numpy as np
    n = np.asarray(a, np.float32).sum(-1).clip(0, 160).astype('uint8')
    out = Image.new('RGBA', (W, H), (22, 26, 66, 0))
    out.putalpha(Image.fromarray(n))
    return out


@art2d.cached
def _pool(v=2):
    im = Image.new('L', (400, 300), 0)
    ImageDraw.Draw(im).ellipse((90, 66, 310, 234), fill=78)
    im = im.filter(ImageFilter.GaussianBlur(34))
    out = Image.new('RGBA', im.size, (255, 200, 128, 0))
    out.putalpha(im)
    return out


def floor(K):
    f = lambda p, u0, u1, y0, y1, z, n, **k: floor_card(p, X((u0 + u1) / 2), (D(y0) + D(y1)) / 2, X(u1 - u0), D(y0) - D(y1), z=z, name=n + ' floor noink flat', **k)
    f(_dim(), -200, K.W + 200, 214.6, 236, .0075, 'dim')
    f(_boards(), -10, 970, 215, 389, .0070, 'boards')
    for i, u in enumerate((118, 250, 382, 512)):
        f(_pool(), u - 74, u + 74, 224, 306, .0080 + i * .0001, f'pool{i}', glow=.25)
    f(_moon_floor(), 556, 900, 216, 372, .0085, 'moon', glow=.30)
    f(_rug(), 326, 394, 219, 240, .0095, 'rug')
    f(_chalk_rug(), 601, 651, 219, 240.5, .0100, 'chalkrug')
    r, g = random.Random(12), G('dropped noink flat')
    pet = (flat('#c8506a', .9), flat('#b8405a', .9))
    for u, v in ((178, 225), (185, 231), (170, 236), (199, 229), (437, 226), (444, 234), (425, 231), (214, 262), (463, 270)):       # petals under the roses
        a = r.random() * 3
        g.poly([(X(u) + .07 * math.cos(a + k * 1.257), D(v) + .20 * math.sin(a + k * 1.257), .012) for k in range(5)], r.choice(pet))
    st_ = flat('#6f7c94', .9)
    for i in range(26):                                       # scuffs, along the way everybody goes
        u, v = r.uniform(30, 930), r.gauss(286, 26)
        if 222 < v < 340:
            l = r.uniform(.15, .45)
            g.quadz(X(u), X(u) + l, D(v), D(v) + .035, .0068, st_ if u < 560 else flat('#56505a', .9))
    for u, v in ((232, 246), (524, 304), (872, 258)):         # brass screws and a cork
        g.lathe([(.05, 0), (.05, .02), (0, .024)], X(u), D(v), .006, flat('#a8895a', .5), 10)
    g.build()


# ================================================================================================= the hill: things on the layers
@art2d.cached
def _moon(v=2):
    im = Image.new('L', (160, 160), 0)
    d = ImageDraw.Draw(im)
    d.ellipse((30, 30, 130, 130), fill=255)
    d.ellipse((12, 22, 112, 122), fill=0)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new('RGBA', im.size, (255, 246, 220, 0))
    out.putalpha(im)
    return out


GA, RO = .62, .40                                             # must be the parallax of the layers `gardens` and `roofs`: that is how the game finds them


def hill_things(K):
    SHARED.clear()
    d1 = 2.8
    wd, ir, wh = wood('#8a6a4a'), flat('#28304a', .6), flat('#eef0f6', .8)
    lf = leaf('#357a50', '#5a9a62')

    def sign(name, u, v, w, h, rows, bg='#f0ead8', c=INK, th=.24):
        def f(g, P):
            x, y, z = P(u, v)
            g.box(x - w / 2 / S, x + w / 2 / S, y - .03, y, z - h / 2 / 26.63, z + h / 2 / 26.63, flat(c, .6))
            g.box(x - w / 2 / S + .04, x + w / 2 / S - .04, y - .04, y - .03, z - h / 2 / 26.63 + .04, z + h / 2 / 26.63 - .04, flat(bg, .7))
            for i, t in enumerate(rows):
                geo.text(t, x, z + h / 26.63 * (.5 - (i + .5) / len(rows)), th, flat(c, .7), CAPS, y=y - .045, ext=.001, bev=0, name=f'{name}{i} sharp flat')
        far(K, name, GA, d1, f)
    sign('beware', 192, 133, 50, 17, ('BEWARE OF', 'THE GUESTS'))
    sign('private', 392, 131, 34, 9, ('PRIVATE',), '#2c4a78', CREAM)
    sign('alsoprivate', 880, 131, 52, 9, ('ALSO PRIVATE',), '#2c4a78', CREAM)

    def pear(g, P):                                           # an espalier: arms held out, six pears, one bitten
        g.tube([P(302, 147), P(302, 119)], .045, wd, 6)
        for j, v in enumerate((140, 131, 122)):
            w = 31 - j * 3
            g.tube([P(302 - w, v - 1.5), P(302 - w * .5, v), P(302, v + 1), P(302 + w * .5, v), P(302 + w, v - 1.5)], .028, wd, 5)
            for k in range(-4, 5):
                if k:
                    x, y, z = P(302 + w * k / 4.3, v - 1.6)
                    g.leaves(x, y - .06, z - .06, .13, .14, lf, 13, .085)
        for i, (u, v) in enumerate(((284, 143), (320, 143), (282, 134), (322, 134), (290, 125), (314, 125))):
            x, y, z = P(u, v, -.16)
            m = flat('#d8c050', .6)
            g.ball(x, y, z, .085, m, 12, rz=.085)
            g.ball(x, y, z + .075, .05, m, 10, rz=.07)
            if i == 3:
                g.ball(x + .07, y - .05, z + .01, .055, flat('#f6f0d8', .8), 10)
    far(K, 'pear', GA, d1, pear)

    def shoe(g, P):                                           # the other one, on the lamp of the garden wall
        x, y, z = P(486, 124)
        g.tube([(x, y, z + .1), (x, y - .22, z + .12), (x + .10, y - .26, z)], .02, ir, 6)
        g.lathe([(.05, 0), (.14, -.12), (.12, -.14), (0, -.14)], x + .10, y - .26, z, ir, 12)
        g.ball(x + .10, y - .26, z - .16, .07, emit('#fff0d0', 4, 2.2), 10)
        m = flat('#d83a5a', .4)
        q = x - .12
        g.slab([(q - .16, z + .10), (q - .10, z + .13), (q + .02, z + .02), (q + .16, z - .02), (q + .17, z - .07), (q + .02, z - .06), (q - .10, z + .02), (q - .14, z - .10), (q - .165, z - .10)], y - .32, y - .22, m)
    far(K, 'othershoe', GA, d1, shoe)

    def gate(g, P):                                           # a door in the wall, two bottles of milk
        x, y, z = P(560, 146)
        g.box(x - .52, x + .52, y - .05, y, z, z + 1.12, wh)
        g.box(x - .38, x + .38, y - .07, y - .05, z, z + .98, paint('#2f7a78', .4, .1, .2))
        for q in (-.19, 0, .19):
            g.box(x + q - .008, x + q + .008, y - .075, y - .07, z + .05, z + .94, flat('#1c4a4c', .7))
        g.ball(x + .28, y - .09, z + .48, .035, flat('#e0b050', .4), 8)
        g.quad(x - .13, x + .13, z + .62, z + .82, y - .08, emit('#ffc878', 2.2, 1.5))
        for q in (.52, .66):
            g.lathe([(.05, 0), (.05, .16), (.025, .22), (.03, .26)], x + q, y - .15, z, flat('#f8f6f0', .3), 10)
    far(K, 'gardendoor', GA, d1, gate)

    def jacket(g, P):                                         # the gardener's: hook, jacket, BACK SOON
        x, y, z = P(628, 121)
        g.tube([(x, y, z), (x, y - .1, z), (x, y - .12, z + .05)], .02, ir, 5)
        c = cloth('#5a7a5a')
        g.slab([(x - .10, z), (x + .10, z), (x + .30, z - .14), (x + .24, z - .32), (x + .19, z - .26), (x + .20, z - .74), (x - .20, z - .74), (x - .19, z - .26), (x - .24, z - .32), (x - .30, z - .14)][::-1], y - .12, y - .04, c)
        g.box(x - .01, x + .01, y - .128, y - .12, z - .74, z - .04, flat('#2e4634', .8))
        x2, _, z2 = P(664, 134)
        for sd in (-.17, .17):                                # the ladder
            g.tube([(x2 + sd, y - .30, z2 - .46), (x2 + sd, y - .06, z2 + .62)], .024, wd, 5)
        for k in range(5):
            t = (k + .6) / 5
            g.tube([(x2 - .17, y - .30 + .24 * t, z2 - .46 + 1.08 * t), (x2 + .17, y - .30 + .24 * t, z2 - .46 + 1.08 * t)], .018, wd, 5)
    far(K, 'jacket', GA, d1, jacket)

    def line(g, P):
        g.tube([P(706 + 88 * i / 12, 119.5 + 7 * (1 - (i / 6 - 1) ** 2), -.1) for i in range(13)], .010, wh, 4)
        for u in (706, 794):
            g.tube([P(u, 119.5, 0), P(u, 119.5, -.12)], .022, ir, 5)
    far(K, 'washline', GA, d1, line)
    zc = lambda u: 119.5 + 7 * (1 - ((u - 750) / 44) ** 2)

    def pyjama(g, P):
        x, y, z = P(730, zc(730), -.12)
        a, b = cloth('#7aa0d8'), cloth('#f2ecdc')
        for k in range(7):                                    # striped, and very long in the leg
            q = -.21 + k * .06
            g.box(x + q, x + q + .06, y - .02 - .01 * (k % 2), y, z - .52, z, a if k % 2 else b)
        for sd in (-1, 1):
            for k in range(4):
                g.poly([(x + sd * .21, y - .02, z - .0 - k * .055), (x + sd * .21, y - .02, z - .055 - k * .055), (x + sd * .42, y - .02, z - .32 - k * .045), (x + sd * .45, y - .02, z - .27 - k * .045)][::sd], a if k % 2 else b)
    far(K, 'pyjama', GA, d1, pyjama, 'sway', (730, zc(730)), amp=3.2, speed=.6)

    def legs(g, P):
        x, y, z = P(757, zc(757), -.12)
        a, b = cloth('#7aa0d8'), cloth('#f2ecdc')
        for sd in (-1, 1):
            for k in range(3):
                q = sd * .10 - .09 + k * .06
                g.box(x + q, x + q + .06, y - .02 - .01 * (k % 2), y, z - .72, z, b if k % 2 else a)
    far(K, 'pyjamalegs', GA, d1, legs, 'sway', (757, zc(757)), amp=4., speed=.72)

    def socks(g, P):
        for u, c in ((774, '#d84a4a'), (781, '#d84a4a'), (788, '#4a8a6a')):
            x, y, z = P(u, zc(u), -.12)
            g.slab([(x - .05, z), (x + .05, z), (x + .05, z - .26), (x + .14, z - .30), (x + .13, z - .37), (x - .02, z - .37), (x - .05, z - .30)][::-1], y - .02, y, cloth(c))
    far(K, 'socks', GA, d1, socks, 'sway', (781, zc(781)), amp=5., speed=.85)

    def peacock(g, P):                                        # on the hedge of the upper terrace; at the top of the ride he stands against the city
        x, y, z = P(716, 63)
        b, t, e = flat('#3a78e0', .5), flat('#2f9a7c', .6), flat('#f0cc58', .5)
        g.slab([(x + .02, z + .36), (x + .55, z + .30), (x + 1.25, z - .12), (x + 1.42, z - .46), (x + 1.22, z - .62), (x + .82, z - .40), (x + .30, z + .02), (x, z + .06)][::-1], y - .02, y + .04, t)
        for u, v, k in ((1.26, -.44, 1.2), (1.04, -.40, 1), (1.14, -.20, 1), (.88, -.14, 1), (.92, .02, .8), (.66, .02, .8), (.62, .18, .7), (.42, .16, .6)):
            g.ball(x + u, y - .05, z + v, .070 * k, e, 10)
            g.ball(x + u, y - .10, z + v, .038 * k, flat('#24489a', .5), 8)
        g.ball(x - .02, y - .04, z + .24, .25, b, 18, rz=.19)
        g.tube([(x - .16, y - .04, z + .30), (x - .27, y - .04, z + .52), (x - .22, y - .04, z + .78)], [.12, .075, .06], b, 10)
        g.ball(x - .24, y - .05, z + .84, .095, b, 14)
        g.slab([(x - .42, z + .82), (x - .32, z + .79), (x - .32, z + .87)], y - .08, y - .03, e)
        g.ball(x - .265, y - .14, z + .87, .026, wh, 8)
        for k in (-1, 0, 1):
            g.tube([(x - .22, y - .05, z + .92), (x - .19 + k * .07, y - .05, z + 1.07)], .010, b, 3)
            g.ball(x - .19 + k * .07, y - .05, z + 1.08, .028, t, 6)
        for q in (-.07, .07):
            g.tube([(x + q, y, z + .08), (x + q, y, z - .08)], .018, flat('#c8a868', .7), 4)
    far(K, 'peacock', GA, d1, peacock)

    def garland(g, P):                                        # bulbs over the table laid for two
        w = [P(18 + 134 * i / 16, 62 + 14 * (1 - (i / 8 - 1) ** 2)) for i in range(17)]
        g.tube(w, .012, ir, 4)
        for i in range(1, 16, 2):
            x, y, z = w[i]
            g.ball(x, y - .03, z - .09, .062, emit(('#ffd890', '#ffb070', '#ffe8b8')[i // 2 % 3], 4, 2.1), 10)
    far(K, 'garland', GA, d1, garland)

    d2 = 6.
    dkm = flat('#1c2648', .8)

    def aerial(g, P, u=0, v=0, k=0):
        g.tube([P(u, v), P(u, v - 17)], .022, dkm, 5)
        for i, (q, w) in enumerate(((16, 7), (13, 5.5), (10, 4))[:3 - k]):
            g.tube([P(u - w, v - q), P(u + w, v - q)], .016, dkm, 4)
            for e in (-1, 1):
                g.tube([P(u + e * w, v - q - 1.8), P(u + e * w, v - q + 1.8)], .014, dkm, 4)
        if k:
            x, y, z = P(u - 2, v - 18.4)
            g.ball(x, y, z, .10, dkm, 10, rz=.075)
            g.ball(x + .10, y, z + .06, .05, dkm, 8)
    for i, (u, v) in enumerate(ROOF_AT[:3]):
        far(K, f'aerial{i}', RO, d2, lambda g, P, u=u, v=v, i=i: aerial(g, P, u, v, i % 2))
    u, v = ROOF_AT[3]

    def tom(g, P):                                            # a cat on the ridge, black against the lights
        x, y, z = P(u, v)
        g.ball(x, y, z + .20, .19, dkm, 14, rz=.24)
        g.ball(x - .06, y - .05, z + .50, .125, dkm, 12)
        for sd in (-1, 1):
            g.slab([(x - .06 + sd * .08 - .04, z + .58), (x - .06 + sd * .08 + .04, z + .58), (x - .06 + sd * .09, z + .71)], y - .07, y - .03, dkm)
            g.ball(x - .06 + sd * .045, y - .17, z + .51, .020, emit('#e8e890', 3, 1.8), 6)
    far(K, 'rooftom', RO, d2, tom)
    far(K, 'rooftail', RO, d2 + .05, lambda g, P: g.tube([P(u + 4, v - 2), P(u + 8, v - 1), P(u + 11, v - 5), P(u + 10, v - 9)], .040, dkm, 6), 'sway', (u + 4, v - 2), amp=9, speed=.5)
    for (name, par), o in SHARED.items():
        b = geo.bounds(o)
        K.sprite(name, 'still', b[0], b[2], o, parallax=par)
    with grab() as o:
        card(_moon(), X(706), Z(8, 7.), 34 / S, 34 / 26.63, y=7., glow=1.5, name='moon noink flat')
        sp.halo(X(706), Z(8, 7.), 1.5, '#c8d8ff', .26, 7.1)
    K.sprite('crescent', 'still', 706, 8, o, parallax=.05)


ROOF_AT = [(96, 92), (330, 92), (520, 92), (214, 92)]         # places on the ridges of the layer `roofs`, as it hangs at the bottom of the ride


# ================================================================================================= in front of the fight
def front(K):
    dk, au, y = flat('#1a1e34', .5), flat('#6a5a40', .4), 396
    d = D(y)
    with grab() as o:                                         # more hats
        g, x = G('fg hats'), X(205)
        for q, z, r_, h, c in ((0, 0, .80, .62, '#3a2444'), (.12, .64, .64, .50, '#26345c'), (-.04, 1.16, .46, .40, '#4a2c3c')):
            g.lathe([(0, 0), (r_, 0), (r_, h * .72)], x + q, d + .3, z, flat(c, .8), 32)
            g.lathe([(r_ * 1.05, h * .66), (r_ * 1.05, h), (0, h + .02)], x + q, d + .3, z, flat(hexmix(c, '#ffffff', .10), .8), 32)
            g.box(x + q - .05, x + q + .05, d + .3 - r_ * 1.06 - .02, d + .3, z, z + h, au)
        for sd in (-1, 1):
            g.ball(x - .04 + sd * .17, d + .1, 1.66, .17, au, 12, rz=.10)
        g.build()
    K.front('hatboxes', [(205, y)], o, parallax=1.2, soft=.5)
    with grab() as o:                                         # champagne, on its way up
        g, x = G('fg bucket'), X(560)
        g.lathe([(.34, 0), (.34, .04), (.06, .10), (.05, .80), (.10, .86)], x, d + .2, 0, au, 20)
        g.lathe([(.0, 0), (.26, .0), (.38, .50), (.42, .52), (.42, .56), (.36, .56)], x, d + .2, .86, flat('#4a5064', .3), 28)
        g.tube([(x + .06, d + .2, 1.1), (x + .22, d + .2, 1.75)], .13, dk, 14)
        g.tube([(x + .22, d + .2, 1.75), (x + .30, d + .2, 2.08)], [.12, .05], au, 12)
        g.build()
    K.front('bucket', [(560, y)], o, parallax=1.2, soft=.5)
    with grab() as o:                                         # a palm that is allowed to travel with the guests
        g, x = G('fg palm noink'), X(925)
        g.lathe([(.36, 0), (.46, .52), (.50, .54), (.50, .62), (.42, .62)], x, d + .2, 0, flat('#3a2a44', .6), 24)
        lf = leaf('#1c3c40', '#2c5450')
        r = random.Random(6)
        for i in range(11):
            a = -1.35 + 2.7 * i / 10
            l = r.uniform(1.0, 1.45)
            p = [(x + l * t * math.sin(a), d + .2 - .1 * math.cos(i), .60 + l * (1.5 * t * math.cos(a * .8) - .75 * t * t)) for t in (j / 8 for j in range(9))]
            g.tube(p, .018, lf, 4)
            for j in range(2, 9):
                px, py, pz = p[j]
                for sd in (-1, 1):
                    g.poly([(px, py, pz), (px + sd * .16 + .06 * math.sin(a), py - .01, pz - .20), (px + .05 * math.sin(a), py - .01, pz + .05)][::sd], lf)
        g.build()
    K.front('palm', [(925, y)], o, parallax=1.2, soft=.5)


# =================================================================================================
def build(K):
    keep, ms.gate_ = ms.gate_, small_gate                     # the gates stand folded away, the game shuts them
    try:
        ms.summer_car(K, 0, K.W, stand=(820, 920), bench=640, lanterns=False, ceiling=False)
    finally:
        ms.gate_ = keep
    ceiling(K)
    under_canvas(K)
    cat(K)
    open_roof(K)
    hanging(K)
    rail(K)
    floor(K)
    hill_things(K)
    front(K)
    K.add_ambient('steam', 797, 176, w=6, h=4, rate=1.4)
    K.add_ambient('leaves', 480, 150, w=900, h=60, rate=.35)
    ms.bulb(X(872), -1.2, 2.3, 34, '#ffd49a', .4)
    K.glow(866, 172, 40, '#ffe0b0', .14)
    K.glow(690, 60, 120, '#a8c4ff', .08)
    uptown.pier_open(K, dy=-46)                               # the layer `skyline` hangs that much higher; they sink with it
