"""Backstreet Oath env v2 -- Rosie's Records (Tess Navarro's story, docs/TESS_STORY.md).

Three facades:
  records_interior  int_records: the shop floor, LP walls and crates, the 1620 AM radio booth on the left
                    (Tess stands in front of its glass, story.gd TESS_BOOTH), the stairs up on the right (door x 588)
  roof_night        oq_roof: Rosie's roof at night over the Old Quarter, the antenna mast, string lights, two chairs
  record_shop       Kettle Street with the shutter up (same block as oq.closed_shop). Not used by rooms.json: it is
                    rendered into the story-gated overlay by records_front.py.
"""
import math

from raster import C, mix, shade, light, rng_of
import kit
from kit import M, MAJOR, DETAIL, window, door, cornice, parapet, brick_wall, neon_text, painted_text, poster, tag, \
    cable, string_lights, plywood
from room import FACADE_BOTTOM as FB, INT_WALL_BOTTOM as WB, light_pool, sun_rim
from common import facade
from interiors import room_shell, pendant

COVERS = ['#e84a3a', '#f8d040', '#3aa0d8', '#5ac06a', '#f4f0e8', '#c05ab0', '#ff8a3a', '#2a2a34', '#7ad8d0',
          '#a83a5a', '#e8c8a0', '#4a5ad8']


def lp_cover(cv, x, y, s, rs, tilt=0.0):
    """One album sleeve, face out: a flat colour with a simple graphic (circle, stripes, a face or a word block)."""
    c = C(rs.choice(COVERS))
    cv.rect(x, y, s, s, c, ink=shade(c, 1.9), iw=0.5)
    k = rs.randrange(5)
    c2 = C(rs.choice(COVERS))
    if k == 0:
        cv.ellipse(x + s / 2, y + s / 2, s * 0.3, s * 0.3, c2)
    elif k == 1:
        for j in range(3):
            cv.rect(x, y + s * (0.2 + j * 0.25), s, s * 0.1, c2)
    elif k == 2:
        cv.ellipse(x + s / 2, y + s * 0.45, s * 0.2, s * 0.24, C('#e8b890'))
        cv.rect(x + s * 0.25, y + s * 0.7, s * 0.5, s * 0.3, c2)
    elif k == 3:
        cv.rect(x + s * 0.12, y + s * 0.12, s * 0.76, s * 0.22, c2)
    else:
        cv.fill_poly([(x, y + s), (x + s, y + s * 0.3), (x + s, y + s)], c2)
    cv.rect(x, y, s, s * 0.08, light(c, 1.3), a=0.5)


def lp_crate(cv, x, yb, w, h, rs):
    """A wooden crate of LPs seen from the front: spines along the top, a stencilled side."""
    wm = M(C('#8a5a32'))
    for k in range(int(w / 1.6)):
        sx = x + 1 + k * 1.6
        if sx > x + w - 2:
            break
        c = C(rs.choice(COVERS))
        sh = rs.uniform(5, 9)
        cv.rect(sx, yb - h - sh + 2, 1.4, sh, c, ink=shade(c, 1.8), iw=0.25)
    cv.rect(x, yb - h, w, h, wm.b, ink=wm.i, iw=DETAIL)
    for yy in (yb - h + h / 3, yb - h + 2 * h / 3):
        cv.rect(x, yy, w, 0.5, wm.d, a=0.7)
    cv.rect(x, yb - h, w, 0.8, wm.l, a=0.7)


def booth(R, x, w):
    """The 1620 AM booth: a plywood partition with a big window, the transmitter rack and mic inside."""
    cv = R.cv
    top = 44
    fm = M(C('#6a4a32'))
    cv.rect(x, top, w, WB - top, fm.b, ink=fm.i, iw=MAJOR)
    kit.wood_grain(cv, x, top, w, WB - top, fm.b, 1620, a=0.12)
    # the window into the booth
    gx, gy, gw, gh = x + 8, top + 22, w - 34, 70
    cv.rect(gx - 2, gy - 2, gw + 4, gh + 4, C('#2a1c14'), ink=C('#0e0806'), iw=MAJOR)
    cv.vgrad(gx, gy, gw, gh, [C('#2a2234'), C('#1a1420')])
    # acoustic foam on the back wall (egg-crate dots)
    for yy in range(int(gy + 3), int(gy + 40), 4):
        for xx in range(int(gx + 3), int(gx + gw - 2), 4):
            cv.ellipse(xx, yy, 1.2, 1.2, C('#3a3048'))
            cv.ellipse(xx - 0.3, yy - 0.3, 0.5, 0.5, C('#4e4260'), a=0.7)
    # transmitter rack (left, inside): steel cabinet with orange tube glow and a meter
    rx, ry = gx + 4, gy + 14
    cv.rect(rx, ry, 22, gh - 14, C('#4a4e56'), ink=C('#16181c'), iw=DETAIL)
    for k in range(3):
        cv.rect(rx + 3 + k * 6.5, ry + 6, 4, 9, C('#3a2a20'), ink=C('#140c08'), iw=0.4)
        cv.ellipse(rx + 5 + k * 6.5, ry + 10, 1.4, 3.0, C('#ff9a3a'), em=1.0)
        R.glow(rx + 5 + k * 6.5, ry + 10, 10, '#ff8a2a', 0.45, 'flame')
    cv.rect(rx + 3, ry + 22, 16, 8, C('#e8e0c8'), ink=C('#16181c'), iw=0.4)
    cv.line([(rx + 11, ry + 29), (rx + 15, ry + 24)], 0.4, C('#c83a2a'))
    cv.text('1620', 'cond', 3, rx + 11, ry + 36, C('#ffd060'), 'mm', em=1.0)
    for k in range(4):
        cv.ellipse(rx + 5 + k * 4, ry + 44, 1.2, 1.2, C('#a8acb4'), ink=C('#16181c'), iw=0.3)
    # mixing desk along the bottom of the window, faders and the VU meters (engine TV flicker)
    dy = gy + gh - 14
    cv.fill_poly([(gx + 28, dy + 14), (gx + 30, dy), (gx + gw - 2, dy), (gx + gw, dy + 14)], C('#3a3a42'),
                 ink=C('#121216'), iw=DETAIL)
    for k in range(9):
        fx = gx + 33 + k * ((gw - 40) / 9)
        cv.rect(fx, dy + 3, 0.6, 9, C('#141418'))
        cv.rect(fx - 1.2, dy + 4 + (k * 37 % 6), 3, 1.6, C(['#e8e0d0', '#e84a3a', '#f8d040'][k % 3]))
    vx, vy = gx + gw - 26, dy - 10
    cv.rect(vx, vy, 22, 8, C('#141210'), ink=C('#060504'), iw=0.4)
    cv.vgrad(vx + 1, vy + 1, 20, 6, [C('#f8e8a8'), C('#e8b858')], em=1.0)
    for k in range(2):
        cv.line([(vx + 6 + k * 10, vy + 7), (vx + 8 + k * 10, vy + 2)], 0.35, C('#1a1210'), em=1.0)
    kit.log(cv, {'type': 'window', 'rect': [vx + 1.0, vy + 1.0, 20.0, 6.0], 'lit': True, 'kind': 'tv'})
    # the microphone on a boom arm, red headphones on a hook
    mx = gx + gw * 0.62
    cv.line([(gx + gw - 4, gy + 6), (mx + 10, gy + 22), (mx, gy + 30)], 0.9, C('#2a2a30'))
    cv.ellipse(mx, gy + 33, 3.0, 4.6, C('#5a5a66'), ink=C('#14141a'), iw=DETAIL)
    for k in range(4):
        cv.rect(mx - 2.4, gy + 30.5 + k * 1.4, 4.8, 0.4, C('#2a2a30'))
    cv.line([(gx + 40, gy + 10), (gx + 40, gy + 16)], 0.5, C('#2a2a30'))
    cv.line([(gx + 36, gy + 20), (gx + 37, gy + 16), (gx + 43, gy + 16), (gx + 44, gy + 20)], 0.9, C('#8a8a96'))
    for hx in (gx + 36, gx + 44):
        cv.ellipse(hx, gy + 21, 1.8, 2.2, C('#d83a3a'), ink=C('#3a0a0a'), iw=0.4)
    # glass: warm lamp inside, a sheen, a taped set list
    cv.radial(gx + gw * 0.5, gy + 20, gw * 0.5, 30, C('#ffb060'), a=0.18, mode='add')
    cv.fill_poly([(gx + 6, gy), (gx + 16, gy), (gx + 4, gy + gh), (gx - 6 + 6, gy + gh)], C('#ffffff'), a=0.06)
    cv.rect(gx + gw - 14, gy + 4, 10, 13, C('#f4f0e0'), ink=C('#8a8070'), iw=0.3)
    for k in range(5):
        cv.rect(gx + gw - 12.5, gy + 6.5 + k * 2.1, 6 + (k * 3 % 3), 0.5, C('#3a3a6a'), a=0.8)
    cv.rect(gx + gw - 11, gy + 3.5, 4, 1.4, C('#e8e0b0'), a=0.8)
    R.glow(gx + gw / 2, gy + gh / 2, gw * 0.6, '#ffb060', 0.25, 'none')
    # booth door (right, narrow, porthole)
    bx = x + w - 22
    door(cv, bx, WB - 4, 18, 64, C('#5a3a26'), glass=False, lit=False, seed=1621, frame='#2a1c14', step=False,
         transom=False)
    cv.ellipse(bx + 9, WB - 50, 4, 4, C('#2a2234'), ink=C('#0e0806'), iw=DETAIL)
    cv.radial(bx + 9, WB - 50, 4, 4, C('#ffb060'), a=0.3, mode='add')
    # the ON AIR box above (unlit: the bulb comes on when the show does)
    ox, oy = x + w / 2 - 20, top + 4
    cv.rect(ox, oy, 40, 13, C('#1a1014'), ink=C('#060304'), iw=MAJOR)
    cv.rect(ox + 2, oy + 2, 36, 9, C('#5a1a1e'))
    cv.text('ON AIR', 'cond', 6.4, ox + 20, oy + 6.8, C('#a8444a'), 'mm')
    cv.rect(ox + 2, oy + 2, 36, 2, C('#ffffff'), a=0.08)
    # the show's hand-painted card on the partition
    cv.rect(gx, gy + gh + 6, gw, 16, C('#1e1a22'), ink=C('#0a080c'), iw=DETAIL)
    painted_text(cv, 'KETTLE STREET', gx + gw / 2, gy + gh + 10.5, 5.6, C('#f8d040'), shadow=False, tracking=0.6)
    painted_text(cv, 'AFTER DARK  1620 AM', gx + gw / 2, gy + gh + 17, 4.4, C('#f4f0e8'), shadow=False, tracking=0.5)
    kit.proud_shadow(cv, x, top, w, WB - top, 3.0, a=0.22)


def stairs_up(R, x, w):
    """The doorway to Tess's apartment and the roof: a narrow stair climbing to the left behind a frame."""
    cv = R.cv
    top = 70
    fm = M(C('#3a2418'))
    cv.rect(x - 3, top - 3, w + 6, WB - top + 3, fm.b, ink=fm.i, iw=MAJOR)
    cv.vgrad(x, top, w, WB - top, [C('#140c10'), C('#2a1c18')])
    n = 9
    for k in range(n):
        sy = WB - 4 - k * ((WB - top - 10) / n)
        sx = x + w - 2 - k * (w - 6) / n
        cv.rect(x, sy - 2.5, sx - x, 2.5, C('#5a3a26'), ink=C('#1a0e08'), iw=0.4)
        cv.rect(x, sy - 2.5, sx - x, 0.6, C('#8a6a4a'), a=0.8)
    cv.line([(x + w - 3, WB - 24), (x + 3, top + 8)], 1.0, C('#a8884a'), ink=C('#2a1a08'), iw=0.4)
    cv.radial(x + w * 0.3, top + 6, w * 0.6, 20, C('#ffcf8a'), a=0.25, mode='add')
    R.glow(x + w * 0.3, top + 8, 18, '#ffcf8a', 0.3, 'none')
    cv.rect(x + w / 2 - 13, top - 18, 26, 11, C('#f4ecd8'), ink=C('#3a2a1a'), iw=DETAIL)
    cv.text('PRIVATE', 'cond', 4.4, x + w / 2, top - 14.6, C('#a8283a'), 'mm')
    cv.text('that means you', 'cond', 2.6, x + w / 2, top - 10.2, C('#3a2a2a'), 'mm')
    R.drawn_doors.add('roof')


@facade("records_interior")
def f_records_interior(R, x0, w, f):
    cv = R.cv
    rs = R.rng('records')
    room_shell(R, x0, w, '#2c4a48', '#5a3424', wall_kind='paper', trim='#2a1810', rail_y=128, seed=91)
    # left: a wall of framed sleeves and a "NOW PLAYING" stand by the door
    for r in range(3):
        for k in range(4):
            fx, fy = x0 + 12 + k * 30, 30 + r * 30
            cv.rect(fx - 1.5, fy - 1.5, 25, 25, C('#1a1210'), ink=C('#060404'), iw=DETAIL)
            lp_cover(cv, fx, fy, 22, rs)
    cv.rect(x0 + 30, 134, 64, 10, C('#f4ecd8'), ink=C('#3a2a1a'), iw=DETAIL)
    cv.text('NOW PLAYING', 'cond', 5, x0 + 62, 139.4, C('#2a1a14'), 'mm')
    cv.rect(x0 + 50, 148, 24, 24, C('#1a1210'), ink=C('#060404'), iw=DETAIL)
    lp_cover(cv, x0 + 51.5, 149.5, 21, rng_of('np', 1))
    booth(R, x0 + 140, 124)
    # centre: the shop sign, face-out LP rack, crates under the rail
    painted_text(cv, "ROSIE'S RECORDS", x0 + 400, 24, 12, C('#f4e0a8'), shadow=True, tracking=0.7)
    cv.ellipse(x0 + 318, 24, 7, 7, C('#141018'), ink=C('#060406'), iw=DETAIL)
    for rr in (5.5, 4.0):
        cv.ellipse(x0 + 318, 24, rr, rr, None, ink=C('#3a3040'), iw=0.3)
    cv.ellipse(x0 + 318, 24, 2.2, 2.2, C('#e84a3a'))
    for r in range(3):
        cv.rect(x0 + 282, 60 + r * 22, 236, 1.6, C('#6a4a2a'), ink=C('#1e120c'), iw=0.4)
        k = 0
        xx = x0 + 286
        while xx < x0 + 510:
            lp_cover(cv, xx, 42 + r * 22, 17, rs)
            xx += 19 + (2 if k % 5 == 4 else 0)
            k += 1
    cv.rect(x0 + 296, 108, 70, 12, C('#e84a3a'), ink=C('#5a1410'), iw=DETAIL)
    cv.text('NEW ARRIVALS', 'cond', 5.4, x0 + 331, 114.4, C('#f8f0e0'), 'mm')
    cv.rect(x0 + 436, 108, 70, 12, C('#3aa0d8'), ink=C('#0e2a3a'), iw=DETAIL)
    cv.text('JAZZ  SOUL  FUNK', 'cond', 4.6, x0 + 471, 114.4, C('#f8f0e0'), 'mm')
    for cx in (x0 + 280, x0 + 318, x0 + 450, x0 + 488):
        lp_crate(cv, cx, WB - 4, 34, 14, rs)
    poster(cv, x0 + 360, 136, 16, 22, seed=1601, kind='gig')
    poster(cv, x0 + 420, 138, 15, 20, seed=1602, kind='boxing')
    # right: listening corner and the stairs
    cv.line([(x0 + 534, 60), (x0 + 534, 80)], 0.5, C('#2a2a30'))
    cv.line([(x0 + 529, 85), (x0 + 530, 80), (x0 + 538, 80), (x0 + 539, 85)], 1.0, C('#8a8a96'))
    for hx in (x0 + 529, x0 + 539):
        cv.ellipse(hx, 86, 2, 2.4, C('#2a2a34'), ink=C('#0a0a0e'), iw=0.4)
    cv.rect(x0 + 522, 92, 24, 8, C('#f4ecd8'), ink=C('#3a2a1a'), iw=0.4)
    cv.text('LISTEN', 'cond', 3.6, x0 + 534, 96.2, C('#2a1a14'), 'mm')
    stairs_up(R, x0 + 568, 40)
    cv.rect(x0 + 616, 120, 18, 26, C('#f4ecd8'), ink=C('#3a2a1a'), iw=DETAIL)
    for k in range(5):
        cv.rect(x0 + 618, 124 + k * 4, 14 - (k * 5 % 6), 0.8, C('#5a4a4a'), a=0.8)
    # warm pendants, and a little Christmas string Rosie never took down
    for px in (x0 + 230, x0 + 400, x0 + 560):
        pendant(R, px, 9, col='#c8902a', length=18)
    string_lights(cv, x0 + 270, 36, x0 + 530, 36, sag=6, step=9, seed=1603)
    R.light(x0 + 400, 262, 260, 60, '#ffb070', 0.10)
    R.ambient_level = 0.86


# ----------------------------------------------------------------------------- the roof
def skyline(R, x0, w, base, rs):
    cv = R.cv
    xx = x0 - 10
    while xx < x0 + w + 10:
        bw = rs.uniform(18, 46)
        bh = rs.uniform(26, 92)
        dark = C(rs.choice(['#1a1630', '#201a36', '#16142a']))
        cv.rect(xx, base - bh, bw, bh, dark)
        if rs.random() < 0.25:
            # water tower
            tx = xx + bw * 0.5
            cv.rect(tx - 6, base - bh - 14, 12, 10, dark)
            cv.fill_poly([(tx - 7, base - bh - 14), (tx, base - bh - 19), (tx + 7, base - bh - 14)], dark)
            for k in (-5, 4):
                cv.rect(tx + k, base - bh - 4, 1, 4, dark)
        for yy in range(int(base - bh + 4), int(base - 4), 6):
            for wx in range(int(xx + 3), int(xx + bw - 3), 5):
                if rs.random() < 0.32:
                    col = rs.choice(['#ffd88a', '#ffc070', '#ffe8b0', '#8ad8ff'])
                    cv.rect(wx, yy, 2, 2.6, C(col), a=rs.uniform(0.55, 1.0), em=1.0)
        xx += bw + rs.uniform(-2, 4)


def lawn_chair(cv, x, yb, col):
    m = M(C(col))
    cv.line([(x - 6, yb), (x + 5, yb - 10)], 0.7, C('#c8ccd4'))
    cv.line([(x + 6, yb), (x - 5, yb - 10)], 0.7, C('#c8ccd4'))
    cv.line([(x - 6, yb - 10), (x - 6, yb - 24)], 0.7, C('#c8ccd4'))
    cv.line([(x + 6, yb - 10), (x + 6, yb - 24)], 0.7, C('#c8ccd4'))
    for k in range(4):
        cv.rect(x - 6, yb - 23 + k * 3.2, 12, 2.2, m.b if k % 2 == 0 else C('#f4f0e8'), ink=m.i, iw=0.3)
    for k in range(3):
        cv.rect(x - 6, yb - 10 + k * 2.6, 12, 1.8, m.b if k % 2 else C('#f4f0e8'), ink=m.i, iw=0.3)


@facade("roof_night")
def f_roof_night(R, x0, w, f):
    cv = R.cv
    rs = R.rng('roofn')
    cv.vgrad(x0, 0, w, FB, [C('#0c0a20'), C('#1c1638'), C('#3a2650'), C('#6a3a62')])
    for _ in range(220):
        sx, sy = rs.uniform(x0, x0 + w), rs.uniform(4, 110)
        cv.ellipse(sx, sy, rs.uniform(0.25, 0.6), rs.uniform(0.25, 0.6), C(rs.choice(['#ffffff', '#ffe8c0', '#c8e0ff'])),
                   a=rs.uniform(0.3, 0.9), em=1.0)
    cv.ellipse(x0 + 96, 40, 11, 11, C('#f8f0d8'), em=1.0)
    cv.ellipse(x0 + 100, 37, 9.5, 9.5, C('#14102a'))
    cv.radial(x0 + 96, 40, 34, 34, C('#c8c0ff'), a=0.16, mode='add')
    R.glow(x0 + 96, 40, 40, '#d8d0ff', 0.3, 'none')
    # Neon Mile glow on the far right horizon, the river line bridge lights on the left
    cv.radial(x0 + w - 60, 170, 160, 60, C('#ff4ab0'), a=0.22, mode='add')
    skyline(R, x0, w, 186, rng_of('sky1', 1))
    for k in range(14):
        bx = x0 + 12 + k * 13
        cv.ellipse(bx, 150 + math.sin(k * 0.45) * 3, 0.8, 0.8, C('#ffe8a0'), em=1.0)
    # back parapet
    kit.brick_wall(cv, x0, FB - 26, w, 26, C('#5a3a3a'), seed=1620, soot=0.3)
    cv.rect(x0, FB - 28, w, 3, C('#8a8078'), ink=C('#1a1218'), iw=DETAIL)
    # the antenna mast (lattice), guy wires, red light on top
    ax, at = x0 + 476, 26
    for side in (-1, 1):
        cv.line([(ax + side * 7, FB - 28), (ax + side * 1.5, at)], 0.8, C('#8a8e9a'), ink=C('#1a1a22'), iw=0.3)
    yy = FB - 30
    k = 0
    while yy > at + 6:
        hw = 1.5 + (yy - at) / (FB - 28 - at) * 5.5
        nw = 1.5 + (yy - 12 - at) / (FB - 28 - at) * 5.5
        cv.line([(ax - hw, yy), (ax + nw, yy - 12)] if k % 2 == 0 else [(ax + hw, yy), (ax - nw, yy - 12)], 0.4,
                C('#8a8e9a'))
        cv.line([(ax - hw, yy), (ax + hw, yy)], 0.4, C('#8a8e9a'))
        yy -= 12
        k += 1
    cv.line([(ax, at), (ax, at - 14)], 0.6, C('#a8acb8'))
    cv.ellipse(ax, at - 15, 1.6, 1.6, C('#ff3a3a'), em=1.0)
    R.glow(ax, at - 15, 14, '#ff3a3a', 0.7, 'neon')
    for gx in (x0 + 410, x0 + 548):
        cv.line([(ax, at + 30), (gx, FB - 28)], 0.3, C('#9a9aa8'), a=0.8)
    cable(cv, ax + 3, 120, x0 + 600, FB - 30, sag=10, w=0.7, col='#141018')
    cv.rect(x0 + 592, FB - 40, 14, 12, C('#5a5e66'), ink=C('#1a1a22'), iw=DETAIL)
    # string lights from the stair bulkhead to the mast
    hx = x0 + 34
    kit.brick_wall(cv, hx, 116, 96, FB - 116 - 26, C('#6a4440'), seed=1622, soot=0.25)
    cv.rect(hx - 3, 112, 102, 5, C('#4a4048'), ink=C('#140c10'), iw=MAJOR)
    door(cv, hx + 38, FB - 26, 20, 40, C('#3a4a5a'), lit=True, seed=1623, frame='#2a2026', step=False, transom=False)
    cv.rect(hx + 44, 120, 8, 3, C('#fff0b0'), em=1.0)
    R.glow(hx + 48, 122, 18, '#fff0b0', 0.4, 'none')
    string_lights(cv, hx + 96, 114, ax - 4, 90, sag=14, step=8, cols=[C('#ffd870'), C('#ffb060'), C('#fff0c0')],
                  seed=1624)
    # two lawn chairs, a crate table, Rosie's coffee can
    lawn_chair(cv, x0 + 330, FB - 2, '#3aa0a0')
    lawn_chair(cv, x0 + 362, FB - 2, '#e8603a')
    cv.rect(x0 + 340, FB - 12, 12, 10, C('#8a5a32'), ink=C('#2a1a0c'), iw=DETAIL)
    cv.rect(x0 + 343, FB - 18, 5, 6, C('#a8acb4'), ink=C('#2a2a30'), iw=0.4)
    cv.rect(x0 + 343, FB - 16, 5, 2, C('#c83a2a'))
    cv.vgrad(x0, FB - 30, w, 30, [C('#140c18', 0), C('#140c18', 60)], mode='atop')
    R.light(x0 + 300, 280, 300, 70, '#ffc890', 0.10)
    R.light(x0 + 96, 280, 200, 60, '#b8b8ff', 0.06)
    R.ambient_level = 0.78


def roof_hatch(R):
    """oq_roof's south exit: the top of the stairwell in the front parapet (instead of an interior doormat)."""
    cv = R.cv
    s = R.data['exits']['south']
    x0, x1 = s['x0'], s['x1']
    cv.rect(x0 + 8, 344, x1 - x0 - 16, 16, C('#140c10'))
    for k in range(4):
        cv.rect(x0 + 8, 346 + k * 3.6, x1 - x0 - 16, 1.2, C('#5a3a2a'), a=0.9)
    for xx in (x0 + 8, x1 - 8):
        cv.rect(xx - 1, 326, 2, 20, C('#8a8e9a'), ink=C('#1a1a22'), iw=0.4)
    cv.rect(x0 + 7, 326, x1 - x0 - 14, 1.6, C('#8a8e9a'), ink=C('#1a1a22'), iw=0.4)
    cv.radial((x0 + x1) / 2, 360, (x1 - x0) * 0.6, 20, C('#ffc890'), a=0.3, mode='add')


# ----------------------------------------------------------------------------- Kettle Street, shutter up
@facade("record_shop")
def f_record_shop(R, x0, w, f):
    """oq.closed_shop's block on the day Tess opens up: same brick, cornice and silhouette, the store alive."""
    cv = R.cv
    top = 54
    brick_wall(cv, x0, top, w, FB - top, C('#8c4c40'), seed=1401, soot=0.45, accent=0.1)
    cornice(cv, x0, top, w, C('#b8ac98'), h=4.5)
    parapet(cv, x0 - 1, top - 5, w + 2, C('#5a3430'), h=5)
    sun_rim(R, x0, top - 5, FB - 60, a=0.4)
    # Tess lives upstairs: lit windows, one with the curtain half drawn, one still taped
    for k in range(4):
        wx = x0 + 18 + k * (w - 36 - 14) / 3
        window(cv, wx, top + 14, 14, 22, lit=k in (1, 3), seed=k + 1470, frame='#b8ac98')
        if k == 2:
            cv.line([(wx + 1, top + 15), (wx + 13, top + 35)], 1.0, C('#d8c890'), a=0.85)
            cv.line([(wx + 13, top + 15), (wx + 1, top + 35)], 1.0, C('#d8c890'), a=0.85)
    # the sign board, repainted
    sy = 104
    sb = M(C('#3a6a54'))
    cv.rect(x0 + 10, sy, w - 20, 16, sb.b, ink=sb.i, iw=MAJOR)
    cv.rect(x0 + 10, sy, w - 20, 1.2, sb.l, mode='atop')
    painted_text(cv, f.get('sign', "ROSIE'S RECORDS"), x0 + w / 2, sy + 8.5, 10, C('#f8e8b0'), seed=4, tracking=0.5)
    cv.ellipse(x0 + 20, sy + 8, 5, 5, C('#1a1420'), ink=C('#0e0a12'), iw=DETAIL)
    cv.ellipse(x0 + 20, sy + 8, 1.6, 1.6, C('#e84a3a'))
    # storefront: two lit display windows either side of the door, the shutter rolled up into its box
    gy0, gy1 = sy + 22, FB - 4
    cv.rect(x0 + 8, gy0 - 2, w - 16, gy1 - gy0 + 4, C('#3a3036'), ink=C('#1a1220'), iw=MAJOR)
    door_w = 22
    dl = x0 + w / 2 - door_w / 2
    rs = rng_of('rshop', 1)
    for (wx0, wx1) in ((x0 + 12, dl - 4), (dl + door_w + 4, x0 + w - 12)):
        ww = wx1 - wx0
        cv.vgrad(wx0, gy0, ww, gy1 - gy0 - 14, [C('#ffd9a0'), C('#f0a868'), C('#b8704a')], em=0.9)
        # back shelves of sleeves seen through the glass
        for r in range(2):
            xx = wx0 + 3
            while xx < wx1 - 12:
                lp_cover(cv, xx, gy0 + 6 + r * 16, 11, rs)
                xx += 13
        # display stands on the sill
        for k in range(3):
            sx = wx0 + 8 + k * (ww - 26) / 2
            cv.line([(sx + 4, gy1 - 15), (sx + 6, gy1 - 22)], 0.5, C('#2a1a14'))
            lp_cover(cv, sx, gy1 - 30, 13, rs)
        cv.rect(wx0, gy1 - 14, ww, 10, C('#4a3a34'), ink=C('#1a1220'), iw=DETAIL)
        cv.fill_poly([(wx0 + 4, gy0), (wx0 + 14, gy0), (wx0 + 2, gy1 - 14), (wx0 - 4 + 4, gy1 - 14)], C('#ffffff'),
                     a=0.08)
        kit.log(cv, {'type': 'window', 'rect': [round(wx0, 1), round(gy0, 1), round(ww, 1),
                                                round(gy1 - gy0 - 14, 1)], 'lit': True, 'kind': 'shop'})
    # neon RECORDS in the left window, the 1620 card in the right
    lx = x0 + 12 + (dl - 4 - x0 - 12) / 2
    neon_text(cv, 'RECORDS', lx, gy0 + 40, 8, C('#ff5aa8'), tracking=0.6, glow=0.5)
    R.glow(lx, gy0 + 40, 40, '#ff5aa8', 0.45, 'neon')
    rx = dl + door_w + 4 + (x0 + w - 12 - dl - door_w - 4) / 2
    cv.rect(rx - 16, gy0 + 34, 32, 14, C('#1e1a22'), ink=C('#0a080c'), iw=DETAIL)
    cv.text('1620 AM', 'cond', 5.4, rx, gy0 + 38.6, C('#f8d040'), 'mm')
    cv.text('MIDNIGHT-3', 'cond', 3.4, rx, gy0 + 44.2, C('#f4f0e8'), 'mm')
    # shutter box over the door, the door itself lit with OPEN
    sm = M(C('#8a8a90'))
    cv.rect(dl - 2, gy0 - 2, door_w + 4, 6, sm.b, ink=sm.i, iw=DETAIL)
    cv.rect(dl - 2, gy0 + 1, door_w + 4, 0.6, sm.s)
    door(cv, dl, gy1 + 4, door_w, gy1 - gy0, C('#3a6a54'), glass=True, lit=True, seed=1404, frame='#2a2026',
         step=False, transom=False)
    cv.text('OPEN', 'cond', 4.2, dl + door_w / 2, gy0 + 16, C('#ff5a7a'), 'mm', em=1.0)
    cv.radial(dl + door_w / 2, gy0 + 16, 7, 4, C('#ff4a6a'), a=0.35, mode='add')
    # the posters the street put up for her
    poster(cv, x0 + w - 28, gy0 - 20, 13, 17, seed=1405, kind='gig', tilt=1.0)
    tag(cv, x0 + 40, gy1 - 2, 'TESS 1620', C('#f8d040'), size=4, seed=14, a=0.7)
    light_pool(R, x0 + w / 2, FB + 10, w * 0.55, 14, '#ffc070', a=0.24)
    light_pool(R, x0 + w / 2, FB + 8, 22, 10, '#ffd090', a=0.25)
