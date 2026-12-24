# Tests of the game

Run them from `game/`; each prints its result and ends with the number of failures as exit code. A room or picture that was just
added needs `godot --headless --import` first. None of this goes into a release (`tests/*` is left out of the exports).

```bash
godot --headless res://tests/unit_tests.tscn                          # quick: data, pictures, numbers, saves
godot --headless --fixed-fps 60 res://tests/<name>_tests.tscn         # everything else, played in the real world scene
ONLY=fence,queue godot --headless --fixed-fps 60 res://tests/act4_west_tests.tscn    # some parts of a suite (const PARTS in its script)
```

| Suite | What it plays |
|---|---|
| `unit` | Data and its cross references, the pictures of every room and figure, stats, prices, saves |
| `opening`, `campaign`, `feature` | The first evening to Duke; what New Game+ and the big fights change; every technique, weapon family and boss |
| `quest`, `expansion`, `chains` | The first side jobs; the Underline, the ladder, New Game+; the four chains of 1.7 |
| `tess` | Tess's story in Acts I to III |
| `consequence` | Finished jobs and beaten gangs leave marks, also after saving and loading |
| `progression` | What a preview promises is what the purchase does |
| `oldsave`, `act4_saves` | Saves of 1.3 and 1.7.2 load, and find their way into Act IV |
| `acting` | People stand, talk, hug and kneel as they should, and nobody is left in a pose by a skipped scene |
| `act_four` | What the engine learned for Act IV: arenas, marks on the ground, queues, files that come later in a browser |
| `act4_west` `steps` `birdie` `velvet` `lobby` `records` `tell` `crew` `date` `stalls` `crane` `dawn` | The act in the order in which it is played, one suite for each file of `scripts/act4` |
| `act4_jobs_pier` `jobs_town` `jobs_mix` `hooks` | Its side jobs, and what the act changed in older rooms |
| `after_unit` `after_saves` `after_ui` `after_packs` | A Hundred Lamps, the ground: what it leans on in the engine; saves of finished games, broken and closed ones; its screens on every shape of screen; the web version while the file of its seven places is still on its way |
| `after_lamps` `after_prizes` `after_story` | What lights each lamp, strings, map and milestones; the hat tree and what its things do; which scene is due where |
| `after_board` `after_calls` `after_corner` `after_lanes` `after_hats` `after_odd` | Night Calls: the board, the frame of a call, nine kinds, eight men in hats, twelve odd ones |
| `after_bigtop` `after_evening` `after_house` `after_guests` `after_guests2` `after_company` | The Big Top: the frame, the evening and its posters, the house that has to be entertained, the guests |
| `after_line` `after_service` `after_stops` `after_stops2` `after_records` `after_guards` `after_arthur` | Line 4 to the sea: the frame, a service from the landing to the sheet, the stops, the records and the landing, the guardians |
| `after_evenings` `after_callers` `after_opening` | The story around them: off the air; the man who only taps, and the stationmaster; letters, Opening Day, the wedding |
| `after_tale` `after_orders` | The story from the first call to the photograph on the wall, in one piece; and in the orders nobody thought of: one kind of evening and nothing else, the second telling, closed in the middle, old saves, a dog and a pipe. `LOG=1` tells the tale |
| `after_ways` | Every lamp, prize, record, wish and scene of the evenings and the one way it is earned (the table `WAYS`); the ways no other suite plays |
| `after_answers` | Everything that looks as if it could be used: found by itself in every room, call, stop, evening and scene, and pressed with ACTION, PUNCH and KICK |
| `after_fingers` | What `after_answers` leaves out: the streets when every call has been answered, and one thing of every family with a real finger on the glass and large letters |
| `after_round` | Nobody is safe behind a crate: in every room Nico stands beside everything solid, close to it and right against it, and a man from the other side has to get round it and hit him; the same from above and below; who comes into the picture, wants back into it or goes home gets round what stands at its edge; a charge keeps its run-up; forty ways in every room from anywhere to anywhere arrive; he comes to the open side of Nico instead of poking past a corner; and a fight of the story in which nobody comes starts afresh (`WHO=<gang>_<archetype>`, `ROOMS=a,b`, `MANY=5000`) |
| `after_play` | Somebody who plays on and on: many calls or evenings in one game, with two feet and one button |

`act4_base.gd` holds what the suites of Act IV share, `after_base.gd` what those of A Hundred Lamps share. A whole one can take longer
than five minutes: run its parts side by side (`ONLY=`).

- A part of an `after_*` suite takes photographs at every `await snap("name")` when `SNAP=<folder>` is set and the game has a window; `TOUCH=1` = with the pad and the five buttons, `LARGE=1` = with large letters
  (`xvfb-run`, without `--headless`); in an ordinary run these lines do nothing.
- `PHOTOS=<folder>` before a suite of `act4_*` or `after_*` with a window: it photographs by itself every kind of menu, scenes, boxes, jobs and
  free play (`photographer.gd`), for looking at afterwards.
- `black_watch.gd` stands beside every one of these suites. A menu that nobody can see because something dark lies over it, a game that is
  paused without a menu, or a window that stays black for eight seconds is a failure, whatever the test itself was looking at. So are five
  seconds of free play in which Nico, what he holds, his health or the buttons on the screen cannot be seen, in which he cannot move, or
  in which time runs slowly.
- `HOT=1` before an `after_*` suite empties the shelves at the start of every job and names what is loaded while somebody plays, and every
  tick that took longer than 15 ms (`hot.gd`; run it with `--verbose`).
- `after_play` takes `COUNT` `LEVEL` `LAMPS` `HEAT` `BUTTON=punch|kick|both` `SEED` `GOD=0` (he can be knocked out) and `ROWS=nc_a,nc_b`
  (only these calls): with them it is the measuring tool for how hard the calls are.
  `GOOD=1` plays with care: points spent, techniques learned, he guards, steps off marked ground, sets things down before he fights, minds
  the van and the walls. In `after_stops2`, `ONLY=measure MEASURE=express:kick:5:18:4:2` plays a stop of the line with a button at a heat,
  a level and in a section, twice.
- `ONLY=whole` of `after_play` is a player who goes after the hundred lamps from a finished game of 1.8.0 on: he takes whatever way
  the lamp map offers, plays the calls, evenings and services it leads to, and goes where a scene is waiting. One line for every
  lamp he tried, and the sums (minutes, level, tickets, times on the floor) at the end. `UNTIL=100` plays on to the last lamp (hours: give it `MINUTES=`),
  `PLACE=line_4` only the lamps of one place, `SAVE=finished` a game with fourteen lamps, `FLAGS=a,b` flags set at the start.
  What he does besides fighting is in `after_person.gd`, and it is all buttons: doors, streets and the bus, the pause menu and the lamp map with
  the arrow keys, letters, line three, what the line at the top of the screen says, the tricks for the stars, and the brass key (or one more turn
  from the hat tree) for a lamp he has failed at three times. With `UNTIL=100` he goes on until the roof and the wedding are behind him, and plays
  one evening more. `SAVE` also takes the absolute path of a save; `KEEP=<folder>` writes one after every new lamp (`save_<number>.json`), so
  that a long run can be taken up again where it stood; `TRIES` is how often he goes for one lamp before he gives it up (3).
- `ONLY=monkey` of `after_play` presses anything at any time, on keys and on glass, in calls, evenings, services and menus: he may never be left
  where no button does anything. `MINUTES=4` of the game, `SEED=`, `KIND=call,tent,line,walk` only these, `HANDS=pad` or `touch`.

- `QUIT=<seed> HOW=<way>` before any part of an `act4_*` or `after_*` suite: somebody leaves in the middle of it (`quitter.gd`), and only the code of
  the game is left to deal with that. `title` = Quit to Title, a while there, Continue; `give_up` = the button that ends an evening's job; `down` = he is
  knocked out; `new` and `load` = to the title and into another game, whose inside must look like that of a game just opened
  (`BASE=<file>`, written by `HOW=new BASE=<file> .. res://tests/fresh_start.tscn`). Outside of the editor a call on a freed object ends
  the whole game, so a scene that waits for its next second when the street is gone is no small matter.

- `autoplay.tscn` is the bot that plays the whole campaign through the same actions as a keyboard. Its variables stand at the top of
  `autoplay.gd` (difficulty, shopping, New Game+, a save to begin with, a stage to stop at).
- `shots.tscn` photographs any moment (`tools/shots.sh`), `tools/film.sh` takes a film strip of the bot, `perf.tscn` measures frame
  times, `title_shot.tscn` and `summary_shot.tscn` show the title, the credits and the run summary.
- `fixtures/` holds real saves of released versions. Add some whenever a release changes the story, never edit the old ones.
