# HANDOFF — continuation notes

**Version:** 1.9.0-rc1, on `main` and on the play link: step 5 of the longer-game plan (what can be played again and again: "A Hundred
Lamps"). Its zips, like those of 1.8.0, are over 100 MB each and not uploaded; `release-builds` still holds those of 1.7.2-rc1. Everything
that changed: `CHANGELOG.md`.
**The plan for a game of five hours,** one release a step: 1 progression (1.5), 2 Tess (1.6), 3 side chains (1.7), 4 Act IV
(1.8), 5 grind loops (1.9: Night Calls, the Big Top, Line 4), 6 balance pass and bot timing.
**Where to read:** A Hundred Lamps: plan `docs/AFTER_HOURS.md` (it names the design files in `docs/after_hours/`), how its pieces are built
`game/scripts/after/README.md`; its data and texts are `game/data/after/*.json`, edited by hand (no generator). Act IV: design `docs/ACT_FOUR.md`, how its scenes are built `game/scripts/act4/README.md`. Scenery: manual
`tools/scenery/README.md`, look `tools/scenery/ART_DIRECTION.md`, ledger `docs/assets/ENVIRONMENTS_V3.md`. Characters and poses:
`tools/art2/chars/README.md`. Tess: `docs/TESS_STORY.md`. Side chains: `docs/SIDE_CHAINS.md` (code `chains.gd`, data
`tools/content/side_chains_data.py`). Act IV data and texts are written by `python3 tools/content/act_four_data.py` from
`tools/content/act4/` (run it after editing; `check_text.py` there finds missing or too long lines).
**Engine:** Godot 4.7.2-stable. Fresh container: download `Godot_v4.7.2-stable_linux.x86_64.zip` and
`Godot_v4.7.2-stable_export_templates.tpz` from github.com/godotengine/godot-builds releases; put templates in
`~/.local/share/godot/export_templates/4.7.2.stable/`.

## Status
Complete and verified by automation:
- Engine, campaign, side quests, ending/credits/postgame, UI, saves, settings, touch.
- All assets are original and procedurally generated (see `tools/`).
- Tests: `res://tests/*_tests.tscn`, numbers of the last full run in `CHANGELOG.md`; the autoplay bot completes all four acts.
- Web, Linux and Windows exports and versioned zips come from `tools/package.py`. What was checked on the packed files stands in
  `release/README.md` on `release-builds`.

## Open items (release gates)
1. **Human playtest:** nobody has played any version start to finish (`docs/polish/PLAYTEST_KIT.md`).
2. **Real-device checks:** Steam Deck, a phone browser, physical gamepads, and the Windows exe.
3. **itch.io upload:** blocked here by network policy. Follow the steps in ITCH_PAGE.md.
4. Balance pass and a real estimate of the playing time (step 6 of the plan).

## Commands
```bash
cd game
godot --headless --import
godot --headless res://tests/unit_tests.tscn
godot --headless --fixed-fps 60 res://tests/feature_tests.tscn
godot --headless --fixed-fps 60 res://tests/quest_tests.tscn
godot --headless --fixed-fps 60 res://tests/chains_tests.tscn     # the four side-quest chains
ONLY=fence godot --headless --fixed-fps 60 res://tests/act4_west_tests.tscn   # one part of an Act IV suite (all: without ONLY)
ONLY=whole UNTIL=100 godot --headless --fixed-fps 60 res://tests/after_play_tests.tscn   # the evenings after the story, lamp by lamp
godot --headless --fixed-fps 60 res://tests/autoplay.tscn        # report: user://autoplay_report.json
cd .. && python3 tools/package.py 1.9.0-rc1                      # exports + zips into release/
SHOT_ROOM=oq_kettle SHOT_STEPS="wait:2;shot:x" tools/shots.sh /tmp/shots   # screenshots via Xvfb
node tools/webtest/game_test.js http://127.0.0.1:8765/web/index.html?bo_debug=1 /tmp/out
# shops by touch: needs a DEBUG web export (python3 tools/export_web.py <dir> --debug)
node tools/webtest/shop_test.js "http://127.0.0.1:8781/index.html?bo_debug=1&bo_shop=garage" /tmp/out "iPad Pro 11 landscape"
```
Shops ask before charging inside the shop's detail card (`ShopMenu._ask`), not in a popup. Dialogs pushed with
`Menu.over_parent = true` (ConfirmMenu, ManualPreviewMenu) leave the menu below them on screen.
Debug builds only: F1 overlay, F2 +XP, F3 next room, F4 spawn enemies, F5 heal, F6 delete slot 3 (`scripts/ui/debug_overlay.gd`).

## Visual upgrade (1.1)
- **Art direction:** `docs/ART_DIRECTION.md`.
- **Engine/art interface:** `docs/visual/ASSET_CONTRACT_V2.md`. Any hand-made sheet or room that follows it drops in
  without code changes.
- **Generators:** `tools/art2/{chars,ui}`; rooms come from `tools/scenery` since 1.8.0 (`tools/art2/env` is kept for reference: do not run it,
  it deletes files of the new rooms). After regenerating characters or interface, run `tools/art2/optimize_textures.py`.
- **Engine pieces:**
  - `scripts/core/sprite_lib.gd` (v2 loaders, with fallback to the rc3 art);
  - `actor.gd` (frame mapping, lighting shader, shadows and reflections);
  - `room_visuals.gd` (layers, foreground fade, lightmap, glows, ambient);
  - `combat_fx.gd`;
  - `hud.gd` (plate, boss bar, letterbox, cards).
- **Evidence:** `docs/visual/` (baseline, after, compare, footage) and `docs/visual/UPGRADE_REPORT.md`.

## Where things live
- Content: `game/data/*.json`. Story beats: `game/scripts/autoload/story.gd`. Combat: `game/scripts/core/actor.gd`, `player.gd`, `enemy.gd`, `boss.gd`.
- Rooms: layout in `data/rooms.json`; gameplay (waves, events, NPCs, pickups) in `data/encounters.json`.
- To add a room, add it to both files, then build its picture: `tools/scenery/rooms/<id>.py`, `make.py room <id> --final`.
- A painted story state (gate open, ladder down) follows its condition by itself a second later, see `room_visuals.gd _follow()`.
