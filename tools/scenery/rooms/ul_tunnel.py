"""Service Tunnel 3: a long dark with a home in it.

THE PICTURE: one endless concrete wall with a clear track in front of it, and three great arches cut into it. In the first the old branch line
runs away into nothing. In the second, half-way, brick and lamplight: the Moles' camp, warm as a kitchen, the whole room seen through its
arch like a doll's house. In the third, at the east end, Number 9 looks out from under her dust sheets.

THE LIGHT: no hour. Green dark, sodium lamps far apart, pink over the tomatoes, amber out of the camp and across the rails, then the white
of the developer's tube through a hole in the wall, candles, and at last the maroon nose in the lamp of the siding.

THE STORIES
* The toll: Kowal's horn on its rib and the price list below it. Greyline pays double.
* The washroom: a barber, and a bath that is fed from the leaking steam pipe. Wednesday is bath day.
* The crew lockers of 1971 (quest punch: "I left my brass punch in the crew locker in Tunnel 3"), buried under junk; OTIS stands open.
* A red wire runs from the fuse board past everything that belongs to Greyline, through the arch, to one kettle: DON'T, IT'S THE KETTLE.
* Greyline has knocked a corridor through the bricks. Somebody has written what everybody thinks: THIS WAS A WALL.
* SHH. SHE'S ASLEEP. That is Number 9, last train of line 4. When Otis has fetched her (quest train4) the sign says: SHE WOKE UP."""
import contextlib
import random

from kit import street as st
from kit import under as ul
from kit.arch import *
from scn.all import *

PREVIEW = ['nico', 'moles_brawler', 'otis', 'moles_heavy', 'moles_flanker', 'grays_brawler']
STATES = dict(
    moles_gone=dict(region=(1030, 1336, 70, 310), requires='boss_kowal'),              # "The Moles packed up their lamps and went"
    siding_empty=dict(region=(1722, 1920, 66, 292), requires='quest:train4=done'),     # she stands at Kessler Street now
)
WD = 3.0                              # the wall stands three metres behind the wall line: there is a track in front of it, and it is clear
WARM, SOD, COLD = '#ffb860', '#ffa24a', '#cfeaf4'
CAMP, CW, CD = 1187, 4.2, 2.7         # middle of the camp's arch, its half width and its depth in metres
SID, SW = 1826, 3.1
MARK = 'PermanentMarker-Regular.ttf'


def light(K):
    from district import underline as un
    un.light(K, .96, .80)


def F(d):
    """screen line of a foot that stands d metres behind the wall line"""
    return 214 - 8.652 * d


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
    if at:
        geo.aim(o, at)
    return o


def pool(*a, **k):
    return dull(ul.pool(*a, **k))


def dull(o):
    """an unseen lamp that is not mirrored in the wet floor"""
    o.visible_glossy = False
    return o


def poses(K, name, region, frames, fps, build, **more):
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


def note(lines, u, y, d, w, h, bg='#c8a878', fg='#2a2028', rot=0., px=260, name='note'):
    geo.card(ul.ul_note(lines, bg, fg, w=px, h=int(px * h / w)), X(u), Z(y, d), w, h, d, rot=rot, name=name + ' solid sharp')


# ================================================================================================= pictures
@ul.drawn
def toll_board(w=300, h=330):
    p = ul.Pen(w, h, '#2c4a40')
    p.rect(6, 6, w - 6, h - 6, None, 4, '#e8b83a', 5)
    p.text('TOLL', 'BebasNeue', 104, w / 2, 62, '#e8b83a', w * .78)
    for i, (a, b) in enumerate((('ON FOOT', '1 TIN'), ('SINGING', 'FREE'), ('GREYLINE', 'DOUBLE'))):
        y = 146 + i * 62
        p.text(a, 'BebasNeue', 50, 24, y, '#f0e8d0', 150, 'l')
        p.text(b, 'BebasNeue', 50, w - 24, y, '#f0e8d0' if i < 2 else '#f08a5a', 106, 'r')
    return ul._enamel(p.done(), 4, .3)


@ul.drawn
def photo(i=0, w=120, h=120):
    """pictures on the string: the sea, a birthday, a dog, two people, a very small sun"""
    p = ul.Pen(w, h, '#efe6d0')
    a, b, c = (('#7ab0c8', '#e8d08a', '#c85a3a'), ('#5a3a34', '#e8b83a', '#d86a5a'), ('#8aa86a', '#7a4a2a', '#f0e0c0'), ('#c89a6a', '#3a5a7a', '#a8433c'), ('#28405a', '#f0c040', '#3a6a4a'))[i % 5]
    p.rect(9, 9, w - 9, h - 26, a)
    if i % 5 == 0:
        p.rect(9, 62, w - 9, h - 26, b)
        p.poly([(40, 60), (78, 60), (60, 26)], c)
    elif i % 5 == 1:
        p.rect(36, 56, 86, 90, c)
        for k in range(3):
            p.line([(46 + k * 15, 56), (46 + k * 15, 42)], '#fff4d8', 3)
            p.ell(46 + k * 15, 37, 4, 6, b)
    elif i % 5 == 2:
        p.ell(60, 70, 24, 16, b)
        p.ell(84, 50, 13, 12, b)
        p.line([(38, 64), (24, 42)], b, 5)
        p.ell(88, 48, 2, 2, '#101010')
    elif i % 5 == 3:
        for x, q in ((44, b), (76, c)):
            p.ell(x, 40, 11, 12, '#d8a07a')
            p.rect(x - 15, 54, x + 15, 94, q, 6)
    else:
        p.ell(60, 46, 15, 15, b)
        p.rect(9, 76, w - 9, 94, c)
    return p.done()


@ul.drawn
def arrow(w=300, h=110, seed=1):
    """chalk on the floor: this way out"""
    p = ul.Pen(w, h, (0, 0, 0, 0))
    r = random.Random(seed)
    for k in range(3):
        o = r.uniform(-5, 5)
        p.line([(16, h / 2 + o), (w - 30, h / 2 + o * .4)], '#d8d4c0', 6)
        p.line([(w - 84, 18 + o), (w - 22, h / 2), (w - 88, h - 18 + o)], '#d8d4c0', 6)
    im = p.done()
    im.putalpha(ul.art2d._rough(im.getchannel('A'), seed + 3, 3, 40, 120))
    return im


@ul.drawn
def rug(w=600, h=600):
    """a round rug, plaited from everything that was too worn to wear"""
    p, r = ul.Pen(w, h, (0, 0, 0, 0), k=2), random.Random(4)
    cs = ('#6e5a4c', '#7c6a50', '#5c6460', '#84705a', '#6c4e48', '#7a7058')
    for i in range(13):
        a = 292 - i * 22
        p.ell(w / 2 + r.uniform(-3, 3), h / 2 + r.uniform(-3, 3), a, a, cs[(i * 5 + i // 4) % 6])
        n = max(6, int(a / 9))
        for k in range(n):
            t = 2 * math.pi * k / n + i
            p.line([(w / 2 + (a - 3) * math.cos(t), h / 2 + (a - 3) * math.sin(t)), (w / 2 + (a - 19) * math.cos(t + .06), h / 2 + (a - 19) * math.sin(t + .06))], '#4e443c', 2)
    return p.done()


@ul.drawn
def blot(w=300, h=300, seed=1):
    """oil, water, seventeen years"""
    p, r = ul.Pen(w, h, (0, 0, 0, 0), k=1), random.Random(seed)
    for _ in range(46):
        a, q = r.uniform(0, 6.3), 110 * r.random() ** .7
        b = r.uniform(5, 34) * (1.2 - q / 130)
        p.ell(w / 2 + q * math.cos(a), h / 2 + q * math.sin(a) * .8, b * 1.3, b * r.uniform(.5, 1.), (22, 28, 28, 84))
    from PIL import ImageFilter
    return p.done().filter(ImageFilter.GaussianBlur(5))


@ul.drawn
def big3(w=900, h=260):
    p = ul.Pen(w, h, (0, 0, 0, 0))
    p.text('SERVICE TUNNEL', 'BebasNeue', 120, 20, h / 2, '#c8c8b0', 560, 'l')
    p.ell(745, h / 2, 112, 112, '#c8c8b0')
    p.text('3', 'BebasNeue', 200, 745, h / 2, '#3a4440')
    im = p.done()
    im.putalpha(ul.art2d._rough(im.getchannel('A'), 4, 3, 46, 130))
    return im


@ul.drawn
def crack(w=200, h=200):
    p, r = ul.Pen(w, h, (0, 0, 0, 0)), random.Random(9)
    for k in range(9):
        a, x, y = k * .7 + r.uniform(-.2, .2), 82., 116.
        pts = [(x, y)]
        for _ in range(4):
            a += r.uniform(-.35, .35)
            x, y = x + math.cos(a) * 30, y + math.sin(a) * 30
            pts.append((x, y))
        p.line(pts, '#f4f8f4', 4)
    p.ell(82, 116, 9, 9, '#10181a')
    return p.done()


# ================================================================================================= the wall
def ribs(t, us):
    g, sh = t.g, t.shell
    for u in us:
        x = X(u)
        sh.rib(g, x, .42, .16, t.ribm)
        ul.rivets(g, [(x + k * .13, t.d - .16, .3 + j * .55) for k in (-1, 1) for j in range(8)], .03, iron(), 6)
        g.box(x - .27, x + .27, t.d - .24, t.d, 0, .28, t.trim)


def arch(t, u, hw, zs, rise, key='#98a096', c='#7e867e'):
    """a great opening in the wall"""
    x, g, d = X(u), t.g, t.d
    t.holes.append((x - hw, x + hw, 0., zs + rise))
    ul._spandrels(g, x, hw, zs, rise, d, t.lin, 20)
    ul.voussoirs(g, x, zs, hw, rise, .36, d - .07, d + .3, stone(c, .7, .9), 25, stone(key, .6, .8), 0.)


def wall(K):
    t = ul.Tunnel(-20, 1940, 'concrete', d=WD, spring=72, ring=0, c='#8a948a')
    # ---- the way in from the station: signal, levers, the branch line
    ribs(t, (14, 78, 142, 278, 412, 478, 540, 608, 772, 892, 972, 1050, 1325, 1386, 1514, 1622, 1716))
    t.picture(ul.ul_enamel(('KESSLER ST', '200 YDS'), w=300, h=130, arrow='l'), 46, 116, 1.9, .82, out=.04, rough=.35, name='enamel sharp')
    t.mouth(K, 210, w=4.0, y=137, rise=1.55, dx=-20, dy=54, name='mill', flick=True, lamp='#ffb050')
    t.picture(ul.ul_enamel('MILL CUT', bg='#2c5c4c', w=300, h=74), 210, 79, 1.75, .43, out=.05, rough=.35, name='enamel sharp')
    ul.tunnelphone(t.g, 303, 146, WD)
    t.picture(toll_board(), 445, 136, 1.42, 1.56, out=.05, rough=.4, name='toll sharp')
    ul.horn(t.g, 412, 104, WD - .16)
    t.refuge(K, 509, '18', inside='bed', power=26)
    # ---- the washroom
    ul.mural(t, 690, 104, 'march', 4.5)
    # ---- lockers, helmets
    ul.helmets(t.g, 1012, 136, WD, names=('ROSA', 'PIP', 'GRANDPA', 'DOC', 'TWO-TONS'))
    t.plate(1012, 104, 'T3-02')
    # ---- what Greyline has done, and who answers
    ul.breach(K, t, 1450, 3.5, 2.55, power=190)
    geo.text('GREYLINE', X(1450), 1.036, .135, flat('#2c3a44', .6), 'BebasNeue-Regular.ttf', WD + 3.08, .002, 0, name='stripe sharp flat')
    ul.words(t, 1558, 115, 'GREYLINE OUT', 2.75, '#e8b83a', rot=.03)
    t.plate(1690, 104, 'T3-03')
    t.refuge(K, 1667, '23', inside='shrine', power=30)
    # ---- the two rooms behind the wall
    arch(t, CAMP, CW, 2.2, 1.65, '#c89a3c', '#8a7a68')
    arch(t, SID, SW, 2.2, 1.65)
    # ---- what runs along it
    t.pipe_(K, 'p1', -20, 1940, 58, valves=(110, 562, 912, 1360, 1700), leaks=(340, 1030, 1590))
    t.pipe_(K, 'p2', -20, 1940, 43, .07, .20, '#5a6a64', step=2.2)
    for a, b in ((84, 138), (282, 606), (776, 1046), (1329, 1382), (1518, 1712)):
        t.cables(a, b, 93, 3)
    for u, a, b in ((122, 60, 186), (352, 40, 180), (585, 60, 186), (930, 40, 180), (1352, 60, 188), (1640, 40, 180)):
        t.leak(K, u, a, b)
    ul.roots(t.g, t.shell, 832, 12, 13, 2.2)
    t.done(100)
    return t


def ground(K):
    ul.tunnelfloor(K, d=WD, gutter=False, water=((330, 286, 74, 11), (742, 300, 88, 12), (1068, 280, 60, 9), (1420, 300, 96, 13), (1700, 276, 66, 10)))
    ul.track(K, d=1.2, z=.02, third=False, junk=.6, front=-.22, back=2.5, wet=.4)
    g = G('kerb')
    x = X(-40)
    r = random.Random(3)
    while x < X(1960):                                                           # kerb stones, here and there a little of the old yellow
        w = r.uniform(1.5, 1.9)
        g.box(x, x + w - .02, -.42, -.22, -.1, .075 + r.uniform(-.01, .01), stone(r.choice(['#7c847c', '#747c76', '#848a7c', '#8a8660']), .8, .9))
        x += w
    # covers of the cable duct
    for u, y, w in ((146, 248, 1.5), (618, 326, 1.1), (884, 262, 1.7), (1536, 250, 1.3), (1876, 312, 1.2)):
        d = D(y)
        g.box(X(u) - w / 2, X(u) + w / 2, d - 1.0, d + 1.0, 0, .008, flat('#5a625c', .7))
        for k in range(5):
            g.box(X(u) - w / 2 + .08, X(u) + w / 2 - .08, d - .85 + k * .4, d - .72 + k * .4, .008, .012, flat('#4c544e', .7))
    g.build()
    for i, (u, y) in enumerate(((250, 312), (900, 318), (1620, 262))):
        geo.floor_card(arrow(seed=i + 1), X(u), D(y), 1.7, 2.1, fade=.45)
    geo.floor_card(rug(), X(1200), D(241), 4.3, 4.0, fade=.18)
    for i, (u, y, w) in enumerate(((60, 300, 3.2), (520, 236, 2.6), (470, 322, 3.6), (800, 262, 2.8), (1010, 330, 3.4), (1130, 312, 2.6), (1350, 246, 2.4), (1492, 318, 3.2), (1770, 320, 3.6))):
        geo.floor_card(blot(seed=i % 4 + 1), X(u), D(y), w, w * 1.5, z=.003, fade=.62, rot=i * .8)
    # small things people have dropped
    q, r = G('dropped noink'), random.Random(12)
    for _ in range(90):
        u, y = r.uniform(10, 1910), r.triangular(219, 340, 222)
        c = r.choice(['#8a8678', '#6a5a44', '#a89a78', '#4a4a44'])
        q.rbox(X(u), D(y), .0, r.uniform(.03, .11), r.uniform(.05, .2), .012, r.uniform(0, 3), flat(c, .9))
    for _ in range(40):                                                          # bottle caps and ash in front of the camp
        u, y = r.gauss(1230, 34), r.uniform(219, 246)
        q.lathe([(.022, 0), (.02, .01), (0, .01)], X(u), D(y), .004, flat(r.choice(['#c8402e', '#d8b050', '#8a9498']), .4), 7)
    q.build()


# ================================================================================================= west: levers, garden, toll
def west(K):
    ul.signal(K, 'sig_w', 66, 138, 'green', d=2.75, foot=F(2.75), mark='T3')
    g = G('west things')
    ul.leverframe(g, 110, F(2.35))
    g.build()
    note('WRONG WAY. WE CHECKED.', 214, 168, 2.7, 1.72, .30, rot=.03)
    q = G('trestle')
    for k in (-1, 1):
        for e in (-.14, .14):
            q.rod((X(214) + k * .95 + e, 2.62, 0), (X(214) + k * .95, 2.76, .94), .032, wood('#8a6a44', .6, .6, .8, along='z'), 6)
    q.box(X(214) - 1.2, X(214) + 1.2, 2.74, 2.80, .84, 1.0, wood('#a8804c', .6, .6, .7))
    q.build()
    note('USE THE CAN', 303, 172, WD - .03, 1.25, .30, rot=-.04)
    ul.garden(K, 'grow', 356, F(2.3), w=2.6, power=80)
    # the box for the toll, on a post made of rail
    g, x = G('toll box'), X(445)
    g.box(x - .04, x + .04, 2.55, 2.63, 0, .72, iron())
    g.box(x - .26, x + .26, 2.40, 2.74, .72, 1.02, paint('#a8302c', .4, .4, .6))
    g.box(x - .28, x + .28, 2.38, 2.76, 1.02, 1.05, paint('#8a2a2c', .4, .4, .6))
    g.box(x - .12, x + .12, 2.392, 2.40, .90, .925, flat('#101010'))
    for k in range(4):                                                           # what has been paid today
        ul.vessel(g, x + .46 + (k % 2) * .20, 2.5 - .1 * (k // 2), .0 + (.17 if k == 3 else 0), 'tin', ('#c84a3a', '#d8c080', '#3a6a8a', '#8aa05a')[k], 1.25)
    g.build()


# ================================================================================================= the washroom, and the place where the roof comes down
def washroom(K):
    ul.barber(K, 'pole', 580, F(2.2), wall=WD)
    ul.bath(K, 700, F(1.98))
    # hot water: off the steam pipe, once round the valve, into the tub
    g, m = G('hot water'), copper()
    x, d = X(751), 2.86
    g.tube([(x, d, Z(60, d)), (x, d, 1.02), (x - .08, d - .1, .92), (X(728), 2.52, .92), (X(728), 2.42, .80)], .045, m, 9)
    ul.wheel(g, x, d - .10, 1.5, .15, paint('#b8302a', .35, .3, .5))
    for z in (1.42, 2.5, 3.6):
        g.lathe([(.045, 0), (.075, .01), (.075, .06), (.045, .07)], x, d, z, m, 10)
    g.tube([(x, d - .05 + .055 * math.sin(a), 2.1 + .055 * math.cos(a) + a * .012) for a in (k * .5 for k in range(26))], .022, cloth('#c8b890'), 5)
    g.build()
    K.add_ambient('steam', 728, 160, rate=2.5)
    ul.laundry(K, 'towels', (628, 150), (668, 152), n=3, d=2.5, move=2, sag=.08, kinds=('towel', 'sock', 'towel'), colors=('#d8a850', '#c84a3a', '#5a8a9a'))


def collapse(K):
    """the rumble of the story (x 820) has a place: here the roof has been coming down since 1971, a spoonful at a time"""
    g, d, r = G('collapse'), WD, random.Random(5)
    t = K.tun
    # the hole in the vault: earth behind broken concrete
    n, c = 22, (X(832), 40)
    con = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = r.uniform(.82, 1.12)
        con.append((c[0] + 1.25 * k * math.cos(a), c[1] - 31 * k * math.sin(a)))
    P = lambda p, out: (lambda q: (p[0], q[0], q[1]))(t.wallat(p[1], out))
    E = [stone(q, .95, .9, .6) for q in ('#4a382c', '#3c2e26', '#58443a')]
    mid = P((c[0], c[1]), .02)
    for p, q in zip(con, con[1:] + con[:1]):
        g.poly([mid, P(p, .02), P(q, .02)], E[0])
        o1, o2 = (c[0] + (p[0] - c[0]) * 1.13, c[1] + (p[1] - c[1]) * 1.13), (c[0] + (q[0] - c[0]) * 1.13, c[1] + (q[1] - c[1]) * 1.13)
        g.poly([P(p, .03), P(o1, .05), P(o2, .05), P(q, .03)], stone('#a0a89c', .9, .8))
    for _ in range(26):
        p = (c[0] + r.uniform(-1., 1.), c[1] + r.uniform(-24, 24))
        x, y, z = P(p, .10)
        g.ball(x, y, z, r.uniform(.05, .16), r.choice(E), 7)
    ul.shoring(g, 786, 878, 84, 2.62)
    ul.rubble(g, 794, 872, d=2.72, h=.75, rebar=True)
    g.build()
    note(('LOW CEILING', 'GETTING LOWER'), 832, 116, 2.12, 1.75, .64, rot=-.03)
    q = G('sign nails')
    for k in (-1, 1):
        q.rod((X(832) + k * .7, 2.13, Z(108, 2.13)), (X(832) + k * .62, 2.5, Z(88, 2.5)), .008, iron(), 4)
    q.build()
    ul.lantern(K, 806, 136, d=2.46, hang=True, power=34)
    pool(K, 822, 246, 58, 420, WARM)
    # tape, and one end of it that has come loose
    q = G('tape noink')
    T = flat('#e0b030', .6)
    q.sheet(lambda a, s_: (X(788) + a * X(88), 2.44, 1.02 - .10 * math.sin(math.pi * a) - s_ * .075), 14, 1, T)
    q.build()
    with grab() as o:
        q = G('loose tape noink')
        q.sheet(lambda a, s_: (X(876) + s_ * .075 + .05 * math.sin(a * 5), 2.43, 1.02 - a * .62), 8, 1, T)
        q.build()
    K.sprite('loose_tape', 'sway', 877, SY(1.02, 2.43), o, amp=7, speed=1.1)

    def grains(i):
        if i < 0:
            return
        q, rr = G('grains%d noink' % i), random.Random(i)
        for k in range(12 if i < 4 else 6):
            z = 3.55 - ((k * .31 + i * .62) % 3.1)
            q.rbox(X(846) + rr.uniform(-.05, .05), 2.55, z, .036, .03, .05, 0, flat(rr.choice(['#c8a884', '#b89a78', '#d8bc98']), .9))
        q.build()
    sets = []
    for i in range(5):
        with grab() as o:
            grains(i)
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim('trickle', (838, 854, 94, 180), 5, 9, pose, extra=True, wait=[4, 11], runs=5)


def lockers(K):
    """the crew's lockers of the last night, with the Moles' junk on them, in front of them and in them"""
    g, r, f = G('lockers'), random.Random(6), 2.42
    names, x0, w = ('OTIS', 'RUTH', 'HANK', 'LEE', 'MOPS'), X(902), .44
    M = [paint(c, .45, .5, .7, metal=.2) for c in ('#4a6a60', '#4a6a60', '#54705e', '#4a6a60', '#5c6c5a')]
    for i, nm in enumerate(names):
        a = x0 + i * w
        op = i == 0
        g.box(a, a + w - .012, f + .02, WD - .02, 0, 1.92, flat('#1a2220') if op else M[i])
        if op:                                                                   # open: a cap on its hook, a photograph, a wasp nest of paper
            g.box(a - .012, a + .02, f - .36, f + .02, .06, 1.90, M[i])
            g.box(a + .03, a + w - .03, f + .012, f + .02, .06, 1.86, roomwall('#4a4438', '#a08a5a', .35, 0, 1.9))
            g.box(a + .02, a + w - .03, f - .0, f + .3, 1.42, 1.45, iron())
            g.lathe([(.12, 0), (.125, .05), (.13, .09), (0, .11)], a + .21, f + .03, 1.45, flat('#28344e', .7), 14)
            g.box(a + .10, a + .32, f - .10, f + .02, 1.45, 1.465, flat('#12161e', .3))
            g.sheet(lambda s_, t_: (a + .08 + s_ * .26, f - .01 - .02 * math.sin(s_ * 14), 1.34 - t_ * .92), 10, 3, cloth('#33466a'))        # his uniform coat
            for k in range(3):
                g.ball(a + .21, f - .035, 1.14 - k * .2, .018, ul.gold(.2), 6)
        else:
            g.box(a + .02, a + w - .035, f, f + .02, .05, 1.88, M[i])
            g.box(a + w - .10, a + w - .07, f - .02, f, .92, 1.06, steel())
        for k in range(3):
            if not op:
                g.box(a + .10, a + w - .12, f - .006, f, 1.72 - k * .05, 1.74 - k * .05, flat('#182020'))
        geo.card(ul.ul_plate(nm, w=160, h=74), a + w / 2 if not op else a + w / 2, 1.98 if op else 1.50, .40, .19, f - .02, .3, name='locker sharp')
    x1 = x0 + 5 * w
    g.box(x0 - .02, x1, f + .06, WD - .02, 1.92, 1.95, iron())
    # on top
    for k, (a, h, c) in enumerate(((.62, .32, '#8a5a34'), (1.18, .24, '#3f5a50'))):
        g.box(x0 + a, x0 + a + .52, f + .10, WD - .06, 1.95, 1.95 + h, paint(c, .6, .5, .6))
    g.lathe([(.20, 0), (.21, .02), (.21, .20), (.20, .22), (0, .22)], x0 + 1.95, f + .30, 1.95, paint('#a8433c', .4, .4, .6), 18)
    # in front: a chair on its head, a birdcage of cable, sacks, a pram wheel
    st.bags(g, 948, F(2.05), 3)
    for k in range(9):
        a = x0 + .55 + r.uniform(0, 1.0)
        n0 = len(g.v)
        g.box(a - .5, a + .5, 2.12 + k * .02, 2.2 + k * .02, .02 + k * .055, .07 + k * .055, wood(r.choice(['#8a6a44', '#6a4a34', '#a88a5a']), .6, .8, .6))
        ul._tilt(g, n0, a, .02 + k * .05, r.uniform(-.12, .12))
    g.build()
    note('CREW ONLY', 924, 188 - 26.63 * 2.85 + 10, WD - .03, 1.15, .28, rot=.02, bg='#d8d0b4', fg='#8a2a2c')


# ================================================================================================= the camp
def cat(K, u, d, z):
    """TWO-TONS is a cat"""
    x, F_, S_ = X(u), cloth('#c8864a', '#a86a38', .05), cloth('#efe0c8')

    def at(i):
        g, h = G('cat%d' % i), (0., .012, .02, .012)[i]
        g.ball(x + .03, d, z + .15, .27, F_, 16, rz=.155 + h, ry=.19)
        g.ball(x - .20, d - .14, z + .15, .125, F_, 14, rz=.11)
        for k in (-1, 1):
            g.lathe([(.045, 0), (0, .10)], x - .20 + k * .07, d - .12, z + .225, F_, 6)
            g.rod((x - .20 + k * .05 - .022, d - .262, z + .165), (x - .20 + k * .05 + .022, d - .262, z + .165), .007, flat('#3a2418'), 4)      # asleep
        g.ball(x - .20, d - .245, z + .115, .05, S_, 8, rz=.033)
        g.ball(x - .20, d - .29, z + .13, .014, flat('#c86a60'), 6)
        tip = (0., .04, .11, .04)[i]
        g.tube([(x + .25, d - .02, z + .08), (x + .31, d - .16, z + .06), (x + .16, d - .25, z + .055), (x + .01, d - .27, z + .055 + tip)], [.045, .043, .038, .032], F_, 7)
        g.build()
    poses(K, 'cat', (int(u - 13), int(u + 13), int(SY(z + .36, d) - 2), int(SY(z, d - .3) + 3)), 4, 2, at, mode='pingpong', wait=[.6, 3])


def camp(K):
    gone = K.state == 'moles_gone'
    x, d0, d1 = X(CAMP), WD + .02, WD + CD
    g = G('camp room')
    B = brick('#a4614a', '#8a4c3c', '#7a6658', grime=.7, whitewash=.30)
    xa, xb = x - CW - .5, x + CW + .5
    g.box(xa, xb, d1, d1 + .2, -.1, 5., B)
    for a, b in ((xa - .2, xa), (xb, xb + .2)):
        g.box(a, b, d0 + .1, d1, -.1, 5., B)
    g.box(xa, xb, d0 + .3, d1, 4.4, 4.5, brick('#6a4438'))
    g.box(xa, xb, WD - .12, d1, -.1, .05, wood('#7a5c3e', .55, .7, .8), front=stone('#7a7466'))           # a floor of old sleepers
    for u in (1132, 1260):                                                        # two brick piers against the back wall
        g.box(X(u) - .2, X(u) + .2, d1 - .16, d1, 0, 5., brick('#96573f', '#7c4636', '#7a6658', grime=.7))
    g.build()
    # beds
    ul.tent(K, 1108, F(3.55), w=2.1, h=1.62, depth=1.6, lit=not gone, power=34, open_=.55, flag=True) if not gone else folded(K)
    g = G('beds')
    ul.bunks(g, 1164, F(4.62), w=1.72, sleeper=None if gone else 1, bear=not gone)
    # the game of chess that never ends
    ul.chess(g, 1190, F(3.32))
    if not gone:
        ul.armchair(g, 1290, F(3.9), c='#6a4a5a', cushion='#3f6a70')
    g.build()
    kitchen_k = dict(w=2.0, wall=d1, power=0 if gone else 46)
    if not gone:
        ul.kitchen(K, 'cook', 1226, F(4.85), sign=('SOUP AT SIX', 'BRING A SPOON'), **kitchen_k)
    else:
        g = G('bare counter')
        g.box(X(1226) - 1.05, X(1226) + 1.05, 4.8, 5.45, .83, .88, wood('#8a6440'))
        for k in (-.95, .9):
            g.box(X(1226) + k, X(1226) + k + .06, 4.85, 5.4, .05, .83, wood('#6a4a34', along='z'))
        ul.shelf(g, X(1226) - .9, X(1226) + .9, 1.75, d1, (('jar', '#b8602c'), ('mug', '#c84a3a')), .24, .7)
        g.build()
    # the drum fire
    if not gone:
        ul.stove(K, 'camp stove', 1266, F(4.1), pipe=[(1270, 120), (1270, 96)], wall=d1, kettle_=False, power=80)
        fx, fd = X(1266), 4.1

        def fire(i):
            q = G('fire%d noink' % i)
            rr = random.Random(i * 7 + 1)
            for k in range(5):
                a, h = fx - .10 + k * .05, rr.uniform(.05, .17)
                q.poly([(a - .035, fd - .345, .34), (a + .035, fd - .345, .34), (a + rr.uniform(-.02, .02), fd - .345, .34 + h)], emit(rr.choice(['#ffd070', '#ffb040', '#fff0b0']), 8, 3.))
            q.build()
        poses(K, 'fire', (1258, 1275, 160, 176), 4, 7, fire)
        K.glow(1266, 172, 78, '#ff8a38', .12, flicker='flame', rim=.4)
    # GREYLINE's crate is the kettle's table
    g, u, dd = G('kettle table'), 1246, 3.42
    ul.greycase(g, X(u), dd + .32, .05, .92, .62, .56)
    g.build()
    z = .69

    def lid(i):
        q = G('kettle%d' % i)
        ul.vessel(q, X(u) - .12, dd + .25, z, 'kettle', '#d8402c', 1.35)
        if i:
            q.lathe([(.075, 0), (.06, .02), (0, .03)], X(u) - .12 + .01 * i, dd + .25, z + .25 + .02 * i, steel(), 12)
        q.build()
    if gone:
        lid(0)
    else:
        poses(K, 'kettle', (1230, 1258, 154, 178), 3, 9, lid, wait=[2, 6], runs=6, mode='pingpong')
        K.add_ambient('steam', 1240, 158, rate=2.2)
    g = G('mugs')
    ul.vessel(g, X(u) + .24, dd + .18, z, 'mug', '#e8e0d0', 1.2)
    g.build()
    # pictures on a string, on the back wall
    q, W = G('string noink'), d1 - .05
    pa, pb = (X(1140), W, Z(98, W)), (X(1236), W, Z(96, W))
    q.wire(pa, pb, .16, .008, flat('#d8c8a0'))
    q.build()
    for i in range(7):
        t = (i + .5) / 7
        if gone and i in (1, 3, 4):
            continue                                                              # some pictures one takes along
        geo.card(photo(i), pa[0] + (pb[0] - pa[0]) * t, pa[2] + (pb[2] - pa[2]) * t - .64 * t * (1 - t) - .19, .36, .36, W - .015, rot=(-.08, .05, -.03, .09, -.05, .02, .07)[i], name='photo solid sharp')
    # the red wire comes in here
    q, R_ = G('kettle wire noink'), flat('#c8362c', .5)
    q.tube([(X(1311), WD - .06, Z(92, WD)), (X(1311), WD - .06, 1.0), (X(1301), WD - .10, .16), (X(1292), WD + .10, .075), (X(1268), WD + .22, .075), (X(1254), dd + .1, .075), (X(1252), dd + .02, .45), (X(1244), dd + .12, .71)], .018, R_, 6)
    q.build()
    if gone:
        note(('ALL YOURS, OTIS.', 'MIND THE KETTLE.'), 1232, 135, 5.0, 1.9, .70, '#e0d0a4', '#28406a', rot=.02)
        note('WHITE RESIGNS', 1190, 183, 3.18, .92, .24, '#e8e0c8', '#2a2028', rot=-.05)
        ul.lantern(K, 1256, z=z, d=dd + .3, power=40)
        K.glow(1252, 164, 44, WARM, .14)
        lamp('AREA', (x + .8, 4.2, 3.4), 60, '#ffb870', 3., size_y=1., at=(x + .8, 5., .5))
        pool(K, 1240, 238, 50, 220, WARM)
        return
    ul.laundry(K, 'wash', (1079, 128), (1140, 112), n=4, d=3.35, move=3, sag=.10, kinds=('shirt', 'sock', 'sock', 'trousers'), colors=('#d86a34', '#e8dcc0', '#c84a3a', '#5a7a9a'))
    ul.cage(K, 'cage_camp', 1194, 118, d=3.7, power=95, top=84, sway=1.5, glow=.2)
    ul.bulbstring(K, 'garland', ((1072, 128), (1096, 100), (1140, 86), (1187, 81), (1234, 86), (1278, 100), (1302, 128)), step=.42, sag=.07, d=WD - .16, colors=('#ffc870', '#ff9a50', '#ffe0a0', '#ffc870', '#a8d870'), power=10)
    cat(K, 1290, 3.95, .50)
    note('TWO-TONS', 1290, SY(.30, 3.80), 3.80, .74, .20, '#e8dcb8', '#2a2028', rot=.04)
    dull(lamp('AREA', (x - .3, 4.3, 3.75), 250, '#ffbc78', 5.6, size_y=1.2, at=(x - .3, 5., .3)))
    dull(lamp('SPOT', (x, 4.4, 3.5), 1000, '#ffb468', .6, at=(x, -2.0, 0), spot=94))     # what falls out of the arch over the rails
    pool(K, 1190, 248, 84, 760, WARM)
    K.glow(1187, 150, 110, '#ffb868', .10)


def folded(K):
    """the tent has gone with them; its poles lean in the corner"""
    g = G('folded')
    for k in range(3):
        g.rod((X(1092) + k * .09, 4.2, .05), (X(1086) + k * .05, 5.5, 2.0), .022, wood('#8a6a44', along='z'), 6)
    for k in range(3):
        g.box(X(1108) - .4 + .02 * k, X(1108) + .4 - .02 * k, 4.0, 4.6, .05 + k * .08, .125 + k * .08, ul.patchwork())
    g.build()


# ================================================================================================= between the camp and the siding
def east(K):
    ul.butt(K, 1364, F(2.4))
    # what they think of the hole
    g, r = G('hole things'), random.Random(8)
    ul.rubble(g, 1404, 1428, d=2.55, h=.32, rebar=False)
    ul.rubble(g, 1474, 1500, d=2.55, h=.40, rebar=True)
    x = X(1512)                                                                   # their survey post, with its ribbon
    g.rod((x, 2.4, 0), (x, 2.4, 1.15), .028, paint('#e8e4d8', .6, .3, .4), 7)
    for k in range(2):
        g.lathe([(.034, 0), (.034, .12)], x, 2.4, .72 + k * .26, paint('#c8402e', .5, .3, .4), 8)
    g.build()
    with grab() as o:
        q = G('ribbon noink')
        q.sheet(lambda a, s_: (x + .03 + a * .34, 2.38 + .03 * math.sin(a * 7), 1.10 - s_ * .08 - a * .22), 8, 1, flat('#aab4b8', .6))
        q.build()
    K.sprite('ribbon', 'sway', 1512, SY(1.1, 2.4), o, amp=5, speed=1.3)
    note('THIS WAS A WALL.', 1450, SY(.42, 2.35), 2.35, 1.9, .42, rot=.02, px=330)
    q = G('board legs')
    for k in (-.7, .7):
        q.rod((X(1450) + k, 2.40, 0), (X(1450) + k * .96, 2.37, .56), .025, wood('#8a6a44', along='z'), 5)
    q.build()
    # the fuse board
    g, x, z, d = G('fuse board'), X(1586), 1.62, WD
    g.box(x - .74, x + .74, d - .07, d, z - .60, z + .62, wood('#5a4634', .5, .5, .8))
    g.box(x - .70, x + .70, d - .10, d - .07, z - .56, z + .58, stone('#4c5458', .4, .6))
    for i in range(6):
        for j in range(2):
            a, b = x - .54 + i * .216, z + .34 - j * .34
            g.box(a - .07, a + .07, d - .16, d - .10, b - .11, b + .11, flat('#e4e0d0', .25))
            g.box(a - .045, a + .045, d - .185, d - .16, b - .05, b + .05, flat('#2a2a2c' if (i + j) % 4 else '#a8302c', .4))
    kx = x + .54
    g.box(kx - .05, kx + .05, d - .22, d - .16, z - .36, z - .16, paint('#d8402c', .3, .2, .3))
    g.ball(kx, d - .25, z - .16, .045, paint('#d8402c', .3, .2, .3), 9)
    for k in range(5):
        a = x + .42 + k * .06
        g.tube([(a, d - .08, z + .6), (a, d - .08, 3.42)], .016, rubber(), 5)
    g.build()
    note(("DON'T,", "IT'S THE KETTLE"), 1577, SY(z - .32, d), d - .20, 1.05, .46, '#f0e4bc', '#a8302c', rot=.05, px=300)
    q, dd = G('red wire noink'), WD - .06
    pts = [(1601, SY(z - .3, d)), (1610, 150), (1610, 92)]
    for u in range(1590, 1310, -24):
        pts += [(u, 92.5), (u - 12, 94)]
    pts += [(1311, 92)]
    q.tube([(X(a), dd - (.19 if 1615 < a or 1505 < a < 1524 or 1378 < a < 1394 or 1316 < a < 1334 else .02), Z(b, dd)) for a, b in pts], .018, flat('#c8362c', .5), 6)
    q.build()
    with grab() as o:                                                             # the lamp that says it boils
        q = G('kettle lamp')
        q.ball(X(1605), WD - .14, z + .46, .05, emit('#ff5a3a', 8, 3.), 9)
        q.build()
    K.flicker('kettle_lamp', (1596, 1614, SY(z + .46, WD) - 10, SY(z + .46, WD) + 10), o, 'blink', period=3.4, duty=.6)
    # spare ties, and why some are shorter
    g = G('ties')
    for j in range(4):
        for i in range(4 - j):
            h = .02 + j * .19
            g.box(X(1530) + .1 * j, X(1530) + 2.0 - .14 * j - (.45 if (i, j) == (0, 1) else 0), 2.08 + i * .22 + j * .10, 2.28 + i * .22 + j * .10, h, h + .17, wood(r.choice(['#5a4636', '#6a5240', '#4c3c30']), .6, .9, .9))
    g.build()
    note('NOT FIREWOOD', 1562, 170, 2.2, 1.25, .30, '#c8a878', '#2a2028', rot=-.02)
    ul.signal(K, 'sig_e', 1726, 142, 'red', d=2.7, foot=F(2.7), mark='V')


# ================================================================================================= Number 9
def siding(K):
    empty = K.state == 'siding_empty'
    dx, dy, s, deep = 58, 50, .30, 7.
    ul.bore(K, SID, F(WD), hw=SW, hs=2.2, rise=1.65, d=WD + .1, dx=dx, dy=dy, s=s, n=8, kind='brick', lamp='#ffb050' if empty else None, track_=False, deep=deep, c='#8a5a48', power=150)
    ks = lambda t: 1 / (1 + t * (1 / s - 1))

    def P(a, h, t, near=0.):
        """a = metres from the middle of the siding, h = height, t = 0 (mouth) .. 1 (far end): cheated perspective, as in ul.bore"""
        k = ks(t)
        cx, fy, dd = SID + dx * (1 - k) / (1 - s), F(WD) - dy * (1 - k) / (1 - s), WD + .1 + deep * t
        return (X(cx) + a * k, dd - near, Z(fy - 26.63 * h * k, dd))
    c = -.52                                                                      # the middle of her track
    g = G('siding rails noink')
    m, n = metal('#c0c8c8', .2, 0., .1), 14
    for q in (-.71, .71):
        for i in range(n):
            a, b = i / n, (i + 1) / n
            g.poly([P(c + q - .045, .05, a, .04), P(c + q + .045, .05, a, .04), P(c + q + .045, .05, b, .04), P(c + q - .045, .05, b, .04)], m)
    for j in range(15):
        t = (j / 15) ** 1.5 * .9
        p, q = P(c - 1.15, .02, t, .06), P(c + 1.15, .045, t, .06)
        g.box(p[0], q[0], p[1], p[1] + .01, p[2], q[2] + .02, flat(shade('#5a483c', -.4 * t), .9))
    g.build()
    if empty:
        with own(K, 71):
            # her sheets, thrown off in a hurry
            g = G('sheets')
            for u, d, w, n, sd in ((1766, 2.95, 1.05, 5, 1), (1868, 3.25, 1.35, 3, 2)):       # folded, edge on edge, the way one folds for somebody
                rr = random.Random(sd)
                for k in range(n):
                    h, o, C = .115, rr.uniform(-.03, .03), cloth(('#c8bc9c', '#bcb08e', '#d0c4a6')[k % 3])
                    z = .03 + k * h
                    pr = [(d + .02, z), (d + .55, z), (d + .55, z + h - .008), (d + .02, z + h - .008), (d - .02, z + h * .75), (d - .035, z + h * .5), (d - .02, z + h * .2)]
                    g.prism(pr, X(u) - w / 2 + o, X(u) + w / 2 + o, C)
                    g.box(X(u) - w / 2 + o + .01, X(u) + w / 2 + o - .01, d - .037, d - .02, z + h * .46, z + h * .54, flat('#8a7e64', .95))
            g.tube([(X(1745) + .05 * k * math.cos(k * .9), 2.45 + .1 * math.sin(k * .9), .05) for k in range(14)], .022, cloth('#a08050'), 5)
            g.build()
            sleeping_sign(K, 'SHE WOKE UP.')
            lamp('AREA', (X(SID), WD + .9, 3.6), 120, '#ffc080', 3.4, size_y=.6, at=(X(SID), 4.4, 0))
            lamp('SPOT', (X(SID), 4.4, 3.4), 420, '#ffb870', .5, at=(X(SID - 6), -1.6, 0), spot=92)
            K.glow(SID, 150, 60, '#ffc080', .10)
        return
    x, f = X(SID) + c, WD - .02                                                   # the plane of her nose
    MA, CR = paint('#7c2832', .38, .3, .7, under='#a08a70'), paint('#d8caa4', .45, .3, .75, under='#8a6a50')
    DK, GD, BR = paint('#3c1620', .5, .4, .7), ul.gold(.30), brass()
    bk = paint('#4c4a52', .6, .6, .8, under='#a8643c')
    hw, zf, sl, hd, ro = 1.30, .72, 1.62, 2.52, 3.10
    side = 1.30
    roof = lambda q: hd + .16 + (ro - hd - .16) * math.sqrt(max(0., 1 - q * q))
    g = G('nine')
    # ---- the sides of the three cars, drawn together by the distance
    win = glass('#5a6a72', .22, .05, .6, '#8a8478')
    for i, (t0, t1) in enumerate(((0., .17), (.20, .42), (.46, .74))):
        cov = i > 0
        bands = ((zf, sl, MA), (sl, hd, CR), (hd, hd + .18, MA))
        a = c + side
        if cov:
            C = cloth('#c4b898', '#a89c86', 1.2, .95)
            for h0, h1 in ((zf + .55, 1.7), (1.7, 2.7)):
                g.poly([P(a + .04, h0 + (.06 if h0 < 1.5 else 0), t0, .02), P(a + .04, h0 - (.05 if h0 < 1.5 else 0), t1, .02), P(a + .03, h1, t1, .02), P(a + .03, h1, t0, .02)], C)
            # its end wall under the sheet
            pts = [P(c - side, .95, t0, .03), P(c + side, 1.05, t0, .03)] + [P(c + side * q, roof(q) + .04, t0, .03) for q in (1, .92, .75, .5, .25, 0, -.25, -.5, -.75, -.92, -1)]
            g.poly(pts, C)
            g.poly([P(a + .02, zf - .1, t0), P(a + .02, zf - .1, t1), P(a + .02, zf + .7, t1), P(a + .02, zf + .7, t0)], MA)
            for q in (.33, .66):
                t = t0 + (t1 - t0) * q
                g.tube([P(a + .06, zf + .5, t, .03), P(a + .06, 2.7, t, .03)], .012, flat('#8a6c3c'), 5)
        else:
            for h0, h1, mt in bands:
                g.poly([P(a, h0, t0), P(a, h0, t1), P(a, h1, t1), P(a, h1, t0)], mt)
            for q in range(3):
                ta, tb = t0 + (t1 - t0) * (.10 + q * .31), t0 + (t1 - t0) * (.33 + q * .31)
                g.poly([P(a + .01, sl + .08, ta, .01), P(a + .01, sl + .08, tb, .01), P(a + .01, hd - .08, tb, .01), P(a + .01, hd - .08, ta, .01)], flat('#28343a', .15, .8))
            g.poly([P(a + .01, sl - .02, t0, .01), P(a + .01, sl - .02, t1, .01), P(a + .01, sl + .03, t1, .01), P(a + .01, sl + .03, t0, .01)], GD)
        g.poly([P(a - .1, .10, t0), P(a - .1, .10, t1), P(a - .1, zf, t1), P(a - .1, zf, t0)], flat('#181a1e', .9))
        g.poly([P(c - side, hd + .16, t0 + .001)] + [P(c + side * q, roof(q), t0 + .001) for q in (-.92, -.7, -.35, 0, .35, .7, .92)] + [P(c + side, hd + .16, t0 + .001)], bk) if cov else None
    # ---- the nose
    dw = .34
    g.holes(x - hw, x + hw, sl, hd, [(x - hw + .14, x - dw - .12, sl + .10, hd - .10), (x + dw + .12, x + hw - .14, sl + .10, hd - .10), (x - dw + .10, x + dw - .10, sl + .04, hd - .12)], f, f + .10, CR)
    g.box(x - hw, x + hw, f, f + .10, zf, sl, MA)
    top = [(x + hw * q, roof(q)) for q in (1, .97, .88, .72, .5, .25, 0, -.25, -.5, -.72, -.88, -.97, -1)]
    g.slab([(x - hw, hd), (x + hw, hd)] + top, f, f + .10, MA)
    rim = [(x + hw * q * 1.03, f - .06, roof(q) + .02) for q in (-1, -.97, -.88, -.72, -.5, -.25, 0, .25, .5, .72, .88, .97, 1)]
    g.tube(rim, .035, bk, 7)
    inner = roomwall('#3c3634', '#8a6a48', .25, zf, hd)
    g.quad(x - hw + .02, x + hw - .02, zf, hd + .1, f + .75, inner)
    for a, b in ((x - hw + .14, x - dw - .12), (x + dw + .12, x + hw - .14), (x - dw + .10, x + dw - .10)):
        g.quad(a, b, sl + .04, hd - .08, f + .05, win)
        for p, q, h0, h1 in ((a - .03, a, sl + .06, hd - .06), (b, b + .03, sl + .06, hd - .06), (a - .03, b + .03, sl + .05, sl + .085), (a - .03, b + .03, hd - .10, hd - .07)):
            g.box(p, q, f - .02, f + .02, h0, h1, wood('#6a3a28', .35, .6, .6))
    g.box(x - dw - .02, x - dw + .015, f - .03, f, zf, hd, DK)                      # the door in her middle
    g.box(x + dw - .015, x + dw + .02, f - .03, f, zf, hd, DK)
    for h, w in ((sl - .03, .05), (hd - .01, .04), (zf + .06, .03)):
        for a, b in ((x - hw, x - dw - .02), (x + dw + .02, x + hw)):
            g.box(a, b, f - .024, f, h, h + w, GD)
    for sd in (-1, 1):                                                             # grab rails, tail lamps, wipers
        g.tube([(x + sd * (dw + .07), f - .02, zf + .25), (x + sd * (dw + .07), f - .10, zf + .30), (x + sd * (dw + .07), f - .10, sl + .5), (x + sd * (dw + .07), f - .02, sl + .55)], .018, BR, 7)
        g.lathe([(.085, 0), (.095, -.03), (.07, -.05), (0, -.055)], x + sd * 1.10, f, zf + .24, flat('#6a1c1c', .2), 14, 'y')
        g.lathe([(.11, .0), (.11, -.02), (.085, -.02)], x + sd * 1.10, f, zf + .24, BR, 14, 'y')
        g.rod((x + sd * .80, f - .03, hd - .10), (x + sd * .66, f - .03, sl + .28), .010, iron(), 5)
    # number, blind
    g.lathe([(.26, -.004), (.245, -.014), (0, -.014)], x - .80, f, 1.24, GD, 28, 'y')
    g.lathe([(.215, -.0155), (0, -.016)], x - .80, f, 1.24, MA, 28, 'y')
    geo.text('9', x - .80, 1.24, .30, GD, 'AbrilFatface-Regular.ttf', f - .02, .003, 0, name='nine sharp flat')
    geo.text('LINE 4', x + .80, 1.24, .17, GD, 'Limelight-Regular.ttf', f - .012, .003, 0, name='line sharp flat')
    g.box(x - .50, x + .50, f - .035, f, hd + .045, hd + .255, wood('#5a3024', .35, .5, .5))
    geo.card(ul.ul_roll('KESSLER ST'), x, hd + .15, .90, .17, f - .042, glow=.22, name='roll sharp flat')
    # the cab lamp, cracked
    lz = zf + .66
    g.lathe([(.20, 0), (.215, -.10), (.20, -.14), (.17, -.14)], x, f - .02, lz, BR, 26, 'y')
    g.lathe([(.17, -.12), (.12, -.15), (0, -.165)], x, f - .02, lz, flat('#b8b49c', .12, .8), 24, 'y')
    geo.card(crack(), x, lz, .30, .30, f - .19, .3, name='crack sharp flat')
    # under the floor
    g.box(x - 1.22, x + 1.22, f - .02, f + .1, zf - .22, zf, bk)
    g.box(x - 1.1, x + 1.1, f + .16, f + .2, .1, zf - .2, flat('#14161a', .9))
    g.box(x - .13, x + .13, f - .30, f, zf - .28, zf - .10, iron())
    g.lathe([(.12, -.12), (.14, -.10), (.14, .10), (.12, .12)], x, f - .30, zf - .19, iron(), 12, 'x')
    for sd in (-1, 1):
        g.lathe([(.33, .0), (.33, -.08), (.27, -.09), (.25, -.06), (.09, -.06), (.08, -.12), (0, -.12)], x + sd * .71, f + .12, .36, metal('#6a5850', .5, .6, .7), 24, 'x')
        g.box(x + sd * .71 - .07, x + sd * .71 + .07, f - .0, f + .12, .05, .66, metal('#6a5850', .5, .6, .7))
        g.tube([(x + sd * .34, f - .04, zf - .12), (x + sd * .36, f - .10, zf - .42), (x + sd * .24, f - .12, zf - .50)], .028, rubber(), 6)
    g.box(x - .55, x + .55, f - .24, f - .04, zf - .36, zf - .33, wood('#7a5a3c', .7, .8, .8))
    # ---- her sheet: pulled back by somebody who wanted to see her face
    S_ = cloth('#d0c4a4', '#b4a88e', 1.1, .95)

    def fold(a, b):                                                                # a across (left to right), b from the roof down
        q = -1.04 + 2.10 * a
        drop = .10 + .16 * abs(math.sin(a * 9)) + 1.30 * max(0., (a - .60) / .40) ** 1.5 + .28 * max(0., .16 - a) / .16
        h = roof(max(-1, min(1, q))) + .05 - drop * b * (1 + .1 * math.sin(a * 21))
        return (x + hw * q + .03 * math.sin(b * 6 + a * 8) * b, f - .07 - .10 * b - .055 * math.sin(a * 26 + b * 2) * b, h)
    g.sheet(fold, 60, 12, S_)
    g.tube([fold(a / 40, 0) for a in range(41)], .045, S_, 7)
    g.build()
    # dust, thick enough to write in (nobody has dared)
    geo.card(ul.ul_dust((), amount=.22), x, 1.16, 2.5, .95, f - .03, name='dust noink flat')
    # what Greyline has tied to her, and what the Moles have put up
    geo.card(ul.ul_note(('LOT 9', 'CUT FRIDAY'), '#e8e4dc', '#28344e', w=240, h=150, font='BebasNeue-Regular.ttf'), x + .01, .86, .60, .375, f - .16, rot=-.05, name='lot solid sharp')
    sleeping_sign(K, "SHH. SHE'S ASLEEP.")
    ul.lantern(K, 1760, F(2.9), d=2.9, power=46)
    K.glow(1758, 184, 30, WARM, .15)
    dull(lamp('SPOT', (x - .2, WD - 3.4, 3.2), 330, '#ffd8a8', .25, at=(x + .05, WD, 1.75), spot=47, ))
    lamp('AREA', (X(SID) + 1.6, WD + 1.0, 3.7), 70, '#ffb870', 1.4, size_y=.8, at=(X(SID) + 1.7, 7., 1.6))
    dull(lamp('AREA', (X(SID) + 2.4, 5.2, 3.1), 260, '#ffc48a', 1.2, size_y=1.6, at=(X(SID) + 1.2, 7.4, 2.2)))
    K.glow(1812, 150, 64, '#ffd0a0', .12)
    # moths round the lamp
    K.add_ambient('dust_motes', 1820, 140, w=150, h=80, rate=1.4)


def sleeping_sign(K, words_):
    d = WD - .28
    note(words_ if ' ' not in words_ or len(words_) < 13 else [a + '.' for a in words_[:-1].split('. ')], 1893, 140, d, 1.16, .52 if len(words_) > 13 else .34, '#e0d0a4', '#2a2028', rot=-.04, px=280)


# ================================================================================================= overhead
def overhead(K):
    sh, g = K.tun.shell, G('overhead')
    TIN = metal('#7e8a88', .5, .35, .6, .5)
    for a, b, y in ((96, 566, 12), (906, 1398, 8), (1530, 1960, 14)):                     # air ducts, patched where they leaked
        sh.pipe(g, y, .42, .30, TIN, X(a), X(b))
        q, z = sh.at(y, .42)
        n = int((X(b) - X(a)) / 1.5)
        for k in range(n + 1):
            e = X(a) + (X(b) - X(a)) * k / n
            g.lathe([(.30, -.03), (.335, -.03), (.335, .03), (.30, .03)], e, q, z, TIN, 20, 'x')
            if k % 3 == 1:                                                                # a grille
                g.box(e + .35, e + .95, q - .312, q - .28, z - .13, z + .13, flat('#141c1c', .8))
                for j in range(4):
                    g.box(e + .35, e + .95, q - .325, q - .31, z - .11 + j * .065, z - .085 + j * .065, TIN)
            if k % 3 == 2:                                                                # straps up to the vault
                g.box(e + .5, e + .56, q - .02, q + .5, z + .28, z + .34, iron())
        g.lathe([(.29, 0), (.22, .10 if a < 600 else -.10), (0, .10 if a < 600 else -.10)], X(b if a < 600 else a), q, z, flat('#1a2222', .9), 18, 'x')
        w = X(a) + (X(b) - X(a)) * .62
        g.lathe([(.345, -.16), (.35, 0), (.345, .16)], w, q, z, cloth('#a8a088'), 20, 'x')
    for a, b, y in ((-20, 604, -14), (900, 1960, -12)):                                    # cables under the crown
        for k in range(4):
            sh.pipe(g, y + k * 4.4, .12, (.03, .045, .025, .035)[k], (rubber(), flat('#4a2c26', .6), flat('#3c423e', .6), rubber())[k], X(a), X(b))
    g.build()
    for u, k in ((690, 5.4),):                                                # what this place is called
        y0, y1, w = 34, -10, k / 2
        ps = [(X(u) - w, y0), (X(u) + w, y0), (X(u) + w, y1), (X(u) - w, y1)]
        ul.panel(big3(), [(a, *sh.at(y, .02)) for a, y in ps], .8, name='name sharp flat noink')
    ul.roots(g := G('roots'), sh, 1480, -6, 12, 2.0, 1.6)
    g.build()
    # buckets under the drips: the vault has a hole for each of them
    for i, (u, y, c, live) in enumerate(((262, 88, '#c84a3a', 1), (1036, 92, '#4a7a9a', 0), (1430, 96, '#d8b050', 1), (1640, 90, '#5a8a5a', 1))):
        d = 2.2
        with grab() as o:
            q, z = G('bucket%d' % i), Z(y, d)
            q.tube([(X(u), d, Z(6, d)), (X(u), d, z + .34)], .010, flat('#b8a880'), 4)
            q.tube([(X(u) + .15 * math.cos(a), d, z + .20 + .15 * math.sin(a)) for a in (k * math.pi / 10 for k in range(11))], .008, iron(), 5)
            q.lathe([(0, 0), (.115, 0), (.155, .22), (.165, .225), (.15, .22), (0, .19)], X(u), d, z, paint(c, .45, .5, .6), 16)
            q.build()
        if live:
            K.sprite('bucket%d' % i, 'sway', u, SY(Z(6, d), d), o, amp=1.1, speed=.7 + .1 * i)
        K.add_ambient('drip', u, y - 34, rate=.5)
    # the tin-can telephone: from the dead one to the camp
    q = G('string noink')
    d, pts = WD - .30, [(287, 158), (290, 100), (412, 88), (478, 90), (540, 88), (608, 90), (772, 78), (892, 90), (972, 88), (1050, 92), (1086, 122)]
    for a, b in zip(pts, pts[1:]):
        q.wire((X(a[0]), d, Z(a[1], d)), (X(b[0]), d, Z(b[1], d)), .012 * abs(b[0] - a[0]) / 28 + .01, .009, flat('#d8c8a0'), 10)
    q.build()
    with grab() as o:
        q = G('can')
        z = Z(164, d)
        q.lathe([(0, .19), (.075, .19), (.08, .185), (.08, 0), (.07, 0), (.07, .17), (0, .17)], X(287), d, z, metal('#c0c8c8', .25, .1, .3), 16)
        q.lathe([(.082, .04), (.082, .15)], X(287), d, z, flat('#c84a3a', .5), 16)
        q.build()
    K.sprite('can', 'sway', 287, SY(z + .19, d), o, amp=6, speed=1.0)


# ================================================================================================= lamps
def lamps(K):
    for n, u, state, pw in (('na1', 110, 'on', 620), ('na2', 314, 'flicker', 380), ('na3', 478, 'on', 560), ('na4', 757, 'dead', 0), ('na5', 990, 'on', 540), ('na7', 1376, 'dead', 0), ('na8', 1712, 'flicker', 420)):
        ul.bulkhead(K, n, u, 82 if u in (757, 1712, 1376) else 112 if u != 990 else 108, WD, SOD, 150, state, pool_=pw)
    ul.cage(K, 'cage_wash', 650, 92, d=2.0, power=70, top=30, sway=1.4)
    pool(K, 640, 252, 84, 520, WARM)
    pool(K, 356, 246, 56, 300, '#ff9ad0')
    pool(K, 1806, 248, 80, 560, WARM)
    pool(K, 1667, 244, 40, 260, WARM)
    pool(K, 1580, 240, 56, 420, SOD)
    ul.cage(K, 'cage_fuse', 1548, 96, d=2.5, power=80, top=30, sway=1.2)


def eyes(K):
    """three pairs of eyes in the branch line; the smallest is the last to blink"""
    ps = ((198, 176.5, .030, .11), (208, 177.5, .025, .085), (217, 178.5, .020, .066))

    def at(i):
        if i < 0:
            return
        g = G('eyes%d noink' % i)
        for k, (u, y, r, w) in enumerate(ps):
            if (i == 1 and k == 0) or (i == 2 and k == 1) or (i == 3 and k == 2):
                continue
            for sd in (-1, 1):
                g.ball(X(u) + sd * w / 2, 3.35, Z(y, 3.35), r, emit('#ffd870', 6, 2.4), 7)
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
    K.anim('eyes', (190, 223, 172, 188), 4, 5, pose, extra=True, wait=[2, 6])


# ================================================================================================= in front of the fight
def front(K):
    with grab() as o:
        g, r = G('fg ties'), random.Random(2)
        for j in range(3):
            for i in range(4 - j):
                a = X(330) - 1.0 + i * .33 + j * .17
                g.box(a, a + .29, D(396), D(396) + 1.6, j * .22, j * .22 + .2, wood('#6a5240', .6, .9, .9, along='y'))
        g.lathe([(.18, 0), (.165, .03), (.15, .10), (.09, .17), (0, .19)], X(330) - .35, D(394), .66, paint('#e8b83a', .35, .3, .4), 16)
        g.build()
    K.front('ties', [(330, 388)], o, parallax=1.22, dark=.45)
    with grab() as o:
        g, x, d = G('fg reel'), X(930), D(394)
        W, z0 = wood('#b48a58', .6, .8, .7, along='z'), .74
        for k in range(9):                                                       # its near face: nine boards, sawn round
            a, b = -.86 + k * .191, -.86 + (k + 1) * .191 - .012
            ha, hb = (math.sqrt(max(.01, .86 ** 2 - q * q)) for q in (a, b))
            g.slab([(x + a, z0 - ha), (x + b, z0 - hb), (x + b, z0 + hb), (x + a, z0 + ha)], d - .06, d, W)
        g.ring(x, d - .08, z0, .80, .87, d - .09, d - .06, iron(), 30)
        g.lathe([(.16, -.02), (.15, -.06), (.07, -.06), (.06, -.02)], x, d - .06, z0, iron(), 18, 'y')
        for k in range(6):
            t = k * math.pi / 3 + .3
            g.ball(x + .44 * math.cos(t), d - .07, z0 + .44 * math.sin(t), .035, steel(), 8)
        for k in range(6):
            g.ring(x, d + .1 + k * .1, z0, .5, .64 - .02 * (k % 2), d + .02 + k * .1, d + .10 + k * .1, rubber(), 24)
        g.tube([(x + .55, d + .2, z0 + .3), (x + .95, d + .1, z0 - .1), (x + 1.25, d, .06), (x + 1.8, d - .1, .04)], .045, rubber(), 8)
        g.build()
    K.front('reel', [(930, 388)], o, parallax=1.22, dark=.45)
    with grab() as o:
        g = G('fg cases')
        ul.greycase(g, X(1565), D(393), 0, 1.35, .80, .9)
        ul.vessel(g, X(1565) - .2, D(393), .80, 'mug', '#c84a3a', 1.4)
        ul.vessel(g, X(1565) + .25, D(393), .80, 'can', '#4a7a9a', 1.2)
        g.build()
    K.front('case', [(1565, 388)], o, parallax=1.25, dark=.45)
    for i, u in enumerate((560, 1390)):
        with grab() as o:
            g, d, r = G('fg cables%d' % i), -2.2, random.Random(i + 5)
            for k in range(5):
                a = X(u) - 5.0 + r.uniform(-.5, .5)
                b = a + r.uniform(8., 10.)
                g.wire((a, d - .05 * k, Z(-44, d)), (b, d - .05 * k, Z(-40, d)), r.uniform(1.1, 2.0), r.uniform(.022, .06), rubber(), 22)
            g.build()
        K.front('cables%d' % i, [(u, 10)], o, parallax=1.1, dark=.4)


def build(K):
    ul.dark(K)
    K.tun = None
    parts = ((101, lambda: setattr(K, 'tun', wall(K))), (102, lambda: ground(K)), (103, lambda: west(K)), (104, lambda: washroom(K)), (105, lambda: collapse(K)),
             (106, lambda: lockers(K)), (107, lambda: camp(K)), (108, lambda: east(K)), (109, lambda: siding(K)), (110, lambda: lamps(K)), (113, lambda: overhead(K)), (111, lambda: eyes(K)), (112, lambda: front(K)))
    for seed, f in parts:
        with own(K, seed):
            f()
    K.add_ambient('drip', 480, 40, rate=.4)
    K.add_ambient('drip', 1420, 40, rate=.4)
    K.add_ambient('dust_motes', 360, 110, w=560, h=150, rate=1.4)
    K.add_ambient('dust_motes', 1187, 120, w=260, h=110, rate=1.6)
