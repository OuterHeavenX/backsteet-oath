# Backstreet Oath: release builds

Built with Godot 4.7.2-stable. All builds here are release candidates: none has been through a human playtest yet.

**Play in the browser:** https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages serves the unzipped 1.4.0-rc4 web
build kept at the top level of this branch; `_config.yml` leaves this `release/` folder out of the site).

## 1.4.0-rc4: every menu in the new style, lists you can drag (recommended)
Built from `main` (commit `a897abc`). The title screen shows `v1.4.0-rc4` in the bottom-left corner.

New since 1.4.0-rc3:
- **Lists scroll from anywhere on touch screens.** A finger that lands on a card (a setting, a dish, a stat, a
  technique) now drags the list; before, only the thin gaps between cards scrolled it. A drag never presses the
  card it started on, and a tap still does.
- **Every menu now matches the Status & Bag sheet:** pause, settings, the shops, manual previews, build ideas,
  journal, map and bus stop, save slots, help and tips, controls, prompts, the knockout screen, the run summary and
  the title menu. Pause shows where you are and your current goal; Settings has switches and volume bars you tap;
  shop prices grey out when you can't afford them; the journal marks side jobs ACTIVE or DONE.
- Nothing else changes: same save format (saves from 1.4.0-rc3 and 1.3 load as they are), same gameplay.

1.4.0-rc3 added the redesigned **Status & Bag** menu: a header with Nico's portrait, level, cash and HP/XP bars;
slanted tabs; one card per stat with a bar that shows where the number comes from; a detail panel on the right
with the game's own numbers for what a point would change.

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
| `backstreet-oath-v1.4.0-rc4-web.zip` | HTML5 build, `index.html` at the archive root. Upload to itch.io as an HTML game: viewport 1280×720, SharedArrayBuffer off. To try it locally, serve the unzipped folder over HTTP (opening `index.html` from disk does not work). |
| `backstreet-oath-v1.4.0-rc4-linux-x86_64.zip` | Linux x86_64 / Steam Deck native. Run `BackstreetOath/start.sh`. |
| `backstreet-oath-v1.4.0-rc4-windows-x86_64.zip` | Windows x86_64. Run `BackstreetOath\BackstreetOath.exe`. Built, not run-tested (no Windows machine). No longer split: it is under GitHub's 100 MB file limit. |
| `backstreet-oath-v1.4.0-rc4-source.zip.part0` + `.part1` | Full source (git archive). **Split in two because the zip (112 MB) is over GitHub's 100 MB file limit.** Join them first. On Windows: `copy /b backstreet-oath-v1.4.0-rc4-source.zip.part0 + backstreet-oath-v1.4.0-rc4-source.zip.part1 backstreet-oath-v1.4.0-rc4-source.zip`. On Linux/macOS: `cat backstreet-oath-v1.4.0-rc4-source.zip.part0 backstreet-oath-v1.4.0-rc4-source.zip.part1 > backstreet-oath-v1.4.0-rc4-source.zip`. The joined file matches the checksum in `SHA256SUMS-1.4.0-rc4.txt`. The same source is on `main`. |
| `itch/` | Cover (630×500), key art, and 10 gameplay screenshots at native 1280×720 (taken from 1.3). |

Checked on these exact files: the web build boots and plays the opening in headless Chromium with sound output,
and with emulated touch at Pixel 7 and iPad Pro 11 screen sizes (the pad walks Nico, the buttons hit, BAG opens the
Status menu and its tabs and Back work; in Settings a drag that starts on a switch scrolls the list without flipping
it, a tap still flips it, and a drag that starts on a stat row scrolls the Stats list; no errors). The Linux build
launches from a folder with a space in its name, loads an existing save and responds to real key presses (the new
pause menu opens and closes, Nico walks and punches). All rendering in those checks was software, and touch was
emulated: nothing here was tried on a real phone, tablet, GPU or Steam Deck.

## 1.0.0-rc4: original pixel-art build with the web audio fix
Kept for reference only. It has the old pixel art and the old touch buttons (a 3×2 grid over the street); for the
new touch controls use 1.4.0-rc4 above. Built from branch `claude/backstreet-oath-build`. Same files with `-1.0.0-rc4-` in the name; checksums are in
`SHA256SUMS-1.0.0-rc4.txt`.

Earlier builds (1.2.0-rc1, 1.3.0-rc1, 1.4.0-rc1, 1.4.0-rc2, 1.4.0-rc3) were replaced here; they remain in this branch's git history.
See README.md, ITCH_PAGE.md and KNOWN_ISSUES.md on `main`.
