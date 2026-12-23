"""Market Gate, where the canal market begins.

The one picture: a cast-iron arch as high as the picture, CANAL MARKET in gold on its curve, the market's honest scales hanging
in it (a fish against an apple, they never quite agree) and behind it water, a barge and painted gables. Under it Kiki's wall.
The light: a high warm sun from the upper left in clean sea air; gold stone, teal iron, coral, ochre and sage fronts.

Left to right, and what the walls tell:
* PELL & SONS, ship chandlers since 1888. The sons went to sea, somebody struck them out and painted DAUGHTERS. Teddy's news kiosk
  leans on the wall (HELP YOURSELF), a small white greyline notice announces a survey and has been answered by hand.
* The arch: the courier board with its bell, the flood mark of 1953, OPEN SIX TILL THE FISH IS GONE, and the wall itself, tagged or done.
* Fong's Noodles: ducks (one of them rubber), steam, a calendar of 1988. Upstairs a sofa is on its way in through a window that is
  narrower than the sofa. A gull has taken a seat.
* Stalls, four trades to a row, no two alike, the canal in the gaps.
* Hollis Books: the shop cat asleep between the books, 3 FOR 1.00, CLOSED WEDNESDAYS because Wednesdays are for reading; upstairs the
  books have eaten one window.

Quarter past one at night (mood `night`): the stalls are roped down to their knees and the canal shows, stripe beside stripe. What is awake: the shop
cat between the books, with two green eyes; the man who came in for five minutes in spring, still reading under the green lamp; one window over
Fong's with a radio on its sill. Fong's shutters are down, but the broth simmers till six and shines out under one of them."""
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from district import canal_market
from kit import art2d
from kit import shopfit as sf
from kit import skyport as sp
from kit import street as st
from kit import water as wt
from kit.arch import *
from scn.all import *
from mathutils import Matrix

PREVIEW = ['nico', 'dogs_brawler', 'townb', 'dogs_heavy', 'tess', 'kiki']
WALL = (244, 496, 154, 219)                          # what Kiki's wall and the paint pots at its foot cover
STATES = dict(
    mural_tagged=dict(region=WALL, unless='quest:mural=done'),
    mural_done=dict(region=WALL, requires='quest:mural=done'),
    eli_gone_a=dict(region=(9, 29, 162, 194), requires='boss_rook'),
    eli_gone_b=dict(region=(1086, 1107, 162, 196), requires='boss_rook'),
)
MOODS = dict(night=dict(requires='night'))
GOLD, CREAM, INK, TEAL = '#f0c050', '#f4ead4', '#1c1a22', '#1f6a68'
BOLD, SLAB, RYE, HAND, CAPS = 'BowlbyOne-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf', 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf'




def SHADE(K):
    """the houses across the street lay their gables on the near half of the ground; the fronts stay in the sun. A ground line y counts as 214 + 5.6 (y - 214)"""
    F = lambda y: 214 + 5.6 * (y - 214)
    L, u = [], -700
    for w, eave, top, kind in ((230, 336, 312, 'bell'), (170, 330, 304, 'step'), (200, 340, 314, 'spout'), (60, 420, 420, 'gap'), (210, 332, 306, 'neck'), (180, 338, 316, 'step'), (240, 330, 310, 'bell'), (70, 420, 420, 'gap'),
                               (190, 334, 304, 'spout'), (220, 340, 314, 'neck'), (170, 328, 306, 'step'), (230, 336, 312, 'bell'), (60, 420, 420, 'gap'), (210, 334, 308, 'spout'), (200, 340, 316, 'neck'), (260, 332, 308, 'step')):
        c, e, t = u + w / 2, F(eave), F(top)
        P = SHAPES.get(kind, [(1, 0), (0, 0)])
        L += [(c - a * w / 2 + .02 * i, e + (t - e) * k) for i, (a, k) in enumerate(P)] + [(c + a * w / 2 - .02 * i, e + (t - e) * k) for i, (a, k) in reversed(list(enumerate(P[:-1])))]
        u += w
    return L


# ================================================================================================= pictures
def _tx(d, t, font_, size, x, y, c, w=None, anchor='mm'):
    f = art2d.fit(d, t, font_, w, size) if w else art2d.font(font_, size)
    d.text((x, y), t, font=f, fill=c, anchor=anchor)


@art2d.cached
def note(rows, bg='#f4efe4', w=200, h=140, border=None):
    """a plain sign: rows = (text, font, size, line, colour)"""
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((5, 5, w - 6, h - 6), outline=border, width=4)
    for t, f, s, y, c in rows:
        _tx(d, t, f, s, w / 2, y, c, w - 22)
    return im


@art2d.cached
def pell(w=1760, h=230):
    """the painted band on the warehouse: SONS struck out by a careful hand, DAUGHTERS added"""
    im = Image.new('RGBA', (w, h), '#ece0c4')
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 11, h - 11), outline='#24505a', width=8)
    d.text((60, 104), 'PELL &', font=art2d.font(SLAB, 128), fill='#24505a', anchor='lm')
    d.text((590, 104), 'SONS', font=art2d.font(SLAB, 128), fill='#9aa09a', anchor='lm')
    d.line((566, 122, 1004, 84), fill='#c8402e', width=20)
    d.text((1036, 100), 'DAUGHTERS', font=art2d.font(HAND, 118), fill='#c8402e', anchor='lm')
    _tx(d, 'SHIP CHANDLERS    ROPE    TAR    ADVICE    SINCE 1888', CAPS, 44, w / 2, 192, '#24505a', w - 100)
    return im


@art2d.cached
def slips(w=260, h=400):
    """Teddy's courier board: cork, parcel slips, one of them old"""
    im = Image.new('RGBA', (w, h), '#b8844e')
    d, r = ImageDraw.Draw(im), random.Random(4)
    for _ in range(900):
        x, y = r.randrange(w), r.randrange(h)
        d.ellipse((x, y, x + 4, y + 3), fill=r.choice(['#a4743e', '#c89a62', '#96683a']))
    d.rectangle((0, 0, w, 62), fill='#24505a')
    _tx(d, 'COURIER', CAPS, 62, w / 2, 33, '#ffe0a0')
    for i in range(9):
        x, y = 16 + (i % 3) * 80 + r.randint(-5, 5), 78 + (i // 3) * 104 + r.randint(-8, 8)
        c = r.choice(['#fff4d8', '#ffe07a', '#d8ecec', '#f8c8b8'])
        d.rectangle((x, y, x + 66, y + 82), fill=c)
        for k in range(4):
            d.line((x + 9, y + 26 + k * 13, x + r.randint(34, 58), y + 26 + k * 13), fill='#4a4450', width=4)
        d.ellipse((x + 27, y + 3, x + 39, y + 15), fill='#d8402e')
    return im


@art2d.cached
def compass(q=700):
    """worn mosaic: a wind rose between two rings"""
    im = Image.new('RGBA', (q, q), (0, 0, 0, 0))
    d, c = ImageDraw.Draw(im), q / 2
    for rad, col in ((348, '#7f8a84'), (326, '#c4b594'), (292, '#8a9690'), (280, '#b9aa8c')):
        d.ellipse((c - rad, c - rad, c + rad, c + rad), fill=col)
    for k in range(16):
        a, L = k * math.pi / 8, 270 if k % 4 == 0 else 200 if k % 2 == 0 else 130
        for sd, col in ((-1, '#6f8a88'), (1, '#d2c4a4')):
            b = a + sd * math.pi / 8
            d.polygon([(c, c), (c + L * math.sin(a), c - L * math.cos(a)), (c + 66 * math.sin(b), c - 66 * math.cos(b))], fill=col)
    for t, a in (('N', 0), ('E', 1), ('S', 2), ('W', 3)):
        d.text((c + 308 * math.sin(a * math.pi / 2), c - 308 * math.cos(a * math.pi / 2)), t, font=art2d.font(SLAB, 40), fill='#5a6462', anchor='mm')
    return im


def _figure(d, x, y, h, coat, skin='#c88a5a', hair='#2a2028', arm=0):
    """one of the townspeople of the mural: x middle, y feet"""
    k = h / 100
    d.rectangle((x - 15 * k, y - 34 * k, x - 2 * k, y), fill='#2f3a5a'); d.rectangle((x + 2 * k, y - 34 * k, x + 15 * k, y), fill='#2f3a5a')
    d.rounded_rectangle((x - 21 * k, y - 74 * k, x + 21 * k, y - 28 * k), 8 * k, fill=coat, outline=INK, width=3)
    if arm:
        d.line((x + arm * 18 * k, y - 66 * k, x + arm * 40 * k, y - 100 * k), fill=coat, width=int(11 * k))
        d.ellipse((x + arm * 40 * k - 7 * k, y - 110 * k, x + arm * 40 * k + 7 * k, y - 96 * k), fill=skin)
    d.ellipse((x - 17 * k, y - 106 * k, x + 17 * k, y - 70 * k), fill=skin, outline=INK, width=3)
    d.pieslice((x - 19 * k, y - 110 * k, x + 19 * k, y - 74 * k), 175, 365, fill=hair)


def _kiki(w=1512, h=318, cape=True):
    """the finished mural: the diner, the bridge with everybody on it, the canal, the market and Nico in a cape"""
    im = Image.new('RGB', (w, h), '#f8b84a')
    d, r = ImageDraw.Draw(im), random.Random(8)
    sx, sy = 640, 150
    for k in range(28):                                                            # the sun comes up behind the bridge
        a = k * math.pi / 14
        d.polygon([(sx, sy), (sx + 1400 * math.cos(a), sy + 1400 * math.sin(a)), (sx + 1400 * math.cos(a + .112), sy + 1400 * math.sin(a + .112))], fill='#fbd274')
    d.ellipse((sx - 96, sy - 96, sx + 96, sy + 96), fill='#fff0b0', outline='#e8743a', width=10)
    d.rectangle((0, 226, w, h), fill='#1f8f96')
    for k in range(70):
        x, y = r.randrange(w), r.randrange(234, h - 6)
        L = r.randint(26, 90)
        d.line((x, y, x + L, y), fill=r.choice(['#7fd8c8', '#157078', '#fbd274' if abs(x - sx) < 190 else '#4ab8b0']), width=r.choice([5, 7, 9]))
    # houses of Kettle Street and Dot's diner on the left
    for x, ww, top, c in ((286, 74, 66, '#d8604a'), (356, 60, 100, '#7a4a8a'), (412, 56, 78, '#3a7a9a')):
        d.rectangle((x, top, x + ww, 232), fill=c, outline=INK, width=5)
        d.polygon([(x - 4, top), (x + ww / 2, top - 38), (x + ww + 4, top)], fill=art2d_shade(c), outline=INK)
        for q in range(4):
            a, b = x + 12 + (q % 2) * (ww - 38), top + 18 + (q // 2) * 48
            d.rectangle((a, b, a + 16, b + 26), fill='#ffe890', outline=INK, width=3)
    d.rounded_rectangle((18, 104, 292, 244), 22, fill='#e8ecec', outline=INK, width=7)
    d.rectangle((22, 196, 288, 216), fill='#d8302e'); d.rectangle((22, 120, 288, 132), fill='#d8302e')
    for k in range(4):
        d.rounded_rectangle((38 + k * 62, 140, 88 + k * 62, 188), 8, fill='#ffe890', outline=INK, width=4)
        d.ellipse((52 + k * 62, 152, 76 + k * 62, 176), fill=['#8a5a3a', '#f0c8a0', '#c88a5a', '#5a3a2a'][k])
        d.rectangle((48 + k * 62, 174, 80 + k * 62, 186), fill=['#3a8a9a', '#e8748a', '#5aa05a', '#7a4a8a'][k])
    d.rounded_rectangle((56, 34, 254, 98), 14, fill='#d8302e', outline=INK, width=6)
    _tx(d, 'LUCKY SPOON', BOLD, 44, 155, 66, '#fff4d8', 176)
    # the bridge, everybody on it
    d.arc((470, 150, 830, 470), 180, 360, fill=INK, width=50)
    d.arc((474, 154, 826, 466), 180, 360, fill='#2f8a80', width=42)
    for k, (x, c, s, a) in enumerate(((520, '#e84a5a', '#8a5a3a', 0), (560, '#3a6ac8', '#f0c8a0', -1), (602, '#5aa05a', '#c88a5a', 0), (646, '#f4f0e8', '#5a3a2a', 1), (690, '#8a4aa8', '#f0c8a0', 0), (732, '#f0903a', '#c88a5a', 1), (776, '#e8748a', '#8a5a3a', 0))):
        y = 312 - 160 * math.sqrt(max(0., 1 - ((x - 650) / 180) ** 2))
        _figure(d, x, y + 4, [66, 74, 58, 78, 70, 62, 72][k], c, s, ['#2a2028', '#c8783a', '#2a2028', '#e8e0d8', '#6a3a28', '#2a2028', '#4a3040'][k], a)
    for k in range(9):
        a = math.pi * (1.08 + .84 * k / 8)
        d.line((650 + 178 * math.cos(a), 312 + 160 * math.sin(a), 650 + 178 * math.cos(a), 312 + 160 * math.sin(a) - 26), fill=INK, width=5)
    # the market on the right
    d.arc((1240, 24, 1500, 300), 180, 360, fill=INK, width=24); d.arc((1243, 27, 1497, 297), 180, 360, fill='#2f8a80', width=17)
    d.rectangle((1238, 160, 1258, 262), fill='#b8543e', outline=INK, width=4); d.rectangle((1482, 160, 1504, 262), fill='#b8543e', outline=INK, width=4)
    for x, c in ((1266, '#d8302e'), (1340, '#3a8a5a'), (1414, '#e8743a')):
        d.rectangle((x + 4, 176, x + 60, 246), fill='#4a2a30')
        for k in range(5):
            d.rectangle((x + k * 13, 140, x + k * 13 + 13, 178), fill=c if k % 2 == 0 else '#fff4d8')
        d.rectangle((x, 140, x + 65, 178), outline=INK, width=4)
        d.rectangle((x, 212, x + 65, 250), fill=c, outline=INK, width=4)
        for k in range(5):
            d.ellipse((x + 3 + k * 12, 198, x + 16 + k * 12, 214), fill=r.choice(['#f0903a', '#e8302e', '#a8c840', '#fbd274']))
    # a swan, who was there first
    d.ellipse((872, 256, 946, 292), fill='#fffaf0', outline=INK, width=4)
    d.line([(938, 272), (956, 250), (948, 230), (962, 224)], fill=INK, width=17, joint='curve'); d.line([(938, 272), (956, 250), (948, 230), (962, 224)], fill='#fffaf0', width=10, joint='curve')
    d.polygon([(960, 218), (984, 226), (962, 232)], fill='#f0803a')
    # Nico. Big. With a cape.
    x, b = 1090, 312
    d.polygon([(x - 34, 92), (x - 250, 60), (x - 196, 108), (x - 262, 150), (x - 180, 176), (x - 214, 230), (x - 60, 206), (x + 30, 100)], fill='#d8202e', outline=INK)
    d.line([(x - 34, 92), (x - 250, 60), (x - 196, 108), (x - 262, 150), (x - 180, 176), (x - 214, 230), (x - 60, 206)], fill=INK, width=7, joint='curve')
    d.line((x - 60, 110, x - 200, 84), fill='#a81826', width=8); d.line((x - 60, 150, x - 186, 146), fill='#a81826', width=8)
    d.polygon([(x - 52, 210), (x - 74, b), (x - 26, b), (x - 2, 226), (x + 30, b), (x + 78, b), (x + 46, 206)], fill='#2f62b8', outline=INK)
    d.rounded_rectangle((x - 58, 88, x + 56, 218), 22, fill='#2f62b8', outline=INK, width=7)
    d.polygon([(x - 18, 90), (x + 18, 90), (x, 132)], fill='#fff4d8')
    d.line((x + 44, 112, x + 116, 62), fill=INK, width=44); d.line((x + 44, 112, x + 114, 63), fill='#2f62b8', width=31)
    d.ellipse((x + 96, 26, x + 146, 76), fill='#9a6038', outline=INK, width=6)
    d.line((x - 48, 112, x - 74, 186), fill=INK, width=40); d.line((x - 48, 112, x - 73, 184), fill='#2f62b8', width=28)
    d.ellipse((x - 94, 176, x - 54, 214), fill='#9a6038', outline=INK, width=5)
    d.ellipse((x - 40, 14, x + 40, 98), fill='#9a6038', outline=INK, width=7)
    d.pieslice((x - 46, 2, x + 46, 88), 178, 362, fill='#241a22')
    d.rectangle((x - 44, 36, x + 44, 50), fill='#f0f0f4', outline=INK, width=3)
    d.line((x - 42, 44, x - 84, 30), fill='#f0f0f4', width=9)
    d.ellipse((x - 20, 56, x - 9, 68), fill=INK); d.ellipse((x + 10, 56, x + 21, 68), fill=INK)
    d.arc((x - 18, 62, x + 20, 88), 15, 165, fill='#fff4d8', width=6)
    _tx(d, "KIKI '88", HAND, 40, 1412, 288, '#fff4d8')
    return im


@art2d.cached
def bowl(w=300, h=400):
    """painted on the wall: the bowl that is bigger than the family"""
    im = Image.new('RGBA', (w, h), '#f2dcae')
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 9, h - 9), outline='#8a2420', width=9)
    for k in range(3):
        x = 104 + k * 46
        d.line([(x, 120), (x + 16, 96), (x - 8, 70), (x + 10, 40)], fill='#c89a6a', width=9, joint='curve')
    d.line((178, 170, 262, 48), fill='#7a4a30', width=11); d.line((200, 176, 280, 72), fill='#7a4a30', width=11)
    d.ellipse((38, 138, 262, 214), fill='#f0b840', outline='#4a1a18', width=8)
    for k in range(6):
        d.arc((58 + k * 26, 146, 112 + k * 26, 196), 180, 360, fill='#fff0c0', width=8)
    d.pieslice((38, 62, 262, 300), 0, 180, fill='#c5302c', outline='#4a1a18', width=8)
    d.rectangle((108, 292, 192, 314), fill='#c5302c', outline='#4a1a18', width=6)
    d.text((150, 356), 'SINCE 1951', font=art2d.font(CAPS, 48), fill='#8a2420', anchor='mm')
    return im


def art2d_shade(c):
    return shade(c, -.35)


@art2d.cached
def mural_new(v=3):
    return _kiki()


@art2d.cached
def mural_old(v=3):
    """washed out, half of it gone, and the Chain Dogs all over it"""
    im = _kiki()
    im = ImageEnhance.Color(im).enhance(.42)
    im = Image.blend(im, Image.new('RGB', im.size, '#b9a594'), .36)
    w, h = im.size
    n = Image.effect_noise((w // 24, h // 24), 90).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)).point(lambda p: 255 if p > 158 else 0).filter(ImageFilter.GaussianBlur(1.5))
    im.paste(Image.new('RGB', im.size, '#a8705c'), (0, 0), n)                       # plaster gone, brick shows
    im = im.convert('RGBA')
    d = ImageDraw.Draw(im)

    def put(p, x, y, ww, hh, a=0):
        g = Image.open(p).convert('RGBA')
        g = g.crop(g.getbbox()).resize((ww, hh), Image.LANCZOS).rotate(a, Image.BICUBIC, expand=True)
        im.alpha_composite(g, (max(0, x), max(0, y)))
    put(art2d.graffiti('DOGS', 'throw', ('#c8ccd4', '#2a2430', '#141018'), 2), 330, 28, 560, 250, 3)
    put(art2d.graffiti('RULE', 'throw', ('#e0486a', '#4a1424', '#141018'), 5), 1130, 84, 330, 190, -4)
    d.rectangle((62, 66, 262, 246), fill='#e4e0d6')                                # the city painted one patch white. It lasted a night
    d.line((86, 84, 238, 232), fill='#a81e2a', width=24); d.line((236, 86, 90, 230), fill='#a81e2a', width=24)
    for k in range(4):
        d.line((104 + k * 40, 232, 104 + k * 40, 262 + 12 * (k % 2)), fill='#a81e2a', width=5)
    for k in range(12):                                                            # their chain
        x, y = 20 + k * 74, 290 - 6 * math.sin(k * .9)
        d.rounded_rectangle((x, y - (12 if k % 2 else 6), x + 66, y + (12 if k % 2 else 6)), 10, outline='#1c1822', width=8)
    x, y, p = 1010, 158, '#f078a8'                                                 # a pink dog. Not a good one
    d.polygon([(x - 78, y - 60), (x - 40, y - 96), (x - 24, y - 44)], fill=p); d.polygon([(x + 78, y - 60), (x + 40, y - 96), (x + 24, y - 44)], fill=p)
    d.ellipse((x - 72, y - 66, x + 72, y + 74), fill=p, outline='#4a1424', width=9)
    d.ellipse((x - 42, y - 26, x - 16, y + 2), fill='#fff'); d.ellipse((x + 16, y - 26, x + 42, y + 2), fill='#fff')
    d.ellipse((x - 32, y - 16, x - 20, y - 4), fill=INK); d.ellipse((x + 20, y - 16, x + 32, y - 4), fill=INK)
    d.ellipse((x - 18, y + 6, x + 18, y + 30), fill='#4a1424')
    for k in range(5):
        d.polygon([(x - 38 + k * 16, y + 40), (x - 22 + k * 16, y + 40), (x - 30 + k * 16, y + 56)], fill='#fff')
    return im


# ================================================================================================= helpers
SHAPES = dict(        # outline of a gable from the eaves up: (half width, height), both 0..1
    neck=[(1, 0), (1, .10), (.90, .13), (.74, .20), (.63, .34), (.60, .50), (.56, .52), (.50, .60), (.50, .80), (.56, .81), (.56, .86), (.34, .95), (.12, 1.), (0, 1.)],
    bell=[(1, 0), (1, .12), (.94, .16), (.80, .20), (.66, .30), (.56, .46), (.50, .64), (.46, .74), (.52, .76), (.52, .82), (.40, .90), (.20, .98), (0, 1.)],
    step=[(1, 0), (1, .16), (.84, .16), (.84, .34), (.68, .34), (.68, .52), (.52, .52), (.52, .70), (.36, .70), (.36, .86), (.18, .86), (.18, 1.), (0, 1.)],
    spout=[(1, 0), (1, .08), (.93, .10), (.22, .84), (.22, 1.), (0, 1.)])


def gable(name, u0, u1, eave, top, kind, wall, trim, win, roof='#a8543c', d=0., deep=2.6, ridge=.80, **kw):
    """an ornamental gable on a wall whose top line is `eave`, with one window in it. win = (middle line x, top line, width, height); other arguments go to
    the window. A steep tiled roof runs back behind it. Returns the Face that carries the window (still open: call done())"""
    c, hw, ze, zt = (u0 + u1) / 2, (u1 - u0) / 2, Z(eave, d), Z(top, d)
    P = [(a * hw, ze + (zt - ze) * t) for a, t in SHAPES[kind]]
    hc = win[2] / 2 + 7
    i = next(k for k, p in enumerate(P) if p[0] <= hc)
    q = P[i - 1]
    t = (q[0] - hc) / max(1e-6, q[0] - P[i][0])
    zc = q[1] + (P[i][1] - q[1]) * t
    g = G(name + ' gable')
    side = [p for p in P[:i]] + [(hc, zc)]
    for sd in (-1, 1):
        pts = [(X(c + sd * hc), ze)] + [(X(c + sd * a), z) for a, z in side]
        g.slab(pts if sd > 0 else pts[::-1], d, d + .3, wall)
    head = [(a, z) for a, z in P[i:]]
    pts = [(X(c + hc), zc)] + [(X(c + a), z) for a, z in head] + [(X(c - a), z) for a, z in head[::-1] if a > 0] + [(X(c - hc), zc)]
    g.slab(pts, d, d + .3, wall)
    T = stone(trim)
    for sd in (-1, 1):
        L = [(X(c + sd * a), z) for a, z in P]
        for (xa, za), (xb, zb) in zip(L, L[1:]):
            if abs(za - zb) < .01:
                g.box(min(xa, xb) - .05, max(xa, xb) + .05, d - .07, d + .34, za - .01, za + .10, T)
        if kind != 'step':
            g.tube([(x, d - .02, z) for x, z in L], .055, T, 6)
    if kind in ('neck', 'bell'):
        for sd in (-1, 1):                                                         # scrolls where the curve starts
            g.lathe([(.0, -.05), (.17, -.05), (.17, .02), (0, .02)], X(c + sd * hw * .92), d - .03, ze + (zt - ze) * .17, T, 18, 'y')
        g.ball(X(c), d + .1, zt + .16, .14, T, 12)
        g.box(X(c) - .10, X(c) + .10, d, d + .2, zt - .02, zt + .06, T)
    M = tiles(roof, .24, .30, shade(roof, -.4), .75, .7, .5, .3)
    g.slab([(X(u0) + .03, ze - .05), (X(u1) - .03, ze - .05), (X(c), ze + (zt - ze) * ridge)], d + .33, d + deep, M)
    g.build()
    f = Face(c - hc, c + hc, SY(zc, d), wall, d=d, base=ze, trim=T, name=name)
    f.win(win[0], win[1], win[2], win[3], **kw)
    return f


def hoist(g, u, y, reach=1.25, d=0., c='#4a3a34'):
    """beam with a pulley that sticks out of a gable; returns where the rope hangs"""
    x, z, M = X(u), Z(y, d), wood(c)
    g.box(x - .07, x + .07, d - reach, d + .1, z - .08, z + .08, M)
    g.tube([(x, d - .05, z - .48), (x, d - reach * .7, z - .08)], .03, iron(), 6)
    g.lathe([(0, -.05), (.10, -.05), (.10, -.02), (.075, 0), (.10, .02), (.10, .05), (0, .05)], x, d - reach + .12, z - .20, iron(), 14, 'x')
    return x, d - reach + .12, z - .28


def poster(w, u, y, state, K):
    if K.state != state:
        w.picture(art2d.poster('missing'), u, y, .40, .56, .03, fade=.12)


# ================================================================================================= PELL & DAUGHTERS, x 0..220
def warehouse(K):
    W = brick('#94604a', '#784a40', '#a89684', grime=.8)
    f = Face(0, 220, 66, W, trim=stone('#dcceb0'), name='pell')
    SH = '#2f7a78'
    for u in (24, 54, 166, 196):
        lit = u == 24
        f.win(u, 74, 15, 27, 'arch', head='stone', lit=lit, fill={24: 'lamp', 54: 'shelf', 166: 'plant', 196: 'curtain'}[u], cloth_='#d8b060')
        for sd in (-1, 1):
            f.g.box(X(u + sd * 13) - .10, X(u + sd * 13) + .10, -.05, -.01, Z(101), Z(75), paint(SH, .5, .4, .4))
            for k in range(6):
                f.g.box(X(u + sd * 13) - .08, X(u + sd * 13) + .08, -.062, -.052, Z(99 - k * 4), Z(97.4 - k * 4), paint(shade(SH, -.3)))
    # the loft: goods doors open on ropes and sails
    h = f.hole(98, 122, 70, 106)
    f.g.box(h[0], h[1], .5, .55, h[2], h[3], flat('#3a2a28'))
    f.g.box(h[0] - .12, h[1] + .12, -.22, .1, h[2] - .08, h[2], wood('#8a6a4a'))
    for sd in (-1, 1):
        f.g.box(X(110 + sd * 19) - .24, X(110 + sd * 19) + .24, -.09, -.03, h[2], h[3], paint(SH, .5, .4, .4))
        f.g.box(X(110 + sd * 19) - .26, X(110 + sd * 19) + .26, -.11, -.09, h[2] + .5, h[2] + .6, iron())
    for k in range(3):
        wt.rope_coil(f.g, X(103 + k * 7), .3, h[2], .13, 4 + k, ('#c8a868', '#b89050', '#d8c090')[k])
    f.g.sheet(lambda s, t: (h[0] + .1 + .5 * s, .4 - .05 * math.sin(s * 9), h[3] - .1 - (.7 + .1 * s) * t), 8, 4, cloth('#e8dcc0'))
    if not K.asleep:
        light('POINT', (X(110), .2, h[3] - .2), 40, '#ffd090', .1)
    f.band(110.5, .08, .06)
    f.picture(pell(), 110, 122.5, 7.4, .80, name='card sharp', fade=.18)
    for u in (8, 212, 80, 140):
        f.star(u, 106, .13)
    # shop window of a trade that sells advice
    s = f.shop(33, 80, 146, 200, mull=(56,), frame='#24505a', depth=2.4, wall='#8a5a44', base_mat=paint('#3a7a80', .5, .4, .5), headroom=.1)
    s.fill(170); s.lamps(160)
    g = s.g
    g.box(s.x0, s.x1, .35, .95, 0, .72, wood('#8a6a48'))
    wt.rope_coil(g, X(41), .62, .72, .20, 5)
    wt.rope_coil(g, X(50), .66, .72, .15, 7, '#e0c890')
    x, z, M = X(68), 1.16, wood('#9a6238')                                         # a wheel without a ship
    g.ring(x, 0, z, .26, .33, .58, .64, M, 24)
    g.lathe([(0, -.05), (.07, -.05), (.07, .04), (0, .04)], x, .60, z, brass(), 14, 'y')
    for k in range(8):
        a = k * math.pi / 4
        g.tube([(x, .61, z), (x + .44 * math.cos(a), .61, z + .44 * math.sin(a))], [.018, .024], M, 6)
    for i, u in enumerate((40, 52, 63, 74)):                                       # ship's lanterns, one lit
        z = Z(161, .5)
        g.tube([(X(u), .5, z + .3), (X(u), .5, z)], .008, iron(), 4)
        g.lathe([(.05, 0), (.09, -.03), (.09, -.05), (.07, -.06), (.07, -.22), (.09, -.23), (.09, -.26), (0, -.26)], X(u), .5, z, brass(), 14)
        g.lathe([(.072, -.07), (.072, -.21)], X(u), .5, z, emit(('#ffd070', '#ff7050', '#70e0a0', '#ffd070')[i], 3.0, 1.6) if i == 1 or not K.asleep else flat('#6a7a78', .2), 14)
    if K.asleep:                                                                   # the red one burns all night: somebody may still come home
        light('POINT', (X(52), .40, Z(161, .5) - .15), 16, '#ff6a48', .06)
    for z in (1.35, 1.75):
        s.shelf(s.x0, s.x1, z)
        s.goods(s.x0, s.x1, z, kind='jar', colors=('#c84a3a', '#d8b060', '#3a7a7a', '#e8dcc0', '#2a2a36'))
    f.picture(note((('KNOTS', SLAB, 44, 38, '#c8402e'), ('TIED, UNTIED', CAPS, 34, 82, INK), ('AND EXPLAINED', CAPS, 34, 114, INK))), 70, 190.5, .50, .34, .02, out=.02)
    f.awning(30, 83, 139, .75, .42, '#2f7a78', CREAM, .2, .14)
    f.door(110, 1.9, 2.15, 'double', '#2f7a78', transom=0, lit=False)
    w = Face(0, 220, 66, name='pell bills')
    poster(w, 19, 178, 'eli_gone_a', K)
    # Greyline has been here with a level and a stapler
    w.picture(note((('greyline', 'Righteous-Regular.ttf', 34, 28, '#5a6470'), ('SITE SURVEY', CAPS, 36, 66, '#3a4048'), ('MONDAY 9 AM', CAPS, 30, 98, '#3a4048')), '#fbfbf8', border='#c8ccd0'), 18.5, 146.5, .58, .43, name='card sharp')
    w.picture(note((('BRING COFFEE', HAND, 46, 32, '#c8402e'),), '#f8e8a0', 240, 66), 19, 156.5, .62, .17, .04, name='card sharp')
    w.pipe(217.5, 70)
    w.meter(4.5, 1.1)
    w.lamp(145, 141, 'gooseneck')
    w.g.build()
    f.cornice(68, h=.22, proj=.18, teeth=True, mat=stone('#dcceb0'))
    f.done()
    b = gable('pell loft', 44, 176, 64, 6, 'spout', W, '#dcceb0', (110, 30, 15, 24), lit=False, style='arch', fill='shelf', head='stone')
    b.done()
    g = G('pell roof')
    I = stone('#c8b89a')
    for a, b_ in ((0, 46), (174, 220)):                                            # low roofs beside the gable
        g.box(X(a), X(b_), .0, .3, Z(66), Z(61), I)
    g.slab([(X(1), Z(66)), (X(219), Z(66)), (X(180), Z(66) + .5), (X(40), Z(66) + .5)], .9, 2.6, tiles('#8a4a3c', .24, .3, '#4a2a28', .75))
    chimney(g, 16, 62, 1.4, .8, 1.3, 3, smoke=True)
    aerial(g, 200, 62, 1.2, 1.5, .7)
    x, y, z = hoist(g, 110, 23)
    g.tube([(x, y, z), (x, y, Z(92, y))], .014, wt.manila(), 5)
    g.tube([(x, y, Z(92, y)), (x + .07, y, Z(93.5, y)), (x + .03, y, Z(96, y)), (x - .05, y, Z(95, y))], .02, iron(), 6)
    wt.gull(g, X(44), .2, Z(58, .2), False, 'look')
    g.build()
    kiosk(K)
    g = G('pell foot')
    wt.pile(g, X(84), -.12, 0, .5, .09)
    wt.rope_coil(g, X(24), -.32, 0, .24, 4)
    g.build()


def kiosk(K):
    """Teddy's newsstand: he is over at the board, the papers sell themselves"""
    x0, x1, d0, d1 = X(160), X(212), -.52, -.02
    P, T = paint('#2f6e4c', .45, .35, .45), paint('#e8d8a8', .5, .3, .3)
    g = G('kiosk')
    g.box(x0, x1, d1 - .04, d1, 0, 2.2, P)
    for a in (x0, x1 - .08):
        g.box(a, a + .08, d0, d1, 0, 2.2, P)
    g.box(x0, x1, d0, d1, .02, .78, P)
    for k in range(4):
        a = x0 + .12 + k * (x1 - x0 - .16) / 4
        g.box(a, a + .36, d0 - .02, d0, .14, .66, paint('#3f8a60', .45, .3, .4))
    g.box(x0 - .05, x1 + .05, d0 - .06, d1, .78, .84, T)
    g.box(x0 - .08, x1 + .08, d0 - .08, d1, 2.2, 2.26, P)
    g.prism([(d0 - .12, 2.26), (d1, 2.26), (d1, 2.62)], x0 - .12, x1 + .12, tiles('#2f6e4c', .18, .2, '#1c4a34', .6))
    r = random.Random(3)
    for k in range(5):                                                             # stacks of papers on the counter
        a = x0 + .14 + k * .34
        g.box(a, a + .28, d0 + .04, d0 + .32, .84, .90 + .05 * r.randint(0, 3), flat('#ece6d8'))
    g.build()
    for j in range(2):                                                             # magazines on strings
        for k in range(6):
            card(art2d.cover(j * 6 + k), x0 + .22 + k * .28, 1.88 - j * .40, .23, .32, y=d1 - .06 - j * .02, rot=r.uniform(-.04, .04), name='card sharp')
    if K.asleep:                                                                   # his shutter: planks, hooked in from outside
        q = G('kiosk shutter')
        for k in range(8):
            a = x0 + .09 + k * (x1 - x0 - .18) / 8
            q.box(a, a + (x1 - x0 - .18) / 8 - .012, d0 + .01, d0 + .05, .85, 1.96, paint('#3f8a60', .5, .4, .5))
        q.box(x0 + .02, x1 - .02, d0 - .03, d0 + .01, 1.30, 1.40, iron())
        q.build()
    text('NEWS', (x0 + x1) / 2, 2.05, .19, paint(GOLD, .4, .2, .3), SLAB, y=d0 - .10, width=.9)
    b = G('kiosk board')
    b.box(X(172), X(200), d0 - .10, d0 - .05, 1.97, 2.14, P)
    b.build()
    card(art2d.newspaper('MARKET IS 100. FISH OLDER.', 'BELLWETHER POST'), x0 + .42, .40, .44, .60, y=d0 - .05, rot=.02, name='card sharp')
    card(note((('HELP', HAND, 52, 44, INK), ('YOURSELF', HAND, 50, 100, '#c8402e')), '#fff4c8'), x1 - .34, 1.02, .34, .24, y=d0 - .02, rot=-.06, name='card sharp')
    g = G('kiosk things')
    st.pigeon(g, 176, d0 + .2, 2.45)
    g.lathe([(.05, 0), (.05, .06), (.16, .5), (.17, .55), (0, .56)], X(218), -.38, 0, wood('#a07850'), 12)
    g.build()


# ================================================================================================= the arch, x 220..520
CX, RX, SPRING = 370, 126, 100


def on_arch(t, k=1., d=0.):
    """a point of the arch: t 0 (left foot) .. pi (right foot); k = 1 outer curve"""
    return X(CX) - X(RX + 8 * k - 8) * math.cos(t), Z(SPRING, d) + (Z(9, d) - Z(SPRING, d) + (k - 1.) * .9) * math.sin(t)


def arch(K):
    I, I2, GD = paint(TEAL, .4, .3, .45, under='#7a4a34'), paint(shade(TEAL, -.28), .45, .3, .5, under='#7a4a34'), paint(GOLD, .35, .2, .25, metal=.3)
    B, T = brick('#c07050', '#a45a44', '#c8b49a', grime=.6), stone('#e0d0b0')
    for u0, u1 in ((220, 244), (496, 520)):
        g = G('gate pillar')
        a, b = X(u0), X(u1)
        zt = Z(106)
        g.box(a, b, -.16, .84, 0, zt, B)
        g.box(a - .06, b + .06, -.24, .90, 0, .42, T)
        g.box(a - .03, b + .03, -.20, .87, .42, .50, T)
        for y in (152, 116):
            g.box(a - .03, b + .03, -.20, .87, Z(y) - .07, Z(y) + .07, T)
        g.box(a - .10, b + .10, -.28, .94, zt, zt + .12, T)
        g.box(a - .16, b + .16, -.34, 1.0, zt + .12, zt + .26, T)
        g.box(a + .06, b - .06, -.12, .80, zt + .26, zt + .62, T)
        g.build()
    # two ribs, purlins and glass between them
    for d, m, m2 in ((-.02, I, I2), (1.15, I2, I2)):
        g = G('gate rib')
        n = 48
        for k0, k1, dd in ((1.0, .93, .09), (-1.40, -1.50, .09)):
            for i in range(n):
                t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
                q = [on_arch(t0, k0, 0), on_arch(t1, k0, 0), on_arch(t1, k1 - .18, 0), on_arch(t0, k1 - .18, 0)]
                for y_, rev in ((d - dd, False), (d + dd, True)):
                    g.poly([(x, y_, z) for x, z in (q if rev else q[::-1])], m)
                for a, b in ((0, 1), (3, 2)):
                    g.poly([(q[a][0], d - dd, q[a][1]), (q[b][0], d - dd, q[b][1]), (q[b][0], d + dd, q[b][1]), (q[a][0], d + dd, q[a][1])], m, True)
        for i in range(25):                                                        # lattice
            t0, t1 = math.pi * i / 25, math.pi * (i + 1) / 25
            a, b, c, e = on_arch(t0, .75), on_arch(t1, .75), on_arch(t0, -1.4), on_arch(t1, -1.4)
            if d > 0 or not 3 < i < 21:
                for p, q in ((a, e), (b, c)):
                    g.tube([(p[0], d, p[1]), (q[0], d, q[1])], .022, m2, 5)
            g.tube([(a[0], d, a[1]), (c[0], d, c[1])], .026, m, 5)
        g.build()
    g = G('gate glass')
    for i in range(24):
        t0, t1 = math.pi * i / 24, math.pi * (i + 1) / 24
        a, b = on_arch(t0, 1.), on_arch(t1, 1.)
        g.poly([(a[0], .08, a[1]), (b[0], .08, b[1]), (b[0], 1.05, b[1]), (a[0], 1.05, a[1])], flat(('#a8d8d4', '#c4e6de', '#8ec8c8')[i % 3], .15, .7))
        g.tube([(a[0], 0, a[1] + .02), (a[0], 1.15, a[1] + .02)], .028, I, 5)
    g.build()
    # the name: a dark plate that follows the curve, gold letters on it
    g = G('gate plate')
    n, t0, t1 = 40, math.pi * .165, math.pi * .835
    for i in range(n):
        a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
        q = [on_arch(a, .62), on_arch(b, .62), on_arch(b, -1.24), on_arch(a, -1.24)]
        g.poly([(x, -.13, z) for x, z in q[::-1]], paint('#143f48', .5, .15, .3))
    g.build()
    word, wid = 'CANAL MARKET', dict(M=1.24, A=1.08, C=1.0, N=1.08, L=.86, R=1.03, K=1.05, E=.92, T=.95)
    ws = [wid.get(c, .62) for c in word]
    tot, at = sum(ws), 0.
    pts = [on_arch(t0 + (t1 - t0) * i / 400, -.31) for i in range(401)]
    arc = [0.]
    for p, q in zip(pts, pts[1:]):
        arc.append(arc[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    for c, w in zip(word, ws):
        s_ = arc[-1] * (.035 + .93 * (at + w / 2) / tot)
        at += w
        i = min(range(401), key=lambda k: abs(arc[k] - s_))
        p, q = pts[max(0, i - 3)], pts[min(400, i + 3)]
        if c != ' ':
            text(c, pts[i][0], pts[i][1], .60, GD, SLAB, y=-.19, ext=.03, bev=.008, rot=-math.atan2(q[1] - p[1], q[0] - p[0]))
    # keystone, bulbs, brackets
    g = G('gate trim')
    x, z = on_arch(math.pi / 2, 1.)
    g.box(x - .34, x + .34, -.2, .5, z + .02, z + .10, GD)
    g.lathe([(.13, 0), (.05, .10), (.05, .22), (.16, .34), (.16, .48), (0, .58)], x, 0, z + .08, GD, 16)
    for sd in (-1, 1):                                                             # scrolls between arch and pillar
        xx = X(CX + sd * 118)
        for k, r_ in enumerate((.30, .20, .13)):
            zc = Z(SPRING) - .35 - k * .30 - .1
            g.ring(xx - sd * (.12 + r_), 0, zc + .2, r_ - .035, r_, -.06, .06, I, 20)
    g.tube([(X(247), .0, Z(103)), (X(493), .0, Z(103))], .028, I, 6)
    pts = [on_arch(math.pi * (.10 + .80 * i / 22), -1.75) for i in range(23)]
    bulbs(g, [(x, -.06, z) for x, z in pts if x], .05, '#ffe2a0', 3.0)
    g.build()
    with grab() as o:
        g = G('tired bulb')
        x, z = on_arch(math.pi * .955, -1.4)
        bulbs(g, [(x - .1, -.1, z - .1)], .06, '#ffe2a0', 4.0)
        g.build()
    K.flicker('tired', (U(x) - 14, U(x) + 8, SY(z, 0) - 8, SY(z, 0) + 14), o, 'buzz', every=[5, 12])
    # the honest scales
    ds, ys = -.24, 77
    with grab() as o:
        g = G('scales')
        xc, zc = X(CX), Z(ys, ds)
        g.tube([(xc - 1.08, ds, zc - .03), (xc - .5, ds, zc + .05), (xc, ds, zc + .09), (xc + .5, ds, zc + .05), (xc + 1.08, ds, zc - .03)], [.03, .045, .065, .045, .03], GD, 8)
        g.ball(xc, ds, zc + .10, .11, GD, 14)
        g.slab([(xc - .04, zc), (xc + .04, zc), (xc, zc - .36)], ds - .06, ds - .03, GD)
        for sd in (-1, 1):
            px, pz = xc + sd * 1.05, zc - (.66 if sd < 0 else .58)
            for q in (-.34, 0, .34):
                g.tube([(px, ds, zc - .02), (px + q, ds + (.12 if q == 0 else 0), pz)], .010, iron(), 4)
            g.lathe([(.38, 0), (.32, -.08), (.12, -.14), (0, -.15)], px, ds, pz, GD, 22)
            g.lathe([(.38, .02), (.40, 0), (.38, -.02)], px, ds, pz, GD, 22)
        wt.fish_(g, xc - 1.05, ds - .08, zc - .66 + .10, .76, .10, '#7ac0c8', .3)
        g.ball(xc + 1.05, ds - .03, zc - .58 + .18, .20, paint('#d8302e', .25, 0, .1), 18)
        g.tube([(xc + 1.05, ds - .03, zc - .58 + .36), (xc + 1.11, ds - .03, zc - .58 + .48)], .018, wood('#5a3a28'), 5)
        g.build()
    K.sprite('scales', 'sway', CX, ys - 2, o, amp=3.4, speed=.55)
    g = G('scales post')
    g.tube([(X(CX), ds, zc + .1), (X(CX), ds, on_arch(math.pi / 2, -1.2)[1]), (X(CX), .0, on_arch(math.pi / 2, -1.2)[1])], .035, I, 8)
    g.build()
    # flags on the pillars, lanterns under the capitals
    for i, (u, c, c2) in enumerate(((232, '#d8402e', '#f4ead4'), (508, '#2f7a9a', '#f0c040'))):
        g = G('flag pole')
        z = Z(106) + .6
        g.lathe([(.12, 0), (.06, .12), (.03, .2), (.026, 1.95), (.06, 2.0), (0, 2.08)], X(u), .3, z, paint(CREAM, .4, .2, .3), 12)
        g.build()
        wt.flag(K, u + 1.5, SY(z + 1.9, .3), 1.0, .62, c, c2, 'stripes' if i == 0 else 'swallow', d=.3, name=f'flag{i}')
        g = Face(u - 12, u + 12, 106, d=-.16, name='gate lamp')
        g.lamp(u, 124, 'lantern', power=36)
        g.g.build()
        K.glow(u, 128, 24, '#ffd080', .16, flicker='flame')
    # plates on the pillars
    w = Face(496, 520, 106, d=-.17, name='plates')
    w.picture(note((('STALLS', CAPS, 60, 38, CREAM), ('1 - 40', SLAB, 54, 98, '#f0c050')), '#1f5a6a', 170, 140, '#f0c050'), 512, 174, .46, .38, name='card sharp')
    w.g.build()
    g = G('hours')                                                                 # enamel plate that hangs from the tie rod
    a, b, za, zb = X(423), X(487), Z(126, -.05), Z(107.5, -.05)
    g.box(a, b, -.07, -.03, za, zb, paint('#1f5a6a', .3, .25, .2))
    for x in (a + .2, b - .2):
        g.tube([(x, -.05, zb), (x, 0, Z(103))], .012, iron(), 4)
    g.build()
    card(note((('OPEN 6 A.M.', SLAB, 62, 44, CREAM), ('TILL THE FISH IS GONE', CAPS, 58, 108, '#f0c050')), '#1f5a6a', 480, 144, '#f0c050'), (a + b) / 2, (za + zb) / 2, b - a - .04, zb - za - .04, y=-.075, name='card sharp')
    wt.flood_marks(K, 515, ((196, '1953'),), d=-.165, staff=False)
    g = G('board')
    g.box(X(223), X(241), -.24, -.165, Z(196, -.2), Z(158, -.2), wood('#6a4a34'))
    g.lathe([(.12, 0), (.10, .03), (.06, .12), (.03, .16), (0, .17)], X(247), -.30, Z(166, -.3), brass(), 16)
    g.tube([(X(241), -.2, Z(158.5, -.2)), (X(247), -.30, Z(159, -.3)), (X(247), -.30, Z(161, -.3))], .018, iron(), 6)
    g.tube([(X(247), -.30, Z(166, -.3)), (X(247), -.30, Z(176, -.3))], .010, wt.manila(), 5)
    g.build()
    card(slips(), X(232), Z(177, -.24), .58, 1.32, y=-.25, name='card sharp')


def mural_wall(K):
    """Kiki's wall: low enough to see the boats, long enough for everybody"""
    d = .34
    x0, x1, zt = X(243), X(497), Z(160, d)
    W, T = brick('#b87a5c', '#a0664e', '#c4b098', grime=.7), stone('#d8c8a8')
    g = G('mural wall')
    g.box(x0, x1, d, d + .34, 0, zt, W)
    g.box(x0, x1, d - .05, d + .40, zt, zt + .11, T)
    for k in range(9):
        g.box(x0 + (x1 - x0) * k / 9 + .012, x0 + (x1 - x0) * (k + 1) / 9 - .012, d - .06, d + .41, zt + .11, zt + .13, T)
    g.build()
    if K.state in ('mural_tagged', 'mural_done'):
        done = K.state == 'mural_done'
        zb = .06
        card(mural_new() if done else mural_old(), (x0 + x1) / 2, (zb + zt - .03) / 2, x1 - x0 - .10, zt - .03 - zb, y=d - .012, rough=.7, fade=.0 if done else .16, name='card mural')
        q, g = random.Random(6), G('pots')
        if done:
            for k, c in enumerate(('#d8202e', '#2f62b8', '#f8b84a', '#2f8a80', '#fff4d8', '#e8748a')):
                x, y = X(462 + k * 5.6), -.20 - .12 * (k % 2)
                g.lathe([(.085, 0), (.085, .17), (.078, .17), (.078, .13), (0, .13)], x, y, 0, galv(), 14)
                g.lathe([(.087, .10), (.087, .165)], x, y, 0, flat(c, .4), 14)
                if k % 2:
                    g.tube([(x, y, .12), (x + .08, y, .34)], [.010, .014], wood('#c89a60'), 5)
        else:
            for k in range(9):
                x, y = X(q.uniform(262, 490)), q.uniform(-.35, .1)
                c = q.choice(['#e0486a', '#c8ccd4', '#2a2430', '#f078a8'])
                if k % 3:
                    g.lathe([(.045, 0), (.045, .17), (.02, .19), (.02, .22), (0, .22)], x, y, 0, flat(c, .35), 10)
                else:
                    g.tube([(x, y, .045), (x + .2, y + .05, .045)], .045, flat(c, .35), 9)
        g.build()
    g = G('mural spots')                                                           # two lamps that lean over the wall
    for u in (300, 440):
        x = X(u)
        g.tube([(x, d + .2, zt), (x, d + .2, zt + .74), (x, d - .1, zt + .90), (x, d - .34, zt + .80)], .02, iron(), 7)
        g.lathe([(.12, 0), (.11, .02), (.05, .12), (0, .15)], x, d - .36, zt + .68, paint('#2f6a4c', .4, .3, .4), 14)
        g.ball(x, d - .36, zt + .68, .045, emit('#ffe6b0', 14, 4), 10)
    for u, k in ((262, 'flowers'), (272, 'bush'), (392, 'flowers'), (484, 'fern')):
        pottery(g, X(u), d + .16, zt + .13, .12, k)
    wt.gull(g, X(356), d + .15, zt + .13, True, 'stand')
    wt.gull(g, X(342), d + .15, zt + .13, False, 'sleep')
    g.build()
    for u in (300, 440):
        K.glow(u, 160, 40, '#ffe0a0', .10)
        if K.asleep:                                                               # they burn for the wall
            light('POINT', (X(u), d - .62, zt + .62), 95, '#ffd492', .10)


def moored(K, name, u, y, objs, region, tilt=1.2, frames=6, fps=3):
    """a boat that rocks behind something (the wall, the stalls): redrawn pose by pose inside `region`, so that whatever stands in front stays in front"""
    piv = Vector((X(u), D(y, K.wz), K.wz))
    base = [(o, o.matrix_basis.copy()) for o in objs]

    def pose(i):
        t = math.sin((2 * i / (frames - 1) - 1) * math.pi / 2)
        M = Matrix.Translation(piv + Vector((0, 0, .03 * t))) @ Matrix.Rotation(math.radians(tilt) * t, 4, 'Y') @ Matrix.Translation(-piv)
        for o, m in base:
            o.matrix_basis = M @ m
    K.anim(name, region, frames, fps, pose, mode='pingpong')


def water_view(K):
    """what lies behind the arch and between the stalls: our side of the canal; the far side is the layer behind the street"""
    K.wz = -.8
    moored(K, 'barge', 326, 153, wt.barge(K, 326, 153, 'flowers', 'MARIGOLD', '#c8503c', '#f0c040', k=.65, seller=not K.asleep), (264, 388, 98, 158))
    moored(K, 'luck', 1040, 152, wt.fishing_boat(K, 1040, 152, "LOU'S LUCK", k=.95, lit=K.asleep), (984, 1079, 36, 134), 1.4)
    for a, b in ((800, 1080), (1340, 1602)):
        wt.coping(K, a, b, 181, 189)
        wt.railing(K, a, b, 186)


# ================================================================================================= FONG'S NOODLES, x 520..800
def fong(K):
    RED, T = paint('#b8342a', .4, .3, .4, under='#5a3028'), stone('#f0e4cc')
    CORAL, OCHRE = stucco('#dc7e62', .5, .35, '#b86a58', .2), stucco('#eab654', .5, .35, '#c89a5a', .2)
    f = Face(520, 800, 104, RED, trim=T, name='fong')
    # -------- left window: the kitchen
    s = f.shop(533, 640, 138, 202, mull=(568, 604), frame='#7a1f1c', depth=2.8, wall='#b8301f', base_mat=paint('#8a2420', .5, .4, .5), floor=tiles('#e8d8b8', .3, .3))
    s.fill(230); s.lamps(330, '#ffc080')
    g = s.g
    g.box(s.x0, s.x1, .55, 1.15, 0, .90, paint('#d8b070', .5, .3, .4))
    g.box(s.x0, s.x1, .50, 1.20, .90, .95, wood('#b88a58'))
    z = Z(141, .7)
    g.tube([(s.x0, .7, z), (X(588), .7, z)], .015, steel(), 6)
    for i, u in enumerate((541, 551, 561, 572, 582)):
        if i == 2:                                                                 # the rubber one
            g.tube([(X(u), .7, z), (X(u), .7, z - .3)], .006, flat('#efe8da'), 4)
            g.ball(X(u), .7, z - .50, .125, flat('#ffd428', .2, .6), 16, rz=.095)
            g.ball(X(u) + .06, .69, z - .35, .078, flat('#ffd428', .2, .6), 14)
            g.tube([(X(u) + .11, .67, z - .36), (X(u) + .19, .66, z - .365)], [.028, .012], flat('#f07a1c'), 7)
        else:
            sf._duck(g, X(u), .7, z, 1.15, ('#a4481c', '#94401a', '#b4541e')[i % 3])
    for zz, kind, cols in ((.98, 'jar', ('#f0e4cc', '#e8c050', '#2f7a5a')), (1.34, 'box', ('#2f7a5a', '#f0c050', '#1f5a6a', '#f0e4cc'))):
        s.shelf(s.x0 + .1, s.x1 - .1, zz)
        s.goods(s.x0 + .15, s.x1 - .15, zz, colors=cols, kind=kind, h=(.13, .22))
    g.lathe([(0, 0), (.16, .02), (.27, .10), (.29, .13), (.26, .12), (0, .04)], X(556), .85, .97, iron(), 20)      # the wok
    for k in range(7):
        g.tube([(X(556) - .18 + k * .06, .85, 1.08), (X(556) - .16 + k * .05, .83, 1.15), (X(556) - .10 + k * .04, .84, 1.09)], .012, flat('#f4d88a'), 5)
    if not K.asleep:
        K.add_ambient('steam', 556, SY(1.15, .85), rate=1.2)
        living('cook', 'townc', X(600), 1.5, 0, 'talk', 4, 4., clip=(586, 616, 146, 196), wait=[1.5, 5.], dress=4)
    for k, (u, m) in enumerate(((611, 3), (624, 4), (634, 2))):                    # bamboo steamers
        for j in range(m):
            g.lathe([(.17, 0), (.17, .10), (.155, .10), (.155, .0)], X(u), .82, .95 + j * .105, flat('#d8a860', .7), 20)
            g.lathe([(.175, .085), (.178, .092), (.175, .10)], X(u), .82, .95 + j * .105, flat('#8a5a2c'), 20)
        g.lathe([(.18, 0), (.17, .03), (0, .08)], X(u), .82, .95 + m * .105, cloth('#e0b870', '#c08c48', .022), 20)
        if not K.asleep:
            K.add_ambient('steam', u, SY(1.0 + m * .105, .82), rate=1.4)
    # -------- right window: two guests and the calendar
    s = f.shop(680, 788, 138, 202, mull=(716, 752), frame='#7a1f1c', depth=2.8, wall='#d87a2c', base_mat=paint('#8a2420', .5, .4, .5), floor=tiles('#e8d8b8', .3, .3))
    s.fill(210); s.lamps(200, '#ffc080'); s.pendants((X(702), X(768)), 1.0, .30, 110, shade_='#c5302c')
    g = s.g
    g.box(s.x0, s.x1, s.y1 - .04, s.y1 - .01, 0, 1.0, paint('#a02c28', .4, .2, .3))
    for u in (702, 768):
        x = X(u)
        g.box(x - .55, x + .55, .75, 1.25, .72, .77, wood('#7a4a30'))
        g.box(x - .04, x + .04, .96, 1.04, 0, .72, iron())
        for sd in (-1, 1):
            g.lathe([(.05, 0), (.13, .08), (.14, .09), (.11, .07), (0, .06)], x + sd * .24, .95, .77, flat('#f4ead8', .2, .6), 16)
            g.tube([(x + sd * .24 - .02, .92, .84), (x + sd * .24 + .16, .90, 1.02)], .007, flat('#7a2a20'), 4)
            if not K.asleep:
                K.add_ambient('steam', u + sd * 6.7, SY(.9, .95), rate=.5)
    if not K.asleep:
        living('guest', 'towna', X(690), 1.45, -.16, 'talk', 4, 3.6, clip=(680, 703, 150, 186), wait=[2., 7.], dress=6)
        person('townd', X(780), 1.45, -.16, dress=3, flip=True)
    card(note((('1988', SLAB, 70, 44, '#c5302c'), ('YEAR OF THE', CAPS, 34, 92, INK), ('LONG NOODLE', CAPS, 40, 126, INK)), '#fff2d4', 200, 150, '#c5302c'), X(735), 1.14, .80, .60, y=s.y1 - .06, name='card sharp')
    for i, (t, p) in enumerate((('NOODLES', '2.75'), ('DUCK', '3.10'), ('BROTH', '1.25'), ('TEA', '.50'))):
        card(note(((t, CAPS, 46, 40, '#8a2420'), (p, SLAB, 48, 96, INK)), '#ffe0a0', 150, 128), X((697, 715, 755, 773)[i]), 1.24, .48, .40, y=s.y1 - .06, name='card sharp')
    if K.asleep:
        shutter(f.g, 533, 640, 138, 202, '#a8382e')
        shutter(f.g, 680, 788, 138, 191, '#a8382e')                                # not quite down: the big pot simmers till six
        light('AREA', (X(734), .55, .95), 90, '#ffa850', 3.2, (0, 0, 0), .5)
        light('POINT', (X(734), -.45, .34), 26, '#ffa850', .3)
        K.add_ambient('steam', 722, 196, rate=1.1)
        K.add_ambient('steam', 752, 196, rate=.8)
    # -------- the door, 36 wide, between two red posts
    f.door(660, 1.24, 2.1, 'shop', '#8a2420', transom=.30, number=8, glow='#ffc070')
    w = Face(520, 800, 104, d=-.05, name='fong things')
    for u in (643.5, 676.5):
        w.g.box(X(u) - .055, X(u) + .055, -.12, 0, 0, Z(138), paint('#c5302c', .35, .2, .3))
    w.picture(note((('HOT', HAND, 60, 34, '#fff2d4'), ('SLOW DOWN', HAND, 44, 82, '#ffd070')), '#8a2420', 200, 112), 596, 207.8, .60, .28)
    for k in range(3):                                                             # a short curtain in the door: heads bow, steam stays in
        curtain(w.g, X(660) - .56 + k * .38, X(660) - .56 + k * .38 + .36, 1.50, 2.02, .06, cloth('#c5302c'), 3, .012)
    w.g.tube([(X(643), .05, 2.04), (X(677), .05, 2.04)], .018, wood('#8a5a34'), 6)
    w.g.build()
    text('8', X(660), 1.76, .26, paint('#fff2d4'), SLAB, y=.03, ext=.004)
    card(note((('OPEN', SLAB, 60, 38, '#8a2420'), ('BRING HUNGER', CAPS, 32, 88, INK)), '#fff2d4', 200, 116), X(660), 1.22, .40, .23, y=.08, rot=.03, name='card sharp')
    # red knot at the door
    with grab() as o:
        g = G('knot')
        x, z = X(643.5), Z(160, -.2)
        g.tube([(x, -.2, z + .25), (x, -.2, z)], .010, flat('#d8302e'), 4)
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            g.ring(x + .06 * math.cos(a), -.2, z - .08 + .06 * math.sin(a), .035, .06, -.22, -.18, flat('#e0342e', .5), 14)
        for k in range(5):
            g.tube([(x + (k - 2) * .015, -.2, z - .16), (x + (k - 2) * .022, -.2, z - .42)], .009, flat('#d8302e'), 4)
        g.build()
    K.sprite('knot', 'sway', 643.5, SY(z + .25, -.2), o, amp=5, speed=1.1)
    # -------- sign, awning, lanterns
    f.sign(528, 792, 106, 121, "FONG'S NOODLES", SLAB, '#7a1a18', '#ffd45a', 'brass', depth=.24, fit=.62, h=.42)
    for u in (560, 760):                                                           # painted bowls on both sides of the name
        g, x, z = f.g, X(u), Z(114, -.26)
        g.slab([(x + .24 * math.cos(a), z + .24 * math.sin(a) + .02) for a in [math.pi + math.pi * k / 12 for k in range(13)]], -.275, -.255, paint('#f4ead4', .4, .1, .2))
        for k in range(4):
            g.tube([(x - .15 + k * .1, -.27, z + .03), (x - .12 + k * .1, -.27, z + .09), (x - .17 + k * .1, -.27, z + .15)], .012, flat('#ffd45a'), 5)
    for a, b_ in ((533, 640), (680, 788)):                                         # gold lines on the panels
        for k in range(3):
            q = a + 3 + k * (b_ - a - 3) / 3
            if not (a == 533 and k == 1):
                x0, x1 = X(q), X(q + (b_ - a - 3) / 3 - 3)
                for c in ((x0, x1, Z(212), Z(212) + .025), (x0, x1, Z(204.5), Z(204.5) + .025), (x0, x0 + .025, Z(212), Z(204.5)), (x1 - .025, x1, Z(212), Z(204.5))):
                    f.g.box(c[0], c[1], -.07, -.055, c[2], c[3], paint(GOLD, .4, .4, .4))
    f.awning(526, 794, 123, .85, .34, '#c8302e', '#f4e4c4', .30, .14)
    with grab() as o:
        g = G('lanterns')
        for i, u in enumerate((546, 580, 614, 706, 740, 774)):
            x, z, y = X(u), Z(146.5, -.62), -.62
            g.tube([(x, y, z + .4), (x, y, z + .14)], .006, iron(), 4)
            g.lathe([(.05, .15), (.05, .13), (.13, .08), (.155, 0), (.13, -.08), (.05, -.13), (.05, -.15)], x, y, z, emit('#ff4a2c', 3.4, 1.9) if i in (1, 4) and K.asleep else cloth('#a83426') if K.asleep else emit('#ff4a2c', 2.2, 1.25), 18)
            if K.asleep and i in (1, 4):                                          # two of six still burn
                light('POINT', (x, y - .25, z - .1), 34, '#ff6a3a', .12)
            g.lathe([(.055, .17), (.055, .13)], x, y, z, flat(GOLD), 12)
            g.lathe([(.055, -.13), (.055, -.17)], x, y, z, flat(GOLD), 12)
            g.tube([(x, y, z - .17), (x, y, z - .30)], .014, flat('#e8a030'), 5)
        g.build()
    if not K.asleep:
        K.glow(660, 176, 100, '#ffb060', .12)
    K.glow(580, 147, 60, '#ff6a4a', .14, flicker='flame')
    K.glow(740, 147, 60, '#ff6a4a', .14, flicker='flame')
    f.done()
    # -------- upstairs: two old canal houses that share one kitchen
    zb = Z(104)
    a = Face(520, 663, 56, CORAL, trim=T, base=zb, name='fong left')
    a.win(543, 68, 15, 29, lit=True, fill='person', head='hood')
    a.win(569, 68, 15, 29, fill='nets', head='hood')
    a.win(614, 68, 15, 29, fill='plant', head='hood')
    a.win(640, 68, 15, 29, fill='blind', head='hood')
    a.planter(614, 98)
    a.planter(543, 98) if not K.asleep else radio(K, 541)
    a.picture(bowl(), 591.5, 83, .74, .98, fade=.22)
    a.cornice(58, h=.18, proj=.16, teeth=False, mat=T)
    a.done()
    gable('fong neck', 520, 663, 56, 0, 'neck', CORAL, '#f0e4cc', (591.5, 26, 15, 22), roof='#9a4a3a', lit=True, fill='lamp', head='stone', cloth_='#3a7a7a').done()
    b = Face(665, 800, 58, OCHRE, trim=T, base=zb, name='fong right')
    b.win(682, 70, 15, 28, fill='cat', head='hood', cloth_='#a8483c')
    b.win(783, 70, 15, 28, lit=True, fill='tv', head='hood')
    b.win(732.5, 70, 17, 28, fill='curtain', head='hood', cloth_='#5a7a9a')
    b.cornice(60, h=.18, proj=.16, teeth=False, mat=T)
    b.done()
    gable('fong bell', 665, 800, 58, 4, 'bell', OCHRE, '#f0e4cc', (732.5, 27, 19, 25), roof='#5a6470', lit=True, fill='person', head='stone').done()
    sofa(K)
    g = G('fong roof')
    chimney(g, 664, 40, 2.3, .8, 1.5, 3, smoke=True)
    aerial(g, 790, 52, 1.6, 1.7, .4)
    g.build()
    g = Face(520, 800, 56, name='fong pipes')
    g.pipe(522.5, 60)
    g.g.tube([(X(664), -.10, Z(60)), (X(664), -.10, Z(105))], .055, galv(), 8)                # ends in the gutter behind the sign
    g.g.box(X(664) - .12, X(664) + .12, -.20, 0, Z(64), Z(57), galv())
    g.ac(795, 92)
    g.g.build()
    # tea sign
    with grab() as o:
        g = G('tea')
        x, z, y = X(794), Z(146, -.6), -.60
        g.lathe([(0, -.03), (.30, -.03), (.30, .03), (0, .03)], x, y, z - .34, paint('#2f7a5a', .4, .2, .3), 24, 'y')
        g.ring(x, 0, z - .34, .27, .31, y - .045, y - .02, paint(GOLD, .4, .2, .3), 26)
        for q in (-.1, .1):
            g.tube([(x + q, y, z), (x + q, y, z - .06)], .010, iron(), 4)
        g.build()
        text('TEA', x, z - .34, .24, paint('#fff2d4'), SLAB, y=y - .05, ext=.01)
    K.sprite('tea', 'sway', 794, SY(z, y), o, amp=3.2, speed=1.1)
    g = G('tea arm')
    g.tube([(X(794), -.02, z + .02), (X(794), -.72, z + .02)], .018, iron(), 6)
    g.build()
    # at the foot of the wall
    g = G('fong foot')
    wt.sack(g, X(530), -.28, 0, .9)
    st.crates(g, 543, 218, 2, ('#3a7a5a', '#c8402e'), fill='bottles')
    pottery(g, X(684), -.24, 0, .16, 'bush')
    st.bike(g, 758, 217.5, c='#d8a03a')
    g.build()


def shutter(g, u0, u1, y0, y1, c):
    """a roller shutter in front of a window; y1 = how far it is down"""
    a, b, z1, z0 = X(u0) - .05, X(u1) + .05, Z(y0), Z(y1)
    M, n = paint(c, .55, .45, .6, under='#6a5a50'), int((z1 - z0) / .105)
    for i in range(n):
        q = z0 + (z1 - z0) * i / n
        g.prism([(-.075, q), (-.075, q + .012), (-.115, q + .05), (-.075, q + .098)], a, b, M)
    g.box(a, b, -.12, -.06, z0 - .06, z0, iron())
    for x in (a - .05, b):
        g.box(x, x + .05, -.13, 0, Z(202), z1, iron())


def radio(K, u):
    """somebody over the noodles cannot sleep either; the little radio on the sill knows what is on at this hour"""
    g, x, z, d = G('radio'), X(u), Z(97) + .03, -.13
    g.box(x - .24, x + .24, d - .02, d + .13, z, z + .29, paint('#c8402e', .3, .1, .2))
    g.box(x - .20, x + .02, d - .03, d - .02, z + .05, z + .23, flat('#3a2a26'))
    for i in range(4):
        g.box(x - .19, x + .01, d - .036, d - .03, z + .07 + i * .042, z + .085 + i * .042, flat('#c8b08a'))
    g.box(x + .05, x + .21, d - .03, d - .02, z + .14, z + .23, emit('#ffd070', 6, 3.6))
    g.ball(x + .13, d - .03, z + .08, .035, brass(), 8)
    g.tube([(x + .18, d + .05, z + .28), (x + .46, d + .05, z + .74)], .009, steel(), 4)
    g.build()
    K.glow(u, 92, 20, '#ffc060', .16, 'slow')


def sofa(K):
    """three neighbours measured the window. Nobody measured the sofa"""
    g = G('sofa beam')
    x, y, z = hoist(g, 732.5, 21, 1.35)
    g.tube([(X(795), -.10, Z(196, -.1)), (X(795), -.10, Z(186, -.1))], .03, iron(), 6)
    g.build()
    V, V2, L = cloth('#c8483c'), cloth('#d86a54'), wood('#6a4430')
    with grab() as o:
        g = G('sofa')
        zs = Z(88, y)
        a, b = x - 1.18, x + 1.18
        g.box(a, b, y - .42, y + .42, zs + .10, zs + .34, V)                       # frame
        g.slab([(a + .02, zs + .3), (b - .02, zs + .3), (b - .02, zs + .78), (x + .6, zs + .90), (x - .6, zs + .90), (a + .02, zs + .78)], y + .18, y + .42, V)
        for k in range(3):
            q = a + .24 + k * .635
            g.box(q, q + .60, y - .44, y + .2, zs + .34, zs + .48, V2)
            for j in range(2):
                g.ball(q + .3, y + .17, zs + .60 + j * .14, .02, flat(GOLD), 6)
        for q in (a, b - .24):
            g.box(q, q + .24, y - .46, y + .42, zs + .10, zs + .56, V)
            g.lathe([(0, 0), (.14, 0), (.14, .86), (0, .86)][::-1], q + .12, y - .47, zs + .58, V, 16, 'y')
        for q in (a + .12, b - .12):
            g.lathe([(.03, 0), (.05, .10)], q, y - .36, zs, L, 8)
        g.box(x + .30, x + .74, y - .40, y - .28, zs + .48, zs + .80, cloth('#f0c050'))
        for q in (-.72, .72):                                                      # slings and rope
            g.tube([(x + q, y - .47, zs + .08), (x + q, y - .47, zs + .5), (x, y, zs + 1.62), (x + q, y + .44, zs + .9), (x + q, y + .44, zs + .08), (x + q, y - .47, zs + .08)], .016, wt.manila(), 5)
        g.tube([(x, y, zs + 1.62), (x, y, z + .1)], .018, wt.manila(), 5)
        wt.gull(g, x - .34, y - .1, zs + .48, True, 'sleep' if K.asleep else 'stand')
        g.build()
        card(note((('THIS SIDE', SLAB, 40, 34, '#c8402e'), ('UP', SLAB, 58, 88, '#c8402e')), '#e8dcc0', 180, 124), x, zs + .22, .62, .30, y=y - .435, rot=math.pi, name='card sharp')
    K.sprite('sofa', 'sway', 732.5, SY(z, y), o, amp=1.7, speed=.42)
    g = G('sofa line')
    g.tube([(x + .06, y, z + .06), (X(795), -.12, Z(188, -.12))], .012, wt.manila(), 4)
    g.build()


# ================================================================================================= the stalls
def pole_string(K, us, y0, name, seed):
    """poles with bulbs and small flags from one to the next"""
    g = G('market poles')
    for u, y in us:
        g.lathe([(.05, 0), (.035, Z(y, 1.7) - .1), (.07, Z(y, 1.7) - .05), (0, Z(y, 1.7) + .05)], X(u), 1.7, 0, paint(CREAM, .5, .4, .4), 10)
    g.build()
    for i, ((a, ya), (b, yb)) in enumerate(zip(us, us[1:])):
        wt.bulb_string(K, [(a, ya + 9), (b, yb + 9)], 9, 12, d=1.68, name=f'{name}b{i}' if i == 0 else None)
        m = (a + b) / 2
        ym = (ya + yb) / 2 + 13
        wt.pennants(K, (a, ya + 1), (m, ym - 4), 5, d=1.7, name=f'{name}p{i}a')
        wt.pennants(K, (m, ym - 4), (b, yb + 1), 5, d=1.7, name=f'{name}p{i}b')


def stalls_one(K):
    wt.stall(K, 832, 'spice', 58, .10, name='spicer', h=2.62)
    wt.stall(K, 911, 'cloth', 84, .62, sign=' ', h=2.95, roof='gable')
    wt.stall(K, 992, 'watches', 58, .30, name='clocks', h=2.70)
    wt.stall(K, 1050, 'tapes', 52, .05, h=2.88, roof='gable')
    pole_string(K, [(806, 76), (930, 62), (1074, 80)], 0, 'one', 3)
    g = G('one foot')
    wt.sack(g, X(812), -.18, 0, .8, 'pippins')
    wt.sack(g, X(868), -.15, 0, .9)
    wt.basket(g, X(1019), -.22, 0, .2, .22, 'bread')
    wt.gull(g, X(1062), .3, 3.22, True, 'cry')
    g.build()
    wt.chalkboard(K, 1080, 218, ('MARKET', 'FRI  6 - 6', 'SAT  6 - 6', 'SUN  SORRY'), .62, .95)


def stalls_two(K):
    wt.stall(K, 1373, 'flowers', 60, .05, name='blooms', h=2.70)
    wt.stall(K, 1455, 'tools', 84, .62, sign=' ', h=2.92, roof='gable')
    wt.stall(K, 1530, 'cheese', 56, .32, name='cheesy', h=2.66)
    wt.stall(K, 1584, 'crabs', 46, .05, h=2.86, gulls=1)
    st.tree(K, 1350, SY(0, 2.3), 6.5, 1.6, c=('#3f7a40', '#86aa50'))
    st.tree(K, 1362, SY(0, 2.5), 6.1, 1.5, c=('#4a8444', '#9aba58'), name='tree2 noink')
    pole_string(K, [(1398, 70), (1488, 84), (1592, 68)], 0, 'two', 4)
    g = G('two foot')
    wt.flower_bucket(g, X(1338), -.22, 0, 1)
    wt.fish_boxes(g, 1414, 217, 3)
    wt.basket(g, X(1597), -.2, 0, .2, .2, None)
    g.build()


# ================================================================================================= HOLLIS BOOKS, x 1080..1340
def night_cat(K, x, y, z):
    """by day she sleeps here. At night she is on duty: a dark shape on the pile of books and two green eyes that follow the street"""
    C, n = flat('#7a4422', .9), 6
    g = G('person night cat')
    g.lathe([(0, 0), (.13, .01), (.145, .10), (.10, .24), (.06, .31), (0, .33)], x, y, z, C, 14)
    g.tube([(x + .11, y, z + .03), (x + .26, y - .04, z + .02), (x + .30, y - .06, z - .10), (x + .27, y - .06, z - .20)], [.034, .032, .028, .016], C, 7)
    g.build()
    heads = []
    for i in range(n):                                                             # looks left, ahead, right; blinks
        with grab() as o:
            q, dx = G('person night cat head'), (-.05, -.02, .03, .03, .0, .0)[i]
            q.ball(x + dx * .4, y - .05, z + .39, .098, C, 12)
            for sd in (-1, 1):
                q.poly([(x + dx * .4 + sd * .092, y - .05, z + .43), (x + dx * .4 + sd * .022, y - .06, z + .475), (x + dx * .4 + sd * .074, y - .05, z + .56)], C, False)
                e = x + dx * .4 + dx * .6 + sd * .050
                if i == 4:
                    q.tube([(e - .022, y - .15, z + .40), (e, y - .152, z + .392), (e + .022, y - .15, z + .40)], .006, flat('#1c1210'), 4)
                else:
                    q.ball(e, y - .145, z + .402, .038, emit('#7dff6a', 6, 3.4), 10)
                    q.ball(e + dx * .12, y - .172, z + .402, .010, flat('#10200c'), 6, rz=.028)
            q.build()
        heads.append(o)

    def pose(i):
        k = (1, 1, 4, 1, 0, 0, 0, 1, 2, 2, 4, 2, 1, 1)[i]
        for j, o in enumerate(heads):
            for p in o:
                p.hide_render = j != k
    pose(0)
    K.anim('cat', geo.bounds([p for o in heads for p in o], 1.), 14, 3, pose, wait=[1.5, 4.])


def hollis(K):
    SAGE, T, GREEN = stucco('#9dbb92', .5, .3, '#8a9a80', .2), stone('#f2ecda'), paint('#4a9478', .4, .3, .4)
    f = Face(1080, 1340, 62, SAGE, trim=T, name='hollis')
    f.plinth(.42, .03)
    # -------- left window: the cat lives here
    s = f.shop(1109, 1190, 137, 200, mull=(1149,), frame='#1f5a48', depth=2.6, wall='#6a4a34', base_mat=GREEN, floor=wood('#8a5a3a'))
    s.fill(210); s.lamps(260, '#ffd098')
    g = s.g
    for k in range(6):
        z = .1 + k * .42
        g.box(s.x0, s.x1, s.y1 - .30, s.y1 - .02, z - .03, z, wood('#7a4e30'))
        sf._books(g, s.x0 + .02, s.x1 - .02, z, s.y1 - .28, .38)
    g.box(s.x0, s.x1, .33, 1.0, 0, .60, wood('#8a5a3a'))
    r = random.Random(9)
    for u, n in ((1114, 9), (1141, 6), (1155, 11), (1168, 7), (1182, 10)):         # piles in the window
        zz = .60
        for k in range(n):
            w_, h = r.uniform(.15, .19), r.uniform(.035, .06)
            e = r.uniform(-.03, .03)
            g.box(X(u) - w_ + e, X(u) + w_ + e, .42, .74, zz, zz + h, flat(r.choice(sf.BOOKC), .6))
            zz += h + .001
    zz = .60
    for k, c in enumerate(('#7a2c30', '#2c4a6a', '#c89a3c', '#2f5a48')):
        g.box(X(1128) - .34, X(1128) + .34, .42, .80, zz, zz + .075, flat(c, .6))
        g.quad(X(1128) - .20, X(1128) + .20, zz + .025, zz + .05, .417, flat('#e8c060'))
        zz += .077
    if K.asleep:
        night_cat(K, X(1128), .44, zz)
    else:
        sf._sleeping_cat(K, X(1128), .44, zz, '#e88a38', 'cat', .98)
    light('POINT', (X(1128), .36, zz + .5), 16 if K.asleep else 14, '#a8d8e8' if K.asleep else '#ffe0b0', .06)
    f.picture(note((('CAT NOT', CAPS, 46, 38, INK), ('FOR SALE', CAPS, 46, 88, '#c8402e')), '#fff4d8', 180, 124), 1128, 196.5, .34, .20, out=.02)
    # -------- right window: somebody who came in for five minutes in spring
    s = f.shop(1231, 1329, 137, 200, mull=(1280,), frame='#1f5a48', depth=2.6, wall='#6a4a34', base_mat=GREEN, floor=wood('#8a5a3a'))
    s.fill(190); s.lamps(240, '#ffd098')
    g = s.g
    for k in range(6):
        z = .1 + k * .42
        g.box(s.x0, X(1300), s.y1 - .30, s.y1 - .02, z - .03, z, wood('#7a4e30'))
        sf._books(g, s.x0 + .02, X(1300), z, s.y1 - .28, .38)
    for sd in (0, .34):                                                            # ladder
        g.tube([(X(1268) + sd, 1.5, 0), (X(1268) + sd, s.y1 - .36, 2.5)], .022, wood('#b8854e'), 6)
    for k in range(8):
        q = (k + 1) / 9
        g.tube([(X(1268), 1.5 + (s.y1 - 1.86) * q, 2.5 * q), (X(1268) + .34, 1.5 + (s.y1 - 1.86) * q, 2.5 * q)], .016, wood('#b8854e'), 5)
    AR = cloth('#3f6a5a')
    g.box(X(1306) - .42, X(1306) + .42, 1.0, 1.5, 0, .5, AR); g.box(X(1306) - .42, X(1306) + .42, 1.42, 1.6, .5, 1.25, AR)
    living('reader', 'townb', X(1306), 1.25, -.22, 'talk', 4, 2.4, clip=(1290, 1324, 146, 196), wait=[5., 12.], dress=5)
    wt.table_lamp(g, X(1290), .62, .60, '#2f8a5a')
    if K.asleep:                                                                   # it is only one more chapter
        light('POINT', (X(1294), .80, 1.45), 95, '#ffd08a', .15)
    g.box(s.x0, s.x1, .33, .85, 0, .60, wood('#8a5a3a'))
    for i, u in enumerate((1238, 1249, 1261, 1274, 1312, 1322)):                   # new arrivals on stands
        card(art2d.cover(20 + i), X(u), .60 + .22, .27, .38, y=.50, rot=r.uniform(-.05, .05), name='card sharp')
    f.picture(note((('CLOSED', SLAB, 46, 36, '#c8402e'), ('WEDNESDAYS', CAPS, 44, 82, INK), ('THEY ARE FOR READING', CAPS, 26, 118, INK)), '#fff4d8', 200, 140, '#1f5a48'), 1252, 158, .60, .42, .03, out=.02)
    f.door(1210, 1.24, 2.12, 'glass', '#1f5a48', transom=.30, number=42, glow='#ffd090')
    for a, b_ in ((1109, 1190), (1231, 1329)):                                     # panels under the windows
        for k in range(3):
            q = a + 3 + k * (b_ - a - 3) / 3
            f.g.box(X(q), X(q + (b_ - a - 3) / 3 - 3), -.075, -.05, Z(212), Z(203.5), paint('#7ab898', .45, .3, .4))
    card(note((('OPEN', SLAB, 60, 38, '#1f5a48'), ('MIND THE CAT', CAPS, 34, 88, INK)), '#fff4d8', 200, 116), X(1210), 1.36, .42, .24, y=.08, rot=-.03, name='card sharp')
    curtain(f.g, X(1210) - .5, X(1210) + .5, 1.62, 2.02, .20, cloth('#f0e4cc'), 7, .02)
    f.pilasters((1084, 1194, 1226, 1336), 136, 210, .20)
    f.sign(1088, 1332, 106, 121, 'HOLLIS BOOKS', RYE, '#143f34', '#f0c860', 'brass', depth=.22, fit=.58, h=.44)
    f.awning(1088, 1332, 123, .85, .34, '#2f6e56', '#3c7e64', .30, .25, vc='#1c4a3c', label='OLD BOOKS   -   NEW BOOKS   -   BOOKS ABOUT TO BE OLD')
    # -------- upstairs: Hollis lives with the ones he could not sell
    f.win(1102, 72, 17, 28, fill='curtain', head='hood', cloth_='#c89a50')
    f.win(1140, 72, 17, 28, fill='nets', head='hood')
    f.win(1280, 72, 17, 28, lit=True, fill='lamp', head='hood', cloth_='#7a4a6a')
    f.win(1318, 72, 17, 28, fill='plant', head='hood')
    h = f.hole(1174, 1200, 70, 102)
    G_ = f.g
    for a, b_, c, e in ((h[0], h[0] + .06, h[2], h[3]), (h[1] - .06, h[1], h[2], h[3]), (h[0], h[1], h[3] - .07, h[3])):
        G_.box(a, b_, .02, .12, c, e, T)
    G_.box(h[0] - .1, h[1] + .1, -.10, .14, h[2] - .10, h[2], T)
    z = h[2]
    while z < h[3] - .06:                                                          # the window the books have eaten
        t = r.uniform(.05, .085)
        G_.box(h[0] + .07 + r.uniform(0, .10), h[1] - .07 - r.uniform(0, .10), .10 + r.uniform(0, .05), .4, z, z + t - .003, flat(r.choice(sf.BOOKC), .6))
        z += t
    h = f.hole(1220, 1246, 70, 102)
    for a, b_, c, e in ((h[0], h[0] + .06, h[2], h[3]), (h[1] - .06, h[1], h[2], h[3]), (h[0], h[1], h[3] - .07, h[3])):
        G_.box(a, b_, .02, .12, c, e, T)
    G_.box(h[0] - .1, h[1] + .1, -.10, .14, h[2] - .10, h[2], T)
    G_.box(h[0], h[1], 1.0, 1.05, h[2] - .5, h[3], flat('#c89860'))
    if not K.asleep:
        light('POINT', (X(1233), .5, h[3] - .1), 40, '#ffd090', .1)
        living('upstairs', 'townd', X(1233), .45, h[2] - .75, 'talk', 4, 2.6, clip=(1221, 1245, 72, 102), wait=[3., 8.], dress=7)
    f.planter(1280, 101); f.planter(1102, 101, flowers=False)
    f.cornice(63, h=.30, proj=.26, teeth=True, mat=T)
    f.roof(2.0)
    f.done()
    gable('hollis gable', 1132, 1288, 60, 2, 'step', SAGE, '#f2ecda', (1210, 24, 17, 26), roof='#8a4a3c', style='arch', lit=True, fill='shelf').done()
    g = G('hollis roof')
    chimney(g, 1108, 58, 1.2, .8, 1.1, 2, smoke=True)
    aerial(g, 1312, 58, 1.2, 1.7, style='v')
    g.build()
    # weathervane: an open book that always turns to the wind
    with grab() as o:
        g = G('vane')
        x, z, y = X(1210), Z(-9, .15), .15
        BR = flat('#e8b040', .3, .6)
        g.poly([(x, y, z), (x - .30, y, z + .10), (x - .30, y, z + .36), (x, y, z + .26)], BR); g.poly([(x, y, z), (x, y, z + .26), (x + .30, y, z + .36), (x + .30, y, z + .10)], BR)
        g.build()
    K.sprite('vane', 'sway', 1210, SY(z, y), o, amp=6, speed=.5)
    w = Face(1080, 1340, 62, name='hollis bills')
    poster(w, 1096.5, 179, 'eli_gone_b', K)
    w.picture(note((('POETRY', SLAB, 40, 34, '#1f5a48'), ('TUESDAY, 8.', CAPS, 40, 78, INK), ('BRING A CUSHION', CAPS, 30, 114, INK)), '#e8f0d8'), 1096.5, 158, .46, .34, -.03)
    w.pipe(1081.5, 66); w.star(1160, 66 + 40, .13); w.star(1262, 106, .13)
    w.g.build()
    K.glow(1210, 172, 90, '#ffc070', .12) if not K.asleep else K.glow(1294, 172, 44, '#ffc070', .14)
    # bargain box
    g = G('bargain')
    x0, x1, W = X(1147), X(1187), wood('#a07048')
    g.box(x0, x1, -.52, -.12, .40, .46, W)
    for a, b_, c, e in ((x0, x1, -.52, -.49), (x0, x1, -.15, -.12), (x0, x0 + .03, -.52, -.12), (x1 - .03, x1, -.52, -.12)):
        g.box(a, b_, c, e, .46, .62, W)
    for a in (x0 + .05, x1 - .10):
        for c in (-.50, -.17):
            g.box(a, a + .05, c, c + .04, 0, .40, W)
    sf._books(g, x0 + .05, x1 - .05, .48, -.46, .32)
    g.build()
    card(note((('3 FOR 1.00', SLAB, 60, 50, '#fff4d8'),), '#c8402e', 300, 96), (x0 + x1) / 2, .38, 1.0, .30, y=-.535, name='card sharp')
    q = G('hollis bike')
    st.bike(q, 1300, 217.5, c='#3a7a5a', flip=True)
    pottery(q, X(1236), -.22, 0, .17, 'fern')
    q.build()


# ================================================================================================= ground and foreground
def setts(c='#a2988a', w=.46, d=.88):
    """big worn setts whose joints are filled with sand: soft enough to fight on"""
    s = mats.Sh('setts')
    uv, base = s.warp(s.uv(), 2.0, .07), lin(c)
    r, j = s.bricks(uv, w, d, .020, .5, .9)
    f, big = s.noise(uv, 22., 4, .7), s.noise(s.uv(), .35, 3, .55)
    col = s.mix(r, lin(shade(c, -.07)), lin(shade(c, .06)))
    col = s.mix(.25, col, s.times(col, s.mix(f, (.7,) * 3, (1.3,) * 3)))
    col = s.mix(s.smooth(big, .35, .7), s.times(col, (.86, .90, .96)), col)
    col = s.mix(s.mul(s.smooth(j, .2, .8), .55), col, lin(shade(c, -.42)))
    h = s.sub(s.mul(f, .2), s.mul(j, .9))
    return s.pbr(s.hue(col), .8, normal=s.bump(h, .5, .02), spec=.3)


def ground(K):
    a, b = st.ends(K)
    st.floor(K, setts('#a2988a'), y1=345, back=3.1, name='setts')
    g = G('gutter')
    STN = stone('#a89e8c', blocks=(1.2, 9.))
    g.box(X(a), X(b), D(351), D(345), -.3, .015, STN)
    g.box(X(a), X(b), D(400), D(351), -.3, .0, slabs('#948c80', 1.2, 3.2, .1))
    g.build()
    floor_card(compass(), X(370), D(288), 4.4, 4.4 * 1.32, fade=.5, name='floor noink flat')
    g = G('cart rail noink')                                                       # the old cart rails, trodden smooth
    for y in (252, 262):
        g.box(X(a), X(b), D(y) - .035, D(y) + .035, 0, .004, metal('#8a8478', .5, .2, .4, .3))
    g.build()
    for u, y, w, h in ((150, 326, 46, 9), (660, 306, 40, 8), (1090, 326, 48, 9), (1520, 316, 44, 8), (820, 284, 30, 6)):
        st.puddle(K, u, y, w, h, z=0., tint='#6f9aa4')
    for u in (90, 700, 1290):
        st.drain(K, u, 344)
    st.litter(K, 0, 1600, 46, ('wall', 'low'))
    st.leaves_(K, 1350, 226, 26, 60)
    st.leaves_(K, 900, 246, 12, 60, c=('#7aa040', '#a8c060', '#c86a2a'))
    st.leaves_(K, 470, 234, 9, 40, c=('#e8748a', '#f0c050'))
    for u in (2, 219, 522, 802, 1078, 1342):
        st.weeds(K, u, 8, 8)
    st.chalk(K, 'cat', 1172, 232, 22, 13)


def front(K):
    """dark things on our side of the street, out of focus; the wall under the arch stays free of them"""
    d = D(384)

    def piece(name, at, fn, **k):
        with grab() as o:
            g = G('fg ' + name)
            fn(g)
            g.build()
        K.front(name, at, o, **k)

    def bollards(g):
        for u in (258, 344):
            wt.bollard(g, u, 384, 'iron', .85)
        wt.rope(g, (X(258), d, .68), (X(344), d, .68), .30, .045)

    def crates(g):
        for i, (du, z, f) in enumerate(((0, 0, 'oranges'), (27, 0, 'carrots'), (3, .36, 'leeks'), (28, .36, 'apples'), (14, .72, 'bananas'))):
            wt.fruit_crate(g, X(890 + du), d + .02 * i, z, .90, .5, .34, f)
        wt.basket(g, X(944), d - .1, 0, .40, .52, 'apples')

    def books(g):
        W = wood('#8a5a3a')
        g.box(X(1172), X(1240), d - .2, d + .2, 0, .08, W); g.box(X(1172), X(1240), d - .2, d + .2, .52, .60, W); g.box(X(1172), X(1240), d + .16, d + .2, .08, .52, W)
        for u in (1172, 1238):
            g.box(X(u), X(u + 2), d - .2, d + .2, 0, 1.0, W)
        sf._books(g, X(1175), X(1237), .08, d - .16, .42)
        sf._books(g, X(1175), X(1237), .60, d - .16, .42)

    def blooms(g):
        for i, u in enumerate((1352, 1370, 1388)):
            wt.flower_bucket(g, X(u), d + .1 * (i % 2), 0, (1, 6, 3)[i], 1.7)

    def barrels(g):
        for u, h in ((34, 1.0), (60, .8)):
            g.lathe([(.30, 0), (.38, h * .3), (.40, h * .5), (.38, h * .7), (.31, h), (.27, h), (.27, h - .05), (0, h - .05)], X(u), d, 0, wood('#8a5a3a', along='z'), 20)
            for t in (.12, .34, .66, .88):
                g.lathe([(.385 if .2 < t < .8 else .345, h * t - .03), (.395 if .2 < t < .8 else .355, h * t), (.385 if .2 < t < .8 else .345, h * t + .03)], X(u), d, 0, iron(), 20)
        wt.rope_coil(g, X(60), d, .78, .22, 4)

    piece('barrels', [(47, 384)], barrels, parallax=1.3)
    piece('bollards', [(300, 384)], bollards, parallax=1.25)
    piece('cart', [(690, 384)], lambda g: wt.handcart(g, 690, 384, 'veg'), parallax=1.25)
    piece('crates', [(908, 384)], crates, parallax=1.3)
    piece('books', [(1206, 384)], books, parallax=1.25)
    piece('blooms', [(1370, 384)], blooms, parallax=1.3)
    piece('pots', [(1500, 384)], lambda g: wt.pot_stack(g, 1500, 384, 6), parallax=1.25)
    st.fg_bunting(K, [(700, 0), (1290, 0)], 9., parallax=1.12)


def build(K):
    if canal_market.fall(K, awake=(543,)):
        canal_market.pool(145, 240, 700, wide=74)                                  # Pell's wall lamp
        canal_market.pool(960, 280, 420, '#9fd0e8', 120)                           # and the moon, where the roofs let it through
    ground(K)
    water_view(K)
    warehouse(K)
    arch(K)
    mural_wall(K)
    fong(K)
    stalls_one(K)
    hollis(K)
    stalls_two(K)
    front(K)
    if K.asleep:
        canal_market.moon(K, 470, 10)
    else:
        K.add_life('birds', y=[14, 70], rate=.07)
        K.add_life('pigeons', x=1264, y=232.5, count=4)
        K.add_life('pigeons', x=228, y=231.6, count=4)
    K.add_ambient('paper', 700, 300, w=500)
