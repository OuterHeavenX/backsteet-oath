"""Under the Boards: a cathedral of black legs, and one bright slit of sea.

PICTURE  A black ceiling whose boards grow wider as they come over our heads, black piles whose knee braces meet in pointed arches like the nave of a church, and
         between ceiling and sand one strip of burning sea with the sun in it. In the middle one wide pile with a pale patch at eye level: N.V. + T.N., and
         underneath, in another hand, LATE. The broadest beam of the whole evening falls through a missing board exactly there.
LIGHT    Main picture: dusk. The sun comes through the gaps of the boards from the left: a painted mask (gaps) hangs high above the set, so the stripes on piles, boat, crates
         and sand are real light. Sharp and strong on the piles, wide and quiet on the sand where people fight. Violet shade, a copper edge from the sea behind.
         Mood `bulbs` (a4_lights_done): the fair is lit upstairs. The same gaps now let amber, rose, mint and white fall through, the sea behind is the night sea with
         the reflections of the bulbs. It covers the whole room, because the sky in the slit and the light on every pile change with it.
STORIES  Left to right: outfall No. 7 of the harbour wall (THE SEA IS NOT A BIN. B.S.) with two eyes in it that blink; the ladder (TO THE FAIR. ONE AT A TIME. I COUNT.); the pile where Otto, Bea,
         Sam and the CAT were measured, and the cat itself, who has not grown; a swing for whoever is next; a lost straw hat, FOUND, and underneath, later: STILL.; a kite in the beams; thirty
         years of small change under the ticket window, and Birdie's funnel with a hose into a demijohn, RAINY DAY FUND; a swallow's nest, RENT PAID IN SONG; the heart; the tide table (IN. OUT. IN. OUT.);
         a sandcastle of the pier itself, wheel and all, on the wrong side of the tide line; the LOBSTER HOTEL with one guest, who waves; the ship's lantern; a bottle with a letter, a doll's
         shoe; a stranded rowing boat with its name sanded off, all but one C: NOT LOST. RESTING.; the foot of the stair, MIND THE WEED."""
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

from district.boardwalk import HOURS, pick
from kit import art2d
from kit import life
from kit import pier as pr
from kit import skysea as ss
from kit import water as wt
from kit.arch import *
from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, cached
import bpy
from mathutils import Matrix

FINAL = any(q in sys.argv for q in ('--final', '--post', '--redo'))
TAU = 2 * math.pi
NIGHT_CAM = 9640                                                # turns the painted night until the moon's path lies behind the heart
PREVIEW = ['nico', 'tess', 'townb', 'dogs_heavy', 'towna']
PILES = (190, 330, 470, 590, 757, 1163, 1346)                   # the near row, foot line 212; the wide one stands at 700
OPEN = (757, 1163)                                              # between these two the pier ends early: the front beam over open water
SUN = (.55, .40, -.90)
GZ = 9.3                                                        # the mask of the gaps hangs at this height
GX0, GX1, GY0, GY1, GK = -24., 62., -26., -.9, 24               # and covers this ground plan (metres, texels per metre)

LOOK = dict(HOURS['dusk']['LOOK'], exposure=1.10, bloom=.46)
LIGHTMAP = dict(level=.90, floor=.68, tint=(1.03, .985, 1.02))
LAYERS = pick('dusk', 'sea')
STATES = dict(tent=dict(region=(778, 1044, 104, 304), requires='gate:bigtop', moods=('bulbs',)))      # the fair has been open for long when the tent comes


def bulbs(K):
    return K.mood == 'bulbs'                                     # the open fair overhead: another complete picture, because people, crates and every pile stand in its light


# ================================================================================================= light
def spot(u, y, d=.1):
    """where the ray that hits screen point (u, y) at depth d passes through the mask"""
    t = (GZ - Z(y, d)) / -SUN[2]
    return X(u) - SUN[0] * t, d - SUN[1] * t


# pools: x from, x to, y from, y to (on the fronts of the near row), strength
POOLS = [(668, 734, 137, 197, 1.), (308, 352, 134, 176, .85), (176, 206, 128, 196, .62), (772, 832, 134, 178, .70), (1022, 1094, 138, 206, .80), (1204, 1312, 176, 212, .85),
         (440, 486, 150, 210, .72), (576, 606, 140, 172, .60), (18, 60, 130, 172, .60), (1376, 1440, 150, 206, .45), (148, 176, 170, 200, .5), (374, 432, 204, 224, .8), (846, 880, 196, 218, .6), (515, 548, 118, 141, .9)]


@art2d.cached
def gaps(night=False, v=5):
    """what the pier's floor lets through, seen from above: black boards, uneven slits, a few missing ones; at night every slit has the colour of the bulb above it"""
    import numpy as np
    from scn.skypaint import fractal, smooth
    W, H = int((GX1 - GX0) * GK), int((GY1 - GY0) * GK)
    r = random.Random(21)
    im = Image.new('RGB', (W * 2, H * 2), (0, 0, 0))
    d = ImageDraw.Draw(im)
    p = lambda x, y: ((x - GX0) * GK * 2, (GY1 - y) * GK * 2)
    cols = ((255, 176, 84), (255, 176, 84), (255, 214, 150), (255, 96, 124), (255, 186, 96), (104, 236, 186))
    tone = lambda k, i: tuple(int(q * k) for q in (cols[i % 6] if night else (255, 255, 255)))
    lean = -.21
    for ya, yb, k0, lo, hi, step in ((-.9, -4.05, 1., .12, .30, 1.08), (-4.05, GY0, .52, .34, .80, 1.9)):   # over the piles: thin and strong; over the sand: wide and quiet
        x, i = GX0 - 6, 0
        while x < GX1 + 2:
            w = r.uniform(lo, hi)
            if r.random() < .86:
                y = ya
                while y > yb:                                    # broken by the joists
                    e = max(yb, y - r.uniform(2.6, 5.2))
                    q = tone(k0 * r.uniform(.55, 1.), r.randrange(6))
                    f = lambda s: x + lean * (s - ya)
                    d.polygon([p(f(y), y), p(f(y) + w, y), p(f(e) + w, e), p(f(e), e)], fill=q)
                    y = e - r.uniform(.25, .6)
            x += step * r.uniform(.6, 1.45)
            i += 1
    for i, (u0, u1, y0, y1, k) in enumerate(POOLS):
        c = tone(k, (0, 3, 2, 5, 1, 0, 4, 5, 0, 3, 1, 0, 3, 2)[i])
        if i == 0 and night:
            c = (255, 214, 160)
        d.polygon([p(*spot(u, y)) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))], fill=c)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.1))
    a = np.asarray(im, np.float32)
    n = fractal(W, H, 9, 4, np.random.default_rng(5), 3)
    k = .45 + .55 * smooth(.32, .56, n)                          # clouds, legs, a stall above
    gx, gy = spot(700, 165)
    yy, xx = np.mgrid[0:H, 0:W]
    near = np.hypot(xx / GK + GX0 - gx, GY1 - yy / GK - gy)
    k = np.maximum(k, smooth(3.0, 1.6, near))
    return Image.fromarray(np.clip(a * k[..., None], 0, 255).astype('uint8'))


@cached
def gel(path):
    """a film that colours the light that falls through it and stops it where it is black"""
    s = Sh('gel')
    t = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap').outputs[0]})
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = 'CLIP'
    b = s.n('ShaderNodeBsdfTransparent', {'Color': t.outputs[0]})
    s.t.links.new(b.outputs[0], s.out.inputs[0])
    return s.m


def uvmesh(name, pts, uvs, faces, mat, smooth_=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], faces)
    l = me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        f.use_smooth = smooth_
        for i in f.loop_indices:
            l.data[i].uv = uvs[me.loops[i].vertex_index]
    me.materials.append(mat)
    return geo.link(bpy.data.objects.new(name, me))


def light(K):
    n = bulbs(K)
    o = uvmesh('mask noink', [(GX0, GY0, GZ), (GX1, GY0, GZ), (GX1, GY1, GZ), (GX0, GY1, GZ)], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], gel(gaps(n)))
    g = G('mask edge noink')                                     # nothing gets past the mask: neither over the ceiling nor round the ends
    m = flat('#000000')
    g.quadz(-90, 130, GY1, 30, GZ + .01, m)
    g.quadz(-90, 130, -90, GY0, GZ + .01, m)
    g.quadz(-90, GX0, GY0, GY1, GZ + .01, m)
    g.quadz(GX1, 130, GY0, GY1, GZ + .01, m)
    e = g.build()
    for q in (o, e):
        q.visible_camera = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
    if n:
        rig.sky('#2c2f74', '#3c3a7c', '#2a2146', .62)
        geo.sun(SUN, 9., '#ffe4c4', 1.0)
    else:
        rig.sky('#5c58a4', '#a8708c', '#5a3e60', .66)
        geo.sun(SUN, 17., '#ffb478', .9)
    for i in range(6):                                           # the slit itself lights the edge of the sand and the flanks of the piles
        q = geo.light('AREA', (X(120 + i * 240), 2.9, 1.15), (75 if n else 230), '#8a86e8' if n else ('#ffc080' if i < 3 else '#ff9c78'), 8.5, size_y=1.7)
        geo.aim(q, (X(120 + i * 240), -7., .2))
        q.visible_glossy = False
        q = geo.light('AREA', (X(120 + i * 240), -13., 4.2), (240 if n else 290), '#7a78e0' if n else '#b090d8', 9., size_y=3.)   # and the evening in front of the pier
        geo.aim(q, (X(120 + i * 240), 0., 1.6))
        q.visible_glossy = False


# ================================================================================================= small helpers
def links(g, pts, r=.028, m=None):
    g.tube(pts, r, m or metal('#4a4048', .5, .7, .5), 5)


def board(rows, u, y, w, h, d, bg='#efe4cc', fg='#3a2636', rot=0., hang=None, stake=None, glow=.04, font_='BebasNeue-Regular.ttf', border=False, seed=0, frame='#6a4a3a', nails=True):
    """a painted board: middle (u, y), w x h units, front at depth d. hang = screen line its two ropes come from, stake = foot line of its post"""
    x, z, a, b = X(u), Z(y, d), w / 56, h / 53.26
    g = G('board')
    R2 = lambda px, pz: (x + px * math.cos(rot) - pz * math.sin(rot), z + px * math.sin(rot) + pz * math.cos(rot))
    g.slab([R2(-a - .03, -b - .03), R2(a + .03, -b - .03), R2(a + .03, b + .03), R2(-a - .03, b + .03)], d + .008, d + .05, wood(frame, grime=.4))
    if hang:
        for s in (-1, 1):
            p = R2(s * a * .82, b)
            links(g, [(p[0], d + .02, p[1]), (p[0], d + .02, Z(hang, d))], .016, wt.manila('#a89070'))
    if stake:
        g.box(x - .05, x + .05, d + .055, d + .13, 0, z + b * .7, wood('#6a5048', along='z'))
    g.build()
    geo.card(pr.placard(rows, int(w * 9), int(h * 9), bg=bg, fg=fg, font_=font_, border=border, seed=seed, pad=.08), x, z, a * 2, b * 2, d, .85, glow=glow, rot=rot, name='sign sharp')


@art2d.cached
def painted(t, c='#f4ead8', wear=.25, v=1):
    """words painted straight on wood or stone with a broad brush, and what the salt has left of them"""
    r, f = random.Random(len(t)), art2d.font('BebasNeue-Regular.ttf', 120)
    im = Image.new('RGBA', (int(f.getlength(t)) + 24, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((im.width / 2, 57), t, fill=c, font=f, anchor='mm', stroke_width=2, stroke_fill=c)
    a = im.getchannel('A')
    d = ImageDraw.Draw(a)
    for _ in range(int(im.width * wear * .30)):
        x, y, w = r.uniform(0, im.width), r.uniform(0, 110), r.uniform(2, 14)
        d.line((x, y, x + w, y + r.uniform(-1, 1)), fill=r.choice((0, 60, 120)), width=r.choice((1, 2, 3)))
    im.putalpha(a)
    return im


def words(t, u, y, h, d, glow=.05, rot=0.):
    """painted() at screen point (u, y), h units high"""
    w = (art2d.font('BebasNeue-Regular.ttf', 120).getlength(t) + 24) / 110 * h / 28
    geo.card(painted(t), X(u), Z(y, d), w, h / 26.63, d, .9, glow=glow, rot=rot, name=t.lower() + ' sharp')


def shaft(K, u, w, y0=134, y1=212, d=-.30, c='#ffc48a', k=.12, name=None, to=6, gate=None, period=9.):
    """light you can see in the air: a soft slanting beam whose foot is at (u, y1); name: it slides `to` units and back. gate = True: only when the fair is lit, False: only before"""
    if gate is not None and gate != bulbs(K):
        return
    s = (y1 - y0) * .72
    with grab() as o:
        uvmesh('ray noink flat', [(X(u - w * .55), d, Z(y1, d)), (X(u + w * .55), d, Z(y1, d)), (X(u - s + w * .4), d, Z(y0, d)), (X(u - s - w * .4), d, Z(y0, d))],
               [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], pr._raymat(c, k))
    if name:
        K.sprite(name, 'drift', u - s / 2, (y0 + y1) / 2, o, to=[to, 0], period=period, bob=[0, 6, 0])


# ================================================================================================= the building
BEAMS = (84, 190, 330, 470, 590, 700, 757, 892, 1028, 1163, 1346)  # the heavy ones that come towards us; between two of them the boards fan out like the ribs of a vault


def roof(K):
    """boards seen from below. They run towards us: in every bay between two heavy beams they spread out from a point far over the sea, and the joists in front of them grow"""
    n, r = bulbs(K), random.Random(17)
    cols = pr.FAIR if n else ('#ffcf96', '#ffc488', '#ffdca8')
    ms = [wood(q, along='z', grime=.3, dark=.6) for q in ('#33242c', '#281c28', '#402c30', '#2c2433')]
    dice = random.Random(4)
    blots = [(dice.uniform(80, 1440), dice.uniform(16, 44)) for _ in range(15)]                       # what stands on the deck above lets no light through
    d, top = 1.6, -36.
    edge = (-34,) + BEAMS + (1476,)
    for u0, u1 in zip(edge, edge[1:]):
        y1 = 122 if OPEN[0] <= u0 < OPEN[1] else 136
        s_ = lambda y: 1 + 2.3 * ((y1 - y) / (y1 - top)) ** 1.25
        c, hw = (u0 + u1) / 2 + r.uniform(-5, 5), 0
        g, gl = G('ceiling'), G('ceiling slits noink')
        lines, u = [], u0 - r.uniform(0, 5)
        while u < u1 + 8:
            lines.append(u)
            u += r.choice((7.4, 8.4, 8.4, 9.6))
        rows = [y1]
        while rows[-1] > top:
            rows.append(max(top, rows[-1] - 9 * 1.42 ** (len(rows) - 1)))
        at = lambda q, y: min(u1, max(u0, c + (q - c) * s_(y)))
        for p, q in zip(lines, lines[1:]):
            mt, k0 = ms[r.randrange(4)], r.choice((.30, .6, .85, 1., 1.15))
            dead = any(abs(p - b) < w for b, w in blots)
            for j, (ya, yb) in enumerate(zip(rows, rows[1:])):
                a0, a1, b0, b1 = at(p, ya), at(q, ya), at(p, yb), at(q, yb)
                gap = .55 * s_(yb) ** .8
                if a1 - a0 + b1 - b0 < 2.2 * gap:
                    continue
                g.slab([(X(a0 + (gap if a0 > u0 else 0)), Z(ya, d)), (X(a1), Z(ya, d)), (X(b1), Z(yb, d)), (X(b0 + (gap if b0 > u0 else 0)), Z(yb, d))], d, d + .05, mt)
                if a0 > u0 and b0 > u0 and a0 < u1 and b0 < u1:
                    k = k0 * .84 ** j * (.14 if dead else 1.) * r.choice((.7, 1., 1.))
                    e = d + .1
                    gl.poly([(X(a0 - .6), e, Z(ya, e)), (X(a0 + 1.4 * gap), e, Z(ya, e)), (X(b0 + 1.4 * gap), e, Z(yb, e)), (X(b0 - .6), e, Z(yb, e))],
                            emit(cols[r.randrange(len(cols))], 1.8 if n else 1.3, round(max(.1, (2.1 if n else 1.8) * k), 1)))
        g.build(), gl.build()
        gj = G('joists')
        a, b = X(u0), X(u1)
        for j, y in enumerate(rows[1:-1]):
            e, hj = d - .10 - .09 * j, 2.2 + 1.5 * j
            gj.box(a, b, e, e + .08, Z(y + hj, e), Z(y, e), wood('#2c1f28', along='x', grime=.4))
            gj.box(a, b, e - .012, e, Z(y + hj, e), Z(y + hj - .5 - .16 * j, e), wood('#5a3a46' if n else '#8a5648', along='x', grime=.3))
            if j > 1:
                q = a + r.uniform(.5, 2.)
                while q < b - .4:                                # iron straps, rust, a new nail here and there
                    gj.box(q - .05 - .02 * j, q + .05 + .02 * j, e - .035, e - .014, Z(y + hj + 1.4, e), Z(y - 1.4, e), metal('#4a3a40', .6, .8, .6))
                    q += r.uniform(2.2, 4.6)
        gj.box(a, b, 1.5, 1.6, Z(y1 + 2.4, 1.5), Z(y1 - 2, 1.5), wood('#2a1d26', along='x', grime=.5))
        gj.build()
    # mends from below: the back of an old sign, upside down, and a door
    e = 1.10
    g = G('mend')
    g.box(X(236), X(300), e, e + .05, Z(74, e), Z(58, e), wood('#6a4a44', along='x', grime=.6))
    g.box(X(1196), X(1262), e, e + .05, Z(64, e), Z(40, e), paint('#4a7068', .6, .6, .7))
    g.box(X(1204), X(1254), e - .02, e, Z(60, e), Z(44, e), paint('#3c5c58', .6, .6, .7))
    g.ball(X(1249), e - .05, Z(47, e), .05, brass(), 8)
    g.build()
    geo.card(pr.placard(('FRESH DOUGHNUTS',), 620, 130, '#d8b078', '#8a3038', border=False, wear=.8), X(268), Z(66, e - .01), 2.1, .46, e - .01, .9, rot=math.pi + .015, name='mend sharp')


def arch_(g, u, side, w, m, y0=160, y1=112, d=None, t=.17, dp=.20):
    """curved knee brace: from the pile's side at screen line y0 up to the beam at y1, w units away"""
    d = (D(212) - .02 if d is None else d) - (.014 if side < 0 else 0)       # where two of them meet they must not lie in one plane
    a, b, x0 = Z(y0, d), Z(y1, d), X(u) + side * .22
    lo, hi = [], []
    for i in range(11):
        q = math.pi / 2 * i / 10
        x, z = w / 28 * (1 - math.cos(q)), (b - a) * math.sin(q)
        nx, nz = math.cos(q), math.sin(q)
        lo.append((x0 + side * (x + t * .5 * nx), a + z - t * .5 * nz))
        hi.append((x0 + side * (x - t * .5 * nx), a + z + t * .5 * nz))
    pts = lo + hi[::-1]
    g.slab(pts if side > 0 else pts[::-1], d, d + dp, m)


def legs(K):
    n = bulbs(K)
    far, mid = ('#1e2150', '#1c1a3e') if n else ('#b46a62', '#5c3448')
    # three rows in the water, each darker and thicker than the one behind it
    r = random.Random(12)
    rows = (([96 + i * 37 + r.uniform(-7, 7) for i in range(18)] + [1196, 1236, 1270, 1311, 1350], 164, .095, .55, far), ([104, 160, 232, 287, 362, 428, 508, 551, 640, 1186, 1254, 1322], 178, .15, .34, far),
            ([146, 258, 392, 540, 648, 1220, 1290], 194, .22, .20, mid))
    for xs, y, rad, k, c in rows:
        pr.piles(K, xs, y, rad, 134, c='#3a2630', haze=c, k=k, ray=None, shells=y > 190, tide=.55 + .012 * (y - 164), foot=y > 190)
        if y < 190:
            for i, u in enumerate(xs):                           # what the sea makes of it
                w, h = rad * 2.6, (196 - y) * .9
                geo.card(broken(i % 4, n), X(u), Z(y + h / 2, D(y) - .3), w * 1.5, h / 26.63, D(y) - .3 - .002 * i, .9, glow=.6, name='reflection noink flat')
    pr.piles(K, PILES[1:], 212, .30, 108, c='#36262e', ray=None)
    pr.piles(K, PILES[:1], 212, .30, 108, c='#4a343a', ray=None, tide=.62)   # the one with the children's heights is scraped clean
    g, m = G('braces'), wood('#38262e', along='x', grime=.4)
    for i, (u, l, rr) in enumerate(((190, 40, 70), (330, 70, 70), (470, 70, 60), (590, 60, 46), (757, 0, 96), (1163, 96, 88), (1346, 88, 60))):
        if l:
            arch_(g, u, -1, l, m)
        if rr:
            arch_(g, u, 1, rr, m)
        for s in (-1, 1):
            g.lathe([(0, 0), (.04, 0), (.04, .03)], X(u) + s * .30, D(212) - .06, Z(152, D(212)), iron(), 7, 'y')
    g.build()
    g = G('stringers')                                           # the heavy beams that come towards us over the piles
    e = .62
    for u in BEAMS:
        k = 1.5 if u == 700 else .8 if u in (84, 892, 1028) else 1.
        q = [(X(u - 8 * k), Z(116, e)), (X(u + 8 * k), Z(116, e)), (X(u + 25 * k), Z(-34, e)), (X(u - 25 * k), Z(-34, e))]
        g.slab(q, e, e + .1, wood('#2a1c26', along='z', grime=.4))
        q = [(X(u - 8 * k), Z(116, e)), (X(u - 6.4 * k), Z(116, e)), (X(u - 19 * k), Z(-34, e)), (X(u - 25 * k), Z(-34, e))]
        g.slab(q, e - .012, e - .002, wood('#4c3a62' if n else '#6e4644', along='z', grime=.3))
    g.build()
    pr.crossbeam(K, OPEN[0] - 6, OPEN[1] + 6, 112, 126, c='#4a3238', bolts=134, tags=False)


@art2d.cached
def broken(i, night=False, v=2):
    """reflection of a pile in moving water: dark bars that get wider apart"""
    r = random.Random(40 + i)
    im = Image.new('RGBA', (90, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y, c = 0, (22, 22, 58) if night else (96, 48, 66)
    while y < 196:
        t = y / 200
        h, o, w = 5 + 7 * t * r.random(), r.uniform(-14, 14) * t, 28 * (1 - .4 * t) * r.uniform(.7, 1.1)
        d.ellipse((45 + o - w, y, 45 + o + w, y + h + 3), fill=c + (int(210 * (1 - t) ** .7),))
        y += h + 1 + 9 * t
    return im.filter(ImageFilter.GaussianBlur(1))


# ================================================================================================= sand
@cached
def sand_(c='#957466', shore=0.):
    """dry in the middle, wet at the sea's edge and again in front, where the tide comes in (y 305 and nearer)"""
    s = Sh('sand')
    p = s.xyz(s.pos())
    x, y, base = p[0], p[1], lin(c)
    k = lambda v: tuple(min(1., q * v) for q in base[:3])
    n = s.noise(s.vec(s.mul(x, .40), s.mul(y, .17)), 1., 4, .55)
    rip = s.noise(s.vec(s.mul(x, .55), s.mul(y, 1.5), 3.), 1., 3, .5, 1.1)
    col = s.mix(s.smooth(n, .3, .7), k(.82), k(1.12))
    col = s.mix(s.mul(s.smooth(rip, .50, .58), .20), col, k(.62))
    fine = s.noise(s.pos(), 30., 2)
    col = s.mix(.16, col, s.times(col, s.mix(fine, (.4,) * 3, (1.6,) * 3)))
    e = s.mul(s.sub(n, .5), 5.)
    sea = s.smooth(s.add(y, e), shore - 4.2, shore - 2.0)
    front = s.smooth(s.add(y, s.mul(e, .45)), D(301), D(309))
    wet = s.mx(sea, front)
    col = s.mix(s.mul(wet, .62), col, s.times(col, (.46, .44, .56)))
    line = s.mul(s.smooth(s.absv(s.sub(s.add(y, s.mul(e, .45)), D(302.5))), .32, .05), s.smooth(fine, .35, .6))    # the last wave's edge
    col = s.mix(s.mul(line, .28), col, k(1.5))
    return s.pbr(col, s.mixf(wet, .92, .24), normal=s.bump(s.mul(rip, s.mixf(wet, 1., .25)), .42, .02), spec=.6)


def ground(K):
    n = bulbs(K)
    N, a, b = 200, X(-30), X(1470)
    far = [(a + (b - a) * i / N, D(193) - .5 * math.sin(i * .17) - .32 * math.sin(i * .39 + 1) - .4) for i in range(N + 1)]
    g, m = G('beach flat noink'), sand_(shore=round(D(193), 2))
    for p, q in zip(far, far[1:]):
        g.poly([(p[0], D(402), 0), (q[0], D(402), 0), (q[0], q[1], 0), (p[0], p[1], 0)], m)
    g.build()
    r, g = random.Random(8), G('foam noink flat')
    for k, (off, w) in enumerate(((.03, .20), (-.8, .06), (-1.9, .05))):
        for i, (p, q) in enumerate(zip(far, far[1:])):
            if k == 0 or r.random() < .7:
                f = lambda t: .3 * k * math.sin(t * .33 + k)
                g.poly([(p[0], p[1] + off + f(i) - w, .006), (q[0], q[1] + off + f(i + 1) - w, .006), (q[0], q[1] + off + f(i + 1) + w * .5, .006), (p[0], p[1] + off + f(i) + w * .5, .006)],
                       flat(('#a8a8e0' if n else '#ffe0cc') if k == 0 else ('#6a689a' if n else '#b89498'), .7))
    g.build()
    # the wet sand sees the burning sea (nothing else sees this card)
    P = 2.6
    f = ss.view('night' if n else 'dusk', 0, 1440, NIGHT_CAM if n else 0, names=('sea',))
    c = geo.card(f, X(720), (Z(-28, P) + Z(388, P)) / 2, X(1440), Z(-28, P) - Z(388, P), y=P, name='mirror noink flat')
    c.data.materials[0] = backdrop(f, 2.6 if n else 2.8)
    c.visible_camera = c.visible_diffuse = c.visible_shadow = c.visible_transmission = False
    # who has been here since the last tide: a grown person to the ladder, a gull in circles, a barrow with one flat wheel
    g, dk = G('prints noink flat'), flat('#5c4248', .9)
    for i in range(26):
        x, y, s = X(1300 - i * 21), 262 + 9 * math.sin(i * .33) + (3.4 if i % 2 else 0), .10
        g.poly([(x + 1.35 * s * math.cos(t), D(y) + 1.5 * s * math.sin(t), .005) for t in (q * math.pi / 5 for q in range(10))], dk)
        g.poly([(x + .17 + .5 * s * math.cos(t), D(y) + 1.2 * s * math.sin(t), .005) for t in (q * math.pi / 4 for q in range(8))], dk)
    for i in range(30):
        x, y = X(250 + i * 9), 232 + 6 * math.sin(i * .5) + (1.6 if i % 2 else 0)
        for t in (-.5, 0, .5):
            g.poly([(x, D(y) - .02, .005), (x + .10 * math.cos(t), D(y) + .28 * math.sin(t) + .03, .005), (x + .10 * math.cos(t), D(y) + .28 * math.sin(t) - .03, .005)], dk)
    g.build()
    if n:
        slivers(K)


def slivers(K):
    """the fair on the water: broken columns of coloured light under the horizon"""
    ss.behind(K, 'night', 0, 1440, d=12., cam=NIGHT_CAM, names=('sea',))
    r, g = random.Random(5), G('slivers noink flat')
    for i in range(34):
        u = 90 + i * 40 + r.uniform(-17, 17)
        c, y, w = (pr.AMBER, pr.ROSE, pr.AMBER, pr.MINT, pr.WHITE)[r.randrange(5)], 156. + r.uniform(0, 5), r.uniform(2.4, 5)
        while y < 190:
            h, q = .5 + (y - 150) * .022, r.uniform(.5, 1.2) * w
            o, q = r.uniform(-3, 3), q * r.uniform(.4, 1.1)
            if r.random() < .75:
                g.quad(X(u + o - q), X(u + o + q), Z(y + h, 11.), Z(y, 11.), 11. - .004 * (i % 7), emit(c, 1.3, 1.1))
            y += h + r.uniform(1.6, 3.6)
    g.build()


# ================================================================================================= from left to right
def harbour_wall(K):
    n = bulbs(K)
    g = G('harbour wall')
    m = stone('#4a4250', .8, .8, blocks=(1.0, .46))
    d, zt = 0., Z(98)
    g.box(X(-30), X(80), d, d + 2.6, 0, zt, m)
    g.box(X(-30), X(83), d - .10, d + 2.6, zt, zt + .28, stone('#5c5260', .8, .7))
    g.build()
    g = G('harbour weed')
    g.box(X(-30), X(80.6), d - .05, d - .004, 0, 1.25, pr.crust('#4a4250', .92, .7, None))
    lf, r = leaf('#3c4a28', '#5f6c34'), random.Random(2)
    for i in range(24):
        q, z = X(r.uniform(2, 79)), r.uniform(.62, .95)
        g.tube([(q, d - .07, z), (q + r.uniform(-.06, .06), d - .10, z - .16), (q + r.uniform(-.1, .1), d - .08, z - r.uniform(.25, .5))], [.02, .03, .006], lf, 4)
    g.build()
    # outfall No. 7
    x, z, R0 = X(38), Z(187), .40
    g = G('outfall')
    g.ring(x, d - .10, z, R0, R0 + .15, d - .16, d + .0, stone('#6a6070', .8, .6), 26)
    g.lathe([(0, 0), (R0 + .01, 0)], x, d - .064, z, flat('#0c0810', .9), 26, 'y')
    for i in (-1, 0, 1):
        g.tube([(x + i * .20, d - .13, z - math.sqrt(R0 ** 2 - (i * .2) ** 2)), (x + i * .20, d - .13, z + math.sqrt(R0 ** 2 - (i * .2) ** 2))], .020, metal('#5a4440', .6, .9, .6), 6)
    g.box(x - .10, x + .10, d - .18, d - .10, 0, z - R0 - .02, leaf('#41522c', '#6a7a3a'))
    g.build()
    with grab() as o:
        g = G('eyes noink')
        for s in (0, .11):
            g.ball(x + .06 + s, d - .10, z + .05, .032, emit('#ffe08a', 2.2, 1.9), 8, rz=.038)
            g.ball(x + .065 + s, d - .128, z + .05, .010, flat('#0c0810'), 6, rz=.026)
        g.build()
    K.flicker('eyes', (28, 56, 176, 196), o, 'blink', period=4.7, duty=.90, phase=.2)
    board(('THE SEA IS', 'NOT A BIN.', 'B. STRAND'), 39, 151, 46, 27, d - .06, bg='#e8e0cc', fg='#26425e', seed=3)
    words('OUTFALL 7', 39, 127, 9, d - .012)
    geo.card(wt.tide_scale(), X(73.5), Z(180), .22, 1.5, d - .075, .8, name='staff sharp')
    g = G('ring')
    wt.ring_(g, X(10), d - .03, Z(163))
    g.build()


def ladder(K):
    n = bulbs(K)
    pr.hatch_ladder(K, 120, c='#ffd49a' if not n else '#ffc070', power=170)
    board(('TO THE FAIR', 'ONE AT A TIME.', 'I COUNT.'), 161, 184, 31, 22, D(214) + .02, bg='#efe4cc', fg='#8a2c34', stake=214, rot=.03, seed=5)
    g = G('wrapper noink')                                       # somebody ate on the way down
    for u, y, c in ((133, 218, '#f0a0b0'), (141, 220, '#f0e4cc'), (98, 219, '#8ac8b0')):
        g.poly([(X(u), D(y), .012), (X(u) + .09, D(y) + .05, .03), (X(u) + .15, D(y) + .2, .012), (X(u) + .03, D(y) + .2, .03)], flat(c, .5))
    g.build()


def cat(K, u, y=215):
    """she was measured in the same year as Sam and has not grown since"""
    d, x, m, w = D(y), X(u), flat('#e09a50', .9), flat('#f4e4cc', .9)
    g = G('cat')
    g.lathe([(.0, 0), (.15, .01), (.165, .10), (.13, .24), (.085, .34), (0, .37)], x, d, 0, m, 14)
    g.ball(x - .02, d - .06, .44, .105, m, 12, rz=.092)
    g.ball(x - .02, d - .145, .21, .062, w, 8, rz=.12, ry=.03)
    g.ball(x - .02, d - .155, .41, .045, w, 8, rz=.034, ry=.03)
    for s in (-1, 1):
        g.poly([(x - .02 + s * .095, d - .07, .47), (x - .02 + s * .025, d - .09, .53), (x - .02 + s * .082, d - .07, .605)][::s], m)
        g.ball(x - .02 + s * .042, d - .158, .455, .017, emit('#c8f090', 1., .9), 6, rz=.014)
        g.ball(x - .02 + s * .060, d - .12, .02, .045, w, 7, rz=.03)
    g.ball(x - .02, d - .195, .425, .010, flat('#c86a6a'), 5)
    for z in (.18, .25, .31):
        g.tube([(x + .06, d - .125, z), (x + .13, d - .06, z + .01)], .009, flat('#a8602c'), 4)
    g.build()
    sets = []
    for f in range(4):
        with grab() as o:
            g, t = G('cat tail'), .16 * math.sin(f * 1.05)
            g.tube([(x + .12, d, .05), (x + .27, d - .02, .06), (x + .36, d - .02, .13 + t * .6), (x + .40 - t * .3, d - .02, .24 + t)], [.038, .036, .032, .022], m, 7)
            g.build()
        sets.append(o)
    wt._frames(K, 'cat_tail', sets, 6, 2, mode='pingpong', wait=[1.5, 5.], runs=2)


def children(K):
    pr.heights(K, 190.3, 133, 193, D(212) - .345)
    cat(K, 209)
    # a swing for whoever is next
    d = -.12
    with grab() as o:
        g, rp = G('swing'), wt.manila('#c8a878')
        for s in (-.27, .27):
            g.tube([(X(262) + s, d, Z(110, d)), (X(262) + s, d, Z(196, d) + .02)], .017, rp, 5)
            g.ball(X(262) + s, d, Z(197, d) - .05, .036, rp, 6)
        g.box(X(262) - .36, X(262) + .36, d - .13, d + .13, Z(197, d), Z(195, d), paint('#c04a40', .6, .7, .4))
        g.build()
    K.sprite('swing', 'sway', 262, 110, o, amp=2.2, speed=.42)
    pr.chain(K, (199, 122), (252, 121), 9, D(212) - .2)
    pr.lost_hat(K, 330, 158, D(212) - .32)
    board(('STILL.',), 331, 172, 15, 6.6, D(212) - .34, bg='#e4dcc4', fg='#3a2a40', rot=-.06, font_='PermanentMarker-Regular.ttf', seed=8)
    pr.kite(K, 392, 92, .55, 'kite')


def window_two(K):
    """thirty years of small change, and somebody who thought about it"""
    pr.coins(K, 402, 216, n=46, w=54, h=8, name='coins')
    r, g = random.Random(31), G('more coins noink')
    ms = [emit('#f0b848', 1., .95), emit('#ffd070', 1., 1.25), metal('#e8c060', .3, 0., .1), emit('#d8d0c8', 1., .8), emit('#c8783c', 1., .8)]
    for i in range(74):
        a, q = r.uniform(0, TAU), r.random() ** .8
        u, v, k = X(404) + 1.05 * q * math.cos(a), D(216) + .55 * q * math.sin(a), r.uniform(.045, .068)
        h = .10 * (1 - q)                                        # a little hill, highest under the slit
        if i % 7 == 0:                                           # on edge
            g.lathe([(k, 0), (k, .012), (0, .012)], u, v, h + k * .6, ms[i % 5], 10, 'y')
        else:
            g.lathe([(k, 0), (k, .010), (0, .012)], u, v, h + .004, ms[i % 5], 9)
    g.build()
    d = D(212) - .42
    g, tin = G('funnel'), metal('#a8a4a8', .35, .45, .4)
    u = 432
    g.lathe([(.05, 0), (.055, .30), (.36, .62), (.375, .62), (.07, .28), (.065, 0)], X(u), d, Z(150, d), tin, 20)
    for s in (-1, 1):
        g.tube([(X(u) + s * .34, d, Z(150, d) + .6), (X(u) + s * .38, d, Z(112, d))], .012, iron(), 4)
    g.build()
    g = G('hose')
    pts = [(X(u), d, Z(148, d)), (X(u) + .02, d, Z(158, d)), (X(u) + .30, d - .02, Z(166, d)), (X(u) + .62, d - .04, Z(172, d)), (X(u) + .70, d - .06, Z(182, d)), (X(449), d - .05, Z(192, d)), (X(449), d - .05, .74)]
    sm = []
    for i in range(len(pts) - 1):
        for j in range(5):
            t = j / 5
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            sm.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(p0, p1, p2, p3)))
    g.tube(sm + [pts[-1]], .045, paint('#4f8a5c', .5, .2, .3), 8)
    for z in (Z(170, d), Z(178, d)):
        g.tube([(X(458), d - .06, z), (X(470), d + .1, z)], .012, iron(), 4)
    g.build()
    x, e = X(449), D(215)
    g = G('demijohn')                                            # half full
    rr, gm = random.Random(12), [emit('#f0b848', 1., .95), emit('#b87830', 1., .8), emit('#ffd878', 1., 1.2), emit('#d8d0c8', 1., .8), emit('#8a5424', 1., .7)]
    g.lathe([(0, .01), (.18, .01), (.19, .28), (0, .33)], x, e, 0, gm[4], 16)
    for i in range(110):
        t, q = rr.uniform(math.pi, TAU), rr.uniform(.02, .34)
        g.lathe([(.045, 0), (.045, .010), (0, .012)], x + .185 * math.cos(t), e + .185 * math.sin(t), q, gm[i % 4], 8, 'y' if i % 2 else 'z')
    g.lathe([(.22, 0), (.24, .06), (.24, .36), (.17, .54), (.075, .62), (.07, .74), (.085, .75)], x, e, 0, glass('#e8f6f0', .06, dirt=.0), 20)
    g.build()
    board(('RAINY DAY', 'FUND'), 470, 160, 30, 15, D(212) - .36, bg='#f0c868', fg='#4a2430', rot=-.03, seed=9)
    sets = [[]]
    for f in range(9):                                           # another ten cents
        with grab() as o:
            g = G('falling coin noink')
            y = 140 + 74 * (f / 8) ** 1.7
            g.lathe([(.062, 0), (.062, .012), (0, .012)], X(404), -.42, Z(y, -.42), emit('#ffd878', 1.6, 1.8), 10, 'y' if f % 2 else 'z')
            g.build()
        sets.append(o)
    wt._frames(K, 'coin', sets, 14, 2, wait=[4., 11.], runs=1)
    pr.nest(K, 531, 126, D(212) - .10, 'nest')
    board(('RENT PAID', 'IN SONG'), 581, 157, 31, 15, D(212) - .36, bg='#b8d8c4', fg='#4a2c50', rot=.025, seed=11)


# ------------------------------------------------------------------------------------------------- the heart
@art2d.cached
def carving(v=6):
    """44 x 52 units, ten texels each: where the bark was shaved off long ago the wood is pale; the heart is old and soft at its edges, LATE is thinner, straighter and newer"""
    S, W, H = 2, 440, 520
    r = random.Random(14)
    im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(64):                                          # shaved with a pocket knife: flat strokes at top and bottom
        t = i * TAU / 64
        q = 1 + r.uniform(-.035, .035)
        c, s = math.cos(t), math.sin(t)
        pts.append(((220 + 204 * q * math.copysign(abs(c) ** .55, c)) * S, (260 + 246 * q * math.copysign(abs(s) ** .62, s)) * S))
    d.polygon(pts, fill='#8a5638')
    q = [(220 * S + (x - 220 * S) * .955, 260 * S + (y - 260 * S) * .965) for x, y in pts]
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon(q, fill=255)
    w = Image.new('RGBA', im.size, '#f0c890')
    dw = ImageDraw.Draw(w)
    for i in range(70):                                          # grain
        x, a = r.uniform(0, W * S), r.uniform(-8, 8)
        dw.line([(x + a * math.sin(y / 90.) + (y - 500) * .01, y) for y in range(0, H * S, 24)], fill=r.choice(('#e4b67c', '#f8d8a4', '#dcaa72', '#ecc288')), width=r.choice((3, 5, 9)))
    im.paste(w, (0, 0), mask)
    heart = []
    for i in range(90):
        t = i * TAU / 90
        heart.append(((220 + 11.0 * 16 * math.sin(t) ** 3) * S, (190 - 10.6 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) * S))
    f, f2 = art2d.font('BebasNeue-Regular.ttf', 98 * S), art2d.font('RockSalt-Regular.ttf', 72 * S)
    for off, col, wd in ((5, '#fff0cc', 14), (0, '#4a1c1c', 17)):
        d = ImageDraw.Draw(im)
        o = off * S
        d.line([(x + o, y + o) for x, y in heart + heart[:2]], fill=col, width=(wd + 7) * S, joint='curve')
        for x, y, t in ((168, 140, 'N'), (201, 140, '.'), (240, 140, 'V'), (274, 140, '.'), (142, 226, '+'), (188, 226, 'T'), (219, 226, '.'), (256, 226, 'N'), (289, 226, '.')):
            d.text((x * S + o, y * S + o), t, fill=col, font=f, anchor='mm', stroke_width=S, stroke_fill=col)
        d.text((222 * S + o, 421 * S + o), 'LATE', fill='#fff0cc' if off else '#3a1a20', font=f2, anchor='mm', stroke_width=5 * S, stroke_fill='#fff0cc' if off else '#3a1a20')
    return im.resize((W, H), Image.LANCZOS)


def heart(K):
    o = pr.heart_pile(K, 700, tide=.80)
    for q in o:                                                  # the kit's own pale carving gives way to a shaved patch that lies round the pile
        if q.name.startswith('heart'):
            q.scale = (0, 0, 0)
            q.hide_render = True
    r0, y0, y1 = 52 / 56, 139, 191
    c = geo.card(carving(), 0, -50, .1, .1, 40., .8, glow=.05 if not bulbs(K) else .12, name='carving sharp noink flat')
    m = c.data.materials[0]
    c.scale = (0, 0, 0)
    d0, n = D(213) + r0, 22
    z0, z1 = Z(y1, D(213)), Z(y0, D(213))
    pts, uvs, fs = [], [], []
    for i in range(n + 1):
        x = -22 / 28 + 44 / 28 * i / n
        y = d0 - math.sqrt((r0 + .045) ** 2 - x * x)
        for j, z in enumerate((z0, z1)):
            pts.append((X(700) + x, y, z))
            uvs.append((i / n, j))
    for i in range(n):
        fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    uvmesh('carving sharp flat', pts, uvs, fs, m, True)
    K.glow(700, 165, 40, '#ffd8a0', .16)


# ------------------------------------------------------------------------------------------------- the open water
def open_water(K):
    n = bulbs(K)
    d = D(213) - .14
    board(('TIDES TODAY', 'IN. OUT.', 'IN. OUT.'), 802, 153, 46, 29, d, bg='#26425e', fg='#f4ead0', hang=126, seed=2, frame='#4a3a38', rot=-.012)
    # shells, a key, blue glass and a spoon on fishing line: it clicks in the wind
    with grab() as o:
        g, r, x = G('mobile'), random.Random(6), X(872)
        g.tube([(x - .55, d, Z(134, d)), (x + .55, d, Z(132, d))], .022, wood('#b8a498'), 6)
        g.tube([(x, d, Z(126, d)), (x, d, Z(133, d))], .008, flat('#d8ccc0'), 3)
        for i in range(8):
            q = x - .5 + i * .142
            z1 = Z(133.5, d) - r.uniform(.28, .85)
            g.tube([(q, d, Z(133, d)), (q, d, z1)], .006, flat('#d8ccc0'), 3)
            c = ('#5a9ad0', '#f0dcc8', '#8ad0a8', '#e8a898', '#f4ecd8', '#c8a060', '#5a9ad0', '#f0c8b8')[i]
            if i % 3 == 0:
                g.box(q - .045, q + .045, d - .015, d + .015, z1 - .12, z1, flat(c, .15, .8))
            else:
                g.lathe([(0, -.02), (.055, -.01), (.07, 0), (0, .01)], q, d - .01, z1 - .05, flat(c, .4, .5), 9, 'y')
        g.build()
    K.sprite('mobile', 'sway', 872, 126, o, amp=2.6, speed=.7)
    if not n:
        ss.afloat(K, 'trawler', 905, 157, 'dusk', size=30, to=(70, 0), period=110, name='trawler')
        ss.afloat(K, 'sails', 1080, 153, 'dusk', size=13, to=(-34, 0), period=80, name='sails')
    # two stumps of the older pier, and what is left of its handrail
    tent_ = K.state == 'tent'                                    # then they stand up straight and carry its sign: see tent()
    if not tent_:
        pr.piles(K, [918, 990], 186, .16, 160, c='#3a2630', haze='#1e2150' if n else '#8a4c54', k=.35, ray=None, shells=False, cap=False, foot=False, tide=.7)
    pr.piles(K, [1134], 180, .13, 152, c='#3a2630', haze='#1e2150' if n else '#8a4c54', k=.45, ray=None, shells=False, cap=False, foot=False, tide=.6)
    for i, (u, y) in enumerate(((918, 186), (990, 186), (1134, 180))):
        if tent_ and i < 2:
            continue
        geo.card(broken(i, n), X(u), Z(y + 6, D(y) - .3), .62, .50, D(y) - .3, .9, glow=.6, name=f'reflection {i} noink flat')
    if not tent_:
        life.bird(K, 'gull', 990, SY(Z(160, D(186)), D(186)), d=D(186), pose='look', face=-1)
    # the pier itself in sand, on the wrong side of the tide line
    with grab() as castle:
        g, m, d = G('sandcastle'), pr.sand_mat('#b07c58'), D(215)
        x = X(862)
        g.box(x - .62, x + .62, d - .10, d + .22, .20, .26, m)
        for i in range(5):
            g.lathe([(.045, 0), (.04, .21)], x - .54 + i * .27, d - .02, 0, m, 8)
        for q, h, rr in ((-.50, .20, .10), (.50, .20, .10)):
            g.lathe([(rr, 0), (rr * .9, h), (0, h + .16)], x + q, d + .05, .26, m, 10)
        g.build()
        g = G('straw wheel')
        st_ = flat('#e8c888', .8)
        g.ring(x + .02, d, .60, .225, .25, d - .012, d + .012, st_, 18)
        for i in range(6):
            t = i * math.pi / 6
            g.tube([(x + .02 - .23 * math.cos(t), d, .60 - .23 * math.sin(t)), (x + .02 + .23 * math.cos(t), d, .60 + .23 * math.sin(t))], .008, st_, 3)
        for s in (-1, 1):
            g.tube([(x + .02, d - .02, .60), (x + .02 + s * .16, d - .02, .26)], .012, st_, 4)
        g.tube([(x - .5, d + .05, .60), (x - .5, d + .05, .82)], .006, st_, 3)
        g.poly([(x - .5, d + .045, .82), (x - .5, d + .045, .71), (x - .33, d + .045, .765)], flat('#d8483c', .8))
        g.build()
    for q in castle:
        q.matrix_basis = Matrix.Translation((X(862), D(215), 0)) @ Matrix.Diagonal((1.35, 1.35, 1.35, 1)) @ Matrix.Translation((-X(862), -D(215), 0)) @ q.matrix_basis
    if tent_:                                                    # only the water that is left to the right of the canvas glints
        K.add_life('water', rect=[1044, 158, OPEN[1] - 12 - 1044, 26], tint='#ffc0a0', alpha=.12, parallax=.9992)
        return
    K.add_life('water', rect=[OPEN[0] + 12, 158, OPEN[1] - OPEN[0] - 24, 26], tint='#ffd8a8' if not n else '#ffc0a0', alpha=.22 if not n else .12, parallax=.9992)            # behind the piles and signs: the sea is a distant layer


# ================================================================================================ A Hundred Lamps: the Big Top on the beach (state `tent`)
TX, TY, TK = (780, 1050), (100, 216), 9                          # the picture of the canvas: screen units, texels a unit
EAVE, MID, PEAK = 159., 916., 30.                                # line of the eaves; the point where all stripes meet
DOOR = (950, 144, 24.)                                           # middle, upper edge, half width
PATCHES = ((845, 146, 27, 21, 'awning', .10), (877, 173, 18, 17, 'noodle', -.07), (900, 134, 21, 14, 'pink', .08), (905, 154, 15, 16, 'shirt', -.10), (808, 179, 19, 17, 'six', .09),
           (815, 203, 27, 15, 'blanket', -.05), (1027, 172, 17, 15, 'signal', .08))              # and the eighth, burgundy with brass buttons, on the right flap


def patch(kind, w, h):
    """a piece of something that has had another life: seven come from the tent's inside, the work shirt has its pocket here"""
    from rooms import bw_bigtop as bb
    if kind != 'shirt':
        return Image.open(bb.patch_art(kind, w, h)).convert('RGBA')
    k = 10
    im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H = im.size
    P = [(10, 14), (W * .5, 8), (W - 10, 16), (W - 14, H * .6), (W - 8, H - 12), (W * .4, H - 7), (12, H - 14)]
    d.polygon(P, fill='#5a86b4', outline='#22304a', width=6)
    d.polygon([(W * .30, H * .34), (W * .74, H * .34), (W * .74, H * .72), (W * .52, H * .84), (W * .30, H * .72)], fill='#6e9ac6', outline='#2c4468', width=5)
    d.line((W * .30, H * .46, W * .74, H * .46), fill='#2c4468', width=5)
    d.ellipse((W * .49, H * .37, W * .56, H * .43), fill='#fff6e0')
    d.line((W * .62, H * .18, W * .62, H * .44), fill='#ffd040', width=7)                          # the pencil is still in it
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 26))
        for i in range(n):
            t, a = (i + .5) / n, math.atan2(y1 - y0, x1 - x0) + math.pi / 2
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            d.line((x - 12 * math.cos(a), y - 12 * math.sin(a), x + 12 * math.cos(a), y + 12 * math.sin(a)), fill='#fff2d0', width=5)
    return im


def roof_edge(y):
    """half outline of the roof over the eaves: hollow like every tent's; returns left and right x"""
    t = max(0., min(1., (EAVE - y) / 46.))
    q = t ** 1.0 * .72 + .28 * t * t
    return 796 + 48 * q, 1036 - 48 * q


def door_edge(y):
    """half width of the opening: the flaps hang from the middle and are tied back at y 184"""
    t = (y - DOOR[1]) / (184 - DOOR[1])
    return 0 if t <= 0 else (DOOR[2] * (min(t, 1.) ** .62) if t < 1 else DOOR[2] - 1.5 * math.sin(min(1, (y - 184) / 26) * math.pi))


@art2d.cached
def canvas_art(v=10):
    """the front of the tent, lit from inside: red and cream gone pink, seams, the lamps behind it, the shadow of somebody who practises"""
    import numpy as np
    W, H = (TX[1] - TX[0]) * TK, (TY[1] - TY[0]) * TK
    yy, xx = np.mgrid[0:H, 0:W].astype('float32')
    u, y = TX[0] + (xx + .5) / TK, TY[0] + (yy + .5) / TK
    eave = np.where(y < EAVE, MID + (u - MID) * (EAVE - PEAK) / np.maximum(y - PEAK, 1), MID + (u - MID) * (1 - .0006 * (y - EAVE)))
    s = (eave - MID) / 12.5 + .5
    f = s - np.floor(s)
    red = (np.floor(s) % 2 == 0)
    c = np.where(red[..., None], np.array([222, 74, 84], 'float32'), np.array([255, 226, 184], 'float32'))
    # what the lamps inside do: hottest beside the door, and one far to the left
    L = .30 + .98 * np.exp(-(((u - 936) / 52) ** 2 + ((y - 172) / 34) ** 2)) + .74 * np.exp(-(((u - 838) / 34) ** 2 + ((y - 178) / 30) ** 2)) + .40 * np.exp(-(((u - 1024) / 20) ** 2 + ((y - 176) / 26) ** 2))
    L *= np.where(y < EAVE, .80 + .20 * np.clip((y - 118) / 40, 0, 1), 1.)
    L *= 1 - .34 * np.clip((y - 196) / 18, 0, 1)                 # the lower hem is damp
    fold = np.where(y > EAVE, .5 + .5 * np.sin(s * 2 * np.pi * 1.0 + .6), .5)                      # cloth hangs in folds: thin where it is stretched
    L *= .90 + .16 * fold
    sh = Image.new('L', (W // 3, H // 3), 0)
    d = ImageDraw.Draw(sh)
    P = lambda a, b: ((a - TX[0]) * TK / 3, (b - TY[0]) * TK / 3)
    E = lambda a, b, r, q=None: d.ellipse((*P(a - r, b - (q or r)), *P(a + r, b + (q or r))), fill=255)
    Li = lambda pts, w: (d.line([P(*p) for p in pts], fill=255, width=int(w * TK / 3), joint='curve'), [E(p[0], p[1], w / 2) for p in pts])
    # Birdie's shadow lifts a dumbbell with one hand; on its other end somebody sits
    x0 = 834
    E(x0, 180.5, 3.6), E(x0, 176.6, 3.0, 2.2)
    d.polygon([P(x0 - 6.2, 186), P(x0 + 6.2, 186), P(x0 + 4.4, 199), P(x0 - 4.4, 199)], fill=255)
    Li([(x0 - 2.6, 198), (x0 - 4.6, 212)], 4.2), Li([(x0 + 2.6, 198), (x0 + 5.0, 212)], 4.2)
    Li([(x0 + 5.6, 187), (x0 + 10.6, 180), (x0 + 8.0, 170)], 3.4), Li([(x0 - 5.6, 187), (x0 - 10., 193), (x0 - 5.6, 198)], 3.2)
    Li([(x0 - 10, 168.4), (x0 + 25, 168.4)], 1.6), E(x0 - 10, 168.4, 4.6), E(x0 + 25, 168.4, 4.6)
    # the end of the queue, still behind the cloth
    for a, h, hat in ((892, 172, 1), (904, 176, 0), (914, 169, 2)):
        E(a, h, 3.4)
        d.polygon([P(a - 5, h + 5), P(a + 5, h + 5), P(a + 5.6, 214), P(a - 5.6, 214)], fill=255)
        E(a, h + 7, 5.2, 4)
        if hat:
            d.rectangle((*P(a - 5, h - 2.6), *P(a + 5, h - 1.6)), fill=255), d.rectangle((*P(a - 3, h - (6.5 if hat == 1 else 4.4)), *P(a + 3, h - 2)), fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(1.8)).resize((W, H), Image.BICUBIC)
    S = np.asarray(sh, 'float32') / 255
    for a, w in ((828, 1.6), (878, 1.3), (1008, 1.3)):           # poles and a guy rope
        S = np.maximum(S, .55 * np.exp(-((u - a - (y - EAVE) * .02) / w) ** 2))
    L = L * (1 - .70 * S)
    im, pm = Image.fromarray(np.clip(c, 0, 255).astype('uint8')).convert('RGBA'), Image.new('L', (W, H), 0)
    for px, py, w, h, kind, a in PATCHES:
        q = patch(kind, w, h)
        q = q.resize((w * TK, h * TK), Image.LANCZOS).rotate(math.degrees(a), expand=True, resample=Image.BICUBIC)
        at = (int((px - TX[0]) * TK - q.width / 2), int((py - TY[0]) * TK - q.height / 2))
        im.alpha_composite(q, at)
        pm.paste(255, at, q.getchannel('A'))
    c = np.asarray(im.convert('RGB'), 'float32') / 255
    # light through cloth: colours grow deep where it is dim, gold where it is bright
    warm, cold = np.array([1.10, .88, .56], 'float32'), np.array([.74, .46, .72], 'float32')
    t = np.clip(L, 0, 1.15)[..., None]
    c = c ** (1.25 - .35 * t) * (cold * (1 - np.clip(t, 0, 1)) + warm * np.clip(t, 0, 1)) * (.30 + .92 * t)
    pa = np.asarray(pm.filter(ImageFilter.GaussianBlur(3)), 'float32')[..., None] / 255              # the patches are thinner cloth: they shine
    g_ = c.mean(-1, keepdims=True)
    c = c * (1 - pa) + np.clip((g_ + (c - g_) * 1.35) * 1.62 + .035, 0, 1) * pa
    edge = np.minimum(f, 1 - f) * 12.5                           # seams with a double thread
    edge = edge + 9 * pa[..., 0]
    c *= 1 - .42 * np.clip(1 - edge / .34, 0, 1)[..., None]
    st = (np.abs(edge - .85) < .13) & (((y * 1.0) % 1.6) < .9)
    c = np.where(st[..., None], c * .72, c)
    r = random.Random(4)
    k = np.asarray(Image.effect_noise((W // 14, H // 14), 40).resize((W, H), Image.BICUBIC), 'float32') / 255
    c *= (.93 + .14 * k)[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).convert('RGBA')
    d = ImageDraw.Draw(im)
    Q = lambda a, b: ((a - TX[0]) * TK, (b - TY[0]) * TK)
    for a, b, l in ((859, 166, 5), (806, 164, 4), (888, 199, 4)):                                   # small tears, sewn up like a mouth
        d.line([Q(a, b), Q(a + l, b + 1.4)], fill='#7a2c3c', width=5)
        for i in range(4):
            d.line([Q(a + l * (i + .5) / 4 - .3, b - 1), Q(a + l * (i + .5) / 4 + .3, b + 2.2)], fill='#fff0cc', width=4)
    # the outline: roof and wall, and the door cut out
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    ys = [118 + i for i in range(42)]
    d.polygon([Q(roof_edge(b)[0], b) for b in ys] + [Q(roof_edge(b)[1], b) for b in reversed(ys)], fill=255)
    d.polygon([Q(799, EAVE - 1), Q(1033, EAVE - 1), Q(1035, 215), Q(797, 215)], fill=255)
    ys = [DOOR[1] + i * .5 for i in range(int((216 - DOOR[1]) * 2) + 1)]
    d.polygon([Q(DOOR[0] - door_edge(b), b) for b in ys] + [Q(DOOR[0] + door_edge(b), b) for b in reversed(ys)], fill=0)
    im.putalpha(m)
    return im


@art2d.cached
def inside_art(v=5):
    """what one sees through the door: gold air, a string of bulbs, the third row"""
    W, H = 700, 760                                              # 70 x 76 units
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for j in range(H):
        t = j / H
        a = (255, 226, 142) if t < .5 else (246, 168, 84)
        d.line((0, j, W, j), fill=tuple(int(p + (q - p) * abs(t - .5) * 2 * .8) for p, q in zip((255, 214, 124), (232, 128, 66) if t < .5 else (188, 82, 52))))
    r = random.Random(12)
    for i in range(-2, 9):                                       # the canvas on the other side
        d.polygon([(350 + (i - 3) * 60, 0), (350 + (i - 3) * 60 + 30, 0), (350 + (i - 3) * 118 + 58, 330), (350 + (i - 3) * 118, 330)], fill=(250, 178, 98))
    for row, (y, c, h) in enumerate(((330, '#c8743c', 21), (385, '#a4562e', 25), (450, '#7c3a2a', 30))):
        d.rectangle((0, y + 6, W, y + 80), fill=c)
        for i in range(24):
            x = i * W / 22 + r.uniform(-8, 8)
            d.ellipse((x - h * .62, y - h, x + h * .62, y + h * .5), fill=c)
            d.ellipse((x - h, y + h * .35, x + h, y + h * 2.2), fill=c)
            if r.random() < .3:
                d.rectangle((x - h * .9, y - h * .82, x + h * .9, y - h * .6), fill=c), d.rectangle((x - h * .5, y - h * 1.5, x + h * .5, y - h * .7), fill=c)
    im = im.filter(ImageFilter.GaussianBlur(4))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 530, W, H), fill='#e8a050')
    d.rectangle((0, 530, W, 560), fill='#d8433c')                # the curb of the ring
    for i in range(12):
        d.rectangle((i * 64 + 6, 530, i * 64 + 32, 560), fill='#ffe6b0')
    for a, y0, sag in ((0, 60, 90), (1, 150, 60)):
        for i in range(17):
            t = i / 16
            x, y = t * W, y0 + sag * 4 * t * (1 - t)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=('#fffbe0', '#ff9a6a', '#b8f0d8')[(i + a) % 3])
    return im.convert('RGBA')


@art2d.cached
def sign_art():
    im = Image.new('RGB', (740, 170), '#a81f30')
    d = ImageDraw.Draw(im)
    for i in range(170):
        d.line((0, i, 740, i), fill=tuple(int(q * (1.12 - .4 * i / 170)) for q in (176, 32, 48)))
    f = art2d.font('Rye-Regular.ttf', 128)
    for dx, dy, c in ((6, 7, '#4a0e1c'), (0, 0, '#ffe6a4')):
        d.text((370 + dx, 86 + dy), 'BIG TOP', font=f, fill=c, anchor='mm', stroke_width=3, stroke_fill=c)
    return im.convert('RGBA')


def tent(K):
    from scn.shade import picture as geo_picture
    d0 = D(207.5)
    amp = lambda u, y: 0. if y <= EAVE + 1 else math.sin(min(1., (y - EAVE - 1) / (212 - EAVE)) * math.pi * .88) ** .8

    def cloth_(f):
        """the canvas in one moment of its breath; over the eaves it is held by a rope and stays"""
        ph = f * TAU / 4
        us = [TX[0] + i * 1.5 for i in range(int((TX[1] - TX[0]) / 1.5) + 1)]
        ys = [116 + j * 2.5 for j in range(8 + 32)]
        pts, uvs, faces = [], [], []
        for y in ys:
            for u in us:
                d = d0 + (.035 * math.sin(u * TAU / 12.5 + .6) if y > EAVE else 0) + (EAVE - y) * .004
                a = amp(u, y)
                b = a * (.17 * math.sin(ph + u * .045) + .05 * math.sin(2 * ph + u * .11))
                pts.append((X(u) + a * .020 * math.sin(ph + 1 + u * .05), d - b, Z(y, d)))
                uvs.append(((u - TX[0]) / (TX[1] - TX[0]), 1 - (y - TY[0]) / (TY[1] - TY[0])))
        w = len(us)
        for j in range(len(ys) - 1):
            for i in range(w - 1):
                q = j * w + i
                faces.append((q, q + w, q + w + 1, q + 1))
        return uvmesh('canvas', pts, uvs, faces, geo_picture(canvas_art(), .9, 1.06), True)

    sets = [[cloth_(f)] for f in range(4)]

    def breathe(f):
        for i, s in enumerate(sets):
            for o in s:
                o.hide_render = i != f
    breathe(0)
    K.anim('tent_w', (794, 914, 158, 215), 4, 1.7, breathe)
    K.anim('tent_e', (993, 1044, 158, 215), 4, 1.7, breathe)
    # the eaves: a rope, and a cut hem of scallops whose undersides catch the light
    g = G('eaves')
    red, cr = fa_lum('#d8485a', .34), fa_lum('#ffe2b4', .42)
    for i in range(38):
        a, b = 797 + i * 6.3, 797 + (i + 1) * 6.3
        if 924 < (a + b) / 2 < 976:
            continue
        de = d0 - .09
        pts = [(X(a), Z(EAVE - 1.6, de)), *[(X((a + b) / 2 - 3.15 * math.cos(t)), Z(EAVE + 1.6 + 2.6 * math.sin(t), de)) for t in (math.pi * k / 7 for k in range(8))], (X(b), Z(EAVE - 1.6, de))]
        g.slab(pts, de - .012, de + .012, (red, cr)[i % 2])
    g.tube([(X(796 + i * 4), d0 - .11, Z(EAVE - 1.7 + .5 * math.sin(i * 1.3), d0 - .11)) for i in range(61)], .030, wt.manila('#d8b880'), 6)
    # guy ropes and pegs
    for a, y, b, y1 in ((797, 160, 784, 212), (799, 178, 789, 214), (1035, 160, 1043, 200)):
        g.tube([(X(a), d0 - .1, Z(y, d0 - .1)), (X(b), D(y1), .06)], .020, wt.manila('#d8b880'), 5)
        g.tube([(X(b) - .05, D(y1), 0), (X(b) + .03, D(y1), .20)], .035, wood('#a87848'), 6)
    for k in range(16):                                          # sand blown against the hem
        u = 800 + k * 7.6 + (62 if k > 14 else 0)
        g.ball(X(u), d0 - .06, -.02, .16, pr.sand_mat('#b07c58'), 8, rz=.07 + .03 * (k % 3), ry=.12)
    g.build()
    # the flaps, tied back, burgundy lining outside: the right one is mended with a doorman's coat
    for sd in (-1, 1):
        g = G('flap')
        N = 7
        lum_ = [fa_lum('#d04858', .30), fa_lum('#ffd9a0', .40)]
        for k in range(N):
            def fold(p, q, k=k):
                y = DOOR[1] - 1 + (213.5 - DOOR[1]) * q
                e = door_edge(y)
                out_ = 27.5
                t = (k + p) / N
                a = e + (max(out_ - e, 1.)) * t if y > 0 else 0
                pinch = math.exp(-((y - 184) / 7.) ** 2)
                a += (out_ - 2 - a) * pinch * .45
                d = d0 - .16 - .05 * math.sin(t * N * math.pi) - .05 * (1 - pinch) * abs(math.sin(t * N * math.pi))
                return X(DOOR[0] + sd * a), d, Z(y, d)
            g.sheet(fold, 4, 40, lum_[k % 2])
        z = Z(184, d0 - .3)
        g.tube([(X(DOOR[0] + sd * a), d0 - .30 + .05 * abs(a - 26) / 6, z + .02 * (a - 26)) for a in (22.4, 24, 26, 28)], .055, fa_lum('#ffc23c', .4), 7)
        g.ball(X(DOOR[0] + sd * 24.4), d0 - .36, z - .08, .06, fa_lum('#ffc23c', .4), 8)
        g.tube([(X(DOOR[0] + sd * 24.4), d0 - .36, z - .1), (X(DOOR[0] + sd * 24.8), d0 - .36, z - .34)], [.03, .055], fa_lum('#ffc23c', .4), 7)
        g.build()
    geo.card(burgundy(), X(976.5), Z(199, d0 - .30), .36, .50, d0 - .30, .9, glow=.45, rot=.07, name='burgundy patch')
    # inside
    di = d0 + 2.2
    geo.card(inside_art(), X(DOOR[0]), Z(214 - 38 - 10, di), 70 / 28, 76 / 26.63, di, .9, glow=1.25, name='inside noink')
    g = G('sawdust inside noink')
    g.quadz(X(922), X(978), d0 - .02, di, .006, fa_lum('#ffc070', .55, .9))
    g.build()
    # nine people who have heard there will be a tenth bout. Six are inside the door, three are still shadows on the cloth
    who = (('townb', 31, 928, .55, .98), ('towna', 22, 939, 1.35, .90), ('townc', 27, 948.5, .75, .64), ('townd', 40, 959, 1.6, .90), ('towna', 35, 969, .6, .97), ('townb', 24, 978, 1.4, .92))
    qs = []
    for f in range(6):
        with grab() as o:
            for i, (c, dr, u, b, k) in enumerate(who):
                p = (f + i * 2) % 6
                step = (0, .5, 1.3, 1.9, 1.3, .5)[p]
                lift = (0, .02, .045, .02, 0, 0)[p]
                geo.person(c, X(u + step), d0 + b, lift, 'idle', (f + i) % 2, flip=False, glow=.34, tint=('#8a3c40', '#a8524a', '#94423e')[i % 3], k=k, dress=dr)
            g = G('queue hats')
            x, z = X(969 + (0, .5, 1.3, 1.9, 1.3, .5)[(f + 8) % 6]), 1.78
            hm = flat('#5a2430', .8)
            g.lathe([(0, 0), (.18, 0), (.18, .025), (.11, .03), (.115, .17), (0, .175)], x + .02, d0 + .57, z - .04, hm, 16)
            bx = X(948.5) + .10 * math.sin(f * TAU / 6)          # the small one has a balloon
            g.ball(bx + .16, d0 + .7, 1.98, .15, fa_lum('#4ac8d8', .6), 14, rz=.18)
            g.tube([(bx + .16, d0 + .7, 1.80), (X(948.5) + .14, d0 + .7, .8)], .007, flat('#fff0d0'), 3)
            g.build()
        qs.append(o)
    def shuffle(f):
        for i, s in enumerate(qs):
            for o in s:
                o.hide_render = i != f
    shuffle(0)
    K.anim('tent_queue', (923, 984, 146, 214), 6, 2.2, shuffle)
    # the two old piles carry the sign now
    dp = D(210.5)
    pr.piles(K, [917, 990], 210.5, .165, 142, c='#5a3c3a', haze='#1e2150', k=.10, ray=None, shells=True, cap=False, foot=False, tide=.55)
    ds = D(213) - .17
    x0, x1, zt, z0 = X(917), X(990), Z(127.5, ds), Z(143, ds)
    g = G('sign')
    gold = fa_lum('#ffc446', .30)
    g.box(x0 - .04, x1 + .04, ds, ds + .10, z0, zt, wood('#7a2a30', along='x'))
    for a, b, c, e in ((x0 - .08, x1 + .08, zt - .05, zt + .03), (x0 - .08, x1 + .08, z0 - .03, z0 + .05), (x0 - .08, x0, z0, zt), (x1, x1 + .08, z0, zt)):
        g.box(a, b, ds - .04, ds + .11, c, e, gold)
    for x in (x0 + .02, x1 - .02):                               # lashed to the piles
        for k in range(4):
            g.lathe([(.17, 0), (.205, .03), (.17, .06)], x, dp, z0 - .34 + k * .07, wt.manila('#d8b880'), 14)
    g.build()
    geo.card(sign_art(), (x0 + x1) / 2, (z0 + zt) / 2, x1 - x0, zt - z0 - .08, ds - .006, .7, glow=.62, name='big top sharp')
    per = [(918.6 + 69.8 * k / 7, 128.6) for k in range(8)] + [(988.4, 135.2)] * 1 + [(988.4 - 69.8 * k / 7, 141.8) for k in range(8)] + [(918.6, 135.2)]
    hot = [emit(c, 9, 3.2) for c in ('#ffdc90', '#fff0c8')]
    if True:                                                     # twenty bulbs; the third from the left has its own opinion
        g = G('sign bulbs')
        for i, (u, y) in enumerate(per + [(918.6 + 34.9, 128.6), (918.6 + 34.9, 141.8)]):
            if i != 2:
                g.ball(X(u), ds - .085, Z(y, ds - .085), .046, hot[i % 2], 10)
        g.build()
    with grab() as o:
        g = G('sign bulb three')
        g.ball(X(per[2][0]), ds - .085, Z(per[2][1], ds - .085), .046, hot[0], 10)
        g.build()
    K.flicker('tent_bulb', (930, 948, 118, 138), o, 'buzz', every=[4, 11])
    life.bird(K, 'gull', 981, SY(zt + .03, ds), d=ds + .03, pose='look', face=-1)                 # he was here first, too
    # THIS WAS HERE FIRST; the ticket stool with its cigar box
    board(('THIS WAS', 'HERE FIRST'), 868, 208.5, 27, 12.5, D(217), bg='#f4e6c4', fg='#8a2430', rot=.06, stake=217, seed=5, glow=.30)
    board(('PAY WHAT', 'IT WAS WORTH.', 'AFTERWARDS.'), 900, 181, 27, 18.5, D(212) , bg='#f4e6c4', fg='#5a2030', rot=-.03, stake=212, seed=8, glow=.34)
    g = G('ticket stool')
    x, d = X(900), D(214.5)
    wd = wood('#b87a48')
    g.lathe([(0, .54), (.24, .54), (.25, .56), (.25, .60), (0, .61)], x, d + .1, 0, fa_lum('#c8343c', .12), 20)
    for sx, sy in ((-.17, 0), (.17, 0), (0, .2)):
        g.tube([(x + sx * .7, d + .1 + sy * .5, .55), (x + sx * 1.1, d + .05 + sy, 0)], .028, wd, 6)
    g.tube([(x - .15, d + .06, .22), (x + .15, d + .06, .22)], .018, wd, 5)
    g.box(x - .17, x + .17, d + .02, d + .20, .61, .73, fa_lum('#e0a84a', .16))
    g.box(x - .172, x + .172, d + .012, d + .02, .64, .70, fa_lum('#a8262a', .2))
    g.poly([(x - .17, d + .20, .73), (x + .17, d + .20, .73), (x + .17, d + .27, .92), (x - .17, d + .27, .92)], fa_lum('#fff0c8', .25))         # the lid stands open
    for k in range(6):
        g.lathe([(0, .012), (.035, .012), (.035, 0)], x - .11 + .045 * k, d + .10 + .03 * (k % 2), .725, fa_lum('#ffd04a', .4), 9)
    g.box(x - .02, x + .09, d + .10, d + .12, .72, .81, fa_lum('#8ac06a', .2))
    g.build()
    # sawdust and many feet: a path from the door, and the light that lies on it
    r = random.Random(9)
    g = G('sawdust path noink')
    for k in range(230):
        y = 209 + 34 * r.random() ** 1.6
        u = 950 + r.gauss(0, 1) * (13 + (y - 209) * .55)
        s = r.uniform(.02, .055)
        g.rbox(X(u), D(y), .004, s, s * 2.4, .006, r.uniform(0, 3), flat(('#e8b070', '#d89858', '#f4cc90')[k % 3], .95))
    for u, y, a in ((938, 226, .3), (958, 231, .1), (946, 238, -.2), (967, 222, .5)):                 # stubs of tickets
        g.rbox(X(u), D(y), .010, .11, .16, .006, a, flat(('#f4e6c4', '#e87a86')[int(u) % 2], .8))
    g.build()
    q = geo.light('AREA', (X(950), d0 - .30, 1.15), 95, '#ffb65c', 1.5, size_y=1.9)                 # through the door
    geo.aim(q, (X(950), -5.0, -.6))
    q.visible_glossy = False
    for u, w, p, c in ((848, 3.0, 30, '#ff9a78'), (1022, .8, 8, '#ff9a78')):                       # through the cloth
        q = geo.light('AREA', (X(u), d0 - .32, .95), p, c, w, size_y=1.3)
        geo.aim(q, (X(u), -5.0, -.4))
        q.visible_glossy = False
    for u in (930, 954, 978):
        geo.light('POINT', (X(u), ds - .42, Z(135, ds - .42)), 7, '#ffd890', .12).visible_glossy = False
    K.glow(950, 182, 62, '#ffbc68', .20, rim=.5)
    K.glow(848, 184, 74, '#ff9c78', .11, rim=.35)
    K.glow(953, 135, 44, '#ffd890', .12)
    K.add_ambient('dust_motes', 950, 176, w=60, h=60)


@art2d.cached
def burgundy():
    return patch('burgundy', 12, 15)


def fa_lum(c, k=.2, rough=.7):
    from kit import fair as fa
    return fa.lum(c, k, rough)



def beam_words(K):
    d = D(213) - .115
    words('MIND YOUR HEAD', 890, 119.3, 10.5, d, glow=.10)


def hotel(K):
    """LOBSTER HOTEL: six rooms, one guest"""
    d = D(214) + .30
    r, g = random.Random(4), G('pots')
    at = [(1027 + i * 20.5, 0.) for i in range(3)] + [(1037.5 + i * 20.5, .415) for i in range(2)] + [(1047, .83)]
    for i, (u, z) in enumerate(at):
        wt.lobster_pot(g, X(u), d + r.uniform(-.02, .03), z, ang=r.uniform(-.08, .08))
    wt.rope_coil(g, X(1096), D(214) + .2, 0, .20, 4)
    for u, z, c in ((1093, .16, '#e8783c'), (1100, .12, '#f0e4cc')):
        g.ball(X(u), D(214), z, .12, paint(c, .5, .4, .4), 10, rz=.15)
    g.build()
    for i, (u, z) in enumerate(at):
        geo.card(pr.placard((str(i + 1),), 60, 60, '#f0e6cc', '#8a2c34', border=False, seed=i), X(u) + .22, z + .30, .17, .17, d - .30 - .002 * i, .9, glow=.05, name=f'room {i} sharp')
    board(('LOBSTER HOTEL', 'VACANCIES: 5'), 1049, 147, 54, 20, D(213) - .14, bg='#e8dcc0', fg='#a83a28', hang=126, rot=.012, seed=6)
    x, z, m = X(1047), 1.24, flat('#c8482c', .4, .5)             # room 6 has the roof terrace
    dd = d - .06
    g = G('lobster')
    g.ball(x, dd, z + .10, .085, m, 10, rz=.12)
    for i in range(3):
        g.ball(x + .10 + .07 * i, dd, z + .06 - .012 * i, .06 - .008 * i, m, 8)
    g.poly([(x + .30, dd, z + .03), (x + .41, dd, z + .10), (x + .41, dd, z - .02)], m)
    for s in (-1, 1):
        g.tube([(x - .02 + s * .03, dd - .05, z + .19), (x - .03 + s * .045, dd - .06, z + .25)], .008, m, 4)
        g.ball(x - .03 + s * .045, dd - .06, z + .26, .020, flat('#14101a', .3), 6)
        g.tube([(x - .02 + s * .03, dd - .05, z + .18), (x - .10 + s * .14, dd - .06, z + .36), (x - .16 + s * .24, dd - .06, z + .40)], .005, m, 3)
    for i in range(3):
        g.tube([(x - .05 + .05 * i, dd - .06, z + .06), (x - .09 + .06 * i, dd - .13, z + .0)], .012, m, 4)
    g.tube([(x + .06, dd - .05, z + .10), (x + .14, dd - .10, z + .14)], .020, m, 5)
    g.ball(x + .17, dd - .10, z + .17, .05, m, 8, rz=.07)
    g.build()
    sets = []
    for f in range(4):
        with grab() as o:
            g, t = G('claw'), .35 + .42 * math.sin(f * 1.05)
            a, b = (x - .07, dd - .06, z + .13), (x - .17, dd - .08, z + .20)
            c = (b[0] - .15 * math.sin(t), dd - .08, b[2] + .15 * math.cos(t))
            g.tube([a, b, c], .022, m, 5)
            g.ball(c[0], c[1], c[2] + .04, .055, m, 8, rz=.085)
            g.poly([(c[0] - .06, c[1] - .02, c[2] + .06), (c[0] - .02, c[1] - .02, c[2] + .20), (c[0] + .0, c[1] - .02, c[2] + .08)][::-1], m)
            g.poly([(c[0] + .01, c[1] - .02, c[2] + .08), (c[0] + .05, c[1] - .02, c[2] + .18), (c[0] + .055, c[1] - .02, c[2] + .05)][::-1], m)
            g.build()
        sets.append(o)
    wt._frames(K, 'lobster', sets, 7, 2, mode='pingpong', wait=[3., 8.], runs=3)


def lantern(K, u=1112):
    """the ship's lantern somebody lights every evening for boats that no longer come"""
    d = D(213) - .16
    x, z = X(u), Z(150, d)
    with grab() as o:
        g = G('lantern')
        links(g, [(x, d, Z(126, d)), (x, d, z + .30)], .014)
        g.lathe([(.12, 0), (.13, .03), (.09, .05)], x, d, z - .16, brass(), 14)
        g.lathe([(.10, .22), (.13, .24), (.05, .34), (.03, .36), (0, .36)], x, d, z - .16, brass(), 14)
        for i in range(4):
            t = i * TAU / 4 + .5
            g.tube([(x + .11 * math.cos(t), d + .11 * math.sin(t), z - .13), (x + .11 * math.cos(t), d + .11 * math.sin(t), z + .07)], .009, brass(), 4)
        g.ball(x, d, z - .02, .055, emit('#ffb050', 4, 2.6), 10, rz=.085)
        g.build()
        geo.light('POINT', (x, d - .25, z), 26, '#ffb060', .08)
    K.flicker('lantern', (u - 34, u + 34, 124, 200), o[-1:], 'buzz', every=[3, 9])
    K.glow(u, 150, 30, '#ffb060', .16)


def boat(K):
    """stranded, name sanded off, all but one letter"""
    n0 = 1262
    with grab() as o:
        g = G('stranded boat')
        h = wt._Hull(g, 5.0, 1.6, .80, paint('#7a9a94', .7, .75, .7, under='#a89078'), paint('#e4d8c4', .7, .7, .6, under='#a88a68'), rim=wood('#a88860'), inner=wood('#7a5c48', tone=.5), strakes=5, n=20)
        for t in (.22, .48, .72):
            p = h.pt(t)
            g.box(p[0] - .13, p[0] + .13, p[1] * .9, -p[1] * .9, p[2] - .16, p[2] - .11, wood('#a88464', along='y'))
        p = h.pt(.35)
        for t0, t1, c0, c1, L in ((.56, .72, '#a83c44', '#e8d0a0', .46), (.60, .67, '#d8a848', '#4a7a80', .34)):      # blankets, hung over the side to air
            q0, q1 = h.pt(t0), h.pt(t1)
            off = .02 if L > .4 else .05
            prof = ((.55, -.16), (.10, .02), (-.02 - off, .05 + off), (-.05 - off, -.10), (-.03 - off, -.28 - L * .3), (.03 - off, -.22 - L))
            def fall(u, v, q0=q0, q1=q1, prof=prof):
                k = min(4.999, v * 5)
                i, f = int(k), k % 1
                y, z = (prof[i][j] + (prof[i + 1][j] - prof[i][j]) * f for j in (0, 1))
                return (q0[0] + (q1[0] - q0[0]) * u, q0[1] + (q1[1] - q0[1]) * u + y - .02 * math.sin(u * 14) * v, q0[2] + (q1[2] - q0[2]) * u + z)
            g.sheet(fall, 12, 15, cloth(c0, c1, .14))
        g.tube([(h.pt(.06)[0], .3, .5), (h.pt(.06)[0] - .1, .35, 2.1)], .035, wood('#8a6a52', along='z'), 7)       # the stump of a mast
        g.tube([(h.pt(.06)[0] - .1, .35, 2.0), (X(1172) - X(n0), .3, 2.25)], .012, wt.manila(), 4)
        g.build()
    wt._put(o, X(n0), D(214) + .80, -.03, 1., False)
    for q in o:                                                  # she leans towards us and to the left
        q.rotation_euler = (math.radians(-6), math.radians(3), 0)
    d = D(214) - .10
    # the sanded place
    geo.card(sanded(), X(1236), Z(196, d), 62 / 28, 15 / 26.63, d - .06, .9, rot=-.05, glow=.03, name='sanded sharp')
    g = G('left over')
    g.tube([(X(1333), D(214), 0), (X(1350), D(212) - .33, 2.1)], .03, wood('#c8a074', along='z'), 6)               # an oar
    g.box(X(1330) - .02, X(1330) + .14, D(214) - .03, D(214), .02, .60, paint('#c8503c', .6, .6, .5))
    g.build()
    board(('NOT LOST.', 'RESTING.'), 1303, 203, 34, 17, d - .22, bg='#efe4cc', fg='#26425e', rot=.05, seed=12)
    for u, w in ((1200, 1.6), (1268, 2.4), (1330, 1.2)):
        pr.dune(K, u, 217, w, .12, .7, c='#a8866e')
    life.bird(K, 'gull', 1326, 182, d=D(214) + .7, pose='stand', face=-1)
    # socks on the line between mast and pile: somebody does live here now and then
    with grab() as o:
        g = G('socks')
        x, dd = X(1186), .32
        z = Z(150, dd)
        for i, c in enumerate(('#d8a03c', '#d8a03c', '#5a7ab0')):
            q = x + i * .16 - .1
            g.slab([(q, z - .30), (q + .14, z - .30), (q + .14, z - .22), (q + .08, z - .21), (q + .08, z), (q, z)], dd - .01, dd + .01, cloth(c))
            g.box(q - .006, q + .086, dd - .016, dd + .016, z - .07, z + .004, cloth('#f0e6d8'))
            g.ball(q + .14, dd, z - .26, .042, cloth('#f0e6d8'), 8, ry=.02)
        g.build()
    K.sprite('socks', 'sway', 1188, 150, o, amp=4., speed=.8)


@art2d.cached
def sanded(v=3):
    """pale raw wood where a name was; seven letters are ghosts, the C has survived"""
    r = random.Random(9)
    im = Image.new('RGBA', (620, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(60):
        x, y, w = r.uniform(110, 520), r.uniform(30, 120), r.uniform(50, 110)
        d.line([(x - w, y + 10), (x + w, y - 10)], fill=r.choice(((206, 176, 140, 190), (222, 196, 160, 170), (190, 158, 128, 190))), width=r.randrange(8, 18))
    f = art2d.font('AlfaSlabOne-Regular.ttf', 112)
    d.text((66, 77), 'C', fill='#5a2430', font=f, anchor='mm')
    d.text((62, 73), 'C', fill='#a8283a', font=f, anchor='mm')
    for x in (186, 270, 352, 440, 520):                          # one foot of a letter each
        d.line([(x, 116), (x + 26, 116)], fill=(150, 70, 74, 120), width=6)
    return im


def stair(K):
    pr.stair_foot(K, 1360, 1442)
    d = D(216) - .06
    words('MIND', 1412, 181, 11, d, rot=.02)                     # straight on the stone, with what was left of the white paint
    words('THE WEED', 1413, 192, 11, d, rot=-.02)
    pr.tideline(K, 1092, 1160, 217, n=14, bottle=1112, shoe=1138)
    pr.tideline(K, 600, 664, 217, n=9)
    pr.tideline(K, 232, 306, 218, n=8)


def rubbish(K):
    """rope, floats and iron in the half dark under the beams"""
    d = D(212) - .30
    pr.chain(K, (481, 124), (579, 122), 12, .25)
    pr.chain(K, (757, 152), (757, 190), 0, D(212) - .40)
    g = G('gear')
    wt.ring_(g, X(757), D(212) - .33, Z(150, d))
    for i in range(4):                                           # a rope round the pile by the nest
        g.lathe([(.31, 0), (.335, .02), (.31, .04)], X(590), D(212), Z(182, d) + i * .045, wt.manila('#a08a6a'), 20)
        g.lathe([(.31, 0), (.335, .02), (.31, .04)], X(1163), D(212), Z(150, d) + i * .045, wt.manila('#a08a6a'), 20)
    wt.ringbuoy(g, X(1163), D(212) - .36, Z(168, d), .30)
    g.build()
    # a net that dried up here in some other summer
    g = G('net noink')
    a, b, e = X(1176), X(1330), .58
    g.sheet(lambda u, v: (a + (b - a) * u, e, Z(104, e) - (.35 + .55 * math.sin(math.pi * ((u * 2.4) % 1))) * v), 40, 6, wt.netting('#5a7a78'))
    for i in range(9):
        u = (i + .5) / 9
        g.ball(a + (b - a) * u, e - .03, Z(104, e) - (.35 + .55 * math.sin(math.pi * ((u * 2.4) % 1))), .055, flat('#d88a4a', .8), 8)
    g.build()


def ripples(K, u0, u1, y0, y1, d, name):
    """the sea throws its light up on the wood"""
    c, sets, r = ('#a8a0ff' if bulbs(K) else '#ffc078'), [], random.Random(int(u0))
    at = [(r.uniform(u0 + 6, u1 - 20), r.uniform(y0 + 2, y1 - 2), r.uniform(9, 22), r.uniform(0, 6)) for _ in range(max(5, int((u1 - u0) / 9)))]
    for f in range(6):
        with grab() as o:
            g, t = G('ripple noink flat'), f * TAU / 6
            for u, y, w, q in at:
                k = .5 + .5 * math.sin(t + q)
                pts = [(u + w * i / 8 + 2 * math.sin(t + q), y + 1.5 * math.sin(i * .9 + t + q)) for i in range(9)]
                for (a, ya), (b, yb) in zip(pts, pts[1:]):
                    h = .15 + .30 * k
                    g.poly([(X(a), d, Z(ya + h, d)), (X(b), d, Z(yb + h, d)), (X(b), d, Z(yb - h, d)), (X(a), d, Z(ya - h, d))], emit(c, 1., .34))
            g.build()
        sets.append(o)
    wt._frames(K, name, sets, 5, 2)


def alive(K):
    n = bulbs(K)
    ripples(K, 970, 1064, 114, 124, D(213) - .118, 'ripple_a')
    ripples(K, 1106, 1150, 114, 124, D(213) - .118, 'ripple_b')
    pr.feet(K, 214, 312, 118, 'feet_a', wait=(4., 11.))
    pr.feet(K, 486, 580, 118, 'feet_b', wait=(3., 9.))
    pr.feet(K, 1184, 1290, 118, 'feet_c', wait=(6., 14.))
    # beams in the air. The one on the heart stands still
    c = '#ffd8a0' if n else '#ffc890'
    shaft(K, 722, 64, 128, 200, D(213) - .3, c, .06)
    for u, w, k in ((352, 26, .13), (206, 22, .10), (1084, 40, .10), (486, 24, .10), (1290, 60, .10), (60, 30, .09)):
        shaft(K, u, w, 130, 212, D(216) - .4, c, k)
    for i, (u, w, k, p) in enumerate(((300, 16, .13, 9.), (560, 20, .13, 11.), (930, 18, .10, 10.), (1210, 18, .13, 12.))):
        shaft(K, u, w, 132, 236, -2.0, '#ffc48a', k, f'beam_{i}', 6, False, p)
        shaft(K, u + 14, w * 1.3, 132, 240, -2.0, (pr.ROSE, pr.MINT, pr.AMBER, pr.ROSE)[i], k * 1.3, f'colour_{i}', 9 if i % 2 else -9, True, p * .6)
    for x, y in ((38, 200), (276, 140), (640, 138), (1180, 138)):
        K.add_ambient('drip', x, y, rate=.12)
    K.add_ambient('dust_motes', 640, 130, w=130, h=90)
    K.add_ambient('dust_motes', 290, 130, w=200, h=90)
    K.add_ambient('dust_motes', 1180, 130, w=170, h=90)
    if n:
        for x, c in ((210, pr.ROSE), (420, pr.AMBER), (560, pr.MINT), (900, pr.AMBER), (1040, pr.ROSE), (1260, pr.AMBER)):
            K.glow(x, 236, 60, c, .13)
    else:
        K.glow(330, 160, 30, '#ffc890', .10)
        K.glow(1052, 176, 44, '#ffc890', .09)
    K.add_life('birds', y=[140, 150], rate=.05, tint='#5a3a5a')


JOINTS = (164, 206, 248, 290, 332)                               # screen lines of the iron hoops on the piles in front


def front(K):
    """four piles in front of the fight, as wide as a man: he can hide behind them. The game makes a foreground piece glass (thirty percent) while somebody stands behind its
    rectangle, and a whole pile of glass is only a grey pane. So each pile is six pieces, one on the other, held by iron hoops: only the two or three behind which he stands go
    clear, above his head and under his feet the pile stays wood. The first piece hangs over everybody's head. Built from the foot up: a piece covers the cut end of the one below"""
    d = D(384)
    at = lambda y: (384 - y) / 26.63                             # height above the foot
    tar, up_, rope = pr.crust('#3e2c36', 2.0, .6, None), pr.crust('#21171e', 1., .6, None), wt.manila('#c8ae80')
    hoop, wool = metal('#7a5c56', .55, .8, .4), [cloth(c) for c in ('#8c463e', '#b8aa8c', '#3d626c', '#b8aa8c')]
    zs = [-.3] + [at(y) for y in reversed(JOINTS)] + [16.]
    P = lambda x, t, r_=.30: (x + r_ * math.sin(t), d - r_ * math.cos(t))      # on the wood: t = 0 looks at us

    def pile_(name, u, extra):
        r, x = random.Random(u), X(u)
        for i in range(6):
            z0, z1, m = zs[i], zs[i + 1], up_ if i == 5 else tar
            with grab() as o:
                g = G(f'fg {name} {i}')
                wood_ = [(.31, z0), (.32, .5), (.315, 1.05), (.285, 1.12), (.28, z1)] if i == 0 else [(.28, z0), (.28, z1)]
                g.lathe(wood_ + ([(.27, z1 + .005), (0, z1 + .005)] if i < 5 else []), x, d, 0, m, 18)
                if i:                                            # the hoop round its lower end, with the bolt that draws it tight
                    g.lathe([(.283, -.07), (.312, -.065), (.316, .0), (.312, .085), (.283, .09)], x, d, z0, hoop, 18)
                    t = r.uniform(-.7, .7)
                    g.box(P(x, t)[0] - .05, P(x, t)[0] + .05, P(x, t, .37)[1], P(x, t, .28)[1], z0 - .05, z0 + .07, hoop)
                else:
                    for _ in range(8):                           # mussels in clumps: no straight edge down there
                        t = r.choice((-1, 1)) * r.uniform(.9, 1.5)
                        g.ball(*P(x, t), r.uniform(.5, 1.8), r.uniform(.05, .10), tar, 8, rz=r.uniform(.07, .16))
                for _ in range(3 if 0 < i < 5 else 0):           # long cracks, each with one pale lip
                    t, l = r.uniform(-1.05, 1.05), r.uniform(.4, .9)
                    z = r.uniform(z0 + .18, z1 - .15 - l)
                    for w, c, q in ((.016, '#0c080e', 0.), (.010, '#b89a8c', .07)):
                        g.tube([(*P(x, t + q + r.uniform(-.03, .03), .284), z + l * k / 4) for k in range(5)], w, flat(c, .9), 4)
                if i in extra:
                    extra[i](g, x, z0, z1)
                g.build()
                for q in (-1, 0, 1) if i < 5 else (0,):         # below the deck it is as dark as a hole; the low sun finds the left side of the wood
                    geo.light('POINT', (x - 1.3, d - 1.5, (min(z1, z0 + 1.6) + z0) / 2 + 1.58 * q), 40, '#ffa070', .4)
            K.front(f'{name}{i}', [(u, 384)], o, parallax=1.0, dark=.42)

    def plate(no):                                               # the piles are counted, like everything that belongs to a harbour
        return lambda g, x, z0, z1: geo.card(pr.placard((no,), 110, 100, '#f0e8d4', '#26303e', font_='BebasNeue-Regular.ttf', wear=.5, pad=.04), x, z0 + .95, .44, .40, d - .325, .8, name='number sharp')

    def lashing(g, x, z0, z1):
        for i in range(6):
            g.lathe([(.29, 0), (.335, .035), (.29, .07)], x, d, z0 + .75 + i * .072, rope, 16)
        g.tube([(x - .30, d - .12, z0 + .85), (x - .43, d - .14, z0 + .6), (x - .37, d - .14, z0 + .3), (x - .41, d - .14, z0 + .12)], .032, rope, 6)
        g.tube([(x + .10, d - .33, z0 + .77), (x + .20, d - .36, z0 + .42), (x + .02, d - .36, z0 + .18), (x - .10, d - .36, z0 + .45), (x + .02, d - .34, z0 + .77)], .028, rope, 6)

    def irons(g, x, z0, z1):                                     # climbing irons, driven through the front: they belong to the pile and go with it
        for i in range(3):
            z = z0 + .36 + i * .47
            g.tube([(x - .20, d - .20, z), (x - .20, d - .40, z), (x + .20, d - .40, z), (x + .20, d - .20, z)], .030, metal('#c0aca4', .5, .7, .4), 6)

    def sock(g, x, z0, z1):                                      # somebody thought it looked cold
        z = z0 + .24
        for i in range(7):
            h = .15 + .03 * (i % 3)
            g.lathe([(.285, 0), (.325, .02), (.335, h / 2), (.325, h - .02), (.285, h)], x, d, z, wool[i % 4], 20)
            z += h - .01
        for i in range(12):
            t = -1.4 + 2.8 * i / 11
            g.tube([(*P(x, t, .33), z0 + .27), (*P(x, t, .35), z0 + .13)], .012, wool[1], 4)

    def net(g, x, z0, z1):                                       # hung up to dry in some summer
        for k in range(-3, 4):
            for s_ in (-1, 1):
                g.tube([(*P(x, k * .42 + s_ * .8 * (j / 6 - .5), .315), z0 + .25 + 1.05 * j / 6 + .06 * math.sin(k * 2.1 + j / 2)) for j in range(7)], .010, wt.manila('#a89a80'), 4)
        g.lathe([(.29, 0), (.325, .03), (.29, .06)], x, d, z0 + 1.3, rope, 16)
        for i, t in enumerate((-1.25, -.75, -.2, .35, .9, 1.35)):
            g.ball(*P(x, t, .34), z0 + .22 + .07 * (i % 2), .072, flat('#d8a878', .8), 10)
        g.tube([(x + .28, d - .14, z0 + 1.32), (x + .44, d - .16, z0 + .9), (x + .40, d - .16, z0 + .4)], .024, rope, 5)

    pile_('pile_a', 230, {4: plate('7'), 2: lashing})
    pile_('pile_b', 610, {4: irons, 3: irons, 2: irons, 1: irons})
    pile_('pile_c', 1010, {2: sock, 4: plate('19')})
    pile_('pile_d', 1330, {4: plate('31'), 3: net})


def build(K):
    ground(K)
    roof(K)
    legs(K)
    harbour_wall(K)
    ladder(K)
    children(K)
    window_two(K)
    heart(K)
    open_water(K)
    if K.state == 'tent':
        tent(K)
    beam_words(K)
    hotel(K)
    lantern(K)
    boat(K)
    stair(K)
    rubbish(K)
    alive(K)
    front(K)


MOODS = dict(bulbs=dict(requires='a4_lights_done', **dict(HOURS['night'], light=light, LOOK=dict(HOURS['night']['LOOK'], exposure=1.14, bloom=.52), LAYERS=pick('night', 'sea'))))
