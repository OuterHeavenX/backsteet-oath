# Act IV: how its scenes are made

One file per stretch of the evening (`west steps birdie velvet lobby records tell crew date stalls crane dawn`, then the side jobs), all `extends Act4Part`.
`act4.gd` finds a function by its **name** and calls it; its head lists the names. A new file has to be added to `PARTS`.

**Where things stand, in the order of their authority**
1. `tools/content/act4/text_west.py`, `text_uptown.py`, `text_fair.py`: `SCENES[id]` is the stage direction of a scene, step by
   step (`do`, `set`, `say`, `bubbles`, `captions`, `ask`, `if`..), with positions, seconds and the words' ids. `NOTES` at the
   end of each file and the comments between the tables belong to it.
2. `tools/content/act4/data/*.json`: rooms, waves, events, enemies, numbers, items, jobs. `python3 tools/content/act_four_data.py`
   writes them and the words into `game/data/*.json`. **Never edit Act IV things in `game/data` by hand**; change the source and
   run the script. `game/data/tuning.json`, `act4`, holds every number of a fight: read it with `num(group, key)`.
3. `docs/ACT_FOUR.md`: why it is so. Section 5.2 the special rules, 6 the bosses, 7.4 the date, 8 the scenes, 9 the ending,
   10 the side jobs, 11 saves and retry, 12 what the campaign bot can do.

Where they disagree the higher one counts. A line of dialogue is never changed or dropped; a direction may be simplified when the
engine cannot do it, as long as the story stays the same. Say so in your report.

## Rules every scene keeps
- **Ask first, then set.** Read all conditions of the scene once, before its first flag. Set the flags and give the things *before*
  the first text box: a box can be skipped, the browser can be closed. The exceptions are named in the directions (`a4_cake_done`,
  `a4_dance_done`: set when the playing ends).
- **Everything that waits can come back to another room.** `if not await say(room, id): return`. After every `await` of anything
  else ask `valid(room)`. Never keep a room, an NPC or a tween beyond that.
- **An event fires until its own flag is set** (once per room load). A scene that is broken off by defeat or by closing the game
  therefore starts again; it looks at the flags to see how far it had come and goes on there. Nobody is ever stuck: a lost or
  skipped game sets the same flag as a won one, and after a while everything resolves by itself. The campaign bot only walks,
  fights and takes the first answer.
- **Hands off, hands on.** `open(room, x, zoom)` begins a scene (no control, no other event, no wave), `close(room)` ends it. In
  between nothing but the scene moves. At the end everybody stands where they belong even when all boxes were skipped, the camera is
  free, the doors are open, no pose is left (`room.act_end()`), no HUD timer, no dimmed light, the music is the room's.
- **`manual` waves:** the scene calls `lock(room, "up_lift floor")`, `await fight(room, "f4")`, `unlock(room)`. Never put `lock`
  into their data.
- **Defeat:** override `defeat(room, retrying)` to undo what a broken scene left behind in flags (retrying = false: the way back
  to the hub), and give `retry_<room>()` when he should not get up at the entrance ("" when it is not your part's evening: all parts are asked).
- **New Game+, Relaxed, strong saves:** numbers come from `num()` (a pair is [normal, relaxed], a triple is per `GameState.band()`),
  warnings from `LaneHazard.warning()`. Every fight can be won with PUNCH alone and with KICK alone.
- **Tenderness, not more.** Everybody stays fully dressed; a hug, held hands, a dance, a kiss are what there is.

## What a part can call (`part.gd`)
| | |
|-|-|
|`await say(room, id)`|a conversation from `lines` (text boxes)|
|`await bubbles(room, id, {speaker: figure})`|words over heads, one after the other, while the game goes on; without `await` they run beside the scene|
|`bubble(room, who, text)`, `voice(room, point, text)`|one bubble; a voice from a window or a door|
|`await captions(room, id)`|lines at the bottom that turn by themselves (radio, song, loudspeaker)|
|`await ask(room, id, ["..", ".."])`|the last box as a question: 0, 1, ..|
|`toast(id, color, n)`, `hint(id, secs)`, `card(title, sub)`, `Act4Part.short(id, n)`|the tables TOASTS and HUD; HUD ids are `"hud notices"`|
|`lock(room, id)`, `unlock(room)`|ids of LOCKS: `"up_lift floor"`|
|`person(room, id, pos, opts)`, `gone(room, id)`, `figure(room, id)`|somebody is there (found or made), is gone, is looked up ("nico" too). opts: `sprite, facing, mode, talk, label`|
|`await walk(room, who, to, speed)`|a figure walks there during a scene; `walk` without `await` lets several walk|
|`face(a, 1)`, `face_each_other(a, b)`, `pose(a, name)`|see also Acting|
|`open`, `close`, `await dark(true)`, `await dark(false)`|control and camera; black screen|
|`await fight(room, wid)`|a `manual` wave, until all are down|
|`bat(room)`, `bat(room, false)`|Tess fights along with her bat (Double Play), or stops|
|`var r = await go("bw_midway", "east")`, then `await dark(false)`|the scene goes on in another room|
|`music("walk_me_west")`, `music()`|a piece for the scene; back to the room's own|
|`stamps("LIT")`|the card with the four stamps, one coming down now; which are red already follows from the flags|
|`flag(f, on)`, `has(f)`, `stage(s)`, `save()`|`stage` also saves. `GameState.check("a4_told & !a4_frame_seen")` reads any condition|
|`"a4_tell a4_told"` in `stages.json`, objectives and details|a second text for the same stage, from the moment the flag is set (`Story.objective_text`)|
|`await until(room, func(): return .., secs)`|a condition, with an end in sight|
|`Things.Skipper` (`date_things.gd`)|SKIP in the corner for stretches in which nobody speaks and that last longer than eight seconds: add one, set `room` and `quiet`, listen to `pressed`, free it at the end. `quiet`: the first press shows the button, the second one skips. Models: `date.gd` (the gondola), `dawn.gd` (the walk west)|
|`num("birdie", "warn")`|a number of this act|

**The room** (`core/room.gd`): `spawn_enemy(id, pos, opts)`, `start_wave(id)`, `await wave_over(id)`, `close_wave(id) -> left out`,
`set_arena(x0, x1)`, `clear_arena()`, `focus_camera(x, zoom)`, `release_camera()`, `clear_lane_hazards()`, `spawn_cash/heal/key/
weapon_pickup`, `spawn_fx(id, pos, z)`, `float_text`, `big_word("OURS!", pos, secs)`, `props`, `actors`, `npcs`, `player`,
`waves_done`. Wave keys are explained in `docs/ACT_FOUR.md`, 5.1 (`manual lock gap drop x y facing sprite from_east queue min_hp`).
Errands: an enemy with `"errand": {"kind": "nail", "ticks": 240, "spots": [[460, 236]]}` walks there and works; the part's
`errand_nail(room, enemy, event, index)` hears `"done"` or `"broken"`; being hit ends it (`enemy.gd`, `_errand`).
**Warned hazards** (`core/lane_hazard.gd`, its head explains all options): `LaneHazard.strip(room, Rect2(..), {"warn": [70, 95],
"act": "push", ..})`, `LaneHazard.ring(room, pos, Vector2(36, 15), {..})`. Tide, jets, golf, cloches, envelopes, the ball: all this.
The look `"water"` warns with wet ground, drops and gargling holes instead of a coloured band.
**Things:** `prop.on_hit = func(who): ..` makes a thing answer a blow without breaking (the breakers); `Callable()` ends it.
**The player:** `room.player.set_calm({"speed": 60, "pose": "stroll", "act": Callable, "keys": true, "drop": false})` for quiet walks
(no blows, own ACTION), `set_calm({})` ends it. `player.held` is the thing in his hands, `room.batter = tess` makes Double Plays.
**HUD:** `world.hud.set_timer(text, sub)` ("" = off), `set_bulbs(lit, total, out)` (`out`: a gap in the row), `show_stamps(["LICENSED", ..], fresh, secs)`,
`caption`, `show_card`. **Light:** `room.vis.set_darkness(..)`, `add_follow_light`, `refresh_state()` after a flag that changes
the picture, `show_state("after")` for a painted state whose flag comes later (the older districts follow their flags by themselves, a
second later: `room_visuals.gd _follow`), `rise(names, dy, secs)`; `room.life.set_spin(name, degrees per s, secs)` for wheels and the carousel. A picture for a
whole new light (`open`, `dark`, `sunrise`, `late` ..) is chosen by the room when it loads, and `refresh_state()` fades over to it when it falls due
while he is there; `room.vis.warm_mood(name)` prepares it.
**Sound:** `Audio.sfx(id)`, `Audio.play_music(id, fade)`, `Audio.has_sfx(id)`; ids that are still missing are silent.

## Acting
`tools/art2/chars/README.md` explains it. In a scene: `room.act("tess", "laugh")`, `room.act("nico", "lean_on", "tess")`,
`await room.pair_meet("nico", "tess", "hug")`, `room.pair_start("nico", "tess", "dance")`, `room.pair_end()`,
`await room.walk_together("nico", "tess", Vector2(480, 290))`, `room.act_end()`. In the words: a fourth part of a line,
`{"act": {"tess": "laugh"}}`. A pose the sheet does not have is ignored. Tess in her evening clothes has the sheet `tess_fair`.

## Bosses
`boss_<script>.gd` `extends Act4Boss` (`boss_brain.gd`). The body (`core/boss.gd`) walks, guards, takes blows; the brain decides
what is special. `beaten_<boss>(room)` in the part plays what comes after; with `own_end = true` nothing at all happens before it.
`intro_<boss>(room, bosses)`, if the part has it, plays what comes before, a second try too; the fight begins when it returns.
A boss needs no scene of its own to be fought again: everything it changed is undone by the room's reload.

## Pictures
All pictures of the act are painted. For something new `python3 tools/content/act4/standins.py` makes grey boxes and tinted copies until its
art is there (never committed; `--list` names those that are left, and `tools/package.py` refuses to pack while there are any). Single things
that a scene moves are pictures too (`SpriteLib.draw_thing`, `tools/scenery/README.md`, "Single things of a scene").

## Trying it out
`game/tests/act4_base.gd` is the base of the suites: `start(room, spawn, stage, flags, opts)`, `play(func)`, `quiet_moment()`,
`walk(x)`, `clear_wave(id)`, `kill_all()`, `talk(id)`, `use(id)`, `lose()`, `close_and_load()`, `check(ok, name)`. Copy
`act4_saves_tests.tscn` for a new suite. One part or several of a suite: `ONLY=hammer,nails_alone,fence godot --headless --fixed-fps 60 res://tests/act4_west_tests.tscn` (names: `const PARTS`
in the script). Parts may run side by side, each with a HOME of its own.
Test what a player can do wrong: skip everything, leave, lose and retry, close the game in the middle, arrive from the other side,
come with a save that never met Tess. Pictures: `tools/shots.sh <folder>` with SHOT_ROOM, SHOT_SPAWN, SHOT_STAGE, SHOT_FLAGS,
SHOT_STEPS (`game/tests/shots.gd` lists the steps).
