# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.4.0-rc3 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site).

## 1.4.0-rc3: a modern Status & Bag menu (recommended)
Built from `main` (commit `38ff9cd`). The title screen shows `v1.4.0-rc3` in the bottom-left corner.

New since 1.4.0-rc2:
- **Status & Bag, redesigned** as a modern character sheet: a header with Nico's portrait, level, cash and HP/XP
  bars; slanted tabs; one card per stat with a segmented bar that shows where the number comes from (base, levels,
  points, food, gear); a detail panel on the right that explains whatever you select, with the game's own numbers
  for what a point would change. Techniques, Bag and Weapons use the same cards. A Back button is always on screen.
- Touch: one tap adds a point or eats a dish (the hints now say so). Keyboard and controller show their own keys.
- Nothing else changes: same save format (saves from 1.4.0-rc2 and 1.3 load as they are), same gameplay. The other
  menus (pause, shops, settings) still have the older look.

1.4.0-rc2 added, for touch screens only (keyboard, controller and Steam Deck play is unchanged):
- **Phones:** the pad and buttons get their own strip under the street instead of sitting on top of it. The sky
  is trimmed to make room; the street, the fighters and the HUD keep their size. Conversations use that strip too.
- **Buttons you can find without looking:** four bigger buttons in a controller-style diamond (PUNCH left, KICK
  top, JUMP bottom, ACTION right) with clear space between them. GUARD sits on the left next to the pad. There is
  no RUN button any more: slide past the pad's ring to run (a full push still walks), or double-tap as before.
- **Settings → Touch layout:** *Below the street* (new default) or *Over the street* (the old layout).

1.4 itself (from rc1) adds:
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
| `backstreet-oath-v1.4.0-rc3-web.zip` | HTML5 build, `index.html` at the archive root. Upload to itch.io as an HTML game: viewport 1280×720, SharedArrayBuffer off. To try it locally, serve the unzipped folder over HTTP (opening `index.html` from disk does not work). |
| `backstreet-oath-v1.4.0-rc3-linux-x86_64.zip` | Linux x86_64 / Steam Deck native. Run `BackstreetOath/start.sh`. |
| `backstreet-oath-v1.4.0-rc3-windows-x86_64.zip` | Windows x86_64. Run `BackstreetOath\BackstreetOath.exe`. Built, not run-tested (no Windows machine). No longer split: it is under GitHub's 100 MB file limit. |
| `backstreet-oath-v1.4.0-rc3-source.zip.part0` + `.part1` | Full source (git archive). **Split in two because the zip (112 MB) is over GitHub's 100 MB file limit.** Join them first. On Windows: `copy /b backstreet-oath-v1.4.0-rc3-source.zip.part0 + backstreet-oath-v1.4.0-rc3-source.zip.part1 backstreet-oath-v1.4.0-rc3-source.zip`. On Linux/macOS: `cat backstreet-oath-v1.4.0-rc3-source.zip.part0 backstreet-oath-v1.4.0-rc3-source.zip.part1 > backstreet-oath-v1.4.0-rc3-source.zip`. The joined file matches the checksum in `SHA256SUMS-1.4.0-rc3.txt`. The same source is on `main`. |
| `itch/` | Cover (630×500), key art, and 10 gameplay screenshots at native 1280×720 (taken from 1.3). |

Checked on these exact files: the web build boots and plays the opening in headless Chromium with sound output,
and with emulated touch at Pixel 7 and iPad Pro 11 screen sizes (the pad walks Nico, the buttons hit, BAG opens the new menu, a stat tap shows its breakdown, the tabs switch
and Back closes it, no errors);
the Linux build launches from a folder with a space in its name and responds to real key presses. All rendering
in those checks was software, and touch was emulated: nothing here was tried on a real phone, tablet, GPU or
Steam Deck.

## 1.0.0-rc4: original pixel-art build with the web audio fix
Kept for reference only. It has the old pixel art and the old touch buttons (a 3×2 grid over the street); for the
new touch controls use 1.4.0-rc3 above. Built from branch `claude/backstreet-oath-build`. Same files with `-1.0.0-rc4-` in the name; checksums are in
`SHA256SUMS-1.0.0-rc4.txt`.

Earlier builds (1.2.0-rc1, 1.3.0-rc1, 1.4.0-rc1, 1.4.0-rc2) were replaced here; they remain in this branch's git history.
See README.md, ITCH_PAGE.md and KNOWN_ISSUES.md on `main`.
