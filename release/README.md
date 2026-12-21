# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.7.2-rc1 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site).

## 1.7.2-rc1: four long side-quest chains, buying inside the shop (recommended)
Built from `main` (commit `c84f31c`). The title screen shows `v1.7.2-rc1` in the bottom-left corner.

New since 1.7.1-rc1: shops ask inside the shop. Tapping a workbench upgrade, a take-out dish or Benny's stat refund
shows the question and a **Buy for $N** button (and Cancel) in the shop's detail card; the shop stays on screen
instead of a small Yes/No box appearing over the street. The manual preview and Yes/No questions now open over the
menu that asked. 1.7.1-rc1 moved the conversation **SKIP** button to the top-right corner of the screen.

1.7.0-rc1 added sixteen side jobs in four chains of four, one chain for each stretch of the game:
- **The Diner War** (Dot, after Duke): a franchise moves into the old Bell Mart and goes after the Lucky Spoon.
  Supplies, fake flyers, a bought inspector, then a brawl in the diner during the dinner rush and a new boss.
- **Bellwether in Colour** (Kiki, after Wet Paint): four murals in four districts. Hold the street while she paints;
  a paint meter fills while crews keep coming. Finished murals stay in the street.
- **The Last Run** (Otis, after Last Train Home): an escort down the subway tunnel, then a fight through three cars
  of a moving train with a new boss at the front. Afterwards, repeatable night runs.
- **Cold Cases** (Officer Price, after the ending): three old cases worked clue by clue, all leading to one man,
  and a choice at the end about what to do with him.
- New art for three bosses and an inspector, the train, four murals and the new items, all drawn by this project's
  generators.
- Older saves load (the tests use real 1.3 saves) and see each chain as soon as its conditions hold.

1.6.0-rc1 added Tess Navarro's story to the main campaign; 1.5.0-rc1 raised the level cap to 30 and added six
level-gated techniques and Teddy's courier rush jobs; 1.4 restyled every menu and reworked the touch controls. It
also includes everything from 1.3 (living backgrounds), 1.2 (the Underline, the ladder, side jobs, New Game+) and
1.1 (the visual upgrade). Full list: `CHANGELOG.md` on `main`.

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
