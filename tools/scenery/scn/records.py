"""What a room tells the game besides its pictures (lamps, smoke, mirrors on the ground, small life), put together from the room and its story states.

Every story state builds the whole room anew, so its lists hold everything the room has anyway. `add_state` finds what is new in the state and what ended
with it. A thing that carries conditions of its own (`K.glow(..., unless='act4_done')`) is no business of the states: it stays as the room wrote it.
`once` sees to it that nothing is there twice: a lamp two states have in common shines while either of them lasts, not twice as bright."""
import itertools
import json

KEYS = ('glows', 'ambient', 'reflect', 'life')
OWN = ('requires', 'unless', 'entry')


def bare(e):
    return json.dumps({k: v for k, v in e.items() if k not in OWN}, sort_keys=True, default=float)


def whole(e):
    return json.dumps(e, sort_keys=True, default=float)


def painted(e):
    """a moving part that was rendered with the room (flickers, animations, sprites), not one of the room's own lines"""
    return e.get('type') in ('flicker', 'anim') or 'pivot' in e


def own(e):
    return {k: e[k] for k in ('requires', 'unless') if k in e}


def lists(K):
    return {key: [dict(e) for e in getattr(K, key)] for key in KEYS}


# ---------------------------------------------------------------------------------------------- conditions as the game reads them: a & b | !c
def _not(t):
    return t[1:].strip() if t.startswith('!') else '!' + t


def terms(e):
    """the conditions of an entry as a list of sets of terms: it is there when all terms of one of the sets hold"""
    split = lambda c: [frozenset(t.strip() for t in part.split('&') if t.strip()) for part in str(c).split('|')]
    yes = split(e['requires']) if e.get('requires') else [frozenset()]
    if e.get('unless'):
        for part in split(e['unless']):
            yes = [y | {_not(t)} for y in yes for t in part]
    return tidy(yes)


def tidy(sets):
    sets = {s for s in sets if not any(_not(t) in s for t in s)}
    while True:
        sets = {s for s in sets if not any(o < s for o in sets)}
        for s, term in ((s, t) for s in sorted(sets, key=sorted) for t in sorted(s)):
            if any(_not(term) in o and o - {_not(term)} <= s - {term} for o in sets):      # x & y | !x  =  y | !x
                sets = sets - {s} | {s - {term}}
                break
        else:
            return sets


def put(e, sets):
    """the entry with these conditions"""
    e = {k: v for k, v in e.items() if k not in ('requires', 'unless')}
    if frozenset() not in sets:
        e['requires'] = ' | '.join(' & '.join(sorted(s, key=lambda t: (t.startswith('!'), t))) for s in sorted(sets, key=lambda s: (len(s), sorted(s))))
    return e


# ---------------------------------------------------------------------------------------------- putting it together
def either(*conditions):
    """one condition out of several (or None): this or that, every term once"""
    return ' | '.join(dict.fromkeys(q.strip() for c in conditions if c for q in c.split('|')))


def add_state(meta, room, K2, st, states):
    """meta: the lists of the room so far (changed in place, only ever made longer). room: `lists(K)` of the room without any state. K2: the room in this state"""
    gate = {k: st[k] for k in OWN if k in st}
    over = st.get('over')
    under = own(states[over]) if over else None
    for key in KEYS:
        old, now = meta[key], getattr(K2, key)
        always = {whole(e) for e in room[key] if own(e)}                            # with conditions of their own, and in the room anyway
        first = [bare(e) for e in room[key]]                                        # these stand at the beginning of `old`
        plain = {b for b, e in zip(first, room[key]) if not own(e)}
        there = plain | {bare(o) for o in old if over and own(o) == under}
        have = {bare(e) for e in now}
        for i, e in enumerate(old):                                                 # gone in this state
            mine = i < len(first) and bare(e) == first[i] and not own(room[key][i]) or over and own(e) == under
            if mine and not painted(e) and bare(e) not in have and 'requires' in gate:
                e['unless'] = either(e.get('unless'), gate['requires'])
                e.update(entry=True) if st.get('entry') else None
        for e in now:
            if own(e):
                if whole(e) not in always:                                          # its own conditions, and only while the state lasts
                    both = tidy([a | b for a in terms(e) for b in terms(gate)])
                    old.append(dict(put(e, both), **({'entry': True} if st.get('entry') else {})))
            elif bare(e) not in there:                                              # new in this state
                old.append(dict(e, **gate))


def once(entries):
    """the same thing under several conditions becomes one thing that is there under any of them"""
    same = {}
    for e in entries:
        same.setdefault(bare(e), []).append(e)
    out = []
    for e in entries:
        twins = same.pop(bare(e), None)
        if twins is None:
            continue
        if len(twins) > 1 and not (own(e) == {} and all(own(t) == {} for t in twins)):
            every = tidy([s for t in twins for s in terms(t)])
            like = [t for t in twins if terms(t) == every]
            e = like[0] if like else put(e, every)
            if not all(t.get('entry') for t in twins):
                e = {k: v for k, v in e.items() if k != 'entry'}
            twins = [e]
        out += twins
    return out


def write(meta):
    for key in KEYS:
        meta[key] = once(meta[key])
