"""HIS GRANDMOTHER STILL LIVES ON VELVET STREET. One warm pool in a cold white street: the plum door stands open, all other windows are dark.
Jett comes home with a whole crate of records on his head, Odette laughs at him from her stoop, two of his rooftop children wait with their skates.
For those who look twice: how tall Jett was, in pencil, on the door post; the smaller child wears one skate already; Odette has put out two glasses and
a jug, and a third, and a fourth; the keys to the roof hang by the door on a nail; the cat's saucer is empty, and the cat sleeps beside it."""
import math
import random

import bpy
import mathutils
import bmesh                                                                   # only there once bpy is
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import fair as fa
from kit import marble as ms
from kit.arch import *
from rooms import up_velvet as uv
from scn import geo, photo
from scn.all import *

ROOM = 'up_velvet'
PROPS = False
VIEW = (922., 1098., 125., 235.)
LOOK = dict(exposure=1.10, sat=1.18, contrast=1.14)
U0, U1, DOOR = 960., 1060., 1010.
HI, LO = (122, 32 / 26.63, 10.), (186, 36 / 26.63, 14.)                       # sill line, height in metres, width in units: upstairs and downstairs
UP_L, UP_R = [875 + 5 + 75 * (k + .5) / 5 for k in range(5)], [1060 + 5 + (500 / 6 - 10) * (k + .5) / 5 for k in range(5)]
DN_L, DN_R = [875 + 85 * q for q in (.535, .81)], [1060 + 500 / 6 * q for q in (.535, .81)]


# ================================================================================================= the street, changed
def cold(K, u0, u1):
    """puts out everything that burns in the white houses between u0 and u1: old panes away, their soft light in the game as well"""
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.startswith('pane') and u0 <= U(o.location.x) <= u1 and not U0 < U(o.location.x) < U1:
            bpy.data.objects.remove(o)
    K.glows[:] = [q for q in K.glows if U0 < q['x'] < U1]
    K.flickers[:] = []


def dark_fan():
    """the light over the door of the first white house on the right"""
    x = X(1060 + 5 + (500 / 6) * .155)
    g = G('fan')
    g.quad(x - .418, x + .418, 2.125, 2.50, .045, emit('#3c4c84', .8, .55))
    g.build()


def dark_panes(us, spec, seed=0):
    y, h, w = spec
    for i, u in enumerate(us):
        uv.pane(0, w, h, True, '#e6e2da', ('bare', '', '#c4cade', seed + i)).build([(X(u), 0., Z(y))])


@art2d.cached
def hall_png(v=4):
    """Odette's hall: a runner, a stair, too many pictures, a coat rack with one purple vest; at the left the plum door, swung in"""
    W, H = 600, 1240
    im = Image.new('RGBA', (W, H), '#f0a854')
    d, r = ImageDraw.Draw(im), random.Random(4)
    for y in range(H):                                                        # lamp light from above
        t = y / H
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * t) for a, b in zip((255, 206, 122), (214, 122, 66))))
    for i in range(12):                                                       # wall paper
        for j in range(17):
            x, y = 150 + 42 * i, 40 + 54 * j + 27 * (i % 2)
            d.ellipse((x - 6, y - 9, x + 6, y + 9), fill='#e89a56')
    d.rectangle((150, 900, W, 918), fill='#8a4a30')
    d.rectangle((150, 918, W, 1090), fill='#b86a40')
    d.polygon([(150, 1090), (W, 1090), (W, H), (60, H)], fill='#8a4c34')
    d.polygon([(250, 1090), (470, 1090), (540, H), (190, H)], fill='#a8304a')
    for t in (.25, .6):
        y = 1090 + 150 * t
        d.line((250 - 60 * t, y, 470 + 70 * t, y), fill='#f0c060', width=7)
    for i in range(7):                                                        # the stair goes up to the right
        x, y = 330 + 44 * i, 1080 - 62 * i
        d.rectangle((x, y - 62, W, y), fill=('#a05c38', '#94522f')[i % 2])
        d.rectangle((x - 8, y - 68, W, y - 56), fill='#d89058')
    d.line((330, 850, 600, 470), fill='#6a3424', width=20)
    for i in range(6):
        d.line((350 + 46 * i, 822 - 65 * i, 350 + 46 * i, 1020 - 62 * i), fill='#7a4028', width=9)
    for x, y, w, h, c in ((215, 150, 92, 116, '#5a92c0'), (330, 118, 118, 92, '#7ab08a'), (470, 160, 88, 110, '#c86a80'), (232, 300, 74, 74, '#f0dca8'), (340, 246, 96, 124, '#8a6aa0'), (462, 304, 100, 70, '#e0b860')):
        d.rectangle((x - 9, y - 9, x + w + 9, y + h + 9), fill='#7a3a28')
        d.rectangle((x, y, x + w, y + h), fill='#fff0d0')
        d.rectangle((x + 9, y + 9, x + w - 9, y + h - 9), fill=c)
        d.ellipse((x + w * .36, y + h * .30, x + w * .64, y + h * .60), fill='#3a2438')
        d.pieslice((x + w * .22, y + h * .56, x + w * .78, y + h * 1.2), 180, 360, fill='#3a2438')
    d.rectangle((0, H - 6, W, H), fill='#6a3a2c')
    # the leaf of the door
    a, b = 158, 78
    d.polygon([(0, 0), (a, 34), (a, 1094), (0, H)], fill='#6a2a54')
    for y0, y1 in ((90, 560), (650, 1010)):
        d.polygon([(26, y0), (a - 26, y0 + 18), (a - 26, y1 - 14), (26, y1)], fill='#7e3a66')
        d.polygon([(40, y0 + 18), (a - 40, y0 + 32), (a - 40, y1 - 28), (40, y1 - 18)], fill='#5a2048')
    d.line((a, 34, a, 1094), fill='#3a1230', width=9)
    d.ellipse((a - 44, 596, a - 10, 632), fill='#f0c860')
    d.rectangle((0, 0, W, 9), fill='#5a2a24')
    return im.filter(ImageFilter.GaussianBlur(.8))


def open_door(K, k=1.15):
    """takes the plum door out of its frame and hangs the hall behind it"""
    x, y0 = X(DOOR), D(219)
    ym = y0 + .04
    n = 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.data.vertices or o.location.length > 1e-3:
            continue
        nm = o.name.lower()
        if 'card' in nm:                                                      # MIND THE STEP moves to the door post side, see note()
            c = [v.co for v in o.data.vertices]
            if len(c) == 4 and all(abs(q.x - x) < .5 and 1.2 < q.z < 1.8 and abs(q.y - ym) < .1 for q in c):
                o.hide_render = True
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        dead = [f for f in bm.faces if all(abs(v.co.x - x) < .5005 and ym - .12 < v.co.y < ym + .056 and -.01 < v.co.z < 2.061 for v in f.verts)]
        if dead:
            n += len(dead)
            bmesh.ops.delete(bm, geom=dead, context='FACES')
            bm.to_mesh(o.data)
        bm.free()
    c = geo.card(hall_png(), x, 1.03, 1., 2.06, ym + .05, .9, name='hall flat')
    c.data.materials[0] = backdrop(hall_png(), k)
    geo.light('AREA', (x, ym - .10, 1.2), 34, '#ffb868', .9, (math.radians(-90), 0, math.radians(180)), 1.9)
    return n


# ================================================================================================= things
def record_crate(g, x, d, z, k=1., tilt=0., n=11, seed=2, c='#d8a03c'):
    """plastic crate full of sleeves, x = middle, z = its bottom"""
    r, n0 = random.Random(seed), len(g.v)
    pl, w, h, dp = paint(c, .45, .2, .2), .56 * k, .34 * k, .36 * k
    for y in (d - dp / 2, d + dp / 2):
        for zz in (0, .11, .22, .30):
            g.box(x - w / 2, x + w / 2, y - .012, y + .012, z + zz * k, z + (zz + .042) * k, pl)
        for i in range(8):
            q = x - w / 2 + w * i / 7
            g.box(q - .012, q + .012, y - .013, y + .013, z, z + h, pl)
    for sd in (-1, 1):
        g.box(x + sd * w / 2 - .012, x + sd * w / 2 + .012, d - dp / 2, d + dp / 2, z, z + h, pl)
    g.box(x - w / 2, x + w / 2, d - dp / 2, d + dp / 2, z, z + .02, pl)
    # the sleeves look at us, every one a little higher or further left than the one before it; one has lost its sleeve
    row = ((-.10, .15), (.09, .19), (-.03, .235), (.115, .26))
    for i, (a, zz) in enumerate(row):
        s = .315 * k
        o = geo.card(art2d.sleeve(seed * 5 + i), x + a * k, z + (zz + .10) * k, s, s, d + (-.10 + .055 * i) * k, .55, rot=r.uniform(-.09, .09) + tilt, glow=.10, name='sleeve')
        if tilt:                                                              # they lean with the crate
            o.location.x += -math.sin(tilt) * (zz + .10) * k
    g.lathe([(0, 0), (.15 * k, 0), (.15 * k, .012), (0, .012)], x - .17 * k, d + .13 * k, z + .36 * k, flat('#1a1622', .25, .5), 30, 'y')
    g.lathe([(0, -.004), (.05 * k, -.004), (.05 * k, .01)], x - .17 * k, d + .13 * k, z + .36 * k, flat('#f0c040', .5), 16, 'y')
    if tilt:
        ca, sa = math.cos(tilt), math.sin(tilt)
        for i in range(n0, len(g.v)):
            a, b, e = g.v[i]
            g.v[i] = (x + (a - x) * ca - (e - z) * sa, b, z + (a - x) * sa + (e - z) * ca)


def skate(g, x, d, z, c='#f4f0e6', wh='#e84a5a', f=1, k=1.):
    """roller skate, toe towards f, z = under its wheels"""
    P = lambda a, h, q=0.: (x + f * a * k, d + q * k, z + h * k)
    m, w, st_ = paint(c, .4, .1, .1), paint(wh, .3, 0, 0), metal('#c0c4cc', .3, 0, 0)
    g.tube([P(-.05, .10), P(-.055, .20), P(-.06, .28)], [.055 * k, .050 * k, .058 * k], m, 10)
    g.tube([P(-.06, .115), P(.04, .11), P(.11, .098)], [.052 * k, .050 * k, .036 * k], m, 10)
    g.tube([P(-.10, .062), P(.13, .062)], .013 * k, st_, 6)
    for a in (-.075, .085):
        for q in (-.045, .045):
            g.lathe([(0, -.018 * k), (.036 * k, -.018 * k), (.036 * k, .018 * k), (0, .018 * k)], *P(a, .036, q), w, 14, 'y')
    for h in (.17, .21, .25):
        g.tube([P(-.015, h, -.05), P(.004, h - .012, -.03)], .008 * k, flat(wh), 4)
    g.ball(*P(.12, .072, -.02), .020 * k, flat(wh), 8)


def shoulder_skates(g, x, y, d, f=1, wh='#e84a5a', k=1.):
    """a pair tied by its laces over the shoulder at screen point (x, y): one in front, one on the back"""
    s, z = X(x), Z(y, d)
    lace = flat('#fff6e0', .8)
    g.tube([(s + f * .13, d - .02, z - .20), (s + f * .10, d - .02, z - .05), (s, d - .02, z + .02), (s - f * .10, d - .01, z - .04), (s - f * .15, d, z - .16)], .011, lace, 5)
    skate(g, s + f * .15, d - .05, z - .37, wh=wh, f=f, k=k)
    skate(g, s - f * .18, d + .02, z - .34, wh=wh, f=-f, k=k)


@art2d.cached
def tag_png(t, bg='#f8f0dc', fg='#5c2348', w=360, h=130, v=1):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((5, 5, w - 6, h - 6), outline=fg, width=4)
    rows = t.split('|')
    for i, q in enumerate(rows):
        d.text((w / 2, h * (i + .5 + .06) / len(rows)), q, font=art2d.fit(d, q, 'PermanentMarker-Regular.ttf', w * .86, h * .72 / len(rows)), fill=fg, anchor='mm')
    return im


def stoop(K):
    """what stands about in the light"""
    g = G('stoop things')
    x, d = X(1046), D(222)
    # ---- a small table with lemonade
    wd = wood('#a8683c', rough=.5)
    g.lathe([(0, .50), (.27, .50), (.27, .54), (0, .54)], x, d, 0, wd, 26)
    for a in (.6, 2.5, 4.3):
        g.tube([(x + .06 * math.cos(a), d + .06 * math.sin(a), .5), (x + .22 * math.cos(a), d + .22 * math.sin(a), 0)], .020, wd, 6)
    lem, gl = emit('#ffe07a', .9, .95), flat('#e8f4f8', .15, .8)
    g.lathe([(0, 0), (.070, 0), (.080, .13), (0, .13)], x - .10, d, .545, lem, 16)
    g.lathe([(.080, .13), (.066, .20), (.074, .24), (.064, .24)], x - .10, d, .545, gl, 16)
    g.tube([(x - .17, d - .02, .74), (x - .24, d - .02, .70), (x - .235, d - .02, .60), (x - .18, d - .02, .58)], .012, gl, 6)
    for i, (a, q) in enumerate(((.03, -.10), (.11, .03), (.18, -.08), (.03, .10))):
        g.lathe([(0, 0), (.030, 0), (.036, .07), (0, .07)], x + a, d + q, .545, lem, 10)
        g.lathe([(.037, .07), (.040, .10), (.034, .10)], x + a, d + q, .545, gl, 10)
    g.build()


def key_tag():
    """ROOF KEYS on a nail at the left post of the porch"""
    x, d = X(DOOR) - .575, D(219) - .02
    g = G('roof keys')
    g.ball(x, d - .01, 1.62, .016, ms.gilt(), 8)
    for a in (-.03, .02):
        g.tube([(x, d - .015, 1.61), (x + a, d - .02, 1.50)], .006, ms.gilt(), 4)
        g.ball(x + a, d - .02, 1.50, .026, ms.gilt(), 10, ry=.01)
        g.box(x + a - .007, x + a + .007, d - .026, d - .016, 1.38, 1.49, ms.gilt())
        g.box(x + a, x + a + .026, d - .026, d - .016, 1.38, 1.40, ms.gilt()), g.box(x + a, x + a + .022, d - .026, d - .016, 1.42, 1.435, ms.gilt())
    g.build()
    geo.card(tag_png('ROOF'), x, 1.70, .145, .062, d - .008, .8, glow=.12, name='tag sharp')


def white_away(K):
    photo.clear(860, 1180)
    cold(K, 780, 1600)
    dark_panes(UP_L, HI, 1), dark_panes(DN_L, LO, 6), dark_panes(UP_R, HI, 11), dark_panes(DN_R, LO, 16)


def night(sky=.20, cold_=.26, moon=330):
    """the blue hour of the room is over: less sky, less of the lamps nobody can find. Call it before new lamps are set"""
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'BACKGROUND' and not n.inputs['Strength'].is_linked:
            n.inputs['Strength'].default_value *= sky
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            r, g, b = o.data.color
            if o.data.type == 'SUN' or b >= r:
                o.data.energy *= cold_
    q = geo.light('AREA', (X(900), -9., 7.), moon, '#6f8cff', 5.)              # the moon, from the upper left
    geo.aim(q, (X(1015), 0., 1.8))


def no_words(boxes):
    """steel letters that the edge of the photograph would cut in two"""
    for o in bpy.data.objects:
        if o.type in ('MESH', 'FONT', 'CURVE') and o.name.startswith('t sharp'):
            c = [o.matrix_world @ mathutils.Vector(v) for v in o.bound_box]
            u, y = U(sum(v.x for v in c) / 8), SY(sum(v.z for v in c) / 8)
            if any(a < u < b and p < y < q for a, b, p, q in boxes):
                o.hide_render = True


def pool(k=1.):
    """the light of the open door lies on the pavement"""
    x = X(DOOR)
    q = geo.light('SPOT', (x, D(219) - .15, 2.6), 520 * k, '#ffb060', .35, spot=88)
    geo.aim(q, (x - .1, D(230), 0.))
    q.visible_glossy = False
    geo.light('AREA', (x, D(240) - 5., 3.2), 62 * k, '#ffd0a0', 2.4, (math.radians(72), 0, 0), 2.)


def child(cid, u, y, pose, i, k, dress, flip):
    d = D(y)
    person(cid, X(u), d, 0., pose, i, flip=flip, glow=.36, k=k, dress=dress)
    return d


def dress(K):
    white_away(K), night(), no_words([(800, 958, 124, 146), (1062, 1200, 124, 146)])
    open_door(K), key_tag(), stoop(K), pool(), dark_fan()
    # ---- Jett and the crate
    d = D(229)
    person('jett', X(953), d, 0., 'carry', 0, glow=.36, pose=dict(expr='laugh'))
    g = G('crate of records')
    record_crate(g, X(954.5), d - .02, 49.4 / 26.63, 1.12, tilt=.06)
    g.build()
    # ---- Odette on her step
    person('odette', X(1018), D(221.5), .02, 'laugh', 1, flip=True, glow=.36)
    fa.tabby(K, 980.5, 0., d=D(222.5), k=1.0, name='street cat')
    # ---- the club
    g = G('skates')
    d = child('townc', 1066, 230, 'talk', 0, .76, 2, True)
    shoulder_skates(g, 1067, 230 - 22.5, d - .06, -1, '#e84a5a', .92)
    # the smaller one sits on a soap box, one skate on already
    d, k = D(230.5), .70
    bx, wd = X(1085), wood('#b8864e', rough=.6)
    g.box(bx - .20, bx + .22, d - .02, d + .34, 0, .275, wd)
    for z in (.09, .18):
        g.box(bx - .205, bx + .225, d - .026, d - .02, z - .004, z + .004, flat('#5a3a28'))
    child('townd', 1083, 230.5, 'sit', 0, k, 4, True)
    skate(g, X(1083 - 5.2 * k), d - .07, 0, wh='#3ac8c0', f=-1, k=.95)
    skate(g, X(1069), D(233), 0, wh='#3ac8c0', f=-1, k=.95)
    g.build()
    K.glow(1010, 190, 46, '#ffb868', .16)
