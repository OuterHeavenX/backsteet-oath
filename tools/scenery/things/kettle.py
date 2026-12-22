"""Single things of Kettle Street and of Rosie's Records in the first three acts (make.py thing kettle [names]): kettle_things.gd, story.gd.

river_bus    the 6:15 of the River Line, facing west like everything on the far lane. Its door is on the side of the kerb, away from us: we see the driver's
             side. Frames: 0 rolling, 1 the door stands open (its lamp is on, the street shows through it, the driver looks over his glasses)
river_wheel  what turns when it rolls: 0 the front rim, 1 the rear one; the foot of the picture is the hub
upstairs     the card on Rosie's counter while its owner is on the roof"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from kit import vehicles as vh
from kit.arch import *
from scn import core, geo
from scn.all import *
from things import date as dt

MARK, BEB = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf'
L_, W_ = 8.2, 2.5                                                       # the bus: length, width
DOOR = (L_ / 2 - 1.50, L_ / 2 - .52)


# ================================================================================================= who is on it
def capped(slip):
    """turns one of the townspeople into the driver; slip: the glasses have slid down his nose"""
    def fix(look):
        look.spec = dict(look.spec, hat=('police', 'navy'), glasses=None if slip else 'round', hcol='gray')
        look.__init__(look.spec)
    return fix


def slipped(self):
    """glasses() of the character generator, further down the nose: the eyes look over them"""
    fc = (62, 48, 56)
    draw = dt.pens()[0]
    g = self.cv.group(inner_line=False)
    for cx, cy, rx, ry in ((.40, .40, .20, .13), (.80, .38, .13, .125)):
        pts = draw.ellipse_pts(cx, cy, rx, ry, 0, n=24)
        g.paint_flat(g.mask(polys=[self.HP(pts)]), (226, 236, 255), .30)
        g.line(self.HP(pts + [pts[0]]), 1.2, fc, 1., clip_to_group=False)
    g.line(self.HP([(.60, .35), (.67, .35)]), 1.1, fc, clip_to_group=False)
    g.line(self.HP([(.20, .37), (-.22, .20)]), 1.1, fc, clip_to_group=False)
    g.commit()


def aboard(v, a, b, crown, k, name, who, rot=0., glow=.5, dress=0, slip=False, fix=None, **pose):
    """somebody behind a window: crown = height of the top of his head as seen against the near side"""
    Fr = dt.pens()[0].Frame
    was = Fr.glasses
    if slip:
        Fr.glasses = slipped
    try:
        p, box, head = dt.figure('bus3_' + name, who, box=(-26., -64., 26., -14.), den=8., fix=fix, **pose)
    finally:
        Fr.glasses = was
    if dress:
        from scn.sprites import redress
        q = f'{p[:-4]}_d{dress}.png'
        if not os.path.exists(q):
            redress(Image.open(p).convert('RGBA'), dress).save(q)
        p = q
    x, y, z = v.at(a, b, crown - 11. * k / 26.63)
    z -= (y - v.d) * core.ST / core.CT
    return card(p, x, z, 52. * k / 28., 50. * k / 26.63, y=y, glow=glow, flip=v.f < 0, rot=rot * v.f, name='person ' + name)


# ================================================================================================= what thirty years have done to it
@art2d.cached
def dent_png(seed=1, w=300, h=200, v=2):
    """a hollow in green sheet metal: dark where it falls in, light where it comes out again, and the paint gone along its edge"""
    r = random.Random(seed)
    S_ = 2
    im = Image.new('RGBA', (w * S_, h * S_), (0, 0, 0, 0))
    dark_, light_ = Image.new('L', im.size, 0), Image.new('L', im.size, 0)
    a, b = ImageDraw.Draw(dark_), ImageDraw.Draw(light_)
    x0, y0, x1, y1 = w * .18 * S_, h * .20 * S_, w * .80 * S_, h * .74 * S_
    a.ellipse([x0, y0, x1, y1], fill=190)
    a.ellipse([x0 + 26 * S_, y0 + 30 * S_, x1 + 16 * S_, y1 + 24 * S_], fill=0)
    b.ellipse([x0, y0, x1, y1], fill=170)
    b.ellipse([x0 - 18 * S_, y0 - 24 * S_, x1 - 18 * S_, y1 - 20 * S_], fill=0)
    dark_, light_ = dark_.filter(ImageFilter.GaussianBlur(7 * S_)), light_.filter(ImageFilter.GaussianBlur(5 * S_))
    im.paste((14, 24, 26, 255), (0, 0), dark_)
    lt = Image.new('RGBA', im.size, (0, 0, 0, 0))
    lt.paste((206, 232, 206, 255), (0, 0), light_)
    im.alpha_composite(lt)
    d = ImageDraw.Draw(im)
    for _ in range(6):                                                  # scratches
        x, y = r.uniform(.12, .55) * w * S_, r.uniform(.25, .75) * h * S_
        q, dy = r.uniform(.12, .34) * w * S_, r.uniform(-.05, .05) * h * S_
        d.line([x, y, x + q, y + dy], fill=(30, 26, 30, 210), width=3 * S_)
        d.line([x, y + 3 * S_, x + q, y + dy + 3 * S_], fill=(196, 188, 170, 200), width=2 * S_)
    return im.resize((w, h), Image.LANCZOS)


def patch(v, a0, a1, z0, z1):
    """a repair nobody ever painted"""
    v.side(a0, a1, z0, z1, vh.coat('#8c8a80', .7), .012)
    for a in (a0 + .05, (a0 + a1) / 2, a1 - .05):
        for z in (z0 + .05, z1 - .05):
            v.g.ball(a, v.b(a, z) - .014, z, .018, vh.silver(), 7)


# ================================================================================================= the 6:15
def river_bus(K, i):
    a1 = L_ / 2
    shine = vh.glint
    vh.glint = lambda k=.15: shine(.05)                                 # less of the street in the panes: there are faces behind them
    try:
        v = vh.bus(K, K.u, K.y, -1, '9', 'KETTLE ST', 'none', True, 0, False, '#2f6f58', 'bread', .55, None, False, '', 210, L_, wall=None)
    finally:
        vh.glint = shine
    v.text('615', 3.17, 1.13, .125, vh.CREAM, w=.27)
    g = v.g
    # the door on the far side, seen through the front windows
    b, (p, q) = W_ - .19, DOOR
    m = vh.coat('#2f6f58', .4)
    if i:
        g.quad(p, q, .46, 2.27, b, emit('#cfe2ee', 1.7, 1.2))           # the morning outside
        for a, s in ((p, 1), (q, -1)):
            g.box(min(a, a + s * .13), max(a, a + s * .13), b - .08, b - .02, .46, 2.27, m)
        g.box(p - .06, q + .06, b - .10, b - .02, 2.27, 2.36, emit('#ffe2a0', 9, 3.2))
        x, y, z = v.at((p + q) / 2, 1.5, 2.45)
        light('AREA', (x, y, z), 95, '#ffd890', .9, (math.radians(10), 0, 0), .5)
    else:
        for a, c in ((p, (p + q) / 2), ((p + q) / 2, q)):
            g.box(a + .01, c - .01, b - .05, b - .02, .46, 2.27, m)
            g.box(a + .08, c - .08, b - .06, b - .05, .74, 2.16, flat('#33405a', .3))
    v.flush()
    v.g = G('bus wear')
    aboard(v, a1 - 1.02, .62, 2.17, .93, 'driver%d' % i, 'townb', glow=.62 if i else .5, slip=bool(i), fix=capped(bool(i)), expr='composed', tilt=8. if i else 0.)
    aboard(v, .80, .42, 2.05, .92, 'sleeper_a', 'townd', dress=3, glow=.6, expr='bliss', tilt=11.)          # has nodded off
    aboard(v, -2.34, .42, 2.05, .92, 'sleeper_b', 'townc', dress=5, glow=.6, expr='breath', tilt=-13.)       # snores
    # the roof: hatch, seams, somebody who never buys a ticket
    r = v.g
    r.box(-3.05, -2.25, .75, 1.65, 2.78, 2.88, paint('#b9b19b', .5, .4, .5))
    r.box(-2.98, -2.32, .82, 1.58, 2.88, 2.90, paint('#a49c88', .5, .4, .5))
    for a in (-1.62, 1.22, 2.55):
        r.tube([(a, .35 + 1.7 * k / 8, 2.765 + .07 * math.sin(math.pi * (.35 + 1.7 * k / 8) / W_)) for k in range(9)], .013, flat('#8f8874', .8), 4)
    r.tube([(2.9, .62, 2.83), (3.0, .62, 3.0), (3.02, .62, 3.32)], [.03, .012, .006], flat('#9a9aa0', .4), 5)
    from kit import life
    life.bird(K, 'pigeon', K.u + 84, K.y - .95 * 8.652 - 2.80 * 26.63, 'stand', -1, d=v.d + .95, k=1.15)
    # wear
    patch(v, 2.36, 2.98, .60, 1.12)
    for a, z, w, h, s in ((3.52, .74, .84, .56, 1), (-2.02, 1.02, .70, .46, 2), (-3.32, 2.40, .78, .42, 3)):
        v.card(dent_png(s, v=2), a, z, w, h, out=.018, name='mud noink')
    n = v.g
    for a in (-3.96, -3.90, -3.84):                                     # tape on what is left of a tail lamp
        n.box(a, a + .035, v.b(a, 1.) - .02, v.b(a, 1.) - .012, .82, 1.16, flat('#e8d8b0', .6))
    v.done()


def river_wheel(K, i):
    v = vh.Veh('wheel', K.u, K.y, W_, -1, wall=None)
    g, r = v.g, .47
    disc, (n, q, e) = (([(.64, 0), (.57, .07), (.36, .10), (.32, .03), (.21, .02), (.19, -.07), (.08, -.09), (0, -.09)], (10, .46, .072)),
                       ([(.64, 0), (.58, .10), (.34, .12), (.30, .08), (.17, .07), (.15, .02), (0, .01)], (8, .46, .105)))[i]
    g.lathe([(r * a, h) for a, h in disc], 0, .06, 0, paint('#c8c4bc', .5, .3, .6), 28, 'y')
    for k in range(n):
        t = (k + .5) * 2 * math.pi / n
        x, z, o = r * q * math.cos(t), r * q * math.sin(t), r * (.085 if n > 8 else .08)
        g.poly([(x + o * math.cos(c), .06 + e - .012, z + o * math.sin(c)) for c in (j * math.pi / 3 for j in range(6))], flat('#c8402c', .5) if k == 1 else vh.dark())
    v.done()


# ================================================================================================= Rosie's counter
@art2d.cached
def upstairs_png(v=3):
    """written in a hurry with the thick marker from the price tags, on the back of a record sleeve"""
    W, H = 840, 500
    im = Image.new('RGBA', (W, H), '#f3e8cd')
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for _ in range(900):                                                # cardboard
        x, y = r.randrange(W), r.randrange(H)
        d.point((x, y), fill=(214, 196, 160))
    d.rectangle([0, 0, W - 1, H - 1], outline='#b79a66', width=8)
    d.arc([W - 190, H - 170, W - 40, H - 20], 20, 330, fill=(168, 118, 72), width=7)      # her cup stood here
    f = lambda s: ImageFont.truetype(geo.font_path(MARK), s)
    a = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    q = ImageDraw.Draw(a)
    q.text((44, 34), 'UPSTAIRS.', font=f(134), fill='#2a2028')
    q.text((44, 218), 'ON THE AIR.', font=f(116), fill='#c02a24')
    q.line([(50, 372), (380, 362), (700, 374)], fill='#c02a24', width=11)
    q.line([(60, 444), (300, 432)], fill='#2a2028', width=13)           # that way
    q.line([(256, 398), (302, 432), (262, 470)], fill='#2a2028', width=13)
    im.alpha_composite(a.rotate(1.2, resample=Image.BICUBIC))
    return im


def upstairs(K, i):
    x, y, w, h = X(K.u), D(K.y), 1.24, .74
    g = G('card')
    lean = .20
    g.poly([(x - w / 2, y + .02, 0), (x + w / 2, y + .02, 0), (x + w / 2, y + .02 + lean, h), (x - w / 2, y + .02 + lean, h)], flat('#e2d2ac', .8))
    g.poly([(x + w / 2, y + .02, 0), (x + w / 2, y + .02 + lean * 2, 0), (x + w / 2, y + .02 + lean, h)], flat('#b89c6c', .9))
    g.build()
    me = bpy.data.meshes.new('upstairs')
    me.from_pydata([(x - w / 2, y, 0), (x + w / 2, y, 0), (x + w / 2, y + lean, h), (x - w / 2, y + lean, h)], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(picture(upstairs_png(v=3), .8, .35))
    geo.link(bpy.data.objects.new('upstairs card sharp flat', me))


KETTLE = dict(room='oq_kettle', den=4)
THINGS = dict(
    river_bus=dict(KETTLE, fn=river_bus, u=360, y=267, cell=(-130, 130, -120, 14), frames=2),
    river_wheel=dict(KETTLE, fn=river_wheel, u=360, y=262, cell=(-14, 14, -14, 14), frames=2),
    upstairs=dict(fn=upstairs, room='int_records', u=372, y=236, cell=(-24, 26, -30, 6), den=5))
