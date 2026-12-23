"""The Big Top. From outside it was a patched tent; inside it is a whole evening.

PICTURE  A red ring under a cone of red and cream canvas. Every lane of the canvas runs to one point above the picture, every head looks at one point in the
         middle of it: whoever stands on the star stands where all lines of the room end. A hundred and twenty people, eight strings of bulbs, and in the east
         one gap through which one sees the night and the sea, so that nobody forgets that this is a tent on a beach.
LIGHT    Main picture (`house`): two bare work lamps on cables, warm and a little too honest: one sees patches, ropes, a thermos. Mood `show` (a script asks
         for it: room.vis.set_mood('show')): only the ring is light, from above, its edge exactly on the curb (gobo()); the seats are a dark sea of heads with
         gold edges; two faint cones cross over the star. string1..8 burn with lamp:bt_1a..8a in both, each on top of the one before.
SEATS    No two rows are alike, the city has brought its own chairs (kit/bigtop.py, tiers). West, from below: park benches, red stools from Dot's counter, plush
         from the ORPHEUM, fish crates, rattan from Number 9. East: deck chairs, gym benches, planks on oil drums, bollards, one church pew.
STORIES  S1 a boy looks through his binoculars the wrong way round (B, 84); S2 a Dog and a Saint have one bag of popcorn (B, 106); S3 a hat, and the man behind it
         with a hole in his program (E, 128); S4 NOT THE ELEPHANT'S: hay in the keyhole, peanut shells that lead to the seats; S5 the drums under an ironed cloth, and
         under its hem R. N. + F. S.; S6 a blue work shirt sewn into the canvas, the pencil still in its pocket; S7 a hole that nobody mends, with a real star in it;
         S8 the net on the line; S9 one star of the 44 is upside down; S10 a dark head in the front row asleep on its neighbor.
         Also: Mrs. Lind writes everything down for Odette; Eli and Mara have one coat; eleven notches in the pole; the red telephone says MOTHER."""
import math
import random

import bpy
from PIL import Image, ImageDraw, ImageFilter

from district.sea_line import HOURS, hour
from district.underline import light as tunnel_light
from kit import art2d
from kit import bigtop as bt
from kit import fair as fa
from kit import inside as ins
from kit import life as lf
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh, cached

DISTRICT = 'sea_line'
FOOT = 214.
LAYERS = []
PREVIEW = ['nico', 'tess', 'dogs_heavy', 'dogs_brawler', 'strands_brawler']
LOOK, META, LIGHTMAP = hour('bw_bigtop', 'house')
LOOK = dict(LOOK, contrast=1.15, exposure=1.15, sat=.96)

RYE, MARK, BEB, STEN = 'Rye-Regular.ttf', 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'StardosStencil-Bold.ttf'
STAR = (640., 281.)
RX, RY, POW = 318., 70.5, 3.0                                     # the ring: a rounded square lying on its side, back edge y 212, front y 352
GUEST = ('#ffe08a', '#ff6a4a', '#ff9a3c', '#ff5ac0', '#cfe6ff', '#9fe8d8', '#8ad8ff', '#ffe08a')
FEET = ((64, 88), (200, 78), (330, 66), (470, 74), (810, 74), (950, 66), (1080, 80), (1230, 72))

# ================================================================================================ states and moods
_DRUM = dict(drum_on=dict(region=(484, 556, 106, 166), requires='ah_drum_on'))


def _strings():
    out = {}
    for n in range(1, 9):
        u = FEET[n - 1][0]
        a, b = (max(-10, u - 74), 648 + 26 * n) if u < 640 else (632 - 26, min(1290, u + 74))
        out[f'string{n}'] = dict(region=(a, b, -28, 178), requires=f'lamp:bt_{n}a', **(dict(over=f'string{n - 1}') if n > 1 else {}))
    return out


STATES = dict(_strings(), **_DRUM)


def light(K):
    """work light: two bare bulbs and what they throw back"""
    tunnel_light(K, 1.0, .92, air='#7a5a58', low='#5a3a34', front='#ffe6c8')
    for u, y in ((500, 40), (780, 40)):
        d = -1.6
        geo.light('POINT', (X(u), d, Z(y, d) - .1), 620, '#ffd9a0', .10).visible_glossy = False
        q = geo.light('SPOT', (X(u), -3.2, 9.0), 3000, '#ffd9a0', .6, (math.radians(-14), 0, 0), spot=100)
        q.visible_glossy = False


    for u, to in ((130, 170), (1130, 1110)):                                      # the seats and the program: everything can be seen
        o = geo.light('AREA', (X(u), -9., 8.), 620, '#ffdcae', 7., size_y=3.)
        o.visible_glossy = False
        geo.aim(o, (X(to), 1.2, 2.0))


def show_light(K):
    """the ring from above and hardly anything else"""
    rig.sky('#33255c', '#2a1c4c', '#3a2030', .20)
    for i, (u, c) in enumerate(((260, '#5a3a98'), (1020, '#4a4aa0'))):
        o = geo.light('AREA', (X(u), -17., 13.), 1000, c, 16., size_y=5.)
        o.visible_glossy = False
        geo.aim(o, (X(u), -3., 1.4))
    s = geo.light('SUN', (X(640), -8, 40), 5.4, '#ffeec8', math.radians(.6))
    s.rotation_euler = (0, 0, 0)
    gobo()
    for u, p, c in ((640, 105, '#ffb070'), (560, 50, '#ff7a50'), (720, 50, '#ff7a50')):            # what the bright sawdust throws back at the curtain
        o = geo.light('AREA', (X(u), -2.6, .75), p, c, 2.4, size_y=.6)
        o.visible_glossy = False
        geo.aim(o, (X(u), .6, 2.2))


# somebody is in the ring, or over somebody's head: the same places without them. A script hides the strip (an_benny, an_tess, an_walter) and shows the patch
_EMPTY = dict(stool_empty=dict(region=(312, 356, 162, 224), requires='never'), desk_empty=dict(region=(760, 822, 96, 172), requires='never'),
              stand_empty=dict(region=(364, 434, 94, 170), requires='never'))
MOODS = dict(show=dict(requires='never', light=show_light, STATES=dict(_strings(), **_DRUM, **_EMPTY), **HOURS['bw_bigtop']['show']))


def is_show(K):
    return K.mood == 'show'


def lit(K, n):
    """string n burns: the states are cumulative, evening by evening"""
    return bool(K.state) and K.state.startswith('string') and int(K.state[6:]) >= n


# ================================================================================================ the ring
def ring_point(t, k=1.):
    """point of the curb at angle t, in screen units on the ground; k = 1 on its middle line"""
    c, s = math.cos(t), math.sin(t)
    e = 2. / POW
    return STAR[0] + (RX * k) * math.copysign(abs(c) ** e, c), 282. - (RY * k) * math.copysign(abs(s) ** e, s)


def gobo():
    """a board far above the tent with a hole of exactly the ring's shape: the edge of the light lies on the curb"""
    g, m = G('gobo'), flat('#000000')
    n = 120
    q = [ring_point(2 * math.pi * i / n, .985) for i in range(n)]
    p = [(X(u), D(y)) for u, y in q]
    cx, cy = X(STAR[0]), D(282.)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        far = lambda v: (cx + (v[0] - cx) * 5, cy + (v[1] - cy) * 9)
        g.poly([(*a, 30), (*b, 30), (*far(b), 30), (*far(a), 30)], m)
    for o in [g.build()]:
        o.visible_camera = o.visible_glossy = o.visible_diffuse = False


@cached
def sawdust(c='#d9a45c', c2='#a8743c', show=False, ring=True):
    """fine sawdust, raked in rings around the star; outside the ring trodden sand"""
    s = Sh('sawdust')
    p = s.xyz(s.pos())
    dx, dy = s.sub(p[0], X(STAR[0])), s.sub(p[1], D(STAR[1]))
    r = s.ma('SQRT', s.add(s.mul(dx, dx), s.mul(s.mul(dy, dy), 1.25)))
    big, mid, fine = s.noise(s.vec(s.mul(p[0], .30), s.mul(p[1], .16), 0.), 1., 4), s.noise(s.vec(s.mul(p[0], 2.4), s.mul(p[1], 1.0), 0.), 1., 4), s.noise(s.vec(s.mul(p[0], 34.), s.mul(p[1], 13.), 0.), 1., 3)
    col = s.mix(s.smooth(big, .30, .72), lin(c2), lin(c))
    col = s.times(col, s.mix(s.smooth(mid, .3, .7), (.93, .92, .91), (1.05, 1.05, 1.05)))
    col = s.times(col, s.mix(s.smooth(fine, .3, .7), (.93,) * 3, (1.06,) * 3))
    if not ring:                                                                  # under the sand lie the planks of the pier; where many feet have gone one sees their joints
        jx = s.smooth(s.absv(s.sub(s.fract(s.mul(p[0], 1.45)), .5)), .470, .492)
        row = s.floor(s.mul(p[0], 1.45))
        jy = s.smooth(s.absv(s.sub(s.fract(s.add(s.mul(p[1], .16), s.mul(row, .37))), .5)), .488, .496)
        bare = s.smooth(s.noise(s.vec(s.mul(p[0], .42), s.mul(p[1], .20), 3.), 1., 5), .46, .60)
        tone = s.fract(s.mul(s.ma('SINE', s.mul(row, 12.99)), 437.5))
        col = s.mix(s.mul(bare, .40), col, s.times(lin(c2), s.mix(tone, (.86, .84, .86), (1.10, 1.06, 1.02))))
        col = s.times(col, s.mix(s.mul(s.mx(jx, jy), s.add(.12, s.mul(bare, .72))), (1.,) * 3, (.62, .56, .56)))
    if ring:
        w = s.add(r, s.mul(s.sub(s.noise(s.pos(), .8, 3), .5), .16))
        rake = s.smooth(s.ma('SINE', s.mul(w, 2 * math.pi / .62)), -.7, .9)
        fade = s.mul(s.smooth(r, 1.4, 2.4), s.sub(1., s.smooth(big, .56, .74)))
        col = s.times(col, s.mix(s.mul(s.sub(1., rake), fade), (1.02,) * 3, (.90, .89, .88)))
        edge = s.smooth(r, 6.0, 11.5)                                             # darker toward the curb
        col = s.times(col, s.mix(edge, (1.07, 1.06, 1.04), (.74, .68, .66) if show else (.86, .83, .80)))
    return s.pbr(col, .95, normal=s.bump(s.add(s.mul(fine, .4), mid), .12, .02), spec=.06)


@art2d.cached
def star_art(k=1):
    """the star: cream paint on sawdust-colored boards, worn away in the middle by one pair of small feet"""
    W, H = 960, 800
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pts = lambda r0, r1: [(W / 2 + (r0 if i % 2 == 0 else r1) * math.sin(i * math.pi / 5) * W * .5, H / 2 - (r0 if i % 2 == 0 else r1) * math.cos(i * math.pi / 5) * H * .5) for i in range(10)]
    d = ImageDraw.Draw(im)
    d.polygon(pts(.99, .47), fill=(176, 58, 46, 255))
    d.polygon(pts(.86, .40), fill=(246, 230, 192, 255))
    d.polygon(pts(.58, .27), outline=(212, 160, 74, 255), width=10)
    n = Image.effect_noise((W // 6, H // 6), 90).resize((W, H), Image.BICUBIC)
    worn = Image.new('L', (W, H), 0)
    q = ImageDraw.Draw(worn)
    q.ellipse((W * .36, H * .34, W * .50, H * .72), fill=210)
    q.ellipse((W * .52, H * .30, W * .66, H * .68), fill=210)
    worn = worn.filter(ImageFilter.GaussianBlur(34))
    a = im.getchannel('A')
    k_ = Image.eval(n, lambda v: 255 if v > 92 else 150)
    from PIL import ImageChops
    a = ImageChops.multiply(a, ImageChops.multiply(k_, ImageChops.invert(worn)))
    im.putalpha(a)
    return im


def ground(K):
    sh = is_show(K)
    g = G('ground')
    out = sawdust('#c49a70' if not sh else '#6a4a54', '#9a7454' if not sh else '#4a3040', sh, False)
    g.quadz(X(-60), X(1340), D(396), 7.4, -.02, out)
    n = 160
    ring = [ring_point(2 * math.pi * i / n, 1.0) for i in range(n)]
    g.poly([(X(u), D(y), .0) for u, y in reversed(ring)], sawdust('#d9a45c' if not sh else '#e8b468', '#c08c4c' if not sh else '#cc9448', sh, True))
    g.build()
    w = X(66)
    floor_card(star_art(), X(STAR[0]), D(STAR[1]), w, 27. / 8.652, .006, name='star floor noink flat')
    # a runner of coconut matting from the flaps to the ring, and one from the curtain
    mat = _mat()
    g = G('runner flat noink')
    p = [(1330, 250, 292), (1180, 250, 292), (1060, 254, 294), (968, 260, 296)]
    for (a, y0, y1), (b, y2, y3) in zip(p, p[1:]):
        g.poly([(X(b), D(y3), .004), (X(a), D(y1), .004), (X(a), D(y0), .004), (X(b), D(y2), .004)], mat)
    g.build()
    g = G('runner edge flat noink')
    for (a, y0, y1), (b, y2, y3) in zip(p, p[1:]):
        for ya, yb, w_ in ((y0, y2, 2.2), (y1 - 2.2, y3 - 2.2, 2.2)):
            g.poly([(X(b), D(yb + w_), .006), (X(a), D(ya + w_), .006), (X(a), D(ya), .006), (X(b), D(yb), .006)], flat('#9a4e40' if not sh else '#4a2434', .95))
    g.build()
    # small things: what an evening leaves behind. Low in contrast, never where a warning is drawn
    r, g = random.Random(12), G('litter noink flat')
    shell, straw, pap = flat('#b89868' if not sh else '#6a5060', .9), flat('#c8a860' if not sh else '#6a5468', .9), flat('#c8b8a0' if not sh else '#6a5a74', .9)

    def chip(u, y, w_, h_, m, a):
        x, d = X(u), D(y)
        c, s = math.cos(a), math.sin(a)
        g.poly([(x + (e * w_ * c - f * h_ * s), d + (e * w_ * s + f * h_ * c) * 1.8, .010) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))], m)
    for i in range(56):                                                           # S4: from the trunk's keyhole to the west tiers
        t = i / 55
        chip(30 + 105 * t + r.uniform(-4, 4), 215.6 + 3.4 * math.sin(math.pi * t) + r.uniform(-1., 1.4), .022, .014, shell, r.uniform(0, 3))
    for i in range(40):                                                           # and the heap under the man beside Officer Price
        chip(150 + r.gauss(0, 5), 214.6 + abs(r.gauss(0, 1.2)), .022, .014, shell, r.uniform(0, 3))
    for i in range(120):
        u = r.choice([r.uniform(0, 330), r.uniform(950, 1270)])
        chip(u, r.uniform(217, 344), r.uniform(.03, .10), .006, straw, r.uniform(0, 3))
    for i in range(16):
        u = r.choice([r.uniform(70, 330), r.uniform(960, 1180)])
        chip(u, r.uniform(216, 230), .045, .028, pap, r.uniform(0, 3))
    g.build()


@cached
def _mat():
    s = Sh('mat')
    p = s.xyz(s.pos())
    v = s.smooth(s.mul(s.ma('SINE', s.mul(p[0], 40.)), s.ma('SINE', s.mul(p[1], 22.))), -.6, .6)
    b = s.smooth(s.noise(s.pos(), .9, 4), .35, .7)
    return s.pbr(s.times(s.mix(b, lin('#a4704e'), lin('#b07e5a')), s.mix(v, (.88,) * 3, (1.05,) * 3)), .95, spec=.05)


def curb(K):
    """44 blocks, red and cream, each with a gold star; at the two ends the ring is open. Where people walk the blocks are sunk into the sand"""
    sh = is_show(K)
    red, cream, gd = paint('#b8322c', .45, .35, .35), paint('#ecd8b0', .5, .35, .4), bt.gold(sh)
    g, q, f = G('curb'), G('curb stars'), G('curb front')
    n = 22
    for half in (0, 1):
        t0, t1 = (.0, math.pi) if half == 0 else (math.pi, 2 * math.pi)
        fine = [ring_point(t0 + (t1 - t0) * i / 900) for i in range(901)]
        fine = [(u, y) for u, y in fine if abs(y - 282) > 30]
        L = [0.]
        for a, b in zip(fine, fine[1:]):
            L.append(L[-1] + math.hypot(b[0] - a[0], (b[1] - a[1]) * 1.9))

        def at(s):
            import bisect
            i = min(len(L) - 2, max(0, bisect.bisect(L, s) - 1))
            t = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
            return fine[i][0] + (fine[i + 1][0] - fine[i][0]) * t, fine[i][1] + (fine[i + 1][1] - fine[i][1]) * t
        for i in range(n):
            a, b = L[-1] * (i + .02) / n, L[-1] * (i + .98) / n
            m = red if (i + half) % 2 else cream
            mid = at((a + b) / 2)
            low = 219. < mid[1] < 345.
            h = .055 if low else .27
            pts, k = [], 4
            for e in range(k + 1):
                u, y = at(a + (b - a) * e / k)
                w = .20
                pts.append(((X(u), D(y)), w))
            inner, outer = [], []
            for e in range(k + 1):
                (x, d), w = pts[e]
                x2, d2 = pts[min(k, e + 1)][0]
                x1, d1 = pts[max(0, e - 1)][0]
                nx, ny = -(d2 - d1), (x2 - x1)
                ln = math.hypot(nx, ny) or 1.
                nx, ny = nx / ln, ny / ln
                inner.append((x + nx * w, d + ny * w))
                outer.append((x - nx * w, d - ny * w))
            G_ = f if half else g
            ring = inner + outer[::-1]
            if sum(p[0] * (ring[(j + 1) % len(ring)][1]) - ring[(j + 1) % len(ring)][0] * p[1] for j, p in enumerate(ring)) < 0:
                ring = ring[::-1]
            G_.poly([(x, d, h) for x, d in ring], m)
            for j in range(len(ring)):
                p, r_ = ring[j], ring[(j + 1) % len(ring)]
                G_.poly([(*p, 0), (*r_, 0), (*r_, h), (*p, h)], m)
            # its star: on the side that looks at us, on the sunken ones on top
            flip = -1 if half == 0 and abs(mid[0] - 452) < 14 else 1              # S9, painted by Little Ed
            R0, R1 = (.105, .045)
            if low:
                q.poly([(X(mid[0]) + (R0 if z % 2 == 0 else R1) * math.sin(-z * math.pi / 5), D(mid[1]) + 2.4 * (R0 if z % 2 == 0 else R1) * math.cos(z * math.pi / 5), h + .006) for z in range(10)], gd)
            else:
                dd = min(p[1] for p in ring if abs(p[0] - X(mid[0])) < .30) - .012
                q.slab([(X(mid[0]) - (R0 if z % 2 == 0 else R1) * math.sin(z * math.pi / 5), h * .5 + flip * (R0 if z % 2 == 0 else R1) * math.cos(z * math.pi / 5)) for z in range(10)], dd - .010, dd, gd)
    for o in (g, q, f):
        o.build()


# ================================================================================================ words and pictures
@art2d.cached
def circus(rows, w, h, bg='#f0dcae', fg='#b8302a', shadow='#3a1420', rim='#d8a040', font_=RYE, pad=.06, dots=False, wear=.0, rot=0):
    """painted circus board: fat letters with a shadow. rows = ((words, weight), ..)"""
    k = 3
    im = Image.new('RGBA', (w * k, h * k), bg if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H = w * k, h * k
    if bg and rim:
        d.rectangle((W * .012, W * .012, W - W * .012, H - W * .012), outline=rim, width=max(2, round(min(W, H) * .035)))
    y, tot = H * (pad + .02), sum(r[1] for r in rows)
    for r in rows:
        t, wt = r[0], r[1]
        hh = (H * (1 - 2 * pad - .04)) * wt / tot
        f = art2d.fit(d, t, r[3] if len(r) > 3 else font_, W * (1 - 2 * pad - .04), hh * 1.15)
        b = d.textbbox((0, 0), t, font=f)
        x, yy = (W - (b[2] - b[0])) / 2 - b[0], y + (hh - (b[3] - b[1])) / 2 - b[1]
        o = max(1, (b[3] - b[1]) * .075)
        if shadow:
            for e in range(1, 5):
                d.text((x + o * e / 3, yy + o * e / 3), t, font=f, fill=shadow)
        d.text((x, yy), t, font=f, fill=r[2] if len(r) > 2 and r[2] else fg)
        y += hh
    return im.resize((w, h), Image.LANCZOS)


def board(K, rows, u, y, wu, hu, d=-.02, glow=.12, rot=0., frame=None, thick=True, **kw):
    """a painted board on screen: middle at u, y; wu x hu units"""
    w, h = wu / S, hu / S / core.CT
    x, z = X(u), Z(y, d)
    if thick:
        g = G('board')
        c, s = math.cos(rot), math.sin(rot)
        for e, dp, m in ((.035, .03, frame or bt.gold(is_show(K))), (.0, .012, flat('#5a3a30'))):
            p = [(x + a * c - b * s, z + a * s + b * c) for a, b in ((-w / 2 - e, -h / 2 - e), (w / 2 + e, -h / 2 - e), (w / 2 + e, h / 2 + e), (-w / 2 - e, h / 2 + e))]
            g.slab(p, d - (.02 if e else .026), d + dp, m)
        g.build()
    p = circus(tuple(tuple(r) for r in rows), round(wu * 8), round(hu * 8), **kw)
    return geo.card(p, x, z, w, h, y=d - .032, glow=glow * (.4 if is_show(K) else 1.), rot=rot, name='card sharp')


# ================================================================================================ x -40 .. 342: trunk, seats, pole
def west(K):
    sh = is_show(K)
    # the trunk: NOT underlined, hay in the keyhole
    g, d = G('trunk'), .10
    body, band, br = paint('#2f5a58', .5, .6, .5, under='#7a5a40'), wood('#7a4a2c', .4, .5, .4), brass()
    a, b, zt = X(12), X(48), Z(181, d)
    g.box(a, b, d, d + .75, .06, zt - .28, body)
    g.box(a, b, d - .01, d + .76, zt - .27, zt, body)
    for x in (a, (a + b) / 2 - .33, (a + b) / 2 + .27, b - .06):
        g.box(x - .005, x + .065, d - .03, d + .78, .05, zt + .01, band)
    for x in (a, b):
        for z in (.10, zt - .30, zt - .04):
            g.ball(x, d - .01, z, .055, br, 10)
    g.box((a + b) / 2 - .08, (a + b) / 2 + .08, d - .045, d, zt - .38, zt - .18, br)
    g.box((a + b) / 2 - .012, (a + b) / 2 + .012, d - .05, d - .044, zt - .33, zt - .26, flat('#1a1014'))
    for i in range(6):
        g.tube([((a + b) / 2, d - .05, zt - .295), ((a + b) / 2 + .09 + .03 * i, d - .12, zt - .26 - .03 * i), ((a + b) / 2 + .18 + .035 * i, d - .13, zt - .36 - .06 * i)], .010, flat('#f4d878'), 4)
    g.build()
    p = trunk_words()
    geo.card(p, (a + b) / 2, .42, 1.24, .48, y=d - .036, glow=.35 if not sh else .08, name='card sharp')
    # over it, on the canvas: what a circus keeps by the back door
    g = G('ropes west')
    for i, (u, y, n) in enumerate(((14, 118, 5), (40, 128, 4))):
        dd = 1.2
        x, z = X(u), Z(y, dd)
        for k in range(n):
            g.tube([(x + (.20 - k * .012) * math.sin(t), dd - .02 * k, z - .30 - (.34 + k * .01) * math.cos(t)) for t in (2 * math.pi * e / 18 for e in range(19))], .026, cloth(('#c8a870', '#b89060')[i]), 6)
        g.box(x - .03, x + .03, dd - .10, dd + .1, z - .02, z + .10, wood('#6a4028'))
    g.box(X(-20), X(56), 1.2, 1.3, Z(122, 1.2) - .06, Z(122, 1.2) + .08, wood('#6a4028', .4, .5, .4))
    for u in (-6, 27, 52):
        g.box(X(u) - .05, X(u) + .05, 1.22, 1.32, 0, Z(118, 1.2), wood('#6a4028', .4, .5, .4))
    g.build()
    bt.tiers(K, 'w', sh)
    bt.crowd(K, 'crowd_w', ((56, 190, 76, 214), (184, 320, 76, 214)) if K.state is None or True else (), bt.WEST, sh)
    # ROW F: four have a cushion, one has a cat
    board(K, (('ROW F. BRING', 1), ('A CUSHION.', 1)), 292, 208.5, 32, 10, -.30, bg='#f0dcae', rim=None, shadow=None, fg='#8a2424', thick=True, rot=.02)
    g = G('cushions')
    for i, (u, c) in enumerate(((176, '#5a7a8a'), (206, '#8a5a4a'), (236, '#6a7a4a'), (264, '#7a5a7a'))):
        x, dd = X(u), -.20
        g.sheet(lambda p, q: (x - .24 + .48 * p, dd - .16 + .34 * q, .015 + .13 * (math.sin(math.pi * p) * math.sin(math.pi * q)) ** .35), 10, 8, cloth(c))
    g.build()
    cat(X(264), -.10, .14, '#6a5244')
    pole(K, 330, 'west')


def cat(x, d, z, c):
    g, m = G('cat'), flat(c, .9)
    g.ball(x, d, z + .09, .19, m, 14, .10, .13)
    g.ball(x + .17, d - .04, z + .13, .085, m, 12)
    for s in (-.045, .045):
        g.lathe([(.032, 0), (0, .07)], x + .17 + s, d - .04, z + .19, m, 5)
    g.tube([(x - .17, d - .05, z + .06), (x - .10, d - .13, z + .04), (x + .06, d - .15, z + .04)], .026, m, 7)
    g.build()


@art2d.cached
def trunk_words():
    im = Image.new('RGBA', (480, 168), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f, f2 = art2d.font(STEN, 92), art2d.font(STEN, 74)
    d.text((240, 44), 'NOT THE', font=f, fill='#f4e2b8', anchor='mm')
    d.text((240, 122), "ELEPHANT'S", font=f2, fill='#f4e2b8', anchor='mm')
    for y in (82, 88):
        d.line((52, y + 6, 226, y + 2), fill='#ff9a5a', width=8)
    return im


def pole(K, u, side):
    """king pole: a spiral of red and cream, brass bands, a cleat with a coil of rope"""
    sh = is_show(K)
    x, d, r0, z1 = X(u), .16, .37, 9.4
    g = G('pole ' + side)
    ms = (paint('#b4322c', .4, .35, .35), paint('#ecd8b0', .45, .35, .4))
    f = 1 if side == 'west' else -1
    for j in range(2):
        g.sheet(lambda p, q, j=j: (x + r0 * math.sin(f * (p + j) * math.pi + q * 3.2 * 2 * math.pi), d - r0 * math.cos(f * (p + j) * math.pi + q * 3.2 * 2 * math.pi), z1 * q), 14, 150, ms[j])
    for z in (.0, .34, 2.95, 6.6):
        g.lathe([(r0 + .005, 0), (r0 + .035, .015), (r0 + .035, .085), (r0 + .005, .10)], x, d, z, brass(), 26)
    g.lathe([(r0 + .16, 0), (r0 + .16, .06), (r0 + .04, .10)], x, d, 0, iron(), 26)
    g.build()
    if side == 'west':
        g = G('notches')                                                          # one for every time Birdie has lifted the pole to sweep under it
        for i in range(11):
            z = Z(149 - i * 4.7, d - r0)
            a = -.10 + .02 * ((i * 7) % 3)
            g.slab([(x + a - .12, z - .012), (x + a + .12, z - .018), (x + a + .12, z + .016), (x + a - .12, z + .012)], d - r0 - .012, d - r0 + .05, flat('#4a2420', .9))
        g.build()
    # benny's corner under the west pole
    if side == 'west':
        g = G('corner')
        q, dd = X(327), -.22 - r0 + .10
        g.lathe([(.21, .44), (.225, .46), (.22, .50), (0, .51)], q, dd, 0, paint('#c8302c', .3, .3, .3), 20)
        for i in range(3):
            t = .5 + i * 2.094
            g.rod((q + .06 * math.cos(t), dd + .06 * math.sin(t), .44), (q + .21 * math.cos(t), dd + .21 * math.sin(t), 0), .020, wood('#a87a48'), 6)
        g.build()
        g = G('bucket')
        bx, bd = X(343), -.34
        g.lathe([(.12, 0), (.155, .27), (.165, .27), (.165, .285), (.14, .285), (.115, .05), (0, .05)], bx, bd, 0, galv(), 20)
        g.lathe([(0, .20), (.145, .20)], bx, bd, 0, flat('#6a98a0', .1), 18)
        g.ball(bx + .05, bd - .02, .30, .075, flat('#e8b848', .95), 10, .05)
        g.build()
        geo.card(towel(), X(337), Z(168, -.23), .62, 1.02, y=-.235, glow=.06, name='card sharp')


@art2d.cached
def towel():
    """over the cleat hangs a towel: BENNY'S LADDER"""
    im = Image.new('RGBA', (248, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(14, 6), (234, 0), (240, 384), (170, 394), (90, 384), (8, 392)], fill='#efe8d8', outline='#3a2430', width=5)
    for x in (70, 128, 190):
        d.line((x, 14, x + 4, 380), fill='#d8ccb8', width=7)
    d.rectangle((14, 316, 236, 336), fill='#3a6ab0')
    d.rectangle((14, 346, 236, 354), fill='#3a6ab0')
    for i, t in enumerate(("BENNY'S", 'LADDER')):
        f = art2d.fit(d, t, BEB, 214, 92)
        d.text((124, 120 + i * 88), t, font=f, fill='#b8302a', anchor='mm')
    return im


# ================================================================================================ the bandstand, x 346 .. 548
def platform(K, u0, u1, y, name, c, trim='#d8a040', back_=2.5, words=None, wy=None, bg='#f0dcae', cloth_=None):
    """a stage on the back edge of the ring: front down to the floor, its deck at depth .25 shows at line y; returns the height of the deck"""
    sh = is_show(K)
    d0 = .25
    z = Z(y, d0)
    a, b = X(u0), X(u1)
    g = G('stage ' + name)
    side, deck, gd = paint(c, .5, .45, .45, under='#7a5a48'), wood('#9a6a44', .5, .6, .5, along='x'), bt.gold(sh)
    g.box(a, b, d0, back_, 0, z - .06, side, top=deck)
    g.box(a - .05, b + .05, d0 - .06, back_, z - .06, z, deck)
    g.box(a - .06, b + .06, d0 - .085, d0 - .055, z - .10, z + .008, gd)
    g.box(a - .02, b + .02, d0 - .05, d0 - .001, 0, .13, gd)
    n = max(3, round((u1 - u0) / 42))
    for i in range(n + 1):                                                        # pilasters
        x = a + (b - a) * i / n
        g.box(x - .055, x + .055, d0 - .035, d0, .13, z - .10, paint(trim if False else '#e8cfa0', .5, .4, .4))
        g.ball(x, d0 - .05, z - .22, .045, gd, 9)
    g.build()
    if words:
        board(K, words, (u0 + u1) / 2, wy[0], wy[1], wy[2], d0 - .07, bg=bg)
    return z


def deck_y(z, d):
    return SY(z, d)


def band(K):
    sh = is_show(K)
    z = platform(K, 346, 548, 158, 'band', '#27466a', words=(('THE HIGH WATERS', 1.7), ('REQUESTS: WALTZES ONLY.', 1.0, '#27466a', BEB)), wy=(181, 150, 29))
    # a shell of blue panels behind the musicians, so that they stand out
    g, gd = G('shell'), bt.gold(sh)
    n, a, b, d = 5, X(348), X(546), 2.42
    pan = paint('#1f4a5e', .5, .3, .35)
    for i in range(n):
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        xm, r = (x0 + x1) / 2, (x1 - x0) / 2
        zt = z + 1.36
        arc = [(xm + r * math.cos(t), zt + r * .62 * math.sin(t)) for t in (math.pi * e / 12 for e in range(13))]
        g.slab([(x0, z), (x1, z)] + arc, d, d + .06, pan)
        g.tube([(x, d - .03, q) for x, q in [(x1, z)] + arc + [(x0, z)]], .034, gd, 6)
        for e in range(7):                                                        # rays of a rising sun in every panel
            t = math.pi * (e + 1) / 8
            g.slab([(xm - .02, z + .35), (xm + .02, z + .35), (xm + (r * .74) * math.cos(t) + .035, z + .5 + 1.0 * math.sin(t)), (xm + (r * .74) * math.cos(t) - .035, z + .5 + 1.0 * math.sin(t))], d - .012, d - .002, paint('#d8a858', .5, .3, .3))
        g.ring(xm, 0, z + .36, 0, .19, d - .03, d - .012, paint('#e8cfa0', .5, .3, .3), 20, 0, math.pi)
    g.build()
    # Walter's upright, a quarter turned; a glass of milk, a page held by a clothespin
    import types
    from things import pier
    up, dp = Z(158, .25), .95
    with grab() as o:
        pier.walter_piano(types.SimpleNamespace(u=410., y=214., rng=random.Random(3), W=K.W, mood=K.mood), 0)
    for e in o:
        e.location.z += up
        e.location.y += dp + .12
        if K.state == 'stand_empty':
            bpy.data.objects.remove(e)
    g = G('milk')
    x, d, zz = X(414), dp + .30, up + 1.24
    g.lathe([(.045, 0), (.05, .15), (.044, .15), (.04, .02)], x, d, zz, flat('#e8f0f0', .1), 12)
    g.lathe([(0, .11), (.044, .11), (.042, .01)], x, d, zz, flat('#fffaf0', .4), 12)
    g.lathe([(.16, .42), (.18, .44), (.17, .49), (0, .50)], X(389), dp + .1, up, paint('#5a2f24', .3, .3, .3), 18)
    g.lathe([(.03, .0), (.03, .44)], X(389), dp + .1, up, iron(), 8)
    for t in (.4, 2.5, 4.6):
        g.rod((X(389), dp + .1, up + .12), (X(389) + .2 * math.cos(t), dp + .1 + .2 * math.sin(t), up), .018, iron(), 5)
    if K.state != 'stand_empty':
        g.build()
    bass(K, X(470), 1.55, up)
    drums(K, up)
    if sh:
        geo.light('POINT', (X(420), .2, up + 1.7), 16, '#ffb860', .08)
    if K.state != 'stand_empty':
        walter(K, up, dp)


KEYS = [((13.4, -19.4), (11.0, -20.6)), ((12.2, -20.6), (12.6, -19.4)), ((14.0, -20.4), (10.2, -19.4)), ((11.6, -19.4), (13.2, -20.8))]


def walter(K, up, dp):
    sh = is_show(K)
    base = dict(bt.FREE, hip=(-3.6, 0.), lean=7., tilt=5., hand_n='relax', hand_f='relax', expr='easy', look=(1., .6))
    fr = [dict(base, hn=a, hf=b, tilt=5. + 3 * (i % 2), lean=7. + (i % 3), **({'expr': 'bliss'} if i == 2 else {})) for i, (a, b) in enumerate(KEYS)]
    fr += [dict(base, hn=KEYS[0][0], hf=KEYS[0][1], tilt=-6., expr='smile', look=(1., -.6)), dict(base, hn=KEYS[1][0], hf=KEYS[1][1], tilt=-9., expr='happy', look=(1., -.8))]
    bt.player(K, 'an_walter', 'walter', fr, 390, deck_y(up, dp) + .5, dp - .22, (372, 432, 104, 160), dict(play=[0, 4, 6], look=[4, 6, 3]), sh, dim=.62 if sh else .98,
              edge=(1, '#ffc070', .8) if sh else None)


def bass(K, x, d, z):
    """the double bass wears a hat on its scroll; its player is late"""
    g = G('bass')
    body, dark, ln = wood('#9a4a1e', .3, .25, .3, along='z', tone=.1), flat('#2a1a18', .4), flat('#e8dcc0', .4)
    prof = [(.0, .10), (.20, .12), (.31, .24), (.33, .40), (.27, .55), (.20, .64), (.21, .74), (.26, .86), (.24, 1.0), (.14, 1.09), (.05, 1.12)]
    lean = -.10
    P = lambda px, pz: (x + px + lean * (pz - .1), z + pz)
    out = [P(a, b) for a, b in prof] + [P(-a, b) for a, b in reversed(prof[1:])]
    g.slab(out, d, d + .20, body)
    g.slab([P(a * .88, .14 + (b - .10) * .95) for a, b in prof] + [P(-a * .88, .14 + (b - .10) * .95) for a, b in reversed(prof[1:])], d - .03, d, body)
    g.slab([P(-.035, .72), P(.035, .72), P(.024, 1.68), P(-.024, 1.68)], d - .07, d - .035, dark)
    for s in (-1, 1):
        g.tube([(P(s * .10, .50)[0], d - .035, z + .50), (P(s * .14, .58)[0], d - .035, z + .58), (P(s * .10, .68)[0], d - .035, z + .68), (P(s * .13, .74)[0], d - .035, z + .74)], .012, dark, 5)
        g.rod((P(s * .015, .24)[0], d - .08, z + .24), (P(s * .010, 1.66)[0], d - .08, z + 1.66), .005, ln, 4)
    g.slab([P(-.08, .56), P(.08, .56), P(.06, .60), P(-.06, .60)], d - .10, d - .03, ln)
    g.ball(P(0, 1.74)[0], d - .05, z + 1.74, .075, body, 12)
    g.rod((x + .02, d + .1, z), (x, d + .1, z + .12), .02, steel(), 6)
    g.build()
    g = G('hat')                                                                  # a brown bowler
    hx, hz = P(0, 1.80)[0], z + 1.80
    hat = cloth('#5a4a58')
    g.lathe([(.22, .0), (.23, .015), (.15, .03), (.15, .12), (.11, .19), (0, .21)], hx, d - .05, hz, hat, 20)
    g.lathe([(.153, .035), (.156, .07), (.153, .075)], hx, d - .05, hz, flat('#d8a040'), 20)
    g.build()
    c = circus((('BACK AT', 1.), ('EVENING 3', 1.1)), 176, 92, '#f6eeda', '#3a2a4a', None, None, MARK)
    geo.card(c, P(0, .40)[0], z + .37, .52, .28, y=d - .12, rot=.08, glow=.1, name='card sharp')


@art2d.cached
def cloth_hem():
    """the cloth over the drums is ironed: the creases of its folding"""
    im = Image.new('RGBA', (440, 300), '#e8e0d4')
    d = ImageDraw.Draw(im)
    for x in (110, 220, 330):
        d.line((x, 0, x, 300), fill='#c8bcb4', width=4)
        d.line((x + 4, 0, x + 4, 300), fill='#fbf6ec', width=3)
    for y in (100, 200):
        d.line((0, y, 440, y), fill='#ccc0b8', width=4)
    return im


def drums(K, z0):
    """under an ironed cloth, since 1969. With ah_drum_on the cloth lies folded on the riser"""
    sh, on = is_show(K), K.state == 'drum_on'
    d0, z = 1.05, z0 + .24
    g = G('riser')
    g.box(X(490), X(546), d0, 2.36, z0, z - .03, paint('#7a2a34', .5, .4, .4), top=wood('#8a5a3c'))
    g.box(X(489), X(547), d0 - .03, d0 + .02, z - .05, z, bt.gold(sh))
    g.build()
    x, d = X(519), 1.50
    skin, hoop, shellm = fa.lum('#f6ecd4', .16), brass(), paint('#a8342e', .25, .15, .2, coat=.5)
    g = G('bass drum')
    g.lathe([(0, 0), (.36, 0), (.36, .015), (.385, .015), (.385, .05), (.37, .055), (.37, .38), (.385, .385), (.385, .42)], x, d - .16, z + .40, shellm, 30, 'y')
    g.lathe([(0, -.004), (.35, -.004)], x, d - .16, z + .40, skin, 30, 'y')
    g.ring(x, 0, z + .40, .352, .39, d - .18, d - .12, hoop, 30)
    g.build()
    nm = circus((('R.N. + F.S.', 1.),), 300, 84, None, '#5a1420', None, None, RYE, .02)
    geo.card(nm, x, z + (.25 if not on else .40), .70, .20, y=d - .17, glow=.10, name='card sharp')
    if on:
        g = G('kit')
        for u, dz, rr, hh in ((499, .62, .20, .16), (509, .84, .15, .20), (529, .84, .15, .20), (540, .52, .22, .30)):
            g.lathe([(0, hh), (rr, hh), (rr + .012, hh - .01), (rr, hh - .04), (rr, 0), (0, 0)], X(u), d + .05, z + dz - hh * .5, shellm, 22)
            g.lathe([(0, hh + .004), (rr - .01, hh + .004)], X(u), d + .05, z + dz - hh * .5, skin, 22)
            g.rod((X(u), d + .08, z), (X(u), d + .08, z + dz - hh * .5), .014, chrome(), 5)
        for u, dz, t in ((497, 1.08, .16), (542, 1.12, -.14)):
            g.rod((X(u), d + .1, z), (X(u), d + .1, z + dz), .012, chrome(), 5)
            v = len(g.v)
            g.lathe([(0, .03), (.05, .02), (.25, 0), (0, .006)], 0, 0, 0, hoop, 24)
            for i in range(v, len(g.v)):
                a, b, c = g.v[i]
                g.v[i] = (X(u) + a, d + .1 + b, z + dz + c + a * t - b * .25)
        for i in range(4):                                                        # the cloth, folded, on the edge of the riser
            g.box(X(493), X(505), d0 + .02 + i * .004, d0 + .30, z + .002 + i * .035, z + .034 + i * .035, flat(('#e8e0d4', '#dcd2c6')[i % 2]))
        g.build()
    else:
        g = G('drum cloth')
        top = lambda p: .62 + .46 * math.exp(-((p - .17) / .10) ** 2) + .34 * math.exp(-((p - .52) / .20) ** 2) + .52 * math.exp(-((p - .84) / .08) ** 2)

        def drape(p, q):
            px = X(494) + (X(544) - X(494)) * p
            if q < .28:                                                           # over the top
                t = q / .28
                return px, d + .45 - .85 * t, z + top(p) * (1 - .10 * t * t)
            t = (q - .28) / .72
            hem = .08 + .40 * math.exp(-((p - .5) / .24) ** 4)                      # it hangs a little too short in the middle: one can read what stands there
            zz = z + top(p) * .90 * (1 - t) + hem * t
            return px + .02 * math.sin(p * 21) * t, d - .40 - .07 * t - (.05 * math.sin(p * 34) + .02 * math.sin(p * 71)) * t, zz
        g.sheet(drape, 44, 16, linen_(sh))
        g.build()
        g = G('sticks')
        for a in (-1, 1):
            g.rod((X(519) - .16 * a, d - .42, z + .92), (X(519) + .14 * a, d - .30, z + .99), .010, wood('#d8b070'), 5)
        g.build()
    if sh and on:                                                                 # out of the light: brushes, two hands, a brown sleeve, no face; only in the state,
        # or the drums behind him are those under the cloth
        o = dict(hat=None, hair='curly', hcol='#2a1a20', fhair=None, glasses=None, skin='medium', shirt='#5a3a28', extras=[], **{'jacket.color': '#7a4a2c', 'jacket.kind': 'jacket', 'jacket.sleeves': 'long'})
        base = dict(bt.FREE, hand_n='fist', hand_f='fist', expr='listen', lean=6., tilt=10.)
        fr = [dict(base, hn=a, hf=b, tilt=10. + i % 2 * 2) for i, (a, b) in enumerate((((11., -21.), (13.4, -25.)), ((11.6, -24.4), (13., -21.)), ((9.4, -21.4), (14.4, -23.)), ((11., -25.), (12.4, -21.4))))]
        bt.player(K, 'an_drummer', 'townb', fr, 517, deck_y(z, d + .4) - 1, d + .42, (494, 546, 104, 150), dict(play=[0, 4, 7]), True, over=o, dim=.40, warm=(1., .8, .9), extra=brushes,
                  gate=dict(requires='ah_drum_on'), edge=(-1, '#ffb060', .30))


def brushes(im, ox, oy, head, hand, i):
    """a brush in the near hand; the head goes away in the dark"""
    d = ImageDraw.Draw(im)
    x, y = hand
    for k in range(-2, 3):
        d.line((x, y, x + 26, y + 16 + k * 4), fill='#e8dcc0', width=2)
    a = im.getchannel('A')
    m = Image.new('L', im.size, 255)
    q = ImageDraw.Draw(m)
    q.ellipse((head[0] - 44, head[1] - 60, head[0] + 44, head[1] + 34), fill=26)
    m = m.filter(ImageFilter.GaussianBlur(9))
    from PIL import ImageChops
    dark = Image.new('RGBA', im.size, (22, 12, 34, 255))
    out = Image.composite(im, dark, m)
    out.putalpha(a)
    return out


def linen_(show):
    return fa.linen('#e4dce0' if not show else '#8a7a9a', .42, .36, .02)


# ================================================================================================ the curtain, x 556 .. 724
GLYPH = dict(S='01110100011000001110000011000101110', T='11111001000010000100001000010000100', R='11110100011000111110101001001010001', A='01110100011000111111100011000110001',
             N='10001110011010110011100011000110001', D='11110100011000110001100011000111110')
GLYPH["'"] = '01100011000100010000000000000000000'


def curtain(K):
    sh = is_show(K)
    gd, red, cream = bt.gold(sh), paint('#a8302c', .4, .3, .35), paint('#ecd8b0', .5, .3, .35)
    g = G('proscenium')
    d = .30
    for u in (556, 724):                                                          # two gilded columns
        x = X(u)
        g.lathe([(.24, 0), (.24, .10), (.19, .16), (.17, .24), (.15, .30), (.15, 4.02), (.20, 4.10), (.24, 4.18), (.24, 4.34)], x, d, 0, cream, 22)
        for i in range(3):
            g.tube([(x + .16 * math.sin(t * 5 + i * 2.094), d - .16 * math.cos(t * 5 + i * 2.094), .30 + 3.7 * t) for t in (e / 80 for e in range(81))], .022, gd, 5)
        g.lathe([(.25, 0), (.27, .03), (.25, .06)], x, d, .10, gd, 22)
        g.lathe([(.21, 0), (.25, .04), (.21, .08)], x, d, 4.06, gd, 22)
    zt, z0 = Z(72, d - .05), Z(92, d - .05)
    a, b = X(548), X(732)
    g.box(a, b, d - .08, d + 1.6, z0, zt, red)                                    # the board of STRAND'S and the box behind it
    g.box(a - .05, b + .05, d - .12, d + .1, zt, zt + .07, gd)
    g.box(a - .05, b + .05, d - .12, d + .1, z0 - .06, z0 + .01, gd)
    crest = [(X(588), zt + .06), (X(692), zt + .06), (X(690), Z(56, d)), (X(672), Z(47, d)), (X(662), Z(38, d)), (X(640), Z(32, d)), (X(618), Z(38, d)), (X(608), Z(47, d)), (X(590), Z(56, d))]
    g.slab(crest, d - .04, d + .10, red)
    g.tube([(x, d - .06, z) for x, z in crest[1:]] + [(crest[0][0], d - .06, crest[0][1])], .04, gd, 7)
    for s in (-1, 1):                                                             # two scrolls
        cx, cz = X(640 + s * 72), zt + .28
        g.tube([(cx + s * (.34 - .30 * t) * math.cos(t * 9), d - .05, cz + (.30 - .27 * t) * math.sin(t * 9)) for t in (e / 30 for e in range(31))], .035, gd, 6)
    g.build()
    walrus(X(640), d - .10, Z(62, d - .1), sh)
    # STRAND'S in bulbs
    word, dead = "STRAND'S", (9, 47, 88)
    halves, i, step = ([], [], []), 0, 2.45
    x0 = 640 - (8 * 6 - 3) * step / 2
    x = x0
    for ch in word:
        w = 5 if ch != "'" else 3
        for k, v in enumerate(GLYPH[ch]):
            if v == '1':
                halves[2 if not sh and i in dead else i % 2].append((x + (k % 5) * step, 74.6 + (k // 5) * 2.36))
                i += 1
        x += (w + 1) * step
    dd = d - .085
    g = G('letters back noink')
    for half in halves:
        for u, y in half:
            g.lathe([(0, 0), (.058, 0)], X(u), dd - .004, Z(y, dd), flat('#3a1018', .8), 8, 'y')
    g.build()
    n = 40
    rim = [(552 + 176 * e / n, yy) for yy in (71.6, 92.2) for e in range(n + 1)]
    for h in (0, 1):
        with grab() as o:
            g = G('strands noink')
            for u, y in halves[h]:
                g.lathe([(0, -.045), (.034, -.028), (.042, 0), (.03, .02)], X(u), dd, Z(y, dd), emit('#ffdc9a', 7, 3.0 if sh else 2.3), 7, 'y')
            for e, (u, y) in enumerate(rim):
                if e % 2 == h:
                    g.lathe([(0, -.045), (.030, -.028), (.036, 0), (.026, .02)], X(u), dd - .05, Z(y, dd - .05), emit('#ffc878', 6, 2.4 if sh else 1.6), 7, 'y')
            g.build()
            if sh:
                for u in (590, 640, 690):
                    geo.light('POINT', (X(u + h * 12 - 6), d - .7, Z(84, d - .7)), 11, '#ffc878', .2).visible_glossy = False
        if sh:
            K.flicker(f'strands_{h}', (540, 740, 60, 122), o, 'blink', period=2.4, duty=.72, phase=.5 * h)
    if halves[2]:
        g = G('strands dead noink')
        for u, y in halves[2]:
            g.lathe([(0, -.045), (.034, -.028), (.042, 0), (.03, .02)], X(u), dd, Z(y, dd), flat('#a89c94', .15), 7, 'y')
        g.build()
    # the pelmet
    g = G('pelmet')
    vel = velvet('#9a2028')
    m = 9
    for i in range(m):
        u0, u1 = 562 + 156 * i / m, 562 + 156 * (i + 1) / m
        xa, xb = X(u0), X(u1)
        zz = Z(92, d)
        g.sheet(lambda p, q: (xa + (xb - xa) * p, d + .08 - .06 * math.sin(math.pi * p), zz - q * (.16 + .22 * math.sin(math.pi * p) ** .8)), 10, 5, vel)
        g.tube([(xa + (xb - xa) * p / 10, d + .06 - .06 * math.sin(math.pi * p / 10), zz - (.16 + .22 * math.sin(math.pi * p / 10) ** .8)) for p in range(11)], .022, gd, 5)
    g.build()
    # what is behind it: a ladder, a broom, the boards worn into two hollows
    g = G('behind the curtain')
    g.box(X(562), X(718), 1.90, 1.95, 0, 4.4, flat('#3a2028' if not sh else '#140a18', .95))
    wd = wood('#c89a5a', .4, .6, .4)
    for s in (0, 1):
        g.rod((X(628) + s * .42, 1.2, 0), (X(630) + s * .34, 1.75, 2.7), .035, wd, 6)
    for i in range(8):
        t = (i + .6) / 8.4
        g.rod((X(628), 1.2 + .55 * t, 2.7 * t), (X(628) + .42 - .02 * t, 1.2 + .55 * t, 2.7 * t), .022, wd, 6)
    g.rod((X(658), .95, .30), (X(654), 1.4, 1.75), .022, wood('#a86a38'), 6)
    g.slab([(X(658) - .17, .02), (X(658) + .17, .02), (X(658) + .10, .36), (X(658) - .10, .36)], .90, .98, flat('#d8b060', .95))
    g.build()
    if not sh:
        geo.light('POINT', (X(645), .9, 2.5), 24, '#ffc890', .12)
    g = G('threshold')
    g.box(X(562), X(718), .16, 1.8, 0, .05, wood('#8a5c3c', .6, .8, .5))
    for u, r in ((634, .20), (648, .13)):
        g.lathe([(0, .0), (r, .0)], X(u), .34, .054, flat('#5a3a2c', .9), 20)
    g.build()
    drapes(K)


@cached
def velvet(c='#8e1c26'):
    s = Sh('velvet')
    f = s.n('ShaderNodeLayerWeight', {'Blend': .35}).outputs[1]
    n = s.noise(s.vec(s.mul(s.xyz(s.pos())[0], 14.), 0., s.mul(s.xyz(s.pos())[2], 2.)), 1., 3)
    col = s.times(s.mix(s.smooth(f, .25, .95), lin(c), lin('#e0584a')), s.mix(n, (.82,) * 3, (1.12,) * 3))
    return s.pbr(col, .9, spec=.12)


def drapes(K):
    """crimson velvet: 4 pictures of breath, 2 of a bulge just before somebody comes. In `house` it is half open"""
    sh = is_show(K)
    vel, gd = velvet(), bt.gold(sh)
    x0, x1, xm, d = X(560), X(720), X(640), .62
    sets = []
    for i in range(6):
        ph = (0., .5, 1., .5, .5, .5)[i]
        bul = (0, 0, 0, 0, .55, 1.)[i]
        with grab() as o:
            g = G(f'curtain {i}')
            for s in (-1, 1):
                a = x0 if s < 0 else x1
                m = xm if sh else xm + s * .92                                    # the inner edge at the top; tied back below
                nf = 11 if sh else 8

                def fn(p, q, s=s, a=a, m=m):
                    z = 4.25 * (1 - q)
                    inner = m
                    if not sh:                                                    # gathered by a golden rope at two fifths of its height
                        inner = m + s * .62 * math.exp(-((q - .66) / .14) ** 2) - s * .10 * max(0., q - .7)
                    x = a + (inner - a) * p
                    amp = .11 + .05 * q
                    w = math.sin(p * nf * 2 * math.pi + .35 * math.sin(q * 5 + ph * 2) + ph * .5 * q)
                    y = d - amp * w - (.10 * q) * math.sin(math.pi * p)
                    b = bul * math.exp(-(((x - xm) / .62) ** 2 + ((z - 1.25) / .85) ** 2))
                    return x + ph * .035 * q * math.sin(p * 5), y - .55 * b, z
                g.sheet(fn, nf * 14, 20, vel)
                g.tube([(fn(p / 60, 1.)[0], fn(p / 60, 1.)[1] - .015, .07) for p in range(61)], .030, gd, 5)
                if not sh:
                    e = [fn(p / 24, .66) for p in range(25)]
                    g.tube([(v[0], v[1] - .06, v[2] + .05 * math.sin(math.pi * p / 24)) for p, v in enumerate(e)], .035, gd, 6)
                    g.lathe([(.05, .30), (.06, .26), (.035, .22), (.075, .0), (0, .0)], e[-1][0] - s * -.02, d - .24, e[-1][2] - .36, gd, 12)
            if sh and bul:                                                        # somebody is just behind it
                pass
            g.build()
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for q in o:
                q.hide_render = j != i
    K.anim('curtain', (558, 722, 92, 214), 6, 2, pose, acts=dict(breathe=[0, 4, 1.4], bulge=[4, 6, 5]))


def walrus(x, d, z, sh):
    """gilded, with a bow tie; one tusk of gold, one of cork"""
    gd = bt.gold(sh)
    g = G('walrus')
    g.ball(x, d, z - .10, .40, gd, 24, .34, .30)
    g.ball(x, d - .04, z + .16, .27, gd, 22, .24, .24)
    for s in (-1, 1):
        g.ball(x + s * .11, d - .24, z + .06, .13, gd, 16, .10, .11)
        g.ball(x + s * .095, d - .26, z + .235, .030, flat('#1a1014', .2), 10)
        for k in range(3):
            g.rod((x + s * .16, d - .32, z + .07 - k * .035), (x + s * .38, d - .30, z + .10 - k * .075), .008, gd, 4)
        v = [(x + s * .08, d - .30, z + .0), (x + s * .10, d - .36, z - .16), (x + s * .075, d - .37, z - .32)]
        g.tube(v, [.042, .036, .010], flat('#ffe9a0', .3, .5, .4) if s < 0 else flat('#a87a50', .95), 8)
        g.ball(x + s * .44, d - .04, z - .26, .22, gd, 14, .09, .10)              # flippers on the edge of the board
        g.slab([(x, z - .20), (x + s * .21, z - .09), (x + s * .23, z - .31)], d - .40, d - .33, paint('#c8302c', .3, .2, .2))
    g.ball(x, d - .33, z + .125, .045, flat('#3a2018', .3), 10)
    g.ball(x, d - .40, z - .20, .055, paint('#c8302c', .3, .2, .2), 10)
    k = 1.42                                                                      # as large as the board allows, his belly behind it
    g.v = [(x + (a - x) * k, d + (b - d) * k, z + .26 + (c - z) * k) for a, b, c in g.v]
    g.build()


# ================================================================================================ 1620 AM, x 736 .. 936, and the shirt in the canvas
def podium(K):
    sh = is_show(K)
    z = platform(K, 736, 904, 168, 'air', '#2c6a62', words=(('LIVE.', 1.25), ('ON THE AIR AND OFF IT.', 1.0, '#2c6a62', BEB)), wy=(191, 118, 24))
    g = G('air wall')                                                             # padded wall of a radio booth, rolled up here from nowhere
    d = 2.40
    cols = (cloth('#3a7a70'), cloth('#336a64'))
    n, m = 9, 4
    a, b, zt = X(742), X(898), z + 1.62
    for i in range(n):
        for j in range(m):
            xa, xb = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            za, zb = z + (zt - z) * j / m, z + (zt - z) * (j + 1) / m
            g.sheet(lambda p, q: (xa + (xb - xa) * p, d - .09 * (math.sin(math.pi * p) * math.sin(math.pi * q)) ** .5, za + (zb - za) * q), 6, 6, cols[(i + j) % 2])
    for q in ((a - .05, b + .05, zt, zt + .08), (a - .05, a + .03, z, zt), (b - .03, b + .05, z, zt)):
        g.box(q[0], q[1], d - .10, d + .06, q[2], q[3], bt.gold(sh))
    g.build()
    board(K, (('1620 AM', 1.),), 852, 120, 46, 11, d - .14, bg='#5a1c28', fg='#ffdc9a', shadow=None, glow=.5)
    # ON AIR
    with grab() as o:
        g = G('on air')
        ax, az = X(765), Z(133, d - .2)
        g.box(ax - .36, ax + .36, d - .26, d - .12, az - .17, az + .17, paint('#3a2a2c', .4, .3, .3))
        g.box(ax - .31, ax + .31, d - .27, d - .262, az - .125, az + .125, emit('#ff4a34', 3, 1.5) if sh else flat('#7a2a28', .3))
        g.build()
        text('ON AIR', ax, az, .15, emit('#fff0d8', 3, 3.0) if sh else flat('#f0dcc0'), BEB, y=d - .285, ext=.002, bev=0., name='text sharp')
    if sh:
        K.glow(765, 133, 26, '#ff5a40', .16)
    # the desk and what stands on it
    g = G('desk')
    d0, h = .42, .70
    x0, x1 = X(750), X(830)
    top, pan = wood('#a8683c', .3, .3, .3), wood('#7a4428', .35, .4, .35, along='z')
    g.box(x0, x1, d0, d0 + .60, z + h - .05, z + h, top)
    g.box(x0 + .05, x1 - .05, d0 + .04, d0 + .08, z, z + h - .05, pan)
    for i in range(6):
        xx = x0 + .05 + (x1 - x0 - .1) * (i + .5) / 6
        g.box(xx - .17, xx + .17, d0 + .025, d0 + .042, z + .10, z + h - .14, paint('#c89058', .4, .3, .3))
    zz = z + h
    phone(g, X(764), d0 + .22, zz, '#1c1820')
    phone(g, X(819), d0 + .22, zz, '#c02c28')
    g.box(X(819) - .13, X(819) + .13, d0 + .055, d0 + .06, zz + .010, zz + .085, flat('#f2ead0', .8))
    mx = X(777)                                                                   # microphone, cards, glass, pencil
    g.lathe([(.09, 0), (.09, .02), (.02, .03)], mx, d0 + .26, zz, chrome(), 16)
    g.tube([(mx, d0 + .26, zz + .02), (mx, d0 + .27, zz + .20), (mx + .05, d0 + .28, zz + .30)], .012, chrome(), 6)
    g.lathe([(.0, 0), (.05, .02), (.055, .10), (.04, .15), (0, .16)], mx + .06, d0 + .28, zz + .27, chrome(), 14)
    for i in range(5):
        g.rbox(X(790) + .02 * i, d0 + .20 - .01 * i, zz + .001 + i * .006, .17, .11, .005, .2 - .12 * i, flat(('#f6eeda', '#f0dcc0')[i % 2]))
    g.lathe([(.036, 0), (.042, .13), (.037, .13), (.032, .015)], X(803), d0 + .24, zz, flat('#d8e8ec', .05), 12)
    g.rod((X(796), d0 + .10, zz + .012), (X(803), d0 + .13, zz + .012), .010, flat('#e8b030'), 6)
    g.build()
    t = circus((('MOTHER', 1.),), 150, 44, None, '#c02c28', None, None, MARK, .02)
    geo.card(t, X(819), zz + .048, .25, .07, y=d0 + .052, name='card sharp')
    # the empty chair: a cushion with an H, in case she comes
    g = G('empty chair')
    x, dd, wd = X(850), .85, wood('#8a4a28', .3, .35, .3)
    g.box(x - .24, x + .24, dd, dd + .44, z + .42, z + .47, wd)
    for sx in (-.21, .21):
        g.box(x + sx - .025, x + sx + .025, dd + .02, dd + .06, z, z + .42, wd)
        g.box(x + sx - .025, x + sx + .025, dd + .40, dd + .44, z, z + 1.02, wd)
    g.box(x - .23, x + .23, dd + .405, dd + .435, z + .86, z + 1.04, wd)
    for i in range(4):
        g.box(x - .15 + i * .085, x - .11 + i * .085, dd + .41, dd + .43, z + .47, z + .86, wd)
    g.build()
    g = G('cushion')
    c = cloth('#d8a838')
    g.slab([(x + .19 * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), z + .67 + .18 * math.copysign(abs(math.sin(t)) ** .5, math.sin(t))) for t in (2 * math.pi * e / 28 for e in range(28))], dd + .30, dd + .40, c)
    g.build()
    text('H', x, z + .67, .20, flat('#8a2430'), RYE, y=dd + .292, ext=.004, bev=.001, name='text sharp')
    # Tess
    if sh:
        geo.light('POINT', (X(800), .1, z + 1.7), 13, '#ffc890', .1)
        geo.light('POINT', (X(850), 1.6, z + 1.9), 9, '#ffc890', .1)
    base = dict(bt.SIT, hip=(-1.5, 0.), lean=3., tilt=-1., hn_at=None, hn=(10.5, -17.6), hf_at=None, hf=(12., -18.4), hand_n='relax', hand_f='relax')
    cup = dict(hf=(6.4, -36.4), hand_f='open', eb_f='down')
    fr = [dict(base, expr='listen', look=(.6, .2), **cup), dict(base, expr='smile', look=(1., .2), tilt=3., **cup)]
    fr += [dict(base, expr=e, look=(1., 0.), tilt=t, hn=hn, hand_n=hh, eb_n='down') for e, t, hn, hh in (('talk', -1., (10.5, -20.), 'relax'), ('talk_b', -4., (12.6, -26.), 'open'), ('talk', 1., (12.0, -23.), 'open'), ('smile', -2., (10.5, -19.), 'relax'))]
    fr += [dict(base, expr='laugh', tilt=-9., lean=-3., look=(1., -.4)), dict(base, expr='laugh', tilt=-6., lean=0., look=(1., -.4))]
    fr += [dict(base, expr='tender', tilt=-1., look=(1., .7)), dict(base, expr='shy', tilt=3., look=(1., .8))]
    td = 1.30
    if K.state != 'desk_empty':
        bt.player(K, 'an_tess', 'tess', fr, 793, deck_y(z, td) - 6.5, td, (762, 818, 106, 158), dict(listen=[0, 2, 1.2], talk=[2, 6, 5], laugh=[6, 8, 5], look=[8, 10, 1]), sh, flip=True, extra=headphones,
              dim=.84 if sh else 1.02, edge=(-1, '#ffc070', .55) if sh else None)
    g = G('her chair')
    g.box(X(797) - .24, X(797) + .24, td + .22, td + .28, z + .50, z + 1.10, cloth('#8a2c3a'))
    g.build()


def headphones(im, ox, oy, head, hand, i):
    d = ImageDraw.Draw(im)
    x, y = head[0], head[1]
    r = 9.6 * bt.DEN
    d.arc((x - r, y - r * 1.05, x + r * .92, y + r * .95), 188, 338, fill='#241420', width=12)
    d.arc((x - r, y - r * 1.05, x + r * .92, y + r * .95), 188, 338, fill='#d8d8e0', width=6)
    cx, cy = x - 5.0, y + 5.
    d.rounded_rectangle((cx - 13, cy - 18, cx + 13, cy + 18), 11, fill='#2a2430', outline='#120c14', width=4)
    d.rounded_rectangle((cx - 6, cy - 10, cx + 6, cy + 10), 5, fill='#c8302c')
    return im


def phone(g, x, d, z, c):
    m, k = paint(c, .2, .08, .1, coat=.6), flat('#efe6d0', .4)
    g.slab([(x - .13, z), (x + .13, z), (x + .08, z + .12), (x - .08, z + .12)], d - .09, d + .10, m)
    g.lathe([(.055, 0), (.055, .012), (.02, .014), (0, .014)], x, d - .105, z + .058, k, 16, 'y')
    g.tube([(x - .16, d, z + .145), (x - .10, d, z + .185), (x + .10, d, z + .185), (x + .16, d, z + .145)], [.034, .024, .024, .034], m, 9)


@art2d.cached
def shirt():
    """S6: a blue work shirt, sewn in whole; the pencil is still in its pocket"""
    im = Image.new('RGBA', (560, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, c, c2 = '#1c2038', '#4a78b0', '#3a6296'
    d.polygon([(176, 90), (18, 210), (78, 330), (160, 282)], fill=c2, outline=ink, width=9)
    d.polygon([(384, 90), (542, 210), (482, 330), (400, 282)], fill=c2, outline=ink, width=9)
    d.polygon([(166, 84), (232, 50), (328, 50), (394, 84), (412, 300), (420, 672), (140, 672), (148, 300)], fill=c, outline=ink, width=9)
    d.polygon([(232, 50), (280, 130), (212, 156), (190, 66)], fill='#6a94c4', outline=ink, width=7)
    d.polygon([(328, 50), (280, 130), (348, 156), (370, 66)], fill='#6a94c4', outline=ink, width=7)
    d.line((280, 130, 280, 668), fill=ink, width=6)
    for y in range(180, 660, 92):
        d.ellipse((288, y, 306, y + 18), fill='#e8e0d0', outline=ink, width=3)
    d.rectangle((322, 226, 396, 316), fill='#5a86ba', outline=ink, width=6)
    d.polygon([(362, 170), (378, 170), (378, 262), (362, 262)], fill='#f0b830', outline=ink, width=4)
    d.polygon([(362, 170), (378, 170), (370, 146)], fill='#f0dcc0', outline=ink, width=3)
    for x, y in ((96, 268), (464, 268)):
        d.line((x - 30, y + 20, x + 30, y + 44), fill='#2f5282', width=6)
    r = random.Random(3)
    edge = [(166, 78), (148, 300), (138, 678), (422, 678), (412, 300), (394, 78)]
    for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
        n = max(4, int(math.hypot(x1 - x0, y1 - y0) / 24))
        for i in range(n):
            t = (i + .5) / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2 + r.uniform(-.3, .3)
            d.line((x - 13 * math.cos(a), y - 13 * math.sin(a), x + 13 * math.cos(a), y + 13 * math.sin(a)), fill='#fff4d8', width=5)
    return im


PATCHES = ((250, 28, 44, 30, 'awning', .10), (410, 12, 40, 34, 'noodle', -.06), (560, -2, 36, 26, 'pink', .08), (700, 10, 38, 28, 'six', -.10), (860, 28, 40, 32, 'burgundy', .12),
           (1010, 44, 44, 28, 'blanket', -.05), (1150, 38, 38, 26, 'signal', .08))


@art2d.cached
def patch_art(kind, w, h):
    """a patch out of something that has had another life; big stitches round it"""
    k = 10
    W, H = w * k, h * k
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(w * 7 + h)
    m = 26
    P = [(m, m + 8), (W * .5, m - 6), (W - m, m + 10), (W - m - 8, H * .5), (W - m, H - m - 6), (W * .45, H - m + 6), (m + 6, H - m)]
    base = dict(awning='#3a7a58', noodle='#2c4a88', pink='#f07aa0', six='#6a7a4a', burgundy='#7a2438', blanket='#8a7a66', signal='#f2e8d0')[kind]
    lay = Image.new('RGBA', (W, H), base)
    q = ImageDraw.Draw(lay)
    if kind == 'awning':
        for i in range(0, W, 80):
            q.rectangle((i, 0, i + 38, H), fill='#eee0c0')
    elif kind == 'noodle':
        q.ellipse((W * .30, H * .40, W * .70, H * .82), fill='#f4ead0')
        for e in range(4):
            q.arc((W * (.34 + e * .06), H * .12, W * (.44 + e * .06), H * .52), 90, 270 + 40 * (e % 2), fill='#f4ead0', width=9)
        q.rectangle((W * .30, H * .56, W * .70, H * .60), fill='#c8342c')
    elif kind == 'pink':
        for i in range(-H, W, 74):
            q.line((i, 0, i + H, H), fill='#d85a86', width=7)
            q.line((i + H, 0, i, H), fill='#d85a86', width=7)
        for i in range(0, W + 74, 74):
            for j in range(0, H + 74, 74):
                q.ellipse((i - 9, j - 9, i + 9, j + 9), fill='#ffd0dc')
    elif kind == 'six':
        f = art2d.font(STEN, H * .86)
        q.text((W * .5, H * .5), '6', font=f, fill='#f0e8d0', anchor='mm')
    elif kind == 'burgundy':
        q.rectangle((W * .46, 0, W * .54, H), fill='#641a2c')
        for j in range(3):
            for i in (.30, .70):
                q.ellipse((W * i - 16, H * (.24 + j * .26) - 16, W * i + 16, H * (.24 + j * .26) + 16), fill='#e8b84a', outline='#5a3a1a', width=4)
    elif kind == 'blanket':
        for j, c in enumerate(('#c84a3a', '#e8c060', '#4a6a7a', '#c84a3a')):
            q.rectangle((0, H * (.18 + j * .19), W, H * (.25 + j * .19)), fill=c)
    else:
        q.polygon([(0, 0), (W, 0), (W, H)], fill='#c8302c')
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).polygon(P, fill=255)
    im.paste(lay, (0, 0), mask)
    d.line(P + [P[0]], fill='#3a1c20', width=7, joint='curve')
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        n = max(3, int(math.hypot(x1 - x0, y1 - y0) / 30))
        for i in range(n):
            t = (i + .5) / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2 + r.uniform(-.35, .35)
            d.line((x - 15 * math.cos(a), y - 15 * math.sin(a), x + 15 * math.cos(a), y + 15 * math.sin(a)), fill='#fff2d0', width=6)
    return im


@art2d.cached
def hole_art():
    """S7: a hole the size of a hand; there is a star in it, and it is a real one"""
    im = Image.new('RGBA', (240, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(8)
    P = [(120 + (62 + r.uniform(-16, 22)) * math.cos(t), 120 + (70 + r.uniform(-18, 20)) * math.sin(t)) for t in (2 * math.pi * i / 17 for i in range(17))]
    d.polygon(P, fill='#101a48', outline='#4a2024', width=8)
    for a, w in ((0, 5), (math.pi / 2, 5), (math.pi / 4, 2), (3 * math.pi / 4, 2)):
        L = 40 if w == 5 else 20
        d.line((126 - L * math.cos(a), 112 - L * math.sin(a), 126 + L * math.cos(a), 112 + L * math.sin(a)), fill='#fff6d8', width=w)
    d.ellipse((115, 101, 137, 123), fill='#ffffff')
    return im


def aloft(K):
    """the canvas and what hangs under it"""
    sh = is_show(K)
    bt.canvas(K, sh)
    tint = '#8a5a98' if sh else None
    for u, y, w, h, kind, rot in PATCHES:
        d, _ = bt.on_canvas(u, y)
        geo.card(patch_art(kind, w, h), X(u), Z(y, d), w / S, h / S / core.CT, y=d, rot=rot, glow=.05 if sh else .14, tint=tint, name='card patch')
    d, _ = bt.on_canvas(604, 6)
    o = geo.card(hole_art(), X(604), Z(6, d - .05), 13 / S, 13 / S / core.CT, y=d - .05, name='card hole noink')
    o.data.materials.clear()
    o.data.materials.append(backdrop(hole_art(), 1.3))
    d = bt.back(920) - .30                                                        # the shirt hangs in the straight wall
    geo.card(shirt(), X(920), Z(123, d), 34 / S, 45 / S / core.CT, y=d, glow=.10 if not sh else .04, tint='#a88ab8' if sh else None, name='card shirt')
    # two platforms on the king poles, two bars; a gull that does not see why it should leave
    g, wd, st_ = G('trapeze'), wood('#b8804a', .4, .5, .4), flat('#d8c8a0', .8)
    for u, s in ((360, 1), (920, -1)):
        d, y = .2, 36
        z = Z(y, d)
        x = X(u)
        g.box(x - .62, x + .52 if s > 0 else x + .62, d - .32, d + .38, z - .05, z, wd)
        g.box(x - .62, x + .62, d - .34, d - .31, z - .09, z + .005, bt.gold(sh))
        px = X(330 if s > 0 else 950)
        for e in (-.25, .28):
            g.rod((px, d + e, z - 1.0), (x + s * .40, d + e, z - .05), .022, iron(), 6)
        for e in (0, 1):
            g.rod((x + s * .55, d - .28 + e * .6, z), (x + s * .55, d - .28 + e * .6, z + .95), .018, brass(), 6)
        g.rod((x + s * .55, d - .28, z + .95), (x + s * .55, d + .32, z + .95), .018, brass(), 6)
    for u in (480, 800):
        d, z = -.4, Z(64, -.4)
        x = X(u)
        g.rod((x - .52, d, z), (x + .52, d, z), .030, wood('#c89a5a', .4, .5, .4), 8)
        for s in (-1, 1):
            g.rod((x + s * .47, d, z), (x + s * .47, d, 9.6), .013, st_, 5)
            g.ball(x + s * .47, d, z, .045, brass(), 8)
    x, z = X(352), Z(36, .2)                                                      # a bucket and a sandwich
    g.lathe([(.10, 0), (.13, .24), (.14, .25), (.12, .25), (.09, .03)], x, .05, z, galv(), 16)
    g.slab([(x + .26, z + .005), (x + .54, z + .005), (x + .54, z + .16)], -.02, .16, flat('#e8c890', .9))
    g.slab([(x + .26, z + .035), (x + .56, z + .035), (x + .56, z + .055)], -.03, .15, flat('#6aa04a', .9))
    g.build()
    c = circus((('JETTT', 1.),), 150, 50, None, '#f4f0e0', None, None, MARK, .02)
    geo.card(c, X(366), Z(39.6, -.15), .62, .20, y=-.152, glow=.1, name='card sharp')
    lf.alive(K, 'gull', 'gull', 800, 63.2, -1, -.40)
    if not sh:                                                                    # the two bare bulbs
        g = G('work lamps noink')
        for u, y in ((500, 40), (780, 40)):
            d = -1.6
            x, z = X(u), Z(y, d)
            g.rod((x, d, z + .30), (x, d, 10.2), .014, flat('#2a2024'), 5)
            g.lathe([(.05, .34), (.06, .28), (.26, .14), (.27, .11), (.25, .12), (.05, .24)], x, d, z, paint('#3f7a68', .3, .4, .4), 22)
            g.ball(x, d, z + .02, .085, emit('#ffe0a8', 9, 4.2), 12, .11)
        g.build()
        for u in (500, 780):
            K.glow(u, 44, 60, '#ffd9a0', .16, rim=.3)


# ================================================================================================ the eight strings
def string_points(n, m=26):
    """26 places on a rope from the foot to the crown, in metres; it sags by 20 units"""
    u0, y0 = FEET[n - 1]
    d0, d1 = (1.05 if n not in (3, 6) else -.1), 1.9
    out = []
    for i in range(m):
        t = (i + .4) / m
        u, y = u0 + (640 - u0) * t, y0 + (-40 - y0) * t + 20 * math.sin(math.pi * t) ** .9
        d = d0 + (d1 - d0) * t
        out.append((X(u), d, Z(y, d)))
    return out


def bulb(g, p, m, cap, r=.062):
    x, d, z = p
    g.lathe([(.026, .02), (.030, -.05), (.026, -.055)], x, d, z, cap, 7)
    g.lathe([(.026, -.05), (r * .8, -.085), (r, -.125), (r * .8, -.170), (r * .35, -.19), (0, -.192)], x, d, z, m, 9)


def strings(K):
    sh = is_show(K)
    cord, cap = flat('#2a1c24' if not sh else '#160e1c', .9), flat('#8a6a34' if not sh else '#4a3848', .4)
    off = flat('#a49a94' if not sh else '#4a4058', .12, .6)
    g = G('string cords noink')
    b = G('dark bulbs noink')
    for n in range(1, 9):
        p = string_points(n)
        u0, y0 = FEET[n - 1]
        g.tube([(X(u0), p[0][1], Z(y0, p[0][1]))] + p + [(X(640), 1.9, Z(-40, 1.9))], .013, cord, 5)
        g.tube([(X(u0), p[0][1], Z(y0, p[0][1])), (X(u0) - .02, p[0][1], Z(y0, p[0][1]) - .22)], .03, wood('#b88a50'), 6)
        if lit(K, n):
            with grab() as o:
                f = G(f'string {n} noink')
                for i, q in enumerate(p):
                    bulb(f, q, emit(GUEST[n - 1] if i % 4 == 2 else '#ffcf86', 8, (3.4 if sh else 2.6)), cap)
                f.build()
            for i, w in ((2, 26), (8, 34), (15, 30)):                             # a warm fall of light on the canvas and on what is below
                x, d, z = p[i]
                l = geo.light('POINT', (x, d - .35, z - .25), w * (1.25 if sh else 1.0), hexmix('#ffbe70', GUEST[n - 1], .35), .25)
                l.visible_glossy = False
        else:
            for q in p:
                bulb(b, q, off, cap)
        if lit(K, n):
            K.glow(u0, 118, 78, '#ffc070', .13, rim=.35)
            K.glow((u0 + 640) / 2, 52, 66, hexmix('#ffbe70', GUEST[n - 1], .5), .08)
    g.build()
    b.build()
    if K.state is None:                                                           # the last string, from its foot to the crown, for the bow
        p = string_points(8)
        for part, (a, z) in enumerate(((0, 9), (9, 18), (18, 26))):
            with grab() as o:
                f = G(f'eighth {part} noink')
                for i in range(a, z):
                    bulb(f, p[i], emit(GUEST[i % 7] if i % 4 == 2 else '#ffcf86', 8, 3.4), cap, .066)
                f.build()
                for i in range(a, z):
                    c = geo.card(halo(), p[i][0], p[i][2] - .12, .62, .62, y=p[i][1] - .06, name='card halo noink')
                    c.data.materials.clear()
                    c.data.materials.append(backdrop(halo(), 1.))
            q = p[(a + z) // 2]
            K.sprite(f'string8_{part + 1}', 'still', round(U(q[0]), 1), round(SY(q[2], q[1]), 1), o, z=1, requires='never')


@art2d.cached
def halo():
    im = Image.new('RGBA', (96, 96), (255, 196, 110, 0))
    px = im.load()
    for y in range(96):
        for x in range(96):
            r = math.hypot(x - 47.5, y - 47.5) / 47.5
            px[x, y] = (255, 200, 120, int(120 * max(0., 1 - r) ** 2.2))
    return im


# ================================================================================================ behind the band and the desk: two more rows, nearly in the dark
FAR = []
for _k in range(2):
    for _i, _u in enumerate(range(356 + 9 * _k, 536, 22)):
        FAR.append(dict(bt.town(200 + _i * 2 + _k * 31), u=_u, row=_k, m=(_i * 3 + _k) % 10, turn=False))
    for _i, _u in enumerate(range(750 + 9 * _k, 896, 22)):
        FAR.append(dict(bt.town(260 + _i * 2 + _k * 37), u=_u, row=_k, m=(_i * 7 + _k) % 10, turn=True))


def far_rows(K):
    """two rows of heads behind band and desk, over a fence; every nine seconds a flashbulb at another place (only in the show)"""
    sh = is_show(K)
    bt.figures(bt.jobs_of(FAR, sh))
    g = G('far fence')
    for a, b in ((344, 552), (734, 902)):
        d = 3.0
        g.box(X(a), X(b), d, d + .08, 0, Z(103, d), paint('#7a2630', .5, .5, .5, under='#5a3a30'))
        g.box(X(a), X(b), d - .04, d + .10, Z(103, d), Z(103, d) + .07, bt.gold(sh))
    g.build()
    for a, b, t in ((330, 580, 1), (716, 926, -1)):
        part = [dict(p, t=0.) for p in FAR if a <= p['u'] <= b]
        for k, (y, d) in enumerate(((118, 3.35), (99, 3.95))):
            p = bt.row_picture(part, k, 0, a, b, sh, False, t)
            bt.lit_card(p, a, y - 62, b - a, 66, d, (.62 - .10 * k) if not sh else .72 - .12 * k, f'far {a} {k}')
    if sh:
        for i, (u, y) in enumerate(((436, 70), (846, 86), (150, 100), (1020, 104))):
            dd = 3.3 if u in (436, 846) else 3.2 if u < 300 else .9
            c = geo.card(halo(), X(u), Z(y, dd - .1), 1.7, 1.7, y=dd - .1, name='card flash noink')
            c.data.materials.clear()
            c.data.materials.append(backdrop(flash(), 1.6))

            def pose(k, c=c):
                c.hide_render = k != 1
            K.anim(f'flash_{i}', (u - 27, u + 27, y - 27, y + 27), 2, 9, pose, wait=[6. + 3 * i, 34.])


@art2d.cached
def flash():
    im = Image.new('RGBA', (160, 160), (255, 255, 255, 0))
    px = im.load()
    for y in range(160):
        for x in range(160):
            dx, dy = abs(x - 79.5) / 79.5, abs(y - 79.5) / 79.5
            r = math.hypot(dx, dy)
            v = max(0., 1 - r) ** 3 + .55 * max(0., 1 - dx * 1.05) * math.exp(-(dy * 22) ** 2) + .55 * max(0., 1 - dy * 1.05) * math.exp(-(dx * 22) ** 2)
            px[x, y] = (236, 244, 255, int(255 * min(1., v)))
    return im


# ================================================================================================ x 938 .. 1320: pole, switch, seats, program, flaps
def east(K):
    sh = is_show(K)
    pole(K, 950, 'east')
    board(K, (('THE NET', 1.), ('IS IN', .8), ('THE WASH.', 1.)), 950, 131, 23, 21, -.24, bg='#fbf4e2', fg='#3a2a4a', shadow=None, rim=None, font_=MARK, rot=-.05, thick=False, glow=.2)
    g = G('nails')
    g.ball(X(950), -.29, Z(121.6, -.28), .025, brass(), 8)
    # the main switch: big as a pump handle
    x, d = X(967), -.02
    zc = Z(154, d)
    g.box(x - .20, x + .20, d - .05, d + .08, zc - .46, zc + .46, paint('#3c4450', .4, .5, .4))
    g.box(x - .17, x + .17, d - .06, d - .05, zc - .43, zc + .43, paint('#d8c8a0', .5, .5, .4))
    up = 1 if not sh else -1
    g.tube([(x, d - .08, zc), (x, d - .20, zc + up * .16), (x, d - .22, zc + up * .30)], .030, steel(), 8)
    g.ball(x, d - .22, zc + up * .32, .062, paint('#c8302c', .2, .2, .2, coat=.6), 14)
    g.lathe([(.07, 0), (.07, .04), (0, .05)], x, d - .06, zc, brass(), 16, 'y')
    # a broom leans on it, and the bucket it belongs to
    g.rod((X(926), -.16, .28), (X(935), .02, 1.62), .020, wood('#b87a40'), 6)
    g.slab([(X(926) - .16, .02), (X(926) + .17, .02), (X(926) + .08, .34), (X(926) - .08, .34)], -.22, -.12, flat('#c8a050', .95))
    g.build()
    for t, dz in (('ON', .375), ('SHHH', -.375)):
        text(t, x, zc + dz, .095, flat('#8a2424'), BEB, y=d - .066, ext=.001, bev=0., name='letters sharp flat')
    bt.tiers(K, 'e', sh)
    bt.crowd(K, 'crowd_e', ((960, 1066, 76, 214),), bt.EAST, sh, flip=True)
    program(K)
    flaps(K)


POSTERS = (('duke', ('DUKE',), 'PANCAKES!', 'p_chef', '#2c5a8a', '#f6d27a', 'smile'), ('rhea', ('RHEA & LOU',), 'FISH FIRST', 'p_rain', '#1f6a6a', '#f2a060', 'grin'),
           ('otto', ('OTTO',), 'THE IMOVABLE', 'p_bowler', '#7a3a24', '#f0c878', 'normal'), ('jett', ('JETT',), 'HE FLYS', 'p_goggles', '#7a2c6a', '#ffb0cc', 'wry'),
           ('kowal', ('RUTH KOWAL',), 'LIGHTS OUT', 'p_nightcap', '#28305e', '#c8d8f0', 'tired'), ('mae', ('MAE',), 'NOT A SHOW', 'p_feathers', '#2a6a4a', '#f4dc90', 'smile'),
           ('birdie', ('BIRDIE',), 'THE PIANNO', 'p_crown51', '#9a2c34', '#f6e0a0', 'happy'), ('nico', ('EVERYBODY',), 'ALL OF THEM', None, '#4a3478', '#ffd070', 'happy'))


def heads(names):
    return [bt._job(q[0], dict(bt.SIT, expr=q[6], tilt=-3.), dict(hat=(q[3], 'brown')) if q[3] else {}) for q in names]


@art2d.cached
def poster(i, v=3):
    """one of the eight, painted by Birdie, who spells the way she likes"""
    base, name, line_, hat, bg, ray, _ = POSTERS[i]
    W, H = 432, 672
    im = Image.new('RGBA', (W, H), bg)
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, H * .46
    for k in range(16):                                                           # the sun behind everybody
        a, b = math.pi * 2 * k / 16, math.pi * 2 * (k + .5) / 16
        d.polygon([(cx, cy), (cx + 800 * math.cos(a), cy + 800 * math.sin(a)), (cx + 800 * math.cos(b), cy + 800 * math.sin(b))], fill=bt.hexmix(bg, ray, .42))
    d.ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=ray, outline='#2a1420', width=6)
    who = [(base, 0, 1.)] if i not in (1, 7) else [('lou', 74, .86), ('rhea', -62, .92)] if i == 1 else [('birdie', 0, .8), ('otto', -104, .7), ('tess', 100, .72), ('nico', 6, .72)]
    for n, (b, dx, k) in enumerate(who):
        o = dict(hat=('p_rain', 'brown')) if i == 1 else dict(hat=(hat, 'brown')) if hat else {}
        pic, ox, oy, hd, _ = bt.fig(b, dict(bt.SIT, expr=POSTERS[i][6], tilt=-3.), o)
        t = 3.7 * k
        bust = pic.crop((0, 0, pic.width, min(pic.height, round(oy + hd[1] + 60))))
        bust = bust.resize((round(bust.width * t), round(bust.height * t)), Image.LANCZOS)
        hx, hy = (ox + hd[0]) * t, (oy + hd[1]) * t
        im.alpha_composite(bust.crop((0, 0, bust.width, min(bust.height, round(hy + 200 * k)))) if True else bust, (max(0, round(cx + dx - hx)), max(0, round(cy + 58 - hy + (n == 3) * 70))))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 118), fill='#f2deb0')
    d.rectangle((0, H - 128, W, H), fill='#f2deb0')
    f = art2d.fit(d, name[0], fa.BIRDIE, W * .88, 104)
    d.text((W / 2 + 4, 64), name[0], font=f, fill='#3a1420', anchor='mm')
    d.text((W / 2, 60), name[0], font=f, fill='#b8302a', anchor='mm')
    f = art2d.fit(d, line_, fa.BIRDIE, W * .88, 74)
    d.text((W / 2, H - 64), line_, font=f, fill='#3a2438', anchor='mm')
    d.rectangle((5, 5, W - 6, H - 6), outline='#3a1420', width=10)
    return im


@art2d.cached
def scores():
    """chalk under the posters"""
    im = Image.new('RGBA', (900, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = art2d.font(MARK, 40)
    r = random.Random(2)
    d.text((10, 4), 'BRAVOS', font=f, fill='#f0ecdc')
    x = 230
    for n in (5, 5, 3, 5, 2):
        for i in range(n):
            if i == 4:
                d.line((x - 58, 60, x + 4, 14), fill='#ffd27a', width=6)
            else:
                d.line((x + r.uniform(-3, 3), 10, x + r.uniform(-3, 3), 64), fill='#f0ecdc', width=6)
                x += 16
        x += 28
    d.text((640, 4), 'BENNY: 4', font=f, fill='#ffd27a')
    d.line((10, 74, 890, 70), fill='#f0ecdc', width=3)
    return im


def program(K):
    sh = is_show(K)
    bt.figures(heads(POSTERS) + [bt._job(b, dict(bt.SIT, expr=e, tilt=-3.), o) for b, e, o in (('lou', 'grin', dict(hat=('p_rain', 'brown'))), ('birdie', 'happy', {}), ('otto', 'happy', {}), ('tess', 'happy', {}), ('nico', 'happy', {}))])
    d = .12
    x0, x1, zt, zb = X(1066), X(1185), Z(97, d), Z(205, d)
    g = G('program board')
    wd = wood('#6a3a28', .4, .5, .4)
    g.box(x0, x1, d, d + .08, zb, zt, paint('#22443c', .6, .4, .4))
    for q in ((x0 - .08, x1 + .08, zt - .02, zt + .10), (x0 - .08, x1 + .08, zb - .08, zb + .02), (x0 - .08, x0 + .03, zb, zt), (x1 - .03, x1 + .08, zb, zt)):
        g.box(q[0], q[1], d - .06, d + .10, q[2], q[3], wd)
    for x in (x0 + .1, x1 - .1):
        g.box(x - .05, x + .05, d + .10, d + .20, 0, zt, wd)
    g.build()
    r = random.Random(6)
    for i in range(8):
        u, y = 1081.5 + (i % 4) * 28.8, 121.5 + (i // 4) * 44.5
        geo.card(poster(i), X(u), Z(y, d - .02), 26.4 / S, 41.6 / S / core.CT, y=d - .012 - .002 * (i % 2), rot=r.uniform(-.022, .022), glow=.10 if not sh else .05, name='card sharp')
    geo.card(scores(), X(1125), Z(196, d), 110 / S, 10.2 / S / core.CT, y=d - .010, glow=.25 if not sh else .10, name='card sharp noink')
    if sh:
        geo.light('POINT', (X(1125), -1.0, 3.4), 20, '#ffc890', .1)
    # a handbag, minded by nobody, for eight evenings
    g = G('handbag')
    x, dd, m = X(1100), -.10, paint('#4a2c3a', .35, .4, .4)
    g.slab([(x - .19, .01), (x + .19, .01), (x + .16, .24), (x - .16, .24)], dd - .10, dd + .08, m)
    g.box(x - .165, x + .165, dd - .11, dd + .09, .225, .25, brass())
    g.ball(x, dd - .11, .25, .024, brass(), 8)
    g.tube([(x - .12, dd, .24), (x - .10, dd, .36), (x, dd, .40), (x + .10, dd, .36), (x + .12, dd, .24)], .014, m, 6)
    g.build()


@art2d.cached
def beach(v=5):
    """what one sees through the flaps: night, the path of the moon, the legs of the pier, the net on the line with forty clothespins"""
    k, W, H = 6, 104, 170                                                          # units: x 1186 .. 1290, y 50 .. 220
    im = Image.new('RGB', (W * k, H * k))
    d = ImageDraw.Draw(im)
    hy = 90                                                                       # horizon
    mixc = bt.hexmix
    for y in range(H * k):
        v_ = y / k
        c = mixc('#0c1440', '#31478e', min(1, v_ / hy)) if v_ < hy else mixc('#1d3a78', '#122450', min(1, (v_ - hy) / 26)) if v_ < 112 else mixc('#8a7a88', '#5a4c68', min(1, (v_ - 112) / 60))
        d.line((0, y, W * k, y), fill=c)
    r = random.Random(5)
    for i in range(70):
        x, y, s = r.uniform(0, W * k), r.uniform(0, (hy - 6) * k), r.choice([1, 1, 2, 2, 3])
        d.ellipse((x - s, y - s, x + s, y + s), fill=r.choice(['#dfe6ff', '#fff2d0', '#a8b8f0']))
    mx, my = 53 * k, 73 * k
    glow = Image.new('L', im.size, 0)
    ImageDraw.Draw(glow).ellipse((mx - 78, my - 78, mx + 78, my + 78), fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    im.paste('#a8b8f0', (0, 0), glow)
    d = ImageDraw.Draw(im)
    d.ellipse((mx - 26, my - 26, mx + 26, my + 26), fill='#fff6dc')
    d.ellipse((mx - 14, my - 12, mx - 2, my), fill='#e8dcc0')
    d.ellipse((mx + 4, my + 4, mx + 16, my + 14), fill='#ece0c4')
    for i in range(26):                                                           # the path of the moon
        t = i / 25
        y = (hy + .6 + 21 * t) * k
        w = (5.5 - 2.0 * t) * k * r.uniform(.35, 1.)
        x = mx + r.uniform(-1, 1) * (1.4 + 1.6 * t) * k
        d.line((x - w / 2, y, x + w / 2, y), fill=mixc('#fff0c8', '#7a90d0', r.uniform(0, .6)), width=round(2 + 2 * t))
    for i, (x, w) in enumerate(((66, 3.0), (77, 3.6), (92, 4.4))):                # the pier
        d.rectangle((x * k, 78 * k, (x + w) * k, (112 + i * 4) * k), fill='#141230')
        d.line(((x + .5) * k, 80 * k, (x + .5) * k, (110 + i * 4) * k), fill='#4a5aa0', width=4)
    d.polygon([(60 * k, 71 * k), (W * k, 62 * k), (W * k, 80 * k), (60 * k, 80 * k)], fill='#16122e')
    d.line((60 * k, 71 * k, W * k, 62 * k), fill='#5a68b0', width=4)
    for i in range(7):
        x = (63 + i * 6) * k
        yy = (71 - 1.35 * i) * k
        d.ellipse((x - 5, yy - 20, x + 5, yy - 10), fill='#ffd890')
        d.line((x, yy - 10, x, yy), fill='#16122e', width=3)
    d.line((66 * k, 80 * k, 96 * k, 114 * k), fill='#141230', width=10)
    for i in range(5):                                                            # foam
        d.arc(((i * 24 - 8) * k, 109 * k, (i * 24 + 22) * k, 116 * k), 190, 350, fill='#d8e0f8', width=5)
    # S8: the net, on a clothesline between two poles
    x0, x1, yt = 22, 45, 72
    for x in (x0, x1):
        d.line((x * k, (yt - 3) * k, x * k, 130 * k), fill='#2a1c28', width=11)
        d.line((x * k - 3, (yt - 3) * k, x * k - 3, 130 * k), fill='#a8846a', width=4)
    sag = lambda x: yt + 4.5 * math.sin(math.pi * (x - x0) / (x1 - x0))
    d.line([(x * k, sag(x) * k) for x in range(x0, x1 + 1)], fill='#efe6d8', width=4)
    bot = lambda x: 104 + 1.6 * math.sin((x - x0) * .35)
    n = 14
    for s in (1, -1):
        for i in range(-22, n + 22):
            q = []
            for j in range(13):
                t = j / 12
                x = x0 + 1 + (x1 - x0 - 2) * (i + s * t * 11) / n
                if x0 + 1 <= x <= x1 - 1:
                    q.append((x * k, (sag(x) + (bot(x) - sag(x)) * t) * k))
            if len(q) > 1:
                d.line(q, fill='#e8dcc4', width=2)
    d.line([(x * k, bot(x) * k) for x in range(x0 + 1, x1)], fill='#fff4dc', width=6)
    for i in range(40):
        x = x0 + 1.5 + (x1 - x0 - 3) * i / 39
        d.line((x * k, (sag(x) - 1.6) * k, x * k, (sag(x) + 2.0) * k), fill=('#f0c060', '#e87a5a', '#8ad0d8')[i % 3], width=4)
    for i in range(240):                                                          # sand
        x, y = r.uniform(0, W * k), r.uniform(120 * k, H * k)
        d.line((x, y, x + r.uniform(4, 18), y), fill=r.choice(['#a898a8', '#6a5c78', '#7a6c84']), width=2)
    return im


def flaps(K):
    sh = is_show(K)
    d = 3.4
    p = beach()
    o = geo.card(p, X(1246), Z(135, d), 104 / S, 170 / S / core.CT, y=d, name='card beach noink')
    o.data.materials.clear()
    o.data.materials.append(backdrop(p, .95))
    # a queue of three, and what they are told
    q = [bt.town(150, hold=bt.STILL), bt.town(154, hold=bt.STILL), bt.town(159, hold=bt.STILL)]
    for i, (e, u, y) in enumerate(zip(q, (1254, 1262, 1271), (189, 194, 199))):
        pose = dict(act=True, hip=(-.5, -17.), lean=0., tilt=-2., hn=(4., -20.), hf=(2., -20.), hand_n='relax', hand_f='relax', expr='normal', look=(1., 0.))
        bt.player(K, f'queue{i}', e['base'], [pose], u, y, 2.6 - .3 * i, None, None, over=e['over'], flip=True, dim=.44, warm=(.72, .80, 1.25), edge=(-1, '#a8c0ff', .30), k=.92)
    board(K, (('WE START', 1.), ('WHEN YOU SIT', 1.)), 1220, 174, 20, 10, 2.9, bg='#efe4c8', fg='#3a2a5a', shadow=None, rim=None, font_=MARK, thick=False, glow=.10)
    g = G('sign post')
    g.box(X(1220) - .03, X(1220) + .03, 2.93, 2.97, 0, Z(176, 2.9), wood('#7a5a48'))
    g.build()
    # the canvas of the porch: red and cream, tied back like a curtain
    g, dd = G('flaps canvas'), .55
    gd = bt.gold(sh)
    zt, zl = Z(56, dd), Z(108, dd)
    x0, x1, n = X(1190), X(1330), 10
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        c = bt.REDS[i % 7] if i % 2 == 0 else bt.CREAMS[i % 4]
        g.sheet(lambda p_, q_: (a + (b - a) * p_, dd - .05 * math.sin(math.pi * p_), zl + (zt + .6 - zl) * q_), 6, 3, bt.sail(c, sh, True))
        r_ = (b - a) / 2
        g.slab([((a + b) / 2 + r_ * math.cos(t), zl + .02 + .20 * math.sin(t)) for t in (math.pi + math.pi * e / 9 for e in range(10))] + [(b, zl + .06), (a, zl + .06)], dd - .08, dd - .05, bt.sail(c, sh, True))
        g.tube([((a + b) / 2 + r_ * math.cos(t), dd - .09, zl + .02 + .20 * math.sin(t)) for t in (math.pi + math.pi * e / 9 for e in range(10))], .016, gd, 5)
    for s, a, w in ((1, X(1190), X(1215) - X(1190)), (-1, X(1330), X(1330) - X(1267))):          # two flaps, each gathered with a rope
        for j in range(6):
            c = bt.REDS[j % 7] if j % 2 == 0 else bt.CREAMS[j % 4]

            def fn(p_, q_, j=j, a=a, s=s, w=w):
                k = (j + p_) / 6
                g_ = 1 - .42 * math.exp(-((q_ - .60) / .15) ** 2) - .08 * q_ if s > 0 else 1 - .16 * math.exp(-((q_ - .60) / .15) ** 2)
                return a + s * w * k * g_, dd + .05 - .06 * math.sin(k * 6 * math.pi) - .05 * k, (zl + .05) * (1 - q_)
            g.sheet(fn, 5, 16, bt.sail(c, sh, True))
        g.tube([(a + s * w * k_ / 8 * (.60 if s > 0 else .86), dd - .08, zl * .40 + .06 * math.sin(math.pi * k_ / 8)) for k_ in range(9)], .040, cloth('#d8b880'), 7)
    g.build()
    board(K, (('EXIT.', 1.5), ('ALSO ENTRANCE.', 1.)), 1240, 94, 74, 20, dd - .12)
    # a fire bucket: SAND. NOT A SANDPIT. In it stands a small castle
    g, x, bd = G('fire bucket'), X(1193), .20
    z = Z(171, bd)
    g.box(x - .05, x + .05, bd + .16, bd + .26, 0, z + .9, wood('#7a4a30', .4, .5, .4))
    g.rod((x, bd + .16, z + .86), (x, bd - .04, z + .82), .016, iron(), 6)
    g.lathe([(.13, 0), (.19, .40), (.205, .40), (.205, .425), (.175, .425), (.17, .36), (0, .36)], x, bd, z, paint('#c8302c', .35, .35, .3), 22)
    g.tube([(x - .19, bd, z + .41), (x - .12, bd - .02, z + .68), (x, bd - .03, z + .80), (x + .12, bd - .02, z + .68), (x + .19, bd, z + .41)], .012, steel(), 6)
    sand = flat('#e0bc78', .95)
    g.box(x - .10, x + .10, bd - .10, bd + .06, z + .36, z + .47, sand)
    for sx in (-.10, .10):
        g.lathe([(.042, 0), (.042, .17), (.05, .17), (.05, .20), (0, .20)], x + sx, bd - .06, z + .36, sand, 9)
    g.rod((x, bd - .06, z + .47), (x, bd - .06, z + .60), .006, wood('#a87a48'), 4)
    g.poly([(x, bd - .06, z + .60), (x + .07, bd - .06, z + .575), (x, bd - .06, z + .55)], flat('#4a90d8'))
    g.build()
    c = circus((('SAND.', 1.2), ('NOT A', .8), ('SANDPIT.', .9)), 150, 130, None, '#fff4dc', None, None, BEB, .02)
    geo.card(c, x, z + .185, .27, .24, y=bd - .185, glow=.15, name='card sharp')
    geo.light('POINT', (X(1240), 1.4, 2.3), 26, '#8aa8ff', .3).visible_glossy = False


# ================================================================================================ the front row
def front_row(K):
    """fourteen backs of heads. One of them sleeps on its neighbor's shoulder, at every volume"""
    sh = is_show(K)
    cast = [dict(p, u=357 + i * 41.6 + (i * 5) % 7 - (11 if i == 8 else 0)) for i, p in enumerate(bt.FRONT)]
    for i in (1, 4, 11, 13):
        cast[i]['over'] = dict(cast[i]['over'], hat=(('p_party', '#e8504a'), ('p_boater', 'brown'), ('p_bowler', 'brown'), ('p_woolcap', 'brown'))[(1, 4, 11, 13).index(i)])
    bt.figures([bt._job(p['base'], q, p['over']) for p in cast for q in bt.poses_of(p).values()])
    p0 = [front_art(tuple((round(p['u'], 1), i) for i, p in enumerate(cast)), f, sh) for f in range(3)]
    d = D(388) - .4
    obs = []
    for q in p0:
        o = bt.lit_card(q, 330, 344, 620, 46, d, 1., 'front heads')
        o.location.z += .0
        obs.append(o)

    def pose(i):
        for j, o in enumerate(obs):
            o.hide_render = j != i
    for n, b in enumerate(((338, 540, 342, 388), (536, 742, 342, 388), (738, 944, 342, 388))):
        K.anim(f'front_heads_{n}', b, 3, 2, pose, acts=dict(sit=[0, 2, 1.1], clap=[0, 2, 4], up=[2, 3, 2]))
        K.anims[-1]['more']['name'] = 'front_heads'
    for name, u, y, c, k in (('balloon_a', 410, 366, '#c8443c', 1), ('balloon_b', 850, 362, '#3a7ab8', -1)):
        dd = D(y) + .3
        with grab() as o:
            g = G(name)
            m = flat(bt.hexmix(c, '#20102c', .62) if sh else bt.hexmix(c, '#40202c', .28), .25, .5)
            x, z = X(u), .42 * 1.0
            g.ball(x, dd, z, .23, m, 20, .27)
            g.lathe([(.03, 0), (.0, .04)], x, dd, z - .30, m, 6)
            g.tube([(x, dd, z - .29), (x + .04 * k, dd, z - .5), (x - .03 * k, dd, z - .9)], .006, flat('#8a7a78'), 4)
            g.build()
        K.sprite(name, 'sway', u, SY(z - .9, dd), o, amp=3.5, speed=1.1 + .2 * k)


def front_art(us, f, show):
    """the backs of the heads as one picture"""
    cast = bt.FRONT
    path = art2d.cached(_front_art)(us, f, show, 7)
    return path


def _front_art(us, f, show, v):
    import numpy as np
    from PIL import ImageChops
    Dn = bt.DEN
    W, H = 620 * Dn, 46 * Dn
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for u, i in us:
        p = bt.FRONT[i]
        over = dict(p['over'])
        if i in (1, 4, 11, 13):
            over['hat'] = (('p_party', '#e8504a'), ('p_boater', 'brown'), ('p_bowler', 'brown'), ('p_woolcap', 'brown'))[(1, 4, 11, 13).index(i)]
        q = bt.poses_of(p)
        n = 'u1' if f == 2 and i in (1, 4, 11, 13) else ('a', 'b')[(f + i) % 2] if f < 2 and i % 3 else 'a'
        pic, ox, oy, hd, _ = bt.fig(p['base'], q[n], over)
        top = 11.5 + (i * 7) % 5 - (3.5 if n == 'u1' else 0) + (.8 if n == 'b' else 0)                 # crown of the head, units below y 344
        hx, hy = ox + hd[0], oy + hd[1]
        pic = pic.copy()
        if i == 8:                                                                # S10
            pic, dx = pic.rotate(-24, Image.BICUBIC, center=(hx, hy + 34)), 0
        if i % 2:
            pic, hx = pic.transpose(Image.FLIP_LEFT_RIGHT), pic.width - hx
        k = 1.12
        pic = pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        bt._paste(layer, pic, (u - 330) * Dn - hx * k, (top + 8.) * Dn - hy * k)
        a = np.asarray(layer, np.float32) / 255
        al = a[..., 3]
        lum = np.asarray(Image.fromarray(((a[..., :3] @ np.array([.3, .55, .15])) * al * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3.2 * Dn)), np.float32) / 255
        m = Image.fromarray((al * 255).astype('uint8'))
        s = ImageChops.offset(m, 0, round(1.0 * Dn)).filter(ImageFilter.GaussianBlur(.3 * Dn))
        rim = np.clip(al - np.asarray(s, np.float32) / 255, 0, 1)[..., None]
        c = np.array([.115, .065, .155]) * (.75 + .5 * lum[..., None]) if show else np.array([.125, .07, .10]) * (.7 + .8 * lum[..., None])
        out = np.clip(c + rim * (np.array([1.0, .66, .26]) if show else np.array([.42, .27, .14])), 0, 1)
        im.alpha_composite(Image.fromarray((np.concatenate([out, al[..., None]], -1) * 255 + .5).astype('uint8')))
    return im


def fronts(K):
    """in front of the fight, but below every warning: the corner of a rope and a bag of popcorn"""
    with grab() as o:
        g = G('front rope')
        d = D(384)
        pts = [(X(20), d, .02), (X(48), d, .55), (X(70), d - .1, .86), (X(96), d, .04)]
        g.tube([(X(24) + (X(98) - X(24)) * t, d, .06 + .92 * math.sin(math.pi * t) ** .7) for t in (e / 16 for e in range(17))], .11, cloth('#b8905a'), 10)
        for k in range(3):
            g.tube([(X(34 + k * 9) + .30 * math.cos(t), d - .1 + .3 * math.sin(t), .10 + k * .15) for t in (2 * math.pi * e / 16 for e in range(17))], .085, cloth('#c89e66'), 8)
        g.build()
    K.front('rope', [(66, 392)], o, parallax=1.12)


def beams(K):
    """two cones that cross over the star, pink and blue, faint, with dust in them"""
    for u0, u1, c in ((470, 812, (255, 122, 176)), (810, 468, (106, 200, 255))):
        o = geo.card(beam_art(u0, u1, c), X(640), Z(140, -1.2), 640 / S, 336 / S / core.CT, y=-1.2 - (.02 if u0 < 640 else 0), name='card beam noink')
        o.data.materials.clear()
        o.data.materials.append(backdrop(beam_art(u0, u1, c), .9))
        for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy'):
            setattr(o, a, False)
    K.add_ambient('dust_motes', 640, 130, w=420, h=200, rate=2.2)


@art2d.cached
def beam_art(u0, u1, c, v=2):
    """x 320 .. 960, y -28 .. 308"""
    import numpy as np
    W, H = 1280, 672
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = x / 2 + 320, y / 2 - 28
    t = np.clip((y + 28) / 310., 0, 1)
    mid, half = u0 + (u1 - u0) * t, 7 + 78 * t
    e = np.clip(1 - np.abs(x - mid) / half, 0, 1)
    a = np.clip(e * 2.2, 0, 1) * (.20 - .13 * t) * np.clip((y + 28) / 12, 0, 1) * np.clip((300 - y) / 70, 0, 1)
    im = np.zeros((H, W, 4), np.uint8)
    im[..., :3] = c
    im[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(im)


def benny(K):
    """only in the show: on his stool, a towel round his neck, and his feet do the steps of whoever fights"""
    base = dict(bt.SIT, lean=6., tilt=1., hn_at=('thigh_n', .8, .8), hf_at=('thigh_f', .85, .8), expr='listen', look=(1., .3))
    fr = [dict(base, fn=(4.4, 0.), ff=(8.0, 0.)), dict(base, fn=(7.4, -2.4), toe_n=-14., ff=(8.0, 0.), tilt=3.), dict(base, fn=(8.0, 0.), ff=(4.8, 0.), tilt=0.), dict(base, fn=(8.0, 0.), ff=(6.6, -2.4), toe_f=-12., tilt=2., expr='easy')]
    fr += [dict(base, expr='happy', tilt=-6., look=(1., -.2)), dict(base, expr='shout', tilt=-8., look=(1., -.2), hn_at=None, hn=(9., -40.), hand_n='fist')]
    bt.player(K, 'an_benny', 'benny', fr, 329, 218.6, -.66, (310, 356, 166, 222), dict(play=[0, 4, 5], look=[4, 6, 3]), True, over=dict(hat=('p_towel_neck', 'white')), dim=.60, warm=(1., .88, .9), edge=(1, '#ffc070', .9))


def build(K):
    sh = is_show(K)
    aloft(K)
    ground(K)
    curb(K)
    far_rows(K)
    west(K)
    band(K)
    curtain(K)
    podium(K)
    east(K)
    strings(K)
    front_row(K)
    fronts(K)
    if sh:
        if K.state != 'stool_empty':
            benny(K)
        beams(K)
        K.glow(640, 82, 90, '#ffd08a', .10, rim=.3)
        K.glow(640, 262, 250, '#ffe8c0', .07, rim=.5)
        K.glow(790, 140, 40, '#ffc890', .10)
        K.glow(412, 128, 36, '#ffb860', .10)
    else:
        K.glow(640, 82, 70, '#ffcf86', .08)
        K.add_ambient('dust_motes', 640, 150, w=900, h=120, rate=1.0)
    K.glow(1240, 150, 46, '#7a98f0', .10)
