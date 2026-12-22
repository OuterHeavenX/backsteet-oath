"""THE NEW DESK. Detective Price, first night. Officially she never met Nico Vale, and she is writing that down.
Blue night in the blinds, one green lamp; under it the new badge in its case. The door behind her: DETECTIVE, and as much of her name as the
painter managed before he went home. The board with the threads: they all end at one photograph with a yellow note over the face, WHO? (the hair
does not care). Who looks twice: the yellow sleeve with the red band in the drawer that does not shut; the menu of the Lucky Spoon as evidence."""
import math

from PIL import Image, ImageDraw

from cards.quill_plate import BEBAS, MARK, SERIF, Turn, words
from kit import art2d
from kit import inside as ins
from scn import core, geo, rig, sprites
from scn.all import *

DISTRICT, MOOD, FOOT, WIDTH, LAYERS = 'old_quarter', None, 196., 340., []
VIEW = (89., 239., 124., 217.75)
LOOK = dict(ins.LOOKS['night'], exposure=1.30, sat=1.10, shadow_tint='#24409a', light_tint='#ffe0a0', tint=.12, bloom=.45, ink='#0e1024')
PRINT = dict(warm=.02, fade=.05)


@art2d.cached
def mug(cid, bg='#b8c4c0', note=None, den=0, look='talk'):
    """photograph of a head: white edge, plain wall; note = words on a yellow slip stuck over the face"""
    im, ox, oy, dn = sprites.sharp(cid, look, 0)
    k = 14. / dn
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    x0, y0, x1, y1 = im.getchannel('A').getbbox()
    head = im.getchannel('A').crop((0, y0, im.width, y0 + 14 * 14)).getbbox()
    cx = (head[0] + head[2]) / 2
    W, H = 14 * 25, 14 * 27
    p = Image.new('RGBA', (W, H), bg)
    d = ImageDraw.Draw(p)
    for i in range(4):
        d.line((0, H * (.2 + .22 * i), W, H * (.2 + .22 * i)), fill=core.shade(bg, -0.18), width=4)
    p.alpha_composite(im.crop((round(cx - W / 2), y0 - 26, round(cx + W / 2), y0 - 26 + H)))
    if note:
        n = Image.new('RGBA', (258, 196), '#ffdf4a')
        q = ImageDraw.Draw(n)
        q.rectangle((0, 0, 258, 26), fill='#f2c832')
        f = art2d.fit(q, note, MARK, 236, 130)
        b = q.textbbox((0, 0), note, font=f)
        q.text(((258 - b[2] - b[0]) / 2, 112 - (b[1] + b[3]) / 2), note, font=f, fill='#2a1a20')
        n = n.rotate(4, Image.BICUBIC, True)
        p.alpha_composite(n, ((W - n.width) // 2 + 6, 128))
    o = Image.new('RGBA', (W + 36, H + 60), '#f4efe2')
    o.paste(p.convert('RGB'), (18, 18))
    return o


@art2d.cached
def spoon(v=1):
    im = Image.new('RGBA', (240, 320), '#e8503a')
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 227, 307), outline='#fff0d0', width=6)
    art2d.line(d, 'LUCKY', 'Lobster-Regular.ttf', 76, 22, '#fff0d0', 240)
    art2d.line(d, 'SPOON', 'Lobster-Regular.ttf', 76, 92, '#fff0d0', 240)
    for i in range(4):
        d.ellipse((58, 246 - i * 17, 182, 278 - i * 17), fill='#e0a04a', outline='#8a4a24', width=4)
    d.rectangle((106, 184, 134, 204), fill='#fff0a0')
    return im


def bigger(objs, p, k):
    for o in objs:
        if o.type == 'LIGHT':
            o.location = [a + (b - a) * k for a, b in zip(p, o.location)]
        else:
            o.scale = (k,) * 3
            o.location = [a * (1 - k) for a in p]


def wood_desk(g, x0, x1, yf, dp=.85, z=.76, c='#7a4a2e'):
    """writing desk seen from the front: top, front board; returns its materials"""
    top, m = wood(c, .5, .35, .3), wood(shade(c, -0.1), .5, .35, .3)
    g.box(x0 - .05, x1 + .05, yf - .05, yf + dp, z - .055, z, top)
    g.box(x0, x1, yf, yf + dp - .04, .04, z - .055, m)
    return top, m


def pinned(path, u, y, w, h, rot=0., d=-.035, pin='#d8362e'):
    x, z = X(u), Z(y, d)
    geo.card(path, x, z, w, h, y=d, rot=rot, glow=.14, name='card sharp')
    g = G('pin')
    g.ball(x - math.sin(rot) * h * .44, d - .03, z + h * .43, .026, paint(pin, .25, 0., .05), 10)
    g.build()


def light(K):
    rig.sky('#1c2c78', '#34489a', '#2a2a50', .50)
    geo.light('AREA', (X(150), -8., 4.6), 135, '#93a8f4', 5., (math.radians(66), 0, 0), 3.)          # the night itself
    geo.light('AREA', (X(102), -.7, Z(142)), 26, '#5a86ff', 1.1, (math.radians(62), 0, 0), 1.4)       # out of the window
    geo.light('POINT', (X(219), D(221) + .02, 1.62), 95, '#ffcf80', .16)                              # what the green lamp throws up at faces and board
    geo.aim(geo.light('SPOT', (X(206), -3.2, 2.4), 230, '#ffd898', .5, spot=52), (X(192), -.6, 1.25))


def build(K):
    # ---- wall
    g = G('wall')
    up, dado, tr = stucco('#6f8f8a', .45, .15, '#8a9f98'), wood('#5a3a2a', .5, .5, .4), wood('#6e4630', .4, .4, .3)
    wx = (X(84), X(116), Z(168), Z(126))
    dx = (X(123), X(158), 0., Z(139))
    g.holes(X(70), X(262), 0., 4.4, [wx, dx], 0., .24, up)
    for a, b in ((X(70), X(121)), (X(160), X(262))):
        g.box(a, b, -.03, 0., 0., Z(171), dado)
        g.box(a, b, -.065, 0., Z(171), Z(168.6), tr)
        x = a + .1
        while x < b - .4:
            g.box(x, x + .52, -.045, -.03, .22, Z(171) - .12, tr)
            x += .62
    g.quadz(X(70), X(262), -3., .0, 0., ins.boards('#5e4238'))
    g.build()
    # ---- window with the night in the blinds
    ins.view('neon_night', wx[0], wx[1], wx[2], wx[3], d=1.2)
    g = G('window')
    fr = paint('#c8c4b4', .5, .3, .4)
    for a, b, c, e in ((wx[1], wx[1] + .11, wx[2], wx[3]), (wx[0], wx[1] + .11, wx[3], wx[3] + .11), (wx[0], wx[1], Z(147) - .03, Z(147) + .03), (X(101) - .025, X(101) + .025, wx[2], wx[3])):
        g.box(a, b, -.05 - .004 * (a > wx[0] and b < wx[1]), .06, c, e, fr)
    g.box(wx[0], wx[1] + .16, -.17, .05, wx[2] - .07, wx[2], fr)
    g.build()
    ins.blinds(K, 85, 116, 126, 168, .78, d=-.02, c='#a8b4c8', bent=False, crooked=.10)
    door(K, dx)
    board(K)

    # ---- she
    person('price', X(171), D(205.5), 0., 'notebook', 0, glow=.52, tint='#fff0dc')

    # ---- the desk
    yf = D(221)
    g = G('desk')
    top, m = wood_desk(g, X(140), X(256), yf)
    zt = .76
    br = brass()
    for u0, u1 in ((184, 212), (215, 243)):
        g.box(X(u0), X(u1), yf - .02, yf, .44, .67, top)
        g.tube([(X((u0 + u1) / 2) - .10, yf - .05, .56), (X((u0 + u1) / 2) + .10, yf - .05, .56)], .016, br, 8)
    # the drawer that does not shut
    a, b, o = X(150), X(181), .20
    g.box(a - .02, b + .02, yf - .008, yf - .002, .42, .69, flat('#1a100e'))
    g.box(a, b, yf - o - .03, yf - o, .44, .665, top)
    g.box(a, a + .025, yf - o, yf, .45, .64, m)
    g.box(b - .025, b, yf - o, yf, .45, .64, m)
    g.tube([((a + b) / 2 + .12, yf - o - .06, .53), ((a + b) / 2 + .32, yf - o - .06, .53)], .016, br, 8)
    g.build()
    g = G('sleeve')
    yel, red = cloth('#f0ac24'), cloth('#c8302c')
    sx, sy, cu = a + .32, yf - o - .085, cloth('#c88a1a')
    def hang(prof, m, k=1.):                                                   # an empty sleeve is flat: a tube pressed to a third of its depth, a little askew
        n0 = len(g.v)
        g.lathe(prof, 0., 0., 0., m, 26)
        g.v[n0:] = [(sx + p * (1 + .05 * math.sin(z * 34)) + (z - .69) * .16, sy + q * .42 * k + .010 * math.sin(p * 60), z) for p, q, z in g.v[n0:]]
    hang([(0., .45), (.080, .455), (.088, .50), (.100, .60), (.112, .68), (.10, .725), (0., .74)], yel)
    hang([(.101, .525), (.107, .59)], red, 1.12)
    hang([(0., .392), (.074, .395), (.080, .45), (.07, .46)], cu, 1.05)
    g.sheet(lambda u, v: (sx - .11 + .22 * u + .10 * v, sy - .02 + v * .26, .72 + .030 * math.sin(math.pi * v) - .05 * v + .010 * math.sin(u * 9)), 10, 8, yel)
    g.build()

    # ---- the badge in its case, under the lamp
    bx, by = X(207), yf + .22
    g = G('case')
    lea, vel = paint('#2a2030', .4, .1, .1), cloth('#3a56b8')
    g.box(bx - .23, bx + .23, by - .13, by + .13, zt, zt + .085, lea)
    g.poly([(bx - .205, by - .11, zt + .088), (bx + .205, by - .11, zt + .088), (bx + .205, by + .12, zt + .10), (bx - .205, by + .12, zt + .10)], vel)
    g.slab([(bx - .23, zt + .08), (bx + .23, zt + .08), (bx + .23, zt + .43), (bx - .23, zt + .43)], by + .13, by + .17, lea)
    g.slab([(bx - .20, zt + .11), (bx + .20, zt + .11), (bx + .20, zt + .40), (bx - .20, zt + .40)], by + .124, by + .13, vel)
    gold, dk = paint('#f0be48', .22, 0., .05, metal=.45, coat=.5), paint('#b07a24', .3, 0., .05, metal=.4)
    cz = zt + .262
    out = [(0, -.135), (.075, -.10), (.105, -.03), (.10, .07), (.115, .10), (.06, .115), (0, .14)]
    shp = lambda k: [(bx + p * k, cz + q * k) for p, q in out] + [(bx - p * k, cz + q * k) for p, q in out[-2:0:-1]]
    g.slab(shp(1.06), by + .098, by + .124, dk)
    g.slab(shp(.92), by + .085, by + .098, gold)
    st = [(bx + math.cos(math.pi / 2 + i * math.pi / 5) * (.058 if i % 2 == 0 else .025), cz + math.sin(math.pi / 2 + i * math.pi / 5) * (.058 if i % 2 == 0 else .025)) for i in range(10)]
    g.slab(st, by + .076, by + .085, paint('#3a56b8', .3, 0., .05))
    g.build()
    with grab() as o:
        ins.desk_lamp(K, 0, at=(X(222), yf + .34, zt), power=17)
    bigger(o, (X(222), yf + .34, zt), 1.5)

    # ---- name block, files, telephone, mug
    g = G('things')
    nx = X(184)
    g.prism([(yf + .06, zt), (yf + .20, zt), (yf + .16, zt + .15), (yf + .10, zt + .15)], nx - .40, nx + .40, paint('#3a2018', .3, .05, .05))
    x = X(150)
    for i, (c, w, s) in enumerate((('#c8a468', .54, 0.), ('#d8b878', .50, .03), ('#b8c0b0', .52, -.02), ('#d0a860', .48, .02))):
        g.box(x - w / 2 + s, x + w / 2 + s, yf + .24, yf + .60, zt + i * .05, zt + i * .05 + .044, flat(c, .85), front=flat('#efe8d8', .9))
    g.lathe([(0., 0.), (.075, 0.), (.08, .17), (.07, .17), (.068, .03), (0., .03)], x + .02, yf + .42, zt + .20, paint('#e8e0cc', .25, 0., .1), 18)
    g.tube([(x - .06, yf + .42, zt + .33), (x - .13, yf + .42, zt + .31), (x - .12, yf + .42, zt + .24), (x - .05, yf + .42, zt + .23)], .014, paint('#e8e0cc', .25, 0., .1), 8)
    g.build()
    text('DET. PRICE', nx, zt + .073, .085, paint('#f0d488', .3, 0., 0.), BEBAS, y=yf + .048, ext=.002, bev=0., width=.64, name='text sharp')

    # ---- the visitor's chair, cut off by the edge
    g = G('chair')
    cw = wood('#8a5638', .5, .4, .3)
    cy, cx = D(236), X(107)
    for s in (-1, 1):
        g.tube([(cx + s * .30, cy, 0.), (cx + s * .32, cy, 1.02)], .034, cw, 8)
    for z in (.62, .78, .97):
        g.box(cx - .32, cx + .32, cy - .02, cy + .02, z - .05, z + .05, cw)
    g.build()


def door(K, q):
    """half a name on frosted glass"""
    x0, x1, z0, z1 = q
    w = wood('#7a4a30', .45, .4, .3)
    g = G('door')
    for a, b, c, d in ((x0 - .10, x0, 0., z1 + .10), (x1, x1 + .10, 0., z1 + .10), (x0, x1, z1, z1 + .10)):
        g.box(a, b, -.06, .1, c, d, paint('#8a5a3c', .45, .2, .3))
    gz0, gz1 = Z(173, .03), Z(144, .03)
    g.holes(x0, x1, .0, z1, [(x0 + .13, x1 - .13, gz0, gz1)], .03, .09, w)
    g.box(x0 + .13, x1 - .13, .055, .06, gz0, gz1, emit('#c8d49a', 1.1, .80))
    g.ball(x1 - .075, -.02, Z(178, 0.), .045, brass(), 14)
    g.build()
    ink = flat('#1a1c2c', .4)
    cx = (x0 + x1) / 2
    text('DETECTIVE', cx, Z(149.5, .05), .17, ink, BEBAS, y=.048, ext=.002, bev=0., width=.88, name='text sharp')
    text('PRI', cx - .43, Z(162, .05), .36, ink, SERIF, y=.048, ext=.002, bev=0., align='LEFT', width=.43, name='text sharp')
    g = G('pencil noink')                                                      # the lines he has drawn for the rest, and a run of paint
    for z in (Z(162, .05) - .19, Z(162, .05) + .19):
        g.box(cx - .45, cx + .45, .046, .05, z - .004, z + .004, flat('#6a7050'))
    g.box(cx - .035, cx - .018, .045, .05, Z(162, .05) - .31, Z(162, .05) - .15, ink)
    g.build()
    text('CE', cx + .02, Z(162, .05), .36, flat('#7c8660', .8), SERIF, y=.050, neon=.0045, align='LEFT', width=.38, name='text noink')
    g = G('painter')                                                           # tin and brush on a stool in front of the door
    sx, sy = X(133), -.42
    st = wood('#a87c4a', .4, .6, .4)
    g.box(sx - .2, sx + .2, sy - .15, sy + .15, .50, .54, st)
    for a in (-.16, .16):
        g.tube([(sx + a, sy - .12, .5), (sx + a * 1.2, sy - .14, 0.)], .02, st, 6)
    g.lathe([(0., 0.), (.10, 0.), (.10, .18), (.105, .185), (.09, .185), (.09, .15), (0., .15)], sx, sy, .54, steel(), 18)
    g.tube([(sx - .02, sy, .70), (sx + .13, sy, .86)], .013, wood('#d8a050', .3, .4, .1), 6)
    g.build()


def board(K):
    """all threads lead to somebody she has never met"""
    g = G('board')
    x0, x1, z0, z1 = X(186), X(240), Z(163.5), Z(127.5)
    g.box(x0, x1, -.02, 0., z0, z1, paint('#b8844c', .95, .2, .3, bump=.3))
    for a, b, c, d in ((x0 - .05, x1, z0 - .05, z0), (x0 - .05, x1, z1, z1 + .05), (x0 - .05, x0, z0, z1)):
        g.box(a, b, -.05, 0., c, d, wood('#6e4028', .4, .4, .3))
    g.build()
    den = sprites.SHARP
    pinned(mug('nico', '#c8b890', 'WHO?', den), 210, 145, .72, .80, -.05, d=-.05)
    pinned(mug('quill', '#aab8c0', None, den), 192.5, 136, .33, .375, .07)
    pinned(mug('fell', '#b8b8a0', None, den), 228.5, 135.5, .33, .375, -.05)
    pinned(mug('georgina', '#9aaab8', None, den), 229, 153.5, .33, .375, .06)
    pinned(spoon(), 192.5, 155, .30, .40, -.06, pin='#3a7ad0')
    g, red = G('threads noink'), flat('#e02a2a', .6)
    P = lambda u, y, d=-.075: (X(u), d, Z(y, d))
    hub = P(210.4, 135.9)
    for u, y in ((192.8, 131.6), (228.3, 131.1), (228.7, 149.1), (192.1, 150.3)):
        g.tube([P(u, y), hub], .0085, red, 5)
    g.build()
