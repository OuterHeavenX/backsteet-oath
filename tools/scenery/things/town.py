"""Single things of the side jobs uptown and of Velvet Street (make.py thing town [names]): jobs_town_things.gd, soup_trolley.gd, velvet_things.gd.

van            SWIFT & SON(S), WE MOVE YOU; inside the open door it says how. Frames = what is still inside: 0 all of it, 1, 2, 3 the piano, 4 blankets and the cat
van_ramp       its ramp, a picture of its own because people walk in front of it and behind it
load           what one person carries, the foot of the picture is between his hands: chair, box, cage, lamp, case, rug, clock, cactus, fish
piano_dolly    Mr. Osei's upright: one key gone, never in tune, never dropped
moved, moved_bike   what stands on the pavement until the street has got used to it
heap, number, hopscotch   two hundred yards of brass, and what becomes of it (number: 12 frames, 2 to 24)
lamp_goose, _fringe, _reader, _bottle   four windows with Odette's lamps in them, exactly over the windows of the room; 0 dark, 1 lit
table, cake_lemon, soup_bowl, mop, mops_twelve, soup_spoon   supper for the people who mop up after dinner
trolley_*, tipped_*, soup_ladle, soup_spill   Mags's soup: 4 frames while the wheels turn; on its side 0 to the right, 1 to the left
door_twelve    the plum door from a hand's breadth to wide open; car_gate  the folding gate, 8 frames; cloche  12 frames of a tumble
spout          a jet of the fountain, 4 frames; golf_ball  8 frames of rolling"""
import contextlib
import math
import os
import random

import bpy
from mathutils import Matrix
from PIL import Image, ImageDraw, ImageFont

from kit import inside as ins
from kit import marble as ms
from kit import street as st
from kit import vehicles as vh
from kit.arch import *
from rooms import up_velvet as rv
from scn import core, geo
from scn.all import *

MARK, SLAB, BEB, INK = 'PermanentMarker-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'BebasNeue-Regular.ttf', '#2a2028'
CREAM_, RED_, PLUM_ = '#efe2c2', '#c0402e', '#7a2c5c'
ux, uz = (lambda n: n / 28.), (lambda n: n / 26.63)                     # units across, units up -> metres
T = lambda x, y=0., z=0.: Matrix.Translation((x, y, z))
turn = lambda deg, axis='Z': Matrix.Rotation(math.radians(deg), 4, axis)


@contextlib.contextmanager
def moved(M):
    """everything built inside is carried along by the matrix M"""
    with grab() as o:
        yield o
    bpy.context.view_layer.update()
    for q in o:
        q.matrix_world = M @ q.matrix_world


@contextlib.contextmanager
def swap(mod, **k):
    old = {n: getattr(mod, n) for n in k}
    for n, v in k.items():
        setattr(mod, n, v)
    try:
        yield
    finally:
        for n, v in old.items():
            setattr(mod, n, v)


def words(t, x, y, z, h, c=INK, font=MARK, w=None, rot=0., yaw=0.):
    """flat lettering that faces the viewer, h high and (if given) w wide; yaw turns it about the upright axis"""
    o = text(t, x, z, h, flat(c, .6) if isinstance(c, str) else c, font, y=y, ext=.0015, bev=0., name='words sharp flat', rot=rot)
    if w:
        bpy.context.view_layer.update()
        o.scale = (w / max(o.dimensions.x, 1e-3), 1, 1)
    o.rotation_euler[2] = yaw
    return o


# ================================================================================================= furniture of people who have lived somewhere
def carton(g, x, y, z, w, d, h, rows=(), c='#c8965c', ink=INK, tape=True, size=1.):
    """cardboard box, front left corner at x, y; rows = what somebody has written on it"""
    m = wood(c, .85, .9, .3, .1)
    g.box(x, x + w, y, y + d, z, z + h, m, top=wood(shade(c, .10), .85, .9, .3, .1))
    if tape:
        t = flat('#ead8a6', .5)
        g.box(x + w * .5 - .03, x + w * .5 + .03, y - .003, y + d, z + h, z + h + .004, t)
        g.box(x + w * .5 - .03, x + w * .5 + .03, y - .004, y, z + h * .82, z + h + .004, t)
    n = len(rows)
    for i, r in enumerate(rows):
        hh = h * .60 / n * size
        words(r, x + w / 2, y - .007, z + h * .42 + (n - 1 - 2 * i) * hh * .62, hh * .86, ink, w=min(w * .86, len(r) * hh * .66), rot=.03 * (-1) ** i)


def chair(g, x, y, z, c='#9a5a34', cushion='#d84a3c', odd='#e0c890'):
    """kitchen chair; one leg has been replaced by somebody who had other wood"""
    m = wood(c, .5, .5, .3, along='z')
    for i, (sx, sy) in enumerate(((-.19, .02), (.19, .02), (-.19, .36), (.19, .36))):
        g.tube([(x + sx * 1.12, y + sy, z), (x + sx * 1.04, y + sy, z + .22), (x + sx, y + sy, z + .45)], [.017, .026, .022], wood(odd, .5, .5, .2, along='z') if i == 1 else m, 8)
    g.tube([(x - .19, y + .02, z + .17), (x + .19, y + .02, z + .17)], .013, m, 6)
    g.box(x - .235, x + .235, y - .03, y + .40, z + .44, z + .485, m)
    for sx in (-.2, .2):
        g.tube([(x + sx, y + .38, z + .46), (x + sx * 1.04, y + .43, z + .96)], .022, m, 8)
        g.ball(x + sx * 1.04, y + .43, z + .975, .028, m, 8)
    for q, h in ((.62, .05), (.76, .05), (.88, .09)):
        g.box(x - .19, x + .19, y + .40, y + .42, z + q, z + q + h, m)
    if cushion:
        g.ball(x, y + .17, z + .505, .20, cloth(cushion, '#f4e8d0', .07), 18, rz=.045, ry=.18)


def carpet(g, x, y, z, L, r, c='#b8403c', c2='#f0dcb0', axis=(1., 0., 0.), tag=''):
    """a rolled carpet from (x, y, z) along axis, the end that shows its rings first"""
    n = Vector(axis).normalized()
    a, m = Vector((x, y, z)), [cloth(c), cloth(c2), cloth('#3a5a8a')]
    q = [0., .06, .10, .14, .34, .38, .42, .60, .64, .68, .86, .90, .94, 1.]
    for i in range(len(q) - 1):
        k = 0 if i % 3 == 0 else 1 if i % 3 == 1 else 2
        g.tube([tuple(a + n * L * q[i]), tuple(a + n * L * q[i + 1])], r * (1. if k == 0 else 1.012), m[k], 22, i in (0, len(q) - 2))
    for i in range(5):                                                  # the spiral on its end
        rr = r * (.96 - i * .19)
        g.tube([tuple(a - n * (.004 + i * .003)), tuple(a - n * (.012 + i * .003))], rr, m[1 if i % 2 == 0 else 0], 20)
    for t in (.22, .78):                                                # string
        p = a + n * L * t
        s = n.orthogonal().normalized()
        w = n.cross(s)
        g.tube([tuple(p + (s * math.cos(k * .3307) + w * math.sin(k * .3307)) * r * 1.03) for k in range(20)], .010, flat('#f4ead0'), 5)


def standard_lamp(g, x, y, z, h=1.2, c='#3f8a62', shade_h=.34, r=.23, lit=False):
    b = ms.gilt()
    g.lathe([(0, 0), (.15, 0), (.155, .02), (.10, .045), (.03, .06), (.02, .10), (.018, h * .4), (.034, h * .43), (.018, h * .46), (.016, h - shade_h)], x, y, z, b, 16)
    m = emit(c, 2.2, 1.4) if lit else cloth(c, shade(c, .18), .05)
    g.lathe([(r, h - shade_h), (r * .94, h - shade_h * .8), (r * .52, h), (r * .50, h)], x, y, z, m, 22)
    for i in range(22):
        t = i * math.pi / 11
        g.tube([(x + r * math.cos(t), y + r * math.sin(t), z + h - shade_h), (x + r * 1.02 * math.cos(t), y + r * 1.02 * math.sin(t), z + h - shade_h - .055)], .009, flat('#f0c860'), 4)


def cactus(g, x, y, z, k=1., hat=True):
    """he has had a hat for eleven winters"""
    m, d = flat('#3f8f58', .7), flat('#f4f0c8', .7)
    g.lathe([(.085, 0), (.12, .19), (.135, .19), (.135, .235), (.115, .235), (.11, .20), (0, .20)], x, y, z, flat('#c8643a', .8), 18)

    def arm(pts, r):
        g.tube(pts, r, m, 12)
        g.ball(*pts[-1], r[-1] if isinstance(r, list) else r, m, 12)
        for a, b in zip(pts, pts[1:]):
            for j in range(4):
                for s in (-.6, .1, .75):
                    q = Vector(a).lerp(Vector(b), (j + .5) / 4)
                    rr = r[0] if isinstance(r, list) else r
                    g.ball(q.x + rr * .95 * math.sin(s), q.y - rr * .95 * math.cos(s), q.z, .009, d, 5)
    arm([(x, y, z + .18), (x, y, z + .42 * k), (x + .01, y, z + .74 * k)], [.085, .095, .08])
    arm([(x + .08, y, z + .40 * k), (x + .19, y, z + .43 * k), (x + .20, y, z + .62 * k)], .045)
    arm([(x - .07, y, z + .50 * k), (x - .17, y, z + .53 * k), (x - .18, y, z + .66 * k)], .04)
    if hat:
        h = z + .76 * k
        g.lathe([(.098, 0), (.10, .035), (.092, .04), (.075, .10), (.035, .135), (0, .14)], x + .01, y, h, cloth(PLUM_, '#c86a9a', .03), 18)
        g.lathe([(.104, -.005), (.108, .035), (.094, .04)], x + .01, y, h, cloth('#f0d8b0'), 18)
        g.ball(x + .01, y, h + .16, .035, cloth('#f0d8b0'), 10)


def suitcase(g, x, y, z, w=.60, h=.38, d=.17, c='#a85a34'):
    m, e = flat(c, .55), flat(shade(c, -.35), .5)
    g.box(x - w / 2, x + w / 2, y, y + d, z, z + h, m)
    for q in (-1, 1):
        for zz in (z, z + h - .07):
            a = x + q * w / 2
            g.box(min(a, a - q * .07), max(a, a - q * .07), y - .008, y + d + .008, zz - .004, zz + .074, e)
        g.box(x + q * .15 - .02, x + q * .15 + .02, y - .012, y + d, z - .002, z + h + .006, e)
        g.box(x + q * .15 - .03, x + q * .15 + .03, y - .020, y - .010, z + h * .62, z + h * .76, ms.gilt())
    g.box(x - w / 2, x + w / 2, y - .006, y, z + h * .70, z + h * .73, e)
    g.tube([(x - .09, y + d / 2, z + h), (x - .08, y + d / 2, z + h + .07), (x + .08, y + d / 2, z + h + .07), (x + .09, y + d / 2, z + h)], .016, e, 8)
    for cx, cz, r, k in ((-.23, .13, .055, '#e8c24a'), (.03, .11, .062, '#4a9ab0'), (.235, .20, .048, '#e86a5a')):
        g.lathe([(r, 0), (0, 0)], x + cx, y - .010, z + cz, flat(k, .5), 16, 'y')
        g.lathe([(r * .55, 0), (0, 0)], x + cx, y - .013, z + cz, flat('#f8f0dc', .5), 14, 'y')
    s = G('sleeve')                                                     # a sleeve that wanted to come too
    s.sheet(lambda a, b: (x + .20 + .11 * a + .03 * math.sin(b * 5), y - .02 - .03 * math.sin(a * 6), z + h * .71 - .26 * b), 8, 10, cloth('#f4f0e4', '#5a88c8', .05))
    s.build()


def birdcage(g, x, y, z, r=.20, h=.42):
    b = ms.gilt()
    g.lathe([(0, 0), (r * 1.08, 0), (r * 1.10, .03), (r, .055), (0, .055)], x, y, z, b, 22)
    top = z + .055 + h * .55
    for i in range(12):
        t = i * math.pi / 6 + .2
        g.tube([(x + r * math.cos(t), y + r * math.sin(t), z + .05), (x + r * math.cos(t), y + r * math.sin(t), top)]
               + [(x + r * math.cos(a) * math.cos(t), y + r * math.cos(a) * math.sin(t), top + h * .45 * math.sin(a)) for a in (.4, .8, 1.2, 1.55)], .0075, b, 5)
    for q in (.45, 1.):
        g.tube([(x + r * 1.01 * math.cos(k * .3307), y + r * 1.01 * math.sin(k * .3307), z + .055 + h * .55 * q) for k in range(20)], .008, b, 5)
    e = top + h * .45
    g.ring(x, 0, e + .045, .030, .045, y - .008, y + .008, b, 16)
    g.tube([(x - .10, y, z + .24), (x + .10, y, z + .24)], .009, wood('#8a5a3a'), 6)
    c, o = flat('#ffd83a', .7), flat('#f08a28', .6)                     # the bird travels outside: she has seen the driver
    bx, bz = x - .13, e + .02
    g.ball(bx, y - .06, bz, .070, c, 14, rz=.055)
    g.ball(bx - .055, y - .07, bz + .062, .045, c, 12)
    g.lathe([(.016, 0), (0, .045)], bx - .135, y - .07, bz + .06, o, 8, 'x')
    g.ball(bx - .075, y - .11, bz + .075, .010, flat('#1c1820', .3), 6)
    g.slab([(bx + .04, bz - .02), (bx + .16, bz - .06), (bx + .15, bz - .02), (bx + .05, bz + .03)], y - .07, y - .05, flat('#f0b828', .7))


def cuckoo(g, x, y, z):
    """a cuckoo clock that has been shaken: the bird will not go in again"""
    m, k = wood('#8a4a2a', .5, .5, .3), wood('#5a2e1e', .5, .5, .3)
    g.box(x - .17, x + .17, y, y + .14, z, z + .28, m)
    g.slab([(x - .17, z + .28), (x + .17, z + .28), (x, z + .44)], y, y + .14, m)
    for s in (-1, 1):
        q = [(x, z + .47), (x, z + .52), (x + s * .27, z + .255), (x + s * .245, z + .225)]
        g.slab(q if s < 0 else q[::-1], y - .05, y + .16, k)
    g.lathe([(.105, 0), (.105, -.012), (0, -.012)], x, y, z + .13, flat('#f6ecd4', .5), 24, 'y')
    for i in range(12):
        t = i * math.pi / 6
        g.box(x + .083 * math.sin(t) - .006, x + .083 * math.sin(t) + .006, y - .018, y - .012, z + .13 + .083 * math.cos(t) - .010, z + .13 + .083 * math.cos(t) + .010, flat(INK))
    for a, L, w in ((2.09, .055, .010), (0., .080, .007)):              # four o'clock, whenever you look
        g.rod((x, y - .022, z + .13), (x + L * math.sin(a), y - .022, z + .13 + L * math.cos(a)), w, flat(INK), 5)
    g.box(x - .045, x + .045, y - .006, y, z + .29, z + .375, flat('#1c1218'))
    pts = [(x + .03 * math.sin(i * 1.5), y - .02 - i * .016, z + .325 + .012 * math.cos(i * 1.5)) for i in range(9)]
    g.tube(pts, .007, steel(), 5)
    bx, by, bz = x + .02, y - .17, z + .335
    g.ball(bx, by, bz, .042, flat('#4aa0d0', .6), 12)
    g.ball(bx + .012, by - .035, bz + .012, .010, flat('#ffffff', .5), 6)
    g.lathe([(.013, 0), (0, .05)], bx + .035, by - .01, bz, flat('#f0a030', .6), 7, 'x')
    for s, L in ((-1, .20), (1, .12)):                                  # two pine cones for weights, a pendulum
        g.tube([(x + s * .07, y + .05, z), (x + s * .07, y + .05, z - L)], .005, ms.gilt(), 4)
        g.lathe([(0, 0), (.022, .015), (.028, .05), (.012, .10), (0, .10)], x + s * .07, y + .05, z - L - .10, wood('#6a4028'), 10)
    g.tube([(x, y + .03, z), (x + .03, y + .03, z - .13)], .006, ms.gilt(), 4)
    g.lathe([(.035, 0), (.035, -.012), (0, -.012)], x + .032, y + .03, z - .15, ms.gilt(), 14, 'y')


def fishbowl(g, x, y, z):
    """nobody has told him anything"""
    w = flat('#9adcec', .25, .5)
    g.lathe([(.12, 0), (.19, .05), (.225, .13), (.215, .20), (0, .20)], x, y + .05, z, w, 26)
    g.lathe([(.215, .20), (.17, .29), (.155, .31), (.185, .335), (.178, .345), (.146, .315)], x, y + .05, z, flat('#dff4fa', .15, .7), 26)
    fy = y - .185
    o = flat('#ff7a1e', .5)
    g.ball(x + .01, fy, z + .125, .068, o, 14, rz=.045, ry=.03)
    g.poly([(x + .065, fy, z + .125), (x + .135, fy, z + .17), (x + .115, fy, z + .125), (x + .135, fy, z + .08)], o)
    g.ball(x - .034, fy - .028, z + .14, .017, flat('#ffffff', .4), 9)
    g.ball(x - .039, fy - .044, z + .14, .009, flat('#181420', .3), 7)
    for a, b, r in ((-.08, .17, .010), (-.095, .185, .007)):
        g.ball(x + a, fy + .02, z + b, r, flat('#f4fdff', .2), 6)
    for i in range(12):
        g.ball(x - .11 + i * .02, y - .15 + .02 * abs(i - 5.5) / 3, z + .035, .016, flat(('#e8c890', '#c89a6a', '#f0e0c0')[i % 3]), 6)
    for a in range(4):
        g.ball(x - .17 + a * .11, y - .02 - a % 2 * .1, z + .345 + .03 * (a % 2), .013, w, 6)      # it has slopped over


KINDS = ('chair', 'box', 'cage', 'lamp', 'case', 'rug', 'clock', 'cactus', 'fish')


def load(K, i):
    """what one person carries; 0, 0 is between the hands, at the height of the elbows"""
    x, y, g = X(K.u), D(K.y), G('load')
    kind = KINDS[i]
    if kind == 'chair':
        chair(g, x, y - .15, -.38)
    elif kind == 'box':
        carton(g, x - .30, y - .15, -.20, .60, .34, .44, ('KITCHEN', '(MOSTLY)'))
        g.tube([(x + .10, y, .22), (x + .17, y, .44)], .014, wood('#d8a868'), 7)
        g.ball(x + .18, y, .50, .045, wood('#d8a868'), 12, rz=.06, ry=.02)
        g.tube([(x - .16, y + .02, .22), (x - .21, y + .02, .38), (x - .22, y + .02, .48)], .022, flat('#26222c', .5), 8)
        g.lathe([(.075, 0), (.085, .07), (.075, .07)], x - .02, y + .02, .22, flat('#4a90b8', .3), 16)
    elif kind == 'cage':
        birdcage(g, x, y, -.24)
    elif kind == 'lamp':
        standard_lamp(g, x, y, -.36, 1.26)
    elif kind == 'case':
        suitcase(g, x, y - .08, -.16)
    elif kind == 'rug':
        a = math.radians(28)
        carpet(g, x + .47, y - .30, .04, 1.08, .135, axis=(-math.cos(a), math.sin(a), 0))
        g.box(x - .10, x + .20, y - .325, y - .32, -.17, -.05, flat('#f6eeda', .7))
        g.tube([(x + .05, y - .27, -.03), (x + .05, y - .325, -.06)], .006, flat('#f4ead0'), 4)
        words('STAIN DOWN', x + .05, y - .33, -.11, .055, '#a83028', w=.26)
    elif kind == 'clock':
        cuckoo(g, x, y - .08, -.10)
    elif kind == 'cactus':
        cactus(g, x, y, -.22, 1.05)
    elif kind == 'fish':
        fishbowl(g, x, y - .05, -.14)
    g.build()


# ================================================================================================= velvet3: the van
VAN_K, VAN_T = .95, 25.                                                 # its size, and how many degrees it stands askew
L_, H_, Z0 = 3.05, 2.05, 1.02                                           # the box: length, height, floor
CAB = -.45 + L_ / 2                                                     # where box_truck lets the cab begin
A0, A1, W_ = CAB - .10 - L_, CAB - .10, 2.2                             # tail, front and width of the box


def van_place(K):
    """from the van's own space (metres round X(K.u), D(K.y)) into the street: its near tail corner stands 56 units left of the foot"""
    ox, oy = X(K.u), D(K.y)
    return T(X(K.u - 56), D(K.y) + .06) @ turn(VAN_T) @ Matrix.Scale(VAN_K, 4) @ T(-(ox + A0), -(oy - .17))


def livery():
    """SWIFT & SON; the last S has left the firm and the paint shows it. A snail in a hurry, his own house on his back"""
    f = os.path.join(core.CACHE, 'thing_town_livery_3.png')
    if os.path.exists(f):
        return f
    W, H = 1360, 1240
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def put(t, font, box, c, sh=None, off=12):
        q = ImageFont.truetype(geo.font_path(font), 300)
        a = q.getbbox(t)
        for k, col in (((off, sh),) if sh else ()) + ((0, c),):
            m = Image.new('L', (a[2] - a[0], a[3] - a[1]), 0)
            ImageDraw.Draw(m).text((-a[0], -a[1]), t, 255, q)
            m = m.resize((int(box[2] - box[0]), int(box[3] - box[1])), Image.LANCZOS)
            im.paste(Image.new('RGBA', m.size, col), (int(box[0]) + k, int(box[1]) + k), m)
    dk = '#4a1a1c'
    put('SWIFT', SLAB, (40, 30, 1300, 400), '#c8372a', dk, 16)
    put('& SON', SLAB, (40, 432, 800, 598), '#2c5a9a', '#1a2848', 10)
    put('S', SLAB, (822, 432, 950, 598), '#cdb98c')                     # he plays the trombone now
    d = ImageDraw.Draw(im)
    ln = lambda p, c, w: d.line([tuple(q) for q in p], fill=c, width=w, joint='curve')
    # the snail
    d.polygon([(250, 1010), (330, 960), (930, 960), (1010, 850), (1040, 760), (1120, 730), (1190, 770), (1190, 850), (1130, 920), (1080, 1010), (1000, 1040), (240, 1040)], fill='#e8b050', outline=dk, width=12)
    for x0, x1 in ((1100, 1090), (1160, 1190)):
        ln(((x0, 745), (x1, 640)), dk, 14)
        d.ellipse((x1 - 34, 600, x1 + 34, 668), fill='#fffdf4', outline=dk, width=10)
        d.ellipse((x1 + 2, 622, x1 + 24, 648), fill=dk)
    ln(((1130, 850), (1160, 862), (1186, 846)), dk, 10)
    d.polygon([(430, 960), (430, 770), (400, 770), (640, 640), (880, 770), (850, 770), (850, 960)], fill='#c8372a', outline=dk, width=12)
    d.polygon([(385, 775), (640, 615), (895, 775), (840, 775), (640, 665), (440, 775)], fill='#2c5a9a', outline=dk, width=8)
    d.rectangle((735, 610, 790, 700), fill='#e8dcc0', outline=dk, width=8)
    pts = [(640 + (120 - k * 1.5) * math.cos(k * .22), 868 + (78 - k * 1.0) * math.sin(k * .22)) for k in range(76)]
    ln(pts, '#f4e2b8', 18)
    for k, q in enumerate((790, 870, 950)):
        ln(((60 + k * 30, q), (340 - k * 40, q)), '#2c5a9a', 14)
    put('WE MOVE YOU', BEB, (40, 1070, 1310, 1215), dk)
    r = random.Random(8)
    for _ in range(34):                                                 # forty years of lamp posts
        x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(60, 330)
        d.line((x, y, x + q, y + r.uniform(-14, 14)), fill=(0, 0, 0, 0), width=r.choice((3, 4, 6)))
    im.resize((W // 2, H // 2), Image.LANCZOS).save(f)
    return f


def hold(v, a0, a1, z0, z1, c, art=None, dirt=.35, **k):
    """stands in for kit.vehicles._boxbody: the same box, but hollow and open at the tail, a corner that has met a low bridge"""
    g, W, b, H = v.g, W_, -.10, z1 - z0
    m, inn, al = paint(CREAM_, .45, .30, .55), wood('#a87a50', .6, .7, .5), metal('#a8acb4', .4, .15, .55)
    g.slab([(a0, z0), (a1, z0), (a1, z1 - .34), (a1 - .10, z1 - .15), (a1 - .24, z1 - .11), (a1 - .30, z1), (a0, z1)], b, b + .04, m)
    g.box(a0, a1, b + .04, b + .05, z0, z1 - .35, inn)
    g.box(a0, a1, W - .04, W, z0, z1, m)
    g.box(a0, a1, W - .06, W - .04, z0, z1, inn)
    g.box(a1 - .05, a1, b + .05, W - .05, z0, z1 - .35, m)
    g.box(a0, a1 - .30, b, W, z1, z1 + .035, metal('#b8b4a8', .6, .2, .7, .3))
    g.poly([(a1 - .30, b, z1 + .03), (a1, b, z1 - .34), (a1, W, z1 - .02), (a1 - .30, W, z1 + .03)], metal('#a8a498', .6, .3, .7, .3))
    g.box(a0, a1, b, W, z0 - .07, z0, al, top=wood('#8a6444', .5, .8, .7))
    for z in (z0 - .03, z1 - .09):                                      # edges and rivets
        g.box(a0 - .02, a1 + .02 - (.34 if z > z0 else 0), b - .022, b, z, z + .11, al)
    for a in (a0, a1 - .07):
        g.box(a - .012, a + .082, b - .026, b, z0, z1 - (.05 if a < 0 else .38), al)
    for i in range(int(H / .16)):
        g.box(a0 + .02, a0 + .045, b - .032, b - .026, z0 + .1 + i * .16, z0 + .125 + i * .16, al)
    g.box(a0 + 1.10, a1, b - .010, b, z0 + .10, z0 + .24, paint(RED_, .4, .4, .5))
    q = flat('#c8ccd4', .5)                                             # tape over what the bridge has left
    for r_, x_, z_ in ((.7, a1 - .22, z1 - .24), (-.6, a1 - .20, z1 - .25), (.1, a1 - .20, z1 - .32)):
        n = len(g.v)
        g.box(-.19, .19, b - .014 - abs(r_) * .004, b - .010, -.03, .03, q)
        c_, s_ = math.cos(r_), math.sin(r_)
        g.v[n:] = [(x_ + p[0] * c_ - p[2] * s_, p[1], z_ + p[0] * s_ + p[2] * c_) for p in g.v[n:]]
    v.text('BRIDGES 3, US 0', a1 - .40, z1 - .20 - .14, .062, '#6a5040', MARK, b=b - .012, w=.44)
    v.card(livery(), a0 + 2.03, z0 + 1.10, 1.74, 1.58, b=b, out=.010, rough=.55)
    for a, col in ((a1 - .12, '#e8962e'), (a0 + 1.5, '#e8962e'), (a0 + .12, '#c8281e')):
        g.box(a - .06, a + .06, b - .035, b - .02, z0 + .0, z0 + .045, flat(col, .3, .6))
    # the near door, folded back along the side: what the firm means by it
    p, o = b - .05, wood('#d0a468', .4, .7, .4, .7, along='z')
    g.box(a0 + .03, a0 + 1.07, p - .045, p, z0 + .02, z1 - .05, o)
    for zz in (z0 + .06, z1 - .17):
        g.box(a0 + .03, a0 + 1.07, p - .060, p - .045, zz, zz + .08, paint(RED_, .5, .4, .5))
    for zz in (z0 + .22, z0 + 1.0, z1 - .34):
        g.box(a0 - .03, a0 + .10, p - .055, p + .02, zz, zz + .07, iron())
    g.box(a0 + .93, a0 + 1.0, p - .10, p - .06, z0 + .56, z0 + .74, steel())
    for t, z, h in (('WHETHER', 1.60, .23), ('YOU LIKE', 1.27, .23), ('IT OR NOT', .94, .23)):
        v.text(t, a0 + .55, z0 + z, h, '#8a2418', SLAB, b=p - .045, w=.88)
    v.text('PIANOS: IIII I', a0 + .45, z0 + .58, .085, '#4a3428', MARK, b=p - .046, w=.60)
    v.text('DROPPED: IIII', a0 + .45, z0 + .42, .085, '#4a3428', MARK, b=p - .046, w=.56)


def van_load(K, i, ox, oy):
    """what is still inside, seen through the open tail; what stands in front goes first"""
    g, z = G('van load'), Z0 + .005
    P = lambda a, b: (ox + A0 + a, oy + b)
    bulb = P(.55, 1.0)
    g.lathe([(.05, 0), (.02, .05), (.02, .09)], *bulb, Z0 + H_ - .10, iron(), 10)
    g.ball(*bulb, Z0 + H_ - .13, .045, emit('#ffe0a0', 16, 4.), 10)
    light('POINT', (bulb[0] - .1, bulb[1] - .35, Z0 + H_ - .30), 46, '#ffcf8a', .10)
    for k in range(4):                                                  # rails along the far wall, straps on them
        g.box(ox + A0 + .02, ox + A0 + 1.6, oy + W_ - .09, oy + W_ - .06, z + .35 + k * .42, z + .42 + k * .42, wood('#e0b878', .4, .7, .3))
    for a, c, L in ((.18, '#e8a030', .75), (.42, '#4a8ad0', .55)):
        g.tube([(P(a, 0)[0], oy + W_ - .11, z + 1.60), (P(a + .02, 0)[0], oy + W_ - .13, z + 1.6 - L * .6), (P(a - .03, 0)[0], oy + W_ - .12, z + 1.60 - L)], .024, cloth(c), 6)
    if i == 4:                                                          # empty. Nearly
        q = cloth('#6a86b8', '#9ab0d8', .09)
        for k in range(4):
            x, y = P(.12, 1.25)
            g.box(x + .01 * k, x + .72 - .02 * k, y, y + .55, z + k * .085, z + .08 + k * .085, q if k % 2 == 0 else cloth('#b85a4a'))
        x, y = P(.42, 1.42)
        ins._cat(g, x, y, z + .34, '#e08a34', 1.55)
        x, y = P(.10, .72)
        g.ball(x + .06, y, z + .05, .10, cloth('#c84a6a'), 12, rz=.05, ry=.06)       # one slipper
    if i <= 3:                                                          # the piano: last in, last out
        x, y = P(.10, 1.42)
        m, k = paint('#7a3626', .3, .2, .3), flat('#fbf4e4', .3)
        g.box(x, x + 1.45, y + .22, y + .62, z + .08, z + 1.30, m)
        g.box(x - .03, x + 1.48, y + .16, y + .64, z + 1.30, z + 1.345, m)
        g.box(x, x + 1.45, y - .02, y + .24, z + .64, z + .72, m)
        g.box(x + .06, x + 1.40, y, y + .16, z + .72, z + .75, k)
        for q in range(16):
            if q % 7 not in (2, 6):
                g.box(x + .10 + q * .085, x + .145 + q * .085, y + .05, y + .16, z + .75, z + .775, flat('#1c1820', .3))
        g.box(x + .10, x + .60, y + .205, y + .22, z + .84, z + 1.20, paint('#93452e', .3, .2, .3))
        g.tube([(x + .16, y + .22, z + 1.02), (x + .16, y + .10, z + 1.0), (x + .16, y + .08, z + 1.05)], .012, ms.gilt(), 6)
        g.lathe([(.035, 0), (.012, .02), (.016, .12), (0, .12)], x + .16, y + .08, z + 1.05, flat('#f6ecd4'), 10)
        g.box(x + .72, x + .79, y - .035, y + .65, z + .06, z + 1.36, cloth('#e8a030'))
        g.sheet(lambda a, b: (x + .30 + .55 * a, y + .12 - .02 * math.sin(a * 9), z + 1.36 - .34 * b * (1 + .25 * math.sin(a * 5))), 10, 6, cloth('#6a86b8', '#9ab0d8', .09))
    if i <= 2:
        x, y = P(.10, .78)
        carton(g, x + .16, y, z, .78, .50, .46, ('KITCHEN',))
        carton(g, x + .20, y + .03, z + .465, .70, .44, .40, ('ALSO KITCHEN',), c='#d0a070')
    if i <= 1:
        x, y = P(.06, 1.12)
        carpet(g, x + .02, y + .10, z + 1.62, 1.60, .115, axis=(.10, .10, -1.))
        x, y = P(.30, .84)
        c = cloth('#3a78b0')                                            # an armchair on the cartons
        g.box(x, x + .70, y, y + .50, z + .88, z + 1.10, c)
        g.box(x, x + .16, y - .02, y + .50, z + 1.0, z + 1.26, c)
        g.box(x, x + .72, y + .38, y + .54, z + 1.0, z + 1.56, c)
    if i <= 0:
        x, y = P(.02, .42)
        carton(g, x + .08, y, z, .60, .32, .40, ('MISC.',), c='#b88450')
        carton(g, x + .10, y + .02, z + .405, .54, .30, .34, ('MISC. (LOUD)',), c='#c8965c')
        g.lathe([(.02, 0), (.03, .16), (.06, .24), (.13, .30)], x + .30, y + .14, z + .72, ms.gilt(), 18)       # that is what is loud
        q = cloth('#f0e6d2', '#8aa0c8', .08)
        g.box(P(.02, 0)[0], P(1.3, 0)[0], oy + .95, oy + 1.95, z + 1.62, z + 1.80, q)                           # the mattress on top of everything
        standard_lamp(g, P(.10, 0)[0] + .12, oy + .62, z + .76, 1.0, '#e8b040', .28, .19)
    g.build()


def last_look(ox, oy):
    """the far door, wide open: what one looks at before one drives off"""
    g = G('last look')
    n, o = len(g.v), wood('#d0a468', .4, .7, .4, .7, along='z')
    x, y = ox + A0, oy + W_
    g.box(x - 1.05, x, y - .05, y, Z0 + .02, Z0 + H_ - .05, o)
    for zz in (Z0 + .06, Z0 + H_ - .17):
        g.box(x - 1.05, x, y - .065, y - .05, zz, zz + .08, paint(RED_, .5, .4, .5))
    g.box(x - .86, x - .22, y - .062, y - .05, Z0 + .58, Z0 + 1.66, flat('#f6eedc', .8))
    for sx in (-.86, -.22):
        g.ball(x + sx * .97, y - .066, Z0 + 1.62, .018, flat('#c8302e', .4), 8)
    g.turn(math.radians(-12), x, y, n)
    with moved(T(x, y) @ turn(-12) @ T(-x, -y)):
        for k, (t, c) in enumerate((('LAST LOOK', '#a82c24'), ('CAT', INK), ('KETTLE', INK), ('MOTHER', INK))):
            words(t, x - (.54 if k == 0 else .60), y - .068, Z0 + 1.50 - k * .24, .14, c, MARK, w=(.54, .27, .40, .42)[k])
            if k in (2, 3):
                words('V', x - .30, y - .068, Z0 + 1.52 - k * .24, .15, '#2f7a4a', MARK, w=.09)
        words('?', x - .30, y - .068, Z0 + 1.28, .17, '#c8302e', MARK, w=.08)
    g.build()


def unseen(objects):
    """they keep their light and their shadows and are not in the picture"""
    for q in objects:
        q.visible_camera = False


def van_leaf(K, i):
    """the far door by itself, in the light it has beside the van: people at the ramp stand in front of it"""
    with grab() as o:
        van(K, 3, False)
    unseen(o)
    with moved(van_place(K)):
        last_look(X(K.u), D(K.y))


def van(K, i, leaf=True):
    ox, oy = X(K.u), D(K.y)
    if leaf:
        with grab() as o:                                               # the far door is a picture of its own: van_leaf
            with moved(van_place(K)):
                last_look(ox, oy)
        unseen(o)
    with moved(van_place(K)):
        with swap(vh, _boxbody=hold):
            vh.box_truck(K, K.u, K.y, 'movers', 1, color=CREAM_, cab=RED_, dirt=.55, L=L_, H=H_, wall=None)
        van_load(K, i, ox, oy)
        g = G('van bits')
        # the driver: his boots out of the window, his terms on the door
        bx, by = ox + CAB + .44, oy
        for k, (dx, r_) in enumerate(((0., .10), (.24, -.22))):
            n = len(g.v)
            q = [(-.055, 0), (.045, 0), (.052, .10), (.040, .13), (.062, .20), (.050, .29), (0, .315), (-.055, .28), (-.062, .19), (-.045, .12), (-.058, .08)]
            g.slab(q, -.30, -.26, flat('#c89058', .8))
            g.slab([(a * .86, b * .94 + .008) for a, b in q], -.26, -.10, flat('#9a6238', .6))
            g.box(-.048, .048, -.306, -.30, .008, .085, flat('#3a2420', .9))
            if k:                                                       # one of them has a hole, and the sock is red
                g.lathe([(.024, 0), (0, 0)], .004, -.303, .215, flat('#e0483c', .7), 12, 'y')
            for zz in (.16, .19, .22, .25):
                g.box(-.04, .04, -.304, -.30, zz, zz + .012, flat('#8a5a34', .9))
            g.lathe([(.055, 0), (.06, .10), (.05, .30)], 0, -.12, .12, cloth('#f0e8d8', '#d8483c', .05), 12, 'y')
            c_, s_ = math.cos(r_), math.sin(r_)
            g.v[n:] = [(bx + dx + a * c_ - z * s_, by + b, 1.50 + a * s_ + z * c_) for a, b, z in g.v[n:]]
        for k, t in enumerate(('DRIVER', 'DOES NOT', 'LIFT')):
            words(t, ox + CAB + .66, oy - .012 + .06, 1.28 - k * .175, .145, '#fff4d4', BEB, w=(.56, .72, .36)[k])
        g.box(ox + A0 + 1.62, ox + A0 + 2.16, oy - .13, oy - .12, .66, .82, flat('#f4ecd2', .5))      # the plate fell off behind. Now it hangs here
        g.box(ox + A0 + 1.60, ox + A0 + 2.18, oy - .12, oy - .115, .64, .84, flat('#28406a', .5))
        for a in (1.68, 2.10):
            g.tube([(ox + A0 + a, oy - .125, .82), (ox + A0 + a + .01, oy - .11, .98)], .006, steel(), 4)
        words('NO RUSH', ox + A0 + 1.89, oy - .137, .74, .105, '#28406a', BEB, w=.46)
        if i <= 2:                                                      # on the roof: a table that has never been the right way up
            z, a, b = Z0 + H_ + .04, ox + A0 + .75, oy + .55
            m = wood('#a8683c', .5, .5, .3)
            g.box(a, a + 1.25, b, b + .80, z, z + .05, m)
            g.box(a + .07, a + 1.18, b + .06, b + .74, z + .05, z + .14, wood('#8a4e2c', .5, .5, .3))
            for sx in (.10, 1.15):
                for sy in (.10, .70):
                    g.tube([(a + sx, b + sy, z + .05), (a + sx, b + sy, z + .40), (a + sx, b + sy, z + .66)], [.045, .036, .024], m, 8)
            for sx in (.30, .95):
                g.tube([(a + sx, oy - .11, z - .20), (a + sx, oy - .10, z + .01), (a + sx, b + .1, z + .17), (a + sx, b + .7, z + .17)], .013, flat('#f0e0b0'), 5)
            g.lathe([(.10, 0), (.16, .20), (.17, .20), (.15, .18), (0, .02)], a + .45, b + .40, z + .14, galv(), 18)
            cactus(g, a + .80, b + .40, z + .10, .72, hat=False)
        g.build()
        if i == 0:
            for t, a, b, z in (('tail lamp', A0 + .12, -.13, Z0 + .02), ('front lamp', CAB + 2.36 - .26, -.03, .93), ('far tail', A0, W_, Z0)):
                p = van_place(K) @ Vector((ox + a, oy + b, z))
                print(t, round(U(p.x) - K.u, 1), round(SY(p.z, p.y) - K.y, 1))


def van_ramp(K, i):
    ox, oy = X(K.u), D(K.y)
    with moved(van_place(K)):
        g, a = G('ramp'), ox + A0
        m, L = wood('#b88450', .5, .8, .6), 1.42
        at = lambda q: Z0 - .05 - (Z0 - .09) * q
        g.slab([(a - L, .0), (a - .02, Z0 - .12), (a - .02, Z0 - .05), (a - L, .045)], oy + .50, oy + 1.60, m)
        for sy in (.46, 1.60):
            g.slab([(a - L - .02, .0), (a - .02, Z0 - .13), (a - .02, Z0 - .01), (a - L - .02, .09)], oy + sy, oy + sy + .05, paint(RED_, .5, .5, .6))
        for k in range(9):                                              # battens; the third is a ruler
            q = (k + .6) / 9
            x, z = a - L * q, at(q)
            g.slab([(x - .035, z - .022), (x + .035, z + .024), (x + .035, z + .052), (x - .035, z + .008)], oy + .53, oy + 1.58, wood('#f0d070' if k == 2 else '#7a4e30', .4, .7, .3))
        c = cloth('#a83a44', '#e8c890', .09)                            # somebody's stair carpet: you do not carry a piano over bare boards
        g.sheet(lambda u, w: (a - .04 - (L + .14) * w, oy + .80 + .52 * u, max(.012, at(w * (L + .14) / L) + .036 + .012 * math.sin(w * 28))), 4, 26, c)
        g.build()


# ================================================================================================= velvet3: what comes out
def piano_dolly(K, i):
    """an upright with its candles burning: he would not have them blown out"""
    x, y = X(K.u), D(K.y)
    k, up = 1.12, .19
    y0 = y + .12
    with moved(T(x, y0, up) @ Matrix.Scale(k, 4) @ T(-x, -(D(K.y) + .02))):
        ins.piano(K, K.u, K.y, '#8a4028', None, False, False)
        g = G('piano bits')
        d, top = D(K.y) + .30, 1.285
        q = x - .42                                                     # the metronome, tied down
        w = wood('#c88a50', .4, .4, .2)
        g.slab([(q - .075, top), (q + .075, top), (q + .035, top + .25), (q - .035, top + .25)], d, d + .10, w)
        g.slab([(q - .052, top + .035), (q + .052, top + .035), (q + .028, top + .225), (q - .028, top + .225)], d - .006, d, flat('#f4e4b8'))
        g.rod((q, d - .012, top + .04), (q + .055, d - .012, top + .235), .007, steel(), 5)
        g.box(q + .02, q + .055, d - .020, d - .008, top + .12, top + .15, ms.gilt())
        g.box(x - .02, x + .20, d, d + .02, top, top + .20, ms.gilt())  # a wedding, framed
        g.box(x + .0, x + .18, d - .005, d, top + .02, top + .18, flat('#e8dcc4'))
        for a, c in ((.06, '#3a3440'), (.12, '#fbf6ea')):
            g.ball(x + a, d - .010, top + .115, .022, flat('#c89068'), 8)
            g.slab([(x + a - .03, top + .02), (x + a + .03, top + .02), (x + a + .015, top + .09), (x + a - .015, top + .09)], d - .012, d - .006, flat(c))
        g.build()
        b = G('blanket')                                                # moving blanket over the corner that has always been sore
        c = cloth('#5a7ab8', '#88a4d8', .085)
        f = D(K.y) + .20
        b.sheet(lambda u, v: (x + .32 + .50 * u + .02 * math.sin(v * 7), f - .03 - .02 * math.sin(u * 11 + v * 3), 1.31 - .42 * v * (1. + .22 * math.sin(u * 4.5))), 14, 8, c)
        b.sheet(lambda u, v: (x + .32 + .50 * u, f - .03 + .44 * v, 1.31 + .012 * math.sin(u * 9 + v * 5)), 12, 6, c)
        b.build()
    g = G('dolly')
    m = wood('#c89a60', .6, .8, .5)
    for q in range(3):
        g.box(x - .92, x + .92, y + .04 + q * .23, y + .24 + q * .23, .105, .165, m)
    for a in (-.74, .74):
        g.box(x + a - .06, x + a + .06, y + .03, y + .72, .075, .105, wood('#8a5a34'))
        for d in (y + .06, y + .60):
            g.lathe([(.062, -.02), (.062, .02), (.02, .024), (0, .024)], x + a, d, .062, rubber(), 16, 'y')
            g.lathe([(.024, -.026), (0, -.026)], x + a, d, .062, steel(), 10, 'y')
    s = cloth('#e8a030')                                                # two straps, a buckle
    for a in (-.62, .60):
        g.box(x + a - .035, x + a + .035, y + .115, y + .125, .16, 1.60, s)
        g.box(x + a - .035, x + a + .035, y + .115, y + .80, 1.60, 1.615, s)
        g.box(x + a - .055, x + a + .055, y + .10, y + .12, .52, .62, steel())
    g.box(x - .30, x + .32, y + .245, y + .255, .33, .72, flat('#f4e8cc', .8))
    for sx in (-.28, .30):
        g.box(x + sx - .05, x + sx + .05, y + .238, y + .246, .67, .74, flat('#ead8a6', .5))
    words('NEVER', x + .01, y + .240, .615, .125, '#a82c24', MARK, w=.50)
    words('DROPPED', x + .01, y + .240, .445, .125, '#a82c24', MARK, w=.54)
    g.build()


def tall_clock(g, x, y, z, k=1.):
    """a tall case clock, foot at x, y, z; it says four, like Sundays"""
    m, n = wood('#8a4c2c', .5, .4, .3, along='z'), wood('#6a3620', .5, .4, .3)
    B = lambda a, b, c, d, e, f, mt: g.box(x + a * k, x + b * k, y + c * k, y + d * k, z + e * k, z + f * k, mt)
    B(-.25, .25, 0, .28, 0, .42, m), B(-.27, .27, -.02, .29, 0, .07, n), B(-.27, .27, -.02, .29, .40, .45, n)
    B(-.19, .19, .03, .26, .45, 1.30, m)
    B(-.13, .13, .02, .03, .54, 1.22, flat('#2a1c20', .2, .6))
    B(-.008, .008, .012, .018, .74, 1.2, ms.gilt())
    g.lathe([(.075 * k, 0), (.075 * k, -.01), (0, -.01)], x, y + .012 * k, z + .72 * k, ms.gilt(), 18, 'y')
    B(-.26, .26, -.02, .28, 1.30, 1.36, n), B(-.23, .23, 0, .26, 1.36, 1.84, m)
    g.slab([(x - .26 * k, z + 1.84 * k), (x + .26 * k, z + 1.84 * k), (x + .15 * k, z + 1.93 * k), (x, z + 2.0 * k), (x - .15 * k, z + 1.93 * k)], y - .02 * k, y + .27 * k, n)
    g.ball(x, y + .1 * k, z + 2.03 * k, .035 * k, ms.gilt(), 10)
    f, c = y - .006 * k, z + 1.60 * k
    g.lathe([(.20 * k, 0), (.20 * k, -.01), (.175 * k, -.016), (0, -.016)], x, f, c, flat('#f8eed6', .4), 26, 'y')
    g.ring(x, 0, c, .185 * k, .205 * k, f - .022, f, ms.gilt(), 28)
    for i in range(12):
        t = i * math.pi / 6
        g.box(x + .145 * k * math.sin(t) - .010 * k, x + .145 * k * math.sin(t) + .010 * k, f - .022, f - .016, c + .145 * k * math.cos(t) - .02 * k, c + .145 * k * math.cos(t) + .02 * k, flat(INK))
    for t, L, w in ((2.094, .085, .012), (0., .13, .008)):
        g.rod((x, f - .026, c), (x + L * k * math.sin(t), f - .026, c + L * k * math.cos(t)), w * k, flat(INK), 5)


def moved_pram(K, i):
    """the clock has been put to bed in the pram"""
    x, y, g = X(K.u), D(K.y), G('pram')
    ms.pram(g, K.u + 1, K.y, '#3a6ab0')
    q = cloth('#f0d8a8', '#d86a4a', .07)
    g.sheet(lambda u, v: (x + .06 + .42 * u, y + .02 + .44 * v, .80 + .05 * math.sin(u * 3.1) + .015 * math.sin(v * 9 + u * 6)), 10, 8, q)
    g.sheet(lambda u, v: (x + .06 + .42 * u, y + .02 - .015 * math.sin(u * 11), .80 + .05 * math.sin(u * 3.1) - .17 * v), 12, 4, q)
    g.build()
    c = G('clock in bed')
    tall_clock(c, 0, 0, 0, .56)
    with moved(T(x + .40, y + .06, .58) @ turn(-34, 'Y')):
        c.build()
    b = G('boxes')
    carton(b, x - .98, y + .06, 0, .46, .36, .36, ('NURSERY',), c='#c8965c')
    cactus(b, x - .76, y + .22, .36, .80)
    b.build()


def moved_bike(K, i):
    """a bicycle on a mattress, the cartons nobody wants to be asked about"""
    x, y, g = X(K.u), D(K.y), G('mattress')
    with moved(T(x, y + .62) @ turn(-9, 'X') @ T(-x, -y - .62)):
        g.box(x - .86, x + .70, y + .56, y + .74, .02, 1.02, cloth('#f0e6d2', '#88a0cc', .085))
        for k in range(5):
            for j in range(3):
                g.ball(x - .70 + k * .32, y + .555, .20 + j * .32, .022, flat('#c84a4a'), 8, ry=.01)
        g.build()
    b = G('bike')
    st.bike(b, K.u - 5, K.y - .5, .16, '#d8483c')
    carton(b, x + .38, y + .02, 0, .58, .40, .42, ('MISC.',), c='#b88450')
    carton(b, x + .42, y + .05, .425, .50, .34, .34, ('(LOUD)',), c='#c8965c')
    b.lathe([(.022, 0), (.030, .14), (.06, .22), (.14, .28)], x + .66, y + .20, .74, ms.gilt(), 20)
    b.build()
    c = G('roll')
    carpet(c, x - .92, y + .32, 1.42, 1.40, .115, '#3a7a6a', '#f0dcb0', axis=(.05, .10, -1.))
    c.build()


# ================================================================================================= velvet4: the brass
def strip(g, pts, w, mat, flat_=False):
    """a bent length of brass strip on edge (or lying)"""
    n = len(pts) - 1

    def f(u, v):
        k = min(int(u * n), n - 1)
        p = Vector(pts[k]).lerp(Vector(pts[k + 1]), u * n - k)
        return (p.x, p.y + (v - .5) * w, p.z) if flat_ else (p.x, p.y, p.z + (v - .5) * w)
    g.sheet(f, n, 1, mat)


def heap(K, i):
    """two hundred yards of brass and thirteen letters; three of them have come to an agreement on top"""
    x, y, r = X(K.u) + .05, D(K.y) + .42, random.Random(21)
    tone = [flat('#ffd052', .22, .9), flat('#e8a838', .28, .8), flat('#a86c24', .4, .6), flat('#fff0a8', .2, .9)]
    g = G('brass heap')

    def coil(cx, cy, cz, R, turns, yaw, tip):
        """a length somebody has rolled up properly, before they lost heart"""
        for k in range(turns):
            q = R - .042 * k
            pts = []
            for j in range(27):
                t = math.pi * j / 13
                a_, b_, c_ = q * math.cos(t), 0., q * math.sin(t)
                b_, c_ = c_ * math.sin(tip), c_ * math.cos(tip)
                pts.append((cx + a_ * math.cos(yaw) - b_ * math.sin(yaw), cy + a_ * math.sin(yaw) + b_ * math.cos(yaw), cz + c_ + R * math.cos(tip)))
            strip(g, pts, .06, tone[(k * 2 + 1) % 4], True)
            g.tube([(p[0], p[1] - .03, p[2]) for p in pts], .013, tone[(0, 3, 1)[k % 3]], 5, False)
    coil(x - .52, y - .30, .02, .33, 5, -.25, .35)
    coil(x + .98, y - .20, .02, .22, 4, .35, .5)
    coil(x + .15, y + .10, .26, .27, 4, .15, -.2)
    for k in range(19):
        w, h = r.uniform(.45, 1.02), r.uniform(.12, .66)
        cx, cy, a, sk = x + r.uniform(-.20, .22), y + r.uniform(-.28, .26), r.uniform(-.45, .45), r.uniform(-.5, .5)
        h *= 1 - .35 * abs(cy - y) / .3
        pts = []
        for j in range(17):
            t = math.pi * j / 16
            c = -math.cos(t)
            pts.append((cx + c * w * math.cos(a) + sk * h * math.sin(t) * .5, cy + c * w * math.sin(a) * .5, max(.02, h * math.sin(t) ** (1. if k % 2 else .8) + .010 * math.sin(j * 2.1 + k))))
        strip(g, pts, .085, tone[k % 3])
        g.tube([(p[0], p[1] - .004, p[2] + .042) for p in pts], .011, tone[3 if k % 3 == 0 else 0], 5)
    for pts in ([(.7, -.1, .05), (1.05, -.16, .22), (1.35, -.2, .36), (1.58, -.2, .30)], [(-.6, .0, .1), (-1.0, -.1, .20), (-1.42, -.1, .03)], [(.2, .1, .5), (.55, .1, .86), (.72, .1, .98), (.80, .1, .92)]):
        q = [(x + a, y + b, c) for a, b, c in pts]
        g.tube([tuple(Vector(q[int(s)]).lerp(Vector(q[min(int(s) + 1, len(q) - 1)]), s - int(s))) for s in [j / 5 * (len(q) - 1) for j in range(6)]], .020, tone[0], 7)
    g.build()
    gold = flat('#ffd468', .3, .7)

    def letter(t, a, z, h, rot, dy=-.36, yaw=0.):
        o = text(t, x + a, z, h, gold, 'BowlbyOne-Regular.ttf', y=y + dy, ext=.022, bev=.006, name='brass letter', rot=rot)
        o.rotation_euler[2] = yaw
    for t, a, z, rot in (('L', -.46, .60, -.10), ('I', -.22, .665, .05), ('E', .02, .64, .10)):
        letter(t, a, z, .30, rot)
    for t, a, z, rot, dy in (('P', -.98, .14, 1.1, -.42), ('N', .66, .17, -.5, -.44), ('R', 1.0, .13, 1.9, -.36), ('T', -.62, .16, -.35, -.50), ('Y', .34, .15, .6, -.50)):
        letter(t, a, z, .25, rot, dy, .2)
    s = G('sign')                                                       # Mara's, on the back of a cornflakes box
    with moved(T(x + .62, y - .30, .62) @ turn(7, 'Y') @ T(-x - .62, -y + .30, -.62)):
        s.box(x + .30, x + 1.0, y - .31, y - .30, .52, .86, flat('#d8ae74', .85))
        s.tube([(x + .64, y - .29, .10), (x + .64, y - .29, .82)], .014, tone[0], 6)
        s.build()
        words('WAS A', x + .65, y - .318, .775, .115, INK, w=.44)
        words('LINE', x + .65, y - .318, .615, .13, '#a82c24', w=.40)


NUMBER_SIZE = (15., 11., 18., 12.5, 16., 21., 10., 17., 13., 19., 14., 9.)      # as in jobs_town_things.gd
NUMBER_FONT = ('AbrilFatface-Regular.ttf', 'BowlbyOne-Regular.ttf', 'Lobster-Regular.ttf', 'Rye-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Limelight-Regular.ttf',
               'OleoScript-Bold.ttf', 'Shrikhand-Regular.ttf', 'Ultra-Regular.ttf', 'Righteous-Regular.ttf', 'StardosStencil-Bold.ttf', 'BowlbyOne-Regular.ttf')


def number(K, i):
    """2, 4 .. 24, cut out of the line by hand: no two the same size, no two the same hand. The foot is the middle of its lower edge"""
    h, x, z = NUMBER_SIZE[i] * .78 / 26.63, X(K.u), Z(K.y)
    o = text(str(i * 2 + 2), x, z + h / 2, h, flat('#ffd05a', .3, .9), NUMBER_FONT[i], y=-.045, ext=.018, bev=.008, name='number')
    bpy.context.view_layer.update()
    w, g = o.dimensions.x, G('screws')
    for a, b in ((.24, .80), (.76, .22)):
        g.lathe([(.016, 0), (.014, -.008), (0, -.009)], x + w * (a - .5), -.072, z + h * b, flat('#7a5420', .4, .6), 10, 'y')
    g.build()


def hopscotch(K, i):
    """over the chalk of the street, line for line, in the brass that used to say whose street it is"""
    def ribbon(g, pts, sx, sy, z, mat):
        old(g, [(a + .5, b + .5) for a, b in pts], 1.05, .75, .004, flat('#4a3220', .8))
        old(g, pts, .95, .66, .008, flat('#e8ae40', .35, .7))
        old(g, [(a - .25, b - .22) for a, b in pts], .30, .20, .011, flat('#fff0b8', .3, .7))
    old = ms._ribbon
    with swap(ms, _ribbon=ribbon):
        rv.hop(K, 690, 232, 0, 1e9, flat('#e8ae40'), '#fff8ff', home=True)
    g = G('pebble')
    g.ball(X(806), D(231.2), .03, .06, flat('#b8a8c0', .8), 10, rz=.035, ry=.09)
    g.box(X(838), X(841.5), D(240.4), D(240.0), 0, .03, flat('#ff9ab8', .9))       # the chalk is still here too
    g.build()


# ================================================================================================= velvet1: four lamps in four windows
def lamp(kind):
    col = {'goose': '#ffb050', 'fringe': '#ff9a88', 'reader': '#ffd88a', 'bottle': '#ffa860'}[kind]

    def build(K, i):
        em = rv.emit
        dark = lambda c, power=1., cam=1.: flat('#333c62', .8) if (power, cam) == (2.2, 1.35) else flat(hexmix(c, '#4a5078', .45), .5)
        with swap(rv, emit=em if i else dark):
            g = rv.pane(K.u, 14., 36 / 26.63, True, '#e6e2da', (kind, col, '#e6e2da', 0))
        g.shift(X(K.u), 0., Z(K.y))
        g.build()
        if i:
            ms.bulb(X(K.u), -.22, Z(K.y - 18), 12, '#ffc070', .12)
    return build


# ================================================================================================= the trolley and the supper
def dented(g, x, y, z, r=.30, h=.56):
    """the pot, its dents, its soup"""
    m = metal('#e2e8f2', .30, .04, .25, .4)

    def f(u, v):
        p = 2 * math.pi * u
        q = r * (1 - .17 * math.exp(-((p - 4.25) ** 2 / .05 + (v - .34) ** 2 / .03)) - .10 * math.exp(-((p - 5.3) ** 2 / .04 + (v - .72) ** 2 / .02)))
        return (x + q * math.cos(p), y + q * math.sin(p), z + h * v)
    g.sheet(f, 44, 12, m)
    g.lathe([(0, .004), (r, .004)], x, y, z, m, 28)
    g.lathe([(r - .006, h - .02), (r + .020, h - .014), (r + .022, h + .012), (r - .012, h + .014), (r - .016, h - .06)], x, y, z, chrome(), 30)
    for s in (-1, 1):
        g.tube([(x + s * r * .98, y, z + h * .74), (x + s * (r + .075), y, z + h * .76), (x + s * (r + .075), y, z + h * .88), (x + s * r * .98, y, z + h * .88)], .016, iron(), 7)
    g.lathe([(0, h - .035), (r - .014, h - .035)], x, y, z, flat('#e88a30', .25, .6), 30)
    for a, b, c in ((-.14, -.06, '#ffb04a'), (.10, -.12, '#ffb04a'), (.02, .12, '#ffb04a'), (-.05, -.17, '#6ab04a'), (.17, .05, '#6ab04a'), (-.19, .09, '#f8e8b8')):
        g.ball(x + a, y + b, z + h - .030, .034, flat(c, .5), 9, rz=.012, ry=.028)


def cart(K, i, pot=True):
    x, y = X(K.u), D(K.y) + .06
    s_, dk, g = metal('#d8e0ec', .34, .05, .25, .35), metal('#8a94a6', .4, .10, .4, .35), G('trolley')
    ms.bulb(x - .9, y - 1.9, 1.9, 34, '#fff0d8', .3)
    a, b, e = x - .61, x + .61, y + .52
    zl, zu = .25, .93
    for z in (zl, zu):
        g.box(a, b, y, e, z - .03, z, s_, top=metal('#eef2f8', .25, .03, .2, .3))
        g.box(a - .015, b + .015, y - .018, y, z - .045, z + .035, s_)
        g.box(a - .015, b + .015, e, e + .018, z - .045, z + .035, s_)
        for q in (a, b):
            g.box(q - .018, q + .018, y, e, z - .045, z + .035, s_)
    for px in (a + .03, b - .03):
        for py in (y + .02, e - .02):
            g.tube([(px, py, .14), (px, py, zu)], .024, dk, 9)
    for py in (y + .03, e - .03):
        g.tube([(a + .02, py, zu - .02), (a - .12, py, zu + .10), (a - .20, py, zu + .20), (a - .21, py, zu + .31)], .021, chrome(), 9)
    g.tube([(a - .21, y, zu + .31), (a - .21, e, zu + .31)], .026, flat('#c8302e', .5), 9)
    # wheels: three spokes, so that four frames of thirty degrees go round. The one in front on the right has opinions, and a label
    for n, (wx, wy) in enumerate(((a + .13, e - .06), (b - .13, e - .06), (a + .13, y + .03), (b - .13, y + .03))):
        w, t = G('wheel'), math.radians(-30 * i)
        w.lathe([(.112, -.026), (.122, -.014), (.122, .014), (.112, .026), (0, .026)], wx, wy, .122, rubber(), 24, 'y')
        w.lathe([(.082, -.028), (0, -.028)], wx, wy, .122, flat('#dde2ea', .4, .5), 20, 'y')
        for k in range(3):
            q = t + k * math.pi * 2 / 3
            w.tube([(wx, wy - .032, .122), (wx + .080 * math.cos(q), wy - .032, .122 + .080 * math.sin(q))], .017, dk, 5)
        w.lathe([(.026, -.044), (0, -.044)], wx, wy, .122, flat('#e8b040', .4), 10, 'y')
        w.box(wx - .035, wx + .035, wy - .045, wy + .045, .20, .25, dk)
        for sy in (-.040, .036):
            w.box(wx - .022, wx + .022, wy + sy, wy + sy + .008, .10, .22, dk)
        yaw = (0, 24, 6, -20)[i] if n == 3 else 0
        with moved(T(wx, wy, (0, .012, 0, .008)[i] if n == 3 else 0) @ turn(yaw) @ T(-wx, -wy)):
            w.build()
    # below: bread, and room for four bowls in front of it
    for k in range(3):
        g.ball(x - .38 + k * .36, y + .38, zl + .085, .17, flat(('#d8963e', '#c8802e', '#e0a850')[k], .8), 14, rz=.085, ry=.10)
        for q in (-.07, 0., .07):
            g.box(x - .38 + k * .36 + q - .012, x - .38 + k * .36 + q + .012, y + .30, y + .36, zl + .150, zl + .168, flat('#f4d8a0', .8))
    # the sign of the house, the other way round
    g.box(a + .06, x + .29, y - .032, y - .022, .545, .865, flat('#f8efd8', .8))
    for q in (a + .12, x + .23):
        g.tube([(q, y - .027, .86), (q, y - .015, .94)], .006, steel(), 4)
    g.build()
    words('SOUP', x - .13, y - .038, .785, .135, '#c8302e', SLAB, w=.50)
    words('STAFF ONLY', x - .13, y - .038, .625, .105, INK, BEB, w=.70)
    g = G('trolley things')
    g.sheet(lambda u, v: (x + .33 + .23 * u, y - .035 - .014 * math.sin(u * 9 + v * 3), .965 - .40 * v), 10, 8, cloth('#f8f4ea', '#d83a34', .045))      # a tea towel
    j = (x + .50, y + .42, zu)                                          # twelve spoons in a jar
    g.lathe([(.07, 0), (.075, .17), (.065, .17)], *j, flat('#8ac8c0', .2, .6), 16)
    for k in range(7):
        t = k * .9
        p = (j[0] + .07 * math.cos(t), j[1] + .05 * math.sin(t), j[2] + .40 + .03 * (k % 3))
        g.tube([(j[0] + .02 * math.cos(t), j[1], j[2] + .1), p], .009, flat('#dfe6f2', .25, .9), 5)
        g.ball(*p, .026, flat('#dfe6f2', .25, .9), 9, rz=.038, ry=.012)
    # a horn: HONK FOR SECONDS
    h = (a - .21, y + .02, zu + .37)
    g.ball(h[0] - .05, h[1], h[2], .055, flat('#26202a', .6), 12)
    g.lathe([(.014, 0), (.018, .08), (.034, .13), (.065, .17)], h[0] - .01, h[1], h[2], ms.gilt(), 16, 'x')
    if pot:
        dented(g, x - .235, y + .28, zu)
        g.box(x - .40, x - .10, y - .035, y - .028, zu + .055, zu + .165, flat('#f4e8b0', .7))
        words('MAGS', x - .25, y - .040, zu + .11, .085, '#2c5a9a', w=.22)
    g.build()


def tipped(K, i):
    """on its side; frame 0 it went over to the right, 1 to the left"""
    s = 1 if i == 0 else -1
    x, y = X(K.u), D(K.y)
    px = x + s * .635
    with moved(T(px, 0, .02) @ turn(s * 84, 'Y') @ T(-px)):
        cart(K, 0, False)
    g = G('pot lying')
    dented(g, 0, 0, 0)
    with moved(T(x + s * 1.38, y + .26, .335) @ turn(s * 98, 'Y') @ turn(150)):
        g.build()
    g = G('ladle lying')
    g.tube([(x + s * 1.9, y - .05, .03), (x + s * 2.25, y - .22, .03), (x + s * 2.31, y - .23, .06)], .014, chrome(), 7)
    g.ball(x + s * 1.86, y - .03, .035, .075, chrome(), 14, rz=.035)
    g.build()


def soup_spill(K, i):
    """a puddle that goes to the right of its foot; the script lets it grow"""
    x, y, r = X(K.u), D(K.y), random.Random(5)
    n = 44
    q = [1 + .13 * math.sin(3 * t + 1) + .08 * math.sin(7 * t) + .05 * math.sin(11 * t + 2) for t in (2 * math.pi * k / n for k in range(n))]
    ring = lambda k_, z: [(x + 1.22 * k_ * q[k] * math.cos(2 * math.pi * k / n), y + .74 * k_ * q[k] * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    g = G('puddle')
    g.poly(ring(1., .006), flat('#b8581c', .3, .5))
    g.poly(ring(.94, .012), flat('#f08a2c', .2, .7))
    g.poly(ring(.60, .015), flat('#ffa648', .2, .7))
    g.build()
    g = G('soup bits noink')
    for k in range(26):
        t, d = r.uniform(0, 6.28), r.uniform(.1, .84)
        a, b = x + 1.22 * d * math.cos(t), y + .74 * d * math.sin(t)
        if k % 3 == 0:
            g.lathe([(.055, 0), (.055, .022), (0, .024)], a, b, .015, flat('#ffb648', .5), 12)
        elif k % 3 == 1:
            g.ball(a, b, .02, .028, flat('#7ac04e', .7), 7, rz=.012, ry=.05)
        else:
            g.tube([(a + .05 * j, b + .05 * math.sin(j * 1.7 + k), .024) for j in range(5)], .011, flat('#fff0c0', .5), 5)
    g.build()


def bowl_(g, x, y, z, r=.15, soup=True, c='#fbf8f0', band='#3a6ab8', left=False):
    g.lathe([(0, 0), (r * .42, 0), (r * .46, .02), (r * .80, .062), (r * .98, .13), (r * 1.03, .148), (r * .95, .148), (r * .74, .06), (0, .032)], x, y, z, flat(c, .25, .7), 28)
    g.lathe([(r * .915, .098), (r * .975, .122)], x, y, z, flat(band, .4), 28)
    if left:                                                            # what the floor has not had yet
        g.lathe([(r * .80, .078), (r * .73, .064), (0, .037)], x, y, z, flat('#e88a30', .3, .5), 22)
    if soup:
        g.lathe([(0, .116), (r * .91, .116)], x, y, z, flat('#f0902e', .25, .6), 26)
        for a, b, k in ((-.06, -.03, '#ffc058'), (.055, .02, '#ffc058'), (.0, -.07, '#6ab04a'), (-.02, .06, '#f8e8b8')):
            g.ball(x + a, y + b, z + .120, .024, flat(k, .5), 8, rz=.008)


def soup_bowl(K, i):
    """0 waiting, 1 full with a spoon in it, 2 on its side, 3 upside down"""
    x, y, g = X(K.u), D(K.y) + .10, G('bowl')
    bowl_(g, 0 if i > 1 else x, 0 if i > 1 else y, 0, soup=i == 1, left=i == 2)
    if i == 1:
        g.tube([(x + .06, y - .02, .11), (x + .21, y - .05, .23)], .012, flat('#e4eaf4', .25, .9), 6)
    if i == 3:
        g.tube([(.10, -.10, .10), (.075, -.085, .07), (.085, -.07, .05), (.05, -.06, .03)], .004, flat('#4a4450', .8), 4)
    M = (T(0), T(0), T(x, y, .115) @ turn(24) @ turn(58, 'X') @ T(0, 0, -.05), T(x, y, .15) @ turn(172, 'X'))[i]
    with moved(M):
        g.build()


def soup_ladle(K, i):
    """what sticks out of the pot; foot = where it leaves the soup"""
    x, y, g = X(K.u), D(K.y), G('ladle')
    g.tube([(x, y, 0), (x - .05, y, .20), (x - .10, y, .36), (x - .15, y, .40), (x - .185, y, .36), (x - .18, y, .33)], [.018, .015, .014, .014, .013, .011], flat('#e4eaf4', .25, .9), 8)
    g.build()


def soup_spoon(K, i):
    x, y, g = X(K.u), D(K.y), G('spoon')
    g.tube([(x, y, 0), (x + .06, y, .20), (x + .10, y, .33)], [.018, .010, .012], flat('#e4eaf4', .25, .9), 8)
    with moved(T(x + .13, y, .42) @ turn(16, 'Y')):
        q = G('spoon bowl')
        q.lathe([(.068, 0), (.060, .02), (.035, .034), (0, .038)], 0, 0, 0, flat('#e4eaf4', .25, .9), 20, 'y')
        q.lathe([(.068, 0), (.052, .008), (0, .022)], 0, 0, 0, flat('#b8c2d4', .3, .8), 20, 'y')
        for o in [q.build()]:
            o.scale = (1, 1, 1.45)
    g.build()


def table(K, i):
    """a long table for people nobody has ever laid one for: the cloth has been mended by six different hands"""
    x, y, g = X(K.u), D(K.y), G('table')
    hw, dp, H = 2.14, .78, .66
    wd = wood('#a8764a', .5, .7, .5)
    for a in (-1.75, 0., 1.75):
        for s in (-1, 1):
            g.tube([(x + a + s * .02, y + .10, H - .04), (x + a + s * .20, y + .04, 0)], .028, wd, 7)
            g.tube([(x + a + s * .02, y + dp - .10, H - .04), (x + a + s * .20, y + dp - .04, 0)], .028, wd, 7)
    g.build()
    c = G('table cloth')
    m = cloth('#fbfaf4')
    fold = lambda u: .030 * math.sin(u * 61) + .018 * math.sin(u * 37 + 1)
    c.sheet(lambda u, v: (x - hw + 2 * hw * u, y + dp * (1 - v), H + .006 * math.sin(u * 40) * v), 80, 6, m)
    c.sheet(lambda u, v: (x + (-hw + 2 * hw * u) * (1 + .018 * v), y - fold(u) * v - .012, H - (.43 + .035 * math.sin(u * 61 + .6)) * v), 160, 8, m)
    for s in (-1, 1):
        c.sheet(lambda u, v: (x + s * (hw + .02 + .05 * v), y + dp * (u if s > 0 else 1 - u), H - .40 * v), 8, 6, cloth('#e4e6ee'))
    c.build()
    # patches: gingham, a flower, a piece of somebody's shirt, a darn
    p = G('patches flat')
    f = lambda a: y - .055
    for a, z, w, h, c1, c2, r_ in ((-1.62, .40, .30, .24, '#4a80c8', '#f4f4f8', .10), (-.52, .36, .24, .22, '#e8b040', None, -.12), (1.12, .42, .26, .26, '#d85a4a', '#f8ecd8', .06), (1.70, .33, .20, .18, '#5aa078', None, -.2)):
        co, si = math.cos(r_), math.sin(r_)
        q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        p.poly([(x + a + u * co - v * si, f(a), z + u * si + v * co) for u, v in q], cloth(c1, c2, .045) if c2 else cloth(c1))
        for (u0, v0), (u1, v1) in zip(q, q[1:] + q[:1]):
            for t in (.12, .37, .62, .87):
                u, v = (u0 + (u1 - u0) * t) * 1.02, (v0 + (v1 - v0) * t) * 1.02
                p.box(x + a + u * co - v * si - .014, x + a + u * co - v * si + .014, f(a) - .008, f(a) - .003, z + u * si + v * co - .014, z + u * si + v * co + .014, flat('#3a3040', .8))
    p.build()
    # RESERVED, for once
    b = G('card')
    b.box(x - .40, x + .50, y - .075, y - .065, .27, .60, flat('#fff6dc', .8))
    for a in (-.36, .46):
        b.ball(x + a, y - .080, .565, .017, flat('#d83a34', .4), 8)
    b.build()
    words('RESERVED', x + .05, y - .082, .485, .13, '#a82c24', SLAB, w=.78)
    words('FOR ONCE', x + .05, y - .082, .335, .085, INK, MARK, w=.46)
    t = G('table things')
    for k in range(12):                                                 # paper napkins where the bowls will stand
        a, d = ux(-52 + (k // 2) * 18 + (k % 2) * 7), (.44 if k % 2 == 0 else .10)
        t.box(x + a - .13, x + a + .13, y + d, y + d + .22, H + .004, H + .010, flat(('#f4d870', '#f0a8a0', '#a8d0e8')[k % 3], .9))
    jx = x + ux(-3)                                                     # dandelions in a jam jar
    t.lathe([(.07, 0), (.08, .02), (.08, .16), (.065, .19), (.065, .21)], jx, y + .56, H, flat('#a8dce4', .15, .7), 18)
    for k in range(7):
        q = k * .9
        e = (jx + .13 * math.cos(q), y + .56 + .08 * math.sin(q), H + .37 + .05 * (k % 3))
        t.tube([(jx, y + .56, H + .10), e], .008, flat('#5a9a4a'), 5)
        t.ball(*e, .045, flat(('#ffd23a', '#fff4c0')[k % 4 == 3], .8), 10, rz=.032)
    px = x + ux(14.6)                                                   # an enamel jug
    t.lathe([(.10, 0), (.11, .05), (.085, .20), (.075, .28), (.095, .33), (.085, .33)], px, y + .52, H, flat('#4a8ac8', .3, .6), 20)
    t.tube([(px + .09, y + .52, H + .28), (px + .18, y + .52, H + .24), (px + .17, y + .52, H + .12), (px + .10, y + .52, H + .08)], .015, flat('#f4f4f0', .4), 7)
    bx = x + ux(-21)                                                    # bread on a board, already started
    t.box(bx - .26, bx + .26, y + .30, y + .62, H + .005, H + .035, wood('#c89a60', .5, .6, .3))
    t.ball(bx + .03, y + .48, H + .10, .17, flat('#d08a3a', .8), 16, rz=.085, ry=.10)
    t.lathe([(.075, 0), (.075, .02), (0, .02)], bx - .20, y + .42, H + .075, flat('#fbe8b8', .8), 16, 'x')
    for a, c_ in ((32.0, '#f4f4f0'), (35.0, '#4a4450')):
        t.lathe([(.035, 0), (.03, .09), (.018, .11), (0, .115)], x + ux(a), y + .50, H, flat(c_, .4), 12)
    t.build()


def cake_lemon(K, i):
    """it is lemon. It is always lemon"""
    x, y, g = X(K.u), D(K.y) + .22, G('cake')
    g.lathe([(0, 0), (.12, 0), (.10, .015), (.025, .03), (.02, .07), (.23, .085), (.245, .095), (0, .095)], x, y, 0, flat('#dfe6f2', .25, .9), 26)
    n, cut = 40, 5                                                      # a slice is gone; nobody saw anything
    ys, sp, ic = flat('#ffd84a', .5, .5), flat('#f4c890', .9), flat('#fffaf0', .5)
    R, h, z0 = .205, .14, .095
    a0 = -1.15
    A = [a0 + (2 * math.pi - .62) * k / n for k in range(n + 1)]
    for a, b in zip(A, A[1:]):
        P_ = lambda t, r, z: (x + r * math.cos(t), y + r * math.sin(t), z0 + z)
        g.poly([P_(a, R, 0), P_(b, R, 0), P_(b, R, h), P_(a, R, h)], ys, True)
        g.poly([P_(a, 0, h), P_(a, R, h), P_(b, R, h)], ic)
        d = .035 + .035 * abs(math.sin(a * 4))
        g.poly([P_(a, R + .006, h - d), P_(b, R + .006, h - d), P_(b, R + .006, h + .004), P_(a, R + .006, h + .004)], ic, True)
    for a in (A[0], A[-1]):
        g.poly([(x, y, z0), (x + R * math.cos(a), y + R * math.sin(a), z0), (x + R * math.cos(a), y + R * math.sin(a), z0 + h), (x, y, z0 + h)], sp)
        g.poly([(x, y - .001, z0 + .065), (x + R * math.cos(a), y - .001 + R * math.sin(a), z0 + .065), (x + R * math.cos(a), y - .001 + R * math.sin(a), z0 + .085), (x, y - .001, z0 + .085)], ys)
    for t, q in ((-.55, .120), (.75, .115), (2.1, .118), (3.55, .118)):  # slices of lemon lying in the icing
        lx, ly = x + q * math.cos(t), y + q * math.sin(t)
        g.lathe([(.060, 0), (.060, .014), (.046, .016)], lx, ly, z0 + h + .004, flat('#ffd21e', .5), 16)
        g.lathe([(.046, .016), (0, .018)], lx, ly, z0 + h + .004, flat('#fff3a0', .5), 14)
        for m in range(3):
            g.tube([(lx - .040 * math.cos(m * 1.047), ly - .040 * math.sin(m * 1.047), z0 + h + .024), (lx + .040 * math.cos(m * 1.047), ly + .040 * math.sin(m * 1.047), z0 + h + .024)], .005, flat('#ffffff', .5), 4)
    g.ball(x, y, z0 + h + .035, .032, flat('#e83a3a', .3, .7), 10)
    g.build()


def a_mop(g, x, y, k, top, back=0., seed=0, bow=False):
    """one mop; k = which of four, top = where its handle ends (x offset, height); hers has a bow"""
    if bow:
        q = (1.18 - .30) / (top[1] - .30)
        for s in (-1, 1):
            g.ball(x + top[0] * q + s * .05, y + back * q - .035, 1.18, .055, flat('#ff7ab0', .7), 10, rz=.036, ry=.02)
        g.ball(x + top[0] * q, y + back * q - .05, 1.18, .022, flat('#d84a86', .7), 8)
    r = random.Random(seed)
    c = ('#f0ece0', '#d8e0e8', '#f4e4c8', '#c8d4dc')[k % 4]
    g.tube([(x, y, .30), (x + top[0], y + back, top[1])], .021, wood(('#e0a860', '#c8874a', '#d84a3a', '#e8bc78')[k % 4], .4, .6, .3, along='z'), 8)
    g.box(x - .055, x + .055, y - .03, y + .03, .25, .33, flat(('#4a80c0', '#c83a34', '#3a8a6a', '#e0a030')[k % 4], .5))
    for j in range(15):
        t = j * 2 * math.pi / 15
        q = .10 + .05 * r.random()
        g.tube([(x + .03 * math.cos(t), y + .02 * math.sin(t), .29), (x + q * .8 * math.cos(t), y + q * .6 * math.sin(t), .16), (x + q * 1.15 * math.cos(t), y + q * .9 * math.sin(t), .012 + .02 * r.random())],
               [.018, .024, .017], flat(c if j % 4 else shade(c, -.14), .95), 6)


def mop(K, i):
    x, y, g = X(K.u), D(K.y) + .08, G('mop')
    a_mop(g, x, y, i, ((.14, 1.76), (.10, 1.90), (.05, 1.68), (.12, 1.84))[i], 0., i, i == 2)
    g.build()


def mops_twelve(K, i):
    """twelve mops against the lift of the guests, and a sign that has been put right"""
    x, y, g = X(K.u), D(K.y) + .06, G('mops')
    for k in range(12):
        a = ux((k - 5.5) * 5.4)
        a_mop(g, x + a, y + .05 * (k % 2), k, (ux(4 - k % 3), 1.72 + .045 * ((k * 5) % 7)), .42, k, k == 6)
    bx = x - 1.42                                                       # the bucket everybody has tripped over once
    g.lathe([(.16, 0), (.21, .32), (.225, .32), (.225, .345), (.20, .345), (.16, .06), (0, .05)], bx, y + .18, .05, flat('#e8b030', .4, .5), 22)
    g.lathe([(0, .27), (.19, .27)], bx, y + .18, .05, flat('#8ab8c8', .2, .7), 20)
    g.tube([(bx - .215, y + .18, .38), (bx - .19, y + .10, .56), (bx, y + .06, .63), (bx + .19, y + .10, .56), (bx + .215, y + .18, .38)], .011, steel(), 6)
    for a in (-.10, .10):
        g.ball(bx + a, y + .12, .035, .035, rubber(), 8)
    sx = x + 1.42
    q = flat('#ffd23a', .5, .5)
    g.poly([(sx - .27, y - .02, 0), (sx + .27, y - .02, 0), (sx + .22, y + .14, .86), (sx - .22, y + .14, .86)], q)
    g.poly([(sx + .27, y + .34, 0), (sx - .27, y + .34, 0), (sx - .22, y + .16, .86), (sx + .22, y + .16, .86)], flat('#c89a20', .5))
    g.build()
    with moved(T(sx, y - .02) @ turn(-10.5, 'X') @ T(-sx, -(y - .02))):
        words('CAUTION', sx, y - .030, .70, .11, INK, BEB, w=.37)
        words('WET FLOOR', sx, y - .030, .52, .095, '#6a5a40', BEB, w=.40)
        words('SUPPER', sx, y - .036, .28, .17, '#c8302e', MARK, w=.44, rot=.08)
        b = G('crossed out')
        b.box(sx - .23, sx + .23, y - .036, y - .032, .505, .535, flat('#c8302e', .6))
        b.build()


# ================================================================================================= velvet.gd
def door_twelve(K, i):
    """No. 12 opens: the hall, warm, a coat for every weather, a stair that goes up. As wide as the plum door of the room, not a finger more"""
    x, y0 = X(K.u), D(K.y)
    ym, hw, pl, b = y0 + .04, .5, paint(ms.PLUM, .35, .2, .25, under='#3a1830'), ms.gilt()
    g = G('leaf')
    g.box(x - hw, x + hw, ym, ym + .05, 0, 2.06, pl)
    for lo, hi in ((.10, .40), (.50, .93)):
        for sd in (-1, 1):
            cx = x + sd * .235
            g.box(cx - .185, cx + .185, ym - .016, ym, 2.06 * lo, 2.06 * hi, paint('#72305a', .35, .2, .2, under='#3a1830'))
            g.box(cx - .145, cx + .145, ym - .028, ym - .010, 2.06 * lo + .05, 2.06 * hi - .05, pl)
    g.ball(x + .41, ym - .06, 1.02, .038, b, 12)
    g.box(x - .11, x + .11, ym - .034, ym - .012, .93, .985, b)
    g.lathe([(.035, 0), (.05, -.03), (.02, -.05), (0, -.05)], x, ym - .01, 1.86, b, 14, 'y')
    ang = (31., 45., 60., 75., 87.)[i]
    with moved(T(x - hw, ym) @ turn(ang) @ T(-(x - hw), -ym)):
        g.build()
        geo.card(rv.slate_png(('MIND THE STEP.', 'I DO.'), 420, 150, '#f8f0dc', '#5c2348'), x, 1.49, .86, .31, y=ym - .035, glow=.12, name='card sharp')
    h, e = G('hall'), ym + 1.75
    for k in range(12):                                                 # boards, a runner that has been turned once already
        h.box(x - 1.2 + k * .2, x - 1.004 + k * .2, ym - .03, e, -.03, .0, wood('#a8683c', .5, .5, .4, along='y'))
    h.box(x - .30, x + .36, ym + .15, e, .0, .008, cloth('#a83a44', '#e8c890', .11))
    h.box(x - 1.2, x + 1.2, e, e + .05, 0, .85, wood('#c88a54', .4, .5, .3, along='z'))
    h.box(x - 1.2, x + 1.2, e - .025, e, .83, .90, wood('#8a4e2c'))
    h.box(x - 1.2, x + 1.2, e + .01, e + .05, .85, 3.0, cloth('#f0c890', '#e0a868', .10))
    for k in range(7):                                                  # the stair, going up to the right
        a, z = x + .06 + k * .17, .20 * (k + 1)
        h.box(a, a + 1.2, e - .55, e - .03, z - .20, z, wood('#b8784a', .5, .5, .3))
        h.box(a - .02, a + .20, e - .58, e - .03, z - .02, z + .012, wood('#e0a868', .4, .5, .3))
        h.tube([(a + .08, e - .56, z), (a + .08, e - .56, z + .72)], .016, flat('#f8eed8', .5), 6)
    h.tube([(x + .02, e - .56, .82), (x + 1.3, e - .56, 2.33)], .030, wood('#7a4228'), 8)
    h.tube([(x + .04, e - .56, 0), (x + .04, e - .56, .95)], .036, wood('#7a4228'), 8)
    h.ball(x + .04, e - .56, 1.0, .055, b, 12)
    h.box(x - .46, x - .02, e - .06, e - .02, 1.52, 1.60, wood('#7a4228'))       # pegs: his coat still hangs beside hers
    for a, c, L in ((-.38, '#3a5a8a', .86), (-.20, PLUM_, .74), (-.06, '#5a9a6a', .40)):
        h.sheet(lambda u, v: (x + a + (u - .5) * (.13 + .07 * v), e - .09 - .03 * math.sin(u * 8), 1.54 - L * v), 8, 8, cloth(c))
        h.ball(x + a, e - .10, 1.56, .022, b, 8)
    h.box(x - .20, x + .06, e - .004, e + .008, 1.76, 2.06, wood('#6a3a24'))
    h.box(x - .17, x + .03, e - .010, e - .004, 1.79, 2.03, flat('#f0e4c8'))
    h.lathe([(.06, 0), (.07, .36), (.06, .36)], x + .40, ym + .45, 0, flat('#4a80a8', .4), 14)                        # umbrellas
    for s in (-.03, .03):
        h.tube([(x + .40 + s, ym + .45, .1), (x + .40 + s * 2.2, ym + .45, .72), (x + .40 + s * 3.6, ym + .45, .78)], .013, wood('#5a3020'), 6)
    h.build()
    light('POINT', (x + .1, ym + .95, 2.0), 105, '#ffc87c', .12)
    light('POINT', (x + .3, ym + .50, 1.1), 34, '#ffd89a', .10)
    ms.bulb(x, y0 - .30, 64 / 26.63 - .1, 34, '#ffc080', .10)


def car_gate(K, i):
    """the folding gate of the incline car, drawn from its far end to its near one; 7 = shut"""
    t, n, g, b = (i + 1) / 8., 9, G('gate'), ms.gilt()
    dk = flat('#b87a2c', .35, .7)
    P = lambda k: (X(K.u) + ux(-11 + 22 * k / n * t), D(K.y - 126 + 126 * k / n * t))
    top = 1.62
    for k in range(n + 1):
        x, y = P(k)
        g.tube([(x, y, .03), (x, y, top)], .040 if k in (0, n) else .026, b, 9)
        g.ball(x, y, top + .03, .055 if k in (0, n) else .036, b, 10)
        g.lathe([(.05, 0), (.05, .03), (0, .03)], x, y, .0, dk, 10)
        if k:
            for z0, z1 in ((.12, .82), (.82, 1.52)):
                g.tube([(a[0], a[1], z0), (x, y, z1)], .017, dk, 6)
                g.tube([(a[0], a[1], z1), (x, y, z0)], .017, b, 6)
                m = ((a[0] + x) / 2, (a[1] + y) / 2, (z0 + z1) / 2)
                g.ball(m[0], m[1] - .02, m[2], .030, flat('#ffe09a', .3, .7), 8)
        if k:
            g.tube([(a[0], a[1], top - .02), (x, y, top - .02)], .015, b, 6)
        a = (x, y)
    x, y = P(n)
    g.tube([(x + .03, y - .06, .92), (x + .06, y - .10, .98), (x + .06, y - .10, 1.14), (x + .03, y - .06, 1.20)], .018, flat('#c8302e', .5), 7)
    if t > .6:
        g.box(x - .22, x + .24, y - .075, y - .060, .36, .72, flat('#f8efd8', .7))
        g.box(x - .24, x + .26, y - .060, y - .055, .34, .74, dk)
        for z, w_, tx in ((.645, .36, 'MIND'), (.54, .36, 'YOUR'), (.435, .40, 'GLOVES')):
            words(tx, x + .01, y - .080, z, .080, '#a82c24', BEB, w=w_)
    g.build()


def cloche(K, i):
    """a silver cloche on its way through the air, twelve twelfths of a somersault; the olive under it has been let go as well"""
    x, y, g = X(K.u), D(K.y), G('cloche')
    c, r = metal('#f2f6fc', .20, 0., .04, .5), .285
    prof = [(r * math.cos(a), r * .80 * math.sin(a)) for a in [k * math.pi / 2 / 9 for k in range(10)]]
    g.lathe([(r + .022, -.012), (r + .024, .006), (r, .012)] + prof, 0, 0, -.10, c, 34)
    g.lathe([(p * .94, q * .94) for p, q in prof], 0, 0, -.10, flat('#8a93a8', .3, .5), 30)
    g.lathe([(r + .018, -.008), (r + .024, .0)], 0, 0, -.10, ms.gilt(), 34)
    g.lathe([(.022, 0), (.014, .02), (.034, .045), (.030, .070), (0, .078)], 0, 0, -.10 + r * .79, ms.gilt(), 14)
    g.sheet(lambda u, v: ((r * 1.012) * math.cos(.25 + .95 * v) * math.cos(-2.3 + .35 * u), (r * 1.012) * math.cos(.25 + .95 * v) * math.sin(-2.3 + .35 * u), -.10 + r * .81 * math.sin(.25 + .95 * v)), 4, 8, flat('#ffffff', .1, .8))
    with moved(T(x, y, 0) @ turn(-14, 'Y') @ turn(-30 * i, 'X')):
        g.build()


def spout(K, i):
    """a column of the fountain that has made up its mind; the script lets it rise"""
    x, y, r = X(K.u), D(K.y), random.Random(31 + i)
    a, b, c = emit('#f4fcff', 1.5, 1.25), emit('#a4dcf6', 1.2, 1.0), emit('#5aa8dc', 1.0, .85)
    H, g = 74 / 26.63, G('spout')
    for k in range(10):                                                 # strands that wind round each other
        t = k * 2 * math.pi / 10 + i * .55
        pts, rad = [], []
        for j in range(12):
            v = j / 11
            q = (.17 - .085 * v) * (1 + .30 * math.sin(v * 10 + k * 1.9 + i * 1.57))
            pts.append((x + q * math.cos(t + v * 1.6), y + q * math.sin(t + v * 1.6) * .8, H * v))
            rad.append((.062 - .022 * v) * (1 + .25 * math.sin(v * 13 + k * 2.3 - i * 1.57)))
        g.tube(pts, rad, (a, b, a, c, b)[k % 5], 8)
    for k in range(13):                                                 # and fall over at the top
        t, R, dr = k * 2 * math.pi / 13 + i * .24, r.uniform(.26, .46), r.uniform(.45, 1.0)
        pts = [(x + R * s * math.cos(t), y + R * s * math.sin(t) * .8, H + .16 * math.sin(math.pi * min(1., s * 1.25)) - dr * s * s) for s in (0, .2, .4, .6, .8, 1.)]
        g.tube(pts, [.060, .056, .046, .036, .026, .010], (a, b)[k % 2], 7)
        for s in (1.15, 1.32):
            g.ball(x + R * s * math.cos(t), y + R * s * math.sin(t) * .8, H - dr * s * s * r.uniform(.9, 1.1), r.uniform(.018, .034), (a, b)[k % 2], 7)
    for k in range(9):
        g.ball(x + r.uniform(-.13, .13), y - .05 + r.uniform(-.08, .08), H + r.uniform(-.05, .15), r.uniform(.06, .12), a, 10)
    g.lathe([(.46, 0), (.40, .02), (0, .03)], x, y, 0, c, 26)
    for k in range(15):                                                 # a crown where it leaves the ground
        t, h, R = k * 2 * math.pi / 15 + i * .2, r.uniform(.14, .42), r.uniform(.30, .44)
        g.tube([(x + .16 * math.cos(t), y + .13 * math.sin(t), .02), (x + R * .8 * math.cos(t), y + R * .6 * math.sin(t), h * .8), (x + R * 1.15 * math.cos(t), y + R * .8 * math.sin(t), h)], [.055, .036, .012], (a, b)[k % 2], 7)
        if k % 3 == 0:
            g.ball(x + R * 1.35 * math.cos(t), y + R * .9 * math.sin(t), h + .07, .028, a, 7)
    g.build()


def golf_ball(K, i):
    """one eighth of a turn to the left in every frame"""
    x, y, R, g = X(K.u), D(K.y), 4.6 / 28., G('golf ball')
    g.ball(0, 0, 0, R, flat('#fbfaf6', .3, .6), 34)
    d = G('dimples noink')
    n = 70
    for k in range(n):                                                  # evenly over the ball
        z = 1 - 2 * (k + .5) / n
        q, t = math.sqrt(1 - z * z), k * 2.39996
        p = Vector((q * math.cos(t), q * math.sin(t), z))
        s = p.orthogonal().normalized()
        w = p.cross(s)
        d.poly([tuple(p * R * 1.004 + (s * math.cos(m * .785) + w * math.sin(m * .785)) * .0135) for m in range(8)], flat('#b4bccb', .7))
    e = G('stripe')                                                     # whose ball it is: a ring in the colour of the house
    tilt = Matrix.Rotation(1.05, 4, 'X')
    e.tube([tuple(tilt @ Vector((R * math.cos(m * .1964), R * math.sin(m * .1964), 0))) for m in range(33)], .0095, flat('#d8302c', .5), 6, False)
    with moved(T(x, y, R) @ turn(-45 * i, 'Y')):
        g.build()
        d.build()
        e.build()


V, P_, L__ = 'up_velvet', 'up_plaza', 'up_lobby'
THINGS = dict(
    van=dict(fn=van, room=V, u=1200, y=250, cell=(-130, 96, -152, 14), frames=5),
    van_ramp=dict(fn=van_ramp, room=V, u=1200, y=250, cell=(-134, -40, -46, 14)),
    van_leaf=dict(fn=van_leaf, room=V, u=1200, y=250, cell=(-130, -58, -132, -30)),
    load=dict(fn=load, room=V, u=1060, y=236, cell=(-24, 24, -42, 18), frames=9, den=4),
    piano_dolly=dict(fn=piano_dolly, room=V, u=940, y=243, cell=(-36, 36, -62, 8), den=4),
    moved_pram=dict(fn=moved_pram, room=V, u=1352, y=224, cell=(-42, 42, -74, 8), den=4),
    moved_bike=dict(fn=moved_bike, room=V, u=1203, y=224, cell=(-42, 42, -58, 8), den=4),
    heap=dict(fn=heap, room=V, u=940, y=236, cell=(-52, 56, -42, 8), den=4),
    number=dict(fn=number, room=V, u=1161, y=178, cell=(-22, 22, -24, 5), frames=12, den=5),
    hopscotch=dict(fn=hopscotch, room=V, u=780, y=240, cell=(-98, 104, -22, 6), den=4),
    lamp_goose=dict(fn=lamp('goose'), room=V, u=835.475, y=186, cell=(-7, 7, -36, 0), frames=2, cut=True),
    lamp_fringe=dict(fn=lamp('fringe'), room=V, u=1104.6, y=186, cell=(-7, 7, -36, 0), frames=2, cut=True),
    lamp_reader=dict(fn=lamp('reader'), room=V, u=1294.17, y=186, cell=(-7, 7, -36, 0), frames=2, cut=True),
    lamp_bottle=dict(fn=lamp('bottle'), room=V, u=1460.83, y=186, cell=(-7, 7, -36, 0), frames=2, cut=True),
    table=dict(fn=table, room=L__, u=1100, y=238, cell=(-72, 72, -48, 8)),
    table_late=dict(fn=table, room=L__ + '@late', u=1100, y=238, cell=(-72, 72, -48, 8)),
    cake_lemon=dict(fn=cake_lemon, room=L__, u=1153, y=226, cell=(-9, 9, -22, 5), den=6),
    soup_bowl=dict(fn=soup_bowl, room=L__, u=1090, y=230, cell=(-10, 10, -12, 5), frames=4, den=6),
    mop=dict(fn=mop, room=L__, u=1050, y=228, cell=(-10, 12, -62, 6), frames=4, den=4),
    mops_twelve=dict(fn=mops_twelve, room=L__, u=1182, y=219, cell=(-60, 60, -70, 8)),
    mops_twelve_late=dict(fn=mops_twelve, room=L__ + '@late', u=1182, y=219, cell=(-60, 60, -70, 8)),
    soup_spoon=dict(fn=soup_spoon, room=L__, u=1171, y=241, cell=(-6, 10, -20, 4), den=6),
    soup_ladle=dict(fn=soup_ladle, room=L__, u=600, y=284, cell=(-10, 6, -18, 4), den=6),
    soup_spill=dict(fn=soup_spill, room=L__, u=600, y=284, cell=(-46, 46, -14, 12)),
    door_twelve=dict(fn=door_twelve, room=V, u=1010, y=219, cell=(-14, 14, -55, 0), frames=5, cut=True),
    car_gate=dict(fn=car_gate, room='up_incline', u=16, y=344, cell=(-26, 28, -186, 8), frames=8),
    cloche=dict(fn=cloche, room='up_incline', u=480, y=290, cell=(-14, 14, -16, 16), frames=12, den=5),
    spout=dict(fn=spout, room=P_, u=910, y=291, cell=(-24, 24, -96, 8), frames=4),
    golf_ball=dict(fn=golf_ball, room=P_, u=1500, y=284, cell=(-7, 7, -13, 3), frames=8, den=8))
for r_, q_, u_, y_ in (('trolley_plaza', P_, 1560, 284), ('trolley_lobby', L__, 560, 284)):
    for l_ in ('', '_late'):
        e_ = dict(room=q_ + ('@late' if l_ else ''), u=u_, y=y_, den=4)
        THINGS[r_ + l_] = dict(e_, fn=cart, cell=(-32, 26, -52, 7), frames=4)
        THINGS[r_.replace('trolley', 'tipped') + l_] = dict(e_, fn=tipped, cell=(-76, 76, -52, 14), frames=2)
