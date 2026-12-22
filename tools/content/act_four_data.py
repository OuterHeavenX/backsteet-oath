#!/usr/bin/env python3
"""Puts Act IV (docs/ACT_FOUR.md) into game/data/*.json.

The numbers, rooms, fights, items and jobs are in tools/content/act4/data/*.json, the words in
tools/content/act4/text_*.py. Change them there and run this again: it takes out what it wrote before and writes the
present state, so it can be run any number of times. Files keep their formatting (json.dumps indent=1); shops.json and
tuning.json are laid out by hand, so those two are edited as text.

Usage: python3 tools/content/act_four_data.py
"""
import collections
import importlib.util
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'game', 'data')
SRC = os.path.join(ROOT, 'tools', 'content', 'act4')
OD = collections.OrderedDict
MARK = 'a4'         # every list entry this script adds to a shipped room carries "a4": true


def load(name):
    with open(os.path.join(DATA, name + '.json')) as f:
        return json.load(f, object_pairs_hook=OD)


def save(name, d):
    p = os.path.join(DATA, name + '.json')
    with open(p) as f:
        nl = f.read().endswith('\n')
    with open(p, 'w') as f:
        f.write(json.dumps(d, indent=1) + ('\n' if nl else ''))


def plan(name):
    with open(os.path.join(SRC, 'data', name + '.json')) as f:
        return json.load(f, object_pairs_hook=OD)


def texts():
    """The three evenings of the script, as far as they are written."""
    out = {k: OD() for k in ('LINES', 'BUBBLES', 'CAPTIONS', 'CHAT', 'LOOKS', 'SHORT')}
    for n in ('text_west', 'text_uptown', 'text_fair'):
        p = os.path.join(SRC, n + '.py')
        if not os.path.exists(p):
            continue
        spec = importlib.util.spec_from_file_location(n, p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m.SHORT = OD()
        for t in ('TOASTS', 'HUD', 'LOCKS'):             # one table in the game: a message, a word on the HUD, why a door is shut
            for i, v in getattr(m, t, {}).items():
                m.SHORT[('lock ' if t == 'LOCKS' else 'hud ' if t == 'HUD' else '') + i] = v
        for k in ('LINES', 'BUBBLES', 'CAPTIONS', 'CHAT', 'LOOKS', 'SHORT'):
            for i, v in getattr(m, k, {}).items():
                if k in ('CHAT', 'LOOKS') and i in out[k]:
                    out[k][i] = list(out[k][i]) + list(v)
                else:
                    assert i not in out[k], 'two texts called %s' % i
                    out[k][i] = v
        for k in ('GANG_CALLS', 'GANG_SAYS', 'GANG_NEXT'):
            for g, v in getattr(m, k, {}).items():
                out.setdefault(k, OD())[g] = v
        for r in getattr(m, 'CARDS', []):
            out.setdefault('CARDS', []).append(r)
        for i, v in getattr(m, 'REPLACE', {}).items():       # shipped texts that change
            out.setdefault('REPLACE', OD())[i] = v
        for i, plates in getattr(m, 'NAMES', {}).items():    # what stands on a name plate while the name is still a secret
            if i in m.LINES:
                out['LINES'][i] = [list(r[:3]) + [dict(r[3] if len(r) > 3 else {}, **{'as': plates[r[0]]})] if r[0] in plates else r for r in m.LINES[i]]
    return out


def put_after(od, after, new):
    """`new` goes right behind key `after`; keys that are there already are moved."""
    out = OD()
    for k, v in od.items():
        if k in new:
            continue
        out[k] = v
        if k == after:
            out.update(new)
    for k, v in new.items():
        out.setdefault(k, v)
    return out


def renew(lst, new):
    """A list of a shipped room: what this script added before goes, the present entries come."""
    keep = [x for x in lst if not (isinstance(x, dict) and x.get(MARK))]
    return keep + [OD(list(x.items()) + [(MARK, True)]) for x in new]


# ------------------------------------------------------------------------------------------------------------------
def story():
    s, p, d = load('story'), plan('stages'), plan('districts_people')
    new = [x for x in p['order'] if x.startswith('a4_')]
    order = [x for x in s['order'] if x not in new]
    i = order.index('rook') + 1
    s['order'] = order[:i] + new + order[i:]
    s['acts'].update(p['acts'])
    for k in ('objectives', 'details'):
        s[k] = put_after(s[k], 'rook', p[k])
    s['notes'].update(d['notes'])
    s['districts'].update(d['districts'])
    rest = [x for x in s['credits'] if x not in d['credits']]      # the new faces close the list of the cast
    i = rest.index('#Special Thanks')
    s['credits'] = rest[:i] + d['credits'] + rest[i:]
    save('story', s)


def rooms():
    r, new, old = load('rooms'), plan('rooms')['rooms'], plan('old_rooms')
    for rid, v in new.items():
        r['rooms'][rid] = v
    for rid, ch in old.items():
        t = r['rooms'][rid]
        t.setdefault('exits', OD()).update(ch.get('exits', {}))
        if 'music_if' in ch:
            t['music_if'] = ch['music_if']
        for d in ch.get('doors', []):
            hit = [x for x in t['doors'] if x['id'] == d['id']]
            if hit:
                hit[0].update(d)
            else:
                t['doors'].append(d)
        for kind, c in ch.get('old_props', {}).items():   # something that stood there before the act and may have to go
            hit = [x for x in t.get('props', []) if x['type'] == kind and not x.get(MARK)]
            assert hit, '%s has no %s' % (rid, kind)
            hit[0].update(c)
        if 'props' in ch:
            t['props'] = renew(t.get('props', []), ch['props'])
    save('rooms', r)


def encounters():
    e, new, old = load('encounters'), plan('encounters')['rooms'], plan('old_rooms')
    E = e['rooms']
    for rid, v in new.items():
        if not rid.endswith(' (add)'):
            E[rid] = v
            continue
        t = E.setdefault(rid[:-6], OD())
        for k in ('npcs', 'waves', 'events'):
            if k in v:
                t[k] = renew(t.get(k, []), v[k])
        for k in v:
            assert k in ('npcs', 'waves', 'events'), k
    for rid, ch in old.items():
        t = E.setdefault(rid, OD())
        for who, c in ch.get('npcs', {}).items():
            hit = [n for n in t.get('npcs', []) if n['id'] == who and not n.get(MARK)]
            assert hit, '%s has no %s' % (rid, who)
            for n in hit:
                for k, val in c.items():
                    if k == 'hide_if' and n.get(k):         # one more reason, not all the old ones again
                        have = [x.strip() for x in n[k].split('|')]
                        val = ' | '.join(have + [x.strip() for x in val.split('|') if x.strip() not in have])
                    n[k] = val
        for wid, c in ch.get('waves', {}).items():      # a quest's fight that has to wait while the act is played in its street
            hit = [w for w in t.get('waves', []) if w['id'] == wid and not w.get(MARK)]
            assert hit, '%s has no wave %s' % (rid, wid)
            hit[0].update(c)
        for v in ch.get('events', []):
            hit = [x for x in t.get('events', []) if x['id'] == v['id'] and not x.get(MARK)]
            if hit:
                hit[0].update(v)
        fresh = [v for v in ch.get('events', []) if not [x for x in t.get('events', []) if x['id'] == v['id'] and not x.get(MARK)]]
        if fresh:
            t['events'] = renew(t.get('events', []), fresh)
    save('encounters', e)


def fighters(tx):
    g, b, d = plan('gangs'), plan('bosses'), plan('districts_people')
    e = load('enemies')
    for k, v in g['gangs'].items():
        v = OD(v)
        for key, src in (('calls', 'GANG_CALLS'), ('says', 'GANG_SAYS'), ('next', 'GANG_NEXT')):
            if tx.get(src, {}).get(k):
                v[key] = tx[src][k]
        e['gangs'][k] = v
    e['bosses'].update(b['bosses'])
    e['district_tier'].update(d['district_tier'])
    save('enemies', e)
    w = load('weapons')
    w['weapons'].update(g['weapons'])
    save('weapons', w)
    a = load('attacks')
    a['enemy'].update(b['attacks.enemy'])
    save('attacks', a)


def tuning():
    """The block "act4" of tuning.json: `band` and the rules of the queue stay as they are, the plan's other numbers go
    in below, one group a line."""
    p = os.path.join(DATA, 'tuning.json')
    with open(p) as f:
        s = f.read()
    new = plan('bosses')['tuning.act4']
    now = json.loads(s, object_pairs_hook=OD)['act4']
    head = s.index(' "act4": {')
    end = s.index('\n },', head)
    body = s[head:end]
    cut = body.find(',\n  "_plan"')
    if cut >= 0:
        body = body[:cut]
        now = json.loads('{' + body + '}}', object_pairs_hook=OD)['act4']
    rows = ['  "_plan": "From tools/content/act4/data/bosses.json by tools/content/act_four_data.py; docs/ACT_FOUR.md, 5.2 and 6, says what they are."']
    for k, v in new.items():
        if k in now or k == 'band':
            continue
        rows.append('  %s: %s' % (json.dumps(k), json.dumps(v)))
    s = s[:head] + body + ',\n' + ',\n'.join(rows) + s[end:]
    json.loads(s)
    with open(p, 'w') as f:
        f.write(s)


def goods():
    d = plan('items_shops_quests')
    i = load('items')
    i['items'].update(d['items'])
    save('items', i)
    q = load('quests')
    q['quests'].update(d['quests'])
    q['quests']['case1']['requires'] = 'act3_done | game_complete'      # Price's booth opened after the ending, which now is Act III's
    save('quests', q)
    p = os.path.join(DATA, 'shops.json')
    with open(p) as f:
        s = f.read()
    for sid, v in d['shops'].items():
        s = re.sub(r',\n +"%s": +\{"name"[^\n]*\}' % sid, '', s)
        row = '    %-12s%s' % (json.dumps(sid) + ':', json.dumps(v, ensure_ascii=False))
        at = s.index('\n  },\n  "services"')
        s = s[:at] + ',\n' + row + s[at:]
    if '"bw_steps"' not in s:
        s = s.replace('"fr_bridge": "Floodgate Bridge"}', '"fr_bridge": "Floodgate Bridge", "bw_steps": "Seagate Steps", "up_velvet": '
                      '"Velvet Street"},\n            "stops_if": {"bw_steps": "bw_gate_open", "up_velvet": "a4_nana_met"}')
    json.loads(s)
    with open(p, 'w') as f:
        f.write(s)


def people(tx):
    c = load('characters')
    c['characters'].update(plan('districts_people')['characters'])
    save('characters', c)
    d = load('dialogue')
    for k in [k for k in d['lines'] if k in set(d.get('a4_ids', []))]:
        del d['lines'][k]
    for k, v in tx.get('REPLACE', {}).items():
        assert k in d['lines'], k
        d['lines'][k] = v
    for k, v in tx['LINES'].items():
        assert k not in d['lines'], 'the shipped script has a %s' % k
        d['lines'][k] = [list(x) for x in v]
    d['a4_ids'] = list(tx['LINES'])
    d['bubbles'] = tx['BUBBLES']
    d['short'] = tx['SHORT']
    d['captions'] = tx['CAPTIONS']
    d['looks'] = tx['LOOKS']
    if 'CARDS' in tx:
        d['cards'] = tx['CARDS']
    for who, say, cond in (('benny', 'benny_4', 'act4_done'), ('price', 'price_diner', 'act3_done | game_complete')):
        for row in d['npc'][who]:
            if row.get('say') == say:
                row['if'] = cond
    for who, rows in tx['CHAT'].items():
        d['npc'][who] = renew(d['npc'].get(who, []), [])
        d['npc'][who] = [OD(list(OD(x).items()) + [(MARK, True)]) for x in rows] + d['npc'][who]
    save('dialogue', d)


CORRECT = {      # docs/ACT_FOUR.md, 16: the game plays in 1988
    'dialogue': [('case1_offer', "'04", "'68"), ('case2_offer', "'09", "'73"), ('case3_offer', "'05", "'69"), ('paint2_fetch', '1991', '1981'),
                 ('paint4_fetch', "'62", "'31"), ('paint4_offer', 'ifty years', 'eventeen years'), ('train2_return', 'ifty years', 'eventeen years'),
                 ('train3_done', 'ifty years', 'eventeen years'), ('train4_board', 'ifty years', 'eventeen years'), ('train1_offer', "since '79", "since '71"),
                 ('tess_reunion_pre', 'Number four on the list.', 'Top of the list.'), ('tess_list', 'Mom had a stroke in January.', 'Mom had a stroke in November.'),
                 ('kowal_deed', 'Three weeks after her funeral.', 'Three weeks after she died.')],
    'items': [('dukes_letter', "'09", "'73"), ('chop_logbook', "'05", "'69"), ('uv_lamps', '1984-1991', '1974-1981'), ('line_photo', '1962', '1931')],
    'quests': [('case1', "'04", "'68"), ('case2', "'09", "'73"), ('case3', "'05", "'69")],
}


def corrections():
    left = []
    for name, rows in CORRECT.items():
        d = load(name)
        t = d['lines'] if name == 'dialogue' else d[name]
        for key, a, b in rows:
            s = json.dumps(t[key])
            fix = [(a, b)]
            if a == 'ifty years':
                fix = [('Fifty years', 'Seventeen years'), ('fifty years', 'seventeen years')]
            hit = False
            for x, y in fix:
                x, y = json.dumps(x)[1:-1], json.dumps(y)[1:-1]
                hit = hit or x in s or y in s
                s = s.replace(x, y)
            if not hit:
                left.append('%s %s: neither %r nor %r' % (name, key, a, b))
            t[key] = json.loads(s, object_pairs_hook=OD)
        save(name, d)
    return left


if __name__ == '__main__':
    tx = texts()
    story()
    rooms()
    encounters()
    fighters(tx)
    tuning()
    goods()
    people(tx)
    for x in corrections():
        print('not corrected:', x)
    print('Act IV data applied: %d text pieces, %d bubbles, %d captions' % (len(tx['LINES']), len(tx['BUBBLES']), len(tx['CAPTIONS'])))
