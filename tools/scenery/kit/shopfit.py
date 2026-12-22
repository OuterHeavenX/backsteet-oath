"""Shop fittings: the things of the trade that tell what a room is for. Diner, garage, gym, record shop and radio, noodle
house, bookshop, canteen, signal box, arcade, pharmacy, bait shop, developer's site office.

    from kit import shopfit as sf
    sf.back_bar(K, 300, 460)                         # stands against the wall
    sf.pie_case(K, 420, z=.92)                       # stands on it: z = metres above the floor
    sf.kitchen_pass(K, 60, 190, 84, 140, wall=f)     # opening in the wall f (anything with a list `holes`, like Face)
    sf.heavy_bag(K, 340, 222, name='bag2')           # hangs from the ceiling over floor line 222 and swings in the game

u, u0, u1 are screen units along the wall. Things that STAND take y = screen line of their front foot; y=None puts their back
against the wall. Things that HANG take y0 (top) and y1 (bottom), or y = the middle, as screen lines on the wall. Sizes in
metres say so. `power` scales the lamps of a thing (0 = none). What moves is registered under `name`: give a second one of
the same kind another name; name=None keeps it still.
"""
import functools
import hashlib
import inspect
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

from scn import core, geo, rig, sprites
from scn.all import *
from . import art2d, props
from .arch import R, Shop, curtain, pottery, rubber
from .art2d import BLU, CREAM, GRN, INK, PNK, RED, YEL, fit, font, line
from .street import cat, floor

BEBAS, BUNGEE, OLEO, LOBSTER, ALFA = 'BebasNeue-Regular.ttf', 'Bungee-Regular.ttf', 'OleoScript-Bold.ttf', 'Lobster-Regular.ttf', 'AlfaSlabOne-Regular.ttf'
MARKER, BARLOW, STENCIL, RYE = 'PermanentMarker-Regular.ttf', 'BarlowCondensed-Bold.ttf', 'StardosStencil-Bold.ttf', 'Rye-Regular.ttf'
PAPER = ('#f4efe4', '#efe6d0', '#f0e2b8', '#e4ecec', '#f2d8d0')


# ================================================================================================= tools for this file
def _art(f):
    """a picture drawn once and kept, like art2d.cached, but a changed drawing is noticed"""
    src = hashlib.md5(inspect.getsource(f).encode()).hexdigest()

    @functools.wraps(f)
    def g(*a, **k):
        p = os.path.join(art2d.DIR, f'sf{f.__name__}_{hashlib.md5(repr((src, a, sorted(k.items()))).encode()).hexdigest()[:12]}.png')
        if not os.path.exists(p):
            f(*a, **k).save(f'{p}.{os.getpid()}', 'PNG')
            os.replace(f'{p}.{os.getpid()}', p)
        return p
    return g


def _front(y, dp):
    """depth in metres of the front of a thing dp deep: y = line of its front foot, None = back against the wall"""
    return -dp - .015 if y is None else D(y)


def _pic(path, x, z, w, h, y=-.012, **k):
    return card(path, x, z, w, h, y=y, name='card sharp', **k)


def _word(t, x, z, h, c, y, font_=BEBAS, w=None, rot=0., align='CENTER'):
    """small flat letters painted on something"""
    return text(t, x, z, h, flat(c) if isinstance(c, str) else c, font_, y=y - .004, ext=.002, bev=0, name='t sharp', width=w, rot=rot, align=align)


def _at(d, t, name, size, cx, cy, c, w):
    """one line of lettering centred on (cx, cy), at most w wide"""
    f = fit(d, t, name, w, size)
    a, b, e, h = d.textbbox((0, 0), t, font=f)
    d.text((cx - (a + e) / 2, cy - (b + h) / 2), t, font=f, fill=c)


def _plaque(g, t, x, z, w, h, y, bg='#f4efe4', fg=INK, font_=BEBAS, k=.62, rim=None):
    """little sign board with one line of lettering"""
    if rim:
        g.box(x - w / 2 - .015, x + w / 2 + .015, y - .004, y + .012, z - h / 2 - .015, z + h / 2 + .015, rim)
    g.box(x - w / 2, x + w / 2, y - .012, y, z - h / 2, z + h / 2, flat(bg, .5))
    ob = _word(t, x, z, h * k, fg, y - .012, font_)
    if ob.dimensions.x > w * .9:
        ob.scale = (w * .9 / ob.dimensions.x,) * 2 + (1,)


def _cup(g, x, y, z, c='#f4efe4', r=.042, h=.085, drink=None):
    g.lathe([(r * .7, 0), (r, h), (r * .86, h), (r * .7, h * .75), (0, h * .75)], x, y, z, flat(c, .25), 12)
    if drink:
        g.lathe([(0, h * .82), (r * .84, h * .82)][::-1], x, y, z, flat(drink, .1), 12)


def _plate(g, x, y, z, r=.13, c='#f4efe4'):
    g.lathe([(r * .5, 0), (r, .022), (r * .95, .024), (r * .5, .008), (0, .008)], x, y, z, flat(c, .25), 18)


def _bottle(g, x, y, z, h=.26, r=.04, c='#2f6a4c', cap='#c8302e', label=None, n=10):
    g.lathe([(r * .9, 0), (r, .01), (r, h * .56), (r * .36, h * .76), (r * .34, h * .94)], x, y, z, flat(c, .12, .6), n)
    g.lathe([(r * .42, h * .92), (r * .42, h), (0, h)], x, y, z, flat(cap, .4), 8)
    if label:
        g.lathe([(r * 1.03, h * .16), (r * 1.03, h * .44)], x, y, z, flat(label, .7), n)


def _tin(g, x, y, z, r=.05, h=.13, c='#c8302e', band='#efe8da', n=14):
    g.lathe([(r, 0), (r, h), (r * .9, h), (0, h - .006)], x, y, z, flat(c, .35), n)
    if band:
        g.lathe([(r * 1.02, h * .3), (r * 1.02, h * .72)], x, y, z, flat(band, .6), n)


def _pot(g, x, y, z, r=.14, h=.16, mat=None, lid=True, ears=True):
    m = mat or steel()
    g.lathe([(r * .94, 0), (r, .015), (r, h), (r * .93, h), (r * .93, h * .6), (0, h * .6)], x, y, z, m, 20)
    if lid:
        g.lathe([(r * 1.02, h), (r * .8, h + .03), (.02, h + .045), (.02, h + .07), (0, h + .072)], x, y, z, m, 20)
    if ears:
        for s in (-1, 1):
            g.tube([(x + s * r, y - .03, z + h * .72), (x + s * (r + .04), y - .03, z + h * .72), (x + s * (r + .04), y + .03, z + h * .72), (x + s * r, y + .03, z + h * .72)], .008, m, 5)


def _flap(g, x, y, z, w=.3, h=.02, dp=.2, c='#f4efe4', a=0.):
    """a sheet, folder or book lying flat, turned by a"""
    g.rbox(x, y, z, w, dp, h, a, flat(c, .7))


def _hang(objs, at):
    """moves objects built around the origin to at = (x, y, z)"""
    for o in objs:
        o.location = at


def ss(c='#b9bec6', rough=.3):
    """kitchen steel for rooms: only half a mirror, so that it stays bright where there is nothing bright to reflect"""
    return metal(c, rough, 0., .35, .55)


def _chr(): return ss('#d2d6dc', .2)
def _ste(): return metal('#8b9098', .4, .2, .45, .5)
def _bra(): return metal('#dca94c', .28, 0., .3, .55)
def _cop(): return metal('#cc7f50', .34, 0., .3, .55)


def _dark():
    return flat('#1a1820', .5)


@_art
def _crew(cid, anim, i, dress, kit):
    """a townsperson with work clothes painted on: cook (paper hat, apron), hard (helmet), cap, phones, wraps"""
    im, ox, oy = sprites.frame(cid, anim, i)
    if dress:
        im = sprites.redress(im, dress)
    im = im.copy()
    al = im.split()[3]
    W, H = im.size
    top = al.getbbox()[1]
    head = al.crop((0, top, W, top + int(H * .22))).getbbox()
    hx0, hx1 = head[0], head[2]
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    w = hx1 - hx0
    if 'cook' in kit:
        d.polygon([(hx0 + 1, top + 13), (hx0 + 4, top), (hx1 - 9, top), (hx1 - 6, top + 11)], fill='#f6f2e8', outline=INK, width=2)
        d.line((hx0 + 2, top + 9, hx1 - 7, top + 8), fill='#c8b8a8', width=2)
    if 'hard' in kit:
        d.pieslice((hx0, top - 1, hx1 - 3, top + 27), 180, 360, fill='#e8b830', outline=INK, width=2)
        d.rectangle((hx0 - 1, top + 11, hx1, top + 14), fill='#e8b830', outline=INK)
    if 'cap' in kit:
        d.pieslice((hx0, top - 1, hx1 - 4, top + 24), 180, 360, fill=RED, outline=INK, width=2)
        d.rectangle((hx1 - 16, top + 10, hx1 + 3, top + 13), fill=RED, outline=INK)
    if 'phones' in kit:
        d.arc((hx0 + 5, top - 3, hx1 - 9, top + 30), 180, 340, fill='#2a2a34', width=4)
        d.ellipse((hx0 + w * .32, top + 13, hx0 + w * .32 + 12, top + 27), fill='#e8b830', outline=INK, width=2)
    keep = Image.new('L', im.size, 0)
    keep.paste(255, (0, max(0, top - 3), W, H))
    im.alpha_composite(ov)
    if 'cook' in kit:                                                  # apron: whitens the front of the body between chest and knee
        px, bb = im.load(), im.getbbox()
        y0, y1 = top + int((bb[3] - top) * .42), top + int((bb[3] - top) * .74)
        for yy in range(y0, y1):
            xs = [x for x in range(W) if px[x, yy][3] > 200]
            if xs:
                a, b = xs[0], xs[-1]
                for x in range(int(a + (b - a) * .34), b):
                    r, g_, b_, q = px[x, yy]
                    v = (r * .3 + g_ * .59 + b_ * .11) / 255
                    if v > .16 and not (r > 150 and b_ < 140 and r - b_ > 60):
                        px[x, yy] = tuple(int(c * (.55 + .5 * min(1, v * 1.5))) for c in (238, 232, 218)) + (q,)
    return im


def _worker(name, cid, x, y, z=0., kit=('cook',), anim='talk', n=4, fps=3., wait=(2, 6), clip=None, dress=0, glow=.4, flip=False, k=1., tint=None):
    """somebody at work behind a counter or a pane, moving now and then. name=None: stands still"""
    n = min(n, sprites.count(cid, anim)) if name else 1
    obs = []
    for i in range(n):
        im, ox, oy = sprites.frame(cid, anim, i)
        q = k / (2 * S)
        dx = (im.width / 2 - ox) * q * (-1 if flip else 1)
        obs.append(card(_crew(cid, anim, i, dress, tuple(kit)), x + dx, z + (oy - im.height / 2) * q / CT, im.width * q, im.height * q / CT, y=y, glow=glow, flip=flip, rough=.9, tint=tint, name='person ' + cid))
    if name:
        def pose(i):
            for j, o in enumerate(obs):
                o.hide_render = j != i
        pose(0)
        b = geo.bounds(obs, 1.)
        if clip:
            b = (max(b[0], clip[0]), min(b[1], clip[1]), max(b[2], clip[2]), min(b[3], clip[3]))
        core.K.anim(name, b, n, fps, pose, wait=list(wait), runs=2)
    return obs


# ================================================================================================= DINER
def _food(d, kind, x, y, s):
    """little painted food for menus; s = half its width in texels"""
    E = lambda a, b, c, e, f, o=INK, w=2: d.ellipse((x + a * s, y + b * s, x + c * s, y + e * s), fill=f, outline=o, width=w)
    B = lambda a, b, c, e, f, r=.1, o=INK: d.rounded_rectangle((x + a * s, y + b * s, x + c * s, y + e * s), max(1, r * s), fill=f, outline=o, width=2)
    if kind == 'burger':
        d.pieslice((x - s, y - .8 * s, x + s, y + .7 * s), 180, 360, fill='#d8903c', outline=INK, width=2)
        for a, b in ((-.5, -.45), (-.1, -.6), (.3, -.5), (.6, -.3), (0, -.3)):
            E(a, b, a + .12, b + .08, '#f8e8c0', None, 0)
        d.polygon([(x - s, y - .04 * s)] + [(x - s + k * .25 * s, y + (.2 if k % 2 else .06) * s) for k in range(1, 8)] + [(x + s, y - .04 * s)], fill='#6ab04a')
        B(-.95, .08, .95, .34, '#6a3420')
        d.polygon([(x - .9 * s, y + .06 * s), (x + .9 * s, y + .06 * s), (x + .5 * s, y + .34 * s), (x + .2 * s, y + .1 * s)], fill='#f0b830')
        B(-.92, .34, .92, .66, '#d8903c', .16)
    elif kind == 'eggs':
        E(-1, -.45, 1, .55, '#f4efe4')
        E(-.7, -.35, .15, .3, '#ffffff', None, 0)
        E(-.1, -.2, .8, .42, '#ffffff', None, 0)
        E(-.42, -.18, -.1, .1, '#f0b020', None, 0)
        E(.2, -.02, .52, .26, '#f0b020', None, 0)
        for k in range(3):
            d.line((x - .75 * s, y + (.2 + k * .1) * s, x + .05 * s, y + (.28 + k * .08) * s), fill='#a8402c', width=max(2, int(.06 * s)))
    elif kind == 'pie':
        d.polygon([(x - s, y - .1 * s), (x + .9 * s, y - .5 * s), (x + .9 * s, y - .2 * s), (x - s, y + .35 * s)], fill='#a02830', outline=INK)
        d.polygon([(x - s, y - .12 * s), (x + .9 * s, y - .72 * s), (x + 1.0 * s, y - .35 * s)], fill='#e0a04c', outline=INK)
        d.polygon([(x - s, y + .3 * s), (x + .9 * s, y - .22 * s), (x + .9 * s, y - .02 * s), (x - .9 * s, y + .5 * s)], fill='#e0a04c', outline=INK)
        E(.35, -1.0, .85, -.5, '#fff8ea')
    elif kind == 'shake':
        d.polygon([(x - .42 * s, y - .5 * s), (x + .42 * s, y - .5 * s), (x + .26 * s, y + .8 * s), (x - .26 * s, y + .8 * s)], fill='#f0a8b8', outline=INK)
        E(-.5, -.85, .5, -.3, '#fff8ea')
        E(-.12, -1.05, .14, -.8, '#d8202c')
        d.line((x + .2 * s, y - .6 * s, x + .5 * s, y - 1.1 * s), fill=RED, width=max(2, int(.1 * s)))
        E(-.4, .74, .4, .95, '#d8d8e0')
    elif kind == 'cup':
        d.arc((x + .3 * s, y - .25 * s, x + .95 * s, y + .4 * s), 270, 90, fill=INK, width=max(3, int(.14 * s)))
        d.polygon([(x - .6 * s, y - .45 * s), (x + .6 * s, y - .45 * s), (x + .4 * s, y + .6 * s), (x - .4 * s, y + .6 * s)], fill='#f4efe4', outline=INK)
        E(-.6, -.6, .6, -.3, '#4a2418')
        for k in (-.25, .1):
            d.arc((x + k * s, y - 1.1 * s, x + (k + .25) * s, y - .7 * s), 90, 270, fill='#b8a8a0', width=3)
            d.arc((x + (k - .1) * s, y - .85 * s, x + (k + .15) * s, y - .55 * s), 270, 90, fill='#b8a8a0', width=3)
    elif kind == 'bowl':
        for k in range(5):
            d.arc((x + (-.62 + k * .22) * s, y - .5 * s, x + (-.25 + k * .22) * s, y + .1 * s), 180, 20, fill='#f0c050', width=max(2, int(.09 * s)))
        E(.05, -.55, .5, -.12, '#fff8ea')
        E(.17, -.45, .38, -.24, '#f0a020', None, 0)
        d.pieslice((x - .9 * s, y - .9 * s, x + .9 * s, y + .75 * s), 0, 180, fill='#c8302e', outline=INK, width=2)
        B(-.95, -.16, .95, .02, '#f4efe4', .05)
        d.line((x - .5 * s, y - .2 * s, x - 1.05 * s, y - 1.0 * s), fill='#8a4a2a', width=max(2, int(.08 * s)))
        d.line((x - .4 * s, y - .2 * s, x - .85 * s, y - 1.05 * s), fill='#8a4a2a', width=max(2, int(.08 * s)))
    elif kind == 'bun':
        for a in (-.55, .1):
            E(a - .3, -.35, a + .5, .4, '#fff4e0')
            d.line((x + (a + .1) * s, y - .32 * s, x + (a + .02) * s, y - .05 * s), fill='#c8a888', width=2)
            d.line((x + (a + .1) * s, y - .32 * s, x + (a + .24) * s, y - .06 * s), fill='#c8a888', width=2)
        B(-1, .3, 1, .62, '#b08040')
    elif kind == 'stew':
        E(-.95, -.4, .95, .55, '#3a3a44')
        E(-.8, -.32, .8, .36, '#8a3a1c', None, 0)
        for a, b, c in ((-.45, -.12, '#e88a30'), (.1, -.2, '#d8c070'), (.35, .05, '#e88a30'), (-.15, .08, '#6a9a3a'), (-.6, .06, '#d8c070')):
            E(a, b, a + .22, b + .17, c, None, 0)


MENU_DINER = (('BURGERS', 'burger', ('PLAIN 1.95', 'CHEESE 2.25', 'PATTY MELT 3.25')), ('EGGS', 'eggs', ('ANY WAY 1.40', 'HASH 1.95', 'STEAK 4.75')),
              ('PIE', 'pie', ('APPLE 1.20', 'CHERRY 1.25', 'COCONUT 1.35')), ('SHAKES', 'shake', ('VANILLA 1.10', 'CHOC 1.10', 'MALT 1.25')),
              ('COFFEE', 'cup', ('BOTTOMLESS .50', 'TO GO .60', 'DECAF NO')))


@_art
def _menu(head, food, rows, w=260, h=170, bg='#fff2d4', bar='#c8302e', fg='#2a1c24', slip=None):
    """one lit panel of a menu; slip = number of a letter of the heading that has slid down"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    hh = int(h * .29)
    d.rectangle((0, 0, w, hh), fill=bar)
    f = fit(d, head, BUNGEE, w * .62, hh * .92)
    x, y = 10, hh / 2 - sum(d.textbbox((0, 0), head, font=f)[1::2]) / 2
    for k, c in enumerate(head):
        if k == slip:
            t = Image.new('RGBA', (int(hh * 1.4),) * 2)
            ImageDraw.Draw(t).text((hh * .3, 0), c, font=f, fill='#fff8ea')
            t = t.rotate(-24, Image.BICUBIC)
            im.alpha_composite(t, (int(x - hh * .3), int(y + hh * .16)))
        else:
            d.text((x, y), c, font=f, fill='#fff8ea')
        x += d.textlength(c, font=f)
    _food(d, food, w - hh * .78, hh * .74, hh * .60)
    n = len(rows)
    rh = (h - hh - 8) / n
    f = font(BEBAS, rh * .98)
    while max(d.textlength(t, font=f) for t in rows) > w - 34:
        f = font(BEBAS, f.size - 1)
    for k, t in enumerate(rows):
        a, b = t.rsplit(' ', 1)
        yy = hh + 6 + rh * (k + .5) - sum(d.textbbox((0, 0), 'H', font=f)[1::2]) / 2
        d.text((10, yy), a, font=f, fill=fg)
        d.text((w - 10 - d.textlength(b, font=f), yy), b, font=f, fill=bar)
    return im


def menu_boards(K, u0, u1, y0, y1, menu=MENU_DINER, title=None, bg='#fff2d4', bar='#c8302e', rim=None, glow=.95, slip=(3, 2), power=46, name='menu'):
    """lit menu panels in a chrome frame, one per (HEADING, food, rows): about 34 u wide and 24 high each can be read; the last panel flickers"""
    g, x0, x1, z0, z1, n = G('menu boards'), X(u0), X(u1), Z(y1), Z(y0), len(menu)
    g.box(x0 - .06, x1 + .06, -.20, .0, z0 - .06, z1 + .06, rim or _chr())
    w = (x1 - x0) / n
    for k in range(n):
        g.box(x0 + w * k + .025, x0 + w * (k + 1) - .025, -.215, -.19, z0, z1, flat('#2a2028'))
    for s in (x0 + .25, x1 - .25):
        g.tube([(s, -.1, z1 + .06), (s, -.1, z1 + .5)], .014, _ste(), 6)
    if title:
        g.box((x0 + x1) / 2 - .9, (x0 + x1) / 2 + .9, -.16, -.05, z1 + .06, z1 + .40, paint(bar, .3, .1, .2))
        _word(title, (x0 + x1) / 2, z1 + .22, .22, '#fff4d8', -.165, LOBSTER)
    g.build()
    ob = []
    for k, (head, food, rows) in enumerate(menu):
        with grab() as o:
            _pic(_menu(head, food, tuple(rows), max(120, int(w * 230)), max(90, int((z1 - z0) * 230)), bg, bar, slip=slip[1] if slip and slip[0] == k else None),
                 x0 + w * (k + .5), (z0 + z1) / 2, w - .05, z1 - z0, y=-.222, glow=glow)
        ob.append(o)
    if name and n > 1:
        a = U(x0 + w * (n - 1))
        K.flicker(name, (a, u1, y0 - 1, y1 + 1), ob[-1], 'buzz', every=[14, 40])
    if power:
        light('AREA', ((x0 + x1) / 2, -.5, (z0 + z1) / 2), power, '#ffe6b8', x1 - x0, (math.radians(-35), 0, 0), .4)


@_art
def _ticket(i=0):
    r = random.Random(i * 11 + 4)
    im = Image.new('RGBA', (60, 100), ('#f6f2e2', '#f2e08a', '#cfe6c8', '#f0c8c0')[i % 4])
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 60, 14), fill=(GRN, RED, BLU)[i % 3])
    for k in range(r.randint(3, 6)):
        y = 24 + k * 12
        d.line((7, y, r.randint(26, 50), y + r.randint(-1, 1)), fill='#3a3a5a', width=4)
    if i % 3 == 1:
        d.ellipse((16, 60, 50, 90), outline=RED, width=4)
    return im


def _tickets(xs, z, y, w=.13, h=.215):
    r = R()
    for k, x in enumerate(xs):
        _pic(_ticket(r.randrange(12)), x, z - h / 2 + r.uniform(-.02, .01), w, h, y=y - .004 * (k % 3), rot=r.uniform(-.07, .07), glow=.12)


def order_wheel(K, x, y, z, r=.31, name='wheel', n=8):
    """ticket carousel hanging from above; x, y, z in metres = middle of the wheel. Somebody gives it a turn now and then"""
    s = G('wheel stalk')
    s.tube([(x, y, z + .05), (x, y, z + .30)], .014, _chr(), 6)
    s.build()
    m = flat('#c4c8d0', .25, .6, .8)
    with grab() as o:
        g = G('order wheel')
        g.lathe([(r - .02, -.012), (r, 0), (r - .02, .012), (r - .035, 0), (r - .02, -.012)], 0, 0, 0, m, 26)
        g.lathe([(.05, -.03), (.05, .03), (0, .05)], 0, 0, 0, m, 12)
        for k in range(n):
            a = 2 * math.pi * k / n
            c, q = math.cos(a), math.sin(a)
            g.tube([(0, 0, 0), (r * c, r * q, 0)], .008, m, 4)
            if k in (0, 1, 3, 4, 6):
                w, h, t = .075, .23, flat(('#f6f2e2', '#f2e08a', '#cfe6c8', '#f6f2e2', '#f0c8c0')[k % 5], .8)
                e = r + .008
                g.poly([(e * c - q * w, e * q + c * w, -.02), (e * c + q * w, e * q - c * w, -.02), (e * c + q * w, e * q - c * w, -h), (e * c - q * w, e * q + c * w, -h)], t)
                for j in range(3):
                    zz = -.07 - j * .045
                    g.poly([(1.02 * e * c - q * w * .7, 1.02 * e * q + c * w * .7, zz), (1.02 * e * c + q * w * .5, 1.02 * e * q - c * w * .5, zz),
                            (1.02 * e * c + q * w * .5, 1.02 * e * q - c * w * .5, zz - .014), (1.02 * e * c - q * w * .7, 1.02 * e * q + c * w * .7, zz - .014)], flat('#4a4a6a'))
        g.build([(x, y, z)])
    if name:
        def turn(i):
            for q in o:
                q.rotation_euler = (0, 0, -.35 + i * 2 * math.pi / 12)
        K.anim(name, geo.bounds(o, 2.), 12, 10, turn, wait=[6, 14], runs=1)


def kitchen_pass(K, u0, u1, y0, y1, wall=None, cook='towna', dress=0, lamps=3, sign='HURRY IS 25¢ EXTRA', tint='#e8e2d0', power=120, name='pass'):
    """hatch to a lit kitchen with a cook at work, heat lamps, ticket rail and order wheel. Cuts its hole into `wall` (anything with a list
    `holes`: call this before wall.done()). Returns the hole (x0, x1, z0, z1) in metres. Best 90 to 200 u wide, 46 to 66 high"""
    x0, x1, z0, z1 = X(u0), X(u1), Z(y1), Z(y0)
    r, w = R(), x1 - x0
    if wall is not None:
        wall.holes.append((x0, x1, z0, z1))
    g, zf, st = G('kitchen'), z0 - 1.02, ss('#9aa0a8')
    s = Shop(g, x0, x1, z1 - zf + .55 + zf, 2.0, tiles(tint, .22, .11, '#8a8478', .25, .7), checker('#7a6a60', '#c8bca8', .3), flat('#cfc6b4'), .5, .3, zf)
    yb = s.y1
    # back wall: hood, griddle with pans, shelf, refrigerator, clock
    hx0, hx1 = x0 + w * .30, x0 + w * .30 + min(2.4, w * .48)
    g.prism([(yb - .75, zf + 1.86), (yb, zf + 1.86), (yb, zf + 2.6), (yb - .35, zf + 2.6)], hx0, hx1, st)
    g.box(hx0 - .02, hx1 + .02, yb - .78, yb - .72, zf + 1.80, zf + 1.90, st)
    for k in range(4):                                                 # filters in the hood
        a, b = hx0 + .08 + k * (hx1 - hx0 - .08) / 4, hx0 + (k + 1) * (hx1 - hx0 - .08) / 4
        for q in range(6):
            t = .10 + q * .13
            g.box(a, b, yb - .75 + .40 * t - .012, yb - .75 + .40 * t, zf + 1.86 + .74 * t - .03, zf + 1.86 + .74 * t + .02, _dark())
    g.box(hx0, hx1, yb - .72, yb, zf, zf + .90, paint('#2a2a32', .4, .2, .6))
    g.box(hx0 - .02, hx1 + .02, yb - .74, yb, zf + .88, zf + .94, st)
    for k in range(3):
        a = hx0 + (hx1 - hx0) * (k + .5) / 3
        g.lathe([(.17, 0), (.19, .05), (.18, .05), (0, .02)], a, yb - .38, zf + .97, iron(), 16)
        g.tube([(a + .15, yb - .45, zf + 1.0), (a + .36, yb - .62, zf + 1.05)], .018, _dark(), 6)
        for q in range(5):                                             # gas flames under the pan
            g.poly([(a - .13 + q * .055, yb - .60, zf + .945), (a - .09 + q * .055, yb - .60, zf + .945), (a - .11 + q * .055, yb - .60, zf + .985)], emit('#5a9aff', 6, 2.6))
        for q in range(2):
            g.ball(a + r.uniform(-.09, .09), yb - .38, zf + 1.0, .055, flat(r.choice(['#6a3420', '#e8b030', '#c84a30', '#f0e0b0'])), 8, rz=.03)
    s.shelf(x0 - .3, hx0 - .1, zf + 1.42, .3, st)
    s.goods(x0 - .3, hx0 - .1, zf + 1.42, colors=('#c84a3a', '#e8d8b0', '#4a7a6a', '#d89a3a'), h=(.16, .30))
    s.shelf(x0 - .3, hx0 - .1, zf + 1.92, .3, st)
    s.goods(x0 - .3, hx0 - .1, zf + 1.92, kind='box', h=(.14, .28))
    fx = hx1 + .35
    if x1 - fx > .4:
        g.box(fx, fx + .85, yb - .7, yb, zf, zf + 2.0, st)
        g.box(fx + .03, fx + .82, yb - .73, yb - .7, zf + .85, zf + 1.96, st)
        g.tube([(fx + .10, yb - .77, zf + 1.05), (fx + .10, yb - .77, zf + 1.55)], .018, _chr(), 6)
        _pic(_note('86 THE|MEATLOAF', '#f2e08a'), fx + .48, zf + 1.45, .34, .30, y=yb - .74, rot=.08, glow=.2)
    for k in range(5):                                                 # pans on hooks in front of the hood
        a = hx0 + .15 + k * (hx1 - hx0 - .3) / 4
        q = r.uniform(.09, .14)
        g.lathe([(0, .0), (q, 0), (q * 1.05, -.05)], a, yb - .82, zf + 1.60 - q, _cop() if k % 2 else iron(), 14, 'y')
        g.box(a - .012, a + .012, yb - .84, yb - .82, zf + 1.60, zf + 1.80, iron())
    # worktop on the kitchen side and the ledge towards the room
    g.box(x0 - .4, x1 + .4, .32, .95, zf + .86, zf + .92, st)
    g.box(x0 - .05, x1 + .05, -.30, .34, z0 - .05, z0 + .004, st)
    g.box(x0 - .05, x1 + .05, -.31, -.29, z0 - .09, z0 + .012, ss('#dcdfe4', .2))
    for a, b, c, e in ((x0 - .07, x0 + .005, z0, z1), (x1 - .005, x1 + .07, z0, z1), (x0 - .07, x1 + .07, z1 - .005, z1 + .07)):
        g.box(a, b, -.05, .31, c, e, ss())
    for a in (x0 + .25, x1 - .25):
        g.tube([(a, -.24, z0 - .06), (a, -.01, z0 - .34)], .014, _chr(), 6)
    # ticket rail
    g.box(x0 + .1, x1 - .1, -.10, -.06, z1 - .10, z1 - .05, st)
    # plates waiting
    px = x0 + .32
    for kind in ('burger', 'eggs', 'pie', 'soup', 'burger'):
        if px > x1 - .7:
            break
        _plate(g, px, -.08, z0 + .006, .145, r.choice(['#f4efe4', '#e8d8b8', '#cfe0e0']))
        _dish(g, px, -.08, z0 + .02, kind)
        px += r.uniform(.36, .56)
    g.lathe([(.06, 0), (.055, .012), (.05, .03), (.03, .05), (0, .056)], x1 - .30, -.14, z0 + .006, _bra(), 14)
    g.ball(x1 - .30, -.14, z0 + .068, .012, _bra(), 7)
    with grab() as hot:
        h = G('heat lamps')
        for k in range(lamps):
            a = x0 + w * (k + .5) / lamps * .82 + w * .02
            h.tube([(a, .14, z1 + .1), (a, .14, z1 - .20)], .009, rubber(), 5)
            h.lathe([(.03, .16), (.05, .15), (.125, .03), (.13, 0), (.11, 0)], a, .14, z1 - .36, metal('#d8804a', .35, 0., .2, .5), 16)
            h.ball(a, .14, z1 - .375, .062, emit('#ff8a3a', 18, 4.), 10, rz=.05)
        h.build()
        if power and lamps:
            light('AREA', ((x0 + x1) / 2 - w * .07, .10, z1 - .40), power * .55, '#ff8a38', w * .75, (0, 0, 0), .25)
    if power:
        light('AREA', ((x0 + x1) / 2, 1.35, zf + 2.75), power * max(1., w / 3.4), '#ffeccc', min(w, 3.2), (0, 0, 0), 1.)
        light('AREA', ((x0 + x1) / 2, .45, z1 + .25), power * .5, '#fff0d8', w * .8, (math.radians(58), 0, 0), .4)
    n = max(3, int(w / .42))
    _tickets([x0 + .22 + k * .17 + (.30 if k > 2 else 0) for k in range(min(n, 8)) if k != 5 and x0 + .6 + k * .17 < x1 - 1.0], z1 - .075, -.105)
    order_wheel(K, x1 - .52, -.17, z1 - .16, name=name and name + '_wheel')
    if sign:
        _plaque(g, sign, x0 + w * .36, z1 + .19, min(1.5, w * .36), .17, -.012, '#c8302e', '#fff4d8', BEBAS, .66, _chr())
    g.build()
    if cook:
        _worker(name and name + '_cook', cook, x0 + w * .60, 1.12, zf, ('cook',), dress=dress, glow=.3, clip=(u0 + 1, u1 - 1, y0 + 1, y1 - 1), wait=(1.5, 5))
    if name:
        K.add_ambient('steam', U(x0 + .5), SY(z0 + .1, -.1), rate=1.4)
        K.glow(U(x0 + w * .45), SY(z0, -.1), 40, '#ffb070', .10)
    return x0, x1, z0, z1


def _dish(g, x, y, z, kind):
    if kind == 'burger':
        b = flat('#c8803a', .6)
        g.lathe([(.075, 0), (.08, .02), (.07, .03)], x - .03, y, z, b, 14)
        g.lathe([(.085, .03), (.085, .05)], x - .03, y, z, flat('#5a2a1c'), 14)
        g.lathe([(.09, .05), (.092, .06), (.07, .065)], x - .03, y, z, flat('#6aa844'), 12)
        g.lathe([(.083, .062), (.082, .09), (.055, .118), (0, .128)], x - .03, y, z, b, 14)
        g.tube([(x - .03, y, z + .12), (x - .03, y, z + .2)], .004, flat('#e8d8b0'), 4)
        for k in range(7):
            a = k * 1.9
            g.tube([(x + .07 + .02 * math.cos(a), y + .03 * math.sin(a), z + .01 + .006 * k), (x + .13 + .015 * math.sin(a), y - .03 + .02 * k * .5, z + .02 + .007 * k)], .008, flat('#f0c050'), 4)
    elif kind == 'eggs':
        for a in (-.05, .05):
            g.lathe([(.05, 0), (.04, .008), (0, .01)], x + a, y - .02, z + .002, flat('#fffaf0', .3), 12)
            g.ball(x + a, y - .02, z + .012, .02, flat('#f0a820', .2), 8, rz=.014)
        for k in range(2):
            g.box(x - .08, x + .08, y + .05 + k * .03, y + .07 + k * .03, z + .004, z + .02, flat('#a8402c'))
    elif kind == 'pie':
        g.poly([(x - .10, y - .03, z + .07), (x + .08, y - .08, z + .07), (x + .08, y + .06, z + .07)], flat('#d89a48'))
        g.poly([(x - .10, y - .03, z), (x + .08, y - .08, z), (x + .08, y - .08, z + .07), (x - .10, y - .03, z + .07)], flat('#a82830'))
        g.ball(x + .04, y, z + .09, .035, flat('#fff6e6'), 9)
    else:
        g.lathe([(.05, 0), (.10, .06), (.092, .06), (0, .045)], x, y, z, flat('#e8d8b8', .3), 16)
        g.lathe([(0, .05), (.09, .05)][::-1], x, y, z, flat('#c85a28', .2), 16)


@_art
def _note(t, bg='#f2e08a', fg='#2a2430', font_=MARKER, w=150, h=130, pin=None):
    """handwritten slip; | breaks the line"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    rows = t.split('|')
    q = (h - 14) / len(rows)
    for k, s in enumerate(rows):
        f = fit(d, s, font_, w * .92, q * .95)
        bb = d.textbbox((0, 0), s, font=f)
        d.text(((w - bb[2] - bb[0]) / 2, 7 + q * (k + .5) - (bb[1] + bb[3]) / 2), s, font=f, fill=fg)
    if pin:
        d.ellipse((w / 2 - 8, 0, w / 2 + 8, 16), fill=pin)
    return im


def _mug_tree(g, x, y, z, n=3, r=.045, cols=('#f4efe4', '#e8d8b8', '#7ab0a8')):
    """cups stacked upside down in a pyramid"""
    k = 0
    for row in range(n):
        for i in range(n - row):
            g.lathe([(r, 0), (r * .72, .085), (0, .088)], x + (i - (n - row - 1) / 2) * r * 2.15, y, z + row * .088, flat(cols[(k * 7 + row) % len(cols)], .25), 12)
            k += 1


def coffee_machine(K, u, z=.92, y=None, pots=3, sign='COFFEE .50', power=10, name='coffee'):
    """big chrome twin brewer with glass pots, level gauges and stacked cups, on a counter z metres high; steams"""
    g, x, dp = G('coffee machine'), X(u), .46
    d = _front(y, dp) if y is not None else -dp - .08
    c, w, r = ss('#d2d5da', .24), .24 * pots + .10, R()
    g.box(x - w / 2, x + w / 2, d, d + dp, z, z + .07, ss())
    g.box(x - w / 2, x + w / 2, d + .24, d + dp, z + .07, z + .40, c)
    g.box(x - w / 2 - .02, x + w / 2 + .02, d + .02, d + dp, z + .40, z + .58, c)
    g.box(x - w / 2 + .03, x + w / 2 - .03, d + .008, d + .022, z + .44, z + .54, flat('#b8242c', .3))
    if sign:
        ob = _word(sign, x, z + .49, .10, '#fff4d8', d + .006)
        if ob.dimensions.x > w - .1:
            ob.scale = ((w - .1) / ob.dimensions.x,) * 2 + (1,)
    for k in range(pots):                                              # glass pots on their plates
        a = x + (k - (pots - 1) / 2) * .24
        g.lathe([(.085, .07), (.09, .08), (0, .082)], a, d + .13, z, rubber(), 16)
        q = z + .085
        full = r.uniform(.45, .95) if k != 1 else .22
        g.lathe([(.07, 0), (.088, .05), (.075, .11), (.045, .135), (.05, .15)], a, d + .13, q, glass('#e0e8ea', .2, .03, 0.), 16)
        g.lathe([(0, .004), (.066, .004), (.084, .05), (.084 - .02 * full, .05 + .06 * full), (0, .05 + .06 * full)], a, d + .13, q, flat('#2a120a', .1, .6), 14)
        g.lathe([(.05, .13), (.052, .16), (0, .165)], a, d + .13, q, flat('#c86a28' if k == pots - 1 else '#2a2028', .3), 14)
        g.tube([(a + .05, d + .08, q + .14), (a + .10, d + .02, q + .13), (a + .09, d + .03, q + .04)], .011, flat('#c86a28' if k == pots - 1 else '#2a2028', .3), 6)
        g.lathe([(.055, .34), (.06, .40)], a, d + .13, z, _dark(), 12)
        g.lathe([(.012, 0), (.012, -.012), (0, -.014)], a, d + .02, z + .035, emit('#ff5030', 6, 3.4), 8, 'y')
    for s in (-1, 1):                                                  # two urns on top
        a = x + s * w * .24
        g.lathe([(.125, 0), (.13, .02), (.13, .30), (.11, .34), (.03, .37), (.03, .40), (0, .405)], a, d + dp * .55, z + .58, c, 20)
        g.box(a - .012, a + .012, d + dp * .55 - .15, d + dp * .55 - .135, z + .62, z + .84, glass('#e0e8ea', .2, .03, 0.))
        g.box(a - .009, a + .009, d + dp * .55 - .145, d + dp * .55 - .138, z + .62, z + .62 + .20 * r.uniform(.3, .95), flat('#3a1a0c', .2))
    _mug_tree(g, x, d + dp * .45, z + .58, 2)
    g.build()
    if power:
        light('AREA', (x, d - .5, z + .75), power, '#ffe0b0', w, (math.radians(45), 0, 0), .3)
    if name:
        K.add_ambient('steam', U(x - w * .24), SY(z + 1., d + .25), rate=1.2)


def _pie(g, x, y, z, r=.14, kind=0, cut=0.):
    """whole pie on a stand; kind: cherry lattice, meringue, pumpkin, apple, coconut; cut = share that is gone"""
    n, a1 = 20, 2 * math.pi * (1 - cut)
    fill_ = flat(['#a81c28', '#f6e6b0', '#c8702c', '#c89038', '#f4efe0'][kind % 5], .35)
    crust = flat('#cf9248', .6)
    P = lambda q, t, h: (x + q * math.cos(t - 1.2), y + q * math.sin(t - 1.2), z + h)
    for k in range(n):
        t0, t1 = a1 * k / n, a1 * (k + 1) / n
        g.poly([P(r * .82, t0, 0), P(r * .82, t1, 0), P(r, t1, .045), P(r, t0, .045)], _ste(), True)
        g.poly([P(r, t0, .045), P(r, t1, .045), P(r * .9, t1, .06), P(r * .9, t0, .06)], crust, True)
        g.poly([P(0, 0, .055), P(r * .9, t0, .05), P(r * .9, t1, .05)], fill_)
    if cut:
        for t in (0, a1):
            g.poly([P(0, t, 0), P(r * .85, t, 0), P(r * .9, t, .05), P(0, t, .055)], fill_)
    if kind % 5 == 0:
        for k in range(-2, 3):
            q = r * .9 * math.sqrt(max(0, 1 - (k / 2.8) ** 2))
            for m in ((1, .5), (1, -.5)):
                L = math.hypot(*m)
                nx, ny = -m[1] / L * k * r * .32, m[0] / L * k * r * .32
                g.tube([(x + nx - m[0] / L * q, y + ny - m[1] / L * q, z + .058), (x + nx + m[0] / L * q, y + ny + m[1] / L * q, z + .058)], .008, crust, 4)
    elif kind % 5 in (1, 4):
        rr = R()
        for k in range(16 if kind % 5 == 1 else 10):
            t, q = rr.uniform(0, a1), r * rr.uniform(.05, .78)
            h = rr.uniform(.05, .10) * (1 - q / r * .5)
            g.lathe([(.034, 0), (.022, h * .6), (0, h)], *P(q, t, .05)[:2], z + .045, flat('#fff6e4' if k % 3 else '#e8c088', .6), 7)
    elif kind % 5 == 2:
        g.lathe([(.05, 0), (.03, .03), (0, .05)], x, y, z + .055, flat('#fff6e4', .6), 9)
    else:
        g.lathe([(r * .9, .052), (r * .5, .085), (0, .095)], x, y, z, crust, 18)
        for k in range(4):
            t = k * math.pi / 2 + .5
            g.box(x + .05 * math.cos(t) - .02, x + .05 * math.cos(t) + .02, y + .05 * math.sin(t) - .004, y + .05 * math.sin(t) + .004, z + .088, z + .096, flat('#7a3a18'))


def pie_case(K, u, z=.92, y=None, w=1.0, h=.82, sign='PIE FIXES|MOST THINGS', back='#2f8a80', power=16):
    """lit glass case with pies on three shelves, one of them cut, on a counter z metres high"""
    g, x, dp, r = G('pie case'), X(u), .44, R()
    d = _front(y, dp) if y is not None else -dp - .08
    c = _chr()
    g.box(x - w / 2, x + w / 2, d, d + dp, z, z + .05, c)
    g.box(x - w / 2, x + w / 2, d, d + dp, z + h - .05, z + h, c)
    g.box(x - w / 2 + .02, x + w / 2 - .02, d + dp - .02, d + dp, z + .05, z + h - .05, flat(back, .4))
    for a in (x - w / 2, x + w / 2 - .02):
        for b in (d, d + dp - .02):
            g.box(a, a + .02, b, b + .02, z + .05, z + h - .05, c)
    kinds = r.sample(range(5), 5) + [0]
    per = max(1, int((w - .1) / .32))
    for j in range(3):
        zz = z + .05 + j * (h - .12) / 3
        if j:
            g.box(x - w / 2 + .02, x + w / 2 - .02, d + .03, d + dp - .03, zz - .012, zz, glass('#cfe6e0', .16, .03, 0.))
        for i in range(per):
            k = (j * per + i) % 6
            _pie(g, x + (i - (per - 1) / 2) * (w - .06) / per, d + dp * .5, zz + .004, .138, kinds[k], (0, .3, 0, 0, .62, 0)[(j * 2 + i) % 6])
    g.quad(x - w / 2 + .02, x + w / 2 - .02, z + .05, z + h - .05, d + .004, glass('#eef6f4', .10, .03, 0.))
    for k in (.30, .36):
        g.poly([(x - w * k, d, z + .06), (x - w * (k - .04), d, z + .06), (x - w * (k - .16), d, z + h - .06), (x - w * (k - .12), d, z + h - .06)], glass('#ffffff', .5, .3, .5, '#ffffff'))
    if sign:
        rows = sign.split('|')
        hh = .145 * len(rows) + .05
        g.box(x - w * .5, x + w * .5, d + .03, d + .05, z + h + .02, z + h + .02 + hh, flat('#c8302e', .5))
        for k, t in enumerate(rows):
            _word(t, x, z + h + .02 + hh - .095 - k * .145, .125, '#fff4d8', d + .03, LOBSTER)
    g.build()
    if power:
        light('AREA', (x, d + .08, z + h - .06), power, '#fff0d0', w * .85, (math.radians(28), 0, 0), .08)


CEREAL = (('MOON|PUFFS', '#28508a', '#ffe060', 'moon'), ('OAT|RIOT', '#c8302e', '#ffe8b0', 'fist'), ('TRAM|FLAKES', '#e8b030', '#c8302e', 'tram'),
          ('BRAN|NEW DAY', '#3a7a4a', '#fff0c0', 'sun'), ('HONEY|NOISE', '#e87a28', '#fff4d0', 'bee'), ('CRUNCH|41', '#6a3a8a', '#ffd040', 'star'))


@_art
def _cereal(i):
    t, bg, fg, pic = CEREAL[i % len(CEREAL)]
    im = Image.new('RGBA', (120, 170), bg)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(t.split('|')):
        f = fit(d, s, BUNGEE, 108, 40)
        d.text(((120 - d.textlength(s, font=f)) / 2, 6 + k * 34), s, font=f, fill=fg, stroke_width=2, stroke_fill=INK)
    x, y = 60, 122
    d.ellipse((x - 46, y + 2, x + 46, y + 44), fill='#f4efe4', outline=INK, width=2)
    for k in range(9):
        a = k * 2.4
        d.ellipse((x + 28 * math.cos(a) - 6, y + 18 + 8 * math.sin(a) - 5, x + 28 * math.cos(a) + 6, y + 18 + 8 * math.sin(a) + 5), fill='#d89a3c', outline='#7a4a1c')
    if pic == 'moon':
        d.pieslice((x - 24, y - 42, x + 24, y + 6), 60, 300, fill=fg)
    elif pic == 'fist':
        art2d._pic(d, 'fist', x - 26, y - 46, x + 26, y + 6, fg, INK)
    elif pic == 'tram':
        d.rounded_rectangle((x - 30, y - 34, x + 30, y - 4), 5, fill=fg, outline=INK, width=2)
        for k in range(3):
            d.rectangle((x - 24 + k * 18, y - 28, x - 12 + k * 18, y - 18), fill='#cfe8f0')
        for k in (-16, 16):
            d.ellipse((x + k - 6, y - 8, x + k + 6, y + 4), fill=INK)
    elif pic == 'sun':
        for k in range(10):
            a = k * math.pi / 5
            d.line((x, y - 20, x + 32 * math.cos(a), y - 20 + 32 * math.sin(a)), fill=fg, width=4)
        d.ellipse((x - 17, y - 37, x + 17, y - 3), fill='#ffd040')
    elif pic == 'bee':
        d.ellipse((x - 24, y - 34, x + 24, y - 6), fill='#ffd040', outline=INK, width=2)
        for k in (-8, 4):
            d.rectangle((x + k, y - 33, x + k + 7, y - 7), fill=INK)
        d.ellipse((x - 18, y - 50, x, y - 30), fill='#f4f4f4', outline=INK)
        d.ellipse((x, y - 50, x + 18, y - 30), fill='#f4f4f4', outline=INK)
    else:
        art2d._pic(d, 'star', x - 28, y - 50, x + 28, y + 4, fg, INK)
    return im


def _boxed(g, path, x, y, z, w, h, dp, c, rot=0.):
    """a cardboard box with a printed front (picture), turned by rot"""
    v0 = len(g.v)
    g.box(x - w / 2, x + w / 2, y, y + dp, z, z + h, flat(c, .6))
    g.turn(rot, x, y + dp / 2, v0)
    o = _pic(path, 0, 0, w, h, y=0)
    o.location = (x + (dp / 2 + .004) * math.sin(rot), y + dp / 2 - (dp / 2 + .004) * math.cos(rot), z + h / 2)
    o.rotation_euler = (0, 0, rot)
    return o


def cereal_shelf(K, u0, u1, y, n=None, z=None):
    """wall board with cereal boxes, one lying down; y = line of the board"""
    g, r, zz = G('cereal shelf'), R(), Z(y) if z is None else z
    x0, x1 = X(u0), X(u1)
    g.box(x0, x1, -.26, 0, zz - .04, zz, _chr())
    for a in (x0 + .08, x1 - .1):
        g.prism([(-.24, zz - .04), (0, zz - .28), (0, zz - .04)], a, a + .02, _chr())
    x, i = x0 + .14, r.randrange(6)
    while x < x1 - .12:
        c = CEREAL[i % 6][1]
        if r.random() < .16 and x < x1 - .3:
            g.box(x - .10, x + .20, -.22, -.03, zz, zz + .07, flat(c, .6))
            x += .34
        else:
            _boxed(g, _cereal(i), x, -.20, zz, .21, .30, .08, c, r.uniform(-.22, .22))
            x += r.uniform(.225, .29)
        i += 1 if r.random() < .75 else 2
    g.build()


def shake_mixer(K, u, z=.92, y=None, name='mixer'):
    """mint-green mixer with three spindles and steel beakers; one beaker shakes while it runs"""
    x, dp = X(u), .30
    d = _front(y, dp) if y is not None else -dp - .1
    g, m, c = G('shake mixer'), paint('#7cc4b0', .3, .15, .2, coat=.4), _chr()
    g.box(x - .30, x + .30, d, d + dp, z, z + .05, m)
    g.box(x - .28, x + .28, d + .18, d + dp, z + .05, z + .44, m)
    g.prism([(d + .02, z + .42), (d + dp, z + .42), (d + dp, z + .56), (d + .10, z + .56), (d + .02, z + .50)], x - .30, x + .30, m, False)
    cups = []
    for k in range(3):
        a = x + (k - 1) * .19
        g.tube([(a, d + .09, z + .16), (a, d + .09, z + .42)], .009, c, 6)
        g.lathe([(.035, 0), (.035, -.02), (0, -.022)], a, d + .03, z + .49, flat('#f4efe4', .3), 10, 'y')
        q = G('beaker')
        q.lathe([(.045, 0), (.062, .20), (.066, .205), (.058, .20), (.045, .15), (0, .15)], 0, 0, 0, flat('#c8ccd4', .2, .7, .8), 14)
        cups += q.build([(a, d + .09, z + .055)])
    g.build()
    if name:
        at = tuple(cups[1].location)

        def go(i):
            cups[1].location = (at[0] + (0, .012, -.01, .006)[i], at[1], at[2] + (0, .008, 0, .012)[i])
        K.anim(name, geo.bounds([cups[1]], 2.), 4, 14, go, wait=[7, 20], runs=9)


def back_bar(K, u0, u1, y=None, h=.92, dp=.55, front='#b8262e', top=None, doors=None, gaps=(), things=('glasses', 'toaster', 'syrup', 'napkins', 'mixer', 'cups', 'straws'), name='bar'):
    """diner counter along the wall with doors below and small machines on top. gaps = [(u, u), ..]: worktop kept free for a coffee machine
    or a pie case. Returns the height of the top"""
    g, x0, x1, r = G('back bar'), X(u0), X(u1), R()
    d, c = _front(y, dp), ss('#d2d5da', .24)
    g.box(x0 + .03, x1 - .03, d + .07, d + dp, 0, .11, _dark())
    g.box(x0, x1, d + .02, d + dp, .10, h - .05, ss('#a8aeb6'))
    g.box(x0 - .02, x1 + .02, d - .02, d + dp, h - .05, h, top or ss())
    g.box(x0 - .02, x1 + .02, d + dp - .02, d + dp, h, h + .10, top or ss())
    n = doors or max(2, round((x1 - x0) / .62))
    q = (x1 - x0) / n
    f, k0 = paint(front, .3, .12, .3, coat=.4), r.randrange(3)
    for k in range(n):
        a, b = x0 + q * k + .025, x0 + q * (k + 1) - .025
        if (k + k0) % 3 == 2:                                          # a drawer stack among the doors
            for j in range(3):
                z = .14 + j * (h - .24) / 3
                g.box(a, b, d - .005, d + .02, z, z + (h - .24) / 3 - .02, f)
                g.box((a + b) / 2 - .07, (a + b) / 2 + .07, d - .035, d - .015, z + .10, z + .12, c)
        else:
            g.box(a, b, d - .005, d + .02, .14, h - .11, f)
            g.box(a + .05, b - .05, d - .012, d - .004, .19, h - .16, f)
            hx = b - .06 if k % 2 else a + .06
            g.box(hx - .012, hx + .012, d - .035, d - .015, h * .55, h * .55 + .16, c)
    free = [(X(a), X(b)) for a, b in gaps]
    x, i, yy, end, mix = x0 + .22, 0, d + dp * .55, False, 0
    while x < x1 - .15 and i < len(things) * 2:
        t = things[i % len(things)]
        half = dict(mixer=.32, toaster=.17, glasses=.17, syrup=.20, napkins=.09, cups=.17, straws=.07).get(t, .15)
        i += 1
        if x + 2 * half > x1:
            continue
        hit = [b for a, b in free if x + 2 * half > a - .04 and x < b + .04]
        if hit:
            x = max(hit) + .06
            i -= 1
            continue
        a = x + half
        if t == 'mixer':
            mix += 1                                                   # a name of its own for each: two of one name overwrite each other's picture
            shake_mixer(K, U(a), h, None if y is None else y, name and name + '_mixer' + (str(mix) if mix > 1 else ''))
        elif t == 'toaster':
            g.box(a - .15, a + .15, yy - .09, yy + .09, h + .015, h + .19, c)
            for s in (-1, 1):
                g.box(a - .11, a + .11, yy + s * .035 - .012, yy + s * .035 + .012, h + .185, h + .25 if s < 0 else h + .22, flat('#c8883c'))
            g.box(a + .15, a + .175, yy - .02, yy + .02, h + .11, h + .13, _dark())
        elif t == 'glasses':
            for e in range(3):
                for b in range(2):
                    g.lathe([(.036, 0), (.045, .13), (.04, .13), (.032, .01), (0, .01)], a - .10 + e * .10, yy + b * .10 - .05, h, glass('#d8f0ee', .22, .03, 0.), 12)
        elif t == 'syrup':
            for e, col in enumerate(('#c81e30', '#5a2a14', '#f0c040')):
                p = a - .13 + e * .13
                g.lathe([(.05, 0), (.052, .15), (.03, .19)], p, yy, h, flat(col, .15, .6), 12)
                g.tube([(p, yy, h + .19), (p, yy, h + .27), (p, yy - .07, h + .26)], .010, c, 6)
        elif t == 'napkins':
            g.box(a - .06, a + .06, yy - .08, yy + .05, h, h + .15, c)
            g.box(a - .045, a + .045, yy - .10, yy - .08, h + .03, h + .12, flat('#fffaf0'))
        elif t == 'cups':
            _mug_tree(g, a, yy, h, 3)
        elif t == 'straws':
            props._jar(g, a, yy, h, '#f4efe4', .05, .18)
            for e in range(5):
                g.tube([(a - .02 + e * .01, yy, h + .1), (a - .05 + e * .025, yy, h + .30)], .005, flat(('#d83a4a', '#f4efe4')[e % 2]), 4)
        x += 2 * half + r.uniform(.06, .16)
    g.build()
    return h


# ================================================================================================= GARAGE
_S, _R, _Y, _W, _K, _B = '#c2c6cc', '#c8302e', '#e8b428', '#b07a44', '#2a2830', '#3a68a8'


def _spanner(L, k=1.):
    r = .036 * k
    a = L / 2
    return [('bar', 0, -a, 0, a - .02, .024 * k, _S), ('ring', 0, -a, r * .52, r, _S), ('poly', [(-r * .9, a - .035), (r * .9, a - .035), (r * 1.05, a + .035 * k), (r * .45, a + .045 * k), (r * .4, a), (-r * .4, a), (-r * .45, a + .045 * k), (-r * 1.05, a + .035 * k)], _S)]


TOOLS = {            # name: (width, height in metres, [shapes around the middle])
    'spanner': (.11, .46, _spanner(.38, 1.25)), 'spanner_m': (.10, .40, _spanner(.31, 1.05)), 'spanner_s': (.085, .33, _spanner(.24, .9)), 'spanner_xs': (.075, .27, _spanner(.18, .8)),
    'big': (.17, .56, _spanner(.46, 1.75)),
    'hammer': (.23, .44, [('bar', 0, -.19, 0, .12, .032, _W), ('poly', [(-.10, .155), (-.03, .11), (.075, .11), (.095, .10), (.095, .19), (.075, .175), (-.02, .175)], _S)]),
    'mallet': (.20, .42, [('bar', 0, -.19, 0, .09, .032, _W), ('poly', [(-.085, .07), (.085, .07), (.085, .18), (-.085, .18)], _K)]),
    'driver': (.075, .36, [('bar', 0, .03, 0, .16, .042, _R), ('bar', 0, -.16, 0, .04, .014, _S)]),
    'driver2': (.075, .32, [('bar', 0, .03, 0, .14, .046, _Y), ('bar', 0, -.14, 0, .04, .014, _S)]),
    'pliers': (.14, .34, [('bar', -.045, -.15, -.008, .05, .026, _B), ('bar', .045, -.15, .008, .05, .026, _B), ('poly', [(-.032, .03), (.032, .03), (.022, .15), (-.022, .15)], _S)]),
    'pipe': (.16, .50, [('bar', 0, -.22, 0, .10, .042, _R), ('poly', [(-.03, .08), (.05, .08), (.075, .16), (.06, .22), (-.035, .22), (-.035, .185), (.02, .175), (.015, .13), (-.03, .13)], _S)]),
    'saw': (.60, .22, [('poly', [(-.27, -.055), (.10, -.085), (.10, .075), (-.27, .015)], _S), ('poly', [(.09, -.09), (.25, -.075), (.27, .02), (.22, .085), (.09, .085)], _W)]),
    'hacksaw': (.46, .18, [('bar', -.19, -.045, .11, -.045, .012, _S), ('bar', -.19, -.05, -.19, .055, .02, _B), ('bar', -.19, .055, .12, .055, .022, _B), ('bar', .12, .06, .12, -.05, .022, _B), ('bar', .13, .03, .19, -.06, .04, _K)]),
    'crow': (.13, .60, [('bar', 0, -.27, 0, .22, .028, _B), ('bar', 0, .22, .045, .265, .028, _B), ('bar', .045, .265, .06, .20, .026, _B)]),
    'cross': (.36, .38, [('bar', -.15, 0, .15, 0, .026, _S), ('bar', 0, -.16, 0, .16, .026, _S), ('disc', -.15, 0, .024, _S), ('disc', .15, 0, .024, _S), ('disc', 0, -.16, .024, _S), ('disc', 0, .16, .024, _S)]),
    'clamp': (.24, .36, [('bar', -.08, -.12, -.08, .13, .034, _R), ('bar', -.08, .13, .07, .13, .034, _R), ('bar', -.08, -.12, .06, -.12, .034, _R), ('bar', .06, -.17, .06, .06, .018, _S), ('bar', .02, -.17, .10, -.17, .014, _S)]),
    'level': (.64, .11, [('bar', -.28, 0, .28, 0, .07, _Y), ('bar', -.05, 0, .05, 0, .034, '#8ad05a')]),
    'snips': (.15, .36, [('bar', -.05, -.16, 0, .02, .026, _R), ('bar', .05, -.16, 0, .02, .026, _R), ('poly', [(-.03, .0), (.03, .0), (.005, .16), (-.02, .15)], _S)]),
    'ratchet': (.09, .34, [('bar', 0, -.14, 0, .02, .034, _K), ('bar', 0, 0, 0, .12, .018, _S), ('disc', 0, .125, .035, _S)]),
    'brush': (.10, .34, [('bar', 0, 0, 0, .15, .026, _W), ('poly', [(-.035, -.15), (.035, -.15), (.03, .0), (-.03, .0)], '#d8c090')]),
    'tape': (.13, .14, [('disc', 0, 0, .052, _Y), ('disc', 0, 0, .028, _K)]),
}


def _tool_plan(w, h, seed, first):
    """rows of tools that fill a board w x h metres: [(name, x, z)] from the upper left corner, with no neighbour twice"""
    r = random.Random(seed)
    long_ = ['hammer', 'pipe', 'mallet', 'crow', 'clamp', 'cross', 'pliers', 'snips', 'big', 'driver', 'ratchet', 'driver2', 'brush']
    r.shuffle(long_)
    rows, z, k = [], h - .07, 0
    while z > .24:
        row, x = [], .07
        if k == 0:
            queue = ['spanner', 'spanner', 'spanner_m', 'spanner_m', 'big', 'spanner_s', 'spanner_s', 'spanner_xs', 'spanner_xs'] + [t for t in long_ if t != 'big']
        elif z < .40:
            queue = ['level', 'tape', 'hacksaw', 'tape', 'level', 'saw', 'level']
        elif k % 2:
            queue = ['saw'] + long_[4:] + long_[:4]
        else:
            queue = ['hacksaw'] + long_[::-1]
        hh = 0
        for n in queue:
            tw, th, _ = TOOLS[n]
            if x + tw > w - .05 or th > z + .02:
                continue
            row.append((n, x + tw / 2, z - th / 2))
            x, hh = x + tw + .035, max(hh, th)
        if not row:
            break
        gap = (w - .05 - x) / max(1, len(row))
        rows += [(n, a + gap * (i + .5), b) for i, (n, a, b) in enumerate(row)]
        z -= hh + .05
        k += 1
    return rows


@_art
def _tool_board(w, h, seed, first, bg, line_, q=150):
    """pegboard with the painted shape of every tool"""
    im = Image.new('RGBA', (int(w * q), int(h * q)), bg)
    d = ImageDraw.Draw(im)
    for i in range(int(w / .07)):
        for j in range(int(h / .07)):
            x, y = (i + .5) * .07 * q, (j + .5) * .07 * q
            d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill='#6a5a48')
    grow = .017
    for n, x, z in _tool_plan(w, h, seed, first):
        P = lambda a, b: ((x + a) * q, (h - z - b) * q)
        for s in TOOLS[n][2]:
            if s[0] == 'bar':
                (x0, y0), (x1, y1), t = P(s[1], s[2]), P(s[3], s[4]), (s[5] / 2 + grow) * q
                d.line((x0, y0, x1, y1), fill=line_, width=int(t * 2))
                for a, b in ((x0, y0), (x1, y1)):
                    d.ellipse((a - t, b - t, a + t, b + t), fill=line_)
            elif s[0] == 'poly':
                pts = [P(a, b) for a, b in s[1]]
                d.polygon(pts, fill=line_)
                d.line(pts + pts[:2], fill=line_, width=int(grow * 2 * q), joint='curve')
            else:
                a, b = P(s[1], s[2])
                t = ((s[4] if s[0] == 'ring' else s[3]) + grow) * q
                d.ellipse((a - t, b - t, a + t, b + t), fill=line_)
    return im


def tool_wall(K, u0, u1, y0, y1, missing='big', tag='ELI', board='#e0cda0', outline='#b02a28', seed=None):
    """pegboard with every tool hanging on its painted shape; one is gone: missing = a name from TOOLS, tag = whose it was. 60 to 130 u wide, 34 to 50 high"""
    x0, x1, z0, z1 = X(u0), X(u1), Z(y1), Z(y0)
    w, h = round(x1 - x0, 3), round(z1 - z0, 3)
    seed = R().randrange(99) if seed is None else seed
    g = G('tool wall')
    g.box(x0 - .05, x1 + .05, -.05, 0, z0 - .05, z1 + .05, wood('#8a6040', along='x'))
    _pic(_tool_board(w, h, seed, missing, board, outline), (x0 + x1) / 2, (z0 + z1) / 2, w, h, y=-.054, rough=.8)
    gone = False
    mats = {_S: ss('#cdd1d6', .3), _K: rubber()}
    for n, a, b in _tool_plan(w, h, seed, missing):
        x, z = x0 + a, z0 + b
        if n == missing and not gone:
            gone = True
            _pic(_note(tag, '#f4efe4', RED, MARKER, 110, 64), x, z - .02, .22, .13, y=-.075, rot=.08)
            continue
        for s in TOOLS[n][2]:
            c = s[-1]
            m = mats.get(c) or paint(c, .35, .3, .3)
            if s[0] == 'bar':
                ax, az, bx, bz, t = s[1:6]
                L = math.hypot(bx - ax, bz - az)
                nx, nz = -(bz - az) / L * t / 2, (bx - ax) / L * t / 2
                q = [(x + ax - nx, z + az - nz), (x + bx - nx, z + bz - nz), (x + bx + nx, z + bz + nz), (x + ax + nx, z + az + nz)]
                if sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4)) < 0:
                    q = q[::-1]
                g.slab(q, -.090, -.068, m)
            elif s[0] == 'poly':
                q = [(x + p, z + o) for p, o in s[1]]
                if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) < 0:
                    q = q[::-1]
                g.slab(q, -.096, -.068, m)
            elif s[0] == 'disc':
                g.lathe([(s[3], 0), (s[3], -.026), (s[3] * .8, -.034), (0, -.034)], x + s[1], -.066, z + s[2], m, 14, 'y')
            else:
                g.ring(x + s[1], 0, z + s[2], s[3], s[4], -.092, -.068, m, 14)
    g.build()


def _engine(g, x, y, z, c='#d86a28'):
    """V8 seen from the side, about .85 m long; x, y, z = middle of the block"""
    ir, b, st, al = metal('#6a6a74', .5, .3, .5, .5), rubber(), ss('#c8ccd2', .3), metal('#a8acb2', .4, .1, .5, .5)
    g.prism([(y - .13, z - .17), (y + .13, z - .17), (y + .20, z + .02), (y + .10, z + .12), (y - .10, z + .12), (y - .20, z + .02)], x - .32, x + .30, ir)
    g.prism([(y - .11, z - .32), (y + .11, z - .32), (y + .14, z - .17), (y - .14, z - .17)], x - .28, x + .26, paint(c, .3, .2, .4))
    for s in (-1, 1):                                                  # heads, valve covers with fins, manifold
        cy, cz = y + s * .20, z + .12
        g.prism([(cy - .09, cz - .09), (cy + .09, cz - .09), (cy + .09, cz + .07), (cy - .09, cz + .07)], x - .31, x + .29, al)
        g.prism([(cy - .08, cz + .07), (cy + .08, cz + .07), (cy + .055, cz + .15), (cy - .055, cz + .15)], x - .30, x + .28, paint(c, .25, .1, .2, coat=.4))
        if s < 0:
            for k in range(3):
                g.box(x - .26, x + .24, cy - .075 + k * .012, cy - .070 + k * .012, cz + .085 + k * .02, cz + .093 + k * .02, st)
    for k in range(4):
        a = x - .235 + k * .15
        g.tube([(a, y - .29, z + .08), (a, y - .37, z + .06), (a + .03, y - .38, z - .04)], .032, metal('#8a5a44', .7, .8, .6, .5), 8)
        g.tube([(a + .06, y - .29, z + .14), (a + .07, y - .34, z + .20), (a + .03, y - .24, z + .30), (x + .24, y - .10, z + .32)], .010, flat('#c8302e' if k % 2 else '#d8a828', .4), 5)
        g.box(a + .045, a + .075, y - .32, y - .28, z + .10, z + .16, flat('#f4efe4', .3))
    g.tube([(x - .28, y - .38, z - .05), (x + .25, y - .38, z - .05), (x + .32, y - .36, z - .16), (x + .32, y - .34, z - .30)], .036, metal('#8a5a44', .7, .8, .6, .5), 9)
    g.lathe([(.05, .20), (.05, .30), (.19, .31), (.20, .33), (.20, .37), (.18, .385), (.03, .39), (.02, .41), (0, .41)], x - .02, y, z, st, 24)
    g.lathe([(.202, .325), (.202, .372)], x - .02, y, z, paint(c, .3, .1, .2), 24)
    for a, q, zz in ((.0, .10, -.10), (.0, .075, .10), (-.0, .06, .02)):          # pulleys and belt on the right end
        g.lathe([(0, .02), (q, .02), (q, .035), (q * .85, .042), (q * .85, .05), (q, .056), (q, .07), (0, .07)], x + .31, y + a - .03 * (zz == .02) * 4, z + zz, b if zz < 0 else st, 18, 'x')
    g.lathe([(.0, -.16), (.17, -.15), (.20, -.02), (.20, 0)], x - .32, y, z - .06, al, 18, 'x')
    g.lathe([(.042, 0), (.048, .01), (.048, .11), (0, .12)], x + .12, y - .22, z - .26, flat('#e8b428', .4), 12)
    g.box(x - .30, x - .12, y - .20, y - .14, z - .26, z - .12, al)


def engine_hoist(K, u, y=219, h=1.95, c='#c8302e', engine='#3a78b8', name='engine', drip=True):
    """red workshop crane with a V8 hanging from its chain over a drip pan; the engine swings a little. u = the engine, the mast stands .95 m to the left"""
    g, x, d = G('engine crane'), X(u), D(y) + .34
    m, b, st = paint(c, .35, .35, .45, under='#7a6a60'), rubber(), ss()
    mx = x - .98
    for s in (-1, 1):                                                  # legs with castors
        g.box(mx - .12, x + .42, d + s * .34 - .04, d + s * .34 + .04, .055, .11, m)
        for a in (mx - .05, x + .34):
            g.lathe([(0, -.03), (.045, -.03), (.045, .03), (0, .03)], a, d + s * .34, .045, b, 12, 'y')
    g.box(mx - .07, mx + .07, d - .36, d + .36, .10, .19, m)
    g.box(mx - .06, mx + .06, d - .06, d + .06, .16, h - .12, m)
    g.tube([(mx + .01, d - .05, .20), (mx + .30, d - .05, h * .72)], .035, m, 8)
    bx, bz = x + .06, h + .22
    v = [(mx - .16, h - .20), (mx - .10, h - .30), (bx, bz - .10), (bx + .02, bz), (mx - .10, h - .16)]
    g.slab(v, d - .05, d + .05, m)
    g.tube([(mx + .10, d, .62), (mx + .34, d, h * .72)], .045, _dark(), 10)
    g.tube([(mx + .34, d, h * .72), (mx + .50, d, h - .10)], .022, st, 8)
    _word('2 TON', mx + .52, (h + bz) / 2 - .11, .085, '#fff4d8', d - .055, BEBAS, rot=-math.atan2(bz - .10 - h + .30, bx - mx))
    pan = (x + .06, d, .012)
    g.lathe([(.28, 0), (.33, .10), (.30, .10), (.27, .02), (0, .02)], *pan, ss('#9aa2aa'), 24)
    g.lathe([(0, .07), (.29, .07)][::-1], *pan, flat('#14100e', .05, .8), 24)
    g.build()
    with grab() as o:
        q = G('engine on a chain')
        for k in range(5):
            q.ring(x + .06, 0, bz - .13 - k * .052, .016, .03, d - .008, d + .008, st, 10)
        top = bz - .40
        q.tube([(x + .06, d, bz - .36), (x + .11, d, top), (x + .06, d, top - .05), (x + .01, d, top - .02)], .014, st, 7)
        for a in (-.26, .24):
            q.wire((x + .06, d, top - .04), (x + a, d, top - .36), 0., .012, st, 3)
        _engine(q, x + .02, d, top - .56, engine)
        q.build()
    if name:
        K.sprite(name, 'sway', U(x + .06), SY(bz - .1, d), o, amp=1.1, speed=.45)
    if drip and name:
        K.add_ambient('drip', U(x + .10), SY(.62, d - .05), rate=.25)


def _tyre(g, x, y, z, r=.31, w=.20, axis='x', white=False, rim=None, n=22):
    """axis x: seen on its tread, y: face to the viewer (y = its near face), z: lying (z = its under side)"""
    m, m2 = flat('#2c2a32', .85), flat('#1a181e', .9)
    p = [(r * .60, 0), (r * .66, w * .02), (r * .92, 0), (r, w * .14), (r, w * .86), (r * .92, w), (r * .66, w * .98), (r * .60, w)]
    o = (x - w / 2, y, z) if axis == 'x' else (x, y, z)
    g.lathe(p + [(r * .56, w * .5), p[0]], *o, m, n, axis)
    for k in (.24, .5, .76):
        g.lathe([(r * 1.004, w * k - .008), (r * 1.004, w * k + .008)], *o, m2, n, axis)
    if axis == 'y':
        g.lathe([(r * .66, -.004), (r * .90, -.006)], *o, flat('#3a3842', .8), n, axis)
        if white:
            g.lathe([(r * .70, -.008), (r * .84, -.009)], *o, flat('#efe8da', .7), n, axis)
        if rim:
            g.lathe([(0, w * .10), (r * .16, w * .06), (r * .22, w * .22), (r * .52, w * .26), (r * .60, w * .04), (r * .62, w * .06)], *o, rim, n, axis)
            for k in range(5):
                a = k * 2 * math.pi / 5
                g.lathe([(r * .055, w * .16), (0, w * .15)], x + r * .32 * math.cos(a), y, z + r * .32 * math.sin(a), m2, 7, axis)


@_art
def _price(t, price, bg='#f2d34a', fg='#2a1c24', w=150, h=84):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, w - 4, h - 4), outline=fg, width=3)
    line(d, t, BEBAS, h * .44, h * .06, fg, w)
    line(d, price, ALFA, h * .42, h * .46, RED, w)
    return im


def tyre_rack(K, u0, u1, y=None, tiers=(('NEW', '38.00'), ('NEARLY NEW', '19.00'), ('HOPEFUL', '6.00')), slit=True):
    """steel rack of tyres seen on their treads, a price card per tier (lowest first); on the lowest one tyre stands turned and has a slit in it"""
    g, x0, x1, r, dp = G('tyre rack'), X(u0), X(u1), R(), .56
    d, m = _front(y, dp), paint('#3a5a6a', .45, .5, .5, under='#8a5a40')
    H = .72
    for a in (x0, x1 - .05):
        for b in (d, d + dp - .05):
            g.box(a, a + .05, b, b + .05, 0, H * len(tiers) + .12, m)
        g.box(a + .01, a + .04, d, d + dp, H * len(tiers) + .06, H * len(tiers) + .10, m)
    for j, (t, p) in enumerate(tiers):
        z = .10 + j * H
        for b in (d + .02, d + dp - .08):
            g.box(x0, x1, b, b + .05, z - .04, z + .02, m)
        x, i = x0 + .10, 0
        while x < x1 - .22:
            q = r.uniform(.285, .325)
            w = r.uniform(.17, .24)
            if j == 0 and i == 1 and x1 - x > 1.3:                      # one shows its face
                _tyre(g, x + q, d + .05, z + q, q, .2, 'y', white=True, rim=_ste())
                if slit:
                    g.tube([(x + q + .20, d + .036, z + q - .16), (x + q + .24, d + .036, z + q - .10), (x + q + .25, d + .036, z + q - .03)], [.004, .013, .004], flat('#08060a'), 5)
                x += 2 * q + .05
            elif i % 5 == 3 and j == 1:                                # a gap: the last pair was sold
                x += .30
            else:
                _tyre(g, x + w / 2, d + dp / 2, z + q, q, w, 'x')
                x += w + r.uniform(.012, .05)
            i += 1
        _pic(_price(t, p, ('#f2d34a', '#f4efe4', '#e8a07a')[j % 3]), x0 + (x1 - x0) * (.24, .70, .4)[j % 3], z + .05, .56, .30, y=d - .012, rot=(.03, -.04, .05)[j % 3])
    g.build()


def hubcaps(K, u0, u1, y0, y1, n=5):
    """hub caps nailed to the wall, each from another car; one is a pie tin"""
    g, r = G('hub caps'), R()
    x0, x1, z0, z1 = X(u0), X(u1), Z(y1), Z(y0)
    q = min(.19, (z1 - z0) / 3.2)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + .5) / n + r.uniform(-.03, .03)
        z = (z0 + z1) / 2 + (1 if k % 2 else -1) * (z1 - z0) * .22
        m = ss(('#d4d8de', '#c8ccd2', '#d8d4c8')[k % 3], .2)
        if k == n // 2:
            g.lathe([(0, -.01), (q * .72, -.01), (q, -.06), (q * 1.04, -.06)], x, 0, z, m, 22, 'y')
            _word('PIE', x, z, .09, '#8a6a4a', -.012, OLEO, rot=.3)
            continue
        g.lathe([(q, 0), (q, -.03), (q * .86, -.05), (q * .78, -.03), (q * .34, -.035), (q * .28, -.07), (0, -.08)], x, 0, z, m, 26, 'y')
        s = (5, 12, 8, 3)[k % 4]
        for i in range(s):
            a = i * 2 * math.pi / s
            g.lathe([(q * (.10 if s > 8 else .15), -.032), (q * .08, -.040), (0, -.040)], x + q * .56 * math.cos(a), 0, z + q * .56 * math.sin(a), _dark() if k % 2 == 0 else flat(('#b02a28', '#28508a')[k // 2 % 2], .3), 9, 'y')
    g.build()


def car_lift(K, u, y=217, h=1.35, c='#4a8a8a', kind='sedan', flip=1, work='#c8302e', lamp=True, who='townc', dress=0, power=30, name='lift'):
    """car on a two-post lift, seen from the side (about 110 u wide), a trouble lamp under it and a mechanic (who=None: nobody) looking up at the damage"""
    g, x, d = G('car on a lift'), X(u), D(y) + .10
    m, st = paint(work, .35, .4, .5, under='#7a6a60'), ss()
    v0 = len(g.v)
    props.car(g, x, d + .16, c, flip=flip, kind=kind)
    g.shift(dz=h, start=v0)
    for a, z in ((-.9, .10), (-.35, .10), (.35, .12)):                 # exhaust under the sill
        g.tube([(x + flip * a - .3, d + .5, h + .16 + z * .2), (x + flip * a + .3, d + .5, h + .16)], .05 if a != -.35 else .09, metal('#8a6a58', .6, .8, .6, .5), 9)
    for s in (-1, 1):
        px = x + s * 1.86
        g.box(px - .11, px + .11, d + .80, d + 1.02, 0, h + 1.55, m)
        g.box(px - .20, px + .20, d + .62, d + 1.20, 0, .035, m)
        g.box(px - .15, px + .15, d + .70, d + 1.10, h - .10, h + .55, paint('#2a2a32', .4, .4, .4))
        for e in (-.35, .55):
            g.box(min(px, x + s * (1.05 + e * .2)), max(px, x + s * (1.05 + e * .2)), d + .90 + e - .05, d + .90 + e + .05, h + .10, h + .19, m)
        g.box(px - .025, px + .025, d + .785, d + .80, .4, h + 1.45, _dark())
    g.box(x - 1.86, x + 1.86, d + .82, d + 1.0, h + 1.50, h + 1.60, m)
    _word('MAX 3 TON', x + 1.86, h + .95, .06, '#fff4d8', d + .796, BEBAS, .19)
    cx = x + 1.86
    g.box(cx + .11, cx + .22, d + .84, d + 1.0, 1.05, 1.40, flat('#d8d4c8', .5))
    g.lathe([(.03, 0), (.03, -.03), (0, -.03)], cx + .165, d + .84, 1.30, emit('#50e070', 5, 3), 9, 'y')
    g.lathe([(.03, 0), (.03, -.03), (0, -.03)], cx + .165, d + .84, 1.17, flat('#c8302e', .3), 9, 'y')
    ox = x - flip * .55                                                # oil drain on a stand
    g.lathe([(.18, .06), (.20, .08), (.20, .30), (.206, .31), (.20, .32), (.20, .56), (.18, .58), (.03, .60), (.03, .92), (.06, .95), (.30, 1.16), (.285, 1.16), (.05, .97), (0, .97)], ox, d + .75, 0, paint('#3a5aa0', .4, .4, .5), 20)
    _word('OIL', ox, .42, .13, '#f2d34a', d + .545, STENCIL)
    if lamp:
        lx = x + flip * .35
        g.wire((x + 1.75, d + .8, h + .2), (lx, d + .3, h + .02), .35, .012, flat('#d87a28', .6))
        g.tube([(lx, d + .3, h + .10), (lx, d + .3, h - .02)], .022, flat('#d87a28', .6), 7)
        g.lathe([(.02, 0), (.045, -.03), (.045, -.15), (.02, -.18), (0, -.18)], lx, d + .3, h - .02, glass('#fff0c0', .1, .03, 0.), 10)
        g.ball(lx, d + .3, h - .12, .035, emit('#ffe2a0', 30, 5), 9)
        for k in range(6):
            t = k * math.pi / 3
            g.tube([(lx + .05 * math.cos(t), d + .3 + .05 * math.sin(t), h - .02), (lx + .055 * math.cos(t), d + .3 + .055 * math.sin(t), h - .12), (lx, d + .3, h - .21)], .004, st, 4)
        if power:
            light('POINT', (lx, d + .26, h - .28), power, '#ffdc98', .05)
            K.glow(U(lx), SY(h - .12, d + .3), 34, '#ffdc98', .12)
    g.build()
    if name:
        K.add_ambient('drip', U(ox), SY(h + .1, d + .75), rate=.3)
    if who:
        _worker(name and name + '_who', who, x + flip * .72, d + .45, 0, ('cap',), 'talk', 4, 2.5, (3, 9), dress=dress, flip=flip > 0, glow=.35)


@_art
def _stencil(t, bg='#c09a68', fg='#3a2a22', w=170, h=90, font_=STENCIL, tape=True):
    """printed side of a cardboard box"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if tape:
        d.rectangle((w * .42, 0, w * .58, h * .24), fill='#d8c090')
    rows = t.split('|')
    q = h * .66 / len(rows)
    for k, s in enumerate(rows):
        line(d, s, font_, q * 1.05, h * .27 + q * k, fg, w)
    return im


BOXES = ('BELTS', 'SPARK|PLUGS', 'FILTERS', 'GASKETS', 'MYSTERY', 'HORNS', 'FUSES', 'WIPERS', 'NOT|MOUSE|TRAPS', 'BULBS')


def parts_shelves(K, u0, u1, y=None, h=2.15, labels=BOXES, seed=None):
    """steel shelves full of car parts: labelled boxes, tilted plastic bins, filters, headlamps, a battery, an exhaust pipe on top, fan belts at the side"""
    g, x0, x1, dp = G('parts shelves'), X(u0), X(u1), .46
    r = random.Random(seed) if seed is not None else R()
    d, m = _front(y, dp), paint('#6a7a84', .45, .45, .5, under='#8a5a40')
    for a in (x0, x1 - .04):
        for b in (d, d + dp - .04):
            g.box(a, a + .04, b, b + .04, 0, h, m)
    names = list(labels)
    r.shuffle(names)
    n = max(3, round(h / .48))
    H = (h - .10) / (n - .25)
    kinds = ['boxes', 'bins', 'mixed', 'boxes', 'bins', 'mixed']
    for j in range(n):
        z = .10 + j * H
        g.box(x0, x1, d - .005, d + dp, z - .035, z, m)
        x, e = x0 + .07, 0
        kind = kinds[j % 6]
        while x < x1 - .16 and j < n - 1:
            e += 1
            if kind == 'bins':
                w = r.uniform(.19, .24)
                if x + w > x1 - .04:
                    break
                c = paint(r.choice(['#c8302e', '#e0a828', '#3a68a8', '#4a8a5a']), .4, .15, .3)
                g.prism([(d + .02, z + .10), (d + .02, z + .01), (d + .36, z + .01), (d + .36, z + .20)], x, x + w - .02, c)
                g.quad(x + .04, x + w - .06, z + .035, z + .085, d + .013, flat('#f4efe4'))
                for q in range(4):
                    g.ball(x + r.uniform(.05, w - .07), d + .12 + .05 * q, z + .13 + .012 * q, .035, r.choice([_ste(), _bra(), _dark()]), 7, rz=.025)
                x += w
                if r.random() < .3:
                    x += .05
            elif kind == 'boxes' or e % 2:
                w, hh = r.uniform(.36, .54), r.uniform(.26, H - .10)
                if x + w > x1 - .05:
                    w = x1 - .05 - x
                    if w < .16:
                        break
                c = r.choice(['#c09a68', '#b8905c', '#caa674', '#d8d0c0'])
                g.box(x, x + w - .015, d + .04, d + .40, z, z + hh, flat(c, .85))
                if names:
                    ww, hw = w - .03, min(hh - .02, .30)
                    _pic(_stencil(names.pop(), c, w=int(ww * 520), h=int(hw * 520)), x + w / 2 - .008, z + hh / 2, ww, hw, y=d + .035)
                x += w + r.uniform(.0, .05)
            else:
                what = ('filter', 'lamp', 'battery', 'spring', 'cans')[(j * 2 + e) % 5]
                if x + .32 > x1:
                    break
                if what == 'filter':
                    for q in range(2):
                        g.lathe([(.085, 0), (.09, .02), (.09, .15), (.05, .17), (0, .17)], x + .10 + q * .19, d + .16, z, paint(('#e87a28', '#f4efe4')[q], .4, .1, .3), 16)
                elif what == 'lamp':
                    for q in range(2):
                        g.lathe([(0, -.05), (.05, -.04), (.075, -.01), (.085, 0), (.085, .05), (0, .09)], x + .10 + q * .19, d + .08, z + .09, ss('#e4e8ee', .12), 18, 'y')
                elif what == 'battery':
                    g.box(x + .02, x + .30, d + .06, d + .26, z, z + .20, rubber())
                    g.box(x + .02, x + .30, d + .055, d + .06, z + .06, z + .14, flat('#e8b428'))
                    for q in (.08, .24):
                        g.lathe([(.02, 0), (.02, .04), (0, .04)], x + q, d + .14, z + .20, flat('#c8302e' if q < .1 else '#2a2a34'), 8)
                elif what == 'spring':
                    for q in range(26):
                        t0, t1 = q * .7, (q + 1) * .7
                        g.tube([(x + .16 + .075 * math.cos(t0), d + .2 + .075 * math.sin(t0), z + .012 + q * .0115), (x + .16 + .075 * math.cos(t1), d + .2 + .075 * math.sin(t1), z + .012 + (q + 1) * .0115)], .013, paint('#3a68a8', .4, .3, .4), 5, False)
                else:
                    for q in range(3):
                        _tin(g, x + .06 + (q % 2) * .12 + (.06 if q == 2 else 0), d + .14, z + (.14 if q == 2 else 0), .055, .14, ('#c8302e', '#28508a', '#e8b428')[q])
                x += .38
    g.tube([(x0 + .1, d + .15, h + .03), (x0 + (x1 - x0) * .4, d + .22, h + .03), (x0 + (x1 - x0) * .55, d + .22, h + .09), (x1 + .18, d + .22, h + .09)], .035, metal('#8a7060', .6, .7, .6, .5), 9)
    g.lathe([(.05, -.22), (.09, -.18), (.09, .18), (.05, .22)], x0 + (x1 - x0) * .72, d + .22, h + .10, metal('#8a7060', .6, .7, .6, .5), 14, 'x')
    for k in range(4):                                                 # fan belts over a hook on the side post
        L, a = .30 + k * .07, x1 + .035 + k * .028
        g.tube([(a - .02, d - .02, h - .30), (a - .035, d - .02, h - .30 - L * .5), (a, d - .02, h - .30 - L), (a + .035, d - .02, h - .30 - L * .5), (a + .02, d - .02, h - .30), (a, d - .02, h - .28)], .012, rubber(), 5)
    g.build()


def compressor(K, u, y=None, c='#c8302e', sign='KICK HERE', name='compressor'):
    """air compressor on its tank with belt guard, gauge and yellow hose; there is a dent where the sign says KICK HERE. Its wheel runs now and then"""
    g, x, dp = G('compressor'), X(u), .56
    d = _front(y, dp)
    yy, m, b, st = d + .28, paint(c, .35, .35, .45), rubber(), ss()
    g.lathe([(0, -.56), (.14, -.55), (.21, -.47), (.22, -.42), (.22, .42), (.21, .47), (.14, .55), (0, .56)], x, yy, .42, m, 26, 'x')
    for s in (-1, 1):
        g.lathe([(0, -.05), (.12, -.05), (.12, .02), (0, .02)], x + s * .34, d + .02, .12, b, 16, 'y')
        g.lathe([(0, -.056), (.05, -.056)], x + s * .34, d + .02, .12, st, 12, 'y')
        g.box(x + s * .34 - .03, x + s * .34 + .03, d + .06, d + .10, .10, .28, m)
    g.box(x - .40, x + .40, yy - .13, yy + .13, .63, .66, m)
    # pump with cooling fins, motor, guard
    for k in range(7):
        g.box(x - .36, x - .14, yy - .11, yy + .11, .70 + k * .035, .718 + k * .035, st)
    g.box(x - .32, x - .18, yy - .08, yy + .08, .66, .98, metal('#6a6a74', .5, .3, .5, .5))
    g.box(x - .34, x - .16, yy - .09, yy + .09, .95, 1.0, m)
    g.lathe([(0, -.15), (.09, -.15), (.10, -.12), (.10, .13), (0, .15)], x + .22, yy, .77, paint('#4a6a7a', .4, .3, .4), 18, 'x')
    g.tube([(x - .25, yy - .05, 1.0), (x - .22, yy - .05, 1.08), (x - .02, yy - .05, 1.05), (x + .02, yy - .05, .64)], .018, _cop(), 7)
    g.tube([(x + .40, yy - .1, .55), (x + .52, yy - .14, .52), (x + .54, yy - .16, .30), (x + .62, yy - .3, .05), (x + .80, yy - .38, .03)], .016, flat('#e8b428', .5), 7)
    g.lathe([(.055, 0), (.055, -.03), (.045, -.03)], x + .05, d + .10, .72, st, 16, 'y')
    g.lathe([(0, -.026), (.045, -.026)], x + .05, d + .10, .72, flat('#f4efe4', .3), 16, 'y')
    g.tube([(x + .05, d + .066, .72), (x + .025, d + .066, .75)], .004, flat('#c8302e'), 4)
    if sign:
        _pic(_note(sign, '#f2d34a', INK, MARKER, 190, 60), x + .10, .50, .44, .14, y=d + .055, rot=-.05)
        g.lathe([(0, .002), (.055, -.004), (.075, .0)], x + .04, d + .062, .385, metal('#5a2420', .5, .4, .5, .4), 12, 'y')
    g.ring(x - .25, 0, .79, .165, .18, yy - .20, yy - .19, st, 20)
    g.build()
    with grab() as o:
        q = G('fly wheel')
        q.ring(0, 0, 0, .125, .155, -.02, .02, flat('#2a2830', .5), 20)
        for k in range(5):
            a = k * 2 * math.pi / 5
            q.tube([(0, 0, 0), (.13 * math.cos(a), 0, .13 * math.sin(a))], .014, flat('#c8302e', .4), 6)
        q.lathe([(.035, .02), (.035, -.03), (0, -.03)], 0, 0, 0, flat('#c8ccd2', .3, .5, .6), 12, 'y')
        w = q.build([(x - .25, yy - .165, .79)])
    if name:
        def go(i):
            w[0].rotation_euler = (0, i * 2 * math.pi / 15, 0)
        K.anim(name, geo.bounds(w, 1.5), 3, 14, go, wait=[5, 14], runs=16)


def _vise(g, x, y, z, c='#3a68a8'):
    m, st = paint(c, .35, .35, .45), ss()
    g.lathe([(.10, 0), (.10, .03), (.06, .05), (.06, .10)], x, y, z, m, 14)
    g.box(x - .10, x + .06, y - .07, y + .07, z + .09, z + .19, m)
    g.box(x + .07, x + .14, y - .07, y + .07, z + .09, z + .24, m)
    g.box(x - .02, x + .035, y - .075, y + .075, z + .17, z + .25, m)
    g.box(x + .035, x + .045, y - .065, y + .065, z + .19, z + .25, st)
    g.box(x + .06, x + .07, y - .065, y + .065, z + .19, z + .25, st)
    g.tube([(x + .14, y, z + .13), (x + .28, y, z + .13)], .016, st, 7)
    g.tube([(x + .27, y - .10, z + .15), (x + .27, y + .09, z + .11)], .009, st, 6)


def _radio(g, x, y, z, w=.36, h=.21, c='#8a4a2c', hanger=True, lit=True):
    """wooden table radio with a glowing dial; hanger = a coat hanger for an aerial"""
    g.box(x - w / 2, x + w / 2, y, y + .15, z + .012, z + h, wood(c, rough=.35))
    g.box(x - w * .45, x + w * .10, y - .006, y, z + .035, z + h - .025, flat('#c8a868', .9))
    for k in range(5):
        g.box(x - w * .43, x + w * .08, y - .011, y - .006, z + .05 + k * .028, z + .058 + k * .028, flat('#7a5a34'))
    g.box(x + w * .14, x + w * .45, y - .008, y, z + h * .52, z + h * .84, emit('#ffc860', 5, 2.8) if lit else flat('#d8c8a0'))
    g.box(x + w * .30, x + w * .312, y - .012, y - .008, z + h * .54, z + h * .82, flat('#c8302e'))
    for k in (.2, .38):
        g.lathe([(.022, 0), (.02, -.022), (0, -.024)], x + w * k, y, z + h * .28, flat('#2a2028', .3), 12, 'y')
    if hanger:
        t, a, b = ss('#d8dce2'), x + w * .30, z + h
        g.tube([(a, y + .08, b), (a + .03, y + .08, b + .20), (a - .16, y + .08, b + .26), (a + .05, y + .08, b + .38), (a + .24, y + .08, b + .23), (a + .03, y + .08, b + .20)], .010, t, 5)
        g.tube([(a + .05, y + .08, b + .38), (a + .06, y + .08, b + .42), (a + .09, y + .08, b + .43), (a + .10, y + .08, b + .40)], .010, t, 5)


def bench_wall(K, u0, u1, y=None, radio=True, vise=True, jars=True, lamp=True, power=30, top='#b88450', gaps=()):
    """long workbench against the wall: vise, tool chest, a carburettor in pieces on a rag, table radio with a coat hanger for an aerial,
    screw jars hanging by their lids, lamp. gaps = u ranges kept empty. Returns the height of its top"""
    g, x0, x1, r, dp, h = G('work bench'), X(u0), X(u1), R(), .66, .86
    d, wd = _front(y, dp), wood(top, .6, .6, .8)
    fr = wood('#7a5636', .6, .7, .8)
    g.box(x0, x1, d, d + dp, h - .08, h, wd)
    n = max(2, round((x1 - x0) / 1.2) + 1)
    for k in range(n):
        a = x0 + .04 + (x1 - x0 - .18) * k / (n - 1)
        for b in (d + .04, d + dp - .14):
            g.box(a, a + .10, b, b + .10, 0, h - .08, fr)
    g.box(x0 + .05, x1 - .05, d + .10, d + dp - .06, .20, .24, fr)
    for k in range(n - 1):                                             # drawers and what is stored below
        a = x0 + .18 + (x1 - x0 - .18) * k / (n - 1)
        b = a + (x1 - x0 - .18) / (n - 1) - .18
        if k % 2 == 0:
            g.box(a, b, d + .03, d + .06, h - .26, h - .10, fr)
            g.box((a + b) / 2 - .06, (a + b) / 2 + .06, d + .0, d + .03, h - .20, h - .17, _ste())
        x = a + .02
        while x < b - .2:
            t = r.random()
            if t < .35:
                g.box(x, x + .30, d + .14, d + .46, .24, .24 + r.uniform(.18, .28), flat(r.choice(['#b8905c', '#c09a68']), .9))
                x += .34
            elif t < .7:
                _tin(g, x + .10, d + .24, .24, .09, .22, r.choice(['#c8302e', '#28508a', '#4a8a5a', '#e0a828']), '#efe8da')
                x += .23
            else:
                g.lathe([(.12, 0), (.15, .24), (.14, .24), (0, .03)], x + .15, d + .26, .24, galv(), 16)
                x += .33
    free = lambda a, half: not any(a + half > X(p) and a - half < X(q) for p, q in gaps)
    mid, zz = d + dp * .5, h
    if vise:
        _vise(g, x0 + .34, d + .16, zz)
    a = x0 + .86
    if free(a, .28):                                                   # red chest, top drawer open
        g.box(a - .26, a + .26, mid - .05, mid + .25, zz, zz + .30, paint('#c0342c', .35, .25, .4))
        for k in range(3):
            o = .09 if k == 2 else 0
            g.box(a - .24, a + .24, mid - .06 - o, mid - .05, zz + .02 + k * .09, zz + .095 + k * .09, paint('#d04038', .35, .25, .4))
            g.box(a - .05, a + .05, mid - .075 - o, mid - .06 - o, zz + .05 + k * .09, zz + .062 + k * .09, _ste())
    a = x0 + 1.55
    if a < x1 - .6 and free(a, .3):                                    # carburettor on a rag
        g.sheet(lambda u, v: (a - .26 + .52 * u + .02 * math.sin(v * 9), d + .06 + .38 * v, zz + .006 + .008 * math.sin(u * 14 + v * 5) + .008), 8, 6, cloth('#a8483c', '#c86a5a', .06))
        g.lathe([(.05, 0), (.05, .06), (.03, .07), (.03, .10), (.055, .11), (.055, .15), (.04, .15), (0, .11)], a - .10, d + .22, zz + .02, ss('#b8b4a8', .4), 14)
        g.box(a - .17, a - .04, d + .19, d + .26, zz + .05, zz + .10, ss('#b8b4a8', .4))
        for k in range(7):
            g.lathe([(.012, 0), (.02, 0), (.02, .012), (.012, .012)], a + .03 + (k % 4) * .055, d + .14 + (k // 4) * .12 + .02 * (k % 2), zz + .016, _bra() if k % 2 else _ste(), 8)
        g.tube([(a + .02, d + .34, zz + .03), (a + .20, d + .31, zz + .03)], .010, _ste(), 5)
    a = x1 - .42
    if radio and free(a, .22):
        _radio(g, a, mid + .05, zz)
    a = x1 - .95
    if a > x0 + 1.9 and free(a, .1):
        _cup(g, a, d + .2, zz, '#e8b428', .045, .10, '#2a120a')
        _flap(g, a - .34, d + .25, zz, .34, .03, .24, '#3a5a8a', .2)
        _flap(g, a - .33, d + .25, zz + .031, .30, .006, .21, '#f0e8d4', .2)
    if jars:                                                           # shelf with screw jars under it
        z = h + .95
        a, b = x0 + (x1 - x0) * .08, x0 + (x1 - x0) * .62
        g.box(a, b, -.24, 0, z, z + .035, wd)
        for s in (a + .05, b - .08):
            g.prism([(-.22, z), (0, z - .2), (0, z)], s, s + .03, fr)
        k = a + .14
        while k < b - .14:
            c = r.choice(['#c8a050', '#8a8a94', '#6a4a34', '#b0b4ba'])
            g.lathe([(.045, 0), (.045, -.025)], k, -.12, z, flat(r.choice(['#c8302e', '#e8b428', '#d8d4c8']), .4), 12)
            g.lathe([(.05, -.022), (.052, -.13), (0, -.135)], k, -.12, z, glass('#e4ecec', .2, .03, 0.), 12)
            g.lathe([(0, -.05 - r.uniform(0, .04)), (.044, -.06), (.045, -.125), (0, -.13)], k, -.12, z, flat(c, .5, .5), 10)
            k += .125
        k = a + .10
        while k < b - .16:
            t = r.random()
            if t < .5:
                hh = r.uniform(.10, .17)
                _tin(g, k + .05, -.12, z + .035, .05, hh, r.choice(['#c8302e', '#28508a', '#4a8a5a', '#e0a828', '#efe8da']), None if hh < .12 else '#efe8da')
                k += .125
            else:
                g.tube([(k + .03, -.12, z + .035), (k + .03, -.12, z + .15), (k + .035, -.13, z + .20)], [.028, .028, .006], flat(r.choice(['#e8b428', '#c8302e', '#4a8a5a']), .4), 9)
                k += .10
    if lamp:
        a = x0 + (x1 - x0) * .52
        g.tube([(a, -.03, h + .60), (a, -.26, h + .72), (a - .04, -.42, h + .58)], .012, _dark(), 6)
        g.lathe([(.025, .12), (.045, .11), (.13, 0), (.115, 0)], a - .05, -.44, h + .46, paint('#2f6a4c', .35, .2, .3), 18)
        g.ball(a - .05, -.44, h + .455, .045, emit('#ffe0a0', 24, 4.6), 10)
        if power:
            light('SPOT', (a - .05, -.44, h + .42), power * 1.6, '#ffd898', .05, (0, 0, 0), spot=130)
            K.glow(U(a - .05), SY(h + .4, -.44), 26, '#ffd898', .10)
    g.build()
    return h


PLATES = (('ELI 41', 'TIDEWATER', '#f0ead8', '#28508a'), ('NOPE', 'LAKELAND', '#2f6a4c', '#f4efe4'), ('MQ 1620', 'BELLWETHER', '#e8c24a', '#2a1c24'), ('2 LATE', 'NORTHFIELD', '#28508a', '#f2d34a'),
          ('HONK', 'OLD COAST', '#f4efe4', '#c8302e'), ('KS 043', 'TIDEWATER', '#c8302e', '#f4efe4'), ('RUST', 'SALT PLAINS', '#e87a28', '#f4efe4'), ('B FLAT', 'LAKELAND', '#efe8da', '#2f6a4c'))


@_art
def _plate_art(i):
    t, st, bg, fg = PLATES[i % len(PLATES)]
    im = Image.new('RGBA', (240, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 239, 119), 12, fill=bg)
    d.rounded_rectangle((5, 5, 234, 114), 9, outline=fg, width=4)
    line(d, t, BEBAS, 82, 8, fg, 236)
    line(d, st, BARLOW, 24, 88, fg, 240)
    for x in (30, 210):
        d.ellipse((x - 5, 10, x + 5, 20), fill='#2a2028')
    r = random.Random(i)
    for _ in range(14):
        x, y, q = r.uniform(0, 240), r.choice([r.uniform(0, 14), r.uniform(100, 120)]), r.uniform(3, 9)
        d.ellipse((x - q, y - q * .6, x + q, y + q * .6), fill='#8a5a3a')
    return im


def number_plates(K, u0, u1, y0, y1, n=6):
    """old number plates of invented states nailed up in a loose pattern, one hanging by a single screw"""
    x0, x1, z0, z1, r = X(u0), X(u1), Z(y1), Z(y0), R()
    ids = r.sample(range(len(PLATES)), min(n, len(PLATES)))
    rows = max(1, round((z1 - z0) / .27))
    per = math.ceil(len(ids) / rows)
    for k, i in enumerate(ids):
        c, q = k % per, k // per
        w = min(.44, (x1 - x0) / per - .03)
        x, z = x0 + (x1 - x0) * (c + .5) / per + r.uniform(-.03, .03) + (.06 if q % 2 else 0), z1 - (z1 - z0) * (q + .5) / rows + r.uniform(-.015, .015)
        rot = r.uniform(-.06, .06)
        if k == len(ids) - 1:
            rot = -.42
        _pic(_plate_art(i), x, z, w, w / 2, y=-.02, rot=rot, rough=.4)


@_art
def _tractor_cal(head='MISS OCTOBER', days=31, first=6, done=17):
    im = Image.new('RGBA', (200, 300), '#f4efe4')
    d = ImageDraw.Draw(im)
    for k in range(120):
        d.line((8, 38 + k, 192, 38 + k), fill=('#f0a050' if k < 40 else '#f0c070' if k < 74 else '#b8842c'))
    d.ellipse((130, 50, 178, 98), fill='#fff0c0')
    for k in range(7):
        d.line((8 + k * 30, 157, 60 + k * 14, 112), fill='#8a5c1c', width=3)
    # the beauty herself: red tractor with a bow
    d.rounded_rectangle((52, 82, 120, 112), 5, fill=RED, outline=INK, width=3)
    d.rectangle((116, 64, 148, 114), fill=RED, outline=INK, width=3)
    d.rectangle((110, 52, 154, 62), fill='#f4efe4', outline=INK, width=3)
    d.line((116, 62, 116, 84), fill=INK, width=4)
    d.line((148, 62, 148, 84), fill=INK, width=4)
    d.line((70, 82, 70, 56), fill=INK, width=5)
    for x, y, q, hub in ((136, 118, 30, 14), (66, 128, 19, 8)):
        d.ellipse((x - q, y - q, x + q, y + q), fill='#2a2430', outline=INK, width=2)
        d.ellipse((x - hub, y - hub, x + hub, y + hub), fill=YEL, outline=INK, width=2)
    for s in (-1, 1):
        d.polygon([(88, 80), (88 + s * 22, 66), (88 + s * 22, 92)], fill=PNK, outline=INK)
    d.ellipse((82, 74, 94, 86), fill=PNK, outline=INK)
    line(d, 'TRACTORS OF THE MONTH', BEBAS, 27, 6, INK, 200)
    line(d, head, LOBSTER, 34, 160, RED, 200)
    f = font(BARLOW, 17)
    for k in range(days):
        c, w = (k + first) % 7, (k + first) // 7
        x, y = 16 + c * 25, 204 + w * 15.5
        d.text((x, y), str(k + 1), font=f, fill=RED if c == 0 else INK)
        if k < done:
            d.line((x - 1, y + 15, x + 14, y + 4), fill='#28508a', width=3)
    return im


def tractor_calendar(K, u, y, w=.42):
    """a garage calendar, only that the beauty of the month is a tractor with a bow"""
    g, x, z = G('calendar'), X(u), Z(y)
    g.box(x - w / 2 + .02, x + w / 2 - .02, -.012, 0, z - w * .75, z + w * .75, flat('#e0d8c4'))
    g.tube([(x - .06, -.012, z + w * .75), (x, -.012, z + w * .75 + .07), (x + .06, -.012, z + w * .75)], .005, _ste(), 4)
    g.lathe([(.012, 0), (.012, -.02), (0, -.02)], x, 0, z + w * .75 + .07, _ste(), 8, 'y')
    g.build()
    _pic(_tractor_cal(), x, z, w, w * 1.5, y=-.018, rough=.4)


# ================================================================================================= GYM AND YOUTH CLUB
@_art
def _photo_art(who, tone, bg, w=220, h=170, line_=''):
    """old photograph of people from the game: who = ((name, animation, frame, flip), ...)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for k in range(h):
        d.line((0, k, w, k), fill=tuple(int(int(bg[i:i + 2], 16) * (1.15 - .45 * k / h)) if int(bg[i:i + 2], 16) * (1.15 - .45 * k / h) < 255 else 255 for i in (1, 3, 5)))
    n = len(who)
    for k, (cid, anim, i, flip) in enumerate(who):
        f, ox, oy = sprites.frame(cid, anim, i)
        q = h * 1.45 / 104
        f = f.resize((int(f.width * q), int(f.height * q)), Image.LANCZOS)
        if flip:
            f = f.transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(f, (int(w * (k + .5) / n - f.width / 2), int(h * .12 + (k % 2) * h * .05)))
    if tone:
        g = im.convert('L')
        a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in tone]
        im = Image.merge('RGB', [g.point([int(a[c] + (b[c] - a[c]) * v / 255) for v in range(256)]) for c in range(3)]).convert('RGBA')
    d = ImageDraw.Draw(im)
    if line_:
        f = fit(d, line_, MARKER, w * .9, 26)
        d.text((8, h - 32), line_, font=f, fill='#fff4dc', stroke_width=2, stroke_fill=INK)
    return im


SEPIA, GREY = ('#2c1a14', '#f2dcb4'), ('#16141c', '#e8e6e4')


def photo(K, u, y, w=.44, h=.34, who=(('towna', 'victory', 1, False), ('townc', 'talk', 0, True)), tone=SEPIA, frame='#5a3a26', bg='#8a7a64', words='', rot=0., g=None):
    """framed photograph of people of the game: who = ((name, animation, frame, flip), ...), tone=None for a colour print; u, y = its middle"""
    q, x, z = g or G('photograph'), X(u), Z(y)
    v0 = len(q.v)
    q.box(x - w / 2 - .03, x + w / 2 + .03, -.028, 0, z - h / 2 - .03, z + h / 2 + .03, wood(frame, rough=.4) if frame[1] != 'g' else _bra())
    q.box(x - w / 2 - .004, x + w / 2 + .004, -.032, -.02, z - h / 2 - .004, z + h / 2 + .004, flat('#efe6d0'))
    if not g:
        q.build()
    _pic(_photo_art(tuple(who), tone, bg, int(w * 460), int(h * 460), words), x, z, w * .93, h * .92, y=-.036, rough=.3, rot=rot)


GLOVES = {('towna', 'guard', 0): ((44, 25), (49, 20)), ('towna', 'guard', 1): ((45, 20), (49, 15)), ('towna', 'punch_a', 1): ((40, 46), (51, 43)), ('towna', 'punch_a', 2): ((42, 44), (54, 42)),
          ('townc', 'guard', 0): ((36, 25), (40, 20)), ('townc', 'guard', 1): ((36, 20), (40, 15)), ('townc', 'punch_a', 1): ((30, 46), (41, 43)), ('townc', 'punch_a', 2): ((31, 45), (42, 42))}


@_art
def _boxer(cid, anim, i, dress, c):
    im, _, _ = sprites.frame(cid, anim, i)
    im = (sprites.redress(im, dress) if dress else im).copy()
    d = ImageDraw.Draw(im)
    for x, y in GLOVES.get((cid, anim, i), ()):
        d.ellipse((x - 8, y - 7, x + 7, y + 7), fill=c, outline=INK, width=2)
        d.arc((x - 5, y - 5, x + 3, y + 3), 190, 280, fill='#f8d8c8', width=2)
    return im


def _scene(name, actors, fps=6, wait=None, runs=1, clip=None, glow=.4):
    """people who act together: actors = [(draw(anim, i) -> path, cid, x, y, z, flip, [(anim, i), ...one per frame])]"""
    n = max(len(a[6]) for a in actors)
    sets = []
    for draw, cid, x, y, z, flip, seq in actors:
        seen = {}
        for key in seq:
            if key not in seen:
                im, ox, oy = sprites.frame(cid, *key)
                q = 1. / (2 * S)
                seen[key] = card(draw(*key), x + (im.width / 2 - ox) * q * (-1 if flip else 1), z + (oy - im.height / 2) * q / CT, im.width * q, im.height * q / CT, y=y, glow=glow, flip=flip, rough=.9, name='person ' + cid)
        sets.append((seen, seq))

    def pose(i):
        for seen, seq in sets:
            for key, o in seen.items():
                o.hide_render = key != seq[i % len(seq)]
    pose(0)
    if name:
        b = geo.bounds([o for s, _ in sets for o in s.values()], 1.)
        if clip:
            b = (max(b[0], clip[0]), min(b[1], clip[1]), max(b[2], clip[2]), min(b[3], clip[3]))
        core.K.anim(name, b, n, fps, pose, **(dict(wait=list(wait), runs=runs) if wait else {}))


def ring(K, u0, u1, y=219, depth=2.7, h=.62, apron='#28508a', words='NOBODY FIGHTS ALONE', fight=True, corners=('#c8302e', '#28508a'), rope=('#c8302e', '#efe8da', '#28508a'), name='ring'):
    """boxing ring 130 to 210 u wide, front foot at line y, reaching `depth` metres back: apron with words, ropes, corner posts, stool, bucket and
    two youngsters sparring (fight=False: empty)"""
    g, x0, x1, d, r = G('boxing ring'), X(u0), X(u1), D(y), R()
    d1 = min(d + depth, -.12)
    ap, cv = cloth(apron), stone('#c6b99e', .95, .8, .1, False, .1)
    g.box(x0 + .06, x1 - .06, d + .06, d1 - .06, 0, h - .05, _dark())
    n = max(6, int((x1 - x0) * 2.2))
    g.sheet(lambda u, v: (x0 + (x1 - x0) * u, d + .018 * math.sin(u * n * 6.283) * (1 - v) - .02 * (1 - v), .03 + (h - .05) * v), n * 6, 2, ap)
    for s, x in ((-1, x0), (1, x1)):
        g.box(x - .012, x + .012, d, d1, .03, h - .02, ap)
    g.box(x0 - .05, x1 + .05, d - .05, d1, h - .05, h, cv)
    g.box(x0 - .055, x1 + .055, d - .062, d - .05, h - .075, h + .012, cloth('#e8b428'))
    if words:
        t = _word(words, (x0 + x1) / 2, h * .46, min(.30, h * .52), '#fff4d8', d - .045, ALFA)
        if t.dimensions.x > (x1 - x0) * .9:
            t.scale = ((x1 - x0) * .9 / t.dimensions.x, 1, 1)
    top = h + 1.42
    P = [(x0 + .10, d + .06), (x1 - .10, d + .06), (x1 - .10, d1 - .12), (x0 + .10, d1 - .12)]
    pads = (corners[0], '#efe8da', corners[1], '#efe8da')
    zs = [h + .42, h + .80, h + 1.18]
    for (x, yy), c in zip(P, pads):
        g.lathe([(.05, 0), (.05, top - h), (.06, top - h + .01), (.06, top - h + .05), (0, top - h + .07)], x, yy, h, ss('#8a9098'), 14)
        sx = 1 if x < (x0 + x1) / 2 else -1
        sy = 1 if yy < (d + d1) / 2 else -1
        for z in zs:
            g.rbox(x + sx * .10, yy + sy * .12, z - .12, .14, .09, .24, sx * sy * .8, paint(c, .4, .15, .3, coat=.2))
    for k, z in enumerate(zs):
        m = flat(rope[k % len(rope)], .7)
        for i in range(4):
            (xa, ya), (xb, yb) = P[i], P[(i + 1) % 4]
            g.wire((xa, ya, z), (xb, yb, z), .035 if i % 2 == 0 else .015, .019, m, 12)
    for i in (0, 2):                                                   # ties between the ropes
        (xa, ya), (xb, yb) = P[i], P[(i + 1) % 4]
        for t in (.34, .67):
            g.box(xa + (xb - xa) * t - .015, xa + (xb - xa) * t + .015, ya - .022, ya + .022, zs[0] - .03, zs[2] - .02, flat('#e8e0d0'))
    # corner: stool, bucket, towel over the rope, steps outside
    sx = x0 + .46
    g.lathe([(.15, .40), (.16, .43), (.15, .46), (0, .465)], sx, d1 - .55, h, paint(corners[0], .4, .2, .3), 16)
    for a in (.8, 2.4, 3.9, 5.5):
        g.tube([(sx + .08 * math.cos(a), d1 - .55 + .08 * math.sin(a), h + .41), (sx + .16 * math.cos(a), d1 - .55 + .16 * math.sin(a), h)], .013, _ste(), 6)
    g.lathe([(.10, 0), (.13, .22), (.12, .22), (0, .03)], x0 - .28, d + .55, 0, galv(), 16)
    _bottle(g, x0 - .06, d + .30, h, .24, .04, '#8ac0d0', '#efe8da')
    a = x0 + (x1 - x0) * .18
    g.sheet(lambda u, v: (a + .26 * u, d + .06 - .03 * math.cos(v * 3.1416) - .012 * math.sin(u * 12), zs[2] + .024 - .012 - .42 * abs(v - .4) - .035 * .3), 6, 8, cloth('#efe8da', '#7ab0a8', .05))
    for k in range(3):
        g.box(x1 + .02, x1 + .46 - k * .13, d + .3, d + .95, k * h / 3, (k + 1) * h / 3 - .01, wood('#9a7048', .6, .7, .7))
    g.build()
    if fight:
        mx, my = (x0 + x1) / 2 + .1, (d + d1) / 2 + .1
        A = lambda an, i: _boxer('towna', an, i, 0, RED)
        B = lambda an, i: _boxer('townc', an, i, 3, '#2a5ab0')
        ga, gb, j1, j2 = ('guard', 0), ('guard', 1), ('punch_a', 1), ('punch_a', 2)
        _scene(name and name + '_spar', [(A, 'towna', mx - .62, my, h, False, [ga, gb, ga, j1, j2, ga, gb, ga]), (B, 'townc', mx + .62, my + .05, h, True, [gb, ga, ga, gb, gb, ga, j2, j1])], 5, (1, 3), 2,
               clip=None, glow=.35)


def ring_bell(K, u, y, power=3, name='bell'):
    """round bell and timer box on the wall with a red lamp that lights for the last seconds of every round"""
    g, x, z = G('ring bell'), X(u), Z(y)
    g.box(x - .30, x + .30, -.03, 0, z - .20, z + .20, wood('#7a4a2c', rough=.4))
    g.lathe([(0, -.12), (.03, -.12), (.05, -.10), (.13, -.075), (.155, -.045), (.14, -.045), (0, -.07)], x - .11, 0, z, _bra(), 24, 'y')
    g.lathe([(.018, -.12), (.018, -.14), (0, -.145)], x - .11, 0, z, _ste(), 8, 'y')
    g.tube([(x - .11, -.08, z - .17), (x + .02, -.10, z - .16), (x + .03, -.10, z - .06)], .010, _ste(), 5)
    g.box(x + .09, x + .27, -.09, -.02, z - .14, z + .05, paint('#2f3a44', .4, .2, .3))
    _word('3 MIN', x + .18, z - .045, .075, '#ffe0a0', -.09)
    g.lathe([(.05, -.03), (.05, -.05)], x + .18, 0, z + .115, _dark(), 14, 'y')
    g.build()
    with grab() as o:
        q = G('round lamp')
        q.ball(x + .18, -.06, z + .115, .045, emit('#ff3020', 10, 3.2), 12)
        q.build()
        if power:
            light('POINT', (x + .18, -.16, z + .115), power, '#ff4030', .04)
    if name:
        K.flicker(name, (U(x - .1), U(x + .6), y - 18, y + 10), o, 'blink', period=9., duty=.22)
        K.glow(U(x + .18), SY(z + .115), 20, '#ff4030', .14, link=name)


def heavy_bag(K, u, y=222, z=.62, h=1.12, c='#a83028', top=3.5, r=.20, words='', patch=True, speed=.38, amp=2.2, name='bag'):
    """punching bag on chains that swings in the game: hangs `top` metres high over floor line y, its lower end z metres up; mended with tape"""
    x, d, q = X(u), D(y), R()
    g = G('bag hook')
    g.box(x - .10, x + .10, d - .10, d + .10, top + .03, top + .06, iron())
    g.tube([(x, d, top + .03), (x, d, top - .03)], .02, iron(), 7)
    g.build()
    with grab() as o:
        b, m, st, zt = G('heavy bag'), paint(c, .42, .25, .4, under=shade(c, -.4)), ss('#a8aeb6'), z + h
        for k in range(int((top - zt - .30) / .07)):
            if k % 2:
                b.ring(x, 0, top - .05 - k * .07, .014, .030, d - .007, d + .007, st, 8)
            else:
                b.box(x - .007, x + .007, d - .028, d + .028, top - .085 - k * .07, top - .02 - k * .07, st)
        for k in range(4):
            a = k * math.pi / 2 + .6
            b.tube([(x, d, zt + .30), (x + r * .82 * math.cos(a), d + r * .82 * math.sin(a), zt - .01)], .011, st, 5)
        b.lathe([(0, 0), (r * .8, .01), (r * .97, .07), (r, .16), (r * 1.02, h * .45), (r, h - .12), (r * .93, h - .04), (r * .7, h), (0, h + .01)], x, d, z, m, 26)
        for e in (.14, h - .14):
            b.lathe([(r * 1.012, e - .018), (r * 1.035, e), (r * 1.012, e + .018)], x, d, z, _dark(), 26)
        t = flat('#b8bcc0', .5)
        if patch:                                                      # silver tape around the worn middle
            for e, w in ((h * .52, .055), (h * .60, .04)):
                b.lathe([(r * 1.026, e - w), (r * 1.032, e + w)], x, d, z, t, 26)
            b.poly([(x - .13, d - r * .95, z + h * .30), (x - .02, d - r * 1.045, z + h * .26), (x + .02, d - r * 1.045, z + h * .33), (x - .11, d - r * .97, z + h * .37)], t)
        b.build()
        if words:
            _word(words, x, z + h * .78, .13, '#f0e0c0', d - r * 1.03, BEBAS, w=min(r * 1.35, .06 * len(words)))
    if name:
        K.sprite(name, 'sway', U(x), SY(top, d), o, amp=amp * q.uniform(.8, 1.2), speed=speed * q.uniform(.85, 1.15))


def speed_ball(K, u, y=132, c='#a83028', name='speedball'):
    """small ball under a round board on the wall, y = line of the board: now and then it rattles as if somebody had just walked off"""
    g, x, z = G('speed ball board'), X(u), Z(y)
    wd = wood('#b88450', rough=.5)
    g.box(x - .07, x + .07, -.05, 0, z - .55, z + .25, wd)
    for s in (-1, 1):
        g.tube([(x + s * .05, -.03, z - .48), (x + s * .22, -.36, z - .02)], .020, iron(), 7)
    g.lathe([(0, 0), (.30, 0), (.31, .02), (.30, .06), (0, .06)], x, -.38, z, wd, 28)
    g.lathe([(.29, .062), (.31, .062), (.31, .075), (.29, .075)], x, -.38, z, _ste(), 28)
    g.build()
    with grab() as o:
        b = G('speed ball')
        m = flat(c, .3, .5)
        b.tube([(0, 0, 0), (0, 0, -.06)], .018, _ste(), 7)
        b.lathe([(0, -.36), (.055, -.35), (.105, -.29), (.115, -.24), (.09, -.15), (.04, -.07), (0, -.05)], 0, 0, 0, m, 18)
        for a in (0, 1.57):
            b.tube([(.118 * math.cos(a), .118 * math.sin(a) - .001, -.24), (.108 * math.cos(a), .108 * math.sin(a), -.30), (0, 0, -.365)], .005, _dark(), 4)
        b.build([(x, -.38, z)])
    if name:
        seq = (0, .75, .15, -.75, -.15, .55)

        def go(i):
            for q in o:
                q.rotation_euler = (0, seq[i], 0)
        b0 = geo.bounds(o, 1.)
        K.anim(name, (U(x - .42), U(x + .42), b0[2] - 1, b0[3] + 3), 6, 20, go, wait=[7, 18], runs=9)


def _trophy(g, x, y, z, h=.34, kind=0, gold=True):
    m = metal('#e0ac3c', .22, 0., .2, .75) if gold else ss('#d4d8de', .2)
    b = flat('#2a1c20', .2)
    k = h / .34
    g.box(x - .06 * k, x + .06 * k, y - .05 * k, y + .05 * k, z, z + .05 * k, b)
    g.box(x - .045 * k, x + .045 * k, y - .052 * k, y - .05 * k, z + .012 * k, z + .036 * k, _bra())
    if kind % 4 == 0:                                                  # cup with ears
        g.lathe([(.03 * k, .05 * k), (.012 * k, .08 * k), (.012 * k, .12 * k), (.06 * k, .17 * k), (.078 * k, .30 * k), (.07 * k, .30 * k), (0, .20 * k)], x, y, z, m, 16)
        for s in (-1, 1):
            g.tube([(x + s * .072 * k, y, z + .28 * k), (x + s * .12 * k, y, z + .26 * k), (x + s * .11 * k, y, z + .19 * k), (x + s * .058 * k, y, z + .175 * k)], .009 * k, m, 6)
    elif kind % 4 == 1:                                                # little boxer on a column
        g.lathe([(.022 * k, .05 * k), (.022 * k, .18 * k), (.035 * k, .19 * k), (.035 * k, .20 * k), (0, .20 * k)], x, y, z, paint('#28508a', .3, 0., .1), 12)
        g.tube([(x - .018 * k, y, z + .20 * k), (x, y, z + .26 * k), (x + .02 * k, y, z + .20 * k)], .010 * k, m, 6)
        g.tube([(x, y, z + .25 * k), (x, y, z + .305 * k)], [.014 * k, .022 * k], m, 8)
        g.ball(x, y, z + .34 * k, .020 * k, m, 9)
        for s, q in ((-1, .02), (1, .055)):
            g.tube([(x + s * .02 * k, y, z + .30 * k), (x + (.02 + q) * k, y - .01, z + .29 * k), (x + (.035 + q) * k, y - .01, z + .315 * k)], .009 * k, m, 6)
    elif kind % 4 == 2:                                                # star on a stem
        g.tube([(x, y, z + .05 * k), (x, y, z + .20 * k)], .010 * k, m, 7)
        q = [(x + (.075 if i % 2 == 0 else .032) * k * math.sin(-i * math.pi / 5), z + (.26 + (.075 if i % 2 == 0 else .032) * math.cos(i * math.pi / 5)) * k) for i in range(10)]
        g.slab(q, y - .012, y + .012, m)
    else:                                                              # plate on a stand
        g.lathe([(0, -.012), (.10 * k, -.012), (.11 * k, 0), (0, 0)], x, y, z + .16 * k, m, 22, 'y')
        g.lathe([(0, -.016), (.055 * k, -.014)], x, y, z + .16 * k, flat('#a87a24' if gold else '#9aa0a8', .4), 18, 'y')


def trophy_shelf(K, u0, u1, y=132, belt=True, rows=1, who=None, power=14):
    """shelf of trophies, no two alike: the smallest carries the largest ribbon, one cup holds pencils; below it the champion's belt in a glass case and
    a photograph (who = a name from the game)"""
    g, x0, x1, z, r = G('trophies'), X(u0), X(u1), Z(y), R()
    wd = wood('#7a4a2c', rough=.35)
    for j in range(rows):
        zz = z + j * .50
        g.box(x0, x1, -.27, 0, zz - .035, zz, wd)
        for a in (x0 + .10, x1 - .13):
            g.prism([(-.24, zz - .035), (0, zz - .24), (0, zz - .035)], a, a + .03, wd)
        x, k, n = x0 + .14, 0, max(3, int((x1 - x0) / .26))
        tiny, pens = r.randrange(1, n - 1), r.randrange(0, n)
        while x < x1 - .08:
            h = r.uniform(.28, .42)
            if k == tiny and j == 0:
                _trophy(g, x, -.14, zz, .17, 0, True)
                for s in (-1, 1):
                    g.poly([(x + .03, -.215, zz + .10), (x + .03 + s * .05 - .02, -.215, zz - .10), (x + .03 + s * .05 + .02, -.215, zz - .10)], flat(BLU))
                g.lathe([(0, -.012), (.045, -.010), (.075, 0)], x + .03, -.21, zz + .10, flat(BLU, .6), 14, 'y')
                g.lathe([(0, -.014), (.035, -.013)], x + .03, -.21, zz + .10, flat('#fff4d8', .6), 12, 'y')
                _word('5', x + .03, zz + .10, .05, INK, -.226)
            else:
                kind = (k * 3 + j + r.randrange(2)) % 4 if k != pens else 0
                _trophy(g, x, -.14, zz, h, kind, r.random() < .7)
                if k == pens:
                    for e in range(4):
                        g.tube([(x - .02 + e * .015, -.14, zz + h * .7), (x - .06 + e * .04, -.14, zz + h * 1.18)], .007, flat(('#e8b428', '#c8302e', '#3a8a5a', '#e8b428')[e]), 5)
            x += r.uniform(.24, .33)
            k += 1
    if belt:
        c, a = (x0 + x1) / 2 - (.25 if who else 0), min(.52, (x1 - x0) * .32)
        zb = z - .42
        g.box(c - a - .04, c + a + .04, -.08, 0, zb - .19, zb + .19, wd)
        g.box(c - a, c + a, -.084, -.07, zb - .15, zb + .15, cloth('#7a1c2c'))
        m = metal('#e8b844', .2, 0., .2, .75)
        n = 14
        for k in range(n):
            t0, t1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
            F = lambda t: -.055 + .075 * t * t
            g.poly([(c + t0 * a * .94, -.09, zb + F(t0) - .055 + .02 * abs(t0)), (c + t1 * a * .94, -.09, zb + F(t1) - .055 + .02 * abs(t1)), (c + t1 * a * .94, -.09, zb + F(t1) + .055 - .02 * abs(t1)), (c + t0 * a * .94, -.09, zb + F(t0) + .055 - .02 * abs(t0))], flat('#1c1a22', .3))
        g.lathe([(0, -.03), (.06, -.03), (.115, -.015), (.12, 0)], c, -.09, zb - .045, m, 22, 'y')
        g.lathe([(0, -.036), (.05, -.034)], c, -.09, zb - .045, flat('#c8302e', .2), 16, 'y')
        for s in (-1, 1):
            for e, q in ((.46, .055), (.76, .038)):
                g.lathe([(0, -.02), (q * .8, -.018), (q, 0)], c + s * a * e, -.09, zb - .055 + .075 * e * e, m, 14, 'y')
        g.quad(c - a, c + a, zb - .15, zb + .15, -.135, glass('#f4fafa', .10, .02, 0.))
    g.build()
    if who:
        photo(K, u1 - 11, y + 11, .40, .42, ((who, 'victory', 1, False),))
    if power:
        light('AREA', ((x0 + x1) / 2, -.55, z + .75), power, '#ffe0b0', (x1 - x0) * .8, (math.radians(38), 0, 0), .2)


BILLS = (('SATURDAY 8 PM', 'KID LANTERN', 'IRON MOSS', 'CANAL HALL', '#e8b83a', '#2a1c24', '#c8302e'), ('TITLE FIGHT', 'BIG AGNES', 'DOLLY DYNAMO', 'TEN ROUNDS, NO BISCUITS', '#efe4cc', '#c8302e', '#28406a'),
         ('GRUDGE MATCH', 'THE BAKER', 'THE OTHER BAKER', 'DOCK STREET ARMORY', '#c8302e', '#fff0d0', '#2a1c24'), ('ONE NIGHT ONLY', 'SAILOR PIKE', 'GENTLE BORIS', 'BRING A CUSHION', '#7ab0a8', '#2a1c24', '#f4efe4'))


@_art
def _fight_bill(i, w=240, h=340):
    top, a, b, foot, bg, c1, c2 = BILLS[i % len(BILLS)]
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for k in range(18):
        t0, t1 = k * math.pi / 9, (k + .5) * math.pi / 9
        d.polygon([(w / 2, 178), (w / 2 + 400 * math.cos(t0), 178 + 400 * math.sin(t0)), (w / 2 + 400 * math.cos(t1), 178 + 400 * math.sin(t1))], fill=core.hexmix(bg, '#ffffff', .16))
    d.rectangle((6, 6, w - 7, h - 7), outline=c1, width=4)
    line(d, top, ALFA, 34, 12, c1, w)
    for k, (cid, anim, f, flip, c) in enumerate((('towna', 'guard', i % 2, False, c1), ('townc', 'guard', (i + 1) % 2, True, c2))):
        s = sprites.frame(cid, anim, f)[0].crop((0, 0, 57, 62)).resize((142, 155), Image.LANCZOS)
        if flip:
            s = s.transpose(Image.FLIP_LEFT_RIGHT)
        L = s.convert('L').point(lambda v: 255 if v > 105 else 0)
        tone_ = Image.composite(Image.new('RGBA', s.size, core.hexmix(bg, '#ffffff', .5)), Image.new('RGBA', s.size, c), L)
        im.paste(tone_, (4 if not flip else w - 146, 100), s.split()[3])
    line(d, a, BUNGEE, 38, 52, c1, w)
    d.rectangle((0, 252, w, h - 7), fill=bg)
    d.ellipse((w / 2 - 22, 224, w / 2 + 22, 264), fill=c2, outline=c1, width=3)
    line(d, 'vs', LOBSTER, 30, 224, bg, w)
    line(d, b, BUNGEE, 38, 262, c2, w)
    line(d, foot, BEBAS, 25, 305, c1, w)
    d.rectangle((6, 6, w - 7, h - 7), outline=c1, width=4)
    return im


def fight_bills(K, u0, u1, y=130, h=.86, n=None, first=0):
    """old fight posters in a row, slightly crooked, one torn at the corner; y = their middle"""
    x0, x1, z, r = X(u0), X(u1), Z(y), R()
    w = h * 240 / 340
    n = n or max(1, int((x1 - x0) / (w + .06)))
    g = G('poster tacks')
    for k in range(n):
        x, zz, a = x0 + (x1 - x0) * (k + .5) / n, z + r.uniform(-.05, .05), r.uniform(-.035, .035)
        _pic(_fight_bill(first + k), x, zz, w, h, y=-.014, rot=a, fade=.12)
        for s in (-1, 1):
            g.lathe([(.016, -.016), (.016, -.024), (0, -.028)], x + s * w * .44, 0, zz + h * .46, flat('#d8b040', .3), 8, 'y')
        if k == 1:
            g.poly([(x + w * .5, -.018, zz - h * .5), (x + w * .5, -.018, zz - h * .28), (x + w * .16, -.05, zz - h * .40), (x + w * .2, -.018, zz - h * .5)], flat('#d8ccb4', .9))
    g.build()


@_art
def _sticker(t, bg, fg, w=110, h=44):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 8, fill='#f4efe4')
    d.rounded_rectangle((4, 4, w - 5, h - 5), 6, fill=bg)
    line(d, t, MARKER, h * .72, h * .02, fg, w)
    return im


def lockers(K, u0, u1, y=None, h=1.78, c='#4a7a8a', open_=None, stickers=('ELI', 'KIKI', 'NO', '7'), alt=None, dp=.42):
    """row of dented steel lockers 8 to 9 u wide: stickers, a padlock, a sports bag and shoes on top; open_ = number of the door that stands open
    (towel, photo, shirt inside; None = by dice, -1 = none)"""
    g, x0, x1, r = G('lockers'), X(u0), X(u1), R()
    d, n = _front(y, dp), max(2, round((x1 - x0) / .31))
    w = (x1 - x0) / n
    m, m2 = paint(c, .4, .3, .5, under='#8a8a90'), paint(alt or shade(c, -.14), .4, .4, .6, under='#8a8a90')
    k_open = r.randrange(1, n - 1) if open_ is None and n > 2 else open_ if open_ is not None else -1
    g.box(x0, x1, d + dp - .02, d + dp, .08, h, m2)
    g.box(x0, x1, d + .01, d + dp, h - .02, h, m)
    g.box(x0 + .02, x1 - .02, d + .05, d + dp, 0, .08, _dark())
    put = list(stickers)
    for k in range(n + 1):
        a = x0 + w * k
        g.box(a - .008, a + .008, d + .008, d + dp, .08, h, m2)
    for k in range(n):
        a, b = x0 + w * k + .010, x0 + w * (k + 1) - .010
        if k == k_open:
            g.box(a, b, d + dp - .03, d + dp - .02, .10, h - .03, flat(shade(c, -.55)))
            g.box(a, b, d + .02, d + dp, h - .36, h - .345, m2)
            v0 = len(g.v)                                              # the door, swung to the left
            g.box(a, b, d - .004, d + .010, .09, h - .02, m)
            g.turn(-1.95, a, d, v0)
            _pic(_photo_art((('townd', 'talk', 1, False),), SEPIA, '#8a7a64', 90, 110), a + w * .5, h - .52, .13, .16, y=d + dp - .04, rot=.06)
            g.sheet(lambda u, v: (a + .03 + (b - a - .08) * u, d + .16 + .02 * math.sin(u * 15), h - .42 - .80 * v), 10, 2, cloth('#efe8da', '#c8302e', .06))
            g.box(a + .02, b - .04, d + .06, d + .34, h - .34, h - .20, flat('#c8302e', .4))
            for s in (0, 1):
                g.box(a + .03 + s * .12, a + .12 + s * .12, d + .04, d + .30, .085, .17, flat('#efe8da'))
            continue
        q = r.random() < .3
        g.box(a, b, d - .004, d + .010, .09, h - .02, m2 if q else m)
        for zz in (h - .22, h - .28, h - .34, .26, .32):
            g.box(a + .05, b - .05, d - .008, d - .003, zz, zz + .022, _dark())
        hx = b - .045
        g.box(hx - .012, hx + .012, d - .03, d - .004, h * .50, h * .50 + .12, ss())
        g.box((a + b) / 2 - .035, (a + b) / 2 + .035, d - .009, d - .003, h - .13, h - .08, flat('#efe8da'))
        if r.random() < .45:
            g.box(hx - .03, hx + .03, d - .055, d - .03, h * .50 - .07, h * .50, _bra())
            g.tube([(hx - .018, d - .042, h * .50), (hx - .018, d - .042, h * .50 + .04), (hx + .018, d - .042, h * .50 + .04), (hx + .018, d - .042, h * .50)], .006, ss(), 5)
        if r.random() < .5:                                            # a dent
            g.lathe([(0, .006), (.06, -.006), (.09, -.004)], (a + b) / 2 + r.uniform(-.04, .02), d - .002, r.uniform(.5, .8), m2, 10, 'y')
        if put and (k % 2 == 0 or n < 5):
            t = put.pop(0)
            _pic(_sticker(t, r.choice(['#c8302e', '#e8b428', '#28508a', '#3a8a5a']), '#f8f4e8'), (a + b) / 2 - .01, h * r.uniform(.62, .74), min(.27, w * .9), .115, y=d - .012, rot=r.uniform(-.25, .25))
    # on top
    a = x0 + (x1 - x0) * .32
    g.tube([(a - .30, d + .22, h + .13), (a + .30, d + .22, h + .13)], .125, cloth('#b04a2a'), 14)
    for s in (-.16, .16):
        g.lathe([(.128, -.02), (.130, 0), (.128, .02)], a + s, d + .22, h + .13, _dark(), 14, 'x')
    g.tube([(a - .16, d + .10, h + .2), (a - .10, d + .06, h + .32), (a + .10, d + .06, h + .32), (a + .16, d + .10, h + .2)], .014, _dark(), 6)
    a = x1 - .30
    for s in (0, 1):
        g.box(a + s * .13, a + .09 + s * .13, d + .10, d + .36, h, h + .07, flat('#efe8da', .7))
        g.box(a + s * .13, a + .09 + s * .13, d + .22, d + .36, h + .07, h + .13, flat('#efe8da', .7))
        g.box(a + s * .13 - .002, a + .092 + s * .13, d + .098, d + .36, h, h + .02, flat('#c8302e'))
    g.build()


def hoop(K, u, y=112, w=1.10, h=.78, stuck=True, name='net'):
    """basketball hoop on the wall, y = line of the ring (3 m up = y 116): the ball that got stuck behind the rim is still there"""
    g, x, z = G('hoop'), X(u), Z(y)
    b = -.42
    g.box(x - w / 2, x + w / 2, b, b + .035, z - .10, z - .10 + h, paint('#efe8da', .5, .5, .6, under='#9a7a5a'))
    for a0, a1, z0, z1 in ((-w / 2, w / 2, -.10, -.06), (-w / 2, w / 2, h - .14, h - .10), (-w / 2, -w / 2 + .04, -.10, h - .10), (w / 2 - .04, w / 2, -.10, h - .10),
                           (-.21, .21, .04, .075), (-.21, .21, .36, .395), (-.21, -.175, .04, .39), (.175, .21, .04, .39)):
        g.box(x + a0, x + a1, b - .005, b, z + z0, z + z1, flat(RED, .6))
    for s in (-1, 1):
        g.tube([(x + s * .3, b + .03, z + .50), (x + s * .3, 0, z + .62)], .022, iron(), 6)
        g.tube([(x + s * .3, b + .03, z + .02), (x + s * .3, 0, z - .22)], .022, iron(), 6)
    q, cy = .225, b - .27
    n = 26
    for k in range(n):
        t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        g.tube([(x + q * math.cos(t0), cy + q * math.sin(t0), z), (x + q * math.cos(t1), cy + q * math.sin(t1), z)], .016, paint('#e06a28', .4, .3, .4), 6, False)
    g.box(x - .07, x + .07, cy + q - .01, b, z - .03, z + .02, paint('#e06a28', .4, .3, .4))
    if stuck:
        bx, by, bz = x + .19, b - .14, z + .13
        g.ball(bx, by, bz, .125, flat('#d8742c', .7), 18)
        for a, e in ((0, 0), (1.2, 0), (.6, 1.3)):
            pts = []
            for i in range(17):
                t = i * 2 * math.pi / 16
                p = Vector((.128 * math.cos(t), 0, .128 * math.sin(t)))
                c_, s_ = math.cos(a), math.sin(a)
                p = Vector((p.x * c_, p.x * s_, p.z))
                p = Vector((p.x, p.y * math.cos(e) - p.z * math.sin(e), p.y * math.sin(e) + p.z * math.cos(e)))
                pts.append((bx + p.x, by + p.y, bz + p.z))
            g.tube(pts, .004, _dark(), 4, False)
    g.build()
    with grab() as o:
        t, m = G('net'), flat('#efe8da', .9)
        for k in range(12):
            for e in (1, -1):
                pts = []
                for j in range(5):
                    f, a = j / 4, 2 * math.pi * (k + e * j * .5) / 12
                    rr = q * (1 - .42 * f ** .8)
                    pts.append((x + rr * math.cos(a), cy + rr * math.sin(a), z - .42 * f - (.05 if k % 5 == 2 and j == 4 else 0)))
                t.tube(pts, .0065, m, 4, False)
        t.build()
    if name:
        K.sprite(name, 'sway', U(x), SY(z, cy), o, amp=2.2, speed=.5)


@_art
def _reflection(w, h, seed=0, words=''):
    """what a big old mirror shows: windows, a lamp, streaks, brown spots along the edge"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#8a9ca8')
    d = ImageDraw.Draw(im)
    for k in range(h):
        t = k / h
        d.line((0, k, w, k), fill=core.hexmix('#a8b4b4', '#5a5a66', t ** .8))
    for k in range(3):                                                 # the windows across the room
        x = w * (.10 + .33 * k)
        d.rectangle((x, h * .12, x + w * .2, h * .50), fill='#f0d8a0')
        d.line((x + w * .1, h * .12, x + w * .1, h * .50), fill='#6a6068', width=3)
        d.line((x, h * .31, x + w * .2, h * .31), fill='#6a6068', width=3)
    d.rectangle((0, h * .78, w, h), fill='#7a6250')
    im = im.filter(ImageFilter.GaussianBlur(5))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for a, b in ((.12, .07), (.24, .025), (.62, .10), (.80, .03)):
        d.polygon([(w * a, h), (w * (a + b), h), (w * (a + b) + h * .5, 0), (w * a + h * .5, 0)], fill=(255, 255, 255, 70))
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    for _ in range(60):
        e = r.choice('lrtb')
        x = r.uniform(0, 8) if e == 'l' else w - r.uniform(0, 8) if e == 'r' else r.uniform(0, w)
        y = r.uniform(0, 6) if e == 't' else h - r.uniform(0, 6) if e == 'b' else r.uniform(0, h)
        q = r.uniform(1, 5)
        d.ellipse((x - q, y - q, x + q, y + q), fill='#6a5a50')
    if words:
        t = Image.new('RGBA', im.size, (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        f = fit(td, words, MARKER, w * .74, h * .20)
        td.text((w * .12, h * .56), words, font=f, fill=(250, 246, 236, 235))
        im.alpha_composite(t.rotate(4, Image.BICUBIC))
    return im


def mirror(K, u0, u1, y0, y1, words='GUARD UP!', crack=True, frame='#b88450', seed=0):
    """large wall mirror, blind at the edges, with a word in soap and a crack held by tape"""
    g, x0, x1, z0, z1 = G('mirror'), X(u0), X(u1), Z(y1), Z(y0)
    f = wood(frame, rough=.4) if frame else _chr()
    for a, b, c, e in ((x0 - .06, x0, z0 - .06, z1 + .06), (x1, x1 + .06, z0 - .06, z1 + .06), (x0, x1, z0 - .06, z0), (x0, x1, z1, z1 + .06)):
        g.box(a, b, -.07, 0, c, e, f)
    _pic(_reflection(int((x1 - x0) * 150), int((z1 - z0) * 150), seed, words), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=-.04, rough=.08, glow=.10)
    if crack:
        c = (x1 - .30, z1 - .32)
        for a, L in ((.3, .20), (1.5, .30), (2.7, .26), (3.9, .48), (4.9, .30), (5.6, .24)):
            p = [(c[0] + L * f_ * math.cos(a + .25 * math.sin(f_ * 7 + a)), -.046, c[1] + L * f_ * math.sin(a + .25 * math.sin(f_ * 7 + a))) for f_ in (0, .35, .7, 1)]
            p = [(min(max(q[0], x0), x1), q[1], min(max(q[2], z0), z1)) for q in p]
            g.tube(p, .004, flat('#2a2a34'), 4)
        for a, e in ((.5, .16), (-.7, .14)):
            g.poly([(c[0] + s * e * math.cos(a) - t * .025 * math.sin(a), -.051, c[1] - .06 + s * e * math.sin(a) + t * .025 * math.cos(a)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], flat('#d8b870', .7))
    g.build()


def medicine_balls(K, u, y=None, n=5, ropes=True):
    """rack with leather medicine balls, dumbbells on the floor, skipping ropes on hooks above it; about 34 u wide"""
    g, x, dp, r = G('medicine balls'), X(u), .40, R()
    d, wd = _front(y, dp), wood('#a87848', .55, .5, .5)
    w = .58
    for s in (-1, 1):
        g.box(x + s * w - .03, x + s * w + .03, d, d + dp, 0, .92, wd)
    for z in (.30, .72):
        for b in (d + .04, d + dp - .08):
            g.box(x - w, x + w, b, b + .05, z - .04, z, wd)
    cols = ['#8a4a2c', '#6a3626', '#a8683a', '#7a5a3a', '#94402c']
    spots = [(-.36, .72, .165), (.02, .72, .19), (.38, .72, .155), (-.28, .30, .15), (.16, .30, .175)][:n]
    for k, (a, z, q) in enumerate(spots):
        c, cz, cy = flat(cols[k % 5], .6), z + q - .02, d + dp / 2
        g.ball(x + a, cy, cz, q, c, 20)
        for t in (.25 + k, 1.3 + k, 2.35 + k):
            pts = [(x + a + q * 1.015 * math.cos(t) * math.sin(p), cy + q * 1.015 * math.sin(t) * math.sin(p), cz + q * 1.015 * math.cos(p)) for p in (i * math.pi / 10 for i in range(11))]
            g.tube(pts, .005, flat('#e0c8a0'), 4, False)
        _word(str((8, 12, 6, 10, 15)[k % 5]), x + a, cz, .09, '#f0e0c0', cy - q * 1.02, ALFA)
    for a, q in ((-.40, .055), (.0, .07), (.40, .05)):
        for s in (-1, 1):
            g.ball(x + a + s * .10, d - .10, q, q, iron(), 10)
        g.tube([(x + a - .1, d - .10, q), (x + a + .1, d - .10, q)], .016, ss(), 6)
    if ropes:
        for k, c in enumerate(('#c8302e', '#e8b428', '#28508a')):
            a, z = x - .34 + k * .34, 1.95 + .04 * (k % 2)
            g.lathe([(.016, 0), (.016, -.06), (0, -.062)], a, 0, z, _bra(), 8, 'y')
            L = r.uniform(.40, .55)
            for e in range(2):
                g.tube([(a, -.04, z + .02), (a - .06 - .015 * e, -.04, z - L * .5), (a - .02, -.04, z - L), (a + .05 + .015 * e, -.04, z - L * .55), (a + .01, -.04, z + .02)], .009, flat('#e8dcc0', .9), 5)
            for s in (-1, 1):
                g.tube([(a + s * .05, -.045, z - .10), (a + s * .055, -.045, z - .28)], .017, flat(c, .4), 7)
    g.build()


def glove_line(K, u0, u1, y, n=None, name='gloves'):
    """boxing gloves drying on a cord in pairs, one blue one among the red; they swing a little"""
    x0, x1, z, r = X(u0), X(u1), Z(y), R()
    g = G('glove cord noink')
    g.wire((x0, -.12, z), (x1, -.12, z), .10, .008, flat('#e8dcc0'))
    for x in (x0, x1):
        g.lathe([(.016, .12), (.016, 0), (0, -.01)], x, -.12, z, iron(), 7, 'y')
    g.build()
    n = n or max(2, int((x1 - x0) / .42))
    with grab() as o:
        q = G('gloves')
        for k in range(n):
            t = (k + .5) / n
            x, zz = x0 + (x1 - x0) * t, z - .4 * t * (1 - t)
            c = flat('#2a5ab0' if k == n // 2 else r.choice(['#b82a28', '#a02424', '#c83a30']), .35, .5)
            for s in (-1, 1):
                a, zb = x + s * .075, zz - .15 - (.05 if s > 0 else 0)
                q.tube([(x, -.12, zz), (a, -.12, zb + .02)], .006, flat('#e8dcc0'), 4)
                q.tube([(a, -.12, zb + .02), (a, -.12, zb - .07)], .040, flat('#efe8da', .7), 10)
                q.ball(a, -.13, zb - .17, .072, c, 13, rz=.115, ry=.075)
                q.ball(a - s * .052, -.15, zb - .13, .034, c, 9, rz=.058)
        q.build()
    if name:
        K.sprite(name, 'sway', U((x0 + x1) / 2), SY(z, -.12), o, amp=.9, speed=.35)


@_art
def _chalk_art(rows, w, h, bg='#2c3a36', fg='#f0ece0', accent='#f2c84a', seed=0):
    """blackboard: the first row is the heading; a row 'A > B' sets two columns, '-' draws a line"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), bg)
    sm = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sm)
    for _ in range(26):
        x, y = r.uniform(-20, w), r.uniform(0, h)
        d.ellipse((x, y, x + r.uniform(40, w * .6), y + r.uniform(8, 30)), fill=(230, 236, 228, r.randint(6, 16)))
    im.alpha_composite(sm.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    n = len(rows)
    H = (h - 16) / (n + .45)
    y = 8
    for k, t in enumerate(rows):
        q = H * (1.45 if k == 0 else 1.)
        if t == '-':
            d.line((w * .08, y + q / 2, w * .92, y + q / 2 + 2), fill=accent, width=3)
        elif '>' in t:
            a, b = [s.strip() for s in t.split('>')]
            f = fit(d, a + '   ' + b, MARKER, w * .90, q * .92)
            d.text((w * .06, y), a, font=f, fill=fg)
            d.text((w * .94 - d.textlength(b, font=f), y), b, font=f, fill=accent)
        else:
            f = fit(d, t, MARKER, w * .90, q * .88)
            d.text(((w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=accent if k == 0 else fg)
        y += q
    a = np_noise(im.size, seed)
    hole = Image.new('RGBA', im.size, bg)
    return Image.composite(hole, im, a)


def np_noise(size, seed):
    """fine chalk grain as a mask"""
    r = random.Random(seed + 5)
    s = Image.new('L', (size[0] // 2, size[1] // 2))
    s.putdata([90 if r.random() < .16 else 0 for _ in range(s.width * s.height)])
    return s.resize(size, Image.BILINEAR)


def chalkboard(K, u0, u1, y0, y1, rows=('THIS WEEK', 'MON > BOXING', 'WED > DANCE', 'FRI > SOUP'), bg='#2c3a36', accent='#f2c84a', frame='#a87848', seed=0):
    """blackboard in a wooden frame with a tray for chalk: rows = (heading, 'LEFT > RIGHT', 'one line', '-', ...). A letter can be read from about 4 u height"""
    g, x0, x1, z0, z1 = G('blackboard'), X(u0), X(u1), Z(y1), Z(y0)
    wd = wood(frame, .55, .5, .5)
    for a, b, c, e in ((x0 - .05, x0 + .01, z0 - .05, z1 + .05), (x1 - .01, x1 + .05, z0 - .05, z1 + .05), (x0, x1, z0 - .05, z0 + .01), (x0, x1, z1 - .01, z1 + .05)):
        g.box(a, b, -.045, 0, c, e, wd)
    g.box(x0 + .05, x1 - .05, -.11, -.045, z0 - .05, z0 - .03, wd)
    for k, c in enumerate(('#f4f0e8', '#f2c84a', '#f4f0e8')):
        g.box(x0 + .12 + k * .09, x0 + .18 + k * .09, -.09, -.07, z0 - .03, z0 - .012, flat(c))
    g.box(x1 - .30, x1 - .16, -.10, -.06, z0 - .03, z0 + .02, flat('#5a4a44'))
    g.build()
    _pic(_chalk_art(tuple(rows), int((x1 - x0) * 230), int((z1 - z0) * 230), bg, accent=accent, seed=seed), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=-.03, rough=.9)


@_art
def _banner_art(t, w, h, bg, fg, sub, seed=0):
    """painted bed sheet that hangs through"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h + 30), (0, 0, 0, 0))
    L = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(L)
    f = fit(d, t, MARKER, w * .90, h * (.78 if not sub else .60))
    bb = d.textbbox((0, 0), t, font=f)
    x, y = (w - bb[2] - bb[0]) / 2, h * (.5 if not sub else .40) - (bb[1] + bb[3]) / 2
    for k, c in enumerate(t):
        d.text((x + d.textlength(t[:k], font=f), y + r.uniform(-2.5, 2.5)), c, font=f, fill=fg)
    if sub:
        line(d, sub, MARKER, h * .22, h * .72, fg, w)
    for k in range(9):                                                 # folds
        a = w * (k + r.uniform(.2, .8)) / 9
        d.line((a, 0, a + r.uniform(-14, 14), h), fill=core.hexmix(bg, '#6a5a58', .28), width=2)
    for c in range(0, w, 2):
        q = int(26 * 4 * (c / w) * (1 - c / w) * 1.)
        im.paste(L.crop((c, 0, c + 2, h)), (c, q))
    d = ImageDraw.Draw(im)
    for a, q in ((12, 10), (w - 12, 10)):
        d.ellipse((a - 6, q - 6 + 2, a + 6, q + 6 + 2), fill='#b8942c', outline=INK)
    return im


def banner(K, u0, u1, y, words='NOBODY FIGHTS ALONE', sub='', h=.55, bg='#efe6d0', fg='#c8302e', name=None):
    """hand-painted cloth banner on cords, y = its middle; h = height in metres (letters are about half of it); name = lets it breathe"""
    x0, x1, z = X(u0), X(u1), Z(y)
    w = x1 - x0
    g = G('banner cords noink')
    for s, x in ((-1, x0), (1, x1)):
        g.tube([(x + s * -.02, -.05, z + h * .42), (x + s * .22, -.01, z + h * .42 + .22)], .008, flat('#d8c8a0'), 4)
        g.lathe([(.016, 0), (.016, -.03), (0, -.03)], x + s * .22, 0, z + h * .42 + .22, iron(), 7, 'y')
    g.build()
    q = 150
    with grab() as o:
        _pic(_banner_art(words, int(w * q), int(h * q), bg, fg, sub), (x0 + x1) / 2, z, w, h * (h * q + 30) / (h * q), y=-.05, rough=.95)
    if name:
        K.sprite(name, 'sway', (u0 + u1) / 2, SY(z + h / 2, -.05), o, amp=.35, speed=.3)


# ================================================================================================= RECORD SHOP AND RADIO
LPS = 8


@_art
def _lp(i, s=128):
    """record sleeves of bands from Bellwether"""
    im = Image.new('RGBA', (128, 128), ('#1c2a58', '#6a2a6a', '#3aa8a0', '#e87a30', '#a8c8d8', '#f0c83a', '#1c1824', '#c8302e')[i])
    d = ImageDraw.Draw(im)
    if i == 0:                                                         # THE NIGHT TRAMS
        d.polygon([(40, 128), (58, 60), (70, 60), (88, 128)], fill='#3a4a80')
        d.rounded_rectangle((34, 34, 94, 100), 8, fill='#2f8a80', outline=INK, width=3)
        d.rectangle((42, 42, 86, 66), fill='#ffe8a0')
        for x in (46, 74):
            d.ellipse((x, 76, x + 13, 89), fill='#fff8d0')
        line(d, 'TRAMS', BUNGEE, 30, 98, '#ffd040', 128)
    elif i == 1:                                                       # VELVET FARE
        d.rounded_rectangle((18, 40, 110, 88), 6, fill='#f0c8d8')
        d.line((84, 42, 84, 86), fill='#6a2a6a', width=3)
        d.pieslice((32, 46, 76, 82), 0, 180, fill=RED)
        d.pieslice((32, 52, 54, 74), 180, 360, fill=RED)
        d.pieslice((54, 52, 76, 74), 180, 360, fill=RED)
        line(d, 'VELVET', LOBSTER, 38, 0, '#ffd8e8', 128)
        line(d, 'FARE', LOBSTER, 34, 88, '#ffd8e8', 128)
    elif i == 2:                                                       # MISS OPAL
        d.ellipse((14, 8, 114, 108), fill='#f8e0b0')
        d.ellipse((30, 18, 98, 86), fill='#2a1a24')
        d.ellipse((46, 38, 82, 84), fill='#b06a44')
        d.pieslice((26, 78, 102, 160), 180, 360, fill='#e84a7a')
        for x in (42, 80):
            d.ellipse((x, 62, x + 7, 76), fill='#ffd040')
        line(d, 'OPAL', ALFA, 36, 88, '#fff8ea', 128)
    elif i == 3:                                                       # STATIC SPARROWS
        for y in (44, 66):
            d.line((0, y, 128, y + 6), fill=INK, width=3)
        for x, y in ((16, 34), (44, 35), (86, 38), (30, 56), (72, 59), (100, 61)):
            d.ellipse((x, y, x + 20, y + 13), fill=INK)
            d.ellipse((x + 13, y - 7, x + 24, y + 4), fill=INK)
        line(d, 'STATIC', BEBAS, 46, 80, '#fff4d8', 128)
    elif i == 4:                                                       # COLD SPOONS
        d.ellipse((44, 12, 84, 62), fill='#f4f8fa', outline='#28508a', width=4)
        d.rectangle((60, 60, 68, 112), fill='#f4f8fa', outline='#28508a', width=3)
        line(d, 'COLD SPOONS', BEBAS, 32, 92, '#28406a', 128)
    elif i == 5:                                                       # OKAY TUESDAY
        d.ellipse((28, 14, 100, 86), fill='#fff4d8', outline=INK, width=4)
        for x in (48, 74):
            d.ellipse((x, 36, x + 8, 50), fill=INK)
        d.line((46, 66, 84, 62), fill=INK, width=5)
        line(d, 'OKAY', BOWLBY, 34, 86, INK, 128)
    elif i == 6:                                                       # RADIO WIDOW
        d.polygon([(48, 116), (64, 26), (80, 116)], outline=RED, width=4)
        for y in (50, 70, 90):
            d.line((64 - (y - 26) * .18, y, 64 + (y - 26) * .18, y), fill=RED, width=3)
        for q in (14, 26, 38):
            d.arc((64 - q, 26 - q, 64 + q, 26 + q), 200, 340, fill='#ffd0a0', width=3)
        line(d, 'WIDOW', PLAY, 38, 84, '#ffe8d0', 128)
    else:                                                              # BIG AGNES BAND
        d.ellipse((60, 26, 112, 78), fill='#ffd040', outline=INK, width=3)
        d.polygon([(10, 44), (68, 40), (68, 64), (10, 52)], fill='#ffd040', outline=INK)
        d.line((18, 48, 18, 84, 60, 84), fill='#ffd040', width=6)
        line(d, 'AGNES', BUNGEE, 36, 84, '#fff4d8', 128)
    d.rectangle((0, 0, 127, 127), outline=INK, width=3)
    return im if s == 128 else im.resize((s, s), Image.LANCZOS)


BOWLBY, PLAY = 'BowlbyOne-Regular.ttf', 'AbrilFatface-Regular.ttf'


def _sleeve(i):
    return _lp(i // 5 % LPS) if i % 5 == 0 else art2d.sleeve(i * 7 % 61)


def sleeve_wall(K, u0, u1, y0, y1, pick=True, sold=True, size=.31):
    """record sleeves standing face out on narrow ledges, 11 u apart; one gap with a note, one STAFF PICK card. Size it freely (rows are .42 m = 11 u high)"""
    g, x0, x1, z0, z1, r = G('sleeve ledges'), X(u0), X(u1), Z(y1), Z(y0), R()
    wd = wood('#b88450', rough=.45)
    rows, n = max(1, round((z1 - z0) / .41)), max(1, int((x1 - x0) / (size + .075)))
    H, W, k = (z1 - z0) / rows, (x1 - x0) / n, r.randrange(40)
    hole, best = r.randrange(n), r.randrange(n)
    for j in range(rows):
        z = z1 - H * (j + 1) + .03
        g.box(x0, x1, -.075, 0, z - .03, z, wd)
        g.box(x0, x1, -.080, -.068, z - .03, z + .025, wd)
        for i in range(n):
            x = x0 + W * (i + .5)
            if sold and j == rows // 2 and i == hole:
                _pic(_note('SOLD|(FINALLY)', '#f4efe4', RED, MARKER, 130, 90), x, z + .13, .22, .15, y=-.05, rot=.05)
                k += 1
                continue
            o = _pic(_sleeve(k), 0, 0, size, size, y=0, rough=.25)
            o.location = (x + r.uniform(-.012, .012), -.038, z + size / 2 + .002)
            o.rotation_euler = (-.09, 0, r.uniform(-.03, .03))
            if pick and j == 0 and i == best:
                _pic(_note('STAFF|PICK', '#ffd040', INK, MARKER, 110, 90), x + size * .36, z + size * .92, .16, .13, y=-.085, rot=-.12)
            k += r.choice((1, 1, 2, 3))
    g.build()


def record_bins(K, u0, u1, y=None, tags=('JAZZ', 'SOUL', 'FUNK', 'NEW IN', 'SAD SONGS', 'B SIDES', 'TRAMS'), body='#a8703c', crates=True, h=.80):
    """browser bins along the wall, one tag and about eleven leaning records per bin (bins 13 u wide), crates of cheap ones below"""
    g, x0, x1, r, dp = G('record bins'), X(u0), X(u1), R(), .50
    d, wd, wd2 = _front(y, dp), wood(body, rough=.45), wood(shade(body, -.3), rough=.5)
    n = max(1, round((x1 - x0) / .47))
    W = (x1 - x0) / n
    g.box(x0 + .02, x1 - .02, d + .06, d + dp, h - .26, h - .24, wd2)
    g.box(x0, x1, d, d + .025, h - .26, h + .02, wd)
    g.box(x0, x1, d + dp - .025, d + dp, h - .26, h + .16, wd)
    k = r.randrange(50)
    for i in range(n + 1):
        a = x0 + W * i
        g.prism([(d + .025, h - .26), (d + dp - .02, h - .26), (d + dp - .02, h + .16), (d + .025, h + .02)], max(x0, a - .012), min(x1, a + .012), wd)
    for i in range(n + 1 if n > 2 else 2):
        a = x0 + .03 + (x1 - x0 - .10) * i / (n if n > 2 else 1)
        if i % 2 == 0 or i == n:
            for b in (d + .04, d + dp - .09):
                g.box(a, a + .05, b, b + .05, 0, h - .26, wd2)
    cols = ['#e84a5a', '#3a9ac8', '#f0c040', '#2a2438', '#e8e0d0', '#e07a30', '#5ab08a', '#b04a9a']
    for i in range(n):
        a, b = x0 + W * i + .035, x0 + W * (i + 1) - .035
        t = tags[i % len(tags)]
        _plaque(g, t, (a + b) / 2, h - .13, W - .08, .17, d, ('#f4efe4', '#ffd040', '#f4efe4', '#e84a5a')[i % 4], INK if i % 4 != 3 else '#fff8ea', BEBAS, .80)
        m = r.randint(8, 12)
        for j in range(m):                                             # leaning back, the first one shows its face
            yy, zz = d + .045 + j * (dp - .13) / m, h - .235
            e = r.uniform(-.012, .012)
            lean = .10
            q = min(.31, b - a)
            ax = (a + b) / 2 + e
            if j == 0:
                o = _pic(_sleeve(k), 0, 0, q, q, y=0, rough=.25)
                o.location, o.rotation_euler = (ax, yy + lean * .5, zz + q / 2), (-lean / q * 1.0, 0, 0)
            else:
                g.poly([(ax - q / 2, yy, zz), (ax + q / 2, yy, zz), (ax + q / 2, yy + lean, zz + q + r.uniform(-.004, .004)), (ax - q / 2, yy + lean, zz + q)], flat(r.choice(cols), .4))
            k += 3
        for j in range(2):                                             # divider cards
            yy = d + .16 + j * .15 + r.uniform(-.02, .02)
            c = flat(('#f4efe4', '#ffd040', '#a8d8c8')[(i + j) % 3])
            ax = a + .06 + r.uniform(0, .10) + j * .12
            g.poly([(ax, yy + .06, h + .02), (ax + .11, yy + .06, h + .02), (ax + .11, yy + .105, h + .14), (ax, yy + .105, h + .14)], c)
    if crates:
        x = x0 + .10
        while x < x1 - .40:
            c = r.choice(['#c8302e', '#28508a', '#e8b428', '#6a5a4a'])
            m = paint(c, .5, .2, .4)
            w = .36
            for z in (.02, .12, .22):
                g.box(x, x + w, d + .10, d + .115, z, z + .07, m)
            for s in (x, x + w - .02):
                g.box(s, s + .02, d + .10, d + .42, 0, .29, m)
            for j in range(12):
                g.box(x + .025 + j * .026, x + .025 + j * .026 + .02, d + .14, d + .42, .02, .33, flat(r.choice(cols), .5))
            x += w + r.uniform(.05, .22)
        _pic(_price('3 FOR', '5.00', w=110, h=80), x0 + .30, .26, .26, .19, y=d + .08, rot=.05)
    g.build()


def cassette_rack(K, u0, u1, y0, y1, sign='TAPES'):
    """wall rack full of music cassettes, spines out"""
    g, x0, x1, z0, z1, r = G('cassettes'), X(u0), X(u1), Z(y1), Z(y0), R()
    m = flat('#2a2430', .4)
    g.box(x0, x1, -.10, 0, z0, z1, m)
    n = max(2, int((z1 - z0) / .155))
    H = (z1 - z0) / n
    for j in range(n):
        z = z0 + H * j
        g.box(x0, x1, -.13, -.09, z, z + .018, flat('#4a4250', .4))
        x = x0 + .03
        while x < x1 - .04:
            c = r.choice(['#e84a5a', '#3a9ac8', '#f0c040', '#efe8da', '#e07a30', '#5ab08a', '#b04a9a', '#efe8da'])
            for _ in range(r.choice((1, 2, 2, 3, 4))):                 # the same band stands together
                if x < x1 - .06 and r.random() > .08:
                    g.box(x, x + .046, -.125, -.08, z + .02, z + H - .014, flat(c, .3))
                x += .052
    for a in (x0 - .015, x1):
        g.box(a, a + .015, -.14, 0, z0, z1 + .02, m)
    _plaque(g, sign, (x0 + x1) / 2, z1 + .13, min(.80, x1 - x0), .24, -.02, '#e84a5a', '#fff8ea', BUNGEE, .66)
    g.build()


def _phones(g, x, y, z, c='#e8b428'):
    """headphones hanging from a hook at (x, y, z)"""
    g.tube([(x, y + .06, z), (x, y - .03, z), (x, y - .035, z + .02)], .009, _bra(), 5)
    pts = [(x + .085 * math.cos(a), y - .02, z - .075 + .085 * math.sin(a)) for a in (i * math.pi / 10 for i in range(11))]
    g.tube([(x + .085, y - .02, z - .15)] + pts + [(x - .085, y - .02, z - .15)], .012, flat('#2a2830', .4), 7)
    for s in (-1, 1):
        g.lathe([(0, -.025), (.045, -.022), (.052, 0), (.045, .02), (0, .02)], x + s * .085, y - .02, z - .17, flat(c, .4), 14, 'x')
    g.wire((x + .085, y - .02, z - .21), (x + .03, y + .03, z - .62), .06, .006, _dark(), 7)


def _deck(g, x, y, z, w=.44, dp=.36, c='#3a3a44', label='#e84a5a'):
    """record player; returns the part that turns, built at the middle of the record"""
    g.box(x - w / 2, x + w / 2, y, y + dp, z + .02, z + .09, flat(c, .35))
    for a in (-.4, .4):
        for b in (.05, dp - .05):
            g.lathe([(.025, 0), (.02, .02)], x + a * w, y + b, z, _dark(), 8)
    cx, cy = x - w * .10, y + dp / 2
    g.lathe([(.155, .09), (.155, .105), (0, .105)], cx, cy, z, ss(), 26)
    g.lathe([(.150, .106), (.150, .110), (0, .111)], cx, cy, z, flat('#16141c', .18, .7), 30)
    for q in (.075, .10, .125):
        g.lathe([(q, .1125), (q + .004, .1125)], cx, cy, z, flat('#3a3844', .3), 26)
    g.lathe([(.028, .09), (.028, .12), (0, .12)], x + w * .38, y + dp * .80, z, ss(), 12)
    g.tube([(x + w * .38, y + dp * .80, z + .125), (x + w * .36, y + dp * .40, z + .125), (cx + .09, cy - .05, z + .118)], .008, ss('#e4e8ec'), 6)
    g.box(cx + .07, cx + .105, cy - .08, cy - .04, z + .113, z + .128, flat('#f4efe4'))
    with grab() as o:
        s = G('record label')
        s.lathe([(.052, 0), (0, .001)], 0, 0, 0, flat(label, .5), 16)
        s.poly([(.012, -.018, .003), (.046, -.012, .003), (.046, .012, .003), (.012, .018, .003)], flat('#fff8ea', .6))
        s.poly([(-.14, -.012, .001), (-.062, -.006, .001), (-.062, .006, .001), (-.14, .012, .001)], flat('#6a6878', .3))
        s.lathe([(.006, 0), (.006, .02), (0, .02)], 0, 0, 0, ss(), 6)
        s.build([(cx, cy, z + .114)])
    return o


def turntables(K, u, z=.92, y=None, labels=('#e84a5a', '#f0c040'), name='decks'):
    """two record players with a mixer between them on a counter z metres high; the records turn. 46 u wide"""
    g, x, dp = G('turntables'), X(u), .38
    d = _front(y, dp) if y is not None else -dp - .06
    o = _deck(g, x - .50, d, z, .50, dp, '#2f2d38', labels[0]) + _deck(g, x + .50, d, z, .50, dp, '#2f2d38', labels[1])
    g.box(x - .22, x + .22, d + .02, d + dp, z, z + .10, flat('#4a4854', .4))
    for k in range(5):
        a = x - .16 + k * .08
        g.box(a - .006, a + .006, d + .06, d + .20, z + .10, z + .103, _dark())
        q = d + .08 + .025 * ((k * 3) % 5)
        g.box(a - .018, a + .018, q, q + .03, z + .10, z + .122, flat(('#f4efe4', '#f4efe4', '#e84a5a', '#f4efe4', '#f0c040')[k], .4))
        g.lathe([(.014, .10), (.012, .125), (0, .125)], a, d + .27, z, flat('#c8ccd2', .3), 8)
    for k in range(6):
        g.box(x - .14 + k * .05, x - .11 + k * .05, d + .32, d + .34, z + .10, z + .112, emit(('#50e070', '#50e070', '#50e070', '#f0d040', '#f0d040', '#ff4030')[k], 4, 2.6))
    g.build()
    if name:
        def go(i):
            for k, q in enumerate(o):
                q.rotation_euler = (0, 0, -(i + k * .4) * 2 * math.pi / 8)
        K.anim(name, geo.bounds(o, 2.), 8, 5, go)


def _reel(r, c='#c8ccd2', tape=.8):
    """tape reel facing the viewer, around the origin"""
    g = G('tape reel')
    g.lathe([(r * .32, 0), (r * tape, 0), (r * tape, -.012), (r * .32, -.012)], 0, 0, 0, flat('#5a3420', .25, .6), 26, 'y')
    m = flat(c, .3, .5)
    g.ring(0, 0, 0, r * .93, r, -.024, -.014, m, 26)
    g.lathe([(0, -.026), (r * .30, -.026), (r * .30, -.012)], 0, 0, 0, m, 16, 'y')
    for k in range(3):
        a = k * 2 * math.pi / 3 + .3
        c_, s_ = math.cos(a), math.sin(a)
        w = r * .17
        g.poly([(c_ * r * .25 + s_ * w * .7, -.025, s_ * r * .25 - c_ * w * .7), (c_ * r * .95 + s_ * w, -.025, s_ * r * .95 - c_ * w), (c_ * r * .95 - s_ * w, -.025, s_ * r * .95 + c_ * w), (c_ * r * .25 - s_ * w * .7, -.025, s_ * r * .25 + c_ * w * .7)], m)
    g.lathe([(0, -.036), (r * .10, -.036), (r * .10, -.026)], 0, 0, 0, _dark(), 8, 'y')
    return g


def reel_machine(K, u, y=None, z=0., w=.92, body='#4a6a6e', label='ORBIT', power=6, name='reels'):
    """studio tape machine with two big reels that turn and two needles that twitch; z=0 stands on the floor (1.5 m high), z>0 only its head on a desk. 26 u wide"""
    g, x, dp = G('reel machine'), X(u), .46
    d = _front(y, dp) if y is not None else -dp - .03
    m, dk, st = paint(body, .4, .25, .4), flat('#24222c', .4), ss()
    if not z:
        g.box(x - w / 2, x + w / 2, d + .04, d + dp, .06, .82, m)
        for k in range(3):
            g.box(x - w * .40, x + w * .40, d + .03, d + .04, .14 + k * .20, .30 + k * .20, dk)
            for q in range(4):
                g.lathe([(.025, 0), (.022, -.025), (0, -.027)], x - w * .30 + q * w * .2, d + .03, .22 + k * .20, st if (q + k) % 3 else flat('#e84a5a', .3), 10, 'y')
        for s in (-1, 1):
            g.lathe([(.05, 0), (.05, .06)], x + s * w * .4, d + .12, 0, dk, 10)
    b = z or .82
    g.box(x - w / 2 - .02, x + w / 2 + .02, d, d + dp, b, b + .05, st)
    g.box(x - w / 2, x + w / 2, d + .06, d + dp, b + .05, b + .74, m)
    g.box(x - w * .47, x + w * .47, d + .045, d + .06, b + .20, b + .72, metal('#b4b8bc', .35, 0., .3, .5))
    rr, zc, yy = w * .225, b + .50, d + .045
    g.box(x - w * .47, x + w * .47, d + .035, d + .06, b + .06, b + .185, dk)
    for s in (-1, 1):                                                  # meters
        a = x + s * w * .30
        g.box(a - .10, a + .10, d + .025, d + .035, b + .075, b + .17, emit('#ffe0a0', 2.4, 1.9))
        g.box(a + .05, a + .095, d + .022, d + .025, b + .14, b + .15, flat('#e03030'))
    for k in range(5):
        g.box(x - .085 + k * .036, x - .057 + k * .036, d + .02, d + .035, b + .09, b + .13, flat(('#f4efe4', '#f4efe4', '#50c070', '#f4efe4', '#e84a5a')[k], .4))
    _word(label, x, b + .235, .055, INK, d + .044, BUNGEE)
    g.box(x - .07, x + .07, d + .02, d + .045, b + .27, b + .33, dk)     # heads, tape path
    g.tube([(x - w * .25 - rr * .7, yy - .012, zc - rr * .5), (x - w * .16, yy - .012, b + .30), (x + w * .16, yy - .012, b + .30), (x + w * .25 + rr * .7, yy - .012, zc - rr * .5)], .005, flat('#5a3420', .3), 4)
    for s in (-1, 1):
        g.lathe([(.02, 0), (.02, -.03), (0, -.03)], x + s * w * .16, yy, b + .30, st, 10, 'y')
    g.build()
    A = _reel(rr, '#d8dce2', .84).build([(x - w * .25, yy - .004, zc + .02)])[0]
    B = _reel(rr, '#e8b428', .52).build([(x + w * .25, yy - .004, zc + .02)])[0]
    ne = []
    for s in (-1, 1):
        q = G('needle noink')
        q.poly([(-.004, 0, 0), (.004, 0, 0), (.003, 0, .075), (-.003, 0, .075)], flat('#2a1c24'))
        ne += q.build([(x + s * w * .30, d + .021, b + .08)])
    if power:
        light('AREA', (x, d - .35, b + .7), power, '#ffe8c0', w, (math.radians(55), 0, 0), .2)
    if name:
        def go(i):
            A.rotation_euler, B.rotation_euler = (0, i * 2 * math.pi / 18, 0), (0, i * 2 * math.pi / 18 + .5, 0)
            for k, q in enumerate(ne):
                q.rotation_euler = (0, (-.7, -.2, .35, -.05, .5, .1)[(i + k * 2) % 6], 0)
        K.anim(name, geo.bounds([A, B] + ne, 1.5), 6, 9, go)


def _tube_lamp(g, x, y, z, h=.22, r=.05, c='#ff9040', cam=3.4):
    """radio valve"""
    g.lathe([(r * .8, 0), (r * .8, h * .16), (0, h * .16)], x, y, z, _dark(), 12)
    g.lathe([(r * .7, h * .16), (r, h * .34), (r, h * .74), (r * .5, h * .92), (0, h)], x, y, z, glass('#ffe8d0', .25, .03, 0.), 14)
    g.box(x - r * .35, x + r * .35, y - .008, y + .008, z + h * .24, z + h * .70, emit(c, 14, cam))
    g.lathe([(r * .5, h * .72), (r * .5, h * .75), (0, h * .75)], x, y, z, ss(), 10)


def transmitter(K, u, y=None, w=1.30, h=1.95, title='1620 AM', note='DO NOT LEAN.|IT LEANS BACK.', c='#7a8a78', power=26, name='tubes'):
    """the radio station's transmitter: grey cabinet with meters, big dial and a window full of glowing tubes that breathe. 37 u wide, 52 high"""
    g, x, dp = G('transmitter'), X(u), .60
    d, m, dk, st = _front(y, dp), paint(c, .4, .3, .5, under='#5a5a52'), flat('#221f28', .5), ss()
    x0, x1 = x - w / 2, x + w / 2
    wx0, wx1, wz0, wz1 = x0 + .10, x1 - .10, .86, 1.36
    g.holes(x0, x1, .06, h, [(wx0, wx1, wz0, wz1)], d, d + .03, m)
    g.box(x0, x1, d + dp - .03, d + dp, .06, h, dk)
    for a in (x0, x1 - .03):
        g.box(a, a + .03, d + .03, d + dp, .06, h, m)
    g.box(x0, x1, d + .03, d + dp, h - .03, h, m)
    g.box(x0 + .03, x1 - .03, d + .06, d + dp, 0, .06, dk)
    g.box(wx0, wx1, d + .03, d + dp - .03, wz0 - .04, wz0 - .01, st)
    g.box(wx0 - .03, wx1 + .03, d - .012, d, wz0 - .03, wz0, st)
    g.box(wx0 - .03, wx1 + .03, d - .012, d, wz1, wz1 + .03, st)
    with grab() as o:
        q = G('valves')
        n = 5
        for k in range(n):
            a = wx0 + .10 + (wx1 - wx0 - .20) * k / (n - 1)
            _tube_lamp(q, a, d + .24, wz0 - .01, (.34, .24, .40, .24, .34)[k], (.075, .055, .085, .055, .075)[k], '#ff8a34' if k % 2 == 0 else '#ff5a28')
        q.build()
        if power:
            light('AREA', (x, d + .32, wz0 + .1), power, '#ff8a3a', w * .7, (math.radians(-110), 0, 0), .2)
            light('AREA', (x, d - .06, wz0 + .25), power * .25, '#ff8a3a', w * .7, (math.radians(-90), 0, 0), .3)
    for k in range(int((wx1 - wx0) / .075)):                           # guard wires
        a = wx0 + .04 + k * .075
        g.tube([(a, d + .004, wz0), (a, d + .004, wz1)], .004, st, 4)
    for k in range(3):                                                 # meters
        a = x0 + .24 + k * (w - .48) / 2
        g.lathe([(.115, 0), (.115, -.03), (.10, -.03)], a, d, h - .20, dk, 20, 'y')
        g.lathe([(0, -.022), (.10, -.022)], a, d, h - .20, emit('#ffe4a8', 2.6, 1.9), 20, 'y')
        t = (.9, 1.9, 2.5)[k]
        g.tube([(a, d - .027, h - .24), (a + .085 * math.cos(t), d - .027, h - .24 + .085 * math.sin(t))], .005, flat('#c8302e'), 4)
    g.lathe([(.12, 0), (.12, -.03), (.05, -.05), (0, -.05)], x0 + .26, d, .56, dk, 22, 'y')    # tuning wheel
    for k in range(10):
        a = k * math.pi / 5
        g.tube([(x0 + .26 + .135 * math.cos(a), d - .003, .56 + .135 * math.sin(a)), (x0 + .26 + .155 * math.cos(a), d - .003, .56 + .155 * math.sin(a))], .005, flat('#f4efe4'), 4)
    g.box(x0 + .252, x0 + .268, d - .055, d - .05, .56, .66, flat('#f4efe4'))
    for k in range(4):
        a = x0 + .56 + k * .15
        g.lathe([(.03, 0), (.03, -.02), (.018, -.03), (0, -.03)], a, d, .66, emit(('#50e070', '#50e070', '#ffc040', '#ff4030')[k], 5, 3.), 12, 'y')
        g.lathe([(.035, 0), (.03, -.04), (0, -.042)], a, d, .50, dk, 12, 'y')
    for k in range(6):
        g.box(x0 + .16, x1 - .16, d - .008, d, .14 + k * .036, .155 + k * .036, dk)
    g.box(x - .40, x + .40, d - .014, d, wz1 + .045, wz1 + .235, dk)
    _word(title, x, wz1 + .14, .15, emit('#ffd878', 5, 2.4), d - .014, BUNGEE, w=.72)
    if note:
        _pic(_note(note, '#f4efe4', RED, MARKER, 190, 90), x1 - .33, .30, .52, .25, y=d - .014, rot=-.06)
    for s, col in ((-1, '#b8602c'), (1, '#b8602c')):                   # copper pipes to the aerial
        pts = [(x + s * .2, d + .3, h), (x + s * .2, d + .3, h + .15)]
        for k in range(13):
            pts.append((x + s * .2 + .06 * math.cos(k * 1.05), d + .3 + .06 * math.sin(k * 1.05), h + .18 + k * .022))
        g.tube(pts + [(x + s * .2, d + .3, h + .55), (x + s * .1, d + .5, h + 1.3)], .012, _cop(), 6)
    g.build()
    if name:
        K.flicker(name, (U(wx0) - 2, U(wx1) + 2, SY(wz1, d) - 2, SY(wz0, d) + 6), o, 'tv')
        K.glow(U(x), SY(1.1, d), 34, '#ff9040', .12, link=name)


REQUESTS = ('SOMETHING|SLOW', 'FOR N.', 'MORE|TRAMS!', 'HAPPY 60|MA', 'PLAY IT|LOUD', 'NOT THAT|ONE', 'SORRY,|LENA', '4 A.M.|SONG')


def request_wall(K, u0, u1, y0, y1, notes=REQUESTS, h=.23):
    """listeners' request notes pinned up in loose rows; each about 9 x 6 u"""
    x0, x1, z0, z1, r = X(u0), X(u1), Z(y1), Z(y0), R()
    w = h * 1.36
    n, rows = max(1, int((x1 - x0) / (w + .03))), max(1, int((z1 - z0) / (h + .03)))
    k = 0
    for j in range(rows):
        for i in range(n):
            if k >= len(notes):
                return
            _pic(_note(notes[k], PAPER[(k * 2 + j) % 5] if notes[k] != 'FOR N.' else '#f2e08a', BLU if k % 3 else INK, MARKER, 150, 110, RED if k % 2 else GRN),
                 x0 + (x1 - x0) * (i + .5) / n + r.uniform(-.02, .02), z1 - (z1 - z0) * (j + .5) / rows + r.uniform(-.02, .02), w, h, y=-.016 - .003 * (k % 3), rot=r.uniform(-.09, .09))
            k += 1


def listening_post(K, u, y=None, who=None, dress=1, sign='LISTEN', power=10, name='listener'):
    """record player on a tall stand with two pairs of headphones and a sign; who='townb' puts a customer there who nods along. 30 u wide"""
    g, x, dp = G('listening post'), X(u), .44
    d, wd = _front(y, dp), wood('#a8703c', rough=.4)
    g.box(x - .30, x + .30, d + .04, d + dp, .06, .92, wd)
    g.box(x - .27, x + .27, d + .025, d + .04, .12, .86, wood('#8a5428', rough=.4))
    g.box(x - .34, x + .34, d, d + dp, .92, .96, wd)
    o = _deck(g, x, d + .03, .96, .46, .36, '#8a4a3a', '#3a9ac8')
    g.box(x - .34, x + .34, d + dp - .03, d + dp, .96, 1.62, wd)
    for s, c in ((-1, '#e84a5a'), (1, '#f0c040')):
        if not (who and s < 0):
            _phones(g, x + s * .19, d + dp - .05, 1.50, c)
    g.box(x - .36, x + .36, d + dp - .07, d + dp, 1.62, 1.88, flat('#2a1c3a', .4))
    g.build()
    _word(sign, x, 1.75, .17, emit('#ffd878', 6, 2.6), d + dp - .07, BUNGEE, w=.62)
    if power:
        light('AREA', (x, d + .05, 1.62), power, '#ffe0a8', .5, (0, 0, 0), .2)
    if name:
        def go(i):
            for q in o:
                q.rotation_euler = (0, 0, -i * 2 * math.pi / 8)
        K.anim(name + '_deck', geo.bounds(o, 2.), 8, 5, go)
    if who:
        _worker(name, who, x - .62, d + .16, 0, ('phones',), 'idle', 6, 5, (0, 0), dress=dress)


def radio_booth(K, u0, u1, y=None, top=112, on_air=True, who=None, card_='KETTLE STREET|AFTER DARK|1620 AM', wall='#5a3a6a', trim='#e8b428', window=(.14, .70), fascia='ORBIT|RADIO 1620 AM', power=90, raid=False, name='onair'):
    """radio booth standing in the room, 110 to 150 u wide, from the floor up to line `top` (112 = 3.7 m; above 90 there is room for the lit `fascia`): window
    with mixing desk, microphone, turntable, tapes and foam wall behind it, a door, notes on the pane. on_air: the lamp over the window burns (True), is dark (False)
    or comes and goes ('live'). who = somebody of the game at the microphone. raid=True: window broken, tapes on the floor. Returns the pane (x0, x1, y0, y1)"""
    x0, x1, r, dp = X(u0), X(u1), R(), 1.60
    d = _front(y, dp)
    H = Z(top, d)
    w = x1 - x0
    m, tr, dk = paint(wall, .55, .25, .5), paint(trim, .35, .15, .3), flat('#1e1a26', .6)
    a, b = x0 + w * window[0], x0 + w * window[1]
    z0, z1 = 1.02, min(2.42, H - .95)
    dx0, dx1 = b + (x1 - b) * .16, x1 - (x1 - b) * .10
    g = G('radio booth')
    g.holes(x0, x1, 0, H, [(a, b, z0, z1), (dx0, dx1, 0, 2.12)], d, d + .10, m)
    g.box(x0, x0 + .08, d + .10, d + dp, 0, H, m)
    g.box(x1 - .08, x1, d + .10, d + dp, 0, H, m)
    g.box(x0 - .03, x1 + .03, d - .03, d + dp, H, H + .08, tr)
    g.box(x0, x1, d - .03, d, 0, .16, dk)
    for p, q, s, t in ((a - .07, b + .07, z0 - .07, z0), (a - .07, b + .07, z1, z1 + .07), (a - .07, a, z0, z1), (b, b + .07, z0, z1), (dx0 - .06, dx0, 0, 2.18), (dx1, dx1 + .06, 0, 2.18), (dx0, dx1, 2.12, 2.18)):
        g.box(p, q, d - .035, d + .10, s, t, tr)
    # inside: carpet, ceiling, foam wedges on the back wall
    iy0, iy1 = d + .10, d + dp - .06
    g.box(x0 + .08, x1 - .08, iy0, iy1, .0, .03, carpet('#4a2a3a'))
    g.box(x0 + .08, x1 - .08, iy0, iy1, z1 + .55, z1 + .6, flat('#6a5a6a'))
    g.box(x0 + .08, x1 - .08, iy1, iy1 + .05, 0, z1 + .55, flat('#4a3c5e', .95))
    f1, f2 = flat('#8a72ac', .95), flat('#67548a', .95)
    t = .30
    for i in range(int((b - a + 1.0) / t)):
        for j in range(5):
            p, q = a - .40 + i * t, z0 + .10 + j * t
            if p < x0 + .1 or p + t > dx0 + .1 or q + t > z1 + .5:
                continue
            for e in range(3):
                v = t / 3 * e
                if (i + j) % 2:
                    g.poly([(p, iy1 - .005, q + v), (p + t, iy1 - .005, q + v), (p + t, iy1 - .075, q + v + t / 6), (p, iy1 - .075, q + v + t / 6)], f2)
                    g.poly([(p, iy1 - .075, q + v + t / 6), (p + t, iy1 - .075, q + v + t / 6), (p + t, iy1 - .005, q + v + t / 3), (p, iy1 - .005, q + v + t / 3)], f1)
                else:
                    g.poly([(p + v, iy1 - .005, q), (p + v + t / 6, iy1 - .075, q), (p + v + t / 6, iy1 - .075, q + t), (p + v, iy1 - .005, q + t)], f1)
                    g.poly([(p + v + t / 6, iy1 - .075, q), (p + v + t / 3, iy1 - .005, q), (p + v + t / 3, iy1 - .005, q + t), (p + v + t / 6, iy1 - .075, q + t)], f2)
    # desk under the window: mixer with sliders, two decks, microphone on an arm, mug with pens, lamp
    dz = z0 - .10
    g.box(a - .3, b + .02, iy0 + .02, iy0 + .62, dz - .05, dz, wood('#7a4a2c', rough=.4))
    cx = (a + b) / 2
    g.prism([(iy0 + .06, dz), (iy0 + .50, dz), (iy0 + .50, dz + .16), (iy0 + .06, dz + .05)], cx - .42, cx + .42, flat('#3a3844', .4))
    for k in range(9):
        p = cx - .36 + k * .09
        e = .12 + .20 * ((k * 5) % 7) / 7
        zz = dz + .05 + .11 * e / .44
        g.box(p - .02, p + .02, iy0 + .06 + e, iy0 + .11 + e, zz + .005, zz + .035, flat(('#e84a5a', '#f4efe4', '#f0c040', '#3ac8c0')[k % 4], .4))
    for k in range(8):
        g.box(cx - .30 + k * .075, cx - .255 + k * .075, iy0 + .492, iy0 + .50, dz + .17, dz + .20, emit(('#50e070', '#50e070', '#50e070', '#50e070', '#f0d040', '#f0d040', '#ff4030', '#ff4030')[k], 5, 3))
    decks = _deck(g, a + .22, iy0 + .10, dz, .42, .36, '#2f2d38', '#e84a5a')
    mx = cx + .32
    g.tube([(b - .16, iy0 + .42, dz), (b - .16, iy0 + .42, dz + .50), (mx + .06, iy0 + .34, dz + .62)], .014, ss(), 6)
    g.ball(mx, iy0 + .32, dz + .56, .062, flat('#e84a5a', .95), 14, rz=.085)
    g.lathe([(.066, -.012), (.07, 0), (.066, .012)], mx, iy0 + .32, dz + .50, ss(), 14)
    _cup(g, b - .36, iy0 + .16, dz, '#7ab0a8', .045, .10)
    for k in range(3):
        g.tube([(b - .37 + k * .01, iy0 + .16, dz + .05), (b - .40 + k * .035, iy0 + .16, dz + .19)], .007, flat(('#e8b428', '#c8302e', '#28508a')[k]), 4)
    # back: rack of tape boxes, clock, chair with a cardigan
    sx = a - .1
    for j in range(3):
        g.box(sx, sx + .74, iy1 - .26, iy1 - .06, z0 + .28 + j * .30, z0 + .30 + j * .30, wood('#7a4a2c'))
        p = sx + .02
        while p < sx + .70 and not (raid and j > 0):
            q = r.uniform(.03, .05)
            g.box(p, p + q, iy1 - .24, iy1 - .08, z0 + .30 + j * .30, z0 + .50 + j * .30 + r.uniform(-.02, .02), flat(r.choice(['#efe8da', '#e84a5a', '#3a9ac8', '#f0c040', '#efe8da', '#5ab08a'])))
            p += q + .005
    g.lathe([(0, -.03), (.15, -.03), (.17, -.02), (.17, 0)], b - .32, iy1 - .08, z1 - .06, flat('#f4efe4', .4), 22, 'y')
    for t_, L in ((1.9, .07), (.4, .11)):
        g.tube([(b - .32, iy1 - .12, z1 - .06), (b - .32 + L * math.cos(t_), iy1 - .12, z1 - .06 + L * math.sin(t_))], .008, dk, 4)
    if not who:
        c = cx - .05
        g.box(c - .22, c + .22, iy0 + .92, iy0 + .97, dz - .15, dz + .52, flat('#3a3844', .7))
        g.sheet(lambda u, v: (c - .27 + .54 * u, iy0 + .90 - .03 * math.sin(u * 3.14), dz + .56 - .42 * v - .05 * abs(u - .5) * 2), 10, 3, cloth('#d8803a', '#e8b060', .05))
        for s in (-1, 1):
            g.tube([(c + s * .24, iy0 + .90, dz + .50), (c + s * .30, iy0 + .88, dz + .26), (c + s * .28, iy0 + .88, dz + .10)], .05, cloth('#d8803a'), 8)
    # the pane, a slip of paper on it, the door with a round window
    if raid:
        for p in ([(a, z0), (a + .42, z0), (a + .20, z0 + .18), (a + .16, z0 + .55), (a, z0 + .75)], [(b, z1), (b - .55, z1), (b - .30, z1 - .22), (b - .16, z1 - .62), (b, z1 - .70)], [(b, z0), (b, z0 + .28), (b - .18, z0 + .10), (b - .5, z0)]):
            g.poly([(q[0], d + .05, q[1]) for q in p], glass('#dcecec', .16, .03, .1))
        for k in range(16):
            p, e = r.uniform(a - .2, b + .1), r.uniform(.05, .55)
            v0 = len(g.v)
            g.box(p, p + r.uniform(.12, .20), d - e, d - e + .14, .002, r.uniform(.02, .05), flat(r.choice(['#efe8da', '#e84a5a', '#3a9ac8', '#f0c040', '#1c1a22'])))
            g.turn(r.uniform(-1.4, 1.4), p, d - e, v0)
    else:
        g.quad(a, b, z0, z1, d + .05, glass('#dcecec', .12, .03, .06))
        _pic(_note('FOR N.', '#f2e08a', BLU, MARKER, 130, 80, RED), a + .30, z0 + .17, .26, .16, y=d + .02, rot=.10, glow=.15)
        _pic(_note('KNOCK ON|THE BEAT', '#f4efe4', RED, MARKER, 150, 100), (dx0 + dx1) / 2, .98, (dx1 - dx0) * .84, (dx1 - dx0) * .56, y=d + .028, rot=-.05)
    dw = dx1 - dx0
    dc = (dx0 + dx1) / 2
    dm = paint(shade(wall, -.25), .4, .25, .4)
    g.box(dx0, dx1, d + .03, d + .08, 0, 2.12, dm)
    q = min(.17, dw * .30)
    g.lathe([(0, .0), (q, .0)], dc, d + .026, 1.58, emit('#ffc878', 2.2, 1.7) if not raid else dk, 22, 'y')
    g.ring(dc, 0, 1.58, q, q + .035, d + .005, d + .03, tr, 24)
    g.lathe([(.03, 0), (.03, -.05), (0, -.05)], dx0 + .08, d + .03, 1.02, _bra(), 10, 'y')
    g.build()
    # what hangs on the front
    if card_:
        cw = min(1.25, (b - a) * .62)
        _pic(_booth_card(card_), a + cw / 2 + .06, z0 - .47, cw, cw * .52, y=d - .012, rot=.01)
    lx, lz = (a + b) / 2, min(z1 + .34, H - .17)
    if fascia and H - z1 > 1.5:                                        # the station's sign on the upper wall
        fh = min(H - z1 - .85, 1.35)
        fz, fw = z1 + .62 + (H - z1 - .62) / 2, min(w * .84, fh * 2.9)
        fx, t = (x0 + x1) / 2, fascia.split('|')
        q = G('station sign')
        q.box(fx - fw / 2, fx + fw / 2, d - .10, d, fz - fh / 2, fz + fh / 2, flat('#1c2048', .5))
        for e, v in ((fz - fh / 2 - .04, fz - fh / 2), (fz + fh / 2, fz + fh / 2 + .04)):
            q.box(fx - fw / 2 - .04, fx + fw / 2 + .04, d - .12, d, e, v, tr)
        px, pr = fx - fw / 2 + fh * .48, fh * .25
        q.lathe([(0, -.05), (pr * .7, -.045), (pr, 0)], px, d - .10, fz, emit('#ff8a3a', 4, 2.1), 26, 'y')
        for e in range(24):
            A, B = [(px + pr * 1.7 * math.cos(v) * .94 - pr * .42 * math.sin(v) * .34, d - .10 - .06 * (1 if math.sin(v) < 0 else -.4), fz + pr * 1.7 * math.cos(v) * .34 + pr * .42 * math.sin(v) * .94) for v in (e * math.pi / 12, (e + 1) * math.pi / 12)]
            q.tube([A, B], .018, emit('#ffe0a0', 6, 2.8), 5, False)
        for e in range(12):
            q.lathe([(0, 0), (.012, 0)], fx + r.uniform(-.48, .48) * fw, d - .102, fz + r.uniform(-.42, .42) * fh, emit('#fff4d8', 4, 2.4), 6, 'y')
        q.build()
        _word(t[0], fx + fh * .36, fz + fh * .12, fh * .42, emit('#ffd878', 6, 2.6), d - .11, BUNGEE, w=fw - fh * 1.25)
        if len(t) > 1:
            _word(t[1], fx + fh * .36, fz - fh * .27, fh * .19, emit('#9ae0f0', 5, 2.4), d - .11, BEBAS, w=fw - fh * 1.35)
    g2 = G('on air box')
    g2.box(lx - .50, lx + .50, d - .16, d, lz - .15, lz + .15, dk)
    g2.box(lx - .52, lx + .52, d - .17, d - .15, lz - .17, lz - .15, ss())
    g2.box(lx - .52, lx + .52, d - .17, d - .15, lz + .15, lz + .17, ss())
    g2.build()
    with grab() as o:
        on = bool(on_air) and not raid
        q = G('on air glass')
        q.box(lx - .48, lx + .48, d - .165, d - .155, lz - .13, lz + .13, emit('#ff2a20', 5, 2.5) if on else flat('#5a2028', .15, .6))
        q.build()
        _word('ON AIR', lx, lz, .19, emit('#fff0d8', 9, 5.) if on else flat('#8a5a58', .5), d - .166, BUNGEE, w=.82)
        if on and power:
            light('AREA', (lx, d - .30, lz), power * .28, '#ff4030', .9, (math.radians(-60), 0, 0), .2)
    if on and on_air == 'live' and name:
        K.flicker(name, (U(lx) - 34, U(lx) + 34, SY(lz, d) - 22, SY(lz, d) + 40), o, 'slow', every=[18, 45])
    if on and name:
        K.glow(U(lx), SY(lz, d - .2), 40, '#ff4a3a', .16, link=name if on_air == 'live' else None)
    if power and not raid:
        light('AREA', ((a + b) / 2, d + .8, z1 + .5), power, '#ffcf98', (b - a) * .7, (0, 0, 0), .6)
        light('AREA', ((a + b) / 2, iy0 + .06, z1 + .3), power * .45, '#ffe2c0', (b - a) * .8, (math.radians(55), 0, 0), .2)
    if name and not raid:
        def go(i):
            for q in decks:
                q.rotation_euler = (0, 0, -i * 2 * math.pi / 8)
        K.anim(name + '_deck', geo.bounds(decks, 2.), 8, 5, go)
    if who:
        _worker(name and name + '_dj', who, cx + .02, iy0 + .86, 0, ('phones',), 'talk', 4, 4, (1, 3), clip=(U(a) + 1, U(b) - 1, SY(z1, d) + 1, SY(z0, d) - 1), glow=.35)
    return U(a), U(b), SY(z1, d), SY(z0, d)


@_art
def _booth_card(t, w=330, h=172):
    im = Image.new('RGBA', (w, h), '#1c2048')
    d = ImageDraw.Draw(im)
    for k in range(26):
        r = random.Random(k)
        x, y = r.uniform(8, w - 8), r.uniform(6, h * .5)
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill='#ffe8b0')
    d.ellipse((w - 66, 12, w - 22, 56), fill='#ffe8a0')
    d.ellipse((w - 78, 8, w - 36, 50), fill='#1c2048')
    rows = t.split('|')
    line(d, rows[0], BEBAS, 62, 8, '#ffcf6a', w * .84)
    if len(rows) > 1:
        line(d, rows[1], LOBSTER, 58, 58, '#fff4d8', w)
    if len(rows) > 2:
        d.rectangle((0, h - 40, w, h), fill=RED)
        line(d, rows[2], BUNGEE, 32, h - 41, '#fff4d8', w)
    d.rectangle((0, 0, w - 1, h - 1), outline='#ffcf6a', width=4)
    return im


# ================================================================================================= NOODLE HOUSE
def _flames(cx, cy, z, r, k=1., n=9, seed=0, c=('#ff6a18', '#ffc040'), back=False):
    """ring of flame tongues around (cx, cy), as one object"""
    q, g = random.Random(seed), G('flames noink')
    for i in range(n):
        a = math.pi + math.pi * (i + q.uniform(.2, .8)) / n
        x, y = cx + r * math.cos(a), cy + r * .55 * math.sin(a) * (1 if not back else -1)
        h, w, s = q.uniform(.10, .24) * k, q.uniform(.035, .06) * k, q.uniform(-.05, .05) * k
        for e, m, dy in ((1., emit(c[0], 7, 2.5), 0), (.55, emit(c[1], 9, 3.4), -.006)):
            g.poly([(x - w * e, y + dy, z), (x + w * e, y + dy, z), (x + w * .8 * e + s * .4, y + dy, z + h * e * .45), (x + s, y + dy, z + h * e), (x - w * .7 * e + s * .3, y + dy, z + h * e * .5)], m)
    return [g.build()]


def _flicking(name, sets, fps=9):
    """shows one of several sets of objects after the other"""
    def pose(i):
        for k, s in enumerate(sets):
            for o in s:
                o.hide_render = k != i % len(sets)
    pose(0)
    if name:
        core.K.anim(name, geo.bounds([o for s in sets for o in s], 1.5), len(sets), fps, pose)


def _wok(g, x, y, z, r=.33, food='#d89a3c', tilt=0.):
    m = flat('#2c2a30', .3, .6)
    g.lathe([(r * .34, 0), (r * .74, .06), (r * .97, .15), (r, .165), (r * .95, .165), (r * .70, .08), (0, .035)], x, y, z, m, 26)
    g.lathe([(0, .12), (r * .84, .115)][::-1], x, y, z, flat(food, .5, .5), 22)
    for s in (-1, 1):
        g.tube([(x + s * r * .96, y - .06, z + .15), (x + s * (r + .06), y - .05, z + .18), (x + s * (r + .06), y + .05, z + .18), (x + s * r * .96, y + .06, z + .15)], .012, m, 5)


def wok_range(K, u0, u1, y=None, woks=2, cook=None, dress=2, hood=True, power=55, words='WATCH YOUR EYEBROWS', hood_words='Hot wok, cool head', name='wok'):
    """steel range with big woks over open flames that flicker, ladles and a tiled splash-back, steam; about 36 u a wok. cook='townb' puts a cook behind it: the range then
    stands about a metre in front of the wall. hood=True hangs a lit steel hood over it (top about 3.1 m)"""
    x0, x1, r, dp, H = X(u0), X(u1), R(), .74, .86
    d = _front(y, dp) if y is not None or not cook else -dp - 1.0
    w = x1 - x0
    g, st, dk = G('wok range'), ss('#aab0b8'), _dark()
    g.box(x0, x1, d + .02, d + dp, .10, H - .06, st)
    g.box(x0 - .03, x1 + .03, d - .03, d + dp, H - .06, H, ss('#c2c8ce', .25))
    g.box(x0 + .04, x1 - .04, d + .06, d + dp, 0, .10, dk)
    g.box(x0 - .03, x1 + .03, d + dp - .03, d + dp, H, H + .22, st)
    W = w / woks
    foods = ('#d89a3c', '#7aa03c', '#b8502c')
    sets = [[] for _ in range(5)]
    for k in range(woks):
        cx, cy = x0 + W * (k + .5), d + dp * .47
        g.box(cx - W * .42, cx + W * .42, d + .012, d + .02, .16, H - .22, flat('#8a9098', .35, .5))
        for q in range(2):
            g.lathe([(.034, 0), (.030, -.035), (0, -.037)], cx + (-.10 if q else .10) + .0, d - .005, H - .13, flat(RED if q else '#2a2830', .4), 12, 'y')
        g.lathe([(.34, 0), (.36, .02), (.34, .10), (.30, .10), (.30, 0)], cx, cy, H, iron(), 26)
        _wok(g, cx, cy, H + .10, .34, foods[k % 3])
        for q in range(9):                                             # what is frying
            a, e = r.uniform(0, 6.28), r.uniform(0, .22)
            g.ball(cx + e * math.cos(a), cy + e * math.sin(a), H + .225, r.uniform(.022, .042), flat(r.choice(['#e86a30', '#6ab04a', '#f4e0a0', '#c8302e', '#8a4a24']), .4), 7, rz=.022)
        if k % 2 == 0:
            g.tube([(cx + .10, cy, H + .22), (cx + .42, cy + .10, H + .62)], .012, _ste(), 6)
            g.lathe([(0, 0), (.05, .015), (.07, .05), (.065, .05), (0, .02)], cx + .09, cy, H + .18, _ste(), 12)
        for i in range(5):
            sets[i] += _flames(cx, cy - .02, H + .015, .33, 1. if k % 2 == 0 else .8, 10, i * 7 + k)
    g.tube([(x1 - .16, d + dp - .06, H), (x1 - .16, d + dp - .06, H + .52), (x1 - .30, d + dp - .16, H + .58), (x1 - .46, d + dp - .28, H + .48)], .020, _chr(), 7)
    if words:
        _plaque(g, words, (x0 + x1) / 2, H - .34, min(w * .8, 1.9), .20, d - .012, '#f2d34a', INK, BEBAS, .80)
    if hood:
        z0 = 2.05 if not cook else 2.38
        z1, yb = z0 + .74, -.0
        yf = d - .06
        g.prism([(yf, z0), (yb, z0), (yb, z1), (yf + (yb - yf) * .62, z1), (yf, z0 + .36)], x0 - .10, x1 + .10, ss('#b4bac2', .32))
        g.box(x0 - .12, x1 + .12, yf - .02, yf, z0 - .02, z0 + .10, ss('#d8dce2', .2))
        g.box((x0 + x1) / 2 - .30, (x0 + x1) / 2 + .30, yf * .38, yb, z1, z1 + 1.9, st)
        for e in (.5, 1.1):
            g.box((x0 + x1) / 2 - .33, (x0 + x1) / 2 + .33, yf * .38 - .02, yb, z1 + e, z1 + e + .04, ss('#d8dce2', .2))
        if hood_words:                                                 # painted board on the sloping front
            q = min(w * .84, 2.4)
            _word(hood_words, (x0 + x1) / 2, z0 + .235, .15, RED, yf - .004, OLEO, w=q)
        for a in (x0 - .02, x1 + .02, x0 + w / 3, x1 - w / 3):         # seams with rivets
            g.prism([(yf - .008, z0 + .37), (yf + (yb - yf) * .62 - .008, z1), (yf + (yb - yf) * .62 + .01, z1), (yf + .01, z0 + .37)], a - .018, a + .018, ss('#d8dce2', .2))
        for k in range(int(w / .28)):                                  # ladles, sieves and lids on the rail
            a = x0 + .10 + k * .28
            if a > x1 - .05:
                break
            if cook and abs(a - x0 - w * .5) < .42:
                continue
            zz, t = z0 - .02, (k * 5 + 1) % 4
            g.tube([(a, yf - .03, zz), (a, yf - .03, zz - .26)], .008, _ste(), 5)
            if t == 0:
                g.lathe([(0, .03), (.05, .02), (.065, -.02), (.06, -.02)], a, yf - .03, zz - .31, _ste(), 14, 'y')
            elif t == 1:
                g.lathe([(0, 0), (.09, 0), (.09, -.01), (0, -.01)], a, yf - .03, zz - .34, flat('#d8b070', .8), 16, 'y')
            elif t == 2:
                g.box(a - .045, a + .045, yf - .036, yf - .026, zz - .38, zz - .24, _ste())
            else:
                g.lathe([(0, -.02), (.075, -.01), (.08, 0)], a, yf - .03, zz - .33, _cop(), 14, 'y')
        for k in range(2):
            a = x0 + w * (.25 + .5 * k)
            g.box(a - .22, a + .22, yf + .10, yf + .14, z0 + .015, z0 + .06, emit('#fff0d0', 6, 3.))
    g.build()
    _flicking(name, sets, 9)
    if power:
        light('AREA', ((x0 + x1) / 2, d - .10, H + .20), power * .55, '#ff8a38', w * .8, (math.radians(125), 0, 0), .2)
        if hood:
            light('AREA', ((x0 + x1) / 2, d + dp * .5, 2.0), power * 1.2, '#ffecc8', w * .8, (0, 0, 0), .5)
    for k in range(woks):
        K.add_ambient('steam', U(x0 + W * (k + .5)), SY(H + .4, d + dp * .5), rate=1.6)
    if name:
        K.glow(U((x0 + x1) / 2), SY(H + .1, d), 40, '#ff9a48', .16, flicker='flame')
    if cook:
        _worker(name and name + '_cook', cook, x0 + w * .50, d + dp + .36, 0, ('cook',), dress=dress, glow=.35, wait=(1, 4))


def steamers(K, u, z=.92, y=None, stacks=(4, 6, 3), r=.21, open_=True, pot=True, name='steam'):
    """towers of bamboo steamers on their water pots, the last one open with buns in it; steam rises. z = metres of the surface they stand on; 16 u a tower"""
    g, x, dp, q = G('steamers'), X(u), r * 2 + .06, R()
    d = _front(y, dp) if y is not None else -dp - .05
    bam, dark_b, lid = flat('#d8a860', .7), flat('#9a6a34', .7), cloth('#e0b870', '#c08c48', .022)
    n = len(stacks)
    for k, m in enumerate(stacks):
        cx, cy, zz = x + (k - (n - 1) / 2) * (r * 2 + .10), d + r + .02 + .03 * (k % 2), z
        if pot:
            g.lathe([(r * .86, 0), (r * .98, .02), (r * 1.0, .10), (r * 1.06, .11)], cx, cy, zz, _cop() if k % 2 else ss('#a4aab2'), 24)
            zz += .11
        for j in range(m):
            e, h = q.uniform(-.012, .012), .098
            g.lathe([(r, 0), (r, h), (r * .94, h), (r * .94, .01)], cx + e, cy, zz, bam, 26)
            for t in (.012, h - .022):
                g.lathe([(r * 1.022, t), (r * 1.03, t + .006), (r * 1.022, t + .014)], cx + e, cy, zz, dark_b, 26)
            for a in range(7):                                         # pegs of the frame
                t = math.pi + a * math.pi / 6 + j * .3
                g.box(cx + e + r * 1.02 * math.cos(t) - .006, cx + e + r * 1.02 * math.cos(t) + .006, cy + r * 1.02 * math.sin(t) - .006, cy + r * 1.02 * math.sin(t) + .004, zz + .03, zz + .07, dark_b)
            zz += h + .002
        if open_ and k == n - 1:
            g.lathe([(0, 0), (r * .93, 0)][::-1], cx, cy, zz - .03, flat('#c89a58'), 22)
            for a in range(6):
                t = a * math.pi / 3 + .3
                px, py = (cx + r * .55 * math.cos(t), cy + r * .55 * math.sin(t)) if a else (cx, cy)
                g.lathe([(.055, 0), (.066, .025), (.050, .055), (.014, .072), (0, .066)], px, py, zz - .028, flat('#fff6e4', .5), 12)
            o = len(g.v)                                               # its lid leans behind it
            g.lathe([(r * 1.02, -.02), (r * 1.02, .0), (r * .6, .05), (0, .07)], cx + r * .8, cy + r + .02, z + r + .12, lid, 24, 'y')
        else:
            g.lathe([(r * 1.03, 0), (r * 1.03, .03), (r * .7, .075), (0, .10)], cx, cy, zz, lid, 26)
            g.lathe([(r * 1.04, .0), (r * 1.05, .015), (r * 1.04, .03)], cx, cy, zz, dark_b, 26)
            g.tube([(cx - .05, cy, zz + .09), (cx - .03, cy, zz + .125), (cx + .03, cy, zz + .125), (cx + .05, cy, zz + .09)], .009, dark_b, 6)
        if name:
            K.add_ambient('steam', U(cx), SY(zz + .1, cy), rate=2.0 if k == n - 1 else 1.1)
    g.build()


def _duck(g, x, y, z, k=1., c='#a4481c', head=True):
    """a roast duck hanging by its neck from (x, y, z)"""
    m, m2 = flat(c, .22, .7), flat(shade(c, -.3), .25, .6)
    g.tube([(x, y, z + .05 * k), (x + .012 * k, y - .01, z), (x, y - .012, z - .02 * k)], .006, _ste(), 5)
    g.tube([(x, y - .01, z - .01), (x - .018 * k, y - .012, z - .08 * k), (x + .004 * k, y - .012, z - .17 * k)], [.020 * k, .022 * k, .034 * k], m, 9)
    if head:
        g.ball(x + .012 * k, y - .012, z - .012 * k, .030 * k, m, 10, rz=.026 * k)
        g.tube([(x + .03 * k, y - .02, z - .014 * k), (x + .092 * k, y - .024, z - .036 * k)], [.017 * k, .007 * k], flat('#f0a83c', .4), 6)
    g.lathe([(0, -.56 * k), (.035 * k, -.55 * k), (.095 * k, -.47 * k), (.118 * k, -.36 * k), (.092 * k, -.24 * k), (.040 * k, -.15 * k), (.02 * k, -.12 * k)], x, y, z, m, 20)
    for s in (-1, 1):
        g.tube([(x + s * .080 * k, y - .03, z - .22 * k), (x + s * .128 * k, y - .05, z - .30 * k), (x + s * .106 * k, y - .075 * k, z - .40 * k)], [.030 * k, .026 * k, .012 * k], m2, 8)
        g.tube([(x + s * .045 * k, y - .03, z - .51 * k), (x + s * .062 * k, y - .03, z - .60 * k)], [.024 * k, .012 * k], m2, 7)
    g.lathe([(.012 * k, -.33 * k), (.030 * k, -.36 * k), (.012 * k, -.39 * k)], x - .035 * k, y - .092 * k, z, flat('#e8a868', .1, .9), 8)


def hanging_ducks(K, u0, u1, y, n=None, d=-.42, rubber_=True, power=16, name=None):
    """roast ducks hanging by the neck from hooks on a steel rail at line y, under a warm lamp; among them a yellow bath duck with a card NOT FOR SALE. 11 u apiece, 17 u long;
    name = they sway a little"""
    x0, x1, z, r = X(u0), X(u1), Z(y, d), R()
    n = n or max(3, int((x1 - x0) / .40))
    g = G('duck rail')
    g.tube([(x0 - .06, d, z + .06), (x1 + .06, d, z + .06)], .018, _chr(), 8)
    for a in (x0 + .04, x1 - .04):
        g.tube([(a, d, z + .06), (a, 0, z + .20)], .014, _ste(), 6)
    g.box(x0, x1, d - .16, d + .16, z - .98, z - .965, ss())            # drip tray
    g.box(x0, x1, d - .17, d - .155, z - .98, z - .93, ss('#d8dce2', .2))
    for a in (x0 + .05, x1 - .05):
        g.box(a - .02, a + .02, d + .14, 0, z - 1.02, z - .98, _ste())
    for k in range(5):
        _flap(g, x0 + (x1 - x0) * (k + .5) / 5, d - .02, z - .965, .16, .03, .11, r.choice(['#c8602c', '#6ab04a', '#b8502c', '#e0b060']), r.uniform(-.8, .8))
    g.build()
    odd = r.randrange(1, n - 1) if rubber_ and n > 2 else -1
    with grab() as o:
        q = G('ducks')
        for k in range(n):
            x = x0 + (x1 - x0) * (k + .5) / n + r.uniform(-.02, .02)
            if k == odd:
                ye = flat('#ffd428', .2, .6)
                q.tube([(x, d, z + .05), (x, d, z - .22)], .006, flat('#efe8da'), 4)
                q.ball(x, d, z - .42, .115, ye, 16, rz=.085, ry=.09)
                q.ball(x + .055, d - .01, z - .285, .070, ye, 14)
                q.poly([(x - .10, d - .02, z - .42), (x - .17, d - .02, z - .335), (x - .06, d - .02, z - .37)], ye)
                q.tube([(x + .105, d - .02, z - .295), (x + .175, d - .03, z - .300)], [.028, .012], flat('#f07a1c', .3), 7)
                q.ball(x + .085, d - .066, z - .265, .013, _dark(), 6)
            else:
                _duck(q, x, d, z, r.uniform(1.16, 1.34), r.choice(['#a4481c', '#94401a', '#b4541e', '#8a3616']), True)
        q.build()
        if odd >= 0:
            _pic(_note('NOT FOR|SALE', '#fff8ea', RED, MARKER, 130, 84), x0 + (x1 - x0) * (odd + .5) / n, z - .62, .26, .17, y=d - .06, rot=.05)
    if name:
        K.sprite(name, 'sway', (u0 + u1) / 2, y - 2, o, amp=.5, speed=.4)
    if power:
        light('AREA', ((x0 + x1) / 2, d - .32, z + .25), power, '#ffb060', x1 - x0, (math.radians(24), 0, 0), .2)


def garlic(K, u0, u1, y, d=-.16, pole=True):
    """strings of garlic, bundles of red chillies and spring onions hanging from a bamboo pole at line y; 6 to 8 u apiece, 12 to 22 long"""
    x0, x1, z, r = X(u0), X(u1), Z(y, d), R()
    g = G('garlic')
    if pole:
        g.tube([(x0 - .08, d, z), (x1 + .08, d, z)], .020, flat('#c89a50', .5), 8)
        for a in (x0 + .05, x1 - .05):
            g.tube([(a, d, z), (a, 0, z + .10)], .008, flat('#a83028'), 5)
        for a in [x0 + k * .31 for k in range(int((x1 - x0) / .31) + 1)]:
            g.lathe([(.023, 0), (.023, .02)], a, d, z - .01, flat('#8a6430'), 8)
    x, k = x0 + .08, r.randrange(3)
    while x < x1 - .02:
        kind = k % 3
        if kind == 0:                                                  # garlic plait
            n = r.randint(4, 6)
            g.tube([(x, d, z), (x, d, z - .14)], .022, flat('#d8c890', .9), 6)
            for j in range(n):
                for s in (-1, 1, 0):
                    cz = z - .16 - j * .088 - (.035 if s == 0 else 0)
                    g.lathe([(0, -.050), (.036, -.042), (.054, -.008), (.034, .028), (.007, .064)], x + s * .056, d - (.060 if s == 0 else .015), cz, flat(r.choice(['#fffaf0', '#f4e4e0', '#f8ece8']), .5), 10)
            x += r.uniform(.32, .36)
        elif kind == 1:                                                # chillies
            g.tube([(x, d, z), (x, d, z - .12)], .008, flat('#c8a060'), 4)
            for j in range(24):
                a, zz = j * 2.4, z - .12 - j * .015
                L = r.uniform(.13, .18)
                g.tube([(x + .016 * math.cos(a), d - .016 * abs(math.sin(a)), zz), (x + .075 * math.cos(a), d - .06 * abs(math.sin(a)), zz - .04), (x + .10 * math.cos(a), d - .08 * abs(math.sin(a)), zz - L)], [.014, .020, .003], flat(r.choice(['#d8242a', '#b81c24', '#e04020']), .15, .7), 6)
            x += r.uniform(.30, .34)
        else:                                                          # spring onions, tied
            for j in range(9):
                a = (j - 4) * .012
                L = r.uniform(.42, .54)
                g.tube([(x + a * .5, d, z - .02), (x + a, d - .01 * (j % 3), z - .16), (x + a * 3.2, d - .012 * (j % 3), z - L * .75), (x + a * 4.2, d - .012 * (j % 3), z - L)], [.011, .009, .011, .015], flat('#f0f2e0' if j % 4 == 0 else r.choice(['#4a9a3c', '#6ab04a', '#3a8436']), .5), 5)
            g.lathe([(.028, -.03), (.030, -.02), (.028, -.01)], x, d, z - .13, flat(RED), 10)
            x += r.uniform(.30, .35)
        k += 1
    g.build()


@_art
def _strip_art(name, price, food, w=130, h=230, bg='#d8a860', fg='#2a1c1a'):
    """wooden menu tablet: a dish done in a few strokes of the brush, its name and price"""
    r = random.Random(name)
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for k in range(26):
        x = r.uniform(0, w)
        d.line((x, 0, x + r.uniform(-8, 8), h), fill=core.hexmix(bg, r.choice(['#8a5a2c', '#f0c888']), r.uniform(.12, .35)), width=r.choice((1, 1, 2)))
    cx, cy, s = w / 2, h * .33, w * .36
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    b = ImageDraw.Draw(ov)

    def stroke(pts, q, c=fg):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            for i in range(14):
                t = i / 13
                z = q * (.72 + .28 * math.sin((t + r.random() * .2) * 3.1))
                x, y = cx + (xa + (xb - xa) * t) * s, cy + (ya + (yb - ya) * t) * s
                b.ellipse((x - z, y - z, x + z, y + z), fill=c)
    arc = lambda x, y, rx, ry, a0, a1, n=9: [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    if food in ('bowl', 'broth'):
        stroke([(-1, 0), (1, 0)], 5)
        stroke(arc(0, 0, .92, .85, 0, 180), 5)
        for k in (-.45, 0, .45):
            stroke([(k, -.25), (k + .12, -.5), (k - .06, -.72), (k + .1, -1.)], 3, RED if food == 'broth' else fg)
        if food == 'bowl':
            stroke([(-.2, -.1), (.95, -.95)], 3)
            stroke([(.0, -.1), (1.08, -.75)], 3)
    elif food == 'bun':
        for x, y in ((-.48, .30), (.50, .30), (0, -.42)):
            stroke(arc(x, y, .42, .36, -170, 170, 12), 4)
            for a in (-.12, .06):
                stroke([(x, y - .34), (x + a * 2, y - .05)], 2)
        stroke([(-1.05, .80), (1.05, .80)], 4, RED)
    elif food == 'cup':
        stroke(arc(-.05, .15, .62, .52, -20, 200), 5)
        stroke([(-.72, -.05), (.62, -.05)], 5)
        stroke(arc(.62, .2, .30, .26, -80, 90), 4)
        stroke([(-.1, -.3), (.1, -.55), (-.1, -.8)], 3, '#3a7a3a')
        stroke([(.2, -.35), (.34, -.55), (.2, -.72)], 3, '#3a7a3a')
    else:                                                              # fish
        stroke(arc(-.1, 0, .72, .38, 15, 345, 14), 5)
        stroke([(.6, .05), (1.02, -.35)], 5)
        stroke([(.6, -.05), (1.02, .35)], 5)
        stroke([(-.52, -.08), (-.50, -.06)], 5, RED)
        for k in (-.2, .05, .3):
            stroke(arc(k, 0, .12, .22, -80, 80, 5), 2)
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    line(d, name, BEBAS, h * .24, h * .56, fg, w)
    d.rectangle((0, h * .80, w, h), fill=RED)
    line(d, price, ALFA, h * .17, h * .775, '#fff4d8', w)
    d.rectangle((0, 0, w - 1, h - 1), outline=INK, width=3)
    return im


MENU_NOODLE = (('NOODLES', '2.75', 'bowl'), ('DUMPLING', '1.50', 'bun'), ('BROTH', '1.25', 'broth'), ('FISH', '3.10', 'fish'), ('TEA', '.50', 'cup'))


def menu_strips(K, u0, u1, y0, y1, items=MENU_NOODLE, bg='#d8a860', name=None):
    """wooden menu tablets on red cords, brush pictures with English names and prices: (NAME, price, bowl | bun | broth | fish | cup). About 16 u wide and 28 high each; one hangs
    crooked; name = that one swings"""
    x0, x1, z0, z1, r = X(u0), X(u1), Z(y1), Z(y0), R()
    n, W, h = len(items), (x1 - x0) / len(items), z1 - z0
    w = min(W - .05, h * .60)
    g = G('menu pole')
    g.tube([(x0 - .10, -.06, z1 + .16), (x1 + .10, -.06, z1 + .16)], .022, flat('#a83028', .3), 8)
    for a in (x0 - .10, x1 + .10):
        g.ball(a, -.06, z1 + .16, .036, _bra(), 9)
    bad = r.randrange(n)
    for k, (t, p, f) in enumerate(items):
        x = x0 + W * (k + .5)
        a = .10 if k == bad else 0.
        with grab() as o:
            q = G('tablet')
            for s in (-1, 1):
                if not (a and s > 0):
                    q.tube([(x + s * w * .38, -.06, z1 + .15), (x + s * w * .38, -.05, z1 - .02)], .007, flat(RED), 4)
            q.build()
            _pic(_strip_art(t, p, f, bg=bg), x + a * .25, (z0 + z1) / 2 - a * .3, w, h, y=-.05, rot=-a, rough=.5)
        if a and name:
            K.sprite(name, 'sway', U(x - w * .38), y0 - 4, o, amp=1.2, speed=.5)
    g.build()


def _round_hole(g, cx, cz, r, x0, x1, z0, z1, y, mat, n=40, thick=.04, rim=None):
    """board x0..x1, z0..z1 with a round opening"""
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        t = min(((x1 - cx) / c if c > 1e-6 else (x0 - cx) / c if c < -1e-6 else 1e9), ((z1 - cz) / s if s > 1e-6 else (z0 - cz) / s if s < -1e-6 else 1e9))
        pts.append(((cx + r * c, cz + r * s), (cx + t * c, cz + t * s)))
    corners = [(x1, z1), (x0, z1), (x0, z0), (x1, z0)]
    for (a, b), (c, e) in zip(pts, pts[1:]):
        P = [(a[0], y, a[1]), (b[0], y, b[1])]
        if abs(b[0] - e[0]) > 1e-6 and abs(b[1] - e[1]) > 1e-6:         # the outer edge turns a corner here
            q = min(corners, key=lambda v: math.hypot(v[0] - (b[0] + e[0]) / 2, v[1] - (b[1] + e[1]) / 2))
            P.append((q[0], y, q[1]))
        P += [(e[0], y, e[1]), (c[0], y, c[1])]
        g.poly(P, mat)
        g.poly([(a[0], y, a[1]), (c[0], y, c[1]), (c[0], y + thick, c[1]), (a[0], y + thick, a[1])], mat)
    if rim:
        g.ring(cx, 0, cz, r, r + .05, y - .025, y, rim, n)


TEAS = ('RAIN', 'EXAMS', 'IN-LAWS', 'SLEEP', 'COURAGE', 'MONDAYS')


def tea_cabinet(K, u, y=None, w=1.75, h=2.25, teas=TEAS, c='#8a2a22', power=26):
    """lacquered cabinet with a round lit opening full of tea tins and pots, little drawers below, each tea with its use (RAIN, EXAMS, IN-LAWS); about 50 u wide, 62 high"""
    g, x, dp, r = G('tea cabinet'), X(u), .46, R()
    d, m, m2, go = _front(y, dp), paint(c, .25, .2, .35, coat=.4), flat(shade(c, -.45), .5), _bra()
    x0, x1, zb, q = x - w / 2, x + w / 2, .74, .025
    cz, rr = zb + (h - zb) / 2 + .01, min(w / 2 - .12, (h - zb) / 2 - .10)
    _round_hole(g, x, cz, rr, x0, x1, zb, h, d, m, 44, .05, go)
    for a in (x0, x1 - .03):
        g.box(a, a + .03, d + .004, d + dp, .10, h, m)
    g.box(x0, x1, d + .004, d + dp, h - .03, h - .002, m)
    g.box(x0 - .06, x1 + .06, d - .05, d + dp, h, h + .06, m)
    g.box(x0 - .10, x1 + .10, d - .08, d + dp, h + .06, h + .10, go)
    g.box(x0 + .03, x1 - .03, d + dp - .03, d + dp, zb, h - .03, flat('#e8c070', .7))
    g.box(x0, x1, d + .004, d + dp, .10, zb, m)
    for a in (x0 + .04, x1 - .10):
        g.box(a, a + .06, d + .03, d + .09, 0, .10, m2)
    for k in range(3):                                                 # shelves in the moon, tins
        z = cz - rr + rr * 2 * (k + .62) / 3.35
        e = math.sqrt(max(.01, rr ** 2 - (z - cz) ** 2)) + .02
        g.box(x - e, x + e, d + .06, d + dp - .03, z - .022, z, m2)
        a = x - math.sqrt(max(.01, rr ** 2 - (max(z, z + .14) - cz) ** 2)) + .10
        lim = 2 * x - a
        while a < lim:
            t = r.random()
            if t < .72:
                hh = r.uniform(.16, .22)
                _tin(g, a, d + .20, z, .062, hh, r.choice(['#2f6a4c', '#c8302e', '#28508a', '#e0a83a', '#3a2a34', '#7a3a6a']), '#f4e8c8', 14)
                g.lathe([(.03, hh), (.026, hh + .025), (0, hh + .027)], a, d + .20, z, go, 10)
                a += .155
            else:
                a += .03
                _teapot(g, a, d + .20, z, .062, r.choice(['#5a8aa8', '#a8583a', '#efe8da']))
                a += .20
    n = 3
    W = (w - .10) / n
    k = 0
    for j in range(2):
        for i in range(n):
            a, b = x0 + .05 + W * i + q, x0 + .05 + W * (i + 1) - q
            z = .16 + j * .285
            g.box(a, b, d - .016, d, z, z + .245, paint(shade(c, .10), .28, .2, .3, coat=.3))
            if k < len(teas):
                _plaque(g, teas[k], (a + b) / 2, z + .155, (b - a) * .90, .150, d - .018, '#f4e8c8', INK, BEBAS, .88)
            g.lathe([(.022, 0), (.020, -.025), (0, -.03)], (a + b) / 2, d - .018, z + .055, go, 10, 'y')
            k += 1
    # on top: big copper kettle, a stack of cups
    _teapot(g, x - w * .20, d + .24, h + .10, .15, None)
    for k in range(4):
        _cup(g, x + w * .20 + (k % 2) * .11, d + .20, h + .10 + (k // 2) * .06, ('#efe8da', '#5a8aa8')[k % 2], .045, .06)
    g.build()
    if power:
        light('AREA', (x, d + .07, cz + rr * .80), power * .5, '#ffd090', rr, (math.radians(28), 0, 0), .12)
        light('AREA', (x, d - .7, cz + .6), power * .7, '#ffe0b0', w, (math.radians(52), 0, 0), .3)


def _teapot(g, x, y, z, r=.07, c='#a8583a'):
    m = _cop() if c is None else flat(c, .25, .5)
    g.lathe([(r * .6, 0), (r * .95, r * .35), (r * 1.02, r * .8), (r * .8, r * 1.35), (r * .42, r * 1.55), (r * .40, r * 1.62), (.0, r * 1.72)], x, y, z, m, 18)
    g.ball(x, y, z + r * 1.82, r * .15, m, 8)
    g.tube([(x + r * .85, y, z + r * .55), (x + r * 1.35, y, z + r * .9), (x + r * 1.55, y, z + r * 1.45)], [r * .26, r * .16, r * .11], m, 8)
    g.tube([(x - r * .8, y, z + r * 1.2), (x - r * .9, y, z + r * 2.1), (x - r * .1, y, z + r * 2.45), (x + r * .55, y, z + r * 2.0), (x + r * .62, y, z + r * 1.35)], r * .07, _dark(), 6)


FISHES = {'carp': (4, .36, (('#f08030', '#fff4e4'), ('#fff4e4', '#e8402c'), ('#e8b830', '#c86020'))), 'minnows': (15, .105, (('#c8dce4', '#8ab0c0'), ('#d8e0d0', '#7aa0a8'))),
          'bright': (7, .17, (('#ffb020', '#1c1a22'), ('#e8405a', '#ffd0d8'), ('#50c0e8', '#e8f8ff')))}


@_art
def _water(w, h, c0, c1, seed=0):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for k in range(h):
        d.line((0, k, w, k), fill=core.hexmix(c0, c1, (k / h) ** .8))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    b = ImageDraw.Draw(ov)
    for k in range(7):
        x, q = r.uniform(-.1, 1) * w, r.uniform(.02, .07) * w
        b.polygon([(x, 0), (x + q, 0), (x + q * 2.4 - h * .3, h), (x - h * .3, h)], fill=(255, 255, 255, r.randint(14, 34)))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(5)))
    return im


def _fish(L, c, c2):
    """fish of length L swimming to the right, around the origin"""
    g, m, m2 = G('fish'), flat(c, .3, .6), flat(c2, .4, .5)
    g.lathe([(0, -.42 * L), (.05 * L, -.38 * L), (.13 * L, -.12 * L), (.14 * L, .08 * L), (.10 * L, .28 * L), (.035 * L, .44 * L), (0, .45 * L)][::-1], 0, 0, 0, m, 10, 'x')
    for o in range(len(g.v)):                                          # flat body, nose to the right
        v = g.v[o]
        g.v[o] = (-v[0], v[1] * .55, v[2] * 1.25)
    for s in (1, -1):
        g.poly([(-.38 * L, .002 * s, 0), (-.62 * L, .002 * s, .17 * L), (-.55 * L, .002 * s, 0), (-.62 * L, .002 * s, -.17 * L)][::s], m2)
        g.poly([(.12 * L, .002 * s, .13 * L), (-.02 * L, .002 * s, .25 * L), (-.20 * L, .002 * s, .10 * L)][::s], m2)
    if L > .10:
        g.lathe([(0, -.080 * L), (.085 * L, -.078 * L)], .02 * L, 0, .03 * L, m2, 8, 'y')
        g.ball(.27 * L, -.052 * L, .045 * L, .026 * L, _dark(), 6)
    else:
        g.ball(.27 * L, -.05 * L, .03 * L, .04 * L, _dark(), 5)
    return g.build([(0, 0, 0)])[0]


def fish_tank(K, u, z=.80, y=None, w=1.7, h=.84, kind='carp', stand='#5a3426', words='', castle=True, power=14, frames=16, name='tank'):
    """lit aquarium with moving fish, weeds and bubbles. kind: carp (three big ones), minnows (a shoal that turns together), bright (six small ones). z = height of its floor in
    metres; stand = colour of the cabinet under it, None = it stands on something. words = sign on the cabinet"""
    g, x, dp, r = G('fish tank'), X(u), .46, R()
    d = _front(y, dp) if y is not None else -dp - .03
    x0, x1, st = x - w / 2, x + w / 2, _chr() if kind != 'carp' else flat('#7a1c1c', .3, .5)
    if stand:
        m = paint(stand, .35, .25, .4)
        g.box(x0 - .03, x1 + .03, d + .02, d + dp, .08, z - .03, m)
        g.box(x0 + .02, x1 - .02, d + .06, d + dp, 0, .08, _dark())
        for k in range(2):
            a = x0 + .03 + k * (w / 2)
            g.box(a, a + w / 2 - .06, d, d + .02, .14, z - .10, paint(shade(stand, .12), .35, .25, .4))
            g.lathe([(.02, 0), (.018, -.03), (0, -.032)], x + (-.06 if k == 0 else .06), d, z * .52, _bra(), 9, 'y')
    g.box(x0 - .03, x1 + .03, d, d + dp, z - .03, z, st)
    g.box(x0 - .02, x1 + .02, d, d + dp, z + h, z + h + .09, st)
    for a in (x0 - .015, x1 - .005):
        g.box(a, a + .02, d, d + .02, z, z + h, st)
    sand = flat('#d8b878', .9)
    g.sheet(lambda a, b: (x0 + w * a, d + .03 + (dp - .05) * b, z + .05 + .03 * math.sin(a * 9 + b * 3) + .03 * b), 12, 3, sand)
    g.box(x0 + .004, x1 - .004, d + .025, d + .03, z, z + .045, sand)
    for k in range(int(w * 6)):                                        # weeds
        a, b, L = r.uniform(x0 + .08, x1 - .08), d + r.uniform(.20, .36), r.uniform(.25, .75) * h
        if abs(a - x) < w * .14 and castle:
            continue
        c = r.choice(['#3a9a4a', '#6ac04a', '#2a7a5a', '#a03a5a'])
        g.tube([(a + .03 * math.sin(q * 1.7 + a * 9), b, z + .06 + L * q / 6) for q in range(7)], [.016 * (1 - q / 8) for q in range(7)], flat(c, .6), 5)
    for k in range(int(w * 5)):
        g.ball(r.uniform(x0 + .06, x1 - .06), d + r.uniform(.05, .2), z + .07, r.uniform(.015, .035), flat(r.choice(['#8a8a94', '#b8a898', '#6a6a78']), .6), 7)
    if castle:                                                         # a sunken tram
        a, b, c, e = x - .13, x + .13, z + .06, flat('#c8302e', .4)
        g.box(a, b, d + .22, d + .34, c, c + .13, e)
        g.box(a, b, d + .22, d + .34, c + .13, c + .23, flat('#efe0b8', .5))
        g.box(a - .02, b + .02, d + .20, d + .36, c + .23, c + .255, flat('#4a7a5a', .6))
        for k in range(4):
            g.box(a + .018 + k * .062, a + .062 + k * .062, d + .214, d + .22, c + .14, c + .215, flat('#1a3a44', .1, .8))
        for s in (-.07, .07):
            g.lathe([(0, -.01), (.035, -.01), (.035, 0)], x + s, d + .22, c + .012, _dark(), 12, 'y')
    g.quad(x0, x1, z, z + h, d + .008, glass('#e4f8f4', .08, .03, 0.))
    g.quadz(x0 + .01, x1 - .01, d + .03, d + dp - .02, z + h - .06, flat('#c8f0ec', .1, .8))
    g.build()
    _pic(_water(int(w * 130), int(h * 130), '#8af0e0' if kind != 'minnows' else '#a8e8d8', '#0e6a78' if kind != 'minnows' else '#2a7a70', int(u)), x, z + h / 2, w - .01, h, y=d + dp - .025, glow=.95, rough=.6)
    if words:
        t = words.split('|')
        _pic(_note(words, '#f4efe4', RED, MARKER, 220, 60 * len(t) + 20), x, z * .52 if stand else z + h + .16, min(.72, w * .5), min(.72, w * .5) * (60 * len(t) + 20) / 220, y=d - .034, rot=.03)
    if power:
        light('AREA', (x, d + .20, z + h - .08), power, '#d8fff4', w * .85, (0, 0, 0), .3)
    n, L, cols = FISHES[kind]
    shoal = kind == 'minnows'
    path = []
    for k in range(n):
        q = L * r.uniform(.85, 1.15)
        o = _fish(q, *cols[k % len(cols)])
        path.append((o, q, r.uniform(0, 6.28) if not shoal else -.5 + k * .075, r.uniform(.28, .75) if not shoal else .52 + r.uniform(-.17, .17),
                     (.40 if not shoal else .34) * w - q * .5, r.uniform(.03, .08) if not shoal else .13, d + .07 + .02 * (k % 5), 1 if shoal or k % 2 == 0 else -1))
    bub = []
    for k in range(5):
        q = G('bubble noink')
        q.ball(0, 0, 0, .012 + .004 * (k % 3), emit('#e8fffc', 3, 2.2), 7)
        bub += q.build([(0, 0, 0)])

    def pose(i):
        t = 2 * math.pi * i / frames
        for o, q, a, zz, rx, rz, yy, s in path:
            v = s * t + a
            turn = -math.sin(v) * s
            o.location = (x + rx * math.cos(v), yy + .03 * math.sin(v), z + h * zz + rz * math.sin(v * (2 if not shoal else 1)))
            o.scale = (max(.28, abs(turn)) * (1 if turn >= 0 else -1), 1, 1)
            o.rotation_euler = (0, .12 * math.cos(v * 2), 0)
        for k, o in enumerate(bub):
            f = (i / frames + k / 5) % 1.
            o.location = (x1 - .18 + .02 * math.sin(f * 14 + k), d + .10, z + .07 + (h - .16) * f)
    pose(0)
    if name:
        K.anim(name, (U(x0) + .5, U(x1) - .5, SY(z + h, d) + 1, SY(z + .05, d) + 1), frames, 7 if shoal else 5, pose)
        K.glow(u, SY(z + h / 2, d), 30, '#8af0e0', .10)


def _radish(h=.36):
    """the lucky radish: white, round, pleased with itself, with leaves for hair, a red scarf and a bell"""
    k = h / .36
    g = G('lucky radish')
    g.lathe([(.055 * k, 0), (.095 * k, .012 * k), (.118 * k, .07 * k), (.112 * k, .14 * k), (.095 * k, .19 * k), (.060 * k, .225 * k), (0, .235 * k)], 0, 0, 0, flat('#fbf6ee', .3, .5), 24)
    g.lathe([(.100 * k, .150 * k), (.104 * k, .175 * k), (.080 * k, .212 * k)], 0, .004, 0, flat('#f2b8cc', .3, .5), 24)
    for i, a in enumerate((-1.1, -.55, 0, .5, 1.05)):
        L = (.12, .16, .18, .15, .11)[i] * k
        g.tube([(0, 0, .225 * k), (math.sin(a) * L * .5, -.01 * (i % 2), .225 * k + math.cos(a) * L * .75), (math.sin(a) * L * 1.1, -.02 * (i % 2), .225 * k + math.cos(a) * L)], [.010 * k, .024 * k, .006 * k], flat(('#4aa040', '#6ab84a')[i % 2], .5), 6)
    m = _dark()
    for s in (-1, 1):                                                  # laughing eyes, cheeks, short arms
        g.tube([(s * .062 * k, -.098 * k, .128 * k), (s * .045 * k, -.108 * k, .145 * k), (s * .026 * k, -.112 * k, .128 * k)], .0062 * k, m, 5)
        g.lathe([(0, -.004), (.016 * k, -.003)], s * .072 * k, -.094 * k, .104 * k, flat('#f08a90'), 10, 'y')
        g.tube([(s * .108 * k, -.02, .10 * k), (s * .150 * k, -.05 * k, (.135 if s > 0 else .085) * k)], [.024 * k, .018 * k], flat('#fbf6ee', .3, .5), 8)
    g.tube([(-.026 * k, -.114 * k, .102 * k), (0, -.119 * k, .088 * k), (.026 * k, -.114 * k, .102 * k)], .006 * k, flat('#b02028'), 5)
    g.lathe([(.119 * k, .035 * k), (.127 * k, .052 * k), (.119 * k, .070 * k)], 0, 0, 0, flat(RED, .5), 24)
    g.ball(0, -.130 * k, .046 * k, .020 * k, _bra(), 10)
    return g


def _snail(h=.30):
    """the snail of patience: luck comes, slowly"""
    k, g = h / .30, G('patience snail')
    go, body = metal('#f0b83c', .22, 0., .15, .7), flat('#f0d8a8', .3, .5)
    g.tube([(-.17 * k, 0, .022 * k), (-.05 * k, 0, .030 * k), (.09 * k, 0, .034 * k), (.135 * k, 0, .085 * k), (.150 * k, 0, .130 * k)], [.012 * k, .034 * k, .036 * k, .032 * k, .036 * k], body, 12)
    pts, rr = [], []
    for i in range(44):                                                # the shell, a spiral
        a, q = i * .36, (.105 * (1 - i / 48)) * k
        pts.append((-.03 * k + q * math.cos(a - 1.4) * .9, -.028 * k * i / 44, .135 * k + q * math.sin(a - 1.4)))
        rr.append(.040 * k * (1 - i / 60))
    g.tube(pts, rr, go, 8)
    for s in (0, 1):
        g.tube([(.150 * k, -.01 - s * .012, .150 * k), ((.140 + s * .045) * k, -.012 - s * .012, .205 * k)], .0055 * k, body, 5)
        g.ball((.140 + s * .045) * k, -.014 - s * .012, .212 * k, .012 * k, _dark(), 8)
    g.tube([(.160 * k, -.034 * k, .118 * k), (.172 * k, -.034 * k, .108 * k), (.182 * k, -.028 * k, .116 * k)], .005 * k, flat('#b02028'), 5)
    g.tube([(.118 * k, -.030 * k, .072 * k), (.150 * k, -.036 * k, .064 * k), (.165 * k, -.02 * k, .076 * k)], .014 * k, flat(RED, .5), 7)
    return g


def _dumpling(h=.26):
    """the rich dumpling: a round fellow with a pleated top and a gold coin for a belly"""
    k, g = h / .26, G('rich dumpling')
    m = flat('#fff0d8', .35, .5)
    g.lathe([(.08 * k, 0), (.125 * k, .02 * k), (.140 * k, .08 * k), (.110 * k, .145 * k), (.045 * k, .185 * k), (.030 * k, .20 * k), (.045 * k, .225 * k), (0, .215 * k)], 0, 0, 0, m, 26)
    for i in range(11):
        a = math.pi + math.pi * i / 10
        g.tube([(.040 * k * math.cos(a), .040 * k * math.sin(a), .190 * k), (.095 * k * math.cos(a + .1), .095 * k * math.sin(a + .1), .160 * k), (.128 * k * math.cos(a + .16), .128 * k * math.sin(a + .16), .120 * k)], [.009 * k, .008 * k, .002 * k], flat('#ecd4b0', .4), 5)
    g.lathe([(0, -.012), (.042 * k, -.010), (.048 * k, 0)], 0, -.130 * k, .055 * k, metal('#f0b83c', .2, 0., .1, .7), 18, 'y')
    g.box(-.012 * k, .012 * k, -.130 * k - .015, -.130 * k - .012, .043 * k, .067 * k, flat('#8a5a18'))
    for s in (-1, 1):
        g.lathe([(0, -.004), (.011 * k, -.003)], s * .042 * k, -.127 * k, .118 * k, _dark(), 9, 'y')
        g.lathe([(0, -.004), (.014 * k, -.003)], s * .074 * k, -.116 * k, .100 * k, flat('#f0a090'), 9, 'y')
    g.tube([(-.018 * k, -.133 * k, .103 * k), (0, -.136 * k, .096 * k), (.018 * k, -.133 * k, .103 * k)], .0045 * k, flat('#b02028'), 5)
    return g


def lucky(K, u, z=.92, kind='radish', y=None, h=.40, name='lucky'):
    """lucky figure of the house, h metres high, on anything z metres high: radish (nods), snail (LUCK COMES. SLOWLY.), dumpling (bows its thanks). Good on a till or a shelf"""
    x, d = X(u), D(y) if y is not None else -.22
    g = G('cushion')
    g.lathe([(h * .40, 0), (h * .45, h * .05), (h * .42, h * .10), (0, h * .115)], x, d, z, cloth('#a8202c'), 22)
    g.lathe([(h * .452, h * .035), (h * .462, h * .05), (h * .452, h * .065)], x, d, z, _bra(), 22)
    g.build()
    o = {'radish': _radish, 'snail': _snail, 'dumpling': _dumpling}[kind](h * .88).build([(x, d, z + h * .11)])

    def pose(i):
        for q in o:
            q.rotation_euler = ((.0, .10, .19, .10)[i] if kind != 'radish' else 0, (0, .13, 0, -.13)[i] if kind == 'radish' else 0, 0)
    pose(0)
    if name:
        K.anim(name, geo.bounds(o, 2.5), 4, 4, pose, **({} if kind == 'radish' else dict(wait=[3, 8], runs=1)))


def lucky_shelf(K, u, y, w=1.15, kinds=('radish',), words='LUCK COMES. SLOWLY.', power=9, name='lucky'):
    """little red shelf with a carved canopy: lucky figures, a pyramid of oranges, incense that smokes, a red lamp. y = its board; 32 u wide, 26 high"""
    g, x, z, m, go = G('lucky shelf'), X(u), Z(y), paint('#b0242c', .3, .15, .25, coat=.3), _bra()
    x0, x1, dp, H = x - w / 2, x + w / 2, .34, .78
    g.box(x0, x1, -dp, 0, z - .05, z, m)
    g.box(x0 - .01, x1 + .01, -dp - .012, -dp, z - .055, z + .008, go)
    g.prism([(-dp + .02, z - .05), (0, z - .22), (0, z - .05)], x0 + .08, x0 + .12, m)
    g.prism([(-dp + .02, z - .05), (0, z - .22), (0, z - .05)], x1 - .12, x1 - .08, m)
    g.box(x0 + .02, x1 - .02, -.03, 0, z, z + H, flat('#7a1820', .5))
    for a in (x0 + .02, x1 - .07):
        g.box(a, a + .05, -dp + .02, -dp + .07, z, z + H, m)
    n = 12                                                             # canopy with upturned ends
    for k in range(n):
        t0, t1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n
        f = lambda t: z + H + .10 * abs(t) ** 3
        a, b = x + t0 * (w / 2 + .13), x + t1 * (w / 2 + .13)
        g.poly([(a, -dp - .08, f(t0)), (b, -dp - .08, f(t1)), (b, 0, f(t1) + .16), (a, 0, f(t0) + .16)], flat('#2f6a4c', .4))
        g.poly([(a, -dp - .085, f(t0) - .035), (b, -dp - .085, f(t1) - .035), (b, -dp - .085, f(t1) + .01), (a, -dp - .085, f(t0) + .01)], go)
        g.poly([(a, -dp + .02, z + H - .12), (b, -dp + .02, z + H - .12), (b, -dp + .02, f(t1)), (a, -dp + .02, f(t0))], m)
    if words:
        _word(words, x, z + H - .045, .085, '#ffd878', -dp + .016, BEBAS, w=w * .84)
    ox = x1 - .24                                                      # oranges
    _plate(g, ox, -.18, z, .13, '#efe8da')
    for a, b, c in ((-.055, -.03, 0), (.055, -.03, 0), (0, .06, 0), (0, 0, .075)):
        g.ball(ox + a, -.18 + b, z + .062 + c, .050, flat('#f08a20', .4), 12)
    g.poly([(ox, -.19, z + .185), (ox + .05, -.20, z + .20), (ox + .02, -.20, z + .178)], flat('#4aa040'))
    ix = x0 + .20                                                      # incense
    g.lathe([(.05, 0), (.065, .03), (.055, .075), (.048, .075), (0, .06)], ix, -.18, z, go, 14)
    for a in (-.022, 0, .024):
        g.tube([(ix + a * .5, -.18, z + .06), (ix + a * 1.6, -.18, z + .25)], .0045, flat('#8a4a2c'), 4)
        g.ball(ix + a * 1.6, -.18, z + .255, .008, emit('#ff6a30', 9, 3.4), 6)
    g.build()
    for k, q in enumerate(kinds):
        lucky(K, U(x - .02 + (k - (len(kinds) - 1) / 2) * .30), z, q, None, .40 if len(kinds) == 1 else .30, name and (name if k == 0 else f'{name}{k}'))
    if name:
        K.add_ambient('smoke', U(ix), SY(z + .28, -.18), rate=.35)
    if power:
        light('AREA', (x, -dp - .30, z + H * .85), power, '#ffb070', w * .8, (math.radians(50), 0, 0), .15)


def noodle_rack(K, u, y=None, w=1.15, h=1.85, tiers=2, flour=True):
    """wooden frame with curtains of fresh noodles drying on poles, a tray of flour below; 34 u wide"""
    g, x, dp, r = G('noodle rack'), X(u), .50, R()
    d, wd = _front(y, dp), wood('#b8844a', .5, .6, .5)
    x0, x1 = x - w / 2, x + w / 2
    for a in (x0, x1 - .05):
        for b in (d, d + dp - .05):
            g.box(a, a + .05, b, b + .05, 0, h, wd)
        g.box(a, a + .05, d + .05, d + dp - .05, .30, .35, wd)
        g.box(a, a + .05, d + .05, d + dp - .05, h - .05, h, wd)
    g.box(x0 + .05, x1 - .05, d + .01, d + dp - .01, .30, .335, wd)
    H = (h - .42) / tiers
    for j in range(tiers):
        zt = h - .06 - H * j
        for b in ((d + .10, d + .30) if j % 2 == 0 else (d + .06, d + .26)):
            g.tube([(x0 + .02, b, zt), (x1 - .02, b, zt)], .014, flat('#e0b870', .5), 7)
            a, L0 = x0 + .08, H * .74
            while a < x1 - .08:
                if r.random() < .05:
                    a += .035                                          # a gap: somebody was hungry
                    L0 = H * r.uniform(.62, .80)
                L, e, t = L0 * r.uniform(.94, 1.05), r.uniform(-.012, .012), flat(r.choice(['#ffe49a', '#f4cf74', '#ffeeb8', '#ecc060']), .6)
                for s in (-1, 1):
                    y_ = b + s * r.uniform(.012, .020)
                    g.poly([(a, y_, zt + .012), (a + .013, y_, zt + .012), (a + .013 + e, y_ + s * .006, zt - L * .5), (a + .013 + e * .3, y_ + s * .010, zt - L), (a + e * .3, y_ + s * .010, zt - L), (a + e, y_ + s * .006, zt - L * .5)][::s], t)
                g.box(a, a + .013, b - .02, b + .02, zt + .012, zt + .020, t)
                a += .0165
    if flour:
        g.lathe([(.15, 0), (.21, .09), (.20, .09), (0, .05)], x - .18, d + .24, .335, flat('#e8e0d0', .5), 20)
        g.lathe([(.19, .085), (.10, .13), (0, .15)], x - .18, d + .24, .335, flat('#fffaf0', .95), 18)
        g.tube([(x + .10, d + .20, .37), (x + .44, d + .26, .37)], .030, flat('#d8a860', .5), 10)
    g.build()


@_art
def _sackprint(rows, bg='#d8c49a', fg='#a8302a', w=170, h=200):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    art2d._pic(d, 'boat', w * .30, 2, w * .70, h * .34, fg, fg)
    line(d, rows[0], ALFA, h * .40, h * .30, fg, w)
    d.rectangle((w * .06, h * .76, w * .94, h * .98), fill=fg)
    line(d, rows[1], BEBAS, h * .22, h * .755, bg, w)
    return im


def rice_sacks(K, u, y=None, n=3, labels=(('RICE', 'MOON BRAND'), ('FLOUR', 'NO. 1'), ('SALT', 'COARSE')), pet='#d87a30', name='sacks'):
    """slumped sacks at the foot of the wall, one open with a scoop, a cat asleep on the pile that breathes (pet = its colour or None); about 40 u wide"""
    g, x, r = G('sacks'), X(u), R()
    d = _front(y, .50) + .25
    spots = [(-.42, 0, 0), (.12, .02, 0), (-.16, .03, .46), (.62, -.03, 0)][:n if n < 4 else 4]
    cols = ['#d8c49a', '#e8dcc0', '#cdb58a', '#e0d0a8']
    for k, (a, b, z) in enumerate(spots):
        w, h, m, e = .27, .50 if z == 0 else .30, cloth(cols[k % 4]), r.uniform(-.02, .02)
        o = k == len(spots) - 1 and k != 2

        def skin(t, v):
            t *= 2 * math.pi
            q = (.86 + .30 * math.sin(math.pi * min(1, v * 1.05)) ** .7) * (1 if v < .82 or o else 1 - (v - .82) * 3.4)
            c, s = math.cos(t), math.sin(t)
            k4 = (abs(c) ** 3 + abs(s) ** 3) ** (-1 / 3)
            return (x + a + e + w * q * c * k4, d + b + .19 * q * s * k4 + .008 * math.sin(t * 5 + v * 6), z + h * v)
        g.sheet(skin, 26, 7, m)
        if o:
            g.lathe([(w * .84, h - .05), (w * .4, h - .01), (0, h + .03)], x + a + e, d + b, z, flat('#fffaf0', .9), 16)
            g.lathe([(.05, 0), (.06, .10), (.05, .10), (0, .01)], x + a + .06, d + b - .02, z + h, _ste(), 12)
            g.tube([(x + a + .10, d + b - .02, z + h + .05), (x + a + .22, d + b - .04, z + h + .13)], .012, _ste(), 6)
        else:
            g.lathe([(.05, h - .03), (.035, h + .02), (.09, h + .07), (.06, h + .07)], x + a + e, d + b, z, m, 14)
            g.lathe([(.042, h + .0), (.046, h + .012), (.042, h + .024)], x + a + e, d + b, z, flat(RED), 12)
        if z == 0:
            _pic(_sackprint(labels[k % len(labels)]), x + a + e, z + h * .50, .42, .44, y=d + b - .245, rough=.95, fade=.10)
    g.build()
    if pet:
        _sleeping_cat(K, x - .16 if n > 2 else x - .42, d - .10, .73 if n > 2 else .50, pet, name and name + '_cat')


@_art
def _cat_art(c, t=0., ear=0, w=230, h=140):
    """a cat curled up asleep, drawn; t 0..1 = breath"""
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda *a: [int(v * 2) for v in a]
    dk, lt = shade(c, -.32), core.hexmix(c, '#fff4e4', .72)
    top = 26 - 7 * t
    d.ellipse(P(46, top, 214, 136), fill=c, outline=INK, width=9)
    d.rectangle(P(80, 118, 200, 136), fill=c)
    d.line(P(80, 134, 198, 134), fill=INK, width=9)
    for k, a in enumerate((92, 118, 144, 168)):                        # stripes
        d.line(P(a, top + 9 + abs(k - 1.4) * 4, a + 5, top + 34 + abs(k - 1.4) * 4), fill=dk, width=16)
    d.arc(P(136, 62, 206, 132), 170, 330, fill=dk, width=8)             # haunch
    pts = [(204, 96), (214, 118), (190, 128), (150, 127), (112, 125)]  # tail round the front
    for q, o in ((13, INK), (9, c)):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            for i in range(13):
                x, y = xa + (xb - xa) * i / 12, ya + (yb - ya) * i / 12
                d.ellipse(P(x - q, y - q, x + q, y + q), fill=o)
    d.ellipse(P(100, 116, 122, 134), fill=lt)
    hy = 84 - 3 * t
    for s, x in ((-1, 34), (1, 84)):                                   # ears
        e = 8 if ear and s > 0 else 0
        d.polygon(P(x - 15, hy - 22, x + s * 8 + e, hy - 58 + e, x + 16, hy - 24), fill=c, outline=INK)
        d.line(P(x - 15, hy - 22, x + s * 8 + e, hy - 58 + e, x + 16, hy - 24), fill=INK, width=9)
        d.polygon(P(x - 6, hy - 26, x + s * 6 + e, hy - 46 + e, x + 8, hy - 27), fill='#e8a0a0')
    d.ellipse(P(14, hy - 34, 104, hy + 44), fill=c, outline=INK, width=9)
    for x in (48, 59, 70):
        d.line(P(x, hy - 31, 59 + (x - 59) * .5, hy - 14), fill=dk, width=9)
    d.ellipse(P(36, hy + 8, 82, hy + 38), fill=lt)
    for x in (36, 82):                                                 # closed eyes
        d.arc(P(x - 11, hy - 8, x + 11, hy + 10), 20, 160, fill=INK, width=8)
    d.polygon(P(54, hy + 10, 64, hy + 10, 59, hy + 17), fill='#e07880')
    d.arc(P(48, hy + 12, 59, hy + 24), 20, 150, fill=INK, width=5)
    d.arc(P(59, hy + 12, 70, hy + 24), 30, 160, fill=INK, width=5)
    return im.resize((w, h), Image.LANCZOS)


def _sleeping_cat(K, x, y, z, c='#d87a30', name='cat', k=1., flip=False):
    """a cat curled up asleep at (x, y, z) metres; its flank rises and falls, an ear flicks now and then. 17 u wide"""
    w, h = .62 * k, .62 * k * 140 / 230
    o = [card(_cat_art(c, t, e), x, z + h / 2 - .012, w, h, y=y, glow=.12, flip=flip, rough=.9, name='person cat') for t, e in ((0., 0), (.5, 0), (1., 0), (1., 1))]

    def pose(i):
        for k_, q in enumerate(o):
            q.hide_render = k_ != (0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 3, 2, 1, 0)[i]
    pose(0)
    if name:
        K.anim(name, geo.bounds(o, 1.), 14, 3, pose)


# ================================================================================================= BOOKSHOP
BOOKC = ('#7a2c30', '#2c4a6a', '#2f5a48', '#c89a3c', '#5a3a5a', '#8a5a3a', '#e0d0a8', '#3a3440', '#a8502c', '#4a7a7a', '#b8862c', '#9a3a4a', '#d8c8b0')


def _books(g, x0, x1, z, y, H, dp=.20, cols=BOOKC, full=.93):
    """fills a shelf from x0 to x1 with books: series, single volumes, leaning ones, small piles, gaps. H = clear height of the shelf"""
    r, x, gap = R(), x0, False
    gold = flat('#e8c060', .4)
    while x < x1 - .025:
        t = r.random()
        if t < .045 and x < x1 - .26:                                  # a lying pile
            w, zz = r.uniform(.17, .23), z
            for _ in range(r.randint(2, 5)):
                h = r.uniform(.026, .048)
                if zz + h > z + H - .04:
                    break
                e = r.uniform(0, .025)
                g.box(x + e, x + e + w * r.uniform(.8, 1.), y + r.uniform(0, .02), y + dp, zz, zz + h, flat(r.choice(cols), .6), skip='kb')
                zz += h + .001
            x += w + .02
        elif t > full:
            x += r.uniform(.05, .13)
            gap = True
        else:
            n = r.randint(3, 7) if t < .16 else 1
            c, w, h, e = r.choice(cols), r.uniform(.024, .056), H * r.uniform(.60, .92), r.uniform(0, .025)
            if gap and x < x1 - .14:                                   # leans into the gap
                s = r.uniform(.04, .08)
                g.slab([(x - s, z), (x - s + w, z), (x + w, z + h), (x, z + h - .004)], y + e, y + dp, flat(c, .6))
                x += w + .004
                gap = False
                continue
            for i in range(n):
                if x + w > x1:
                    break
                g.box(x, x + w - .002, y + e, y + dp, z, z + h, flat(c, .6), skip='kb')
                if w > .030:
                    k = r.random() if n == 1 else .3
                    a, b = (.74, .84) if k < .5 else (.60, .82)
                    g.quad(x + .004, x + w - .006, z + h * a, z + h * b, y + e - .002, gold if k < .35 else flat('#efe6d0' if c not in ('#e0d0a8', '#d8c8b0') else '#7a2c30', .6))
                    if k < .3:
                        g.quad(x + .004, x + w - .006, z + h * .12, z + h * .16, y + e - .002, gold)
                x += w


def bookcase(K, u0, u1, y=None, top=3.25, labels=('CRIME', 'THE SEA', 'LOVE, USED', 'MANUALS', 'TRAINS', 'GHOSTS', 'COOKING'), c='#6a4028', shelf=.355, base=.52, tags=('OVERDUE|SINCE 1931',), power=34, open_=()):
    """bookcase up to `top` metres (3.25 = 87 u) in bays about 33 u wide with a brass name plate each, cupboards at the foot, no two shelves alike. open_ = numbers of bays left empty in
    the middle (a niche 1.1 m high for a till, a globe, a cat). Lit from above"""
    g, x0, x1, r, dp = G('bookcase'), X(u0), X(u1), R(), .34
    d = _front(y, dp)
    wd, wd2, dk, go = wood(c, rough=.4, along='z'), wood(shade(c, .06), rough=.4), flat(shade(c, -.62), .9), _bra()
    n = max(1, round((x1 - x0) / 1.18))
    W = (x1 - x0) / n
    g.box(x0, x1, d + dp - .02, d + dp, 0, top, dk)
    g.box(x0 - .02, x1 + .02, d - .05, d + dp, base - .035, base, wd2)
    g.box(x0, x1, d + .02, d + dp - .02, 0, base - .035, dk)
    g.box(x0, x1, d - .02, d + .02, 0, .10, wd)
    g.box(x0 - .02, x1 + .02, d - .02, d + dp, top - .26, top - .02, wd)
    g.box(x0 - .06, x1 + .06, d - .07, d + dp, top - .02, top + .035, wd2)
    g.box(x0 - .09, x1 + .09, d - .10, d + dp, top + .035, top + .075, wd2)
    for i in range(int((x1 - x0) / .10)):                              # teeth under the cornice
        a = x0 + .02 + i * .10
        g.box(a, a + .05, d - .055, d - .02, top - .07, top - .02, wd2)
    for i in range(n + 1):
        a = x0 + W * i
        g.box(max(x0 - .01, a - .035), min(x1 + .01, a + .035), d - .015, d + dp - .02, 0, top - .26, wd)
    ns = int((top - .26 - base) / shelf)
    H = (top - .26 - base) / ns
    tag = [(r.randrange(n), r.randrange(1, max(2, ns - 2))) for _ in tags]
    for i in range(n):
        a, b = x0 + W * i + .036, x0 + W * (i + 1) - .036
        for k in range(2):                                             # cupboard doors
            p, q = a + (b - a) * k / 2 + .008, a + (b - a) * (k + 1) / 2 - .008
            g.box(p, q, d - .012, d + .01, .11, base - .05, wd2)
            g.box(p + .06, q - .06, d - .020, d - .012, .17, base - .11, wd)
            g.ball(q - .035 if k == 0 else p + .035, d - .03, base * .55, .016, go, 7)
        _plaque(g, labels[i % len(labels)], (a + b) / 2, top - .150, min(.92, W * .84), .195, d - .026, '#f0d080', '#2a1410', BEBAS, .84)
        niche = i in open_
        for j in range(ns):
            z = base + H * j
            if niche and z < base + 1.05 - .01:
                continue
            if j:
                g.box(a, b, d + .005, d + dp - .02, z - .024, z, wd2)
            _books(g, a + .004, b - .004, z, d + .03, H - .03, dp - .06, full=.93 if (i + j) % 5 else .80)
        for (ti, tj), t in zip(tag, tags):
            if ti == i and not niche:
                _pic(_note(t, '#f4e8c8', RED, MARKER, 170, 100), (a + b) / 2 + r.uniform(-.2, .2), base + H * tj - .10, .36, .21, y=d - .018, rot=r.uniform(-.06, .06))
    g.build()
    if power:
        light('AREA', ((x0 + x1) / 2, d - .95, top + .15), power * (x1 - x0) / 2.4, '#ffd8a0', x1 - x0, (math.radians(28), 0, 0), .25)
        light('AREA', ((x0 + x1) / 2, d - 1.1, 1.2), power * .35 * (x1 - x0) / 2.4, '#ffe0b8', x1 - x0, (math.radians(80), 0, 0), .8)
    return d


def rolling_ladder(K, u, y=208, top=2.72, d=-.40, rail=None, hat='#d8b070', c='#a8743c'):
    """library ladder leaning on a brass rail (rail = (u0, u1) draws the rail as well) at `top` metres, d metres in front of the wall, wheels at line y; a hat hangs on it. 16 u wide"""
    g, x, r = G('library ladder'), X(u), R()
    y0, wd, go, w = D(y), wood(c, rough=.35, along='z'), _bra(), .27
    if rail:
        a, b = X(rail[0]), X(rail[1])
        g.tube([(a, d + .02, top), (b, d + .02, top)], .020, go, 8)
        for k in range(int((b - a) / 1.1) + 1):
            p = a + .06 + k * (b - a - .12) / max(1, int((b - a) / 1.1))
            g.tube([(p, d + .02, top), (p, d + .12, top + .02), (p, d + .20, top + .02)], .014, go, 6)
        for p in (a, b):
            g.ball(p, d + .02, top, .034, go, 10)
    H = top + .20
    f = lambda z: y0 + (d - .03 - y0) * (z / top)
    for s in (-1, 1):
        g.prism([(f(.08) - .035, .08), (f(.08) + .035, .08), (f(H) + .035, H), (f(H) - .035, H)], x + s * w - .024, x + s * w + .024, wd)
        g.lathe([(0, -.022), (.055, -.022), (.055, .022), (0, .022)], x + s * w, y0, .055, _dark(), 16, 'x')
        g.lathe([(0, -.028), (.018, -.028), (.018, .028), (0, .028)], x + s * w, y0, .055, go, 10, 'x')
        g.tube([(x + s * w, f(top) + .03, top + .05), (x + s * w, d + .05, top + .05), (x + s * w, d + .05, top - .03)], .015, go, 6)
    n = int((top - .15) / .285)
    for k in range(n):
        z = .34 + k * .285
        g.box(x - w, x + w, f(z) - .075, f(z) + .055, z - .024, z, wd)
        g.box(x - w * .8, x + w * .8, f(z) - .078, f(z) - .040, z, z + .003, flat(shade(c, -.35), .8))
    if hat:
        hx, hz, hy = x + w + .015, H - .01, f(H) - .06
        m = flat(hat, .9)
        g.lathe([(.19, -.012), (.195, .0), (.11, .02), (.105, .11), (.07, .135), (0, .115)], hx, hy, hz, m, 22)
        g.lathe([(.112, .022), (.111, .055)], hx, hy, hz, flat('#a8302a', .7), 22)
        g.tube([(hx + .09, hy - .06, hz + .03), (hx + .13, hy - .07, hz + .15)], [.010, .002], flat('#e8dcc0'), 5)
    g.build()


def reading_corner(K, u, y=224, c='#3f6a5a', cat_='#d87a30', lamp='#e8c070', table=True, power=44, flip=False, name='reader'):
    """wing chair with buttons, a cat asleep in it, reading lamp, small round table with books and tea, footstool: about 64 u wide. Its front foot stands at line y"""
    g, x, d0, f = G('reading corner'), X(u), D(y), -1 if flip else 1
    d, m, m2, wd = d0 + .10, cloth(c), cloth(shade(c, -.22)), wood('#4a2c1c', rough=.35)
    cx = x + f * .12
    for a in (-.30, .30):
        for b in (.06, .56):
            g.lathe([(.022, 0), (.035, .14), (.03, .16)], cx + a, d + b, 0, wd, 9)
    g.box(cx - .36, cx + .36, d, d + .66, .15, .36, m)
    g.rbox(cx, d + .27, .355, .56, .56, .13, 0, m2)                     # cushion
    g.sheet(lambda a, b: (cx - .28 + .56 * a, d - .015 + .02 * b, .36 + .13 * b + .012 * math.sin(a * 3.14)), 8, 1, m2)
    P = [(-.33, .48), (.33, .48), (.35, .95), (.31, 1.17), (.18, 1.255), (0, 1.275), (-.18, 1.255), (-.31, 1.17), (-.35, .95)]
    g.slab([(cx + a, b) for a, b in P], d + .52, d + .66, m)
    for i, (a, b) in enumerate([(-.17, .72), (0, .72), (.17, .72), (-.09, .87), (.09, .87), (-.17, 1.02), (0, 1.02), (.17, 1.02)]):
        g.lathe([(0, -.014), (.018, -.010), (.030, 0)], cx + a, d + .518, b, m2, 9, 'y')
    for s in (-1, 1):                                                  # wings and arms
        g.prism([(d + .20, .62), (d + .60, .62), (d + .60, 1.18), (d + .46, 1.18), (d + .28, 1.02)], cx + s * .355 - .045, cx + s * .355 + .045, m)
        g.box(cx + s * .355 - .05, cx + s * .355 + .05, d - .01, d + .58, .16, .60, m)
        g.tube([(cx + s * .355, d - .015, .61), (cx + s * .355, d + .52, .61)], .068, m, 14)
        g.lathe([(0, -.012), (.045, -.010), (.062, 0)], cx + s * .355, d - .016, .61, m2, 14, 'y')
    g.box(cx - .20, cx + .20, d + .505, d + .515, 1.04, 1.24, cloth('#efe6d0'))
    fx = cx - f * .52                                                  # footstool, an open book on it
    g.lathe([(.0, .22), (.16, .22), (.19, .25), (.19, .29), (.16, .325), (0, .335)][::-1][::-1], fx, d - .02, 0, m2, 20)
    for a in (.8, 2.4, 3.9, 5.5):
        g.tube([(fx + .11 * math.cos(a), d - .02 + .11 * math.sin(a), .24), (fx + .15 * math.cos(a), d - .02 + .15 * math.sin(a), 0)], .014, wd, 6)
    for s in (-1, 1):
        g.poly([(fx, d - .10, .345), (fx + s * .13, d - .10, .362), (fx + s * .13, d + .09, .362), (fx, d + .09, .345)][::s], flat('#f4ecd8', .8))
    if table:
        tx, ty = cx + f * .74, d + .30
        g.lathe([(.25, .58), (.26, .60), (.25, .62), (0, .62)], tx, ty, 0, wd, 26)
        g.lathe([(.03, 0), (.035, .2), (.02, .3), (.04, .5), (.06, .58)], tx, ty, .0, wd, 12)
        for a in (.5, 2.6, 4.7):
            g.tube([(tx, ty, .16), (tx + .20 * math.cos(a), ty + .20 * math.sin(a), .02)], .018, wd, 6)
        for i, q in enumerate(('#7a2c30', '#e0d0a8', '#2c4a6a', '#c89a3c')):
            g.rbox(tx - f * .07, ty + .04, .62 + i * .042, .21 - i * .012, .16, .040, .2 * (-1) ** i + i * .05, flat(q, .6))
        _cup(g, tx + f * .13, ty - .08, .625, '#efe8da', .045, .075, '#7a4420')
        _plate(g, tx + f * .13, ty - .08, .62, .075)
        K.add_ambient('steam', U(tx + f * .13), SY(.74, ty - .08), rate=.5)
    if lamp:
        lx, ly = cx + f * .46, d + .78
        go = _bra()
        g.lathe([(.15, 0), (.15, .02), (.04, .05), (.018, .07)], lx, ly, 0, go, 20)
        g.tube([(lx, ly, .05), (lx, ly, 1.62)], .014, go, 7)
        n = 26
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            e = 1.0 if i % 2 else .955
            e2 = .955 if i % 2 else 1.0
            g.poly([(lx + .25 * e * math.cos(a0), ly + .25 * e * math.sin(a0), 1.44), (lx + .25 * e2 * math.cos(a1), ly + .25 * e2 * math.sin(a1), 1.44), (lx + .135 * e2 * math.cos(a1), ly + .135 * e2 * math.sin(a1), 1.76), (lx + .135 * e * math.cos(a0), ly + .135 * e * math.sin(a0), 1.76)], emit(lamp, 1.8, 1.35))
        g.lathe([(.255, 1.435), (.258, 1.45), (.252, 1.46)], lx, ly, 0, flat('#a8302a', .6), 26)
        g.lathe([(0, 1.79), (.02, 1.785), (.012, 1.76)][::-1], lx, ly, 0, go, 8)
        g.tube([(lx - f * .09, ly - .04, 1.44), (lx - f * .09, ly - .04, 1.25)], .004, go, 4)
        g.ball(lx - f * .09, ly - .04, 1.24, .014, go, 6)
        if power:
            light('POINT', (lx, ly - .30, 1.30), power, '#ffc070', .16)
            K.glow(U(lx), SY(1.6, ly), 34, '#ffc880', .16)
    g.build()
    if cat_:
        _sleeping_cat(K, cx - f * .01, d + .16, .475, cat_, name and name + '_cat', .92, flip)


def earth_globe(K, u, y=None, z=0., r=.25, c=('#4a8a98', '#d0a850', '#7a9a4a'), name='globe'):
    """old globe in a brass ring that somebody has just spun: it turns once now and then. z=0 stands on the floor on a wooden tripod (1.05 m high), else on a surface z metres up"""
    g, x = G('globe stand'), X(u)
    go, wd = _bra(), wood('#6a3a22', rough=.35)
    d = (D(y) if y is not None else -r * 1.5 - .05) + (r * 1.1 if y is not None else 0)
    zc = (z + r * 1.55) if z else .78
    if z:
        g.lathe([(r * .62, 0), (r * .60, .02), (r * .16, .06), (r * .10, zc - z - r * 1.10)], x, d, z, wd, 20)
    else:
        for a in (-2.6, -.55, 1.57):
            g.tube([(x + r * 1.12 * math.cos(a), d + r * 1.12 * math.sin(a), zc - .02), (x + r * .85 * math.cos(a), d + r * .85 * math.sin(a), .36), (x + r * 1.15 * math.cos(a), d + r * 1.15 * math.sin(a), 0)], [.022, .018, .024], wd, 8)
        g.lathe([(r * .75, .30), (r * .75, .33), (0, .33)], x, d, 0, wd, 18)
    if not z:
        g.lathe([(r * 1.12, -.018), (r * 1.26, -.018), (r * 1.26, .012), (r * 1.12, .012)], x, d, zc, wd, 30)
    tilt = .41
    pts = [(x + r * 1.09 * math.sin(a + tilt), d - .0, zc + r * 1.09 * math.cos(a + tilt)) for a in (i * math.pi / 15 for i in range(16))]
    g.tube(pts, .013, go, 6)
    for s in (1, -1):
        g.ball(x + s * r * 1.12 * math.sin(tilt), d, zc + s * r * 1.12 * math.cos(tilt), .018, go, 8)
    g.build()
    b = G('globe')
    sea, m1, m2, ice = flat(c[0], .3, .5), flat(c[1], .5), flat(c[2], .5), flat('#efe8d8', .5)
    N, M = 36, 18

    def land(a, t):
        v = math.sin(a * 2 + 1.3 * math.sin(t * 2.1)) * math.cos(t * 1.4) + .62 * math.sin(a * 3.1 - t * 2.6 + 1) + .42 * math.sin(a * 5 + t * 4.4)
        return v
    for i in range(N):
        for j in range(M):
            a0, a1, t0, t1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N, -math.pi / 2 + math.pi * j / M, -math.pi / 2 + math.pi * (j + 1) / M
            Q = lambda a, t: (r * math.cos(t) * math.cos(a), r * math.cos(t) * math.sin(a), r * math.sin(t))
            v, tm = land((a0 + a1) / 2, (t0 + t1) / 2), (t0 + t1) / 2
            m = ice if abs(tm) > 1.32 else sea if v < .42 else m1 if v < .95 else m2
            P = [Q(a0, t0), Q(a1, t0), Q(a1, t1), Q(a0, t1)]
            g_ = P[1:] if j == 0 else P[:3] if j == M - 1 else P
            b.poly(P if 0 < j < M - 1 else ([P[0], P[2], P[3]] if j == 0 else P[:3]), m, True)
    o = b.build([(x, d, zc)])

    def pose(i):
        for q in o:
            q.rotation_mode = 'YXZ'
            q.rotation_euler = (0, tilt, i * 2 * math.pi / 24)
    pose(0)
    if name:
        K.anim(name, (U(x - r) - 1, U(x + r) + 1, SY(zc + r, d) - 1, SY(zc - r, d) + 1), 24, 7, pose, wait=[8, 20], runs=1)


@_art
def _mouse_art(blink=0, w=90, h=90):
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = '#b8a898'
    d.ellipse((40, 70, 140, 176), fill=c, outline=INK, width=7)
    for x in (36, 98):
        d.ellipse((x, 14, x + 48, 62), fill=c, outline=INK, width=7)
        d.ellipse((x + 11, 25, x + 37, 51), fill='#e8a8a8')
    d.ellipse((40, 40, 142, 120), fill=c, outline=INK, width=7)
    for x in (66, 104):
        if blink:
            d.line((x - 2, 78, x + 14, 78), fill=INK, width=6)
        else:
            d.ellipse((x, 68, x + 13, 86), fill=INK)
            d.ellipse((x + 6, 71, x + 11, 77), fill='#ffffff')
    d.ellipse((84, 94, 98, 106), fill='#e07880', outline=INK, width=3)
    for s in (-1, 1):
        for e in (-6, 4):
            d.line((91 + s * 14, 100, 91 + s * 48, 98 + e * 1.6), fill=INK, width=3)
    for x in (56, 104):
        d.ellipse((x, 120, x + 24, 140), fill='#e8c0b0', outline=INK, width=5)
    return im.resize((w, h), Image.LANCZOS)


def card_index(K, u0, u1, y=None, rows=4, first=0, c='#9a6434', open_=(1, 1), mouse=True, top=('pile', 'lamp', 'bell'), power=12, name='mouse'):
    """oak card catalogue, drawers with brass frames and letters (8 u each), one pulled out (open_ = (column, row from the top)) in which a mouse looks up now and then. 1.25 m high"""
    g, x0, x1, dp, r = G('card index'), X(u0), X(u1), .44, R()
    d, wd, wd2, go = _front(y, dp), wood(c, rough=.38), wood(shade(c, .10), rough=.38), _bra()
    n = max(2, round((x1 - x0 - .08) / .29))
    W, H, zb = (x1 - x0 - .08) / n, .225, .30
    h = zb + H * rows + .03
    g.box(x0, x1, d + .02, d + dp, zb - .03, h, wd)
    g.box(x0 - .03, x1 + .03, d - .03, d + dp, h, h + .04, wd2)
    g.box(x0, x1, d + .04, d + dp, .16, .20, wd)
    for a in (x0, x1 - .06):
        for b in (d + .03, d + dp - .06):
            g.box(a, a + .06, b, b + .06, 0, zb - .03, wd)
    L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for i in range(n):
        for j in range(rows):
            a, b = x0 + .04 + W * i + .012, x0 + .04 + W * (i + 1) - .012
            z = zb + H * (rows - 1 - j) + .012
            t, out = L[(first + j * n + i) % 26], 0.
            if open_ and (i, j) == tuple(open_):
                out, t = .34, 'M' if mouse else t
                for q in (a + .012, b - .024):
                    g.box(q, q + .012, d - out + .02, d + .02, z, z + H * .62, wd)
                g.box(a, b, d - out + .02, d + .02, z, z + .014, wd)
                for q in range(9):
                    yy = d - out + .05 + q * .032
                    if mouse and q in (2, 3, 4):
                        continue
                    g.quad(a + .03, b - .03, z + .014, z + H * (.70 + .10 * (q % 3 == 0)), yy, flat(('#f4ecd8', '#f4ecd8', '#f0d890')[q % 3], .8))
                g.box(a, b, d + .021, d + .03, z, z + H - .024, _dark())
            g.box(a, b, d - out - .012, d - out + .02, z, z + H - .024, wd2)
            g.box((a + b) / 2 - .075, (a + b) / 2 + .075, d - out - .020, d - out - .012, z + .072, z + .178, go)
            g.box((a + b) / 2 - .062, (a + b) / 2 + .062, d - out - .024, d - out - .018, z + .082, z + .168, flat('#f8f0dc', .7))
            _word(t, (a + b) / 2, z + .125, .072, INK, d - out - .025, ALFA)
            g.lathe([(.020, 0), (.018, -.022), (0, -.026)], (a + b) / 2, d - out - .012, z + .038, go, 9, 'y')
    if 'pile' in top:
        for i in range(5):
            g.rbox(x0 + .24, d + .22, h + .04 + i * .040, .26 - .014 * i, .18, .038, r.uniform(-.3, .3), flat(r.choice(BOOKC), .6))
    if 'bell' in top and x1 - x0 > .9:
        g.lathe([(.055, 0), (.050, .012), (.045, .03), (.028, .048), (0, .054)], (x0 + x1) / 2, d + .12, h + .04, go, 14)
        g.ball((x0 + x1) / 2, d + .12, h + .10, .010, go, 6)
    if 'lamp' in top:
        lx = x1 - .22
        g.lathe([(.085, 0), (.080, .015), (.018, .03), (.012, .22)], lx, d + .20, h + .04, go, 14)
        g.tube([(lx - .15, d + .12, h + .27), (lx + .15, d + .12, h + .27)], .055, emit('#3aa868', 1.6, 1.0), 12)
        g.tube([(lx - .16, d + .12, h + .27), (lx + .16, d + .12, h + .27)], .020, go, 7)
        if power:
            light('AREA', (lx, d + .02, h + .20), power, '#ffe0a0', .3, (math.radians(-20), 0, 0), .1)
    g.build()
    if mouse and open_:
        a = x0 + .04 + W * (open_[0] + .5)
        z = zb + H * (rows - 1 - open_[1]) + .012
        o = [_pic(_mouse_art(b), a, 0, .17, .17, y=d - .34 + .115, glow=.15, rough=.9) for b in (0, 1)]

        def pose(i):
            for k, q in enumerate(o):
                q.location.z = z + (.05, .12, .20, .235, .235, .235, .235, .12)[i]
                q.hide_render = k != (1 if i == 5 else 0)
        pose(4)
        if name:
            pose_ = lambda i: pose((i + 4) % 8)
            K.anim(name, (U(a - .12), U(a + .12), SY(z + .34, d - .23), SY(z + H * .60, d - .34)), 8, 4, pose_, wait=[2, 7], runs=1)


def rare_books(K, u, y=None, w=1.35, h=1.95, sign='RARE', note='ASK.|THEN ASK AGAIN.', c='#4a2a1c', power=30):
    """glass case of rare books, lit inside, with a lock: a great open folio, a jewelled binding, the smallest book on the largest cushion; 38 u wide, 53 high"""
    g, x, dp, r = G('rare books'), X(u), .46, R()
    d, wd, go = _front(y, dp), wood(c, rough=.3, along='z'), _bra()
    x0, x1, zb = x - w / 2, x + w / 2, .62
    g.box(x0, x1, d + .02, d + dp, .06, zb, wd)
    g.box(x0 + .03, x1 - .03, d + .05, d + dp, 0, .06, _dark())
    g.box(x0 - .03, x1 + .03, d - .02, d + dp, zb - .03, zb, wd)
    for k in range(3):
        a = x0 + .04 + k * (w - .08) / 3
        g.box(a + .01, a + (w - .08) / 3 - .01, d, d + .02, .12, zb - .08, wood(shade(c, .08), rough=.3))
        g.lathe([(.020, 0), (.018, -.02), (0, -.024)], a + (w - .08) / 6, d, zb * .5, go, 9, 'y')
    g.box(x0, x1, d + dp - .03, d + dp, zb, h, cloth('#7a1c2c'))
    for a in (x0, x1 - .05, x - .025):
        g.box(a, a + .05, d, d + .04, zb, h, wd)
    for a in (x0, x1 - .03):
        g.box(a, a + .03, d + .04, d + dp, zb, h, wd)
    g.box(x0 - .03, x1 + .03, d - .03, d + dp, h, h + .06, wd)
    g.prism([(d - .02, h + .06), (d + dp, h + .06), (d + dp, h + .10), (d + .02, h + .30), (d - .02, h + .30)], x - .42, x + .42, wd)
    _word(sign, x, h + .18, .16, '#e8c060', d - .022, PLAY)
    zs = (zb + .01, zb + (h - zb) * .52)
    g.box(x0 + .03, x1 - .03, d + .08, d + dp - .03, zs[1] - .02, zs[1], glass('#d8f0e8', .2, .03, 0.))
    # below: the folio on a stand, and a pile
    a = x - w * .22
    for s in (-1, 1):
        g.sheet(lambda q, v: (a + s * q * .24, d + .14 + .14 * v, zs[0] + .10 + .26 * v + .035 * math.sin(q * 3.1)), 6, 1, flat('#f6ecd0', .8))
        for i in range(6):
            zz = zs[0] + .15 + i * .035
            g.box(a + s * .115 - .080, a + s * .115 + (.080 if i % 3 else .03), d + .125 + .14 * (zz - zs[0] - .10) / .26, d + .13 + .14 * (zz - zs[0] - .10) / .26, zz, zz + .012, flat('#5a4a44'))
    g.box(a - .20, a - .15, d + .115, d + .12, zs[0] + .30, zs[0] + .36, flat(RED))
    g.box(a - .27, a + .27, d + .12, d + .34, zs[0], zs[0] + .09, wd)
    a = x + w * .24
    for i, (q, e) in enumerate((('#2f5a48', .30), ('#7a2c30', .27), ('#2c4a6a', .24))):
        g.box(a - e / 2, a + e / 2, d + .12, d + .32, zs[0] + i * .062, zs[0] + .058 + i * .062, flat(q, .4, .5))
        for t in (-.3, .3):
            g.box(a + e * t - .008, a + e * t + .008, d + .117, d + .32, zs[0] + i * .062, zs[0] + .058 + i * .062, go)
    # above: jewelled binding, the smallest book
    a = x - w * .22
    g.box(a - .13, a + .13, d + .20, d + .24, zs[1] + .02, zs[1] + .36, flat('#7a1c2c' if c != '#7a1c2c' else '#28406a', .3, .6))
    for p, q in ((-.10, .05), (.10, .05), (-.10, .33), (.10, .33)):
        g.ball(a + p, d + .195, zs[1] + q, .020, go, 8)
    g.lathe([(0, -.03), (.045, -.022), (.055, 0)], a, d + .20, zs[1] + .19, flat('#38b0a0', .08, .9), 6, 'y')
    g.ring(a, 0, zs[1] + .19, .06, .085, d + .185, d + .20, go, 20)
    a = x + w * .24
    g.lathe([(.12, 0), (.16, .05), (.155, .10), (.10, .13), (0, .115)], a, d + .22, zs[1], cloth('#28406a'), 20)
    for t in range(4):
        g.ball(a + .155 * math.cos(t * 1.57 + .8), d + .22 + .155 * math.sin(t * 1.57 + .8), zs[1] + .05, .020, go, 7)
    g.box(a - .024, a + .024, d + .20, d + .235, zs[1] + .125, zs[1] + .19, flat('#e8c060', .3, .6))
    for k in (0, 1):
        a, b = x0 + .05 + k * (w / 2 - .025), x - .025 + k * (w / 2 - .025)
        g.quad(a, b, zb, h, d + .02, glass('#eef8f8', .12, .02, .05))
    g.box(x - .045, x + .045, d - .045, d - .005, 1.17, 1.27, go)       # padlock
    g.tube([(x - .028, d - .02, 1.27), (x - .028, d - .02, 1.32), (x + .028, d - .02, 1.32), (x + .028, d - .02, 1.27)], .009, _ste(), 6)
    g.box(x - .006, x + .006, d - .048, d - .045, 1.20, 1.235, _dark())
    g.build()
    if note:
        _pic(_note(note, '#f4ecd8', RED, MARKER, 220, 120), x + w * .25, h - .19, .44, .24, y=d + .012, rot=.04, glow=.15)
    if power:
        light('AREA', (x, d + .10, h - .04), power, '#ffe4b4', w * .85, (math.radians(12), 0, 0), .12)
        light('AREA', (x, d + .07, zs[1] - .05), power * .45, '#ffe4b4', w * .85, (math.radians(24), 0, 0), .10)


def book_piles(K, u0, u1, y=None, tall=1.05, sign='SORTED|BY MOOD', cup=True, seed=None):
    """leaning piles of books at the foot of the wall, no two alike, one with a cup and one held up by its neighbour; 7 u a pile"""
    r = R() if seed is None else random.Random(seed)
    g, x0, x1 = G('book piles'), X(u0), X(u1)
    d = _front(y, .30) + .15
    x, k, n = x0 + .12, 0, max(1, int((x1 - x0) / .27))
    best = r.randrange(n)
    while x < x1 - .08:
        H, z, lx, sway = tall * (r.uniform(.30, 1.) if k != best else 1.), 0., 0., r.uniform(-.020, .020)
        yy, c0 = d + r.uniform(-.06, .06), None
        while z < H:
            w, h, dp = r.uniform(.17, .26), r.uniform(.022, .060), r.uniform(.14, .19)
            c = r.choice([q for q in BOOKC if q != c0])
            c0 = c
            a = r.uniform(-.28, .28)
            g.rbox(x + lx, yy, z, w, dp, h - .002, a, flat(c, .6))
            if h > .03 and c not in ('#e0d0a8', '#d8c8b0'):             # pages at the side, title on the spine
                g.rbox(x + lx, yy + .003, z + .006, w + .004, dp - .02, h - .014, a, flat('#f0e6cc', .9))
            z += h
            lx += sway + r.uniform(-.008, .008)
        if cup and k == (best + 1) % n:
            _cup(g, x + lx, yy, z, '#5a8aa8', .045, .085, '#4a2418')
        if sign and k == best:
            _pic(_note(sign, '#f4ecd8', RED, MARKER, 150, 100), x + lx * .5, z * .55, .30, .20, y=yy - .115, rot=.06)
        x += r.uniform(.25, .33)
        k += 1
    g.build()


def atlas_cat(K, u, y=None, z=0., n=5, c='#3a3440', name='atlascat'):
    """a cat asleep on a pile of big atlases, a bookmark ribbon hanging out; 22 u wide. z=0: the pile stands on the floor"""
    g, x, r = G('atlases'), X(u), R()
    d = _front(y, .52) + .26
    zz = z
    for i in range(n):
        h, w = r.uniform(.060, .085), r.uniform(.60, .74)
        a = r.uniform(-.07, .07)
        q = ('#2c4a6a', '#7a2c30', '#2f5a48', '#c89a3c', '#5a3a5a', '#a8502c')[(i * 5 + int(u)) % 6]
        g.rbox(x, d, zz, w, .46, h - .003, a, flat(q, .5))
        g.rbox(x, d + .004, zz + .010, w + .006, .42, h - .022, a, flat('#f0e6cc', .9))
        g.rbox(x, d - .001, zz, w * .5, .462, h - .003, a, flat(shade(q, .22), .5))
        zz += h
    g.tube([(x + .14, d - .23, z + .22), (x + .15, d - .245, z + .12), (x + .13, d - .25, z + .03)], [.012, .012, .002], flat(RED), 4)
    g.build()
    _sleeping_cat(K, x - .02, d - .06, zz - .012, c, name)


@_art
def _map_art(w, h, title, pins, seed=3):
    """the old town of Bellwether: harbour, canal, tram lines, and what the draughtsman thought of it"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#e8d4a4')
    d = ImageDraw.Draw(im)
    coast = [(0, h * .74), (w * .10, h * .70), (w * .22, h * .78), (w * .34, h * .72), (w * .46, h * .80), (w * .58, h * .70), (w * .70, h * .76), (w * .84, h * .62), (w, h * .60)]
    d.polygon(coast + [(w, h), (0, h)], fill='#7ab0a8')
    d.line(coast, fill='#4a3a34', width=4)
    for k in range(3):
        d.line([(x, y + 9 + k * 8) for x, y in coast], fill='#a8ccc0', width=2)
    d.line([(w * .60, h * .72), (w * .56, h * .50), (w * .66, h * .34), (w * .62, 0)], fill='#7ab0a8', width=int(h * .045))
    for i in range(int(w / 15)):                                       # blocks of houses
        for j in range(int(h * .66 / 13)):
            x, y = 8 + i * 15 + (j % 2) * 3, 10 + j * 13 + (i % 3) * 2
            if y > h * .60 or abs(x - w * (.60 - .1 * math.sin(y / h * 5))) < 16 or r.random() < .16 or (y < h * .24 and w * .22 < x < w * .80):
                continue
            d.rectangle((x, y, x + r.randint(7, 11), y + r.randint(5, 8)), fill=r.choice(['#c8804a', '#b8683c', '#a88a5a', '#d09a5c']), outline='#6a4a38')
    d.line([(0, h * .46), (w * .30, h * .44), (w * .52, h * .52), (w * .80, h * .42), (w, h * .44)], fill='#a8302a', width=4)
    for k in range(5):
        x = w * (.12 + k * .06)
        d.rectangle((x, h * .72, x + 7, h * .84), fill='#8a5a3a', outline='#4a3a34')
    t = [(w * (.64 + .034 * k), h * (.885 - .035 * abs(math.sin(k * 1.35)))) for k in range(9)]     # the sea serpent
    d.line(t, fill='#2f6a5a', width=9)
    d.ellipse((w * .62, h * .84, w * .665, h * .90), fill='#2f6a5a')
    d.line((w * .605, h * .88, w * .625, h * .875), fill=RED, width=3)
    _at(d, 'HERE BE TAXES', RYE, h * .085, w * .80, h * .955, '#2a4a48', w * .36)
    d.rectangle((w * .22, h * .035, w * .80, h * .225), fill='#f4e6c0', outline='#4a3a34', width=3)
    _at(d, title, RYE, h * .16, w * .51, h * .13, '#6a2420', w * .53)
    cx, cy, q = w * .90, h * .16, h * .105                              # compass
    for k in range(8):
        a = k * math.pi / 4
        s = q if k % 2 == 0 else q * .55
        d.polygon([(cx + s * math.sin(a), cy - s * math.cos(a)), (cx + q * .2 * math.sin(a + .8), cy - q * .2 * math.cos(a + .8)), (cx, cy), (cx + q * .2 * math.sin(a - .8), cy - q * .2 * math.cos(a - .8))], fill='#6a2420' if k == 0 else '#4a3a34')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    b = ImageDraw.Draw(ov)
    for k in range(1, 4):                                              # folds and a tea ring
        b.line((w * k / 4, 0, w * k / 4, h), fill=(90, 60, 40, 70), width=3)
    b.line((0, h / 2, w, h / 2), fill=(90, 60, 40, 70), width=3)
    b.ellipse((w * .05, h * .50, w * .05 + h * .2, h * .70), outline=(120, 70, 30, 120), width=5)
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    for px, py in pins:
        d.ellipse((w * px - 7, h * py - 7, w * px + 7, h * py + 7), fill=RED, outline=INK, width=2)
    d.rectangle((0, 0, w - 1, h - 1), outline='#6a4a30', width=6)
    return im


def old_map(K, u0, u1, y0, y1, title='BELLWETHER', pins=(), frame='#6a4028'):
    """framed map of the old town with harbour, canal, tram line and sea serpent; pins = [(0..1 across, 0..1 down)] red dots"""
    g, x0, x1, z0, z1 = G('map frame'), X(u0), X(u1), Z(y1), Z(y0)
    m = wood(frame, rough=.35)
    for a, b, c, e in ((x0 - .05, x0, z0 - .05, z1 + .05), (x1, x1 + .05, z0 - .05, z1 + .05), (x0, x1, z0 - .05, z0), (x0, x1, z1, z1 + .05)):
        g.box(a, b, -.05, 0, c, e, m)
    g.build()
    _pic(_map_art(int((x1 - x0) * 170), int((z1 - z0) * 170), title, tuple(pins)), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=-.02, rough=.7)


def model_ship(K, u, z=.92, y=None, w=.66, hull='#a8302a', name=None):
    """model of a three-masted ship on a stand, w metres long (.66 = 18 u); name = it rocks a very little, as if remembering"""
    x, d = X(u), D(y) if y is not None else -.20
    g, wd, go, sail = G('ship stand'), wood('#5a3420', rough=.35), _bra(), cloth('#f4ecd8')
    for s in (-1, 1):
        g.box(x + s * w * .20 - .012, x + s * w * .20 + .012, d - .05, d + .05, z, z + .06, wd)
    g.box(x - w * .32, x + w * .32, d - .06, d + .06, z, z + .018, wd)
    g.build()
    q = G('ship')
    k = w / .66

    def hull_(a, v):
        t = -1 + 2 * a
        b = (1 - abs(t) ** 2.6) * .058 * k + .002
        zt = (.085 + .045 * t * t) * k
        return (t * w * .42 + .02 * v * (1 if t > 0 else -.4) * k, -b * math.sin(v * math.pi / 2) ** .7, .012 * k + (zt - .012 * k) * v)
    q.sheet(hull_, 20, 5, flat(hull, .4))
    q.sheet(lambda a, v: (hull_(a, 1)[0], hull_(a, 1)[1] - .003, hull_(a, 1)[2] - .026 * k + .012 * k * v), 20, 1, flat('#f0d890', .4))
    q.poly([hull_(i / 14, 1) for i in range(15)] + [(w * .42, 0, .13 * k), (-w * .42, 0, .13 * k)], wd)
    for i, (a, h) in enumerate(((-.24, .40), (.0, .50), (.23, .42))):
        q.tube([(a * w, 0, .09 * k), (a * w, 0, h * k)], .006 * k, wd, 5)
        n = 3 if i != 0 else 2
        for j in range(n):
            zt, b = (h - .02 - j * .125) * k, (.055 + .022 * j) * k
            q.tube([(a * w - b, -.005, zt), (a * w + b, -.005, zt)], .004 * k, wd, 4)
            q.sheet(lambda e, v: (a * w + (-b + 2 * b * e) * (1 + .12 * v), -.010 - .035 * k * math.sin(v * 3.1) , zt - .10 * k * v), 6, 5, sail)
        q.poly([(a * w, 0, h * k + .03 * k), (a * w + .05 * k, 0, h * k + .02 * k), (a * w, 0, h * k + .008 * k)], flat(RED))
    q.tube([(w * .40, 0, .13 * k), (w * .56, 0, .19 * k)], .005 * k, wd, 5)
    q.poly([(w * .52, -.004, .18 * k), (w * .26, -.004, .36 * k), (w * .30, -.004, .16 * k)], sail)
    for a, b in ((-.24, .0), (.0, .23)):
        q.tube([(a * w, 0, .40 * k), (b * w, 0, .46 * k)], .0025, _dark(), 4)
    o = q.build([(x, d, z + .02)])
    if name:
        def pose(i):
            for e in o:
                e.rotation_euler = (0, (0, .03, 0, -.03)[i], 0)
        K.anim(name, geo.bounds(o, 1.5), 4, 2, pose, wait=[3, 7], runs=2)


def magazines(K, u0, u1, y=None, h=1.55, sign='10¢ EACH', titles=(None,), c='#8a5a34', wire=False):
    """tiered magazine rack with covers overlapping, one of them upside down; sign on top. 7 u a cover, four tiers"""
    g, x0, x1, r, dp = G('magazine rack'), X(u0), X(u1), R(), .44
    d = _front(y, dp)
    m = wood(c, rough=.45) if not wire else ss('#c2c8ce')
    n, W = 4, .225
    for a in (x0, x1 - .03):
        g.prism([(d, 0), (d + dp, 0), (d + dp, h), (d + dp - .08, h), (d, .30)], a, a + .03, m)
    cols, k = max(2, int((x1 - x0 - .06) / W)), r.randrange(40)
    H = (h - .16) / n
    flip_ = (r.randrange(n), r.randrange(cols))
    for j in range(n):
        z = .14 + H * j
        yy = d + .02 + (dp - .12) * j / n
        g.box(x0 + .02, x1 - .02, yy, yy + .16, z - .02, z, m)
        g.box(x0 + .02, x1 - .02, yy - .012, yy, z - .02, z + .075, m)
        for i in range(cols):
            a = x0 + .04 + (x1 - x0 - .08) * (i + .5) / cols + r.uniform(-.012, .012)
            hh = min(H * 1.12, .345)
            o = _pic(art2d.cover(k % 60, titles[(i + j) % len(titles)]), 0, 0, hh * 90 / 128, hh, y=0, rough=.3)
            o.location = (a, yy + .055 + .012 * (i % 2), z + hh / 2)
            o.rotation_euler = (-.24, math.pi if (j, i) == flip_ else 0, r.uniform(-.05, .05))
            k += r.choice((1, 3, 7))
    if sign:
        _plaque(g, sign, (x0 + x1) / 2, h + .10, min(1.0, (x1 - x0) * .9), .19, d + dp - .06, '#f2d34a', RED, ALFA, .66)
    g.build()


# ================================================================================================= CANTEEN
def note(K, u, y, words, w=.42, bg='#f4efe4', fg='#2a2430', pin=RED, rot=None, d=0., tape=False, font_=MARKER, glow=0.):
    """handwritten notice for any wall or front: note(K, 300, 140, 'GONE FISHING|- R. PEREIRA'); | breaks the line, u, y = its middle, w metres wide. d = depth of the surface in
    metres (0 = the wall). To be read a line needs about 1 m of width for every 12 letters"""
    n, r = len(words.split('|')), R()
    long_ = max(len(t) for t in words.split('|'))
    W = 260
    H = int(min(W * 1.3, n * W * .92 / max(3, long_ * .56) * 1.25 + 26 + (12 if pin else 0)))
    a = r.uniform(-.05, .05) if rot is None else rot
    _pic(_note(words, bg, fg, font_, W, H, pin), X(u), Z(y, d), w, w * H / W, y=d - .014, rot=a, rough=.9, glow=glow)
    if tape:
        g = G('tape noink')
        for s in (-1, 1):
            g.rbox(X(u) + s * w * .42, d - .018, Z(y, d) + w * H / W * .46, .09, .002, .035, 0, flat('#d8c890', .4))
        g.build()


_HEAP = {'eggs': (('#fffaf0', '#f4ecdc'), .055, 'ball'), 'cheese': (('#f0b840', '#e0983c'), .10, 'slice'), 'chili': (('#a8381c', '#c8502a', '#6a2414'), .035, 'mash'),
         'stew': (('#7a4422', '#e88a30', '#d8c070', '#6a9a3a'), .05, 'mash'), 'peas': (('#6ab04a', '#4a9a3c'), .025, 'mash'), 'mash': (('#f4e4b0', '#fff0c8'), .06, 'mash'), 'buns': (('#d8903c', '#c87c30'), .07, 'ball')}


def _tray(g, x0, x1, y0, y1, z, kind):
    """steam tray with a heap of food"""
    st = ss('#c8ced4', .25)
    g.box(x0, x1, y0, y0 + .02, z, z + .025, st)
    g.box(x0, x1, y1 - .02, y1, z, z + .025, st)
    g.box(x0, x0 + .02, y0, y1, z, z + .025, st)
    g.box(x1 - .02, x1, y0, y1, z, z + .025, st)
    cols, q, how = _HEAP[kind]
    r = R()
    if how == 'mash':
        g.sheet(lambda a, b: (x0 + .02 + (x1 - x0 - .04) * a, y0 + .02 + (y1 - y0 - .04) * b, z + .012 + .075 * (math.sin(a * 3.1) * math.sin(b * 3.1)) ** .6 + .010 * math.sin(a * 31) * math.cos(b * 23)), 16, 8, flat(cols[0], .45, .5))
        for _ in range(34):
            a, b = r.uniform(.08, .92), r.uniform(.05, .8)
            g.ball(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z + .02 + .072 * (math.sin(a * 3.1) * math.sin(b * 3.1)) ** .6, q * r.uniform(.4, .75), flat(r.choice(cols[1:]), .4, .5), 6, rz=q * .4)
    else:
        n = int((x1 - x0) / (q * 1.95))
        for j in range(3):
            for i in range(n - (j % 2)):
                a, b = x0 + q + .02 + (x1 - x0 - 2 * q - .04) * (i + .5 * (j % 2)) / max(1, n - 1), y0 + .06 + j * (y1 - y0 - .12) / 2
                if how == 'ball':
                    g.ball(a, b, z + q * .72 + .012 * (j == 1), q * r.uniform(.92, 1.05), flat(r.choice(cols), .35, .5), 9, rz=q * .82)
                else:
                    g.rbox(a, b, z + .015 + .018 * j, q * 1.7, .12, .035, r.uniform(-.3, .3), flat('#c87c30', .5))
                    g.rbox(a, b, z + .052 + .018 * j, q * 1.8, .13, .012, r.uniform(-.3, .3), flat(cols[0], .3, .5))


def coffee_urn(K, u, z=.92, y=None, sign='HANDS OFF|- H.', h=.72, power=0, name='urn'):
    """big steel urn with tap, glass gauge and lid, a drip cup under it, a handwritten warning; steams. 16 u wide, 21 high"""
    g, x, st = G('urn'), X(u), metal('#ccd2d8', .28, 0., .2, .38)
    d = (D(y) + .22) if y is not None else -.27
    r = h * .27
    for a in (.6, 2.5, 3.8, 5.6):
        g.tube([(x + r * .8 * math.cos(a), d + r * .8 * math.sin(a), z), (x + r * .8 * math.cos(a), d + r * .8 * math.sin(a), z + .09)], .016, _dark(), 6)
    g.lathe([(r * .92, .08), (r, .10), (r, h * .84), (r * 1.05, h * .85), (r * 1.05, h * .88), (r * .7, h * .97), (.03, h), (.03, h + .03), (.05, h + .04), (0, h + .06)], x, d, z, st, 30)
    for t in (.14, .80):
        g.lathe([(r * 1.012, h * t), (r * 1.03, h * t + .012), (r * 1.012, h * t + .024)], x, d, z, _bra(), 30)
    for s in (-1, 1):
        g.tube([(x + s * r, d - .02, z + h * .58), (x + s * (r + .07), d - .03, z + h * .58), (x + s * (r + .07), d - .03, z + h * .44), (x + s * r, d - .02, z + h * .44)], .013, _dark(), 6)
    g.tube([(x, d - r, z + .17), (x, d - r - .08, z + .17), (x, d - r - .08, z + .12)], .018, _bra(), 7)
    g.tube([(x, d - r - .06, z + .18), (x, d - r - .06, z + .25)], .010, flat(RED, .4), 6)
    g.box(x + .055, x + .080, d - r - .016, d - r + .02, z + .20, z + h * .74, flat('#3a1c10', .1, .8))
    _cup(g, x, d - r - .08, z, '#efe8da', .045, .085)
    g.build()
    if sign:
        _pic(_note(sign, '#f2e08a', RED, MARKER, 150, 110), x - r * .30, z + h * .52, r * 1.35, r * 1.0, y=d - r - .012, rot=-.05)
    if name:
        K.add_ambient('steam', U(x), SY(z + h + .08, d), rate=.7)


def serving_line(K, u0, u1, y=214, dishes=(('HARD EGGS', 'eggs'), ('GRILLED CHEESE', 'cheese'), ('BEAN CHILI', 'chili'), ('IRON STEW', 'stew')), cook='townb', dress=3, sign='NO CREDIT (OTTO)',
                 c='#5a7a78', power=60, name='line'):
    """steel food counter with steam trays under a glass guard and heat lamps, tray rails, a card for every dish = (WORDS, eggs | cheese | chili | stew | peas | mash | buns), a cook
    behind it. About 30 u a dish; front foot at line y, about 1.1 m clear behind it for the cook"""
    g, x0, x1, dp, H = G('serving line'), X(u0), X(u1), .78, .88
    d, st, r = D(y), ss('#b4bac2', .28), R()
    w, n = x1 - x0, len(dishes)
    g.box(x0, x1, d + .24, d + dp, .10, H - .05, paint(c, .4, .25, .5))
    g.box(x0 + .03, x1 - .03, d + .28, d + dp, 0, .10, _dark())
    g.box(x0 - .02, x1 + .02, d + .20, d + dp, H - .05, H, st)
    for k in range(int(w / .62)):                                      # ribs on the front
        a = x0 + w * (k + .5) / int(w / .62)
        g.box(a - .25, a + .25, d + .232, d + .24, .18, H - .16, paint(shade(c, .10), .4, .25, .5))
    for k in range(3):                                                 # tray rails
        g.tube([(x0 - .04, d + .03 + k * .075, H - .10), (x1 + .04, d + .03 + k * .075, H - .10)], .013, _chr(), 7)
    for a in (x0 + .14, (x0 + x1) / 2, x1 - .14):
        g.prism([(d + .02, H - .135), (d + .24, H - .24), (d + .24, H - .115), (d + .02, H - .115)], a - .015, a + .015, st)
    W = (w - .10) / n
    for k, (t, kind) in enumerate(dishes):
        a, b = x0 + .05 + W * k + .03, x0 + .05 + W * (k + 1) - .03
        _tray(g, a, b, d + .30, d + dp - .08, H, kind)
        if kind != 'cheese':
            g.tube([(b - .12, d + .52, H + .06), (b - .02, d + .62, H + .30)], .010, _ste(), 6)
            g.lathe([(0, 0), (.045, .012), (.06, .04), (.055, .04), (0, .015)], b - .13, d + .51, H + .045, _ste(), 12)
    z0, z1 = H + .13, H + .38                                          # guard: glass leaning towards the cook, lamps under its top
    for a in [x0 + .03 + (w - .06) * k / max(1, round(w / 1.4)) for k in range(max(1, round(w / 1.4)) + 1)]:
        g.tube([(a, d + dp - .06, H), (a, d + dp - .06, z1), (a, d + .40, z1), (a, d + .26, z0)], .014, _chr(), 7)
    g.poly([(x0 + .03, d + .26, z0), (x1 - .03, d + .26, z0), (x1 - .03, d + .40, z1), (x0 + .03, d + .40, z1)], glass('#eaf6f4', .10, .03, .05))
    g.box(x0, x1, d + .38, d + dp - .04, z1, z1 + .03, st)
    g.box(x0, x1, d + .37, d + .39, z1 - .02, z1 + .05, _chr())
    for k in range(n):
        a = x0 + .05 + W * (k + .5)
        g.lathe([(.03, 0), (.085, -.03), (.090, -.045), (.075, -.045)], a, d + .56, z1, _cop(), 14)
        g.ball(a, d + .56, z1 - .050, .040, emit('#ffb060', 12, 3.6), 8, rz=.026)
    g.build()
    for k, (t, kind) in enumerate(dishes):
        a, q = x0 + .05 + W * (k + .5), min(W * .90, 1.05)
        _pic(_note(t, ('#f4efe4', '#f2e08a', '#f4efe4', '#cfe6d8')[k % 4], INK, MARKER, 260, 64), a, H - .36, q, q * 64 / 260, y=d + .218, rot=r.uniform(-.03, .03))
        K.add_ambient('steam', U(a), SY(H + .15, d + .5), rate=.9)
    if sign:
        q = min(w * .34, 1.25)
        _pic(_note(sign, '#c8302e', '#fff4d8', BEBAS, 300, 60), x1 - q * .56, z1 + .17, q, q / 5, y=d + .372, rot=.02)
    if power:
        light('AREA', ((x0 + x1) / 2, d + .56, z1 - .10), power, '#ffc080', w * .9, (0, 0, 0), .2)
        light('AREA', ((x0 + x1) / 2, d + dp + .1, 2.6), power, '#fff0d8', w * .7, (0, 0, 0), .5)
    if cook:
        _worker(name and name + '_cook', cook, x0 + w * .40, d + dp + .28, .12, ('cook',), dress=dress, glow=.35, wait=(2, 6))


def tray_rack(K, u, y=None, c=('#d87a3a', '#6a9a7a', '#c8b88a'), clean=True, note_='BRING IT|BACK ALIVE'):
    """trolley for used trays, some still with plates, one with a flower in a bottle; clean trays and cutlery on top. 22 u wide, 40 high"""
    g, x, dp, r, w, h = G('tray trolley'), X(u), .50, R(), .74, 1.30
    d, st = _front(y, dp), _chr()
    x0, x1 = x - w / 2, x + w / 2
    for a in (x0, x1):
        for b in (d + .02, d + dp - .02):
            g.tube([(a, b, .09), (a, b, h)], .015, st, 7)
            g.lathe([(0, -.018), (.05, -.018), (.05, .018), (0, .018)], a, b, .05, _dark(), 12, 'x')
        for k in range(9):
            g.box(a - .010, a + .010, d + .02, d + dp - .02, .20 + k * .12 - .008, .20 + k * .12, st)
    for k in range(9):
        if r.random() < .16:
            continue
        z, e, m = .20 + k * .12, r.uniform(0, .07), flat(r.choice(c), .4)
        g.box(x0 + .012, x1 - .012, d - e, d + dp - .06 - e, z, z + .012, m)
        g.box(x0 + .012, x1 - .012, d - e - .008, d - e, z, z + .028, m)
        t = r.randrange(5)
        if t < 2:
            _plate(g, x + r.uniform(-.12, .05), d + .14 - e, z + .012, .11)
            _cup(g, x + .22, d + .10 - e, z + .012, r.choice(['#efe8da', '#7ab0a8']), .035, .065)
        elif t == 2:
            g.lathe([(.05, 0), (.075, .05), (.065, .05), (0, .01)], x - .14, d + .12 - e, z + .012, flat('#efe8da', .3), 14)
            g.ball(x + .10, d + .10 - e, z + .042, .032, flat('#c8302e', .3), 9)
        elif t == 3 and k > 2:
            _bottle(g, x + .14, d + .12 - e, z + .012, .085, .024, '#4a8a5a', '#4a8a5a')
            g.ball(x + .14, d + .11 - e, z + .098, .018, flat('#f2c030'), 7)
    g.box(x0 - .02, x1 + .02, d, d + dp, h - .02, h, st)
    if clean:
        for k in range(9):
            e = r.uniform(-.008, .008)
            g.box(x0 + .02 + e, x - .02 + e, d + .05, d + dp - .06, h + k * .016, h + .014 + k * .016, flat(c[k % 3], .4))
        for k in range(3):
            a = x + .07 + k * .115
            g.lathe([(.045, 0), (.05, .13), (.043, .13), (0, .02)], a, d + .16, h, st, 12)
            for q in range(5):
                t = q * 1.3
                g.tube([(a + .015 * math.cos(t), d + .16 + .015 * math.sin(t), h + .05), (a + .032 * math.cos(t), d + .16 + .032 * math.sin(t), h + .22 + .02 * (q % 2))], [.004, .009 if k == 1 else .005], _ste(), 4)
    g.build()
    if note_:
        _pic(_note(note_, '#f2e08a', RED, MARKER, 180, 100), x + .02, h + .24, .42, .23, y=d + dp - .02, rot=.03)


def _clockface(g, x, y, z, r, time=(9, 41), face='#f8f0dc', rim=None, second=False, name=None, K=None, roman=False, lit=0.):
    """round dial at depth y facing the viewer; second=True hangs a sweeping hand on it (a sprite of its own)"""
    rm = rim or _bra()
    g.lathe([(r, 0), (r * 1.14, -.004), (r * 1.14, -.035), (r * 1.02, -.050), (r, -.030)], x, y, z, rm, 34, 'y')
    g.lathe([(0, -.022), (r * 1.01, -.022)], x, y, z, emit(face, 1.4, lit) if lit else flat(face, .5), 34, 'y')
    ink = _dark()
    for k in range(12):
        a, big = k * math.pi / 6, k % 3 == 0
        c, s, w = math.sin(a), math.cos(a), r * (.045 if big else .028)
        r0, r1 = r * (.70 if big else .80), r * .92
        g.poly([(x + c * r0 - s * w, y - .025, z + s * r0 + c * w), (x + c * r0 + s * w, y - .025, z + s * r0 - c * w), (x + c * r1 + s * w, y - .025, z + s * r1 - c * w), (x + c * r1 - s * w, y - .025, z + s * r1 + c * w)][::-1], ink)
    hh, mm = time
    for a, L, w, e in (((hh % 12 + mm / 60) * math.pi / 6, .52, .055, .030), (mm * math.pi / 30, .80, .038, .034)):
        c, s = math.sin(a), math.cos(a)
        w *= r
        g.poly([(x - c * r * .14 - s * w, y - e, z - s * r * .14 + c * w), (x - c * r * .14 + s * w, y - e, z - s * r * .14 - c * w), (x + c * r * L + s * w * .5, y - e, z + s * r * L - c * w * .5), (x + c * r * L - s * w * .5, y - e, z + s * r * L + c * w * .5)][::-1], ink)
    g.lathe([(r * .06, -.02), (r * .06, -.040), (0, -.040)], x, y, z, rm, 10, 'y')
    if second and K is not None and name:
        with grab() as o:
            q = G('second hand')
            q.poly([(x - .006, y - .044, z - r * .22), (x + .006, y - .044, z - r * .22), (x + .003, y - .044, z + r * .86), (x - .003, y - .044, z + r * .86)], flat(RED))
            q.lathe([(r * .05, -.040), (r * .05, -.048), (0, -.048)], x, y, z, flat(RED), 9, 'y')
            q.build()
        K.sprite(name, 'spin', U(x), SY(z, y - .044), o, speed=6., squash=.951)


def wall_clock(K, u, y, r=.25, words='RAILWAY TIME', time=(9, 41), rim='#2a2830', name='clock'):
    """round clock with a sweeping second hand (it really turns once a minute) and a word plate below; name=None stops it"""
    g, x, z = G('wall clock'), X(u), Z(y)
    g.lathe([(r * 1.10, -.03), (r * 1.10, 0)], x, 0, z, flat(rim, .4), 34, 'y')
    _clockface(g, x, -.03, z, r, time, rim=flat(rim, .35, .5), second=True, name=name, K=K)
    if words:
        _plaque(g, words, x, z - r * 1.14 - .13, max(.5, r * 3.0), .17, -.01, rim, '#f4e8c8', BEBAS, .72, _bra())
    g.build()


def time_clock(K, u, y=128, names=('OTTO', 'HANK', 'PEREIRA', 'BIG MO', 'QUINN', 'LENA', 'SAL', 'NEW GUY'), sign='PUNCH IT GENTLY', c='#6a4028', name='punch'):
    """works time clock in an oak case with a swinging pendulum, card racks IN and OUT on both sides, one card sticks out crooked; y = the dial. 58 u wide, 38 high"""
    g, x, z, r = G('time clock'), X(u), Z(y), R()
    wd, wd2, go = wood(c, rough=.35), wood(shade(c, -.25), rough=.4), _bra()
    w = .27
    g.box(x - w, x + w, -.20, 0, z - .98, z + .26, wd)
    g.box(x - w - .03, x + w + .03, -.23, 0, z + .26, z + .30, wd)
    g.prism([(-.21, z + .30), (0, z + .30), (0, z + .46), (-.21, z + .46)], x - w * .5, x + w * .5, wd)
    _clockface(g, x, -.205, z, .185, (7, 58))
    g.box(x - w * .62, x + w * .62, -.215, -.198, z - .56, z - .24, flat('#1c1418', .5))
    g.box(x - w * .66, x + w * .66, -.225, -.21, z - .585, z - .56, go)
    g.prism([(-.32, z - .84), (-.20, z - .84), (-.20, z - .62), (-.26, z - .62)], x - w * .8, x + w * .8, _ste())
    g.box(x - .10, x + .10, -.335, -.28, z - .735, z - .715, _dark())
    g.tube([(x + w * .55, -.28, z - .70), (x + w * .55, -.38, z - .64)], .016, go, 7)
    g.ball(x + w * .55, -.39, z - .635, .030, flat(RED, .3), 10)
    for s, t in ((-1, 'OUT'), (1, 'IN')):                              # racks
        cx = x + s * (w + .36)
        g.box(cx - .27, cx + .27, -.05, 0, z - .92, z + .22, wd2)
        _plaque(g, t, cx, z + .31, .34, .16, -.02, '#f4efe4', RED if s < 0 else GRN, ALFA, .74)
        for i in range(2):
            for j in range(4):
                a, zz = cx - .13 + i * .26, z + .02 - j * .27
                g.box(a - .11, a + .11, -.075, -.05, zz - .13, zz - .02, wd)
                k = (i * 4 + j) % len(names)
                here = (k * 7 + (0 if s < 0 else 1)) % 3 != 0 if s < 0 else (k * 7 + 1) % 3 == 0
                if here:
                    e = r.uniform(-.02, .03)
                    g.box(a - .085, a + .085, -.066, -.060, zz - .10, zz + .13 + e, flat('#f0dca0' if k % 2 else '#f4ecd8', .8))
                    g.box(a - .085, a + .085, -.068, -.066, zz + .085 + e, zz + .12 + e, flat(RED if s < 0 else GRN))
                    _word(names[k], a, zz + .035 + e, .058, INK, -.068, BEBAS, w=min(.15, .03 * len(names[k])))
    g.build()
    if sign:
        _pic(_note(sign, '#f2e08a', RED, MARKER, 260, 64), x, z + .56, .80, .20, y=-.02, rot=-.02)
    p = G('pendulum')
    p.tube([(0, 0, 0), (0, 0, -.20)], .006, go, 5)
    p.lathe([(0, -.012), (.042, -.008), (.048, 0)], 0, 0, -.22, go, 16, 'y')
    o = p.build([(x, -.222, z - .27)])

    def pose(i):
        for q in o:
            q.rotation_euler = (0, (0, .20, .30, .20, 0, -.20, -.30, -.20)[i], 0)
    pose(0)
    if name:
        K.anim(name, (U(x - w * .60), U(x + w * .60), SY(z - .25, -.22), SY(z - .55, -.22)), 8, 8, pose)


UNION = (('STRIKE FUND|SOUP NIGHT|THURSDAY', '#f2e08a', RED), ('MEETING 7 PM|BRING A CHAIR', '#f4efe4', BLU), ('LOST: ONE|GLOVE (LEFT)', '#cfe6d8', INK), ('FOUND: ONE|GLOVE (LEFT)', '#f0c8c0', INK), ('SAFETY FIRST.|THEN PIE.', '#f4efe4', GRN), ('WHO TOOK|MY LADDER?', '#f2e08a', INK))


@_art
def _train_art(sign="BISCUIT'S FRIEND", w=200, h=130):
    """a child's drawing of a train"""
    r = random.Random(4)
    im = Image.new('RGBA', (w, h), '#fffaf0')
    d = ImageDraw.Draw(im)

    def rough(x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1), 3):
            d.line((x0 + r.uniform(-3, 3), y, x1 + r.uniform(-3, 3), y + r.uniform(-2, 2)), fill=c, width=2)
        d.line((x0, y0, x1, y0, x1, y1, x0, y1, x0, y0), fill=INK, width=2)
    d.line((4, h * .77, w - 4, h * .75), fill='#6a4a3a', width=3)
    rough(16, 56, 78, 92, '#28709a')
    rough(86, 50, 140, 92, '#e84a3a')
    rough(140, 32, 174, 92, '#e84a3a')
    rough(96, 28, 108, 50, '#2a2a34')
    d.rectangle((147, 42, 166, 60), fill='#ffe060', outline=INK)
    for x in (30, 62, 98, 124, 156):
        d.ellipse((x - 10, 86, x + 10, 106), outline=INK, width=4)
    for k in range(4):
        x, y, q = 100 - k * 22, 20 - k * 3, 8 + k * 2
        d.arc((x - q, y - q * .7, x + q, y + q * .7), 0, 360, fill='#8a8a94', width=2)
    d.ellipse((w - 32, 6, w - 10, 28), fill='#ffd040')
    line(d, sign, MARKER, 20, h - 27, RED, w)
    return im


def union_board(K, u0, u1, y0, y1, title='IRONWORKERS LOCAL 9', notices=UNION, drawing=True, c='#28406a'):
    """cork board under a painted union title: notices = ((WORDS with |, paper, ink), ...) fill it whatever its size, with a photograph and a child's drawing of a train signed
    BISCUIT'S FRIEND. A note of three lines can be read from about 24 u width"""
    g, x0, x1, z0, z1, r = G('union board'), X(u0), X(u1), Z(y1), Z(y0), R()
    wd, th = wood('#7a4c30', rough=.45), min(.34, (z1 - z0) * .24)
    g.box(x0, x1, -.025, 0, z0, z1 - th, stone('#b8824c', .95, .3, .8, False, .15))
    for a, b, c_, e in ((x0 - .04, x0, z0 - .04, z1), (x1, x1 + .04, z0 - .04, z1), (x0, x1, z0 - .04, z0), (x0 - .04, x1 + .04, z1, z1 + .04), (x0, x1, z1 - th - .03, z1 - th)):
        g.box(a, b, -.05, 0, c_, e, wd)
    g.box(x0, x1, -.03, 0, z1 - th, z1, paint(c, .4, .2, .3))
    g.build()
    _word(title, (x0 + x1) / 2, z1 - th / 2, th * .56, '#f4e4b0', -.032, STENCIL, w=min((x1 - x0) * .92, len(title) * th * .40))
    H, W = z1 - th - z0 - .04, x1 - x0
    items = [('note', t) for t in notices]
    if drawing:
        items.insert(min(2, len(items)), ('train', None))
    items.insert(min(5, len(items)), ('photo', None))
    n = len(items)
    cols = min(range(1, n + 1), key=lambda c_: abs((W / c_) / (H / math.ceil(n / c_)) - 1.5) + .05 * (math.ceil(n / c_) * c_ - n))
    rows = math.ceil(n / cols)
    q = min(W / cols * 1.02, H / rows * 1.55, 1.1)
    for k, (kind, t) in enumerate(items):
        i, j = k % cols, k // cols
        x, z = x0 + W * (i + .5) / cols + r.uniform(-.02, .02), z0 + .02 + H * (rows - j - .5) / rows + r.uniform(-.015, .015)
        if kind == 'train':
            _pic(_train_art(), x, z, q * .96, q * .62, y=-.036, rot=.05)
        elif kind == 'photo':
            photo(K, U(x), SY(z), q * .74, q * .50, (('townb', 'victory', 1, False), ('townc', 'victory', 1, True), ('towna', 'idle', 0, False)), GREY, '#efe6d0')
        else:
            _pic(_note(t[0], t[1], t[2], MARKER, 210, 136, (RED, BLU, YEL)[k % 3]), x, z, q * .92, q * .60, y=-.030 - .002 * (k % 3), rot=r.uniform(-.06, .06))


HATS = (('QUINN', '#e8b428'), ('OTTO', '#efe8da'), ('PEREIRA', '#c8302e'), ('DOT', '#f08ab0'), ('HANK', '#3a78a8'), ('NEW GUY', '#6ab04a'))


def helmets(K, u0, u1, y, names=HATS, flower=1, name=None):
    """row of hard hats on hooks, each with its owner on a strip of tape = (NAME, colour); colour None = the hook is empty and only the tape is left. flower = number of the hat with a
    daisy. 17 u a hat, y = the hooks"""
    g, x0, x1, z, r = G('helmets'), X(u0), X(u1), Z(y), R()
    g.box(x0, x1, -.03, 0, z - .07, z + .06, wood('#8a5a3a', .5, .5, .6))
    n = len(names)
    for k, (t, c) in enumerate(names):
        x = x0 + (x1 - x0) * (k + .5) / n
        g.tube([(x, -.03, z), (x, -.10, z - .01), (x, -.12, z + .035)], .011, iron(), 6)
        if c:
            m, q, zz, yy = flat(c, .25, .6), .225, z - .19, -.24
            a = r.uniform(-.08, .08)
            g.lathe([(q * 1.0, 0), (q * .99, .065), (q * .88, .145), (q * .62, .215), (q * .30, .245), (0, .25)], x, yy, zz, m, 26)
            g.lathe([(q * 1.0, -.014), (q * 1.16, -.004), (q * 1.14, .014), (q * .98, .016)], x, yy, zz, m, 26)
            for e in (-1, 0, 1):
                g.tube([(x + e * q * .42, yy - q * (.86 if e else .96), zz + .10), (x + e * q * .36, yy - q * (.62 if e else .70), zz + .205), (x + e * q * .26, yy - q * .20, zz + .252)], .014, m, 6)
            g.lathe([(q * 1.0, .018), (q * 1.012, .026), (q * 1.0, .036)], x, yy, zz, flat(shade(c, -.35), .4), 26)
            _pic(_tape(t), x, zz + .080, .40, .120, y=yy - q * 1.03, rot=a)
            if k == flower:
                for i in range(6):
                    b = i * math.pi / 3
                    g.lathe([(0, -.008), (.026, -.006), (.026, 0)], x + .11 + .038 * math.cos(b), yy - q * .80, zz + .205 + .038 * math.sin(b), flat('#ffffff'), 8, 'y')
                g.lathe([(0, -.014), (.024, -.012), (.024, 0)], x + .11, yy - q * .80, zz + .205, flat('#f2c030'), 9, 'y')
        else:
            _pic(_tape(t), x, z - .15, .40, .120, y=-.012, rot=r.uniform(-.1, .1))
    g.build()


@_art
def _tape(t, w=140, h=42, bg='#f4efe0'):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    f = fit(d, t, MARKER, w * .90, h * .92)
    bb = d.textbbox((0, 0), t, font=f)
    d.text(((w - bb[0] - bb[2]) / 2, (h - bb[1] - bb[3]) / 2), t, font=f, fill=INK)
    return im


def thermos_shelf(K, u0, u1, y, rows=1, words='NOT YOURS'):
    """shelf with lunch boxes and thermos flasks, no two alike, one checked, one dented box chained and labelled NOT YOURS; y = the (lowest) board; 7 u a flask, 13 u a box"""
    g, x0, x1, r = G('lunch shelf'), X(u0), X(u1), R()
    wd, box_no = wood('#a8784a', .5, .5, .6), 0
    for j in range(rows):
        z = Z(y) + j * .46
        g.box(x0, x1, -.30, 0, z - .035, z, wd)
        for a in (x0 + .08, x1 - .11):
            g.prism([(-.26, z - .035), (0, z - .22), (0, z - .035)], a, a + .03, iron())
        x = x0 + .05
        cols = ['#c8302e', '#28508a', '#3a8a5a', '#e8b428', '#7a4a7a', '#d8703a', '#5a9aa8']
        r.shuffle(cols)
        k = 0
        while x < x1 - .16:
            c = cols[k % len(cols)]
            if k % 2 == 0 and x < x1 - .40:                            # box with a domed lid and handle
                w, h = r.uniform(.32, .38), .20
                m = paint(c, .35, .35, .3, under='#a8acb2', coat=.2)
                g.box(x, x + w, -.24, -.05, z, z + h * .62, m)
                g.prism([(-.24, z + h * .62)] + [(-.145 - .095 * math.cos(t * math.pi / 8), z + h * .62 + .095 * math.sin(t * math.pi / 8)) for t in range(1, 8)] + [(-.05, z + h * .62)], x, x + w, m, True)
                g.box(x + .01, x + w - .01, -.246, -.24, z + h * .56, z + h * .66, _chr())
                for q in (x + w * .26, x + w * .70):
                    g.box(q, q + .03, -.254, -.24, z + h * .50, z + h * .76, _chr())
                g.tube([(x + w * .35, -.145, z + h + .02), (x + w * .38, -.145, z + h + .075), (x + w * .62, -.145, z + h + .075), (x + w * .65, -.145, z + h + .02)], .010, _dark(), 6)
                if box_no == 1 and words:
                    _pic(_note(words, '#f4efe4', RED, MARKER, 170, 54), x + w / 2, z + .062, w * .84, .095, y=-.25, rot=.03)
                elif box_no % 3 == 0:
                    g.lathe([(0, -.004), (.040, -.004)], x + w / 2, -.245, z + .06, flat('#fff4d8'), 5, 'y')
                box_no += 1
                x += w + .05
            else:                                                      # flask
                h, q = r.uniform(.28, .36), .052
                m = cloth(c, '#f0e0c0', .035) if k == 3 else flat(c, .3, .5)
                g.lathe([(q, 0), (q, h * .74)], x + q, -.15, z, m, 18)
                g.lathe([(q * 1.04, 0), (q * 1.04, .025)], x + q, -.15, z, _chr(), 18)
                g.lathe([(q * 1.03, h * .74), (q * 1.03, h * .77), (q * .82, h * .79), (q * .80, h), (0, h)], x + q, -.15, z, ss('#d8dce2') if k % 4 != 1 else flat('#efe8da', .4), 18)
                g.tube([(x + q * 2, -.15, z + h * .62), (x + q * 2 + .035, -.15, z + h * .58), (x + q * 2 + .035, -.15, z + h * .36), (x + q * 2, -.15, z + h * .32)], .009, _dark(), 6)
                x += q * 2 + .075
            k += 1
    g.build()


def strike_jar(K, u, z=.92, y=None, words='STRIKE|FUND', h=.34):
    """big jar half full of coins and small notes, on top lies a button somebody gave; 7 u wide"""
    g, x, r = G('fund jar'), X(u), R()
    d = D(y) + .1 if y is not None else -.22
    q = h * .36
    for k in range(70):
        a, e, t = r.uniform(0, 6.28), q * .80 * math.sqrt(r.random()), k / 70
        g.rbox(x + e * math.cos(a), d + e * math.sin(a), z + .012 + h * .46 * t, .030, .030, .007, r.uniform(0, 3), flat(r.choice(['#d8a040', '#c8ccd2', '#b87a3c']), .3, .6))
    for k in range(5):
        a = r.uniform(0, 6.28)
        g.rbox(x + q * .4 * math.cos(a), d + q * .4 * math.sin(a), z + h * (.36 + .03 * k), .09, .045, .012, a, flat('#8ab07a', .8))
    g.lathe([(0, 0), (.030, 0), (.030, .008), (0, .008)], x - .02, d - q * .4, z + h * .52, flat('#28508a', .3), 12)
    g.lathe([(q * .94, 0), (q, .02), (q, h * .72), (q * .74, h * .86), (q * .74, h * .94)], x, d, z, glass('#e4f4f0', .16, .03, .0), 26)
    g.lathe([(q * .80, h * .90), (q * .80, h), (0, h)], x, d, z, flat(RED, .4), 22)
    g.box(x - .05, x + .05, d - .008, d + .008, z + h, z + h + .003, _dark())
    g.build()
    _pic(_note(words, '#f4efe4', RED, MARKER, 130, 90), x, z + h * .52, q * 1.5, q * 1.04, y=d - q - .008, rot=-.03)


# ================================================================================================= SIGNAL BOX AND SWITCH HOUSE
def lever_frame(K, u0, u1, y=212, n=None, pulled=(2, 5), cloth_=4, colors=('#c8302e', '#c8302e', '#2a2830', '#2a2830', '#28508a', '#c8302e', '#e8b428', '#2a2830', '#efe8da'), h=1.42, first=1):
    """row of tall signal levers in a cast-iron frame, 8 u apiece, numbered brass plates, polished grips: pulled = numbers (from 0) that lean towards the viewer, cloth_ = the one with
    the signalman's duster over it. Front foot at line y"""
    g, x0, x1, dp = G('lever frame'), X(u0), X(u1), .62
    d, ir, st, go = D(y), paint('#2f4a44', .45, .4, .6, under='#8a8a90'), ss('#dfe4ea', .18), _bra()
    n = n or max(3, round((x1 - x0) / .30))
    W = (x1 - x0) / n
    prof = [(d, 0), (d + dp, 0), (d + dp, .20)] + [(d + dp / 2 + dp / 2 * math.cos(a), .20 + .13 * math.sin(a)) for a in (i * math.pi / 8 for i in range(1, 8))] + [(d, .20)]
    g.prism(prof, x0 - .05, x1 + .05, ir, True)
    for a in (x0 - .07, x1 + .03):
        g.prism([(p[0], p[1] + .02) if p[1] else p for p in prof], a, a + .04, paint('#c8983c', .4, .3, .5))
    for k in range(int((x1 - x0) / .16)):                              # rivets along the foot
        g.lathe([(0, -.012), (.014, -.008), (.016, 0)], x0 + .08 + k * .16, d, .055, ir, 7, 'y')
    for k in range(n):
        x, c = x0 + W * (k + .5), flat(colors[k % len(colors)], .3, .6)
        g.box(x - .022, x + .022, d + .05, d + dp - .05, .315, .335, _dark())
        lean = .52 if k in pulled else -.05
        cy, z0 = d + dp * .55, .30
        c_, s_ = math.cos(lean), math.sin(lean)
        P = lambda q, e=0.: (cy - q * s_ - e * c_, z0 + q * c_ - e * s_)

        def bar(q0, q1, w0, w1, t, m):
            a, b, e, f = P(q0, t), P(q0, -t), P(q1, -t), P(q1, t)
            g.poly([(x - w0, *a), (x + w0, *a), (x + w1, *f), (x - w1, *f)], m)
            g.poly([(x + w0, *a), (x + w0, *b), (x + w1, *e), (x + w1, *f)], m)
            g.poly([(x - w0, *b), (x - w0, *a), (x - w1, *f), (x - w1, *e)], m)
            g.poly([(x - w1, *f), (x + w1, *f), (x + w1, *e), (x - w1, *e)], m)
        L = h - .30
        bar(-.06, L * .70, .046, .036, .020, c)
        bar(L * .70, L, .022, .024, .022, st)
        a, b = P(L, 0), P(L + .02, 0)
        g.ball(x, a[0], a[1], .030, st, 9)
        g.tube([(x, *P(L * .72, -.06)), (x, *P(L * .92, -.075)), (x, *P(L * .97, -.03))], .012, st, 6)   # catch handle behind the grip
        p = P(L * .50, .024)
        g.lathe([(0, -.014), (.062, -.012), (.066, 0)], x, p[0], p[1], go, 16, 'y')
        _word(str(first + k), x, p[1], .085, INK, p[0] - .013, ALFA)
        if k == cloth_:                                                # the duster
            q = P(L + .03, 0)
            g.sheet(lambda a_, v: (x + (a_ - .5) * (.13 + .10 * v), q[0] - .035 - .025 * math.sin(a_ * 9.4) * v - .02 * v, q[1] + .012 - .34 * v * (1 - .16 * math.cos(a_ * 12))), 12, 5, cloth('#e8dcc0', '#c8453a', .045))
            g.sheet(lambda a_, v: (x + (a_ - .5) * .13, q[0] - .035 + .075 * v, q[1] + .012 + .012 * math.sin(v * 3.14)), 4, 3, cloth('#e8dcc0', '#c8453a', .045))
    g.build()


@_art
def _track_art(w, h, title, tracks, seed=4):
    """enamelled yard diagram: white tracks on dark green, names on corrected paper strips. Lamps are added in 3D"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#17282a')
    d = ImageDraw.Draw(im)
    for k in range(int(w / 26)):
        d.line((k * 26, 0, k * 26, h), fill='#1e3234', width=1)
    d.rectangle((0, 0, w, h * .20), fill='#0f1c1e')
    _at(d, title, BARLOW, h * .155, w / 2, h * .098, '#f0ead8', w * .92)
    n, ys = len(tracks), []
    for k, t in enumerate(tracks):
        y = h * (.36 + .52 * k / max(1, n - 1))
        ys.append(y)
        d.line((w * .03, y, w * .97, y), fill='#e8e4d4', width=max(4, int(h * .030)))
    for k in range(n - 1):                                             # crossovers
        for q in (.24 + .16 * k, .66 - .10 * k):
            x, s = w * q, 1 if k % 2 == 0 else -1
            d.line((x, ys[k], x + s * (ys[k + 1] - ys[k]) * .9, ys[k + 1]), fill='#e8e4d4', width=max(4, int(h * .030)))
    for y in ys:
        d.line((w * .97, y - h * .035, w * .97, y + h * .035), fill='#e8e4d4', width=5)
    d.rectangle((w * .80, ys[-1] - h * .06, w * .93, ys[-1] + h * .06), fill='#17282a', outline='#e8e4d4', width=3)
    _at(d, 'SHED 3', BEBAS, h * .09, w * .865, ys[-1], '#f2c84a', w * .11)
    for k, t in enumerate(tracks):                                     # paper strips
        f = fit(d, t, MARKER, w * .20, h * .10)
        tw, a = d.textlength(t, font=f), r.uniform(-2, 2)
        s = Image.new('RGBA', (int(tw + 14), int(h * .125)), '#f0e8d0')
        ImageDraw.Draw(s).text((7, h * .055 - sum(d.textbbox((0, 0), t, font=f)[1::2]) / 2 + h * .006), t, font=f, fill=('#2a2430', '#a8302a', '#28508a')[k % 3])
        s = s.rotate(a, Image.BICUBIC, True)
        im.alpha_composite(s, (int(w * (.045 + .012 * k)), int(ys[k] - h * .155)))
    for c in ((.93, .30), (.99, .22)):                                 # a cracked corner of the glass
        d.line((w * .985, h * .24, w * c[0], h * c[1] + h * .04), fill='#8aa8a8', width=2)
    return im


def track_diagram(K, u0, u1, y0, y1, title='SWITCH HOUSE 4 - YARD DIAGRAM', tracks=('LINE 4', 'SPUR', 'TUNNEL'), frame='#5a3a26', power=20, name='tracks'):
    """lit yard diagram in a frame: a train (two red lamps) creeps along the first track, signals change behind it, the other lamps hold still. 90 to 300 u wide, at least 40 high"""
    g, x0, x1, z0, z1, r = G('track diagram'), X(u0), X(u1), Z(y1), Z(y0), R()
    wd, w, h, go = wood(frame, rough=.35) if frame else ss('#a8b0b8'), X(u1) - X(u0), Z(y0) - Z(y1), _bra()
    for a, b, c, e in ((x0 - .07, x0, z0 - .07, z1 + .07), (x1, x1 + .07, z0 - .07, z1 + .07), (x0, x1, z0 - .07, z0), (x0, x1, z1, z1 + .07)):
        g.box(a, b, -.09, 0, c, e, wd)
    n = len(tracks)
    zs = [z1 - h * (.36 + .52 * k / max(1, n - 1)) for k in range(n)]
    q = min(.050, h * .030)
    off = {c: flat(shade(c, -.62), .3, .6) for c in ('#ff3a28', '#3ae070', '#ffc040')}
    on = {c: emit(c, 9, 3.4) for c in off}
    c0, half = (x0 + x1) / 2 - (w * .06 if w > 3 else 0), min(w * .37, 1.98)
    m = 9
    run = [c0 - half + 2 * half * i / (m - 1) for i in range(m)]
    for k, z in enumerate(zs):
        xs = run if k == 0 else [x0 + w * t for t in ((.20, .34, .47, .60, .72) if k == 1 else (.30, .44, .57, .70))]
        for i, x in enumerate(xs):
            g.lathe([(q * 1.45, -.016), (q * 1.45, -.034), (q * 1.02, -.034)], x, 0, z, go, 16, 'y')
            if k:
                c = r.choice(['#3ae070', '#ffc040', '#3ae070', '#ff3a28'])
                g.lathe([(0, -.040), (q * .7, -.036), (q, -.024)], x, 0, z, on[c] if r.random() < .8 else off[c], 14, 'y')
    g.build()
    _pic(_track_art(int(w * 150), int(h * 150), title, tuple(tracks)), (x0 + x1) / 2, (z0 + z1) / 2, w, h, y=-.016, rough=.25, glow=.55)
    lit = []
    for i, x in enumerate(run):
        for c in ('#ff3a28', '#ffc040', '#3ae070'):
            b = G('track lamp')
            b.lathe([(0, -.040), (q * .7, -.036), (q, -.024)], x, 0, zs[0], on[c], 14, 'y')
            lit.append((i, c, b.build()))

    def pose(i):
        t = i - 1
        for k, c, o in lit:
            want = '#ff3a28' if t <= k <= t + 1 else '#ffc040' if k == t - 1 else '#3ae070'
            o.hide_render = c != want
    pose(4)
    if name:
        K.anim(name, (U(run[0]) - 3, U(run[-1]) + 3, SY(zs[0]) - 3, SY(zs[0]) + 3), m + 2, 1.2, lambda i: pose((i + 4) % (m + 2)))
        K.glow(U((x0 + x1) / 2), SY((z0 + z1) / 2), 40, '#8affb0', .10)
    if power:
        light('AREA', ((x0 + x1) / 2, -.55, z1 + .3), power * max(1, w / 3), '#e8f4e0', w * .9, (math.radians(35), 0, 0), .2)


def block_bells(K, u0, u1, y, names=('SHED 3', 'TUNNEL', 'YARD'), c='#7a4426', name='block'):
    """shelf with block instruments: arched wooden cases with a dial whose needle jumps between green, white and red, a brass bell on each. 16 u apiece, 27 high; y = the shelf"""
    g, x0, x1, z, go = G('block instruments'), X(u0), X(u1), Z(y), _bra()
    wd, wd2 = wood(c, rough=.3), wood(shade(c, -.25), rough=.35)
    g.box(x0 - .04, x1 + .04, -.36, 0, z - .045, z, wd2)
    for a in (x0 + .06, x1 - .10):
        g.prism([(-.30, z - .045), (0, z - .28), (0, z - .045)], a, a + .04, iron())
    n, ne = len(names), []
    W = (x1 - x0) / n
    for k, t in enumerate(names):
        x, w, h = x0 + W * (k + .5), min(.23, W * .42), .56
        arch = [(-w, 0), (w, 0), (w, h - w * .62)] + [(w * math.cos(a), h - w * .62 + w * .62 * math.sin(a)) for a in (i * math.pi / 10 for i in range(1, 10))] + [(-w, h - w * .62)]
        g.slab([(x + a, z + b) for a, b in arch], -.27, -.03, wd)
        g.slab([(x + a * 1.08, z + b * .06) for a, b in ((-w, 0), (w, 0), (w, .9), (-w, .9))], -.30, -.03, wd2)
        zc, q = z + h * .60, w * .66
        g.lathe([(0, -.274), (q, -.274)], x, 0, zc, flat('#f4ecd8', .4), 26, 'y')
        for a0, a1, cc in ((2.45, 1.85, '#3aa85a'), (1.85, 1.29, '#ffffff'), (1.29, .69, '#d8302a')):   # sectors
            m = 5
            for i in range(m):
                b0, b1 = a0 + (a1 - a0) * i / m, a0 + (a1 - a0) * (i + 1) / m
                g.poly([(x + q * .34 * math.cos(b0), -.277, zc - q * .3 + q * .34 * math.sin(b0)), (x + q * 1.05 * math.cos(b0), -.277, zc - q * .3 + q * 1.05 * math.sin(b0)), (x + q * 1.05 * math.cos(b1), -.277, zc - q * .3 + q * 1.05 * math.sin(b1)), (x + q * .34 * math.cos(b1), -.277, zc - q * .3 + q * .34 * math.sin(b1))][::-1], flat(cc, .4))
        g.lathe([(q, -.272), (q * 1.14, -.272), (q * 1.14, -.290), (q, -.290)], x, 0, zc, go, 26, 'y')
        _plaque(g, t, x, z + .105, w * 1.7, .115, -.275, '#f0d080', '#2a1410', BEBAS, .80)
        g.lathe([(.095, .0), (.092, .025), (.070, .065), (.030, .088), (0, .092)], x, -.15, z + h + .035, go, 20)
        g.tube([(x, -.15, z + h), (x, -.15, z + h + .15)], .010, go, 6)
        g.ball(x, -.15, z + h + .15, .017, go, 7)
        g.tube([(x + .13, -.15, z + h - .02), (x + .135, -.15, z + h + .06), (x + .10, -.15, z + h + .075)], .007, _ste(), 5)
        b = G('block needle')
        b.poly([(-.010, 0, -q * .15), (.010, 0, -q * .15), (.004, 0, q * 1.12), (-.004, 0, q * 1.12)], _dark())
        b.lathe([(.020, 0), (.020, -.010), (0, -.012)], 0, 0, 0, go, 10, 'y')
        ne += b.build([(x, -.282, zc - q * .3)])
    g.build()
    seq = (0, 0, -.55, -.62, .58, .52)

    def pose(i):
        for k, o in enumerate(ne):
            o.rotation_euler = (0, seq[(i + k * 2) % 6], 0)
    pose(0)
    if name:
        K.anim(name, geo.bounds(ne, 4.), 6, 3, pose, wait=[4, 11], runs=1)


def wall_phone(K, u, y, c='#7a4426', numbers=('DINER 12', 'DOC 7', 'NOT GREYLINE'), name=None):
    """old wall telephone in an oak box: two bells, black mouthpiece, receiver on its hook, crank, numbers pencilled on the wall beside it. 11 u wide, 20 high; name = it rings now and
    then (the bells shiver)"""
    g, x, z, go, bk = G('wall telephone'), X(u), Z(y), _bra(), flat('#1c1a20', .25, .7)
    wd = wood(c, rough=.3)
    g.box(x - .15, x + .15, -.17, 0, z - .24, z + .24, wd)
    g.box(x - .17, x + .17, -.19, 0, z + .24, z + .265, wood(shade(c, -.2), rough=.3))
    g.box(x - .17, x + .17, -.03, 0, z - .34, z + .34, wood(shade(c, -.2), rough=.3))
    g.prism([(-.26, z - .27), (0, z - .27), (0, z - .24), (-.17, z - .24)], x - .15, x + .15, wd)
    g.lathe([(.052, -.17), (.050, -.18), (.022, -.19), (.020, -.27), (.050, -.32), (.056, -.325), (.036, -.31), (0, -.29)], x, 0, z - .02, bk, 18, 'y')
    g.tube([(x - .15, -.10, z + .05), (x - .22, -.10, z + .06), (x - .23, -.10, z + .09)], .010, go, 6)
    g.tube([(x - .225, -.12, z + .09), (x - .225, -.12, z - .12)], [.024, .030], bk, 12)
    g.lathe([(.040, .0), (.048, -.045), (.040, -.05), (0, -.03)], x - .225, -.12, z - .115, bk, 14)
    g.wire((x - .225, -.12, z + .09), (x - .13, -.12, z - .24), .16, .008, bk, 10)
    g.tube([(x + .15, -.10, z + .02), (x + .20, -.10, z + .02), (x + .20, -.10, z - .06), (x + .25, -.10, z - .06)], .010, go, 6)
    g.ball(x + .262, -.10, z - .06, .022, bk, 8)
    g.build()
    b = G('bells')
    for s in (-1, 1):
        b.lathe([(0, -.050), (.030, -.045), (.052, -.020), (.054, 0)], x + s * .070, -.172, z + .145, go, 16, 'y')
    b.ball(x, -.20, z + .145, .013, _ste(), 7)
    o = b.build([(0, 0, 0)])
    if numbers:
        r = R()
        for k, t in enumerate(numbers):
            _word(t, x + .34, z + .22 - k * .175, .120, '#3a3440', -.004, MARKER, w=min(.95, .080 * len(t)), align='LEFT', rot=r.uniform(-.05, .05))
    if name:
        def pose(i):
            for q in o:
                q.location.x = (0, .010, -.010, .008)[i]
        K.anim(name, geo.bounds(o, 1.), 4, 14, pose, wait=[25, 60], runs=5)


@_art
def _skull_art(w=170, h=190, c='#f0ece0', seed=2):
    """a skull drawn quickly in chalk"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def chalky(pts, q=8):
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            n = int(max(abs(xb - xa), abs(yb - ya)) / 2) + 1
            for i in range(n):
                x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
                for _ in range(4):
                    a, b = x + r.gauss(0, q * .42), y + r.gauss(0, q * .42)
                    e = r.uniform(1.2, 3.2)
                    d.ellipse((a - e, b - e, a + e, b + e), fill=c)
    ell = lambda x, y, rx, ry, a0=0, a1=360, n=26: [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    cx = w
    chalky(ell(cx, 128, 104, 98, 145, 395), 9)
    chalky([(cx - 84, 184), (cx - 64, 214), (cx - 60, 262), (cx + 60, 262), (cx + 64, 214), (cx + 86, 184)], 9)
    for s in (-1, 1):
        chalky(ell(cx + s * 42, 140, 24, 28), 8)
        chalky(ell(cx + s * 42, 140, 9, 11), 8)
    chalky([(cx - 10, 194), (cx, 174), (cx + 10, 194)], 6)
    for k in (-34, -12, 12, 34):
        chalky([(cx + k, 228), (cx + k, 260)], 6)
    chalky([(cx - 128, 292), (cx + 128, 352)], 9)
    chalky([(cx + 128, 292), (cx - 128, 352)], 9)
    return im.resize((w, h), Image.LANCZOS)


def _knife(g, x, z, k, up, handle='#1c1a20', y=-.05):
    """knife switch: two copper blades between brass jaws, a bar handle; k = size, 1 = .36 m high"""
    go, cu, po = _bra(), metal('#e08a50', .25, 0., .15, .6), flat('#efe8da', .25, .5)
    g.box(x - .10 * k, x + .10 * k, y - .012, y, z - .17 * k, z + .17 * k, flat('#d8d0c0', .3, .5))
    for s in (-1, 1):
        for zz in (.12, -.10):
            g.box(x + s * .055 * k - .022 * k, x + s * .055 * k + .022 * k, y - .040 * k, y - .010, z + zz * k - .026 * k, z + zz * k + .026 * k, go)
        a, b = x + s * .055 * k - .011 * k, x + s * .055 * k + .011 * k
        if up:
            g.box(a, b, y - .062 * k, y - .030 * k, z - .11 * k, z + .155 * k, cu)
        else:                                                          # swung open, towards the viewer and down
            g.prism([(y - .035 * k, z - .115 * k), (y - .035 * k, z - .075 * k), (y - .25 * k, z - .125 * k), (y - .25 * k, z - .165 * k)][::-1], a, b, cu)
    yb, zb = (y - .075 * k, z + .165 * k) if up else (y - .26 * k, z - .145 * k)
    g.box(x - .075 * k, x + .075 * k, yb - .018 * k, yb + .022 * k, zb - .022 * k, zb + .022 * k, flat(handle, .3, .5))
    return yb, zb


def breaker_panel(K, u0, u1, y0, y1, at=None, big='4-C', thrown=False, skull=True, pipes=True, warn='DO NOT', name='breaker'):
    """slate switchboard with numbered knife switches 1-A .. and one big breaker with a red handle painted over twice, a chalk skull under it (at = its middle in u, default right of the
    centre). thrown=True: pulled down, its lamp green instead of red, sparks gone. Best 100 to 170 u wide and 60 to 95 high"""
    g, x0, x1, z0, z1, r = G('breaker panel'), X(u0), X(u1), Z(y1), Z(y0), R()
    ir, sl, w, h = paint('#3a4650', .45, .4, .5), stone('#444a58', .45, .4, .35, False, .06), x1 - x0, z1 - z0
    bx, F = X(at) if at is not None else x0 + w * .62, .085           # F = how far the slate stands off the wall
    bw = min(1.15, w * .36)
    g.box(x0, x1, -F, 0, z0, z1, sl)
    for a, b, c, e in ((x0 - .05, x0 + .02, z0 - .05, z1 + .05), (x1 - .02, x1 + .05, z0 - .05, z1 + .05), (x0, x1, z0 - .05, z0 + .02), (x0, x1, z1 - .02, z1 + .05)):
        g.box(a, b, -F - .035, 0, c, e, ir)
    for a in (bx - bw / 2, bx + bw / 2):
        if x0 + .1 < a < x1 - .1:
            g.box(a - .015, a + .015, -F - .025, -F + .01, z0 + .02, z1 - .02, ir)
    if pipes:                                                          # conduits fan out into the ceiling
        for k in range(max(4, int(w / .34))):
            a = x0 + .14 + (w - .28) * k / (max(4, int(w / .34)) - 1)
            b = a + (a - (x0 + x1) / 2) * .25
            g.tube([(a, -.05, z1 + .03), (a, -.05, z1 + .22), (b, -.05, z1 + .52), (b, -.05, z1 + 4.)], .030 if k % 3 else .045, galv() if k % 4 else paint('#a8302a', .4, .3, .5), 8)
            g.lathe([(.055, .02), (.055, .07), (.04, .09)], a, -.05, z1, _bra(), 10)
    cells, W, H = [], .42, .52
    for a0, a1 in ((x0 + .06, bx - bw / 2 - .02), (bx + bw / 2 + .02, x1 - .06)):
        n = int((a1 - a0) / W)
        m = max(1, int((h - .06) / H))
        for i in range(n):
            for j in range(m):
                cells.append((a0 + (a1 - a0) * (i + .5) / n, z1 - .04 - (h - .08) * (j + .5) / m, j, i, a0 > bx))
    left = max([c[3] for c in cells if not c[4]] + [-1]) + 1
    for x, z, j, i, right in cells:
        t = f'{j + 1}-{"ABCDEFGH"[i + (left if right else 0)]}'
        if t == big:
            t = f'{j + 1}-{"ABCDEFGH"[(i + left + 3) % 8]}'
        _knife(g, x, z + .045, .95, r.random() < .72, y=-F)
        _plaque(g, t, x, z - .185, .24, .125, -F - .002, '#f0d080', '#2a1410', BEBAS, .88)
    zc = z0 + h * .62
    k = min(2.8, h * .53 / .36)
    yb, zb = _knife(g, bx, zc, k, not thrown, '#d8241e', -F)
    red2 = flat('#a8181a', .25, .7)                                    # the big handle: a red bar with a grip, two coats of paint
    g.tube([(bx - .075 * k, yb - .03, zb), (bx - .055 * k, yb - .12, zb + .02), (bx + .055 * k, yb - .12, zb + .02), (bx + .075 * k, yb - .03, zb)], .036, flat('#e02a20', .2, .8), 10)
    for e, q in ((-.045, .05), (.012, .035), (.038, .06)):             # runs of the second coat
        g.tube([(bx + e * k, yb - .152, zb + .02), (bx + e * k, yb - .154, zb - q)], [.012, .007], red2, 5)
    _plaque(g, big, bx, z0 + h * .925, bw * .56, min(.25, h * .12), -F - .004, '#f2d34a', INK, ALFA, .78, ir)
    lx = bx + bw * .37
    lc = '#3ae070' if thrown else '#ff3a28'
    g.lathe([(.062, 0), (.062, -.025), (.050, -.028)], lx, -F, z0 + h * .93, _bra(), 16, 'y')
    with grab() as o:
        q = G('breaker lamp')
        q.lathe([(0, -.060), (.034, -.050), (.050, -.025)], lx, -F, z0 + h * .93, emit(lc, 11, 3.6), 14, 'y')
        q.build()
        light('POINT', (lx, -F - .17, z0 + h * .93), 3, lc, .04)
    g.build()
    if skull:
        s = min(.60, h * .29)
        _pic(_skull_art(), bx, z0 + s * .62, s * .92, s * 1.03, y=-F - .012, rough=.95, fade=.05)
    if warn:
        for s, t in zip((-1, 1), warn.split()):
            _word(t, bx + s * bw * .37, z0 + h * .10, min(.15, h * .09), '#e8b428', -F - .004, STENCIL, w=bw * .20)
    if name and not thrown:
        K.flicker(name, (U(lx) - 7, U(lx) + 7, SY(z0 + h * .93) - 7, SY(z0 + h * .93) + 9), o, 'blink', period=1.6, duty=.6)
        K.add_ambient('sparks', U(bx), SY(zc + .1, -.2), rate=.12)
    K.glow(U(lx), SY(z0 + h * .93), 18, lc, .16)


def stove(K, u, y=224, top='kettle', pipe=-20, socks=True, scuttle=True, c='#2c2a30', power=30, name='stove'):
    """pot-bellied iron stove with fire flickering behind its door, stovepipe up to screen line `pipe`, coal scuttle and poker. top: kettle (steams), chowder (big pot whose lid
    rattles, ladle), None. socks = a pair drying on the pipe. 24 u wide with the scuttle, 32 high without the pipe; y = its feet"""
    g, x, ir, go = G('stove'), X(u), flat(c, .45, .5), _bra()
    d = D(y) + .32
    g.box(x - .42, x + .42, d - .36, d + .40, 0, .025, _ste())
    for a in (.75, 2.4, 3.9, 5.5):
        g.tube([(x + .17 * math.cos(a), d + .17 * math.sin(a), .22), (x + .25 * math.cos(a), d + .25 * math.sin(a), .16), (x + .23 * math.cos(a), d + .23 * math.sin(a), .025)], .024, ir, 6)
    g.lathe([(.18, .18), (.21, .20), (.21, .30), (.17, .32), (.22, .38), (.285, .50), (.300, .60), (.275, .72), (.20, .84), (.175, .90), (.25, .93), (.26, .955), (.24, .965), (0, .965)], x, d, 0, ir, 34)
    for z, q in ((.31, .195), (.60, .306), (.875, .190)):
        g.lathe([(q, z - .012), (q + .014, z), (q, z + .012)], x, d, 0, ss('#8a9098'), 34)
    # door with mica windows
    yy = d - .305
    g.slab([(x - .125, .46), (x + .125, .46), (x + .125, .66)] + [(x + .125 * math.cos(a), .66 + .065 * math.sin(a)) for a in (i * math.pi / 8 for i in range(1, 8))] + [(x - .125, .66)], yy, yy + .05, flat(shade(c, .10), .4, .5))
    g.tube([(x + .12, yy - .02, .60), (x + .17, yy - .06, .60)], .011, go, 6)
    g.box(x - .10, x + .10, d - .222, d - .19, .22, .29, _dark())
    sets, r = [], R()
    for i in range(4):
        q = G('mica')
        for a in (-.055, .030):
            for zz, hh in ((.49, .075), (.585, .085)):
                q.box(x + a - .010, x + a + .038, yy - .006, yy - .001, zz, zz + hh, emit(r.choice(['#ff7a20', '#ffb040', '#ff5a18', '#ffd070']), 9, r.choice((2.2, 3., 3.8))))
        for a in (-.07, -.03, .01, .05):
            q.box(x + a, x + a + .018, d - .228, d - .222, .235, .28, emit('#ff6a20', 7, r.choice((1.6, 2.6, 3.2))))
        sets.append([q.build()])
    _flicking(name, sets, 7)
    if name:
        K.glow(U(x), SY(.55, yy), 26, '#ff8a3a', .20, flicker='flame')
    if power:
        light('AREA', (x, yy - .10, .50), power, '#ff8030', .25, (math.radians(-70), 0, 0), .2)
    # pipe
    pz = Z(pipe, d + .13)
    g.tube([(x, d + .13, .95), (x, d + .13, pz)], .075, flat(shade(c, .06), .4, .6), 18)
    for z in (1.02, 1.62, 2.22, 2.82, 3.42):
        if z < pz:
            g.lathe([(.077, z), (.085, z + .012), (.085, z + .03), (.077, z + .042)], x, d + .13, 0, flat(shade(c, .16), .4, .6), 18)
    g.tube([(x + .07, d + .10, 1.42), (x + .16, d + .06, 1.42), (x + .16, d + .06, 1.36)], .010, go, 6)
    if socks:
        g.tube([(x - .30, d + .02, 1.55), (x + .30, d + .02, 1.55)], .009, _ste(), 5)
        for s, a in ((-1, -.20), (1, -.10)):
            m, t = cloth('#c8302e', '#efe6d0', .05), x + a
            g.sheet(lambda e, v: (t - .035 + .07 * e, d - .005 - .008 * math.sin(e * 3.1), 1.555 - (.20 + .012 * s) * v), 4, 4, m)
            g.poly([(t - .035, d - .010, 1.36), (t + .035, d - .010, 1.36), (t + .100, d - .010, 1.325), (t + .100, d - .010, 1.29), (t - .020, d - .010, 1.29)][::-1], m)
    lid = []
    if top == 'kettle':
        _kettle(g, x - .02, d - .02, .967, .165)
        K.add_ambient('steam', U(x + .20), SY(1.24, d), rate=.9)
    elif top == 'chowder':
        m, zz = paint('#28508a', .25, .25, .3, under='#d8d0c0', coat=.3), .967
        g.lathe([(.20, 0), (.215, .02), (.215, .24), (.20, .24), (.20, .19), (0, .19)], x, d - .02, zz, m, 28)
        g.lathe([(.217, .225), (.224, .235), (.217, .245)], x, d - .02, zz, flat('#efe8da', .3), 28)
        g.lathe([(0, .200), (.198, .196)][::-1], x, d - .02, zz, flat('#f4e4b8', .3, .6), 22)
        for k in range(9):
            a, e = k * 2.4, .05 + .013 * k
            g.ball(x + e * math.cos(a), d - .02 + e * math.sin(a), zz + .205, .020, flat(('#e88a30', '#fff4d8', '#6ab04a')[k % 3]), 6, rz=.012)
        for s in (-1, 1):
            g.tube([(x + s * .215, d - .05, zz + .17), (x + s * .27, d - .05, zz + .17), (x + s * .27, d + .01, zz + .17), (x + s * .215, d + .01, zz + .17)], .012, _dark(), 6)
        g.tube([(x + .06, d - .06, zz + .20), (x + .24, d - .08, zz + .42), (x + .26, d - .08, zz + .40)], .010, _ste(), 6)
        q = G('pot lid')
        q.lathe([(.222, 0), (.20, .025), (.03, .05), (.03, .08), (0, .085)], 0, 0, 0, m, 26)
        lid = q.build([(x - .06, d + .03, zz + .25)])
        K.add_ambient('steam', U(x), SY(zz + .32, d), rate=1.6)

        def pose(i):
            for o in lid:
                o.rotation_euler = (0, -.16 + (0, .05, -.03, .06)[i], 0)
                o.location.z = zz + .262 + (0, .008, 0, .012)[i]
        pose(0)
        if name:
            K.anim(name + '_lid', geo.bounds(lid, 1.5), 4, 9, pose, wait=[1, 4], runs=3)
    if scuttle:
        sx, sy = x + .56, d - .06
        g.lathe([(.10, 0), (.14, .16), (.17, .24), (.155, .24), (.12, .10), (0, .09)], sx, sy, 0, paint('#3a3a44', .4, .5, .6, under='#8a5a3a'), 18)
        for k in range(12):
            a, e = k * 2.4, .035 * math.sqrt(k)
            g.ball(sx + e * math.cos(a), sy + e * math.sin(a), .185 + .02 * (k % 3), .036, _dark(), 5, rz=.030)
        g.tube([(sx - .15, sy, .22), (sx - .10, sy, .36), (sx + .10, sy, .36), (sx + .15, sy, .22)], .008, _ste(), 5)
        g.tube([(sx + .05, sy - .02, .20), (sx + .19, sy - .02, .50)], .011, wood('#a8784a'), 6)
        g.tube([(x - .42, d + .25, .03), (x - .36, d + .28, .74), (x - .31, d + .28, .76)], .009, _ste(), 5)
    g.build()


def _kettle(g, x, y, z, r=.12, c=None):
    m = _cop() if c is None else flat(c, .3, .5)
    g.lathe([(r * .92, 0), (r * 1.08, r * .25), (r * 1.0, r * .8), (r * .6, r * 1.25), (r * .30, r * 1.35), (0, r * 1.42)], x, y, z, m, 24)
    g.ball(x, y, z + r * 1.50, r * .13, _dark(), 8)
    g.tube([(x + r * .9, y, z + r * .55), (x + r * 1.35, y, z + r * .95), (x + r * 1.65, y, z + r * 1.50)], [r * .24, r * .15, r * .10], m, 9)
    g.tube([(x - r * .72, y, z + r * 1.0), (x - r * .80, y, z + r * 1.9), (x, y, z + r * 2.25), (x + r * .70, y, z + r * 1.9), (x + r * .66, y, z + r * 1.05)], r * .075, _dark(), 7)


def pigeon_holes(K, u0, u1, y0, y1, odd='GREYLINE', c='#8a5a34', label=''):
    """rack of pigeon-holes (9 u each) stuffed with slips and rolled papers; in one of them a smooth grey envelope that does not belong here (odd = the name on it, None = without)"""
    g, x0, x1, z0, z1, r = G('pigeon holes'), X(u0), X(u1), Z(y1), Z(y0), R()
    wd, wd2 = wood(c, rough=.45), flat(shade(c, -.55), .9)
    n, m = max(2, round((x1 - x0) / .32)), max(2, round((z1 - z0) / .27))
    W, H = (x1 - x0) / n, (z1 - z0) / m
    g.box(x0, x1, -.02, 0, z0, z1, wd2)
    for i in range(n + 1):
        a = x0 + W * i
        g.box(a - .010, a + .010, -.24, -.02, z0, z1, wd)
    for j in range(m + 1):
        a = z0 + H * j
        g.box(x0 - .02, x1 + .02, -.25, -.02, a - .010, a + .010, wd)
    if label:
        _plaque(g, label, (x0 + x1) / 2, z1 + .11, min(x1 - x0, 1.2), .18, -.03, '#f0d080', '#2a1410', BEBAS, .78)
    hot = (r.randrange(1, n) if n > 2 else 1, r.randrange(m - 1) + (1 if m > 2 else 0))
    for i in range(n):
        for j in range(m):
            a, b = x0 + W * i + .02, z0 + H * j + .012
            if odd and (i, j) == hot:
                g.poly([(a + .01, -.27, b), (a + W * .74, -.27, b), (a + W * .74 + .03, -.17, b + H * .70), (a + .04, -.17, b + H * .70)], flat('#a8aeb8', .4))
                _pic(_note(odd, '#a8aeb8', '#28303c', BARLOW, 150, 60), a + W * .39, b + H * .32, W * .60, W * .24, y=-.245, rot=-.02)
                continue
            for k in range(r.randint(0, 4)):
                p = a + r.uniform(0, W * .45)
                q = r.uniform(.35, .85) * H
                if r.random() < .22:
                    g.tube([(p + .04, -.27, b + .035), (p + .04, -.04, b + .035)], .030, flat(r.choice(PAPER), .8), 10)
                else:
                    g.poly([(p, -.215 + .02 * k, b), (p + W * .40, -.215 + .02 * k, b), (p + W * .40, -.20 + .02 * k, b + q), (p, -.20 + .02 * k, b + q)], flat(r.choice(PAPER + ('#f2d88a', '#cfe0d0')), .85))
                    if r.random() < .5:
                        g.box(p + .02, p + W * .3, -.218 + .02 * k, -.216 + .02 * k, b + q * .55, b + q * .68, flat(r.choice([RED, BLU, '#6a6470'])))
    g.build()


@_art
def _chart_art(rows, w, h, bg, fg, head, font_, accent=''):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    n = len(rows)
    H = (h - 18) / (n + .5)
    y = 9
    for k, t in enumerate(rows):
        q = H * (1.5 if k == 0 else 1.)
        hot = accent and accent in t
        if hot:
            d.rectangle((8, y + 1, w - 8, y + q - 1), fill=head)
        if '>' in t:
            a, b = [s.strip() for s in t.split('>')]
            f = fit(d, a + '    ' + b, font_, w * .88, q * .96)
            oy = q / 2 - sum(d.textbbox((0, 0), 'H', font=f)[1::2]) / 2
            d.text((w * .06, y + oy), a, font=f, fill=bg if hot else fg)
            d.text((w * .94 - d.textlength(b, font=f), y + oy), b, font=f, fill=bg if hot else fg)
        else:
            _at(d, t, font_, q * (.98 if k else .90), w / 2, y + q / 2, head if k == 0 else bg if hot else fg, w * .90)
        if k == 0:
            d.line((w * .06, y + q - 1, w * .94, y + q - 1), fill=fg, width=3)
        y += q
    d.rectangle((3, 3, w - 4, h - 4), outline=fg, width=2)
    return im


def chart(K, u, y, rows=('LEVERS', '4 > SHED 3', '7 > TUNNEL', '9 > DO NOT'), w=.95, h=None, bg='#f4ecd8', fg=INK, head=RED, frame='brass', font_=BEBAS, accent='', d=0.):
    """framed printed sheet (lever chart, rules, prices, opening hours): rows = (HEADING, 'LEFT > RIGHT', 'one line', ..), the row that contains `accent` is printed white on red.
    u, y = its middle, w metres wide; a line can be read from .13 m height. frame: brass, None or a wood colour"""
    h = h or .17 * (len(rows) + .5)
    x, z = X(u), Z(y, d)
    if frame:
        g, m = G('chart frame'), _bra() if frame == 'brass' else wood(frame, rough=.4)
        for a, b, c, e in ((-w / 2 - .03, -w / 2 + .005, -h / 2 - .03, h / 2 + .03), (w / 2 - .005, w / 2 + .03, -h / 2 - .03, h / 2 + .03), (-w / 2, w / 2, -h / 2 - .03, -h / 2 + .005), (-w / 2, w / 2, h / 2 - .005, h / 2 + .03)):
            g.box(x + a, x + b, d - .035, d, z + c, z + e, m)
        g.build()
    _pic(_chart_art(tuple(rows), int(w * 230), int(h * 230), bg, fg, head, font_, accent), x, z, w, h, y=d - .015, rough=.6)


# ================================================================================================= ARCADE
ARCADE = ('IRON HARE', 'SKY DOCKER', 'CAT BURGLAR', 'LAST TRAM', 'SOUP DIVER', 'OUT OF ORDER')
_LOOK = (('#c8402e', '#ffd84a'), ('#2a62d8', '#ff9a3a'), ('#6a34c8', '#ffe04a'), ('#1f8a5a', '#ffd84a'), ('#e87a28', '#fff0b0'), ('#5a5a6a', '#c8c8d8'))
_DIG = dict(zip('0123456789', ('111101101101111', '010110010010111', '111001111100111', '111001111001111', '101101111001001', '111100111001111', '111100111101111', '111001010010010', '111101111101111', '111101111001111')))
_HARE = ('.......gg.gg....', '......gw.gw.....', '......gg.gg.....', '.......gggg.....', '.......ggggg....', '..ggggggggrgg...', '.gggsggggggggk..', 'wgggggsggggg....', 'wggsgggggggg....', '.ggggggggg......')
_CAT = ('...........k..k.', '.k.........kkkk.', 'k..........wkwk.', 'k..........kkkkp', 'k.........kkkkk.', '.kkkkkkkkkkkkk..', '..kkkkkkkkkkk...', '..kkkkkkkkkk....')


def _glass(c, k=1.):
    """neon glass: as bright as it gets without turning white"""
    r, g, b = lin(c)
    return emit(c, 7. * k, round((3.05 - 1.4 * (.2126 * r + .7152 * g + .0722 * b)) * k, 2))


def _stamp(d, x, y, rows, pal, k=1):
    """pixel figure: one letter = one colour"""
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c in pal:
                d.rectangle((x + i * k, y + j * k, x + i * k + k - 1, y + j * k + k - 1), fill=pal[c])


@_art
def _game_art(k, i, w=64, h=48, q=4):
    """picture i of 8 of game k in big pixels"""
    r = random.Random(k * 11 + 3)
    im = Image.new('RGBA', (w, h), '#0a0618')
    d = ImageDraw.Draw(im)
    B = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=c)
    if k == 0:                                                         # a steel hare jumps over cog wheels
        for y, c in ((0, '#1c1458'), (12, '#3a1c74'), (22, '#6a2880'), (31, '#b03a78')):
            B(0, y, w, h, c)
        d.ellipse((44, 4, 57, 17), fill='#ffe8a0')
        for x, a in ((0, 14), (12, 20), (22, 11), (36, 17), (48, 22), (58, 12)):
            X_ = (x - i) % 72 - 8
            B(X_, 38 - a, X_ + 8, 38, '#2a1048')
            B(X_ + 2, 40 - a, X_ + 3, 41 - a, '#ffd84a')
        B(0, 38, w, h, '#e8642a')
        B(0, 38, w, 39, '#ffd84a')
        for x in range(-(i * 4) % 8 - 8, w, 8):
            B(x, 43, x + 3, 44, '#a83a1c')
        gx = 62 - i * 8
        d.ellipse((gx - 5, 28, gx + 6, 39), fill='#d8dce8', outline='#5a6070')
        for a in range(4):
            t = a * .785 + i * .4
            d.line((gx + .5 - 6 * math.cos(t), 33.5 - 6 * math.sin(t), gx + .5 + 6 * math.cos(t), 33.5 + 6 * math.sin(t)), fill='#d8dce8', width=2)
        B(gx - 1, 32, gx + 1, 34, '#5a6070')
        y = 14 - (0, 1, 7, 12, 13, 9, 2, 0)[i]
        _stamp(d, 5, y, _HARE + ((('..gg....gg......', '.gg......gg.....') if i % 2 else ('...ggg.ggg......', '....gg.gg.......')) if i in (0, 1, 6, 7) else ('.gg........gg...', 'gg..........gg..')), dict(g='#a8e0f0', s='#4a8ab8', w='#ffffff', r='#ff3a2a', k='#102040'), 2)
    elif k == 1:                                                       # an airship creeps towards its mast
        for y, c in ((0, '#1a5ad0'), (16, '#3a86ea'), (28, '#7ab8f8')):
            B(0, y, w, h, c)
        for x, y in ((8, 24), (30, 9), (52, 30)):
            X_ = (x - i * 2) % 76 - 10
            d.ellipse((X_, y, X_ + 12, y + 5), fill='#ffffff')
            d.ellipse((X_ + 4, y - 3, X_ + 10, y + 3), fill='#ffffff')
        for x in range(0, w, 7):
            B(x, 42 - r.randint(0, 5), x + 5, h, '#20306a')
        d.line((55, h, 57, 12), fill='#e8342a', width=2)
        d.line((61, h, 59, 12), fill='#e8342a', width=2)
        for y in range(14, 46, 5):
            d.line((55, y + 4, 61, y), fill='#ffffff')
        B(56, 8, 60, 11, '#ffe04a' if i % 2 else '#ff5a2a')
        x, y = 1 + i * 2, 12 + (0, 1, 2, 3, 2, 1, 0, -1)[i]
        d.polygon([(x, y + 1), (x + 7, y + 6), (x, y + 12)], fill='#c83a1a')
        d.ellipse((x + 2, y, x + 36, y + 13), fill='#ff9a2a', outline='#7a3a10')
        d.ellipse((x + 6, y + 2, x + 28, y + 6), fill='#ffc86a')
        B(x + 14, y + 13, x + 25, y + 17, '#7a3a10')
        for a in (16, 19, 22):
            B(x + a, y + 14, x + a + 1, y + 15, '#ffe890')
        d.line((x + 19, y + 18, x + 19 - i % 3, y + 25), fill='#102040')
        B(x + 15 - i % 3, y + 25, x + 23 - i % 3, y + 31, '#e8c078')
        d.line((x + 15 - i % 3, y + 28, x + 23 - i % 3, y + 28), fill='#8a5a2a')
    elif k == 2:                                                       # a masked cat walks over a roof with a sack of fish
        B(0, 0, w, h, '#1a1050')
        for _ in range(16):
            d.point((r.randrange(w), r.randrange(24)), fill='#b8b0ff')
        d.ellipse((22, 1, 56, 35), fill='#ffe488')
        d.ellipse((30, 8, 36, 13), fill='#f0c860')
        d.ellipse((42, 18, 50, 24), fill='#f0c860')
        d.polygon([(0, 38), (w, 34), (w, h), (0, h)], fill='#7a2a5a')
        for y in range(38, h, 4):
            for x in range(-4 + (y % 8), w, 8):
                d.line((x, y + 3 - x * .06, x + 5, y + 3 - x * .06), fill='#a83a6a')
        a = .5 + .16 * i
        d.polygon([(63, 47), (63 - 70 * math.cos(a), 47 - 70 * math.sin(a)), (63 - 70 * math.cos(a + .16), 47 - 70 * math.sin(a + .16))], fill='#fff8c0')
        x, y = 8 + i * 2, 14 - i // 4
        d.ellipse((x + 2, y - 4, x + 18, y + 12), fill='#e8a030', outline='#140c20')
        d.polygon([(x + 6, y - 2), (x + 2, y - 9), (x + 9, y - 7), (x + 13, y - 11), (x + 12, y - 2)], fill='#7af0ff')
        _stamp(d, x, y, _CAT + (('..kk.kk..kk.k...', '.kk...k.kk...k..') if i % 2 else ('...kkk....kkk...', '...kk......kk...')), dict(k='#140c20', w='#ffffff', p='#ff8ab0'), 2)
    elif k == 3:                                                       # the tram leaves, a man runs after it
        for y, c in ((0, '#ff6a4a'), (10, '#ff9a4a'), (20, '#ffc860')):
            B(0, y, w, h, c)
        for x, a in ((0, 20), (14, 26), (26, 17), (40, 24), (54, 19)):
            X_ = (x + i * 2) % 76 - 12
            B(X_, 38 - a, X_ + 11, 38, '#7a3a7a')
            for q_ in (2, 7):
                B(X_ + q_, 41 - a, X_ + q_ + 1, 43 - a, '#ffe890')
        B(0, 38, w, h, '#4a3a5a')
        B(0, 41, w, 41, '#c8c8d8')
        B(0, 45, w, 45, '#c8c8d8')
        X_ = (20 + i * 8) % 64
        B(X_, 6, X_ + 1, 38, '#2a1838')
        d.line((14, 13, 24, 4), fill='#2a1838')
        d.line((0, 4, w, 4), fill='#2a1838')
        if i % 3 == 0:
            B(23, 2, 26, 5, '#ffffff')
        y = 13 + i % 2
        B(1, y, 40, y + 25, '#d8263a')
        B(3, y - 2, 38, y, '#f0e0c0')
        B(1, y + 14, 40, y + 16, '#ffd84a')
        for x in (3, 12, 21, 30):
            B(x, y + 4, x + 6, y + 11, '#a0f0ff')
        B(23, y + 6, 25, y + 11, '#2a1838')
        for x in (8, 30):
            d.ellipse((x, y + 21, x + 7, y + 28), fill='#1a1428')
        x, y = 47 + (i % 4), 21 + (i % 2)
        B(x + 2, y, x + 6, y + 4, '#ffc8a0')
        B(x + 1, y - 2, x + 7, y, '#2a62d8')
        B(x + 1, y + 5, x + 7, y + 12, '#2a62d8')
        d.line((x + 1, y + 6, x - 5, y + 2), fill='#ffc8a0', width=2)
        for q_ in ((-3, 5), (8, 3), (0, 0), (5, -3))[i % 4],:
            d.line((x + 3, y + 13, x + 3 + q_[0], y + 20), fill='#1a1428', width=2)
            d.line((x + 5, y + 13, x + 5 + q_[1], y + 20), fill='#1a1428', width=2)
    elif k == 4:                                                       # a diver in a bowl of noodle soup
        for y, c in ((0, '#ffd890'), (6, '#f09030'), (18, '#d8701c'), (32, '#a84a14')):
            B(0, y, w, h, c)
        for j in range(4):
            pts = [(x, 14 + j * 10 + 3 * math.sin(x * .16 + j * 1.7 + i * .785)) for x in range(-2, w + 3, 3)]
            d.line(pts, fill='#ffe8a0', width=3)
        for j, (x, y) in enumerate(((50, 30), (8, 40), (56, 12))):
            y += round(2 * math.sin(i * .785 + j))
            d.ellipse((x - 6, y - 5, x + 6, y + 5), fill='#ffffff')
            d.arc((x - 3, y - 3, x + 3, y + 3), i * 45, i * 45 + 280, fill='#ff4a8a', width=2)
        x, y = 20 + round(3 * math.sin(i * .785)), 8 + i
        d.line((x + 9, 0, x + 9, y), fill='#2a1a18', width=1)
        B(x + 2, y + 13, x + 16, y + 25, '#7a4a2a')
        d.line((x + 2, y + 15, x - 5, y + 20 - (i % 2) * 5), fill='#7a4a2a', width=4)
        d.line((x + 16, y + 15, x + 23, y + 15 + (i % 2) * 5), fill='#7a4a2a', width=4)
        d.line((x + 6, y + 25, x + 3 + i % 2 * 3, y + 32), fill='#7a4a2a', width=4)
        d.line((x + 12, y + 25, x + 15 - i % 2 * 3, y + 32), fill='#7a4a2a', width=4)
        d.ellipse((x, y, x + 18, y + 15), fill='#ffd030', outline='#7a4a10')
        d.ellipse((x + 4, y + 3, x + 14, y + 12), fill='#3ac0ff', outline='#7a4a10')
        B(x + 6, y + 5, x + 7, y + 7, '#ffffff')
        for j in range(3):
            y2 = y - 3 - j * 5 - i % 4
            if y2 > 3:
                d.ellipse((x + 16 + j % 2 * 3, y2, x + 19 + j % 2 * 3, y2 + 3), outline='#fff8e0')
        if i in (3, 4, 5):
            d.line((63, 2, 40 - i, 26 + i), fill='#4a1a14', width=2)
            d.line((60, 0, 44 - i, 28 + i), fill='#4a1a14', width=2)
    else:                                                              # nothing but snow
        for y in range(0, h, 2):
            for x in range(0, w, 2):
                c = random.Random(x * 131 + y * 17 + i * 977).randrange(20, 105)
                B(x, y, x + 1, y + 1, (c, c, c + 14))
        B(0, (i * 7) % 56 - 6, w, (i * 7) % 56, '#8a8a9a')
    if k < 5:
        for j, c in enumerate('%05d' % (4120 + k * 1370 + i * 10)):
            for m, b in enumerate(_DIG[c]):
                if b == '1':
                    d.point((2 + j * 4 + m % 3, 2 + m // 3), fill='#ffffff')
        for j in range(3):
            B(w - 5 - j * 5, 2, w - 3 - j * 5, 4, '#ff3a4a')
    im = im.resize((w * q, h * q), Image.NEAREST)
    v = ImageDraw.Draw(im, 'RGBA')
    for y in range(0, h * q, q):
        v.line((0, y, w * q, y), fill=(0, 0, 0, 60))
    return im


def _topper(g, k, x, y, z, w):
    """what sits on top of a machine and tells its name from afar"""
    c, c2 = _LOOK[k]
    if k == 0:
        for s in (-1, 1):
            g.tube([(x + s * .07, y, z - .02), (x + s * .11, y, z + .14), (x + s * .15, y + .02, z + .32), (x + s * .13, y + .02, z + .42)], [.035, .062, .050, .012], ss('#c8dce8', .25), 10)
            g.tube([(x + s * .075, y - .035, z + .06), (x + s * .115, y - .040, z + .16), (x + s * .145, y - .026, z + .30)], [.012, .034, .012], flat('#ff9ab0', .5), 8)
    elif k == 1:
        g.ball(x, y, z + .20, .34, flat('#ff9a3a', .3, .5), 20, rz=.125, ry=.13)
        g.ball(x, y - .012, z + .20, .345, flat('#ffd0a0', .3, .5), 20, rz=.035, ry=.13)
        g.box(x - .12, x + .10, y - .05, y + .05, z + .02, z + .09, flat('#5a2a1c'))
        for a in (-.08, 0, .06):
            g.box(x + a, x + a + .03, y - .056, y - .05, z + .04, z + .07, emit('#ffe890', 5, 2.4))
        g.slab([(x - .36, z + .20), (x - .24, z + .20), (x - .32, z + .33), (x - .42, z + .33)], y - .01, y + .01, flat('#c8302e'))
        g.slab([(x - .42, z + .08), (x - .32, z + .08), (x - .24, z + .20), (x - .36, z + .20)], y - .01, y + .01, flat('#c8302e'))
    elif k == 2:
        m = flat('#1c1230', .4)
        for s in (-1, 1):
            g.slab([(x + s * .28 - .13, z), (x + s * .28 + .13, z), (x + s * .32, z + .23)], y - .04, y + .10, m)
            g.slab([(x + s * .28 - .07, z + .01), (x + s * .28 + .07, z + .01), (x + s * .31, z + .14)], y - .045, y - .04, flat('#ff8ab0', .5))
    elif k == 3:
        g.lathe([(.05, 0), (.05, .05), (.02, .06), (.02, .09), (.15, .10), (.145, .14), (.11, .21), (.05, .245), (0, .25)], x, y, z, _bra(), 24)
        g.ball(x, y, z + .26, .025, _bra(), 8)
        g.tube([(x + .19, y, z), (x + .21, y, z + .20), (x + .145, y, z + .15)], .012, _dark(), 6)
    elif k == 4:
        g.lathe([(.08, 0), (.10, .02), (.20, .13), (.225, .19), (.21, .19), (.18, .13), (0, .12)], x, y, z, flat('#c8302e', .25, .5), 26)
        g.lathe([(.206, .145), (.224, .183)], x, y - .003, z, flat('#ffe04a', .3), 26)
        for j in range(5):
            g.tube([(x - .16 + j * .07, y - .02, z + .16), (x - .13 + j * .07, y - .06, z + .215), (x - .09 + j * .06, y - .04, z + .17)], .018, flat('#ffe8a0', .4), 6)
        for a in (.02, .07):
            g.tube([(x + a, y, z + .16), (x + a + .24, y + .02, z + .42)], .010, wood('#8a3a28'), 5)
    else:                                                              # somebody put a cactus on the dead one
        g.lathe([(.06, 0), (.085, .11), (.095, .11), (.095, .14), (.07, .14), (0, .12)], x + .12, y, z, flat('#c86a3a', .8), 16)
        g.ball(x + .12, y, z + .24, .062, flat('#4a9a5a', .7), 10, rz=.13)
        g.tube([(x + .17, y, z + .22), (x + .22, y, z + .23), (x + .22, y, z + .31)], .024, flat('#4a9a5a', .7), 8)
        g.ball(x + .12, y - .03, z + .375, .022, flat('#ff5ab0'), 7)


def screen_wall(K, u0, u1, y=None, games=None, sign='', power=34, name='games'):
    """row of old arcade machines built against the wall, all playing: games = numbers 0 to 5 in ARCADE (5 = OUT OF ORDER, with a cactus on it). About 27 u a machine, 58 high with
    what stands on top. sign = lit words above the whole row"""
    g, x0, x1, dp, r = G('screen wall'), X(u0), X(u1), .82, R()
    d = _front(y, dp)
    n = max(1, round((x1 - x0) / .97))
    W, k0 = (x1 - x0) / n, r.randrange(5)
    if games is None:
        games = [(k0 + k) % 5 for k in range(n)]
        if n > 3:
            games[r.randrange(1, n - 1)] = 5
    B, st, sets = flat('#14101e', .45), _chr(), []
    for k in range(n):
        gm = games[k % len(games)]
        c, c2 = _LOOK[gm]
        x, w, up = x0 + W * (k + .5), min(W - .07, .92), (0, .05, -.03, .02, .07, 0)[gm]
        E, a, b, zt = paint(c, .3, .2, .3), 0, 0, 2.06 + up
        a, b = x - w / 2, x + w / 2
        prof = [(d + dp, 0), (d + .08, 0), (d + .08, .80), (d - .03, .885), (d - .02, .955), (d + .19, 1.01), (d + .19, 1.68), (d + .05, 1.74), (d + .05, zt), (d + dp, zt)]
        for s in (a, b):
            g.prism(prof[::-1], s - .022, s + .022, E)
            g.tube([(s, p - .010, q) for p, q in prof[1:9]], .013, emit(c2, 3, 1.7 if gm < 5 else .3), 5)
        g.box(a, b, d + .10, d + dp, .02, .82, E)
        for q, t in ((.08, .07), (.22, .05)):                          # slanting stripes on the belly
            g.slab([(a, .28 + q), (b, .50 + q), (b, .50 + q + t), (a, .28 + q + t)], d + .092, d + .10, flat(c2, .5))
        g.box(x - .17, x + .17, d + .074, d + .10, .10, .46, _dark())
        g.box(x - .13, x + .13, d + .066, d + .074, .13, .27, st)
        for q in (-.075, .075):
            g.box(x + q - .035, x + q + .035, d + .066, d + .074, .32, .42, emit('#ff5a2a', 5, 2.2) if gm < 5 else flat('#4a2a28'))
            g.box(x + q - .005, x + q + .005, d + .062, d + .066, .34, .40, _dark())
        g.prism([(d + .10, .80), (d - .02, .885), (d - .01, .945), (d + .20, .995), (d + .20, .82)][::-1], a, b, flat('#241c34', .3, .5))
        g.box(a, b, d + .22, d + dp, .98, 1.72, B)
        g.box(a, b, d + .07, d + dp, 1.72, zt, E)
        g.prism([(d + .20, 1.69), (d + .07, 1.735), (d + .07, 1.75), (d + .30, 1.75)][::-1], a, b, B)
        # controls
        zc = lambda q: .957 + (q - d) * .24
        if gm == 3:                                                    # tram driver's crank
            g.lathe([(.085, 0), (.085, .05), (.06, .06), (0, .06)], x - .16, d + .09, zc(d + .09), _bra(), 18)
            g.tube([(x - .16, d + .09, 1.045), (x - .06, d + .02, 1.055)], .014, _bra(), 6)
            g.tube([(x - .06, d + .02, 1.05), (x - .06, d + .02, 1.12)], .018, wood('#6a3a22'), 7)
        elif gm == 5:                                                  # the stick is gone, a spoon does its work
            g.tube([(x - .16, d + .09, .96), (x - .15, d + .07, 1.08)], .007, _chr(), 5)
            g.ball(x - .148, d + .065, 1.105, .026, _chr(), 8, rz=.034, ry=.008)
            g.box(x - .185, x - .135, d + .06, d + .11, .975, .983, flat('#c8c0a0', .4))
        else:
            for q in ((-.18,) if gm != 2 else (-.24, .12)):
                g.lathe([(.040, 0), (.035, .010), (0, .012)], x + q, d + .09, zc(d + .09), _dark(), 12)
                g.tube([(x + q, d + .09, .97), (x + q + .012, d + .075, 1.07)], .010, st, 6)
                g.ball(x + q + .013, d + .073, 1.085, .034, flat(('#e8262a', '#ffd030', '#3ae0ff')[(gm + (q > 0)) % 3], .2, .7), 10)
        for q in range(4):
            g.lathe([(.027, 0), (.027, .020), (0, .024)], x + .06 + (q % 2) * .11 + .02 * (q > 1) - (.14 if gm == 2 else 0), d + .05 + .07 * (q // 2), zc(d + .05 + .07 * (q // 2)), flat(('#ffe04a', '#40d0ff', '#ff5ac0', '#40ff90')[q], .25, .6), 10)
        if k == n - 1:
            _cup(g, x + .34, d + .10, .985, '#e8f0f0', .035, .10)
            g.tube([(x + .345, d + .10, 1.0), (x + .37, d + .09, 1.15)], .006, flat('#ff4a6a'), 4)
        _topper(g, gm, x, d + .34, zt, w)
        if gm == 0 and n > 1:                                          # a box for small players
            g.box(x - .30, x + .30, d - .36, d - .02, 0, .20, wood('#a8784a', .5, .5, .6))
            _word('FOR SMALL HEROES', x, .10, .075, '#5a2a1c', d - .362, STENCIL, w=.52)
        _pic(art2d.label(ARCADE[gm], shade(c, -.25), c2, BUNGEE, 330, 104, False), x, (1.755 + zt) / 2, w - .055, zt - 1.79, y=d + .058, glow=1.15 if gm < 5 else .12)
        if gm == 5:
            _pic(_note('OUT OF ORDER|SINCE TUESDAY', '#f2e08a', RED, MARKER, 220, 110), x + .02, 1.33, .52, .26, y=d + .185, rot=.10, glow=.15)
        sets.append((x, d + .212, gm, w))
    g.build()
    fr = [[_pic(_game_art(gm, (i + 3 * j) % 8), x, 1.345, w - .15, .56, y=yy, glow=2.0 if gm < 5 else .8) for i in range(8)] for j, (x, yy, gm, w) in enumerate(sets)]
    groups = {}
    for j, q in enumerate(sets):
        groups.setdefault(int((q[0] - x0) / 4.), []).append(j)
    for a, js in groups.items():
        def pose(i, js=js):
            for j in js:
                for m, o in enumerate(fr[j]):
                    o.hide_render = m != i
        pose(0)
        if name:
            K.anim(f'{name}{a or ""}', geo.bounds([fr[j][0] for j in js], .5), 8, 6, pose)
    if sign:
        q, zz = min((x1 - x0) * .8, .30 * len(sign)), 2.78
        with grab() as o:
            text(sign, (x0 + x1) / 2, zz, .26, _glass('#ff4ab0'), BUNGEE, y=-.09, ext=.02, name='text sharp', width=q)
        if name:
            K.flicker(name + '_sign', geo.bounds(o, 2.), o, 'buzz', every=[11, 34])
    if power:
        m = min(3, max(1, round(n / 2)))
        for a in range(m):
            x = x0 + (x1 - x0) * (a + .5) / m
            c = ('#ff9ac0', '#8ab8ff', '#c89aff')[a % 3]
            light('AREA', (x, d - .12, 1.42), power, c, (x1 - x0) / m * .9, (math.radians(-42), 0, 0), .4)
            K.glow(U(x), SY(1.3, d), 34, c, .15, flicker='neon')


def _plush(g, x, y, z, r, c, ring_=None, tilt=.35, face=True):
    """soft planet with a ring and a face"""
    g.ball(x, y, z, r, flat(c, .95), 14)
    if ring_:
        p, m = [], flat(ring_, .9)
        for k in range(23):
            a = math.radians(-205 + k * 230 / 22)
            e, f = r * 1.75 * math.cos(a), r * .85 * math.sin(a)
            p.append((x + e * math.cos(tilt), y + f, z + e * math.sin(tilt) * -.6 + f * .12))
        g.tube(p, r * .15, m, 6)
    if face:
        for s in (-1, 1):
            g.ball(x + s * r * .32, y - r * .90, z + r * .20, r * .105, _dark(), 6)
        g.tube([(x - r * .18, y - r * .95, z - r * .10), (x, y - r * .985, z - r * .18), (x + r * .18, y - r * .95, z - r * .10)], r * .045, _dark(), 4)


def _bear(g, x, y, z, h, c='#b8783c', words='STILL HERE'):
    """big sitting plush bear facing us; one eye is a button. h = its height in metres, y = its back"""
    m, l, y = flat(c, .95), flat(shade(c, .42), .95), y - h * .24
    g.ball(x, y, z + .32 * h, .27 * h, m, 18, rz=.32 * h, ry=.23 * h)
    g.ball(x, y - .08 * h, z + .30 * h, .18 * h, l, 14, rz=.22 * h, ry=.17 * h)
    g.ball(x, y - .03 * h, z + .74 * h, .235 * h, m, 20, rz=.21 * h, ry=.20 * h)
    for s in (-1, 1):
        g.ball(x + s * .185 * h, y, z + .915 * h, .080 * h, m, 12, ry=.045 * h)
        g.ball(x + s * .185 * h, y - .030 * h, z + .915 * h, .048 * h, l, 10, ry=.03 * h)
        g.tube([(x + s * .20 * h, y - .02 * h, z + .50 * h), (x + s * .31 * h, y - .08 * h, z + .38 * h), (x + s * .24 * h, y - .20 * h, z + .28 * h)], [.075 * h, .078 * h, .070 * h], m, 12)
        g.ball(x + s * .235 * h, y - .21 * h, z + .275 * h, .072 * h, m, 10)
        g.tube([(x + s * .16 * h, y - .05 * h, z + .10 * h), (x + s * .24 * h, y - .30 * h, z + .095 * h)], [.105 * h, .095 * h], m, 12)
        g.ball(x + s * .245 * h, y - .33 * h, z + .115 * h, .100 * h, m, 12, rz=.115 * h, ry=.06 * h)
        g.ball(x + s * .245 * h, y - .365 * h, z + .115 * h, .064 * h, l, 10, rz=.075 * h, ry=.04 * h)
    g.ball(x, y - .19 * h, z + .685 * h, .095 * h, l, 14, rz=.072 * h, ry=.075 * h)
    g.ball(x, y - .262 * h, z + .715 * h, .036 * h, _dark(), 10, rz=.026 * h, ry=.022 * h)
    g.tube([(x - .045 * h, y - .255 * h, z + .660 * h), (x, y - .272 * h, z + .645 * h), (x + .045 * h, y - .255 * h, z + .660 * h)], .008 * h, _dark(), 5)
    g.ball(x - .085 * h, y - .205 * h, z + .785 * h, .026 * h, _dark(), 9)
    g.lathe([(0, -.022 * h), (.034 * h, -.018 * h), (.036 * h, 0)], x + .085 * h, y - .200 * h, z + .785 * h, flat('#e8c040', .3), 14, 'y')
    for a, b in ((-.010, .010), (.010, -.010)):
        g.box(x + (.085 + a - .004) * h, x + (.085 + a + .004) * h, y - .226 * h, y - .222 * h, z + (.785 + b - .004) * h, z + (.785 + b + .004) * h, _dark())
    for s in (-1, 1):                                                  # bow tie
        g.slab([(x, z + .515 * h), (x + s * .105 * h, z + .47 * h), (x + s * .105 * h, z + .58 * h)][::s], y - .235 * h, y - .205 * h, flat(RED, .5))
    g.ball(x, y - .232 * h, z + .522 * h, .028 * h, flat('#a8181c', .5), 8)
    if words:
        _pic(_note(words, '#f4efe4', RED, MARKER, 210, 74), x, z + .245 * h, .46 * h, .162 * h, y=y - .295 * h, rot=-.05, glow=.10)


def _lava(g, x, y, z, h, c, c2, seed):
    """lava lamp; returns pictures of its blobs (lists of objects) to be shown one after the other"""
    r = random.Random(seed)
    g.lathe([(h * .20, 0), (h * .21, .01), (h * .12, h * .30), (h * .13, h * .32)], x, y, z, _bra(), 16)
    g.lathe([(h * .13, h * .30), (h * .165, h * .48), (h * .10, h * .84)], x, y, z, emit(c, 3, 1.25), 18)
    g.lathe([(h * .11, h * .83), (h * .07, h), (0, h)], x, y, z, _bra(), 16)
    out, ph = [], [r.uniform(0, 6.28) for _ in range(4)]
    for i in range(8):
        b = G('lava')
        for k in range(4):
            t = .5 + .5 * math.sin(ph[k] + i * math.pi / 4 * (1 if k % 2 else -1))
            q = h * (.055 + .016 * (k % 3))
            b.ball(x + h * .035 * math.sin(ph[k] * 3 + i * .4), y - h * .11, z + h * (.37 + .40 * t), q, emit(c2, 5, 2.4), 8, rz=q * 1.35, ry=h * .05)
        out.append(b.build())
    return out


def _prize(g, kind, x, y, z, r):
    """one small prize standing at x with its back about at y; returns its price"""
    c = flat(r.choice(['#ff4a6a', '#3ab0ff', '#ffd030', '#5ad06a', '#c86aff', '#ff8a30']), .3, .5)
    if kind == 'comb':                                                 # combs on a card
        g.box(x - .13, x + .13, y - .02, y, z, z + .30, flat('#f4e8c8'))
        for k, q in enumerate(('#ff5a8a', '#3ac0d0', '#ffd030')):
            m = flat(q, .3)
            g.box(x - .10, x + .10, y - .032, y - .02, z + .235 - k * .085, z + .255 - k * .085, m)
            for j in range(9):
                g.box(x - .098 + j * .022, x - .086 + j * .022, y - .030, y - .02, z + .20 - k * .085, z + .236 - k * .085, m)
        return 5
    if kind == 'duck':
        m = flat('#ffd030', .3, .5)
        g.ball(x, y - .10, z + .075, .095, m, 12, rz=.075, ry=.08)
        g.ball(x + .055, y - .12, z + .175, .060, m, 10)
        g.lathe([(.024, 0), (.018, .03), (0, .05)], x + .11, y - .12, z + .168, flat('#ff7a20'), 8, 'x')
        g.ball(x + .078, y - .168, z + .19, .011, _dark(), 5)
        g.lathe([(.075, 0), (.045, .06), (0, .11)], x + .05, y - .11, z + .215, flat('#3a78d8'), 10)      # party hat
        return 40
    if kind == 'planet':
        _plush(g, x, y - .13, z + .125, .115, r.choice(['#ff8a5a', '#7ab8ff', '#c88aff', '#7ae0b0']), r.choice(['#ffe04a', '#ff6ab0', '#f4f0e0']))
        return 300
    if kind == 'tram':
        g.box(x - .17, x + .17, y - .16, y - .04, z + .03, z + .17, flat(RED, .3, .5))
        g.box(x - .175, x + .175, y - .165, y - .035, z + .08, z + .095, flat('#ffe8b0'))
        g.box(x - .15, x + .15, y - .15, y - .05, z + .17, z + .19, flat('#f4e8d0'))
        for k in range(4):
            g.box(x - .145 + k * .078, x - .092 + k * .078, y - .164, y - .160, z + .11, z + .155, flat('#a0e0f0', .2))
        for s in (-.10, .10):
            g.lathe([(0, -.012), (.032, -.012), (.032, 0)], x + s, y - .16, z + .032, _dark(), 10, 'y')
        g.tube([(x, y - .10, z + .19), (x + .08, y - .10, z + .27)], .006, _dark(), 4)
        return 850
    if kind == 'jar':                                                  # bouncing balls
        for k in range(26):
            a = k * 2.4
            g.ball(x + .068 * math.cos(a) * (.5 + .5 * (k % 2)), y - .11 + .068 * math.sin(a), z + .03 + .0075 * k, .026, flat(r.choice(['#ff4a6a', '#3ab0ff', '#ffd030', '#5ad06a', '#c86aff']), .25, .6), 6)
        g.lathe([(.10, 0), (.105, .02), (.105, .22), (.075, .26), (.075, .28)], x, y - .11, z, glass('#f0f8ff', .12, .03, 0.), 18)
        g.lathe([(.08, .27), (.08, .31), (0, .31)], x, y - .11, z, flat('#ff4a6a', .3), 16)
        return 15
    if kind == 'toaster':
        g.lathe([(.10, 0), (.11, .02), (.11, .14), (.09, .185), (0, .19)], x, y - .12, z + .01, ss('#d8dce2', .18), 18)
        g.box(x - .15, x + .15, y - .19, y - .05, z + .01, z + .15, ss('#d8dce2', .18))
        for s in (-.06, .03):
            g.box(x + s - .04, x + s + .055, y - .13, y - .10, z + .15, z + .245, flat('#d89a50', .8))
        g.box(x + .15, x + .18, y - .13, y - .10, z + .09, z + .105, _dark())
        return 9000
    if kind == 'shades':
        g.ball(x, y - .10, z + .13, .085, flat('#f0c8a0', .6), 12, rz=.11)
        g.lathe([(.05, 0), (.04, .05)], x, y - .10, z, flat('#f0c8a0', .6), 10)
        for s in (-1, 1):
            g.lathe([(0, -.020), (.036, -.018), (.038, 0)], x + s * .040, y - .175, z + .145, flat('#ff3a8a', .15, .8), 5, 'y')
        g.box(x - .085, x + .085, y - .182, y - .176, z + .160, z + .172, flat('#ff3a8a', .15, .8))
        return 120
    if kind == 'robot':
        m = ss('#9ad0d8', .3)
        g.box(x - .075, x + .075, y - .14, y - .05, z + .09, z + .22, m)
        g.box(x - .055, x + .055, y - .135, y - .055, z + .23, z + .32, m)
        for s in (-1, 1):
            g.box(x + s * .045 - .025, x + s * .045 + .025, y - .13, y - .06, z, z + .09, c)
            g.tube([(x + s * .085, y - .10, z + .20), (x + s * .125, y - .12, z + .13 + (s > 0) * .15)], .017, c, 6)
            g.box(x + s * .025 - .012, x + s * .025 + .012, y - .141, y - .135, z + .270, z + .292, emit('#ffb030', 5, 2.4))
        g.tube([(x, y - .10, z + .32), (x, y - .10, z + .37)], .005, _dark(), 4)
        g.ball(x, y - .10, z + .375, .015, c, 6)
        return 600
    for k, q in enumerate(('#ff4a6a', '#ffd030', '#3ab0ff')):          # yo-yos on a stick
        g.lathe([(0, -.05), (.055, -.045), (.058, -.03), (.02, -.025), (.058, -.02), (.055, -.005), (0, 0)], x, y - .05, z + .06 + k * .115, flat(q, .2, .7), 16, 'y')
    g.box(x - .012, x + .012, y - .02, y, z, z + .42, _dark())
    return 25


def prize_shelves(K, u0, u1, y0, y1, price='50,000', sign='PRIZES', bear='#b8783c', won='WON BY LACEY', back='#3a2468', trim='#ff4ab0', power=24, name='lava'):
    """prize wall on lit boards: lava lamps that move, combs for 5, a toaster for 9000, small robots, a gap where somebody won something, and in the middle the giant bear nobody ever
    won (bear=None = without). Every prize has its price in tickets. 90 to 220 u wide, 34 to 60 high"""
    g, x0, x1, z0, z1, r = G('prize shelves'), X(u0), X(u1), Z(y1), Z(y0), R()
    H, m = z1 - z0, paint(back, .5, .1, .2)
    g.box(x0, x1, -.03, 0, z0, z1, m)
    for a in (x0, x1):
        g.box(a - .03, a + .03, -.36, 0, z0 - .03, z1 + .05, paint(shade(back, -.3), .35, .2, .3))
    g.box(x0, x1, -.36, 0, z1, z1 + .05, paint(shade(back, -.3), .35, .2, .3))
    cx, bw = (x0 + x1) / 2, 0.
    if bear:
        bh = min(H * .92, 1.35)
        bw = bh * .80
    n = max(1, int(H / .47))
    T, gl = flat('#efe8ff', .3), _glass(trim, .75)
    lamps, tags = [], []
    kinds = ['lava', 'comb', 'planet', 'toaster', 'duck', 'jar', 'robot', 'yoyo', 'shades', 'lava', 'tram', 'planet']
    k, gap = r.randrange(len(kinds)), r.randrange(3, 7)
    gap += k
    for j in range(n):
        z = z0 + H * j / n
        parts = [(x0 + .03, cx - bw / 2 - .02), (cx + bw / 2 + .02, x1 - .03)] if bear else [(x0 + .03, x1 - .03)]
        if j == 0:
            g.box(x0, x1, -.40, 0, z - .035, z, T)
            g.box(x0, x1, -.415, -.40, z - .030, z - .008, gl)
        for a, b in parts:
            if b - a < .3:
                continue
            if j:
                g.box(a, b, -.34, 0, z - .03, z, T)
                g.box(a, b, -.355, -.34, z - .026, z - .006, gl)
            q = max(1, round((b - a) / .42))
            for i in range(q):
                x, f = a + (b - a) * (i + .5) / q, -.40 if j == 0 else -.34
                kd, k = kinds[k % len(kinds)], k + 1
                if won and k == gap:
                    _pic(_note(won.replace(' ', '|', 1) if len(won) > 9 else won, '#f4efe4', INK, MARKER, 130, 90), x, z + .12, .30, .21, y=-.10, rot=.04)
                    continue
                if kd == 'lava':
                    c, c2 = r.choice([('#3a1a8a', '#ff5ab0'), ('#8a1a4a', '#ffc030'), ('#0a4a7a', '#50ffb0')])
                    lamps.append(_lava(g, x, -.17, z, min(.44, H / n - .05), c, c2, k + int(u0)))
                    p = 1400
                else:
                    p = _prize(g, kd, x, -.05, z, r)
                tags.append((x + .06, z, f, p))
    if bear:
        _bear(g, cx, -.05, z0, bh, bear)
        w = min(1.05, bw * 1.0)
    g.build()
    for x, z, f, p in tags:
        _pic(_sticker(f'{p}' if p < 1000 else f'{p // 1000},{p % 1000:03d}', '#ffe04a', INK, 120 if p < 1000 else 160, 74), x, z + .045, .20 if p < 1000 else .29, .125, y=f - .018, rot=r.uniform(-.08, .08), glow=.12)
    if bear:
        _pic(_sticker(f'{price} TICKETS', '#ff4a6a', '#fff8d8', 330, 80), cx, z0 - .11 - bw * .11, bw * .92, bw * .92 * .24, y=-.43, glow=.35)
    if sign:
        q = .15 * len(sign)
        g = G('prize sign')
        g.box(cx - q, cx + q, -.20, -.10, z1 + .05, z1 + .45, paint('#2a1450', .4, .1, .2))
        g.build()
        with grab() as o:
            text(sign, cx, z1 + .25, .27, _glass('#ffc42e', .45), BUNGEE, y=-.205, ext=.012, name='text sharp', width=q * 1.8)
        if name:
            K.flicker(name + '_sign', (U(cx - q), U(cx + q), SY(z1 + .45, -.2), SY(z1 + .05, -.2)), o, 'buzz', every=[12, 36])
    if lamps:
        def pose(i):
            for q in lamps:
                for j, o in enumerate(q):
                    o.hide_render = j != i
        pose(0)
        parts = {}
        for q in lamps:
            parts.setdefault(int((q[0].data.vertices[0].co.x - x0) / 3.6), []).append(q)
        for a, qs in parts.items():
            if name:
                b = [geo.bounds([o for o in q], 1.) for q in qs]
                K.anim(f'{name}{a or ""}', (min(q[0] for q in b), max(q[1] for q in b), min(q[2] for q in b), max(q[3] for q in b)), 8, 2.5, lambda i, qs=qs: [setattr(o, 'hide_render', j != i) for q in qs for j, o in enumerate(q)])
    if power:
        light('AREA', (cx, -.50, z1 + .10), power * max(1, (x1 - x0) / 3), '#ffd8f0', (x1 - x0) * .9, (math.radians(24), 0, 0), .15)


def _bulbs(K, pts, name, c='#ffd070', r=.034, power=0, n=3, fps=5):
    """small lamps at pts = [(x, y, z)] in running order; the dark one of each n runs along. name=None = all lit"""
    on, sets = emit(c, 8, 2.7), []
    off = flat(shade(c, -.55), .4)
    for k in range(n):
        for m, s in ((on, 1), (off, 0)):
            g = G('bulbs')
            for x, y, z in pts[k::n]:
                g.lathe([(0, -r), (r * .75, -r * .6), (r, 0), (r * .6, r * .8)], x, y, z, m, 7, 'y')
            sets.append((k, s, g.build()))

    def pose(i):
        for k, s, o in sets:
            o.hide_render = s != (k != i % n or name is None)
    pose(0)
    if name:
        K.anim(name, geo.bounds([o for _, _, o in sets], 2.), n, fps, pose)


def _frame_pts(x0, x1, z0, z1, y, step=.17):
    """points round a rectangle, clockwise"""
    p = []
    a, b = max(2, round((x1 - x0) / step)), max(1, round((z1 - z0) / step))
    p += [(x0 + (x1 - x0) * k / a, y, z1) for k in range(a)] + [(x1, y, z1 - (z1 - z0) * k / b) for k in range(b)]
    return p + [(x1 - (x1 - x0) * k / a, y, z0) for k in range(a)] + [(x0, y, z0 + (z1 - z0) * k / b) for k in range(b)]


def change_booth(K, u, y=None, who='townb', dress=2, sign='CHANGE', note_='1 DOLLAR =|4 LIVES', c='#e8a020', power=30, name='change'):
    """cashier's booth: attendant behind brass bars, stacks of coins, a roll of tickets, a header with running lamps. 44 u wide, 72 high; who=None = BACK IN 5 MINUTES"""
    g, x, w, dp = G('change booth'), X(u), .74, 1.05
    d = _front(y, dp)
    m, m2, go, st = paint(c, .35, .2, .3), paint('#7a2450', .4, .2, .3), _bra(), _chr()
    g.box(x - w, x + w, d, d + dp, .08, .96, m2)
    g.box(x - w + .02, x + w - .02, d + .03, d + dp, 0, .08, _dark())
    for k in range(5):                                                 # quilted front
        for j in range(2):
            a, b = x - w + .15 + k * .295, .34 + j * .36
            g.poly([(a - .135, d - .004, b), (a, d - .004, b - .165), (a + .135, d - .004, b), (a, d - .012, b + .165)], paint('#a83a6a', .35, .2, .3))
            g.ball(a, d - .012, b, .016, go, 6)
    g.box(x - w - .05, x + w + .05, d - .12, d + dp, .96, 1.01, st)
    for s in (-1, 1):
        g.box(x + s * w - .05, x + s * w + .05, d, d + dp, 1.01, 2.02, m)
        g.box(x + s * (w - .07) - .018, x + s * (w - .07) + .018, d - .010, d, 1.01, 2.02, go)
    g.box(x - w + .05, x + w - .05, d + dp - .04, d + dp, 1.01, 2.02, roomwall('#5a3a7a', '#ffc890', .7, 1., 2.))
    g.box(x - w - .06, x + w + .06, d - .10, d + dp, 2.02, 2.46, m)
    g.box(x - w - .09, x + w + .09, d - .13, d + dp, 2.46, 2.51, st)
    g.ball(x, d + .30, 2.51, .30, m2, 20, rz=.17)
    g.ball(x, d + .30, 2.70, .045, go, 9)
    if who:
        for k in range(9):                                             # bars with a gap for the hands
            a = x - w + .13 + k * (2 * w - .26) / 8
            g.tube([(a, d + .02, 1.01 if k not in (3, 4, 5) else 1.22), (a, d + .02, 2.02)], .009, go, 5)
        for z in (1.22, 1.72):
            g.tube([(x - w + .06, d + .02, z), (x + w - .06, d + .02, z)], .011, go, 5)
    else:
        for k in range(9):
            g.box(x - w + .05, x + w - .05, d + .03, d + .05, 1.015 + k * .111, 1.015 + k * .111 + .100, ss('#8a90a0', .4))
        _pic(_note('BACK IN|5 MINUTES', '#f2e08a', RED, MARKER, 170, 110), x + .05, 1.50, .72, .46, y=d + .015, rot=.05, glow=.1)
    for k, h in enumerate((9, 6, 11, 4)):                              # stacks of coins
        for j in range(h):
            g.lathe([(.034, 0), (.034, .012), (0, .012)], x + .24 + k * .085 + .003 * (j % 3), d - .03, 1.01 + j * .0135, flat('#e8c050' if j % 4 else '#f8e8b0', .25, .7), 12)
    g.lathe([(0, -.05), (.10, -.05), (.10, .05), (0, .05)], x - .42, d - .01, 1.115, flat('#ff6a8a', .7), 24, 'x')
    g.lathe([(0, -.053), (.03, -.053), (.03, .053), (0, .053)], x - .42, d - .01, 1.115, _dark(), 12, 'x')
    g.poly([(x - .37, d - .11, 1.115), (x - .47, d - .11, 1.115), (x - .47, d - .125, .72), (x - .37, d - .125, .72)][::-1], flat('#ff6a8a', .7))
    for k in range(4):
        g.box(x - .468, x - .372, d - .128, d - .1255, .80 + k * .08, .806 + k * .08, flat('#a83a4a'))
    g.build()
    _pic(art2d.label(sign, '#3a1450', '#ffe04a', BUNGEE, 420, 110, False), x, 2.24, w * 1.72, .32, y=d - .106, glow=1.0)
    _bulbs(K, _frame_pts(x - w - .015, x + w + .015, 2.07, 2.415, d - .115, .125), name, '#ffdc90', .030)
    if note_:
        _pic(_note(note_, '#f4efe4', '#7a2450', MARKER, 210, 110), x + .30, .60, .62, .325, y=d - .03, rot=-.04)
    if who:
        _worker(name and name + '_clerk', who, x - .10, d + .52, -.06, ('cap',), dress=dress, glow=.6, wait=(3, 8), clip=(U(x - w + .05), U(x + w - .05), SY(1.98, d), SY(1.03, d)))
    if power:
        light('AREA', (x, d + .25, 1.98), power, '#ffd8a0', .9, (math.radians(10), 0, 0), .4)
    K.glow(u, SY(2.24, d), 30, '#ffd070', .18, flicker='neon')


def token_changer(K, u, y=None, note_='TAKES NICKELS|ONLY IF YOU|ASK NICE', c='#2a8a9a', name='tokens'):
    """token machine on a stand with a buzzing sign, coin slots, a dent where people did not ask nice, tokens in the tray and on the floor. 20 u wide, 47 high"""
    g, x, w, dp, r = G('token machine'), X(u), .33, .42, R()
    d = _front(y, dp)
    m, st = paint(c, .35, .35, .4, under='#a8b0b8'), _chr()
    g.box(x - w * .55, x + w * .55, d + .10, d + dp, 0, .62, _dark())
    g.box(x - w, x + w, d + .02, d + dp, 0, .05, _dark())
    g.box(x - w, x + w, d, d + dp, .62, 1.42, m)
    g.box(x - w - .02, x + w + .02, d - .03, d + dp, 1.42, 1.70, m)
    g.box(x - w + .05, x + w - .05, d - .012, d, 1.02, 1.36, st)
    for a in (-.12, .06):
        g.box(x + a - .05, x + a + .05, d - .022, d - .012, 1.20, 1.32, _bra())
        g.box(x + a - .006, x + a + .006, d - .026, d - .022, 1.22, 1.30, _dark())
    g.lathe([(0, -.030), (.030, -.028), (.034, 0)], x + .20, d - .012, 1.25, flat(RED, .3), 12, 'y')
    g.prism([(d - .10, .66), (d, .66), (d, .80), (d - .10, .74)], x - .17, x + .17, st)
    g.box(x - .15, x + .15, d - .095, d - .005, .742, .750, _dark())
    g.lathe([(.085, 0), (.03, .006), (0, .008)], x - .18, d - .002, .90, paint(shade(c, -.3), .4, .1, .5), 14, 'y')
    for k in range(9):
        g.rbox(x + r.uniform(-.12, .12), d - r.uniform(.03, .08), .752, .032, .032, .008, r.uniform(0, 2), flat('#f0c040', .25, .7))
    for k in range(3):
        g.lathe([(.034, 0), (.034, .008), (0, .008)], x + r.uniform(-.3, .3), d - r.uniform(.12, .34), .003, flat('#f0c040', .25, .7), 10)
    g.build()
    with grab() as o:
        _pic(art2d.label('TOKENS', '#fff0c8', '#c8302e', BUNGEE, 300, 120, False), x, 1.56, w * 1.92, .23, y=d - .036, glow=1.25)
    if name:
        K.flicker(name, (U(x - w) - 1, U(x + w) + 1, SY(1.70, d) - 1, SY(1.42, d) + 1), o, 'buzz', every=[7, 24])
    if note_:
        _pic(_note(note_, '#f2e08a', RED, MARKER, 200, 130), x + .02, .43, .60, .39, y=d - .006, rot=.05)        # hangs from the lower edge, below the tray


def claw_machine(K, u, y=None, title='PLANET GRAB', words='NO REFUNDS IN|ANY GALAXY', c='#4a2ab8', power=26, name='claw'):
    """crane machine full of plush planets with faces; the claw moves over, comes down, lifts one and drops it. 32 u wide, 62 high"""
    g, x, w, dp, r = G('claw machine'), X(u), .54, .95, R()
    d = _front(y, dp)
    E, B, st = paint(c, .3, .15, .25), flat('#14101e', .4), _chr()
    g.box(x - w, x + w, d, d + dp, .04, .82, E)
    g.box(x - w + .02, x + w - .02, d + .02, d + dp, 0, .04, B)
    g.box(x - w, x + w, d, d + dp, 1.82, 2.16, E)
    g.box(x - w + .02, x + w - .02, d + dp - .04, d + dp, .82, 1.82, roomwall('#6a3aa8', '#ff9ae0', 2.0, .8, 1.9))
    for a in (x - w + .025, x + w - .025):
        for b in (d + .025, d + dp - .025):
            g.tube([(a, b, .82), (a, b, 1.82)], .022, st, 7)
    for a in (x - w + .02, x + w - .02):
        g.tube([(a, d - .012, .06), (a, d - .012, 2.14)], .013, emit('#4ae0ff', 4, 2.0), 5)
    g.quad(x - w + .04, x + w - .04, .82, 1.82, d + .006, glass('#f0f4ff', .05, .03, .0))
    g.poly([(x - .34, d + .003, .86), (x - .22, d + .003, .86), (x + .20, d + .003, 1.78), (x + .08, d + .003, 1.78)], glass('#ffffff', .12, .03, .10, '#ffffff'))
    cols = ['#ff8a5a', '#7ab8ff', '#c88aff', '#7ae0b0', '#ff7ab0', '#ffd860']
    for k in range(17):
        a, b = x + r.uniform(-w + .16, w - .16), d + r.uniform(.17, dp - .2)
        _plush(g, a, b, .90 + (b - d) * .16 + r.uniform(0, .05), r.uniform(.090, .118), cols[k % 6], r.choice(['#ffe04a', '#ff6ab0', '#f4f0e0', None]), r.uniform(-.5, .5))
    g.box(x - w + .05, x - w + .32, d - .012, d, .20, .50, B)                                   # chute
    g.box(x - w + .08, x - w + .29, d - .020, d - .012, .24, .46, flat('#2a2440', .2, .8))
    g.prism([(d - .16, .74), (d, .74), (d, .84), (d - .15, .79)], x - w + .04, x + w - .04, B)
    g.tube([(x - .12, d - .08, .80), (x - .10, d - .10, .91)], .011, st, 6)
    g.ball(x - .098, d - .102, .925, .036, flat('#e8262a', .2, .7), 10)
    for k, q in enumerate(('#ffe04a', '#40ff90')):
        g.lathe([(.032, 0), (.032, .02), (0, .024)], x + .12 + k * .14, d - .08, .80, emit(q, 4, 1.8), 12)
    for s in (-1, 1):
        g.ball(x + s * .30, d + .30, 2.24, .12, flat(('#ff9a3a', '#7ab8ff')[s > 0], .6), 14)
    _plush(g, x, d + .30, 2.36, .19, '#ffb04a', '#ff5ab0', .3)
    g.build()
    _pic(art2d.label(title, '#1c1044', '#ffe04a', BUNGEE, 400, 112, False), x, 1.99, w * 1.9, .28, y=d - .010, glow=1.1)
    if words:
        _pic(_note(words, '#f4efe4', '#4a2ab8', MARKER, 220, 110), x + .20, .38, .56, .28, y=d - .014, rot=.04)
    q = G('claw')
    q.lathe([(.055, 0), (.065, .05), (.03, .09), (0, .09)], 0, 0, 0, st, 14)
    for k in range(3):
        a = .5 + k * 2.09
        q.tube([(.045 * math.cos(a), .045 * math.sin(a), .01), (.125 * math.cos(a), .125 * math.sin(a), -.07), (.085 * math.cos(a), .085 * math.sin(a), -.17)], .012, st, 6)
    o = q.build([(0, 0, 0)])
    q = G('claw rope')
    q.tube([(0, 0, 0), (0, 0, 1.)], .008, _dark(), 5)
    rope = q.build([(0, 0, 0)])
    q = G('claw toy')
    _plush(q, 0, 0, -.17, .105, '#ff7ab0', '#ffe04a')
    toy = q.build([(0, 0, 0)])
    y_ = d + dp * .42
    path = ((-.26, 1.62, 0), (-.12, 1.62, 0), (.04, 1.62, 0), (.17, 1.60, 0), (.17, 1.40, 0), (.17, 1.24, 1), (.17, 1.42, 1), (.10, 1.60, 1), (-.04, 1.62, 1), (-.05, 1.62, 0))

    def pose(i):
        a, b, h = path[i]
        o[0].location = (x + a, y_, b)
        rope[0].location, rope[0].scale = (x + a, y_, b + .08), (1, 1, max(.05, 1.80 - b))
        toy[0].location, toy[0].hide_render = (x + a, y_, b), not h
    pose(2)
    if name:
        K.anim(name, (U(x - w + .05), U(x + w - .05), SY(1.80, y_), SY(.96, y_)), 10, 4, lambda i: pose((i + 2) % 10), wait=[2, 7])
    if power:
        light('AREA', (x, d + .35, 1.80), power, '#ffd0ff', .8, (0, 0, 0), .5)
    K.glow(u, SY(1.4, d), 30, '#ff9ae0', .16, flicker='neon')


@_art
def _score_art(title, rows, w, h, top):
    """score board without its first row (top=False) or only that row (top=True)"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0) if top else '#0c0820')
    d = ImageDraw.Draw(im)
    n = len(rows)
    H = h / (n + 1.75)
    if not top:
        d.rectangle((0, 0, w, H * 1.45), fill='#2a1058')
        _at(d, title, BUNGEE, H * 1.15, w / 2, H * .74, '#ffe04a', w * .90)
    cols = ('#ffffff', '#ff6ac0', '#4ae0ff', '#7aff9a', '#ffb04a', '#c89aff')
    for k, (nm, sc) in enumerate(rows):
        if top != (k == 0):
            continue
        y = H * (1.98 + k)
        c = cols[k % len(cols)]
        f = font(BEBAS, H * .98)
        q = sum(d.textbbox((0, 0), 'H', font=f)[1::2]) / 2
        d.text((w * .06, y - q), str(k + 1), font=f, fill='#8a7ac8')
        d.text((w * .20, y - q), nm, font=f, fill=c)
        t = str(sc)
        d.text((w * .94 - d.textlength(t, font=f), y - q), t, font=f, fill=c)
    return im


SCORES = (('JET', 98450), ('NICO', 87200), ('MO', 66310), ('???', 50000), ('LCY', 49999), ('KIK', 31070))


def score_board(K, u0, u1, y0, y1, title='HIGH SCORES', rows=SCORES, sticker='LACEY WAS ROBBED', frame='#4a2a9a', power=12, name='scores'):
    """glowing board of records in a frame of running lamps; the name on top blinks, somebody stuck a protest on the corner. rows = ((NAME, points), ..), about 7 u of height a row"""
    g, x0, x1, z0, z1 = G('score board'), X(u0), X(u1), Z(y1), Z(y0)
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    g.box(x0 - .10, x1 + .10, -.12, 0, z0 - .10, z1 + .10, paint(frame, .35, .15, .25))
    g.box(x0 - .13, x1 + .13, -.10, 0, z0 - .13, z1 + .13, _chr())
    g.build()
    W, H = int(w * 200), int(h * 200)
    _pic(_score_art(title, tuple(rows), W, H, False), cx, cz, w, h, y=-.124, glow=1.0)
    with grab() as o:
        _pic(_score_art(title, tuple(rows), W, H, True), cx, cz, w, h, y=-.128, glow=1.9)
    q = h / (len(rows) + 1.75)
    if name:
        a = SY(z1 - q * 1.5, -.13)
        K.flicker(name, (U(x0), U(x1), a, SY(z1 - q * 2.5, -.13)), o, 'blink', period=1.3, duty=.68)
        K.glow(U(cx), SY(cz), 34, '#b08aff', .14, flicker='neon')
    _bulbs(K, _frame_pts(x0 - .055, x1 + .055, z0 - .055, z1 + .055, -.125, .19), name and name + '_run', '#ffd070', .030)
    if sticker:
        _pic(_sticker(sticker, '#ffe04a', '#c8302e', 240, 58), x1 - .34, z0 + .05, .78, .19, y=-.150, rot=.10, glow=.35)
    if power:
        light('AREA', (cx, -.5, cz), power, '#c8a0ff', w * .8, (math.radians(-60), 0, 0), h * .5)


def popcorn(K, u, z=.92, y=None, words='POPCORN', power=14, name='popcorn'):
    """popcorn warmer: striped box with yellow light, a heap under glass, a kettle in which it pops. 17 u wide, 27 high"""
    g, x, w, dp, h, r = G('popcorn'), X(u), .30, .42, .90, R()
    d = _front(y, dp) if y is None else D(y, z)
    m, st, co = flat('#d8262e', .3, .5), _chr(), flat('#fff0b8', .7)
    g.box(x - w, x + w, d, d + dp, z, z + .20, m)
    for k in range(4):
        g.box(x - w + .04 + k * .15, x - w + .10 + k * .15, d - .004, d, z + .01, z + .19, flat('#fff4e0', .4))
    g.box(x - w, x + w, d + dp - .02, d + dp, z + .20, z + .72, roomwall('#c8783a', '#ffe08a', 1.6, z + .2, z + .8))
    for s in (-1, 1):
        for b in (d + .015, d + dp - .015):
            g.box(x + s * (w - .012) - .012, x + s * (w - .012) + .012, b - .012, b + .012, z + .20, z + .72, st)
    g.box(x - w - .02, x + w + .02, d - .02, d + dp, z + .72, z + .90, m)
    g.prism([(d - .02, z + .90), (d + dp, z + .90), (d + dp - .10, z + .97), (d + .08, z + .97)], x - w - .02, x + w + .02, st)
    for k in range(95):                                                # the heap
        a, b = r.uniform(-1, 1), r.uniform(0, 1)
        q = .19 * (1 - .55 * a * a) * (.55 + .45 * b)
        g.ball(x + a * (w - .04), d + .05 + b * (dp - .10), z + .20 + q * r.uniform(.72, 1.), r.uniform(.020, .031), co if k % 5 else flat('#ffd870', .7), 5)
    g.lathe([(.09, 0), (.105, .02), (.11, .11), (.10, .11), (.09, .03), (0, .02)], x + .03, d + dp * .5, z + .52, st, 18)
    g.tube([(x + .03, d + dp * .5, z + .63), (x + .03, d + dp * .5, z + .72)], .012, st, 6)
    g.quad(x - w + .02, x + w - .02, z + .20, z + .72, d + .002, glass('#fff8e0', .06, .03, .02))
    g.lathe([(.06, 0), (.075, .13), (.068, .13), (0, .02)], x - w - .10, d + .10, z, flat('#fff4e0', .6), 14)
    for k in range(9):
        g.ball(x - w - .10 + .042 * math.cos(k * 2.2), d + .10 + .042 * math.sin(k * 2.2), z + .135 + .012 * (k % 3), .024, co, 5)
    g.build()
    _pic(art2d.label(words, '#d8262e', '#fff4c8', BUNGEE, 330, 88, False), x, z + .81, w * 1.92, .155, y=d - .026, glow=.55)
    sets = []
    for i in range(4):
        q, t = G('pops'), random.Random(i * 7 + int(u))
        for k in range(8):
            a, e = t.uniform(-.17, .17), t.uniform(0, .15)
            q.ball(x + .03 + a * (1. + e), d + .12 + t.uniform(0, .12), z + .47 + e - abs(a) * .5, .022, co, 5)
        sets.append([q.build()])
    _flicking(name, sets, 7)
    if power:
        light('AREA', (x, d + .12, z + .70), power, '#ffd870', .45, (math.radians(-25), 0, 0), .15)


def photo_booth(K, u, y=None, words='FOUR PHOTOS|ONE FACE EACH', c='#2a8a8a', curtain_='#c8302e', legs=(('townc', 1), ('towna', 2)), name='flash'):
    """photo booth: two pairs of legs under a short curtain, now and then a flash, a strip of four pictures drying in the slot. 48 u wide, 60 high. legs=() = empty"""
    g, x, w, dp, h = G('photo booth'), X(u), .84, .92, 2.02
    d = _front(y, dp)
    m, st = paint(c, .35, .25, .4), _chr()
    xa, xb = x - w, x + w
    xm = x + .22                                                       # curtain left of it, panel with the pictures right
    g.box(xa, xa + .06, d, d + dp, 0, h, m)
    g.box(xm, xb, d, d + dp, 0, h, m)
    g.box(xa, xm, d + dp - .04, d + dp, 0, h, paint(shade(c, -.35), .6, .2, .4))
    g.box(xa, xm, d, d + dp, 0, .05, m)
    g.box(xa - .03, xb + .03, d - .04, d + dp, h, h + .30, m)
    g.box(xa - .05, xb + .05, d - .06, d + dp, h + .30, h + .34, st)
    g.tube([(xa + .04, d + .03, 1.86), (xm, d + .03, 1.86)], .014, st, 7)
    g.sheet(lambda a, b: (xa + .07 + (xm - xa - .08) * a, d + .035 + .030 * math.sin(a * 44) * (.6 + .4 * b), 1.85 - (1.85 - .70) * b - .02 * math.sin(a * 9) * b), 46, 6, cloth(curtain_, shade(curtain_, .22), .10))
    g.lathe([(.14, .43), (.15, .45), (.15, .48), (0, .49)], x - .32, d + .46, 0, flat('#2a2430', .4), 18)
    g.lathe([(.03, .05), (.03, .43)], x - .32, d + .46, 0, st, 10)
    g.box(xm + .10, xb - .08, d - .012, d, .52, .86, st)               # slot
    g.box(xm + .27, xb - .25, d - .018, d - .012, .56, .82, _dark())
    g.build()
    _pic(art2d.label('PHOTOS', '#fff4d8', RED, BUNGEE, 420, 90, False), x, h + .15, w * 1.86, .235, y=d - .046, glow=.95)
    faces = (('townc', 'victory', 1, 0), ('towna', 'talk', 2, 1), ('townc', 'talk', 0, 2), ('towna', 'victory', 1, 0))
    g = G('sample pictures')
    g.box(xm + .10, xb - .08, d - .014, d, 1.02, 1.86, flat('#f4efe4', .5))
    g.build()
    for k in range(4):                                                 # sample strip: the faces get sillier
        a, b = faces[k][0], faces[(k + 1) % 4][0]
        q = (('townc', 'idle', 1, False), ('towna', 'idle', 2, True)) if k == 0 else (('townc', 'talk', 1, False), ('towna', 'victory', 2, True)) if k == 1 else (('townc', 'hurt', 1, False), ('towna', 'talk', 2, True)) if k == 2 else (('townc', 'victory', 1, False),)
        _pic(_photo_art(q, SEPIA if k % 2 else GREY, ('#7ab0c0', '#d8a070', '#a88ac8', '#8ab07a')[k], 220, 100), (xm + xb) / 2 + .01, 1.755 - k * .205, .39, .185, y=d - .020)
    _pic(_photo_art((('townc', 'victory', 1, False), ('towna', 'talk', 2, True)), GREY, '#c8b8a0', 100, 220), (xm + xb) / 2 + .01, .67, .10, .22, y=d - .030, rot=.06)
    if words:
        _pic(_note(words, '#f2e08a', '#7a2450', MARKER, 220, 100), (xm + xb) / 2 + .01, .30, .50, .23, y=d - .012, rot=-.03)
    for k, (cid, dr) in enumerate(legs):
        person(cid, x - .46 + k * .32, d + .30 + .1 * k, .06, 'idle', 0, flip=k > 0, dress=dr, glow=.5)
    with grab() as o:
        q = G('flash')
        q.box(xa + .08, xm - .02, d + .015, d + .035, 1.885, 1.965, emit('#ffffff', 9, 3.4))
        q.box(xa + .10, xm - .04, d + .30, d + .60, .054, .058, emit('#e8f4ff', 5, 1.6))
        q.build()
        light('POINT', (x - .3, d + .25, 1.0), 16, '#e8f4ff', .1)
    off, on = geo.switch(o)
    off()
    if name:                                                           # dark nearly always; the flash is the exception
        K.anim(name, (U(xa), U(xm) + 2, SY(2.0, d), SY(-.02, d) + 1), 4, 9, lambda i: (on if i in (1, 3) else off)(), wait=[6, 16])


def _ar(cx, cy, rx, ry, a0=0, a1=360, n=26):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _rot(strokes, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(q, [(a * c - b * s, a * s + b * c) for a, b in p]) for q, p in strokes]


def _neon_kinds():
    """kind: (lines that always burn, [groups], [which groups burn in picture 0, 1, ..], pictures a second)"""
    D_ = {}
    D_['planet'] = ([('m', _ar(0, 0, .30, .30))] + _rot([('c', _ar(0, 0, .56, .14, 150, 390))], -18) + [('m', _ar(-.02, .02, .19, .19, 100, 190, 8)), ('v', _ar(.08, -.12, .06, .05))],
                    [[('y', _ar(x, y, .055, .055, n=12))] for x, y in ((.46, .30), (.10, .46), (-.36, .36), (-.52, -.14), (-.12, -.45), (.42, -.30))], [(k,) for k in range(6)], 2.5)
    body = [('w', [(0, .50), (.09, .36), (.14, .18), (.14, -.10), (.10, -.22), (-.10, -.22), (-.14, -.10), (-.14, .18), (-.09, .36), (0, .50)]), ('c', _ar(0, .14, .060, .060, n=14)), ('m', [(-.14, .0), (-.28, -.22), (-.26, -.32), (-.11, -.20)]),
            ('m', [(.14, .0), (.28, -.22), (.26, -.32), (.11, -.20)]), ('w', [(-.11, .32), (.11, .32)])]
    fl = lambda a, b: [('y', [(-.09, -.26), (-.11, -.26 - a * .5), (-.03, -.26 - a * .7), (0, -.26 - a), (.03, -.26 - a * .7), (.11, -.26 - a * .5), (.09, -.26)]), ('o', [(-.03, -.27), (0, -.27 - b), (.03, -.27)])]
    D_['rocket'] = (_rot(body, -24), [_rot(fl(.30, .12), -24), _rot(fl(.20, .06), -24), _rot(fl(.26, .16), -24)], [(0,), (1,), (2,)], 8)
    star = [(.16 + .5 * (.36 if k % 2 == 0 else .15) * math.sin(k * math.pi / 5), .10 + .5 * (.36 if k % 2 == 0 else .15) * math.cos(k * math.pi / 5)) for k in range(11)]
    tail = lambda k: [('m', [(.02 - k * .16, .16 - k * .11), (-.10 - k * .16, .06 - k * .11)]), ('c', [(.05 - k * .16, .02 - k * .12), (-.08 - k * .16, -.09 - k * .12)]), ('v', [(.14 - k * .16, -.10 - k * .10), (.03 - k * .16, -.19 - k * .10)])]
    D_['comet'] = ([('y', star)], [tail(0), tail(1), tail(2)], [(0, 1, 2), (), (0,), (0, 1)], 5)
    wisp = lambda x, s: ('w', [(x + s * .03 * math.sin(k * 1.1), .42 + .03 * k) for k in range(7)])
    D_['saucer'] = ([('c', _ar(0, 0, .50, .115)), ('c', _ar(0, .02, .30, .055, 180, 360, 14)), ('m', [(-.24, .36), (-.22, .20), (-.12, .06), (.12, .06), (.22, .20), (.24, .36), (-.24, .36)]), ('m', _ar(.26, .23, .10, .085, -70, 90, 12)), ('y', [(-.24, -.13), (-.38, -.52)]), ('y', [(.24, -.13), (.38, -.52)])],
                    [[wisp(-.08, 1), wisp(.08, 1), ('y', [(-.27, -.22), (.27, -.22)])], [wisp(-.08, -1), wisp(.08, -1), ('y', [(-.31, -.33), (.31, -.33)])], [wisp(-.08, 1), wisp(.08, 1), ('y', [(-.35, -.44), (.35, -.44)])]], [(0,), (1,), (2,)], 3)
    st = lambda s: [('w', [(0, -.16), (s * .17, .24)]), ('r', _ar(s * .20, .33, .095, .095, n=16))]
    D_['joystick'] = ([('c', [(-.42, -.36), (.42, -.36), (.33, -.16), (-.33, -.16), (-.42, -.36)]), ('c', _ar(0, -.16, .09, .035, 0, 180, 8))], [st(-1), st(0) + [('y', _ar(.22, -.25, .05, .025, n=10))], st(1)], [(0,), (1,), (2,), (1,)], 3)
    sp = [('w', [(x, y - .06), (x, y + .06)]) for x, y in ((.44, .30), (-.44, -.24))] + [('w', [(x - .06, y), (x + .06, y)]) for x, y in ((.44, .30), (-.44, -.24))]
    D_['coin'] = ([], [[('y', _ar(0, 0, .38, .38)), ('o', _ar(0, 0, .30, .30)), ('y', [(.0, .18), (.0, -.18)]), ('y', [(-.06, .12), (0, .18)]), ('y', [(-.08, -.18), (.08, -.18)])] + sp, [('y', _ar(0, 0, .24, .38)), ('o', _ar(0, 0, .17, .30))], [('y', _ar(0, 0, .06, .38))]], [(0,), (1,), (2,), (1,)], 4)
    return D_


NEON_SHAPES = ('planet', 'rocket', 'comet', 'saucer', 'joystick', 'coin')


def neon_shape(K, kind, u, y, h=1.1, d=0., colors=None, flip=False, power=14, name='shape'):
    """neon picture for a games room that moves: planet (its moon goes round), rocket (its flame), comet, saucer (it carries a cup), joystick, coin (it turns). u, y = middle,
    h = metres high; colors={'m': '#ff8a30'} changes one of m c y v w r g o. More kinds for the street: kit.neon.shape"""
    col = {**dict(m='#ff3a9a', c='#30d8ff', y='#ffd83a', v='#a060ff', w='#fff0e0', r='#ff3a30', g='#3aff80', o='#ff8a2a'), **(colors or {})}
    base, groups, pics, fps = _neon_kinds()[kind]
    x, yy = X(u), d - .11
    z, r, s = Z(y, yy), max(.013, h * .019), -1 if flip else 1

    def lay(strokes, dy):
        g = G('neon ' + kind)
        for c, p in strokes:
            g.tube([(x + s * a * h, yy + dy, z + b * h) for a, b in p], r, _glass(col[c]), 6)
        return g.build()
    if base:
        lay(base, 0.)
    obs = [lay(q, .012 * (i + 1)) for i, q in enumerate(groups)]
    g = G('neon board')
    pts = [p for _, p_ in base + [q for w in groups for q in w] for p in p_]
    x0, x1, z0, z1 = min(p[0] for p in pts) * h * s, max(p[0] for p in pts) * h * s, min(p[1] for p in pts) * h, max(p[1] for p in pts) * h
    for q in (.25, .75):                                               # two rails that hold the glass
        zz = z + z0 + (z1 - z0) * q
        g.box(x + min(x0, x1) * .8, x + max(x0, x1) * .8, yy + .05, yy + .07, zz - .012, zz + .012, _dark())
        g.box(x - .03, x + .03, yy + .06, d, zz - .02, zz + .02, _dark())
    g.build()

    def pose(i):
        for k, o in enumerate(obs):
            o.hide_render = k not in pics[i]
    pose(0)
    if name:
        K.anim(name, geo.bounds([o for o in obs], 3.), len(pics), fps, pose)
        K.glow(u, y, 20 + 26 * h, col[(base or groups[0])[0][0]], .14, flicker='neon')
    if power:
        light('POINT', (x, yy - .30, z), power, col[(base or groups[0])[0][0]], .15)


def starfield(K, u0, u1, y0, y1, n=None, planets=2, name=None):
    """glow-in-the-dark stars glued to the wall by hand, some in rows, one constellation that is a cat, two paper planets; a few twinkle if it has a name"""
    g, x0, x1, z0, z1, r = G('stars'), X(u0), X(u1), Z(y1), Z(y0), R()
    n = n or int((x1 - x0) * (z1 - z0) * 1.6)

    def st(g, x, z, q, m, a):
        p = [(x + q * (1 if k % 2 == 0 else .44) * math.sin(k * math.pi / 5 + a), z + q * (1 if k % 2 == 0 else .44) * math.cos(k * math.pi / 5 + a)) for k in range(10)][::-1]
        g.poly([(a_, -.010, b) for a_, b in p], m)
    ms = [emit(c, 2.4, e) for c, e in (('#e8ffb8', 1.3), ('#c8f0ff', 1.1), ('#ffe0f0', 1.0), ('#fff0b0', 1.4))]
    for _ in range(n):
        st(g, r.uniform(x0, x1), r.uniform(z0, z1), r.uniform(.022, .060), r.choice(ms), r.uniform(0, 1))
    if x1 - x0 > 3:                                                    # the cat
        a, b, q = r.uniform(x0 + .8, x1 - 1.4), r.uniform(z0 + .5, max(z0 + .55, z1 - .9)), .75
        p = [(0, .62), (.06, .92), (.17, .75), (.33, .75), (.44, .92), (.50, .62), (.42, .42), (.62, .10), (1.0, .14), (1.12, .42)]
        p = [(a + s * q, b + t * q) for s, t in p]
        for (s, t), (e, f) in zip(p, p[1:]):
            g.tube([(s, -.006, t), (e, -.006, f)], .006, emit('#a8b8ff', 2, .7), 4)
        for s, t in p:
            st(g, s, t, .062, ms[3], 0)
    for k in range(planets):
        x, z, q = x0 + (x1 - x0) * (k + r.uniform(.25, .75)) / planets, r.uniform(z0 + (z1 - z0) * .4, z1 - .2), r.uniform(.22, .36)
        c, c2 = (('#ff8a3a', '#ffd08a'), ('#3a8ae8', '#a0e0ff'), ('#c85ae0', '#ffb0f0'))[(k + int(u0)) % 3]
        g.lathe([(0, -.03), (q, -.03), (q, -.01)], x, 0, z, flat(c, .8), 34, 'y')
        for t, w in ((.35, .10), (-.15, .16), (-.55, .08)):
            e = q * math.sqrt(1 - t * t)
            g.box(x - e * .98, x + e * .98, -.034, -.03, z + q * (t - w / 2), z + q * (t + w / 2), flat(c2, .8))
        if k % 2 == 0:
            g.tube([(x + s * 1.75 * q, -.05, z + t * .50 * q + s * .42 * q) for s, t in _ar(0, 0, 1, 1, 152, 388)], .022, flat('#fff0d0', .7), 6)
    g.build()
    if name:
        with grab() as o:
            q = G('twinkle')
            a, b = r.uniform(x0, max(x0, x1 - 3)), r.uniform(z0, z1)
            for _ in range(7):
                st(q, a + r.uniform(0, 3), min(z1, b + r.uniform(-.8, .8)), .07, emit('#ffffff', 4, 2.4), 0)
            q.build()
        K.flicker(name, geo.bounds(o, 1.), o, 'blink', period=2.6, duty=.55)


def mobile(K, u, y, kind='rocket', size=1.1, d=-.9, top=-20, c='#e84a3a', name='mobile'):
    """model hanging from the ceiling on two wires, swaying a little: rocket (with a small plush pilot), planet, tram with wings. u, y = its middle, size = metres long, top = screen
    line where the wires vanish"""
    x, z = X(u), Z(y, d)
    zt = Z(top, d)
    with grab() as o:
        g, q, k = G('mobile'), flat(c, .3, .5), size
        if kind == 'rocket':
            w = flat('#f4efe4', .3, .5)
            g.lathe([(0, -.50 * k), (.05 * k, -.44 * k), (.115 * k, -.26 * k), (.125 * k, .10 * k), (.10 * k, .34 * k), (.075 * k, .38 * k), (0, .36 * k)], x, d, z, w, 24, 'x')
            g.lathe([(0, -.503 * k), (.052 * k, -.44 * k), (.090 * k, -.34 * k)], x, d, z, q, 24, 'x')
            g.lathe([(.1255 * k, .06 * k), (.127 * k, .08 * k), (.124 * k, .14 * k)], x, d, z, q, 24, 'x')
            for a in (0, 1, 2):
                t = 1.57 + a * 2.09
                c_, s_ = math.cos(t), math.sin(t)
                g.poly([(x + .18 * k, d + c_ * .10 * k, z + s_ * .10 * k), (x + .36 * k, d + c_ * .09 * k, z + s_ * .09 * k), (x + .48 * k, d + c_ * .27 * k, z + s_ * .27 * k), (x + .38 * k, d + c_ * .27 * k, z + s_ * .27 * k)], q)
            for e in (-.16, .0):
                g.lathe([(0, -.006), (.045 * k, -.006), (.050 * k, .010)], x + e * k, d - .119 * k, z + .010, _bra(), 14, 'y')
                g.lathe([(0, -.010), (.036 * k, -.010)], x + e * k, d - .119 * k, z + .010, flat('#5ac8e8', .1, .8), 12, 'y')
            g.lathe([(.050 * k, .36 * k), (.075 * k, .43 * k)], x, d, z, _dark(), 14, 'x')
        elif kind == 'planet':
            _plush(g, x, d, z, .30 * k, c, '#ffe04a', .3)
        else:
            g.box(x - .40 * k, x + .40 * k, d - .13 * k, d + .13 * k, z - .14 * k, z + .16 * k, q)
            g.box(x - .42 * k, x + .42 * k, d - .14 * k, d + .14 * k, z - .02 * k, z + .01 * k, flat('#ffe8b0', .4))
            g.box(x - .36 * k, x + .36 * k, d - .11 * k, d + .11 * k, z + .16 * k, z + .20 * k, flat('#f4e8d0', .4))
            for a in range(4):
                g.box(x + (-.34 + a * .18) * k, x + (-.22 + a * .18) * k, d - .134 * k, d - .13 * k, z + .04 * k, z + .13 * k, flat('#a0e0f0', .2))
            for s in (-1, 1):
                g.poly([(x - .10 * k, d + s * .13 * k, z + .10 * k), (x + .14 * k, d + s * .13 * k, z + .10 * k), (x + .24 * k, d + s * .55 * k, z + .30 * k), (x + .04 * k, d + s * .55 * k, z + .30 * k)], flat('#f4efe4', .5))
        for s in (-.28, .22):
            g.tube([(x + s * k, d, z + .10 * k), (x + s * k * .8, d, zt)], .006, _dark(), 4)
        g.build()
    if name:
        K.sprite(name, 'sway', u, top, o, amp=1.1, speed=.32)


# ================================================================================================= PHARMACY
DRUGS = ('SENNA', 'SAGE', 'MINT', 'HOPE', 'LINT', 'CORKS', 'NOT|CANDY', 'SALTS', 'THYME', 'MORE|THYME', 'FIGS', 'RAIN', 'ZINC', 'COURAGE', 'TWINE', 'SLEEP', 'LEMON', 'HICCUPS', 'RUE', 'GINGER', 'TAR', 'ROSA|ONLY',
         'ARNICA', 'BUTTONS', 'DO|NOT', 'CHALK', 'NUTMEG', 'TEETH', 'MYSTERY', 'WAX', 'KEYS?', 'NERVES', 'CLOVES', 'PATIENCE', 'LOVE|(OUT)', 'STAMPS', 'CANDY')


@mats.cached
def _juice(c, k=.5, rough=.12):
    """coloured glass or liquid with light behind it: shines a little of its own and keeps its highlights"""
    return mats.Sh('juice').pbr(lin(c), rough, spec=.6, emit=lin(c), estr=k)


def _raised(t, x, z, h, mat, y, font_=ALFA, w=None, ext=.003):
    """gilt letters on a board, squeezed when they are wider than w metres (mat None = gold)"""
    ob = text(t, x, z, h, mat or flat('#f6cf6c', .35, .6), font_, y=y, ext=ext, bev=0, name='t sharp')
    if w and ob.dimensions.x > w:
        ob.scale = (w / ob.dimensions.x,) * 2 + (1,)
    return ob


@_art
def _drawer_tags(cols, rows, w, h, words, skip, q=120):
    """paper labels for a whole block of drawers on one clear sheet"""
    im = Image.new('RGBA', (int(w * q), int(h * q)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H = im.width / cols, im.height / rows
    for k in range(cols * rows):
        if divmod(k, cols) in skip:
            continue
        t = words[k % len(words)].replace('|', ' ')
        cx, cy, a, b = W * (k % cols + .5), H * (k // cols + .36), W * .39, H * .25
        d.rectangle((cx - a, cy - b, cx + a, cy + b), fill=('#f4ecd4', '#ecdcb4', '#f6f0e0')[k * 7 % 3])
        _at(d, t, BEBAS, b * 2.1, cx, cy, RED if t.split(' ')[0] in ('DO', 'NOT', 'ROSA', 'CATNIP') else INK, a * 1.86)
    return im


def _drawers(g, x0, x1, z0, z1, d, cols, rows, words, m, open_=()):
    """block of small drawers in the plane y = d with brass frames and knobs; those in open_ = ((row, column), ..) stand out by .30 m. Returns their (x, z of the bottom)"""
    W, H, go, out = (x1 - x0) / cols, (z1 - z0) / rows, _bra(), []
    g.box(x0, x1, d - .004, d + .01, z0, z1, _dark())
    for k in range(cols * rows):
        j, i = divmod(k, cols)
        a, b, c, e, o = x0 + W * i + .010, x0 + W * (i + 1) - .010, z1 - H * (j + 1) + .010, z1 - H * j - .010, .024
        if (j, i) in open_:
            o = .32
            for p in (a, b - .012):
                g.box(p, p + .012, d - o + .02, d, c, e - .05, m)
            g.box(a, b, d - o + .02, d, c, c + .012, _dark())
            _pic(_drawer_tags(1, 1, round(W, 2), round(H, 2), (words[k % len(words)],), ()), (a + b) / 2, (c + e) / 2, W, H, y=d - o - .010, rough=.8)
            out.append(((a + b) / 2, c))
        g.box(a, b, d - o, d - o + .02, c, e, m)
        g.box((a + b) / 2 - W * .40, (a + b) / 2 + W * .40, d - o - .005, d - o, z1 - H * (j + .64), z1 - H * (j + .08), go)
        g.lathe([(.010, 0), (.020, -.018), (.014, -.030), (0, -.032)], (a + b) / 2, d - o, c + H * .15, go, 8, 'y')
    _pic(_drawer_tags(cols, rows, round(x1 - x0, 2), round(z1 - z0, 2), tuple(words), tuple(open_)), (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y=d - .034, rough=.8)
    return out


def _remedies(g, a, b, z, d, kind, r):
    """one bay of a druggist's shelf, all of one kind: jars, amber, blue, green, boxes, sweets, tins, rolls or sold (a card in an empty space)"""
    x, cr = a + .02, flat('#f4ecd8', .6)
    if kind == 'sold':
        _plaque(g, r.choice(('SOLD OUT', 'TOMORROW', 'ASK ROSA')), (a + b) / 2, z + .10, .46, .16, d - .04, '#f4efe4', RED)
        return
    while x < b - .09:
        if kind == 'boxes':
            n, q, h, c = r.choice((2, 3, 4)), r.uniform(.075, .13), r.uniform(.15, .28), r.choice(('#d83a4a', '#3a80c8', '#efe8da', '#e8b830', '#4ab07a', '#8a6ab8', '#e87a40'))
            for _ in range(n):
                if x + q < b:
                    g.box(x, x + q - .006, d - .02, d + .12, z, z + h, flat(c, .5))
                    g.box(x + .004, x + q - .010, d - .024, d - .02, z + h * .42, z + h * .74, flat('#f4efe4' if c != '#efe8da' else '#3a80c8', .6))
                x += q
        elif kind == 'jars':
            g.lathe([(.060, 0), (.072, .02), (.072, .17), (.058, .19), (.066, .20), (.050, .225), (.014, .235), (.014, .25), (0, .256)], x + .07, d + .06, z, flat('#f0ece0', .2, .6), 11)
            g.lathe([(.074, .055), (.074, .135)], x + .07, d + .06, z, flat(('#2f5a9a', '#2a7a5a', '#b8863a')[int(a * 9) % 3], .4), 11)
            x += .158
        elif kind in ('amber', 'blue', 'green'):
            h = r.uniform(.21, .29)
            c = dict(amber='#a8581c', blue='#2a58d0', green='#1f9a60')[kind]
            g.lathe([(.040, 0), (.044, .01), (.044, h * .60), (.017, h * .76), (.016, h * .92), (.022, h * .93), (.022, h), (0, h)], x + .046, d + .05, z, _juice(c, .55), 8)
            g.lathe([(.0455, h * .14), (.0455, h * .46)], x + .046, d + .05, z, cr, 8)
            x += .104
        elif kind == 'sweets':
            c = r.choice(('#e8405a', '#f0b030', '#5ac070', '#e87ab0', '#f07a30', '#7ac8e0'))
            g.lathe([(.066, 0), (.076, .02), (.076, .17), (.060, .20)], x + .08, d + .06, z, _juice(c, .30), 11)
            g.lathe([(.064, .20), (.064, .225), (.016, .235), (.016, .25), (0, .252)], x + .08, d + .06, z, _chr(), 11)
            g.box(x + .045, x + .115, d - .022, d - .018, z + .06, z + .13, cr)
            x += .172
        elif kind == 'tins':
            c, h = r.choice(('#c8302e', '#28508a', '#e8b428', '#3a8a5a')), r.choice((.10, .10, .20))
            for k in range(1 if h > .15 else 2):
                _tin(g, x + .055, d + .05, z + k * .104, .05, h, c, '#efe8da', 10)
            x += .112
        else:
            for k, (p, q) in enumerate(((0, 0), (1, 0), (.5, 1))):
                g.lathe([(.055, 0), (.055, -.13), (.018, -.13), (.018, -.115), (0, -.115)], x + .058 + p * .112, d + .12, z + .056 + q * .096, flat('#f4f4ee', .9), 10, 'y')
            x += .25


REMEDIES = ('jars', 'amber', 'boxes', 'sweets', 'blue', 'tins', 'jars', 'green', 'rolls', 'amber', 'boxes', 'sold')


def apothecary(K, u0, u1, y=None, h=4.0, words=DRUGS, sign='WE HAVE SOMETHING FOR THAT', c='#2f5f50', rows=4, order=REMEDIES, cat_='#d87a30', open_=None, power=36, name='catnip'):
    """druggist's wall unit: `rows` rows of small labelled drawers, a marble ledge, lit shelves full of jars, bottles, cartons and tins (order = kinds bay by bay, 'sold' = a card), gold
    words on the cornice. The drawer CATNIP stands open and has a cat asleep in it (cat_ = its fur, None = no cat). h = height in metres; best 90 to 200 u wide"""
    g, x0, x1, r, dp = G('apothecary'), X(u0), X(u1), R(), .46
    d = _front(y, dp)
    b, w, m, m2, zb = d + dp, x1 - x0, paint(c, .35, .2, .35, coat=.2), paint(shade(c, .10), .35, .2, .3, coat=.2), .12 + rows * .27
    g.box(x0 + .03, x1 - .03, d + .03, b, 0, .12, _dark())
    g.box(x0, x1, d, b, .12, zb, m)
    n = max(3, round(w / .54))
    at = (min(1, rows - 1), max(0, n - 3)) if open_ is None else open_
    words = list(words) * 3
    if cat_:
        words[at[0] * n + at[1]] = 'CATNIP'
    for x, z in _drawers(g, x0 + .04, x1 - .04, .135, zb - .012, d, n, rows, words[:n * rows], m2, (at,) if cat_ else ()):
        _sleeping_cat(K, x, d - .17, z + .11, cat_, name, .80)
    g.box(x0 - .03, x1 + .03, d - .05, b, zb, zb + .045, marble('#e8e2d8'))
    zb += .045
    ub, zt, nb = b - .27, h - .32, max(1, round(w / 1.30))
    g.box(x0, x1, b - .02, b - .003, zb, zt, roomwall('#b8d0bc', '#fff2d4', .62, zb, h))
    ns = max(1, int((zt - zb) / .37))
    H, k = (zt - zb) / ns, r.randrange(3)
    for i in range(nb + 1):
        a = min(max(x0 + w * i / nb, x0 + .035), x1 - .035)
        g.box(a - .035, a + .035, ub, b - .02, zb, zt, m)
        g.box(a - .022, a + .022, ub - .012, ub, zb + .05, zt - .05, m2)
    for j in range(ns):
        if j:
            g.box(x0 + .01, x1 - .01, ub + .012, b - .02, zb + H * j - .028, zb + H * j, m2)
        for i in range(nb):
            _remedies(g, x0 + w * i / nb + .05, x0 + w * (i + 1) / nb - .05, zb + H * j, b - .17, order[(k + j * 5 + i) % len(order)], r)
    g.box(x0 - .02, x1 + .02, ub - .03, b, zt, h - .04, m)
    g.box(x0 - .08, x1 + .08, ub - .09, b, h - .04, h, m2)
    g.box(x0 - .05, x1 + .05, ub - .06, b, zt - .03, zt, m2)
    if sign:
        _raised(sign, (x0 + x1) / 2, (zt + h - .04) / 2, .20, None, ub - .036, w=w * .92)
    g.build()
    if power:
        light('AREA', ((x0 + x1) / 2, ub - .30, h - .15), power, '#ffe8c0', w * .9, (math.radians(24), 0, 0), .15)


def show_globe(K, u, z=.92, y=None, c='#e8304a', h=.95, top=None, power=14, name='globe_red'):
    """druggist's show globe: a tall glass vessel of coloured water that glows, small bubbles rise in it (name=None: still). z = height in metres of what it stands on; top = screen line
    where a chain comes from, then it hangs with its foot at z. 11 u wide, 27 high. Red and green belong together"""
    g, x = G('show globe'), X(u)
    d = _front(y, .36) + .18 if y is None else D(y)
    go, q = _bra(), h
    g.lathe([(.17 * q, 0), (.17 * q, .02), (.10 * q, .04), (.035 * q, .08), (.030 * q, .13), (.06 * q, .165), (.05 * q, .185)], x, d, z, go, 20)
    g.lathe([(.045 * q, .175 * q), (.13 * q, .25 * q), (.180 * q, .36 * q), (.165 * q, .47 * q), (.10 * q, .56 * q), (0, .56 * q)], x, d, z, emit(c, 2.6, 1.55), 26)
    g.lathe([(.050 * q, .17 * q), (.145 * q, .25 * q), (.195 * q, .36 * q), (.178 * q, .48 * q), (.085 * q, .62 * q), (.045 * q, .70 * q)], x, d, z, glass(hexmix(c, '#ffffff', .72), .18, .03, 0.), 26)
    g.lathe([(.048 * q, .70 * q), (.055 * q, .715 * q), (.048 * q, .73 * q)], x, d, z, go, 16)
    g.lathe([(.040 * q, .73 * q), (.082 * q, .78 * q), (.082 * q, .83 * q), (.03 * q, .88 * q)], x, d, z, emit(c, 2., 1.25), 18)
    g.lathe([(.026 * q, .88 * q), (.034 * q, .92 * q), (.022 * q, .97 * q), (0, 1.02 * q)], x, d, z, flat('#f4f8f0', .08, .9), 12)
    for a in (-1, 1):
        g.tube([(x + a * .10 * q, d - .155 * q, z + (.29 + .03 * k) * q) for k in range(5)][: 5 if a < 0 else 2], .008 * q, emit('#ffffff', 2, 1.9), 5)
    if top is not None:
        for a in (-1, 1):
            g.tube([(x + a * .17 * q, d, z + .02), (x + a * .21 * q, d, z + .45 * q), (x, d, z + 1.22 * q)], .007, go, 5)
        g.tube([(x, d, z + 1.22 * q), (x, d, Z(top, d))], .009, go, 5)
    g.build()
    bub = []
    for k in range(4):
        s = G('bubble noink')
        s.ball(0, 0, 0, .012 * (1 + k % 2 * .4), emit('#fff4f0', 3, 2.3), 7)
        bub += s.build([(0, 0, 0)])

    def pose(i):
        for k, o in enumerate(bub):
            f = (i / 8 + k * .27) % 1.
            o.location = (x + (.05 * math.sin(k * 2.2) + .012 * math.sin(f * 9 + k)) * q, d - (.10 + .09 * math.sin(f * 3.1)) * q, z + (.24 + .30 * f) * q)
    pose(0)
    if name:
        K.anim(name, (U(x - .17 * q), U(x + .17 * q), SY(z + .58 * q, d), SY(z + .18 * q, d)), 8, 5, pose)
        K.glow(u, SY(z + .38 * q, d), 26, c, .16)
    if power:
        light('POINT', (x, d - .30, z + .36 * q), power, c, .12)


@_art
def _dial_art(labels, middle, a0=-130, a1=130, marks=50, bg='#f8f0dc', rim='#2a2430', zones=(), n=320):
    """round dial: words along an arc = (angle from the top, word, size, colour), lines in the middle = (words, size, height -1..1, colour, font), zones = (angle, angle, colour)"""
    im = Image.new('RGBA', (n * 2, n * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 2 * n - 4, 2 * n - 4), fill=bg)
    for a, b, c in zones:
        d.arc((n * .06, n * .06, n * 1.94, n * 1.94), a - 90, b - 90, fill=c, width=int(n * .20))
    for k in range(marks + 1):
        a, q = math.radians(a0 + (a1 - a0) * k / marks), .77 if k % 5 == 0 else .85
        d.line((n + n * .93 * math.sin(a), n - n * .93 * math.cos(a), n + n * q * math.sin(a), n - n * q * math.cos(a)), fill=rim, width=9 if k % 5 == 0 else 5)
    for a, t, s, c in labels:
        f = font(BEBAS, s * 2)
        q = Image.new('RGBA', (int(d.textlength(t, font=f)) + 8, int(s * 2.5)), (0, 0, 0, 0))
        ImageDraw.Draw(q).text((4, 0), t, font=f, fill=c)
        q = q.rotate(-a, expand=True, resample=Image.BICUBIC)
        a = math.radians(a)
        im.alpha_composite(q, (int(n + n * .60 * math.sin(a) - q.width / 2), int(n - n * .60 * math.cos(a) - q.height / 2)))
    for t, s, dy, c, fo in middle:
        _at(d, t, fo, s * 2, n, n + dy * n, c, n * 1.0)
    return im.resize((n, n), Image.LANCZOS)


def _needle(K, x, y, z, L, a, name, wob=(0, 3, -2, 4, 1, -3), c=INK, wait=(1, 5), fps=11, w=.014):
    """hand of a dial at angle a (degrees from the top, clockwise) that trembles now and then"""
    g = G('needle')
    g.poly([(-w, 0, -L * .28), (w, 0, -L * .28), (w * .25, 0, L), (-w * .25, 0, L)], flat(c))
    g.lathe([(w * 2.2, .002), (w * 2.2, -.008), (0, -.008)], 0, 0, 0, _bra(), 12, 'y')
    o = g.build([(x, y, z)])

    def pose(i):
        for q in o:
            q.rotation_euler = (0, math.radians(a + wob[i]), 0)
    pose(0)
    if name:
        q = L * S + 1
        K.anim(name, (U(x) - q, U(x) + q, SY(z, y) - q, SY(z, y) + q), len(wob), fps, pose, wait=list(wait), runs=2)


def penny_scale(K, u, y=226, words='YOUR WEIGHT|& FORTUNE', note_='IT LIES|(KINDLY)', c='#b82a34', name='scale'):
    """tall iron penny scale with a big dial whose needle trembles, a mirror in its column, coin slot and a fortune card sticking out; 17 u wide, 52 high; y = its front foot"""
    g, x, go, m = G('penny scale'), X(u), _bra(), paint(c, .25, .25, .35, under='#d8c8a8', coat=.4)
    d = D(y) + .56
    g.box(x - .27, x + .27, d - .56, d + .16, .02, .11, m)
    g.box(x - .22, x + .22, d - .52, d - .10, .11, .125, rubber())
    for a in range(5):
        g.box(x - .19 + a * .085, x - .15 + a * .085, d - .50, d - .12, .125, .131, ss('#a8acb2'))
    g.slab([(x - .19, .11), (x + .19, .11), (x + .12, .42), (x + .10, 1.08), (x - .10, 1.08), (x - .12, .42)], d - .10, d + .12, m)
    g.box(x - .065, x + .065, d - .108, d - .10, .48, .98, go)
    g.box(x - .052, x + .052, d - .114, d - .108, .495, .965, ss('#dfe8ea', .12))
    z = 1.36
    g.lathe([(.30, .10), (.315, .06), (.315, -.08), (.285, -.105), (.27, -.085)], x, d, z, m, 36, 'y')
    g.lathe([(.287, -.095), (.279, -.112), (.268, -.095)], x, d, z, go, 36, 'y')
    t = words.split('|')
    _pic(_dial_art(tuple((-120 + 40 * k, str(k * 50), 34, INK) for k in range(7)), tuple((s, 40, -.16 + .22 * k, RED, BEBAS) for k, s in enumerate(t))), x, z, .53, .53, y=d - .092, rough=.4, glow=.25)
    _needle(K, x, d - .110, z, .20, -62, name, c=RED)
    g.slab([(x - .16, z + .30), (x + .16, z + .30), (x + .12, z + .43), (x + .05, z + .50), (x - .05, z + .50), (x - .12, z + .43)], d - .03, d + .03, m)
    _word('1¢', x, z + .385, .11, '#f8e8b0', d - .032, ALFA)
    g.box(x + .13, x + .21, d - .13, d - .05, .86, 1.0, go)
    g.box(x + .165, x + .175, d - .136, d - .13, .90, .97, _dark())
    g.rbox(x + .17, d - .16, .862, .055, .09, .006, .15, flat('#f4efe4'))
    g.build()
    if note_:
        _pic(_note(note_, '#f2e08a', '#2a2430', MARKER, 150, 90), x - .02, .28, .34, .21, y=d - .125, rot=-.05)


SODAS = ('EGG CREAM > .75', 'CHERRY FIZZ > .60', 'LEMON RICKEY > .60', 'COUGH FLOAT > 1.25')


def soda_fountain(K, u0, u1, y=214, menu=SODAS, stools=4, c='#2f7a62', top='#efe8dc', power=40, name='drip'):
    """marble soda fountain standing free: chrome gooseneck taps (one drips), syrup pumps, straws under glass, a finished sundae, stools in front, and on the wall behind it a lit price board
    between two mirrors. 100 to 150 u wide; y = front foot of the counter, the stools stand 8 u nearer; about 1 m clear behind it"""
    g, x0, x1, ch = G('soda fountain'), X(u0), X(u1), _chr()
    d, w, H, r, xm = D(y), x1 - x0, 1.0, R(), (x0 + x1) / 2
    b = d + .60
    g.box(x0 + .05, x1 - .05, d + .06, b, 0, .12, _dark())
    g.box(x0, x1, d, b, .12, H, paint(c, .3, .2, .4, coat=.4))
    n = max(3, round(w / .62))
    for k in range(n):                                                 # tiled panels between chrome ribs
        a = x0 + w * k / n
        g.box(a + .05, a + w / n - .05, d - .012, d, .22, H - .13, checker(shade(c, .22), '#f6f0e0', .115, .15, '#8a9a90', .2))
        g.box(a - .012 + (.012 if k == 0 else 0), a + .012, d - .022, d, .12, H, ch)
    g.box(x1 - .012, x1, d - .022, d, .12, H, ch)
    g.box(x0 - .04, x1 + .04, d - .11, b + .04, H, H + .05, marble(top))
    g.box(x0 - .04, x1 + .04, d - .116, d - .11, H + .010, H + .040, ch)
    g.tube([(x0 + .05, d - .16, .20), (x1 - .05, d - .16, .20)], .020, _bra(), 9)
    for k in range(3):
        a = x0 + .25 + (w - .5) * k / 2
        g.tube([(a, d, .16), (a, d - .16, .20)], .014, _bra(), 6)
    z = H + .05
    g.box(xm - .46, xm + .46, d + .20, d + .52, z, z + .36, marble('#3a5a50', '#a8c8b8', 1.6))      # draught box and three goosenecks
    g.box(xm - .50, xm + .50, d + .16, d + .56, z + .36, z + .40, ch)
    g.lathe([(.07, 0), (.10, .06), (.10, .12), (.04, .17), (0, .19)], xm, d + .36, z + .40, _juice('#f4e8c8', .35), 18)
    for k in (-1, 0, 1):
        a = xm + k * .30
        g.tube([(a, d + .22, z + .22), (a, d + .20, z + .56), (a, d + .13, z + .64), (a, d + .04, z + .62), (a, d + .02, z + .50)], .030, ch, 10)
        g.lathe([(.038, 0), (.038, .06)], a, d + .02, z + .45, _bra(), 10)
        g.tube([(a, d + .19, z + .58), (a, d + .17, z + .76)], [.014, .024], flat(('#c8302e', '#28508a', '#e8b428')[k + 1], .3), 8)
    g.lathe([(.038, 0), (.054, .19), (.049, .19), (.038, .03), (0, .03)], xm, d + .02, z, glass('#e8f4f4', .2, .03, 0.), 14)
    g.lathe([(0, .02), (.038, .02), (.046, .11), (0, .11)], xm, d + .02, z, _juice('#e8a050', .3), 12)
    e = (x0 + .54 + xm - .50) / 2 + .12                                # cake under a glass dome
    _plate(g, e, d + .28, z + .05, .19)
    g.lathe([(.05, 0), (.03, .05)], e, d + .28, z, _chr(), 12)
    g.lathe([(.135, 0), (.135, .11), (.12, .125), (0, .125)], e, d + .28, z + .075, flat('#7a3f2a', .5), 20)
    g.lathe([(.139, .085), (.139, .115), (.12, .132), (0, .132)], e, d + .28, z + .075, flat('#fbeedd', .4), 20)
    for k in range(6):
        g.ball(e + .09 * math.cos(k * 1.05), d + .28 + .09 * math.sin(k * 1.05), z + .22, .016, flat('#d8203a', .2, .8), 7)
    g.lathe([(.18, .06), (.18, .20), (.14, .27), (.04, .30), (.02, .33), (0, .34)], e, d + .28, z, glass('#eaf6f4', .22, .03, 0.), 22)
    a, q = x1 - .30, .16
    g.box(a - 3 * q - .12, a + .12, d + .10, d + .34, z, z + .13, ch)  # syrup pumps
    for k, (t, co) in enumerate((('CHERRY', '#c8283a'), ('LEMON', '#e8c030'), ('VANILLA', '#f0e4c0'), ('COUGH', '#6a3a8a'))):
        p = a - (3 - k) * q
        g.lathe([(.062, .10), (.066, .13), (.066, .22), (.05, .235), (0, .24)], p, d + .22, z, flat('#f4f0e4', .15, .6), 16)
        g.tube([(p, d + .22, z + .23), (p, d + .22, z + .33), (p, d + .13, z + .35), (p, d + .12, z + .32)], .010, ch, 6)
        g.box(p - .055, p + .055, d + .146, d + .150, z + .145, z + .200, flat(co))
        _word(t, p, z + .172, .032, '#ffffff' if k != 2 else INK, d + .145, w=.10)
    a = x0 + .24                                                       # straws, sundae, napkins
    for k in range(16):
        t, e = k * 2.4, .014 * math.sqrt(k)
        g.tube([(a + e * math.cos(t), d + .30 + e * math.sin(t), z + .02), (a + 1.5 * e * math.cos(t), d + .30 + 1.5 * e * math.sin(t), z + .27)], .0055, flat(('#f4efe4', '#e8405a')[k % 2], .6), 5)
    g.lathe([(.075, 0), (.075, .02), (.068, .025), (.068, .29), (.055, .33), (.0, .35)], a, d + .30, z, glass('#e8f6f4', .18, .03, 0.), 18)
    g.ball(a, d + .30, z + .365, .018, ch, 9)
    a += .30
    g.lathe([(.05, 0), (.05, .008), (.012, .02), (.012, .06), (.035, .09), (.055, .19)], a, d + .16, z, _juice('#f0a8b8', .25), 16)
    for e, q, co in ((-.022, .036, '#fff2dc'), (.024, .036, '#7a4a2a'), (0, .034, '#f4b0c0')):
        g.ball(a + e, d + .16, z + (.205 if e else .245), q, flat(co, .5), 10)
    g.ball(a, d + .15, z + .285, .014, flat('#d8203a', .15, .8), 8)
    g.box(a + .20, a + .34, d + .14, d + .24, z, z + .11, ch)
    g.box(a + .215, a + .325, d + .136, d + .14, z + .02, z + .09, flat('#f4f4ee'))
    for k in range(stools):
        a, e = x0 + w * (k + .5) / stools, D(y + 8)
        g.lathe([(.17, 0), (.17, .012), (.05, .04), (.028, .06), (.028, .60), (.05, .62)], a, e, 0, ch, 20)
        g.lathe([(.165, .62), (.175, .64), (.175, .665), (.165, .67)], a, e, 0, ch, 24)
        g.lathe([(.17, .67), (.178, .70), (.165, .735), (.08, .752), (0, .752)], a, e, 0, flat('#c8303a', .25, .6), 24)
    bw, bz = min(2.1, w * .44), Z(y - 96)                             # wall behind: price board and mirrors
    if menu:
        g.box(xm - bw / 2 - .05, xm + bw / 2 + .05, -.09, 0, bz - .62, bz + .62, _bra())
        g.slab([(xm - bw * .40, bz + .62), (xm + bw * .40, bz + .62)] + [(xm + bw * .40 * math.cos(t * math.pi / 14), bz + .62 + .36 * math.sin(t * math.pi / 14)) for t in range(1, 14)], -.08, -.004, paint(c, .3, .2, .3))
        _raised('SODA', xm, bz + .77, .21, None, -.085, OLEO)
        _pic(_chart_art(('FOUNTAIN',) + tuple(menu), 380, 220, '#fff6dc', '#2a1c24', '#c8302e', BEBAS), xm, bz, bw, 1.21, y=-.096, glow=.80)
        for s in (-1, 1):
            q, e = xm + s * (bw / 2 + (w - bw) * .25 + .05), (w - bw) * .19
            if e > .18:
                g.box(q - e - .05, q + e + .05, -.05, 0, bz - .62, bz + .62, _bra())
                _pic(_reflection(int(e * 260), 306, 5 + s, ''), q, bz, e * 2, 1.18, y=-.056, rough=.2)
                for t, z_ in enumerate((bz - .60, bz - .08)):
                    g.box(q - e, q + e, -.22, -.06, z_ - .025, z_, glass('#d8f0ec', .25, .05, 0.))
                    g.box(q - e, q + e, -.226, -.22, z_ - .025, z_, ch)
                    n = max(2, int(e * 2 / .17))
                    for j in range(n):
                        a = q - e + e * 2 * (j + .5) / n
                        if t:                                          # syrup bottles above, sundae glasses below
                            _bottle(g, a, -.14, z_, .34, .046, ('#c8283a', '#e8b030', '#6a3a8a', '#e87a30', '#4a9a5a')[(j + s) % 5], '#d8dce0', '#f4ecd8', 12)
                        else:
                            g.lathe([(.034, 0), (.010, .014), (.010, .06), (.034, .10), (.052, .21)], a, -.14, z_, _juice('#cfe8e4', .22), 12)
    g.build()
    drop = G('drop noink')
    drop.ball(0, 0, 0, .016, emit('#fff0d8', 3, 1.8), 7, rz=.023)
    o = drop.build([(xm, d + .02, z + .44)])

    def pose(i):
        for q in o:
            q.location.z = z + (.435, .420, .36, .25, .13, .435)[i]
            q.hide_render = i == 5
    pose(0)
    if name:
        K.anim(name, (U(xm) - 2.2, U(xm) + 2.2, SY(z + .47, d) - 1, SY(z + .06, d) + 1), 6, 10, pose, wait=[1, 3])
    if power:
        light('AREA', (xm, d + .1, 2.7), power, '#fff0d4', w * .8, (0, 0, 0), .4)
        light('AREA', (xm, -.55, bz + .75), power * .45, '#ffe8c0', w * .8, (math.radians(30), 0, 0), .12)


@_art
def _eye_art(rows, w=260, h=420):
    im = Image.new('RGBA', (w, h), '#fbf8ec')
    d = ImageDraw.Draw(im)
    size = [h * q for q in (.225, .175, .145, .115, .095, .080, .065)][:len(rows)]
    y = h * .045
    for k, (t, q) in enumerate(zip(rows, size)):
        step = min(w * .86 / len(t), q * 1.22)
        for i, a in enumerate(t):
            _at(d, a, ALFA, q * 1.18, w / 2 + (i - (len(t) - 1) / 2) * step, y + q / 2, INK, step * .92)
        y += q + h * .024
        if k in (2, 4):
            d.rectangle((w * .06, y - h * .016, w * .94, y - h * .006), fill=('#2a9a5a', '#d8303a')[k == 2])
    return im


def eye_chart(K, u, y, rows=('G', 'OO', 'DEY', 'ESNO', 'WGOTO', 'BED'), w=.86, note_='READ IT ALOUD.|THEN DO IT.', power=10, name=None):
    """lit box with an eye chart; read line by line it says GOOD EYES NOW GO TO BED. u, y = its middle; a pointer hangs beside it, a handwritten note below. 30 u wide, 51 high with the note"""
    g, x, z, h = G('eye chart'), X(u), Z(y), w * 420 / 260
    g.box(x - w / 2 - .04, x + w / 2 + .04, -.12, 0, z - h / 2 - .04, z + h / 2 + .04, ss('#c8ced2'))
    g.prism([(-.24, z + h / 2 + .10), (-.12, z + h / 2 + .02), (0, z + h / 2 + .02), (0, z + h / 2 + .10)], x - w / 2 - .02, x + w / 2 + .02, ss('#aeb6bc'))
    g.tube([(x + w / 2 + .13, -.03, z + h * .40), (x + w / 2 + .15, -.03, z - h * .36)], .011, wood('#c89050', rough=.4), 6)
    g.ball(x + w / 2 + .13, -.03, z + h * .41, .020, flat(RED, .3), 8)
    g.tube([(x + w / 2 + .13, -.02, z + h * .42), (x + w / 2 + .11, -.01, z + h * .47)], .004, _dark(), 4)
    g.build()
    with grab() as o:
        _pic(_eye_art(tuple(rows)), x, z, w, h, y=-.126, glow=.92)
        if power:
            light('AREA', (x, -.45, z), power, '#f4fff0', w, (math.radians(90), 0, math.pi), h)
    if name:
        K.flicker(name, (u - 18, u + 18, y - 26, y + 26), o, 'buzz')
    if note_:
        note(K, u, SY(z - h / 2 - .26), note_, .80, '#f2e08a', '#2a2430', None, tape=True)


def green_cross(K, u, y, h=1.15, c='#2aff86', power=46, name='cross'):
    """the chemist's green cross as a wall sign: three crosses of neon that light up one after the other from the middle, a white mortar and pestle inside. h = height in metres"""
    g, x, z = G('green cross'), X(u), Z(y)

    def ring(k, e=0.):
        a, b = h * .5 * k - e, h * .185 * k ** .55 - e
        return [(x - b, z + a), (x + b, z + a), (x + b, z + b), (x + a, z + b), (x + a, z - b), (x + b, z - b), (x + b, z - a), (x - b, z - a), (x - b, z - b), (x - a, z - b), (x - a, z + b), (x - b, z + b)]
    g.slab(ring(1.10)[::-1], -.09, 0, paint('#14463a', .4, .2, .3))
    g.slab(ring(1.02)[::-1], -.10, -.09, flat('#0c2a24', .35, .5))
    on, off = _glass(c, .95), flat('#1a7a50', .25, .6)
    sets = []
    for k, r_ in ((2, .94), (1, .70)):
        for m, s in ((on, 1), (off, 0)):
            q = G('cross tube')
            p = [(a, -.125, b) for a, b in ring(r_)]
            q.tube(p + [p[0], p[1]], .020 if k == 2 else .016, m, 8)
            sets.append((k, s, [q.build()]))
    wh = emit('#f4fff4', 5, 2.1)
    s = h * .30
    g.slab([(x - .40 * s, z + .10 * s), (x - .28 * s, z - .38 * s), (x + .28 * s, z - .38 * s), (x + .40 * s, z + .10 * s)], -.125, -.115, wh)
    g.slab([(x - .22 * s, z - .56 * s), (x + .22 * s, z - .56 * s), (x + .12 * s, z - .42 * s), (x - .12 * s, z - .42 * s)], -.125, -.115, wh)
    g.tube([(x - .02 * s, -.12, z + .16 * s), (x + .36 * s, -.12, z + .62 * s)], [.05 * s, .085 * s], wh, 8)
    g.build()

    def pose(i):
        for k, s_, o in sets:
            lit_ = i in (0, 1, 2, 3) or (i == 5 and k == 1)
            for q in o:
                q.hide_render = bool(s_) != lit_
    pose(0)
    if name:
        K.anim(name, geo.bounds([o for _, _, q in sets for o in q], 1.5), 6, 3, pose)
        K.glow(u, y, 40, c, .28)
    if power:
        light('AREA', (x, -.55, z), power, c, h * .8, (math.radians(90), 0, 0))
        light('POINT', (x, -.30, z), power * .5, c, .3)


@_art
def _frost_art(w, h, c0='#fff0c4', c1='#c89a5a'):
    """fluted glass with a lamp behind it"""
    im = Image.new('RGBA', (w, h))
    px = im.load()
    a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (c0, c1)]
    for i in range(w):
        f = .93 + .07 * math.cos(i * 2 * math.pi / 9)
        for j in range(h):
            q = min(1., math.hypot((i - w * .68) / (w * .62), (j - h * .26) / (h * .95)))
            px[i, j] = tuple(int((m + (n - m) * q) * f) for m, n in zip(a, b)) + (255,)
    return im


@_art
def _catshade(i, w=300, h=180):
    """shadows on a frosted pane: shelf, jars, and a cat who would like one of them on the floor"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d, c, y = ImageDraw.Draw(im), (52, 38, 50, 225), h - 24
    d.rectangle((0, y, w, y + 9), fill=c)
    for x, a, b in ((20, 26, 62), (52, 20, 44), (250, 24, 70), (280, 22, 50)):
        d.rounded_rectangle((x - a / 2, y - b, x + a / 2, y), 5, fill=c)
        d.rectangle((x - a * .24, y - b - 9, x + a * .24, y - b), fill=c)
    t = (0, .5, 1, .5, 0, -.5)[i]
    d.ellipse((92, y - 66, 152, y + 4), fill=c)                        # cat
    d.ellipse((122, y - 100, 166, y - 60), fill=c)
    for a in (126, 148):
        d.polygon([(a, y - 90), (a + 5 + t, y - 112), (a + 15, y - 94)], fill=c)
    p = [(98 - 34 * q - 10 * t * math.sin(q * 3), y - 6 - 44 * q * q - 5 * math.cos(q * 5 + t)) for q in [k / 9 for k in range(10)]]
    d.line(p, fill=c, width=9, joint='curve')
    e = (0, 8, 22, 30, 22, 8)[i]
    d.line((146, y - 44, 158 + e, y - 40 + (4 if e > 20 else 12)), fill=c, width=11)
    k, x = (0, 0, .03, .13, .04, 0)[i], 198
    jar = [(-13, 0), (13, 0), (13, -46), (7, -50), (7, -60), (-7, -60), (-7, -50), (-13, -46)]
    d.polygon([(x + 13 + (a - 13) * math.cos(k) - b * math.sin(k), y + (a - 13) * math.sin(k) + b * math.cos(k)) for a, b in jar], fill=c)
    return im.filter(ImageFilter.GaussianBlur(1.8))


def dispensary(K, u0, u1, y0=92, y1=150, words='PRESCRIPTIONS', note_="RING ONCE.|I'M OLD,|NOT DEAF.", c='#2f5f50', power=30, name='shadowcat'):
    """hatch to the back room: gold words over a pane of fluted glass with a lamp behind it, on which the shadow of a cat pushes a jar; below it a ledge with bell, paper bags and a note.
    y0, y1 = top and ledge on the wall; best 80 to 110 u wide"""
    g, x0, x1, m = G('dispensary'), X(u0), X(u1), paint(c, .35, .2, .35, coat=.2)
    z0, z1, w, xm, m2 = Z(y1), Z(y0), X(u1) - X(u0), (X(u0) + X(u1)) / 2, paint(shade(c, .10), .35, .2, .3, coat=.2)
    zf = z1 - .34
    g.box(x0, x1, -.12, 0, z0, z0 + .09, m)
    g.box(x0, x1, -.12, 0, zf - .05, z1 - .04, m)
    g.box(x0 - .06, x1 + .06, -.18, 0, z1 - .04, z1, m2)
    for a in (x0, x1 - .10):
        g.box(a, a + .10, -.13, 0, z0 + .09, zf - .05, m)
    for k in (1, 2):
        a = x0 + .10 + (w - .20) * k / 3
        g.box(a - .036, a + .036, -.11, -.045, z0 + .09, zf - .05, m2)
    _raised(words, xm, (zf + z1) / 2 - .045, .21, None, -.127, w=w * .90)
    hh, ww = zf - .05 - z0 - .09, w - .20
    _pic(_frost_art(330, int(330 * hh / ww)), xm, z0 + .09 + hh / 2, ww, hh, y=-.02, glow=.95)
    q = min(ww * .92, hh * 300 / 180)
    o = [_pic(_catshade(i), xm + (ww - q) * .1, z0 + .09 + q * .3, q, q * .6, y=-.030, glow=.2) for i in range(6)]

    def pose(i):
        for k, p in enumerate(o):
            p.hide_render = k != (0, 1, 0, 5, 0, 1, 2, 3, 3, 2, 1, 0)[i]
    pose(0)
    if name:
        K.anim(name, geo.bounds(o, 0.), 12, 5, pose, wait=[1, 5])
        K.glow((u0 + u1) / 2, (y0 + y1) / 2, 40, '#ffe0a0', .12)
    g.box(x0 - .08, x1 + .08, -.38, 0, z0 - .05, z0, marble('#e8e2d8'))
    for a in (x0 + .10, x1 - .16):
        g.prism([(-.32, z0 - .05), (0, z0 - .28), (0, z0 - .05)], a, a + .06, m)
    a = xm - w * .12
    g.lathe([(.055, 0), (.055, .012), (.048, .02), (.040, .045), (.012, .062), (.012, .075), (0, .078)], a, -.24, z0, _bra(), 18)
    for k, (e, t) in enumerate(((.30, .22), (.42, .17))):              # stapled paper bags
        e = x1 - e - .02
        g.box(e - .06, e + .06, -.20, -.12, z0, z0 + t, flat('#f4ecd8' if k else '#e8f0ea', .9))
        g.box(e - .035, e + .035, -.206, -.202, z0 + t * .35, z0 + t * .68, flat('#2f9a6a'))
        g.box(e - .015, e + .015, -.206, -.202, z0 + t - .025, z0 + t - .016, _ste())
    g.build()
    if note_:
        _pic(_note(note_, '#f4efe4', '#28508a', MARKER, 200, 150), x0 + .32, z0 + .185, .46, .345, y=-.30, rot=.02)
    if power:
        light('AREA', (xm, -.75, z1 + .10), power, '#ffe6c0', w * .8, (math.radians(38), 0, 0), .15)


@_art
def _coat_art(words, c='#24344e', w=230, h=330):
    """work jacket seen from behind, hanging from its loop"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dk, lt, ed = shade(c, -.30), shade(c, .16), shade(c, -.55)
    for s in (0, 1):
        p = [(70, 40), (34, 62), (12, 250), (52, 258), (76, 110)]
        d.polygon([(w - x if s else x, y) for x, y in p], fill=dk if s else c, outline=ed, width=4)
        d.rectangle(((w - 54 if s else 14), 226, (w - 14 if s else 54), 244), fill='#e8d86a')
    d.polygon([(82, 26), (148, 26), (166, 42), (178, 300), (52, 300), (64, 42)], fill=c, outline=ed, width=4)
    d.polygon([(136, 30), (148, 26), (166, 42), (178, 300), (150, 300)], fill=shade(c, -.14))
    d.polygon([(82, 26), (148, 26), (138, 44), (92, 44)], fill=lt)
    d.arc((104, 4, 126, 34), 180, 360, fill='#c8b060', width=5)
    for x in (92, 134):
        d.line((x, 180, x + (4 if x > 100 else -4), 298), fill=dk, width=4)
    d.rectangle((55, 236, 175, 256), fill='#e8d86a')
    d.rectangle((55, 243, 175, 249), fill='#f8f8f0')
    for k, s in enumerate(words.split('|') if words else ()):
        _at(d, s, BEBAS, 50, w / 2, 84 + k * 44, '#f8f4e4', 104)
    return im


def medic_corner(K, u, y=None, radio=True, words='MILE|NIGHT|CREW', c='#24344e'):
    """where the night medic hangs her things: jacket on a hook, first-aid bag, folded stretcher against the wall, a shelf with the ambulance radio in its cradle (radio=False: only the curled
    cord hangs there). 51 u wide, 61 high; u = its middle"""
    g, x, r = G('medic corner'), X(u), R()
    d = _front(y, .10)
    wd = wood('#a8703c', rough=.45)
    g.box(x - .78, x + .78, -.05, 0, 2.02, 2.16, wd)                   # rail with hooks
    for k in range(4):
        a = x - .62 + k * .42
        g.tube([(a, -.05, 2.10), (a, -.13, 2.06), (a, -.15, 2.12)], .014, _bra(), 7)
    _pic(_coat_art(words, c), x + .25, 1.52, .90, 1.29, y=-.16, rough=.9)
    b = flat('#e0502c', .6)                                            # bag
    g.tube([(x - .62, -.15, 2.09), (x - .78, -.17, 1.62), (x - .46, -.17, 1.62), (x - .61, -.15, 2.09)], .014, _dark(), 6)
    g.prism([(-.30, 1.24), (-.06, 1.24), (-.06, 1.62), (-.12, 1.66), (-.24, 1.66), (-.30, 1.60)], x - .84, x - .40, b)
    g.box(x - .84, x - .40, -.312, -.30, 1.44, 1.62, flat('#f07040', .6))
    for a, e in ((.075, .026), (.026, .075)):
        g.box(x - .62 - a, x - .62 + a, -.318, -.313, 1.36 - e, 1.36 + e, flat('#fbf8f0'))
    q = d - .05                                                        # stretcher, folded and leaning
    for s in (-1, 1):
        g.tube([(x + .84 + s * .10, q - .30, .03), (x + .84 + s * .10, q + .04, 1.96)], .022, wood('#c89a5a', rough=.4), 8)
    g.sheet(lambda a, e: (x + .75 + .18 * a, q - .27 + .30 * e - .05 * math.sin(a * 3.14), .22 + 1.52 * e), 5, 8, cloth('#6a7a4a'))
    for z in (.52, 1.34):
        g.sheet(lambda a, e: (x + .72 + .24 * a, q - .28 + .30 * (z / 1.9) - .075 * math.sin(a * 3.14), z + .06 * e), 6, 2, flat('#c8302e', .8))
    z = .98                                                            # shelf with the radio cradle
    g.box(x - .80, x + .52, -.30, 0, z - .035, z, wd)
    for a in (x - .74, x + .40):
        g.prism([(-.26, z - .035), (0, z - .20), (0, z - .035)], a, a + .03, iron())
    a = x - .46
    g.box(a - .15, a + .15, -.25, -.06, z, z + .07, flat('#2a2c34', .4))
    g.box(a + .09, a + .12, -.256, -.25, z + .02, z + .04, emit('#ff4030' if not radio else '#40ff70', 6, 3.2))
    if radio:
        g.box(a - .085, a + .055, -.21, -.10, z + .05, z + .33, flat('#e8a820', .4))
        for k in range(4):
            g.box(a - .065, a + .035, -.216, -.21, z + .10 + k * .024, z + .112 + k * .024, _dark())
        g.box(a - .06, a + .03, -.216, -.21, z + .22, z + .29, flat('#28343a', .2, .6))
        g.tube([(a + .03, -.15, z + .33), (a + .04, -.15, z + .60)], [.010, .006], _dark(), 6)
        g.lathe([(.016, 0), (.016, .03), (0, .03)], a - .045, -.15, z + .33, _dark(), 9)
    n = 46
    g.tube([(a + .15 + .10 * (k / n) + .020 * math.cos(k * 1.35), -.27 + .020 * math.sin(k * 1.35), z + .04 - .42 * math.sin(k / n * 3.1) * .8) for k in range(n)], .0065, _dark(), 5)
    for k in range(3):                                                 # bandage rolls and a folded blanket
        g.lathe([(.055, 0), (.055, -.13), (.018, -.13), (.018, -.115), (0, -.115)], x - .08 + (k % 2) * .115 + (.0575 if k == 2 else 0), -.08, z + .055 + (.095 if k == 2 else 0), flat('#f6f4ec', .9), 14, 'y')
    for k in range(2):
        g.rbox(x + .30, -.15, z + k * .065, .34, .24, .06, r.uniform(-.06, .06), cloth(('#b8302e', '#8a9aa8')[k]))
    g.build()


@_art
def _remedy_art(i, w=220, h=300):
    """enamel signs: a bear with a scarf, a sheep over a fence, an elbow"""
    bg, fg, t0, t1, t2 = (('#f0b83a', '#5a2a1a', "GRUNT'S", 'HONEY TAR', 'FOR COUGHS LIKE A TUBA'), ('#2a3a78', '#f4ecd0', 'SLUMBER', 'SALTS', 'SHEEP NOT INCLUDED'), ('#d8604a', '#fff4dc', "DR. PIM'S", 'ELBOW CREAM', 'ALSO KNEES'))[i % 3]
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)

    def e(x, y, a, b=None, c=fg):
        d.ellipse((x - a, y - (b or a), x + a, y + (b or a)), fill=c)
    if i % 3 == 0:
        c, k = '#8a4a28', '#c8864a'
        for s in (-1, 1):
            e(110 + s * 42, 96, 19, c=c)
            e(110 + s * 42, 96, 10, c=k)
        e(110, 134, 56, 50, c)
        e(110, 152, 27, 21, k)
        e(110, 142, 11, 8, INK)
        d.arc((94, 142, 126, 172), 30, 150, fill=INK, width=4)
        for s in (-1, 1):
            e(110 + s * 24, 122, 6, 7, INK)
            d.line((110 + s * 34, 108, 110 + s * 16, 112), fill=INK, width=4)
        d.rounded_rectangle((56, 172, 164, 200), 12, fill='#c8302e')
        d.polygon([(138, 190), (164, 188), (176, 224), (150, 226)], fill='#a82428')
        for q in (66, 90, 114, 138):
            d.line((q, 174, q - 6, 198), fill='#f4d8b0', width=4)
    elif i % 3 == 1:
        e(170, 92, 22, c='#f8e8a0')
        e(162, 86, 19, c=bg)
        for q in ((40, 80), (76, 96), (128, 78), (190, 140), (30, 150)):
            e(*q, 3, c='#f8f0c8')
        for q in range(6):
            a = q * math.pi / 3
            e(110 + 34 * math.cos(a), 140 + 18 * math.sin(a), 23, c='#f8f4ea')
        e(158, 132, 17, 14, '#3a3444')
        e(163, 129, 3, c='#ffffff')
        for q in (88, 100, 122, 134):
            d.line((q, 164, q + (8 if q > 110 else -8), 184), fill='#3a3444', width=6)
        d.rectangle((20, 194, 200, 201), fill='#c8a878')
        d.rectangle((20, 212, 200, 219), fill='#c8a878')
        for q in (36, 84, 132, 180):
            d.rectangle((q - 5, 186, q + 5, 228), fill='#c8a878')
    else:
        d.line((44, 214, 96, 104), fill='#f0c090', width=38)
        d.line((96, 104, 178, 158), fill='#f0c090', width=34)
        e(96, 106, 21, c='#f0c090')
        e(182, 160, 21, c='#f0c090')
        for q in range(10):
            a = q * math.pi / 5
            d.line((90 + 34 * math.cos(a), 96 + 34 * math.sin(a), 90 + 50 * math.cos(a), 96 + 50 * math.sin(a)), fill='#ffe060', width=6)
        d.ellipse((74, 82, 106, 108), fill='#ffffff')
    _at(d, t0, BEBAS, 44, w / 2, 32, fg, w * .84)
    _at(d, t1, ALFA, 40, w / 2, 246, fg, w * .90)
    _at(d, t2, BEBAS, 24, w / 2, 279, fg, w * .88)
    d.rectangle((5, 5, w - 6, h - 6), outline=fg, width=4)
    return im


def remedy_sign(K, u, y, kind=0, w=.95, rot=0.):
    """enamel advertisement for something that may help: 0 Grunt's Honey Tar (a bear in a scarf), 1 Slumber Salts (sheep not included), 2 Dr. Pim's Elbow Cream. u, y = its middle"""
    g, x, z, h = G('remedy sign'), X(u), Z(y), w * 300 / 220
    if not rot:
        g.box(x - w / 2 - .02, x + w / 2 + .02, -.016, 0, z - h / 2 - .02, z + h / 2 + .02, _ste())
        g.build()
    _pic(_remedy_art(kind), x, z, w, h, y=-.022, rough=.25, rot=rot)


def salts_pyramid(K, u, z=.92, y=None, rows=4, words='SMELLING SALTS|FOR EMERGENCIES|AND MATINEES', c='#c8302e'):
    """tins stacked to a pyramid, one missing in the second row, with a showcard on top; 15 u wide, 26 high, stands on something z metres high"""
    g, x = G('pyramid'), X(u)
    d = _front(y, .16) + .08 if y is None else D(y) + .08
    for j in range(rows):
        for i in range(rows - j):
            if (j, i) != (1, rows - 2):
                _tin(g, x + (i - (rows - j - 1) / 2) * .118, d, z + j * .125, .056, .121, (c, '#28508a')[(i + j) % 5 == 3], '#f4ecd8', 16)
    g.tube([(x, d + .03, z + rows * .125 - .02), (x, d + .03, z + rows * .125 + .12)], .007, _ste(), 5)
    g.build()
    _pic(_note(words, '#fff4d8', RED, BEBAS, 250, 170), x, z + rows * .125 + .22, .56, .38, y=d + .02, rot=.03)


def paper_spinner(K, u, y=228, sign='READ IT,|THEN BUY IT', titles=('NAP|WEEKLY', None, 'TROLLEY', 'ACHES', None, 'HARBOR|LOVE', None), name='spinner'):
    """revolving wire rack for magazines and paperbacks, four sides, five tiers; it creaks round a little now and then as if somebody had just let go of it. 18 u wide, 52 high"""
    g, x, d, wi, r = G('spinner foot'), X(u), D(y) + .24, ss('#c8ced4'), R()
    g.lathe([(.23, 0), (.23, .02), (.05, .05), (.022, .07), (.022, 1.78)], x, d, 0, wi, 20)
    g.build()
    if sign:
        _pic(_note(sign, '#f2d34a', RED, BEBAS, 230, 110), x, 1.86, .62, .30, y=d - .03)
    parts, q = [], G('spinner wires')
    for j in range(5):
        z = .20 + j * .30
        for e in (0., .12):
            q.tube([(.19 * a, .19 * b, z + e) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .006, wi, 4)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q.tube([(.19 * a, .19 * b, .16), (.19 * a, .19 * b, 1.70)], .007, wi, 5)
    for o in q.build([(0, 0, 0)]):
        parts.append((o, 0., 0., 0., 0.))
    k = r.randrange(40)
    for s in range(4):
        for j in range(5):
            for i in (-1, 1) if j % 2 else (0,):
                t = titles[(k + s) % len(titles)]
                hh = .27 if j % 2 else .33
                o = _pic(art2d.cover(k % 60, t.replace('|', ' ') if t else None), 0, 0, min(hh * 90 / 128, .185) if j % 2 else hh * 90 / 128, hh, y=0, rough=.3)
                parts.append((o, i * .093, -.200 - .01 * (i + 1), .21 + j * .30 + hh / 2, s * math.pi / 2))
                k += r.choice((1, 3, 7))

    def pose(i):
        t = .50 + (0, .07, .13, .16, .14, .09, .03, -.01)[i]
        for o, a, b, z, s in parts:
            v = t + s
            o.location = (x + a * math.cos(v) - b * math.sin(v), d + a * math.sin(v) + b * math.cos(v), z)
            o.rotation_euler = (0, 0, v)
    pose(0)
    if name:
        K.anim(name, (u - 10.5, u + 10.5, SY(1.74, d), SY(.12, d)), 8, 8, pose, wait=[4, 11])


# ================================================================================================= BAIT SHOP
@mats.cached
def _twotone(c, c2, z0, z1, rough=.25):
    """back colour above the height z1, belly colour c2 below z0"""
    s = mats.Sh('twotone')
    return s.pbr(s.mix(s.smooth(s.xyz(s.pos())[2], z0, z1), lin(c2), lin(c)), rough, spec=.5)


def bait_tanks(K, u0, u1, y=None, tanks=(('MINNOWS|.60 A DOZEN', 'minnows'), ('WALTER.|NOT BAIT.', 'walter'), ('SHINERS|.75 A DOZEN', 'shiners')), sign='LIVE BAIT', sub='SO FAR', power=20, name='baittanks'):
    """timber rack with lit bait tanks side by side, all moving: shoals of minnows or shiners turn together, bubbles rise, and WALTER, who is not bait, hangs in his own tank; air pump with
    hoses, dip net, buckets on the lower shelf. tanks = (WORDS|PRICE, minnows | shiners | walter). About 34 u a tank, 50 high with the sign"""
    g, x0, x1, r, dp = G('bait tanks'), X(u0), X(u1), R(), .52
    d = _front(y, dp)
    b, w, n, H, h, wd, ga = d + dp, x1 - x0, len(tanks), .80, .50, wood('#8a7450', .5, .6, .6), ss('#a4aeb2', .4)
    for a in (x0, (x0 + x1) / 2 - .04, x1 - .08):
        for e in (d + .01, b - .09):
            g.box(a, a + .08, e, e + .08, 0, H - .05, wd)
    g.box(x0 - .04, x1 + .04, d - .03, b, H - .05, H, wood('#a08a60', .5, .5, .6))
    g.box(x0, x1, d + .03, b, .16, .20, wd)
    W, swim, bub = w / n, [], []
    for k, (t, kind) in enumerate(tanks):
        a, e = x0 + W * k + .03, x0 + W * (k + 1) - .03
        g.box(a, e, d, b - .02, H, H + .03, ga)
        g.box(a - .01, e + .01, d - .01, b - .01, H + h, H + h + .045, ga)
        for p in (a, e - .022):
            g.box(p, p + .022, d, d + .022, H + .03, H + h, ga)
        g.box(a + .02, e - .02, d + .025, b - .04, H + .03, H + .06, flat(('#c8b080', '#7a8a88', '#b8a078')[k % 3], .9))
        for _ in range(int(W * 7)):
            g.ball(r.uniform(a + .06, e - .06), d + r.uniform(.05, .25), H + .07, r.uniform(.014, .032), flat(r.choice(['#8a8a94', '#c8b898', '#5a6a72']), .6), 6)
        for _ in range(3 if kind != 'walter' else 5):
            q, L = r.uniform(a + .08, e - .08), r.uniform(.14, .34)
            g.tube([(q + .02 * math.sin(i * 1.6 + q * 9), d + .34, H + .06 + L * i / 5) for i in range(6)], [.013 * (1 - i / 7) for i in range(6)], flat(r.choice(['#3a9a4a', '#6ab04a', '#2a7a5a']), .6), 5)
        g.quad(a, e, H + .03, H + h, d + .006, glass('#e4f8f4', .08, .03, 0.))
        cc = dict(minnows=('#b8f0dc', '#2a7a78'), shiners=('#a8e4f0', '#22608a'), walter=('#d8f0b0', '#4a7a3a'))[kind]
        _pic(_water(int(W * 130), int(h * 130), *cc, int(u0) + k), (a + e) / 2, H + h / 2 + .02, e - a - .01, h - .03, y=b - .045, glow=.95, rough=.6)
        _pic(_note(t, ('#f4efe4', '#f2e08a', '#e8f0ea')[k % 3], RED if kind == 'walter' else '#28406a', MARKER, 260, 120), (a + e) / 2, H - .27, min(W * .84, .95), min(W * .84, .95) * 120 / 260, y=d - .012, rot=r.uniform(-.04, .04))
        if power:
            light('AREA', ((a + e) / 2, d + .2, H + h - .04), power / n, '#d8fff0', W * .8, (0, 0, 0), .3)
        num, L, cols = dict(minnows=(13, .125, (('#3f6478', '#d8e8ec'), ('#54707a', '#c8dce0'))), shiners=(9, .16, (('#f0c84a', '#d8842a'), ('#f0f4f4', '#3a5a7a'))), walter=(1, .46, (('#a8a04a', '#6a7a34'),)))[kind]
        for i in range(num):
            q = L * r.uniform(.88, 1.12)
            swim.append((_fish(q, *cols[i % len(cols)]), kind, (a + e) / 2, W * .5 - q * .55 - .05, i * .085 + k * 2.1, H + h * (.52 + r.uniform(-.20, .20)) if kind != 'walter' else H + h * .52, d + .08 + .025 * (i % 5)))
        for i in range(3):
            q = G('bubble noink')
            q.ball(0, 0, 0, .011 + .003 * i, emit('#e8fffc', 3, 2.2), 6)
            bub.append((q.build([(0, 0, 0)])[0], e - .10 + .012 * i, d + .12, i / 3 + k * .2))
        g.tube([(e - .10, d + .30, H + h + .02), (e - .10, d + .32, H + h + .16), (x1 - .28, b - .03, H + h + .30)], .009, flat('#d8e8d8', .3), 5)
    g.box(x1 - .36, x1 - .16, b - .10, b - .003, H + h + .26, H + h + .42, flat('#c8502e', .4))        # air pump
    for i in range(3):
        g.box(x1 - .33, x1 - .19, b - .106, b - .10, H + h + .29 + i * .035, H + h + .305 + i * .035, _dark())
    xm, z = x0 + w * .42, H + h + .36
    if sign:
        g.box(xm - w * .32, xm + w * .32, b - .06, b - .003, z - .18, z + .18, paint('#f2ead0', .5, .4, .5, under='#8a7450'))
        _raised(sign, xm - (w * .07 if sub else 0), z, .25, flat('#c8302e', .5), b - .064, ALFA, w=w * (.46 if sub else .58))
        if sub:
            _pic(_note(sub, '#f2e08a', INK, MARKER, 150, 90), xm + w * .25, z - .02, .46, .28, y=b - .075, rot=-.10)
    a = x0 - .10                                                       # dip net
    g.tube([(a, b - .03, 1.52), (a, b - .05, .86)], .013, wood('#c89050', rough=.4), 6)
    g.ring(a, b - .05, .74, .115, .130, b - .06, b - .045, _ste(), 20)
    g.sheet(lambda p, q: (a + .115 * (1 - .65 * q) * math.cos(p * 6.283), b - .06 - .10 * q, .74 + .115 * (1 - .65 * q) * math.sin(p * 6.283) - .06 * q), 12, 3, glass('#c8d8c8', .02, .5, .5))
    for i, (p, c) in enumerate(((.16, '#c8d0d0'), (.47, '#3a78a8'), (.80, '#c8d0d0'))):    # buckets
        q = x0 + w * p
        g.lathe([(.11, 0), (.15, .27), (.155, .28), (.14, .28), (.13, .20), (0, .20)], q, d + .24, .20, galv() if i != 1 else flat(c, .4), 18)
        g.tube([(q - .15, d + .24, .46), (q - .10, d + .16, .36), (q + .10, d + .16, .36), (q + .15, d + .24, .46)], .006, _ste(), 5)
    g.build()

    def pose(i):
        t = 2 * math.pi * i / 12
        for o, kind, x, rx, a, z_, y_ in swim:
            if kind == 'walter':
                o.location, o.scale = (x + .03 * math.sin(t), y_ + .06, z_ + .018 * math.sin(t + 1)), (1 + .02 * math.sin(2 * t), 1, 1)
                continue
            v = t - a
            turn = -math.sin(v)
            o.location = (x + rx * math.cos(v), y_ + .03 * math.sin(v), z_ + .035 * math.sin(v))
            o.scale = (max(.28, abs(turn)) * (1 if turn >= 0 else -1), 1, 1)
        for o, x, y_, a in bub:
            f = (i / 12 + a) % 1.
            o.location = (x + .014 * math.sin(f * 13), y_, H + .07 + (h - .13) * f)
    pose(0)
    if name:
        K.anim(name, (u0 + .5, u1 - .5, SY(H + h, d) + .5, SY(H + .05, d) + .5), 12, 7, pose)
        K.glow((u0 + u1) / 2, SY(H + h / 2, d), 40, '#8af0e0', .12)


def net_drape(K, u0, u1, y0, y1, c='#c8b48a', things=True):
    """old net in swags on the wall between the screen lines y0 and y1, with corks, green glass floats that catch the light, a starfish and a shoe somebody caught and weighed"""
    g, x0, x1, z0, z1, r = G('net noink'), X(u0), X(u1), Z(y1), Z(y0), R()
    W, H = x1 - x0, z1 - z0
    nails = max(2, round(W / 1.15))

    def p(a, b):
        s = abs(math.sin(a * math.pi * nails))
        return (x0 + W * a + .05 * math.sin(b * 5 + a * 9) * b, -.05 - .10 * b * (.4 + s), z1 - H * (.17 * s * (1 - b * .6) + b * (.76 + .07 * math.sin(a * 7.5))))
    n, m = max(6, int(W / .15)), max(4, int(H / .15))
    rope, th = flat(c, .95), flat(shade(c, -.08), .95)
    for k in range(-m, n + 1):
        for s in (0, 1):
            q = [p((k + (j if s else m - j)) / n, j / m) for j in range(m + 1) if 0 <= k + (j if s else m - j) <= n]
            if len(q) > 1:
                g.tube(q, .0085, th, 4, caps=False)
    for b in (0, 1):
        g.tube([p(k / 40, b) for k in range(41)], .018, rope, 6)
    g.build()
    g = G('net things')
    for k in range(nails + 1):
        a, _, z = p(k / nails, 0)
        g.tube([(a, 0, z), (a, -.08, z + .01)], .012, _ste(), 6)
    for k in range(int(W / .30)):                                      # corks on the lower rope
        a, y_, z = p((k + .5) / int(W / .30), 1)
        g.lathe([(.03, -.055), (.052, -.045), (.052, .045), (.03, .055)], a, y_, z, flat(('#c89058', '#b87a48', '#d8502e')[k % 3], .9), 10, 'x')
    if things:
        for a, b, q, co in ((.20, .52, .15, '#2f9a7a'), (.31, .80, .10, '#3a90a8'), (.80, .60, .13, '#4aa86a')):
            x, y_, z = p(a, b)
            g.ball(x, y_ - q * .8, z, q, _juice(co, .22, .06), 20)
            g.ball(x - q * .38, y_ - q * 1.52, z + q * .42, q * .16, emit('#f4fff8', 3, 1.7), 7)
            for s in (0, 1.05, 2.1):
                g.tube([(x + q * 1.03 * math.cos(s) * math.sin(t * .628), y_ - q * .8 - q * 1.03 * math.sin(s) * abs(math.sin(t * .628)), z + q * 1.03 * math.cos(t * .628)) for t in range(11)], .008, rope, 4)
        x, y_, z = p(.52, .42)                                         # starfish
        g.slab([(x + (.15 if k % 2 == 0 else .058) * math.sin(k * .628 + .25), z + (.15 if k % 2 == 0 else .058) * math.cos(k * .628 + .25)) for k in range(10)][::-1], y_ - .055, y_ - .02, flat('#e8703a', .8))
        for k in range(5):
            for q in (.035, .075, .108):
                g.ball(x + q * math.sin(k * 1.257 + .25), y_ - .056, z + q * math.cos(k * 1.257 + .25), .010, flat('#ffc890', .8), 5)
        x, y_, z = p(.66, .66)                                         # the shoe and its weight
        lea = flat('#5a3a28', .4, .5)
        g.slab([(x - .16, z - .08), (x + .14, z - .08), (x + .17, z - .02), (x + .10, z + .02), (x - .02, z + .05), (x - .05, z + .13), (x - .16, z + .13)], y_ - .12, y_ - .02, lea)
        g.box(x - .17, x + .16, y_ - .13, y_ - .01, z - .105, z - .08, flat('#e0c89a', .8))
        for k in range(3):
            g.tube([(x - .035 + k * .035, y_ - .125, z + .075 - k * .026), (x + .015 + k * .035, y_ - .125, z + .095 - k * .028)], .006, flat('#f4efe4'), 4)
        g.tube([(x - .10, y_ - .08, z + .12), (x - .08, y_ - .10, z + .26)], .006, rope, 4)
        _pic(_note('3 LB 2 OZ', '#f4efe4', INK, MARKER, 190, 60), x + .22, z - .19, .44, .14, y=y_ - .14, rot=.09)
    g.build()


def rod_rack(K, u0, u1, y0, y1, tags=('12.00', "GRANDPA'S.|NO.", '9.50', 'BENT|4.00', 'LUCKY|40.00', '15.00', 'LUCKIER|41.00'), c='#6a4a30'):
    """fishing rods of different lengths upright in a wall rack, reels, corks, line guides, price tags on strings. y0 = tip of the longest, y1 = butts; about 11 u a rod"""
    g, x0, x1, z0, z1, r = G('rod rack'), X(u0), X(u1), Z(y1), Z(y0), R()
    wd, n = wood(c, rough=.45), max(3, int((x1 - x0) / .38))
    H = z1 - z0
    for z, q in ((z0 + .06, .22), (z0 + H * .52, .12)):
        g.box(x0 - .08, x1 + .08, -q, 0, z, z + .07, wd)
        g.box(x0 - .08, x1 + .08, -q - .012, -q, z + .01, z + .06, wood(shade(c, .15), rough=.4))
    cols = ('#c8302e', '#d8a040', '#2f6a5a', '#28508a', '#8a5030', '#3a3444', '#e8d8a8')
    for k in range(n):
        x, L, co = x0 + (x1 - x0) * (k + .5) / n, H * (1 - .30 * ((k * 5 + 2) % 7) / 7), cols[k % 7]
        lean = r.uniform(-.05, .05)
        g.lathe([(.026, .02), (.030, .05), (.030, .34), (.020, .38)], x, -.13, z0 + .08, flat('#c89a68', .9), 9)
        g.lathe([(.022, .38), (.022, .52), (.026, .54), (.026, .84), (.016, .90)], x, -.13, z0 + .08, flat('#c89a68' if k % 2 else '#2a2430', .8), 9)
        g.tube([(x, -.13, z0 + .95), (x + lean * .5, -.12, z0 + L * .6), (x + lean, -.10, z0 + L)], [.014, .011, .006], flat(co, .3, .6), 7)
        for q in (.34, .50, .66, .82, .97):                            # guides
            a = x + lean * max(0, q - .2)
            g.ring(a, 0, z0 + L * q, .012, .020 + .02 * (1 - q), -.165, -.155, _chr(), 9)
            g.tube([(a, -.12, z0 + L * q), (a, -.16, z0 + L * q)], .005, _chr(), 4)
        zz = z0 + .55                                                  # reel
        for s in (-1, 1):
            g.lathe([(0, s * .048), (.066, s * .048), (.066, s * .038)], x, -.23, zz, flat(('#b8bec4', '#d8a848', '#3a3a44')[k % 3], .25, .7, .5), 16, 'x')
        g.lathe([(.046, -.038), (.046, .038)], x, -.23, zz, flat(('#e8e8d8', '#8ac0a0', '#e8c070')[k % 3], .6), 14, 'x')
        g.tube([(x + .05, -.23, zz), (x + .085, -.23, zz), (x + .085, -.25, zz + .055)], .008, _chr(), 5)
        g.ball(x + .10, -.25, zz + .058, .015, _dark(), 6)
        t = tags[k % len(tags)]
        a, zz = x + .06, z0 + H * (.40 if k % 2 else .28)
        g.tube([(x, -.14, zz + .24), (a, -.16, zz + .08)], .004, flat('#f0ead8'), 4)
        m = len(t.split('|'))
        _pic(_note(t, '#f4ecd0' if '.00' in t or '.50' in t else '#f2d34a', RED if '.' not in t or 'NO' in t else INK, MARKER, 130, 54 * m + 12), a, zz, .34, .34 * (54 * m + 12) / 130, y=-.19 - .012 * (k % 2), rot=r.uniform(-.12, .12))
    g.build()


def surprised_fish(K, u, y, words='41 POUNDS|HE WAS SURPRISED TOO', L=2.3, c='#4a8a72', belly='#f0dfb0', name='fisheye'):
    """big stuffed fish on a wooden shield with round eyes and an open mouth: it did not expect this. Now and then its eyes move (name=None: never). 72 u wide, 40 high with its plate"""
    g, x, z = G('stuffed fish'), X(u), Z(y)
    g.slab([(x + L * .56 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), z + L * .235 * math.copysign(abs(math.sin(a)) ** .85, math.sin(a))) for a in (k * math.pi / 20 for k in range(40))], -.06, 0, wood('#6a3f28', rough=.35))
    g.slab([(x + L * .53 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), z + L * .212 * math.copysign(abs(math.sin(a)) ** .85, math.sin(a))) for a in (k * math.pi / 20 for k in range(40))], -.072, -.06, wood('#8a5a38', rough=.35))
    m, f, y0 = _twotone(c, belly, z - .10 * L, z + .015 * L), flat('#d8803a', .4, .5), -.17
    o = len(g.v)
    g.lathe([(0, -.40 * L), (.040 * L, -.38 * L), (.060 * L, -.30 * L), (.120 * L, -.10 * L), (.150 * L, .08 * L), (.142 * L, .22 * L), (.105 * L, .34 * L), (.070 * L, .40 * L), (0, .405 * L)][::-1], 0, 0, 0, m, 22, 'x')
    for k in range(o, len(g.v)):
        v = g.v[k]
        g.v[k] = (x - v[0], y0 + v[1] * .62, z + v[2] * (1.02 if v[2] < 0 else .92))
    for pts in ([(-.34, .02), (-.52, .17), (-.48, .02), (-.53, -.15), (-.34, -.02)], [(.14, .125), (.10, .21), (.03, .15), (-.01, .215), (-.08, .13), (-.12, .18), (-.17, .085), (-.10, .09)], [(-.05, -.12), (-.13, -.20), (-.15, -.10)]):
        q = [(x + a * L, z + b * L) for a, b in pts]
        g.slab(q if sum((q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1]) for i in range(len(q))) < 0 else q[::-1], y0 - .012, y0 + .012, f)
    yf = y0 - .092 * L
    g.slab([(x + (.13 + a) * L, z + b * L) for a, b in ((0, -.02), (-.02, -.09), (-.13, -.12), (-.10, -.04))][::-1], yf - .02, yf, f)          # near fin
    for a, b in ((-.18, .04), (-.10, .07), (-.03, .05), (.04, .085), (-.22, .01), (-.07, .015), (.02, .02)):
        g.lathe([(0, -.004), (.014 * L, -.003), (.016 * L, .02)], x + a * L, y0 - .062 * L - .02 * L * (a + .3), z + b * L, flat(shade(c, -.35), .4), 10, 'y')
    g.tube([(x + (.155 + .03 * math.cos(t)) * L, y0 - .088 * L, z + .10 * L * math.sin(t)) for t in (k * .24 - 1.2 for k in range(11))], .008 * L, flat(shade(c, -.25), .4), 6)    # gill
    mx, my, mz = x + .375 * L, y0 - .050 * L, z - .025 * L             # mouth: a perfect O
    g.lathe([(.030 * L, .02 * L), (.052 * L, .010 * L), (.062 * L, -.012 * L), (.048 * L, -.028 * L), (.036 * L, -.016 * L)], mx, my, mz, flat('#e8a088', .35, .5), 22, 'y')
    g.lathe([(0, -.004 * L), (.040 * L, -.004 * L)], mx, my - .012 * L, mz, flat('#4a1a22', .6), 20, 'y')
    eyes, pup = ((.245, -.088, .070, .046), (.335, -.066, .088, .038)), []
    for a, b, e, q in eyes:
        g.ball(x + a * L, y0 + b * L, z + e * L, q * L, flat('#fdfaf0', .15, .6), 18)
        s = -1 if a < .3 else 1
        g.tube([(x + (a - .045 + .03 * k) * L, y0 + (b - .03) * L, z + (e + q + .016 + .012 * math.sin(k * 1.05)) * L) for k in range(4)], .0065 * L, _dark(), 5)
        p = G('pupil')
        p.ball(0, 0, 0, q * L * .42, _dark(), 10)
        p.ball(-.006 * L, -q * L * .36, .008 * L, q * L * .13, emit('#ffffff', 2, 1.4), 6)
        pup.append((p.build([(0, 0, 0)])[0], x + a * L, y0 + b * L - q * L * .72, z + e * L, q * L))
    g.tube([(mx + .02 * L, my - .02 * L, mz - .03 * L), (mx + .05 * L, my - .03 * L, mz - .12 * L), (mx + .02 * L, my - .03 * L, mz - .16 * L)], .005, flat('#d8d8e0'), 4)      # the line is still in it
    g.build()

    def pose(i):
        a, b = ((.0, .0), (-.30, .0), (-.42, -.12), (-.42, -.12), (0., -.30), (.34, -.10), (.34, .0), (0., .0))[i]
        for o, px, py, pz, q in pup:
            o.location = (px + a * q, py + .10 * q * abs(a), pz + b * q)
    pose(0)
    if name:
        K.anim(name, (U(x + .19 * L), U(x + .385 * L), SY(z + .135 * L, y0) - 1, SY(z + .015 * L, y0) + 1), 8, 4, pose, wait=[5, 14])
    if words:
        t = words.split('|')
        _pic(_note(words, '#e0b04c', '#3a2418', BEBAS, 300, 40 * len(t) + 12), x - .04 * L, z - .235 * L - .17, 1.45, 1.45 * (40 * len(t) + 12) / 300, y=-.085, rough=.35)


def outboard(K, u, y=224, words='RUNS.|SOMETIMES.', c='#c8302e', brand='GULL 9', name='oildrip'):
    """outboard engine clamped to a trestle: two-coloured cowl, tiller, shaft, propeller, drip pan underneath with a drop of oil that falls now and then, a tag. 42 u wide, 43 high; y = its feet"""
    g, x, wd, al = G('outboard'), X(u), wood('#a8885a', .5, .6, .7), ss('#8a949c', .35)
    d = D(y) + .34
    for s in (-1, 1):
        for e in (-.30, .30):
            g.tube([(x + s * .40, d + e, .02), (x + s * .34, d + e * .25, .90)], .035, wd, 6)
        g.box(x + s * .385 - .02, x + s * .385 + .02, d - .24, d + .24, .30, .36, wd)
    g.box(x - .50, x + .50, d - .07, d + .07, .88, .98, wd)
    yf = d - .11
    p0 = [(-.17, 1.03), (.25, 1.03), (.31, 1.12), (.33, 1.26), (.29, 1.42), (.18, 1.50), (-.06, 1.52), (-.20, 1.44), (-.24, 1.28), (-.22, 1.12)]
    g.slab([(x + a, b) for a, b in p0], yf - .15, yf + .15, paint(c, .25, .3, .3, under='#d8d0c0', coat=.4))          # cowl
    g.slab([(x + (a - .04) * .93 + .04, (b - 1.27) * .90 + 1.27) for a, b in p0], yf - .172, yf - .15, paint(c, .25, .25, .3, under='#d8d0c0', coat=.4))
    g.slab([(x - .175, 1.09), (x + .265, 1.09), (x + .295, 1.25), (x - .215, 1.25)], yf - .180, yf - .172, flat('#f4ecd8', .3, .5))
    _word(brand, x + .035, 1.17, .125, '#28406a', yf - .181, BEBAS, w=.38)
    for k in range(4):
        g.box(x + .06 + k * .045, x + .08 + k * .045, yf - .182, yf - .172, 1.30, 1.40, _dark())
    g.lathe([(.05, 0), (.05, .03), (.03, .05), (0, .05)], x - .06, yf, 1.52, _dark(), 12)
    g.box(x - .14, x + .22, yf - .12, yf + .12, .93, 1.03, al)
    g.tube([(x - .16, yf, .99), (x - .34, yf - .02, 1.03), (x - .62, yf - .03, 1.10)], [.026, .022, .022], al, 8)                 # tiller
    g.tube([(x - .60, yf - .03, 1.095), (x - .74, yf - .035, 1.13)], .034, rubber(), 9)
    g.slab([(x - .08, .30), (x + .11, .30), (x + .13, .93), (x - .07, .93)], yf - .055, yf + .055, al)                       # shaft
    g.box(x - .22, x + .20, yf - .12, yf + .12, .42, .445, al)
    g.lathe([(0, -.26), (.045, -.22), (.062, -.08), (.062, .06), (.05, .15), (.03, .17), (0, .17)], x + .02, yf, .25, al, 16, 'x')
    g.slab([(x - .06, .20), (x + .02, .07), (x + .09, .07), (x + .10, .20)], yf - .012, yf + .012, al)
    for k in range(3):                                                 # propeller
        a, q = k * 2.094 + .5, x + .215
        g.poly([(q - .012, yf + .03 * math.cos(a), .25 + .03 * math.sin(a)), (q - .05, yf + .10 * math.cos(a - .35), .25 + .15 * math.sin(a - .35)), (q, yf + .15 * math.cos(a), .25 + .19 * math.sin(a)), (q + .05, yf + .10 * math.cos(a + .45), .25 + .15 * math.sin(a + .45))], _bra())
    g.lathe([(.032, -.04), (.036, 0), (.020, .05), (0, .055)], x + .215, yf, .25, _bra(), 12, 'x')
    g.lathe([(.18, 0), (.22, .06), (.225, .065), (.20, .055), (.17, .015), (0, .015)], x, yf, .004, _ste(), 24)
    g.lathe([(0, .03), (.185, .03)][::-1], x, yf, .004, flat('#1a1420', .05, .9), 20)
    g.tube([(x + .46, d - .08, .94), (x + .47, d - .10, .80)], .005, flat('#f0ead8'), 4)
    g.build()
    if words:
        t = words.split('|')
        _pic(_note(words, '#f2d34a', INK, MARKER, 210, 56 * len(t) + 14), x + .48, .69, .50, .50 * (56 * len(t) + 14) / 210, y=d - .33, rot=.06)
    if name:
        q = G('oil noink')
        q.ball(0, 0, 0, .013, _dark(), 6, rz=.020)
        o = q.build([(x + .02, yf - .01, .20)])[0]

        def pose(i):
            o.location.z = (.180, .175, .14, .09, .05, .180)[i]
            o.hide_render = i in (4, 5)
        pose(0)
        K.anim(name, (U(x + .02) - 1.5, U(x + .02) + 1.5, SY(.21, yf), SY(.02, yf)), 6, 9, pose, wait=[2, 6])


def chowder_corner(K, u, y=224, words=('CHOWDER', 'BOWL > .90', "CRACKERS > FREE", "WHICH FISH > DON'T ASK"), pipe=-20, power=34, name='chowder'):
    """the stove with a big pot of chowder on it (lid rattles, steam, fire behind mica), beside the pipe a shelf of odd bowls and mugs, above it the price board. 60 u wide; u = the stove"""
    stove(K, u, y, 'chowder', pipe, socks=False, power=power, name=name)
    g, x, r = G('bowl shelf'), X(u) + 1.05, R()
    z = 1.62
    wd = wood('#8a7450', .5, .5, .6)
    g.box(x - .50, x + .50, -.26, 0, z - .035, z, wd)
    for a in (x - .42, x + .39):
        g.prism([(-.22, z - .035), (0, z - .19), (0, z - .035)], a, a + .03, iron())
    for k, (a, n, c) in enumerate(((-.36, 4, '#f0e8d8'), (-.10, 3, '#5a90a8'), (.14, 5, '#d8a05a'))):
        for j in range(n):
            g.lathe([(.045, 0), (.085, .035), (.100, .070), (.092, .070), (.05, .02), (0, .02)], x + a + r.uniform(-.008, .008), -.13, z + j * .038, flat((c, '#f0e8d8')[j == 1], .25, .5), 18)
    _cup(g, x + .33, -.13, z, '#c8302e', .045, .10)
    for k in range(3):                                                 # ladle, spoon and a pot holder on hooks
        a = x - .30 + k * .22
        g.tube([(a, -.24, z - .035), (a, -.25, z - .30)], .008, _ste(), 5)
        g.lathe([(0, 0), (.040, .012), (.048, .035)], a, -.25, z - .335, _ste() if k != 1 else wood('#c89a60'), 12)
    g.rbox(x + .36, -.05, z - .30, .17, .02, .17, 0, cloth('#c8302e', '#f4ecd8', .04))
    g.build()
    chart(K, U(x), SY(z + .82), words, 1.35, .84, '#26302e', '#f4ecd8', '#f2c84a', '#8a7450', MARKER)


@_art
def _tide_art(w=300, h=380):
    """printed tide table with a curve; somebody has corrected it by hand"""
    im = Image.new('RGBA', (w, h), '#efe6cc')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 58), fill='#28506a')
    _at(d, 'TIDE TABLE', BEBAS, 50, w / 2, 30, '#f4ecd4', w * .86)
    p = [(16 + k * (w - 32) / 60, 136 - 34 * math.sin(k / 60 * 12.6 - 1.2) * (1 + .5 * (k > 34))) for k in range(61)]
    d.polygon([(16, 188)] + p + [(w - 16, 188)], fill='#8ab4bc')
    d.line(p, fill='#28506a', width=5, joint='curve')
    for k in range(7):
        d.line((16 + k * (w - 32) / 6, 184, 16 + k * (w - 32) / 6, 192), fill=INK, width=3)
    for k, (a, b, c) in enumerate((('HIGH', '2:14', '6 FT'), ('LOW', '8:31', '1 FT'), ('HIGH', '2:49', '7 FT'), ('LOW', '9:05', '1 FT'))):
        y = 216 + k * 40
        for t, x in ((a, 46), (b, 118), (c, 182)):
            _at(d, t, BEBAS, 36, x, y, INK, 90)
        d.line((14, y + 20, w - 14, y + 20), fill='#b8a888', width=2)
    d.line((152, 303, 212, 289), fill=RED, width=6)                    # 7 FT? no
    _at(d, '11!', MARKER, 74, 252, 292, RED, 84)
    d.ellipse((198, 78, 286, 142), outline=RED, width=6)
    d.rectangle((2, 2, w - 3, h - 3), outline='#8a7a5a', width=3)
    return im


def tide_table(K, u, y, w=1.05, words='STAY HOME. - G.'):
    """tide table on a clip board: the next high tide is ringed in red and corrected by hand from 7 to 11 feet, a slip under it says STAY HOME. 32 u wide, 44 high"""
    g, x, z, h = G('tide table'), X(u), Z(y), w * 380 / 300
    g.box(x - w / 2 - .05, x + w / 2 + .05, -.03, 0, z - h / 2 - .05, z + h / 2 + .07, wood('#8a6a44', rough=.5))
    g.box(x - .14, x + .14, -.07, -.03, z + h / 2 - .02, z + h / 2 + .06, _ste())
    g.build()
    _pic(_tide_art(), x, z, w, h, y=-.040, rough=.8)
    if words:
        _pic(_note(words, '#f2e08a', RED, MARKER, 260, 60), x + .06, z - h / 2 - .10, .94, .22, y=-.055, rot=-.05)


def barometer(K, u, y, at=-104, note_='YES, WE KNOW.', c='#6a3a24', name='barometer'):
    """ship's barometer in carved wood, thermometer in its neck, brass dial VERY DRY - FAIR - CHANGE - RAIN - STORM; the needle is hard against STORM and trembles. at = its angle in degrees
    (-104 storm, -52 rain, 0 change, 52 fair, 104 very dry). y = the dial's middle; 24 u wide, 57 high (37 of them above y)"""
    g, x, z = G('barometer'), X(u), Z(y)
    wd, R0 = wood(c, rough=.3), .40
    p = [(x + R0 * math.cos(a), z + R0 * math.sin(a)) for a in (math.radians(k) for k in range(-246, 67, 13))]
    g.slab(p + [(x + .13, z + .62), (x + .13, z + 1.06), (x + .20, z + 1.14), (x + .10, z + 1.24), (x, z + 1.34), (x - .10, z + 1.24), (x - .20, z + 1.14), (x - .13, z + 1.06), (x - .13, z + .62)], -.07, 0, wd)
    g.ball(x, -.045, z + 1.38, .038, _bra(), 10)
    g.lathe([(0, -.075), (.08, -.075), (.05, -.12), (0, -.13)], x, 0, z - R0 - .03, wd, 14, 'y')
    g.box(x - .075, x + .075, -.078, -.07, z + .56, z + 1.10, flat('#f8f0dc', .5))
    for k in range(9):
        g.box(x + .015, x + (.055 if k % 2 == 0 else .040), -.082, -.078, z + .64 + k * .048, z + .646 + k * .048, _dark())
    g.tube([(x - .012, -.088, z + .60), (x - .012, -.088, z + .78)], .009, flat('#d8203a', .2, .7), 6)
    g.ball(x - .012, -.088, z + .60, .020, flat('#d8203a', .2, .7), 9)
    g.lathe([(.345, -.07), (.345, -.105), (.315, -.120), (.300, -.095)], x, 0, z, _bra(), 40, 'y')
    lab = ((-104, 'STORM', 44, RED), (-50, 'RAIN', 40, INK), (0, 'CHANGE', 40, INK), (50, 'FAIR', 40, INK), (104, 'DRY', 40, INK))
    _pic(_dial_art(lab, (('GALE & SONS', 24, .52, INK, BEBAS),), zones=((-134, -78, '#e8a090'),)), x, z, .62, .62, y=-.100, rough=.35, glow=.35)
    _needle(K, x, -.112, z, .24, at, name, w=.016, wob=(0, -4, 3, -6, 2, -3), wait=(0, 3))
    g.build()
    if note_:
        _pic(_note(note_, '#f4efe4', INK, MARKER, 230, 60), x + .05, z - R0 - .20, .84, .22, y=-.03, rot=.04)


@_art
def _lure_art(w, h, seed=1, words="GUARANTEED*", small='*NOT GUARANTEED'):
    """pegboard with lures on hooks: spoons, painted plugs, flies"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#d8bc88')
    d = ImageDraw.Draw(im)
    for a in range(8, w, 16):
        for b in range(8, h, 16):
            d.ellipse((a - 2, b - 2, a + 2, b + 2), fill='#a8875a')
    d.rectangle((0, 0, w, 40), fill='#2f5a5a')
    _at(d, words, ALFA, 30, w * .5, 20, '#f4ecd4', w * .9)
    cols, n, m = ('#e8402c', '#f0b030', '#3aa06a', '#3a80c8', '#f4efe4', '#e87ab0', '#8a5ab0'), max(3, w // 62), max(2, (h - 66) // 44)
    for j in range(m):
        for i in range(n):
            x, y, c, c2 = w * (i + .5) / n + r.randint(-5, 5), 62 + (h - 86) * j / m + 12, r.choice(cols), r.choice(cols)
            k = (i * 3 + j * 5 + seed) % 4
            d.line((x, y - 16, x, y - 6), fill='#5a5a64', width=2)
            if k == 0:                                                 # spoon
                d.ellipse((x - 8, y - 6, x + 8, y + 18), fill='#d8dce4' if i % 2 else '#e8b850', outline=INK, width=2)
                d.line((x - 3, y, x - 3, y + 10), fill='#ffffff', width=2)
            elif k in (1, 3):                                          # plug: a small painted fish
                d.ellipse((x - 20, y - 5, x + 18, y + 11), fill=c, outline=INK, width=2)
                d.polygon([(x - 18, y + 3), (x - 28, y - 5), (x - 28, y + 11)], fill=c2, outline=INK)
                d.pieslice((x - 20, y - 5, x + 18, y + 11), 0, 180, fill='#f8f0dc', outline=INK)
                d.ellipse((x + 6, y - 2, x + 13, y + 5), fill='#ffffff', outline=INK, width=1)
                for q in (-9, -1):
                    d.line((x + q, y - 4, x + q - 3, y + 4), fill=c2, width=3)
            else:                                                      # fly
                for q in range(9):
                    a = q * .7
                    d.line((x, y + 4, x + 13 * math.cos(a), y + 4 + 12 * math.sin(a)), fill=(c, c2)[q % 2], width=3)
                d.ellipse((x - 4, y, x + 4, y + 8), fill=INK)
            for q in ((-6, 6) if k in (1, 3) else (0,)):               # hooks
                e = y + (10 if k in (1, 3) else 17)
                d.arc((x + q - 6, e, x + q + 4, e + 10), 0, 180, fill='#3a3a44', width=2)
                d.line((x + q + 4, e + 5, x + q + 4, e - 1), fill='#3a3a44', width=2)
    _at(d, small, BEBAS, 17, w * .5, h - 11, '#6a4a30', w * .9)
    return im


def lure_board(K, u0, u1, y0, y1, words='GUARANTEED*', small='*NOT GUARANTEED', frame='#6a4a30'):
    """framed pegboard of lures, no two alike, painted plugs, spoons and flies; a string of red and white floats hangs under it"""
    g, x0, x1, z0, z1 = G('lure board'), X(u0), X(u1), Z(y1), Z(y0)
    w, h, wd = x1 - x0, z1 - z0, wood(frame, rough=.5)
    g.box(x0 - .05, x1 + .05, -.05, 0, z0 - .05, z0, wd)
    g.box(x0 - .05, x1 + .05, -.05, 0, z1, z1 + .05, wd)
    for a in (x0 - .05, x1):
        g.box(a, a + .05, -.05, 0, z0, z1, wd)
    n = max(3, int(w / .19))
    q = [(x0 + w * k / n, -.07, z0 - .06 - .16 * math.sin(k / n * math.pi)) for k in range(n + 1)]
    g.tube(q, .006, flat('#efe6d0'), 4)
    for k in range(1, n):
        s = .038 + .012 * (k % 3)
        a, b, c = q[k]
        g.lathe([(0, 0), (s * .8, s * .35), (s, s)], a, b, c - s * 2.05, flat('#f8f4ea', .3), 14)
        g.lathe([(s, s), (s * .8, s * 1.65), (.008, s * 2)], a, b, c - s * 2.05, flat(('#d8302c', '#e8702a', '#28809a')[k % 5 % 3], .3), 14)
    g.build()
    _pic(_lure_art(int(w * 150), int(h * 150), int(u0), words, small), (x0 + x1) / 2, (z0 + z1) / 2, w, h, y=-.028, rough=.7)


def tackle_jars(K, u0, u1, z=.92, y=None, jars=(('HOOKS', 'hooks', "POUR. DON'T|REACH IN."), ('FLOATS', 'floats'), ('SINKERS', 'lead'), ('LICORICE', 'candy', 'NOT|BAIT')), h=.48):
    """jars of small things on a counter or shelf z metres high: a jar of hooks with a warning, floats, lead sinkers, licorice. jars = (WORD, hooks | floats | lead | candy, slip hanging from the shelf edge below it or nothing). 14 to 18 u a jar"""
    g, x0, w, r = G('tackle jars'), X(u0), X(u1) - X(u0), R()
    n, d = len(jars), -.20 if y is None else D(y) + .20
    for k, (t, kind, *slip) in enumerate(jars):
        x, H = x0 + w * (k + .5) / n, h * (1, .86, .78, .94)[k % 4]
        q = min(h * .42, w / n * .42)
        for i in range(dict(hooks=26, floats=16, lead=26, candy=18)[kind]):
            a, e, zz = r.uniform(0, 6.28), q * .74 * math.sqrt(r.random()), z + .03 + H * .60 * i / 26
            if kind == 'hooks':
                p, v, s = r.uniform(0, 6.28), r.uniform(-.9, .9), .036
                pts = [(0, .055), (0, 0), (.008, -.020), (.024, -.024), (.036, -.010), (.036, .008)]
                pts = [(b * math.cos(v) - c * math.sin(v), b * math.sin(v) + c * math.cos(v)) for b, c in pts]
                g.tube([(x + e * math.cos(a) + b * math.cos(p), d + e * math.sin(a) + b * math.sin(p), zz + .03 + c) for b, c in pts], .0055, _juice('#dfe6ec' if i % 4 else '#f0c060', .30, .2), 4)
            elif kind == 'floats':
                s, zz = .044, z + .043 + H * .60 * i / 16
                g.ball(x + e * math.cos(a), d + e * math.sin(a), zz, s, _juice('#f8f4ea', .25, .3), 9)
                g.lathe([(s * 1.02, 0), (s * .75, s * .72), (0, s * 1.05)], x + e * math.cos(a), d + e * math.sin(a), zz, _juice(('#e8302c', '#f0802a', '#2a9ab0')[i % 3], .30, .3), 10)
            elif kind == 'lead':
                g.ball(x + e * math.cos(a), d + e * math.sin(a), zz, .030, _juice('#98a2b0', .22, .3), 7, rz=.040)
            else:
                g.tube([(x + e * math.cos(a) - .05, d + e * math.sin(a) * .7, zz), (x + e * math.cos(a), d + e * math.sin(a) * .7 - .01, zz + .02), (x + e * math.cos(a) + .05, d + e * math.sin(a) * .7, zz + .01)], .014, _juice(('#5a2a3a', '#d83040')[i % 3 == 0], .25, .2), 6)
        g.lathe([(q * .94, 0), (q, .02), (q, H * .74), (q * .72, H * .87), (q * .72, H * .93)], x, d, z, glass('#e4f4f0', .16, .03, .0), 24)
        g.lathe([(q * .80, H * .90), (q * .80, H), (0, H)], x, d, z, (_ste(), flat(RED, .4), wood('#a8784a'), _bra())[k % 4], 20)
        _pic(_note(t, '#f4efe4' if kind != 'hooks' else '#f2d34a', RED if kind == 'hooks' else INK, BEBAS, 170, 62), x, z + H * .30, q * 1.96, q * 1.96 * 62 / 170, y=d - q - .010, rot=r.uniform(-.04, .04))
        if slip and slip[0]:
            m = len(slip[0].split('|'))
            _pic(_note(slip[0], '#f4efe4', RED, MARKER, 170, 40 * m + 10), x, z - .13, min(.60, w / n * 1.1), min(.60, w / n * 1.1) * (40 * m + 10) / 170, y=d - .215, rot=r.uniform(-.05, .05))
    g.build()


def oilskins(K, u, y=224, c='#e8b420', words='', drip=True):
    """yellow oilskin coat and sou'wester on a peg, rubber boots under them in a puddle, one has fallen over; it still drips. 34 u wide, 90 high; y = the boots"""
    g, x = G('oilskins'), X(u)
    g.box(x - .55, x + .55, -.05, 0, 2.18, 2.30, wood('#7a5a3c', rough=.5))
    for a in (-.38, 0, .38):
        g.tube([(x + a, -.05, 2.25), (x + a, -.14, 2.21), (x + a, -.16, 2.28)], .016, _bra(), 7)
    _pic(_coat_art(words, c), x + .02, 1.62, .98, 1.40, y=-.17, rough=.25)
    m, d = flat(c, .22, .7), -.20
    g.lathe([(.27, -.06), (.24, -.01), (.155, .03), (.15, .11), (.10, .18), (0, .20)], x - .36, d, 2.22, m, 22)
    g.lathe([(.158, .03), (.158, .055)], x - .36, d, 2.22, flat(shade(c, -.35), .4), 22)
    e, b = D(y) + .20, flat('#2f6a4c', .25, .6)
    for s, a in ((0, -.13), (1, .16)):
        if s == 0:
            g.lathe([(.075, .05), (.070, .12), (.085, .40), (.092, .42), (.078, .42), (.06, .20), (0, .20)], x + a, e, 0, b, 16)
            g.ball(x + a + .04, e - .05, .055, .10, b, 12, rz=.055, ry=.085)
            g.box(x + a - .08, x + a + .13, e - .13, e + .05, 0, .022, flat('#e8dcc0', .6))
        else:
            g.lathe([(.075, .05), (.070, .12), (.085, .40), (.092, .42), (.078, .42), (.06, .20), (0, .20)], x + a, e, .09, b, 16, 'x')
            g.ball(x + a - .02, e - .02, .11, .062, b, 12, rz=.10, ry=.08)
    g.build()
    if drip:
        K.add_ambient('drip', u + 8, SY(1.0, -.2), rate=.35)
        K.puddle(u - 18, y - 3, 40, 8, .20)


@_art
def _worm_art(w=260, h=170):
    """a worm with a smile who does not know"""
    im = Image.new('RGBA', (w, h), '#f4ead0')
    d = ImageDraw.Draw(im)
    _at(d, 'WORMS', BUNGEE, 52, w / 2, 32, '#c8302e', w * .86)
    p = [(34 + k * 4.4, 116 - 20 * math.sin(k * .30) - k * .35) for k in range(37)]
    for q, c in ((30, INK), (24, '#e88a8a')):
        for a, b in p:
            d.ellipse((a - q / 2, b - q / 2, a + q / 2, b + q / 2), fill=c)
    for k in range(4, 34, 5):
        a, b = p[k]
        d.line((a - 2, b - 11, a + 2, b + 11), fill='#c86a70', width=3)
    a, b = p[-1]
    for s in (-5, 6):
        d.ellipse((a + s - 5, b - 9, a + s + 5, b + 2), fill='#ffffff', outline=INK, width=1)
        d.ellipse((a + s - 1, b - 6, a + s + 4, b - 1), fill=INK)
    d.arc((a - 8, b - 3, a + 9, b + 10), 10, 170, fill=INK, width=3)
    _at(d, 'FRESH. CHEERFUL.', BEBAS, 26, w / 2, 152, INK, w * .8)
    return im


def worm_fridge(K, u, y=None, words='NOT LUNCH', c='#8fc4b8', name='fridge'):
    """old round-shouldered refrigerator full of worms: a cheerful sign, NOT LUNCH in magnet letters, a rusty handle, tackle box and thermos on top; its motor shakes it now and then. 25 u wide"""
    x, dp, h, r = X(u), .62, 1.52, R()
    d = _front(y, dp)
    with grab() as o:
        g = G('worm fridge')
        m = paint(c, .22, .5, .55, under='#9a4a28', coat=.4)
        def p(w, z0, z1, q):
            return [(x - w, z0), (x + w, z0), (x + w, z1 - q)] + [(x + w - q + q * math.cos(a), z1 - q + q * math.sin(a)) for a in (k * math.pi / 10 for k in range(1, 6))] + [(x - w + q - q * math.sin(a), z1 - q + q * math.cos(a)) for a in (k * math.pi / 10 for k in range(5))] + [(x - w, z1 - q)]
        g.slab(p(.43, .08, h, .16), d + .06, d + dp, m)
        g.slab(p(.41, .30, h - .02, .15), d, d + .055, m)
        g.box(x - .39, x + .39, d + .02, d + .10, .10, .26, _dark())
        for k in range(5):
            g.box(x - .37, x + .37, d + .008, d + .02, .115 + k * .03, .130 + k * .03, ss('#a8acb0'))
        g.tube([(x + .30, d - .01, .98), (x + .30, d - .07, .96), (x + .30, d - .07, .72), (x + .30, d - .01, .70)], .020, metal('#a87a5a', .5, .9), 8)
        for a in (x - .36, x + .30):
            g.box(a, a + .06, d + .08, d + .5, 0, .08, _dark())
        g.box(x - .30, x + .06, d + .14, d + .38, h, h + .15, paint('#c8502e', .4, .5, .5))      # tackle box, flask
        g.tube([(x - .20, d + .26, h + .15), (x - .20, d + .26, h + .20), (x - .04, d + .26, h + .20), (x - .04, d + .26, h + .15)], .010, _ste(), 5)
        _tin(g, x + .22, d + .26, h, .055, .24, '#28508a', None)
        g.lathe([(.05, 0), (.045, .06), (0, .06)], x + .22, d + .26, h + .24, flat('#efe8da', .4), 14)
        g.build()
        _pic(_worm_art(), x - .04, 1.17, .60, .39, y=d - .012, rot=-.03)
        cols, W = ('#d8302c', '#e8b030', '#3a80c8', '#3a9a5a'), .058
        for k, t in enumerate(words):
            if t != ' ':
                _word(t, x + (k - len(words) / 2 + .5) * W * 1.28 - .03, .56 + r.uniform(-.014, .014), .092, cols[k % 4], d - .008, BUNGEE, rot=r.uniform(-.16, .16))

    def pose(i):
        for q, a in zip(o, at):
            q.location.x = a + (0, .012, -.010, .012, -.006)[i]
    at = [q.location.x for q in o]
    pose(0)
    if name:
        K.anim(name, (u - 13.5, u + 13.5, SY(h + .32, d), SY(.02, d)), 5, 14, pose, wait=[6, 14], runs=3)


@_art
def _storm_art(i, n=6, w=420, h=280):
    """harbour in a storm: racing sea, breakwater, lighthouse with a turning beam, the red lamp of the flood gate, rain"""
    r = random.Random(7)
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for k in range(h):
        d.line((0, k, w, k), fill=core.hexmix('#26344a', '#6a8a94', min(1., k / (h * .60))))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    c = ImageDraw.Draw(ov)
    for k in range(15):
        x, y, q = r.uniform(-.1, 1.05) * w, r.uniform(-.05, .34) * h, r.uniform(.10, .24) * w
        c.ellipse((x - q, y - q * .30, x + q, y + q * .30), fill=r.choice(((26, 34, 52, 150), (70, 92, 108, 110), (40, 52, 72, 150))))
    ov = ov.filter(ImageFilter.GaussianBlur(9))
    c = ImageDraw.Draw(ov)
    lx, ly, t = w * .74, h * .30, 2 * math.pi * i / n
    q = math.cos(t)
    c.polygon([(lx, ly), (lx + w * .9 * q, ly - h * (.05 + .20 * abs(q))), (lx + w * .9 * q, ly + h * (.04 + .14 * abs(q)))], fill=(255, 240, 180, int(90 + 60 * abs(math.sin(t)))))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(3)))
    d.polygon([(w * .52, h * .60), (w * .58, h * .545), (w * 1.0, h * .535), (w, h * .62)], fill='#2c3440')      # breakwater, lighthouse
    d.polygon([(lx - 9, h * .545), (lx - 6, ly + 8), (lx + 6, ly + 8), (lx + 9, h * .545)], fill='#d8d8d0')
    for k in (.40, .48):
        d.rectangle((lx - 8, h * k, lx + 8, h * k + 9), fill='#b83a34')
    d.rectangle((lx - 6, ly - 5, lx + 6, ly + 7), fill='#fff4c0')
    d.pieslice((lx - 9, ly - 15, lx + 9, ly + 3), 180, 360, fill='#2c3440')
    d.rectangle((w * .06, h * .30, w * .085, h * .62), fill='#262c38')  # flood gate
    d.rectangle((w * .24, h * .30, w * .265, h * .62), fill='#262c38')
    d.rectangle((w * .05, h * .30, w * .275, h * .35), fill='#262c38')
    d.rectangle((w * .085, h * .44, w * .24, h * .62), fill='#3a4854')
    d.ellipse((w * .155 - 6, h * .27 - 6, w * .155 + 6, h * .27 + 6), fill='#ff5a3a')
    for j, (y, a, col, L) in enumerate(((.61, 5, '#3a5a68', 52), (.70, 9, '#2f4c5c', 78), (.82, 14, '#243c4c', 118))):
        s = 1 if j % 2 else -1
        def f(x):
            v = 2 * math.pi * x / L * (1 if j < 2 else .9) + s * t + j * 2
            return h * y - a * 1.9 * (1 - abs(math.sin(v / 2))) ** 1.25
        p = [(x, f(x)) for x in range(-4, w + 8, 4)]
        d.polygon([(-4, h)] + p + [(w + 4, h)], fill=col)
        for k, (x, yy) in enumerate(p):                                # foam: a torn cap that runs down the lee side
            q = (h * y - yy) / (a * 1.9)
            if q > .55:
                d.ellipse((x - 4, yy - 1.2 * q, x + 4, yy + 2.6 * q), fill='#d8e8e8')
            elif q > .20 and (k + j) % 3 == 0:
                d.line((x - 3, yy + 3, x + 4, yy + 4 + a * .18), fill='#9ab8bc', width=1)
        if j == 1:                                                     # a small boat that should not be out
            x, b = w * .40, f(w * .40) + 3
            e = .16 * math.sin(t + 1)
            for pts, k in (([(-34, -4), (36, -8), (26, 14), (-26, 14)], '#a83a30'), ([(-14, -22), (8, -22), (10, -6), (-16, -6)], '#e0d8c0'), ([(-9, -18), (0, -18), (0, -10), (-9, -10)], '#ffd070'), ([(14, -44), (17, -44), (17, -8), (14, -8)], '#3a3030')):
                d.polygon([(x + q * math.cos(e) - v * math.sin(e), b + q * math.sin(e) + v * math.cos(e)) for q, v in pts], fill=k)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    c, r = ImageDraw.Draw(ov), random.Random(100 + i)
    for k in range(130):
        x, y, q = r.uniform(-20, w + 40), r.uniform(-20, h), r.uniform(14, 34)
        c.line((x, y, x - q * .42, y + q), fill=(214, 232, 238, r.randint(50, 130)), width=2)
    r = random.Random(3)
    for k in range(26):                                                # drops running down the pane
        x, y, q = r.uniform(0, w), (r.uniform(0, h) + i * h / n * r.choice((0, 1))) % h, r.uniform(8, 40)
        if k % 3 == 0:
            c.line((x, y - q, x, y), fill=(220, 238, 242, 60), width=2)
        else:
            c.ellipse((x - q * .07, y - q * .07, x + q * .07, y + q * .09), fill=(226, 240, 244, 110))
    im.alpha_composite(ov)
    return im


def storm_window(K, u0, u1, y0, y1, c='#c8c4b0', blind=True, sill=('mug', 'bell', 'jar'), power=36, name='storm'):
    """window on the harbour in a storm; it moves: rain, racing waves, a small boat that rolls, the turning beam of the lighthouse, the red lamp of the flood gate. A blind with a broken slat hangs
    crooked over it, small things stand on the sill, water drips from it. Hangs on the wall, no opening needed. Best near 100 x 66 u"""
    g, x0, x1, z0, z1, m = G('storm window'), X(u0), X(u1), Z(y1), Z(y0), paint(c, .45, .5, .6, under='#7a6a54')
    w, h, xm = x1 - x0, z1 - z0, (x0 + x1) / 2
    for a, b, e, f in ((x0 - .10, x1 + .10, z1, z1 + .12), (x0 - .10, x0, z0, z1), (x1, x1 + .10, z0, z1)):
        g.box(a, b, -.10, 0, e, f, m)
    g.box(x0 - .16, x1 + .16, -.30, 0, z0 - .08, z0, m)
    g.box(x0 - .10, x1 + .10, -.08, 0, z0 - .20, z0 - .08, m)
    for k in (1, 2):
        g.box(x0 + w * k / 3 - .035, x0 + w * k / 3 + .035, -.08, -.03, z0, z1, m)
    g.box(x0, x1, -.085, -.035, z0 + h * .60, z0 + h * .60 + .06, m)
    o = [_pic(_storm_art(i), xm, z0 + h / 2, w, h, y=-.016, glow=.80, rough=.4) for i in range(6 if name else 1)]
    if blind:
        sl = [flat(q, .6) for q in ('#d8cca8', '#c8bc98')]
        g.box(x0 + .02, x1 - .02, -.17, -.10, z1 - .09, z1 - .01, flat('#a89870', .6))
        for k in range(3):                                             # broad slats hanging askew, the last has come off its string
            a, t = z1 - .17 - k * .165, (.012, .022, -.075)[k]
            g.poly([(x0 + .03, -.150, a + t - .048), (x1 - .03, -.150, a - t - .048), (x1 - .03, -.135, a - t + .048), (x0 + .03, -.135, a + t + .048)], sl[k % 2])
        for a in (x0 + w * .18, x1 - w * .18):
            g.tube([(a, -.165, z1 - .05), (a, -.165, z1 - .52)], .006, flat('#efe6d0'), 4)
        g.tube([(x1 - .16, -.18, z1 - .05), (x1 - .18, -.19, z1 - h * .62)], .006, flat('#efe6d0'), 4)
        g.ball(x1 - .18, -.19, z1 - h * .63, .022, wood('#a8784a'), 8)
    for k, t in enumerate(sill or ()):
        a = x0 + w * (.16, .52, .84)[k % 3]
        if t == 'mug':
            _cup(g, a, -.17, z0, '#28508a', .05, .11, '#4a2a1a')
        elif t == 'bell':
            g.lathe([(.075, 0), (.070, .02), (.048, .06), (.036, .11), (.012, .13), (.012, .16), (0, .165)], a, -.17, z0, _bra(), 18)
        else:
            g.lathe([(.05, 0), (.055, .015), (.055, .12), (.045, .14)], a, -.17, z0, _juice('#e8b050', .5), 14)
            g.tube([(a, -.17, z0 + .10), (a + .01, -.17, z0 + .19)], .010, flat('#f4efe4'), 5)
            g.ball(a + .01, -.17, z0 + .215, .016, emit('#ffc060', 9, 3.4), 7, rz=.028)
    g.build()

    def pose(i):
        for k, q in enumerate(o):
            q.hide_render = k != i
    pose(0)
    if name:
        K.anim(name, (u0, u1, SY(z1, -.02), SY(z0, -.02) - .5), 6, 6, pose)
        K.glow((u0 + u1) / 2, (y0 + y1) / 2, 60, '#a8c8d0', .16)
        K.add_ambient('drip', u0 + 9, y1 + 9, rate=.3)
    if power:
        light('AREA', (xm, -.40, z0 + h * .5), power, '#a8d0e8', w * .9, (math.radians(62), 0, 0), h * .7)


# ================================================================================================= DEVELOPER'S SITE OFFICE
def _rings(im, spots, c=(110, 70, 36)):
    """coffee rings on a drawing: spots = (x, y, radius)"""
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k, (x, y, q) in enumerate(spots):
        d.arc((x - q, y - q, x + q, y + q), 20 + 70 * k, 330 + 70 * k, fill=c + (170,), width=max(2, int(q * .16)))
        d.ellipse((x - q * .9, y - q * .9, x + q * .9, y + q * .9), fill=c + (26,))
        d.ellipse((x + q * 1.3, y + q * .6, x + q * 1.5, y + q * .8), fill=c + (150,))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(.8)))
    return im


@_art
def _plan_art(w, h, title, sub, numbers, left):
    """site plan: river, blocks, six yellow lots in a red line, white towers, a lot of parking and one tree"""
    im = Image.new('RGBA', (w, h), '#ece6d2')
    d, r = ImageDraw.Draw(im), random.Random(4)
    d.polygon([(0, h * .86), (w * .4, h * .82), (w * .75, h * .87), (w, h * .80), (w, h), (0, h)], fill='#8ab0bc')
    for k in range(5):
        x = w * (.06 + .2 * k)
        d.arc((x, h * .90, x + 34, h * .95), 200, 340, fill='#e8f0ec', width=3)
    for j in range(3):
        for i in range(9):
            if r.random() < .84 and not (j == 1 and 2 < i < 7):
                x, y = w * (.03 + .108 * i), h * (.19 + .155 * j)
                d.rectangle((x, y, x + w * r.uniform(.05, .085), y + h * r.uniform(.07, .11)), fill=r.choice(('#cfc7b0', '#c2baa6', '#d8d0ba')), outline='#a89e88')
    for x, y, a, b, t in ((.31, .33, .16, .17, 'TOWER A'), (.50, .30, .12, .20, 'B'), (.66, .34, .17, .15, 'PARKING')):
        x, y, a, b = x * w, y * h, a * w, b * h
        d.rectangle((x + 7, y + 7, x + a + 7, y + b + 7), fill='#a8a08c')
        d.rectangle((x, y, x + a, y + b), fill='#ffffff' if t != 'PARKING' else '#d8d8d8', outline=INK, width=3)
        _at(d, t, BEBAS, 34, x + a / 2, y + b / 2, INK, a * .9)
    d.ellipse((w * .885, h * .36, w * .955, h * .36 + w * .07), fill='#7aa860', outline=INK, width=2)
    _at(d, 'TREE?', MARKER, 26, w * .92, h * .54, RED, 80)
    n = len(numbers)
    x0, W, y0, H = w * .06, w * .86 / n, h * .60, h * .17
    for k, t in enumerate(numbers):
        x = x0 + W * k
        d.rectangle((x, y0, x + W - 4, y0 + H), fill='#f2cc48' if t != left else '#ffffff', outline=INK, width=3)
        _at(d, str(t), BEBAS, 42, x + W / 2 - 2, y0 + H * .72, INK, W * .8)
    d.rectangle((x0 - 9, y0 - 9, x0 + W * n + 5, y0 + H + 9), outline=RED, width=7)
    d.rectangle((0, 0, w, h * .145), fill='#24323c')
    _at(d, title, BEBAS, h * .13, w * .36, h * .073, '#f4ecd8', w * .64)
    _at(d, sub, BEBAS, h * .13, w * .85, h * .073, '#ff6a4a', w * .24)
    _at(d, 'KETTLE STREET', BEBAS, 27, w * .20, h * .565, INK, w * .3)
    return _rings(im, ((w * .84, h * .74, 26), (w * .12, h * .28, 24)))


@_art
def _house_photo(i, t, cross=True):
    """instant picture of a house front with its number, crossed out by hand; the one that is left is ringed"""
    im = Image.new('RGBA', (120, 146), '#f4f0e6')
    d = ImageDraw.Draw(im)
    d.rectangle((9, 9, 111, 108), fill='#a8c0d0')
    c, c2 = (('#8e5040', '#e0c8a8'), ('#b86048', '#e8d8c0'), ('#8a4c58', '#d8c4b8'), ('#c8302e', '#fff0d0'), ('#b85a40', '#d8f0f4'), ('#7a4a6a', '#f0ddb0'))[i % 6]
    e = (30, 22, 34, 44, 26, 32)[i % 6]
    d.rectangle((18, e, 102, 108), fill=c)
    if i % 6 == 3:                                                     # the diner
        d.rectangle((14, e - 16, 106, e + 2), fill='#ffd84a', outline=INK, width=2)
        _at(d, 'DINER', BUNGEE, 16, 60, e - 7, '#c8302e', 80)
        for k in range(8):
            d.rectangle((18 + k * 10.5, e + 4, 18 + k * 10.5 + 5, e + 14), fill='#ffffff')
    else:
        d.polygon([(14, e), (60, e - 15) if i % 2 else (14, e - 7), (106, e) if i % 2 else (106, e - 7), (106, e + 1), (14, e + 1)], fill=INK if i % 3 else c2)
        for a in (28, 54, 80):
            d.rectangle((a, e + 10, a + 14, e + 28), fill='#ffe09a' if (a + i) % 3 == 0 else '#30405a', outline=c2, width=2)
    if i % 6 > 3:                                                      # laundromat, record shop
        t_, b_, f_ = (('SUDS', '#2a5ab0', '#f4ecdc'), ("ROSIE'S", '#5a2a6a', '#ffd84a'))[i % 6 - 4]
        d.rectangle((14, 62, 106, 78), fill=b_, outline=INK, width=2)
        _at(d, t_, BUNGEE, 14, 60, 70, f_, 80)
    d.rectangle((24, 80 if i % 6 > 3 else 74, 66, 102), fill=('#3a4a60', '#3a4a60', '#3a4a60', '#ffe8b0', '#a8e8f0', '#ffc86a')[i % 6], outline=c2, width=2)
    d.rectangle((76, 80 if i % 6 > 3 else 72, 93, 108), fill=('#8a3a34', '#1f6a62', '#5a2430', '#3a2a30', '#2a5ab0', '#5a2a6a')[i % 6], outline=c2, width=2)
    _at(d, str(t), BEBAS, 34, 60, 127, INK, 90)
    if cross:
        d.line((14, 16, 106, 104), fill='#d8202a', width=9)
        d.line((108, 12, 12, 108), fill='#d8202a', width=9)
    else:
        d.arc((4, 4, 116, 112), 10, 350, fill='#d8202a', width=7)
        _at(d, '?', MARKER, 62, 98, 118, '#d8202a', 40)
    return im


def plan_wall(K, u0, u1, y0, y1, title='RIVERVIEW LOFTS', sub='PHASE 2', numbers=(31, 33, 35, 37, 39, 41), left=37, power=18):
    """the developer's board: a site plan with towers, parking and coffee rings, instant pictures of the six houses in Kettle Street (homes 31, 33, 35, the diner 37,
    the laundromat 39, the record shop 41), five crossed out, `left` ringed with a question
    mark, red strings from every picture to its lot, pins. Best about 140 x 84 u"""
    g, x0, x1, z0, z1, r = G('plan wall'), X(u0), X(u1), Z(y1), Z(y0), random.Random(8)
    w, h, al = x1 - x0, z1 - z0, ss('#a8b0b4', .35)
    g.box(x0, x1, -.03, 0, z0, z1, flat('#b48c58', .95))
    for a, b, c, e in ((x0 - .05, x1 + .05, z1, z1 + .05), (x0 - .05, x1 + .05, z0 - .05, z0), (x0 - .05, x0, z0, z1), (x1, x1 + .05, z0, z1)):
        g.box(a, b, -.06, 0, c, e, al)
    n, pw, ph = len(numbers), w * .62, min(h * .90, w * .62 * .68)
    px, pz = x0 + .08, z1 - .07 - ph
    _pic(_plan_art(620, int(620 * ph / pw), title, sub, tuple(numbers), left), px + pw / 2, pz + ph / 2, pw, ph, y=-.036, rough=.8)
    cw, cols = (w - pw - .20), 2
    W = min(cw / cols * .94, h / math.ceil(n / cols) * .92 * 120 / 146)
    for k, t in enumerate(numbers):
        a, b = x0 + .14 + pw + cw * (k % cols + .5) / cols + r.uniform(-.02, .02), z1 - .05 - h * .96 * (k // cols + .5) / math.ceil(n / cols)
        _pic(_house_photo(k, t, t != left), a, b, W, W * 146 / 120, y=-.050 - .004 * (k % 3), rot=r.uniform(-.07, .07), rough=.35)
        q = (px + pw * (.06 + .86 * (k + .5) / n), pz + ph * (1 - .635))
        p = (a - W * .05, b + W * .52)
        g.tube([(p[0], -.10, p[1]), ((p[0] + q[0]) / 2, -.10, (p[1] + q[1]) / 2 - .02), (q[0], -.10, q[1])], .0065, flat('#d8303a', .8), 4)
        for (m, z), c in ((p, '#e8b428' if t != left else '#3a80c8'), (q, RED if t != left else '#3a80c8')):
            g.ball(m, -.098, z, .024, flat(c, .25, .6), 9)
    if z0 + .10 < pz:                                                  # notes in the space under the plan
        for k, (t, bg) in enumerate((('CALL THE|MAYOR', '#f2e08a'), ('CALL HIM|AGAIN', '#f0b8a8'), ('ASK|NICELY', '#f4efe4'), ('DONE|ASKING', '#f2e08a'))):
            _pic(_note(t, bg, INK if k < 3 else RED, MARKER, 170, 110, RED), px + pw * (k + .5) / 4, (z0 + pz) / 2, min(.60, pw * .22), min(.60, pw * .22) * 110 / 170, y=-.040, rot=r.uniform(-.08, .08))
    g.build()
    if power:
        light('AREA', ((x0 + x1) / 2, -.75, z1 + .35), power, '#fff0d0', w * .8, (math.radians(35), 0, 0), .15)


def tower_model(K, u, y=None, z=.80, words='NOW WITH LESS KETTLE STREET', table='#6a5a4c', power=14):
    """white model of the towers on a trestle table, lit windows, green sponge trees, a river, a toy bulldozer, and between the towers one small old brick house that is still there; somebody
    parked a coffee mug in the park. 56 u wide, 62 high"""
    g, x, r, dp = G('tower model'), X(u), random.Random(3), .84
    d = _front(y, dp * .78)
    wd = wood(table, rough=.5)
    g.box(x - .98, x + .98, d, d + dp, z - .05, z, wd)
    for s in (-1, 1):
        for e in (.08, dp - .10):
            g.tube([(x + s * .86, d + e, 0), (x + s * .70, d + e, z - .05)], .026, wd, 6)
        g.box(x + s * .79 - .02, x + s * .79 + .02, d + .08, d + dp - .08, .26, .31, wd)
    b, wh = z + .05, flat('#f2f2ec', .5)
    g.box(x - .90, x + .90, d + .05, d + dp - .04, z, b, wh)
    g.box(x - .90, x + .90, d + .052, d + .17, b, b + .004, flat('#6aa8c0', .1, .8))
    g.box(x - .90, x + .90, d + .20, d + .27, b, b + .004, flat('#8a8a90', .8))
    g.box(x + .22, x + .88, d + .30, d + dp - .06, b, b + .005, flat('#a8c888', .9))
    for k in range(9):
        g.box(x - .84 + k * .2, x - .76 + k * .2, d + .232, d + .238, b + .004, b + .006, flat('#ffffff'))
    win = mats.windows('#f4f4ee', '#ffd890', '#fff0c8', '#8aa8b8', .062, .072, .60, .55, .34, .9, 2., .3, 0.)
    for a, q, e, h, s in ((-.60, .32, .42, .74, 0), (-.06, .30, .46, 1.12, 1), (.68, .26, .52, .52, 0)):
        yy = d + e
        g.box(x + a - q / 2, x + a + q / 2, yy, yy + .24, b, b + h, win, top=wh)
        g.box(x + a - q / 2 - .02, x + a + q / 2 + .02, yy - .02, yy + .26, b, b + .06, wh)
        for k in range(1, int(h / .144)):
            g.box(x + a - q / 2 - .010, x + a + q / 2 + .010, yy - .012, yy, b + .06 + k * .144, b + .070 + k * .144, wh)
        g.box(x + a - q * .3, x + a + q * .3, yy + .05, yy + .19, b + h, b + h + .05, wh)
        if s:
            g.tube([(x + a, yy + .12, b + h + .05), (x + a, yy + .12, b + h + .22)], .006, wh, 5)
            g.ball(x + a, yy + .12, b + h + .23, .014, emit('#ff4030', 6, 3.), 7)
    a, br = x - .325, flat('#b0523c', .8)                              # the house that is still there
    g.box(a - .065, a + .065, d + .36, d + .46, b, b + .15, br)
    g.slab([(a - .078, b + .15), (a + .078, b + .15), (a, b + .215)], d + .35, d + .47, flat('#4a3a44', .8))
    g.box(a + .03, a + .05, d + .40, d + .42, b + .17, b + .235, br)
    for s in (-.036, .012):
        g.box(a + s, a + s + .026, d + .355, d + .36, b + .085, b + .120, emit('#ffd070', 4, 2.2))
    g.box(a - .014, a + .014, d + .355, d + .36, b + .004, b + .06, flat('#2f6a5a'))
    g.tube([(a - .10, d + .34, b), (a - .10, d + .34, b + .13)], .004, wd, 4)
    for k in range(13):                                                # trees
        p, e, s = x + r.uniform(.26, .86), d + r.uniform(.32, .50), r.uniform(.026, .046)
        g.tube([(p, e, b), (p, e, b + s)], .005, wd, 4)
        g.ball(p, e, b + s * 1.8, s, flat(r.choice(('#5a9a4a', '#7ab05a', '#4a8a54')), .9), 8)
    ye = flat('#e8b020', .4)                                           # bulldozer on its way to the house
    a, e = x - .20, d + .30
    g.box(a - .045, a + .05, e, e + .06, b + .012, b + .055, ye)
    g.box(a + .002, a + .045, e + .008, e + .052, b + .055, b + .095, ye)
    g.box(a - .05, a + .055, e - .006, e, b + .002, b + .026, _dark())
    g.box(a - .078, a - .068, e - .012, e + .072, b + .004, b + .050, _ste())
    _cup(g, x + .50, d + .36, b + .005, '#c8302e', .048, .105, '#3a2018')
    g.tube([(x + .545, d + .355, b + .085), (x + .580, d + .355, b + .075), (x + .580, d + .355, b + .040), (x + .545, d + .355, b + .030)], .008, flat('#c8302e', .25), 6)
    g.box(x - .62, x + .62, d - .012, d, z - .19, z - .005, _bra())
    _word(words, x, z - .097, .105, '#3a2418', d - .012, BEBAS, w=1.16)
    for k, v in enumerate(g.v):                                        # the whole model is .78 as deep as it is drawn, so that it stays close to the wall
        g.v[k] = (v[0], d + (v[1] - d) * .78, v[2])
    g.build()
    _pic(_note('NO', '#f4efe4', RED, MARKER, 60, 44), x - .425, b + .15, .085, .062, y=d + .258, rot=.08)
    if power:
        light('SPOT', (x - .25, d - .9, z + 2.0), power * 5, '#fff2d8', .1, (math.radians(26), 0, 0), spot=.75)


@_art
def _kid_house(w=150, h=110):
    """a child's drawing: our house, the sun, everybody in front of it"""
    im = Image.new('RGBA', (w, h), '#fbf6e8')
    d = ImageDraw.Draw(im)
    d.line((8, 92, 142, 90), fill='#4aa04a', width=6)
    d.rectangle((48, 48, 98, 90), outline='#d8402e', width=5)
    d.line((42, 50, 73, 22, 104, 50), fill='#3a70c8', width=6, joint='curve')
    d.rectangle((66, 66, 80, 90), outline='#8a5a2a', width=4)
    d.ellipse((112, 8, 136, 32), fill='#f8c830')
    for x, c in ((22, '#c83a8a'), (34, '#3a70c8'), (116, '#e87a20')):
        d.ellipse((x - 5, 58, x + 5, 68), outline=c, width=3)
        d.line((x, 68, x, 82), fill=c, width=3)
        d.line((x - 6, 74, x + 6, 74), fill=c, width=3)
    return im


def floor_safe(K, u, y=None, words='GREYLINE', note_="31-35-39|DON'T WRITE|THIS DOWN", c='#3d6350', deg=60, power=8):
    """green safe with its door ajar: a crest with the name, dial and wheel, on the wall above it a slip with the combination; inside bundles of deeds with red ribbons and a child's drawing of a house that came with one of
    them. deg = how far it is open (0 = shut). 28 u wide, 47 high, 64 with the slip; the open door reaches 7 u nearer than y,
    so give it a place where nobody walks close to the wall, or deg=0"""
    x, w, h, dp = X(u), .48, 1.18, .66
    d = _front(y, dp)
    g, m, go = G('safe'), paint(c, .35, .4, .45, under='#8a9498'), _bra()
    g.box(x - w, x - w + .08, d, d + dp, .06, h, m)
    g.box(x + w - .08, x + w, d, d + dp, .06, h, m)
    g.box(x - w + .08, x + w - .08, d, d + dp, h - .08, h, m)
    g.box(x - w + .08, x + w - .08, d, d + dp, .06, .14, m)
    g.box(x - w + .08, x + w - .08, d + .42, d + .44, .14, h - .08, flat('#8a7a68', .8))
    g.box(x - w + .08, x + w - .08, d + .06, d + .42, .60, .625, _ste())
    for s in (-1, 1):
        g.lathe([(.05, 0), (.05, .06)], x + s * (w - .09), d + .08, 0, _dark(), 10)
    r = random.Random(5)
    for z, n in ((.14, 5), (.625, 3)):                                 # deeds
        for i in range(3):
            for k in range(n - (i == 1)):
                a = x - w + .22 + i * .27
                g.rbox(a, d + .26, z + k * .062, .23, .26, .055, r.uniform(-.08, .08), flat(r.choice(('#f0e4c4', '#e8d8b0', '#f4ecd8')), .9))
                g.box(a - .016, a + .016, d + .118, d + .124, z + k * .062, z + k * .062 + .055, flat('#c8283a', .5))
    g.build()
    _pic(_kid_house(), x + .25, .86, .25, .185, y=d + .10, rot=-.08)
    q, hx = G('safe door'), x - w + .005
    W, z0, z1 = 2 * w - .01, .08, h - .02
    q.box(0, W, -.09, 0, z0, z1, m)
    q.box(.05, W - .05, -.10, -.09, z0 + .05, z1 - .05, paint(shade(c, .08), .35, .4, .4, under='#8a9498'))
    for e, f in ((z0 + .035, z0 + .047), (z1 - .047, z1 - .035)):
        q.box(.035, W - .035, -.104, -.09, e, f, go)
    for e in (.035, W - .047):
        q.box(e, e + .012, -.104, -.09, z0 + .047, z1 - .047, go)
    q.lathe([(0, -.16), (.05, -.16), (.056, -.13), (.085, -.12), (.09, -.10)], W * .5, 0, .76, ss('#d0d4d8', .25), 22, 'y')
    for k in range(5):
        a = k * 1.257 + .3
        q.tube([(W * .5, -.15, .44), (W * .5 + .13 * math.cos(a), -.15, .44 + .13 * math.sin(a))], .012, go, 6)
        q.ball(W * .5 + .14 * math.cos(a), -.15, .44 + .14 * math.sin(a), .022, go, 8)
    q.lathe([(0, -.18), (.035, -.175), (.04, -.10)], W * .5, 0, .44, go, 14, 'y')
    for e in (.25, .75):
        q.lathe([(.022, 0), (.022, .13)], W, -.045, h * e - .06, _ste(), 10)
    t = -math.radians(deg)
    q.build([(hx, d - .004, 0, t, 1.)])
    if words:
        q = G('safe crest')
        q.slab([(x - w + .03, h), (x - w + .06, h + .15), (x - .20, h + .19), (x + .20, h + .19), (x + w - .06, h + .15), (x + w - .03, h)], d + .02, d + .07, m)
        q.build()
        _word(words, x, h + .085, .165, '#f6cf6c', d + .018, BEBAS, w=w * 1.55)
    if note_:
        _pic(_note(note_, '#f2e08a', '#28406a', MARKER, 280, 153), x + .08, h + .33, .84, .46, y=-.012, rot=.05)
    if power:
        light('POINT', (x + .15, d - .10, h - .16), power, '#ffe0a8', .10)


@_art
def _blueprint_art(w=440, h=300):
    im = Image.new('RGBA', (w, h), '#2456a0')
    d = ImageDraw.Draw(im)
    for k in range(0, w, 20):
        d.line((k, 0, k, h), fill='#3a6ab4', width=1)
    for k in range(0, h, 20):
        d.line((0, k, w, k), fill='#3a6ab4', width=1)
    c = '#eaf2fc'
    for x, y0, a in ((50, 56, 66), (140, 24, 58)):
        d.rectangle((x, y0, x + a, 246), outline=c, width=4)
        for j in range(int((236 - y0) / 18)):
            for i in range(4):
                d.rectangle((x + 7 + i * (a - 8) / 4, y0 + 8 + j * 18, x + 7 + i * (a - 8) / 4 + 9, y0 + 18 + j * 18), outline=c, width=1)
    d.line((20, 247, 330, 247), fill=c, width=4)
    d.line((214, 24, 214, 246), fill=c, width=2)
    for y in (24, 246):
        d.line((206, y, 222, y), fill=c, width=3)
    _at(d, '24 FLOORS', BEBAS, 28, 262, 90, c, 90)
    _at(d, 'MAKE IT 30', MARKER, 34, 300, 126, '#ffd84a', 150)
    _at(d, 'PLAYGROUND', BEBAS, 28, 288, 200, c, 100)
    d.line((236, 201, 342, 199), fill='#ff6a50', width=6)
    _at(d, 'PARKING', MARKER, 32, 300, 226, '#ff8a70', 130)
    d.rectangle((336, 252, w - 8, h - 8), outline=c, width=3)
    _at(d, 'TOWER A', BEBAS, 34, 384, 273, c, 84)
    return _rings(im, ((392, 60, 32), (366, 160, 28), (34, 276, 26)), (70, 44, 30))


def drafting_table(K, u, y=None, power=26):
    """tilted drawing board with a blueprint (24 FLOORS, MAKE IT 30; the playground has become parking), coffee rings and the mug that made them, T-square, bent lamp, crumpled sheets on the floor.
    55 u wide with the stool on its left, 56 high with the lamp; y = its front feet, None = as close to the wall as it goes"""
    g, x, ir, wd, r = G('drafting table'), X(u), paint('#4a5058', .4, .4, .4), wood('#b88a50', rough=.45), random.Random(6)
    d, t, w, H = -.64 if y is None else D(y) + .03, .72, .70, .98
    for s in (-1, 1):
        g.tube([(x + s * .52, d, .02), (x + s * .52, d + .62, .02)], .026, ir, 7)
        g.tube([(x + s * .52, d + .30, .02), (x + s * .52, d + .34, .92)], .026, ir, 7)
    g.tube([(x - .52, d + .31, .34), (x + .52, d + .31, .34)], .020, ir, 7)
    cy, cz, up = d + .30, 1.04, (math.sin(t), math.cos(t))            # middle of the board, direction up along it

    def on(a, b, n=0.):                                                # point a metres right, b up the board, n in front of it
        return (x + a, cy + b * up[0] - n * up[1], cz + b * up[1] + n * up[0])
    e = [on(0, -H / 2), on(0, H / 2), on(0, H / 2, -.04), on(0, -H / 2, -.04)]
    g.prism([(p[1], p[2]) for p in e][::-1], x - w, x + w, wd)
    q = [on(0, -H / 2 + .01, .045), on(0, -H / 2 + .01, 0), on(0, -H / 2 + .05, 0), on(0, -H / 2 + .05, .015)]
    g.prism([(p[1], p[2]) for p in q], x - w, x + w, ir)               # ledge with pencils
    for k, c in enumerate(('#e8b428', '#c8302e', '#28508a')):
        g.tube([on(-.40 + k * .19, -H / 2 + .065, .02), on(-.26 + k * .19, -H / 2 + .068, .02)], .009, flat(c, .5), 6)
    for a, b, a1, b1 in ((-w + .02, -.315, w - .10, -.280),):          # T-square
        g.poly([on(a, b, .012), on(a1, b, .012), on(a1, b1, .012), on(a, b1, .012)], wood('#e0b878', rough=.4))
    g.poly([on(-w - .02, -.43, .016), on(-w + .04, -.43, .016), on(-w + .04, -.17, .016), on(-w - .02, -.17, .016)], wood('#d8a860', rough=.4))
    m = on(w + .02, .30, 0)                                            # lamp
    p = [(m[0], m[1], m[2]), (m[0] + .14, m[1] + .02, m[2] + .42), (m[0] - .22, m[1] - .10, m[2] + .66)]
    for e in (-.022, .022):
        g.tube([(a[0] + e, a[1], a[2]) for a in p[:2]], .013, flat('#c8302e', .3, .6), 6)
        g.tube([(a[0], a[1], a[2] + e) for a in p[1:]], .013, flat('#c8302e', .3, .6), 6)
    for a in p:
        g.ball(*a, .036, _bra(), 9)
    s0 = len(g.v)
    g.lathe([(.03, .10), (.05, .08), (.125, -.06), (.115, -.06), (.04, .06)], 0, 0, 0, flat('#c8302e', .3, .6), 20)
    g.lathe([(0, -.030), (.095, -.040)], 0, 0, 0, emit('#fff0c0', 9, 3.), 16)
    for k in range(s0, len(g.v)):
        a, b, c = g.v[k]
        g.v[k] = (p[2][0] - .05 + a * .94 + c * .34, p[2][1] - .04 + b, p[2][2] - .06 + c * .94 - a * .34)
    for k in range(5):                                                 # crumpled sheets
        g.ball(x + r.uniform(-.75, .75), d + r.uniform(-.02, .30), .050, r.uniform(.040, .058), flat(('#f0ece0', '#5a80b8')[k % 3 == 0], .9), 5)
    st = (x - w - .22, d + .28)                                        # stool with the mug on it
    g.lathe([(.14, .60), (.15, .62), (.15, .65), (0, .655)], *st, 0, wd, 18)
    for a in (.5, 2.1, 3.7, 5.3):
        g.tube([(st[0] + .09 * math.cos(a), st[1] + .09 * math.sin(a), .60), (st[0] + .15 * math.cos(a), st[1] + .15 * math.sin(a), 0)], .013, ir, 5)
    _cup(g, *st, .655, '#f4efe4', .05, .11, '#3a2018')
    g.build()
    o = _pic(_blueprint_art(), 0, 0, w * 2 - .12, H - .13, y=0, rough=.8, glow=.10)
    o.location, o.rotation_euler = on(0, .03, .006), (-t, 0, 0)
    if power:
        light('SPOT', (p[2][0] - .08, p[2][1] - .06, p[2][2] - .10), power * 2, '#ffe0a0', .08, (math.radians(8), math.radians(-14), 0), spot=1.7)


def blueprint_bin(K, u, y=None, n=9, words=('PLAN B', 'PLAN C', 'MERCY|(DRAFT)'), c='#7a6a58'):
    """basket full of rolled plans, blue inside, some with rubber bands and labels: PLAN B, PLAN C, MERCY (DRAFT). 15 u wide, 36 high"""
    g, x, r = G('blueprint bin'), X(u), random.Random(12)
    d = _front(y, .40) + .20
    g.lathe([(.17, 0), (.185, .02), (.21, .46), (.225, .47), (.21, .48), (.195, .46), (.17, .05), (0, .05)], x, d, 0, flat(c, .7), 20)
    for z in (.14, .30):
        g.lathe([(.196 + z * .05, z), (.204 + z * .05, z + .012), (.196 + z * .05, z + .024)], x, d, 0, flat(shade(c, .22), .6), 20)
    for k in range(n):
        a, e = k * 2.4, .13 * math.sqrt((k + .4) / n)
        bx, by, q = x + e * math.cos(a), d + e * math.sin(a), r.uniform(.034, .046)
        tx, ty, tz = bx + e * .9 * math.cos(a) + r.uniform(-.05, .05), by + .04, r.uniform(.86, 1.26)
        p = [(bx + (tx - bx) * f, by + (ty - by) * f, .06 + (tz - .06) * f) for f in (0, .5, 1)]
        g.tube(p, q, flat(r.choice(('#f0ece0', '#e4dcc8', '#f4f2ea')), .9), 12, caps=False)
        g.lathe([(q, 0), (q * .62, .004), (q * .55, -.03), (0, -.03)], tx, ty, tz, flat('#2a5aa8', .8), 12)
        f = r.uniform(.72, .90)
        g.lathe([(q * 1.08, 0), (q * 1.08, .016)], bx + (tx - bx) * f, by + (ty - by) * f, .06 + (tz - .06) * f, flat(('#c8302e', '#3a8a5a')[k % 2], .6), 12)
    g.build()
    for k, t in enumerate(words or ()):
        m = len(t.split('|'))
        _pic(_note(t, ('#f2e08a', '#f4efe4', '#f0b8a8')[k % 3], INK if k < 2 else RED, MARKER, 150, 46 * m + 12), x + (-.13, .14, .0)[k % 3], (.80, .68, .56)[k % 3], .30, .30 * (46 * m + 12) / 150, y=d - .235 - .01 * k, rot=(-.12, .10, .03)[k % 3])


@_art
def _keyboard_art(w, h, rows, gone):
    """painted board: street plates, a row of numbers under each, the outline of a key where one should hang"""
    im = Image.new('RGBA', (w, h), '#3d5a50')
    d = ImageDraw.Draw(im)
    H = h / len(rows)
    for j, groups in enumerate(rows):
        y, k, m = H * j, 0, sum(len(q) for _, q in groups)
        for t, nums in groups:
            x, a = w * k / m + 10, min(w * len(nums) / m - 24, 25 * len(t))
            d.rectangle((x, y + 7, x + a, y + H * .23), fill='#28508a', outline='#f4f0e4', width=3)
            _at(d, t, BEBAS, H * .16, x + a / 2, y + 3.5 + H * .115, '#ffffff', a * .86)
            for n in nums:
                x, k = w * (k + .5) / m, k + 1
                a, b = min(w / m * .33, 24), H * .085
                d.rounded_rectangle((x - a, y + H * .37 - b, x + a, y + H * .37 + b), 4, fill='#f4ecd8' if n not in gone else '#e8b030', outline=INK, width=2)
                _at(d, str(n), BEBAS, b * 2.1, x, y + H * .37, INK, a * 1.7)
                if n in gone:
                    d.ellipse((x - 9, y + H * .56, x + 9, y + H * .56 + 18), outline='#8fb0a0', width=2)
                    d.line((x, y + H * .56 + 18, x, y + H * .88), fill='#8fb0a0', width=3)
        if j:
            d.line((8, y, w - 8, y), fill='#2c443c', width=3)
    return im


KEYS = ((('KETTLE STREET', (31, 33, 35, 37, 39, 41)), ('RAIL STREET', (4, 6, 8, 10, 12))), (('VELVET STREET', (11, 13, 15, 17, 19)), ('BRICK ROW', (2, 4, 6, 8, 10, 12))))


def key_wall(K, u0, u1, y0, y1, rows=KEYS, gone=(37,), words="WON'T|SELL", swing=39, name='keys'):
    """board with the keys of every house he has bought, a painted number over each hook: Kettle Street 31 to 41 (this side: odd), Rail Street, Velvet Street, Brick Row;
    rows = ((STREET, numbers), ..) for every row. The hook of 37, the diner, is empty and has a slip WON'T SELL. The key of
    `swing` still swings a little now and then, it has just been hung up (name=None: still). Best about 116 x 56 u"""
    g, x0, x1, z0, z1, r = G('key wall'), X(u0), X(u1), Z(y1), Z(y0), random.Random(9)
    w, h, wd = x1 - x0, z1 - z0, wood('#6a4a32', rough=.5)
    for a, b, c, e in ((x0 - .07, x1 + .07, z1, z1 + .07), (x0 - .07, x1 + .07, z0 - .07, z0), (x0 - .07, x0, z0, z1), (x1, x1 + .07, z0, z1)):
        g.box(a, b, -.07, 0, c, e, wd)
    _pic(_keyboard_art(int(w * 130), int(h * 130), tuple(rows), tuple(gone)), (x0 + x1) / 2, (z0 + z1) / 2, w, h, y=-.030, rough=.8)
    H, mov = h / len(rows), None
    for j, groups in enumerate(rows):
        nums = [n for _, q in groups for n in q]
        for k, n in enumerate(nums):
            x, z = x0 + w * (k + .5) / len(nums), z1 - H * (j + .56)
            g.tube([(x, -.03, z), (x, -.085, z - .012), (x, -.095, z + .022)], .009, _bra(), 6)
            if n in gone:
                if words:
                    m = len(words.split('|'))
                    _pic(_note(words, '#f4efe4', RED, MARKER, 120, 46 * m + 10), x, z - H * .20, min(.44, w / len(nums) * 1.25), min(.44, w / len(nums) * 1.25) * (46 * m + 10) / 120, y=-.10, rot=-.07)
                continue
            q, c = G('key') if n == swing and name else g, (_bra(), ss('#c8ced4', .3), flat('#5a5048', .4, .6, .5))[r.randrange(3)]
            L, px, pz = (H * r.uniform(.30, .36),) + ((0., 0.) if q is not g else (x, z))
            y_, s = -.075, H * .055
            q.ring(px, 0, pz - s * .7, s * .55, s, y_ - .010, y_, c, 14)
            q.box(px - .008, px + .008, y_ - .010, y_, pz - s * .7 - L, pz - s * 1.6, c)
            for e, f in ((.0, .030), (.045, .022)):
                q.box(px + .008, px + f, y_ - .010, y_, pz - s * .7 - L + e, pz - s * .7 - L + e + .022, c)
            if (k + j) % 3 != 1:                                       # paper tag
                co = flat(('#c8302e', '#f0e4c4', '#e8b428', '#6aa0b8')[r.randrange(4)], .8)
                q.slab([(px - .052, pz - s * 1.2 - .11), (px - .012, pz - s * 1.2 - .11), (px - .012, pz - s * 1.2 - .02), (px - .032, pz - s * 1.2), (px - .052, pz - s * 1.2 - .02)], y_ - .018, y_ - .013, co)
            if q is not g:
                mov = (q.build([(x, 0, z)]), x, z, L + s * 2)
    g.build()
    if mov:
        o, x, z, L = mov

        def pose(i):
            for p in o:
                p.rotation_euler = (0, (0, .20, .28, .18, 0, -.16, -.20, -.10)[i], 0)
        pose(0)
        K.anim(name, (U(x) - 4.5, U(x) + 4.5, SY(z, -.08) - 1.5, SY(z - L, -.08) + 1.5), 8, 9, pose, wait=[3, 9], runs=2)


def in_tray(K, u, z=.80, y=None, labels=('IN', 'OUT', 'NEVER'), stamp='DENIED'):
    """letter trays on a desk z metres high: IN is a leaning pile, OUT is empty but for a dead fly, NEVER is crammed; beside them an ink pad, a stamp and what it does. 32 u wide, 20 high"""
    g, x, r, wi = G('in tray'), X(u), random.Random(2), ss('#5a626a', .4)
    d = -.46 if y is None else D(y)
    W, D_, H = .30, .40, .215
    for j, t in enumerate(labels[::-1]):
        b = z + .012 + j * H
        g.box(x - W, x + W, d + .02, d + D_, b, b + .012, wi)
        for a in (x - W, x + W - .010):
            g.box(a, a + .010, d + .02, d + D_, b, b + .06, wi)
        g.box(x - W, x + W, d + D_ - .012, d + D_, b, b + .07, wi)
        n = (18, 0, 13)[j % 3]
        for k in range(n):
            s = r.uniform(.02, .12) if j == 0 else .012
            g.rbox(x + r.uniform(-1, 1) * (s * .5 + (.004 * k if j == 2 else 0)), d + .20 + r.uniform(-1, .6) * s, b + .014 + k * (.0092 if j == 0 else .015), .42, .30, .0075, r.uniform(-1, 1) * (.22 if j == 0 else .14), flat(r.choice(('#f4f0e4', '#ece4d0', '#f4f0e4', '#f2d8c8', '#e8e8f0')), .9))
        if n == 0:
            g.ball(x + .08, d + .16, b + .022, .015, _dark(), 6, rz=.010)
            for s in (-1, 1):
                g.poly([(x + .08, d + .158, b + .027), (x + .08 + s * .028, d + .13, b + .036), (x + .08 + s * .030, d + .17, b + .031)], flat('#c8d0d8', .3))
        g.box(x - .17, x + .17, d + .002, d + .014, b - .006, b + .100, flat(('#c8302e', '#f4efe4', '#f4efe4')[j % 3], .5))
        _word(t, x, b + .047, .080, '#fff4e0' if j % 3 == 0 else INK, d + .002, BEBAS)
    for a in (x - W + .005, x + W - .017):
        g.box(a, a + .012, d + D_ - .03, d + D_ - .012, z, z + H * len(labels) - .12, wi)
    a = x + .52                                                        # stamp and pad
    g.box(a - .09, a + .05, d + .10, d + .20, z, z + .022, _dark())
    g.box(a - .08, a + .04, d + .11, d + .19, z + .022, z + .025, flat('#a8202c', .6))
    g.box(a + .08, a + .18, d + .12, d + .17, z, z + .03, wood('#8a5a34', rough=.4))
    g.lathe([(.014, .03), (.012, .06), (.026, .085), (.022, .115), (0, .12)], a + .13, d + .145, z, flat('#c8302e', .3, .6), 12)
    g.build()
    if stamp:
        _pic(_note(stamp, '#f4f0e4', '#d8202c', STENCIL, 200, 80), a + .06, z + .20, .44, .176, y=d + .26, rot=.10)


def suggestion_box(K, u, y=132, words='YOUR CONCERNS|MATTER TO US', c='#5a6a7a', name='letter'):
    """letter box for complaints without a bottom, hung exactly over a full waste basket on the floor; now and then a letter falls through (name=None: never). y = middle of the box; 30 u wide"""
    g, x, z, r = G('suggestion box'), X(u), Z(y), random.Random(4)
    m, w = paint(c, .35, .3, .4, under='#a8b0b4'), .50
    g.box(x - w, x + w, -.30, -.28, z - .30, z + .36, m)
    for a in (x - w, x + w - .02):
        g.box(a, a + .02, -.28, 0, z - .30, z + .36, m)
    g.prism([(-.33, z + .36), (0, z + .43), (0, z + .47), (-.33, z + .40)], x - w - .04, x + w + .04, m)
    g.box(x - .21, x + .21, -.307, -.30, z + .22, z + .262, _dark())
    g.rbox(x + .03, -.315, z + .17, .30, .010, .15, .05, flat('#f4ecd8', .9))
    bz, bd = .52, -.33                                                 # basket
    wi = ss('#7a828a', .4)
    g.lathe([(.20, 0), (.255, bz), (.267, bz + .014), (.243, bz), (.195, .02), (0, .02)], x, bd, 0, flat('#56606a', .6), 22)
    for q in (.12, .27, .42):
        g.lathe([(.204 + q * .1, q), (.214 + q * .1, q + .012), (.204 + q * .1, q + .024)], x, bd, 0, wi, 22)
    for k in range(18):
        a, e = k * 2.4, .19 * math.sqrt(k / 18)
        g.rbox(x + e * math.cos(a), bd + e * math.sin(a), bz - .04 + .010 * k * (1 - e * 3), .23, .14, .008, r.uniform(0, 3), flat(r.choice(('#f4ecd8', '#f4f0e4', '#e8d8b8', '#d8e4ec', '#f0d0c8')), .9))
        if k % 3 == 0:
            g.rbox(x + e * math.cos(a), bd + e * math.sin(a), bz + .05 + .006 * k, .20, .010, .13, r.uniform(-.6, .6), flat('#f4ecd8', .9))
    for k in range(4):                                                 # beside it
        g.rbox(x + (-.44, .40, .52, -.60)[k], bd - .06 + .06 * k, .004, .23, .14, .008, r.uniform(0, 3), flat('#f0e8d4', .9))
    g.build()
    t = words.split('|')
    _pic(_note(words, '#f4efe4', '#28406a', BEBAS, 260, 52 * len(t) + 10), x, z - .07, .92, .92 * (52 * len(t) + 10) / 260, y=-.312)
    if name:
        q = G('falling letter')
        q.box(-.13, .13, -.005, .005, -.07, .07, flat('#f4ecd8', .9))
        q.box(.05, .09, -.010, -.005, .015, .045, flat('#c8302e'))
        o, top = q.build([(x, -.13, z - .34)]), z - .26

        def pose(i):
            f = (0, .10, .34, .64, .96, 1.)[i]
            for p in o:
                p.location = (x + .05 * math.sin(f * 5), -.13 - .10 * f, top - (top - bz - .06) * f)
                p.rotation_euler = (.3 * f, (0, .15, -.35, .4, -.2, 0)[i], 0)
                p.hide_render = i == 5
        pose(0)
        K.anim(name, (u - 7, u + 7, SY(z - .26, -.2) - 1, SY(bz, -.2)), 6, 9, pose, wait=[4, 12])


def dying_plant(K, u, y=None, words='EMPLOYEE OF|THE MONTH', k=1., name='lastleaf'):
    """rubber plant that has given up: bent stems, brown leaves hanging, more of them on the floor, one falls now and then (name=None: none); a gilt award leans on its pot. 28 u wide, 35 high"""
    g, x, r = G('dying plant'), X(u), random.Random(21)
    d = -.30 * k if y is None else D(y) + .22 * k
    g.lathe([(.13 * k, 0), (.14 * k, .02), (.185 * k, .34 * k), (.20 * k, .35 * k), (.20 * k, .40 * k), (.175 * k, .40 * k), (.165 * k, .34 * k), (0, .33 * k)], x, d, 0, flat('#b0603a', .8), 22)
    g.lathe([(0, .335 * k), (.166 * k, .345 * k)][::-1], x, d, 0, flat('#6a5648', .95), 18)
    cols = ('#8a6a34', '#a8803c', '#7a5a30', '#b8943c', '#8a8a44')

    def leaf_(a, b, z, L, ang, droop, c):
        """hanging blade from (a, b, z)"""
        p = [(a + math.cos(ang) * L * f * (1 - droop * .55), b + math.sin(ang) * L * f * .5, z + .05 * math.sin(f * 3.1) - L * droop * f * f) for f in (0, .3, .65, 1)]
        for s in (-1, 1):
            q = [(p[i][0] + s * v * L * abs(math.sin(ang)) * .5 + s * v * L * .45, p[i][1] - .003 * s, p[i][2] + s * v * L * .16) for i, v in ((1, .30), (2, .27))]
            g.poly([p[0], q[0], q[1], p[3], p[2], p[1]] if s > 0 else [p[0], p[1], p[2], p[3], q[1], q[0]], flat(c if s > 0 else shade(c, -.14), .7))
    st = flat('#6a5a38', .9)
    for j, (lx, h, bend) in enumerate(((-.05, 1.16, -.34), (.03, 1.40, .30), (.07, .86, .40))):
        h, bend = h * k, bend * k
        p = [(x + lx * k + bend * f ** 2.2, d - .02 * j, .33 * k + (h - .33 * k) * (f if f < .8 else .8 + (f - .8) * (.2 - (f - .8) * 3.5))) for f in [i / 9 for i in range(10)]]
        g.tube(p, [.016 * k * (1 - i / 14) for i in range(10)], st, 6)
        for i in range(3, 10):
            if (i + j) % 4 != 3 or i == 9:
                leaf_(*p[i], r.uniform(.24, .32) * k, (0. if (i + j) % 2 else math.pi) + r.uniform(-.5, .5), r.uniform(.75, 1.15), cols[(i * 3 + j) % 5])
    for i in range(8):                                                 # on the floor
        a, b, t = x + r.uniform(-.48, .46) * k, d + r.uniform(-.30, .10), r.uniform(0, 6.28)
        q = r.uniform(.07, .10) * k
        g.poly([(a - q * math.cos(t), b - q * math.sin(t), .012 + .004 * i), (a + q * .5 * math.sin(t), b - q * .5 * math.cos(t), .014 + .004 * i), (a + q * math.cos(t), b + q * math.sin(t), .012 + .004 * i), (a - q * .5 * math.sin(t), b + q * .5 * math.cos(t), .012 + .004 * i)], flat(cols[i % 5], .8))
    g.build()
    if words:
        t = words.split('|')
        _pic(_note(words, '#e0b04c', '#3a2418', BEBAS, 220, 46 * len(t) + 10), x + .02, .20 * k, .56 * k, .56 * k * (46 * len(t) + 10) / 220, y=d - .215 * k, rough=.35, rot=-.04)
    if name:
        q = G('falling leaf')
        q.poly([(-.07 * k, 0, .01), (0, 0, .045 * k), (.08 * k, 0, 0), (0, 0, -.035 * k)], flat('#c8a040', .7))
        o = q.build([(0, 0, 0)])

        def pose(i):
            f = (0, .04, .22, .42, .62, .82, 1., 1.)[i]
            for p in o:
                p.location = (x + (.37 + .09 * math.sin(f * 11)) * k, d - .10, (1.06 - 1.02 * f) * k)
                p.rotation_euler = (0, 1.3 + .9 * math.sin(f * 11 + 1) if i < 6 else 1.6, 0)
                p.hide_render = i == 7
        pose(0)
        K.anim(name, (U(x + .23 * k), U(x + .55 * k), SY(1.15 * k, d), SY(0, d)), 8, 7, pose, wait=[7, 18])


def street_trophies(K, u0, u1, y, names=(('ELM COURT', 'NOW PARKING'), ('TANNER ST', 'NOW A VIEW'), ('ROPEWALK', 'NOW NOTHING'), (None, 'KETTLE ST')), sub='RESERVED', power=12):
    """the street signs of the blocks he has torn down, mounted on shields like antlers, names = (SIGN, words on the brass plate); a sign None leaves the
    shield empty with two screws and a slip `sub`: KETTLE ST, RESERVED. About 34 u a sign, 27 high"""
    g, x0, w = G('street trophies'), X(u0), X(u1) - X(u0)
    n, z, wd = len(names), Z(y), wood('#6a3f28', rough=.35)
    W = min(w / n * .90, 1.25)
    for k, (t, on_) in enumerate(names):
        x = x0 + w * (k + .5) / n
        p = [(-.36, .36), (0, .42), (.36, .36), (.38, .02), (.28, -.26), (0, -.46), (-.28, -.26), (-.38, .02)]
        g.slab([(x + a * W, z + b) for a, b in p][::-1], -.05, 0, wd)
        g.slab([(x + a * W * .90, z + b * .90) for a, b in p][::-1], -.062, -.05, wood('#8a5a38', rough=.35))
        if t:
            g.box(x - W * .48, x + W * .48, -.115, -.090, z - .01, z + .22, paint(('#1f6a4a', '#28508a', '#1f6a4a')[k % 3], .3, .6, .5, under='#c8ccd0'))
            _raised(t, x, z + .105, .155, flat('#f8f6ee', .5), -.119, BEBAS, w=W * .84)
            g.box(x - .03, x + .03, -.09, -.05, z + .02, z + .19, _ste())
        else:
            for s in (-1, 1):
                g.lathe([(.022, -.062), (.022, -.078), (0, -.080)], x + s * W * .26, 0, z + .105, _chr(), 9, 'y')
            _pic(_note(sub, '#f2e08a', RED, MARKER, 190, 50), x, z + .11, W * .52, W * .52 * 50 / 190, y=-.075, rot=-.08)
        g.box(x - W * .29, x + W * .29, -.074, -.062, z - .20, z - .055, _bra())
        _word(on_, x, z - .128, .100, '#3a2418', -.074, BEBAS, w=min(W * .53, .055 * len(on_)))
    g.build()
    if power:
        light('AREA', (x0 + w / 2, -.65, z + .75), power, '#ffe4b8', w * .8, (math.radians(38), 0, 0), .12)


def golden_shovel(K, u, y, words='FIRST SOD|PHASE 1', helmet='BOSS', w=1.7, power=26):
    """glass case with the golden shovel of the ground-breaking on red velvet, a bow on its handle, a picture lamp over it and a spotless white helmet on top. 50 u wide, 28 high; u, y = its middle"""
    g, x, z, wd, go = G('golden shovel'), X(u), Z(y), wood('#4a2a1c', rough=.3), metal('#f2c04a', .22, 0., .1, .7)
    h = .56
    g.box(x - w / 2, x + w / 2, -.02, 0, z - h / 2, z + h / 2, cloth('#8a1f2c'))
    for a, b, c, e in ((-w / 2 - .06, w / 2 + .06, h / 2, h / 2 + .06), (-w / 2 - .06, w / 2 + .06, -h / 2 - .06, -h / 2), (-w / 2 - .06, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + .06, -h / 2, h / 2)):
        g.box(x + a, x + b, -.17, 0, z + c, z + e, wd)
    zz, a = z + .03, x - w * .44
    g.tube([(a + .20, -.08, zz), (a + w * .58, -.08, zz)], .022, go, 9)
    g.tube([(a + .20, -.08, zz), (a + .12, -.08, zz + .07), (a, -.08, zz + .07), (a, -.08, zz - .07), (a + .12, -.08, zz - .07), (a + .20, -.08, zz)], .017, go, 8)
    b = a + w * .58
    g.slab([(b, zz - .05), (b + .08, zz - .115), (b + .24, zz - .120), (b + .36, zz - .06), (b + .41, zz), (b + .36, zz + .06), (b + .24, zz + .120), (b + .08, zz + .115), (b, zz + .05)], -.095, -.070, go)
    g.slab([(b + .02, zz - .012), (b + .26, zz - .008), (b + .26, zz + .008), (b + .02, zz + .012)], -.102, -.095, flat('#c8902c', .3, .6, .4))
    m = flat('#d82838', .4, .5)                                        # bow
    q = a + w * .30
    for s in (-1, 1):
        g.slab([(q, zz), (q + s * .11, zz + .075), (q + s * .13, zz), (q + s * .11, zz - .045)][::-s], -.125, -.105, m)
        g.slab([(q, zz), (q + s * .03, zz - .02), (q + s * .09, zz - .19), (q + s * .035, zz - .175)][::s], -.118, -.106, m)
    g.ball(q, -.125, zz, .028, m, 9)
    g.quad(x - w / 2, x + w / 2, z - h / 2, z + h / 2, -.15, glass('#f0f6f4', .10, .03, .04))
    g.tube([(x - .30, -.02, z + h / 2 + .10), (x - .30, -.26, z + h / 2 + .16)], .010, go, 6)
    g.lathe([(.032, -.20), (.032, .20), (0, .20)], x - .30, -.26, z + h / 2 + .15, go, 10, 'x')
    if helmet:
        s, e = x + w * .30, z + h / 2 + .06
        g.lathe([(.165, 0), (.170, .012), (.128, .022), (.124, .07), (.092, .125), (.04, .150), (0, .153)], s, -.12, e, flat('#fbfbf6', .15, .7), 24)
        for k in (-1, 0, 1):
            g.tube([(s + k * .035, -.12 - .125 * math.cos(t) * (1 - abs(k) * .06), e + .03 + .128 * math.sin(t)) for t in (i * .19 for i in range(9))], .007, flat('#ffffff', .2, .6), 5)
        _word(helmet, s, e + .068, .085, '#c8302e', -.262, BEBAS, w=.17)
    g.build()
    t = words.split('|')
    _pic(_note(words, '#e0b04c', '#3a2418', BEBAS, 230, 40 * len(t) + 10), x - w * .20, z - h / 2 - .13, .78, .78 * (40 * len(t) + 10) / 230, y=-.176, rough=.35)
    if power:
        light('AREA', (x - .05, -.55, z + h / 2 + .20), power, '#ffe4b0', w * .7, (math.radians(38), 0, 0), .10)


# ================================================================================================= contact sheets
def _stage(K, wall, ground, dado=None, dh=1.05, top=-60, rail='#5a3a2a', skirt='#3a2a2c', foot=196):
    """a plain wall and floor for the sheets; returns the wall (append openings to .holes, then .done())"""
    from .arch import Face
    f = Face(-80, K.W + 80, top, wall, name='wall')
    g = G('dado')
    if dado:
        g.box(X(-80), X(K.W + 80), -.007, -.002, .16, dh, dado)
        g.box(X(-80), X(K.W + 80), -.05, -.002, dh, dh + .07, paint(rail, .4, .2, .4))
    g.box(X(-80), X(K.W + 80), -.035, -.002, 0, .16, paint(skirt, .5, .3, .5))
    g.build()
    floor(K, ground, back=.0, y0=foot)
    return f


def _lit(sky=.42, power=210, color='#ffdcae', n=4, cool='#8a9ad0', y=-3.2, z=4.6, front=60):
    """light for a sheet: warm ceiling lamps, a cool breath from the front"""
    def f(K):
        rig.sky('#4a4a70', '#7a6a70', '#6a5648', sky)
        w = X(K.W)
        for i in range(n):
            light('AREA', (w * (i + .5) / n, y, z), power * (1.15 if i % 2 else .85), color, 1.5, (math.radians(24), 0, 0), .8)
        light('AREA', (w * .5, -9., 3.2), front * w / 8, cool, w * .8, (math.radians(74), 0, 0), 2.)
    return f


def _wake(K):
    """the sheets show swinging and turning parts where they hang (in a room they are separate pictures)"""
    for q in K.sprites:
        for o in q['objects']:
            o.hide_render = False


def _sheet(**k):
    def deco(f):
        @functools.wraps(f)
        def g(K):
            f(K)
            _wake(K)
        g.foot = 196.
        for a, b in k.items():
            setattr(g, a, b)
        return g
    return deco


@_sheet(light=_lit())
def sheet_diner(K):
    f = _stage(K, tiles('#e9e0cc', .22, .11, '#a89c8a', .3, .6, band=(2.62, 2.84, '#b8262e')), checker('#b83a34', '#e8dcc4', .55, .3, '#6a5a50', .6), tiles('#2f7f78', .3, .3, '#1f5a54', .25, .5), 1.0, rail='#c8ccd2')
    kitchen_pass(K, 40, 214, 92, 148, f)
    menu_boards(K, 262, 452, 66, 92, title='The Lucky Spoon')
    back_bar(K, 40, 250, gaps=[(96, 132)])
    coffee_machine(K, 114)
    back_bar(K, 270, 470, gaps=[(280, 316), (404, 446)], name='bar2')
    pie_case(K, 298)
    coffee_machine(K, 425, pots=2, sign='DECAF', name='coffee2')
    cereal_shelf(K, 330, 398, 140)
    f.done()
    person('townb', X(500), D(226), dress=2)
    person('towna', X(232), D(222), flip=True)


@_sheet(light=_lit(.38, 190, '#ffdca8', cool='#90a0d0'))
def sheet_garage(K):
    f = _stage(K, brick('#a08c7c', '#8a7868', '#b0a290', whitewash=.10, grime=.8), concrete('#8a8480', 1., 3.4, .2), paint('#4a6a70', .5, .5, .7), 1.25, rail='#e0a828', skirt='#2a2830')
    f.done()
    parts_shelves(K, 14, 78)
    tyre_rack(K, 92, 158)
    hubcaps(K, 96, 156, 92, 128)
    car_lift(K, 232, 214)
    number_plates(K, 188, 268, 88, 110)
    engine_hoist(K, 350, 218)
    bench_wall(K, 392, 520)
    tool_wall(K, 398, 476, 96, 140)
    tractor_calendar(K, 500, 136)
    compressor(K, 560)
    person('towna', X(610), D(226), flip=True)


@_sheet(light=_lit(.40, 200, '#ffd8a0', cool='#90a0d0'))
def sheet_gym(K):
    f = _stage(K, brick('#a86a50', '#8e543e', '#a8958a', whitewash=.05, grime=.7), wood('#b0804c', .5, .5, .6, along='x'), paint('#c8b48a', .5, .5, .7), 1.35, rail='#7a3a2a', skirt='#4a3226')
    f.done()
    banner(K, 170, 352, 84)
    ring(K, 176, 346, 220, words='BELLWETHER YOUTH CLUB')
    ring_bell(K, 372, 116)
    lockers(K, 14, 72)
    chalkboard(K, 84, 146, 100, 142)
    speed_ball(K, 384, 158)
    medicine_balls(K, 146)
    heavy_bag(K, 412, 222, name='bag1')
    heavy_bag(K, 446, 226, c='#28406a', z=.55, h=1.25, words='MONDAY', name='bag2')
    trophy_shelf(K, 400, 472, 122, who='benny')
    fight_bills(K, 484, 566, 122)
    mirror(K, 492, 556, 140, 186)
    hoop(K, 604, 112)
    glove_line(K, 574, 634, 142)
    person('townd', X(606), D(228), flip=True, dress=2)


@_sheet(light=_lit(.36, 165, '#ffcf9a', cool='#8a90d8'))
def sheet_records(K):
    f = _stage(K, paint('#3f6a72', .8, .15, .5, under='#6a8a88'), wood('#8a5a3a', .5, .5, .6, along='x'), None, rail='#e8b428', skirt='#2a2230')
    f.done()
    record_bins(K, 12, 104)
    sleeve_wall(K, 14, 104, 92, 150)
    listening_post(K, 132, who='townb')
    radio_booth(K, 164, 294, 212, top=74, on_air=True, who='tess')
    request_wall(K, 306, 346, 112, 148)
    reel_machine(K, 326)
    transmitter(K, 378)
    g = G('counter')
    g.box(X(418), X(484), -.60, 0, 0, .90, wood('#a8703c', rough=.45, along='z'))
    g.box(X(416), X(486), -.64, 0, .90, .95, wood('#8a5428', rough=.4))
    g.build()
    turntables(K, 451, .95)
    cassette_rack(K, 420, 482, 112, 146)
    radio_booth(K, 504, 626, 212, on_air=False, raid=True, name=None)


@_sheet(light=_lit(.36, 150, '#ffc98a', cool='#8a86d0'))
def sheet_noodle(K):
    f = _stage(K, paint('#c89a4c', .75, .15, .5, under='#8a5a34'), wood('#5a3426', .5, .5, .6, along='x'), paint('#8a2420', .35, .3, .5, coat=.2), 1.25, rail='#c8983c', skirt='#3a1a18')
    f.done()
    noodle_rack(K, 30)
    garlic(K, 12, 62, 100)
    rice_sacks(K, 82)
    hanging_ducks(K, 78, 142, 104)
    wok_range(K, 160, 250, cook='townb')
    g = G('counter')
    g.box(X(262), X(352), -.62, 0, 0, .88, paint('#8a2420', .35, .3, .5))
    g.box(X(260), X(354), -.66, 0, .88, .93, wood('#c89050', rough=.4))
    g.build()
    steamers(K, 292, .93)
    lucky(K, 340, .93, 'dumpling', name='lucky2')
    menu_strips(K, 262, 372, 72, 104)
    lucky_shelf(K, 404, 140)
    fish_tank(K, 404, .74)
    tea_cabinet(K, 474)
    menu_strips(K, 520, 624, 84, 112, name='tablet')
    fish_tank(K, 562, .70, kind='bright', w=1.2, h=.6, castle=False, name='tank2')
    lucky(K, 562, 1.40, 'snail', name='lucky3')
    person('towna', X(610), D(228), flip=True, dress=1)


@_sheet(light=_lit(.34, 135, '#ffc88a', cool='#8088c8'))
def sheet_books(K):
    f = _stage(K, paint('#5a6a4a', .8, .15, .5, under='#8a8a68'), wood('#6a4028', .5, .5, .6, along='x'), wood('#5a3422', rough=.45, along='z'), 1.0, rail='#6a4028', skirt='#2a1a18')
    f.done()
    bookcase(K, 10, 176, open_=(2,))
    earth_globe(K, 92, z=.52, r=.20)
    rolling_ladder(K, 44, rail=(8, 178))
    magazines(K, 184, 226)
    old_map(K, 190, 272, 88, 134)
    atlas_cat(K, 246)
    reading_corner(K, 316, 218)
    rare_books(K, 384)
    card_index(K, 414, 470)
    model_ship(K, 442, 1.27, y=200)
    earth_globe(K, 492, 208, name='globe2')
    bookcase(K, 512, 580, labels=('POETRY', 'TRUE LIES'), tags=('LENT TO N.',))
    book_piles(K, 584, 636)
    person('townb', X(560), D(230), flip=True, dress=1)


@_sheet(light=_lit(.42, 190, '#ffe0b4', cool='#90a8d0'))
def sheet_canteen(K):
    f = _stage(K, paint('#b8ac88', .7, .2, .6, under='#8a8a80'), checker('#8a5a4a', '#c8b898', .55, .4, '#6a5a50', .8), paint('#4a6a68', .45, .3, .6), 1.25, rail='#c8983c', skirt='#2a3030')
    f.done()
    tray_rack(K, 24)
    helmets(K, 6, 108, 100)
    time_clock(K, 82, 136)
    serving_line(K, 126, 268, 216)
    wall_clock(K, 196, 72, words='SOUP TIME', time=(12, 1))
    g = G('counter')
    g.box(X(284), X(346), -.62, 0, 0, .88, paint('#5a7a78', .4, .3, .5))
    g.box(X(282), X(348), -.66, 0, .88, .92, ss())
    g.build()
    coffee_urn(K, 300)
    strike_jar(K, 324)
    _mug = G('mugs')
    _mug_tree(_mug, X(338), -.3, .92)
    _mug.build()
    thermos_shelf(K, 280, 350, 122)
    union_board(K, 366, 478, 82, 146)
    helmets(K, 500, 624, 104, names=(('SAL', '#e8b428'), ('ELI', None), ('LENA', '#efe8da'), ('BIG MO', '#c8302e'), ('KIKI', '#6ab04a')), flower=2)
    thermos_shelf(K, 512, 620, 142, words='STILL MINE')
    note(K, 396, 178, "WASH YOUR HANDS,|THEY'VE BEEN IN|A FOUNDRY", 1.1, tape=True, pin=None)
    person('townb', X(446), D(228), dress=1)
    person('towna', X(556), D(230), flip=True)


@_sheet(light=_lit(.36, 150, '#ffdcb0', cool='#88a8d8'))
def sheet_signal(K):
    f = _stage(K, paint('#6a7a72', .6, .35, .6, under='#a89a80'), wood('#6a5a4c', .6, .5, .8, along='x'), wood('#5a4030', rough=.5, along='z'), 1.1, rail='#3a2a24', skirt='#241c1e')
    f.done()
    stove(K, 34)
    pigeon_holes(K, 72, 128, 112, 146, label='ORDERS')
    note(K, 100, 166, 'GONE FISHING|- R. PEREIRA', .95, d=-.06)
    track_diagram(K, 140, 330, 56, 110)
    lever_frame(K, 176, 262, 214)
    block_bells(K, 272, 326, 148)
    chart(K, 152, 136, w=.85)
    wall_clock(K, 354, 84)
    wall_phone(K, 352, 136, name='phone')
    breaker_panel(K, 398, 498, 104, 174, at=466)
    stove(K, 520, 224, top='chowder', socks=False, name='stove2')
    breaker_panel(K, 548, 634, 112, 172, thrown=True, name='breaker2')
    person('towna', X(446), D(232))


@_sheet(light=_lit(.20, 46, '#c8a0ff', cool='#6a5ae0', front=34))
def sheet_arcade(K):
    f = _stage(K, paint('#2c1e52', .8, .05, .3), carpet('#2c1c5a', '#d83a9a', .55), paint('#1c1238', .4, .1, .3), 1.1, rail='#4a2a8a', skirt='#140c28')
    f.done()
    starfield(K, 10, 630, 40, 128, name='twinkle')
    screen_wall(K, 12, 148)
    score_board(K, 44, 128, 66, 116)
    token_changer(K, 166)
    change_booth(K, 212)
    prize_shelves(K, 250, 388, 88, 136)
    g = G('counter')
    g.box(X(254), X(384), -.62, 0, 0, .88, paint('#4a2a9a', .35, .2, .3))
    g.box(X(252), X(386), -.66, 0, .88, .92, ss())
    g.build()
    popcorn(K, 282)
    popcorn(K, 352, words='NUTS', name=None)
    claw_machine(K, 412)
    photo_booth(K, 466)
    screen_wall(K, 504, 586, games=(3, 0, 2), name='games_b')
    for k, (kind, u, y, h) in enumerate((('planet', 178, 74, 1.2), ('rocket', 230, 76, 1.3), ('saucer', 420, 84, 1.1), ('comet', 470, 88, 1.0), ('joystick', 524, 100, .9), ('coin', 574, 98, .8))):
        neon_shape(K, kind, u, y, h, name=f'shape{k}')
    mobile(K, 316, 56)
    mobile(K, 612, 84, 'planet', .9, name='mobile2')
    note(K, 612, 142, 'SERVICE LOG|3: STICK|3: STICK|3: SPOON', .72)
    person('townc', X(604), D(228), flip=True, dress=2)
    person('towna', X(146), D(226), flip=True, dress=1)


@_sheet(light=_lit(.44, 170, '#fff2dc', cool='#a8c8f0'))
def sheet_pharmacy(K):
    f = _stage(K, paint('#c4d4cc', .6, .12, .4, under='#a8b8b0'), checker('#dfe6e2', '#a8bcb8', .55, .25, '#8a9894', .5), tiles('#dcebe4', .15, .15, '#9ab0a8', .15, .3, 0.), 1.25, rail='#2f5f50', skirt='#24443c')
    f.done()
    apothecary(K, 14, 190)
    show_globe(K, 38, 4.0)
    show_globe(K, 166, 4.0, c='#20c878', name='globe_green')
    salts_pyramid(K, 102, 4.0)
    penny_scale(K, 208)
    medic_corner(K, 246)
    remedy_sign(K, 246, 92, 0)
    eye_chart(K, 296, 100)
    green_cross(K, 296, 46)
    dispensary(K, 330, 430)
    remedy_sign(K, 346, 62, 1, .8)
    remedy_sign(K, 414, 62, 2, .8)
    show_globe(K, 380, 4.6, c='#3a90f0', top=0, name='globe_blue')
    soda_fountain(K, 470, 612)
    paper_spinner(K, 450)
    props.build('counter_pharmacy', X(380), D(262), {})
    person('townb', X(380), D(246), dress=1)
    person('towna', X(596), D(238), flip=True)
    magazines(K, 618, 638, wire=True, sign='')


@_sheet(light=_lit(.46, 175, '#ffdcac', cool='#8ab0d8', front=95))
def sheet_bait(K):
    f = _stage(K, wood('#6f8078', .5, .6, .6, along='z'), wood('#7a6650', .55, .5, .8, along='x'), wood('#54483a', rough=.55, along='z'), 1.3, rail='#3f3a30', skirt='#28241f')
    f.done()
    storm_window(K, 30, 128, 40, 106)
    outboard(K, 62)
    oilskins(K, 112)
    rod_rack(K, 142, 216, 22, 132)
    worm_fridge(K, 160)
    barometer(K, 244, 100)
    tide_table(K, 284, 84)
    net_drape(K, 308, 418, 20, 78)
    lure_board(K, 318, 408, 94, 136)
    g = G('shelf')
    g.box(X(316), X(412), -.40, 0, 1.02, 1.06, wood('#8a7450', .5, .5, .6))
    for a in (326, 398):
        g.prism([(-.30, 1.02), (0, .80), (0, 1.02)], X(a), X(a) + .04, iron())
    g.build()
    tackle_jars(K, 318, 384, 1.06)
    model_ship(K, 397, 1.06, w=.6)
    surprised_fish(K, 474, 54)
    bait_tanks(K, 428, 532)
    chowder_corner(K, 578)
    note(K, 268, 152, 'BACK IN 5 MIN|(5 FISH)', .9, tape=True, pin=None)
    person('townb', X(360), D(236), dress=2)
    person('townc', X(236), D(230), flip=True, dress=1)


@_sheet(foot=214., light=_lit(.40, 165, '#eefce8', cool='#a0c0c8', front=80))
def sheet_office(K):
    f = _stage(K, paint('#8a9a8c', .75, .3, .6, under='#b0b0a0'), checker('#9a9a88', '#86887a', .55, .5, '#6a6a60', .7), paint('#5f7068', .5, .3, .6), 1.15, rail='#4a544c', skirt='#2c322f', foot=214)
    f.done()
    plan_wall(K, 14, 154, 42, 128)
    tower_model(K, 84)
    floor_safe(K, 178)
    street_trophies(K, 166, 308, 62)
    key_wall(K, 206, 322, 92, 148)
    suggestion_box(K, 352, 146)
    golden_shovel(K, 380, 78)
    drafting_table(K, 414)
    blueprint_bin(K, 456)
    chart(K, 462, 122, ('RENT', 'KETTLE ST > DOUBLE', 'BRICK ROW > DOUBLE', 'MERCY > .00'), 1.7, .95)
    props.build('filing_cabinet', X(492), D(226), {})
    g = G('side table')
    g.box(X(508), X(552), -.62, 0, .74, .80, wood('#7a5a40'))
    for a in (509, 549):
        g.box(X(a), X(a) + .06, -.60, -.04, 0, .74, wood('#6a4a34'))
    g.build()
    in_tray(K, 524)
    note(K, 530, 128, 'WATER THE PLANT|(NOT IN BUDGET)', 1.15, tape=True, pin=None)
    dying_plant(K, 580)
    wall_clock(K, 580, 86, words='TIME IS RENT', time=(5, 1))
    person('townc', X(290), D(238), dress=1)
    person('towna', X(616), D(240), flip=True, dress=2)
