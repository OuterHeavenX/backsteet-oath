"""The same door, later: the box somebody has left on the steps. GREYLINE is crossed out on it. Benny has sat down."""
from cards.rook_gym import *
from cards.rook_gym import door_gloves, gym

PRINT = dict(warm=.045, vignette=.22)
LOOK = dict(exposure=1.12, sat=1.12, contrast=1.12, lift='#0a0a22', shadow_tint='#2a3a9a', light_tint='#ffc468', tint=.15, bloom=.55)


def light(K):
    rig.sky('#26388a', '#3c4a94', '#2c2c58', .62)                              # night; only the door and a lamp far down the street
    geo.light('AREA', (X(300), -4., 4.6), 120, '#8ab0ff', 2., (math.radians(-8), math.radians(62), 0), 2.)


@art2d.cached
def box_pic(v=3):
    im = Image.new('RGBA', (760, 470), '#dcae74')
    d = ImageDraw.Draw(im)
    f = art2d.fit(d, 'GREYLINE', BEB, 380, 120)
    d.text((380, 76), 'GREYLINE', font=f, fill='#5a6478', anchor='mm')
    for a, b in (((170, 62), (592, 84)), ((176, 96), (586, 58))):
        d.line((a, b), fill='#1c1420', width=15)
    f = art2d.fit(d, 'BENNY', MARK, 690, 330)
    d.text((380, 290), 'BENNY', font=f, fill='#1c1420', anchor='mm', stroke_width=5, stroke_fill='#1c1420')
    return im


@art2d.cached
def lease_pic(v=3):
    im = Image.new('RGBA', (420, 520), '#fff8e2')
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 405, 505), outline='#3a7a5a', width=8)
    art2d.line(d, 'LEASE', 'AbrilFatface-Regular.ttf', 130, 26, '#1e2434', 350)
    for k in range(5):
        d.rounded_rectangle((50, 196 + k * 30, 370 - (k % 3) * 40, 206 + k * 30), 4, fill='#8a90a0')
    for k in range(18):
        a = k * math.pi / 9
        d.ellipse((290 + 74 * math.cos(a) - 18, 400 + 74 * math.sin(a) - 18, 290 + 74 * math.cos(a) + 18, 400 + 74 * math.sin(a) + 18), fill='#c8302e')
    d.ellipse((210, 320, 370, 480), fill='#d83a34')
    d.ellipse((234, 344, 346, 456), outline='#8a1a1e', width=8)
    return im


def the_box(K, u, d, z):
    """an archive box, .74 m wide, its lid leaning beside it; the lease looks out"""
    CB, IN = flat('#dcae74', .9), flat('#7a5434', .9)
    x, w, dp, h = X(u), .40, .36, .50
    g = G('box')
    g.box(x - w, x + w, d, d + .02, z, z + h, CB)
    g.box(x - w, x + w, d + dp - .02, d + dp, z, z + h, IN)
    for a, b in ((x - w, x - w + .02), (x + w - .02, x + w)):
        g.box(a, b, d + .02, d + dp - .02, z, z + h, CB)
    g.box(x - w + .02, x + w - .02, d + .02, d + dp - .02, z, z + .02, IN)
    for k, c in enumerate(('#e8dcc0', '#8aa0b0', '#e8dcc0', '#c8a060')):       # folders
        g.box(x - w + .05, x + w - .06, d + .20 + .035 * k, d + .215 + .035 * k, z + .02, z + h + .01 + .015 * k, flat(c, .9))
    g.build()
    card(box_pic(), x, z + h * .49, .77, .476, y=d - .006, glow=.40, name='card sharp flat')
    card(lease_pic(), x + .10, z + h + .17, .44, .55, y=d + .12, rot=-.10, glow=.22, name='card sharp')


def build(K):
    gym(K, 42)
    door_gloves(K)
    the_box(K, DX - 10, -.735, SILL * 2 / 3)
    person('benny', X(DX + 19), -1.12, .02, 'sit', 0, flip=True, glow=.42)
    person('towna', X(DX - 20), .12, SILL, 'talk', 0, k=.62, dress=5, glow=.4)     # who should be boxing
