# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

## 1.4.0-rc1: gameplay, presentation and performance polish (recommended)
Built from `main` (commit `f66815d`). This build adds:
- an opening that teaches by doing: one tip at a time, cleared when you actually do the move; Dot's free plate;
  Coach Benny's free first lesson with optional sparring;
- fights that read better: a slightly closer camera in fights, lane rings and outlines, and three attack tells
  with their own shape and sound (can be guarded, cannot be guarded, breaks a guard);
- a town that changes: districts calm down when their gang boss falls, people come back, Kiki's mural appears,
  helped neighbours turn up for the ending;
- reworked fights: Duke's lieutenants, Kowal's work lights, the Storage Floor crane and shutter run;
- purchase and stat previews computed by the game itself, a free preview before buying a technique, build ideas;
- a cheaper colour grade and bloom, and smaller downloads (same pixels).

It also includes everything from 1.3 (living backgrounds), 1.2 (the Underline, the ladder, side jobs, New Game+)
and 1.1 (the visual upgrade). Saves from 1.3 load as they are. Full list: `CHANGELOG.md` and `docs/polish/` on `main`.

| File | What |
|---|---|
| `backstreet-oath-v1.4.0-rc1-web.zip` | HTML5 build, `index.html` at the archive root. Upload to itch.io as an HTML game: viewport 1280×720, SharedArrayBuffer off. To try it locally, serve the unzipped folder over HTTP (opening `index.html` from disk does not work). |
| `backstreet-oath-v1.4.0-rc1-linux-x86_64.zip` | Linux x86_64 / Steam Deck native. Run `BackstreetOath/start.sh`. |
| `backstreet-oath-v1.4.0-rc1-windows-x86_64.zip` | Windows x86_64. Run `BackstreetOath\BackstreetOath.exe`. Built, not run-tested (no Windows machine). No longer split: it is under GitHub's 100 MB file limit. |
| `backstreet-oath-v1.4.0-rc1-source.zip.part0` + `.part1` | Full source (git archive). **Split in two because the zip (111 MB) is over GitHub's 100 MB file limit.** Join them first. On Windows: `copy /b backstreet-oath-v1.4.0-rc1-source.zip.part0 + backstreet-oath-v1.4.0-rc1-source.zip.part1 backstreet-oath-v1.4.0-rc1-source.zip`. On Linux/macOS: `cat backstreet-oath-v1.4.0-rc1-source.zip.part0 backstreet-oath-v1.4.0-rc1-source.zip.part1 > backstreet-oath-v1.4.0-rc1-source.zip`. The joined file matches the checksum in `SHA256SUMS-1.4.0-rc1.txt`. The same source is on `main`. |
| `itch/` | Cover (630×500), key art, and 10 gameplay screenshots at native 1280×720 (taken from 1.3). |

Checked on these exact files: the web build boots and plays the opening in headless Chromium with sound output;
the Linux build launches from a folder with a space in its name and responds to real key presses. All rendering
in those checks was software; nothing here was measured on a real GPU, a Steam Deck or a phone.

## 1.0.0-rc4: original pixel-art build with the web audio fix
Built from branch `claude/backstreet-oath-build`. Same files with `-1.0.0-rc4-` in the name; checksums are in
`SHA256SUMS-1.0.0-rc4.txt`.

Earlier builds (1.2.0-rc1, 1.3.0-rc1) were replaced here; they remain in this branch's git history.
See README.md, ITCH_PAGE.md and KNOWN_ISSUES.md on `main`.
