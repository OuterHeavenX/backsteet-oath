"""Single things of the evening on the pier, its side jobs, Birdie and the fence (make.py thing pier [names]): west_things.gd, crew_things.gd, jobs_pier_things.gd,
birdie.gd move them about.

Things marked (up) hang at their middle: they are photographed UP units over their foot, the script draws them at Vector2(0, UP).

order (up)      the ORDER OF CLEARANCE on a door: 0, 1, 2 its loose corner in the wind, 3, 4, 5 on its way down. order_lies: under somebody's left shoe
fence_board     three boards of the fence, exactly those of the stack in the room oq_kettle (state fence_open): 1, 2 and 4 of its five
crew_ladder     four ladders, exactly those of the room bw_steps (state bunting), and what has dripped on them
antenna (up)    Tess's ten feet of antenna, 0 = her shoulder: a broom, a pipe, a piece of copper, coat hangers from the laundry, a pie tin, a bicycle lamp. Frames: seven views
                from east (0) over away from us (3) to west (6). antenna_up (up): on her back, on the way to the top of the wheel
clipboard (up)  Otto's list: as many ticks as men; clipboard_late: at night, with four
rope_turns, rope_coil   what holds the arch, and what is left of the rope
fortune_card    one of Harold's, large: 0 for printed words, 1 in his own hand, 2 out of ink
card_*          five of them, blown away: under kelp, under a hoof, in a mailbox, in a puddle, under the soup. card_hand (up): given back
treat_lemon, treat_waffle (up)   five frames from whole to gone; the tusks were extra and come last
phone_lines     six lines at Rosie's; the lamps on them belong to the script
rose_jacket (up)   satin, tissue paper, a bag of lavender: somebody kept the moths off
waltz_page (up)    the music on Walter's organ: 0 open, 1, 2, 3 a leaf being turned
dust_sheet      over the board one puts one's head through, the name NOBODY sewn on, and somebody on a soap box under it: 0 it hangs, 1 it slips, 2 it lies on the box
walter_piano    Rosie's upright: 0 open, with the waltz and two candles, 1 closed. Its keys lie 21 units up, 12 to 16 in front of a seated Walter
walter_console  the key desk of the carousel organ, with the hose that gives it breath; 1 under its dust sheet, as long as Walter is somewhere else"""
import contextlib
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import art2d
from kit import fair as fa
from kit.arch import *
from scn import geo
from scn.all import *

UP = 26.63                                                         # one metre
BEB, SLAB, MARK, RYE, ROCK, STEN, TAIL, LIME = ('BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'PermanentMarker-Regular.ttf', 'Rye-Regular.ttf',
                                               'RockSalt-Regular.ttf', 'StardosStencil-Bold.ttf', 'Yellowtail-Regular.ttf', 'Limelight-Regular.ttf')
LILAC, PURPLE, PALE = '#e6d9f8', '#5a2490', '#a888cc'               # Harold's card, his ink, his ink when it was cheap


# ================================================================================================ tools
@contextlib.contextmanager
def moved(M):
    """everything built inside is carried along by the matrix M"""
    with grab() as o:
        yield o
    bpy.context.view_layer.update()
    for q in o:
        q.matrix_world = M @ q.matrix_world


T = lambda x, y=0., z=0.: Matrix.Translation((x, y, z))
turn = lambda rad, axis='Z': Matrix.Rotation(rad, 4, axis)


def key(x, y, z, power=26, c='#ffe2b8', size=.5, dx=-1., dy=-2.2, dz=1.5):
    """a soft lamp for something small, from the left in front of it"""
    q = light('AREA', (x + dx, y + dy, z + dz), power, c, size, (math.radians(52), 0, math.radians(-24 if dx < 0 else 24)), size)
    q.visible_glossy = False


@mats.cached
def paper_(path, back='#cfc8c0', rough=.85, glow=0.):
    """a picture on the front, plain paper on the back"""
    s = mats.Sh('paper')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
    im.image = mats.image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    col = s.mix(s.n('ShaderNodeNewGeometry').outputs['Backfacing'], im.outputs[0], lin(back))
    return s.pbr(col, rough, alpha=im.outputs[1], emit=col if glow else None, estr=glow, spec=.2)


@mats.cached
def satin(c='#e2607e'):
    s = mats.Sh('satin')
    return s.pbr(s.hue(lin(c), .10, 2.), .24, spec=.9, coat=.5)


def leaf_(path, fn, nu=14, nv=14, back='#cfc8c0', name='leaf sharp', rough=.85, glow=0.):
    """a sheet of paper with a picture on it: fn(u, v) -> (x, y, z), v upwards; its front looks at us when u runs to the right"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)], [],
                   [(q, q + 1, q + nu + 2, q + nu + 1) for j in range(nv) for q in range(j * (nu + 1), j * (nu + 1) + nu)])
    uv = me.uv_layers.new(name='UVMap')
    for l in me.loops:
        uv.data[l.index].uv = ((l.vertex_index % (nu + 1)) / nu, (l.vertex_index // (nu + 1)) / nv)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(paper_(path, back, rough, glow))
    return link(bpy.data.objects.new(name, me))


def rope_(g, pts, r=.034, c=('#e2c48a', '#c8a264', '#d4b476'), pitch=.17, step=.02):
    """three strands laid round each other"""
    P, L = [Vector(p) for p in pts], [0.]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    n, S = max(int(L[-1] / step), 4), []
    for k in range(n + 1):
        s, j = L[-1] * k / n, 0
        while j < len(P) - 2 and L[j + 1] < s:
            j += 1
        S.append(P[j].lerp(P[j + 1], (s - L[j]) / max(L[j + 1] - L[j], 1e-6)))
    for q in range(3):
        way = []
        for k, p in enumerate(S):
            t = (S[min(k + 1, n)] - S[max(k - 1, 0)]).normalized()
            a = t.cross(Vector((0, -1, 0)) if abs(t.y) < .9 else Vector((0, 0, 1))).normalized()
            w = 2 * math.pi * (L[-1] * k / n / pitch + q / 3)
            way.append(tuple(p + (a * math.cos(w) + t.cross(a) * math.sin(w)) * r * .55))
        g.tube(way, r * .64, flat(c[q], .95, .1), 6)


def rough_paper(im, k=9, seed=1):
    """fibres and a slightly darker edge"""
    w, h = im.size
    r = random.Random(seed)
    n = Image.new('L', (w // 3, h // 3))
    n.putdata([128 + r.randint(-k, k) for _ in range((w // 3) * (h // 3))])
    n = n.resize((w, h), Image.BICUBIC)
    e = Image.new('L', (w, h), 255)
    ImageDraw.Draw(e).rectangle((0, 0, w - 1, h - 1), outline=225, width=max(w // 60, 2))
    e = e.filter(ImageFilter.GaussianBlur(w / 60))
    q = ImageChops.multiply(im.convert('RGB'), Image.merge('RGB', (e,) * 3))
    return ImageChops.add(q, Image.merge('RGB', (n,) * 3), 1, -128)


def mid(d, t, name, size, cx, y, c, w=None):
    """a line of text round cx, its top at y; returns its height"""
    while True:
        f = art2d.font(name, size)
        b = d.textbbox((0, 0), t, font=f)
        if w is None or b[2] - b[0] <= w or size < 8:
            break
        size -= 2
    d.text((cx - (b[0] + b[2]) / 2, y - b[1]), t, c, font=f)
    return b[3] - b[1]


def scrawl(d, x, y, w, tall, c, seed=0, wide=6, slant=.35):
    """a hand that nobody can read: loops of a broad pen"""
    r, px, pts = random.Random(seed), x, []
    step = tall * .52
    while px < x + w:
        n = r.randint(3, 7)
        for k in range(n):
            a = r.choice((.42, .36, .5, .45, 1., .95, -.62, .4)) * tall
            for j in range(12):
                t = j / 12 * 2 * math.pi
                h = a * (.5 - .5 * math.cos(t))
                pts.append((px + step * j / 12 + .20 * tall * math.sin(t) + slant * h, y - h))
            px += step
            if px > x + w:
                break
        for a, b in zip(pts, pts[1:]):
            q = .35 + .65 * abs(math.sin(math.atan2(b[1] - a[1], b[0] - a[0]) - .8))
            d.line((a, b), c, max(int(wide * q), 2))
        px, pts = px + tall * .55, []


# ================================================================================================ the fence
@art2d.cached
def thing_pier_order(step=False):
    w, h = 540, 760
    im = Image.new('RGB', (w, h), '#f4f2ec')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 132), '#2b4766')
    d.rectangle((0, 132, w, 142), '#9ab8d2')
    for k, (a, b) in enumerate(((30, 74), (58, 34), (86, 54))):    # three towers for a mark
        d.rectangle((a, b, a + 21, 104), '#e8f0f6')
    mid(d, 'GREYLINE', BEB, 118, 326, 28, '#ffffff', 380)
    y = 166 + mid(d, 'ORDER', BEB, 214, w / 2, 166, '#171c2a', 470) + 14
    y += mid(d, 'OF CLEARANCE', BEB, 122, w / 2, y, '#171c2a', 480) + 16
    d.rectangle((34, y, w - 34, y + 7), '#b3262c')
    y += 22
    y += mid(d, 'KETTLE STREET, ALL OF IT', BEB, 58, w / 2, y, '#b3262c', 470) + 20
    r = random.Random(7)
    for k in range(5):
        x = 36
        while x < (w - 70 if k < 4 else 250):
            q = r.randint(18, 62)
            d.rectangle((x, y, x + q, y + 9), '#8b93a4')
            x += q + 10
        y += 22
    y += 6
    for x, t, on in ((36, 'LEAVE', 1), (170, 'LEAVE QUIETLY', 0)):       # there is a choice
        d.rectangle((x, y, x + 24, y + 24), outline='#171c2a', width=4)
        if on:
            d.line((x + 3, y + 10, x + 11, y + 20, x + 28, y - 8), '#b3262c', 6)
        d.text((x + 32, y - 2), t, '#171c2a', font=art2d.font(BEB, 32))
    scrawl(d, 44, h - 34, 190, 52, '#28345a', 5, 7, .5)
    c, R = (w - 112, h - 104), 82                                        # the seal of a city that has been asked
    d.polygon([(c[0] + (R if k % 2 else R * .86) * math.cos(k * math.pi / 22), c[1] + (R if k % 2 else R * .86) * math.sin(k * math.pi / 22)) for k in range(44)], '#c22a30')
    d.ellipse((c[0] - 56, c[1] - 56, c[0] + 56, c[1] + 56), outline='#f0b8a8', width=5)
    d.polygon([(c[0] + (40 if k % 2 == 0 else 17) * math.sin(k * math.pi / 5), c[1] - (40 if k % 2 == 0 else 17) * math.cos(k * math.pi / 5)) for k in range(10)], '#f6d0c0')
    im = rough_paper(im, 6)
    if step:                                                             # whose shoe that was, one can see from the sole
        s = Image.new('L', (w, h), 0)
        q = ImageDraw.Draw(s)
        q.ellipse((170, 130, 372, 460), fill=170)
        q.ellipse((196, 470, 350, 640), fill=170)
        for k in range(12):
            q.rectangle((120, 150 + 44 * k, 420, 162 + 44 * k), fill=0)
        s = s.rotate(-14, Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
        im.paste('#4a3a48', (0, 0), s)
    return im


def order(K, i):
    x, y, z, w, h = X(K.u), D(K.y), 1., .54, .76
    p, back, hy = thing_pier_order(), '#b4bccb', math.hypot(w, h)
    if i < 3:
        far, r = ((.13, .11), (.21, .105), (.29, .110))[i]
        e = (w / hy, -h / hy)

        def fn(u, v):
            a, b, out = (u - .5) * w, (v - .5) * h, .004 * math.sin(u * 7 + v * 5)
            s = a * e[0] + b * e[1] - (hy / 2 - far)
            if s > 0:
                a, b, out = a + e[0] * (r * math.sin(s / r) - s), b + e[1] * (r * math.sin(s / r) - s), out + r * (1 - math.cos(s / r))
            return x + a, y - .014 - out, z + b
        leaf_(p, fn, 26, 30, back)
        g = G('nails')
        for a, b in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            q = (x + a * (w / 2 - .034), z + b * (h / 2 - .034))
            g.lathe([(0, -.022), (.013, -.020), (.021, -.010), (.022, 0)], q[0], y - (.018 if (a, b) != (1, -1) else .004), q[1], metal('#9aa4b8', .3, .25, .2), 12, 'y')
        s = (x + w / 2 - .034, z - h / 2 + .034)                         # what the loose corner has left on its nail
        g.poly([(s[0] - .045, y - .002, s[1] + .030), (s[0] - .030, y - .002, s[1] - .040), (s[0] + .040, y - .002, s[1] - .036), (s[0] + .036, y - .002, s[1] + .022), (s[0], y - .002, s[1] + .050)], flat('#e8e4da', .9))
        g.build()
    else:
        phi, rol, A = ((.80, .38, .12), (1.22, -.30, .16), (2.45, .55, .12))[i - 3]

        def fn(u, v):
            a, b = (u - .5) * w, (v - .5) * h
            o = A * (math.sin(math.pi * 1.35 * v + .35) - .55) + .05 * math.sin(3.4 * u)
            c, q = b * math.cos(phi) - o * math.sin(phi), b * math.sin(phi) + o * math.cos(phi)
            return x + a * math.cos(rol) - c * math.sin(rol), y + q, z + a * math.sin(rol) + c * math.cos(rol)
        leaf_(p, fn, 20, 26, back)
    key(x, y, z, 9, '#fff0dc', .7)


def lying(K, path, U, V, z=lambda u, v: 0., back='#cfc8c0', dx=0., dy=0.):
    """a sheet on the ground: U and V are its edges on the screen (units, right and up), z its height"""
    x, y = X(K.u + dx), D(K.y + dy)
    return leaf_(path, lambda u, v: (x + ((u - .5) * U[0] + (v - .5) * V[0]) / 28, y + ((u - .5) * U[1] + (v - .5) * V[1]) / 8.652, .012 + z(u, v)), 18, 18, back)


def order_lies(K, i):
    lying(K, thing_pier_order(True), (14.5, -2.2), (3.4, 8.2), lambda u, v: .26 * max(0., u + v - 1.45) ** 1.6 + .02 * math.sin(u * 6 + v * 3) ** 2, '#b4bccb')
    key(X(K.u), D(K.y), .2, 14, '#fff0dc', .8)


@art2d.cached
def thing_pier_scrap():
    """what is left of a poster: half a letter"""
    w, h = 200, 240
    im = Image.new('RGBA', (w, h), '#ecc250')
    d = ImageDraw.Draw(im)
    d.text((40, -70), 'R', '#b8322a', font=art2d.font(SLAB, 300))
    d.rectangle((0, 206, w, 214), '#b8322a')
    r, m = random.Random(4), Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon([(6 + r.randint(0, 10), 10 + 22 * k) for k in range(10)] + [(20 + 16 * k, 214 + r.randint(-6, 22)) for k in range(5)]
                              + [(112 + r.randint(-26, 26) + 4 * k, 210 - 20 * k) for k in range(11)] + [(120 - 16 * k, 4 + r.randint(0, 14)) for k in range(7)], 255)
    im.putalpha(m)
    return im


def fence_board(K, i):
    r, n, q = random.Random(81), (1, 2, 4)[i], None
    for k in range(5):                                                  # the same throw of the dice as in kit.seagate.gate
        h, lean = r.uniform(1.25, 1.72), r.uniform(-.05, .05)
        if k == n:
            q = h, lean
    (h, lean), x, w, y0 = q, X(K.u), .21, D(K.y) + .50
    yb, yt, t = y0 - .50 - .05 * (n % 2), y0 - .02 - .03 * (n % 3), .028
    m = wood('#4a3832', .6, .85, .9, 1.1, 'z')
    g = G('board')
    a = [(x - w / 2, yb, 0), (x + w / 2, yb, 0), (x + w / 2 + lean, yt, h), (x - w / 2 + lean, yt, h - .06)]
    g.poly(a, m)
    g.poly([a[1], (a[1][0], yb + t, 0), (a[2][0], yt + t, h), a[2]], m)
    g.poly([a[3], a[2], (a[2][0], yt + t, h), (a[3][0], yt + t, h - .06)], m)
    at = lambda s, v, o=.012: (x + s * w / 2 + lean * v, yb + (yt - yb) * v - o, h * v)
    I = metal('#8a8e98', .4, .5, .3)
    for s, v, b in ((-.5, .93, .05), (.45, .90, -.06), (.1, .05, .04)):  # nails that came along
        p = at(s, v, .0)
        g.tube([p, (p[0] + b * .3, p[1] - .06, p[2] + .01), (p[0] + b, p[1] - .11, p[2] + .045)], .009, I, 5)
        g.ball(p[0] + b, p[1] - .115, p[2] + .048, .017, I, 8)
    g.build()
    zz = .62 if n % 2 else .5
    text(('RO', 'NO', 'TH', 'AD', 'UG')[n], x + lean * zz, h * zz, .17, flat('#d8d2c4', .8), font=BEB, y=yb + (yt - yb) * zz - .02, ext=.001, bev=0, name='t noink')
    if i == 1:
        leaf_(thing_pier_scrap(), lambda u, v: (at(0, 0)[0] + lean * .82 - .085 + .17 * u, at(0, .74 + .14 * v, .016)[1], h * (.74 + .14 * v)), 4, 4, name='scrap noink sharp')
    d = G('old paint noink')
    for s, v, a_, b_ in (((-.3, .30, .05, .10), (.5, .22, .03, .16), (.0, .80, .06, .05)), (), ((.2, .82, .07, .09), (-.55, .70, .03, .14), (.4, .30, .04, .07)))[i]:
        p = at(s, v)
        d.poly([(p[0] - a_ / 2, p[1], p[2] - b_ / 2), (p[0] + a_ / 2, p[1], p[2] - b_ * .3), (p[0] + a_ * .4, p[1] + .02, p[2] + b_ / 2), (p[0] - a_ * .3, p[1] + .02, p[2] + b_ * .4)], flat('#5a8a7a', .9))
    if d.f:
        d.build()


# ================================================================================================ the arch
def crew_ladder(K, i):
    x, d, w = X(K.u), D(K.y), wood('#c89a5e', along='z', grime=.25)
    H, lean = 78 / 26.63, .045
    q = lambda s, t, o=0.: (x + s * (.25 - .054 * t), d + lean * t - o, H * t)
    g = G('ladder')
    for s in (-1, 1):
        g.tube([q(s, 0), q(s, 1)], .032, w, 6)
    for k in range(9):
        t = (5 + 9 * k) / 78
        g.tube([q(-1, t), q(1, t)], .022, wood('#dcb478', along='x', grime=.15), 6)
    if i in (1, 2):                                                     # a pot of paint, a bag of bulbs
        p = q(1 if i == 2 else -1, .30)
        g.lathe([(.075, 0), (.085, .16), (.09, .16)], p[0], d - .11, p[2] - .20, paint('#e0d8c8', .5, .4, .4) if i == 1 else cloth('#d8c8a0'), 12)
        g.tube([(p[0] - .08, d - .11, p[2] - .05), (p[0], d - .09, p[2] + .03), (p[0] + .08, d - .11, p[2] - .05)], .007, steel(), 4)
    r = random.Random(31 + i)
    cs = ('#f4ead8', '#e0483c', '#4aa89a', '#f0b83c')
    for k in range(11):                                                 # forty years of other people's colours
        s, t, c = r.choice((-1, 1)), r.uniform(.08, .95), cs[(k + i) % 4]
        p = q(s, t, .026)
        g.ball(p[0] + r.uniform(-.012, .012), p[1], p[2], r.uniform(.013, .026), flat(c, .6), 7, rz=r.uniform(.016, .05), ry=.012)
    for k in range(3):
        t = (5 + 9 * (2 + 2 * k)) / 78
        g.ball(x + r.uniform(-.15, .15), q(0, t)[1] - .018, q(0, t)[2] + .008, .028, flat(cs[(k + i + 1) % 4], .6), 7, rz=.014, ry=.014)
    if i in (0, 3):                                                     # the hook it hangs by when nobody needs it, a rag that has seen all the colours
        p, sd = q(1 if i else -1, .97), 1 if i else -1
        g.tube([(p[0], p[1] - .03, p[2] - .05), (p[0] + sd * .05, p[1] - .05, p[2] - .02), (p[0] + sd * .09, p[1] - .05, p[2] + .05), (p[0] + sd * .05, p[1] - .05, p[2] + .10), (p[0], p[1] - .05, p[2] + .07)], .012, steel(), 6)
        t = (5 + 9 * 5) / 78
        a, b = q(-.2, t), q(.45, t)
        g.sheet(lambda u, v: (a[0] + (b[0] - a[0]) * u + .02 * math.sin(v * 5), a[1] - .035 - .02 * math.sin(u * 9 + v * 2), a[2] + .03 - (.26 + .06 * math.sin(u * 8)) * v), 8, 6, cloth(('#d8503c', '#5a8ab8')[i % 2]))
    if i in (1, 3):                                                     # whose it is
        t = (5 + 9 * 7) / 78
        g.box(x - .10, x + .10, d + lean * t - .040, d + lean * t - .024, H * t - .055, H * t + .055, flat('#f0e2b8', .7))
    g.build()
    if i in (1, 3):
        text('B.S.', x, H * (5 + 9 * 7) / 78, .070, flat('#8a2a2c', .7), SLAB, d + lean * .9 - .046, .001, bev=0, width=.15, name='text sharp noink')


@art2d.cached
def thing_pier_tag(right=True):
    im = Image.new('RGBA', (260, 130), '#f0d49a')
    d = ImageDraw.Draw(im)
    mid(d, 'UP', SLAB, 92, 98 if right else 166, 26, '#a02c24')
    a, s = (182, 1) if right else (78, -1)
    d.polygon([(a - s * 14, 52), (a + s * 26, 52), (a + s * 26, 28), (a + s * 66, 65), (a + s * 26, 102), (a + s * 26, 78), (a - s * 14, 78)], '#a02c24')
    d.rectangle((0, 0, 259, 129), outline='#a8793c', width=5)
    return im


@art2d.cached
def thing_pier_sleeve():
    im = Image.new('RGBA', (300, 110), '#f4f6fa')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 300, 16), '#3a7ac0')
    d.rectangle((0, 94, 300, 110), '#3a7ac0')
    mid(d, 'SUDS & DUDS', BEB, 78, 150, 28, '#2a5a9a', 270)
    return im


def both(path_a, path_b, x, z, w, h, y, name='leaf sharp'):
    """a small board that can be read from in front and from behind"""
    leaf_(path_a, lambda u, v: (x + (u - .5) * w, y - .012, z + (v - .5) * h), 2, 2, name=name)
    leaf_(path_b, lambda u, v: (x - (u - .5) * w, y + .012, z + (v - .5) * h), 2, 2, name=name)


def aerial_(up=False):
    """the mast lies along x with its tip to the right, 0 = her shoulder. up: it will stand, then down is where -x is now"""
    dn = (lambda a, b: (-b, a)) if up else (lambda a, b: (a, -b))       # a sideways, b downwards -> (x, z)
    broom, pipe, cop, wire = paint('#2fb0a6', .45, .5, .1, under='#e8b878'), flat('#e6ecf6', .30, .7), flat('#f0985a', .30, .7), flat('#ffffff', .30, .6)
    tape, silver, coax = flat('#241e30', .6), flat('#c8ccd8', .35, .6, .5), flat('#f2e6cc', .6)
    g = G('mast')
    g.tube([(-1.14, 0, 0), (-.10, 0, 0)], .040, broom, 10)
    g.ball(-1.14, 0, 0, .046, broom, 10)
    g.tube([(-.16, 0, 0), (1.52, 0, 0)], .033, pipe, 10)
    g.tube([(1.42, 0, 0), (2.60, 0, 0)], .025, cop, 10)
    for a, b, r, m in ((-.22, -.04, .049, tape), (1.38, 1.54, .043, silver), (1.02, 1.12, .045, tape), (2.38, 2.46, .037, tape), (1.98, 2.06, .037, flat('#d8322c', .5)), (.44, .50, .041, flat('#d8322c', .5))):
        g.tube([(a, 0, 0), (b, 0, 0)], r, m, 10)
    g.tube([(-.13, -.02, .04), (-.16, -.05, .10), (-.10, -.06, .13)], .012, tape, 5)                       # the end of the roll
    # coat hangers, straightened out by somebody with a bad temper and a good ear
    for a, L in ((2.42, .25), (2.02, .31), (1.07, .47)):
        k = .02 * math.sin(a * 9)
        g.tube([(a - .035, 0, -L + .05), (a - .02, 0, -L), (a + k, 0, -L * .5), (a - k, 0, 0), (a + k * .6, 0, L * .55), (a - .01, 0, L), (a - .05, 0, L - .035)], .0255, wire, 7)
        g.ball(a - .035, 0, -L + .05, .034, flat('#ffc23c', .4), 8)
        g.ball(a - .05, 0, L - .035, .034, flat('#ffc23c', .4), 8)
    # the one that does the work: a loop, a soap dish, the lead to the ground
    L, a = .39, 1.62
    g.tube([(a - .055, 0, z) for z in (-L, 0, L)] + [(a, 0, L + .05), (a + .055, 0, L)] + [(a + .055, 0, z) for z in (0, -L)] + [(a, 0, -L - .05), (a - .055, 0, -L)], .0245, cop, 7)
    g.box(a - .10, a + .10, -.075, .055, -.065, .065, flat('#f6b8c4', .4))
    g.box(a - .115, a + .115, -.085, .065, .045, .075, flat('#fff0ec', .4))
    n = 64
    g.tube([(1.52 - 2.36 * k / n, .049 * math.cos(k * .95), .049 * math.sin(k * .95) - .004) for k in range(n + 1)], .0125, coax, 5)
    c = (-.80, .19) if not up else (-.96, .12)
    for k in range(4):                                                  # what is left of the lead
        R = .150 + .011 * k
        o = dn(.0, c[1])
        g.tube([(c[0] + o[0] + R * math.cos(t * .2618) * (1 if not up else .95), -.05 - .017 * k, o[1] + R * math.sin(t * .2618)) for t in range(25)], .0155, coax, 5)
    # Dot's pie tin: whatever wants to go east goes west
    g.lathe([(0, 0), (.115, 0), (.155, .055), (.178, .055), (.178, .066), (.150, .066), (.110, .012), (0, .012)], .90, 0, 0, flat('#eef2fa', .25, .8), 24, 'x')
    # the lamp of a bicycle, at the end where other people have eyes
    g.lathe([(0, 0), (.040, .0), (.062, .05), (.066, .10)], 2.58, 0, 0, chrome(), 16, 'x')
    g.ball(2.70, 0, 0, .070, emit('#ff2418', 6., 2.6), 16)
    g.lathe([(.068, 0), (.074, .012), (.068, .024)], 2.675, 0, 0, chrome(), 16, 'x')
    # one hanger still is a hanger
    px, pz = (.62, 0.) if not up else (1.07, -.30)
    H = lambda a, b: (lambda q: (px + q[0], -.030, pz + q[1]))(dn(a, b))
    hook = [H(.028, .015), H(.034, -.028), H(.0, -.054), H(-.036, -.030), H(-.030, .02), H(0, .075)]
    g.tube([hook[k] for k in range(6)], .021, wire, 7)
    g.tube([H(0, .075), H(.10, .125), H(.205, .185), H(.205, .215), H(-.205, .215), H(-.205, .185), H(-.10, .125), H(0, .075)], .021, wire, 7)
    g.build()
    if not up:
        both(thing_pier_sleeve(), thing_pier_sleeve(), .62, -.212, .30, .105, -.030)
        both(thing_pier_tag(True), thing_pier_tag(False), .235, -.165, .25, .125, -.02)
        s = G('string noink')
        s.tube([(.235, -.02, -.10), (.235, -.03, -.04)], .008, flat('#a8793c'), 4)
        s.build()
    r = G('rag')                                                        # whoever carries something long ties a red rag to its end
    r.sheet(lambda u, v: (lambda q: (-1.09 + q[0], -.045 - .03 * math.sin(u * 6 + v * 4), q[1]))(dn(-.10 + .17 * u + .05 * math.sin(v * 4), -.03 + (.30 + .07 * math.sin(u * 7)) * v)), 8, 10, cloth('#e2362e'))
    r.build()


def antenna(K, i):
    x, y = X(K.u), D(K.y)
    with moved(T(x, y, 1.) @ turn(i * math.pi / 6) @ turn(-.120, 'Y')):
        aerial_()
    key(x, y, 1., 46, '#ffe6c4', 1.4, -1.4, -3.0, 2.2)
    key(x, y, 1., 26, '#c8c0ff', 1.2, 2.2, -2.6, 1.4)


def antenna_up(K, i):
    x, y = X(K.u), D(K.y)
    with moved(T(x, y, 1.) @ turn(-math.pi / 2 + .05, 'Y')):
        aerial_(True)
    key(x, y, 1.8, 60, '#ffe6c4', 1.4, -1.6, -3.2, 1.6)


@art2d.cached
def thing_pier_list(n):
    im = Image.new('RGB', (320, 420), '#fbf4df')
    d = ImageDraw.Draw(im)
    mid(d, 'HIRED', MARK, 74, 160, 18, '#28305a', 280)
    for k in range(4):
        y = 128 + 72 * k
        d.rectangle((26, y, 70, y + 44), outline='#5a5470', width=7)
        scrawl(d, 96, y + 38, 170, 34, '#5a5470', 11 + k, 8, .2)
        if k < n:
            d.line((30, y + 18, 46, y + 38, 84, y - 16), '#1f9a4a', 16, 'curve')
    return rough_paper(im, 5)


def clipboard(K, i, n=None):
    x, y, z, w, h = X(K.u), D(K.y), 1., .40, .55
    g = G('clip')
    g.box(x - w / 2, x + w / 2, y, y + .022, z - h / 2, z + h / 2, wood('#b0683a', grime=.3))
    g.box(x - .115, x + .115, y - .035, y, z + h / 2 - .070, z + h / 2 + .012, metal('#cfd6e2', .25, .1, .1))
    g.tube([(x - .115, y - .030, z + h / 2 + .014), (x + .115, y - .030, z + h / 2 + .014)], .026, metal('#e6ebf4', .2, .0, .1), 9)
    g.tube([(x + w / 2 - .02, y - .02, z + .20), (x + w / 2 + .035, y - .035, z + .06), (x + w / 2 + .010, y - .035, z - .06)], .008, flat('#e8e0d0', .9), 4)
    g.tube([(x + w / 2 + .010, y - .035, z - .05), (x + w / 2 + .030, y - .040, z - .27)], .019, flat('#f2b52c', .5), 7)
    g.lathe([(0, 0), (.019, .045)], x + w / 2 + .030, y - .040, z - .312, flat('#e8c8a0', .8), 7)
    g.build()
    leaf_(thing_pier_list(i if n is None else n), lambda u, v: (x + (u - .5) * (w - .065), y - .010 - .05 * max(0., .25 - v) ** 1.5 * (.4 + u), z - .028 + (v - .5) * (h - .075)), 8, 14, '#e0d8c4')
    key(x, y, z, 8, '#fff0dc', .5)


def clipboard_late(K, i):
    clipboard(K, 0, 4)


def rope_turns(K, i):
    """round the left foot of the arch, x 859 to 890"""
    x, y, a, b = X(K.u), D(K.y), -.450, .640
    g = G('rope')
    for k in range(3):
        z = .700 + .088 * k
        rope_(g, [(x + a + .05, y + .32, z), (x + a - .01, y + .14, z), (x + a, y + .0, z), (x + a + .10, y - .035, z - .004), (x + .1, y - .04, z + .012), (x + b - .10, y - .035, z + .024),
                  (x + b, y + .0, z + .03), (x + b + .01, y + .14, z + .03), (x + b - .05, y + .32, z + .03)])
    for q in (.30, .385):                                               # the knot of somebody who has been to sea
        rope_(g, [(x + q, y - .05, .635), (x + q - .015, y - .115, .70), (x + q + .012, y - .125, .80), (x + q + .03, y - .115, .90), (x + q + .015, y - .05, .965)])
    rope_(g, [(x + .27, y - .13, .735), (x + .35, y - .165, .79), (x + .45, y - .13, .845)])
    rope_(g, [(x + .345, y - .12, .66), (x + .32, y - .125, .52), (x + .355, y - .12, .38), (x + .33, y - .12, .27)], .031)
    f = G('fray noink')
    for k in range(7):
        f.tube([(x + .33, y - .12, .28), (x + .33 + .016 * (k - 3), y - .125, .22), (x + .33 + .030 * (k - 3), y - .13, .17 + .01 * (k % 3))], .009, flat('#ecd29a', .95), 4)
    g.lathe([(.040, 0), (.044, .02), (.044, .05), (.040, .07)], x + .335, y - .12, .285, flat('#c8302c', .8), 10)
    g.build()
    f.build()


def rope_coil(K, i):
    """a sailor would have laid it better, but he was hired as a demolition man"""
    x, y, r = X(K.u), D(K.y), random.Random(12)
    g, pts = G('coil'), []
    for lay, (R, n) in enumerate(((.36, 4), (.27, 5))):
        for k in range(n * 30 + 1):
            t = k / 30 * 2 * math.pi
            j = .016 * math.sin(t * 3.1 + lay) + .012 * math.sin(t * 5.3)
            pts.append((x + (R + j) * math.cos(t), y + (R + j) * 1.05 * math.sin(t), .035 + .060 * k / 30 + .02 * lay))
        rope_(g, pts, .033, step=.03)
        pts = []
    rope_(g, [(x + .35, y - .10, .035), (x + .48, y - .30, .035), (x + .62, y - .12, .035), (x + .74, y - .28, .035), (x + .84, y - .20, .035)], .033)
    g.lathe([(.040, 0), (.043, .08), (.036, .09)], x + .80, y - .225, .035, flat('#c8302c', .8), 10, 'x')
    g.build()


# ================================================================================================ Harold's cards
def walrus_art(k=3):
    """how Harold sees himself: a top hat, a monocle, no sailor's cap. 230 x 300"""
    im = Image.new('RGBA', (230 * k, 300 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    I, M, L = PURPLE, '#a583cf', '#f1e8fb'
    s = lambda *a: [q * k for q in a]
    d.ellipse(s(8, 226, 222, 400), I)                                   # tails, lapels, a bow tie
    d.polygon(s(80, 236, 115, 300, 40, 300), M)
    d.polygon(s(150, 236, 115, 300, 190, 300), M)
    d.polygon(s(94, 236, 136, 236, 115, 300), L)
    d.ellipse(s(44, 100, 186, 246), I)
    d.ellipse(s(48, 104, 182, 242), '#cdb4e8')
    m = Image.new('L', im.size, 0)                                      # shade, as a wood-engraver cuts it
    q = ImageDraw.Draw(m)
    for t in range(-300, 330, 8):
        q.line(s(t, 60, t + 260, 320), 255, int(2.6 * k))
    h = Image.new('L', im.size, 0)
    ImageDraw.Draw(h).ellipse(s(48, 104, 182, 242), 255)
    ImageDraw.Draw(h).ellipse(s(26, 86, 150, 232), 0)
    im.paste(Image.new('RGBA', im.size, I), (0, 0), ImageChops.multiply(m, h))
    for x0, x1, y1 in ((78, 101, 284), (129, 151, 262)):                # one of them has been shorter since 1953
        d.polygon(s(x0 - 3, 206, x1 + 3, 206, (x0 + x1) / 2 + 5, y1 + 4, (x0 + x1) / 2 - 2, y1 + 4), I)
        d.polygon(s(x0 + 1, 206, x1 - 1, 206, (x0 + x1) / 2 + 2, y1 - 3), '#fffdf4')
    for c in (88, 142):
        d.ellipse(s(c - 38, 160, c + 38, 226), I)
        d.ellipse(s(c - 34, 164, c + 34, 222), L)
        for a in range(3):
            for b in range(3):
                d.ellipse(s(c - 15 + 14 * a + (4 if b % 2 else 0), 180 + 11 * b, c - 12 + 14 * a + (4 if b % 2 else 0), 183 + 11 * b), I)
    for sd in (-1, 1):
        for a in range(4):
            d.line(s(115 + sd * 58, 186 + 8 * a, 115 + sd * (101 - 4 * a), 172 + 15 * a), I, int(2.2 * k))
    d.ellipse(s(99, 150, 131, 172), I)
    d.ellipse(s(104, 153, 113, 158), L)
    d.ellipse(s(76, 128, 90, 144), I)
    d.ellipse(s(80, 130, 85, 135), '#ffffff')
    d.ellipse(s(124, 114, 166, 156), I)                                 # the monocle
    d.ellipse(s(129, 119, 161, 151), '#fbf6ff')
    d.ellipse(s(138, 129, 152, 145), I)
    d.ellipse(s(142, 131, 147, 136), '#ffffff')
    for a in range(12):
        d.ellipse(s(163 + 3.4 * a - .12 * a * a, 146 + 9 * a, 167.4 + 3.4 * a - .12 * a * a, 150.4 + 9 * a), I)
    d.line(s(70, 122, 82, 113, 96, 118), I, 5 * k)
    d.polygon(s(82, 232, 82, 254, 112, 243), '#f6eefe'), d.polygon(s(148, 232, 148, 254, 118, 243), '#f6eefe')
    d.ellipse(s(107, 235, 123, 251), I)
    hat = Image.new('RGBA', im.size, (0, 0, 0, 0))
    q = ImageDraw.Draw(hat)
    q.polygon(s(66, 10, 164, 10, 158, 100, 72, 100), I)
    q.ellipse(s(66, 2, 164, 18), I)
    q.polygon(s(71.4, 78, 158.6, 78, 158, 96, 72, 96), M)
    q.ellipse(s(36, 86, 194, 116), I)
    q.line(s(78, 18, 84, 72), '#c9aee6', 5 * k)
    q.line(s(88, 16, 92, 72), '#8a62b8', 3 * k)
    q.line(s(52, 98, 100, 106), '#c9aee6', 3 * k)
    im.alpha_composite(hat.rotate(7, Image.BICUBIC, center=(115 * k, 105 * k)))
    return im


@art2d.cached
def thing_pier_card(kind):
    """0 printed, 1 written, 2 out of ink. 7 pixels to a unit of the 190 x 104 card"""
    w, h = 1330, 728
    P, Q = (PURPLE, PALE) if kind < 2 else ('#cbb9e2', '#d1c1e8')
    im = Image.new('RGBA', (w, h), LILAC)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 26, w - 26, h - 26), 30, outline=P, width=12)
    d.rounded_rectangle((50, 50, w - 50, h - 50), 18, outline=Q, width=5)
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):                       # a fan in every corner
        c, sx, sy = (50 + a * (w - 100), 50 + b * (h - 100)), 1 - 2 * a, 1 - 2 * b
        d.rectangle((min(c[0], c[0] + sx * 92), min(c[1], c[1] + sy * 92), max(c[0], c[0] + sx * 92), max(c[1], c[1] + sy * 92)), LILAC)
        for k in range(5):
            t = math.radians(6 + 19.5 * k)
            e = (c[0] + sx * 100 * math.cos(t), c[1] + sy * 100 * math.sin(t))
            d.line((c, e), P, 7)
            d.ellipse((e[0] - 9, e[1] - 9, e[0] + 9, e[1] + 9), P)
        d.pieslice((c[0] - 44, c[1] - 44, c[0] + 44, c[1] + 44), {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[sx, sy], {(1, 1): 90, (-1, 1): 180, (-1, -1): 270, (1, -1): 360}[sx, sy], P)
    # the one who knows, in an oval
    d.ellipse((76, 118, 372, 610), P)
    d.ellipse((88, 130, 360, 598), LILAC)
    d.ellipse((98, 140, 350, 588), Q)
    d.ellipse((104, 146, 344, 582), '#f2e9fd' if kind < 2 else LILAC)
    if kind < 2:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).ellipse((104, 146, 344, 582), 255)
        s = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        f = ImageDraw.Draw(s)
        for k in range(28):                                             # rays: modesty is for fish
            t = k * math.pi / 14
            f.polygon([(224, 372)] + [(224 + 330 * math.cos(t + q), 372 + 330 * math.sin(t + q)) for q in (-.055, .055)], '#dcc8f2')
        q = walrus_art().resize((285, 372), Image.LANCZOS)
        s.alpha_composite(q, (82, 208))
        s.putalpha(ImageChops.multiply(s.getchannel('A'), m))
        im.alpha_composite(s)
        for a, b, t in ((236, 56, 'HAROLD'), (236, 622, 'KNOWS')):
            b_ = d.textbbox((0, 0), t, font=art2d.font(RYE, 62))
            d.rectangle((a - (b_[2] - b_[0]) / 2 - 14, b - 8, a + (b_[2] - b_[0]) / 2 + 14, b + b_[3] - b_[1] + 8), LILAC)
            mid(d, t, RYE, 62, a, b, P)
        for a, b, t in ((830, 40, 'ONE DIME'), (690, h - 62, 'NO REFUNDS. NO REGRETS.')):
            f = art2d.font(SLAB, 30)
            q = d.textlength(t, font=f)
            d.rectangle((a - q / 2 - 18, b - 26, a + q / 2 + 18, b + 36), LILAC)
            mid(d, t, SLAB, 30, a, b, P)
    if kind == 1:
        for k, n in enumerate((720, 760, 330)):
            scrawl(d, 430 + 26 * (k % 2) + (40 if k == 2 else 0), 246 + 112 * k, n, 78, P, 31 + k, 11, .55)
        d.line((880, 500, 930, 522, 1010, 484, 1100, 506), P, 8, 'curve')                               # he signs with what he has
        for a in (950, 996):
            d.polygon([(a, 426), (a + 24, 426), (a + 9, 520)], P)
    if kind == 2:                                                       # the ribbon has tried
        r = random.Random(3)
        for k in range(60):
            a, b = 470 + r.uniform(0, 640), 330 + r.uniform(-12, 12)
            d.line((a, b, a + r.uniform(8, 50), b + r.uniform(-1, 1)), '#b9a0da', 3)
    if kind < 2:                                                        # by hand, and not a very careful one
        t = Image.new('RGBA', (430, 170), (0, 0, 0, 0))
        q = ImageDraw.Draw(t)
        q.rounded_rectangle((8, 8, 422, 162), 16, outline='#c02a5c', width=10)
        mid(q, 'VOID IF TRUE', SLAB, 62, 215, 58, '#c02a5c', 370)
        r = random.Random(9)
        n = Image.new('L', (108, 43))
        n.putdata([255 if r.random() > .13 else 90 for _ in range(108 * 43)])
        t.putalpha(ImageChops.multiply(t.getchannel('A'), n.resize(t.size, Image.BICUBIC)).point(lambda v: int(v * .88)))
        t = t.resize((330, 130), Image.LANCZOS).rotate(12, Image.BICUBIC, True)
        im.alpha_composite(t, (w - t.width - 4, h - t.height - 2))
    q = rough_paper(im, 7, 5).convert('RGBA')
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((2, 2, w - 3, h - 3), 22, 255)
    q.putalpha(m)
    return q


def fortune_card(K, i):
    for o in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']:       # it hangs in front of the picture, not in it: a light of its own
        bpy.data.objects.remove(o)
    world('#fffaf4', '#f4ecff', '#b8a4dc', .72)
    x, y, w, h = X(K.u), D(K.y), 190 / 28., 104 / 26.63
    sun((.62, .74, -.72), 2.5, '#fff4e2', 3)

    def fn(u, v):
        c = max(0., u + v - 1.72) / .28                                         # a corner that somebody has thumbed
        return x + (u - .5) * w, y - .16 * math.sin(math.pi * u) - .05 * math.sin(v * 5 + 1) - .55 * c ** 1.7, v * h - .05 * c * c
    leaf_(thing_pier_card(i), fn, 40, 26, '#bfa8dc', rough=.6)


@art2d.cached
def thing_pier_slip(kind=''):
    w, h = 360, 250
    im = Image.new('RGBA', (w, h), LILAC)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, w - 14, h - 14), 16, outline=PURPLE, width=13)
    d.ellipse((38, 60, 122, 190), PURPLE)
    d.ellipse((50, 74, 110, 176), '#efe6fb')
    for a in (64, 84):
        d.polygon([(a, 104), (a + 14, 104), (a + 6, 164)], PURPLE)
    for k, n in enumerate((186, 170, 110)):
        scrawl(d, 142, 92 + 50 * k, n - 20, 36, PURPLE, 41 + k + len(kind), 11, .4)
    if kind == 'soup':
        d.arc((150, -60, 420, 200), 20, 200, '#a87a34', 12)
    if kind == 'wet':
        im = im.filter(ImageFilter.GaussianBlur(2.2))                           # purple, and it runs
    return rough_paper(im, 6, 3)


@mats.cached
def lively(c, e=.22, rough=.35):
    """a colour that keeps its own in the violet light under the boards"""
    s = mats.Sh('lively')
    return s.pbr(lin(c), rough, spec=.5, emit=lin(c), estr=e)


def card_down(K, i):
    """under the boards: a crab found it first, and by the look of it the crab has read it"""
    lying(K, thing_pier_slip(), (15.0, 2.0), (-3.2, 8.2), lambda u, v: .05 + .20 * v ** 1.6 + .10 * max(0., u - .6) ** 1.4, '#a890c8')
    x, y, g = X(K.u), D(K.y), G('crab')
    cx, cy, red, pale, dark = x - .25, y - .27, lively('#ff4a26'), lively('#ffb488', .12), flat('#2a1626', .3, .6)
    g.ball(cx, cy, .100, .135, red, 18, rz=.085)
    g.ball(cx, cy - .055, .074, .096, pale, 14, rz=.044)
    for sd in (-1, 1):
        g.tube([(cx + sd * .042, cy - .06, .155), (cx + sd * .050, cy - .07, .215)], .013, red, 8)
        g.ball(cx + sd * .050, cy - .072, .235, .037, flat('#fffdf4', .3), 12)
        g.ball(cx + sd * .043, cy - .106, .235, .018, dark, 8)
        for k in range(3):
            q = -.06 + .075 * k
            g.tube([(cx + sd * .10, cy + q, .080), (cx + sd * (.195 + .012 * k), cy + q * 1.5, .120), (cx + sd * (.250 + .015 * k), cy + q * 1.9, .010)], [.018, .015, .008], red, 8)
        ex, ez = cx + sd * (.205 if sd < 0 else .235), .315 if sd < 0 else .185    # one claw is up, the other one keeps the page
        g.tube([(cx + sd * .11, cy - .05, .115), (cx + sd * .20, cy - .08, .155), (ex, cy - .09, ez - .02)], [.021, .021, .025], red, 10)
        g.ball(ex, cy - .09, ez + .015, .058, red, 14, rz=.052)
        for f in (-1, 1):
            g.tube([(ex + f * .024, cy - .09, ez + .04), (ex + f * .056, cy - .095, ez + .090), (ex + f * .016, cy - .10, ez + .145)], [.028, .024, .007], red, 10)
    s = (x + .20, y - .60)                                                      # a shell
    for k in range(7):
        t = -.96 + .32 * k
        g.tube([(s[0], s[1], .015), (s[0] + .090 * math.sin(t), s[1] - .02, .025 + .085 * math.cos(t))], [.010, .023], flat(('#ffe4d0', '#ffc4ac')[k % 2], .4), 6)
    g.build()
    key(x, y, .2, 18, '#ffe2cc', .8)


def card_round(K, i):
    """a horse of the carousel waits for its fourth leg. The leg waits here"""
    lying(K, thing_pier_slip(), (16, -1.0), (2.6, 7.8), lambda u, v: .012 + .14 * max(0., .35 - u) ** 1.2, '#a890c8', dx=-3, dy=1)
    x, y, g = X(K.u) + .06, D(K.y) + .14, G('leg')
    cream, horn, dark = paint('#fbf0da', .3, .2, .1, under='#c89a68'), flat('#6a4034', .3, .6), flat('#8a5a3c', .8)
    n = 22
    ring = lambda q, r, z: [(x + q + r * 1.12 * math.cos(t * 2 * math.pi / n), y + r * math.sin(t * 2 * math.pi / n), z) for t in range(n)]
    lay = [ring(-.045, .138, .022), ring(-.045, .140, .05), ring(-.005, .088, .20)]
    for a, b, m in ((0, 1, metal('#c8ccd8', .3, .1, .1)), (1, 2, horn)):
        for k in range(n):
            g.poly([lay[a][k], lay[a][(k + 1) % n], lay[b][(k + 1) % n], lay[b][k]], m, True)
    g.lathe([(.090, 0), (.100, .014), (.092, .034), (.070, .040)], x - .003, y, .195, brass(), 20)
    g.tube([(x, y, .22), (x + .050, y, .33), (x + .062, y, .37)], [.064, .056, .068], cream, 14)
    g.ball(x + .062, y, .385, .078, cream, 14)
    for k in range(5):                                                          # the hair behind it, carved by somebody with patience
        g.tube([(x + .10, y - .05 + .025 * k, .41 - .02 * k), (x + .165, y - .06 + .025 * k, .33 - .02 * k), (x + .175, y - .06 + .025 * k, .22 - .012 * k)], [.034, .028, .008], dark, 7)
    g.tube([(x + .062, y, .40), (x + .040, y, .58), (x + .010, y, .76)], [.054, .044, .058], cream, 14)      # up to the knee ..
    g.ball(x + .004, y, .785, .080, cream, 14)
    g.tube([(x + .004, y, .79), (x + .09, y, .90), (x + .20, y, 1.00)], [.068, .080, .110], cream, 16)       # .. and back to where the horse would be
    g.lathe([(.054, 0), (.066, .012), (.066, .062), (.054, .075)], x + .046, y, .50, flat('#e2362e', .5), 16)
    g.ball(x + .044, y - .070, .538, .021, brass(), 8)
    end, ax = Vector((x + .205, y, 1.005)), Vector((.115, 0, .10)).normalized()
    g.tube([tuple(end), tuple(end + ax * .035)], .104, wood('#f0cc98', grime=.05), 16)                       # fresh wood where it will be joined on
    g.tube([tuple(end + ax * .03), tuple(end + ax * .13)], .030, wood('#c89a5a', grime=.05), 10)
    g.box(x - .22, x - .09, y - .10, y - .092, .62, .74, flat('#fff6dc', .8))
    g.tube([(x - .12, y - .095, .73), (x - .03, y - .07, .775)], .007, dark, 4)
    g.build()
    words_('4', x - .155, .680, .085, '#a02c24', y - .104)
    key(x, y, .5, 20, '#ffe0bc', .8)


def words_(t, x, z, h, c, y, font=SLAB, rot=0., w=None):
    text(t, x, z, h, flat(c, .7), font, y, .002, .0, width=w, rot=rot, name='text sharp noink')


def card_up(K, i):
    """in the slot of the mailbox that stands at y 223; a lady has been here before him"""
    x, y, z = X(K.u), D(223) + .02, .745
    leaf_(thing_pier_slip(), lambda u, v: (x - .02 + (u - .5) * .36 + .06 * v, y - .05 - .24 * (1 - v) ** .9 - .02 * math.sin(u * 3), z - .30 * (1 - v) ** 1.25 + .035 * u), 14, 14, '#a890c8')
    g, wool = G('wool'), cloth('#a03a78')
    way = [(x + .15, y - .02, z), (x + .19, y - .13, z - .04), (x + .17, y - .15, .52), (x + .20, y - .14, .32), (x + .15, y - .20, .14), (x + .19, y - .30, .09)]
    g.tube(way, .013, wool, 6)
    c = (x + .20, y - .32, .085)
    g.ball(*c, .082, wool, 14)
    for k in range(9):
        t, q = k * .7, .0
        ax = Vector((math.cos(t), math.sin(t) * .4, math.sin(t * 1.3))).normalized()
        a = ax.cross(Vector((.3, 1, .2))).normalized()
        b = ax.cross(a)
        g.tube([tuple(Vector(c) + (a * math.cos(m * .4488) + b * math.sin(m * .4488)) * .084) for m in range(15)], .0085, cloth(('#c0508e', '#8a2c66', '#b0447f')[k % 3]), 4)
    for sd in (-1, 1):                                                          # two needles, not hers to lose
        g.tube([(c[0] - sd * .03, c[1] - .02, c[2] - .02), (c[0] + sd * .10, c[1] - .02, c[2] + .17)], .0085, flat('#e8ecf6', .3, .6, .4), 5)
        g.ball(c[0] + sd * .10, c[1] - .02, c[2] + .175, .016, flat('#f4b83c', .4), 8)
    g.build()
    key(x, y, .5, 12, '#fff4e8', .8)


def card_wet(K, i):
    """face up in a puddle of appointed water"""
    x, y, g = X(K.u), D(K.y), G('puddle flat')
    R = lambda t: .50 + .06 * math.sin(3 * t + .6) + .045 * math.sin(5 * t + 2)
    N = 48
    g.poly([(x + R(k * 2 * math.pi / N) * math.cos(k * 2 * math.pi / N), y + .86 * R(k * 2 * math.pi / N) * math.sin(k * 2 * math.pi / N), .003) for k in range(N)], flat('#6f97dc', .10, .8))
    g.build()
    r = G('ripples noink')
    for q, a0, a1, w in ((.40, .2, 3.6, .014), (.40, 4.2, 5.9, .012), (.47, 2.6, 5.2, .012), (.45, 5.6, 7.6, .011)):
        r.tube([(x + q * math.cos(a0 + (a1 - a0) * k / 24), y + q * .86 * math.sin(a0 + (a1 - a0) * k / 24), .008) for k in range(25)], w, flat('#d8e8ff', .3), 4)
    for a, b in ((.52, .30), (-.56, -.10), (.44, -.42)):
        r.ball(x + a, y + b, .012, .022, flat('#d8e8ff', .1, .8), 8, rz=.014)
    r.build()
    lying(K, thing_pier_slip('wet'), (14.0, 1.6), (-3.0, 5.6), lambda u, v: .02 + .16 * max(0., abs(u - .5) - .28) ** 1.3 + .10 * max(0., v - .6), '#a890c8', dy=-.2)
    key(x, y, .2, 10, '#f0f4ff', .8)


def card_soup(K, i):
    """DO NOT ORDER THE OLIVE. Somebody has"""
    lying(K, thing_pier_slip('soup'), (15.5, 1.0), (-2.4, 7.4), lambda u, v: .012 + .12 * max(0., .3 - u) ** 1.2, '#a890c8', dx=-3)
    x, y, g = X(K.u) + .14, D(K.y) + .16, G('bowl')
    china, blue = flat('#fbf7f0', .15, .6), flat('#3a5aa8', .2)
    g.lathe([(0, .0), (.085, .0), (.090, .018), (.150, .062), (.186, .125), (.192, .138), (.182, .138), (.140, .075), (0, .05)], x, y, .025, china, 28)
    g.lathe([(.1845, .0), (.1905, .014)], x, y, .137, blue, 28)
    g.lathe([(0, .0), (.172, .001)], x, y, .130, flat('#9aa83c', .2, .6), 26)
    for a, b, q in ((-.07, -.04, .018), (.05, .06, .014), (-.02, .08, .012)):
        g.ball(x + a, y + b * 1.6, .133, q, flat('#d8e08a', .3), 7, rz=.006)
    g.ball(x + .035, y - .10, .165, .046, flat('#6f9a34', .15, .8), 14)
    g.ball(x + .035, y - .145, .172, .017, flat('#e0342c', .3), 8)
    g.tube([(x - .15, y - .13, .175), (x + .17, y - .07, .168)], .0085, wood('#e8c890', grime=.1), 5)      # the stick lies across the rim: nobody wanted to touch it
    g.tube([(x + .12, y + .04, .16), (x + .25, y + .10, .265), (x + .31, y + .12, .30)], [.012, .012, .018], chrome(), 7)
    g.build()
    key(x, y, .3, 12, '#fff4e4', .8)


def card_hand(K, i):
    x, y, z = X(K.u), D(K.y), 1.
    leaf_(thing_pier_slip(), lambda u, v: (x + (u - .5) * .40 - (v - .5) * .05, y - .03 * math.sin(3 * u), z + (v - .5) * .285 + (u - .5) * .07), 8, 8, '#a890c8')
    key(x, y, z, 8, '#fff0dc', .5)


# ================================================================================================ Same Time Tuesday
@mats.cached
def lemon_():
    """ice that is yellow in every light"""
    s = mats.Sh('lemon')
    c = s.mix(s.noise(s.uv(), 60., 3), lin('#ffd21a'), lin('#fff27a'))
    return s.pbr(c, .35, spec=.6, emit=c, estr=.16)


def treat_lemon(K, i):
    x, y, z = X(K.u), D(K.y), 1.
    g, r, n = G('cup'), random.Random(3), 14
    A, B = flat('#fdfaf2', .6), flat('#3fa6c8', .6)
    r0, r1, z0, z1 = .080, .134, z - .15, z + .115
    sq = .82 if i == 4 else 1.                                                   # an empty cup has been squeezed once
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        P = lambda t, q, h: (x + q * math.cos(t) * sq, y + q * math.sin(t), h + (.02 * math.sin(2 * t) if i == 4 and h == z1 else 0.))
        g.poly([P(a, r0, z0), P(b, r0, z0), P(b, r1, z1), P(a, r1, z1)], A if k % 2 else B, True)
        g.poly([P(b, r0 * .9, z0), P(a, r0 * .9, z0), P(a, r1 * .95, z1), P(b, r1 * .95, z1)], flat('#e8eef4', .6), True)
    g.tube([(x + r1 * math.cos(k * .3927) * sq, y + r1 * math.sin(k * .3927), z1 + (.02 * math.sin(2 * k * .3927) if i == 4 else 0.)) for k in range(17)], .011, A, 6)
    ice, R = lemon_(), (.156, .146, .124, .094, 0.)[i]
    if R:
        cz = z1 + (.045, .030, .012, -.004)[i]
        bites = ((), ((.85, .5),), ((.85, .5), (-.7, .75)), ((.8, .6), (-.7, .75), (.1, 1.)))[i]

        def fn(u, v):
            t, p = 2 * math.pi * u, math.pi * (v - .5)
            e = (math.cos(p) * math.cos(t), math.cos(p) * math.sin(t), math.sin(p))
            q = R * (1 + .045 * math.sin(9 * t + 5 * p) * math.cos(p) + .030 * math.sin(23 * t) * math.sin(17 * p) * math.cos(p))
            for a, b in bites:
                l = math.hypot(a, b)
                q *= 1 - .42 * math.exp(-(1 - (e[0] * a + e[2] * b - .3 * e[1]) / l) / .13)
            return x + q * e[0], y + q * e[1], cz + q * e[2] * 1.06
        g.sheet(fn, 40, 22, ice)
        if i == 0:                                                              # a curl on top: she likes his hat, says the keeper
            g.tube([(x - .06, y - .02, cz + .13), (x + .03, y - .03, cz + .17), (x + .05, y - .02, cz + .215), (x + .015, y - .02, cz + .235)], [.052, .045, .028, .008], ice, 9)
        for k in range(16 - 3 * i):
            t, p = r.uniform(0, 6.3), r.uniform(.2, 1.3)
            g.ball(x + R * .98 * math.cos(p) * math.cos(t), y - abs(R * .98 * math.cos(p) * math.sin(t)), cz + R * math.sin(p), .012, flat('#ffffff', .2), 5)
    else:
        g.lathe([(0, 0), (.112, .001)], x, y, z1 - .05, flat('#f6e27a', .2), 16)
    if i < 3:                                                                   # a slice, on the rim
        c = (x - .135, y - .06, z1 + .035)
        g.lathe([(0, -.014), (.070, -.014), (.070, 0)], *c, flat('#fff6a8', .4), 20, 'y')
        g.ring(c[0], c[1], c[2], .060, .076, c[1] - .020, c[1] + .004, flat('#f6c81c', .4), 20)
        for k in range(6):
            t = k * math.pi / 3 + .3
            g.tube([(c[0] + .012 * math.cos(t), c[1] - .018, c[2] + .012 * math.sin(t)), (c[0] + .056 * math.cos(t), c[1] - .018, c[2] + .056 * math.sin(t))], .0045, flat('#ffffff', .5), 4)
    s = (x + .075, y - .03, z1 + (.02 if i < 4 else -.03))
    g.tube([s, (s[0] + .10, s[1] - .02, s[2] + .20)], .013, wood('#e6bf84', grime=.05), 6)
    g.ball(s[0] + .107, s[1] - .02, s[2] + .215, .026, wood('#e6bf84', grime=.05), 8, rz=.034, ry=.012)
    g.build()
    key(x, y, z, 10, '#fff0dc', .5)


@mats.cached
def icing():
    s = mats.Sh('icing')
    return s.pbr(lin('#fffdf6'), .3, spec=.5, emit=lin('#fff4e4'), estr=.30)


def treat_waffle(K, i):
    x, y, z = X(K.u), D(K.y), 1.16
    g, c = G('waffle'), .046
    pit, rim = flat('#c8842e', .6), flat('#ffc85a', .5)
    head = lambda a, b: a * a + (b - .05) ** 2 < .178 ** 2 or (abs(a) - .098) ** 2 + (b + .085) ** 2 < .108 ** 2
    bites = ((), ((.20, .16, .125),), ((.20, .16, .125), (.03, .24, .135)), ((.20, .16, .125), (.03, .24, .135), (-.17, .16, .150), (.20, -.02, .105), (-.04, .10, .10)))[min(i, 3)]
    left = lambda a, b: i < 4 and head(a, b) and not any(math.hypot(a - p, b - q) < r for p, q, r in bites)
    n, cells = 6, set()
    for p in range(-n, n + 1):
        for q in range(-n, n + 1):
            if left(p * c, q * c):
                cells.add((p, q))
    up, across, e = set(), set(), c / 2
    for p, q in cells:
        a, b = x + p * c, z + q * c
        g.poly([(a - e, y - .016, b - e), (a + e, y - .016, b - e), (a + e, y - .016, b + e), (a - e, y - .016, b + e)], pit)
        up |= {(p, q), (p + 1, q)}
        across |= {(p, q), (p, q + 1)}
    for p, q in up:                                                             # ridges: upright ones, then lying ones a hair lower
        a, b = x + p * c - e, z + q * c
        g.box(a - .0085, a + .0085, y - .048, y + .028, b - e + .001, b + e - .001, rim)
    for p, q in across:
        a, b = x + p * c, z + q * c - e
        g.box(a - e + .001, a + e - .001, y - .043, y + .024, b - .0085, b + .0085, rim)
    f = G('face')
    for sd in (-1, 1):
        a, b = sd * .072, .085
        if left(a, b):
            f.ball(x + a, y - .060, z + b, .029, flat('#2c2a58', .25, .7), 12)
            f.ball(x + a - .009, y - .086, z + b + .010, .008, flat('#ffffff', .1), 6)
        f.tube([(x + sd * .070, y - .110, z - .115), (x + sd * .086, y - .135, z - .20), (x + sd * .070, y - .140, z - .295)], [.040, .036, .012], icing(), 12)      # these were extra
    if left(0, .02):
        f.ball(x, y - .062, z + .015, .034, flat('#5a2a1c', .25, .6), 12, rz=.024)
    if i < 3:                                                                   # syrup, on its way to his sleeve
        f.tube([(x - .10, y - .058, z + .15), (x - .125, y - .060, z + .06), (x - .118, y - .062, z - .01)], [.026, .020, .023], flat('#a04a10', .08, .9), 8)
    for a, b in (((-.03, -.12), (.02, -.14), (.11, -.155)) if i >= 2 else ()):
        f.ball(x + a, y - .10, z + b - .01, .012, rim, 6)
    f.build()
    if g.f:
        g.build()
    p = G('napkin')
    p.sheet(lambda u, v: (x + (u - .5) * (.12 + .32 * v), y + .035 - .11 * (1 - (2 * u - 1) ** 2) * (1 - v), z - .335 + .25 * v + .05 * v * abs(2 * u - 1)), 14, 6, cloth('#ffffff', '#e0463c', .028))
    p.build()
    key(x, y, 1., 10, '#fff0dc', .5)


def phone_lines(K, i):
    """a switchboard for a shop with one owner. Six buttons in front: at x -7 .. 7 in steps of 2.8, 3.8 above the foot"""
    x, y, w = X(K.u), D(K.y), .37
    g, iv, dk = G('phone'), flat('#f0e2c0', .4, .5), flat('#3a2a30', .5)
    at = lambda q: .091 + .514 * (q - .02)                                      # height of the sloping top, q metres behind its front
    g.prism([(y, .0), (y + .44, .0), (y + .44, .235), (y + .30, .235), (y + .02, at(.02)), (y, .06)], x - w, x + w, iv)
    g.box(x - w - .008, x + w + .008, y - .006, y + .44, .0, .020, dk)
    g.poly([(x - .02, y + .095, at(.095) + .006), (x + .33, y + .095, at(.095) + .006), (x + .33, y + .285, at(.285) + .006), (x - .02, y + .285, at(.285) + .006)], dk)
    for a in range(3):
        for b in range(3):
            q = .115 + .058 * b
            g.box(x + .015 + a * .102, x + .090 + a * .102, y + q, y + q + .036, at(q), at(q) + .030, flat('#fffaf0', .4))
    note = lambda a, b, q0, q1, o, m: g.poly([(x + a, y + q0, at(q0) + o), (x + b, y + q0, at(q0) + o), (x + b, y + q1, at(q1) + o), (x + a, y + q1, at(q1) + o)], m)
    note(-.31, -.08, .095, .280, .008, flat('#ffe25a', .7))                      # who must never be put on hold
    for k in range(3):
        note(-.285, -.11 - .05 * (k % 2), .125 + .055 * k, .140 + .055 * k, .013, flat('#5a3a7a', .8))
    for k in range(6):
        a = x + (-7 + 2.8 * k) / 28
        g.box(a - .041, a + .041, y + .018, y + .072, at(.03), at(.03) + .032, flat('#6a3020', .2, .7))
    red = flat('#e0483a', .25, .7)                                              # the receiver, where everybody expects it
    hy, hz = y + .36, .235
    g.tube([(x - .33, hy, hz + .075), (x - .25, hy, hz + .118), (x + .25, hy, hz + .118), (x + .33, hy, hz + .075)], [.050, .046, .046, .050], red, 14)
    for sd in (-1, 1):
        g.lathe([(.068, 0), (.080, .015), (.078, .050), (.050, .085), (0, .090)], x + sd * .295, hy - .015, hz + .004, red, 18)
    g.tube([(x - .40 - .030 * math.sin(k * 1.35), hy - .02 - .012 * k, .19 - .0068 * k + .022 * math.cos(k * 1.35)) for k in range(27)], .013, red, 5)
    g.build()
    key(x, y, .2, 14, '#ffe0b4', .7)


def rose_jacket(K, i):
    """over an arm that comes from the left: the back of it hangs in front"""
    x, y, z = X(K.u), D(K.y), 1.
    rose, dark, cream, lin_ = satin('#f06a90'), satin('#c23e68'), cloth('#fff0dc'), satin('#f4d0b0')
    back = G('jacket lining')
    back.sheet(lambda u, v: (x + .03 + (u - .5) * (.50 + .06 * v), y + .10 + .02 * math.sin(u * 9), z + .085 - (.70 + .02 * math.sin(u * 6)) * v), 14, 10, lin_)
    back.build()
    t = G('tissue')                                                             # nineteen years in paper
    for a, b, s, q in ((.17, .10, .17, .5), (-.23, -.50, .15, -.4), (.16, -.60, .16, .2)):
        t.sheet(lambda u, v: (x + a + (u - .5) * s * 1.3 + .03 * v * q, y + .04 + .03 * math.sin(u * 9 + v * 7), z + b + (v - .45) * s + .025 * math.sin(u * 13 + 2 * q)), 7, 6, flat('#fdfcff', .9))
    t.build()
    g = G('jacket')
    fold = lambda u, v: .040 * math.sin(u * 14 + .8 * math.sin(v * 3)) * (.25 + .75 * v) + .015 * math.sin(u * 31 + v * 4) * v

    def body(u, v):                                                             # up from behind, over the arm, down in front
        s, w = v * .82, .50 + .07 * v
        if s < .12:
            a = s / .12 * math.pi / 2
            return x + (u - .5) * w, y + .075 - .075 * math.sin(a) - .035 * math.sin(a), z + .035 + .075 * math.sin(a)
        q = s - .12
        return x + (u - .5) * w + .012 * math.sin(q * 8 + u * 3), y - .075 - fold(u, min(q / .5, 1.)), z + .105 - q
    g.sheet(body, 34, 26, rose)
    b = lambda u, q: (lambda p: (p[0], p[1] - .006, p[2]))(body(u, (q + .12) / .82))
    g.sheet(lambda u, v: b(u, .585 + .085 * v), 34, 3, dark)                    # the band at its hem
    for k in range(17):
        p, q = b(.03 + k * .0588, .590), b(.03 + k * .0588, .672)
        g.tube([p, q], .0085, cream, 4)
    for u in (.012, .988):                                                      # piping
        g.tube([b(u, .02 + .03 * k) for k in range(20)], .013, cream, 6)
    # one sleeve in front, with its knitted cuff
    way = [(-.12, .09, .0), (-.17, .0, -.05), (-.20, -.16, -.075), (-.17, -.34, -.085), (-.19, -.46, -.08)]
    g.tube([(x + a, y - .10 + c, z + q) for a, q, c in way], [.060, .080, .082, .070, .056], rose, 14)
    g.tube([(x - .19, y - .18, z - .45), (x - .193, y - .18, z - .535)], [.058, .050], cream, 12)
    g.tube([(x - .19, y - .18, z - .485), (x - .191, y - .18, z - .505)], .060, dark, 12)
    g.build()
    s = G('star sharp')                                                               # sewn on the back: every singer of the pier had one
    c, qc = b(.60, .33), y - .155
    s.slab([(c[0] + (.135 if k % 2 == 0 else .057) * math.sin(-k * math.pi / 5 + .15), c[2] + (.135 if k % 2 == 0 else .057) * math.cos(-k * math.pi / 5 + .15)) for k in range(10)], qc - .012, qc + .02, flat('#ffe9a8', .7))
    s.tube([(c[0] - .15, qc, c[2] - .165), (c[0] - .02, qc - .01, c[2] - .185), (c[0] + .16, qc, c[2] - .150)], [.010, .016, .008], flat('#ffe9a8', .7), 6)
    s.build()
    l = G('lavender')                                                           # what the moths thought of it
    l.tube([(x + .20, y - .14, z + .10), (x + .235, y - .19, z + .02), (x + .23, y - .20, z - .05)], .010, cream, 5)
    l.ball(x + .23, y - .21, z - .115, .058, cloth('#a488dc'), 12, rz=.066, ry=.045)
    l.lathe([(.022, 0), (.026, .015), (.052, .045)], x + .23, y - .21, z - .062, cloth('#c4b0f0'), 10)
    l.build()
    key(x, y, z, 62, '#ffeedd', .9)
    key(x, y, z, 26, '#e0c8ff', .7, 1.4, -2.0, .6)


@art2d.cached
def thing_pier_music(side, title=False):
    w, h = 300, 390
    im = Image.new('RGB', (w, h), '#fffaec')
    d, r = ImageDraw.Draw(im), random.Random(11 + side)
    y = 34
    if title:
        mid(d, 'WALK ME WEST', LIME, 46, w / 2, 16, '#7a2430', 270)
        y = 88
    while y < h - 80:
        for k in range(5):
            d.line((18, y + 13 * k, w - 18, y + 13 * k), '#c4b2a4', 3)
        x, up = 44, []
        while x < w - 40:
            q = y + 52 - 6.5 * r.randint(0, 7)
            d.ellipse((x - 14, q - 10, x + 14, q + 10), '#2a1e34')
            d.line((x + 11, q, x + 11, q - 46), '#2a1e34', 6)
            up.append((x + 11, q - 46))
            x += r.choice((44, 44, 62))
        for a, b in zip(up[::2], up[1::2]):
            d.line((a, b), '#2a1e34', 12)
        y += 102
    d.text((w - 92, h - 56), 'V.S.' if side else '', '#d02a2a', font=art2d.font(MARK, 40))
    return rough_paper(im, 6, side)


def waltz_page(K, i):
    x, y, z, w, h = X(K.u), D(K.y), 1., .33, .43
    g = G('desk')
    b = brass()
    p, f = z - h / 2 - .02, z - 1.52                                            # a stand of brass: the organ knows its twelve tunes and never needed one
    g.tube([(x, y + .06, p), (x, y + .06, f + .10)], .017, b, 10)
    g.lathe([(.030, 0), (.034, .02), (.034, .07), (.024, .09)], x, y + .06, z - .95, b, 12)
    g.box(x + .03, x + .085, y + .045, y + .060, z - .925, z - .895, b)         # its wing nut
    for a in (-2.6, -.55, 1.4):
        g.tube([(x, y + .06, f + .16), (x + .11 * math.cos(a), y + .06 + .11 * math.sin(a), f + .10), (x + .24 * math.cos(a), y + .06 + .24 * math.sin(a), f + .012)], [.017, .015, .012], b, 8)
        g.ball(x + .24 * math.cos(a), y + .06 + .24 * math.sin(a), f + .02, .024, flat('#3a2430', .5), 8)
    g.tube([(x + .10, y - .035, z - h / 2 + .002), (x + .27, y - .035, z - h / 2 + .004)], .011, flat('#e8a020', .5), 6)       # a pencil, for whoever changes his mind
    g.tube([(x + .27, y - .035, z - h / 2 + .004), (x + .295, y - .035, z - h / 2 + .004)], .011, flat('#e07a8a', .6), 6)
    g.box(x - w - .03, x + w + .03, y - .03, y + .05, z - h / 2 - .035, z - h / 2 - .010, b)
    for sd in (-1, 1):
        g.tube([(x + sd * .22, y + .03, z - h / 2 - .02), (x + sd * .13, y + .05, z), (x + sd * .18, y + .05, z + h / 2 + .03), (x + sd * .05, y + .05, z + h / 2 + .06)], .011, b, 6)
        g.lathe([(.016, 0), (.020, .02), (0, .035)], x + sd * (w + .01), y - .01, z - h / 2 - .012, b, 8)
    g.build()
    page = lambda sd, dz=0.: (lambda u, v: (x + sd * w * (u if sd > 0 else 1 - u), y - .012 - .05 * math.sin(math.pi * min(1., 1.2 * (u if sd > 0 else 1 - u))) + dz, z - h / 2 + h * v + .012 * (u if sd > 0 else 1 - u)))
    leaf_(thing_pier_music(0, True), page(-1), 12, 6, '#fff0d4', glow=.30)
    leaf_(thing_pier_music(1), page(1), 12, 6, '#fff0d4', glow=.30)
    if i:                                                                       # the leaf on its way over, seen on both sides
        t = (.62, 1.45, 2.45)[i - 1]

        def fn(u, v):
            q = u * w
            a = t + (.50 if i < 3 else -.35) * (u - .5) * (1.2 - .5 * v)
            return x + q * math.cos(a), y - .03 - q * math.sin(a), z - h / 2 + h * v + .05 * u * math.sin(t)
        leaf_(thing_pier_music(1), fn, 14, 6, '#fff2d8', glow=.30)
    key(x, y, z, 22, '#fff0dc', .6)


def _keys(g, a0, a1, z, y0, y1, n, white='#fff2d8', black='#2a2230'):
    """a row of keys: a0 .. a1 from the case to the player, n white ones side by side; the black ones come in twos and threes"""
    w = (y1 - y0) / n
    for k in range(n):
        g.box(a0, a1 - .004 * (k % 3 == 1), y0 + w * k + .003, y0 + w * (k + 1) - .003, z - .035, z, flat(white if k % 5 else '#f2e0bc', .35))
    for k in range(1, n):
        if k % 7 not in (0, 3):
            y = y0 + w * k
            g.box(a0, a0 + (a1 - a0) * .62, y - w * .27, y + w * .27, z, z + .026, flat(black, .3))


def _case(g, back, front, bed, top, half, wall, m, desk=.86):
    """a cheek on either side: the shape of an upright seen from its end"""
    p = [(back, 0), (front, 0), (front, .50), (bed - .07, .55), (bed, .61), (bed, .785), (bed - .05, .825), (front + .09, desk - .02), (front + .03, desk + .06), (front, top), (back, top)]
    for s in (-1, 1):
        a, b = sorted((s * half, s * (half - wall)))
        g.slab(p, a, b, m)


def walter_piano(K, i):
    """Rosie's own upright, a quarter turned towards us. 0: the lid is up, the waltz lies on the desk. 1: closed again, until Tuesday"""
    half, back, front, bed, top = .60, -.40, .03, .40, 1.20
    dark, warm, gold = wood('#7a3a22', .35, .32, .4, along='z'), wood('#a4552c', .3, .30, .35, along='z'), brass()
    with moved(T(X(K.u), D(K.y)) @ turn(math.radians(-25))):
        g = G('piano')
        _case(g, back, front, bed, top, half, .055, dark)
        g.box(back - .02, back + .04, -half + .05, half - .05, .05, top, dark)
        g.box(front - .05, front - .02, -half + .05, half - .05, .10, .56, warm)                    # below the keys
        g.box(front - .02, front - .006, -half + .16, half - .16, .18, .48, dark)
        g.box(back - .03, bed + .02, -half - .025, half + .025, 0, .085, dark)                      # the plinth
        for s in (-1, 1):                                                                          # turned legs in front, castors of brass
            g.lathe([(.040, 0), (.062, .03), (.036, .08), (.050, .16), (.058, .28), (.040, .38), (.062, .43), (.062, .47)], bed - .06, s * (half - .045), .085, warm, 14)
            g.ball(bed - .05, s * (half - .045), .028, .034, gold, 10)
        for s, r in ((-.09, .0), (.09, .035)):                                                      # the left pedal has been down since 1969
            g.tube([(front - .02, s, .115), (front + .13, s, .105 - r), (front + .22, s, .100 - r)], [.020, .024, .034], gold, 8)
        g.box(front - .03, bed, -half + .05, half - .05, .585, .655, warm)                           # the key bed and its rail
        g.box(bed - .035, bed + .004, -half + .055, half - .055, .60, .705, dark)
        g.build()
        g = G('keys sharp')
        if i == 0:
            _keys(g, front + .06, bed - .035, .735, -half + .13, half - .13, 17)
        for s in (-1, 1):
            g.box(front + .05, bed - .03, *sorted((s * (half - .055), s * (half - .13))), .655, .765, dark)
        g.build()
        g = G('front of it')
        if i:                                                                                      # the lid over the keys, and what stands on it
            g.sheet(lambda u, v: (front + .03 + .34 * u, (v - .5) * (2 * half - .12), .80 - .035 * u * u), 8, 2, warm)
            g.box(bed - .038, bed - .020, -half + .06, half - .06, .70, .77, warm)
        else:
            g.sheet(lambda u, v: (front + .035 + .025 * u, (v - .5) * (2 * half - .12), .80 + .20 * u), 3, 2, warm)
        g.box(front - .045, front - .02, -half + .05, half - .05, .82, top, dark)                   # above the keys: red silk behind a gilt lattice
        g.box(front - .02, front - .012, -half + .12, half - .12, .92, top - .06, cloth('#b8343a'))
        for k in range(9):
            q = -half + .12 + (2 * half - .24) * k / 8
            g.box(front - .014, front - .002, q - .009, q + .009, .92, top - .06, gold)
        for z in (.915, top - .062):
            g.box(front - .014, front + .002, -half + .11, half - .11, z, z + .016, gold)
        g.box(back - .045, front + .035, -half - .035, half + .035, top, top + .038, warm)           # the lid, with a lip
        g.box(back - .055, front + .05, -half - .045, half + .045, top + .038, top + .055, dark)
        g.build()
        g = G('near cheek')                                                                        # the panel on the side that everybody sees
        y = -half - .004
        for a, b, c, d in ((back + .06, front - .05, .17, .185), (back + .06, front - .05, 1.06, 1.075), (back + .06, back + .075, .17, 1.075), (front - .065, front - .05, .17, 1.075)):
            g.box(a, b, y - .008, y + .01, c, d, gold)
        g.box(back + .075, front - .065, y - .002, y + .01, .185, 1.06, warm)
        g.build()
        rose_(-.185, y - .012, .62, .115)
        g = G('on top')
        z = top + .055
        g.lathe([(.085, 0), (.085, .012), (.030, .03), (.018, .10), (.018, .20)], -.18, half - .16, z, gold, 16)     # a lamp with a green shade
        g.lathe([(.02, .0), (.115, -.085), (.118, -.10)], -.18, half - .16, z + .31, emit('#7fd6a0', 1.3, 1.1), 18)
        g.lathe([(.05, 0), (.062, .03), (.050, .10), (.034, .15), (.040, .165)], -.20, -half + .15, z, paint('#3f8fa8', .3, .1, .1), 14)          # one flower in a vase
        g.tube([(-.20, -half + .15, z + .14), (-.19, -half + .14, z + .26), (-.15, -half + .12, z + .34)], .008, flat('#5a8a4a'), 5)
        for k in range(9):
            a = k * 2 * math.pi / 9
            g.ball(-.15 + .042 * math.cos(a), -half + .11, z + .35 + .042 * math.sin(a), .024, flat('#fff6ec' if k % 2 else '#ffe4ea', .8), 6)
        g.ball(-.15, -half + .09, z + .35, .022, flat('#f0b020', .7), 6)
        for k, c in enumerate(('#c8443c', '#e8c060', '#3c6a9a', '#f0e2c8', '#7a3a68')):               # records without a home
            g.rbox(-.19 + .012 * (k % 2), .02 + .01 * k, z + .010 + .020 * k, .27, .27, .018, .12 * k - .2, cloth(c))
        g.build()
        if i == 0:                                                                                 # the desk and the waltz
            g = G('desk')
            g.box(front - .01, front + .075, -.30, .30, .885, .900, gold)
            g.build()
            for s, png in ((-1, thing_pier_music(0, True)), (1, thing_pier_music(1))):
                leaf_(png, lambda u, v, s=s: (front + .060 - .045 * v - .02 * math.sin(math.pi * u), (.27 * (u - 1) if s < 0 else .27 * u), .90 + .335 * v), 8, 5, '#fff0d4', glow=.34)
            for s in (-1, 1):                                                                      # two arms with a candle each: tonight they are lit
                g = G('candle')
                y = s * .42
                g.tube([(front, y, 1.02), (front + .08, y, .985), (front + .13, y, 1.02)], .011, gold, 7)
                g.lathe([(.034, 0), (.040, .012), (.018, .02)], front + .13, y, 1.02, gold, 10)
                g.lathe([(.015, 0), (.015, .085), (0, .088)], front + .13, y, 1.035, flat('#fff6e0', .6), 8)
                g.ball(front + .13, y, 1.150, .017, emit('#ffd890', 5., 4.), 8, rz=.036)
                g.build()
                light('POINT', (front + .15, y, 1.16), 5, '#ffb868', .06)
        light('POINT', (-.10, half - .16, z + .16), 6, '#ffe0a0', .08)
    key(X(K.u), D(K.y), .9, 50, '#ffe0c0', .9)


@art2d.cached
def thing_pier_rose(n=220):
    """a rose painted on wood by somebody who had one free afternoon"""
    im = Image.new('RGBA', (n, n * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(110, 430), (104, 330), (112, 230), (110, 150)], fill='#4c7a3a', width=9)
    for y, s in ((330, -1), (270, 1), (380, 1)):
        d.polygon([(110, y), (110 + s * 34, y - 34), (110 + s * 78, y - 30), (110 + s * 46, y + 2)], fill='#5f9446')
        d.line([(110, y), (110 + s * 70, y - 28)], fill='#3c6430', width=4)
    r = random.Random(3)
    for k, (q, c) in enumerate(((78, '#a8283c'), (66, '#c8344a'), (52, '#dc4a5c'), (38, '#ec6a74'), (22, '#f69a94'), (9, '#8a1c30'))):
        x, y = 110 + r.uniform(-5, 5), 96 + r.uniform(-4, 4)
        for a in range(5):
            b = a * 72 + k * 31
            u, v = x + q * .36 * math.cos(math.radians(b)), y + q * .36 * math.sin(math.radians(b))
            d.ellipse((u - q * .62, v - q * .62, u + q * .62, v + q * .62), fill=c)
    for a, b in ((40, 200), (176, 236), (60, 28), (170, 40)):
        d.ellipse((a - 7, b - 7, a + 7, b + 7), fill='#f0c860')
    return im


def rose_(x, y, z, w):
    leaf_(thing_pier_rose(), lambda u, v: (x + (u - .5) * w * 2, y, z + (v - .5) * w * 4), 2, 2, '#a4552c')


def walter_console(K, i):
    """the key desk of the NIGHTINGALE: two rows of keys, twelve stops, bulbs, and the left pedal sticks. 1: nineteen years under a dust sheet"""
    half, back, front, bed, top = .60, -.36, .03, .42, 1.12
    cream, red, blue, gold = paint('#f6e4c0', .35, .15, .2), paint('#c4323a', .3, .15, .2), paint('#2c5a86', .35, .15, .2), brass()
    if i:
        _asleep(K, half, back, front, bed, top, blue, gold)
        return _breath(K, gold)
    with moved(T(X(K.u), D(K.y)) @ turn(math.radians(-25))):
        g = G('console')
        _case(g, back, front, bed, top, half, .06, cream)
        g.box(back - .02, back + .04, -half + .05, half - .05, .05, top, cream)
        g.box(front - .05, front - .02, -half + .05, half - .05, .10, .56, red)
        for k in range(5):
            q = -half + .17 + (2 * half - .34) * k / 4
            g.box(front - .02, front - .008, q - .012, q + .012, .16, .52, gold)
        g.box(back - .04, bed + .02, -half - .03, half + .03, 0, .10, blue)
        g.box(back - .045, bed + .025, -half - .035, half + .035, .095, .115, gold)
        for s in (-1, 1):
            g.lathe([(.050, 0), (.066, .03), (.038, .07), (.046, .20), (.060, .32), (.040, .38), (.064, .43)], bed - .06, s * (half - .05), .115, gold, 14)
        for s, r in ((-.19, .05), (.19, .0)):                                                       # two treadles; the left one sticks
            g.sheet(lambda u, v, s=s, r=r: (front + .02 + .36 * u, s + (v - .5) * .27, .235 - r - .10 * u + r * .6 * u), 4, 3, flat('#4a3038', .8))
            g.box(front + .36, front + .385, s - .14, s + .14, .110 - r * .3, .150 - r * .3, gold)
        g.box(front - .03, bed, -half + .05, half - .05, .585, .660, red)
        g.box(bed - .03, bed + .006, -half + .055, half - .055, .60, .705, cream)
        g.build()
        g = G('keys sharp')
        _keys(g, front + .13, bed - .03, .735, -half + .14, half - .14, 17)                           # below: the tune
        _keys(g, front - .02, front + .155, .815, -half + .14, half - .14, 17, '#ffe2b0', '#a02c34')  # above: what the horses hear
        for s in (-1, 1):                                                                          # stops left and right of them
            a, b = sorted((s * (half - .055), s * (half - .14)))
            g.box(front - .02, bed - .02, a, b, .655, .775, cream)
            g.box(front - .02, front + .15, a, b, .775, .855, cream)
        g.build()
        g = G('stops')
        g.box(front - .045, front - .02, -half + .06, half - .06, .82, top, blue)
        g.box(front - .02, front - .012, -half + .08, half - .08, .875, .885, gold)
        for k in range(12):
            y, z = -half + .13 + (2 * half - .26) * (k % 6) / 5, .935 + .085 * (k // 6)
            g.tube([(front - .02, y, z), (front + (.055 if k not in (3, 8) else .025), y, z)], .010, gold, 6)
            g.ball(front + (.065 if k not in (3, 8) else .035), y, z, .029, flat(('#fff4dc', '#ffcf5a', '#ff7a6a')[(k + k // 6) % 3], .35), 10)
        g.box(back - .05, front + .05, -half - .04, half + .04, top, top + .045, red)
        g.box(back - .06, front + .06, -half - .05, half + .05, top + .045, top + .062, gold)
        for k in range(7):                                                                         # bulbs along its brow
            y = -half - .01 + (2 * half + .02) * k / 6
            g.lathe([(.022, 0), (.022, .02)], front + .035, y, top + .062, gold, 8)
            g.ball(front + .035, y, top + .103, .030, emit('#ffdf9a', 3.4, 2.6), 10)
        for k in range(4):
            a = back + .02 + (front - back - .06) * k / 3
            g.lathe([(.022, 0), (.022, .02)], a, -half - .03, top + .062, gold, 8)
            g.ball(a, -half - .03, top + .103, .030, emit('#ffdf9a', 3.4, 2.6), 10)
        g.build()
        g = G('near cheek')
        y = -half - .004
        for a, b, c, d in ((back + .05, front - .04, .20, .218), (back + .05, front - .04, 1.00, 1.018), (back + .05, back + .068, .20, 1.018), (front - .058, front - .04, .20, 1.018)):
            g.box(a, b, y - .010, y + .01, c, d, gold)
        g.box(back + .068, front - .058, y - .002, y + .01, .218, 1.00, blue)
        g.build()
        leaf_(thing_pier_bird(), lambda u, v: (-.165 + (u - .5) * .27, y - .012, .62 + (v - .5) * .60), 2, 2, '#2c5a86')
        light('POINT', (front + .20, 0, top + .16), 7, '#ffc880', .3)
    _breath(K, gold)


def _asleep(K, half, back, front, bed, top, blue, gold):
    """somebody put a sheet over it, and a card on the sheet, and has never sold it"""
    with moved(T(X(K.u), D(K.y)) @ turn(math.radians(-25))):
        g = G('feet of it')
        g.box(back - .04, bed + .02, -half - .03, half + .03, 0, .10, blue)
        g.box(back - .045, bed + .025, -half - .035, half + .035, .095, .115, gold)
        g.build()
        g = G('sheet')
        cl = cloth('#e9dcc6')
        lid, low = (back - .07, front + .07, half + .06), (back - .08, bed + .05, half + .075)      # where it bears, above and below

        def rim(q, b):                                                                             # once round a rectangle, against the clock from the back corner near us
            a0, a1, h = b
            way = [(a0, -h), (a1, -h), (a1, h), (a0, h), (a0, -h)]
            sides = [abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) for p0, p1 in zip(way, way[1:])]
            s = q * sum(sides)
            for (p0, p1), l in zip(zip(way, way[1:]), sides):
                if s <= l + 1e-9:
                    return p0[0] + (p1[0] - p0[0]) * s / l, p0[1] + (p1[1] - p0[1]) * s / l
                s -= l
            return way[-1]

        def fall(u, v):
            z = top + .10 - v * (top - .02 + .035 * math.sin(u * 44) + .03 * math.sin(u * 17 + 1))
            t = max(0., min(1., (top + .06 - z) / .34))
            t = t * t * (3 - 2 * t)
            (ax, ay), (bx, by) = rim(u, lid), rim(u, low)
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            cx, cy = (low[0] + low[1]) / 2, 0.
            f = v * v * (.030 * math.sin(u * 63 + 2 * math.sin(v * 3)) + .022 * math.sin(u * 101 + 4 * v))
            r = math.hypot(x - cx, y - cy) or 1.
            return x + (x - cx) / r * (f + .02 * v), y + (y - cy) / r * (f + .02 * v), z
        g.sheet(fall, 150, 26, cl)
        g.sheet(lambda u, v: (lid[0] + (lid[1] - lid[0]) * u, -lid[2] + 2 * lid[2] * v, top + .098 + .018 * math.sin(v * 38) * math.sin(math.pi * u)), 10, 40, cl)
        g.tube([(lid[0] + .02, -lid[2] - .01, top - .10)] + [(low[1] + .035, -low[2] + 2 * low[2] * k / 9, .60 + .02 * math.sin(k * 2.1)) for k in range(10)], .014, flat('#c8a264', .9), 6)     # a rope once round
        g.build()
        leaf_(thing_pier_asleep(), lambda u, v: (back + .02 + .43 * u, -low[2] - .075, .66 + .24 * v - .03 * u), 3, 2, '#e8dcc0', glow=.10)
        g = G('pegs')
        for q in (.06, .40):
            g.box(back + q - .010, back + q + .016, -low[2] - .095, -low[2] - .07, .86, .93, wood('#c89458'))
        g.build()


@art2d.cached
def thing_pier_asleep(w=300, h=168):
    im = Image.new('RGB', (w, h), '#fff3d4')
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, w - 6, h - 6), outline='#c4323a', width=7)
    mid(d, 'ASLEEP.', SLAB, 66, w / 2, 24, '#7a2430', 260)
    mid(d, 'SO DON\'T.  B.', MARK, 38, w / 2, 104, '#2c5a86', 250)
    return im


def _breath(K, gold):
    """its breath comes from the big one behind it"""
    h = G('hose')
    x, y = X(K.u), D(K.y)
    way = [(x - .34, y + .12, .60), (x - .56, y + .22, .58), (x - .74, y + .48, .40), (x - .80, y + .86, .22), (x - .80, y + 1.28, .20), (x - .76, y + 1.68, .27), (x - .72, y + 1.98, .40)]
    h.tube(way, .085, cloth('#6a4436'), 12)
    for (ax, ay, az), (bx, by, bz) in zip(way, way[1:]):
        for k in range(3):
            q = (k + .5) / 3
            c, e = Vector((ax, ay, az)).lerp(Vector((bx, by, bz)), q), (Vector((bx, by, bz)) - Vector((ax, ay, az))).normalized() * .014
            h.tube([tuple(c - e), tuple(c + e)], .098, gold, 12)
    h.lathe([(.11, 0), (.17, .01), (.17, .05), (.10, .06)], x - .72, y + 1.98, .40, gold, 18, 'y')
    h.build()
    key(x, y, .9, 46, '#ffe0c0', .9)


@art2d.cached
def thing_pier_bird(w=230, h=510):
    """the nightingale of the NIGHTINGALE, in gold leaf"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold, lit, dark = '#f0c050', '#ffe6a0', '#b07a28'
    d.arc((30, 250, 200, 480), 200, 20, fill=gold, width=10)
    for k in range(6):
        a = math.radians(205 + 26 * k)
        x, y = 115 + 85 * math.cos(a), 365 + 115 * math.sin(a)
        d.ellipse((x - 14, y - 9, x + 14, y + 9), fill=dark if k % 2 else gold)
    d.polygon([(40, 250), (120, 212), (96, 262)], fill=dark)                       # tail
    d.ellipse((66, 150, 176, 256), fill=gold)                                      # body
    d.ellipse((120, 96, 190, 166), fill=gold)                                      # head
    d.polygon([(182, 112), (222, 96), (186, 130)], fill=lit)                       # its open beak
    d.polygon([(184, 128), (214, 140), (178, 146)], fill=lit)
    d.ellipse((150, 116, 164, 130), fill='#2a2230')
    d.pieslice((60, 140, 150, 236), 20, 200, fill=dark)
    d.arc((70, 150, 146, 226), 30, 190, fill=lit, width=5)
    for x, y in ((60, 80), (112, 40), (196, 56)):                                  # three notes
        d.ellipse((x - 13, y - 9, x + 13, y + 9), fill=lit)
        d.line([(x + 11, y), (x + 11, y - 44)], fill=lit, width=6)
    return im


SMALL, SOFT = dict(ink_w=1.05, ink_a=.92), dict(ink_w=.85, ink_a=.88)
STREET, STEPS, FAIR = dict(room='oq_kettle'), dict(room='bw_steps'), dict(room='bw_midway@open')
# ================================================================================================ the Midway: who hides under a sheet
def _soap(x0, x1, y0, y1, top):
    """the box a barker stands on when he has something to say"""
    g, w = G('soap box'), wood('#c08a58', .5, .6, .6, along='x')
    n = 4
    h = top / n
    for k in range(n):
        g.box(x0, x1, y0, y0 + .03, k * h + .008, (k + 1) * h - .008, w)
        g.box(x0, x0 + .03, y0, y1, k * h + .008, (k + 1) * h - .008, w)
        g.box(x1 - .03, x1, y0, y1, k * h + .008, (k + 1) * h - .008, w)
    g.box(x0 + .03, x1 - .03, y0 + .03, y1, .02, top - .03, flat('#3a2230'))
    g.box(x0, x1, y0, y1, top - .03, top, wood('#d0a070', .5, .6, .4, along='x'))
    for a in (x0, x1 - .09):
        g.box(a, a + .09, y0 - .018, y0, 0, top, wood('#a8744a', .5, .6, .6, along='z'))
    for a in (x0 + .045, x1 - .045):
        for z in (.10, .30, .50):
            g.lathe([(0., -.004), (.012, 0.)], a, y0 - .018, z, flat('#6a5a68', .4), 8, 'y')
    g.build()


def _sewn_on(t, at, w, h, seed=0, nu=20, nv=6):
    """a name on the cloth: at(u, v) -> a point of the sheet, v upwards; it lies a finger before it"""
    f = fa.hand(((t, 1.),), int(w * 420), int(h * 420), '#fbf6ea', fa.NAVY, border='stitch', seed=seed, pad=.10)
    leaf_(f, at, nu, nv, back='#e8dce4', name='tag sharp', rough=.9)


def let_go(start, hold, boxes, nu=60, nv=40, frames=46, calm=2):
    """a sheet of cloth, let go: start(u, v) = its points before that, hold(point) = what stays where it is (somebody stands on it), boxes = (x0, x1, y0, y1, z0, z1) it
    falls on. Returns (nv + 1) rows of nu + 1 points as they lie in the end, a little smoothed"""
    sc, pts = bpy.context.scene, [tuple(start(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    me = bpy.data.meshes.new('falling')
    me.from_pydata(pts, [], [(k, k + 1, k + nu + 2, k + nu + 1) for j in range(nv) for k in range(j * (nu + 1), j * (nu + 1) + nu)])
    o = bpy.data.objects.new('falling', me)
    sc.collection.objects.link(o)
    o.vertex_groups.new(name='held').add([k for k, p in enumerate(pts) if hold(p)], 1., 'REPLACE')
    solid = []
    for x0, x1, y0, y1, z0, z1 in boxes:
        m = bpy.data.meshes.new('solid')
        m.from_pydata([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        q = bpy.data.objects.new('solid', m)
        sc.collection.objects.link(q)
        q.modifiers.new('hit', 'COLLISION')
        q.collision.thickness_outer, q.collision.cloth_friction = .012, 25.
        solid.append(q)
    c = o.modifiers.new('cloth', 'CLOTH')
    q, e = c.settings, c.collision_settings
    q.quality, q.mass, q.air_damping, q.shear_stiffness, q.bending_stiffness = 7, .22, 1.2, 6., 1.2
    q.tension_stiffness = q.compression_stiffness = 14.
    q.vertex_group_mass = 'held'
    e.collision_quality, e.distance_min, e.use_self_collision, e.self_distance_min = 4, .010, True, .010
    c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    P = np.array([tuple(v.co) for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]).reshape(nv + 1, nu + 1, 3)
    for q in solid + [o]:
        bpy.data.objects.remove(q)
    sc.frame_set(1)
    for _ in range(calm):
        Q = P.copy()
        Q[1:-1, 1:-1] = P[1:-1, 1:-1] * .5 + (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) * .125
        for j in (0, -1):
            Q[1:-1, j], Q[j, 1:-1] = P[1:-1, j] * .5 + (P[:-2, j] + P[2:, j]) * .25, P[j, 1:-1] * .5 + (P[j, :-2] + P[j, 2:]) * .25
        P = Q
    return P


def dust_sheet(K, i):
    """nine years ago it was sewn for the board behind it. The name is newer"""
    f, b, top = D(219.2), D(214.8), .683                                 # front and back of the soap box, its height
    if i < 2:
        man = [(859.5, 148.5, 6.6, 5., .36, 'ball'), (860, 152.4, 11.6, .7, .47), (859.5, 176, 9.6, 8, .42, 'ball'), (860.5, 209, 15.5, 8.5, .50)]
        if i == 0:                                                       # a straw hat, two shoulders and a box, under one sheet
            fa.sheet_over(K, 845.2, 902.8, [(845.2, 140.6), (873, 141.2), (902.8, 140.4)], man, [(('NOBODY',), 888.2, 187, .86)], d=-.10, back=.06, hem=.05, amp=.040, folds=7, sag=.05, seed=5)
            return
        # let go: the left end is down already, the right one still hangs by its peg
        fa.sheet_over(K, 843., 901.5, [(843., 186), (858, 180), (874, 176), (890, 160), (901.5, 143)], man[2:], (), d=-.16, back=-.02, hem=.02, amp=.115, folds=8, sag=.14, seed=8, pegs=False)
        g = G('pegs')
        for u, y, r in ((851, 164, .9), (871, 156, -1.2)):
            fa._peg(g, X(u), -.62, Z(y, -.62), r, 1.5)
        g.build()
        return
    x0, x1 = X(845.5), X(875.5)
    _soap(x0, x1, f, b, top)
    n = lambda *a: noise.noise(Vector(a))

    def start(u, v):                                                     # flat over the box, v = 0 at the back; at the left it leaves a corner of the box free
        l = x0 - .06 + .42 * v ** 1.6
        x, y = l + (x1 + 1.02 - l) * u, b - .01 - 1.24 * v
        return x, y, top + .016 + .012 * n(x * 2.2, y * 2.2, 3.) + .02 * n(x * 5., y * 5., 7.)
    P = let_go(start, lambda p: X(852) < p[0] < X(868) and f + .10 < p[1] < b - .10,
               [(X(800), X(960), -4., 2., -.3, 0.), (x0, x1, f, b, -.05, top), (X(847), X(901), -.03, .3, -.1, 2.6)])
    nv, nu = P.shape[0] - 1, P.shape[1] - 1

    def lies(u, v):
        x, y = u * nu, v * nv
        i_, j = min(int(x), nu - 1), min(int(y), nv - 1)
        a, c = x - i_, y - j
        return (P[j, i_] * (1 - a) + P[j, i_ + 1] * a) * (1 - c) + (P[j + 1, i_] * (1 - a) + P[j + 1, i_ + 1] * a) * c
    g = G('dust sheet')
    g.sheet(lambda u, v: tuple(lies(u, 1 - v)), nu * 2, nv * 2, fa.linen())
    g.build()
    _sewn_on('NOBODY', lambda u, v: tuple(lies(.135 + .30 * u, .74 - .19 * v) + np.array((0., -.022, .004))), .62, .23, 3, 24, 10)
    for u, y, r in ((896., 219.6, .4), (840.8, 217.5, -1.1)):                # two pegs of nine have lost their hold
        g = G('pegs')
        fa._peg(g, X(u), D(y), .03, r, 1.4)
        g.build()


THINGS = dict(
    order=dict(STREET, look=SOFT, fn=order, u=700, y=215, cell=(-15, 15, -45, -9), frames=6, den=6),
    order_lies=dict(STREET, look=SOFT, fn=order_lies, u=366, y=288, cell=(-14, 14, -13, 9), den=6),
    fence_board=dict(STREET, fn=fence_board, u=75.5, y=218.33, cell=(-10, 10, -56, 6), frames=3),
    crew_ladder=dict(STEPS, fn=crew_ladder, u=896, y=219, cell=(-15, 15, -88, 6), frames=4),
    antenna=dict(FAIR, look=SOFT, fn=antenna, u=660, y=282, cell=(-84, 84, -78, 8), frames=7),
    antenna_up=dict(room='bw_wheel', look=SOFT, fn=antenna_up, u=1500, y=219, cell=(-24, 26, -108, 16)),
    clipboard=dict(STEPS, look=SMALL, fn=clipboard, u=975, y=232, cell=(-10, 10, -38, -16), frames=5, den=6),
    clipboard_late=dict(FAIR, look=SMALL, fn=clipboard_late, u=975, y=240, cell=(-10, 10, -38, -16), den=6),
    rope_turns=dict(STEPS, look=SOFT, fn=rope_turns, u=872, y=221, cell=(-18, 24, -34, 0), den=4),
    rope_coil=dict(STEPS, look=SOFT, fn=rope_coil, u=980, y=282, cell=(-15, 28, -17, 9), den=4),
    fortune_card=dict(FAIR, look=dict(ink_w=1.1, paint=.3, exposure=1.12, sat=1.22), fn=fortune_card, u=960, y=240, cell=(-99, 99, -108, 4), frames=3, den=4),
    card_down=dict(room='bw_under', look=SMALL, fn=card_down, u=540, y=236, cell=(-17, 15, -20, 9), den=6),
    card_round=dict(room='bw_carousel', look=SMALL, fn=card_round, u=980, y=238, cell=(-17, 17, -40, 9), den=6),
    card_up=dict(room='up_velvet', look=SMALL, fn=card_up, u=1290, y=236, cell=(-12, 14, -44, 0), den=6),
    card_wet=dict(room='up_plaza', look=SMALL, fn=card_wet, u=1350, y=236, cell=(-20, 20, -12, 9), den=6),
    card_soup=dict(room='int_kitchen', look=SMALL, fn=card_soup, u=590, y=240, cell=(-17, 17, -19, 9), den=6),
    card_hand=dict(room='bw_midway', look=SMALL, fn=card_hand, u=930, y=250, cell=(-9, 9, -35, -18), den=6),
    treat_lemon=dict(FAIR, look=SMALL, fn=treat_lemon, u=1042, y=242, cell=(-11, 11, -44, -18), frames=5, den=6),
    treat_waffle=dict(FAIR, look=SMALL, fn=treat_waffle, u=125, y=242, cell=(-11, 11, -44, -16), frames=5, den=6),
    phone_lines=dict(room='int_records', look=SOFT, fn=phone_lines, u=425, y=237, cell=(-16, 16, -18, 5), den=6),
    rose_jacket=dict(room='bw_carousel', look=dict(ink_w=.70, ink_a=.90, paint=.25), fn=rose_jacket, u=230, y=240, cell=(-14, 14, -36, -2), den=6),
    waltz_page=dict(room='bw_carousel', look=SOFT, fn=waltz_page, u=893, y=238, cell=(-14, 14, -38, 20), frames=4, den=6),
    dust_sheet=dict(room='bw_midway', fn=dust_sheet, u=874, y=218, cell=(-42, 40, -86, 10), frames=3),
    walter_piano=dict(room='int_records', look=SOFT, fn=walter_piano, u=279, y=258, cell=(-26, 26, -56, 10), frames=2, den=4),
    walter_console=dict(room='bw_carousel', look=SOFT, fn=walter_console, u=857, y=232, cell=(-34, 26, -50, 12), frames=2, den=4))
