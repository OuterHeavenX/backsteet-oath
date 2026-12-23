# 3. THE SEA EXTENSION AS A GAME (ids `sx_*`)

**How to read it.** Units (u), ticks (60 a second), B F K H W T as in `docs/ACT_FOUR.md`. Percent of health means the victim's full health. "West" is left: it is the way to the sea. `code` words are final ids. "(unsure)" marks what nobody has tried. Scenes and letters are in file 4, HUD drawing, saves, prizes and lamps in file 5; where this file needs one of them it says **needs 4** or **needs 5** (all collected in section 18).

## 1. The loop on one page

The lift in the old winding house goes down to a kitchen with a railway in it. From there Nico walks west, under the whole city, through a line that was finished in 1939, never opened, and never told.

1. **Lower Landing.** Tap a station on the line board. Tess puts on the first record: pick one of three.
2. **Three doors.** Each has a lit sign: what waits, what it pays (1 to 3 coins). Tap one or walk in.
3. **The stop**, 10 to 60 seconds: a crew, a barrier, a runaway handcar, five sleeping people who must not wake up.
4. Doors, stop, doors, stop. After three stops a **station**: its guardian the first time, a platform fight with the station's own rule later.
5. **The brass tube.** Three big cards: SEND IT UP AND RIDE ON, RIDE ON, GO HOME. What is in the bag is safe only when it has gone up the tube; whoever rides on without sending gets more for the next section.
6. And again, until Lamplight Pier. After Opening Day the line never ends.

**The two rules a player must know.** *They attack on the minute: floor the one with the watch.* *The bag is safe when it goes up the tube.* Everything else is one line at the start of a stop.

**What it teaches.** Inspectors are punctual. The man with the little clock over his head decides when the others strike; hit him and they are late. In the last fight the man with the little clock is the whole timetable. It is the same thumb movement from the first crew to Arthur.

**Length.** A section (three stops and a station) 4 minutes, the whole line 16, the first way to the sea with all scenes 75 to 95 minutes, everything in it (letters, ten lost people, records, lamps) 4 to 5 hours (estimate; measure in grey boxes).

**Tone.** The Front Desk was smooth and meant it badly. The inspectors are stiff and mean it well. They never say "sir": Nico is "young man" until he holds a ticket. Nobody down here calls him "passenger"; that word they are saving.

## 2. Words on the screen

|Word|What it is|
|-|-|
|SERVICE|one run, from the landing or an open station until GO HOME or a knock-out|
|SECTION|the way between two stations: three stops and the station at its end|
|coin|unit of pay: 2% of the present level's XP bar and $(5 + level / 2), times THROUGH, times (1 + 0.15 x heat)|
|THE BAG|XP, cash and fair tickets of this service that have not gone up yet. Letters, records, people, hats and prizes are never in it: **a thing with a name is never lost**|
|THROUGH x1.25|0.25 more for each station passed without sending up: x1, x1.25, x1.5, x1.75, x2 at most. It counts for coins earned from then on, not for what is in the bag|
|HEAT|0 to 10, chosen on the board (after Opening Day), rules in section 15|

**Worked example, level 18** (bar 3,075 XP, a coin is 61 XP and $14): section with doors of 2, 3 and 0 coins and the station's 3 = 8 coins = 16% of the bar and $112 in 4 minutes; fighters' own XP about as much again. The whole line without sending: 8 x (1 + 1.25 + 1.5 + 1.75) = 44 coins = 88% and $616; with sending at every station 32 coins = 64% and $448. Three sections without sending, 12 minutes: 30 coins = 60%.
Fair tickets: 1 for every stop that is not a rest (tea, telephone), 1 for the station, +1 for a door of 3 coins. About one a minute.

## 3. The ways

```
ul_vault --[lift]-- sx_landing --W-- (bore) --W-- sx_salt --W-- (bore) --W-- sx_canal --W-- (bore) --W-- sx_kettle --W-- (bore) --W-- sx_sea --W-- (the Loop, back to sx_salt)
   sx_salt, sx_canal, sx_sea --[way out]-- sx_landing        sx_kettle --[hatch]-- int_records        sx_sea --[Arthur's stairs, from sx_day]-- bw_steps
```

One room `sx_bore` is all the tunnel there is; between two stops of a section nothing is loaded (Nico is moved inside the room behind 15 ticks of black). A station is loaded behind the section's last stop: call `warm_room(next)` when that stop begins.

|From, id, place|To|Shown / open|Texts|
|-|-|-|-|
|`ul_vault` door `lift` x 86|`sx_landing`, `x:700`|`hide_if` `!sx_lift` (**needs 4**: the flag, set when the lift runs)|label "Lift to the Lower Landing"|
|`sx_landing` door `up` x 745|`ul_vault`, `door:lift`|always|label "Lift up"|
|`sx_landing` door `line` x 62, or walking out at the west edge|starts a service from the landing|always|label "West"|
|`sx_landing` prop `board` x 360|the line board|always|label "The line board"|
|station door `out` x 200 (`sx_salt`, `sx_canal`)|`sx_landing`|`sx_salt_open`, `sx_canal_open`|label "Way out"; shut: "WAY OUT. For passengers with a ticket."|
|`sx_kettle` door `hatch` x 214|`int_records`, `x:520`|`sx_hatch` (**needs 4**)|label "41 steps up"; shut: "41 steps up, and then a hatch with something heavy on it."|
|`int_records` prop `hatch` (520, 292)|`sx_kettle`, `x:250`|from `sx_hatch`; before that the suitcase stands there (**needs 4**)|label "The hatch"|
|`sx_sea` door `out` x 200|`sx_landing`; from `sx_day` on `bw_steps`, beside the bench with the brass plate|`sx_sea_open`|label "Way out", later "Up to Seagate Steps"|
|`bw_steps` door `arthur` x 585, an iron lid beside that bench (18.2)|`sx_sea`, `x:240`|from `sx_day`|label "Arthur's stairs"|

- **Way out from everywhere.** At a station: the card GO HOME or the door. Between stations: pause menu, button LEAVE THE LINE, question "Leave now? Half the bag stays below." and two big buttons, LEAVE and STAY. It is the same rule as a knock-out, so there is only one to learn.
- **The lift, exactly.** Arch 1 of the vault, the one with the tunnel, inner opening x 25 to 148, crown y 99. The flat wagon with the two Greyline boxes (x 31 to 129) has been standing **on the lift** all these years; the rope of the engine already runs into this arch at y 135 and the sign HARD HATS BELOW hangs beside it. New state `lift_up`, region x 8 to 164, y 98 to 232, `requires` `sx_lift`: the wagon is gone, in the arch stands a cage of iron lattice 74 u wide (x 50 to 124, y 116 to 214), folding gate half open, one bulb in a wire basket, a brass dial ABOVE / BELOW over it (y 104 to 114) and an enamel plate LINE 4. SEA EXTENSION. 1 TON OR 12 PASSENGERS. When it runs, the life part `flywheel` turns at 60 degrees a second (`set_spin`), 4 s, sounds `chain_rise` and `lift_bell`.
- **Peace in the vault.** The patrol `uvr` starts at x 500 and catches everybody who comes for the lift. Its `requires` becomes `boss_kowal & !sx_lift`.

## 4. The rooms

Six rooms, 9,120 u. All: district `sea_line` (new, tier 5), walked **right to left** like the boardwalk, `walk` [218, 344] unless noted, `fight_zoom` 1.0, no patrols, no bus. An iPad at zoom 1.0 shows 480 u: whatever must be seen together stands within 440.

**Every station ends the same way**, from east to west in the last 260 u: WAY OUT (green sign, x 200), the brass tube (x 128), the dark mouth (x 8 to 88). Learned once, found always.

**Six rooms, six lights.** Landing: one stove. Bore: a string of carbide lamps. Salt: white, with one amber rose. Canal: from below, through water. Kettle Street: bright as a dentist's, everything mirrored. Lamplight Pier: dark as petrol, and then the sea.

### 4.1 `sx_landing` Lower Landing, 800, safe

*First sight.* The cage sinks past forty feet of brick and stops in a kitchen. Somebody built a railway and then, more carefully, a stove.

|x|What stands there|
|-|-|
|0-112|mouth of the tunnel: cast-iron ring, crown y 104, WEST in white enamel y 90-100, one green lamp (16, 128); two rails come out of it at y 206-214 and end at x 246|
|118-236|the handcar on the rails, pump handle up, deck x 128-228, y 186-206, brass plate PERMANENT WAY No. 4|
|250-470|**the line board**, enamel, y 84-176: a gold line from right to left, five round glasses 22 u across at x 446, 402, 356, 310, 268 and y 122, names under them WINDING HOUSE, SALT STREET, CANAL LOW LEVEL, KETTLE STREET, LAMPLIGHT PIER; prop `board` x 360|
|480-516|the brass tube, y 88-208, flap at y 160-182, slate beside it with chalk numbers; prop `tube` x 498|
|526-566|the stove, pipe up to y 60, kettle; calendar SEPTEMBER 1939 y 126-150|
|570-640|a long bench with a folded blanket: **here one wakes up** (x 604); above it a shelf, LOST PROPERTY y 112-122, empty hooks|
|648-694|twelve pigeonholes, 3 x 4, y 122-178, DEAD LETTERS y 108-118; prop `letters` x 671 (contents: file 4)|
|702-792|the lift cage, dial y 100-112; door `up` x 745|

*Unforgettable:* the stove with a railway line running past it; a wall that remembers every service in chalk; it is a home a little more each time.
*Moves:* fire, kettle steam, a drip into a bucket, the pointer of the dial. *Glows:* the stove (amber, reaches to x 420), the five glasses. *Near:* back of a chair x 300-330. *Sounds:* `kettle_simmer`, far away the rope of the lift. Music `safe_hub`.
*To do here:* start, sit by the stove (full health, as every hub), read the slate (best service, best depth, best bag), the pigeonholes, the shelf, the tenants.

**It fills up.** Each line is a painted patch of 60 to 140 u or somebody on a chair.

|When|What has come|
|-|-|
|always|stove cold, one chair, a jacket on a hook with a lunch tin|
|1 service|the stove is lit; first chalk stroke on the wall above the tube (x 476-520, y 58-84): one stroke per service, bundled in fives, up to 60|
|`sx_salt_open`|a cat carved from salt on the shelf; a second chair; Boggs drinks his tea here (x 636, sitting) unless he is on duty|
|`sx_canal_open`|radio with 1620 on a strip of tape, x 540; a fern in a fire bucket|
|`sx_kettle_open`|swept floor, runner x 480-690, sign WIPE YOUR FEET x 726, y 176-184; string of warm bulbs x 240-700, y 74-88|
|5 people found|armchair at x 440, y 242, turned to the stove; the things they left stand on the shelf, ten places of 12 u, x 572-692, y 124-142 (from the first one on)|
|5 services|Kowal in the armchair, darning: "I'm not here. I'm retired."|
|10 services|ten mugs on hooks, one reads NIKO; crossed out; NICO|
|`sx_sea_open`|a rolled green flag in the umbrella stand x 700; a framed timetable with a second hand|
|`sx_day`|calendar SEPTEMBER 1988, paper garlands, all five glasses green, the handcar polished; two inspectors play cards at x 590|

### 4.2 `sx_bore` The Bore, 1920

*First sight.* An iron tube that does not end, and in its wall, cut clean through and numbered, a whale.

Three parts. **J** the junction x 1400-1920, **B** the works x 700-1400, **A** the whale x 0-700.

|x|What stands there|
|-|-|
|1860-1920|bulkhead door to the station behind; Nico arrives at x 1838|
|**1720-1840, 1570-1690, 1420-1540**|the three doors: round-headed openings 96 u wide, centers **x 1780, 1630, 1480**, crown y 126, iron plates that slide up (sprites `sx_door1..3`), black behind. Over each a sign box 136 x 34 u, y 84-118, painted dark; the engine writes on it|
|1698-1712, 1548-1562|two wall lamps; under the left one the notice board x 1541-1569, y 146-186; prop `notice` x 1555|
|1250-1390|signal box on brick legs, window y 112-148, three levers in front of it at x 1270, 1320, 1370 (props `lever1..3`, only there in stop `box`)|
|940-1140|**the shield of 1937**: the steel ring that cut the tunnel, 176 u across, center (1040, 122), twelve jacks, twelve hooks with twelve jackets, twelve lunch tins in a row at its foot; in chalk 6 FT TO GO, struck out, and under it DONE|
|760-900|pump, tool rack, a tarpaulin over something round; brass tube y 100-208 at x 800 (`tube_b`)|
|560-680|timber props, sign MIND THE WHALE in a careful hand y 132-148|
|190-540|**the whale**: 340 u of skeleton in the ochre clay, y 92-172, skull to the west at x 190-270, the iron rings cut away for it and trimmed with brass; six small lamps along the spine; plate x 340-400, y 182-192 WHALE. PROPERTY OF THE LINE. DO NOT FEED.|
|60-150|a niche with a bench, brass tube at x 100 (`tube_a`)|
|0-50|round dark mouth, a draft, a breath of light from the next station|

*Unforgettable:* the whale. The jackets of men who were coming back on Monday. A penny in the bolt hole of every ring, 412 of them, one for each day of digging: they glint one after the other as he walks past (life `glint`, 24 u apart, only within 60 u of Nico).
*Ground:* smooth cement, calm; rails at y 206-214 along the wall; every 100 u a brass stud.
*Playthings:* crates and barrels of the set, a wrench on the tool rack (x 830), a shovel at x 620 (weapon pickups, once per section); the iron ribs at x 700 and x 1400 stop everything that rolls.
*Moves:* a trickle, dust in the lamps, the far light breathes. *Glows:* carbide lamps every 160 u, y 88. *Near:* two fat cables, an iron rib at x 700 and x 1400 that hides the joints between the parts.
*Sounds:* `tunnel_air`, pennies that tick, one's own steps double. Music `line`.

**Three pictures of it** (moods, each complete): 
|Mood|Sections|What is different|
|-|-|-|
|(base) dry|1, 3|ochre clay, warm lamps, dust|
|`wet`|2, and 3 on every second service|a skin of water on the floor, every lamp twice, trickles between the rings, every other lamp dead, blue green; a fish in the third puddle|
|`deep`|4, the Loop|under the sea: iron painted white and rusted through, barnacles along the joints, blue glass lamps, salt beards on the whale; the tube creaks and moves by one unit every 9 s|

Mood, part (A or B, never the same twice running), darkness and one of the four sets of things below give 48 different looks; nobody meets the same one twice in a service.
Sets: `tea` 3 crates, `bicycles` 2 with labels and 1 barrel, `carpets` 3 rolled ones (sandbags) and 1 crate, `piano` under a sheet (solid, x +300, y 232) and 1 fish crate. From `sx_day` a state `bulbs` in all three pictures: colored bulbs along the crown, y 58-72.

### 4.3 `sx_salt` Salt Street, 1440, under the Ironworks

*First sight.* A cathedral, white, silent, and built by nobody. Then one sees that the edges are all right angles: it has grown.

|x|What stands there|
|-|-|
|1340-1440|iron door from the bore; the salt has grown over its hinges; Nico arrives at x 1390|
|1180-1320|first pair of pillars, 46 u thick, made of cubes the size of dice, of bread, of trunks; between them the mosaic SALT STREET y 118-136, half of it under crystals|
|960-1170|the kiosk, grown over, roof y 120, NEWS y 128-140; a rack of white newspapers; prop `kiosk` x 1050|
|540-940|the crossing: vault up to y -24; over it **the rose**, a round of salt crystal 92 u across, center (740, 56), one lamp behind it; three benches at the wall with ten white people|
|420-520|second pair of pillars; prop `pillar` x 470|
|240-420|LEFT LUGGAGE y 112-124: a counter and a mountain of trunks, hatboxes, a birdcage, a cello, y 96-214|
|0-240|platform end (above): way out x 200, tube x 128, mouth|

**The passengers.** Boggs has carved them because an empty platform looked rude: fourteen people of salt, each with a real suitcase and a label. Ten sit in the picture, four stand on the floor as solid props that nothing can break: `salt_lady` (430, 244), `salt_boy` (640, 318), `salt_gentleman` (830, 262), `salt_nurse` (1010, 306).
*Unforgettable:* the rose; people of salt with real luggage; ACTION at a pillar, three times.
*Rule of the room:* **somebody heavy hits the floor, something falls from the ceiling.** Every knockdown of an H, of Boggs or of a thrown man drops an icicle where it happened: ring 34 x 14, warn 72, 8%, both teams, at most one every 120 ticks.
*Cover:* behind a passenger trunks and hatboxes do not reach (they stop, unharmed, at 14 u). *Breakables:* 3 crates, 2 hatboxes (`hatbox` pickups). *Moves:* slow sparkle, dust of salt in the light of the rose. *Glows:* rose, a lamp in every bench end.
*States:* `lit` on `sx_salt_open` (six more lamps, the vault can be seen); `hats` on `sx_day` (the passengers wear hats from the lost property); `salt_nico` from 10 services: a fifteenth passenger at x 905, a courier with a bag, nose not finished; `salt_tess` from 20 beside him, with headphones.
*Sounds:* step `salt_step`, a high ring after every blow (`salt_ring`), silence. Music `line`.

### 4.4 `sx_canal` Canal Low Level, 1600, under the Canal Market

*First sight.* The platform is there, with its lamps lit, a bench and a timetable. It is six feet under water.

`walk` **[234, 328]**: a deck of pontoons on barrels, ropes along both edges; water behind it (y 186-232) and in front (y 332-388).

|x|What stands there|
|-|-|
|1500-1600|iron door, high-water marks with years; arrival x 1550|
|1230-1490|the drowned ticket hall: four lamps under water, CANAL LOW LEVEL in mosaic y 196-214, moving; a fish in the ticket window; prop `fish` x 1370|
|1000-1160|Miss Reed's cabin on stilts, y 76-168, geraniums, three lamps on its roof: red x 1044, amber x 1080, green x 1116, 22 u across, y 62; ladder x 1010|
|960-1190|under the cabin, on hooks, **eleven bicycles** out of the canal, by date, with labels, y 172-204|
|540-940|**the mail car**, 380 u long, one end under water, tilted by four degrees, maroon, CITY MAIL No. 1 in gold y 150-162; door open x 700-760, a lamp inside, dry sacks on the shelves; prop `mailcar` x 730 (letters: file 4)|
|300-520|the wall under the canal: mended with doors, bathtubs and one rowing boat; each leak has a number and a bucket|
|0-240|stone steps, dry; platform end|

*Unforgettable:* lamps that burn under water and throw their light up at the ceiling; a mail car that goes down like a ship and has kept the mail dry; bicycles in order of arrival.
*Rule of the room:* **red means stop.** Every 720 ticks the cabin rings: amber 60 ticks, then red 80. Whoever takes a step or strikes on red gets a jet from below (launch, 7%). Inspectors never do. Off while Nico is down, and as soon as the last man falls.
*Hazard:* the wake: every second red also sends a wave over y 290-328 (push 90 u west, no damage; to be pushed is not to move). *Breakables:* 2 barrels, 2 crates, 1 fish crate. *Moves:* ripples of light on the wall and vault, the deck lifts by 2 u in a slow wave, bubbles, a shoe goes by.
*States:* `lit` on `sx_canal_open` (cabin window yellow, second row of lamps under water); `mail_out` when all twelve letters are found (the car's shelves are empty, its lamp still on); `day` on `sx_day`: paper boats with candles.
*Sounds:* `water_low`, hollow steps on wood, a bell for amber, `alarm` cut to one note for red.

### 4.5 `sx_kettle` Kettle Street, 1440, under our own

*First sight.* Cream tiles, polished brass, not one speck of dust. Along the platform stands a train in brown paper, with a bow.

|x|What stands there|
|-|-|
|1350-1440|white iron door with a kick plate one can shave in; arrival x 1396; mat WIPE YOUR FEET (1360, 236)|
|1200-1340|oak ticket window, turnstiles with a paper band TO BE OPENED BY THE MAYOR y 176-184|
|430-1180|**the train of 1939**: two cars, y 104-214, in brown paper and string; labels DO NOT OPEN UNTIL SEPTEMBER 2 at x 560, 860, 1120; on its nose (x 436-500) a red bow 58 u wide; at x 1090, y 148-176 one torn corner, under it cream and sea blue, mended with tape and a card SORRY; prop `paper` x 1090|
|between y 60 and 100|KETTLE STREET in blue mosaic at x 620-800; from the ceiling three speaking pipes with brass plates come down to ear height: No. 37 at x 1010, No. 39 at x 760, No. 41 at x 540; props `pipe37`, `pipe39`, `pipe41`|
|300-420|six milk-glass globes begin here and go all the way east; a mirror; a bucket stand|
|150-280|private stair behind an iron gate, PRIVATE. A. CRANE. 41 STEPS. y 120-134; door `hatch` x 214 takes the place of the way out|
|0-140|tube x 128, mouth|

*Unforgettable:* the train in its wrapping paper. The floor: it mirrors everything, and **Nico's footprints stay on it** (one print every 22 u, dull, fading in 20 s, at most 60). The pipes: put an ear to one and hear the diner, the laundry or Tess, straight overhead.
*After the station is open* one old inspector with a mop follows Nico at 110 u distance and wipes his prints. When Nico turns round he looks at the ceiling. NPC `sx_mop`, only while nobody fights.
*Rule of the room:* **they cannot leave it like that.** Every knockdown and every spilled bucket leaves a stain (ellipse 30 x 10). An inspector within 90 u of a stain who holds no token goes and wipes it, 60 ticks, with his back to Nico.
*Playthings:* four fire buckets (420, 238), (660, 326), (900, 238), (1130, 322): any blow spills them, a puddle 46 x 15 that counts as two stains; whoever runs through it leaves prints for 5 s. Refilled when the room is entered.
*States:* `lit` on `sx_kettle_open` (second row of globes, a bunch of paper flowers); `unwrapped` on `sx_day` (paper in a neat pile, the train cream and sea blue, people's faces in its windows); `one_stain` on `sx_kettle_open`: the stain at (780, 300) that Miss Crisp has left.
*Sounds:* step `tile_step`, squeak of a cloth, the hum of the globes; from above now and then a door, a dryer, laughter. Music `line`, a little brighter (+2 semitones).

### 4.6 `sx_sea` Lamplight Pier, 1920

*First sight.* Seven round windows taller than a man, in brass. All seven are shut with iron. One lamp is on, in an office, and somebody has just put the kettle on.

|x|What stands there|
|-|-|
|1850-1920|iron door; arrival x 1880|
|1700-1840|the arrival arch, center x 1770, crown y 92, black, two rails that run out of it towards the platform: here Number 9 comes in on Opening Day, **seen from the front**, as it stands in `ul_tunnel` x 1740-1900|
|1570-1690|ticket window No. 1 x 1570-1616; **the bench** x 1630-1690, rope, cushion, plate RESERVED. MISS G. CRANE. y 176-184; prop `bench_g` x 1660|
|470-1560|**the seven windows**, 140 u across, centers x 1480, 1320, 1160, 1000, 840, 680, 520 and y 116, brass rings with twelve bolts, iron shutters of five slats (sprites `shutter1..7`), pilasters with shell lamps between them; number plates 1 to 7 under them|
|1000|over window 4 the station clock, 44 u across, y 30: the only clock down here that runs, to the second|
|840-1000|shutter 4 has bent in the storm and leaves a gap as wide as a hand: a thread of green light, y 150-186; under it a saucer; prop `crack` x 1000|
|280-446|the stationmaster's office, a glass box y 92-212: desk, camp bed made like an envelope, forty-nine calendars, forty-nine bundles of paper; the telephone in its hatch x **440**, prop `seaphone`|
|150-270|stairs up, a brass handrail worn on one side only; way out x 200; rubber boots in a row|
|0-140|tube x 128, buffer stop with a lamp; from `sx_day` the mouth of the Loop|

*Unforgettable:* seven eyes, shut. The bench with the brushed cushion. After Opening Day: the sea.
*Rule of the room:* **by the timetable.** A row LUGGAGE stands on the board every 12 s, see section 9. *Breakables:* 2 crates, 2 hatboxes. *Moves:* second hand, kettle, the thread of light, a shadow that passes behind the gap. *Glows:* office, shell lamps, the clock face.
*Moods:* base, everything shut. `open` on `sx_day`, a complete second picture: seven windows full of evening sea, green gold light in seven discs on the floor (y 230-320), kelp, a school of fish that turns together, the piles of the pier and, broken into pieces by the water, the lamps of the wheel; at x 1000 the fish of the saucer. In front of it life `drift`: fish in two sizes, one jellyfish, a rowing boat's keel.
For the finale file 4 raises the shutters one by one: `vis.rise(["shutter1"], -128, 2.4)` over the mood `open` behind them, sound `shutter_rise`; each window lights its disc on the floor.
*Sounds:* the pressure of the sea (`deep_hum`), a drop on iron, the clock. Music `line`; after `sx_day` `fair`, from above, through water.

## 5. A service, step by step

State machine `line.step`: `record` > `doors` > `stop` > `doors` > `stop` > `doors` > `stop` > `platform` > `cards` > `doors` .. > `home`.

1. **Start.** The board shows five glasses as round buttons (at least 88 pt), START under them, from `sx_day` also HEAT with a big minus and plus, and Arthur's wish (section 12). A glass is *dark* (never reached), *amber* (reached, the guardian is still there: a service from here begins at his platform, so a lost guardian fight never costs the three stops before it) or *green* (open: begins at its west end). A second tap on the same glass starts. Whoever walks out west starts from the landing with the last heat. From an amber or green station: 40 ticks of black with the handcar's sound.
2. **`record`.** Tess's voice and three cards (section 10). First service: hint `sx_hint_record`.
3. **`doors`.** Nico stands at x 1838, camera fixed on x 1630, zoom 1.0. The iron plates rise one after the other (12 ticks apart, `door_iron`), the signs light up. A door is a card of 136 x 64 u in the HUD layer, hung over its opening (**needs 5** for the drawing): pictogram, name in at most two lines of 12 u, coins, and small marks: cup (rest), note (record), letter, NEW. Tap, or walk in, or ACTION in front of it. The other two plates fall. No clock runs here; the pause menu says "Saved."
4. **`stop`.** Part A or B, start at s 600, end at s 0 (s = units from the part's west end; A: x = 60 + s, B: x = 760 + s; arena 620 u wide). One line of rule for 4 s. When it is over: the coins fly into the bag, `sx_clear`, a gold arrow west; at s 20 back to the doors.
5. **`platform`** (section 6). Then Nico gets 25% of his health back.
6. **`cards`** at x 190, three large ones:

|Card|Under it|What happens|
|-|-|-|
|SEND IT UP, RIDE ON|"The bag is safe. The next section pays x1."|the bag goes into the tube (90 ticks, `tube_in`, `tube_whoosh`), XP bar fills, THROUGH falls to x1|
|RIDE ON|"Nothing is safe. The next section pays x1.25." (with the true number)|THROUGH rises by 0.25|
|GO HOME|"The bag is safe. Enough for tonight."|bag sent, result sheet (**needs 5**), landing; from Kettle Street, once `sx_hatch` is set, `int_records`|

The first time a station is opened the tube takes the bag by itself ("First one's on the house."), health is full, and the story has the word (**needs 4**).
At Lamplight Pier RIDE ON exists from `sx_day` on, and there it says: "Sunday service. Under the sea and round again." (12.4)

### 5.1 How the doors are dealt

- `u` = services finished + stations open. A kind can come up from its `u` on (table below); the first hand that can hold a new kind must hold it, with the mark NEW.
- A hand: one door *work* (fight), one door *odd*, one *rest or work*. Choice 1 of a section has the TELEPHONE among its doors in three services of four, else choice 2 has it: exactly one telephone in every section. TEA is there in choice 3 when health is under 70%. THE MAIL is there once in every section from the second on while letters are missing (file 4 may hold it back with `sx_mail_wait`).
- No kind twice in one section; no hand with three equal numbers of coins; what was chosen in this service has half the weight.
- Dealt from `seed` (saved), so a reload never shuffles.
- **Sheets:** a section draws its four kinds of inspectors first and keeps them (section 1: B F K T; later at random, H from section 3 on). LAMPS OUT comes up only with W among them, LEFT LUGGAGE only with T, a senior only of a kind that is there. So the bore never holds more than six sheets, Nico and company included; at a station the old ones are let go.
- First service, first section, fixed: TICKET CHECK or LEFT LUGGAGE; TELEPHONE, THE BARRIER or SOMEBODY LOST; TEA, LEFT LUGGAGE or TICKET CHECK (whichever was not taken).

### 5.2 The stops

`N` = the crew: 3, +1 from section 2, +1 from section 5, +1 from heat 4, at most 6. At most four kinds of fighters at once, one H (two from heat 6), two T. "Clear" means all down.

|id|Sign|Coins|From `u`|Usual time|Part|What it is|
|-|-|-|-|-|-|-|
|`check`|TICKET CHECK|2|0|55 s|A B|a crew, twice|
|`gate`|THE BARRIER|2|0|35 s|A B|hold out until it opens|
|`trunks`|LEFT LUGGAGE|2|0|30 s|A B|rolling trunks in three lanes|
|`lost`|SOMEBODY LOST|2|0|45 s|A B|walk somebody to the lamp|
|`phone`|TELEPHONE|0, a record|0|10 s|B|pick one of three|
|`tea`|TEA|0, 45% health|0|10 s|A|Mrs. Finch|
|`dark`|LAMPS OUT|2, unseen 3|1|20 or 50 s|A B|past the patrol lamp|
|`box`|SIGNAL BOX|1, CLEAR ROAD|1|25 s|B|repeat the lamps|
|`tide`|HIGH WATER|2|2|55 s|A B|a crew and a wave|
|`mail`|THE MAIL|2, a letter|2|45 s|A B|carry the sack to the tube|
|`hush`|PEOPLE ASLEEP|3|3|50 s|A|fight without waking five people|
|`clock`|TWO WATCHES|1, company|3|15 s|A B|who is right?|
|`car`|RUNAWAY|3|4|34 s|whole room|a fight on a handcar without brakes|
|`parcel`|ONE EACH|1|4|10 s|B|three parcels, take one|
|`express`|THE EXPRESS|3 or 0|5|45 s|A B|all down in 45 seconds|
|`senior`|SENIOR STAFF|3|5|55 s|A B|somebody with a department|
|`choir`|CHOIR PRACTICE|1, with 6 of 8: 2|after 4 services|25 s|A|the triangle|
|`cake`|PRIVATE PARTY|1, full health|after 6|12 s|B|once per service at most|
|`whale`|(no words, a whale)|0, any record|after 8|25 s|A|once per service at most|
|`moles`|KNOCK FIRST|the rest of the section|after 10|8 s|B|once per service at most|

Rare doors (the last four) come up in one hand of six and only from section 2 on.

**The rules, one by one.** Nothing here can hang: every stop has an end that comes by itself.

1. **`check`.** Three inspectors stand in a row at s 300, the keeper in the middle with his watch out: "Tickets, please." They wait up to 120 ticks. Nico hits first: the keeper drops the watch, nobody of the slow four attacks for 300 ticks. Wave 1: N. When one is left, wave 2: N - 1 from the west. Clear.
2. **`gate`.** A turnstile gate shuts the tunnel at s 130. HUD `BARRIER 0:40`; every man down takes 3 s off. At most 4 at once, the next one 90 ticks after a fall, from the east. At 0:00 a gong, the gate swings up, whoever still stands steps to the wall and salutes: "Mind the gap."
3. **`trunks`.** Three lanes: y 218-258, 258-300, 300-344. Every 110 ticks one lights up for 70, a trunk rolls through it from west to east: `strip`, front 230, 8%, `jump` 12. From section 3 on two lanes at once. 14 trunks, and two T at s 60 who throw hatboxes. A blow at a rolling trunk (hit in the last 26 u before it arrives) bursts it: $4 and one time in six a hat of the shelf flies onto Nico's head until the next station. Ends after the last trunk; the clerks give up.
4. **`lost`.** One of ten people (section 11) stands at s 560. He or she walks to the lamp at s 40 (`escort`, 62 u/s), stops while a foe is within 110 u, sits down when hit and gets up after 120 ticks; cannot be hurt for good. N foes in two halves, at s 420 and s 200. After 75 s the lost one runs the rest. Found people never come up again before all ten are found.
5. **`phone`.** The telephone in the niche of the pump house rings. Tess (`sx_phone_*`), three cards, one record. If three are already on, the new one replaces the oldest; the cards say which.
6. **`tea`.** Mrs. Finch with an urn on wheels at s 300. ACTION, or just stand with her for 60 ticks: 45% health, one line. She gives him a bun: he eats it by himself when he falls under 25% (+20%). One bun at a time.
7. **`dark`.** `set_darkness(0.82)`, a small light at Nico. A signalwoman walks from s 80 to s 520 and back at 50 u/s, turning takes 40 ticks; her lamp is a ring 54 x 20, 46 u in front of her; it squeaks. Two pairs of white caps stand along the wall and look the other way. Nico in the ring for 18 ticks, or running within 110 u of her: "Who goes there? With a ticket, I mean." Darkness 0.35 and N foes: 2 coins. At s 20 unseen: 3 coins. From section 3 on two lamps, half a round apart.
8. **`box`.** Three levers at x 1270, 1320, 1370, a lamp over each: red, amber, green. The lamps show a row of 3 (from 5 services 4, from 15 services 5), 34 ticks each. Repeat it with ACTION or any blow at the lever, no clock. Wrong: a buzzer, the row is shown again; after the third mistake the signalwoman does it herself, no coin. Right: **CLEAR ROAD**, every door of the next hand pays one coin more.
9. **`tide`.** Mood `wet` whatever the section. Every 480 ticks it gurgles (warn 84, look `water`), then a wave takes everybody 110 u **east** in 60 ticks, no damage, except on the two stones, (s 170, y 246) and (s 430, y 316), 74 x 30 u, or in the air. N foes, clear.
10. **`mail`.** A sack lies at s 540. Walk over it: it is on his shoulder (speed x0.75). PUNCH throws it 90 u ahead and floors whom it meets; walk over it again. Runners want it: a sack that lies there for 90 ticks with a flanker within 24 u is carried east at 70 u/s; hit him. At most 3 foes at once, the next one after 120 ticks, until it is in the tube at s 40. After 75 s two inspectors come out of the wall and carry it the last bit: "Is that for us?" (1 coin, the letter all the same.)
11. **`hush`.** Two benches and a camp bed with five sleepers at s 110, 200, 310, 420, 510, y 226: they are people from town and two inspectors off duty. All fight in whispers: barks in brackets, blows at half volume, steps without sound. A knockdown, a broken thing or a dropped weapon within 70 u of a sleeper: he stirs, a small ring shrinks over him; the second time he sits up: "What year is it?" N foes; they too try to lure Nico away from the benches (their `keep` point is 90 u off the nearest sleeper). Clear: 3 coins minus one for every two awake.
12. **`clock`.** Two inspectors with their watches out: "Six fifteen." "Six seventeen." Box with three answers: "Six fifteen.", "Six seventeen.", "Does it matter?" The one who is told he is right walks with Nico to the next station and fights (ally, 70% power); the other goes away and winds his watch. "Does it matter?": both take off their coats, a fight with two men, 2 coins.
13. **`car`.** The handcar, deck 190 x 62 u, rolls from x 1340 to x 120 at 36 u/s (34 s). The arena is the deck: `set_arena` every tick, `walk` [250, 312], everybody on it is moved along. Two foes ride with it, five more jump on from the wall, one every 330 ticks. Who falls so that he lands outside the deck is left behind and counts as beaten; Nico is caught by the rail (5%). Trunks lie on the rails at x 1080, 800, 520, 260: a strip at the deck's front edge warns 90 ticks; a blow there knocks the trunk away, otherwise a bump: everybody on the deck falls, 5%. At x 120 the buffers.
14. **`parcel`.** A counter, three parcels, a card: TAKE ONE. HONESTLY. Contents by weight: $ (3 coins) 25, a hat for this service 20, bun 15, a record 15, `salt_cat` 10 (stands on the shelf in the landing afterwards), an alarm clock 15: it rings, N foes, 2 coins.
15. **`express`.** HUD `EXPRESS 0:45` (Relaxed 1:00). N foes, all down in time: 3 coins. At 0:00 "The six fifteen!": a handcar with four very late inspectors shoots through, strip y 218-268, front 420, 6%, takes everybody who still stands with it. No coin.
16. **`senior`.** One of twelve seniors (section 7.5) and two helpers. Clear.
17. **`choir`.** Eight inspectors sing in two rows; Nico is given a triangle. Eight rings close around his feet (`cue` `close`, 90 ticks, 84 ticks apart): PUNCH, KICK or ACTION within 9 ticks of closing. Six of eight: 2 coins, 30% health and they throw their caps.
18. **`cake`.** Somebody's birthday behind the pump house. Full health, one coin. For the rest of the service **every inspector wears a paper hat**.
19. **`whale`.** The six lamps go on one after the other. The sea leans on the tube, and the bones hum (`whale`, 12 s). Nico stands there. Then any record of the whole collection, a list with big rows. Nothing is explained.
20. **`moles`.** Kowal in a deck chair beside a hole in the wall. "This isn't work. It's a hobby." Through the hole: straight to the next station, all remaining stops of the section count as 2 coins each.

### 5.3 Knock-out, saving

- **Knocked out:** white caps bend over him, 60 ticks, black. He wakes on the bench in the landing, full health, **with a luggage label on his jacket** (texts in 14.4). Half of the bag's XP, cash and tickets was "in his pockets" and is paid, the rest is gone. Records of this service, bun and company are over. No other penalty, no defeat menu. It counts as a service.
- **Saved** at every hand of doors, on entering a station, when a platform is clear, and after the tube. Closing the browser in a stop: the same hand of doors again, same signs, health and bag of that moment.
- Loading into `sx_bore` or a station with no service running puts him in the landing.

```json
"line":{"on":true,"step":"doors","from":"landing","sec":2,"stop":1,"seed":48213,"hand":["phone","gate","lost"],"took":["check","trunks"],
 "bag":{"coins":5.0,"xp":305,"cash":70,"tickets":3},"through":1,"rec":["insomnia","parades"],"hp":143,"bun":1,"ally":"","clear_road":false,"heat":0,"wish":"","used":["cake"]},
"line_ever":{"services":7,"depth":5,"bag":616,"heat":0,"late":0,"lost":["runner"],"heard":["insomnia","parades"],"seen":["check","gate"],"labels":2}
```

## 6. The platforms

First time: the guardian (section 8). Later one of these, never the same twice running at one station:

|id|Weight|What|Coins|
|-|-|-|-|
|`rush`|5|two waves, N + 1 and N, under the rule of the room (4.3 to 4.6)|3|
|`guard`|3, once per service|the guardian again, for the pleasure of it: 60% of the health, all phases; "Again? With pleasure."|4|
|`quiet`|2, never two in one service|nobody fights; the platform is alive (six inspectors at work, one asleep, one with a mop); 30% health instead of 25|1|
|`dodgers`|from `sx_day`: takes the place of `rush`|fare dodgers, section 12|3|

Kinds: Salt Street B K H T, Canal Low Level B F K W, Kettle Street B F H T, Lamplight Pier B F K H.
`rush`, arena 640 u around the rule: `sx_salt` x 380-1020, `sx_canal` x 560-1200, `sx_kettle` x 420-1060, `sx_sea` x 760-1400. The first wave stands there and works (sweeps, carries, polishes) until Nico is within 160 u.
Lamplight Pier's `guard` is the timetable drill (9.6).

## 7. The inspectors (gang `insp`, "The Inspectors")

People who had nowhere to go when Line 4 shut in 1971. Somebody gave them a cap and a timetable. They have checked the tickets of a line without passengers for seventeen years, and here comes one, without a ticket.

**Common look.** Railway blue `#22304a`, collar, cap band and piping signal red `#c8302e`, brass buttons, an enamel number on the chest, one darned sleeve each. **The cap has a white top** (summer issue of 1939): in the dark one sees six white caps. All between 40 and 65, no two built alike, skin tones as mixed as the city. Shoes polished, socks not.

### 7.1 The six

|Kind, sheet|Who|Look|Built on|Differs from it|
|-|-|-|-|-|
|B `insp_brawler`|ticket inspector|knee-length coat, open; belly, gray mustache; ticket punch on a chain in his right hand, leather pouch; No. 7|archetype `brawler`|last blow `insp_punch` instead of `e_hook`|
|F `insp_flanker`|runner|thin woman, short jacket, rolled trousers, canvas shoes, satchel; cap back to front, whistle in her mouth; No. 12|`flanker`|speed 112; may attack between the minutes|
|K `insp_blocker`|barrier man|broad, 60, waistcoat; holds a red and white barrier 44 u long with a little lantern and the plate WAIT; No. 3|`blocker`|`insp_gate`: puts the barrier down, a step forward, pushes|
|H `insp_heavy`|porter|shirt sleeves, leather back frame with **two** strapped trunks, neck like a post; No. 14|`heavy`|from behind the trunks take the blow (half damage) until 60 raw damage has burst them: $6, a hat, and he is a third quicker|
|W `insp_weapon`|signalwoman|oilskin cape, long pole with a lamp, red glass to the front; No. 21|`weapon`, weapon `signal_pole`|her lamp is a real light (radius 60) in dark stops|
|T `insp_thrower`|luggage clerk|sleeve garters, eyeshade under his cap, spectacles, a tower of hatboxes; No. 40|`thrower`, throws `hatbox`|whoever is hit wears what was in it, see below|

```json
"insp_punch":{"anim":"punch_c","startup":16,"active":4,"recovery":26,"power":10,"x":[4,34],"z":[14,44],"depth":8,"hitstun":30,"kb":170,"launch":130,"knockdown":true,"sfx":"ticket_punch","telegraph":true,"hitstop":6},
"insp_gate":{"anim":"swing","startup":18,"active":6,"recovery":26,"power":8,"x":[2,46],"z":[6,46],"depth":14,"hitstun":24,"kb":260,"sfx":"weapon_hit_metal","telegraph":true,"hitstop":5},
"signal_pole":{"name":"Signal Pole","family":"long","attack":"swing_long","power":12,"durability":22,"throw_power":10,"throw":"spin"},
"hatbox":{"name":"Hatbox","family":"throwable","attack":"","power":0,"durability":1,"throw_power":9,"throw":"break"}
```

**Hats fly.** A hatbox that hits puts its hat on the head it hit, friend or foe, for the rest of the stop: bowler, bonnet with cherries, fez, sou'wester, top hat, straw hat, nightcap, a lampshade. Nothing but a picture on the head anchor. A clerk who hits a colleague: "It suits you. Keep it."

### 7.2 Their one trick: the minute

*One of them has the watch.* A round watch, 16 u, floats over his head; its hand goes round once in **240 ticks** (Relaxed 300). For the last 36 ticks it glows and a station gong strikes softly. Then, for a window of **50 ticks**, up to three of them may start an attack at the same time (Relaxed 2). Between the minutes B, K, H and W start nothing: they walk to their places, pull down their jackets, look at the floor for rubbish. Only F and T may attack at any time, one of them at once.

- **Floor the one with the watch** and there is no minute for 300 ticks: "Who has the time?" Then the next man in the row takes it, and the two nearest argue about what it says. Each man can have it once; the last man standing always has it.
- **GUARD in the window** stops all three (they are honest: they come from the front, one step apart).
- *They never touch a man who is down.* From the moment Nico falls until 40 ticks after he stands up nobody starts an attack; the watch stands still meanwhile.
- In code: `core/punctual.gd`, about 130 lines, a sister of `manners.gd`: `keeper`, `t`, `allow(enemy) -> bool` asked by `room.request_token` before the ordinary cap, cap 3 inside the window; draws the watch.

### 7.3 How their kindness shows

|When|What they do|
|-|-|
|Nico lies on the floor|the nearest takes his cap off until he is up|
|Nico has less than 20% health, once in a stop|"Sit down a minute. It's allowed." 150 ticks nobody attacks|
|a colleague has gone down|the next one lays his cap over his face, so that the lamp does not bother him|
|something lies about|whoever waits picks up litter and puts it in his pocket|
|a B is beaten|sits up against the wall and says thank you; he does not vanish while the screen shows him|
|Nico is dizzy|K holds his barrier in front of him: "One at a time, gentlemen."|
|knock-out|they carry him up; the blanket on the bench is tucked in|

### 7.4 What they shout

`says`, per kind; at most one bubble at a time, chance 0.3 per attack. **Never "sir".**

```json
"says":{
"brawler":["Tickets, please.","No ticket? Then it's the other thing.","Seventeen years of tickets. Never once a passenger.","That's a fine of fifteen cents. And this.","Valid for one fall. No return.","Nothing personal, young man. It's in the booklet.","Please keep your receipt.","Section nine. Riding for free. Oh, I've waited for a section nine."],
"flanker":["Express! For you!","Left side, please. Overtaking.","Telegram. It says ow.","Sign here. And here. And here.","I'm not late. You're early.","No running on the platform! I have a permit.","Behind you, young man. Always behind you.","I ran this line before there was a line."],
"blocker":["Barrier's down, young man.","Please wait behind the line.","Authorized persons only. That's me.","Exact change only.","One at a time. You're the one.","It opens in the morning. Down here that takes a while.","You'll want the other line.","I've stood here since '71. My feet say hello."],
"heavy":["This side up, young man.","Fragile. That's you.","I'll get that for you.","Mind your back. I can't mind mine.","Heavy? No. Heavy is upstairs.","Carry your bags? Carry you?","No tip. Nobody ever does.","That's one piece of luggage too many."],
"weapon":["Red means stop, young man.","That was amber at best.","Stand still for the lamp.","Obstruction on the line! It's wearing yellow!","I've stopped trains with this. I would have.","A swinging light means danger. It's in the name.","Can you see me? Everybody can see me.","Next signal is a loud one."],
"thrower":["Is this yours?","Unclaimed since 1954. Catch!","One hat, brown, gentleman's. Heads up.","Thirty days are over. It's nobody's now.","Describe it first! Too late.","Here's your receipt. Here's your hat.","There's more in the back. There's always more.","If it fits, it's yours."]},
"keeper":["On the minute, everybody.","Now.","And... service.","Six fourteen. Go."],
"no_time":["Who has the time?","The time! He had the time!","We're running late!","Nobody move. It isn't any time."],
"argue":[["I make it six fourteen.","Six fifteen."],["That's a wedding watch.","It was a good wedding."],["Mine stopped.","Then it's right twice a day."],["Is that the big hand?","It's the only hand."]],
"down":["Give him a moment.","Caps off.","Take your time, young man.","Nobody write that down."],
"low":["Sit down a minute. It's allowed.","You look like February. Breathe.","Somebody fetch a chair. No? Then stand, but slowly."],
"beaten":["Thank you. I needed to sit.","That was very clear.","I'll put it in the book.","Finally. Somebody with opinions.","Tell them I held out till quarter past."],
"cleared":["Mind the gap.","The way is that way, young man.","Safe travels. You're still in the wrong."],
"whisper":["(Tickets, please.)","(Ow.)","(Not so loud. That one's got the early shift.)","(Sorry.)","(You sorry? I'm sorry.)","(Good night, young man.)"]
```

### 7.5 Seniors (stop `senior`)

Kind from the table, health x2.2, own hat, name on the bar, one trait: `quick` speed x1.35; `iron` blows without a knockdown do not stop him; `calls` at half health two more; `twice` gets up once with 30%; `loud` his bark pushes everybody within 70 u by 60 u, warn 40; `soft` his blows do half but heal his helpers.

|Name, department|Kind, trait, hat|Says first|
|-|-|-|
|Mr. Pettibone, Lost Umbrellas|K `iron`, a small open umbrella for a hat|"Forty-one black ones. Is yours black?"|
|Miss Quigley, Complaints|F `loud`, feather hat|"I have nine about you already."|
|Mr. Dunmore, Delays|H `twice`, nightcap|"I'd have come sooner."|
|Mrs. Oakes, Refreshments|T `soft`, cook's cap; throws buns (a `hatbox` with another picture)|"Eat! Then we'll see."|
|Mr. Lamb, Night Shift|W `quick`, two caps|"Good morning. Is it?"|
|Miss Tilly Marsh, Announcements|B `loud`, headset|"ATTENTION. This is going to hurt."|
|Mr. Holloway, Lost Children|H `soft`, sailor's cap|"Did you lose your mother, young man?"|
|Mrs. Fitch, Season Tickets|B `twice`, fox fur|"Yours ran out before you were born."|
|Mr. Sprague, Stairs|K `quick`, helmet|"Up is closed. Down is closed."|
|Miss Penhallow, Platforms|W `iron`, bonnet|"You're standing on my line."|
|Mr. Ashby, Forms|T `calls`, green eyeshade; throws inkpads (the same)|"In triplicate."|
|Mr. Tibbs, Mice|F `calls`, a mouse on his cap|"Don't step on anybody."|

## 8. The three guardians

Rules as in Act IV: plain hitting beats each; the trick is the quicker, funnier way; no prompt needs more than the stick and one button; autosave before each; `band` numbers for strong saves. Health counts at tier 6 and is scaled with `tiers.hp[t] / 3.0`. In a guardian's fight the watch rule rests. Each head `extends Act4Boss`, 120 to 160 lines. The scene before and after is file 4's; the last bubble below is the fight's own last word.

|id, name, title|Sheet|Health|Speed, height|Time|
|-|-|-|-|-|
|`boggs`, Wendell Boggs, "Head Porter"|`insp_heavy` at 1.08, cap with gold band, No. 1, no trunks on his back|900|52, 56 u|80 to 110 s|
|`reed`, Miss Reed, "Signals"|`insp_weapon` with a yellow sou'wester|620|76, 48 u|75 to 100 s|
|`crisp`, Miss Enid Crisp, "Inspector-in-Chief"|own sheet: 58, tall, gray bun, white gloves, coat without one crease, ticket punch on a ribbon|720|96, 50 u|80 to 110 s|

### 8.1 Wendell Boggs (`boss_porter.gd`, `sx_salt`, arena x 220-1180): give him luggage

He has carried other people's bags all his life and cannot let one fall. **Any trunk that comes his way, he catches.** Three trunks (`trunk`, exists) stand at (520, 300), (760, 250), (980, 316); when fewer than two are left he fetches the next from the mountain.

|State|When|What|
|-|-|-|
|`stalk`|default|52 u/s; `e_heavy_punch` (3, under 46 u); `boggs_lift` (2, under 30 u): startup 24, lifts Nico, carries him 120 u in 70 ticks and sets him down, 9 power: "This way, young man."|
|`roll`|every 330 ticks, over 90 u away|picks up the nearest trunk (40 ticks), lane of Nico marked (26 u deep, warn 72), trunk rolls at 190 u/s, 9%, `jump` 12. It stops at the arena's end and is a trunk again|
|`manners`|a salt passenger stands in that lane between them|puts the trunk down again: "Not with Mrs. Abernathy there." 100 ticks open|
|`loaded`|a trunk reaches him: thrown by Nico (it is a carry weapon), or slid by a blow at it (a blow slides a standing trunk 150 u at 200 u/s)|catches it: "Got it. Where to?" Arms full for 160 ticks: no guard, no attack, 30 u/s. A second trunk in that time: 160 more. **The third:** he sees nothing, walks into the nearest pillar, sits, 260 ticks, the trunks burst ($20)|
|`all`|first at 50%, then every 480 ticks|"All of it, then!" three trunks in three lanes, 34 ticks apart, warn 84. The lane of a passenger stays empty. One clerk (T) helps him, once|

*PUNCH alone:* hit trunks towards him, hit him. *Hint:* "He's a porter. Give him luggage." *Cover:* beside a passenger.
*Barks:* "I had it. I had it." / "Careful! That's somebody's." / "Up we go." / "Who packed this? Stones?" / "Mind the lady." *Last word,* sitting on a trunk: "Nobody ever asked where it was all going."

### 8.2 Miss Reed (`boss_signals.gd`, `sx_canal`, arena x 460-1200): stand still on red

She was on duty the night the line was shut, and nobody has relieved her.

|State|Ticks|What|
|-|-|-|
|GREEN|360, below half health 250|everybody fights. She: `reed_pole` (startup 18, active 5, recovery 26, power 11, reach 62, knockdown), and `reed_flash` every 400: a ring of light 40 x 16 follows Nico for 40 ticks and stands for 48, whoever is still in it is dizzy for 60. Two inspectors (B, F) with her, new ones up to six in all|
|AMBER|60 (Relaxed 90)|bell, the amber lamp, the ropes along the deck glow; HUD lamp, 28 u, top middle|
|RED|110 (Relaxed 90)|**nobody moves.** Her people freeze in the middle of a blow. After 10 ticks of grace: whoever has moved more than 5 u, struck or jumped gets a jet from below: 8%, launched. GUARD held still is fine|
|CLEAR ROAD|150|only if Nico stood still: she lowers the pole and salutes: "Thank you." No guard, blows count x1.25, gold ring under her|

Below half: with every AMBER a wave is announced over y 290-328; with RED it runs west (push 100). *The water moves you. That is allowed.* Whoever stands in the back lane has it easier.
Nobody loses anything by standing next to her when the lamp turns: that is the good place. *PUNCH alone:* let go of everything on red. *Hint:* "Red: let go of the stick."
*Barks:* "That was amber at best." / "Red is not a suggestion." / "I saw that foot." / "Seventeen years. Not one signal passed at danger." / "Breathing is permitted." *Last word:* "Is this... Are you the relief?"

### 8.3 Miss Enid Crisp (`boss_crisp.gd`, `sx_kettle`, arena x 300-1240): make a mess

She has kept a station perfect for a morning that never came. She guards almost everything (0.8) and is quicker than Nico. **She cannot bear a stain.**

|State|When|What|
|-|-|-|
|`correct`|default|96 u/s, guard 0.8, answers a guarded blow with `crisp_glove` (startup 14, active 4, recovery 24, power 9, reach 36, knockback 220); `crisp_clip`: three clips of the punch, startup 10, 14 ticks apart, 5 power each, reach 34|
|stains|always counted, at most 6|every fall on the tiles (Nico's too: "Now look what I've made you do."), a spilled bucket 2, ten wet footprints 1, a burst crate 1. HUD under her bar: SPOTLESS, five little tiles that go gray|
|`wipe`|2 stains or more, or 1 that is older than 6 s|walks to the nearest one at 130 u/s, kneels, cloth out, 84 ticks: no guard, cannot be knocked over, full damage. Then the next one|
|`spotless`|no stain for 12 s|straightens her gloves: her next blow is `crisp_glove` with a knockdown|
|`gentlemen`|at 50%|"Gentlemen. The floor." Two B with mops (errand `mop`, 60 ticks a stain) clean for her; hit them|

*PUNCH alone:* PUNCH at a bucket spills it. *Hint:* "She can't leave a stain alone. Buckets help."
*Barks:* "Feet." / "Not on the grout." / "Do you know what this took?" / "We open Saturday." / "I have ONE rule. It's a long one." *Last word.* She kneels before the last stain (780, 300), cloth in hand, and does not wipe: "...Leave it. It looks like somebody's been here."

## 9. The 6:15 (Arthur Day, `boss_arthur.gd`, `sx_sea`, arena x 470-1560)

**The idea.** Nobody hits a man of 74. The opponent is his timetable, and it has never been one minute late. Make it late. For forty-nine years he has rung the winding house at 6:15 on the dot, and nobody ever had to wonder. The first evening he is late, the telephone rings **him**.

*Look.* Navy frock coat gone green at the seams, gold on the cap, white mustache, watch on a chain, the green flag rolled under his arm like a loaf. Rubber boots.

### 9.1 What one sees

- **The board,** top middle, 300 x 60 u, black flaps with cream letters (**needs 5**; `flap_board`): the clock on the left in large figures, beside it the next three rows: time, service, state (empty, ON TIME, LATE 1, CANCELLED).
- **Under it 15 little lamps: A QUARTER OF AN HOUR IN HAND.** That is his bar (`hud.set_bulbs(15, 15)`). A minute lost puts one out.
- **One minute is 300 ticks.** The clock starts at 5:45. Everything he announces happens when the second hand stands at the top, not one tick earlier or later.
- **Follow Arthur.** He always walks (62 u/s, y 236) to where the next row will be worked, and looks at his watch at every full minute. If he is out of the picture a gold arrow shows the way. So man, job and Arthur are in one place.

### 9.2 The rows

300 ticks before its time a man comes out of the wall and works at his spot (errand); a little clock over his head fills with gold.

|Row|Man, spot|When it is ON TIME|
|-|-|-|
|LUGGAGE|H, x 1500|a trolley of trunks rolls west through the lane Nico stands in 72 ticks before the minute: strip 30 deep, whole arena, front 250, 10%, `jump` 12|
|TEA|B, x 620|everybody in uniform gets 20% health and stands there with a cup for 120 ticks, not fighting. Nico, if he is within 40 u of the hatch, gets one too (10%)|
|WINDOWS|F, x 1160|the shutters are tested: water through the seams, four rings 40 x 16 around and before Nico, 90 u apart, warn 72, launched, 7%|
|ROLL CALL|K, x 1320|four of them march from west to east through Nico's lane in step: strip 34 deep, warn 84, front 130, push 90, 5%: "Left. Right. Mind the gap. Left."|
|LAMPS|B, x 840|`set_darkness(0.7)` for 480 ticks; Arthur carries a lantern|
|RELIEF|F, x 1000, the gong|two fresh inspectors, never more than five on the platform|

|What Nico does|What it costs him|
|-|-|
|one blow at the man with the clock|row LATE, **1 minute**; the man takes off his jacket and joins the fight. Arthur does the job himself: 150 ticks at the spot, then it happens after all|
|the man lies on the floor before his time|row CANCELLED, **2 minutes**|
|**asks Arthur a question** (ACTION, or PUNCH or KICK, within 44 u of him)|he stops, turns, answers completely, 150 ticks: **1 minute**, and what he was mending waits. Then none for 480 ticks ("One moment, please.") |
|a blow that would hit Arthur|becomes a question; is there none just now, he has already stepped aside: "You're early, young man."|

He is a stationmaster. He has waited forty-nine years for somebody to ask.

### 9.3 How it runs

|Phase|Begins|What|
|-|-|-|
|1 WEEKDAY|5:45|three inspectors (B, F, K) who strike **on the full minute** (rule 7.2, the station clock has the watch). Rows 5:47 LUGGAGE, 5:49 TEA, 5:51 WINDOWS, 5:53 LUGGAGE, 5:55 ROLL CALL, 5:57 RELIEF|
|2 RUSH HOUR|8 minutes in hand, or 5:58|"Rush hour. Excuse me." A row every 450 ticks, by turns west and east of the clock: LAMPS, LUGGAGE, TEA, WINDOWS, ROLL CALL, LUGGAGE, RELIEF, and round again. Four inspectors|
|3 LATE|no minute left|9.4|
|6:15 with minutes left|clock|he sets out for the telephone at 6:11 (78 u/s) and lifts it on the stroke. If a question keeps him so long that the stroke finds him on the way, he is LATE at once, whatever is still in hand. Otherwise: "Lamplight Pier station. Platform clear. Is she running?" ... "Thank you. Good night." Then: "One more service, please." The clock goes back to 6:00, at most 8 minutes in hand, the next time at most 4. The third time he is late by himself: he was feeding the fish|

Time: 65 s for somebody quick, about two minutes for most, never more than five. Only Nico's own health can lose it. Retry: his platform (glass *amber*), from the start.

### 9.4 LATE, step by step

1. The last lamp goes out, `clear_arena()`. The flaps race, 10 ticks a minute, and stop: **6:15 TELEPHONE**. All inspectors turn to the clock, stand straight, stop fighting (they become NPCs).
2. Arthur stands far from the telephone; if he is nearer than 300 u he is walking to x 1000 while the flaps race. He looks at the clock, at his watch, at the office. Bubbles `arthur_late` 1 to 4.
3. 120 ticks nothing. The row changes: **LATE 1**. LATE 2.
4. **The telephone rings.** It has never done that. Bubbles 5, 6. Nico can walk (`set_calm`), hint "Answer it.": ACTION or PUNCH at x 440 and he holds the receiver out of the hatch. After 8 s Arthur goes by himself, and for the first time anybody can remember he runs.
5. Bubbles 7 to 9. Arthur takes his cap off.
6. Behind him, one after the other, clack, clack, every row on the board changes to LATE, twelve rows, and he does not turn round. Gold word `LATE`, 90 ticks. `boss_arthur`, `sx_sea_open`, then file 4 goes on (`beaten_arthur`).

```json
"arthur_late":[["arthur","It is quarter past."],["arthur","I'm not at the telephone."],["insp","What do we do now?"],["arthur","I don't know. It hasn't come up."],
 ["insp","It's ringing. It doesn't do that."],["insp","It's for you, sir. It can only be for you."],
 ["arthur","Lamplight Pier station."],["otis","Winding house. It's six seventeen. We got worried."],["arthur","...I beg your pardon. I'm late."]],
"arthur_ask":[[["nico","Is this the train to the sea?"],["arthur","It is. Line 4. The sea is included."]],
 [["nico","Which platform?"],["arthur","There is only the one. It's the right one."]],
 [["nico","When's the next train?"],["arthur","Six fifteen. As it has been since 1939."]],
 [["nico","Do I have to change anywhere?"],["arthur","People do. Not here."]],
 [["nico","Can I bring a bicycle?"],["arthur","After nine, and if it behaves."]],
 [["nico","What if it rains?"],["arthur","We are under the sea, young man. We're used to it."]],
 [["nico","How much is a ticket?"],["arthur","Fifteen cents. I hear it has gone up everywhere else."]],
 [["nico","Why the rubber boots?"],["arthur","I don't trust it."]],
 [["nico","Is there a restroom?"],["arthur","Under the clock. The switch is outside. Mind the step. There is no step."]],
 [["nico","Does it ever get lonely?"],["arthur","The next question, please."]]],
"arthur_on_time":["On time.","To the second.","As every day.","Thank you, Mr. Boggs."],
"arthur_row_late":["Late. One minute.","That has not happened before.","We'll make it up.","I shall have to write that down.","Please don't do that. I've nowhere to put it."],
"arthur_left":{"10":"Ten minutes in hand. That is plenty.","5":"Five. A person can do a lot in five minutes.","2":"Two minutes. ...Excuse me. I need to walk faster."},
"arthur_misc":["You're early, young man.","Behind the line, please.","One moment, please.","Rush hour. Excuse me."]
```
("sir" in row 6 is the inspectors' word for Arthur, and for nobody else.) The questions come in this order; the tenth only once ever.

- *Behind the line:* if Nico stands within 40 u of him for 90 ticks and asks nothing, Arthur taps the floor with the flag and Nico is moved 60 u away, unhurt.
- *Inspectors down* sit up against the wall and watch. Boggs stands at x 1600 with his cap in his hands and does not fight (an NPC on the porter's sheet).
- *PUNCH alone:* hits the man with the clock, asks Arthur, answers the telephone.
- *Hints:* "He can't be hit. He can be asked." / "Hit the man with the little clock."

### 9.5 Numbers

`tuning.json` `line.arthur`: `minute` 300, `in_hand` 15 [12], `ask_ticks` 150, `ask_rest` 480 [360], `mend` 150 [210], `rows2` 450, `cap_again` [8, 4], `crew` [3, 4], health of his men x0.8, their tier as everywhere. New Game+: `in_hand` 18, rows of phase 2 from the start.

### 9.6 The timetable drill (from `sx_day`, his `guard` platform)

He asks for it: "I should like to practice being late." 5:45 to 6:15 once, no end at zero: how many minutes late can they make him? LATE 7 .. LATE 23, best number kept (`line_ever.late`), one coin for every 4 minutes, at most 5. At the end he writes it on the board himself, a little proud.

## 10. Records

One at the start, one behind every TELEPHONE door. At most three play; the newest is the one you hear. Each has a letter from Rosie's shelf in `int_records` (the labels are painted there). What it does must be felt in the next ten seconds. Their pictures: a round label 40 u across in its own color with the letter on it (**needs 5**: card and three little records in the HUD).

Sound: no new music. Each record plays one of the game's tracks through the tunnel's loudspeakers (bus `tunnel`: 300 to 3,400 Hz, a little crackle), at the pitch given.

|id|Shelf|Title, artist|What it does|Plays|
|-|-|-|-|-|
|`arguments`|A Arguments|"I Said Good Night and I Meant It", Loretta Bloom and the Last Word|every fourth blow that lands hits everybody within 60 u|`neon_mile` 1.0|
|`breakfasts`|B Breakfasts|"Two Eggs, No Questions", The Short Order Boys|every foe floored gives 3% health|`old_quarter` 1.05|
|`chacha`|C Cha-Cha|"One, Two, Fall Down", The Elbow Room Orchestra|whoever is floored takes everybody within 34 u with him (rule `bowls`)|`canal_market` 1.1|
|`divorce`|D Divorce (Brief)|"She Kept the Good Lamp", Dickie Fontaine and His Regrets|under 40% health blows are 60% stronger; the edge of the screen glows|`warehouse` 1.05|
|`evenings`|E Evenings Off|"Nowhere to Be by Nine", The Slow Elevators|everything that is announced on the floor warns half as long again|`safe_hub` 0.92|
|`firstflat`|F First Flat|"One Chair Between Us", Mimi Castellan|the first blow at each foe counts three times|`old_quarter` 0.95|
|`insomnia`|I Insomnia|"Counting the Neighbor's Sheep", The Overtime Four|25% faster on his feet|`neon_mile` 1.12|
|`dancing`|J Just Dancing|"Mind My Good Shoes", Sister Pearl and the Linoleum|blows 20% quicker|`canal_market` 1.0|
|`landlords`|L Landlords|"The First of the Month Mambo", The Eviction Notices|every door with coins pays one more|`uptown` 1.1|
|`mother`|M Mother, Mine|"It's Past Eight and I've Called You Twice", Agnes Dray|once per service: knocked out, he gets up again with 50%|`safe_hub` 1.0|
|`trams`|N Night Trams|"Last Stop, My Street", The Transfer Tickets|what he throws flies twice as far and hits everybody on the way|`underline` 1.12|
|`onemore`|O One More|"One More and I'm Getting My Coat", Fats Corrigan|each blow in a row without a pause of 2 s: 4% more, up to 80%|`neon_mile` 1.06|
|`parades`|P Parades|"Mind the Tuba", The Ninth Ward Fire Band|every 12 s a blast from the loudspeakers: foes within 170 u are pushed back and stunned for 1 s|`fair` 1.0|
|`quiet`|Q Quiet, Please|"Not a Word, Not a Trombone", The Library Quartet|the first 6 s of every stop nobody attacks|`safe_hub` 0.85|
|`rain`|R Rain|"That's Not Rain, That's Upstairs", The Bucket Sisters|water, icicles and trunks do not touch him; foes twice as hard|`floodgate` 1.08|
|`sundays`|S Sundays|"Pass the Potatoes, Father Dunn", St. Barnaby's Men|every third foe drops something to eat (8%)|`old_quarter` 1.0|
|`microphone`|T Tess|"Testing, Testing, It's Me", T. Navarro, aged nine|every 14 s a small voice says good evening: all foes look up for 2 s|`title` 1.15|
|`uncles`|U Uncles|"Uncle Morty Sits Down", Morty and the Sofa|the first blow of every stop that would floor him does not|`ironworks` 0.95|
|`weddings`|W Weddings|"Somebody Hold My Shoes", The Rented Tuxedos|the smallest of every crew changes sides for that stop|`fair` 1.12|
|`kettle`|K Kettle Street|"Walk Me West", Walter Moss, at the shop piano|rare, from `sx_day`, if Walter is out of the lift (`quest:harold3=done`): they take their caps off; one of every crew goes home at once, and stations heal fully|`walk_me_west_piano` 1.0|

Not together in one hand: `divorce` and `mother`. `mother` and `kettle` once per service. A hand never offers what is playing.

```json
"captions":{
"rec_arguments":[["tess_radio","A, for Arguments. My mother never lost one. Every fourth word is for the whole room.",4.4]],
"rec_breakfasts":[["tess_radio","B, Breakfasts. Floor somebody, feel better. It's not a philosophy, it's an egg.",4.4]],
"rec_chacha":[["tess_radio","Cha-cha. One goes down, his partner goes down. That's why I don't dance it.",4.2]],
"rec_divorce":[["tess_radio","Divorce, brief. It gets better the worse you feel.",3.6]],
"rec_evenings":[["tess_radio","Evenings Off. Whatever's about to hit you takes its time about it.",4.0]],
"rec_firstflat":[["tess_radio","First Flat. The first one always hits hardest. ...I'm talking about rent.",4.2]],
"rec_insomnia":[["tess_radio","Insomnia. You won't sit still for a minute. I know the feeling, I work nights.",4.4]],
"rec_dancing":[["tess_radio","Just Dancing. Quicker hands. Don't step on anybody you don't mean to.",4.0]],
"rec_landlords":[["tess_radio","Landlords. Everything pays more. Somebody ought to get something out of that shelf.",4.4]],
"rec_mother":[["tess_radio","Mother, Mine. It works once. Then you get up, like everybody else.",4.0]],
"rec_trams":[["tess_radio","Night Trams. Whatever you throw keeps going. Mind who's at the next stop.",4.2]],
"rec_onemore":[["tess_radio","One More. The longer you don't stop, the better it gets. That's how I lost a Thursday.",4.6]],
"rec_parades":[["tess_radio","Parades. There's a tuba in it. When it comes, be glad it's on your side.",4.2]],
"rec_quiet":[["tess_radio","Quiet, Please. They'll stop to listen. You get about six seconds.",3.8]],
"rec_rain":[["tess_radio","Rain. It falls on everybody but you. Somebody has to be lucky.",3.8]],
"rec_sundays":[["tess_radio","Sundays. Somebody always sends you home with a plate.",3.4]],
"rec_microphone":[["tess_radio","Who put that in the pile? That's me. I was nine. ...They do listen, though.",4.4]],
"rec_uncles":[["tess_radio","Uncles. Once he sits, nobody moves him. First fall every time is on the house.",4.4]],
"rec_weddings":[["tess_radio","Weddings. Somebody always ends up on the wrong side of the aisle. Be nice to him.",4.4]],
"rec_kettle":[["tess_radio","K, for Kettle Street. Mr. Moss played it for us. They'll take their caps off. Let them.",4.6]],
"sx_phone_1":[["tess_radio","Kettle Street After Dark. You're my only caller with an echo.",3.4]],
"sx_phone_2":[["tess_radio","You sound like you're in a drainpipe.",2.6]],
"sx_phone_3":[["tess_radio","Still in one piece? Good. Pick one.",2.6]],
"sx_phone_4":[["tess_radio","Somebody just called about tapping in the pipes. I said mice.",3.4]],
"sx_phone_5":[["tess_radio","Eat something. That's from Dot. The record's from me.",3.2]],
"sx_phone_6":[["tess_radio","Ten seconds to the news. Choose.",2.2]],
"sx_phone_7":[["tess_radio","I'm not worried. I'm asking.",2.4]],
"sx_phone_8":[["tess_radio","I moved the needle over your street. Did you hear it? I heard you knock.",3.8]]}
```
(`sx_phone_8` only from `sx_hatch` on. Row 1 is the first ever; then by turns.)

## 11. Somebody lost: ten people

Stop `lost`. Each has a face from town (existing sheet, a hat on it), three boxes when found, one bubble on the way, one box at the lamp, and leaves something on the shelf in the landing (ten little things, 12 x 12 u). At the lamp a rope ladder with an inspector on it: "Up here, please. No charge."

|id|Who, sheet|Leaves|
|-|-|-|
|`runner`|marathon, number 88, headband; `townb`|the number 88|
|`tuesday`|man with a briefcase; `towna`|the form, in triplicate|
|`tour`|visitor with a camera; `townd`|a map of another city|
|`groom`|bridegroom, flower; `townc`|the flower|
|`plumber`|plumber, helmet; `yard_brawler` as NPC|a bill: LEAK, LARGE|
|`mime`|mime, bowler; `townb`|nothing, on a small stand|
|`census`|lady from the census; `towna`|the sheet: OCCUPANTS, NOBODY (26)|
|`courier2`|a courier with a parcel; `townc`|a phonograph needle for Tess|
|`teacher`|substitute teacher; `townd`|a whistle|
|`trainee`|a very young inspector; `insp_brawler` with a cap over his ears|his badge, FIRST DAY|

```json
"lines":{
"lost_runner":[["lost_runner","happy","Number 88! Am I winning?"],["nico","neutral","You're alone."],["lost_runner","happy","So I'm winning!"]],
"lost_runner_done":[["lost_runner","surprised","That's the finish? I thought there'd be more people. And a sky."]],
"lost_tuesday":[["lost_tuesday","neutral","I only asked where the exit was. They gave me a form."],["nico","neutral","When was that?"],["lost_tuesday","sad","Tuesday. Is it still Tuesday?"]],
"lost_tuesday_done":[["lost_tuesday","happy","Exit. There it is. Section four, line two. They were right all along."]],
"lost_tour":[["lost_tour","neutral","This isn't the wine cellar tour, is it."],["nico","neutral","No."],["lost_tour","neutral","I did think the guide was rough with people."]],
"lost_tour_done":[["lost_tour","happy","Best tour so far. No wine. But the whale was very well done."]],
"lost_groom":[["lost_groom","surprised","Is it two yet? I'm getting married at two."],["nico","neutral","It's nine at night."],["lost_groom","happy","Then she's just putting her shoes on. Come on!"]],
"lost_groom_done":[["lost_groom","happy","How's my hair? ...No. Don't tell me. She will."]],
"lost_plumber":[["lost_plumber","neutral","Somebody called about a leak."],["nico","neutral","That's the sea."],["lost_plumber","surprised","...I'm going to need a second man."]],
"lost_plumber_done":[["lost_plumber","neutral","I'll write it up. Under 'cause' I'm putting 'moon'."]],
"lost_mime":[["lost_mime","neutral","..."],["nico","neutral","There's no wall there."],["lost_mime","sad","..."],["nico","neutral","My mistake. There's a door, though. Here."]],
"lost_mime_done":[["lost_mime","happy","..."]],
"lost_census":[["lost_census","neutral","City census. How many people live down here?"],["nico","neutral","Nobody."],["lost_census","neutral","That's what they all say. I've counted twenty-six of them saying it."]],
"lost_census_done":[["lost_census","neutral","And you, young man? Do you live anywhere?"],["nico","happy","Yeah. I do."]],
"lost_courier2":[["lost_courier2","angry","Package for Kettle Street. I've been up and down. There IS no door."],["nico","neutral","You're under it."],["lost_courier2","neutral","...I'm not climbing. It's not in the rate."]],
"lost_courier2_done":[["lost_courier2","happy","You take it. You look like you know the way home."]],
"lost_teacher":[["lost_teacher","neutral","We were two when we came down. We are still two. I count all the time."],["nico","surprised","Who's the other one?"],["lost_teacher","happy","You are. Hold the rope, please."]],
"lost_teacher_done":[["lost_teacher","neutral","One. Two. Nobody's missing. You have no idea how rarely that happens."]],
"lost_trainee":[["lost_trainee","neutral","They told me to stand here and look official. That was in March."],["nico","neutral","You can stop now."],["lost_trainee","surprised","Is that an order? I've never had one before."]],
"lost_trainee_done":[["lost_trainee","happy","I'm going to tell everybody I was relieved. By a man in a yellow jacket."]]},
"bubbles":{"lost_walk":[["lost_runner","On your left!"],["lost_tuesday","Is this still section four?"],["lost_tour","And on the right?"],["lost_groom","I have the ring. I have the ring?"],["lost_plumber","Whoever did this grouting should be ashamed."],
 ["lost_mime","..."],["lost_census","Twenty-seven."],["lost_courier2","That's extra."],["lost_teacher","No running. Unless they run."],["lost_trainee","Am I helping?"]]}
```
After the tenth: the stop goes on with people already found, who have got lost again: "I know. I know. Don't tell anybody."

## 12. After Opening Day (`sx_day`): the roles turn round

Nico gets a cap (**needs 5**, `hat_inspector`, a size too big) and Arthur's sentence that he may now check instead of being checked (**needs 4**). The inspectors are colleagues. The passengers are the city, and part of it does not pay.

### 12.1 Fare dodgers

In every ordinary stop and in `rush` (now `dodgers`) the foes are people from the gangs of the city: `dogs rats yard saints grays moles`, in the Loop also `desk strands`; two gangs a section, two kinds of each, no watch rule, each gang with its own old habits. Nico opens every fight himself: `["nico","Tickets, please."]`. Each answers once; whoever is beaten buys one: 15c, float text TICKET.

```json
"dodge_says":{
"dogs":["My dog ate it.","We're a group. We get a discount.","Ticket? I thought this was a party."],
"rats":["I've got fish. Does fish count?","We swam in. That's free."],
"yard":["I paid taxes. Once.","Take it off my wages. What wages?"],
"saints":["I'm on the list.","This jacket IS the ticket."],
"grays":["I'm with security.","Whose? ...That's a good question."],
"moles":["We dug half of this. You owe us.","Kowal said it's fine. Kowal's retired."],
"desk":["The ticket is on its way up, sir.","One does not carry paper, sir."],
"strands":["Ladies and gentlemen: my ticket has disappeared!","Behind your ear! No? The other ear!"]},
"dodge_beaten":["One. Adult. Return, please.","Fifteen cents? I'd have paid that.","Do you take buttons?","OK. OK. Two. One's for him."]
```

### 12.2 Four doors change

|Door|New sign|Rules|
|-|-|-|
|`gate`|THE TURNSTILE, 3|Nico stands at the turnstile, s 300. Ten people come from the east, 96 u apart, 46 u/s, over their heads a ticket (picture) or a sentence. Four have none. ACTION or a blow within 40 u stops one. Right: he pays, or he runs (every second one: catch him before s 0). Wrong: "Mine's right here, dear." HUD `WITHOUT 2/4`. Four: 3 coins, three: 2, else 1. Every sentence is a harmless excuse: "My wife has it." / "I AM the wife." / "I'm only looking." / "I got on at the sea." / "What's a ticket?" / "It's in my other pants."|
|`hush`|LAST CALL, 3|the same five sleepers, on each coat a big label with a station. A voice calls one: "Canal Low Level!" Tap the right one on the shoulder (ACTION, or PUNCH: his hand stops an inch off) within 8 s. Wrong: "Is this the Canal?" "No." "Then why are you here?" Five calls, one coin for each two right, at most 3|
|`dark`|WHO'S THERE, 2|now Nico carries the patrol lamp (ring 54 x 20, 46 u ahead). Four dodgers stand stock-still in the dark, one between the ribs of the whale. The ring on one for 18 ticks: found. Two pay, two fight. 40 s, HUD `FOUND 1/4`|
|`express`|CLEAR THE TRACK, 3|the train is Number 9, and Otis waves|

`check`: Nico asks. `clock`: both are right, both come along (one goes home after the next stop).

### 12.3 Company

After the record a second row of three cards: WHO RIDES ALONG? Three of six colleagues with a name: Mr. Alder (B), Bea (F), Mr. Stamm (K), Boggs (H), Miss Reed (W), Mr. Finlay (T). One fights beside Nico for the whole service (tier as the foes, health x2, up again after 600 ticks, no pay for what he fells). What each is good for: Alder asks first (foes start 60 ticks later), Bea brings a sandwich every 40 s, Stamm stands before Nico when he is dizzy, Boggs catches trunks ("Got it. Got it. Got it."), Miss Reed lights the dark, Mr. Finlay puts hats on people. Barks: "Inspector Vale! Behind you!" / "Tickets, please! ...I've always wanted to say it together." / "We're four minutes late. Isn't it wonderful?"

### 12.4 The Loop: Sunday service

Behind Lamplight Pier the tunnel makes a loop under the sea and comes out again before Salt Street. So RIDE ON at the pier leads into section 5 (mood `deep`, one stop more, no station of its own), then Salt Street and so on, always westward. **Depth** = platforms cleared in one service; the best is kept and stands on the slate. Every passage of Lamplight Pier: heat +1 for the rest of the service (over 10 it goes on), THROUGH stays.
From section 5 on every section has one **notice of works** on the first sign, all doors with coins pay one more:

|Notice|What it does|
|-|-|
|FOG|darkness 0.45|
|FALLING GRIT|an icicle ring near Nico every 6 s (warn 72, 6%)|
|LUGGAGE DAY|a trunk rolls through every stop each 8 s|
|SHORT OF STAFF|two foes fewer, each 40% stronger and with x1.6 health|
|SCHOOL OUTING|two foes more, each with x0.6 health|
|NO REFRESHMENTS|no tea, no bun|
|HIGH TIDE|rule of `tide` in every stop|
|CHOIR DAY|somebody sings; everything is a tenth faster, Nico too|

### 12.5 Arthur's wish

One line on the board before each service, dealt from the ten, never the last one again. Fulfilled: 3 coins, 2 tickets, safe at once.

|id|What he writes|Counts when|
|-|-|-|
|`clean`|"Nobody on the floor at Kettle Street, please. Miss Crisp has just done it."|platform there cleared without Nico falling|
|`asleep`|"Five people asleep at the end of it. I'd like that."|`hush` or `lastcall` with all right|
|`unseen`|"Past the patrol lamp, unseen. It keeps them keen."|`dark` with 3 coins (after Opening Day: four found)|
|`thirsty`|"No tea today. We're out of cups."|a section without `tea`, once|
|`post`|"One sack to the tube. It's mostly apologies."|`mail`, no longer than 45 s|
|`through`|"The whole line without sending up. I want to see if anybody still can."|Lamplight Pier with THROUGH x1.75|
|`found`|"Bring somebody back. There's always somebody."|`lost`|
|`early`|"Fifteen seconds to spare before the train. Show me."|`express` with 0:15 or more|
|`hat`|"Catch a hat. With your head, if possible."|a hatbox hat worn into a station|
|`late`|"Make me late. Ten minutes will do. I've grown fond of it."|drill, 10 or more|

While THE MAIL has no letters left it carries ordinary post (2 coins) and stays in the deck.

### 12.6 What is still to do

Twelve letters (file 4), ten people, twenty records heard, all twenty doors seen (the board shows twenty little signs, dark or lit), depth, heat 10, Arthur's latest, the salt passengers, the lamps (18.3).

## 13. What is there after n services that was not there in the first

|Services|New|
|-|-|
|1|stove lit, first chalk stroke, notice 1; LAMPS OUT, SIGNAL BOX (new doors come earlier for whoever opens stations quickly: `u` in 5.1)|
|2|HIGH WATER, THE MAIL; notice 2: "STAFF WILL PLEASE STOP WAVING." From now on one inspector in every platform fight waves before it starts|
|3|PEOPLE ASLEEP, TWO WATCHES; the wet picture of the bore also in section 3|
|4|CHOIR PRACTICE; RUNAWAY, ONE EACH|
|5|SENIOR STAFF, THE EXPRESS; Kowal in the armchair; signal rows of four|
|6|PRIVATE PARTY|
|8|the whale|
|10|KNOCK FIRST; the salt courier among the passengers; ten mugs; notice 7|
|12|an inspector on the platform reads the newspaper of 1939 aloud: "Saturday: fair, light wind from the sea."|
|15|signal rows of five; the mop man wears galoshes|
|20|salt Tess beside the courier|
|25|the tally wall is full: somebody has begun a second one and written ROOM FOR MORE over it|
|30|the whale's brass plate says also: VISITED DAILY|

## 14. Words

### 14.1 One line per stop (4 s, HUD)

|Stop|Line|
|-|-|
|`check`|They'd like to see a ticket. You haven't got one.|
|`gate`|It opens by itself. Every man down: three seconds less.|
|`trunks`|The luggage office has lost its floor. Mind the lanes.|
|`lost`|Walk ahead of them. They stop when somebody's near.|
|`dark`|Stay out of her lamp and nobody needs to know.|
|`box`|Repeat the lamps, left to right.|
|`tide`|When it gurgles: up on a stone, or jump.|
|`mail`|Sack to the tube. {punch} throws it ahead.|
|`hush`|Five people are asleep. Fight quietly.|
|`clock`|Two watches, two opinions.|
|`car`|No brakes. Knock the trunks off the rail.|
|`parcel`|Take one. Honestly.|
|`express`|All of them down before it comes through.|
|`senior`|Somebody with a department.|
|`choir`|Hit it when the rings meet.|
|`cake`|It's somebody's birthday.|
|`whale`|Shh.|
|`moles`|There's a deck chair in the tunnel.|

### 14.2 Hints, toasts, HUD

|id|Text|
|-|-|
|`sx_hint_record`|Pick a record. It plays all the way down.|
|`sx_hint_doors`|Coins say what it pays. Tap a door, or walk in.|
|`sx_hint_watch`|They strike on the minute. Floor the one with the watch.|
|`sx_hint_tube`|What goes up the tube is safe. The rest isn't.|
|`sx_hint_through`|Ride on without sending, and the next section pays more.|
|`sx_hint_rest`|Tea first, if you're bleeding.|
|`sx_clear`|CLEAR|
|`sx_road`|CLEAR ROAD: the next doors pay one more.|
|`sx_sent`|Sent up: +{xp} XP, +${cash}, {n} tickets.|
|`sx_first_tube`|First one's on the house.|
|`sx_open_salt`, `_canal`, `_kettle`, `_sea`|Salt Street is open. / Canal Low Level is open. / Kettle Street is open. Yes, that one. / Lamplight Pier is late.|
|`sx_leave`|Leave now? Half the bag stays below.|
|`sx_found`|Found: {n} of 10.|
|`sx_wake`|Half the bag was in your pockets.|
|`sx_hat`|It suits you.|
|`sx_depth`|Depth {n}. That's a record.|
|`sx_bun`|Ate the bun.|

HUD while a service runs, under his plate: a satchel with `$` and a ticket count, under it THROUGH; top right three little records; top middle six dots of the section (stop, stop, stop, station).

### 14.3 The notice board in the junction

ACTION, one box, capitals, speaker `narrator`. The newest that fits.

|From|Text|
|-|-|
|1|NOTICE. A YOUNG MAN IN A YELLOW JACKET IS TRAVELING WITHOUT A TICKET. HE SEEMS NICE. DO NOT BE FOOLED.|
|2|NOTICE. HE HAS BEEN BACK. STAFF WILL PLEASE STOP WAVING.|
|3|NOTICE. THE DRAWING OF THE YOUNG MAN HAS BEEN CORRECTED. HE HAS TWO EARS. THANK YOU, MISS REED.|
|5|NOTICE. WHOEVER LEFT A SANDWICH OUT FOR THE YOUNG MAN: THAT IS NOT PROCEDURE. IT WAS EGG.|
|7|NOTICE. BETTING ON THE YOUNG MAN IS FORBIDDEN. THE BOX OFFICE CLOSES AT FIVE.|
|9|NOTICE. THE FINE IS 15 CENTS A RIDE. THE YOUNG MAN OWES $1.35. NOBODY LIKES TO BRING IT UP.|
|10|NOTICE. TEN SERVICES WITHOUT A TICKET. THERE IS NO PRIZE FOR THIS. MR. BOGGS HAS MADE ONE ANYWAY. SEE SALT STREET.|
|`sx_day`|NOTICE. THE YOUNG MAN IS AN INSPECTOR NOW. PLEASE STOP CHASING HIM.|
|`sx_day`, 15|NOTICE. SPEAKING TO THE WHALE IS PERMITTED. ANSWERING FOR IT IS NOT.|
|`sx_day`, 20|NOTICE. MISS NAVARRO'S PROGRAM IS TO BE TURNED DOWN DURING CHECKS. SHE WAS INFORMED. SHE TURNED IT UP.|
|`sx_day`, 25|NOTICE. LOST: ONE SENSE OF TIME. LAST SEEN 1971. FINDER PLEASE KEEP IT.|
|`sx_day`, 30|NOTICE. THE STATIONMASTER WAS FOUR MINUTES LATE TODAY. HE WOULD LIKE THIS ON THE BOARD.|
Beside it hangs the drawing of Nico, three versions: a potato with a jacket (from 1), two ears (from 3), really quite good (from 10).

### 14.4 The luggage label

Card on waking up, in turn: "LOST PROPERTY. One courier. Found at {place}. Slightly bent." / "LOST PROPERTY. One courier. Unclaimed." / "LOST PROPERTY. The same courier." / "THIS SIDE UP. We mean it this time." / "FRAGILE. We found out." / "HELD FOR THIRTY MINUTES. Nobody came. He snores." / "RETURN TO SENDER. Sender says keep him." / "PAID IN FULL. He hadn't. We passed a hat around."

### 14.5 Mrs. Finch

Urn, white apron over the uniform, cap on a hook. One line a visit, in turn.
```json
"finch":[["finch","neutral","Sit. Nobody checks tickets at my table."],
["finch","neutral","Milk first or last? Careful. People have been asked to leave."],
["finch","neutral","You're bleeding on my saucer, dear. Drink up."],
["finch","neutral","I was hired for a thousand cups a day. You're the third this week."],
["finch","neutral","The buns are from Tuesday. I won't say which one."],
["finch","sad","They mean well, you know. They've just never had anybody to mean it to."],
["finch","neutral","Sugar's on the left. The other one is salt. We live under a mountain of it."],
["finch","neutral","Arthur takes his standing up. Forty-nine years. I still pull out the chair."],
["finch","happy","I've written your name on a cup. It's spelled wrong, but it's yours."],
["finch","happy","Take one for the road. There is no road. Take one anyway."]]
```

### 14.6 Things to look at

|Prop, room|Text|
|-|-|
|`lunch_tin`, landing|"R. DOYLE, SHIFT TWO. There's a sandwich in it, 1939. It has outlived the bread."|
|`tally`, landing|"One stroke for every service. They're all yours. Somebody dusts them."|
|`shield`, bore|"Twelve jackets on twelve hooks. The line opened Saturday. They were coming back on Monday."|
|`penny`, bore|"A penny in every ring, one for each day. The last one has been polished lately."|
|`whale_plate`, bore|"WHALE. PROPERTY OF THE LINE. DO NOT FEED."|
|`pillar`, Salt Street|1: "Salt." 2: "Still salt." 3: "An inspector behind you: 'Everybody does it. Third pillar's the best.'"|
|`kiosk`|"LINE 4 REACHES THE SEA SATURDAY. White letters on white paper. You read it with your thumb."|
|`salt_lady`|"Her suitcase is real. MRS. ABERNATHY. In the space for 'going to' it says YES."|
|`salt_nico`|"It's you. He got the bag right. The nose isn't finished."|
|`fish`, Canal|"A fish in the ticket window. It looks at you as if you'd pushed in."|
|`bicycles`|"Eleven bicycles out of the canal, by date. The oldest label says: BRAKES, NONE. THEREFORE HERE."|
|`paper`, Kettle Street|"One corner has been opened, once, and mended with tape and shame. Underneath it's blue."|
|`pipe37`|"Dot, far up: 'That's not a diet, hon. That's a napkin.'"|
|`pipe39`|"A dryer, going round. Somebody's singing with it and thinks they're alone."|
|`pipe41`|"Tess: '...no, caller, he's not here. He's under the floor. I don't know how else to put it.'"|
|`bench_g`, Lamplight Pier|"RESERVED. MISS G. CRANE. The cushion has been brushed. Today, by the look of it."|
|`crack`|"A hand's breadth of sea. On the floor below it, a saucer. Something out there is on time as well."|
|`calendars`|"Forty-nine calendars, every day crossed off. Not one cross is crooked."|

## 15. Numbers

**Tier** of every foe: `t = clampi(2 + (level - 6) / 4, 5, 8) + heat`. Above 8 the table's row 8 counts and each further step gives health x1.12 and power x1.06. `heat` = chosen heat + 1 for each passage of Lamplight Pier.

|Level|Tier at heat 0|B / H health|Crew of 4 pays by itself|One section, coins only (8)|
|-|-|-|-|-|
|18|5|104 / 247|about 150 XP, 5% of the bar|16%|
|22|6|120 / 285|about 180 XP, 4%|16%|
|26|7|140 / 333|about 215 XP, 4%|16%|
|30|8|160 / 380|level cap: XP counts as $1 for 20|$160|
|18, heat 5|8 and 2 steps|201 / 477|about 260 XP, 8%|28%|

- Next heat: whoever clears the platform at Lamplight Pier at heat h may choose h + 1.
- **Level 30:** what would be XP goes into the bag as cash, 20 XP = $1, so the line never pays nothing.
- *Relaxed:* warnings x1.35 (as in `LaneHazard`), minute 300 ticks and two at once, `in_hand` 12, crews one smaller, seniors x1.6. Coins the same.
- *Strong saves* (`a4_band1`, `a4_band2`): the tier already follows the level; of the band only `guard` and `react` count here, not `tokens`. Guardians: `boss_hp` of the band.
- *New Game+:* `ng_mult` as everywhere. Before `act4_done` the lift stands still again; stations, people, records, best values, `sx_day` stay (**needs 5**: `line_ever` survives), and nobody down there has forgotten him.

```json
"line":{"coin_xp":0.02,"coin_cash":[5,0.5],"heat_pay":0.15,"through":0.25,"through_max":2.0,"station_heal":0.25,"lost_share":0.5,
"crew":{"base":3,"sec2":1,"sec5":1,"heat4":1,"max":6},"minute":[240,300],"window":[50,60],"at_once":[3,2],"no_time":300,
"gate":{"secs":40,"per_man":3},"trunks":{"every":110,"warn":70,"front":230,"share":0.08,"count":14},"tide":{"every":480,"warn":84,"push":110},
"car":{"speed":36,"foes":7,"every":330,"share":0.05},"express":{"secs":[45,60]},"dark":{"seen":[18,27],"speed":50},"hush":{"near":70},"mail":{"speed":0.75,"secs":75},
"canal_red":{"every":720,"amber":[60,90],"red":[80,70],"share":0.07},"icicle":{"warn":72,"share":0.08,"rest":120},
"boggs":{"hp":900,"roll":330,"loaded":160,"blind":260,"all":480,"share":0.09},"reed":{"hp":620,"green":[360,250],"amber":[60,90],"red":[110,90],"clear":150,"share":0.08},
"crisp":{"hp":720,"guard":0.8,"wipe":84},"arthur":{"minute":300,"in_hand":[15,12],"ask_ticks":150,"ask_rest":[480,360],"mend":[150,210],"rows2":450,"crew":[3,4],"hp_mult":0.8}}
```
A pair is [normal, relaxed], except `crew` of Arthur and `green` of Miss Reed: [first phase, second].

**With PUNCH alone.** Everything that asks for ACTION takes a blow as well: doors (tap or walk in), levers, tube, tea (wait), telephone (walk in, the three cards are tapped or chosen with stick and PUNCH), sleepers and passengers in `lastcall` and `turnstile` (his fist stops, a tap), Arthur (a question), triangle, buckets, trunks.

|Where|How PUNCH gets through|What it costs|
|-|-|-|
|the minute|floor the watch, step out of reach while it glows|a little time|
|`trunks`, `tide`|walk out of the lane, stand on a stone|nothing|
|`dark`|walk past, or be seen and fight|one coin|
|`car`|PUNCH at the front edge|nothing|
|`hush`|the last PUNCH of a string floors: finish them away from the benches|perhaps a coin|
|Boggs|hit trunks towards him|nothing|
|Miss Reed|let go on red|nothing|
|Miss Crisp|hit buckets; fight while she wipes|time|
|Arthur|hit the man with the little clock; PUNCH beside Arthur asks|nothing|

*Two fingers are never needed.* No stop asks for GUARD, JUMP or running.

## 16. What has to be made

### 16.1 Pictures

|Room|Pictures|About|
|-|-|-|
|`sx_landing`|base 800 u; 10 small states|0.8 MB|
|`sx_bore`|base, `wet`, `deep` 1920 u each; state `bulbs` in all; whale lamps (6), 3 iron doors, glints|3.0 MB|
|`sx_salt`|base 1440 u; states `lit`, `hats`, `salt_nico`, `salt_tess`; 4 passengers as props|1.4 MB|
|`sx_canal`|base 1600 u; states `lit`, `mail_out`, `day`; water strip|1.6 MB|
|`sx_kettle`|base 1440 u; states `lit`, `unwrapped` (750 x 110 u), `one_stain`|1.5 MB|
|`sx_sea`|base and `open` 1920 u; 7 shutters (one picture, seven times, no. 4 its own); drifting life|2.4 MB|
|old rooms|`ul_vault` `lift_up`; `int_records` `hatch` (x 496-544, y 280-306; file 4); `bw_steps` `lid`|0.15 MB|
|things|handcar with moving handle, trolley of trunks, trunk, 8 hats of the hatboxes, hatbox, sack, urn on wheels, ticket barrier, 5 sleepers, signal lamps, buckets, cloth, tickets, ten finds, three drawings, 20 door pictograms|0.6 MB|

Together about 11.5 MB. `tools/scenery/kit/under.py` already has: `lining('iron')`, `glaze`, `ul_mosaic`, `ul_enamel`, `ticket`, `globe`, `track`, `portal`, `stove`, `lantern`, `signal`, `cage`, `scissor`, `bulbstring`, `relief`. New builders: salt that grows in cubes (instances on faces that look up, size falling with height), whale skeleton (28 ribs, one curve), tunnel shield, train in paper (two boxes, string, bow; the unwrapped one from the car of `ul_train`), round window with bolts and shutter, water with lamps under it (`kit/water.py`).
**Painter's rules.** No bright small things between y 172 and 214. One big shape each: ring, whale, rose, sinking car, parcel, seven eyes. Dirt only where water comes in: these stations were never used. Every inscription is new, straight and a little faded. Nothing here has a clock that stopped; Kessler Street has that joke.

### 16.2 Figures

|Sheet|Poses beyond the usual gang set|
|-|-|
|six `insp_*`|`watch` (looks at it), `cap_off`, `sit_wall`, `wipe` (B only), `salute`|
|`crisp`|`wipe`, `glove`, `clip`, `kneel_still`|
|`arthur`|no blows: stand, walk, run, `watch`, `answer` (turns, one hand open), `flag_tap`, `flag_wave`, `phone`, `cap_off`, `sit`, `lantern`|
|`finch`|stand, talk, pour (small NPC sheet)|
|Boggs, Reed|on `insp_heavy` and `insp_weapon`: extra poses `lift`, `loaded1..3`, `blind`; `salute`, `lamp_flash`|

Eight full sheets and one small, about 3.4 MB. Everybody else is a face from town with a hat. Portraits (**4 decides which**): arthur, boggs, reed, crisp, finch, one inspector, `lost` as one silhouette with a label.
*At most six sheets in a room, Nico included:* a section keeps four kinds (5.1); with Boggs H and T, with Miss Reed W B F, with Miss Crisp B and her own; in section 9 B F K H, Arthur, Nico.

### 16.3 Sounds

New: `gong_soft`, `flap_board`, `flap_one`, `door_iron`, `tube_in`, `tube_whoosh`, `tube_out`, `ticket_punch`, `handcar_loop`, `trunk_roll`, `trunk_burst`, `salt_step`, `salt_ring`, `icicle`, `water_low` (loop), `tile_step`, `cloth_squeak`, `shutter_rise`, `kettle_simmer` (loop), `tunnel_air` (loop), `deep_hum` (loop), `whale`, `triangle`, `snore`. Present: `phone_ring`, `phone_click`, `lift_bell`, `chain_rise`, `whistle`, `splash`, `coin`, `cash`, `metal_clang`, `radio_static`, `applause`.
Music: `line` (96 beats, brushes, vibraphone, the wheels of a train as the drum; 1.0 MB) and `timetable` for section 9 (the same theme at 120, a clock for the drum, one bar left out at every full minute; 0.8 MB). Guardians: `boss`.

## 17. For the person who builds it

|File|Lines|What|
|-|-|-|
|`game/scripts/after/line.gd`|650|state machine, doors, bag, tube, cards, saving, knock-out|
|`.../line_stops.gd`|900|the twenty stops, one function each: `stop_<id>(room, part) -> int` (coins); all wait with `until(.., secs)`|
|`.../line_after.gd`|350|turnstile, last call, company, Loop, works, wishes|
|`.../line_things.gd`|450|handcar, sack, patrol lamp, rolling trunk, stain and print pools (one node, one draw), levers|
|`game/scripts/core/punctual.gd`|130|the minute|
|`.../boss_porter.gd`, `boss_signals.gd`, `boss_crisp.gd`, `boss_arthur.gd`|140, 120, 150, 330|`extends Act4Boss`; Arthur's body is an NPC, the brain is run by the part|
|`tools/content/after/line.json`, `text_line.py`|500|rooms, encounters, numbers, words; goes through the content script like Act IV|

*Uses what there is:* errands (`enemy.gd`) for the men with the clock, mops, sweepers; `LaneHazard` for every trunk, wave, icicle, jet, march; `set_arena` moved every tick for the handcar; `escort` NPCs; `spawn_enemy(.., {"ally": true})`; `set_calm`; `vis.rise` for shutters and doors; `hud.set_bulbs`; `set_darkness`, `add_follow_light`; `cue` `close`; the ladder's knock-out without a penalty (`world.gd` `on_player_defeated`: add `Line.on`, else `defeat_penalty` takes money).
*Must be new in the engine:* `room.request_token` asks `punctual` first; hats on head anchors for foes (**5** has them for Nico); actors carried by a moving deck (`room.carry_rect`, `room.carry_v`, 10 lines in `_physics_process`); a trunk that a blow slides; damage on the porter's frame from behind.

**Flags.** `sx_lift` (4), `sx_salt_seen .. sx_sea_seen` (amber), `sx_salt_open`, `sx_canal_open`, `sx_kettle_open`, `sx_sea_open`, `sx_hatch` (4), `sx_day` (4), `sx_mail_wait` (4), `boss_boggs`, `boss_reed`, `boss_crisp`, `boss_arthur`. Everything else lives in `line` and `line_ever` (5.3).
**Hooks for file 4:** `intro_boggs`, `beaten_boggs`, `intro_reed`, `beaten_reed`, `intro_crisp`, `beaten_crisp`, `intro_arthur`, `beaten_arthur` (`room`), `station_opened(id)`, `letter_found()` (called at `mailcar` and by THE MAIL; file 4 says which letter it is), `service_over(result)`, `depth_reached(n)`.
**Order at a guardian:** seen flag, autosave, `intro_*`, fight, boss flag and open flag and tube, autosave, `beaten_*`.

**The bot.** At doors it takes the left one, at cards SEND IT UP, RIDE ON, then GO HOME at Lamplight Pier; it fights as everywhere, walks west when nothing is there, answers 0 to every box. It must get from the landing to the pier at levels 16, 18, 24 and 30, PUNCH only, in under 25 minutes, within three tries of any guardian.

**Tests** (`after_line_tests`):
1. Each stop, both parts, all three pictures: ends by itself when Nico stands still; ends when he fights; gives the coins of the table.
2. Closed and loaded in every state of the machine: same doors, same bag, nothing twice.
3. Knocked out in every stop, on every platform, on the handcar, with `mother`: half the bag, no money gone, label, full health, stove.
4. Bag and THROUGH: the example of section 2 to the dollar.
5. 500 dealt hands: exactly one telephone a section, no kind twice, new kinds within two hands, MAIL while letters are missing.
6. Keeper down: no attack of B K H W for 300 ticks. Nico down: none at all. Never more than three at once.
7. Miss Reed: stand still through ten reds: no damage. Everybody else frozen.
8. Miss Crisp with a bucket, without any bucket, with Nico's falls only.
9. Arthur: never touched; ends with nothing but blows at the men, with nothing but questions, with nothing at all (by itself, third 6:15).
10. Boggs, a passenger in every lane: no trunk ever passes one.
11. Every way of section 3 in both directions, before and after `sx_day`, with and without the hatch.
12. Six sheets at most in every room and fight. Every box at most 150 characters.
13. Ten records together with every stop once: nothing hangs, no double doors.
14. 480 x 360 picture: three signs, three cards and the board readable without scrolling.

## 18. Borders

### 18.1 I need

|From|What|
|-|-|
|4|`sx_lift`, `sx_hatch`, `sx_day`; the scenes behind the hooks; who is in the winding house at 6:15 when Arthur is late: **Otis** says the two sentences in 9.4 (the telephone upstairs must work by then); the twelve letters (three from the mail car when the canal is opened, nine out of sacks, at most one in a section, two in a service)|
|4|Arthur's story must not let him be late, or be rung up by anybody, before the end of section 9. Nobody calls Nico "passenger" before he holds a ticket|
|5|door cards, three-card row, line board with HEAT and wish, departure board, bag and record HUD, result sheet with ANOTHER SERVICE / THAT'S IT, label card, hats on foes, `line_ever` in New Game+, pause menu LEAVE THE LINE|
|1|nothing. If a Night Call leads into `ul_vault`, not while `sx_lift` is set and a service runs|
|2|nothing. Boggs, Miss Reed and Miss Crisp may sit in the audience from `sx_day` on (six white caps in row three)|

### 18.2 What does not fit in the repo or the brief, and the smallest change

- `game/data/encounters.json` 3011: patrol `uvr` in `ul_vault` stands in the way of the lift: `requires` `boss_kowal & !sx_lift`.
- `docs/ACT_FOUR.md` 29: "the boardwalk is the only place walked right to left". The Sea Extension goes to the sea and does so too: "the boardwalk and the line to it".
- `docs/ACT_FOUR.md` 447: the Front Desk's heavy is already a porter with a trunk who says "Is that heavy, sir? Good." Therefore: two trunks on a frame, which can be burst, and nobody down here says "sir".
- `game/scripts/autoload/game_state.gd` 206: `defeat_penalty` takes up to $40; a service must not (17).
- `game/data/enemies.json` 60: `district_tier` needs `sea_line` 5.
- Brief, section 4: "a signalman with his lamp". Here a signal**woman**: Miss Reed then needs no sheet of her own (0.4 MB), and four of the six are not the same kind of man.
- `bw_steps`: the bench is at x 520; Arthur's stairs come up under an iron lid at x 585, region x 556-612, y 214-240, LINE 4. STAFF.

### 18.3 Twelve lamps for file 5 (the other twelve are the letters)

|Lamp|Lit by|Hint on the map|
|-|-|-|
|1 to 4|`sx_salt_open`, `sx_canal_open`, `sx_kettle_open`, `sx_sea_open`|"Salt Street is dark." and so on|
|5|`sx_day`|"The first train."|
|6|Lamplight Pier in one service without sending anything up|"The whole line in one breath."|
|7, 8|five, ten people found|"Somebody is still down there."|
|9|PEOPLE ASLEEP with all five asleep, three times|"Shh."|
|10|twelve different records heard|"Ask her for another one."|
|11|Arthur 15 minutes late in the drill|"Make him late."|
|12|depth 6 (about 25 minutes, saved on the way)|"Past the last station."|
In the world: twelve brass tunnel lamps along the bore's crown, one lit for each, and the glasses of the board.

## 19. Order of work, cuts, risks

1. Gray boxes: junction, part B, `check` `gate` `phone` `tea`, bag, tube, one platform. **Play it on a real iPad before anything is painted.** Is three seconds for a choice right? Is the minute felt?
2. The minute with six old sheets in blue caps. Then the six inspectors.
3. Bore and landing painted; `trunks` `lost` `dark` `box` `mail`; Boggs in Salt Street.
4. Canal, Miss Reed; `tide` `hush` `clock` `car`. 5. Kettle Street, Miss Crisp, hatch. 6. Lamplight Pier, Arthur, Opening Day.
7. After it: dodgers, turnstile, Loop, wishes, rare doors.

**Cut in this order,** each without a hole: CHOIR DAY and SCHOOL OUTING; `cake`; company (the ally of TWO WATCHES stays); wishes `hat`, `early`; seniors 7 to 12; `parcel`; mood `wet` in section 3; record `weddings`; LAST CALL. **Never cut:** the whale, the salt passengers, the train in paper, the footprints, the tube, the telephone that rings.

**Risks.** The minute may feel like waiting: then 200 ticks and F and T two at once. The handcar on a painted floor may look like sliding: then a strip of moving sleepers under it. Two boards of text at the top of the screen in section 9: then the board shows two rows, not three. Red light on a small screen: the ropes along the deck must carry it, not the lamp (unsure).
