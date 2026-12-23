"""Those the last hour of After Hours is about (docs/after_hours/6_art.md 9.2): the stationmaster of Lamplight Pier, the guardian of Kettle
Street, the drummer, and Georgina Crane in the coat of the last scene. Their clothes, things, poses and faces, and the two portraits without
a person (lost, phone): wear_sea.py. Nico and Georgina arm in arm: pair.py, ARM."""
from draw import V1
from wear_sea import BOOT, BROWN, GRAY, KETTLE, NAVY

CH, J = V1.CH, V1.J

EXTRA = [
    # Arthur Day, stationmaster, 74: straight as a rule, and he does not trust the sea
    CH('arthur', body='arthur', skin='light', hair='s_cap', hcol='white', eyecol='#4a7fb8', hat=('s_arthur', NAVY), face='kind', shirt='#fdfaf4', sleeves='long',
       jacket=J(NAVY, kind='s_frock'), pants='#39406a', shoes=BOOT, sstyle='boot', civilian=True, wear=('sea', 'arthur_face', 'rubber_boots', 'frock_cuffs')),
    # Miss Enid Crisp, 58, guardian of Kettle Street
    CH('crisp', body='crisp', skin='light', hair='s_bun', hcol='gray', eyecol='#54709c', face='calm', shirt='#fdfaf4', sleeves='long', lashes=True, gloves='#fdfaf4',
       jacket=J(KETTLE, kind='s_kettle'), pants='#6a6f92', shoes='#37304c', sstyle='dress', wear=('sea', 'crisp_face', 'tight_bun', 'crisp_cuffs')),
    # Frank Sorrel, 54, a drummer who stopped. Tess's skin, eyes, nose, freckles and curls
    CH('frank', body='frank', skin='medium', hair='curly', hcol='gray', face='neutral', shirt='#8fa6bd', sleeves='long', fhair='stubble', fhcol='gray', marks=('freckles',),
       jacket=J(BROWN, kind='s_brown'), pants='#4c5a78', shoes='#7a4a34', sstyle='dress', civilian=True, wear=('sea', 'frank_face', 'gray_curls', 'back_pocket')),
    # Georgina Crane, as she comes back down
    CH('georgina_coat', body='georgina_coat', skin='light', hair='bob', hcol='white', eyecol='#3f7a62', face='calm', shirt='#4a5574', sleeves='long', lashes=True,
       jacket=J(GRAY, kind='s_gray'), pants='#8b8496', shoes='#5a4650', sstyle='dress', civilian=True, wear=('sea', 'lady_face', 'undone_bob')),
]
# Arthur without his cap, for the time another hat sits there (actor.gd wear_hat looks for <id>_hat, as with nico_hat)
EXTRA.append({k: v for k, v in dict(EXTRA[0], id='arthur_hat').items() if k != 'hat'})
EXTRA_PORTRAITS = ['arthur', 'crisp', 'frank', 'lost', 'phone']
