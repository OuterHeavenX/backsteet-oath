# The words of Act IV

Written from `docs/ACT_FOUR.md`. `tools/content/act_four_data.py` puts them into the game's data; the scenes themselves are
code (`game/scripts/act4/`). Three files, one per evening: `text_west.py`, `text_uptown.py`, `text_fair.py`.

Every file defines (all are `collections.OrderedDict`):

- `LINES[id] = [[speaker, mood, text], ..]` - text boxes the player taps through. Speakers are ids of
  `game/data/characters.json` or of the plan's list (section 14); moods are neutral, happy, angry, sad, surprised.
- `BUBBLES[id] = [[speaker, text], ..]` - words over somebody's head while the game goes on.
- `CAPTIONS[id] = [[speaker, text, seconds], ..]` - words that turn by themselves (radio, loudspeaker, a song).
- `CHAT[npc] = [{'if': condition, 'say': id}, ..]` - what somebody says when spoken to; these rows go above the shipped ones.
- `LOOKS[prop] = [[condition, text or lines id], ..]` - things to look at; the first condition that holds wins ('' = always).
- `SCENES[id] = [step, ..]` - the stage directions, in order. A step is one of
  `('do', 'what people, camera, light or sound do')`, `('say', lines id)`, `('bubbles', id)`, `('captions', id)`,
  `('ask', lines id, [option, option])`, `('set', 'flag or item')`, `('if', condition, [steps], [other steps])`.
- `NOTES` - a list of short remarks for whoever builds the scenes or draws the portraits.
