# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.9.0-rc1 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site). The web build has five data
files now, `index.pck` and `later1.pck` to `later4.pck`; the last four are fetched while you play.

## 1.9.0-rc1: A Hundred Lamps, the part you can keep playing (play it in the browser)
Built from `main` (commit `5890f68`). The title screen shows `v1.9.0-rc1` in the bottom-left corner.

- **What Bellwether does in the evening when its story is over.** Eli in the diner has a list of a hundred lamps. Every one that goes on lights a
  bulb on the strings over the streets, and the lamp map (pause menu or city map) says what the next one asks for and takes you there.
- **Night Calls: the gangs flare up again.** Tess takes calls on the radio, and streets you had cleared are not calm any more: 54 calls of nine kinds,
  eight gentlemen in remarkable hats, twelve odd ones. Once a district's three lamps burn, calls there get hotter and pay more.
- **The Big Top: a second fight ladder.** Eight evenings in a circus tent on the beach, in front of a house that wants a show and not a beating,
  against old acquaintances with new tricks. After the last evening the ring stays open.
- **Line 4 to the Sea: deeper tunnels.** A lift below the Underline goes down to a line that was never opened: stop after stop behind doors that
  say what waits there, four stations and their guardians, a gang with manners, records that change the rules.
- **The story goes on:** somebody rings every night and only taps, ten quiet moments with Tess, twelve letters forty-nine years late, an opening day.
- **Tickets, hats and prizes** for Nico and the dog; night stripes after level 30.
- **Men of every gang walk round what stands in their way now.** A crate, a booth or a pillar between you and them is no longer a safe place, in the
  older acts too.
- **A finished game goes on right here.** Saves of 1.8.0 and older load at the same place (tested with saves of 1.3, 1.7.2 and 1.8.0); a game
  finished before 1.8 has Act IV to play first. The first call can ring early in the third act, in Rosie's Records; tent, Line 4 and the list come
  after the ending.

Before that: 1.8 brought Act IV, "West", and the new look for the whole town; 1.7 four long side-quest chains, buying inside the shop and the SKIP
button in the corner; 1.6 Tess Navarro's story; 1.5 level 30, six techniques and Teddy's courier jobs; 1.4 new menus and touch controls. Full
list: `CHANGELOG.md` on `main`.

**There are no zips of 1.8.0 and 1.9.0 here yet.** They are larger than the 100 MB a file in a branch may have. Until they have a place, play in the
browser, or build them from `main` with `python3 tools/package.py 1.9.0-rc1 --reimport-textures`. The zips of 1.7.2-rc1 stay in this folder, see below.

Checked on the web files at the top level of this branch: they load in headless Chromium and reach player control after New Game; the touch controls, the
SKIP button and the evenings after the ending (lamp map, a call, the page closed in the middle of it, hanging up) answer to an emulated tablet; and
a page that had been playing 1.8.0-rc2 went on with its new game and with three older saves after the update. The test suites passed on the game code
they were built from, and three automatic games ran from the first bus to the last sunrise.
All rendering was software: nothing here was tried on a real phone, tablet, GPU or Steam Deck, and the audio was not listened to. If a street
stutters on your device, *Settings → Effects: Reduced* is the fallback; please report the device and the room.

## 1.7.2-rc1: the version before, as downloads
Built from commit `c84f31c`. Acts I to III, the four side-quest chains and buying inside the shop, in the old look. Checksums are in
`SHA256SUMS-1.7.2-rc1.txt`.

| File | What |
|---|---|
| `backstreet-oath-v1.7.2-rc1-web.zip` | HTML5 build, `index.html` at the archive root. Upload to itch.io as an HTML game: viewport 1280×720, SharedArrayBuffer off. To try it locally, serve the unzipped folder over HTTP (opening `index.html` from disk does not work). |
| `backstreet-oath-v1.7.2-rc1-linux-x86_64.zip` | Linux x86_64 / Steam Deck native. Run `BackstreetOath/start.sh`. |
| `backstreet-oath-v1.7.2-rc1-windows-x86_64.zip` | Windows x86_64. Run `BackstreetOath\BackstreetOath.exe`. Built, not run-tested (no Windows machine). |
| `backstreet-oath-v1.7.2-rc1-source.zip.part0` + `.part1` | Full source (git archive). **Split in two because the zip (115 MB) is over GitHub's 100 MB file limit.** Join them first. On Windows: `copy /b backstreet-oath-v1.7.2-rc1-source.zip.part0 + backstreet-oath-v1.7.2-rc1-source.zip.part1 backstreet-oath-v1.7.2-rc1-source.zip`. On Linux/macOS: `cat backstreet-oath-v1.7.2-rc1-source.zip.part0 backstreet-oath-v1.7.2-rc1-source.zip.part1 > backstreet-oath-v1.7.2-rc1-source.zip`. The joined file matches the checksum in `SHA256SUMS-1.7.2-rc1.txt`. The same source is on `main`. |
| `itch/` | Cover (630×500), key art, and 10 gameplay screenshots at native 1280×720 (taken from 1.3). |

Checked on these exact files: the extracted web build loads in headless Chromium and reaches player control after
New Game; the extracted Linux build runs 900 frames headless without script errors. Every test suite passed on the
commit it was built from. All rendering was software: nothing here was tried on a real phone, tablet, GPU or Steam
Deck, and the audio was not listened to.

## 1.0.0-rc4: original pixel-art build with the web audio fix
Kept for reference only. It has the old pixel art and the old touch buttons (a 3×2 grid over the street); for the
new touch controls use 1.7.2-rc1 above. Built from branch `claude/backstreet-oath-build`. Same files with `-1.0.0-rc4-` in the name; checksums are in
`SHA256SUMS-1.0.0-rc4.txt`.

Earlier builds (1.2.0-rc1, 1.3.0-rc1, 1.4.0-rc1 to rc4, 1.5.0-rc1, 1.6.0-rc1, 1.7.0-rc1, 1.7.1-rc1) were replaced here; they remain in this
branch's git history. See README.md, ITCH_PAGE.md and KNOWN_ISSUES.md on `main`.
