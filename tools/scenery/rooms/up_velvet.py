"""Velvet Street: one street, cut in two by a line of brass.

The picture: left four brick houses that grew for a hundred years, every window another colour; right one white house, again and again, forty windows with
the same curtain and the same lamp. The cut at x 780 goes through everything: the paving, the road, a garden wall, even the apple tree, which is half a tree.
And in the middle of all that white stands No. 12, brick, with a plum door, geraniums and one warm lamp. Behind the roofs the hill, two small lit cars, the tower.
The light: the blue hour after rain. Left warm and mixed, from windows, lanterns and the pink of the Neon Mile through the gate; right cold slots in the
ground wash the pilasters from below, nobody can find the lamps. The one warm pool on the white side lies in front of Odette's door.

Small stories
* The brass gate from inside: thank you for leaving.
* No. 2, HEMS WHILE YOU WAIT: the tailor's dummy in the bay window. Upstairs somebody has the television on.
* No. 4 and No. 6 talk to each other by two soup tins and a string.
* No. 6: the radio on the sill. TESS AT TEN. BRING A CHAIR. Four people did, and no two chairs match.
* No. 8: Greyline's poster WE BUY HOMES, and the answer, in red paint. Pigeons on the roof, a cat on the step that is waiting for somebody.
* The line runs up the garden wall: brick and moss left of it, white stone right. The tree has been cut along it like a cake. One apple fell on the wrong side.
* A hopscotch grid across the line. On the white side somebody scrubs it off every morning (bucket, brush), and every afternoon it is back.
* No. 10: SOLD. next door: SOLD TWICE. In its windows the balls that flew over the line, each with a label.
* The white houses speak in small steel letters: no ball games, no music, no washing, no cats, no chalk, no prams, no bicycles, thank you.
  When the families are home (velvet3) every "no" has been unscrewed, and under each word stands what it says.
* On each white step the same three newspapers nobody has taken in; behind one window the lamp stands on the floor. One of six equal trees had to step aside
  for the mailbox.
* No. 12: MIND THE STEP. I DO. How tall Jett was, in pencil, on the door post. A watering can that is empty. She has knitted a cosy for the chimney pot.
States: velvet1 = Odette's four lamps (goose, fringe, reading lamp, ship in a bottle) and a few windows out of step; velvet3 = people live here (Mr. Osei's
piano and metronome in No. 10, next to Odette's wall); velvet4 = the brass is gone (from the morning after velvet3: it lies there as a heap), the grid runs through to HOME, and somebody
has swapped paving stones across the line until nobody can say where it ran; velvet4_road = the same for road and near pavement."""
import contextlib
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from district import uptown
from kit import arch, art2d
from kit import marble as ms
from kit import street as st
from kit.arch import *
from scn import geo
from scn.all import *

PREVIEW = ['nico', 'desk_brawler', 'odette', 'townb', 'desk_brawler']
LOOK = dict(uptown.LOOK, exposure=1.14, sat=1.14, contrast=1.10, bloom=.54)
META = dict(uptown.META)
LIGHTMAP = dict(uptown.LIGHTMAP, level=.86, floor=.58)
MOODS = {}                                                             # it is always the blue hour here
CUT = 780.
HILL = (150, -52)                                                      # the hill stands higher and further right, so that its track rises out of the station

STATES = dict(velvet1=dict(region=(788, 1564, 60, 226), requires='quest:velvet1=done'),
              velvet3=dict(region=(784, 1564, 60, 226), requires='quest:velvet3=done', over='velvet1'),
              velvet4=dict(region=(612, 1574, 140, 264), requires='quest:velvet4=done | a4_brass_up', over='velvet3'),
              velvet4_road=dict(region=(704, 868, 244, 388), requires='quest:velvet4=done | a4_brass_up', over='velvet4'),
              stand_a=dict(region=(948, 992, 172, 228), requires='act4_done & !ah_letter_8'),      # a flower stand with one short leg. No `over`: velvet4 keeps its own moving parts
              stand_b=dict(region=(948, 992, 172, 228), requires='act4_done & ah_letter_8'))       # and what she put under it


def _layers():
    out = []
    for q in uptown.pick('blue', 'sky', 'tower', 'hill'):
        if q['name'] == 'hill':                                        # three copies side by side: a layer that repeats cannot start at an x of its own
            for i in range(3):
                out.append(dict(q, name=('hill', 'hill_b', 'hill_c')[i], repeat=False, x=HILL[0] + (0, -1024, 1024)[i], y=q['y'] + HILL[1], to=q['to'] + HILL[1]))
        elif q['name'] == 'tower':                                     # once, where the hill is low
            out.append(dict(q, repeat=False, x=-290))
        else:
            out.append(q)
    return out


LAYERS = _layers()


def level(K):
    return {'velvet1': 1, 'velvet3': 3, 'velvet4': 4, 'velvet4_road': 4, 'stand_a': 4, 'stand_b': 4}.get(K.state, 0)


def light(K):
    uptown.light(K, 1., .92)
    o = geo.light('AREA', (X(-40), -2.2, 2.6), 190, '#ff5fb0', 2.2)     # the Neon Mile looks in at the gate
    geo.aim(o, (X(110), -1.5, 0.))
    for u in (330, 660):                                               # what forty warm windows and two lanterns do to a wet pavement
        geo.light('AREA', (X(u), -2.4, 3.6), 90, '#ffb878', 4., (0, 0, 0), 1.4)
    for u in (875, 1310):                                              # a cold light from high up on the white side
        q = geo.light('AREA', (X(u + 120), -7., 8.), 380, '#c8daff', 5.)
        geo.aim(q, (X(u), 0., 2.2))


@contextlib.contextmanager
def dice(K, seed):
    """a part with its own dice, so that a story state changes nothing next door"""
    old, K.rng = K.rng, random.Random(seed)
    try:
        yield K.rng
    finally:
        K.rng = old


@contextlib.contextmanager
def swap(mod, **new):
    """lends a kit another part for the time of one call"""
    old = {k: getattr(mod, k) for k in new}
    for k, v in new.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(mod, k, v)


def nothing(*a, **k):
    return None


def words(t, x, z, h, c, y=-.02, font=ms.CAPS, width=None, ext=.004, **k):
    return geo.text(t, x, z, h, flat(c, .5) if isinstance(c, str) else c, font, y=y, ext=ext, bev=0, name='t sharp', width=width, **k)


def poses(K, name, region, obs, fps, **more):
    def fn(i):
        for j, fr in enumerate(obs):
            for o in fr:
                o.hide_render = j != i
    K.anim(name, region, len(obs), fps, fn, **more)


# ================================================================================================= pictures
@art2d.cached
def neon_png(w=260, h=430):
    """the Neon Mile through a gate, out of focus"""
    r, im = random.Random(5), Image.new('RGB', (w, h), '#2a1440')
    d = ImageDraw.Draw(im)
    for i in range(h):
        d.line((0, i, w, i), fill=tuple(int(a + (b - a) * i / h) for a, b in zip((34, 18, 66), (120, 40, 100))))
    for _ in range(46):
        x, y, q = r.uniform(0, w), r.uniform(0, h * .72), r.uniform(8, 26)
        d.ellipse((x - q, y - q, x + q, y + q), fill=r.choice(('#ff4aa8', '#ffb050', '#4ad8f0', '#c84af0', '#ff7a6a', '#ffe08a')))
    im = im.filter(ImageFilter.GaussianBlur(9))
    d = ImageDraw.Draw(im)
    for i in range(9):
        d.ellipse((14 + i * 28, 96, 24 + i * 28, 106), fill='#ffe6a0')
    d.rectangle((168, 130, 206, 270), fill='#ff5ab4')
    d.rectangle((40, 190, 110, 214), fill='#5ae4f4')
    d.rectangle((0, 330, w, h), fill='#4a2a5c')
    for x, c in ((60, '#ff7ac0'), (140, '#ffc070'), (200, '#6ad8f0')):
        d.rectangle((x - 12, 336, x + 12, h), fill=c)
    im = im.filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(im)
    for x, q in ((92, 1.), (112, .94)):                                 # two who are coming home late
        d.ellipse((x - 9, 262 - 20 * q, x + 9, 280 - 20 * q), fill='#1a1030')
        d.rounded_rectangle((x - 12, 280 - 20 * q, x + 12, 370), 9, fill='#1a1030')
    return im.filter(ImageFilter.GaussianBlur(2)).convert('RGBA')


@art2d.cached
def buy_png():
    im = Image.open(art2d.bill((('greyline', 'Barlow-SemiBold.ttf', 34, 14, '#3a4a78'), ('WE BUY', 'BebasNeue-Regular.ttf', 64, 62, '#26346a'), ('HOMES', 'BebasNeue-Regular.ttf', 74, 124, '#26346a'),
                     ('kindly move', 'Barlow-SemiBold.ttf', 26, 218, '#5a6a94')), '#e8ecf4', 200, 270, '#3a4a78')).convert('RGBA')
    d = ImageDraw.Draw(im)
    f = art2d.font('PermanentMarker-Regular.ttf', 132)
    d.text((100, 150), 'NO.', font=f, fill='#d42a2a', anchor='mm')
    for x, y in ((40, 236), (126, 252), (170, 226)):
        d.line((x, 196, x + 1, y), fill='#d42a2a', width=5)
    return im


@art2d.cached
def slate_png(rows, w=420, h=130, bg='#26342e', fg='#f4efe0'):
    im = Image.new('RGBA', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline='#8a5a34', width=9)
    n = len(rows)
    for i, t in enumerate(rows):
        d.text((w / 2, h * (i + .5) / n + (4 if i == 0 else -4)), t, font=art2d.fit(d, t, 'PermanentMarker-Regular.ttf', w * .88, int(h / n * .86)), fill=fg, anchor='mm')
    return im


# ================================================================================================= the ground
def ground(K, L):
    ms.street(K, cut=CUT)
    with dice(K, 21):
        st.litter(K, 0, CUT - 8, 90, ('wall', 'gutter', 'gutter', 'low'))
        st.leaves_(K, 742, 236, 16, 34, c=('#6a9a4a', '#a8a040', '#c87a3a'))
        for u in (62, 236, 384, 572, 764):
            st.weeds(K, u, 8, 7)
        for u, y, w, h in ((150, 300, 90, 18), (470, 276, 74, 14), (650, 322, 100, 20)):
            st.patch(K, u, y, w, h, c='#3a3a4c')
        st.manhole(K, 330, 312, steam=True)
        for u in (128, 448, 1000, 1400):
            st.drain(K, u)
        for u, y, w, h in ((96, 334, 54, 10), (400, 330, 46, 8), (560, 292, 52, 9), (712, 272, 40, 7), (1030, 326, 60, 10), (1330, 296, 70, 9), (1600, 324, 60, 10)):
            st.puddle(K, u, y, w, h)
        st.words(K, 'SLOW', 236, 278, 74, 15, '#8c8798')
        st.chalk(K, 'sun', 330, 234, 17, 10, '#ffd68a')
        st.chalk(K, 'cat', 486, 235, 18, 11, '#f0b8c8')
        st.chalk(K, 'heart', 596, 235, 13, 9, '#ff9ab8')
        st.words(K, 'WHY?', 296, 279, 30, 9, '#c0bccc', font_='PermanentMarker-Regular.ttf')
        st.words(K, 'quiet please', 1216, 279, 92, 11, '#7c88ac', font_=ms.FIRM)
    line = flat('#22263c', .9)
    if L < 4:                                                           # (once the brass is gone see darned)
        g = G('roadcut noink flat')                                     # the new asphalt starts here, to the millimetre
        g.quadz(X(CUT - .5), X(CUT + .5), D(343, st.ROAD), D(251, st.ROAD), st.ROAD + .004, line)
        g.build()
    if L >= 4:                                                          # only a pale scar is left of it
        with swap(ms, flat=lambda *a, **k: flat('#727a96', .9)):
            ms.brass_line(K, CUT, 1560, around=(975, 1045), gone=True, words=())
    else:
        ms.brass_line(K, CUT, 1560, around=(975, 1045), words=())
        st.words(K, 'PROPERTY LINE', 911, 228, 70, 7.5, '#ffd070', z=.004)
    if L >= 4:
        hop(K, 690, 232, 0, 1e9, st.line_paint('#f4f0ff', .16), '#f4f0ff', home=True)
    else:
        hop(K, 690, 232, 0, CUT - 3, st.line_paint('#e8e4f0', .26), '#e8e4f0')
        hop(K, 690, 232, CUT + 2, 1e9, st.line_paint('#c0c8de', .50), '#b8c0d8', home=True)


def darned(K):
    """the street has been mended by people who know how: whole stones out of the middle of the cut and new ones in, from joint to joint of the old
    paving, every one a little nearer in colour to the side it lies on; one kerbstone each. The two tars have run into each other, and it has rained on both"""
    g, mortar = G('mended noink flat'), flat('#50536c', .9)
    tone = lambda a, b, t: ms.wetstone(hexmix(a, b, t), 400., 400., .55, .0)          # one stone is one stone: no joints of its own
    far, near = ('#7c7484', '#8f96a8'), ('#595669', '#70788c')
    for (a, b), y0, y1, stones in (
            (far, 214.4, 231., ((740.6, 774, .34), (774, 809.2, .72))),
            (far, 231., 243.9, ((708.4, 741, .16), (741, 779, .42), (779, 818, .62), (818, 856.7, .86))),
            (near, 344.3, 361., ((740.6, 774, .30),)), (near, 344.3, 365.3, ((774, 809.2, .70),)),
            (near, 361., 392., ((708.4, 741, .14), (741, 774, .38))), (near, 365.3, 392., ((774, 802, .60), (802, 833., .82)))):
        for u0, u1, t in stones:
            g.quadz(X(u0) - .016, X(u1) + .016, D(y1) - .016 * (y1 < 244), D(y0) + .016, .0037, mortar)
            g.quadz(X(u0) + .006, X(u1) - .006, D(y1) + .012, D(y0) - .012, .0041, tone(a, b, t))
    g.build()
    g = G('mended kerb flat')
    yc, yl = D(st.KERB), D(st.LOW, st.ROAD)
    for y, u0, u1 in ((yc, 764.4, 806.4), (yl, 746.1, 806.1)):
        g.box(X(u0), X(u1), y - .303, y + .003, -.3, .0145, ms.white(hexmix('#8d8890', '#c4cad6', .38), (400., .6)))
    g.build()
    g, z = G('two tars noink flat'), st.ROAD
    ol, nw = asphalt('#3c4054', wet=.58, crack=.5), asphalt('#3c4054', wet=.52, crack=0.)
    edge = lambda y: 19 * math.sin(y * .098 + .4) + 7 * math.sin(y * .27 + 2.) + 2.6 * math.sin(y * .83)
    y, h = 252.6, .9
    while y < 342.4:
        for m, f in ((ol, max), (nw, min)):
            a, b = f(edge(y), 0.), f(edge(y + h), 0.)
            if a or b:
                q = [(X(CUT), D(y + h, z), z + .0022), (X(CUT + b), D(y + h, z), z + .0022), (X(CUT + a), D(y, z), z + .0022), (X(CUT), D(y, z), z + .0022)]
                g.poly(q if m is ol else q[::-1], m)
        y += h
    g.build()
    for u, y, w, h in ((788, 266, 64, 9), (768, 297, 48, 8), (792, 327, 76, 11)):
        st.puddle(K, u, y, w, h)


def hop(K, u0, y, a, b, m, c, home=False):
    """a hopscotch from one to ten; only what lies between x a and b is drawn"""
    g, W, H = G('chalk noink flat'), 22., 11.
    skew = lambda u, yy: u + (y - yy) * .28

    def seg(p, q):
        (x0, y0), (x1, y1) = sorted((p, q))
        if x1 <= a or x0 >= b:
            return
        f = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        if x0 < a:
            y0_, x0_ = f(a), a
        else:
            y0_, x0_ = y0, x0
        if x1 > b:
            x1, y1 = b, f(b)
        ms._ribbon(g, [(x0_, y0_), (x1, y1)], .55, .34, .0045, m)
    u, n = u0, 1
    for k in (1, 1, 2, 1, 2, 1, 2):
        h = H if k == 2 else H * .62
        ya, yb = y - h / 2, y + h / 2
        seg((skew(u, ya), ya), (skew(u + W, ya), ya))
        seg((skew(u, yb), yb), (skew(u + W, yb), yb))
        seg((skew(u, ya), ya), (skew(u, yb), yb))
        seg((skew(u + W, ya), ya), (skew(u + W, yb), yb))
        if k == 2:
            seg((skew(u, y), y), (skew(u + W, y), y))
        for i in range(k):
            cy = y if k == 1 else y - h / 4 + i * h / 2
            x = skew(u + W / 2, cy)
            if a < x - 3 and x + 3 < b:
                st.words(K, str(n), x, cy, 5.5, 5., c, z=.002)
            n += 1
        u += W
    if home:
        st.words(K, 'HOME', u + 17, y, 24, 8, c, z=.002)
    g.build()


# ================================================================================================= west: the gate from inside
def gate(K):
    f = Face(-30, 60, 34, stone('#9a8c98', blocks=(.8, .42), grime=.5), trim=stone('#c0b2b4'), frame='#d8d0d0', name='gatehouse')
    g, b = f.g, ms.gilt()
    x0, x1, z0, z1 = f.hole(8, 52, 132)
    c = geo.card(neon_png(), X(30), 1.55, 2.1, 3.3, y=1.5, name='card noink')
    c.data.materials[0] = backdrop(neon_png(), 1.15)
    g.box(x0 - .09, x0, -.07, .2, 0, z1 + .09, f.trim)
    g.box(x1, x1 + .09, -.07, .2, 0, z1 + .09, f.trim)
    g.box(x0, x1, -.07, .2, z1, z1 + .09, f.trim)
    m = (x0 + x1) / 2
    for i in range(7):                                                  # the left wing is shut
        x = x0 + .05 + (m - x0 - .08) * i / 6
        g.tube([(x, .1, .06), (x, .1, 2.35 + .25 * i / 6)], .016 if i % 6 else .028, b, 7)
        g.lathe([(.03, 0), (.0, .10)], x, .1, 2.35 + .25 * i / 6, b, 8)
    for z in (.12, 1.02, 2.2):
        g.box(x0 + .03, m, .08, .12, z, z + .05, b)
    g.ring((x0 + m) / 2, 0, 1.6, .17, .20, .07, .11, b, 24)
    for i in range(6):                                                  # the right one stands open, away from us
        y = .16 + i * .15
        g.tube([(x1 - .10, y, .06), (x1 - .10, y, 2.6 - .04 * i)], .016, b, 6)
    for z in (.12, 1.02, 2.2):
        g.box(x1 - .12, x1 - .08, .14, .95, z, z + .05, b)
    words('thank you', X(30), f.z(115), .25, emit('#ffe6b8', 1.6, 1.3), -.03, ms.FIRM, 1.4, .02)
    words('for leaving', X(30), f.z(124.5), .25, emit('#ffe6b8', 1.6, 1.3), -.03, ms.FIRM, 1.6, .02)
    with dice(K, 31):
        f.win(16, 60, 16, 36, fill='curtain', lit=True, color='#ffb890', cloth_='#6a4a7a', power=40)
        f.win(44, 60, 16, 36, fill='blind', lit=False)
    f.band(104, .12, .08)
    f.cornice(h=.36, proj=.3)
    f.roof(1.6)
    f.done()
    K.glow(30, 178, 40, '#ff6ab4', .16)


# ================================================================================================= Nos. 2, 4, 6 and 8
UP, LOW = 'up', 'low'
ROOMS = {('no2', 126, UP): dict(fill='tv', lit=True, w=21), ('no2', 166, LOW): dict(fill='shelf', lit=True, color='#ffd08a'), ('no2', 126, LOW): dict(fill='lamp', lit=True, color='#ff9a6a'),
         ('no2', 206, UP): dict(fill='curtain', lit=True, color='#ff8ab0', cloth_='#c84a6a'), ('no2', 86, UP): dict(fill='plant', lit=False),
         ('no4', 355, UP): dict(fill='person', who='townb', lit=True, color='#8ad0d8'), ('no4', 261, UP): dict(fill='curtain', lit=True, color='#ffb45c', cloth_='#4a8a7a'), ('no4', 308, UP): dict(fill='blind', lit=False),
         ('no4', 261, LOW): dict(fill='plant', lit=True, color='#ffe0a0'), ('no4', 355, LOW): dict(fill='cat', lit=True, color='#ffb45c'),
         ('no6', 412, UP): dict(fill='person', who='townd', lit=True, color='#ffb45c'), ('no6', 456, UP): dict(fill='bare', lit=False), ('no6', 500, UP): dict(fill='laundry', lit=True, color='#c8a0ff'),
         ('no6', 544, UP): dict(fill='lamp', lit=True, color='#ff9a6a'), ('no6', 412, LOW): dict(fill='plant', lit=True, color='#9adf9a'), ('no6', 456, LOW): dict(fill='lamp', lit=True, color='#ff8a7a', cloth_='#7a4a9a'),
         ('no6', 500, LOW): dict(fill='bare', lit=True, color='#ffcf80'),
         ('no8', 600, UP): dict(fill='candles', lit=False), ('no8', 644, UP): dict(fill='shelf', lit=True, color='#ffd08a'), ('no8', 689, UP): dict(fill='curtain', lit=True, color='#8ab8ff', cloth_='#e0b860'),
         ('no8', 733, UP): dict(fill='nets', lit=True, color='#ff9a6a'), ('no8', 600, LOW): dict(fill='lamp', lit=True, color='#ffb45c'), ('no8', 644, LOW): dict(fill='nets', lit=True, color='#ffd08a'),
         ('no8', 689, LOW): dict(fill='fan', lit=True, color='#8ae0e0')}


class Lived(Face):
    """a brick house in which I decide who lives behind which window"""
    def win(s, u, y, w=17, h=27, **k):
        for (n, x, row), more in ROOMS.items():
            if n == s.name and abs(x - u) < 6 and row == (UP if y < 125 else LOW):
                k.update(more)
                w = k.pop('w', w)
        K = core_K()

        def body(who, x, yy, z=0., **q):                                # the person in this window talks now and then
            return geo.living(f'at_{s.name}_{int(u)}', who, x, yy, z, anim='talk', n=4, fps=4., clip=(u - w / 2 + 1, u + w / 2 - 1, y, y + h), wait=[3. + u % 3, 9.], **dict(q, dress=int(u) % 7 + 1, flip=s.name == 'no6'))
        with swap(arch, person=body), grab() as o:
            super().win(u, y, w, h, **k)
        if k.get('fill') == 'tv':                                       # its lamp is all grab has caught so far
            K.flicker('tv_' + s.name, (u - w / 2 - 6, u + w / 2 + 6, y - 6, y + h + 8), o, 'tv')


def core_K():
    from scn import core
    return core.cur()


def tail_cat(K, u, d, z, c, name):
    """sits and thinks; only its tail has an opinion"""
    x = X(u)
    with grab() as rest:
        g = G('cat')
        m = flat(c, .9)
        g.lathe([(0, 0), (.10, .01), (.11, .09), (.075, .21), (.05, .27), (0, .28)], x, d, z, m, 14)
        g.ball(x + .03, d - .03, z + .33, .068, m, 12)
        for sd in (-1, 1):
            g.poly([(x + .03 + sd * .06, d - .04, z + .36), (x + .03 + sd * .015, d - .04, z + .385), (x + .03 + sd * .05, d - .04, z + .44)], m)
            g.ball(x + .03 + sd * .026, d - .095, z + .345, .010, emit('#ffe08a', 2., 1.6), 6)
        g.build()
    fr = []
    for i, (a, b) in enumerate(((.02, .10), (.06, .18), (.14, .26), (.20, .24))):
        with grab() as o:
            q = G(f'tail {name}{i}')
            q.tube([(x - .1, d, z + .03), (x - .22, d - .02, z + a), (x - .27 + .03 * i, d - .03, z + b)], .018, flat(c, .9), 7)
            q.build()
        fr.append(o)
    poses(K, name, (u - 12, u, SY(z + .34, d), SY(z - .03, d)), fr, 5, mode='pingpong', wait=[2.5, 7.])
    return rest


def bricks(K):
    c = (60, 232, 384, 572, 762)
    at = {2: .80, 4: .50, 6: .80, 8: .80}
    for i, no in enumerate((2, 4, 6, 8)):
        with dice(K, 40 + no), swap(ms, Face=Lived):
            ms.brick_house(K, c[i], c[i + 1], no, at=at[no])
    with dice(K, 50):
        ms.washing_line(K, 420, 700, 130, 7)
    w = Face(60, 762, 40, d=-.008, name='pinned')
    w.picture(slate_png(('HEMS WHILE', 'YOU WAIT'), 420, 140, '#f2e4c4', '#7a2a30'), 104, 126.5, 1.72, .56, 0., glow=.14)
    w.picture(slate_png(('TESS AT 12.', 'BRING A CHAIR.')), 462, 194.5, 1.62, .48, .01, glow=.10)
    w.picture(buy_png(), 666.5, 166, .74, 1.0, .02, glow=.16)
    w.g.build()
    g = G('stuff')
    st.bike(g, 340, 217.5, c='#3a8a7a')
    for u, col, kind in ((408, '#4a7a9a', 'kitchen'), (430, '#d8a03a', 'folding'), (492, '#c84a3a', 'lawn'), (512, '#7aa070', 'crate')):
        st.chair(g, u, 218.2, col, kind=kind, flip=u > 450)
    for k in range(3):                                                  # No. 2: milk bottles on the step
        g.lathe([(.035, 0), (.037, .13), (.02, .18), (.022, .21), (0, .21)], X(181.5 + k * 2.4), -.36, 0, flat('#f0efe8', .2), 9)
    for k, u in enumerate((751, 770)):                                  # two bins: this side has some
        g.lathe([(.18, 0), (.215, .56), (.23, .56), (.23, .60), (.18, .60), (.17, .1), (0, .1)], X(u), -.32, 0, galv(), 18)
        g.lathe([(.24, .60), (.23, .65), (.05, .72), (0, .72)], X(u) + (.05 if k else 0), -.32, .0, galv(), 18)
        words('68'[k], X(u), .32, .22, '#f4e8d0', -.545, 'AlfaSlabOne-Regular.ttf', ext=.001)
    g.build()
    # two soup tins and a string, from No. 4 to No. 6
    g = G('tins')
    a, b = (X(362.5), -.16, Z(112, -.16)), (X(404), -.16, Z(103, -.16))
    g.wire(a, b, .10, .008, flat('#f0e8d8'), 12)
    for (x, y, z), sd, col in ((a, 1, '#c83a34'), (b, -1, '#3a7a5a')):
        g.lathe([(.055, -.07), (.055, .07), (0, .07)], x - sd * .04, y, z, metal('#c8ccd4', .3, .1, .2), 12)
        g.lathe([(.057, -.04), (.057, .04)], x - sd * .04, y, z, flat(col, .6), 12)
    g.build()
    tail_cat(K, 748, -.30, .73, '#c8803a', 'tail_no8')                  # on the lid of No. 6's bin, he prefers it
    with dice(K, 52):
        g = G('ivy noink')
        st.ivy(g, 566, 588, 84, 214, -.02, 260)
        g.build()
    K.glow(500, 170, 46, '#ffc070', .13)
    K.glow(198, 172, 50, '#ffb870', .13)
    K.glow(724, 172, 48, '#ffb060', .12)
    K.glow(308, 172, 46, '#ffc070', .11)


# ================================================================================================= the cut
def passage(K, L):
    """x 762 to 790: a garden wall, brick up to the line, white stone from there; behind it half an apple tree"""
    g, zt = G('garden wall'), 2.36
    x = X(CUT)
    g.box(X(761), x - .03, .0, .28, 0, zt, brick('#8a4a40', '#6e3a36', grime=.95))
    g.box(X(761), x - .03, -.05, .33, zt, zt + .10, stone('#a89888'))
    g.box(x + .03, X(791), .0, .28, 0, zt, ms.white())
    g.box(x + .03, X(791), -.05, .33, zt, zt + .10, ms.white('#f0f2f6'))
    if L < 4:
        g.box(x - .03, x + .03, -.055, .28, 0, zt + .13, ms._inlay())
    else:
        g.box(x - .03, x + .03, .03, .28, 0, zt + .02, flat('#3a3848', .9))
    g.build()
    r, q = random.Random(8), G('crown noink')
    y0, xt = 2.4, X(766)
    t = G('trunk')
    t.tube([(xt, y0, 0), (xt + .06, y0, 2.6), (xt - .05, y0, 4.0), (xt - .3, y0, 5.6)], [.13, .11, .08, .04], wood('#5a4236', along='z'), 9)
    t.tube([(xt + .04, y0, 2.8), (xt + .3, y0, 3.2), (x - .06, y0, 3.35)], [.07, .05, .04], wood('#5a4236', along='z'), 7)
    t.lathe([(.045, 0), (0, .012)], x - .055, y0, 3.35, flat('#e0c090'), 10)
    t.build()
    lf, ap = leaf('#4a9a58', '#a0cc62'), flat('#ff4a38', .4)
    cz, R0 = 5.05, 1.70
    ms.bulb(X(752), .5, 6.2, 150, '#ffe0b0', .5)
    ms.bulb(X(774), .9, 4.0, 26, '#ffd8a0', .2)
    for _ in range(2100):
        a, k = r.uniform(0, 6.283), r.random() ** .42 * R0
        px, pz, py = X(766) + k * 1.05 * math.cos(a), cz + k * math.sin(a), y0 + r.uniform(-.5, .3)
        if px > x - .02:
            if r.random() < .55:
                continue
            px = x - .02 - r.random() * .10                             # clipped like a cake: dense at the cut
        s_, n = r.uniform(.09, .17), r.uniform(-1.2, 1.2)
        pts = [(px, pz + s_ * .6), (px + s_ * .5 * math.cos(n), pz), (px + s_ * .2 * math.sin(n), pz - s_ * .6), (px - s_ * .5 * math.cos(n), pz - s_ * .1)]
        q.poly([(min(a_, x - .01), py - .02 * j, b_) for j, (a_, b_) in enumerate(pts)], lf)
    for _ in range(24):
        a, k = r.uniform(0, 6.283), r.uniform(.3, 1.55)
        px = X(766) + k * math.cos(a)
        if px < x - .1:
            q.ball(px, y0 - .62, cz + k * math.sin(a) * .9, .075, ap, 9)
    q.build()
    g = G('apple')
    g.ball(X(785), -.40, .075, .075, ap, 12)
    g.tube([(X(785), -.40, .14), (X(785) + .02, -.40, .19)], .008, flat('#4a3424'), 4)
    if L < 4:                                                           # whoever scrubs the chalk off every morning
        u = X(799)
        g.lathe([(.10, 0), (.135, .26), (.145, .26), (.125, .245), (0, .22)], u, -.36, 0, galv(), 18)
        g.ring(u, -.36, .25, .13, .143, -.005, .005, iron(), 20, 0, math.pi)
        for k in range(6):
            g.ball(u + r.uniform(-.09, .09), -.36 + r.uniform(-.06, .06), .25, r.uniform(.03, .05), flat('#f0f4ff', .4), 8)
        g.box(u + .22, u + .46, -.42, -.32, .05, .10, wood('#b88a5a'))
        g.box(u + .23, u + .45, -.41, -.33, .0, .05, flat('#e8d8a8', .9))
    g.build()


# ================================================================================================= the white windows
OLD_PANE = ms._pane
TINTS = ('#ffb45c', '#ffd08a', '#ff9a6a', '#ffe0a0', '#9ac0ff', '#ff9ab0', '#a8e0a0')
CLOTH = ('#d8785a', '#7aa07a', '#e0b860', '#8a6aa0', '#5a8ab0', '#c84a5a', '#e8e0d0', '#4a8a8a')


def pane(u, w, h, lit=True, curtain_='#e6e2da', lamp='same', tint='#ffe6bc', cat_=False):
    if not isinstance(lamp, tuple):
        return OLD_PANE(u, w, h, lit, curtain_, lamp, tint, cat_)
    kind, col, cl, seed = lamp
    if kind == 'out':                                                   # the same as all the others, but out of step
        return OLD_PANE(u, w, h, False, curtain_, 'same', tint)
    r, g, hw, fr = random.Random(seed), G('pane'), X(w) / 2, paint('#f2f4f8', .4, .05, .05)
    cold = kind in ('balls', 'bare')
    g.quad(-hw - .02, hw + .02, -.05, h + .05, .55, emit('#5870b0', .8, .55) if cold else emit(col, 2.2, 1.35))
    if cl:
        m = cloth(cl)
        q = .20 if h > .0 and w > 12 else .30
        for sd in (-1, 1):
            a, b = sorted((sd * hw, sd * hw * (1 - 2 * q * (.9 if sd > 0 else 1.1))))
            curtain(g, a, b, 0., h, .24, m, 2, .02)
        g.box(-hw, hw, .20, .26, h - .12, h, m)
    y = .34
    W_ = emit('#fff2dc', 4, 2.2)
    if kind == 'goose':
        gold_ = emit('#ffd070', 3.2, 1.9)
        g.ball(-.03, y, .17, .15, gold_, 16, rz=.12)
        g.tube([(.07, y, .22), (.12, y, .36), (.07, y, .50), (.05, y, .53)], .036, gold_, 9)
        g.ball(.05, y - .01, .55, .055, W_, 12)
        g.slab([(.09, .53), (.19, .545), (.09, .575)], y - .04, y, flat('#f07a28'))
        g.slab([(-.16, .20), (-.24, .30), (-.10, .26)], y - .02, y + .02, gold_)
        g.lathe([(.09, 0), (.09, .03), (.03, .05)], -.02, y, 0, ms.gilt(), 14)
    elif kind == 'fringe':
        g.lathe([(0, 0), (.08, 0), (.03, .05), (.055, .16), (.016, .25), (.016, .34)], 0, y, 0, ms.gilt(), 14)
        g.lathe([(.205, .33), (.185, .43), (.07, .60), (0, .60)], 0, y, 0, emit('#ff7a88', 3.2, 1.8), 18)
        for i in range(16):
            a = math.pi * (1 + i / 15)
            g.box(.20 * math.cos(a) - .007, .20 * math.cos(a) + .007, y + .20 * math.sin(a), y + .20 * math.sin(a) + .006, .22, .335, flat('#ffd060'))
    elif kind == 'reader':                                              # bent over a book: it looks busy already
        k = flat('#2a5a52', .4)
        g.lathe([(.09, 0), (.09, .03), (0, .04)], -.12, y + .02, 0, k, 14)
        g.tube([(-.12, y, .03), (-.17, y, .36), (-.08, y, .56), (.03, y, .54)], .016, k, 7)
        g.slab([(-.03, .56), (.06, .60), (.17, .42), (.02, .36)][::-1], y - .06, y + .04, k)
        g.slab([(.02, .355), (.17, .415), (.165, .39), (.03, .335)][::-1], y - .07, y + .03, W_)
        g.slab([(.0, .02), (.22, .02), (.22, .05), (.11, .035), (.0, .05)], y - .1, y + .08, emit('#fff4d8', 2.4, 1.7))
    elif kind == 'bottle':                                              # a ship in a bottle, lit from inside
        g.ball(-.03, y + .06, .24, .19, emit('#8fe0e8', 1.8, 1.25), 20, rz=.13)
        g.box(.14, .235, y + .03, y + .09, .205, .275, emit('#8fe0e8', 1.8, 1.25))
        g.box(.235, .265, y + .03, y + .09, .21, .27, wood('#b8864e'))
        g.box(-.17, .13, y - .16, y - .10, .165, .185, emit('#2a7aa8', 1.4, 1.0))
        g.slab([(-.12, .185), (.06, .185), (.10, .225), (-.15, .225)], y - .16, y - .12, wood('#7a3a22'))
        for x, q in ((-.08, .10), (.01, .12)):
            g.poly([(x - .045, y - .17, .235), (x + .05, y - .17, .235), (x + .005, y - .17, .235 + q)], emit('#fff0c8', 3., 2.2))
        for x in (-.12, .08):
            g.box(x - .015, x + .015, y - .08, y + .12, .0, .13, wood('#6a4228'))
    elif kind == 'balls':
        for i, (x, k) in enumerate(((-.14, 0), (.02, 1), (.165, 2))):
            c, c2 = r.choice((('#e04a3a', '#f4ead0'), ('#e8b83a', '#3a6ab0'), ('#3a9a7a', '#f0f0e8'), ('#e87a9a', '#fff0e0')))
            R0 = (.105, .125, .09)[(k + seed) % 3]
            g.ball(x, .22, R0 + .03, R0, emit(c, .9, .95), 14)
            g.lathe([(R0 * 1.02, -.012), (R0 * 1.02, .012)], x, .22, R0 + .03, emit(c2, .9, .95), 16)
            g.box(x - .035, x + .045, .08, .085, .03, .09, flat('#fffbe8'))
    elif kind == 'piano':
        wd = wood('#6a3a28', grime=.1, grain=.4)
        g.box(-hw - .02, hw + .02, .30, .50, -.05, .40, wd)
        g.box(-hw - .02, hw + .02, .26, .52, .40, .44, wd)
        g.box(-hw - .02, hw + .02, .16, .30, .05, .09, flat('#f8f4e8', .3))
        for i in range(8):
            if i % 7 not in (2, 6):
                q = -hw + .05 + i * .062
                g.box(q, q + .028, .19, .30, .09, .105, flat('#1c1820', .3))
        if seed % 2:                                                    # sheet music, a candlestick
            g.box(-.15, .13, .24, .26, .44, .66, flat('#fff8e8'))
            for i in range(4):
                g.box(-.12, .10, .236, .239, .49 + i * .042, .497 + i * .042, flat('#4a4050'))
            g.lathe([(.03, 0), (.012, .03), (.012, .12)], .19, .3, .44, ms.gilt(), 10)
            g.ball(.19, .3, .60, .02, emit('#ffd070', 12, 4), 8, rz=.04)
    elif kind == 'gloves':
        g.tube([(-.06, y, h), (-.07, y, h * .62)], .006, flat('#f0ead8'), 4)
        g.tube([(.06, y, h), (.07, y, h * .60)], .006, flat('#f0ead8'), 4)
        for sd in (-1, 1):
            g.ball(sd * .085, y, h * .52, .085, flat('#d83a34', .4), 14, rz=.11)
            g.ball(sd * .02, y - .03, h * .54, .035, flat('#d83a34', .4), 9)
            g.box(sd * .085 - .055, sd * .085 + .055, y - .05, y + .05, h * .60, h * .66, flat('#f4ecd8'))
    elif kind == 'cup':
        for k, x in enumerate((-.10, .09)):
            g.box(x - .06, x + .06, y - .04, y + .04, 0, .06, wood('#4a3020'))
            g.lathe([(.02, .06), (.02, .14), (.08, .20), (.095, .34 + .05 * k), (.08, .34 + .05 * k), (0, .22)], x, y, 0, ms.gilt(), 16)
    elif kind == 'cat':
        m = flat('#3a3040', .9)
        g.lathe([(0, 0), (.10, .01), (.115, .09), (.08, .21), (.05, .28), (0, .29)], .03, .17, 0, m, 14)
        g.ball(.03, .15, .345, .072, m, 12)
        for sd in (-1, 1):
            g.poly([(.03 + sd * .062, .14, .375), (.03 + sd * .015, .14, .40), (.03 + sd * .052, .14, .46)], m)
        g.tube([(.12, .17, .03), (.2, .15, -.02), (.18, .11, -.12)], .018, m, 7)
    elif kind == 'books':
        for z in (.16, .52, .88):
            if z < h - .2:
                g.box(-hw, hw, .42, .54, z - .02, z, wood('#8a5a3a'))
                a = -hw + .04
                while a < hw - .06:
                    b = r.uniform(.03, .06)
                    g.box(a, a + b, .44, .53, z, z + r.uniform(.14, .25), flat(r.choice(CLOTH)))
                    a += b + .005
    elif kind == 'plant':
        pottery(g, r.uniform(-.08, .08), .30, .02, .09, r.choice(('bush', 'flowers', 'fern')))
    elif kind == 'lamp':
        g.lathe([(0, 0), (.06, 0), (.02, .04), (.02, .26)], r.uniform(-.06, .06), y, 0, ms.gilt(), 10)
        g.lathe([(.13, .24), (.08, .44), (0, .44)], 0, y, 0, emit(col, 4, 2.3), 14)
    elif kind == 'picture':
        g.box(-.10, .12, .52, .54, h * .45, h * .72, flat(r.choice(CLOTH)))
        g.box(-.07, .09, .51, .52, h * .49, h * .68, flat(r.choice(CLOTH)))
    t = .035
    for a, b, c, e in ((-hw, -hw + t, 0, h), (hw - t, hw, 0, h), (-hw, hw, 0, t), (-hw, hw, h - t, h), (-hw, hw, h * .5 - .014, h * .5 + .014), (-.01, .01, h * .5 if kind in ('goose', 'fringe', 'reader', 'bottle') else 0, h)):
        g.box(a, b, .06, .12, c, e, fr)
    g.quad(-hw, hw, 0, h, .09, glass(refl=.05, dirt=0.))
    return g


class Fresh(Face):
    """the white houses once people live in them: any colour of door, but plum belongs to No. 12"""
    def door(s, u, *a, **k):
        if k.get('color') == ms.PLUM:
            k['color'] = '#3f8a90'
        super().door(u, *a, **k)


def white_spots(u0=1060, u1=1560, n=6):
    """the forty windows of kit.marble.white_house, in its own order: (x, top, w, h) on screen"""
    bay, out = (u1 - u0) / n, []
    for i in range(n):
        a = u0 + bay * i
        out += [(a + 5 + (bay - 10) * (k + .5) / 5, 90, 10., 32.) for k in range(5)] + [(a + bay * q, 150, 14., 36.) for q in (.535, .81)]
    return [q for i, q in enumerate(out) if i not in (14, 28)]


LAMP_AT = {5: 'fringe', 19: 'reader', 32: 'bottle'}                     # the windows at x 1105, 1294 and 1461; the goose is in No. 10 (x 835)


def steel_words(K, a, b, t, L):
    """a polite list in steel letters under the upper windows of the bay a..b. When people live here every "no" has been unscrewed"""
    c, h = '#33406c', .27
    no, rest = (t[:2], t[3:]) if t.startswith('no ') else ('', t)
    n = len(t) * .50 * h
    x, z = (X(a) + X(b)) / 2 - n / 2, Z(130.6)
    if no and L < 3:
        words(no, x, z, h, c, -.03, ms.FIRM, ext=.022, align='LEFT')
    elif no:
        g = G('screw holes noink')
        for i in range(4):
            g.lathe([(.013, -.004), (0, -.004)], x + .03 + i * .085, 0, z - .06 + .11 * (i % 2), flat('#5a6484'), 8, 'y')
        g.build()
    words(rest, x + (1.42 * h if no else 0), z, h, c, -.03, ms.FIRM, ext=.022, align='LEFT')


def uplights(us, L):
    """cold light out of slots at the foot of the wall"""
    g = G('slots flat')
    for u in us:
        g.box(X(u) - .14, X(u) + .14, -.32, -.27, .0, .012, emit('#e4eeff', 1.6, 1.3))
        o = geo.light('SPOT', (X(u), -.50, .10), 330 if 940 < u < 1080 else 420, '#dce8ff', .05, spot=58)
        geo.aim(o, (X(u), .06, 2.3))
        o.visible_glossy = False
    g.build()


def papers(us, L):
    g, r = G('papers'), random.Random(3)
    for u in us:
        x = X(u)
        if L < 3:                                                       # the same three newspapers on each step
            for a, z in ((-.05, .195), (.03, .195), (-.01, .255)):
                g.tube([(x + .20 + a * 0, -.12 + a, z), (x + .46, -.12 + a, z)], .034, flat('#e8e4d8', .9), 9)
                g.tube([(x + .30, -.12 + a, z), (x + .35, -.12 + a, z)], .036, flat('#7a86a8', .9), 9)
        else:                                                           # door mats, no two alike, and boots
            g.box(x - .34, x + .34, -.17, -.03, .16, .175, cloth(r.choice(CLOTH), r.choice(CLOTH), .08))
            if r.random() < .6:
                c = flat(r.choice(('#d8b030', '#c84a3a', '#3a5a8a')), .4)
                for a in (.40, .50):
                    g.lathe([(.035, 0), (.035, .17), (.03, .17), (0, .04)], x + a, -.10, .16, c, 10)
                    g.ball(x + a, -.15, .185, .035, c, 8, rz=.025)
    g.build()


def ten(K, L):
    """No. 10: empty, sold twice. Mr. Osei's again from velvet3 on"""
    n0 = len(K.flickers)
    out, on = '#e6e2da', '#ffc070'
    odd = {5: ('bare', '', out, 0), 6: ('balls', '', None, 1), 12: ('balls', '', None, 2), 13: ('bare', '', None, 3)}
    for i in (0, 1, 2, 3, 4, 7, 8, 9, 10, 11):
        odd[i] = ('bare', '', out, i)
    if L >= 1:
        odd[5] = ('goose', '#ffb050', '#e6e2da', 0)
    if L >= 3:
        odd.update({6: ('lamp', '#ffb45c', '#8a3a4a', 1), 12: ('piano', on, '#4a8a7a', 2), 13: ('piano', on, '#4a8a7a', 1), 0: ('books', '#ffd08a', '#e0b860', 1), 1: ('picture', '#ffd08a', '#e0b860', 2),
                    3: ('plant', '#ff9a6a', '#7aa07a', 3), 4: ('lamp', '#ff9a6a', '#7aa07a', 4), 8: ('plant', '#9ac0ff', '#d8785a', 5), 9: ('picture', '#9ac0ff', '#d8785a', 5)})
    with dice(K, 60), swap(ms, _pane=pane):
        ms.white_house(K, 790, 960, doors=2, lit=False, odd=odd, floor_lamp=None, trees=False, plates=False, name='ten')
    del K.flickers[n0:]
    bay = 85.
    g = G('ten things')
    for i in range(2):
        u = 790 + bay * i + 5 + bay * .155
        if L < 3:
            ms._plate(g, X(u), 1.42, .62, .24 if i == 0 else .40, ('SOLD.', 'SOLD.\nTWICE.')[i], .085, '#f0f4ff', flat('#3a4468', .4), ms.FIRM)
        elif i == 0:
            ms._plate(g, X(u), 1.46, .66, .28, 'OSEI', .085, k=.70)
        else:
            ms._plate(g, X(u), 1.46, .70, .34, 'PIANO.\nSORRY.', .085)
        steel_words(K, 790 + bay * i, 790 + bay * (i + 1), ('no ball games', 'no music')[i], L)
    if L >= 3:                                                          # what did not fit in yet
        st.boxes(g, 853, 217.8, 1)
        K.glow(930, 168, 40, '#ffc070', .12)
        z0 = Z(186)
        x, z = X(920.5) - .04, z0 + .44
        g.slab([(x - .075, z), (x + .075, z), (x + .035, z + .25), (x - .035, z + .25)], .27, .36, wood('#a8622e', grime=.1))
        g.box(x - .055, x + .055, .262, .27, z + .02, z + .06, ms.gilt())
        fr = []
        for i, a in enumerate((-.42, -.16, .16, .42)):                  # the metronome: it is right, he is not
            with grab() as o:
                q = G(f'beat{i}')
                q.tube([(x, .255, z + .05), (x + .27 * math.sin(a), .255, z + .05 + .27 * math.cos(a))], .008, flat('#fff0c0'), 5)
                q.ball(x + .19 * math.sin(a), .25, z + .05 + .19 * math.cos(a), .022, ms.gilt(), 8)
                q.build()
            fr.append(o)
        poses(K, 'metronome', (914, 926, SY(z + .36, .25), SY(z, .25)), fr, 6, mode='pingpong')
    g.build()
    papers([790 + bay * i + 5 + bay * .155 for i in range(2)], L)
    uplights((795, 875, 955), L)
    if L >= 1:
        ms.bulb(X(835.5), -.22, Z(168), 16, '#ffc070', .12)
        K.glow(835.5, 170, 34, '#ffc070', .16)


def forty(K, L):
    n0, m0, bay = len(K.flickers), len(K.glows), 500 / 6.
    odd = {}
    if L >= 1:
        odd = {k: (v, {'fringe': '#ff9a88', 'reader': '#ffd88a', 'bottle': '#ffa860'}[v], '#e6e2da', 0) for k, v in LAMP_AT.items()}
        for i in (2, 11, 16, 23, 28, 37):
            odd[i] = ('out', '', None, i)
    if L >= 3:
        r = random.Random(77)
        kinds = ['books', 'plant', 'lamp', 'picture', 'lamp', 'plant', 'picture', 'cup']
        for i in range(40):
            if i not in LAMP_AT:
                odd[i] = (kinds[(i * 5 + i // 8) % 7], TINTS[(i * 3 + i // 7) % 7], CLOTH[(i * 5 + i // 6) % 8], r.randrange(99))
        for i in (3, 15, 22, 36):
            odd[i] = ('bare', '', CLOTH[i % 8], i)                      # not at home, or asleep
        odd.update({6: ('plant', '#ffb45c', '#5a8ab0', 7), 13: ('gloves', '#ffd08a', '#c84a5a', 1), 12: ('cat', '#ffc070', '#e0b860', 1), 26: ('cup', '#ff9a6a', '#4a8a8a', 1), 39: ('books', '#ffd08a', '#8a6aa0', 4)})
    with dice(K, 61), swap(ms, _pane=pane, pram=nothing, pottery=nothing, Face=Fresh), swap(st, bike=nothing):
        ms.white_house(K, 1060, 1560, odd=odd, alive=L >= 3, plates=L < 3, trees=False)
    del K.flickers[n0:]                                                 # the game switches the forty windows itself (kind same, room_life.gd)
    for q in K.glows[m0:]:
        q.pop('link', None)
    trees = (1116, 1199.4, 1268, 1366, 1449, 1532.7) if L < 3 else (1116, 1199.4, 1268, 1524, 1545)     # two have been pushed together, one went on the van by mistake
    for u, y, w, h in white_spots():
        ball = [[t - .2, 186.5, 8.1] for t in trees if y == 150 and abs(t - u) < w / 2 + 8]     # the dark of a pane ends where a tree stands before it
        K.add_life('window', rect=[round(u - w / 2, 1), y, w, h - (y == 150)], kind='same', lit=True, **(dict(before=ball) if ball else {}))
    doors = [1060 + bay * i + 5 + bay * .155 for i in range(6)]
    for i, t in enumerate(('no washing', 'no cats', 'no chalk', 'no prams', 'no bicycles', 'thank you')):
        steel_words(K, 1060 + bay * i, 1060 + bay * (i + 1), t, L)
    papers(doors, L)
    uplights([min(max(1060 + bay * i, 1066), 1554) for i in range(7)], L)
    ms.bay_trees(K, trees, h=.85)
    if L >= 3:
        g = G('living')
        for i, t in enumerate(('RING TWICE', 'LIND', 'WE LIVE HERE', 'BAPTISTE', 'MIND THE CAT', 'COME IN')):
            ms._plate(g, X(doors[i]), 1.46, .80, .24, t, .085, k=.70)
        st.bike(g, 1454, 217.8, c='#d8503a')
        ms.pram(g, 1364, 218.6, '#3a6a9a')
        pottery(g, X(1096), -.28, 0, .13, 'flowers')
        pottery(g, X(1140), -.30, 0, .14, 'bush')
        pottery(g, X(1514), -.12, .16, .10, 'flowers')
        g.build()
        with dice(K, 63):                                               # washing
            za = Z(141, -.35)
            g = G('line2 noink')
            P = lambda t: (X(1066 + 74 * t), -.35, za - .10 * 4 * t * (1 - t))
            g.tube([P(i / 14) for i in range(15)], .009, flat('#d8d0c0'), 5)
            for t in (0, 1):
                g.box(P(t)[0] - .04, P(t)[0] + .04, -.36, 0., P(t)[2] - .03, P(t)[2] + .02, ms.gilt())
            g.build()
            for i, (t, kind, c) in enumerate(((.12, 'sock', '#e8b84a'), (.24, 'sock', '#d8604a'), (.60, 'shirt', '#e88a9a'), (.88, 'sock', '#5aa0a0'))):
                x, y, z = P(t)
                with grab() as o:
                    q = G(f'white wash{i}')
                    garment(q, x, y, z, kind, c)
                    q.build()
                K.sprite(f'whitewash{i}', 'sway', U(x), SY(z, y), o, amp=3.2, speed=.6 + .06 * i)
    if L >= 1:
        for u, c in ((1104.6, '#ff9a90'), (1294.2, '#ffd890'), (1460.8, '#ffb070')):
            ms.bulb(X(u), -.22, Z(168), 13, c, .12)
            K.glow(u, 170, 30, c, .14)


# ================================================================================================= No. 12
def twelve(K):
    """brick between two white houses that would like it to go away. The door stands at the front of a little porch: its foot is at (1010, 219), it is 28 x 64"""
    u0, u1, u, top = 960, 1060, 1010, 84
    f = Face(u0, u1, top, brick('#b4553f', '#8c3e36', grime=.45), trim=stone('#e0d0b4'), frame='#f6ecd8', name='no12')
    g = f.g
    for i, a in enumerate((u - 33.5, u + 33.5)):
        f.win(a, 148, 20, 34, 'sash', fill='nets', lit=True, color='#ffb45c', cloth_='#f0e8dc', power=62)
        x, z = X(a), f.z(182)
        if i == 0:                                                      # the lamp, seen from the bottom of the hill to the top
            q = G('odettes lamp')
            q.lathe([(0, 0), (.08, 0), (.03, .04), (.05, .14), (.015, .22), (.015, .34)], x, .165, z + .04, ms.gilt(), 12)
            q.lathe([(.20, .32), (.17, .43), (.08, .60), (0, .60)], x, .165, z + .04, emit('#ffb050', 5, 2.3), 20)
            q.build()
            ms.bulb(x, -.3, z + .5, 44, ms.KITCHEN, .15)
            K.glow(a, 168, 60, ms.KITCHEN, .22)
        for k in range(3):
            ms.soup_tin(g, x - .24 + k * .24, -.03, z + .015, k + i * 3)
        g.box(x - .42, x + .42, -.14, .02, z - .05, z + .012, f.trim)
    for i, a in enumerate((u - 33.5, u, u + 33.5)):
        f.win(a, top + 15, 17, 28, 'sash', fill=('nets', 'lamp', 'nets')[i], lit=i != 2, color=('#ff9a8a', '#ffb45c', '#fff')[i], cloth_='#d8a0a8', power=40)
        if i != 1:
            ms.soup_tin(g, X(a) - .1, -.02, f.z(top + 43) + .012, i + 1)
            ms.soup_tin(g, X(a) + .14, -.02, f.z(top + 43) + .012, i + 3)
    # the porch
    x, y0, H, hw = X(u), D(219), 64 / 26.63, .5
    cr, pl, b = paint('#f2e6cc', .5, .3, .3), paint(ms.PLUM, .35, .2, .25, under='#3a1830'), ms.gilt()
    for sd in (-1, 1):
        a, c = sorted((x + sd * hw, x + sd * (hw + .15)))
        g.box(a, c, y0, .0, 0, H, cr)
        g.box(a - .02, c + .02, y0 - .02, .0, 0, .22, cr)
        g.box(a - .015, c + .015, y0 - .025, .0, H - .10, H, cr)
    ym = y0 + .04
    g.box(x - hw, x + hw, ym, ym + .05, 0, 2.06, pl)
    for lo, hi in ((.10, .40), (.50, .93)):
        for sd in (-1, 1):
            cx = x + sd * .235
            g.box(cx - .185, cx + .185, ym - .016, ym, 2.06 * lo, 2.06 * hi, paint('#72305a', .35, .2, .2, under='#3a1830'))
            g.box(cx - .145, cx + .145, ym - .028, ym - .010, 2.06 * lo + .05, 2.06 * hi - .05, pl)
    g.box(x - hw, x + hw, ym - .01, ym + .06, 2.06, 2.12, cr)
    g.quad(x - hw, x + hw, 2.12, H, ym + .04, emit('#ffc070', 2.4, 1.5))
    for k in (-.25, .25):
        g.box(x + k - .012, x + k + .012, ym, ym + .03, 2.12, H, cr)
    g.ball(x + .41, ym - .06, 1.02, .038, b, 12)
    g.box(x - .11, x + .11, ym - .034, ym - .012, .93, .985, b)
    g.lathe([(.035, 0), (.05, -.03), (.02, -.05), (0, -.05)], x, ym - .01, 1.86, b, 14, 'y')
    geo.card(slate_png(('MIND THE STEP.', 'I DO.'), 420, 150, '#f8f0dc', '#5c2348'), x, 1.49, .86, .31, y=ym - .035, glow=.12, name='card sharp')
    g.box(x - hw - .20, x + hw + .20, y0 - .05, .0, H, H + .21, cr)      # lintel and a flat lead roof with a garden on it
    g.box(x - hw - .27, x + hw + .27, y0 - .13, .0, H + .21, H + .27, metal('#5a7a78', .5, .1, .3))
    words('12', x, (2.12 + H) / 2 - .005, .25, '#4a1838', ym - .01, 'AbrilFatface-Regular.ttf', ext=.010)
    for k in range(5):
        ms.soup_tin(g, x - .56 + k * .28, y0 + .10, H + .27, k + 1)
    g.box(x + hw + .012, x + hw + .138, y0 - .004, y0, .55, 1.95, flat('#fbf4e2', .8))       # Jett: every birthday one line
    for k, z in enumerate((.72, .86, .98, 1.10, 1.26, 1.44, 1.60, 1.66)):
        g.box(x + hw + .02, x + hw + (.125 if k in (0, 7) else .085), y0 - .008, y0 - .003, z, z + .014, flat('#3a3040'))
    words('JETT', x + hw + .075, 1.80, .075, '#8a2a4a', y0 - .006, ms.HAND, .12, .001)
    ms.bulb(x, y0 - .30, H - .1, 34, '#ffc080', .10)
    q = geo.light('SPOT', (x, y0 - .35, 3.1), 210, '#ffb468', .25, spot=74)
    geo.aim(q, (x, y0 - 1.7, 0.))
    q.visible_glossy = False
    K.glow(1010, 236, 40, '#ffb870', .15)
    # her step: one worn stone, almost level with the pavement
    s = G('doorstone')
    s.box(x - .80, x + .80, D(229), y0 + .02, 0, .012, stone('#c8ae94', grime=.3, speck=.3))
    s.build()
    t = G('odettes things')
    for k, a in enumerate((984, 989.5, 1031.5, 1040)):
        ms.soup_tin(t, X(a), -.42 + .10 * (k % 2), 0, k + 2)
    cx = X(1050)                                                        # the can has been empty all along
    t.lathe([(.10, 0), (.105, .20), (.09, .22), (0, .21)], cx, -.36, 0, paint('#4a9a92', .4, .2, .3), 18)
    t.tube([(cx - .09, -.36, .05), (cx - .22, -.36, .22), (cx - .25, -.36, .25)], .018, paint('#4a9a92', .4, .2, .3), 8)
    t.tube([(cx + .09, -.36, .06), (cx + .19, -.36, .14), (cx + .14, -.36, .28), (cx, -.36, .27)], .012, paint('#4a9a92', .4, .2, .3), 7)
    su = X(958 if K.state in ('stand_a', 'stand_b') else 972)              # it makes room for the flower stand
    t.lathe([(0, 0), (.075, .0), (.085, .025), (.05, .015), (0, .015)], su, -.42, .0, flat('#5a90c0', .3), 18)      # a saucer for a cat of the street
    t.lathe([(0, .016), (.06, .016)], su, -.42, .0, flat('#fbf8f0', .3), 16)
    t.build()
    f.cornice(h=.34, proj=.26, teeth=True)
    f.plinth(.34)
    f.roof(1.7)
    f.done()
    g = G('roof12')
    chimney(g, 982, top, mat=f.mat, pots=2, smoke=True)
    z = Z(top, 1.5) + 1.1 + .09                                         # one pot in a cosy she knitted, with a bobble
    cz = X(982) + .175
    wl = cloth('#8a3a6a', '#e0a0c0', .045)
    g.lathe([(.125, .02), (.135, .14), (.13, .32), (.09, .42), (0, .46)], cz, 1.5, z, wl, 20)
    g.ball(cz, 1.5, z + .50, .06, flat('#f4d060', .9), 12)
    g.build()
    tail_cat(K, 1034, .10, f.z(top) + .02, '#4a4054', 'tail_no12')


# ================================================================================================= what moves far away, and in front
def far_cars(K):
    """two little lit cars: one climbs while the other sinks. They hang on the moved layer `hill`"""
    (x0, y0), (x1, y1) = [(a + HILL[0], b + HILL[1]) for a, b in uptown.TRACK]
    for i, (a, b) in enumerate((((x0, y0), (x1, y1)), ((x1, y1), (x0, y0)))):
        with grab() as o:
            g = G(f'farcar{i}')
            ms.far_car(g, X(a[0]), -.5, Z(a[1], -.5), .78, True)
            g.build()
        K.sprite(f'farcar{i}', 'drift', a[0], a[1], o, to=[b[0] - a[0], b[1] - a[1]], period=46, parallax=.26)


def front(K):
    with dice(K, 90):
        st.fg_plants(K, [(150, 394)], 2.3, name='tubs', parallax=1.3)
        st.fg_rail(K, [(520, 388)], 3.0, name='railing', parallax=1.25)
    for n, u in (('ball1', 930), ('ball2', 1380)):
        with grab() as o:
            ms.bay_trees(K, (u,), 408, h=.9)
        for q in o:
            q.scale = (2.1, 2.1, 2.1)
        K.front(n, [(u, 408)], o, parallax=1.25, dark=.42)
    with grab() as o:
        g = G('fg posts')
        for i in range(3):
            x, d = X(1690 + i * 40), D(392)
            g.lathe([(.14, 0), (.14, .05), (.05, .12), (.045, .95), (.08, 1.0), (.09, 1.08), (0, 1.16)], x, d, 0, ms.gilt(), 18)
            if i < 2:
                g.wire((x, d, .92), (X(1730 + i * 40), d, .92), .22, .03, cloth(ms.VELVET), 12)
        g.build()
    K.front('ropes', [(1690, 392)], o, parallax=1.25)


def stand(K, straight):
    """a flower stand with three legs before No. 12, one of them short: it leans towards the step, or it stands on a letter"""
    x, d = X(969), D(218.4)
    ir, r = paint('#2c6a5c', .4, .25, .3, under='#d8c8a8'), random.Random(8)
    g = G('flower stand')
    H, R_ = .66, .20
    g.lathe([(R_, H), (R_ + .015, H + .015), (R_, H + .035), (0, H + .035)], x, d, 0, ir, 22)
    for k, (dx, dy) in enumerate(((-.21, -.02), (.03, .16), (.21, -.06))):              # the right one is the short one
        z0 = .055 if k == 2 else 0.
        g.tube([(x + dx * .75, d + dy * .6, H), (x + dx * .55, d + dy * .5, H * .55), (x + dx, d + dy, .07), (x + dx * 1.18, d + dy * 1.1, z0 + .012)], .021, ir, 7)
    g.lathe([(.115, .30), (.125, .305), (.115, .31)], x, d, 0, ir, 18)
    p = pot()
    zp = H + .035
    g.lathe([(.095, 0), (.135, .17), (.15, .17), (.15, .215), (0, .20)], x, d, zp, p, 18)
    g.leaves(x, d, zp + .19, .19, .13, leaf('#3a7a4c', '#6aa860'), 60, .075)
    for i in range(17):                                                                  # violets
        a, q = r.uniform(0, 6.28), .18 * math.sqrt(r.random())
        fx, fy, fz = x + q * math.cos(a), d - .06 + q * math.sin(a) * .5, zp + .27 + r.uniform(0, .10)
        c = flat(('#7a3ad0', '#9a5af0', '#5a2ab0')[i % 3], .6)
        for t in range(5):
            g.ball(fx + .026 * math.cos(t * 1.257), fy - .01, fz + .026 * math.sin(t * 1.257), .021, c, 6)
        g.ball(fx, fy - .032, fz, .011, flat('#ffe070'), 6)
    if not straight:                                                                     # everything turns about the middle until the short leg finds the ground
        a, px, pz = math.radians(-8.5), x - .10, 0.
        ca, sa = math.cos(a), math.sin(a)
        g.v[:] = [(px + (q[0] - px) * ca - (q[2] - pz) * sa, q[1], max(.004, pz + (q[0] - px) * sa + (q[2] - pz) * ca)) for q in g.v]
    g.build()
    if straight:
        g = G('folded letter')
        lx, ld = x + .25, d - .08
        for k in range(3):                                                               # folded three times
            g.box(lx - .125, lx + .125, ld - .09, ld + .10, .002 + k * .019, .017 + k * .019, flat('#fffaf0' if k % 2 == 0 else '#e8dcc4', .8))
        g.box(lx - .10, lx - .03, ld - .094, ld - .09, .022, .038, flat('#c8342c'))
        g.build()


def build(K):
    L = level(K)
    ground(K, L)
    gate(K)
    bricks(K)
    passage(K, L)
    ten(K, L)
    with dice(K, 70):
        twelve(K)
    forty(K, L)
    with dice(K, 80):
        ms.station(K, 1560, 1760)
    far_cars(K)
    front(K)
    K.add_life('birds', y=[8, 40], rate=.05, tint='#c8d0f0')
    K.add_life('pigeons', x=664, y=233, count=4)
    K.add_ambient('leaves', 700, 90, w=80, h=60, rate=.25)
    if L >= 4:                                                          # last, so that nothing else in the picture changes with it
        with dice(K, 44):
            darned(K)
    if K.state in ('stand_a', 'stand_b'):
        with aside(73):
            stand(K, K.state == 'stand_b')
        for q in (K.anims, K.sprites):                                  # they belong to velvet4, which is on underneath: not a second time
            q[:] = [e for e in q if not e['name'].startswith(('metronome', 'whitewash'))]
