"""The Strands (docs/ACT_FOUR.md 4.2 and 6.1): the family that has guarded a dead funfair for nine years. Cousins, performers: sky blue and
cream, coral bow ties, straw boaters, one nose and one ginger. Their clothes, poses and things: wear_strands.py."""
from draw import V1
from wear_strands import SKY, DEEP, CREAM, CORAL, GINGER, SILVER, STRAW, DUNG, PINK

CH, J = V1.CH, V1.J
FAMILY = dict(skin='light', hcol=GINGER, eyecol='#3f8f7a')

EXTRA = [
    # the barker: striped blazer, boater, a moustache that arrives before he does
    CH('strands_brawler', hair='short', hat=('boater', STRAW), face='cocky', shirt='#fbf6ea', sleeves='long',
       jacket=J(CREAM, kind='strand_blazer', length='hip'), pants='#f1dfb4', shoes='#fbf6ea', sstyle='dress',
       wear=('strand_face', 'handlebar', 'blazer_sleeves', 'spectators', 'big_bow'), marks=(), **FAMILY),
    # the tumbler: leotard over cream tights, sash, the boater hanging on her back
    CH('strands_flanker', body='slim', hair='ponytail', face='cocky', shirt=SKY, sleeves='long', pants='#f8ecd0', shoes=DEEP,
       sstyle='dress', lashes=True, marks=('freckles',),
       wear=('strand_face', 'tail_of_hair', 'leotard', 'cuffs', 'sash', 'back_boater', 'small_bow'), **FAMILY),
    # the sandwich-board man
    CH('strands_blocker', hair='short', hat=('boater', STRAW), face='stern', shirt=CREAM, sleeves='long', pants=SKY, shoes='#a8603a',
       sstyle='boot', wear=('strand_face', 'sideburns', 'pin_sleeves', 'side_stripe', 'boards', 'big_bow'), **FAMILY),
    # Little Ed
    CH('strands_heavy', body='ed', bulk=True, hair='short', hat=('boater_tiny', STRAW), face='kind', shirt=CREAM, sleeves='short', pants=SKY,
       shoes='#a8603a', sstyle='boot', marks=('freckles',),
       wear=('strand_face', 'rosy', 'bowl_hair', 'jersey', 'short_jersey', 'braces', 'big_bow'), **FAMILY),
    # the mallet girl
    CH('strands_weapon', hair='sideshave', body='slim', face='cheerful', shirt=CREAM, sleeves='rolled', overalls=DUNG, pants=DUNG,
       shoes=CORAL, sole='#fbf6ea', sstyle='hightop', lashes=True, marks=('freckles',),
       wear=('strand_face', 'two_buns', 'jersey', 'dungarees', 'small_bow'), **FAMILY),
    # the juggler
    CH('strands_thrower', body='slim', hair='curly', hat=('boater_back', STRAW), face='cheerful', shirt='#fbf6ea', sleeves='rolled',
       jacket=J(SKY, kind='strand_waistcoat', sleeves='none'), pants='#f8ecd0', shoes='#fbf6ea', sstyle='dress', marks=(),
       wear=('strand_face', 'curls', 'check_legs', 'garters', 'spectators', 'bottles', 'big_bow'), **FAMILY),
    # Birdie Strand, strongest woman on the coast, 1951 to 1969
    CH('birdie', body='birdie', bulk=True, skin='light', hair='puff', hcol=SILVER, eyecol='#3f8f7a', face='cheerful', shirt=CREAM,
       sleeves='short', pants=DEEP, shoes='#a8603a', sstyle='boot', lashes=True, marks=(),
       wear=('strand_face', 'rouge', 'top_bun', 'jersey_wide', 'side_stripe', 'medal_belt', 'bandages', 'neckerchief', 'snore')),
    # Cousin Pepper, behind the counter of the taffy kitchen
    CH('pepper', body='slim', hair='bob', hat=('papercap', '#fdfaf2'), face='cheerful', shirt='#fdfaf2', sleeves='short',
       apron='#fdeef2', pants=SKY, shoes='#fdfaf2', sole=CORAL, lashes=True, marks=('freckles',), civilian=True,
       wear=('strand_face', 'pepper_hair', 'pepper_apron', 'taffy', 'sky_bow'), **FAMILY),
]
EXTRA_GANGS = {'strands': 'The Strands'}
EXTRA_GANG_PORTRAIT = {'strands': 'strands_brawler'}
EXTRA_PORTRAITS = ['strands', 'birdie', 'pepper']
