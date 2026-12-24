# THE BIG TOP (loop B): eight evenings and an open ring

Ids `bt_*`. Sizes are game units, 60 ticks are one second, `[a, b]` means [normal, Relaxed]. W, E, C are the three ways into the ring: west gap x 356, east gap x 924, curtain (640, 222). "Trick", "sign", "BRAVO" are explained in 5. American spelling: it is a ring **curb**. The code is the piece `bigtop` of `After` (`scripts/after/bigtop.gd`, extends `AfterPart`). All JSON blocks together are its one file, `game/data/after/bigtop.json`: `rooms encounters attacks weapons lines bubbles looks short` are laid over the game's tables, everything else lies in `own`. Texts are in 11, data in 12.

## 1. The loop on one page

Under the pier stands the Strands' tent, folded since 1969 and patched with cloth from every street of the city. Eight evenings; each is two short bouts and a guest of honor in a silly hat. Everybody shakes hands afterwards, nobody stays lying.

- **One sentence of rule per evening.** The two bouts teach it, the guest plays it out with one trick he did not have the first time.
- **The house remembers his last two tricks.** A trick that is not on that sign feeds the applause, the same one again starves it. Full: BRAVO!, and something useful flies into the ring.
- **PUNCH alone or KICK alone wins every evening.** PUNCH and KICK together make three tricks, and three in turn are enough for every star that asks for BRAVOS.
- **The tenth bout.** Benny's ladder has nine. On the last evening, after all the guests, Benny himself comes through the curtain, and he only falls for what the house has not just seen: "Seen it." The rule from evening one is the exam of evening eight, and the teacher takes it.

|No.|Evening|Guest, hat|Rule card (one sentence)|Star b|Star c|Min.|
|-|-|-|-|-|-|-|
|1|OPENING NIGHT|Duke, a chef's hat|The house likes a change: three different tricks in turn, and it throws you something nice.|Four BRAVOS|Catch three pancakes|5|
|2|CATCH OF THE DAY|Rhea and Lou, yellow rain hats|What flies can fly back: PUNCH or KICK it out of the air.|Send the tuna back three times|Both sisters down within ten seconds|6|
|3|HEAVY, HEAVY|Otto, his bowler from when he was six|Whoever goes over the curb is out, so fight near the edge.|Seven men over the curb|Otto over the curb three times|6|
|4|FEET OFF THE GROUND|Jett, goggles and leather cap|Whatever comes down from above counts double.|Twelve hits from the air|Jett off the trapeze twice|5|
|5|LIGHTS OUT|Ruth Kowal, a nightcap|The house can't clap for what it can't see, so keep the lamps burning.|Three BRAVOS|Kowal digs and misses three times|6|
|6|THREE ROUNDS|Mae, two ostrich feathers|Whatever you do to Mae, she does to you next.|Mae copies seven different tricks|One whole round without going down|6|
|7|THE PIANO|Birdie, the tin crown of 1951|Catch it, hit it back, or get out of its way.|Five barrels back in one game|The piano never drops|6|
|8|NOBODY FIGHTS ALONE|everybody; last of all Benny, a towel|Take turns: a trick right after one of hers is always new.|Five times OURS|Three with one throw|8|

Star a is always "Win the evening". **A star is his the moment he earns it, even on an evening he loses.** The conditions `lamp:bt_1a` to `lamp:bt_8c` are 24 of the lamps.

## 2. Getting in

### 2.1 Conditions

|What|Condition|Where|
|-|-|-|
|Scene "Birdie found the tent" (story)|`act4_done & !bt_open`|event `bt_find`, `bw_carousel`, at x 960, `from_east`; Birdie stands at x 1010. It sets `bt_open`|
|If he never goes there|`act4_done & !bt_open`, three night calls answered since|between two calls Tess passes on one sentence from Birdie (story)|
|Four things that scene must say||a tent, folded since 1969; eight evenings; Benny is in; Tess gets a microphone|
|The tent stands, door `bigtop` open|`bt_open`|`bw_under`|
|Evening 1|`bt_open`|board|
|Evening *n*|`lamp:bt_<n-1>a`|board; earlier evenings stay open for ever|
|Open ring|`lamp:bt_8a`|board|

The ladder is **no** condition (2.4). New Game+ keeps the lamps and this piece's `book()` (`met`: evenings whose guest he has met, `open_best`, `bravos`); the flags `bt_open` and `bt_met` go with the old story, so in the new cycle the tent opens again after `act4_done`, with all its stars.

### 2.2 The tent on the beach (`bw_under`, state `bt_open`)

The wide opening under the beam MIND YOUR HEAD (x 770-1155) frames it: the only place on the beach with a free view, and dry above the weed line.

|x|What the patch shows|
|-|-|
|800-1030|the tent on the open sand behind the beam, y 118-212: red and cream stripes gone pink, lit from inside, eight patches (a Kettle Street awning, a noodle shop curtain, a work shirt, a neon-pink leatherette seat, a tarpaulin with a stenciled 6, burgundy cloth with brass buttons, a mole's blanket, a signal flag)|
|905-995|entrance, flaps tied back, BIG TOP in twenty bulbs y 128-142, **door `bigtop`** x 950, label "The Big Top"|
|840-885|the sandcastle stays; a card on a stick in front of it: THIS WAS HERE FIRST|
|1000-1030|ticket stool, a cigar box, a card PAY WHAT IT WAS WORTH. AFTERWARDS.|

*Moves:* the canvas breathes (4 frames), a queue of nine silhouettes shuffles behind the open flap (6 frames). *Changes to data:* crate at (900, 250) gets `hide_if: bt_open`; patrol `up1` (trigger x 900, in front of the door) gets `& !bt_open`. *On Seagate Steps:* a sandwich board x 356, y 222, `bt_open`: BIG TOP. DOWN THE STAIRS. MIND THE WEED.

*Quick way:* the lamp map's Big Top card has GO, as for night calls: `change_room("bw_bigtop", "x:1090")`.

### 2.3 First time inside

Event `bt_first`, at 0, `!bt_met`: Birdie at the board, three boxes (`bt_first`), then the board opens on evening 1.

### 2.4 What Benny says about the ladder

Benny has his shop here too ("Shop", "Chat", "Leave"): a new manual is a new trick for the sign. His first talk in the tent (`talk_benny`) is one of three; nothing is locked, nothing is taken away, the ladder stays as it is.

|`stats.ladder_best`|Lines|
|-|-|
|0|`bt_benny_none`: he never set foot on it|
|1 to 8|`bt_benny_part`: he stopped partway|
|`ladder_champion`|`bt_benny_champ`|

- On the board under his name: NICO VALE, COURIER, or with `ladder_champion` NICO VALE, CHAMPION OF BENNY'S LADDER.
- Mae in evening 6 has two greetings and two goodbyes (`bt_e6_hello`, `_new`). Beating her in the tent does **not** set `ladder_champion`: Benny says so in one box.

## 3. The room `bw_bigtop`, The Big Top, 1280

*First sight.* From outside it was a patched tent. Inside it is a whole evening: a red ring, a hundred and twenty people, a sky of bulbs.

District `boardwalk`, walk y 218-344, `fight_zoom` 1.0 (the whole ring fits the screen, on the iPad too). Entered from the east like everything on the pier. Exit `east` to `bw_under`, spawn `door:bigtop`; spawns `east` and `x:1090`, in front of the board.

|x|What stands there|
|-|-|
|0-56|canvas wall, a steamer trunk, label NOT THE ELEPHANT'S (look spot x 30)|
|60-316|west tiers, five rows, y 96-212, climbing to the left, about 50 people; on the riser ROW F. BRING A CUSHION.|
|318-342|west king pole, striped, up out of the picture; in front of it Benny's stool and bucket, x 330|
|346-548|bandstand on a podium, floor y 150, front y 212, board THE HIGH WATERS. REQUESTS: WALTZES ONLY.; upright piano x 372-432 with Walter, double bass x 470; behind on a riser x 492-546, y 118-160, out of the light: **the drum kit**, sticks on the stool|
|556-724|artists' curtain, crimson velvet, gold rope, y 92-214, the gap at x 640; above it STRAND'S in bulbs, y 74-90|
|736-904|commentators' podium, front y 212: Tess x 790 with headphones and a microphone, two telephones, lamp ON AIR x 756; an empty chair x 850 (evening 8: Harold in his box)|
|938-962|east king pole|
|964-1060|east tiers, about 25 people|
|1064-1186|the program board: eight posters, chalk lines (4, 9.4); look spot `bt_board` x 1124 (`use_bt_board`)|
|1196-1280|entrance flaps, night sea outside, sign EXIT. ALSO ENTRANCE.|

- **The ring:** arena x 344-936, star in the middle (640, 281), sawdust. The curb is red and cream blocks with gold stars, 12 u high: back arc y 206-218, front arc y 346-358 (foreground layer, below the lowest feet), closing round at x 320 and x 960, with a gap of 60 u at each end.
- *Above:* two trapeze platforms x 360 and x 920, y 36; two bars x 480 and x 800, y 64; card THE NET IS IN THE WASH. The canvas runs up to the crown (640, -40); eight strings of bulbs go up to it, string *n* burns with `lamp:bt_<n>a` (eight see-through strips).
- *Far:* behind curtain and band rows of heads in the dark, y 56-92, over the whole width.
- *Near:* fourteen heads of the front row, dark, y 352-372, x 350-930, two balloons.
- *To find in the painted crowd:* Dot with a thermos, Otis in his motorman's cap, Mr. Tuck bolt upright, Odette with a notebook, Pip with a flag GO NICO (the N backwards), Officer Price with peanuts, Mara and Eli on one coat, Otto's mother in row D.
- **Moods:** `house` (warm work light, people finding seats) and `show` (tiers dark, ring bright, colored cones). `show` adds `set_darkness(0.30)` and two follow lights, radius 84: warm white on Nico, the guest's color on the guest.
- *Moves:* tiers `crowd_w` (`sit` 2 frames, `clap` 4, `up` 4), `crowd_e` the same mirrored with six heads changed, `crowd_far` 2, `front_heads` 3, `an_tess` 8 (listen 2, talk 4, laugh 2), `an_walter` 6, `an_benny` 4, `an_drummer` 4 (story), curtain 3, bulbs.

**Figures.** Never more than six fighter sheets. So Tess at the desk and Walter at the piano are painted strips with talk spots in both moods; Benny is one on his stool in `show`. `bt_tess_up`, `bt_walter_up`, `bt_benny_up` hide them when a scene or a fight needs the real figure. Before the show two real figures stand here: Birdie at x 1046, y 240 in her top hat, and Benny at x 330, y 240 with his shop. With `show` she is gone and speaks from behind the curtain.

*Music:* `fair` in `house`, `bigtop` in `show`; with the story's flag `ah_drum_on` `bigtop_drums`, the same piece with a drummer. That somebody sits in is something one **hears**.

## 4. The board and the evening

### 4.1 Choosing

`use_bt_board` or `talk_birdie` opens the board. Posters 132 x 196 px side by side, four in the picture, swipe or left/right; it opens on the first evening that is not won. On a poster: number, portrait of the guest with his hat, title, three stars. Evenings that are not open hang rolled up: AFTER EVENING 3. The ninth poster is OPEN RING. Head line: BIG TOP, 11 OF 24 STARS.

A tap brings the poster to the front, 170 x 252, beside it the poster line, the rule card (size 14), the three stars with their sentences (earned ones filled), the pay, and two buttons: **RAISE THE CURTAIN** 220 x 44, BACK 100 x 44. While a parcel is under way (`Courier.active()`) Birdie answers RAISE THE CURTAIN with `bt_busy` and nothing starts.

### 4.2 How an evening runs

|Step|Ticks|What happens|
|-|-|-|
|curtain|60|`After.job` is this piece from here to the sheet; fade 20/20; Nico at (700, 296); what he holds goes to Benny (as in the ladder); full health; applause 20; exits locked: "Not in the middle of the act."|
|lights|40|mood `show`; Birdie from the curtain, `ring` line 0; drum roll (10)|
|card|180|`show_card(title, rule)`; any button ends it after 40|
|bout 1|about 45 s|`BOUT 1`, `FIGHT!`, 42 ticks each, bell; first group; the second group comes when one man of the first is left|
|pause|150|last man: applause +10; health +30 %; `ring` line 1 or 2|
|bout 2|about 60 s|the same|
|pause|150|health +30 %|
|guest|-|`ring` line 3, the curtain opens, hat on, his light on him. First time (*n* not in `book().met`) `hello`, 3 to 5 boxes, later only his bubble, the last row of his list in 11.3|
|main event|90 to 120 s|`boss_bar` at the bottom|
|goodbye|-|he falls, 70 ticks, gets up, puts the hat back on, they shake hands; first time `bye`|
|sheet|-|stars, BRAVOS, best run of blows, pay; buttons NEXT EVENING and STAY HERE (after evening 8: OPEN RING and STAY HERE)|

Whoever is out sits up after 60 ticks and walks to the nearer gap at 90 u/s, as a neutral, and is removed outside the curb.

### 4.3 Losing

`knocked_out` answers true and does the rest: the bell rings, the house says "ohh" and then claps (`crowd_gasp`, 40 ticks later `applause`). Tess: `bt_lost_air`. No defeat screen, no money, nothing lost. After 90 ticks one sheet: **NOT TONIGHT**, "The house clapped anyway.", two buttons: **AGAIN** (already chosen) and CALL IT A NIGHT.

- AGAIN: the lights blink once (30 ticks) and the bout in which he fell starts anew, full health, applause 20; star counters as they were when that bout began. From button to bell under two seconds.
- From the second try of the same bout a bag of peanuts lies on the star.
- From the third try Benny gives one sentence of advice for this evening (`bt_tips`).
- CALL IT A NIGHT: half the pay of the bouts he has won, lights up, he stands at the board. The pause menu's LEAVE THE RING is the same.
- Closing the browser: next time he stands in `bw_under` in front of the tent. Stars already earned are saved, the evening starts from its poster.

### 4.4 Pay

|What|XP, share of the bar|Cash|Fair tickets|
|-|-|-|-|
|Evening 1 to 7|30 % (bout 1: 6, bout 2: 8, guest: 16)|90 x (1 + level / 20)|6|
|Evening 8|40 % (8, 8, 24)|120 x (1 + level / 20)|8|
|A star for the first time|-|-|3|

Fighters of the bouts pay their own XP on top. Guests pay none by themselves (`xp 0, cash 0`): Birdie would be worth seven Dukes. Won again pays the same.

## 5. Applause

### 5.1 The sign: what the house remembers

A **trick** is one attack of his that lands on somebody, counted once at its first contact, however many it hits. Whiffs and blocked blows are nothing: no points, no place on the sign. The light punches that only lead somewhere (`punch_a`, `punch_b`, `kick_b`) count as nothing either: a string is judged by how it ends.

|Sign|Attack|Everybody can do it with|
|-|-|-|
|COMBO|`punch_c`|PUNCH, PUNCH, PUNCH|
|KICK|`kick`|KICK|
|ROUNDHOUSE|`kick_c`|PUNCH, KICK|
|FLYING FIST|`jump_punch`|JUMP, PUNCH|
|FLYING KICK|`jump_kick`|JUMP, KICK|
|RUNNING PUNCH|`run_punch`|run, PUNCH|
|DROPKICK|`dropkick`|run, KICK|
|THROW|`thrown_body`, every projectile of his that hits|ACTION, then PUNCH|
|PROP|every `swing_*`|any weapon in hand|

With Benny's manuals: FLURRY `punch_rapid`, SHOULDER `shoulder`, HEEL DROP `heel_drop`, RISING KICK `rising_kick`, SWEEP `spin_sweep`, COUNTER `guard_counter`, REVERSAL `reversal_throw`, THUNDER `slam_land`, TRIPLE `kick_triple`, SLIDE `slide_tackle`, HURRICANE `hurricane_kick`, GIANT SWING `giant_spin`, BACK BREAKER `back_breaker`, OATH BREAKER `oath_breaker`, DRAGON `dragon_uppercut`.

### 5.2 Points (0 to 100)

|What|Points|
|-|-|
|a trick that is not on the sign|+6|
|the older of the two on the sign|+2|
|the same as the last one; a second and every further time in a row|-3; -5|
|every man the trick puts on the floor|+1, from the second man on +4 each|
|the last man of a bout|+10|
|PERFECT guard (stays off the sign)|+6|
|a small answer to the evening's rule (6)|+8|
|the answer to a guest's own trick (8)|+20|
|he waves from the star (5.6)|+15|
|he is hit; he is floored|-2; -6|
|nobody has hit anybody for 300 ticks|-1 every 15 ticks, down to 20|

Never under 10: one bulb always burns. Start of an evening, of every try, and after every BRAVO: 20. **Once an evening, when he falls under a quarter of his health, the house stands up for him:** applause rises to 80 at once, so that his next good tricks bring the peanuts.

Reckoned with a model of 240 s of fighting, not yet played, a trick every 2.2 to 3 s and the usual bruises: PUNCH alone 0 BRAVOS, three tricks in turn 5 to 8, five tricks at random 3 to 5, two in turn 2 to 3. The stars ask for 4 (evening 1) and 3 (evening 5).

### 5.3 On the screen

- **Ten bulbs**, top center, y 25 (`hud.set_bulbs`, made to take a fraction): 10 points each.
- **The sign**, two plates of 86 x 13 under them, y 40: the older trick left (dim), the last one right (bright). A new trick pushes the plates to the left in 8 ticks. The same again shakes the right one, small word AGAIN? for 40 ticks. After a BRAVO both are empty.
- Under it, small, right of the sign: a flower for each BRAVO of the evening, up to eight.
- A star that moves on says so once: `PANCAKES 2/3`. A star that is earned: gold toast and `quest_complete`.
- Nothing else. Tess's words come from her desk in the room, not from the HUD (5.7).

### 5.4 The house

|Bulbs|Tiers|Sound|What it gives him|
|-|-|-|-|
|1 to 3|`sit`|murmur|-|
|4 to 7|`clap`|clapping in time|the house warns him (5.6)|
|8, 9|`clap` at 1.6 times the speed, dust on the curb|stamping|-|
|BRAVO|`up`, 240 ticks|`applause`, `crowd_cheer`|a gift|

### 5.5 BRAVO

At 100: big word `BRAVO!` at (640, 118), 60 ticks; the bulbs run down to 20 within 60 ticks; one gift. It flies out of the front row in 40 ticks and lands 46 u beside him on the side with fewer men, inside x 370-910, a small gold ring on the spot from the first tick. It never hits anybody, lies 720 ticks and blinks for the last 180.

**Under half health: always peanuts.** Otherwise in this order, from the top again after the last:

|Gift|What|Collected by|
|-|-|-|
|cream pies, two|throwable `cream_pie`: whoever gets one is dizzy, ACTION lifts him; a guest wipes his face for 75 ticks, wide open|ACTION|
|a mallet|`mallet`, durability 8 (if he holds something: the hat with coins instead)|ACTION|
|a hat with coins|$10 + level|walking over it|
|peanuts|+20 % health|walking over it|

### 5.6 Two small things that make it a show

- **BEHIND YOU!** From 4 bulbs on: when somebody behind his back within 90 u starts a move with 14 ticks of wind-up or more, the tiers on that side shout it (`call_from`), at most once in 300 ticks. A warm house is a pair of eyes in the back of his head.
- **The star.** Once per bout: stand on the star in the middle (radius 22 x 10) with nobody nearer than 60 u and press ACTION: he waves to the house (`cheer`, 70 ticks, no guard, any button ends it early). Undisturbed to the end: +15.

### 5.7 Tess at the microphone

`bt_say(trigger)`: a bubble from her desk, `call_from(Vector2(790, 150), text, 1.4 + 0.045 * letters)`, lamp ON AIR burning, strip `talk`. The desk is always in the picture. At most one line in 360 ticks, one waits, the more important one wins, each line once per evening. The first time an evening is played its own lines; in every repeat each trigger flips a coin between its own line and the pool. A trigger without a line of its own takes the pool. In evening 8 Harold sits in the chair and does it, always with his own lines; in the open ring it is Tess with the pool and the lines `round_5` to `round_40` as those rounds begin.

|Trigger|When|Rank|
|-|-|-|
|`low`|he falls under a quarter|9|
|`trick`, `answer`|the guest's trick for the first time; his first answer to it|8|
|`win`|the guest is down|8|
|`bravo`|first BRAVO|7|
|`floored`, `lap`|he is on the floor for the first time; over the curb|6|
|`down`, `combo`|first man down; ten blows landed without being hit|5|
|`throw`, `again`, `half`|first thing or man thrown that hits; same trick the third time in a row; guest at half|4|
|`open`, `wave`|after the first bell; he waves|3|
|special ones|`return out above lamp dark relit round drop rally clock turn ours queue pair benny`: first time each|7|

### 5.8 Fair with two buttons

|He uses|He gets|
|-|-|
|PUNCH only, or KICK only|every win, all eight evenings, and the stars that ask for a place or for good timing (1c, 2b, 2c, 3b, 3c, 5c, 6c, 7b, 7c; 6c for whoever steps out of her lane when she calls, or gives her nothing but KICKs, which do not throw him down when they come back); in evening 8 Tess's turns fill the bulbs even for him|
|PUNCH and KICK, standing|COMBO, KICK, ROUNDHOUSE in turn: always new, all BRAVO stars|
|also stick and JUMP|seven tricks without a single manual: also 6b|
|no ACTION at all|peanuts, coins and pancakes are collected by walking; pies and mallet are extras|

## 6. The rules of the evenings, exactly

|Key|No.|What the engine does|Small answer (+8)|
|-|-|-|-|
|-|1|only the applause|-|
|`returns`|2|A thrown thing of the other side that comes within 64 u in front of him, not more than 12 off his lane, turns round if he has pressed PUNCH or KICK in the last [14, 22] ticks: his team, speed x1.3, power x1.5, knocks down. Text RETURN!|each return|
|`curb`|3|A man knocked down within 34 u of x 344 or x 936 and flying outward goes over: arc of 34 ticks, the tiers catch him, `OUT!`, he counts as beaten whatever health he had. Nico too: he lands in row A, comes back after 60 ticks, no damage, -6|each man over|
|`above`|4|Twice the damage and twice the points for `jump_punch jump_kick heel_drop slam_land dropkick`. Two trampolines, (470, 300) and (810, 262), radius 24 x 11: whoever jumps there goes 1.6 times as high|-|
|`lamps`|5|Four work lamps, x 400, 540, 740, 880, y 226; darkness 0.30 and 0.08 more for every dark lamp. Points of tricks times 0 with no lamp lit, 0.5 with one, 1 with two and more. ACTION or any blow lights a lamp again. In the bouts one mole at a time has the errand `snuff` (40 ticks at the lamp, one hit stops him), a new one 300 ticks after the last|each lamp lit again|
|`echo`|6|only the guest (8.7)|each echo that does not hit him|
|`barrels`|7|In the bouts a barrel rolls out of the curtain every 480 ticks along his lane, strip 28 deep, warning [70, 95], 160 u/s. JUMP, step aside, GUARD catches it, PUNCH or KICK in time knocks it back; it floors everybody it meets|each barrel back|
|`turns`|8|After every hit by Tess the next trick of his within 180 ticks counts as new, whatever is on the sign, and the right plate reads TESS. Each of her hits +3. BRAVO is OURS! (8.9)|-|

Each rule has one hint of at most 64 letters at its first use (`bt_hint_*`).

## 7. The bouts

Tier T = `clampi(2 + (level - 6) / 4, 7, 8)`. First group, then second group. Men of one group come 30 ticks apart. At most five at once, two attack at a time ([2, 1]).

|No.|Bout 1|Bout 2|
|-|-|-|
|1|dogs: brawler W, brawler E, flanker C, brawler C|brawler W, brawler E, flanker C; then thrower W, thrower E|
|2|rats: thrower W, thrower E, brawler C, brawler C|flanker W, flanker E, brawler C; then thrower W, thrower E|
|3|yard: brawler W, brawler E, brawler C, brawler C|blocker W, blocker E, heavy C; then brawler W, brawler E|
|4|saints: flanker W, flanker E, flanker C, flanker C|flanker W, flanker E, weapon C; then weapon W, flanker E|
|5|moles: brawler W, brawler E, brawler C, weapon C|heavy C, weapon W, brawler E; then brawler C, brawler C|
|6|Tully (`dogs_brawler`) W, Brick (`dogs_blocker`) E, health x1.8|Tully W, Brick E, x1.2; then Little Ed (`strands_heavy`) C, x1.3|
|7|strands: brawler W, brawler E, flanker C, brawler C, with barrels|Little Ed C, flanker W, flanker E; then brawler W, brawler E, with barrels|
|8|one of each: `dogs_brawler` W, `rats_flanker` E, `yard_blocker` C, `moles_weapon` C|Mr. Tuck (`tuck`, umbrella, x1.6) and four `desk_brawler` in one line from C; three cream pies lie at x 420, 640, 860, y 336|

Star 3b counts both bouts (nine men). Star 8c: one throw, hit on by Tess's bat or not, that floors three or more; the line of bout 2 is made for it.

## 8. The guests

### 8.1 For all

- One brain each, `bt_guest.gd` (extends `Act4Boss`) as base: hat, bubble, trick clock, tap-out. A guest never dies: `min_hp 1`, then the goodbye.
- Health = table x `clampf(1 + 0.05 * (level - 18), 0.8, 1.6)`, power = table x `clampf(1 + 0.03 * (level - 18), 0.9, 1.36)`. New Game+ changes neither in the tent (spawn option `no_ng`): this is where one comes to play.
- His old moves are the lists of `Boss.MOVESETS`. "Old" below: which values of `tuning.ngplus` he uses from the start.
- **His own trick** has a clock: first time after 360 to 600 ticks, then regularly; only when both stand; the word in capitals comes first. Every trick can be answered without GUARD and without a manual.

|Guest|Health|Def|Power|Speed|Hat|Old|New|
|-|-|-|-|-|-|-|-|
|Duke|1150|12|2.0|78|`chef`; a string of sausages instead of the chain|whistles at 75, 50, 25 %|the pancake|
|Rhea|640|12|2.0|82|`rain`|-|the tuna|
|Lou|560|12|2.0|94|`rain`|-|the tuna|
|Otto|1250|12|2.1|52|`bowler`|angry at 65 %|the bull|
|Jett|900|12|2.0|128|`goggles`|dodges 0.5|the trapeze|
|Kowal|1100|12|2.05|72|`nightcap`|puts out a lamp every 378 ticks, lamps from the start|the molehill|
|Mae|1150|12|2.05|84|`feathers`|-|the echo|
|Birdie|1250|12|2.05|70|`crown51`|barrels as in Act IV, five returns|the piano|
|Benny|520|12|1.9|86|a towel round his neck|-|"Seen it."|

### 8.2 Duke: the pancake (`bt_duke.gd`)

1. From tick 360, then every 1080: he stops, "ORDER UP!", throws the pancake up out of the picture (20 ticks).
2. A gold ring, 30 x 13, opens halfway between the two, at least 60 u from each, x 380-900, y 236-326; a second ring closes on it in [150, 190] ticks.
3. Duke walks there himself and stands in it. Flooring him or shoving him out is allowed and is the fun of it.
4. It lands. Nico in the ring (alone or with him): +10 % health, +20, "Mine!". Duke alone: he eats, 100 ticks, wide open, +5 % for him. Nobody: "Five-second rule!", he stands for 40 ticks.

He whistles for `dogs_brawler` and `dogs_thrower`; never more than two pups. Six pancakes in a normal fight, three make the star.

### 8.3 Rhea and Lou: the tuna (`bt_pikes.gd`, one brain, two bodies)

1. From tick 420, then every 780, while both stand: they run (220 u/s, cannot be hit) to x 380 and x 900 on Nico's lane. Lou holds a forty-pound tuna over her head: "FRESH FISH!" Strip over the whole ring, 28 deep, gold, [70, 95] ticks.
2. The tuna flies 18 u above the floor at 200 u/s to Rhea, who bats it back with the broom ("NEXT!"), 15 % faster each time, four crossings at most.
3. Step out, JUMP it, or PUNCH or KICK it in time (window [14, 22], as `returns`): it goes back into the sister who sent it. She is floored, 12 % of her health, +20.
4. It hits him: floored, 8 %.

With one sister down the other is faster (rule of the engine) and throws single fish. When the first one falls, `set_timer("10")` counts down: that is star 2c.

### 8.4 Otto: the bull (`bt_otto.gd`)

1. From tick 420, then every 720: he scrapes the sawdust. "COMING THROUGH!" A strip 30 deep from him to the curb behind Nico follows Nico's lane for [40, 60] ticks, then turns red for [40, 48].
2. Attack `otto_bull`: 270 u/s along the strip, through everybody, all the way to the curb.
3. He hit somebody: he stops at the curb and pants for 60 ticks. He hit nobody: over it, 40 ticks in the air, the tiers catch him, `OVERBOARD!`, 12 % of his health, +20. After 150 ticks he climbs back in with a sentence, 90 ticks wide open.

In place of his old `otto_charge`. Everything else of his is the old Otto. "Stand by the curb. Then don't."

### 8.5 Jett: the trapeze (`bt_jett.gd`)

1. From tick 480, then every 900: he flips to the pole that is farther from Nico, up the rope (30 ticks), takes the bar. "HEADS UP!"
2. Three passes. Each: strip 26 deep on Nico's lane over the whole ring, [80, 108] ticks, the last 30 red. Then he swings through in 90 ticks; height over the floor `26 + 60 * (2u - 1)^2`, u from 0 to 1. Whoever stands in the lane where he is low: floored, 8 %.
3. Any trick from the air (FLYING FIST, FLYING KICK, HEEL DROP) or a RISING KICK that meets him within 44 u and 40 in height takes him off the bar: "I MEANT to!", 150 ticks in the sawdust with stars round his goggles, 12 %, +20.
4. Not once hit: he lands in the middle and bows for 40 ticks.

### 8.6 Ruth Kowal: the molehill (`bt_kowal.gd`)

1. From tick 600, then every 780: "GOING DOWN!", 40 ticks of digging, gone. She cannot be hit.
2. A molehill runs after Nico at 95 u/s: `LaneHazard.ring`, 34 x 15, `warn [148, 196]`, `lock 48`, `follow` Nico, `act launch`, `share 0.10`.
3. She comes up. Hit: he flies, 10 %. Missed: she is stuck to the hips, "...Wrong floor.", 150 ticks, every blow counts and none knocks her over, +20.

Lamps as in the old fight (she walks to one and swings, a hit stops her). No reinforcements out of the dark: the dark costs applause, that is enough.

### 8.7 Mae: the echo (`bt_mae.gd`)

*The echo.* A trick of his has landed on her: the next time she is free she does the same. Bubble "YOURS! " and the name on the sign, [72, 95] ticks, then the move; for the last 36 of them she has made up her mind where it goes and no longer follows him. She starts a dash (`rook_dash`, `jett_dash`, `e_charge`) from 60 units, and crouches before a jump. If it does not hit him, +8 and she stands open for 30 ticks. At most one echo in 165 ticks; in between she boxes as before (`MOVESETS.mae`), but only what she calls out throws him down: her other blows shake him, and it takes five in a row to floor him, not three as elsewhere (her `rook_combo` alone has three) (this is what makes star 6c a matter of listening). He chooses what comes back: that is the whole trick of the evening.

|His|Hers|
|-|-|
|KICK; COMBO|`e_kick`; `rook_combo`|
|ROUNDHOUSE; PROP|`e_hook`; `e_heavy_punch`|
|FLYING FIST, FLYING KICK; HEEL DROP|`e_jump_kick`; `jett_flip`|
|RUNNING PUNCH; DROPKICK|`rook_dash`; `jett_dash`|
|SHOULDER, OATH BREAKER|`e_charge`|
|SWEEP, SLIDE; HURRICANE, GIANT SWING|`pike_sweep`; `duke_spin`|
|RISING KICK, DRAGON|`rook_uppercut`|
|TRIPLE, FLURRY|`jett_combo`|
|COUNTER; REVERSAL, THROW, BACK BREAKER|`e_counter`; `e_grab`|
|THUNDER|`otto_slam`|

*Rounds.* At two thirds and at one third of her health the bell rings. Both walk to their corners (x 372 and x 908), nobody can be hit, a stool comes out. Benny asks (`bt_corner`), three big answers: **Water** +25 % health; **Fresh wraps** damage +15 % until the next bell; **The whistle** applause starts at 60. Then the next round. The clock never decides anything. Star 6c: one of the three rounds without lying on the floor. As long as he does not have it, the game says when a round is spoiled (`progress.bt_6c_down`, `bt_6c_last`).

### 8.8 Birdie: the piano, and the pianist (`bt_birdie.gd`, extends `boss_birdie.gd`)

*Catch* as in Act IV, without pairs (Tess is at the microphone): a barrel every 420 ticks, warning 70, 150 u/s and 15 % faster each time. It takes **five** returns now; the fifth lands on her foot (14 %, she sits for 150 ticks).

*The piano*, at 66 % and at 33 % of her health, in place of `music`:
1. She walks to the bandstand (120 u/s, cannot be hit). "Walter! Hold on to something!" 50 ticks, and she has the upright over her head, Walter on it, **still playing**. Pose `hold`, strip `an_piano_up`, the music goes on 3 % lower.
2. She follows Nico at 46 u/s for at most 420 ticks. Her arms are full: she cannot do anything else.
3. A number hangs over the piano: 6. Every blow that lands takes one off (it does half its damage and does not move her). At 0: "There you go, Walter." She sets it down like a cake, +20, and leans on it for 180 ticks, wide open.
4. Too slow, or 60 ticks nearer than 40 u to him: she lets go. Ring 60 x 24 where he stands, 72 ticks, the last 48 red; BOOM: 13 %, launch. Star 7c is gone for this evening.
5. In both cases the piano rolls home by itself on its casters, Walter playing, 120 ticks.

### 8.9 Evening 8: the whole company, and Benny (`bt_company.gd`, `bt_benny.gd`)

Tess fights along: figure `tess`, bat, Birdie's top hat, mode `batter`, `strikes` every 110 ticks, 10 % of a man's health, 3 % of a guest's. Nobody attacks her. A thing he throws past her is a Double Play as in Act IV. Before the first bout: `bt_e8_desk`, Harold is wheeled to the microphone.

**OURS! instead of a gift.** At BRAVO she runs to him, a gold ring (radius 26) opens between them, at most 90 u from him, a second one closes on it in [90, 120] ticks. In the ring, PUNCH when they meet (window [22, 30]): both swing, everybody within 130 u is floored and loses 35 % of his health, a guest 14 % and 120 ticks. Missed: she does it alone, half of it, "...Mostly mine." Under half health peanuts come as well.

**The guests** come in pairs, each with 35 % of his health and with his own trick exactly once (the first at tick 240, the second at 660; Jett one pass, Birdie one barrel, Mae one echo). When both are down they get up, wave and leave through the curtain while the next two come out of it.

|Pair|Who|
|-|-|
|1|Rhea and Lou|
|2|Duke and Otto|
|3|Jett and Mae|
|4|Ruth Kowal and Birdie|

**Benny.** The ring is empty, Birdie says that was everybody. The curtain moves once more (`bt_benny_in`). Moves are the ones he sells: `e_charge` 3, `pike_sweep` 2, `rook_uppercut` 2, `e_cross` 2, `e_counter`.
- A trick that is on the sign when it reaches him: he turns it aside, no damage, "Seen it." A new one lands with full force, "That's new." Light punches count half. Tess's blows and OURS always count, and a trick right after one of hers is new: so PUNCH alone gets there too, in turns.
- At 15 % he lowers his hands. He is not knocked down.

**The one time he falls.** The first knockout of the main event is not a defeat. The house goes quiet. Tess stands over him with the bat, everybody keeps 80 u away, she gives him her hand: one bubble, `bt_e8_up`, 110 ticks. He gets up with 35 % health, applause at 100: OURS! at once. The second time 4.3 applies.

### 8.10 The bow (after Benny, `bt_bow`; no fight, 40 s)

|Step|What happens|
|-|-|
|1|`bt_benny_out`. Benny takes both of them by the wrist and holds their arms up. `applause`, tiers `up` and they stay up|
|2|Full light. The company comes out behind them as one painted frieze, hand in hand, hats on: Rhea, Lou, Duke, Otto, Jett, Mae, Ruth Kowal, Little Ed, Birdie, Walter (x 430-850, y 236). Benny steps back into it; Nico and Tess stand in front, (620, 292) and (660, 292)|
|3|Birdie: "BOW!" Nico does not know how, Tess gives him her hand (`hold_hand`)|
|4|Button TAKE A BOW. **Three times he presses ACTION**, three times all of them bow (48 ticks), each time louder; Harold comments. Without a press each goes by itself after 360 ticks|
|5|Flowers fly in. `bt_e8_bye`: the two of them, quietly, while it goes on|
|6|The eighth string of bulbs runs up to the crown. Sheet. OPEN RING hangs on the board|

Repeats: steps 1 to 4 with one bow, 12 s. The scene has SKIP.

## 9. The open ring

Ninth poster, `lamp:bt_8a`. One bout after the other, no cards, no goodbye. How far does he get?

### 9.1 How rounds are built

Five rounds are a block. A block belongs to an evening: its gang, its rule, its guest. So **every fifth round** the curtain opens for a guest, and after him everything is new: other people, another rule, another color of light, one step more heat.

|Rounds|A, B, C|Rule|Fifth round|
|-|-|-|-|
|1-5|dogs: brawler, flanker, thrower|-|Duke|
|6-10|rats: brawler, thrower, flanker|`returns`|Rhea and Lou|
|11-15|yard: brawler, blocker, heavy|`curb`|Otto|
|16-20|saints: flanker, weapon, brawler|`above`|Jett|
|21-25|moles: brawler, weapon, heavy|`lamps`|Ruth Kowal|
|26-30|Tully, Brick, Little Ed's cousins (`dogs_brawler`, `dogs_blocker`, `strands_heavy`)|none. Card: NO RULE. MAE INSISTS.|Mae, without corners|
|31-35|strands: brawler, flanker, heavy|`barrels`|Birdie, one piano|
|36-40|`dogs_brawler`, `rats_flanker`, `yard_blocker`|36 `returns`, 37 `curb`, 38 `above`, 39 `lamps`|Benny, `hello` line only|
|41 on|from the top||heat goes on|

|Round in the block|Who|
|-|-|
|1|A A B|
|2|A A B C|
|3|A B C C|
|4|A A B B C|
|5|the guest, 60 % of his health, his trick clock one third shorter, with A A|

From round 11 on the first two rounds of a block have one A more. Ways in: W, E, C, W, E.

### 9.2 Heat

Heat = number of blocks behind him (0, 1, 2 ..). Tier = `min(8, T + heat)`; every step beyond tier 8: +12 % health, +6 % power, for guests too. Pay +15 % per heat.

### 9.3 Between the rounds

100 ticks, health +12 %, the bulbs stay where they are. After every fifth round Benny asks one question with four big answers (`bt_corner_open`):

|Answer|Effect|
|-|-|
|Water, and on|health +60 %|
|Wraps, and on|damage +8 % for the rest of this run, adds up|
|Whistle, and on|after a BRAVO the bulbs stay at 40 instead of 20, second time 60|
|Take a bow|ends the run with everything he has earned|

### 9.4 Pay and record

- A round: XP 2.5 % of the bar, cash 8 x (1 + level / 20). A fifth round: double. One ticket for every second round. All of it x (1 + 0.15 x heat).
- **After every fifth round what he has is safe.** Knocked out: the safe part and half of the rest; no other loss.
- Kept: `book().open_best`, the last round he **won**. On the board in chalk, with four names to pass; each says one sentence when it happens (`bt_record`): LITTLE ED 4. PEPPER 9. MAE 26. BIRDIE, 1953: 31. THEN THEY RAN OUT OF SAILORS.
- Start: FROM ROUND 1, and from the second run on also FROM ROUND *n*, the first round of the block below his best one.
- The sheet: ROUND 14 in large figures, best, pay, AGAIN and STAY HERE.

## 10. Hooks for the story

|Hook|When|What stands ready|
|-|-|-|
|`bt_after(n)`|once per evening, first win, after the sheet, before the board or the control comes back; `await After.parts["story"].bt_after(n)`, if the piece has that function|mood `house`, everybody at his place|
|the drum roll|step "lights" of every evening: Birdie calls "Drum roll!"|no drummer: `bt_roll`, Birdie calls and Walter answers, one pair of lines each on evenings 1, 2, 3, the third pair on all later ones; from evening 2 on Walter plays the roll on the low notes. In evening 7 she calls from behind the curtain|
|`ah_drum_on`|set by the story|from then on the roll **comes**; `an_drummer` in the dark on the riser, only in `show`; `bigtop_drums` instead of `bigtop`; nobody in the ring says a word about it|
|he leaves|goodbye of every evening|the strip gets up 90 ticks before the house lights and is gone; the sticks lie crossed on the stool|
|`an_tess` `look`|free to use|two frames: she turns her head to the riser|
|moments that fit||after 3: a band needs a drummer. 4: the first roll. After 6. Before 8: her chair is free, Harold sits in it. After the bow, full light on everybody: the painted row of the company leaves room for one more person at its right end (x 852-884)|

## 11. Texts

Boxes and commentary are `["speaker", "emotion", "text"]`; the emotion of Tess and Harold in `air` picks the strip. Bubbles are `[who, text]` as in `bubbles` of the same file.

### 11.1 Posters

```json
{"own":{"posters":{
 "bt_1":["OPENING NIGHT","DUKE BRANNIGAN. WINDOWS BY DAY. PANCAKES BY NIGHT."],
 "bt_2":["CATCH OF THE DAY","THE PIKE SISTERS AND THEIR FLYING FISH. FRONT ROW, BRING A TOWEL."],
 "bt_3":["HEAVY, HEAVY","OTTO KRAGG. 280 POUNDS. THE CHAIRS ARE RATED FOR 240."],
 "bt_4":["FEET OFF THE GROUND","THE FLYING VANCE. HE ASKED US TO WRITE THAT."],
 "bt_5":["LIGHTS OUT","RUTH KOWAL. RETIRED. THIS IS NOT A COMEBACK."],
 "bt_6":["THREE ROUNDS","MAE OKAFOR. PLEASE DO NOT CALL IT A SHOW."],
 "bt_7":["THE PIANO","BIRDIE STRAND LIFTS A PIANO. AND THE PIANIST. AGAIN."],
 "bt_8":["NOBODY FIGHTS ALONE","VALE AND NAVARRO. EVERYBODY ELSE ALSO APPEARS."],
 "bt_open_ring":["OPEN RING","ONE BOUT AFTER THE OTHER. THE BELL DOES NOT GET TIRED."]},
"board":{"head":"BIG TOP","rolled":"AFTER EVENING {n}","go":"RAISE THE CURTAIN","back":"BACK","from_1":"FROM ROUND 1","from_n":"FROM ROUND {n}","ladder":"NO LADDER NEEDED. BENNY WILL MENTION IT."},
"stars":{
 "bt_a":"Win the evening",
 "bt_1b":"Four BRAVOS","bt_1c":"Catch three pancakes",
 "bt_2b":"Send the tuna back three times","bt_2c":"Both sisters down within ten seconds",
 "bt_3b":"Seven men over the curb","bt_3c":"Otto over the curb three times",
 "bt_4b":"Twelve hits from the air","bt_4c":"Jett off the trapeze twice",
 "bt_5b":"Three BRAVOS","bt_5c":"Kowal digs and misses three times",
 "bt_6b":"Mae copies seven different tricks","bt_6c":"One whole round without going down",
 "bt_7b":"Five barrels back in one game","bt_7c":"The piano never drops",
 "bt_8b":"Five times OURS","bt_8c":"Three with one throw"},
"sheet":{"won":"THE HOUSE STANDS","lost":"NOT TONIGHT","lost_sub":"The house clapped anyway.","again":"AGAIN","enough":"CALL IT A NIGHT","next":"NEXT EVENING","stay":"STAY HERE","bow":"TAKE A BOW","leave":"LEAVE THE RING","locked":"Not in the middle of the act."}}}
```

### 11.2 Boxes

```json
{"lines":{
 "bt_first":[
  ["birdie","happy","Eight evenings, son. I painted the posters myself. The spelling's mine too."],
  ["birdie","neutral","Two short bouts, then a guest of honor. You shake hands after. Nobody stays lying down in my tent."],
  ["birdie","happy","And keep them guessing! Show them the same trick twice and row C opens a book."]],
 "bt_benny_none":[
  ["benny","neutral","You never once set foot on my ladder, kid. And here you are in a tent with a curtain."],
  ["benny","happy","That's all right. The curtain's nicer. Ladder's still there when you want it. Nine bouts, no band, no popcorn."]],
 "bt_benny_part":[
  ["benny","neutral","You stopped partway up my ladder, kid. I keep a list. You're on it."],
  ["benny","happy","Do the tent first. Good for the footwork. Then come back and finish what you started."]],
 "bt_benny_champ":[
  ["benny","happy","Champion of my little ladder. Now try it with a piano and a hundred and twenty coats."],
  ["benny","neutral","Same rules. Nobody gets mean, and no crying. Well. Birdie cries. Let her."]],
 "bt_e1_hello":[
  ["duke","happy","Forty-three windows. All done. Dot moved me inside. I do the pancakes now."],
  ["nico","happy","And the hat?"],
  ["duke","neutral","The hat's the job, delivery boy. Nobody laughs at the hat."],
  ["tess","happy","(on the loudspeaker) The whole tent is laughing at the hat."]],
 "bt_e1_bye":[
  ["duke","happy","Uncle! UNCLE! You still hit like a garbage truck."],
  ["duke","neutral","Breakfast's at seven. Bring a fork. We're out of forks."],
  ["nico","happy","We?"],
  ["duke","happy","...Me and Dot. WE. Shut up."]],
 "bt_e2_hello":[
  ["lou","happy","Ooh, Rhea, look! He came to see US!"],
  ["rhea","neutral","He came to get hit with a fish. Same thing."],
  ["nico","surprised","Is that a tuna?"],
  ["lou","happy","Forty pounds. Her name's Brenda. Be nice."],
  ["rhea","neutral","You break her, you bought her."]],
 "bt_e2_bye":[
  ["lou","sad","Everything hurts. And everything smells like fish."],
  ["rhea","neutral","Everything always smells like fish, Lou."],
  ["lou","happy","We were GOOD, though. Did you hear them?"],
  ["rhea","happy","I heard them. Don't tell anybody I smiled."]],
 "bt_e3_hello":[
  ["otto","neutral","Twelve dollars an hour, same as my crew. Strand wanted me for free."],
  ["nico","happy","And the little hat?"],
  ["otto","neutral","My mother kept it. I was six. She's in row D, so hit me properly."]],
 "bt_e3_bye":[
  ["otto","sad","Hrrgh. That bench is going on the bill."],
  ["otto","neutral","Good bench, though. Didn't give an inch. I built it."],
  ["nico","happy","On time?"],
  ["otto","happy","Under budget."]],
 "bt_e4_hello":[
  ["jett","happy","Delivery Boy! Thirty feet up and nothing under me. Nana made me promise there's a net."],
  ["nico","neutral","Is there a net?"],
  ["jett","neutral","It's in the wash."],
  ["jett","happy","She's in the second row. So if I fall, I meant to."]],
 "bt_e4_bye":[
  ["jett","happy","Okay. OKAY. You can keep the ground. I never liked it."],
  ["jett","neutral","Nana wrote down everything I did wrong. Four pages. She numbered them."],
  ["nico","happy","What's number one?"],
  ["jett","sad","My shoes."]],
 "bt_e5_hello":[
  ["kowal","neutral","I was asleep, topsider. I'm retired. I go to bed at nine."],
  ["nico","neutral","So what are you doing here?"],
  ["kowal","angry","You put a band on my ceiling."],
  ["kowal","happy","Somebody in this tent is going to sleep tonight. Let's see who."]],
 "bt_e5_bye":[
  ["kowal","sad","Huh. Topsiders still hit back."],
  ["nico","happy","I thought you were retired."],
  ["kowal","neutral","From work, kid. Not from this."],
  ["kowal","happy","Same time next week. I'll set an alarm. I've never owned one."]],
 "bt_e6_hello":[
  ["mae","neutral","Don't look at the feathers. Birdie made me wear the feathers."],
  ["nico","neutral","What feathers?"],
  ["mae","happy","Good man. You beat me once. I went home and learned every trick you've got."]],
 "bt_e6_hello_new":[
  ["mae","neutral","Don't look at the feathers. Birdie made me wear the feathers."],
  ["mae","neutral","Nine bouts, Vale, and you never made it up to mine. So I came down."],
  ["nico","neutral","I was busy."],
  ["mae","happy","So was I. I learned every trick you've got."]],
 "bt_e6_bye":[
  ["mae","surprised","Twice. ...Okay. Twice isn't luck."],
  ["benny","happy","I've been saying that since Thursday."],
  ["mae","neutral","Can I take the feathers off now?"],
  ["benny","neutral","Birdie says after the bow."]],
 "bt_e6_bye_new":[
  ["mae","surprised","...Okay. Okay! Benny, does that count?"],
  ["benny","neutral","That's a tent. The ladder's a ladder. Nine bouts, from the bottom."],
  ["mae","happy","You heard the man. Come up and get the rest, champ."]],
 "bt_e7_hello":[
  ["birdie","neutral","1951, son. This ring. A piano, a pianist, and four sailors to catch me if I was wrong."],
  ["birdie","happy","Haven't lifted one since '69. My doctor says not to. He's in row C. Wave to him."],
  ["nico","surprised","You're not going to..."],
  ["walter","neutral","She always puts it back, sir. More or less where it was."]],
 "bt_e7_bye":[
  ["birdie","happy","THAT'S the stuff! Nineteen years folded, and the old back still goes up!"],
  ["birdie","neutral","Down's another matter. Give me your arm, son. Don't make a thing of it."],
  ["nico","tender","Signed for."],
  ["birdie","happy","One more evening. Bring her. Nobody closes a show alone."]],
 "bt_e8_desk":[
  ["tess","neutral","I'm in the ring tonight. I need somebody at the microphone who won't wander off."],
  ["harold","neutral","I AM FREE ALL EVENING."]],
 "bt_e8_hello":[
  ["birdie","happy","Tonight's guests of honor: ALL of them. I ran out of chairs."],
  ["nico","neutral","That's eight people."],
  ["tess","happy","I had them. Now we have them. Come on."]],
 "bt_benny_in":[
  ["birdie","happy","And that's everybody! ...Benny? Sit down, Benny. That was everybody."],
  ["benny","neutral","My ladder's got nine bouts, kid. I never told anybody who's tenth."],
  ["nico","surprised","...Benny."],
  ["benny","happy","You still drop that right hand. Show me something I haven't seen."]],
 "bt_benny_out":[
  ["benny","neutral","That's it. That's all I ever had. The rest of that was yours."],
  ["benny","sad","Nobody fights alone. I say it every Thursday."],
  ["benny","happy","Nice to see it from this close."]],
 "bt_bow":[
  ["birdie","happy","Well, don't stand there! BOW!"],
  ["nico","surprised","I don't know how."],
  ["tess","tender","Give me your hand. Now look like you meant to."]],
 "bt_e8_bye":[
  ["tess","tender","So that's what she heard. Every night, for ten years."],
  ["nico","tender","They're still standing. One more?"],
  ["tess","tender","One more. Then you carry the bat."]],
 "bt_open_first":[
  ["birdie","happy","No more posters, son. One bout after the other, till somebody sits down."],
  ["birdie","neutral","I got to thirty-one in '53. Then they ran out of sailors."]],
 "bt_corner":[["benny","neutral","Sit. Breathe. What do you need?"]],
 "bt_corner_open":[["benny","neutral","Five more behind you. Water, wraps, whistle, or a bow?"]],
 "bt_busy":[
  ["birdie","neutral","That's somebody's parcel under your arm, son. Deliver it first."],
  ["birdie","happy","This tent stood folded for nineteen years. It can wait for a parcel."]],
 "bt_tess_1":[
  ["tess","neutral","Birdie gave me headphones. They aren't plugged into anything. She says they make me look official."],
  ["nico","happy","They do."],
  ["tess","happy","Go and get hit, Vale. I need material."]],
 "bt_tess_2":[
  ["tess","happy","I've written down everything I said up here. Nineteen pages. Eleven are about your knees."],
  ["nico","surprised","What's wrong with my knees?"],
  ["tess","happy","Eleven pages, Vale."]],
 "bt_tess_3":[
  ["tess","neutral","You know what I hear through these? Nothing. Still not plugged in."],
  ["tess","tender","I just like it when you look up to see if I'm watching."],
  ["nico","tender","Are you?"],
  ["tess","tender","It's my job, Vale."]],
 "bt_walter_1":[
  ["walter","neutral","Requests, sir? Waltzes only. I could do you a march, but it would come out a waltz."],
  ["nico","happy","A waltz, then."],
  ["walter","happy","An excellent choice, sir. Everybody makes it."]],
 "bt_walter_2":[
  ["walter","neutral","People ask what it's like up there, sir. On the piano. When she lifts it."],
  ["nico","neutral","What's it like?"],
  ["walter","happy","Quiet, sir. Nobody requests anything."]],
 "bt_tips":[
  ["benny","neutral","Get in the gold ring before he does, kid. It's only a pancake."],
  ["benny","neutral","A fish goes straight, kid. So don't stand straight in front of it."],
  ["benny","neutral","Stand by the curb. Let him come. Then don't be there."],
  ["benny","neutral","When the line turns red, jump and kick. He comes to you."],
  ["benny","neutral","When the ring turns red, walk. She can't turn down there."],
  ["benny","neutral","Give her an easy one. She'll give you an easy one back."],
  ["benny","neutral","Her arms are full, kid. Six good ones and she puts it down."],
  ["benny","neutral","Wait for Tess. Then you. Then Tess. That's the whole secret."]]},
"own":{"answers":{
 "bt_corner":["Water: health +25%","Fresh wraps: hits +15%","The whistle: a warm house"],
 "bt_corner_open":["Water, and on","Wraps, and on","Whistle, and on","Take a bow"]}}}
```

### 11.3 Bubbles in the ring

`ring` = Birdie from the curtain: opening, bout 1, bout 2, guest. In evening 7 it is Little Ed, and Pepper for bout 2, in which he fights himself. `{trick}` is the name on the sign; Mae's brain puts it in. The greeting of a repeat is the last row of `bt_duke bt_pikes bt_otto bt_jett bt_kowal bt_mae bt_birdie bt_benny`. `who` is empty: a voice from the tiers.

```json
{"bubbles":{
 "bt_e1_ring":[["birdie","Ladies and gentlemen! Nineteen years folded, and only two moths!"],["birdie","In this ring: the Pups! Their mothers are in row B!"],["birdie","The Pups again! Row B has asked for a second look!"],["birdie","The Pancake Baron of Kettle Street! DUKE BRANNIGAN!"]],
 "bt_e2_ring":[["birdie","Ladies and gentlemen! Mind your hats and hold your noses!"],["birdie","Fresh off the boat: the Fishmongers!"],["birdie","More Fishmongers! They've got stock to clear!"],["birdie","From the Canal Market, and mostly legit: the PIKE SISTERS!"]],
 "bt_e3_ring":[["birdie","Ladies and gentlemen! Everybody on the left, lean right!"],["birdie","The day shift from the ironworks! They're on the clock!"],["birdie","And the night shift! Same clock!"],["birdie","Two hundred and eighty pounds of foreman! OTTO KRAGG!"]],
 "bt_e4_ring":[["birdie","Ladies and gentlemen! Look up! No, higher!"],["birdie","From the rooftops of the Neon Mile: Jett's instructors! All over twenty!"],["birdie","More instructors! They came in over the roof!"],["birdie","No net, no nerves and no barber! THE FLYING VANCE!"]],
 "bt_e5_ring":[["birdie","Ladies and gentlemen! Hold hands, it's about to get dark!"],["birdie","Up through the floor: the Moles! They'd like the lights off, please!"],["birdie","More Moles! Where one comes up, you get the set!"],["birdie","She told me not to shout. RUTH KOWAL!"]],
 "bt_e6_ring":[["birdie","Ladies and gentlemen! Tonight: sport. I was asked to say it like that."],["birdie","From Benny's own gym: Tully! And Brick! Be kind, they practiced!"],["birdie","Tully, Brick, and our very own Little Ed!"],["birdie","Six years at the top of Benny's ladder! IRON MAE OKAFOR!"]],
 "bt_e7_ring":[["strand_ed","Um. Ladies. And gentlemen. Auntie says I have to shout. SORRY!"],["strand_ed","It's the cousins. That's... that's us. Hello."],["pepper","Bout two. That's four dollars."],["strand_ed","This is my auntie. Please be careful. Of yourself, I mean. BIRDIE STRAND!"]],
 "bt_e8_ring":[["birdie","Ladies and gentlemen! Last night of the season, and they sent us TWO!"],["birdie","One of everybody who was still in the street!"],["birdie","The Front Desk has applied for a job! Form a line!"],["birdie","And now: whoever is left!"]],
 "bt_roll":[["birdie","Drum roll!"],["walter","We haven't got one, Miss Strand."],["birdie","Drum roll!"],["walter","I could do it on the low notes."],["birdie","Drum... Walter. The low notes."],["walter","The low notes, Miss Strand."]],
 "bt_duke":[["duke","ORDER UP!"],["nico","Mine!"],["duke","Mmf. Needs salt."],["duke","Five-second rule!"],["duke","Kitchen's open, delivery boy!"]],
 "bt_pikes":[["lou","FRESH FISH!"],["rhea","NEXT!"],["nico","Return to sender!"],["lou","BRENDA! How could you!"],["rhea","...That's coming off the price."],["rhea","Back again? No refunds."]],
 "bt_otto":[["otto","COMING THROUGH!"],["otto","That's overtime."],["otto","That's DOUBLE time."],["otto","I'm calling the union."],["otto","Clock in, kid."]],
 "bt_jett":[["jett","HEADS UP!"],["jett","I MEANT to!"],["jett","Thank you! Thank you!"],["jett","Up here, Delivery Boy!"]],
 "bt_kowal":[["kowal","GOING DOWN!"],["kowal","...Wrong floor."],["kowal","Lights out, topsider!"],["kowal","It's past nine, topsider."]],
 "bt_mae":[["mae","YOURS! {trick}!"],["benny","Small sips."],["benny","Tight enough? Good."],["benny","I'll wake up row F."],["mae","Show me something I can steal."]],
 "bt_gym":[["Tully","Remember me?"],["Brick","Nobody walks around MY back tonight."],["Little Ed","Sorry in advance."],["Little Ed","That was a good one. Thank you."]],
 "bt_birdie":[["birdie","Walter! Hold on to something!"],["walter","I'm holding on to B flat, Miss Strand."],["birdie","There you go, Walter."],["walter","Nicely placed, Miss Strand."],["walter","That was the wrong note, Miss Strand. All of them."],["birdie","Got your hands warm, son?"]],
 "bt_tuck":[["tuck","One at a time, gentlemen. After you, sir. And madam."]],
 "bt_pairs":[["rhea","Fish first."],["lou","LADIES first!"],["duke","Order up!"],["otto","Shift change."],["jett","Dibs on the air!"],["mae","Show me something new."],["kowal","This is past my bedtime."],["birdie","CATCH, the both of you!"]],
 "bt_benny":[["benny","Seen it."],["benny","I taught you that."],["benny","That's Tuesday's lesson."],["benny","That's new."],["benny","Ha! Who showed you THAT?"],["benny","That's cheating. Good."],["benny","Tenth bout, kid."]],
 "bt_e8_up":[["tess","Take your time. I've waited longer."]],
 "bt_ours":[["tess","OURS!"],["tess","...Mostly mine."]],
 "bt_house":[["","BEHIND YOU!"],["","We saw that one!"],["","Get up, delivery boy!"],["","Here, kid! Catch!"],["","Ooooh!"]],
 "bt_lost_peanuts":[["birdie","Row A sent peanuts, son."]],
 "bt_record":[["strand_ed","Oh, good. That was a lot of pressure."],["pepper","That record was for sale, you know."],["mae","Fine. Thursday."],["birdie","Thirty-one sailors, son. And they were BIG sailors."]]}}
```

### 11.4 At the microphone

Tess in 1 to 7, Harold in 8. Triggers: 5.7. At most 100 letters, so that the bubble stays small.

```json
{"own":{"air":{
 "bt_e1":{
  "open":["tess","happy","Good evening, Bellwether. We're live from a tent. It smells like 1969 in here."],
  "down":["tess","happy","First one's down. He's waving at his mother. His mother is pointing at the floor."],
  "again":["tess","neutral","Same trick three times. Row C has started reading the program."],
  "bravo":["tess","happy","Full house! Duck, Vale. When they like you in here, they throw things."],
  "combo":["tess","surprised","Ten in a row. This man cannot fold a towel. I've checked."],
  "throw":["tess","neutral","He threw it. Delivered it, I should say. It's a habit."],
  "trick":["tess","surprised","Pancake in the air! I repeat, we have a pancake in the air!"],
  "answer":["tess","happy","He CAUGHT it! No plate, no fork, no shame."],
  "low":["tess","neutral","He's wobbling. If you like him, make a noise. ...Okay. Wow. That was a noise."],
  "win":["tess","happy","That's it! Duke Brannigan is flat as a... no. I have standards. He's down."]},
 "bt_e2":{
  "open":["tess","neutral","Evening two. Front row, that's a tarp in your lap. You'll want it in a minute."],
  "return":["tess","happy","Back to sender! He's waited his whole career for that one."],
  "down":["tess","neutral","One's down, and he's still taking orders from row A. Professional."],
  "bravo":["tess","happy","Full house! Somebody threw a shoe. Sir. SIR. Come and get your shoe."],
  "trick":["tess","surprised","That is a forty-pound tuna, folks, and it is airborne."],
  "answer":["tess","happy","Home run! I'd like to apologize to the tuna. And to row D."],
  "floored":["tess","neutral","Hit by a fish. I have to go home with that."],
  "half":["tess","neutral","The sisters are arguing. That's either a problem or a tactic."],
  "clock":["tess","surprised","One Pike down! Ten seconds, Vale! TEN!"],
  "low":["tess","neutral","He's blinking at nothing. Come on, Bellwether. Wake him up."],
  "win":["tess","happy","Both Pikes are down. The tuna is fine. I'm getting calls. The tuna is FINE."]},
 "bt_e3":{
  "open":["tess","neutral","Tonight: Otto Kragg. The benches have been checked for safety. By Otto Kragg."],
  "out":["tess","happy","And OVER he goes! Row A, please pass him along to the aisle."],
  "bravo":["tess","happy","Full house! Row F is stamping. Otto says the stamping is within the load."],
  "trick":["tess","surprised","He's pawing the ground. Step aside, Vale. No, ASIDE. The other aside."],
  "answer":["tess","happy","Otto overboard! Row A caught him. Row A is now row B."],
  "combo":["tess","happy","Ten of them! I can hear the rivets from here."],
  "again":["tess","neutral","That one again? My mother had a record that skipped like that."],
  "lap":["tess","happy","Vale's in the front row. In somebody's lap. They're sharing popcorn."],
  "low":["tess","neutral","He's on one knee. Nobody get excited. He's only looking for air."],
  "win":["tess","happy","Otto's down, and the tent is still up. I had money on one of those."]},
 "bt_e4":{
  "open":["tess","neutral","There are two trampolines in that ring. Nobody has told the insurance. Hello, insurance."],
  "above":["tess","happy","From above! That counts double. So do his knees, he tells me. In the mornings."],
  "bravo":["tess","happy","Full house! They're throwing things UP. That can't end... there it comes."],
  "trick":["tess","neutral","Jett's on the trapeze. He's blowing kisses. One went to a tent pole."],
  "answer":["tess","happy","Got him off the bar! Six feet of air and a lot of hair."],
  "combo":["tess","surprised","Ten. I can't see his feet. I'm not sure he brought any."],
  "floored":["tess","neutral","Down he comes. The floor's still there, Vale. It always is."],
  "low":["tess","neutral","He's seeing stars. We painted some on the ceiling, so I can't prove it."],
  "half":["tess","neutral","Half gone, and Jett's fixing his goggles. He needs those to look good."],
  "win":["tess","happy","The Flying Vance has landed. His grandmother gives it a six."]},
 "bt_e5":{
  "open":["tess","happy","Four lamps, and a lot of people who hate lamps. Good luck, love. I mean Vale. We're on, aren't we."],
  "lamp":["tess","neutral","One lamp's out. I've seen a whole street go like that. Get it back."],
  "dark":["tess","neutral","I can't see a thing, folks. I'm going to describe the noises."],
  "relit":["tess","happy","And there's light. A whole tent going 'oh'. Best sound there is."],
  "bravo":["tess","happy","Full house, and they can even see him. Worth the electric bill."],
  "trick":["tess","surprised","She's gone into the floor. That's not in the program. Vale, MOVE."],
  "answer":["tess","happy","She came up next to him! Half of her did. The other half's still commuting."],
  "combo":["tess","surprised","Ten, in the dark. At home he can't find the light switch."],
  "low":["tess","neutral","He's swaying. Stand up, Bellwether. Show him which way is up."],
  "win":["tess","happy","Ruth Kowal is down! She's laughing. No. She's snoring. Good night, Ruth."]},
 "bt_e6":{
  "open":["tess","neutral","Quiet, please. This is not a show. This is a boxing match with a trapeze over it."],
  "trick":["tess","surprised","She did it right BACK! Same trick, better shoes."],
  "answer":["tess","happy","He saw that one coming. He ought to. It's his."],
  "round":["tess","neutral","There's the bell. Benny has a towel, a bucket and an opinion."],
  "combo":["tess","surprised","Ten! Mae's taking notes. I mean it. Her lips are moving."],
  "bravo":["tess","happy","Full house for a boxing match. Benny says it's dust. In both eyes."],
  "again":["tess","neutral","Do it three times and so will she. Think, Vale."],
  "floored":["tess","neutral","Floored by his own trick. I've lost arguments like that."],
  "low":["tess","neutral","He's holding on to the air. Somebody clap. EVERYBODY clap."],
  "win":["tess","happy","Mae Okafor's down! She's up. She's shaking his hand. She's not giving it back."]},
 "bt_e7":{
  "open":["tess","neutral","Birdie Strand is fifty-nine. I was told to say that and then duck."],
  "return":["tess","happy","He sent the barrel back! She LIKES that. Look at her. She's rolling up a sleeve."],
  "rally":["tess","surprised","FIVE! That barrel's been across this ring more often than the broom."],
  "trick":["tess","surprised","She has LIFTED the PIANO. He's still PLAYING. I have no further questions in this life."],
  "answer":["tess","happy","She's setting it down like a cake. Not one wrong note."],
  "drop":["tess","surprised","That was the piano. Walter's fine! Walter would like that in writing."],
  "bravo":["tess","happy","Full house! The tent's breathing. I swear it's breathing."],
  "combo":["tess","happy","Ten on Birdie Strand. She said thank you after every one."],
  "floored":["tess","neutral","He caught it with his face. That's allowed. It isn't wise."],
  "low":["tess","neutral","Up, Vale. You still owe me half a closet."],
  "win":["tess","happy","She's down! She's laughing! The strongest woman on the coast, 1951 to NOW!"]},
 "bt_e8":{
  "open":["harold","neutral","GOOD EVENING. I AM A WALRUS. I CAN SEE TWO OF THEM."],
  "turn":["harold","neutral","HIM. HER. HIM. HER. I AM GETTING DIZZY IN THE BOX."],
  "ours":["harold","neutral","THEY DID IT TOGETHER. I PREDICTED THAT. IT COSTS A DIME."],
  "combo":["harold","neutral","TEN. I COUNTED ON MY FLIPPERS. SEVERAL TIMES ROUND."],
  "queue":["harold","neutral","THEY ARE STANDING IN LINE. THAT IS POLITE. THAT IS A MISTAKE."],
  "throw":["harold","neutral","HE THREW IT. SHE HIT IT. IT HIT EVERYBODY."],
  "floored":["harold","neutral","HE IS DOWN. SHE IS NOT. THAT IS WHY THERE ARE TWO."],
  "low":["harold","neutral","THE GLASS IS FOGGED. PLEASE CLAP SO I KNOW WHERE HE IS."],
  "pair":["harold","neutral","MORE PEOPLE. THE CARD SAID NOTHING ABOUT MORE PEOPLE."],
  "benny":["harold","neutral","THIS ONE I DID NOT SEE COMING. NO CHARGE."],
  "win":["harold","neutral","IT IS OVER. MY CARD SAYS: BOTH OF THEM."]},
 "bt_bow":{
  "1":["harold","neutral","THEY BENT. ARE THEY ALL RIGHT?"],
  "2":["harold","neutral","AGAIN. IT MUST BE ON PURPOSE."],
  "3":["harold","neutral","I AM BOWING TOO. YOU CANNOT TELL."]},
 "bt_lost_air":{
  "1":["tess","neutral","He's fine! He's lying there on purpose. Give him a hand anyway."],
  "2":["tess","happy","That's not a loss, that's an intermission. Clap, please."],
  "3":["tess","neutral","He's admiring the ceiling. It's a very nice ceiling. Somebody help him up."],
  "8":["harold","neutral","THEY ARE RESTING. THE CARD SAYS: TRY AGAIN. IT ALWAYS SAYS THAT."]}}}}
```

Pool for repeats and the open ring:

```json
{"own":{"air_pool":{
 "open":[["tess","happy","Same tent, same man, new bruises. Good evening, Bellwether."],["tess","neutral","We're back. The moths say hello."]],
 "down":[["tess","happy","One down. He's thanking the front row."],["tess","neutral","That's one. Mind the sawdust, it's older than he is."]],
 "bravo":[["tess","happy","Full house! Incoming!"],["tess","happy","BRAVO! Cover your heads!"]],
 "combo":[["tess","surprised","Ten without an answer. I know the feeling."],["tess","happy","Ten. Somebody write that down. Not me, I'm talking."]],
 "throw":[["tess","happy","Airmail!"],["tess","neutral","He threw it. I hope he had somebody sign first."]],
 "again":[["tess","neutral","Again? Again. The house is yawning."],["tess","neutral","That trick has a beard, Vale."]],
 "floored":[["tess","neutral","He's fine. He's embarrassed. I can tell from here."],["tess","neutral","Down. It's softer than it looks. I asked."]],
 "low":[["tess","surprised","Everybody up! He needs a noise!"],["tess","neutral","He's on his last legs. They're good legs. Clap."]],
 "half":[["tess","neutral","Halfway. Nobody sit down now."],["tess","happy","Half done. Somebody's popcorn is on my desk. Thank you."]],
 "wave":[["tess","surprised","He's WAVING. In the middle of a fight. I've created a monster."],["tess","happy","There he goes, waving. Don't look at him. He'll do it again."]],
 "win":[["tess","happy","That's the bell! Go home, Bellwether. Or don't. Nobody does."],["tess","happy","He won. He's going to be impossible at breakfast."]],
 "round_5":[["tess","neutral","Round five. Somebody's coming through the curtain, and they brought the hat."]],
 "round_10":[["tess","neutral","Round ten. The popcorn's gone. Morale is holding."]],
 "round_15":[["tess","neutral","Fifteen. Row F has asked for blankets."]],
 "round_20":[["tess","happy","Twenty! My voice is going. His knees went at twelve."]],
 "round_25":[["tess","surprised","Twenty-five. We're past anything I have notes for."]],
 "round_30":[["tess","tender","Thirty. Vale. You can come home any time you like, you know."]],
 "round_35":[["tess","surprised","Thirty-five. Birdie Strand is coming to ask what happened to her record."]],
 "round_40":[["tess","happy","Forty. And look who's getting up from his stool."]]}}}
```

### 11.5 Hints and signs

```json
{"short":{
 "bt_hint_1":"Never the same twice: {punch}, then {kick}, then both.",
 "bt_hint_1b":"Stand in the gold ring before Duke does.",
 "bt_hint_2":"{punch} or {kick} just before the fish arrives.",
 "bt_hint_3":"Knock them down close to the red curb.",
 "bt_hint_3b":"Step out of the marked lane and let him run.",
 "bt_hint_4":"{jump} on a trampoline, then {punch} or {kick} in the air.",
 "bt_hint_4b":"When the lane turns red: {jump}, then {kick}.",
 "bt_hint_5":"Hit a dark lamp to light it again.",
 "bt_hint_5b":"Keep walking. When the ring turns red, step off it.",
 "bt_hint_6":"What you hit Mae with comes back. Choose. Then step aside.",
 "bt_hint_7":"Hit the barrel back, or step out of its lane.",
 "bt_hint_7b":"Keep hitting while her arms are full.",
 "bt_hint_8":"Let Tess hit first. Then you.",
 "bt_hint_star":"Stand on the star and press {interact} to wave."},
"looks":{
 "bt_trunk":[["","A steamer trunk. NOT THE ELEPHANT'S. Somebody has underlined NOT."]],
 "bt_drums":[["!ah_drum_on","Drums under a cloth. THE HIGH WATERS. The sticks lie crossed on the stool, as if he had only gone for a coffee."],["","The cloth lies folded on the riser. The stool is still warm."]],
 "bt_net":[["","THE NET IS IN THE WASH. It has been in the wash since 1969."]],
 "bt_patch":[["","The canvas is patched with a noodle shop curtain, a work shirt and half a neon-pink chair. Every street gave something."]],
 "bt_sandwich":[["","BIG TOP. DOWN THE STAIRS. MIND THE WEED. The arrow was drawn by somebody in a hurry."]],
 "bt_tess":[["lamp:bt_8a","bt_tess_3"],["lamp:bt_4a","bt_tess_2"],["","bt_tess_1"]],
 "bt_walter":[["lamp:bt_7a","bt_walter_2"],["","bt_walter_1"]]},
"own":{"progress":{"bt_1c":"PANCAKES","bt_2b":"TUNA","bt_3b":"OVER THE CURB","bt_3c":"OTTO OVERBOARD","bt_4b":"FROM ABOVE","bt_4c":"OFF THE BAR","bt_5c":"WRONG FLOOR","bt_6b":"COPIED","bt_7b":"RALLY","bt_8b":"OURS"}}}
```

## 12. Data

### 12.1 Numbers

`num(group, key)` reads `own.num`: single numbers and pairs, a pair is always [normal, Relaxed]. Places, sizes and orders lie in `own.lists`, because `num` would take two of them for such a pair.

```json
{"own":{"num":{
 "applause":{"start":20,"floor":10,"full":100,"after":20,"fresh":6,"other":2,"same":-3,"again":-5,"down":1,"down_more":4,"last_man":10,"answer":20,"small":8,"perfect":6,"wave":15,"hit":-2,"floored":-6,"idle_from":300,"idle_every":15,"idle_floor":20,"ovation_at":0.25,"ovation_to":80,"warm_from":40},
 "gift":{"fly":40,"lie":720,"blink":180,"away":46,"peanuts":0.2,"peanuts_under":0.5,"pies":2,"pie_wipe":75,"mallet":8,"coins":10},
 "star":{"ticks":70,"alone":60},
 "behind":{"near":90,"startup":14,"every":300},
 "air":{"gap":360,"secs":1.4,"per_letter":0.045},
 "level":{"from":18,"hp":0.05,"hp_min":0.8,"hp_max":1.6,"power":0.03,"power_min":0.9,"power_max":1.36},
 "pause":{"ticks":150,"heal":0.3},
 "pancake":{"first":360,"every":1080,"land":[150,190],"away":60,"nico":0.1,"duke":0.05,"eats":100,"floor":40,"pups":2},
 "tuna":{"first":420,"every":780,"warn":[70,95],"lane":14,"speed":200,"gain":1.15,"crossings":4,"back":0.12,"hit":0.08,"both_within":600},
 "returns":{"reach":64,"lane":12,"window":[14,22],"speed":1.3,"power":1.5},
 "curb":{"edge":34,"arc":34,"nico_back":60},
 "bull":{"first":420,"every":720,"follow":[40,60],"red":[40,48],"lane":15,"cost":0.12,"away":150,"open":90,"pant":60},
 "above":{"damage":2.0,"points":2.0,"jump":1.6},
 "bar":{"first":480,"every":900,"passes":3,"warn":[80,108],"red":30,"swing":90,"low":26,"high":60,"lane":13,"reach":44,"tall":40,"hit":0.08,"cost":0.12,"down":150,"bow":40},
 "lamps":{"y":226,"dark":0.3,"dark_each":0.08,"snuff_ticks":40,"snuff_every":300,"kowal_every":378},
 "mole":{"first":600,"every":780,"dig":40,"speed":95,"warn":[148,196],"red":48,"hit":0.1,"stuck":150},
 "echo":{"call":[72,95],"lock":36,"every":150,"open":30,"water":0.25,"wraps":1.15,"whistle":60},
 "barrels":{"every":480,"warn":[70,95],"lane":14,"speed":160},
 "catch":{"every":420,"returns":5,"foot":0.14,"sit":150},
 "piano":{"lift":50,"speed":46,"carry":420,"blows":6,"open":180,"near":40,"near_ticks":60,"warn":72,"red":48,"hit":0.13,"home":120},
 "company":{"hp":0.35,"tess_every":110,"tess_man":0.1,"tess_guest":0.03,"turn":180,"tess_points":3,"ours_r":26,"ours_reach":90,"ours_close":[90,120],"ours_window":[22,30],"ours_man":0.35,"ours_guest":0.14,"ours_stun":120,"ours_wide":130,"up_hp":0.35,"up_ticks":110,"up_away":80},
 "benny":{"light":0.5,"ends":0.15},
 "pay":{"cash":90,"cash_8":120,"tickets":6,"tickets_8":8,"star_tickets":3,"given_up":0.5},
 "open":{"xp":0.025,"cash":8,"fifth":2.0,"heat_pay":0.15,"heat_hp":0.12,"heat_power":0.06,"heal":0.12,"guest_hp":0.6,"guest_clock":0.67,"water":0.6,"wraps":0.08,"pause":100,"lost":0.5}},
"lists":{
 "ring":[344,936],
 "gift_x":[370,910],
 "gift_order":["pies","mallet","coins","peanuts"],
 "star":[640,281],
 "star_r":[22,10],
 "desk":[790,150],
 "pancake_r":[30,13],
 "springs":[[470,300],[810,262]],
 "spring_r":[24,11],
 "lamps_x":[400,540,740,880],
 "lamp_points":[0.0,0.5,1.0,1.0,1.0],
 "mole_r":[34,15],
 "bells":[0.66,0.33],
 "piano_at":[0.66,0.33],
 "piano_r":[60,24],
 "tricks_at":[240,660],
 "xp":[0.06,0.08,0.16],
 "xp_8":[0.08,0.08,0.24],
 "open_whistle":[40,60],
 "open_names":[["strand_ed",4],["pepper",9],["mae",26],["birdie",31]]},
"guests":{
 "duke":{"hp":1150,"def":12,"power":2.0,"speed":78},
 "rhea":{"hp":640,"def":12,"power":2.0,"speed":82},
 "lou":{"hp":560,"def":12,"power":2.0,"speed":94},
 "otto":{"hp":1250,"def":12,"power":2.1,"speed":52},
 "jett":{"hp":900,"def":12,"power":2.0,"speed":128},
 "kowal":{"hp":1100,"def":12,"power":2.05,"speed":72},
 "mae":{"hp":1150,"def":12,"power":2.05,"speed":84},
 "birdie":{"hp":1250,"def":12,"power":2.05,"speed":70},
 "benny":{"hp":520,"def":12,"power":1.9,"speed":86}}}}
```

### 12.2 The evenings

`"then"` begins the second group. W, E, C as above; names and health factors as a third entry.

```json
{"own":{"evenings":[
 {"id":"bt_1","guests":["duke"],"rules":[],"b":["bravo",4],"c":["pancake",3],"bouts":[[["dogs_brawler","W"],["dogs_brawler","E"],["dogs_flanker","C"],["dogs_brawler","C"]],[["dogs_brawler","W"],["dogs_brawler","E"],["dogs_flanker","C"],"then",["dogs_thrower","W"],["dogs_thrower","E"]]]},
 {"id":"bt_2","guests":["rhea","lou"],"rules":["returns"],"b":["tuna",3],"c":["both",1],"bouts":[[["rats_thrower","W"],["rats_thrower","E"],["rats_brawler","C"],["rats_brawler","C"]],[["rats_flanker","W"],["rats_flanker","E"],["rats_brawler","C"],"then",["rats_thrower","W"],["rats_thrower","E"]]]},
 {"id":"bt_3","guests":["otto"],"rules":["curb"],"b":["out",7],"c":["bull",3],"bouts":[[["yard_brawler","W"],["yard_brawler","E"],["yard_brawler","C"],["yard_brawler","C"]],[["yard_blocker","W"],["yard_blocker","E"],["yard_heavy","C"],"then",["yard_brawler","W"],["yard_brawler","E"]]]},
 {"id":"bt_4","guests":["jett"],"rules":["above"],"b":["above",12],"c":["bar",2],"bouts":[[["saints_flanker","W"],["saints_flanker","E"],["saints_flanker","C"],["saints_flanker","C"]],[["saints_flanker","W"],["saints_flanker","E"],["saints_weapon","C"],"then",["saints_weapon","W"],["saints_flanker","E"]]]},
 {"id":"bt_5","guests":["kowal"],"rules":["lamps"],"b":["bravo",3],"c":["mole",3],"bouts":[[["moles_brawler","W"],["moles_brawler","E"],["moles_brawler","C"],["moles_weapon","C"]],[["moles_heavy","C"],["moles_weapon","W"],["moles_brawler","E"],"then",["moles_brawler","C"],["moles_brawler","C"]]]},
 {"id":"bt_6","guests":["mae"],"rules":["echo"],"b":["copied",7],"c":["round",1],"bouts":[[["dogs_brawler","W",{"name":"Tully","hp_mult":1.8}],["dogs_blocker","E",{"name":"Brick","hp_mult":1.8}]],[["dogs_brawler","W",{"name":"Tully","hp_mult":1.2}],["dogs_blocker","E",{"name":"Brick","hp_mult":1.2}],"then",["strands_heavy","C",{"name":"Little Ed","hp_mult":1.3}]]]},
 {"id":"bt_7","guests":["birdie"],"rules":["barrels"],"b":["rally",5],"c":["gentle",2],"bouts":[[["strands_brawler","W"],["strands_brawler","E"],["strands_flanker","C"],["strands_brawler","C"]],[["strands_heavy","C",{"name":"Little Ed"}],["strands_flanker","W"],["strands_flanker","E"],"then",["strands_brawler","W"],["strands_brawler","E"]]]},
 {"id":"bt_8","guests":["rhea","lou","duke","otto","jett","mae","kowal","birdie","benny"],"rules":["turns"],"b":["ours",5],"c":["three",1],"bouts":[[["dogs_brawler","W"],["rats_flanker","E"],["yard_blocker","C"],["moles_weapon","C"]],[["desk_blocker","C",{"name":"Mr. Tuck","sprite":"tuck","weapon":"umbrella","hp_mult":1.6,"attacks":[["tuck_thrust",3],["swing_long",1]]}],["desk_brawler","C"],["desk_brawler","C"],["desk_brawler","C"],["desk_brawler","C"]]]}],
"open":[
 {"rounds":[1,5],"abc":["dogs_brawler","dogs_flanker","dogs_thrower"],"rules":[],"guests":["duke"]},
 {"rounds":[6,10],"abc":["rats_brawler","rats_thrower","rats_flanker"],"rules":["returns"],"guests":["rhea","lou"]},
 {"rounds":[11,15],"abc":["yard_brawler","yard_blocker","yard_heavy"],"rules":["curb"],"guests":["otto"]},
 {"rounds":[16,20],"abc":["saints_flanker","saints_weapon","saints_brawler"],"rules":["above"],"guests":["jett"]},
 {"rounds":[21,25],"abc":["moles_brawler","moles_weapon","moles_heavy"],"rules":["lamps"],"guests":["kowal"]},
 {"rounds":[26,30],"abc":["dogs_brawler","dogs_blocker","strands_heavy"],"rules":[],"guests":["mae"]},
 {"rounds":[31,35],"abc":["strands_brawler","strands_flanker","strands_heavy"],"rules":["barrels"],"guests":["birdie"]},
 {"rounds":[36,40],"abc":["dogs_brawler","rats_flanker","yard_blocker"],"rules":["returns","curb","above","lamps"],"one_each":true,"guests":["benny"]}],
"pattern":["AAB","AABC","ABCC","AABBC","AA"],
"echo":{"KICK":"e_kick","COMBO":"rook_combo","ROUNDHOUSE":"e_hook","PROP":"e_heavy_punch","FLYING FIST":"e_jump_kick","FLYING KICK":"e_jump_kick","HEEL DROP":"jett_flip","RUNNING PUNCH":"rook_dash","DROPKICK":"jett_dash","SHOULDER":"e_charge","OATH BREAKER":"e_charge","SWEEP":"pike_sweep","SLIDE":"pike_sweep","HURRICANE":"duke_spin","GIANT SWING":"duke_spin","RISING KICK":"rook_uppercut","DRAGON":"rook_uppercut","TRIPLE":"jett_combo","FLURRY":"jett_combo","COUNTER":"e_counter","REVERSAL":"e_grab","THROW":"e_grab","BACK BREAKER":"e_grab","THUNDER":"otto_slam"},
"signs":{"punch_c":"COMBO","kick":"KICK","kick_c":"ROUNDHOUSE","jump_punch":"FLYING FIST","jump_kick":"FLYING KICK","run_punch":"RUNNING PUNCH","dropkick":"DROPKICK","thrown_body":"THROW","punch_rapid":"FLURRY","shoulder":"SHOULDER","heel_drop":"HEEL DROP","rising_kick":"RISING KICK","spin_sweep":"SWEEP","guard_counter":"COUNTER","reversal_throw":"REVERSAL","slam_land":"THUNDER","kick_triple":"TRIPLE","slide_tackle":"SLIDE","hurricane_kick":"HURRICANE","giant_spin":"GIANT SWING","back_breaker":"BACK BREAKER","oath_breaker":"OATH BREAKER","dragon_uppercut":"DRAGON"}}}
```

Every `swing_*` is PROP, every projectile of his is THROW. The bull, the pancake, the tuna and the barrels use `birdie_toss` for the throw and the one new attack below.

### 12.3 Room, people, things

```json
{"rooms":{
 "bw_bigtop":{"name":"The Big Top","district":"boardwalk","kind":"interior","after":true,"width":1280,"theme":"boardwalk","music":"fair","walk":[218,344],"fight_zoom":1.0,"doors":[],"exits":{"east":{"to":"bw_under","spawn":"door:bigtop"}},"props":[{"type":"look_spot","x":30,"y":222,"talk":"bt_trunk","label":"Steamer trunk"},{"type":"look_spot","x":410,"y":222,"talk":"bt_walter","label":"Walter"},{"type":"look_spot","x":520,"y":222,"talk":"bt_drums","label":"Drums"},{"type":"look_spot","x":790,"y":222,"talk":"bt_tess","label":"Tess"},{"type":"look_spot","x":950,"y":222,"talk":"bt_net","label":"A card on the pole"},{"type":"look_spot","x":1124,"y":222,"talk":"bt_board","label":"Tonight's program"}]},
 "bw_under":{"doors+":[{"id":"bigtop","x":950,"to":"bw_bigtop","spawn":"east","label":"The Big Top","hide_if":"!bt_open"}],
  "props":[{"type":"crate","x":420,"y":332},{"type":"barrel","x":560,"y":246},{"type":"crate","x":900,"y":250,"hide_if":"bt_open"},{"type":"fish_crate","x":1080,"y":332},{"type":"look_spot","x":815,"y":222,"talk":"bt_patch","label":"The canvas","requires":"bt_open"}]},
 "bw_steps":{"props+":[{"type":"look_spot","x":356,"y":222,"talk":"bt_sandwich","label":"Sandwich board","requires":"bt_open"}]}},
"encounters":{
 "bw_bigtop":{"npcs":[{"id":"birdie","x":1046,"y":240,"mode":"idle","facing":-1,"requires":"bt_open"},{"id":"benny","x":330,"y":240,"mode":"idle","shop":"benny","requires":"bt_open"}],"waves":[],"events":[{"id":"bt_first","at":0,"requires":"bt_open & !bt_met"}]},
 "bw_under":{"waves":[{"id":"u1","at":1050,"from_east":true,"requires":"stage==a4_pier","lock":true,"lock_text":"They come down between the piles!","from":"back","enemies":[["strands_flanker",2],["strands_brawler",1],["strands_thrower",1]],"drop":45},{"id":"u2","at":480,"from_east":true,"requires":"stage==a4_pier & a4_late_seen","lock":true,"lock_text":"Little Ed is holding the ladder.","enemies":[{"id":"strands_heavy","name":"Little Ed","x":170,"y":236},["strands_flanker",2],["strands_brawler",1],["strands_thrower",1]]},{"id":"up1","at":900,"from_east":true,"requires":"act4_done & !bt_open","respawn":true,"enemies":[["desk_brawler",2],["desk_flanker",1]]}]},
 "bw_carousel":{"events+":[{"id":"bt_find","at":960,"from_east":true,"requires":"act4_done & !bt_open"}]}},
"attacks":{"enemy":{"otto_bull":{"anim":"run_punch","startup":80,"active":130,"recovery":20,"power":15,"x":[0,34],"z":[6,54],"depth":12,"hitstun":30,"kb":280,"launch":180,"knockdown":true,"multi":true,"move":270,"armor":[0,210],"telegraph":true,"sfx":"slam","hitstop":6,"shake":3}}},
"weapons":{
 "cream_pie":{"name":"Cream Pie","family":"throwable","attack":"","power":0,"durability":1,"throw_power":6,"throw":"break","dizzy":100,"icon":"w_cream_pie","sprite":"cream_pie","break_fx":"dust","break_sfx":"splash"},
 "sausages":{"name":"String of Sausages","family":"chain","attack":"swing_chain","power":11,"durability":28,"throw_power":4,"throw":"spin","icon":"w_sausages","sprite":"sausages","break_fx":"dust"}}}
```

In `bw_under` two lists stand in full because one entry of each changes: the crate at x 900 goes when the tent stands, the patrol `up1` stays away from its door. The show has no flag: under the fade the piece takes Birdie and Benny out of the room, sets the mood, and puts them back under the next fade.

## 13. What it needs

### 13.1 In the engine

There already, and used as it is: `After.job`, `knocked_out`, `dropped`, `book()`, `num()`, the conditions `lamp:` and `lamps>=`, `wear_hat(id)` on every figure.

|Where|What|Lines|
|-|-|-|
|`core/player.gd` `on_hit_landed`, `on_perfect_guard`; `core/actor.gd` `_thrown_state`; `core/projectile.gd` `_check_hits`|one signal `room.trick(id, target, result, floored)`; nobody listens outside the tent|15|
|`core/enemy.gd` `_setup_boss`|spawn options `hp def power speed xp cash no_ng brain`: today a boss has fixed numbers (Duke 210 health, tier 1)|25|
|`core/boss.gd` 72 ff.|a boss with a brain skips his whole old script, so the brains call whistle, lamps and dodge themselves; the chance to dodge becomes a variable|15|
|`core/projectile.gd`|`returns`; weapon key `dizzy` in place of the fixed 12|22|
|`core/room.gd`|`over_the_curb(e)`, `springs`, `leave_ring(e)`|80|
|`core/npc.gd` `_strike`|a share for guests; today Tess's bat passes bosses by|6|
|`ui/hud.gd`|bulbs take a fraction, `set_sign(old, last, shake)`, flowers|60|
|`bigtop.gd`|runner, losing, pay, bow|420|
|`bt_applause.gd`|sign, points, house, gifts, microphone|270|
|`bt_rules.gd`|6|230|
|`bt_guest.gd` and nine brains|8|1050|
|`bt_open.gd`|9|170|
|`ui/bt_board.gd`|4.1 and the two sheets|240|

About 2,600 lines. The tuna and the barrels are `rally_barrel.gd` with another picture; all marked ground is `LaneHazard`.

### 13.2 Pictures

|What|Size in units, frames|
|-|-|
|`bw_bigtop`, moods `house` and `show`|1280 x 416, together at most 2.4 MB|
|eight strings of bulbs; curtain; bulbs of STRAND'S|see-through strips; 164 x 122, 3; blinking 2|
|`crowd_w` (`sit` 2, `clap` 4, `up` 4), `crowd_e` mirrored with other heads; `crowd_far`; `front_heads`|256 x 120; 1280 x 40, 2; 580 x 22, 3|
|`an_tess`, `an_walter`, `an_benny`, `an_drummer`|56 x 56 each, 8 + 2 `look`, 6, 4, 4|
|`bw_under` patch `tent`: canvas 4 frames, queue 6|230 x 94|
|sandwich board, program board|24 x 30; 122 x 96|
|`an_piano_up`: the upright with Walter on it, playing|78 x 86, 4|
|`bt_company`: ten people hand in hand, hats on|420 x 72, 4 (stand, bow, up, wave)|
|couple strip Nico and Tess `bow`|as the other couple strips, 4|
|hats, more entries in `tools/art2/chars/hats.py`: `chef rain bowler goggles nightcap feathers crown51`, and `towel`, which hangs lower on the same anchor; `tophat` is there. Cut to cover the hair of the one who wears it: only Nico has a sheet with flat hair|one picture each|
|pancake 3, tuna 2, sausages, cream pie and its splash 4, bag of peanuts, hat with coins, molehill 3, trampoline 3, trapeze bar with rope, stool with bucket, Harold's box on casters|small things|

Posters are put together from portrait, hat and type; no paintings.

### 13.3 Sound

- Music: `bigtop` (a galop for piano, bass and trumpet, 96 s, loop) and `bigtop_drums`, the same take with drums. 1 MB each.
- New: `crowd_murmur_loop crowd_clap_loop crowd_stamp_loop crowd_gasp crowd_ooh drum_roll splat tuna_slap piano_run piano_drop dig spring`.
- There already: `applause crowd_cheer striker_bell countdown_tick barrel_roll bat_crack whoosh cabin_creak lamp_on lamp_off whistle slam quest_complete`.

## 14. Tests

|No.|Check|
|-|-|
|1|Every evening is won by a bot that only walks and presses PUNCH, and by one that only walks and presses KICK, at levels 14, 18, 24, 30, normal and Relaxed; 1 to 7 within 8 minutes, 8 within 10|
|2|Bot "three in turn" (COMBO, KICK, ROUNDHOUSE): at least 4 BRAVOS in evening 1 in 16 of 20 runs; bot PUNCH: at most 1|
|3|Whiffs, blocked blows and light punches never change the sign; one attack that hits four men is one trick|
|4|Gifts land inside x 370-910 and hit nobody; under half health always peanuts; not two on one spot|
|5|AGAIN: bell within 120 ticks; star counters as at the beginning of that bout; peanuts from the second try, advice from the third|
|6|A star is saved when it is earned: lose after it, close the game after it, it is there|
|7|Curb: a man counts once; Otto cannot be beaten while he is outside; Nico in row A loses no health and comes back at both ends|
|8|Lamps: dark ring gives 0 points; lamps answer to a blow and to ACTION|
|9|Echo: every sign of 5.1 has an answer; one blow that crosses both bells rings only once and the next round is the last|
|10|Piano: at both ends of the ring; guest under 1 health while she carries (she sets it down first); Nico down while she carries|
|11|Evening 8: never more than six fighter sheets loaded; the hand up comes once; Benny is beaten with PUNCH alone within 100 s; OURS at the curb|
|12|What he held comes back after win, loss, LEAVE THE RING, closed browser; doors are open again|
|13|`bw_under` with `bt_open`: no patrol, door works, sandcastle still there|
|14|New Game+: stars, records and counters are kept, the tent is closed until `act4_done`; a guest's health does not depend on the cycle|
|15|Open ring, rounds 1 to 45 without damage: who, tier, heat, rule; knocked out in round 7: rounds 1 to 5 and half of round 6 are paid|
|16|With and without `ladder_champion`: Mae's greeting and goodbye, name on the board; the flag is never set in the tent|
|17|Texts: boxes at most 150 letters, commentary 100, bubbles 80, hints 64|

## 15. Order of work

1. Gray boxes: applause, sign, gifts, evening 1, losing and AGAIN. Played on the iPad before anything is painted: after two minutes somebody who was told nothing must know what the ten bulbs want.
2. Evenings 6 and 3 (old moves, two rules), then 4, 2, 5.
3. Room, crowd, board, sheets, hats.
4. Evening 7, evening 8, the bow.
5. Open ring, bots, balance.

If something has to go: the star in the middle, then FROM ROUND *n*, then rounds 36 to 40. Never: AGAIN, the hand that pulls him up, Benny, the bow.
