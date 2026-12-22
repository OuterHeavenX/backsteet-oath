"""Sunday morning in front of the Lucky Spoon: a paper tablecloth, a jar, and a stack of pancakes that is taller than Eli Mercer and has
begun to lean his way. Dot brings the next plate. What is still owed is crossed out, week by week, on the board at the left.
(The small painters at the top are shared with the other street photographs.)"""
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import bpy
from kit import art2d
from kit import life
from kit import shopfit as sf
from kit import street as st
from scn import photo, rig
from scn.all import *

MARK, BEB = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf'


def room_people_small():
    """The people who live in the room come from the sheets of the game: they stand behind glass, and a whole street of them drawn anew
    takes a quarter of an hour. Call it when the module is read; the function it returns ends it (first line of dress)."""
    from scn import sprites
    whole = sprites.sharp
    sprites.sharp = lambda cid, anim='idle', i=0: (*sprites.frame(cid, anim, i), 2)

    def end():
        sprites.sharp = whole
    return end


def new_day():
    """takes the sun of the room and the houses across the street away: the photograph brings its own hour"""
    for o in list(bpy.data.objects):
        if (o.type == 'LIGHT' and o.data.type == 'SUN') or 'sun screen' in o.name:
            bpy.data.objects.remove(o)


def wipe(x0, x1, y0, y1, kinds=('MESH',), words=('',), z=(-9., 99.)):
    """removes what stands with its middle between the columns x0, x1 (units) and the depths y0, y1 (metres)"""
    n = []
    for o in list(bpy.data.objects):
        if o.type in kinds and any(w in o.name for w in words):
            b = [o.matrix_world @ v.co for v in o.data.vertices] if o.type == 'MESH' and o.data.vertices else [o.matrix_world.translation]
            c = [sum(p[i] for p in b) / len(b) for i in range(3)]
            if x0 <= U(c[0]) <= x1 and y0 <= c[1] <= y1 and z[0] <= c[2] <= z[1]:
                n.append(o.name)
                bpy.data.objects.remove(o)
    return n


@art2d.cached
def hand(rows, bg='#f4efe4', fg='#2a2430', w=300, h=200, f=MARK, struck=(), sc='#c8302e', pad=14, rim=None, v=1):
    """lines in somebody's handwriting; struck = the rows that are crossed out"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if rim:
        d.rectangle((4, 4, w - 5, h - 5), outline=rim, width=5)
    q, r = (h - 2 * pad) / len(rows), random.Random(str(rows))
    for i, t in enumerate(rows):
        c = fg if isinstance(fg, str) else fg[i % len(fg)]
        ft = art2d.fit(d, t, f, w - 2 * pad, q * .92)
        x = w / 2
        d.text((x, pad + (i + .5) * q), t, font=ft, fill=c, anchor='mm')
        if i in struck:
            a = d.textlength(t, font=ft) / 2 + 6
            y = pad + (i + .5) * q
            d.line((x - a, y + r.uniform(-4, 6), x - a * .2, y + r.uniform(-4, 4), x + a, y + r.uniform(-6, 4)), fill=sc, width=max(4, int(q * .13)))
    return im


@art2d.cached
def steam_pic(seed=0, w=240, h=480, v=2):
    """a wisp of steam: a few soft ribbons that rise and thin out"""
    r = random.Random(seed)
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for k in range(3):
        x, ph, a = w * r.uniform(.38, .62), r.uniform(0, 6), r.uniform(14, 34)
        for i in range(120):
            t = i / 120
            u = x + a * (t + .25) * math.sin(ph + t * 7) + (k - 1) * 26 * t
            q = 10 + 20 * math.sin(math.pi * min(1, t * 1.05))
            d.ellipse((u - q, h * (.97 - .92 * t) - 8, u + q, h * (.97 - .92 * t) + 8), fill=int(104 * math.sin(math.pi * min(1, .02 + t * .98)) ** 1.5))
    im = im.filter(ImageFilter.GaussianBlur(13))
    out = Image.new('RGBA', (w, h), (255, 250, 240, 0))
    out.putalpha(im)
    return out


def steam(u, y, d, w=.5, h=1., seed=0, glow=.7, fade=.0, tint=None):
    """u = middle, y = screen line of the foot at depth d"""
    o = card(steam_pic(seed), X(u), Z(y, d) + h / 2, w, h, y=d, glow=glow, fade=fade, tint=tint, name='steam noink flat')
    o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------- pictures of this photograph
@art2d.cached
def banner_pic(v=3):
    """PANCAKES! by somebody who began with great confidence"""
    W, H = 1560, 250
    im = Image.new('RGBA', (W, H), '#f6eed8')
    d = ImageDraw.Draw(im)
    for x in (390, 392, 1170, 1172):
        d.line((x, 0, x, H), fill='#e4d8bc', width=2)
    x = 36
    size = ((228, 196), (222, 192), (226, 196), (212, 190), (206, 188), (170, 178), (92, 138), (64, 112), (34, 124))
    cols = ('#d0302c', '#2c62b0')
    for i, (t, (w, h)) in enumerate(zip('PANCAKES!', size)):
        f = art2d.font('PermanentMarker-Regular.ttf', 260)
        b = f.getbbox(t)
        q = Image.new('RGBA', (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0))
        ImageDraw.Draw(q).text((10 - b[0], 10 - b[1]), t, font=f, fill=cols[i % 2], stroke_width=7, stroke_fill=cols[i % 2])
        q = q.resize((w, h), Image.LANCZOS).rotate((-2, 1, -1, 2, -1, 0, 3, -5, 6)[i], Image.BICUBIC, expand=True)
        y = 28 + (0, 6, -2, 5, 3, 12, 10, 58, 46)[i]
        im.alpha_composite(q, (int(x), int(y)))
        x += w - 10 if i < 6 else w + 2
    for x, y, n in ((150, 226, 30), (700, 224, 22)):                 # paint that ran
        d.line((x, y - 30, x, y), fill=cols[0], width=7)
        d.ellipse((x - 5, y - 4, x + 5, y + 8), fill=cols[0])
    return im


@art2d.cached
def doodles(v=1):
    """what children did to the paper cloth while they waited"""
    im = Image.new('RGBA', (900, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    B, R_, G_ = '#3a6ac0', '#d04a40', '#3a9a5a'
    d.ellipse((30, 40, 80, 90), outline=R_, width=6)
    for k in range(8):
        a = k * math.pi / 4
        d.line((55 + 32 * math.cos(a), 65 + 32 * math.sin(a), 55 + 46 * math.cos(a), 65 + 46 * math.sin(a)), fill=R_, width=5)
    d.line((640, 30, 670, 100, 690, 40), fill=B, width=5)
    for k in range(4):
        d.ellipse((760, 88 - k * 16, 830, 102 - k * 16), outline=G_, width=5)
    d.text((845, 60), '?', font=art2d.font('PermanentMarker-Regular.ttf', 60), fill=G_, anchor='mm')
    return im


# ------------------------------------------------------------------------------------------------- the set
ROOM = 'oq_kettle'
PROPS = False
VIEW = (377.5, 545.5, 145., 250.)
LOOK = dict(exposure=.96, sat=1.14, contrast=1.14, lift='#141226', shadow_tint='#4a5aa0', light_tint='#ffe6b0', tint=.09, bloom=.35)
PRINT = dict(warm=.03, vignette=.13)


def pancakes(g, x, y, z, n, lean=0., r0=.27, r=None, th=.043):
    """a pile; returns the middle of its top"""
    r = r or random.Random(4)
    sides, tops = [flat(c, .7) for c in ('#f2cf86', '#eec272', '#f6d898')], [flat(c, .6) for c in ('#c67a30', '#b86a28', '#d08a3c')]
    for i in range(n):
        t = i / max(1, n - 1)
        ox = lean * t ** 1.6 + (.030 * math.sin(t * 11) if n > 9 else 0) + r.uniform(-.018, .018)
        R1, zz, oy = r0 * r.uniform(.93, 1.05), z + i * th, r.uniform(-.015, .015)
        g.lathe([(0, 0), (R1 * .93, .002), (R1, th * .35), (R1, th * .62), (R1 * .93, th * .9)], x + ox, y + oy, zz, sides[i % 3], 22)
        g.lathe([(R1 * .94, th * .88), (R1 * .80, th * 1.0), (0, th * 1.02)], x + ox, y + oy, zz, tops[(i * 7) % 3], 22)
    return x + ox, y + oy, z + n * th


def dress(K):
    READY()
    new_day()
    photo.clear(380, 546)                                                      # the guests of an evening behind the panes
    rig.sky('#7aa4e8', '#dfe4ee', '#8a7c74', 1.25)
    rig.sun((-1.15, 1.0, -.92), 9.5, '#ffe0a4', 1.2)
    photo.dim(X(300), X(620), .55)
    wipe(385, 560, -1.2, -.02, words=('sandwich', 'card sharp', 'board'), z=(0., 1.05))
    r = random.Random(12)
    da, db, zt = D(235), D(235) + .72, .75
    u0, u1 = 405, 503
    W = flat('#f7f2e6', .8)
    g = G('table')
    g.box(X(u0), X(u1), da, db, zt - .03, zt, W)
    # paper cloth: hangs in shallow folds, shorter where the dog has come through
    def drop(u):
        q = u0 + (u1 - u0) * u
        return .44 + .02 * math.sin(q * .9) - .16 * math.exp(-((q - 454) / 7) ** 2)
    g.sheet(lambda u, v: (X(u0 + (u1 - u0) * u), da - .012 - .035 * v * (1 + math.sin(u * 46)), zt - v * drop(u)), 90, 5, W)
    for u in (u0 + 4, u1 - 4):
        for d in (da + .06, db - .06):
            g.tube([(X(u), d, 0), (X(u), d, zt - .03)], .022, steel(), 8)
    g.build()
    card(doodles(), X(474), .50, 1.9, .26, y=da - .10, name='card noink flat')
    # ---- the stack
    g = G('pancakes')
    xs, ys = X(476), da + .34
    g.lathe([(0, 0), (.30, .01), (.34, .03), (.30, .025), (0, .02)], xs, ys, zt + .004, flat('#eef2f8', .25), 26)
    tx, ty, tz = pancakes(g, xs, ys, zt + .03, 35, -.27)
    g.build()
    g = G('butter')
    g.rbox(tx + .01, ty - .03, tz, .13, .12, .055, .3, flat('#ffe468', .35))
    SY_ = flat('#8a3c10', .12)
    for a, l in ((-.17, .34), (-.05, .55), (.06, .22), (.15, .42)):         # syrup finds its way down
        q = [(tx + a + (.27 * (1 - ((tz - k * l / 6 - zt) / (tz - zt)) ** 1.6)), ty - math.sqrt(max(.01, .285 ** 2 - a * a)) - .012, tz - .01 - k * l / 6) for k in range(7)]
        g.tube([(tx + a * .5, ty - .1, tz + .004), (q[0][0], q[0][1] + .03, tz + .002)] + q, [.02] * 8 + [.032], SY_, 8)
    g.build()
    # ---- other things on the table
    g = G('breakfast')
    PL = flat('#f0f4fa', .25)
    for u, d, n in ((449, .16, 3), (437, .40, 2), (494, .18, 1)):
        g.lathe([(0, 0), (.13, .008), (.17, .03), (.13, .02), (0, .014)], X(u), da + d, zt, PL, 20)
        if n:
            pancakes(g, X(u), da + d, zt + .02, n, 0, .125, r, .03)
    for u, d, c in ((460, .14, '#7a3410'), (488, .5, '#a04a18')):           # syrup
        g.lathe([(0, 0), (.055, .01), (.06, .16), (.03, .22), (.026, .27)], X(u), da + d, zt, flat(c, .15), 14)
        g.lathe([(.034, .26), (.034, .31), (0, .31)], X(u), da + d, zt, flat('#d0302c', .4), 12)
    for u, d, c in ((443, .5, '#4a90d0'), (466, .56, '#e8b030'), (500, .34, '#d04a40'), (412, .5, '#5aa060')):
        g.lathe([(.035, 0), (.05, .12), (.043, .12), (.03, .02)], X(u), da + d, zt, flat(c, .5), 14)
    g.build()
    sf.strike_jar(K, 420, z=zt, y=SY(0, da + .06), words='FULL|AGAIN', h=.52)
    card(hand(('FOR', 'MRS. MERCER'), '#d8b078', '#2a1c24', 420, 170), X(428), .50, 1.12, .44, y=da - .115, rot=.03, name='card sharp')
    # ---- the banner between the awning and a lamp hook
    db_ = -1.15
    za, zb = Z(168.5, db_), Z(150, db_)
    xa, xb = X(404), X(520)
    pic = picture(banner_pic(), .85, .10)
    o = card(banner_pic(), (xa + xb) / 2, (za + zb) / 2, xb - xa, zb - za, y=db_, glow=.12, rot=-.012, name='card sharp')
    g = G('ropes noink')
    for x, z, e in ((xa, zb, -1), (xa, za, -1), (xb, zb, 1), (xb, za, 1)):
        g.wire((x, db_, z), (x + e * 1.5, -.35, zb + .5), .05, .012)
    g.build()
    # ---- the people
    d = D(227.2)
    person('towna', X(407), d, 0, 'talk', 1, dress=2, glow=.16)
    person('townd', X(427), d + .1, 0, 'talk', 2, dress=3, glow=.16)
    person('eli', X(448), d - .02, 0, 'cheer', 0, glow=.32)
    person('dot', X(513), d, 0, 'offer', 0, flip=True, glow=.16)
    person('townb', X(535), d + .25, 0, 'talk', 0, flip=True, dress=2, glow=.16)
    g = G('next plate')
    pancakes(g, X(513 - 12), d - .03, Z(206.4, d) , 6, .02, .14, r, .036)
    g.build()
    dk = D(241)
    person('townc', X(522), dk, 0, 'carry', 0, flip=True, dress=4, glow=.16, k=.62)
    g = G('empty plate')
    g.lathe([(0, 0), (.14, .01), (.2, .05), (.14, .03), (0, .02)], X(520), dk - .03, 1.16, PL, 22)
    g.build()
    person('biscuit', X(455), D(237.5), 0, 'sit', 0, glow=.16)                     # he walks here every morning; he knows about Sundays
    # ---- what is still owed
    dd = D(240)
    sf_ = hand(('STILL OWED', '$1,940', '$1,212', '$655', '$80'), '#26302e', ('#ffd860', '#f0ece0'), 300, 380, struck=(1, 2, 3), sc='#f08a70', rim='#a87848')
    card(sf_, X(397), .56, .84, 1.12, y=dd, rot=.0, name='card sharp')
    g = G('easel')
    for s in (-1, 1):
        g.tube([(X(397) + s * .37, dd + .02, 0), (X(397) + s * .33, dd + .05, 1.2)], .03, wood('#8a5a34'), 6)
    g.build()
    # ---- in front, cut off by the edge: the syrup that has already gone
    g = G('front crate')
    st.crates(g, 537, 251, 1, ('#d8a83a',), fill='bottles')
    g.build()
    life.bird(K, 'pigeon', 437, 243, 'peck', d=D(243))
    life.bird(K, 'pigeon', 482, 246, 'look', -1, d=D(246))
    g = G('crumb')
    pancakes(g, X(444.5), D(244), 0, 1, 0, .10, r, .03)
    g.build()
    # ---- steam in the young sun
    for i, (u, y, dp, w, h, k) in enumerate(((488, 199, ys - .1, .5, 1.0, .2), (449, 211, da + .1, .30, .46, .1), (502, 202, d - .06, .34, .66, .0))):
        steam(u, y, dp, w, h, i, fade=k)


# only for the photograph itself, not when another card borrows the painters above
import sys
READY = room_people_small() if len(sys.argv) > 2 and sys.argv[1:3] == ['card', 'eli_pancakes'] else (lambda: None)
