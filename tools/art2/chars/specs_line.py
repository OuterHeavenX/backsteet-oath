"""The inspectors of Line 4 (docs/after_hours/6_art.md 9.1, 9.2): coat blue, signal red, a white cap a size too big with a brass 4 on it. Their
clothes, caps, trunks, poles and poses: wear_line.py. Also Boggs, the head porter, Miss Reed of the signals and Mrs. Finch with the tea."""
from draw import V1
from wear_line import BLUE, NAVY, POLISH, SHIRT, YELLOW

CH, J = V1.CH, V1.J
LINE = dict(shoes=POLISH, sstyle='dress')

EXTRA = [
    # No. 7, the ticket inspector: a bell
    CH('insp_brawler', body='l_bell', skin='light', hair='short', hcol='gray', eyecol='#4a7fb8', hat=('l_cap', BLUE), face='kind', shirt=SHIRT, sleeves='long',
       jacket=J(BLUE, kind='l_bell', length='long'), pants=NAVY, wear=('line', 'l_age', 'l_whiskers', 'l_stripe', 'l_cuffs', 'l_darn', 'l_punch'), **LINE),
    # No. 12, the runner: a triangle on two sticks
    CH('insp_flanker', body='slim', boss_scale=0.98, skin='medium', hair='bob', hcol='#8c3f26', hat=('l_cap_back', BLUE), face='determined', shirt=SHIRT, sleeves='long',
       jacket=J(BLUE, kind='l_swing'), pants='#5a6796', shoes='#efe2c4', sole='#c8302e', sstyle='sneaker', lashes=True, marks=('freckles',),
       wear=('line', 'l_cuffs', 'l_rolled', 'l_darn', 'l_satchel', 'l_whistle')),
    # No. 3, the barrier man: a gate
    CH('insp_blocker', body='l_gate', skin='deep', hair='short', hcol='#e4e2ea', hat=('l_cap', BLUE), fhair='beard', fhcol='#e4e2ea', face='calm', shirt=SHIRT, sleeves='rolled',
       jacket=J(BLUE, kind='l_vest', sleeves='none'), pants=NAVY, wear=('line', 'l_stripe', 'l_darn', 'l_gate'), **LINE),
    # No. 14, the porter: a wardrobe on legs
    CH('insp_heavy', body='big', skin='tan', hair='short', hcol='black', hat=('l_cap', BLUE), fhair='stubble', fhcol='black', face='calm', shirt=SHIRT, sleeves='rolled',
       pants=NAVY, wear=('line', 'l_stripe', 'l_braces', 'l_kerchief', 'l_darn', 'l_frame'), **LINE),
    # The same man when his luggage has burst: nothing on his back any more
    CH('insp_heavy_free', body='big', skin='tan', hair='short', hcol='black', hat=('l_cap', BLUE), fhair='stubble', fhcol='black', face='calm', shirt=SHIRT, sleeves='rolled',
       pants=NAVY, wear=('line', 'l_stripe', 'l_braces', 'l_kerchief', 'l_darn', 'l_frame'), **LINE),
    # No. 21, the signalwoman: a tent with a lamp
    CH('insp_weapon', body='tall', skin='light', hair='bob', hcol='#a8a2b4', eyecol='#3f7a62', hat=('l_cap', BLUE), face='stern', shirt=SHIRT, sleeves='long',
       jacket=J(BLUE, kind='l_cape', length='long'), pants=NAVY, lashes=True, wear=('line', 'l_age', 'l_stripe', 'l_cuffs', 'l_capeflap', 'l_pole'), **LINE),
    # No. 40, the luggage clerk: a chimney with a tilt
    CH('insp_thrower', body='slim', skin='light', hair='short', hcol='#c98a3e', hat=('l_cap_shade', BLUE), glasses='round', face='kind', shirt=SHIRT, sleeves='long',
       jacket=J(BLUE, kind='l_vest', sleeves='none'), pants=NAVY, wear=('line', 'l_stripe', 'l_garters', 'l_darn', 'l_tower'), **LINE),
    # Wendell Boggs, head porter, No. 1, guardian of Salt Street
    CH('boggs', body='big', boss_scale=1.08, skin='light', hair='short', hcol='#e9e4ea', eyecol='#4a6fb0', hat=('l_cap_gold', BLUE), face='kind', shirt=SHIRT, sleeves='rolled',
       pants=NAVY, wear=('line', 'l_age', 'l_stripe', 'l_braces', 'l_kerchief', 'l_walrus', 'l_salt', 'l_darn', 'l_luggage', 'l_blind'), **LINE),
    # Miss Reed, signals, guardian of the Canal
    CH('reed', body='tall', skin='deep', hair='short', hcol='#cfcbd8', hat=('l_souwester', YELLOW), face='calm', shirt=SHIRT, sleeves='long',
       jacket=J(BLUE, kind='l_cape', length='long'), pants=NAVY, lashes=True, wear=('line', 'l_age', 'l_stripe', 'l_cuffs', 'l_capeflap', 'l_drops', 'l_pole', 'l_wade'), **LINE),
    # Mrs. Finch, 71: a thousand cups a day
    CH('finch', body='l_tea', skin='light', hair='bun', hcol='#e9e6ee', eyecol='#4a6fb0', face='kind', shirt='#6f93d2', sleeves='rolled', dress='#6f93d2', apron='#fbf6ea',
       legs2='tights', pants='#d9b8a4', shoes='#4a3040', sstyle='dress', lashes=True, civilian=True, wear=('line', 'l_age', 'l_bibnumber', 'l_tea')),
]
EXTRA_GANGS = {'insp': 'The Inspectors of Line 4'}
EXTRA_GANG_PORTRAIT = {'inspector': 'insp_brawler', 'insp': 'insp_brawler'}
EXTRA_PORTRAITS = ['inspector', 'boggs', 'reed', 'finch']
