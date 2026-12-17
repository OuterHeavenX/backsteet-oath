"""Backstreet Oath env v2 -- Number 9, the last Line 4 train (side-quest chain "The Last Run", docs/SIDE_CHAINS.md).

Three cars of a 1960s subway train, seen from the aisle: maroon and cream like Otis's photo, tan vinyl benches,
chrome poles and straps, sliding doors on the far side. The windows are cut out of the base (transparent glass with
a faint tint and a reflection streak); behind them sits the `tunnel` layer, a repeat layer that gen_env2.py marks
with "scroll", so the tunnel streams past while the cars stand still (game/scripts/core/room_visuals.gd).

Registered with gen_env2.py: facade `train_car` (one per car; f["car"] 1..3, the last one ends in the motorman's
cab), ground `train_floor`, and ROOM_MID['ul_train'] -> tunnel().
"""
import numpy as np

from raster import Canvas, C, mix, shade, light, rng_of, value_noise
import kit
from kit import M, MAJOR, DETAIL
from room import FACADE_BOTTOM as FB, H
from common import facade
import grounds2
from under import retro_ad

MAROON = '#6e2028'
MAROON_D = '#4a141a'
CREAM = '#eadcbc'
CREAM_D = '#cbbb98'
VINYL = '#b27a48'
CHROME = '#c8ccc8'
WIN_Y0, WIN_Y1 = 66, 146      # window band (world units)
TUNNEL_Y = 56                 # where the tunnel layer starts (room.json layer "y")
TUNNEL_H = 100


def glass(R, x, y, w, h, r=4.0):
    """A window: rubber gasket, then cut through to the tunnel layer, then faint glass and one reflection."""
    cv = R.cv
    cv.rect(x - 2.4, y - 2.4, w + 4.8, h + 4.8, C('#2a2a2c'), ink=C('#0a0a0c'), iw=DETAIL)
    cv.rect(x - 1.0, y - 1.0, w + 2.0, h + 2.0, C(CHROME))
    cv.rect(x - 1.0, y - 1.0, w + 2.0, 0.8, C('#ffffff'), a=0.6)
    mk = cv.rect_mask(x, y, w, h)
    cv.paint(mk, C('#000000'), mode='erase')
    cv.paint(mk, C('#9ab8b4'), a=0.13, mode='over')
    # one diagonal reflection streak and a soft top sheen
    cv.fill_poly([(x + w * 0.18, y), (x + w * 0.34, y), (x + w * 0.12, y + h), (x - w * 0.04, y + h)], C('#e8fff8'),
                 a=0.07)
    cv.vgrad(x, y, w, h * 0.3, [C('#ffffff', 40), C('#ffffff', 0)])


def door(R, x, w=50):
    """Sliding double doors on the far side, with tall windows."""
    cv = R.cv
    y0 = WIN_Y0 - 6
    kit.proud_shadow(cv, x, y0, w, FB - y0, 2.0, a=0.3)
    cv.rect(x - 3, y0 - 3, w + 6, FB - y0 + 3, C('#3a3a3c'), ink=C('#0e0e10'), iw=MAJOR)
    for k in range(2):
        lx = x + k * w / 2
        cv.rect(lx, y0, w / 2, FB - y0, C(CREAM_D), ink=C('#2a2420'), iw=DETAIL)
        cv.hgrad(lx, y0, w / 2, FB - y0, [C('#ffffff', 30), C('#000000', 0), C('#000000', 30)], mode='atop')
        glass(R, lx + 4, WIN_Y0 + 6, w / 2 - 8, 62)
        cv.rect(lx + 3, 150, w / 2 - 6, 3, C(MAROON))
    cv.rect(x + w / 2 - 0.6, y0, 1.2, FB - y0, C('#141414'))
    cv.text('STAND CLEAR', 'cond', 2.6, x + w / 2, 160, C('#c8302a'), 'mm')
    cv.rect(x - 4, FB - 3, w + 8, 3, C('#8a8e88'), ink=C('#1a1e1a'), iw=DETAIL)
    for k in range(int(w / 3) + 2):
        cv.rect(x - 3 + k * 3, FB - 2.4, 1.0, 1.8, C('#5a5e58'))
    # chrome poles either side
    for px in (x - 9, x + w + 9):
        pole(R, px)


def pole(R, x):
    cv = R.cv
    cv.rect(x - 1.3, 26, 2.6, FB - 26, C(CHROME), ink=C('#3a3e3a'), iw=0.4)
    cv.rect(x - 0.8, 26, 0.6, FB - 26, C('#ffffff'), a=0.7)
    cv.ellipse(x, FB, 3.2, 1.0, C('#6a6e6a'))


def bench(R, x, w, seed=0):
    """A longitudinal bench under the windows: tan vinyl, one cushion per seat, heater grille below."""
    cv = R.cv
    rs = rng_of('bench', seed)
    seat = 26.0
    n = max(1, int(w // seat))
    sw = w / n
    for k in range(n):
        sx = x + k * sw
        cv.rect(sx + 0.6, 158, sw - 1.2, 36, C(VINYL), ink=C('#3a2414'), iw=DETAIL)
        cv.vgrad(sx + 0.6, 158, sw - 1.2, 36, [C('#ffffff', 40), C('#000000', 0), C('#000000', 50)], mode='atop')
        for t in range(3):
            cv.rect(sx + 3 + t * (sw - 6) / 3 + (sw - 6) / 6, 162, 0.6, 28, C('#8a5a32'), a=0.6)
        if rs.random() < 0.3:
            cv.ellipse(sx + rs.uniform(6, sw - 6), rs.uniform(166, 186), rs.uniform(2, 4), rs.uniform(1, 2),
                       C('#5a3a20'), a=0.35)
        cv.rect(sx + 0.3, 193, sw - 0.6, 8, C(shade(C(VINYL), 0.86)), ink=C('#3a2414'), iw=DETAIL)
        cv.rect(sx + 0.3, 193, sw - 0.6, 1.2, C('#e8b884'), a=0.7)
    cv.rect(x, 201, w, FB - 201, C('#3a3434'), ink=C('#141010'), iw=DETAIL)
    xx = x + 2
    while xx < x + w - 2:
        cv.rect(xx, 203.5, 1.6, FB - 206, C('#1a1616'))
        xx += 4
    cv.vgrad(x, FB - 2, w, 2, [C('#000000', 0), C('#000000', 90)])


def straps(R, x0, w):
    """Grab rail along the ceiling with hanging straps."""
    cv = R.cv
    cv.rect(x0, 29, w, 1.8, C(CHROME), ink=C('#3a3e3a'), iw=0.4)
    rs = rng_of('straps', int(x0))
    xx = x0 + 10
    while xx < x0 + w - 6:
        sway = rs.uniform(-0.8, 0.8)
        cv.line([(xx, 31), (xx + sway, 40)], 0.9, C('#2a2a2c'))
        cv.ellipse(xx + sway, 42.5, 2.4, 2.6, None, ink=C('#d8d0c0'), iw=1.0)
        xx += 18


def ceiling(R, x0, w):
    cv = R.cv
    cv.vgrad(x0, 0, w, 26, [C('#bfb294'), C(CREAM), C(CREAM_D)])
    cv.rect(x0, 24, w, 2, C('#a89a7c'))
    # one long light diffuser down the car, in segments
    xx = x0 + 18
    while xx < x0 + w - 30:
        seg = 54
        cv.rect(xx, 9, seg, 6, C('#f8f4e0'), ink=C('#8a8270'), iw=DETAIL, em=1.0)
        cv.rect(xx + 1, 10, seg - 2, 1.4, C('#ffffff'), em=1.0)
        cv.radial(xx + seg / 2, 20, seg * 0.8, 18, C('#fff4d8'), a=0.16, mode='add')
        R.glow(xx + seg / 2, 13, seg * 0.9, '#fff2d6', 0.26, 'fluor')
        R.light(xx + seg / 2, 280, seg * 1.3, 60, '#fff0d8', 0.08)
        xx += seg + 16
    # vent grilles
    for k, vx in enumerate(np.arange(x0 + 60, x0 + w - 40, 120)):
        cv.rect(vx, 2, 26, 4, C('#9a8e74'), ink=C('#5a5242'), iw=0.4)
        for t in range(6):
            cv.rect(vx + 2 + t * 4, 2.8, 2, 2.4, C('#5a5242'))


def end_wall(R, x, side, cab=False, car_no=9):
    """The end of a car: a bulkhead with a door window (or the cab partition at the front of the train)."""
    cv = R.cv
    w = 22
    bx = x if side > 0 else x - w
    cv.rect(bx, 0, w, FB, C(MAROON_D), ink=C('#140608'), iw=MAJOR)
    cv.hgrad(bx, 0, w, FB, [C('#000000', 60), C('#000000', 0), C('#000000', 60)], mode='atop')
    cv.rect(bx + 3, 30, w - 6, FB - 30, C(MAROON), ink=C('#200a0c'), iw=DETAIL)
    if cab:
        glass(R, bx + 5, 46, w - 10, 50)
        cv.rect(bx + 2, 104, w - 4, 12, C(CREAM), ink=C('#2a2420'), iw=DETAIL)
        cv.text('MOTORMAN', 'cond', 2.4, bx + w / 2, 110, C('#2a2420'), 'mm')
        cv.ellipse(bx + (4 if side < 0 else w - 4), 150, 1.4, 1.4, C('#d8c070'))
    else:
        glass(R, bx + 5, 50, w - 10, 64)
        cv.text(str(car_no), 'sign', 14, bx + w / 2, 140, C(CREAM), 'mm')
    cv.rect(bx, FB - 6, w, 6, C('#2a2a2c'))


def gangway(R, x):
    """Between two cars: the bellows and the two end bulkheads."""
    cv = R.cv
    cv.rect(x - 6, 0, 12, FB, C('#1a1a1c'))
    for k in range(int(FB / 6)):
        cv.rect(x - 6, k * 6, 12, 2.4, C('#2e2e30'))
    end_wall(R, x - 6, -1, car_no=9)
    end_wall(R, x + 6, 1, car_no=9)


@facade("train_car")
def f_train_car(R, x0, w, f):
    cv = R.cv
    car = int(f.get('car', 1))
    ceiling(R, x0, w)
    # ad band and the cream upper wall
    cv.rect(x0, 26, w, 40, C(CREAM), ink=C('#6a5e48'), iw=DETAIL)
    cv.vgrad(x0, 26, w, 40, [C('#000000', 30), C('#000000', 0)], mode='atop')
    kinds = ['air', 'cola', 'ride']
    for k, ax in enumerate(np.arange(x0 + 30, x0 + w - 60, 74)):
        if any(abs(ax + 24 - (x0 + dx + 25)) < 46 for dx in (90, 340)):
            continue
        retro_ad(R, ax, 31, 48, 24, kinds[(k + car) % 3], seed=int(ax) + car, peel=False)
    # the maroon lower wall with a cream pinstripe
    cv.rect(x0, WIN_Y0 - 4, w, FB - WIN_Y0 + 4, C(CREAM), ink=None)
    cv.rect(x0, 148, w, FB - 148, C(MAROON))
    cv.vgrad(x0, 148, w, FB - 148, [C('#ffffff', 26), C('#000000', 0), C('#000000', 60)], mode='atop')
    cv.rect(x0, 150, w, 1.2, C('#e8c890'))
    kit.weather(cv, x0, 26, w, FB - 26, 900 + car, soot=0.12, blotch=0.12, streak=False)
    # windows between the doors, doors, benches
    doors = [x0 + 90, x0 + 340]
    spans = [(x0 + 24, x0 + 72), (x0 + 158, x0 + 322), (x0 + 408, x0 + w - 24)]
    if car == 3:
        spans[-1] = (x0 + 408, x0 + w - 32)
    for a, b in spans:
        n = max(1, int(round((b - a) / 78)))
        ww = (b - a - (n - 1) * 8) / n
        for k in range(n):
            glass(R, a + k * (ww + 8), WIN_Y0, ww, WIN_Y1 - WIN_Y0)
        bench(R, a - 6, b - a + 12, seed=int(a))
    for dx in doors:
        door(R, dx)
    straps(R, x0, w)
    # route strip over each door
    for dx in doors:
        cv.rect(dx - 18, 52, 86, 9, C('#f4ecd8'), ink=C('#2a2420'), iw=DETAIL)
        cv.rect(dx - 16, 56, 82, 1.0, C('#c8302a'))
        for k, t in enumerate(('KESSLER', 'CANAL', 'RIVERSIDE', 'SHORE')):
            px = dx - 14 + k * 26
            cv.ellipse(px, 56.5, 1.3, 1.3, C('#f4ecd8'), ink=C('#c8302a'), iw=0.6)
            cv.text(t, 'cond', 2.0, px, 59.6, C('#2a2420'), 'mm')
        cv.text('LINE 4', 'sign', 3.4, dx + 25, 47, C(MAROON), 'mm')
    # car ends
    if car == 1:
        end_wall(R, x0, 1, car_no=9)
    else:
        gangway(R, x0)
    if car == 3:
        end_wall(R, x0 + w, -1, cab=True)
    R.ambient.append({"type": "dust_motes", "x": float(x0 + 120), "y": 40.0, "w": 240, "h": 160})


def g_train_floor(R, x, w):
    """Ribbed rubber floor, a little worn down the middle; steel plates where the cars join."""
    cv = R.cv
    cv.vgrad(x, FB, w, H - FB, [C('#4a4844'), C('#5e5a54'), C('#4e4a46')])
    y = FB + 2.0
    gap = 2.2
    while y < H:
        cv.rect(x, y, w, 0.7, C('#2e2c2a'), a=0.55)
        cv.rect(x, y + 0.7, w, 0.5, C('#7a766e'), a=0.35)
        y += gap
        gap *= 1.045
    mk = cv.rect_mask(x, 240, w, 90)
    cv.paint(mk, C('#8a8478'), a=0.10)
    rs = R.rng('tfl')
    for _ in range(int(w / 40)):
        cv.ellipse(rs.uniform(x, x + w), rs.uniform(226, 340), rs.uniform(2, 6), rs.uniform(0.6, 1.4),
                   C('#2a2624'), a=0.25)
    for jx in (480, 960):
        if x <= jx < x + w:
            cv.fill_poly([(jx - 12, FB), (jx + 12, FB), (jx + 16, H), (jx - 16, H)], C('#7a7e7a'),
                         ink=C('#2a2e2a'), iw=DETAIL)
            for k in range(int((H - FB) / 5)):
                yy = FB + 2 + k * 5
                for t in range(-2, 3):
                    cv.rect(jx + t * 5 - 1.2, yy, 2.4, 1.0, C('#a8aca8'), a=0.8)
    grounds2.wall_contact(R, x, w, FB, a=110)
    cv.vgrad(x, 344, w, H - 344, [C('#000000', 40), C('#000000', 120)])
    R.reflect.append({"rect": [float(x), 232.0, float(w), 110.0], "alpha": 0.06})


grounds2.GROUNDS2['train_floor'] = g_train_floor


def tunnel(W=1024):
    """The tunnel wall seen from a moving train: concrete smeared sideways, cable runs, ribs and lamps as streaks.
    Drawn on a 1024-unit loop (one 2048 tx texture; repeat layers take a single file)."""
    cv = Canvas(W, TUNNEL_H, 2)
    cv.vgrad(0, 0, W, TUNNEL_H, [C('#0c100e'), C('#1a201c'), C('#141816'), C('#0a0c0a')])
    tw, th = int(W * 2), int(TUNNEL_H * 2)
    n = value_noise(tw, th, 90, 7701, octaves=2)
    n = np.repeat(n.mean(axis=1, keepdims=True), tw, axis=1) * 0.6 + n * 0.4      # smear along the travel
    mk = cv.rect_mask(0, 0, W, TUNNEL_H)
    base = np.array([0.08, 0.1, 0.09], np.float32)
    def smear(X, Y):
        v = n[np.clip((Y * 2).astype(np.int64), 0, th - 1), np.clip((X * 2).astype(np.int64), 0, tw - 1)]
        return np.clip(base[None, None, :] * (0.7 + 0.8 * v[..., None]), 0, 1)
    cv.texture(mk, smear, mode='over')
    # cable runs (sharp: they run with the train)
    for k, cy in enumerate((22, 26, 29, 78)):
        cv.rect(0, cy, W, 1.4 if k < 3 else 2.2, C(['#2a2420', '#1e2630', '#30281c', '#3a3a34'][k]))
        cv.rect(0, cy, W, 0.4, C('#6a6a60'), a=0.5)
    rs = rng_of('tunnel', 3)
    # ribs, smeared
    for rx in np.arange(40, W, 128):
        rx = rx + rs.uniform(-12, 12)
        cv.hgrad(rx - 18, 0, 36, TUNNEL_H, [C('#000000', 0), C('#000000', 120), C('#000000', 0)])
        cv.hgrad(rx - 26, 0, 20, TUNNEL_H, [C('#3a443e', 0), C('#3a443e', 60), C('#3a443e', 0)])
    # lamps: warm streaks with a halo
    for lx in (160, 540, 860):
        cv.ellipse(lx, 40, 46, 3.2, C('#ffd890'), em=1.0)
        cv.ellipse(lx, 40, 22, 1.4, C('#fff8e0'), em=1.0)
        cv.radial(lx, 42, 120, 34, C('#ffc070'), a=0.32, mode='addfree')
        cv.radial(lx, 60, 90, 40, C('#ffb060'), a=0.12, mode='addfree')
    # one signal: a red streak and its glow
    cv.ellipse(700, 64, 18, 1.6, C('#ff4030'), em=1.0)
    cv.radial(700, 64, 50, 16, C('#ff4030'), a=0.25, mode='addfree')
    # a work-crew chalk number going by
    cv.text('L4  09', 'cond', 6, 330, 60, C('#c8c4b0'), 'mm', a=0.35)
    return cv
