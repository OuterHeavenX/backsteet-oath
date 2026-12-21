# Known Issues & Limitations (1.7.2-rc1)

No known blocker or major bugs remain in the main campaign or on the tested platforms. The automated campaign
run and every test suite pass on this build (see `docs/polish/VALIDATION_REPORT.md`).

## Release gates still open
- **Human playtest not performed.** Nobody has played 1.7.2-rc1, or any version, start to finish. A five-person
  first-time test is prepared in `docs/polish/PLAYTEST_KIT.md`. Campaign length for a person is unknown: the bot
  takes 47 to 52 in-game minutes without shopping (it was 56 in 1.3; this pass removed some repeated street
  fights on purpose). This is the reason for the `-rc` label.
- **The 1.4 design changes are hypotheses.** The closer fight camera, the tips, the attack tells, Kowal's lights
  and the Storage Floor run are tested for correctness, not for whether people understand or enjoy them. See
  `docs/polish/FOLLOW_UPS.md`.
- **No GPU performance measurement yet.** Every number so far comes from a GPU-less machine using software
  rendering (see `docs/polish/PERF_REPORT.md`). Players can report real numbers with Settings → Show FPS or from
  the run summary card. *Effects: Reduced* and *Colour grade & bloom: Off* are the fallbacks for slow devices.
- **The new bloom pass is unproven on real GPU drivers.** It was only seen on two software renderers. If streets
  look wrong with Settings → Colour grade & bloom on, turn it off and report the device.
- **Audio has not been listened to.** This includes the three new attack cues, which are only known to be
  numerically different from each other.
- **Not tested on physical devices:** Steam Deck hardware, iPhone/Safari, Android phones and real gamepads. Desktop
  Chromium (software WebGL) and touch emulation were tested; real devices may behave differently.
- **Windows build** is exported but was not launched (no Windows machine available).
- **The new phone touch layout has only been tested in emulation** (Playwright touch on Pixel 7, iPhone 14 and
  iPad Pro 11 screen sizes). Thumb comfort on a real phone is unknown; *Settings → Touch layout → Over the street*
  brings back the previous layout.
- **itch.io not updated by this build.** 1.7.2-rc1 is on `main`. The zips on the `release-builds` branch and the web
  build at https://outerheavenx.github.io/backsteet-oath/ (GitHub Pages, served from that branch) are still
  1.7.1-rc1. The itch.io page holds whatever was last uploaded by hand.
- **Menu drag-scrolling has only been tested in emulation.** A finger that starts on a card now scrolls the list
  (Chromium with emulated touch on Pixel 7 and iPad Pro 11 screen sizes). How it feels in Safari on a real iPad
  is unknown.

## 1.7.2-rc1 (buying inside the shop)
- **On `main`, not published.** The zips and the play link are still 1.7.1-rc1.
- **Only tried in emulation** (Chromium with emulated touch, iPad Pro 11 and iPhone 14 landscape). How the Buy
  button feels on a real iPad is not confirmed.
- **Plain dishes still buy on one tap.** A dish that can't be taken out is eaten as soon as its row is pressed,
  as before (it is refused, free, when it would do nothing). Only take-out dishes, the workbench and the refund ask.

## 1.7.1-rc1 (SKIP in the corner)
- **Published.** 1.7.1-rc1's zips are on the `release-builds` branch and its web build is playable at
  https://outerheavenx.github.io/backsteet-oath/. `main` has moved on to 1.7.2-rc1. The itch.io page has not been
  updated by this build.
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
- **Cold Cases only opens after the ending.** A player who stops at the credits never sees Price's cases.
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
  (unlocks, clock, pause, save/load, ratings, pay, ranks, failure, ambush tiers), but the autoplay bot does not
  run courier jobs and nobody has played them. The clock lengths, the 40% ambush chance, the pay and how fast
  levels 20–30 come are first estimates.
- **The story does not yet reach level 16**, where the first new technique unlocks (the bot ends the story at
  about level 14). Until the later roadmap steps add more story, the new techniques and workbench tiers 4–5 are
  reached through courier runs, Benny's ladder and New Game+.
- **One intermittent test check.** In one of seven opening-suite runs during this step, "the deck's PUNCH button
  lands a punch" failed; every later run passed, including the final one. Not diagnosed; it looks like a timing
  race in the test rather than in the game, but that is not proven.
- The new spin-kick, slide and uppercut animations exist only for Nico.

## Visual limitations (honest ceiling)
- All art is procedural vector illustration from this project's generators, not hand-painted.
  - Hands, anatomy and cloth are simplified.
  - All fighters share one rig, and archetypes share attack animations.
  - Distant skylines are flat silhouettes, and some floors are mild patterns.
- `jump_punch` and the from-behind hit read weaker than the other animations.
- Old Quarter skies are a cooler dusk (violet above an amber horizon) than the art-direction target's amber.
- The web download is 62.8 MB (74.5 MB in 1.3) after a lossless texture setting change; it is still large because
  of the 2× art. The Windows zip is 90.5 MB and no longer needs splitting for GitHub's 100 MB file limit.


## Minor issues
- Difficulty rises from the Neon Mile on for players who never buy food or manuals: a bot that never shops is
  knocked out 15 to 17 times, one that spends half its cash on food 4 times, and one on Relaxed 4 times. Food,
  Dot's free plate and Relaxed difficulty are the intended relief; enemy numbers were not changed.
- Permanent food bonuses are cheap relative to income (about $250 buys all of them). Whether that is a problem
  needs player evidence; see `docs/polish/ECONOMY_REVIEW.md`.
- The heavy's grab has no wind-up animation frames; it relies on a held pose, a lean and the purple tell.
- The audio mix has not been listened to by a human, and this container has no audio device. Since rc4, browser
  output is verified numerically by measuring Web Audio RMS. The new material sound layers on impacts are mixed
  quietly for that reason.
- Steam Cloud does not sync saves (the game is added as a non-Steam shortcut).
- Browser saves depend on the browser keeping site storage. Private windows do not persist. Use Export.
