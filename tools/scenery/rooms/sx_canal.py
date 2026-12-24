"""Canal Low Level: a station whose lamps burn under water and throw their light up at the ceiling.

PICTURE  Two dry stone ends like the sides of a stage, and between them a long green hall that stands six feet deep in the canal. A maroon mail car goes down in it like a ship, bow under,
         stern up, a yellow lamp burning dry in her open door. In the east an arch into the ticket hall: what is bright in it is below the surface. People stand on a deck of planks on barrels.
LIGHT    From below, turquoise and gold: eight globes of milk glass still burn on the bottom, unseen soft lamps under the surface push their light up walls, car and vault, and a net of
         ripples creeps over the vault. Only the door of the car and the signal may compete. The signal rests until a script lights it: rope_red, rope_amber, rope_green, signal_red ...
STORIES  S1 three pairs of uniform shoes on the dry step, the socks folded inside. S2 a front door No. 14 with its chain on, bolted into the wall as a patch, and a peephole into the canal.
         S3 a bathtub, bottom out, with its two taps: COLD and COLD. S4 four leaks fall into four buckets of four sizes: the first bar of Walk Me West. S5 a rope with seven knots holds the
         car. S6 the feet of a duck cross the deck glass in the vault. S7 nine bicycles in order of arrival; the newest is still dripping. S8 the timetable under water: DELAYS DUE TO
         WEATHER. S9 the high-water marks; the lowest: 1939, HIGH ENOUGH. S10 a shoe drifts by, and a good minute later the other one. And: leak No. 9 is called RUDY, a crab rides in the
         last window, a fish minds the ticket window, a pike stands under the front water, one plank of the deck was once a shop sign (HSIF).
STATES   lit (sx_canal_open): Miss Reed's window is yellow and somebody pours tea in it, the green cactus blooms, the chandelier burns, four more lamps under water.
         mail_out (all twelve letters found): the shelves of the car are wiped, the cap is gone, the lamp stays on. day (sx_day): paper boats with candles, each named after a ship."""
import contextlib
import random

from district.sea_line import hour
from kit import art2d
from kit import deep
from kit import street as st
from kit import under as ul
from kit import water as wt
from kit.arch import *
from scn import geo, rig
from scn.all import *
from scn.shade import Sh, cached
import bpy
from mathutils import Matrix

DISTRICT = 'sea_line'
PREVIEW = ['nico', 'moles_brawler', 'tess', 'moles_heavy', 'towna', 'grays_brawler']
LOOK, META, LIGHTMAP = hour('sx_canal')
STATES = dict(
    lit=dict(region=(960, 1490, 60, 232), requires='sx_canal_open'),
    mail_out=dict(region=(690, 770, 122, 200), requires='ah:found>=4095'),
    day=dict(region=(250, 470, 186, 232), requires='sx_day'))
WL, WD, HD = -.35, 4.3, 6.3                 # the level of the water; how deep the wall stands behind the wall line, and the back wall of the ticket hall
W0, W1 = 246, 1500                          # the water hall between its two stone ends
SD = .9                                     # depth of the stone ends (foot line y 206)
DK0, DK1 = 232, 330                         # the deck
TURQ, GOLD, DOOR, FAN = deep.TURQ, deep.GOLD, '#ffc060', '#ffb450'
MARK, FED, BEB = 'PermanentMarker', 'Federo', 'BebasNeue'
ENAMEL = '#123c34'
SIG = dict(red=(1044, '#ff4a34', '#5a1a18'), amber=(1080, '#ffb028', '#5a3c14'), green=(1116, '#4af08a', '#164a30'))
SH = ul.Shell(WD, Z(104, WD), 6.2, None, -3., -36)
LAMPS = [(340, 212, 4.0), (640, 219, 2.2), (872, 219, 2.2), (1262, 184, 6.1), (1326, 184, 6.1), (1414, 184, 6.1), (1474, 184, 6.1)]
LAMPS_LIT = [(1212, 210, 4.0), (1294, 188, 6.1), (1356, 214, 5.9), (1444, 188, 6.1)]


# ================================================================================================= helpers
@contextlib.contextmanager
def own(K, seed):
    """a part with its own dice, so that everything after it comes out the same whether it is built or not"""
    s = K.rng.getstate()
    K.rng.seed(seed)
    try:
        yield
    finally:
        K.rng.setstate(s)


def lamp(kind, loc, power, color, size=.1, at=None, gloss=False, **k):
    o = geo.light(kind, loc, power, color, size, **k)
    if at:
        geo.aim(o, at)
    o.visible_glossy = gloss
    o.visible_camera = False
    return o


def glowmat(c, k, name='g'):
    return _glow(c, k)


@cached
def _glow(c, k):
    """adds its light to what lies behind it, strongest in the middle of the card (UV)"""
    s = Sh('halo')
    p = s.xyz(s.n('ShaderNodeUVMap').outputs[0])
    r = s.ma('SQRT', s.add(s.ma('POWER', s.sub(p[0], .5), 2.), s.ma('POWER', s.sub(p[1], .5), 2.)))
    v = s.ma('POWER', s.smooth(r, .5, 0.), 1.6)
    em, ad = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': s.mul(v, k)}), s.n('ShaderNodeAddShader')
    s.t.links.new(s.n('ShaderNodeBsdfTransparent').outputs[0], ad.inputs[0])
    s.t.links.new(em.outputs[0], ad.inputs[1])
    s.t.links.new(ad.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


@cached
def _veil(c, k):
    """the same as a real film of colour (has an alpha of its own): for stills that are cut out of the room"""
    s = Sh('veil')
    p = s.xyz(s.n('ShaderNodeUVMap').outputs[0])
    r = s.ma('SQRT', s.add(s.ma('POWER', s.sub(p[0], .5), 2.), s.ma('POWER', s.sub(p[1], .5), 2.)))
    v = s.mul(s.ma('POWER', s.smooth(r, .5, 0.), 1.6), k)
    em, mx = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': 1.1}), s.n('ShaderNodeMixShader')
    s.set(mx.inputs[0], v)
    s.t.links.new(s.n('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1])
    s.t.links.new(em.outputs[0], mx.inputs[2])
    s.t.links.new(mx.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


def uvquad(pts, mat, name='halo noink flat'):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [(0, 1, 2, 3)])
    geo._uv(me, False)
    me.materials.append(mat)
    o = geo.link(bpy.data.objects.new(name, me))
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def halo(u, y, d, w, h, c, k, still=False):
    """soft light in the air round a lamp; w, h in units"""
    x, z, a, b = X(u), Z(y, d), X(w / 2), X(h / 2)
    return uvquad([(x - a, d, z - b), (x + a, d, z - b), (x + a, d, z + b), (x - a, d, z + b)], (_veil if still else _glow)(c, k))


def flatglow(u, y, w, h, z, c, k, still=False):
    """the same lying on the water or on the deck"""
    return uvquad([(X(u - w / 2), D(y + h / 2, z), z), (X(u + w / 2), D(y + h / 2, z), z), (X(u + w / 2), D(y - h / 2, z), z), (X(u - w / 2), D(y - h / 2, z), z)], (_veil if still else _glow)(c, k))


@ul.drawn
def enamel(lines, w, h, bg=ENAMEL, fg='#f4eed8', rule='#c8a050', font=FED, chips=.25, seed=0):
    """white capitals on bottle green with a thin gold rule: the signs of the line. w, h in units"""
    q = 8
    p = ul.Pen(int(w * q), int(h * q), bg)
    p.rect(q * .7, q * .7, w * q - q * .7, h * q - q * .7, None, 3, rule, q * .35)
    k = (h * q - q * 2.6) / len(lines)
    for i, t in enumerate(lines):
        p.text(t, font, k * 1.04, w * q / 2, q * 1.3 + k * (i + .5), fg, w * q - q * 4)
    return ul._enamel(p.done(), ul._seed(tuple(lines), seed), chips)


@ul.drawn
def paper(lines, w, h, bg='#efe6cc', fg='#b8322c', font=MARK, k=1., edge=None):
    """a card somebody has written on"""
    q = 8
    p = ul.Pen(int(w * q), int(h * q), bg)
    if edge:
        p.rect(q * .5, q * .5, w * q - q * .5, h * q - q * .5, None, 2, edge, q * .3)
    e = (h * q - q * 1.2) / len(lines)
    for i, t in enumerate(lines):
        p.text(t, font, e * k, w * q / 2, q * .6 + e * (i + .5), fg, w * q - q * 1.8)
    return p.done()


@ul.drawn
def bare(lines, w, h, fg='#f4eed8', font=BEB, k=1.1):
    """letters painted straight on the thing"""
    q = 8
    p = ul.Pen(int(w * q), int(h * q), (0, 0, 0, 0))
    e = h * q / len(lines)
    for i, t in enumerate(lines):
        p.text(t, font, e * k * .92, w * q / 2, e * (i + .5), fg, w * q * .98)
    return p.done()


def hang(path, u, y, w, h, d, glow=.12, rot=0., name='sign sharp', rough=.5):
    """a picture w x h units, its middle at (u, y), on an upright face at depth d"""
    return geo.card(path, X(u), Z(y, d), X(w), X(h) / CT, y=d, glow=glow, rot=rot, rough=rough, name=name)


def tilt(objs, ang, u, z):
    """turns finished things in the plane of the picture round the point (u, z): the east end goes up"""
    M = Matrix.Translation((X(u), 0, z)) @ Matrix.Rotation(-ang, 4, 'Y') @ Matrix.Translation((-X(u), 0, -z))
    for o in objs:
        o.matrix_basis = M @ o.matrix_basis
    return M


# ================================================================================================= light
def light(K):
    rig.sky('#1a3a36', '#2a5450', '#4ab0a0', .34)
    n = 3
    for i in range(n):                                                       # one weak wide light from the front: nobody stands in the black
        lamp('AREA', (X(K.W) * (i + .5) / n, -17., 13.), 720, '#e8e4d4', X(K.W) / n * 1.15, size_y=5., at=(X(K.W) * (i + .5) / n, -3., .4))
    for u, p in ((330, 105), (480, 60), (640, 120), (800, 80), (960, 50), (1110, 60), (1215, 90)):
        lamp('AREA', (X(u), .9, WL - .06), p, TURQ, X(130), rot=(math.pi, 0, 0), size_y=4.2)          # the water itself, seen from the ceiling
    for u, p in ((1290, 150), (1430, 150)):
        lamp('AREA', (X(u), 4.6, WL - .06), p, '#c8f0c0', X(120), rot=(math.pi, 0, 0), size_y=2.6)
    for u, p, c in ((340, 1500, FAN), (640, 1700, FAN), (872, 1300, FAN), (1206, 1100, FAN), (1330, 1300, FAN), (1420, 1300, FAN), (100, 220, '#a8e8cc'), (1580, 220, '#a8e8cc')):
        lamp('SPOT', (X(u), .4, WL - .02), p, c, .5, at=(X(u), .9, 7.), spot=66)              # and every lamp its own fan of gold on the vault
    for u in (110, 1560):                                                    # the dry ends live on what comes over from the water
        lamp('SPOT', (X(u), -11., .5), 900, '#a8e4cc', 1.2, at=(X(u), .9, 3.4), spot=62)
        lamp('SPOT', (X(u + (60 if u < 800 else -60)), -5., .3), 260, GOLD, .8, at=(X(u + (50 if u < 800 else -50)), .9, 3.4), spot=60)


# ================================================================================================= the hall
@cached
def drowned(c='#4e8a7c', c2='#2c5a50', deepc='#2f8474', w=.21, h=.105, vary=.16, band=True, seed=0.):
    """glazed tiles that go on under water: there they sway, turn green and wear a little weed; along the water a dark line, and above it the salt of forty-nine years"""
    s = Sh('drowned')
    x, _, z = deep.warp(s, WL)
    uv = s.vec(s.add(x, seed), z)
    r, j = s.bricks(uv, w, h, .0068, .5, .1)
    base = lin(c)
    col = s.mix(r, [q * (1 - vary) for q in base], [min(1, q * (1 + vary * .6)) for q in base])
    if band:
        for a, b, q in ((.42, .53, '#c8a050'), (-9., .42, c2)):
            m = s.mul(s.gt(z, a), s.lt(z, b))
            col = s.mix(m, col, s.times(lin(q), s.mix(r, (.75,) * 3, (1.2,) * 3)))
    n = s.noise(uv, .7, 4, .6)
    runs = s.noise(s.vec(s.mul(x, 5.), s.mul(z, .35)), 1., 4, .6)
    col = s.mix(s.mul(s.smooth(runs, .55, .75), .30), col, lin('#d8dcc0'))                                    # lime that has run down
    col = s.mix(s.mul(s.smooth(n, .52, .72), .40), col, lin('#1c4a40'))
    e = s.add(z, s.mul(s.sub(runs, .5), .22))
    col = s.mix(s.mul(s.smooth(e, WL + .30, WL + .10), .75), col, lin('#1a3c2c'))                             # the wet edge
    col = s.mix(s.mul(s.mul(s.smooth(e, WL + .27, WL + .32), s.smooth(e, WL + .44, WL + .34)), .6), col, lin('#cfd8b8'))
    under = s.smooth(z, WL + .02, WL - .10)
    col = s.mix(s.mul(under, .55), col, lin(deepc))
    col = s.mix(s.mul(s.mul(under, s.smooth(n, .50, .66)), .55), col, lin('#1c5a3a'))
    col = s.mix(s.mul(j, .8), col, lin('#16302c'))
    return s.pbr(col, s.mixf(under, .20, .6), normal=s.bump(s.inv(j), .4, .006), spec=.5)


def hall(K):
    """wall with the arch of the ticket hall, vault, ribs, frieze"""
    g, sh = G('hall wall'), SH
    tile = drowned()
    zt = sh.zs
    hx, hw, hs, hr = X(1360), 4.48, Z(140, WD), 1.06
    ul.arches(g, X(W0 - 20), X(W1 + 20), -3., zt, [(hx, hw, -3., hs, hr)], WD, WD + .5, tile, 26)
    g.build()
    g = G('vault')
    sh.skin(g, X(W0 - 20), X(W1 + 20), ul.glaze('#7fb09c', ((sh.zs + 1.9, sh.zs + 2.05, '#c8a050'),), sh.sh, w=.30, h=.15, age=.55, z0=sh.zs, lost=.006, grout='#2a4c46'), 26)
    g.build()
    g, irn, gd = G('hall iron'), paint('#1f4a42', .35, .4, .6, under='#8a6a44'), ul.gold(.20, '#c8a050')
    # frieze under the vault
    fz = [(WD - .02, zt - .52), (WD - .10, zt - .50), (WD - .10, zt - .10), (WD - .22, zt - .02), (WD - .22, zt + .10), (WD + .05, zt + .16)]
    g.prism(fz[::-1], X(W0 - 20), X(W1 + 20), irn)
    for z in (zt - .47, zt - .14):
        g.box(X(W0 - 20), X(W1 + 20), WD - .115, WD - .10, z, z + .035, gd)
    for u in (300, 460, 620, 780, 940, 1100, 1222, 1498):                  # iron ribs, riveted
        sh.rib(g, X(u), .34, .16, irn)
        g.box(X(u) - .25, X(u) + .25, WD - .26, WD, zt - .60, zt + .12, irn)
        g.box(X(u) - .27, X(u) + .27, WD - .28, WD, zt - .64, zt - .58, gd)
        P = [sh.p(sh.end * k / 22, .165) for k in range(1, 20)]
        for a in (-.11, .11):
            ul.rivets(g, [(X(u) + a, *q) for q in P] + [(X(u) + a, WD - .16, zt - .8 - .22 * k) for k in range(16)], .026, irn)
    # pipes and the cable of the lamps
    for y, o, r, c in ((66, .20, .085, '#7a5a3a'), (58, .16, .045, '#3a5a5a')):
        m = paint(c, .5, .5, .7)
        d, z = sh.pipe(g, y, o, r, m, X(W0 - 20), X(W1 + 20))
        for u in range(280, 1490, 92 if r > .06 else 61):
            g.lathe([(r, -.05), (r + .04, -.045), (r + .04, .045), (r, .05)], X(u), d, z, m, 12, 'x')
    ul.voussoirs(g, hx, hs, hw, hr, .30, WD - .12, WD + .02, stone('#b8b894', .6, .7), 27, ul.gold(.2), foot=-3.)
    o = grab_build(g)
    deep.below(K, [q for q in o if 'iron' in q.name], WL, .05)
    g = G('sign chains')
    for u in (540, 1206):                                                    # the name of the station hangs from the pipe under the vault
        dd, zz = sh.at(66, .20)
        for a in (-26, 26):
            g.tube([(X(u + a), dd, zz), (X(u + a), dd, Z(79, dd))], .014, steel(), 4)
        hang(enamel(('CANAL', 'LOW LEVEL') if u == 1206 else ('CANAL LOW LEVEL',), 46 if u == 1206 else 96, 21 if u == 1206 else 14), u, 88 if u == 1206 else 85, 46 if u == 1206 else 96, 21 if u == 1206 else 14, dd - .02, .24)
    g.build()


def grab_build(g):
    with grab() as o:
        g.build()
    return o


# ================================================================================================= the two dry ends
def ends(K):
    m, dado = stone('#a89c86', .7, .7, blocks=(1.05, .52)), ul.glaze('#2f6456', ((.92, 1.0, '#c8a050'),), w=.21, h=.105, age=.4)
    fl = ul.slabfloor('#7d8078', 1.5, 3.6, .30, .6)
    irn, gd = paint('#1f4a42', .35, .4, .6, under='#8a6a44'), ul.gold(.20, '#c8a050')
    top = Z(-40, SD)
    # ---- west
    g = G('west end')
    ul.arches(g, X(-80), X(W0), 0, top, [(X(48), 1.42, 0, .92, 1.42), (X(200), .66, 0, 1.86, .36)], SD, SD + .55, m, 20)
    for a, b in ((-80, 8 - 6), (94, 180), (220, W0)):
        g.box(X(a), X(b), SD - .04, SD, 0, 1.0, dado)
        g.box(X(a), X(b), SD - .08, SD, 0, .14, stone('#4a5a52', .7, .8))
        g.box(X(a), X(b), SD - .07, SD, 1.0, 1.05, gd)
    ul.voussoirs(g, X(48), .92, 1.42, 1.42, .26, SD - .10, SD + .02, stone('#a8ae98', .6, .7), 17, gd, foot=0)
    ul.voussoirs(g, X(200), 1.86, .66, .36, .18, SD - .08, SD + .02, stone('#a8ae98', .6, .7), 9, gd, foot=0)
    # ---- east
    ul.arches(g, X(W1), X(K.W + 80), 0, top, [(X(1552), .84, 0, 2.0, .30)], SD, SD + .55, m, 14)
    for a, b in ((W1, 1526), (1578, K.W + 80)):
        g.box(X(a), X(b), SD - .04, SD, 0, 1.0, dado)
        g.box(X(a), X(b), SD - .08, SD, 0, .14, stone('#4a5a52', .7, .8))
        g.box(X(a), X(b), SD - .07, SD, 1.0, 1.05, gd)
    ul.voussoirs(g, X(1552), 2.0, .84, .30, .20, SD - .08, SD + .02, stone('#a8ae98', .6, .7), 9, gd, foot=0)
    # the edges of the stage: a pilaster of dressed stone from the floor to the top, with a gilt capital
    for u, s_ in ((W0 - 7, 1), (W1 + 7, -1)):
        g.box(X(u - 9), X(u + 9), SD - .30, SD + .3, 0, top, stone('#9caa98', .6, .7, blocks=(.9, .70)))
        g.box(X(u - 12), X(u + 12), SD - .36, SD, 0, .5, stone('#7a8a7c', .7, .8))
        g.box(X(u - 11), X(u + 11), SD - .35, SD, Z(92, SD), Z(84, SD), gd)
        g.box(X(u - 13), X(u + 13), SD - .40, SD, Z(84, SD), Z(79, SD), stone('#a8b4a0', .6, .6))
    # a cornice over both ends, at the height where the vault begins behind
    for a, b in ((-80, W0 - 18), (W1 + 18, K.W + 80)):
        g.prism([(SD - .02, 4.05), (SD - .16, 4.12), (SD - .22, 4.26), (SD - .22, 4.36), (SD, 4.42)][::-1], X(a), X(b), stone('#a8b4a0', .6, .7))
        g.box(X(a), X(b), SD - .03, SD, 3.80, 4.0, irn)
    g.build()
    # floors: they go on in front of the deck
    g = G('stone floor')
    g.quadz(X(-80), X(W0 - 6), D(396), SD + .5, 0, fl)
    g.quadz(X(W1 + 4), X(K.W + 80), D(396), SD + .5, 0, fl)
    cp = stone('#a4b0a2', .7, .7)
    for u, s_ in ((W0 - 6, 1), (W1 + 4, -1)):
        g.box(*sorted((X(u), X(u - s_ * 9))), D(396), SD, -.5, .012, cp)
    # steps from the dry end down into the water, behind the deck
    for i in range(4):
        g.box(X(W0 - 6 + i * 12), X(W0 + 6 + i * 12), D(231, -.1), SD - .02, -1.2, -.10 - i * .11, stone(('#a4b0a2', '#8a9c8c', '#6a8a78', '#4a7a68')[i], .7, .9))
    g.build()


def west(K):
    with own(K, 5):
        ul.bore(K, 48, 206, 1.36, .92, 1.36, SD + .5, 10, 44, .20, 8, 'iron', '#ffb050', False, 60, 6., name=None)
    g = G('west things')
    br, gd = metal('#c89a4a', .28, .25, .4), ul.gold(.24)
    # the way out: a stair that goes up into light
    x, d = X(200), SD + .55
    g.box(x - .8, x + .8, d + 2.6, d + 2.7, 0, 3.6, roomwall('#c8c49a', '#fff0c0', .9, 0, 3.))
    for sd in (-1, 1):
        g.box(*sorted((x + sd * .68, x + sd * .8)), SD + .5, d + 2.6, 0, 3.4, ul.glaze('#8ab09a', w=.21, h=.105, age=.3))
    for i in range(9):
        g.box(x - .68, x + .68, d + .10 + i * .27, d + 2.6, i * .17, i * .17 + .17, stone('#a8ae98', .7, .7))
    g.tube([(x + .56, d - .1, .9), (x + .56, d + 2.4, 2.4)], .028, br, 7)
    # the brass tube of the pneumatic post, with its little door
    tx = X(128)
    g.lathe([(.12, 0), (.12, 6.6)], tx, SD - .20, 0, br, 18)
    for z in (.08, .72, 1.62, 2.5, 3.5, 4.7):
        g.lathe([(.12, -.03), (.16, -.025), (.16, .025), (.12, .03)], tx, SD - .20, z, br, 18)
    g.box(tx - .17, tx + .17, SD - .36, SD - .20, .92, 1.42, paint('#2f6456', .3, .3, .4))
    g.box(tx - .12, tx + .12, SD - .375, SD - .355, .98, 1.36, br)
    g.ball(tx + .07, SD - .39, 1.16, .022, steel(), 8)
    g.ring(tx, SD - .37, 1.52, .05, .09, SD - .40, SD - .34, br, 16)
    # S1: three pairs of uniform shoes, polished, the socks folded inside
    for k, u in enumerate((166, 176.5, 230)):
        for q in (-.075, .075):
            c = X(u) + q * 1.25
            if q < 0:
                g.box(X(u) - .24, X(u) + .24, .18, .84, 0, .006, flat('#e8e0c8', .9))
            g.lathe([(0, 0), (.068, 0), (.074, .04), (.060, .09), (.052, .14), (.040, .14), (.040, .10), (0, .10)], c, .62, 0, flat('#1a1618', .12, .9), 12)
            g.ball(c, .47, .040, .066, flat('#2a2226', .10, .9), 10, rz=.046, ry=.13)
            g.ball(c, .62, .155, .050, cloth(('#c8483c', '#e8dcc0', '#4a7ab0')[k]), 8, rz=.03)
    g.build()
    hang(enamel(('WAY OUT',), 46, 13), 200, 124, 46, 13, SD - .09, .30)
    hang(enamel(('LETTERS',), 20, 5.4), 128, 143.5, 20, 5.4, SD - .37, .16)
    hang(paper(('SHOES HERE.', 'SOCKS IN SHOES.', 'M. REED'), 34, 17), 158, 160, 34, 17, SD - .06, .16)
    hang(enamel(('SALT STREET', '1 MILE'), 42, 14), 48, 114, 42, 14, SD - .06, .2)
    # the lines of the water on the pilaster: the green one, the older ones, and the newest in chalk
    e = SD - .312
    for y, t, c in ((197, 'USUAL', '#8ad8a0'), (187, 'SPRING', '#cfe0c8'), (178, 'TODAY', '#ffffff')):
        hang(bare((t,), 17, 6.4, c, MARK if t == 'TODAY' else BEB), W0 - 7, y - 4.6, 17, 6.4, e, .4, name='mark noink sharp')
        g = G('line noink')
        g.box(X(W0 - 16), X(W0 + 2), e, e + .01, Z(y, e) - .012, Z(y, e) + .012, flat(c, .8))
        g.build()
    high_west(K)
    lamp('AREA', (x, d + 1.6, 3.1), 85, '#ffedc0', .9, rot=(0, 0, 0))
    lamp('SPOT', (x, d + .2, 2.0), 120, '#ffedc0', .3, at=(x + .1, -2.4, 0), spot=70)
    K.glow(200, 178, 40, '#ffedc0', .12)


def high_west(K):
    """over the dry steps: the name, and what a station needs that stands in a canal"""
    g, d = G('high west'), SD
    ir, br = iron(), brass()
    hang(enamel(('CANAL', 'LOW LEVEL'), 96, 34), 60, 66, 96, 34, SD - .05, .22)
    hang(enamel(('MIND YOUR HAT.', 'THEN YOUR FEET.'), 62, 17, '#e8e2cc', '#123c34', '#123c34'), 190, 49, 62, 17, SD - .04, .2)
    for k, (y, L_, c) in enumerate(((22, 2.9, '#c89a58'), (31, 3.3, '#b8844a'))):          # two oars and a boat hook on brackets
        z, u0 = Z(y, d - .2), 150 + 4 * k
        g.tube([(X(u0), d - .2, z), (X(u0) + L_, d - .2, z)], .032, wood(c), 7)
        g.slab([(X(u0) - .75, z - .06), (X(u0), z - .04), (X(u0), z + .04), (X(u0) - .75, z + .13)], d - .22, d - .19, paint('#c8483c' if k else '#e8dcc0', .4))
    for u in (160, 226):
        g.box(X(u) - .03, X(u) + .03, d - .3, d, Z(36, d), Z(18, d), ir)
    for u, y, c in ((160, 73, '#c83a30'), (188, 73, '#e8e0cc'), (216, 73, '#c83a30')):
        wt.ringbuoy(g, X(u), d - .10, Z(y, d), .36, c, '#f2ece0' if c != '#e8e0cc' else '#2f6456')
        g.tube([(X(u), d, Z(y - 8, d)), (X(u), d - .2, Z(y - 9, d))], .02, br, 6)
    g.box(X(4), X(116), d - .10, d, Z(14, d), Z(6, d), stone('#a8b4a0', .6, .6))
    for k in range(8):                                                       # a grating that lets the air of the canal in
        g.box(X(20 + k * 11), X(26 + k * 11), d - .02, d + .02, Z(2, d), Z(-20, d), flat('#0c1614'))
    g.build()


def high_east(K):
    """over the iron door: a barometer with one opinion, boots for every tide"""
    g, d = G('high east'), SD
    ir, br = iron(), brass()
    x, z = X(1535), Z(62, d)
    g.lathe([(0, -.10), (.44, -.10), (.50, -.06), (.52, 0)], x, d, z, br, 30, 'y')
    g.lathe([(0, -.115), (.41, -.112)], x, d, z, flat('#efe8d0', .4), 30, 'y')
    g.tube([(x - .10, d - .14, z - .06), (x + .26, d - .14, z + .16)], .016, flat('#7a2630'), 5)
    g.ball(x, d - .14, z, .04, br, 8)
    z1 = Z(126, d - .2)
    for i, (c, h) in enumerate((('#d8a83a', .30), ('#4a7a5a', .42), ('#a8443a', .56), ('#2a4a6a', .74))):   # wellingtons, each pair taller than the last
        for q in (-.085, .085):
            u = X(1586 + i * 13) + q
            g.lathe([(0, 0), (.066, 0), (.060, .10), (.062, h), (.052, h), (0, h - .05)], u, d - .22, z1, paint(c, .2, .15, .3), 10)
            g.ball(u, d - .31, z1 + .045, .062, paint(c, .2, .15, .3), 8, rz=.045, ry=.11)
    g.box(X(1577), X(1640), d - .42, d, z1 - .06, z1, wood('#8a7050'))
    g.build()
    for a, y, t in ((-7, 56, 'WET'), (0, 52, 'WET'), (7, 56, 'WET')):
        hang(bare((t,), 8, 4.4, '#2a2028'), 1535 + a, y, 8, 4.4, d - .13, .3, math.radians(-a * 4), name='mark noink sharp')
    hang(enamel(('LINE 4', 'TO THE SEA'), 74, 30), 1558, 24, 74, 30, d - .05, .22)
    hang(enamel(('ONE PAIR FOR EVERY TIDE',), 56, 7), 1600, 132.5, 56, 7, d - .43, .2)


def east(K):
    """the iron door of the bore, the life belt, the high-water marks"""
    g, d = G('iron door'), SD + .16
    x, m, dk = X(1552), ul.steelwork('#4a6a66', .5), ul.steelwork('#2c4a48', .6)
    ul.arches(g, x - .84, x + .84, 0, 2.32, [], d, d + .08, m)
    g.slab([(x - .84, 0), (x + .84, 0), (x + .84, 2.0)] + [(x + .84 * math.cos(math.pi * k / 12), 2.0 + .30 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(x - .84, 2.0)], d, d + .1, m)
    for z in (.10, .74, 1.86):
        g.box(x - .84, x + .84, d - .03, d, z, z + .12, dk)
        ul.rivets(g, [(x - .76 + .19 * k, d - .03, z + .06) for k in range(9)], .024, m)
    for a in (-.84, .74):
        g.box(x + a, x + a + .10, d - .03, d, 0, 2.05, dk)
    ul.wheel(g, x, d - .16, 1.28, .30, paint('#c8a03a', .35, .3, .5), 6)
    g.rod((x, d, 1.28), (x, d - .18, 1.28), .045, steel(), 8)
    wt.ringbuoy(g, x + .02, d - .24, 1.22, .40)
    for z in (.45, 1.95):                                                     # hinges
        g.box(x + .84, x + 1.02, d - .10, d, z - .07, z + .07, dk)
        g.lathe([(.05, -.12), (.05, .12)], x + .92, d - .10, z, steel(), 10)
    # S9: marks of the high water, each with its initials
    for y, t, c, who in ((112, '1977', '#e8e0c8', 'A.L.'), (124, '1955', '#e8e0c8', 'A.L.'), (137, '1986', '#e8e0c8', 'M.R.'), (150, '1962', '#e8e0c8', 'M.R.'), (163, '1941', '#e8e0c8', 'A.L.')):
        g.box(X(1505), X(1524), SD - .335, SD - .30, Z(y, SD) - .012, Z(y, SD) + .012, flat('#d8483c', .6))
    g.box(X(1505), X(1524), SD - .335, SD - .30, Z(181, SD) - .016, Z(181, SD) + .016, ul.gold(.3))
    g.build()
    for y, t, who in ((112, '1977', 'A.L.'), (124, '1955', 'A.L.'), (137, '1986', 'M.R.'), (150, '1962', 'M.R.'), (163, '1941', 'A.L.')):
        hang(enamel((t,), 15, 7.2, '#e8e2cc', '#234a72', '#234a72', BEB), 1507, y - 5, 15, 7.2, SD - .33, .2)
        hang(bare((who,), 9, 4.4, '#f0e8d0', MARK), 1520.5, y - 4, 9, 4.4, SD - .32, .4, name='mark noink sharp')
    hang(enamel(('1939', 'HIGH ENOUGH.'), 27, 13, '#e8e2cc', '#7a2630', '#7a2630', BEB), 1509, 172.6, 27, 13, SD - .34, .25)
    hang(enamel(('KETTLE STREET', '1 MILE'), 42, 13), 1548, 122, 42, 13, SD - .10, .25)
    hang(bare(('LINE 4',), 20, 6.4, '#1a262e'), 1552.6, 173.5, 20, 6.4, d - .37, .3, name='mark noink sharp')
    g = G('east things')
    for i, c in enumerate(('#d8a83a', '#3a6a8a')):                            # oilskins on hooks, still dripping
        u = 1586 + i * 13
        g.lathe([(.03, 0), (.10, -.10), (.20, -.22), (.24, -.80), (.27, -1.22), (.23, -1.22), (.05, -1.0)], X(u), SD - .16, 1.78, paint(c, .3, .2, .4), 9)
        g.tube([(X(u), SD, 1.81), (X(u), SD - .16, 1.85), (X(u), SD - .16, 1.76)], .014, steel(), 5)
    g.build()
    high_east(K)
    lamp('POINT', (X(1530), SD - .6, 3.2), 22, '#ffd8a0', .2)


# ================================================================================================= the wall under the canal, mended with what there was
def doorleaf(g, u0, u1, y0, y1, c, d, panes=2, frame='#d8cca8'):
    """a front door that has become a piece of wall: frame, leaf, panels, knob, and sixteen bolts through all of it"""
    x0, x1, z0, z1 = X(u0), X(u1), Z(y1, d), Z(y0, d)
    f, m, dk = wood(frame, .35, .6, .9), paint(c, .4, .5, .6, under='#c8a878'), paint(shade(c, -.3), .5, .4, .7)
    g.box(x0, x1, d - .10, WD, z0, z1, f)
    g.box(x0 + .10, x1 - .10, d - .14, d - .08, z0 + .02, z1 - .10, m)
    w, h = (x1 - x0 - .20), z1 - .10 - z0
    for i in range(2):
        for a, b in ((.08, .40), (.48, .72), (.78, .95)) if panes == 3 else ((.07, .44), (.55, .93)):
            p, q = x0 + .10 + w * (.09 + .46 * i), x0 + .10 + w * (.45 + .46 * i)
            g.box(p, q, d - .15, d - .14, z0 + h * a, z0 + h * b, dk)
            g.box(p + .05, q - .05, d - .165, d - .15, z0 + h * a + .05, z0 + h * b - .05, m)
    g.ball(x1 - .20, d - .20, z0 + h * .47, .045, brass(), 10)
    ul.rivets(g, [(x, d - .10, z0 + h * k / 6) for k in range(7) for x in (x0 + .05, x1 - .05)], .032, steel())
    return x0, x1, z0, z1


def mended(K):
    g, d, r = G('mended wall'), WD - .10, random.Random(8)
    st_, br = steel(), brass()
    # No. 14 with doormat and letter slot. S2: the peephole looks into the canal, and the chain is on
    x0, x1, z0, z1 = doorleaf(g, 312, 352, 108, 181, '#a8443a', d)
    xm, h = (x0 + x1) / 2, z1 - z0
    g.box(xm - .22, xm + .22, d - .175, d - .14, z0 + h * .485, z0 + h * .485 + .09, br)
    g.box(xm - .17, xm + .17, d - .18, d - .17, z0 + h * .485 + .025, z0 + h * .485 + .05, flat('#1a1210'))
    g.ring(xm, 0, z0 + h * .70, .03, .06, d - .19, d - .14, br, 14)
    g.ball(xm, d - .16, z0 + h * .70, .032, emit('#8ff0dc', 3, 1.6), 8)
    for k in range(9):
        t = k / 8
        g.ring(x1 - .16 - .42 * t, 0, z0 + h * .60 - .16 * math.sin(math.pi * t), .012, .030, d - .20, d - .185, st_, 8)
    g.box(x1 - .20, x1 - .06, d - .20, d - .13, z0 + h * .60 - .04, z0 + h * .60 + .04, br)
    g.box(x0 + .02, x1 - .02, d - .55, d - .10, z0 - .07, z0 - .01, wood('#8a6a48'))
    g.box(x0 + .12, x1 - .12, d - .52, d - .16, z0 - .01, z0 + .03, cloth('#a8804a'))
    for q in (x0 + .1, x1 - .1):
        g.prism([(d - .10, z0 - .07), (d - .50, z0 - .07), (d - .10, z0 - .40)], q - .03, q + .03, iron())
    # the bathtub, bottom out. S3: COLD and COLD
    tx, tz = X(380), Z(146, d)
    en = paint('#e8e6d8', .14, .25, .35, under='#6a6a68')
    g.sheet(lambda u, v: _tub(tx, tz, d, u, v), 30, 9, en)
    for a in (-1, 1):
        for b in (-1, 1):
            g.lathe([(.09, 0), (.07, -.07), (.045, -.12), (.07, -.17), (0, -.18)], tx + a * .30, d - .40, tz + b * .52, iron(), 10, 'y')
    g.box(tx - .74, tx + .74, d - .02, WD, tz - .96, tz + .96, ul.steelwork('#5a6a5a', .8))
    ul.rivets(g, [(tx + .68 * s_, d - .02, tz - .88 + .22 * k) for k in range(9) for s_ in (-1, 1)] + [(tx - .5 + .25 * k, d - .02, tz + .9 * s_) for k in range(5) for s_ in (-1, 1)], .034, st_)
    for s_ in (-1, 1):
        q = tx + s_ * .22
        g.tube([(q, d - .1, tz + .90), (q, d - .34, tz + .92), (q, d - .38, tz + .80)], .035, br, 8)
        g.tube([(q - .09, d - .32, tz + 1.0), (q + .09, d - .32, tz + 1.0)], .018, br, 6)
        g.rod((q, d - .32, tz + .92), (q, d - .32, tz + 1.0), .018, br, 6)
    g.build()
    for s_ in (-1, 1):
        hang(enamel(('COLD',), 13, 6, '#f0ecdc', '#2a5a9a', '#2a5a9a', BEB, 0.), 380 + s_ * 9, 113.6, 13, 6, d - .13, .3)
    # the rowing boat, keel towards us
    g, bx, bz = G('patch boat'), X(437), Z(119, d)
    hull, pl = paint('#3f7a94', .4, .6, .6, under='#c8a878'), paint('#e8dcc0', .4, .4, .5, under='#a88a68')
    L_, H_ = 1.20, .68
    def half(t):
        return H_ * max(0., 1 - abs(t) ** 2.4) ** .8
    for k in range(6):                                                        # strakes
        a, b = -1 + k / 3, -1 + (k + 1) / 3
        def fn(u, v, a=a, b=b):
            t, w = -1 + 2 * u, a + (b - a) * v
            return bx + L_ * t, d - .06 - .40 * math.sqrt(max(0., 1 - w * w * .96)) * (1 - abs(t) ** 3.) - .025 * (abs(w) - min(abs(a), abs(b))) * 0 - (.02 if v < .5 else .0), bz + w * half(t)
        g.sheet(fn, 22, 3, hull if k not in (0, 5) else pl)
    g.tube([(bx + L_ * t, d - .10 - .42 * (1 - abs(t) ** 3.), bz) for t in (-.98, -.8, -.5, 0, .5, .8, .98)], .035, wood('#7a5236'), 6)
    ul.rivets(g, [(bx + (L_ + .04) * math.cos(t) * (abs(math.cos(t)) ** .0), d - .03, bz + (H_ + .10) * math.sin(t)) for t in [k * math.pi / 10 for k in range(20)]], .036, st_)
    g.slab([(bx + (L_ + .14) * math.cos(t), bz + (H_ + .20) * math.sin(t)) for t in [k * math.pi / 16 for k in range(32)]], d - .02, WD, ul.steelwork('#4a5a5a', .8))
    g.build()
    hang(bare(('GONE FISHING',), 46, 7.6, '#fff4d8', 'AlfaSlabOne'), 437, 126, 46, 7.6, d - .50, .35, name='mark noink sharp')
    # 9A with the wreath of some Christmas
    g = G('mended wall 2')
    x0, x1, z0, z1 = doorleaf(g, 477, 515, 107, 181, '#35608c', d, 3, '#d8cca8')
    xm, h = (x0 + x1) / 2, z1 - z0
    lf = leaf('#5a8a4a', '#8aa050')
    for k in range(60):
        t, q = r.uniform(0, 6.283), r.uniform(.20, .32)
        g.leaves(xm + q * math.cos(t), d - .20, z0 + h * .64 + q * math.sin(t), .06, .06, lf, 3, .06)
    for q in (-1, 1):
        g.poly([(xm, d - .27, z0 + h * .64 - .28), (xm + q * .17, d - .27, z0 + h * .64 - .20), (xm + q * .17, d - .27, z0 + h * .64 - .38)], cloth('#c8342c'))
    # pipes between the patches, and a buttress of planks
    for a, b, y in ((352, 361, 128), (399, 406, 150), (468, 478, 136)):
        g.tube([(X(a), d - .05, Z(y, d)), (X(b), d - .05, Z(y, d))], .05, copper(), 8)
    g.build()
    hang(enamel(('14',), 11, 8, '#e8e2cc', '#1a1a20', '#c8a050', 'AbrilFatface', 0.), 332, 118.6, 11, 8, d - .19, .25)
    hang(enamel(('9A',), 11, 8, '#e8e2cc', '#1a1a20', '#c8a050', 'AbrilFatface', 0.), 496, 160, 11, 8, d - .19, .25)
    hang(paper(('PEEPHOLE:', 'CANAL.'), 20, 10.4), 330, 165.5, 20, 10.4, d - .20, .15, .05)
    leaks(K)


TAU_ = 2 * math.pi


def _tub(x, z, d, u, v):
    """the bottom of a bathtub: flat in the middle, round to the rim"""
    a, q = TAU_ * u, v
    w = min(1., q / .78)
    bulge = .44 * (1 - max(0., (q - .35) / .65) ** 2.2)
    c, s_ = math.cos(a), math.sin(a)
    e = 1 / max(abs(c) ** 3 + abs(s_) ** 3, 1e-6) ** (1 / 3)
    return x + .56 * w * c * e, d - .03 - bulge, z + .80 * w * s_ * e


LEAKS = [(309, 112), (357, 104), (424, 143.5), (444, 143.5), (466, 143.5), (489, 143.5), (402, 97), (471, 101), (358, 158), (306, 146), (520, 118), (404, 153), (527, 141), (471, 128)]
BUCKETS = [(426, 11, '#8a9ca0'), (446.5, 13.5, '#b8483c'), (468.5, 16, '#c8a04a'), (492, 19.5, '#4a7a9a')]


def leaks(K):
    """fourteen leaks, each with its number. S4: 3, 4, 5 and 6 fall into four buckets of four sizes"""
    d, g = WD - .24, G('leak plates')
    for i, (u, y) in enumerate(LEAKS):
        song = i in (2, 3, 4, 5)
        dd = d - .16 if song else d + .08
        hang(ul.ul_plate(str(i + 1), '#e8e2cc', '#22303a', 90, 90, True, chips=.1), u - (5 if not song else 0), y - (5 if song else 0), 7.4, 7.4, dd - .02, .25)
        if not song:                                                            # a thin thread of water, and the stain it has made
            x, z = X(u), Z(y, dd)
            g.tube([(x, dd, z), (x + .02, dd - .05, z - .06), (x + .03, dd - .07, z - .5), (x + .02, dd - .07, WL)], [.016, .014, .010, .006], emit('#bff4ea', 1.0, .85), 5)
            g.lathe([(.05, 0), (.045, -.05), (.02, -.05)], x, dd + .06, z, copper(), 8, 'y')
    g.build()
    hang(paper(('RUDY',), 14, 6.4), 358, 165.5, 14, 6.4, WD - .32, .25, -.06)
    g, w = G('bucket shelf'), wood('#9a7a54', .5, .8, .7)
    z = Z(182, d - .22)
    g.box(X(414), X(508), d - .46, WD, z - .07, z, w)
    for u in (420, 461, 502):
        g.prism([(WD, z - .07), (d - .40, z - .07), (WD, z - .42)], X(u) - .03, X(u) + .03, iron())
    for (u, h, c) in BUCKETS:
        rr, hh, x, q = X(h * .40), X(h * .80), X(u), d - .22
        g.lathe([(0, 0), (rr * .76, 0), (rr, hh), (rr * 1.05, hh), (rr * 1.05, hh + .02), (rr * .94, hh + .02), (rr * .90, hh * .85), (0, hh * .85)], x, q, z, paint(c, .35, .5, .5, under='#8a9094'), 20)
        g.lathe([(rr * .80, hh * .30), (rr * .87, hh * .30), (rr * .87, hh * .36), (rr * .81, hh * .36)], x, q, z, steel(), 20)
        g.tube([(x + rr * 1.03 * math.cos(t), q - .02 - .10 * math.sin(t), z + hh - .3 * rr * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]], .012, steel(), 5)
    g.build()
    sets = []
    for f in range(8):
        with grab() as o:
            g = G('drops noink %d' % f)
            m = emit('#d8fff6', 1.6, 1.5)
            for i, (u, h, c) in enumerate(BUCKETS):
                x, q, top, zb = X(u), d - .22, Z(145, d - .22), z + X(h * .80) * .85
                t = ((f - i * 2) % 8) / 5.
                if t < 1:
                    zz = top + (zb - top) * t * t
                    g.ball(x, q, zz, .030, m, 8, rz=.055)
                else:
                    g.ring(x, 0, zb + .10, .05 + .05 * (t - 1), .065 + .05 * (t - 1), q - .06, q - .05, m, 10, 0, math.pi)
                g.ball(x, q, top, .022 + .012 * min(1., (f - i * 2) % 8 / 7), m, 7)
            g.build()
        sets.append(o)
    wt._frames(K, 'bucket_song', sets, 5, 2)


# ================================================================================================= the mail car
CAR_U, CAR_Z, CAR_A = 740, 0., math.radians(3.9)
CD, CB, ZB, ZE = 3.3, 4.26, -.56, 2.0       # near side, back, bottom of the body, eaves (in the car's own, level metres)


@cached
def carpaint():
    """maroon, varnished in 1939; near the water a pale line for every time she has gone down, and weed where she stands in it now"""
    s = Sh('carpaint')
    p = s.xyz(s.pos())
    n, f = s.noise(s.uv(), 1.1, 5, .6), s.noise(s.uv(), 9., 4, .65)
    col = s.mix(n, lin('#842a34'), lin('#a83c44'))
    runs = s.noise(s.vec(s.mul(p[0], 6.), s.mul(p[2], .3)), 1., 4, .6)
    col = s.mix(s.mul(s.smooth(runs, .54, .74), .35), col, lin('#3c1420'))
    col = s.mix(s.mul(s.smooth(runs, .40, .26), .20), col, lin('#b86a5a'))
    e = s.add(p[2], s.mul(s.sub(f, .5), .16))
    col = s.mix(s.mul(s.smooth(e, WL + .26, WL + .02), .85), col, lin('#24402c'))
    col = s.mix(s.mul(s.mul(s.smooth(e, WL + .22, WL + .27), s.smooth(e, WL + .36, WL + .29)), .55), col, lin('#d8c8a0'))
    col = s.mix(s.mul(s.smooth(f, .66, .74), .5), col, lin('#a88a68'))
    return s.pbr(col, s.mixf(s.smooth(f, .5, .7), .22, .5), spec=.55, coat=.25)


def mailcar(K):
    out_ = K.state == 'mail_out'
    m, x = carpaint(), X
    gd, dk, cr, bk = ul.gold(.42, '#e0b050'), paint('#44141c', .4, .4, .6), paint('#e0cca0', .35, .4, .5, under='#8a6a50'), paint('#2a3432', .5, .6, .7)
    with grab() as car:
        g = G('mail car')
        dr = (x(700), x(760), ZB + .10, 1.72)
        wins = [(x(556), x(596), .08, 1.02), (x(838), x(872), .08, 1.02), (x(888), x(922), .08, 1.02)]
        g.holes(x(540), x(940), ZB, ZE, [dr] + wins, CD, CD + .07, m)
        for z, h in ((-.06, .035), (1.10, .03), (1.62, .03), (ZE - .06, .05)):       # gilt lines, broken at the door
            for a, b in ((x(540), dr[0] - .08), (dr[1] + .08, x(940))):
                if z == 1.10 and a > x(700):
                    continue
                g.box(a, b, CD - .022, CD, z, z + h, gd)
        ul.rivets(g, [(x(544) + .16 * i, CD, z) for i in range(90) for z in (ZB + .10, -.14, 1.74) if x(544) + .16 * i < x(938) and not dr[0] - .1 < x(544) + .16 * i < dr[1] + .1], .017, m)
        for a, b, c, e in wins:
            for p, q, r0, r1 in ((a - .05, b + .05, c - .06, c), (a - .05, b + .05, e, e + .06), (a - .05, a, c, e), (b, b + .05, c, e), (a, b, c + .60, c + .64), ((a + b) / 2 - .02, (a + b) / 2 + .02, c, e)):
                g.box(p, q, CD - .035, CD + .05, r0, r1, cr)
        for a, b in ((dr[0] - .08, dr[0]), (dr[1], dr[1] + .08)):
            g.box(a, b, CD - .05, CD + .09, dr[2], dr[3] + .08, cr)
        g.box(dr[0] - .08, dr[1] + .08, CD - .05, CD + .09, dr[3], dr[3] + .08, cr)
        g.box(dr[0] - .1, dr[1] + .1, CD - .16, CD + .07, dr[2] - .06, dr[2], iron())
        for a in (dr[0] - .16, dr[1] + .16):
            g.tube([(a, CD, .1), (a, CD - .09, .14), (a, CD - .09, 1.2), (a, CD, 1.24)], .022, brass(), 7)
        # LATE LETTERS
        g.box(x(664), x(692), CD - .05, CD, .50, .84, ul.gold(.30, '#d8a84a'))
        g.box(x(667), x(689), CD - .06, CD - .045, .56, .62, flat('#120a0a'))
        # roof with ventilators
        rf = [(CD - .07, ZE - .02), (CD - .07, ZE + .05), (CD + .10, ZE + .15), (CD + .42, ZE + .23), (CB + .02, ZE + .27)]
        rm = tar('#6a6470', .15)
        for (a, b), (c, e) in zip(rf, rf[1:]):
            g.poly([(x(536), a, b), (x(944), a, b), (x(944), c, e), (x(536), c, e)], rm, True)
        g.box(x(560), x(925), CD + .62, CD + .80, ZE + .27, ZE + .31, wood('#8a7a60', .7, .9, .9))
        for u in (580, 650, 730, 810, 890):
            g.lathe([(.09, 0), (.09, .08), (.19, .10), (.20, .17), (.12, .24), (0, .26)], x(u), CD + .45, ZE + .20, bk, 14)
        # ends, buffer beam, trucks
        for s_, u in ((-1, 540), (1, 940)):
            g.box(*sorted((x(u), x(u) + s_ * .05)), CD, CB, ZB, ZE + .1, m)
            g.box(*sorted((x(u), x(u) + s_ * .34)), CD + .1, CB, ZB - .02, ZB + .10, bk)
            g.box(*sorted((x(u) + s_ * .04, x(u) + s_ * .16)), CD + .02, CD + .06, ZB, 1.7, bk)
            for k in range(6):
                g.tube([(x(u) + s_ * .05, CD + .03, .0 + k * .28), (x(u) + s_ * .22, CD + .03, .0 + k * .28)], .015, steel(), 5)
        for c in (592, 888):
            for q in (-.62, .62):
                g.lathe([(0, -.05), (.10, -.05), (.12, -.02), (.38, -.02), (.42, -.05), (.46, -.05), (.46, .06), (0, .06)], x(c) + q, CD + .22, ZB - .40, ul.steelwork('#7a5a44', .9), 22, 'y')
            g.box(x(c) - 1.15, x(c) + 1.15, CD + .02, CD + .10, ZB - .46, ZB - .24, bk)
            for q in (-.2, 0, .2):
                g.lathe([(.06, 0), (.085, .05), (.06, .10), (.085, .15), (.06, .20)], x(c) + q, CD + .0, ZB - .24, iron(), 10)
        g.tube([(x(640), CD + .1, ZB), (x(690), CD + .1, ZB - .32), (x(790), CD + .1, ZB - .32), (x(840), CD + .1, ZB)], .025, bk, 6)
        # brake wheel, tail lamp on the stern: on, dry, proud
        ul.wheel(g, x(790), CD - .16, .86, .24, paint('#c8a03a', .35, .4, .5), 5)
        g.rod((x(790), CD, .86), (x(790), CD - .18, .86), .03, steel(), 7)
        g.lathe([(.13, -.16), (.15, -.12), (.15, .12), (.10, .20), (.05, .26), (.05, .30)], x(935), CD - .14, 1.34, bk, 16)
        g.lathe([(0, -.02), (.10, -.01), (.115, .03)], x(935), CD - .29, 1.34, emit('#ff4430', 6, 3.6), 16, 'y')
        g.build()
        # inside: planked walls that glow in the lamp
        g = G('car inside')
        warm = roomwall('#a87848', '#ffc070', .55, ZB, ZE)
        g.quad(x(541), x(939), ZB, ZE, CB, warm)
        g.quadz(x(541), x(939), CD + .07, CB, ZB + .10, wood('#6a4a34'))
        sl = wood('#8a6440', .4, .6, .7)
        for u0, u1, n in ((552, 600, 5), (834, 926, 9)):                      # the mail slots one sees through the windows
            for k in range(n + 1):
                q = x(u0) + (x(u1) - x(u0)) * k / n
                g.box(q - .012, q + .012, CB - .16, CB, -.3, 1.2, sl)
            for k in range(6):
                g.box(x(u0), x(u1), CB - .16, CB, -.3 + k * .28, -.28 + k * .28, sl)
            for k in range(n):
                for j in range(5):
                    if (k * 7 + j * 3) % 5 < 2:
                        q = x(u0) + (x(u1) - x(u0)) * (k + .5) / n
                        g.box(q - .07, q + .06, CB - .14, CB - .05, -.28 + j * .28, -.12 + j * .28, flat(('#e8dcc0', '#d8c8a0', '#c8d0c8')[(k + j) % 3]))
        g.box(x(690), x(690) + .05, CD + .07, CB, ZB, ZE, sl)
        g.box(x(770), x(770) + .05, CD + .07, CB, ZB, ZE, sl)
        shelves(g, out_)
        g.build()
        wcat = [hang(bare(('CITY MAIL No. 1',), 76, 12.4, '#f0c060', 'Limelight'), 648, SY(1.36, CD), 76, 12.4, CD - .012, .55, name='gilt noink sharp'),
                hang(bare(('FIRST MAIL TO THE SEA',), 92, 7.4, '#f0c060', 'Limelight'), 856, SY(1.44, CD), 92, 7.4, CD - .012, .5, name='gilt noink sharp'),
                hang(bare(('AUGUST 31, 1939',), 62, 5.8, '#f0c060', 'Limelight'), 856, SY(1.21, CD), 62, 5.8, CD - .012, .5, name='gilt noink sharp'),
                hang(bare(('LATE LETTERS',), 25, 5.4, '#3a1a10'), 678, SY(.74, CD), 25, 5.4, CD - .062, .1, name='gilt noink sharp')]
        # one old water line runs along the car: she went down level first
        g = G('line noink')
        g.box(x(544), x(696), CD - .006, CD, .30, .325, flat('#d8c8a0', .9))
        g.build()
        for u, p in ((730, 34), (600, 14), (860, 22)):
            lamp('POINT', (x(u), (CD + CB) / 2 + .05, 1.45), p, DOOR, .10)
        lamp('SPOT', (x(730), CB - .3, 1.3), 170, DOOR, .2, at=(x(730), 0, -.4), spot=80)
    tilt(car, CAR_A, CAR_U, CAR_Z)
    # the other line lies level: the second time only the bow went
    g = G('line2 noink')
    for a, b in ((556, 700),):
        z = -.02
        g.box(X(a), X(b), CD - .008, CD - .002, z, z + .022, flat('#c8d0b0', .9))
    g.build()
    # the water in her
    g = G('water in the car noink')
    g.quadz(X(546), X(936), CD + .08, CB, WL + .02, flat('#0c2422', .06, .9))
    g.build()
    deep.below(K, car, WL, .07)
    g = G('crab')
    wt.crab(g, X(585), CD + .10, Z(190.5, CD) + .02, .19, '#ff7a3a')
    g.build()
    knots(K)
    K.glow(730, 172, 44, DOOR, .22)
    K.glow(938, 141, 13, '#ff4430', .22)
    halo(730, 170, CD - .35, 120, 110, DOOR, .16)
    halo(938, 142, CD - .5, 30, 30, '#ff4430', .5)


def shelves(g, out_):
    """twelve dry sacks on three shelves, a stool, a cap on a nail, a lamp. Afterwards: wiped, and only the lamp"""
    r, x, w, d1 = random.Random(4), X, wood('#8a6440', .4, .5, .6), CB
    a, b = x(716), x(766)
    for z in (-.12, .48, 1.06):
        g.box(a, b, d1 - .50, d1, z - .05, z, w)
    g.box(a, a + .04, d1 - .50, d1, ZB, 1.6, w)
    if out_:
        for z in (-.12, .48, 1.06):
            g.box(a + .05, b, d1 - .50, d1 - .02, z, z + .004, flat('#d8a868', .12, .8))
    else:
        for j, z in enumerate((-.12, .48, 1.06)):
            for i in range(4):
                q, h = a + .24 + i * .41, r.uniform(.30, .38)
                c = ('#e8dcbc', '#dccca4', '#efe6cc', '#d4c8a8')[(i + j) % 4]
                g.lathe([(0, 0), (.185, .0), (.205, h * .20), (.195, h * .52), (.15, h * .78), (.085, h * .92), (.08, h * .97), (.13, h * 1.16), (.06, h * 1.12), (0, h * 1.10)], q, d1 - .28, z, cloth(c), 11)
                g.lathe([(.085, h * .91), (.10, h * .945), (.085, h * .98)], q, d1 - .28, z, wt.manila('#a87a3a'), 8)
                g.box(q - .07, q + .07, d1 - .49, d1 - .475, z + h * .28, z + h * .52, flat('#7a2630'))
        g.lathe([(.13, 0), (.13, .07), (.17, .09), (.17, .13), (0, .15)], x(706), d1 - .10, 1.12, flat('#223a5a', .8), 14)
        g.box(x(706) - .13, x(706) + .13, d1 - .32, d1 - .10, 1.11, 1.135, flat('#14121a', .2, .8))
    g.lathe([(.14, 0), (.15, .03), (0, .03)], x(707), CD + .45, .02, w, 14)
    for t in (0, 2.1, 4.2):
        g.rod((x(707) + .10 * math.cos(t), CD + .45 + .1 * math.sin(t), .02), (x(707) + .16 * math.cos(t), CD + .45 + .16 * math.sin(t), ZB + .1), .015, w, 5)
    # the lamp hangs from the roof
    g.rod((x(712), CD + .5, 1.72), (x(712), CD + .5, 1.45), .012, iron(), 5)
    g.lathe([(.02, .10), (.13, .02), (.14, 0), (.10, 0)], x(712), CD + .5, 1.40, paint('#2f6456', .3, .3, .5), 14)
    g.ball(x(712), CD + .5, 1.33, .085, emit('#ffd890', 8, 4.2), 12)


def knots(K):
    """S5: the rope from the brake wheel to a cleat of the deck, by somebody who did not trust the first knot"""
    g, m = G('seven knots'), wt.manila('#d8bc80')
    a = (X(790) + .1, CD - .2, .92 + .12)
    b = (X(806), D(233), .12)
    P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - .55 * math.sin(math.pi * t))
    g.tube([P(k / 20) for k in range(21)], .026, m, 7)
    for k in range(7):
        q = P(.46 + .068 * k)
        g.ball(*q, .066 + .008 * (k % 2), m, 10, rz=.052)
        g.tube([(q[0] - .05, q[1], q[2] + .02), (q[0] - .11, q[1] - .02, q[2] - .07)], .013, m, 5)
    g.tube([(b[0] - .16, b[1], .10), (b[0] + .16, b[1], .10)], .035, iron(), 7)
    g.box(b[0] - .05, b[0] + .05, b[1] - .04, b[1] + .04, 0, .10, iron())
    g.build()


# ================================================================================================= Miss Reed
CF = 2.2                                    # the front of her cabin
BIKES = [(972, 'old', '#6a5a50'), (996, 'girl', '#a8443a'), (1021, 'tandem', '#3f7a8a'), (1050, 'race', '#d8a83a'), (1076, 'child', '#d87a9a'), (1101, 'uni', '#8ab0a0'), (1124, 'post', '#a03a30'), (1150, 'race', '#5a8a5a'),
         (1177, 'new', '#e8e0d0')]


def cycle(g, x, d, z, ang, kind, c):
    """a bicycle hung by its bars: x, d = its hook, z = the hook's height"""
    k = dict(child=.62).get(kind, .92)
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda a, b, e=0.: (x + k * (a * ca - e * sa), d + k * (a * sa + e * ca), z - k * 1.02 + k * b)
    m, ch, rb = paint(c, .3, .5 if kind != 'new' else .1, .5 if kind != 'new' else .1, under='#7a4426'), metal('#a8a498', .35, .5, .5), flat('#1e1c20', .7)
    L_ = .80 if kind == 'tandem' else .50
    hubs = [(0., .33)] if kind == 'uni' else [(-L_, .33), (L_, .33)]
    for hx, hz in hubs:
        g.tube([P(hx + .32 * math.cos(t), hz + .32 * math.sin(t)) for t in [k_ * math.pi / 9 for k_ in range(19)]], .021, rb, 5, False)
        for j in range(8):
            t = j * math.pi / 4 + .2
            g.tube([P(hx, hz), P(hx + .31 * math.cos(t), hz + .31 * math.sin(t))], .006, ch, 3, False)
        g.ball(*P(hx, hz), .035, ch, 6)
    if kind == 'uni':
        for a, b in (((0, .33), (0, .84)),):
            g.tube([P(*a, .05), P(0, .72, .04), P(*b)], .02, m, 6)
        g.ball(*P(0, .88), .09, flat('#4a2a20'), 8, rz=.04)
        return
    seats = [-.22] if kind != 'tandem' else [-.50, .12]
    lo = [(-L_ + .34, .30)] + ([(.22, .30)] if kind == 'tandem' else [])
    head = (L_ - .20, .84)
    fr = [((-L_, .33), lo[0]), ((-L_, .33), (seats[0] - .03, .70)), (lo[0], (seats[0] - .06, .86)), (lo[-1], head), ((L_, .33), (L_ - .22, 1.0))]
    fr += [((seats[0], .74), (head[0], .56 if kind == 'girl' else .80))]
    if kind == 'tandem':
        fr += [(lo[0], lo[1]), (lo[1], (seats[1] - .03, .86))]
    for a, b in fr:
        g.tube([P(*a), P(*b)], .021, m, 6)
    for q in seats:
        g.ball(*P(q - .07, .90), .10, flat('#4a2a20'), 8, rz=.035)
    g.tube([P(L_ - .22, 1.0, -.2), P(L_ - .20, 1.02, 0), P(L_ - .22, 1.0, .2)], .016, ch, 6)
    for q in lo:
        g.lathe([(.075, -.01), (.085, 0), (.075, .01)], *P(*q), ch, 12, 'y')
    if kind in ('post', 'girl', 'new'):
        a = P(L_ + .06, .80)
        g.box(a[0] - .13, a[0] + .13, a[1] - .10, a[1] + .10, a[2] - .10, a[2] + .09, wood('#b08a50') if kind != 'post' else paint('#a03a30', .4))


def cabin(K):
    on = K.state == 'lit'
    z0, zt, x = Z(168, CF), Z(91, CF), X
    ply, trim, iron_ = paint('#c08a3c', .5, .5, .6, under='#8a6a50'), paint('#e8dcb8', .4, .4, .5, under='#8a6a50'), ul.steelwork('#2c4a48', .7)
    # stilts, in the water up to their knees
    g = G('stilts')
    for u in (964, 1012, 1080, 1150, 1188):
        for q in (CF + .06, WD - .35):
            g.box(x(u) - .09, x(u) + .09, q, q + .18, -3., z0 - .12, wood('#6a5a48', .6, .9, .9, along='z'))
    for a, b in ((964, 1012), (1150, 1188)):
        g.tube([(x(a), CF + .1, z0 - .3), (x(b), CF + .1, -1.2)], .035, iron_, 6)
    g.box(x(956), x(1194), CF - .06, CF + .10, z0 - .20, z0 - .02, wood('#7a6448', .5, .9, .8))
    deep.below(K, grab_build(g), WL, .08)
    g = G('cabin')
    g.box(x(956), x(1194), CF - .10, WD, z0 - .04, z0 + .03, wood('#8a7050', .6, .9, .8, along='y'))
    n = 11                                                                    # clapboards round one long window
    wy = (Z(150, CF), Z(97, CF))
    for i in range(n):
        a, b = z0 + (zt - z0) * i / n, z0 + (zt - z0) * (i + 1) / n
        for u0, u1 in ((1000, 1012), (1148, 1160)) if a < wy[1] - .05 and b > wy[0] + .05 else ((1000, 1160),):
            g.prism([(CF + .05, a), (CF - .035, a), (CF - .005, b), (CF + .05, b)][::-1], x(u0), x(u1), ply)
    for u in (1000, 1160):
        g.box(x(u) - .06, x(u) + .06, CF - .05, CF + .05, z0, zt, trim)
    for u in (1012, 1057, 1103, 1148):
        g.box(x(u) - .045, x(u) + .045, CF - .05, CF + .06, wy[0], wy[1], trim)
    for z in (wy[0], wy[1], wy[1] - .42):
        g.box(x(1010), x(1150), CF - .06 if z != wy[1] - .42 else CF - .03, CF + .06, z - .04, z + .04, trim)
    g.box(x(1006), x(1154), CF - .24, CF, wy[0] - .07, wy[0] - .02, trim)
    # the roof, and the gantry of the signal on it
    rf = corrugated('#5a7a74', .12, .5, .7)
    g.poly([(x(992), CF - .34, zt - .02), (x(1168), CF - .34, zt - .02), (x(1168), WD, zt + .42), (x(992), WD, zt + .42)], rf)
    g.box(x(992), x(1168), CF - .36, CF - .32, zt - .10, zt + .0, trim)
    zs, sd_ = Z(62, CF - .1), CF - .1
    for u in (1026, 1062, 1098, 1134):
        g.box(x(u) - .05, x(u) + .05, sd_ + .02, sd_ + .12, zt, zs + .5, iron_)
    g.box(x(1024), x(1136), sd_ + .0, sd_ + .10, zs - .06, zs + .06, iron_)
    g.box(x(1024), x(1136), sd_ + .0, sd_ + .10, zs + .44, zs + .50, iron_)
    for c, (u, on_c, off_c) in SIG.items():
        g.lathe([(.44, .10), (.44, -.06), (.40, -.08), (.36, -.06), (.36, .02), (0, .03)], x(u), sd_ - .02, zs, paint('#1c2624', .4, .4, .5), 26, 'y')
        g.lathe([(0, -.05), (.20, -.045), (.35, .0)], x(u), sd_ - .04, zs, flat(off_c, .08, .9), 24, 'y')
        g.sheet(lambda a, b, u=u: (x(u) + (.45) * math.cos(math.pi * (.06 + .88 * a)), sd_ - .06 - .34 * b, zs + .45 * math.sin(math.pi * (.06 + .88 * a))), 14, 2, paint('#1c2624', .4, .4, .5))
        for k in range(5):                                                  # ribs of the lens
            g.ring(x(u), 0, zs, .06 + .06 * k, .068 + .06 * k, sd_ - .10 + .010 * k, sd_ - .095 + .010 * k, flat(shade(off_c, .12), .15, .8), 20)
    # ladder, bell
    for q in (-.17, .17):
        g.tube([(x(1010) + q - .9 * 0, CF - .22, -.2), (x(1010) + q, CF - .22, z0 + .9)], .025, iron_, 6)
    for k in range(9):
        g.tube([(x(1010) - .17, CF - .22, -.1 + k * .24), (x(1010) + .17, CF - .22, -.1 + k * .24)], .018, iron_, 5)
    g.lathe([(.02, .16), (.07, .13), (.09, .02), (.13, -.04), (.13, -.06), (0, -.05)], x(1168), CF - .2, Z(104, CF - .2), ul.gold(.3), 16)
    g.tube([(x(1160), CF, Z(97, CF)), (x(1168), CF - .2, Z(97, CF - .2)), (x(1168), CF - .2, Z(101, CF - .2))], .016, iron_, 5)
    # geraniums in a sardine crate
    cz = Z(166, CF - .3)
    g.box(x(1020), x(1060), CF - .46, CF - .10, cz, cz + .26, wood('#b08a58', .6, .8, .7))
    r = random.Random(3)
    for k in range(9):
        q = x(1022) + (x(1058) - x(1022)) * (k + .5) / 9
        g.leaves(q, CF - .28, cz + .24, .12, .22, leaf('#3a7a44', '#5a9a50'), 14, .07)
        g.ball(q + r.uniform(-.05, .05), CF - .36 + r.uniform(-.05, .05), cz + .48 + r.uniform(-.05, .08), .062, flat(('#e8483c', '#ff7a6a', '#d83a4a')[k % 3], .7), 7)
    # the line with one yellow sock
    g.wire((x(1126), CF - .16, Z(154, CF)), (x(1159), CF - .10, Z(152, CF)), .05, .008, flat('#e8e0c8'), 8)
    sx = x(1143)
    g.slab([(sx - .05, Z(154, CF) - .03), (sx + .06, Z(154, CF) - .03), (sx + .06, Z(154, CF) - .30), (sx + .20, Z(154, CF) - .38), (sx + .17, Z(154, CF) - .48), (sx - .05, Z(154, CF) - .42)][::-1], CF - .17, CF - .14, cloth('#f0c83a'))
    # what stands on her sill, against the window: teapot, telescope, three cactus pots in the colours of the signal
    s0, sd2 = wy[0] + .04, CF + .20
    g.box(x(1012), x(1148), CF + .06, CF + .40, wy[0] - .06, s0, trim)
    tp = paint('#3f6ab0', .15, .1, .2)
    q = x(1030)
    g.lathe([(0, 0), (.12, 0), (.19, .10), (.17, .22), (.07, .27), (.08, .29), (0, .33)], q, sd2, s0, tp, 18)
    g.tube([(q + .16, sd2, s0 + .10), (q + .27, sd2, s0 + .15), (q + .31, sd2, s0 + .25)], .028, tp, 7)
    g.tube([(q - .16, sd2, s0 + .20), (q - .28, sd2, s0 + .19), (q - .27, sd2, s0 + .08), (q - .17, sd2, s0 + .06)], .020, tp, 6)
    q = x(1063)
    for t in (0, 2.1, 4.2):
        g.rod((q, sd2, s0 + .42), (q + .2 * math.cos(t), sd2 + .1 * math.sin(t), s0), .014, brass(), 5)
    g.tube([(q - .30, sd2, s0 + .36), (q + .02, sd2, s0 + .46), (q + .34, sd2, s0 + .56)], [.035, .045, .06], brass(), 10)
    for k, (c, (_, _, _)) in enumerate(SIG.items()):
        q = x(1112 + k * 12)
        g.lathe([(0, 0), (.08, 0), (.11, .15), (.12, .15), (.12, .19), (.10, .19), (0, .17)], q, sd2, s0, flat(dict(red='#d8342c', amber='#e8a02c', green='#3a9a54')[c], .4), 12)
        cm = flat('#5aa060', .7)
        g.lathe([(0, 0), (.055, 0), (.075, .10), (.065, .24), (0, .30)], q, sd2, s0 + .17, cm, 10)
        if k < 2:
            g.tube([(q + .05, sd2, s0 + .26), (q + .13, sd2, s0 + .28), (q + .13, sd2, s0 + .37)], .025, cm, 6)
        elif on:
            for j in range(9):
                t = j * TAU_ / 9
                g.ball(q + .07 * math.cos(t), sd2 - .05 + .03 * math.sin(t), s0 + .50 + .05 * math.sin(t), .040, flat('#ff8ac0', .6), 6)
            g.ball(q, sd2 - .08, s0 + .50, .035, flat('#ffe06a', .5), 6)
    g.lathe([(.02, 0), (.10, .0), (.10, .02), (.02, .04), (.02, .24), (.16, .22), (.10, .36), (.02, .38)], x(1046), CF + .9, s0 - .05, paint('#2f8a5a', .2, .1, .2), 16)
    # her room
    bk = WD - .3
    if on:
        g.quad(x(1000), x(1160), z0, zt, bk, roomwall('#e0b060', '#ffd890', 1.5, z0, zt))
    else:
        g.quad(x(1000), x(1160), z0, zt, bk, roomwall('#3a6a62', '#5a9084', .75, z0, zt))
    sh = wood('#5a3a28')
    g.box(x(1014), x(1060), bk - .2, bk, zt - .62, zt - .58, sh)
    for k in range(9):
        g.box(x(1016) + k * .17, x(1016) + k * .17 + .12, bk - .18, bk - .02, zt - .58, zt - .58 + (.26, .30, .22)[k % 3], flat(('#a8443a', '#3f6a8a', '#d8b060', '#4a7a5a')[k % 4]))
    g.build()
    hang(enamel(('SIGNAL BOX.', 'THE BELL IS FOR YOU.'), 66, 13), 1080, 80.6, 66, 13, CF - .37, .22)
    if on:
        lamp('POINT', (x(1080), CF + 1.0, zt - .3), 95, '#ffd080', .25)
        lamp('AREA', (x(1080), CF - .1, (wy[0] + wy[1]) / 2), 55, '#ffd080', 3.6, size_y=1.2, at=(x(1080), -3, -.4))
        K.glow(1080, 124, 74, '#ffd080', .16)
        tea(K, bk)
    for u in (1000, 1075, 1150):
        lamp('SPOT', (x(u), .2, -.2), 210, '#ffe0b0', .3, at=(x(u), CF + .7, .5), spot=80)
    # the bicycles
    g = G('bicycles noink')
    for u, kind, c in BIKES:
        d = CF + .62
        cycle(g, x(u), d, z0 - .16, (1.02 if kind != 'uni' else .3) * (-1 if u in (1050, 1124) else 1), kind, c)
        g.tube([(x(u), d, z0 - .04), (x(u), d, z0 - .13), (x(u) + .05, d, z0 - .18), (x(u) + .07, d, z0 - .11)], .014, steel(), 5)
    g.build()
    tags(K, z0)
    # S7: the newest one is still dripping
    K.add_ambient('drip', 1178, 196, rate=1.2)


def tags(K, z0):
    """labels in red pencil"""
    g, d = G('strings noink'), CF - .12
    T = [(971, 178, 27, 18, ('BRAKES,', 'NONE.', 'THEREFORE', 'HERE.'), 1.02), (1030, 173, 33, 11.6, ('BOTH', 'WALKED HOME.'), 1.0), (1101, 173, 31, 11.6, ('HALF', 'A BICYCLE.'), 1.0), (1179, 176, 21, 7, ('TODAY.',), 1.)]
    for u, y, w, h, t, k in T:
        g.wire((X(u - 3), d, z0 - .06), (X(u), d, Z(y - h / 2, d)), .0, .006, flat('#e8dcc0'), 3)
        hang(paper(t, w, h, k=k), u, y, w, h, d - .01, .22, .03 * math.sin(u))
    for u, y, w, h, t in ((998, 172.5, 15, 11, ('1951', 'BELL.')), (1057, 171, 13, 6.4, ('1963',)), (1078, 171, 13, 6.4, ('1966',)), (1127, 171, 13, 6.4, ('1974',)), (1152, 171, 13, 6.4, ('1980',))):
        hang(paper(t, w, h), u, y, w, h, d - .005, .2, .05 * math.cos(u))
    g.build()


def tea(K, bk):
    """from `lit` on: a shadow on the blind of the middle window pours tea"""
    d = CF + .5
    sets = [[hang(_pour(i), 1090, 126, 40, 48, bk - .05, .0, name='shadow noink sharp')] for i in range(6)]
    wt._frames(K, 'tea', sets, 4, 2, mode='pingpong', wait=[4, 9])


@ul.drawn
def _pour(i, v=2):
    """the shadow of Miss Reed: bun, cap, long nose, the pot goes up, the tea goes down"""
    p, c = ul.Pen(320, 384), '#3a2418'
    p.ell(150, 120, 44, 52, c)
    p.ell(104, 96, 24, 24, c)
    p.poly([(186, 112), (212, 130), (188, 140)], c)
    p.poly([(104, 78), (196, 78), (206, 60), (180, 42), (120, 44), (102, 58)], c)
    p.poly([(180, 76), (226, 86), (184, 88)], c)
    p.rect(132, 160, 168, 200, c)
    p.poly([(96, 210), (132, 186), (170, 186), (204, 208), (214, 384), (84, 384)], c)
    h = i * 9
    p.line([(196, 222), (236, 250 - h * .4), (254, 218 - h)], c, 22)
    x, y = 264, 206 - h
    a = min(1., i / 3) * .6
    p.ell(x, y, 25, 20, c)
    p.line([(x + 18, y + 2), (x + 36, y - 6 + 20 * a), (x + 42, y - 14 + 34 * a)], c, 8)
    p.arc(x - 22, y, 13, 13, 90, 270, c, 6)
    if i >= 2:
        p.line([(x + 42, y - 10 + 34 * a), (x + 44, 318)], c, 5)
    p.poly([(286, 316), (320, 316), (314, 342), (292, 342)], c)
    p.rect(270, 342, 320, 350, c)
    return p.done()


# ================================================================================================= the ticket hall
def tickets(K):
    on = K.state == 'lit'
    g, d = G('ticket hall'), HD
    tile = drowned('#c8c49c', '#5a9a86', '#58a890', seed=.7)
    g.box(X(1200), X(1500) + .6, d, d + .2, -4., 4.2, tile)
    g.quadz(X(1200), X(1500) + .6, WD - .3, d, -2.86, flat('#1c5a4e', .9))
    g.box(X(1200), X(1500) + .6, d - .05, d, 2.02, 2.30, paint('#1f4a42', .35, .4, .6))
    gd = ul.gold(.26, '#d8ac58')
    for z in (1.98, 2.30):
        g.box(X(1200), X(1500) + .6, d - .07, d, z, z + .04, gd)
    for u in (1311, 1402):                                                    # pilasters of faience
        g.box(X(u) - .14, X(u) + .14, d - .12, d, -2.86, 1.98, ul.glaze('#2f6456', w=.21, h=.105, age=.4))
        g.box(X(u) - .2, X(u) + .2, d - .18, d, 1.78, 2.0, gd)
    # the booth: oak, a brass grille, a shelf of marble
    bx, bz0, bz1, f = X(1370), Z(212, d - .3), Z(150, d - .3), d - .35
    oak = wood('#8a5a34', .4, .5, .6)
    wz = (Z(207, f), Z(178, f))
    g.holes(bx - 1.0, bx + 1.0, bz0 - .5, bz1, [(bx - .72, bx + .72, wz[0], wz[1])], f, f + .1, oak)
    g.box(bx - 1.08, bx + 1.08, f - .10, f + .1, bz1, bz1 + .12, oak)
    g.box(bx - .86, bx + .86, f - .20, f + .1, wz[0] - .08, wz[0], marble('#d8d4c4'))
    g.quad(bx - .9, bx + .9, wz[0] - .2, wz[1] + .2, d - .02, emit('#1c6a5a', .8, .55))
    for k in range(9):
        q = bx - .64 + k * .16
        if abs(q - bx) > .26:
            g.tube([(q, f + .03, wz[0]), (q, f + .03, wz[1])], .014, brass(), 5)
    g.box(bx - .72, bx + .72, f - .01, f + .05, wz[1] - .05, wz[1] + .03, brass())
    # the bench, and an umbrella somebody has left
    by, bu = f, 1424
    w = wood('#7a5236', .5, .6, .7)
    for k in range(3):
        g.box(X(1406), X(1443), d - .62 + k * .14, d - .50 + k * .14, -2.42, -2.37, w)
    for k in range(3):
        g.box(X(1406), X(1443), d - .12, d - .08, -2.24 + k * .17, -2.12 + k * .17, w)
    for u in (1409, 1440):
        g.box(X(u) - .03, X(u) + .03, d - .6, d - .06, -2.9, -2.42, iron())
    ul.closed_umbrella(g, X(1434), d - .66, -1.86, '#c83a34', .92, .16)
    # suitcase that waits, a stack of trays, fern
    g.box(X(1246), X(1262), d - .5, d - .2, -2.86, -2.30, paint('#8a5a34', .5))
    objs = grab_build(g)
    with grab() as signs:
        hang(ul.ul_mosaic('CANAL  LOW  LEVEL', 190, 26, '#fff4d0', '#14504a', ('#d8ac58', '#123c34', '#d8ac58')), 1288, 205, 100, 16, d - .20, .7, name='mosaic sharp')
        hang(_times(), 1462, 208, 34, 32, d - .05, .75, name='timetable sharp')
        hang(enamel(('NO FISHING', 'FROM THIS WINDOW'), 54, 15), 1370, 160, 54, 15, f - .012, .3)
        hang(_shore(), 1283, 141, 27, 36, d - .06, .28, name='poster sharp')
        hang(enamel(('TICKETS',), 40, 10), 1370, 144.5, 40, 10, f - .12, .3)
        hang(ul.ul_map(here=2), 1438, 143, 43, 27, d - .06, .22, name='map sharp')
        g = G('frames')
        for u, y, w_, h_ in ((1283, 141, 27, 36), (1438, 143, 43, 27)):
            a, b, c, e = X(u - w_ / 2), X(u + w_ / 2), Z(y + h_ / 2, d), Z(y - h_ / 2, d)
            for p in ((a - .06, b + .06, e, e + .06), (a - .06, b + .06, c - .06, c), (a - .06, a, c, e), (b, b + .06, c, e)):
                g.box(p[0], p[1], d - .08, d, p[2], p[3], paint('#1f4a42', .35, .4, .6))
        for k in range(26):                                                   # weed that has settled along the foot
            u = 1240 + k * 9.6
            g.leaves(X(u), d - .3, -2.6, .12, .3 + .2 * (k % 3), leaf('#2a8a5a', '#4aaa6a'), 7, .09)
        g.build()
    deep.below(K, objs + signs, WL, .055)
    chandelier(K, on)
    for u, y, dd in [q for q in LAMPS if q[0] > 1230]:
        deep.lamp(K, u, y, dd, 105)
    if on:
        for u, y, dd in LAMPS_LIT:
            deep.lamp(K, u, y, dd, 90)


@ul.drawn
def _times(v=3):
    p = ul.Pen(340, 300, '#e8e6cc')
    p.rect(0, 0, 340, 62, ENAMEL)
    p.text('DEPARTURES', FED, 44, 170, 32, '#f4eed8', 310)
    for i, t in enumerate(('DELAYS', 'DUE TO', 'WEATHER.')):
        p.text(t, BEB, 78, 170, 106 + i * 72, '#1c2c30', 300)
    p.rect(3, 3, 337, 297, None, 4, '#c8a050', 5)
    return p.done()


@ul.drawn
def _shore(v=2):
    """A DAY AT THE SHORE, 15 CENTS: a parasol, a sun, a very small wave"""
    p = ul.Pen(310, 410, '#f0dca8')
    p.fade(0, 260, '#f8c878', '#f8e8b8')
    p.ell(214, 150, 54, c='#f07a4a')
    p.poly([(0, 214), (310, 200), (310, 286), (0, 286)], '#3f9a9a')
    for k in range(4):
        p.line([(10 + 74 * k, 232 + 8 * (k % 2)), (40 + 74 * k, 226), (66 + 74 * k, 234)], '#e8f4e0', 5)
    p.poly([(0, 270), (310, 254), (310, 410), (0, 410)], '#e8c078')
    p.line([(96, 150), (124, 320)], '#6a4028', 8)
    p.pie(98, 156, 82, 62, 180, 360, '#d8483c')
    p.pie(98, 156, 30, 62, 180, 360, '#f8ecd0')
    p.rect(0, 306, 310, 410, '#7a2630')
    p.text('A DAY AT', FED, 34, 155, 330, '#f8ecd0', 280)
    p.text('THE SHORE', FED, 40, 155, 362, '#f8ecd0', 290)
    p.text('15 CENTS', BEB, 30, 155, 393, '#f8c878', 200)
    return p.done()


def chandelier(K, on):
    """dead until the station is open: eight arms of brass, two rings, a great many drops of glass"""
    g, x, d = G('chandelier'), X(1360), WD + 1.0
    z = Z(125, d)
    br, gl = metal('#a8884a', .3, .4, .5), flat('#b8d8cc', .08, .9)
    g.rod((x, d, z + .3), (x, d, z + 2.), .02, br, 6)
    g.lathe([(0, -.42), (.05, -.38), (.09, -.28), (.05, -.20), (.13, -.08), (.16, .02), (.07, .12), (.05, .30), (.09, .36), (0, .40)], x, d, z, br, 16)
    for k in range(10):
        t = TAU_ * k / 10 + .2
        c, s_ = math.cos(t), math.sin(t)
        P = lambda r_, h: (x + r_ * c, d + r_ * s_ * .8, z + h)
        g.tube([P(.10, 0), P(.35, -.16), P(.62, -.13), P(.78, .02)], .020, br, 6)
        g.lathe([(.02, 0), (.09, .02), (.07, .03)], *P(.78, .02), br, 10)
        q = P(.78, .10)
        g.ball(*q, .075, emit('#ffe0a0', 6, 3.6) if on else flat('#9ab0a4', .2, .6), 10, rz=.095)
        for j in range(4):
            g.ball(*P(.78 - .17 * j, -.10 - .10 * math.sin(j * 1.05) - .02), .024, gl, 6, rz=.05)
    g.build()
    if on:
        lamp('POINT', (x, d - .2, z + .1), 120, '#ffd890', .5)
        K.glow(1360, 114, 56, '#ffd890', .16)


def fish(K):
    """the clerk of the ticket window. He looks as if you had pushed in"""
    d = HD - .22
    sets = []
    for i in range(4):
        o = hang(_clerk(i), 1370 + (0, .5, .8, .4)[i], 193 + (0, .4, .8, .4)[i], 34, 24, d, .6, name='fish noink sharp')
        o.visible_shadow = False
        sets.append([o])
    wt._frames(K, 'clerk', sets, 3, 2, wait=[2.5, 6.])


@ul.drawn
def _clerk(i, v=5):
    p, c, dk = ul.Pen(340, 240), '#e8a04a', '#7a4a28'
    p.poly([(214, 120), (322, 52 + i * 5), (296, 122), (326, 190 - i * 5)], '#d8843a')
    p.poly([(96, 52), (150, 8), (214, 26), (226, 70)], '#d8843a')
    p.ell(140, 124, 112, 84, c)
    p.ell(136, 160, 92, 44, '#f4d090')
    for a in range(5):
        for b in range(3):
            p.arc(168 + a * 15 - b * 4, 96 + b * 24, 10, 12, -80, 80, '#c8843a', 4)
    for s_, ex in ((-1, 74), (1, 134)):
        p.ell(ex, 92, 29, 28, '#fbf4e0', dk, 5)
        p.ell(ex + (2, 0, -4, 0)[i], 100, 11, 13, '#1a1418')
        lid = (92, 92, 98, 118)[i]
        p.pie(ex, 92, 31, 30, 180, 360, c)
        p.rect(ex - 31, 88, ex + 31, lid, c)
        p.line([(ex - 31, lid), (ex + 31, lid)], dk, 6)
    p.arc(104, 184, 38, 22, 200, 340, dk, 8)
    p.poly([(186, 132), (232, 140 + i * 5), (188, 168)], '#d8843a')
    p.rect(66, 36, 150, 54, '#1f4a42')                                   # the green shade every clerk wears
    p.poly([(50, 54), (166, 54), (150, 68), (66, 68)], '#3aa070')
    return p.done()


# ================================================================================================= between the big things
def small(K):
    g, d = G('small things'), WD
    br, cu, irn = brass(), paint('#c07a40', .25, .3, .4, under='#5a9a80', metal=.25), ul.steelwork('#2c4a48', .7)
    # a diver's helmet as a flower pot; the flower looks out of the front glass
    x, q = X(1208), d - .42
    z = Z(166, q)
    g.box(X(1196), X(1220), q - .26, d, z - .06, z, wood('#8a7050'))
    for u in (1199, 1217):
        g.prism([(d, z - .06), (q - .2, z - .06), (d, z - .4)], X(u) - .025, X(u) + .025, irn)
    g.lathe([(0, 0), (.36, 0), (.36, .05), (.27, .12), (.24, .18), (.24, .22), (.31, .30), (.335, .46), (.30, .62), (.18, .72), (.10, .74), (0, .74)], x, q, z, cu, 26)
    g.lathe([(.17, -.06), (.17, .0), (.12, .0), (.12, -.05)], x, q - .30, z + .46, br, 20, 'y')
    g.lathe([(0, 0), (.12, .0)], x, q - .315, z + .46, flat('#1a3a34', .2), 16, 'y')
    for s_ in (-1, 1):
        g.lathe([(.10, -.05), (.10, .02), (.07, .02)], x + s_ * .30, q - .06, z + .46, br, 14, 'x')
    for k in range(8):
        t = k * TAU_ / 8
        g.ball(x + .068 * math.cos(t), q - .35, z + .47 + .068 * math.sin(t), .038, flat('#fff2dc', .6), 7)
    g.ball(x, q - .37, z + .47, .042, flat('#f0b030', .6), 8)
    g.leaves(x, q, z + .72, .16, .34, leaf('#4a9a54', '#6aba60'), 40, .09)
    for k in range(5):
        g.ball(x - .22 + .11 * k, q - .05, z + 1.0 + .07 * math.sin(k * 2.2), .06, flat(('#fff2dc', '#f0b030', '#ff8a7a')[k % 3], .6), 7)
    # the hand pump
    x = X(966)
    zz = Z(150, d - .3)
    g.lathe([(.13, 0), (.13, .8), (.17, .84), (.17, .92), (0, .98)], x, d - .24, zz - .9, paint('#a8443a', .4, .4, .6), 16)
    g.tube([(x + .12, d - .24, zz - .30), (x + .32, d - .30, zz - .30), (x + .34, d - .32, zz - .46)], .04, irn, 7)
    g.tube([(x, d - .24, zz + .05), (x + .10, d - .30, zz + .24), (x - .42, d - .34, zz - .10), (x - .50, d - .34, zz - .40)], .024, irn, 6)
    g.lathe([(.06, 0), (.06, 1.6)], x, d - .24, zz - 2.5, irn, 10)
    # conduit with junction boxes along the wall
    g.tube([(X(530), d - .05, Z(121, d)), (X(996), d - .05, Z(121, d))], .025, irn, 6)
    for u in (534, 966, 1186):
        g.box(X(u) - .10, X(u) + .10, d - .12, d, Z(121, d) - .10, Z(121, d) + .10, irn)
    g.build()
    hang(paper(('FORTY STROKES.', 'THEN TEA.'), 32, 11), 971, 146, 32, 11, d - .46, .2, -.03)
    hang(enamel(('MIND THE', 'WATER'), 26, 15), 279, 150, 26, 15, d - .03, .22)
    hang(enamel(('LINE 4',), 22, 8), 1208, 128, 22, 8, d - .03, .2)


def plaques(K):
    """faience in the vault: what the line was proud of"""
    g = G('plaques')
    for u, y, kind, r in ((540, 42, 'flood', .52), (1160, 34, 'bell', .46), (1360, 40, 'anchor', .72)):
        d = SH.at(y - r * 27, .06)[0]
        ul.relief(g, X(u), d, Z(y, d), kind, r)
    g.build()


def deckglass(K):
    """S6: a round deck glass in the vault, daylight behind it, and two orange feet"""
    u, y, r = 900, 34, 15
    d, z = SH.at(y, .05)
    d2, z2 = SH.at(y - 2, .05)
    n = math.hypot(d2 - d, z2 - z)
    ty, tz = (d2 - d) / n, (z2 - z) / n                                     # up along the vault
    P = lambda a, b, o=0.: (X(u) + a, d + ty * b - tz * o, z + tz * b + ty * o)
    R_ = X(r)
    m = max(.4, ty * ul.ST * 0 + 1.)
    def disc(r0, r1, mat, o, name):
        g = G(name)
        k = 36
        for i in range(k):
            a, b = TAU_ * i / k, TAU_ * (i + 1) / k
            g.poly([P(r0 * math.cos(a), r0 * math.sin(a), o), P(r1 * math.cos(a), r1 * math.sin(a), o), P(r1 * math.cos(b), r1 * math.sin(b), o), P(r0 * math.cos(b), r0 * math.sin(b), o)], mat)
        g.build()
    disc(0, R_, emit('#d8f4ff', 2.4, 1.35), .02, 'deck glass flat')
    disc(R_ * .96, R_ * 1.22, ul.gold(.3, '#c8a050'), .05, 'deck glass ring')
    g = G('deck glass bars')
    for a in (-.33, .33):
        g.tube([P(R_ * a, -R_ * .93, .05), P(R_ * a, R_ * .93, .05)], .018, brass(), 5)
        g.tube([P(-R_ * .93, R_ * a, .05), P(R_ * .93, R_ * a, .05)], .018, brass(), 5)
    for k in range(12):
        a = TAU_ * k / 12
        g.ball(*P(R_ * 1.09 * math.cos(a), R_ * 1.09 * math.sin(a), .08), .032, brass(), 7)
    g.build()
    lamp('SPOT', P(0, 0, .3), 240, '#cfeeff', .4, at=(X(u) + .4, -4., 0), spot=26)
    uvquad([P(-R_ * .9, -.2, .1), P(R_ * .9, -.2, .1), (X(u + 34), CD - .6, Z(132, CD - .6)), (X(u - 26), CD - .6, Z(132, CD - .6))], _beam('#cfeeff', .10))
    sets = []
    for i in range(10):
        with grab() as o:
            g, t = G('duck feet noink %d' % i), -1.15 + 2.3 * i / 9
            of = emit('#ff8a2a', 1., 1.0)
            by = R_ * .06
            g.poly([P(R_ * (t + .40 * math.cos(q)), by + R_ * .34 * math.sin(q), .03) for q in [TAU_ * k / 18 for k in range(18)] if abs(t + .40 * math.cos(q)) < 2], flat('#5a7a88', .9)) if abs(t) < .62 else None
            for s_ in (-1, 1):
                kick = .16 * math.sin(i * 2.4 + (s_ > 0) * math.pi)
                cx, cy = t + kick, by / R_ + s_ * .20
                pts = [(cx - .20, cy), (cx + .10, cy - .14), (cx + .06, cy - .04), (cx + .14, cy), (cx + .06, cy + .04), (cx + .10, cy + .14)]
                if all(math.hypot(*q) < .92 for q in pts):
                    g.poly([P(R_ * a, R_ * b, .04) for a, b in pts], of)
            g.build() if g.f else None
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim('duck', (u - 17, u + 17, y - 17, y + 17), 10, 6, pose, extra=True, wait=[14, 30])


@cached
def _beam(c, k):
    s = Sh('beam')
    p = s.xyz(s.n('ShaderNodeUVMap').outputs[0])
    v = s.mul(s.smooth(s.absv(s.sub(p[0], .5)), .5, .10), s.sub(1., p[1]))
    em, ad = s.n('ShaderNodeEmission', {'Color': lin(c), 'Strength': s.mul(v, k)}), s.n('ShaderNodeAddShader')
    s.t.links.new(s.n('ShaderNodeBsdfTransparent').outputs[0], ad.inputs[0])
    s.t.links.new(em.outputs[0], ad.inputs[1])
    s.t.links.new(ad.outputs[0], s.out.inputs[0])
    s.m.cycles.emission_sampling = 'NONE'
    return s.m


# ================================================================================================= the deck and the ropes
@cached
def planks(z0=0.):
    """gray planks along the picture, 14 u wide: calm, wet only along the edges; the lamp under the front water shines up through the seams"""
    s = Sh('deck planks')
    p = s.xyz(s.pos())
    w = 14 / 8.652
    row = s.floor(s.ma('DIVIDE', s.sub(p[1], D(DK1)), w))
    fy = s.fract(s.ma('DIVIDE', s.sub(p[1], D(DK1)), w))
    x = s.add(p[0], s.mul(s.fract(s.mul(s.ma('SINE', s.mul(row, 12.9898)), 43758.5)), 9.))
    L_ = 5.2
    col_ = s.floor(s.ma('DIVIDE', x, L_))
    fx = s.fract(s.ma('DIVIDE', x, L_))
    rnd = s.fract(s.mul(s.ma('SINE', s.add(s.mul(row, 78.2), s.mul(col_, 37.7))), 9631.7))
    n = s.noise(s.vec(s.mul(p[0], .9), s.mul(p[1], 5.), s.mul(row, 3.1)), 1., 4, .6)
    f = s.noise(s.vec(s.mul(p[0], 3.), s.mul(p[1], 26.), row), 1., 3, .6)
    big = s.noise(s.vec(s.mul(p[0], .16), s.mul(p[1], .22)), 1., 3, .5)
    a, b = lin('#74776f'), lin('#8b8c80')
    col = s.mix(s.add(s.mul(rnd, .55), s.mul(n, .45)), a, b)
    col = s.mix(s.mul(s.smooth(f, .56, .72), .22), col, lin('#4a5a54'))
    col = s.mix(s.mul(s.gt(rnd, .95), .55), col, lin('#a89a78'))                       # one plank in twenty is new
    col = s.mix(s.mul(s.smooth(big, .50, .68), .30), col, lin('#465a54'))
    seam = s.mx(s.gt(s.absv(s.sub(fy, .5)), .482), s.gt(s.absv(s.sub(fx, .5)), .4965))
    col = s.mix(s.mul(seam, .72), col, lin('#1a2a28'))
    nail = s.mul(s.lt(s.absv(s.sub(s.absv(s.sub(fx, .5)), .488)), .0035), s.lt(s.absv(s.sub(s.absv(s.sub(fy, .5)), .30)), .02))
    col = s.mix(s.mul(nail, .7), col, lin('#2a2420'))
    edge = s.mx(s.smooth(p[1], D(250), D(236)), s.smooth(p[1], D(312), D(328)))
    e = s.add(edge, s.mul(s.sub(big, .5), 1.4))
    wet = s.smooth(e, .55, 1.0)
    col = s.mix(s.mul(wet, .30), col, lin('#33504a'))
    lx, ly = X(1180), D(330)
    q = s.add(s.ma('POWER', s.ma('DIVIDE', s.sub(p[0], lx), X(74)), 2.), s.ma('POWER', s.ma('DIVIDE', s.sub(p[1], ly), 8.5), 2.))
    shine = s.mul(s.gt(s.absv(s.sub(fy, .5)), .480), s.mul(s.smooth(q, 1., .0), s.smooth(s.noise(s.vec(s.mul(p[0], 1.6), row), 1., 2, .5), .38, .62)))
    return s.pbr(col, s.mixf(wet, .85, .30), normal=s.bump(s.add(s.mul(f, .3), s.inv(seam)), .30, .006), spec=.35, emit=lin('#9fe8c8'), estr=s.mul(shine, .45))


def post_us():
    return [250 + k * 78 for k in range(17)]


def ropeline(y, z=.26, sag=.13, r=.030):
    """the points of the rope along one edge of the deck, tired between its posts"""
    pts, us, d = [], post_us(), D(y)
    for a, b in zip(us, us[1:]):
        for k in range(8):
            t = k / 8
            pts.append((X(a + (b - a) * t), d, z - sag * 4 * t * (1 - t)))
    return pts + [(X(us[-1]), d, z)]


def deck(K):
    r = random.Random(11)
    g = G('deck')
    x0, x1 = X(W0 - 6), X(W1 + 4)
    g.quadz(x0, x1, D(DK1), D(DK0), 0, planks())
    ed = wood('#5a6a62', .6, .8, .8)
    g.box(x0, x1, D(DK1) - .05, D(DK1), -.16, .015, ed)
    g.box(x0, x1, D(DK0), D(DK0) + .10, -.16, .02, ed)
    g.build()
    # barrels under the front edge, their round ends to us
    g = G('barrels')
    cs = ('#8a4a3a', '#3f6a6a', '#a8884a', '#5a6a4a', '#4a5a7a')
    for i in range(26):
        u = 262 + i * 48.4
        if u > W1 - 6:
            break
        m, x, d, z, q = paint(cs[(i * 3 + i // 5) % 5], .5, .7, .8, under='#8a5a3a'), X(u), D(DK1) + .16, -.40, .27
        g.lathe([(0, -.02), (q * .82, -.02), (q * .86, -.06), (q, -.06), (q, .9), (0, .9)], x, d, z, m, 22, 'y')
        g.lathe([(0, -.05), (.035, -.045), (.04, -.02)], x + .10, d, z + .09, iron(), 8, 'y')
    # posts with their eyes
    for y in (DK0 + 1.5, DK1 - 1):
        for u in post_us():
            g.lathe([(.10, 0), (.10, .03), (.045, .05), (.040, .22), (.065, .25), (.05, .31), (0, .33)], X(u), D(y), 0, paint('#2c4a44', .4, .5, .6), 12)
    g.build()
    for y in (DK0 + 1.5, DK1 - 1):
        g = G('rope')
        g.tube(ropeline(y), .030, wt.manila('#d8c89c'), 7)
        g.build()
    # the shop sign that was laid face down: its letters shine through
    hang_floor(bare(('HSIF',), 96, 12.6, '#a88a70', 'AlfaSlabOne'), 1008, 295, 88, 12.4, .16)
    # and the rule of the room, in paint that thirty years of boots have walked on
    hang_floor(bare(('ON RED: STAND STILL.',), 150, 12.6, '#b0a890', 'StardosStencil-Bold.ttf'), 545, 288, 132, 11, .30)
    # what lies about: very little, and quiet
    g = G('deck litter noink')
    wt.rope_coil(g, X(286), D(240), 0, .22, 3, '#a89878')
    wt.rope_coil(g, X(1476), D(322), 0, .24, 3, '#a89878')
    g.build()


def hang_floor(path, u, y, w, h, fade=0.):
    return geo.floor_card(path, X(u), D(y), X(w), h / 8.652, .006, .8, 0., fade, name='floor noink flat')


def sign_strips(K):
    """what a script lights: the ropes of the deck in the colour of the signal, with their shine on planks and water, and the lamp on the cabin"""
    for c, (u, on, off) in SIG.items():
        with grab() as o:
            for y in (DK0 + 1.5, DK1 - 1):
                g = G('rope light noink')
                g.tube([(a, b - .02, z) for a, b, z in ropeline(y)], .036, emit(on, 3., 2.1), 7)
                g.build()
                us = post_us()
                for k, (a, b) in enumerate(zip(us, us[1:])):
                    flatglow((a + b) / 2, y, 150, 17, .012 + .004 * (k % 3), on, .42, True)
                    if y > 300:
                        flatglow((a + b) / 2, 346, 150, 20, WL + .02 + .004 * (k % 3), on, .24, True)
        K.sprite('rope_' + c, 'still', 250, 230, o, requires='never')
        with grab() as o:
            sd_, zs = CF - .1, Z(62, CF - .1)
            g = G('signal light noink')
            g.lathe([(0, -.10), (.20, -.09), (.35, -.04)], X(u), sd_ - .07, zs, emit(on, 4., 2.6), 24, 'y')
            g.lathe([(0, -.13), (.12, -.12)], X(u), sd_ - .07, zs, emit('#fff4e0', 4., 3.2), 16, 'y')
            g.build()
            halo(u, 62, sd_ - .5, 74, 74, on, .55, True)
            flatglow(u, 212, 70, 24, WL + .03, on, .5, True)
        K.sprite('signal_' + c, 'still', u, 62, o, requires='never')


# ================================================================================================= the water, before and behind
def water(K):
    on = K.state == 'lit'
    g = G('bottom noink')
    g.quadz(X(-60), X(K.W + 60), D(DK0) - 1., WD + .1, -3., flat('#0c2e2a', .95))
    g.quadz(X(W0 - 6), X(W1 + 4), D(400) - 4., D(DK0), -1.5, flat('#0a2824', .95))
    g.build()
    for u, y, dd in [q for q in LAMPS if q[0] < 1230]:
        o = deep.lamp(K, u, y, dd, 150, arm=dd > 3)
        if dd < 3:                                                             # the lamps of the lost platform stand on posts
            g = G('lamp post')
            g.rod((X(u), dd, -3.), (X(u), dd, Z(y, dd) - .18), .05, iron(), 8)
            deep.below(K, grab_build(g), WL, .05)
    for u, y, dd in LAMPS + (LAMPS_LIT if on else []):
        halo(u, y, dd - .35, 70, 48, '#ffb450', .60)
        halo(u, y, dd - .40, 150, 80, TURQ, .16)
    ls = [(340, 199, 34, 9), (640, 208, 38, 10), (872, 208, 38, 10), (730, 211, 30, 9, .50, DOOR), (1262, 178, 28, 8), (1326, 178, 28, 8), (1414, 178, 28, 8), (1474, 178, 26, 8)]
    if on:
        ls += [(1212, 199, 30, 9), (1294, 181, 26, 8), (1356, 200, 26, 7), (1444, 181, 26, 8), (1080, 214, 60, 9, .35, '#ffd080')]
    deep.skin(K, W0 - 6, W1 + 4, 164, DK0, WL, lamps=ls, live=False, name='water back')
    for u, y, w, c, k in ((730, 243, 170, DOOR, .24), (1370, 243, 290, '#ffc870', .15), (340, 242, 180, TURQ, .10), (640, 242, 160, TURQ, .08), (872, 242, 180, TURQ, .10), (1180, 324, 240, GOLD, .14)):
        flatglow(u, y, w, 44, .008 + .001 * (u % 7), c, k)                  # what the lamps leave on the planks
    for u in (330, 560, 800, 1040, 1300, 1440):                              # the bellies of the barrels
        lamp('SPOT', (X(u), D(372, -.3), -.32), 110, '#a8f0d8', .5, at=(X(u), D(DK1), -.35), spot=110)
    K.add_life('water', rect=[W0, 188, W1 - W0, 43], speed=6, tint='#a8f0e0', alpha=.14, mask=False)
    # in front of the deck
    deep.skin(K, W0 - 6, W1 + 4, DK1 - 1, 400, WL, tint='#b4e6da', haze='#1c7c70', lo=.05, hi=.09, spark=.35, lamps=[(1180, 358, 58, 14, .8, GOLD), (1180, 358, 120, 24, .28, TURQ), (420, 366, 70, 12, .12, TURQ), (820, 362, 80, 12, .10, TURQ)], live=False, name='water front')
    K.add_life('water', rect=[W0, 346, W1 - W0, 42], speed=6, tint='#a8f0e0', alpha=.12, mask=False)
    g = G('front lamp')
    g.ball(X(1180), D(366, -.8), -.8, .22, emit('#fff0c0', 6, 2.6), 14)
    g.build()
    lamp('POINT', (X(1180), D(356, -.6), -.5), 120, '#d8f4c8', .2)
    # the pike: as long as an arm, and he does not move
    g = G('pike')
    z = -.62
    d = D(352, z)
    pk, be = flat('#5a8a5a', .3, .6), flat('#c8d8a0', .4)
    g.tube([(X(596), d, z), (X(604), d, z + .01), (X(612), d, z + .02), (X(626), d, z + .02), (X(640), d, z), (X(648), d, z)], [.02, .06, .10, .115, .06, .025], pk, 10)
    g.tube([(X(600), d - .05, z - .03), (X(612), d - .06, z - .04), (X(630), d - .06, z - .04), (X(642), d - .04, z - .02)], [.02, .06, .07, .02], be, 8)
    g.poly([(X(646), d, z), (X(655), d, z + .15), (X(652), d, z), (X(655), d, z - .13)], pk)
    g.poly([(X(634), d, z + .05), (X(638), d, z + .20), (X(643), d, z + .04)], pk)
    g.ball(X(603), d - .06, z + .05, .022, flat('#ffe08a', .2), 6)
    g.build()
    # foam where walls, stilts and the car meet the water
    with own(K, 31):
        for a, b, dd in ((262, 545, WD), (948, 1232, WD), (546, 700, CD), (762, 936, CD)):
            wt.foam(K, a, b, SY(WL, dd) + .8, .07, '#9fe8d8', WL + .01, .7)


def alive(K):
    # nets of light: a still one everywhere, faint, and moving ones where one looks
    gain = lambda u, y: .55 + .45 * math.sin(u * .013 + 1.) * math.cos(y * .05)
    deep.net(K, (W0, W1, -28, 102), SH.at, TURQ, .20, 3, scale=.95, pad=(4, 6), shift=(1.3, .4), gain=gain)
    K.net_gain = gain
    for i, (u0, u1, y0, y1) in enumerate(((306, 452, 20, 98), (628, 772, 20, 98), (946, 1000, 20, 98), (1228, 1470, 12, 74))):
        deep.ripples(K, 'net_%s' % 'abcd'[i], (u0, u1, y0, y1), SH.at, TURQ if i < 3 else '#a8f0c0', .40, scale=.80, seed=3 + i, pad=(20, 16))
    M = Matrix.Translation((X(CAR_U), 0, CAR_Z)) @ Matrix.Rotation(-CAR_A, 4, 'Y') @ Matrix.Translation((-X(CAR_U), 0, -CAR_Z))
    deep.ripples(K, 'net_car_a', (606, 694, 132, 192), CD - .03, '#8ff0e0', .20, scale=.55, seed=9, pad=(16, 14))
    deep.ripples(K, 'net_car_b', (800, 932, 132, 182), CD - .03, '#8ff0e0', .20, scale=.55, seed=10, pad=(18, 14))
    deep.net(K, (1014, 1146, 98, 150), CF + .02, TURQ, .10, 5, scale=.5, seed=6, pad=(6, 6)) if K.state != 'lit' else None
    # bubbles from the ticket window
    r = random.Random(2)
    bs = [(1353 + r.uniform(-3, 3), r.uniform(0, .5), r.uniform(.018, .042)) for _ in range(6)]
    sets = []
    for f in range(9):
        with grab() as o:
            g = G('bubbles noink %d' % f)
            for u, t0, q in bs:
                t = f / 7 - t0
                if 0 <= t < .85:
                    y = 192 - 26 * t / .85
                    d = HD - .5
                    g.ring(X(u + 1.6 * math.sin(t * 9 + u)), 0, Z(y, d), q * .6, q, d - .02, d, emit('#d8fff0', 1.2, 1.2), 10)
            g.build() if g.f else None
        sets.append(o)

    def pose(i):
        for j, o in enumerate(sets):
            for b in o:
                b.hide_render = j != i
    K.anim('bubbles', (1342, 1366, 162, 198), 9, 6, pose, extra=True, wait=[5, 7])
    # S10: a shoe drifts by from east to west, and a good minute later the other one
    for i in range(2):
        with grab() as o:
            g, u, d, z = G('shoe'), 1190, D(216, WL), WL
            m = paint('#7a4a2a', .3, .3, .4)
            x = X(u)
            g.sheet(lambda a, b: (x - .20 + .40 * a, d + .075 * math.cos(math.pi * b) * (1 - .35 * a), z - .02 + (.11 if a > .55 else .07 + .02 * a) * math.sin(math.pi * b) * (1.15 - .25 * (a < .1))), 10, 8, m)
            g.lathe([(.045, 0), (.05, .02), (.035, .02)], x + .10, d, z + .09, flat('#2a1810'), 10)
            g.tube([(x - .06, d - .02, z + .075), (x + .0, d - .05, z + .09), (x + .02, d - .09, z + .03)], .008, flat('#e8dcc0'), 4)
            g.build()
        K.sprite('shoe_' + 'ab'[i], 'drift', 1190, 216, o, to=[-900, 0], mode='pass', speed=11, wait=[70, 70], phase=.02 + .46 * i, bob=[1, 5, 5])
    # a fish now and then, a dark back under the surface
    for i, (u, y, to, s_) in enumerate(((300, 221, 230, 1), (1200, 205, -220, -1), (980, 368, -300, -1))):
        with grab() as o:
            hang_f(_shadowfish(), u, y, 26 if i < 2 else 34, 9 if i < 2 else 11, s_)
        K.sprite('fish_%d' % i, 'drift', u, y, o, to=[to, 4], mode='pass', speed=(16, 13, 18)[i], wait=[16, 40], bob=[1.2, 4, 3])
    # the water line at the barrels goes up and down, slower than breathing
    for i in range(5):
        u0 = 256 + i * 246
        with grab() as o:
            wt.foam(K, u0, u0 + 236, 341.5, .10, '#8fe0d0', WL + .02, .55)
        K.sprite('line_%d' % i, 'drift', u0, 341, o, to=[1.5, 2], period=7.5 + .6 * i, phase=.2 * i, bob=[0, 6, 0])
    for u, y, r_, e in ((340, 214, 60, .13), (640, 224, 64, .13), (872, 224, 64, .12), (1180, 340, 78, .16), (1300, 214, 78, .13), (1440, 214, 70, .13)):
        K.glow(u, y, r_, '#8fe8d0', e)
    K.add_ambient('drip', 420, 40, rate=.25)
    K.add_ambient('drip', 1110, 40, rate=.2)
    K.add_ambient('dust_motes', 730, 130, w=200, h=80, rate=.8)


def hang_f(path, u, y, w, h, s_):
    z = WL + .015
    return geo.floor_card(path, X(u), D(y, z), X(w) * s_, h / 8.652, z, .8, .25, name='floor noink flat')


@ul.drawn
def _shadowfish(v=2):
    p = ul.Pen(260, 90)
    c = (14, 58, 52, 190)
    p.ell(146, 45, 92, 27, c)
    p.poly([(70, 45), (12, 12), (26, 45), (12, 78)], c)
    p.poly([(120, 22), (160, 4), (176, 24)], c)
    p.ell(210, 38, 5, 5, (200, 240, 210, 230))
    return p.done()


def paperboats(K):
    """from sx_day on: nine boats folded from timetables, each with a candle and a name from the harbor's list of ships"""
    names = ('GULL ROCK', 'LITTLE MAY', 'HOME', 'LATE LETTERS', 'WALK ME', 'NINE', 'PATIENCE', 'ROSA', 'NO. 100')
    where = [(300, 204, 0), (344, 209, 0), (392, 203, 0), (560, 222, 60), (930, 222, 70), (1240, 223, 60), (430, 362, 80), (800, 366, 90), (1290, 364, 60)]
    for i, (t, (u, y, to)) in enumerate(zip(names, where)):
        with grab() as o:
            k, z, d = (1.35, 1.35, 1.4, 1.3, 1.3, 1.3, 1.6, 1.55, 1.6)[i], WL + .01, 0
            d = D(y, z)
            x = X(u)
            g = G('paper boat %d' % i)
            m, m2 = emit('#fbf0d0', .8, .85), emit('#d8c8a0', .5, .55)
            g.slab([(x - .24 * k, z), (x + .24 * k, z), (x + .40 * k, z + .20 * k), (x - .40 * k, z + .20 * k)], d - .06, d + .06, m2)
            g.slab([(x - .30 * k, z + .19 * k), (x + .30 * k, z + .19 * k), (x, z + .58 * k)], d + .02, d + .04, m)
            g.lathe([(.024, 0), (.024, .16)], x - .27 * k, d - .02, z + .20 * k, flat('#e8d8b8'), 8)
            g.build()
            q = G('flame noink')
            ul.flame(q, x - .27 * k, d - .02, z + .20 * k + .17, .11, 4.0)
            q.build()
            hang(bare((t,), 13 * k, 4.4 * k, '#a8342c'), u, SY(z + .10 * k, d - .07), 15 * k, 4.6 * k, d - .068, .4, name='name noink sharp')
            halo(u - 7.5 * k, SY(z + .43 * k, d), d - .1, 30, 28, '#ffb850', .8, True)
            flatglow(u, y + 3, 46, 9, z + .005, '#ffc870', .32, True)
        if to:
            K.sprite('boat_%d' % i, 'drift', u, y, o, to=[to, 0], period=46 + 9 * i, bob=[1, 5 + .4 * i, 2.5])
        else:
            lamp('POINT', (x - .27 * k, d - .1, z + .6), 5, '#ffc870', .05)
        K.glow(u, y - 8, 20, '#ffc870', .10)


# ================================================================================================= in front of the fight
def front(K):
    for i, u in enumerate((240, 700, 1160)):
        with grab() as o:
            g, x, d = G('fg post %d' % i), X(u), D(388)
            m = wood('#5a4a3c', .6, .9, .9, along='z')
            g.lathe([(.22, -.6), (.21, 1.75), (.19, 1.95), (.14, 2.05), (0, 2.08)], x, d, 0, m, 18)
            for k in range(2):
                g.lathe([(.21, 0), (.265, .035), (.21, .07)], x, d, 1.05 + k * .08, wt.manila('#c8ae80'), 18)
            g.tube([(x + .2, d - .1, 1.08), (x + .32, d - .14, .7), (x + .26, d - .14, .2)], .035, wt.manila('#c8ae80'), 7)
            g.lathe([(.215, 0), (.23, .02), (.23, .12), (.215, .14)], x, d, 1.55, iron(), 18)
            g.build()
            lamp('POINT', (x + .9, d - 1.0, -.2), 60, TURQ, .4)
        K.front('post%d' % i, [(u, 388)], o, parallax=1.15, dark=.5)
    with grab() as o:
        g, x, d = G('fg barrel'), X(960), D(396)
        m = paint('#8a4a3a', .5, .8, .8, under='#8a5a3a')
        g.lathe([(.50, -.9), (.56, -.4), (.58, 0), (.56, .4), (.50, .9)], x, d, .30, m, 28, 'x')
        for q in (-.62, -.25, .25, .62):
            g.lathe([(.56, -.03), (.60, -.02), (.60, .02), (.56, .03)], x + q, d, .30, iron(), 28, 'x')
        g.build()
        lamp('POINT', (x - 2.5, d - 1.9, 2.0), 420, TURQ, .5)                # beside it: its ball would be seen in front of the barrel
    K.front('barrel', [(960, 396)], o, parallax=1.15, dark=.5)


# ================================================================================================= all of it
def build(K):
    ul.dark(K)
    parts = ((201, hall), (202, ends), (203, west), (204, east), (205, mended), (206, mailcar), (207, cabin), (208, tickets), (209, fish), (210, small), (211, deckglass), (217, plaques), (212, deck), (213, water), (214, sign_strips), (215, alive), (216, front))
    for seed, f in parts:
        with own(K, seed):
            f(K)
    if K.state == 'day':
        paperboats(K)
