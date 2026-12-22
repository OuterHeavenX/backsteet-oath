#!/usr/bin/env python3
"""Reads the three evenings of Act IV as one script and says what is wrong with it.

    python3 tools/content/act4/check_text.py        every message that EXPLAINED has no answer for; exit code 1 if there is one
    python3 tools/content/act4/check_text.py -v     also the explained ones, the longest scenes, and sentences said twice

What it looks at: ids (twice, unknown, never used), the length of boxes and pieces, speakers, moods and portraits, who says
"hon", rows of CHAT and LOOKS that can never be reached, flags and stages that do not exist, and every line that stands in
quotation marks in docs/ACT_FOUR.md (all spoken sections: 2, 3.5, 6, 7, 8, 9 and 11).
"""
import collections
import importlib.util
import itertools
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
FILES = ('text_west', 'text_uptown', 'text_fair')
TALK = ('LINES', 'BUBBLES', 'CAPTIONS')                       # id -> rows with a speaker
SHORT = ('TOASTS', 'HUD', 'LOCKS')                            # id -> one text
MOODS = ('neutral', 'happy', 'angry', 'sad', 'surprised', 'tender')
BOX, PIECE, BUBBLE, FACES = 165, 10, 90, 4
KINDS = {'do': 2, 'say': 2, 'bubbles': 2, 'captions': 2, 'ask': 3, 'set': 2, 'if': 4}

# Stages in order, and the flags that everybody has on entering them (section 2 of the plan).
STAGES = collections.OrderedDict([
    ('rook', ''), ('a4_west', 'boss_rook act3_done'), ('a4_pier', 'a4_hammer_seen a4_nails_done a4_fence_open tess_met'),
    ('a4_uptown', 'a4_view_seen a4_lady_seen a4_late_seen a4_ladder_seen a4_ladder_done bw_gate_open boss_birdie'),
    ('a4_tower', 'a4_nana_met a4_ride_done a4_model_seen'),
    ('a4_tell', 'a4_lobby_clear a4_bell_out a4_lift_done a4_paper_done boss_quill a4_line_dead a4_crown_seen'),
    ('a4_fair', 'a4_told a4_frame_seen'), ('a4_date', 'a4_crew_done a4_brk1 a4_brk2 a4_brk3 a4_lights_done'),
    ('a4_sunrise', 'a4_arch_done a4_booth_done a4_bottles_done a4_dance_done a4_date_done has:organ_roll'),
    ('epilogue', 'a4_four_seen boss_georgina a4_evening a4_walk_seen act4_done game_complete'),
])
SHIPPED = set('tess_met tess_roof_done tess_raid_done fell_paid fell_exposed fell_arrested told<45 told<120'.split())

# The way through the act that everybody walks, scene by scene, for a save that has seen everything before it.
MAIN = [
    ('evening 1', 'a4_open_diner a4_hammer a4_fence a4_view a4_lady a4_late a4_ladder_after birdie_intro birdie_defeat'),
    ('evening 2', 'a4_nana a4_model a4_lobby a4_lift quill_intro quill_defeat a4_crown a4_phone a4_frame'),
    ('evening 3', 'a4_otto a4_antenna a4_arch a4_booth a4_strikes a4_dance a4_name a4_gondola a4_four a4_crane a4_dawn '
                  'a4_walk a4_shadows a4_welcome'),
]
TYPICAL = {'tess_met', 'tess_roof_done', 'tess_raid_done', 'has:window_list', 'told<45', 'told<120', 'has:organ_roll'}
LATECOMER = {'has:organ_roll', 'fell_paid', 'quest:case2=done', 'quest:case3=done'}      # never met Tess, slow, took the money
LATE_SWAP = {'a4_fence': 'a4_fence_nomet', 'a4_view': 'a4_catchup', 'a4_late': 'a4_late_truth'}

EXPLAINED = {
    'TOASTS harold_fight': 'jobs_pier.gd use_harold(): somebody asks him while a wave is on',
    'TOASTS a4_bus_date': 'world.gd open_bus(): somebody wants to take the bus in the middle of the date',
    # what a message says (a part of it): why it may stay
    'a4_fence has up to 12 boxes': 'nine as a rule; more for a save that missed the roof or has no window list',
    'a4_fence_nomet has up to 11 boxes': 'the same: her first scene, and Price hands over the list',
    'a4_crown has up to 16 boxes': 'two halves; between them he walks along the glass himself',
    'a4_phone has up to 14 boxes': 'ten as a rule; the slow run adds one, the $600 three',
    'a4_gondola has up to 16 boxes': 'the wheel: the one scene that may (section 8)',
    'velvet2 has up to': 'four people in four places', 'harold1 has up to': 'an offer, five cards in five places, a return',
    'harold3 has up to': 'the shop, the lift, after the fight, the organ',
    'harold4 has up to': 'an offer, then two halves round the song',
    'tuesday has up to': 'six talks, one a visit',
    'SCENES a4_lobby sets': 'after the fight', 'SCENES a4_lift sets': 'after the ride', 'SCENES a4_dance sets': 'played, not told (section 11)',
    'SCENES a4_crown sets': 'after the walk; a4_tell begins with his first step, because then the clock runs',
    'SCENES a4_booth sets': 'the first box is the question; the flag comes before the curtain',
    'SCENES a4_strikes sets': 'the first box is the question; the flag comes before the first ball',
    'SCENES a4_gondola sets a4_wide': 'only which picture is shown', 'SCENES a4_crane sets': 'set in the fight',
    'SCENES a4_shadows sets': 'after the closing image (9.3)',
    'a4_tonight_seen': 'the card TONIGHT: on the black after the door frame; an older save has it at the arch (crew.gd)',
    '"If I say your name on the air': 'shipped long ago; this act only answers it',
    '"stand here, press ACTION"': 'not spoken: says what a ring on the floor means',
}


def load():
    mods = []
    for f in FILES:
        spec = importlib.util.spec_from_file_location(f, os.path.join(HERE, f + '.py'))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m.source = open(os.path.join(HERE, f + '.py'), encoding='utf-8').read()
        mods.append(m)
    return mods


def plan():
    """The plan without its data blocks, cut at its headings: number -> text. And the data blocks."""
    text = open(os.path.join(ROOT, 'docs', 'ACT_FOUR.md'), encoding='utf-8').read()
    data = [json.loads(b) for b in re.findall(r'```json\n(.*?)```', text, re.S) if b.lstrip().startswith('{')]
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    parts, no = collections.OrderedDict(), '0'
    for line in text.split('\n'):
        m = re.match(r'#+ (\d+(?:\.\d+)?)', line)
        no = m.group(1) if m else no
        parts.setdefault(no, []).append(line)
    return parts, data


def plain(s):
    return ' '.join(re.sub(r'[^a-z0-9{}$]+', ' ', s.lower().replace("'", '').replace('\u2019', '')).split())


def holds(cond, true):
    """GameState.check() for a set of terms that are true."""
    if '|' in cond:
        return any(holds(c, true) for c in cond.split('|'))
    for t in (t.strip() for t in cond.split('&')):
        if t and (t.lstrip('!') in true) == t.startswith('!'):
            return False
    return True


def at_stage(cond, stage, flags):
    """The same with the stage terms worked out."""
    order = list(STAGES)

    def term(m):
        if m.group(2) not in order:                                       # reported as a flag message
            return 'no'
        a, b = order.index(stage), order.index(m.group(2))
        ok = {'>=': a >= b, '<=': a <= b, '==': a == b, '>': a > b, '<': a < b}[m.group(1)]
        return 'yes' if ok else 'no'
    return holds(re.sub(r'stage\s*(>=|<=|==|>|<)\s*(\w+)', term, cond), flags | {'yes'})


def reachable(rows, i):
    """Is there a moment at which row i is the first that holds? Tries every stage with every mixture of the flags that are
    open there: those set during the stage and those that not everybody has."""
    given = [set(v.split()) for v in STAGES.values()]
    asked = {t.strip().lstrip('!') for r in rows[:i + 1] for t in re.split(r'[&|]', r) if t.strip()}
    asked = {t for t in asked if not t.startswith('stage')}
    have = set()
    for n, stage in enumerate(STAGES):
        have |= given[n]
        later = set().union(*given[n + 2:])
        free = sorted(asked - have - later)[:10]
        for pick in itertools.product((False, True), repeat=len(free)):
            flags = have | {f for f, on in zip(free, pick) if on}
            if at_stage(rows[i], stage, flags) and not any(at_stage(r, stage, flags) for r in rows[:i]):
                return True
    return False


def steps(seq):
    for s in seq:
        yield s
        if s[0] == 'if':
            for b in s[2:]:
                for t in steps(b):
                    yield t


def longest(seq, size):
    n = 0
    for s in seq:
        if s[0] in ('say', 'ask'):
            n += size.get(s[1], 0)
        elif s[0] == 'if':
            n += max(longest(b, size) for b in s[2:])
    return n


def walked(seq, size, true):
    n = 0
    for s in seq:
        if s[0] in ('say', 'ask'):
            n += size.get(s[1], 0)
        elif s[0] == 'if':
            n += walked(s[2] if holds(s[1], true) else (s[3] if len(s) > 3 else []), size, true)
    return n


def main():
    mods, (parts, data) = load(), plan()
    msg = []

    def say(kind, what):
        msg.append((kind, what))

    # ---- one script: every table of the three files in one
    all_of, home = {k: collections.OrderedDict() for k in TALK + SHORT + ('SCENES', 'NAMES')}, {}
    rows_of = {'CHAT': collections.OrderedDict(), 'LOOKS': collections.OrderedDict()}
    for m in mods:
        for k, table in all_of.items():
            found = re.findall(r"^%s\['([^'%%]+)'\] = " % k, m.source, re.M)
            for i in {i for i in found if found.count(i) > 1}:
                say('id', '%s %s is written twice in %s' % (k, i, m.__name__))
            for i, v in getattr(m, k, {}).items():
                if i in table:
                    say('id', '%s %s is in %s and in %s' % (k, i, home[k, i], m.__name__))
                table[i], home[k, i] = v, m.__name__
        for k, table in rows_of.items():
            for i, rows in getattr(m, k, {}).items():
                table.setdefault(i, []).extend((r['if'], r['say']) if k == 'CHAT' else tuple(r) for r in rows)
    kinds = collections.defaultdict(list)
    for k in TALK + ('TOASTS', 'HUD'):
        for i in all_of[k]:
            kinds[i].append(k)
    for i, k in kinds.items():
        if len(k) > 1:
            say('id', '%s is the name of two things: %s' % (i, ', '.join(k)))
    # ---- {holes}: Story.format_text fills in keys and {move}, part.gd {n} in the short words, the scene of the call {told}
    keys = open(os.path.join(ROOT, 'game', 'scripts', 'autoload', 'story.gd')).read()
    keys = set(re.findall(r'"(\w+)"', re.search(r'TOKENS\b[^\[]*(\[.*?\])', keys, re.S).group(1))) | {'move'}
    for k in TALK + SHORT:
        for i, v in all_of[k].items():
            for hole in sorted(set(re.findall(r'\{([^}]*)\}', str(v if isinstance(v, str) else [list(r)[:3] for r in v]))) - keys
                               - ({'n'} if k in SHORT else {'told'})):
                say('spelling', '%s %s: nothing in the game fills in {%s}' % (k, i, hole))
    cards = [c for m in mods for c in getattr(m, 'CARDS', [])]
    swaps = [r for m in mods for v in getattr(m, 'REPLACE', {}).values() for r in v]
    gangs = [t for m in mods for k in ('GANG_CALLS', 'GANG_SAYS', 'GANG_NEXT') for v in getattr(m, k, {}).values()
             for g in (v.values() if hasattr(v, 'values') else [v]) for t in g]

    # ---- speakers, moods, lengths, spelling
    shipped = json.load(open(os.path.join(ROOT, 'game', 'data', 'characters.json'), encoding='utf-8'))
    shipped = next((v for v in shipped.values() if isinstance(v, dict) and 'nico' in v), shipped)
    new = next(d['characters'] for d in data if 'characters' in d)
    faces = collections.defaultdict(set)
    size = {i: len(v) for i, v in all_of['LINES'].items()}
    for k in TALK:
        for i, rows in all_of[k].items():
            for r in rows:
                who, text = r[0], r[2] if k == 'LINES' else r[1]
                here = '%s %s (%s)' % (k, i, who)
                if who not in shipped and who not in new:
                    say('speaker', '%s: nobody of that name' % here)
                if k == 'LINES':
                    if r[1] not in MOODS:
                        say('mood', '%s: %s' % (here, r[1]))
                    if new.get(who, {}).get('portrait'):
                        faces[new[who]['portrait']].add(r[1])
                if len(text) > (BOX if k == 'LINES' else BUBBLE if k == 'BUBBLES' else 100):
                    say('length', '%s: %d characters' % (here, len(text)))
                if who != 'dot' and re.search(r'\bhon\b', text, re.I):
                    say('hon', here)
            if k == 'LINES' and len(rows) > PIECE:
                say('length', '%s %s has %d boxes' % (k, i, len(rows)))
    for p, moods in sorted(faces.items()):
        if len(moods) > FACES:
            say('mood', 'portrait %s needs %d faces: %s' % (p, len(moods), ', '.join(sorted(moods))))
    single = [('%s %s' % (k, i), t) for k in SHORT for i, t in all_of[k].items()]
    single += [('LOOKS ' + i, r[1]) for i, rows in rows_of['LOOKS'].items() for r in rows if ' ' in r[1]]
    single += [('CARDS', c[1]) for c in cards] + [('GANG', t) for t in gangs]
    spoken = [('%s %s' % (k, i), r[2] if k == 'LINES' else r[1]) for k in TALK for i, rows in all_of[k].items() for r in rows]
    for here, t in single + spoken:
        if here in [s[0] for s in single] and re.search(r'\bhon\b', t, re.I):
            say('hon', here)
        if t != t.strip() or '  ' in t or re.search(r'[*_]|[^\x20-\x7e]', t):
            say('spelling', '%s: spaces, asterisks or odd characters in "%s"' % (here, t[:50]))
        if here.startswith(('CARDS', 'LOOKS')) and len(t) > BOX + 10:
            say('length', '%s: %d characters: %s' % (here, len(t), t[:40]))

    # ---- stage directions: form, ids, flags
    flags = set(re.findall(r'`([\w<>]+)`', '\n'.join(parts['14.1']))) | {'a4_lamp%d' % n for n in range(1, 13)} | SHIPPED
    flags |= {'a4_box_' + b for b in ('henderson', 'odette', 'strand', 'benny', 'spoon', 'precinct')}
    flags |= {f for v in STAGES.values() for f in v.split()}
    used, prose = collections.defaultdict(set), []

    def terms(cond, here):
        for t in re.split(r'[&|]', cond):
            t = t.strip().lstrip('!')
            m = re.match(r'stage\s*(?:>=|<=|==|>|<)\s*(\w+)$', t)
            if m and m.group(1) not in STAGES:
                say('flag', '%s: no stage %s' % (here, m.group(1)))
            if t and not m and not t.startswith(('quest:', 'has:')) and t not in flags and not t.endswith('_intro_seen'):
                say('flag', '%s: the plan has no flag %s' % (here, t))
    table_of = {'say': 'LINES', 'ask': 'LINES', 'bubbles': 'BUBBLES', 'captions': 'CAPTIONS'}
    for sid, seq in all_of['SCENES'].items():
        for s in steps(seq):
            if s[0] not in KINDS or not 2 <= len(s) <= KINDS[s[0]] or (s[0] != 'if' and len(s) != KINDS[s[0]]):
                say('step', '%s: %r' % (sid, s[:2]))
            elif s[0] in table_of:
                if s[0] == 'ask':
                    single += [('SCENES %s, option' % sid, o) for o in s[2]]
                used[table_of[s[0]]].add(s[1])
                if s[1] not in all_of[table_of[s[0]]]:
                    say('id', 'SCENES %s: no %s called %s' % (sid, table_of[s[0]], s[1]))
            elif s[0] == 'do':
                prose.append(s[1])
            elif s[0] == 'if':
                terms(s[1], 'SCENES ' + sid)
            elif not re.match(r'(item|gear|note|stage) \w|a4_band1 or', s[1]):
                terms(s[1], 'SCENES ' + sid)
        if longest(seq, size) > PIECE:
            say('long scene', '%s has up to %d boxes' % (sid, longest(seq, size)))
        first = next((n for n, s in enumerate(seq) if s[0] in ('say', 'ask') or s[0] == 'if' and longest([s], size)), None)
        late = [s[1] for s in seq[first:] if s[0] == 'set'] if first is not None else []
        if late:
            say('flag', 'SCENES %s sets %s after its first box' % (sid, ', '.join(late)))
    for k, table in rows_of.items():
        for i, rows in table.items():
            for n, r in enumerate(rows):
                terms(r[0], '%s %s' % (k, i))
                if ' ' not in r[1]:
                    used['LINES'].add(r[1])
                    if r[1] not in all_of['LINES']:
                        say('id', '%s %s: no LINES called %s' % (k, i, r[1]))
                if not reachable([x[0] for x in rows], n):
                    say('order', '%s %s: "%s" never comes up behind the rows above it' % (k, i, r[1][:45]))
    prose = '\n'.join(prose + [n for m in mods for n in m.NOTES])
    words = set(re.findall(r'[\w*]+', prose))
    stems = {re.sub(r'_\d+$', '', w) for w in words if re.search(r'_\d+$', w)} | {
        w[:-2] for w in words if w.endswith(('_*', '_n'))} | {w[:-1] for w in words if w.endswith('_')}
    jobs = {i + '_wait' for i in all_of['SCENES']}                       # the reminder while a job runs
    for k in TALK + ('TOASTS', 'HUD'):
        for i, v in all_of[k].items():
            if i in used[k] or i in words or i in jobs or re.sub(r'_\d+$', '', i) in stems or any(
                    i.startswith(s + '_') for s in stems if words & {s + '_*', s + '_'}):
                continue
            if k in ('TOASTS', 'HUD') and v.split('{')[0].strip() in prose:
                continue
            say('unused', '%s %s' % (k, i))
    for i in all_of['NAMES']:
        if i not in all_of['LINES']:
            say('id', 'NAMES %s: no such LINES' % i)

    # ---- what the plan has in quotation marks
    hay = [' '.join(plain(r[2] if k == 'LINES' else r[1]) for r in rows) for k in TALK for rows in all_of[k].values()]
    hay += [plain(t) for _, t in single] + [' '.join(plain(r[2]) for r in swaps)]
    hay += [' '.join(plain(c[1]) for c in cards)]
    lost = 0
    for no in ('2', '3.5', '6', '6.1', '6.2', '6.3', '7', '7.1', '7.2', '7.3', '7.4', '8', '8.1', '9', '9.1', '9.2', '9.3', '9.4', '11'):
        for line in parts.get(no, []):
            for q in re.findall(r'"([^"]+)"', re.sub(r'`[^`]*`', '', line)):
                p = plain(q)
                if not p or any(p in h for h in hay):
                    continue
                lost += 1
                say('plan', '%s: "%s"' % (no, q))

    # ---- what comes out
    open_, verbose = 0, '-v' in sys.argv
    for kind, what in msg:
        why = next((w for key, w in EXPLAINED.items() if key in what), None)
        if why is None:
            open_ += 1
            print('%-10s %s' % (kind, what))
        elif verbose:
            print('explained  %s: %s\n           -> %s' % (kind, what, why))
    stale = [k for k in EXPLAINED if not any(k in w for _, w in msg)]
    if stale:
        print('EXPLAINED no longer needed: ' + '; '.join(stale))
    if verbose:
        seen = collections.defaultdict(set)
        for here, t in spoken + single:
            for s in re.split(r'(?<=[.!?]) ', t):
                if len(plain(s).split()) >= 4:
                    seen[plain(s)].add(here)
        for s, where in sorted(seen.items(), key=lambda x: -len(x[1])):
            if len(where) > 1:
                print('said twice "%s": %s' % (s, ', '.join(sorted(where))))
    total = {}
    for name, true, swap in (('typical save', TYPICAL, {}), ('missed Tess altogether', LATECOMER, LATE_SWAP)):
        sums = [sum(walked(all_of['SCENES'][swap.get(s, s)], size, true) for s in scenes.split()) for _, scenes in MAIN]
        total[name] = sum(sums)
        print('main path, %s: %d boxes (%s)' % (name, sum(sums), ' + '.join(map(str, sums))))
    print('%d scenes, %d boxes, %d bubbles, %d captions in all; %d messages, %d explained, %d open' % (
        len(all_of['SCENES']), sum(size.values()), sum(map(len, all_of['BUBBLES'].values())),
        sum(map(len, all_of['CAPTIONS'].values())), len(msg), len(msg) - open_, open_))
    return 1 if open_ or stale else 0


if __name__ == '__main__':
    sys.exit(main())
