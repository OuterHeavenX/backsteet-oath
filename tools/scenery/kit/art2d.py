"""Flat pictures drawn with Pillow for use on walls and things: posters, notices, menus, graffiti, painted adverts, stains,
record sleeves, book covers, newspapers. Every function returns the path of a PNG and draws it only once.

All brands and names are invented for Bellwether, 1988. Text sizes are in texels of the picture; a poster of 200 x 280
texels shown 0.42 m wide is about 12 units wide in the game, so only big words can be read: that is right for scenery.
"""
import hashlib
import inspect
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from scn.core import CACHE
from scn.geo import font_path

DIR = os.path.join(CACHE, 'art')
os.makedirs(DIR, exist_ok=True)
INK, CREAM, RED, YEL, BLU, GRN, PNK = '#1c1420', '#efe8da', '#c8302e', '#e8c24a', '#28406a', '#2f6a4c', '#e84a7a'


def cached(f):
    """draws a picture once; it is drawn again when its arguments or the lines of the function change"""
    code = hashlib.md5(inspect.getsource(f).encode()).hexdigest()

    def g(*a, **k):
        key = hashlib.md5(repr((f.__name__, a, sorted(k.items()), _VERSION, code)).encode()).hexdigest()[:12]
        p = os.path.join(DIR, f'{f.__name__}_{key}.png')
        if not os.path.exists(p):
            im = f(*a, **k)
            im.save(p + f'.{os.getpid()}', 'PNG')
            os.replace(p + f'.{os.getpid()}', p)
        return p
    g.__doc__, g.__name__ = f.__doc__, f.__name__
    return g


_VERSION = 1


def font(name, size):
    return ImageFont.truetype(font_path(name), int(size))


def fit(d, t, name, w, size):
    """largest size up to `size` at which t is at most w wide"""
    f = font(name, size)
    while d.textlength(t, font=f) > w and size > 6:
        size -= max(1, size * .06)
        f = font(name, size)
    return f


def line(d, t, name, size, y, c, w, x=None, align='c'):
    f = fit(d, t, name, w * .92, size)
    tw = d.textlength(t, font=f)
    xx = (w - tw) / 2 if x is None else x if align == 'l' else x - tw
    d.text((xx, y), t, font=f, fill=c)


# ---------------------------------------------------------------------------------------------- little drawings for posters
def _pic(d, kind, x0, y0, x1, y1, c, c2):
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    m = min(w, h)
    if kind == 'cat':
        d.ellipse((cx - m * .35, cy - m * .2, cx + m * .35, cy + m * .45), fill=c)
        for s in (-1, 1):
            d.polygon([(cx + s * m * .33, cy), (cx + s * m * .30, cy - m * .45), (cx + s * m * .05, cy - m * .16)], fill=c)
            d.ellipse((cx + s * m * .15 - m * .05, cy + m * .02, cx + s * m * .15 + m * .05, cy + m * .14), fill=c2)
    elif kind == 'fist':
        d.rounded_rectangle((cx - m * .28, cy - m * .3, cx + m * .28, cy + m * .2), m * .1, fill=c)
        for k in range(4):
            d.rounded_rectangle((cx - m * .28 + k * m * .14, cy - m * .4, cx - m * .16 + k * m * .14, cy - m * .02), m * .05, fill=c, outline=c2, width=2)
        d.rectangle((cx - m * .17, cy + m * .2, cx + m * .17, cy + m * .5), fill=c)
    elif kind == 'star':
        d.polygon([(cx + m * (.48 if k % 2 == 0 else .2) * math.sin(k * math.pi / 5), cy - m * (.48 if k % 2 == 0 else .2) * math.cos(k * math.pi / 5)) for k in range(10)], fill=c)
    elif kind == 'mic':
        d.ellipse((cx - m * .18, cy - m * .48, cx + m * .18, cy - m * .10), fill=c)
        for k in range(3):
            d.line((cx - m * .17, cy - m * .40 + k * m * .1, cx + m * .17, cy - m * .40 + k * m * .1), fill=c2, width=2)
        d.polygon([(cx - m * .12, cy - m * .08), (cx + m * .12, cy - m * .08), (cx + m * .05, cy + m * .48), (cx - m * .05, cy + m * .48)], fill=c)
    elif kind == 'record':
        d.ellipse((cx - m * .45, cy - m * .45, cx + m * .45, cy + m * .45), fill=c)
        for k in (.38, .31, .24):
            d.ellipse((cx - m * k, cy - m * k, cx + m * k, cy + m * k), outline=c2, width=1)
        d.ellipse((cx - m * .14, cy - m * .14, cx + m * .14, cy + m * .14), fill=c2)
    elif kind == 'boat':
        d.polygon([(cx - m * .45, cy + m * .1), (cx + m * .45, cy + m * .1), (cx + m * .3, cy + m * .32), (cx - m * .3, cy + m * .32)], fill=c)
        d.polygon([(cx - m * .02, cy - m * .45), (cx - m * .02, cy + m * .05), (cx - m * .35, cy + m * .05)], fill=c)
        d.polygon([(cx + m * .04, cy - m * .35), (cx + m * .04, cy + m * .05), (cx + m * .3, cy + m * .05)], fill=c2)
    elif kind == 'face':
        d.ellipse((cx - m * .2, cy - m * .42, cx + m * .2, cy + m * .06), fill=c)
        d.pieslice((cx - m * .42, cy + m * .08, cx + m * .42, cy + m * .9), 180, 360, fill=c)
        d.pieslice((cx - m * .24, cy - m * .48, cx + m * .24, cy - m * .02), 180, 360, fill=c2)
    elif kind == 'house':
        d.polygon([(cx - m * .45, cy), (cx, cy - m * .42), (cx + m * .45, cy)], fill=c)
        d.rectangle((cx - m * .34, cy, cx + m * .34, cy + m * .4), fill=c)
        d.rectangle((cx - m * .08, cy + m * .12, cx + m * .08, cy + m * .4), fill=c2)
    elif kind == 'skyline':
        r = random.Random(3)
        x = x0
        while x < x1:
            ww = r.uniform(.05, .13) * w
            d.rectangle((x, y1 - r.uniform(.3, .95) * h, x + ww, y1), fill=r.choice([c, c2]))
            x += ww
    elif kind == 'wheel':
        d.ellipse((cx - m * .42, cy - m * .46, cx + m * .42, cy + m * .38), outline=c, width=4)
        for k in range(8):
            a = k * math.pi / 4
            d.line((cx, cy - m * .04, cx + m * .42 * math.cos(a), cy - m * .04 + m * .42 * math.sin(a)), fill=c, width=2)
            d.ellipse((cx + m * .42 * math.cos(a) - 6, cy - m * .04 + m * .42 * math.sin(a) - 6, cx + m * .42 * math.cos(a) + 6, cy - m * .04 + m * .42 * math.sin(a) + 6), fill=c2)
        d.line((cx, cy, cx - m * .25, cy + m * .5), fill=c, width=4)
        d.line((cx, cy, cx + m * .25, cy + m * .5), fill=c, width=4)
    elif kind == 'burst':
        for k in range(20):
            a, b = k * math.pi / 10, (k + .5) * math.pi / 10
            d.polygon([(cx, cy), (cx + w * math.cos(a), cy + w * math.sin(a)), (cx + w * math.cos(b), cy + w * math.sin(b))], fill=c)
    elif kind == 'cup':
        d.polygon([(cx - m * .3, cy - m * .1), (cx + m * .3, cy - m * .1), (cx + m * .2, cy + m * .35), (cx - m * .2, cy + m * .35)], fill=c)
        d.arc((cx + m * .18, cy - m * .04, cx + m * .45, cy + m * .22), 270, 90, fill=c, width=5)
        for k in (-1, 0, 1):
            d.arc((cx + k * m * .15 - 8, cy - m * .42, cx + k * m * .15 + 8, cy - m * .16), 90, 270, fill=c2, width=3)
    elif kind == 'pie':
        d.pieslice((cx - m * .45, cy - m * .35, cx + m * .45, cy + m * .35), 0, 320, fill=c)
        d.pieslice((cx - m * .36, cy - m * .26, cx + m * .36, cy + m * .26), 0, 320, fill=c2)
    elif kind == 'car':
        d.rounded_rectangle((cx - m * .48, cy - m * .05, cx + m * .48, cy + m * .2), 8, fill=c)
        d.polygon([(cx - m * .28, cy - m * .05), (cx - m * .18, cy - m * .25), (cx + m * .15, cy - m * .25), (cx + m * .28, cy - m * .05)], fill=c2)
        for s in (-1, 1):
            d.ellipse((cx + s * m * .28 - m * .1, cy + m * .1, cx + s * m * .28 + m * .1, cy + m * .3), fill=INK)


POSTERS = {        # name: (background, picture, colours, lines (text, font, size, y, colour))
    'gig': ('#e8c24a', None, None, [('LIVE!', 'AlfaSlabOne-Regular.ttf', 58, 14, INK), ('THE', 'BebasNeue-Regular.ttf', 26, 92, INK), ('STATIC', 'AlfaSlabOne-Regular.ttf', 44, 116, RED), ('SPARROWS', 'BebasNeue-Regular.ttf', 44, 170, INK), ('FRI  9 PM  $3', 'BebasNeue-Regular.ttf', 28, 232, INK)]),
    'lostcat': (CREAM, ('cat', 40, 62, 160, 182), ('#4a4048', CREAM), [('LOST CAT', 'AlfaSlabOne-Regular.ttf', 34, 14, INK), ('REWARD: PIE', 'BebasNeue-Regular.ttf', 30, 190, RED), ('KETTLE 4-1188', 'BebasNeue-Regular.ttf', 26, 228, INK)]),
    'rooms': ('#c8d8e0', ('house', 50, 120, 150, 230), (BLU, '#c8d8e0'), [('ROOMS', 'AlfaSlabOne-Regular.ttf', 46, 14, BLU), ('TO LET', 'BebasNeue-Regular.ttf', 42, 72, BLU), ('SEE SUPER', 'BebasNeue-Regular.ttf', 30, 240, INK)]),
    'missing': (CREAM, ('face', 50, 62, 150, 172), ('#5a5058', '#2a2430'), [('MISSING', 'AlfaSlabOne-Regular.ttf', 38, 12, RED), ('ELI MERCER', 'BebasNeue-Regular.ttf', 40, 182, INK), ('ASK FOR MARA', 'BebasNeue-Regular.ttf', 26, 228, INK)]),
    'fight': ('#c8302e', ('fist', 40, 70, 160, 190), (CREAM, '#c8302e'), [('FIGHT', 'AlfaSlabOne-Regular.ttf', 54, 6, CREAM), ('NIGHT', 'AlfaSlabOne-Regular.ttf', 46, 188, CREAM), ('SAT  $5', 'BebasNeue-Regular.ttf', 28, 242, YEL)]),
    'dance': ('#3a2a5a', ('record', 45, 74, 155, 184), ('#120c1c', PNK), [('DANCE', 'Shrikhand-Regular.ttf', 52, 8, '#5ae0e0'), ('TILL LATE', 'BebasNeue-Regular.ttf', 38, 192, YEL), ('LADIES FREE', 'BebasNeue-Regular.ttf', 26, 238, CREAM)]),
    'radio': ('#1e2a4a', ('mic', 50, 78, 150, 196), (YEL, '#1e2a4a'), [('1620 AM', 'AlfaSlabOne-Regular.ttf', 44, 14, CREAM), ('MIDNIGHT', 'BebasNeue-Regular.ttf', 40, 198, PNK), ('TO THREE', 'BebasNeue-Regular.ttf', 30, 240, CREAM)]),
    'vote': ('#2a4a8a', ('star', 60, 70, 140, 150), (CREAM, RED), [('VOTE', 'AlfaSlabOne-Regular.ttf', 60, 4, CREAM), ('HALLORAN', 'BebasNeue-Regular.ttf', 48, 160, CREAM), ('FOR WARD 9', 'BebasNeue-Regular.ttf', 32, 220, YEL)]),
    'canal': ('#2a7a80', ('boat', 40, 70, 160, 190), (CREAM, YEL), [('CANAL', 'Lobster-Regular.ttf', 58, 6, CREAM), ('FISH FRY', 'BebasNeue-Regular.ttf', 44, 192, CREAM), ('SUNDAY NOON', 'BebasNeue-Regular.ttf', 26, 242, YEL)]),
    'union': ('#e8dcc0', ('fist', 50, 80, 150, 190), (RED, '#e8dcc0'), [('LOCAL 88', 'AlfaSlabOne-Regular.ttf', 40, 12, RED), ('MEETING', 'BebasNeue-Regular.ttf', 46, 190, INK), ('THURS 7 PM', 'BebasNeue-Regular.ttf', 28, 240, INK)]),
    'fair': ('#f0a050', ('wheel', 38, 50, 162, 174), (INK, RED), [('BOARDWALK', 'Shrikhand-Regular.ttf', 34, 4, RED), ('FAIR', 'AlfaSlabOne-Regular.ttf', 52, 168, INK), ("SUMMER '79", 'BebasNeue-Regular.ttf', 40, 231, RED)]),
    'greyline': ('#d8dce0', ('skyline', 0, 110, 200, 210), ('#5a6472', '#8a96a4'), [('A NEW', 'PoiretOne-Regular.ttf', 40, 14, '#2a3440'), ('BELLWETHER', 'BebasNeue-Regular.ttf', 44, 58, '#2a3440'), ('GREYLINE', 'BebasNeue-Regular.ttf', 40, 220, '#2a3440')]),
    'coffee': ('#6a3a28', ('cup', 50, 80, 150, 180), (CREAM, '#e8b880'), [('HOT', 'AlfaSlabOne-Regular.ttf', 58, 6, CREAM), ('COFFEE', 'AlfaSlabOne-Regular.ttf', 42, 186, YEL), ('25 CENTS', 'BebasNeue-Regular.ttf', 28, 240, CREAM)]),
    'pie': ('#e8dcc0', ('pie', 40, 70, 160, 180), ('#a8622e', RED), [('PIE!', 'Shrikhand-Regular.ttf', 62, 0, RED), ('BAKED DAILY', 'BebasNeue-Regular.ttf', 36, 188, INK), ('1.25', 'AlfaSlabOne-Regular.ttf', 36, 228, INK)]),
    'notice': (CREAM, None, None, [('NOTICE', 'AlfaSlabOne-Regular.ttf', 44, 14, RED), ('THIS BUILDING', 'BebasNeue-Regular.ttf', 30, 84, INK), ('IS CONDEMNED', 'BebasNeue-Regular.ttf', 30, 118, INK), ('BY ORDER', 'BebasNeue-Regular.ttf', 28, 172, INK), ('CITY OF BELLWETHER', 'BebasNeue-Regular.ttf', 22, 226, INK)]),
    'sale': (YEL, ('burst', 0, 0, 200, 280), ('#f0d878', YEL), [('SALE', 'AlfaSlabOne-Regular.ttf', 64, 60, RED), ('EVERYTHING', 'BebasNeue-Regular.ttf', 42, 140, INK), ('MUST GO', 'BebasNeue-Regular.ttf', 42, 184, INK)]),
    'karate': (CREAM, ('fist', 45, 90, 155, 200), (INK, RED), [('SELF', 'BebasNeue-Regular.ttf', 48, 6, RED), ('DEFENSE', 'BebasNeue-Regular.ttf', 48, 48, RED), ('REC CENTER', 'BebasNeue-Regular.ttf', 34, 226, INK)]),
    'movie': ('#201430', ('car', 20, 90, 180, 210), (RED, '#5ae0e0'), [('NIGHT', 'Monoton-Regular.ttf', 50, 6, PNK), ('DRIVERS II', 'BebasNeue-Regular.ttf', 46, 196, '#5ae0e0'), ('NOW SHOWING', 'BebasNeue-Regular.ttf', 24, 246, CREAM)]),
}


def poster(name, w=200, h=280):
    """one of POSTERS by name"""
    return _poster(name, POSTERS[name], w, h)


@cached
def _poster(name, row, w, h):
    bg, pic, pc, lines = row
    im = Image.new('RGBA', (200, 280), bg)
    d = ImageDraw.Draw(im)
    if pic:
        _pic(d, pic[0], *pic[1:], *pc)
    for t, f, s, y, c in lines:
        line(d, t, f, s, y, c, 200)
    d.rectangle((3, 3, 196, 276), outline=INK if sum(Image.new('RGB', (1, 1), bg).getpixel((0, 0))) > 380 else CREAM, width=2)
    r = random.Random(name)
    for _ in range(3):                                      # creases
        x = r.randrange(20, 180)
        d.line((x, 0, x + r.randrange(-30, 30), 280), fill=(255, 255, 255, 40), width=1)
    return im if (w, h) == (200, 280) else im.resize((w, h), Image.LANCZOS)


@cached
def bill(lines, bg=CREAM, w=200, h=280, border=INK, pic=None, pc=(INK, RED)):
    """your own poster: lines = ((text, font file, size, y, colour), ...); pic = (kind, x0, y0, x1, y1) with kind from _pic"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if pic:
        _pic(d, pic[0], *pic[1:], *pc)
    for t, f, s, y, c in lines:
        line(d, t, f, s, y, c, w)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=2)
    return im


@cached
def label(t, bg='#f4efe4', fg=RED, font_='BebasNeue-Regular.ttf', w=240, h=100, border=True):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    f = fit(d, t, font_, w * .86, h * .9)
    b = d.textbbox((0, 0), t, font=f)
    d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), t, font=f, fill=fg)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=fg, width=4)
    return im


@cached
def board(rows, bg='#2c2430', head='#ffcf6a', fg='#e8dcc8', w=300, h=200, font_='BebasNeue-Regular.ttf'):
    """menu or price board: rows = ('HEADING', 'EGGS 1.95', ...); a row with a number at the end is set in two columns"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    k = h / (len(rows) + .6)
    for i, t in enumerate(rows):
        c = head if i == 0 else fg
        f = font(font_, k * (.95 if i == 0 else .8))
        p = t.rsplit(' ', 1)
        y = k * (i + .25)
        if i and len(p) == 2 and p[1].replace('.', '').isdigit():
            d.text((w * .07, y), p[0], font=f, fill=c)
            d.text((w * .93 - d.textlength(p[1], font=f), y), p[1], font=f, fill=c)
        else:
            d.text(((w - d.textlength(t, font=f)) / 2 if i == 0 else w * .07, y), t, font=f, fill=c)
    d.rectangle((2, 2, w - 3, h - 3), outline=head, width=2)
    return im


def _rough(mask, seed, scale=3, lo=60, hi=170):
    """eats holes into a mask so paint looks worn"""
    r = random.Random(seed)
    n = Image.new('L', (max(2, mask.width // scale), max(2, mask.height // scale)))
    n.putdata([r.randrange(256) for _ in range(n.width * n.height)])
    n = n.resize(mask.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(scale * .8))
    n = n.point(lambda v: 0 if v < lo else 255 if v > hi else int((v - lo) * 255 / (hi - lo)))
    return ImageChops.multiply(mask, n)


@cached
def graffiti(t, style='tag', colors=('#5ae0e0', '#e84a7a', '#1c1420'), seed=0):
    """tag: quick marker line; throw: fat bubble letters with outline and shine; stencil; roller: big plain letters"""
    r = random.Random(repr((t, style, seed)))
    f = {'tag': r.choice(['RockSalt-Regular.ttf', 'SedgwickAveDisplay-Regular.ttf', 'PermanentMarker-Regular.ttf']), 'throw': r.choice(['Shrikhand-Regular.ttf', 'BowlbyOne-Regular.ttf']),
         'stencil': 'StardosStencil-Bold.ttf', 'roller': 'PermanentMarker-Regular.ttf'}[style]
    s = 110
    fo = font(f, s)
    pad = 46
    probe = ImageDraw.Draw(Image.new('L', (4, 4)))
    w = int(sum(probe.textlength(c, font=fo) for c in t) + pad * 2 + 30)
    h = int(s * 1.7 + pad)
    m = Image.new('L', (w, h), 0)
    x = pad
    for c in t:                                             # every letter jumps and turns a little
        g = Image.new('L', (s * 2, h), 0)
        ImageDraw.Draw(g).text((s * .4, pad * .55 + r.randrange(-6, 7)), c, font=fo, fill=255)
        g = g.rotate(r.uniform(-7, 7) if style in ('tag', 'throw') else 0, Image.BICUBIC, center=(s * .7, h / 2))
        m.paste(255, (int(x - s * .4), 0), g)
        x += probe.textlength(c, font=fo) * (.86 if style == 'throw' else .97)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if style == 'throw':
        out = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.2))
        sh = ImageChops.offset(out, 10, 12)
        im.paste(colors[2], (0, 0), sh)
        im.paste(colors[2], (0, 0), out)
        body = Image.new('RGBA', (w, h), colors[0])
        grad = Image.linear_gradient('L').resize((w, h))
        body.paste(colors[1], (0, 0), grad)
        im.paste(body, (0, 0), m.filter(ImageFilter.MaxFilter(3)))
        shine = ImageChops.subtract(m, ImageChops.offset(m, 5, 7))
        im.paste('#ffffff', (0, 0), shine.point(lambda v: int(v * .55)))
    else:
        im.paste(colors[0], (0, 0), _rough(m, repr((t, seed)), 3, 30, 110))
    d = ImageDraw.Draw(im)
    if style in ('tag', 'roller'):
        for _ in range(r.randrange(2, 6)):                  # runs of wet paint
            for _try in range(20):
                xx, yy = r.randrange(pad, w - pad), r.randrange(h // 3, int(h * .72))
                if m.getpixel((xx, yy)) > 200:
                    d.line((xx, yy, xx, yy + r.randrange(14, 46)), fill=colors[0], width=3)
                    break
    if style == 'tag' and r.random() < .6:
        d.line((pad, h * .82, w - pad, h * .74), fill=colors[0], width=6)
    return im


@cached
def mural(t1, t2='', fonts=('Rye-Regular.ttf', 'BebasNeue-Regular.ttf'), colors=('#e8dcc0', '#c84a3a'), bg=None, w=700, h=360, pic=None, wear=.5, t3=''):
    """painted wall advert, half gone: big words, a smaller line, maybe a picture on the right"""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    ww = w if not pic else w * .66
    line(d, t1, fonts[0], h * .42, h * .08, colors[0], ww)
    if t2:
        line(d, t2, fonts[1], h * .26, h * .50, colors[1], ww)
    if t3:
        line(d, t3, fonts[1], h * .16, h * .78, colors[0], ww)
    if pic:
        _pic(d, pic, w * .66, h * .12, w * .97, h * .88, colors[1], colors[0])
    a = _rough(m.getchannel('A'), t1, 7, int(40 + 90 * wear), int(130 + 100 * wear))
    im = m.copy()
    im.putalpha(a.point(lambda v: int(v * .86)))
    return im


@cached
def stain(i=0, kind='drip'):
    """dirt that has run down a wall: drip, rust, soot, moss, damp"""
    r = random.Random(repr((i, kind)))
    c = dict(drip='#2a2028', rust='#8a4a24', soot='#140f18', moss='#3a5a30', damp='#241c2a')[kind]
    im = Image.new('L', (128, 256), 0)
    d = ImageDraw.Draw(im)
    if kind == 'damp':
        for _ in range(16):
            x, y, q = r.uniform(20, 108), r.uniform(120, 256), r.uniform(14, 40)
            d.ellipse((x - q, y - q, x + q, y + q), fill=90)
    else:
        for _ in range(r.randrange(5, 11)):
            x, w, h = r.gauss(64, 22), r.uniform(1.5, 7), r.uniform(60, 240)
            for k in range(24):
                t = k / 24
                d.line((x, h * t, x + r.uniform(-1, 1), h * (t + .05)), fill=int(150 * (1 - t) ** 1.2), width=max(1, int(w * (1 - t * .6))))
    im = im.filter(ImageFilter.GaussianBlur(3))
    out = Image.new('RGBA', im.size, c)
    out.putalpha(im)
    return out


@cached
def splat(i=0, color='#2a2430', w=200, h=200):
    """spilt liquid, oil or paint on the ground"""
    r = random.Random(i * 7 + 1)
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    for _ in range(9):
        x, y, q = r.gauss(w / 2, w * .1), r.gauss(h / 2, h * .1), r.uniform(.08, .2) * w
        d.ellipse((x - q, y - q, x + q, y + q), fill=255)
    for _ in range(14):
        a, q, s = r.uniform(0, 6.28), r.uniform(.25, .46) * w, r.uniform(1, 6)
        x, y = w / 2 + q * math.cos(a), h / 2 + q * math.sin(a)
        d.ellipse((x - s, y - s, x + s, y + s), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 0 if v < 100 else 255 if v > 150 else int((v - 100) * 5.1)).filter(ImageFilter.GaussianBlur(1))
    out = Image.new('RGBA', (w, h), color)
    out.putalpha(im)
    return out


@cached
def chalk(kind='hopscotch', color='#e8e4f0'):
    """children's chalk on the pavement: hopscotch, sun, heart, cat, arrow"""
    im = Image.new('L', (420, 200), 0)
    d = ImageDraw.Draw(im)
    if kind == 'hopscotch':
        x, n = 10, 1
        for c in (1, 1, 2, 1, 2, 1):
            for k in range(c):
                y0 = 60 + (k * 60 - 30 if c == 2 else 0)
                d.rectangle((x, y0, x + 58, y0 + 58), outline=255, width=4)
                d.text((x + 20, y0 + 8), str(n), font=font('PermanentMarker-Regular.ttf', 34), fill=255)
                n += 1
            x += 60
        d.arc((x - 30, 55, x + 40, 125), 270, 90, fill=255, width=4)
    elif kind == 'heart':
        d.arc((130, 40, 210, 120), 170, 360, fill=255, width=6)
        d.arc((205, 40, 285, 120), 180, 370, fill=255, width=6)
        d.line((133, 92, 207, 170, 283, 92), fill=255, width=6)
    elif kind == 'sun':
        d.ellipse((160, 55, 250, 145), outline=255, width=6)
        for k in range(12):
            a = k * math.pi / 6
            d.line((205 + 56 * math.cos(a), 100 + 56 * math.sin(a), 205 + 84 * math.cos(a), 100 + 84 * math.sin(a)), fill=255, width=6)
    else:
        d.line((60, 100, 330, 100), fill=255, width=8)
        d.line((270, 50, 340, 100, 270, 150), fill=255, width=8)
    out = Image.new('RGBA', im.size, color)
    out.putalpha(_rough(im, kind, 3, 40, 150).point(lambda v: int(v * .8)))
    return out


@cached
def sleeve(i=0, s=96):
    """record sleeve"""
    r = random.Random(i * 13 + 5)
    im = Image.new('RGBA', (96, 96), r.choice(['#e84a5a', '#3a9ac8', '#f0c040', '#2a2438', '#e8e0d0', '#e07a30', '#5ab08a', '#b04a9a']))
    d = ImageDraw.Draw(im)
    k, c = r.randrange(7), [r.choice(['#ffffff', '#1c1828', '#f0c040', '#e84a5a', '#3ac8c0', '#f080b0']) for _ in range(3)]
    if k == 0:
        for j in range(5):
            d.rectangle((0, 12 + j * 18, 96, 20 + j * 18), fill=c[j % 3])
    elif k == 1:
        d.ellipse((18, 18, 78, 78), fill=c[0])
        d.ellipse((34, 34, 62, 62), fill=c[1])
    elif k == 2:
        d.polygon([(0, 96), (96, 0), (96, 96)], fill=c[0])
        d.ellipse((12, 12, 44, 44), fill=c[1])
    elif k == 3:
        _pic(d, 'face', 10, 10, 86, 96, c[0], c[1])
    elif k == 4:
        for j in range(5):
            d.arc((8 + j * 8, 8 + j * 8, 88 - j * 8, 88 - j * 8), 0, 300, fill=c[j % 3], width=4)
    elif k == 5:
        _pic(d, 'skyline', 0, 30, 96, 96, c[0], c[1])
    else:
        _pic(d, 'star', 14, 14, 82, 82, c[0], c[1])
    if r.random() < .6:
        d.rectangle((0, 4, 96, 16), fill=c[2])
    d.rectangle((0, 0, 95, 95), outline=INK, width=3)
    return im.resize((s, s), Image.LANCZOS) if s != 96 else im


@cached
def cover(i=0, title=None):
    """paperback or magazine cover"""
    r = random.Random(i * 31 + 3)
    im = Image.new('RGBA', (90, 128), r.choice(['#a8302e', '#2a4a6a', '#e8d8b0', '#2f5a4a', '#5a3a6a', '#e0a040', '#1e1a2a', '#d8d0c8']))
    d = ImageDraw.Draw(im)
    c = [r.choice([CREAM, YEL, RED, '#5ae0e0', INK]) for _ in range(2)]
    _pic(d, r.choice(['face', 'star', 'house', 'boat', 'skyline', 'fist', 'car', 'cat']), 10, 40, 80, 118, c[0], c[1])
    line(d, title or r.choice(['NIGHT', 'THE KEY', 'HARBOR', 'LAST BUS', 'RED TIDE', 'COLD', 'OATH', 'WIDOW', 'STATIC']), 'BebasNeue-Regular.ttf', 34, 4, CREAM, 90)
    d.rectangle((0, 0, 89, 127), outline=INK, width=2)
    return im


@cached
def newspaper(head='RATS TAKE THE TOWN', name='THE BELLWETHER POST', w=220, h=300):
    im = Image.new('RGBA', (w, h), '#d8d0bc')
    d = ImageDraw.Draw(im)
    line(d, name, 'AbrilFatface-Regular.ttf', 26, 6, INK, w)
    d.line((8, 38, w - 8, 38), fill=INK, width=2)
    line(d, head, 'BebasNeue-Regular.ttf', 46, 42, INK, w)
    d.rectangle((12, 96, w * .55, 190), fill='#8a8078')
    r = random.Random(head)
    for y in range(98, h - 10, 7):
        for x0, x1 in ((w * .6, w - 10), (12, w * .55)):
            if x0 == 12 and y < 196:
                continue
            d.line((x0, y, x1 - r.randrange(0, 30), y), fill='#6a625c', width=2)
    return im


@cached
def street(name, bg='#1e5a48', fg='#f0ece0', w=360, h=80):
    """street name plate"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    f = fit(d, name, 'BebasNeue-Regular.ttf', w * .86, h * .92)
    b = d.textbbox((0, 0), name, font=f)
    d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), name, font=f, fill=fg)
    d.rounded_rectangle((4, 4, w - 5, h - 5), 8, outline=fg, width=4)
    return im


@cached
def roadword(t, color='#d8c49a', font_='BebasNeue-Regular.ttf'):
    """big worn letters for the road"""
    f = font(font_, 150)
    d0 = ImageDraw.Draw(Image.new('L', (4, 4)))
    b = d0.textbbox((0, 0), t, font=f)
    w, h = b[2] - b[0] + 12, b[3] - b[1] + 12
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((6 - b[0], 6 - b[1]), t, font=f, fill=255)
    out = Image.new('RGBA', (w, h), color)
    out.putalpha(_rough(m, t, 4, 30, 120).point(lambda v: int(v * .85)))
    return out


def photo(path):
    """any ready picture in the repo (a character portrait, a map)"""
    return path
