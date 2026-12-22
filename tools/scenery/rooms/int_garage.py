"""int_garage - Quinn Garage. A WORKSHOP THAT KNOWS TWO BROTHERS.

Picture: a brick box with one big western window. Under the ceiling a storage loft full of other people's things, left of the middle a
yellow car high on a red lift, on the right the light: steel panes above a roller door, the evening of Brickrow Lane in both.
Light: the low sun through the panes on the right, a cooler room around it, warm islands where somebody works (trouble lamp under
the car, lamp over the tool wall).

Stories on the walls
* Every tool hangs on its painted shape. One shape is empty and carries a name: ELI.
* NO SMOKING, says the enamel sign; THAT MEANS YOU, ELI, says the brush below it.
* The soapbox car on chains: number 2, NICO + ELI, summer of '79. It has never been taken down.
* Three lockers: MARA, ELI, NICO. Nico has been away for years.
* The car has been on the lift for a while: DO NOT LOWER. I MEAN IT. M.
* One old tyre at the bottom of the rack has a slit in it (the photocopies are in there)."""
import math
import random

from kit import art2d
from kit import inside as ins
from kit import shopfit as sf
from kit import street as st
from kit.arch import *
from scn import core, geo
from scn.all import *

FOOT = 196.
LOOK = dict(ins.LOOKS['warm'], exposure=1.20, sat=1.10, shadow_tint='#33407a', light_tint='#ffcc88')
PREVIEW = ['nico', 'mara', 'eli', 'rook', 'townb']
_RAID = 'stage==return_home'
STATES = dict(
    ransacked=dict(region=(282, 640, 108, 304), requires=_RAID),                   # the tools gone, lockers open, the door bent half up
    ransacked_shelves=dict(region=(0, 146, 112, 244), requires=_RAID),             # the same evening, the left corner: shelves swept clean
    eli_gone_a=dict(region=(276, 298, 138, 168), requires='boss_rook'),            # he is home
    partners=dict(region=(336, 466, 82, 166), requires='game_complete | act3_done'),   # QUINN & MERCER REPAIRS, and the wrench is back on its hook
)
RED, YEL, INK = '#c0302a', '#e0a838', '#241a24'
TW = (346, 456, 122, 161)                                                          # the tool wall


def raid(K, left=False):
    return K.state == ('ransacked_shelves' if left else 'ransacked')


def light(K):
    ins.light(K, 'warm', floor=.94, wall=.72, high=1.0, sky=1.25,
              pools=[(40, .7), (216, 1.0), (330, .55), (401, 1.15), (608, .8)])


def dice(K, n):
    """each corner has its own dice, so that a story state changes nothing outside its region"""
    K.rng.seed(n)


# ================================================================================================= the shell
D0 = (480, 578, 122)                                                               # the roller door: x from, to, top


def shell(K):
    dice(K, 1)
    r = ins.Room(K, wall=brick('#b09484', '#94786a', '#c4b4a4', whitewash=.55, grime=.75), dado='paint', dado_c='#3f6468', dado_y=161, rail='steel', rail_y=112, post='column', trim='#54464a', top=-44)
    r.window(529, 26, 146, 73, 'brickrow', style='steel', cols=7, rows=4, sill='bottle', name='west', beam=1.7)
    r.gallery(104, -140, 424, y0=38, depth=2.0, rail='iron', stuff=['crates', 'bike', 'moose', 'crates', 'chairs', 'boat', 'crates', 'dummy', 'wheel', 'trunk', 'trunk', 'crates', 'bike'], name='loft', power=190, back=wood('#86705e', .55, .6, .7, 1., 'z', .4))
    r.truss(16, 'steel', stuff=True)
    door(K, r)
    r.done()
    ins.floor(K, concrete('#a09894', .55, 3.2, .12), border=None, path=((86, 372), (150, 312), (300, 284), (520, 250), (560, 280)), wear=.10, wear_c='#d8c8b0')
    ins.doormat(K, words='WIPE. THANKS.')
    return r


def door(K, r):
    """the roller door: down, with a strip of panes; or bent half up by people who had no key"""
    x0, x1, z0, h = r.hole(D0[0], D0[1], D0[2], None)
    T, m, d = steel(), corrugated('#4f7a80', .12, .35, .8, 'z'), 0.
    g = G('roller')
    bent = raid(K)
    lift = lambda x: (.95 + .42 * (x - x0) / (x1 - x0) + .05 * math.sin((x - x0) * 5)) if bent else .04
    za, zb = h * .60, h * .76
    n = 12
    for s, a in ((-1, x0), (1, x1)):
        g.box(min(a, a - s * .10), max(a, a - s * .10), -.08, .16, 0, h, T)
        for k in range(6):                                                         # hazard marks at the jambs
            g.box(min(a, a - s * .10) - .004, max(a, a - s * .10) + .004, -.085, -.08, .16 + k * .22, .27 + k * .22, flat(YEL if k % 2 else INK, .6))
    z = .10
    while z < h - .02:
        t = min(z + .20, h)
        if not (z < zb and t > za):
            for i in range(n):
                a, b = x0 + .08 + (x1 - x0 - .16) * i / n, x0 + .08 + (x1 - x0 - .16) * (i + 1) / n
                o = (.10 * math.exp(-((i - 7) / 2.2) ** 2 - ((z - 1.55) / .35) ** 2)) if bent else 0.
                q = max(z, lift((a + b) / 2)) if bent else z
                if t - q > .03:
                    g.box(a, b, .06 + o, .10 + o, q + .006, t - .004, m)
                    if t - q > .15:
                        g.box(a, b, .045 + o, .06 + o, q + .05, t - .05, m)
        z = t
    lo, hi = .10 + math.floor((za - .10) / .20) * .20, .10 + math.ceil((zb - .10) / .20) * .20
    for a, b in ((lo, za - .05), (zb + .05, hi)):                                  # narrow slats above and below the panes
        if b - a > .01:
            g.box(x0 + .08, x1 - .08, .055, .10, a, b, m)
    for i in range(n):                                                             # the bar at its foot
        a, b = x0 + .08 + (x1 - x0 - .16) * i / n, x0 + .08 + (x1 - x0 - .16) * (i + 1) / n
        q = lift((a + b) / 2) if bent else .02
        g.box(a, b, .035, .11, q, q + .10, flat('#d8a830' if i % 2 else '#2a2228', .5))
    for i in range(6):
        e = x0 + .10 + i * (x1 - x0 - .2) / 5
        g.box(e - .04, e + .04, .045, .10, za - .02, zb + .02, T)
    g.box(x0, x1, .045, .10, za - .05, za, T)
    g.box(x0, x1, .045, .10, zb, zb + .05, T)
    xm = (x0 + x1) / 2
    for s in (-1, 1):
        g.box(xm + s * ((x1 - x0) / 2 + .06) - .05, xm + s * ((x1 - x0) / 2 + .06) + .05, -.30, 0, h - .05, h + .34, T)
    g.lathe([(.17, x0 - .06), (.17, x1 + .06)], 0, -.16, h + .16, m, 18, 'x')      # the drum
    for q in (0., .05):
        g.rod((x1 + .16 + q, -.18, h + .1), (x1 + .16 + q, -.12, .8), .009, T, 4)
    g.build()
    p = G('pane noink flat')
    p.quad(x0 + .1, x1 - .1, za, zb, .08, glass(refl=.05, dirt=.25))
    p.build()
    ins.view('brickrow', x0, x1, za, zb, 1.2, horizon=SY(za, 0) + 5)
    if bent:
        ins.view('brickrow', x0, x1, .02, 1.52, 1.0, horizon=SY(.42, 0))
        q = G('outside')
        q.quadz(x0, x1, .0, 1.0, .012, flat('#7a6460', .9))
        q.build()
        q = G('boxes outside')                                                     # what they have not carried off yet
        for u, w, y, z, h_ in ((490, .74, .34, 0, .52), (493, .56, .38, .52, .36), (513, .60, .30, 0, .40)):
            q.box(X(u) - w / 2, X(u) + w / 2, y, y + .4, z + .012, z + h_, flat('#b0855a', .9))
            q.box(X(u) - .04, X(u) + .04, y - .006, y, z + .012, z + h_, flat('#d8c090', .7))
        q.build()
        geo.card(art2d.label('GARAGE FILES', '#e8dcc0', INK, 'PermanentMarker-Regular.ttf', w=220, h=60, border=False), X(490), .32, .52, .16, y=.33, name='card sharp')
        geo.light('AREA', (xm, .5, .7), 34, '#ffa860', 2.6, (math.radians(100), 0, 0), .8)
        for k, (u, h_) in enumerate(((512, .42), (524, .32))):                     # crowbar marks
            sf._pic(art2d.stain(2 + k, 'drip'), X(u), h_ + 1.6, .5, .6, y=-.02, rough=.9)
        geo.card(art2d.stain(3, 'drip'), X(540), h + .30, 2.6, .8, y=-.36, fade=.25, name='card noink flat')
    else:
        passing(K, x0, x1, za)
        geo.text('HONK TWICE', xm, .82, .30, flat('#e8d8b0', .7), 'BebasNeue-Regular.ttf', y=.038, ext=.004, name='text sharp')
        geo.card(sf._note('THEN WAIT', '#f0dc9a', '#2a2436', w=200, h=52), xm + .1, .46, .92, .24, y=.03, rot=-.03, name='card sharp')


def passing(K, x0, x1, za):
    """now and then somebody drives home along Brickrow Lane: a car behind the strip of panes"""
    n, cars = 10, []
    for i in range(1, n):
        with grab() as o:
            g = G('passing car noink')
            x, z, c = x1 + .9 - (x1 - x0 + 1.8) * i / n, za - .12, flat('#8a3a50', .5)
            g.slab([(x - .80, z), (x + .80, z), (x + .80, z + .24), (x + .46, z + .28), (x + .28, z + .48), (x - .30, z + .48), (x - .52, z + .28), (x - .80, z + .24)], .66, .72, c)
            g.slab([(x - .40, z + .28), (x + .36, z + .28), (x + .22, z + .44), (x - .26, z + .44)], .65, .66, flat('#e8c890', .4))
            g.lathe([(0, -.02), (.07, 0)], x - .76, .65, z + .17, emit('#fff0c0', 14, 4), 10, 'y')
            g.build()
        cars.append(o)

    def pose(i):
        for k, o in enumerate(cars):
            for q in o:
                q.hide_render = k != i - 1
    y0, y1 = SY(za + .50, 0), SY(za - .06, 0)
    K.anim('passing', (D0[0] + 2, D0[1] - 2, y0 - 2, y1), n, 11, pose, wait=[5, 13])


# ================================================================================================= left: shelves, tyres, the lift
def swept_shelves(K, u0, u1):
    """what is left of the shelves"""
    r, g, m = random.Random(8), G('swept shelves'), metal('#5a6a74', .5, .3, .6, .4)
    x0, x1 = X(u0), X(u1)
    for x in (x0, x1 - .05):
        for y in (-.50, -.08):
            g.box(x, x + .05, y, y + .05, 0, 2.12, m)
    for i, z in enumerate((.18, .72, 1.26, 1.80)):
        t = -.22 if i == 2 else 0.                                                 # one board has come off its hook
        g.slab([(x0, z - .02), (x1, z - .02 + t), (x1, z + .02 + t), (x0, z + .02)], -.52, -.04, m)
    g.box(x0 + .5, x0 + .95, -.42, -.12, .20, .48, flat('#b08a58', .9))
    g.box(x0 + 1.2, x0 + 1.5, -.40, -.16, .74, .92, flat('#c84a3a', .6))
    for i in range(9):                                                             # small stuff under it
        x, y = x0 + r.uniform(-.1, 2.4), r.uniform(-1.0, -.62)
        g.box(x, x + r.uniform(.08, .26), y, y + .2, 0, r.uniform(.05, .16), flat(r.choice(['#b08a58', '#a87c4c', '#d8d0c0', '#4a7a98', '#c84a3a']), .9))
    g.slab([(x0 + .3, .02), (x0 + 1.0, .02), (x0 + 1.12, .42), (x0 + .22, .42)], -.98, -.60, flat('#b48c5a', .9))
    g.build()


def left(K):
    dice(K, 2)
    if raid(K, True):
        swept_shelves(K, 10, 66)
    else:
        sf.parts_shelves(K, 10, 66, seed=4)
    dice(K, 3)
    sf.tyre_rack(K, 76, 138)
    if raid(K, True):                                                              # they took two tyres down, looked at them and left them
        g = G('tyres down')
        for x, y in ((X(122), -1.0), (X(88), -1.25)):
            g.lathe([(.16, .02), (.18, 0), (.29, .01), (.31, .06), (.31, .13), (.29, .18), (.18, .19), (.16, .17), (.16, .02)], x, y, .01, rubber(), 24)
        g.build()
    dice(K, 4)
    sf.hubcaps(K, 76, 136, 117, 140, n=4)
    lift(K)


def lift(K):
    dice(K, 5)
    with grab() as o:
        sf.car_lift(K, 214, 219, 1.32, c='#e0a838', work=RED, who=None, power=46, name='lift')
    K.flicker('trouble', (158, 234, 150, 236), o, 'buzz', every=[9, 21])               # the lamp under the car has a loose contact
    # a card on the post
    x, z, y = X(266), 1.18, D(219) - .16
    geo.card(sf._note("DO NOT|LOWER.|I MEAN IT.|- M.", '#f4efe0', '#9a1c24', w=120, h=140), x, z, .44, .50, y=y, rot=.05, name='card sharp')
    # creeper board with a pair of shoes left on it, a socket set, a rag
    g = G('creeper')
    d = D(226)
    x = X(176)
    g.box(x - .55, x + .55, d - .2, d + .24, .07, .12, wood('#b06a3a', rough=.4))
    g.box(x - .55, x - .28, d - .2, d + .24, .12, .18, cloth('#8a2c30'))
    for a in (-.45, .45):
        for b in (-.14, .18):
            g.ball(x + a, d + b, .035, .035, rubber(), 8)
    g.build()


# ================================================================================================= the middle: sign, soapbox car, hoist, tool wall
def soapbox(K, u, y):
    """what two boys built out of a door and a pram, hung from the loft: number 2, NICO + ELI"""
    x, z, d = X(u), Z(y, -.75), -.75
    g = G('soapbox car')
    c, w = paint('#3a78a8', .4, .4, .4, under='#a87848'), wood('#b88850', rough=.6)
    g.slab([(x - 1.10, z + .02), (x + .95, z), (x + 1.20, z + .10), (x + 1.05, z + .24), (x + .28, z + .30), (x + .16, z + .22), (x - .42, z + .22), (x - .52, z + .56), (x - .78, z + .60), (x - 1.10, z + .30)], d - .24, d + .24, c)
    g.slab([(x - 1.10, z + .02), (x + 1.02, z + .005), (x + 1.02, z + .035), (x - 1.10, z + .05)], d - .256, d - .24, flat('#f0e2c0', .6))
    g.box(x - .40, x + .16, d - .20, d + .20, z + .20, z + .235, w)
    for q, rr in ((-.78, .25), (.82, .21)):
        for s in (-.30, .30):
            sf._tyre(g, x + q, d + s, z, rr, .07, 'y', rim=flat('#d8d0c0', .5))
        g.rod((x + q, d - .34, z), (x + q, d + .34, z), .022, steel(), 6)
    g.tube([(x + .62, d - .02, z + .25), (x + .30, d, z + .42), (x - .10, d + .02, z + .34)], .012, flat('#e0d0a8', .9), 5)      # the rope they steered with
    for q in (-.70, .78):
        for s in (-.2, .2):
            g.rod((x + q, d + s, z + .28), (x + q * .94, d + s, z + 2.4), .012, iron(), 5)
    g.build()
    geo.card(art2d.label('2', '#f4efe4', RED, 'AlfaSlabOne-Regular.ttf', w=100, h=100, border=False), x - .78, z + .33, .24, .24, y=d - .262, name='card sharp')
    geo.card(art2d.label('NICO + ELI', '#f0e2c0', '#8a2420', 'PermanentMarker-Regular.ttf', w=300, h=60, border=False), x + .16, z + .13, 1.15, .23, y=d - .262, glow=.12, name='card sharp')
    geo.light('AREA', (x, d - 1.1, z + 1.0), 26, '#ffe0b0', 1.6, (math.radians(38), 0, 0), .4)


def sign(K):
    """over the tool wall: what the place is called"""
    x0, x1, z = X(TW[0]), X(TW[1]), Z(96, -.30)
    xm = (x0 + x1) / 2
    g = G('garage sign')
    if K.state == 'partners':
        g.box(x0 - .16, x1 + .16, -.34, -.23, z - .44, z + .44, wood('#5a3420', along='x', rough=.4))
        g.box(x0 - .10, x1 + .10, -.355, -.34, z - .38, z + .38, paint('#1f5a58', .35, .02, .05, coat=.5))
        g.box(x0 - .05, x1 + .05, -.36, -.35, z - .33, z - .31, flat('#f0c860', .4))
        g.box(x0 - .05, x1 + .05, -.36, -.35, z + .31, z + .33, flat('#f0c860', .4))
        g.build()
        geo.text('QUINN & MERCER', xm, z + .11, .34, flat('#ffe8b0', .5), 'AlfaSlabOne-Regular.ttf', y=-.37, ext=.012, width=3.7, name='text sharp')
        geo.text('R E P A I R S', xm, z - .20, .24, flat('#ffd890', .5), 'BebasNeue-Regular.ttf', y=-.37, ext=.01, name='text sharp')
        for s in (-1, 1):                                                          # a gooseneck at each end: the sign is meant to be seen
            q = G('sign lamp')
            gooseneck(q, xm + s * 1.1, -.24, z + .62, power=26)
            q.build()
    else:
        g.box(x0 + .30, x1 - .30, -.32, -.23, z - .30, z + .30, paint('#7a2a2a', .5, .55, .7, under='#8a6a4c'))
        g.build()
        geo.text('QUINN GARAGE', xm, z + .05, .28, flat('#e8d4a4', .7), 'AlfaSlabOne-Regular.ttf', y=-.33, ext=.008, width=3.0, name='text sharp')
        geo.card(art2d.label('SINCE 1951', '#7a2a2a', '#f0dcae', w=260, h=52, border=False), xm, z - .19, 1.1, .20, y=-.328, name='card sharp')


def tools(K):
    u0, u1, y0, y1 = TW
    x0, x1, z0, z1 = X(u0), X(u1), Z(y1), Z(y0)
    w, h, seed = round(x1 - x0, 3), round(z1 - z0, 3), 3
    if raid(K):                                                                    # nothing but painted shapes
        g = G('tool wall')
        g.box(x0 - .05, x1 + .05, -.05, 0, z0 - .05, z1 + .05, wood('#8a6040', along='x'))
        g.build()
        sf._pic(sf._tool_board(w, h, seed, 'big', '#e0cda0', '#b02a28'), (x0 + x1) / 2, (z0 + z1) / 2, w, h, y=-.054, rough=.8)
    else:
        sf.tool_wall(K, *TW, seed=seed)
    if K.state == 'partners':                                                      # Eli's wrench: polished, with a bow
        n, a, b = next(p for p in sf._tool_plan(w, h, seed, 'big') if p[0] == 'big')
        x, z, g, m = x0 + a, z0 + b, G('the wrench'), flat('#ffd24a', .35)
        for s in sf.TOOLS['big'][2]:
            if s[0] == 'bar':
                L = math.hypot(s[3] - s[1], s[4] - s[2])
                nx, nz = -(s[4] - s[2]) / L * s[5] / 2, (s[3] - s[1]) / L * s[5] / 2
                q = [(x + s[1] - nx, z + s[2] - nz), (x + s[3] - nx, z + s[4] - nz), (x + s[3] + nx, z + s[4] + nz), (x + s[1] + nx, z + s[2] + nz)]
            elif s[0] == 'poly':
                q = [(x + p, z + o) for p, o in s[1]]
            else:
                t = s[4] if s[0] == 'ring' else s[3]
                q = [(x + s[1] + t * math.cos(2 * math.pi * i / 14), z + s[2] + t * math.sin(2 * math.pi * i / 14)) for i in range(14)]
            if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) < 0:
                q = q[::-1]
            g.slab(q, -.125, -.100, m)
        for s in (-1, 1):
            g.poly([(x, -.135, z + .02), (x + s * .09, -.135, z + .07), (x + s * .09, -.135, z - .03)], flat(RED, .5))
        g.build()


def drawers(K, u, open_=False):
    """the red tool chest on wheels"""
    g, x, c = G('tool chest'), X(u), paint(RED, .3, .25, .4, coat=.4)
    y0, y1 = -.60, -.10
    g.box(x - .48, x + .48, y0, y1, .12, 1.12, c)
    g.box(x - .50, x + .50, y0 - .02, y1, 1.12, 1.15, rubber())
    zs = (.16, .40, .58, .74, .88, 1.00, 1.10)
    for i in range(6):
        o = (0, .30, 0, .22, .36, .12)[i] if open_ else 0.
        g.box(x - .44, x + .44, y0 - .02 - o, y0 + .02, zs[i] + .01, zs[i + 1] - .015, c)
        g.box(x - .36, x + .36, y0 - .045 - o, y0 - .02 - o, zs[i + 1] - .045, zs[i + 1] - .025, chrome())
        if o:
            g.box(x - .41, x + .41, y0 + .01 - o, y0 - .02, zs[i] + .03, zs[i] + .035, flat('#2a1c24'))
    for s in (-1, 1):
        g.lathe([(0, -.03), (.06, -.03), (.06, .03), (0, .03)], x + s * .38, y0 + .06, .06, rubber(), 12, 'x')
    if not open_:
        g.lathe([(.05, 0), (.05, .11), (.042, .11), (0, .03)], x + .28, -.36, 1.15, flat('#f4efe4', .3), 12)     # two mugs, one of them dusty
        g.lathe([(.05, 0), (.05, .11), (.042, .11), (0, .03)], x + .14, -.32, 1.15, flat('#7ab0a8', .3), 12)
    g.build()


def middle(K):
    bad = raid(K)
    dice(K, 6)
    sign(K)
    soapbox(K, 306, 88)
    dice(K, 7)
    sf.engine_hoist(K, 316, 222, 1.80, c='#3a6e98', engine='#d8702c', name='engine')
    tools(K)
    # enamel sign with an addition
    q = (.10 if bad else 0.)
    geo.card(art2d.label('NO SMOKING', '#f4efe4', RED, w=300, h=90), X(309), Z(125), 1.62, .48, y=-.03, rot=q, name='card sharp')
    geo.card(sf._note('THAT MEANS YOU, ELI', '#e0cfa8', '#1e2a4a', w=300, h=64), X(311), Z(138.5), 1.48, .30, y=-.026, rot=-.03 + q, name='card sharp')
    if K.state not in ('eli_gone_a', 'partners'):
        geo.card(art2d.poster('missing'), X(287), Z(153), .42, .58, y=-.016, rot=-.03, fade=.08, name='card sharp')
    else:
        geo.card(sf._note('FOUND.', '#f0dc6a', '#1e5a3c', w=120, h=60), X(287), Z(153), .42, .22, y=-.02, rot=.08, name='card sharp')
    sf.photo(K, 316, 154, .70, .50, who=(('nico', 'victory', 1, False), ('eli', 'victory', 0, True)), tone=None, bg='#c8a068', words="SUMMER '79", rot=.12 if bad else -.03)
    drawers(K, 356, bad)
    dice(K, 8)
    sf.compressor(K, 446)


# ================================================================================================= right: lockers, the clock, the calendar
def right(K):
    bad = raid(K)
    dice(K, 9)
    if bad:
        locker(K, 594, 'MARA', '#4a7a8a', 'empty')
        locker(K, 608, 'ELI', '#4a7a8a', 'empty')
    else:
        locker(K, 594, 'MARA', '#4a7a8a', 'shut')
        locker(K, 608, 'ELI', '#4a7a8a', 'ajar')
    locker(K, 622, 'NICO', '#4a7a8a', 'shut')
    dice(K, 10)
    sf.tractor_calendar(K, 598, 129, .44)
    ins.clock(K, 622, 125, .25, (6, 40), 'station', label='SLOW' , name='clock')
    ins.extinguisher(K, 469, 168, sign=False)


def locker(K, u, name, c, how):
    """tall steel locker with a name on tape; how = shut, ajar (a sleeve hangs out) or empty (somebody has been through it)"""
    g, x, m, w, h, y = G('locker'), X(u), paint(c, .4, .4, .6, under='#8a7a70'), .24, 1.42, -.46
    g.box(x - w, x + w, y + .03, -.03, 0, h, m)
    g.quad(x - w + .03, x + w - .03, .10, h - .05, y + .026, flat('#1c1822', .9))
    if how != 'shut':
        g.box(x - w + .04, x + w - .04, y + .02, y + .10, h - .34, h - .32, m)
    if how == 'empty':                                                             # the door has swung out towards us
        g.box(x - w - .02, x - w + .012, y - .40, y + .03, .08, h - .03, m)
        g.box(x - .10, x + .14, y - .02, y + .05, .10, .20, flat('#c8b898', .9))
        geo.card(art2d.label(name, '#f4efe4', INK, 'PermanentMarker-Regular.ttf', w=160, h=56, border=False), x, h - .17, .30, .11, y=y - .002, name='card sharp')
    else:
        o = .05 if how == 'ajar' else 0.
        g.box(x - w + .015 + o, x + w - .015, y, y + .03, .08, h - .03, m)
        for i in range(4):
            g.box(x - .12 + o, x + .12, y - .006, y, h - .46 - i * .05, h - .435 - i * .05, flat('#22303a'))
        g.box(x + w - .08, x + w - .05, y - .03, y, .62, .80, chrome())
        geo.card(art2d.label(name, '#f4efe4', INK, 'PermanentMarker-Regular.ttf', w=160, h=56, border=False), x + .02, h - .22, .36, .15, y=y - .008, rot=.04, name='card sharp')
        if how == 'ajar':
            g.slab([(x - w + .01, .55), (x - w + .10, .55), (x - w + .09, 1.0), (x - w + .02, .98)], y - .06, y - .01, cloth('#c84a3a'))
    if name == 'NICO':                                                             # dust, a padlock, and a sticker of the ball club
        g.box(x + w - .10, x + w - .03, y - .05, y - .01, .56, .64, sf._bra())
        geo.card(art2d.label('7', '#e8c24a', INK, 'AlfaSlabOne-Regular.ttf', w=80, h=80, border=False), x - .06, .60, .17, .17, y=y - .008, rot=-.2, name='card sharp')
    g.build()


# ================================================================================================= lamps, ground, foreground
def overhead(K):
    dice(K, 11)
    ins.pendant(K, 150, 108, d=-1.5, style='enamel', c='#2f6a5c', name='lamp_a', power=70)
    ins.pendant(K, 466, 108, d=-1.2, style='enamel', c='#2f6a5c', name='lamp_b', power=85)
    ins.tubelight(K, 300, 114, d=-1.4, w=1.2, power=60, name=None)                                 # still: its light reaches into three story states


def ground(K):
    dice(K, 12)
    g = G('bay lines noink flat')
    for u in (150, 276, 474, 586):                                                 # worn yellow lines of two bays
        a, b = D(238), D(300)
        x = X(u)
        g.poly([(x - .05, a, .004), (x + .05, a, .004), (x + .05 - .1, b, .004), (x - .05 - .1, b, .004)][::-1], flat('#a48e68', .9))
    g.build()
    for u, y, w, h, i in ((214, 236, 60, 9, 1), (316, 231, 30, 6, 2), (520, 262, 54, 11, 3), (420, 318, 46, 9, 0), (120, 292, 34, 7, 2)):
        geo.floor_card(art2d.splat(i, '#5a4c50'), X(u), D(y), X(w), D(y - h / 2) - D(y + h / 2), .004, rough=.3, fade=.45, name='splat noink flat')
    if raid(K):
        r = random.Random(21)
        for i in range(13):                                                        # papers and boot prints on their way to the door
            u, y = r.uniform(300, 600), r.uniform(226, 292)
            geo.floor_card(sf._note(r.choice(('BILL|......|......', 'TOW|.....|....', 'PAID|....')), '#d8d0bc', '#6a6068', w=90, h=120), X(u), D(y), .42, .95, .006, skew=r.uniform(-.5, .5), fade=.1, name='paper floor flat')
        g = G('boots noink flat')
        for i in range(16):
            t = i / 15
            u, y = 340 + 190 * t, 272 - 34 * t + (5 if i % 2 else -5)
            x, d = X(u), D(y)
            g.poly([(x + .17 * math.cos(k * .628), d + .16 * math.sin(k * .628), .007) for k in range(10)], flat('#6a5c5c', .9))
            g.poly([(x - .26 + .08 * math.cos(k * .628), d + .13 * math.sin(k * .628), .007) for k in range(10)], flat('#6a5c5c', .9))
        g.build()


def front(K):
    with grab() as o:                                                              # a chain hoist nobody has put away
        g = G('fg hook')
        x, d = X(330), D(352)
        z = Z(30, d)
        q = 1.9
        for k in range(9):
            g.ring(x, 0, z + .58 + k * .21, .055, .10, d - .02, d + .02, steel(), 10)
        g.box(x - .13 * q, x + .13 * q, d - .12, d + .12, z + .04 * q, z + .28 * q, paint(YEL, .4, .4, .5))
        g.tube([(x + a * q, d, z + b * q) for a, b in ((0, .04), (0, -.06), (.11, -.16), (.04, -.28), (-.10, -.24), (-.12, -.14))], .055, steel(), 8)
        g.build()
    K.front('hook', [(330, 30)], o, parallax=1.15, fade=False)
    with grab() as o:
        g = G('fg tyres')
        x, d = X(604), D(394)
        for k in range(6):
            g.lathe([(.22, 0), (.42, .01), (.46, .06), (.46, .18), (.42, .24), (.22, .25)], x + (.03, -.04, .02, .06, -.02, .03)[k], d, k * .25, rubber(), 26)
        g.lathe([(.05, 0), (.20, .02), (.24, .20), (.225, .20), (.04, .03)], x, d, 1.50, galv(), 18)
        g.build()
    K.front('tyres', [(604, 394)], o, parallax=1.2)


def beyond(K):
    """past the end walls, for very wide screens"""
    dice(K, 13)
    sf.tyre_rack(K, -84, -22, tiers=(('NEW', '38.00'), ('SOLD', ''), ('SWANS', '9.00')), slit=False)
    ins.stack(K, -98, None, 3)
    sf.parts_shelves(K, 662, 726, seed=9)


def build(K):
    beyond(K)
    shell(K)
    left(K)
    middle(K)
    right(K)
    overhead(K)
    ground(K)
    front(K)
    K.glow(214, 186, 44, '#ffc070', .14)
    K.glow(401, 140, 60, '#ffcf90', .12)
    K.glow(529, 60, 96, '#ffb070', .18)
    K.glow(529, 200, 60, '#ffb070', .12)
    K.add_ambient('dust_motes', 460, 60, w=140, h=170)
    K.add_ambient('smoke', 540, 150, rate=1.2, requires=_RAID)
    if K.state:                                             # what has a condition of its own is noted down once, with the empty picture: make.py would add it again for every state
        for q in (K.glows, K.ambient):
            q[:] = [e for e in q if 'requires' not in e and 'unless' not in e]
