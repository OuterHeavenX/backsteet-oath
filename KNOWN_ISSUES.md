# Known Issues & Limitations (1.9.0-rc1)

No known blocker or major bugs remain in the main campaign or on the tested platforms. The automated campaign
run and every test suite pass on this build (see `CHANGELOG.md` for the numbers).

## Release gates still open
- **The zips of 1.8.0 and 1.9.0 are not up.** The play link https://outerheavenx.github.io/backsteet-oath/ is GitHub Pages on the branch
  `release-builds`. The zips (over 100 MB each) are too large for a branch, so `release-builds` still holds those of 1.7.2-rc1;
  the itch.io page holds whatever was last uploaded by hand.
- **Human playtest not performed.** Nobody has played 1.9.0, or any version, start to finish. A five-person
  first-time test is prepared in `docs/polish/PLAYTEST_KIT.md`. Campaign length for a person is unknown: the bot takes
  about 100 in-game minutes for the four acts without shopping or side jobs (about 60 for the three acts of 1.7.2).
  This is the reason for the `-rc` label.
- **No measurement on a real GPU, tablet or phone yet.** Every number so far comes from a machine without a graphics
  card, with software rendering (see `docs/polish/PERF_REPORT.md`). This matters more than before: the new rooms are
  heavier (see below). Players can report real numbers with Settings → Show FPS or from the run summary card.
  *Effects: Reduced* and *Color grade & bloom: Off* are the fallbacks for slow devices; the game says so once by itself when
  play stays below 42 frames a second for a quarter of a minute.
- **The bloom pass and the new water are unproven on real GPU drivers.** They were only seen on software renderers. If
  streets or the sea look wrong with *Effects: Full*, switch to *Reduced* and report the device.
- **Audio has not been listened to.** Levels, lengths and loops are measured; whether the music is any good is not known.
- **Not tested on physical devices:** Steam Deck hardware, iPad and iPhone (Safari), Android phones and real gamepads.
  Desktop Chromium (software WebGL) and touch emulation were tested; real devices may behave differently. Thumb
  comfort is unknown; *Settings → Touch layout → Over the street* brings back the older layout.
- **Windows build** is exported but was not launched (no Windows machine available).
- **itch.io not updated by this build.** The page holds whatever was last uploaded by hand.

## 1.9.0-rc1 (A Hundred Lamps)
- **Nobody has played it.** Every call, guest, stop, guardian and scene was played by tests, and a test player went through whole evenings by
  itself; no person has. Whether it stays fun for hours is exactly what cannot be measured here.
- **How long it lasts was measured with a test player only.** It never pauses, taps every text away and was never knocked out: from a finished
  game (28 lamps, level 22) to the hundredth lamp it took 300 minutes of game time in one unbroken run, with 64 calls, evenings and services. A
  second run with other dice had 99 lamps after 347 minutes and stopped there, because it goes for no lamp more than three times (three more
  players who only had that one left lit it at once). A person is thought to need more, perhaps eight to ten hours. Pay, heat and prices are set
  for that pace.
- **Money and tickets pile up.** Everything the hat tree sells once costs 676 tickets together; the test player bought nothing and had 1,024 and
  $46,725 at the end (1,248 and $63,904 in the second run). After that there is only one more turn of the brass key to buy, again and again.
  Nothing new to spend cash on is planned.
- **It opens after the story** (the first night calls during the Underline stage, everything else after the ending). A game that has
  just begun shows nothing of it yet.
- **One button is enough, and it shows.** All fights can be won with PUNCH alone or KICK alone at heat 0. A few calls are close with one
  button, most of them with KICK (they are named in `docs/TUNING.md`). From heat 6 on they are meant to be hard.
- **The new songs and sounds have not been listened to** (six pieces, 26 sounds). Three things follow the music by the clock of the sound
  system: the stationmaster's timetable, the two marches of the tent and the choir in the tunnel. How well they stay together in a browser is
  not known.
- **Weight on a tablet is unknown** for the full house of the Big Top, for Opening Day with its many people and for the wet tunnel.
- **The web version loads more again:** 60 MB before the title screen (55 MB in 1.8.0) besides the engine itself (38 MB, 10 MB of them on the wire, as before), 88 MB more while the story is played (75 MB) and 26 MB
  for the new places, fetched near the end of Act IV. In an emulated iPad with software rendering the page needed up to 835 MB of memory with a
  finished game (719 MB in 1.8.0). If the page reloads by itself, please report the device and the place.
- **A game saved while an evening runs** goes on from its last pause (the tent, the line) or from the street (a call). Closing the page in the
  middle of a fight loses that fight, nothing else.

## 1.8.0-rc1 and -rc2 (Act IV and the new look of the town)
- **Superseded by 1.9.0-rc1** on `main` and the play link.
- **Nobody has played it.** Scenes, fights and side jobs are checked by tests, by photographs of the running game and by
  automatic runs, not by a person. Whether the jokes land, the love story works and the stalls at the fair are fun is unknown.
- **Balance is measured on bots only.** They reach the end at level 18. The wrecking ball takes them three to four minutes, Everett Quill
  up to four when he is only kicked. The two patrols that walk
  Velvet Street after the act are not measured at all: the bot stops where the story ends.
- **Weight on a tablet is unknown.** In an emulated iPad a new street takes about half a second to build (a tenth of a
  second before) and about 54 MB more texture memory than its old version; the frame rate there was the same. If a room
  stutters or the page reloads by itself, please report the device and the room.
- **The web version loads more than twice as much in all:** 55 MB before the title screen (57.5 MB in 1.7.2), and 75 MB more while
  playing, of which Act IV comes last. Losing the connection in the middle was tried in an emulated browser only.
- **The games of the fair, Birdie's barrels and the wrecking ball have not been tried by touch by anybody.** The tests press
  the same buttons, but thumbs are slower than tests.
- **The dance follows the song by the clock of the sound system.** How well the two stay together in a browser is not known.
- **Small things:** Dot's line about the hammering is missed by leaving the diner within six seconds. On narrow screens a
  speech bubble can cover a face for a moment.

## 1.7.2-rc1 (buying inside the shop)
- **Superseded by 1.8.0-rc1** on `main` and the play link. Its zips are still on `release-builds`.
- **Only tried in emulation** (Chromium with emulated touch, iPad Pro 11 and iPhone 14 landscape). How the Buy
  button feels on a real iPad is not confirmed.
- **Plain dishes still buy on one tap.** A dish that can't be taken out is eaten as soon as its row is pressed,
  as before (it is refused, free, when it would do nothing). Only take-out dishes, the workbench and the refund ask.

## 1.7.1-rc1 (SKIP in the corner)
- **Superseded by 1.7.2-rc1** on `main`, `release-builds` and the play link.
- **The new SKIP position was only tried in emulation** (Chromium with emulated touch, iPad Pro 11 and iPhone 14
  landscape). Whether it is easy to reach, and out of the way, on a real iPad or phone is not confirmed.

## 1.7.0-rc1 (side-quest chains)
- **Superseded by 1.7.1-rc1** on `main`, `release-builds` and the play link.
- **Nobody has played them.** Every part is played by `chains_tests` (519 checks) and the set pieces were checked
  in screenshots, but no person has played any of it. How much time the chains add is not measured. The campaign
  bot follows the main story and does not take these jobs.
- **Balance is a first guess.** These numbers have not been tuned: the paint meter (45 s, crews every 4.5 s, at
  most four up), the escort ambushes, the train crews, the boss health (Gil Vance 300, Lutz 460, Fell 520) and the
  night-run pay ($40 + $15 per tier). Chain crews stop scaling at tier 6, so a Nico near level 30 will find them
  easy. Chain bosses get extra health instead (+40% per tier above their own). Step 6 is the balance pass.
- **Cold Cases opened only after the ending.** Since 1.8.0 Price has them as soon as Rook is beaten.
- **Number 9's scrolling tunnel and lurch were only seen on software rendering.** No new sounds were added (the
  train uses the existing industrial loop), and none of the audio has been listened to.

## 1.6.0-rc1 (Tess's story)
- **Superseded by 1.7.0-rc1** on `main`, `release-builds` and the play link.
- **Nobody has read or played it.** The scenes are checked by tests and screenshots for order, gating and that
  every line shows, not for whether the writing lands or the pacing works.
- **Campaign length:** one bot run with Tess's stages took 65.5 in-game minutes (17 knockouts, level 14) against
  47 to 52 in 1.5. One run is not enough to separate her scenes from random variation, and none of it is a human
  time. The bot spent 85 s inside the shop and on the roof; the walks back to Kettle Street, the street waves
  and random variation make up the rest.
- **During the fight beside Tess she blinks when hit.** It is the normal invulnerability flash every fighter has;
  she cannot be knocked out.
- **A 1.5 save that never met Tess before the garage misses the middle of her story.** The tube, the roof and the
  raid each need the beat before them, so such a save goes straight to the Underline and on to the end without
  her, as 1.5 did.

## 1.5.0-rc1 (progression step)
- **Superseded** by 1.6.0-rc1 and then 1.7.0-rc1.
- **Levels 21–30, tiers 7–8 and the courier board are unbalanced guesses.** They are tested for correctness
  (unlocks, clock, pause, save/load, ratings, pay, ranks, failure, ambush tiers; Act IV uses tier 7 too), but the autoplay bot does not
  run courier jobs and nobody has played them. The clock lengths, the 40% ambush chance, the pay and how fast
  levels 20–30 come are first estimates.
- **The story ends at about level 18** (the bot; 14 before Act IV). That is enough for the first two of the new techniques
  (levels 16 and 17) and workbench tier 4 (level 18). The other four (levels 19 to 26) and tier 5 (level 24) are
  reached through side jobs, courier runs, Benny's ladder and New Game+.
- **One intermittent test check.** In one of seven opening-suite runs during this step, "the deck's PUNCH button
  lands a punch" failed; every later run passed, including the final one. Not diagnosed; it looks like a timing
  race in the test rather than in the game, but that is not proven.
- The new spin-kick, slide and uppercut animations exist only for Nico.

## Visual limitations (honest ceiling)
- All art comes from this project's own scripts: people are drawn by a generator, rooms are 3D sets photographed by Blender.
  - Hands, anatomy and cloth are simplified.
  - All fighters share one rig, and archetypes share attack animations.
  - Small lettering far back in the pictures is not always readable on a phone.
- `jump_punch` and the from-behind hit read weaker than the other animations.

## Minor issues
- Difficulty rises from the Neon Mile on for players who never buy food or manuals. Over all four acts a bot that never shops is
  knocked out 20 to 24 times, one that spends half its cash on food 6 to 9 times, and one on Relaxed 4 to 6 times (measured again
  for 1.9, since men walk round crates). Food, Dot's free plate and Relaxed difficulty are the intended relief.
- Permanent food bonuses are cheap relative to income (about $250 buys all of them). Whether that is a problem
  needs player evidence; see `docs/polish/ECONOMY_REVIEW.md`.
- The heavy's grab has no wind-up animation frames; it relies on a held pose, a lean and the purple tell.
- The audio mix has not been listened to by a human, and this container has no audio device. Since rc4, browser
  output is verified numerically by measuring Web Audio RMS. The new material sound layers on impacts are mixed
  quietly for that reason.
- Steam Cloud does not sync saves (the game is added as a non-Steam shortcut).
- Browser saves depend on the browser keeping site storage. Private windows do not persist. Use Export.
