# BACKSTREET OATH

An original 2D belt-scrolling action RPG set in Bellwether, a fictional late-1980s industrial river town.
Walk the streets with depth, punch, kick and jump, grab whatever's lying around, buy food and fighting
manuals, level up, and take your neighborhood back from the man in the gray coat.

**Version:** 1.9.0-rc1 ("A Hundred Lamps": what can be played again and again once a story is over: night calls in eight districts, a
second fight ladder in a circus tent, the deep tunnels of Line 4, seven new places, and a story that goes on between them. On top of 1.8's
Act IV and its new look for every street and room, 1.7's four long side-quest chains, 1.6's love story, 1.5's level 30, new techniques and
courier board, and 1.4's polish, touch controls and modern menus.
Tested by automated play; no human playtest yet). Play it in the browser: https://outerheavenx.github.io/backsteet-oath/
**Engine:** Godot **4.7.2-stable** (official build), GDScript, Compatibility renderer (WebGL 2 / OpenGL 3.3)
**Platforms:** Web (HTML5, itch.io), Linux x86_64 (Steam Deck native), Windows x86_64 (built, not run-tested)

> Original game. All characters, story, art, music and sound were made for this project (generated procedurally by
> the scripts in `tools/`). The only third-party assets are typefaces: Bungee and Barlow in the game (SIL OFL), and 21 more that
> are painted into signs and posters (SIL OFL and Apache 2.0), see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
> Not affiliated with any other franchise.

## What's in the box
- Every street and every room is a small 3D set, lit and photographed by the project's own scripts and finished with ink and paint:
  shop windows with rooms behind them, wet streets that mirror the neon, trains, laundry, gulls, cats, people at their windows.
  58 places, several with a second picture for another hour or another chapter. See [tools/scenery/README.md](tools/scenery/README.md).
- Inked, cel-shaded characters: a fully animated cast of more than a hundred, with poses for talking, sitting, dancing and leaning on a railing.
- Eight connected districts plus the Underline subway and, far below it, Line 4 to the Sea: 45 streets, stations, arenas and scene sets and 13
  interiors, story-gated shortcuts and a River Line bus.
- Belt-scroller combat: ground plane + jump height, lane-aware hitboxes, combos, finishers, guard + perfect
  guard, running attacks, jump attacks, carry/throw dizzy enemies, 26 weapons in 6 behavior families, nine gangs (one queues
  politely, one announces its tricks, one strikes on the minute).
- RPG layer: levels 1–30, five stats with a stat point per level (balanced auto-spend by default), 40 food and
  medicine items with capped permanent boosts, 16 purchasable techniques (six unlock at levels 16–26), weapon
  mastery to rank 7, five workbench tiers, 22 pieces of gear.
- A campaign in four acts with ten bosses (Duke, the Pike sisters, Otto, Jett, Ruth Kowal, Captain Holt, Victor Rook with two phases,
  Birdie Strand on her carousel, the lawyer Everett Quill, and Georgina Crane's wrecking ball), a story duel and a mini-boss; a love story
  that runs through the main mission, with an evening at the fair to play; 37 side jobs, 24 of them in six chains of four, and
  repeatable courier rush jobs; Benny's nine-bout ladder; New Game+; finished dialogue, ending and credits.
- **A Hundred Lamps**, for the evenings after the story: *Night Calls* (gangs flare up again and people ring Tess's radio show: 54 calls of nine
  kinds, eight gentlemen in hats, twelve odd ones), *the Big Top* (eight evenings of three bouts in a circus tent whose house wants a show, then an
  open ring of up to 35 rounds) and *Line 4 to the Sea* (twenty kinds of stops in the dark, four stations and those who guard them, twenty
  records that change the rules). Every lamp lights a bulb over the streets; tickets buy hats for Nico, Tess and the dog; at level 30 the bar goes on filling.
  The calls begin in Act III, the rest after the ending in the Lucky Spoon, where Eli has the list; a save finished in 1.8.0 goes on right
  there, an older one has Act IV to play first.
- 3 save slots with backup and corruption recovery, JSON export/import, keyboard/controller rebinding,
  touch controls, accessibility options (text size and speed, shake/flash, Relaxed difficulty).

## Play
- **Web:** open `index.html` from the web zip on any static web server (itch.io: upload the zip as an HTML game). Keep all its
  files together: `later1.pck` to `later4.pck` hold the later districts and are fetched while you play.
- **Phones and tablets (browser):** landscape, touch controls appear automatically. Tablets get a control deck under the street.
- **Linux / Steam Deck:** unzip, run `./start.sh` (or `BackstreetOath.x86_64`). See [STEAM_DECK.md](STEAM_DECK.md).
- **Windows:** unzip, run `BackstreetOath.exe`.
- Controls: [CONTROLS.md](CONTROLS.md).

## Save locations
| Platform | Location |
|---|---|
| Linux | `~/.local/share/godot/app_userdata/Backstreet Oath/` |
| Windows | `%APPDATA%\Godot\app_userdata\Backstreet Oath\` |
| Web | Browser storage (IndexedDB) for the page's origin. Cleared by private mode or "clear site data". Use **Manage Saves → Export** to keep a backup file. |

Files: `save_1..3.json` (+ `.bak` previous save), `settings.cfg`. Desktop import: put a file at `user://import/save.json` and choose Import.

## Build from source
Requires Godot 4.7.2-stable and its export templates (`~/.local/share/godot/export_templates/4.7.2.stable/`).
```bash
cd game
godot --headless --import
python3 ../tools/export_web.py ../build/web                  # the web version in five files, see below
mkdir -p ../build/linux ../build/windows                     # Godot does not make these folders itself
godot --headless --export-release "Linux" ../build/linux/BackstreetOath.x86_64
godot --headless --export-release "Windows" ../build/windows/BackstreetOath.exe
python3 ../tools/package.py 1.9.0-rc1 --reimport-textures   # versioned zips in release/ (see docs/polish/BUILD_AND_LAUNCH.md)
```
### The web version
`tools/export_web.py <outdir>` writes `index.html`, `index.pck` and four more files. A browser has to download `index.pck` before the title
screen can show; the game fetches the others by itself, one after the other, while it is played (`game/scripts/autoload/packs.gd`):

| File | What is in it | When it is fetched |
|---|---|---|
| `index.pck` | the game, Old Quarter and Canal Market, everybody who can be met there | before the title screen |
| `later1.pck` | the rooms and the music of the Ironworks and Neon Mile | after the title screen |
| `later2.pck` | Floodgate, the warehouse, the Underline | after that |
| `later3.pck` | Act IV: boardwalk, uptown, its people, its songs, the photographs of the ending; hats, strings of lights, the lamp map and the letters of the evenings after it | once a story on this device has reached Neon Mile |
| `later4.pck` | what lies below and beside the pier: the seven places of Line 4 and the Big Top, their people and their music | once a story on this device has reached the tower of Act IV |

Whoever gets to a door before the file behind it has arrived sees a bar with the progress, and when nothing has come in for eight seconds the button
**Stay here for now**: he goes on playing in the old street, and the door works as soon as the file is there. (In the middle of a scene there is no old
street to stay in; there the button leads **Back to the title**, and the story goes on from the last save.) A lost connection is tried again every few
seconds; nothing is lost. All five files belong together: publish them in one go, next to each other. No file may be larger than 100 MB (GitHub
refuses it); the export says so. `python3 tools/export_web.py --list <file.json>` writes down what goes into which file: the campaign bot
(`AUTOPLAY_LATER=<file.json>`) then reports every picture or sound that would have been needed too early. Desktop builds are one file, as before.

Rebuild the scenery (Blender as a Python module, free; `setup.sh` fetches it once, about 1.1 GB):
```bash
bash tools/scenery/setup.sh                                  # names the Python to use as PY below
(cd tools/scenery && $PY make.py room oq_kettle)             # a quick look at a room; --final writes it into the game
PY=$PY bash tools/scenery/render_all.sh oq_kettle cm_gate    # several rooms in full quality, 5 to 10 minutes each
```
Regenerate characters, interface and sound (Python 3 + Pillow + numpy; `pip install imagequant` for the final optimisation step):
```bash
python3 tools/art2/chars/gen_chars2.py --all                 # characters + portraits (~35 min)
python3 tools/art2/chars/ball.py                             # the wrecking ball of the last fight
python3 tools/art2/ui/gen_fx.py && python3 tools/art2/ui/gen_items.py && python3 tools/art2/ui/gen_ui.py \
  && python3 tools/art2/ui/gen_ui_extra.py && python3 tools/art2/ui/gen_icons.py
python3 tools/art2/chars/hats.py                             # the hats that come off
python3 tools/art2/ui/gen_lamps.py && python3 tools/art2/ui/gen_strings.py && python3 tools/art2/ui/gen_map_night.py \
  && python3 tools/art2/ui/gen_papers.py                     # A Hundred Lamps: lamps, strings, the map by night, letters
python3 tools/art2/optimize_textures.py                      # lossless palette quantisation for the web download
python3 tools/audio/gen_audio.py                             # music + sound effects
```
What the engine reads: `docs/visual/ASSET_CONTRACT_V2.md`, and for the new rooms `docs/assets/ENVIRONMENTS_V3.md`. The generators of
earlier looks (`tools/art2/env/`, `tools/art/`) are kept for reference; do not run `tools/art2/env/` on a room that has a new picture, it deletes files of it. The output of the oldest one
is still the fallback for a missing picture (excluded from exports).

## Tests
```bash
cd game
godot --headless res://tests/unit_tests.tscn                        # 15,256 checks: data, pictures, stats, saves, combat
godot --headless --fixed-fps 60 res://tests/feature_tests.tscn      # techniques, weapons, boss AI
godot --headless --fixed-fps 60 res://tests/quest_tests.tscn        # the original six side jobs end-to-end
godot --headless --fixed-fps 60 res://tests/expansion_tests.tscn    # the Underline, 4 side jobs, the ladder, NG+
godot --headless --fixed-fps 60 res://tests/tess_tests.tscn         # Tess's story in Acts I to III
godot --headless --fixed-fps 60 res://tests/chains_tests.tscn       # the four chains of 1.7
godot --headless --fixed-fps 60 res://tests/act4_saves_tests.tscn   # saves of 1.7.2 find their way into Act IV
godot --headless --fixed-fps 60 res://tests/act4_west_tests.tscn    # Act IV, one suite for each part: act4_*_tests.tscn
godot --headless --fixed-fps 60 res://tests/after_board_tests.tscn  # A Hundred Lamps, one suite for each piece: after_*_tests.tscn
ONLY=fence godot --headless --fixed-fps 60 res://tests/act4_west_tests.tscn         # only one part of it (names: const PARTS in the script)
godot --headless --fixed-fps 60 res://tests/autoplay.tscn           # bot plays the whole campaign via input actions
ONLY=whole godot --headless --fixed-fps 60 res://tests/after_play_tests.tscn        # another one plays the evenings of a finished game, lamp by lamp
```
All suites and what they play: `game/tests/README.md`; the browser tests and the export each one needs: `tools/webtest/README.md`.

Browser tests (Playwright + Chromium): `node tools/webtest/game_test.js <url> <outdir>`, `tools/webtest/touch_test.js` and
`tools/webtest/audio_test.js` (measures real Web Audio output); `tools/webtest/sound_test.js <url>` checks position, loop, pause and memory
of songs in the page (`game/scripts/core/web_sound.gd` mends how the engine plays them there); `tools/webtest/rooms_test.js <url> <outdir> room,room` walks through rooms of a debug
export and prints what each one costs, with `BLOCK_PACK=<seconds>` it cuts the later files off for that long (`cm_gate~` as a room name: he takes the offer to
stay where he is); `tools/webtest/scene_test.js <url> <outdir> <runs.json>` photographs any scene in the browser (its own export:
`export_web.py <dir> --debug --one-file --tests`). Visual checks: `tools/capture_set.sh <dir>` (fixed
before/after shots), `tools/capture_footage.sh <out.mp4> kettle|duke|diner`, `game/tests/perf.tscn` (frame times),
`game/tests/title_shot.tscn`. Native build input: `tools/nativetest/xkeys.py`.

## Project layout
```
game/                 Godot project (project.godot, scenes/, scripts/, data/, assets/, tests/)
  data/*.json         rooms, encounters, dialogue, story, quests, items, weapons, skills, enemies, shops; data/after/ for A Hundred Lamps
  scripts/autoload/   Content, Settings, GameState, SaveService, Audio, InputPrompts, Packs, SceneFlow, Quests, Story, Courier, Chains
  scripts/core/       Actor, Player, Enemy, Boss, NPC, Room, Projectile, Pickup, Prop, FX
  scripts/act4/       the autoload Act4: scenes, bosses and side jobs of Act IV (its README is the guide for new scenes)
  scripts/after/      the autoload After: A Hundred Lamps (its README says how a call, a guest, a stop, a lamp is added)
  scripts/ui/         HUD, dialogue, menus, touch controls
tools/                scenery (3D sets), characters, sound, packaging, browser tests
docs/                 art direction, asset contract, upgrade report, before/after (docs/visual/), ledgers
```

Docs: [CONTROLS](CONTROLS.md) · [STEAM_DECK](STEAM_DECK.md) · [CHANGELOG](CHANGELOG.md) · [KNOWN_ISSUES](KNOWN_ISSUES.md) ·
[THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md) · [QA_REPORT](QA_REPORT.md) · [PLAYTHROUGH_REPORT](PLAYTHROUGH_REPORT.md) · [ITCH_PAGE](ITCH_PAGE.md) · [Tuning](docs/TUNING.md) ·
[ART_DIRECTION](docs/ART_DIRECTION.md) · [UPGRADE_REPORT](docs/visual/UPGRADE_REPORT.md) · [Scenery tool](tools/scenery/README.md) ·
[Scenery ledger](docs/assets/ENVIRONMENTS_V3.md) · Design: [A Hundred Lamps](docs/AFTER_HOURS.md), [Act IV](docs/ACT_FOUR.md), [Tess](docs/TESS_STORY.md), [Side chains](docs/SIDE_CHAINS.md)
