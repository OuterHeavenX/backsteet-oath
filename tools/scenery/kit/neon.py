"""The Neon Mile: a wet neon night. Signs of glass tube, cinema, bars, arcade, hotel, back alleys, rooftops.

  from kit import neon as ne
  def light(K): ne.night(K)                                   # or the light of the district file
  ne.street(K)                                                # wet pavement and road that mirror the signs
  ne.cinema(K, 300, 700, 44)                                  # a whole front between two x, under roof line y 44
  ne.pizza(K, 700, 840, 60, name='SAL & DAUGHTER')            # every front: fn(K, u0, u1, top, ...), at least 110 units wide
  ne.shape(K, 'fish', 560, 96, 1.3)                           # a neon picture that moves: centre x, y on screen, height in metres
  ne.script(K, 'cocktails', 610, 140, .5, ne.CYAN)            # one-line glass lettering in any font

On the roofs the deck is flat at y 214 .. 344 and the skyline layers of the room show behind the parapet:
  ne.rooftop(K, cuts=((8, 28),)); ne.firehead(K, 18)          # tar, water, both parapets; the head of a fire escape in the cut
  ne.stairhut(K, 508); ne.watertower(K, 337); ne.skylight(K, 600); ne.pigeonloft(K, 435)
  ne.signback(K, 'STARLIGHT', 158, 74, 1.55, ne.YELLOW, sub='ARCADE')         # seen from behind; ne.fizzboard(K, 740, 960) faces us
  ne.nextroof(K, 1000, 1070, 146); ne.roofgap(K, 1070, 1164); ne.nextroof(K, 1160, 1240, 158)     # the street nine floors down between two houses

x and y are screen units, sizes are metres. Everything takes K first and registers its own flicker, anim and sway entries
under `name` (made up from place and kind when you give none). d = metres behind the pavement line, as in kit.arch.
Lamps: a sign uses one, a front three to six; `power=0` leaves the lamp out and the tubes alone still show in the wet road.
Mirror rule: a sign at screen line y shows in the road at about 435 - y, so signs between y 90 and 180 colour the ground
people fight on; signs above 90 colour nothing.
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from scn import core, geo, rig
from scn import shade as mats
from scn.all import *
from scn.shade import Sh
from . import art2d, props, street as st
from .arch import Face, R, aerial, bulbs, curtain, dish, garment, pot, pottery, roofvent, rubber, tank

MAGENTA, CYAN, YELLOW, VIOLET, WARM, RED, GREEN, ORANGE, BLUE = '#ff3fa8', '#38d8ff', '#ffd83a', '#b466ff', '#ffe0b4', '#ff3a3a', '#3af08a', '#ff8a2a', '#4a78ff'
_COL = dict(m=MAGENTA, c=CYAN, y=YELLOW, v=VIOLET, w=WARM, r=RED, g=GREEN, o=ORANGE, b=BLUE)
LOOK = dict(exposure=1.12, white=6.5, sat=1.14, contrast=1.07, lift='#0b0a20', gain='#f6fbff', shadow_tint='#3b2c86', light_tint='#ffb4dc', tint=.10,
            bloom=.62, bloom_at=1.15, ink='#120b20', haze=0.)
_V = 1                                       # change it when a drawing below changes (pictures are kept in .cache)
_BEB, _BUN, _RIG, _ALF, _LOB, _YEL, _PAC, _MARK = ('BebasNeue-Regular.ttf', 'Bungee-Regular.ttf', 'Righteous-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Lobster-Regular.ttf',
                                                   'Yellowtail-Regular.ttf', 'Pacifico-Regular.ttf', 'PermanentMarker-Regular.ttf')
_SHR = 'Shrikhand-Regular.ttf'                               # its Z cannot be taken for a 2


# ================================================================================================= night light and wet ground
def night(K, k=1., wash=(MAGENTA, CYAN, '#ffb060', VIOLET)):
    """light of the district: blue-black sky, violet haze at street level, a soft moon, and the signs across the road (wash = their colours)"""
    rig.sky('#2230a0', '#7a3f9c', '#452a5c', .80 * k)
    sun((.42, .80, -1.), 1.25 * k, '#8c9cff', 9.)
    n = max(1, round(K.W / 260))
    for i in range(n if wash else 0):
        light('AREA', (X(K.W * (i + .5) / n), -10., 3.4), 330 * k, wash[i % len(wash)], 5., (math.radians(86), 0, 0), 3.)


@mats.cached
def wetroad(c='#3b3648', rough=.30, pools=.34, crack=.5):
    """dark asphalt after rain: calm upright smears of the signs, sharp in the shallow pools (pools = 0 .. .6)"""
    s = Sh('wetroad')
    uv, base = s.uv(), lin(c)
    n, f = s.noise(uv, .7, 6, .6), s.noise(uv, 55., 2, .8)
    col = s.mix(s.smooth(n, .25, .78), [v * .80 for v in base], [v * 1.2 for v in base])
    col = s.mix(.35, col, s.times(col, s.mix(f, (.45,) * 3, (1.6,) * 3)))
    ck = s.voronoi(s.warp(uv, 1.6, .8, 5), .22, 'DISTANCE_TO_EDGE')
    crk = s.mul(s.smooth(ck, .008, .003), s.smooth(s.noise(uv, .35, 2), .46, .56))
    col = s.mix(s.mul(crk, crack), col, lin('#15111c'))
    col = s.mix(s.mul(s.inv(s.ao(.6)), .6), col, lin('#120e1a'))
    w = s.noise(s.vm('MULTIPLY', uv, (1., 1.7, 1.)), .30, 4, .52)
    pud = s.smooth(w, .99 - pools, 1.02 - pools)
    dry = s.smooth(s.noise(uv, .55, 3, .5), .40, .68)
    rg = s.mixf(pud, s.mixf(dry, rough, rough + .20), .085)
    col = s.mix(s.mul(pud, .6), col, s.times(col, (.45, .45, .55)))
    h = s.sub(s.mul(s.mul(f, .5), s.inv(pud)), crk)
    return s.pbr(col, rg, normal=s.bump(h, .22, .006), spec=.62)


@mats.cached
def wetwalk(c='#6a6276', rough=.34, w=1.15, d=3.4, pools=.26):
    """pavement slabs after rain"""
    s = Sh('wetwalk')
    uv, base = s.uv(), lin(c)
    r, joint = s.bricks(uv, w, d, .014, 0., .2)
    n, f = s.noise(uv, 1.1, 6, .65), s.noise(uv, 45., 3, .7)
    col = s.mix(r, [v * .84 for v in base], [v * 1.12 for v in base])
    col = s.mix(s.smooth(n, .3, .75), col, s.times(col, (.66, .64, .72)))
    col = s.mix(.3, col, s.times(col, s.mix(f, (.55,) * 3, (1.45,) * 3)))
    col = s.mix(s.mul(s.smooth(s.voronoi(uv, 2.3), .055, .035), .5), col, lin('#2b2434'))
    col = s.mix(s.mul(joint, .8), col, lin('#17121e'))
    col = s.mix(s.mul(s.inv(s.ao(.5)), .8), col, lin('#17101e'))
    pud = s.smooth(s.noise(s.vm('MULTIPLY', uv, (1., 1.6, 1.)), .42, 4, .5), 1. - pools, 1.03 - pools)
    rg = s.mixf(pud, s.mixf(s.smooth(n, .35, .65), rough, rough + .22), .09)
    h = s.mul(s.sub(s.mul(f, .25), joint), s.inv(pud))
    return s.pbr(s.mix(s.mul(pud, .5), col, s.times(col, (.5, .5, .6))), rg, normal=s.bump(h, .35, .010), spec=.55)


@mats.cached
def wettar(c='#39344a', rough=.40, pools=.40):
    """flat roof after rain: felt with seams, water standing on it"""
    s = Sh('wettar')
    uv, base = s.uv(), lin(c)
    _, j = s.bricks(uv, 6., .95, .02, .5, .4)
    n, f = s.noise(uv, .8, 6, .65), s.noise(uv, 70., 2, .8)
    col = s.mix(n, [v * .72 for v in base], [v * 1.3 for v in base])
    col = s.mix(.5, col, s.times(col, s.mix(f, (.5,) * 3, (1.6,) * 3)))
    col = s.mix(s.mul(j, .7), col, lin('#15111c'))
    col = s.mix(s.mul(s.inv(s.ao(.5)), .7), col, lin('#120e18'))
    pud = s.smooth(s.noise(s.vm('MULTIPLY', uv, (1., 1.8, 1.)), .33, 4, .5), .99 - pools, 1.02 - pools)
    h = s.mul(s.add(s.mul(f, .4), j), s.inv(pud))
    return s.pbr(col, s.mixf(pud, s.mixf(s.smooth(n, .3, .7), rough, rough + .3), .07), normal=s.bump(h, .4, .010), spec=.55)


def street(K, u0=None, u1=None, pools=.34, rough=.30, dashes=True, drains=(), steam=(), **k):
    """the wet street: pavement, kerb, road. drains = x of gutter drains, steam = [(x, y)] of steaming manholes; the rest goes to kit.street.pavement"""
    kerb = stone('#7d758c', rough=.5, speck=.35, blocks=(1.3, .5))
    st.pavement(K, u0, u1, k.pop('pave', None) or wetwalk(), k.pop('road', None) or wetroad(rough=rough, pools=pools), kerb, lowpave=wetwalk('#5a5268'), **k)
    if dashes:
        st.dashes(K, 299.5, u0, u1, 1.2, 26, 34, st.line_paint('#a89a86', .75))
    for u in drains:
        st.drain(K, u)
    for u, y in steam:
        st.manhole(K, u, y, steam=True)
    a, b = st.ends(K)
    K.puddle(a if u0 is None else u0, 250, (b if u1 is None else u1) - (a if u0 is None else u0), 96, .13)


# ================================================================================================= glass tube
def _lum(c):
    r, g, b = lin(c)
    return .2126 * r + .7152 * g + .0722 * b


def tube(c=MAGENTA, k=1.):
    """glowing material of neon glass in colour c, as bright as it can be without burning out to white; k = brightness"""
    return emit(c, 7. * k, round((3.05 - 1.4 * _lum(c)) * k, 2))


def bend(g, pts, c=MAGENTA, r=.017, k=1., n=6):
    """lays a glass tube through [(x, y, z)] metres into the G g"""
    g.tube(pts, r, tube(c, k), n)


def _smooth(p, closed=False, n=5):
    """curve through the points (Catmull-Rom)"""
    m, out = len(p), []
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k - 1) % m] if closed else p[min(max(i + k - 1, 0), m - 1)] for k in range(4))
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out + [out[0] if closed else tuple(p[-1])]


def _bent(p, closed=False, q=.035):
    """straight pieces with the small round corners that glass has"""
    p, out, m = list(p), [], len(p)
    for i in range(m):
        if not closed and i in (0, m - 1):
            out.append(p[i])
            continue
        a, b, c = p[i - 1], p[i], p[(i + 1) % m]
        la, lc = math.dist(a, b) or 1e-6, math.dist(c, b) or 1e-6
        ka, kc = min(q, la * .4) / la, min(q, lc * .4) / lc
        u, w = (b[0] + (a[0] - b[0]) * ka, b[1] + (a[1] - b[1]) * ka), (b[0] + (c[0] - b[0]) * kc, b[1] + (c[1] - b[1]) * kc)
        out += [u, ((u[0] + w[0]) / 4 + b[0] / 2, (u[1] + w[1]) / 4 + b[1] / 2), w]
    return out + [out[0]] if closed else out


def _path(k, d):
    """stroke -> points. s S = curve (S closed), l L = straight pieces (L closed), o = ellipse or arc (cx, cy, rx, ry, from, to)"""
    if k in 'sS':
        return _smooth(d, k == 'S')
    if k in 'lL':
        return _bent(d, k == 'L')
    cx, cy, rx, ry, a0, a1 = (*d, 0, 360) if len(d) == 4 else d
    n = max(7, int(abs(a1 - a0) / 18))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _spin(strokes, deg, cx=0., cy=0., dx=0., dy=0., k=1.):
    """the same strokes turned around (cx, cy), shifted and scaled"""
    c, n = math.cos(math.radians(deg)) * k, math.sin(math.radians(deg)) * k
    f = lambda p: (cx + dx + (p[0] - cx) * c - (p[1] - cy) * n, cy + dy + (p[0] - cx) * n + (p[1] - cy) * c)
    return [('b' if q == 'b' else 's', col, [f(p) for p in (d if q == 'b' else _path(q, d))]) for q, col, d in strokes]


# ---------------------------------------------------------------------------------------------- lettering in one line of glass
_sk = {}


def _thin(a):
    import numpy as np
    while True:
        n = 0
        for s in (0, 1):
            p = np.pad(a, 1)
            q = [p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:], p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]]
            b = sum(x.astype(np.int8) for x in q)
            t = sum(((q[i] == 0) & (q[(i + 1) % 8] == 1)).astype(np.int8) for i in range(8))
            c = ((q[0] * q[2] * q[4] == 0) & (q[2] * q[4] * q[6] == 0)) if s == 0 else ((q[0] * q[2] * q[6] == 0) & (q[0] * q[4] * q[6] == 0))
            d = (a == 1) & (b >= 2) & (b <= 6) & (t == 1) & c
            n += int(d.sum())
            a[d] = 0
        if not n:
            return a


def _trace(S):
    """pixels -> [(line, open end a, open end b)]"""
    def near(p):
        x, y = p
        o = [q for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in S]
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if (x + dx, y + dy) in S and (x + dx, y) not in S and (x, y + dy) not in S:
                o.append((x + dx, y + dy))
        return o
    N = {p: near(p) for p in S}
    out, seen = [], set()
    for p in sorted(S):
        if len(N[p]) == 2:
            continue
        for q in N[p]:
            if (p, q) in seen:
                continue
            ln, a, b = [p, q], p, q
            while len(N[b]) == 2:
                c = N[b][0] if N[b][0] != a else N[b][1]
                ln.append(c)
                a, b = b, c
            seen |= {(p, q), (ln[-1], ln[-2])}
            out.append((ln, len(N[p]) == 1, len(N[b]) == 1))
    used = {q for ln, *_ in out for q in ln}
    for p in sorted(S):                                       # closed rings
        if p in used or len(N[p]) != 2:
            continue
        ln, a, b = [p], p, N[p][0]
        while b != p:
            ln.append(b)
            c = N[b][0] if N[b][0] != a else N[b][1]
            a, b = b, c
        used |= set(ln)
        out.append((ln + [p], False, False))
    return out


def _skeleton(t, font_):
    """centre lines of the letters as [[(x, y), ...], ...], capital height = 1, y up from the middle, x around 0; and the width"""
    import numpy as np
    key = (t, font_)
    if key in _sk:
        return _sk[key]
    size = 110
    fo = art2d.font(font_, size)
    cap = fo.getbbox('H')
    ch, base = cap[3] - cap[1], cap[3]
    b = fo.getbbox(t)
    pad = 8
    im = Image.new('L', (b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2), 0)
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), t, font=fo, fill=255)
    a = (np.asarray(im) > 127).astype(np.uint8)
    area = int(a.sum())
    a = _thin(a.copy())
    S = {(int(x), int(y)) for y, x in zip(*np.nonzero(a))}
    wide = area / max(1, len(S))                              # width of a pen stroke
    for _ in range(2):                                        # cut the little spurs that thinning leaves at corners
        for ln, e0, e1 in _trace(S):
            if e0 != e1 and len(ln) < wide * .75:
                S -= set(ln[:-1] if e0 else ln[1:])
    out = []
    for x, y in S:                                            # the dot of an i, a full stop
        if sum((x + i, y + j) in S for i in (-1, 0, 1) for j in (-1, 0, 1)) <= 2 and (x - 1, y) not in S and (x - 1, y - 1) not in S and (x, y - 1) not in S and (x + 1, y - 1) not in S:
            out.append([((x + q - pad + b[0]) / ch, (base - (y - pad + b[1])) / ch - .5) for q in (-wide * .3, wide * .3)])
    for ln, e0, e1 in _trace(S):
        if len(ln) < 3:
            continue
        p = np.array(ln, float)
        ring = ln[0] == ln[-1]
        for _ in range(7):
            q = p.copy()
            q[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
            if ring:
                q[0] = q[-1] = (p[-2] + 2 * p[0] + p[1]) / 4
            p = q
        if e0 and len(p) > 5:                                 # out to where the pen stroke really ends
            v = p[0] - p[4]
            p = np.vstack([p[0] + v / (np.hypot(*v) or 1) * wide * .32, p])
        if e1 and len(p) > 5:
            v = p[-1] - p[-5]
            p = np.vstack([p, p[-1] + v / (np.hypot(*v) or 1) * wide * .32])
        k = max(1, round(len(p) / max(2, len(p) / 4.)))
        q = [tuple(v) for v in p[:-1:k]] + [tuple(p[-1])]
        out.append([((x - pad + b[0]) / ch, (base - (y - pad + b[1])) / ch - .5) for x, y in q])
    xs = [x for ln in out for x, _ in ln]
    c, w = (min(xs) + max(xs)) / 2, max(xs) - min(xs)
    _sk[key] = [[(x - c, y) for x, y in ln] for ln in out], w
    return _sk[key]


# ================================================================================================= neon pictures
def _die(cx, cy, rot, n, c='w', s=.19):
    pip = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
           6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}[n]
    q = [('L', c, [(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)])] + [('o', 'm', (cx + x * s * .52, cy + y * s * .52, .026, .026)) for x, y in pip]
    return _spin(q, rot, cx, cy)


def _burst(x, y, r0, r1, c, a0=0, a1=360, n=8):
    return [('l', c, [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for r in (r0, r1)]) for a in (a0 + (a1 - a0) * i / (n - (abs(a1 - a0) < 360)) for i in range(n))]


def _wisp(x, y, h, c, w=.05, up=1):
    return ('s', c, [(x, y), (x + w * up, y + h * .25), (x, y + h * .5), (x - w * up, y + h * .75), (x, y + h)])


def _star(cx, cy, r0, r1, c, rot=0, n=5):
    return ('L', c, [(cx + (r1 if k % 2 else r0) * math.sin(math.radians(rot) + k * math.pi / n), cy + (r1 if k % 2 else r0) * math.cos(math.radians(rot) + k * math.pi / n)) for k in range(2 * n)])


def _zed(x, y, s, c):
    return ('l', c, [(x - s, y + s), (x + s, y + s), (x - s, y - s), (x + s, y - s)])


def _note(x, y, c, two=False, s=1.):
    q = [('o', c, (x, y, .055 * s, .042 * s)), ('l', c, [(x + .055 * s, y), (x + .055 * s, y + .24 * s), (x + .15 * s, y + .17 * s)])]
    if two:
        q = [('o', c, (x, y, .05 * s, .04 * s)), ('o', c, (x + .20 * s, y + .03 * s, .05 * s, .04 * s)), ('l', c, [(x + .05 * s, y), (x + .05 * s, y + .23 * s), (x + .25 * s, y + .27 * s), (x + .25 * s, y + .03 * s)])]
    return q


def _drawings():
    """kind: (always lit, [group, ...], [which groups are lit in each picture], seconds for one round, share of the first picture)"""
    D = {}
    tail = [[(-.10, .16), (-.22, .08), (-.33, -.02)], [(-.36, -.05), (-.46, -.16), (-.54, -.28)], [(-.56, -.31), (-.61, -.40), (-.64, -.48)]]
    D['star'] = ([_star(.20, .14, .34, .145, 'y', 12)],
                 [[('s', c, [(x + dx * k, y + dy * k) for k, (x, y) in enumerate(p)]) for c, ox, oy, dx, dy in (('m', 0, 0, 0, 0), ('c', .05, -.12, .01, 0), ('v', -.03, .11, -.02, .01))
                   for p in [[(x + ox, y + oy) for x, y in t]]] for t in tail], [(0,), (0, 1), (0, 1, 2)], 1.2, 0)
    fish = [('S', 'o', [(.50, -.02), (.40, .12), (.20, .24), (-.04, .25), (-.24, .12), (-.34, 0), (-.24, -.13), (-.04, -.24), (.20, -.23), (.40, -.13)]), ('o', 'w', (.32, .06, .04, .04))]
    fish += [('s', 'y', [(.20, .20), (.13, .02), (.19, -.18)]), ('s', 'y', [(.02, .16), (-.03, .06), (.03, -.02)]), ('s', 'y', [(.02, .0), (-.04, -.08), (.02, -.17)]), ('s', 'y', [(-.12, .11), (-.17, .01), (-.12, -.09)]),
             ('s', 'c', [(.10, .27), (-.02, .42), (-.16, .40), (-.12, .22)]), ('s', 'c', [(.06, -.25), (-.04, -.38), (-.14, -.36), (-.10, -.22)])]
    D['fish'] = (fish, [[('s', 'm', [(-.35, .01), (-.48, .20), (-.64, .33), (-.55, .06), (-.62, -.10), (-.48, -.08), (-.35, -.01)]), ('o', 'c', (.60, .10, .028, .028)), ('o', 'c', (.67, .24, .045, .045))],
                        [('s', 'm', [(-.35, .01), (-.48, .10), (-.62, .12), (-.55, -.06), (-.64, -.32), (-.48, -.20), (-.35, -.01)]), ('o', 'c', (.62, .17, .038, .038)), ('o', 'c', (.70, .36, .055, .055))]], [(0,), (1,)], .8, .5)
    shk = [('L', 'm', [(-.10, -.18), (.10, -.18), (.13, .10), (-.13, .10)]), ('l', 'm', [(-.12, .12), (-.07, .22), (.07, .22), (.12, .12)]), ('o', 'm', (0, .255, .032, .03))]
    D['cocktail'] = ([('L', 'c', [(-.34, .06), (.34, .06), (0, -.24)]), ('l', 'c', [(0, -.25), (0, -.46)]), ('s', 'c', [(-.18, -.49), (0, -.455), (.18, -.49)]), ('o', 'g', (.07, -.03, .052, .046)), ('l', 'w', [(-.02, -.10), (.24, .17)]),
                     ('s', 'y', [(-.20, -.02), (-.10, .0), (0, -.02), (.02, -.02)])],
                    [_spin(shk, 12, dx=-.42, dy=.27), _spin(shk, -118, dx=-.26, dy=.40) + [('s', 'y', [(-.02, .30), (.03, .22), (.02, .10)]), ('l', 'y', [(.05, .27), (.08, .20)]), ('l', 'y', [(-.05, .20), (-.06, .13)])]], [(0,), (1,)], 1.9, .5)
    D['dice'] = ([], [_die(-.30, -.20, 9, 3) + _die(.24, -.26, -12, 4, 'c'), _die(-.24, .22, 48, 5) + _die(.34, .16, -38, 2, 'c') + [('s', 'y', [(-.56, .08), (-.52, .30), (-.36, .46)]), ('s', 'y', [(.08, .34), (.24, .44), (.42, .43)])],
                      _die(-.20, -.24, -14, 6) + _die(.36, -.21, 16, 5, 'c')], [(0,), (1,), (2,)], 2.1, 0)
    foot = [('s', 'm', [(-.33, .16), (-.36, -.02), (-.35, -.13), (-.33, -.30), (-.32, -.45)]), ('l', 'm', [(-.32, -.45), (-.25, -.45), (-.22, -.22)]), ('s', 'm', [(-.22, -.22), (-.08, -.16), (.05, -.32), (.16, -.44), (.34, -.45), (.52, -.44)]),
            ('s', 'm', [(.52, -.44), (.51, -.36), (.38, -.30), (.24, -.18), (.12, -.04)]), ('s', 'm', [(.12, -.04), (.02, -.15), (-.14, -.09), (-.33, -.05)]), ('s', 'y', [(-.35, .12), (-.22, .07), (-.09, .13)])]
    D['shoe'] = ([('s', 'v', [(-.42, .50), (-.40, .36), (-.34, .18)]), ('s', 'v', [(-.05, .50), (-.10, .32), (-.09, .14), (.02, .04), (.11, -.02)])],
                 [foot + [('l', 'y', [(.60, -.34), (.72, -.28)]), ('l', 'y', [(.61, -.45), (.75, -.46)]), ('l', 'y', [(.36, -.51), (.38, -.58)]), ('l', 'y', [(.52, -.51), (.57, -.58)])], _spin(foot, 15, -.30, -.40, .01, .01)], [(0,), (1,)], .7, .55)
    D['sax'] = ([('S', 'y', [(-.44, .39), (-.30, .47), (-.13, .45), (-.06, .32), (-.02, .06), (.03, -.18), (.12, -.27), (.20, -.20), (.22, -.04), (.17, .12), (.32, .16), (.50, .12), (.41, -.06), (.38, -.24), (.28, -.42), (.12, -.49), (-.04, -.42), (-.12, -.24), (-.17, .02), (-.20, .26), (-.26, .37), (-.36, .35)]),
                 ('o', 'c', (-.09, .16, .030, .030)), ('o', 'c', (-.07, .05, .030, .030)), ('o', 'c', (-.05, -.06, .030, .030)), ('o', 'c', (-.01, -.18, .030, .030)), ('s', 'c', [(.04, -.34), (.13, -.39), (.23, -.33)])],
                [_note(.30, .30, 'm') + _note(.56, .32, 'c', s=.8), _note(.40, .38, 'm', True) + _note(.18, .28, 'c', s=.8)], [(0,), (1,)], 1.1, .5)
    D['slice'] = ([('l', 'y', [(-.34, .20), (0, -.42), (.34, .20)]), ('S', 'o', [(-.42, .22), (-.38, .34), (-.18, .40), (.18, .40), (.38, .34), (.42, .22), (.20, .20), (0, .19), (-.20, .20)]),
                   ('o', 'r', (-.13, .06, .085, .078)), ('o', 'r', (.15, .02, .075, .070)), ('o', 'r', (.01, -.17, .062, .058))],
                  [[_wisp(-.18, .46, .20, 'w'), _wisp(.02, .46, .24, 'w'), _wisp(.22, .46, .20, 'w')], [_wisp(-.18, .46, .22, 'w', up=-1), _wisp(.02, .46, .20, 'w', up=-1), _wisp(.22, .46, .22, 'w', up=-1), ('s', 'y', [(.11, -.20), (.12, -.30), (.13, -.36)]), ('s', 'y', [(-.05, -.32), (-.05, -.44), (-.04, -.50)])]], [(0,), (1,)], 1.2, .5)
    D['bowl'] = ([('L', 'r', [(-.46, .02), (.46, .02), (.40, -.10), (-.40, -.10)]), ('s', 'r', [(-.38, -.11), (-.30, -.30), (-.13, -.42), (.13, -.42), (.30, -.30), (.38, -.11)]), ('l', 'r', [(-.14, -.44), (-.12, -.49), (.12, -.49), (.14, -.44)]),
                  ('l', 'w', [(.02, .08), (.52, .46)]), ('l', 'w', [(.10, .06), (.58, .38)]), ('s', 'y', [(-.36, .05), (-.28, .13), (-.18, .05), (-.08, .13), (.02, .05), (.10, .12), (.20, .05)])],
                 [[_wisp(-.30, .20, .28, 'c'), _wisp(-.14, .20, .32, 'c'), _wisp(.02, .22, .28, 'c')], [_wisp(-.30, .20, .28, 'c', up=-1), _wisp(-.14, .20, .32, 'c', up=-1), _wisp(.02, .22, .28, 'c', up=-1)]], [(0,), (1,)], 1.3, .5)
    hrt = lambda k, c: ('S', c, [(x * k, y * k + .02) for x, y in [(0, .18), (.10, .32), (.27, .34), (.40, .20), (.36, 0), (.20, -.20), (.02, -.40), (0, -.41), (-.02, -.40), (-.20, -.20), (-.36, 0), (-.40, .20), (-.27, .34), (-.10, .32)]])
    D['heart'] = ([('l', 'y', [(-.62, -.34), (-.34, -.18)]), ('l', 'y', [(.32, .19), (.62, .36)]), ('l', 'y', [(.62, .36), (.50, .40)]), ('l', 'y', [(.62, .36), (.60, .23)]), ('l', 'y', [(-.62, -.34), (-.70, -.28)]), ('l', 'y', [(-.55, -.30), (-.63, -.24)])],
                  [[hrt(1., 'r')], [hrt(.72, 'm')]], [(0,), (0, 1)], 1.0, .6)
    D['bolt'] = ([('L', 'y', [(.10, .50), (-.24, -.04), (-.02, -.04), (-.12, -.50), (.26, .10), (.03, .10), (.22, .50)])], [_burst(0, 0, .36, .46, 'c', 20, 380, 7), _burst(0, 0, .42, .56, 'm', 45, 405, 7)], [(0,), (1,)], .5, .5)
    D['cat'] = ([('s', 'm', [(-.13, .10), (-.18, .22), (-.16, .33), (-.17, .48), (-.07, .39), (.07, .39), (.17, .48), (.16, .33), (.18, .22), (.13, .10), (0, .05), (-.13, .10)]), ('s', 'm', [(-.13, .08), (-.25, -.10), (-.28, -.34), (-.20, -.47), (0, -.49), (.20, -.47), (.28, -.34), (.25, -.10), (.13, .08)]),
                 ('s', 'm', [(-.06, -.47), (-.05, -.30), (-.08, -.20)]), ('s', 'm', [(.06, -.47), (.05, -.30), (.08, -.20)]), ('l', 'w', [(-.10, .16), (-.30, .20)]), ('l', 'w', [(-.10, .13), (-.29, .11)]), ('l', 'w', [(.10, .16), (.30, .20)]), ('l', 'w', [(.10, .13), (.29, .11)]), ('l', 'r', [(-.025, .19), (.025, .19), (0, .165), (-.025, .19)])],
                [[('o', 'g', (-.075, .265, .035, .042)), ('o', 'g', (.075, .265, .035, .042)), ('s', 'm', [(.25, -.42), (.42, -.44), (.52, -.30), (.46, -.12), (.54, .02)])], [('o', 'g', (-.075, .265, .035, .012)), ('o', 'g', (.075, .265, .035, .012)), ('s', 'm', [(.25, -.42), (.44, -.48), (.62, -.42), (.70, -.26), (.66, -.12)])]], [(0,), (1,)], 1.6, .6)
    out = [(.02 + .44 * math.cos(math.radians(a)), .44 * math.sin(math.radians(a))) for a in range(60, 301, 30)]
    inn = [(.18 + .36 * math.cos(math.radians(a)), .33 * math.sin(math.radians(a))) for a in range(258, 101, -26)]
    D['moon'] = ([('S', 'y', out + inn), ('s', 'w', [(-.30, .10), (-.25, .05), (-.19, .09)]), ('s', 'w', [(-.27, -.14), (-.19, -.20), (-.10, -.15)])], [[_zed(.10, .06, .045, 'c')], [_zed(.26, .20, .065, 'c')], [_zed(.46, .38, .085, 'c')]], [(0,), (0, 1), (0, 1, 2)], 2.4, 0)
    pls = lambda a, b, c: ('L', c, [(-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b)])
    D['cross'] = ([], [[pls(.075, .25, 'g')], [pls(.12, .37, 'g')], [pls(.165, .49, 'g')]], [(0, 1, 2), (0,), (0, 1)], 1.5, 0)
    D['record'] = ([('o', 'c', (0, 0, .46, .46)), ('o', 'm', (0, 0, .15, .15)), ('o', 'y', (0, 0, .03, .03)), ('s', 'w', [(.56, .42), (.60, .24), (.52, .04), (.34, -.12), (.26, -.16)])],
                   [[('o', 'v', (0, 0, r, r, a + q, a + q + 48)) for r in (.25, .35) for q in (0, 180)] for a in (20, 80, 140)], [(0,), (1,), (2,)], .9, 0)
    D['mug'] = ([('l', 'y', [(-.30, .14), (-.26, -.46), (.20, -.46), (.24, .14)]), ('s', 'y', [(.24, .06), (.44, .06), (.48, -.12), (.40, -.30), (.21, -.30)]), ('l', 'y', [(-.12, .02), (-.11, -.34)]), ('l', 'y', [(.05, .02), (.04, -.34)]),
                 ('S', 'w', [(-.34, .14), (-.40, .26), (-.28, .34), (-.20, .44), (-.04, .40), (.10, .46), (.20, .36), (.32, .30), (.28, .16), (.12, .20), (-.02, .14), (-.18, .20)])],
                [[('o', 'w', (-.19, -.14, .022, .022)), ('o', 'w', (-.03, -.26, .022, .022)), ('o', 'w', (.13, -.08, .022, .022))], [('o', 'w', (-.19, -.02, .022, .022)), ('o', 'w', (-.03, -.10, .022, .022)), ('o', 'w', (.13, -.30, .022, .022)), ('s', 'w', [(-.38, .18), (-.42, .02), (-.39, -.10)])]], [(0,), (1,)], 1.1, .5)
    D['cup'] = ([('s', 'w', [(-.34, .06), (-.32, -.16), (-.20, -.36), (0, -.40), (.16, -.36), (.27, -.16), (.29, .06)]), ('o', 'w', (-.025, .06, .315, .05)), ('s', 'w', [(.29, .02), (.44, .04), (.46, -.12), (.36, -.22), (.25, -.20)]), ('s', 'm', [(-.44, -.42), (-.20, -.50), (.16, -.50), (.40, -.42)])],
                [[_wisp(-.16, .16, .32, 'o'), _wisp(.02, .16, .36, 'o'), _wisp(.18, .16, .30, 'o')], [_wisp(-.16, .16, .32, 'o', up=-1), _wisp(.02, .16, .36, 'o', up=-1), _wisp(.18, .16, .30, 'o', up=-1)]], [(0,), (1,)], 1.4, .5)
    wing = lambda s, q: [('s', 'c', [(s * .08, -.10 + .02 * k), (s * (.24 + .03 * k), (.10 + .16 * k) * q - .06), (s * (.46 + .05 * k), (.14 + .22 * k) * q - .06), (s * (.36 + .05 * k), (.0 + .17 * k) * q - .12), (s * .14, -.22 + .05 * k)]) for k in range(3)]
    D['wings'] = ([('o', 'y', (0, .38, .22, .07)), ('s', 'm', [(0, .16), (-.09, .02), (-.05, -.22), (0, -.42), (.05, -.22), (.09, .02), (0, .16)])], [wing(-1, 1.) + wing(1, 1.), wing(-1, .45) + wing(1, .45)], [(0,), (1,)], .9, .5)
    D['eye'] = ([('s', 'c', [(-.62, 0), (-.30, -.22), (0, -.28), (.30, -.22), (.62, 0)])], [[('s', 'c', [(-.62, 0), (-.30, .24), (0, .31), (.30, .24), (.62, 0)]), ('o', 'm', (0, 0, .20, .21)), ('o', 'y', (0, 0, .08, .09))] + [('l', 'c', [(x, y), (x * 1.2, y + .15)]) for x, y in ((-.36, .24), (-.13, .33), (.13, .33), (.36, .24))],
                                                                                         [('s', 'c', [(-.62, 0), (-.30, -.14), (0, -.19), (.30, -.14), (.62, 0)]), ('l', 'c', [(-.36, -.26), (-.43, -.40)]), ('l', 'c', [(-.13, -.33), (-.16, -.48)]), ('l', 'c', [(.13, -.33), (.16, -.48)]), ('l', 'c', [(.36, -.26), (.43, -.40)])]], [(0,), (1,)], 2.6, .84)
    D['balls'] = ([('l', 'w', [(-.40, .30), (.40, .30)]), ('l', 'w', [(0, .48), (0, .08)]), ('l', 'w', [(-.32, .30), (-.32, .18)]), ('l', 'w', [(.32, .30), (.32, .18)])], [[('o', 'y', (-.32, .03, .15, .15))], [('o', 'y', (0, -.24, .17, .17))], [('o', 'y', (.32, .03, .15, .15))]], [(0, 1, 2), (0,), (1,), (2,)], 2., 0)
    glv = [('S', 'r', [(-.30, .16), (-.12, .22), (.10, .30), (.32, .24), (.40, .04), (.34, -.16), (.14, -.24), (-.08, -.20), (-.30, -.17)]), ('s', 'r', [(-.08, .02), (.06, .12), (.20, .08), (.16, -.04), (.02, -.06)]), ('L', 'w', [(-.46, .18), (-.31, .18), (-.31, -.19), (-.46, -.19)])]
    D['glove'] = ([('l', 'v', [(-.84, .10), (-.72, .10)]), ('l', 'v', [(-.84, -.10), (-.72, -.10)])], [_spin(glv, 0, dx=-.24), _spin(glv, 0, dx=.10) + _burst(.62, .03, .06, .17, 'y', 0, 360, 8) + [('l', 'v', [(-.60, .10), (-.42, .10)]), ('l', 'v', [(-.60, -.10), (-.42, -.10)])]], [(0,), (1,)], .9, .55)
    D['cigarette'] = ([('L', 'w', [(-.10, -.20), (.34, -.02), (.30, .08), (-.14, -.10)]), ('L', 'o', [(-.42, -.33), (-.13, -.21), (-.17, -.11), (-.46, -.23)]), ('l', 'r', [(.36, -.01), (.42, .02), (.39, .11), (.32, .09)])],
                      [[('o', 'v', (.44, .24, .07, .05))], [('o', 'v', (.34, .38, .10, .065))], [('o', 'v', (.14, .50, .13, .08))]], [(0,), (0, 1), (1, 2), (2,)], 2.4, 0)
    D['crown'] = ([('L', 'y', [(-.40, -.26), (-.48, .22), (-.24, -.02), (0, .36), (.24, -.02), (.48, .22), (.40, -.26)]), ('l', 'y', [(-.39, -.35), (.39, -.35)])], [[('o', 'm', (-.48, .28, .045, .045)), ('o', 'm', (.48, .28, .045, .045)), ('o', 'c', (0, -.14, .06, .06))], [('o', 'm', (0, .43, .055, .055)), ('o', 'c', (-.22, -.16, .045, .045)), ('o', 'c', (.22, -.16, .045, .045))]], [(0,), (1,)], .9, .5)
    leaf_ = lambda q: [('s', 'g', [(-.02, .20), (sx * .16, .32 + q * .02), (sx * .34, .28 - q * .05), (sx * .46, .10 - q * .10)]) for sx in (-1, 1)] + [('s', 'g', [(-.02, .20), (sx * .12, .22), (sx * .24, .12 - q * .03), (sx * .28, -.02 - q * .06)]) for sx in (-1, 1)] + [('s', 'g', [(-.02, .20), (.03 + .05 * q, .36), (.12 + .10 * q, .46)])]
    D['palm'] = ([('s', 'o', [(-.06, .18), (-.02, -.06), (.06, -.42)]), ('s', 'o', [(.0, .18), (.05, -.06), (.15, -.42)]), ('s', 'y', [(-.36, -.44), (-.16, -.47), (.10, -.44), (.40, -.47)])], [leaf_(0), leaf_(1)], [(0,), (1,)], 1.8, .5)
    pig = lambda dy, dx: [('s', 'v', [(.02, .12), (.10 + dx * .4, .26 + dy * .6), (.16 + dx, .34 + dy), (.28 + dx, .36 + dy), (.32 + dx, .27 + dy), (.24 + dx * .8, .18 + dy * .8), (.26, .02)]), ('l', 'o', [(.32 + dx, .30 + dy), (.42 + dx * 1.2, .25 + dy), (.31 + dx, .25 + dy)]), ('o', 'w', (.24 + dx, .30 + dy, .018, .018))]
    D['pigeon'] = ([('s', 'v', [(.26, .02), (.22, -.16), (.04, -.26), (-.18, -.20), (-.40, -.06), (-.58, .04), (-.50, .10), (-.30, .08), (-.12, .14), (.02, .12)]), ('s', 'c', [(.08, .02), (-.08, .05), (-.30, -.04), (-.12, -.12), (.04, -.10), (.08, .02)]), ('l', 'o', [(.02, -.26), (.03, -.42), (.12, -.44)]), ('l', 'o', [(-.08, -.25), (-.08, -.42), (.01, -.44)])],
                   [pig(0, 0), pig(-.47, .14) + [('l', 'y', [(.62, -.42), (.66, -.42)]), ('l', 'y', [(.70, -.36), (.74, -.33)])]], [(0,), (1,)], .8, .6)
    return D


_drawn = {}
SHAPES = ('star', 'fish', 'cocktail', 'dice', 'shoe', 'sax', 'slice', 'bowl', 'heart', 'bolt', 'cat', 'moon', 'cross', 'record', 'mug', 'cup', 'wings', 'eye', 'balls', 'glove', 'cigarette', 'crown', 'palm', 'pigeon')


# ---------------------------------------------------------------------------------------------- what every sign needs
def _name(kind, u):
    """a name nobody else has taken in this room"""
    used = {q['name'] for q in core.K.flickers + core.K.anims + core.K.sprites}
    n = '%s%d' % (''.join(ch for ch in kind.lower() if ch.isalnum())[:8], round(u))
    while any(q.startswith(n) for q in used):
        n += 'b'
    return n


def turns(K, name, groups, pics, period=1.6, duty=.5, pad=3., region=None):
    """pictures that take turns: groups = lists of objects (from grab), pics = which groups are lit in picture 0, 1, 2 ..; picture 0 is in the still.
    Two pictures blink (duty = share of the first), more run round once per period"""
    sw = [geo.switch(o) for o in groups]

    def show(p):
        for i, (off, on) in enumerate(sw):
            (on if i in p else off)()
    region = region or geo.bounds([o for q in groups for o in q], pad)
    n = len(pics)
    for k in range(1, n):
        more = dict(period=period, duty=duty) if n == 2 else dict(period=period, step=k, steps=n)
        K.flickers.append(dict(name=f'{name}_{k}', region=region, off=lambda p=pics[k]: show(p), on=lambda: show(pics[0]), pattern='blink' if n == 2 else 'chase', more=more))
    show(pics[0])


def _lamp(x, y, z, power, c, size=.22):
    """light of a sign: on the wall behind it and down on the pavement"""
    if power:
        light('POINT', (x, y, z), power, c, size)


def _halo(K, u, y, r, c, e, link_=None):
    if e:
        K.glow(u, y, r, c, e, rim=.5, **(dict(link=link_) if link_ else {}))


def _can(g, x0, x1, z0, z1, y0, y1, bg, rim=None, t=.035):
    """sign box: enamel face, folded rim"""
    g.box(x0, x1, y0, y1, z0, z1, paint(bg, .35, .25, .45, under='#2a2430'))
    if rim:
        m = chrome() if rim == 'chrome' else brass() if rim == 'brass' else paint(rim, .35, .2, .35)
        for a, b, c, e in ((x0 - t, x1 + t, z1, z1 + t), (x0 - t, x1 + t, z0 - t, z0), (x0 - t, x0, z0, z1), (x1, x1 + t, z0, z1)):
            g.box(a, b, y0 - .03, y1, c, e, m)


@mats.cached
def _shine(c, e):
    """light on the front side only, black from behind"""
    s = Sh('shine')
    bk = s.n('ShaderNodeNewGeometry').outputs['Backfacing']
    nd = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': s.mul(e, s.inv(bk))})
    s.t.links.new(nd.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    s.m['glow'] = c
    return s.m


def glare(K, u0, u1, y0, y1, c='#ffc890', e=2.4, d=.07):
    """light that only the wet ground shows: put it over a lit window or letter board (screen box u0..u1, y0..y1) so that the road mirrors it. Costs nothing.
    Behind a pane (d = .07), never in front of one"""
    g = G('glare noink')
    g.quad(X(u0), X(u1), Z(y1, d), Z(y0, d), d, _shine(c, e))
    o = g.build()
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    return o


def shape(K, kind, u, y, h=1.2, d=0., out=.14, back='tin', colors=None, power=60, name=None, period=None, r=None, flip=False, glow=.12, bg='#1e1834', rim=None):
    """neon picture that moves (kind: one of SHAPES); centre u, y on screen, h = height in metres.
    back: tin (painted metal behind the tubes), box or disc (sign box in colour bg), chain (hangs behind a window), None.
    colors = {'m': CYAN} swaps a colour (m c y v w r g o b); power = its lamp, 0 = none; flip = mirrored"""
    if not _drawn:
        _drawn.update(_drawings())
    base, groups, pics, per, duty = _drawn[kind]
    x, yy, sx, col = X(u), d - out, -1 if flip else 1, {**_COL, **(colors or {})}
    z, r = Z(y, yy), r or max(.012, h * .0165)
    P = lambda a, b, dy=0.: (x + sx * a * h, yy + dy, z + b * h)

    def lay(strokes, dy):
        with grab() as o:
            g = G('neon ' + kind)
            for q, c, p in strokes:
                g.tube([P(a, b, dy) for a, b in _path(q, p)], r, tube(col[c]), 6)
            g.build()
        return o
    lay(base, 0.)
    obs = [lay(q, .010 * (i + 1)) for i, q in enumerate(groups)]
    turns(K, name or _name(kind, u), obs, pics, period or per, duty)
    pts = [p for q in (base, *groups) for k, _, dd in q for p in _path(k, dd)]
    a0, a1, b0, b1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    if flip:
        a0, a1 = -a1, -a0
    g = G('sign')
    if back in ('box', 'disc'):
        if back == 'box':
            _can(g, x + a0 * h - .12, x + a1 * h + .12, z + b0 * h - .12, z + b1 * h + .12, yy + .06, min(d, yy + .26), bg, rim or 'chrome')
        else:
            q = max(a1 - a0, b1 - b0) * h / 2 + .10
            cx, cz = x + (a0 + a1) / 2 * h, z + (b0 + b1) / 2 * h
            g.lathe([(q, .22), (q, .05), (q - .03, .03), (q - .05, .06), (0, .06)], cx, yy, cz, paint(bg, .35, .25, .4), 36, 'y')
            g.ring(cx, 0, cz, q - .03, q + .02, yy + .02, yy + .10, chrome() if not rim else paint(rim, .35, .2, .3), 36)
    elif back == 'tin':
        for q, c, p in [s for s in base + [w for gr in groups[:1] for w in gr] if s[0] in 'SLo']:
            w = _path(q, p)[:-1]
            if max(a for a, _ in w) - min(a for a, _ in w) < .16:
                continue
            w = [(P(a, b)[0], P(a, b)[2]) for a, b in w]
            if sum(p1[0] * p2[1] - p2[0] * p1[1] for p1, p2 in zip(w, w[1:] + w[:1])) < 0:
                w = w[::-1]
            g.slab(w, yy + .045 + .004 * len(g.f) / 60, yy + .075, paint(shade(col[c], -.72), .5, .3, .4, under='#2a2430'))
        for q in (.28, .72):
            zz = z + (b0 + (b1 - b0) * q) * h
            g.box(x + (a0 * .7 + a1 * .3) * h, x + (a0 * .3 + a1 * .7) * h, yy + .075, yy + .095, zz - .02, zz + .02, iron())
            g.box(x + (a0 + a1) / 2 * h - .03, x + (a0 + a1) / 2 * h + .03, yy + .09, d, zz - .03, zz + .03, iron())
    elif back == 'chain':
        for a in (a0 * .5 + a1 * .5 - .22, a0 * .5 + a1 * .5 + .22):
            g.tube([(x + a * h, yy + .02, z + b1 * h * .8), (x + a * h, yy + .02, z + b1 * h + .6)], .006, iron(), 4)
    g.build()
    c = col[(base or groups[0])[0][1]]
    _lamp(x + (a0 + a1) / 2 * h, yy - .42, z, power, c)
    _halo(K, u, y, 26 + 30 * h, c, glow)
    return a0 * h + x, a1 * h + x, b0 * h + z, b1 * h + z


def script(K, label, u, y, h=.42, c=MAGENTA, font=_YEL, d=0., out=.10, width=None, back='letters', bg='#1a1530', power=45, buzz=(9, 30), dead=(), name=None, r=None, under=None, glow=.10, rise=0., bright=1.):
    """lettering bent from one line of glass; h = capital height in metres, width = widest it may get, rise = metres it climbs to the right.
    back: letters (dark tin behind the glass), board (enamel board in bg), chain (hangs behind a window), None. c may be a list: one colour per letter.
    dead = numbers of letters that are out; buzz = seconds between stutters or None; under = colour of a swash below. Good fonts: Yellowtail, Pacifico, Lobster, BebasNeue, Righteous, PoiretOne, Federo"""
    ln, w = _skeleton(label, font)
    if width and w * h > width:
        h = width / w
    x, yy = X(u), d - out
    z, r = Z(y, yy), r or max(.0095, min(.024, h * .042))
    fo = art2d.font(font, 110)
    tot = fo.getlength(label)
    edge = [(fo.getlength(label[:i + 1]) / tot - .5) * w for i in range(len(label))]
    which = lambda p: next((i for i, e in enumerate(edge) if sum(q[0] for q in p) / len(p) <= e), len(label) - 1)
    cs = [c] if isinstance(c, str) else list(c)
    lit, out_, g = G('neon script'), G('neon dead'), G('sign')
    for p in ln:
        i = which(p) if len(cs) > 1 or dead else 0
        q = [(x + a * h, yy, z + b * h + rise * a / w) for a, b in p]
        (out_ if i in dead else lit).tube(q, r, tube(cs[i % len(cs)], bright), 6)
        if back == 'letters':
            g.tube([(a, b + r * 1.6 + .022, e) for a, b, e in q], r * 2.3, paint(shade(cs[i % len(cs)], -.78), .5, .25, .4, under='#2a2430'), 6)
    if under:
        q = [(x + w * h * (.5 - t), yy, z - h * (.70 + .10 * math.sin(t * 5.4)) - rise * (t - .5)) for t in (k / 14 for k in range(15))]
        lit.tube(q, r, tube(under), 6)
        if back == 'letters':
            g.tube([(a, b + r * 1.6 + .022, e) for a, b, e in q], r * 2.3, paint(shade(under, -.78), .5, .25, .4, under='#2a2430'), 6)
    hw = w * h / 2
    if back == 'board':
        _can(g, x - hw - h * .35, x + hw + h * .35, z - h * (.85 if not under else 1.05), z + h * .85, yy + .05, min(d + .0, yy + .2), bg, 'chrome')
    elif back == 'chain':
        for a in (-hw * .8, hw * .8):
            g.tube([(x + a, yy + .02, z + h * .4), (x + a, yy + .02, z + h * .5 + .5)], .005, iron(), 4)
    g.build()
    nm = name or _name(label, u)
    with grab() as o:
        lit.build()
        _lamp(x, yy - .34, z, power, cs[0], .16)
    if buzz:
        b = geo.bounds([q for q in o if q.type != 'LIGHT'], 8 + power * .35)
        K.flicker(nm, b, o, 'buzz', every=list(buzz))
    if dead:
        with grab() as o2:
            out_.build()
        turns(K, nm + 'dead', [o2, []], [(1,), (0, 1)], 1., .5)
        K.flickers[-1].update(pattern='buzz', more=dict(every=[5, 16]))
    _halo(K, u, y, 24 + hw * 22, cs[0], glow, nm if buzz else None)
    return x - hw, x + hw


def _face(label, u, y, h, font, d, out, width, mat, deep=.07):
    """solid letters, capitals really h metres high, never wider than width; returns (object, x0, x1, z0, z1) as they stand"""
    ob = text(label, X(u), Z(y, d - out), h, mat, font, y=d - out + deep / 2, ext=deep / 2, bev=.004, name='text')
    fo = art2d.font(font, 110)
    cap, b = fo.getbbox('H'), fo.getbbox(label)
    k = h * (b[3] - b[1]) / (cap[3] - cap[1]) / max(1e-3, ob.bound_box[6][1] - ob.bound_box[0][1])
    wide = (ob.bound_box[6][0] - ob.bound_box[0][0]) * k
    k *= min(1., (width or 1e9) / wide)
    ob.scale = (k, k, 1)
    mid = [(ob.bound_box[0][i] + ob.bound_box[6][i]) / 2 * k for i in (0, 1)]
    ob.location = (X(u) - mid[0], ob.location.y, Z(y, d - out) - mid[1])
    bpy.context.view_layer.update()
    b = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return ob, min(p.x for p in b), max(p.x for p in b), min(p.z for p in b), max(p.z for p in b)


def _edges(ob, label, h, c, font, y, r, name='neon word'):
    """glass along the edges of solid letters made by _face"""
    q = text(label, 0, 0, h, tube(c), font, y=y, neon=r / ob.scale[0], name=name)
    q.scale, q.location = ob.scale, (ob.location.x, y, ob.location.z)
    return q


def _inner(label, font, box):
    """the centre lines of solid letters laid over them: box = (x0, x1, z0, z1) from _face"""
    ln, w = _skeleton(label, font)
    fo = art2d.font(font, 110)
    cap, b = fo.getbbox('H'), fo.getbbox(label)
    ch = cap[3] - cap[1]
    x0, x1, z0, z1 = box
    kx = (x1 - x0) / ((b[2] - b[0]) / ch)
    top, bot = (cap[3] - b[1]) / ch - .5, (cap[3] - b[3]) / ch - .5
    kz = (z1 - z0) / (top - bot)
    return [[((x0 + x1) / 2 + a * kx, z0 + (e - bot) * kz) for a, e in p] for p in ln]


def word(K, label, u, y, h=.6, c=YELLOW, font=_BUN, face=None, style='outline', d=0., out=.24, width=None, power=90, buzz=(12, 40), name=None, r=None, glow=.14, lit=True):
    """big sign letters of coloured tin with glass on them (lit=False: the glass is gone, only its brackets are left). style: outline (tube along the edges), inline (one tube in the middle), bulbs (lamps in the letters).
    h = height of a capital, width = widest it may get, face = colour of the tin, out = how far it stands off the wall"""
    fc = paint(face or shade(c, -.62), .4, .2, .35, under='#2a2430')
    ob, x0, x1, z0, z1 = _face(label, u, y, h, font, d, out, width, fc)
    yy, H = d - out - .035, z1 - z0
    if not lit:
        g = G('neon brackets')
        for p in _inner(label, font, (x0, x1, z0, z1)):
            for a, e in p[::5]:
                g.tube([(a, yy + .03, e), (a, yy - .02, e)], .012, flat('#c8c0b8', .3), 5)
    with grab() as o:
        if not lit:
            g.build()
        elif style == 'outline':
            _edges(ob, label, h, c, font, yy, r or max(.010, h * .026))
        else:
            g = G('neon word')
            for p in _inner(label, font, (x0, x1, z0, z1)):
                if style == 'inline':
                    g.tube([(a, yy, e) for a, e in p], r or max(.011, H * .034), tube(c), 6)
                else:
                    n, q = 0., H * .13
                    for (a, e), (a2, e2) in zip(p, p[1:]):
                        s = math.hypot(a2 - a, e2 - e)
                        while n < s:
                            bulbs(g, [(a + (a2 - a) * n / s, yy, e + (e2 - e) * n / s)], r or H * .042, c, 2.5)
                            n += q
                        n -= s
            g.build()
        _lamp((x0 + x1) / 2, yy - .5, (z0 + z1) / 2, power * lit, c, .3)
    nm, buzz, glow = name or _name(label, u), buzz if lit else None, glow * lit
    if buzz:
        K.flicker(nm, geo.bounds([q for q in o if q.type != 'LIGHT'], 16), o, 'buzz', every=list(buzz))
    _halo(K, u, y, 30 + (x1 - x0) * 11, c, glow, nm if buzz else None)
    g = G('sign')
    for a in (.2, .8):                                        # rails that carry the letters
        zz = z0 + H * a
        g.box(x0 + .05, x1 - .05, d - out + .07, d - out + .10, zz - .02, zz + .02, iron())
    for i in range(max(2, int((x1 - x0) / 1.4) + 1)):
        a = x0 + .12 + (x1 - x0 - .24) * i / max(1, int((x1 - x0) / 1.4))
        g.box(a - .02, a + .02, d - out + .09, d, z0 + H * .2 - .02, z0 + H * .8 + .02, iron())
    g.build()
    return x0, x1, z0, z1


def cross(K, u, y, h=1.1, c=GREEN, d=0., out=.62, name=None, power=60, bg='#123a30'):
    """chemist's cross on a bracket, three crosses of glass that light from the inside outwards"""
    x, yy = X(u), d - out
    z, g, k = Z(y, yy), G('sign'), h / 2
    pl = lambda a, b: [(-b, a), (b, a), (b, b), (a, b), (a, -b), (b, -b), (b, -a), (-b, -a), (-b, -b), (-a, -b), (-a, b), (-b, b)]
    g.slab([(x + p, z + q) for p, q in pl(k, k * .40)], yy + .03, yy + .2, paint(bg, .3, .2, .3))
    g.tube([(x + p, yy + .03, z + q) for p, q in pl(k, k * .40) + pl(k, k * .40)[:1]], .02, chrome(), 6)
    g.box(x - .03, x + .03, yy + .15, d, z + k * .8, z + k * .9, iron())
    g.box(x - .03, x + .03, yy + .15, d, z - k * .9, z - k * .8, iron())
    g.build()
    obs = []
    for a, b in ((.40, .12), (.62, .22), (.86, .30)):
        with grab() as o:
            q = G('neon cross')
            p = [(x + e * k, yy, z + f * k) for e, f in _bent(pl(a, b) + pl(a, b)[:1], .05)]
            q.tube(p, .015, tube(c), 6)
            q.build()
        obs.append(o)
    turns(K, name or _name('cross', u), obs, [(0, 1, 2), (0,), (0, 1)], 2.4)
    _lamp(x, yy - .45, z, power, c)
    _halo(K, u, y, 26 + 30 * h, c, .14)


def lines(K, u0, u1, ys, c=(MAGENTA, CYAN), d=0., out=.07, r=.016, power=16, drop=0.):
    """level neon lines along a cornice or a canopy: ys = screen lines, c = their colours; one long lamp washes the wall below"""
    g, cs = G('neon lines'), [c] if isinstance(c, str) else list(c)
    for i, y in enumerate(ys):
        z = Z(y, d - out)
        g.tube([(X(u0), d - out + .05, z), (X(u0) + .03, d - out, z), (X(u1) - .03, d - out, z), (X(u1), d - out + .05, z)], r, tube(cs[i % len(cs)]), 7)
        q = X(u0) + .5
        while q < X(u1) - .3:                                 # clips
            g.box(q - .012, q + .012, d - out - .004, d, z - r - .012, z + r + .012, rubber())
            q += 1.15
    g.build()
    if power:
        n = max(1, round(X(u1 - u0) / 7.))
        for i in range(n):
            light('AREA', (X(u0 + (u1 - u0) * (i + .5) / n), d - out - .16, Z(max(ys), d - out) - .06), power * X(u1 - u0) / n / 3, cs[-1], X(u1 - u0) / n * .95, (math.radians(24), 0, 0), .1)


def border(K, u0, u1, y0, y1, c=(MAGENTA, CYAN), d=0., out=.07, gap=.075, corner=.16, r=.014, open_=False, power=0, name=None, blink=0.):
    """neon frame round a window or a front, one line inside the other. open_ = no bottom line; blink = seconds after which the lines change places"""
    cs, z1, z0 = [c] if isinstance(c, str) else list(c), Z(y0, d - out), Z(y1, d - out)
    obs = []
    for i, col in enumerate(cs):
        a, b, e, f, q = X(u0) + gap * i, X(u1) - gap * i, z0 + (0 if open_ else gap * i), z1 - gap * i, max(.03, corner - gap * i * .5)
        p = [(a, e), (a, f - q), (a + q * .3, f - q * .3), (a + q, f), (b - q, f), (b - q * .3, f - q * .3), (b, f - q), (b, e)]
        if not open_:
            p = [(a + q, e), (a + q * .3, e + q * .3), (a, e + q)] + p[1:-1] + [(b, e + q), (b - q * .3, e + q * .3), (b - q, e), (a + q, e)]
        with grab() as o:
            g = G('neon border')
            g.tube([(x, d - out, z) for x, z in p], r, tube(col), 6)
            g.build()
        obs.append(o)
    if blink and len(obs) > 1:
        turns(K, name or _name('border', u0), obs, [tuple(range(len(obs))), (0,), (len(obs) - 1,)], blink)
    if power:
        _lamp((X(u0) + X(u1)) / 2, d - out - .5, (z0 + z1) / 2, power, cs[0], .4)


def chasers(K, pts, name=None, c='#ffc870', r=.036, steps=3, period=.6, cam=2.7, region=None):
    """lamps that run: pts = [(x, y, z)] metres in running order; one lamp in `steps` is dark and the dark one travels"""
    name = name or _name('chase', U(pts[0][0]))
    for k in range(steps):
        with grab() as o:
            g = G('bulbs')
            m = emit(c, 8, cam)
            for p in pts[k::steps]:
                g.lathe([(0, -r), (r * .75, -r * .6), (r, 0), (r * .6, r * .8)], *p[:3], m, 7, 'y')
            g.build()
        K.flicker(f'{name}_{k}', region or geo.bounds(o, 4), o, 'chase', step=k, steps=steps, period=period)


def _along(p, step, closed=False):
    """points every `step` metres on a line through 3D points"""
    p, out, n = [Vector(q) for q in p], [], 0.
    for a, b in zip(p, p[1:] + (p[:1] if closed else [])):
        s = (b - a).length
        while n < s - 1e-6:
            out.append(tuple(a.lerp(b, n / s)))
            n += step
        n -= s
    return out


def bulbframe(K, u0, u1, y0, y1, d=0., out=.05, step=.17, open_=False, **k):
    """running lamps round a rectangle (open_ = not along the bottom)"""
    a, b, e, f, yy = X(u0), X(u1), Z(y1, d - out), Z(y0, d - out), d - out
    p = [(a, yy, e), (a, yy, f), (b, yy, f), (b, yy, e)]
    chasers(K, _along(p, step, not open_), **k)


def arrow(K, u, y, w=70, h=44, c=YELLOW, bg='#7a1c4a', d=0., out=.22, flip=False, name=None, power=45, bulb='#ffd890'):
    """arrow box that swings down to a door, lamps running towards its tip; u, y = the tip on screen, w and h in units"""
    x, yy, sx = X(u), d - out, -1 if flip else 1
    z, W, H = Z(y, yy), X(w), h / S / CT
    t = min(.17, W * .12)                                     # half width of the shaft
    mid = _smooth([(-W, H * .93), (-W * .62, H), (-W * .22, H * .88), (-W * .03, H * .58), (0, H * .30)], n=7)
    up, lo = [], []
    for i, p in enumerate(mid):
        a, b = mid[max(0, i - 1)], mid[min(len(mid) - 1, i + 1)]
        q = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, nz = -(b[1] - a[1]) / q * t, (b[0] - a[0]) / q * t
        up.append((p[0] + nx, p[1] + nz))
        lo.append((p[0] - nx, p[1] - nz))
    hd = [(t * 2.3, H * .36), (0, 0), (-t * 2.3, H * .36)]
    outline = up + hd + lo[::-1]
    P = [(x + sx * a, z + b) for a, b in outline]
    g = G('sign')
    g.slab(P[::-1] if sx > 0 else P, yy + .02, yy + .16, paint(bg, .35, .25, .4, under='#2a2430'))
    g.tube([(a, yy, b) for a, b in P + P[:1]], .016, tube(c), 6)
    g.box(x - sx * W * .7 - .03, x - sx * W * .7 + .03, yy + .15, d, z + H * .92, z + H * 1.02, iron())
    g.build()
    chasers(K, _along([(x + sx * a, yy - .005, z + b) for a, b in mid + [(0, H * .14)]], .15), name or _name('arrow', u), bulb, .032, 3, .5)
    _lamp(x - sx * W * .3, yy - .45, z + H * .7, power, c)
    _halo(K, u - sx * w * .4, y - h * .6, 26 + w * .5, c, .12)


def vertical(K, label, u, y0, y1, w=.95, c=MAGENTA, bg='#2a1a48', font=_BUN, d=-.62, deep=.24, dead=None, border_=CYAN, top=None, face=None, power=110, name=None, buzz=(10, 32), rim='chrome', run=False, h=None):
    """tall sign that hangs out over the pavement, letters on top of each other, y0 .. y1 = its box on screen, w = its width in metres.
    dead = number of the letter that is out (it tries to come back now and then); top: star, moon or crown on its head; run = lamps run round it"""
    x, z1, z0, hw = X(u), Z(y0, d), Z(y1, d), w / 2
    g = G('sign')
    _can(g, x - hw, x + hw, z0, z1, d, d + deep, bg, rim)
    for q in (.12, .5, .88):                                  # arms back to the wall
        zz = z0 + (z1 - z0) * q
        g.box(x - .05, x + .05, d + deep, 0., zz - .04, zz + .04, iron())
    for sd in (-1, 1):
        g.tube([(x + sd * hw * .8, d + deep * .6, z1 + .03), (x + sd * (hw + .25), 0, z1 + .55)], .010, iron(), 5)
    nm, n = name or _name(label, u), len(label)
    k = (z1 - z0 - .24) / n
    hh, lit, off, F = h or min(k * .76, w * .66), G('neon vertical'), G('neon dead'), paint(face or shade(c, -.60), .4, .2, .35)
    for i, ch in enumerate(label):
        if ch == ' ':
            continue
        zc = z1 - .12 - k * (i + .5)
        ob, a, b, e, f = _face(ch, u, SY(zc, d - .05), hh, font, d, .05, w * .74, F if i != dead else paint('#2e2438', .6, .5, .7), .05)
        G_ = off if i == dead else lit
        for p in _inner(ch, font, (a, b, e, f)):
            G_.tube([(px, d - .075, pz) for px, pz in p], max(.012, hh * .040), tube(c), 6)
    if border_ and not run:
        q, t = .07, .10
        for b_, col in ((0, border_), (.075, c)):
            a, e, zz0, zz1 = x - hw + q + b_, x + hw - q - b_, z0 + q + b_, z1 - q - b_
            lit.tube([(a + t, d - .03, zz0), (a, d - .03, zz0 + t), (a, d - .03, zz1 - t), (a + t, d - .03, zz1), (e - t, d - .03, zz1), (e, d - .03, zz1 - t), (e, d - .03, zz0 + t), (e - t, d - .03, zz0), (a + t, d - .03, zz0)], .013, tube(col), 6)
            if k < .5:
                break
    g.build()
    if run:
        bulbframe(K, U(x - hw) + 1.6, U(x + hw) - 1.6, y0 + 1.6, y1 - 1.6, d, .03, .16, name=nm + 'run')
    with grab() as o:
        lit.build()
        _lamp(x, d - .55, (z0 + z1) / 2, power, c, .3)
    if buzz:
        K.flicker(nm, geo.bounds([q for q in o if q.type != 'LIGHT'], 10), o, 'buzz', every=list(buzz))
    if dead is not None:
        with grab() as o2:
            off.build()
        turns(K, nm + 'dead', [o2, []], [(1,), (0, 1)], 1., .5)
        K.flickers[-1].update(pattern='buzz', more=dict(every=[4, 15]))
    if top:
        shape(K, top, u, SY(z1 + w * .52, d - .1), w * 1.05, d, .1, None, power=0, glow=0., name=nm + 'top')
        t = G('sign')
        t.box(x - .03, x + .03, d + .02, d + .08, z1, z1 + w * .8, iron())
        t.build()
    _halo(K, u, (y0 + y1) / 2, 34 + (y1 - y0) * .6, c, .16, nm if buzz else None)


def rays(K, u, y, w=148, h=64, n=17, c=(YELLOW, MAGENTA), bg='#3a1a6a', d=0., out=.30, name=None, power=80):
    """sunburst sign of n rays that light up from the middle outwards; put a word() in front of it (out .55). w, h in units"""
    x, yy = X(u), d - out
    z, rx, rz = Z(y, yy), X(w) / 2, h / S / CT / 2
    g, m = G('sign'), [paint(bg, .35, .3, .4, under='#2a2430'), paint(shade(bg, .18), .35, .3, .4, under='#2a2430')]
    pt = lambda a, q: (x + rx * q * math.cos(a), z + rz * q * math.sin(a))
    ring = []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        k = 1. if i % 2 else .84
        ring += [pt(a + (b - a) * .10, k * .80), pt((a + b) / 2, k), pt(a + (b - a) * .90, k * .80)]
        g.poly([(x, yy - .001, z)] + [(px, yy - .001, pz) for px, pz in ring[-3:]], m[i % 2])
    g.slab(ring, yy + .001, yy + .14, m[0])
    for q in (-.5, .5):
        g.box(x + rx * q - .04, x + rx * q + .04, yy + .13, d, z - rz * .3, z + rz * .3, iron())
    g.build()
    obs = []
    for lo, hi in ((.20, .42), (.46, .66), (.70, .92)):
        with grab() as o:
            t = G('neon rays')
            for i in range(n):
                a, k = 2 * math.pi * (i + .5) / n, 1. if i % 2 else .84
                p, q = pt(a, lo * k), pt(a, hi * k)
                t.tube([(p[0], yy - .03, p[1]), (q[0], yy - .03, q[1])], .015, tube(c[i % len(c)]), 6)
            t.build()
        obs.append(o)
    turns(K, name or _name('rays', u), obs, [(0, 1, 2), (0,), (0, 1)], 1.5)
    _lamp(x, yy - .7, z, power, c[0], .4)
    _halo(K, u, y, 40 + w * .5, c[-1], .16)


# ================================================================================================= flat pictures of this district
def _art(f):
    """art2d.cached with this module's own version number and names"""
    f.__name__ = f'ne{_V}_' + f.__name__.strip('_')
    return art2d.cached(f)


def _grad(w, h, *cs):
    im = Image.new('RGB', (1, len(cs)))
    for i, c in enumerate(cs):
        im.putpixel((0, i), tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)))
    return im.resize((w, h), Image.BILINEAR).convert('RGBA')


def _disc(d, x, y, r, **k):
    d.ellipse((x - r, y - r, x + r, y + r), **k)


def _layer(im, fn, blur=0):
    """draws with real transparency"""
    q = Image.new('RGBA', im.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(q))
    im.alpha_composite(q.filter(ImageFilter.GaussianBlur(blur)) if blur else q)


def _film_grey(im, d):
    _layer(im, lambda q: q.polygon([(170, 62), (10, 340), (240, 340)], fill=(255, 226, 150, 70)), 6)
    d.line((206, 340, 206, 70, 176, 56), fill='#12141c', width=7)
    d.polygon([(156, 60), (184, 50), (190, 62), (158, 70)], fill='#ffe9a8')
    _layer(im, lambda q: q.polygon([(84, 262), (150, 262), (60, 340), (-60, 340)], fill=(8, 8, 16, 150)), 3)
    c = '#171a24'
    d.polygon([(92, 122), (146, 122), (166, 142), (176, 270), (150, 268), (146, 280), (96, 280), (92, 268), (62, 270), (74, 142)], fill=c)
    d.ellipse((104, 80, 134, 120), fill=c)
    d.polygon([(90, 96), (148, 96), (142, 88), (136, 66), (104, 66), (96, 88)], fill=c)
    d.line((119, 126, 119, 266), fill='#4a5262', width=2)
    d.polygon([(112, 122), (126, 122), (119, 150)], fill='#d8dce4')
    d.polygon([(117, 124), (121, 124), (123, 148), (119, 154), (115, 148)], fill='#c81e2a')


def _film_pigeon(im, d):
    for k in range(18):
        a = k * math.pi / 9
        d.polygon([(120, 150), (120 + 300 * math.cos(a), 150 + 300 * math.sin(a)), (120 + 300 * math.cos(a + .17), 150 + 300 * math.sin(a + .17))], fill='#ffb84a')
    d.polygon([(20, 170), (70, 128), (150, 120), (196, 150), (186, 214), (140, 246), (84, 240), (40, 214)], fill='#4a4a68')
    d.polygon([(150, 150), (134, 96), (152, 56), (186, 48), (208, 70), (204, 104), (190, 160)], fill='#5a6a8a')
    d.polygon([(206, 66), (237, 82), (206, 94)], fill='#28203a')
    d.polygon([(138, 110), (200, 106), (194, 134), (146, 142)], fill='#3a9a8a')
    _disc(d, 186, 72, 12, fill='#ffef60')
    _disc(d, 188, 73, 6, fill='#c81010')
    d.polygon([(14, 178), (96, 150), (150, 170), (110, 214), (40, 206)], fill='#7a7a98')
    for x, h in ((0, 60), (26, 90), (50, 52), (76, 78), (104, 44), (128, 70), (156, 98), (186, 56), (212, 84)):
        d.rectangle((x, 268 - h * .5, x + 27, 290), fill='#1c1028')
        for j in range(3):
            d.rectangle((x + 6 + 8 * (j % 2), 274 - h * .5 + 9 * j, x + 9 + 8 * (j % 2), 277 - h * .5 + 9 * j), fill='#ffd060')


def _film_pier(im, d):
    _disc(d, 168, 96, 50, fill='#f4ecc8')
    for k in range(7):
        d.arc((-40 + k * 44, 196 + (k % 2) * 6, 20 + k * 44, 222 + (k % 2) * 6), 180, 360, fill='#8ae8e0', width=4)
    d.polygon([(92, 262), (98, 168), (90, 126), (102, 112), (124, 112), (134, 128), (126, 170), (136, 262)], fill='#e8b89a')
    for k in range(4):
        d.rounded_rectangle((90 + k * 10, 92 - (k in (1, 2)) * 6, 99 + k * 10, 126), 4, fill='#e8b89a')
        d.rounded_rectangle((91 + k * 10, 90 - (k in (1, 2)) * 6, 98 + k * 10, 100 - (k in (1, 2)) * 6), 3, fill='#e0245a')
    d.arc((60, 100, 122, 170), 60, 250, fill='#e0245a', width=5)
    d.polygon([(34, 150), (92, 150), (100, 200), (28, 200)], fill='#e0245a')
    d.rectangle((56, 146, 70, 156), fill='#ffd860')
    d.rectangle((0, 226, 240, 340), fill='#0a2438')
    for x in (12, 196):
        d.rectangle((x, 176, x + 16, 260), fill='#120c1c')


def _film_ledger(im, d):
    for k in range(9):
        d.line((0, 60 + k * 26, 240, 60 + k * 26), fill='#b8c8d0', width=2)
    d.line((52, 0, 52, 340), fill='#e08a8a', width=2)
    art2d._pic(d, 'burst', 40, 60, 200, 220, '#d8262e', '#ffffff')
    _disc(d, 120, 140, 74, fill='#ffe04a')
    art2d._pic(d, 'fist', 60, 70, 180, 214, '#28203a', '#ffe04a')
    d.polygon([(30, 196), (196, 74), (206, 88), (40, 210)], fill='#f0a030')
    d.polygon([(196, 74), (224, 60), (206, 88)], fill='#f4e0c0')
    d.polygon([(214, 65), (226, 59), (218, 72)], fill='#181020')
    d.rectangle((0, 222, 240, 340), fill='#f4ead0')
    d.rectangle((0, 222, 240, 226), fill='#28203a')


def _film_canal(im, d):
    _disc(d, 120, 116, 66, fill='#fff0c8')
    _disc(d, 104, 100, 10, fill='#f0dca8')
    _disc(d, 142, 132, 14, fill='#f0dca8')
    for k in range(9):
        d.line((120 - 60 + k * 5, 214 + k * 10, 120 + 60 - k * 5, 214 + k * 10), fill='#ffd8b0', width=3)
    c = '#1c0f34'
    d.polygon([(34, 194), (206, 194), (216, 182), (190, 214), (54, 214), (24, 182)], fill=c)
    for x, s in ((104, 1), (136, -1)):
        d.polygon([(x - 13, 196), (x - 11, 164), (x, 156), (x + 11, 164), (x + 13, 196)], fill=c)
        _disc(d, x + 5 * s, 146, 11, fill=c)
    d.ellipse((90, 134, 112, 158), fill=c)


def _film_toaster(im, d):
    for x in (84, 128):
        d.rounded_rectangle((x, 70, x + 38, 140), 12, fill='#d89a4a', outline='#7a4a1a', width=4)
    d.rounded_rectangle((52, 112, 198, 214), 26, fill='#c8d4dc', outline='#28324a', width=5)
    d.rounded_rectangle((66, 122, 140, 134), 6, fill='#f4fbff')
    d.rectangle((60, 206, 190, 218), fill='#28324a')
    d.rectangle((198, 140, 214, 156), fill='#28324a')
    for s in (-1, 1):
        d.ellipse((125 + s * 24 - 9, 146, 125 + s * 24 + 9, 168), fill='#28324a')
        for k in range(3):
            d.line((125 + s * 24 + (k - 1) * 7, 146, 125 + s * 24 + (k - 1) * 10, 138), fill='#28324a', width=2)
    d.polygon([(104, 184), (114, 178), (125, 183), (136, 178), (146, 184), (125, 198)], fill='#e0245a')
    d.polygon([(66, 98), (40, 78), (44, 60), (58, 58), (66, 70), (74, 58), (88, 60), (92, 78)], fill='#e0245a')


def _film_cup(im, d):
    art2d._pic(d, 'burst', 0, 40, 240, 240, '#e03a2a', '#ffffff')
    d.polygon([(66, 180), (58, 116), (78, 82), (130, 70), (176, 92), (186, 140), (160, 184), (110, 196)], fill='#7a0e1c', outline='#ffd860')
    d.polygon([(72, 134), (100, 108), (136, 116), (128, 146), (96, 152)], fill='#a81a28')
    d.polygon([(62, 176), (110, 196), (100, 240), (48, 220)], fill='#f4ead0')
    d.line((58, 196, 104, 214), fill='#7a0e1c', width=5)


FILMS = {     # name: (sky colours, drawing, lines (text, font, size, y, colour))
    'grey': (('#1a2030', '#56607a', '#a8a08a'), _film_grey, [('HE HAS ALREADY SIGNED', _BEB, 21, 14, '#e8dcc0'), ('THE GREY MAN', _BEB, 58, 278, '#ffffff')]),
    'pigeon': (('#f8a038', '#e8582a', '#a81e2a'), _film_pigeon, [('PIGEON!', 'BowlbyOne-Regular.ttf', 54, 4, '#fff4d0'), ('IT REMEMBERS YOUR CAR', _BEB, 29, 298, '#fff4d0')]),
    'pier': (('#0e1a48', '#1c5a80', '#28a0a0'), _film_pier, [('SHE CAME FROM', _BEB, 34, 8, '#8af0e8'), ('PIER 9', 'Shrikhand-Regular.ttf', 72, 252, '#ff7ab8')]),
    'ledger': (('#f4ead0', '#e8d8b0'), _film_ledger, [('MIDNIGHT', _BEB, 60, 226, '#c81e2a'), ('ACCOUNTANT', _BEB, 48, 282, '#28203a'), ('HE BALANCES THE BOOKS', _BEB, 24, 16, '#28203a')]),
    'canal': (('#1c1450', '#7a3a90', '#f07a80'), _film_canal, [('MOON OVER', _LOB, 42, 6, '#ffe8c0'), ('THE CANAL', _LOB, 50, 268, '#fff0d0')]),
    'toaster': (('#38b8b0', '#8ae0c8', '#f8f0c8'), _film_toaster, [('I MARRIED A', _YEL, 40, 8, '#28324a'), ('TOASTER', _ALF, 48, 234, '#e0245a'), ('THE HEAT IS REAL', _BEB, 24, 300, '#28324a')]),
    'cup': (('#c81e2a', '#8a1424'), _film_cup, [('FIGHT NITE', _BEB, 60, 4, '#ffe04a'), ('10 PM', _ALF, 62, 250, '#ffffff')]),
}


@_art
def film(name='grey'):
    """poster of an invented film (names: FILMS), 240 x 340 texels; put it in postercase() or on a wall with Face.picture()"""
    sky, draw, lines_ = FILMS[name]
    im = _grad(240, 340, *sky)
    d = ImageDraw.Draw(im)
    draw(im, d)
    for t, f, s, y, c in lines_:
        art2d.line(d, t, f, s, y, c, 240)
    d.rectangle((0, 0, 239, 339), outline='#f4ead8', width=5)
    return im


@_art
def _still(i=0):
    """a scene photograph from the glass case beside the door"""
    import random
    r = random.Random(i * 7 + 3)
    im = _grad(120, 90, *r.choice([('#2a2a3a', '#8a8490'), ('#3a2a28', '#b89a80'), ('#28343a', '#90a0a0')]))
    d = ImageDraw.Draw(im)
    art2d._pic(d, ('car', 'skyline', 'boat', 'house')[i % 4], 8, 8, 112, 86, '#3a3440', '#d8d0c8')
    for _ in range(r.randrange(1, 3)):
        art2d._pic(d, 'face', r.randrange(-6, 40), 14, r.randrange(66, 124), 92, '#1c1822', '#4a4450')
    d.rectangle((0, 0, 119, 89), outline='#f0e8d8', width=5)
    return im


@_art
def _letterboard(rows, w, h, seed=0, red=(0,), gaps='', rails=True):
    """milk glass with rails and loose plastic letters, some of them crooked; gaps = numbers of letters that have fallen off"""
    import random
    r = random.Random(repr((rows, seed)))
    im = _grad(w, h, '#fff6e0', '#fff0d0', '#ffe2b0')
    d = ImageDraw.Draw(im)
    for x in range(0, w, max(60, w // 9)):
        d.line((x, 0, x, h), fill='#d8b888', width=2)
    k, seen = h / len(rows), 0
    for i, t in enumerate(rows):
        fo = art2d.fit(d, t, _BEB, w * .95, k * .98)
        tw = d.textlength(t, font=fo)
        gap = max(0., min(k * .22, (w * .93 - tw) / max(1, len(t) - 1)))      # letters stand apart, the way they are clipped on
        b = fo.getbbox('H')
        x, y = (w - tw - gap * (len(t) - 1)) / 2, k * i + (k - (b[3] - b[1])) / 2 - b[1]
        if rails:
            for q in (y + b[1] - 3, y + b[3] + 1):
                d.line((0, q, w, q), fill='#c8a070', width=2)
        for ch in t:
            a = d.textlength(ch, font=fo)
            if ch != ' ' and str(seen) not in str(gaps).split(','):
                p = Image.new('L', (int(a) + 40, int(k * 1.5)), 0)
                ImageDraw.Draw(p).text((20, k * .2), ch, font=fo, fill=255)
                q = r.random()
                p = p.rotate(r.choice([-13, 11, 16, -9]) if q < .16 else r.uniform(-1.5, 1.5), Image.BICUBIC)
                im.paste('#c81a2a' if i in red else '#1a1420', (int(x - 20), int(y - k * .2 + (r.uniform(-.08, .08) * k if q < .25 else 0))), p)
            seen += ch != ' '
            x += a + gap
    return im


CHANNELS = ('news', 'boxing', 'cat', 'snow', 'weather', 'test', 'car', 'you')


@_art
def _tele(ch, i):
    """frame i (of 6) of a television programme"""
    import random
    r = random.Random(i * 11 + 5)
    im = Image.new('RGBA', (96, 72), '#101828')
    d = ImageDraw.Draw(im)
    if ch == 'news':
        im.paste(_grad(96, 72, '#1c4a9a', '#3a8ad8'), (0, 0))
        d.rectangle((54, 8, 90, 36), fill='#f0e8d0')
        art2d._pic(d, 'skyline', 56, 12, 88, 36, '#c83a30', '#e89a40')
        d.pieslice((8, 40, 56, 96), 180, 360, fill='#28203a')
        d.ellipse((21, 14, 43, 44), fill='#e8b088')
        d.pieslice((19, 8, 45, 36), 180, 360, fill='#5a3018')
        for x in (28, 37):
            d.rectangle((x, 25, x + 2, 27), fill='#181020')
        d.ellipse((28, 34 - (i % 2), 37, 36 + (0, 3, 1, 4, 2, 0)[i]), fill='#8a1c28')
        d.rectangle((0, 60, 96, 72), fill='#c81e2a')
        d.text((4 - i * 5, 60), 'RATS TAKE THE TOWN  +++  HARBOR', font=art2d.font(_BEB, 13), fill='#ffffff')
    elif ch == 'boxing':
        im.paste(_grad(96, 72, '#1a1030', '#3a2050'), (0, 0))
        d.rectangle((0, 54, 96, 72), fill='#c8d8e8')
        for y in (30, 40, 50):
            d.line((0, y, 96, y), fill='#e84a4a', width=2)
        p = (0, 5, 12, 5, 0, -4)[i]
        for x, s, c in ((34 + p * .4, 1, '#d8904a'), (62 + p * .9, -1, '#7a4a30')):
            _disc(d, x, 26, 7, fill=c)
            d.rectangle((x - 7, 32, x + 7, 50), fill=c)
            d.rectangle((x - 7, 48, x + 7, 56), fill='#e8c83a' if s > 0 else '#3a6ae0')
            d.line((x, 38, x + s * (9 + (p if s > 0 else 0)), 34), fill=c, width=5)
            _disc(d, x + s * (12 + (p if s > 0 else 0)), 33, 5, fill='#e02a2a')
        if i == 2:
            art2d._pic(d, 'star', 50, 8, 74, 30, '#ffe84a', '#ffe84a')
    elif ch == 'cat':
        im.paste(_grad(96, 72, '#ffd860', '#ff9a50'), (0, 0))
        d.rectangle((0, 56, 96, 72), fill='#6ac060')
        for k in range(3):
            d.rectangle((k * 40 - i * 7, 30, k * 40 - i * 7 + 12, 58), fill='#d06a3a')
        y = 42 - abs((i % 3) - 1) * 5
        d.ellipse((14, y, 42, y + 14), fill='#28203a')
        _disc(d, 42, y + 1, 8, fill='#28203a')
        d.polygon([(36, y - 4), (38, y - 13), (43, y - 6)], fill='#28203a')
        d.polygon([(43, y - 6), (49, y - 12), (49, y - 2)], fill='#28203a')
        _disc(d, 45, y, 2, fill='#ffffff')
        for k in range(4):
            a = i * 1.05 + k * 1.57
            d.line((18 + (k // 2) * 18, y + 10, 18 + (k // 2) * 18 + 9 * math.cos(a), y + 20), fill='#28203a', width=3)
        _disc(d, 76, 50 - (i % 2) * 4, 5, fill='#e8e8f0')
        d.arc((56, 44 - (i % 2) * 4, 74, 56 - (i % 2) * 4), 200, 340, fill='#e8e8f0', width=2)
    elif ch == 'snow':
        im = Image.effect_noise((96, 72), 90).convert('RGBA')
        d = ImageDraw.Draw(im)
        y = (i * 14) % 72
        d.rectangle((0, y, 96, y + 9), fill='#d8e4f0')
        for _ in range(60):
            x, y = r.randrange(96), r.randrange(72)
            d.line((x, y, x + r.randrange(3, 14), y), fill=r.choice(['#ffffff', '#101018']))
    elif ch == 'weather':
        im.paste(_grad(96, 72, '#2a9a70', '#3ab890'), (0, 0))
        d.polygon([(0, 0), (52, 0), (40, 24), (54, 44), (36, 72), (0, 72)], fill='#e8d08a')
        x = 34 + i * 6
        for a, b, q in ((0, 0, 9), (10, -4, 11), (21, 1, 8)):
            _disc(d, x + a, 26 + b, q, fill='#f4f8ff')
        for k in range(4):
            yy = 38 + (k * 7 + i * 4) % 16
            d.line((x + k * 7, yy, x + k * 7 - 3, yy + 7), fill='#3a6ae0', width=2)
        d.text((4, 54), 'RAIN', font=art2d.font(_BEB, 19), fill='#c81e2a')
    elif ch == 'test':
        for k, c in enumerate(('#e8e8e8', '#e8e030', '#30e0e0', '#30d050', '#e040c0', '#e03030', '#3040e0')):
            d.rectangle((k * 14, 0, k * 14 + 13, 50), fill=c)
        d.rectangle((0, 50, 96, 72), fill='#181820')
        d.text((14, 51), 'PLEASE HOLD', font=art2d.font(_BEB, 19), fill='#f0f0f0' if i % 3 else '#8a8a98')
    elif ch == 'car':
        im.paste(_grad(96, 72, '#30184a', '#e85a5a'), (0, 0))
        d.polygon([(40, 36), (56, 36), (110, 72), (-14, 72)], fill='#28243a')
        for k in range(3):
            t = ((k + i / 6) / 3) ** 1.6
            d.rectangle((48 - 3 * t, 36 + 36 * t, 48 + 3 * t, 40 + 42 * t), fill='#ffe84a')
        x = 48 + 8 * math.sin(i * 1.05)
        d.rounded_rectangle((x - 15, 48, x + 15, 62), 3, fill='#30d8e8')
        d.polygon([(x - 11, 48), (x - 7, 41), (x + 7, 41), (x + 11, 48)], fill='#103848')
        for s in (-1, 1):
            d.rectangle((x + s * 11 - 3, 51, x + s * 11 + 3, 55), fill='#ff3030')
    else:
        from scn.sprites import frame
        im.paste(_grad(96, 72, '#28384a', '#4a6a7a'), (0, 0))
        d.rectangle((0, 50, 96, 72), fill='#1c2834')
        p, _, _ = frame('townc', 'walk', i)
        p = p.resize((max(1, int(p.width * .62)), max(1, int(p.height * .62))))
        g_ = ImageChops.multiply(p.convert('L').convert('RGB'), Image.new('RGB', p.size, '#a8e0e8'))
        im.paste(g_, (4 + i * 13, 66 - p.height), p.getchannel('A'))
        d.text((4, 2), 'YOU ARE ON TV', font=art2d.font(_BEB, 14), fill='#ff4a4a' if i % 2 else '#ffffff')
    q = ImageDraw.Draw(im, 'RGBA')
    for y in range(0, 72, 3):
        q.line((0, y, 96, y), fill=(0, 0, 0, 38))
    m = Image.new('L', (192, 144), 0)
    ImageDraw.Draw(m).rounded_rectangle((2, 2, 189, 141), 26, fill=255)
    im = im.resize((192, 144), Image.BICUBIC)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(1)))
    return im


@_art
def _flash(i=0, w=150, h=200):
    """sheet of tattoo designs"""
    import random
    r = random.Random(i * 17 + 2)
    im = Image.new('RGBA', (w, h), r.choice(['#f4ead0', '#efe2c4', '#f8f0dc']))
    d = ImageDraw.Draw(im)
    ink_, red, grn, yel = '#1c1828', '#c8242e', '#2a7a5a', '#e8b030'

    def anchor(x, y, s):
        d.line((x, y - s, x, y + s), fill=ink_, width=5)
        d.line((x - s * .5, y - s * .5, x + s * .5, y - s * .5), fill=ink_, width=5)
        d.arc((x - s * .8, y - s * .5, x + s * .8, y + s), 20, 160, fill=ink_, width=5)
        _disc(d, x, y - s * 1.15, s * .2, outline=ink_, width=3)

    def heart(x, y, s):
        d.polygon([(x, y + s), (x - s, y - s * .1), (x - s * .8, y - s * .7), (x - s * .3, y - s * .75), (x, y - s * .35), (x + s * .3, y - s * .75), (x + s * .8, y - s * .7), (x + s, y - s * .1)], fill=red, outline=ink_)
        d.rectangle((x - s * 1.1, y - s * .15, x + s * 1.1, y + s * .3), fill=yel, outline=ink_)
        t = r.choice(['MOM', 'MA', 'LOU', 'NO', 'PIE'])
        art2d.line(d, t, _BEB, s * .5, y - s * .2, ink_, x * 2)

    def swallow(x, y, s):
        d.polygon([(x - s, y - s * .6), (x - s * .1, y - s * .1), (x + s, y - s * .7), (x + s * .35, y + s * .15), (x + s * .5, y + s), (x + s * .05, y + s * .5), (x - s * .4, y + s * .9), (x - s * .25, y + s * .1)], fill='#28508a', outline=ink_)
        d.polygon([(x - s * .1, y), (x + s * .2, y), (x + s * .1, y + s * .4)], fill=red)

    def skull(x, y, s):
        _disc(d, x, y - s * .2, s * .75, fill='#ffffff', outline=ink_, width=3)
        d.rectangle((x - s * .4, y + s * .3, x + s * .4, y + s * .85), fill='#ffffff', outline=ink_, width=3)
        for q in (-1, 1):
            _disc(d, x + q * s * .3, y - s * .2, s * .2, fill=ink_)

    def rose(x, y, s):
        for q in range(5):
            _disc(d, x + s * .4 * math.cos(q * 1.26), y - s * .2 + s * .4 * math.sin(q * 1.26), s * .4, fill=red, outline=ink_, width=2)
        _disc(d, x, y - s * .2, s * .3, fill='#8a1420', outline=ink_, width=2)
        d.polygon([(x - s, y + s * .8), (x - s * .1, y + s * .4), (x - s * .2, y + s * .9)], fill=grn, outline=ink_)
        d.polygon([(x + s, y + s * .8), (x + s * .1, y + s * .4), (x + s * .2, y + s * .9)], fill=grn, outline=ink_)

    def dagger(x, y, s):
        d.polygon([(x - s * .15, y - s * .4), (x + s * .15, y - s * .4), (x, y + s)], fill='#b8c0c8', outline=ink_)
        d.rectangle((x - s * .5, y - s * .5, x + s * .5, y - s * .35), fill=yel, outline=ink_)
        d.rectangle((x - s * .1, y - s, x + s * .1, y - s * .5), fill=red, outline=ink_)
    fs = [anchor, heart, swallow, skull, rose, dagger]
    r.shuffle(fs)
    for k in range(4):
        fs[k](w * (.28 + .44 * (k % 2)), h * (.27 + .47 * (k // 2)), w * .17)
    d.rectangle((0, 0, w - 1, h - 1), outline='#3a3040', width=4)
    return im


@_art
def _placard(lines_, bg='#f4e8d0', fg='#a81e2a', w=240, h=160, font_=_BEB, rim=True, pc=None):
    """hand-lettered card, one entry per line; the first may be bigger (pc = colour of the first line)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    n = len(lines_)
    k = (h - 16) / n
    for i, t in enumerate(lines_):
        fo = art2d.fit(d, t, font_, w * .88, k * .96)
        b = fo.getbbox(t)
        d.text(((w - d.textlength(t, font=fo)) / 2, 8 + k * i + (k - (b[3] - b[1])) / 2 - b[1]), t, font=fo, fill=pc if pc and i == 0 else fg)
    if rim:
        d.rectangle((3, 3, w - 4, h - 4), outline=fg, width=3)
    return im


@_art
def _fire(i=0):
    """wood fire, picture i of 4"""
    import random
    im = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (c, hh, w) in enumerate((('#e83a10', 112, 56), ('#ff7a1a', 92, 46), ('#ffb42a', 66, 35), ('#fff0a0', 38, 22))):
        r = random.Random(i * 13 + k * 5)
        pts = [(64 - w, 124)]
        n = 7
        for j in range(n + 1):
            x = 64 - w + 2 * w * j / n
            env = 1 - (abs(x - 64) / w) ** 1.7 * .62
            up = hh * env * (r.uniform(.78, 1.05) if j % 2 else r.uniform(.42, .60))
            pts.append((x + r.uniform(-5, 5), 124 - up))
        pts.append((64 + w, 124))
        q = _smooth(pts, n=5)
        d.polygon([(a, b) for a, b in q], fill=c)
    return im.filter(ImageFilter.GaussianBlur(1.2))


@_art
def _pie(i=0):
    """a pizza seen from the window side"""
    import random
    r = random.Random(i + 40)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _disc(d, 80, 80, 78, fill='#b8702c')
    _disc(d, 80, 80, 75, fill='#dc9a48')
    _disc(d, 80, 80, 64, fill='#c83a20')
    for _ in range(60):
        a, q, s = r.uniform(0, 6.28), 60 * math.sqrt(r.random()), r.uniform(6, 15)
        _disc(d, 80 + q * math.cos(a) * .92, 80 + q * math.sin(a) * .92, s, fill=r.choice(['#ffdc78', '#ffd060', '#fbe69a']))
    for _ in range((11, 9, 0, 7)[i % 4]):
        a, q = r.uniform(0, 6.28), 54 * math.sqrt(r.random())
        _disc(d, 80 + q * math.cos(a), 80 + q * math.sin(a), 9, fill='#b02018', outline='#80140e', width=2)
    for _ in range((0, 14, 9, 8)[i % 4]):
        a, q = r.uniform(0, 6.28), 56 * math.sqrt(r.random())
        x, y = 80 + q * math.cos(a), 80 + q * math.sin(a)
        d.ellipse((x - 6, y - 3, x + 6, y + 3), fill=r.choice(['#3a8a3a', '#2a6a30', '#28203a']))
    for k in range(4):
        a = k * math.pi / 4
        d.line((80 - 76 * math.cos(a), 80 - 76 * math.sin(a), 80 + 76 * math.cos(a), 80 + 76 * math.sin(a)), fill='#a0602a', width=2)
    return im


@_art
def _beam(w=128, h=512, down=False):
    """cone of light from below, down=True: from above"""
    im = Image.new('L', (w, h), 0)
    p = im.load()
    for y in range(h):
        t = 1 - y / h
        hw = w * (.05 + .43 * t)
        a = 200 * (1 - t) ** 1.3
        for x in range(w):
            q = abs(x - w / 2) / hw
            if q < 1:
                p[x, y] = int(a * (1 - q * q) ** 1.2)
    out = Image.new('RGBA', (w, h), '#ffffff')
    out.putalpha(im.transpose(Image.FLIP_TOP_BOTTOM) if down else im)
    return out


@_art
def _glowspot(w=128, h=128, k=1.):
    """soft round spot"""
    im = Image.new('L', (w, h), 0)
    p = im.load()
    for y in range(h):
        for x in range(w):
            q = math.hypot((x - w / 2 + .5) / (w / 2), (y - h / 2 + .5) / (h / 2))
            if q < 1:
                p[x, y] = int(255 * k * (1 - q) ** 2)
    out = Image.new('RGBA', (w, h), '#ffffff')
    out.putalpha(im)
    return out


GAMES = ('MOON MOTH', 'TUG TROUBLE', 'LAVA LIFT', 'DISCO DIG', 'PIGEON PANIC', 'KING COBBLER')


@_art
def _game(k, i, w=96, h=84):
    """picture i of 4 of an invented arcade game"""
    import random
    k %= len(GAMES)
    r = random.Random(k * 7)
    t = GAMES[k]
    im = Image.new('RGBA', (w, h), '#06040e')
    d = ImageDraw.Draw(im)
    if t == 'MOON MOTH':
        _disc(d, 74, 20, 12, fill='#fff0b0')
        for _ in range(18):
            x, y = r.randrange(w), r.randrange(h)
            d.point((x, y), fill='#8a8aff')
        x, y = 16 + i * 12, 52 - i * 7
        q = 7 if i % 2 else 3
        d.polygon([(x, y), (x - 10, y - q - 3), (x - 7, y + 6)], fill='#ff8ad0')
        d.polygon([(x, y), (x + 10, y - q - 3), (x + 7, y + 6)], fill='#ff8ad0')
        d.rectangle((x - 1, y - 4, x + 1, y + 6), fill='#ffffff')
        for q in (12, 40, 66):
            d.rectangle((q, 66, q + 8, 84), fill='#5a3aff')
            d.rectangle((q + 2, 60, q + 6, 66), fill='#ffe04a' if (q + i) % 3 else '#ff5a3a')
    elif t == 'TUG TROUBLE':
        d.rectangle((0, 34, w, h), fill='#1450c8')
        for q in range(5):
            y = 40 + q * 9
            for x in range(-(i * 5 + q * 7) % 24 - 24, w, 24):
                d.line((x, y, x + 9, y), fill='#6ab8ff', width=2)
        d.polygon([(12, 46), (40, 46), (36, 56), (16, 56)], fill='#ff4a3a')
        d.rectangle((20, 38, 32, 46), fill='#ffffff')
        d.rectangle((23, 30, 28, 38), fill='#ffd040')
        x = 88 - i * 9
        d.rectangle((x - 16, 62, x + 14, 72), fill='#ffb040')
        for q in range(3):
            d.rectangle((x - 14 + q * 9, 54, x - 7 + q * 9, 62), fill=('#40e080', '#ff5ac0', '#ffffff')[q])
        for q in range(3):
            _disc(d, 26 - q * 5, 24 - q * 5 - i, 3 + q, fill='#c8d8ff')
    elif t == 'LAVA LIFT':
        for q in range(4):
            y = (q * 24 + i * 6) % 96 - 8
            d.rectangle((6, y, 34, y + 4), fill='#40d8ff')
            d.rectangle((62, y + 10, 90, y + 14), fill='#40d8ff')
        d.rectangle((40, 28, 56, 48), outline='#ffffff', width=2)
        d.rectangle((45, 34, 51, 46), fill='#ffe04a')
        d.rectangle((46, 30, 50, 34), fill='#ffb08a')
        d.line((48, 0, 48, 28), fill='#8a8a98', width=2)
        d.polygon([(0, 84), (0, 68 + i % 2 * 3), (14, 62), (28, 70 - i % 2 * 4), (44, 63), (60, 70), (76, 62 + i % 2 * 3), (96, 68), (96, 84)], fill='#ff4a1a')
        d.polygon([(0, 84), (0, 76), (20, 72), (44, 77), (70, 71), (96, 77), (96, 84)], fill='#ffc83a')
    elif t == 'DISCO DIG':
        d.rectangle((0, 24, w, h), fill='#6a3a1c')
        for _ in range(9):
            x, y = r.randrange(w), r.randrange(30, h)
            d.rectangle((x, y, x + 5, y + 4), fill='#8a5228')
        d.rectangle((0, 48, 14 + i * 14, 62), fill='#1a0c1c')
        x = 14 + i * 14
        d.ellipse((x - 10, 47, x + 6, 63), fill='#a080ff')
        d.ellipse((x + 3, 53, x + 9, 58), fill='#ff8ab0')
        _disc(d, 78, 12, 9, fill='#e8f0ff')
        for q in range(4):
            d.line((78, 12, 78 + 30 * math.cos(1.2 + q * .6 + i * .2), 12 + 40 * math.sin(1.2 + q * .6 + i * .2)), fill=('#ff4ac0', '#40ffb0', '#ffe04a', '#4ab0ff')[(q + i) % 4], width=2)
        for q in (50, 82):
            d.polygon([(q, 72), (q + 5, 66), (q + 10, 72), (q + 5, 80)], fill='#40ffe0')
    elif t == 'PIGEON PANIC':
        d.rectangle((0, 58, w, h), fill='#3a3a4a')
        for q in range(4):
            d.rectangle((q * 26 - i * 6, 69, q * 26 + 12 - i * 6, 71), fill='#ffe04a')
        x = 70 - i * 13
        d.rectangle((x, 58, x + 24, 67), fill='#ff4a5a')
        d.rectangle((x + 5, 51, x + 18, 58), fill='#8ae0ff')
        y = 16 + (i % 2) * 3
        d.ellipse((30, y, 52, y + 12), fill='#b8b8d0')
        _disc(d, 53, y + 1, 5, fill='#8ad0a0')
        d.polygon([(36, y + 4), (22, y - 9 if i % 2 else y + 14), (44, y + 4)], fill='#e8e8ff')
        d.rectangle((42, y + 16 + i * 7, 45, y + 21 + i * 7), fill='#ffffff')
        for q in (4, 60, 78):
            d.rectangle((q, 26, q + 14, 58), fill='#2a2a5a')
            d.rectangle((q + 4, 32, q + 7, 36), fill='#ffd040')
    else:
        d.rectangle((0, 70, w, h), fill='#7a4a2a')
        for q in range(3):
            x = (q * 34 + i * 8) % 104 - 8
            d.polygon([(x, 70), (x, 58), (x + 6, 58), (x + 10, 64), (x + 18, 66), (x + 18, 70)], fill=('#ff5a5a', '#40d8a0', '#ffe04a')[q])
        d.polygon([(40, 18), (44, 26), (50, 16), (56, 26), (60, 18), (60, 32), (40, 32)], fill='#ffd040')
        d.rectangle((41, 32, 59, 46), fill='#ffb08a')
        d.rectangle((38, 46, 62, 60), fill='#a04aff')
        a = -.9 + .5 * (i % 2)
        d.line((62, 48, 62 + 20 * math.cos(a), 48 + 20 * math.sin(a)), fill='#e8d0b0', width=4)
        d.rectangle((62 + 20 * math.cos(a) - 6, 44 + 20 * math.sin(a), 62 + 20 * math.cos(a) + 6, 52 + 20 * math.sin(a)), fill='#c8c8d8')
    d.text((3, 1), ('1UP %05d' % (12400 + i * 150 + k * 700)), font=art2d.font(_BEB, 12), fill='#ffffff')
    q = ImageDraw.Draw(im, 'RGBA')
    for y in range(0, h, 3):
        q.line((0, y, w, y), fill=(0, 0, 0, 46))
    return im.resize((w * 2, h * 2), Image.BICUBIC)


@_art
def _blacklight(w=360, h=360, seed=1):
    """carpet of a games arcade under violet light"""
    import random
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#1a0c44')
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y, s, c = r.uniform(0, w), r.uniform(0, h), r.uniform(7, 17), r.choice(('#ff4ab8', '#38e0ff', '#ffe04a', '#7aff8a', '#b070ff'))
        k = r.randrange(5)
        if k == 0:
            _disc(d, x, y, s * .5, outline=c, width=3)
        elif k == 1:
            a = r.uniform(0, 6)
            d.polygon([(x + s * .7 * math.cos(a + q * 2.09), y + s * .7 * math.sin(a + q * 2.09)) for q in range(3)], outline=c, width=3)
        elif k == 2:
            d.line([(x - s, y), (x - s * .5, y - s * .5), (x, y), (x + s * .5, y - s * .5), (x + s, y)], fill=c, width=3)
        elif k == 3:
            art2d._pic(d, 'star', x - s * .6, y - s * .6, x + s * .6, y + s * .6, c, c)
        else:
            d.arc((x - s, y - s * .5, x + s, y + s * .5), 0, 360, fill=c, width=2)
            _disc(d, x, y, s * .45, fill=c)
    return im


@_art
def _bedsheet(lines_, w=1000, h=300, c='#ece2d0', inks=('#c81e2a', '#28203a'), cat=True, seed=0):
    """old bed sheet with hand-painted letters that run, a cat's head at each end"""
    import random
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), c)
    d = ImageDraw.Draw(im)
    for _ in range(14):                                       # old stains, a patch
        x, y, s = r.randrange(w), r.randrange(h), r.randrange(20, 80)
        _layer(im, lambda q: q.ellipse((x - s, y - s * .5, x + s, y + s * .5), fill=(120, 96, 70, 26)), 8)
    d = ImageDraw.Draw(im)
    m = h * .95 if cat else 30
    k = (h - 26) / len(lines_)
    for i, t in enumerate(lines_):
        fo = art2d.fit(d, t, _MARK, w - 2 * m, k * 1.02)
        b = fo.getbbox(t)
        tw = d.textlength(t, font=fo)
        x, y = (w - tw) / 2, 13 + k * i + (k - (b[3] - b[1])) / 2 - b[1]
        ink_ = inks[i % len(inks)]
        for ch in t:                                          # letters dance a little
            a, up = d.textlength(ch, font=fo), r.uniform(-.03, .03) * k
            d.text((x, y + up), ch, font=fo, fill=ink_, stroke_width=max(1, int(k * .02)), stroke_fill=ink_)
            if ch != ' ' and r.random() < .34:
                q, ln = x + a * r.uniform(.3, .7), k * r.uniform(.10, .34)
                y0 = y + b[3] - k * .06
                d.line((q, y0, q, y0 + ln), fill=ink_, width=max(3, int(k * .035)))
                _disc(d, q, y0 + ln, max(2, k * .028), fill=ink_)
            x += a
    if cat:
        for sx, ink_ in ((m * .5, inks[1]), (w - m * .5, inks[1])):
            s, y = h * .27, h * .54
            d.polygon([(sx - s, y), (sx - s * .92, y - s * 1.35), (sx - s * .30, y - s * .74), (sx + s * .30, y - s * .74), (sx + s * .92, y - s * 1.35), (sx + s, y), (sx + s * .70, y + s * .80), (sx, y + s * 1.05), (sx - s * .70, y + s * .80)], fill=ink_)
            for q in (-1, 1):
                d.polygon([(sx + q * s * .20, y - s * .02), (sx + q * s * .72, y - s * .34), (sx + q * s * .62, y + s * .08)], fill='#ffd83a')
            d.polygon([(sx - s * .12, y + s * .28), (sx + s * .12, y + s * .28), (sx, y + s * .42)], fill=inks[0])
            d.line((sx - s * .36, y + s * .62, sx, y + s * .50, sx + s * .36, y + s * .62), fill=c, width=5)
            for q in (-1, 1):
                for e in (-.05, .12):
                    d.line((sx + q * s * .5, y + s * (.40 + e), sx + q * s * 1.45, y + s * (.28 + e * 3)), fill=ink_, width=3)
            d.line((sx + s * .38, y - s * .62, sx + s * .60, y - s * .20), fill=c, width=4)      # a scar
    return im


@_art
def _ringart(w=900, h=520):
    """boxing ring painted on asphalt: ropes, corners, a paw in the middle"""
    import random
    r = random.Random(4)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for q, a in ((14, 230), (44, 200), (70, 170)):
        d.rectangle((q, q * .7, w - q, h - q * .7), outline=(232, 222, 206, a), width=9)
    for x, y, c in ((0, 0, '#d8303a'), (w - 96, 0, '#e8e0d0'), (0, h - 84, '#e8e0d0'), (w - 96, h - 84, '#3a6ae0')):
        d.rectangle((x, y, x + 96, y + 84), fill=c)
    d.ellipse((w / 2 - 150, h / 2 - 120, w / 2 + 150, h / 2 + 120), outline=(255, 216, 58, 230), width=10)
    c = (255, 216, 58, 235)
    d.ellipse((w / 2 - 56, h / 2 - 14, w / 2 + 56, h / 2 + 74), fill=c)
    for q, y in ((-74, -22), (-28, -64), (28, -64), (74, -22)):
        d.ellipse((w / 2 + q - 23, h / 2 + y - 24, w / 2 + q + 23, h / 2 + y + 24), fill=c)
    a = im.getchannel('A')
    n = Image.effect_noise((w // 4, h // 4), 120).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 0 if v < 104 else 255 if v > 132 else (v - 104) * 9)
    im.putalpha(ImageChops.multiply(a, n))
    return im


@_art
def _polaroid(i=0):
    """snapshot of a champion"""
    import random
    from scn.sprites import frame
    r = random.Random(i * 31 + 8)
    im = Image.new('RGBA', (90, 106), '#f4f0e6')
    d = ImageDraw.Draw(im)
    im.paste(_grad(76, 74, *r.choice([('#4a2a5a', '#c86a4a'), ('#2a3a5a', '#8a8a5a'), ('#5a2a2a', '#d8a04a')])), (7, 7))
    if i % 7 == 5:                                            # one year the dog won
        c = '#b8783a'
        d.ellipse((24, 34, 66, 74), fill=c)
        for s in (-1, 1):
            d.polygon([(45 + s * 14, 40), (45 + s * 26, 34), (45 + s * 24, 62), (45 + s * 17, 58)], fill='#7a4a1e')
            _disc(d, 45 + s * 9, 48, 3, fill='#181018')
        d.ellipse((38, 53, 52, 63), fill='#181018')
        d.polygon([(41, 66), (49, 66), (47, 76), (43, 76)], fill='#ff6a7a')
        d.rectangle((26, 72, 64, 80), fill='#ffd040')
    else:
        p, _, _ = frame('town' + 'abcd'[i % 4], ('victory', 'idle')[i % 3 == 1], i % 4)
        p = p.crop((0, 0, p.width, int(p.height * .72)))
        k = 74 / p.height
        p = p.resize((int(p.width * k), 74))
        im.paste(p.convert('RGB'), (45 - p.width // 2, 7), p.getchannel('A'))
        d.rectangle((0, 7, 6, 81), fill='#f4f0e6')
        d.rectangle((83, 7, 90, 81), fill='#f4f0e6')
    t = ('MA', 'RAY', 'THE BAKER', 'LIL', 'NOBODY', 'THE DOG', 'TINY')[i % 7]
    art2d.line(d, t, _MARK, 15, 82, '#28203a', 90)
    return im


# ================================================================================================= helpers for whole fronts
_BRICKS = (('#7a4258', '#5e3048'), ('#6a4a5e', '#523850'), ('#84485a', '#683648'), ('#5c4668', '#483654'), ('#8a5a62', '#6e444e'))


def _wall(i=0):
    """plum brick of the district, five tones"""
    return brick(*_BRICKS[i % 5], grime=.9)


def _front(u0, u1, top, wall, trim='#a08aa4', roof=1.9, cornice=True, **k):
    f = Face(u0, u1, top, wall, trim=stone(trim), frame='#b8a8c4', name='front')
    if cornice:
        f.cornice(**k)
    f.roof(roof)
    return f


def _upper(f, y1, lit=.45, n=None, w=17, h=None, head='hood', colors=('#ffb45c', '#ffc880', '#ff9ac8', '#ffd9a0', '#9ad8ff'), power=0, **k):
    """rows of windows between the roof line and screen line y1; returns their centres"""
    a, r = f.top + 16, R()
    space = y1 - a
    if space < 26:
        return []
    rows = max(1, int(space // 66))
    n = n or max(1, round((f.u1 - f.u0 - 10) / 50))
    hh = h or min(33, max(20, space / rows - 18))
    us = [f.u0 + (f.u1 - f.u0) * (i + .5) / n for i in range(n)]
    if not isinstance(lit, (tuple, list, set)):               # a share of them, never none
        lit = set(r.sample(range(n * rows), max(1, round(n * rows * lit))))
    for j in range(rows):
        y = a + space * j / rows + (space / rows - hh) * .55
        for i, u in enumerate(us):
            f.win(u, y, w, hh, lit=i + j * n in lit, color=r.choice(colors), head=head, power=power,
                  cloth_=r.choice(('#8a3a4a', '#4a4a7a', '#7a4a7a', '#8a6a4a', '#3a6a72')), **{a_: v.get(i + j * n) if isinstance(v, dict) else v for a_, v in k.items()})
    return us


def _room(f, u0, u1, y0, y1, depth=2.8, wall='#b07a6a', lit='#ffb868', e=1.0, floor=None, power=150, color='#ffc88a', n=None, fill=70, zc=3., **k):
    """a lit shop behind glass: walls that glow a little, ceiling lamps, a soft light on what stands in front"""
    s = f.shop(u0, u1, y0, y1, depth=depth, wall=roomwall(wall, lit, e, 0., zc), floor=floor or checker('#2a2438', '#8a7a8a', .4, .3), ceil=k.pop('ceil', None) or flat('#5a4a5a', .9), **k)
    if power:
        s.lamps(power, color, n)
    if fill:
        s.fill(fill, '#ffe6d0')
    glare(core.K, u0 + 2, u1 - 2, y0 + 2, min(y1, 211), lit, 1.5 + .7 * e, f.d + .07)
    return s


def _card(path, u, y, w, h, d, glow=0., rot=0., name='card sharp', **k):
    """picture at a screen place, d metres deep; w, h in metres"""
    return card(path, X(u), Z(y, d), w, h, y=d, glow=glow, rot=rot, name=name, **k)


def _behind(f, u, w=1.05, seed=None):
    """what one sees through a lit glass door: pictures on the far wall, a hanging lamp, coats, a plant"""
    g, d, x, r = f.g, f.d, X(u), R()
    y, k = d + 1.5, r.randrange(3) if seed is None else seed % 3
    g.box(x - w * .9, x + w * .9, y + .06, y + .09, 0, .82, flat(('#8a3a34', '#3a5a6a', '#7a4a6a')[k], .7))
    g.box(x - w * .9, x + w * .9, y + .02, y + .09, .82, .87, flat('#e8d0a0', .6))
    for i, (a, zz, ww, hh) in enumerate(((-.27, 1.28, .30, .36), (.13, 1.36, .24, .24), (.14, 1.08, .24, .18))):
        g.box(x + a - ww / 2, x + a + ww / 2, y + .04, y + .07, zz - hh / 2, zz + hh / 2, flat('#4a2a24', .6))
        g.box(x + a - ww * .38, x + a + ww * .38, y + .03, y + .045, zz - hh * .38, zz + hh * .38, flat(r.choice(('#f0d8a8', '#7ab0c0', '#d88a6a', '#a8c08a')), .7))
    if k == 0:
        pottery(g, x + .30, y - .25, 0, .16, 'fern')
    elif k == 1:
        for a, c in ((-.36, '#4a4a8a'), (-.16, '#8a5a3a')):
            garment(g, x + a, y - .12, 1.42, 'dress', c)
    else:
        st.boxes(g, u + 7, SY(0, y - .35), 2)


def _tag(t, u, y, w, h, d, bg='#f0e6d0', fg='#a81e2a', font_=_BEB, rot=0., glow=.12):
    """small lettered card; lines are parted by |"""
    if '|' in t:
        return _card(_placard(tuple(t.split('|')), bg, fg, int(w * 340), int(h * 340), font_), u, y, w, h, d, glow, rot)
    return _card(art2d.label(t, bg, fg, font_, int(w * 420), int(h * 420)), u, y, w, h, d, glow, rot)


# ================================================================================================= cinema
def postercase(K, u, name='grey', y=(166, 211), head='NOW SHOWING', d=0., c=YELLOW, w=None):
    """lit glass case with a film poster (names: FILMS, or the path of a picture) under a row of small lamps; y = its top and bottom line"""
    g, dd = G('postercase'), d - .12
    z1, z0 = Z(y[0], dd), Z(y[1], dd)
    hz = z1 - z0 - .20
    hw = (w or hz * 240 / 340) / 2
    x, m = X(u), brass()
    g.box(x - hw - .08, x + hw + .08, dd + .03, d, z0 - .05, z1 + .05, paint('#3a1430', .4, .2, .4))
    for a, b, e, h in ((x - hw - .08, x - hw, z0 - .05, z1 + .05), (x + hw, x + hw + .08, z0 - .05, z1 + .05), (x - hw - .08, x + hw + .08, z0 - .05, z0), (x - hw - .08, x + hw + .08, z0 + hz, z1 + .05)):
        g.box(a, b, dd - .03, dd + .04, e, h, m)
    if head:
        _card(art2d.label(head, '#3a1430', '#ffe0a0', _BEB, 360, 50, False), u, SY(z0 + hz + .115, dd - .04), hw * 1.9, .15, dd - .036, .8)
    card(film(name) if name in FILMS else name, x, z0 + hz / 2, hw * 2, hz, y=dd + .015, glow=.85, name='card sharp')
    g.quad(x - hw, x + hw, z0, z0 + hz, dd - .012, glass(refl=.05, dirt=.03))
    bulbs(g, [(x - hw - .04 + (2 * hw + .08) * i / 7, dd - .04, z1 + .055) for i in range(8)], .028, c, 2.4)
    g.build()


def stills(K, u, y=(170, 206), cols=2, rows=3, d=0., seed=0):
    """framed scene photographs beside a cinema door; y = top and bottom line of the frame"""
    g, dd = G('stills'), d - .05
    z1, z0 = Z(y[0], dd), Z(y[1], dd)
    k = (z1 - z0) / rows
    w = k * 1.26 * cols
    g.box(X(u) - w / 2 - .05, X(u) + w / 2 + .05, dd + .02, d, z0 - .05, z1 + .05, paint('#2a1c38', .4, .2, .4))
    for i in range(cols * rows):
        card(_still(seed + i), X(u) - w / 2 + w * (i % cols + .5) / cols, z1 - k * (i // cols + .5), w / cols * .9, k * .88, y=dd + .01, glow=.45, name='card sharp')
    for a in (X(u) - w / 2 - .06, X(u) + w / 2 + .02):
        g.box(a, a + .04, dd - .02, dd + .03, z0 - .06, z1 + .06, brass())
    g.build()


def ropes(K, us, c='#c81e3a', d=-.42, h=.95):
    """brass posts at the x in us with velvet rope between them; None in the list leaves a gap"""
    g, m = G('ropes'), brass()
    for u in us:
        if u is not None:
            g.lathe([(0, .03), (.15, .03), (.16, 0), (.15, .035), (.03, .05), (.022, .10), (.022, h - .06), (.04, h - .04), (.045, h), (.02, h + .04), (0, h + .04)], X(u), d, 0, m, 14)
    for a, b in zip(us, us[1:]):
        if a is not None and b is not None:
            g.wire((X(a) + .03, d, h - .08), (X(b) - .03, d, h - .08), .22, .028, cloth(c, rough=.6))
    g.build()


def redcarpet(K, u0, u1, y0=214, y1=244, c='#a81c34', edge='#e8b84a'):
    """runner from a door to the kerb"""
    g, a, b = G('carpet noink'), D(y1), D(y0)
    g.box(X(u0), X(u1), a, b, .002, .012, carpet(c, rough=.9))
    for u in (u0 + 1.5, u1 - 1.5):
        g.box(X(u) - .035, X(u) + .035, a, b, .010, .015, paint(edge, .5, .3, .3))
    g.build()


def booth(K, u, d=.0, who='townc', name=None, prices=('ADULTS 3.50', 'KIDS 1.75', 'GHOSTS FREE'), c=MAGENTA):
    """ticket booth with a bored clerk who blows bubble gum; stands .55 m out from the wall"""
    x, r = X(u), .55
    g, E, m = G('booth'), paint('#5a1a3a', .3, .15, .3, coat=.3), brass()
    g.lathe([(r, 0), (r, .10), (r - .03, .12), (r - .03, .86), (r + .02, .90), (r + .02, .98), (0, .98)], x, d, 0, E, 8, smooth=False)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        q = (x + (r - .02) * math.cos(a - math.pi / 8), d + (r - .02) * math.sin(a - math.pi / 8))
        g.tube([(q[0], q[1], .12), (q[0], q[1], 2.0)], .022, m, 6)
        if math.sin(a) < 0:
            p0, p1 = [(x + (r - .03) * math.cos(b), d + (r - .03) * math.sin(b)) for b in (a - math.pi / 8, a + math.pi / 8)]
            g.poly([(*p0, .98), (*p1, .98), (*p1, 1.95), (*p0, 1.95)], glass(refl=.08, dirt=.02))
            for i, q in enumerate((.26, .5, .74)):            # fan of gold bars on the base
                b0, b1 = (p0[0] + (p1[0] - p0[0]) * .5, p0[1] + (p1[1] - p0[1]) * .5 - .012), (p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q - .012)
                g.tube([(*b0, .20), (*b1, .80)], .012, m, 5)
    g.lathe([(r + .06, 1.95), (r + .08, 2.0), (r + .06, 2.08), (r * .7, 2.18), (.06, 2.24), (0, 2.24)], x, d, 0, E, 8, smooth=False)
    ring = [(x + (r + .09) * math.cos(a), d + (r + .09) * math.sin(a), 2.02) for a in (math.pi * k / 4 + math.pi for k in range(5))]
    g.tube(ring, .014, tube(c), 6)
    g.tube([(a, b, q + .06) for a, b, q in ring], .014, tube(YELLOW), 6)
    g.box(x - .34, x + .34, d + .18, d + .22, .98, 1.95, roomwall('#c8707a', '#ffb868', 1.5, .8, 2.))
    g.box(x - .28, x - .14, d - .28, d - .16, .98, 1.12, flat('#e8d8b0'))                    # roll of tickets
    g.lathe([(.05, 0), (.05, .06), (0, .06)], x + .30, d - .22, .98, flat('#e04a4a'), 12)
    g.build()
    b = art2d.board(prices, '#f4e8d0', '#c81e2a', '#28203a', 210, 130)
    card(b, x + .02, .62, .56, .34, y=d - r - .015, glow=.25, name='card sharp')
    person(who, x - .06, d + .06, -.22, glow=.75)
    aim(light('SPOT', (x + .10, d - .95, 2.3), 150, '#ffe0b0', .12, spot=44), (x - .03, d, 1.25))
    light('POINT', (x + .05, d - .10, 1.86), 16, '#ffd8a0', .06)
    q = G('gum')                                             # the clerk's only hobby
    q.ball(0, 0, 0, .1, flat('#ff8ac0', .15, .6), 12)
    o = q.build()
    o.location = (x + .115, d - .05, 1.245)

    def blow(i):
        k = (.12, .34, .58, .80, 1., .12)[i]
        o.scale = (k,) * 3
        o.location.x = x + .085 + .07 * k
    K.anim(name or _name('gum', u), (u - 5, u + 13, SY(1.42, d), SY(1.06, d)), 6, 5, blow, wait=[2, 7])


def searchlight(K, u, y, length=150, angle=0., c='#c8d8ff', d=4., amp=9., speed=.22, name=None):
    """beam that sweeps the sky behind a roof; u, y = its foot, length in units"""
    z, h = Z(y, d), length / S / CT
    with grab() as o:
        card(_beam(), X(u), z + h / 2, h * .30, h, y=d, glow=.9, tint=c, name='beam noink')
    if angle:
        for q in o:
            q.rotation_euler = (0, math.radians(angle), 0)
            q.location = (X(u) - (X(u) * math.cos(math.radians(angle)) + z * math.sin(math.radians(angle))), 0, z - (-X(u) * math.sin(math.radians(angle)) + z * math.cos(math.radians(angle))))
    K.sprite(name or _name('beam', u), 'sway', u, y, o, amp=amp, speed=speed)


def canopy(K, u0, u1, y0=128, y1=158, rows=('TONIGHT - THE GREY MAN', 'FIGHT NITE 10 PM'), d=0., out=1.5, c=MAGENTA, c2=CYAN, power=130, red=(0,), gaps='', dead=False, name=None, seed=0):
    """cinema canopy: letter board (rows = its lines, a few letters hang crooked), running lamps round it, neon along the top. y0 .. y1 = the board on screen.
    dead = the lamps are out and the lines are dark (closed theatre); gaps = numbers of letters that have fallen off, as text: '3,7'"""
    dd, x0, x1 = d - out, X(u0), X(u1)
    z1, z0 = Z(y0, dd), Z(y1, dd)
    g, E = G('canopy'), paint('#8a1c3a' if not dead else '#5a3a44', .35, .3 if not dead else .8, .4, under='#4a3038')
    g.box(x0, x1, dd + .05, d, z0 + .06, z1 - .04, E, top=tar())
    g.box(x0 - .06, x1 + .06, dd - .02, dd + .12, z1, z1 + .13, E)
    g.box(x0 - .06, x1 + .06, dd - .02, dd + .12, z0 - .12, z0, E)
    for a in (x0 - .10, x1 - .04):                            # rounded fins at the corners
        g.box(a, a + .14, dd - .06, dd + .2, z0 - .16, z1 + .34, E)
        g.box(a + .04, a + .10, dd - .08, dd - .05, z0 - .10, z1 + .28, chrome() if dead else tube(c2))
    for q in (z0 - .125, z1 + .125):
        g.box(x0 - .05, x1 + .05, dd - .035, dd - .01, q - .012, q + .012, brass())
    if out > .9:
        for i in range(max(2, round((u1 - u0) / 90))):        # chains to the wall
            a = x0 + (x1 - x0) * (i + .5) / max(2, round((u1 - u0) / 90))
            g.tube([(a, dd + .15, z1), (a, d, z1 + out * .75)], .014, iron(), 5)
    g.build()
    w, h = X(u1 - u0), z1 - z0
    card(_letterboard(tuple(rows), int((u1 - u0) * 4), int((y1 - y0) * 4), seed, red, gaps), (x0 + x1) / 2, (z0 + z1) / 2, w, h, y=dd + .02, glow=.10 if dead else .92, name='card sharp', tint='#b8a8a8' if dead else None)
    yy = dd - .05
    p = [(x0 + .06, yy, z1 + .065), (x1 - .06, yy, z1 + .065), (x1 - .06, yy, z0 - .06), (x0 + .06, yy, z0 - .06)]
    if dead:
        q = G('dead bulbs')
        r = R()
        for a in _along(p, .20, True):
            if r.random() < .6:
                q.lathe([(0, -.034), (.026, -.02), (.034, 0), (.02, .03)], *a, flat('#6a5a60', .2), 7, 'y')
        q.build()
        return
    chasers(K, _along(p, .20, True), name or _name('canopy', u0))
    lines(K, u0 + 2, u1 - 2, (y0 - 7.2, y0 - 9.6), (c, c2), dd + .1, .02, power=0)
    if power:
        n = max(1, round((u1 - u0) / 190))
        for i in range(n):
            a = x0 + (x1 - x0) * (i + .5) / n
            light('AREA', (a, dd * .55, z0 - .05), power, '#ffcf98', w / n * .8, (0, 0, 0), out * .6)
        light('AREA', ((x0 + x1) / 2, dd - .12, (z0 + z1) / 2), power * 1.1, '#ffe2b8', w * .9, (math.radians(-64), 0, 0), h)
    glare(K, u0 + 3, u1 - 3, y0 + 2, y1 - 2, '#ffd8a8', 2.6, dd - .06)
    K.glow((u0 + u1) / 2, (y0 + y1) / 2, (u1 - u0) * .45, '#ffd8a0', .13)


def _mask(g, x, z, h, happy, m, dark):
    """theatre mask in plaster, h metres high"""
    face = [(-.36, .42), (0, .50), (.36, .42), (.40, .10), (.30, -.26), (0, -.52), (-.30, -.26), (-.40, .10)]
    out = _smooth(face + face[:1], n=4)[:-1]
    g.slab([(x + a * h, z + b * h) for a, b in out][::-1], -.10, 0., m)
    k = 1 if happy else -1
    for s in (-1, 1):
        eye = [(.07, .10 + .03 * k), (.17, .19), (.29, .10 - .05 * k + .05), (.18, .06)]
        g.poly([(x + s * a * h, -.104, z + b * h) for a, b in (eye if s > 0 else eye[::-1])][::-1], dark)
        g.tube([(x + s * a * h, -.11, z + b * h) for a, b in ((.05, .23 - .06 * k), (.17, .29), (.31, .23 - .02 * k))], .016, m, 5)
    mouth = [(-.22, -.10 - .05 * (1 - k)), (0, -.17 + .05 * (1 - k)), (.22, -.10 - .05 * (1 - k)), (.13, -.28 - .02 * (1 - k)), (0, -.34 + .03 * (1 - k)), (-.13, -.28 - .02 * (1 - k))]
    g.poly([(x + a * h, -.104, z + b * h) for a, b in mouth[::-1]], dark)
    g.tube([(x, -.11, z + .16 * h), (x + .02, -.14, z - .02 * h), (x, -.11, z - .03 * h)], .02, m, 5)
    for s in (-1, 1):                                         # ribbons
        g.tube([(x + s * .38 * h, -.05, z + .25 * h), (x + s * .62 * h, -.05, z + .12 * h), (x + s * .56 * h, -.05, z - .22 * h), (x + s * .74 * h, -.05, z - .45 * h)], .022, m, 5)


def cinema(K, u0, u1, top, title='ORPHEUM', rows=('TONIGHT - THE GREY MAN', 'FIGHT NITE 10 PM'), films=('grey', 'ledger', 'pigeon', 'canal'), y=(128, 158), tower=(24, 113), who='towna', carpet_=True, beams=True, wall=None):
    """picture palace, 300 units or wider: tall sign with running lamps, stepped tower with rays, canopy with letter board, lobby behind brass doors,
    ticket booth, poster cases (films), stills, red carpet. y = board of the canopy, tower = top and bottom of the tall sign. Returns the Face"""
    c, w, r = (u0 + u1) / 2, u1 - u0, R()
    W_, T = wall or stucco('#8a6a92', .7, .4, '#6a5074', .2), stone('#c8a8c0', speck=.1)
    f = Face(u0, u1, top, W_, trim=T, frame='#e8c878', name='cinema')
    g, G_ = f.g, brass()
    f.roof(2.6)
    f.coping(h=.16)
    # the middle of the front stands forward and steps up like an organ
    for i, (hw, up, out) in enumerate(((66, 0, .10), (50, 13, .18), (34, 23, .26))):
        za = f.z(y[0] - 2)
        g.box(X(c - hw), X(c + hw), -out, .30 + i * .4, za, f.z(top - up), T if i != 1 else paint('#5a2a6a', .5, .2, .4))
        g.box(X(c - hw) - .04, X(c + hw) + .04, -out - .04, .34 + i * .4, f.z(top - up), f.z(top - up) + .09, G_)
        for sd in (-1, 1):
            a = X(c + sd * (hw - 2.6))
            g.box(a - .045, a + .045, -out - .03, -out, za, f.z(top - up) - .10, G_)
    q = G('neon tower')
    for sd in (-1, 1):
        for i, (hw, up, out) in enumerate(((60, 0, .10), (44, 13, .18))):
            a = X(c + sd * hw)
            q.tube([(a, -out + .02, f.z(y[0] - 16)), (a, -out - .05, f.z(y[0] - 17)), (a, -out - .05, f.z(top - up + 6)), (a, -out + .02, f.z(top - up + 5))], .017, tube((CYAN, MAGENTA)[i]), 6)
    q.build()
    # side walls: tall windows of coloured glass between fluted piers, a band of gold zigzag, two masks
    side, zz = w / 2 - 66, f.z(y[0] - 21)
    n = max(1, round(side / 64))
    for sd in (-1, 1):
        for i in range(n):
            u = c + sd * (66 + side * (i + .5) / n)
            hh = y[0] - top - 58
            if hh > 16:
                f.win(u, top + 24, min(24, side / n * .42), hh, 'arch', 'bare', True, ('#ff9ac0', '#c08aff')[i % 2], head='stone', power=0, tone='#e8a8b8')
                for k in (.25, .5, .75):
                    g.box(X(u) - .30, X(u) + .30, .09, .115, f.z(top + 24 + hh * k) - .012, f.z(top + 24 + hh * k) + .012, G_)
        for i in range(n + 1):
            a = X(c + sd * (66 + side * i / n - (4 if i == n else 0) + (4 if i == 0 else 0)))
            for k in (-.10, 0, .10):
                g.box(a + k - .035, a + k + .035, -.07, .01, f.z(y[0] - 14), f.z(top + 5), T)
        a, b = sorted((X(c + sd * 67), X(c + sd * w / 2)))
        k = a
        while k < b - .12:
            g.poly([(k, -.03, zz - .12), (k + .24, -.03, zz - .12), (k + .12, -.03, zz + .14)], G_)
            k += .24
        g.box(a, b, -.05, .01, zz - .16, zz - .12, G_)
        g.box(a, b, -.05, .01, zz + .15, zz + .19, G_)
        _mask(g, X(c + sd * (66 + 15)), f.z(top + 23), .74, sd < 0, T, flat('#3a1c3a', .9))
    # lobby
    a, b = c - 74, c + 74
    s = _room(f, a, b, y[1] + 1, 214.2, 3., '#d8705a', '#ffb060', 2.0, carpet('#7a1c30', '#c8903a', .45), 210, '#ffc080', 2, 130, headroom=.7, frame='brass', mull=(c - 20, c + 20))
    x0, x1 = s.x0, s.x1
    s.g.box(x0, x1, s.y1 - .03, s.y1, .0, .9, paint('#5a1428', .4, .2, .3))
    s.g.box(x0, x1, s.y1 - .05, s.y1, .9, .95, G_)
    px = X(c + 50)                                           # the popcorn machine
    s.g.box(px - .36, px + .36, 2.0, 2.6, 0, .85, paint('#c81e2a', .3, .1, .2))
    for i in range(5):
        s.g.box(px - .34 + i * .16, px - .28 + i * .16, 1.985, 2.0, .06, .80, flat('#f4e8d0'))
    s.g.box(px - .36, px + .36, 2.0, 2.6, 1.55, 1.75, paint('#c81e2a', .3, .1, .2))
    for i in range(60):
        s.g.ball(px + r.uniform(-.31, .31), 2.1 + r.uniform(0, .3), .88 + abs(r.gauss(0, .16)), .035, flat(r.choice(('#fff0c0', '#ffe08a', '#fff8e0')), .8), 5)
    s.g.box(px - .33, px + .33, 2.55, 2.58, .85, 1.55, emit('#ffd070', 3, 1.7))
    s.g.quad(px - .36, px + .36, .85, 1.55, 1.99, glass(refl=.05, dirt=0.))
    _tag('POPCORN', U(px), SY(1.65, 1.98), .6, .16, 1.98, '#fff0d0', '#c81e2a')
    for i, nm in enumerate(('toaster', 'pier')):
        card(film(nm), X(c - 58 + i * 22), 1.62, .62, .88, y=s.y1 - .04, glow=.5, name='card sharp')
    for sd in (-1, 1):                                        # pairs of brass doors with round panes
        for k in (0, 1):
            m = X(c + sd * (33.5 + 27 * k))
            for q0, q1, e0, e1 in ((-.46, -.37, 0, 2.02), (.37, .46, 0, 2.02), (-.46, .46, 0, .34), (-.46, .46, 1.90, 2.02)):
                g.box(m + q0, m + q1, .04, .10, e0, e1, G_)
            g.quad(m - .37, m + .37, .34, 1.90, .07, glass('#ffe0d0', .08, dirt=.02))
            g.box(m - .37, m + .37, .0, .04, .98, 1.03, G_)
    person('towna', X(c - 48), 1.5, dress=3, glow=.35)
    person('townd', X(c + 34), 1.9, dress=5, glow=.35, flip=True)
    f.done()
    canopy(K, u0 + 10, u1 - 10, *y, rows)
    vertical(K, title, c, *tower, 1.14, YELLOW, '#5a1430', run=True, dead=None, border_=None, top='star', power=90, name='tower')
    for sd in (-1, 1):                                        # light from the canopy roof up the walls
        aim(light('AREA', (X(c + sd * w * .29), -1.3, Z(y[0] - 6, -1.3)), 210, (VIOLET, MAGENTA)[sd > 0], 3., None, .5), (X(c + sd * w * .29), .2, f.z(top + 20)))
    booth(K, c, who=who)
    us = (c - w * .435, c - w * .325, c + w * .325, c + w * .435) if w >= 360 else (c - w * .42, c + w * .42)
    for u, nm in zip(us, films):
        postercase(K, u, nm, (y[1] + 9, 210), 'NOW SHOWING' if u < c else 'COMING SOON')
    if w >= 360:
        stills(K, c - w * .235, (y[1] + 13, 205), 2, 3)
        stills(K, c + w * .235, (y[1] + 13, 205), 2, 3, seed=9)
    if carpet_:
        redcarpet(K, c - 34, c + 34)
        ropes(K, (c - 66, c - 38, None, c + 38, c + 66))
    if beams:
        searchlight(K, c - w * .36, top + 4, top + 70, -14)
        searchlight(K, c + w * .36, top + 4, top + 70, 12, speed=.29)
    return f


# ================================================================================================= food
def _open(f, u0, u1, y0, depth, wall, lit, e, zc=3., floor=None, headroom=.35):
    """an opening without glass, down to the ground, with a glowing room behind; returns the Shop"""
    from .arch import Shop
    xa, xb, zt = X(u0), X(u1), f.z(y0)
    f.holes.append((xa, xb, 0., zt))
    glare(core.K, u0 + 2, u1 - 2, y0 + 2, 206, lit, 1.5 + .7 * e, f.d + .07)
    return Shop(f.g, xa, xb, zt + headroom, depth, roomwall(wall, lit, e, 0., zc), floor or checker('#2a2438', '#8a7a8a', .4, .3), flat('#4a3a4a', .9), y0=f.d + f.thick)


def _tilt(path, x, y, z, w, h, ang, glow=0., turn_=0., name='card sharp'):
    """picture that leans back by ang degrees; x, y, z = its centre in metres"""
    o = card(path, 0, 0, w, h, y=0, glow=glow, name=name)
    o.rotation_euler, o.location = (math.radians(-ang), 0, math.radians(turn_)), (x, y, z)
    return o


def _cast(cid, x, y, z, anim, n, flip=False, dress=0, glow=.6, start=0, **k):
    """the first n pictures of a movement, hidden but one; returns pose(i)"""
    from scn.sprites import count
    m = count(cid, anim)
    obs = [person(cid, x, y, z, anim, (start + i) % m, flip, glow, dress=dress, **k) for i in range(min(n, m))]

    def pose(i):
        for j, o in enumerate(obs):
            o.hide_render = j != i % len(obs)
    pose.objects = obs
    return pose


def _oven(K, g, x, y, w=1.9, h=1.45, z=.56, name=None, plate='SINCE 1931'):
    """brick oven with a wood fire that wavers; y = its face, in metres"""
    B, S_, z = brick('#b86a50', '#84443a', grime=.6), brick('#8a4a3e', '#6a342e', w=.16, h=.09), z
    g.holes(x - w / 2, x + w / 2, 0, h, [(x - .42, x + .42, z, z + .42)], y, y + .12, B)
    g.box(x - w / 2, x + w / 2, y + .12, y + .8, h - .1, h, B)
    g.ring(x, 0, z, .42, .62, y - .03, y + .06, S_, 14, 0., math.pi)
    g.box(x - .62, x + .62, y - .22, y + .02, z - .07, z, stone('#b8a89a'))
    g.box(x - .42, x + .42, y + .02, y + .62, z - .02, z, stone('#5a4a48'))
    g.box(x - w / 2 - .05, x + w / 2 + .05, y - .10, y + .8, h, h + .09, stone('#a8948a'))
    g.lathe([(.26, 0), (.20, .30), (.20, 1.4)], x, y + .35, h + .09, steel(), 16)
    g.box(x - .46, x + .46, y + .60, y + .64, z, z + .5, flat('#3a1410', .9))
    fl = [card(_fire(i), x, z + .22, .74, .50, y=y + .46, glow=2.1, name='card noink') for i in range(4)]
    la = light('POINT', (x, y - .12, z + .22), 40, '#ff8a38', .12)

    def burn(i):
        for j, o in enumerate(fl):
            o.hide_render = j != i
        la.data.energy = (40, 26, 46, 33)[i]
    K.anim(name or _name('fire', U(x)), (U(x - .72), U(x + .72), SY(z + .62, y), SY(z - .30, y)), 4, 7, burn)
    for a in (-.18, .02, .20):
        g.rod((x + a - .16, y + .42, z + .05), (x + a + .14, y + .5, z + .07), .045, wood('#4a3024'), 7)
    if plate:
        card(art2d.label(plate, '#2a1c20', '#ffcf6a', _BEB, 300, 64, False), x, h - .17, .94, .20, y=y - .012, glow=.2, name='card sharp')


def pizza(K, u0, u1, top, name='PIZZA', family='Sal & Daughter', wall=None, who='townb', door='r', c=RED, power=90):
    """pizza shop, 130 units or wider: wood fire in a brick oven, a cook who throws the dough, pies on stands in the window, neon slice. door = l or r"""
    f, sd = _front(u0, u1, top, wall or _wall(4)), 1 if door == 'r' else -1
    g = f.g
    _upper(f, 100)
    du = u1 - 19 if sd > 0 else u0 + 19
    a, b = (u0 + 7, u1 - 38) if sd > 0 else (u0 + 38, u1 - 7)
    s = _room(f, a, b, 151, 206, 1.9, '#ecc89c', '#ffb060', 1.5, checker('#a82a2a', '#e8dcc8', .35, .3), 150, '#ffc890', base_mat=checker('#c8302e', '#efe6d4', .14, .25), frame='#c8302e', fill=80)
    f.door(du, 1.05, 2.12, 'glass', '#c8302e', lit=True, glow='#ffb868', sign='OPEN TIL 4')
    f.band(146, .10, .07, paint('#e8dcc8', .4))
    _behind(f, du)
    # inside
    ox = s.x0 + 1.12 if sd > 0 else s.x1 - 1.12
    _oven(K, g, ox, s.y1 - .62)
    zc = .74
    g.box(s.x0, s.x1, s.y0 + .10, s.y0 + .62, zc - .06, zc, stone('#d8d0c8', rough=.25))
    g.box(s.x0, s.x1, s.y0 + .30, s.y0 + .60, 0, zc - .06, flat('#8a3a30'))
    s.goods(s.x0 + .05, s.x1 - .05, .36, s.y0 + .18, ('#c8302e', '#e89a2a', '#3a8a4a', '#f0e0c0', '#6a3a1a'), 'bottle', (.24, .27), .05)
    g.box(s.x0, s.x1, s.y0 + .06, s.y0 + .30, 0, .355, flat('#e8d8c0'))
    n, cx, k = max(3, int((s.x1 - s.x0) / .60)), ox + sd * 1.28, 0
    for i in range(n):
        x = s.x0 + .10 + (s.x1 - s.x0 - .20) * (i + .5) / n
        if abs(x - ox) < .42:                                 # nothing in front of the fire but the peel
            continue
        k += 1
        if abs(x - cx) < .36:                                 # where the cook works: dough balls, rolling pin, flour
            for e in (-.16, 0, .15):
                g.lathe([(.07, 0), (.075, .03), (.04, .065), (0, .07)], x + e, s.y0 + .34, zc, flat('#f8e8c8', .8), 12)
            g.rod((x - .24, s.y0 + .20, zc + .04), (x + .24, s.y0 + .24, zc + .04), .035, wood('#d8a868'), 9)
        elif k % 3 == 0:                                      # a stack of boxes instead of a pie
            for e in range(4):
                g.box(x - .22 + .012 * (e % 2), x + .22 + .012 * (e % 2), s.y0 + .16, s.y0 + .56, zc + .055 * e, zc + .05 + .055 * e, flat('#e8d8b8', .8))
            _tag('HOT', U(x), SY(zc + .11, s.y0 + .15), .30, .15, s.y0 + .150, '#e8d8b8', '#c81e2a')
        else:
            g.lathe([(.12, 0), (.02, .02), (.02, .08), (0, .08)], x, s.y0 + .36, zc, chrome(), 12)
            _tilt(_pie(i + int(u0)), x, s.y0 + .34, zc + .17, .52, .52, 46, .22)
    m = art2d.board(('TONIGHT', 'SLICE .75', 'WHOLE PIE 6.00', 'HALF PIE 6.00', 'ADVICE FREE'), '#2c2430', '#ffcf6a', '#f4e8d4', 260, 230)
    mx = s.x1 - .62 if sd > 0 else s.x0 + .62
    card(m, mx, 1.06, .96, .84, y=s.y1 - .03, glow=.6, name='card sharp')
    # the cook and his dough
    x, y = cx, s.y0 + .95
    pose = _cast(who, x, y, -.40, 'victory', 4, sd < 0, 2)
    q = G('dough')
    q.lathe([(.25, .0), (.27, .02), (.24, .035), (0, .02)], 0, 0, 0, flat('#f8e8c8', .8), 20)
    o = q.build()

    def throw(i):
        k = i / 8
        pose(i // 2)
        o.location = (x + .02, y - .05, 1.50 + .30 * math.sin(math.pi * k) ** .8)
        o.rotation_euler = (.35 + .9 * math.sin(2 * math.pi * k), .5 * math.cos(2 * math.pi * k), 0)
    K.anim(_name('dough', u0), (U(x) - 16, U(x) + 16, 152, 200), 8, 10, throw, wait=[1, 5], runs=3)
    f.done()
    # signs
    word(K, name, (u0 + u1) / 2 + sd * -8 + 14, 126, .66, c, face='#5a141c', power=power)
    shape(K, 'slice', (u0 + u1) / 2 + sd * -8 - 36, 126, 1.0, out=.18, power=0)
    script(K, family, (u0 + u1) / 2, 104, .27, YELLOW, _LOB, power=0, glow=0., buzz=None)
    st.sandwich(K, du + sd * -26, 224, _placard(('SPECIAL', 'HOT SLICE 75c', 'COLD SLICE 75c', 'SAME SLICE'), '#2c2430', '#f4e8d4', 250, 380, pc='#ff9a5a'))
    return f


def lantern(K, u, y, h=.42, c='#ff5a34', d=-.45, name=None, power=0, label=None, cord=.30):
    """paper lantern that swings; u, y = its middle on screen, h = height in metres"""
    x, z = X(u), Z(y, d)
    with grab() as o:
        g = G('lantern')
        g.lathe([(.10, -h / 2), (.30 * h / .42 * .8, -h * .36), (.34 * h / .42 * .8, 0), (.30 * h / .42 * .8, h * .36), (.10, h / 2)], x, d, z, emit(c, 3., 1.5), 18)
        for k in range(-3, 4):
            r = .272 * h / .42 * math.sqrt(max(.1, 1 - (k / 4.6) ** 2)) + .004
            g.tube([(x + r * math.cos(a * math.pi / 8 + math.pi), d + r * math.sin(a * math.pi / 8 + math.pi), z + k * h * .125) for a in range(9)], .006, flat(shade(c, -.45), .8), 4)
        for e in (-h / 2, h / 2):
            g.lathe([(.11, -.02), (.12, 0), (.11, .02)], x, d, z + e, flat('#1c1420', .5), 14)
        g.tube([(x, d, z + h / 2), (x, d, z + h / 2 + cord)], .007, rubber(), 4)
        g.tube([(x, d, z - h / 2), (x, d, z - h / 2 - .14)], .014, flat('#ffd060', .6), 5)
        g.build()
        if label:
            text(label, x, z, h * .42, flat('#2a1018', .7), _BEB, y=d - .30, ext=.003, bev=0, name='text')
    K.sprite(name or _name('lantern', u), 'sway', u, SY(z + h / 2 + cord, d), o, amp=3.5, speed=.8 + (u % 7) * .05)
    if power:
        light('POINT', (x, d - .1, z - h), power, c, .2)
    _halo(K, u, y, 26, c, .16)


def noodles(K, u0, u1, top, name='NOODLES', script_='Midnight', wall=None, who=('townd', 'townc'), panels=None, power=70):
    """noodle counter without a front window, 110 units or wider: steaming pots, split curtain with one letter per cloth, swinging lanterns, menu strips, a pigeon that waves, one guest"""
    f = _front(u0, u1, top, wall or _wall(3))
    g, r, c, T = f.g, R(), (u0 + u1) / 2, paint('#7a2430', .4, .2, .4)
    _upper(f, 106)
    a, b = u0 + 9, u1 - 9
    s = _open(f, a, b, 146, 1.6, '#d8905a', '#ff9a4a', 1.6)
    s.lamps(150, '#ffb870', max(1, round(s.w / 3)))
    s.fill(70, '#ffd8b0')
    for u in (a, b):                                          # timber posts and lintel
        g.box(X(u) - .09, X(u) + .09, -.12, .1, 0, f.z(144), T)
    g.box(X(a) - .52, X(b) + .52, -.16, .1, f.z(147), f.z(141), T)
    # counter
    zt = 1.0
    g.box(X(a) + .09, X(b) - .09, -.14, .42, zt, zt + .055, wood('#c88a4a'))
    k = X(a) + .09
    while k < X(b) - .12:
        g.box(k + .008, min(k + .17, X(b) - .09) - .008, .0, .05, 0, zt, wood('#8a4a30', along='z'))
        k += .17
    g.box(X(a) + .09, X(b) - .09, -.03, .0, .12, .16, brass())
    # stove with two pots
    y1, w = s.y1 - .30, X(b) - X(a)
    zs = .62
    g.box(s.x0, s.x1, y1 - .35, s.y1, 0, zs, steel())
    for i, q in enumerate((.26, .52)):
        x = X(a) + w * q
        g.lathe([(.24, 0), (.26, .04), (.26, .36), (.28, .38), (.28, .40), (.24, .40), (.24, .34), (0, .34)], x, y1 - .05, zs, steel(), 20)
        for e in range(5):
            g.poly([(x - .16 + e * .08, y1 - .33, zs), (x - .11 + e * .08, y1 - .33, zs), (x - .135 + e * .08, y1 - .33, zs + .08)], emit('#4a90ff', 6, 1.6))
        K.add_ambient('steam', U(x), SY(zs + .5, y1), rate=1.1)
    for z in (1.14, 1.38):                                    # bowls on shelves
        s.shelf(s.x0 + .05, s.x1 - .05, z, .26, T)
        x = s.x0 + .2
        while x < s.x1 - .2:
            if r.random() < .82:
                for e in range(r.randrange(1, 5)):
                    g.lathe([(.04, 0), (.085, .05), (.09, .06), (.08, .06), (0, .02)], x, s.y1 - .15, z + e * .024, flat(r.choice(('#e8e0d0', '#3a6aa8', '#c83a30', '#e8e0d0')), .3), 12)
            x += .23
    items = ('BROTH 1.50', 'DUMPLINGS 1.25', 'EGG .30', 'SURPRISE 2.00', '2ND SURPRISE .50', 'SILENCE FREE')
    m = max(3, int(w / .72))
    for i, t in enumerate(items[:m]):                         # menu strips under the curtain
        x = X(a) + .34 + (w - .62) * i / (m - 1)
        if abs(x - (X(a) + w * .40)) > .42:
            card(art2d.label(t, ('#fff0d0', '#ffe08a', '#ffd0c0')[i % 3], '#a81e2a', _BEB, 210, 62), x, 1.70 - .05 * (i % 2), .50, .15, y=s.y0 + .10, glow=.6, rot=r.uniform(-.04, .04), name='card sharp')
    # bowls, chopsticks, sauce on the counter
    for i in range(int(w / .8)):
        x = X(a) + .45 + i * .8 + r.uniform(-.1, .1)
        if i % 2 == 0:
            g.lathe([(.06, 0), (.13, .09), (.14, .10), (.12, .10), (0, .07)], x, .02, zt + .055, flat('#c83a30', .3), 16)
            g.tube([(x - .02, .0, zt + .14), (x + .16, -.03, zt + .24)], .006, wood('#d8b070'), 4)
            K.add_ambient('steam', U(x), SY(zt + .2, 0), rate=.45)
        else:
            for e, cc in ((0, '#8a1c18'), (.09, '#2a1a18'), (.18, '#d89a30')):
                g.lathe([(.028, 0), (.032, .09), (.012, .12), (.012, .15), (0, .15)], x + e, .06, zt + .055, flat(cc, .25), 9)
    # the house pigeon raises one wing for luck
    px = X(b) - .42
    g.lathe([(.075, 0), (.095, .05), (.09, .12), (.055, .19), (.05, .22), (.062, .26), (.045, .31), (0, .325)], px, .10, zt + .055, paint('#e8c85a', .2, .05, .1), 16)
    g.lathe([(.045, 0), (0, .07)], px - .055, .06, zt + .31, flat('#e88a2a'), 6, 'y')
    g.ball(px - .02, .045, zt + .33, .012, flat('#181018', .2), 6)
    g.box(px - .10, px + .10, .0, .2, zt + .055, zt + .075, flat('#c81e2a', .5))
    wing = G('wing')
    wing.slab([(-.03, 0), (.03, 0), (.05, .10), (.02, .19), (-.02, .16), (-.045, .08)], -.012, .012, paint('#f4dc8a', .2, .05, .1))
    wo = wing.build()

    def wave(i):
        wo.location, wo.rotation_euler = (px + .085, .05, zt + .19), (0, .35 + .55 * (i == 1), 0)
    K.anim(_name('lucky', u1), (U(px) - 6, U(px) + 11, SY(zt + .48, .05), SY(zt + .10, .05)), 2, 1.6, wave)
    # split curtain
    n = len(name)
    q = (X(b) - X(a) - .3) / n
    zz = f.z(147) - .02
    for i, ch in enumerate(name):
        x = X(a) + .15 + q * (i + .5)
        g.sheet(lambda uu, v, x=x, i=i: (x + (uu - .5) * q * .95, -.17 + .02 * math.sin(uu * 7 + i) * (1 - v), zz - .46 + .46 * v), 8, 3, cloth('#28306a' if i % 2 else '#30387a'))
        _face(ch, U(x), SY(zz - .24, -.20), .31, _BUN, 0, .20, q * .8, flat('#f8eed8', .8), .004)
    g.rod((X(a), -.17, zz), (X(b), -.17, zz), .018, wood('#c89a5a'), 6)
    # people
    pose = _cast(who[0], X(a) + w * .40, y1 - .55, -.16, 'talk', 4, dress=4)
    K.anim(_name('cook', u0), (U(X(a) + w * .40) - 14, U(X(a) + w * .40) + 16, 161, 186), 4, 4, pose, wait=[1, 4])
    if len(who) > 1:
        living(_name('guest', u0), who[1], X(b) - 1.15, -.40, 0., 'idle', 6, 5, dress=1, glow=.5)
    f.done()
    word(K, script_.upper() if not name else name, c + 14, 122, .46, YELLOW, _RIG, face='#6a1c24', power=power)
    script(K, script_, c + 8, 104, .30, MAGENTA, _YEL, power=0, buzz=None, glow=0.)
    shape(K, 'bowl', c - w * S * .5 + 8, 113, 1.05, out=.16, power=0)
    for i, u in enumerate((a - 10, b + 10)):
        lantern(K, u, 163, .50, ('#ff5a34', '#ffb040')[i % 2], -.10 - .30, cord=.20)
        g_ = G('sign')
        g_.box(X(u) - .03, X(u) + .03, -.43, -.12, f.z(145), f.z(143), T)
        g_.build()
    light('POINT', (X(c), -.75, 1.9), 60, '#ff9a58', .3)
    return f


def kiosk(K, u, w=2.7, name='NEWS SMOKES GUM', who='towna', c='#2a6a58', d=-.02, power=60):
    """newsstand against a wall: magazines on strings, papers under a brick, gumball glass, a seller who reads his own stock, a cat. u = its middle, w = width in metres"""
    x, y0, r = X(u), d - .50, R()
    g, E, a, b = G('kiosk'), paint(c, .4, .3, .5, under='#4a3a34'), x - w / 2, x + w / 2
    g.box(a, b, y0, d, 0, .92, E)
    n = max(3, round(w / .62))
    for i in range(n):                                        # panels
        p, q = a + (w * i / n) + .05, a + (w * (i + 1) / n) - .05
        g.box(p, q, y0 - .02, y0, .12, .80, paint(shade(c, .12), .4, .3, .5))
    g.box(a - .06, b + .06, y0 - .10, d, .92, .97, wood('#8a5a3a'))
    top = 2.30
    g.box(a, b, d - .04, d, .97, top, roomwall('#d8a878', '#ffc070', 1.9, .9, 2.4))
    for p in (a, b - .06):
        g.box(p, p + .06, y0, d, .97, top, E)
    g.box(a - .12, b + .12, y0 - .16, d, top, top + .08, E, top=tar())
    g.box(a - .06, b + .06, y0 - .12, y0 - .06, top + .08, top + .52, paint('#1c2440', .4, .2, .4))
    for k in range(int((w + .2) / .3)):                       # scalloped tin edge
        p = a - .10 + k * .3
        g.lathe([(.15, 0), (.15, .01), (0, .012)], p + .15, y0 - .165, top, paint('#e8dcc8' if k % 2 else '#c8302e', .5, .3, .4), 14, 'y')
    packs = ('#c8302e', '#e8dcc8', '#2c62a0', '#d8a83a', '#3a8a6a', '#e8e0d0', '#8a3a6a')
    for z in (1.18, 1.36, 1.54):                              # packets
        g.box(a + .06, b - .06, d - .16, d - .04, z - .02, z, wood('#6a4030'))
        p = a + .10
        while p < b - .14:
            cc = r.choice(packs)
            for _ in range(r.randrange(2, 5)):
                if p < b - .14:
                    g.box(p, p + .052, d - .13, d - .09, z, z + .10, flat(cc, .5))
                    g.box(p + .006, p + .046, d - .133, d - .13, z + .045, z + .075, flat('#f4ead8' if cc != '#e8dcc8' else '#c8302e', .6))
                    p += .060
            p += .02
    g.tube([(a + .05, y0 + .03, top - .20), (b - .05, y0 + .03, top - .20)], .006, rubber(), 4)
    for i in range(int(w / .30)):                             # magazines on a string
        q = a + .20 + i * .30
        card(art2d.cover(i + int(u) % 7), q, top - .33, .22, .28, y=y0 + .02, glow=.4, rot=r.uniform(-.06, .06), name='card sharp')
    p = a + .28
    for i, hh in enumerate((.16, .11, .20)):                  # piles of papers
        for k in range(int(hh / .02)):
            g.box(p - .16 + r.uniform(-.01, .01), p + .16 + r.uniform(-.01, .01), y0 - .06, y0 + .18, .97 + k * .02, .986 + k * .02, flat('#e8e0d0', .9))
        if i == 1:
            g.box(p - .10, p + .10, y0, y0 + .10, .97 + hh, 1.04 + hh, brick('#a84a3a', '#8a3a30'))
        p += .38
    card(art2d.newspaper(), a + .28, .62, .30, .42, y=y0 - .035, glow=.12, name='card sharp')
    card(art2d.newspaper('CAT ELECTED', 'HARBOR EVENING'), a + .64, .62, .30, .42, y=y0 - .035, glow=.12, name='card sharp')
    _tag('THIS IS NOT A LIBRARY|BUY OR DREAM', U(x + w * .24), SY(.50, y0 - .03), .92, .34, y0 - .03, rot=.02, glow=.3)
    gx = b - .24                                              # gumballs
    g.lathe([(.10, 0), (.10, .05), (.05, .08), (.05, .14), (.09, .16), (.09, .20)], gx, y0 + .06, .97, paint('#c81e2a', .3, .1, .1), 14)
    for _ in range(46):
        t, e = r.uniform(0, 6.28), r.uniform(0, .085)
        g.ball(gx + e * math.cos(t), y0 + .06 + e * math.sin(t) * .8, 1.20 + r.uniform(0, .13), .022, flat(r.choice(('#ff4a4a', '#ffd040', '#4ad070', '#4a9aff', '#ff8ad0', '#ffffff')), .2), 6)
    g.lathe([(.09, .20), (.115, .28), (.09, .37), (.06, .39), (.06, .42), (0, .43)], gx, y0 + .06, .97, glass(refl=.2, dirt=0.), 16)
    st.cat(g, U(x + w * .16), y0 + .08, .97, '#e8a060')
    g.build()
    sx = x - w * .10
    living(_name('seller', u), who, sx, d - .22, -.06, 'idle', 6, 4, glow=.7, dress=3, clip=(U(sx) - 13, U(sx) + 13, SY(1.80, d - .2), SY(.99, y0 - .1)))
    script(K, name, u, SY(top + .30, y0 - .12), .23, YELLOW, _BEB, y0 - .12, .03, w - .15, None, power=0, buzz=None, r=.012)
    lines(K, U(a), U(b), (SY(top + .49, y0 - .13), SY(top + .11, y0 - .13)), (CYAN, MAGENTA), y0 - .12, .03, .012, power=0)
    light('AREA', (x, y0 + .16, top - .03), power, '#ffd8a0', w * .8, (0, 0, 0), .25)
    aim(light('POINT', (x, y0 - .5, 2.3), power * .8, '#ffd8a8', .2), (x, y0, 1))
    glare(K, U(a) + 2, U(b) - 2, 156, 186, '#ffc880', 2.2, y0 - .1)
    K.glow(u, 165, 60, '#ffd8a0', .10)


# ================================================================================================= shops
def _tv(g, x, y, z, w=.58, kind=0, ears=False):
    """television of the time, its foot at z; returns the box (x0, x1, z0, z1) of the picture and its depth"""
    h, r = w * .80, R()
    body = (wood('#7a4a2c'), paint('#e8e0d0', .35, .15, .3), paint('#c8382e', .3, .15, .2), paint('#4a4a58', .4, .2, .3), wood('#9a6a3a'))[kind % 5]
    g.box(x - w / 2, x + w / 2, y, y + w * .62, z, z + h, body)
    g.box(x - w * .46, x + w * .28, y - .02, y + .01, z + h * .10, z + h * .92, flat('#1c1a24', .4))
    g.box(x + w * .30, x + w * .47, y - .014, y + .01, z + h * .10, z + h * .92, flat(('#c8a868', '#8a8a94', '#2a2630')[r.randrange(3)], .5))
    for q in (.74, .52):
        g.lathe([(w * .055, 0), (w * .05, -.03), (0, -.03)], x + w * .385, y - .012, z + h * q, chrome(), 10, 'y')
    for q in range(4):
        g.box(x + w * .325, x + w * .445, y - .022, y - .012, z + h * (.16 + q * .055), z + h * (.18 + q * .055), flat('#1c1a24'))
    if ears:
        for s_ in (-1, 1):
            g.tube([(x, y + .12, z + h), (x + s_ * w * .42, y + .12, z + h + w * .55)], .006, chrome(), 4)
        g.ball(x, y + .12, z + h, .035, flat('#1c1a24', .3), 8)
    return (x - w * .44, x + w * .26, z + h * .13, z + h * .89), y - .022


def tvwall(K, sets, channels=None, fps=6, name=None, glow=1.75):
    """moving pictures for television sets: sets = [((x0, x1, z0, z1), y)] as _tv returns them, channels = one of CHANNELS for each (None = different ones)"""
    r = R()
    ch = list(channels or [])
    while len(ch) < len(sets):
        ch.append(r.choice([c for c in CHANNELS[:3] + CHANNELS[4:7] if c not in ch[-2:]]))
    groups, sets = {}, list(zip(sets, ch))
    lo = min(q[0][0][0] for q in sets)
    for q in sets:
        groups.setdefault(int((q[0][0][0] - lo) / 3.9), []).append(q)
    for k, gr in groups.items():
        fr = [[card(_tele(c, i), (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[1] - b[0], b[3] - b[2], y=y, glow=glow, name='card sharp') for i in range(6)] for (b, y), c in gr]

        def tune(i, fr=fr):
            for q in fr:
                for j, o in enumerate(q):
                    o.hide_render = j != i
        K.anim(f'{name or _name("tv", U(lo))}_{k}', geo.bounds([q[0] for q in fr], 1.), 6, fps, tune)


def tvshop(K, u0, u1, top, name="SPARKY'S", tag='TV', looted=False, wall=None, door='r', c=YELLOW, power=80):
    """TV shop, 130 units or wider: a wall of sets that all play (one shows the street: YOU ARE ON TV), bolt sign, aerial.
    looted = the night after the robbery: dark sign without glass, cabinets with holes where the tubes were, one set left on snow, a bitter card"""
    f, sd = _front(u0, u1, top, wall or _wall(2)), 1 if door == 'r' else -1
    g, r = f.g, R()
    _upper(f, 100)
    du = u1 - 19 if sd > 0 else u0 + 19
    a, b = (u0 + 7, u1 - 38) if sd > 0 else (u0 + 38, u1 - 7)
    s = _room(f, a, b, 150, 207, 1.7, '#5a4a78' if not looted else '#4a4a68', '#7aa8ff', .5 if not looted else .3, None, 40 if not looted else 34, '#ffe0c8' if not looted else '#a8c8ff', fill=70 if not looted else 40, frame='#d8a020', base_mat=paint('#28306a', .4, .4, .4))
    f.door(du, 1.05, 2.12, 'glass', '#d8a020', lit=not looted, glow='#a8c8ff', sign='OPEN' if not looted else 'WHY BOTHER')
    if not looted:
        _behind(f, du, seed=2)
    f.band(145, .12, .08, paint('#28306a', .4, .3, .4))
    w = X(b) - X(a)
    n = max(3, int((w - .1) / .66))
    y, sets, ch = s.y0 + .42, [], []
    m = n // 2
    for j, z in enumerate((.42, 1.01, 1.60)):
        g.box(s.x0, s.x1, y - .06, y + .5, z - .035, z, steel())
        for i in range(n):
            x = X(a) + .05 + (w - .1) * (i + .5) / n + r.uniform(-.02, .02)
            if looted and r.random() < .42:                   # only dust and a cable
                g.tube([(x - .2, y + .1, z + .01), (x - .05, y - .03, z + .015), (x + .1, y - .02, z + .01), (x + .13, y - .07, z - .16)], .008, rubber(), 5)
                continue
            q = _tv(g, x, y, z, .56 + r.uniform(-.05, .04) if j < 2 else .50, r.randrange(5), j == 2 and i % 2 == 0)
            if looted and (i, j) != (m, 1):
                (p0, p1, z0, z1), yy = q
                g.box(p0, p1, yy - .004, yy + .002, z0, z1, flat('#0e0c14', .9))
                g.tube([(p0 + .1, yy - .01, z1 - .08), (p0 + .16, yy - .05, z0 + .10), (p0 + .22, yy - .02, z0 + .02)], .006, flat(r.choice(('#c83a30', '#3a6ac8', '#d8b040'))), 4)
            else:
                sets.append(q)
                ch.append('snow' if looted else 'you' if (i, j) == (m, 1) else 'snow' if (i, j) == (n - 1, 0) else 'test' if (i, j) == (0, 2) else None)
    pool, last = ['news', 'boxing', 'cat', 'car', 'weather'], []
    for i, q in enumerate(ch):                                # neighbours never show the same programme
        if q is None:
            t = [e for e in pool if e not in (ch[i - 1] if i else None, ch[i - n] if i >= n and not looted else None)]
            ch[i] = t[(i * 2 + int(u0)) % len(t)]
    tvwall(K, sets, ch, name=_name('tv', u0))
    # the camera that films the street
    cx = X(a) + w * .5
    if not looted:
        for q in (-.13, .02, .15):
            g.tube([(cx + .02, s.y0 + .16, .78), (cx + q, s.y0 + .14 - abs(q), .28)], .012, iron(), 5)
        g.box(cx - .09, cx + .10, s.y0 + .08, s.y0 + .32, .78, .90, flat('#2a2a34', .4))
        g.lathe([(.05, 0), (.05, -.10), (.035, -.10), (0, -.09)], cx - .02, s.y0 + .09, .84, flat('#101018', .2), 12, 'y')
        g.ball(cx + .07, s.y0 + .075, .885, .012, emit('#ff3030', 8, 3), 6)
        _tag('WAVE. EVERYBODY WAVES.', U(X(a) + w * .23), SY(.33, s.y0 + .05), 1.05, .15, s.y0 + .05, glow=.4)
        _tag('EASY TERMS|HARD CHAIRS', U(X(b) - w * .2), SY(.33, s.y0 + .05), .72, .26, s.y0 + .05, '#ffd83a', '#28203a', glow=.4)
    else:
        _tag('SORRY. NO TUBES.|ASK THE SAINTS.', U(X(a) + w * .28), SY(1.18, s.y0 + .02), 1.10, .44, s.y0 + .02, '#efe6d0', '#28203a', _MARK, .03, .5)
        st.shards(K, U(cx), 219, 24, 30)
    f.done()
    wc = (u0 + u1) / 2
    e = word(K, name, wc + 9, 124, .62, c, _BUN, face='#3a3480' if not looted else '#4a4a6a', power=power, lit=not looted, width=X(u1 - u0) - 1.9)
    q = U(e[0]) - 14
    if looted:
        g = G('sign')
        p = [(-.05, .5), (.30, .5), (.10, .10), (.30, .10), (-.18, -.52), (-.02, -.06), (-.24, -.06)]
        xx, zz = X(q), Z(124, -.2)
        g.slab([(xx + i * 1.2, zz + j * 1.2) for i, j in p][::-1], -.26, -.2, paint('#6a5a3a', .6, .5, .6))
        for i, j in p:
            g.tube([(xx + i * 1.1, -.24, zz + j * 1.1), (xx + i * 1.1, -.30, zz + j * 1.1)], .013, flat('#c8c0b8', .3), 5)
        g.build()
    else:
        shape(K, 'bolt', q, 124, 1.3, out=.2, power=0)
        script(K, 'Repairs  &  Regrets', wc + 6, 104, .24, CYAN, _YEL, power=0, buzz=None, glow=0.)
        light('AREA', (X(wc), -.35, 1.7), 60, '#8ab8ff', w * .7, (math.radians(-48), 0, 0), .5)
    aer = G('aerials')
    aerial(aer, wc - 30, top + 2, .9, 1.7, .5)
    aerial(aer, wc - 6, top + 2, 1.2, 1.2, -.3, 'v')
    dish(aer, wc + 24, top + 3, 1.1, .5)
    aer.build()
    return f


def _globe(g, x, y, z, r, c):
    """glass show globe with coloured water"""
    g.lathe([(r * .55, 0), (r * .60, .03), (r * .25, .06), (r * .22, .12)], x, y, z, brass(), 16)
    g.lathe([(r * .22, .12), (r * .7, .12 + r * .35), (r, .12 + r), (r * .8, .12 + r * 1.6), (r * .3, .12 + r * 2.0)], x, y, z, emit(c, 4., 1.9), 20)
    g.lathe([(r * .3, .12 + r * 2.0), (r * .22, .12 + r * 2.5), (r * .34, .12 + r * 2.6), (0, .12 + r * 2.6)], x, y, z, glass('#e8f4ff', .3, dirt=0.), 14)
    g.lathe([(r * .30, 0), (r * .16, r * .3), (.02, r * 1.0), (0, r * 1.1)], x, y, z + .12 + r * 2.6, glass('#e8f4ff', .3, dirt=0.), 12)
    g.tube([(x - r * .62, y - r * .74, z + .12 + r * 1.35), (x - r * .72, y - r * .66, z + .12 + r * 1.0)], r * .06, emit('#ffffff', 2, 2.2), 5)


def scale(K, u, y=217.5, c='#d8d0c0', label='YOUR WEIGHT 1c|YOUR FAULT'):
    """penny scale for the pavement"""
    d = D(y)
    x, g = X(u), G('scale')
    E = paint(c, .35, .4, .6)
    g.rbox(x, d, 0, .40, .46, .12, 0, iron())
    g.box(x - .13, x + .13, d + .02, d + .20, .12, 1.28, E)
    g.lathe([(.23, 0), (.25, -.03), (.25, -.12), (.21, -.13), (.21, -.11), (0, -.11)], x, d + .16, 1.46, E, 24, 'y')
    g.lathe([(.205, 0), (0, 0)], x, d + .045, 1.46, emit('#ffe8b8', 2, 1.15), 24, 'y')
    g.tube([(x, d + .038, 1.46), (x + .11, d + .038, 1.57)], .010, flat('#c81e2a'), 4)
    for k in range(9):
        a = math.pi * (.15 + 1.7 * k / 8) - math.pi * .35
        g.tube([(x + .15 * math.cos(a), d + .04, 1.46 + .15 * math.sin(a)), (x + .185 * math.cos(a), d + .04, 1.46 + .185 * math.sin(a))], .006, flat('#28203a'), 4)
    g.build()
    _tag(label, u, SY(.92, d + .01), .25, .21, d + .01, '#c81e2a', '#fff0d0', glow=.2)


def pharmacy(K, u0, u1, top, name='PHARMACY', owner="Rosa's", door=None, cross_=None, wall=None, who='towna', c=GREEN, power=80):
    """all-night pharmacy, 180 units or wider: show globes with coloured water, wall of drawers, chemist behind the counter, penny scale, green cross that pulses.
    door = x of the (usable) door, cross_ = x of the cross"""
    f = _front(u0, u1, top, wall or _wall(1))
    g, r = f.g, R()
    _upper(f, 100, .5)
    du = door or (u0 + u1) / 2
    E = tiles('#2f8a78', .30, .15)
    f.band(145, .14, .09, paint('#1c5a50', .35, .2, .3))
    sides = [(u0 + 7, du - 20), (du + 20, u1 - 7)]
    f.door(du, 1.15, 2.15, 'glass', '#e8e0d0', lit=True, glow='#d8ffe8')
    _behind(f, du, 1.15, 0)
    _tag('OPEN ALL NIGHT|EXCEPT 3:00-3:10|I ALSO EAT', du, 184, .74, .46, -.0, '#f4f0e0', '#1c5a50', glow=.3)
    gc = ('#ff3a4a', '#30d870', '#3a8aff', '#ffb030')
    for k, (a, b) in enumerate(sides):
        if b - a < 30:
            continue
        s = _room(f, a, b, 151, 206, 1.8, '#c8e8d0', '#c8ffe0', 1.3, checker('#e8e8e0', '#3a5a54', .3, .25), 110, '#e0ffec', base_mat=E, frame='#e8e0d0', fill=70)
        w = X(b) - X(a)
        W_ = wood('#8a5a34')
        # drawers with white labels up to a shelf of jars
        nx = int((s.x1 - s.x0) / .235)
        g.box(s.x0, s.x1, s.y1 - .22, s.y1, 0, 1.10, wood('#6a4028'))
        for i in range(nx):
            for j in range(4):
                x, z = s.x0 + .02 + (s.x1 - s.x0 - .04) * (i + .5) / nx, .32 + j * .20
                g.box(x - .10, x + .10, s.y1 - .245, s.y1 - .22, z - .085, z + .085, W_)
                g.box(x - .055, x + .055, s.y1 - .252, s.y1 - .245, z - .005, z + .05, flat('#f4ecd8', .7))
                g.ball(x, s.y1 - .26, z - .045, .016, brass(), 6)
        s.goods(s.x0 + .05, s.x1 - .05, 1.10, s.y1 - .13, ('#f4f0e4', '#e8d8b0', '#5a8ac8', '#c86a5a', '#6ab08a', '#f4f0e4'), 'jar', (.18, .28), .03)
        # show globes on a step in the window
        g.box(s.x0, s.x1, s.y0 + .05, s.y0 + .50, 0, .40, paint('#f0ece0', .4, .1, .2))
        g.box(s.x0, s.x1, s.y0 + .04, s.y0 + .52, .40, .43, brass())
        n = max(2, int(w / .85))
        for i in range(n):
            x = X(a) + w * (i + .5) / n
            if (i + k) % 2 == 0:
                _globe(g, x, s.y0 + .26, .43, .235, gc[(i + k * 2) % 4])
            else:
                t = [("FEET?|ASK ROSA.", '#ffe04a', '#28203a'), ("DR. WIMPLE'S|TONIC|IT DOES THINGS", '#f4e8d0', '#a81e2a'), ('NERVES?|WE SELL|SMALL ONES', '#c8f0e0', '#1c5a50'), ('COUGH QUIETLY', '#ffd0d8', '#8a1c3a')][(i // 2 + k * 2) % 4]
                _card(_placard(tuple(t[0].split('|')), t[1], t[2], 220, 190), U(x), SY(.63, s.y0 + .14), .56, .40, s.y0 + .14, .3)
        if k == 0 or len(sides) == 1:                         # the chemist
            px = X(a) + w * .5
            living(_name('chemist', u0), who, px, s.y1 - .55, -.06, 'idle', 6, 4, dress=4, glow=.6, clip=(U(px) - 14, U(px) + 14, 156, 190))
            g.box(s.x0, s.x1, s.y1 - .95, s.y1 - .72, 0, .74, paint('#e8f0e8', .3, .1, .2))
            g.box(s.x0, s.x1, s.y1 - 1.0, s.y1 - .70, .74, .78, stone('#d8e0dc', rough=.2))
    f.done()
    wd = X(u1 - u0)
    word(K, name, (u0 + u1) / 2 + 8, 126, .50, c, _RIG, face='#114438', width=wd * .62, power=power)
    script(K, owner, (u0 + u1) / 2 - wd * S * .5 * .62 + 4, 107, .36, MAGENTA, _YEL, power=0, buzz=None, glow=0., rise=.12)
    cross(K, cross_ or u1 - 20, 118, 1.15)
    scale(K, (sides[1][0] + sides[1][1]) / 2 + 6)
    return f


def _guitar(g, x, y, z, k=1., c='#c8702a', ang=0.):
    """electric guitar hung by its head, z = middle of the body"""
    c_, s_ = math.cos(ang), math.sin(ang)
    P = lambda a, b: (x + (a * c_ - b * s_) * k, z + (a * s_ + b * c_) * k)
    body = _smooth([(-.13, .12), (-.15, .22), (-.08, .19), (0, .16), (.09, .20), (.15, .21), (.13, .10), (.10, .02), (.15, -.10), (.10, -.21), (0, -.24), (-.11, -.21), (-.16, -.10), (-.10, .02), (-.13, .12)], n=4)[:-1]
    g.slab([P(a, b) for a, b in body], y, y + .05, paint(c, .15, .1, .1, coat=.6))
    n0 = [P(-.022, .10), P(.022, .10), P(.018, .62), P(-.018, .62)]
    g.slab(n0, y - .015, y + .01, wood('#6a3a22'))
    g.slab([P(-.03, .62), P(.03, .62), P(.045, .76), P(-.02, .78)], y - .012, y + .012, wood('#8a5a34'))
    for q in (-.06, .02):
        a, b = P(-.05, q), P(.05, q + .03)
        g.slab([P(-.05, q), P(.05, q), P(.05, q + .03), P(-.05, q + .03)], y - .012, y, flat('#e8e0d0', .3))
    for q in (-.010, 0, .010):
        a, b = P(q, -.14), P(q, .64)
        g.tube([(a[0], y - .02, a[1]), (b[0], y - .02, b[1])], .0018, chrome(), 3)


def _saxophone(g, x, y, z, k=1.):
    B = brass()
    g.tube([(x + a * k, y, z + b * k) for a, b in ((-.10, .36), (-.02, .40), (.02, .34), (.02, -.02), (.05, -.12), (.13, -.13), (.17, -.04), (.19, .08))], [.010 * k, .014 * k, .02 * k, .032 * k, .04 * k, .044 * k, .055 * k, .085 * k], B, 10)
    for i in range(5):
        g.ball(x + .02 * k, y - .035 * k, z + (.24 - i * .055) * k, .016 * k, chrome(), 6)
    g.tube([(x + .055 * k, y - .02, z + .22 * k), (x + .055 * k, y - .02, z - .02 * k)], .005, B, 4)


def _wallclock(g, x, y, z, r, hour, c='#c8a050', swing=True):
    g.lathe([(r, 0), (r * 1.04, -.03), (r * .92, -.05), (r * .88, -.03), (0, -.03)], x, y, z, paint(c, .3, .2, .2) if isinstance(c, str) else c, 20, 'y')
    g.lathe([(r * .88, 0), (0, 0)], x, y - .034, z, flat('#f8f0dc', .5), 20, 'y')
    for i in range(12):
        a = i * math.pi / 6
        g.tube([(x + r * .70 * math.sin(a), y - .037, z + r * .70 * math.cos(a)), (x + r * .80 * math.sin(a), y - .037, z + r * .80 * math.cos(a))], .005, flat('#28203a'), 3)
    for q, ln, t in ((hour / 12, .45, .010), (hour % 1, .66, .006)):
        a = q * 2 * math.pi
        g.tube([(x, y - .042, z), (x + r * ln * math.sin(a), y - .042, z + r * ln * math.cos(a))], t, flat('#28203a'), 4)


def _trophy(g, x, y, z, h=.34):
    B = brass()
    g.box(x - h * .22, x + h * .22, y - h * .2, y + h * .2, z, z + h * .16, flat('#2a1c20', .3))
    g.lathe([(h * .12, h * .16), (h * .04, h * .24), (h * .04, h * .44), (h * .16, h * .54), (h * .24, h * .74), (h * .26, h), (h * .22, h), (0, h * .7)], x, y, z, B, 14)
    for s_ in (-1, 1):
        g.tube([(x + s_ * h * .24, y, z + h * .92), (x + s_ * h * .40, y, z + h * .86), (x + s_ * h * .36, y, z + h * .66), (x + s_ * h * .20, y, z + h * .62)], h * .025, B, 5)


def _gloves(g, x, y, z, k=1., c='#c81e2a'):
    """a pair of boxing gloves on their laces"""
    L = paint(c, .25, .3, .3, coat=.4)
    for s_ in (-1, 1):
        q = x + s_ * .09 * k
        g.tube([(x, y, z + .34 * k), (q, y, z + .14 * k)], .006, flat('#e8e0d0'), 4)
        g.lathe([(.055 * k, .14 * k), (.06 * k, .06 * k), (.09 * k, .0), (.10 * k, -.09 * k), (.07 * k, -.16 * k), (0, -.18 * k)], q, y, z, L, 12)
        g.ball(q + s_ * .075 * k, y - .03, z - .02 * k, .042 * k, L, 8)
        g.lathe([(.062 * k, .14 * k), (.062 * k, .09 * k)], q, y, z, flat('#f0e8d8', .7), 12)


def pawn(K, u0, u1, top, name='PAWN', script_='Second Chance', wall=None, who='townc', c=YELLOW, door='l', power=80, gate=True):
    """pawn shop, 130 units or wider: guitars, brass, gloves, a wedding dress, clocks that all tell another time, three neon balls, a scissor gate half shut. door = l or r"""
    f, sd = _front(u0, u1, top, wall or _wall(0)), 1 if door == 'r' else -1
    g, r = f.g, R()
    _upper(f, 100)
    du = u1 - 19 if sd > 0 else u0 + 19
    a, b = (u0 + 7, u1 - 38) if sd > 0 else (u0 + 38, u1 - 7)
    s = _room(f, a, b, 150, 207, 1.55, '#c89a6a', '#ffc070', 1.3, wood('#6a4a34'), 90, '#ffd8a0', base_mat=paint('#5a2a2a', .4, .5, .5), frame='#6a5a50', fill=90)
    f.door(du, 1.05, 2.12, 'shop', '#5a2a2a', lit=True, glow='#ffc070')
    _behind(f, du, seed=1)
    f.band(145, .12, .08, paint('#5a2a2a', .4, .4, .4))
    x0, w, yb = X(a), X(b) - X(a), s.y1
    # back wall: clocks, guitars
    hours = (1.2, 4.75, 7.4, 9.1, 11.55, 2.9, 5.35)
    n = max(3, int(w / .62))
    for i in range(n):
        x = x0 + .22 + (w - .44) * i / (n - 1)
        _wallclock(g, x, yb - .02, 1.52 - .07 * (i % 2), .13 + .03 * (i % 3), hours[i % 7], ('#c8a050', '#8a3a2a', '#3a6a5a', '#e0d8c8')[i % 4])
    for i in range(max(2, int(w / 1.0))):
        _guitar(g, x0 + .40 + i * .92, yb - .12, .86, 1.02, ('#d8402a', '#2a6ac0', '#e8b030', '#38a070')[i % 4], (.10, -.08, .05)[i % 3])
        if x0 + .86 + i * .92 < X(b) - .25:
            (_saxophone, _gloves)[i % 2](g, x0 + .86 + i * .92, yb - .16, .98, 1.15)
    # step in the window with the small things
    g.box(s.x0, s.x1, s.y0 + .06, s.y0 + .46, 0, .46, cloth('#6a1c3a', rough=.9))
    x, k = x0 + .22, 0
    while x < X(b) - .16:
        if k % 5 == 0:
            _trophy(g, x, s.y0 + .24, .46, .36)
        elif k % 5 == 1:
            _tv(g, x + .04, s.y0 + .20, .46, .40, 3)
            card(_tele('snow', 1), x + .004, .635, .26, .23, y=s.y0 + .172, glow=.8, name='card sharp')
        elif k % 5 == 2:                                      # rings on a velvet hand
            g.lathe([(.07, 0), (.05, .05), (.045, .14), (.06, .20), (0, .22)], x, s.y0 + .22, .46, cloth('#1c1a3a', rough=.8), 12)
            for q in range(4):
                g.tube([(x - .045 + q * .03, s.y0 + .20, .66), (x - .05 + q * .034, s.y0 + .19, .78 - abs(q - 1.5) * .02)], .014, cloth('#1c1a3a', rough=.8), 6)
                g.ball(x - .048 + q * .032, s.y0 + .176, .72, .013, emit(('#ff5a6a', '#8affff', '#ffe060', '#a0ff90')[q], 4, 2.2), 6)
        elif k % 5 == 3:                                      # accordion
            for q in range(7):
                g.box(x - .12 + q * .035, x - .09 + q * .035, s.y0 + .16, s.y0 + .34, .46, .74, flat('#c8302e' if q % 2 else '#8a1c20', .4))
            for q, cc in ((-.17, '#28203a'), (.125, '#28203a')):
                g.box(x + q, x + q + .05, s.y0 + .14, s.y0 + .36, .46, .75, flat(cc, .2))
        else:
            g.box(x - .13, x + .13, s.y0 + .18, s.y0 + .34, .46, .64, flat(('#38485a', '#8a6a3a')[k % 2], .4))
            g.lathe([(.055, 0), (.055, -.05), (0, -.05)], x, s.y0 + .18, .55, chrome(), 12, 'y')
        x += .44
        k += 1
    if w > 2.6:                                               # a wedding dress, worn once
        dx = X(b) - .46 if sd < 0 else x0 + .46
        g.lathe([(.30, 0), (.24, .30), (.10, .62), (.13, .80), (.15, .92), (.06, 1.0), (.045, 1.04), (0, 1.05)], dx, yb - .55, .30, cloth('#f8f0f4', rough=.7), 18)
        _tag('WORN ONCE|BARELY', U(dx) - 2, SY(.86, yb - .87), .44, .24, yb - .87, '#ffe04a', '#28203a', glow=.4, rot=-.05)
    f.done()
    _tag('WE BUY ANYTHING|NO QUESTIONS|WELL. ONE.', du, 184, .72, .46, -.0, '#ffe04a', '#28203a', glow=.35)
    if gate:                                                  # scissor gate
        g = G('gate')
        xa, xb = (x0, x0 + w * .30) if sd < 0 else (X(b) - w * .30, X(b))
        m, q = steel(), (xb - xa) / 5
        for i in range(6):
            g.box(xa + i * q - .010, xa + i * q + .010, -.07, -.05, f.z(206), f.z(152), m)
        z0, z1 = f.z(204), f.z(153)
        for j in range(4):
            for i in range(5):
                p = z0 + (z1 - z0) * j / 4
                e = (z1 - z0) / 4
                for u_, v_ in ((0, 1), (1, 0)):
                    g.tube([(xa + i * q, -.075 - .008 * u_, p + e * u_), (xa + (i + 1) * q, -.075 - .008 * u_, p + e * v_)], .006, m, 4)
        g.build()
    wc = (u0 + u1) / 2
    e = word(K, name, wc + 16, 124, .66, c, _ALF, face='#5a2a10', power=power, style='outline')
    shape(K, 'balls', U(e[0]) - 24, 122, 1.25, out=.30, power=0)
    script(K, script_, wc + 6, 103, .27, MAGENTA, _YEL, power=0, buzz=None, glow=0.)
    return f


def records(K, u0, u1, top, name='NIGHT WAX', wall=None, who='townc', c=VIOLET, door='r', power=80):
    """record shop, 130 units or wider: wall of sleeves, bins, a turntable that turns, somebody lost under headphones, spinning neon record. door = l or r"""
    f, sd = _front(u0, u1, top, wall or _wall(3)), 1 if door == 'r' else -1
    g, r = f.g, R()
    _upper(f, 100)
    du = u1 - 19 if sd > 0 else u0 + 19
    a, b = (u0 + 7, u1 - 38) if sd > 0 else (u0 + 38, u1 - 7)
    s = _room(f, a, b, 150, 206, 1.7, '#8a5aa8', '#d890ff', 1.1, wood('#5a3a4a'), 80, '#f0b8ff', base_mat=paint('#2a1c4a', .35, .3, .4), frame='#2a1c4a', fill=90)
    f.door(du, 1.05, 2.12, 'glass', '#2a1c4a', lit=True, glow='#d890ff', sign='COME IN')
    _behind(f, du, seed=2)
    f.band(145, .12, .08, paint('#2a1c4a', .4, .3, .4))
    x0, w = X(a), X(b) - X(a)
    n = int((w + .1) / .40)
    for j in range(3):                                        # sleeves on ledges
        z = .74 + j * .39
        g.box(s.x0, s.x1, s.y1 - .07, s.y1, z - .19, z - .17, wood('#8a6a8a'))
        for i in range(n):
            if r.random() < .93:
                card(art2d.sleeve(i * 3 + j * 7 + int(u0) % 11), x0 + (w + .1) * (i + .5) / n - .05, z, .33, .33, y=s.y1 - .06, glow=.32, rot=r.uniform(-.02, .02), name='card sharp')
    for i in range(max(2, int(w / .95))):                     # bins
        p, q = x0 + .10 + i * .95, x0 + .10 + i * .95 + .86
        if q > X(b):
            break
        g.box(p, q, s.y0 + .70, s.y0 + 1.15, 0, .56, wood('#7a4a5a'))
        for e in range(16):
            yy = s.y0 + .72 + e * .026
            g.poly([(p + .04, yy, .56), (q - .46, yy, .56), (q - .46, yy + .05, .80 + r.uniform(-.02, .02)), (p + .04, yy + .05, .80)], flat(r.choice(('#d84a4a', '#4a8ad8', '#e8c04a', '#4ab08a', '#e8e0d8', '#8a5ac8')), .5))
            g.poly([(p + .46, yy, .56), (q - .04, yy, .56), (q - .04, yy + .05, .80), (p + .46, yy + .05, .80 + r.uniform(-.02, .02))], flat(r.choice(('#d84a4a', '#4a8ad8', '#e8c04a', '#4ab08a', '#e8e0d8', '#8a5ac8')), .5))
        _tag(('SLOW', 'LOUD', 'SAD', 'SADDER', 'LOST')[i % 5], U((p + q) / 2), SY(.38, s.y0 + .69), .46, .16, s.y0 + .69, '#ffe04a', '#28203a', glow=.35)
    # turntable in the window
    tx = x0 + w * (.22 if sd > 0 else .78)
    g.box(tx - .34, tx + .34, s.y0 + .06, s.y0 + .50, 0, .52, paint('#e8e0f0', .3, .1, .2))
    g.box(tx - .27, tx + .27, s.y0 + .08, s.y0 + .48, .52, .60, wood('#8a5a3a'))
    with grab() as o:
        q = G('disc')
        q.lathe([(.17, 0), (.17, .012), (.06, .013)], tx - .04, s.y0 + .28, .61, flat('#14121c', .15), 28)
        q.lathe([(.06, .014), (0, .014)], tx - .04, s.y0 + .28, .61, flat('#ff5a9a', .5), 18)
        q.poly([(tx - .06, s.y0 + .30, .627), (tx - .02, s.y0 + .30, .627), (tx - .02, s.y0 + .32, .627), (tx - .06, s.y0 + .32, .627)], flat('#ffffff', .5))
        q.poly([(tx + .03, s.y0 + .20, .6245), (tx + .09, s.y0 + .16, .6245), (tx + .10, s.y0 + .19, .6245), (tx + .04, s.y0 + .22, .6245)], flat('#8a88a0', .2))
        q.build()
    K.sprite(_name('disc', u0), 'spin', U(tx - .04), SY(.62, s.y0 + .28), o, speed=3.4, squash=ST)
    g.tube([(tx + .20, s.y0 + .44, .66), (tx + .20, s.y0 + .30, .665), (tx + .10, s.y0 + .24, .645)], .010, chrome(), 5)
    # the listener
    lx = x0 + w * (.66 if sd > 0 else .34)
    living(_name('listener', u0), who, lx, s.y0 + .52, -.12, 'idle', 6, 5, dress=5, glow=.55)
    f.done()
    wc = (u0 + u1) / 2
    e = word(K, name, wc + 13, 123, .54, c, _BEB, face='#2a1450', width=w * .95, power=power)
    shape(K, 'record', U(e[0]) - 18, 121, 1.2, out=.2, power=0)
    script(K, 'Open till the last side', wc + 6, 102, .22, CYAN, _YEL, power=0, buzz=None, glow=0.)
    return f


# ================================================================================================= nightlife
def padded(g, u, w=1.15, h=2.25, d=0., c='#8a1c34', z=0., glow='#ffb060', K=None):
    """buttoned leather door with a round window; hinges, studs, a brass pull"""
    x, L = X(u), paint(c, .28, .25, .3, coat=.35)
    B, y = brass(), d + .06
    g.box(x - w / 2, x + w / 2, y + .02, y + .10, z, z + h, L)
    nx, nz = 5, 9
    for j in range(nz):                                       # quilting: rows of little cushions
        for i in range(nx + (j % 2)):
            cx = x - w / 2 + w * (i + .5 * (1 - j % 2)) / nx
            cz = z + .16 + (h - .30) * j / (nz - 1)
            a, b = max(x - w / 2 + .03, cx - w / nx * .5), min(x + w / 2 - .03, cx + w / nx * .5)
            if b - a < .06 or math.hypot(cx - x, cz - (z + 1.58)) < .27:
                continue
            q, e = (h - .30) / (nz - 1), (a + b) / 2
            p = [(a, y + .012, cz), (e, y + .012, cz - q * .98), (b, y + .012, cz), (e, y + .012, cz + q * .98)]
            m = (e, y - .038, cz)
            for k in range(4):
                g.poly([p[k], p[(k + 1) % 4], m], L, True)
            g.ball(e, y - .036, cz, .016, B, 6)
    for a in (x - w / 2 + .02, x + w / 2 - .02):              # studs round the edge
        for k in range(int(h / .11)):
            g.ball(a, y - .002, z + .05 + k * .11, .014, B, 5)
    g.ring(x, 0, z + 1.58, .155, .215, y - .05, y + .02, B, 24)
    g.lathe([(.16, 0), (0, 0)], x, y - .012, z + 1.58, emit(glow, 3, 1.5), 24, 'y')
    g.box(x - .012, x + .012, y - .03, y - .015, z + 1.43, z + 1.73, B)
    g.tube([(x + w * .36, y, z + .90), (x + w * .36, y - .08, z + .94), (x + w * .36, y - .08, z + 1.22), (x + w * .36, y, z + 1.26)], .018, B, 8)
    g.box(x - w * .40, x + w * .40, y - .022, y + .02, z + .05, z + .24, B)


_FIG = {     # shadow figures: outlines (x, z) in a box 1 high
    'sax': [[(-.13, 0), (-.10, .28), (-.12, .50), (-.10, .68), (-.05, .76), (.03, .76), (.09, .68), (.10, .50), (.08, .30), (.15, .02), (.06, 0), (.01, .30), (-.03, .30), (-.05, 0)],
            [(-.07, .80), (-.06, .92), (0, .965), (.07, .93), (.08, .84), (.05, .77), (-.02, .755)],
            [(-.11, .95), (.10, .97), (.09, .94), (.04, .93), (.03, 1.0), (-.06, .99), (-.07, .93)],
            [(.07, .82), (.12, .80), (.16, .70), (.17, .50), (.20, .42), (.26, .42), (.27, .52), (.33, .56), (.34, .44), (.28, .33), (.19, .32), (.12, .40), (.11, .66), (.07, .77)],
            [(-.08, .70), (.02, .55), (.15, .58), (.15, .52), (0, .47), (-.13, .62)]],
    'pianist': [[(-.24, .34), (-.25, .50), (-.21, .66), (-.14, .74), (-.06, .70), (-.05, .56), (-.08, .43), (.04, .43), (.055, .22), (.04, .04), (.10, .03), (.10, 0), (-.01, 0), (0, .20), (-.03, .33), (-.13, .33)],
                [(-.15, .79), (-.15, .90), (-.09, .955), (-.02, .92), (-.01, .84), (-.04, .77), (-.10, .755)],
                [(-.18, .905), (.02, .925), (.01, .955), (-.03, .95), (-.04, 1.0), (-.13, .99), (-.14, .935), (-.18, .93)],
                [(-.13, .69), (-.04, .55), (.12, .57), (.13, .525), (-.05, .48), (-.18, .62)],
                [(-.25, .30), (-.05, .30), (-.05, .335), (-.25, .335)], [(-.17, .31), (-.13, .31), (-.10, 0), (-.20, 0)],
                [(.09, .44), (.09, .505), (.21, .505), (.21, .80), (.19, .80), (.19, .83), (.37, .83), (.37, 0), (.14, 0), (.14, .44)]],
    'singer': [[(-.12, 0), (-.05, .25), (-.10, .42), (-.05, .56), (-.09, .70), (-.02, .76), (.05, .74), (.05, .58), (.08, .42), (.05, .24), (.13, 0)],
               [(-.08, .80), (-.10, .92), (-.02, .98), (.07, .94), (.06, .82), (.02, .76), (-.04, .76)],
               [(.03, .72), (.14, .62), (.10, .82), (.13, .83), (.18, .60), (.05, .63)],
               [(.105, .84), (.13, .88), (.16, .84), (.125, 0), (.20, 0), (.20, -.01), (.05, -.01), (.05, 0), (.105, 0)]],
    'bass': [[(-.20, 0), (-.16, .30), (-.18, .50), (-.15, .70), (-.08, .76), (0, .70), (-.01, .50), (-.03, .30), (.02, 0), (-.05, 0), (-.09, .28), (-.13, 0)],
             [(-.13, .80), (-.13, .92), (-.07, .97), (0, .93), (0, .82), (-.05, .76)],
             [(.02, .10), (-.02, .24), (.03, .36), (.01, .48), (.07, .58), (.13, .58), (.19, .48), (.17, .36), (.23, .24), (.18, .10), (.10, .06)],
             [(.085, .56), (.085, .98), (.12, 1.0), (.12, .56)], [(-.04, .68), (.10, .82), (.12, .78), (0, .60)], [(-.05, .60), (.10, .44), (.12, .47), (-.01, .66)]],
}


def shadowplay(K, u, y0, y1, w, kind='sax', c=MAGENTA, d=.16, name=None, curtain_='#7a2a5a', fps=3, power=0):
    """lit blind with a moving shadow figure on it (sax, pianist, singer, bass): put it into a window opening. u, w = middle and width in units, y0 .. y1 = the opening"""
    x, z1, z0, hw = X(u), Z(y0, d), Z(y1, d), X(w) / 2
    g = G('blind')
    g.quad(x - hw, x + hw, z0, z1, d + .05, emit(shade(c, .05), 3.2, 1.25))
    for k in range(int((z1 - z0) / .09)):                     # slats
        z = z0 + .045 + k * .09
        g.box(x - hw, x + hw, d + .036, d + .046, z - .007, z + .007, flat(shade(c, -.62), .8))
    for a, b in ((x - hw, x - hw * .72), (x + hw * .72, x + hw)):
        curtain(g, a, b, z0, z1, d, cloth(curtain_), 3, .025)
    g.build()
    h, D_, fr = (z1 - z0) * 1.02, flat('#1a0c22', .95), []
    for i in range(4):
        t = (0, 1, 0, -1)[i]
        v = G('shadow figure')
        for n_, out in enumerate(_FIG[kind]):
            pts = []
            for a, b in out:
                lean = t * .045 * (b - .1)                      # it sways from the feet up
                if kind == 'pianist':                           # stool and piano stand still, he leans from the hips
                    lean = t * .06 * max(0, b - .36) if n_ < 4 else 0
                if kind == 'sax':
                    lean += .035 * abs(t) * max(0, b - .55)
                a2, b2 = a + lean, b + (.012 * abs(t) if b > .3 and not (kind == 'pianist' and n_ > 3) else 0)
                pts.append((x + a2 * h, z0 - .02 * h + b2 * h))
            if sum(p1[0] * p2[1] - p2[0] * p1[1] for p1, p2 in zip(pts, pts[1:] + pts[:1])) < 0:
                pts = pts[::-1]
            v.slab(pts, d + .008, d + .030, D_)
        fr.append(v.build())

    def sway(i):
        for j, o in enumerate(fr):
            o.hide_render = j != i
    K.anim(name or _name(kind, u), (u - w / 2, u + w / 2, y0, y1), 4, fps, sway)
    if power:
        light('POINT', (x, d - .5, (z0 + z1) / 2), power, c, .3)
    glare(K, u - w / 2, u + w / 2, y0, y1, c, 2.6)


def lounge(K, u0, u1, top, name='The Low Light', wall=None, c=CYAN, c2=MAGENTA, door=None, acts=('sax', 'pianist', 'singer', 'bass'), bouncer='townb', power=70, bill=None):
    """night club, 150 units or wider: padded door with a porthole under a small round roof, red rope, windows with moving shadows of the band, script sign, sax and glass in neon.
    door = x of the door; bill = lines of the easel card"""
    f, du = _front(u0, u1, top, wall or _wall(1), '#6a4a7a'), door or (u0 + u1) / 2
    g, r = f.g, R()
    _upper(f, 98, .3)
    P = tiles('#3a1c5a', .34, .17)                            # glazed plum tiles up to the sign
    g.box(X(u0) + .02, X(u1) - .02, -.09, .0, f.z(148.5), f.z(145), brass())
    # the door in its niche
    x = X(du)
    f.holes.append((x - .82, x + .82, 0, 2.55))
    for a, b in ((x - .86, x - .76), (x + .76, x + .86)):
        g.box(a, b, -.09, .3, 0, 2.6, brass())
    g.box(x - .86, x + .86, -.09, .3, 2.55, 2.63, brass())
    g.box(x - .8, x + .8, .10, .14, 0, 2.6, paint('#2a1230', .3, .2, .2))
    padded(g, du, 1.20, 2.30, .04)
    # half-round roof with bulbs, two steps of neon under it
    n0 = len(g.v)
    g.lathe([(0, 0), (1.12, 0), (1.12, .22), (1.02, .30), (0, .42)], x, 0, 2.66, paint('#4a1c5a', .3, .2, .3, coat=.4), 32)
    g.v[n0:] = [(a, b * .62, e) for a, b, e in g.v[n0:]]
    rim = [(x + 1.15 * math.cos(a), 1.15 * math.sin(a) * .62 - .01, 2.70) for a in (math.pi + math.pi * k / 16 for k in range(17))]
    n_ = G('neon rim')
    n_.tube([(a, b, z) for a, b, z in rim], .015, tube(c2), 6)
    n_.tube([(a, b, z + .13) for a, b, z in rim], .015, tube(c), 6)
    n_.build()
    light('POINT', (x, -.34, 2.52), 44, '#ffc888', .14)
    # windows with the band
    sides = [(u0 + 9, du - 32), (du + 32, u1 - 9)]
    k = 0
    for a, b in sides:
        n = max(0, round((b - a) / 46))
        for i in range(n):
            u, w = a + (b - a) * (i + .5) / n, min(36, (b - a) / n - 9)
            xa, xb, z0, z1 = X(u - w / 2), X(u + w / 2), f.z(203), f.z(158)
            f.holes.append((xa, xb, z0, z1))
            for p, q, e, h in ((xa - .06, xa, z0 - .06, z1 + .06), (xb, xb + .06, z0 - .06, z1 + .06), (xa - .06, xb + .06, z1, z1 + .06), (xa - .06, xb + .06, z0 - .06, z0)):
                g.box(p, q, -.085, .2, e, h, brass())
            shadowplay(K, u, SY(z1, .10), SY(z0, .10), w, acts[k % len(acts)], (c2, VIOLET, '#ff8a4a')[k % 3], .10)
            k += 1
    g.holes(X(u0) + .02, X(u1) - .02, 0, f.z(146), f.holes, -.05, .01, P)
    f.done()
    wc = (u0 + u1) / 2
    e = script(K, name, wc + 10, 120, .52, c, _YEL, under=c2, power=power, width=X(u1 - u0) - 2.6)
    if (u1 - u0) >= 190:
        shape(K, 'sax', U(e[0]) - 20, 119, 1.35, power=0, out=.16)
        shape(K, 'cocktail', U(e[1]) + 21, 120, 1.25, power=0, out=.16)
    else:
        shape(K, 'cocktail', u1 - 17, 116, 1.0, power=0, out=.16)
    ropes(K, (du + 26, du + 48) if du + 56 < u1 else (du - 48, du - 26), d=-.44)
    if bouncer:
        living(_name('bouncer', u0), bouncer, X(du - 27), -.36, 0., 'idle', 6, 3, dress=6, glow=.5, k=1.08, flip=True)
    t = _placard(bill or ('TONIGHT', 'LOU SANDS', 'AND HIS LAST', '3 FRIENDS'), '#1c1030', '#ffe0a0', 250, 360, _BEB, pc='#ff7ac0')
    st.sandwich(K, du + 58 if du + 74 < u1 else du - 58, 219.5, t, .72, 1.02)
    return f


def tattoo(K, u0, u1, top, name='TATTOO', script_='Last Drop', wall=None, c=MAGENTA, who=('townc', 'townb'), door='r', power=80):
    """tattoo parlour, 120 units or wider: sheets of designs in the window, a big customer in the chair who holds on to his bear, needle light, house rules. door = l or r"""
    f, sd = _front(u0, u1, top, wall or _wall(2)), 1 if door == 'r' else -1
    g, r = f.g, R()
    _upper(f, 100)
    du = u1 - 19 if sd > 0 else u0 + 19
    a, b = (u0 + 7, u1 - 38) if sd > 0 else (u0 + 38, u1 - 7)
    s = _room(f, a, b, 150, 206, 1.7, '#b84a5a', '#ff6a7a', 1.2, checker('#1c1a24', '#d8d0c8', .34, .25), 90, '#ffb0a8', base_mat=paint('#181420', .3, .3, .4), frame='#1c1824', fill=80)
    f.door(du, 1.05, 2.12, 'shop', '#1c1824', lit=True, glow='#ff7a8a')
    _behind(f, du, seed=1)
    f.band(145, .12, .08, paint('#1c1824', .4, .3, .4))
    x0, w = X(a), X(b) - X(a)
    n = max(3, int(w / .50))
    for i in range(n):                                        # designs, two rows on the back wall
        x = x0 + .02 + w * (i + .5) / n
        for j, z in enumerate((.86, 1.38)):
            card(_flash(i + j * 5 + int(u0)), x + r.uniform(-.02, .02), z, .37, .47, y=s.y1 - .02 - .004 * j, glow=.42, rot=r.uniform(-.05, .05), name='card sharp')
    # customer in the barber's chair
    cx = x0 + w * .60
    C = paint('#8a1c24', .3, .2, .3, coat=.3)
    y = s.y0 + .62
    g.lathe([(.26, 0), (.26, .04), (.05, .07), (.05, .34)], cx, y, 0, chrome(), 16)
    g.box(cx - .28, cx + .28, y - .26, y + .24, .34, .48, C)
    g.prism([(y + .16, .46), (y + .30, .46), (y + .42, 1.22), (y + .28, 1.26)][::-1], cx - .26, cx + .26, C)
    g.box(cx - .36, cx - .28, y - .24, y + .22, .48, .66, C)
    g.box(cx + .28, cx + .36, y - .24, y + .22, .48, .66, C)
    person(who[1], cx, y - .02, -.30, 'cower', 0, glow=.6, dress=1)
    T = flat('#c8864a', .9)                                   # the bear
    bx, by = cx + .21, y - .26
    for p in ((bx, by, .58, .10), (bx, by - .02, .74, .085), (bx - .065, by, .81, .034), (bx + .065, by, .81, .034), (bx - .09, by - .05, .61, .04), (bx + .09, by - .05, .60, .04), (bx - .05, by - .06, .49, .045), (bx + .06, by - .06, .49, .045)):
        g.ball(*p, T, 10)
    g.ball(bx, by - .095, .725, .034, flat('#e8c090', .9), 8)
    for s_ in (-1, 1):
        g.ball(bx + s_ * .032, by - .10, .765, .010, flat('#181018', .2), 5)
    g.ball(bx, by - .128, .735, .012, flat('#181018', .2), 5)
    # the artist, needle and lamp
    ax = cx - .74
    pose = _cast(who[0], ax, y - .06, -.24, 'talk', 4, dress=5, glow=.6)
    K.anim(_name('needle', u0), (U(ax) - 14, U(ax) + 13, 160, 205), 4, 5, pose, wait=[1, 3])
    g.tube([(cx - .10, y + .5, 0), (cx - .10, y + .5, 1.55), (cx - .30, y + .1, 1.62)], .014, chrome(), 6)
    g.lathe([(.10, 0), (.04, .10), (0, .11)], cx - .30, y + .08, 1.54, paint('#e8e0d0', .3), 14)
    g.ball(cx - .30, y + .08, 1.54, .045, emit('#fff4e0', 14, 3), 8)
    light('SPOT', (cx - .30, y + .06, 1.50), 90, '#fff0d8', .05, (0, 0, 0), spot=80)
    g.box(x0 + .10, x0 + .50, y + .1, y + .42, 0, .72, steel())        # trolley with inks
    for i in range(6):
        g.lathe([(.026, 0), (.026, .06), (.010, .09), (0, .09)], x0 + .14 + i * .064, y + .18, .72, flat(('#e83a3a', '#3a8aff', '#38c86a', '#ffd040', '#181420', '#c85aff')[i], .2), 8)
    f.done()
    _tag('NO FACES.|NO EXES.|NO CRYING.', du, 183, .74, .52, 0., '#f4e8d0', '#1c1824', glow=.35)
    _tag('IT HURTS LESS THAN HER', U(x0 + w * .33), SY(.40, s.y0 + .02), 1.10, .16, s.y0 + .02, '#1c1824', '#ff9ab0', glow=.5)
    wc = (u0 + u1) / 2
    e = word(K, name, wc + 12, 125, .60, c, _RIG, face='#4a1030', power=power, width=X(u1 - u0) - 1.9)
    shape(K, 'heart', U(e[0]) - 18, 123, 1.15, out=.2, power=0)
    script(K, script_, wc + 8, 104, .28, YELLOW, _YEL, power=0, buzz=None, glow=0.)
    return f


def revolving(K, g, u, d=0., r=.98, h=2.35, name=None, c='brass'):
    """revolving door that turns now and then as if someone had just gone in; stands in an opening r * 2 + .3 m wide"""
    x, y, B = X(u), d + .55, brass() if c == 'brass' else chrome()
    g.lathe([(r + .06, h), (r + .10, h + .04), (r + .10, h + .26), (r + .04, h + .32), (0, h + .32)], x, y, 0, B, 36)
    g.lathe([(r + .08, 0), (r + .08, .05), (0, .05)], x, y, 0, B, 36)
    for a0 in (155, 335):                                     # curved glass left and right
        p = [(x + r * math.cos(math.radians(a0 + 50 * k / 8)), y + r * math.sin(math.radians(a0 + 50 * k / 8))) for k in range(9)]
        for q, e in zip(p, p[1:]):
            g.poly([(*q, .05), (*e, .05), (*e, h), (*q, h)], glass('#fff0e0', .15, dirt=.02), True)
        for q in (p[0], p[-1]):
            g.tube([(*q, .05), (*q, h)], .022, B, 6)
    with grab() as o:
        q = G('wings')
        for k in range(4):
            a = math.pi * k / 2 + .5
            c_, s_ = math.cos(a), math.sin(a)
            P = lambda e, z: (e * c_, e * s_, z)
            q.poly([P(.05, .10), P(r - .05, .10), P(r - .05, h - .04), P(.05, h - .04)], glass('#fff0e0', .12, dirt=.02))
            for z0, z1 in ((.08, .30), (1.0, 1.06), (h - .14, h - .03)):
                q.poly([P(.03, z0), P(r - .03, z0), P(r - .03, z1), P(.03, z1)], B)
            for e in (.04, r - .04):
                q.tube([P(e, .08), P(e, h - .03)], .02, B, 6)
        q.build()
    for e in o:
        e.location = (x, y, 0)

    def spin(i):
        for e in o:
            e.rotation_euler = (0, 0, -math.pi / 2 * i / 8)
    K.anim(name or _name('turn', u), (U(x - r) - 2, U(x + r) + 2, SY(h, y - r), SY(0, y - r)), 8, 9, spin, wait=[3, 9], runs=4)


def hotel(K, u0, u1, top, name='HOTEL ARDENT', wall=None, who='towna', c=MAGENTA, c2=CYAN, door=None, sign=True, vacancy=True, power=80, tower=None):
    """hotel entrance, 200 units or wider: revolving door under a lit canopy, key rack and a clerk asleep at his desk, armchair and palm, VACANCY with a dead NO, tall sign that has lost a letter.
    door = x of the door, sign = tall sign (tower = its x), vacancy = the small sign"""
    f, du = _front(u0, u1, top, wall or _wall(4), '#c0a8b8'), door or (u0 + u1) / 2
    g, r = f.g, R()
    S_ = stone('#a898b0', blocks=(1.0, .5))
    f.band(141, .16, .12)
    _upper(f, 124, .6, max(3, round((u1 - u0) / 43)), head='stone', fill={i: v for i, v in enumerate(('person', 'curtain', 'lamp', 'blind', 'curtain', 'tv', 'nets', 'cat', 'curtain', 'blind', 'lamp', 'person'))})
    # one lobby behind everything
    a, b = u0 + 14, u1 - 14
    x = X(du)
    xa, xb = x - 1.16, x + 1.16
    f.holes.append((xa, xb, 0, 2.72))
    for sd, (p, q) in ((-1, (a, du - 40)), (1, (du + 40, b))):
        if q - p < 26:
            continue
        s = _room(f, p, q, 153, 204, 1.9, '#c87a4a', '#ffb868', 1.5, carpet('#7a1c30', '#d8a040', .5), 110, '#ffd09a', frame='brass', base_mat=S_, fill=90)
        w = X(q) - X(p)
        s.g.box(s.x0, s.x1, s.y1 - .03, s.y1, 0, .85, wood('#6a3a26'))
        if sd > 0:                                            # desk, keys, clerk
            g.box(s.x0, s.x1, s.y1 - .95, s.y1 - .60, 0, .86, wood('#7a4428', along='z'))
            g.box(s.x0, s.x1, s.y1 - 1.0, s.y1 - .55, .86, .91, stone('#3a3044', rough=.2))
            kx = X(p) + .16
            m = max(4, int((w * .60) / .15))
            g.box(kx, kx + m * .15, s.y1 - .10, s.y1 - .01, .98, 1.62, wood('#5a3020'))
            for i in range(m):
                for j in range(4):
                    e, z = kx + .075 + i * .15, 1.06 + j * .15
                    g.box(e - .058, e + .058, s.y1 - .115, s.y1 - .10, z - .05, z + .06, flat('#2a1610', .9))
                    if r.random() < .75:
                        g.box(e - .016, e + .016, s.y1 - .13, s.y1 - .118, z - .042, z + .02, flat('#ffc850', .4))
                        g.ball(e, s.y1 - .125, z + .032, .024, flat('#ffd870', .4), 7)
                    elif r.random() < .6:
                        g.box(e - .035, e + .035, s.y1 - .125, s.y1 - .118, z - .04, z + .03, flat('#f4ead8', .7))
            cx = X(p) + w * .45
            person(who, cx, s.y1 - .56, .06, 'cower', 2, glow=.6, dress=2)
            g.lathe([(.05, 0), (.05, .02), (.02, .05), (0, .06)], cx + .42, s.y1 - .82, .91, brass(), 14)
            _tag('BACK IN|5 MINUTES', U(cx - .50), SY(1.06, s.y1 - .88), .36, .26, s.y1 - .88, '#f4e8d0', '#a81e2a', glow=.4)
            g.lathe([(.05, 0), (.03, .02), (.03, .18), (0, .18)], X(q) - .30, s.y1 - .75, .91, brass(), 10)
            g.lathe([(.17, .18), (.11, .36), (0, .36)], X(q) - .30, s.y1 - .75, .91, emit('#5ae0a0', 3, 1.3), 16)
        else:                                                 # armchair, palm, painting
            C = cloth('#a82a3c', rough=.8)
            ex = X(p) + w * .42
            y = s.y0 + .75
            g.box(ex - .38, ex + .38, y - .32, y + .30, .12, .44, C)
            g.box(ex - .40, ex + .40, y + .16, y + .36, .12, 1.02, C)
            for e in (-.44, .32):
                g.box(ex + e, ex + e + .12, y - .34, y + .30, .12, .62, C)
                g.tube([(ex + e + .06, y - .35, .62), (ex + e + .06, y + .28, .62)], .065, C, 10)
            pottery(g, X(q) - .38, s.y0 + .62, 0, .24, 'fern')
            g.leaves(X(q) - .38, s.y0 + .62, .42, .42, .95, leaf('#3a8a4a', '#7ac05a'), 40, .20)
            card(art2d.bill((('GREETINGS FROM PIER 9', _BEB, 27, 6, '#28203a'),), '#8ad0d8', 220, 150, '#d8b060', ('boat', 50, 38, 170, 136), ('#c83a30', '#f4ead8')), X(p) + w * .40, 1.36, .82, .52, y=s.y1 - .03, glow=.4, name='card sharp')
            g.lathe([(.06, 0), (.06, .02), (.012, .03), (.012, 1.12), (0, 1.12)], X(p) + .24, s.y0 + .6, 0, brass(), 10)
            g.lathe([(.18, 1.02), (.11, 1.26), (0, 1.26)], X(p) + .24, s.y0 + .6, 0, emit('#ffd890', 4, 1.7), 18)
    # the middle: lobby wall seen through the revolving door
    g.box(xa - .1, xb + .1, 2.4, 2.45, 0, 2.8, roomwall('#d88a50', '#ffb868', 2.2, 0, 2.8))
    g.box(xa - .1, xb + .1, 2.30, 2.4, 0, .9, wood('#6a3a26'))
    g.box(xa, xb, .1, 2.4, -.02, .002, carpet('#7a1c30', '#d8a040', .5))
    revolving(K, g, du)
    light('AREA', (x, .55, 2.30), 60, '#ffd8a0', 1.2, (0, 0, 0), .8)
    glare(K, du - 26, du + 26, 152, 208, '#ffc070', 2.6)
    # canopy
    cw, zc = 1.62, 2.80
    E = paint('#6a1a30', .35, .2, .35)
    g.box(x - cw, x + cw, -.92, .0, zc, zc + .34, E, top=tar())
    for q in (zc - .01, zc + .33):
        g.box(x - cw - .03, x + cw + .03, -.95, -.90, q - .02, q + .03, brass())
    g.box(x - cw + .12, x + cw - .12, -.90, -.1, zc - .015, zc - .003, emit('#ffe0b0', 3, 1.6))
    g.holes(X(u0) + .02, X(u1) - .02, 0, f.z(142), f.holes, -.06, .01, S_)
    if u1 - u0 > 230:                                         # what the wall promised once
        f.picture(art2d.mural('ROOMS', 'DREAMS EXTRA', (_ALF, _BEB), ('#e8d8c0', '#e8a0b8'), None, 420, 170, None, .55), du + (62 if du - u0 < 160 else -62), 131, 2.5, .62, fade=.35)
    f.done()
    script(K, name, du, SY(zc + .17, -.94), .19, YELLOW, _BEB, -.94, .03, cw * 2 - .3, None, power=0, buzz=None, glow=0., r=.012)
    chasers(K, _along([(x - cw, -.965, zc + .33), (x + cw, -.965, zc + .33)], .15), _name('canopy', du), r=.028)
    light('AREA', (x, -.55, zc - .05), 90, '#ffe0b0', cw * 1.7, (0, 0, 0), .6)
    redcarpet(K, du - 22, du + 22, 214, 240)
    if vacancy:
        q = du - 72 if du - 100 > u0 else du + 72
        g2 = G('sign')
        _can(g2, X(q) - .95, X(q) + .95, f.z(143), f.z(128), -.16, 0., '#1c1430', 'chrome')
        g2.build()
        script(K, 'NO VACANCY', q, SY((f.z(143) + f.z(128)) / 2, -.18), .27, RED, _BEB, 0, .19, 1.66, None, dead=(0, 1), power=0, buzz=None, r=.013, name=_name('vacancy', q))
    if sign:
        q = tower or (u0 + 20 if du - u0 > 70 else u1 - 20)
        vertical(K, 'HOTEL', q, top - 14, 136, 1.05, c, '#1c1440', dead=2, border_=c2, top='moon', power=power, name=_name('hotel', q))
    return f


# ================================================================================================= arcade, closed theatre, plain blocks
def _cab(g, x, y, k, w=.64, h=1.74):
    """arcade cabinet (its front at y); returns the box (x0, x1, z0, z1) of the picture and its depth"""
    c, c2 = (('#e83a5a', '#ffd040'), ('#2a6ae8', '#ff8a3a'), ('#e8782a', '#40e0ff'), ('#6a3ae0', '#ff5ac0'), ('#1ca080', '#ffe04a'), ('#c82a9a', '#40ffb0'))[k % 6]
    E, B = paint(c, .3, .2, .2), flat('#14101e', .5)
    prof = [(y, 0), (y, .82), (y - .16, .90), (y - .12, .98), (y + .06, 1.02), (y + .16, 1.42), (y + .02, 1.46), (y + .02, h), (y + .62, h), (y + .62, 0)]
    for a, b in ((x - w / 2 - .03, x - w / 2), (x + w / 2, x + w / 2 + .03)):
        g.prism(prof[::-1], a, b, E)
        g.tube([((a + b) / 2, p - .008, q) for p, q in prof[:8]], .012, emit(c2, 3, 1.5), 5)
    g.box(x - w / 2, x + w / 2, y + .03, y + .6, 0, .84, E)
    g.prism([(y + .03, .80), (y - .13, .89), (y - .10, .96), (y + .10, .98)][::-1], x - w / 2, x + w / 2, B)
    g.box(x - w / 2, x + w / 2, y + .17, y + .6, .96, 1.46, B)
    g.box(x - w / 2, x + w / 2, y + .03, y + .6, 1.46, h, B)
    for q in (.10, .22, .34):                                 # stripes on the belly
        g.box(x - w / 2, x + w / 2, y + .018, y + .03, .42 + q, .47 + q, flat(c2, .5))
    g.box(x - .13, x + .13, y + .012, y + .03, .08, .38, flat('#1c1826', .4))
    for q in (-.06, .06):
        g.box(x + q - .02, x + q + .02, y + .004, y + .012, .24, .32, emit('#ff4a2a', 5, 2.2))
    for q in (-.18, .06):
        g.tube([(x + q, y - .06, .93), (x + q, y - .07, 1.01)], .010, chrome(), 5)
        g.ball(x + q, y - .07, 1.02, .026, flat('#e81e2a', .2), 8)
    for q in range(4):
        g.ball(x + (.14 if q < 2 else -.10) + (q % 2) * .055, y - .075 + .02 * (q % 2), .955, .016, flat(('#ffe04a', '#40d0ff', '#ff5ac0', '#40ff90')[q], .3), 6)
    card(art2d.label(GAMES[k % 6], c, c2, _RIG, 300, 100, False), x, (1.48 + h) / 2, w - .02, h - 1.50, y=y + .012, glow=1.1, name='card sharp')
    return (x - w / 2 + .05, x + w / 2 - .05, 1.02, 1.42), y + .155


def _screens(K, sets, name, fps=5, glow=2.0):
    """sets = [((x0, x1, z0, z1), y, game)]: runs their games, up to 3.9 m of them in one part"""
    lo, groups = min(q[0][0] for q in sets), {}
    for q in sets:
        groups.setdefault(int((q[0][0] - lo) / 3.9), []).append(q)
    for k, gr in groups.items():
        fr = [[card(_game(c, i), (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[1] - b[0], b[3] - b[2], y=y, glow=glow, name='card sharp') for i in range(4)] for b, y, c in gr]

        def play(i, fr=fr):
            for q in fr:
                for j, o in enumerate(q):
                    o.hide_render = j != i
        K.anim(f'{name}_{k}', geo.bounds([o[0] for o in fr], 1.), 4, fps, play)


def cabinet(K, u, y=219, game=0, z=0., name=None, power=14):
    """one arcade cabinet that plays, its foot on screen line y (game: number in GAMES)"""
    g, d = G('cabinet'), D(y, z)
    if z:
        g.box(X(u) - .4, X(u) + .4, d - .05, d + .7, 0, z, wood('#6a4a38'))
    b, yy = _cab(g, X(u), d, game)
    if z:
        g.shift(0, 0, z)
    g.build()
    _screens(K, [((b[0], b[1], b[2] + z, b[3] + z), yy, game)], name or _name('game', u))
    if power:
        light('POINT', (X(u), d - .28, 1.2 + z), power, ('#8a6aff', '#5ab0ff', '#ff8a4a', '#c06aff', '#8ac0ff', '#ffc06a')[game % 6], .12)


def claw(K, g, x, y, name=None, prize='#ff8ad0'):
    """crane machine full of plush pigeons; the claw comes down, takes one and loses it again. y = its front in metres"""
    w, r, E = .88, R(), paint('#e83a7a', .3, .15, .2)
    g.box(x - w / 2, x + w / 2, y, y + .75, 0, .74, E)
    g.box(x - w / 2, x + w / 2, y, y + .75, 1.72, 2.0, E)
    g.box(x - w / 2, x + w / 2, y + .72, y + .75, .74, 1.72, roomwall('#5a3aa0', '#ff8ad0', 2.2, .7, 1.9))
    for a in (x - w / 2 + .02, x + w / 2 - .02):
        for b in (y + .02, y + .73):
            g.tube([(a, b, .74), (a, b, 1.72)], .02, chrome(), 6)
    g.quad(x - w / 2, x + w / 2, .74, 1.72, y + .005, glass(refl=.05, dirt=.0))
    card(art2d.label('GRAB A PIGEON', '#2a1450', '#ffe04a', _BEB, 330, 90, False), x, 1.86, w * .92, .22, y=y - .012, glow=1.0, name='card sharp')
    for i in range(34):                                       # plush pigeons
        px, pz = x + r.uniform(-.36, .36), .78 + abs(r.gauss(0, .10))
        py, m = y + r.uniform(.12, .6), flat(r.choice(('#8a9ad0', '#ff8ad0', '#ffd84a', '#7ae0c0', '#c88aff', '#f4f0ff')), .9)
        s_ = r.choice((-1, 1))
        g.ball(px, py, pz, .075, m, 8)
        g.ball(px + .05 * s_, py - .03, pz + .075, .045, m, 7)
        g.lathe([(.016, 0), (0, .04)], px + .085 * s_, py - .05, pz + .07, flat('#ff9a2a'), 5)
        g.ball(px + .06 * s_, py - .07, pz + .09, .009, flat('#141018', .3), 5)
    g.box(x - w / 2 + .06, x + w / 2 - .06, y - .14, y + .02, .70, .76, flat('#1c1826', .3))
    g.tube([(x - .2, y - .08, .76), (x - .2, y - .09, .86)], .010, chrome(), 5)
    g.ball(x - .2, y - .09, .87, .03, flat('#e81e2a', .2), 8)
    g.lathe([(.035, 0), (.03, .02), (0, .02)], x + .12, y - .07, .76, emit('#40ff80', 5, 2.), 10)
    q = G('claw')
    q.tube([(0, 0, .06), (0, 0, .9)], .008, chrome(), 5)
    q.lathe([(.05, 0), (.055, .05), (.02, .07), (0, .07)], 0, 0, 0, chrome(), 12)
    for k in range(3):
        a = .6 + k * 2.09
        q.tube([(.04 * math.cos(a), .04 * math.sin(a), .01), (.10 * math.cos(a), .10 * math.sin(a), -.06), (.07 * math.cos(a), .07 * math.sin(a), -.14)], .010, chrome(), 5)
    c = q.build()
    p = G('prize')
    p.ball(0, 0, -.17, .075, flat(prize, .9), 8)
    p.ball(.05, -.03, -.10, .045, flat(prize, .9), 7)
    t = p.build()
    path = ((-.22, 1.56, 0), (-.08, 1.56, 0), (.06, 1.56, 0), (.06, 1.34, 0), (.06, 1.14, 1), (.06, 1.34, 1), (.0, 1.50, 1), (-.06, 1.52, 0))

    def grabs(i):
        a, b, h = path[i]
        c.location = (x + a, y + .36, b)
        t.location, t.hide_render = (x + a, y + .36, b), not h
        c.scale = (1, 1, min(1., (1.72 - b) / .9)) if b > .82 else (1, 1, 1)
    K.anim(name or _name('claw', U(x)), (U(x - w / 2), U(x + w / 2), SY(1.72, y + .1), SY(.92, y + .1)), 8, 4, grabs, wait=[2, 6])


def arcade(K, u0, u1, top, name='STARLIGHT', sub='ARCADE', wall=None, door=None, sign=None, c=YELLOW, c2=MAGENTA, power=90, kids=True):
    """games arcade, 220 units or wider: open front, a row of cabinets that all play, crane machine, change booth, high scores, glowing carpet, sunburst sign.
    door = x of the entrance, sign = (x, y) of the sunburst"""
    f, du, r = _front(u0, u1, top, wall or _wall(3), cornice=False), door or (u0 + u1) / 2, R()
    g, su = f.g, sign or (du, top + 36)
    f.coping(h=.18)
    E, T = paint('#28184a', .3, .25, .25), chrome()
    a, b = u0 + 10, u1 - 10
    s = _open(f, a, b, 141, 2.2, '#3a2a78', '#8a5aff', 1.0, 3.2, carpet('#241250', '#ff4ab0', .42))
    s.lamps(62, '#b08aff', max(2, round(s.w / 4)))
    s.fill(60, '#ffb0e0')
    w, x0, x1, dx = X(b) - X(a), X(a), X(b), X(du)
    # front: low panels with neon, posts, glass, the middle open
    for p, q in ((x0, dx - 1.0), (dx + 1.0, x1)):
        g.box(p, q, -.05, .12, 0, .46, E)
        g.box(p, q, -.07, .14, .46, .50, T)
        n = max(1, round((q - p) / 1.9))
        for i in range(n + 1):
            e = p + (q - p) * i / n
            g.box(e - .035, e + .035, -.02, .06, .5, f.z(141), T)
        g.quad(p, q, .5, f.z(141), .03, glass(refl=.05, dirt=.02))
    for e in (dx - 1.0, dx + 1.0):
        g.box(e - .10, e + .10, -.12, .2, 0, f.z(141), E)
        t = G('neon post')
        t.tube([(e, -.14, .1), (e, -.14, f.z(143))], .016, tube(c2), 6)
        t.build()
    t = G('neon low')
    for p, q in ((x0 + .06, dx - 1.14), (dx + 1.14, x1 - .06)):
        for i, cc in enumerate((CYAN, VIOLET)):
            t.tube([(p, -.075, .30 - i * .10), (q, -.075, .30 - i * .10)], .013, tube(cc), 6)
    t.build()
    # stars and a ringed planet on the back wall
    for i in range(int(w * 5)):
        x, z = r.uniform(s.x0, s.x1), r.uniform(1.0, 2.6)
        g.box(x - .012, x + .012, s.y1 - .012, s.y1 - .006, z - .012, z + .012, emit(r.choice(('#ffffff', '#8ad8ff', '#ffb0e0', '#ffe890')), 2, 1.6))
    # the row of machines
    slots, x = [], s.x0 + .45
    while x < s.x1 - .35:
        slots.append(x)
        x += .74
    k, sets = 0, []
    skip = {i for i, q in enumerate(slots) if abs(q - dx) < .92} if len(slots) > 9 else set()
    cl = len(slots) - 2 if len(slots) > 6 else None
    for i, x in enumerate(slots):
        if i in skip:
            continue
        if i == cl:
            claw(K, g, x + .10, s.y1 - .95, _name('claw', u0))
            continue
        if cl and i == cl + 1:
            continue
        yy = s.y1 - .72 - (.10 if i % 3 == 1 else 0)
        sets.append((*_cab(g, x, yy, (k * 5 + int(u0) // 7) % 6), (k * 5 + int(u0) // 7) % 6))
        k += 1
    _screens(K, sets, _name('games', u0))
    if skip:                                                  # change booth
        x = dx
        yy = s.y1 - .95
        g.box(x - .62, x + .62, yy, yy + .9, 0, .95, paint('#e8a020', .35, .2, .3))
        g.box(x - .66, x + .66, yy - .05, yy + .9, .95, 1.0, T)
        g.box(x - .62, x + .62, yy, yy + .9, 1.95, 2.25, paint('#e8a020', .35, .2, .3))
        for e in (-.60, .60):
            g.tube([(x + e, yy, 1.0), (x + e, yy, 1.95)], .02, T, 6)
        for e in range(9):
            g.tube([(x - .48 + e * .12, yy, 1.0), (x - .48 + e * .12, yy, 1.95)], .006, brass(), 4)
        card(art2d.label('CHANGE. NOT ADVICE.', '#28104a', '#ffe04a', _BEB, 420, 84, False), x, 2.08, 1.16, .24, y=yy - .012, glow=1.0, name='card sharp')
        person('townb', x, yy + .35, -.12, 'idle', 2, glow=.8, dress=2)
        light('POINT', (x, yy + .1, 1.85), 26, '#ffd890', .1)
    m = art2d.board(('HIGH SCORES', 'MOM 99990', 'ZED 64200', 'LIL 51750', 'ZED 51749', 'DAD 120'), '#140c2a', '#ff5ac0', '#7affd0', 260, 230)
    card(m, slots[-1] + .34 if cl else dx, 1.44, .86, .76, y=s.y1 - .02, glow=1.0, name='card sharp')
    if cl:                                                    # the trophy nobody has beaten, and a stool
        g.box(slots[-1] + .02, slots[-1] + .62, s.y1 - .42, s.y1 - .04, 0, .62, E)
        _trophy(g, slots[-1] + .34, s.y1 - .24, .62, .36)
    floor_card(_blacklight(), dx, .30 + 1.1, 2.6, 2.2, .006, glow=.85)
    aim(light('AREA', (dx, .25, 2.3), 90, '#ff9ae8', 1.8, None, .4), (dx, -1.1, 0))
    if kids:
        for i, (q, cid, an) in enumerate((((slots[1] if len(slots) > 3 else slots[0]) + .1, 'townc', 'victory'), (slots[len(slots) // 3] + .1, 'towna', 'idle'), (slots[-4 if len(slots) > 8 else -1] - .1, 'townd', 'talk'))):
            living(_name('kid%d' % i, u0), cid, q, s.y1 - 1.25, 0., an, 4, 5, k=.88, dress=i + 1, glow=.5, flip=i == 1, wait=[0, 2 + i] if i else None)
    f.done()
    # over the entrance
    lines(K, u0 + 3, u1 - 3, (133.5, 137), (c2, CYAN), power=26)
    lines(K, u0 + 3, u1 - 3, (top + 6.5,), CYAN, power=0)
    rw, rh = min(150, (u1 - u0) * .55), min(66, 128 - top)
    rays(K, su[0], su[1], rw, rh, name=_name('burst', du), power=power * .7)
    word(K, name, su[0], su[1] - rh * .10, .52, c, _BUN, face='#6a4a10', out=.52, width=X(rw) * .96, power=power)
    word(K, sub, su[0], su[1] + rh * .27, .34, c2, _BUN, face='#5a1040', out=.56, width=X(rw) * .60, power=0, buzz=None, glow=0.)
    for sd in (-1, 1):                                        # smaller things left and right, when there is room
        q = su[0] + sd * (rw / 2 + 46)
        if u0 + 26 < q < u1 - 26:
            shape(K, ('dice', 'star')[sd > 0], q, top + 44, 1.2, power=46)
    return f


def closed(K, u0, u1, top, name='GAIETY', missing=(2,), rows=('CLOSED', 'THANK YOU BELLWETHER'), gaps='8,17', wall=None, y=(130, 156), flowers=True):
    """theatre that has shut for good, 170 units or wider: letters missing from the name, dark canopy with holes in the message, boarded doors with a chain, torn bills,
    and one stage door lamp that somebody still pays for, with fresh flowers under it"""
    f = _front(u0, u1, top, wall or stucco('#7a6a80', .9, .8, '#5a4a5c', .3), '#9a8a98', cornice=True, brackets=6)
    g, r, c, w = f.g, R(), (u0 + u1) / 2, u1 - u0
    # blind arches with boards between flat columns
    n = max(3, round(w / 56) // 2 * 2 + 1)
    for i in range(n):
        u = u0 + w * (i + .5) / n
        if y[0] - top > 62:
            f.win(u, top + 34, 20, max(24, y[0] - top - 52), 'boarded', None, False, head='stone', power=0)
    f.pilasters([u0 + w * i / n for i in range(1, n)], top + 13, y[0] - 9, .30)
    # the name: tin letters, some gone, one hanging
    lh, m = .74, len(name)
    q = min(1.02, (X(w) - 1.2) / m)
    yy = top + 26
    for i, ch in enumerate(name):
        u = c + U(q * (i - (m - 1) / 2))
        if i in missing:
            for a, b in ((-.2, .25), (.2, .25), (-.2, -.25), (.2, -.25)):
                g.tube([(X(u) + a, 0, f.z(yy) + b), (X(u) + a, -.10, f.z(yy) + b)], .02, iron(), 5)
            text(ch, X(u), f.z(yy), lh, flat('#463a50', .95), _ALF, y=-.004, ext=.002, bev=0, name='text noink')
        else:
            tilt = i == (missing[0] + 2) % m if missing else False
            text(ch, X(u) + (.06 if tilt else 0), f.z(yy) - (.14 if tilt else 0), lh, paint('#a83a44', .6, .7, .9, under='#5a4038'), _ALF, y=-.10, ext=.05, bev=.006, name='text', rot=.24 if tilt else 0.)
    # lobby behind boards
    half = 40 if w > 230 else 34
    a, b = c - half, c + half
    f.holes.append((X(a), X(b), 0, f.z(y[1] + 4)))
    g.box(X(a), X(b), .5, .52, 0, 2.4, flat('#1a1424', .9))
    for i in range(4):
        x = X(a) + X(b - a) * (i + .5) / 4
        hw = X(b - a) / 8 - .05
        for p0, p1, e0, e1 in ((-hw, -hw + .1, 0, 2.05), (hw - .1, hw, 0, 2.05), (-hw, hw, 0, .3), (-hw, hw, 1.95, 2.05), (-hw, hw, .98, 1.05)):
            g.box(x + p0, x + p1, .06, .12, e0, e1, paint('#6a3a44', .6, .7, .9, under='#4a3428'))
        for z in (.42, .78, 1.20, 1.55, 1.82):
            t = r.uniform(-.05, .05)
            g.slab([(x - hw - .02, z - .08 - t), (x + hw + .02, z - .08 + t), (x + hw + .02, z + .08 + t), (x - hw - .02, z + .08 - t)], .02, .05, wood(r.choice(('#8a7260', '#9a8068', '#78624f'))))
    for k in range(11):                                       # chain and lock
        x = X(c) - .28 + k * .056
        g.ring(x, 0, 1.02 - .10 * (1 - ((k - 5) / 5) ** 2), .018, .030, -.03, .01, steel(), 8)
    g.box(X(c) - .06, X(c) + .06, -.05, .0, .76, .88, brass())
    _tag('CLOSED|FOR GOOD|IT WAS GOOD', c - 20, 181, .66, .42, -.0, '#e8dcc0', '#5a2430', rot=-.03, glow=.15)
    for sd in (-1, 1):                                        # empty cases, torn bills
        u = (u0 + (33 if flowers else 0) + a) / 2 if sd < 0 else (b + u1) / 2
        x = X(u)
        g.box(x - .52, x + .52, -.10, 0, .62, 1.86, paint('#4a2a3a', .6, .7, .9))
        g.box(x - .45, x + .45, -.105, -.09, .70, 1.78, flat('#6a5a6a', .9))
        if sd < 0:
            card(film('canal'), x - .06, 1.22, .72, .98, y=-.112, glow=.05, rot=.10, tint='#b0a0a8', name='card sharp')
        else:
            for i in range(5):
                z = r.uniform(.85, 1.6)
                g.slab([(x - r.uniform(.1, .4), z), (x + r.uniform(.05, .4), z + r.uniform(-.05, .05)), (x + r.uniform(0, .3), z + r.uniform(.12, .3)), (x - r.uniform(.1, .35), z + r.uniform(.1, .25))], -.115, -.108, flat(r.choice(('#e8dcc0', '#c86a5a', '#6a9aa8')), .9))
            card(art2d.graffiti('SAINTS', 'tag', ('#ff5ab8', '#38d8ff', '#1c1420')), x, 1.2, 1.1, .52, y=-.125, glow=.25, name='card sharp')
    if flowers:                                               # the stage door
        u = u0 + 17
        f.door(u, .95, 2.05, 'steel', '#4a5a6a', transom=0, lit=False)
        _tag('STAGE DOOR', u, 176, .56, .15, .02, '#28203a', '#ffe0a0', glow=.2)
        f.lamp(u, 146, 'cage', '#ffc070', 60)
        fx, fz = X(u) + .42, .0
        for k in range(9):
            t = r.uniform(-.35, .35)
            g.tube([(fx, -.12, fz + .02), (fx + t * .5, -.14, fz + .34 + r.uniform(0, .1))], .006, flat('#3a7a3a'), 4)
            g.ball(fx + t * .5, -.15, fz + .37 + r.uniform(0, .1), .045, flat(r.choice(('#ff5a6a', '#ffd0d8', '#ff8a9a', '#fff0f0')), .7), 7)
        g.lathe([(.10, 0), (.05, .02), (.13, .26)], fx, -.13, 0, flat('#f0e8f0', .6), 10)
        _tag('FOR LILA|ALWAYS', u + 17, 204, .30, .18, -.29, '#fff4e0', '#a81e4a', glow=.3)
    f.done()
    canopy(K, c - w * .33, c + w * .33, *y, rows, out=1.1, dead=True, gaps=gaps, red=())
    q = G('pigeons')
    for i in range(4):
        st.pigeon(q, c - w * .26 + i * 17 + r.uniform(-4, 4), -1.0, Z(y[0], -1.1) + .13, r.random() < .5)
    q.build()
    st.weeds(K, c - w * .40, 8, 14)
    return f


def flats(K, u0, u1, top, base='door', wall=None, name=None, lit=.5, light_=70):
    """plain block between the shows. base: door (steps, lamp, barred windows), bills (a wall under layers of posters), garage (roller door), wall (bare brick for a mural, with pipes and a standpipe)"""
    f, r = _front(u0, u1, top, wall or _wall(int(u0) // 40)), R()
    g, c, w = f.g, (u0 + u1) / 2, u1 - u0
    f.band(148, .12, .07)
    _upper(f, 144, lit, fill={i: v for i, v in enumerate(r.sample(['curtain', 'tv', 'plant', 'person', 'blind', 'cat', 'lamp', 'nets', 'fan', 'curtain', 'blind', 'nets'], 12))}, head='stone')
    f.ac(u0 + w * (.5 if round((w - 10) / 50) % 2 == 0 else .28), top + 52)
    f.pipe(u1 - 6, top + 6)
    if base == 'door':
        du = u0 + w * .32
        f.stoop(du, 1.5, .50, 3, style='panel', color='#7a2a3a', lit=True, glow='#ffc070', number=r.choice((12, 44, 67, 81)))
        f.lamp(du + 21, 160, 'globe', '#ffd090', light_)
        n = max(1, int((u1 - du - 30) / 40))
        for i in range(n):
            u = du + 44 + i * 38
            if u < u1 - 16:
                f.win(u, 166, 20, 28, 'sash', ('blind', 'curtain', 'cat')[i % 3], i % 2 == 0, '#ffb868', head='stone', power=0)
                for k in range(6):
                    g.tube([(X(u) - .32 + k * .128, -.06, f.z(195)), (X(u) - .32 + k * .128, -.06, f.z(164))], .010, iron(), 5)
                g.tube([(X(u) - .36, -.06, f.z(180)), (X(u) + .36, -.06, f.z(180))], .010, iron(), 5)
    elif base == 'bills':
        x, k = u0 + 12, 0
        names = list(FILMS)
        while x < u1 - 22:
            for j in range(2):
                h = r.uniform(.92, 1.08)
                f.picture(film(names[(k * 2 + j * 3) % len(names)]), x + 8 + r.uniform(-1, 1), 175 + j * 26 - 4, h * .70, h, r.uniform(-.05, .05), .010 + .004 * ((k + j) % 3), glow=.06, tint=r.choice(('#d8c8d0', '#ffffff', '#c8b8c8')))
            x += 20
            k += 1
        f.lamp(c, 152, 'gooseneck', '#ffd8a0', 0)
        aim(light('SPOT', (X(c), -.95, f.z(148)), light_ * 3, '#ffd8a0', .1, spot=100), (X(c), 0, .8))
        card(art2d.graffiti('ARDENT', 'throw', ('#38d8ff', '#ff3fa8', '#1c1420')), X(c), .72, 2.1, .85, y=-.03, glow=.2, name='card sharp')
    elif base == 'garage':
        f.door(c, 2.5, 2.3, 'roller', '#5a6a8a', transom=0, lit=False)
        f.lamp(c, 141, 'gooseneck', '#ffd8a0', 0)
        aim(light('SPOT', (X(c), -.95, f.z(138)), light_ * 3, '#ffd8a0', .1, spot=90), (X(c), 0, .9))
        card(art2d.graffiti('NO PARKING', 'stencil', ('#ffe04a', '#ffe04a', '#1c1420')), X(c), 1.25, 2.0, .7, y=.02, glow=.15, name='card sharp')
        for q in (c - 46, c + 46):
            if u0 + 12 < q < u1 - 12:
                f.vent(q, 172, .7, .5)
    else:
        f.lamp(u0 + 18, 156, 'cage', '#ffc070', light_)
        f.vent(u1 - 24, 178, .7, .45)
        st.standpipe(g, u0 + 34)
        f.meter(u1 - 44, 1.1)
    f.done()
    return f


# ================================================================================================= back alley
def _clothpic(path, fn, nu=24, nv=8, glow=.12, name='cloth picture'):
    """picture on a curved cloth: fn(a, b) -> (x, y, z) with a from left to right and b from bottom to top, 0..1"""
    me = bpy.data.meshes.new(name)
    v = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me.from_pydata(v, [], fs)
    uv = me.uv_layers.new(name='UVMap')
    for q in me.loops:
        i = q.vertex_index
        uv.data[q.index].uv = ((i % (nu + 1)) / nu, (i // (nu + 1)) / nv)
    me.materials.append(picture(path, .85, glow, 0., None))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me))


def banner(K, u, y, w=5., h=1.35, text_=('ALLEY CAT CUP',), d=-.05, sag=.16, c='#ece2d0', inks=('#c81e2a', '#28203a'), cat=True, glow=.20):
    """hand-painted bed sheet on a rope: u, y = its middle on screen, w and h in metres, text_ = its lines"""
    x, z, r = X(u), Z(y, d), R()
    ph = r.uniform(0, 6)
    dip = lambda a: -4 * sag * a * (1 - a)
    fn = lambda a, b: (x + (a - .5) * w * (1 - .012 * (1 - b)), d - .035 * math.sin(a * 21 + ph) * (1.2 - b) - .06 * (1 - b), z + (b - .5) * h + dip(a) * (.4 + .6 * b) + (0 if b > .5 else .02 * math.sin(a * 17 + ph)))
    _clothpic(_bedsheet(tuple(text_), int(w * 190), int(h * 190), c, inks, cat), fn, 40, 6, glow)
    g = G('rope')
    p = [fn(a / 12, 1.) for a in range(13)]
    p = [(p[0][0] - .45, d + .02, p[0][2] + .18)] + p + [(p[-1][0] + .45, d + .02, p[-1][2] + .18)]
    g.tube([(a, b - .01, e + .012) for a, b, e in p], .014, flat('#c8b088', .9), 5)
    for a in (0, .2, .4, .6, .8, 1.):                         # pegs
        q = fn(a, 1.)
        g.box(q[0] - .014, q[0] + .014, q[1] - .03, q[1] + .01, q[2] - .05, q[2] + .05, wood('#c89a5a'))
    g.build()


def fence(K, u0, u1, y0, y1=214, d=0., barbs=True, step=.115, holes=(), c=None):
    """chain-link fence between screen lines y0 and y1; barbs = three strands of barbed wire on top; holes = [(x, y, r in metres)] where something has gone through"""
    g, m, a, b, z0, z1 = G('fence'), galv(), X(u0), X(u1), Z(y1, d), Z(y0, d)
    m2 = c and paint(c, .5, .4, .5) or steel()
    W_, H = b - a, z1 - z0
    hs = [(X(q[0]), Z(q[1], d), q[2]) for q in holes]

    def strand(p, q):
        """a diagonal wire, cut where it meets a hole"""
        n = 14
        run = []
        for k in range(n + 1):
            e = (p[0] + (q[0] - p[0]) * k / n, p[1], p[2] + (q[2] - p[2]) * k / n)
            if any(math.hypot(e[0] - hx, e[2] - hz) < hr for hx, hz, hr in hs):
                if len(run) > 1:
                    g.tube([run[0], run[-1]], .0075, m, 3, False)
                run = []
            else:
                run.append(e)
        if len(run) > 1:
            g.tube([run[0], run[-1]], .0075, m, 3, False)
    k = -H
    while k < W_:
        for s in (1, -1):
            p, q = max(0, k), min(W_, k + H)
            if q - p > .02:
                e0, e1 = p - k, q - k
                strand((a + p, d - .006 * s, z0 + e0 if s > 0 else z1 - e0), (a + q, d - .006 * s, z0 + e1 if s > 0 else z1 - e1))
        k += step * 1.414
    n = max(1, round(W_ / 2.4))
    for i in range(n + 1):
        x = a + W_ * i / n
        g.tube([(x, d + .03, z0 - .1), (x, d + .03, z1 + .05)], .034, m2, 8)
        if barbs:
            g.tube([(x, d + .03, z1), (x, d - .24, z1 + .32)], .018, m2, 5)
    for z in (z0 + .05, z1 - .02):
        g.tube([(a, d + .02, z), (b, d + .02, z)], .024, m2, 7)
    if barbs:
        for i in range(3):
            y, z = d - .06 - .08 * i, z1 + .10 + .10 * i
            g.tube([(a, y, z), (b, y, z)], .006, m, 4)
            x = a + .05 * i
            while x < b:
                g.tube([(x - .03, y - .02, z - .025), (x + .03, y + .02, z + .025)], .005, m, 3)
                g.tube([(x - .03, y - .02, z + .025), (x + .03, y + .02, z - .025)], .005, m, 3)
                x += .19
    g.build()


def crowd(K, u0, u1, d=1.1, rows=3, cheer=4, name=None, haze=('#ff9a5a', '#c84a9a'), signs=('MEOW', 'KO', 'MO', '9 LIVES'), rise=.42, power=170, gap=13.5, back=True):
    """a crowd as shadows on crates, rim-lit from behind, for behind a fence: rows rise by `rise` metres. cheer = how many of them jump and shout.
    signs = what they hold up; haze = two colours of the light behind them (back=False: no glowing back)"""
    r, g, E, a, b = R(), G('stand'), flat('#1a1226', .9), X(u0), X(u1)
    spots = []
    for j in range(rows):
        y = d + .62 * j
        g.box(a - .3, b + .3, y - .12, y + .5, -.3, rise * j, E)
        n = int((u1 - u0) / gap)
        for i in range(n):
            spots.append((j, u0 + (u1 - u0) * (i + .5 + (.25 if j % 2 else -.05)) / n + r.uniform(-2.5, 2.5), y))
    pick = set(r.sample([i for i, q in enumerate(spots) if q[0] > 0 and u0 + 14 < q[1] < u1 - 14], cheer)) if cheer else set()
    for i, (j, u, y) in enumerate(spots):
        cid, k = 'town' + 'abcd'[r.randrange(4)], r.uniform(.94, 1.10)
        t = shade(('#6a4478', '#5a4686', '#784a70')[i % 3], -.14 * (rows - 1 - j) + .10)
        if i in pick:
            living('%s%d' % (name or _name('fans', u0), i), cid, X(u), y, rise * j, 'victory', 4, 6, wait=[0, 3], tint=t, glow=.26, k=k, flip=u > (u0 + u1) / 2, dress=i % 5 + 1)
        else:
            person(cid, X(u), y, rise * j + r.uniform(-.03, .03), r.choice(('idle', 'idle', 'talk', 'victory')), r.randrange(4), u > (u0 + u1) / 2, .24, t, k, i % 5 + 1)
    for i, t in enumerate(signs):                             # cardboard on sticks
        x = a + (b - a) * (i + .5 + r.uniform(-.2, .2)) / len(signs)
        y, z = d + .62 * (rows - 1) - .2, rise * (rows - 1) + 2.05 + r.uniform(0, .15)
        rot = r.uniform(-.14, .14)
        card(_placard((t,), '#e8d8b8', ('#c81e2a', '#28203a')[i % 2], 240, 150, _MARK, False), x, z, .72, .44, y=y, glow=.22, rot=rot, name='card sharp')
        g.box(x - .02, x + .02, y + .01, y + .03, z - .75, z - .2, wood('#8a6a4a'))
    g.build()
    if back:
        y = d + .62 * rows + 1.4
        s = Sh('haze' + haze[0] + haze[1])
        z = s.xyz(s.pos())[2]
        nd = s.n('ShaderNodeEmission', {'Color': s.mix(s.smooth(z, .5, 5.5), lin(haze[0]), lin(haze[1])), 'Strength': s.mul(s.smooth(z, 8.5, 1.2), .85)})
        s.t.links.new(nd.outputs[0], s.out.inputs[0])
        s.m.cycles.emission_sampling = 'NONE'
        h = G('haze noink')
        h.quad(a - 1, b + 1, -1.2, 9.5, y, s.m)
        h.build()
    if power:                                                 # light in their backs
        n = max(1, round((b - a) / 5))
        for i in range(n):
            x = a + (b - a) * (i + .5) / n
            aim(light('AREA', (x, d + .62 * rows + .9, rise * rows + 2.6), power, haze[i % 2], 2.6, None, .8), (x, d, .8))


def ringlights(K, u0, u1, y=30, n=4, power=700, d=-3.2, c='#ffe2b0', beams=.20, name=None):
    """steel tube with big lamps hung over a fight; their cones stand in the haze and one of them stutters. y = screen line of the tube, d = how far in front of the wall"""
    g, a, b, z, I = G('ringlights'), X(u0), X(u1), Z(y, d), iron()
    g.tube([(a - .3, d, z), (b + .3, d, z)], .045, steel(), 8)
    g.tube([(a - .3, d, z + .30), (b + .3, d, z + .30)], .03, steel(), 6)
    k = a - .3
    while k < b:
        g.tube([(k, d, z), (k + .25, d, z + .30), (k + .5, d, z)], .015, steel(), 4)
        k += .5
    for x in (a, (a + b) / 2, b):
        g.tube([(x, d, z + .3), (x, d, z + 4.)], .014, I, 5)
    g.wire((a - .2, d - .05, z + .02), (b + .2, d - .05, z + .02), .12, .014)
    for i in range(n):
        x = a + (b - a) * (i + .5) / n
        g.tube([(x, d, z), (x, d, z - .16)], .02, I, 6)
        g.lathe([(.06, .30), (.12, .26), (.36, .02), (.38, 0), (.35, 0), (.10, .20), (0, .22)], x, d, z - .48, paint('#38506a', .35, .4, .5), 22)
        with grab() as o:
            q = G('lamp')
            q.ball(x, d, z - .44, .13, emit(c, 30, 3.4), 12)
            q.build()
            light('SPOT', (x, d, z - .52), power, c, .22, (0, 0, 0), spot=74)
            if beams:
                h = 5.2
                q = card(_beam(128, 512, True), x, z - .50 - h / 2, 3.4, h, y=d + .05, glow=beams, tint=c, name='beam noink')
        if i == n - 2:
            K.flicker(name or _name('ringlight', u0), (U(x) - 44, U(x) + 44, y - 4, y + 150), o, 'buzz', every=[8, 22])
        K.glow(U(x), y + 14, 46, c, .22)
    g.build()


def ringfloor(K, u, y, w=9.5, h=8.0, z=st.ROAD):
    """boxing ring painted on the ground, a paw in the middle; u, y = its middle, w across and h deep in metres"""
    floor_card(_ringart(), X(u), D(y, z), w, h, z + .003, glow=.05)


def timekeeper(K, u, y=218, name=None, board=True):
    """table of the cup: brass bell with its hammer, tin cup of money, bucket and stool, card with the round. The bell rings now and then"""
    g, d, x = G('timekeeper'), D(y), X(u)
    g.box(x - .60, x + .60, d, d + .42, .68, .73, wood('#9a6a42'))
    for a in (-.54, .54):
        for b in (d + .04, d + .38):
            g.tube([(x + a, b, .68), (x + a * 1.1, b, 0)], .022, wood('#7a5234'), 6)
    B = brass()
    bz = 1.12
    g.box(x - .30, x + .04, d + .30, d + .34, .73, 1.40, wood('#6a4028'))
    g.lathe([(.16, 0), (.155, -.05), (.10, -.09), (0, -.10)], x - .13, d + .29, bz, B, 22, 'y')
    g.ball(x - .13, d + .17, bz, .022, chrome(), 8)
    h = G('hammer')
    h.tube([(0, 0, 0), (.20, 0, .10)], .012, chrome(), 5)
    h.ball(0, 0, 0, .030, chrome(), 8)
    o = h.build()

    def ring(i):
        o.location, o.rotation_euler = (x - .02 - (.02 if i == 1 else 0), d + .19, bz - .06), (0, -.5 if i % 2 else 0, 0)
    K.anim(name or _name('bell', u), (U(x - .34), U(x + .26), SY(1.44, d), SY(.92, d)), 4, 9, ring, wait=[6, 16], runs=3)
    g.lathe([(.06, 0), (.07, .13), (.06, .13), (0, .02)], x + .30, d + .16, .73, galv(), 14)      # the purse
    for a, b, q in ((-.02, .15, .4), (.02, .16, -.3), (.03, .13, .1)):
        g.slab([(x + .30 + a - .035, .84), (x + .30 + a + .035, .84), (x + .30 + a + .035 + q * .1, .84 + b), (x + .30 + a - .035 + q * .1, .84 + b)], d + .15, d + .155, flat('#7ab07a', .8))
    g.lathe([(.13, 0), (.16, .26), (.15, .26), (0, .22)], x + .86, d + .10, 0, paint('#4a6a8a', .4, .5, .7), 16)
    g.lathe([(.145, .235), (0, .235)], x + .86, d + .10, 0, flat('#2a3a4a', .08), 16)
    g.lathe([(.17, .44), (.18, .47), (.17, .50), (0, .50)], x - .92, d + .16, 0, paint('#c83a30', .4, .3, .4), 18)
    for a in range(4):
        q = .8 + a * 1.57
        g.tube([(x - .92 + .12 * math.cos(q), d + .16 + .10 * math.sin(q), .45), (x - .92 + .18 * math.cos(q), d + .16 + .15 * math.sin(q), 0)], .016, iron(), 5)
    g.sheet(lambda a, b: (x + .46 + a * .22, d - .012 - .01 * math.sin(a * 9), .46 + b * .29), 6, 3, cloth('#f0ece4', '#c83a4a'))      # towel over the edge
    g.build()
    if board:
        q = _placard(('ROUND', '1'), '#f4ead0', '#c81e2a', 180, 230, _ALF)
        card(q, x + .30, 1.30, .46, .58, y=d + .36, glow=.3, rot=-.04, name='card sharp')


def oddsboard(K, u, y=(150, 204), d=0., rows=("MO'S ODDS", 'NEWCOMER 9-1', 'MA 2-1', 'THE BAKER 4-1', 'THE DOG EVENS')):
    """blackboard with chalk odds on the wall; y = its top and bottom line"""
    z1, z0 = Z(y[0], d), Z(y[1], d)
    h = z1 - z0
    w, g = h * .74, G('board')
    g.box(X(u) - w / 2 - .05, X(u) + w / 2 + .05, d - .05, d, z0 - .05, z1 + .05, wood('#8a5a38'))
    g.box(X(u) - w / 2 - .02, X(u) + w / 2 + .02, d - .11, d - .05, z0 - .05, z0 - .02, wood('#8a5a38'))
    g.build()
    card(_placard(tuple(rows), '#22302c', '#e8f0e0', 260, int(260 / .74), _MARK, False, pc='#ffd84a'), X(u), (z0 + z1) / 2, w, h, y=d - .056, glow=.28, name='card sharp')


def champions(K, u, y, cols=5, rows=3, d=0., seed=0):
    """wall of snapshots on two strings: the winners, one of them a dog; u, y = its middle"""
    r, g, x, z = R(), G('strings'), X(u), Z(y, d)
    for j in range(rows):
        zz = z + (rows - 1) * .20 - j * .40
        g.wire((x - cols * .15 - .15, d - .02, zz + .19), (x + cols * .15 + .15, d - .02, zz + .19), .04, .005)
        for i in range(cols):
            card(_polaroid(seed + i + j * cols), x + (i - (cols - 1) / 2) * .30, zz - .035 * (1 - ((i - (cols - 1) / 2) / (cols / 2)) ** 2) - .01, .25, .295, y=d - .03 - .003 * (i % 2), glow=.34, rot=r.uniform(-.10, .10), name='card sharp')
    g.build()


def fan(K, u, y, r=.36, d=0., name=None, glow='#ffb060', steam=True, speed=9., power=30):
    """extractor fan that turns in front of a warm light, grease running down the wall under it; u, y = its middle, r in metres"""
    g, x, z, m = G('fan'), X(u), Z(y, d), galv()
    k = r * 1.18
    g.box(x - k, x + k, d - .16, d, z + k, z + k + .05, m)
    for a, b, c, e in ((x - k, x - k + .05, z - k, z + k), (x + k - .05, x + k, z - k, z + k), (x - k, x + k, z - k, z - k + .05), (x - k, x + k, z + k - .05, z + k)):
        g.box(a, b, d - .16, d, c, e, m)
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.poly([(x + sx * k, d - .13, z + sz * k), (x + sx * k, d - .13, z), (x + sx * r * .96, d - .13, z), (x + sx * r * .7, d - .13, z + sz * r * .7), (x, d - .13, z + sz * r * .96), (x, d - .13, z + sz * k)][::sx * sz], m)
    g.lathe([(r, 0), (0, 0)], x, d - .01, z, roomwall('#a86a3a', glow, 2.6, z - r, z + r), 28, 'y')
    g.ring(x, 0, z, r * .94, r * 1.02, d - .15, d - .10, m, 28)
    g.build()
    with grab() as o:
        q = G('blades')
        for i in range(5):
            a = i * 2 * math.pi / 5
            p = [(.14, -.5), (.16, .5), (.90, .34), (.94, -.10), (.80, -.42)]
            q.poly([(x + r * e * math.cos(a + f * .62), d - .06 - .02 * f, z + r * e * math.sin(a + f * .62)) for e, f in p][::-1], paint('#4a5060', .4, .5, .7))
        q.lathe([(r * .20, 0), (r * .18, -.05), (0, -.06)], x, d - .06, z, steel(), 14, 'y')
        q.build()
    K.sprite(name or _name('fan', u), 'spin', u, y - .3, o, speed=speed)
    f = G('grille')
    for q in (.36, .68):
        f.ring(x, 0, z, r * q - .006, r * q + .006, d - .19, d - .18, m, 24)
    for i in range(4):
        a = i * math.pi / 4 + .39
        f.tube([(x - r * math.cos(a), d - .185, z - r * math.sin(a)), (x + r * math.cos(a), d - .185, z + r * math.sin(a))], .007, m, 4)
    f.build()
    card(art2d.stain(1, 'drip'), x, z - k - .38, k * 1.8, .8, y=d - .006, name='card noink')
    if steam:
        K.add_ambient('steam', u, y - 6, rate=.8)
    if power:
        light('POINT', (x, d - .42, z), power, glow, .16)


def backdoor(K, u, sign='BIG MO', c='#4a6a6a', d=0., w=1.05, h=2.08, lamp='#ffb860', power=70, steam=True, note='STAFF ONLY|YOU ARE NOT STAFF', mark=None):
    """steel back door that hangs on any wall: caged lamp, a pipe that steams, step, mat, hand-lettered sign. mark = letters painted over the door instead of the tin sign"""
    g, x, E, r = G('backdoor'), X(u), paint(c, .5, .6, .8), R()
    g.box(x - w / 2 - .09, x + w / 2 + .09, d - .07, d, 0, h + .09, iron())
    g.box(x - w / 2, x + w / 2, d - .10, d - .02, .03, h, E)
    for a, b in ((.22, .92), (1.06, h - .12)):
        g.box(x - w * .40, x + w * .40, d - .115, d - .10, a, b, E)
    g.box(x - w * .40, x + w * .40, d - .125, d - .10, .06, .20, steel())
    g.box(x - .15, x + .15, d - .13, d - .11, h - .62, h - .30, flat('#ffc878', .3))                      # wired pane
    g.box(x - .13, x + .13, d - .135, d - .128, h - .60, h - .32, emit(lamp, 3, 1.5))
    for q in (-.06, 0, .06):
        g.box(x + q - .004, x + q + .004, d - .14, d - .134, h - .60, h - .32, iron())
    g.tube([(x + w * .36, d - .10, .98), (x + w * .36, d - .17, .98), (x + w * .36, d - .17, 1.14)], .016, steel(), 6)
    for q in (.3, 1.7):
        g.tube([(x - w / 2 - .01, d - .11, q - .07), (x - w / 2 - .01, d - .11, q + .07)], .022, steel(), 6)
    g.box(x - w * .62, x + w * .62, d - .34, d, 0, .07, concrete('#8a8494'))
    g.box(x - w * .42, x + w * .42, d - .31, d - .06, .07, .085, carpet('#6a5a3a', rough=.95))
    # lamp in a cage
    lz = h + (.76 if sign and not mark else .52)
    g.box(x - .07, x + .07, d - .05, d, lz - .06, lz + .10, iron())
    g.tube([(x, d - .04, lz + .06), (x, d - .20, lz + .10), (x, d - .24, lz)], .016, iron(), 6)
    g.lathe([(.16, 0), (.05, .09), (0, .10)], x, d - .24, lz - .06, paint('#2f5a4c', .4, .3, .4), 16)
    g.ball(x, d - .24, lz - .10, .055, emit(lamp, 26, 3.2), 10)
    for k in range(5):
        a = k * 1.257
        g.tube([(x + .075 * math.cos(a), d - .24 + .075 * math.sin(a), lz - .05), (x + .07 * math.cos(a), d - .24 + .07 * math.sin(a), lz - .17), (x, d - .24, lz - .20)], .005, iron(), 3)
    light('POINT', (x, d - .34, lz - .16), power, lamp, .07)
    K.glow(u, SY(lz - .1, d - .2), 40, lamp, .22)
    # pipe that steams
    px, P = x + w * .5 + .34, copper()
    g.tube([(px, d - .10, .0), (px, d - .10, 1.55), (px + .10, d - .10, 1.66), (px + .10, d - .26, 1.70)], .05, P, 9)
    for z in (.45, 1.25):
        g.tube([(px, d - .10, z - .03), (px, d - .10, z + .03)], .068, P, 9)
        g.box(px - .09, px + .09, d - .05, d, z - .02, z + .02, iron())
    g.ring(px, 0, .86, .055, .075, d - .22, d - .20, paint('#c8302e', .4, .3, .4), 14)
    g.tube([(px, d - .10, .86), (px, d - .21, .86)], .014, iron(), 5)
    if steam:
        K.add_ambient('steam', U(px + .10), SY(1.74, d - .26), rate=1.2)
    g.build()
    if note:
        _tag(note, u - .5, SY(1.18, d - .12), .60, .30, d - .118, '#f0e6d0', '#a81e2a', rot=r.uniform(-.04, .04), glow=.25)
    if mark:
        card(art2d.graffiti(mark, 'roller', ('#e8dcc8', '#e8dcc8', '#1c1420')), x, h + .98, 1.7, .5, y=d - .012, glow=.2, name='card sharp')
    elif sign:
        _tag(sign, u, SY(h + .32, d - .06), min(1.5, .2 * len(sign) + .3), .30, d - .06, '#ffd83a', '#28203a', _ALF, 0, .5)


def kitchenyard(K, u, y=218, n=5, flip=False, cat=True):
    """what stands behind a restaurant: crates of cabbages and bottles, oil tins, flour sacks, a bin that is too full, a cat that waits. About 80 units wide"""
    g, r, sx = G('yard'), R(), -1 if flip else 1
    d = D(y)
    at = lambda q: u + sx * q
    st.crates(g, at(-26), y, 2, ('#4a8a5a', '#c84a3a'), 0., 'bottles')
    x = X(at(-6))
    for i in range(6):                                        # slatted crate with cabbages
        g.box(x - .30, x + .30, d + (.0 if i % 2 else .36), d + (.02 if i % 2 else .38), .02 + (i // 2) * .13, .11 + (i // 2) * .13, wood('#b08a5a'))
    for q in (-.29, .27):
        g.box(x + q, x + q + .03, d, d + .38, 0, .40, wood('#9a7448'))
    for i in range(7):
        g.ball(x - .20 + (i % 4) * .135, d + .10 + (i // 4) * .16, .40 + .04 * (i // 4), .095, leaf('#8ac06a', '#b8d88a'), 9)
    for i, (q, h) in enumerate(((11, .36), (17.5, .36), (14, .36))):          # square oil tins
        z = 0 if i < 2 else .36
        tx = X(at(q))
        g.box(tx - .105, tx + .105, d + .02, d + .22, z, z + h, paint(('#d8b040', '#c8b8a8', '#d8b040')[i], .35, .4, .6))
        g.box(tx - .07, tx + .07, d + .012, d + .02, z + .10, z + .26, flat(('#c8302e', '#2a6a4a', '#c8302e')[i], .5))
        g.lathe([(.025, h), (.025, h + .03), (0, h + .03)], tx + .05, d + .08, z, iron(), 8)
    for i, q in enumerate((26, 30.5)):                       # flour sacks
        sx_, z = X(at(q)), .0
        g.sheet(lambda a, b, sx_=sx_, i=i: (sx_ + math.cos(a * 6.283) * .17 * (1 - .35 * b ** 4) * (1 + .1 * math.sin(b * 5)), d + .18 + i * .14 + math.sin(a * 6.283) * .13 * (1 - .5 * b ** 4), b * (.52 + i * .1)), 14, 7, cloth('#d8ccb0', rough=.95))
    g.build()
    bx = X(at(-44))
    b = G('bin')                                              # the bin
    b.lathe([(.24, 0), (.29, .74), (.31, .76), (.28, .76), (0, .70)], bx, d + .28, 0, galv(), 20)
    for k in range(4):
        b.lathe([(.252 + k * .012, .14 + k * .16), (.262 + k * .012, .16 + k * .16), (.254 + k * .012, .18 + k * .16)], bx, d + .28, 0, galv(), 20)
    b.lathe([(.31, 0), (.30, .03), (.10, .10), (0, .10)], bx + .20, d + .10, .80, galv(), 18)
    for k in range(6):
        b.ball(bx + r.uniform(-.16, .16), d + .26 + r.uniform(-.1, .1), .78 + r.uniform(0, .10), r.uniform(.07, .12), flat(r.choice(('#1c1a26', '#2a2634', '#e0d8c8', '#6a8a4a')), .4), 8)
    b.build()
    if cat:
        c = G('cat')
        st.cat(c, at(-7), d + .16, .47, '#1a1622', flip=flip)
        c.build()
    st.splat(K, at(6), 226, 30, 8, '#3a3040', 2, 0.)


def wires(K, u0, u1, y, n=4, d=-.3, shoes=True, spread=16, sag=.5, seed=None):
    """bundle of sagging cables across an alley, a pair of shoes on one of them that swings"""
    g, r = G('wires'), R()
    for i in range(n):
        dd = d - .12 * i
        g.wire((X(u0), dd, Z(y + r.uniform(-.5, .5) * spread, dd)), (X(u1), dd, Z(y + r.uniform(-.5, .5) * spread, dd)), sag * r.uniform(.6, 1.5), r.uniform(.009, .018))
    g.build()
    if shoes:
        u = u0 + (u1 - u0) * r.uniform(.35, .65)
        z = Z(y, d) - sag * .9
        with grab() as o:
            q, x = G('shoes'), X(u)
            for s in (-1, 1):
                a = x + s * .07
                q.tube([(x, d, z), (a, d, z - .30 - .04 * s)], .006, flat('#e8e0d8'), 4)
                zz = z - .30 - .04 * s
                q.slab([(a - .06, zz - .16), (a + .10, zz - .16), (a + .10, zz - .11), (a + .02, zz - .06), (a - .01, zz), (a - .06, zz)], d - .05, d + .03, paint('#e8e4e0', .5, .5, .4))
                q.box(a - .065, a + .105, d - .055, d + .035, zz - .18, zz - .155, flat('#c8303a', .6))
            q.build()
        K.sprite(_name('shoes', u), 'sway', u, SY(z, d), o, amp=5, speed=1.1)


def stringlights(K, u0, u1, y0, y1=None, sag=.45, step=.34, colors=('#ffd890',), d=-.3, r=.040, name=None, twinkle=True, power=0):
    """string of bulbs from (u0, y0) to (u1, y1); every fourth lamp winks. colors = one or several"""
    y1 = y0 if y1 is None else y1
    a, b = Vector((X(u0), d, Z(y0, d))), Vector((X(u1), d, Z(y1, d)))
    at = lambda t: a.lerp(b, t) - Vector((0, 0, 4 * sag * t * (1 - t)))
    g = G('string')
    g.tube([tuple(at(i / 20)) for i in range(21)], .010, rubber(), 4)
    n = max(3, int((b - a).length / step))
    P = [(at((i + .5) / n), colors[i % len(colors)]) for i in range(n)]

    def bulbs_(q, sel):
        for p, c in sel:
            q.lathe([(.018, .075), (.018, .03), (0, .03)], *p[:], rubber(), 6)
            q.lathe([(0, -r * 1.5), (r * .8, -r), (r, -r * .2), (r * .5, .04), (0, .045)], *p[:], emit(c, 12, 2.6), 9)
    odd = P[2::4] if twinkle else []
    bulbs_(g, [p for i, p in enumerate(P) if not twinkle or i % 4 != 2])
    g.build()
    if odd:
        with grab() as o:
            q = G('bulbs')
            bulbs_(q, odd)
            q.build()
        K.flicker(name or _name('string', u0), geo.bounds(o, 3), o, 'blink', period=2.6 + (u0 % 7) * .2, duty=.75)
    m = at(.5)
    if power:
        light('POINT', (m.x, m.y - .1, m.z - .3), power, colors[0], (b - a).length * .22)
    K.glow((u0 + u1) / 2, SY(m.z, d), abs(u1 - u0) * .40, colors[0], .10)


def hoop(K, u, y=140, d=0., name=None, ball=True):
    """basketball hoop on a wall, u, y = the ring; the net swings, and a ball has been stuck behind it for years"""
    g, x, z, W_ = G('hoop'), X(u), Z(y, d - .45), paint('#d8d0c4', .6, .7, .9, under='#6a4a38')
    g.box(x - .55, x + .55, d - .16, d - .11, z - .08, z + .72, W_)
    for a, b, c, e in ((x - .55, x + .55, z - .08, z - .03), (x - .55, x + .55, z + .67, z + .72), (x - .55, x - .50, z - .08, z + .72), (x + .50, x + .55, z - .08, z + .72), (x - .20, x + .20, z + .06, z + .09), (x - .20, x + .20, z + .34, z + .37), (x - .20, x - .17, z + .06, z + .37), (x + .17, x + .20, z + .06, z + .37)):
        g.box(a, b, d - .172, d - .16, c, e, paint('#c8402e', .5, .6, .7))
    for s in (-1, 1):
        g.tube([(x + s * .3, d, z + .5), (x + s * .3, d - .12, z + .5)], .03, iron(), 6)
    p = [(x + .23 * math.cos(a), d - .42 + .23 * math.sin(a), z) for a in (k * math.pi / 12 for k in range(25))]
    g.tube(p, .015, paint('#e8602a', .4, .4, .5), 6)
    g.tube([(x, d - .16, z), (x, d - .20, z)], .03, paint('#e8602a', .4, .4, .5), 6)
    if ball:
        m = flat('#d8702a', .7)
        g.ball(x + .34, d - .29, z + .12, .13, m, 16)
        for a in (0, 1.57):
            g.tube([(x + .34 + .132 * math.cos(t) * math.cos(a), d - .29 + .132 * math.cos(t) * math.sin(a), z + .12 + .132 * math.sin(t)) for t in (k * math.pi / 8 for k in range(17))], .004, flat('#3a1c10'), 3)
    g.build()
    with grab() as o:
        q = G('net')
        for k in range(12):
            for s in (-1, 1):
                pts = []
                for j in range(6):
                    a, rr = k * math.pi / 6 + s * j * math.pi / 12, .225 - .018 * j - (.03 if j > 2 else 0)
                    pts.append((x + rr * math.cos(a), d - .42 + rr * math.sin(a), z - .085 * j))
                q.tube(pts, .006, flat('#f0ece4', .9), 3, False)
        q.build()
    K.sprite(name or _name('net', u), 'sway', u, SY(z, d - .42), o, amp=2.6, speed=.7)


def escapeblock(K, u0, u1, top, free=166, wall=None, washing=True, stairs=True, lit=.62, light_=60, smoker=True):
    """block with a fire escape in front of lit windows, 180 units or wider. Everything hangs above screen line `free`, so the wall below stays clear for a mural.
    Washing swings on a line, somebody smokes on the landing"""
    f, r = _front(u0, u1, top, wall or _wall(int(u0) // 50 + 1)), R()
    g, w = f.g, u1 - u0
    ys = [y for y in range(int(free) - 6, int(top) + 40, -56)]        # landings
    a, b = u0 + w * .22, u1 - w * .22
    n = max(3, round(w / 48))
    us = [u0 + w * (i + .5) / n for i in range(n)]
    k, m = 0, len(us) * len(ys)
    on = set(r.sample(range(m), max(2, round(m * lit))))
    fills = ['person', 'curtain', 'plant', 'tv', 'blind', 'cat', 'fan', 'nets', 'lamp', 'curtain']
    r.shuffle(fills)
    for y in ys:
        for u in us:
            f.win(u, y - 37, 18, 29, 'sash', fills[k % 10], k in on, ('#ffb45c', '#ff9ac8', '#ffc880', '#9ad8ff')[k % 4], head='stone', power=0)
            k += 1
    if stairs and ys:
        f.escape(a, b, ys[::-1] if ys[0] > ys[-1] else ys)
        for i, y in enumerate(ys):                            # one lamp behind each landing throws the pattern of the irons
            light('POINT', (X(a + (b - a) * (.3 if i % 2 else .7)), -.16, f.z(y) + 1.5), light_, ('#ffb060', '#ff7ac0')[i % 2], .06)
    if smoker and ys:
        y = ys[0]
        q = a + (b - a) * .62
        living(_name('smoker', u0), 'townd', X(q), -.42, f.z(y) + .02, 'idle', 6, 3, glow=.4, dress=4, flip=True)
    f.done()
    if washing and len(ys) > 0:
        z = f.z(ys[0]) + 1.62
        washline(K, u0 + 6, a + 4, SY(z, -.4), 4, -.42, posts=False)
    return f


def washline(K, u0, u1, y, n=5, d=-.42, posts=True, name=None, kinds=('shirt', 'sheet', 'sock', 'trousers', 'towel', 'dress')):
    """washing on a line; every piece swings by itself (each is one moving part, so keep n small). posts = with two poles down to z = 0"""
    g, a, b, z, r = G('line'), X(u0), X(u1), Z(y, d), R()
    sag = (b - a) * .035
    g.wire((a, d, z), (b, d, z), sag, .008)
    if posts:
        for x in (a, b):
            g.tube([(x, d, 0), (x, d, z + .06)], .035, wood('#7a5a42'), 7)
            g.box(x - .22, x + .22, d - .02, d + .02, z - .02, z + .03, wood('#7a5a42'))
    g.build()
    cols = ('#f0e8e0', '#ff7ab0', '#5ac8e8', '#ffd05a', '#9a7ae8', '#f0f0ff', '#e85a5a')
    for i in range(n):
        t = (i + .5) / n
        x, zz = a + (b - a) * t, z - 4 * sag * t * (1 - t)
        with grab() as o:
            q = G('washing')
            garment(q, x, d, zz, kinds[(i * 5 + int(u0)) % len(kinds)], r.choice(cols))
            q.build()
        K.sprite(f'{name or _name("wash", u0)}_{i}', 'sway', U(x), SY(zz, d), o, amp=r.uniform(2.5, 4.5), speed=r.uniform(.7, 1.2))


def alleymouth(K, u0, u1, top, label="BIG MO'S", sub='ALLEY', c=MAGENTA, y=66, deep=11., wall=None, name=None, power=80, who='townb', c2=CYAN):
    """gap between two houses: wet ground that runs back to a glowing street, bins, washing, strings of bulbs, somebody leaning in the dark, a neon sign on an iron beam across the mouth.
    Nothing is built left and right of it; put fronts there"""
    a, b, r, g = X(u0), X(u1), R(), G('alley')
    B = wall or _wall(2)
    g.quadz(a, b, 0., deep, -.012, wettar('#2e2a40', .28, .5))
    for i in range(int(deep / 1.4)):                          # gutter down the middle
        g.box((a + b) / 2 - .12, (a + b) / 2 + .12, .3 + i * 1.4, 1.6 + i * 1.4, -.010, -.004, stone('#5a5268', rough=.3))
    s = Sh('alley end ' + c)                                  # the street at the far end
    z = s.xyz(s.pos())[2]
    nd = s.n('ShaderNodeEmission', {'Color': s.mix(s.smooth(z, .0, 4.6), lin(hexmix(c, '#ffb060', .5)), lin('#2a1c58')), 'Strength': s.mixf(s.smooth(z, .0, 6.), 1.15, .35)})
    s.t.links.new(nd.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    h = G('alley end noink')
    h.quad(a, b, -.1, 16, deep + 3.5, s.m)
    h.build()
    for sd, x in ((1, a), (-1, b)):                           # side walls: only their fronts show, so things stick out of them
        for k in range(3):
            q0 = sd * (.10 + .16 * k)
            p0, p1 = sorted((x, x + q0))
            yy = deep * (k + 1) / 3.2
            g.box(p0, p1, yy, yy + .5, 0, Z(top, 0) + 2 - k * 1.2, B)
        for k in range(3):                                    # pipes and window sills
            yy = 1.2 + k * 2.6
            g.tube([(x + sd * .12, yy, 0), (x + sd * .12, yy, 9)], .05, iron(), 6)
            zz = 1.9 + 1.3 * (k % 2)
            p0, p1 = sorted((x, x + sd * .55))
            g.box(p0, p1, yy + .9, yy + 1.5, zz, zz + .06, iron())            # small landings with a lit sill
            g.box(*sorted((x, x + sd * .06)), yy + .3, yy + .8, zz + .4, zz + 1.4, emit(('#ffb45c', '#ff9ac8', '#9ad8ff')[(k + (sd > 0)) % 3], 4, 2.))
    for k, (yy, q) in enumerate(((3.2, .3), (6.0, .62), (8.6, .44))):         # bins and boxes further back
        x = a + (b - a) * q
        if k % 2:
            g.lathe([(.26, 0), (.31, .78), (.33, .80), (0, .84)], x, yy, 0, galv(), 16)
        else:
            g.box(x - .55, x + .55, yy, yy + .7, 0, .95, paint('#2f5a4c', .5, .6, .8))
            g.box(x - .58, x + .58, yy - .04, yy + .74, .95, 1.02, paint('#27493e', .5, .6, .8))
            for i in range(4):
                g.ball(x - .3 + i * .2, yy + .3, 1.06, .15, flat(('#1c1a26', '#2a2634')[i % 2], .35), 8)
    g.build()
    if who:
        person(who, b - .62, 1.5, 0., 'idle', 2, True, .12, '#4a3a68', dress=6)
        K.add_ambient('smoke', U(b - .86), SY(1.42, 1.5), rate=.25)
    for k, (yy, zz) in enumerate(((2.2, 3.3), (5.2, 3.0))):
        stringlights(K, u0 + 2, u1 - 2, SY(zz, yy), SY(zz + .2, yy), .30, .30, (('#ffd890',), (c, c2, '#ffd890'))[k], yy, .038, twinkle=k == 0)
    K.add_ambient('steam', U(a + (b - a) * .32), SY(.3, 4.2), rate=.8)
    light('AREA', ((a + b) / 2, deep + 2.6, 2.4), 260, hexmix(c, '#ffb060', .4), (b - a) * .9, (math.radians(-80), 0, 0), 3.)
    light('POINT', ((a + b) / 2, 2.4, 2.9), power * .6, '#ffc890', .5)
    # sign on a beam across the mouth
    g2, z = G('sign'), Z(y, -.1)
    for q in (.40, .52):
        g2.tube([(a - .1, -.02, z + q), (b + .1, -.02, z + q)], .03, iron(), 6)
    for k in range(int((b - a) / .4)):
        g2.tube([(a + k * .4, -.02, z + .40), (a + k * .4 + .2, -.02, z + .52), (a + k * .4 + .4, -.02, z + .40)], .010, iron(), 4)
    g2.build()
    word(K, label, (u0 + u1) / 2, y, .46, c, _RIG, d=0., out=.10, width=(b - a) * .78, power=power, face='#4a1040')
    script(K, sub, (u0 + u1) / 2, y + 17, .36, c2, _YEL, power=0, buzz=None, glow=0., out=.10)
    lines(K, u0 + 1, u1 - 1, (y - 12.5,), YELLOW, 0., .06, power=0)


# ================================================================================================= on the roofs
# The deck is flat at z = 0. The back parapet stands on the wall line (foot y 214, coping at y 199), the near one at y 344. Behind the back parapet
# is air: big signs, the gap and the next roof stand there (d > .4) and reach down out of sight. Things on the deck keep their front foot at d >= -.57 (y 219).
ROOF = 199


def _ladder(g, x, d0, z0, d1, z1, w=.36, m=None, r=.018):
    m, n = m or steel(), max(2, int(math.hypot(d1 - d0, z1 - z0) / .30))
    for q in (-w / 2, w / 2):
        g.tube([(x + q, d0, z0), (x + q, d1, z1)], r, m, 6)
    for i in range(1, n):
        e = (d0 + (d1 - d0) * i / n, z0 + (z1 - z0) * i / n)
        g.tube([(x - w / 2, *e), (x + w / 2, *e)], r * .7, m, 5)


def _copings(g, x0, x1, y0, y1, z0, z1, c, r, lo=.85, hi=1.25):
    """a row of coping stones, no two quite alike"""
    x, ms = x0, [stone(shade(c, q), rough=.66, speck=.4, grime=.7) for q in (-.12, 0., .07)]
    while x < x1 - .02:
        w = r.uniform(lo, hi)
        w = x1 - x if x1 - x - w < .4 else w
        g.box(x + .006, x + w - .006, y0 + r.uniform(-.008, .008), y1, z0, z1 + r.uniform(-.008, .006), ms[r.randrange(3)])
        x += w


def _sand(g, x, y, z, n=3, c='#9a8468'):
    """sandbags in a heap"""
    m = cloth(c)
    for k in range(n):
        g.ball(x + (-.20, .20, 0.)[k % 3], y + .01 * k, z + .09 + .15 * (k // 2), .22, m, 10, rz=.10, ry=.15)


def parapet(K, u0, u1, y=ROOF, wall=None, cuts=(), d=0., cope='#a294b2'):
    """back parapet of a roof: brick, tar upstand with lead flashing, coping stones, scuppers with their stains, moss. y = screen line of its top,
    cuts = [(x0, x1)] openings for the head of a ladder. Returns its height in metres"""
    g, r, h, a = G('parapet'), R(), Z(y, d), X(u0)
    B, L = wall or _wall(3), metal('#7a7888', .45, .1, .6)
    for c0, c1 in sorted((X(p), X(q)) for p, q in cuts) + [(X(u1), None)]:
        if c0 - a > .1:
            g.box(a, c0, d, d + .28, -.6, h - .07, B)
            g.box(a, c0, d - .016, d, 0, .15, tar('#2c2838'))
            g.box(a, c0, d - .026, d, .146, .176, L)
            _copings(g, a, c0, d - .06, d + .34, h - .07, h, cope, r)
            x = a + r.uniform(1.5, 3.5)
            while x < c0 - .5:
                g.box(x - .13, x + .13, d - .030, d - .004, .015, .14, L)
                g.box(x - .10, x + .10, d - .036, d - .026, .03, .12, flat('#0d0a16'))
                g.leaves(x + .22, d - .05, 0, .10, .10, leaf('#3f6a4a', '#5a8a58'), 9, .05)
                x += r.uniform(4.5, 7.)
        a = c1
    g.build()
    return h


def rooftop(K, u0=None, u1=None, y=ROOF, wall=None, cuts=(), pools=.40, near=True, puddles=None, patches=None, c='#413b56'):
    """the whole deck between two x: wet tar with seams, repairs and standing water that mirrors sky and signs, the back parapet (see parapet), the near parapet at y 344 (near=False leaves it out).
    puddles = [(x, y, width, height)] on screen, None = some by itself"""
    e, r, g = st.ends(K), R(), G('deck')
    a, b = e[0] if u0 is None else u0, e[1] if u1 is None else u1
    g.quadz(X(a), X(b), -16.7, .2, 0, wettar(c, .36, pools))
    g.build()
    n = max(1, round((b - a) / 170))
    for i in range(n if patches is None else patches):
        st.patch(K, a + (b - a) * (i + r.uniform(.2, .8)) / n, r.uniform(240, 326), r.uniform(26, 44), r.uniform(7, 10), shade(c, -.07), 0.)
    if puddles is None:
        puddles = [(a + (b - a) * (i + r.uniform(.25, .75)) / n, (246, 292, 268, 322)[i % 4] + r.uniform(-6, 6), r.uniform(38, 74), r.uniform(6, 11)) for i in range(n)]
    for u, yy, w, h in puddles:
        st.puddle(K, u, yy, w, h, 0., .20, '#241f3c')
    K.puddle(a, 224, b - a, 118, .10)
    parapet(K, a, b, y, wall, cuts)
    st.litter(K, max(a, 0), min(b, K.W), int((b - a) / 34), ('wall',), 0., False)
    if near:
        g, d = G('near parapet'), D(344, .45)
        g.box(X(a), X(b), d - .30, d - .05, -5, .37, _wall(1))
        _copings(g, X(a), X(b), d - .36, d, .37, .45, '#8a7ea0', r, 1.1, 1.7)
        g.build()


def firehead(K, u, y=ROOF, label=None, side=1, c=ORANGE, power=70, yellow='#e8b030'):
    """head of a fire escape: two rails that come up the outside, curl over the coping and end on the deck, a chequer-plate step, street light from below.
    label = tin plate beside it, lines parted by | (side = 1 right of it, -1 left). Cut the parapet there: cuts=((u - 10, u + 10),)"""
    g, x, h, w = G('fire escape head'), X(u), Z(y), .31
    P, I = paint(yellow, .4, .55, .5, under='#4a3a40'), iron()
    for q in (-w, w):
        arc = [(x + q, .20 + .42 * math.cos(t), h + .72 + .42 * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))]
        g.tube([(x + q, .62, -4)] + arc + [(x + q, -.24, .0)], .030, P, 9)
        g.lathe([(.07, 0), (.07, .02), (0, .02)], x + q, -.24, .002, I, 10)
    for k in range(7):
        g.tube([(x - w, .62, h + .6 - k * .3), (x + w, .62, h + .6 - k * .3)], .018, P, 6)
    g.box(x - w + .04, x + w - .04, -.20, .60, h * .52, h * .52 + .035, galv())           # step plate through the cut
    g.box(x - w + .04, x + w - .04, -.215, -.20, h * .52 - .07, h * .52 + .035, P)
    for k in range(5):
        g.box(x - w + .06 + k * .115, x - w + .11 + k * .115, -.222, -.216, h * .52 - .066, h * .52 + .031, flat('#1c1826', .6))
    g.build()
    light('AREA', (x, .55, -.9), power, c, .9, (math.radians(196), 0, 0), .5)
    light('POINT', (x, -.05, h * .52 + .30), power * .16, c, .2)
    K.glow(u, y - 4, 34, c, .16)
    if label:
        g, px = G('plate post'), x + side * (w + .62)
        g.tube([(px, -.10, 0), (px, -.10, 1.78)], .024, steel(), 7)
        g.build()
        _tag(label, U(px), SY(1.52, -.135), 1.02, .46, -.135, '#2a5a9a', '#f4ecd8', glow=.4)
        g = G('arrow')
        g.slab([(px, 1.05), (px + .12, 1.18), (px + .045, 1.18), (px + .045, 1.27), (px - .045, 1.27), (px - .045, 1.18), (px - .12, 1.18)], -.14, -.125, emit('#ffd84a', 4, 1.8))
        g.build()


@_art
def _canyon(i=0, w=480, h=460, seed=4):
    """the street seen from nine floors up, traffic in step i of 6"""
    import random
    r, p, cz, F = random.Random(seed), math.radians(34), 62., 330.
    cp, sp = math.cos(p), math.sin(p)

    def P(x, y, z=0.):
        e = y * cp + (cz - z) * sp
        return w / 2 + x / e * F, h * .50 - (y * sp + (z - cz) * cp) / e * F
    im, L = _grad(w, h, '#8a3f86', '#5a2c74', '#2e1e54', '#221a48'), Image.new('RGB', (w, h), 0)
    d, q = ImageDraw.Draw(im), ImageDraw.Draw(L)

    def both(pts, c, dim=1.):
        d.polygon(pts, fill=c)
        q.polygon(pts, fill=tuple(int(int(c[j:j + 2], 16) * dim) for j in (1, 3, 5)))
    quad = lambda x0, x1, y0, y1, z=0.: [P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)]
    d.polygon(quad(-60, 60, 8, 900), fill='#33225a')
    both(quad(-13, 13, 8, 900), '#84406a', .30)
    d.polygon(quad(-8, 8, 8, 900), fill='#3c2a56')
    both(quad(-60, 60, 96, 110), '#8a4a70', .4)                 # the cross street
    for k in range(7):
        d.polygon(quad(-7 + k * 2.1, -5.9 + k * 2.1, 88, 94), fill='#d8c8d8')
    for k in range(60):
        d.polygon(quad(-.12, .12, 14 + k * 7, 17 + k * 7), fill='#d8b070')
    for lane, gap, c in ((3.4, 17., '#ff3a4a'), (-3.4, 14., '#fff0c8')):
        for k in range(26):
            y = 14 + k * gap + (i if lane > 0 else -i) * gap / 6 + (gap if lane < 0 else 0)
            if (k * 7 + (lane > 0)) % 5 == 0:
                continue
            both(quad(lane - .9, lane + .9, y - (7 if lane < 0 else 2.5), y), '#8a6a6a' if lane < 0 else '#7a2a4a', .5)
            d.polygon(quad(lane - .95, lane + .95, y, y + 4.2, 1.2), fill=('#2a2440', '#e8b83a', '#4a3a6a')[(k + (lane < 0)) % 3])
            for s in (-.62, .62):
                a, b = P(lane + s, y, .7)
                R_ = max(1.3, .42 / (y * cp + 34) * F)
                for t in (d, q):
                    t.ellipse((a - R_, b - R_ * .8, a + R_, b + R_ * .8), fill=c)
    for s in (-1, 1):                                          # houses, far ones first
        y, bl = -6., []
        while y < 520:
            ln = r.uniform(15, 27)
            if y < 96 < y + ln or y < 110 < y + ln or 96 <= y < 110:
                y = 110.2 if y > 90 else 95.8 - ln if 95.8 - ln > y else 110.2
                continue
            bl.append((y, y + ln, r.uniform(16, 43)))
            y += ln
        for y0, y1, H in bl[::-1]:
            c = r.choice(('#2e2460', '#3a2654', '#28215a', '#402850'))
            d.polygon([P(s * 12, y0), P(s * 12, y1), P(s * 12, y1, H), P(s * 12, y0, H)], fill=shade(c, .10))
            both([P(s * 12, y0 + .6), P(s * 12, y1 - .6), P(s * 12, y1 - .6, 3.6), P(s * 12, y0 + .6, 3.6)], r.choice(('#ffb060', '#ff5fb0', '#4ad8ff', '#ffd070', '#ff8a5a')), .8)
            z = 6.
            while z < H - 3:
                yy = y0 + 1.4
                while yy < y1 - 2:
                    if r.random() < .42:
                        d.polygon([P(s * 12, yy, z), P(s * 12, yy + 1.5, z), P(s * 12, yy + 1.5, z + 2.1), P(s * 12, yy, z + 2.1)], fill=r.choice(('#ffc070', '#ffd9a0', '#ff9ac0', '#9ad8f0')))
                    yy += 3.
                z += 4.
            if r.random() < .7:                                # neon blades
                yy, z = r.uniform(y0 + 2, y1 - 2), r.uniform(5, 9)
                both([P(s * 12, yy, z), P(s * 9.8, yy, z), P(s * 9.8, yy, z + 8), P(s * 12, yy, z + 8)], r.choice((MAGENTA, CYAN, YELLOW, GREEN, ORANGE)))
            for xa, xb, H_ in ((31, 72, min(50, H * r.uniform(.55, 1.3))), (12, 31, H)):       # the house behind, then the one on the street
                e = shade(c, r.uniform(-.40, -.22))
                d.polygon([P(s * xa, y0), P(s * xb, y0), P(s * xb, y0, H_), P(s * xa, y0, H_)], fill=e)
                for k in range(int((min(xb, 56) - xa - 2) / 3)):
                    for z in range(2, int(H_ - 3), 4):
                        if r.random() < .34:
                            x = xa + 1.2 + 3 * k
                            d.polygon([P(s * x, y0, z), P(s * (x + 1.4), y0, z), P(s * (x + 1.4), y0, z + 2.1), P(s * x, y0, z + 2.1)], fill=r.choice(('#ffc070', '#c890d0', '#ffd9a0', '#8ab8e0')))
                d.polygon([P(s * xa, y0, H_), P(s * xb, y0, H_), P(s * xb, y1, H_), P(s * xa, y1, H_)], fill=shade(e, .07))
                d.line([P(s * xa, y1, H_), P(s * xa, y0, H_), P(s * xb, y0, H_)], fill='#6a4a92', width=2)
            if r.random() < .5:
                x, y2 = r.uniform(16, 24), (y0 + y1) / 2
                d.polygon([P(s * x, y2, H), P(s * (x + 3), y2, H), P(s * (x + 3), y2, H + 4), P(s * (x + 1.5), y2, H + 5.6), P(s * x, y2, H + 4)], fill='#2a1c46')
    for rad, k in ((3, .55), (12, .70), (36, .42)):
        im = ImageChops.add(im.convert('RGB'), L.filter(ImageFilter.GaussianBlur(rad)).point(lambda v: int(v * k)))
    im = im.convert('RGBA')                                    # it melts into the skyline at the top and the sides
    m = Image.new('L', (w, h), 255)
    m.putdata([min(255, max(0, int((y - 14) * 1.5)), max(0, int((min(x, w - 1 - x) - 1) * 2.7))) for y in range(h) for x in range(w)])
    im.putalpha(m)
    return im


def roofgap(K, u0, u1, y0=112, y1=208, d=1.5, sign='GAP: 9 FEET|DROP: 9 FLOORS', name=None, steam=True, power=60):
    """gap to the next block, behind the parapet: the neon street nine floors down with its traffic moving, light and steam that rise out of it.
    Put nextroof() or something tall on both sides of it. sign = board on the parapet, lines parted by |"""
    a, b, z0, z1 = X(u0), X(u1), Z(y1, d), Z(y0, d)
    put = lambda i: card(_canyon(i), (a + b) / 2, (z0 + z1) / 2, b - a, z1 - z0, y=d, glow=.92, rough=1., name='canyon noink flat')
    fr = [put(i) for i in range(6)]
    for o in fr:
        o.visible_diffuse = o.visible_shadow = False

    def pose(i):
        for k, o in enumerate(fr):
            o.hide_render = k != i
    pose(0)
    K.anim(name or _name('traffic', u0), ((u0 + u1) / 2 - (u1 - u0) * .16, (u0 + u1) / 2 + (u1 - u0) * .16, y0 + 4, min(y1, ROOF - 1)), 6, 6, pose)
    light('AREA', ((a + b) / 2, .75, .1), power, '#ff8a9a', (b - a) * .8, (math.radians(200), 0, 0), .5)
    K.glow((u0 + u1) / 2, ROOF - 8, (u1 - u0) * .55, '#ff7a9a', .14)
    if steam:
        K.add_ambient('steam', u0 + (u1 - u0) * .3, ROOF - 4, rate=.7)
    if sign:
        _tag(sign, u0 + (u1 - u0) * .72, SY(.36, -.08), 1.15, .40, -.08, '#e8d8b8', '#28203a', _MARK, .03, .22)


def nextroof(K, u0, u1, top=150, d=3.2, wall=None, lit=.55, crown=('tank', 'aerial', 'vent'), who=None, power=55):
    """the neighbours' house behind the parapet: back wall with lit windows, things on its roof. top = its roof line; who = 'townb' puts somebody at a window. Keep 1 to 3 per screen"""
    f, r = Face(u0, u1, top, wall or _wall(int(u0) // 40), d=d, base=-2.6, trim=stone('#8a7a98'), frame='#a898b8', name='next roof'), R()
    f.cornice()
    f.roof(2.4)
    n, k = max(1, int((u1 - u0) / 31)), 0
    y = top + 13
    while y + 23 < ROOF + 14:
        for i in range(n):
            u, on = u0 + (u1 - u0) * (i + .5) / n + r.uniform(-1.5, 1.5), r.random() < lit or (who and k == 1)
            f.win(u, y, 15, 24, 'sash', 'person' if who and k == 1 else r.choice(('curtain', 'plant', 'tv', 'blind', 'cat', 'nets', 'lamp')), on, r.choice(('#ffb45c', '#ffc880', '#ff9ac8', '#9ad8ff')), power=0,
                  **(dict(who=who) if who and k == 1 else {}))
            k += 1
        y += 38
    zt = Z(top, d) - .35
    for i, q in enumerate(crown):
        u, dd = u0 + (u1 - u0) * (i + .5) / len(crown), d + 1.1 + .3 * (i % 2)
        v = SY(zt, dd)
        dict(tank=lambda: tank(f.g, u, v, dd, .62, 1.2, .8), aerial=lambda: aerial(f.g, u, v, dd, 1.9, r.uniform(-.4, .4)), vent=lambda: roofvent(f.g, u, v, dd, r.choice(('turbine', 'box', 'hood'))),
             dish=lambda: dish(f.g, u, v, dd, .5), pots=lambda: [f.g.box(X(u) - .5, X(u) + .5, dd - .2, dd + .2, zt, zt + 1.0, _wall(0))] + [f.g.lathe([(.10, 0), (.13, .04), (.09, .34), (.11, .38), (.07, .38)], X(u) + s, dd, zt + 1.0, pot(), 10) for s in (-.28, 0, .28)])[q]()
    f.done()
    if power:
        light('POINT', (X((u0 + u1) / 2), d - .9, Z(top, d) - .6), power, '#ff9a80', .5)
    return f


# ------------------------------------------------------------------------------------------------- signs from behind, boards on scaffolding
def _scaffold(g, xs, z1, d=.55, z0=0., mid=None, foot=-.44, m=None, rake=1.):
    """posts at xs, cross braces, raking struts down to ballast blocks on the deck (none when it stands on another roof, d > 1.7)"""
    m, C = m or paint('#8f89b2', .45, .35, .5, under='#5a4048'), concrete('#8a8494', forms=9.)
    lv = [z0 + .12, mid or (z0 + z1) / 2, z1 - .05]
    for i, x in enumerate(xs):
        g.box(x - .045, x + .045, d - .035, d + .035, -2., z1, m)
        if d > 1.7:
            continue
        s = 1 if i % 2 else -1
        g.tube([(x, d - .04, z1 * .74), (x + s * .52 * rake, foot, .16)], .038, m, 6)
        g.tube([(x, d - .04, z1 * .36), (x + s * .30 * rake, foot + .24, z1 * .30)], .018, m, 5)
        g.box(x + s * .52 * rake - .24, x + s * .52 * rake + .24, foot - .11, foot + .13, 0, .17, C)
        if i % 3 == 1:
            _sand(g, x + s * .52 * rake, foot + .03, .17, 3)
    for a, b in zip(xs, xs[1:]):
        for z in lv:
            g.box(a, b, d - .022, d + .022, z - .03, z + .03, m)
        for p, q in zip(lv, lv[1:]):
            g.tube([(a, d - .03, p), (b, d - .03, q)], .021, m, 5)
            g.tube([(a, d - .05, q), (b, d - .05, p)], .021, m, 5)


def _catwalk(g, x0, x1, z, d0=-.20, d1=.46, rail=True, m=None):
    """grating with a toe board and a hand rail towards us"""
    m = m or steel()
    for k in range(6):
        y = d0 + (d1 - d0) * k / 5
        g.box(x0, x1, y - .012, y + .012, z - .05, z, m)
    x = x0
    while x < x1 + .01:
        g.box(x - .012, x + .012, d0, d1, z - .045, z - .004, m)
        x += .24
    g.box(x0, x1, d0 - .012, d0, z - .02, z + .09, m)
    if rail:
        n = max(1, round((x1 - x0) / 1.5))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            g.tube([(x, d0, z), (x, d0, z + .92)], .015, m, 5)
        for q in (.48, .92):
            g.tube([(x0, d0, z + q), (x1, d0, z + q)], .014, m, 5)


def _backrow(label, u, y, h, c, font, d, width, dead, tin):
    """one line of mirrored letter tins with light round their edges: (left, right, foot, top, [objects of each lit rim])"""
    fo = art2d.font(font, 110)
    cap = fo.getbbox('H')
    H, pen, q = cap[3] - cap[1], 0., []
    for i, ch in enumerate(label):
        b = fo.getbbox(ch)
        if ch != ' ':
            q.append((i, ch, (pen + b[0]) / H, (pen + b[2]) / H, (cap[3] - b[3]) / H, (cap[3] - b[1]) / H))
        pen += fo.getlength(ch) + H * .06
    W_ = pen / H - .06
    k = min(h, (width or 1e9) / W_)
    x0, z0, rims = X(u) + W_ * k / 2, Z(y, d) - k / 2, []
    for i, ch, a, b, lo, hi in q:
        ob = text(ch, 0, 0, k, tin, font, y=d, ext=.075, bev=.004, name='text')
        ob.data.resolution_u = 4
        bb = ob.bound_box
        sx, sz = (b - a) * k / (bb[6][0] - bb[0][0]), (hi - lo) * k / (bb[6][1] - bb[0][1])
        ob.scale, ob.location = (-sx, sz, 1), (x0 - a * k + sx * bb[0][0], d, z0 + lo * k - sz * bb[0][1])
        if i not in dead:
            with grab() as o:
                t = text(ch, 0, 0, k, tube(c, 1.05), font, y=d, neon=k * .042 / sz, name='neon word')
                t.scale, t.location = ob.scale, (ob.location.x, d + .10, ob.location.z)
                t.data.resolution_u, t.data.bevel_resolution = 4, 1
            rims.append(o)
    return x0 - W_ * k, x0, z0, z0 + k, rims


def signback(K, label, u, y, h=1.7, c=MAGENTA, font=_BUN, d=.85, width=None, sub=None, c2=CYAN, dead=(), buzz=(7, 22), walk=True, ladder=1, power=150, glow=.18, haze=.26, name=None):
    """a big roof sign seen from behind: mirrored letter tins, their light leaking round the edges and through the haze, transformers and cables, catwalk, ladder, struts on ballast blocks and sandbags.
    y = middle line of the letters, h = capital height in metres, dead = numbers of letters that are out (as the street counts them, from 0), sub = smaller second line below,
    ladder = 1 right end, -1 left end, 0 none. d > 1.7: it stands on another roof further back"""
    nm, g, r, S_ = name or _name('back' + label, u), G('sign scaffold'), R(), paint('#8f89b2', .45, .35, .5, under='#5a4048')
    tin = paint('#393250', .5, .35, .55, under='#8a7a90')
    x0, x1, z0, z1, rims = _backrow(label, u, y, h, c, font, d, width, dead, tin)
    k = z1 - z0
    if sub:
        q = _backrow(sub, u, SY(z0 - k * .42, d), k * .42, c2, font, d, (x1 - x0) * .9, (), tin)
        z0 = q[2]
    for a, b in ((z1 - k * .24, z1 - k * .20), (z1 - k * .80, z1 - k * .76)) + (((z0 + k * .18, z0 + k * .22),) if sub else ()):
        g.box(x0 - .1, x1 + .1, d - .15, d - .10, a, b, S_)
    n = max(3, round((x1 - x0) / 1.7) + 1)
    xs = [x0 + .1 + (x1 - x0 - .2) * i / (n - 1) for i in range(n)]
    _scaffold(g, xs, z0 + .05, d - .19, mid=z0 * .5)
    for x in xs:
        g.box(x - .03, x + .03, d - .20, d - .15, z0, z1 - k * .1, S_)
    w = z0 - (1.02 if z0 > 1.7 else .22)                        # the rail ends below the letters
    if walk:
        _catwalk(g, x0 - .25, x1 + .25, w, d - .72, d - .10, True, S_)
    if ladder and d < 1.7:
        x = x1 + .02 if ladder > 0 else x0 - .02
        _ladder(g, x, -.36, 0, d - .74, w + .9, .36, S_)
    for i, x in enumerate((x0 + (x1 - x0) * .28, x0 + (x1 - x0) * .70)):       # transformers, their cables, a warning
        zz = z0 - .32
        g.box(x - .19, x + .19, d - .42, d - .22, zz - .16, zz + .20, paint('#5a6474', .5, .4, .6))
        g.box(x - .21, x + .21, d - .43, d - .21, zz + .20, zz + .23, S_)
        for j in range(3):
            g.wire((x + .10 * (j - 1), d - .32, zz + .22), (x + (j - 1) * 1.05 + .1, d - .14, z1 - k * .5), .16, .012, rubber(), 8)
        _tag('9000 VOLTS|HANDS OFF', U(x), SY(zz + .03, d - .43), .30, .20, d - .432, YELLOW, '#1c1826', glow=.25)
    g.build()
    if haze:
        o = card(_glowspot(), (x0 + x1) / 2, (z0 + z1) / 2 + .2, (x1 - x0) * 1.35 + 1.6, k * 3.0 + 1.4, y=d + .6, glow=haze, tint=c, name='haze noink flat')
        o.visible_shadow = False
    if power:
        light('AREA', ((x0 + x1) / 2, d - .05, z0 - .12), power, c, (x1 - x0) * .8, (math.radians(-24), 0, 0), .3)
        light('AREA', ((x0 + x1) / 2, d - 1.5, z0 * .55), power * .5, hexmix(c, c2, .35), (x1 - x0) * .7, (math.radians(100), 0, 0), .6)
    if buzz and rims:
        o = rims[len(rims) * 2 // 3]
        K.flicker(nm, geo.bounds(o, 5), o, 'buzz', every=list(buzz))
    _halo(K, u, y, 40 + (x1 - x0) * 10, c, glow)
    return x0, x1, z0, z1


@_art
def _fizzface(w=1320, h=380):
    """painted face of the FIZZ board: sunset rays, a bottle that has just been opened, a cap with a bullet star"""
    im = _grad(w, h, '#ff9a3a', '#f4562e', '#c02a3c')
    d = ImageDraw.Draw(im)
    cx, cy = int(w * .17), int(h * .54)
    for k in range(0, 40, 2):
        a, b = math.pi * k / 20, math.pi * (k + 1) / 20
        _layer(im, lambda q: q.polygon([(cx, cy), (cx + 1600 * math.cos(a), cy + 1600 * math.sin(a)), (cx + 1600 * math.cos(b), cy + 1600 * math.sin(b))], fill=(255, 214, 110, 46)))
    d = ImageDraw.Draw(im)
    _disc(d, cx, cy, h * .43, fill='#f6e6c8', outline='#8a2438', width=8)
    b = Image.new('RGBA', (170, 420), (0, 0, 0, 0))              # the bottle
    q = ImageDraw.Draw(b)
    q.polygon([(62, 16), (108, 16), (110, 92), (150, 168), (152, 396), (140, 412), (30, 412), (18, 396), (20, 168), (60, 92)], fill='#2f8a6a', outline='#163e3a')
    q.polygon([(70, 24), (82, 24), (82, 96), (48, 170), (46, 390), (32, 384), (32, 172), (70, 94)], fill='#8ae0b0')
    q.rectangle((20, 214, 152, 306), fill='#f6e6c8')
    q.text((86, 260), 'FIZZ', font=art2d.font(_SHR, 48), fill='#c8203a', anchor='mm')
    q.rectangle((56, 8, 114, 26), fill='#e8d8a8', outline='#163e3a', width=3)
    b = b.rotate(16, Image.BICUBIC, True)
    b = b.resize((int(b.width * .86 * h / 420), int(b.height * .86 * h / 420)), Image.LANCZOS)
    im.alpha_composite(b, (cx - b.width // 2, cy - b.height // 2))
    d = ImageDraw.Draw(im)
    x, y, R_ = int(w * .905), int(h * .30), h * .17               # the cap
    d.polygon([(x + R_ * (1.12 if k % 2 else .94) * math.cos(k * math.pi / 18), y + R_ * (1.12 if k % 2 else .94) * math.sin(k * math.pi / 18)) for k in range(36)], fill='#f0e2c4', outline='#8a2438')
    _disc(d, x, y, R_ * .76, fill='#2a6aa8')
    d.text((x, y), '5c', font=art2d.font(_BUN, int(R_ * .8)), fill='#f6e6c8', anchor='mm')
    for k in range(9):
        a = k * .698 + .2
        d.line((x + 20 + 5 * math.cos(a), y + 14 + 5 * math.sin(a), x + 20 + (22 + 26 * (k % 3)) * math.cos(a), y + 14 + (22 + 26 * (k % 3)) * math.sin(a)), fill='#1c1420', width=3)
    _disc(d, x + 20, y + 14, 8, fill='#120c18')
    d.rectangle((0, 0, w - 1, h - 1), outline='#7a1c30', width=10)
    return im


def fizzboard(K, u0, u1, y0=42, y1=104, d=.62, over='Drink', title='FIZZ', sub='ICE COLD', dead=(2,), lookout=True, power=150, name=None):
    """billboard on scaffolding that faces us: painted bottle, neon lettering, bubbles of glass that rise one after the other, lamp arms, catwalk and ladder.
    dead = letters of the title whose glass is out; lookout = the Saints' post on the catwalk: folding chair, radio, binoculars, a bag of sunflower seeds"""
    nm, g, S_ = name or _name('fizz', u0), G('board'), paint('#8f89b2', .45, .35, .5, under='#5a4048')
    a, b, z0, z1 = X(u0), X(u1), Z(y1, d), Z(y0, d)
    w, h, z = b - a, z1 - z0, (z0 + z1) / 2
    g.box(a, b, d + .02, d + .14, z0, z1, iron())
    for p, q, e, f in ((a - .10, b + .10, z1, z1 + .10), (a - .10, b + .10, z0 - .10, z0), (a - .10, a, z0, z1), (b, b + .10, z0, z1)):
        g.box(p, q, d - .06, d + .14, e, f, paint('#d8c8dc', .4, .35, .5))
    n = max(3, round(w / 1.8) + 1)
    _scaffold(g, [a + .15 + (w - .3) * i / (n - 1) for i in range(n)], z0 - .08, d + .06, mid=(z0 - .1) * .52)
    zc = z0 - (1.10 if z0 > 1.8 else .30)
    _catwalk(g, a - .2, b + .2, zc, d - .74, d - .04, True, S_)
    _ladder(g, b + .02, -.38, 0, d - .76, zc + .9, .36, S_)
    for i in range(4):
        x = a + w * (i + .5) / 4
        g.tube([(x, d + .02, z1 + .08), (x, d - .10, z1 + .30), (x, d - .52, z1 + .34), (x, d - .60, z1 + .24)], .018, S_, 6)
        g.lathe([(.04, .10), (.11, .02), (.12, 0), (.03, .07), (0, .08)], x, d - .60, z1 + .16, paint('#2f5a4c', .4, .3, .4), 12)
        g.ball(x, d - .60, z1 + .17, .045, emit('#ffe8c0', 20, 3.2), 8)
    if lookout:
        x = a + w * .74
        st.chair(g, U(x), SY(zc, d - .34), '#6a4a8a', zc, 'folding')
        st.boombox(g, x + .62, d - .36, zc, '#3a3a4a')
        for q in (-.05, .05):
            g.tube([(x - .55 + q, d - .76, zc + .70), (x - .55 + q, d - .76, zc + .86)], .034, flat('#1c1826', .4), 8)
        g.box(x + .30, x + .44, d - .55, d - .45, zc, zc + .20, cloth('#d8b880'))
    g.build()
    card(_fizzface(), (a + b) / 2, z, w, h, y=d + .008, glow=.42, rough=.6, name='card sharp')
    script(K, over, u0 + (u1 - u0) * .40, SY(z + h * .33, d), h * .19, WARM, _PAC, d, .07, back='letters', power=0, buzz=None, glow=0., name=nm + 'over')
    x = u0 + (u1 - u0) * .59
    fo, lh = art2d.font(_SHR, 110), h * .38                      # each letter by itself: outlined, a bent tube would make a 2 of every Z
    k = lh / (fo.getbbox('Z')[3] - fo.getbbox('Z')[1])
    q = X(x) - (fo.getlength(title) * k + .12 * (len(title) - 1)) / 2
    for i, ch in enumerate(title):
        lw = fo.getlength(ch) * k
        word(K, ch, U(q + lw / 2), SY(z - h * .04, d), lh, WARM, _SHR, '#8a1f38', d=d, out=.10, power=0, buzz=(9, 26) if i == 0 else None, glow=0., name=nm + str(i or ''), lit=i not in dead)
        q += lw + .12
    script(K, sub, x, SY(z - h * .37, d), h * .13, YELLOW, _RIG, d, .07, back='letters', power=0, buzz=None, glow=0., name=nm + 'sub')
    gr = []
    for j in range(4):                                       # bubbles from the neck of the bottle
        with grab() as o:
            q = G('neon bubbles')
            for i in range(3):
                k = j + i * 4
                cx, cz, rr = a + w * (.235 + .012 * k + .010 * math.sin(k * 2.2)), z0 + h * (.60 + .032 * k), .05 + .035 * ((k * 5) % 3)
                q.tube([(cx + rr * math.cos(t), d - .07, cz + rr * math.sin(t)) for t in (e * math.pi / 7 for e in range(15))], .013, tube((CYAN, WARM)[k % 2]), 5)
            q.build()
        gr.append(o)
    turns(K, nm + 'bubbles', gr, [(0, 1), (1, 2), (2, 3), (3, 0)], 1.4)
    if power:
        light('AREA', ((a + b) / 2, d - .75, z1 + .15), power, '#ffd8a8', w * .85, (math.radians(38), 0, 0), .2)
        light('AREA', ((a + b) / 2, d - .5, z0 - .5), power * .8, '#ff6a3a', w * .8, (math.radians(-30), 0, 0), .4)
    _halo(K, (u0 + u1) / 2, (y0 + y1) / 2, 60 + w * 9, '#ff7a3a', .22)
    return z0, z1


# ------------------------------------------------------------------------------------------------- things that stand on the deck
def _wear(im, k=.35, seed=1, cell=9):
    """old paint: takes flakes out of the alpha of a picture"""
    import random
    r = random.Random(seed)
    w, h = im.size
    for c, q in ((cell, k), (3, k * .55)):
        n = Image.new('L', (max(2, w // c), max(2, h // c)))
        n.putdata([r.randrange(256) for _ in range(n.width * n.height)])
        n = n.resize((w, h), Image.BICUBIC).point(lambda v, q=q: 0 if v < 255 * q * .62 else min(255, int((v - 255 * q * .62) * 9)))
        im.putalpha(ImageChops.multiply(im.getchannel('A'), n))
    return im


@_art
def _paintwords(lines_, c='#e8dcc8', w=700, h=300, font_=_MARK, wear=.30, seed=1, first=None, drip=True):
    """letters painted straight on a wall, worn; first = colour of line one"""
    import random
    r, im = random.Random(seed), Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, k = ImageDraw.Draw(im), h / len(lines_)
    for i, t in enumerate(lines_):
        fo = art2d.fit(d, t, font_, w * .96, k * .94)
        b, c_ = fo.getbbox(t), first if first and i == 0 else c
        x, y = (w - d.textlength(t, font=fo)) / 2, k * i + (k - (b[3] - b[1])) / 2 - b[1]
        d.text((x, y), t, font=fo, fill=c_)
        for _ in range(3 if drip else 0):
            a, e = x + r.random() * (b[2] - b[0]), y + b[3] - 5
            d.line((a, e, a, e + k * r.uniform(.05, .2)), fill=c_, width=3)
    return _wear(im, wear, seed)


def stairhut(K, u, w=2.75, h=2.75, d=-.42, wall=None, door='#2f7a78', lamp='#ffc870', sign='DOOR LOCKS|BEHIND YOU.|ASK HOW I KNOW', tag='JETT', top='vent', flip=False, power=70, name=None):
    """stair hut on the roof: brick box with a slab on top, steel door of 2.1 m propped open with a brick, lit stairs behind it, caged lamp that stutters, warning on the door, spray tag,
    iron ladder, bucket and mop. w, h in metres; flip = the door opens to the right; top = vent, aerial, dish or None"""
    g, x, r, B, I = G('stair hut'), X(u), R(), wall or _wall(4), iron()
    s, a, b = -1 if flip else 1, x - w / 2, x + w / 2
    px = x + s * w * .16
    p, q = px - .47, px + .47
    g.holes(a, b, 0, h, [(p, q, 0, 2.1)], d, d + .22, B)
    for e, f in ((a, a + .22), (b - .22, b)):
        g.box(e, f, d + .22, d + 2.3, 0, h, B)
    g.box(a, b, d + 2.1, d + 2.3, 0, h, B)
    g.box(a - .13, b + .13, d - .15, d + 2.45, h, h + .13, stone('#8f82a2', rough=.6), top=tar())
    g.box(a, b, d - .035, d, h - .16, h - .09, B)
    for e, f, z0, z1 in ((p - .07, p, 0, 2.17), (q, q + .07, 0, 2.17), (p, q, 2.1, 2.17)):
        g.box(e, f, d - .03, d + .10, z0, z1, paint(shade(door, -.3), .45, .3, .5))
    g.box(p - .06, q + .06, d - .10, d + .2, 0, .05, stone('#8a7f98'))
    g.box(a + .2, b - .2, d + 1.5, d + 1.54, -.8, h - .1, roomwall('#d0a070', lamp, 1.05, 0, 2.4))          # the stairs behind it
    g.box(a + .2, b - .2, d + 1.46, d + 1.5, -.6, .55, paint('#8a4a4a', .5, .3, .6))
    for k in range(3):
        g.box(p - .3, q + .3, d + .30 + .3 * k, d + .62 + .3 * k, -.34 - .2 * k, -.02 - .2 * k, concrete('#8a8290'))
    g.tube([(p + .10, d + .42, .02), (p + .10, d + .42, .98), (q + .2, d + 1.3, .62)], .022, brass(), 7)
    g.tube([(px + s * .16, d + .9, h), (px + s * .16, d + .9, 1.74)], .007, rubber(), 4)
    g.ball(px + s * .16, d + .9, 1.68, .055, emit(lamp, 20, 3.2), 9)
    ln = p - .02 if s > 0 else q + .02                          # the leaf, folded back against the wall
    cx, cy = ln - s * .46 * math.cos(.13), d - .05 - .46 * math.sin(.13)
    g.rbox(cx, cy, .04, .92, .045, 2.05, s * .13, paint(door, .4, .4, .7))
    g.rbox(cx, cy - .028, .10, .80, .012, .22, s * .13, steel())
    g.tube([(ln - s * .80, cy - .09, .98), (ln - s * .80, cy - .13, .98), (ln - s * .80, cy - .13, 1.16)], .015, steel(), 6)
    g.box(ln - s * .96 - .11, ln - s * .96 + .11, cy - .10, cy - .01, 0, .075, brick('#b0563c', '#8a3f30', w=1, h=1))
    lx = b - .24 if s > 0 else a + .24                           # iron ladder up to its roof
    _ladder(g, lx, d - .08, .25, d - .08, h + .55, .32, I)
    for z in (.6, 1.7, h - .1):
        for e in (-.16, .16):
            g.box(lx + e - .012, lx + e + .012, d - .08, d, z, z + .024, I)
    bx = a - .24 if s > 0 else b + .24
    g.lathe([(.11, 0), (.145, .27), (.15, .28), (.13, .27), (0, .10)], bx, d + .02, 0, galv(), 14)
    g.tube([(bx + s * .02, d + .02, .1), (bx + s * .20, d + .22, 1.45)], .013, wood('#a8845a'), 6)
    lz = 2.1 + .33
    g.lathe([(.12, 0), (.12, -.04), (.10, -.05), (0, -.05)], px, d, lz, I, 16, 'y')
    for k in range(3):
        g.tube([(px - .10 + .10 * k, d - .05, lz - .11), (px - .10 + .10 * k, d - .13, lz - .05), (px - .10 + .10 * k, d - .13, lz + .05), (px - .10 + .10 * k, d - .05, lz + .11)], .006, I, 4)
    v = SY(h + .12, d + 1.2)
    if top == 'vent':
        roofvent(g, u - 14, v, d + 1.2, 'turbine')
        aerial(g, u + 18, v, d + 1.2, 1.5, .3)
    elif top:
        (aerial if top == 'aerial' else dish)(g, u - 10, v, d + 1.2)
    g.build()
    with grab() as o:
        q_ = G('lamp')
        q_.ball(px, d - .075, lz, .062, emit(lamp, 26, 3.3), 10)
        q_.build()
        light('POINT', (px, d - .30, lz - .04), power, lamp, .08)
    K.flicker(name or _name('hutlamp', u), (U(a) - 8, U(b) + 8, SY(h, d) - 4, 236), o, 'buzz', every=[7, 20])
    light('AREA', (px, d + .7, 1.5), power * 1.1, lamp, .8, (math.radians(-66), 0, 0), .8)
    K.glow(U(px), SY(lz, d), 30, lamp, .20)
    if sign:
        k = sign.split('|')
        _tilt(_placard(tuple(k), '#e8d8b8', '#a81e2a', 280, 250, _BEB, False), cx - s * .02, cy - .036, 1.45, .80, .72, 0, .26, math.degrees(s * .13))
    if tag:
        card(art2d.graffiti(tag, 'throw', (CYAN, MAGENTA, '#1c1420')), a + .72 if s > 0 else b - .72, 2.40, 1.05, .52, y=d - .010, glow=.16, name='card sharp')
    return a, b


def watertower(K, u, r=.95, h=1.75, legs=1.95, d=.95, label=('CITY WATER', 'NOT FOR DIVING'), towel=True, lamp=True, power=85, c='#ff9ac0', name=None):
    """timber water tank on a steel stand behind the parapet: stencilled words round the barrel, ladder, red lamp that blinks on its tip; somebody's towel hangs on the rungs all the same"""
    g, x, z, S_ = G('water tower'), X(u), legs, steel()
    tank(g, u, SY(0, d), d, r, h, legs, wood('#7a5648', along='z'))
    for q in (-1, 1):
        g.tube([(x - q * r * .72, d - r * .66, legs * .1), (x + q * r * .70, d - r * .62, legs * .92)], .018, S_, 5)
    g.box(x - r * .78, x + r * .78, d - r * .70, d - r * .64, legs * .50, legs * .50 + .06, S_)
    lx = x + r * .60
    _ladder(g, lx, d - r * .86, 0, d - r * .86, legs + h + .25, .32, S_)
    if towel:
        garment(g, lx, d - r * .86 - .04, legs * .78, 'towel', '#ff6a9a')
        for k in (-.09, .07):                                   # and the slippers
            g.box(lx - .75 + k, lx - .66 + k, d - r - .02, d - r + .2, legs - .0, legs + .03, flat('#3ac0d8', .6))
    g.build()
    if label:
        R_ = r + .016
        _clothpic(_paintwords(tuple(label), '#f0e4d0', 640, 250, 'StardosStencil-Bold.ttf', .10, drip=False), lambda a, b: (x + R_ * math.sin((a - .60) * 1.40), d - R_ * math.cos((a - .60) * 1.40), z + h * (.50 + .37 * b)), 16, 2, .55, 'tank words sharp')
    if lamp:
        with grab() as o:
            q = G('lamp')
            q.ball(x, d, z + h + .74, .055, emit('#ff3a3a', 20, 3.), 8)
            q.build()
        K.flicker(name or _name('tanklamp', u), geo.bounds(o, 4), o, 'blink', period=2.6, duty=.5)
    if power:
        light('POINT', (x - r * 1.1, d - r - .9, legs + .2), power, c, .3)


def roofpipes(K, u0, u1, d=-.32, duct=True, loop=True, steam=True, can=True, power=0):
    """pipe run along the foot of the parapet: tin duct, pipes on timber sleepers with an expansion loop, red valve, gooseneck that steams, coffee tin under the joint that drips"""
    g, r, a, b, C, T = G('roof pipes'), R(), X(u0), X(u1), copper(), galv()
    x = a + .2
    while x < b:
        g.box(x - .06, x + .06, d - .15, d + .22, 0, .085, wood('#6a5244', along='y'))
        x += r.uniform(.95, 1.3)
    m, z = (a + b) / 2 + r.uniform(-.3, .3), .14
    pts = [(a, d - .08, -.05), (a, d - .08, z)]
    if loop:
        pts += [(m - .32, d - .08, z), (m - .32, d - .08, z + .62), (m + .32, d - .08, z + .62), (m + .32, d - .08, z)]
    g.tube(pts + [(b, d - .08, z), (b, d - .08, -.05)], .052, C, 10)
    g.tube([(a + .3, d + .06, .02), (a + .3, d + .06, .125), (b - .5, d + .06, .125), (b - .5, d + .06, .02)], .036, paint('#5a86a0', .4, .4, .5), 8)
    for x in (a, b):
        g.lathe([(.12, 0), (.07, .07), (.055, .12)], x, d - .08, 0, metal('#6a6878'), 12)
    for x in (a + (b - a) * .18, a + (b - a) * .80):
        g.tube([(x - .05, d - .08, z), (x + .05, d - .08, z)], .072, C, 10)
    x = a + (b - a) * .18
    g.tube([(x, d - .08, z), (x, d - .08, z + .22)], .016, iron(), 6)
    g.lathe([(.075, 0), (.105, .012), (.105, .03), (.075, .04)], x, d - .08, z + .20, paint('#c8302e', .4, .3, .4), 14)
    if duct:
        p, q = a + (b - a) * .30, b - .25
        g.box(p, q, d + .10, d + .34, .22, .58, T)
        for k in range(int((q - p) / .55) + 1):
            g.box(p + k * .55, p + k * .55 + .035, d + .085, d + .35, .205, .595, T)
        g.box(p - .02, p + .36, d + .06, d + .34, .22, .98, T)
        g.prism([(d + .02, .98), (d + .36, .98), (d + .36, 1.22), (d + .20, 1.22)], p - .06, p + .40, T)
        g.box(p + .03, p + .31, d + .045, d + .062, .70, .92, flat('#14101e'))
        for k in range(4):
            g.box(p + .03, p + .31, d + .03, d + .05, .715 + k * .055, .735 + k * .055, T)
    x = b - (b - a) * .08
    g.tube([(x, d + .02, 0), (x, d + .02, .95), (x, d - .05, 1.08), (x, d - .18, 1.06), (x, d - .2, .96)], .062, T, 10)
    if steam:
        K.add_ambient('steam', U(x), SY(.96, d - .2), rate=1.)
    if can:
        x = a + (b - a) * .80
        g.lathe([(.055, 0), (.055, .15), (.05, .15), (0, .12)], x, d - .13, 0, paint('#c84a3a', .3, .2, .3), 12)
        K.add_ambient('drip', U(x), SY(z - .05, d - .08), rate=.5)
    g.build()
    if power:
        light('POINT', ((a + b) / 2, d - .4, 1.2), power, '#ffb060', .2)


def chimneyrow(K, u0, u1, h=1.45, d=-.34, wall=None, hat=True, smoke=True, cat=True):
    """chimney stack with a row of clay pots, no two alike: one has a turning cowl's hood, one wears a knitted hat; a cat keeps warm on the ledge"""
    g, r, a, b, B = G('chimney row'), R(), X(u0), X(u1), wall or _wall(4)
    g.box(a, b, d, d + .62, 0, h, B)
    g.box(a - .02, b + .02, d - .02, d + .64, 0, .20, metal('#6a6878', .5, .2, .7))
    for k, (o, z) in enumerate(((.05, h - .02), (.10, h + .10), (.06, h + .22))):
        g.box(a - o, b + o, d - o, d + .62 + o, z, z + .125, B if k < 2 else stone('#8f829e'))
    n, t = max(3, round((b - a) / .44)), h + .345
    clay = [pot(), stone('#b87a5e', rough=.8), stone('#8a6a70', rough=.8)]
    for i in range(n):
        x, y, q, m = a + (b - a) * (i + .5) / n, d + .30, r.uniform(.42, .74), clay[i % 3]
        g.lathe([(.12, -.03), (.145, .03), (.10, q * .85), (.125, q * .88), (.125, q), (.095, q), (.09, q * .7)], x, y, t, m, 14)
        g.lathe([(.09, q * .75), (0, q * .75)], x, y, t, flat('#0c0812'), 12)
        if i == n // 2 and hat:
            H = flat('#d8344a', .95)
            g.lathe([(.155, q - .10), (.160, q - .02)], x, y, t, flat('#f0e4d0', .95), 16)
            g.lathe([(.150, q - .02), (.145, q + .08), (.10, q + .17), (0, q + .21)], x, y, t, H, 16)
            g.lathe([(.152, q + .02), (.149, q + .055)], x, y, t, flat('#f0e4d0', .95), 16)
            g.ball(x, y, t + q + .235, .05, flat('#f0e4d0', .95), 8)
        elif i == 0:
            g.tube([(x, y, t + q), (x, y, t + q + .12), (x + .02, y - .07, t + q + .2), (x + .02, y - .2, t + q + .2)], .10, galv(), 12)
        elif smoke and i % 2:
            K.add_ambient('smoke', U(x), SY(t + q, y), rate=.4)
    if cat:
        st.cat(g, u1 - 3, d - .03, h + .345, '#3a2f48', True)
    g.build()


@_art
def _clubglass(i=0, w=440, h=190):
    """the dance floor of the club below through frosted panes, step i of 4"""
    im = _grad(w, h, '#ff8ad8', '#e83aa4', '#8a2a9a')
    for k, (x, y, c) in enumerate(((.14, .4, (90, 230, 255)), (.40, .75, (255, 224, 120)), (.66, .35, (110, 220, 255)), (.90, .7, (255, 250, 220)))):
        x, y, R_ = w * x + 16 * math.sin(i * math.pi / 2 + k), h * y + 9 * math.cos(i * math.pi / 2 + k * 2), 46 + 12 * ((i + k) % 2)
        _layer(im, lambda q: _disc(q, x, y, R_, fill=c + (170,)), 20)
    for k in range(8):                                          # dancers
        x, y, up = w * (.07 + .123 * k) + 7 * math.sin(i * math.pi / 2 + k * 1.9), h * (.62 + .13 * (k % 3) - .10), (i + k) % 2
        def body(q, x=x, y=y, up=up, k=k):
            f = (56, 10, 74, 232)
            _disc(q, x, y, 11, fill=f)
            q.ellipse((x - 21, y + 9, x + 21, y + 74), fill=f)
            for s in (-1, 1):
                q.line((x + s * 17, y + 22, x + s * (30 if up else 25), y + (2 if up else 30), x + s * (24 if up else 34), y - (24 if up else -8)), fill=f, width=9, joint='curve')
        _layer(im, body, 2.2)
    for k in range(34):                                          # flecks of the mirror ball
        a = k * 2.399 + i * .16
        x, y = w * .5 + (30 + 6.2 * k) * math.cos(a), h * .45 + (14 + 2.4 * k) * math.sin(a)
        _layer(im, lambda q: _disc(q, x, y, 2.6, fill=(255, 250, 255, 190)), .8)
    return im


def skylight(K, u, w=3.0, d=-.52, c=MAGENTA, sign='NO DANCING ON THE CEILING', power=80, name=None):
    """skylight of the club below: a lean-to of frosted panes glowing in its colours, the shadows of the dancers move under the glass; one pane is mended with tape"""
    g, x, a, b = G('skylight'), X(u), X(u) - w / 2, X(u) + w / 2
    y1, z0, z1, M, T = d + .74, .24, 1.08, metal('#6a6480', .5, .2, .6), iron()
    g.box(a - .06, b + .06, d - .04, y1 + .1, 0, z0 - .02, brick('#6a4a5e', '#523850'))
    g.box(a - .10, b + .10, d - .08, y1 + .12, z0 - .02, z0 + .03, M)
    for e in (a - .05, b):
        g.prism([(d, z0), (y1, z0), (y1, z1)], e, e + .05, M)
    g.box(a - .06, b + .06, y1, y1 + .06, z0, z1 + .05, M)
    ln, lean = math.hypot(y1 - d, z1 - z0), math.degrees(math.atan2(y1 - d, z1 - z0))
    fr = [_tilt(_clubglass(i), x, (d + y1) / 2 + .01, (z0 + z1) / 2 + .03, w, ln, lean, .95, name='club glass flat') for i in range(4)]
    for o in fr:
        o.visible_shadow = False

    def pose(i):
        for k, o in enumerate(fr):
            o.hide_render = k != i
    pose(0)
    K.anim(name or _name('club', u), (U(a), U(b), SY(z1, y1) - 1, SY(z0, d) + 1), 4, 4, pose)
    n = max(3, round(w / .62))
    at = lambda t, o=0.: (d + (y1 - d) * t - .03 - o, z0 + .05 + (z1 - z0) * t + o)
    for i in range(n + 1):
        e = a + w * i / n
        g.tube([(e, *at(0)), (e, *at(1))], .022, T, 6)
    for t in (0., .52, 1.):
        g.tube([(a - .04, *at(t)), (b + .04, *at(t))], .024 if t != .52 else .014, T, 6)
    e = a + w * (n - 1.5) / n                                    # the mended pane
    for s in (-1, 1):
        g.tube([(e - s * .2, *at(.60, .004)), (e + s * .2, *at(.94, .004))], .022, flat('#c8b8a0', .8), 4)
    g.build()
    if sign:
        _card(_placard((sign,), '#e8dcc8', '#28203a', 960, 104, _BEB, False), u, SY(.145, d - .055), min(w * .84, 2.5), .27, d - .054, .34, .006)
    light('AREA', (x, d + .20, .86), power, c, w * .9, (math.radians(229), 0, 0), .7)
    light('POINT', (x, d - .30, .55), power * .22, hexmix(c, '#ffffff', .15), .3)
    K.glow(u, SY(.7, d), 24 + w * 11, c, .20)


def bigdish(K, u, r=.98, d=.55, z=1.45, tilt=40, turn=-36, c='#8f8aa8', power=40):
    """the big mesh dish of the time on its pole behind the parapet: ribs, rings, feed horn on three struts, jack arm. z = height of its hub, turn = degrees to the side"""
    g, x, S_ = G('big dish'), X(u), steel()
    g.tube([(x, d, -1), (x, d, z)], .06, S_, 10)
    g.box(x - .13, x + .13, d - .10, d + .12, z - .12, z + .12, S_)
    n0, f = len(g.v), lambda q: -.36 * r * q * q
    m, M = paint(c, .45, .25, .5, under='#6a5a60'), metal('#8a8698', .4, .1, .4)
    g.lathe([(r * q, -f(q) - .36 * r) for q in (0, .2, .4, .6, .8, 1.)], 0, 0, 0, m, 32, 'y')
    for q in (.36, .68, 1.):
        g.tube([(r * q * math.cos(t), -.36 * r - f(q) - .012, r * q * math.sin(t)) for t in (k * math.pi / 16 for k in range(33))], .012 if q < 1 else .022, M, 5)
    for k in range(16):
        t = k * math.pi / 8
        g.tube([(r * q * math.cos(t), -.36 * r - f(q) - .010, r * q * math.sin(t)) for q in (.08, .36, .68, 1.)], .009, M, 4)
    for k in range(3):
        t = k * 2.094 + math.pi / 2
        g.tube([(r * .8 * math.cos(t), -.36 * r - f(.8), r * .8 * math.sin(t)), (0, -r * 1.05, 0)], .012, S_, 5)
    g.lathe([(0, 0), (.07, 0), (.09, .16), (0, .16)], 0, 0, -r * 1.12, S_, 12, 'y')
    p, s = math.radians(tilt), math.radians(turn)
    q = []
    for vx, vy, vz in g.v[n0:]:
        yy, zz = vy * math.cos(p) + vz * math.sin(p), -vy * math.sin(p) + vz * math.cos(p)
        q.append((x + vx * math.cos(s) - yy * math.sin(s), d - .10 + vx * math.sin(s) + yy * math.cos(s), z + zz))
    g.v[n0:] = q
    g.build()
    if power:
        light('POINT', (x - .9, d - 1.6, z - .3), power, '#ff9ad0', .3)


def aerials(K, u0, u1, n=5, home=True, h=(1.3, 2.9), d=.20):
    """forest of television aerials strapped to the parapet, cables to a junction box, a home-made dish: umbrella, kitchen foil, broomstick"""
    g, r, M = G('aerials noink'), R(), metal('#b4b8cc', .42, .10, .3, .6)
    k = r.randrange(n) if home else -1
    for i in range(n):
        u, hh = u0 + (u1 - u0) * (i + .5) / n + r.uniform(-3, 3), r.uniform(*h)
        x, z = X(u), Z(ROOF)
        if i == k:
            g.tube([(x, d, z - .3), (x + .03, d, z + 1.15)], .016, wood('#a8845a'), 6)
            n0 = len(g.v)
            F, R_ = metal('#d8dce8', .50, 0., .1, .35), .46
            for j in range(8):
                p, q = j * math.pi / 4, (j + 1) * math.pi / 4
                g.poly([(0, .20, 0), (R_ * .6 * math.cos(p), .13, R_ * .6 * math.sin(p)), (R_ * math.cos(p), 0, R_ * math.sin(p)), (R_ * .93 * math.cos((p + q) / 2), .015, R_ * .93 * math.sin((p + q) / 2)),
                        (R_ * math.cos(q), 0, R_ * math.sin(q)), (R_ * .6 * math.cos(q), .13, R_ * .6 * math.sin(q))], F)
                g.tube([(0, .19, 0), (R_ * .6 * math.cos(p), .12, R_ * .6 * math.sin(p)), (R_ * math.cos(p), -.01, R_ * math.sin(p))], .007, iron(), 4)
            g.tube([(0, .2, 0), (0, -.34, 0)], .010, iron(), 5)
            g.lathe([(.05, 0), (.05, .13), (0, .13)], 0, 0, -.42, paint('#c84a3a', .3, .1, .2), 10, 'y')       # a soup tin
            c, s = math.cos(.5), math.sin(.5)
            g.v[n0:] = [(x + .03 + vx * .95 - vy * .3, d - .05 + vy * c + vz * s, z + 1.2 - vy * s + vz * c) for vx, vy, vz in g.v[n0:]]
        else:
            t, e = z + hh, r.uniform(-.16, .16) * (i % 2)              # mast, a comb or a fan of rods on top, sometimes a second comb
            g.tube([(x, d, z - .3), (x, d, z + hh * .55), (x + e, d, t)], .021, M, 6)
            if i % 3 != 2:
                for lv, w_ in ((t, .46), (z + hh * .60, .34))[:1 + (i % 2 == 0)]:
                    for q in range(6):
                        g.tube([(x + e - w_ + q * .045, d - .02, lv - .04 - q * .115), (x + e + w_ - q * .045, d - .02, lv - .04 - q * .115)], .012, M, 4)
            else:
                for q in (-.5, -.25, .25, .5):
                    g.tube([(x + e, d, t), (x + e + q, d, t + .62 - abs(q) * .5)], .012, M, 4)
                g.ring(x + e, 0, t - .28, .20, .225, d - .03, d - .01, M, 18)
        for q in (.12, .30):
            g.box(x - .05, x + .05, d - .30, d + .02, z - q - .02, z - q + .02, steel())
        g.wire((x, d - .02, z + .5), (X((u0 + u1) / 2), -.05, z - .16), .16, .008, rubber(), 8)
    x = X((u0 + u1) / 2)
    g.box(x - .14, x + .14, -.10, -.03, .24, .50, paint('#7a8494', .5, .4, .6))
    g.build()
    if home:
        _tag('CHANNEL 4.|DO NOT BREATHE ON IT.', u0 + (u1 - u0) * (k + .5) / n, SY(.30, -.035), .62, .24, -.034, '#e8d8b8', '#28203a', _MARK, .05, .24)


def _lawnchair(g, x, d, c='#3aa0b0', c2='#f0ead8'):
    """folding garden chair of tube and webbing, seen from the front"""
    A, ms = metal('#d0d4e0', .35, .05, .2, .5), (cloth(c), cloth(c2))
    bk = lambda z: d + .44 + (z - .40) * .34
    for s in (-1, 1):
        q = x + s * .27
        g.tube([(q, d, 0), (q, d + .46, .60), (q, d - .02, .60)], .016, A, 6)
        g.tube([(q, d + .46, 0), (q, d + .02, .60)], .016, A, 6)
        g.box(q - .03, q + .03, d - .03, d + .40, .60, .625, wood('#a8784a', along='y'))
    g.tube([(x - .25, d, .40), (x - .25, bk(.40), .40), (x - .25, bk(1.02), 1.02), (x + .25, bk(1.02), 1.02), (x + .25, bk(.40), .40), (x + .25, d, .40), (x - .25, d, .40)], .015, A, 6)
    for k in range(5):
        a = x - .235 + k * .097
        g.poly([(a, bk(.42) - .014, .42), (a + .082, bk(.42) - .014, .42), (a + .082, bk(1.01) - .014, 1.01), (a, bk(1.01) - .014, 1.01)], ms[k % 2])
        g.poly([(a, d, .41), (a + .082, d, .41), (a + .082, d + .44, .41), (a, d + .44, .41)], ms[k % 2])
    for k in range(4):
        z = .47 + k * .14
        g.poly([(x - .24, bk(z) - .022, z), (x + .24, bk(z) - .022, z), (x + .24, bk(z + .075) - .022, z + .075), (x - .24, bk(z + .075) - .022, z + .075)], ms[(k + 1) % 2])
    g.box(x - .24, x + .24, d - .012, d + .004, .385, .425, ms[0])


def roofgarden(K, u0, u1, colors=('#ffd890', '#ffb06a', '#ff9ac0'), who="HAL'S CHAIR", sign='TOMATOES ARE COUNTED', cat=True, power=80, name=None):
    """somebody's garden on the roof, 150 units or wider: tomatoes in a bath tub, beans on strings, flowers in paint tins, string lights on two poles, table made of a cable drum with a radio and one glass.
    Two chairs: one is sat in every night, the other keeps a flower pot on its seat and a name on its back"""
    g, r, a, b, d = G('garden'), R(), X(u0), X(u1), -.34
    w, W_, L = b - a, wood('#8a6a50', along='z'), leaf('#4a8a4a', '#7ab85a')
    for x in (a + .12, b - .12):
        g.tube([(x, .05, 0), (x, .05, 2.55)], .035, W_, 7)
        g.lathe([(.17, 0), (.20, .30), (.20, .32), (0, .30)], x, .05, 0, paint('#d8d0c0', .4, .3, .5), 14)
    x0, x1 = a + .45, a + .45 + min(2.0, w * .32)                 # bath tub
    E, m = paint('#e8e0e4', .25, .35, .5, under='#5a4a50'), (x0 + x1) / 2
    n0 = len(g.v)
    g.lathe([(.0, .12), (.62, .12), (.80, .26), (.90, .56), (.98, .60), (.98, .63), (.86, .60), (0, .55)], 0, 0, 0, E, 28)
    g.v[n0:] = [(m + vx * (x1 - x0) / 1.96, d + .10 + vy * .30, vz) for vx, vy, vz in g.v[n0:]]
    for q in (-.7, .7):
        g.ball(m + q * (x1 - x0) / 2, d - .10, .06, .06, brass(), 8)
    n = max(3, int((x1 - x0) / .42))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        g.tube([(x, d + .12, .5), (x + .02, d + .12, 1.62)], .010, wood('#c8a870'), 5)
        for k in range(3):
            g.leaves(x, d + .10, .60 + k * .32, .24 - .03 * k, .34, L, 24, .085)
        for _ in range(5):
            g.ball(x + r.uniform(-.20, .20), d - .08 + r.uniform(-.03, .05), r.uniform(.68, 1.42), .042, flat(r.choice(('#e83a2a', '#e83a2a', '#ff9a3a', '#8ac04a')), .25), 7)
    x0 = b - .35 - min(1.7, w * .24)                              # beans on strings at the other end
    g.box(x0, b - .30, .02, .30, 0, .34, wood('#7a5a44'))
    for i in range(6):
        x = x0 + .1 + (b - .5 - x0) * i / 5
        g.tube([(x, .10, .34), (x + (m * 0) + .02, .10, 2.05)], .005, flat('#d8c8a0'), 3)
        for k in range(6):
            g.leaves(x, .08, .40 + k * .27, .12, .24, L, 9, .08)
    g.box(x0, b - .30, .08, .12, 2.03, 2.07, W_)
    for i, c in enumerate(('#c84a3a', '#3a7ab0', '#e8b83a', '#e8e0d0')):    # flowers in paint tins
        x = x0 + .12 + i * .36
        g.lathe([(.095, 0), (.10, .20), (.105, .205), (.08, .20), (0, .18)], x, d + .02, 0, paint(c, .35, .3, .4), 12)
        pottery(g, x, d + .02, .08, .062, ('flowers', 'fern', 'flowers', 'cactus')[i], flat('#3a2a28'))
    tx = a + .45 + min(2.0, w * .32) + (x0 - a - .45 - min(2.0, w * .32)) * .5                    # table between the chairs
    g.lathe([(.32, 0), (.32, .05), (.12, .05), (.12, .46), (.36, .46), (.36, .52), (0, .52)], tx, d + .12, 0, wood('#a88058'), 20)
    g.box(tx - .24, tx + .06, d + .08, d + .20, .52, .72, paint('#c8703a', .35, .2, .3))
    g.lathe([(.06, 0), (.055, -.01), (0, -.01)], tx - .16, d + .08, .62, flat('#2a2028'), 12, 'y')
    g.box(tx - .06, tx + .04, d + .072, d + .08, .60, .66, emit('#ffd070', 6, 2.))
    g.tube([(tx + .04, d + .14, .72), (tx + .20, d + .14, 1.12)], .005, steel(), 4)
    g.lathe([(.028, 0), (.034, .11), (.03, .11), (.026, .02)], tx + .20, d + .04, .52, glass('#ffe0b0'), 10)
    g.lathe([(0, .02), (.028, .02), (.030, .07), (0, .07)], tx + .20, d + .04, .52, flat('#a8481e', .2), 10)
    c0, c1 = U(tx - .68), U(tx + .66)
    _lawnchair(g, tx - .68, d - .08)
    _lawnchair(g, tx + .66, d - .08, '#d8703a')
    pottery(g, tx + .66, d + .12, .41, .085, 'flowers')
    if cat:
        st.cat(g, U(a + .45 + min(2.0, w * .32) + .16), d + .02, 0, '#d8904a', True)
    g.build()
    if who:
        _card(_placard((who,), '#e8d8b8', '#28203a', 300, 110, _BEB, False), c1, SY(1.0, d + .50), .60, .22, d + .50, .38)
    if sign:
        _card(_placard((sign,), '#e8d8b8', '#a81e2a', 640, 116, _BEB, False), U(m), SY(.36, d - .24), min(1.36, (x1 - a) * .7), .26, d - .215, .32, .02)
    yy = SY(2.50, .05)
    stringlights(K, U(a + .12), U(b - .12), yy, yy, .30, .27, colors, .02, .042, name or _name('garden', u0))
    light('AREA', ((a + b) / 2, -.35, 2.15), power, colors[0], w * .8, (math.radians(8), 0, 0), .3)
    with grab() as o:                                             # toy windmill in the tub
        q, wx, wz = G('windmill'), m + (x1 - (a + .45)) / 2 - .10, 1.72
        for k in range(8):
            p = k * math.pi / 4
            q.poly([(wx, d - .10, wz), (wx + .17 * math.cos(p), d - .10, wz + .17 * math.sin(p)), (wx + .13 * math.cos(p + .6), d - .10, wz + .13 * math.sin(p + .6))], flat((MAGENTA, YELLOW, CYAN, '#f4ecd8')[k % 4], .5))
        q.ball(wx, d - .11, wz, .022, flat('#f4ecd8'), 6)
        q.build()
    K.sprite((name or _name('garden', u0)) + 'mill', 'spin', U(wx), SY(wz, d - .10), o, speed=2.2)


def pigeonloft(K, u, w=3.0, h=1.75, d=-.42, title="GRANDMA'S BIRDS", slate='HOME 11|OUT 1: GLORIA|LAMP STAYS ON', power=44, name=None):
    """racing-pigeon loft on legs, knocked together from doors and crates: wire front with the birds on their shelves (they shuffle now and then), plank door, landing board.
    The slate says who is still out, and the lamp stays on for her"""
    g, x, r, P = G('pigeon loft'), X(u), R(), [wood(c, along='z') for c in ('#7a9a8a', '#a8705a', '#8a7a9a', '#b89a6a')]
    a, b, z0, z1, y1 = x - w / 2, x + w / 2, .36, .36 + h, d + 1.3
    for e in (a + .08, x, b - .08):
        for f in (d + .06, y1 - .06):
            g.box(e - .05, e + .05, f - .05, f + .05, -.0, z0, wood('#5a463c', along='z'))
    g.box(a, b, d, y1, z0 - .06, z0, wood('#6a5244'))
    g.box(a, b, y1 - .04, y1, z0, z1, flat('#8a5a3a', .8))
    q, k = a, 0
    m = a + w * .60                                             # wire left, door right
    for e, f in ((a, a + .10), (m - .06, m + .04), (b - .07, b)):
        g.box(e, f, d, d + .07, z0, z1, P[3])
    x_ = m + .04
    while x_ < b - .08:
        ww = min(.17, b - .07 - x_)
        g.box(x_ + .004, x_ + ww - .004, d + .01, d + .04, z0 + .02, z1 - .04, P[0])
        x_ += ww
    for z in (z0 + .28, z1 - .32):
        g.box(m + .06, b - .09, d - .012, d + .01, z, z + .07, P[1])
    g.tube([(m + .14, d - .02, z0 + .8), (m + .14, d - .05, z0 + .92)], .014, iron(), 5)
    for z in (z0, z1 - .07):
        g.box(a, m, d, d + .07, z, z + .07, P[3])
    W_ = galv()                                                  # chicken wire
    n = int((m - a) / .085)
    for i in range(n + 1):
        e = a + (m - a) * i / n
        g.tube([(e, d + .03, z0), (e, d + .03, z1)], .0035, W_, 3, False)
    for i in range(int(h / .085) + 1):
        g.tube([(a, d + .028, z0 + i * .085), (m, d + .028, z0 + i * .085)], .0035, W_, 3, False)
    nz, cells = 3, []
    for j in range(nz):                                          # shelves with nest boxes
        z = z0 + .06 + j * (h - .1) / nz
        g.box(a + .08, m, d + .45, y1 - .04, z - .03, z, wood('#b08a5c'))
        for i in range(5):
            e = a + .10 + (m - a - .16) * i / 4
            g.box(e - .012, e + .012, d + .62, y1 - .04, z, z + .40, wood('#b08a5c'))
            if i < 4:
                cells.append((e + (m - a - .16) / 8, z))
    r.shuffle(cells)
    for i, (e, z) in enumerate(cells[2:9]):
        st.pigeon(g, U(e) + r.uniform(-1, 1), d + .55, z, i % 2)
    pr = []                                                      # two of them cannot sit still
    for dx in (0., 1.6, 0., -1.2):
        with grab() as o:
            q = G('birds')
            for i, (e, z) in enumerate(cells[:2]):
                st.pigeon(q, U(e) + dx * (1 if i else -1), d + .52, z, (dx < 0) ^ bool(i), ('#c8b8b8', '#8a8a9a')[i])
            q.build()
        pr.append(o)

    def pose(i):
        for k, o in enumerate(pr):
            for e in o:
                e.hide_render = k != i
    pose(0)
    K.anim(name or _name('loft', u), (U(a), U(m), SY(z1, d), SY(z0, d)), 4, 3, pose, wait=[2, 6])
    g.prism([(d - .22, z1 + .02), (y1 + .1, z1 + .30), (y1 + .1, z1 + .34), (d - .22, z1 + .06)], a - .14, b + .14, corrugated('#8a86a0', rust=.6))
    g.box(a + .2, m - .2, d - .26, d, z0 + h * .30, z0 + h * .30 + .03, wood('#c8a878'))                   # landing board
    st.pigeon(g, U(a + .45), d - .13, z0 + h * .30 + .03, True)
    for e, f in ((a + .7, 0), (b - .5, 1), (b - .15, 0)):
        st.pigeon(g, U(e), d + .25, z1 + .12, f)
    _ladder(g, m + .52, d - .12, 0, d - .01, z0, .5, wood('#8a6a50'))
    g.lathe([(.15, 0), (.17, .10), (.16, .34), (.08, .40), (0, .40)], a - .28, d + .05, 0, cloth('#d8c49a'), 12)     # seed
    g.tube([(a - .10, d + .02, z1 - .3), (a - .10, d - .12, z1 - .24), (a - .10, d - .12, z1 - .32)], .010, iron(), 5)
    g.lathe([(.08, .03), (.06, .08), (.02, .11), (0, .11)], a - .10, d - .12, z1 - .44, brass(), 10)
    g.ball(a - .10, d - .12, z1 - .44, .052, emit('#ffc060', 20, 3.2), 9)
    g.lathe([(.07, -.09), (.075, -.05), (0, -.05)], a - .10, d - .12, z1 - .44, brass(), 10)
    g.build()
    light('POINT', (a - .10, d - .34, z1 - .5), power, '#ffb860', .1)
    light('POINT', ((a + m) / 2, d + .34, z1 - .16), power * .7, '#ffb060', .12)
    K.glow(U(a - .10), SY(z1 - .44, d - .12), 26, '#ffb860', .20)
    _tag(title, u - 2, SY(z1 + .27, d - .24), w * .84, .42, d - .24, '#e8d8b8', '#7a2a5a', _MARK, .012, .34)
    _tag(slate, U(m + (b - m) / 2 + .02), SY(z0 + h * .53, d - .02), .98, .66, d - .016, '#22302c', '#e8f0e0', _MARK, -.02, .34)


def roofoffice(K, u0, u1, boss='J. VANCE|OFFICE|PLEASE KNOCK', colors=(MAGENTA, CYAN, YELLOW), power=70, name=None):
    """the office of somebody who has no walls: a front door in its frame standing alone on the roof, couch under a tarpaulin, crates for a desk with telephone and boombox, boards in a rack, party lights.
    140 units or wider"""
    g, a, b, d, r = G('roof office'), X(u0), X(u1), -.36, R()
    x, W_ = a + .62, paint('#a8587c', .4, .4, .5)                # the door
    for e, f, z0, z1 in ((x - .56, x - .46, 0, 2.2), (x + .46, x + .56, 0, 2.2), (x - .56, x + .56, 2.1, 2.2)):
        g.box(e, f, d - .06, d + .08, z0, z1, wood('#8a6448', along='z'))
    g.box(x - .46, x + .46, d - .02, d + .03, .02, 1.02, W_)
    g.box(x - .34, x + .34, d - .032, d - .02, .16, .84, paint('#bc6a8c', .4, .4, .5))
    for e, f, z0, z1 in ((x - .46, x - .34, 1.02, 2.1), (x + .34, x + .46, 1.02, 2.1), (x - .34, x + .34, 1.96, 2.1)):
        g.box(e, f, d - .02, d + .03, z0, z1, W_)
    g.box(x - .34, x + .34, d, d + .012, 1.02, 1.96, emit('#ffd9a0', 1.2, .92))
    g.ball(x + .38, d - .06, .98, .038, brass(), 9)
    for s in (-1, 1):
        g.tube([(x + s * .52, d + .02, 1.5), (x + s * .52, .42, .0)], .022, wood('#6a5244'), 6)
        _sand(g, x + s * .72, d + .10, 0, 1)
    g.box(x - .40, x + .40, d - .20, d - .07, 0, .02, carpet('#5a6a4a', rough=.95))
    c, C = a + (b - a) * .50, cloth('#4a7a9a')                   # the couch, tarpaulin thrown back
    g.box(c - .95, c + .95, d + .02, d + .72, .10, .40, cloth('#a8503a'))
    g.box(c - .95, c + .95, d + .52, d + .78, .40, .92, cloth('#a8503a'))
    for s in (-1, 1):
        g.box(c + s * .95 - .13, c + s * .95 + .13, d, d + .74, .10, .60, cloth('#9a4634'))
        g.box(c + s * .42 - .40, c + s * .42 + .40, d - .01, d + .52, .40, .52, cloth('#b85a40'))
    g.sheet(lambda p, q: (c + .10 + p * 1.05, d + .80 - q * .10 - .02 * math.sin(p * 14), .98 - .66 * q + .05 * math.sin(p * 9 + q * 3)), 14, 6, C)
    g.sheet(lambda p, q: (c + .10 + p * 1.05, d + .80 + .02 - .30 * q, .99 + .02 * math.sin(p * 12)), 12, 2, C)
    g.box(c - .62, c - .30, d + .34, d + .46, .53, .80, cloth('#ffd05a'))
    t = c + 1.62                                                 # the desk
    if t + .5 < b:
        for e, m in ((-.30, '#c84a3a'), (.24, '#3a6aa8')):
            g.box(t + e - .24, t + e + .24, d, d + .36, 0, .34, paint(m, .4, .3, .5))
            for z in (.08, .2):
                g.box(t + e - .19, t + e + .19, d - .006, d + .002, z, z + .06, flat('#1c1426'))
        g.box(t - .62, t + .60, d - .04, d + .42, .34, .38, wood('#b08a5c'))
        st.boombox(g, t - .26, d + .12, .38, '#d8c8d8')
        g.box(t + .16, t + .40, d + .08, d + .26, .38, .45, paint('#c81e3a', .3, .1, .2))                   # telephone, its cord ends in the air
        g.tube([(t + .15, d + .17, .49), (t + .20, d + .17, .52), (t + .36, d + .17, .52), (t + .41, d + .17, .49)], .024, paint('#c81e3a', .3, .1, .2), 7)
        g.tube([(t + .40, d + .1, .40)] + [(t + .46 + .02 * math.sin(k * 1.6), d - .05 + .02 * math.cos(k * 1.6), .40 - k * .026) for k in range(14)], .006, flat('#c81e3a'), 4)
    k = 0
    x = t + .92
    while x + .18 < b and k < 4:                                 # skateboards against the parapet
        m = ('#3ad8c0', '#ff5fa0', '#ffc83a', '#8a6aff')[k]
        g.slab([(x + .115 * math.cos(t), (.76 if math.sin(t) > 0 else .16) + .115 * math.sin(t)) for t in (e * math.pi / 8 for e in range(16))], -.09, -.06, paint(m, .35, .4, .4))
        for z in (.20, .70):
            for s in (-.08, .08):
                g.lathe([(.035, 0), (.035, -.04), (0, -.04)], x + s, -.10, z, flat('#f0e0c0', .5), 9, 'y')
            g.box(x - .07, x + .07, -.12, -.09, z - .015, z + .015, steel())
        x, k = x + .30, k + 1
    for e in (a + 1.30, b - .10):
        g.tube([(e, .10, 0), (e, .10, 2.35)], .024, steel(), 7)
    g.build()
    card(_paintwords(tuple(boss.split('|')), '#3a2038', 330, 440, _BEB, .10, 3, '#a81e3a', False), a + .62, 1.50, .60, .80, y=d - .004, glow=.0, name='card sharp')
    y = SY(2.30, .06)
    stringlights(K, U(a + 1.30), U(b - .10), y, y, .28, .24, colors, .06, .040, name or _name('office', u0))
    light('POINT', (a + .62, d - .5, 1.6), power * .3, '#ffd9a0', .2)
    light('AREA', ((a + b) / 2 + .5, -.35, 2.0), power, hexmix(colors[0], '#ffd0a0', .55), (b - a) * .6, (math.radians(6), 0, 0), .3)


@_art
def _deckmark(kind='cross', c='#d8cce0', w=300, h=300):
    """paint on the deck: cross, arrow, steps (prints of a running shoe), jump"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 'cross':
        for a, b in (((40, 40), (260, 260)), ((260, 40), (40, 260))):
            d.line((*a, *b), fill=c, width=34)
    elif kind == 'arrow':
        for k in (0, 1, 2):
            x = 26 + k * 88
            d.line((x, 56, x + 78, 150, x, 244), fill=c, width=30, joint='curve')
    elif kind == 'steps':
        for k in range(4):
            x, y = 20 + k * 70, 78 if k % 2 else 178
            d.rounded_rectangle((x, y, x + 34, y + 40), 13, fill=c)
            d.rounded_rectangle((x + 38, y + 4, x + 60, y + 36), 12, fill=c)
            for j in range(3):
                d.line((x + 6 + j * 11, y, x + 6 + j * 11, y + 40), fill=(0, 0, 0, 0), width=4)
    else:
        fo = art2d.fit(d, kind, _BEB, w * .96, h * .96)
        d.text((w / 2, h / 2), kind, font=fo, fill=c, anchor='mm')
    return _wear(im, .42 if kind in ('cross', 'arrow', 'steps') else .20, len(kind))


def takeoff(K, u, y, kind='cross', w=44, h=13, c='#c8bcd4'):
    """runners' paint on the deck, flat and worn: cross (land here), arrow (three chevrons), steps (shoe prints) or any short word; w, h in units as they show on screen"""
    floor_card(_deckmark(kind, c, 300 if len(kind) < 7 or kind == 'arrow' else 600, 300 if len(kind) < 7 else 220), X(u), D(y), w / core.S, h / 8.652, .006, glow=.05)


# ------------------------------------------------------------------------------------------------- more for the alley
def rules(K, u, y, lines_=('NO BLADES', 'NO BATS', 'NO CRYING'), w=2.7, h=1.35, d=0., c='#e8dcc8', first=None):
    """words painted straight on the bricks with a big brush; u, y = middle, w, h in metres"""
    card(_paintwords(tuple(lines_), c, int(w * 260), int(h * 260), _MARK, .26, len(lines_), first), X(u), Z(y, d), w, h, y=d - .010, glow=.20, name='card sharp')


@_art
def _bracket(names, w=560, h=400):
    im = Image.new('RGBA', (w, h), '#26342f')
    d, C = ImageDraw.Draw(im), '#e8f0e0'
    d.text((w / 2, 26), 'WHO GETS THE CUP', font=art2d.font(_MARK, 34), fill='#ffd84a', anchor='mm')
    n, y0, st_ = len(names), 62, (h - 76) / len(names)
    for i, t in enumerate(names):
        y = y0 + st_ * (i + .5)
        fo = art2d.fit(d, t, _MARK, 170, st_ * .74)
        d.text((16, y), t, font=fo, fill=C if i % 2 == 0 else '#9ab0a4', anchor='lm')
        if i % 2:
            d.line((14, y + 2, 16 + d.textlength(t, font=fo), y - 3), fill='#ff6a6a', width=4)
        d.line((196, y, 236, y, 236, y0 + st_ * (i // 2 * 2 + 1)), fill=C, width=4)
    for i in range(n // 2):
        y = y0 + st_ * (i * 2 + 1)
        d.line((236, y, 356, y, 356, y0 + st_ * (i // 2 * 4 + 2)), fill=C, width=4)
        d.text((246, y - 4), names[i * 2], font=art2d.fit(d, names[i * 2], _MARK, 104, st_ * .62), fill=C, anchor='ls')
    for i in range(max(1, n // 4)):
        d.line((356, y0 + st_ * (i * 4 + 2), 430, y0 + st_ * (i * 4 + 2)), fill=C, width=4)
    d.line((430, y0 + st_ * 2, 430, y0 + st_ * 6), fill=C, width=4)
    x, y = 492, y0 + st_ * 4                                     # the place of the winner: a cat's head with a question mark
    d.polygon([(x - 44, y + 6), (x - 42, y - 50), (x - 16, y - 28), (x + 16, y - 28), (x + 42, y - 50), (x + 44, y + 6), (x + 26, y + 38), (x - 26, y + 38)], outline=C, width=4)
    d.text((x, y + 4), '?', font=art2d.font(_MARK, 50), fill='#ffd84a', anchor='mm')
    return im


def bracket(K, u, y, w=2.5, h=1.75, d=0., names=('NEWCOMER', 'LOU TWICE', 'MA', 'BIG SLIPPER', 'THE BAKER', 'GUS B.', 'THE DOG', 'TINY')):
    """chalk board with the ladder of the cup, eight names, half of them crossed out; hangs on a wall or, with d = -.06, on a fence. u, y = middle"""
    g, x, z = G('board'), X(u), Z(y, d)
    for a, b, c, e in ((x - w / 2 - .06, x + w / 2 + .06, z + h / 2, z + h / 2 + .06), (x - w / 2 - .06, x + w / 2 + .06, z - h / 2 - .06, z - h / 2), (x - w / 2 - .06, x - w / 2, z - h / 2, z + h / 2), (x + w / 2, x + w / 2 + .06, z - h / 2, z + h / 2)):
        g.box(a, b, d - .06, d, c, e, wood('#8a5a38'))
    g.box(x - w / 2, x + w / 2, d - .03, d - .004, z - h / 2, z + h / 2, wood('#5a4438'))
    for s in (-1, 1):
        g.tube([(x + s * w * .4, d - .04, z + h / 2 + .05), (x + s * w * .4, d - .02, z + h / 2 + .34)], .010, flat('#c8a878'), 4)
    g.build()
    card(_bracket(tuple(names)), x, z, w, h, y=d - .034, glow=.30, name='card sharp')


def gallery(K, u0, u1, y, who=('townb', 'towna'), sheet='GO MA!', d=0., power=40, name=None):
    """fire-escape landing high on the wall with people who watch the fight and cheer; bed sheet on the rail. y = line of its floor"""
    g, a, b, z, I = G('landing'), X(u0), X(u1), Z(y, d - .9), iron()
    _catwalk(g, a, b, z, d - .95, d - .02, True, I)
    for x in (a + .05, (a + b) / 2, b - .05):
        g.tube([(x, d, z - .75), (x, d - .85, z - .05)], .022, I, 6)
        g.tube([(x, d, z + .92), (x, d - .95, z + .92)], .014, I, 5)
    n = int((b - a) / .14)
    for i in range(n + 1):
        g.tube([(a + (b - a) * i / n, d - .95, z), (a + (b - a) * i / n, d - .95, z + .92)], .008, I, 4)
    _ladder(g, b - .28, d - .60, z, d - .60, z + 4., .40, I)
    g.build()
    for i, cid in enumerate(who):
        x = a + (b - a) * (i + .55) / (len(who) + .35)
        living((name or _name('gallery', u0)) + str(i), cid, x, d - .5 + .08 * i, z + .01, 'victory', 4, 6, wait=[1, 5], glow=.30, dress=3 + i, flip=i % 2 == 0)
    if sheet:
        w, m = min(1.9, (b - a) * .55), a + (b - a) * .42
        p = _bedsheet((sheet,), 520, 210, cat=False, seed=3)
        _clothpic(p, lambda e, f: (m + (e - .5) * w, d - .985 - .02 * math.sin(e * 11), z + .92 - .74 * (1 - f) - .03 * math.sin(e * math.pi)), 20, 4, .24)
    if power:
        light('POINT', ((a + b) / 2, d - .6, z + 2.2), power, '#ffb060', .15)


def alleycat(K, u, y, d=-.10, c='#1c1626', flip=False, eyes='#d8ff6a', name=None):
    """black cat sitting on anything; y = line it sits on, d = depth. Its eyes shine and it blinks"""
    g, x, z, s = G('cat'), X(u), Z(y, d), -1 if flip else 1
    st.cat(g, u, d, z, c, flip)
    g.build()
    with grab() as o:
        q = G('eyes noink')
        for e in (-.030, .030):
            q.ball(x + s * .03 + e, d - .092, z + .345, .015, emit(eyes, 8, 2.6), 7)
        q.build()
    K.flicker(name or _name('cat', u), geo.bounds(o, 2), o, 'blink', period=4.6 + (u % 5) * .3, duty=.94)


def fg_fans(K, at, name='fans', n=2, size=1.4, **k):
    """backs of people who watch from the near side: caps, shoulders, a fist with betting slips; dark, at the lower edge. at = [(x, 392), ...]; size = how much bigger than the fighters"""
    r = R()
    with grab() as o:
        g, d = G('fg fans'), D(at[0][1])
        for i in range(n):
            x, z, c = X(at[0][0]) + (i - (n - 1) / 2) * .78, (1.86, 1.70, 1.94)[i % 3], flat(('#3a3050', '#4a2f48', '#2f3a55')[i % 3], .8)
            g.lathe([(.05, z - .06), (.10, z - .12), (.17, z - .19), (.22, z - .32), (.23, z - .7), (.21, 0)], x, d, 0, c, 16)
            g.ball(x, d, z + .12, .215, flat('#6a4a50', .8), 14, rz=.22)
            for e in (-.215, .215):
                g.ball(x + e, d, z + .10, .045, flat('#6a4a50', .8), 7)
            m = flat(('#8a3a5a', '#3a6a8a', '#7a6a3a')[i % 3], .8)
            g.lathe([(.228, .14), (.222, .24), (.15, .335), (0, .365)], x, d, z, m, 16)
            g.box(x - .10, x + .10, d - .235, d - .21, z + .15, z + .20, flat('#1c1626', .8))          # strap of the cap
            if i == 0:
                g.tube([(x - .19, d, z - .28), (x - .42, d + .05, z - .12), (x - .38, d + .08, z + .26)], [.075, .065, .05], c, 8)
                g.ball(x - .355, d + .08, z + .31, .062, flat('#5a4048', .8), 9)
                for q in range(3):
                    g.box(x - .40 + .035 * q, x - .33 + .035 * q, d + .06 + .01 * q, d + .065 + .01 * q, z + .34, z + .47 - .02 * q, flat('#d8d0c0'))
        cx = X(at[0][0])
        g.v[:] = [(cx + (a - cx) * size, d + (b - d) * size, z * size) for a, b, z in g.v]
        g.build()
    K.front(name, at, o, **{'parallax': 1.28, **k})


# ================================================================================================= contact sheets
def _city(K, top=30, seed=3, k=1.):
    """what stands behind a sheet: night sky and towers (the real rooms have their own layers)"""
    import random
    r = random.Random(seed)
    s = Sh('nightsky')
    z = s.xyz(s.pos())[2]
    nd = s.n('ShaderNodeEmission', {'Color': s.mix(s.smooth(z, -20., -11.), lin('#a8408c'), lin('#141a4c')), 'Strength': .62})
    s.t.links.new(nd.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    g = G('sky noink')
    g.quad(-40, X(K.W) + 40, -40, 20, 70., s.m)
    a = g.build()
    g = G('towers noink')
    for d, n, lo, hi, on in ((52., 16, top - 6, top + 50, .30), (34., 13, top + 24, top + 80, .34)):
        x = -4.
        while x < X(K.W) + 4:
            w = r.uniform(1.6, 4.2)
            g.box(x, x + w, d + r.uniform(0, 5), d + 9, -40, Z(r.uniform(lo, hi), d), windows(r.choice(['#2a2450', '#342452', '#20204a']), '#ffb066', r.choice(['#ff8ad0', '#8ad8ff', '#ffe0a0']), '#14122c', .30, .42, .55, .5, on, 1.1, r.uniform(0, 9)))
            x += w + r.choice([0, 0, .4, 1.2])
    b = g.build()
    for o in (a, b):
        o.visible_diffuse = o.visible_shadow = False


def _parts(K):
    """a sheet shows the parts that move on their own and the foreground as well"""
    for q in K.sprites + K.fg:
        for o in q['objects']:
            o.hide_render = False


def sheet_signs(K):
    _city(K)
    street(K, drains=(120,), steam=((560, 306),))
    f = Face(0, 330, 44, brick('#7a4258', '#5e3048', grime=.9), trim=stone('#a890a8'), frame='#c8b8d0')
    f.cornice()
    f.roof()
    f.done()
    f = Face(330, 640, 58, brick('#6a4a5e', '#523850', grime=.9), trim=stone('#9a8aa8'), frame='#c8b8d0')
    f.cornice()
    f.roof()
    f.done()
    shape(K, 'fish', 60, 92, 1.3)
    shape(K, 'cocktail', 150, 96, 1.5)
    shape(K, 'star', 240, 92, 1.4)
    script(K, 'Cocktails', 150, 140, .46, CYAN, under=MAGENTA)
    script(K, 'Eats', 60, 134, .40, ORANGE, _PAC)
    word(K, 'CLUB', 240, 140, .62, MAGENTA)
    vertical(K, 'HOTEL', 330, 40, 150, 1.0, CYAN, dead=3, border_=MAGENTA, top='star')
    rays(K, 440, 100, 130, 60)
    word(K, 'LUX', 440, 100, .60, CYAN, out=.52)
    arrow(K, 560, 150)
    shape(K, 'dice', 590, 90, 1.1, back='box')
    script(K, 'OPEN', 440, 160, .30, RED, _BEB, back='board')
    border(K, 20, 100, 156, 206)
    lines(K, 336, 634, (70, 73.5), (VIOLET, CYAN))
    word(K, 'BAR', 590, 176, .5, ORANGE, style='bulbs')
    person('towna', X(300), -.4)
    _parts(K)


sheet_signs.light = night
sheet_signs.look = LOOK


def sheet_cinema(K):
    _city(K, 44)
    street(K, drains=(90, 560))
    cinema(K, 110, 530, 50)
    f = _front(0, 110, 70, _wall(1))
    _upper(f, 150)
    f.done()
    f = _front(530, 640, 62, _wall(2))
    _upper(f, 150)
    f.done()
    person('towna', X(60), -.4)
    _parts(K)


sheet_cinema.light = night
sheet_cinema.look = LOOK


def sheet_food(K):
    _city(K, 50, 5)
    street(K, drains=(330,), steam=((250, 300),))
    pizza(K, 0, 190, 66)
    f = _front(190, 390, 52, _wall(1))
    _upper(f, 152, head='stone')
    f.done()
    kiosk(K, 290)
    noodles(K, 390, 560, 74)
    f = _front(560, 640, 60, _wall(0))
    _upper(f, 150)
    f.done()
    person('towna', X(225), -.4)
    _parts(K)


sheet_food.light = night
sheet_food.look = LOOK


def sheet_shops(K):
    _city(K, 50, 6)
    street(K, drains=(160, 470), dashes=True)
    tvshop(K, 0, 160, 58)
    pharmacy(K, 160, 360, 70)
    pawn(K, 360, 500, 54)
    records(K, 500, 640, 66)
    person('towna', X(150), -.4)
    _parts(K)


sheet_shops.light = night
sheet_shops.look = LOOK


def sheet_nightlife(K):
    _city(K, 50, 8)
    street(K, drains=(200,), steam=((420, 290),))
    lounge(K, 0, 220, 60)
    tattoo(K, 220, 360, 72)
    hotel(K, 360, 640, 46)
    person('towna', X(236), -.4)
    _parts(K)


sheet_nightlife.light = night
sheet_nightlife.look = LOOK


def sheet_arcade(K):
    _city(K, 50, 9)
    street(K, drains=(80, 420), steam=((380, 300),))
    closed(K, 0, 200, 52)
    arcade(K, 200, 520, 40)
    flats(K, 520, 640, 60, 'bills')
    person('towna', X(214), -.4)
    _parts(K)


sheet_arcade.light = night
sheet_arcade.look = LOOK


def sheet_alley(K):
    _city(K, 60, 4)
    st.floor(K, wetroad('#38334a', .30, .40), z=st.ROAD)
    st.floor(K, wettar('#3a3450', .34, .3), 0, 640, 60, 220, 0.)
    fL = _front(0, 200, 6, _wall(2), cornice=False)
    fL.done()
    fR = _front(440, 640, 6, _wall(4), cornice=False)
    fR.done()
    signback(K, 'STARLIGHT', 320, 74, .80, YELLOW, d=3.9, width=7., walk=False, ladder=0, power=0, haze=.2, name='farsign')
    crowd(K, 200, 440)
    fence(K, 198, 442, 60, holes=((250, 196, .24),))
    banner(K, 320, 106, 6.4, 1.35)
    ringlights(K, 180, 460, 16)
    ringfloor(K, 320, 302)
    gallery(K, 10, 112, 96)
    hoop(K, 152, 116)
    fan(K, 24, 132)
    champions(K, 160, 172, 4)
    kitchenyard(K, 60)
    rules(K, 506, 62)
    bracket(K, 596, 92)
    timekeeper(K, 476)
    oddsboard(K, 526)
    backdoor(K, 588)
    alleycat(K, 446, 217, -.3)
    fg_fans(K, [(96, 392)])
    stringlights(K, 0, 200, 40, 30, .8, colors=('#ffd890', MAGENTA, CYAN))
    person('towna', X(250), -2.4, st.ROAD)
    _parts(K)


sheet_alley.light = night
sheet_alley.look = LOOK


def sheet_roof(K):
    _city(K, 70, 11)
    rooftop(K, cuts=((8, 28),), puddles=[(150, 262, 70, 11), (330, 238, 66, 9), (470, 300, 84, 13), (580, 252, 50, 8)])
    firehead(K, 18, label='ARCADE|ALLEY')
    chimneyrow(K, 78, 120)
    stairhut(K, 176)
    watertower(K, 268)
    roofpipes(K, 226, 312)
    skylight(K, 362)
    nextroof(K, 404, 474, 146, who='townb', crown=('tank', 'dish'))
    roofgap(K, 470, 564)
    nextroof(K, 560, 640, 158, crown=('vent', 'aerial'), lit=.4)
    aerials(K, 296, 338, 4)
    bigdish(K, 612)
    takeoff(K, 420, 262, 'arrow', 60, 12)
    takeoff(K, 520, 262)
    person('towna', X(236), D(238))
    _parts(K)


sheet_roof.light = night
sheet_roof.look = LOOK


def sheet_roofsigns(K):
    _city(K, 80, 12)
    rooftop(K, puddles=[(120, 258, 90, 12), (400, 246, 80, 10), (520, 288, 90, 14)])
    signback(K, 'STARLIGHT', 158, 74, 1.55, YELLOW, sub='ARCADE', c2=MAGENTA, width=9.4, dead=(5,))
    fizzboard(K, 356, 596, 40, 108)
    person('towna', X(330), D(236))
    _parts(K)


sheet_roofsigns.light = night
sheet_roofsigns.look = LOOK


def sheet_roofgarden(K):
    _city(K, 70, 13)
    rooftop(K, puddles=[(90, 250, 60, 9), (300, 280, 90, 13), (560, 256, 70, 10)])
    pigeonloft(K, 62)
    roofgarden(K, 126, 316)
    washline(K, 326, 430, 146, 5)
    roofoffice(K, 442, 634)
    signback(K, 'HOTEL', 380, 74, 1.1, CYAN, d=1.6, walk=False, ladder=0, sub='ARDENT', c2=MAGENTA)
    takeoff(K, 520, 290, 'JUMP!', 70, 18)
    takeoff(K, 440, 300, 'steps', 56, 16)
    person('towna', X(340), D(240))
    _parts(K)


sheet_roofgarden.light = night
sheet_roofgarden.look = LOOK
