"""The wedding photograph once more, small, for the one frame at Rosie's that has always been empty (make.py thing wedding).

wedding_small   20 x 16 units, a paper print with a white edge in the light of int_records; the foot is the middle of its lower edge

It is cut out of the finished photograph (game/assets/cards/wedding.webp, cards/wedding.py): the two, Dot on her chair, the table, the door behind
them. Of the thirty others only the colors are left at this size. print_small() is the picture itself, for a wall that is painted whole:
    from things.wedding import print_small
    geo.card(print_small(), x, z, X(20), 16 / 26.63, y=-.014, rough=.35, glow=.16, name='photo sharp')"""
import os

from PIL import Image, ImageEnhance, ImageFilter

from kit import art2d
from scn import core, geo
from scn.all import *

CARD = os.path.join(core.GAME, 'assets', 'cards', 'wedding.webp')
VIEW, CUT = (870., 62., 4.), (986., 1083., 153.5, 231.1)                        # left edge, upper edge and texels per unit of the card; what of it is shown


@art2d.cached
def _print(stamp, w=480, h=384, edge=20, v=2):
    im = Image.open(CARD).convert('RGB')
    x, y, k = VIEW
    im = im.crop([round(q) for q in ((CUT[0] - x) * k, (CUT[2] - y) * k, (CUT[1] - x) * k, (CUT[3] - y) * k)])
    im = im.resize((w - 2 * edge, h - 2 * edge), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.35)).enhance(1.05).filter(ImageFilter.UnsharpMask(5, 60, 2))
    o = Image.new('RGB', (w, h), '#fbf3e2')
    o.paste(im, (edge, edge))
    return o


def print_small():
    """path of the small print; drawn again when the photograph has changed"""
    return _print(os.path.getsize(CARD))


def wedding_small(K, i):
    y = -.014
    z = Z(K.y, y)
    geo.card(print_small(), X(K.u), z + 8 / 26.63, X(20), 16 / 26.63, y=y, rough=.35, glow=.34, name='photo noink sharp solid')


THINGS = dict(wedding_small=dict(fn=wedding_small, room='int_records', u=520.6, y=84., cell=(-13, 13, -19, 3), den=6))
