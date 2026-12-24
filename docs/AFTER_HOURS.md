# AFTER HOURS: the binding plan

What Bellwether does in the evening when a story is over. Three things that can be played again and again, and a story that goes on between them: **Night Calls** (gangs flare up again, people ring Tess's radio show), **the Big Top** (a second fight ladder, in a circus tent on the pier), **Line 4 to the Sea** (the deep tunnels, a ride of doors and stops), and **a hundred lamps** that all of it lights. The player reads A HUNDRED LAMPS; "After Hours" is the title of a film and stays in documents and folder names.

**What goes before what**, when two places disagree:
1. this file;
2. the data in `game/data/after/*.json`: words, numbers and ids there are final (the design files were written earlier; dozens of texts were changed on purpose);
3. for places and pictures `docs/after_hours/6_art.md` section 2 and `7_names.md`;
4. the design files `docs/after_hours/1_calls.md`, `2_bigtop.md`, `3_line.md`, `4_story.md`, `5_systems.md`: how a thing is meant, move by move. Read the section of what you build completely; it is where the jokes, the timing and the reasons are;
5. `crit_canon.md`, `crit_engine.md`, `crit_player.md`: why something was changed.

Sizes are screen units: the screen is 640 x 360, a person is 48 tall, the walls stand on y 214 (interiors 196), people walk between y 218 and 344. 60 ticks are one second.

## 1. What is in which file

Everything of this plan is built. The code lies in `game/scripts/after/` (its `README.md` is the guide for whoever changes something; the header comment of every file says how it is used), the screens in `game/scripts/ui/`, the tests in `game/tests/after_<suite>_tests.gd`.

|File|What|Suite|
|-|-|-|
|`after.gd` `part.gd` `pay.gd` `night.gd` `whistle.gd`|the core: jobs that begin and end, what they pay, night in a street, the whistle that calls a friend|`unit saves packs`|
|`lamps.gd` `strings.gd` `city_lights.gd` `pennies.gd`; `ui/lamp_menu.gd lamp_city.gd`|the hundred lamps, the strings over the streets, the lights seen from the roof, 24 pennies; the lamp map|`lamps ui`|
|`prizes.gd`; `ui/prize_menu.gd`|tickets, hats, records, useful things|`prizes ui`|
|`piece.gd` `thing.gd`; `ui/result_sheet.gd card_board.gd job_hud.gd`|what a call and a stop have in common; what stands in a room and can be struck, used, pushed; sheet, cards, HUD|`unit ui`|
|`calls.gd` `call_board.gd` `call_twists.gd` `call_lamp.gd`|one call from tap to sheet, the board of cards, heat, what makes a street another one, the lamp that comes on|`calls board`|
|`call_kind.gd` `call_work.gd` `call_clear call_shutter call_paint call_chase call_duel .gd`, `words.gd` `stand.gd` `edge_mark.gd`|the base of all kinds and the five that are fights; the eight words that stay on the walls|`corner`|
|`call_dark call_walk call_carry call_haul .gd`, `lane_kind.gd` `armful.gd`|the four kinds in which something else counts than fists|`lanes`|
|`call_hat.gd` `hat_man.gd` `hat_<oq cm iy nm ul fr bw up>.gd` `hats.gd`|the eight men in hats, and what they do for him afterwards|`hats`|
|`call_odd.gd` `odd_base.gd` `odd_things.gd` `odd_<id>.gd` `odds.gd`|twelve odd calls and what each leaves behind in the city|`odd`|
|`bigtop.gd` `bt_show.gd` `bt_open.gd`; `ui/bt_board.gd`|the evening from curtain to sheet, the open ring, the posters|`bigtop evening`|
|`bt_applause.gd` `bt_rules.gd`; `ui/trick_sign.gd`|the house: applause, sign, gifts, stars; the rules of the evenings|`house`|
|`bt_guest.gd` `bt_duke bt_pikes bt_otto bt_jett bt_kowal bt_mae bt_birdie .gd`|the guests; who only looks in for one trick is the same guest with `visit` set|`guests guests2`|
|`bt_benny.gd` `bt_company.gd`|the last evening and the bow|`company`|
|`line.gd` `line_bag.gd` `line_doors.gd`; `ui/line_board.gd line_cards.gd`|the service: board, doors, bag, tube, cards, stations, saving, waking up in the landing|`service line`|
|`line_records.gd` `line_wishes.gd` `landing.gd` `stop_phone.gd`|twenty records and what they do, the stationmaster's wishes, the people and things of the landing, the telephone|`records`|
|`line_stop.gd` `line_things.gd` `line_props.gd` `stop_<check gate trunks lost tea dark box>.gd`|the base of all stops; the stops of the first sections and what they become after Opening Day|`stops`|
|`stop_<tide mail hush lastcall car express choir cake whale moles>.gd`|the stops further down|`stops2`|
|`core/punctual.gd` `guards.gd` `line_manners.gd` `boss_porter.gd` `boss_signals.gd` `stop_senior.gd` `stop_drill.gd` `line_platform.gd` `platform_<sx_salt sx_canal>.gd`; `data/after/inspectors.json`|the minute, the gang, the first two guardians, the platforms|`guards`|
|`arthur.gd` `kettle_floor.gd` `boss_crisp.gd` `boss_arthur.gd` `platform_<sx_kettle sx_sea>.gd`; `ui/line_flaps.gd`|the last two guardians, their rooms, the timetable drill|`arthur`|
|`story.gd`|beginnings, off the air, 25, 50 and 75 lamps, what people say, New Game+|`story evenings`|
|`callers.gd`|the drummer; the telephone in the winding house, what lies in each station, the hatch, Arthur, his bench, Ticket No. 1|`callers`|
|`opening.gd` `day_guest.gd` `train_nine.gd`; `ui/letter_card.gd sign_field.gd`|twelve letters, Opening Day, the reply, the roof, the wedding|`opening`|
|all of it|one player who plays on from a finished game, lamp by lamp; that every lamp, prize, record, wish and scene has a way and somebody who walks it; that everything with a word on the button answers to ACTION, and to a finger; that nobody is safe behind a crate|`play ways answers fingers round`|

**Whoever changes something:** the texts, numbers and ids live in the data files, one entry a line; the names of pictures, sounds, poses and hats are those of `7_names.md` and of section 3. Everything Nico can get stuck in is tested to end.

## 2. The core in short

- **A job.** `After.start(self)` (false = something else runs), then `run += 1; var r := run`, and behind every await `if not mine(r): return`. `await After.finish(self, res, ["next", ..])` pays, looks at the lamps, saves, shows `ResultSheet` and returns the word on the button; unless that word is in the list the job is over. `After.over(self)` ends it without a sheet. While a job runs `GameState.busy_evening` is true: no patrols, ambushes, parcels or room events.
- **A part** is a file named in `After.PARTS`; functions with the right name are found by themselves (`talk_<npc> use_<prop> enter(room) intro_<boss> beaten_<boss> errand_<kind> <event>`, list in `core/parts_host.gd`). A second file of a piece says whose book it shares: `func root() -> String: return "calls"`.
- **One gesture on one button:** `await gesture("ZIPPER", at, times, each)` (`part.gd`, also in every call and stop): the word stands on ACTION and nothing goes on until a thumb does it, whichever button it takes.
- **Photographs in tests:** `await snap("name")` keeps a picture of that moment when the suite runs in a window with `SNAP=<folder>`; in an ordinary run it does nothing.
- **Music:** `plays()` of the running job names the song for every room it goes through (`""` = the room's own, `"none"` = silence).
- **Knocked out.** `knocked_out(room) -> true`, its own sheet, `get_up(room)`; the next try is started with `call_deferred`, never inside.
- **After a job the street is clean**: `Room.at_rest()` takes away arena, closed exits, rules, offers, things, darkness. The test helper `tidy()` checks it.
- **Foes:** `Pay.foes(floor, heat)` gives tier and factors; `beat()` in `part.gd` and `put()`/`send()` in `piece.gd` never let a fight hang (after 20 s without a blow they walk in again, after a minute the furthest goes home).
- **Pay:** `Pay.xp(minutes, heat, share)`: a minute is worth 5 percent of a bar, +15 percent per step of heat; foes themselves bring what they always bring. `Pay.cash`, `Pay.tickets` likewise.
- **Night:** `Night.begin()` before the room is loaded, `Night.fall(room)` in `dress()`; both undone by `After.over` and the next `change_room`. The Canal Market has a painted night of its own.
- **Tools of the engine made for this** (all in use in `tests/after_unit_tests.gd`, look there for examples): `room.offer(id, word, label, at, act, reach)`: ACTION, PUNCH or KICK there does it, the tap field is on the button; `room.trick` and `room.nico_hit` signals; `token_cap`, `token_gate`, `dark_brawl`, `returns`, `carry_rect`/`carry_v`; `enemy.lose_heart(words)`, `enemy.hold`, `seek_spot`; `actor.wear_hat(id, size)`, `lose_hat()`, `LooseHat.fly()`; `player.always_run`, `gentle()` (weapon key `"gentle"`), `last_press`, `get_up()`; weapon key `"dizzy"`; `LaneHazard` (`strip`, `ring`, `look`, `cue`, `warning(pair)`); `CombatMarks.Zone`; `room.call_out(who, text)`, `call_from(at, text)`, `big_word()`; `hud.job` (`slip strip bells board3 lamp_plate`), `hud.set_timer`, `hud.set_bulbs`, `hud.hush`; `ResultSheet.ask`, `CardBoard.ask`; `room.vis.life.play(id, act, then)`, `take_still(name)`, `vis.show_state(name, on)`, `vis.mix(names, share, secs)`, `vis.rise(names, dy, secs)`, `vis.set_darkness(level, secs)`, `vis.set_mood(name, secs)`, `RoomVisuals.asked[room] = "mood"`; `Audio.loudspeaker(track, pitch)`, `Audio.music_at()`.
- **Things** that a script draws: `Node2D` with `SpriteLib.draw_thing(self, "<name>", frame, at)`; it returns false while the picture is missing: then draw a plain shape in its size, so that everything can be played and tested before the painters are done. `room.add_thing(node)`, `room.remove_thing(node)`.
- **The browser:** no `Polygon2D.color` changes (only `self_modulate`); sounds are unpacked on the main thread, so no loop is started in the middle of a fight that was not `prepare`d; at most **six** different fighter sheets in one room, eight on Opening Day; `Packs.need(room, true)` before a room of the line or the tent.
- **Buttons.** PUNCH alone wins, KICK alone wins, everywhere. ACTION is only quicker. No text asks for a button that a thumb cannot reach: everything that is tapped is at least 44 pt.
- **Relaxed** gets longer warnings and longer clocks: pairs `[normal, relaxed]` through `num()`/`n()`; a strip never warns less than 70 ticks, a ring never less than 48.

## 3. Names

**Flags** (ordinary ones; each is set BEFORE the first box of its scene): `calls_told` opens the calls (New Game+ tells it again), `lamp_list`, `bt_open`, `sx_lift` and `sx_mail_wait` (telephone), `sx_hatch`, `sx_day`, `nc_<place>_1/2/3`, `nc_word_<place>`, `nc_odd_<id>`, `bt_<n>a/b/c`, `ah_letter_<n>`, `ah_drum_on`, `sx_salt_open sx_canal_open sx_kettle_open sx_sea_open`, `sx_salt_seen ..`, `boss_boggs boss_reed boss_crisp boss_arthur`, `sx_through sx_lost5 sx_lost10 sx_asleep sx_records sx_late15 sx_depth6` (the lamps of the line). A flag with the head `nc_ bt_ sx_ ah_ lamp_ prize_` survives New Game+.

**Gates** `gate:calls gate:lamps gate:bigtop gate:line gate:prizes` (in `lamps.json`): whatever stands in a room of the main story asks the gate, not the flag.

**Conditions** added for this: `lamp:<id>`, `lamps>=n`, `calls>=n` (won), `evenings>=n`, `letters>=n`, `line:<key>>=n` (`GameState.after.line_ever`), `ah:key`, `ah:key>=n`, `ah:key==n` (`GameState.after.story`), `night`.

**The book** (`GameState.after`, kept by New Game+): `calls{..}` (keys in the header of `calls.gd`; the board adds `slot row_won hold cards last callers room shows service`), `bigtop{run{no from tries stars}, best{}, seen{}, bow}`, `line{on from sec stop seed hand took bag through rec hp bun heat wish used}` as in 3_line 5.3, `line_ever{services depth bag heat late lost[] heard[] labels asleep seen[]}`, `story{..}` (list in 4_story 2.1). Besides: `lamps{id: number}` (the order in which they came on), `flags{}` (those with the heads above), `purse{tickets ever}`, `prizes{}` (what he owns), `wear{nico tess biscuit}`, `brass{left turned given}` (the key: turns left, lamps lit by hand, whether he has got it), `stripes`, `seen` (how many lamps he has already seen come on in the map). Nothing else is written into the save.

**Rooms.** `sx_landing` 800, `sx_bore` 1920, `sx_salt` 1440, `sx_canal` 1600 (walk 234 to 328), `sx_kettle` 1440, `sx_sea` 1920, `bw_bigtop` 1280; all but the tent are walked from east to west. Their data, doors and look spots stand in `line.json` and `bigtop.json`. The pictures and what a script can ask of them:

|Room|Moods|States and stills (`show_state` / `take_still`)|For scripts|
|-|-|-|-|
|`sx_landing`|cold, `lit` from the first service|the open stations|`handcar` 8 frames, deck x 128 to 228; chair (466, 230); he wakes at x 604; mouth x 0 to 112|
|`sx_bore`|dry, `wet`, `deep` (asked for)|`sx_door1..3` (doors at x 1780, 1630, 1480; they rise), one lamp per lamp of the line, `bulbs`, `daily`|levers x 1270 1320 1370; tubes x 800 and 100; rails of the handcar y 258 and 300, x 60 to 1400|
|`sx_salt`|dark, `lit`|`hats`, `salt_nico`, `salt_tess`|four people of salt on the floor|
|`sx_canal`|one|`lit`, `mail_out`, `day`; `rope_red rope_amber rope_green`, `signal_red signal_amber signal_green`|mail car door x 730; cabin x 1000 to 1160|
|`sx_kettle`|one|`lit`, `one_stain`, `open1 open2 open3`|buckets (420,238) (660,326) (900,238) (1130,322); near track x 454 to 934; hatch x 214|
|`sx_sea`|shut, `open` from `sx_day`|layers `shutter1..7`, `sea_day_a/b sea_gold_a/b sea_night_a/b`, states `sun1..7`|telephone (440), Arthur (462, 232), lever (1096, 232), train door x 1240, windows x 520 to 1480 every 160, gong x 1000|
|`bw_bigtop`|house, `show` (asked for)|`string1..8`, `string8_1..3`; strips `crowd_w crowd_e an_tess an_walter an_benny an_drummer curtain front_heads`|Tess (790,232), piano (452,232), drums x 519, flap x 640, middle (640,281), main switch x 966|

Way out of every station: door x 200, tube x 128, mouth x 8 to 88. Arrivals: bore 1838, salt 1390, canal 1550, kettle 1396, sea 1880, landing 700. In the old rooms: telephone `ul_vault` (334, 224), wheel (224, 224), lift x 86; hatch `int_records` (440, 262); lid `bw_steps` x 585, bench x 520; tent door `bw_under` x 950; hat tree `bw_midway` (706, 224).

**Figures** (poses with their frames: `tools/art2/chars/README.md`, "The last hour"): `insp_brawler flanker blocker heavy weapon thrower`, `boggs reed crisp finch arthur arthur_hat frank georgina_coat`, couples `nico georgina` and the new `bow` of `nico tess`. **Portraits** `inspector boggs reed finch arthur crisp frank lost phone`. **Hats** `game/assets/sprites/hats/hats.json`; sizes for guests in `BtGuest.HATS`.

**Music** `line`, `timetable` (one minute on Arthur's board = 5.0 s; `int(Audio.music_at() / 5.0)`), `bigtop` and `bigtop_drums` (same length: start both together and fade between them), `late_piano`, `polka` (8 s, once). **Sounds**: loops `crowd_murmur_loop crowd_clap_loop handcar_loop water_low purr tunnel_radio`; once `crowd_ooh drum_roll`(3.2 s) `tuna_slap piano_run piano_drop spring gong_soft flap_board door_iron shutter_rise tube_whoosh ticket_punch salt_step icicle whale train_horn fingers beat_last meow tuba_blat`, and the older ones in `docs/assets/AUDIO_ASSETS.md`. Which one stands for which wish of the design files: `6_art.md` 13.4.

## 4. How the pieces meet

|Who|Calls|When|
|-|-|-|
|calls|`After.parts.story.due("int_records")`; if there is one and NEXT CALL or the board is wanted: bus to `int_records` at `x:226` (box "Bus is outside."), `await story.ah_visit(room)`, then the board opens; the card that was tapped stays chosen. Never two such moments within three calls|before the board|
|calls|`After.parts.story.line3()` → card LINE 3 without words; taken: `await After.on_event(room, id)` in `int_records`. While a step is due and nobody opens the board, the telephone in the shop rings (S2)|on the board|
|tent|`await After.parts.story.after_bout(room)` after EVERY main event and every open ring, before the house lights and the sheet's last word|won|
|line|`After.parts.story.letter_found()` when a sack is in the tube, at the mail car, and in the four other places; `service_over(result)`; `depth_reached(n)`: each only if the part has the function|as named|
|line|a station whose guardian stands there: seen flag, save, `await After.boss_intro(room, id, bosses)` (`intro_<id>` in `guards.gd`), fight, boss flag, open flag, tube, save, `await After.boss_defeated(room, id)` (`beaten_<id>`). What the story has to say afterwards comes from `callers.gd station_opened(room, station)`|first visit|
|stops|`line.watch` (`Punctual`), `line.who(count)`, `line.has_record(id)`, `line.crew()`, `line.strength()`|always|
|drawer of the lamp map|`lamp_way(lamp) -> {text, do, says}` in `calls.gd`, `bigtop.gd`, `line.gd`, `story.gd`|a dark lamp is tapped|

*Ways* (`lamp_way`): a lamp of the calls opens the board with that district's card first; a letter puts Nico 120 u before the person it is for (no fare, box "Bus is outside."); the tent and the line follow the next step and the drawer shows its words (`says`): without `bt_open` to `bw_carousel` x 1060 (while the pianist is missing to Tess, `oq_kettle` x 1030, then to the elevator in `up_lobby`, then to the carousel); without `quest:train4=done` or `ah:card` to `ul_station` x 500; with `ah:card` and without `ah:phone` to `ul_vault` x 380; only then `bw_bigtop`, `sx_landing`. Before the tent or Line 4 is found, their question mark on the map shows the same words and the same button. The lamp of an old job follows the step its job is at (`jobs`, `steps` in lamps.json; a step may be a list of places, `[room, x, "found", persist key]` or `[room, x, key of the quest's data, bit]`: the way leads to the first one not done, x -1 is the bus stop); before Tess has asked, a lamp of the calls leads to her; the ticket and the letter marked NOT YET lead to Officer Price, Tess or Arthur. The words shrink rather than run under a button.

## 5. Decisions that change the design files

1. **The first call** is `nc_oq_first`: it starts at once from the telephone scene, record 70 s, no boxes, once; the board opens for the first time after its sheet. Boards one to three of 1_calls 13.3 follow one place later.
2. **Before `lamp_list`** there is no lamp scene, no signature and no hat; wins only count. When Eli opens the list, what was earned is lit.
3. **The three lamps of a district:** `_1` two calls won there, `_2` its own call won (bells do not matter), `_3` its hat, signed by the man who wore it.
4. **Walter** has to be out of the lift (`quest:harold3=done`) before the first curtain; `ah_tent` says so; `bt_open` is set when he is.
5. **The first service** begins with `check`; `ah_salt_hello` and `ah_salt` play at the mouth of the tunnel in `sx_landing`; Salt Street keeps the "Hello?" with the echo, then Mr. Boggs.
6. **Words of the guardians** are `sx_boggs`, `sx_boggs_after` and so on in `line.json`; Arthur's are the story's. Arthur is late at 6:17/6:18 after the fight. Opening Day: letter 2 says due 5:14, out again 6:15; Georgina's bus is the 4:45; Abel says half past four.
7. **Nobody waves before "Nobody waved."** (`ah_open6`). The star in the tent is a pose, inspectors straighten their caps (`cap_fix`), Otis sounds the horn; only little Olly waves, and he is meant to.
8. Inspectors say **"young man", never "sir"**; the only "sir" of the line is in `ah_cap`.
9. **Nothing is given away early:** the bench reads PASSENGER No. 1 until `sx_sea_open` (the flags `boss_*` do not survive New Game+, so rooms ask for the station, not for its guardian); Kettle Street's name on the line board lies under brown paper until `sx_kettle_seen`; the lost courier comes only from then on.
10. **Roof and wedding** need `lamps>=100 & ah:drum>=8`; from 100 lamps on the drummer's steps wait for nothing.
11. **The drummer** plays with brushes, not sticks. The way out of the tent is `bw_under`.
12. **Tunnel telephones:** the `ah_tel` rows of the story first; `sx_phone` 4, 5, 7 join their pool.
13. **The mail:** THE MAIL is dealt from `ah:canal` on; the car gives the bag and letter 1; letters 2 to 11 come with THE MAIL, four of them from elsewhere (tea urn, a lost person's pocket, a senior, a sleeper's coat); letter 12 when eleven are delivered.
14. **The tent's picture** changes only twice in an evening: into `show` on black at the start, back to `house` after the last sheet. Between bouts and with AGAIN nothing is loaded; `set_darkness(.30)` and two follow lights do it. Odette is never in the crowd (she does not leave her house): Mrs. Lind sits on seat C at x 214 with a notebook.
15. **One cat**, the shop's orange one, called Funk. `nc_odd_cat` not in stage `underline`: `nc_odd_window` takes its place on board three.
16. **Names** as in the data: Gino the pizza man, Mr. Nyberg, Barney Weems, Elmer (ids stay as they are). Captain Holt is free and guards the Canal Market until ten.
17. **New Game+** keeps the book; nothing changes in the tent (`no_ng`); only `ah_calls` is told again, everything else waits for the second `act4_done`, then `ah_list_again`.

**Numbers and rules the critics changed** (the data has most of them):
- *Guests* stop at 80, 55 and 30 percent of their health until their own trick has been seen once more (`trick_at`, done in `BtGuest`). Button **ONLY THE GUEST** (evening 8: ONLY THE SECOND BOUT) once star a burns; it pays 16 percent. The ring saves at every pause (`book().run`); a poster that was left open offers GO ON: SECOND BOUT.
- *Open ring:* every round pays like one minute (5 percent, $15 rule, one ticket), every fifth like two, +15 percent per block of five; it ends at round 35.
- *Chase:* one hold per street, three streets, after the hold he is too quick (1.25) for the rest of that street; the last street is a dead end; bell A HOLD IN EVERY STREET. *Duel:* health 900 x clamp(1 + 0.05 (level - 18), 0.8, 1.6).
- *Carry:* only ACTION changes its meaning (set down, pick up); PUNCH and KICK are the same shove; GUARD guards as always.
- *Heat:* with all 24 lamps of the calls burning card 1 is the district with the highest best heat under 10, card 3 (the hot line, unless an odd call is due) the second highest. +1 for a call won, +2 on the hot line, -2 for a loss. Heat 6 brings nothing of its own.
- *Two bells with words* while he is at it; the twist stands on the card in the row of the crew's word.
- *BRENDA* the tuna (prize `tuna`) lies at the stop where every call begins; the brass *whistle* (prize `brass_whistle`) brings a friend for 40 s once per show, evening and service.
- *The line's coins:* the extra coins of the landlords' record, of CLEAR ROAD never add up, the highest counts. THROUGH +0.2 per station, 1.6 at most. After Opening Day odd sections have fare dodgers of two old gangs (no minute), even ones the DRILL with the inspectors and the full rule of the minute; platforms take turns the same way.
- *Certain things:* SOMEBODY LOST once per service while people are missing ("7 OF 10" on the sign); each rare door in the first service after its threshold; the whale's is 5.
- *The third door of a section* leads onto the platform of the next station when its kind has `"station": true` in `own.stops`: the room is loaded one stop earlier, the stop has `part_name` "P".
- *PEOPLE ASLEEP:* a worn yellow line runs at y 296 from s 30 to 590; whoever falls in front of it wakes nobody. A sleeper stirs for 40 ticks first. Lamp `sx_asleep` = five sleepers still asleep at the end (or LAST CALL without a wrong shoulder), three times in all; both signs take turns after Opening Day.
- *Arthur's drill:* after Opening Day he offers it to whoever speaks to him at his board, outside any service, with AGAIN; the wish `late` puts it on the platform for certain.

**Cut:** second hats at heat 6; twists `roofs payday fog`; the +4 percent row bonus; x1.25 for the hot line; form B of haul and shutter; company on the line; the notices of works; stops `clock` and `parcel`; seniors 7 to 12; waving from the star; rounds 36 to 40.

## 6. Night Calls

The frame (`calls.gd`): `take(id, heat)` → black, two boxes (`air`, later `again`), `Packs.need`, `Night.begin`, bus, `kind.dress(room)`, record, `await kind.play()`, HANDLED., `kind.after(won)`, sheet, next. `kind` has `row` (its line in `own.calls`, `own.hats`, `own.odd`), `heat`, `men`, `n(key)` (its numbers in `own.num.<kind>`), `tess(key)` (Tess's lines in `own.kinds.<kind>`), `care()` (its own bell), `counter()` (the words at the top), `share()`.
**Form** A the first two times a kind is won, then A and B in turn (`form()`), described kind by kind in 1_calls 6. **Tests:** `await ring(id, heat)`, `await brawl("punch", cond)`, `await press_sheet("go")`, `tidy()`.
**Between the files of the calls:** `row.twists` = the twists the board has dealt (`twist("rain")`), played by `call_twists.gd`; `warn(pair)` = a warning, shorter from heat 8 on; a foe's errand of the kind `"call"` (on the line `"stop"`) comes back to the kind itself: `errand(enemy, "done" or "broken", spot)`; `keeper` = who signs the lamp, if he stands there already (the man in the hat; otherwise the lamp scene brings somebody); `calls.gift("candle", 1)` = something for the next call (`xp` the stamped card, `candle` for a dark street; who uses it takes it with -1); `book().shows` = shows signed off so far (a service is given once per show).
The street tables (`own.streets`: `pools shelves windows breakers`) are screen units of the real rooms. The `street` twist of a district is a `LaneHazard` for both teams (1_calls 8.1). Friends come at heat 5 and with the whistle; they are allies (`Story.spawn_ally`), leave with their `out` line.
A call that goes through several streets: `room` is where the bus stops, the next streets come from its `path`/`route`; between two streets `if not await calls.go_on(room_id, spawn, r): return "lost"` (short black, `dress` again, the record plays on and its time stands still, whoever stayed behind is no longer counted). The street is closed: the kind itself sees that he has reached its end.

## 7. The Big Top

The frame (`bigtop.gd`): `raise(no, from, alone)` (from 0, 1 a bout, 2 the main event; alone = ONLY THE GUEST); states `curtain bout pause hello guest over`; `guests` (their heads), `fighting()`, `guest_out()`, `over_the_curb(who, side, stay)` (Nico and Otto fly into the tiers and come back), `hint_once("bt_hint_3")`. Bouts are rows of `own.evenings[n].bouts`.
The **house** is `show`, a `BtShow` (quiet, only keeps the books; `bt_applause.gd` extends it and replaces it as soon as it exists): `points sign knows(word) word(attack) warm(to) turn() answer(who) small(what) count(star) air(trigger) tick()`.
A **guest** is a `BtGuest`: `trick()` (waits with `await ticks(n)`, false = leave at once), `due()` (until the next one), `ready()`, `tap_out()`, `enter(r)` and `goodbye(r)` (through the curtain, hand and hat); numbers `tn(group, key)`.
A **rule** (`own.evenings[n].rules`: `returns curb above lamps barrels turns`; `echo` is Mae herself) is a class in `bt_rules.gd` (`BtRule`: `begin() tick() end() resting`); `tent.set_rules([..])`, `tent.rule("curb")`; it lives for the whole evening and rests during a guest who brings the same trick along.
**Evening 8** has a `BtCompany` beside it: `begin() opening(r) bout(i) tick() main_event(r) ours() fallen() bow(r) leave()`.
**Stars**: a = won, b and c = `[what is counted, how many]`; a star counts within one evening (the counters of finished bouts are kept through AGAIN); it is written down (`bt_<n>b`) the moment it is reached.
**Tests:** `await curtain_up(no, from)`, then `t.show.told` holds everything the house was told.

## 8. Line 4 to the Sea

The frame (`line.gd`): `play_stop(id, {sec, heat, part|room})` runs one stop and emits `stopped(worth)`. the service runs round it: `record > doors > stop > doors > stop > doors > stop > platform > cards`, dealt from a saved seed (3_line 5, 5.1), saved at every hand of doors, on entering a station, after a platform, after the tube. `own.stops[id]` has `sign kind coins under from after rare req part station icon say day`; `day` = what changes after `sx_day`.
A **stop** (`LineStop`): `setup()`, `play()` -> what it was worth (`coins letter found asleep right unseen left secs road bun party ahead`: header of `line_stop.gd`; the service writes it into bag and book), `tick()`, `clear()`; `at(s, y)` with s from 600 (east, where he comes in) to 0; `ids(count)`, `fight(ids, opts)`, `crew()`, `shout(e, key)`, `n(key)`, `air(text)`. Every stop ends by itself. What it may ask the service: `line.day()`, `line.dodging()` (odd sections after `sx_day`: `ids()` then gives people of two old gangs, who ask and buy their tickets by themselves), `line.letter_in(id)`, `line.lost_next()`, `line.has_record(id)`, `line.wear(who, hat)`.
**Records** are `line.records` (`LineRecords`): `await choose("start"|"phone")`, `has(id)`, `spent`; the service calls `begin_stop tick end_stop end_service knocked_out`.
**The minute** (`Punctual`, 3_line 7.2) is the one trick of the gang: 240 ticks round, a window of 50, three at once; the keeper on the floor = 300 ticks without time; nobody touches a man who is down.
**A platform** is `line_platform.gd` (`LinePlatform extends LineStop`, played by `line.play_platform(room, kind, {sec, heat})`): `kind` is `rush` (two waves), `dodgers` and `drill` (the same after `sx_day`, in turns), `quiet`, `guardian` (first visit: `line.station_seen`, `After.boss_intro`, the fight, `line.station_open`) or `guard` (again, 60 percent). A script `platform_<room>.gd` extends it with the rule of that room (`rule_on rule_tick rule_off`, `work(e, i)`, `quiet()`): icicles, red means stop, stains, the timetable; the rule also holds in the guardian's fight. The tube, saving and `After.boss_defeated` come after it and are L1's. Arthur is no boss: `platform_sx_sea.gd` overrides `guardian()`. On the first visit the platform plays the story's scene of its station before the guardian's own words (`FIRST`: `ah_salt_echo ah_kettle ah_arthur`); after the fight the service asks `beaten_<id>` and then `After.parts.callers.station_opened(room, station)`, which plays `ah_arthur_after`; the mail car is the story's look spot (`use_sx_mailcar`); `ah_salt` at the mouth of the tunnel is asked by the service before the very first ride.
**The gang** is a row of `data/after/inspectors.json` (`as` = what its kinds do differently from the usual archetypes, `says`), and so are Boggs, Reed and Crisp, each with the path of its head (`brain`); rows are meant for tier 6.
**Company and works are cut**, wishes stay (`own.wishes`).
**Tests:** `await stop_at(id, {..})`, `l.stopped`.

## 9. The story

`story.gd`: `due(room_id)`, `ah_visit(room)` (event in every room of the list, one scene per visit), `after_bout(room)`, `line3()`, `letter(key, no)`, `set_letter(key, no)`, `next_letter()`; counters `home opened since4 since8` count by themselves. A scene is a function of its name in `story.gd`, `callers.gd` or `opening.gd` (all three write into `book()` = `after.story`); staging in 4_story 3 to 9, move by move; words in `story.json`. Stretches without words longer than 8 s carry `Things.Skipper` (as in Act IV). Opening Day is saved at each of its six steps (`book().day`).
People who only fill a platform are painted rows; they speak with `room.call_from(at, text)`. At most eight live sheets on Opening Day: Nico, Tess, Georgina, Arthur, Price, Mara, Eli, Otis.

## 10. Tests, and what "finished" means

- One suite for each piece, `tests/after_<suite>_tests.gd/.tscn` (table in section 1), built on `after_base.gd`, in parts of at most a minute or two that run side by side; `after_play_tests` plays all of it in one piece.
- For every kind, stop, guest and hat: PUNCH alone wins, KICK alone wins, standing still ends (it is lost, or over), knocked out in the middle leaves the street clean, giving up as well; no script error, nothing left behind (`tidy`).
- Every scene: played once with all boxes, once skipped at the first box; the book and the flags are the same afterwards.
- A photograph of the moment that matters, looked at.
- `tests/unit_tests` stays at zero failures.

## 11. The web version

`later4.pck` holds the seven new rooms, the district `sea_line`, the six inspectors, `boggs reed finch` (sheets and portraits) and the music `line timetable bigtop bigtop_drums`; it is fetched from stage `a4_tower` on and needed by `change_room` into those rooms. Whoever can be met outside them (`arthur crisp frank georgina_coat`, their portraits, `late_piano polka`, the single things) lies in `later3.pck`, together with the hats, the strings of lights, the lamp map and the letters. Every room needs it as soon as `calls_told` or `act4_done` holds and in every New Game+ (condition `ng`), where hats and strings are there from the first minute. The telephone rings in the third act of a first game already (`underline`), so that file is fetched from `neon` on. Sounds, icons and words stay in `index.pck`. The entries are `PACKS` in `tools/export_web.py`; `after_packs_tests` plays with the file missing, and `tidy()` in `tests/after_base.gd` names whatever is asked for too early.
