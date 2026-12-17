# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.5.0-rc1 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site).

## 1.5.0-rc1: room to grow (recommended)
Built from `main` (commit `e1f48b2`). The title screen shows `v1.5.0-rc1` in the bottom-left corner.

New since 1.4.0-rc4:
- **Level cap 30** (was 20), with tougher enemy tiers that only appear in the new courier runs and New Game+.
- **Six new techniques** that unlock at levels 16 to 26: Triple Kick, Sliding Tackle, Hurricane Kick, Back Breaker,
  Reversal Throw and Dragon Uppercut. Their manuals show in Benny's and Hollis's shops with a level lock.
- **Weapon mastery to rank 7** and **two more workbench tiers** at levels 18 and 24.
- **Rush deliveries from Teddy** at the Market Gate (after "Return to Sender"): run a parcel on foot against the
  clock, get ambushed on the way, earn gold/silver/bronze, and climb three courier ranks for new gear.
- Saves from 1.4 load as they are. The late-game numbers are first estimates: nobody has played levels 21–30 yet.

1.4.0-rc4 restyled every menu and made lists drag from any card on touch screens; rc3 redesigned Status & Bag;
rc2 moved the touch controls under the street on phones; rc1 was the big gameplay and presentation polish. It also
includes everything from 1.3 (living backgrounds), 1.2 (the Underline, the ladder, side jobs, New Game+) and 1.1
(the visual upgrade). Full list: `CHANGELOG.md` on `main`.

| File | What |
|---|---|
| `backstreet-oath-v1.5.0-rc1-web.zip` | HTML5 build, `index.html` at the archive root. Upload to itch.io as an HTML game: viewport 1280×720, SharedArrayBuffer off. To try it locally, serve the unzipped folder over HTTP (opening `index.html` from disk does not work). |
| `backstreet-oath-v1.5.0-rc1-linux-x86_64.zip` | Linux x86_64 / Steam Deck native. Run `BackstreetOath/start.sh`. |
| `backstreet-oath-v1.5.0-rc1-windows-x86_64.zip` | Windows x86_64. Run `BackstreetOath\BackstreetOath.exe`. Built, not run-tested (no Windows machine). |
| `backstreet-oath-v1.5.0-rc1-source.zip.part0` + `.part1` | Full source (git archive). **Split in two because the zip (112 MB) is over GitHub's 100 MB file limit.** Join them first. On Windows: `copy /b backstreet-oath-v1.5.0-rc1-source.zip.part0 + backstreet-oath-v1.5.0-rc1-source.zip.part1 backstreet-oath-v1.5.0-rc1-source.zip`. On Linux/macOS: `cat backstreet-oath-v1.5.0-rc1-source.zip.part0 backstreet-oath-v1.5.0-rc1-source.zip.part1 > backstreet-oath-v1.5.0-rc1-source.zip`. The joined file matches the checksum in `SHA256SUMS-1.5.0-rc1.txt`. The same source is on `main`. |
| `itch/` | Cover (630×500), key art, and 10 gameplay screenshots at native 1280×720 (taken from 1.3). |

Checked on these exact files: the extracted web build loads in headless Chromium and reaches player control after
New Game; the extracted Linux build runs 900 frames headless without script errors. Every test suite passed on the
commit it was built from. All rendering was software: nothing here was tried on a real phone, tablet, GPU or Steam
Deck, and the audio was not listened to.

## 1.0.0-rc4: original pixel-art build with the web audio fix
Kept for reference only. It has the old pixel art and the old touch buttons (a 3×2 grid over the street); for the
new touch controls use 1.5.0-rc1 above. Built from branch `claude/backstreet-oath-build`. Same files with `-1.0.0-rc4-` in the name; checksums are in
`SHA256SUMS-1.0.0-rc4.txt`.

Earlier builds (1.2.0-rc1, 1.3.0-rc1, 1.4.0-rc1 to rc4) were replaced here; they remain in this branch's git history.
See README.md, ITCH_PAGE.md and KNOWN_ISSUES.md on `main`.
