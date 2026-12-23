"""The Sea Extension: Line 4 under the harbor, dug from 1931 to 1939 and never opened. No sky and nothing behind the wall, except at the last
station, where the sea stands in the windows. Every room has a light of its own; all numbers of the art book (docs/after_hours/6_art.md, 4)
stand here once, the lamps themselves are set by the rooms.

    from district.sea_line import hour
    LOOK, META, LIGHTMAP = hour('sx_bore', 'dry')                              # the base picture of a room
    MOODS = dict(wet=dict(requires='mood:wet', light=wet_light, **HOURS['sx_bore']['wet']))   # and a mood
The Big Top stands here too, although it belongs to the pier: hour('bw_bigtop', 'house')."""
from district.underline import light as tunnel_light

LAYERS = []


def pick(*names):
    """there is nothing behind the walls down here"""
    return []


def _hour(rim, to, strength, lift, shade, warm, bloom, level, floor, tint, exposure=1.12, white=5.8, sat=1.06, contrast=1.08, vignette=.24, shadow=.12, **look):
    return dict(LOOK=dict(exposure=exposure, white=white, sat=sat, contrast=contrast, lift=lift, gain='#fffaf2', shadow_tint=shade, light_tint=warm, tint=.11,
                          bloom=bloom, bloom_at=1.15, ink=lift, **look),
                META=dict(rim=dict(color=rim, dir=to, strength=strength), cast_shadow=dict(dir=[0, .3], alpha=shadow),
                          grade=dict(lift=lift, gain='#fffaf0', saturation=1.0, contrast=1.04, vignette=vignette)),
                LIGHTMAP=dict(level=level, floor=floor, tint=tint))


HOURS = dict(
    # the lift sinks past forty feet of brick and stops in a kitchen: before the first service only a miner's lamp burns there
    sx_landing=dict(
        cold=_hour('#b8d0c0', [.8, .4], .30, '#0c0d0e', '#2c3038', '#d8e0c8', .35, .62, .50, (.96, 1.0, .98)),
        lit=_hour('#ffb060', [.6, .2], .46, '#140c08', '#3c2a30', '#ffc080', .50, .84, .60, (1.05, .99, .92))),
    # twelve small lamps in a row, one for every lamp of the line
    sx_bore=dict(
        dry=_hour('#ffd08a', [0, .9], .44, '#120c08', '#40302a', '#ffd8a0', .45, .80, .60, (1.04, 1.0, .93)),
        wet=_hour('#8fe0d0', [0, .6], .44, '#06100f', '#17403f', '#c0f0e0', .55, .74, .58, (.92, 1.02, 1.0)),
        deep=_hour('#9ac8ff', [0, .7], .50, '#080c16', '#24305c', '#d0e4ff', .55, .76, .60, (.93, .98, 1.08))),
    # one lamp behind a rose of salt, and white everywhere: never darker than #5c5a94
    sx_salt=dict(base=_hour('#ffd8c0', [0, .8], .40, '#2a2a4c', '#7c7cc8', '#ffe4d0', .60, .94, .74, (1.0, .99, 1.04), exposure=1.02, contrast=1.02, vignette=.16)),
    # the lamps burn under water: every shadow points up
    sx_canal=dict(base=_hour('#7fe8d8', [0, -.8], .52, '#04120f', '#0f4648', '#b8fff0', .60, .78, .62, (.92, 1.03, 1.0))),
    # milk glass everywhere, no dark corner
    sx_kettle=dict(base=_hour('#fff2d8', [0, .5], .28, '#1c1612', '#8890b8', '#fff6e0', .30, 1.0, .80, (1.01, 1.0, .97), exposure=1.12, contrast=1.13, sat=1.18, vignette=.12, shadow=.16)),
    # seven iron eyelids and one desk lamp; then they open; then it is evening down here for good
    sx_sea=dict(
        shut=_hour('#8fd0c8', [-.3, .5], .34, '#070d12', '#16303c', '#ffd8a0', .50, .66, .52, (.93, 1.0, 1.02)),
        opening=_hour('#ffe09a', [-.7, .3], .62, '#0c1a18', '#1f5c58', '#ffe8a0', .75, .90, .70, (1.02, 1.03, .92)),
        open=_hour('#ffc878', [0, .6], .46, '#0a1420', '#24407c', '#ffd8a0', .60, .84, .64, (1.0, 1.0, 1.0))),
    # house: work lamps, people finding their seats. show: the ring from above, the rest in the dark
    bw_bigtop=dict(
        house=_hour('#ffc880', [0, .7], .44, '#180a0c', '#5c2c44', '#ffd8a0', .45, .90, .68, (1.04, .99, .94)),
        show=_hour('#ffe0b0', [0, .9], .58, '#0e0814', '#3a2468', '#ffe8c0', .70, .78, .66, (1.03, .98, 1.0), vignette=.34)))

LOOK, META, LIGHTMAP = (HOURS['sx_bore']['dry'][q] for q in ('LOOK', 'META', 'LIGHTMAP'))


def hour(room, name='base'):
    return tuple(HOURS[room][name][q] for q in ('LOOK', 'META', 'LIGHTMAP'))


def light(K, k=1., key=.55):
    """what is there before the lamps of the room: a little air and a weak wide light from the front, so that nobody stands in the black"""
    tunnel_light(K, .7 * k, key)
