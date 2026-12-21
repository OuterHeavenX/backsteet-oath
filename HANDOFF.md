# HANDOFF — continuation notes

**Version:** 1.7.2-rc1 (shops ask and take payment inside the shop's detail card instead of a popup; 1.7.1-rc1 moved the conversation SKIP button to the screen's top-right corner; 1.7.0-rc1 is step 2 of the longer-game plan, second part: four long side-quest chains; first part 1.6.0-rc1: Tess Navarro's story in the main campaign; step 1 was 1.5.0-rc1: level 30, six new techniques, the courier board; see `CHANGELOG.md`) · published: zips on `release-builds`, web build on the play link · older: `claude/gameplay-polish`, `claude/visual-upgrade`; the old-art rc4 hotfix is `claude/backstreet-oath-build` · **Release binaries (1.3):** branch `release-builds`
(orphan branch holding the four zips + itch assets, because build outputs are git-ignored on the main branch).
**Tess's story:** see `docs/TESS_STORY.md`; test suite `res://tests/tess_tests.tscn`. **Side-quest chains**
(step 2, second part, 1.7.0-rc1): the Diner War, Bellwether in
Colour, The Last Run and Cold Cases. Design and mechanics in `docs/SIDE_CHAINS.md`; code in
`game/scripts/autoload/chains.gd`; data written by `tools/content/side_chains_data.py` (run it after editing; it
updates `game/data/*.json` in place); test suite `res://tests/chains_tests.tscn`. **Next:** step 3, Act IV
(uptown Greyline HQ and the boardwalk, a new gang, three bosses, the second half of Tess's story).
**Engine:** Godot 4.7.2-stable. Fresh container: download `Godot_v4.7.2-stable_linux.x86_64.zip` and
`Godot_v4.7.2-stable_export_templates.tpz` from github.com/godotengine/godot-builds releases; put templates in
`~/.local/share/godot/export_templates/4.7.2.stable/`.

## Status
Complete and verified by automation:
- Engine, campaign, side quests, ending/credits/postgame, UI, saves, settings, touch.
- All assets are original and procedurally generated (see `tools/`).
- Tests pass: unit 574/574, features 65/65, quests 23/23, and the autoplay bot completes the campaign.
- Web, Linux and Windows exports and versioned zips are built. The web and Linux zips were checked after extraction.

## Open items (release gates)
1. **Human timed playtest:** needed to confirm the 60-minute active-play target. The bot measured 47.4 in-game
   minutes; see PLAYTHROUGH_REPORT.md.
2. **Real-device checks:** Steam Deck, a phone browser, physical gamepads, and the Windows exe.
3. **itch.io upload:** blocked here by network policy. Follow the steps in ITCH_PAGE.md.
4. Optional polish: night-palette props, animated drawbridge, more facade variety (see KNOWN_ISSUES.md).

## Commands
```bash
cd game
godot --headless --import
godot --headless res://tests/unit_tests.tscn
godot --headless --fixed-fps 60 res://tests/feature_tests.tscn
godot --headless --fixed-fps 60 res://tests/quest_tests.tscn
godot --headless --fixed-fps 60 res://tests/chains_tests.tscn     # the four side-quest chains
godot --headless --fixed-fps 60 res://tests/autoplay.tscn        # report: user://autoplay_report.json
cd .. && python3 tools/package.py 1.4.0-rc4                      # exports + zips into release/
SHOT_ROOM=oq_kettle SHOT_STEPS="wait:2;shot:x" tools/shots.sh /tmp/shots   # screenshots via Xvfb
node tools/webtest/game_test.js http://127.0.0.1:8765/web/index.html?bo_debug=1 /tmp/out
# shops by touch: needs a DEBUG web export (godot --headless --export-debug "Web" <dir>/index.html)
node tools/webtest/shop_test.js "http://127.0.0.1:8781/index.html?bo_debug=1&bo_shop=garage" /tmp/out "iPad Pro 11 landscape"
```
Shops ask before charging inside the shop's detail card (`ShopMenu._ask`), not in a popup. Dialogs pushed with
`Menu.over_parent = true` (ConfirmMenu, ManualPreviewMenu) leave the menu below them on screen.
Debug builds only: F1 overlay, F2 +XP, F3 next room, F4 spawn enemies, F5 heal, F6 delete slot 3 (`scripts/ui/debug_overlay.gd`).

## Visual upgrade (1.1)
- **Art direction:** `docs/ART_DIRECTION.md`.
- **Engine/art interface:** `docs/visual/ASSET_CONTRACT_V2.md`. Any hand-made sheet or room that follows it drops in
  without code changes.
- **Generators:** `tools/art2/{chars,env,ui}`. After regenerating, run `tools/art2/optimize_textures.py`.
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
- To add a room, add it to both files, then regenerate art with `tools/art/gen_environments.py --rooms <id>`.
