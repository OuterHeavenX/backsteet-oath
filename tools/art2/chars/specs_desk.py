"""The Front Desk (docs/ACT_FOUR.md 4.1): perfect service at the wrong moment. Burgundy, brass buttons, white gloves, polished shoes. Their
clothes, hats, umbrellas and poses: wear_desk.py. Also Mr. Tuck, head concierge, and the young porter with the cake."""
from draw import V1
from wear_desk import BURG, CREAM, GLOVE, GREEN, NIGHT, POLISH, WINE

CH, J = V1.CH, V1.J
HOUSE = dict(gloves=GLOVE, shoes=POLISH, sstyle='dress', marks=())

EXTRA = [
    # the doorman: a coat like a curtain, a cap like a small theatre
    CH('desk_brawler', skin='deep', hair='short', hcol='black', hat=('d_doorman', BURG), face='calm', fhair='mustache', shirt=GLOVE, sleeves='long',
       jacket=J(BURG, kind='d_greatcoat', length='long'), pants=NIGHT, wear=('desk', 'd_stripe', 'd_cuffs', 'd_epaulettes'), **HOUSE),
    # the valet: pillbox hat askew, jacket to the waist
    CH('desk_flanker', body='slim', skin='light', hair='short', hcol='blonde', hat=('d_pillbox', BURG), face='cocky', shirt=GLOVE, sleeves='long',
       jacket=J(BURG, kind='d_spencer'), pants=WINE, wear=('desk', 'd_goldstripe', 'd_cuffs'), **HOUSE),
    # the umbrella man: bowler, monocle, a waistcoat down to the thighs
    CH('desk_blocker', skin='tan', hair='short', hcol='brown', hat=('d_bowler', '#3a3357'), face='stern', shirt=GLOVE, sleeves='long',
       jacket=J(BURG, kind='d_longvest', sleeves='none'), pants=NIGHT, wear=('desk', 'd_stripe', 'd_garters', 'd_monocle'), **HOUSE),
    # the porter: as broad as a wardrobe trunk
    CH('desk_heavy', body='big', skin='light', hair='short', hcol='auburn', hat=('d_kepi', BURG), face='tough', shirt=GLOVE, sleeves='rolled',
       jacket=J(CREAM, kind='d_stripes', sleeves='none'), pants=NIGHT, wear=('desk', 'd_stripe', 'd_garters', 'd_burgbow', 'd_walrus'), **HOUSE),
    # the caddy: argyle, plus fours, long socks
    CH('desk_weapon', body='slim', skin='light', hair='curly', hcol='#e08a3a', hat=('d_flat', BURG), face='cheerful', shirt=GLOVE, sleeves='rolled',
       jacket=J(BURG, kind='d_slipover', sleeves='none'), pants='#f3dfae', wear=('desk', 'd_plusfours', 'd_burgbow'), **dict(HOUSE, marks=('freckles',))),
    # the waiter: white jacket, cummerbund, napkin over the arm
    CH('desk_thrower', skin='tan', hair='short', hcol='black', face='calm', shirt='#fffdf8', sleeves='long',
       jacket=J(GLOVE, kind='d_dinner'), pants=NIGHT, wear=('desk', 'd_stripe', 'd_blackbow', 'd_slick', 'd_thin', 'd_napkin'), **HOUSE),
    # Mr. Tuck, head concierge
    CH('tuck', body='tall', skin='light', hair='short', hcol='#e4e7f2', eyecol='#4a7fb8', face='calm', shirt='#fffdf8', sleeves='long',
       jacket=J(BURG, kind='d_tails'), pants=NIGHT, wear=('desk', 'd_goldstripe', 'd_cuffs', 'd_parting'), **HOUSE),
    # the young porter with the cake
    CH('porter', body='slim', boss_scale=0.96, skin='medium', hair='curly', hcol='black', hat=('d_kepi_low', BURG), face='kind', shirt=GLOVE, sleeves='rolled',
       jacket=J(CREAM, kind='d_stripes', sleeves='none'), apron=GREEN, pants=NIGHT, civilian=True, wear=('desk', 'd_burgbow', 'd_baize'), **HOUSE),
]
EXTRA_GANGS = {'desk': 'The Front Desk'}
EXTRA_GANG_PORTRAIT = {'desk': 'desk_brawler'}
EXTRA_PORTRAITS = ['desk', 'tuck']
