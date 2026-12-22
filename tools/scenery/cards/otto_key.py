"""THE FIRST KEY. Blue hour on Rail Street, the lamp beside number 7 burns for the first time. Everything the Hendersons need is here: the key
with its ribbon, the mat still rolled up, a box, and the board from the old house on which somebody has been growing.
Light: one warm lamp on brick and fresh paint, a violet evening behind.
For who looks twice: WET PAINT, and the hand of a giant beside it; his boot prints lead down the street, and at the end he looks back."""
import bpy

import cards.otto_houses as oh
from cards.otto_houses import *
from kit.works import cinder

VIEW = (0., 128., 146., 226.)
WIDTH = 128.
LOOK = dict(exposure=1.05, white=5., contrast=1.08, sat=1.12, light_tint='#ffc078', shadow_tint='#2c3484', tint=.17, bloom=.5, ink='#171228')
XD, ZS = 53., .19                                                                  # the middle of the door, the height of the step


def light(K):
    rig.sky('#4a5ab0', '#c890b0', '#4a4468', .80)
    geo.light('POINT', (X(75), -.52, Z(163)), 95, '#ffb45c', .10)
    geo.light('AREA', (X(50), -6., 2.6), 78, '#ffcf9c', 2.6, (rad(74), 0, 0), 1.2)
    geo.light('AREA', (X(118), -1.6, 2.6), 46, '#ffc49a', 1.6, (rad(50), 0, 0), 1.2)
    geo.light('AREA', (X(135), -1., 4.5), 90, '#f0a0b0', 3., (rad(30), rad(40), 0), 2.)


@art2d.cached
def _dusk(v=1):
    W, H, r = 900, 700, random.Random(3)
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    a, b, c = (58, 66, 140), (170, 108, 158), (255, 178, 130)
    for y in range(H):
        t = y / H * 2
        p, q, t = (a, b, t) if t < 1 else (b, c, t - 1)
        d.line((0, y, W, y), fill=tuple(int(i + (j - i) * t) for i, j in zip(p, q)))
    for _ in range(26):
        x, y, s = r.uniform(0, W), r.uniform(0, H * .5), r.uniform(1.2, 2.6)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 240, 220))
    return im.convert('RGBA')


@art2d.cached
def _hand(v=2):
    """a very large hand, left in very fresh paint"""
    im = Image.new('RGBA', (420, 460))
    d = ImageDraw.Draw(im)
    c = (150, 214, 204, 235)
    d.ellipse((120, 210, 320, 420), fill=c)
    for x0, y0, x1, y1, w in ((150, 260, 104, 90, 52), (198, 240, 180, 48, 54), (246, 240, 262, 52, 54), (290, 262, 336, 104, 48), (140, 340, 44, 250, 54)):
        d.line((x0, y0, x1, y1), fill=c, width=w)
        d.ellipse((x1 - w / 2, y1 - w / 2, x1 + w / 2, y1 + w / 2), fill=c)
    r = random.Random(2)
    for _ in range(26):
        x, y = r.uniform(60, 340), r.uniform(80, 400)
        d.line((x, y, x + r.uniform(20, 60), y + r.uniform(-8, 8)), fill=(31, 127, 128, 150), width=5)
    for x, y, q in ((170, 416, 34), (250, 420, 60), (215, 420, 20)):
        d.line((x, y - 20, x, y + q - 24), fill=c, width=9)
    return im


@art2d.cached
def _boot(v=3):
    """print of a boot, size enormous; toe to the right"""
    im = Image.new('RGBA', (520, 220))
    d = ImageDraw.Draw(im)
    c = (62, 40, 46, 230)
    d.rounded_rectangle((10, 40, 150, 180), 46, fill=c)
    d.ellipse((190, 14, 508, 206), fill=c)
    d.rectangle((190, 46, 330, 174), fill=c)
    for i in range(7):
        x = 208 + i * 40
        d.line((x, 10, x + 26, 110, x, 210), fill=(0, 0, 0, 0), width=11)
    for x in (52, 92):
        d.line((x, 30, x, 190), fill=(0, 0, 0, 0), width=11)
    return im


@art2d.cached
def _growth(v=3):
    """a piece of the old door frame: eleven years of two children"""
    W, H, r = 300, 1040, random.Random(5)
    im = Image.new('RGBA', (W, H), '#ecd9a4')
    d = ImageDraw.Draw(im)
    for _ in range(50):
        x = r.uniform(0, W)
        d.line((x, 0, x + r.uniform(-5, 5), H), fill=(222, 200, 146), width=2)
    for _ in range(16):                                                            # chips: other colours the old house had
        x, y, q = r.choice([r.uniform(0, 26), r.uniform(W - 26, W)]), r.uniform(0, H), r.uniform(10, 26)
        d.ellipse((x - q, y - q * 1.4, x + q, y + q * 1.4), fill=r.choice(['#8aa892', '#b87a5a']))
    f = art2d.font(MARK, 62)
    for y, t, c, sd in ((960, 'MAY 2', '#b03a3a', 0), (850, 'MAY 3', '#b03a3a', 0), (742, 'JOE 4', '#2a4a80', 1), (642, 'MAY 6', '#b03a3a', 0), (548, 'JOE 7', '#2a4a80', 1), (440, 'MAY 9', '#b03a3a', 0),
                        (330, 'JOE 10', '#2a4a80', 1)):
        d.line((0 if not sd else 120, y, 180 if not sd else W, y + r.uniform(-4, 4)), fill=c, width=9)
        d.text((34 if not sd else 84, y - 78), t, font=f, fill=c)
    d.line((0, 196, W, 190), fill='#d02a20', width=13)
    d.text((22, 78), 'TODAY', font=art2d.font(MARK, 82), fill='#d02a20')
    return im


def street(K):
    card(_dusk(), X(112), Z(146, 9.), 6., 3.4, y=9., glow=1., name='view noink flat')
    st.floor(K, cinder('#a88474', (), .10, .5), y1=300, back=8., name='street')
    f = vars(oh)                                                                   # the rest of the row, further down
    f['KH'], f['BASE'] = .30, 2.7
    try:
        for fn, u, was in ((lambda K: oh.finished(K, '9'), 97.5, 34), (oh.scaffolded, 127, 92)):
            before = set(o.name for o in bpy.data.objects)
            if fn is oh.scaffolded:
                old, f['person'] = f['person'], lambda *a, **q: None
                fn(K)
                f['person'] = old
            else:
                fn(K)
            for o in bpy.data.objects:
                if o.name not in before:
                    if o.type != 'MESH':                                           # lettering
                        o.location.x += (u - was) / 28.
                        continue
                    for v in o.data.vertices:
                        v.co.x += (u - was) / 28.
    finally:
        f['KH'], f['BASE'] = .56, 1.7
    g = G('kerb')
    pl = wood('#c89a62', .5, .8, .5)
    for i in range(8):
        g.box(X(84) + i * .30, X(84) + i * .30 + .28, 2.25, 2.42, 0, .02, pl)
    g.build()


def house(K):
    b, c = brick('#b8583e', '#a04a36', '#d8c0a4', grime=.12, bump=.6), paint(CREAM, .4, .06, .08)
    g, x, w, h = G('house front'), X(XD), .52, 2.0
    z1 = ZS + h
    g.box(X(-20), x - w - .1, 0, .4, 0, 5., b)
    g.box(x + w + .1, X(85), 0, .4, 0, 5., b)
    g.box(x - w - .1, x + w + .1, 0, .4, z1 + .62, 5., b)
    g.box(X(85) - .02, X(85), .4, 4., 0, 5., b)
    g.box(X(-20), X(85) + .02, -.05, .1, 0, .22, stone('#cfc2ae'))
    for sd in (-1, 1):
        a = x + sd * (w + .05)
        g.box(a - .06, a + .06, -.04, .2, ZS, z1 + .62, c)
    g.box(x - w - .11, x + w + .11, -.05, .2, z1, z1 + .08, c)
    g.box(x - w, x + w, .06, .08, z1 + .08, z1 + .62, emit('#ffc46a', 4, 2.0))      # somebody has left the light on for them
    for k in (-.5, 0, .5):
        g.box(x + k * w - .015, x + k * w + .015, .03, .06, z1 + .08, z1 + .62, c)
    g.box(x - .85, x + .85, -.62, .0, 0, ZS, stone('#d8ccb8', .8, .1))
    g.build()
    p = G('door')
    dm, hi = paint(DOOR, .22, .0, .03, coat=.6), paint(shade(DOOR, .10), .22, .0, .03, coat=.6)
    p.box(x - w, x + w, .03, .09, ZS + .02, z1, dm)
    for a0, a1, q0, q1 in ((-.40, -.05, .16, .78), (.05, .40, .16, .78), (-.40, .40, 1.02, 1.84)):
        p.box(x + a0 - .025, x + a1 + .025, .018, .03, ZS + q0 - .025, ZS + q1 + .025, paint(shade(DOOR, -.22), .3))
        p.box(x + a0, x + a1, .004, .03, ZS + q0, ZS + q1, hi)
    br = brass()
    p.box(x + .40, x + .49, .015, .03, ZS + .78, ZS + 1.12, br)
    p.build()
    text('7', x - .26, ZS + 1.52, .40, paint('#f4c044', .25, 0., 0., metal=.25), SLAB, y=.0, ext=.02, bev=.006, name='text sharp')
    card(_hand(), x + .16, ZS + 1.33, .44, .48, y=.0, rot=-.12, name='hand card sharp')
    words(['WET', 'PAINT'], XD + 3.4, ZS + 1.735, .42, .20, -.004, '#f6ecd0', ['#c02a20'], MARK, px=420, pad=.03, rot=.05)
    key(x + .445, ZS + .92)
    # the lamp
    l, lx, lz = G('lamp'), X(75), Z(163)
    ir = paint('#22303a', .4, .1, .1)
    l.box(lx - .06, lx + .06, -.03, 0, lz - .02, lz + .30, ir)
    l.tube([(lx, -.02, lz + .24), (lx, -.12, lz + .32), (lx, -.26, lz + .24)], .016, ir, 8)
    l.lathe([(.02, .24), (.17, .13), (.16, .11), (.02, .19)], lx, -.26, lz, ir, 24)
    l.build()
    q = G('bulb noink')
    q.ball(lx, -.26, lz + .06, .075, emit('#ffe0a0', 8, 3.4), 16)
    q.build()


def key(x, z):
    """brass, warm from somebody's hand, with a bow that took three tries"""
    g, br, rd = G('key'), paint('#f0bc3c', .22, 0., 0., metal=.55), paint('#d8262a', .4, 0., 0.)
    g.ring(x, -.12, z - .13, .055, .092, -.13, -.10, br, 26)
    g.box(x - .018, x + .018, -.13, -.10, z - .045, z + .03, br)
    g.rod((x, -.115, z + .01), (x, .02, z + .01), .022, br, 8)
    kx, kz = x, z - .25
    for sd in (-1, 1):
        g.slab([(kx, kz), (kx + sd * .15, kz + .09), (kx + sd * .19, kz + .01), (kx + sd * .14, kz - .07)][::sd], -.15, -.13, rd)
        p = [(kx, kz), (kx + sd * .06, kz - .02), (kx + sd * .14, kz - .34), (kx + sd * .085, kz - .30), (kx + sd * .04, kz - .36)]
        g.slab(p[::-1] if sd > 0 else p, -.142, -.132, rd)
    g.ball(kx, -.15, kz, .036, rd, 12)
    g.build()


def mat(K):
    r, d, z = .125, -.40, ZS + .125
    x0, x1 = X(XD) - .50, X(XD) + .26
    g, m = G('mat'), cloth('#b8804a', None)
    g.tube([(x0, d, z), (x1, d, z)], r, m, 24)
    for e in (x0 - .003, x1 + .003):
        for q in (.095, .06, .028):
            g.tube([(e, d + q * math.cos(t * .4), z + q * math.sin(t * .4)) for t in range(17)], .006, flat('#6a4426'), 4)
    for a in (x0 + .12, x1 - .12):
        g.tube([(a, d + (r + .006) * math.cos(t * .4), z + (r + .006) * math.sin(t * .4)) for t in range(17)], .010, flat('#f0e4c8'), 5)
    g.box(x0, x1, d - .02, d + .20, ZS, ZS + .014, m)
    g.build()
    text('COME', (x0 + x1) / 2, z + .02, .135, flat('#4a2a1c'), SLAB, y=d - r - .004, ext=.002, bev=0., width=.42, name='text sharp')


def box_(K):
    g, u, d, w, h, dp = G('removal box'), 21.5, -1.30, 1.12, .70, .55
    x, m, dk = X(u), flat('#c8965c', .85), flat('#a87844', .85)
    g.box(x - w / 2, x + w / 2, d, d + dp, 0, h, m, top=dk)
    g.poly([(x - w / 2, d, h), (x + w / 2, d, h), (x + w / 2 + .02, d - .17, h - .10), (x - w / 2 - .02, d - .17, h - .10)], flat('#d8a86c', .85))
    g.box(x - .05, x + .05, d - .006, d, 0, h - .11, flat('#e8d0a0', .4))
    # a bear who has seen the van and prefers to travel here
    b, bx, by = paint('#a8683a', .9, 0., .1), x + .20, d + .22
    g.ball(bx, by, h + .13, .15, b, 18, rz=.14)
    for sd in (-1, 1):
        g.ball(bx + sd * .12, by, h + .24, .055, b, 12)
        g.ball(bx + sd * .055, by - .145, h + .165, .016, flat('#1c1418', .2), 8)
        g.ball(bx + sd * .19, by - .16, h + .0, .055, b, 12)
    g.ball(bx, by - .14, h + .10, .058, flat('#e0b482', .9), 12, rz=.045)
    g.ball(bx, by - .20, h + .12, .017, flat('#1c1418', .2), 8)
    g.lathe([(.10, 0), (.14, .16), (.13, .16), (.09, .02)], x - .28, d + .28, h - .03, paint('#f4ead4', .3), 20)      # a lampshade, or a hat
    g.build()
    words(['HENDERSON'], u, .43, 1.0, .20, d - .010, (0, 0, 0, 0), ['#2a2030'], MARK, px=760, pad=.01)
    words(['FRAGILE. MOSTLY.'], u, .20, 1.0, .17, d - .010, (0, 0, 0, 0), ['#c02a20'], MARK, px=900, pad=.01)


def prints(K):
    P = [(61, 222.4, .95), (75, 220., .90), (87.5, 216.4, .80), (97.5, 212.4, .70), (105, 208.4, .60), (110, 204.6, .51), (113, 201.2, .43)]
    for i, (u, y, k) in enumerate(P):
        y2 = y + (1.7 if i % 2 else -1.7) * k
        a = (0., -.10, -.35, -.6, -.8, -1.0, -1.1)[i]
        floor_card(_boot(), X(u), D(y2), .62 * k, .64 * k, z=.006 + .001 * i, rot=-a * .35, name='floor noink flat sharp')
    person('otto', X(113.5), D(197.5), 0., 'victory', 0, flip=True, glow=.46, k=.52)
    g = G('pot')                                                                   # what is left of the paint
    x, d = X(90), -1.02
    g.lathe([(0, 0), (.15, 0), (.155, .30), (.165, .305), (.165, .33), (.145, .33), (.14, .27), (0, .27)], x, d, 0, galv(), 24)
    g.lathe([(.14, .275), (0, .28)], x, d, 0, paint(DOOR, .15, 0., 0., coat=.8), 20)
    for a, h in ((-.5, .13), (-.1, .19), (.4, .10)):
        g.box(x + math.sin(a) * .158 - .022, x + math.sin(a) * .158 + .022, d - .168, d - .150, .32 - h, .33, paint(DOOR, .15, 0., 0., coat=.8))
    g.rod((x - .05, d - .05, .30), (x + .34, d - .02, .46), .020, wood('#d8a860'), 8)
    g.tube([(x + math.cos(t * .4) * .16, d - .02, .30 - math.sin(t * .4) * .20) for t in range(9)], .008, steel(), 5)
    g.build()


def build(K):
    street(K)
    house(K)
    belongings(K)
    mat(K)
    box_(K)
    prints(K)


def belongings(K):
    """the board from the old house, nailed up before anything else"""
    u, z = 21.5, Z(180)
    g = G('board')
    g.box(X(u) - .25, X(u) + .25, -.04, -.003, z - .83, z + .83, wood('#d8c088'))
    for a, b in ((-.2, .76), (.2, .77)):
        g.ball(X(u) + a, -.055, z + b, .018, steel(), 8)
    g.build()
    card(_growth(), X(u), z, .47, 1.63, y=-.046, name='growth card sharp')
