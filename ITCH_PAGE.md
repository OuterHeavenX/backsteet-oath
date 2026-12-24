# itch.io page draft: BACKSTREET OATH

Written for 1.9.0-rc1. **The page itself has not been updated yet;** nothing is uploaded from here without the owner's word.

## Page settings
| Field | Value |
|---|---|
| Title | Backstreet Oath |
| Project URL | `https://<your-account>.itch.io/backstreet-oath` |
| Short description / tagline | A neighborhood brawler RPG. Punch, eat, learn, level up, and take back Bellwether, 1988. |
| Classification | Game |
| Kind of project | **HTML** (playable in browser) + downloadable Linux/Windows builds |
| Release status | Released (or "In development" while it is a release candidate) |
| Pricing | Free / pay-what-you-want (your choice) |
| Genre | Action |
| Tags | beat-em-up, brawler, action-rpg, 2d, 1980s, retro, belt-scroller, story-rich, singleplayer, controller-support, steam-deck |
| Input | Keyboard, Gamepad (any), Touchscreen |
| Accessibility | Configurable controls, adjustable difficulty, subtitles (all dialogue is text), high-contrast UI, large text option, reduced screen shake/flashes |
| Average session | A few hours |
| Languages | English |
| Cover image | `release/itch/cover_630x500.png` (630×500) |
| Screenshots | `release/itch/screenshot_1_kettle_street.png` … `screenshot_10_kessler_station.png` (1280×720, real gameplay); key art `key_art_1280x720.png`. **Take them again:** the old ones show the look before the streets were repainted, and `tools/make_itch_assets.py` still builds the cover from the old title |
| Content note | Cartoon fistfights and improvised-weapon violence (no blood, no guns). Mild peril, arson mentioned in the story, a tender love story (a dance, a kiss). |

### Embed options (HTML upload)
- Upload `backstreet-oath-v1.9.0-rc1-web.zip` (five data files inside, `index.pck` and `later1.pck` to `later4.pck`: they stay side by side) and tick **"This file will be played in the browser"**.
- Viewport: **1280 × 720**. Tick **Mobile friendly** (orientation: **Landscape**), **Fullscreen button**.
  Leave **"Automatically start on page load"** off; the game waits for a click or key press to start audio anyway.
- **SharedArrayBuffer support: leave OFF.** The build is single-threaded and needs no special headers.
- Downloadable files: `...-linux-x86_64.zip` (platform: Linux), `...-windows-x86_64.zip` (platform: Windows).

## Short description
Nico Vale comes home to Bellwether after two years away and finds his best friend missing, his neighborhood
under siege, and the man who taught him to fight standing on the wrong side. Brawl from the diner on Kettle Street to
the top of the tower uptown, spend your street cash on diner food and fighting manuals, fall for the voice on the
radio, and keep the oath: **nobody fights alone.**

## Long description
**Backstreet Oath** is an original belt-scrolling action RPG in the classic tradition: streets with real depth,
punch-kick-jump combat, enemies that drop cash, weapons lying in the gutter, food shops that make you stronger,
and gang bosses with something to say.

**Fight like it's 1988**
- Combos, finishers, running attacks, jump kicks, a guard with a forgiving *perfect guard* reward.
- Grab dizzy thugs and throw them into their friends. Lift crates and trash cans. Roll a tire down the street.
- 26 weapons in 6 families: wrenches and mallets, bats, pipes and umbrellas, chains and belts, bottles and bricks, road signs,
  a cake for thirty-one...
- Ten fighting manuals to buy and master, from the Rising Kick to the secret Oath Breaker.

**Grow like an RPG**
- Levels 1–30 with clear stat gains and a stat point each level (or let it auto-balance).
- Sixteen fighting techniques; the last six unlock as you level.
- 40 foods and medicines. Diner pancakes, Fong's ramen, Gus's clam chowder, Strand's taffy. Some give small permanent boosts.
- Weapon mastery and Mara's five-tier workbench upgrades.

**A neighborhood worth saving**
- 58 hand-built places in ten parts of town: Old Quarter, Canal Market, Ironworks Yard, Neon Mile, the abandoned
  Underline, Floodgate Road, Rook's Warehouse, the old boardwalk behind the fence, uptown, where the letters come from, and the drowned
  line below them all.
- Ten story bosses with readable patterns: a lights-out tunnel brawl, a strongwoman who plays catch with barrels, and a
  crane that comes for the Ferris wheel at sunrise.
- A complete story in four acts with funny, heartfelt dialogue, a love story that runs through all of it, a real ending
  with photographs, credits and postgame free roam.
- 37 side jobs: find a runaway terrier, paint four murals, bring the last train home, solve Officer Price's cold cases,
  listen to a fortune teller in a glass box, run rush parcels across town against the clock...
- Lamplight Pier: once the fair is open, throw bottles, ring the bell, win a walrus and dance to the last song.
- Benny's nine-bout fight ladder with a six-year champion to dethrone, and New Game+ for tougher streets.

**A hundred lamps to light when the story is over**
- It begins at the Lucky Spoon after the ending: Eli has a list. A finished save goes on right there (one from before 1.8 has
  Act IV to play first).
- **Night calls:** Tess takes requests on the radio, and somebody always needs a hand. Fifty-four calls of nine kinds, bells that make
  them tougher, and eight gentlemen in very large hats.
- **The Big Top:** a circus tent on the beach. Eight evenings against old friends who fight for the applause, in front of a house that
  wants a show, and an open ring for whoever cannot stop.
- **Line 4 to the Sea:** a tunnel that was finished in 1939 and never opened. Pick a lit door, see what waits behind it, and decide at every
  station whether to send your bag home or ride on.
- Tickets for hats (for Nico, for Tess, for the dog), records that change the rules, a silent caller, twelve letters that were never
  delivered, and one more wedding.

**Play your way**
- Keyboard, any controller (Steam Deck native Linux build) or touch controls in mobile browsers (landscape).
- Rebindable controls, Normal/Relaxed difficulty, large text, text speed, shake and flash settings.
- Three save slots with automatic backups, plus save export/import. Every scene can be skipped.

*Backstreet Oath is an original game made with Godot 4.7. All art, music, sound and writing were created for this
project. It is a love letter to a genre, not affiliated with any existing franchise.*

## Controls (summary)
Move WASD / arrows · Punch J · Kick K · Jump Space · Guard L · Grab/Talk E · Run Shift (or double-tap) · Status Tab · Pause Esc.
Controller: A jump · X punch · Y kick · B grab · LB guard · RB run. Full list in the game's Controls screen.

## Install notes
- **Browser:** click Run. Saves stay in your browser; export a backup from *Manage Saves* if you clear site data.
  If a street stutters: *Settings → Effects: Reduced*.
- **Linux / Steam Deck:** unzip, run `start.sh`. Steam Deck: add `start.sh` as a non-Steam game (no Proton needed).
- **Windows:** unzip, run `BackstreetOath.exe` (SmartScreen may warn about an unsigned build).

---

## Upload instructions (blocked in the build environment)
This build was produced in an environment whose network policy **blocks itch.io and the butler download host**
(`itch.io`, `broth.itch.zone` returned HTTP 403 from the egress proxy). So nothing has been uploaded. To publish:

1. Create the project page (draft/restricted first) with the settings above and upload the cover and screenshots.
2. Install butler (https://itch.io/docs/butler/) and log in once: `butler login`.
3. Push the three channels from the `release/` folder:
   ```bash
   butler push backstreet-oath-v1.9.0-rc1-web.zip            <your-account>/backstreet-oath:html5 --userversion 1.9.0-rc1
   butler push backstreet-oath-v1.9.0-rc1-linux-x86_64.zip   <your-account>/backstreet-oath:linux --userversion 1.9.0-rc1
   butler push backstreet-oath-v1.9.0-rc1-windows-x86_64.zip <your-account>/backstreet-oath:windows --userversion 1.9.0-rc1
   butler status <your-account>/backstreet-oath
   ```
4. On the page's Edit screen: mark the `html5` upload "played in the browser", set the viewport to 1280×720, and
   tick Fullscreen button and Mobile friendly (Landscape). Make sure the Linux and Windows uploads carry the right
   platform tags.
5. Open the page while it is still restricted and check:
   - The browser build boots, starts on a click, plays audio, and saves across a reload.
   - The street after Canal Market opens: from there on the pictures come out of `later1.pck` to `later4.pck`.
   - The fullscreen button works.
   - The Linux zip downloads and launches.

   Then switch the page to Public.
