# A Hundred Lamps: how its evenings are made

What the town does when its story is over: **Night Calls** (`calls.gd`), **the Big Top** (`bigtop.gd`), **Line 4 to the Sea** (`line.gd`), the
story between them (`story.gd callers.gd opening.gd`) and the hundred lamps that hold them together (`lamps.gd`). In files and
folders the whole is called *after*; players only ever read A HUNDRED LAMPS.

**Where things stand, in the order of their authority**
1. `docs/AFTER_HOURS.md`: the plan as it was built; names, decisions, how the pieces meet.
2. `game/data/after/*.json`: `calls bigtop line inspectors lamps story`. They are the source, there is no script behind them. Everything
   in them that is not `own` is laid over the tables of the game when it starts (`Content.lay_over`: `"name+"` = behind a list, `"name<"` =
   in front of it, `"name~"` = changes to single rows). `own` belongs to the part of the same name.
3. `docs/after_hours/1_calls.md` to `6_art.md`: how each thing is meant, move by move; `7_names.md`: every picture, its size and its frames.
   They were written before the first line of code; where they disagree with 1 or 2, they are older.

## The core
- `after.gd` (autoload `After`) runs one *job* at a time: `After.start(part)`, `await After.finish(part, result, stay)` (pays, looks for lamps, saves,
  shows the sheet, returns the word on the button), `After.over(part)`. While a job runs there are no patrols, no autosave
  (unless `saves_here()`), and every street belongs to it.
- A **part** is a file named in `After.PARTS` and `extends AfterPart` (`part.gd`). Functions are found by their **names**:
  `talk_<npc>` `use_<prop>` `enter` `leave` `intro_<boss>` `beaten_<boss>` `errand_<kind>` `clear_<wave>` `<event>`; the list is at the head of
  `core/parts_host.gd`. The parts are made one by one while the title stands and behind the curtain between two rooms; a new game does not wait
  for them (`needed()`: all of them from the stage `neon` on). No two parts may have the same one, except `talk_ enter leave defeat`, which everybody is asked for
  (`after_unit_tests`, part `names`, watches it).
- **What is remembered** lies in `GameState.after.<book>`: `calls bigtop line line_ever story purse flags lamps`; a part reads its own with `book()`. Flags with
  the heads `nc_ bt_ sx_ ah_ lamp_ prize_` live there too and outlast New Game+; a damaged book is put right when it is loaded.
- `piece.gd` is what a call and a stop have in common. After **every** `await` ask `alive()`: `if not await wait(30): return`. People come with
  `put()` and `send()`, `standing()` and `down()` count them; whoever runs away or hides goes home after a while, so that no fight can hang.
- `thing.gd`: `AfterThing.put(room, "van", at, {size solid hit use ..})` is anything that stands in a room and can be struck, used, pushed or walked
  round. Until its picture exists it is a box with its name on it.
- `pay.gd`: a minute is worth the same everywhere. `night.gd` `strings.gd` `city_lights.gd`: the light. `prizes.gd`: tickets and what they buy.

## Adding something
|A new ..|Files|Data|
|-|-|-|
|call|none, when its kind exists|a row in `calls.json` `own.calls`, its words in `lines`; `call_board.gd` deals it from then on|
|kind of call|`call_<kind>.gd`, `extends CallKind` (or `CallWork`, `LaneKind`)|`own.kinds.<kind>`, numbers `own.num.<kind>`|
|gentleman in a hat|`hat_<xx>.gd`, `extends HatMan`|`own.hats`, the hat in `tools/art2/chars/wear_*.py`|
|odd call|`odd_<id>.gd`, `extends OddBase`|`own.odd`|
|guest of the tent|`bt_<name>.gd`, `extends BtGuest`|`bigtop.json` `own.guests`, `own.evenings`|
|stop of the line|`stop_<id>.gd`, `extends LineStop`: `setup() play() clear()`; what `play()` returns is written at the head of `line_stop.gd`|`line.json` `own.stops`, the sign in `icons2/dr_<sign>.png`|
|record|`line_records.gd`|`own.records`|
|lamp|whoever sets its condition|`lamps.json` `own.lamps`: `if` = the condition, `hint`, `later`, `go`|

A script that shows a new picture or plays a new sound: `python3 tools/content/after_ahead.py` writes it into `ahead.json`, and it is loaded
while the screen is black instead of in the middle of a fight (`scripts/core/ahead.gd`).
`python3 tools/content/after_promises.py` compares the data with the scripts: a look spot without a text, a text nobody plays, a flag nobody
sets. It has to come out empty.

## Rules
- **PUNCH alone wins, KICK alone wins, ACTION is only quicker.** Whoever does nothing at all sees every job end by itself. Nobody loses a thing he
  already has: a lost evening pays something, a knockout ends in the landing, at the desk or on his feet, never in the old menu.
- **The street is clean afterwards.** `Room.at_rest()` takes away arenas, closed doors, rules, offers, things and the dark; the test helper `tidy()`
  asks whether something was left.
- **Ask first, then set, then speak**, as in `scripts/act4/README.md`: a box can be skipped, a browser can be closed. A scene sets its flag before its first word.
- **One gesture, any button:** `await gesture(room, "ZIPPER", at, times)`: the word stands on ACTION, and PUNCH or KICK do it too.
- **Numbers** come from `num(group, key)`, a pair is [normal, relaxed]; how strong people are from `Pay.foes()`; warnings on the ground
  are `LaneHazard`s and take their time from `warn`, which Relaxed and `room.warn_mult` lengthen.
- **In a browser** at most six kinds of fighters stand in one room (each sheet is a large picture), eight on Opening Day; no sound is started for the first time
  in the middle of a fight; before a room of `later4.pck` stands `change_room(id, spawn, true)`, which waits for the file or gives him back to his street.

## Trying it out
`tests/README.md` names the suites. `ONLY=whole` of `after_play_tests` plays on its own from a finished game, lamp by lamp, and says what each cost;
`await ring(id, heat)`, `await curtain_up(evening, bout)`, `await stop_at(id, {..})` and `await platform_at(where, kind)` in `tests/after_base.gd` begin with any single piece.
