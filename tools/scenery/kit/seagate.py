"""The west end of Kettle Street: the tarred fence that stood there for nine years, and the gate, the steps and the sea behind it.

    fence(K, 0, 94)          # the boards, light between them, what people wrote on them
    gate(K, 0, 94)           # the same place once the fence is down
    west_view(...)           # the painted view: low sun, sea, Lamplight Pier with its wheel (dark, or lit)
"""
import random

from kit import art2d
from kit.arch import *
from kit import street as st
from scn.all import *

HZ = 148                    # screen line of the horizon


@art2d.cached
def west_view(W=192, x0=-8, hour='dusk', lit=False, wheel=(79, 107, 25), sun=(36, 139.5, 9.2), v=9):
    """sky, sea and pier in units: W wide from x0, screen lines -28 to 214. hour: dusk, evening (the last sun)"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    from scn import post
    from scn.skypaint import Sky, fractal, smooth
    den, y0, y1 = 4, -28, 214
    late, r_ = hour == 'evening', [(-28, '#3a56ac'), (10, '#6c70c2'), (46, '#b486c2'), (82, '#ea9698'), (118, '#ffa870'), (HZ, '#ffcc84')]
    s = Sky(W, y0, y1, den, 41)
    sx = sun[0] - x0
    s.grade([(-28, '#33489c'), (12, '#7a6cc0'), (50, '#cf7fae'), (86, '#ff9a72'), (122, '#ffc25c'), (HZ, '#ffe08a')] if late else r_ if lit else
            [(-28, '#3f62b8'), (6, '#6884cc'), (40, '#a99ad0'), (74, '#e8a8b4'), (108, '#ffbe94'), (HZ, '#ffdc9c')])
    s.glow(sx, sun[1], 120, 96, '#ffc060', .75 if late else .6)
    s.streaks(-20, 70, '#ffd8c8', .5, (2, 9), .5, .3)
    s.streaks(40, 128, '#fff0c8', .6, (2, 20), .42, .2)
    s.bank(84, 2, (60, 90), (12, 20), '#ffe0b0', '#c088a8', 8, deep='#f0a890', rim='#fff6dc', alpha=.9)
    s.bank(112, 3, (40, 70), (6, 10), '#ffe6b8', '#e8a898', 5, deep='#ffc898', alpha=.85)
    s.glow(sx, sun[1], 34, 30, '#fff0b8', .9, 1.3)
    s.disc(sx, sun[1], sun[2], '#fffbe2', .7)
    # the sea: colour by distance, long flat waves, the sun's road
    n = np.clip((s.yy - HZ) / 46, 0, 1)
    stops = [(0, '#ffd894'), (.05, '#f4b088'), (.16, '#c08c9c'), (.36, '#7a78a4'), (.7, '#446690'), (1, '#2c4c74')]
    c = np.stack([post.rgbf(q) for _, q in stops])
    sea = np.stack([np.interp(n[:, 0], [q for q, _ in stops], c[:, i]) for i in range(3)], -1)[:, None, :]
    a = np.broadcast_to(sea, s.a.shape).copy()
    h, w = s.h, s.w
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    q = np.maximum(s.yy - HZ, .25)
    row = np.log(q / 1.2 + 1) * 30                                # waves get wider towards us
    g = np.random.default_rng(5)
    wave = np.zeros((h, w), np.float32)
    for k in range(5):
        f, p = g.uniform(.05, .22), g.uniform(0, 6.28, 2)
        wave += np.sin(row * (.55 + .33 * k) + p[0] + 1.6 * np.sin(s.xx * f + p[1] + row * .21)) / 5
    wave += (fractal(w, h, 9, 60, g, 3) - .5) * .9
    crest = smooth(.16, .42, wave) * (.25 + .75 * smooth(0, .2, n))
    trough = smooth(.10, .40, -wave) * smooth(.02, .3, n)
    a += (np.array(post.rgbf('#ffc8a0'), np.float32) - a) * (crest * .42)[..., None]
    a += (np.array(post.rgbf('#24406a'), np.float32) - a) * (trough * .35)[..., None]
    road = np.clip(1 - np.abs(s.xx - sx) / (3.2 + q * .30), 0, 1) ** .7
    spark = smooth(-.05, .28, wave) * road
    a += (np.array(post.rgbf('#fff0b4'), np.float32) - a) * np.clip(spark * 1.05, 0, 1)[..., None]
    a += (np.array(post.rgbf('#ffb868'), np.float32) - a) * (road * .30)[..., None]
    # the sands: wet and shining where the last wave ran out, dry and rippled below the steps
    bay = 189 + 2.2 * np.sin(s.xx * .06 + 1.) + 1.1 * np.sin(s.xx * .17)
    t_ = s.yy - bay
    grit = fractal(w, h, 60, 90, g, 4) - .5
    rip = np.sin((s.yy + 1.4 * np.sin(s.xx * .09) + grit * 5) * 2.1)
    sand = np.array(post.rgbf('#e6ba86'), np.float32) + (np.array(post.rgbf('#b98a72'), np.float32) - np.array(post.rgbf('#e6ba86'), np.float32)) * np.clip(.42 - rip * .16 + grit * 1.1, 0, 1)[..., None]
    wet = np.array(post.rgbf('#a8809a'), np.float32) + (np.array(post.rgbf('#ffd090'), np.float32) - np.array(post.rgbf('#a8809a'), np.float32)) * np.clip(np.clip(1 - np.abs(s.xx - sx) / 26, 0, 1) + .12 * rip, 0, 1)[..., None]
    k_ = smooth(5., 9.5, t_ + grit * 3)[..., None]
    a += ((wet * (1 - k_) + sand * k_) - a) * smooth(-.4, .5, t_ + grit * 1.2)[..., None]
    for off, wd, al_ in ((-.3, .75, .95), (-4.6, .5, .7), (-10.5, .38, .5)):           # three lines of foam
        ln_ = t_ - off + .9 * np.sin(s.xx * .21 + off) + grit * 2.2
        a += (np.array(post.rgbf('#fff2dc'), np.float32) - a) * (al_ * np.clip(1 - np.abs(ln_) / wd, 0, 1))[..., None]
    for i in range(15):                                           # somebody walked west and did not come back the same way
        fx, fy = 34 + i * .9 + 1.1 * (i % 2) - x0, 212 - i * 1.15
        e = np.hypot((s.xx - fx) / .75, (s.yy - fy) / .42)
        a += (np.array(post.rgbf('#8a6066'), np.float32) - a) * (.55 * (1 - smooth(.7, 1.15, e)))[..., None]
    under = smooth(HZ - .3, HZ + .3, s.yy)
    s.a = s.a * (1 - under)[..., None] + a * under[..., None]
    base = Image.fromarray((np.clip(s.done(1.4, .6), 0, 1) * 255).astype(np.uint8), 'RGBA')
    # the pier: dark things against the light, drawn at four times the size
    k = den * 3
    L = Image.new('L', (W * k, (y1 - y0) * k), 0)
    d = ImageDraw.Draw(L)
    P = lambda x, y: ((x - x0) * k, (y - y0) * k)
    ln = lambda pts, wd=.5: d.line([P(*p) for p in pts], fill=255, width=max(1, int(wd * k)))
    box = lambda x, y, x2, y2: d.rectangle((*P(x, y), *P(x2, y2)), fill=255)
    r = random.Random(12)
    end = x0 + W
    deck = HZ + 1.2
    box(58, deck, end, deck + 1.5)
    u = 59.
    while u < end:                                                # piles with their braces
        ln([(u, deck), (u, deck + 9.5)], .7)
        ln([(u, deck + 1.5), (u + 5.2, deck + 8)], .22)
        u += 5.2
    ln([(58, deck - 2.4), (end, deck - 2.4)], .3)
    for i in range(int((end - 58) / 1.6)):
        ln([(58 + i * 1.6, deck - 2.4), (58 + i * 1.6, deck)], .2)
    box(60, deck - 7, 66, deck)                                   # the kiosk at the pier head, with its flag
    d.polygon([P(59, deck - 7), P(67, deck - 7), P(63, deck - 11.5)], fill=255)
    ln([(63, deck - 11), (63, deck - 18)], .3)
    d.polygon([P(63, deck - 18), P(68.5, deck - 16.8), P(63, deck - 15)], fill=255)
    for i in range(6):                                            # lamp posts
        x = 70 + i * 13.
        ln([(x, deck), (x, deck - 9)], .4)
        d.ellipse((*P(x - .9, deck - 10.6), *P(x + .9, deck - 8.8)), fill=255)
    cx, cy, R_ = wheel
    for q_, wd in ((1., .75), (.88, .45), (.42, .4)):
        d.ellipse((*P(cx - R_ * q_, cy - R_ * q_), *P(cx + R_ * q_, cy + R_ * q_)), outline=255, width=int(wd * k))
    for i in range(16):
        t = math.pi * i / 8 + .1
        ln([(cx, cy), (cx + R_ * math.cos(t), cy + R_ * math.sin(t))], .28)
        px, py = cx + R_ * math.cos(t), cy + R_ * math.sin(t)
        d.pieslice((*P(px - 1.6, py - .2), *P(px + 1.6, py + 3.)), 0, 180, fill=255)
        ln([(px - 1.5, py + 1.2), (px, py - .4), (px + 1.5, py + 1.2)], .3)
    for sd in (-1, 1):
        ln([(cx, cy), (cx + sd * R_ * .62, deck)], .9)
        ln([(cx, cy), (cx + sd * R_ * .30, deck)], .5)
    d.ellipse((*P(cx - 2, cy - 2), *P(cx + 2, cy + 2)), fill=255)
    d.pieslice((*P(100, deck - 22), *P(124, deck - 2)), 180, 360, fill=255)       # the carousel's roof
    box(101, deck - 12, 123, deck - 10.5)
    for i in range(6):
        ln([(102 + i * 4, deck - 12), (102 + i * 4, deck)], .5)
    m = L.resize((W * den, (y1 - y0) * den), Image.LANCZOS)
    tone = Image.new('RGBA', m.size, '#492b55')
    haze = Image.linear_gradient('L').resize((m.size[0], int(56 * den)))
    warm = Image.new('RGBA', m.size, '#8a4c62')
    hz = Image.new('L', m.size, 0)
    hz.paste(haze, (0, int((HZ - 52 - y0) * den)))
    tone.paste(warm, (0, 0), hz)
    base.paste(tone, (0, 0), m)
    from PIL import ImageChops
    rim = ImageChops.subtract(m, ImageChops.offset(m, 3, 1)).point(lambda v: int(v * .8))    # the sun's edge on everything
    base.paste('#ffc88a', (0, 0), rim)
    sh = m.crop((0, int((HZ - 60 - y0) * den), m.size[0], int((deck + 9 - y0) * den))).transpose(Image.FLIP_TOP_BOTTOM).resize((m.size[0], int(30 * den)))
    sh = sh.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .30))
    base.paste('#3a3458', (0, int((deck + 8 - y0) * den)), sh)                            # broken reflection
    d = ImageDraw.Draw(base)
    for x, y, q_ in ((14, HZ - 1.2, 1.), (22.5, HZ - .5, .6)):                                  # two sails going home
        X_, Y_ = (x - x0) * den, (y - y0) * den
        d.polygon([(X_, Y_), (X_, Y_ - 26 * q_), (X_ + 13 * q_, Y_ - 3)], fill='#fff0d8')
        d.polygon([(X_ - 2, Y_), (X_ - 2, Y_ - 20 * q_), (X_ - 9 * q_, Y_ - 3)], fill='#f0c0a8')
        d.polygon([(X_ - 11 * q_, Y_), (X_ + 14 * q_, Y_), (X_ + 9 * q_, Y_ + 4), (X_ - 7 * q_, Y_ + 4)], fill='#6a4458')
    for x, y, q_ in ((50, 92, 3.), (58, 84, 2.4), (45, 80, 2.), (9, 100, 2.6), (20, 62, 2.)):   # gulls
        X_, Y_ = (x - x0) * den, (y - y0) * den
        d.line((X_ - q_ * 3.2, Y_ - q_ * 1.2, X_ - q_ * 1.4, Y_ - q_ * 1.8, X_, Y_, X_ + q_ * 1.4, Y_ - q_ * 1.9, X_ + q_ * 3.4, Y_ - q_ * 1.), fill='#fff4e4', width=2, joint='curve')
    if lit:                                                       # act over: four hundred bulbs
        glow, o = Image.new('RGB', base.size, '#000000'), Image.new('RGB', base.size, '#000000')
        g1, g2 = ImageDraw.Draw(glow), ImageDraw.Draw(o)
        dots = [(cx + R_ * math.cos(2 * math.pi * i / 48), cy + R_ * math.sin(2 * math.pi * i / 48), '#ffe8a8') for i in range(48)]
        for i in range(16):
            t = math.pi * i / 8 + .1
            dots += [(cx + R_ * q_ * math.cos(t), cy + R_ * q_ * math.sin(t), ('#ff8ac0', '#8ae8ff', '#ffd060')[i % 3]) for q_ in (.25, .45, .65, .85)]
        dots += [(58 + i * 2.6, deck - 3.2, '#ffd890') for i in range(int((end - 58) / 2.6))] + [(70 + i * 13., deck - 9.7, '#fff0c0') for i in range(6)]
        for x, y, c_ in dots:
            X_, Y_ = (x - x0) * den, (y - y0) * den
            g1.ellipse((X_ - 6, Y_ - 6, X_ + 6, Y_ + 6), fill=c_)
            g2.ellipse((X_ - 2.3, Y_ - 2.3, X_ + 2.3, Y_ + 2.3), fill=c_)
        lamp = ImageChops.add(glow.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .75)), o.filter(ImageFilter.GaussianBlur(.6)))
        A = base.getchannel('A')
        base = ImageChops.screen(base.convert('RGB'), lamp).convert('RGBA')
        base.putalpha(A)
    al = np.asarray(base).copy()                                  # to the right, above the roofs, it melts into the sky of the street
    X_ = np.arange(W * den) / den + x0
    Y_ = np.arange((y1 - y0) * den) / den + y0
    f = 1 - smooth(97, x0 + W - 6, X_)[None, :] * (1 - smooth(40, 46, Y_))[:, None]
    al[..., 3] = (al[..., 3] * f).astype(np.uint8)
    return Image.fromarray(al, 'RGBA')


@art2d.cached
def drift(i=0, c='#e0bc8c', w=300, h=200):
    """blown sand: thick in the middle, single grains at the edge"""
    import numpy as np
    from PIL import Image
    from scn.skypaint import fractal, smooth
    g = np.random.default_rng(i)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    n = fractal(w, h, 4, 3, g, 4) - .5
    m = np.clip(1 - d + n * 1.3, 0, 1)
    m *= 1 - smooth(.86, 1., d)
    a = np.maximum(smooth(.30, .62, m) * .92, (g.random((h, w)) < smooth(.02, .5, m) * .55) * .85)
    rgb = np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)], np.float32)
    v = 1 + (fractal(w, h, 30, 30, g, 3) - .5) * .35 + (g.random((h, w)) - .5) * .12
    out = np.concatenate([np.clip(rgb * v[..., None], 0, 255), a[..., None] * 255], -1)
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


@art2d.cached
def blade(c='#ffb458', w=60, h=220, soft=9):
    """light that falls through a gap: bright at the foot of the fence, gone two metres on"""
    from PIL import Image, ImageDraw, ImageFilter
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    for y in range(h):
        t = 1 - y / h                                            # the lower edge of the picture lies nearest to the fence
        q = w * (.10 + .16 * (1 - t))
        d.line((w / 2 - q, h - 1 - y, w / 2 + q, h - 1 - y), fill=int(255 * t ** 1.5))
    im = Image.new('RGBA', (w, h), c)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(soft)).transpose(Image.FLIP_TOP_BOTTOM))
    return im


def kite(g, x, y, z, s_=.5, rot=.5, tail=1.4, c=('#d8382e', '#f0c23a')):
    """a child's kite with a tail of bows"""
    ca, sa = math.cos(rot), math.sin(rot)
    q = lambda a, b: (x + a * ca - b * sa, y, z + a * sa + b * ca)
    pts = [q(0, s_), q(-s_ * .62, s_ * .28), q(0, -s_ * .8), q(s_ * .62, s_ * .28)]
    m = q(0, s_ * .28)
    for i in range(4):
        g.poly([pts[i], pts[(i + 1) % 4], m], cloth(c[i % 2]))
    g.tube([pts[0], pts[2]], .008, wood('#c8a878'), 4)
    g.tube([pts[1], pts[3]], .008, wood('#c8a878'), 4)
    p, n, a = pts[2], 9, []
    for i in range(n + 1):
        t = i / n
        a.append((p[0] + .22 * math.sin(t * 7) * t + .1 * t, y - .01, p[2] - tail * t))
    g.tube(a, .006, flat('#e8e0d0'), 4)
    for i in range(2, n + 1, 2):
        X_, _, z_ = a[i]
        for sd in (-1, 1):
            g.poly([(X_, y - .015, z_), (X_ + sd * .10, y - .015, z_ + .05), (X_ + sd * .10, y - .015, z_ - .05)], cloth(c[(i // 2) % 2]))


def fence(K, u0=0, u1=94, top=96, posters=True):
    """boards from the wall line up to `top`, tarred, patched, written on; five gaps let the evening through"""
    r = random.Random(79)
    H, TAR, NEW = Z(top), '#43322e', '#8a6a4c'
    g = G('fence')
    gaps = {4: .045, 8: .030, 11: .055, 14: .032, 17: .046}
    x, i, end, light_ = X(u0) - .3, 0, X(u1) - .02, []
    while x < end - .05:
        w = min(r.uniform(.15, .225), end - x)
        h, new = H + r.uniform(-.13, .10), i in (6, 13)
        y = -.035 if i % 2 else -.008
        m = wood(NEW if new else TAR, .6, .85, .9 if not new else .4, 1.1, 'z')
        if i % 5 == 2:                                          # a board that has split at the top
            g.slab([(x, 0), (x + w, 0), (x + w, h - .25), (x + w * .55, h - .02), (x + w * .45, h - .4), (x + w * .3, h), (x, h - .08)], y - .03, y, m)
        else:
            g.slab([(x, 0), (x + w, 0), (x + w, h - r.uniform(0, .05)), (x, h)], y - .03, y, m)
        for z in (.52, 2.28, 3.86):
            for q in (.25, .75):
                g.ball(x + w * q, y - .034, z + r.uniform(-.03, .03), .013, iron(), 5)
        x += w - .012
        if i in gaps:
            light_.append(x + gaps[i] / 2)
            x += gaps[i]
        i += 1
    for z in (.62, 3.76):                                       # rails, on this side: whoever built it stood in the street
        g.box(X(u0) - .3, end, -.115, -.045, z - .06, z + .06, wood('#54403a', .6, .85, .9, 1., 'x'))
    zk = 1.08                                                   # the hole at the height of a child on a crate
    g.lathe([(.075, 0), (.06, -.012), (.055, .02)], X(33), -.045, zk, wood('#2a1e1c', .5, .9), 14, 'y')
    g.lathe([(.056, -.003), (0, -.003)], X(33), -.045, zk, emit('#ffc060', 8, 4.2), 14, 'y')
    g.quad(X(u0), end, .05, H - .22, .10, emit('#ffb04a', 7, 3.6))
    I = iron()
    for k in range(7):                                          # wire along the top, and what the wind left in it
        a = X(u0) + .1 + k * (end - X(u0) - .2) / 6
        g.tube([(a, -.05, H - .15), (a, -.17, H + .22)], .014, I, 5)
    for e, (dy, dz) in enumerate(((-.10, .10), (-.17, .21))):
        g.wire((X(u0) - .2, dy, H + dz), (end, dy, H + dz - .02), .05, .006)
        for k in range(26):
            a = X(u0) + (end - X(u0)) * (k + .5 * e) / 26
            g.tube([(a - .03, dy, H + dz - .05), (a + .03, dy, H + dz + .01)], .005, I, 3)
            g.tube([(a - .03, dy, H + dz + .01), (a + .03, dy, H + dz - .05)], .005, I, 3)
    g.build()
    text('NO THROUGH ROAD', (X(u0 + 4) + X(u1 - 3)) / 2, Z(136), .46, paint('#d8d2c4', .8, .9, .9, under=TAR), font='BebasNeue-Regular.ttf', y=-.072, ext=.002, bev=0, width=X(u1 - 3) - X(u0 + 4), name='t noink')
    w = Face(u0, u1, top, name='fence bills')
    if posters:
        w.picture(art2d.poster('missing'), 63.5, 160, .36, .50, .03, fade=.12, out=.075)
    w.picture(art2d.poster('fair'), 15, 162, .40, .56, -.05, fade=.40, out=.075)
    w.picture(art2d.label('CITY ORDER  1979', '#c8ccd0', '#2a3440', w=300), 82, 151, .56, .19, .04, fade=.2, out=.07)
    w.picture(art2d.label('5c A LOOK', '#d8b888', '#2a2030', 'PermanentMarker-Regular.ttf', 260, 110), 45, 187, .50, .21, .06, out=.08)
    w.picture(art2d.graffiti("WHATS BEHIND?", 'tag', ('#e8e4f0', '#000', '#000'), 21), 74, 180, 1.12, .30, .03, out=.075, name='card noink')
    w.picture(art2d.graffiti('NOTHING', 'tag', ('#8ad0e8', '#000', '#000'), 22), 70, 190, .72, .28, -.04, out=.075, name='card noink')
    w.picture(art2d.graffiti('THE SEA DUMMY', 'tag', ('#ff9ac0', '#000', '#000'), 23), 73, 201, 1.12, .30, .02, out=.075, name='card noink')
    w.picture(art2d.stain(3, 'moss'), 6, 204, .7, .7, out=.07, name='card noink')
    w.g.build()
    q = G('fence kite noink')
    kite(q, X(80), -.24, H - .06, .42, .75, 1.3)
    q.build()
    # what lies in front: the crate to stand on, sand that found its way through, weeds
    f = G('fence foot')
    X0 = X(33)
    for z in (.02, .14, .26):
        f.box(X0 - .24, X0 + .24, -.50, -.475, z, z + .09, wood('#b08a58', .5, .8, .6))
        f.box(X0 - .24, X0 - .215, -.475, -.14, z, z + .09, wood('#a07a4c', .5, .8, .6, 1., 'y'))
    f.box(X0 - .25, X0 + .25, -.50, -.13, .36, .385, wood('#b8925e', .5, .8, .6))
    f.build()
    for k, (u, y, w_, d_) in enumerate(((14, 216.6, 30, 5), (52, 216.2, 40, 4.4), (84, 216.8, 24, 5))):
        geo.floor_card(drift(31 + k), X(u), D(y), w_ / 28, d_ / 8.65 * 1.5, .006 + k * .001, rough=.95, name='floor noink flat')
    st.weeds(K, 4, 9, 8)
    st.weeds(K, 90, 7, 6)
    for x in light_:                                            # five blades of light on the pavement
        geo.floor_card(blade(), x + .52, -1.18, .62, 2.2, .012, glow=1.5, skew=.45, name='floor noink flat')
    K.glow(47, 196, 46, '#ffb45c', .12, unless='a4_fence_open')


def fence_return(K, u=0, top=96):
    """the same fence where it crosses the road, seen from its end: in front of the fight"""
    with grab() as o:
        g = G('fg fence')
        r = random.Random(80)
        H, x0, x1 = Z(top), X(u - 7), X(u + 1.5)
        y = D(386)
        g.box(x0, x1, y, 0, 0, H, wood('#43322e', .6, .85, .9, 1.1, 'z'))
        yy = y
        while yy < -.3:                                          # board ends of different height, seen along the top
            q = r.uniform(.18, .24)
            g.box(x0, x1 + r.uniform(-.02, .03), yy, yy + q - .02, H - .05, H + r.uniform(-.02, .16), wood('#5a453c', .6, .85, .9, 1.1, 'z'))
            yy += q
        for k in range(5):                                       # raking shores that hold it up
            a = y + 1.2 + k * 3.7
            g.tube([(X(u + 7), a, 0), (x1, a, 2.1)], .06, wood('#6a5244', .6, .85, .9), 6)
        g.build()
    K.front('fence_return', [(u, 386)], o, parallax=1.0, dark=.62, unless='a4_fence_open')


def gate(K, u0=0, u1=94, hour='dusk', lit=False, boards=True, sign=False):
    """the fence is down: an iron arch SEAGATE, steps that go down to the sands, and the west"""
    z = lambda y: Z(y, 6.)
    o = geo.card(west_view(hour=hour, lit=lit), X(-8 + 96), (z(-28) + z(214)) / 2, 192 / 28, z(-28) - z(214), y=6., name='view noink')
    o.data.materials[0] = backdrop(west_view(hour=hour, lit=lit), 1.)
    a, b = u0 + 10, u0 + 62                                      # the gap with its two stone posts
    I, ST = paint('#2c3a44', .45, .5, .4, '#8a5a3c', .5), stone('#c8b8a0', blocks=(.6, .3))
    g = G('seagate')
    g.box(X(u0) - .4, X(u1), -.02, .34, -.02, .05, slabs('#b8a894', .9, .9))
    for u in (a, b):
        x = X(u)
        g.box(x - .20, x + .20, -.10, .30, 0, .26, stone('#b8a890'))
        g.box(x - .165, x + .165, -.065, .265, .26, 1.86, ST)
        g.box(x - .21, x + .21, -.11, .31, 1.86, 1.98, stone('#d8c8b0'))
        g.lathe([(.06, 0), (.05, .10), (.09, .14), (.02, .18)], x, .10, 1.98, I, 12)
        g.ball(x, .10, 2.30, .15, flat('#e8dcc8', .15) if not lit else emit('#ffe2a8', 14, 4.), 16)
        g.lathe([(.05, 0), (.03, .05), (0, .09)], x, .10, 2.44, I, 10)
    # the arch: a painted band between two bows with the name on it, flowers of wrought iron at the ends
    xm, hw = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2 - .10
    bow = lambda t, up: (xm - hw * math.cos(t), .10, 2.30 + up + .92 * math.sin(t))
    for up, rr in ((0., .024), (.44, .024)):
        g.tube([bow(math.pi * i / 24, up) for i in range(25)], rr, I, 7)
    TEAL = paint('#1f5a66', .5, .55, .5, '#8a5a3c', .3)
    n = 30
    for i in range(n):                                           # the band
        t0, t1 = math.pi * (.10 + .80 * i / n), math.pi * (.10 + .80 * (i + 1) / n)
        p, q, p2, q2 = bow(t0, 0.), bow(t1, 0.), bow(t0, .44), bow(t1, .44)
        g.poly([(p[0], .09, p[2]), (q[0], .09, q[2]), (q2[0], .09, q2[2]), (p2[0], .09, p2[2])], TEAL)
    for t in (.045, .955):
        p, q = bow(math.pi * t, 0.), bow(math.pi * t, .44)
        g.ring((p[0] + q[0]) / 2, 0, (p[2] + q[2]) / 2, .09, .115, .09, .11, I, 16)
    word = 'SEAGATE'
    for i, c in enumerate(word):
        t = math.pi * (.5 + (i - 3) * .098)
        p, e = bow(t, .22), 1e-3
        q = bow(t + e, .22)                                      # the letters stand along the bow
        text(c, p[0], p[2], .29, flat('#ffeec4', .4), font='AlfaSlabOne-Regular.ttf', y=.075, ext=.008, bev=0, rot=math.atan2(q[2] - p[2], q[0] - p[0]), name='t sharp')
    g.lathe([(.05, 0), (.03, .08), (.075, .15), (0, .24)], xm, .10, 3.64, brass(), 12)
    # railings left and right, handrails that dip away down the five steps
    for p, q in ((X(u0) - .4, X(a) - .17), (X(b) + .17, X(u1) - .04)):
        for zz, rr in ((1.0, .026), (.86, .012), (.14, .018)):
            g.tube([(p, .10, zz), (q, .10, zz)], rr, I, 7)
        n = max(2, int((q - p) / .13))
        for k in range(n + 1):
            x = p + (q - p) * k / n
            g.tube([(x, .10, .14), (x, .10, .98)], .010, I, 5)
            if k < n and k % 2 == 0:
                g.ring(x + (q - p) / n, 0, .55, .05, .064, .09, .11, I, 14)
    for x in (X(a) + .30, X(b) - .30):
        g.tube([(x, .28, .98), (x, .5, 1.0), (x, 2.3, -.02)], .024, I, 7)
        for t in (.0, .33, .66):
            g.tube([(x, .5 + 1.8 * t, 1. - 1.02 * t), (x, .5 + 1.8 * t, -.4 - 1.02 * t)], .014, I, 5)
    g.box(X(a) + .2, X(b) - .2, .30, .36, -.02, .062, brass())    # the worn edge of the first step
    g.build()
    r = random.Random(81)
    if boards:                                                   # the fence itself, taken down in the wrong order
        f = G('boards')
        for i, t in enumerate(('RO', 'NO', 'TH', 'AD', 'UGH')):
            x, w, h, lean = X(70.5 + i * 5.0), .21, r.uniform(1.25, 1.72), r.uniform(-.05, .05)
            yb, yt = -.50 - .05 * (i % 2), -.02 - .03 * (i % 3)
            m = wood('#4a3832' if i != 3 else '#8a6a4c', .6, .85, .9, 1.1, 'z')
            q0, q1 = [(x - w / 2, yb, 0), (x + w / 2, yb, 0), (x + w / 2 + lean, yt, h), (x - w / 2 + lean, yt, h - .06)], .028
            f.poly(q0, m)
            f.poly([(q0[1][0], yb, 0), (q0[1][0], yb + q1, 0), (q0[2][0], yt + q1, h), q0[2]], m)
            f.poly([q0[3], q0[2], (q0[2][0], yt + q1, h), (q0[3][0], yt + q1, h - .06)], m)
            zz = h * (.62 if i % 2 else .5)
            text(t[:2], x + lean * zz / h, zz, .17, flat('#d8d2c4', .8), font='BebasNeue-Regular.ttf', y=yb + (yt - yb) * zz / h - .02, ext=.001, bev=0, name='t noink')
        for k in range(9):
            q = X(r.uniform(66, 96)), -r.uniform(.5, .95)
            f.tube([(q[0], q[1], .012), (q[0] + r.uniform(-.06, .06), q[1] + r.uniform(-.05, .05), .012)], .006, iron(), 4)
        f.build()
    if sign:                                                     # the last board of the fence
        f = G('last board')
        x0, x1 = X(65.5), X(92)
        f.slab([(x0, .60), (x1 - .02, .55), (x1, .96), (x0 + .03, 1.0)], .0, .035, wood('#4a3832', .6, .85, .8, 1.1, 'x'))
        for q in (x0 + .07, x1 - .08):
            f.tube([(q, -.01, .92), (q, -.01, 1.03)], .009, manila_(), 5)
        f.build()
        geo.card(art2d.graffiti('TO THE SEA', 'roller', ('#ffe9b8', '#000', '#000'), 31), (x0 + x1) / 2, .79, .92, .36, y=-.012, rot=-.03, name='card noink')
    for k, (u, y, w_, d_) in enumerate(((18, 217.5, 60, 9), (42, 220.5, 84, 12), (12, 227, 60, 10), (84, 217, 40, 6))):  # sand
        geo.floor_card(drift(41 + k), X(u), D(y), w_ / 28, d_ / 8.65 * 1.5, .006 + k * .001, rough=.95, name='floor noink flat')
    q = G('gate kite noink')
    kite(q, X(26), 3., Z(66, 3.), .30, .35, .9)
    q.build()
    # the light of the west on the first metres of Kettle Street
    geo.light('AREA', (X(36), 1.1, 1.7), 420, '#ffb868', 1.7, (math.radians(-66), 0, math.radians(34)), 1.9)
    geo.floor_card(blade('#ffc470', 120, 220, 18), X(58), -2.0, 3.6, 4.2, .012, glow=.8, skew=.5, name='floor noink flat')


def manila_():
    return wood('#c8a868', .4, .9, .5, .4)
