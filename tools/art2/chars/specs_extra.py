"""v2-only character specs (content expansion, docs/CONTENT_EXPANSION.md sections 2 and 6).

Same schema as the v1 tables in tools/art/gen_characters.py (built with its CH()/J() helpers), plus v2 keys:
  shirt patterns 'hivis' / 'benny', hat kinds 'lamphat' / 'bucket',
  extras 'dustmask', 'lanyard', 'paint', 'goggles', 'spraycan', 'vest_over:<colour>'.
"""
from draw import V1

CH, J = V1.CH, V1.J
ORANGE, NAVY, DUST = '#e8742a', '#2b3a55', '#b8a27a'
OLIVE = '#6e6a3c'

MOLES = [
    CH('moles_brawler', skin='tan', hair='short', hcol='black', hat=('lamphat', 'yellow'), face='tough',
       shirt=NAVY, sleeves='long', overalls=NAVY, pants=NAVY, jacket=J(ORANGE, kind='safety', sleeves='none'),
       gloves=DUST, shoes='black', sstyle='boot', extras=('dustmask',), fhair='stubble', fhcol='black'),
    CH('moles_flanker', body='slim', skin='light', hair='short', hcol='auburn', hat=('lamphat', 'white'),
       face='cocky', shirt=NAVY, sleeves='long', jacket=J(NAVY, kind='hoodie', open=False, collar='hood'),
       pants=NAVY, gloves=DUST, shoes='black', sstyle='boot', extras=('vest_over:' + ORANGE, 'dustmask')),
    CH('moles_blocker', skin='medium', hair='short', hcol='black', hat=('lamphat', 'yellow'), face='tough',
       shirt=NAVY, sleeves='rolled', overalls=NAVY, pants=NAVY, jacket=J(ORANGE, kind='safety', sleeves='none'),
       guards=DUST, gloves=DUST, shoes='black', sstyle='boot', extras=('dustmask',)),
    CH('moles_heavy', body='heavy', skin='light', hair='short', hcol='brown', hat=('lamphat', 'orange'),
       fhair='beard', fhcol='brown', face='tough', shirt=DUST, sleeves='rolled', overalls=NAVY, pants=NAVY,
       gloves=DUST, shoes='black', sstyle='boot', extras=('vest_over:' + ORANGE,)),
    CH('moles_weapon', bulk=True, skin='deep', hair='short', hcol='black', hat=('lamphat', 'white'), marks=('scar',),
       fhair='stubble', fhcol='black', face='mean', shirt=NAVY, sleeves='long', overalls=NAVY, pants=NAVY,
       jacket=J(ORANGE, kind='safety', sleeves='none'), gloves='black', shoes='black', sstyle='boot',
       extras=('dustmask',)),
    CH('moles_thrower', body='slim', skin='tan', hair='short', hcol='darkbrown', hat=('lamphat', 'yellow'),
       face='cocky', shirt=NAVY, sleeves='long', jacket=J(NAVY, kind='hoodie', open=False, collar='hood'),
       pants=NAVY, gloves=DUST, shoes='black', sstyle='boot', extras=('vest_over:' + ORANGE, 'bag:' + DUST)),
]

STORY2 = [
    CH('kowal', body='tall', skin='light', hair='braid', hcol='gray', hat=('lamphat', 'yellow'), face='stern',
       shirt='hivis', sleeves='long', jacket=J(OLIVE, kind='coat', length='long', collar='high'), pants='charcoal',
       shoes='black', sstyle='boot', gloves=DUST, lashes=True, extras=('goggles',), boss_scale=1.03),
    CH('mae', bulk=True, skin='deep', hair='ponytail', hcol='black', face='determined', shirt='benny',
       sleeves='none', pants=NAVY, pstyle='track', shoes='white', sole='lightgray', gloves='white', wrist='white',
       lashes=True),
    CH('ines', skin='medium', hair='bob', hcol='darkbrown', glasses='round', face='kind', shirt='#5fa8a0',
       sleeves='short', jacket=J('#8a6a9a', kind='cardigan'), pants='#5fa8a0', shoes='white', sole='lightgray',
       lashes=True, civilian=True, extras=('lanyard',)),
    CH('otis', body='elder', skin='deep', hair='short', hcol='white', hat=('police', 'navy'), fhair='mustache',
       fhcol='white', face='kind', shirt='white', sleeves='long', jacket=J('brown', kind='cardigan'), pants='charcoal',
       shoes='black', sstyle='dress', civilian=True),
    CH('kiki', body='slim', skin='tan', hair='bob', hcol='purple', hat=('bucket', 'pink'), face='cheerful',
       shirt='white', sleeves='short', overalls='denim', pants='denim', shoes='checker', lashes=True, civilian=True,
       extras=('paint', 'spraycan'), boss_scale=0.95),
    CH('sal', body='heavy', skin='light', hair='short', hcol='gray', hat=('flatcap', 'gray'), face='neutral',
       shirt='white', sleeves='rolled', apron='rubbergreen', pants='charcoal', shoes='black', sstyle='rubber',
       fhair='stubble', fhcol='gray', civilian=True),
    # Tess Navarro: Rosie's Records, Kettle Street After Dark on 1620 AM. Fights beside Nico, so she has the full
    # fighter rig (not civilian).
    CH('tess', body='slim', skin='medium', hair='curly', hcol='auburn', face='determined', shirt='black',
       sleeves='short', jacket=J('denim', kind='jacket', sleeves='rolled'), pants='black', shoes='white',
       sole='lightgray', lashes=True, marks=('freckles',), extras=('headphones:red',)),
    # The Diner War (docs/SIDE_CHAINS.md): Brightside Grill's regional manager (a boss, full fighter rig) in the
    # franchise's yellow polo and red cap, and the health inspector on its payroll.
    CH('gil', skin='light', hair='slick', hcol='blonde', hat=('cap', '#d8402c'), face='cocky', shirt='#f4c430',
       sleeves='short', pants='khaki', shoes='black', sstyle='dress', wrist='#d8402c', extras=('nametag:#ffffff',)),
    CH('pell', body='slim', skin='light', hair='combover', hcol='gray', glasses='thick', face='neutral',
       shirt='white', sleeves='long', jacket=J('#c8b48a', collar='shirt'), pants='#c8b48a', shoes='brown',
       sstyle='dress', civilian=True, extras=('tie:#6a4a32',)),
    # The Last Run: Rail Dog Lutz, who runs Greyline's last crew on the Underline (a boss, full fighter rig) in a
    # long Greyline-grey coat and a railwayman's flat cap.
    CH('lutz', body='heavy', skin='medium', hair='short', hcol='black', hat=('flatcap', 'charcoal'), fhair='beard',
       fhcol='black', face='mean', marks=('scar',), shirt='#5a6470', sleeves='rolled',
       jacket=J('#8a929c', kind='coat', length='long', collar='high'), pants='charcoal', gloves='black',
       shoes='black', sstyle='boot', boss_scale=1.06),
    # Cold Cases: Ambrose Fell, "the Gardener", Greyline's old community liaison (a boss, full fighter rig): silver
    # hair combed back, a cream linen suit, a green bow tie, round glasses.
    CH('fell', body='slim', skin='light', hair='slick', hcol='gray', fhair='mustache', fhcol='gray', glasses='round',
       face='cocky', shirt='white', sleeves='long', jacket=J('#d8ccae', kind='jacket', collar='shirt'),
       pants='#d8ccae', shoes='brown', sstyle='dress', extras=('bowtie:#2e6a3a',), boss_scale=1.02),
]

EXTRA = MOLES + STORY2
EXTRA_BY_ID = {c['id']: c for c in EXTRA}
EXTRA_GANGS = {'moles': 'The Moles'}
EXTRA_GANG_PORTRAIT = {'moles': 'moles_weapon'}
EXTRA_PORTRAITS = ['kowal', 'mae', 'ines', 'otis', 'kiki', 'sal', 'moles', 'tess', 'gil', 'pell', 'lutz', 'fell']

import wear                                 # noqa: E402  the people of specs_<part>.py

for _m in wear.specs():
    EXTRA = EXTRA + list(getattr(_m, 'EXTRA', []))
    EXTRA_GANGS.update(getattr(_m, 'EXTRA_GANGS', {}))
    EXTRA_GANG_PORTRAIT.update(getattr(_m, 'EXTRA_GANG_PORTRAIT', {}))
    EXTRA_PORTRAITS += list(getattr(_m, 'EXTRA_PORTRAITS', []))
EXTRA_BY_ID = {c['id']: c for c in EXTRA}
