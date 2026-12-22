"""The heart of Act IV: Tess in her mother's band jacket, Odette Vance, Walter Moss (docs/ACT_FOUR.md 7 to 10). Their clothes, poses
and Harold, the walrus in the glass case, are in wear_town.py."""
from draw import V1

CH, J = V1.CH, V1.J

EXTRA = [
    # Tess on the third evening. An outfit of 'tess': every pose, technique and the sixth face come by themselves.
    CH('tess_fair', body='slim', skin='medium', hair='curly', hcol='auburn', face='determined', shirt='#f7ead0',
       sleeves='long', jacket=J('#ec6a8c', kind='lamplight', trim='cream'), pants='#2c2f63', shoes='white', sole='lightgray',
       lashes=True, marks=('freckles',), wear=('swing_skirt', 'band_sleeves', 'hair_clip'), skirt='#33408c'),
    # Odette Vance, 83, No. 12 Velvet Street: small and bent, a plum cardigan she knitted herself, a needle through the bun.
    CH('odette', body='elder', boss_scale=0.93, skin='light', hair='bun', hcol='white', face='kind', glasses='round',
       shirt='#3fb0a8', sleeves='long', jacket=J('#8c2f6b', kind='homeknit'), pants='#e2b48e', shoes='#f27fa0',
       sole='#fff0e0', lashes=True, civilian=True, wear=('flower_dress', 'loose_bun', 'slippers', 'knit_sleeves', 'kitchen_chair')),
    # Walter Moss, 76, nineteen years at the piano in Greyline's lift: an old tailcoat, a white mane, a pencil moustache.
    CH('walter', body='tall', boss_scale=0.97, skin='tan', hair='mane', hcol='white', face='kind', shirt='white', sleeves='long',
       jacket=J('#34499c', kind='tails'), pants='#2a2f5e', shoes='black', sstyle='dress', civilian=True,
       wear=('waistcoat', 'long_fingers', 'pencil_moustache', 'piano_stool')),
]
EXTRA_PORTRAITS = ['tess_fair', 'odette', 'walter', 'harold']
