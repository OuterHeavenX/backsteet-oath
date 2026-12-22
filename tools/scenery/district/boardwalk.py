"""Boardwalk: the end of the city and the sea behind it. One night from sunset to sunrise, in four hours: dusk, night, dark, dawn.

    MOODS = dict(open=dict(requires='a4_lights_done', **HOURS['night']))        # in a room file: from district.boardwalk import HOURS, pick
    LAYERS = pick('dusk', 'sea', 'wheel')                                       # a room without the town on its horizon
    MOODS = dict(open=dict(requires=.., **dict(HOURS['night'], LAYERS=pick('night', 'sea', 'wheel', place='midway'))))

West is left, east is right, we look north over the water: the sun goes down at the left, comes up at the right behind the roofs of
Kettle Street, and the stars turn round the pole in between. The painting is done in kit/skysea.py. The horizon is line 150."""
from scn import core, geo, rig
from scn.all import *


# ---------------------------------------------------------------------------------------------- light
SUN = (1.30, .74, -.86)                                       # dusk: low from the left, long shadows to the right
RISE = (-1.30, .74, -.86)                                     # dawn: low from the right, long shadows to the left


def to_us(d):
    """cast_shadow direction for people at dusk. The sun stands in the picture, just over the sea, so they throw their shadows to the right and towards the viewer,
    although the light of the set (d) runs a little into it, to find the fronts of the houses"""
    x, y = rig.cast_dir(d)
    return [x, -y]


def _line(K):
    return K.mod.SHADE(K) if hasattr(K.mod, 'SHADE') else None


def dusk(K, k=1., key=1.):
    """the last quarter of an hour of the sun: warm and low from the left, violet sky in the shadows. key = the sun alone"""
    rig.sky('#7a78d0', '#e8a8b0', '#7a5a74', 1.02 * k)
    rig.sun(SUN, 7.0 * k * key, '#ffae70', 1.4, _line(K), getattr(K.mod, 'SUNLIT', ()))


def night(K, k=1., key=1., wash=('#ffc476', '#ffb060', '#ffd89a', '#ff9a8a')):
    """the fair is open: violet air and a soft amber light from the strings of bulbs over the viewer's head, one panel every 320 units
    (wash = their colours), so that people and the red rings on the planks read everywhere. The bulbs of the room do the rest. key = the panels alone"""
    rig.sky('#3038a0', '#6a4c9c', '#4a3450', .74 * k)
    rig.sun((.35, .80, -1.), .85 * k, '#8e9cff', 9.)
    n = max(1, round(K.W / 320))
    for i in range(n):
        o = geo.light('AREA', (X(K.W * (i + .5) / n), -9.5, 6.5), 640 * k * key, wash[i % len(wash)], 6., size_y=3.)
        geo.aim(o, (X(K.W * (i + .5) / n), -2.6, .3))
        o.visible_glossy = False


def dark(K, k=1., key=1.):
    """four in the morning, no lamp anywhere: starlight from above and behind that draws cold edges, and just enough blue on the planks for a red
    ring. Lamps of the room (strings that come back one by one) look twice as warm in it. key = the starlight alone"""
    rig.sky('#4a66c8', '#5a74b8', '#1c2444', .36 * k)
    rig.sun((.18, -.42, -1.), 1.05 * k * key, '#9ab8ff', 14.)
    rig.sun((-.30, .85, -1.), .34 * k * key, '#8aa0ea', 14.)


def dawn(K, k=1., key=1.):
    """the first sun, low from the right, where it has never been: pale gold, long blue shadows to the left, everything washed. key = the sun alone"""
    rig.sky('#9ac4d8', '#f0d4cc', '#8088a0', 1.18 * k)
    rig.sun(RISE, 7.8 * k * key, '#ffd8a4', 1.6, _line(K), getattr(K.mod, 'SUNLIT', ()))


# ---------------------------------------------------------------------------------------------- what lies behind the rooms
# places from which the wheel is seen: hub (x, y) in units of its layer, radius. At the left screen edge `cam` it shows at x - WHEEL * cam
WHEEL = .25
PLACES = dict(steps=((470, 126), 55), midway=((560, 112), 85), carousel=((330, 84), 118))


def _layer(name, parallax, **more):
    f = f'../_district/boardwalk_{name}.webp'
    return dict(dict(name=name, file=f, files=[f], width=1024, parallax=parallax, y=-28, to=388, density=2, repeat=True, painted=True), **more)


def _hour(h):
    d = dict(sea=_layer(f'sea_{h}', .05), coast=_layer(f'coast_{h}', .12))
    for p in PLACES:
        s = '' if p == 'steps' else '_' + p
        d['wheel' + s] = _layer(f'wheel_{h}{s}', WHEEL)
        if h in ('night', 'dawn'):
            d['stand' + s] = _layer(f'stand_{h}{s}', WHEEL)
    if h == 'dark':
        d['mist'] = _layer('mist', .30, scroll=1.6)
    return d


EVERY = dict(dusk=_hour('dusk'), night=_hour('night'), dark=_hour('dark'), dawn=_hour('dawn'))


def pick(hour, *names, place='steps', hub=None, r=55, still=True):
    """LAYERS = pick('night', 'sea', 'coast', 'wheel', place='midway'): only these layers of that hour, from back to front (sea, coast, wheel, mist).
    place = steps, midway, carousel: the wheel as that room sees it (PLACES). hub=(x, y), r = the wheel anywhere else (a cut-out of its own, does not repeat).
    still=False leaves out the disc: a room that lets it turn hangs it there itself with kit.skysea.turn(K, hour, place)"""
    out = []
    for n in ('sea', 'coast', 'wheel', 'mist'):
        if n not in names and f'{n}_{hour}' not in names or (n == 'mist' and hour != 'dark'):
            continue
        if n != 'wheel':
            out.append(EVERY[hour][n])
            continue
        what = 'wheel' if still or hour not in ('night', 'dawn') else 'stand'
        if hub is None:
            out.append(EVERY[hour][what + ('' if place == 'steps' else '_' + place)])
        else:                                                 # the picture of the midway, shifted and scaled
            (hx, hy), R = PLACES['midway']
            q = r / R
            out.append(dict(EVERY[hour][what + '_midway'], repeat=False, width=round(1024 * q), density=2 / q, x=round(hub[0] - hx * q, 2), y=round(hub[1] - (hy + 28) * q, 2)))
    return out


# ---------------------------------------------------------------------------------------------- the four hours
_GRADE = dict(dusk=dict(lift='#0c0714', gain='#fff6ea', saturation=1.05, contrast=1.04, vignette=.16),
              night=dict(lift='#0a0716', gain='#fff6e8', saturation=1.05, contrast=1.04, vignette=.24),
              dark=dict(lift='#060a18', gain='#eef4ff', saturation=.98, contrast=1.05, vignette=.26),
              dawn=dict(lift='#0e1018', gain='#fffaf0', saturation=.94, contrast=1.01, vignette=.10))
HOURS = dict(
    dusk=dict(
        light=dusk,
        LOOK=dict(exposure=1.02, white=5.2, sat=1.10, contrast=1.06, lift='#160c22', gain='#fff6ea', shadow_tint='#4a3088', light_tint='#ffb070', tint=.13, bloom=.40, bloom_at=1.3, ink='#1e1024'),
        META=dict(rim=dict(color='#ffb070', dir=[-.8, .3], strength=.50), cast_shadow=dict(dir=to_us(SUN), alpha=.24), grade=_GRADE['dusk']),
        LIGHTMAP=dict(level=.90, floor=.56, tint=(1.03, .985, 1.02)),
        LAYERS=pick('dusk', 'sea', 'coast', 'wheel')),
    night=dict(
        light=night,
        LOOK=dict(exposure=1.12, white=6.4, sat=1.12, contrast=1.07, lift='#0c0920', gain='#fffaf2', shadow_tint='#3a2c86', light_tint='#ffc888', tint=.11, bloom=.60, bloom_at=1.15, ink='#120b20'),
        META=dict(rim=dict(color='#ffc060', dir=[0, .6], strength=.52), cast_shadow=dict(dir=[0, .3], alpha=.10), grade=_GRADE['night']),
        LIGHTMAP=dict(level=.86, floor=.62, tint=(1.03, 1.0, .985)),
        LAYERS=pick('night', 'sea', 'coast', 'wheel')),
    dark=dict(
        light=dark,
        LOOK=dict(exposure=1.10, white=6.0, sat=1.02, contrast=1.06, lift='#080e22', gain='#f4f8ff', shadow_tint='#20387c', light_tint='#c0d4ff', tint=.12, bloom=.62, bloom_at=1.1, ink='#0a0e1e'),
        META=dict(rim=dict(color='#a8c0ff', dir=[0, .8], strength=.72), cast_shadow=dict(dir=[0, .25], alpha=.10), grade=_GRADE['dark']),
        LIGHTMAP=dict(level=.76, floor=.70, tint=(.93, .98, 1.10)),
        LAYERS=pick('dark', 'sea', 'coast', 'wheel', 'mist')),
    dawn=dict(
        light=dawn,
        LOOK=dict(exposure=1.06, white=5.2, sat=.98, contrast=1.02, lift='#1a1c2c', gain='#fffaf0', shadow_tint='#4a68a0', light_tint='#ffe0b0', tint=.12, bloom=.42, bloom_at=1.25, ink='#1a1a2a'),
        META=dict(rim=dict(color='#ffd0a0', dir=[.9, .3], strength=.50), cast_shadow=dict(dir=rig.cast_dir(RISE), alpha=.22), grade=_GRADE['dawn']),
        LIGHTMAP=dict(level=.97, floor=.62, tint=(1.03, 1.0, .985)),
        LAYERS=pick('dawn', 'sea', 'coast', 'wheel')))
LOOK, META, LIGHTMAP, LAYERS, light = (HOURS['dusk'][q] for q in ('LOOK', 'META', 'LIGHTMAP', 'LAYERS', 'light'))
# only so that `make.py layer boardwalk all` paints every picture there is (rooms take HOURS and pick)
MOODS = dict(all_dusk=dict(LAYERS=list(EVERY['dusk'].values())), all_night=dict(LAYERS=list(EVERY['night'].values())),
             all_dark=dict(LAYERS=list(EVERY['dark'].values())), all_dawn=dict(LAYERS=list(EVERY['dawn'].values())))


def __getattr__(name):
    """sea_dusk, coast_night, wheel_dawn_midway, stand_night, mist ..: the painters of the layers, f(W, y0, y1, density)"""
    kind, _, rest = name.partition('_')
    if kind not in ('sea', 'coast', 'wheel', 'stand', 'mist') or (kind != 'mist' and rest.split('_')[0] not in EVERY):
        raise AttributeError(name)
    from kit import skysea as ss
    hour, _, place = rest.partition('_')
    if kind in ('wheel', 'stand'):
        hub, r = PLACES[place or 'steps']
        return lambda W, y0, y1, den: ss.wheel_layer(W, y0, y1, den, hour, hub, r, disc=kind == 'wheel')
    return lambda W, y0, y1, den: getattr(ss, kind + '_layer')(W, y0, y1, den, *([hour] if hour else []))
