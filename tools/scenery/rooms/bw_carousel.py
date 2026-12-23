"""The Carousel: an indoor forest of horses.

PICTURE  An eight-sided hall of iron and glass at the end of the pier. The far side of the hall opens in three glass walls, and in this bay stands the ride,
         the only gold thing in the room, under a striped roof. Twenty places, nineteen horses.
LIGHT    Main picture: half dark, violet; the last sun comes from the left through panes that have not been washed since '79 and lies in long dusty bars over the
         bill, the horses, the bare pole and the organ. All the horses look at whoever has come in. Mood `ride`: night stands blue in the panes, the ride is
         lit and is the lamp of the room; its warm points travel round over floor and walls. The horses look ahead now: they have work to do.
STORIES  Left to right: a door with NO LAMPS PAST HERE; a notice about feeding the horses; the bill of 1951 (LIFTS A PIANO. AND THE PIANIST.) over the barbell;
         nineteen medals with the marks they left on the wall; a photograph with a champion's belt hung over the half that matters, and beside it a rose satin
         jacket under a paper cover; nine calendars, every day crossed out, TOMORROW on the last; Birdie's camp bed, made with corners like a knife; the ride
         (GUSTAV, PRUDENCE, MRS. P. with a bandage, LIGHTNING II, OLD TOM with his spectacles; pole No. 12: SOLD. NOT BY ME.); the height one must have to
         ride is a rubber boot; the lever with its three speeds; the organ NIGHTINGALE with three pipes from the kitchen, its lid rusted shut, an oil can on
         it, and a wooden conductor with one arm; three half-painted heads and somebody's quarrel with a colour chart.

The ride in `ride` is made of parts for the engine (room_life.gd, _make_spin and _make_gondolas): the floor disc turns ('spin', name "carousel", 60 degrees a
second, the game stops and starts it), poles and horses hang on it in two rings, drum (z 2) and roof (z 4) are pictures the horses pass behind. The horses are
photographed one by one in a small studio far to the left of the room (STUDIO). The near half of the ring runs to the LEFT, and the engine mirrors what runs left: that is
why the pictures in the studio look right and their name plates are written backwards. Everything with words on it has a second picture (`right`), written the
usual way, for the far half, where it runs to the right and is not mirrored."""
import math
import random
import sys

import bpy

from district.boardwalk import HOURS, SUN, pick
from kit import art2d
from kit import fair as fa
from kit import pier as pr
from kit.arch import *
from scn import core, geo, rig
from scn.all import *
from scn.shade import Sh, cached, image

FINAL = any(q in sys.argv for q in ('--final', '--post', '--redo'))
DEN = 3.                                                       # texels per unit of the final pictures (make.py: 3, or --d)
if '--d' in sys.argv and float(sys.argv[sys.argv.index('--d') + 1]) != 1:
    DEN = float(sys.argv[sys.argv.index('--d') + 1])
TAU = 2 * math.pi
PREVIEW = ['tess', 'nico', 'dogs_heavy', 'townb', 'dogs_brawler']

# the ride: its middle on the screen (deck level), the flatness of its circles, its rings in units
CX, CY, Q, ZP = 560., 173., .22, .30
KD = Q * 28 / 8.652
YC = (214 - 26.63 * ZP - CY) / 8.652
R_DECK, R_ROOF, R_OUT, R_IN, R_DRUM = 160., 165., 149., 95., 56.
Z_EAVE, Z_BOARD, Z_TIP = 3.98, 5.03, 6.75
PH_OUT, PH_IN, BARE = -48., 6., 3                              # phase of the rings in degrees; the place of No. 12 in the outer ring
STUDIO = -4000.                                                # screen x of the studio

IRON = dict(under='#8a4a30')


def E(r, a, z=ZP):
    """point of the ride: r units from the middle, a = angle as the engine counts it (90 degrees = nearest to us), z metres"""
    return X(CX + r * math.cos(a)), YC - r / 28 * KD * math.sin(a), z


# ================================================================================================= light
def _mask():
    """what the sun may light, painted as seen by the sun on the plane of the wall: bars through the panes, cut by iron"""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('L', (int(MW * 26), int(MH * 26)), 255)          # 26 texels a metre
    d = ImageDraw.Draw(im)

    def poly(pts):
        q = []
        for x, y, z in pts:
            t = y / SUN[1]
            q.append(((x - SUN[0] * t - MX) * 26, (MZ + MH - (z - SUN[2] * t)) * 26))
        d.polygon(q, fill=0)
    wall = lambda u0, u1, y0, y1, sl=.0, dd=0.: poly([(X(u + sl * (y - y0)), dd, Z(y, dd)) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))])
    # each window: (screen x, width, top, bottom, depth) of its light on the wall, three panes side by side with iron between them
    for u, w, y0, y1, dd in WALLSUN:
        n = max(2, round(w / 22))
        for i in range(n):
            a = u + w * i / n + 1.3
            h = (y1 - y0) / 3
            for k in range(3):
                wall(a + .22 * h * k, a + w / n - 2.6 + .22 * h * k, y0 + h * k + 1, y0 + h * (k + 1) - 1, .22, dd)
    for u, w, y0, y1 in FLOORSUN:                              # long bars on the boards
        n = max(2, round(w / 26))
        for i in range(n):
            a = u + w * i / n + 1.6
            sk = 1.15
            for k in range(3):
                h = (y1 - y0) / 3
                p0, p1 = y0 + h * k + 1.2, y0 + h * (k + 1) - 1.2
                poly([(X(a + sk * (p0 - y0)), D(p0), 0), (X(a + w / n - 3.2 + sk * (p0 - y0)), D(p0), 0), (X(a + w / n - 3.2 + sk * (p1 - y0)), D(p1), 0), (X(a + sk * (p1 - y0)), D(p1), 0)])
    a = im.filter(ImageFilter.GaussianBlur(1.6))
    out = Image.new('RGBA', im.size, (0, 0, 0, 255))
    out.putalpha(a)
    return out


MX, MZ, MW, MH = -24., -30., 112., 44.
WALLSUN = [(134, 66, 120, 190, 0.), (212, 44, 130, 198, 0.), (408, 66, 44, 116, .6), (414, 122, 124, 206, -.3), (606, 44, 118, 204, -.3), (822, 88, 118, 212, -.05), (966, 44, 124, 200, -.1)]
FLOORSUN = [(20, 104, 232, 298), (330, 78, 226, 268), (610, 104, 238, 310), (930, 78, 228, 272)]


@art2d.cached
def sunmask(v=3, wall=tuple(WALLSUN), floor=tuple(FLOORSUN), size=(MX, MZ, MW, MH)):         # all of it is in the name of the cached file
    return _mask()


def light(K):
    rig.sky('#6a68c0', '#a87898', '#5a4468', .74)
    f = 30.
    t = f / SUN[1]
    o = card(sunmask(), MX + MW / 2 - SUN[0] * t, MZ + MH / 2 - SUN[2] * t, MW, MH, y=-f, name='gobo solid noink')
    geo.shadow_only([o])
    geo.sun(SUN, 11.5, '#ffa860', .28)
    geo.aim(geo.light('AREA', (X(470), -8., 4.5), 210, '#ffb49a', 4.), (X(540), 0., 1.8))                    # what the boards throw back at the faces of the horses
    for u, u1, z1, w in ((250, 478, 1.75, 420), (420, 668, 1.6, 300)):                                       # two fingers of sun reach in under the roof
        o = geo.light('SPOT', (X(u), -6.5, 3.6), w, '#ffac60', .12, spot=15)
        geo.aim(o, (X(u1), .4, z1))
    geo.light('AREA', (X(560), 9., 9.), 420, '#ff9a78', 8., (math.radians(-38), 0, 0), 4.)              # what is left of the sky behind the ride: edges


def light_ride(K):
    rig.sky('#2c369c', '#54489a', '#4a3048', .50)
    geo.sun((.35, .80, -1.), .50, '#8e9cff', 9.)
    for u, p, c in ((170, 520, '#ffb26c'), (560, 640, '#ffc47a'), (950, 520, '#ffaa64')):
        o = geo.light('AREA', (X(u), -9.5, 6.5), p, c, 6., size_y=3.)
        geo.aim(o, (X(u), -2.2, .5))
        o.visible_glossy = False
    for a in (18, 50, 90, 130, 162):                                                       # the ride is the lamp of the room
        p = E(172, math.radians(a), 3.5)
        geo.light('POINT', (p[0], p[1] - .25, p[2]), 150, '#ffb85e', .25)
    for a in (40, 90, 140):
        geo.light('POINT', E(118, math.radians(a), 3.3), 120, '#ffd08a', .3)
    for a in (230, 310):
        geo.light('POINT', E(120, math.radians(a), 3.2), 60, '#ffb060', .3)
    # studio for the pictures of the horses
    x = X(STUDIO)
    for dx in (0, 20, 40):
        geo.aim(geo.light('AREA', (x + dx + 6, -7., 6.5), 760, '#ffd9a0', 5.), (x + dx + 6, 0, 1.))
        geo.aim(geo.light('AREA', (x + dx + 12, 4., 6.), 420, '#ffb468', 4.), (x + dx + 8, 0, 1.))


LIGHTMAP = dict(level=.86, floor=.66, tint=(1.04, .98, 1.02))
LOOK = dict(exposure=1.10, contrast=1.05, lift='#150c22')
LAYERS = pick('dusk', 'sea', 'wheel', place='carousel')
MOODS = dict(ride=dict(requires='a4_carousel | boss_birdie', light=light_ride, LOOK=dict(HOURS['night']['LOOK'], exposure=1.12), META=HOURS['night']['META'],
                       LIGHTMAP=dict(level=.92, floor=.72, tint=(1.05, 1., .96)), LAYERS=pick('night', 'sea', 'wheel', place='carousel', still=False)))
STATES = dict(belt_off=dict(region=(195, 260, 146, 218), requires='boss_birdie', moods=('ride',)))


# ================================================================================================= materials
@cached
def salt(tint='#e8dcd8', crust='#e0a888', k=.30, much=.5, seed=0.):
    """pane with sixty years of salt on it: clear in the middle, blind where the wind comes from; the crust glows with the light behind it"""
    s = Sh('salt')
    p = s.xyz(s.pos())
    v = s.vec(s.add(p[0], s.mul(p[1], .7)), p[2], seed)
    big, fine = s.noise(v, .8, 4, .6), s.noise(v, 7., 5, .7)
    f = s.smooth(s.add(s.mul(big, .80), s.mul(fine, .25)), .50 - .24 * much, 1.02 - .1 * much)
    low = s.smooth(p[2], 3.2, .4)
    f = s.ma('MINIMUM', s.add(s.mul(s.add(f, s.mul(low, .10)), .66), .08), .66)
    tr = s.n('ShaderNodeBsdfTransparent', {'Color': lin(tint)})
    e = s.n('ShaderNodeEmission', {'Color': s.mix(fine, lin(shade(crust, -.18)), lin(crust)), 'Strength': k})
    m = s.n('ShaderNodeMixShader')
    s.set(m.inputs[0], f)
    s.t.links.new(tr.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    return s.m


@cached
def veil(path, k=1.):
    """a picture made of light only, with its transparency: sunbeams in dust, points of light"""
    s = Sh('veil')
    im = s.n('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP')
    im.image = image(path)
    s.t.links.new(s.n('ShaderNodeUVMap').outputs[0], im.inputs[0])
    tr, e, m = s.n('ShaderNodeBsdfTransparent'), s.n('ShaderNodeEmission', {'Strength': k}), s.n('ShaderNodeMixShader')
    s.t.links.new(im.outputs[0], e.inputs[0])
    s.t.links.new(im.outputs[1], m.inputs[0])
    s.t.links.new(tr.outputs[0], m.inputs[1])
    s.t.links.new(e.outputs[0], m.inputs[2])
    s.t.links.new(m.outputs[0], s.out.inputs[0])
    return s.m


def pic4(path, pts, glow=0., name='card', mat=None, flip=False):
    """picture on any four points: left bottom, right bottom, right top, left top"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [(0, 1, 2, 3)])
    geo._uv(me, flip)
    me.materials.append(mat or picture(path, .5, glow))
    return geo.link(bpy.data.objects.new(name + ' flat', me))


def art(w, h, bg=None):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


# ================================================================================================= pictures
@art2d.cached
def plate(name, flip=False, v=3):
    im, d = art(300, 84)
    d.rounded_rectangle((2, 2, 297, 81), 30, fill='#5a3014')
    d.rounded_rectangle((7, 7, 292, 76), 26, fill='#f8d67c')
    d.rounded_rectangle((13, 13, 286, 70), 20, fill='#fff0c0')
    f = art2d.fit(d, name, 'AlfaSlabOne-Regular.ttf', 250, 58)
    d.text((150, 41), name, font=f, fill='#7a1824', anchor='mm')
    if flip:
        from PIL import ImageOps
        im = ImageOps.mirror(im)
    return im


@art2d.cached
def seaview(i, v=2):
    """one of the eight views on the roof: a sea that is bluer than the real one"""
    W, H = 384, 168
    im, d = art(W, H)
    top, bot = [('#58b8f0', '#d8f2ff'), ('#3a8ae0', '#ffe8b8'), ('#4aa8f0', '#f8f0ff'), ('#2a5ac0', '#ffc8a0')][i % 4]
    a, b = art2d_rgb(top), art2d_rgb(bot)
    for y in range(H):
        t = min(1, y / 92)
        d.line((0, y, W, y), fill=tuple(int(a[q] + (b[q] - a[q]) * t) for q in range(3)))
    r = random.Random(i)
    for _ in range(4):
        x, y = r.uniform(20, W - 20), r.uniform(14, 50)
        for k in range(4):
            d.ellipse((x + k * 15 - 16, y - 8 - 6 * (k in (1, 2)), x + k * 15 + 16, y + 9), fill='#ffffff')
    d.rectangle((0, 92, W, H), fill='#1650d0')
    for k in range(5):
        y = 98 + k * 15
        for x in range(-20 + 9 * (k % 2), W, 34):
            d.arc((x, y, x + 34, y + 14), 180, 360, fill=('#58a8ff', '#8ad0ff')[k % 2], width=4)
    if i == 0:                                                 # sail
        d.polygon([(196, 24), (196, 100), (258, 100)], fill='#fff4e0'), d.polygon([(190, 36), (190, 100), (150, 100)], fill='#f04a3a')
        d.polygon([(140, 106), (270, 106), (250, 126), (160, 126)], fill='#7a3a1c')
    elif i == 1:                                               # lighthouse
        d.polygon([(250, 112), (380, 112), (350, 86), (290, 84)], fill='#3a9a4a')
        d.polygon([(300, 90), (330, 90), (325, 26), (305, 26)], fill='#ffffff'), d.rectangle((302, 44, 328, 58), fill='#e0342c'), d.rectangle((301, 70, 329, 82), fill='#e0342c')
        d.rectangle((306, 14, 324, 27), fill='#ffd84a'), d.polygon([(302, 15), (328, 15), (315, 3)], fill='#e0342c')
        d.polygon([(306, 20), (40, 4), (40, 44)], fill=(255, 240, 150, 120))
    elif i == 2:                                               # a whale that is pleased
        d.pieslice((110, 74, 270, 170), 180, 360, fill='#2a3a7a'), d.polygon([(262, 118), (300, 74), (318, 92), (340, 78), (326, 122)], fill='#2a3a7a')
        d.arc((128, 96, 190, 128), 20, 100, fill='#ffffff', width=4), d.ellipse((140, 96, 150, 106), fill='#ffffff'), d.ellipse((143, 99, 148, 104), fill='#101020')
        for q in (-18, 0, 18):
            d.arc((180 + q - 14, 34, 180 + q + 14, 90), 180, 300 if q >= 0 else 360, fill='#e8f8ff', width=5)
    elif i == 3:                                               # steamer
        d.polygon([(90, 88), (300, 88), (276, 122), (116, 122)], fill='#1c1c34'), d.rectangle((140, 66, 250, 88), fill='#fff0d8')
        for x in (165, 205):
            d.rectangle((x, 34, x + 16, 66), fill='#e84a2c'), d.rectangle((x, 34, x + 16, 42), fill='#1c1c34')
        for k in range(5):
            d.ellipse((185 - k * 34, 12 - 2 * k, 222 - k * 34, 34 + k), fill='#f0e8f0')
    elif i == 4:                                               # island
        d.ellipse((90, 92, 300, 140), fill='#ffe08a'), d.line((196, 104, 214, 34), fill='#8a5a2a', width=10)
        for a_ in range(6):
            t = a_ * math.pi / 5
            d.line((214, 34, 214 + 48 * math.cos(t), 34 - 20 * math.sin(t) + 12), fill='#2a9a4a', width=9)
    elif i == 5:                                               # balloon
        d.ellipse((160, 6, 230, 78), fill='#f04a6a'), d.pieslice((178, 6, 212, 78), 0, 360, fill='#ffe08a'), d.rectangle((184, 88, 206, 102), fill='#8a5a2a')
        d.line((172, 66, 186, 88), fill='#5a3a2a', width=3), d.line((218, 66, 204, 88), fill='#5a3a2a', width=3)
    elif i == 6:                                               # the pier
        d.rectangle((60, 84, 384, 92), fill='#7a3a4a'), d.ellipse((230, 8, 306, 84), outline='#ffe08a', width=7)
        for k in range(12):
            d.rectangle((66 + 27 * k, 92, 72 + 27 * k, 124), fill='#7a3a4a')
        d.pieslice((90, 40, 170, 120), 180, 360, fill='#f04a3a')
    else:                                                      # three gulls with hats
        for k in range(3):
            x, y = 110 + 78 * k, 42 + 16 * (k % 2)
            d.arc((x - 34, y, x, y + 26), 200, 350, fill='#ffffff', width=8), d.arc((x, y, x + 34, y + 26), 190, 340, fill='#ffffff', width=8), d.rectangle((x - 7, y - 8, x + 7, y + 4), fill='#1c1c34')
    return im


def art2d_rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


@art2d.cached
def mirror(i=0, lit=False, words='', v=4):
    """old glass: it shows the hall behind the viewer, a gallop of backs, spots where the silver has gone"""
    from PIL import ImageFilter
    W, H = 220, 560
    im, d = art(W, H)
    a, b = (('#5a4aa8', '#e8a860') if lit else ('#4a4a88', '#a87888'))
    a, b = art2d_rgb(a), art2d_rgb(b)
    for y in range(H):
        t = (y / H) ** 1.3
        d.line((0, y, W, y), fill=tuple(int(a[q] + (b[q] - a[q]) * t) for q in range(3)))
    r = random.Random(i * 5 + 1)
    for _ in range(26 if lit else 7):
        x, y, q = r.uniform(0, W), r.uniform(20, H * .8), r.uniform(3, 9)
        d.ellipse((x - q, y - q, x + q, y + q), fill='#ffe8a8' if lit else '#e8b8a0')
    x = r.uniform(30, 120)                                     # a horse going the other way
    c = '#5a3040' if lit else '#38304e'
    d.ellipse((x - 60, 330, x + 80, 410), fill=c), d.polygon([(x + 40, 370), (x + 96, 270), (x + 124, 290), (x + 74, 380)], fill=c), d.polygon([(x + 92, 266), (x + 150, 300), (x + 138, 322), (x + 96, 306)], fill=c)
    im = im.filter(ImageFilter.GaussianBlur(4))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im, 'RGBA')
    for k in range(3):
        x = -80 + k * 90 + r.uniform(-10, 10)
        d.polygon([(x, H), (x + 34, H), (x + 234, 0), (x + 200, 0)], fill=(255, 255, 255, 34))
    for _ in range(26):
        x, y, q = r.choice((r.uniform(0, 26), r.uniform(W - 26, W))), r.uniform(0, H), r.uniform(2, 8)
        d.ellipse((x - q, y - q, x + q, y + q), fill=(40, 28, 44, 150))
    if words:
        f = art2d.fit(d, words, 'Rye-Regular.ttf', 180, 60)
        d.text((W / 2, 200), words, font=f, fill='#fff0c8', anchor='mm')
    return im


@art2d.cached
def piano_bill(v=4):
    im, d = art(432, 600, '#f2dfb0')
    d.rectangle((10, 10, 421, 589), outline='#8a1c24', width=8), d.rectangle((24, 24, 407, 575), outline='#8a1c24', width=3)
    t = lambda s, y, w, sz, c='#8a1c24', f='AlfaSlabOne-Regular.ttf': d.text((216, y), s, font=art2d.fit(d, s, f, w, sz), fill=c, anchor='mm')
    t('BIRDIE STRAND', 68, 350, 70)
    d.ellipse((66, 120, 366, 420), fill='#f0b84a')
    d.rounded_rectangle((92, 184, 340, 244), 10, fill='#2a1c28'), d.rectangle((92, 236, 340, 252), fill='#fff4dc')         # the piano
    for k in range(18):
        d.line((98 + k * 13.6, 236, 98 + k * 13.6, 252), fill='#2a1c28', width=2)
    d.rectangle((104, 250, 114, 286), fill='#2a1c28'), d.rectangle((318, 250, 328, 286), fill='#2a1c28')
    d.ellipse((262, 112, 294, 146), fill='#e8b088'), d.polygon([(250, 146), (306, 146), (312, 190), (244, 190)], fill='#2a4a8a'), d.line((252, 160, 214, 184), fill='#2a4a8a', width=12)
    d.rectangle((258, 104, 298, 116), fill='#2a1c28'), d.rectangle((264, 88, 292, 106), fill='#2a1c28')                      # the pianist keeps his hat on
    d.ellipse((190, 290, 242, 344), fill='#e8b088'), d.ellipse((196, 272, 236, 304), fill='#7a3a1c')                         # and she smiles
    d.arc((204, 312, 228, 334), 20, 160, fill='#8a1c24', width=4), d.ellipse((204, 310, 209, 316), fill='#2a1c28'), d.ellipse((223, 310, 228, 316), fill='#2a1c28')
    for sd in (-1, 1):
        d.line((216 + sd * 34, 362, 216 + sd * 78, 336, 216 + sd * 74, 268), fill='#e8b088', width=26, joint='curve'), d.ellipse((216 + sd * 74 - 16, 244, 216 + sd * 74 + 16, 278), fill='#e8b088')
    d.polygon([(178, 348), (254, 348), (268, 430), (164, 430)], fill='#c8302e')
    for k in range(4):
        d.rectangle((174 - k * 2, 358 + k * 19, 258 + k * 2, 366 + k * 19), fill='#fff4dc')
    t('LIFTS A PIANO.', 468, 356, 76), t('AND THE PIANIST.', 518, 330, 44, '#23365e')
    t('1951', 556, 100, 34, '#8a1c24', 'Rye-Regular.ttf')
    return im


@art2d.cached
def bandphoto(v=3):
    """five men in white jackets and a girl in a rose satin one, on a small stage under bulbs"""
    from PIL import ImageFilter
    W, H = 364, 448
    im, d = art(W, H, '#fff6e2')
    d.rectangle((16, 16, W - 16, H - 16), fill='#4a4866')
    for k in range(9):
        d.rectangle((16 + k * 37, 16, 34 + k * 37, 300), fill='#5c5878')
    d.rectangle((16, 340, W - 16, H - 16), fill='#a88868')
    for k in range(11):
        d.ellipse((24 + k * 30, 24 + 10 * math.sin(k * .6), 36 + k * 30, 36 + 10 * math.sin(k * .6)), fill='#fff0b0')

    def man(x, y, hair, skin='#e0b494', k=1., tie='#2a2438'):
        q = lambda a, b: (x + a * k, y + b * k)
        d.rectangle((*q(-22, 92), *q(-3, 170)), fill='#2a2a3c'), d.rectangle((*q(3, 92), *q(22, 170)), fill='#2a2a3c')
        d.rounded_rectangle((*q(-30, 24), *q(30, 100)), 12, fill='#fbf6ea'), d.polygon([q(-8, 24), q(8, 24), q(0, 52)], fill='#8a8aa0')
        d.polygon([q(-8, 28), q(8, 38), q(8, 28), q(-8, 38)], fill=tie)
        d.ellipse((*q(-15, -18), *q(15, 22)), fill=skin), d.pieslice((*q(-17, -24), *q(17, 12)), 180, 360, fill=hair)
        d.arc((*q(-7, 4), *q(7, 14)), 20, 160, fill='#8a3a3a', width=2), d.ellipse((*q(-8, -1), *q(-4, 3)), fill='#1c1420'), d.ellipse((*q(4, -1), *q(8, 3)), fill='#1c1420')
    for x, y, h, s_ in ((62, 118, '#2a1c18', '#e0b494'), (302, 116, '#7a5a3a', '#e8c4a4'), (124, 96, '#5a3a24', '#a87858'), (242, 94, '#1c1820', '#e0b494'), (182, 80, '#8a8490', '#e8c4a4')):
        man(x, y, h, s_, 1.12)
    d.ellipse((34, 200, 96, 262), fill='#d8a848', outline='#7a5a20', width=4), d.ellipse((52, 218, 78, 244), fill='#7a5a20')                  # horn, double bass, accordion
    d.line((318, 110, 318, 330), fill='#7a4a24', width=9), d.ellipse((288, 210, 350, 340), fill='#a8602c')
    for k in range(6):
        d.rectangle((222 + k * 8, 160, 228 + k * 8, 204), fill=('#c8302e', '#2a1c28')[k % 2])
    x, y = 176, 226                                            # the girl: nineteen, in front, laughing
    d.polygon([(x - 34, y + 104), (x + 34, y + 104), (x + 50, y + 186), (x - 50, y + 186)], fill='#3a3454')
    d.rounded_rectangle((x - 40, y + 30, x + 40, y + 112), 16, fill='#f0628e'), d.line((x, y + 34, x, y + 110), fill='#ffc0d4', width=4)
    d.polygon([(x - 30, y + 36), (x - 20, y + 36), (x - 26, y + 104), (x - 34, y + 104)], fill='#ffa0c0')
    d.ellipse((x - 26, y - 30, x + 26, y + 30), fill='#8a3a1c'), d.ellipse((x - 18, y - 16, x + 18, y + 28), fill='#f0c8a8'), d.pieslice((x - 22, y - 28, x + 22, y + 12), 180, 360, fill='#8a3a1c')
    d.pieslice((x - 9, y + 6, x + 9, y + 22), 0, 180, fill='#ffffff', outline='#a83a3a'), d.ellipse((x - 11, y, x - 6, y + 5), fill='#1c1420'), d.ellipse((x + 6, y, x + 11, y + 5), fill='#1c1420')
    d.line((x + 44, y + 40, x + 44, y + 186), fill='#d8d4d0', width=4), d.rounded_rectangle((x + 34, y + 14, x + 54, y + 44), 6, fill='#d8d4d0')
    return im.filter(ImageFilter.GaussianBlur(.8))


@art2d.cached
def calendar(i, v=3):
    """nine of them: every day crossed out; the last one has a ring round tomorrow"""
    im, d = art(150, 190, '#f6eedc')
    r = random.Random(i)
    c = ('#4a8ac0', '#e8a83a', '#5aa070', '#c8504a', '#8a6ab0', '#e88a9c', '#3a6a7a', '#d8784a', '#f0c84a')[i]
    d.rectangle((0, 0, 150, 84), fill=c)
    k = i % 5
    if k == 0:
        d.rectangle((0, 52, 150, 84), fill='#23508a'), d.polygon([(70, 14), (70, 54), (104, 54)], fill='#fff')
    elif k == 1:
        d.ellipse((46, 22, 104, 78), fill='#fff0c8'), d.ellipse((58, 40, 66, 48), fill='#222'), d.ellipse((84, 40, 92, 48), fill='#222'), d.polygon([(48, 34), (56, 8), (72, 24)], fill='#fff0c8'), d.polygon([(102, 34), (94, 8), (78, 24)], fill='#fff0c8')
    elif k == 2:
        d.polygon([(10, 84), (60, 18), (110, 84)], fill='#e8f0e8'), d.polygon([(70, 84), (108, 36), (146, 84)], fill='#c8dcd0')
    elif k == 3:
        for q in range(7):
            t = q * TAU / 7
            d.ellipse((66 + 22 * math.cos(t), 34 + 22 * math.sin(t), 84 + 22 * math.cos(t), 52 + 22 * math.sin(t)), fill='#ffe0d0')
        d.ellipse((66, 34, 84, 52), fill='#f0c040')
    else:
        d.rectangle((40, 40, 110, 70), fill='#fff0d8'), d.polygon([(30, 42), (120, 42), (75, 12)], fill='#7a2a34')
    for y in range(5):
        for x in range(7):
            p, q = 12 + x * 19, 94 + y * 19
            d.rectangle((p, q, p + 13, q + 12), fill='#dcd0bc')
            if i == 8 and y * 7 + x == 24:
                d.ellipse((p - 9, q - 9, p + 22, q + 21), outline='#d02020', width=6)
                return im
            d.line((p - 1, q - 1 + r.uniform(-2, 2), p + 14, q + 13), fill='#7a2a30', width=4), d.line((p + 14, q - 1, p - 1, q + 13), fill='#7a2a30', width=4)
    return im


@art2d.cached
def boot(v=1):
    im, d = art(260, 420)
    d.rounded_rectangle((14, 6, 246, 414), 24, fill='#f2e6c8', outline='#7a2430', width=8)
    d.polygon([(92, 92), (168, 92), (166, 238), (218, 262), (222, 296), (90, 296)], fill='#2a7a4a'), d.rectangle((88, 88, 172, 106), fill='#58b070'), d.rectangle((86, 290, 226, 304), fill='#163a28')
    d.line((186, 92, 238, 92), fill='#c8302e', width=6)
    for t, y, w in (('TALLER THAN', 48, 190), ('MY BOOT', 340, 180), ('OR WAIT', 382, 120)):
        d.text((130, y), t, font=art2d.fit(d, t, fa.BIRDIE, w, 44), fill='#7a2430', anchor='mm')
    return im


@art2d.cached
def swatches(v=2):
    """a quarrel with a colour chart"""
    im, d = art(420, 380, '#e8dcc4')
    r = random.Random(4)
    for i, (c, t) in enumerate((('#d02828', 'TOO RED'), ('#a83434', 'TOO SAD'), ('#e86a5a', 'NO'), ('#e8a0b0', "PRUDENCE'S"), ('#f0c040', 'GOLD-ISH'), ('#8a5a34', 'BISCUIT'))):
        x, y = 22 + (i % 2) * 200, 20 + (i // 2) * 120
        for k in range(7):
            d.line((x + r.uniform(0, 8), y + 6 + k * 9, x + 164 - r.uniform(0, 16), y + 8 + k * 9), fill=c, width=11)
        d.text((x + 84, y + 88), t, font=art2d.fit(d, t, fa.BIRDIE, 164, 28), fill='#3a2430', anchor='mm')
    d.line((214, 130, 390, 224), fill='#3a2430', width=5)
    return im


@art2d.cached
def points(seed=0, v=5):
    """a handful of the thousand warm points a mirror throws on a floor"""
    from PIL import Image, ImageFilter
    import numpy as np
    W, H = 480, 190
    r = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.zeros((H, W), np.float32)
    for _ in range(42):
        x, y = W * (.5 + .42 * r.uniform(-1, 1) * r.random() ** .3), H * (.5 + .40 * r.uniform(-1, 1))
        rx = r.uniform(5, 11)
        q = ((xx - x) / rx) ** 2 + ((yy - y) / (rx * .50)) ** 2
        a = np.maximum(a, np.clip(1.25 - q, 0, 1) * r.uniform(.45, .9))
    a = np.maximum(a, .05 * np.clip(1 - ((xx - W / 2) / (W / 2)) ** 2 - ((yy - H / 2) / (H / 2)) ** 2, 0, 1))
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = (255, 190, 84)
    out[..., 3] = (a * 235).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


@art2d.cached
def beam(seed=0, v=5):
    """sunlight that hangs in the dust: three bars, soft ends; drawn upright, hung slanting"""
    from PIL import Image
    import numpy as np
    W, H = 360, 720
    x = np.linspace(0, 1, W)[None]
    y = np.linspace(0, 1, H)[:, None]
    s = lambda q: q * q * (3 - 2 * q)
    a = np.zeros((1, W))
    r = random.Random(seed)
    for k in range(3):
        c, w = (k + .5) / 3 + r.uniform(-.02, .02), r.uniform(.12, .145)
        a = np.maximum(a, s(np.clip((w - abs(x - c)) / .035, 0, 1)) * r.uniform(.7, 1.))
    ends = s(np.clip(y / .25, 0, 1)) * s(np.clip((1 - y) / .35, 0, 1)) * (.65 + .35 * y)
    n = np.random.RandomState(seed).rand(24, 8)
    dust = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = (255, 196, 138)
    out[..., 3] = np.clip(a * ends * (.7 + .5 * dust) * 34, 0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


# ================================================================================================= the horses
#        name            coat       mane       saddle     trim       what is special about them
OUTER = [('DOLORES', '#e8a0a8', '#f4e4c8', '#7a2a5a', '#e8b84a', 'plume'),
         ('BISCUIT', '#c88a4a', '#5a3420', '#2f7a88', '#f0d890', 'chip'),
         ('MRS. P.', '#a8583a', '#f0dcb0', '#2f6a5a', '#f0c860', 'bandage'),
         None,
         ('GUSTAV', '#efe8dc', '#3a3444', '#b8242e', '#2f6ab0', 'plume chip'),
         ('LIGHTNING II', '#38344a', '#f0c040', '#c8482e', '#f0c040', 'bolt'),
         ('PRUDENCE', '#f0d8b8', '#c87a3a', '#3a5aa0', '#e88a9c', 'roses'),
         ('OLD TOM', '#a8a4b4', '#ece6e0', '#7a2a34', '#58b09a', 'spectacles chip'),
         ('ADMIRAL', '#f4ece0', '#2a4a8a', '#23365e', '#e0a63c', ''),
         ('PICKLE', '#7ab08a', '#f4ead0', '#c8302e', '#f0d890', 'chip')]
INNER = [('SUNDAY', '#f0e4d0', '#d89a4a', '#5a92c0', '#e88a9c', 'roses'),
         ('HICCUP', '#8a5a44', '#2a2028', '#e0a63c', '#58b09a', ''),
         ('BERNARD', '#c8c4cc', '#5a5468', '#c8302e', '#f0d890', 'scarf'),
         ('MAYBE', '#e8c070', '#8a4a24', '#2f7a88', '#f6ead0', 'chip'),
         ('OLGA', '#4a4458', '#e8e0e8', '#a83a6a', '#e0a63c', 'plume')]


def steed(g, x, y, z, s, who, F=1, yaw=1.1, gallop=0, back=False, pole=(-.62, 1.2), plate_at=True, lids=None):
    """a horse of this ride, 1.45 s metres long, its belly at height z. F = 1 runs right, -1 left; yaw = how far it has turned its head to us (0 = looks
    ahead, 1.57 = straight at us); back = its name plate is written backwards (the engine will mirror the picture); lids = a G that gets its closed eyes"""
    name, coat, mane, saddle, trim, sp = who
    c, m = paint(coat, .20, .14, .16, under='#e8d8b8', coat=.7), paint(mane, .28, .1, .2, coat=.4)
    sd, tr, ink, b = paint(saddle, .35, .15, .2, under='#e8c070', coat=.4), paint(trim, .35, .12, .2, under='#e8d8b8', coat=.4), flat('#1c1418', .2), fa.gilt(.10)
    P = lambda a, h, q=0.: (x + F * a * s, y + q * s, z + h * s)
    ball = lambda a, h, r, mat, rz=None, ry=None, q=0.: g.ball(x + F * a * s, y + q * s, z + h * s, r * s, mat, 18, rz=(rz or r) * s, ry=(ry or r) * s)
    tube = lambda pts, r, mat, n=9: g.tube([P(*t) for t in pts], [q * s for q in r] if isinstance(r, (list, tuple)) else r * s, mat, n)
    ball(-.02, .20, .40, c, .185, .17), ball(.24, .23, .20, c, .205, .17), ball(-.27, .22, .21, c, .21, .175)
    # neck: it bends towards us with the head
    cy, sy = math.cos(yaw), math.sin(yaw)
    tube([(.26, .28), (.37, .45, -.03 * sy), (.42, .60, -.09 * sy), (.43, .72, -.13 * sy)], [.170, .130, .100, .085], c, 13)
    k = 1.40                                                  # heads are a little too large: carved by somebody who liked them
    hx, hy, hz = .43, -.13 * sy, .74
    H = lambda f, l, h: (hx + (f * cy + l * sy) * k, hz + h * k, hy + (-f * sy + l * cy) * k)
    hb = lambda f, l, h, r, mat, rz=None: g.ball(*P(*H(f, l, h)), r * k * s, mat, 14, rz=(rz or r) * k * s, ry=r * k * s)
    ht = lambda pts, r, mat, n=8: g.tube([P(*H(*t)) for t in pts], [q * k * s for q in r] if isinstance(r, (list, tuple)) else r * k * s, mat, n)
    hb(.03, 0, -.01, .098, c), hb(.07, 0, -.06, .090, c)
    ht([(.0, 0, .0), (.10, 0, -.035), (.20, 0, -.125), (.275, 0, -.195)], [.090, .090, .066, .056], c, 14)
    hb(.285, 0, -.205, .060, c, .052)
    hb(.300, 0, -.222, .050, flat(shade(coat, -.16), .5), .036)
    chip = 'chip' in sp
    for sd_ in (-1, 1):
        if chip and sd_ == 1:                                 # an ear that met a trolley
            ht([(-.01, sd_ * .055, .06), (-.005, sd_ * .068, .105)], [.034, .028], c, 8), hb(-.005, sd_ * .068, .108, .026, flat('#e8cc98', .9), .008)
        else:
            ht([(-.01, sd_ * .055, .06), (-.005, sd_ * .070, .12), (0, sd_ * .072, .185)], [.034, .030, .006], c, 8)
            ht([(.018, sd_ * .060, .085), (.018, sd_ * .071, .14)], [.014, .006], flat('#c86a6a', .6), 6)
        e = H(.112, sd_ * .086, .012)                         # wild eyes; when the horse looks at you, so does the pupil
        ex, ey, ez = P(*e)
        g.ball(*P(*H(.100, sd_ * .078, .012)), .043 * k * s, flat('#4a2a28', .6), 14, rz=.047 * k * s)               # a dark rim, so that they show on a white horse too
        g.ball(ex, ey, ez, .036 * k * s, flat('#fff8e8', .15), 14, rz=.040 * k * s)
        ax, ay = F * sd_ * sy * .4 * (1 if yaw < 1 else .3), -sd_ * cy * .0 - 1.
        if yaw < .5:
            ax, ay = F * .45, -.9
        n = math.hypot(ax, ay)
        g.ball(ex + ax / n * .022 * k * s, ey + ay / n * .022 * k * s, ez - .004 * s, .023 * k * s, flat('#2a1420', .1), 12)
        g.ball(ex + ax / n * .040 * k * s - .006 * s, ey + ay / n * .042 * k * s, ez + .010 * k * s, .0075 * k * s, emit('#ffffff', 1.6, 1.2), 8)
        ht([(.060, sd_ * .092, .050), (.11, sd_ * .100, .066), (.150, sd_ * .080, .046)], [.006, .013, .006], m, 6)      # brow
        if lids is not None:
            lids.ball(ex, ey - .012 * k * s, ez, .044 * k * s, c, 14, rz=.046 * k * s)
            lids.tube([(ex - .034 * k * s, ey - .052 * k * s, ez - .010 * s), (ex, ey - .056 * k * s, ez - .024 * s), (ex + .034 * k * s, ey - .052 * k * s, ez - .010 * s)], .006 * k * s, ink, 5)
        hb(.330, sd_ * .026, -.195, .012, ink)
        hb(.045, sd_ * .096, -.015, .022, b)                  # rosette
        ht([(.045, sd_ * .094, -.02), (.13, sd_ * .082, -.09), (.20, sd_ * .066, -.13)], .009, tr, 5)
        tube([H(.205, sd_ * .064, -.14), (.42, .52, -.17 if sd_ < 0 else .10), (.26, .42, -.17 if sd_ < 0 else .12), (.06, .39, -.12)], .009, tr, 5)      # reins
    ring = lambda f, r, h, mat, w: ht([(f, r * math.cos(t), h + r * math.sin(t)) for t in (TAU * i / 14 for i in range(15))], w, mat, 5)
    ring(.205, .070, -.128, tr, .011), ring(.040, .101, -.012, tr, .010)
    ht([(.245, -.034, -.252), (.285, 0, -.262), (.245, .034, -.252)], .008, ink, 5)                                        # a mouth that knows
    for q in (-.016, 0, .016):
        hb(.318, q, -.247, .010, flat('#fff4dc', .3))
    hb(.112, 0, .036, .022, flat('#fff8ea', .4))              # star
    for i, q in enumerate((-.035, .0, .035)):                 # forelock
        ht([(-.02, q, .085), (.05, q * 1.3, .082), (.095, q * 1.6 + .01, .045)], [.026, .020, .005], m, 6)
    for i in range(9):                                        # the mane streams back
        t = i / 8
        a, h, q = .40 - .20 * t, .80 - .38 * t, -.13 * sy * (1 - t) - .02
        tube([(a, h, q), (a - .11, h + .03 - .05 * (i % 2), q - .05), (a - .21, h - .06, q - .07)], [.042, .038, .008], m, 7)
    for i in range(4):
        tube([(-.44, .30), (-.56, .38 - .03 * i), (-.68, .28 - .06 * i), (-.76 + .02 * i, .12 - .06 * i)], [.035, .048, .038, .006], m, 7)
    legs = [[(.32, .12), (.50, .10), (.52, -.10), (.44, -.17)], [(.24, .10), (.40, -.02), (.36, -.22), (.27, -.24)], [(-.32, .12), (-.44, -.04), (-.56, -.12), (-.64, -.24)], [(-.24, .10), (-.32, -.10), (-.45, -.20), (-.50, -.33)]]
    if gallop:
        legs = [[(.32, .12), (.46, .02), (.62, .00), (.70, -.09)], [(.26, .10), (.36, -.06), (.50, -.12), (.57, -.21)], [(-.30, .10), (-.24, -.10), (-.36, -.22), (-.30, -.33)], [(-.24, .10), (-.12, -.08), (-.24, -.20), (-.18, -.31)]]
    for i, L in enumerate(legs):
        q = (-.09, .09)[i % 2]
        tube([(a, h, q) for a, h in L], [.085, .047, .035, .031], c, 10)
        (a, h), (pa, ph) = L[-1], L[-2]
        n = math.hypot(a - pa, h - ph)
        ux, uz = (a - pa) / n, (h - ph) / n
        tube([(a, h, q), (a + ux * .055, h + uz * .055, q)], [.033, .043], ink, 10), tube([(a - ux * .03, h - uz * .03, q), (a + ux * .004, h + uz * .004, q)], .038, b, 10)
        if 'bandage' in sp and i == 0:
            for j in range(4):
                t = .10 + .22 * j
                w0, w1 = L[1], L[2]
                p0, p1 = (w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t), (w0[0] + (w1[0] - w0[0]) * (t + .20), w0[1] + (w1[1] - w0[1]) * (t + .20))
                tube([(*p0, q), (*p1, q)], .056 - .004 * (j % 2), flat(('#fbf6ec', '#e4dcd0')[j % 2], .9), 9)
    # saddle, cloth with a fringe, breast strap
    ball(-.03, .325, .20, sd, .085, .165), ball(-.18, .385, .060, sd, .080, .13), ball(.13, .385, .035, b, .06, .05)
    ball(-.03, .30, .150, tr, .105, .02, -.158), ball(-.03, .30, .10, sd, .07, .016, -.168), ball(-.03, .30, .036, b, None, .014, -.182)
    for i in range(11):
        a = -.21 + i * .036
        ball(a, .205 + .016 * abs(i - 5) / 5, .017, b if i % 2 else tr, .026, .010, -.172)
    tube([(.19, .40, -.10), (.235, .28, -.168), (.225, .12, -.150)], .015, tr, 6)
    tube([(.225, .24, -.16), (.36, .22, -.150), (.44, .24, -.06)], .015, tr, 6)
    if 'roses' in sp:
        for i in range(7):
            t = i / 6
            ball(.28 + .13 * t, .50 - .30 * t + .05 * math.sin(t * 3), .034, flat(('#e85a7a', '#fff0e0', '#f0a83a')[i % 3], .5), None, .026, -.155 + .03 * abs(t - .5))
    if 'plume' in sp:
        for i in range(3):
            ht([(-.02, .01 * (i - 1), .09), (-.06, .02 * (i - 1), .19), (-.13 - .02 * i, .03 * (i - 1), .25 - .02 * i)], [.012, .034, .012], flat((saddle, '#fff4e0', trim)[i], .8), 7)
    if 'spectacles' in sp:
        for sd_ in (-1, 1):
            c0 = H(.125, sd_ * .064, -.006)
            g.tube([P(c0[0] + .062 * math.cos(t), c0[1] + .062 * math.sin(t), c0[2] - .045) for t in (TAU * i / 14 for i in range(15))], .010 * s, flat('#1c1418', .3), 5)
        a0, a1 = H(.125, -.030, .0), H(.125, .030, .0)
        g.tube([P(a0[0], a0[1], a0[2] - .05), P(a1[0], a1[1], a1[2] - .05)], .009 * s, flat('#1c1418', .3), 5)
    if 'bandage' in sp:                                       # and one round the head, tied in a bow
        ring(.0, .108, .010, flat('#fbf6ec', .9), .024)
        hb(.0, -.05, .125, .030, flat('#fbf6ec', .9), .018), hb(.0, .05, .125, .030, flat('#fbf6ec', .9), .018)
    if 'scarf' in sp:
        for i in range(5):
            tube([(.33 + .022 * i, .50 + .035 * i, -.150), (.37 + .02 * i, .47 + .035 * i, -.165), (.47 + .012 * i, .50 + .03 * i, -.10)], .026, flat(('#c8302e', '#fff0d8')[i % 2], .95), 7)
    if 'bolt' in sp:
        g.slab([(p[0], p[2]) for p in (P(-.42, .30), P(-.30, .34), P(-.32, .25), P(-.22, .27), P(-.40, .12), P(-.36, .22), P(-.44, .21))][::F], y - .20 * s, y - .17 * s, flat('#f8d040', .35))
    if pole:
        n = 24
        g.tube([P(.02, .36 + (pole[1] - .36) * i / n) for i in range(n + 1)], [(.019 + .005 * (i % 2)) * s for i in range(n + 1)], b, 9)
        g.tube([P(.02, pole[0] + (.05 - pole[0]) * i / 9) for i in range(10)], [(.019 + .005 * (i % 2)) * s for i in range(10)], b, 9)
    if plate_at:
        o = card(plate(name, back), x + F * .20 * s, z + .145 * s, .50 * s, .142 * s, y=y - .215 * s, glow=.12, name='card sharp')
        return o


def pole_to(g, x, y, z0, z1):
    n = int((z1 - z0) / .07)
    g.tube([(x, y, z0 + (z1 - z0) * i / n) for i in range(n + 1)], [.027 + .008 * (i % 2) for i in range(n + 1)], fa.gilt(.10), 9)
    g.lathe([(.075, 0), (.08, .03), (.05, .06), (.04, .10)], x, y, z0, fa.gilt(.10), 12)


def tag12(g, x, y, z, back=False):
    """what is left of No. 12: her number in brass, and Birdie's opinion on a luggage label"""
    g.build()
    a = card(num12(back), x, z + .42, .36, .36, y=y - .06, glow=.15, name='card sharp')
    b = card(sold(back), x + (.02 if back else -.02), z, .66, .42, y=y - .075, glow=.12, rot=.05 if back else -.05, name='card sharp')
    return [a, b]


@art2d.cached
def num12(back=False, v=2):
    im, d = art(200, 200)
    d.ellipse((4, 4, 196, 196), fill='#5a3014'), d.ellipse((12, 12, 188, 188), fill='#f0c050'), d.ellipse((24, 24, 176, 176), fill='#ffe49a')
    d.text((100, 100), '12', font=art2d.font('AlfaSlabOne-Regular.ttf', 92), fill='#7a1824', anchor='mm')
    from PIL import ImageOps
    return ImageOps.mirror(im) if back else im


@art2d.cached
def sold(back=False, v=2):
    im, d = art(330, 210)
    d.polygon([(4, 40), (34, 4), (326, 4), (326, 206), (34, 206), (4, 170)], fill='#f4e8cc', outline='#6a4a34')
    d.ellipse((14, 92, 38, 116), fill='#6a4a34')
    for t, y, w, c in (('SOLD.', 60, 230, '#c8302e'), ('NOT BY ME.', 142, 250, '#2a2430')):
        d.text((184, y), t, font=art2d.fit(d, t, fa.BIRDIE, w, 78), fill=c, anchor='mm')
    from PIL import ImageOps
    return ImageOps.mirror(im) if back else im


# ================================================================================================= the ride
def places(ring):
    """(index, angle, who) of a ring as the game puts it when the disc has not turned yet"""
    ph, n = (PH_OUT, 10) if ring == 'out' else (PH_IN, 10)
    for i in range(n):
        yield i, math.radians(36 * i + ph), (OUTER[i] if ring == 'out' else INNER[i % 5])


S_OUT, S_IN, UP_OUT, UP_IN = 1.24, 1.02, .98, .86


def herd(K, lit):
    """all horses in their places: painted into the main picture; in `ride` only as a preview of what the game does"""
    k = 0
    for ring, r, s, up in (('out', R_OUT, S_OUT, UP_OUT), ('in', R_IN, S_IN, UP_IN)):
        for i, a, who in places(ring):
            x, y, z = E(r, a)
            g = G('horse')
            pole_to(g, x, y, ZP, Z_EAVE + .3)
            near = math.sin(a) > 0
            if who:
                k += 1
                yaw = (.35 + .15 * (i % 3)) if lit else (1.34 + .10 * (i % 3 - 1))
                h = up + (.10 * math.sin(i * 2.4 + 1) if lit else (.0, .09, -.06, .04, -.03)[i % 5])
                lids = G('lids') if who[0] == 'GUSTAV' and not lit else None
                steed(g, x, y, z + h, s, who, -1 if near else 1, yaw, i % 2, pole=None, lids=lids, plate_at=near)
                if lids:
                    with grab() as o:
                        lids.build()
                    u, v = U(x) - .53 * s * 28, SY(z + h + .74 * s, y)

                    def wink(j, o=o):
                        for q in o:
                            q.hide_render = j != 1
                    K.anim('wink', (u - 14, u + 16, v - 8, v + 12), 2, 5, wink, wait=[7, 15])
                g.build()
            else:
                g.build()
                with grab() as o:
                    tag12(G('tag'), x, y - .03, ZP + 1.35)
                if lit:
                    continue
                K.sprite('tag', 'sway', U(x), SY(ZP + 2.0, y), o, amp=4, speed=.9)


def deck_disc(g, r1, z, dark=1.):
    n = 40
    woods = [flat(shade(c, dark - 1.) if dark < 1 else c, .55) for c in ('#8a4a30', '#a05c38', '#7e4230', '#96542f')]
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        g.poly([E(20, a1, z), E(r1 - 9, a1, z), E(r1 - 9, a0, z), E(20, a0, z)], woods[(i * 7) % 4])
        g.poly([E(r1 - 9, a1, z), E(r1, a1, z), E(r1, a0, z), E(r1 - 9, a0, z)], flat(('#b87a38', '#7a2430')[i % 2], .5))
        g.poly([E(r1 - 48, a1, z + .004), E(r1 - 46, a1, z + .004), E(r1 - 46, a0, z + .004), E(r1 - 48, a0, z + .004)], flat('#d8a040', .5))


def platform(K, lit):
    """what does not turn: the foot of the ride with its gold panels"""
    g = G('foot')
    n = 48
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n
        if math.sin((a0 + a1) / 2) < -.1:
            continue
        m = fa.lum(('#8a2430', '#f0dcb0')[i % 2], .10 if lit else .02)
        r = R_DECK + 3
        g.poly([E(r, a1, .03), E(r, a0, .03), E(r, a0, ZP - .03), E(r, a1, ZP - .03)], m)
        for z0, z1, rr in ((0, .05, r + 2), (ZP - .05, ZP - .01, r + 1.5)):
            g.poly([E(rr, a1, z0), E(rr, a0, z0), E(rr, a0, z1), E(rr, a1, z1)], fa.gilt(.12 if lit else .03))
            g.poly([E(rr, a1, z1), E(rr, a0, z1), E(r - 4, a0, z1), E(r - 4, a1, z1)], fa.gilt(.10 if lit else .02))
        p = E(r + .6, (a0 + a1) / 2, ZP / 2)
        g.ball(*p, .045, fa.gilt(.2 if lit else .04), 8, ry=.02)
    deck_disc(g, R_DECK, ZP - .012, .9)
    g.build()


def drum(K, lit):
    """the middle: twelve mirrors under golden shells"""
    g = G('drum')
    gd, n = fa.gilt(.22 if lit else .05), 12
    red = fa.lum('#8a2430', .14 if lit else .03)
    for i in range(n):
        a0, a1 = TAU * (i - .5) / n + math.pi / 2, TAU * (i + .5) / n + math.pi / 2
        am = (a0 + a1) / 2
        if math.sin(am) < -.05:
            continue
        p = lambda t, z, r=R_DRUM: tuple(E(r, a0, z)[j] + (E(r, a1, z)[j] - E(r, a0, z)[j]) * (1 - t) for j in range(2)) + (z,)
        g.poly([p(0, ZP), p(1, ZP), p(1, 4.3), p(0, 4.3)], red)
        pic4(mirror(i, lit, 'SMILE.' if i == 0 else ''), [p(.12, .72, R_DRUM + 1), p(.88, .72, R_DRUM + 1), p(.88, 3.0, R_DRUM + 1), p(.12, 3.0, R_DRUM + 1)], .55 if lit else .10, 'mirror card sharp')
        g.tube([p(.10, .70, R_DRUM + 2), p(.10, 3.0, R_DRUM + 2)], .035, gd, 7), g.tube([p(.90, .70, R_DRUM + 2), p(.90, 3.0, R_DRUM + 2)], .035, gd, 7), g.tube([p(.08, .70, R_DRUM + 2), p(.92, .70, R_DRUM + 2)], .04, gd, 7)
        w = R_DRUM / 28 * 2 * math.sin(math.pi / n) * .40
        for k in range(9):                                    # the shell
            t = math.pi * k / 8
            c = .5 + .40 * math.cos(t)
            g.tube([p(.5, 3.0, R_DRUM + 2), p(c, 3.0 + .42 * math.sin(t), R_DRUM + 3)], [.02, .055], gd, 6)
        g.poly([p(0, ZP, R_DRUM + 1.5), p(1, ZP, R_DRUM + 1.5), p(1, .60, R_DRUM + 1.5), p(0, .60, R_DRUM + 1.5)], fa.lum(('#2f6a72', '#f0dcb0')[i % 2], .14 if lit else .03))
        g.tube([p(0, .62, R_DRUM + 2), p(1, .62, R_DRUM + 2)], .035, gd, 6)
        g.tube([p(0, ZP, R_DRUM + 2), p(0, 4.2, R_DRUM + 2)], .05, gd, 8)
        if lit:
            for k in range(5):
                q = p((k + .5) / 5, 3.62, R_DRUM + 3)
                g.lathe([(0, -.05), (.036, -.03), (.045, 0), (.02, .03)], *q, emit('#ffd890', 7, 2.8), 7, 'y')
    g.build()


def roof(K, lit):
    """scalloped boards with eight views of the sea and eight mirrors, gold shells between them, the striped roof with sixty years of dust"""
    g = G('ride roof')
    gd, n = fa.gilt(.20 if lit else .05), 16
    kk = .46 if lit else .035
    cols = (fa.lum('#b82a30', kk, .7), fa.lum('#f0dfb8', kk, .7))
    for i in range(32):                                       # the roof
        a0, a1 = TAU * i / 32, TAU * (i + 1) / 32
        am = (a0 + a1) / 2
        m = cols[i % 2]
        z = lambda t: Z_BOARD + (Z_TIP - Z_BOARD) * t ** 1.25
        for k in range(5):
            t0, t1 = k / 5, (k + 1) / 5
            q = [E((R_ROOF - 3) * (1 - t0), a1, z(t0)), E((R_ROOF - 3) * (1 - t0), a0, z(t0)), E((R_ROOF - 3) * (1 - t1), a0, z(t1)), E((R_ROOF - 3) * (1 - t1), a1, z(t1))]
            g.poly(q if k < 4 else q[:3], m)
    tip = E(0, 0, Z_TIP)
    g.lathe([(.32, -.1), (.36, 0), (.16, .10), (.10, .22), (.20, .34), (.20, .44), (.06, .56), (.03, .80), (0, .86)], *tip, gd, 18)
    for i in range(n):
        a0, a1 = TAU * (i - .5) / n + math.pi / 2, TAU * (i + .5) / n + math.pi / 2
        am = (a0 + a1) / 2
        if math.sin(am) < -.12:
            continue
        p = lambda t, z, r=R_ROOF: tuple(E(r, a0, z)[j] + (E(r, a1, z)[j] - E(r, a0, z)[j]) * (1 - t) for j in range(2)) + (z,)
        g.poly([p(0, Z_EAVE), p(1, Z_EAVE), p(1, Z_BOARD), p(0, Z_BOARD)], fa.lum('#7a2030', kk))
        zz = ((.05, Z_EAVE + .13), (.95, Z_EAVE + .13), (.95, Z_BOARD - .12), (.05, Z_BOARD - .12))
        if i % 2 == 0:
            pic4(seaview((i // 2 + 0) % 8), [p(t, z, R_ROOF + .8) for t, z in zz], .55 if lit else .05, 'view card sharp')
        else:                                                 # a mirror in a shell
            g.poly([p(t, z, R_ROOF + .6) for t, z in zz], fa.lum('#2f6a72', kk))
            c = lambda t, r=1.: p(.5 + .30 * r * math.cos(t), Z_EAVE + .30 + .56 * r * math.sin(t), R_ROOF + 1.4)
            for k in range(9):
                g.tube([p(.5, Z_EAVE + .26, R_ROOF + 1.2), c(math.pi * k / 8, 1.)], [.03, .06], gd, 6)
            q = [p(.5 + .17 * math.cos(t), Z_EAVE + .50 + .20 * math.sin(t), R_ROOF + 2.6) for t in (TAU * k / 18 for k in range(18))]
            g.poly(q, emit('#ffe0a0', 1.4, 1.1) if lit else flat('#b0a0c0', .1))
            g.tube(q + q[:1], .028, gd, 6)
        for z, r_ in ((Z_EAVE + .05, .050), (Z_BOARD - .03, .055)):
            g.tube([p(0, z, R_ROOF + 1), p(1, z, R_ROOF + 1)], r_, gd, 7)
        g.tube([p(0, Z_EAVE, R_ROOF + 1), p(0, Z_BOARD + .1, R_ROOF + 1)], .06, gd, 8)
        g.ball(*p(0, Z_BOARD + .18, R_ROOF + 1), .10, gd, 12)
        for k in range(3):                                    # scallops
            t0, t1 = k / 3, (k + 1) / 3
            q = [p(t0 + (t1 - t0) * (.5 + .5 * math.cos(t)), Z_EAVE + .02 - .20 * math.sin(t), R_ROOF + .4) for t in (math.pi * j / 8 for j in range(9))]
            g.poly(q[::-1], fa.lum(('#f0dcb0', '#b82a30')[(k + i * 3) % 2], kk))
            g.tube(q, .018, gd, 5)
        for k in range(5):                                    # crest: small shells along the top
            c0 = p((k + .5) / 5, Z_BOARD + .02, R_ROOF + .6)
            g.ball(c0[0], c0[1], c0[2] + .03, .075, gd, 10, ry=.03)
    g.build()
    if not lit:                                               # one has slipped
        return
    B = bulbs_of_roof()
    g = G('roof bulbs noink')
    for i, q in enumerate(B):
        g.lathe([(0, -.05), (.04, -.03), (.052, 0), (.02, .04)], *q, emit('#ffd287', 7, 3.0), 7, 'y')
    g.build()


def bulbs_of_roof():
    out = []
    for z, r in ((Z_EAVE + .05, R_ROOF + 3), (Z_BOARD - .03, R_ROOF + 3)):
        for i in range(61):
            a = math.pi * i / 60
            out.append(E(r, a, z))
    return out


def ride(K):
    lit = K.mood == 'ride'
    platform(K, lit)
    if not lit:
        drum(K, lit), roof(K, lit), herd(K, lit)
        g = G('disc noink')
        deck_disc(g, R_DECK - 1, ZP, .8)
        g.build()
        return
    with grab() as o:
        g = G('disc flat noink')
        deck_disc(g, R_DECK - 1, ZP)
        g.build()
    hang, K.second = studio(K)
    K.sprite('carousel', 'spin', CX, CY, o, speed=60, squash=Q, hang=hang)
    K.sprites[-1]['more']['name'] = 'carousel'                # the name the story knows it by (set_spin)
    with grab() as o:
        drum(K, lit)
    K.sprite('drum', 'still', CX, CY, o, z=2)
    with grab() as o:
        roof(K, lit)
    K.sprite('canopy', 'still', CX, 84, o, z=4)
    if FINAL:                                                 # bulbs that go out in turn, over the lit ones of the roof
        for k in range(3):
            with grab() as o:
                g = G('dead bulbs noink')
                for q in bulbs_of_roof()[k::3]:
                    g.lathe([(0, -.075), (.05, -.05), (.066, 0), (.03, .05)], *q, flat('#a8743a', .5), 7, 'y')
                g.build()
            K.sprite(f'run{k}', 'flicker', CX, 84, o, pattern='chase', step=k, steps=3, period=.9, z=4)
    else:
        herd(K, lit)
        for k in range(5):
            a = math.radians(20 + 72 * k)
            u, v = CX + 262 * math.cos(a), CY + 10 + 262 * .22 * math.sin(a)
            if math.sin(a) > -.2:
                pic4(points(k % 3), [(X(u + p), -13., Z(v + q, -13.)) for p, q in ((-46, 17), (46, 17), (46, -17), (-46, -17))], 0, 'points noink flat', veil(points(k % 3), 1.25))


def studio(K):
    """photographs the horses, the poles, the tag and the points of light one by one; returns what hangs on the disc (`hang` in room_life.gd)
    and what photographs everything with words a second time: `build` calls it last, so that nothing else changes its number"""
    n = [0]

    def shot(name, make):
        """builds make(g, x, y, z) with its foot (deck level) at (x, y = 0, z) and returns (file, pivot, density)"""
        x, z = X(STUDIO) + .8 * n[0] * 3, 1.
        n[0] += 1
        with grab() as o:
            make(x, 0., z)
        b = geo.bounds(o, pad=2)
        b = math.floor(b[0]), math.ceil(b[1]), math.floor(b[2]), math.ceil(b[3])
        K.sprite(name, 'still', U(x), SY(z, 0.), o, requires='only_for_the_ride')         # never shown where it stands: a4 has no such flag
        return dict(file=f'sp_{name}.webp', pivot=[round((U(x) - b[0]) * DEN, 1), round((SY(z, 0.) - b[2]) * DEN, 1)])

    def horse_(who, s, up, i):
        def make(x, y, z, back=True):
            g = G('horse')
            steed(g, x, y, z + up, s, who, 1, .35 + .15 * (i % 3), i % 2, back=back, pole=None)
            g.build()
        return make

    def pole_(x, y, z):
        g = G('pole')
        pole_to(g, x, y, z, z + Z_EAVE + .3 - ZP)
        g.build()

    def tag_(x, y, z, back=True):
        tag12(G('tag'), x, y, z + 1.35, back)

    def points_(k):
        def make(x, y, z):
            pic4(points(k), [(x + p, 0, z + q) for p, q in ((-1.64, -.62), (1.64, -.62), (1.64, .62), (-1.64, .62))], 0, 'points noink', veil(points(k), 1.25))
        return make
    out, again = [], []                                       # again: what is photographed a second time, with its words the right way round
    pt = [shot(f'points{k}', points_(k)) for k in range(3)]
    # a file has one pivot, so every picture hangs in a ring of its own with the other places left out
    for k in range(3):
        out.append(dict(files=[pt[k]['file']], pivot=pt[k]['pivot'], count=3, r=262, phase=20 + 40 * k, density=DEN, ring=True, edge=.6, shade=1., z_near=0, z_far=0, skip=[j for j in range(3) if j == (k + 1) % 3]))
    p = shot('pole', pole_)
    for r, ph, zn, zf in ((R_OUT, PH_OUT, 4, 0), (R_IN, PH_IN, 3, 1)):
        out.append(dict(files=[p['file']], pivot=p['pivot'], count=10, r=r, phase=ph, density=DEN, ring=True, edge=.9, shade=.6, z_near=zn, z_far=zf))
    for i, who in enumerate(OUTER):
        def me(name, make, i=i, **k):
            f = shot(name, make)
            again.append((len(out), name, make))
            out.append(dict(files=[f['file']], pivot=f['pivot'], count=10, skip=[j for j in range(10) if j != i], r=R_OUT, phase=PH_OUT, density=DEN, ring=True, edge=.45, shade=.58, z_near=4, z_far=0, **k))
        if who:
            me('horse%d' % i, horse_(who, S_OUT, UP_OUT, i), bob=[4, 3.0])
        else:
            me('tag12', tag_, unless='act4_done')
            me('horse12', horse_(('No. 12', '#e8b84a', '#fff0c8', '#a8283a', '#e88a9c', 'roses'), S_OUT, UP_OUT, 1), bob=[4, 3.0], requires='act4_done')
    for i, who in enumerate(INNER):
        make = horse_(who, S_IN, UP_IN, i + 1)
        f = shot('small%d' % i, make)
        again.append((len(out), 'small%d' % i, make))
        out.append(dict(files=[f['file']], pivot=f['pivot'], count=10, skip=[j for j in range(10) if j % 5 != i], r=R_IN, phase=PH_IN, density=DEN, ring=True, edge=.45, shade=.6, z_near=3, z_far=1, bob=[3.4, 2.6]))

    def second():
        for k, name, make in again:
            out[k]['right'] = shot(name + '_r', lambda x, y, z, make=make: make(x, y, z, False))
    return out, second


# ================================================================================================= the hall
IR = lambda: paint('#2f5a58', .5, .6, .6, **IRON)


def facet(g, p, b, p0, p1, n, lit, seed=0, rows=(.0, .75, 2.1, 3.5, 5.0, 7.2, 9.6), arch=True, glassy=True, bow=5.0):
    """one wall of iron (into g) and glass (into p) between two points of the ground, n panes wide"""
    ir, r = IR(), random.Random(seed)
    at = lambda t, z, o=0.: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - o, z)
    if lit:
        cs = [salt('#c0ccf0', '#40509c', .34, m, s_) for m, s_ in ((.35, 0.), (.55, 3.), (.75, 7.))]
    else:
        cs = [salt('#f0dcd4', '#eca47c', .62, m, s_) for m, s_ in ((.35, 0.), (.55, 3.), (.80, 7.))]
    tops = ('#e86a4a', '#e8b43a', '#4aa0a8', '#c85a8a')
    for i in range(n):
        for k in range(len(rows) - 1):
            q = [at(i / n, rows[k]), at((i + 1) / n, rows[k]), at((i + 1) / n, rows[k + 1]), at(i / n, rows[k + 1])]
            if k == 0:
                g.poly(q, paint('#6a3a40', .5, .5, .7))
            elif k == 3 and glassy:                           # coloured lights at the height of a rider's eyes
                p.poly(q, salt(hexmix(tops[(i + seed) % 4], '#ffffff', .15), hexmix(tops[(i + seed) % 4], '#40509c' if lit else '#eca47c', .35), .30 if lit else .55, .5, float(i)))
            elif r.random() < .035:
                g.poly(q, paint('#5a463e', .8, .5, .6))       # a pane that is a cupboard door now
            else:
                p.poly(q, r.choice(cs))
    for i in range(n + 1):
        w = .075 if i in (0, n) else .038
        g.tube([at(i / n, rows[0], .03), at(i / n, rows[-1], .03)], w, ir, 6)
    for k, z in enumerate(rows):
        g.tube([at(0, z, .04), at(1, z, .04)], .055 if k in (1, 4) else .032, ir, 6)
    if arch:                                                  # a wide iron bow under the roof with a curl at each foot
        z0 = bow
        if lit:                                               # the rows of bulbs that nobody has seen burn since '79
            m = 13 if n < 8 else 24
            for j in range(1, m):
                q = at(j / m, z0 + 1.9 * math.sin(math.pi * j / m) ** .8, .14)
                b.lathe([(0, -.05), (.045, -.03), (.055, 0), (.02, .04)], *q, emit(fa.BULB, 6, 2.2), 7, 'y')
        g.tube([at(j / 20, z0 + 1.9 * math.sin(math.pi * j / 20) ** .8, .06) for j in range(21)], .06, ir, 7)
        for k in range(1, n):
            t = k / n
            g.tube([at(t, z0, .05), at(t, z0 + 1.9 * math.sin(math.pi * t) ** .8, .05)], .03, ir, 6)
        for sd in (0, 1):
            g.tube([at(sd + (1 - 2 * sd) * (.03 + .06 * (1 - math.cos(t)) * (1 - t / 9)), z0 - .5 + .13 * math.sin(t) + .03 * t, .07) for t in (j * .5 for j in range(14))], .025, ir, 5)


def boards(g, u0, u1, y0, lit, c='#5f7f7c', dado='#3a4a58'):
    """wall of tongue-and-groove boards, painted eleven times, with a rail to lean on"""
    r = random.Random(int(u0))
    n = round((u1 - u0) / 5.6)
    ms = [paint(shade(c, q), .62, .45, .75, under='#c8b494') for q in (-.10, -.03, .02, .07)]
    ds = [paint(shade(dado, q), .62, .45, .8, under='#8a7a70') for q in (-.06, 0, .05)]
    for i in range(n):
        a, b = X(u0 + (u1 - u0) * i / n) + .006, X(u0 + (u1 - u0) * (i + 1) / n) - .006
        g.box(a, b, 0, .05, .98, Z(y0), r.choice(ms)), g.box(a, b, -.01, .05, .10, .98, r.choice(ds))
    g.box(X(u0), X(u1), .05, .10, 0, Z(y0), flat('#1c1826', .9))
    g.box(X(u0), X(u1), -.07, .04, .95, 1.03, wood('#8a5a3a')), g.box(X(u0), X(u1), -.05, .04, 0, .16, wood('#5a3a34'))
    g.box(X(u0), X(u1), -.10, .05, Z(y0) - .02, Z(y0) + .10, IR())


def hall(K):
    lit = K.mood == 'ride'
    K.pane = lit
    g = G('floor flat')
    c = '#75665f' if not lit else '#7c6050'
    g.quadz(X(-30), X(K.W + 30), D(402), 10.4, 0, pr.planking(c, 12., 0., .55))
    g.build()
    if lit:
        K.puddle(0, 218, K.W, 128, .13)
    d1 = 9.6
    g, p, b = G('hall'), G('panes noink flat'), G('bow bulbs noink')
    facet(g, p, b, (X(330), .02), (X(428), d1), 5, lit, 1)
    facet(g, p, b, (X(428), d1), (X(692), d1), 8, lit, 2)
    facet(g, p, b, (X(692), d1), (X(790), .02), 5, lit, 3)
    top = 3.62
    band = (top, 4.0, 5.2, 6.3, 7.7, 9.4)
    # the flat walls: glass above the boards, one bay of glass down to the floor, doors at both ends
    for i, (u0, u1, n) in enumerate(((120, 190, 4), (190, 260, 4), (260, 330, 4), (790, 870, 4), (870, 950, 4), (950, 1062, 6))):
        facet(g, p, b, (X(u0), .02), (X(u1), .02), n, lit, 5 + i, (top, 4.0, 5.6, 6.6, 7.6, 9.4), True, False)
    facet(g, p, b, (X(62), .02), (X(120), .02), 3, lit, 12, (0, .62, 1.9, 3.1, 3.62, 6.4, 9.4))
    for u0, u1 in ((-32, 62), (1062, 1152)):
        facet(g, p, b, (X(u0), .02), (X(u1), .02), 5, lit, int(u0) % 7, (top, 3.7, 5.6, 6.6, 7.6, 9.4), True, False)
    boards(g, 120, 330, 118, lit)
    boards(g, 942, 1062, 118, lit)
    n0 = len(g.v)                                             # the organ stands in a bay of its own, a metre deep
    boards(g, 796, 944, 118, lit)
    g.shift(0, 1.04, .36, n0)
    for u in (797, 943):
        g.box(X(u) - .07, X(u) + .07, .0, 1.05, 0, 3.62, IR())
    # columns where the walls of the hall meet: cast iron, a capital of waves, eleven coats of paint
    for u in (62, 120, 330, 790, 1062):
        x = X(u)
        g.lathe([(.17, 0), (.18, .10), (.12, .18), (.10, .30), (.085, 1.0), (.085, 3.2), (.12, 3.3), (.10, 3.38), (.17, 3.62), (.19, 3.70)], x, -.10, 0, IR(), 14)
        g.tube([(x, -.10, 3.7), (x, -.10, 9.4)], .075, IR(), 8)
        for sd in (-1, 1):
            g.tube([(x + sd * (.10 + .30 * t / 5), -.10, 3.75 + .55 * math.sin(t / 5 * 1.5)) for t in range(6)], .03, IR(), 5)
        g.tube([(x + .09 * math.cos(t), -.10 + .09 * math.sin(t), .4 + t * .035) for t in (i * .35 for i in range(60))], .014, fa.gilt(.05), 5)
    g.build()
    p.build()
    b.build()
    doors(K, -4, 62, lit, True)
    doors(K, 1062, 1124, lit, False)


def doors(K, u0, u1, lit, west):
    """double doors of iron and coloured glass; one leaf stands open"""
    g, gl, ir = G('doors'), G('panes noink flat'), IR()
    a, b, xm = X(u0), X(u1), X((u0 + u1) / 2)
    zt = 2.62
    g.box(*((a - 1.2, a) if west else (b, b + 1.2)), -.02, .05, 0, 3.62, paint('#3a4a58', .6, .5, .7)), g.box(b, b + .02, -.02, .05, 0, 3.62, ir)
    g.box(a, b, -.06, .06, zt, zt + .10, ir)
    m = salt('#c0ccf0', '#40509c', .34, .5) if lit else salt('#f0dcd4', '#eca47c', .55, .5)
    g.box(a, b, .0, .03, zt + .10, 3.62, paint('#3a4a58', .6, .5, .7))
    shut = (xm, b) if west else (a, xm)
    cs = ('#e86a4a', '#e8b43a', '#4aa0a8', '#c85a8a')
    p, q = shut
    g.box(p, q, -.03, .03, 0, .72, paint('#7a2a34', .5, .5, .7, under='#c8a070'))
    for i in range(3):
        x0, x1 = p + (q - p) * i / 3, p + (q - p) * (i + 1) / 3
        gl.poly([(x0, 0, .72), (x1, 0, .72), (x1, 0, 2.05), (x0, 0, 2.05)], m)
        gl.poly([(x0, 0, 2.05), (x1, 0, 2.05), (x1, 0, zt), (x0, 0, zt)], salt(cs[i], hexmix(cs[i], '#ffffff', .1), .3 if lit else .6, .5))
        g.box(x0 - .02, x0 + .02, -.04, .02, .72, zt, ir)
    for z in (.72, 1.40, 2.05):
        g.box(p, q, -.045, .02, z - .025, z + .025, ir)
    g.lathe([(0, -.05), (.05, -.04), (.05, 0)], p + .12 if west else q - .12, -.05, 1.05, brass(), 12, 'y')
    # the open leaf stands into the dark
    e = a if west else b
    g.box(e - .03, e + .03, .05, 1.1, 0, zt, ir)
    gl.poly([(e + (.035 if west else -.035), .1, .75), (e + (.035 if west else -.035), 1.05, .75), (e + (.035 if west else -.035), 1.05, zt - .1), (e + (.035 if west else -.035), .1, zt - .1)], m)
    # outside: boards, a rail, the dark
    o0, o1 = (a - 1., xm) if west else (xm, b + 1.)
    g.quadz(o0, o1, .06, 7., -.01, pr.planking('#5a5068', 12.))
    if west:
        for i in range(6):
            g.rod((o0, 3.4 + i * .001, .2 + i * .19), (o1, 3.4 + i * .001, .2 + i * .19), .02, flat('#2a2838', .8))
        g.box(xm - .75, xm - .67, 3.3, 3.4, 0, 1.4, flat('#2a2838', .8))
    else:
        pic4(outside(lit), [(xm - .02, 2.2, -.05), (xm + 1.55, 2.2, -.05), (xm + 1.55, 2.2, 3.5), (xm - .02, 2.2, 3.5)], 0, 'midway noink', veil(outside(lit), 1.15 if lit else .5))
    g.build()
    gl.build()
    if west:
        fa.hand_sign(K, ('NO LAMPS PAST HERE',), 53, 146, 3.35, .46, -.20, '#23365e', '#fff4dc', glow=.30 if lit else .16, seed=3, frame=wood('#6a4a34'))
        g = G('sign wires')
        for u in (12, 94):
            g.rod((X(u), -.19, Z(139, -.19)), (X(u + (4 if u < 50 else -4)), -.10, 3.62), .008, iron())
        g.build()
    else:
        fa.hand_sign(K, ('MIDWAY',), 1093, 126, 1.7, .40, -.07, '#7a2a34', '#ffe2a0', glow=.32 if lit else .15, seed=5)
    if west:
        geo.light('AREA', (xm - .5, 2.4, 2.8), 30, '#6a78d8' if lit else '#c88aa0', 1.2, (math.radians(10), 0, 0))
    else:
        geo.light('AREA', (xm + .5, 1.6, 2.5), 90 if lit else 26, '#ffc070' if lit else '#d890a0', 1.2, (math.radians(10), 0, 0))


@art2d.cached
def outside(lit, v=4):
    """what one sees of the Midway through the open leaf: stalls under sheets, or every bulb on"""
    from PIL import ImageDraw, ImageFilter
    W, H = 320, 720
    im, d = art(W, H, '#2c2a68' if lit else '#a87098')
    for y in range(420):
        t = y / 420
        a, b = (art2d_rgb('#1c2058'), art2d_rgb('#6a4a90')) if lit else (art2d_rgb('#5a4a98'), art2d_rgb('#f0a080'))
        d.line((0, y, W, y), fill=tuple(int(a[q] + (b[q] - a[q]) * t) for q in range(3)))
    d.rectangle((0, 560, W, H), fill='#6a4a48' if lit else '#6a5470')
    for x0, x1, y0, c1, c2 in ((130, 340, 250, '#d83a34', '#ffe8b8'), (-30, 150, 300, '#2f8a8a', '#ffe0a0')):
        if lit:
            d.rectangle((x0 + 8, y0 + 60, x1 - 8, 600), fill='#ffb050'), d.rectangle((x0 + 8, 470, x1 - 8, 600), fill=shade(c1, -.35)), d.rectangle((x0, 462, x1, 480), fill='#fff0c8')
            for i in range(5):
                a = x0 + 16 + i * (x1 - x0 - 24) / 5
                d.rounded_rectangle((a, 496, a + 24, 590), 10, fill=c2)
            n = 7
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                d.polygon([(a + 12, y0), (b + 6, y0), (b, y0 + 70), (a, y0 + 70)], fill=(c1, c2)[i % 2]), d.pieslice((a, y0 + 50, b, y0 + 90), 0, 180, fill=(c1, c2)[i % 2])
            for i in range(6):
                d.ellipse((x0 + 20 + i * 30, 400 + 14 * (i % 2), x0 + 44 + i * 30, 440 + 14 * (i % 2)), fill=('#e84a7a', '#fff0c0', '#4ab0a0')[i % 3])
        else:
            d.polygon([(x0, y0 + 40), ((x0 + x1) / 2, y0 - 10), (x1, y0 + 40), (x1 + 6, 610), (x0 - 6, 610)], fill='#cbb6d6')
            for i in range(6):
                x = x0 + (x1 - x0) * (i + .5) / 6
                d.line((x, y0 + 60, x + 6, 606), fill='#a08cc0', width=9)
            d.rectangle(((x0 + x1) / 2 - 34, 400, (x0 + x1) / 2 + 34, 430), fill='#f4e8d8')
    im = im.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(im)
    if lit:
        for i in range(12):
            x = 12 + i * 28
            y = 170 + 40 * math.sin(i / 11 * math.pi)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=('#ffe09a', '#ffc0a8', '#b8f0d0')[i % 3])
    return im


# ================================================================================================= x 62..330: the bay and the wall
RIB = ('#c8302e', '#2f6ab0', '#f0c040', '#2f8a5a', '#8a3a8a', '#e87a2c', '#f0e4d0')


def medal(g, u, y, i, r):
    x, z = X(u), Z(y)
    w = .115
    g.quad(x - .13, x + .155, z - .45, z + .13, -.002, flat('#486462', .95))                  # the paint behind it has kept its colour
    g.lathe([(.016, -.05), (.016, 0)], x, 0, z + .10, iron(), 6, 'y')
    c, c2 = RIB[i % 7], RIB[(i * 3 + 2) % 7]
    for k in range(3):
        a, b = x - w + 2 * w * k / 3, x - w + 2 * w * (k + 1) / 3
        g.box(a, b, -.034, -.024, z - .16, z + .10, cloth((c, c2, c)[k]))
    m = (brass(), fa.gilt(.10), steel())[i % 3]
    if i % 4 == 2:                                                                          # a star
        q = [(x + (.155 if k % 2 == 0 else .075) * math.sin(k * math.pi / 5), z - .27 + (.155 if k % 2 == 0 else .075) * math.cos(k * math.pi / 5)) for k in range(10)]
        g.slab(q[::-1], -.05, -.02, m)
    else:
        g.lathe([(0, -.05), (.09, -.05), (.10, -.065), (.13, -.065), (.14, -.045), (.14, -.02)], x, 0, z - .28, m, 20, 'y')
    g.ball(x, -.055, z - .28, .045, flat('#7a2a20', .4) if i % 5 == 0 else m, 10, ry=.02)


def wall(K):
    lit, off = K.mood == 'ride', K.state == 'belt_off'
    r = random.Random(11)
    # the bay of glass: do not feed
    fa.hand_sign(K, (('DO NOT FEED', 1.), ('THE HORSES.', 1.), ('THEY PRETEND', .72), ('TO BE HUNGRY.', .72)), 91, 178, 1.62, 1.06, -.06, '#f0e2c4', '#7a2430', '#23365e', glow=.10, drop=None, seed=8, frame=wood('#7a5238'), rot=.02)
    g = G('bay things')
    x = X(104)                                                                              # a bucket of carrots, all the same
    g.lathe([(.15, 0), (.20, .30), (.21, .30), (.21, .33), (.18, .33), (.15, .05)], X(83), -.16, 0, galv(), 16)
    for k in range(7):
        a = r.uniform(-.12, .12)
        g.tube([(X(83) + a, -.16 + r.uniform(-.06, .06), .26), (X(83) + a * 1.7, -.18, .44 + r.uniform(0, .08))], [.03, .036], flat('#e87a2c', .7), 7)
        g.leaves(X(83) + a * 1.8, -.18, .46, .05, .13, leaf(), 5, .05)
    # barbell under the bill, with a geranium's saucer on one end
    zb = .30
    g.rod((X(134), -.24, zb), (X(192), -.24, zb), .032, steel())
    for u in (138, 188):
        g.ball(X(u), -.24, zb, .27, paint('#2a2834', .35, .3, .4, coat=.4), 22)
    g.lathe([(.10, 0), (.13, .16), (.14, .16)], X(188), -.24, .56, paint('#b85a3a', .8, .2, .4), 14)
    g.leaves(X(188), -.24, .72, .16, .26, leaf('#4a8a4a', '#7ab060'), 40, .09)
    for k in range(6):
        g.ball(X(188) + r.uniform(-.13, .13), -.30, .90 + r.uniform(-.06, .10), .035, flat('#f04a4a', .5), 8)
    g.build()
    text('200', X(138), zb + .02, .13, flat('#f0e0c0', .5), y=-.515, ext=.004, name='text sharp'), text('200', X(188), zb + .02, .13, flat('#f0e0c0', .5), y=-.515, ext=.004, name='text sharp')
    g = G('frames')
    card(piano_bill(), X(160), Z(151.5), 1.36, 1.90, y=-.03, glow=.10, name='card sharp'), g.box(X(160) - .74, X(160) + .74, -.02, .0, Z(178.6), Z(124.4), wood('#5a3a2c'))
    # nineteen medals: nine in a row, two rows of five
    k = 0
    for u in [194 + 12.4 * i for i in range(9)]:
        medal(g, u, 130 + .8 * math.sin(u), k, r)
        k += 1
    for y in (150, 169):
        for i in range(5):
            medal(g, 261 + 8.6 * i, y + (.8 if i % 2 else -.4), k, r)
            k += 1
    # the photograph
    x, z = X(225), Z(166)
    g.box(x - .53, x + .53, -.04, .0, z - .63, z + .63, wood('#8a5a34')), g.box(x - .47, x + .47, -.045, -.03, z - .57, z + .57, flat('#f4ead4', .8))
    g.lathe([(.014, -.10), (.014, 0)], X(206), 0, Z(158), iron(), 6, 'y'), g.lathe([(.014, -.10), (.014, 0)], X(241), 0, Z(156), iron(), 6, 'y')
    card(bandphoto(), x, z, .90, 1.10, y=-.05, glow=.16, name='card sharp')
    g.rod((X(250), 0, Z(150)), (X(250), -.11, Z(149.4)), .018, brass()), g.ball(X(250), -.12, Z(149.2), .03, brass(), 8)
    if off:                                                                                 # moth balls
        g.ball(X(250), -.09, Z(156), .055, flat('#f4f0f4', .9), 10), g.rod((X(250), -.09, Z(149)), (X(250), -.09, Z(155)), .006, iron())
        g.quad(X(243), X(247.8), Z(196), Z(156), -.003, flat('#486462', .95))
    else:
        belt(g)
        with grab() as o:
            jacket()
        K.sprite('jacket', 'sway', 250, 149.6, o, amp=1.1, speed=.55)
    g.build()
    # nine calendars, nine summers
    g = G('calendars')
    for i in range(9):
        u, y = 304.2 + (i % 3) * 8.7, 134 + (i // 3) * 13.6
        rot = r.uniform(-.05, .05)
        if i == 7:
            continue
        card(calendar(i), X(u), Z(y), .30, .40, y=-.012 - .003 * i, glow=.05, rot=rot, name='card sharp')
        g.ball(X(u), -.04, Z(y - 5), .012, iron(), 6)
    g.build()
    with grab() as o:
        card(calendar(7), X(312.9), Z(161.2), .30, .40, y=-.04, glow=.05, name='card sharp')
    K.sprite('leaf7', 'sway', 312.9, 156, o, amp=5, speed=1.25)
    fa.hand_sign(K, ('TOMORROW',), 311, 124.5, 1.06, .25, -.03, '#f6ead0', '#8a1c24', glow=.14, seed=2, drop=None, pad=.02, frame=wood('#7a5238'))
    # pans for the rain, one per hole in the roof
    g = G('pans')
    for u, q, c in ((258, .20, '#c8d0d8'), (277, .16, '#d8604a'), (292, .13, '#e8c04a')):
        g.lathe([(q * .8, 0), (q, .14), (q + .02, .14), (q + .02, .16), (q * .92, .15), (q * .75, .02)], X(u), -.20, 0, paint(c, .3, .3, .4, metal=.3), 18)
        g.lathe([(0, .11), (q * .9, .11)], X(u), -.20, 0, flat('#7a8ac0' if lit else '#c89a98', .08), 16)
        g.box(X(u) + q, X(u) + q + .22, -.215, -.185, .12, .145, iron())
    g.build()
    K.add_ambient('drip', 277, 70, w=2, h=140, rate=.35)


def belt(g):
    """the champion's: red leather, five gold plates, and it hangs exactly where one would like to look"""
    y = lambda t: 159.0 + 9.5 * 4 * t * (1 - t) + 2.6 * (1 - t) - 2.4 * t
    u = lambda t: 203.5 + 38.5 * t
    lea, gd = paint('#a82430', .5, .2, .4, under='#5a1820'), fa.gilt(.18)
    P = [(X(u(t)), Z(y(t))) for t in (i / 20 for i in range(21))]
    g.slab([(a, b - .15) for a, b in P] + [(a, b + .15) for a, b in P[::-1]], -.115, -.085, lea)
    for sd in (-.13, .13):
        g.tube([(a, -.12, b + sd) for a, b in P], .010, flat('#f0c860', .5), 5)
    for t, rx, rz in ((.5, .34, .27), (.18, .13, .15), (.82, .13, .15), (.33, .06, .10), (.67, .06, .10)):
        a, b = X(u(t)), Z(y(t))
        g.ball(a, -.12, b, rx, gd, 24, rz=rz, ry=.035)
        if rx > .1:
            g.tube([(a + rx * .84 * math.cos(q), -.150, b + rz * .84 * math.sin(q)) for q in (TAU * j / 24 for j in range(25))], .012, flat('#8a5a1c', .4), 5)
    a, b = X(u(.5)), Z(y(.5))
    for sd in (-1, 1):                                                                      # a small flexed arm would be vain: it is a piano
        g.box(a - .13, a + .13, -.172, -.15, b - .02, b + .07, flat('#5a2a1c', .4))
        g.box(a + sd * .10 - .015, a + sd * .10 + .015, -.170, -.15, b - .11, b - .02, flat('#5a2a1c', .4))


def jacket():
    """rose satin with a white zip, on a hook since '69, moth balls in its pockets"""
    g = G('jacket')
    x, y0, zt = X(249.6), -.10, Z(152.5)
    sat, dark_, cr = fa.lum('#f0628e', .16, .2), fa.lum('#c03a68', .12, .3), fa.lum('#fff0ec', .16, .6)
    P = lambda *q: [(x + a, zt + b) for a, b in q]
    g.slab(P((-.15, -.92), (.15, -.92), (.17, -.45), (.13, -.02), (.05, .02), (-.05, .02), (-.13, -.02), (-.17, -.45)), y0 - .03, y0 + .03, sat)
    for sd in (-1, 1):                                        # sleeves with a white stripe
        g.tube([(x + sd * .13, y0 - .01, zt - .07), (x + sd * .205, y0 - .04, zt - .36), (x + sd * .215, y0 - .05, zt - .74)], [.062, .060, .050], sat, 9)
        g.tube([(x + sd * .150, y0 - .068, zt - .07), (x + sd * .222, y0 - .098, zt - .36), (x + sd * .228, y0 - .100, zt - .72)], .012, cr, 5)
        g.tube([(x + sd * .215, y0 - .05, zt - .74), (x + sd * .215, y0 - .05, zt - .80)], .054, cr, 9)
        g.tube([(x + sd * .06, y0 - .045, zt - .60), (x + sd * .11, y0 - .045, zt - .50)], .008, dark_, 5)
        g.tube([(x + sd * .02, y0 - .04, zt - .06), (x + sd * .06, y0 - .03, zt + .02), (x, y0 + .01, zt + .05)], .026, cr, 6)
        g.tube([(x + sd * .05, y0 - .040, zt - .14), (x + sd * .07, y0 - .040, zt - .40)], .014, dark_, 5)
    g.box(x - .155, x + .155, y0 - .045, y0 + .035, zt - .98, zt - .91, cr), g.rod((x, y0 - .042, zt - .06), (x, y0 - .042, zt - .92), .010, cr)
    g.tube([(x, y0, zt), (x + .02, y0, Z(150.6)), (x, y0, Z(149.4))], .010, steel(), 5)
    g.build()


# ================================================================================================= x 330..400: where she sleeps
def bed(K):
    lit = K.mood == 'ride'
    g = G('camp bed')
    a, b, d0, d1, h = X(343), X(396), -.12, .62, .44
    wd = wood('#a87848')
    for x in (a + .12, (a + b) / 2, b - .12):
        for sd in (-1, 1):
            g.rod((x - sd * .17, d0, 0), (x + sd * .17, d0, h - .04), .022, wd), g.rod((x - sd * .17, d1, 0), (x + sd * .17, d1, h - .04), .022, wd)
    g.box(a, b, d0 - .02, d0 + .03, h - .06, h, wd), g.box(a, b, d1 - .03, d1 + .02, h - .06, h, wd)
    g.box(a + .02, b - .02, d0 + .01, d1, h, h + .10, cloth('#f0e8dc'))
    bl = cloth('#3a5a8a')
    g.box(a + .52, b - .01, d0 - .03, d1 + .01, h - .16, h + .13, bl)                       # corners like a knife
    g.box(a + .52, a + .70, d0 - .034, d1 + .01, h - .16, h + .136, cloth('#f0e8dc'))
    for k in range(3):
        g.box(a + .95 + k * .30, a + 1.03 + k * .30, d0 - .036, d1 + .01, h - .16, h + .137, cloth(('#c8302e', '#f0c040', '#c8302e')[k]))
    g.ball(a + .27, .25, h + .17, .23, cloth('#fbf4e8'), 18, rz=.10, ry=.28)
    # slippers, side by side, toes to the front
    for k in (0, 1):
        x = X(373) + k * .16
        g.ball(x, -.36, .05, .062, cloth('#d86a8a'), 12, rz=.05, ry=.15), g.ball(x, -.48, .09, .035, flat('#fff4ec', .9), 8)
    # crate with the ring and the kettle, an alarm clock, a lamp that has been trimmed
    cx = X(316)
    g.box(cx - .20, cx + .20, -.42, -.09, 0, .50, wood('#8a6444')), g.box(cx - .21, cx + .21, -.435, -.42, .33, .43, wood('#a87c54')), g.box(cx - .21, cx + .21, -.435, -.42, .10, .20, wood('#a87c54'))
    g.lathe([(.12, 0), (.12, .03), (.09, .03), (.09, .07)], cx - .06, -.25, .50, iron(), 14)
    kt = paint('#4a90a8', .25, .3, .4, under='#e8e0d0', coat=.5)
    g.lathe([(.13, 0), (.155, .05), (.14, .14), (.08, .20), (0, .22)], cx - .06, -.25, .57, kt, 20), g.ball(cx - .06, -.25, .81, .022, flat('#1c1418'), 8)
    g.tube([(cx + .07, -.25, .64), (cx + .15, -.25, .70), (cx + .17, -.25, .77)], [.03, .022, .017], kt, 8)
    g.tube([(cx - .16, -.25, .72), (cx - .15, -.25, .88), (cx - .06, -.25, .93), (cx + .03, -.25, .88), (cx + .04, -.25, .72)], .013, iron(), 6)
    g.build()
    g = G('ring noink')
    g.ring(cx - .06, -.25, .555, .07, .09, -.27, -.25, emit('#ff7a3a', 5, 2.4), 12) if hasattr(g, 'ring') else None
    g.build()
    K.add_ambient('steam', U(cx + .17), SY(.80, -.25), w=3, h=4, rate=1.)
    # lamp on the facet's rail: the only one that burns before the ride does
    g = G('storm lamp')
    lx, lz = X(338), Z(150, -.12)
    g.rod((X(330), -.10, lz + .30), (lx, -.20, lz + .30), .016, iron()), g.lathe([(.07, .0), (.08, .03), (.05, .06)], lx, -.20, lz - .05, brass(), 12), g.lathe([(.07, 0), (.03, .07), (0, .08)], lx, -.20, lz + .19, brass(), 12)
    g.lathe([(.05, 0), (.075, .08), (.05, .18)], lx, -.20, lz + .01, emit('#ffb860', 4, 2.2), 12)
    g.build()
    geo.light('POINT', (lx + .02, -.42, lz + .06), 26 if not lit else 16, '#ffae58', .08)
    K.glow(U(lx), 150, 40, '#ffb060', .20 if not lit else .10, 'flame')


# ================================================================================================= x 728..795: how one gets on
def lever(K):
    lit = K.mood == 'ride'
    g = G('lever')
    # the boot one has to be taller than
    g.rod((X(737), -.06, 0), (X(737), -.06, 1.0), .025, wood('#8a5a3a')), g.box(X(737) - .22, X(737) + .22, -.14, .06, 0, .06, wood('#6a4a34'))
    card(boot(), X(737), 1.12, .56, .90, y=-.09, glow=.10, name='card sharp')
    # lever: cast stand, a quadrant with three notches, a handle worn bright
    x = X(761)
    gr, gd = paint('#2a5a4a', .4, .4, .5, under='#8a4a30', coat=.3), fa.gilt(.12)
    g.lathe([(.26, 0), (.27, .06), (.16, .12), (.11, .30), (.10, .72), (.15, .78)], x, -.02, 0, gr, 18)
    g.ring(x, 0, .80, .24, .34, -.08, .02, gr, 28, 0, math.pi), g.ring(x, 0, .80, .335, .355, -.09, .03, gd, 28, 0, math.pi)
    a = math.radians(58 if lit else 142)
    g.tube([(x, -.11, .80), (x + .74 * math.cos(a), -.11, .80 + .74 * math.sin(a))], [.034, .024], steel(), 9)
    g.ball(x + .78 * math.cos(a), -.11, .80 + .78 * math.sin(a), .065, paint('#c8302e', .3, .5, .2, under='#e8c890', coat=.6), 14)
    g.lathe([(0, -.13), (.08, -.12), (.09, -.08)], x, 0, .80, gd, 14, 'y')
    g.rod((x, .10, 0), (x, .10, 1.75), .022, iron())
    g.build()
    card(speeds(), x, 1.92, .92, .50, y=.04, glow=.24 if lit else .12, name='card sharp')
    # the box for the tokens
    g = G('ticket box')
    x = X(783)
    g.box(x - .10, x + .10, -.12, .08, 0, .80, wood('#6a2a30')), g.box(x - .20, x + .20, -.20, .16, .80, 1.24, paint('#c8302e', .35, .4, .4, under='#e8c890', coat=.3))
    g.box(x - .22, x + .22, -.22, .18, 1.24, 1.28, gd), g.box(x - .22, x + .22, -.22, .18, .78, .82, gd), g.box(x - .07, x + .07, -.215, -.195, 1.14, 1.165, flat('#1c1418'))
    g.lathe([(.02, 1.28), (.11, 1.31), (.13, 1.42), (.10, 1.52), (.09, 1.52)], x, -.02, 0, glass('#e8f0f0', .2, .03, .1), 18)
    for k in range(9):
        g.lathe([(0, .012), (.035, .012), (.035, 0)], x + random.Random(k).uniform(-.05, .05), -.02 + .02 * (k % 3 - 1), 1.30 + .013 * k, gd, 10)
    g.build()
    card(one(), x, 1.00, .36, .26, y=-.206, glow=.15, name='card sharp')


@art2d.cached
def speeds(v=2):
    im, d = art(460, 250)
    d.pieslice((4, 6, 456, 480), 180, 360, fill='#f6e6c0', outline='#7a2430', width=8)
    for i, (t, x, y, a, w) in enumerate((('SLOW', 78, 168, 52, 110), ('WALTZ', 230, 66, 0, 140), ('HOLD ON', 384, 168, -52, 130))):
        q, e = art(200, 70)
        e.text((100, 35), t, font=art2d.fit(e, t, fa.BIRDIE, w, 50), fill=('#2a6a5a', '#7a2430', '#c8302e')[i], anchor='mm')
        q = q.rotate(a, expand=True)
        im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
    d.ellipse((190, 196, 270, 276), fill='#7a2430')
    return im


@art2d.cached
def one(v=1):
    im, d = art(260, 188, '#fff0cc')
    d.rectangle((5, 5, 254, 182), outline='#7a2430', width=6)
    for t, y, w in (('1 TOKEN', 50, 210), ('1 HORSE', 100, 210), ('NO SHARING', 148, 200)):
        d.text((130, y), t, font=art2d.fit(d, t, fa.BIRDIE, w, 46), fill='#7a2430', anchor='mm')
    return im


# ================================================================================================= x 800..940: the organ
def poses(K, name, region, makes, fps, play=True, **more):
    """one group of objects per pose, only one of them is seen"""
    groups = []
    for m in makes:
        with grab() as o:
            m()
        groups.append(o)

    def fn(i):
        for j, o in enumerate(groups):
            for q in o:
                q.hide_render = j != i
    if play:
        K.anim(name, region, len(makes), fps, fn, **more)
    else:
        fn(0)


def organ(K):
    lit = K.mood == 'ride'
    k = .16 if lit else .03
    g = G('organ')
    cream, red, blue, gd = fa.lum('#f0dcb4', k), fa.lum('#b02a34', k), fa.lum('#2a6a7a', k), fa.gilt(.20 if lit else .05)
    a, b, xm = X(801), X(939), X(870)
    zt = lambda y, d=0.: Z(y, d)
    g.box(a, b, -.10, 1.0, 0, .12, wood('#5a3a30')), g.box(a + .04, b - .04, -.04, 1.0, .12, 1.02, cream), g.box(a, b, -.12, 1.0, 1.02, 1.10, gd)
    for x0, x1, c in ((a + .16, a + 1.30, red), (xm - .86, xm + .86, blue), (b - 1.30, b - .16, red)):
        g.box(x0, x1, -.06, -.03, .24, .92, c)
        g.tube([(x0, -.07, .24), (x1, -.07, .24), (x1, -.07, .92), (x0, -.07, .92), (x0, -.07, .24)], .022, gd, 6)
    # back boards of the three towers, scrolls, crowns
    for x0, x1, top in ((a + .06, a + 1.42, 3.28), (xm - .92, xm + .92, 3.30), (b - 1.42, b - .06, 3.28)):
        xc, w = (x0 + x1) / 2, (x1 - x0) / 2
        g.box(x0, x1, .30, .9, 1.10, top - .32, blue)
        g.slab([(x0, top - .32), (x1, top - .32)] + [(xc + w * math.cos(t), top - .32 + .46 * math.sin(t)) for t in (math.pi * j / 14 for j in range(1, 14))], .30, .9, red)
        g.tube([(xc + (w + .02) * math.cos(t), .26, top - .32 + .48 * math.sin(t)) for t in (math.pi * j / 16 for j in range(17))], .055, gd, 8)
        for sd in (-1, 1):
            g.box(xc + sd * w - .055, xc + sd * w + .055, .02, .5, 1.10, top - .30, cream), g.ball(xc + sd * w, .10, top - .24, .085, gd, 12)
            for z in (1.2, 1.9, 2.6):
                g.tube([(xc + sd * w - .05, .0, z + .06 * j) if j % 2 else (xc + sd * w + .05, .0, z + .06 * j) for j in range(5)], .010, gd, 5)
    # pipes y 120 to 190; three came from the kitchen: a rain pipe, a rolling pin's box, a milk bottle on a stick
    odd = {2: 'rain', 9: 'gap', 12: 'bottle'}
    n = 0
    for x0, x1, up in ((a + .16, a + 1.32, 1), (b - 1.32, b - .16, -1)):
        for i in range(7):
            x = x0 + (x1 - x0) * (i + .5) / 7
            t = abs(i - 3) / 3
            h = 1.95 - .55 * t + .08 * (i % 2)
            kind = odd.get(n)
            if kind == 'gap':
                g.rod((x, .16, 1.10), (x, .16, 1.30), .03, iron())
            elif kind == 'rain':
                g.tube([(x, .16, 1.12), (x, .16, 1.12 + h - .15), (x + .05, .08, 1.12 + h)], .062, galv(), 10), g.box(x - .08, x + .08, .08, .24, 1.9, 1.95, iron())
            elif kind == 'bottle':
                g.rod((x, .16, 1.10), (x, .16, 1.9), .03, wood('#a87848')), g.lathe([(.065, 0), (.07, .22), (.035, .34), (.038, .40)], x, .16, 1.9, flat('#e8f4ec', .12), 14)
            else:
                g.lathe([(.02, 0), (.066, .16), (.066, h), (.058, h), (.058, h - .1)], x, .16, 1.10, metal('#e0c074' if i % 2 else '#d8d4dc', .25, .08, .3), 14)
                g.box(x - .032, x + .032, .085, .10, 1.32, 1.38, flat('#1c1418'))
            n += 1
    # the niche of the conductor
    g.box(xm - .62, xm + .62, .22, .30, 1.10, 2.55, flat('#1e2450' if not lit else '#2a3a8a', .9))
    for i in range(9):
        t = i / 8
        g.tube([(xm - .62 + 1.24 * t, .20, 1.10), (xm - .60 + 1.20 * t, .18, 2.0), (xm - .50 + 1.0 * t, .20, 2.50)], .045, cloth('#7a1c34'), 6) if i in (0, 1, 7, 8) else None
    g.lathe([(.26, 0), (.28, .05), (.20, .10), (.20, .16), (.26, .20)], xm, .0, 1.10, gd, 18)
    # drums below
    for x, rr, c in ((a + .73, .30, '#f4ead4'), (b - .73, .30, '#f4ead4')):
        g.lathe([(0, -.10), (rr, -.10), (rr + .02, -.08)], x, -.05, .58, fa.lum(c, k), 24, 'y'), g.ring(x, 0, .58, rr, rr + .05, -.18, -.02, gd, 26)
    # the box with the roll: the lid nobody can open
    x = X(921)
    g.box(X(906), X(937), -.34, -.10, .92, 1.22, wood('#7a4a30')), g.box(X(905), X(938), -.36, -.10, 1.22, 1.27, metal('#9a6a4a', .6, .9, .6))
    g.lathe([(.075, 0), (.085, .03), (.075, .12), (.02, .16), (.012, .30)], X(915), -.22, 1.27, paint('#c8302e', .3, .3, .4, coat=.4), 14), g.tube([(X(915), -.22, 1.56), (X(915) + .10, -.22, 1.64)], .010, steel(), 5)
    g.tube([(X(932), -.23, 1.27), (X(934), -.26, 1.45)], .018, wood('#a87848'), 6), g.box(X(934) - .06, X(934) + .06, -.29, -.23, 1.44, 1.52, steel())
    g.build()
    card(drumhead('THE'), a + .73, .58, .50, .50, y=-.165, glow=.1, name='card sharp')
    card(nightingale(), xm, Z(130.5, -.02), 1.86, .46, y=.02, glow=.50 if lit else .16, name='card sharp')
    card(tunes(), xm, .58, 1.62, .56, y=-.075, glow=.30 if lit else .10, name='card sharp')
    card(rust(), X(921), 1.07, .92, .22, y=-.345, glow=.12, name='card sharp')
    conductor(K, xm, 1.30, lit)
    # sticks on the drums
    sx = b - .73

    def stick(t):
        def make():
            g = G('stick')
            for sd in (-1, 1):
                h = t if sd < 0 else 1 - t
                g.rod((sx + sd * .30, -.30, .98), (sx + sd * (.10 + .10 * h), -.26, .66 + .22 * h), .016, wood('#d8a868')), g.ball(sx + sd * (.10 + .10 * h), -.26, .66 + .22 * h, .032, flat('#fff0d8'), 8)
            g.build()
        return make
    poses(K, 'sticks', (U(sx) - 13, U(sx) + 13, 184, 208), [stick(t) for t in (0., .5, 1.)], 7, lit, mode='pingpong')
    if lit:
        fa.bulb_row(K, [[(xm + .94 * math.cos(math.pi - t), -.0, 2.98 + .52 * math.sin(t)) for t in (math.pi * j / 20 for j in range(21))]], .15, 'organbulbs', True, period=1.2)
        geo.light('POINT', (xm, -.55, 2.5), 46, '#ffc878', .15), geo.light('POINT', (a + .7, -.5, 2.9), 26, '#ffb860', .15), geo.light('POINT', (b - .7, -.5, 2.9), 26, '#ffb860', .15)
        K.glow(870, 150, 60, '#ffc070', .16)


@art2d.cached
def nightingale(v=2):
    """the A fell off long ago; she painted a new one"""
    im, d = art(840, 208)
    d.rounded_rectangle((4, 4, 836, 204), 60, fill='#5a2030', outline='#f0c050', width=12)
    f = art2d.fit(d, 'NIGHTINGALE', fa.OLD, 720, 120)
    w = d.textlength('NIGHTINGALE', font=f)
    x = 420 - w / 2
    for i, q in enumerate('NIGHTINGALE'):
        if q == 'A' and i == 8:
            d.text((x + 2, 108), 'A', font=art2d.font(fa.BIRDIE, int(f.size * .92)), fill='#ffffff', anchor='lm')
            x += d.textlength('A', font=f) + 4
            continue
        d.text((x, 104), q, font=f, fill='#ffd880', anchor='lm')
        x += d.textlength(q, font=f)
    return im


@art2d.cached
def tunes(v=1):
    im, d = art(640, 220)
    for t, y, w, c in (('PLAYS TWELVE TUNES', 70, 580, '#ffe2a0'), ('KNOWS NINE', 158, 380, '#fff4dc')):
        d.text((320, y), t, font=art2d.fit(d, t, fa.OLD, w, 84), fill=c, anchor='mm')
    return im


@art2d.cached
def rust(v=1):
    im, d = art(420, 100, '#f0e2c4')
    d.text((210, 50), 'STUCK SINCE MARCH', font=art2d.fit(d, 'STUCK SINCE MARCH', fa.BIRDIE, 384, 60), fill='#7a2430', anchor='mm')
    return im


@art2d.cached
def drumhead(t='', v=2):
    im, d = art(240, 240)
    d.ellipse((2, 2, 238, 238), fill='#f4ead4')
    d.ellipse((62, 74, 168, 158), fill='#8a5a3a'), d.polygon([(150, 96), (214, 78), (160, 124)], fill='#8a5a3a'), d.polygon([(70, 104), (32, 92), (66, 122)], fill='#e8a83a'), d.ellipse((82, 94, 94, 106), fill='#fff'), d.ellipse((86, 97, 93, 104), fill='#111')
    d.line((112, 156, 108, 190), fill='#e8a83a', width=6), d.line((130, 156, 134, 190), fill='#e8a83a', width=6)
    for i in range(3):
        d.ellipse((20 + i * 12, 40 - i * 8, 34 + i * 12, 52 - i * 8), fill='#2a2430'), d.line((32 + i * 12, 46 - i * 8, 32 + i * 12, 16 - i * 4), fill='#2a2430', width=4)
    return im


def conductor(K, x, z, lit):
    """carved from one piece of lime, in a red coat; he lost his left arm in a storm and has never missed a beat since"""
    g = G('conductor')
    red, skin, bl = paint('#c8302e', .35, .3, .2, under='#e8c890', coat=.4), paint('#f0c8a0', .4, .3, .2, under='#c89a60'), paint('#23305a', .4, .3, .2, under='#e8c890')
    y, gd = -.02, fa.gilt(.15)
    for sd in (-1, 1):
        g.tube([(x + sd * .07, y, z), (x + sd * .06, y, z + .36)], [.055, .075], paint('#f4ead4', .4, .3, .2), 9), g.ball(x + sd * .07, y - .05, z + .02, .06, flat('#1c1418', .2), 10, rz=.035, ry=.09)
    g.lathe([(.12, 0), (.17, .05), (.14, .22), (.185, .42), (.15, .50), (.05, .53)], x, y, z + .32, red, 18)
    for k in range(4):
        g.ball(x, y - .165 + .012 * k * (k % 2), z + .44 + .09 * k, .020, gd, 8)
    for sd in (-1, 1):
        g.ball(x + sd * .18, y, z + .76, .065, gd, 10, rz=.035)
    g.tube([(x + .19, y, z + .74), (x + .235, y - .02, z + .60)], [.055, .048], red, 9), g.ball(x + .238, y - .02, z + .585, .046, flat('#e8c890', .9), 9, rz=.014)      # the arm that is not there
    g.ball(x, y, z + .98, .125, skin, 18, rz=.145)
    g.tube([(x - .07, y - .118, z + .935), (x, y - .14, z + .952), (x + .07, y - .118, z + .935)], [.008, .026, .008], flat('#4a2a1c', .6), 7)
    for sd in (-1, 1):
        g.ball(x + sd * .045, y - .112, z + 1.00, .016, flat('#1c1418', .2), 8), g.ball(x + sd * .075, y - .09, z + .955, .024, flat('#e87a6a', .6), 8, ry=.012)
    g.lathe([(.135, 0), (.135, .03), (.12, .03), (.13, .17), (.14, .18), (0, .19)], x, y, z + 1.06, bl, 18), g.lathe([(.128, .03), (.130, .06)], x, y, z + 1.06, gd, 18), g.ball(x, y - .10, z + 1.27, .035, flat('#fff4e0', .8), 8, rz=.08)
    g.build()

    def arm(t):
        def make():
            g = G('arm')
            sh = (x - .19, y - .02, z + .75)
            el = (x - .34 - .03 * t, y - .10, z + .62 + .12 * t)
            hd = (x - .36 + .10 * t - .04, y - .20, z + .76 + .26 * t)
            g.tube([sh, el, hd], [.055, .050, .042], red, 9), g.ball(*hd, .045, skin, 10), g.rod(hd, (hd[0] - .16 + .24 * t, hd[1] - .06, hd[2] + .22 + .04 * t), .010, flat('#fff8e8', .4))
            g.build()
        return make
    u = U(x)
    poses(K, 'conductor', (u - 23, u + 10, SY(z + 1.36, 0), SY(z + .50, 0)), [arm(t) for t in ((0., .25, .6, 1.) if lit else (.1,))], 6, lit, mode='pingpong')


# ================================================================================================= x 950..1062: the hospital
def workshop(K):
    lit = K.mood == 'ride'
    r = random.Random(3)
    g = G('workshop')
    a, b, h = X(956), X(1046), .86
    g.box(a, b, -.30, .22, h, h + .06, wood('#9a6a44')), g.box(a + .08, b - .08, -.20, .15, .30, .34, wood('#7a5238'))
    for x in (a + .12, b - .12):
        for d in (-.26, .16):
            g.box(x - .04, x + .04, d - .03, d + .03, 0, h, wood('#7a5238'))
    # three heads at three stages: bare wood, grey, and one that is finished on this side
    for i, (u, who) in enumerate(((973, ('', '#d8b080', '#c89a64', '#d8b080', '#c89a64', 'chip')), (1000, ('', '#c8c0c0', '#a8a0a4', '#c8c0c0', '#a8a0a4', '')), (1028, ('', '#e8a0a8', '#f4e4c8', '#7a2a5a', '#e8b84a', 'plume')))):
        x = X(u)
        head(g, x, -.10, h + .06, who, 1.35, i)
    # what stands on and under it
    for i, (u, c) in enumerate(((960.5, '#c8302e'), (987, '#f0c040'), (1014, '#2f7a88'), (1041, '#f4ead8'))):
        x = X(u)
        g.lathe([(.07, 0), (.07, .13), (.062, .13), (.062, .11), (0, .11)], x, -.22, h + .06, galv(), 14), g.lathe([(0, .115), (.060, .115)], x, -.22, h + .06, flat(c, .2), 14)
        g.box(x - .071, x - .03, -.292, -.285, h + .09, h + .19, flat(c, .2)), g.rod((x, -.22, h + .16), (x + .10, -.20, h + .42), .012, wood('#d8a868'))
    for i, (u, c, q) in enumerate(((966, '#7a2a34', .13), (978, '#58b09a', .11), (992, '#e88a9c', .13), (1008, '#23365e', .15), (1024, '#f0e2c4', .11), (1035, '#e0a63c', .13))):
        x = X(u)
        g.lathe([(q, 0), (q, .24), (q - .015, .24), (q - .02, .21), (0, .21)], x, -.10 - .06 * (i % 2), .0 if i % 2 else .34, galv(), 16)
        g.lathe([(0, .215), (q - .02, .215)], x, -.10 - .06 * (i % 2), .0 if i % 2 else .34, flat(c, .2), 16)
        g.box(x - .03, x + .02, -.10 - .06 * (i % 2) - q - .006, -.10 - .06 * (i % 2) - q + .01, .05 + (0 if i % 2 else .34), .235 + (0 if i % 2 else .34), flat(c, .25))
    g.rod((X(1052), -.06, 0), (X(1054), .0, 1.15), .018, wood('#c89a68')), g.box(X(1052) - .12, X(1052) + .12, -.10, -.02, 0, .20, flat('#d8b070', .9))
    g.build()
    card(swatches(), X(1032), Z(138), 1.30, 1.16, y=-.02, glow=.12 if lit else .08, rot=.03, name='card sharp')
    fa.hand_sign(K, ('NEARLY', 'BEAUTIFUL'), 973, 131, 1.42, .58, -.02, '#23365e', '#fff4dc', glow=.28 if lit else .12, seed=6)
    # a lamp over the bench
    g = G('bench lamp')
    x, y, z = X(1000), -.32, Z(136, -.32)
    g.tube([(x, 0, z + .40), (x, -.18, z + .44), (x, y, z + .34), (x, y, z + .16)], .018, iron(), 6), g.lathe([(.05, .20), (.09, .12), (.21, .0), (.20, 0), (.07, .12)], x, y, z, paint('#2f6a5a', .3, .3, .4, under='#e8e0d0', coat=.4), 20)
    g.lathe([(0, -.02), (.05, .02), (.04, .08)], x, y, z + .02, emit('#ffd89a', 6, 2.6) if lit else flat('#d8d0c0', .1), 10)
    g.build()
    if lit:
        geo.light('POINT', (x, y - .05, z - .10), 40, '#ffcc88', .08)
        K.glow(1000, 150, 44, '#ffc880', .15)


def head(g, x, y, z, who, s, i):
    """a horse's head on a stick, looking at the door"""
    n = len(g.v)
    c = paint(who[1], .5 if i < 2 else .22, .25, .2, under='#d8b080', coat=.0 if i < 2 else .6)
    m = paint(who[2], .5, .2, .2, under='#d8b080')
    s_ = s * .62
    P = lambda a, h, q=0.: (x + a * s_, y + q * s_, z + h * s_)
    T = lambda pts, r, mat, k=10: g.tube([P(*t) for t in pts], [q * s_ for q in r] if isinstance(r, (list, tuple)) else r * s_, mat, k)
    Bl = lambda a, h, q, r, mat, rz=None: g.ball(*P(a, h, q), r * s_, mat, 14, rz=(rz or r) * s_)
    g.box(x - .13, x + .13, y - .10, y + .10, z, z + .04, wood('#6a4a34'))
    T([(-.06, .05), (-.02, .24), (.04, .42), (.08, .56)], [.20, .16, .125, .105], c, 14)
    T([(.06, .58), (.16, .56, -.04), (.30, .44, -.10), (.40, .35, -.14)], [.115, .115, .082, .068], c, 14), Bl(.41, .34, -.145, .070, c, .060)
    for q in (-.07, .05):
        T([(.02, .66, q), (.03, .74, q * 1.2), (.035, .81, q * 1.25)] if not (i == 0 and q > 0) else [(.02, .66, q), (.03, .70, q)], [.040, .034, .008] if not (i == 0 and q > 0) else [.04, .03], c, 8)
    if i:
        Bl(.17, .585, -.135, .040, flat('#fff8e8', .15)), Bl(.185, .582, -.168, .022, flat('#2a1420' if i == 2 else '#c8c0c0', .1))
    else:
        Bl(.17, .585, -.135, .030, flat('#8a6a48', .9))
    Bl(.455, .355, -.185, .014, flat('#2a1418'))
    for k in range(7):
        t = k / 6
        T([(.02 - .10 * t, .64 - .48 * t, -.04), (-.10 - .10 * t, .64 - .52 * t, -.10), (-.19 - .08 * t, .54 - .50 * t, -.12)], [.045, .042, .008], m, 7)
    if i == 2:
        T([(.30, .52, -.09), (.27, .40, -.175), (.30, .345, -.16)], .012, paint(who[4], .3), 6), T([(.10, .68, -.06), (.12, .56, -.155), (.10, .46, -.13)], .012, paint(who[4], .3), 6), Bl(.12, .56, -.16, .026, fa.gilt(.1))
        for k in range(3):                                    # still wet
            g.tube([P(.0 + .05 * k, .14 - .02 * k, -.19), P(.0 + .05 * k, .02 - .02 * k, -.20)], .008 * s_ * 1.6, c, 5)


# ================================================================================================= what hangs in the air, what stands in front
def air(K):
    lit = K.mood == 'ride'
    # lamps of the hall on long chains: dead by day, small moons by night
    for i, (u, y, a) in enumerate(((92, 92, 1.8), (375, 74, 1.4), (752, 78, 1.5), (1004, 88, 1.8))):
        with grab() as o:
            g = G('lamp')
            x, d, z = X(u), -.5, Z(y, -.5)
            g.rod((x, d, z + .2), (x, d, Z(-34, -.5)), .012, iron())
            g.lathe([(.05, .26), (.10, .20), (.30, .06), (.29, .04), (.08, .16)], x, d, z, paint('#2f5a58', .4, .5, .6, under='#e8e0d0'), 20)
            g.ball(x, d, z + .02, .12, emit('#ffd89a', 4, 2.3) if lit else flat('#b8b0b8', .15), 14)
            g.build()
        K.sprite(f'lamp{i}', 'sway', u, -30, o, amp=a * .55, speed=.42 + .07 * i)
        if lit:
            geo.light('POINT', (X(u), -.8, Z(y + 8, -.8)), 34, '#ffc47c', .12)
            K.glow(u, y, 40, '#ffc880', .16)
    # bunting that was hung for a birthday and stayed
    col = ('#a83a40', '#d8c8a8', '#4a7a98', '#c89a48', '#5a8a7a') if not lit else (fa.RED, fa.CREAM, fa.SKY, fa.SUN, fa.MINT)
    for i, (u0, y0, u1, y1) in enumerate(((122, 106, 326, 104), (796, 104, 1060, 106))):
        with grab() as o:
            fa.bunting(K, u0, y0, u1, y1, -.32, .32, .40, col, .20)
        K.sprite(f'flags{i}', 'sway', (u0 + u1) / 2, y0 - 60, o, amp=.45, speed=.8 + .2 * i)
    # sun in the dust
    if not lit:
        for i, (u, y, w, h) in enumerate(((92, 60, 74, 250), (300, 74, 92, 290), (512, 60, 70, 270), (742, 66, 92, 270))):
            p = beam(i)
            d, an = -13. - .1 * i, math.radians(58)          # far in front, so that no part of it dips into the floor
            cx, cy = u + h / 2 * math.sin(an), y + h / 2 * math.cos(an)
            pts = []
            for q, t in ((-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5)):
                pts.append((cx + q * w * math.cos(an) * 1.0 + t * h * math.sin(an), cy - q * w * math.sin(an) + t * h * math.cos(an)))
            pic4(p, [(X(a), d, Z(b, d)) for a, b in pts], 0, 'beam noink flat', veil(p, .80))
            K.add_ambient('dust_motes', cx, cy, w=170, h=110, rate=1.)
        K.add_life('birds', y=[6, 60], rate=.04, tint='#6a5a90')                                            # two sparrows have lived in the roof since the panes broke
        K.glow(170, 160, 46, '#ffb070', .08), K.glow(490, 170, 60, '#ffb070', .10), K.glow(870, 160, 46, '#ffb070', .08)
    else:
        K.glow(560, 170, 150, '#ffc070', .18), K.glow(440, 150, 70, '#ffb860', .12), K.glow(680, 150, 70, '#ffb860', .12)
        K.add_ambient('dust_motes', 560, 240, w=560, h=150, rate=1.2)
        from kit import skysea as ss
        ss.turn(K, 'night', 'carousel', speed=3.)
        # one string of bulbs along each wall
        fa.bulb_row(K, [[(124 + i * 20.2, 113 + 3.2 * math.sin(math.pi * i / 10 * 3) ** 2, ) for i in range(11)]], .34, 'wallbulbs', True, (fa.BULB, '#ffb0a0', fa.BULB, '#a8e8c8'), d=-.22, period=1.8)
        fa.bulb_row(K, [[(952 + i * 10.8, 113 + 2.4 * math.sin(math.pi * i / 5) ** 2) for i in range(11)]], .34, 'bench_bulbs', False, (fa.BULB, '#ffb0a0', fa.BULB, '#a8e8c8'), d=-.22)
    # in front of the fight: a wooden hoof, a bucket, the back of a bench, iron and flags above
    y = D(384)
    for name, u, make in (('trestle', 150, _trestle), ('spare', 690, _spare)):
        with grab() as o:
            make(X(u), y)
        K.front(name, [(u, 384)], o, parallax=1.18, dark=.34 if not lit else .30)
    with grab() as o:
        g = G('rib')
        z, d = Z(-20, -4.), -4.
        x = X(400)
        g.tube([(x - 3.6 + 7.2 * i / 24, d, z - 1.1 + 1.5 * math.sin(math.pi * i / 24)) for i in range(25)], .07, iron(), 8)
        g.tube([(x - 3.6 + 7.2 * i / 24, d, z - .75 + 1.3 * math.sin(math.pi * i / 24)) for i in range(25)], .04, iron(), 8)
        for i in range(1, 24, 2):
            t = math.pi * i / 24
            g.rod((x - 3.6 + 7.2 * i / 24, d, z - 1.1 + 1.5 * math.sin(t)), (x - 3.6 + 7.2 * (i + 1) / 24, d, z - .75 + 1.3 * math.sin(t + .13)), .025, iron())
        g.build()
    K.front('rib', [(400, -20), (1010, -20)], o, parallax=1.12, dark=.3)


def _trestle(x, y):
    g = G('front trestle')
    w = wood('#6a4a3c')
    g.box(x - 1.0, x + 1.0, y - .1, y + .1, .70, .78, w)
    for sd in (-1, 1):
        g.rod((x + sd * .8, y, .7), (x + sd * 1.0, y - .3, 0), .04, w), g.rod((x + sd * .8, y, .7), (x + sd * .7, y + .3, 0), .04, w)
    g.lathe([(.14, 0), (.18, .28), (.19, .28)], x - .5, y, .78, galv(), 16), g.rod((x - .52, y, .9), (x - .36, y, 1.34), .018, w), g.rod((x - .48, y, .9), (x - .62, y, 1.28), .018, w)
    g.build()


def _spare(x, y):
    """a wooden horse too small for the ride, waiting for someone of the right size"""
    g = G('front rocker')
    w = wood('#7a5440')
    g.ball(x, y, .62, .42, w, 16, rz=.17, ry=.16)
    g.tube([(x + .30, y, .68), (x + .48, y, .98), (x + .62, y, .92), (x + .74, y, .80)], [.13, .09, .085, .055], w, 10), g.tube([(x + .47, y, 1.02), (x + .46, y, 1.16)], [.03, .008], w, 6)
    for a in (-.28, .28):
        g.tube([(x + a, y, .6), (x + a * 1.7, y, .12)], [.06, .04], w, 8)
    g.tube([(x - .85 + 1.7 * i / 12, y, .04 + .26 * (2 * i / 12 - 1) ** 2) for i in range(13)], .04, w, 7), g.tube([(x - .38, y, .68), (x - .56, y, .74), (x - .66, y, .50)], [.05, .05, .01], w, 7)
    g.build()


def build(K):
    hall(K)
    wall(K)
    bed(K)
    ride(K)
    lever(K)
    organ(K)
    workshop(K)
    air(K)
    if K.mood == 'ride':
        K.second()
