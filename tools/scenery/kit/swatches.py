"""Every material on a wall or floor panel, to judge them side by side: python make.py sheet kit.swatches"""
from scn.all import *

WALLS = [
    ('brick red', lambda: brick()), ('brick brown', lambda: brick('#8f4a3c', '#6d3430', grime=.9)), ('brick washed', lambda: brick('#b5664a', '#94493a', whitewash=.5)),
    ('brick yellow', lambda: brick('#c8a068', '#a88050', '#8a7a68')), ('brick painted', lambda: brick(paint='#3a7a86')), ('brick black', lambda: brick('#4a4048', '#38303a', '#2a242c')),
    ('stone', lambda: stone()), ('stone blocks', lambda: stone('#b8ac9c', blocks=(.9, .42))), ('stucco', lambda: stucco()), ('stucco teal', lambda: stucco('#5a9a94', wear=.7)),
    ('concrete', lambda: concrete()), ('tiles', lambda: tiles()), ('tiles band', lambda: tiles('#e0dccc', band=(1.2, 1.5, '#2a7a70'))),
    ('paint red', lambda: paint()), ('paint cream', lambda: paint('#efe4cc', wear=.6)), ('corrugated', lambda: corrugated()), ('corrugated rust', lambda: corrugated('#6a8a84', rust=.9)),
    ('wood', lambda: wood()), ('metal', lambda: metal()), ('chrome', chrome), ('steel', steel), ('iron', iron), ('brass', brass), ('copper', copper),
    ('cloth', lambda: cloth('#c8302e', '#efe6d4')), ('leaf', lambda: leaf()), ('marble', lambda: marble()), ('windows', lambda: windows()), ('emit', lambda: emit('#ff5a50', 4, 3)), ('glass', lambda: glass())]
FLOORS = [('slabs', slabs), ('asphalt', asphalt), ('cobble', cobble), ('checker', checker), ('checker large', lambda: checker('#2a2630', '#d8cdb8', .5)), ('gravel', gravel),
          ('marble tile', lambda: marble(tile=(1., 3.))), ('carpet', lambda: carpet(c2='#d8a850')), ('tar', tar), ('water', water), ('wood floor', lambda: wood('#8a5a3a')), ('steel floor', steel)]


def sheet_walls(K):
    f = flat('#efe6d4')
    for i, (n, m) in enumerate(WALLS):
        c, r = i % 10, i // 10
        u, y = 6 + c * 64, 58 + r * 74
        g = G('w' + n)
        z = Z(y)
        d = r * -.0
        g.box(X(u), X(u + 58), d, d + .3, z - 2.1, z, m())
        g.box(X(u), X(u + 58), d - .12, d + .3, z - 2.12, z - 2.0, m())
        g.build()
        text(n, X(u + 29), z - 2.27, .13, f, 'BebasNeue-Regular.ttf', y=-.03, ext=.002, bev=0, name='t sharp')
    g = G('back')
    g.box(X(-50), X(700), .31, .4, -2, 9, stone('#5a5466'))
    g.build()


sheet_walls.size = (640, 40, 290)


def sheet_floors(K):
    f = flat('#efe6d4')
    for i, (n, m) in enumerate(FLOORS):
        c, r = i % 6, i // 6
        u, y = 6 + c * 106, 60 + r * 84
        g = G('f ' + n)
        g.box(X(u), X(u + 100), D(y + 64), D(y), -.1, 0, m())
        if n == 'wood floor':
            for k in range(8):
                g.box(X(u), X(u + 100), D(y + 8 * k + 7.8), D(y + 8 * k), 0, .01, m())
        g.box(X(u + 40), X(u + 60), D(y + 30), D(y + 26), 0, .6, paint('#c84a3a'))
        g.build()
        text(n, X(u + 50), 0., .16, f, 'BebasNeue-Regular.ttf', y=D(y + 72), ext=.002, bev=0, name='t sharp')


sheet_floors.size = (640, 50, 230)
