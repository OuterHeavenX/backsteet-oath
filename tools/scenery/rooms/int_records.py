"""Rosie's Records: Rosie's whole life, alphabetically.

The picture: a wall of record spines up to the tin ceiling, filed not by bands but by Rosie's life (ARGUMENTS, BREAKFASTS,
CHA-CHA, DIVORCE (BRIEF) ..). Left of it the violet radio booth glows like a lantern, right of it stairs with fairy lights go up to the roof.
The light: lamps, amber and low, against the last pink of Kettle Street in the shop window on the left; the walls are deep teal.

Small stories
* The dividers from A to Z. T is TESS. G has a letter and nothing else.
* Rosie's portrait with a dried flower; her tape machine stands under it and still runs.
* The cable of a pirate station: from the booth along the skirting, under every obstacle, up the stairs. Everybody sees it, nobody mentions it.
* A request note FOR N. on the pane of the booth.
* The frame of the roof door: a child's pencil marks, T. 1969 to 79 on the right; on the left lower and much older ones, G. 1933 to 39.
  Nobody explains them until Act IV. State mark_n adds a third, fresh and crooked."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit.arch import *
from scn import geo
from scn.all import *

FOOT = 196.
PREVIEW = ['nico', 'tess', 'dogs_brawler', 'townb', 'grays_heavy']
LOOK = dict(ins.LOOKS['warm'], exposure=1.27, shadow_tint='#34306c', light_tint='#ffc478', tint=.12, bloom=.5)
META = dict(rim=dict(color='#ffcf98', dir=[.6, .6], strength=.40), cast_shadow=dict(dir=[.35, .30], alpha=.16),
            grade=dict(lift='#0c0814', gain='#fffaf0', saturation=1.03, contrast=1.02, vignette=.20))
LIGHTMAP = dict(level=.88, floor=.60, tint=(1.03, 1., .96))
CLOSED = 'stage==a4_tell | stage==a4_fair | stage==a4_date | stage==a4_sunrise'      # the long evening of Act IV: no customers
STATES = dict(
    on_air=dict(region=(70, 330, -28, 240), requires='tess_raid_done | stage>=floodgate'),       # "The ON AIR bulb lights up red"
    raid=dict(region=(136, 562, 52, 338), requires='stage==tess_raid'),
    mark_n=dict(region=(608, 624, 138, 172), requires='act4_done'),
    hatch=dict(region=(400, 484, 184, 246), requires='gate:line & sx_hatch'),                    # a lid, a hole, 41 steps, and the suitcase beside it
    wed_photo=dict(region=(506, 533, 60, 90), requires='act4_done & ah:wed'),                    # the empty place on the wall
    bag_door=dict(region=(98, 138, 192, 238), requires='act4_done & !ah:off>=3', entry=True),    # it stands by the street door until she says something about it,
    bag_hook=dict(region=(543, 577, 126, 168), requires='act4_done & ah:off>=3', entry=True),    # then it hangs upstairs, or nearly
    feather=dict(region=(350, 376, 204, 238), requires='act4_done & ah:off>=8', entry=True),     # there was a gull in the kitchen
    mic_plug=dict(region=(258, 340, 198, 252), requires='act4_done & ah:off==9 & ah:m75 & lamps>=88', entry=True),       # only on the evening of the tenth moment
)

MARK, BEBAS, SLAB, RYE, PAC = 'PermanentMarker-Regular.ttf', 'BebasNeue-Regular.ttf', 'AlfaSlabOne-Regular.ttf', 'Rye-Regular.ttf', 'Pacifico-Regular.ttf'
OAK, DARK = '#8a5430', '#5a3222'
LIFE = (('A', 'ARGUMENTS'), ('B', 'BREAKFASTS'), ('C', 'CHA-CHA'),
        ('D', 'DIVORCE (BRIEF)'), ('E', 'EVENINGS OFF'), ('F', 'FIRST FLAT'),
        ('G', ''), ('H', 'HANGOVERS'), ('I', 'INSOMNIA'),
        ('J', 'JUST DANCING'), ('K', 'KETTLE STREET'), ('L', 'LANDLORDS'),
        ('M', 'MOTHER, MINE'), ('N', 'NIGHT TRAMS'), ('O', 'ONE MORE'),
        ('P', 'PARADES'), ('Q', 'QUIET, PLEASE'), ('R', 'RAIN'),
        ('S', 'SUNDAYS'), ('T', 'TESS'), ('U', 'UNCLES'), ('V', 'VELVET FARE'),
        ('W', 'WEDDINGS'), ('X', '(EXES)'), ('Y', 'YES'), ('Z', 'ZZZ'))
ROWS = (3, 3, 3, 3, 3, 3, 4, 4)


def light(K):
    ins.light(K, 'warm', floor=1.18, wall=1.1, high=1.5, pools=[(66, .55), (200, .5), (384, .85), (515, .9), (590, .5)])


class own:
    """a part with its own dice, so that a story state cannot shift what is built after it"""
    def __init__(s, K, seed):
        s.K, s.seed = K, seed

    def __enter__(s):
        s.old, s.K.rng = s.K.rng, random.Random(s.seed)
        return s.K.rng

    def __exit__(s, *a):
        s.K.rng = s.old


# ================================================================================================= pictures
@art2d.cached
def spines_png(seed, w=1200, h=84, gaps=0.):
    """one shelf of records from the side: hundreds of thin backs, runs of one colour where one label or one mood lasted a while"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), '#1c1218')
    d = ImageDraw.Draw(im)
    pal = ['#c8483a', '#e8dcc0', '#d8a03a', '#3a7a86', '#2a4a7a', '#7a3a5a', '#e8c890', '#5a8a5a', '#d8784a', '#3a3040', '#a83048', '#8ab0a8', '#efe6d0', '#604a8a']
    x, tone = 0, '#e8dcc0'
    while x < w:
        if r.random() < .16:
            tone = r.choice(pal)
        if r.random() < gaps:                                   # somebody has pulled these out
            x += r.randint(40, 160)
            continue
        q = r.randint(4, 9)
        c = tone if r.random() < .45 else r.choice(pal)
        c = art2d.shade(c, r.uniform(-.34, .04)) if hasattr(art2d, 'shade') else c
        t = r.choice((0, 0, 0, 2, 4, 7))
        d.rectangle((x, t + 4, x + q - 1, h), fill=c)
        if q > 5:
            y = r.randint(16, 30)
            d.line((x + q // 2, y, x + q // 2, y + r.randint(18, 40)), fill='#f4ecd8' if r.random() < .5 else '#2a2028', width=1)
        x += q + (1 if r.random() < .5 else 0)
    return im


@art2d.cached
def tab_png(letter, words, w=300, h=62):
    """a divider: the letter in red, the rest in Rosie's hand"""
    im = Image.new('RGBA', (w, h), '#f2e4c0')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 50, h), fill='#b8322e')
    f = art2d.font(SLAB, 48)
    b = d.textbbox((0, 0), letter, font=f)
    d.text((25 - (b[2] + b[0]) / 2, h / 2 - (b[3] + b[1]) / 2), letter, font=f, fill='#fff2d0')
    if words:
        f = art2d.fit(d, words, BEBAS, w - 66, 58)
        b = d.textbbox((0, 0), words, font=f)
        d.text((60, h / 2 - (b[3] + b[1]) / 2), words, font=f, fill='#2a2028')
    return im


@art2d.cached
def paper_png(lines, bg='#f4ecd8', w=200, h=150, border=None):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    for t, f, s, y, c in lines:
        q = art2d.fit(d, t, f, w * .90, s)
        b = d.textbbox((0, 0), t, font=q)
        d.text(((w - b[2] - b[0]) / 2, y), t, font=q, fill=c)
    if border:
        d.rectangle((3, 3, w - 4, h - 4), outline=border, width=4)
    return im


@art2d.cached
def rosie_png(w=220, h=280):
    """Rosalind Navarro, 1961: a scarf, large glasses, one eyebrow that has heard this before"""
    im = Image.new('RGBA', (w, h), '#c88a5a')
    d = ImageDraw.Draw(im)
    for k in range(9):
        d.ellipse((-60 + k * 6, -80 + k * 8, 280 - k * 6, 330 - k * 8), fill=art2d_mix('#b06a48', '#e8b878', k / 8))
    d.ellipse((34, 40, 186, 214), fill='#3a2028')                                      # hair
    d.polygon([(26, 280), (52, 214), (88, 196), (134, 196), (170, 214), (196, 280)], fill='#2f6a68')
    d.polygon([(88, 196), (111, 240), (134, 196)], fill='#d8a07a')
    d.rectangle((94, 166, 128, 206), fill='#c88e68')
    d.ellipse((62, 66, 160, 186), fill='#e0a880')
    d.pieslice((52, 40, 170, 150), 180, 360, fill='#d8443a')                           # the scarf and its knot
    d.polygon([(56, 98), (64, 78), (160, 78), (168, 98), (111, 84)], fill='#d8443a')
    for a, b in ((80, 60), (108, 52), (138, 60), (94, 74), (126, 74)):
        d.ellipse((a - 5, b - 5, a + 5, b + 5), fill='#fff0d0')
    d.polygon([(150, 52), (192, 30), (184, 62)], fill='#d8443a')
    d.polygon([(154, 58), (196, 74), (170, 86)], fill='#b8322e')
    for x in (88, 134):
        d.ellipse((x - 21, 100, x + 21, 138), fill='#fff4e0', outline='#2a1820', width=6)
        d.ellipse((x - 5, 112, x + 8, 128), fill='#2a1820')
    d.line((108, 116, 114, 116), fill='#2a1820', width=6)
    d.line((70, 96, 104, 92), fill='#2a1820', width=5)
    d.line((118, 88, 152, 78), fill='#2a1820', width=5)
    d.line((111, 126, 106, 146, 114, 148), fill='#b87454', width=4)
    d.arc((86, 142, 138, 172), 20, 150, fill='#a82a34', width=7)
    d.ellipse((50, 134, 62, 148), fill='#f0c040')
    d.ellipse((160, 134, 172, 148), fill='#f0c040')
    return im


def art2d_mix(a, b, t):
    return hexmix(a, b, t)


@art2d.cached
def marks_png(letter, first, last, n, c, w=130, h=600, lo=.30, hi=.92, c2=None):
    """pencil marks on a door frame, one a year; the first and the last carry the year"""
    r = random.Random(letter)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        t = i / max(1, n - 1)
        y = h * (1 - (lo + (hi - lo) * t ** .92))
        long_ = i in (0, n - 1)
        d.line((6, y + r.uniform(-3, 3), 6 + (w - 12) * (1. if long_ else r.uniform(.34, .52)), y + r.uniform(-3, 3)), fill=c, width=7 if long_ else 5)
        if long_:
            f = art2d.font(MARK, 50)
            d.text((w - 12, y - 4 if i else y + 4), str(first if i == 0 else last), font=f, fill=c, anchor='rb' if i else 'rt')
    f = art2d.font(MARK, 88)
    d.text((w / 2, h * (1 - lo) + 62), letter + '.', font=f, fill=c, anchor='mt')
    return im


def put(path, u, y, w, h, out=.03, rot=0., glow=.12, name='card'):
    return geo.card(path, X(u), Z(y, -out), w, h, y=-out, rot=rot, glow=glow, name=name)


def frame(g, u, y, w, h, m, out=.05, t=.05):
    x, z = X(u), Z(y, -out)
    g.box(x - w / 2 - t, x + w / 2 + t, -out + .005, 0, z - h / 2 - t, z + h / 2 + t, m)


# ================================================================================================= shell
def shell(K):
    r = ins.Room(K, wall=ins.paper('#3c7a78', '#326a6a', 'damask'), dado='bead', dado_c='#6a2834', dado_y=164, trim='#7a4a2c', rail='wood', rail_y=112, post='pilaster')
    r.window(68, 54, 100, 70, 'kettle_rosie', style='shop', cols=2, rows=1, label="ROSIE'S|RECORDS", lc='#fff0b8', sill=('radio', 'plant'), beam=1.2)
    s = r.opening(570, 606, 136, None, 'stairs', name=None, power=1.15)
    r.vault(40, c='#c0a074')
    r.done()
    ins.floor(K, ins.boards('#7a4a30', worn=.6, gloss=.40), wear=.05)
    ins.doormat(K)
    ins.rug(K, 258, 288, 118, 40, style='record', c='#4a2436', c2='#8a5a3c')
    K.puddle(0, 236, 640, 124, .08)
    return s


# ================================================================================================= x 0..270: the window, the bins, the booth
def left(K):
    sf.record_bins(K, 12, 130, tags=('JAZZ', 'SOUL', 'FUNK', 'NEW IN', 'SAD SONGS', 'SADDER', 'TRAMS', 'B SIDES'), body='#a86a38')
    sf.sleeve_wall(K, 14, 126, 134, 160)


def booth(K):
    raid, air = K.state == 'raid', K.state == 'on_air'
    with own(K, 31):
        sf.radio_booth(K, 142, 266, None, top=58, on_air=air, raid=raid, fascia='AFTER DARK|RADIO 1620 AM', wall='#5a3a72', window=(.10, .72), name='onair')
    put(paper_png((('FOR N.', MARK, 60, 6, '#2a3a8a'),), '#f8e07a', 170, 84), 252, 126, .60, .30, 1.63 + .10, .07, .2)
    if air:                                                     # the red bulb on the ceiling, on the roof of the booth and on the boards in front of it
        geo.light('POINT', (X(196), -1.5, Z(38, -1.5)), 70, '#ff3626', .35)
        geo.light('POINT', (X(196), -2.05, Z(137, -2.05)), 14, '#ff4030', .12)
        geo.light('AREA', (X(196), D(226), 2.6), 60, '#ff4a34', .8, (0, 0, 0), .5)
        K.glow(196, 122, 46, '#ff4a34', .22, rim=.4)
    K.glow(190, 146, 44, '#ffb868', .16)


# ================================================================================================= x 270..300: Rosie
def rosie(K):
    g = G('portrait')
    frame(g, 284, 126, .62, .80, brass(), .07, .06)
    g.box(X(284) - .40, X(284) + .40, -.20, 0, Z(144) - .03, Z(144), wood(OAK))
    m = flat('#7a5a34', .9)
    for k, (a, h) in enumerate(((-.2, .20), (.05, .27), (.25, .18))):                     # a dried flower in a coffee cup
        g.tube([(X(275), -.12, Z(144) + .06), (X(275) + a * .3, -.12, Z(144) + h + .10)], .008, m, 4)
        g.ball(X(275) + a * .3, -.12, Z(144) + h + .12, .035, flat('#a84a4a', .9), 8)
    g.lathe([(.045, 0), (.055, .10), (.05, .10), (0, .02)], X(275), -.12, Z(144), flat('#efe8da', .3), 14)
    g.build()
    put(rosie_png(), 284, 126, .62, .80, .078, 0, .22)
    put(paper_png((('ROSIE', RYE, 50, 4, '#3a2418'),), '#d8a848', 150, 62), 291, 146.6, .30, .11, .21)
    sf.reel_machine(K, 284, None, label='ROSIE', body='#7a4a3a', name='reels')
    b = G('bat')                                                # she stood in the doorway with it
    b.tube([(X(301), -.34, .02), (X(302.5), -.20, .50), (X(304), -.10, .92)], [.035, .030, .014], wood('#d8a868', rough=.4), 10)
    b.build()


# ================================================================================================= x 306..470: the whole life
def life(K):
    raid = K.state == 'raid'
    x0, x1, dp, z0, st = X(308), X(466), .34, 1.02, .47
    n = len(ROWS)
    zs = z0 + .10                                              # the lowest board, clear of the worktop
    H = zs + n * st
    g, oak, dk = G('life shelves'), wood(OAK, .5, .45, .4), wood(DARK, .5, .5, .5)
    g.box(x0 - .10, x0, -dp - .04, 0, 0, H + .06, oak)
    g.box(x1, x1 + .10, -dp - .04, 0, 0, H + .06, oak)
    g.box(x0 - .16, x1 + .16, -dp - .12, 0, H + .02, H + .14, oak)
    g.box(x0, x1, -.05, 0, z0, H, flat('#1c1218', .9))
    # the foot: dark drawers for the seventy-eights, quiet, because Tess stands in front of them
    g.box(x0, x1, -dp - .10, 0, .0, z0 - .06, dk)
    g.box(x0 - .10, x1 + .10, -dp - .16, 0, z0 - .06, z0, oak)
    for k in range(6):
        a = x0 + .06 + k * (x1 - x0 - .06) / 6
        for j in range(2):
            g.box(a, a + (x1 - x0) / 6 - .07, -dp - .12, -dp - .09, .12 + j * .40, .47 + j * .40, wood(shade(DARK, .06), .5, .5, .5))
            g.ball(a + (x1 - x0) / 12 - .035, -dp - .135, .30 + j * .40, .022, brass(), 8)
    i = 0
    for q in range(n):
        j = n - 1 - q                                           # A is at the top, where she could not reach it any more
        z = zs + j * st
        broken = raid and j in (1, 2, 3)
        if not broken:
            g.box(x0, x1, -dp, 0, z - .03, z, oak)
            geo.card(spines_png(50 + j), (x0 + x1) / 2, z + .165, x1 - x0 - .02, .33, y=-dp + .06, glow=.10, name='card')
        else:                                                   # pulled down on one side, what was on it lies on the floor
            m = x0 + (x1 - x0) * (.46, .60, .52)[j - 1]
            g.box(x0, m, -dp, 0, z - .03, z, oak)
            g.slab([(m, z - .03), (m + .02, z), (x1 - .1, z - .42), (x1 - .12, z - .45)][::-1], -dp, -.06, oak)
            geo.card(spines_png(50 + j, w=560, gaps=.10), (x0 + m) / 2 - .06, z + .165, m - x0 - .16, .33, y=-dp + .06, glow=.10, name='card')
        w = (x1 - x0) / ROWS[q]
        for k in range(ROWS[q]):
            c = LIFE[i]
            i += 1
            if broken and k >= 1:
                continue
            L = min(w - .16, 1.15) if c[1] else .23
            geo.card(tab_png(*c, w=300 if c[1] else 50), x0 + .07 + k * w + ((q * 3) % 5) / 5 * (w - .18 - L) + L / 2, z - .005, L, .19, y=-dp - .012, glow=.22, name='card')
    g.build()
    # a rail and the rolling ladder; the second step belongs to the cat
    if not raid:
        s = G('ladder')
        s.tube([(x0 - .1, -dp - .16, H - .30), (x1 + .1, -dp - .16, H - .30)], .022, brass(), 8)
        a, b = X(444), X(462)
        for x in (a, b):
            s.tube([(x, -1.05, .05), (x, -dp - .18, H - .22)], .030, wood('#b87a44', rough=.4), 8)
            s.ball(x, -1.05, .05, .05, flat('#2a2028'), 10)
        for k in range(1, 12):
            t = k / 12
            y, z = -1.05 + t * (1.05 - dp - .18), .05 + t * (H - .27)
            s.box(a, b, y - .07, y + .07, z - .02, z + .02, wood('#b87a44', rough=.4))
        s.build()
        ins.cat(K, 453, z=.05 + 5 / 12 * (H - .27) + .02, d=-1.05 + 5 / 12 * (1.05 - dp - .18), c='#d8883a', pose='sit', name='funk')
    # her name over it
    f = G('sign')
    f.box(X(322), X(452), -.44, -.36, H + .16, H + .66, paint('#2a2038', .4, .1, .3))
    f.box(X(320.5), X(453.5), -.45, -.38, H + .13, H + .17, brass())
    f.box(X(320.5), X(453.5), -.45, -.38, H + .65, H + .69, brass())
    f.build()
    text("ROSIE'S RECORDS", X(387), H + .41, .34, emit('#ffcf70', 3.2, 2.2), font=RYE, y=-.47, ext=.02, width=X(118))


# ================================================================================================= x 474..552: listen first
def listening(K):
    raid = K.state == 'raid'
    sf.request_wall(K, 484, 548, 118, 142, notes=('SLOW ONE', 'ANY TRAM', 'MORE|TRUMPET', 'HAPPY BD|MA', 'PLAY IT|LOUD', 'NOT THAT|ONE', 'SORRY,|LENA', '4 AM|SONG', 'FOR MY|CAT', 'SAME|AGAIN'))
    ins.armchair(K, 500, 224, '#b8523a', 'wing')
    sf.listening_post(K, 534, 222, who=None if raid else 'townc', dress=2, name='listener')
    if not raid:                                                 # he goes home some time: in the four in the morning scenes the shop belongs to two people
        his = K.anims.pop()
        g = G('his headphones')
        sf._phones(g, X(534) - .19, D(222) + .39, 1.50, '#e84a5a')
        own = [g.build()]
        a, b = his['region'], geo.bounds(own, 1.)

        def pose(i):
            his['fn'](i)
            own[0].hide_render = i >= 0
        K.anim(his['name'], (min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])), his['frames'], his['fps'], pose, extra=True, unless=CLOSED, **his['more'])
    ins.floor_lamp(K, 480, 214, 'fringe', '#e8a050', power=60)
    ins.frames(K, 482, 548, 52, 104, kinds=('band', 'dancers', 'wedding', 'opening', 'tram', 'sailor', 'baby', 'cook'), lamp=True)


# ================================================================================================= x 552..640: the stairs to the roof
def stairs(K):
    g = G('door frame')
    m = wood('#d8b888', .3, .6, .35, along='z')
    top = Z(131)
    for a, b in ((553.5, 566.8), (609.2, 622.5)):               # wide boards, once white, never painted again: that is on purpose
        g.box(X(a), X(b), -.09, 0, 0, top, m)
        g.box(X(a) - .02, X(b) + .02, -.11, 0, 0, .16, wood('#b89468', .3, .6))
    g.box(X(552), X(624), -.12, 0, top, top + .20, m)
    g.box(X(551), X(625), -.16, 0, top + .20, top + .25, m)
    g.build()
    zt, h = 1.85, 1.75
    P = marks_png('T', 1969, 1979, 11, '#4a4658', lo=.42, hi=.90)
    geo.card(P, X(615.8), zt - h / 2, .41, h, y=-.096, glow=0., name='marks flat')
    P = marks_png('G', 1933, 1939, 7, '#7a6450', lo=.40, hi=.64)
    geo.card(P, X(560.2), zt - h / 2, .41, h, y=-.096, glow=0., name='marks flat')
    if K.state == 'mark_n':
        n = paper_png((('N., 1988', MARK, 60, 2, '#c8302e'),), (0, 0, 0, 0), 190, 74)
        geo.card(n, X(615.8), 1.98, .43, .17, y=-.098, rot=.12, glow=.1, name='marks flat')
        q = G('fresh line noink')
        q.tube([(X(610.5), -.10, 1.845), (X(621), -.10, 1.90)], .009, flat('#c8302e'), 5)
        q.build()
    put(paper_png((('PRIVATE', BEBAS, 60, 2, '#fff2d0'),), '#8a2c34', 180, 60, '#e8c070'), 581, 129.2, .62, .19, .135)
    put(paper_png((('ROOF', MARK, 52, 2, '#2a4a8a'),), '#fff2c0', 130, 62), 603, 129, .40, .20, .14, .05)
    ins.string_lights(K, [(552, 188), (551, 123.5), (588, 119), (625, 123.5), (624, 188)], d=-.20, sag=.08, power=12, name='fairy')
    ins.string_lights(K, [(574, 186), (575, 152), (577, 128)], d=.5, sag=.05, power=10, name='fairy2')
    ins.string_lights(K, [(603, 180), (601, 150), (599, 128)], d=.5, sag=.05, power=10)
    geo.light('POINT', (X(588), 1.2, 1.9), 70, '#ffc070', .12)
    geo.light('AREA', (X(588), -.9, 2.5), 60, '#ffcf90', .6, (math.radians(-50), 0, 0), .3)
    ins.clock(K, 588, 98, .30, time=(12, 3), style='sunburst', name='midnight')
    put(paper_png((('LEASE', RYE, 44, 14, '#2a2028'), ('41', SLAB, 50, 62, '#a82a34'), ('KETTLE ST.', BEBAS, 34, 122, '#2a2028'), ('PAID', MARK, 40, 158, '#2a6a4a')), '#f4ecd8', 130, 214, '#7a4a2c'), 614, 68, .52, .84, .06)
    put(art2d.poster('dance'), 580, 66, .66, .92, .03, -.02)


def cable(K):
    """from the booth to the roof: a pirate station's worst kept secret, held by tape"""
    g = G('cable')
    pts = [(X(266), -.05, .30), (X(271), -.03, .27)] + [(X(271 + k * 8.4), -.045, .245 + .012 * math.sin(k * 1.3)) for k in range(1, 34)] + [(X(551), -.12, .30), (X(550), -.10, Z(130)), (X(550), -.06, Z(119)), (X(556), -.05, Z(116.5)), (X(561), -.01, Z(116.5))]
    g.tube(pts, .016, flat('#1c1a22', .5), 6)
    g.lathe([(.07, 0), (.07, -.02), (.02, -.03)], X(561), -.002, Z(116.5), brass(), 16, 'y')
    for u in (478, 517, 548):
        g.box(X(u), X(u) + .12, -.07, -.02, .20, .30, flat('#c8c4b8', .5))
    g.build()


def mess(K):
    """state raid: what they did in ten minutes. Black pieces, sleeves, a ladder on its side"""
    r = random.Random(77)
    for k in range(26):                                         # sleeves near the wall, only a few where people fight
        u, y = r.uniform(290, 548), 206 + (44 if k % 5 else 112) * r.random()
        geo.floor_card(art2d.sleeve(k % 24), X(u), D(y), .34, .95, .006 + k * .0008, rot=r.uniform(-.5, .5), glow=0., tint='#8a7a80', name='sleeve noink')
    blk = flat('#17131d', .30, .6)
    for k in range(15):                                         # whole and half records
        u, y = r.uniform(276, 540), 210 + 118 * r.random()
        q, n = G('disc noink'), 24 if k % 3 == 0 else r.randint(9, 16)
        x, d, a0 = X(u), D(y), r.uniform(0, 6.28)
        ring = [(x + .17 * math.cos(a0 + 6.283 * e / 24), d + .40 * math.sin(a0 + 6.283 * e / 24), .034 + k * .0006) for e in range(n + (n < 24))]
        q.poly(ring, blk)
        if n == 24:
            q.poly([(x + .055 * math.cos(6.283 * e / 16), d + .13 * math.sin(6.283 * e / 16), .042 + k * .0006) for e in range(16)], flat(('#8a4a44', '#8a744a', '#4a6a70')[k % 3], .7))
        q.build()
    g = G('shards noink')
    for k in range(110):
        u, y = r.uniform(276, 540), 206 + 126 * r.random() ** 1.2
        a, z = r.uniform(0, 6.28), r.uniform(.07, .17)
        g.poly([(X(u) + z * math.cos(a + e) * f, D(y) + 2.4 * z * math.sin(a + e) * f, .05 + .0004 * k) for e, f in ((0, 1.), (.4, .97), (.8, 1.), (2.6, .30))], blk)
    g.build()
    s = G('fallen ladder')
    a, b = (X(330), D(214)), (X(462), D(206))
    for e in (0, 1.3):
        s.tube([(a[0], a[1] - e, .06), (b[0], b[1] - e, .06)], .032, wood('#b87a44', rough=.4), 8)
    for k in range(1, 11):
        x = a[0] + (b[0] - a[0]) * k / 11
        s.box(x - .05, x + .05, a[1] - 1.3, a[1] + .6, .05, .08, wood('#b87a44', rough=.4))
    s.build()
    c = G('crowbar')
    c.tube([(X(547), -.36, .02), (X(550), -.16, .70), (X(551), -.14, .78), (X(549), -.18, .84)], .020, paint('#b8322e', .4, .3), 8)
    c.build()


def lamps(K):
    ins.pendant(K, 118, 44, style='enamel', c='#a83a34', power=60)
    ins.pendant(K, 300, 60, style='enamel', c='#a83a34', power=60, d=-1.7)
    ins.pendant(K, 474, 56, style='enamel', c='#a83a34', power=70, name='tired', d=-1.7)
    ins.fan(K, 560, 26, name='fan', lamp=False)


def grow(g, u, d, k):
    """a foreground piece is nearer than the room: k times as large, its foot stays where it is"""
    g.v[:] = [(X(u) + (p[0] - X(u)) * k, d + (p[1] - d) * k, p[2] * k) for p in g.v]


def front(K):
    d = D(392)
    with grab() as o:                                           # a crate of records in the first row, seen from behind
        g = G('fg crate')
        x = X(236)
        for k in range(3):
            g.box(x - .75, x + .75, d - .03, d, .04 + k * .22, .22 + k * .22, wood('#8a5a34'))
        for s in (-.72, .66):
            g.box(x + s, x + s + .07, d, d + .05, 0, .72, wood('#6a4028'))
        for k in range(30):
            q = x - .66 + k * .045
            g.box(q, q + .03, d + .05, d + .40, .10, .80 + .05 * math.sin(k * 2.3), flat(('#c8483a', '#e8dcc0', '#3a7a86', '#d8a03a', '#7a3a5a')[k * 7 % 5]))
        grow(g, 236, d, 1.75)
        g.build()
    K.front('crate', [(236, 396)], o, parallax=1.2, soft=.4)
    with grab() as o:                                           # and the shade of the lamp over the door
        g = G('fg shade')
        g.lathe([(.05, .50), (.10, .44), (.50, .06), (.52, 0), (.47, .02), (.05, .40)], X(530), d, Z(14, d), paint('#a83a34', .4, .1), 28)
        g.tube([(X(530), d, Z(14, d) + .5), (X(530), d, Z(14, d) + 3)], .02, flat('#1c1a22'), 6)
        g.build()
    K.front('shade', [(530, 14)], o, parallax=1.2, soft=.5)


# ================================================================================================= A Hundred Lamps: what is new in the shop
@art2d.cached
def under_png(w=320, h=200):
    """looking down: dark boards of a shaft, the first steps, and light from a station"""
    im = Image.new('RGB', (w, h), '#140d10')
    d = ImageDraw.Draw(im)
    for k in range(5):                                                          # steps come up towards the shelf
        y = 26 + k * 34
        t = k / 4
        c = tuple(int(a + (b - a) * t) for a, b in zip((120, 74, 34), (255, 196, 104)))
        d.rectangle((54 - k * 5, y, w - 54 + k * 5, y + 13 + k * 2), fill=c)
        d.rectangle((54 - k * 5, y + 13 + k * 2, w - 54 + k * 5, y + 20 + k * 2), fill='#2a1712')
    d.rectangle((0, 0, 22, h), fill='#3a2218')
    d.rectangle((w - 22, 0, w, h), fill='#3a2218')
    return im.filter(ImageFilter.GaussianBlur(1.6))


def hatch(K):
    """behind the counter; the counter hides the lower half of it, the lid and the light give it away"""
    a, b, d1, d0 = X(425), X(455), D(221), D(243)
    oak, dk, br = wood('#96603a', .5, .5, .4, along='z'), wood('#4a2a1a', .5, .5, .5), brass()
    geo.floor_card(under_png(), (a + b) / 2, (d0 + d1) / 2, b - a, d1 - d0, .010, glow=1.9, name='way down noink flat')
    g = G('hatch')
    for x in (a, b):
        g.box(x - .06, x + .06, d0, d1 + .06, 0, .03, dk)
    g.box(a - .06, b + .06, d1, d1 + .10, 0, .035, dk)
    h, y = .92, d1 + .08                                                        # the lid stands against the foot of the shelf, its underside towards us
    n = 6
    for k in range(n):
        p = a + (b - a) * k / n
        g.box(p + .005, p + (b - a) / n - .005, y, y + .05, .03, .03 + h, oak)
    for z in (.16, h - .16):
        g.box(a + .03, b - .03, y - .045, y, z - .05, z + .05, dk)
    g.slab([(a + .06, .20), (a + .16, .20), (b - .06, h - .18), (b - .16, h - .18)], y - .035, y, dk)
    for x in (a + .16, b - .16):                                                # hinges, and a ring to pull it by
        g.box(x - .035, x + .035, y - .06, y - .03, .02, .24, br)
    g.ring((a + b) / 2, 0, h - .02, .05, .075, y - .06, y - .04, br, 14)
    g.build()
    for x, p in (((a + b) / 2, 48),):                                           # somebody down there has left a light on
        geo.light('AREA', (x, (d0 + d1) / 2 + .35, .05), p, '#ffb45a', .8, (math.radians(180 - 24), 0, 0), .8)
    geo.light('POINT', ((a + b) / 2, d1 - .5, .55), 11, '#ffb45a', .2)
    K.glow(440, 212, 34, '#ffb45a', .20, rim=.5)
    # the suitcase Nico trips over every day. It's records
    g = G('suitcase')
    p, q, e, z = X(460.5), X(474.5), D(224), .56
    lea, st_ = paint('#8a4a2c', .45, .4, .5, under='#c09060'), flat('#d8b070', .5)
    g.rbox((p + q) / 2, e, 0, q - p, .22, z, 0, lea)
    for x in (p + .11, q - .11):
        g.box(x - .025, x + .025, e - .125, e + .12, 0, z + .008, flat('#4a2416', .6))
        g.box(x - .035, x + .035, e - .135, e - .12, z * .62, z * .62 + .07, br)
    for x, z_ in ((p, 0), (q, 0), (p, z), (q, z)):
        g.ball(x, e - .10, z_, .035, br, 8)
    g.tube([((p + q) / 2 - .10, e, z), ((p + q) / 2 - .08, e, z + .07), ((p + q) / 2 + .08, e, z + .07), ((p + q) / 2 + .10, e, z)], .018, flat('#4a2416', .6), 7)
    g.build()
    geo.card(paper_png((('A - Z', MARK, 50, 2, '#a82a34'), ('HEAVY', BEBAS, 56, 56, '#2a2028')), '#f4ecd8', 130, 118), (p + q) / 2, z * .42, .30, .27, y=e - .128, rot=-.08, glow=.2, name='card sharp')


@art2d.cached
def wedding_png(w=300, h=304):
    """the photograph as one sees it from the counter: a street at dusk, one lamp in one window, a long white table, and two who are the only bright things"""
    im = Image.new('RGB', (w, h), '#a8553f')
    d, r = ImageDraw.Draw(im), random.Random(29)
    for y in range(0, 150, 9):                                                  # brick, the fascia, the window over the shop
        for x in range(-20 + (y // 9 % 2) * 14, w, 28):
            d.rectangle((x, y, x + 26, y + 7), fill=('#b0593f', '#9c4a38', '#a8523c')[r.randrange(3)])
    d.rectangle((0, 104, w, 142), fill='#2f6a4c')
    d.text((w / 2, 123), "ROSIE'S", font=art2d.font(RYE, 34), fill='#f0d9a0', anchor='mm')
    d.rectangle((126, 16, 176, 92), fill='#efe0c0'), d.rectangle((132, 22, 170, 88), fill='#ffc860')
    d.polygon([(140, 58), (162, 58), (168, 76), (134, 76)], fill='#fff6d8')
    d.rectangle((0, 142, w, 250), fill='#5a3a3a')
    skin, hair = ('#e8b48c', '#b87850', '#8a5638', '#f0c8a0', '#d89c70'), ('#2a1c1c', '#5a3420', '#8a8a90', '#c8a060', '#1c1a24', '#a83a2a')
    for row, (y, k, n) in enumerate(((168, 13, 10), (196, 16, 8))):              # everybody
        for i in range(n):
            x = (i + .5) * w / n + r.uniform(-4, 4)
            if row and 96 < x < 206:
                continue
            yy = y + r.uniform(-6, 6)
            d.rounded_rectangle((x - k, yy + k * .7, x + k, 260), 8, fill=r.choice(('#3a5a8a', '#6a2a4a', '#2f6a5a', '#c88a3a', '#4a3a5a', '#8a3a34')))
            d.ellipse((x - k * .72, yy - k * .8, x + k * .72, yy + k * .8), fill=r.choice(skin))
            d.pieslice((x - k * .78, yy - k * .95, x + k * .78, yy + k * .7), 180, 360, fill=r.choice(hair))
    for i in range(9):                                                          # a string of bulbs over all of them
        x, y = 8 + i * 36, 150 + 7 * math.sin(i * 1.05 + .5)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill='#ffe6a0')
    im.paste(Image.blend(im, Image.new('RGB', im.size, '#4a2c34'), .42).crop((0, 142, w, 262)), (0, 142))      # they are the background, and glad to be
    d = ImageDraw.Draw(im)
    for x, body, hr, sk in ((104, '#f8c42c', '#1c1a24', '#e0a478'), (192, '#fffdf6', '#6a3420', '#b87850')):       # him, her
        d.rounded_rectangle((x - 38, 206, x + 38, 300), 20, fill=body, outline='#2a1a20', width=5)
        d.ellipse((x - 33, 136, x + 33, 212), fill=sk, outline='#2a1a20', width=5)
        d.pieslice((x - 37, 126, x + 37, 208), 176, 364, fill=hr)
    d.polygon([(72, 146), (58, 112), (88, 126), (98, 100), (112, 124), (142, 112), (136, 148)], fill='#1c1a24')
    for s in (-1, 1):
        d.ellipse((192 + s * 36 - 13, 142, 192 + s * 36 + 13, 210), fill='#6a3420')
        d.rounded_rectangle((192 + s * 32 - 11, 212, 192 + s * 32 + 11, 270), 7, fill='#e0608e')
    for x in (104, 192):
        for s in (-1, 1):
            d.ellipse((x + s * 12 - 5, 170, x + s * 12 + 5, 184), fill='#1c1a24')
        d.arc((x - 13, 178, x + 13, 200), 20, 160, fill='#1c1a24', width=5)
    d.rectangle((0, 262, w, h), fill='#f4ead8')                                 # the table
    d.rectangle((0, 262, w, 270), fill='#fffaf0')
    for x in range(16, w, 34):
        d.line((x, 276, x + 5, h), fill='#dccdb8', width=4)
    for x, c in ((26, '#d8a03a'), (68, '#c84a3a'), (232, '#4a8a8a'), (272, '#c84a3a')):
        d.ellipse((x - 16, 254, x + 16, 266), fill='#ffffff', outline='#8a7a70', width=2), d.ellipse((x - 9, 246, x + 9, 262), fill=c)
    d.ellipse((128, 236, 176, 262), fill='#c88a4a'), d.ellipse((132, 234, 172, 250), fill='#f8e8c8')
    return Image.blend(im, Image.new('RGB', im.size, '#5a3426'), .10)


def wed_photo(K):
    x, z, w, h = X(520.6), Z(75.7), X(16.8), 17. / 26.63
    g = G('new frame')
    ins._frame(g, x, z, w, h, wood('#5a3420', .4, .2, .1), 0., .05, 0., .045)
    g.build()
    geo.card(wedding_png(), x, z, w + .01, h + .01, y=-.014, rough=.35, glow=.16, name='photo sharp')


def bag(g, x, y, z, flap='#8f7a42', body='#6a5a34', w=.54, h=.42):
    """his courier bag: canvas the color of old maps, one broad flap, a stripe that a car can see at night. z = its bottom"""
    m, f, e = cloth(body), cloth(flap), flat('#4a2a18', .6)
    P = lambda k, q: (x + k * w / 2, z + q * h)                                   # it has carried twenty pounds of letters a day and never stood straight again
    g.slab([P(-.92, .03), P(-.80, 0), P(.82, 0), P(.95, .04), P(1.02, .45), P(.96, .92), P(.80, 1.0), P(-.84, .97), P(-.98, .88), P(-1.03, .42)], y - .10, y + .11, m)
    g.slab([P(-1.0, .38), P(-.90, .27), P(-.4, .23), P(.4, .22), P(.90, .26), P(1.03, .37), P(1.05, .78), P(.98, .96), P(.86, 1.05), P(-.88, 1.05), P(-1.0, .93), P(-1.06, .75)], y - .15, y - .10, f)
    g.slab([P(-.96, .93), P(.96, .93), P(.86, 1.05), P(-.88, 1.05)], y - .11, y + .12, f)
    g.slab([P(-1.035, .50), P(1.045, .48), P(1.05, .62), P(-1.045, .64)], y - .156, y - .149, flat('#f4ecd0', .5))
    for s in (-1, 1):
        a, c = P(s * .52, .12), P(s * .52, .46)
        g.box(a[0] - .030, a[0] + .030, y - .168, y - .12, a[1], c[1], e)
        g.box(a[0] - .036, a[0] + .036, y - .174, y - .167, a[1] + .06, a[1] + .115, flat('#d8b060', .35, .6, .5))


def bag_door(K):
    x, d = X(118), D(224)
    g = G('bag')
    bag(g, x, d, .0)
    s = flat('#5a3420', .6)
    g.tube([(x - .27, d, .36), (x - .30, d + .02, .46), (x - .16, d - .02, .54), (x + .06, d - .06, .50), (x + .24, d - .02, .54), (x + .32, d, .42), (x + .27, d, .34)], .026, s, 6)
    g.tube([(x + .28, d - .1, .30), (x + .42, d - .2, .04), (x + .52, d - .5, .02), (x + .34, d - .7, .02)], .024, s, 6)
    g.build()
    geo.card(paper_png((('N.', MARK, 60, 2, '#a82a34'),), '#f4ecd8', 90, 74), x + .02, .06, .15, .11, y=d - .178, rot=.06, glow=.2, name='card sharp')


def bag_hook(K):
    x, d = X(560), -.10
    zt = Z(133.5, d)
    g = G('bag on the hook')
    br = brass()
    g.lathe([(.05, 0), (.05, -.02), (.02, -.03)], x, d, zt, br, 14, 'y')
    g.tube([(x, d - .02, zt), (x, d - .10, zt - .01), (x, d - .13, zt + .04)], .017, br, 7)
    s, zb = flat('#5a3420', .6), Z(158.5, d)
    for q in (-1, 1):
        g.tube([(x, d - .08, zt + .025), (x + q * .06, d - .10, zt - .03), (x + q * .23, d - .12, zb + .36), (x + q * .235, d - .12, zb + .30)], .022, s, 6)
    bag(g, x, d - .13, zb, w=.50, h=.38)
    g.build()


def feather(K):
    """a gull has been in the kitchen: it stands in the pen cup behind the edge of the counter, whiter than anything else in the shop"""
    x, d = X(363), D(236)
    at = lambda y: (d and (236 - y) / 26.63)
    g = G('pen cup flat')
    g.lathe([(.075, at(231)), (.085, at(225)), (.07, at(225)), (0, at(229))], x, d, 0, flat('#3a6a8a', .35), 18)
    g.tube([(x + .03, d, at(227)), (x + .10, d, at(219.5))], .013, flat('#d8a03a', .5), 6)
    g.build()
    q = G('feather flat')
    wh, sh_ = emit('#fffaf0', .55, .55), emit('#c8d4e4', .42, .42)
    P = lambda t: (x - .02 - .26 * t ** 1.7, at(226 - 17.5 * t))                 # its middle line leans back over the counter
    n = 14
    for side in (-1, 1):
        for k in range(n):
            t0, t1 = .20 + .80 * k / n, .20 + .80 * (k + 1) / n
            wd_ = lambda t: (.085 if side < 0 else .060) * math.sin(min(1., (t - .20) / .8) * math.pi) ** .55
            (a0, b0), (a1, b1) = P(t0), P(t1)
            c0, c1 = wd_(t0) if k else .0, wd_(t1) if k < n - 1 else 0.
            pts = [(a0, b0), (a1, b1), (a1 + side * c1, b1 + .02), (a0 + side * c0, b0 + .02)]
            g_ = [(px, d - .01, pz) for px, pz in (pts if side < 0 else pts[::-1])]
            q.poly(g_, wh if side < 0 else sh_)
    q.tube([(P(t)[0], d - .018, P(t)[1]) for t in (0, .2, .4, .6, .8, .96)], .008, flat('#a89a84', .6), 5)
    q.build()


def mic_plug(K):
    """the cable of the big microphone ends on the counter. Nobody is on the air"""
    bk, si = flat('#1a171e', .45), flat('#dfe3ea', .2, .8, .6)
    g = G('microphone cable')
    pts = [(266, 209), (272, 213), (286, 217), (298, 214), (309, 211), (320, 215), (329, 222), (336, 231)]
    g.tube([(X(u), D(y), .025) for u, y in pts], .028, bk, 8)
    g.build()
    d = D(253)
    at = lambda y: (253 - y) / 26.63
    g = G('plug flat')
    x = X(326)
    g.tube([(X(335), d, at(232.5)), (X(330.5), d, at(231.2)), (X(327.2), d, at(232)), (x, d, at(235)), (x, d, at(236.5))], .028, bk, 8)
    g.lathe([(.036, 0), (.066, -.03), (.074, -.05), (.074, -.25), (.052, -.27)], x, d, at(235.5), flat('#c8342c', .35), 16)
    g.lathe([(.036, -.26), (.036, -.40), (.042, -.41), (.024, -.435), (.038, -.46), (0, -.51)], x, d, at(235.5), si, 14)
    g.lathe([(.040, -.345), (.040, -.362)], x, d, at(235.5), bk, 14)
    g.build()


LATER = dict(hatch=hatch, wed_photo=wed_photo, bag_door=bag_door, bag_hook=bag_hook, feather=feather, mic_plug=mic_plug)


def build(K):
    raid = K.state == 'raid'
    shell(K)
    with own(K, 5):
        left(K)
    booth(K)
    with own(K, 6):
        rosie(K)
    with own(K, 7):
        life(K)
    with own(K, 8):
        listening(K)
    with own(K, 9):
        stairs(K)
        cable(K)
    if raid:
        mess(K)
    if K.state in LATER:
        with aside(51 + list(LATER).index(K.state)):
            LATER[K.state](K)
    with own(K, 10):
        lamps(K)
        front(K)
    K.glow(588, 160, 30, '#ffcf8a', .20)
    K.glow(482, 172, 30, '#ffb060', .16)
    K.glow(388, 120, 70, '#ffc880', .10, rim=.3)
    K.add_ambient('dust_motes', 80, 170, w=130, h=110, rate=1.4)
    K.add_ambient('dust_motes', 400, 180, w=160, h=110, rate=1.0)
