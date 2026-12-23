"""Kessler Street, closed in 1971 and still not dark.

THE PICTURE: a drowned green station with an empty wall in its middle. On the left the street falls down the stairs as cold light, on the
right the line runs away into a black mouth with one red lamp; between them long tiled bays over a track pit, and in the third bay
nothing at all but old tiles and a board that says CLOSED. That wall is waiting for Kiki (quest paint4, state mural_paint4, kit/murals.py).

THE LIGHT: no hour. Blue daylight from the stairs and from one grating, tired tubes, and the few warm lamps the Moles hang up themselves:
the ticket window behind its curtain, a caged bulb here and there, the telephone booth that has become a post office.

THE STORIES
* The clock stopped at 11:58 on the last night. The board beside it still says that the next train is the 11:58, on time.
* LOST PROPERTY is still in order after seventeen years, every shelf: a bear, a bird cage, one good boot, and a pair of crutches with the
  question everybody asks. Mara has pinned Eli's MISSING poster to that very wall, and the Moles have written underneath that they looked, too.
* Boot prints come down the stairs, cross the ticket hall and go straight over the platform's edge, along a plank with a hand rail made of rope.
* The Moles' night watch hangs in a hammock between a column and a drain pipe, boots out, helmet over his eyes: WAKE ME IF THEY COME.
  When Kowal has fallen the hammock is empty, the blanket is folded, and they have left one lamp.
* The Moles keep a slate: DAYS SINCE THE LAST TRAIN, 6,177 (since September 1971). It says 0 from the day Number 9 comes home (quest train4):
  she stands at the platform every night, lights on, doors where Nico steps off."""
import contextlib
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import art2d
from kit import life
from kit import murals as mu
from kit import street as st
from kit import subway as sb
from kit import under as ul
from kit.arch import *
from scn.all import *

PREVIEW = ['nico', 'moles_brawler', 'otis', 'moles_heavy', 'townb', 'moles_flanker']
STATES = dict(
    eli_gone_a=dict(region=(292, 328, 134, 192), requires='boss_rook'),                    # Eli is home
    nine_home=dict(region=(346, 598, 40, 324), requires='quest:train4=done'),              # "Number 9's on the platform every night"
    nine_days=dict(region=(1026, 1088, 110, 156), requires='quest:train4=done'),          # their slate: DAYS SINCE THE LAST TRAIN, 0
    mural_paint4=dict(region=(603, 838, 38, 314), requires='quest:paint4=done'),           # STILL RUNNING
    kiki_kit=dict(region=(882, 936, 146, 232), requires='quest:paint4=step1'),             # she has taken the board down and brought her rollers
    moles_gone=dict(region=(1128, 1372, 82, 312), requires='boss_kowal'),                  # "The Moles packed up their lamps and went"
)
MURAL = (611, 830)
HALL, END = 344, 1446                 # the ticket hall ends here and the track pit begins; the tunnel mouth begins there
MARK = 'PermanentMarker'
WARM, COLD = '#ffb860', '#c4deff'


def light(K):
    from district import underline as un
    un.light(K, .78, .72)                                        # the lamps make the room, not the air between them


@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


def lamp(kind, loc, power, color, size=.1, at=None, **k):
    o = geo.light(kind, loc, power, color, size, **k)
    o.visible_glossy = False
    if at:
        geo.aim(o, at)
    return o


def poses(K, name, region, frames, fps, build, **more):
    """build(i) makes the objects of frame i"""
    sets = []
    for i in range(frames):
        with grab() as o:
            build(i)
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim(name, region, frames, fps, pose, **more)


# ================================================================================================= pictures
@ul.drawn
def closed_board(w=600, h=230):
    p = ul.Pen(w, h, '#e2dcc4')
    p.rect(8, 8, w - 8, h - 8, None, 6, '#8a2a2c', 7)
    p.text('CLOSED', 'BebasNeue', 142, w / 2, 86, '#8a2a2c', w * .84)
    p.text('BY ORDER - 1971', 'BebasNeue', 56, w / 2, 188, '#2a3034', w * .80)
    return ul._enamel(p.done(), 5, .45)


@ul.drawn
def petition(left=True, k=10):
    """SAVE LINE 4: a roll of names from September 1971, 200 units long. The Authority has stamped it. Somebody else tore it, and somebody put it back up.
    left = the piece up to the tear; k = texels a unit; three units of shadow round it"""
    r = random.Random(71)
    w, h, m, cut = 200 * k, 26 * k, 3 * k, 121 * k
    p = Image.new('RGBA', (w, h), '#ddd2b2')
    d = ImageDraw.Draw(p)
    for i, x in enumerate(range(0, w, 34 * k)):                                     # sheets glued end to end, not all from the same pad
        d.rectangle((x, 0, x + 34 * k, h), fill=('#e0d5b6', '#d8ccaa', '#e4dabd', '#dcd2b6')[i % 4])
        d.line((x, 0, x, h), fill='#b0a283', width=4)
    font = lambda n, s: art2d.font(n, s)
    d.text((34 * k, 9.6 * k), 'SAVE LINE 4', font=art2d.fit(d, 'SAVE LINE 4', 'AlfaSlabOne-Regular.ttf', 61 * k, 160), fill='#8a2a2c', anchor='mm')
    d.text((34 * k, 20.6 * k), 'IF YOU RIDE IT, SIGN IT.', font=art2d.fit(d, 'IF YOU RIDE IT, SIGN IT.', 'BebasNeue-Regular.ttf', 59 * k, 66), fill='#2a3034', anchor='mm')
    MARK, PEN, LOOP, NIB = 'PermanentMarker-Regular.ttf', 'RockSalt-Regular.ttf', 'Yellowtail-Regular.ttf', 'SedgwickAveDisplay-Regular.ttf'
    BLUE, BLACK, PENCIL, GREEN = '#2c3f7a', '#2a2a30', '#6a6660', '#2f6a4a'
    known = {(0, 0): ('Rosalind N.', LOOP, 64, BLUE), (0, 2): ('Benny', MARK, 52, BLACK), (1, 0): ('Dot', LOOP, 68, GREEN), (1, 1): ('O. Bell', NIB, 60, BLACK), (1, 3): ('Lou, all week', PEN, 34, PENCIL),
             (3, 1): ('O. Bell', NIB, 60, BLACK)}
    for c, x0 in enumerate((70 * k, 97 * k, 124 * k, 169 * k, 197 * k)):
        for j in range(4):
            y = (4.4 + j * 5.9) * k
            d.line((x0, y + 2.3 * k, x0 + 24 * k, y + 2.3 * k), fill='#a89c80', width=3)
            q = known.get((c, j))
            if q:
                t = Image.new('RGBA', (30 * k, 9 * k), (0, 0, 0, 0))
                ImageDraw.Draw(t).text((8, 4.5 * k), q[0], font=font(q[1], q[2]), fill=q[3], anchor='lm')
                p.alpha_composite(t.rotate(r.uniform(-2.5, 2.5), resample=Image.BICUBIC), (int(x0), int(y - 4.5 * k)))
                continue
            u, col, a = x0 + r.uniform(4, 26), r.choice((BLUE, BLACK, PENCIL, GREEN, BLUE)), r.uniform(9, 17)      # a name nobody can read, as most are
            pts = [(u, y + 8), (u + 10, y - 22), (u + 18, y + 14)]
            n = r.randrange(9, 17)
            for i in range(n):
                pts.append((u + 28 + i * r.uniform(9, 12), y + 6 + (a if i % 2 else -a * r.uniform(.5, 1.)) * (1 - .5 * i / n)))
            d.line(pts, fill=col, width=5, joint='curve')
            if r.random() < .5:
                d.line((u, y + 20, pts[-1][0] + 20, y + 12), fill=col, width=4)
    s = Image.new('RGBA', (47 * k, 19 * k), (0, 0, 0, 0))                           # the answer
    q, red = ImageDraw.Draw(s), (170, 34, 34, 235)
    q.rectangle((6, 6, 47 * k - 7, 19 * k - 7), outline=red, width=9)
    q.text((23.5 * k, 5.9 * k), 'RECEIVED.', font=art2d.fit(q, 'RECEIVED.', 'BebasNeue-Regular.ttf', 40 * k, 92), fill=red, anchor='mm')
    q.text((23.5 * k, 13.4 * k), 'NOT READ.', font=art2d.fit(q, 'NOT READ.', 'BebasNeue-Regular.ttf', 40 * k, 92), fill=red, anchor='mm')
    s = s.rotate(6, expand=True, resample=Image.BICUBIC)
    p.alpha_composite(s, (int(144.5 * k - s.width / 2), int(13 * k - s.height / 2)))
    # torn right through, and the far end is gone
    z = random.Random(8)
    y, n = 0, 0
    rip, end = [], []
    while y < h + 20:
        rip.append((cut + 1.1 * k * math.sin(y / 46.) + z.uniform(-.7, .7) * k + (y - h / 2) * .10, y))
        end.append((w - 5 * k - (y / h) ** 1.6 * 14 * k + z.uniform(-1.4, 1.4) * k, y))
        y += z.uniform(7, 17)
    g = Image.new('L', p.size, 0)
    f = ImageDraw.Draw(g)
    f.polygon([(0, 0)] + rip + [(0, h)] if left else rip + end[::-1], fill=255)
    for a in (rip, () if left else end):
        if a:
            d.line(a, fill='#f4eedd', width=13, joint='curve')
    p.putalpha(g)
    b = (0, 0, cut + 4 * k, h) if left else (cut - 4 * k, 0, w, h)
    p = p.crop(b)
    im = Image.new('RGBA', (p.width + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0)
    sh.paste(p.getchannel('A'), (m + 8, m + 13))
    sh = sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * .42))
    im.paste((14, 24, 22, 255), (0, 0), sh)
    im.putalpha(sh)
    im.alpha_composite(p, (m, m))
    d = ImageDraw.Draw(im)
    for x in ((3, 62, 114) if left else (10, 52)):                                  # tape, from three rolls
        x, y = m + x * k, m + z.uniform(-4, 8)
        d.polygon([(x - 30, y - 16), (x + 26, y - 22), (x + 30, y + 14), (x - 26, y + 20)], fill=z.choice(('#c2ae78', '#b8a878', '#8a9a8c')))
    return im


@ul.drawn
def next_train(w=640, h=250):
    """the departure board: it has been right about nothing since the last night"""
    p = ul.Pen(w, h, '#1c2624')
    p.rect(7, 7, w - 7, h - 7, None, 8, '#c8a050', 5)
    p.text('NEXT TRAIN', 'BebasNeue', 58, w / 2, 48, '#e8d8a0', w * .8)
    for i, c in enumerate('11:58'):
        x = 44 + i * 58
        p.rect(x, 94, x + 50, 176, '#0c1110', 6)
        p.text(c, 'BebasNeue', 78, x + 25, 135, '#f4ecd0')
    p.rect(354, 94, w - 40, 176, '#0c1110', 6)
    p.text('ON TIME', 'BebasNeue', 70, (354 + w - 40) / 2, 135, '#8fd8a8', 220)
    p.line([(40, 135), (w - 40, 135)], '#1c2624', 3)
    p.text('TO FLOODGATE  -  ALL STOPS', 'BebasNeue', 38, w / 2, 212, '#c8a050', w * .82)
    return p.done()


@ul.drawn
def bills(w=840, h=170, seed=3):
    """three rows of bills from 1971, pasted over each other, corners gone"""
    r = random.Random(seed)
    p = ul.Pen(w, h)
    tx = [('LAST TRAIN', 'SEPT 30'), ('SAVE LINE 4', 'SIGN HERE'), ('DANCE', 'SATURDAY'), ('TRUNKS CHEAP', 'MUST GO'), ('PIANO', 'WITH LESSONS'), ('SAVE LINE 4', 'PLEASE'), ('CIRCUS', 'ONE LION'), ('MEETING', 'BRING CHAIRS')]
    cs = ('#d8c89c', '#c86a4a', '#d8b45a', '#9ab0a0', '#c8a8a0', '#e0d8bc', '#7a94a4')
    for row in range(3):
        x = r.uniform(-10, 20)
        while x < w - 60:
            a, b = r.uniform(74, 112), r.uniform(78, 104)
            y = 2 + row * 33 + r.uniform(-4, 6)
            if r.random() > .16:
                c = r.choice(cs)
                q = r.uniform(4, 18)
                p.poly([(x, y), (x + a - q, y + 1), (x + a, y + q), (x + a - 2, y + b), (x + q * .8, y + b + 2), (x, y + b - q)], shade(c, r.uniform(-.22, -.02)))
                t = r.choice(tx)
                p.text(t[0], 'BebasNeue', 27, x + a / 2, y + 26, '#3a2a2c', a * .86)
                p.text(t[1], 'BebasNeue', 20, x + a / 2, y + 52, '#5a3a34', a * .8)
                p.line([(x + 8, y + b * .8), (x + a - 10, y + b * .8)], '#8a7a68', 2)
            x += a * r.uniform(.82, 1.04)
    return ul._aged(p.done(), 7, .35)


@ul.drawn
def slate(n, w=360, h=250):
    p = ul.Pen(w, h, '#26302e')
    for i, t in enumerate(('DAYS SINCE', 'THE LAST TRAIN')):
        p.text(t, MARK, 38, w / 2, 34 + i * 44, '#dcdccc', w * .88)
    p.text(n, MARK, 104, w / 2, 172, '#f0c860', w * .8)
    p.line([(40, 236), (w - 40, 233)], '#8a9088', 3)
    return p.done()


@ul.drawn
def prints(w=1280, h=200, seed=2):
    """wet boots, from the stairs over the platform to its edge"""
    r = random.Random(seed)
    p = ul.Pen(w, h, k=2)
    for i in range(24):
        t = i / 23
        x, y = 30 + t * (w - 70), h * (.74 - .30 * t - .10 * math.sin(t * 5)) + (15 if i % 2 else -15)
        a = int(120 * (1 - .45 * t) * r.uniform(.8, 1.05))
        c = (34, 44, 42, a)
        p.ell(x + 9, y, 13, 6.4, c)
        p.ell(x - 13, y, 6.5, 5.4, c)
    return p.done()


@ul.drawn
def standback(w=640, h=110):
    p = ul.Pen(w, h, (0, 0, 0, 0))
    p.text('STAND BEHIND THE LINE', 'BebasNeue', 84, w / 2, h / 2, '#d8cfa4', w * .96)
    im = p.done()
    im.putalpha(ul.art2d._rough(im.getchannel('A'), 4, 3, 40, 120))
    return im


def _worn(im, seed, keep=.8, cell=70):
    """decades of soles: whole patches are gone, the rest is thin"""
    a = np.asarray(im, np.float32).copy()
    h, w = a.shape[:2]
    n = .7 * ul._field(w, h, cell, seed) + .3 * ul._field(w, h, cell / 6, seed + 1)
    a[..., 3] *= np.clip((n - (.52 - .4 * keep)) / .10, 0, 1) * keep
    return Image.fromarray(a.astype(np.uint8))


@ul.drawn
def emblem(n=112, k=7):
    """the line's sign, laid in the platform in small stones when the station was new: a red 4 in a ring of letters"""
    r, q, f = np.random.default_rng(44), 8, art2d.font('Federo-Regular.ttf', int(n * 8 * .115))
    im = Image.new('RGB', (n * q, n * q), '#2f5c4c')
    d, c = ImageDraw.Draw(im), n * q / 2
    for rad, col in ((.955, '#c89a3c'), (.915, '#d8d6c0'), (.625, '#c89a3c'), (.585, '#a03a30')):
        d.ellipse((c - rad * c, c - rad * c, c + rad * c, c + rad * c), fill=col)
    for words, mid, sg in (('THE UNDERLINE', -90, 1), ('KESSLER STREET', 90, -1)):
        for i, ch in enumerate(words):
            deg = mid + sg * (i - (len(words) - 1) / 2) * 11.2
            g = Image.new('L', (int(c * .30), int(c * .30)), 0)
            ImageDraw.Draw(g).text((g.width / 2, g.height / 2), ch, font=f, fill=255, anchor='mm', stroke_width=5)
            g = g.rotate(-(deg + 90 * sg), Image.BICUBIC, expand=True)
            x, y = c + .77 * c * math.cos(math.radians(deg)), c + .77 * c * math.sin(math.radians(deg))
            im.paste('#23483c', (int(x - g.width / 2), int(y - g.height / 2)), g)
    d.text((c, c * 1.01), '4', font=art2d.font('Federo-Regular.ttf', int(c * .98)), fill='#e8e2c8', anchor='mm', stroke_width=16, stroke_fill='#e8e2c8')
    a = np.asarray(im, np.float32).reshape(n, q, n, q, 3).mean((1, 3))
    out = Image.new('RGBA', (n * k, n * k), (0, 0, 0, 0))
    o = ImageDraw.Draw(out)
    for j in range(n):
        for i in range(n):
            if math.hypot(i + .5 - n / 2, j + .5 - n / 2) > n / 2:
                continue
            col = a[j, i] * float(r.uniform(.84, 1.1)) if r.random() > .03 else np.array((74, 80, 74), np.float32)
            o.rectangle((i * k + .5, j * k + .5, (i + 1) * k - 1.5, (j + 1) * k - 1.5), fill=(*[int(min(255, v)) for v in col], 255))
    return _worn(out, 9, .86, 110)


@ul.drawn
def this_way(t, right=True, w=620, h=300, seed=6):
    """painted for the crowds of 1924"""
    p, s = ul.Pen(w, h, k=2), 1 if right else -1
    cx = w / 2 + s * w * .33
    p.poly([(cx + s * a * 84, h / 2 + e * 100) for a, e in ((-1, -.26), (.05, -.26), (.05, -.9), (1, 0), (.05, .9), (.05, .26), (-1, .26))], '#d8c27a')
    p.text(t, 'BebasNeue', 236, w / 2 - s * w * .17, h / 2, '#d8c27a', w * .60)
    return _worn(p.done(), seed, .74, 60)


@ul.drawn
def chalk_train(w=1280, h=430):
    """somebody small has drawn Number 9 on the platform, with everybody in it"""
    p, r = ul.Pen(w, h, k=2), random.Random(9)
    def wob(pts, c, wd=9):
        for _ in range(2):
            p.line([(x + r.uniform(-3, 3), y + r.uniform(-4, 4)) for x, y in pts], c, wd)
    W, Y, R, B = '#f0ece0', '#f2d060', '#f08a7a', '#8ac4e0'
    wob([(20, 372), (w - 20, 366)], W, 8)
    for i in range(3):
        x = 60 + i * 300
        c = (B, R, Y)[i]
        wob([(x, 110), (x + 262, 104), (x + 266, 318), (x + 4, 322), (x, 110)], c)
        for q in range(2):
            u = x + 74 + q * 118
            wob([(u - 44, 146), (u + 44, 144), (u + 44, 250), (u - 44, 252), (u - 44, 146)], W, 6)
            p.ell(u, 206, 27, 32, None, W, 6)
            p.ell(u - 9, 198, 3.5, 5, W)
            p.ell(u + 9, 198, 3.5, 5, W)
            p.arc(u, 208, 13, 13, 20, 160, W, 5)
        for q in (54, 208):
            p.ell(x + q, 340, 30, 32, None, W, 8)
        wob([(x + 266, 300), (x + 300, 300)], W, 8)
    wob([(960, 86), (1130, 84), (1206, 190), (1216, 318), (962, 320), (960, 86)], R, 11)
    p.text('9', 'PermanentMarker', 190, 1056, 206, Y)
    p.ell(1196, 262, 17, 19, Y)
    for a in (-24, 0, 24):
        wob([(1222, 258 + a * .3), (1268, 256 + a * 1.8)], Y, 6)
    for q in (1016, 1150):
        p.ell(q, 340, 30, 32, None, W, 8)
    for i, (x, y, s) in enumerate(((930, 60, 22), (870, 40, 30), (790, 34, 38))):
        p.arc(x, y, s, s * .8, 150, 380, W, 7)
    return _worn(p.done(), 31, .8, 26)


@ul.drawn
def dropped(w=1300, h=560, seed=3, n=26):
    """tickets nobody had to show any more, a few pages of the Bellwether Post"""
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for i in range(n):
        big = i < 5
        a, b = (r.randint(74, 96), r.randint(84, 112)) if big else (r.randint(20, 34), r.randint(20, 32))
        g = Image.new('RGBA', (a, b), r.choice(('#c8c2aa', '#bdb8a4', '#d0c8a8')) if big else r.choice(('#d8c890', '#c8d0b8', '#d8a890', '#c8c2aa')))
        d = ImageDraw.Draw(g)
        if big:
            d.rectangle((6, 6, a - 7, 20), fill='#4a4a46')
            for y in range(28, b - 6, 7):
                d.line((6, y, a // 2 - 3, y), fill='#8a8678', width=3)
                d.line((a // 2 + 3, y, a - 7, y), fill='#8a8678', width=3)
        else:
            d.line((0, b // 2, a, b // 2), fill='#7a7462', width=3)
        g = g.rotate(r.uniform(-70, 70), Image.BICUBIC, expand=True)
        x, y = r.randint(0, w - g.width), r.randint(0, h - g.height)
        s = Image.new('RGBA', g.size, (14, 22, 20, 0))
        s.putalpha(g.getchannel('A').point(lambda v: v * 90 // 255))
        im.alpha_composite(s, (min(x + 4, w - g.width), min(y + 8, h - g.height)))
        im.alpha_composite(g, (x, y))
    return im


def underfoot(K):
    """the floor in front has its own old things to tell"""
    geo.floor_card(emblem(), X(720), D(292), 4.7, 4.7, rough=.42, name='floor noink flat')
    geo.floor_card(this_way('STREET', False, seed=14), X(452), D(315), 3.5, 1.9)      # clear of the bench in front
    geo.floor_card(this_way('TRAINS'), X(1378), D(262), 3.5, 1.9)
    geo.floor_card(chalk_train(), X(1192), D(318), 4.6, 2.5)
    geo.floor_card(dropped(), X(560), D(262), 9.4, 3.8, fade=.02)
    geo.floor_card(dropped(seed=8, n=22), X(1010), D(258), 8.6, 3.2, fade=.02)


# ================================================================================================= the ticket hall, x 0..344
def hall(K):
    s = ul.Station(-20, HALL, ribs=(103, 335), d=1.2, base=0., spring=34, c='#c6cfba')
    ul.stairs(K, s, 44, w=2.7, y=94, gate=.72, sign=None, lamps=False, power=330)
    ul.globe(K, s, 103, 100, color='#cfe8d4', power=30)
    s.enamel(48, 47, 'TO STREET', 2.1, .42, arrow='u')
    # the ticket window. Somebody lives behind the curtain and is in no hurry
    ul.ticket(K, s, 161, w=2.7, power=54, note=('CLOSED', "SINCE '71"))
    x, d = X(161), s.d

    def cloth_(i):
        pull = (0., .05, .13, .19)[i]
        g = G('curtain%d' % i)
        g.tube([(x - .54, d + .06, 2.26), (x + .54, d + .06, 2.26)], .012, brass(), 6)
        w = .74 - pull
        g.sheet(lambda a, t: (x - .52 + a * w * (1 - pull * .5 * math.sin(t * math.pi)), d + .07 + .035 * math.sin(a * (24 + 30 * pull)), 2.25 - t * 1.10), 40, 6, ul.patchwork(('#c8503c', '#e0b050', '#4a7a88', '#d8c8a0', '#7a8a4a'), .2, .25))
        g.build()
        if i == 3:                                                          # a nose, for a moment
            q = G('peek')
            q.ball(x + .30, d + .20, 1.80, .15, flat('#4a3a34', .8), 12, rz=.18)
            q.ball(x + .30, d + .06, 1.78, .042, flat('#e09080', .5), 8)
            for e in (.235, .365):
                q.ball(x + e, d + .055, 1.86, .024, flat('#fff4d8', .3), 6)
                q.ball(x + e + .006, d + .032, 1.858, .012, flat('#141010', .2), 6)
            q.build()
    poses(K, 'curtain', (142, 180, 144, 178), 4, 5, cloth_, mode='pingpong', wait=[7, 16], runs=1)
    ul.clock(K, 222, 60, r=.42, top=16)
    lost_property(K, s)
    s.g.quad(X(236), X(310), s.z(118.5), s.z(88.5), d - .02, paint('#2c4a40', .4, .4, .5))
    s.picture(next_train(), 273, 103.5, 2.5, .98, out=.03, rough=.5, glow=.12)
    s.conduit([(130, 40), (130, 118)], .018)
    s.conduit([(322, 36), (322, 130), (314, 130)], .02)
    s.done(62)


def tag(x, z, d, lines, w=.34, rot=0., bg='#e0d0a4'):
    geo.card(ul.ul_note(lines, bg, '#3a2a30', w=200, h=int(74 * len((lines,) if isinstance(lines, str) else lines))), x, z, w, w * .37 * len((lines,) if isinstance(lines, str) else lines), d, rot=rot, name='tag solid sharp')


def lost_property(K, s):
    """a counter with two shelves behind it; everything has its ticket"""
    g, d = s.g, s.d
    x0, x1, z0, z1 = X(213), X(289), 1.02, 2.42
    W, D_ = wood('#6a4a2c', .6, .35, .6), wood('#4a3020', .6, .4, .7)
    s.holes.append((x0, x1, z0, z1))
    for a, b, c, e in ((x0 - .10, x1 + .10, z1, z1 + .10), (x0 - .10, x0, z0, z1), (x1, x1 + .10, z0, z1)):
        g.box(a, b, d - .10, d + .06, c, e, D_)
    g.box(x0 - .16, x1 + .16, d - .30, d + .10, z0 - .07, z0, W)
    g.box(x0 - .10, x1 + .10, d - .13, d - .008, .06, z0 - .07, W)                      # panelled front
    for k in range(5):
        a = x0 + (x1 - x0) * (k + .06) / 5
        g.box(a, a + (x1 - x0) * .88 / 5, d - .15, d - .13, .22, .84, D_)
    b = d + 1.0
    g.box(x0 - .1, x1 + .1, b, b + .06, 0, 3.0, roomwall('#7a6c4c', '#ffc880', .42, .8, 2.5))
    g.box(x0 - .1, x1 + .1, d + .06, b, .74, .76, flat('#3a2c22'))
    sz = 1.42
    g.box(x0 - .1, x1 + .1, b - .44, b, sz - .03, sz, W)
    for a in (x0 + .92, x0 + 1.86):
        g.box(a - .02, a + .02, b - .44, b, .76, 2.3, D_)
    f = b - .24
    # upper shelf: gramophone, hats, the bird cage
    B = ul.gold(.12)
    g.box(x0 + .16, x0 + .50, f - .15, f + .15, sz, sz + .16, wood('#7a4a2a', .5, .3, .4))
    g.lathe([(.02, 0), (.035, .14), (.08, .26), (.21, .38), (.205, .385), (.07, .27)], x0 + .36, f, sz + .20, B, 18)
    g.tube([(x0 + .22, f, sz + .16), (x0 + .24, f, sz + .30), (x0 + .36, f, sz + .22)], .02, B, 6)
    for k, (c, r_) in enumerate((('#7a3a34', .15), ('#3a4a5a', .16), ('#c8a868', .15))):
        g.lathe([(r_, 0), (r_, .012), (r_ * .62, .02), (r_ * .60, .11), (r_ * .3, .13), (0, .13)], x0 + .72 + (k % 2) * .03, f, sz + k * .10, cloth(c), 16)
    cx = x0 + 1.22
    for k in range(12):
        a = k * math.pi / 6
        g.tube([(cx + .19 * math.cos(a), f + .15 * math.sin(a), sz + .03), (cx + .19 * math.cos(a), f + .15 * math.sin(a), sz + .32), (cx + .1 * math.cos(a), f + .08 * math.sin(a), sz + .44), (cx, f, sz + .48)], .008, B, 4, False)
    g.lathe([(.20, 0), (.20, .03), (0, .03)], cx, f, sz, B, 16)
    g.ball(cx + .03, f, sz + .19, .05, flat('#e8c040', .5), 9)
    g.ball(cx + .07, f - .02, sz + .25, .034, flat('#e8c040', .5), 8)
    # bear with one ear, a vase, books
    F = cloth('#b07a40')
    bx = x0 + 2.12
    g.ball(bx, f, sz + .13, .12, F, 12)
    g.ball(bx, f - .03, sz + .31, .10, F, 12)
    g.ball(bx - .08, f - .02, sz + .40, .036, F, 8)
    for sd in (-1, 1):
        g.ball(bx + sd * .11, f - .09, sz + .05, .05, F, 8)
        g.ball(bx + sd * .035, f - .125, sz + .33, .012, flat('#1a1818', .2), 6)
        g.ball(bx + sd * .12, f - .03, sz + .18, .042, F, 8)
    for k, c in enumerate(('#a83a34', '#3a6a7a', '#d8b060')):
        g.box(x0 + 2.36 + k * .075, x0 + 2.43 + k * .075, f - .1, f + .12, sz, sz + .27 + .04 * (k % 2), flat(c, .7))
    # lower shelf and counter: suitcases, one good boot, teeth in a glass
    for a, b_, z, h, c in ((.10, .82, .76, .34, '#7a4a30'), (.16, .74, 1.10, .24, '#3f5a50')):
        g.box(x0 + a, x0 + b_, f - .18, f + .14, z, z + h, paint(c, .6, .5, .6))
        for q in (.2, .8):
            m = x0 + a + (b_ - a) * q
            g.box(m - .02, m + .02, f - .188, f - .18, z, z + h, flat('#c8a868', .5))
        g.box(x0 + (a + b_) / 2 - .06, x0 + (a + b_) / 2 + .06, f - .21, f - .18, z + h - .06, z + h - .02, brass())
    bt = flat('#6a3420', .35)
    g.box(x0 + 1.06, x0 + 1.34, d - .22, d - .10, z0, z0 + .07, bt)
    g.lathe([(.065, 0), (.07, .12), (.075, .25), (.06, .25)], x0 + 1.12, d - .16, z0 + .05, bt, 12)
    g.lathe([(.05, 0), (.055, .12), (.05, .12)], x0 + 2.26, d - .18, z0, flat('#a8d0d0', .1), 12)
    g.box(x0 + 2.225, x0 + 2.295, d - .245, d - .235, z0 + .03, z0 + .07, flat('#f8f4e8', .3))
    g.lathe([(.075, 0), (.07, .02), (.05, .05), (0, .055)], x0 + 1.72, d - .18, z0, B, 14)       # the bell on the counter
    # crutches, hung in the middle where everybody sees them
    for k in (-1, 1):
        q, w_ = x0 + 1.66 + k * .15, wood('#8a5228', .75, .3, .2, along='z')
        P = lambda a, z: (q + a - k * .22 * (z - 1.7), d + .30 - .06 * k, z)
        for e in (-1, 1):
            g.tube([P(e * .115, 2.30), P(e * .105, 1.75), P(e * .02, 1.36)], .019, w_, 6)
        g.rod(P(0, 1.40), P(0, 1.04), .022, w_, 6)
        g.rod(P(-.15, 2.31), P(.15, 2.31), .040, cloth('#a83a34'), 8)
        g.rod(P(-.11, 1.86), P(.11, 1.86), .020, w_, 6)
    geo.card(ul.ul_note(('CRUTCHES, 1 PAIR.', 'HOW DID HE LEAVE?'), '#e8d8ac', '#3a2a30', w=320, h=112), x0 + 1.60, .70, 1.16, .41, d - .17, rot=.025, name='tag solid sharp')
    tag(x0 + .46, 1.21, d + .52, 'TUBA?', .34, -.05)
    tag(x0 + 2.12, 1.33, d + .5, 'STAYS', .30, .05)
    g.lathe([(.03, .10), (.05, .08), (.16, 0), (.15, 0)], (x0 + x1) / 2, d + .34, 2.34, paint('#2c6a4c', .25, .1, .3), 14)
    lamp('AREA', ((x0 + x1) / 2, d + .25, 2.36), 46, '#ffcc88', 2.2, size_y=.25, at=((x0 + x1) / 2, b - .1, 1.3))
    s.enamel(251, 133, 'LOST PROPERTY', 2.75, .36, bg='#2c5c4c', chips=.25)
    K.glow(251, 158, 38, '#ffcc88', .11)


def eli(K):
    d = 1.2
    if K.state == 'eli_gone_a':
        with own(K, 11):
            geo.card(ul.ul_note(('FOUND.', 'THANK YOU.', 'MARA'), '#e8dcc0', '#8a2430', w=220, h=200), X(309), Z(156, d), .62, .56, d - .02, rot=-.04, name='found solid sharp')
        return
    geo.card(art2d.poster('missing'), X(309), Z(154, d), .60, .84, d - .02, rot=.02, fade=.08, name='missing solid sharp')
    geo.card(ul.ul_note(('WE LOOKED TOO.', 'THE MOLES'), '#c8a878', '#2a2028', w=240, h=120), X(310), Z(175.5, d), .80, .40, d - .05, rot=-.05, name='moles note solid sharp')


# ================================================================================================= the long wall, x 344..1446
def wall(K):
    s = ul.Station(HALL, END, ribs=(596, 846, 1096, 1346), spring=34, clear=[(MURAL[0] - 4, MURAL[1] + 4)], c='#ccd5c0')
    # first bay: the name, and who keeps the lights on
    ul.mark(s, 371, 108, 'MOLES', 1.75, color='#d8921e')
    s.mosaic(459, 82, w=4.1)
    s.picture(bills(), 459, 128, 4.1, .85, out=.016)
    s.ad(546, 92, 'sea', 1.2, torn=1)
    s.enamel(546, 136, ('THIRD RAIL', 'STILL BITES'), 1.2, .56, bg='#8a2a2c', chips=.4)
    # third bay: directions, water, roots
    s.enamel(906, 91, ('WAIT', 'FOR THE BELL', 'THEN STEP'), 1.15, .92, bg='#8a2a2c', chips=.55)
    s.mosaic(988, 82, t='FLOODGATE', w=3.7, cols=96, rows=27, arrow='r')
    s.plaque(1068, 92, 'flood')
    s.picture(ul.ul_note(('MIND THE HANDCAR', 'IT HAS NO BRAKES'), '#c8a878', '#2a2028', w=360, h=130), 966, 128, 2.2, .79, rot=.025, out=.03)
    ul.grating(K, s, 1030, 31, 1.9, .8, power=420, fall=(6, 262), ivy=True, color=COLD)
    g = G('roots')
    ul.roots(g, s.shell, 1066, 22, 10, 1.4, 1.2)
    g.build()
    # fourth bay: the line as it was, and an old promise
    s.map(1176, 92, 2.9)
    s.ad(1262, 90, 'fizz', 1.45, torn=2, under='dance', note=('1971', 'TASTE'))
    s.ad(1398, 90, 'first', 1.45, torn=1)
    s.conduit([(1140, 42), (1140, 60)], .02)
    s.done(46)
    if K.state == 'mural_paint4':
        w = (*MURAL, 46, 146)
        mu.spread(w, 4.3, mu.coat(s.tile, mu.still_running(), w, 4.3, .45, '#a9b49f', .22))
    # the bay that waits: a little more light, the same from end to end
    m = (MURAL[0] + MURAL[1]) / 2
    lamp('AREA', (X(m), .9, Z(20, .9)), 90, '#dcebd8', 7.6, size_y=.5, at=(X(m), 4.3, Z(120, 4.3)))
    ul.portal(K, s, END, 1600, show='red')
    ul.track(K, HALL - 4, 1700, front=.2)
    return s


def days(K):
    """the Moles count. On the evening when Number 9 comes home they wipe the slate"""
    x, z, d = X(1057), Z(133, 4.3), 4.26
    n = '0' if K.state == 'nine_days' else '6,177'
    g = G('slate')
    g.box(x - .92, x + .92, d - .03, d + .02, z - .66, z + .66, wood('#8a6a44', .6, .4, .5))
    g.build()
    geo.card(slate(n), x, z, 1.72, 1.20, d - .04, .5, name='slate solid sharp')


def closed(K):
    """hangs on the bay until Kiki takes it down; a picture of its own, so the tiles under it are whole"""
    if K.state in ('kiki_kit', 'mural_paint4'):
        return
    with grab() as o:
        x, z, d = X(720), Z(98, 4.3), 4.16
        g = G('closed board')
        g.box(x - 1.62, x + 1.62, d, d + .05, z - .63, z + .63, wood('#5a4634', .5, .5, .7))
        for k in (-1, 1):
            g.wire((x + k * 1.3, d - .01, z + .62), (x + k * .9, d + .03, z + 1.02), .02, .018, steel(), 8)
            g.ball(x + k * .9, d, z + 1.03, .04, iron(), 8)
        g.build()
        geo.card(closed_board(), x, z, 3.1, 1.19, d - .012, .35, name='closed solid sharp')
    K.sprite('closed_board', 'still', 720, 98, o, unless='quest:paint4=step1 | quest:paint4=done')
    with grab() as o:                                                                # under it, what the street thought of that. It hangs until Kiki needs the wall
        d = 4.24
        for left, u, y, r_ in ((True, 684.5, 132.6, 0.), (False, 778.5, 134.6, .030)):
            geo.card(petition(left), X(u), Z(y, d), (131 if left else 89) / 28, 32 / 26.63, d, .9, rot=r_, name='petition sharp noink')
    K.sprite('petition', 'still', 720, 132, o, unless='quest:paint4=step1 | quest:paint4=done')


def kiki_kit(K):
    """the board stands on its end against the column, and it makes a good table for brushes"""
    with own(K, 21):
        g = G('kiki')
        x, f = X(897), D(217)
        n0 = len(g.v)
        g.box(x - .58, x + .58, f + .18, f + .23, 0, 2.3, wood('#5a4634', .5, .5, .7))
        ul._tilt(g, n0, x, 0, .05)
        geo.card(closed_board(), x + .055, 1.15, 2.2, .98, f + .166, .35, rot=math.pi / 2 - .05, name='closed solid sharp')
        for a, dd, c in ((-.42, .02, '#c8402e'), (-.08, -.02, '#e8b83a'), (.30, .0, '#2f7a78')):
            g.lathe([(.12, 0), (.12, .26), (.105, .26), (.105, .22), (0, .22)], x + .9 + a * .9, f + .12 + dd, 0, metal('#a8aeb0', .35, .1, .3), 14)
            g.lathe([(.105, .235), (0, .235)], x + .9 + a * .9, f + .12 + dd, 0, flat(c, .3), 14)
            g.box(x + .9 + a * .9 - .03, x + .9 + a * .9 + .02, f - .006 + dd, f + .004 + dd, .10, .25, flat(c, .3))
        g.rod((x + .74, f + .12, .02), (x + .60, f + .2, 1.55), .014, wood('#c89a60', .7), 6)
        g.lathe([(.05, -.14), (.05, .14)], x + .60, f + .19, 1.58, cloth('#e8b83a'), 12, 'x')
        a, b = (x + .34, f + .03, .02), (x + .20, f + .13, 1.02)                     # the petition, rolled up with a rubber band. That one she keeps
        at = lambda t: tuple(p + (q - p) * t for p, q in zip(a, b))
        g.rod(a, b, .058, flat('#ddd2b2', .9), 14), g.rod(at(-.002), at(1.004), .030, flat('#8a7f64', .9), 10), g.rod(at(.50), at(.53), .062, flat('#b8322a', .6), 14)
        g.build()


def platform_things(K):
    ul.platform(K, -60, HALL, edge=1.2, pit=False)
    x0, x1 = X(HALL), X(1700)                                                    # the platform's edge (the track is laid by wall())
    g = G('edge')
    g.box(x0, x1, D(404), -.50, -.3, 0, ul.slabfloor())
    g.box(x0, x1, -.496, .03, -.10, .014, stone('#949c90', .55, .9, blocks=(1.5, 9.), speck=.35))
    g.box(x0, x1, -.02, .3, -.9, -.11, concrete('#4c5450'))
    g.box(X(HALL) - .1, X(HALL), .0, 1.25, -.9, -.002, concrete('#4c5450'))
    g.build()
    q = G('line noink flat')
    q.quadz(x0, x1, -.86, -.60, .003, st.line_paint('#c8a040', .62))
    q.build()
    ul.girder(K, -20, 1660, -4, 13)
    ul.columns(K, (572, 870, 1120, 1322), y=13)
    geo.floor_card(standback(), X(520), D(229), 3.1, .62, fade=.45)
    geo.floor_card(prints(), X(196), D(272), X(330), 7.2, fade=.1)
    underfoot(K)
    # Greyline has been here, too
    g = G('grey things')
    ul.greycase(g, X(318), D(212), 0., .92, .62, .6)
    g.build()
    g = G('platform things')
    ul.scales(g, 946, 217)
    # the bucket under the roots
    b = metal('#8a9698', .35, .3, .4)
    g.lathe([(.12, 0), (.165, .28), (.175, .29), (.155, .28), (.13, .22), (0, .22)], X(1066), D(216), 0, b, 18)
    g.tube([(X(1066) + .17 * math.cos(a), D(216) - .03, .28 + .15 * math.sin(a)) for a in (k * math.pi / 10 for k in range(11))], .008, iron(), 5)
    g.build()
    for u, y, w, h in ((640, 302, 84, 14), (1030, 290, 96, 16)):
        st.puddle(K, u, y, w, h, z=0., tint='#2c403e')
        K.add_life('water', rect=[u - w * .36, y - h * .28, w * .72, h * .56], tint='#a8d8c8', alpha=.18, speed=5)
    # leaves the street has sent down, a few tokens
    r = random.Random(8)
    q = G('leaves noink')
    for _ in range(26):
        u = 6 + abs(r.gauss(0, 60))
        q.rbox(X(u), D(r.uniform(219, 300)), .006, r.uniform(.07, .12), r.uniform(.16, .30), .004, r.uniform(0, 3), flat(r.choice(['#8a5a2a', '#a8782c', '#6a5a30']), .8))
    q.build()


def planks(K):
    """how the Moles come and go: two boards over the pit, boots welcome"""
    with own(K, 31):
        g, x = G('planks'), X(410)
        W = wood('#8a6a44', .6, .6, .8, along='y')
        for k in range(3):
            g.box(x - .48 + k * .33, x - .17 + k * .33, -.12, 4.25, .02 + .004 * k, .07 + .004 * k, W)
        for dd in (.35, 2.2, 3.9):
            g.box(x - .56, x + .56, dd, dd + .1, -.04, .018, wood('#6a4e34'))
        for sd in (-1, 1):
            for dd in (.1, 4.1):
                g.rod((x + sd * .60, dd, -.6), (x + sd * .60, dd, .92), .025, iron(), 6)
            g.wire((x + sd * .60, .1, .9), (x + sd * .60, 4.1, .9), .16, .016, cloth('#c8b080'), 10)
        g.build()
        geo.card(ul.ul_note('ONE AT A TIME', '#c8a878', '#2a2028', w=260, h=70), x, .62, 1.12, .28, .06, rot=.02, name='plank note solid sharp')


def handcar(K):
    g = G('handcar')
    ul.handcar(g, 1000, load=False)
    x, z = X(1000), -.04
    ul.greycase(g, x - .52, 2.75, z, .9, .56, .6)
    ul.greycase(g, x + .50, 2.85, z, .8, .42, .6, label=None, c='#7c8890')
    g.ball(x + .52, 2.7, z + .52, .17, cloth('#7a6a4a'), 12, rz=.12)                # somebody's lunch in a cloth
    g.build()


# ================================================================================================= the night watch
def hammock(K):
    gone = K.state == 'moles_gone'
    xa, xb, d = X(1239), X(1322) - .20, -.28
    za, zb = 1.52, 1.62
    with own(K, 41):
        def net(i, h):
            sag = .86
            B = ul.patchwork(('#a8503c', '#c89a48', '#4a7080', '#8a8a5a', '#7a4a5a'), .26, .4)
            C = lambda t: za + (zb - za) * t - sag * 4 * t * (1 - t) * (1 - .25 * abs(2 * t - 1))
            q = G('hammock%d' % i)
            for sd in (-1, 1):                                                   # ropes to the pipe and the column
                for k in range(5):
                    e = .16 if sd < 0 else .84
                    q.wire((xa if sd < 0 else xb, d, za if sd < 0 else zb), (xa + (xb - xa) * e, d - .32 + k * .16, C(e) + .10 * abs(k - 2) / 2), .02, .008, flat('#c8b890'), 5)
            f = lambda a, t: (xa + (xb - xa) * (.16 + .68 * a), d - .36 + .72 * t, C(.16 + .68 * a) + .22 * (2 * t - 1) ** 2 - .02)
            q.sheet(f, 24, 10, cloth('#8a8468', '#6a7a6a', .10))
            if not gone:
                bump = lambda a: (.30 + h) * math.exp(-((a - .60) / .22) ** 2) + .20 * math.exp(-((a - .25) / .2) ** 2)
                q.sheet(lambda a, t: (xa + (xb - xa) * (.24 + .50 * a), d - .40 + .74 * t, C(.24 + .50 * a) + .04 + (.10 + bump(a)) * math.sin(math.pi * min(1., .06 + .94 * t)) ** .6 - (.14 + .04 * math.sin(a * 17)) * (t < .05)), 26, 9, B)
                bx = xa + (xb - xa) * .20                                       # boots
                for k, e in ((0, -.16), (1, .06)):
                    q.lathe([(.06, 0), (.065, .16), (0, .18)], bx, d + e, C(.2) + .16, flat('#3a2a22', .5), 10, 'x')
                    q.slab([(bx - .07, C(.2) + .10), (bx + .03, C(.2) + .10), (bx + .02, C(.2) + .42), (bx - .07, C(.2) + .40)], d + e - .06, d + e + .06, flat('#4a3024', .5))
                hx, hz = xa + (xb - xa) * .775, C(.775) + .24                    # head, helmet over the eyes, lamp still on
                q.ball(hx, d - .08, hz, .125, flat('#a87850', .7), 12)
                q.ball(hx + .02, d - .17, hz - .05, .085, flat('#6a4a34', .9), 10)       # beard
                q.lathe([(.18, 0), (.165, .03), (.15, .10), (.09, .17), (0, .19)], hx + .01, d - .10, hz + .03, paint('#e8b83a', .35, .3, .4), 16)
                q.lathe([(.05, 0), (.055, -.05), (0, -.05)], hx + .01, d - .24, hz + .10, steel(), 10, 'y')
                q.ball(hx + .01, d - .30, hz + .10, .034, emit('#ffe8b0', 6, 2.6), 8)
                q.tube([(xa + (xb - xa) * .6, d - .36, C(.6) + .10), (xa + (xb - xa) * .59, d - .47, C(.6) - .10), (xa + (xb - xa) * .60, d - .46, C(.6) - .34)], [.045, .042, .034], cloth('#5a6a7a'), 7)      # an arm hangs out
                q.ball(xa + (xb - xa) * .60, d - .46, C(.6) - .39, .045, flat('#a87850', .7), 8)
            else:
                c = xa + (xb - xa) * .5                                         # folded, as one leaves a guest room
                for k in range(4):
                    q.box(c - .30 + .01 * k, c + .28 - .01 * k, d - .20, d + .18, C(.5) + .02 + k * .055, C(.5) + .068 + k * .055, B)
            q.build()
        if gone:
            net(0, 0.)
        else:
            poses(K, 'watch', (1234, 1322, 172, 212), 4, 1.7, lambda i: net(i, (0., .025, .05, .065)[i]), mode='pingpong')
        # the drain pipe it hangs on
        g = G('drain')
        p = X(1239)
        g.tube([(p, d, 0), (p, d, Z(16, d))], .075, metal('#5a6a60', .5, .5, .7), 12)
        for z in (.12, 1.0, 1.9, 3.3, 5.2):
            g.lathe([(.075, 0), (.105, .01), (.105, .07), (.075, .08)], p, d, z, metal('#4a5a50', .5, .5, .7), 12)
        g.lathe([(.09, 0), (.12, .05), (.12, .12), (.09, .14)], p, d, 1.50, cloth('#c8b890'), 10)
        g.build()
        if gone:
            geo.card(ul.ul_note(('GONE HOME.', 'LEFT YOU A LAMP.'), '#d8c8a0', '#28406a', w=300, h=130), X(1283), Z(140, -.4), 1.5, .65, d - .10, rot=-.03, name='watch note solid sharp')
        else:
            geo.card(ul.ul_note(('NIGHT WATCH', 'WAKE ME IF THEY COME'), '#c8a878', '#2a2028', w=330, h=130), X(1283), Z(140, -.4), 1.65, .65, d - .10, rot=.03, name='watch note solid sharp')
        q = G('strings noink')
        for k in (-1, 1):
            q.rod((X(1283) + k * .6, d - .09, Z(132, -.4)), (X(1283) + k * .55, d, Z(16, d)), .005, flat('#c8b890'), 4)
        q.build()
        if gone:
            ul.lantern(K, 1300, 214.5, d=-.3, power=34)
            K.glow(1300, 206, 26, WARM, .15)
        else:
            ul.cage(K, 'cage_watch', 1295, 119, power=70, top=16, sway=1.2)
            K.glow(1300, 180, 24, '#ffe0a0', .10)


# ================================================================================================= lamps
def lamps(K):
    ul.tube(K, 'tube_hall', 296, 42, 'flicker', top=14, power=340)
    ul.tube(K, 'tube_name', 452, 42, 'on', top=14, power=420)
    ul.tube(K, 'tube_dead', 536, 42, 'dead', top=14)
    ul.tube(K, 'tube_flood', 962, 42, 'flicker', top=14, power=400)
    ul.tube(K, 'tube_map', 1176, 42, 'on', top=14, power=420)
    ul.tube(K, 'tube_fallen', 1402, 42, 'fallen', top=14)
    ul.cage(K, 'cage_plank', 398, 146, power=110, top=14, sway=1.6)
    ul.cage(K, 'cage_car', 1018, 150, power=110, top=14, sway=1.3)
    ul.hangsign(K, 'trains', 1486, 56, top=16, w=2.4)
    for u, y, r, p, c in ((206, 250, 78, 900, WARM), (404, 252, 66, 860, WARM), (1030, 252, 66, 760, WARM), (1296, 250, 60, 800, WARM), (720, 262, 120, 560, '#dcecd8')):
        if u == 1296 and K.state == 'moles_gone':
            continue
        ul.pool(K, u, y, r, p, c)


def daylight(K):
    """what falls down the stairs lies on the floor as a long cold tongue"""
    lamp('SPOT', (X(40), .9, 5.2), 4200, COLD, .35, at=(X(84), D(286), 0), spot=34)


def far_lamps(K):
    """headlamps deep in the tunnel: somebody down there looks up now and then"""
    def at(i):
        if i < 0:
            return
        g = G('far lamps noink')
        for a, b in (((1514, 152), (1527, 158)), ((1516, 151), (1527, 156)), ((1519, 153), (1526, 157)), ((1522, 152), None))[i], :
            for p in (a, b):
                if p:
                    g.ball(X(p[0]), 4.2, Z(p[1], 4.2), .034, emit('#ffe6a8', 7, 2.8), 8)
        g.build()
    sets = []
    for i in range(4):
        with grab() as o:
            at(i)
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim('far_lamps', (1504, 1538, 142, 168), 4, 2, pose, extra=True, mode='pingpong', wait=[5, 14], requires='!boss_kowal')


def rat(K):
    """a grey nose over the platform's edge, now and then"""
    x, d, F = X(1086), .10, flat('#8e8680', .9)

    def at(i):
        h = (-.34, -.10, .02, .02)[i]
        q = G('rat%d noink' % i)
        q.ball(x, d, h + .05, .095, F, 12, rz=.085)
        q.ball(x - .08 if i < 3 else x + .08, d - .05, h + .03, .055, F, 10)
        q.ball(x - .13 if i < 3 else x + .13, d - .07, h + .03, .018, flat('#d88a80', .5), 7)
        for sd in (-1, 1):
            q.ball(x + sd * .055, d + .01, h + .135, .038, flat('#a88078', .8), 8, ry=.015)
        q.ball(x - .05 if i < 3 else x + .05, d - .09, h + .075, .013, flat('#101010', .1), 6)
        q.build()
    poses(K, 'rat', (1076, 1096, 202, 217), 4, 4, at, mode='pingpong', wait=[6, 15])


def laundry(K):
    g = G('washing line noink')
    a, b = (X(1126), -.33, Z(134, -.34) + .012), (X(1236), -.33, Z(134, -.34) + .012)
    g.wire(a, b, .16, .014, flat('#4a3c30', .9), 16)
    g.build()
    if K.state == 'moles_gone':                                                # they have packed. One sock always stays behind
        with own(K, 61):
            ul.laundry(K, 'sock', (1160, 137.5), (1184, 138), n=1, d=-.34, move=1, sag=0., kinds=('sock',), colors=('#d86a34',))
        return
    ul.laundry(K, 'wash', (1138, 135), (1234, 134), n=5, d=-.34, move=3, sag=.16, kinds=('sock', 'shirt', 'towel', 'sock', 'trousers'), colors=('#d86a34', '#c8b48a', '#5a7a8a', '#a8503c'))


# ================================================================================================= in front of the fight
def front(K):
    with grab() as o:
        g = G('fg bench')
        ul.bench(g, 470, 388, w=2.6)
        g.build()
    K.front('bench', [(470, 388)], o, parallax=1.2, dark=.45)
    with grab() as o:
        g = G('fg cases')
        ul.greycase(g, X(1210), D(392), 0, 1.3, .95, .9)
        ul.greycase(g, X(1210) + 1.25, D(394), 0, .9, .6, .8, label=None)
        g.lathe([(.18, 0), (.165, .03), (.15, .10), (.09, .17), (0, .19)], X(1210) + 1.2, D(394), .60, paint('#e8b83a', .35, .3, .4), 16)
        g.build()
    K.front('cases', [(1210, 388)], o, parallax=1.25, dark=.45)
    for i, u in enumerate((330, 1010)):
        with grab() as o:
            g, d, r = G('fg cables%d' % i), -2.2, random.Random(i + 3)
            for k in range(5):
                a = X(u) - 4.6 + r.uniform(-.5, .5)
                b = a + r.uniform(7., 9.5)
                g.wire((a, d - .05 * k, Z(-44, d)), (b, d - .05 * k, Z(-40, d)), r.uniform(1.1, 2.1), r.uniform(.022, .06), rubber(), 22)
            g.build()
        K.front('cables%d' % i, [(u, 10)], o, parallax=1.1, dark=.4)


def build(K):
    ul.dark(K)
    hall(K)
    eli(K)
    wall(K)
    days(K)
    platform_things(K)
    handcar(K)
    ul.booth(K, 1392)
    laundry(K)
    lamps(K)
    daylight(K)
    closed(K)
    far_lamps(K)
    rat(K)
    hammock(K)
    life.alive(K, 'stair_pigeon', 'pigeon', 63, 168.6, face=-1, d=2.65)
    if K.state == 'nine_home':
        with own(K, 51):
            sb.outside(K, 'nine_home', 104, d=1.9, z=-.46, headlight=False, dest='KESSLER ST')
            ul.pool(K, 466, 256, 66, 520, '#ffc070')
            K.glow(466, 172, 60, '#ffc878', .12)
    else:
        planks(K)
    if K.state == 'kiki_kit':
        kiki_kit(K)
    front(K)
    for u, y in ((520, 24), (1066, 60), (1376, 24), (672, 22)):
        K.add_ambient('drip', u, y, rate=.4)
    K.add_ambient('dust_motes', 300, 90, w=520, h=150, rate=1.5)
    K.add_ambient('dust_motes', 1100, 90, w=480, h=150, rate=1.2)
    K.add_ambient('leaves', 40, 120, w=50, rate=.15)
