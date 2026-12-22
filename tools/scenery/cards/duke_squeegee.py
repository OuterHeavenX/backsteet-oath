"""Duke Brannigan and the last window on his list. He broke the glazier's, too. The half behind him is so clean that the evening and he
himself stand in it; in the soap ahead of him he has practised a word he does not write often. The boy inside has found a spot."""
import math
import os
import random

import numpy as np

from cards.eli_pancakes import BEB, MARK, hand
from scn.core import CACHE
from kit import street as st
from kit.arch import *
from PIL import Image, ImageDraw, ImageFilter
from scn import rig
from scn.all import *

DISTRICT = 'old_quarter'
WIDTH = 260
VIEW = (42., 210., 127., 232.)
LOOK = dict(exposure=.94, sat=1.12, contrast=1.1, lift='#160c1e', shadow_tint='#4a3c84', light_tint='#ffc880', tint=.09, bloom=.4)
PRINT = dict(warm=.035, vignette=.16)
CUT = 147                                                                      # here the clean half ends


def light(K):
    rig.sky('#7f8ad0', '#d8b8b8', '#6a5a70', 1.0)
    rig.sun((.42, 1., -.62), 6.2, '#ffb878', 1.4)


@art2d.cached
def soap_pic(v=3):
    """white soap with bubbles; a finger has written in it, and put in the letter that was missing"""
    W, H = 920, 1080
    r = np.random.default_rng(5)
    q = random.Random(5)
    im = Image.new('L', (W, H), 214)
    d = ImageDraw.Draw(im)
    for k in range(26):                                                        # the sponge went round and round
        x, y, a = q.uniform(0, W), q.uniform(0, H), q.uniform(70, 190)
        d.arc((x - a, y - a * .7, x + a, y + a * .7), q.uniform(0, 360), q.uniform(360, 620), fill=q.choice((190, 235, 246)), width=q.randint(12, 40))
    im = im.filter(ImageFilter.GaussianBlur(7))
    d = ImageDraw.Draw(im)
    for k in range(230):
        x, y, a = q.uniform(0, W), H * q.uniform(0, 1) ** .7, q.uniform(4, 24)
        d.ellipse((x - a, y - a, x + a, y + a), outline=252, width=3)
    # the finger
    t = Image.new('L', (W, H), 0)
    e = ImageDraw.Draw(t)
    f = art2d.font(MARK, 275)
    e.text((W * .52, 440), 'SORY', font=f, fill=255, anchor='mm', stroke_width=6, stroke_fill=255)
    e.text((622, 150), 'R', font=art2d.font(MARK, 215), fill=255, anchor='mm', stroke_width=3, stroke_fill=255)
    e.line((572, 330, 622, 268, 672, 330), fill=255, width=20, joint='curve')
    x, y, a = 270, 810, 150                                                    # a careful smiley
    e.ellipse((x - a, y - a, x + a, y + a), outline=255, width=30)
    for s in (-1, 1):
        e.ellipse((x + s * 54 - 17, y - 62, x + s * 54 + 17, y - 8), fill=255)
    e.arc((x - 88, y - 70, x + 88, y + 92), 18, 162, fill=255, width=28)
    e.text((675, 815), 'DUKE', font=art2d.font(MARK, 150), fill=255, anchor='mm', stroke_width=3, stroke_fill=255)
    for x, y, n in ((250, 520, 100), (486, 520, 70), (270, 960, 90), (760, 880, 110)):         # and it runs
        e.line((x, y, x, y + n), fill=230, width=12)
    t = t.filter(ImageFilter.GaussianBlur(2))
    A = np.asarray(im, np.float32) * (1 - np.asarray(t, np.float32) / 255 * .93)
    xx = np.arange(W)[None, :] - 26 - 12 * np.sin(np.arange(H) / 90.)[:, None] - 8 * np.sin(np.arange(H) / 23.)[:, None]
    A *= np.clip(xx / 10, 0, 1)
    out_ = np.zeros((H, W, 4), np.uint8)
    L_ = np.clip((np.asarray(im, np.float32) - 190) / 62, 0, 1)                   # thick and thin places
    for c, (lo, hi) in enumerate(((206, 255), (212, 255), (236, 255))):
        out_[..., c] = lo + (hi - lo) * L_
    out_[..., 3] = np.clip(A, 0, 255)
    return Image.fromarray(out_)


@art2d.cached
def mirror_pic(v=3):
    """what the clean half shows: the other side of Kettle Street, and the sun going down behind it"""
    W, H = 1100, 860
    a = np.linspace(0, 1, H)[:, None, None]
    c0, c1, c2 = (np.array(c, np.float32) for c in ((122, 134, 222), (255, 178, 116), (255, 232, 150)))
    b = np.where(a < .4, c0 + (c1 - c0) * a / .4, c1 + (c2 - c1) * np.clip((a - .4) / .3, 0, 1))
    im = Image.fromarray(np.repeat(b, W, 1).astype(np.uint8)).convert('RGB')
    d = ImageDraw.Draw(im)
    for x, y, w in ((140, 90, 260), (300, 118, 200), (760, 70, 300), (640, 150, 170)):
        d.rounded_rectangle((x, y, x + w, y + 20), 10, fill='#ffd8b8')
    d.ellipse((902, 268, 1062, 428), fill='#fff0b0')
    d.ellipse((922, 288, 1042, 408), fill='#fffdf0')
    q = random.Random(3)
    x = -20
    while x < W:
        w, h = q.randint(120, 200), q.randint(300, 440)
        if 820 < x + w / 2 < 1080:
            h = 540
        d.rectangle((x, h, x + w, H), fill=q.choice(('#8a4a5a', '#7a4458', '#96566a')))
        d.rectangle((x - 6, h, x + w + 6, h + 14), fill='#c88070')
        d.rectangle((x + w * .2, h - 44, x + w * .2 + 34, h), fill='#7a4458')
        for i in range(3):
            for j in range(3):
                d.rectangle((x + 22 + i * w * .3, h + 46 + j * 96, x + 22 + i * w * .3 + 26, h + 96 + j * 96), fill=q.choice(('#ffd070', '#4a3458', '#4a3458')))
        x += w + 6
    im = im.convert('RGBA')
    al = np.interp(np.arange(H), (0, H * .42, H * .8, H), (255, 250, 205, 130))[:, None] * np.ones((1, W))
    yy, xx = np.mgrid[0:H, 0:W]
    al = np.where(((xx + yy * .7) % 760 < 90) | (np.abs((xx + yy * .7) % 760 - 140) < 16), np.minimum(255, al + 45), al)       # the shine of a clean pane
    im.putalpha(Image.fromarray(al.astype(np.uint8)))
    return im


def ghost(cid, x, y, z, anim, i, k=1., alpha=.55, tint='#ffd8b0'):
    """somebody's reflection"""
    from scn.sprites import sharp
    im, ox, oy, den = sharp(cid, anim, i)
    im = im.convert('RGBA')
    im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    p = os.path.join(CACHE, f'ghost_{cid}_{anim}_{i}_{den:g}_{alpha:g}.png')
    im.save(p)
    u = k / (den * S)
    w, h = im.width * u, im.height * u / CT
    return card(p, x + (im.width / 2 - ox) * u, z + (oy - im.height / 2) * u / CT, w, h, y=y, glow=.5, tint=tint, name='ghost noink flat')


def build(K):
    st.pavement(K)
    TEAL = paint('#1f6a6a', .4, .35, .5, under='#8a7a5a')
    f = Face(-20, 300, 40, brick('#b06a50', '#8e4c40'), trim=stone('#d8c4a0'), name='glazier')
    f.plinth(.5, proj=.03)
    f.sign(76, 200, 129, 142.5, 'PANE & SONS  GLAZIERS', font=BEB, bg='#1c4a56', fg='#ffe6a8', depth=.16, fit=.74)
    s = f.shop(82, 194, 145, 197, mull=(CUT + 1.5,), frame='#1f6a6a', depth=2.6, wall='#e0b878', floor=wood('#a87848'), base_mat=TEAL)
    s.lamps(120, '#ffca88')
    s.fill(46)
    g = f.g
    for a, b in ((77, 82), (194, 199)):
        g.box(X(a), X(b), -.08, .02, 0, Z(143), TEAL)
    g.box(X(76), X(200), -.20, .05, Z(199.5), Z(197), TEAL)
    # behind the pane: picture frames, a rack of glass, vases
    for i, (u, z, w, h, c) in enumerate(((88, 1.05, .34, .46, '#d8a840'), (104, 1.15, .44, .34, '#8a4a30'), (120, 1.0, .36, .5, '#4a7a8a'), (160, 1.1, .5, .4, '#d8a840'), (180, 1.05, .4, .5, '#a84a3a'))):
        x, zz = X(u), z + .95
        g.box(x - w / 2, x + w / 2, s.y1 - .08, s.y1 - .02, zz - h / 2, zz + h / 2, flat(c, .4))
        g.box(x - w / 2 + .05, x + w / 2 - .05, s.y1 - .09, s.y1 - .07, zz - h / 2 + .05, zz + h / 2 - .05, flat('#d8ecec', .2))
    s.shelf(s.x0 + .1, s.x1 - .1, 1.32, .34)
    s.goods(s.x0 + .2, s.x1 - .2, 1.32, colors=('#5ab0a8', '#e8d8b0', '#4a7ab8', '#d87a4a', '#a8d0c0'), kind='bottle', h=(.16, .32), gap=.08)
    f.done()
    # ---- the glass: evening in one half, soap in the other
    xa, xc, xb, za, zb = X(83.5), X(CUT), X(192.5), Z(195.5), Z(146.5)
    dm = .27                                                                   # the mirror picture hangs a hand behind the pane, so that the boy stands before it
    o = card(mirror_pic(), (xa + xc) / 2, (Z(195.5, dm) + Z(146.5, dm)) / 2, xc - xa, zb - za, y=dm, glow=1.9, name='card noink flat')
    o.visible_shadow = False
    ghost('duke', X(111), dm - .02, Z(214, dm), 'carry', 0, .92, .72)
    q = G('dusk noink flat')                                                   # what one sees through the letters
    q.quad(xc, xb, za, zb, .10, flat('#4a3252', .9))
    q.build()
    o = card(soap_pic(), (xc + xb) / 2 + .02, (za + zb) / 2, xb - xc, zb - za, y=.012, glow=.25, name='card sharp flat noink')
    o.visible_shadow = False
    # ---- the boy inside, on a box, and what he has found
    person('townc', X(103), .14, .50, 'carry', 0, flip=True, dress=3, k=.62, glow=.35)
    card(hand(('< YOU MISSED', 'A SPOT'), '#fffbe8', '#c8302e', 420, 190), X(97.5), Z(164.5, .1), .80, .36, y=.10, rot=.07, glow=.25, name='card sharp')
    g = G('spot')
    for dx, dz, q in ((0, 0, .085), (.07, .04, .05), (-.06, .05, .055), (.02, -.07, .05)):
        g.lathe([(q, 0), (q * .7, -.02), (0, -.03)], X(88) + dx, .0, Z(171) + dz, flat('#ffffff', .5), 14, 'y')
    g.tube([(X(88), -.012, Z(171)), (X(88) + .01, -.012, Z(177))], .014, flat('#ffffff', .5), 6)
    g.build()
    # ---- Duke with his tool
    d = D(222)
    person('duke', X(131), d, 0, 'carry', 0, glow=.1)
    g = G('squeegee')
    hx, hz = X(138), Z(166, d)
    bx, bz = X(CUT + .5), 0.
    p0, p1 = (hx - .10, d - .03, hz - .16), (X(CUT) - .02, -.10, Z(155, -.1))
    g.tube([p0, p1], .034, wood('#d8a860'), 8)
    g.box(X(CUT) - .05, X(CUT) + .0, -.13, -.04, Z(166, -.1), Z(147, -.1), paint('#e8b030', .4, 0., .1))
    g.box(X(CUT) - .0, X(CUT) + .06, -.12, -.03, Z(166.5, -.1), Z(146.5, -.1), rubber())
    g.build()
    # ---- a very small bucket
    db = D(224)
    g = G('bucket')
    x = X(153)
    g.lathe([(0, 0), (.10, 0), (.135, .24), (.145, .24), (.145, .26), (.12, .26)], x, db, 0, paint('#3a78c0', .4, .3, .3), 20)
    g.tube([(x + .14 * math.cos(t), db - .02, .24 + .16 * math.sin(t)) for t in (i * math.pi / 10 for i in range(11))], .009, steel(), 5)
    g.build()
    g = G('foam noink')
    r = random.Random(2)
    for k in range(22):
        g.ball(x + r.uniform(-.12, .12), db + r.uniform(-.08, .08), .26 + r.uniform(0, .07), r.uniform(.03, .06), flat('#fafaff', .4), 8)
    for k in range(34):
        g.ball(X(r.uniform(134, 182)), D(r.uniform(218, 229)), .0, r.uniform(.03, .10), flat('#f4f4ff', .4), 8, rz=.02)
    g.build()
    g = G('duck')
    g.ball(x - .02, db - .06, .37, .06, flat('#ffd028', .4), 12, rz=.045)
    g.ball(x + .03, db - .06, .43, .04, flat('#ffd028', .4), 12)
    g.lathe([(.018, 0), (0, .035)], x + .085, db - .06, .425, flat('#f07820', .4), 8)
    g.build()
    # ---- the list
    rows = ('WINDOWS', 'LUCKY SPOON', 'SUDS & DUDS', "ROSIE'S", "ROSIE'S AGAIN", 'BELL MART', 'PAWN SHOP', 'PANE & SONS')
    card(hand(rows, '#f8f0d4', ('#c8302e',) + ('#2a2430',) * 7, 300, 440, struck=(1, 2, 3, 4, 5, 6), sc='#3a6ac0'), X(61.5), Z(166), .92, 1.36, y=-.02, rot=.03, name='card sharp')
    g = G('tape noink')
    for s_ in (-1, 1):
        g.rbox(X(61.5) + s_ * .40, -.034, Z(166) + .64 + .012 * s_, .16, .004, .06, 0, flat('#d8b868', .4))
    g.build()
    f = Face(-20, 300, 40, name='pipes')
    f.pipe(204, 40)
    f.g.build()
    # ---- in front: the next panes in their crate, a cat who does not trust foam
    g = G('crate')
    dd = D(241)
    WD = wood('#c89a5c')
    for k in range(3):
        g.box(X(180), X(214), dd, dd + .04, .06 + k * .3, .28 + k * .3, WD)
    for u in (181, 204):
        g.box(X(u), X(u) + .1, dd - .03, dd, 0, .98, WD)
    for k in range(4):
        g.box(X(184), X(212), dd + .10 + k * .09, dd + .12 + k * .09, .1, 1.06, glass(refl=.25, dirt=.0))
    g.build()
    text('GLASS', X(194), .43, .17, flat('#8a2a20'), font='StardosStencil-Bold.ttf', y=dd - .006, ext=.003, name='t sharp')
    g = G('cat')
    st.cat(g, 78, D(226), 0, '#3a3040')
    g.build()
    pottery(g := G('pot'), X(206), -.3, 0, .16, 'flowers')
    g.build()
