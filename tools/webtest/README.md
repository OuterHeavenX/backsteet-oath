# Browser tests

They drive the web export in headless Chromium with Playwright. `export NODE_PATH=$(npm root -g)` when Playwright is installed
globally. Chromium draws in software here: compare builds with each other, the absolute times and frame rates say nothing about a
real tablet or phone.

## Which export a test needs
| Export | Command (from the project root) | Tests |
|---|---|---|
| Release | `python3 tools/export_web.py <dir>` | `load_test`, `game_test`, `proof_test`, `audio_test`, `sound_test`, `touch_test`, `phone_test`, `menu_drag_test` |
| Debug | `python3 tools/export_web.py <dir> --debug` | all of the above, and `rooms_test`, `shop_test`, `after_test`, `upgrade_test` (a release build ignores the shortcuts they use) |
| Debug, one file, with the game's test scenes | `python3 tools/export_web.py <dir> --debug --one-file --tests` | `scene_test` and `suite_test` only. Never publish this one |

Serve it with `python3 tools/webtest/serve.py <dir> <port>`; the address is then `http://127.0.0.1:<port>/index.html`. Never run two
exports at the same time: the script changes the export presets while it works and puts them back at the end.

## The tests
| Script | What it answers |
|---|---|
| `load_test.js <url> [profile] [out.json]` | What is downloaded, how long until the title and until Nico can move. Profiles slow the line down |
| `game_test.js <url> <dir> [mobile]` | Starts a game and plays the first steps |
| `proof_test.js <url>` | Boot, input, and that a save is still there after a reload |
| `audio_test.js <url>` | Measures the sound that really comes out |
| `sound_test.js <url> ["<device>"]` | Position, loop, pause and memory of songs: `game/scripts/core/web_sound.gd` mends how the engine plays them in a page |
| `touch_test.js "<url>?bo_debug=1" <dir> "<device>"` | Several fingers on a tablet |
| `phone_test.js "<url>?bo_debug=1" <dir> ["<device>"] [deck\|overlay]` | The same on a phone, and the bag menu |
| `menu_drag_test.js "<url>?bo_debug=1" <dir> ["<device>"]` | A finger that starts on a card scrolls the list and changes nothing |
| `shop_test.js "<url>?bo_debug=1&bo_shop=garage" <dir> ["<device>"]` | Only Buy charges, and the question stays inside the shop |
| `rooms_test.js <url> <dir> room,room ["<device>"]` | Walks through rooms: time to build, memory (textures by the engine's own count, and what the browser's two processes hold), frame rate, what the graphics driver says. With `BLOCK_PACK=<seconds>` the later files cannot be fetched for that long; `cm_gate~` = he takes the offer to stay where he is. `SAVE=<save_1.json>` walks with that saved game instead of a new one; `SLOW=3` waits three times as long, for a busy machine |
| `scene_test.js <url> <dir> <runs.json> [pages] [name,name]` | Photographs any moment, with the same steps as `tools/shots.sh` |
| `after_test.js <url> <dir> ["<device>"]` | The evenings of a finished game with a finger: the lamp map, a call, the page closed in the middle of it, the same game again, hanging up. Finds buttons by their words (`BO_MENU`, `scripts/core/load_marks.gd`) |
| `upgrade_test.js <old export> <new export> <dir> [save.json ..]` | Does a game survive an update: saved by the old version in the page, continued by the new one at the same address. It serves both folders itself (`--debug` exports); `SLOW=3` on a busy computer |
| `suite_test.js <url> <suite> ['{"ONLY":"calls"}'] [minutes] [dir]` | Plays a suite of `game/tests` in the page, for example `after_play_tests`: whole evenings, drawn by WebGL |

A device is a Playwright name such as `iPad Pro 11 landscape` or `iPhone 14 landscape`.
