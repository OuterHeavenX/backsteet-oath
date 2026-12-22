"""Going Up: a drawing room on a rope.

The picture: a cabin as large as a flat. Walnut and buttoned plum below, over it a cove as blue as the evening with gilded stars, and in the middle of it
all one big warm chandelier that swings a little late. Left the piano, in the middle two mirrors that look at each other for ever, right three grand
windows with velvet curtains and pelmets. The view is bricks.
The light: the chandelier, warm, from the middle; hidden lamps in the cornice that make the blue glow; at the right the cold light of the shaft.

Small stories
* THE VIEW. Three windows on a shaft. On the ledge somebody's lunch: a tin, a sandwich with one bite, a flask, a hard hat and a card, BACK IN 5. ED.
  It has been longer than five. A pigeon lives there. On the way up Ed has written on the wall, floor by floor (see STORIES); 13 has been painted over,
  but there is a curtain and a light in it. On 31 the pigeon has moved into the lunch tin with her family.
* The dial: 1, 4, 8, 12, a polished place where 13 was, 20, 27, 31. The hand and the number are drawn by the game (game/scripts/act4/lift_ride.gd).
* Walter's corner. Nineteen pencil strokes on the pilaster behind his stool, one a year. His coat on a hook nobody gave him. A metronome that keeps on.
  In the corner of the company's portrait of itself (A VIEW OF OURSELVES) sticks a postcard of a wheel on a pier.
  REQUESTS ARE WELCOME ON OTHER FLOORS. Four dents in the carpet: the piano once stood a step further left, nearer the door.
* The mirrors go on and on, and always the same room. In the right one, two rooms further in, a gentleman lifts his hat. There is no such gentleman.
* YOUR FLOOR HAS BEEN CHOSEN FOR YOU, and under it the only button (a prop).
* The certificate: 40 GUESTS OR 1 PIANO. The folding seat: KINDLY STAND. The bucket: SAND (IMPORTED). The bowl: ONE MINT.
* The stars are all alike and screwed on in rows. The figures among them are the company's own: THE UMBRELLA, THE CLOCHE. One star hangs by a thread.

THE SHAFT. The panes are holes. Behind them stands a strip of wall, 31 floors high, 64 units a floor (PITCH), in two pictures: the layers `shaft`. At
rest it shows floor 1 (y offset 0); for level n it has to sink by 64 * (n - 1). RoomVisuals.rise() does exactly that, with the same smoothstep as the dial:
    room.vis.rise(["shaft"], (to - from) * 64.0, ticks / 60.0)        # in Ride.go(); once with secs 0 when the room opens with level 31
The birds hang on the same parallax and go along. Nothing in front of the panes, please."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import uptown
from kit import art2d
from kit import inside as ins
from kit import life as lf
from kit import marble as ms
from kit.arch import *
from scn import geo, rig
from scn.all import *

PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['warm'], exposure=1.27, shadow_tint='#2a2a78', light_tint='#ffcf90', tint=.11, bloom=.55)
META = dict(rim=dict(color='#ffdca8', dir=[.1, .9], strength=.44), ambient='#e8d4e0', cast_shadow=dict(dir=[.10, .28], alpha=.16),
            grade=dict(lift='#0a0714', gain='#fffaf2', saturation=1.02, contrast=1.03, vignette=.24))
LIGHTMAP = dict(level=.88, floor=.62, tint=(1.02, 1., .98))
PAR = .985                                                           # the shaft lies a little deeper than the wall
LAYERS = [dict(name='shaft', file='../up_lift/sp_shaft_a.webp', files=['sp_shaft_a.webp'], parallax=PAR, x=636, y=-812, density=3, repeat=False),
          dict(name='shaft', file='../up_lift/sp_shaft_b.webp', files=['sp_shaft_b.webp'], parallax=PAR, x=636, y=-1880, density=3, repeat=False)]
NEVER = 'act4_done & !act4_done'                                     # pictures the layers use; never shown as moving parts

HAND, WIDE, FIRM, CAPS, SLAB = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', ms.FIRM, ms.CAPS, 'AlfaSlabOne-Regular.ttf'
WAL, WAL2, PLUM, BLUE, NIGHT = '#6a3e26', '#84522f', '#74285a', '#2a3f92', '#14131f'
PITCH = 64.
WINDOWS = (686., 740., 794.)                                         # lift_ride.gd: centre, 20 to either side, y 118 to 194
WT, WB = 118., 194.
CORN, COVE = 104., 92.                                               # cornice from .. to; above it the cove
Q = 6.3                                                              # radius of the cove


def light(K):
    ins.light(K, 'warm', floor=1.05, wall=1.0, high=.42, pools=[(90, .5), (233, .75), (383, .55), (547, .55), (870, .6)])


class own:
    """a part with its own dice, so that nothing shifts what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


def au(k=0.):
    return flat(shade('#d8a24a', k), .30, .5, .55)


def wal(c=WAL, along='z'):
    return wood(c, rough=.32, along=along, grime=.15)


def put(path, u, y, w, h, out=.03, rot=0., glow=.14, name='card sharp', **k):
    """hangs a picture `out` metres in front of the wall"""
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name, **k)


# ================================================================================================= pictures
@art2d.cached
def paper_png(lines, bg='#f4ecd8', w=200, h=150, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        d.text((w / 2, y), t, font=art2d.fit(d, t, f, w * .90, s), fill=c, anchor='mm')
    if border:
        d.rectangle((4, 4, w - 5, h - 5), outline=border, width=4)
    return im


@art2d.cached
def word_png(t, c, f, w=300, h=90, wear=.0, seed=1):
    """painted or chalked straight on the bricks"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2), t, font=art2d.fit(d, t, f, w * .94, int(h * .92)), fill=c, anchor='mm')
    if wear:
        r = random.Random(seed)
        for _ in range(int(w * h * wear / 60)):
            x, y = r.randrange(w), r.randrange(h)
            d.ellipse((x, y, x + r.randrange(2, 7), y + r.randrange(1, 4)), fill=(0, 0, 0, 0))
    return im


@art2d.cached
def halo_png(c='#ffc070', n=160, k=.75):
    im = Image.new('RGBA', (n, n), c)
    a = Image.new('L', (n, n), 0)
    px = a.load()
    for y in range(n):
        for x in range(n):
            r = math.hypot(x - n / 2, y - n / 2) / (n / 2)
            px[x, y] = int(255 * k * max(0., 1 - r) ** 1.8)
    im.putalpha(a)
    return im


def _lustre(d, x, y, r, k=1.):
    """a small chandelier for the mirrors: stem, two tiers, lights"""
    c = lambda a: tuple(int(v * k) for v in a)
    d.line((x, y - r * 1.5, x, y), fill=c((170, 124, 58)), width=max(1, int(r * .08)))
    for q, w, n in ((-.45, .62, 5), (.15, 1., 7)):
        d.arc((x - r * w, y + r * (q - .20), x + r * w, y + r * (q + .22)), 0, 180, fill=c((222, 168, 84)), width=max(1, int(r * .09)))
        for i in range(n):
            a = -1 + 2 * i / (n - 1)
            px, py = x + a * r * w, y + r * (q + .21 * math.sqrt(max(0, 1 - a * a)) - .10)
            d.ellipse((px - r * .085, py - r * .20, px + r * .085, py + r * .05), fill=c((255, 236, 184)))
    for i in range(5):
        a = -.8 + .4 * i
        d.line((x + a * r, y + r * .35, x, y + r * .80), fill=c((214, 196, 190)), width=max(1, int(r * .03)))


@art2d.cached
def mirror_png(side=0, pose=0, w=600, h=680, v=5):
    """the room behind the viewer, and in its mirror this one, and so on. side 1: somebody is in there"""
    im = Image.new('RGB', (w, h), '#1c1630')
    d = ImageDraw.Draw(im, 'RGBA')
    x0, y0, x1, y1 = 0., 0., float(w), float(h)
    glow = Image.new('RGB', (w, h), 0)
    gd = ImageDraw.Draw(glow)
    for lv in range(6):
        W, H = x1 - x0, y1 - y0
        k = .86 ** lv
        t = lambda c: hexmix(shade(c, -(1 - k) * .62), '#2c5a58', .05 + .055 * lv)
        X_, Y_ = lambda a: x0 + W * a, lambda a: y0 + H * a
        d.rectangle((x0, y0, x1, Y_(.20)), fill=t('#3a50a4'))
        for i in range(5):
            for j in range(2):
                sx, sy = X_(.1 + .2 * i + .1 * (j % 2)), Y_(.05 + .08 * j)
                q = max(.8, W * .008)
                d.ellipse((sx - q, sy - q, sx + q, sy + q), fill=t('#ffd98a'))
        d.rectangle((x0, Y_(.20), x1, Y_(.235)), fill=t('#d8a24a'))
        d.rectangle((x0, Y_(.235), x1, Y_(.68)), fill=t('#8a3a6c'))
        n = 9
        for i in range(-n, n * 2):                                # buttoned plum
            a = X_(i / n)
            d.line((a, Y_(.235), a + W * .445, Y_(.68)), fill=t('#5e2049'), width=max(1, int(W * .006)))
            d.line((a, Y_(.68), a + W * .445, Y_(.235)), fill=t('#5e2049'), width=max(1, int(W * .006)))
        d.rectangle((x0, Y_(.68), x1, Y_(.86)), fill=t('#7a4a2c'))
        for i in range(5):
            d.rectangle((X_(.03 + .2 * i), Y_(.71), X_(.17 + .2 * i), Y_(.83)), outline=t('#4e2c1a'), width=max(1, int(W * .008)))
        d.rectangle((x0, Y_(.68), x1, Y_(.69)), fill=t('#d8a24a'))
        d.rectangle((x0, Y_(.86), x1, y1), fill=t('#5a2850'))
        for q in (.10, .90):                                          # two wall lamps
            sx, sy = X_(q), Y_(.40)
            r = W * .028
            d.ellipse((sx - r, sy - r * 1.4, sx + r, sy + r * 1.4), fill=t('#ffe6b0'))
            gd.ellipse((sx - r * 2.4, sy - r * 2.4, sx + r * 2.4, sy + r * 2.4), fill=tuple(int(v * .55 * k) for v in (255, 190, 110)))
        cx = .5 + (-.05 if side == 0 else .05)
        a0, a1, b0, b1 = X_(cx - .285), X_(cx + .285), Y_(.27), Y_(.80)
        f = W * .028
        d.rectangle((a0 - f + W * .012, b0 - f + W * .016, a1 + f + W * .012, b1 + f + W * .016), fill=(16, 8, 20, 90))
        d.rectangle((a0 - f, b0 - f, a1 + f, b1 + f), fill=t('#d8a24a'))
        d.rectangle((a0 - f * .5, b0 - f * .5, a1 + f * .5, b1 + f * .5), outline=t('#8a5a24'), width=max(1, int(f * .22)))
        if side == 1 and lv == 1:                                     # nobody of the kind is in the room
            man = (X_(.075), Y_(1.02), H * .74)
        x0, y0, x1, y1 = a0, b0, a1, b1
        if lv:
            _lustre(d, (a0 + a1) / 2, b0 - H * .10, W * .13, k)
            gd.ellipse(((a0 + a1) / 2 - W * .16, b0 - H * .22, (a0 + a1) / 2 + W * .16, b0 + H * .06), fill=tuple(int(v * .5 * k) for v in (255, 200, 120)))
    if side == 1:                                                     # pose 0: he looks at us; 1, 2: he lifts his hat
        x, y, s = man
        c, hi, sk = '#241c34', '#4a3e68', '#f0c098'
        d.polygon([(x - s * .13, y), (x - s * .11, y - s * .46), (x + s * .11, y - s * .46), (x + s * .13, y), (x + s * .02, y), (x, y - s * .30), (x - s * .02, y)], fill=c)
        d.rounded_rectangle((x - s * .135, y - s * .70, x + s * .135, y - s * .36), int(s * .05), fill=hi)
        d.polygon([(x - s * .045, y - s * .70), (x + s * .045, y - s * .70), (x, y - s * .52)], fill='#f6eede')
        d.polygon([(x - s * .012, y - s * .68), (x + s * .012, y - s * .68), (x, y - s * .56)], fill='#c8302c')
        d.line((x - s * .12, y - s * .64, x - s * .17, y - s * .40), fill=hi, width=int(s * .07))
        el, ha = (((.17, .52), (.18, .38)), ((.24, .66), (.17, .84)), ((.25, .78), (.22, 1.0)))[pose]
        d.line((x + s * .11, y - s * .65, x + s * el[0], y - s * el[1], x + s * ha[0], y - s * ha[1]), fill=hi, width=int(s * .07), joint='curve')
        d.ellipse((x + s * (ha[0] - .035), y - s * (ha[1] + .035), x + s * (ha[0] + .035), y - s * (ha[1] - .035)), fill=sk)
        d.ellipse((x - s * .10, y - s * .93, x + s * .10, y - s * .69), fill=sk)
        d.arc((x - s * .055, y - s * .80, x, y - s * .75), 180, 360, fill='#5a3428', width=int(s * .022))
        d.arc((x, y - s * .80, x + s * .055, y - s * .75), 180, 360, fill='#5a3428', width=int(s * .022))
        for e in (-.038, .038):
            d.ellipse((x + e * s - 2.5, y - s * .855, x + e * s + 2.5, y - s * .815), fill='#241a24')
        hx, hy = ((x, y - s * .885), (x + s * .11, y - s * .97), (x + s * .20, y - s * 1.06))[pose]
        d.chord((hx - s * .11, hy - s * .13, hx + s * .11, hy + s * .11), 180, 360, fill=c)
        d.rounded_rectangle((hx - s * .15, hy - s * .025, hx + s * .15, hy + s * .012), 3, fill=c)
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    from PIL import ImageChops
    im = ImageChops.screen(im, glow)
    sh = Image.new('L', (w, h), 0)
    s = ImageDraw.Draw(sh)
    for a, b, k in ((.10, .30, 46), (.36, .42, 34), (.80, .94, 26)):  # the sheen of the glass itself
        s.polygon([(w * a, h), (w * b, h), (w * (b + .30), 0), (w * (a + .30), 0)], fill=k)
    im = Image.composite(Image.new('RGB', (w, h), '#cfe4ff'), im, sh.filter(ImageFilter.GaussianBlur(2)))
    return im.convert('RGBA')


@art2d.cached
def lustre_png(n=200):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    _lustre(ImageDraw.Draw(im), n / 2, n * .60, n * .40)
    return im


@art2d.cached
def ourselves_png(w=860, h=560, v=3):
    """the company as it sees itself: a white tower in golden light, the town a mist at its feet, a grateful tree"""
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=hexmix('#2c4a86', '#f0b878', min(1, t * 1.5)) if t < .67 else hexmix('#f0b878', '#7a5a78', (t - .67) * 3))
    r = random.Random(4)
    cl = Image.new('L', (w, h), 0)
    c = ImageDraw.Draw(cl)
    for _ in range(38):
        x, y, a = r.randrange(w), r.randrange(int(h * .1), int(h * .62)), r.randrange(40, 150)
        c.ellipse((x - a, y - a * .20, x + a, y + a * .20), fill=r.randrange(60, 150))
    im = Image.composite(Image.new('RGB', (w, h), '#ffe6c0'), im, cl.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(18):                                               # rays, all from behind the tower
        a = math.pi * (1 + (i + .5) / 18)
        d.polygon([(w * .5, h * .34), (w * .5 + 900 * math.cos(a - .035), h * .34 + 900 * math.sin(a - .035)), (w * .5 + 900 * math.cos(a + .035), h * .34 + 900 * math.sin(a + .035))], fill=(255, 240, 200, 54))
    for i in range(30):                                               # the town: small, low, grateful
        x = i * w / 29
        q = r.randrange(24, 60)
        d.rectangle((x - 18, h * .80 - q, x + 18, h * .86), fill='#7a5878' if i % 2 else '#8a6880')
    d.polygon([(w * .40, h * .86), (w * .425, h * .16), (w * .575, h * .16), (w * .60, h * .86)], fill='#f6f0ea')
    d.polygon([(w * .52, h * .16), (w * .575, h * .16), (w * .60, h * .86), (w * .53, h * .86)], fill='#b8b4d0')
    d.polygon([(w * .43, h * .16), (w * .50, h * .06), (w * .57, h * .16)], fill='#fffaf0')
    for j in range(22):
        y = h * (.20 + .029 * j)
        d.line((w * (.432 - .0010 * j), y, w * (.515 + .0004 * j), y), fill='#8a98c8', width=5)
    d.rectangle((0, h * .86, w, h), fill='#4e6a48')
    for i in range(9):                                                # nine trees, one tree
        x = w * (.06 + .11 * i)
        if abs(x - w / 2) > 90:
            d.ellipse((x - 22, h * .80, x + 22, h * .92), fill='#2f5038')
    d.rectangle((w * .47, h * .86, w * .53, h), fill='#e8dcc4')
    return im.convert('RGBA')


@art2d.cached
def wheel_card_png(w=240, h=160):
    im = Image.new('RGBA', (w, h), '#f6eed8')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), fill='#f4a878')
    d.rectangle((8, 104, w - 9, h - 9), fill='#2f8a98')
    d.rectangle((8, 96, w - 9, 106), fill='#7a4a34')
    for i in range(9):
        d.line((20 + i * 26, 104, 20 + i * 26, 128), fill='#7a4a34', width=5)
    cx, cy, r = 178, 58, 42
    for i in range(10):
        a = math.tau * i / 10
        d.line((cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)), fill='#fff4dc', width=3)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline='#c8302c', width=6)
    d.line((cx - 22, 98, cx, cy, cx + 22, 98), fill='#7a2a2c', width=5)
    for i in range(10):
        a = math.tau * i / 10
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse((x - 6, y - 5, x + 6, y + 7), fill=('#2f6ab0', '#f0c040')[i % 2])
    d.text((56, 44), 'WISH', font=art2d.font('Pacifico-Regular.ttf', 34), fill='#a8262a', anchor='mm')
    d.text((56, 78), 'YOU', font=art2d.font('Pacifico-Regular.ttf', 30), fill='#a8262a', anchor='mm')
    return im


@art2d.cached
def pane_light_png(w=720, h=320):
    """what the three windows let fall on the carpet"""
    a = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(a)
    for i in range(3):
        x = 150 + i * 200
        d.polygon([(x, 10), (x + 150, 10), (x + 110, h - 20), (x - 60, h - 20)], fill=84)
    q = Image.linear_gradient('L').resize((w, h)).point(lambda v: 255 - int(v * .85))
    from PIL import ImageChops
    im = Image.new('RGBA', (w, h), '#8c90cc')
    im.putalpha(ImageChops.multiply(a, q).filter(ImageFilter.GaussianBlur(9)))
    return im


@art2d.cached
def tally_png(w=130, h=300):
    """nineteen: three bundles and four"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    c = (255, 226, 178, 235)
    for j in range(4):
        y = 16 + j * 72
        for i in range(4):
            x = 22 + i * 26 + r.randrange(-3, 4)
            d.line((x, y + r.randrange(-4, 5), x + r.randrange(-4, 5), y + 50), fill=c, width=8)
        if j < 3:
            d.line((8, y + 44, w - 12, y + 6), fill=c, width=8)
    return im


# ================================================================================================= the shell
def frame_(g, u0, u1, y0, y1, w=.05, out=.05, m=None, d=0.):
    """a moulding around a rectangle on the wall"""
    a, b, z0, z1, m = X(u0), X(u1), Z(y1, d), Z(y0, d), m or au()
    for q in ((a - w, b + w, z1, z1 + w), (a - w, b + w, z0 - w, z0), (a - w, a, z0, z1), (b, b + w, z0, z1)):
        g.box(q[0], q[1], d - out, d, q[2], q[3], m)


def quilted(g, u0, u1, y0, y1):
    g.box(X(u0), X(u1), -.045, 0, Z(y1), Z(y0), ins.quilt(PLUM, .40, .42))
    frame_(g, u0, u1, y0, y1, .045, .075)


def pilaster(g, u, w=.46):
    x = X(u)
    m, m2 = wal(WAL2), wal(shade(WAL, -.12))
    g.box(x - w / 2, x + w / 2, -.11, 0, .30, Z(CORN), m)
    g.box(x - w / 2 + .09, x + w / 2 - .09, -.122, -.11, .55, Z(CORN) - .34, m2)
    g.box(x - w / 2 - .04, x + w / 2 + .04, -.15, 0, 0, .30, m2)
    g.box(x - w / 2 - .03, x + w / 2 + .03, -.14, 0, .30, .345, au())
    z = Z(CORN)
    g.box(x - w / 2 - .03, x + w / 2 + .03, -.15, 0, z - .24, z - .20, au())
    g.box(x - w / 2 - .06, x + w / 2 + .06, -.18, 0, z - .08, z, au())
    for i in range(3):                                                # three brass leaves for a capital
        a = x + (i - 1) * w * .30
        g.poly([(a - .055, -.135, z - .20), (a + .055, -.135, z - .20), (a + .075, -.165, z - .08), (a - .075, -.165, z - .08)], au(-.1))


def shell(K):
    x0, x1 = X(-30), X(K.W + 30)
    g = G('wall')
    hs = [(X(c - 20), X(c + 20), Z(WB), Z(WT)) for c in WINDOWS] + [(X(u - 26), X(u + 26), 0, Z(150)) for u in (90, 870)]
    g.holes(x0, x1, 0, Z(COVE) + .1, hs, 0, .30, wal())
    # dado: panels in walnut, everywhere but at doors
    top = Z(172)
    for a, b in ((22, 50), (148, 326), (604, 642), (658, 822), (906, 940)):
        n = max(1, round((b - a) / 34))
        s = (b - a) / n
        lo = Z(WB) - .10 if a == 658 else top
        for i in range(n):
            p, q = X(a + s * i) + .06, X(a + s * (i + 1)) - .06
            g.box(p, q, -.030, 0, .36, lo - .10, wal(shade(WAL2, -.06)))
            g.box(p + .09, q - .09, -.050, -.030, .45, lo - .19, wal(shade(WAL2, .06)))
        g.box(X(a) - .02, X(b) + .02, -.07, 0, lo - .03, lo + .03, au())
        g.box(X(a) - .02, X(b) + .02, -.045, 0, lo + .03, lo + .07, wal(WAL, 'x'))
        g.box(X(a) - .02, X(b) + .02, -.06, 0, 0, .26, wal(shade(WAL, -.35), 'x'))
        g.box(X(a) - .02, X(b) + .02, -.075, 0, .26, .285, au(-.15))
    for a, b in ((341, 425), (505, 588)):                             # under the mirrors only skirting and a strip of plum
        g.box(X(a) - .02, X(b) + .02, -.03, 0, .285, Z(204), ins.quilt(PLUM, .40, .42))
        g.box(X(a) - .02, X(b) + .02, -.06, 0, 0, .26, wal(shade(WAL, -.35), 'x'))
        g.box(X(a) - .02, X(b) + .02, -.075, 0, .26, .285, au(-.15))
    # buttoned plum
    for a, b, y in ((24, 48, 168), (150, 324, 168), (606, 640, 168), (908, 938, 168)):
        quilted(g, a, b, CORN + 6, y)
    for u in (12, 140, 334, 596, 650, 832, 948):
        pilaster(g, u)
    # cornice
    z0, z1 = Z(CORN), Z(COVE)
    g.box(x0, x1, -.10, 0, z0, z1, wal(shade(WAL, -.20), 'x'))
    g.box(x0, x1, -.17, 0, z0 - .01, z0 + .05, au())
    g.prism([(-.10, z1 - .12), (-.34, z1), (-.34, z1 + .05), (0, z1 + .05), (0, z1 - .12)], x0, x1, wal(WAL2, 'x'))
    g.box(x0, x1, -.37, -.34, z1 - .01, z1 + .06, au())
    for i in range(int((x1 - x0) / .30)):
        a = x0 + .30 * i
        if any(abs(U(a) - u) < w for u, w in ((237, 40), (741, 34))):
            continue
        g.box(a, a + .13, -.16, -.10, z1 - .16, z1 - .10, au(-.05))
    g.build()
    # hidden lamps in the cornice: the blue glows from below
    for i in range(6):
        geo.light('AREA', (X(K.W * (i + .5) / 6), -.62, z1 + .10), 62, '#ffdcae', X(150), (math.radians(188), 0, 0), .16)


def cv(u, y, o=0.):
    """a point of the cove: screen x u, screen line y; o = metres in front of it"""
    lo, hi = 0., 1.25
    f = lambda t: COVE + 8.652 * Q * (1 - math.cos(t)) - 26.63 * Q * math.sin(t)
    for _ in range(26):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > y else (lo, m)
    r = Q - o
    return X(u), -Q + r * math.cos(lo), Z(COVE) + r * math.sin(lo)


def star(g, u, y, r=2.4, m=None, o=.03, turn=0.):
    p = []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5 + turn
        q = r * (1. if i % 2 == 0 else .44)
        p.append(cv(u + q * math.cos(a), y - q * math.sin(a), o))
    c = cv(u, y, o + .05)
    for i in range(10):
        g.poly([p[i], p[(i + 1) % 10], c], m or emit('#f0be68' if i % 2 else '#c08a40', .8, .95))


FIGURES = dict(                                                       # what the company sees in the sky: (joints, lines)
    umbrella=([(-34, 6), (-20, -14), (0, -22), (20, -14), (34, 6), (0, 6), (0, 26), (8, 32), (15, 25)], ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (2, 5), (5, 6), (6, 7), (7, 8))),
    cloche=([(-36, 18), (36, 18), (-26, 12), (-22, -6), (0, -18), (22, -6), (26, 12), (0, -27)], ((0, 1), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2), (4, 7))),
)


def cove(K):
    x0, x1 = X(-30), X(K.W + 30)
    g = G('cove')
    n = 22
    P = lambda t, o=0.: (-Q + (Q - o) * math.cos(t), Z(COVE) + (Q - o) * math.sin(t))
    m = flat(BLUE, .55)
    g.sheet(lambda u, v: (x0 + (x1 - x0) * u, *P(1.24 * v)), 30, n, m)
    g.build()
    g = G('cove brass')
    for u in (12, 140, 334, 596, 650, 832, 948):
        g.tube([(X(u), *P(1.24 * i / 18, .02)) for i in range(19)], .085, wal(WAL2), 8)
        for s in (-4.2, 4.2):
            g.tube([(X(u + s), *P(1.24 * i / 18, .0)) for i in range(19)], .028, au(), 6)
    for y in (84, 40, -8):
        a = cv(0, y, .01)
        g.tube([(x0, a[1], a[2]), (x1, a[1], a[2])], .030, au(), 6)
    g.build()
    dim = emit('#c8944a', .5, .62)
    g = G('stars noink')
    for name, u in (('umbrella', 237), ('cloche', 741)):
        J, L = FIGURES[name]
        for a, b in L:
            p, q = J[a], J[b]
            g.tube([cv(u + p[0] + (q[0] - p[0]) * k / 5, 40 + p[1] + (q[1] - p[1]) * k / 5, .02) for k in range(6)], .016, au(), 5)
        for q in J:
            star(g, u + q[0], 40 + q[1], 3.4, emit('#ffd890', 1.6, 1.25))
    far = lambda u, y: all(abs(u - c) > 46 or abs(y - 42) > 36 for c in (237, 741))
    i = 0
    for u in range(26, 950, 16):
        for y in (76, 60, 44, 28, 12, -4, -20):
            v = u + (8 if (y // 16) % 2 else 0)
            if min(abs(v - q) for q in (12, 140, 334, 596, 650, 832, 948)) < 9 or not far(v, y) or 416 < v < 514 and y < 70:
                continue
            if (v, y) != (578, 60):
                star(g, v, y, 2.0, dim)
            i += 1
    g.build()
    # one of them has had enough
    with grab() as o:
        g = G('loose star')
        p = cv(570, 60, .06)
        x, y = p[0], p[1] - .12
        z = p[2]
        g.tube([(x, y, z), (x, y, z - 1.02)], .008, flat('#e8d8b0', .6), 4)
        pts = [(x + (.12 if i % 2 == 0 else .053) * math.cos(math.pi / 2 + math.pi * i / 5), z - 1.12 + (.12 if i % 2 == 0 else .053) * math.sin(math.pi / 2 + math.pi * i / 5)) for i in range(10)]
        g.slab(pts, y - .02, y + .01, emit('#ffd890', 2., 1.4))
        g.build()
    K.sprite('loose_star', 'sway', 570, SY(z, y), o, amp=9, speed=1.7)
    # names, the way one names stars
    for t, u, w in (('THE UMBRELLA', 237, 2.2), ('THE CLOCHE', 741, 1.8)):
        geo.text(t, X(u), Z(100.2, -.18), .165, emit('#ffe0a0', 2, 1.5), CAPS, y=-.18, ext=.012, bev=0, width=w, name='frieze sharp')


# ================================================================================================= doors
def door(K, u, words):
    """the leaves and what is behind them belong to the game (lift_door.gd); here is the frame, and shut leaves in case nobody draws any"""
    a, b, z = X(u - 26), X(u + 26), Z(150)
    g = G('door')
    for s in (-1, 1):
        p, q = (a, X(u) - .006) if s < 0 else (X(u) + .006, b)
        g.box(p, q, .10, .14, 0, z, paint('#b88c44', .25, .05, .1, metal=.6))
        g.box(p + .10, q - .10, .085, .10, .16, z - .16, paint('#9a7236', .28, .05, .1, metal=.6))
    g.box(a, b, .14, .30, 0, z, flat(NIGHT))
    # architrave: walnut, brass, black stone; over it a sunrise of brass rods
    st_ = marble('#241a2c', '#5a3a60', .5, .12)
    for p, q in ((a - .26, a), (b, b + .26)):
        g.box(p, q, -.10, 0, 0, z + .26, st_)
        g.box(p - .03, q + .03, -.13, 0, 0, .28, wal(shade(WAL, -.3)))
    g.box(a, b, -.10, 0, z, z + .26, st_)
    for w, m in ((.0, au()), (.24, au())):
        frame_(g, u - 26 - w * 28, u + 26 + w * 28, 150 - w * 26.63, 214, .035, .13, m)
    g.box(a - .32, b + .32, -.20, 0, z + .28, z + .36, wal(WAL2, 'x'))
    g.box(a - .34, b + .34, -.22, 0, z + .36, z + .39, au())
    g.box(a, b, -.46, 0, 0, .012, brass())                           # sill
    g.build()


def left_end(K):
    door(K, 90, 'LOBBY')
    # over the lintel: where it leads
    g = G('lobby plate')
    x, z = X(90), Z(126, -.05)
    g.slab([(x + 1.02 * math.cos(t), Z(139) + .86 * math.sin(t)) for t in (math.pi * i / 24 for i in range(25))], -.05, 0, wal(shade(WAL, -.25)))
    for i in range(1, 12):
        t = math.pi * i / 12
        g.tube([(x + .42 * math.cos(t), -.065, Z(139) + .36 * math.sin(t)), (x + .96 * math.cos(t), -.065, Z(139) + .80 * math.sin(t))], .016, au(), 6)
    g.ring(x, 0, Z(139), .0, .40, -.10, -.05, flat('#1c1a2c', .3), 24, 0, math.pi)
    g.ring(x, 0, Z(139), .40, .44, -.12, -.05, au(), 24, 0, math.pi)
    g.build()
    geo.text('LOBBY', x, Z(135), .19, emit('#ffe0a0', 3, 1.7), WIDE, y=-.105, ext=.002, bev=0, width=.64, name='t sharp')
    # the operator's seat, folded up, and what one is to do instead
    x = X(35)
    put(paper_png((('KINDLY', WIDE, 60, 44, '#f4e4c0'), ('STAND.', WIDE, 74, 108, '#f4e4c0')), '#2a1830', 170, 150, '#d8a24a'), 36, 143, .66, .56, .06, glow=.3)
    g = G('seat')
    g.box(x - .36, x + .36, -.10, -.03, .70, 1.34, wal(shade(WAL, -.1)))
    g.box(x - .30, x + .30, -.17, -.10, .76, 1.28, ins.quilt('#8a3a6a', .18, .4))
    g.tube([(x - .33, -.12, .70), (x - .33, -.05, .42), (x - .33, 0, .40)], .018, brass(), 6)
    g.tube([(x + .33, -.12, .70), (x + .33, -.05, .42), (x + .33, 0, .40)], .018, brass(), 6)
    g.build()
    # right of the door the certificate would crowd the pilaster, so it hangs beyond it (see piano_bay)


# ================================================================================================= Walter's corner
def piano_bay(K):
    # the company, by itself
    u, y, w, h = 238, 138, 2.72, 1.60
    x, z = X(u), Z(y)
    g = G('gilt frame')
    for k, (a, o) in enumerate(((.20, .09), (.14, .13), (.05, .10))):
        g.holes(x - w / 2 - a, x + w / 2 + a, z - h / 2 - a, z + h / 2 + a, [(x - w / 2, x + w / 2, z - h / 2, z + h / 2)], -.045 - o, -.045, au((-.14, .06, -.25)[k]))
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.ball(x + sx * (w / 2 + .13), -.17, z + sz * (h / 2 + .13), .10, au(.1), 10, ry=.05)
    g.tube([(x - .7, -.14, z + h / 2 + .32), (x + .7, -.14, z + h / 2 + .32)], .04, brass(), 8)     # picture lamp
    g.tube([(x, -.05, z + h / 2 + .20), (x, -.14, z + h / 2 + .32)], .014, brass(), 6)
    g.box(x - 1.12, x + 1.12, -.19, -.12, z - h / 2 - .25, z - h / 2 - .01, flat('#2a1626', .3))
    frame_(g, u - 31, u + 31, SY(z - h / 2 - .02, 0), SY(z - h / 2 - .24, 0), .02, .20)
    g.build()
    put(ourselves_png(), u, y, w, h, .06, glow=.30, name='card')
    geo.text('A VIEW OF OURSELVES', x, z - h / 2 - .13, .15, emit('#ffe6b4', 2, 1.4), CAPS, y=-.194, ext=.001, bev=0, width=1.98, name='t sharp')
    geo.light('AREA', (x, -.42, z + h / 2 + .30), 24, '#ffdca0', 1.5, (math.radians(36), 0, 0), .06)
    K.glow(u, y, 40, '#ffe0a0', .10)
    put(wheel_card_png(), u + 37, y + 13, .80, .54, .21, rot=-.13, glow=.34)                       # tucked into the corner of it
    # requests
    put(paper_png((('REQUESTS', WIDE, 60, 34, '#3a1830'), ('ARE WELCOME', WIDE, 46, 80, '#3a1830'), ('ON OTHER FLOORS', WIDE, 46, 122, '#8a2440')), '#ecdcb4', 230, 156, '#a87830'), 170, 128, 1.12, .78, .085, glow=.24)
    # a shelf: metronome, tea, music lying on its face
    x, z = X(171), Z(163, -.2)
    g = G('shelf')
    g.box(x - .62, x + .62, -.32, -.045, z - .05, z, wal(WAL2, 'x'))
    for s in (-.48, .48):
        g.tube([(x + s, -.05, z - .30), (x + s, -.10, z - .16), (x + s, -.28, z - .06)], .018, brass(), 6)
    for i in range(5):
        g.box(x - .56 + .012 * i, x - .08 + .02 * (i % 2), -.30, -.08, z + .014 * i, z + .014 * i + .010, flat('#f0e8d4' if i % 2 else '#dccfb0', .9))
    g.lathe([(.04, 0), (.055, .02), (.075, .12), (.066, .12), (0, .10)], x - .30, -.18, z + .072, flat('#e8ecf4', .2), 14)
    m = wal('#8a4424')
    q = x + .30
    g.prism([(-.27, z), (-.09, z), (-.13, z + .52), (-.23, z + .52)], q - .15, q + .15, m)
    g.poly([(q - .16, -.285, z + .02), (q + .16, -.285, z + .02), (q + .075, -.245, z + .50), (q - .075, -.245, z + .50)], flat('#f0dcaa', .5))
    g.box(q - .18, q + .18, -.30, -.07, z, z + .05, m)
    g.build()
    with grab() as o:                                                 # it keeps on
        g = G('pendulum flat')
        g.poly([(q - .010, -.305, z + .08), (q + .010, -.305, z + .08), (q + .010, -.305, z + .60), (q - .010, -.305, z + .60)], flat('#2a2030', .4))
        g.box(q - .04, q + .04, -.315, -.306, z + .38, z + .46, flat('#c8302c', .4))
        g.build()
    K.sprite('metronome', 'sway', U(q), SY(z + .08, -.31), o, amp=17, speed=4.4)
    # nineteen
    put(tally_png(), 334, 152, .30, .72, .128, glow=.30)
    # his hook, his coat
    x = X(311)
    z = Z(131)
    g = G('hook')
    g.box(x - .10, x + .10, -.075, -.045, z - .06, z + .10, wal('#a8804c'))
    g.tube([(x, -.07, z), (x, -.16, z - .02), (x, -.17, z + .06)], .016, iron(), 6)
    g.build()
    with grab() as o:
        g = G('coat')
        c, c2 = cloth('#4a6a74'), cloth('#38525c')
        w = lambda v: .13 + .16 * min(1, v * 4) + .06 * v
        g.sheet(lambda u, v: (x + (u - .5) * 2 * w(v), -.13 - .06 * math.sin(u * 17) * v - .07 * math.sin(math.pi * u), z + .02 - 1.30 * v), 18, 10, c)
        for s in (-1, 1):
            g.tube([(x + s * .24, -.15, z - .20), (x + s * .33, -.17, z - .55), (x + s * .31, -.19, z - .86)], [.075, .070, .055], c2, 8)
        g.tube([(x - .13, -.24, z - .02), (x - .10, -.27, z - .34), (x - .12, -.27, z - .78)], .05, cloth('#d8883a'), 6)     # a scarf somebody knitted
        g.tube([(x + .12, -.24, z - .02), (x + .10, -.27, z - .30), (x + .11, -.27, z - .60)], .05, cloth('#d8883a'), 6)
        g.build()
        g = G('cap')
        g.ball(x, -.20, z + .10, .17, flat('#6a5a4a', .9), 14, rz=.075, ry=.13)
        g.box(x - .13, x + .13, -.36, -.24, z + .045, z + .065, flat('#54463a', .9))
        g.build()
    K.sprite('coat', 'sway', 311, SY(z + .12, -.17), o, amp=1.5, speed=.9, unless='quest:harold3=done')
    # palm between door and piano bay
    ins.plant(K, 140, 217, 'palm' if 'palm' in str(ins.plant.__doc__) else 'rubber', h=1.45, pot_=None)


# ================================================================================================= mirrors and dial
def mirror(K, u, side):
    y0, y1 = 112, 197
    a, b, z0, z1 = X(u - 37), X(u + 37), Z(y1), Z(y0)
    g = G('mirror frame')
    for k, (w, o) in enumerate(((.16, .07), (.10, .11), (.035, .08))):
        g.holes(a - w, b + w, z0 - w, z1 + w, [(a, b, z0, z1)], -o, 0, au((-.12, .08, -.22)[k]))
    x = (a + b) / 2
    for s in (-1, 1):                                                 # scrolls and a shell on top
        g.tube([(x + s * (.10 + .52 * t), -.10, z1 + .14 + .13 * math.sin(math.pi * t) * (1 - .4 * t)) for t in (i / 8 for i in range(9))], [.05 - .003 * i for i in range(9)], au(), 8)
        g.ball(x + s * .66, -.10, z1 + .15, .06, au(.1), 10)
    for i in range(7):
        t = math.pi * (i + .5) / 7
        g.tube([(x, -.11, z1 + .10), (x + .17 * math.cos(t), -.12, z1 + .10 + .19 * math.sin(t))], [.03, .045], au(.08 if i % 2 else -.08), 6)
    g.build()
    hang = lambda p: geo.card(mirror_png(side, p), x, (z0 + z1) / 2, b - a, z1 - z0, y=-.012, rough=.25, glow=.62, name='card mirror')
    if side:
        cards = [hang(p) for p in range(3)]

        def pose(i):
            for k, c in enumerate(cards):
                c.hide_render = k != i
        K.anim('gentleman', (512, 552, 126, 196), 3, 5, pose, mode='pingpong', wait=[7, 16])
    else:
        hang(0)
    with grab() as o:                                                 # in there it swings later still
        geo.card(lustre_png(), x, z1 - .42, .98, .98, y=-.03, glow=.95, name='card reflection noink')
    K.sprite(f'reflection{side}', 'sway', u, SY(z1 + .02, -.03), o, amp=1.6, speed=.85)
    K.glow(u, 136, 30, '#ffd8a0', .10)


def sconce(K, u, y, name=None):
    x, z = X(u), Z(y)
    g = G('sconce')
    g.lathe([(0, -.04), (.09, -.035), (.10, 0)], x, -.12, z - .06, au(), 16, 'y')
    for s in (-1, 1):
        g.tube([(x, -.14, z - .06), (x + s * .10, -.22, z - .16), (x + s * .19, -.24, z - .10), (x + s * .19, -.24, z)], .017, au(), 7)
        g.lathe([(.02, 0), (.055, .01), (.045, .03)], x + s * .19, -.24, z, au(.1), 12)
    g.build()
    with grab() as o:
        g = G('sconce light noink')
        for s in (-1, 1):
            g.tube([(x + s * .19, -.24, z + .03), (x + s * .19, -.24, z + .12)], .017, flat('#fff4dc', .4), 7)
            g.ball(x + s * .19, -.24, z + .165, .026, emit('#ffce78', 9, 3.2), 8, rz=.05)
        g.build()
        geo.light('POINT', (x, -.42, z + .16), 11, '#ffc880', .10)
    if name:
        K.flicker(name, (u - 34, u + 34, y - 34, y + 40), o, 'buzz', every=[7, 19])
    K.glow(u, y - 5, 20, '#ffd088', .14, 'flame', link=name or '')


def middle(K):
    mirror(K, 383, 0)
    mirror(K, 547, 1)
    # ---- the dial (lift_ride.gd: centre 465/150, arc 21, needle 18, number below it)
    x, z = X(465), Z(150)
    g = G('dial wall')
    g.box(X(430), X(500), -.05, 0, .30, Z(CORN), wal(WAL2))
    g.box(X(434), X(496), -.065, -.05, .5, Z(170), wal(shade(WAL2, -.14)))
    e = 26.63 / 28                                                    # circles on the screen are what the needle needs
    R_ = lambda r: r / 28 / 1.
    arc = lambda r, n=36, a0=0., a1=math.pi: [(x + R_(r) * math.cos(a0 + (a1 - a0) * i / n), z + R_(r) / e * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    low = [(x - R_(34), z - .50), (x + R_(34), z - .50)]
    g.slab(low + arc(34), -.10, -.05, au(-.10))
    g.slab([(x - R_(32), z - .43), (x + R_(32), z - .43)] + arc(32), -.115, -.10, flat('#f0dfb4', .4))
    g.slab([(x - R_(22.2), z - .02), (x + R_(22.2), z - .02)] + arc(22.2), -.122, -.115, flat('#241630', .35))      # dark, so that the hand can be read
    g.box(x - .46, x + .46, -.135, -.115, z - .42, z - .03, au(.05))
    g.box(x - .41, x + .41, -.140, -.135, z - .385, z - .065, flat('#1a1020', .3))
    for s in (-1, 1):                                                 # two gilded wings hold it up
        for i in range(5):
            g.tube([(x + s * (R_(20) + .10 * i), -.12, z - .52 - .05 * i), (x + s * (R_(33) + .02), -.13, z - .70 + .09 * i)], [.05, .02], au(-.05 + .04 * i), 6)
    g.ball(x, -.12, z + R_(36) / e, .09, au(.1), 12)
    for lv in range(1, 32):                                           # one mark for every floor
        t = math.pi - math.pi * (lv - 1) / 30
        p = lambda r: (x + R_(r) * math.cos(t), -.119, z + R_(r) / e * math.sin(t))
        g.tube([p(23.2), p(25.2 if lv not in (1, 4, 8, 12, 20, 27, 31) else 25.4)], .008 if lv not in (1, 4, 8, 12, 20, 27, 31) else .016, flat('#6a4420'), 4)
    t = math.pi - math.pi * 12 / 30                                   # thirteen has been polished until it was gone
    g.ball(x + R_(28.6) * math.cos(t - .05), -.116, z + R_(28.6) / e * math.sin(t - .05), .078, emit('#fffbe8', 1.5, 1.35), 16, ry=.004)
    g.build()
    for lv in (1, 4, 8, 12, 20, 27, 31):
        t = math.pi - math.pi * (lv - 1) / 30
        t -= -.045 if lv == 12 else -.03 if lv == 31 else 0
        geo.text(str(lv), x + R_(28.8) * math.cos(t), z + R_(28.8) / e * math.sin(t) + (.05 if lv in (1, 31) else 0), .165, flat('#3a1a2c'), WIDE, y=-.117, ext=.001, bev=0, name='t sharp')
    K.glow(465, 142, 26, '#ffe2b0', .10)
    sconce(K, 439, 118, 'candles_w')
    sconce(K, 491, 118, 'candles')
    put(paper_png((('IN AN EMERGENCY', WIDE, 44, 34, '#ecd6a4'), ('KINDLY RING THE BELL', WIDE, 40, 82, '#ecd6a4'), ('IN THE LOBBY.', WIDE, 44, 130, '#ecd6a4')), '#3a1c30', 260, 164, '#b8843c'), 465, 189, 1.34, .85, .085, glow=.16)
    # ---- a banquette nobody has sat on
    y, d = 217, D(217)
    x = X(383)
    g = G('banquette')
    c = ins.quilt('#8a3468', .26, .5)
    g.box(x - 1.28, x + 1.28, d, -.02, .30, .44, c)
    g.box(x - 1.30, x + 1.30, d - .01, -.02, .22, .30, wal(WAL2, 'x'))
    for s in (-1, 1):
        g.lathe([(.03, 0), (.045, .03), (.03, .06), (.05, .20)], x + s * 1.20, d + .06, .02, au(), 10)
        g.tube([(x + s * 1.16, d + .02, .535), (x + s * 1.16, -.03, .535)], .105, c, 12)
        g.lathe([(0, -.012), (.045, -.010), (.06, 0)], x + s * 1.16, d + .012, .535, au(), 12, 'y')
    for i in range(43):                                               # fringe
        a = x - 1.27 + 2.54 * i / 42
        g.box(a - .018, a + .018, d - .016, d - .010, .10 + .015 * (i % 2), .22, au(-.05))
    g.build()
    g = G('ball')                                                     # it came in on the twentieth
    g.ball(x + .52, d + .20, .475, .045, flat('#f6f4ee', .3), 12)
    g.build()
    # ---- a console with one mint
    x = X(547)
    g = G('console')
    z = .82
    g.box(x - .98, x + .98, d - .01, -.02, z - .05, z, marble('#e8dcdc', '#a07890', .5, .1))
    g.box(x - .92, x + .92, d + .03, -.02, z - .20, z - .05, au(-.08))
    for s in (-1, 1):
        g.tube([(x + s * .84, d + .06, z - .18), (x + s * .92, d + .02, z - .42), (x + s * .70, d + .10, .20), (x + s * .80, d + .05, .02)], [.05, .06, .035, .045], au(), 8)
    g.tube([(x - .72, d + .10, .20), (x, d + .06, .30), (x + .72, d + .10, .20)], .025, au(), 7)
    g.lathe([(.05, 0), (.10, .02), (.13, .14), (.08, .30), (.06, .38), (.09, .42), (.07, .42), (0, .34)], x + .40, -.17, z, paint('#2c4aa0', .12, .0, .0, coat=1.), 20)
    r = random.Random(12)
    for i in range(9):                                                # white roses, all bowing the same way
        t = -1.0 + .25 * i
        a, b, q = x + .40 + .40 * math.sin(t), -.17 - .07 * math.cos(3 * t), z + .52 + .34 * math.cos(t) - .05 * (i % 2)
        g.tube([(x + .40, -.17, z + .36), (a, b, q)], .009, flat('#3f7a4a'), 4)
        g.ball(a, b, q, .072, flat('#fff4ee', .7), 10)
        g.ball(a - .012, b - .05, q + .005, .034, flat('#f0c8c0', .7), 8)
        g.leaves(a, b + .03, q - .10, .10, .10, leaf('#3f7a4a', '#5a9a5a'), n=6, size=.07)
    g.lathe([(.06, 0), (.03, .03), (.03, .06), (.17, .15), (.18, .17), (.16, .16), (0, .07)], x - .42, -.17, z, glass('#d8ecf8', .3, .02, 0.), 20)
    g.ball(x - .42, -.17, z + .10, .035, flat('#8ae0b8', .3), 10)
    g.build()
    geo.card(paper_png((('ONE MINT', WIDE, 60, 40, '#3a1830'),), '#f8f0da', 190, 80, '#a87830'), x - .66 + .62, z + .10, .46, .20, y=d + .04, glow=.3, name='card sharp')
    # ---- where one would look for buttons
    x, z = X(622), Z(143)
    g = G('chosen')
    g.box(x - .50, x + .50, -.10, -.045, z - .62, z + .62, au(-.02))
    g.box(x - .45, x + .45, -.108, -.10, z - .57, z + .57, flat('#241630', .3))
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.ball(x + sx * .475, -.105, z + sz * .595, .014, iron(), 6)
    g.build()
    for i, (t, h) in enumerate((('YOUR FLOOR', .19), ('HAS BEEN', .19), ('CHOSEN', .25), ('FOR YOU.', .19))):
        geo.text(t, x, z + .42 - .28 * i, h, emit('#ffe2ac', 2, 1.35), WIDE, y=-.112, ext=.001, bev=0, width=.80, name='t sharp')
    geo.light('POINT', (x, -.55, Z(116)), 9, '#ffd8a0', .1)


# ================================================================================================= the windows
def windows(K):
    g = G('window frames')
    for c in WINDOWS:
        a, b, z0, z1 = X(c - 20), X(c + 20), Z(WB), Z(WT)
        g.holes(a - .11, b + .11, z0 - .10, z1 + .10, [(a, b, z0, z1)], -.07, 0, au(-.06))
        g.holes(a - .05, b + .05, z0 - .05, z1 + .05, [(a, b, z0, z1)], -.10, -.07, au(.10))
    g.box(X(658), X(822), -.24, 0, Z(WB) - .16, Z(WB) - .10, marble('#e8dcdc', '#a07890', .5, .1))     # one long sill
    for u in (664, 713, 767, 816):                                    # handrail
        g.tube([(X(u), 0, .52), (X(u), -.16, .52)], .018, brass(), 6)
    g.tube([(X(660), -.17, .52), (X(820), -.17, .52)], .032, brass(), 10)
    g.build()
    # curtains fit for a view
    v = cloth('#a03a70')
    for a, b, s in ((653, 667, 1), (813, 829, -1)):
        g = G('curtain')
        x0, x1 = X(a), X(b)
        g.sheet(lambda u, w: (x0 + (x1 - x0) * u + s * .10 * math.sin(math.pi * min(1, w * 1.4)) * (.5 - s * (u - .5)) * -1,
                              -.19 + .045 * math.sin(u * 19), Z(112) + (Z(206) - Z(112)) * w), 26, 14, v)
        x = X(a + 4 if s > 0 else b - 4)
        g.tube([(x0 - .02, -.27, Z(172)), ((x0 + x1) / 2, -.30, Z(174)), (x1 + .02, -.27, Z(172))], .028, au(), 7)
        g.build()
    g = G('pelmet')
    g.box(X(652), X(830), -.34, -.08, Z(108), Z(CORN + .5), au(-.04))
    n = 5
    for i in range(n):                                                # swags
        a, b = X(653) + (X(829) - X(653)) * i / n, X(653) + (X(829) - X(653)) * (i + 1) / n
        z = Z(108)
        g.sheet(lambda u, w: (a + (b - a) * u, -.30 - .09 * math.sin(math.pi * w) - .03 * math.sin(w * 16), z - w * (.13 + .30 * math.sin(math.pi * u))), 14, 10, v)
        g.tube([(a + (b - a) * t, -.31, z - .13 - .30 * math.sin(math.pi * t) - .015) for t in (k / 12 for k in range(13))], .026, au(.05), 6)
    g.build()
    for i in range(1, n):                                             # tassels between them
        if i in (1, 4):
            x = X(653) + (X(829) - X(653)) * i / n
            z = Z(110)
            with grab() as o:
                q = G('tassel')
                q.tube([(x, -.40, z + .05), (x, -.40, z - .28)], .012, au(), 5)
                q.ball(x, -.40, z - .31, .055, au(.1), 10)
                q.lathe([(.075, -.30), (.055, -.02), (.02, 0)], x, -.40, z - .33, au(-.08), 14)
                q.build()
            K.sprite(f'tassel{i}', 'sway', U(x), SY(z + .05, -.40), o, amp=4, speed=1.3 + .2 * i)
    # what it is called
    g = G('view plate')
    x, z = X(740), .27
    x, z = X(740), Z(206.5, -.05)
    g.box(x - .74, x + .74, -.085, -.05, z - .13, z + .13, flat('#2a1626', .3))
    frame_(g, 740 - 20.5, 740 + 20.5, SY(z + .13, 0), SY(z - .13, 0), .02, .095)
    g.build()
    geo.text('THE VIEW', x, z, .175, emit('#ffe6b4', 2, 1.4), CAPS, y=-.088, ext=.001, bev=0, width=1.15, name='t sharp')
    # cold light from out there, on sill and carpet
    for c in WINDOWS:
        geo.light('AREA', (X(c), -.02, Z(150)), 16, '#a8c4ff', 1.3, (math.radians(-62), 0, 0), 2.0)
    K.glow(740, 156, 52, '#a8c0ff', .09)


# ================================================================================================= the right end
def right_end(K):
    door(K, 870, '31')
    x, z = X(870), Z(127, -.1)
    g = G('31 box')
    g.box(x - .62, x + .62, -.16, 0, z - .38, z + .38, au(-.05))
    g.box(x - .56, x + .56, -.17, -.16, z - .32, z + .32, flat('#1a1024', .25))
    for s in (-1, 1):
        for i in range(3):
            g.tube([(x + s * .64, -.07, z - .26 + .26 * i), (x + s * (1.02 - .10 * abs(i - 1)), -.05, z - .26 + .26 * i)], [.035, .012], au(), 6)
    g.build()
    with grab() as o:
        geo.text('31', x, z, .46, emit('#ffc060', 5, 2.4), WIDE, y=-.174, ext=.002, bev=0, name='t sharp')
        geo.light('POINT', (x, -.5, z - .05), 16, '#ffbc68', .12)
    K.flicker('thirtyone', (836, 904, 104, 152), o, 'buzz', every=[9, 24])
    K.glow(870, 127, 30, '#ffc070', .20, link='thirtyone')
    # what it may carry
    put(paper_png((('THIS LIFT', WIDE, 34, 26, '#3a1830'), ('CARRIES', WIDE, 34, 60, '#3a1830'), ('40 GUESTS', WIDE, 44, 104, '#8a2440'), ('OR', WIDE, 30, 142, '#3a1830'), ('1 PIANO.', WIDE, 50, 182, '#8a2440'),
                   ('NOT BOTH.', WIDE, 34, 228, '#3a1830')), '#f4ead0', 160, 256, '#a87830'), 923, 137, .82, 1.32, .085, glow=.26)
    x, d = X(924), D(217)
    g = G('sand')
    g.lathe([(0, 0), (.17, 0), (.23, .42), (.245, .43), (.22, .42), (0, .40)], x, d + .24, 0, paint('#b8342c', .25, .05, .1, coat=.6), 24)
    g.lathe([(0, .46), (.10, .44), (.21, .41)], x, d + .24, 0, flat('#e8d0a0', .95), 20)
    g.tube([(x + .235 * math.cos(t), d + .22, .42 - .16 * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))], .012, brass(), 6)
    g.box(x + .02, x + .10, d + .20, d + .28, .42, .60, flat('#6aa0d8', .5))     # a child's spade. Whose?
    g.tube([(x + .06, d + .24, .58), (x + .10, d + .22, .84)], .016, flat('#f0c040', .5), 6)
    g.build()
    geo.card(paper_png((('SAND', WIDE, 60, 34, '#fff4dc'), ('(IMPORTED)', WIDE, 40, 80, '#fff4dc')), '#b8342c', 170, 104), x, .19, .34, .21, y=d - .005, glow=.3, name='card sharp')


# ================================================================================================= the chandelier
def chandelier(K):
    x, y, u = X(465), -2.7, 465
    zb = Z(100, y)                                                    # its lowest point
    r = random.Random(3)
    with grab() as o:
        g = G('chandelier')
        cr, cr2 = emit('#ffeccc', 1.2, 1.15), flat('#e8d8e8', .08, 1.)
        g.tube([(x, y, zb + .5), (x, y, zb + 7)], .035, au(), 8)
        g.lathe([(0, .0), (.10, .03), (.16, .12), (.09, .22), (.05, .30), (.14, .42), (.20, .60), (.10, .80), (.05, .95), (.09, 1.15), (.15, 1.35), (.06, 1.6), (.04, 2.6), (.12, 2.75), (.03, 2.95)], x, y, zb + .25, au(), 18)
        g.ball(x, y, zb + .12, .13, cr, 12)
        L = []
        for R0, z, n, h in ((1.75, zb + .78, 14, .0), (1.12, zb + 1.72, 10, .2), (.58, zb + 2.62, 6, .4)):
            pts = [(x + R0 * math.cos(math.tau * i / 40), y + R0 * math.sin(math.tau * i / 40), z) for i in range(41)]
            g.tube(pts, .038, au(), 7)
            g.tube([(p[0], p[1], p[2] - .09) for p in pts], .016, au(-.1), 5)
            for i in range(n):
                a = math.tau * (i + h) / n
                c, s = math.cos(a), math.sin(a)
                p = (x + R0 * c, y + R0 * s, z)
                g.tube([(x + .06 * c, y + .06 * s, z + .10), (x + R0 * .45 * c, y + R0 * .45 * s, z - .16), (x + R0 * .85 * c, y + R0 * .85 * s, z - .12), p], .020, au(-.06), 6)
                g.lathe([(.02, 0), (.075, .03), (.055, .05)], *p, au(.1), 10)
                g.tube([(p[0], p[1], z + .04), (p[0], p[1], z + .19)], .024, flat('#fff4dc', .4), 7)
                L.append((p[0], p[1], z + .255))
                g.ball(p[0], p[1], z - .17, .050, cr if i % 2 else cr2, 7, rz=.085)
            up = z + .80
            for i in range(n * 2):                                    # chains of crystal from tier to tier
                a = math.tau * (i + .25) / (n * 2)
                c, s = math.cos(a), math.sin(a)
                for k in range(8):
                    t = k / 7
                    q = R0 + (R0 * .52 - R0) * t
                    zz = z + (up - z) * t - .20 * math.sin(math.pi * t)
                    g.ball(x + q * c, y + q * s, zz, .026, cr2 if (i + k) % 3 else cr, 5)
            for i in range(n * 2):                                    # and a skirt of drops
                a = math.tau * (i + .25) / (n * 2)
                zz = z - .15 - .05 * (i % 2)
                g.ball(x + R0 * math.cos(a), y + R0 * math.sin(a), zz, .022, cr if i % 3 == 0 else cr2, 5, rz=.055)
        g.build()
        g = G('flames noink')
        for p in L:
            g.ball(*p, .034, emit('#ffcf7c', 8, 3.4), 8, rz=.07)
        g.build()
    K.sprite('chandelier', 'sway', u, -120, o, amp=1.0, speed=.80)
    for a, z, p in ((-1.5, zb + 1.1, 170), (1.5, zb + 1.1, 170), (0, zb + 2.2, 110)):      # its light stays
        ms.bulb(x + a, y - .4, z, p, '#ffcf8c', .35)
    K.glow(u, 74, 74, '#ffd898', .22, 'flame', rim=.5)


# ================================================================================================= the shaft
D0 = 1.5                                                              # the bricks stand so far behind the wall
STORIES = {2: ("ED WAS HERE", '#e8e0c8'), 3: ("SO WAS ED", '#e8e0c8'), 5: ("STILL ED", '#e8e0c8'), 7: ("ED (TIRED)", '#e8e0c8'), 9: ("HALFWAY?", '#e8e0c8'), 11: ("NO.", '#e8e0c8'), 14: ("WHO LIVES ON 13?", '#e8e0c8'),
           16: ("HALFWAY!", '#ffd070'), 18: ("HELLO PIGEON", '#e8e0c8'), 22: ("NICE BIRD", '#e8e0c8'), 25: ("MY KNEES", '#e8e0c8'), 29: ("NEARLY, ED", '#ffd070')}


def zf(n, y):
    """height of the line that stands at screen line y when the lift is on floor n, on the bricks"""
    return Z(y - PITCH * (n - 1), D0)


def ledge_things(g, n, x, z):
    """what stands on the ledge in the middle window. x = its middle, z = the ledge"""
    y = D0 - .20
    f = lambda c, r=.6: flat(c, r)
    if n == 1:
        g0 = len(g.v)
        lunch(g, x, y, z)
        g.v[g0:] = [(x + (p[0] - x) * 1.3, y + (p[1] - y) * 1.1, z + (p[2] - z) * 1.3) for p in g.v[g0:]]
    elif n == 4:                                                      # the pigeon's summer house
        r = random.Random(4)
        for i in range(26):
            a, c = r.uniform(0, 6.28), r.choice(('#c8302c', '#c8302c', '#a8845c', '#d8c8a0'))
            g.tube([(x + .30 * math.cos(a), y + .10 * math.sin(a), z + r.uniform(.02, .14)), (x + .30 * math.cos(a + 1.3), y + .10 * math.sin(a + 1.3), z + r.uniform(.04, .18))], .014, f(c), 4)
        for q in (-.10, .06):
            g.ball(x + q, y, z + .15, .075, f('#f4ecdc', .4), 10, rz=.09)
    elif n == 8:                                                      # coats
        for i, c in enumerate(('#7a5a9a', '#c89a4a', '#5a8a7a')):
            a = x - .40 + .40 * i
            g.sheet(lambda u, v, a=a: (a + (u - .5) * (.18 + .20 * min(1, v * 3)), D0 - .10 - .05 * math.sin(u * 13), z + 1.10 - .85 * v), 10, 6, cloth(c))
        g.tube([(x - .60, D0 - .10, z + 1.12), (x + .60, D0 - .10, z + 1.12)], .02, f('#8a8a94'), 6)
    elif n == 12:                                                     # an umbrella, and the only drip in the house
        for i in range(8):
            a, b = math.pi * i / 8, math.pi * (i + 1) / 8
            g.poly([(x + .46 * math.cos(a), y, z + .62 + .10 * math.sin(a)), (x, y - .05, z + 1.02), (x + .46 * math.cos(b), y, z + .62 + .10 * math.sin(b))][::-1], f('#e0b030' if i % 2 else '#f0c850'))
        g.tube([(x, y, z + 1.08), (x, y, z + .10), (x + .06, y, z + .03), (x + .12, y, z + .10)], .016, f('#5a3a24'), 6)
    elif n == 13:                                                     # somebody does
        g.box(x - .52, x + .52, D0 - .10, D0, z + .10, z + 1.18, f('#e8dcc4'))
        g.box(x - .44, x + .44, D0 - .108, D0 - .10, z + .18, z + 1.10, emit('#ffc468', 3, 1.7))
        for a, b in ((-.44, -.18), (.18, .44)):
            curtain(g, x + a, x + b, z + .18, z + 1.10, D0 - .13, cloth('#e85a5a', '#fff0e0', .06), 3, .02)
        g.box(x - .02, x + .02, D0 - .125, D0 - .10, z + .18, z + 1.10, f('#e8dcc4'))
        g.box(x - .40, x + .40, D0 - .34, D0 - .14, z, z + .14, f('#8a4a2c'))
        for i in range(6):
            g.ball(x - .32 + .13 * i, D0 - .26, z + .24 + .04 * (i % 2), .055, f(('#f05a6a', '#ffd050')[i % 2]), 8)
            g.tube([(x - .32 + .13 * i, D0 - .25, z + .12), (x - .32 + .13 * i, D0 - .25, z + .22)], .012, f('#4a9a4a'), 4)
    elif n == 20:                                                     # hole nineteen
        g.tube([(x + .28, y, z), (x + .28, y, z + 1.0)], .016, f('#f0ece0'), 6)
        g.poly([(x + .28, y - .01, z + 1.0), (x + .28, y - .01, z + .72), (x - .12, y - .01, z + .86)], f('#d83a34'))
        for i in range(7):
            g.ball(x - .46 + .10 * i, y + .05 * (i % 2), z + .05, .05, f('#f8f6f0', .3), 8)
        g.box(x - .55, x + .55, D0 - .34, D0 - .02, z - .01, z + .012, f('#4a9a4a', .9))
    elif n == 27:                                                     # supper, from a distance
        g.lathe([(0, 0), (.42, .01), (.44, .03), (.40, .03)], x - .08, y, z, f('#d8dce8', .2), 22)
        g.lathe([(.34, 0), (.33, .10), (.24, .24), (.10, .31), (0, .32)], x - .08, y, z + .03, f('#eef0f8', .15), 22)
        g.ball(x - .08, y, z + .38, .045, f('#eef0f8', .15), 10)
        g.tube([(x + .46, y, z), (x + .46, y, z + .42)], .03, f('#f8f0dc'), 8)
        g.ball(x + .46, y, z + .48, .035, emit('#ffd070', 8, 3.6), 8, rz=.07)
    elif n == 31:                                                     # she has found a use for it
        g0 = len(g.v)
        lunch(g, x, y, z, eaten=True)
        g.v[g0:] = [(x + (p[0] - x) * 1.3, y + (p[1] - y) * 1.1, z + (p[2] - z) * 1.3) for p in g.v[g0:]]


def lunch(g, x, y, z, eaten=False):
    red, lid = paint('#c83c30', .3, .2, .2), paint('#e05a44', .3, .2, .2)
    a = x - .16
    g.box(a - .26, a + .26, y - .14, y + .12, z, z + .03, red)
    for q in ((a - .26, a + .26, y - .14, y - .125), (a - .26, a - .245, y - .14, y + .12), (a + .245, a + .26, y - .14, y + .12), (a - .26, a + .26, y + .105, y + .12)):
        g.box(q[0], q[1], q[2], q[3], z, z + .17, red)
    g.box(a - .26, a + .26, y + .12, y + .145, z + .17, z + .40, lid)
    if eaten:
        r = random.Random(7)
        for i in range(24):
            c = a + r.uniform(-.24, .14)
            g.tube([(c, y - .15, z + r.uniform(.12, .20)), (c + r.uniform(.05, .16), y - .16, z + r.uniform(.12, .22))], .011, flat(r.choice(('#d8b878', '#a8804c', '#c8302c'))), 4)
        for q in (-.12, .02):                                         # two of them
            g.ball(a + q, y - .03, z + .23, .06, flat('#f0d890', .9), 10)
            g.poly([(a + q - .02, y - .09, z + .23), (a + q + .02, y - .09, z + .23), (a + q, y - .14, z + .215)], flat('#e8883a'))
            for e in (-.022, .022):
                g.ball(a + q + e, y - .085, z + .25, .009, flat('#1c1420'), 5)
        return
    b = x + .27                                                       # the sandwich, one bite gone
    for k, c, h in ((0, '#e8c890', .045), (.045, '#6aaa4a', .018), (.063, '#e87a6a', .022), (.085, '#f4d860', .015), (.10, '#e8c890', .045)):
        g.box(b - .15, b + .06, y - .12, y + .08, z + .012 + k, z + .012 + k + h, flat(c, .9))
        g.box(b + .06, b + .13, y - .02, y + .08, z + .012 + k, z + .012 + k + h, flat(c, .9))
    g.box(b - .22, b + .20, y - .15, y + .12, z, z + .010, flat('#f4f0e4', .9))
    t = x - 1.02                                # flask, on the other side of the post
    g.lathe([(.075, 0), (.08, .02), (.08, .32), (.055, .37), (.06, .38), (.06, .47), (.05, .48), (0, .48)], t, y, z, paint('#3a7a8a', .25, .1, .1), 16)
    g.lathe([(.062, .38), (.064, .385), (.064, .47), (.05, .485), (0, .485)], t, y - .001, z, flat('#e8e0d0', .3), 16)


def shaft(K):
    a, b = X(640), X(842)
    st_c = concrete('#a09aa8', .5)
    bricks = [brick(p, q, '#a89a98', grime=.5) for p, q in (('#b86a50', '#8f4a3e'), ('#a87868', '#7f5850'), ('#c08a5a', '#936240'), ('#8f88a4', '#6c6684'))]
    objs = {}
    num = lambda n: word_png(str(n), '#ffe9b4', SLAB, 200, 150, .5, n)
    for part, (n0, n1) in dict(a=(0, 16), b=(16, 32)).items():
        with own(K, 60 + n0):
            with grab() as o:
                g = G('shaft ' + part)
                for n in range(n0, n1):
                    z0, z1 = zf(n, 178.), zf(n + 1, 178.)
                    if n == 0:
                        z0 = -1.5
                    lo = z0 - (.10 if n == n0 and n else 0)           # a hand's breadth under the next picture, so that no seam shows
                    g.box(a, b, D0, D0 + .2, lo, z1, bricks[(n // 3) % 4])
                    if not n:
                        continue
                    g.box(a, b, D0 - .40, D0, z0 - .16, z0, st_c)      # the ledge
                    g.box(a, b, D0 - .43, D0 - .40, z0 - .19, z0 - .05, flat('#4a4258' if n % 3 else '#6a4a40', .6))
                    x = X(794)                                         # third window: lamp, pipes
                    g.box(x - .10, x + .10, D0 - .06, D0, z0 + 1.42, z0 + 1.52, iron())
                    g.lathe([(.10, .02), (.10, -.03), (.04, -.05)], x, D0 - .16, z0 + 1.44, iron(), 14)
                    dead = n in (6, 13, 17, 23)
                    g.ball(x, D0 - .16, z0 + 1.32, .075, emit('#ffca78', 8, 3.0) if not dead else flat('#5a5664', .2), 12, rz=.10)
                    if not dead:
                        g.build(), None
                        geo.card(halo_png(), x, z0 + 1.20, 2.4, 2.4, y=D0 - .012, glow=1., name='halo noink flat')
                        g = G('shaft ' + part)
                    ledge_things(g, n, X(740), z0)
                    if n % 4 == 2:                                     # a valve somebody has given a face
                        g.lathe([(0, -.03), (.13, -.03), (.13, 0)], X(781), D0 - .20, z0 + .72, paint('#d8463a', .4, .3, .2), 16, 'y')
                    if n % 5 == 3:
                        g.tube([(X(801), D0 - .08, z0 + .62), (X(808), D0 - .08, z0 + .40), (X(799), D0 - .08, z0 + .22), (X(805), D0 - .08, z0 + .02)], .014, flat('#2a2434'), 5)
                za, zb = (-1.5, zf(16, 178.)) if part == 'a' else (zf(16, 178.) - .10, zf(32, 178.))
                for u, r, m in ((781, .055, flat('#9a5438', .4, .5)), (787, .035, flat('#4e8272', .5)), (667.5, .05, paint('#8a8494', .5, .4, .4))):
                    g.tube([(X(u), D0 - .10, za), (X(u), D0 - .10, zb)], r, m, 8)
                for u in (806, 810.5):                                  # the ropes
                    g.tube([(X(u), D0 - .62, za), (X(u), D0 - .62, zb)], .022, flat('#3a3444', .4, .6), 6)
                g.build()
                for n in range(max(n0, 1), n1):
                    x, z = X(689), zf(n, 155)
                    if n == 13:
                        g = G('painted over noink')
                        g.box(x - .52, x + .50, D0 - .012, D0 - .004, z - .44, z + .46, flat('#8a8694', .9))
                        g.box(x - .34, x + .60, D0 - .014, D0 - .005, z - .52, z - .30, flat('#8a8694', .9))
                        g.build()
                        geo.card(num(13), x, z, 1.25, .94, y=D0 - .018, glow=.05, fade=.55, name='card sharp flat')
                    else:
                        geo.card(num(n), x, z, 1.16, .90, y=D0 - .012, glow=.35, name='card sharp flat')
                    if n in STORIES:
                        t, c = STORIES[n]
                        geo.card(word_png(t, c, HAND, 360, 110, .12, n), X(740), zf(n, 152), 1.30, .40, y=D0 - .012, glow=.30, rot=(.05, -.04)[n % 2], name='card sharp flat')
                if part == 'a':
                    geo.card(paper_png((('BACK IN 5.', HAND, 58, 42, '#2a2a5a'), ('ED', HAND, 56, 100, '#a8282a')), '#fff4d0', 220, 140), X(744), zf(1, 144), .98, .62, y=D0 - .03, rot=-.05, glow=.42, name='card sharp')
                    g = G('hard hat')
                    x, z = X(776) + .16, zf(1, 178)
                    g.lathe([(.20, 0), (.20, .015), (.145, .02), (.14, .09), (.09, .15), (0, .17)], x - .02, D0 - .20, z, paint('#f0b030', .3, .1, .1), 18)
                    g.build()
                elif part == 'b':
                    geo.card(paper_png((('THANK YOU,', HAND, 50, 40, '#2a2a5a'), ('ED.', HAND, 56, 98, '#a8282a')), '#fff4d0', 220, 140), X(744), zf(31, 142), .92, .58, y=D0 - .03, rot=.05, glow=.42, name='card sharp')
                for u, c, p, w in ((728, '#a4b4ff', 19, 6.4), (806, '#ffc890', 5, 1.2)):      # two long lamps nobody sees
                    geo.light('AREA', (X(u), .46, (za + zb) / 2), p * (zb - za), c, w, (math.radians(90), 0, 0), zb - za)
        objs[part] = o
        K.sprite('shaft_' + part, 'drift', 740, 0, o, to=[0, 0], requires=NEVER)
        q = geo.bounds(o, pad=2)
        for L in LAYERS:
            if L['files'][0] == f'sp_shaft_{part}.webp':
                L['x'], L['y'] = math.floor(q[0]), math.floor(q[2])
    # keeps the light of the cabin out of the shaft and the other way round; the camera does not see it
    with grab() as o:
        g = G('housing')
        m = flat('#0c0a12', 1.)
        hs = [(X(c - 21), X(c + 21), Z(WB) - .1, Z(WT) + .1) for c in WINDOWS]
        g.holes(X(600), X(880), -2, 80, hs, .36, .40, m)
        g.box(X(600), X(604), .40, 2.4, -2, 80, m)
        g.box(X(876), X(880), .40, 2.4, -2, 80, m)
        g.box(X(600), X(880), 2.30, 2.4, -2, 80, m)
        g.build()
    geo.shadow_only(o)
    for n, u, y, pose, face, nm in ((1, 796, 178, 'look', -1, 'pigeon'), (4, 757, 178, 'stand', -1, 'pigeon4'), (20, 722, 178, 'peck', 1, 'pigeon20'), (31, 752, 178, 'stand', -1, 'pigeon31')):
        yy = y - PITCH * (n - 1)
        with grab() as o:
            lf.bird(K, 'pigeon', u, yy, pose, face, d=D0 - .30 if n != 1 else D0 - .32, k=1.0, name=nm)
        K.sprite(nm, 'sway', u, yy, o, amp=4.5, speed=2.3, parallax=PAR)


# ================================================================================================= floor and front
def ground(K):
    g = G('ground')                                                   # not ins.floor: that one runs on behind the wall and would fill the lower half of the panes
    g.quadz(X(-30), X(K.W + 30), D(404), .28, 0, ins.carpet('#4a3654', '#54405e', kind='rosette', worn=.25, size=.9))
    g.build()
    geo.light('SPOT', (X(465), D(292), 6.4), 900, '#ffd296', .5, (0, 0, 0), spot=74)        # under the chandelier the carpet is warmer
    geo.floor_card(pane_light_png(), X(728), D(243), 178 / 28, 40 / 8.652, z=.012, glow=.45, name='pane light flat noink')
    g = G('carpet edge flat')
    d0, d1 = D(219.5), D(221.6)
    g.box(X(-30), X(K.W + 30), d1, d0, 0, .008, flat('#8a6640', .9))
    g.build()
    g = G('dents flat noink')                                         # the piano stood here for some years
    for u, y in ((172, 239), (213, 239), (174, 229), (215, 229)):
        x, d = X(u), D(y)
        g.lathe([(0, .005), (.085, .005)], x, d, 0, flat('#7a5c84', 1.), 16)
        g.lathe([(0, .008), (.055, .008)], x, d, 0, flat('#2c1c36', 1.), 16)
    g.build()


def front(K):
    d = D(392)
    ink = flat('#2a1a34', .8)
    with grab() as o:                                                 # a palm in a pot
        g = G('fg palm')
        x = X(24)
        for i in range(9):
            t = math.pi * (.06 + .88 * i / 8)
            L = 1.7 + .35 * math.sin(i * 2.1)
            pts = [(x + L * k / 8 * math.cos(t), d, .9 + L * k / 8 * math.sin(t) - .75 * (k / 8) ** 2) for k in range(9)]
            g.tube(pts, .016, flat('#2f5a4a'), 5)
            for k in range(2, 9):
                for s in (-1, 1):
                    p = pts[k]
                    g.poly([(p[0], d - .01, p[2]), (p[0] + .05, d - .01, p[2] + .02), (p[0] + s * .20 + .12 * math.cos(t), d - .01, p[2] - .34)][::s], flat('#3a6e58'))
        g.lathe([(.30, 0), (.42, .5), (.46, .55), (.40, .60), (0, .55)], x, d, .2, au(-.3), 22)
        g.shift(0, 0, .85)
        g.box(x - .34, x + .34, d + .02, d + .5, -2., 1.06, wal(shade(WAL, -.3)))      # on a stand that runs out of the picture
        g.build()
    K.front('palm', [(24, 396)], o, parallax=1.2, soft=.5)
    with grab() as o:                                                 # the back of a chair
        g = G('fg chair')
        x = X(540)
        pts = [(x + .80 * math.cos(t), .46 + .72 * abs(math.sin(t)) ** .7) for t in (math.pi * i / 24 for i in range(25))]
        g.slab([(x - .80, 0)][:0] + [(x + .80, 0)] + pts + [(x - .80, 0)], d, d + .2, cloth('#5a2048'))
        g.tube([(p[0], d - .02, p[1]) for p in pts], .05, au(-.1), 8)
        g.shift(0, 0, .55)
        g.box(x - .80, x + .80, d, d + .2, -2., .56, cloth('#5a2048'))
        g.build()
    K.front('chair', [(540, 398)], o, parallax=1.2, soft=.5)
    with grab() as o:                                                 # curtain and tassel
        g = G('fg swag')
        x = X(925)
        z = Z(-22, d)
        g.sheet(lambda u, v: (x + (u - .35) * 3.2, d - .08 * math.sin(v * 15), z - v * (.4 + 1.5 * u * u)), 16, 12, cloth('#6a2450'))
        g.tube([(x + (t - .35) * 3.2, d - .06, z - (.4 + 1.5 * t * t)) for t in (i / 14 for i in range(15))], .04, au(), 7)
        g.build()
    K.front('swag', [(925, -10)], o, parallax=1.15, soft=.5)


def build(K):
    for fn, seed in ((shell, 1), (cove, 2), (ground, 3), (left_end, 4), (piano_bay, 5), (middle, 6), (windows, 7), (right_end, 8), (shaft, 9), (chandelier, 10), (front, 11)):
        with own(K, 100 + seed):
            fn(K)
    K.glow(620, 192, 20, '#ffe0a0', .20, rim=.3)                      # the button nobody has ever pressed
    K.add_ambient('dust_motes', 465, 190, w=330, h=130, rate=1.4)
    K.add_ambient('steam', 162, 158, w=4, h=6, rate=.5)               # his tea
    K.add_ambient('dust_motes', 740, 180, w=130, h=90, rate=.8)
