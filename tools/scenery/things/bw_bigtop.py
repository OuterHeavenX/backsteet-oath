"""What scenes of the Big Top move about. make.py thing bw_bigtop [company] --final

company    the ten guests of the season hand in hand with their hats on, 420 x 72, its upper left corner is the anchor and lies at (430, 168):
           0 they stand, 1 they bow (everybody in their own way; Otto's hat falls off and Duke catches it), 2 all arms up, 3 they wave"""
import hashlib
import json
import os

import bpy
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from kit import bigtop as bt
from scn.all import *

DEN = bt.DEN
BASE = 69.5                                                                     # their feet, units below the upper edge
# figure, x in the room, what they wear, how deep and how they bow, arm in the air: near, far
COMPANY = (
    ('rhea', 448, dict(hat=('p_rain', 'brown')), dict(lean=34., tilt=14.)),
    ('lou', 485, dict(hat=('p_rain', 'brown')), dict(lean=46., tilt=20.)),
    ('duke', 527, dict(hat=('p_chef', 'white')), dict(lean=16., tilt=2., look=(1., -.6), expr='surprised')),
    ('otto', 576, dict(hat=('p_bowler', 'brown')), dict(lean=52., tilt=18.)),
    ('jett', 618, dict(hat=('p_goggles', 'brown')), dict(lean=40., tilt=-16., expr='wry')),
    ('mae', 661, dict(hat=None), dict(lean=26., tilt=10.)),
    ('kowal', 702, dict(hat=('p_nightcap', 'blue')), dict(lean=9., tilt=16., expr='tired')),
    ('strands_heavy', 749, {}, dict(lean=44., tilt=22.)),
    ('birdie', 798, dict(hat=('p_crown51', 'yellow')), dict(lean=20., tilt=-8., expr='laugh')),
    ('walter', 834, {}, dict(lean=30., tilt=12.)))


def _poses(j):
    who, u, over, bow = COMPANY[j]
    left = (u - COMPANY[j - 1][1]) / 2 if j else 15.
    right = (COMPANY[j + 1][1] - u) / 2 if j < 9 else 13.
    base = dict(act=True, hip=(0., -17.2), lean=1., tilt=-4., fn=(4., 0.), ff=(-4., 0.), hand_n='relax', hand_f='relax', eb_n='down', eb_f='down',
                hn=(right, -21.), hf=(-left, -21.), expr='happy' if j % 3 else 'grin', look=(1., 0.))
    if who == 'kowal':
        base['expr'] = 'smile'
    if who == 'walter':                                                           # the last one in the row holds nobody on this side
        base['hn'] = (5., -17.)
    stand = dict(base)
    b = dict(base, hip=(-2.2, -16.8), hn=(right if who != 'walter' else 4., -19.), hf=(-left, -19.), **{k: v for k, v in bow.items()})
    if who == 'duke':
        b['hn'] = (13., -40.)
        b['hand_n'] = 'open'
    up = dict(base, hn=(right * .72, -48.), hf=(-left * .72, -47.), tilt=-9., expr='laugh', hand_n='fist', hand_f='fist')
    w = dict(base, tilt=-6., expr='happy', hand_n='open')
    if j % 2:
        w.update(hn=(12., -46. + j % 3), hf=(-7., -22.))
    else:
        w.update(hn=(14.5, -41. - j % 3), hf=(-8., -22.))
    return [stand, b, up, w]


def _picture(i):
    im = Image.new('RGBA', (420 * DEN, 72 * DEN), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(sh)
    for who, u, *_ in COMPANY:
        x, y = (u - 430) * DEN, BASE * DEN
        d.ellipse((x - 13 * DEN, y - 3 * DEN, x + 13 * DEN, y + 3.4 * DEN), fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(1.4 * DEN))
    dark = Image.new('RGBA', im.size, (40, 18, 40, 0))
    dark.putalpha(sh)
    for j in (0, 9, 1, 8, 2, 7, 6, 4, 5, 3):
        who, u, over, _ = COMPANY[j]
        o = {k: v for k, v in over.items() if not (who == 'otto' and i == 1 and k == 'hat')}
        if who == 'otto' and i == 1:
            o['hat'] = None
        pic, ox, oy, head, hand = bt.fig(who, _poses(j)[i], o)
        if who == 'mae':                                                          # her feathers are taller than the drawing board of the figures
            f = Image.open(os.path.join(HERE_HATS, 'feathers.png')).convert('RGBA')
            k = DEN / 2
            f = f.resize((round(f.width * k * .92), round(f.height * k * .92)), Image.LANCZOS)
            a, b = FEATHERS
            big = Image.new('RGBA', (pic.width + 160, pic.height + 160), (0, 0, 0, 0))
            big.alpha_composite(pic, (80, 80))
            ox, oy = ox + 80, oy + 80
            bt._paste(big, f, ox + head[0] + a * k * .92, oy + head[1] + b * k * .92)
            pic = big
        k = .93 if who == 'duke' else .97 if who in ('mae', 'otto') else 1.             # nobody's hat may touch the upper edge
        if k != 1.:
            pic, ox, oy, hand = pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS), ox * k, oy * k, (hand[0] * k, hand[1] * k)
        bt._paste(im, pic, (u - 430) * DEN - ox, BASE * DEN - oy)
        if who == 'duke' and i == 1:                                             # he has it already
            hat = Image.open(os.path.join(HERE_HATS, 'bowler.png')).convert('RGBA')
            hat = hat.resize((hat.width * DEN // 2, hat.height * DEN // 2), Image.LANCZOS).rotate(-24, Image.BICUBIC, expand=True)
            caught = (hat, (u - 430) * DEN + hand[0] - hat.width * .42, BASE * DEN + hand[1] - hat.height * .62)
    if i == 1:
        bt._paste(im, *caught)
    a = np.asarray(im, np.float32) / 255
    al = a[..., 3]
    m = Image.fromarray((al * 255).astype('uint8'))
    s = np.asarray(ImageChops.offset(m, 0, round(1.2 * DEN)).filter(ImageFilter.GaussianBlur(.35 * DEN)), np.float32) / 255
    rgb = a[..., :3] * np.array([1., .95, .90]) + (np.clip(al - s, 0, 1) * .55)[..., None] * np.array([1., .85, .55])
    out = Image.fromarray((np.concatenate([np.clip(rgb, 0, 1), a[..., 3:]], -1) * 255 + .5).astype('uint8'))
    dark.alpha_composite(out)
    p = os.path.join(bt.DIR, 'company_' + hashlib.md5(dark.tobytes()).hexdigest()[:16] + '.png')
    if not os.path.exists(p):
        dark.save(p)
    return p


HERE_HATS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'game', 'assets', 'sprites', 'hats')


with open(os.path.join(HERE_HATS, 'hats.json')) as _fh:
    FEATHERS = json.load(_fh)['feathers']


def company(K, i):
    bt.figures([bt._job(COMPANY[j][0], q, dict(COMPANY[j][2]) if COMPANY[j][0] != 'otto' or n != 1 else dict(hat=None)) for j in range(10) for n, q in enumerate(_poses(j))])
    bt.lit_card(_picture(i), K.u, K.y, 420, 72, -1.0, 1.22, 'company')


THINGS = dict(company=dict(fn=company, room='bw_bigtop@show', u=430, y=168, cell=(0, 420, 0, 72), frames=4, cut=True))
