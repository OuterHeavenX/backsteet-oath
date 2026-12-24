# ACT IV: WEST

The design of Act IV of Backstreet Oath.

**This is the plan from before the work** and is kept as it was; where it and the game differ, the game is right. What became different:
the words and stage directions are in `tools/content/act4/text_*.py` and the numbers in `tools/content/act4/data/`, and both go before this text;
the scenes are fourteen files in `game/scripts/act4/` (about 20,600 lines with bosses and things) instead of one `act4.gd` of 950; some places and
numbers moved while building (the bot's targets are in `game/tests/autoplay.gd`); the web version comes in four files; and nothing was tried on
a real iPad, although the text asks for it. The guide to what was built: `game/scripts/act4/README.md`.

**How to read it.** Sizes are game units (u): the screen is 640x360, a person is 48 u tall, the wall foot is y 214, people walk between y 218 and y 344. 60 ticks are one second. `code` words are final ids. B F K H W T mean brawler, flanker, blocker, heavy, weapon man, thrower. "(unsure)" marks anything not tested. JSON blocks are ready to paste; a script has checked them against the shipped data. Keys the engine does not know yet are in the table of section 13. New rooms need no `facades` or `ground`.

**One name changed.** The proposals' "Golden Pier" is **Lamplight Pier** here; a famous game has a place with the old name.

## 1. The act on one page

For three acts Nico walks east, because the west end of Kettle Street is a fence. Act IV takes it down. Behind it are the sea and a dead funfair.

**Premise.** Rook is in a cell. The next evening, polite men in burgundy nail an Order of Clearance to the doors of Kettle Street. By-law Nine: a street that has led nowhere for nine years may be closed. Greyline fenced off the pier in '79 and waited. The nine years are up at sunrise on the first, in three days. If the pier is **licensed, open, lit and has patrons** at that sunrise, Kettle Street leads somewhere and the order is waste paper. So: open a dead fair for one night and keep it lit until morning.

**The threat in one line** (HUD card): *At sunrise on the first the city closes Kettle Street, open diners and all.* Staying open does not help Dot: the order closes the street, not the shops.

**G.C.** is Georgina Crane, 61, owner of Greyline, born at 41 Kettle Street, which is now Rosie's Records. Her father opened CRANE'S LAMPLIGHT PIER in 1928; she was its poster girl, COME RIDE WITH GEORGIE. The storm of '39 ruined him, and at twelve she left on the bus. "I looked back. Nobody waved." The Strands rebuilt the pier in '46 and painted out her name. She wants it gone, politely, and the Grand Crescent in its place: white towers, a private beach, and Kettle Street as LOADING BAY 4.

**Theme.** A street is only a dead end when everybody stops walking down it. Three people left from the bus stop at x 150: Georgina, who never forgave it; Nico, who came back; Tess, who came home for a funeral and stayed. The Backstreet Oath is spoken once in this act, by Tess, in the dark: "Nobody fights alone."

**The love story** runs on lateness. Nico hid the truth for two years. This act measures how long he takes now: with a clock that counts up, with three words, with one hand.

**Two rules for every picture.** Uptown reflects, the boardwalk glows. Uptown is walked left to right; the boardwalk is the only place walked right to left.

|Planted hook|Answer|Scene|
|-|-|-|
|"Empty by the first. G.C."|The first is the day the nine years end. Georgina Crane.|`a4_fence`, `a4_frame`|
|Fell: "They live uptown."|He did the flowers and the accidents for the House|`a4_crown`, one line per outcome|
|Rook: "I usually do."|Greyline holds the lease on Benny's gym: one word from him and it is a car park. So he keeps silent, asks for a pencil, and spends his one phone call on a song|Price says it in `a4_fence`; Benny when spoken to; `a4_rook_call`; ending card|
|What Greyline builds|The Grand Crescent, phase 3 of Riverview Lofts|`a4_model`|
|The lawyer at the funeral|Everett Quill|`quill_intro`, `quill_defeat`|
|Price's station|A shelf marked MISSING holds every file that ever got lost, signed for by her own colleagues|`a4_missing`, `a4_dawn`|
|Jett's grandmother|Odette Vance, the last brick house on the white half of Velvet Street|`a4_nana`|
|"Our song"|"Walk Me West", sung by Tess's mother every night until 1969|`birdie_defeat`, `a4_name`|

**When.** Evening 1: `a4_west`, `a4_pier`. Evening 2: `a4_uptown`, `a4_tower`, `a4_tell`. Evening 3 into the dawn of the first: `a4_fair`, `a4_date`, `a4_sunrise`. Evening of the first: the closing image. It is the last week of August 1988. HUD cards: "THREE DAYS", "TWO DAYS", "TONIGHT", "FOUR IN THE MORNING", "THE FIRST". The first evening ends with Birdie: "TWO DAYS" stands on black, and the second begins in front of the Lucky Spoon.

**Length** (estimate, to be measured in grey boxes on a real iPad): 60 to 80 minutes for the main path, of which about a fifth is reading; 35 to 50 minutes more for the side jobs.

## 2. Stages

Eight stages between `rook` and `epilogue`. `acts` gains `"a4_west":"ACT IV"`.

|Stage (previous)|Set by|Flags guaranteed on entry (each row adds to the one above)|Bot target|
|-|-|-|-|
|`a4_west` (`rook`)|end of `_rook_ending`, or loading a finished save|`boss_rook`, `act3_done`|`oq_kettle`, 60|
|`a4_pier` (`a4_west`)|end of `a4_fence`|`a4_hammer_seen`, `a4_nails_done`, `a4_fence_open`, `tess_met`|`bw_carousel`, 650|
|`a4_uptown` (`a4_pier`)|end of `birdie_defeat`|`a4_view_seen`, `a4_lady_seen`, `a4_late_seen`, `a4_ladder_seen`, `a4_ladder_done`, `bw_gate_open`, `boss_birdie`|`up_lobby`, 0|
|`a4_tower` (`a4_uptown`)|first entry to `up_lobby`|`a4_nana_met`, `a4_ride_done`, `a4_model_seen`|section 12|
|`a4_tell` (`a4_tower`)|end of `a4_crown`|`a4_lobby_clear`, `a4_bell_out`, `a4_lift_done`, `a4_paper_done`, `boss_quill`, `a4_line_dead`, `a4_crown_seen`|`int_kitchen`, 560; with `a4_told`: `int_records`, 560|
|`a4_fair` (`a4_tell`)|end of `a4_frame`|`a4_told`, `a4_frame_seen`|`bw_midway`, 640|
|`a4_date` (`a4_fair`)|end of `a4_antenna`|`a4_crew_done`, `a4_brk1..3`, `a4_lights_done`|section 12|
|`a4_sunrise` (`a4_date`)|end of `a4_gondola`|`a4_arch_done`, `a4_booth_done`, `a4_bottles_done`, `a4_dance_done`, `a4_date_done`|`bw_wheel`, 500; with `a4_evening`: `oq_kettle`, 90|

Nobody can walk around `a4_nana_met` (end of the locked wave `v2`), `a4_model_seen` (fires before `p2`) or `a4_line_dead` (set where Quill falls).

```json
{"acts":{"a4_west":"ACT IV"},
"order":["…","rook","a4_west","a4_pier","a4_uptown","a4_tower","a4_tell","a4_fair","a4_date","a4_sunrise","epilogue"],
"objectives":{
 "a4_west":"Somebody is hammering on Kettle Street. Step outside the Lucky Spoon and see.",
 "a4_pier":"Go through the fence at the west end of Kettle Street and find whoever still lives on the pier.",
 "a4_uptown":"The pier's license is at Greyline. Take Velvet Street, off the Marquee Strip, up to the Plaza.",
 "a4_tower":"Find the pier's license in Greyline's records, on Floor 31.",
 "a4_tell":"Tell Tess. Now. There's a phone in the staff kitchen.",
 "a4_fair":"The deadline is sunrise. Open the pier: meet Tess and the Strands on the Midway.",
 "a4_date":"The pier is open. Tess is under the arch on Seagate Steps. Don't be late.",
 "a4_sunrise":"Something is coming to the end of the pier. Go west, to the wheel. (from the fight on: Keep the pier lit until the sun comes up.)"
},
"details":{
 "a4_west":"The Front Desk is nailing papers to doors. Walk west along the street and stop them.",
 "a4_pier":"The gate is locked. There are stairs to the beach on Seagate Steps, and a ladder up from under the boards.",
 "a4_uptown":"The brass gate is at the east end of the Marquee Strip, past the lounge. The bus stops there.",
 "a4_tower":"Atrium, elevator, Floor 31. The staff will be very polite about it.",
 "a4_tell":"Floor 31's phone went through the shredder. The only other outside line is in the staff kitchen: the door DELIVERIES, on the plaza.",
 "a4_fair":"It must be licensed, open, lit and have patrons when the sun comes up. The license is in your jacket. Three to go. Nobody can close you before sunrise.",
 "a4_date":"Walk with her: the photo booth, the bottle stall, the carousel, then the wheel. Everything else is optional and open all night.",
 "a4_sunrise":"Two hours to go. Coffee is on the Midway. Georgina Crane is at the end of the pier with a wrecking ball."
}}
```

While `a4_evening & !act4_done`, `Story.objective_text()` returns "Walk her west."

**The four stamps.** The plan must be visible, not only told. A small card with four grey stamps, LICENSED, OPEN, LIT, PATRONS, is dealt in `a4_fence`. It comes up for 3 s, with a thump, each time one turns red: LICENSED after `quill_defeat`, OPEN when the crew is hired (`a4_crew_done`), LIT at the third breaker (`a4_lights_done`), PATRONS under the arch (`a4_arch_done`). When the crane kills the lamps, LIT goes grey again; the twelfth address stamps it back. The clerk's stamp at dawn is the fifth thump. The same card heads the journal note `a4_plan`.

**What stays at the end of Act III.** Rook's defeat, ledger, note `ending`, the full diner (its first line becomes "And one evening, the Lucky Spoon was full again."), the 6:15 scene. Then: set `act3_done`, room `int_diner`, spawn `south`, full health, card "ACT IV / WEST", stage `a4_west`, autosave, control. `game_complete`, the ending cards, run summary and credits move to `_act4_ending` (section 9).

**What a finished save sees first**
1. It loads in the room it was saved in, with everything it owns.
2. Card "ACT IV / WEST" for 3 s, then "THREE DAYS" (`a4_west_seen`). Hammering, quieter the further away.
3. In the diner Dot says: "Hon, either that's the roof or somebody's nailing my door shut." Anywhere else a radio does it. Tess: "Kettle Street, if you're hearing hammers, that's not your radio."
4. The bus goes to Kettle Street from any stop. `a4_hammer` fires at x 620 or less, as soon as no other fight is on, so it catches the diner door and the bus stop. The nailers (`a4_k1`) come first and the queue (`a4_k2`) only when they are down, wherever he arrives.
5. The first exchange answers the obvious question. Nico: "They revoked your permits." Gloved man: "This isn't a permit, sir. It's an order. It was signed in '79."

## 3. Places

15 rooms, 19,040 u: eleven fight rooms, two scene rooms, two hubs.

```
oq_kettle--W--bw_steps--W--bw_midway--W--bw_carousel--W--bw_wheel--[gondola]--bw_gondola
                 |           |     |
              [beach]    [ladder] [taffy]
                 |           |     |
                 +--bw_under-+  int_taffy

nm_marquee--[velvet]--up_velvet--E--up_incline--E--up_plaza--E--up_lobby--[lift]--up_lift--[archive]--up_archive--[stairs]--up_crown
                                                       |
                                                 [deliveries]
                                                       |
                                                  int_kitchen
```

### 3.1 Light, once for all rooms

Night falls on the boardwalk by changing the whole picture of a room (`MOODS`, see `tools/scenery/README.md`): the game shows the last one whose condition holds and fades between them. No tints. Uptown is the blue hour; only the Plaza and the Atrium have a second picture, `late`, from the moment Tess takes the switchboard, so the run back looks new.

|Room|Main picture|Moods, in this order|Regions (`STATES`)|
|-|-|-|-|
|`bw_steps`|dusk, shut|`open`: `a4_lights_done`|`bunting` x 860-1080: `a4_crew_done`; `tuck_back` x 680-750: `act4_done`|
|`bw_under`|dusk|-|`bulbs`, coloured stripes on sand and piles: `a4_lights_done`|
|`bw_midway`|dusk, under sheets|`open`: `a4_lights_done`|`lamps_w` x 0-480: `boss_birdie`; `lamps_e` x 1440-1920: `a4_brk1`; `lamps_m` x 960-1440: `a4_brk2`, over `lamps_e`|
|`bw_carousel`|half dark, horses painted in|`ride`: `a4_carousel` or `boss_birdie`; the horses are sprites|`belt_off` x 195-255: `boss_birdie`|
|`bw_wheel`|the fair at night, lit|`dark`: `a4_dark & !boss_georgina`; `sunrise`: `boss_georgina & !act4_done`|in `dark` and `sunrise`: `lamp1` to `lamp12`, each on `a4_lamp`*n*; in `dark` the twelfth also lights the wheel|
|`bw_gondola`|`cabin`|`wide`: `a4_wide`|-|
|`up_plaza`|blue hour|`late`: `a4_bell_out & !act4_done` (fountain off and still, paving slots out, half the tower dark, steam and light only at DELIVERIES)|-|
|`up_lobby`|blue hour|`late`: the same condition (chandelier off, forty blinking red lamps are the light)|-|
|`oq_kettle`|as built|`evening`: `a4_evening & !act4_done`|section 3.2|

- Lamps always come on in the same order. Render each region with all earlier ones lit, or neighbours will show a seam.
- Call `vis.warm_mood(name)` when the scene before begins, then set the flag, then `vis.refresh_state(secs)`.
- Signs, doors and clues sit between y 125 and 215. At the usual fight zoom an iPad shows nothing above about y 113, so rooms that must show their set have `fight_zoom` 1.0.
- The sea is a painted horizon at y 150 with live water below it. The camera has no yaw, so whatever runs across the street is seen edge-on.
- What a room "moves" uses the life types the tool has: `spin` and `hang` (wheel, gondolas, carousel, incline wheels), `drift` (gulls, barge, balloons, cars), `sway` (sheets, bunting, washing), `anim` (taffy arms, ducks, conductor, jets), `flicker` with `chase` or `blink` (bulbs), `water`, `pedestrians`. At most 40 per room.

### 3.2 Old rooms that change

|Room|Change|Condition|
|-|-|-|
|`oq_kettle` x 0-94|A tarred hoarding where the first house stood: NO THROUGH ROAD, orange light between the boards, a peephole, 5c A LOOK. In front, edge-on, the fence across the road|from Act I on (built)|
|`oq_kettle` numbers|31, 33, 35, Spoon 37, Suds & Duds 39, Rosie's **41**, Kettle Arms 43|always (built)|
|`oq_kettle` `fence_open`|an iron arch, SEAGATE, x 10-62; steps down, sea, low sun, the dark wheel; the boards stacked at x 68-94|`a4_fence_open` (built)|
|`oq_kettle` `to_sea`|the wheel lit; one board left, x 65-92, hand-painted: TO THE SEA|`act4_done` (built); also in mood `evening`|
|`oq_kettle` intro|Nico starts at the bus stop, x 150, not x 30, or he would step out of the fence|always|
|`nm_marquee` x 1690|Brass gate in the apartment block, light behind it, RESIDENTS ONLY at y 140-152, "Says who?" scratched under it|always; opens `stage>=a4_uptown`|
|`int_records` x 588|Roof door frame: pencil marks T. 1969-79 on the right; lower, older, G. 1933-39 on the left. Later a third: N., 1988, a little crooked. `a4_frame` starts when Nico has walked there (x 548)|always; N. with `act4_done`|
|`int_diner` x 80|A card on table three: RESERVED. GEORGIE. NO RUSH. Talk prop `table_three`|`act4_done`|
|Far layers: wheel in `oq_roof`, `cm_pier`; tower in `oq_roof`, `nm_rooftops`|The wheel dark (`lit=False`), the crown lit. At the end they swap|wheel `a4_lights_done`; crown `act4_done`|

The `npcs` entries below join the shipped rows, so that people leave their old room (only Dot may be in both: she follows the noise out of her door). NPC rows are read once, when a room is built: scenes move people themselves; a row only says where somebody stands after a reload.

```json
{"oq_kettle":{"exits":{"west":{"to":"bw_steps","spawn":"east","requires":"a4_fence_open","locked_text":"Light comes through the boards. So does a seagull, faintly."}},"npcs":{"duke":{"hide_if":"stage==a4_west"}},"music_if":[["a4_evening & !act4_done","walk_me_west"]],"events":[{"id":"tess_reunion","at":940,"requires":"intro_done & !tess_met & !stage==a4_west"}]},
"nm_marquee":{"doors":[{"id":"velvet","x":1690,"to":"up_velvet","spawn":"west","label":"Velvet Street","requires":"stage>=a4_uptown","locked_text":"RESIDENTS ONLY. Somebody has scratched \"Says who?\" under it."}]},
"int_records":{"doors":[{"id":"roof","requires":"tess_roof_done | tess_truth_told"}],"npcs":{"tess":{"hide_if":"stage==a4_west | stage==a4_pier | stage==a4_fair | stage==a4_date | stage==a4_sunrise"}},"events":[{"id":"a4_frame","at":480,"requires":"stage==a4_tell & a4_told"},{"id":"a4_tell_here","at":0,"requires":"stage==a4_tell & !a4_told"}]},
"int_diner":{"npcs":{"eli":{"hide_if":"a4_lights_done & !act4_done"},"price":{"requires":"act3_done | game_complete"}},"props":[{"type":"look_spot","x":80,"y":262,"talk":"table_three","label":"Table three","requires":"act4_done"}]},
"int_garage":{"npcs":{"eli":{"hide_if":"a4_lights_done & !act4_done"}}},
"iy_foundry":{"npcs":{"otto":{"hide_if":"a4_crew_done & !act4_done"}}}}
```

### 3.3 The boardwalk (district `boardwalk`)

Three shared skies, `sea_dusk`, `sea_night` and `sea_dawn`, carry the horizon at y 150. **Bold** doors are real. "Open" means the mood `open` of 3.1.

#### `bw_steps` Seagate Steps, 1280

*First sight.* The buildings stop. 640 u of sky and water, no fight before x 620, no music for 8 seconds: surf and gulls.

|x|What stands there|
|-|-|
|0-60|iron gate of the Midway, edge-on, turnstiles; hanging sign y 140-158 CLOSED FOR THE SEASON|
|60-250|stone balustrade, four flagpoles, open sea|
|260-340|gap in the rail, wet stone stair, **door `beach`** x 300, sign TO THE BEACH y 132-144|
|360-600|iron rail, brass telescope x 430, bench x 520|
|620-800|six-sided ticket house, copper roof; window 690-740, card BACK IN 5 MINUTES y 160-172; poster 770-796: a girl on a golden horse, COME RIDE WITH GEORGIE|
|860-1080|entrance arch, LAMPLIGHT PIER y 126-150; the ghost of CRANE'S shows through the paint of the first word|
|1090-1180|iron shelter, bus stop x 1130, timetable 1979|
|1190-1280|the last panel of the fence from behind, nine rows of tally marks, one row a year; blind side wall of Kettle Street|

- *Far:* sun at screen x 220 just over the horizon, the whole wheel 110 u across with its hub at y 126; from `a4_fair` a barge, 26 u long. *Near:* rope rail posts, one gull.
- *Moves:* ripples, foam, flags, gulls. *Glows:* the sun's path on water and wet stone.
- *Bunting:* ladders and new flags on the arch. *Open:* arch bulbs, ticket house lamp, the gate sign turned to OPEN. *After the act:* the card reads BACK.

#### `bw_under` Under the Boards, 1440

*First sight.* A forest of black legs against a bright slit of sea, and somebody's feet walking overhead.

|x|What stands there|
|-|-|
|0-80|black harbour wall, weed line at y 190|
|90-150|iron ladder up to a hatch full of light, **door `ladder`** x 120|
|160-640|piles in three depths, feet at y 196-212, chains, mussels, one lost straw hat on a nail|
|670-730|the wide pile. A heart at y 146-176, N.V. + T.N., and under it in other handwriting: LATE|
|760-1160|the pier's front beam, y 112-126, over open water; lobster pots 1000-1060|
|1180-1340|a stranded rowing boat, name sanded off, one C still readable|
|1360-1440|foot of the stair|

- *Near:* four front piles x 230, 610, 1010, 1330, 16 u wide, half transparent when Nico is behind them.
- *Moves:* the tide over y 305-344, light stripes sliding 6 u on the sand, feet in the gaps between the boards at y 125-135. *Glows:* the gaps. Stripes stay on the set and the sand; fighters are lit evenly. `fight_zoom` 1.0.
- *Open:* the stripes turn into coloured bulb light. *Set piece:* the tide.

#### `bw_midway` The Midway, 1920

*First sight, right to left.* A whole street of stalls under dust sheets. Nine years of them, all ironed.

|x|What stands there|
|-|-|
|1790-1900|the gate from inside, turnstiles, COME AGAIN y 132-146|
|1470-1740|dodgem hall, DODGEMS y 130-148, eight cars; breaker 1 at x 1560|
|1360-1420|photo booth x 1390, FOUR POSES, ONE DIME y 140-150|
|1130-1340|tin duck gallery, ducks on a track y 160-172|
|1040-1110|lemon stand; breaker 2 at x 1080|
|975-1030|low hut, BEACH y 134-146, **door `ladder`** x 1000|
|900-960|Harold, a mechanical walrus in a glass case x 930, HAROLD KNOWS y 136-148|
|690-850|STRAND'S TAFFY y 128-146, **door `taffy`** x 760, pulling machine in the window 790-840|
|610-680|service pole, breaker 3 at x 650|
|520-600|high striker tower x 560, bell at y 128, scale from WET SOCK to STEVEDORE|
|200-430|Milk Bottle Alley: open counter, three shelves y 150-205, plush walruses hanging y 128-146, none with tusks ("Tusks are extra")|
|0-190|waffle stand, then the glass porch of the carousel hall|

- *Far:* the wheel, 170 u across, hub y 112. *Near:* bunting, a popcorn cart, two lamp posts.
- *Moves:* shut: the sheets breathe. Open: ducks, taffy arms, dodgem sparks, balloons, 20 walkers. *Glows:* some 500 bulbs in four stretches of 480 u: Birdie's end first, then from the gate, one breaker each.
- *Open:* night falls with the third breaker; the sheets are off, the stalls stocked, the crowd there. *Four in the morning* (`a4_sunrise`): lamps on, stalls open, twenty patrons in blankets on the counters and dodgems, Dot with a coffee urn at x 1290, Birdie asleep on her feet at x 500.
- *Set pieces:* the ladder fight inside the locked gate, which then opens from within, a loop back to the steps; the running defence of the three breakers.

#### `bw_carousel` The Carousel, 1120

*First sight.* An eight-sided glass hall. Twenty horses standing in the half dark, all looking at you.

|x|What stands there|
|-|-|
|0-120|doors to Wheel Pier, NO LAMPS PAST HERE y 140-152; a glass bay|
|120-330|the wall: nineteen medals, a 1951 bill, a photograph at x 225, y 150-182, with a champion's belt hung over half of it|
|340-390|Birdie's camp bed, kettle, slippers|
|400-720|the carousel, two rings of horses, mirrors, canopy y 84-112; one bare pole, No. 12|
|730-790|ride lever, ticket box|
|800-940|band organ, wooden conductor, pipes y 120-190|
|950-1120|paint pots, three half-painted heads, doors to the Midway|

- *Far:* through the panes the dusk sea, the dark pier, the foot of the wheel.
- *Moves:* the ride, 6 s a turn: a floor disc (`spin`, `squash` .22) with two rings of ten upright horses hung on it (`hang`, r 150 and 95, three paintings; one place is a bare pole, after the act No. 12); the conductor; dust. *Glows:* three warm patches that travel the floor with the ride.
- *Set piece:* boss 1, later the dance. Birdie on the bare pole: "Somebody uptown paid nine hundred dollars and left me the pole."

#### `bw_wheel` Wheel Pier, 1920

*First sight.* Planks running out into the sea, and a wheel too big for the screen.

|x|What stands there|
|-|-|
|1880-1920|back of the glass hall|
|1140-1860|the lower third of the wheel, centre (1500, -190), radius 400; legs 1270 and 1730; platform 1440-1560 with **door `gondola`** x 1500; hut with the lever 1580-1640, THE WHEEL y 130-146|
|1100-1138|service pole, junction box x 1130|
|600-1100|bandstand, roof y 112, music stands, board LAST WALTZ 11.55 y 150-166|
|0-600|the pier's end: rail, lamp standards every 140 u, mooring posts 120 and 470, bench 300, sea on three sides|

- *Far:* open sea; from the crane fight on the barge is close: a black hull sliding along behind the rail, its arm over the deck, a lit glass cab at y 125-200 (6.3). *Near:* rail posts at the seaward edge.
- *Moves:* twelve gondolas swing; the wheel turns from `a4_lights_done`; spray, flags. *Glows:* twelve strings of lamps along the rail. String *n* hangs over the 63 u that end at x 1880-63.3*n*.
- *Sunrise:* light from the **right**, over the city, where the sun has never been. The picture is painted with the bulbs off; twelve small see-through strips on `a4_lamp`*n* show them on.
- *Set piece:* boss 3. The wheel is one 30 degree segment used twelve times (a full disc would pass 2,048 px); its speed is set by script.

#### `bw_gondola` Top of the Wheel, 960, scene room

`cabin`: a brass and cream gondola at x 330-630, its bench at y 246, and the whole game far below, each district the size of a hand and lit if its boss is beaten (from here you can see that Tess's red lamp is below the hill: uptown has never heard her): Neon Mile pink, one Ironworks chimney, the red lamp on Rosie's roof. `wide`: the lit wheel from the sea, centre (480, 235), radius 100, one gondola at the top with two silhouettes that become one; without them it is the backdrop of the ending cards. *Moves:* the city sinks 60 u; the cabin sways. **Door `off`** x 60.

#### `int_taffy` Strand's Taffy Kitchen, 640, hub

|x|What stands there|
|-|-|
|0-170|exit mat, window on the Midway|
|170-310|taffy machine, folding forever; two copper kettles|
|320-480|counter, jars y 150-190, ropes of taffy on hooks y 130-150|
|500-640|forty photographs of children, one at x 540: two of them, one candy floss, AUG. '79. THEY OWE ME FOR ELEVEN RIDES; a shelf of plush walruses|

*Moves:* machine arms, steam. *Glows:* pink tube, stove. *States:* `a4_booth_done` your photo strip is pinned beside the '79 picture. Cousin Pepper serves you before you make peace: "We're enemies. That's four dollars."

### 3.4 Uptown (district `uptown`)

#### `up_velvet` Velvet Street, 1760

*First sight.* One street cut in two by a line in the pavement.

|x|What stands there|
|-|-|
|0-60|the brass gate from inside|
|60-760|four warm brick houses, Nos. 2-8, every window another colour, washing x 420-700 at y 130-150, a cat, chalk drawings that stop at x 776|
|780|PROPERTY LINE: a brass strip comes up from the kerb, turns, and runs along the foot of every house to x 1560, ruler-straight, except at 975-1045, where it goes round one stoop|
|790-960|No. 10, white stone, empty|
|960-1060|No. 12, Odette's: brick, plum door, geraniums, lace, one lamp|
|1060-1560|six white houses, forty windows with the same curtain and the same lamp|
|1560-1760|lower station of the incline, brass and glass, HILL INCLINE y 132-148; bus stop x 1620|

- *Far:* the hill, two lit cars climbing and sinking, the Greyline tower with its cold white crown.
- *Moves:* washing, cat, cars; all forty windows switch in the same second every 8 s. *Glows:* windows, wet brass.
- *Sound:* a radio in the window of No. 6. Tess's show fades into static at x 1300: "I get as far as the bottom of the hill, and then it's just-".
- *States:* `quest:velvet1=done` the windows fall out of step for good; `quest:velvet3=done` curtains, a pram, a bicycle; `quest:velvet4=done` the line is gone.

#### `up_incline` The Hill Incline, 960

*First sight.* An open summer car: no glass, a striped canvas roof on brass posts, and other people's gardens going past at arm's length.

|x|What stands there|
|-|-|
|0-40|brass folding gate west|
|40-820|floor painted in three broad steps, GUESTS, GUESTS, STAFF (paint only, the floor is level); brass posts every 130 u; canvas fringe y 100-118; a velvet bench GUESTS x 360, a plank STAFF x 640|
|820-920|driver's stand, dial, bell cord|
|920-960|brass folding gate east|

- *Far:* three layers that rise at different speeds: garden walls with washing and one astonished dog, close enough to touch; roofs; the skyline. *Moves:* during the ride they shift 90 u; afterwards their height follows Nico's x; the fringe flutters. *Glows:* lanterns on the posts, passing kitchen windows.
- *Set piece:* the other car, full of waiters throwing silver cloches.

#### `up_plaza` Greyline Plaza, 1920

*First sight.* Black granite under a skin of water. Everything, you included, hangs upside down in it.

|x|What stands there|
|-|-|
|0-290|upper station, six flags|
|300-700|glass pavilion THE GRAND CRESCENT y 128-144, a model on a table x 400-600; a grey ramp on it: LOADING BAY 4|
|760-1120|the fountain, four groups of jets|
|1150-1300|service wall, kitchen steam, **door `deliveries`** x 1240, DELIVERIES y 150-162|
|1310-1400|a pond, WATER BY APPOINTMENT|
|1410-1450|a velvet bench, FOR DISPLAY|
|1460-1730|six granite columns in two rows, y 246 and y 322: cover from golf balls. The lane between them has none|
|1700-1920|tower foot, revolving doors, `greyline` in steel, lower case, y 130-150|

- *Far:* cloud below the edge of the hill, the lit city, one black gap: the pier. *Moves:* jets, flags that turn together, two search beams. *Glows:* slots in the paving; no lamp is ever visible.
- *States:* `late` (3.1); `act4_done` children in the fountain, and somebody has put a toy pier on the model.

#### `up_lobby` The Atrium, 1440

*First sight.* Three glass lifts climb like lanterns while their reflections sink.

|x|What stands there|
|-|-|
|0-290|revolving doors, rope posts|
|300-520|THE FOUNDERS: three bronze heads and one empty oval. The plate says G.C.|
|560-780|the desk, brass bell x 670, a switchboard of forty lamps; three clocks y 128-150: BELLWETHER, MONEY, LUNCH|
|800-1230|white sofas; lifts at x 900, 1040 and 1180, **door `lift`** x 1180|
|1250-1440|champagne cart x 1330, kitchen hatch x 1400|

- *Moves:* lifts, a slow chandelier. *Glows:* lift shafts, the desk. *States:* `late` (3.1).

#### `up_lift` Going Up, 960

*First sight.* The guests' lift is the size of a flat. It has a chandelier and a pianist.

|x|What stands there|
|-|-|
|0-140|double doors, **door `lobby`** x 90|
|160-330|a small grand piano x 240, Walter on his stool|
|340-590|mirror wall, brass floor dial at y 128-150|
|600-640|brass button CLOSE x 620|
|660-820|three windows on the shaft, floors falling past|
|830-960|**door `archive`** x 870, 31 over it|

*Moves:* shaft lights, dial, chandelier. *Glows:* chandelier, button.

#### `up_archive` Floor 31: Records, 1120

*First sight.* Shelves on rails, green lamps, paper snow.

|x|What stands there|
|-|-|
|0-150|**door `lift`** x 90, a coat stand with one umbrella|
|160-260|one shelf marked MISSING y 140-150: every police file that ever got lost|
|270-900|filing shelves on floor rails with cranks at x 300, 560, 820; 49 framed photographs of Kettle Street, one a year, all taken from the bus stop|
|860-900|a clerk's desk, black telephone x 880 on a long cord|
|910-1000|the shredder x 960, its bin. From `a4_line_dead` a dead receiver hangs out of its mouth|
|1000-1120|**door `stairs`** x 1040, PRIVATE y 146-156|

*Moves:* capsules racing through glass tubes at y 130, shredder snow that gets deeper, rolling shelves. *Glows:* staff get lamps: green shades every 130 u.

#### `up_crown` The Crown, 960, scene room

Stairs 40-130 with **door `stairs`** x 90; white carpet, white sofa 300-460; glass wall 480-960 and in front of it one golden horse, No. 12, x 700. *Far:* the whole glittering city with one black gap. No music. *Moves:* aircraft lamp on the roof edge, traffic. *Glows:* only the city.

#### `int_kitchen` Staff Kitchen, 640, hub

|x|What stands there|
|-|-|
|0-170|exit mat, crates, a coat rail|
|170-310|two ranges, copper pans y 128-150|
|320-480|counter, plates circling on a rail y 134-146|
|500-640|wall phone x 560, STAFF CALLS, OUTSIDE LINE y 142-152; a table with yesterday's wedding cake|

*Moves:* plates, steam. *Glows:* ranges, the only warm light uptown. Mags Doyle: "My youngest was a Chain Dog. Was."

### 3.5 Things you can look at

Props with `talk` and `label`; ACTION shows one toast or up to three boxes.

|Prop|Text|
|-|-|
|`telescope`|before `a4_fair`: "The end of the pier. Somebody has hung up washing." `a4_fair`: "A barge. A long way out. It hasn't moved all day." `a4_date`: "She's waving. Not at you. At the telescope." after: "Kettle Street. You can see the diner's lights from here."|
|`harold`|a dime, one card per stage. `a4_pier`: "YOU OWE FOR ELEVEN RIDES." `a4_uptown`, `a4_tower`: "NEVER SHAKE HANDS WITH A MAN WHO COUNTS THEM." `a4_fair`: "SHE ALREADY TOLD YOU. YOU WERE TALKING." `a4_date`: "HOLD THE WALRUS AND THE GIRL'S HAND. DO NOT MIX THEM UP." `a4_sunrise`: "SOMETHING HEAVY IS COMING INTO YOUR LIFE." After: "OPEN TOMORROW. YES, THAT ONE."|
|`dodgems`|"Eight cars. Every bumper has the same phone number painted on it. QUINN GARAGE."|
|`lemon`|"LEMON ICE, 10c. Somebody has painted the ten over a five. Twice."|
|`waffles`|"One waffle, shaped like a walrus. Tusks are extra."|
|`missing`|"Every police file that ever got lost. The newest ones are in Price's handwriting. It looks angry."|
|`line`|"PROPERTY LINE. Somebody has drawn a hopscotch grid across it."|
|`horse12`|"No. 12. The gold is worn off where a child's knees go."|

`medals`, `founders`, `display`, `pond`, `kids_photo` and `table_three` read out what the plans show. The others start something: `striker`, `ducks`, `booth`, `urn` (coffee, full health), `breaker1` to `breaker3`, `bell`, `lift_button`, `crank1` to `crank3`, `bin`, `kitchen_phone`.

### 3.6 Getting about

Where people arrive is fixed by `spawn_position`: `west` (28, 291), `east` (width-28, 291), `south` (85, 330), `door:id` (the door's x, 228), `x:n` (n, 281). `music_if` is a list of condition and track; the first that holds wins, and an empty name is silence.

Bus stops: `bw_steps` ("Seagate Steps", open with `bw_gate_open`) and `up_velvet` ("Velvet Street", with `a4_nana_met`). Seven stops need a scrolling list. Map pins: uptown (370, 50); boardwalk (56, 196), with the left edge of the map redrawn as coast (unsure). `hub: true` on the two kitchens makes them the place Nico wakes up after a defeat. A door with `hide_if` is not offered at all.

```json
{"rooms":{
 "bw_steps":{"name":"Seagate Steps","district":"boardwalk","kind":"exterior","width":1280,"theme":"boardwalk","music":"boardwalk","ambient":"surf_loop","bus_stop":true,"fight_zoom":1.0,"music_if":[["a4_lights_done","fair"]],"walk":[218,344],"doors":[{"id":"beach","x":300,"to":"bw_under","spawn":"east","label":"Down to the beach"}],"exits":{"east":{"to":"oq_kettle","spawn":"west"},"west":{"to":"bw_midway","spawn":"east","requires":"bw_gate_open","locked_text":"CLOSED FOR THE SEASON. The sign doesn't say which season."}},"props":[{"type":"crate","x":240,"y":250},{"type":"telescope","x":430,"y":223,"talk":"telescope","label":"Telescope"},{"type":"bench","x":520,"y":225},{"type":"crate","x":700,"y":332},{"type":"trash_can","x":820,"y":226},{"type":"lamp_post","x":850,"y":221},{"type":"bus_stop","x":1130,"y":222}]},
 "bw_under":{"name":"Under the Boards","district":"boardwalk","kind":"exterior","width":1440,"theme":"boardwalk","music":"boardwalk","ambient":"surf_loop","music_if":[["a4_lights_done","fair"]],"walk":[218,344],"doors":[{"id":"ladder","x":120,"to":"bw_midway","spawn":"door:ladder","label":"Ladder to the Midway"}],"exits":{"east":{"to":"bw_steps","spawn":"door:beach"}},"props":[{"type":"crate","x":420,"y":332},{"type":"barrel","x":560,"y":246},{"type":"crate","x":900,"y":250},{"type":"fish_crate","x":1080,"y":332}],"fight_zoom":1.0},
 "bw_midway":{"name":"The Midway","district":"boardwalk","kind":"exterior","width":1920,"theme":"boardwalk","music":"boardwalk","ambient":"surf_loop","fight_zoom":1.0,"music_if":[["a4_lights_done","fair"]],"walk":[218,344],"doors":[{"id":"taffy","x":760,"to":"int_taffy","spawn":"south","label":"Strand's Taffy Kitchen"},{"id":"ladder","x":1000,"to":"bw_under","spawn":"door:ladder","label":"Ladder to the beach"}],"exits":{"east":{"to":"bw_steps","spawn":"west","requires":"bw_gate_open","locked_text":"Bolted from this side. Tess is working on it."},"west":{"to":"bw_carousel","spawn":"east"}},"props":[{"type":"look_spot","x":95,"y":224,"talk":"waffles","label":"Waffles"},{"type":"trash_can","x":130,"y":226},{"type":"bottle_bucket","x":440,"y":228},{"type":"striker_pad","x":560,"y":230,"talk":"striker","label":"High Striker"},{"type":"breaker_box","x":650,"y":222,"talk":"breaker3","label":"Breaker"},{"type":"lamp_post","x":870,"y":221},{"type":"harold","x":930,"y":224,"talk":"harold","label":"Harold Knows"},{"type":"look_spot","x":1042,"y":224,"talk":"lemon","label":"Lemon stand"},{"type":"breaker_box","x":1080,"y":222,"talk":"breaker2","label":"Breaker"},{"type":"trash_can","x":1120,"y":226},{"type":"look_spot","x":1235,"y":224,"talk":"ducks","label":"Duck gallery"},{"type":"coffee_urn","x":1325,"y":226,"talk":"urn","label":"Coffee","requires":"stage==a4_sunrise"},{"type":"photo_booth","x":1390,"y":222,"talk":"booth","label":"Photo booth"},{"type":"crate","x":1450,"y":250},{"type":"breaker_box","x":1560,"y":222,"talk":"breaker1","label":"Breaker"},{"type":"look_spot","x":1660,"y":222,"talk":"dodgems","label":"Dodgems"},{"type":"lamp_post","x":1770,"y":221}]},
 "bw_carousel":{"name":"The Carousel","district":"boardwalk","kind":"exterior","width":1120,"theme":"boardwalk","music":"boardwalk","fight_zoom":1.0,"music_if":[["a4_lights_done","fair"]],"walk":[218,344],"doors":[],"exits":{"east":{"to":"bw_midway","spawn":"west"},"west":{"to":"bw_wheel","spawn":"east","requires":"a4_lights_done","locked_text":"No lamps past here yet. The dark starts at the second plank."}},"props":[{"type":"medal_wall","x":225,"y":222,"talk":"medals","label":"The wall"},{"type":"barrel","x":850,"y":248},{"type":"barrel","x":960,"y":248}]},
 "bw_wheel":{"name":"Wheel Pier","district":"boardwalk","kind":"exterior","width":1920,"theme":"boardwalk","music":"fair","ambient":"surf_loop","fight_zoom":1.0,"walk":[218,344],"doors":[{"id":"gondola","x":1500,"to":"bw_gondola","spawn":"x:480","label":"The wheel","requires":"stage==a4_date & a4_dance_done | act4_done","locked_text":"Eli waves you off. \"Not yet. Both of you or neither.\"","hide_if":"stage==a4_sunrise"}],"exits":{"east":{"to":"bw_carousel","spawn":"west"}},"props":[{"type":"mooring_post","x":120,"y":222},{"type":"bench","x":300,"y":226},{"type":"mooring_post","x":470,"y":222},{"type":"bench","x":700,"y":226},{"type":"desk_bell","x":960,"y":236,"talk":"bell","label":"Ring","requires":"stage==a4_sunrise"},{"type":"bench","x":1020,"y":226},{"type":"breaker_box","x":1130,"y":222},{"type":"trash_can","x":1890,"y":226}]},
 "bw_gondola":{"name":"Top of the Wheel","district":"boardwalk","kind":"exterior","width":960,"theme":"boardwalk","music":"fair","ambient":"surf_loop","scene":true,"walk":[218,344],"doors":[{"id":"off","x":60,"to":"bw_wheel","spawn":"door:gondola","label":"Step off"}],"exits":{},"props":[]},
 "int_taffy":{"name":"Strand's Taffy Kitchen","district":"boardwalk","kind":"interior","width":640,"theme":"taffy_interior","music":"safe_hub","walk":[232,344],"safe":true,"doors":[],"exits":{"south":{"to":"bw_midway","spawn":"door:taffy","x0":40,"x1":130}},"props":[{"type":"stool","x":330,"y":276},{"type":"counter_taffy","x":400,"y":262},{"type":"photo_wall","x":540,"y":234,"talk":"kids_photo","label":"The photographs"}],"hub":true},
 "up_velvet":{"name":"Velvet Street","district":"uptown","kind":"exterior","width":1760,"theme":"uptown","music":"uptown","ambient":"street_loop","bus_stop":true,"walk":[218,344],"doors":[],"exits":{"west":{"to":"nm_marquee","spawn":"door:velvet"},"east":{"to":"up_incline","spawn":"west"}},"props":[{"type":"trash_can","x":90,"y":226},{"type":"lamp_post","x":240,"y":221},{"type":"hydrant","x":540,"y":228},{"type":"bench","x":620,"y":226},{"type":"brass_line","x":780,"y":228,"talk":"line","label":"PROPERTY LINE","hide_if":"quest:velvet4=done"},{"type":"planter","x":1140,"y":228},{"type":"mailbox","x":1290,"y":223},{"type":"planter","x":1400,"y":228},{"type":"bus_stop","x":1620,"y":222}]},
 "up_incline":{"name":"The Hill Incline","district":"uptown","kind":"exterior","width":960,"theme":"uptown","music":"uptown","fight_zoom":1.0,"walk":[218,344],"doors":[],"exits":{"west":{"to":"up_velvet","spawn":"east"},"east":{"to":"up_plaza","spawn":"west"}},"props":[{"type":"velvet_bench","x":360,"y":226},{"type":"bench","x":640,"y":226}]},
 "up_plaza":{"name":"Greyline Plaza","district":"uptown","kind":"exterior","width":1920,"theme":"uptown","music":"uptown","ambient":"fountain_loop","fight_zoom":1.0,"walk":[218,344],"doors":[{"id":"deliveries","x":1240,"to":"int_kitchen","spawn":"south","label":"DELIVERIES"}],"exits":{"west":{"to":"up_incline","spawn":"east","requires":"!stage==a4_tell","locked_text":"\"The car is full of cake, sir.\""},"east":{"to":"up_lobby","spawn":"west"}},"props":[{"type":"planter_tall","x":220,"y":226},{"type":"sign_stand","x":1330,"y":222,"talk":"pond","label":"Notice"},{"type":"velvet_bench","x":1420,"y":226,"talk":"display","label":"FOR DISPLAY"},{"type":"column","x":1470,"y":246},{"type":"column","x":1520,"y":322},{"type":"column","x":1570,"y":246},{"type":"column","x":1620,"y":322},{"type":"column","x":1670,"y":246},{"type":"column","x":1720,"y":322}]},
 "up_lobby":{"name":"The Atrium","district":"uptown","kind":"exterior","width":1440,"theme":"uptown","music":"uptown","walk":[218,344],"doors":[{"id":"lift","x":1180,"to":"up_lift","spawn":"door:lobby","label":"Lift","requires":"a4_lobby_clear","locked_text":"\"The lifts are for people with appointments, sir.\""}],"exits":{"west":{"to":"up_plaza","spawn":"east"}},"props":[{"type":"velvet_rope","x":240,"y":240},{"type":"sign_stand","x":410,"y":222,"talk":"founders","label":"The founders"},{"type":"counter_desk","x":670,"y":248,"talk":"bell","label":"The desk bell"},{"type":"velvet_rope","x":860,"y":240},{"type":"champagne_cart","x":1330,"y":244}]},
 "up_lift":{"name":"Going Up","district":"uptown","kind":"exterior","width":960,"theme":"uptown","music":"uptown","fight_zoom":1.0,"walk":[218,344],"doors":[{"id":"lobby","x":90,"to":"up_lobby","spawn":"door:lift","label":"Lobby"},{"id":"archive","x":870,"to":"up_archive","spawn":"door:lift","label":"Floor 31","requires":"a4_lift_done","locked_text":"Not there yet. The pianist turns a page."}],"exits":{},"props":[{"type":"lift_piano","x":240,"y":240},{"type":"lift_button","x":620,"y":222,"talk":"lift_button","label":"CLOSE"}]},
 "up_archive":{"name":"Floor 31: Records","district":"uptown","kind":"exterior","width":1120,"theme":"uptown","music":"uptown","walk":[218,344],"doors":[{"id":"lift","x":90,"to":"up_lift","spawn":"door:archive","label":"Lift"},{"id":"stairs","x":1040,"to":"up_crown","spawn":"door:stairs","label":"Private stairs","requires":"boss_quill","locked_text":"PRIVATE. The lettering is very sure of itself."}],"exits":{},"props":[{"type":"shelf_missing","x":210,"y":226,"talk":"missing","label":"MISSING"},{"type":"shelf_crank","x":300,"y":224,"talk":"crank1","label":"Crank"},{"type":"filing_cabinet","x":440,"y":226},{"type":"shelf_crank","x":560,"y":224,"talk":"crank2","label":"Crank"},{"type":"shelf_crank","x":820,"y":224,"talk":"crank3","label":"Crank"},{"type":"desk_phone","x":880,"y":224,"hide_if":"a4_line_dead"},{"type":"phone_receiver","x":930,"y":226,"requires":"a4_line_dead"},{"type":"shredder","x":960,"y":228,"talk":[["boss_quill","bin"]],"label":"The bin"}]},
 "up_crown":{"name":"The Crown","district":"uptown","kind":"exterior","width":960,"theme":"uptown","music":"uptown","scene":true,"music_if":[["stage==a4_tower",""]],"walk":[218,344],"doors":[{"id":"stairs","x":90,"to":"up_archive","spawn":"door:stairs","label":"Down"}],"exits":{},"props":[{"type":"horse_12","x":700,"y":232,"talk":"horse12","label":"No. 12","hide_if":"act4_done"}]},
 "int_kitchen":{"name":"Staff Kitchen","district":"uptown","kind":"interior","width":640,"theme":"staff_interior","music":"safe_hub","walk":[232,344],"safe":true,"doors":[],"exits":{"south":{"to":"up_plaza","spawn":"door:deliveries","x0":40,"x1":130}},"props":[{"type":"stool","x":330,"y":276},{"type":"counter_canteen","x":400,"y":262},{"type":"wall_phone","x":560,"y":236,"talk":"kitchen_phone","label":"Phone"}],"hub":true}
}}
```

## 4. The gangs

### 4.1 The Front Desk, id `desk`

*The joke:* perfect service at the wrong moment. Burgundy, brass buttons, white gloves. Needs two new hat branches in the character generator (pillbox, doorman's cap).

|Kind|Who|Look|Says|
|-|-|-|-|
|brawler|doorman|long coat, cap|"Allow me, sir."|
|flanker|valet|short jacket, pillbox hat askew|"Your coat, sir?"|
|blocker|umbrella man|open umbrella as his guard|"Do mind the rain, sir." (There is no rain.)|
|heavy|porter|rolled sleeves, a trunk|"Is that heavy, sir? Good."|
|weapon|caddy|flat cap, golf club|hits first, then: "Fore."|
|thrower|waiter|white jacket, silver cloches|"Your supper, sir."|

*Group rule, `queue: true`: they form a line.* The man in front attacks. The others stand 26 u apart behind him, in his lane, instead of circling. When he drops, the next steps up at once: "Next, please." Valets and waiters do not queue.
- *The answer:* a line is a bowling alley. A blow that **travels** and knocks a man down also fells everybody within 34 u behind him, one after the other, and each of them takes 12 power, as much as a hard kick. What travels: jump kick, dropkick, running punch, Shoulder Charge, Sliding Tackle, Guard Counter, Oath Breaker, anything thrown, anybody thrown (key `bowls` in `attacks.json`). The last PUNCH of the string floors only the man it hits. Mashing works; bowling is about twice as quick.
- *The second man is not idle.* Every 150 ticks he pokes past the first with umbrella or club: 18 ticks of tell, 62 u of reach, 6 power, no knockdown. Leave the lane, block it, or bowl first.
- *Strong saves* (5.3) meet two lines, one on each side of Nico, each with its own first man. *Relaxed:* one line, no poke.

An earlier form is in the branch (`core/manners.gd`): there every knockdown topples the line and costs 5% of health. Change it to the text above, and play it in grey boxes before any Front Desk sheet is drawn.

### 4.2 The Strands, id `strands`

*The joke:* Birdie's nephews and nieces have guarded a fair nobody visits for nine years, and they are performers. Sky blue and cream, bow ties, straw boaters (third new hat). Barker (brawler), tumbler (flanker), Little Ed, who is enormous (heavy), juggler (thrower, milk bottles), sandwich-board man (blocker) and mallet girl (weapon), both only in New Game+; all six sheets must exist or the sprite test fails.

*Group rule, `announce: true`.* Each calls his move in a bubble before the wind-up ("Ladies and gentlemen: my elbow!") and, if it lands, bows for 20 ticks with his guard down. After boss 1 the same sheets run the stalls.

### 4.3 The Strike Crew

No new art: old Yard and Saints sprites named "Strike Crew", men hired by the hour to pull the pier down. They have no trick. Otto is the trick: he hires them one at a time, as they get up (5.2, no. 13), and they put the fair back up.

```json
{"gangs":{
 "desk":{"name":"The Front Desk","weapons":["golf_club","umbrella","golf_club"],"throw":"cloche","queue":true},
 "strands":{"name":"The Strands","weapons":["mallet","bat","broom"],"throw":"milk_bottle","announce":true}
},
"weapons":{
 "umbrella":{"name":"Umbrella","family":"long","attack":"swing_long","power":11,"durability":22,"throw_power":9,"throw":"spin","icon":"w_umbrella","sprite":"umbrella","break_fx":"debris_wood"},
 "golf_club":{"name":"Golf Club","family":"long","attack":"swing_long","power":13,"durability":22,"throw_power":12,"throw":"spin","icon":"w_golf_club","sprite":"golf_club","break_fx":"debris_metal"},
 "mallet":{"name":"Striker Mallet","family":"short","attack":"swing_short","power":9,"durability":26,"throw_power":11,"throw":"spin","icon":"w_mallet","sprite":"mallet","break_fx":"debris_wood"},
 "cloche":{"name":"Silver Cloche","family":"throwable","attack":"","power":0,"durability":1,"throw_power":13,"throw":"bounce","icon":"w_cloche","sprite":"cloche","break_fx":"debris_metal","break_sfx":"metal_clang"},
 "milk_bottle":{"name":"Milk Bottle","family":"throwable","attack":"","power":0,"durability":1,"throw_power":12,"throw":"break","icon":"w_milk_bottle","sprite":"milk_bottle","break_fx":"debris_glass","break_sfx":"bottle_break"},
 "baseball":{"name":"Baseball","family":"throwable","attack":"","power":0,"durability":1,"throw_power":10,"throw":"bounce","icon":"w_baseball","sprite":"baseball","break_fx":"dust"},
 "trunk":{"name":"Steamer Trunk","family":"heavy","attack":"","power":0,"durability":1,"throw_power":18,"throw":"roll","knockdown":true,"carry":true,"icon":"w_trunk","sprite":"trunk","break_fx":"debris_wood","break_sfx":"crate_break"},
 "cake_box":{"name":"Cake for Thirty-One","family":"heavy","attack":"","power":0,"durability":1,"throw_power":6,"throw":"break","carry":true,"icon":"w_cake_box","sprite":"cake_box","break_fx":"dust","break_sfx":"splash"}
}}
```

## 5. The fights

### 5.1 Wave plan

All tier 7. "Plain" means no gimmick: five waves are plain on purpose.

|Room|Waves|What makes it different|
|-|-|-|
|`oq_kettle`|`a4_k1` 2B 1W, then `a4_k2` 2B 1K 1F from both sides|nails; then plain, the first queue|
|`bw_steps`|`s1` 2B 1F 1T, between the view and the lady|plain; teaches the bow|
|`bw_under`|`u1` 2F 1B 1T from above; `u2` Little Ed at the ladder, 2F 1B 1T|the tide|
|`bw_midway`|`m1` 2B 2F 1T both sides; `m2` 1H 2B 1T|Double Play; then plain|
|`bw_carousel`|boss 1|throw and catch|
|`up_velvet`|`v1` 2B 1F; `v2` server 2K 1T 1W|plain; the server|
|`up_incline`|`i1` 2B 1F 1K; `i2` 1B 1H 1T|plain, in a moving car; then the other car|
|`up_plaza`|`p2` 2B 1H 1K 1T; `p3` 2W 1B 1K|fountain jets; golf|
|`up_lobby`|`a1` 2B 1K 1T, 2F for each bell; `tuck1` Tuck and 2B|the bell; the supper|
|`up_lift`|five floors, 5 to 14 men|the door button decides how many|
|`up_archive`|three pairs running away, 2K on guard; boss 2|you do the chasing|
|`bw_steps`, `a4_fair`|`st1` 2B 1H 1F|every man you floor changes sides|
|`bw_midway`, `a4_fair`|`l1` 2B 1F; `l2` 2B 1K; `l3` 1B 1F 1K, in one running fight|defend the lights|
|`bw_wheel`|boss 3 with `w1` Tuck 2B 1F, `w2` 1B 1F 1H|a queue under a wrecking ball|

**Count:** 94 to 109 story fighters, depending on bells and doors. **XP:** about 6,100 from fighters and 2,900 from bosses. By the shipped formula a level 14 player ends at 17, or 18 with the side jobs, which opens Triple Kick, Sliding Tackle and workbench tier 4. Four patrols (`up1`, `vp1`, `vp2`, `pp1`) return after the act.

**Sides.** In a room walked westward (`from_east` on the wave) two men in three must come from the west, in front of Nico; today the engine sends them from behind. Rows with `x` stand there from the first tick.

No room loads more than six fighter sheets, Nico and Tess included. So Duke is away from Kettle Street during `a4_west`, and in these two districts `ngplus_wave` may only add a kind the room's own waves already use, otherwise one more brawler.

### 5.2 The special rules, step by step

**Warnings.** Every hazard uses one helper (`core/lane_hazard.gd`): a marked strip or ring, a sound, `warn` ticks, then a push, a launch or a hit on everybody inside, both teams. Relaxed multiplies warnings and stun times by 1.35. A strip is never under 70 ticks for anybody, because Nico changes depth at only 57 u/s. Only rings get shorter for strong saves, and their red part never under 48.

**Locks.** Exits lock by themselves only for waves with `lock` and in boss fights. The scenes that start `manual` waves lock the room themselves and open it at their end: the ride (the gates are shut), the Atrium ("The doors are for people who are leaving, sir."), the lift ("Not between floors."), the Paper Trail ("Those boxes first!"), the lights ("Get the lights on!"), all of boss 3. Never put `lock` on their rows, or the doors open after every floor.

**Coming back.** Each of these scenes starts from an event that fires until its own flag is set. A closed browser or a defeat therefore starts the scene again at the last step it saved, and nothing can stay half done.

**A scene ends with its room.** If the room changes while a talk is open (a bus, a debug jump, the way back to the hub), `world.gd` closes the text box, and `Story._say` never returns into another room: whatever the scene still wanted to do is dropped, its flag stays unset, and it starts again on the next visit. A scene that changes rooms on purpose must not do so while a `_say` is open.

**No fight without an end.** A fighter who has not come nearer to Nico for a while looks for another side of him (`enemy.gd` `_open_side`, `start_afresh`), and a room in which nobody has been hit for 40 seconds calls everybody who is left to him (`room.gd` `patience`, `_watch_standstill`). Before this one man behind a crate could hold a street shut for good. Since 1.9 the fights a scene starts itself (`Story._fight`) have the same net, men of every gang walk round what stands in their way, and whoever comes into the picture or leaves it does so too (`after_round`).

**Skipping.** Scenes without a text box (the fence, the wheel, the dance, the dawn) show the SKIP button in the same corner (`DateThings.Skipper`); it jumps to the state in which the scene would have ended.

1. **Nails** (`a4_k1`). Three men start at x 560, 700 and 1030 and nail at the doors x 460, 700 and 1030 (`errand` `nail`). Before the scene three `desk` NPCs stand where they start; NPCs and fighters are swapped in one tick. After 240 undisturbed ticks a notice is up, HUD `NOTICES 1/3`. One hit stops a man and he fights. Dot tears each notice down after 10 s. It cannot be lost. Meanwhile the street answers from its doors and windows, and these voices return in the roll call: Suds & Duds (x 700) "You're nailing my dryer vent!"; Mrs. Henderson (560) "They burned one on us already."; Mr. Abel (820) "Some of us are seventy-four!"; the man from No. 16 (930) "Not on the garage! It's NEW!"
2. **Tide** (`bw_under`). Every 540 ticks, warning 70 (foam line, surf sound), the water over y 305-344 carries everybody 90 u east in 60 ticks. No damage. The upper lanes stay dry. Men who drop from the boards are announced on the sand: a round shadow and falling dust at the landing spot for 45 ticks (wave key `drop`), and a creak.
3. **Double Play.** While Nico holds something throwable and Tess is up, she stands 70 u ahead in his lane and taps her bat. A throw that passes her within 14 u of depth flies on at 1.6 times the speed through the whole lane, 1.5 times the damage, everybody down. Without her a throw is a normal throw. Taught in `m1` (four milk bottles lie about; hint "Throw it to Tess."), a game on the date, last used on Tuck's queue.
4. **The server** (`v2`). He walks to x 1010 behind two umbrellas and stands there 180 ticks. If he gets that far, the plum door opens a hand's breadth, a voice says "Wrong house," and it shuts on his nose: he slides back 60 u and starts again. Odette herself comes out when they are all down.
5. **The ride and the other car** (`a4_ride`). At x 110 both gates shut, the car starts, `i1` steps on. After 35 s, or when `i1` is down, the other car passes at arm's length in 6 s: five rings on the floor, 40 ticks apart, 72 ticks of warning each, 5% a cloche, and `i2` steps across. When both waves are down the car arrives, the gates open, `a4_ride_done`.
6. **Jets** (`p2`). One of four rows shimmers for 70 ticks, then throws up whoever stands on it, 6%. The next row follows after 210 ticks. Time it under the queue.
7. **Golf** (`p3`). The caddies stay between the last columns, x 1700 (`p3` starts at x 1410; nobody is driven closer than 40 u to the room's end, because the camera cannot follow there). Every 150 ticks one steps into Nico's lane, the lane is marked for 70 ticks, and a ball rolls west along it at 260 u/s (projectile kind `roll`, 7%, knockdown). It stops at the first column, so the rows at y 246 and 322 are cover and the middle is not. It bowls through a queue like anything else. Get past the columns and they fight like caddies.
8. **The cake.** At x 120 a flustered porter puts a box in Nico's arms. While he carries it everybody is lovely: they hold doors, and three guests tip him $1. At x 1080 he gets $5, and the first bell never rings. It ends when he arrives, throws it, puts it down, hits somebody, or after 60 s; only then is `a4_cake_done` set and the bell fight can start. Whoever leaves the room is offered the cake again.
9. **The bell** (event `a4_lobby`, wave `a1`). Every 12 s a bellhop (`hop`) runs from the kitchen hatch to the desk, x 670. If he rings, two valets come (`bell1`, `bell2`, `bell3`); three times at most. Touch him first and he resigns: "Oh, thank you, sir." After the third, or when `a1` is down to one man, Tess jams the switchboard (`a4_bell_out`) and the bell is Nico's: ACTION, "You rang, sir?", every Desk man within 320 u stands to attention in a queue for 150 ticks, once every 12 s. A Shoulder Charge does the rest.
10. **Supper** (`tuck1`). Mr. Tuck, head concierge: umbrella guard from the front, `tuck_thrust`, 2.2 times a blocker's health. At half health he rings. A waiter crosses from x 1400 with a silver tray in 390 ticks. Reach the waiter first, with ACTION or any hit, and the meal is Nico's, 25% of his health: "For the thirty-first floor, sir?" "That's me." If it arrives, Tuck puts on a napkin, heals 14% and stands wide open for 90 ticks. Then: "I shall have to ask you... to use... the other lift." He gives up his gloves (gear `white_gloves`).
11. **Going Up** (event `a4_lift`, waves `f4` to `f27`). Floors 4, 8, 12, 20, 27: ding, the door at x 870 opens and men step in, one every 40 ticks (wave key `gap`). The brass button at x 620 (ACTION, 30 ticks) shuts it, and whoever has not stepped in stays outside (`room.close_wave`). Quick hands meet 5 men, slow hands 14. The lift moves on 4 s after the last man is down.
12. **Paper Trail** (event `a4_paper`, waves `paper1` to `paper3`). Three pairs of men carry boxes to the shredder at x 960, 4 s apart, from x 330, 430 and 530: HENDERSON, ODETTE V.; STRAND, BENNY; LUCKY SPOON, PRECINCT. Feeding a box takes 90 ticks. A man who is hit drops his: the name flies up large, stays on the HUD (`SAVED HENDERSON, BENNY`), $20 and one line in the ending. The three cranks work already (6.2), so a rolling shelf stops a runner and the boss's machine is known. Any count passes, even none: what went in lies in the bin and can be read there after the boss (prop `bin`), for the line but not the money.
13. **Hired** (`st1`). Otto comes through the arch as the fight starts, HUD `HIRED 0/4`. The men have six tenths of their health, and each one who goes down gets up as a neighbour (an NPC on the same sheet) and walks off to the arch with a ladder. The first: "Eleven bucks an hour, man. I got two girls and a truck payment." Otto: "Twelve. Same work. Backwards." The others: "Twelve?" "Twelve."
14. **The lights** (`a4_lights`). HUD `LIGHTS 0/3`. The breaker at x 1560 glows. ACTION, or any blow, throws it; after 10 s Tess does: "I've got it." The stretch comes on with a thump, `a4_brk1` is saved, `l1` comes from the west, and one of its men walks to the breaker to switch it off again (`errand`, 120 undisturbed ticks). One hit and he fights; if he manages it, the stretch goes dark, the flag is cleared and the breaker glows again. As soon as he is stopped the next breaker glows, x 1080 (`l2`), then x 650 (`l3`), whoever is still standing. It cannot be lost: 60 s after the third first came on, Tess puts her back to the box: "I've got this one. You've got him." When three are lit and the men are down: `a4_lights_done`, night, the open fair.

### 5.3 Strong saves: more hands, not more skin

Decided once, at the start of the act, so levelling up always helps.

|Level at the start|Flag|What changes|
|-|-|-|
|up to 17|none|tier 7, one queue, two attackers|
|18 to 22|`a4_band1`|tier 7 health; the Front Desk forms two queues, other gangs send a third attacker; they guard more often (+0.15) and react 5 ticks sooner|
|23 and up|`a4_band2`|tier 8, and the same; rings 20% shorter|

*Bosses.* Birdie: health x1.2 or x1.45, and pairs from 75% of it instead of 50%. Quill: health x1.2 or x1.45 (the twins stay as they are), four envelopes. The crane: no more health. In band 2 its ring follows for 38 ticks and is red for 48 in all phases (instead of the 20%), and the script adds one brawler to `w1`. New Game+ has its own health factor: a boss takes the **larger** of the two, never both, so Birdie in cycle 3 has 1,628 and not 2,361.

Set pieces take a share of health from both sides, so they never go stale. Relaxed ignores the third attacker and the second queue. At level 30 XP is worthless, so every chain also pays gear, a keepsake or money.

```json
{"rooms":{
 "oq_kettle (add)":{"npcs":[{"id":"dot","x":430,"y":234,"mode":"idle","facing":1,"requires":"stage==a4_west","talk":false},{"id":"tess","x":960,"y":238,"mode":"idle","requires":"stage==a4_west & tess_met","talk":false},{"id":"desk","sprite":"desk_brawler","x":560,"y":236,"mode":"idle","requires":"stage==a4_west & !a4_hammer_seen","talk":false},{"id":"desk","sprite":"desk_brawler","x":700,"y":236,"mode":"idle","requires":"stage==a4_west & !a4_hammer_seen","talk":false},{"id":"desk","sprite":"desk_weapon","x":1030,"y":236,"mode":"idle","requires":"stage==a4_west & !a4_hammer_seen","talk":false},{"id":"pip","x":1030,"y":238,"mode":"idle","requires":"a4_evening & !act4_done","talk":false},{"id":"biscuit","x":812,"y":238,"mode":"idle","requires":"a4_evening & !act4_done","talk":false},{"id":"alvarez","x":790,"y":238,"mode":"idle","requires":"a4_evening & !act4_done","talk":false},{"id":"mara","x":640,"y":238,"mode":"idle","requires":"a4_evening & !act4_done","talk":false},{"id":"dot","x":460,"y":238,"mode":"idle","requires":"a4_evening & !act4_done","talk":false},{"id":"birdie","x":250,"y":238,"mode":"idle","requires":"a4_evening & !act4_done","talk":false}],"waves":[{"id":"a4_k1","at":620,"from_east":true,"requires":"stage==a4_west & a4_hammer_seen","lock":true,"lock_text":"They're still nailing!","enemies":[{"id":"desk_brawler","tier":7,"x":560,"y":236,"errand":{"kind":"nail","ticks":240,"spots":[[460,232],[700,232],[1030,232]]}},{"id":"desk_brawler","tier":7,"x":700,"y":236,"errand":{"kind":"nail","ticks":240,"spots":[[460,232],[700,232],[1030,232]]}},{"id":"desk_weapon","tier":7,"x":1030,"y":236,"weapon":"mallet","errand":{"kind":"nail","ticks":240,"spots":[[460,232],[700,232],[1030,232]]}}],"on_clear":true},{"id":"a4_k2","at":360,"from_east":true,"requires":"stage==a4_west & a4_nails_done","lock":true,"lock_text":"\"Do mind the step, sir.\"","from":"both","on_clear":true,"enemies":[{"id":"desk_brawler","tier":7},{"id":"desk_blocker","tier":7},{"id":"desk_brawler","tier":7},{"id":"desk_flanker","tier":7}]}],"events":[{"id":"a4_hammer","at":620,"from_east":true,"requires":"stage==a4_west & !a4_hammer_seen","calm":true},{"id":"a4_walk","at":0,"requires":"a4_evening & !act4_done"},{"id":"a4_shadows","at":130,"from_east":true,"requires":"a4_evening & !act4_done"}]},
 "bw_steps":{"npcs":[{"id":"tess","x":1150,"y":240,"mode":"idle","requires":"stage==a4_pier & !a4_view_seen","talk":false},{"id":"tess","x":90,"y":240,"mode":"idle","requires":"stage==a4_pier & a4_view_seen & !a4_late_seen"},{"id":"tess","sprite":"tess_fair","x":960,"y":238,"mode":"idle","facing":1,"requires":"stage==a4_date & !a4_arch_done","talk":false},{"id":"tuck","x":745,"y":238,"mode":"idle","requires":"act4_done"}],"waves":[{"id":"s1","at":900,"from_east":true,"requires":"stage==a4_pier","lock":true,"lock_text":"\"Fair's closed! Come back never!\"","enemies":[["strands_brawler",2],["strands_flanker",1],["strands_thrower",1]]},{"id":"st1","at":1180,"from_east":true,"requires":"stage==a4_fair & !a4_crew_done","lock":true,"lock_text":"Otto is talking to them.","say":"Strike Crew! It all comes down tonight!","enemies":[{"id":"yard_brawler","name":"Strike Crew","hp_mult":0.6},{"id":"yard_brawler","name":"Strike Crew","hp_mult":0.6},{"id":"yard_heavy","name":"Strike Crew","hp_mult":0.6},{"id":"saints_flanker","name":"Strike Crew","hp_mult":0.6}],"on_clear":true}],"events":[{"id":"a4_catchup","at":1180,"from_east":true,"requires":"stage==a4_pier & !a4_view_seen & !tess_roof_done"},{"id":"a4_view","at":1180,"from_east":true,"requires":"stage==a4_pier & !a4_view_seen & tess_roof_done"},{"id":"a4_lady","at":860,"from_east":true,"calm":true,"requires":"stage==a4_pier & a4_view_seen & !a4_lady_seen"},{"id":"a4_arch","at":900,"requires":"stage==a4_date & !a4_arch_done"}]},
 "bw_under":{"npcs":[{"id":"tess","x":664,"y":244,"mode":"idle","facing":1,"requires":"stage==a4_pier & !a4_late_seen","talk":false}],"waves":[{"id":"u1","at":1050,"from_east":true,"requires":"stage==a4_pier","lock":true,"lock_text":"They come down between the piles!","from":"back","enemies":[["strands_flanker",2],["strands_brawler",1],["strands_thrower",1]],"drop":45},{"id":"u2","at":480,"from_east":true,"requires":"stage==a4_pier & a4_late_seen","lock":true,"lock_text":"Little Ed is holding the ladder.","enemies":[{"id":"strands_heavy","name":"Little Ed","x":170,"y":236},["strands_flanker",2],["strands_brawler",1],["strands_thrower",1]]},{"id":"up1","at":900,"from_east":true,"requires":"act4_done","respawn":true,"enemies":[["desk_brawler",2],["desk_flanker",1]]}],"events":[{"id":"a4_late","at":760,"from_east":true,"calm":true,"requires":"stage==a4_pier & !a4_late_seen"}],"machines":[{"id":"tide","kind":"push","rects":[[0,1440,305,344]],"every":540,"warn":70,"active":60,"push":90,"dir":1,"sfx":"surf"}]},
 "bw_midway":{"npcs":[{"id":"otto","x":1700,"y":238,"mode":"idle","requires":"a4_crew_done & !act4_done"},{"id":"strand_tumbler","sprite":"strands_flanker","x":1430,"y":238,"mode":"idle","requires":"stage>=a4_date"},{"id":"strand_juggler","sprite":"strands_thrower","x":1200,"y":238,"mode":"idle","requires":"stage>=a4_date"},{"id":"strand_ed","sprite":"strands_heavy","x":610,"y":238,"mode":"idle","requires":"stage>=a4_date"},{"id":"strand_barker","sprite":"strands_brawler","x":470,"y":238,"mode":"idle","requires":"stage>=a4_date"},{"id":"dot","x":1290,"y":238,"mode":"idle","requires":"stage==a4_sunrise"},{"id":"birdie","x":500,"y":238,"mode":"idle","requires":"stage==a4_sunrise"},{"id":"tess","x":1760,"y":240,"mode":"idle","facing":1,"requires":"stage==a4_fair & !a4_lights_done","talk":false}],"waves":[{"id":"m1","at":0,"requires":"stage==a4_pier & a4_ladder_seen","lock":true,"lock_text":"Family meeting. You are the subject.","from":"both","on_clear":true,"enemies":[["strands_brawler",2],["strands_flanker",2],["strands_thrower",1]]},{"id":"m2","at":430,"from_east":true,"requires":"stage==a4_pier & a4_ladder_done","lock":true,"lock_text":"Little Ed again. Bigger.","enemies":[["strands_heavy",1],["strands_brawler",2],["strands_thrower",1]]},{"id":"l1","manual":true,"from":"left","enemies":[{"id":"desk_brawler","errand":{"kind":"switch","ticks":120,"spots":[[1560,236]]}},["desk_brawler",1],["desk_flanker",1]]},{"id":"l2","manual":true,"from":"left","enemies":[{"id":"desk_brawler","errand":{"kind":"switch","ticks":120,"spots":[[1080,236]]}},["desk_brawler",1],["desk_blocker",1]]},{"id":"l3","manual":true,"from":"left","enemies":[{"id":"desk_brawler","errand":{"kind":"switch","ticks":120,"spots":[[650,236]]}},["desk_flanker",1],["desk_blocker",1]]}],"events":[{"id":"a4_ladder","at":0,"requires":"stage==a4_pier & !a4_ladder_seen"},{"id":"a4_lights","at":1840,"from_east":true,"requires":"stage==a4_fair & a4_crew_done & !a4_lights_done"},{"id":"a4_antenna","at":0,"requires":"stage==a4_fair & a4_lights_done"},{"id":"a4_booth","at":1390,"from_east":true,"requires":"stage==a4_date & a4_arch_done & !a4_booth_done"},{"id":"a4_strikes","at":480,"from_east":true,"requires":"stage==a4_date & a4_booth_done & !a4_bottles_done"},{"id":"a4_four","at":0,"requires":"stage==a4_sunrise & !a4_four_seen"}],"pickups":[{"weapon":"milk_bottle","x":940,"y":300},{"weapon":"milk_bottle","x":1060,"y":262},{"weapon":"milk_bottle","x":1120,"y":326},{"weapon":"milk_bottle","x":400,"y":300},{"weapon":"baseball","x":1240,"y":316}]},
 "bw_carousel":{"npcs":[{"id":"birdie","x":1010,"y":238,"mode":"idle","requires":"boss_birdie & !stage==a4_sunrise"},{"id":"walter","x":880,"y":236,"mode":"idle","requires":"quest:harold3=done"}],"waves":[],"boss":{"id":"birdie","at":700,"from_east":true,"requires":"stage==a4_pier","bosses":["birdie"],"intro":"birdie_intro","music":"boss","x":470},"events":[{"id":"a4_dance","at":640,"from_east":true,"requires":"stage==a4_date & a4_bottles_done & !a4_dance_done"}]},
 "bw_wheel":{"npcs":[{"id":"eli","x":1612,"y":236,"mode":"idle","facing":-1,"requires":"stage==a4_date"},{"id":"eli","x":1612,"y":236,"mode":"idle","facing":-1,"requires":"stage==a4_sunrise","talk":false}],"waves":[{"id":"w1","manual":true,"enemies":[{"id":"desk_blocker","name":"Mr. Tuck","sprite":"tuck","weapon":"umbrella","hp_mult":1.6,"attacks":[["tuck_thrust",3],["swing_long",1]]},["desk_brawler",2],["desk_flanker",1]]},{"id":"w2","manual":true,"enemies":[["desk_brawler",1],["desk_flanker",1],["desk_heavy",1]],"from":"left"}],"boss":{"id":"georgina","at":560,"from_east":true,"requires":"stage==a4_sunrise & !a4_ball_p2","bosses":["georgina"],"intro":"georgina_intro","music":"crane","x":300},"events":[{"id":"a4_crane_again","at":0,"requires":"stage==a4_sunrise & a4_ball_p2 & !boss_georgina"},{"id":"a4_dawn","at":0,"requires":"boss_georgina & !a4_evening"}]},
 "bw_gondola":{"npcs":[],"waves":[],"events":[{"id":"a4_gondola","at":0,"requires":"stage==a4_date & a4_dance_done & !a4_date_done"},{"id":"wheel_again","at":0,"requires":"act4_done"}]},
 "int_taffy":{"npcs":[{"id":"pepper","x":400,"y":246,"mode":"behind_counter","shop":"taffy"}],"waves":[],"events":[]},
 "up_velvet":{"npcs":[{"id":"odette","x":1010,"y":236,"mode":"idle","requires":"a4_nana_met"}],"waves":[{"id":"v1","at":380,"requires":"stage==a4_uptown","lock":true,"lock_text":"\"Residents only, sir.\"","enemies":[["desk_brawler",2],["desk_flanker",1]]},{"id":"v2","at":880,"requires":"stage==a4_uptown","lock":true,"lock_text":"He's walking to Odette's door!","on_clear":true,"say":"\"Papers for the lady at number twelve.\"","enemies":[{"id":"desk_brawler","name":"Process Server","hp_mult":1.4,"errand":{"kind":"serve","ticks":180,"spots":[[1010,232]]}},{"id":"desk_blocker","protects":"desk_brawler"},{"id":"desk_blocker","protects":"desk_brawler"},["desk_thrower",1],["desk_weapon",1]]},{"id":"vp1","at":500,"requires":"act4_done","respawn":true,"enemies":[["desk_brawler",1],["desk_flanker",2]]},{"id":"vp2","at":1300,"requires":"act4_done","respawn":true,"enemies":[["desk_brawler",1],["desk_weapon",1],["desk_thrower",1]]}],"events":[]},
 "up_incline":{"npcs":[],"waves":[{"id":"i1","manual":true,"enemies":[["desk_brawler",2],["desk_flanker",1],["desk_blocker",1]]},{"id":"i2","manual":true,"enemies":[["desk_brawler",1],["desk_heavy",1],["desk_thrower",1]]}],"events":[{"id":"a4_ride","at":110,"requires":"stage==a4_uptown & !a4_ride_done"}]},
 "up_plaza":{"npcs":[{"id":"mara","x":520,"y":238,"mode":"idle","requires":"stage==a4_uptown & !a4_model_seen","talk":false}],"waves":[{"id":"p2","at":1000,"requires":"stage==a4_uptown","lock":true,"lock_text":"\"Do mind the water feature.\"","enemies":[["desk_brawler",2],["desk_heavy",1],["desk_blocker",1],["desk_thrower",1]]},{"id":"p3","at":1410,"requires":"stage==a4_uptown","lock":true,"lock_text":"\"The House is not receiving, sir.\"","enemies":[{"id":"desk_weapon","x":1700,"y":264},{"id":"desk_weapon","x":1700,"y":304},["desk_brawler",1],["desk_blocker",1]]},{"id":"pp1","at":900,"requires":"act4_done","respawn":true,"enemies":[["desk_brawler",2],["desk_blocker",1]]}],"events":[{"id":"a4_model","at":400,"calm":true,"requires":"stage==a4_uptown & !a4_model_seen"}],"machines":[{"id":"jets","kind":"launch","rects":[[790,850,246,336],[880,940,246,336],[970,1030,246,336],[1060,1120,246,336]],"every":210,"warn":70,"active":24,"take":0.06,"sfx":"splash","wave":"p2"}]},
 "up_lobby":{"npcs":[],"waves":[{"id":"a1","manual":true,"enemies":[["desk_brawler",2],["desk_blocker",1],["desk_thrower",1]]},{"id":"hop","manual":true,"enemies":[{"id":"desk_flanker","name":"Bellhop","x":1400,"y":236,"hp_mult":0.3,"errand":{"kind":"ring","ticks":30,"spots":[[670,264]]}}]},{"id":"bell1","manual":true,"enemies":[["desk_flanker",2]]},{"id":"bell2","manual":true,"enemies":[["desk_flanker",2]]},{"id":"bell3","manual":true,"enemies":[["desk_flanker",2]]},{"id":"tuck1","manual":true,"enemies":[{"id":"desk_blocker","name":"Mr. Tuck","sprite":"tuck","weapon":"umbrella","hp_mult":2.2,"attacks":[["tuck_thrust",3],["swing_long",1]]},["desk_brawler",2]]}],"events":[{"id":"a4_cake","at":120,"requires":"stage==a4_tower & !a4_cake_done"},{"id":"a4_lobby","at":120,"requires":"stage==a4_tower & a4_cake_done & !a4_lobby_clear"}]},
 "up_lift":{"npcs":[{"id":"walter","x":290,"y":238,"mode":"idle","hide_if":"quest:harold3=done"}],"waves":[{"id":"f4","manual":true,"enemies":[{"id":"desk_brawler","x":870,"y":222},{"id":"desk_brawler","x":870,"y":222}],"gap":40},{"id":"f8","manual":true,"enemies":[{"id":"desk_flanker","x":870,"y":222},{"id":"desk_flanker","x":870,"y":222},{"id":"desk_brawler","x":870,"y":222}],"gap":40},{"id":"f12","manual":true,"enemies":[{"id":"desk_blocker","x":870,"y":222},{"id":"desk_thrower","x":870,"y":222},{"id":"desk_brawler","x":870,"y":222}],"gap":40},{"id":"f20","manual":true,"enemies":[{"id":"desk_weapon","x":870,"y":222},{"id":"desk_weapon","x":870,"y":222},{"id":"desk_flanker","x":870,"y":222}],"gap":40},{"id":"f27","manual":true,"enemies":[{"id":"desk_thrower","x":870,"y":222},{"id":"desk_blocker","x":870,"y":222},{"id":"desk_thrower","x":870,"y":222}],"gap":40}],"events":[{"id":"a4_lift","at":0,"requires":"stage==a4_tower & !a4_lift_done"},{"id":"a4_lift_down","at":0,"requires":"stage==a4_tell & !a4_told"}]},
 "up_archive":{"npcs":[],"waves":[{"id":"paper1","manual":true,"enemies":[{"id":"desk_brawler","x":330,"y":250,"errand":{"kind":"shred","ticks":90,"spots":[[944,246],[976,246]],"box":"henderson"}},{"id":"desk_brawler","x":330,"y":322,"errand":{"kind":"shred","ticks":90,"spots":[[944,246],[976,246]],"box":"odette"}},{"id":"desk_blocker","x":700,"y":270},{"id":"desk_blocker","x":860,"y":300}]},{"id":"paper2","manual":true,"enemies":[{"id":"desk_brawler","x":430,"y":322,"errand":{"kind":"shred","ticks":90,"spots":[[944,246],[976,246]],"box":"strand"}},{"id":"desk_flanker","x":430,"y":250,"errand":{"kind":"shred","ticks":90,"spots":[[944,246],[976,246]],"box":"benny"}}]},{"id":"paper3","manual":true,"enemies":[{"id":"desk_brawler","x":530,"y":250,"errand":{"kind":"shred","ticks":90,"spots":[[944,246],[976,246]],"box":"spoon"}},{"id":"desk_flanker","x":530,"y":322,"errand":{"kind":"shred","ticks":90,"spots":[[944,246],[976,246]],"box":"precinct"}}]}],"boss":{"id":"quill","at":560,"requires":"stage==a4_tower & a4_paper_done","bosses":["quill"],"intro":"quill_intro","music":"boss","x":760},"events":[{"id":"a4_paper","at":170,"requires":"stage==a4_tower & !a4_paper_done"},{"id":"a4_missing","at":0,"requires":"boss_quill & !a4_line_dead"}]},
 "up_crown":{"npcs":[],"waves":[],"events":[{"id":"a4_crown","at":200,"requires":"stage==a4_tower & !a4_crown_seen"}]},
 "int_kitchen":{"npcs":[{"id":"mags","x":400,"y":246,"mode":"behind_counter","shop":"staff"}],"waves":[],"events":[{"id":"a4_phone","at":500,"requires":"stage==a4_tell"}]}
}}
```

## 6. The bosses

**Rules for all three.** Plain fighting beats each of them; the new mechanic is the faster, funnier way. No prompt needs more than the stick and one button, and never GUARD together with the stick. Warnings differ in shape as well as colour. Autosave before each. Every boss stands at the `x` of its row. The numbers live in `tuning.json` (block at the end of 6.3), what a strong save changes in 5.3.

### 6.1 Birdie Strand (`birdie`, `bw_carousel`): throw and catch

*Who.* 59, built like a wardrobe, striped top, silver bun, medal belt. She has kept the pier since '79. *Arena* x 40-1080. Nico comes from the east; she waits at x 470. Tess stands at the ride lever, x 760, with her bat; nobody attacks her.

*Intro.* Birdie: "Nine years of men with clipboards. Have you got a clipboard, son?" Nico: "...It's for deliveries." Birdie: "CATCH!"

|State|Enters|What happens|Leaves|
|-|-|-|-|
|`stalk`|start, and after every other state|walks at 70 u/s; `e_heavy_punch` (weight 3, under 45 u), `otto_slam` as a clap that sends a ground wave (2, JUMP), `e_grab` as a hug (1)|toss timer|
|`toss`|every 420 ticks above half health|see below|barrel gone|
|`sit`|Nico's third return|she sits on the floor holding her foot, 150 ticks, free hits|time|
|`music`|first time at 50%|90 ticks, nobody can be hit: "Somebody start the music!" The ride turns, `a4_carousel` is set, the organ plays `boardwalk` with its holes. Nico: "It's broken." Tess: "No. It's ours."|time|
|`pair`|every 330 ticks below half|two barrels, two lanes, Tess calls them|both gone|
|`ours`|after every second `pair`|one full wind-up, one ring|hit or miss|
|`down`|0 health|defeat scene|-|

**`toss`, step by step**
1. A cousin rolls her a barrel. She lifts it and shouts "CATCH!" (`birdie_toss`, held on its last wind-up frame until the warning is over). A gold strip 28 u deep marks the lane Nico stands in. It does not follow him. Warning 70 ticks, Relaxed 90.
2. The barrel flies down the strip at 150 u/s, 18 u above the boards.
3. Three answers. Walk out of the strip (23 ticks). JUMP it (about 25 ticks of room, unsure). Or hold GUARD anywhere in the strip: he turns, catches it and sends it back. No skill needed; ordinary bottles still need Quick Hands.
4. She catches it and returns it 15% faster. A number hangs in the air: 1, 2, 3.
5. His third return is one too many. It lands on her foot: 14% of her health, then `sit`.
6. A missed barrel is a knockdown and 9% of his health.

**`pair`.** The lane through Tess is pink with stripes: "MINE!" The lane through Nico is solid blue: "YOURS!" In his the rules are the same. If he stands in hers she floors him, 6%: "MINE, Vale. It's a short word."

**`ours`.** "OURS!" Tess runs to Nico, and a gold ring (radius 26) opens on the ground between them, never more than 90 u from him. A second circle closes on it in 90 ticks, Relaxed 120. Stand in it and press PUNCH as they meet (window 22 ticks, Relaxed 30): home run, 8%, stunned for 150 ticks. If he misses, Tess hits it alone, 4%, and the big gold bubble OURS! pops up all the same: "...Mostly mine." Birdie cannot drop below 10% before it has been called once (`min_hp`), so everybody knows the word when the act needs it again.

*Tuning.* 1040 health, 75 to 110 s. New Game+: pairs from the start. *Defeat* (`birdie_defeat`): she laughs on the floor. "Nobody's sent one back since '61!" She takes the belt off the wall for him (gear `medal_belt`), and there is the photograph, and from a hook beside it a rose satin jacket for Tess. *Saved:* `boss_birdie`, stage. *Retry:* from the start, `a4_carousel` cleared.

### 6.2 Everett Quill, with Harrow and Stone (`quill`, `up_archive`): protected by others, the room as a weapon

*Who.* The small silver-haired lawyer from Rosie's funeral: navy three-piece, red tie, cane. Harrow and Stone are one large bottle-green sheet used twice. *Arena* x 120-1080. He waits at x 760 facing Nico, they stand at 720 and 800.

*The twins in data.* They are not bosses. The script spawns both as `desk_heavy` with `"sprite":"twins"`, their names, `"hp_mult":0.9` (299 health) and `"queue":false`. `min_hp` 1 keeps them from dying: at 1 health they go into an `out` state and lie there until an envelope or the end. The moment Quill falls the script swaps them for two NPCs, so the usual clean-up after a boss finds nobody to knock down.

*Intro.* Quill: "Mr. Vale. My condolences." Nico: "Nobody's died." Quill: "I like to be early." Nico, to the twins: "Which of you is which?" Stone: "That's privileged." If `fell_paid`: "Six hundred dollars. I keep receipts."

|State|Enters|What happens|
|-|-|-|
|`talk`|default|keeps 120 u away and backs off while lecturing; `quill_cane` under 46 u, `quill_papers` at 120-300 u: three sheets, 22 u apart, 90 u/s; stand between them or JUMP|
|`objection`|a hit would land on Quill, and a twin is up and within 70 u|the twin steps in and takes half of it: "OBJECTION!" Then he cannot do it again for 90 ticks|
|`filed`|a rolling shelf touches a twin|only his arm sticks out, waving, for 480 ticks. A filed twin cannot object|
|`retainer`|a twin is knocked out and envelopes are left|Quill walks to him with a white envelope and bends down for 90 ticks. Hit Quill and it bursts: $25, he staggers 60 ticks, the twin stays down. If not, the twin gets up at half health|
|`down`|Quill at 0|the twins put their jackets back on: "We bill by the hour."|

**Shelves.** The three cranks the Paper Trail has shown, x 300, 560, 820, each inside a ring. ACTION at one, or any heavy blow on it: rattle 36 ticks, then a shelf rolls 150 u in 70 ticks (820 rolls west, the others east). It is a moving picture with a 40 u danger strip, not a wall. Twins are filed, Quill staggers 60 ticks and drops his papers, Nico is pushed out with 6%. Each crank rests 300 ticks.

**How it reads.** Floor rings say "stand here, press ACTION"; the word OBJECTION! says why a hit did not count; the envelope is the only white thing in the room.

*Tuning.* Quill 420, twins 299 each, 100 to 140 s, three envelopes (strong saves and New Game+ four). It can be won without touching a crank. At half health, once: "I shall be billing you for this." *Saved:* `boss_quill`, key `pier_licence`. *Retry:* all three back, all envelopes back.

### 6.3 Georgina Crane, in a crane (`georgina`, `bw_wheel`): phases by place, holding out until dawn

*Who.* Cream coat, white hair, a gold horse brooch. Nobody ever hits her. The boss is the ball: a normal Boss, sprite `ball`, that can be hit only while it is stuck.

*Where she is.* Always in the picture. Her salvage barge slides along behind the rail: a black hull, CRANE & DAUGHTER in faded letters, an arm that leans over the deck and leaves the picture at the top, and a lit glass cab, 90 u wide, y 125 to 200, with the cream coat inside. The cab keeps 150 to 250 u from Nico, on the side the ball comes from; behind the bandstand and the wheel it shows through posts and spokes. Four pictures: pulls the lever, leans out to shout, looks at the lamps, hand on the brooch. Her lines are bubbles from the cab.

*Intro* (4 boxes): "Thirty-nine men on the payroll and not one works past midnight. My father taught me this machine when I was nine." Nico: "It's a nice machine." Georgina: "It is a *very* nice machine."

|Phase, arena|Loop|Player's answer|Ends|
|-|-|-|-|
|1 `drop`, x 40-1000|a ring (36 x 15) follows Nico for 54 ticks, turns red with a rising chain sound and stands still for 54 (Relaxed 72); the ball lands (14%, knockdown), sticks in the planks for 192 ticks (Relaxed 270), lifts in 60|keep walking, step off when it turns red, then hit the ball|half its health, or 75 s|
|2 `sweep`, x 480-1440|a red strip marks Nico's lane for 70 ticks, chains rattle, the ball crosses at knee height at 420 u/s (10%), once each way, then jams in the rail for 180 ticks (Relaxed 250)|JUMP, or leave the lane. `w1`, Tuck and her last three men, stand in a queue in that same lane|the other half, or 75 s|
|3 `rollcall`, x 920-1880|the ball crushes the junction box; `a4_dark`; the drop goes on in the dark and faster: 42 following, 54 red, 78 stuck, 36 lifting, so one ring every 210 ticks (Relaxed 58, 72, 110, 48: 288)|lead the ring into the dark while twelve addresses answer|twelve strings and the wheel|

- *Fair.* No ring turns red while Nico is hit or down. No man starts an attack while a ring is red. The helper counts the red part as the last part of the warning: phase 1 is `warn` 108, `lock` 54.
- *Its health.* One opening takes at most a quarter, so everybody sees two per phase. `min_hp` stops the ball at half in phase 1 and at 1 after that (phase 2 always starts at half, also when the clock ended phase 1). No damage can end the fight; only the wheel can.
- *Change of phase.* The ball swings out to sea, the next range opens, a gold arrow points east, homeward. The ranges overlap by about 500 u. The clock and the first mark of a phase start when Nico stands inside; if he stays out for 5 s, the ring comes for him there.

**Phase 2 extras.** Tuck has brought the desk bell, x 960; it works as in the Atrium. Tess is at the bandstand rail with her bat, milk bottles stand about: Double Play. At the end she puts the bat down. "I've got to go to work." She climbs the wheel. Tuck, from the floor: "I believe I shall take the evening off, sir."

**Phase 3, step by step**
1. Every lamp dies: mood `dark`, `set_darkness(0.75)` (unsure), and the stamp LIT goes grey. Georgina: "A dark pier is a closed pier. You are quite alone out there, Mr. Vale." Nico has a follow light, the crane has a searchlight, the ring glows by itself.
2. Tess, from the top of the wheel, on 1620 AM: "Kettle Street. Nobody fights alone. If you're there, plug something in." Otto's lead runs from the street to the pier (`a4_antenna`). The boss bar becomes twelve bulbs.
3. She reads Duke's list from the bottom up. Each address answers "Occupied!", its words stand beside its bulb for at least 2.4 s, and its string of lamps comes on (`a4_lamp`*n*). One answers every 360 ticks (New Game+ 480). Each opening in which Nico hits the ball brings the next one forward, but never sooner than 150 ticks after the last.
4. **A ball that lands under a lit string puts it out.** After 150 ticks the address tries again: "Occupied! AGAIN!" Only one string can be out at a time, and the row waits for it. The strings hang from x 1880 to 1120, first the ones nearest home. West of 1120 there are none: that is where to lead the ring.
5. At 4 a meatloaf in foil comes flying out of the east and stops at his feet (heals 60). At 5 `w2` comes out of the dark from the west, where the ring is a better answer than a fist. At 8 a wrench arrives the same way. How Dot and Mara throw that far is never explained.
6. At eleven strings everything stops: the ball hangs, the men stand, Georgina's hand goes to her brooch, and Nico can walk about. Tess, in six captions of 2.2 to 2.6 s, 14 s in all: "There's a man on this pier." / "I've got something to say to him and I'm not saying it to you people." / "His name is Nico Vale." / "I love him." / "That was not a coincidence." / "Now plug something in."
7. The twelfth lights the whole wheel, it starts to turn, and LIT is stamped back. A gold cross appears at x 1440. Stand on it, let the ring come, step off: the ball goes through the spokes, Eli throws the lever, and the wheel winds the crane in. After 8 s Tess calls "Stand on it!" After 25 s the crane aims there by itself.

|n|Address|Who answers|
|-|-|-|
|1|No. 8|Mr. Abel: "Occupied! I'm seventy-four. I'm always occupied!"|
|2|No. 12|the kid from the stoop: "Occupied. Whatever."|
|3|No. 16|the man with the garage: "Occupied! By a CAR! It's NEW!"|
|4|No. 37|Dot: "Occupied since 1938. Eat something, hon."|
|5|No. 22|Mrs. Alvarez: "I live on Brickrow! I am VISITING! Occupied!" (bark)|
|6|No. 39|Suds & Duds: "Occupied! Rinse cycle!"|
|7|No. 26|Duke: "Occupied. I broke this window. I'm IN this window."|
|8|No. 43|Mara: "Occupied. I brought tools. Heads up."|
|9|No. 31|Jett: "Occupied. My grandma says hi. By phone. She's not leaving her house either."|
|10|No. 33|Mrs. Henderson: "They burned one house on us. This one's occupied."|
|11|No. 35|Eli's mother: "Occupied! Eli, stand up straight!"|
|12|No. 41|Pip, minding Rosie's: "Occupied! By ME!"|

*Tuning.* 3 to 4 minutes in all. Only Nico's own health can lose it. *Saved:* nothing until the crane is down; the autosave is from before the fight. *Retry:* `a4_ball_p2` and `a4_ball_p3` start it again in the phase reached, at x 960 or x 1400, through the event `a4_crane_again` (an event starts at once; the boss trigger would wait for x 560). A retry in phase 3 keeps the lamps already lit. Choosing the hub instead clears both flags, `a4_dark` and all twelve lamps, and the fight begins at x 560 again.

```json
{"bosses":{
 "birdie":{"name":"Birdie Strand","title":"Strongest Woman on the Coast, 1951 to 1969","sprite":"birdie","hp":1040,"def":12,"power":2.05,"speed":70,"xp":800,"cash":120,"tier":7,"script":"birdie","height":52,"band":true},
 "quill":{"name":"Everett Quill","title":"Attorney for the House","sprite":"quill","hp":420,"def":13,"power":2.1,"speed":84,"xp":900,"cash":0,"tier":7,"script":"quill","band":true},
 "georgina":{"name":"Georgina Crane","title":"Owner, Greyline","sprite":"ball","hp":720,"def":14,"power":2.3,"speed":0,"xp":1200,"cash":0,"tier":7,"script":"crane","height":40}
},
"attacks.enemy":{
 "birdie_toss":{"anim":"throw","startup":30,"active":2,"recovery":40,"power":0,"projectile":true,"telegraph":true,"sfx":"throw"},
 "quill_cane":{"anim":"swing","startup":14,"active":4,"recovery":22,"power":9,"x":[4,46],"z":[12,44],"depth":9,"hitstun":24,"kb":110,"sfx":"weapon_hit_blunt","telegraph":true,"hitstop":4},
 "quill_papers":{"anim":"throw","startup":26,"active":2,"recovery":30,"power":6,"projectile":true,"telegraph":true,"sfx":"throw"},
 "tuck_thrust":{"anim":"swing","startup":18,"active":5,"recovery":26,"power":11,"x":[6,62],"z":[12,46],"depth":9,"hitstun":28,"kb":190,"launch":120,"knockdown":true,"sfx":"weapon_hit_blunt","telegraph":true,"hitstop":5}
},
"tuning.act4":{
 "relaxed_timer":1.35,
 "band":{"level":[18,23],"tokens":[0,1,1],"boss_hp":[1.0,1.2,1.45],"warn":[1.0,1.0,0.8],"tier":[0,0,1],"react":[0,5,5],"guard":[0,0.15,0.15]},
 "birdie":{"warn":70,"lane":14,"speed":150,"gain":1.15,"take":0.09,"third":0.14,"sit":150,"every":[420,330],"pair_at":[0.5,0.75,0.75],"mine":0.06,"ours_window":[22,30],"ours":0.08,"ours_stun":150,"ours_every":2,"ours_reach":90,"ours_close":[90,120],"ours_alone":0.04,"hold":0.1},
 "quill":{"object_r":70,"object_cd":90,"rattle":36,"roll":70,"filed":480,"crank_cd":300,"envelopes":[3,4,4],"window":90,"revive":0.5,"cash":25},
 "crane":{"half":0.5,"cap":0.25,"phase_max":75,"rx":36,"ry":15,"follow":[54,74],"lock":[54,72],"lock_min":48,"drop":0.14,"stuck":[192,270],"lift":60,"p3":{"follow":[42,58],"lock":[54,72],"stuck":[78,110],"lift":[36,48]},"sweep_warn":70,"sweep_speed":420,"sweep":0.1,"jam":[180,250],"address":360,"address_min":150,"again":150,"call":8,"alone":25,"dark":0.75,"band2":{"follow":38,"lock":48}},
 "tuck":{"supper_at":0.5,"supper_ticks":390,"heal_him":0.14,"heal_you":0.25,"napkin":90},
 "bell":{"snap":150,"cooldown":720,"radius":320,"max_calls":3},
 "lift":{"step_out":40,"button":30,"gap":240,"ride_back":300},
 "run":{"fast":45,"slow":120},
 "ng":{"birdie_pair_at":1.0,"quill_envelopes":4,"stuck":144,"address":480},
 "queue_gap":26,
 "queue_topple":34,
 "queue_power":12,
 "queue_heads":[1,2,2],
 "poke_every":150,
 "poke_tell":18,
 "poke_power":6,
 "announce":26,
 "bow":20,
 "play_lead":70,
 "play_lane":14,
 "play_flight":1.6,
 "play_power":1.5,
 "lights":{"switch":120,"tess_after":10,"hold_after":60},
 "paper":{"gap":240,"cash":20},
 "stroll":45,
 "golf":{"every":150,"warn":70,"speed":260,"take":0.07}
}}
```

## 7. The love story

### 7.1 The arc

His flaw: he decides alone, and tells her late. Hers: she can only say things on the air, and then calls them a coincidence. At the end he runs to tell her, and she says three words without a microphone.

**What Tess wants is reach.** Her station gets as far as the bottom of the hill. Uptown has never heard her once, and neither has anybody with a boat. An antenna on the wheel, ninety feet up, reaches both. "They can lose a file. They can't lose a broadcast." She climbs up there herself, opens the pier gate, jams Greyline's switchboard, throws the breakers he leaves, calls the lanes, reads the roll call and faces Georgina. She is never taken.

**When she is beside him.** `act4.gd` puts her there on every room load, so a closed browser never loses her: as a fighting ally in `a4_pier` from `a4_late_seen` to `boss_birdie`, on the Midway in `a4_fair`, and in `a4_sunrise` until the third phase of the crane; as a companion who does not fight and waits at doors in `a4_date` from `a4_arch_done`; on his arm while `a4_evening`. Uptown she is a voice only.

**Clothes.** Only she changes: `tess_fair` is the rose satin jacket her mother wore in the band. Birdie kept it on a hook for nineteen years and hands it over in `birdie_defeat`; under the arch she wears it: "It's Mom's. It still smells like the pier." He: "This IS the clean one." Denim again from four in the morning on.

### 7.2 Our song

**"Walk Me West"**, a waltz, words and music by W. Moss: from 1959 the last dance of every night on Lamplight Pier, sung by Rosie Navarro, nineteen when she began. In 1969 Walter Moss took a job playing the piano in Greyline's lift and did not come back, and the pier dropped it.

> Walk me west, where the street runs out,
> Where the lamps lean down to the sea.
> If you're early, don't hang about.
> If you're late, walk west to me.

- *The melody* is the game's title theme in 3/4, known since the title screen. A lead instrument plays the voice; the words appear as captions.
- *What Tess knows:* it is her mother's voice, on a record with the label torn off. Rosie always said "a choir". Tess was four when the pier last played it, so she knows neither the title nor the place. The scratch always skips the same word, *west*. For nine years Nico has thought it is about a man called Wes.
- *Why Rosie lied:* she sang it for ten years, the man who wrote it stopped coming, and she said "choir" so that nobody would ask her to sing it again. He is not Tess's father, and Birdie says so.
- *Who learns what:* evening 1, Birdie knows the tune; the title is on the organ's lid, rusted shut: "Give me two days and some oil." Evening 2, Nico hears Walter play it and tells Tess the same night. Evening 3, Birdie keeps her promise, and Tess puts the name and the lift together herself. After the act they fetch him together (`harold3`).
- *Why it is theirs:* at fourteen, the night after the pier closed, they taped the disc in Rosie's back room. She plays that tape every night at three and always fades it early. "The end's private." The end is two children who forgot to stop the machine.
- *Where it is heard:* with holes, from the organ (`boardwalk`); whole, at the fair (`fair`); with the missing word, at the dance; to its end, on the last night.

### 7.3 The beats, all on the main path

1. `a4_west`: they go through the fence together.
2. `a4_pier`: the carving, LATE. The promise: "Next time somebody offers you a deal about me, I hear it first." The ladder fight, won as a pair. MINE, YOURS, OURS. The photograph, the jacket, and a song that will have a name in two days.
3. `a4_tell`: the same bargain again, and he runs. He tells her all of it: the deal, the man in the lift, and in some saves Fell's money. The door frame: the villain wants Tess's house because it is hers.
4. `a4_date`: the booth, the walrus, the dance, the name, the hand, the kiss.
5. `a4_sunrise`: coffee at four. The Oath in the dark, and his name on the air. The walk west, the end of the tape, OURS.

**The coincidence** has to be planted here, because the shipped line ("If I say your name on the air, it's a total coincidence.") sits in a chat most players never heard. It is said in `a4_ladder_after` and in `a4_jam`, and paid back at eleven strings and in the last scene.

### 7.4 The date, played

Seven to ten minutes. The booth, the bottles, the dance and the wheel are the main path; the rest is optional and open every night afterwards. Everything runs in the live room, because touch buttons are dead in cutscene mode. Stalls share one helper: a two-option question whose first option goes on, a clock that ends, a result either way; walking 200 u away ends them too. The crowd uses eight sheets at most. Music `fair`.

**0. The arch** (`a4_arch`, `bw_steps` x 900). Nico has walked the whole lit fair to get there, 25 s, every stall answering "Not without her." Over the loudspeakers runs a tape Tess made that afternoon, the start of tonight's show with its one caller (`a4_rook_call`, captions): she is not going to be late for her own date. Under the arch she stands at x 960 in the rose jacket, looking the other way, up Kettle Street.

**1. The walk through the fair** (`bw_midway`, x 1900 to 95). She walks beside him. Six short exchanges in bubbles, none stops play:
- gate, 1820: Tess "Stay close. If I lose you I'm not putting out an announcement."
- dodgems, 1660: Tess "You drive like you deliver." "On time?" "Into things."
- ducks, 1235: Tess "Nine years in the dark and they still come round again." "Stubborn." "I like them."
- Harold, 930: Tess "Don't ask Harold about us." "What did he say?" "He said ASK AGAIN."
- taffy, 760: Nico "We owe her for eleven rides." "Twelve, after tonight."
- waffles, 95, with the walrus: Tess "You're carrying it like a parcel." "It is a parcel." "It's a WALRUS."

**2. The photo booth** (`a4_booth`, x 1390, on the way). She pulls him in by the sleeve. Curtain, two pairs of shoes. Four flashes, 90 ticks apart; each prints what Nico is doing: PUNCH a flex, KICK a boot, JUMP only his shoes. Pressing nothing prints him looking at her. "You're not looking at the camera in this one." Keepsake `photo_strip`; the poses return on Pepper's wall. *Skip:* four times looking at her.

**3. Three Strikes** (`a4_strikes`, x 480)
1. "Step right up."; "You throw, I'll watch."
2. Nico is set at (400, 285), Tess at (330, 285) with a bat, three racks of eight plates at x 215 in lanes y 250, 285 and 320. 35 s, Relaxed 45.
3. A baseball is always in his hand; a new one comes 21 ticks after a throw. PUNCH throws along his lane, up and down picks the lane.
4. Tess changes lane every 130 ticks (Relaxed 180), 16 stops in all, and taps her bat when she is set. **Only a ball through her counts:** it clears three plates and is one strike. A ball past her breaks one plate and earns a remark: "That one was yours." "I was over HERE." Empty racks refill after 90 ticks.
5. HUD `STRIKES 0/10` and the clock. Ten (Relaxed seven): $10 and a siren. Fewer: "We scared them, at least."
6. Either way she wins the plush walrus and he carries it (`walrus_plush`, `a4_bottles_done`, pose `hold_prize`). "That's a seal." "It's a walrus. Tusks are extra." *Skip:* she clears the racks alone in four throws, 6 s. "Shortstop. Three years."

**Free, all night.** *High striker* (x 560): a light runs up and down the tower, 60 ticks each way. Stand on the pad and hit it while the light is in the top quarter: bell, $30 once (`a4_striker_won`), NICO on the board. A stronger move only makes that zone bigger (a finisher a third, a heavy manual move half). Three misses: Birdie taps it with one finger. "It's the lever. It's always been the lever." *Ducks* (x 1235): five throws with the bottle stall's code, $1 a duck. *Harold* (x 930), lemon ice, waffles: section 3.5.

**4. The dance** (`a4_dance`, `bw_carousel` x 640). It is 11.55, as the board on the bandstand says.
1. "May I?"; "I don't dance." (15 s instead of 40)
2. Music `walk_me_west` from its first bar. An ellipse of light, 96 x 36, waits at (560, 285) with Tess in it, her hand out. He walks in and takes it. After 8 s she fetches him: "I'll lead."
3. From then on the light carries the pair (`dance`) in a slow figure of eight over x 420-700, y 250-325, at 26 u/s. The stick does not steer; it only turns and leans them. The floor pulses on the first beat of every bar: PUNCH or KICK on it is a dip, JUMP a twirl (pair pictures `dance_dip`, `dance_twirl`), and one more row of bulbs comes on. Nothing is counted, nothing fails, doing nothing is also dancing. One line of the lyric every 10 s.
4. Bubbles, not boxes: "You're terrible at this." "I know." "Don't stop." In the last line he hears the word the scratch has always eaten and stops dead. "...West. It's *west*. I thought there was a guy."

**5. The name** (`a4_name`). Birdie has the lid off. WALK ME WEST. W. MOSS. (section 8).

**6. The wheel** (`a4_gondola`, door x 1500). Shot list:

|Shot|Picture and people|Sound|
|-|-|-|
|1, 10 s|`cabin`, both on the bench (`sit`): Nico (440, 246), Tess (500, 246), the walrus between them. The city sinks. Nobody speaks|`fair` fades with height, wind|
|2|"Which window's mine?" (section 8)|only wind|
|3|live pose mode, one icon: hold GUARD for 20 ticks and he takes her hand. After 6 s without it she takes his: "You can breathe, you know."|wind|
|4|The delivery. She laughs, then stops laughing|-|
|5|"Can I kiss you?" "You're ASKING?" "I'm trying it out."|-|
|6, 11 s|cut to `wide` (`a4_wide`). One gondola at the top, two silhouettes, then one. The bulbs run once around the rim and the wheel stops|`walk_me_west`, from the third line|
|7|still `wide`, voices from below. Eli: "I've never operated anything correctly in my life. You're welcome."|crowd|
|8|back in `cabin`, her head on his shoulder (pair picture `shoulder`). Far out, the barge switches on its lights|music out|

She does not say it back yet, and says so: "I'm going to need a microphone for this. Give me a night." Fade to the card "FOUR IN THE MORNING". *Skipping* sets the same flags.

## 8. The scenes

About 190 text boxes on the main path, and about as many bubbles, captions and radio lines that never stop play. **The rule:** at most ten boxes in a scene and 14 between two played beats. Two things may break it: the wheel, and the first minutes of a save that missed the roof (section 11), which has two years to catch up on. Numbers are boxes. "Hon" belongs to Dot alone.

|Scene|Who, boxes|What it does|Lines that must survive|
|-|-|-|-|
|`a4_hammer`|gloved man, Dot, Nico; 6|the order, politely|"Your building closes at sunrise on the first. Do mind the step." "I've minded that step for fifty years."|
|`a4_fence`|Dot, Tess, Price, Nico; 9|Dot goes in before anybody says the initials. Tess reads the by-law, the four stamps. Price on G.C. and on Rook, his note. The nails come out in bubbles|"I'll put a pot on, hon."; "Forty-one G.C.s. One is a racehorse." "What did the horse say?" "He wants a lawyer."; "Greyline holds the lease on Benny's. One word from Rook and the gym's a parking lot." "So he asked for a pencil."; *You keep walking east, Nico. Ask what's west.*; bubbles, Dot with the pot: "Nine years I've had that sunset second-hand." "I stopped seeing that fence." "That's what it was for."|
|`a4_view`|Tess, Nico; 5|daily life first, then the sea|with `tess_raid_done`: "You filed all of it under J." "It's jazz."; without: "You still walk like you're late." "I am late."; both: "It's smaller." "You're bigger. Don't get used to it."|
|`a4_lady`|Georgina, Nico, Tuck; 6|after `s1`: the villain, unknown, beside her own poster|"She had her own horse, you know. That girl." "You knew her?" "Slightly."; "Mind the tide, young man. It doesn't stop for people."|
|`a4_late`|Tess, Nico; 8|carving, tape, promise|"You were. Forty minutes." "I was fourteen." "You were consistent."; "Next time somebody offers you a deal about me, I hear it first."|
|`a4_ladder`, `_after`|barker, bubbles; Tess, Nico 6|the family; the gate; the coincidence|"You owe us for eleven rides!"; "I had them." "There were five." "I had two of them. You're improving."; "You said my name on the air last week." "I say lots of names." "Twice." "Total coincidence."|
|`birdie_intro`, `_defeat`|Birdie, Tess, Nico; 3, 10|peace; the Cranes, a dead end; the photograph, the jacket, the waltz; there was a licence and Greyline borrowed the file in '79|"I've been opening tomorrow for nine years. Nobody ever came to say which tomorrow."; "The Cranes? Old man died broke in '40. There was a girl. Nobody ever heard."; "That's my mother. She told me she sang in a choir." "Not in that jacket. She left it on a hook in '69. I kept the moths off."; "We stopped playing it when the man who wrote it stopped coming." "What's it called?" "It's on the lid. Lid's rusted shut. Give me two days and some oil."|
|`a4_nana`|Odette, Nico; 7|Jett's grandmother; what empty means|"They offered me a view. I said I've got a view. I look at them."; "There's a Vance sells hamburgers. No relation. We had it checked."|
|`a4_model`|Mara, Nico; 6|what Greyline builds, and the wrong answer|"G.C. Grand Crescent. It's not a person. It's a building."|
|`a4_cake`, `a4_jam`, `a4_tuck`|porter, bubbles; Tess, captions over the fight; Tuck 3|the lobby|"The thirty-first floor ordered a *lemon* cake."; "Good evening, Greyline. I have two hundred listeners on hold for your complaints line. And if a delivery boy down there hears his name tonight, that is a total coincidence." "She didn't say my name."|
|`a4_lift`|Walter; 3|plants the composer: he plays their song|"I know that one." "No, sir. Nobody does."|
|`quill_intro`|Quill, Nico; 4, +1 with `fell_paid`|section 6.2|"I like to be early."|
|`quill_defeat`|Quill, Nico; Tess rings in on Quill's telephone; 9|the licence is not under L. It is under C: A. CRANE & DAUGHTER, 1928, *and whoever keeps the lamps after them*. Stamp one|"You shook my hand at my mother's funeral." "I shake everyone's hand. It's billable."; "The deed you gave me says December. The one in your tunnel says February. She'd been dead three weeks." "We like to have a spare."|
|`a4_missing`|Price, on the same telephone; bubbles|her station, and the end of the telephone (below)|"There's a shelf up there marked MISSING. What's the handwriting like?" "Angry." "That's my handwriting. That's my whole year."; "Vale, whatever you do, don't go up tho-"|
|`a4_crown`|Georgina, Nico; 6 at the sofa, then he walks along the glass, 8 at the horse (x 640)|who she is, what she wants, the bargain, no choice box|"People say you can't go home again. Of course you can. You make an offer."; "You've kept one secret for her own good. You're good at it." "That was Rook." "Victor carried it. The wording was mine."; "I left on that bus too, lady. I came back. You know what it cost me? Bus fare."; one line for Fell: arrested "Ambrose did the flowers. He's away.", exposed "...until your girl read him out on the radio.", paid "He says you can be reasoned with.", no case "Ambrose does the flowers."|
|`a4_phone`|Tess, Nico; 8, three variants, +3 with `fell_paid`|he tells her everything, using the real time `{told}`|"How long have you known?" "{told}. I ran." "...Personal best." (slow: "That's not two years." "No."); "And there's a man in the elevator who plays our song." "...Say that one again."; `fell_paid`: "One more. I took six hundred dollars from Fell. Before the fence." "...That one's late." "Give it to Ray's wife."|
|`a4_frame`|Tess, Dot, Nico; 8|G. 1933-39 under T. 1969-79. Dot hears the initials for the first time|"I thought it was a boy called Gee. I was jealous of him." "That's Georgie Crane. She had pancakes the morning she left." "You KNEW?" "Nobody asked me, hon. You asked a policewoman."; "...She wants my house because it's hers."; "We've got till sunrise on the first. If you've got errands, run them. Then come and open a fair."|
|`a4_otto`|Otto, Nico; 3, the rest in the fight (5.2, no. 13)|the crew is hired. Stamp two|"I'd have paid thirteen."|
|`a4_antenna`|Tess, Nico; 7|reach, and why there will be a roll call. Stamp three|"That's ninety feet." "That's why it's called an antenna. On the floor it's a stick."; "Half the windows on Duke's list are empty now. So I've filled them. Otto ran one lead from the street to the pier. Just in case."; "Ten o'clock. Under the arch. I'll be the one who's early."|
|`a4_rook_call`|Rook, Tess; captions|his one call|"I'd like to dedicate one." "Name?" "No." "...They only give you one phone call in there." "Yes."; "It's for the kid in the corner. Chin down." "...Hands up." "And?" "He knows the rest."|
|`a4_arch`|Tess, Nico; 7|the date begins. Stamp four|"You're early." "Forty minutes."; "The law says 'patrons'. Plural. You're one, I'm one. Legally, that's a date."|
|`a4_name`|Birdie, Tess, Nico; 10|the title, the lie, her mother|"It has a name." "...I went east." "You went *east*. You're going to be unbearable about it."; Birdie "She sang it for ten years. Then he got in an elevator and didn't get out. She told people it was a choir so nobody would ask her to sing it."; "Is he my-" "No. Your father was a drummer. He was worse."; "She never told me she was good."; "W. Moss. Nico. The ELEVATOR." "After sunrise." "Both of us."|
|`a4_gondola`|Tess, Nico; 16|the hand, the words, the kiss|"Which window's mine?" "The one that's on." "I used to look for it from the city." "You can't see it from the city." "No. I checked."; "I've got one more delivery. It's two years late." "Is it a radio tube?" (without `tess_roof_done`: "Is it a postcard?") "No." "A money order?" "I love you. That's the whole package."|
|`a4_four`|Dot, Tess, Nico; 5|the long night: `bw_midway`, spawn `x:1240` beside Dot's urn, denim, coffee, a full heal, an autosave|"It's four in the morning and nobody's gone home, hon."; "Eli says they count if they're asleep." "Do they?" "They're very committed patrons."; "Two hours. Then we're a street."; west of x 420 a horn, far out: "That's not a gull."|
|`georgina_*`|intro 4, the rest bubbles and captions|section 6.3|the six captions at eleven strings|
|`a4_dawn`, `a4_shadows`|10; 6 and the tape|section 9|all of them|

**What starts a scene.** Its own event in the room data, or the thing that ends before it: `a4_fence` (or `a4_fence_nomet`) after wave `a4_k2`, `a4_ladder_after` after `m1`, `a4_nana` after `v2`, `a4_otto` during `st1`, `a4_jam` and `a4_tuck` inside `a4_lobby`, `a4_missing` after `quill_defeat`, `a4_rook_call` with the first steps of `a4_date`, `a4_name` after `a4_dance`.

**The telephone on Floor 31.** Tess has every line into the building, so she can ring in and nobody can ring out. When Quill is down his own telephone rings: Tess, then Price, who is standing beside her. While Price talks, Nico has control again and the cord, caught in the shredder, pulls the telephone along the floor from x 880, slowly, for 12 s. The last word goes in with it. A dead receiver hangs out of the shredder for the rest of the act, and he runs past it on the way back. `a4_line_dead` is set at the first bubble; walking up to the private stairs ends the call at once.

**The run, `a4_tell`.** Nico gets control and a clock counts **up** where the objective stands: YOU HAVEN'T TOLD HER 0:07, and under it, small, the way: *Kitchen phone: DELIVERIES, on the plaza.* 4,300 u, about 30 s at a run: stairs, archive with the dead receiver, lift (`a4_lift_down`, 5 s of lift music), Atrium, plaza, DELIVERIES. Nobody fights him; the staff hold doors and point: "Kitchen, sir. Across the plaza." On the dark plaza that door is the only light, and a telephone rings behind it. The incline is shut for as long as it lasts ("The car is full of cake, sir."). The clock counts play only: it stands still in menus, scenes and while a room loads. Variants: under 45 s, under 120 s, slower. At x 500 in the kitchen the call starts by itself. Then the screen fades and `int_records` loads; Nico has control and walks to the door frame, where Tess stands (`a4_frame`). Should a save ever put him in front of her with the truth still untold, `a4_tell_here` plays the same call face to face: "You ran. Past a perfectly good phone."

### 8.1 What people say in between

The shipped talk rows change at `boss_rook`, so without new ones the old cast talks for a whole act as if everything were over. These rows go above them, for `act3_done & !act4_done`.

|Who|Evening 1|Evening 2|Evening 3|
|-|-|-|-|
|`dot`|"I've got a pie in the oven and an order on the door, hon. The pie's first."|"Greyline's been on hold with that girl since six, hon. I sent her a sandwich."|"Kitchen's closing early, hon. First time since '38. I'm told there's a fair."|
|`tess`|not in the shop|"Go on up. I'll be on the phone to them. All of them."|not in the shop; her first words on the Midway, a bark in `a4_lights`: "Lights first. Compliments later."|
|`mara`|"Nine years I've been parking against that fence."|"I saw their model. There's a tiny ramp where Dot is."|"I wired the wheel. If it hums, don't lean on it."|
|`eli`|"I looked up By-law Nine. It's real. I hate it."|"I kept their books. They file everything. That's how you get them."|at the wheel: "They gave me a lever. Nobody should give me a lever."|
|`jett`|"Nana says they send her flowers. She sends them back. With notes."|"You met Nana? Did she feed you? No? She's deciding."|"I'm sitting in somebody's window tonight. Tess said bring a lamp. Don't ask me."|
|`benny`|"Victor's keeping his mouth shut for this roof. First time he ever did."|"Read that note again, kid. He was always better with a pencil."|"Twenty kids, one fair, no ring. I'm bringing ice."|
|`price`|"Forty-one G.C.s, kid. I'm on twenty-six."|"If you get upstairs, look for a shelf with my files on it."|"I'm off duty till sunrise. Then I'm really not."|
|`alvarez`|"Biscuit bit a man in gloves. The man apologized to Biscuit."|"Biscuit won't walk past that gate. He sits down and looks at the sea."|"I'm taking my knitting to Kettle Street tonight. I'm not allowed to say why."|
|`gus`|"They said Greyline was finished. Finished what?"|"Low water at ten. That pier's got legs like a heron."|"I'm bringing the boat around. Fish don't sleep either."|

After the ending: Tess "I play it at three. All of it."; Benny and Price keep their shipped rows, Price's booth line now on `act3_done | game_complete`.

## 9. The ending

Everything here happens in `_act4_ending`, in one line of time: dawn, the evening of the same day, the closing image, and only then the cards. The moment the crane is down the game sets `boss_georgina` and autosaves in `bw_wheel` at `x:1300`; the room reloads through one second of white with the sunrise picture, and `a4_dawn` runs. If the browser closes here, loading returns to this scene, not to the fight.

### 9.1 Dawn (`a4_dawn`, `bw_wheel`)

|Shot|People and camera|Scenery and sound|
|-|-|-|
|1, 8 s|Nico (1300, 285). Tess comes down the wheel stairs, 1480 to 1322, and walks straight into him: pair picture `hug`, 3 s, no words. Then she stands at 1322, he holds her hand|sun from the east for the first time; surf, gulls, no music|
|2|the clerk (1420, 262) with a stamp, Eli beside him with a ledger. Bubbles, Eli: "Two hundred and twelve patrons. I counted twice." Clerk: "Sunrise. Licensed, open, lit, with patrons. Kettle Street leads... to the sea. Noted."|the fifth stamp, over the four red ones|
|3|Georgina steps from the arm to the planks (1200, 262)|the horse brooch catches the sun|
|4|Price (1390, 300) and two officers. Bubble: "Somebody signed for every file on that shelf. I brought the two who didn't." With `fell_paid`, to Nico: "An envelope came for Ray Dukes's wife. For once it was the right kind."|-|
|5|Dot walks in from the east in slippers, plate in one hand, old ticket in the other, to (1240, 268)|her steps are the only sound|
|6|Nico gives Georgina fifteen cents; she puts them on Dot's plate. Bubbles, Price: "You have the right to remain silent." Georgina: "I never have."|two coins|
|7|the scene clears `a4_lamp1` to `a4_lamp12`, 0.4 s apart: the strings go out, east to west. Nico tenses. Tess takes his sleeve: "Nobody's leaving. They're just going to bed."|twelve soft clicks; `walk_me_west`, first line only|

The ten boxes, between shots 4 and 6: Tess "You signed my mother's name."; Georgina "I sign a great many names."; Tess "She was three weeks dead."; Price "The Hendersons. Gus Pereira. Rosalind Navarro."; Georgina "...Which of them were mine?"; Price "All of them. That's what a signature is."; Dot "Table three. One short stack, fifteen cents. Forty-nine years on the spike, Georgie."; Georgina "I looked back. Nobody waved."; Dot "I had four plates on my arm. I couldn't wave."; Georgina "...I don't carry change."

Price's list grows with the save: with `quest:case2=done` it begins "Ray Dukes.", with `quest:case3=done` it goes on "Lena Ortiz." A player who has never heard those names does not hear them here. The names come before the plate. That order is the point.

### 9.2 The walk west (`a4_walk`)

1. Fade to the card "THE FIRST" (once, `a4_walk_seen`). Flag `a4_evening`; load `oq_kettle` at `x:1000`; autosave; objective "Walk her west." Tess stands at Rosie's door in denim and takes his arm.
2. The sun shines straight down Kettle Street from the west (mood `evening`): long shadows, gold windows, no fence. Music `walk_me_west` from Rosie's loudspeaker.
3. They stroll, pose `stroll_hold`, 45 u/s, running switched off: 19 s, one verse. The stick only starts and stops them. One line of the lyric each at x 960, 760, 560 and 360; between them four bubbles over heads: Duke (870) "That pane's mine. I break it, I buy it. I bought it." Mara (660) "Look at him. Not one parcel." Dot (460) "Kitchen's open till the sun's done, hon." Birdie (260) "Lamps at eight! I could use a delivery boy!" Pip, Mrs. Alvarez and Biscuit wave.
4. No fight, no clock, and nothing that leads away: exits, doors and the bus stop are locked ("Later. It won't wait."), and turning back east gets "Other way."

### 9.3 The closing image (`a4_shadows`, x 130)

1. Control goes. They sit down on the stoop of No. 31, beside the open gate: Nico (102, 220), Tess (120, 220), both in `sit`, facing west into the sun. TO THE SEA hangs between them and the gate.
2. The camera jumps to Rosie's door, x 1030, where two very long shadows end. It follows them down the whole street for 9 s, past every lit window, and closes in on the pair: zoom 1.35, centre x 237. On the left gate, sun, sea and lit wheel; the rest of the picture is their shadows.
3. Six boxes and the tape. Nico "You said my name on the air."; Tess "Total coincidence."; Nico "You're not fading it." The tape runs on for the first time, in captions. A girl: "Is it still going?" A boy: "I think you have to turn it off." "I know how to turn it off." "...So why don't you?" "Shut up, Nico." Click. Tess "I love you. I wanted to say it once without a microphone."; Tess "You're in my light."; Nico "YOUR light?"
4. The big gold bubble from Birdie's fight pops up over both of them: **OURS!**
5. The last input of the act: hold GUARD, and he takes her hand (pair picture `shoulder`). After 6 s she takes his.
6. Four seconds of nothing but light. Fade.

Then, before any card: `act4_done`, `game_complete`, note `a4_ending`, stage `epilogue`, room `int_diner`, spawn `south`, full health, save.

### 9.4 The cards

Backdrop: the lit pier seen from the sea (`bw_gondola`, `wide`, without the two figures), music `ending`. Every card waits for a tap, as today. The shipped cards stay in order except as listed. After the last one: run summary, credits with the new cast, back to the diner. Once, for every save (`act4_welcomed`), Dot: "Sit down, hon. You've got nowhere to be. How's that feel?"

|Card|Text|
|-|-|
|0, changed|"Greyline's permits were revoked, and this time they stayed revoked. Everett Quill represents himself. He says the client is difficult."|
|new, after 0|"Georgina Crane told the grand jury everything. It took nine days. On Mondays Dot takes the bus. She brings a plate."|
|new, with `fell_exposed` or `fell_paid`|"She also gave them Ambrose Fell's address. He was pruning."|
|1 Rook, box BENNY|+ "The lease turned up in a box. It says BENNY on it now."|
|Tess, always shown now|"...signed by a woman three weeks dead. Kettle Street After Dark still runs midnight to three. They can hear it uptown."|
|4 Jett, box ODETTE V.|+ "So do eleven other people."|
|8 Otto, box HENDERSON|+ "The Hendersons got the first key."|
|10 Price, box PRECINCT|+ "Eleven officers returned their envelopes. The captain asked if he could keep the fruit basket."|
|new|"Lamplight Pier opens every evening except when it rains. It has not yet closed for rain." Box STRAND: + "Nobody can find what it owed."|
|new, box LUCKY SPOON only|"Dot framed one letter from Greyline. It hangs over the fryer."|
|new|"Mr. Tuck keeps the ticket house on Seagate Steps. The card in the window says BACK."|
|11 "And one evening..."|moves to the end of Act III|

**What the world keeps:** every `act4_done` state of section 3. The fair runs every night, and the wheel can be ridden again (`wheel_again`, 20 s, just the view).

## 10. Side jobs, shops, things to keep

One real chain per district (four parts, two fights, a choice) and two small jobs. None starts during `a4_tell`, `a4_date` or `a4_sunrise`. They open where the player already is and when he has time: Odette's first two on evening 2, on her own street, and the trolley once the Atrium is quiet, next door to the kitchen. On the last evening Tess says it is safe (`a4_frame`). `reward_text` follows the shipped pattern: "$60, 300 XP".

|Job|Steps and places|
|-|-|
|`harold1` Harold Knows|five cards: `bw_under` (540, 236), `bw_carousel` (980, 238), `up_velvet` (1290, 236), `up_plaza` (1350, 236), `int_kitchen` (590, 240). Bits in the quest data, like `case1`|
|`harold2` Fresh Ink|the Mail Room Manager (caddy, 1.6 times the health) with 2B 1K 1T at `up_plaza` x 1560; he drops `ink_ribbon`. The new cards come out in the same purple hand as the organ roll: Walter Moss wrote Harold's fortunes too|
|`harold3` Going Down|given by Tess after the ending, whatever became of the first two: "We're fetching a pianist." They ride the lift together; she is the ally in the fight between floors, 2B 1F 1K. Walter, nineteen years up and down: "Nobody ever asked me to get off." He moves to the organ|
|`harold4` Words and Music|choice: he plays the waltz for the street for the first time since 1969, at the organ with Nico turning the pages, or live on Tess's show (`walter_organ`, `walter_air`). "She was nineteen. She said waltzes were for old people. I wrote one so she'd be wrong."|
|`velvet1` Somebody's Home|evening 2, from `a4_nana_met`: four lamps in windows x 830, 1110, 1290, 1470; fight 2B 1F 1W at the third|
|`velvet2` Change of Address|evening 2 as well, the bus stops at her door: letters to Mr. Osei `int_canteen` (200, 296), Mrs. Lind `int_rec` (140, 300), Mr. Baptiste `int_arcade` (620, 300). Each was moved "somewhere nicer". Each packs in one line|
|`velvet3` Moving Day|from `a4_fair`: a meter fight on the mural code: van at x 1200, HUD `MOVED IN 40%`, every third man makes for the van|
|`velvet4` Round Her Stoop|choice for the brass line: sell it ($300), house numbers by Mara, or leave it for hopscotch|
|`trolley` Table for Twelve|from `a4_lobby_clear`; escort code, the soup trolley from the kitchen door across the plaza to the Atrium, x 1100|
|`tuesday` Same Time Tuesday|after the ending, repeatable; meet Tess under the arch, do any two things, one of six short bench talks|

**Keepsakes** are gear with an empty bonus, because New Game+ wipes key items and keeps gear: `walrus_plush`, `photo_strip`, `ride_token` (from Birdie, `a4_name`), `the_record` (from Tess at Rosie's, after the ending). **Gear with numbers:** `medal_belt` (boss 1), `white_gloves` (Tuck), `harold_monocle`, `nana_cardigan`.

```json
{"items":{
 "salt_taffy":{"name":"Salt Taffy","kind":"food","price":4,"heal":30,"bonus":{},"takeout":true,"icon":"salt_taffy","desc":"Heals 30. Takes four minutes to finish and says so on the bag."},
 "lemon_ice":{"name":"Lemon Ice","kind":"food","price":6,"heal":40,"bonus":{"agi":1},"icon":"lemon_ice","desc":"Heals 40, AGI +1. Sharp enough to cut a price."},
 "funnel_cake":{"name":"Funnel Cake","kind":"food","price":8,"heal":60,"bonus":{"hp":2},"takeout":true,"icon":"funnel_cake","desc":"Heals 60, HP +2. You will be wearing the sugar until Tuesday."},
 "fried_clams":{"name":"Fried Clams","kind":"food","price":12,"heal":85,"bonus":{"def":1},"icon":"fried_clams","desc":"Heals 85, DEF +1. Pepper caught them. Pepper is proud."},
 "strongwoman_stew":{"name":"Strongwoman Stew","kind":"food","price":15,"heal":110,"bonus":{"atk":1},"icon":"strongwoman_stew","desc":"Heals 110, ATK +1. Birdie's recipe. The spoon stands up by itself."},
 "staff_soup":{"name":"Staff Soup","kind":"food","price":5,"heal":45,"bonus":{},"takeout":true,"icon":"staff_soup","desc":"Heals 45. The best thing in the building. No guest has ever seen it."},
 "wedding_cake":{"name":"Yesterday's Wedding Cake","kind":"food","price":7,"heal":55,"bonus":{"hp":2},"icon":"wedding_cake","desc":"Heals 55, HP +2. They called it off. The cake is fine about it."},
 "night_coffee":{"name":"Night Coffee","kind":"food","price":4,"heal":25,"bonus":{},"takeout":true,"icon":"night_coffee","desc":"Heals 25. Has been awake since Thursday."},
 "beef_ends":{"name":"Beef Ends","kind":"food","price":12,"heal":90,"bonus":{"atk":1},"icon":"beef_ends","desc":"Heals 90, ATK +1. The good bit, which upstairs sends back."},
 "one_olive":{"name":"One Olive","kind":"food","price":40,"heal":1,"bonus":{},"icon":"one_olive","desc":"Heals 1. It is an olive. It comes with its own plate."},
 "medal_belt":{"name":"Birdie's Medal Belt","kind":"gear","icon":"medal_belt","bonus":{"atk":3,"hp":10},"desc":"ATK +3, HP +10. Nineteen medals. One is for pie."},
 "white_gloves":{"name":"White Gloves","kind":"gear","icon":"white_gloves","bonus":{"def":3,"tec":1},"desc":"DEF +3, TEC +1. Mr. Tuck's. Spotless, somehow."},
 "harold_monocle":{"name":"Harold's Monocle","kind":"gear","icon":"harold_monocle","bonus":{"tec":3,"agi":1},"desc":"TEC +3, AGI +1. The walrus sees further than you do."},
 "nana_cardigan":{"name":"Odette's Cardigan","kind":"gear","icon":"nana_cardigan","bonus":{"def":3,"hp":10},"desc":"DEF +3, HP +10. Plum wool. Knitted at people."},
 "walrus_plush":{"name":"Plush Walrus","kind":"gear","icon":"walrus_plush","bonus":{},"desc":"A keepsake. She won it. You carried it. It is a walrus. Tusks were extra."},
 "photo_strip":{"name":"Photo Strip","kind":"gear","icon":"photo_strip","bonus":{},"desc":"A keepsake. Four pictures. You're not looking at the camera in the last one."},
 "ride_token":{"name":"Brass Ride Token","kind":"gear","icon":"ride_token","bonus":{},"desc":"A keepsake. GOOD FOR ONE RIDE. It has been good for one ride since 1928."},
 "the_record":{"name":"The Record","kind":"gear","icon":"the_record","bonus":{},"desc":"A keepsake. The label is blank, except for three words in Tess's handwriting: Walk Me West."},
 "clearance_order":{"name":"Order of Clearance","kind":"key","icon":"clearance_order","desc":"Kettle Street closes at sunrise on the first. It is very good paper."},
 "rook_note":{"name":"Rook's Note","kind":"key","icon":"rook_note","desc":"In pencil: 'You keep walking east, Nico. Ask what's west.'"},
 "band_photo":{"name":"Photograph, 1959","kind":"key","icon":"band_photo","desc":"Five men in white jackets and a girl in a rose satin one. Rosie, nineteen."},
 "pier_licence":{"name":"Pier License, 1928","kind":"key","icon":"pier_licence","desc":"A. CRANE & DAUGHTER, and whoever keeps the lamps after them."},
 "organ_roll":{"name":"Organ Roll","kind":"key","icon":"organ_roll","desc":"WALK ME WEST. W. MOSS. Purple ink."},
 "georgie_ticket":{"name":"Table Three, 1939","kind":"key","icon":"georgie_ticket","desc":"One short stack, fifteen cents. Paid."},
 "fortune_card":{"name":"Fortune Cards","kind":"key","icon":"fortune_card","desc":"Harold's. One says YOU WILL FIND THIS."},
 "ink_ribbon":{"name":"Purple Ink Ribbon","kind":"key","icon":"ink_ribbon","desc":"The walrus is particular."},
 "window_lamp":{"name":"Odette's Lamps","kind":"key","icon":"window_lamp","desc":"Four lamps. No two match. That is the point."},
 "velvet_mail":{"name":"Velvet Street Mail","kind":"key","icon":"velvet_mail","desc":"Three letters Odette kept. She has only read one."}
},
"shops":{
 "taffy":{"name":"Strand's Taffy","keeper":"pepper","kind":"food","stock":["salt_taffy","lemon_ice","funnel_cake","fried_clams","strongwoman_stew"],"greet":"Mind the hooks. Mind the copper. That's four dollars."},
 "staff":{"name":"Staff Kitchen","keeper":"mags","kind":"food","stock":["staff_soup","night_coffee","wedding_cake","beef_ends","one_olive"],"greet":"Sit. Eat. If anybody asks, you're a plumber."}
},
"quests":{
 "harold1":{"name":"Harold Knows","giver":"harold","requires":"boss_birdie & !stage==a4_tell & !stage==a4_date & !stage==a4_sunrise","desc":"Five of the walrus's fortune cards blew away.","steps":["Find five cards: under the boards, at the carousel, on Velvet Street, on the plaza, in the staff kitchen.","Give the cards back to Harold."],"reward":{"cash":60,"xp":300}},
 "harold2":{"name":"Fresh Ink","giver":"harold","requires":"quest:harold1=done & !stage==a4_tell & !stage==a4_date & !stage==a4_sunrise","desc":"Harold is out of purple ink. Only Greyline's mail room still buys it.","steps":["Take the ink ribbon from the Mail Room Manager on Greyline Plaza.","Bring the ribbon to Harold."],"reward":{"cash":90,"xp":380}},
 "harold3":{"name":"Going Down","giver":"tess","requires":"act4_done","desc":"W. Moss is the pianist in Greyline's elevator. He has been going up and down for nineteen years.","steps":["Ride Greyline's elevator with Tess and fetch Walter Moss.","Bring Walter to the band organ at the carousel."],"reward":{"cash":120,"xp":600}},
 "harold4":{"name":"Words and Music","giver":"walter","requires":"quest:harold3=done","desc":"Walter wrote the waltz for Rosie Navarro when she was nineteen. Nobody has heard him play it since 1969.","steps":["Decide where Walter plays it: at the organ, or live on Tess's show."],"reward":{"cash":150,"xp":700,"gear":"harold_monocle"}},
 "velvet1":{"name":"Somebody's Home","giver":"odette","requires":"a4_nana_met & !stage==a4_tell & !stage==a4_date & !stage==a4_sunrise","desc":"Forty empty windows switch in the same second. Odette wants four to look lived in.","steps":["Put Odette's lamps in four windows on Velvet Street.","Tell Odette the lamps are lit."],"reward":{"cash":80,"xp":320}},
 "velvet2":{"name":"Change of Address","giver":"odette","requires":"quest:velvet1=done & !stage==a4_tell & !stage==a4_date & !stage==a4_sunrise","desc":"Three families were moved off Velvet Street. Odette has kept their mail.","steps":["Deliver the letters: Mr. Osei, Yard Canteen; Mrs. Lind, Benny's; Mr. Baptiste, Starlight Arcade.","Tell Odette they're coming home."],"reward":{"cash":90,"xp":380}},
 "velvet3":{"name":"Moving Day","giver":"odette","requires":"quest:velvet2=done & stage>=a4_fair & !stage==a4_date & !stage==a4_sunrise","desc":"Three families, one van, and a Front Desk that says the lift is for guests.","steps":["Keep the Front Desk off the van until everything is inside.","Have a word with Odette."],"reward":{"cash":150,"xp":600}},
 "velvet4":{"name":"Round Her Stoop","giver":"odette","requires":"quest:velvet3=done & !stage==a4_tell & !stage==a4_date & !stage==a4_sunrise","desc":"Mara has pulled up two hundred yards of brass line. Somebody has to decide what it is now.","steps":["Decide what becomes of the brass line."],"reward":{"xp":700,"gear":"nana_cardigan"}},
 "trolley":{"name":"Table for Twelve","giver":"mags","requires":"a4_lobby_clear & !stage==a4_tell & !stage==a4_date & !stage==a4_sunrise","desc":"The Atrium's night cleaners have never once been served dinner.","steps":["Walk the soup trolley from the kitchen door to the Atrium. Don't let it tip."],"reward":{"cash":80,"xp":350,"bag":{"staff_soup":2}}},
 "tuesday":{"name":"Same Time Tuesday","giver":"tess","requires":"act4_done","desc":"It isn't always Tuesday. She says that isn't the point.","steps":["Meet Tess under the arch and do two things at the fair."],"reward":{"xp":60,"bag":{"funnel_cake":1}},"reward_text":"Funnel Cake, 60 XP, and Tuesday","repeatable":true}
}}
```

## 11. Saves, New Game+, skipping

**The rule for finished saves,** in `GameState.from_dict` after the flags are read: stage `epilogue` without `act4_done` becomes `a4_west`, and `act3_done` is set. `game_complete` keeps its value, so New Game+ stays on offer. `SAVE_VERSION` stays. At the first frame of the act `a4_band1` or `a4_band2` is set from the level.

|Old save|What it gets|
|-|-|
|never met Tess|`a4_fence_nomet`, its own version of `a4_fence` and the only first meeting in this act, from both directions (`tess_reunion` gets `& !stage==a4_west`). Ten boxes; the racehorse makes room. "Nico Vale. You're two years late and you're standing on my notice." "Tess. I heard-" "Mom died. January 17th. I came home to bury her. You didn't." Sets `tess_met`|
|no `window_list` (Duke beaten before version 1.6)|Price hands it over in the same scene: "Duke gave me this. Every house on the street, in order. *Empty by the first. G.C.*" Item and note as shipped|
|met, but missed the roof|`a4_fence` with two cool lines, the first "You. The shop's open. That still doesn't mean you're invited.", the last "We're not talking. We're opening a fence."|
|missed the roof, met or not|the truth comes before any banter, in two halves. `a4_catchup`, 7 boxes at x 1180 **instead of** `a4_view`: Rosie died on January 17th; a lawyer at the funeral had a deed that says she sold in December, when she couldn't hold a pen; for two years somebody paid her bills with money orders, no name. "That was me." "That was YOU?" It ends with the view's last two lines. Then `a4_late` in its own version, 10 boxes, under the word LATE: "Rook had your mom's debts. All of them. Take you with me, or tell you why, and Rosie loses the shop by Friday." "I stood at that stop with two suitcases until 7:30." "I watched you from the back window. All the way to the bridge." Then the promise. Sets `tess_truth_told`, gives `rosie_mixtape`. The roof door opens on either flag. On the wheel she asks "Is it a postcard?", because he never gave her a tube|
|missed the raid|no jazz; two boxes more at the view (or in the catch-up): Price has found a deed for No. 41 in Kowal's vault, signed by Rosie on February 9th. "She'd been dead three weeks." So the line to Quill is understood. Tess's ending card is always shown|
|Fell arrested, exposed, or not caught yet|one line in `a4_crown`|
|Fell paid|the same, a line from Quill, and he tells Tess himself in `a4_phone`. The $600 go to Ray Dukes's wife (the game never takes more than half of what he has); Price nods to it at dawn|
|level 23 to 30|band 2, and rewards that are not XP|

- *Gates that move:* Price's booth, her talk row and Cold Cases open on `act3_done | game_complete`; `postgame_welcome` and `benny_4` on `act4_done`; the talk rows of 8.1.
- *Cold Cases after the ending* need five changed texts, on `act4_done`. `case1_offer` gets a first box: "She told the grand jury everything except three weeks. For those she said, ask Ambrose." `case4_offer`: "I've got backup now. Honest ones. I'd still rather he talked to you first." Fell, arrested: "You think I was the top of anything, Officer? You've already got the top. I hear she keeps a very tidy cell." (Price: "I've been uptown. Nico, take this.") Exposed: "You think I was the top of anything? You've met the top. She had the manners. I had the shears." Paid: "Sensible boy. The people I answered to could have used sensible boys."
- *Autosave* at every stage change, before each boss, and after `a4_nails_done`, `a4_crew_done`, each breaker, `a4_lights_done`, `a4_booth_done`, `a4_bottles_done`, `a4_dance_done`, `a4_four_seen` and `boss_georgina`.
- *Retry* (`Story.retry_spawn`): the crane at the phase reached, through `a4_crane_again` (6.3); the lift and the incline from the start of the ride; the lobby at Tuck once `a4_bell_out` is set; the lights at the last lit breaker. Choosing the hub (`on_defeat_reset(false)`) also clears `a4_ball_p2`, `a4_ball_p3`, `a4_dark`, the twelve lamps and `a4_carousel`.
- *New Game+* wipes every new flag and quest. Rooms of tier 7 get no tier step in it, so every boss and timer has its own New Game+ and Relaxed value in `tuning.json`, `act4`. A boss takes the larger of `ng_mult("boss_hp")` and its band factor.
- *Skipping:* a scene sets its flags and gives its items before the first box. One exception, because it is played and not told: `a4_cake_done` is set when the carrying ends. A lost or skipped game sets the same flag as a won one.
- *Couriers and patrols:* `NO_DROP` gains `bw_carousel`, `bw_wheel`, `bw_gondola`, `up_incline`, `up_lobby`, `up_lift`, `up_archive`, `up_crown`. No patrol, ambush or delivery starts during `a4_tell`, `a4_date`, `a4_sunrise` or `a4_evening`. A rush job still running when `a4_crown` starts ends there without penalty.
- *The clock of the run* lives in `GameState.stats.a4_told`: one step per physics tick while no menu, dialogue, cutscene or load is on. Every room load wipes the HUD timer, so `_load_room` puts it back.

## 12. The campaign bot

`TARGETS` takes the column in section 2. Three stages need a small function, like `return_home` has today:

- `a4_tower`: `up_lobby` 1180, after `a4_lobby_clear` `up_lift` 870, after `a4_lift_done` `up_archive` 700, after `boss_quill` `up_crown` 640.
- `a4_tell`: `int_kitchen` 560, after `a4_told` `int_records` 560.
- `a4_date`: `bw_steps` 960, after `a4_arch_done` `bw_midway` 1380, after `a4_booth_done` `bw_midway` 400, after `a4_bottles_done` `bw_carousel` 560, after `a4_dance_done` `bw_gondola` 480.

So the main path must finish by walking, fighting, taking the first option or waiting for a clock. ACTION is needed only at doors; everything else resolves by itself. The bot learns to step out of the rectangles in `room.hazards` (today it dodges points, and only while fighting). Its detour must watch how far it has moved, not its speed: a wall does not lower the speed. The finish check becomes `act4_done`. `hubs` holds shop ids and gains `"taffy":"a4_uptown"` and `"staff":"a4_tower"`, each with the first stage in which that kitchen has certainly been reachable. Expect 35 to 50 minutes on top of today's 63; the limit is 150.

## 13. Reused and new

**Already in the branch** (up to 5a95f21); do not build it twice. `from_east` on waves, events and boss triggers; `calm` events; `manual` waves with `room.start_wave(id)` and `await room.wave_over(id)`; `x`, `y`, `facing`, `sprite`, `name`, `errand` on enemy rows; `room.set_arena(x0, x1)` and `clear_arena()`; `core/lane_hazard.gd`; `core/manners.gd` (queue, announce and bow) and bubbles over heads; the Double Play; the bands (`GameState.band_value`); props with `talk` and `label`; `music_if`; `fight_zoom`; moods, regions, `vis.warm_mood`; `spin`, `squash`, `hang`, `drift`, wheels made of slices, carousel horses, the sinking city; captions in time with a song and the row of lamps on the HUD; the west end of Kettle Street; real 1.7.2 saves; `boss_cfg` cleared after a boss; the web version in two files (`tools/export_web.py`); the scene poses (`sit`, `sit_talk`, `offer`, `phone`, `hold_hand`, `stroll_hold`, `hold_prize`). The pair pictures `dance`, `hug` and `shoulder` are being drawn; `dance_dip` and `dance_twirl` are new requests.

**Reused from the old game:** `protects`, spawns from the back, `min_hp`, allies, `roll` projectiles, the mural meter, the escort, the shutter run's clock, the train's moving background, Yard and Saints art.

**New.** Lines are my estimates.

|Feature|Used by|File and simplest build|Lines|
|-|-|-|-|
|the queue, second version (4.1)|every Front Desk fight|`manners.gd`: topple only on `bowls`, 12 power, the poke, one or two lines (`queue_heads`), `"queue":false` on a row|50|
|sides, `gap`, `drop`|all westward rooms, lift, beach|`room.gd` `_start_wave`: with `from_east` "auto" means left when Nico stands east of x 200, every third man from the right; `gap` ticks between men (28 as today, 0 for rows with `x`); `drop` shows the shadows first|20|
|`room.close_wave(id)`|lift|takes the men who still wait out of `wave_queue` and `wave_alive`, completes the wave at 0|10|
|row keys `attacks`, `min_hp`|Tuck, twins, ball, Birdie|`enemy.gd` `setup_enemy`|6|
|larger of two health factors; cap per opening|three bosses|`enemy.gd`, `boss.gd`|10|
|errands nail, serve, ring, shred, switch|six fights|`act4.gd`, `on_errand`|60|
|strips never under 70|every mark|`lane_hazard.gd` `warning()`|4|
|returned barrel|boss 1|`projectile.gd` flag `rally`; GUARD in the strip catches|70|
|boss scripts|birdie 120, quill 170, crane 300|`boss.gd` branches plus `act4.gd`; `birdie`, `quill`, `georgina` in `boss_defeated` and `_boss_tip`|590|
|golf; hiring; the lights|`p3`; `st1`; `a4_lights`|`act4.gd`|90|
|count-up clock with a second line, the four stamps, box names|run, plan, Paper Trail|`hud.gd`|80|
|door `hide_if`; doors and the bus ask `exits_locked`|wheel, last walk|`room.gd`, `world.gd` `open_bus`|6|
|`focus_camera(x, zoom)`|gondola, hug, last shot|`room.gd`|4|
|stall helper, live pose mode (stick or one button read while a pose plays)|3 stalls, booth, dance, wheel, ending|`act4.gd`, `player.gd`|260|
|one-shot music for the tape|last scene|`audio_service.gd`|5|
|save rule, checkpoints, objective override, quiet streets|story|`game_state.gd`, `story.gd`|50|
|bus list that scrolls, condition per stop|map|`map_menu.gd`, `world.gd`|25|
|scenes|everything|new autoload `act4.gd`|950|

About 2,300 lines of game code, 1,300 of content script (`tools/content/act_four_data.py`), 800 of tests.

**Art.** 15 sets and nine extra complete pictures (3.1). Sheets: 6 `desk`, 6 `strands`, birdie, quill, twins, tuck, `tess_fair`, ball; the barge with its cab in four pictures; civilians georgina, odette, pepper, mags, walter, clerk, porter; about 20 portraits.

**Size** (estimate from the finished Kettle Street: 600 KB per 1,000 u all in, 260 KB for each further picture). Scenery 15.5 MB, characters 6, music 5. As built, the web version comes in four files (`tools/export_web.py`, README "The web version"): the first one holds the game with Old Quarter and Canal Market, `later1.pck` the Ironworks and Neon Mile, `later2.pck` Floodgate, the warehouse and the Underline, `later3.pck` everything of this act. The game fetches them one after the other while it is played; the last one only once a saved story has reached the stage `floodgate`. No file may be larger than the 100 MB GitHub allows (the export says so). The Windows zip is close to that limit: move the desktop zips to release files first.

## 14. Id tables

### 14.1 Flags

|Set by|Flags|
|-|-|
|end of Act III, load|`act3_done`, `a4_band1`, `a4_band2`, `a4_west_seen`|
|`oq_kettle`|`a4_hammer_seen`, `a4_nails_done`, `a4_fence_open`, `a4_evening`, `a4_walk_seen`|
|`bw_steps`|`a4_view_seen`, `a4_lady_seen`, `a4_crew_done`, `a4_arch_done`|
|`bw_under`, `bw_midway`|`a4_late_seen`, `tess_truth_told`, `a4_ladder_seen`, `a4_ladder_done`, `bw_gate_open`, `a4_brk1`, `a4_brk2`, `a4_brk3` (cleared again when a man switches one off), `a4_lights_done`, `a4_booth_done`, `a4_bottles_done`, `a4_striker_won`, `a4_four_seen`|
|`bw_carousel`, `bw_wheel`, `bw_gondola`|`a4_carousel`, `boss_birdie`, `a4_dance_done`, `a4_wide`, `a4_date_done`, `a4_ball_p2`, `a4_ball_p3`, `a4_dark`, `a4_lamp1` to `a4_lamp12`, `boss_georgina`|
|uptown|`a4_nana_met`, `a4_ride_done`, `a4_model_seen`, `a4_cake_done`, `a4_bell_out`, `a4_lobby_clear`, `a4_lift_done`, `a4_paper_done`, `a4_box_henderson`, `_odette`, `_strand`, `_benny`, `_spoon`, `_precinct`, `boss_quill`, `a4_line_dead`, `a4_crown_seen`, `a4_told`, `a4_frame_seen`|
|after|`act4_done`, `act4_welcomed`, `walter_organ`, `walter_air`, `<boss>_intro_seen`|

Not flags: `{told}` is a number kept in `stats.a4_told` (seconds) and printed as "Thirty-one seconds" or "Two minutes"; the photo strip is `stats.a4_photo`, four letters.

### 14.2 Items, notes, sound, people

|Kind|Ids|
|-|-|
|key items|`clearance_order` and `rook_note` (`a4_fence`), `band_photo` (boss 1), `pier_licence` (boss 2), `organ_roll` (`a4_name`), `georgie_ticket` (`a4_dawn`), `fortune_card`, `ink_ribbon`, `window_lamp`, `velvet_mail`|
|music|`boardwalk` (organ, the song with holes), `fair` (the same, whole), `walk_me_west`, `uptown` (the title theme in strings, too smooth), `crane`; the end of the tape is a sound now: `tape_runout`|
|sound|`surf_loop`, `fountain_loop`, `surf`, `gulls`, `applause`, `striker_bell`, `ride_motor`, `desk_bell`, `chain_rattle`, `chain_rise`, `ball_thud`, `stamp`, `breaker`, `shred`, `horn`|
|new props, footprint|telescope 10x6, bottle_bucket 12x6, breaker_box 10x4, harold 26x10, velvet_bench 38x6, velvet_rope 24x4, planter_tall 24x8, sign_stand 8x4, champagne_cart 16x8, counter_taffy and counter_desk 160x14, lift_piano 60x16, shelf_crank 8x4, shredder 30x10, horse_12 30x10, column 20x8, coffee_urn 10x6; without footprint: `look_spot` (one invisible mark for four stalls), desk_phone, phone_receiver, desk_bell, striker_pad, photo_booth, medal_wall, photo_wall, brass_line, lift_button, shelf_missing, wall_phone|

```json
{"districts":{
 "uptown":{"boss":"georgina","calm":"thin","card":"The Front Desk is working out its notice. Very politely."},
 "boardwalk":{"boss":"birdie","calm":"thin","card":"The Strands have stopped throwing bottles. Mostly."}
},
"district_tier":{"uptown":7,"boardwalk":7},
"notes":{
 "a4_order":"An Order of Clearance: at sunrise on the first the city closes Kettle Street. It leads nowhere, says By-law Nine.",
 "a4_plan":"Licensed, open, lit, patrons. If the pier is all four at that sunrise, Kettle Street leads somewhere.",
 "a4_licence":"The license was filed under C: A. CRANE & DAUGHTER, 1928, and whoever keeps the lamps after them.",
 "a4_gc":"G.C. is Georgina Crane. She was born at 41 Kettle Street.",
 "a4_song":"Our song has a name. Walk Me West. Words and music, W. Moss. Rosie Navarro sang it every night until 1969.",
 "a4_ending":"Kettle Street leads to the sea."
},
"characters":{
 "georgina":{"name":"Georgina Crane","portrait":"georgina"},"birdie":{"name":"Birdie Strand","portrait":"birdie"},"quill":{"name":"Everett Quill","portrait":"quill"},
 "harrow":{"name":"Mr. Harrow","portrait":"twins"},"stone":{"name":"Mr. Stone","portrait":"twins"},"tuck":{"name":"Mr. Tuck","portrait":"tuck"},
 "pepper":{"name":"Cousin Pepper","portrait":"pepper"},"mags":{"name":"Mags Doyle","portrait":"mags"},"odette":{"name":"Odette Vance","portrait":"odette"},
 "walter":{"name":"Walter Moss","portrait":"walter"},"harold":{"name":"Harold","portrait":"harold"},"tess_fair":{"name":"Tess Navarro","portrait":"tess_fair"},
 "desk":{"name":"Front Desk","portrait":"desk"},"porter":{"name":"Porter","portrait":"desk"},"strands":{"name":"Strand Cousin","portrait":"strands"},
 "strand_barker":{"name":"Cousin Gabby","portrait":"strands"},"strand_tumbler":{"name":"Cousin Flip","portrait":"strands"},"strand_juggler":{"name":"Cousin Oops","portrait":"strands"},
 "strand_ed":{"name":"Little Ed","portrait":"strands"},"clerk":{"name":"City Clerk","portrait":""},"abel":{"name":"Mr. Abel","portrait":""},
 "henderson":{"name":"Mrs. Henderson","portrait":""},"eli_mom":{"name":"Mrs. Mercer","portrait":""},"osei":{"name":"Mr. Osei","portrait":""},
 "lind":{"name":"Mrs. Lind","portrait":""},"baptiste":{"name":"Mr. Baptiste","portrait":""},"tape_girl":{"name":"Girl on the tape","portrait":"tape"},
 "tape_boy":{"name":"Boy on the tape","portrait":"tape"},"garage_man":{"name":"The man from No. 16","portrait":""},"suds":{"name":"Suds & Duds","portrait":""},
 "strike_man":{"name":"Strike Crew","portrait":"yard"}
}}
```

## 15. Tests

The old tests ask every new prop type for `assets/props/<type>.png`, a builder in `tools/scenery/kit/props.py` and a footprint in `prop.gd`; every item for an `icon`; every speaker, keeper and NPC for a row in `characters.json`; every gang for all six sheets. `Content.district_name` needs "Uptown" and "The Boardwalk".

New suite `game/tests/act_four_tests`. It must prove:

1. Every new room can be reached on foot from `oq_kettle` in the stage that needs it, and back; no door or spawn is blocked.
2. Finished 1.7.2 saves load into `a4_west` with everything they own: never met Tess (from the west and from the east), no `window_list`, no roof, no raid, each Fell outcome, level 30, New Game+ cycle 2. No line speaks of a scene the save has not seen.
3. The act runs with every scene skipped and every game lost or refused.
4. Each boss falls to plain PUNCH and KICK on normal and on Relaxed. The crane ends even if nobody ever hits it, and 10,000 damage in any phase still gives twelve lamps. Birdie may have a little more health than Rook (1040 against 900 on normal); nobody else has.
5. Dying in each phase of the crane, in the lift, at Tuck and at each count of the lights starts again at the right place. Choosing the hub on the pier wakes Nico in `int_taffy`, uptown in `int_kitchen`.
6. Closing the game at each count of the lights, after the last lamp, on the walk west and during the cards loses nothing; `a4_antenna` always comes.
7. Hazards hit both teams, only after their warning. Relaxed is longer; no strip is under 70 ticks and no red ring under 48 in any band.
8. Moves with `bowls` topple the queue, the PUNCH string does not; band flags change what 5.3 says and nothing else.
9. The lift goes on whether CLOSE is pressed at tick 1, at tick 45 or never. A guest pays at least one tip before `a1` starts.
10. With Nico arriving by bus at x 150, `a4_k2` never starts before `a4_k1` is down. At least half of every `from_east` wave appears west of him.
11. No room visit loads more than six fighter sheets. No scene on the main path has more than ten boxes in one piece, except the wheel. No objective is over 110 characters. "Hon" is only spoken by Dot.

**Old assertions that change:** rooms 36 to 51 and exteriors 18-24 to 18-37 (`unit_tests.gd` 56, 61); quests 27 to 37 (69); boss ids 8 to 11 (`feature_tests.gd` 248); stage flags and targets (342-373); music and sound lists (106, 112); the ending in `consequence_tests.gd` (189, 312, 404-475), `tess_tests.gd` (311-361), `chains_tests.gd` (961-1160, `act3_done`), `oldsave_tests.gd` (36-90), `quest_tests.gd` (316); `autoplay.gd` targets, finish, hubs.

## 16. Corrections to shipped text

The game plays in 1988, but some side jobs do not, and two lines about the forged deeds do not add up. Text only, no ids.

|Where|Now|Becomes|
|-|-|-|
|`case1_offer`, quest `case1`|'04|'68|
|`case2_offer`, quest `case2`, item `dukes_letter`|'09|'73|
|`case3_offer` twice, quest `case3`, item `chop_logbook`|'05|'69|
|`paint2_fetch`, item `uv_lamps`|1991; 1984-1991|1981; 1974-1981|
|`paint4_fetch`, item `line_photo`|'62|'31|
|`paint4_offer`, `train2_return`, `train3_done`, `train4_board`|fifty years|seventeen years|
|`train1_offer`|since '79|since '71|
|`tess_reunion_pre`|"Number four on the list."|"Top of the list."|
|`tess_list`|"Mom had a stroke in January."|"Mom had a stroke in November." (she couldn't hold a pen in December and died on January 17th)|
|`kowal_deed`|"Three weeks after her funeral."|"Three weeks after she died."|
|poster `fair`, and faded|ALL SUMMER|SUMMER '79|

## 17. Order of work, cuts, risks

**Order.** (1) Packaging: desktop zips move to release files, before any art. (2) Placeholder rooms, stages, save rule and bot targets in one change, so the act can be walked to the end. (3) Grey boxes on a real iPad: the barrel, the queue, the crane, the length of the act. No Front Desk sheet is drawn before the queue is fun. (4) Sets, scenes, music. (5) Bands, Relaxed and New Game+ last.

**If it must shrink, cut in this order:** `trolley`; the talks in `tuesday`; ducks and high striker; `up_lift` (the Atrium lift leads straight to `up_archive`; Walter then plays beside the lift doors in the Atrium, and the CLOSE button works there against a queue); wave `i2` and the passing car; the boxes of the Paper Trail; the second barrel lane. **Never cut:** the fence, the catch, the queue, the run, the dance, the four in the morning, the roll call and the Oath in it, the names at dawn, the walk west, OURS.

**Risks and open points**
- Boss 3 is a new kind of fight and carries the finale. If leading the ring is dull in grey boxes, let the strings stay lit; if hitting the ball is dull, one opening per phase. Add no rules.
- During a fade two complete pictures of 29 MB each are in video memory; unmeasured on an iPad. If it stutters, fade through black.
- Right-to-left rooms will find code that assumes east.
- `bw_midway` changes light while Nico fights in it; check for flashes with reduced flash on.
- The new names had only a quick web search.
