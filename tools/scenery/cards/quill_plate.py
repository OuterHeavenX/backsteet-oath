"""THE BRASS PLATE. Everett Quill, counsel, is taken off the wall of the Greyline tower.
Early grey morning, white marble without one warm place; a single stripe of sun has come round the corner and found the plate, which hangs by
its last screw in the gloves of the young porter. Pale rectangles where the other plates were. On the pavement his whole practice in one
cardboard box. Who looks twice: the file in the box (CLIENT: DIFFICULT), the diploma (ON THIRD ATTEMPT), the plant."""
import math
import random

import bpy                                                                     # before mathutils
from mathutils import Vector
from PIL import Image, ImageDraw

from kit import art2d, life
from kit import marble as mb
from scn import core, geo, rig
from scn.all import *

DISTRICT, MOOD, FOOT, WIDTH, LAYERS = 'uptown', None, 214., 340., []
VIEW = (97., 241., 139., 229.)
LOOK = dict(exposure=1.12, sat=1.04, contrast=1.08, shadow_tint='#33508a', light_tint='#ffe2ac', tint=.10, bloom=.40, bloom_at=1.25, ink='#141626')
PRINT = dict(warm=.02)
SERIF, BEBAS, MARK = 'AbrilFatface-Regular.ttf', 'BebasNeue-Regular.ttf', 'PermanentMarker-Regular.ttf'
INK = '#241a18'


# ------------------------------------------------------------------------------------------------ helpers (also for the other cards of this label)
def beam(d, power, color, quads, angle=.6, y=0.):
    """sun that only comes through holes: quads = [[(u, screen y) x 4], ..] as they fall on the upright plane y metres deep, clockwise from the upper left.
    One call for all holes: a second beam would stand in the shade of the first one's screen"""
    F = rig.FAR
    kx, kz = d[0] / d[1], -d[2] / d[1]
    o = geo.sun(d, power, color, angle)
    g, m, W = G('sun screen noink'), flat('#000000'), 60.
    qs = [[(u / core.S, Z(v, y)) for u, v in q] for q in quads]
    at = lambda x, z: (x - kx * (F + y), -F, z + kz * (F + y))
    row = lambda a, b, lo, hi: g.poly([at(a, lo), at(b, lo), at(b, hi), at(a, hi)], m)
    zs = [z for q in qs for _, z in q]
    lo, hi, n = min(zs), max(zs), 220
    row(-W, W, -W, lo)
    row(-W, W, hi, W)
    for i in range(n):                                                        # the screen is laid in thin rows that leave the holes open
        za, zb = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        zm, cut = (za + zb) / 2, []
        for q in qs:
            xs = [p[0] + (r[0] - p[0]) * (zm - p[1]) / (r[1] - p[1]) for p, r in zip(q, q[1:] + q[:1]) if (p[1] > zm) != (r[1] > zm)]
            if len(xs) >= 2:
                cut.append((min(xs), max(xs)))
        x = -W
        for a, b in sorted(cut):
            if a > x:
                row(x, a, za, zb)
            x = max(x, b)
        row(x, W, za, zb)
    ob = g.build()
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False
    return o


class Turn:
    """places things on an upright board that is turned by a (radians, counter-clockwise as seen) round (x, z)"""
    def __init__(s, x, z, a):
        s.x, s.z, s.a, s.c, s.n = x, z, a, math.cos(a), math.sin(a)

    def __call__(s, x, z):
        return s.x + x * s.c - z * s.n, s.z + x * s.n + z * s.c

    def plate(s, g, x0, x1, z0, z1, y0, y1, m):
        g.slab([s(x0, z0), s(x1, z0), s(x1, z1), s(x0, z1)], y0, y1, m)

    def text(s, t, x, z, h, m, f, y, **k):
        px, pz = s(x, z)
        return text(t, px, pz, h, m, f, y=y, rot=-s.a, **k)


@art2d.cached
def diploma(v=3):
    im = Image.new('RGBA', (420, 300), '#f3ead0')
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 405, 285), outline='#8a7038', width=5)
    art2d.line(d, 'DIPLOMA', SERIF, 74, 26, '#3a2a20', 420)
    art2d.line(d, 'IN LAW', SERIF, 48, 108, '#3a2a20', 420)
    art2d.line(d, '3RD ATTEMPT', BEBAS, 52, 172, '#8a2a24', 420)
    d.ellipse((330, 210, 385, 265), fill='#b8302c')
    d.line((60, 256, 190, 250), fill='#3a4a8a', width=5)
    return im


@art2d.cached
def words(rows, w=300, h=200, bg=None, fg='#3a2a22', f=MARK):
    """hand-written or printed rows on a sheet"""
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    d, n = ImageDraw.Draw(im), len(rows)
    for i, t in enumerate(rows):
        ft = art2d.fit(d, t, f, w * .9, h / n * .82)
        b = d.textbbox((0, 0), t, font=ft)
        d.text(((w - b[2] - b[0]) / 2, h * (i + .5) / n - (b[1] + b[3]) / 2), t, font=ft, fill=fg)
    return im


def carton(g, x, y0, y1, z0, w, h, c='#b58c5c', open_=False):
    m, dk = paint(c, .9, .1, .25), flat(shade(c, -0.45), .9)
    if not open_:
        g.box(x - w / 2, x + w / 2, y0, y1, z0, z0 + h, m)
        g.box(x - .035, x + .035, y0 - .004, y0, z0 + h * .62, z0 + h, flat('#d8c090', .5))
        return
    t = .02
    g.box(x - w / 2, x + w / 2, y0, y0 + t, z0, z0 + h, m)
    g.box(x - w / 2, x + w / 2, y1 - t, y1, z0, z0 + h, m)
    g.box(x - w / 2, x - w / 2 + t, y0 + t, y1 - t, z0, z0 + h, m)
    g.box(x + w / 2 - t, x + w / 2, y0 + t, y1 - t, z0, z0 + h, m)
    g.quadz(x - w / 2 + t, x + w / 2 - t, y0 + t, y1 - t, z0 + h * .5, dk)
    g.poly([(x - w / 2, y0, z0 + h), (x - w / 2, y1, z0 + h), (x - w / 2 - .17, y1, z0 + h - .10), (x - w / 2 - .17, y0, z0 + h - .10)], m)
    g.poly([(x + w / 2, y1, z0 + h), (x + w / 2, y0, z0 + h), (x + w / 2 + .16, y0, z0 + h - .13), (x + w / 2 + .16, y1, z0 + h - .13)], m)


def light(K):
    rig.sky('#8ea4c8', '#c3cddc', '#6a7288', .62)
    geo.light('AREA', (X(150), -10., 5.5), 330, '#dfe8f6', 7., (math.radians(66), 0, 0), 4.)
    beam((.55, .80, -.42), 14., '#ffbe68', [[(146, 120), (196, 120), (216, 224), (166, 224)]])


def build(K):
    r = random.Random(5)
    # the wall: big slabs of marble, a plinth, a deep bronze door at the left edge
    g = G('wall')
    st = marble('#ced3da', '#7c8596', .75, .32)
    for j, (z0, z1) in enumerate(((.36, 1.56), (1.56, 2.76), (2.76, 4.2))):
        x = X(119) - (.9 if j % 2 else 0.)
        while x < X(262):
            a, b = max(x, X(119)), x + 1.86
            g.box(a + .006, b - .006, 0., .2, z0 + .006, z1 - .006, st)
            x = b
    g.box(X(119), X(262), .03, .3, 0., 4.2, flat('#6e7686'))
    g.box(X(119), X(262), -.07, .1, 0., .36, marble('#aab1bd', '#6a7386', .9, .25))
    g.build()
    g, br, bz = G('door'), mb.gilt(), paint('#4a4038', .35, .2, .2, metal=.6)
    g.box(X(119) - .16, X(119), -.10, .5, 0., 4.2, marble('#dfe3e8', '#8c94a4', .9, .3))
    g.box(X(80), X(119) - .16, .45, .5, 0., 4.2, flat('#26304a', .12))
    g.box(X(80), X(119) - .20, .36, .45, 0., .30, bz)
    g.box(X(119) - .28, X(119) - .16, .34, .45, 0., 4.2, bz)
    g.tube([(X(119) - .36, .30, .9), (X(119) - .36, .20, 1.0), (X(119) - .36, .20, 2.0), (X(119) - .36, .30, 2.1)], .028, br, 8)
    g.box(X(80), X(119) - .1, .1, .5, 0., .06, marble('#c0c6d0', '#6a7386', .9, .25))
    g.build()
    geo.card(words(('FOR LEASE',), 300, 124, bg='#f4ecd8', fg='#b0281e', f=BEBAS), X(104.6), Z(150, .44), .46, .19, y=.44, rot=.05, name='card sharp')
    # pavement, wet kerb line in front
    g = G('floor noink flat')
    for i in range(-1, 8):
        for j, (a, b) in enumerate(((-.07, -1.25), (-1.25, -3.2))):
            x = X(84) + i * 1.12 + j * .5
            g.box(x + .006, x + 1.114, b + .012, a - .012, -.1, r.uniform(-.002, .002), stone(('#a8adb8', '#9fa5b2', '#b0b4bd')[(i + j) % 3], .55, .35, .3))
    g.box(X(80), X(262), -3.4, 0., -.2, -.03, flat('#5a6072'))
    g.build()

    # where the others hung: clean pale marble, four holes, a drip of rust under one
    g, cl, hole, sh = G('ghosts sharp'), marble('#f4f5f4', '#c8ccd4', .75, .3), flat('#2a2a34'), flat('#99a1b0', .8)
    for u, y, w, h, one in ((217.2, 156, .92, .46, 1), (217.2, 178, .92, .56, 3), (133, 147, .8, .42, 0), (180, 146, .95, .34, 2), (180, 168.5, 1.62, .74, 9)):
        x, z = X(u), Z(y)
        g.box(x - w / 2 - .018, x + w / 2 + .018, -.004, .01, z - h / 2 - .018, z + h / 2 + .018, sh)
        g.box(x - w / 2, x + w / 2, -.009, .01, z - h / 2, z + h / 2, cl)
        for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            hx, hz = x + a * (w / 2 - .06), z + b * (h / 2 - .06)
            g.lathe([(0., -.014), (.022, -.0135), (.022, 0.)], hx, 0., hz, hole, 10, 'y')
            if i == one:
                g.slab([(hx - .008, hz - .16), (hx + .004, hz - .17), (hx + .013, hz), (hx - .013, hz)], -.012, -.010, flat('#b08a68'))
    g.build()

    # the plate itself: its upper right screw still holds
    a = .17
    p, gold, edge = Turn(X(179.5), Z(172.5, -.06), a), paint('#d9a440', .28, .06, .12, metal=.55, coat=.4), paint('#9a6a24', .4, .2, .2, metal=.5)
    g = G('plate')
    p.plate(g, -.84, .84, -.385, .385, -.075, -.035, edge)
    p.plate(g, -.815, .815, -.36, .36, -.083, -.074, gold)
    p.plate(g, -.775, .775, -.322, .322, -.0845, -.082, flat('#5a3a18', .5))
    p.plate(g, -.762, .762, -.309, .309, -.088, -.084, gold)
    sx, sz = p(.70, .25)
    g.lathe([(0., -.115), (.03, -.112), (.042, -.10), (.042, -.08)], sx, 0., sz, brass(), 14, 'y')
    g.box(sx - .03, sx + .03, -.119, -.113, sz - .006, sz + .006, flat('#3a2614'))
    for q in ((-.70, .25), (-.70, -.25), (.70, -.25)):
        hx, hz = p(*q)
        g.lathe([(0., -.0905), (.022, -.0903), (.022, -.08)], hx, 0., hz, hole, 10, 'y')
    g.build()
    ink = flat(INK, .6)
    p.text('EVERETT QUILL', 0., .085, .235, ink, SERIF, -.091, ext=.003, bev=0., width=1.36, name='text sharp')
    p.text('COUNSEL', 0., -.165, .15, ink, SERIF, -.091, ext=.003, bev=0., width=.74, name='text sharp')

    # two cartons, the porter on them, the screwdriver in his glove
    g = G('cartons')
    carton(g, X(138), D(221.5), D(221.5) + .52, 0., .98, .30, '#b58c5c')
    carton(g, X(139), D(221.5) + .03, D(221.5) + .49, .30, .84, .25, '#c29a68')
    g.build()
    geo.card(words(('LEGAL', 'FEES'), 260, 90 * 2, fg='#5a3420'), X(130), .15, .34, .22, y=D(221.5) - .006, name='card sharp')
    geo.card(words(('MORE FEES',), 300, 80, fg='#5a3420'), X(138), .425, .56, .17, y=D(221.5) + .024, name='card sharp')
    py, pu, pz = D(221.5) + .25, 142., .55
    person('porter', X(pu), py, pz, 'carry', 0, glow=.30, pose=dict(hn=(11.4, -22.4), hn_at=None, hand_n='fist', fist_ang_n=0., hf=(16.6, -27.2), hf_at=None, hand_f='open', eb_f='down',
                                                                     fist_ang_f=-80., expr='composed', look=(1., .2), lean=4.))
    # it runs through his fist, behind the fingers, and its tip sits in the lower left screw
    hx, hz = p(-.70, -.25)
    tip, yf = Vector((hx, -.094, hz)), py + .075
    fist = Vector((X(pu + 12.0), yf, Z(SY(pz, py) - 22.2, yf)))
    at = lambda q: tuple(fist + (tip - fist) * q)                     # 0 = in the middle of the fist, 1 = the screw
    g = G('driver')
    red = paint('#d8402c', .3, .05, .1)
    blade = metal('#eef3fa', .30, .2, .1)
    g.tube([at(-.44), at(-.41), at(-.05), at(.22), at(.29)], [.030, .046, .044, .046, .030], red, 12)
    g.tube([at(.27), at(.34)], .027, blade, 10)
    g.tube([at(.33), at(.94), at(.995)], [.019, .019, .025], blade, 8)
    g.build()

    # plates that are down already lean at the foot of the wall
    g = G('down')
    for i, (u, w, h, t) in enumerate(((163, .92, .50, .05), (170, .95, .40, -.04))):
        q, y = Turn(X(u), h / 2 + .02, t), -.12 - i * .09
        q.plate(g, -w / 2, w / 2, -h / 2, h / 2, y - .03, y, edge)
        q.plate(g, -w / 2 + .025, w / 2 - .025, -h / 2 + .025, h / 2 - .025, y - .036, y - .03, gold)
    g.build()
    q = Turn(X(170), .22, -.04)
    q.text('GREYLINE', 0., .06, .13, ink, SERIF, -.25, ext=.002, bev=0., width=.72, name='text sharp')
    q.text('PERMITS', 0., -.09, .09, ink, SERIF, -.25, ext=.002, bev=0., width=.46, name='text sharp')

    office(X(208.5), D(224.5))
    life.bird(K, 'pigeon', 181, 225.5, 'look', 1, k=1.15)


def office(x, y0):
    """a whole law practice in one carton"""
    y1, h = y0 + .55, .50
    g = G('office')
    carton(g, x, y0, y1, 0., 1.04, h, '#c0966a', True)
    g.build()
    geo.card(words(('MY OFFICE',), 420, 110), x, .24, .80, .25, y=y0 - .006, name='card sharp')
    # file, diploma
    g = G('file')
    g.slab([(x - .44, .3), (x - .02, .3), (x - .02, .86), (x - .20, .86), (x - .22, .92), (x - .42, .92), (x - .44, .86)], y0 + .06, y0 + .075, flat('#e2b858', .8))
    g.build()
    geo.card(words(('CLIENT:', 'DIFFICULT'), 300, 190, f=BEBAS), x - .23, .70, .38, .27, y=y0 + .055, name='card sharp')
    t = Turn(x + .06, 1.04, -.10)
    g = G('diploma')
    t.plate(g, -.36, .36, -.27, .27, y1 - .10, y1 - .06, paint('#4a2a1e', .35, .1, .1))
    g.build()
    geo.card(diploma(), t.x, t.z, .64, .46, y=y1 - .106, rot=t.a, name='card sharp')
    # the lamp, craning its neck over the side
    g, gr = G('lamp'), paint('#2f7a58', .3, .05, .1)
    lx, ly = x + .30, y0 + .46
    g.tube([(lx, ly, .3), (lx + .12, ly, .95), (lx + .22, ly, 1.36)], .016, brass(), 8)
    n0 = len(g.v)
    g.lathe([(.03, .13), (.06, .12), (.15, 0.), (.142, 0.), (.05, .11)], lx + .22, ly - .02, 1.24, gr, 20)
    g.build()
    # the plant: three leaves have given notice, the fourth thinks about it
    g, px, py = G('plant noink'), x + .30, y0 + .12
    g.lathe([(0., 0.), (.085, 0.), (.115, .19), (.125, .19), (.125, .23), (0., .225)], px, py, .42, paint('#b8583a', .8, .1, .3), 18)
    for dx, top, dr, c in ((-.16, .20, .26, '#a08a3a'), (.13, .24, .26, '#8a7a3a'), (-.05, .30, .30, '#7f8a48'), (.20, .10, .28, '#a87a3a')):
        pts = [(px, py - .02, .64), (px + dx * .35, py - .03, .64 + top * .8), (px + dx * .8, py - .05, .64 + top), (px + dx * 1.25, py - .06, .64 + top - dr * .55)]
        g.tube(pts, .009, flat(c, .8), 6)
        ex, ey, ez = pts[-1]
        g.poly([(ex, ey, ez + .03), (ex - .045, ey - .01, ez - .05), (ex + dx * .1, ey - .01, ez - .16), (ex + .045, ey - .01, ez - .05)], flat(c, .8))
    g.quadz(X(217), X(219.4), y0 - .16, y0 - .04, .006, flat('#a08a3a', .8))
    g.build()
    # the stick with the silver knob
    g = G('stick')
    a, b = (x - .30, y0 + .40, .1), (x - .60, y0 + .44, 1.36)
    g.tube([a, b], .021, paint('#1c1620', .25, .05, .05), 10)
    g.tube([(b[0] + .012, b[1], b[2] - .06), (b[0], b[1], b[2] + .01)], .028, steel(), 12)
    g.ball(b[0] - .01, b[1], b[2] + .05, .055, metal('#dfe4ec', .18, 0., 0.), 16)
    g.build()
