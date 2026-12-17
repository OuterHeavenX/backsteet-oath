# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.6.0-rc1 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site).

## 1.6.0-rc1: Tess Navarro's story (recommended)
Built from `main` (commit `22fbf49`). The title screen shows `v1.6.0-rc1` in the bottom-left corner.

New since 1.5.0-rc1:
- **Tess Navarro**, Nico's old friend from Kettle Street, and a love story that runs through the main mission
  from Act I to the epilogue. Two years ago they were going to leave town together on the 6:15 bus; Nico got on
  alone and never said why.
- **Three new story stages** with new scenes, all skippable: the reunion at her record shop, a fight beside her
  on the Neon Mile, the roof scene where Nico explains, and a raid on her radio station with a Sergeant Mott
  rematch. She is part of the ending and has her own epilogue.
- **New places and items:** the inside of Rosie's Records, Rosie's Roof, three key items and Rosie's mixtape
  (gear).
- Older saves load (the tests use real 1.3 saves). A save already past a scene skips it and still reaches the end.

1.5.0-rc1 raised the level cap to 30 and added six level-gated techniques and Teddy's courier rush jobs; 1.4
restyled every menu and reworked the touch controls. It also includes everything from 1.3 (living backgrounds),
1.2 (the Underline, the ladder, side jobs, New Game+) and 1.1 (the visual upgrade). Full list: `CHANGELOG.md` on
`main`.

| File | What |
|---|---|
| `backstreet-oath-v1.6.0-rc1-web.zip` | HTML5 build, `index.html` at the archive root. Upload to itch.io as an HTML game: viewport 1280×720, SharedArrayBuffer off. To try it locally, serve the unzipped folder over HTTP (opening `index.html` from disk does not work). |
| `backstreet-oath-v1.6.0-rc1-linux-x86_64.zip` | Linux x86_64 / Steam Deck native. Run `BackstreetOath/start.sh`. |
| `backstreet-oath-v1.6.0-rc1-windows-x86_64.zip` | Windows x86_64. Run `BackstreetOath\BackstreetOath.exe`. Built, not run-tested (no Windows machine). |
| `backstreet-oath-v1.6.0-rc1-source.zip.part0` + `.part1` | Full source (git archive). **Split in two because the zip (113 MB) is over GitHub's 100 MB file limit.** Join them first. On Windows: `copy /b backstreet-oath-v1.6.0-rc1-source.zip.part0 + backstreet-oath-v1.6.0-rc1-source.zip.part1 backstreet-oath-v1.6.0-rc1-source.zip`. On Linux/macOS: `cat backstreet-oath-v1.6.0-rc1-source.zip.part0 backstreet-oath-v1.6.0-rc1-source.zip.part1 > backstreet-oath-v1.6.0-rc1-source.zip`. The joined file matches the checksum in `SHA256SUMS-1.6.0-rc1.txt`. The same source is on `main`. |
| `itch/` | Cover (630×500), key art, and 10 gameplay screenshots at native 1280×720 (taken from 1.3). |

Checked on these exact files: the extracted web build loads in headless Chromium and reaches player control after
New Game; the extracted Linux build runs 900 frames headless without script errors. Every test suite passed on the
commit it was built from. All rendering was software: nothing here was tried on a real phone, tablet, GPU or Steam
Deck, and the audio was not listened to.

## 1.0.0-rc4: original pixel-art build with the web audio fix
Kept for reference only. It has the old pixel art and the old touch buttons (a 3×2 grid over the street); for the
new touch controls use 1.6.0-rc1 above. Built from branch `claude/backstreet-oath-build`. Same files with `-1.0.0-rc4-` in the name; checksums are in
`SHA256SUMS-1.0.0-rc4.txt`.

Earlier builds (1.2.0-rc1, 1.3.0-rc1, 1.4.0-rc1 to rc4) were replaced here; they remain in this branch's git history.
See README.md, ITCH_PAGE.md and KNOWN_ISSUES.md on `main`.
