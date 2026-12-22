"""The House (docs/ACT_FOUR.md 6.2, 6.3, 8, 9): the lawyer, his two clerks, the lady they work for, a cook and a city clerk.
Their clothes, poses and things, and the talking cassette, are in wear_tower.py; the wrecking ball is ball.py."""
from draw import V1

CH, J = V1.CH, V1.J

EXTRA = [
    # Everett Quill, attorney: black three-piece with two tails like a crow's, wing collar, half-moon glasses, the ivory crow
    CH('quill', body='quill', skin='light', hair='slick', hcol='#dfe3f0', eyecol='#4a6fb0', face='calm', shirt='#fdfaf4', sleeves='long',
       jacket=J('#322d50', kind='attorney'), pants='#2f2b48', shoes='#2a2438', sstyle='dress',
       wear=('sit_quill', 'tower_face', 'quill_face', 'quill_hair', 'attorney_vest', 'crow_tails', 'pin_legs', 'quill_cuffs', 'cane', 'halfmoons', 'things')),
    # Harrow and Stone, clerks. Which is which is privileged.
    CH('twins', body='twins', bulk=False, skin='light', hair='short', hcol='#4a2c2a', eyecol='#5a4632', hat=('bowler', '#28306e'), face='calm',
       shirt='#fdfaf4', sleeves='long', jacket=J('#28317a', kind='chalk_db'), pants='#28317a', shoes='#2a2030', sstyle='dress',
       wear=('sit_twins', 'tower_face', 'twin_face', 'chalk', 'spats', 'twin_cuffs', 'things')),
    # Georgina Crane, 61
    CH('georgina', body='georgina', skin='light', hair='bob', hcol='white', eyecol='#3f7a62', face='calm', shirt='#1f6a50', sleeves='long',
       jacket=J('#f8e8c6', kind='cream_coat'), pants='#d9a883', dress='#1f6a50', legs2='tights', shoes='#8a4a2c', sole='#5c3028', sstyle='dress',
       lashes=True, civilian=True, wear=('sit_georgina', 'tower_face', 'lady_face', 'soft_bob', 'coat_cuffs', 'brooch', 'lever', 'things', 'lamplit')),
    # the clerk who comes on the last morning with the city's rubber stamp
    CH('clerk', body='clerk', skin='light', hair='bald', hcol='#a8562c', eyecol='#5a4632', face='kind', shirt='#fdf4e0', sleeves='long',
       jacket=J('#a4643a', kind='office_brown'), pants='#8a5030', shoes='#5a3028', sstyle='dress', glasses='round', civilian=True,
       wear=('tower_face', 'clerk_head', 'sleeve_protectors', 'eyeshade', 'things')),
    # Mags Doyle, staff kitchen
    CH('mags', body='mags', skin='light', hair='short', hcol='#8c4a2e', eyecol='#3f7a4a', face='cheerful', shirt='#fdf8ec', sleeves='none',
       pants='#fdf8ec', shoes='#e2483c', sole='#fff0dc', sstyle='boot', lashes=True, civilian=True, marks=('freckles',),
       wear=('tower_face', 'cook_face', 'torn_jacket', 'cook_check', 'half_apron', 'forearms', 'kerchief', 'things')),
]
EXTRA_PORTRAITS = ['quill', 'twins', 'georgina', 'mags', 'tape']
