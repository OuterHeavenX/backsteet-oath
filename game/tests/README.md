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

`act4_base.gd` holds what the suites of Act IV share. A whole one can take longer than five minutes: run its parts side by side.

- `autoplay.tscn` is the bot that plays the whole campaign through the same actions as a keyboard. Its variables stand at the top of
  `autoplay.gd` (difficulty, shopping, New Game+, a save to begin with, a stage to stop at).
- `shots.tscn` photographs any moment (`tools/shots.sh`), `tools/film.sh` takes a film strip of the bot, `perf.tscn` measures frame
  times, `title_shot.tscn` and `summary_shot.tscn` show the title, the credits and the run summary.
- `fixtures/` holds real saves of released versions. Add some whenever a release changes the story, never edit the old ones.
