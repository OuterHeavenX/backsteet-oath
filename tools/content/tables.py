"""The game's tables as the game sees them: game/data/*.json with the files of game/data/after laid over them
(docs/AFTER_HOURS.md). The same rules as lay_over() in game/scripts/autoload/content.gd.

    import tables; tables.rooms(); tables.table('encounters')
"""
import json
import os

DATA = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')), 'game', 'data')
AFTER = ('lamps', 'calls', 'bigtop', 'line', 'inspectors', 'story')                    # the order counts: content.gd, AFTER
WHERE = {'rooms': ('rooms', 'rooms'), 'encounters': ('encounters', 'rooms'), 'lines': ('dialogue', 'lines'), 'npc': ('dialogue', 'npc'),
         'bubbles': ('dialogue', 'bubbles'), 'captions': ('dialogue', 'captions'), 'looks': ('dialogue', 'looks'), 'short': ('dialogue', 'short'),
         'characters': ('characters', 'characters'), 'items': ('items', 'items'), 'quests': ('quests', 'quests'), 'shops': ('shops', 'shops'),
         'services': ('shops', 'services'), 'skills': ('skills', 'skills'), 'weapons': ('weapons', 'weapons'), 'upgrades': ('weapons', 'upgrades'),
         'enemies': ('enemies', None), 'story': ('story', None), 'tuning': ('tuning', None)}


def lay_over(base, over):
    for k, v in over.items():
        if k.startswith('_'):
            continue
        if isinstance(v, dict) and k[-1:] == '~' and isinstance(base.get(k[:-1]), list):    # "name~": {"<id or number>": {..}}
            for q, change in v.items():
                rows = [e for e in base[k[:-1]] if isinstance(e, dict) and str(e.get('id', '')) == q]
                if not rows and q.isdigit() and int(q) < len(base[k[:-1]]) and isinstance(base[k[:-1]][int(q)], dict):
                    rows = [base[k[:-1]][int(q)]]
                if not rows:
                    raise KeyError('nothing in the list %s is called %s' % (k[:-1], q))
                for e in rows:
                    lay_over(e, change)
        elif isinstance(v, list) and k[-1:] in '+<':
            have = base.get(k[:-1])
            have = have if isinstance(have, list) else []
            base[k[:-1]] = have + v if k[-1] == '+' else v + have
        elif isinstance(v, dict) and isinstance(base.get(k), dict):
            lay_over(base[k], v)
        else:
            base[k] = v
    return base


def after(name, data=DATA):
    p = os.path.join(data, 'after', name + '.json')
    if not os.path.exists(p):
        return {}
    with open(p) as fh:
        return json.load(fh)


def table(name, data=DATA):
    f, root = WHERE[name]
    with open(os.path.join(data, f + '.json')) as fh:
        t = json.load(fh)
    t = t[root] if root else t
    for a in AFTER:
        lay_over(t, after(a, data).get(name, {}))
    return t


def rooms(data=DATA):
    return table('rooms', data)
