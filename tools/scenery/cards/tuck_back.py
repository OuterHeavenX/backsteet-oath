"""THE LAST PHOTOGRAPH: Mr. Tuck keeps the ticket house on Seagate Steps. The card in the window says BACK.
Night, everybody else has gone home; the one warm window. Behind the counter stands a man who has put his umbrella away: one hand on the wood,
a white cuff, no gloves. They lie on the sill, one over the other, and he does not look at them. For who looks twice: the till says NO SALE.
The light in the little house stays on while the picture fades (LIGHT)."""
import math
import os

import bpy
from PIL import Image, ImageDraw

from kit import art2d
from kit import pier as pr
from scn import core, geo, photo, sprites
from scn.all import *

ROOM = 'bw_steps@open'
STATE = 'tuck_back'
PROPS = False
VIEW = (650., 770., 138., 213.)
LIGHT = [(689, 741, 158, 190)]
SILL = 1.02                                                       # height of the window sill, metres
TOP = 1.075                                                       # .. and of the counter behind it


@art2d.cached
def _gloves(v=3):
    """a pair of white gloves, taken off finger by finger, one over the other; the fingers hang over the edge of the sill"""
    k, W, H = 4, 156, 150
    im = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, shade = '#3c2c48', '#bfb2cc'

    def glove(x, y, lean, side, c):
        q = lambda a, b: ((x + side * a + lean * b) * k, (y + b) * k)

        def finger(a0, b0, a1, b1, r, col):
            p0, p1 = q(a0, b0), q(a1, b1)
            d.line([p0, p1], fill=col, width=int(2 * r * k))
            for e in (p0, p1):
                d.ellipse((e[0] - r * k, e[1] - r * k, e[0] + r * k, e[1] + r * k), fill=col)
        fingers = [(-19.5, 14, -23, 56, 5.6), (-6.5, 16, -8, 70, 6.), (6.5, 16, 7, 72, 6.), (19.5, 14, 21, 62, 5.7), (22, -8, 38, 24, 6.2)]
        for grow, col in ((3.2, ink), (0, c)):
            d.polygon([q(-23 - grow, -34 - grow), q(23 + grow, -34 - grow), q(25.4 + grow, 16 + grow), q(-25.4 - grow, 16 + grow)], fill=col)
            for a0, b0, a1, b1, r in fingers:
                finger(a0, b0, a1, b1, r + grow, col)
        for a in (-9, 0, 9):                                      # three seams on the back of the hand
            d.line([q(a, -16), q(a * 1.15, 8)], fill=shade, width=int(2.4 * k))
        d.line([q(-23, -25), q(23, -25)], fill=shade, width=int(2.6 * k))
        d.line([q(0, -34), q(0, -25)], fill=ink, width=int(1.8 * k))
    glove(52, 44, -.10, -1, '#ddd2e6')
    glove(98, 40, .08, 1, '#fdfaf6')
    return im


POSE = dict(expr='smile', bare_n=True, bare_f=True, hf_at=('abs', 11.6, -21.6), hand_f='relax', eb_f='down', fist_ang_f=6.)      # one hand on the counter
CUFFS = (((5.9, -22.9), (9.6, -25.6), (.585, .81)), ((-6.9, -26.0), (-2.9, -27.8), (.404, .915)))      # where his sleeves end, and which way they point


def cuffed():
    """Mr. Tuck in his shirt cuffs, white under the gold braid: (picture, foot x, foot y, density)"""
    im, ox, oy, den = sprites.sharp('tuck', 'stand', 0, POSE)
    q = 4
    big = Image.new('RGBA', (im.width * q, im.height * q), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    at = lambda a, b: ((ox + a * den) * q, (oy + b * den) * q)
    for (x0, y0), (x1, y1), (dx, dy) in CUFFS:
        box = lambda e, r: [at(x0 - e * dy + dx * r, y0 + e * dx + dy * r), at(x1 + e * dy + dx * r, y1 - e * dx + dy * r)]
        for e, r0, r1, c in ((.06, 0., 1.16, '#2e1c2c'), (-.16, .10, .98, '#fdfaf4'), (-.16, .10, .34, '#d8cfe0')):
            a_, b_ = box(e, r0), box(e, r1)
            d.polygon([a_[0], a_[1], b_[1], b_[0]], fill=c)
    im = im.convert('RGBA')
    im.alpha_composite(big.resize(im.size, Image.LANCZOS))
    return im, ox, oy, den


def tuck(x, y, z, k, front, glow, tint):
    """x = his middle; he stands at the depth y behind the counter. The hand on the counter lies at the depth `front` once more: a drawing has no depth,
    and the counter would cut it off"""
    im, ox, oy, den = cuffed()
    u = k / (den * core.S)

    def put(name, pic, y_):
        f = os.path.join(core.CACHE, f'card_tuck_back_{name}_{den:g}.png')
        pic.save(f'{f}.{os.getpid()}', 'PNG')
        os.replace(f'{f}.{os.getpid()}', f)
        geo.card(f, x + (pic.width / 2 - ox) * u, z + (oy - pic.height / 2) * u / core.CT + (y - y_) * 8.652 / 26.63, pic.width * u, pic.height * u / core.CT, y=y_, glow=glow, rough=.9,
                 tint=tint, name='person tuck')
    put('man', im, y)
    hand = Image.new('RGBA', im.size, (0, 0, 0, 0))
    box = tuple(round(v) for v in (ox + 4.4 * den, oy - 29 * den, ox + 14 * den, oy - 19.5 * den))
    hand.paste(im.crop(box), box[:2])
    put('hand', hand, front)


def dress(K):
    photo.clear(560, 860)
    photo.dim(X(640), X(780), .34)                               # the lamp under the eaves is nearly out, ..
    photo.dim(X(705), X(730), 1.9, D(217) + .2, D(217) + 1.)     # .. the one inside is not
    photo.move('card sharp', -.425, .13, .53)                    # the card hangs in the left pane: he is meant to be seen
    d = D(217)
    for o in list(bpy.data.objects):
        if o.name.startswith(('price sharp flat', 'gloves on the sill')):
            bpy.data.objects.remove(o)
        elif o.type == 'LIGHT' and o.data.type != 'SUN' and X(705) <= o.location.x <= X(730) and d + .2 <= o.location.y <= d + 1.:
            o.location.y, o.location.z = d + .20, 2.55           # it hangs before him now, and higher than his hair
    geo.card(pr.placard(('ADULTS|50c', 'CHILDREN|25c', 'GROWN MEN', 'WHO SHOULD', 'KNOW BETTER|50c'), 240, 300, '#26333c', '#f0e6d0', pad=.122, wear=.3), X(673), 1.62, .78, .97, d - .055, .8, name='price sharp flat')
    # the till moves over to the plant and stands on the new counter
    photo.shift('window things', (X(715) - .17, X(715) + .23, d + .28, d + .64, .97, 1.44), .515, -.19, TOP - .98)
    g = G('counter')
    w0, w1 = X(689) - .3, X(741) + .3
    g.box(w0, w1, d + .11, d + .44, .90, TOP, wood('#8a5c3c', .4, .4, .2, along='x'), top=wood('#c08a58', .35, .35, .15, along='x'))
    g.box(w0, w1, d + .10, d + .13, TOP - .035, TOP + .004, wood('#d8a468', .35, .3, .1, along='x'))
    g.box(w0, w1, d + .62, d + .66, .90, 1.235, wood('#6a4632', .5, .5, .3, along='x'))              # boards along the wall behind him
    g.build()
    geo.card(pr.placard(('NO SALE',), 170, 56, '#fbf4dc', '#2a2430', font_='BebasNeue-Regular.ttf', border=False, pad=.08, wear=.1), X(715) + .03 + .515, 1.345 + TOP - .98, .25, .082, d + .165, .8, name='flag sharp')
    # his gloves on the sill
    geo.card(_gloves(), X(704.2), SILL - .055, .26, .25, d - .235, .9, name='gloves sharp')
    # he stands behind the counter; the line of its far edge runs 22.7 units over his feet
    k, y = .79, d + .47
    z = TOP + (SY(TOP, d + .44) - SY(TOP, y)) / 26.63 - 22.7 * k / 26.63
    x = X(713.4)
    g = G('under his hand')
    c = (x + 11.8 * k / 28, d + .33)
    g.poly([(c[0] + .13 * math.cos(math.tau * i / 24), c[1] + .055 * math.sin(math.tau * i / 24), TOP + .004) for i in range(24)], flat('#8a5a38', .6))
    g.build()
    tuck(x, y, z, k, d + .095, .26, '#fff0e2')
