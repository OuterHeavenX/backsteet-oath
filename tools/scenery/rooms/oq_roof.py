"""Rosie's roof at night: the whole city as a map of lights, and two lawn chairs to read it from.

Picture idea: the roof is a dark, quiet stage; behind the parapet Bellwether lies spread out like a map, streets drawn in lamps. We look
south over Kettle Street, so uptown (east) stands at the left with the Greyline tower and its cold white crown, and the sea (west) is at
the right: the moon hangs over the boardwalk wheel, which is a dark ring until somebody lights it. The mast of the pirate station
stands between the two worlds. Nobody's head has anything bright behind it: chairs and parapet are the calm middle.

Light: a high cool moon from the right, a warm bulkhead lamp at the left, a string of bulbs, the orange valves of the transmitter, and
lamp light that rises from the shop stairs and from the street below.

Stories: 1. T + N '86 scratched into the parapet, right between the chairs. 2. Rosie grows tomatoes in paint buckets; her scarecrow wears
headphones and a station shirt, broken records on strings do the rest ("NOT FOR PIGEONS"). 3. The transmitter: a chassis on a fruit crate,
a needle that trembles, the cable taped all the way to the stairs. 4. The aerial is made of a bicycle wheel, coat hangers and a hub cap.
5. A white cat sits on the parapet and watches the wheel that does not turn. ROOF CLOSED says the door; somebody changed that."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import skyline as sk
from kit import skyport as sp
from kit import street as st
from kit.arch import *
from scn import post, rig
from scn.all import *

PREVIEW = ['nico', 'tess']
STATES = dict(
    wheel_lit=dict(region=(540, 652, 78, 178), requires='a4_lights_done'),          # the wheel burns again
    crown_dark=dict(region=(140, 226, 4, 112), requires='act4_done'),               # Greyline's crown goes out
    chair_bulb=dict(region=(298, 386, 98, 234), requires='act4_done & ah:roof'),    # one bulb comes down to the two chairs, and a second year in the brick
)
LAYERS = []                                  # one picture: the city is painted for this room alone
SUN = (-.80, .62, -1.05)
LOOK = dict(exposure=1.22, white=4.8, sat=1.10, contrast=1.08, lift='#0a0a20', gain='#fbf6ff', shadow_tint='#2a3068', light_tint='#ffd8a0', tint=.10,
            bloom=.7, bloom_at=1.05, ink='#0c0a1e')
META = dict(rim=dict(color='#c4ccff', dir=[-.8, .5], strength=.42), cast_shadow=dict(dir=rig.cast_dir(SUN), alpha=.2),
            grade=dict(lift='#0a0818', gain='#fff6ec', saturation=1.03, contrast=1.03, vignette=.22), clouds=dict(files=[], count=0))
LIGHTMAP = dict(level=.84, floor=.68, tint=(.99, .98, 1.05))
HZ = 126.                                    # the horizon
WHEEL = (596, 121, 20)                       # hub and radius of the wheel on Lamplight Pier
MOON = (590, 30)


def light(K):
    rig.sky('#3a4070', '#625c80', '#322c44', .85)
    rig.sun(SUN, 2.3, '#ccd2f4', 1.6)


# ================================================================================================= the painted distance
@art2d.cached
def city(W=860, x0=-110, y0=-28, y1=196, den=4):
    """sky, sea and the city as a map of lights, in true perspective: eye 60 m over the ground, horizon at HZ"""
    from scn.skypaint import Sky, fractal, smooth
    HZ, F, H, mx, my = 126., 520., 60., 590., 30.
    s = Sky(W, y0, y1, den, 17)
    s.grade([(-28, '#0a1034'), (14, '#121a4c'), (52, '#232a6a'), (88, '#443c80'), (112, '#7a5488'), (HZ, '#b87a80'), (150, '#8a5a70')], 5.)
    s.stars(230, 92, '#eef0ff', .09)
    s.glow(170 - x0, 122, 330, 52, '#ffb070', .42)
    s.glow(420 - x0, 126, 260, 26, '#ff9a80', .22)
    s.glow(mx - x0, my, 230, 150, '#8a98e8', .40, 1.6)
    s.streaks(38, 112, '#8a80c8', .34, (2, 20), .44, .22)
    s.glow(mx - x0, my, 62, 56, '#c8d0ff', .55, 1.5)
    s.disc(mx - x0, my, 13., '#fffef8', .7, '#dfe2f2')
    for y, h, a_, sd in ((41, 5., .85, 3), (24, 3.2, .5, 9), (58, 4., .5, 14)):          # thin bars of cloud across the moon, lit from behind
        n = fractal(s.w, s.h, 5, 40, np.random.default_rng(sd), 4) - .5
        d_ = np.abs(s.yy - y - 3 * np.sin(s.xx * .013 + sd) + n * 13) / h
        near = np.exp(-((s.xx - (mx - x0)) / 95.) ** 2)
        k = np.clip(1 - d_, 0, 1) ** .8 * a_ * (.18 + .82 * near)
        c = np.array(post.rgbf('#5a5ea8'), np.float32) + (np.array(post.rgbf('#dcdcff'), np.float32) - np.array(post.rgbf('#5a5ea8'), np.float32)) * near[..., None] * .7
        s.a += (c - s.a) * k[..., None]
    s.haze(108, HZ + 8, '#c08a90', .35)
    r = random.Random(1986)
    w, h = s.w, s.h
    sc = lambda x, y: ((x - x0) * den, (y - y0) * den)
    P = lambda gx, gz, gh=0.: sc(320 + F * gx / gz, HZ + F * (H - gh) / gz)
    coast = lambda z: 330 + .062 * z + 26 * math.sin(z * .004) + 14 * math.sin(z * .011 + 1)
    below = smooth(HZ - .4, HZ + .4, s.yy)
    # ---- the sea with the moon's road on it
    q = np.maximum(s.yy - HZ, .25)
    sea = np.stack([np.interp(q[:, 0], [0, 3, 12, 34, 70], [post.rgbf(c)[i] for c in ('#9a86b4', '#5a5c9c', '#2c3a78', '#1a285c', '#101a44')]) for i in range(3)], -1)[:, None, :]
    a = np.broadcast_to(sea, s.a.shape).astype(np.float32).copy()
    row = np.log(q / 1.1 + 1) * 34
    wave = np.zeros((h, w), np.float32)
    g = np.random.default_rng(5)
    for k in range(5):
        f, p = g.uniform(.05, .22), g.uniform(0, 6.28, 2)
        wave += np.sin(row * (.55 + .33 * k) + p[0] + 1.6 * np.sin(s.xx * f + p[1] + row * .21)) / 5
    wave += (fractal(w, h, 16, 60, g, 3) - .5) * .9
    a += (np.array(post.rgbf('#8f98d8'), np.float32) - a) * (smooth(.2, .5, wave) * .22)[..., None]
    road = np.clip(1 - np.abs(s.xx - (mx - x0)) / (11 + q * .62), 0, 1) ** .8
    a += (np.array(post.rgbf('#a8b0ec'), np.float32) - a) * (road * .38)[..., None]
    a += (np.array(post.rgbf('#fbf6ff'), np.float32) - a) * np.clip(smooth(-.05, .3, wave) * road * .95, 0, 1)[..., None]
    s.a = s.a * (1 - below)[..., None] + a * below[..., None]
    base = Image.fromarray((np.clip(s.done(1.2, .5), 0, 1) * 255).astype(np.uint8)).convert('RGB')
    glow = Image.new('RGB', (w, h), 0)                                                  # everything that shines, on black
    d, e = ImageDraw.Draw(base), ImageDraw.Draw(glow)
    mixc = lambda c1, c2, t: tuple(int(p + (q_ - p) * t) for p, q_ in zip(c1, c2))
    rgb = lambda c: tuple(int(v * 255) for v in post.rgbf(c))
    air = rgb('#7a5a80')
    fog = lambda z: 1 - math.exp(-max(0, z - 500) / 5200.)

    def poly(p, c):
        d.polygon(p, fill=c)
        e.polygon(p, fill=0)

    def spark(gx, gz, gh, c, size=1., k=1.):
        x, y = P(gx, gz, gh)
        q_ = max(.55, size * F / gz * den)
        c = tuple(int(v * k) for v in rgb(c))
        e.ellipse((x - q_, y - q_, x + q_, y + q_), fill=c)
    # ---- the land
    land = [P(coast(z), z) for z in range(420, 20000, 60)]
    d.polygon([(0, land[-1][1])] + [(land[-1][0], land[-1][1])] + land[::-1] + [(land[0][0], h), (0, h)], fill=rgb('#2c2850'))
    far = np.asarray(base).astype(np.float32)                                            # paler and warmer towards the horizon
    t = np.clip(1 - (s.yy - HZ) / 26, 0, 1) ** 2 * .75 * below
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).polygon([(0, land[-1][1])] + land[::-1] + [(land[0][0], h), (0, h)], fill=255)
    t = t * (np.asarray(mask) / 255.)
    far += (np.array(rgb('#8a5c78'), np.float32) - far) * t[..., None]
    base.paste(Image.fromarray(far.astype(np.uint8)))
    d = ImageDraw.Draw(base)
    ca, sa = math.cos(.47), math.sin(.47)
    G_ = lambda u, v: (u * ca - v * sa, u * sa + v * ca)                                 # street grid, turned against the view
    canal = lambda gx, gz: abs(gz - 1900 - 260 * math.sin(gx * .0016 + .8)) < 42
    bx, bz = 92., 74.
    # ---- streets: a warm ribbon, then lamps on both sides
    lamps = []
    for along in (0, 1):
        for i in range(-90, 150):
            step = (bx, bz)[along]
            wide = i % 5 == 0
            pts = []
            for j in range(-60, 170):
                gx, gz = G_(i * step, j * 46.) if along == 0 else G_(j * 46., i * step)
                if gz < 420 or gz > 7500 or gx > coast(gz) - 12 or abs(gx / gz) > .92 or canal(gx, gz):
                    pts = []
                    continue
                pts.append((gx, gz))
                if len(pts) > 1:
                    wd = max(1, int((15 if wide else 8) * F / gz * den * .42))
                    d.line([P(*pts[-2]), P(*pts[-1])], fill=mixc(rgb('#8a5a50' if wide else '#5a4058'), air, fog(gz)), width=wd)
                if gz < 4600 or r.random() < .4:
                    lamps.append((gz, gx, wide))
    # ---- houses and lamps, far to near
    todo = [(z, 1, x, wide) for z, x, wide in lamps]
    for i in range(-90, 150):
        for j in range(-90, 150):
            cx, cz = G_((i + .5) * bx, (j + .5) * bz)
            if cz < 440 or cz > 6200 or abs(cx / cz) > .95 or cx > coast(cz) - 30:
                continue
            park = (i * 7 + j * 13) % 37 == 0
            for k in range(8):
                u, v = (k % 4 - 1.5) * 19., (k // 4 - .5) * 30.
                gx, gz = G_((i + .5) * bx + u, (j + .5) * bz + v)
                if not canal(gx, gz):
                    todo.append((gz, 0, gx, (r.uniform(7.5, 9.6), r.uniform(9, 13), 9 + r.random() ** 2 * 17 if not park else 0)))
    for k in range(46):                                                                   # uptown, at the left
        gz = r.uniform(1900, 3000)
        gx = r.gauss(-820, 260)
        todo.append((gz, 2, gx, (r.uniform(11, 30), r.uniform(12, 24), 50 + 230 * math.exp(-((gx + 820) / 270) ** 2) * r.uniform(.2, 1.))))
    for k in range(9):                                                                    # and a few tall ones by the harbour
        todo.append((r.uniform(2300, 4200), 2, r.uniform(-250, 260), (15, 15, r.uniform(38, 78))))
    todo.sort(key=lambda q_: -q_[0])
    warm = ('#ffb45c', '#ffc880', '#ff9e50', '#ffd9a0', '#ffe8c0')
    for gz, what, gx, o in todo:
        f_ = fog(gz)
        if what == 1:
            spark(gx, gz, 7, '#ffb050' if o or r.random() < .8 else '#d8e8ff', 2.1 if o else 1.5, min(1., (1.2 if o else .85) * (.5 + 900 / gz)))
            continue
        hw, hd, hh = o
        if hh <= 0:                                                                       # a little park: trees and one lamp
            x, y = P(gx, gz, 5)
            q_ = 9 * F / gz * den
            d.ellipse((x - q_, y - q_ * .6, x + q_, y + q_ * .6), fill=mixc(rgb('#22304c'), air, f_))
            continue
        c = [G_(a_, b_) for a_, b_ in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]
        c = [(gx + p[0], gz + p[1]) for p in c]
        tone = r.uniform(.72, 1.15) * (.72 if gz < 1700 and what == 0 else 1.)
        roof = mixc(tuple(min(255, int(v * tone)) for v in rgb('#3e4274' if what == 0 else '#4a5088')), air, f_)
        left = mixc(tuple(int(v * tone) for v in rgb('#2a2448')), air, f_)
        right = mixc(tuple(int(v * tone) for v in rgb('#36305c')), air, f_)
        top = [P(*p, hh) for p in c]
        bot = [P(*p, 0) for p in c]
        faces = [((3, 0), left), ((0, 1), right)]
        for (i, j), col in faces:
            poly([top[i], top[j], bot[j], bot[i]], col)
        poly(top, roof)
        if what == 0 and r.random() < .45:                                                # a pitched roof instead of a flat one
            m0, m1 = [P((c[i][0] + c[j][0]) / 2, (c[i][1] + c[j][1]) / 2, hh + 5) for i, j in ((0, 1), (2, 3))]
            poly([top[0], top[1], m0], right)
            poly([top[1], top[2], m1, m0], roof)
            poly([top[3], top[0], m0, m1], mixc(left, roof, .45))
        if hh < H and r.random() < .3 and gz < 2600:                                      # a chimney or a stair hut
            x, y = P(gx, gz, hh)
            q_ = 2.6 * F / gz * den
            poly([(x - q_, y - q_ * 2), (x + q_, y - q_ * 2), (x + q_, y), (x - q_, y)], left)
        fl, base_on = 4.2 if what == 2 else 5., (.40 if gz < 1700 else .26) if what == 0 else r.uniform(.08, .36)
        for (i, j), _ in faces:                                                           # windows
            p, q2 = c[i], c[j]
            n = max(1, int(math.hypot(p[0] - q2[0], p[1] - q2[1]) / (6. if what == 0 else 5.)))
            size = max(.5, (.95 if gz < 1700 else 1.25) * F / gz * den)
            for lv in range(int(hh / fl)):
                whole = what == 2 and r.random() < .1
                for m in range(n):
                    if whole or r.random() < base_on:
                        t_ = (m + .5) / n
                        x, y = P(p[0] + (q2[0] - p[0]) * t_, p[1] + (q2[1] - p[1]) * t_, hh - (lv + .55) * fl)
                        k = r.uniform(.35, 1.) * (.5 + .5 * math.exp(-gz / 4000))
                        cc = tuple(int(v * k) for v in rgb(r.choice(warm) if what == 0 or r.random() < .55 else r.choice(('#cfe4ff', '#e8f0ff', '#ffd9a0'))))
                        e.rectangle((x - size * .55, y - size * .75, x + size * .55, y + size * .75), fill=cc)
        if what == 2 and hh > 190:
            spark(gx, gz, hh + 6, '#ff3a30', 2.2)
    for k in range(1500):                                                                 # beyond, only dust of light
        gz = 5200 * (1 + r.random() ** 2 * 3)
        gx = r.uniform(-.9, 1.) * gz
        if gx < coast(gz) - 30:
            spark(gx, gz, 5, r.choice(warm + ('#d8e8ff',)), 1.5, r.uniform(.3, .9))
    # ---- the avenue to uptown with its traffic: red lamps go in, white lamps come out
    for k in range(150):
        t_ = r.random() ** .7
        gz = 560 + 2400 * t_
        gx = -150 - 690 * t_
        for sd, c in ((-5, '#fff0d0'), (5, '#ff4a38')):
            if r.random() < .55:
                spark(gx + sd * 1.4, gz + r.uniform(-8, 8), 1.5, c, 1.3, .9)
    # ---- the canal: lamps and their long reflections
    for k in range(-30, 40):
        gx = k * 44.
        gz = 1900 + 260 * math.sin(gx * .0016 + .8)
        if gx < coast(gz) - 20:
            x, y = P(gx, gz - 20)
            d.line([(x, y - 2), (x, y + 9)], fill=mixc(rgb('#ffb060'), rgb('#4a4478'), .45), width=2)
            spark(gx, gz + 44, 7, '#ffc070', 2., .9)
    # ---- the shore road, and Lamplight Pier: a dark comb in the sea
    for k in range(150):
        gz = 520 * (1.022 ** k)
        spark(coast(gz) - 8 + r.uniform(-3, 3), gz + r.uniform(-5, 5), 7, '#ffd090', 1.1, min(1., .45 + 700 / gz) * r.uniform(.7, 1.))
    pz = 1560.
    pa, pb = P(coast(pz) - 20, pz, 6), P(1010, pz, 6)
    d.line([pa, pb], fill=rgb('#141636'), width=int(1.5 * den))
    k = pa[0]
    while k < pb[0]:
        d.line([(k, pa[1]), (k, pa[1] + 5 * den)], fill=rgb('#141636'), width=3)
        k += 3.4 * den
    for i in range(7):                                                                    # its halls, shut and dark
        x = pa[0] + (pb[0] - pa[0]) * (i + .4) / 7.4
        ww, hh = r.uniform(3, 5.5) * den, r.uniform(3.5, 6) * den
        d.polygon([(x - ww, pa[1]), (x - ww, pa[1] - hh), (x, pa[1] - hh * r.uniform(1.3, 1.9)), (x + ww, pa[1] - hh), (x + ww, pa[1])], fill=rgb('#1c1e46'))
    x = pa[0] + 8
    d.line([(x, pa[1]), (x, pa[1] - 6 * den)], fill=rgb('#141636'), width=2)
    # ---- the harbour bridge: two towers and a chain of lamps
    b0, b1, dk = 366., 462., 127.5
    for xx in (392., 436.):
        d.line([sc(xx, 113), sc(xx, dk)], fill=rgb('#3a2c56'), width=4)
        x, y = sc(xx, 112)
        e.ellipse((x - 2.6, y - 2.6, x + 2.6, y + 2.6), fill=rgb('#ff4030'))
    d.line([sc(b0, dk), sc(b1, dk)], fill=rgb('#3a2c56'), width=4)
    for i in range(49):
        xx = b0 + (b1 - b0) * i / 48
        if xx < 392:
            yy_ = 126 - 12 * ((xx - b0) / 26) ** 1.6
        elif xx > 436:
            yy_ = 126 - 12 * ((b1 - xx) / 26) ** 1.6
        else:
            yy_ = 114 + 10 * (1 - ((xx - 414) / 22) ** 2)
        for yq, kk in ((yy_, .8), (dk - .6, .55)):
            x, y = sc(xx, yq)
            e.ellipse((x - 1.2, y - 1.2, x + 1.2, y + 1.2), fill=tuple(int(v * kk) for v in rgb('#ffe0b0')))
    # ---- light over dark
    A, E = np.asarray(base).astype(np.float32) / 255., np.asarray(glow).astype(np.float32) / 255.
    out = 1 - (1 - A) * (1 - np.clip(E * 1.0, 0, 1))
    for rad, k in ((1.2, .55), (4., .7), (14., .8), (44., .55)):
        b = np.asarray(glow.filter(ImageFilter.GaussianBlur(rad * den / 4))).astype(np.float32) / 255.
        out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(b * k, 0, 1))
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


def distance(K):
    m = bpy.data.meshes.new('city')
    y, x0, x1 = 60., X(-110), X(750)
    m.from_pydata([(x0, y, Z(196, y)), (x1, y, Z(196, y)), (x1, y, Z(-28, y)), (x0, y, Z(-28, y))], [], [(0, 1, 2, 3)])
    geo._uv(m, False)
    m.materials.append(backdrop(city(), 1.))
    link(bpy.data.objects.new('city noink flat', m))



# ================================================================================================= beyond the parapet
def houses(K):
    """the other side of Kettle Street, seen a little from above. K.dark_wins: windows that go out one at a time"""
    r = random.Random(33)
    d = 12.
    rows = [(-112, -40, 158, '#5a3a48'), (-40, 28, 164, '#6a4a44'), (28, 96, 154, '#4a3a52'), (96, 146, 163, '#7a4a42'), (146, 204, 157, '#5c3f4c'),
            (204, 262, 166, '#74504a'), (262, 318, 160, '#503c54'), (318, 384, 169, '#6a4844'), (384, 440, 163, '#58404e'), (440, 492, 173, '#6c4a48')]
    lit = {(4, 1): 'slow', (4, 3): 1, (5, 0): 'tv', (5, 2): 'slow', (6, 1): 1, (6, 3): 'slow', (7, 2): 'slow', (8, 0): 1, (8, 2): 'slow', (9, 1): 1, (3, 0): 1, (3, 2): 'slow',
           (1, 1): 1, (0, 2): 1, (0, 0): 1, (2, 3): 1}
    cols = ('#ffb45c', '#ffc880', '#ff9e50', '#ffd9a0')
    st_ = stone('#8a7e90')
    for n, (u0, u1, top, c) in enumerate(rows):
        g = G('across')
        dd = d + (n * 5 % 3) * .06
        a, b, h = X(u0), X(u1), Z(top, dd)
        m = brick(c, shade(c, -.2), w=.17, h=.06)
        k = max(3, round((u1 - u0) / 15))
        cw = (b - a) / k
        holes = []
        for row in range(3):
            z1 = h - .34 - row * .92
            for i in range(k):
                x = a + cw * (i + .5)
                holes.append((x - .125, x + .125, z1 - .46, z1))
                g.box(x - .16, x + .16, dd - .05, dd, z1 - .50, z1 - .46, st_)
                g.box(x - .16, x + .16, dd - .03, dd, z1, z1 + .06, st_)
                g.box(x - .125, x + .125, dd + .04, dd + .06, z1 - .25, z1 - .23, st_)
                how = lit.get((n, i)) if row == 0 else (1 if r.random() < .3 else None)
                q = (x - .14, x + .14, z1 - .5, z1 + .02, dd + .10)
                g.quad(*q[:4], dd + .13, flat('#1c1a34', .3))
                if not how:
                    if r.random() < .4:
                        g.quad(x - .125, x + .125, z1 - .2, z1, dd + .09, cloth('#5a5470'))
                    continue
                with grab() as o:
                    w = G('win noink')
                    w.quad(*q, emit('#8ab8ff' if how == 'tv' else cols[(n + i) % 4], 1.5, 1.35))
                    w.build()
                if r.random() < .5:
                    g.quad(x - .125, x + .125, z1 - .15, z1, dd + .08, cloth(r.choice(['#c87a5a', '#b8a078', '#6a8a7a'])))
                if row == 0 and how in ('slow', 'tv'):
                    reg = (U(x) - 7, U(x) + 7, SY(z1, dd) - 4, min(181, SY(z1 - .5, dd) + 3))
                    if how == 'tv':
                        K.flicker('tv', reg, o, 'tv')
                    else:
                        K.flicker(f'bed{n}{i}', reg, o, 'slow', every=[14 + n * 3, 34 + n * 4])
        g.holes(a, b, h - 5, h, holes, dd, dd + .12, m)
        g.box(a, b, dd + .16, dd + 1.5, h - 5, h - .16, m, top=tar('#34324e'))
        for u in (a, b - .07):
            g.box(u, u + .07, dd, dd + 1.5, h - .3, h + .02, m)
        g.box(a, b, dd + 1.43, dd + 1.5, h - .3, h + .03, m)
        g.box(a - .02, b + .02, dd - .09, dd + .12, h, h + .06, st_)
        for i in range(int((b - a) / .16)):
            g.box(a + .04 + i * .16, a + .09 + i * .16, dd - .07, dd, h - .09, h, st_)
        # what people keep on their roofs
        for j in range(3):
            x, y = a + (b - a) * (j + r.uniform(.25, .75)) / 3, dd + r.uniform(.5, 1.1)
            z, t_ = h - .16, (n + j) % 5
            if t_ == 0:
                g.box(x - .17, x + .17, y, y + .2, z, z + .55, m, top=st_)
                for q in (-.08, .08):
                    g.lathe([(.05, 0), (.04, .16)], x + q, y + .1, z + .55, paint('#a85a40', .8), 8)
            elif t_ == 1:
                sk.aerial(g, x, r, .5, y=y, z=z)
            elif t_ == 2:
                g.prism([(y, z), (y + .5, z), (y + .5, z + .32), (y, z + .12)][::-1], x - .28, x + .28, emit('#ffb868', .9, .8) if n in (2, 6) else flat('#2a2c4c', .2, .6))
                for q in (-.28, -.1, .1, .28):
                    g.tube([(x + q, y - .01, z + .13), (x + q, y + .5, z + .33)], .012, iron(), 4)
            elif t_ == 3:
                g.box(x - .28, x + .28, y, y + .4, z, z + .62, m, top=tar('#34324e'))
                g.box(x - .09, x + .09, y - .02, y, z, z + .5, paint('#4a5a7a'))
            else:
                g.lathe([(.05, 0), (.05, .3), (.10, .3), (.03, .4)], x, y, z, galv(), 10)
        g.build()
    # lamp light from the street between the two rows
    geo.light('AREA', (X(190), 8.5, Z(200, 8.5)), 420, '#ffa860', 14., (math.radians(100), 0, 0), 1.2)


def tower(K):
    """Greyline: the tallest slab of uptown with a cold white crown"""
    dark = K.state == 'crown_dark'
    g, r, y = G('tower'), random.Random(9), 44.
    x, W, h, zb = X(183), 25 / core.S, Z(48, y), Z(139, y)
    a, b = x - W / 2, x + W / 2
    m, rib = flat('#2c3058', .35, .5), flat('#474c80', .4, .5)
    g.box(a, b, y, y + .6, zb, h, m)
    g.box(a - .10, a, y + .1, y + .5, zb, h - .55, flat('#232648', .4))
    g.box(b, b + .10, y + .1, y + .5, zb, h - .85, flat('#232648', .4))
    n, nz = 11, 52
    M = [emit('#ffe0a8', 1.3, 1.2), emit('#dce8ff', 1.2, 1.1)]
    for j in range(nz):
        z = h - .12 - (h - zb) * j / nz
        whole = r.random() < .08
        for i in range(n):
            if whole or r.random() < .20:
                u = a + W * (i + .5) / n
                g.quad(u - .022, u + .022, z - .038, z - .008, y - .006, r.choice(M))
    for i in range(n + 1):
        u = a + W * i / n
        g.box(u - .006, u + .006, y - .016, y, zb, h, rib)
    white = flat('#3a3f68', .5) if dark else emit('#e4f0ff', 3.0, 2.2)
    pale = flat('#333860', .5) if dark else emit('#c8dcff', 1.6, 1.25)
    for k, (w, z0, z1) in enumerate(((1.02, 0, .07), (.86, .11, .24), (.62, .28, .40), (.34, .44, .56))):       # stepped lantern
        g.box(x - W / 2 * w, x + W / 2 * w, y - .02, y + .4, h + z0, h + z1, white if k in (0, 2) else pale)
        g.box(x - W / 2 * w * .9, x + W / 2 * w * .9, y, y + .4, h + z1, h + z1 + .05, m)
    g.box(x - .018, x + .018, y + .1, y + .14, h + .5, h + 1.15, rib)
    g.build()
    if not dark:
        sp.halo(x, h + .25, 1.35, '#cfe0ff', .55, y - .1)
        sp.halo(x, h + .22, .55, '#f0f6ff', .55, y - .12)
        K.glow(183, 42, 26, '#cfe0ff', .12)
    sp.halo(x, zb + .1, 1.6, '#c08070', .5, y - .2, flat_=.35)
    sp.signal(G('sig'), x, y + .05, h + 1.18, .035, glow=.5, rad=.26, K=K, name='towerlamp', period=3.4, duty=.45)


def wheel(K):
    """the wheel on Lamplight Pier: a dark ring, or (wheel_lit) all its colours, turning"""
    lit = K.state == 'wheel_lit'
    cx, cy, R_ = WHEEL
    y = 40.
    x, z, R_ = X(cx), Z(cy, y), R_ / core.S
    dk = flat('#161a40', .6) if not lit else flat('#7a78b8', .5)
    f = G('pier legs')
    for sd in (-1, 1):
        f.tube([(x, y + .06, z), (x + sd * R_ * .52, y + .06, Z(144.5, y))], .028, dk, 5)
    f.box(x - R_ * .8, x + R_ * .8, y, y + .1, Z(145.5, y), Z(143.6, y), dk)
    if lit:
        for i in range(12):
            f.ball(x - R_ * .8 + R_ * 1.6 * i / 11, y - .03, Z(143, y), .022, emit('#ffd890', 7, 3), 6)
    f.build()
    with grab() as o:
        g = G('wheel')
        P_ = lambda q, a: (x + R_ * q * math.cos(a), y, z + R_ * q * math.sin(a))
        for q, rad in ((1., .026), (.90, .016), (.42, .014)):
            g.tube([P_(q, 2 * math.pi * i / 40) for i in range(41)], rad, dk, 5, False)
        for i in range(16):
            a = 2 * math.pi * i / 16
            g.tube([P_(0, 0), P_(1, a)], .010, dk, 4)
            c = ('#ff6a5a', '#ffc84a', '#58d8e0', '#f080d0')[i % 4]
            p = P_(1.06, a)
            g.ball(p[0], y - .03, p[2], .05, emit(c, 3.5, 2.0) if lit else dk, 8)
            if lit:
                for q in (.24, .42, .58, .74, .90):
                    p = P_(q, a)
                    g.ball(p[0], y - .05, p[2], .017, emit(c if q > .5 else '#ffe6b0', 8, 3.2), 6)
                p = P_(1, a + math.pi / 16)
                g.ball(p[0], y - .05, p[2], .020, emit('#ffe6b0', 8, 3.2), 6)
        g.lathe([(0, -.08), (.09, -.07), (.09, .04)], x, y, z, dk if not lit else emit('#ffe0a0', 4, 2.4), 12, 'y')
        g.build()
    if lit:
        K.sprite('wheel', 'spin', cx, cy, o, speed=.10, squash=.951)
        sp.halo(x, z, 1.5, '#ffb070', .42, y + .3)
        for i, c in enumerate(('#ff6a5a', '#ffc84a', '#58d8e0', '#f080d0', '#ffc84a', '#ff8a5a')):               # its colours on the water
            u = cx - 15 + i * 6
            for j in range(3):                                                             # the bay is narrow here: only to line 155
                sp.halo(X(u + (j % 2) * 2.4 - j * .5), Z(147.6 + j * 2.7 + (i % 2) * .8, y), .085 + .02 * ((i + j) % 2), c, .62 - j * .16, y - .3, flat_=.26)
        K.glow(cx, cy, 34, '#ffc080', .22)


# ================================================================================================= the roof itself
HATCH = (44, 126, 347)                       # x from, x to, back edge (the stairs down to the shop are the south exit)


def deck(K):
    r = random.Random(12)
    h0, h1, hy = HATCH
    lines = [214, 233, 256, 283, 313, hy, 400]
    tones = ['#474552', '#504d5a', '#454350', '#4c4957', '#464452', '#4a4855']
    g = G('deck')
    g.quadz(X(-114), X(754), D(214.2), .5, -.001, tar(tones[0]))
    for i in range(6):
        ya, yb = lines[i], lines[i + 1]
        cuts = [-114] + sorted(r.uniform(-60, 700) for _ in range(2)) + [754]
        if i == 5:
            cuts = [-114, h0, h1, 754]
        for j in range(len(cuts) - 1):
            if i == 5 and j == 1:
                continue
            g.quadz(X(cuts[j]), X(cuts[j + 1]), D(yb), D(ya), 0, tar(shade(tones[i], .06 * ((j * 2 + i) % 3 - 1)), .35))
    g.build()
    g = G('seams flat')
    pitch = flat('#201e36', .35, .5)
    for i in range(1, 6):                                                                 # laps of the felt, poured tar
        d_ = D(lines[i])
        a, stops = X(-114), [(X(-114), X(754))] if i < 5 else [(X(-114), X(h0) - .2), (X(h1) + .2, X(754))]
        for a, b in stops:
            st.seam(g, [(a + (b - a) * q / 40, d_ + r.uniform(-.05, .05)) for q in range(41)], .11, .004, pitch)
    for u, ya, yb in ((208, 233, 256), (498, 256, 283), (356, 283, 313), (556, 313, hy), (150, 214, 233), (286, 256, 283)):
        st.seam(g, [(X(u) + .03 * math.sin(q * 2.), D(ya) + (D(yb) - D(ya)) * q / 8) for q in range(9)], .05, .004, pitch)
    g.build()
    for u, y, w, h, c in ((402, 300, 62, 13, '#3c3a48'), (222, 268, 40, 9, '#565260'), (574, 274, 46, 10, '#3e3b4a'), (196, 336, 50, 10, '#403e4c')):
        st.patch(K, u, y, w, h, c, z=.003, skew=2)
    st.puddle(K, 272, 326, 62, 11, z=.004, alpha=.20, tint='#4c5278', seed=4)
    st.puddle(K, 520, 300, 46, 8, z=.004, alpha=.16, tint='#4c5278', seed=8)
    g = G('grit noink flat')
    for i in range(160):
        x, d_ = X(r.uniform(-100, 740)), D(214 + 34 * r.random() ** 1.6)
        g.ball(x, d_, .01, r.uniform(.012, .028), flat(r.choice(['#6a6684', '#565274', '#7e7892']), .9), 5)
    g.build()
    # ---- the stairs down to the shop: warm light comes up from the back room
    g = G('hatch')
    b = D(hy)
    x0, x1 = X(h0), X(h1)
    curb = paint('#5a5a7c', .6, .4, .7)
    for a_, b_ in ((x0 - .16, x0), (x1, x1 + .16)):
        g.box(a_, b_, D(400), b + .1, 0, .13, curb)
    g.box(x0, x1, b, b + .10, -.02, .02, metal('#a08a60', .4, .3, .4))                    # worn brass edge of the first step
    wd = wood('#c8945a', grime=.7)
    for i in range(7):
        z, y = -.19 * (i + 1), b - .28 * i
        g.box(x0, x1, y - .30, y, z - .05, z, wd)
        g.box(x0, x1, y - .02, y, z, z + .19 - .05, paint(shade('#7a4438', -.09 * i), .7, .5, .7))
    for x in (x0 - .08, x1 + .08):
        g.tube([(x, b, 0), (x, b, .92), (x, b - 1.2, .92 - .45), (x, b - 5, .92 - 2.9)], .034, metal('#d8b468', .35, .2, .3), 8)
        g.ball(x, b, .95, .055, brass(), 10)
        g.tube([(x, b - 1.2, -.4), (x, b - 1.2, .47)], .02, iron(), 6)
    g.build()
    geo.light('AREA', (X(85), b - 1.9, .55), 150, '#ffb060', 1.9, (math.radians(-18), 0, 0), 1.2)
    geo.light('POINT', (X(85), b + .4, .5), 26, '#ffa850', .3)
    K.glow(85, 352, 46, '#ffb060', .16, rim=.4)


@art2d.cached
def scratch(w=420, h=130):
    """T + N '86, done with a key: pale lines in dark brick, each gone over three times"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(86)
    S_ = [[(20, 28), (88, 24)], [(54, 27), (52, 104)],                                                   # T
          [(112, 66), (150, 64)], [(131, 46), (130, 86)],                                                # +
          [(176, 104), (178, 26), (226, 102), (228, 24)],                                                # N
          [(262, 22), (257, 40)],                                                                        # '
          [(300, 62), (284, 46), (296, 26), (314, 30), (316, 46), (300, 62), (282, 82), (292, 104), (314, 102), (320, 84), (300, 62)],
          [(382, 28), (356, 48), (344, 84), (358, 106), (384, 100), (386, 78), (368, 66), (346, 80)]]
    for k, (c, wd, jit) in enumerate((('#2a1c30', 11, 0), ('#f2e2d2', 7, 1.6), ('#fff6e8', 4, 2.4), ('#d8c4bc', 2, 5.))):
        for s_ in S_:
            d.line([(x + r.uniform(-jit, jit) + (3 if k == 0 else 0), y + r.uniform(-jit, jit) + (4 if k == 0 else 0)) for x, y in s_], fill=c, width=wd, joint='curve')
    return im


@art2d.cached
def handsign(rows, w=300, h=150, bg='#c8a878', fg='#2a2030', strike=None, extra=None):
    """painted by hand on a piece of board; strike = (x0, y0, x1, y1) crossed out in red, extra = (text, x, y, size) in chalk"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    r = random.Random(len(rows[0]))
    for i in range(50):
        y = r.uniform(0, h)
        d.line([(0, y), (w, y + r.uniform(-3, 3))], fill=art2d.INK if i % 9 == 0 else tuple(int(v * 255 * r.uniform(.9, 1.06)) for v in post.rgbf(bg)), width=1 if i % 9 == 0 else 2)
    n = len(rows)
    for i, t in enumerate(rows):
        f = art2d.fit(d, t, 'PermanentMarker-Regular.ttf', w * .90, h / n * .86)
        d.text((w / 2, h * (i + .5) / n), t, font=f, fill=fg, anchor='mm')
    if strike:
        for k in (0, 7):
            d.line([(strike[0], strike[1] + k), (strike[2], strike[3] - k)], fill='#e03a30', width=8)
    if extra:
        d.text(extra[1:3], extra[0], font=art2d.font('PermanentMarker-Regular.ttf', extra[3]), fill='#e03a30', anchor='mm')
    return im


def parapet(K):
    g = G('parapet')
    m = brick('#74525e', '#5c4252', mortar='#8a7c8e', grime=.9)
    cope = stone('#a49aae', blocks=(1.1, .4))
    a, b = X(-114), X(628)
    g.box(a, b, 0, .34, -.1, 1.09, m)
    g.box(a, b, -.07, .42, 1.09, 1.17, cope)
    g.box(a, b, -.035, .01, -.01, .20, tar('#2e2c46'))                                    # felt turned up at the wall
    g.box(a, b, -.05, .01, .20, .225, metal('#8a90a4', .4, .3, .5))
    for u in (-60, 134, 268, 416, 508, 604):
        g.box(X(u) - .20, X(u) + .20, -.09, .01, 0, 1.09, m)
        g.box(X(u) - .24, X(u) + .24, -.13, .46, 1.09, 1.20, cope)
    for u in (290, 566):                                                                   # drain holes with their stains
        g.box(X(u) - .1, X(u) + .1, -.055, -.03, .02, .15, flat('#14121f'))
    g.build()
    f = Face(-110, 628, 183, name='bills')
    f.picture(art2d.stain(0), 290, 203, .5, .8, out=.012)
    f.picture(art2d.stain(3), 152, 200, 1.1, .8, out=.012)
    f.picture(scratch(), 342, 191.6, 1.16, .36, .03, out=.012, rough=.9)
    f.picture(art2d.graffiti('HI MOM', 'tag', ('#e8b04a', '#e8b04a', '#1c1420'), 3), 495, 200, .82, .32, .06, out=.012, fade=.3)


def hut(K):
    """head of the house stairs, x 26..116, front foot at line 240"""
    d = D(240)
    top = SY(2.5, d)
    f = Face(26, 116, top, brick('#84545a', '#6a424e', mortar='#94869a', grime=.9), d=d, trim=stone('#a89cae'), name='hut')
    f.door(62, w=.98, h=2.1, style='steel', color='#2f6f86', frame='#c8c0c8', transom=0, lit=False)
    f.hole(88, 106, top + 17, top + 33)
    x0, x1, z0, z1 = X(88), X(106), f.z(top + 33), f.z(top + 17)
    f.g.quad(x0, x1, z0, z1, d + .22, emit('#ffb860', 1.5, 1.3))                             # wired glass, the stair light is on
    for i in range(1, 5):
        f.g.box(x0 + (x1 - x0) * i / 5 - .006, x0 + (x1 - x0) * i / 5 + .006, d + .1, d + .11, z0, z1, iron())
        f.g.box(x0, x1, d + .1, d + .11, z0 + (z1 - z0) * i / 5 - .006, z0 + (z1 - z0) * i / 5 + .006, iron())
    f.g.tube([(x0, d + .19, z0 + .12), (x1, d + .19, z0 + .42)], .025, flat('#3a2430'), 6)
    f.g.box(x0 - .05, x1 + .05, d - .06, d + .02, z0 - .07, z0, stone('#a89cae'))
    f.coping(h=.12)
    f.roof(2.9, drop=.18, mat=tar('#3c3a58'))
    f.lamp(62, top + 3.5, 'bulkhead', '#ffc070', 120)
    f.conduit([(62, top + 3), (74, top + 3), (74, top + 12), (112, top + 12), (112, 238)], .014)
    f.meter(111, 1.25, .26, .34)
    f.picture(handsign(('ROOF', 'CLOSED', 'IS OURS'), 260, 220, '#e8e0d0', '#2a3a5a', (20, 113, 242, 103)), 62, 204, .62, .50, .03, out=.075)
    for i, (u, y, w, h, r_, p) in enumerate(((54, 219, .20, .20, .2, art2d.sleeve(3)), (67, 223, .30, .13, -.12, art2d.label('1620 AM', '#ffcf4a', '#c8302e')), (66, 231, .24, .12, .1, art2d.label('STATIC', '#1c1420', '#f07ab0')), (52, 230, .16, .16, -.3, art2d.sleeve(8)), (70, 217, .14, .14, .3, art2d.sleeve(5)))):
        f.picture(p, u, y, w, h, r_, out=.075 + i * .002)
    f.picture(art2d.poster('gig'), 35.5, 203, .40, .56, .03, fade=.2)
    f.picture(art2d.stain(3), 98, top + 50, .8, 1.1)
    f.done()
    # a coil of garden hose, a broom, the switch for the bulbs
    g = G('hut things')
    x, z = X(97), f.z(218)
    for k in range(4):
        g.ring(x, 0, z, .15 + k * .026, .172 + k * .026, d - .05 - k * .012, d - .02, paint('#4a9a62', .4), 22)
    g.box(x - .04, x + .04, d - .12, d, z + .12, z + .17, iron())
    g.tube([(x - .2, d - .06, z), (x - .22, d - .08, .06), (x - .05, d - .16, .02), (x + .5, d - .22, .02)], .018, paint('#4a9a62', .4), 6)
    g.tube([(X(42) - .05, d - .22, .30), (X(42) + .07, d - .02, 1.62)], .016, wood('#b08a58'), 6)
    g.prism([(d - .28, 0), (d - .16, 0), (d - .19, .32), (d - .25, .32)][::-1], X(42) - .20, X(42) + .06, cloth('#c8a050'))
    # up on the hut
    zt, dt = 2.5 - .18, d + 1.2
    for u, h, bend in ((36, 1.7, 0), (50, 1.15, .5)):
        aerial(g, u, SY(zt, dt), dt, h, bend)
    roofvent(g, 92, SY(zt, dt), dt, 'turbine')
    g.box(X(70), X(82), dt, dt + .4, zt, zt + .28, wood('#8a6a4a'))                          # a box nobody has carried down since May
    g.tube([(X(112), d + .3, zt - .5), (X(112), d + .3, Z(99, d + .3))], .022, wood('#8a7050'), 6)   # broomstick that holds the bulbs
    g.build()
    K.glow(62, top + 6, 30, '#ffc070', .18, rim=.3)
    # moths
    gs = []
    for i in range(3):
        with grab() as o:
            q = G('moth noink flat')
            for sd in (-1, 1):
                q.poly([(0, 0, 0), (sd * .035, 0, .028), (sd * .03, 0, -.018)], emit('#fff0d0', 1.6, 1.3))
            q.build()
        gs += [(o[0], i)]
    zl = f.z(top + 5)

    def fly(i):
        for ob, k in gs:
            a = 2 * math.pi * (i / 8 + k / 3) * (1 if k != 1 else -1)
            ob.location = (X(62) + (.26 + .07 * k) * math.cos(a), d - .3, zl - .02 + .15 * math.sin(a * (2 if k == 1 else 1) + k))
            ob.scale = (.35 + .65 * ((i + k) % 2), 1, 1)
    K.anim('moths', (46, 78, top - 6, top + 17), 8, 9, fly, wait=[0, 3])


def bulbs_(K):
    """the string of bulbs from the broomstick to the mast"""
    a, b = (X(112), D(240) + .3, Z(100, D(240) + .3)), (X(472), -1.1, Z(82, -1.1))
    g = G('string noink')
    n, sag = 14, .82
    at = lambda t: tuple(a[i] + (b[i] - a[i]) * t - (sag * 4 * t * (1 - t) if i == 2 else 0) for i in range(3))
    g.tube([at(i / 40) for i in range(41)], .011, flat('#15132a'), 5)
    cols = ('#ffc878', '#ffd8a0', '#ffb860')
    for i in range(n):
        p = at((i + .7) / (n + .4))
        g.lathe([(.022, 0), (.022, -.08)], *p, flat('#15132a'), 8)
        if i == 9:
            g.ball(p[0], p[1], p[2] - .12, .055, flat('#5a5470', .2, .6), 10, rz=.068)       # this one has been dead since the wedding
            continue
        with grab() as o:
            q = G('bulb noink flat')
            q.ball(p[0], p[1], p[2] - .12, .058, emit(cols[i % 3], 6, 2.9), 10, rz=.07)
            q.build()
            sp.halo(p[0], p[2] - .12, .42, '#ffb060', .34, p[1] - .08)
            if i % 2 == 0:
                geo.light('POINT', (p[0], p[1] - .3, p[2] - .3), 60, '#ffb868', .12).visible_glossy = False
        if i == 4:
            K.flicker('loose', (U(p[0]) - 13, U(p[0]) + 13, SY(p[2], p[1]) - 10, SY(p[2], p[1]) + 16), o[:-1] if len(o) > 2 else o, 'buzz', every=[5, 13])
    g.build()
    K.glow(300, 116, 70, '#ffc080', .08)


# ---------------------------------------------------------------------------------------------- Rosie's garden, x 138..290
def garden(K):
    r = random.Random(21)
    g = G('buckets')
    paints = ('#d8483a', '#3a7ab0', '#e8c04a', '#e8e0d0', '#4a9a7a', '#d87aa0')
    tops = []
    for i, (u, h) in enumerate(((146, 1.05), (165, 1.35), (184, .95), (243, 1.3), (262, 1.0), (281, .7))):
        x, d = X(u), D(220 + (i * 3) % 4)
        g.lathe([(.14, 0), (.165, .34), (.172, .34), (.172, .36), (.15, .36), (.15, .32), (0, .32)], x, d, 0, metal('#a8acc0', .4, .2, .5), 18)
        g.lathe([(.158, .20), (.170, .34)], x, d, 0, paint(paints[i], .4, .2, .3), 18)
        for k in range(5):                                                                 # drips of the last wall it painted
            a_ = -math.pi * (k + .5) / 5
            g.box(x + .158 * math.cos(a_) - .012, x + .158 * math.cos(a_) + .012, d + .162 * math.sin(a_) - .01, d + .162 * math.sin(a_), .20 - .09 * r.random(), .22, paint(paints[i], .4, .2, .3))
        for sd in (-.09, .08):
            g.tube([(x + sd, d, .3), (x + sd * .4, d + .03, h)], .010, wood('#c8a868'), 5)
        tops.append((x, d, h))
    g.build()
    g = G('tomatoes noink')
    for i, (x, d, h) in enumerate(tops):
        for k in range(4):
            g.leaves(x, d, .34 + (h - .36) * k / 4, .20 - .025 * k, (h - .3) / 3.2, leaf('#2f6a48', '#6aa85a'), 26, .085)
        for k in range(5 if i != 5 else 1):
            g.ball(x + r.uniform(-.17, .17), d - r.uniform(.10, .2), r.uniform(.42, h - .18), .040, paint(r.choice(['#e0402e', '#e0402e', '#e88a3a']), .25, 0, .1), 9)
    g.build()
    # the scarecrow: lampshade, headphones, station shirt
    x, d = X(214), D(221)
    g = G('scarecrow')
    pole = wood('#a88458')
    g.box(x - .02, x + .02, d + .02, d + .06, 0, 1.55, pole)
    g.box(x - .52, x + .52, d + .0, d + .035, 1.22, 1.26, pole)
    g.box(x - .22, x + .22, d - .15, d + .2, 0, .20, wood('#7a5a40'))
    shirt = cloth('#d8623a')
    g.slab([(x - .50, 1.31), (x - .52, 1.08), (x - .24, 1.08), (x - .22, .58), (x + .23, .55), (x + .24, 1.08), (x + .52, 1.06), (x + .50, 1.31), (x + .12, 1.35), (x - .12, 1.35)][::-1], d - .05, d + .08, shirt)
    for sd in (-1, 1):
        g.lathe([(.04, 0), (.05, .1), (0, .16)], x + sd * .56, d, 1.16, cloth('#e8dcc0'), 8)          # gardening gloves
    g.lathe([(.07, 1.36), (.10, 1.42), (.105, 1.52), (.07, 1.60)], x, d, 0, cloth('#d8c09a'), 14)
    g.lathe([(.20, 1.55), (.115, 1.76), (.10, 1.76)], x, d, 0, cloth('#e8c878'), 16)
    for q in (-.035, .035):
        g.ball(x + q, d - .10, 1.50, .015, flat('#1c1420'), 6)
    g.tube([(x - .035, d - .105, 1.445), (x, d - .108, 1.43), (x + .04, d - .105, 1.448)], .006, flat('#1c1420'), 4)
    g.tube([(x + .125 * math.cos(a_ / 10 * math.pi), d - .02, 1.50 + .17 * math.sin(a_ / 10 * math.pi)) for a_ in range(11)], .018, paint('#2f9ab0', .4), 6)
    for sd in (-1, 1):
        g.ball(x + sd * .135, d - .04, 1.485, .062, paint('#2f9ab0', .4), 12)
    g.tube([(x + .125, d - .03, 1.44), (x + .2, d - .08, 1.1), (x + .1, d - .08, .7), (x + .26, d - .1, .2)], .006, flat('#1c1828'), 4)
    g.build()
    card(art2d.label('STATIC', '#d8623a', '#fff0d0', 'Bungee-Regular.ttf', border=False), x, .98, .40, .16, d - .056, name='card sharp')
    g = G('stake')
    u = 172
    g.box(X(u) - .015, X(u) + .015, D(226), D(226) + .02, 0, .32, pole)
    g.build()
    card(handsign(('NOT FOR', 'PIGEONS'), 260, 130), X(u), .42, .66, .32, D(226) - .012, name='card sharp')
    # broken records against birds
    line = G('line noink')
    p0, p1 = (tops[3][0], tops[3][1], tops[3][2]), (tops[4][0], tops[4][1], 1.24)
    line.tube([(X(262), tops[4][1] + .02, .3), (X(262), tops[4][1] + .02, 1.26)], .010, wood('#c8a868'), 5)
    line.wire((x + .5, d, 1.24), p0, .05, .005)
    line.wire(p0, p1, .05, .005)
    line.build()
    for i, (xx, dd, z, c) in enumerate((((x + .5 + p0[0]) / 2 - .06, d, 1.20, '#e8b04a'), ((p0[0] + p1[0]) / 2, p0[1], 1.21, '#d84a5a'), (X(155), tops[0][1] - .12, 1.13, '#58b0c0'))):
        with grab() as o:
            q = G('record noink')
            q.tube([(xx, dd, z), (xx, dd, z - .12)], .004, flat('#c8c0d0'), 4)
            q.lathe([(0, -.006), (.13, -.006), (.13, .006)], xx, dd, z - .25, metal('#2a2838', .22, 0., .2, .4), 22, 'y')
            q.lathe([(0, -.012), (.045, -.012), (.045, 0)], xx, dd, z - .25, paint(c, .5), 14, 'y')
            q.poly([(xx + .02, dd - .013, z - .13), (xx + .15, dd - .013, z - .10), (xx + .15, dd - .013, z - .20)], flat('#4a3a48')) if i == 9 else None
            q.build()
        K.sprite(f'record{i}', 'sway', U(xx), SY(z, dd), o, amp=[9, 7, 8][i], speed=[1.1, .8, .95][i])


# ---------------------------------------------------------------------------------------------- the chairs, x 306..380
def lawnchair(g, x, d, ang, c, c2='#e8e4dc'):
    n0, t = len(g.v), metal('#d0d4e4', .25, .05, .2)
    w = .29
    for sd in (-1, 1):
        s_ = sd * w
        g.tube([(x + s_, d - .02, 0), (x + s_, d + .10, .42), (x + s_, d + .46, .37), (x + s_, d + .66, .98)], .016, t, 7)
        g.tube([(x + s_, d + .56, 0), (x + s_, d + .30, .40), (x + s_, d + .06, .60), (x + s_, d + .54, .62)], .016, t, 7)
        g.box(x + s_ - .025, x + s_ + .025, d + .06, d + .46, .615, .64, wood('#c89a60'))
    g.tube([(x - w, d - .02, 0.02), (x + w, d - .02, .02)], .014, t, 6)
    g.tube([(x - w, d + .66, .98), (x + w, d + .66, .98)], .016, t, 6)
    A, B = cloth(c), cloth(c2)
    P_ = lambda q: (d + .10 + .36 * q, .43 - .05 * q) if q <= 1 else (d + .46 + .20 * (q - 1), .38 + .60 * (q - 1))
    for i in range(5):                                                                     # straps across
        for a, b, m in ((i * .2 + .02, i * .2 + .17, A if i % 2 else B), (1.06 + i * .19, 1.06 + i * .19 + .15, B if i % 2 else A)):
            p, q = P_(a), P_(b)
            g.poly([(x - w, p[0], p[1]), (x + w, p[0], p[1]), (x + w, q[0], q[1]), (x - w, q[0], q[1])], m)
    for i in range(4):                                                                     # and straps along, woven through
        u = x - w + .07 + i * .135
        for j in range(5):
            if (i + j) % 2:
                continue
            for a, b in ((j * .2 - .01, j * .2 + .2), (1.03 + j * .19, 1.03 + j * .19 + .19)):
                p, q = P_(max(0, a)), P_(b)
                g.poly([(u, p[0] - .008, p[1] + .006), (u + .09, p[0] - .008, p[1] + .006), (u + .09, q[0] - .008, q[1] + .006), (u, q[0] - .008, q[1] + .006)], A if i % 2 else B)
    g.turn(ang, x, d + .3, n0)


def chairs(K):
    g = G('chairs')
    lawnchair(g, X(319), D(221), .42, '#2f9a9a')
    lawnchair(g, X(365), D(221), -.42, '#e0803a')
    g.build()
    g = G('between')
    x, d = X(342), D(222)
    wd = wood('#9a7450')
    for z in (.02, .15):
        g.box(x - .25, x + .25, d, d + .02, z, z + .11, wd)
    for sd in (-1, 1):
        g.box(x + sd * .25 - .02, x + sd * .25 + .02, d - .005, d + .4, 0, .28, wd)
    g.box(x - .23, x + .23, d + .02, d + .4, 0, .27, flat('#241c2c'))
    g.box(x - .28, x + .28, d - .01, d + .42, .28, .305, wd)
    g.box(x - .22, x + .22, d + .02, d + .34, .306, .314, paint('#e8c04a', .5))             # a record sleeve makes a good tray
    can = X(338)
    g.lathe([(.082, 0), (.082, .20), (.074, .20), (.074, .17), (0, .17)], can, d + .16, .315, metal('#c0c4d0', .3, .1, .2), 20)
    g.lathe([(.084, .035), (.084, .165)], can, d + .16, .315, paint('#c83028', .4, .1, .2), 20)
    g.lathe([(.086, .075), (.086, .125)], can, d + .16, .315, paint('#f4e8cc', .5, 0, .1), 20)
    for i in range(7):
        g.tube([(can + .014 * (i - 3), d + .15 + .01 * (i % 3), .47), (can + .022 * (i - 3), d + .13, .545 + .012 * (i % 3))], .009, paint('#f4ece0' if i % 2 else '#d89a50', .8), 5)
    for q, c in ((346.5, '#ff8a9a'), (351, '#ffe08a')):                                      # two bottles of pop, one straw each
        g.lathe([(.034, 0), (.034, .13), (.013, .20), (.013, .245)], X(q), d + .12 + (q - 347) * .02, .314, paint('#4ab098', .15, 0, 0), 12)
        g.tube([(X(q), d + .12, .5), (X(q) + .035, d + .12, .64)], .006, flat(c), 4)
    g.build()
    # tartan blanket over the arm of the orange chair
    g = G('blanket')
    bl = cloth('#b8343a', '#2a3a6a', .06)
    x, d = X(376), D(220)
    g.sheet(lambda u, v: (x - .13 + .30 * u + .02 * math.sin(v * 9), d + .10 - .10 * math.sin(math.pi * min(1, v * 1.3)) - .03 * math.cos(u * 14), .64 - .52 * v + .02 * math.sin(u * 9)), 12, 12, bl)
    g.build()
    geo.light('AREA', (X(342), -3.4, 3.6), 60, '#ffc890', 2.4, (math.radians(35), 0, 0), 1.4).visible_glossy = False
    geo.light('AREA', (X(210), -3.4, 3.2), 60, '#ffc488', 3.6, (math.radians(40), 0, 0), 1.2).visible_glossy = False


# ---------------------------------------------------------------------------------------------- the station, x 398..500
def station(K):
    g = G('transmitter')
    x, d = X(426), D(222)
    wd = wood('#a8845a')
    for z in (.02, .19, .36):
        g.box(x - .44, x + .44, d, d + .022, z, z + .13, wd)
    for q in (-.44, 0, .42):
        g.box(x + q, x + q + .03, d - .01, d + .5, 0, .50, wd)
    g.box(x - .42, x + .42, d + .03, d + .5, 0, .48, flat('#1c1626'))
    g.box(x - .47, x + .47, d - .02, d + .54, .50, .53, wd)
    zc = .53
    case = paint('#4f6a68', .45, .3, .4)
    g.box(x - .40, x + .40, d + .06, d + .46, zc, zc + .40, case, front=paint('#7e8f92', .4, .2, .3))
    for q in (-.36, .36):
        g.tube([(x + q, d + .05, zc + .06), (x + q, d, zc + .06), (x + q, d, zc + .34), (x + q, d + .05, zc + .34)], .012, chrome(), 6)
    for i, q in enumerate((.06, .16, .26)):
        g.lathe([(.032, 0), (.028, .03), (0, .03)], x + q, d + .055, zc + .10, flat('#1c1828', .3), 12, 'y')
        g.box(x + q - .004, x + q + .004, d + .02, d + .03, zc + .10, zc + .128, flat('#f0e8d8'))
    for i in range(4):
        g.ball(x + .06 + i * .07, d + .055, zc + .21, .010, emit(('#60ff90', '#60ff90', '#ffb040', '#ff4a3a')[i], 5, 2.6), 6)
    # meter: warm glass, needle in the middle of the picture idea "somebody is listening"
    mx, mz = x - .20, zc + .20
    g.box(mx - .14, mx + .14, d + .045, d + .06, mz - .115, mz + .115, flat('#1c1828', .4))
    g.quad(mx - .125, mx + .125, mz - .10, mz + .10, d + .042, emit('#ffe0a0', 1.5, 1.35))
    for i in range(9):
        a_ = math.radians(145 - i * 13.5)
        g.tube([(mx + .125 * math.cos(a_), d + .040, mz - .085 + .145 * math.sin(a_)), (mx + .105 * math.cos(a_), d + .040, mz - .085 + .12 * math.sin(a_))], .004, flat('#c8302e' if i > 6 else '#2a2030'), 4)
    g.box(x - .30, x - .24, d - .005, d + .06, zc + .035, zc + .065, brass())
    # valves on the top deck behind a wire guard
    for i, q in enumerate((-.24, -.06, .12)):
        g.lathe([(.05, 0), (.05, .04)], x + q, d + .22, zc + .40, flat('#1c1828'), 12)
    for q in (-.36, -.18, 0, .20):
        g.tube([(x + q, d + .10, zc + .40), (x + q, d + .10, zc + .68), (x + q, d + .34, zc + .68), (x + q, d + .34, zc + .40)], .006, galv(), 4)
    g.box(x + .20, x + .38, d + .14, d + .36, zc + .40, zc + .58, paint('#2e3448', .5, .2, .3))     # transformer
    g.build()
    for i, q in enumerate((-.24, -.06, .12)):
        with grab() as o:
            v = G('valve noink flat')
            v.lathe([(.040, .04), (.046, .10), (.040, .19), (.012, .23), (0, .235)], x + q, d + .22, zc + .40, emit('#ff8a2e', 3.2, 2.0), 12)
            v.box(x + q - .010, x + q + .010, d + .165, d + .17, zc + .47, zc + .56, emit('#ffe0a0', 7, 3.2))
            v.build()
            sp.halo(x + q, zc + .54, .24, '#ff7a28', .45, d + .12)
            if i == 1:
                geo.light('POINT', (x + q, d - .15, zc + .62), 13, '#ff8a3a', .1)
        if i == 0:
            K.flicker('valve', (U(x + q) - 9, U(x + q) + 9, 180, 205), o, 'buzz', every=[4, 11])
    needles = []
    for i in range(6):
        a_ = math.radians((104, 92, 84, 96, 70, 88)[i])
        with grab() as o:
            q = G('needle noink')
            q.tube([(mx, d + .036, mz - .085), (mx + .135 * math.cos(a_), d + .036, mz - .085 + .135 * math.sin(a_))], .006, flat('#a81e28'), 4)
            q.build()
        needles += o

    def pose(i):
        for k, ob in enumerate(needles):
            ob.hide_render = k != max(0, i)
    K.anim('needle', (U(mx) - 5, U(mx) + 5, SY(mz, d) - 4, SY(mz, d) + 4), 6, 7, pose, mode='pingpong', wait=[.3, 2.])
    card(handsign(('ON AIR',), 200, 60, '#f0e8d0', '#c8302e'), x + .21, zc + .32, .36, .125, d + .04, name='card sharp')
    K.glow(U(x - .06), 192, 24, '#ff8a3a', .20, rim=.4)
    # reel of cable, a stool to tune it from
    g = G('cable')
    cx, cd = X(400), D(223)
    for q in (-.10, .10):
        g.lathe([(0, -.012), (.17, -.012), (.17, .012), (0, .012)], cx, cd + q, .17, wood('#b08a58'), 20, 'y')
    g.lathe([(.12, -.09), (.12, .09)], cx, cd, .17, flat('#17152a', .5), 18, 'y')
    # the cable to the shop, taped down
    ink_ = flat('#181630', .5)
    pts = [(414, 224), (404, 232), (372, 240), (330, 243), (280, 249), (236, 262), (196, 290), (170, 322), (150, 340), (134, 347)]
    way = []
    for i in range(len(pts) - 1):
        for q in range(6):
            t = q / 6
            way.append((X(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t), D(pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t) + .05 * math.sin(i * 2 + t * 5), .014))
    g.tube(way + [(X(126), D(350), -.2)], .016, ink_, 5)
    for i in (9, 19, 29, 40, 47):
        p = way[i]
        g.rbox(p[0], p[1], .002, .12, .36, .030, .3 * (i % 3 - 1), cloth('#8a8898'))
    g.build()


def mast(K):
    x, d = X(476), D(223)
    g = G('mast noink')
    I, h = metal('#b4553c', .5, .35, .4, .4), 7.75
    leg = lambda k, z: (x + (.20 - .13 * z / h) * (-1, 1, 0)[k], d + (.0, .0, .30)[k] * (1 - .6 * z / h), z)
    for k in range(3):
        g.tube([leg(k, 0), leg(k, h)], .022, I, 6)
    n = 19
    for i in range(n):
        z0, z1 = h * i / n, h * (i + 1) / n
        a, b = (0, 1) if i % 2 else (1, 0)
        g.tube([leg(a, z0), leg(b, z1)], .012, I, 4)
        g.tube([leg(0, z1), leg(1, z1)], .011, I, 4)
        g.tube([leg(2, z0), leg(a, z1)], .009, I, 4)
    g.box(x - .34, x + .34, d - .12, d + .42, 0, .10, concrete('#8a879a'))
    g.tube([(x, d, h), (x, d, h + .35)], .014, I, 5)
    zz = lambda y: Z(y, d)
    # what an aerial can be made of when there is no money: coat hangers, a hub cap, a bicycle wheel
    alu, cu = metal('#c8ccdc', .3, .1, .2), copper()
    boom = zz(66)
    g.tube([(x - 1.15, d - .04, boom), (x + 1.0, d - .04, boom + .05)], .018, wood('#b08a58'), 6)
    for i, q in enumerate((-1.05, -.68, -.30)):                                               # coat hangers
        z = boom - .05
        g.tube([(x + q, d - .06, z + .12), (x + q + .02, d - .06, z + .02), (x + q - .17, d - .06, z - .13), (x + q + .19, d - .06, z - .13), (x + q + .02, d - .06, z + .02)], .013, alu, 4)
    z = zz(106)
    g.tube([(x, d - .04, z), (x + .62, d - .1, z + .04)], .016, wood('#b08a58'), 6)
    g.lathe([(.0, -.03), (.12, -.02), (.19, .0), (.20, .02)], x + .62, d - .12, z + .04, chrome(), 20, 'y')   # hub cap for a dish
    g.tube([(x + .62, d - .12, z + .04), (x + .62, d - .32, z + .04)], .008, alu, 4)
    for i in range(6):
        a_ = i * math.pi / 3 + .3
        g.ball(x + .62 + .125 * math.cos(a_), d - .15, z + .04 + .125 * math.sin(a_), .026, flat('#1c1a34'), 6)
    for y0_, y1_, n_ in ((120, 138, 7), (44, 54, 4)):                                       # copper wire wound round the mast
        g.tube([(x + .23 * math.cos(a_ * .7), d + .08 - .20 * math.sin(a_ * .7), zz(y1_) + (zz(y0_) - zz(y1_)) * a_ / (n_ * 9)) for a_ in range(n_ * 9)], .010, cu, 4)
    g.tube([(x - .1, d - .05, zz(138)), (x - .3, d - .1, zz(170)), (X(438), D(220) + .3, 1.1)], .010, flat('#17152a'), 5)
    g.box(x - .13, x + .13, d - .14, d - .02, zz(178), zz(160), paint('#6a7490', .5, .3, .5))         # junction box
    g.build()
    for i, (a, b) in enumerate((((x, d, zz(40)), (X(398), .2, 1.2)), ((x, d, zz(40)), (X(556), .2, 1.2)), ((x, d, zz(90)), (X(520), .2, 1.2)))):
        w = G('guy noink')
        w.wire(a, b, .05, .007)
        w.build()
    with grab() as o:                                                                          # the wheel still turns in the wind
        q = G('bikewheel noink')
        wx, wz, R_ = x + .92, boom + .05, .31
        q.tube([(wx + R_ * math.cos(i * math.pi / 14), d - .10, wz + R_ * math.sin(i * math.pi / 14)) for i in range(29)], .017, alu, 6, False)
        for i in range(12):
            a_ = i * math.pi / 6
            q.tube([(wx, d - .10, wz), (wx + R_ * math.cos(a_), d - .10, wz + R_ * math.sin(a_))], .005, alu, 4)
        q.box(wx + .12, wx + .2, d - .13, d - .11, wz - .02, wz + .05, paint('#ff7a3a', .4))
        q.lathe([(.03, -.03), (.03, .03)], wx, d - .10, wz, alu, 8, 'y')
        q.build()
    K.sprite('bikewheel', 'spin', U(wx), SY(wz, d - .10), o, speed=.22, squash=.951)
    with grab() as o:                                                                          # the station's flag
        q = G('flag noink')
        fz = zz(27)
        q.sheet(lambda u, v: (x + .06 + .72 * u, d - .05 - .06 * math.sin(u * 6), fz - .40 * v - .06 * u + .05 * math.sin(u * 5)), 14, 6, cloth('#e0703a'))
        q.build()
        card(art2d.label('1620', '#e0703a', '#fff0d0', 'Bungee-Regular.ttf', border=False), x + .43, fz - .235, .46, .20, d - .16, name='card noink')
    K.sprite('flag', 'sway', U(x) + 2, SY(fz, d), o, amp=5, speed=.7)
    sp.signal(g, x, d - .02, h + .40, .055, glow=.6, rad=.5, K=K, name='mastlamp', period=2.6, duty=.55)
    K.glow(476, SY(h + .4, d), 20, '#ff4a3a', .18, link='mastlamp')


# ---------------------------------------------------------------------------------------------- the west end, x 505..750
def west(K):
    d = D(223)
    g = G('coop')
    coop(g, 532, SY(0, d), d, 1.45)
    g.build()
    card(handsign(('NO TOMATOES', 'SINCE 1985'), 260, 90, '#d8c8a0'), X(532), .15, .86, .19, d - .03, name='card sharp')
    # the cat and the wheel
    g = G('cat')
    x = X(570)
    st.cat(g, 570, .16, 1.17, '#d8d2e0')
    g.build()
    with grab() as o:
        q = G('tail noink')
        q.tube([(x - .08, -.09, 1.20), (x - .10, -.12, 1.05), (x - .07, -.12, .88), (x - .12, -.12, .80)], .020, flat('#d8d2e0', .9), 6)
        q.build()
    K.sprite('tail', 'sway', U(x - .08), SY(1.2, -.09), o, amp=11, speed=.55)
    # chess on a crate: bottle caps against buttons, black to move since Sunday
    g = G('chess')
    x, d2 = X(588), D(236)
    wd = wood('#8a6a4a')
    for z in (.03, .20):
        g.box(x - .30, x + .30, d2, d2 + .02, z, z + .13, wd)
    g.box(x - .28, x + .28, d2 + .02, d2 + .6, 0, .37, flat('#1c1626'))
    for sd in (-1, 1):
        g.box(x + sd * .30 - .02, x + sd * .30 + .02, d2 - .01, d2 + .62, 0, .40, wd)
    g.box(x - .33, x + .33, d2 - .02, d2 + .64, .40, .42, wd)
    A, B = paint('#d8cdb8', .5), paint('#5a3a3a', .5)
    for i in range(6):
        for j in range(4):
            g.quadz(x - .27 + i * .09, x - .18 + i * .09, d2 + .02 + j * .145, d2 + .165 + j * .145, .423, A if (i + j) % 2 else B)
    for i, j, c in ((0, 0, '#e0b040'), (1, 2, '#e0b040'), (3, 1, '#e0b040'), (5, 0, '#c84a4a'), (4, 2, '#c84a4a'), (2, 3, '#c84a4a')):
        g.lathe([(.03, 0), (.03, .035), (0, .04)], x - .225 + i * .09, d2 + .09 + j * .145, .424, paint(c, .35), 10)
    for sd, c in ((-1, '#d8a83a'), (1, '#3a6aa8')):                                              # two crates to sit on
        st.crates(g, 588 + sd * 21, 238 + (sd > 0) * 2, 1, (c,))
    g.lathe([(.05, 0), (.05, .16), (.11, .16), (.02, .24)], X(556), D(219), 1.2 - 1.2, galv(), 12)
    # a tall vent with a tin hat that steams
    g.tube([(X(613), -.55, 0), (X(613), -.55, 1.15)], .07, galv(), 12)
    g.lathe([(.16, 1.22), (.02, 1.36), (0, 1.36)], X(613), -.55, 0, galv(), 14)
    for q in (-.06, .06):
        g.tube([(X(613) + q, -.6, 1.1), (X(613) + q, -.6, 1.26)], .008, galv(), 4)
    g.build()
    K.add_ambient('steam', 613, 180, w=8, h=10, rate=1.6)
    # the chimney stack of the next house closes the picture
    f = Face(628, 752, 158, brick('#7a4e54', '#62404c', mortar='#8a7c90', grime=1.), d=-.5, trim=stone('#a89cae'), name='firewall')
    f.coping(h=.13)
    f.roof(1.8, drop=.2, mat=tar('#3a3856'))
    f.picture(art2d.stain(2), 662, 188, 1.2, 1.5)
    f.picture(art2d.label('greyline  SURVEYED', '#e8e8ea', '#5a6470', border=False), 700, 180, .8, .3, .02)
    f.vent(676, 196)
    f.done()
    g = G('stack')
    y = SY(Z(158, -.5) - .2, .4)
    chimney(g, 652, y, .4, 1.2, 1.35, 3)
    aerial(g, 708, y, .4, 1.7)
    g.build()
    # wide screens see more roof at the left: a skylight that is awake, and the stack of number 40
    g = G('left')
    x, dd = X(-34), D(231)
    g.box(x - .8, x + .8, dd, dd + 1.2, 0, .22, concrete('#7a7890'))
    g.prism([(dd + .05, .22), (dd + 1.15, .22), (dd + 1.15, .75), (dd + .05, .30)][::-1], x - .72, x + .72, emit('#d88a4a', .8, .55))
    for i in range(6):
        g.tube([(x - .72 + .288 * i, dd + .03, .31), (x - .72 + .288 * i, dd + 1.13, .765)], .016, iron(), 5)
    chimney(g, -84, SY(0, -1.), -1., 1.1, 2.0, 2)
    g.build()


def far_life(K):
    """an evening flight, the last ferry"""
    y = 30.
    with grab() as o:
        g = G('plane noink flat')
        x, z = X(236), Z(26, y)
        for q, c, e_ in ((-.10, '#ff5040', 5), (.10, '#60ff90', 4), (0, '#ffffff', 7)):
            g.ball(x + q, y, z + (.03 if q == 0 else 0), .022, emit(c, e_, 2.6), 6)
        g.tube([(x - .1, y, z), (x + .1, y, z)], .008, flat('#1a1e48'), 4)
        g.build()
    K.sprite('plane', 'drift', 236, 26, o, to=[190, -20], period=70, mode='pass', wait=[20, 50])
    with grab() as o:
        g = G('ferry noink flat')
        x, z = X(498), Z(137, y)
        g.box(x - .26, x + .26, y, y + .1, z - .06, z + .02, flat('#141838'))
        g.box(x - .19, x + .17, y, y + .1, z + .02, z + .11, flat('#2a2e58'))
        for i in range(6):
            g.quad(x - .165 + i * .055, x - .135 + i * .055, z + .045, z + .085, y - .01, emit('#ffd890', 4, 2.4))
        g.ball(x, y, z + .20, .018, emit('#ffffff', 6, 3), 6)
        g.tube([(x, y, z + .1), (x, y, z + .2)], .007, flat('#141838'), 4)
        g.build()
    K.sprite('ferry', 'drift', 498, 137, o, to=[62, 1], period=90, bob=[.3, 3.2, .8])


def front(K):
    with grab() as o:
        g = G('fg pots')
        d = D(396)
        for i, (u, h) in enumerate(((584, 1.6), (612, 2.1), (638, 1.45))):
            g.lathe([(.25, 0), (.21, .3), (.19, h - .12), (.26, h - .1), (.26, h), (.17, h)], X(u), d, 0, paint('#8a4a44', .8, .2, .5), 18)
        g.build()
    K.front('pots', [(612, 396)], o, parallax=1.2, soft=1.2, dark=.55)
    with grab() as o:
        g = G('fg aerial')
        aerial(g, 236, SY(0, D(410)), D(410), 2.6, .2)
        g.build()
    K.front('aerial', [(236, 410)], o, parallax=1.25, soft=1.0, dark=.4)


@art2d.cached
def scratch88(w=170, h=130):
    """the same key, two years later: only the year"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, r = ImageDraw.Draw(im), random.Random(88)
    e = lambda x: [(x + 24, 60), (x + 6, 44), (x + 18, 24), (x + 38, 28), (x + 40, 46), (x + 24, 60), (x + 4, 82), (x + 14, 106), (x + 38, 104), (x + 44, 84), (x + 24, 60)]
    for c, wd, jit in (('#2a1c30', 12, 0), ('#fff0de', 8, 1.6), ('#ffffff', 5, 2.4), ('#ead6cc', 2, 5.)):
        for s_ in ([(20, 22), (14, 42)], e(40), e(104)):
            d.line([(x + r.uniform(-jit, jit) + (3 if not jit else 0), y + r.uniform(-jit, jit) + (4 if not jit else 0)) for x, y in s_], fill=c, width=wd, joint='curve')
    return im


def chair_bulb(K):
    """from the string, between the last bulb that burns and the one that has been dead since the wedding, down to the crate between the chairs"""
    a, b, sag = (X(112), D(240) + .3, Z(100, D(240) + .3)), (X(472), -1.1, Z(82, -1.1)), .82           # as in bulbs_()
    t = (341 - 112) / 360
    p = tuple(a[i] + (b[i] - a[i]) * t - (sag * 4 * t * (1 - t) if i == 2 else 0) for i in range(3))
    zb = Z(164, p[1])
    dk = flat('#15132a')
    g = G('long cord noink')
    g.tube([(p[0] + .012 * math.sin(k * .9), p[1], p[2] + (zb + .12 - p[2]) * k / 10) for k in range(11)], .013, dk, 6)
    g.tube([(p[0] - .05, p[1], p[2] - .01), (p[0], p[1] - .02, p[2] + .02), (p[0] + .05, p[1], p[2] - .01), (p[0], p[1], p[2] - .06)], .016, dk, 5)       # knotted, not screwed
    g.lathe([(.020, .17), (.034, .15), (.034, .05), (.026, .04)], p[0], p[1], zb, dk, 12)
    g.build()
    q = G('chair bulb noink flat')
    q.ball(p[0], p[1], zb, .074, emit('#ffd08a', 6, 2.7), 14, rz=.090)
    q.build()
    sp.halo(p[0], zb, .62, '#ffb060', .40, p[1] - .10)
    geo.light('POINT', (p[0], p[1] - .1, zb - .16), 34, '#ffb868', .10).visible_glossy = False
    f = Face(300, 384, 183, name='bills')
    f.picture(scratch88(), 342.5, 201.6, .44, .335, -.04, out=.012, rough=.9)
    K.glow(341, 166, 48, '#ffc078', .20, rim=.5)


def build(K):
    distance(K)
    tower(K)
    wheel(K)
    far_life(K)
    houses(K)
    deck(K)
    parapet(K)
    hut(K)
    bulbs_(K)
    garden(K)
    chairs(K)
    station(K)
    mast(K)
    west(K)
    front(K)
    if K.state == 'chair_bulb':
        with aside(75):
            chair_bulb(K)
