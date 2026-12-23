# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.8.0-rc2 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site). The web build has four data
files now, `index.pck` and `later1.pck` to `later3.pck`; the last three are fetched while you play.

## 1.8.0-rc2: Act IV, "West", and a new look for the whole town (play it in the browser)
Built from `main` (commit `9bfe4e6`). The title screen shows `v1.8.0-rc2` in the bottom-left corner.

- **Act IV: West.** The fence at the west end of Kettle Street comes down, and behind it lies the sea and a dead funfair, Lamplight Pier.
  Greyline's order to clear it takes effect at sunrise on the first, in three days. Fifteen new places on the boardwalk and uptown, two new gangs
  with manners of their own, three new bosses, ten new side jobs.
- **Tess, second half.** The love story runs through all of it, with an evening at the fair to play: bottles, ducks, four photographs for a dime,
  a dance, and the talk at the top of the wheel. Then four in the morning, the sunrise, and the walk home.
- **A new look for the whole town.** Every street and every room is a small 3D set now, lit and photographed by the project's own tools and
  finished with ink and paint. All 36 older places were rebuilt around their old doors, exits and fights.
- **The pictures follow the story:** gates, bridges, ladders and shutters change while you stand there.
- **Every scene can be skipped,** also the long ones without a text box: tap SKIP in the corner, or press Esc or (B). If no button
  is there, the first tap or press brings it up. Where Nico can still move (the dance, the walk home) hold GUARD.
- **Saves of 1.7.2 load** at the same place and go on into the new act (tested with ten saves of that version).
- **Since 1.8.0-rc1:** the title menu fits on the screen with a finished game; before, its last entry was cut off on a tablet.

Before that: 1.7 brought four long side-quest chains, buying inside the shop and the SKIP button in the corner; 1.6 Tess Navarro's story;
1.5 level 30, six techniques and Teddy's courier jobs; 1.4 new menus and touch controls. Full list: `CHANGELOG.md` on `main`.

**The zips of 1.8.0-rc2 are not up yet.** They are larger than the 100 MB a file in a branch may have (web 136 MB, Linux 154 MB, Windows
163 MB, source 235 MB). Until they have a place, play it in the browser, or build them from `main` with
`python3 tools/package.py 1.8.0-rc2 --reimport-textures`. The zips of 1.7.2-rc1 stay in this folder, see below.

Checked on the web files at the top level of this branch: they load in headless Chromium, reach player control after New Game, and the SKIP
button and the touch controls answer to an emulated tablet. Every test suite passed on the game code they were built from, and three automatic
games ran from the first bus to the last sunrise. All rendering was software: nothing here was tried on a real phone, tablet, GPU or Steam Deck,
and the audio was not listened to. Streets are heavier than in 1.7.2 (more texture memory); if a room stutters on your device, please report the
device and the room. *Settings → Effects: Reduced* is the fallback.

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
