# 6. THE PICTURES AND THE SOUND OF AFTER HOURS

What this file decides: how the seven new rooms look, what changes in the old ones, every figure, hat, thing, icon, piece of music and new sound of step 5. Rules, numbers of fights and texts of scenes are in files 1 to 5.

**How to read it.** Positions are screen units as in `rooms.json`: x to the right, y down, the picture runs y -28 to 388, the foot of the wall is y 214, people walk y 218-344 (Canal: 234-328). 28 u are one meter. Times are ticks, 60 per second. West is left. **S1** to **S10** are the small stories of a room: a player finds them on the third visit, nobody points at them. "Glow" is `K.glow`, "strip" is `K.anim`, "patch" is a painted state (`STATES`), "mood" a complete second picture (`MOODS`). Where two files name different places for the same thing, section 2 rules.

## 1. Seven rooms on one page

|Room|The picture in one sentence|One big shape|One light|Colors|Only in this room|
|-|-|-|-|-|-|
|`sx_landing`|*A lift sinks past forty feet of brick and stops in a kitchen that has a railway running into it.*|the black round of the tunnel, answered by the stove|the stove, amber, from the right|soot `#3a2c26`, oatmeal tile `#c9b48c`, ember `#ff9a3c`|a wall that counts your services in chalk|
|`sx_bore`|*An iron tube that does not end, and in its wall, cut clean through and numbered, a whale.*|the whale, 340 u|twelve small lamps in a row, one for every lamp of the line|clay `#b98a4a`, iron `#5a4636`, brass `#e8b45a`|a penny in the bolt hole of every ring|
|`sx_salt`|*A cathedral that nobody built: it has grown, white and silent, and it is full of people waiting.*|the crossing under the rose|one lamp behind a rose of salt|white `#f2eee8`, violet shade `#8f8fd0`, rose `#ffb08c`|everything carved is white, everything real has a color|
|`sx_canal`|*A station whose lamps burn under water and throw their light up at the ceiling.*|a red railroad car going down like a ship|from below, turquoise and gold|bottle green `#123c40`, turquoise `#58d8c8`, maroon `#7a2630`|every shadow points up|
|`sx_kettle`|*A whole train in brown paper with a red bow, in the only clean room of the city.*|the parcel, 750 u long|milk glass everywhere, no dark corner|cream `#f4ead2`, kraft `#c89a62`, cobalt `#2f5fb0`, bow `#d8342c`|a floor that keeps your footprints|
|`sx_sea`|*Seven iron eyelids at the end of the line and one man who keeps them dusted; then they open.*|seven rounds, 140 u each|first a desk lamp, then the sea|petrol `#16262e`, brass `#b08a48`, sea `#3fae94`, evening `#ffd07a`|the sea, seen through a train|
|`bw_bigtop`|*From outside it was a patched tent. Inside it is a whole evening: a red ring, a hundred and twenty people, a sky of bulbs.*|the red ring under the cone of canvas|the ring itself, bright from above|canvas red `#b23a34`, cream `#ecd6ae`, sawdust `#d9a45c`, night blue in one gap|every row of seats comes from another street|

Squint test: seven thumbnails 120 px wide side by side must be told apart by color alone: ember brown, ochre, white, bottle green, cream, petrol (then green gold), red gold. No finished room has one of these as its main color.

## 2. Where things stand (binding for files 2, 3 and 4)

|Anchor|Place|What the painter puts there|
|-|-|-|
|`V.phone`|`ul_vault` (334, 224)|telephone x 326-342, y 162-186 on the pillar between bay 2 and 3|
|`V.wheel`|`ul_vault` (224, 224)|the lever of the winding engine is painted at x 210, y 155-187; nothing new|
|`S.gate`|`sx_salt` x 1250|brass turnstiles, grown over, between the first pillars. He comes from the iron door in the east (x 1390); the lift ends in `sx_landing`, not here|
|`C.car`, `C.walk`|`sx_canal` 730; (690, 250)|open door of the mail car; the deck in front of it|
|`K.sign`, `K.stair`, `K.door`|`sx_kettle` 710; 214; 520|middle of the name (x 554-866, y 20-68); foot of the private stair; first door of Number 9 on the near track, the car at x 454-934|
|`P.phone`, `P.arthur`|`sx_sea` 440; (462, 232)|hatch of the office; Arthur before his office door|
|`P.lever`|`sx_sea` (1096, 232)|brass lever SHUTTERS. ALL. at x 1080 under a hanging lamp; here he stands when the hall is black|
|`P.door`|`sx_sea` 1240|first door of Number 9, her long side to us, the car at x 1174-1654, y 90-205; her windows at x 1300, 1357, 1414, 1471, 1528|
|`P.win1` to `P.win6`|`sx_sea` 520, 1000, 840, 680, 1160, 1414|piles with old paint; the offended fish; twelve lamps; the eel; the surface and a hat; the train's own middle window, a mirror in which the whole platform stands|
|`B.tess`, `B.piano`, `B.drums`|`bw_bigtop` (790, 232), (452, 232), 519|front of her desk; end of the bandstand; the stool on the riser|
|`B.flap`, `B.mid`, main switch|`bw_bigtop` 640, (640, 281), 966|gap of the curtain; the star; lever and broom at the east king pole|
|hatch of the record shop|`int_records` lid x 424-456; `door` marker (440, 262)|the open lid stands against the shelf behind the counter, light comes up from below|
|hat tree|`bw_midway` (706, 224)|left of the taffy shop's door. At x 812 it would stand in front of the taffy puller, which moves|
|ticket stool of the tent|`bw_under` x 1000-1014|the lobster pots begin at x 1017|
|sandwich board|`bw_steps` x 368|the lamp post stands at x 340-352; the look spot stays at 356|

## 3. Rules for all seven

1. **A phone begins at y 120.** Whatever the room's sentence needs has an echo below that line. This table is binding.

|Room|Above y 120|Its echo below|
|-|-|-|
|landing|tally of services y 58-84|a slate on the tube, x 484-512, y 126-156, carries the same number in chalk|
|bore|lamps y 88; sign boxes y 84-118|a pool of light on the floor under every lamp (y 236-300); the door cards of the HUD|
|Salt Street|the rose y 10-102|its pattern of eight petals lies as light on the floor, center (740, 286), 150 x 52 u|
|Canal|signal lamps y 62; ripples in the vault|the ropes of the deck burn in the signal's color; ripples also run over the mail car's side y 120-186|
|Kettle Street|the name, as tall as a man, y 20-68|enamel plate KETTLE STREET x 1236-1304, y 132-144 over the ticket window; in `ah_kettle` the camera rises by 110 u for the five seconds of the name, on every device|
|Lamplight Pier|the station clock y 30; upper half of the windows|the clock on the board of the HUD; seven discs of light on the floor|
|Big Top|STRAND'S y 74-90, eight strings of bulbs|every string lights the people and the canvas under it down to y 170|

2. **The calm strip.** Between y 172 and y 214 (Canal: y 190 and 232) no letter, no lamp and no contrast smaller than 40 u that is not named here: that is where heads, rings and warnings are read. Names, faces and jokes sit at y 125-172.
3. **One attention seeker per 240 u.** Strips and blinking lamps stand at least that far apart; everything else that moves is slower than one turn in four seconds.
4. **Dirt only where water comes in.** The stations were never used. They are not ruined, they are dusted, salted, wet or wrapped. Old means faded paint, never graffiti. Not one stopped clock: Kessler Street has that joke.
5. **Letters.** The line writes white enamel capitals on bottle green with a thin gold rule (`ul_enamel`, face Federo); Boggs writes with chalk, Miss Reed with a red pencil, Miss Crisp in black drawn letters on white card, Arthur in ink, the circus in fat red shadow letters (face Rye). A sign that somebody must read has capitals of at least 8 u, a story at least 5 u.
6. **People in the picture** are figures of the game in poses of the game, never new little men. `person(id, X(u), D(y), z, pose, frame, ...)`.
7. Every room is judged on the pad at 480 x 360 u, on the phone at y 120-360, and once in gray.
8. **The first frame counts.** It is what one sees while the name of the room is still on the screen (pad, 480 u wide):

|Room, he arrives at|The frame shows x|First thing, second thing|
|-|-|-|
|landing, 745|320-800|the stove; then the gold line that leads out of the picture to the left|
|bore, 1838|1440-1920|three black doors; then the lamps that shrink away toward the west|
|Salt Street, 1390|960-1440|white pillars like a gate; then, at the left edge, rose light on a floor that nobody has explained yet|
|Canal, 1550|1120-1600|a ticket hall that stands upside down in light; then that it is under water|
|Kettle Street, 1396|960-1440|the last car's end in paper, with string; then the mat|
|Lamplight Pier, 1880|1440-1920|the black arch and the bench with the rope; then the first two iron eyes. The green thread comes after 400 u of walking, the warm office at the very end: it is the goal one walks to|
|Big Top, 1090|800-1280|the ring's bright end and the east tiers; he goes three steps, and the whole ring opens to the left|

## 4. Light in numbers

`district/sea_line.py` holds these as `HOURS[room][mood]` in the form of `district/boardwalk.py`; `rim` and `ambient` go into the figures' shader.

|Room, mood|Key light|Second light|Dark on purpose|`rim` color, dir, strength|`ambient`|Look: lift, shade, light, bloom|Lightmap level, floor, tint|
|-|-|-|-|-|-|-|-|
|landing, stove cold|miner's lamp in the lift cage (712, 112) `#cfe0d0`|green lamp (16, 128)|everything left of x 640|`#b8d0c0` [.8, .4] .30|`#7c8078`|`#0c0d0e`, `#2c3038`, `#d8e0c8`, .35|.62, .50, (.96, 1.0, .98)|
|landing, stove lit|fire door (546, 186) `#ff9a3c`, reaches to x 420|the same lamp, now cool|tunnel mouth, ceiling above y 40|`#ffb060` [.6, .2] .46|`#b8a890`|`#140c08`, `#3c2a30`, `#ffc080`, .50|.84, .60, (1.05, .99, .92)|
|bore, dry|twelve lamps (6.2): nine at y 88, three over the doors at y 62, `#ffd9a0`|far light in the mouth (24, 170) `#c8e0ff`|the crown above y 40, between the lamps|`#ffd08a` [0, .9] .44|`#a89878`|`#120c08`, `#40302a`, `#ffd8a0`, .45|.80, .60, (1.04, 1.0, .93)|
|bore, `wet`|the living lamps, mirrored in the floor|blue green haze `#4aa89c` from the joints|every other lamp|`#8fe0d0` [0, .6] .44|`#88a8a8`|`#06100f`, `#17403f`, `#c0f0e0`, .55|.74, .58, (.92, 1.02, 1.0)|
|bore, `deep`|blue glass lamps `#9ac8ff`|two deadlights with the sea in them, green black|the invert, the far mouth|`#9ac8ff` [0, .7] .50|`#8a98b8`|`#080c16`, `#24305c`, `#d0e4ff`, .55|.76, .60, (.93, .98, 1.08)|
|Salt Street|lamp behind the rose (740, 56) `#ffb890`|cool bounce of the whole room `#c4c8f4`|behind the pillars, never darker than `#5c5a94`|`#ffd8c0` [0, .8] .40|`#d8dcf0`|`#2a2a4c`, `#7c7cc8`, `#ffe4d0`, .60|.94, .74, (1.0, .99, 1.04)|
|Canal|eight lamps under water, upward, `#ffe0a0` seen as `#7fe8d8`|signal on the cabin, one color at a time|the vault's edges, the car's lower end|`#7fe8d8` [0, -.8] .52|`#8fb0b0`|`#04120f`, `#0f4648`, `#b8fff0`, .60|.78, .62, (.92, 1.03, 1.0)|
|Kettle Street|milk-glass globes `#fff0cc`, x 300 to 1290 every 198 u, y 88|mirror of the floor|nothing|`#fff2d8` [0, .5] .28|`#f0ead8`|`#2c2620`, `#8890b8`, `#fff6e0`, .40|1.0, .80, (1.01, 1.0, .97)|
|Lamplight Pier, shut|desk lamp in the office (330, 160) `#ffc070`|one hand of green light at x 1000 `#a8ffb0`; shell lamps at a quarter|x 460-960 and x 1100-1690|`#8fd0c8` [-.3, .5] .34|`#6a8088`|`#070d12`, `#16303c`, `#ffd8a0`, .50|.66, .52, (.93, 1.0, 1.02)|
|Lamplight Pier, opening|low sun through sea, from the window wall, `#c8f0a0` to `#ffd07a`|none|nothing any more|`#ffe09a` [-.7, .3] .62|`#a8c8a8`|`#0c1a18`, `#1f5c58`, `#ffe8a0`, .75|.90, .70, (1.02, 1.03, .92)|
|Lamplight Pier, `open`|shell lamps `#ffc878` at full|blue green evening in seven windows|the arrival arch|`#ffc878` [0, .6] .46|`#98b0c0`|`#0a1420`, `#24407c`, `#ffd8a0`, .60|.84, .64, (1.0, 1.0, 1.0)|
|Big Top, `house`|two bare work lamps (500, 40), (780, 40) `#ffd9a0`|bulbs of the strings that burn|under the tiers|`#ffc880` [0, .7] .44|`#e0b8a0`|`#180a0c`, `#5c2c44`, `#ffd8a0`, .45|.90, .68, (1.04, .99, .94)|
|Big Top, `show`|ring from above, `#fff0d0`, edge hard at the curb|two cones, crossed, `#ff7ab0` and `#6ac8ff`, faint|tiers at a third, the canvas crown|`#ffe0b0` [0, .9] .58|`#8a6a80`|`#0e0814`, `#3a2468`, `#ffe8c0`, .70|.78, .66, (1.03, .98, 1.0)|

## 5. New builders

They live in five new files beside `kit/under.py` (`salt.py`, `bore.py`, `parcel.py`, `deep.py`, `bigtop.py`; only `shell` goes into `subway.py`) and are written once, before the rooms.

|Function|What it builds|Used by|
|-|-|-|
|`salt.grow(K, faces, seed, big, small, amount)`|cubes on every face that looks up: three generations, 14 u (trunk), 6 u (loaf), 2.2 u (die), all edges parallel, turned at most 4 degrees; height falls with distance from the seed points. One mesh, at most 60,000 faces per room. Material: white, a quarter see-through at the edges, violet inside|Salt Street, bore `deep` (beards), the cat of the landing|
|`salt.person(K, id, u, d, pose, frame, props)`|a figure of the game as a relief of salt: its picture mapped to a ramp `#8f8fd0` to `#fbf6f0`, eyes closed, twenty dice of salt along shoulders, hat and lap; the props keep their colors|Salt Street: 10 + 4 + 2|
|`salt.icicle(K, u, y, len)`|4 to 18 u, square in section|Salt Street, thing `icicle`|
|`bore.ring(K, u, mood)`|one cast-iron ring 24 u wide, flange, eight bolts, one bolt hole with its penny at y 150; `u` picks the rust and the one odd bolt|bore, landing mouth, both platform ends|
|`bore.whale(K, u0, u1, mood)`|one curve as spine, 28 ribs, skull, jaw, a hand of five fingers; the rings cut away around it, the cut edge set in brass|bore|
|`bore.shield(K, u, y, r)`|steel ring, twelve jacks, cross deck, hooks|bore|
|`parcel.train(K, u0, u1, y0, y1, state)`|two cars as boxes with sagging paper between the roof ribs, folds at every corner, tape, fourteen loops of string, bow; `state` `wrapped`, `open`, `faces`|Kettle Street|
|`deep.below(K, u0, u1, y0, y1, lamps)`|a wall and things under a skin of water: rendered as they stand, then bent by a slow wave of 3 u and pulled to green by depth; every lamp a soft disc of at least 50 x 16 u|Canal|
|`deep.ripples(K, region, frames, color)`|the net of light that water throws at a wall: 8 frames, 5 per second, additive|Canal, Lamplight Pier (3 frames slower), under the tent's sea gap|
|`deep.window(K, n)`, `deep.shutter(K, bent)`|brass ring with twelve bolts, glass of eight thin highlights, the opening cut to alpha 0; five slats that hang from the ring's top|Lamplight Pier, spare one in the bore|
|`deep.sea(K, hour, layer)`|the sea from below the surface: brightness from above, shafts, piles of the pier, kelp, bottom; two layers per hour|Lamplight Pier|
|`subway.shell(K, u0, side)`|Number 9 as two pictures, `far` (wall with seats) and `near` (wall with doors), windows cut to alpha 0|Lamplight Pier, Kettle Street|
|`bigtop.canvas(K)`|cone of 26 lanes, red and cream, seams, patches, ropes; crown at (640, -60)|tent|
|`bigtop.tiers(K, side, rows)`|rows of seats, each from another street (6.7)|tent|
|`bigtop.crowd(K, name, region, cast, poses)`|people in rows, `cast` a list of figure, dress, hat, thing in hand; draws every frame of a pose, each person on his own beat (6.7)|tent|

Already there and used as they are: `under.py` lining ul_enamel ul_mosaic ul_plate ul_note ul_stencil glaze ticket globe track rail portal stove lantern signal cage scissor bulbstring helmets bench shelf handcar clock kiosk turnstiles molehole tube armchair radio_table umbrella ladder worklight tunnelfloor; `shopfit.py` lever_frame block_bells wall_phone pigeon_holes; `inside.py` calendar piano coats frames; `water.py` surface live_water foam flotsam pontoon flood_marks rowboat fish_ barge; `pier.py` planking piles lamp_string; `fair.py` gilt bulb_row bunting popcorn balloons hand_sign; `neon.py` searchlight ropes; `life.py` flock.

## 6. The seven rooms

In every layout table the first column is x; what stands there is agreed with files 2 and 3. A detail list starts in the west.

### 6.1 `sx_landing` Lower Landing (800)

**The picture.** On the left a black round hole with rails and one green lamp, on the right a stove with a red mouth, between them a gold line on green enamel that leads the eye from the fire into the dark. Whatever stands west of x 480 is railroad, whatever stands east of it is somebody's home; with every service the home moves a little further west.

**Walls.** x 0-118 cast iron in brick. x 118-640 oatmeal tiles up to y 128, once the lamp men's washroom, above them sooty brick with two flat arches (crowns at (250, 8) and (560, 8)). x 640-800 the raw brick of the shaft.

|x|y|What|
|-|-|-|
|0-112|104-214|mouth: ring of fourteen castings, WEST in white enamel y 90-100, green lamp (16, 128), rails y 206-214 to x 246|
|118-236|150-206|handcar, deck x 128-228, plate PERMANENT WAY No. 4|
|236-250|196-214|buffer of two ties|
|250-470|84-176|line board, glasses 22 u at x 446, 402, 356, 310, 268, y 122; prop `board` x 360|
|456-478|190-230|the one chair, (466, 230)|
|480-516|88-208|brass tube, slate y 126-156, flap y 160-182; prop `tube` x 498|
|526-566|60-214|stove, pipe x 556-562, calendar x 528-552, y 126-150|
|570-640|176-214|bench with the blanket; he wakes up at x 604; shelf LOST PROPERTY y 112-122; under it two boards of five places each, x 574-634, y 124-136 and y 138-150|
|626-648|190-222|second chair, from `sx_salt_open`; Boggs with his tea x 636|
|648-694|108-178|twelve pigeonholes, DEAD LETTERS y 108-118; prop `letters` x 671|
|702-792|100-214|lift cage, dial y 100-112; door `up` x 745|

**Details**

|At|What|
|-|-|
|(24, 150-200)|far down in the dark a second green lamp, the size of a pinhead|
|(56, 104)|the keystone casting is the only one with a date: 1939|
|(30, 118-142)|on a nail beside the green lamp a knitted cap for the lamp. **S1** When somebody sleeps down here, the lamp gets its nightcap|
|(140-214, 106-120)|enamel NO WHISTLING. IT COMES BACK.|
|(130-226, 144-176)|board with the outlines of tools; every tool hangs in its place; the last outline is a teaspoon, and the spoon stands in the tea tin at (566, 166)|
|(150-206, 150-186)|pump handle of the handcar. **S2** One grip is worn to bare iron, the other still has its factory paint: he has always pumped alone|
|(178, 208)|oil tray under the handcar, in it a boat folded from a timetable|
|(243, 196-206)|a velvet cushion tied to the buffer with string|
|(110, 98-214)|a drip falls from the top of the iron ring into a bucket with two painted lines: FULL and, one finger higher, FULLER|
|(289, 122)|**S3** on the gold line a sixth station, 12 u, painted over; the name shows through above it: TANNERY|
|gold line, y 122|a brass train of 14 x 6 u stands at the deepest station that is open (thing `board_train`)|
|(440-466, 164-172)|on the enamel, small and proud: NOT TO SCALE|
|(256-300, 162-172)|the same hand: THE SEA IS ON THE LEFT. PLEASE LEAVE IT THERE.|
|(476-520, 58-84)|the tally: bundles of five in three rows of four, every stroke a little different (thing `tally5`, five frames)|
|(484-512, 88-100)|brass lips of the tube, polished by hands; a leather strap; two empty cases on hooks|
|(484-512, 126-156)|the slate on the tube, its frame made of match ends; the engine writes the number of services on it|
|(528-552, 126-150)|SEPTEMBER 1939, the 2nd ringed in red pencil, a second ring round the first|
|(530-562, 92-106)|**S4** six odd socks on the pipe's brace (from `sx_canal_open`), a number darned into each: 3, 7, 12, 14, 21, 40. None has a partner|
|(548, 172)|the kettle; its hole is mended with a riveted penny|
|(536, 206-212)|**S5** behind the stove a mouse hole with a door the size of a matchbox and a brass plate: STAFF. Twice in a minute the door opens by the width of a nose|
|(566, 196-212)|coal scuttle; the name of a school is scratched out, LINE 4 painted over it|
|(590-640, 62-104)|**S6** somebody has painted a window on the brick and hung real curtains in front of it, red checks. The view: gas works, and behind them a blue line. From `sx_sea_open` on there is a green dot in the blue|
|(574-634, 124-150)|**S7** the two empty boards: ten outlines in pencil, waiting for things nobody has found yet: a square, a flower, a whistle, a badge, and in sixth place a careful outline of nothing at all|
|(578-606, 186-194)|the blanket, folded like an envelope, name tape NIGHT SHIFT|
|(641, 126-176)|jacket on a hook, R. DOYLE, SHIFT TWO, the lunch tin on the bench's arm. **S8** In the breast pocket two tickets for a dance: SATURDAY, 8 P.M.|
|(648-694, 122-178)|eleven pigeonholes have the name of a street on a brass tag. **S9** The twelfth has a question mark, and it is the only one that has been dusted|
|(706-790, 100-112)|dial of the lift, ABOVE and BELOW. **S10** Between them somebody has scratched a third word with a nail: HOME. While the cage travels the pointer trembles over it|
|(712, 112)|the lift's miner lamp, a moth round it|
|(735, 140-156)|speaking tube with a cork on a chain, plate UP|
|(745, 150-206)|in the cage a stool, a cushion, a shaving mirror for the ride|
|(796, -20-210)|the depth in feet, in chalk on the brick of the shaft: 20, 30, 40, and under the 40 a small smile|
|floor|a path polished by one pair of boots runs from the lift to the handcar. At the stove it bends toward the fire and stays there for the length of a cup of tea|
|(466, 222-230)|the legs of the chair stand in the lids of jam jars|
|(700, 184-214)|umbrella stand made of a shell of pipe|
|(120-126, 40-140)|iron rungs up to a trapdoor that is bricked in; under it in chalk: TRIED IT.|
|(208, 170)|a lantern on the handcar's nose, its glass red on one side and green on the other|

**Moves.** Fire (strip 18 x 14, 3 frames, 6 per second); steam from the kettle; the drip, one in 70 ticks; the dial's pointer, 2 degrees; the mouse door; the green lamp breathes. From `sx_day` one card is played every 5 s.

**States**

|State|Condition|Region|What changes, exactly|
|-|-|-|-|
|`stove_on`|`line:services>=1`|400-716, 20-336|fire, warm light on tiles, bench and floor, the kettle steams; the cold lift lamp loses against it. The five patches below come in this order, and each lies over the one before (`over`)|
|`salt_open`|`sx_salt_open`|610-652, 90-226|the second chair; on the board LOST PROPERTY sits a cat of salt (622, 92-112), her back to us, and looks out of the painted window|
|`canal_open`|`sx_canal_open`|514-572, 84-216|radio x 532-550, y 108-122 with 1620 on a strip of tape; the six socks; a fern in a fire bucket (520, 196-214)|
|`kettle_open`|`sx_kettle_open`|236-740, 60-268|warm bulbs on a wire x 240-700, y 74-88; floor swept (the coal dust is gone); runner x 480-690, y 222-262; WIPE YOUR FEET x 706-746, y 176-184|
|`sea_open`|`sx_sea_open`|224-250, 118-152 and 692-708, 176-214|framed timetable with a second hand; the green flag in the umbrella stand; the dot in the painted window|
|`day`|`sx_day`|0-712, 40-216|calendar SEPTEMBER 1988, both rings still there; paper garlands x 240-700, y 60-90; five green glasses; handcar polished, a cushion on each side. Two inspectors play cards on its deck, x 156 and x 204 (not at x 590: there he wakes up)|

Four things come in no fixed order (counts, not stations). They are therefore no patches but pictures with their own shadow, set by the room when it is built (`things/line.py`):

|Thing|From|Place|Look|
|-|-|-|-|
|`tally5`|every service|476-520, 58-84|one frame per stroke, twelve bundles|
|`armchair`|`line:lost>=5`|(440, 242), 52 x 54|wine red, turned to the fire, a darning mushroom on its arm; from 5 services on Kowal sits in it|
|`mugs`|`line:services>=10`|126-230, 122-142|ten mugs on hooks: KOWAL, TUCK, B., R., C., MOLE, OTHER MOLE, GUEST, LATE, and NIKO, crossed out, NICO|
|`more`|`line:services>=25`|476-520, 34-56|a second field on the wall, headed ROOM FOR MORE.|

**Floor and front.** Brick in herringbone, sanded smooth, contrast low, warm east, cool west. In front: the back of a chair x 300-330, y 334-388; a coil of rope with a lantern x 24-84, y 350-388; the arm of a bench with a cap on it x 640-704, y 356-388. Parallax 1.2.

**Kit.** `bore.ring`, `lining`, `track`, `handcar`, `tube`, `stove`, `shelf`, `pigeon_holes`, `cage`, `scissor`, `calendar`, `armchair`, `radio_table`, `bulbstring`, `molehole`, `ul_enamel`, `ul_note`.

**Cheap if** the stove's light is an orange disc instead of light on edges; if the five glasses glow while they are dark; if all chalk strokes are the same stroke; if the first visit already looks cozy. The first time it is cold, blue and nearly empty.

### 6.2 `sx_bore` The Bore (1920)

**The picture.** An iron tube, ring after ring, 24 u each, bends away at the top and runs through the whole picture. It is a long quiet beat, and it is broken three times: by the whale, by the shield, by three black doors. Each of the three is round, and each is wider than a third of the screen.

|x|y|What|
|-|-|-|
|0-50|112-214|mouth, draft, a breath of light|
|60-150|112-212|niche with bench; tube `tube_a` x 100, y 100-208|
|190-540|92-172|the whale, skull x 190-270; plate x 340-400, y 182-192|
|560-680|40-214|pit props x 566, 616, 668; sign MIND THE WHALE y 132-148; shovel x 620|
|700|-28-388|iron rib, near|
|712-752|132-160|shelf NOT OURS|
|760-790|130-212|tarpaulin over something round|
|800|100-208|`tube_b`|
|812-848|124-170|tool rack, wrench x 830|
|856-900|120-212|pump|
|940-1140|34-210|the shield of 1937, center (1040, 122), 176 u|
|1150-1230|150-212|ring castings stacked like loaves|
|1250-1390|112-214|signal box on brick legs, window y 112-148, levers x 1270, 1320, 1370|
|1400|-28-388|iron rib, near|
|1432-1528, 1582-1678, 1732-1828|126-214|doors, centers x 1480, 1630, 1780, black behind; iron plates `sx_door1..3` 96 x 88 u; sign boxes 136 x 34, y 84-118, blank and dark|
|1541-1569|146-186|notice board, prop x 1555, wall lamp x 1548-1562, y 126-142|
|1698-1712|126-142|second wall lamp|
|1860-1920|100-214|bulkhead door, blank plate x 1862-1918, y 102-114 (the engine writes the station behind); arrival x 1838|

**The twelve lamps.** Nine hang at y 88: x 80, 240, 400, 560, 720, 880, 1040, 1200, 1360. Three hang over the doors at y 62: x 1480, 1630, 1780 (at y 88 the sign boxes are in the way). Each has a brass tag with the number of its lamp on the map, 89 at x 1780 to 100 at x 80, so the row fills up from the station he comes from. All twelve burn with a flame of 5 u. A lamp whose keeper has signed burns with a flame of 12 u, its tag turns gold, and its pool on the floor doubles (`K.glow` 90 u, `.22`, `requires: lamp:<id>`). Signed lamps burn in all three moods, also where others are dead: whoever has finished the line walks through a bright tunnel.

**Details** (mood dry)

|At|What|
|-|-|
|(24, 170)|the far light of the next station; it moves when somebody passes there|
|(62-148, 112-122)|enamel over the niche: THE DRAFT IS NORMAL.|
|(70-140, 176-212)|**S1** the bench does not stand at the wall any more: two scratches in the cement show that somebody has turned it so that it faces the whale|
|(200-262, 100-160)|the skull, long as a rowing boat, warm ivory, never white|
|(236, 116)|**S2** a pair of spectacles on the skull, one wire hooked where an ear might be. The glass is clean|
|y 94-100|six small lamps along the spine, x 280 to 520 every 48 u, on a wire with clothes pegs|
|(372, 104-156)|**S3** the ninth rib is broken and splinted, with a carpenter's rule and a bandage; the knot is a bow|
|x 280-530|a brass tag on every rib, 1 to 28; there is no 13, there is a 12 A|
|x 190-540|the rings are sawn off in a clean curve and edged with brass, as if somebody had framed it|
|(340-400, 182-192)|WHALE. PROPERTY OF THE LINE. DO NOT FEED.|
|(410-432, 198-212)|**S4** an empty fish crate. The label has today's delivery on it|
|(440-536, 160-170)|a band of shells in the clay, the same shells as on the beach|
|(500-540, 176)|end of a brass rail at knee height, with a velvet rope|
|(590, 36-104)|**S5** a root as thick as an arm has come through the crown. A tag: DO NOT CUT. THIS IS A TREE.|
|(566, 150)|nine candle stumps on the prop, eight burned to the same height, the ninth new: they went home early that day|
|(616, 196)|in the props' feet somebody has cut the date, 8/31/39, and very small the weather: HOT|
|(712-752, 132-160)|NOT OURS: a boot, a spoon, a horseshoe, a bottle, a key, a link of anchor chain, each with a tag|
|(762-790, 150-212)|tag SPARE. **S6** Below the hem one sees a curve of brass, two bolts and thick glass: an eighth window|
|(812-848, 124-170)|a man's name burned into every handle|
|(878, 140)|the pump's gauge has two words on it: THIRSTY and NOT THIRSTY|
|(952-1128, 34-210)|the shield: a door the size of a house, twelve jacks like the hours of a clock|
|y 96-150|twelve hooks, twelve jackets, no two brown alike; twelve lunch tins at the foot, y 202-212, dull|
|(1098, 134)|**S7** a child's mitten is pinned to the eleventh sleeve|
|(1000-1080, 60-80)|chalk: 6 FT TO GO, struck out; below it DONE, underlined three times|
|(984, 156-180)|**S8** a list inside the rim: WHEN? KELLY WED. REED THU. DOYLE FRI., and a ring around DOYLE|
|(1212, 150)|**S9** one ring has no penny. It has a trouser button|
|(1150-1230, 150-160)|three enamel mugs on the stack, one with a brush in it|
|(1262-1378, 112-148)|in the box a teapot, a geranium, a row of block bells; a plate: BOX 7; the third lever wears a knitted sleeve|
|(1250, 150-214)|a ladder with one new rung|
|y 206-214 in the doors|**S10** three sills: the middle one is worn deepest, by feet that wanted the easy way|
|(1545-1566, 148-160)|LOST: 1 PASSENGER. Below it FOUND: 1 PASSENGER. HE IS WALKING.|
|(1892, 160)|the wheel of the bulkhead door, its rim wrapped in a scarf against the cold iron|
|every 24 u, y 150|a penny in the bolt hole; it glints for 14 ticks when he comes within 60 u, one after the other|
|floor, every 100 u|a brass stud, flush|

**Three moods.** Same walls, three different pictures; nothing is a color filter.

|Thing|dry (base)|`wet`|`deep`|
|-|-|-|-|
|rings|ochre dust in the flanges, brown iron|black and shining, water runs in the joints at x 312, 608, 1172, 1310|painted white, rust in tongues from every bolt, a band of barnacles at y 176-200|
|floor|dry cement, pools of light|a skin of water: everything stands in it upside down, one ripple crosses it every 4 s|pale, salt in the corners, blue pools|
|lamps|twelve flames|x 240, 560, 880, 1200, 1480, 1780 are dead unless signed|blue glass in cages|
|whale|ivory in clay|the clay is dark, a drop hangs from the eye socket and falls into a cup|beards of salt on ribs and jaw, a starfish on the forehead|
|MIND THE WHALE|as it is|second board in the same hand: SHE IS BATHING.|second board: SHE HAS COMPANY.|
|shield|chalk and jackets|one lunch tin floats and turns (1016, 236)|salt on the shoulders of the jackets|
|niche|bench on the floor|the bench stands on four bricks|a blanket on the bench, frozen white with salt|
|only here|dust in the light, a moth|a fish in the third puddle (1010, 300), strip 40 x 14, 4 frames|two round deadlights 40 u at (640, 92) and (1190, 92), black green water behind them; every 20 s something very large goes by from one to the other|
|sound|`wind_loop` low|drops, echo|`water_low`; every 9 s `creak`, and the whole picture moves by 1 u|

**States.** `bulbs` on `sx_day` in all three moods: colored bulbs along the crown, y 58-72 (over the doors y 46-56), wired to the lamps' hooks. `daily` on `line:services>=30`, region 336-404, 178-204: a second line on the plate, VISITED DAILY. The three drawings of Nico on the notice board are things (section 11).

**Moves.** Dust in twelve cones of light (`dust_motes`, 5 of them); a trickle at x 312; the far light; the pump's needle; the six whale lamps swing by 1 degree one after the other, as if something had breathed in.

**Handcar ride.** Two flush rails lie in the cement at y 258 and y 300 from x 60 to x 1400, dull iron, 2 u wide. They are also the borders of the lanes. The handcar of the ride has a deck of 190 x 62 u, four wheels that turn (strip, 6 frames) and a shadow of its own; without rails and wheels it looks as if it slid.

**Floor and front.** Smooth cement, the seam between two pours every 100 u at the stud. In front, all along: two cables as thick as a leg, y 356-388, that sag between iron hooks every 240 u; at x 520 they have enamel tags: TELEPHONE and THE OTHER ONE. The two iron ribs are 44 u wide, riveted, black, with a cold edge of light.

**Kit.** `bore.ring`, `bore.whale`, `bore.shield`, `deep.window` (the spare one), `portal`, `tube`, `lever_frame`, `block_bells`, `ladder`, `helmets`, `worklight`, `tunnelfloor`, `bulbstring`, `salt.grow` (deep), `live_water` (wet).

**Cheap if** the rings read as wallpaper stripes (they need a dark joint, a lit upper edge and a shadow below the flange); if pennies glint all at once; if rings carry numbers, because the same picture comes back three times in a service; if bones are white.

### 6.3 `sx_salt` Salt Street (1440)

**The picture.** Three vaults of unequal width, the middle one so high that it leaves the picture. In it hangs a round window of salt with one lamp behind it, and its light lies on the floor as eight petals. Under it people sit and wait. On second sight every edge in the room is a right angle: nobody has built this. On third sight one notices the rule of the room: **what is carved is white, what is real has a color.** Real are the luggage, a leash, a ball of wool, a cup of tea, a coin, and whoever comes in.

|x|y|What|
|-|-|-|
|0-140|100-214|platform end, all white: mouth x 8-88, tube x 128|
|150-236|106-214|stairs of seven steps, WAY OUT y 110-122, x 200|
|240-420|96-214|LEFT LUGGAGE y 112-124, counter y 172-214, behind it the mountain of luggage|
|420-466, 474-520|-28-214|pillars no. 4 and no. 3; prop `pillar` x 470|
|540-940|-28-214|the crossing. The rose (740, 56), 92 u; benches x 556-636, 684-796, 844-924|
|960-1170|120-214|kiosk, NEWS y 128-140, rack with white newspapers; prop `kiosk` x 1050|
|1180-1226, 1274-1320|-28-214|pillars no. 2 and no. 1|
|1226-1274|118-214|mosaic SALT STREET y 118-136, half under crystals; brass turnstiles y 160-214, `S.gate` x 1250|
|1340-1440|96-214|iron door, crystals on its hinges as thick as bread; arrival x 1390|
|on the floor||`salt_lady` (430, 244), `salt_boy` (640, 318), `salt_gentleman` (830, 262), `salt_nurse` (1010, 306): solid props, each with a shadow and a light edge from above|

**The ten who sit.** Bench 1: x 566 an old man, his chin on a real green umbrella; x 586 a lady with fruit of salt on her hat, a pink striped hatbox; x 608 a sleeping girl under a real blue blanket; x 628 her mother. Bench 2: x 696 and x 722 a couple; x 752 a man behind a newspaper; x 784 a sailor with a navy duffel bag. Bench 3: x 852 a cook with a basket, a real loaf in it; x 870 an old woman knitting. The places x 885 and x 905 are free; a folded newspaper keeps them.

**Details**

|At|What|
|-|-|
|(24-72, 104-120)|the mouth's castings under salt look like teeth of a gear|
|(128, 88-100)|only the flap of the tube is clean brass|
|(160, 194-212)|**S1** a bucket for icy days on the steps, marked SALT. It is empty|
|(200, 124-214)|the stairs: a path swept clean, one broom wide|
|(252-300, 104-170)|hatboxes, a pram with a real quilt, a globe, skis with a tag: OPTIMIST|
|(300, 104)|**S2** a birdcage, its door open; the salt bird sits on the topmost trunk (344, 92) and has its back to the cage|
|(396, 118-172)|cello case, dark red, a cap of salt cubes on it as if it had snowed|
|(270-410, 126-168)|thirty-one labels, all TO: THE SEA, and one TO: ANYWHERE ELSE|
|(330, 164-172)|on the counter a bell and a card PLEASE CLAIM BEFORE 1940.|
|(300, 172)|**S3** on the counter the dust of salt has a gap in the shape of a sitting cat (from `sx_salt_open`: she lives in the landing now)|
|(497, 166-190)|**S4** pillar no. 3 has three smooth hollows at three heights: a tall tongue, a middling one and a child's|
|(443, 150)|pillar no. 4: a hook with Boggs's second cap|
|(566, 150)|breath: the old man's mustache is made of the smallest cubes in the room|
|(709, 190)|**S5** the hands of the couple have grown together. Nobody has scraped them apart|
|(752, 160)|**S6** the newspaper has two holes, and behind them are eyes|
|(784, 176)|in the sailor's hand a real postcard, picture side down|
|(812, 196-214)|a dog of salt on a real leather leash, the leash on a hook DOGS; beside it a bowl with fresh water|
|(870, 170-190)|**S7** the knitting is real, red wool. The ball has rolled off, and somebody has put a saucer under it|
|(740, 56)|the rose: eight petals, each of cubes that point to the lamp; one petal has a crack mended with wax|
|(700-780, 96-130)|a ray in which dust of salt falls, slowly|
|(960-990, 150-168)|coin dish in the kiosk with one copper cent|
|(1004-1090, 128-168)|forty newspapers, white letters on white paper; the headline can only be read as relief: SATURDAY|
|(1120, 150-162)|**S8** a card in the shutter: BACK IN FIVE MINUTES. It is so overgrown that only the edge of the I is ink|
|(1146, 130-206)|a weighing machine, overgrown; the card in its slot says WAIT.|
|(1226-1274, 118-136)|S A L T can be read, STREET is guessed|
|(1262, 176)|**S9** one arm of the turnstile shines: once a day somebody turns it so that it does not forget how|
|(1297, 140)|in pillar no. 1 sits a whole bricklayer's trowel, handle outward|
|(1346, 120-140)|enamel, half covered: DO NOT LEAN ON THE WALL. IT IS NOT FINISHED.|
|(1390, 160)|the wheel of the door has no salt on it|
|`salt_lady`|a tag on her case: MRS. ABERNATHY, going to: YES. **S10** In her hand of salt stands a real cup, and it steams. He brings her one every day at four|
|`salt_boy`|a real toy boat under his arm, its sail patched with a ticket|
|`salt_gentleman`|he lifts his hat; the brim is worn round where Boggs shakes his hand every morning|
|`salt_nurse`|a real first-aid bag; the red cross on it is a red plus of tape, a little crooked|
|floor|from the iron door a swept path, one broom wide, leads past every single passenger|

**Moves.** Dust in the ray; twelve sparkles at a time, 10 ticks each, never on a figure; the steam over the cup; the birdcage swings by 1 degree; once in 15 s a grain falls from the rose and is heard.

**States**

|State|Condition|What changes, exactly|
|-|-|-|
|base||lamp behind the rose, one small lamp in every bench end (x 636, 796, 924). The vault above y 20 is dark violet|
|mood `lit`|`sx_salt_open`|six wall lamps at x 330, 497, 620, 860, 1065, 1297, y 92, warm; the ribs of the vault can be seen, and that they are staircases of cubes; the coin dish holds two cents; gap of the cat (S3)|
|`hats`|`sx_day`|the ten and the four wear hats from the lost property, in color: party hat, straw hat, two caps, bonnet with cherries, sailor cap, chef's hat, nightcap, bowler, top hat; the dog wears the paper crown. Regions: bench 1 x 552-640, bench 2 x 680-800, bench 3 only x 836-876 (the two free places belong to the next two states); the four are second pictures of the props|
|`salt_nico`|`line:services>=10`|x 905: a courier with a real yellow scrap of cloth at the zipper and a bag of salt; the nose is a rough block, a chisel leans on the bench|
|`salt_tess`|`line:services>=20`|x 885: beside him, headphones on, a real red cord into a hole in the wall; their shoulders touch by one cube|

`hats` exists only in `lit`, the two late passengers in both moods.

**Floor and front.** Pale violet white, tiles of 46 u under a thin crust, a brass star of 60 u under the rose; no texture under 40 u between y 236 and y 340. In front a railroad that has been snowed in: two rails come up out of heaps of cubes at y 356-388 and go under again; at x 300 a switch lamp with a cap of salt; at x 1120 a heap with an umbrella handle sticking out.

**Kit.** `salt.grow`, `salt.person`, `salt.icicle`, `arch` ribs of `kit/arch.py`, `kiosk`, `turnstiles`, `ul_mosaic`, `K.add_life('shaft')`, things of `props` for the luggage.

**Cheap if** it looks like snow or ice: salt has corners, no slopes, no blue glints, no transparency except along the edges. If the passengers are smooth mannequins (uptown has faceless people already): they have faces of the game, asleep or looking up. If the white burns out: the brightest wall is `#f6f0ea`, only the rose is brighter.

### 6.4 `sx_canal` Canal Low Level (1600)

**The picture.** Dark green, and light from below. The lamps of the station still burn, but the station is under water, and so everything has its bright side at the bottom: the vault, the car, the faces. In the middle a maroon mail car goes down like a ship, bow under, stern up, and in its open door burns a dry yellow lamp.

`walk` [234, 328]: a deck of planks on barrels. Water behind it y 186-232, in front of it y 332-388. The wall meets the water at y 186.

|x|y|What|
|-|-|-|
|0-240|100-232|dry stone steps, platform end: mouth x 8-88, tube x 128, way out x 200|
|300-520|90-186|the wall under the canal, mended with doors, bathtubs, one rowing boat; numbered leaks, buckets on a shelf y 160-184|
|540-940|104-232|the mail car, 380 u, tilted 4 degrees: roof y 104 at the east end, y 131 at the west end, which stands in the water up to its belt; CITY MAIL No. 1 y 150-162, leaning with the car; door x 700-760; prop `mailcar` x 730|
|960-1190|172-204|eleven bicycles on hooks under the cabin|
|1000-1160|62-168|Miss Reed's cabin on stilts; lamps red x 1044, amber x 1080, green x 1116, y 62, 22 u; ladder x 1010|
|1230-1490|90-232|the ticket hall: above the water tiles and a dead chandelier, below it CANAL LOW LEVEL y 196-214, four lamps at x 1262, 1326, 1414, 1474, a bench, a ticket window with a fish; prop `fish` x 1370|
|1500-1600|96-232|iron door, flood marks x 1504-1522; arrival x 1550|
|lamps under water||four in the ticket hall, x 640 and x 860 under the car, x 340, and one in front of the deck at x 1180|

**Details**

|At|What|
|-|-|
|(40, 196-230)|the lowest step carries a green line, the newest one a chalk line with today's date|
|(168-232, 206-214)|**S1** three pairs of uniform shoes on the dry step, the socks folded inside|
|(312-352, 104-184)|a front door with the number 14, a doormat and a letter slot. **S2** The peephole looks into the canal, and the chain is on|
|(360-400, 120-170)|a bathtub, bottom out, as a patch. **S3** Its two taps are still there: COLD and COLD|
|(404-470, 96-140)|the rowing boat, keel toward us, bolted on as a patch, name GONE FISHING|
|(476-516, 104-184)|a door with 9A and a wreath from some Christmas|
|(306-516, 100-156)|fourteen leaks with enamel numbers; no. 9 has been given a name in pencil: RUDY|
|(420-504, 160-184)|**S4** leaks 3, 4, 5 and 6 fall into four buckets of four sizes. What they play is the first bar of *Walk Me West*|
|(552-600, 170-200)|the car's west end: in the last window, on the inside sill, sits a crab and looks out|
|(620-690, 150-162)|CITY MAIL No. 1, gold; under it two old water lines, one level, one as crooked as the car: she has gone down in two goes|
|(664-692, 166-176)|a brass slot LATE LETTERS|
|(700-760, 128-196)|the open door: yellow lamp, shelves, twelve sacks, a stool, a cap on a nail; the water inside ends one hand below the lowest sack|
|(790, 140-160)|**S5** a rope from the car's brake wheel to a cleat of the deck, tied by somebody who did not trust the first knot: there are seven|
|(850-930, 104-150)|the stern stands high; the red tail lamp is on, dry, proud|
|(900, 20-50)|**S6** a round deck glass in the vault, daylight behind it: two orange feet paddle across. The duck's shadow crosses the deck a second later|
|(960-1190, 172-204)|labels in red pencil: the oldest BRAKES, NONE. THEREFORE HERE. A tandem: BOTH WALKED HOME. A unicycle: HALF A BICYCLE. **S7** The newest is still dripping|
|(1012-1148, 96-150)|her window: teapot, telescope, three cactus pots painted red, amber and green; from `lit` on the green one is in bloom|
|(1020-1060, 150-166)|geraniums in a sardine crate|
|(1130-1160, 150-170)|a clothesline with one yellow sock|
|(1078, 74-84)|plate on the cabin: SIGNAL BOX. THE BELL IS FOR YOU.|
|(1190, 128-168)|a diver's helmet as a flower pot, the flower looks out of the front glass|
|(1236-1300, 104-140)|above the water: tiles, a dry poster A DAY AT THE SHORE, 15 CENTS|
|(1340-1400, 176-214)|the ticket window under water, NO FISHING FROM THIS WINDOW, behind it the fish, who looks as if you had pushed in|
|(1440-1480, 198-224)|**S8** the timetable under water, readable: DELAYS DUE TO WEATHER.|
|(1420, 216-230)|a bench under water with an umbrella somebody has left|
|(1504-1522, 100-186)|high-water marks: 1941, 1955, 1962, 1977, 1986 with initials. **S9** The lowest: 1939, HIGH ENOUGH.|
|(1550, 150)|the door's wheel hangs a life belt: LINE 4|
|water behind, y 200-226|**S10** a shoe drifts by from east to west. Seventy seconds later the other one|
|(620, 338-360)|a pike the length of an arm stands in the front water and does not move|
|deck|one plank in twenty is new, one is a shop sign laid face down, its letters shine through: HSIF|

**Moves.** Ripples of light on wall and vault (`deep.ripples`, strips of 240 x 40 u, four at a time); the water line on the barrels goes up and down by 2 u and the ropes swing with it, the deck itself never moves because people stand on it; bubbles from the ticket window every 6 s; the wake of file 3 is a strip of foam 74 u wide along y 290-328.

**Signal.** Ropes along both edges (y 232, y 330) are cream. The engine lays one of three strips over them, `rope_red`, `rope_amber`, `rope_green`, 1600 x 8 u, additive, and colors the discs of light in the water at a quarter strength. Amber blinks twice a second, red stands, so that one can read them without color. On red the ripples stand still for the 80 ticks: the whole room holds its breath.

**States**

|State|Condition|What changes, exactly|
|-|-|-|
|`lit`|`sx_canal_open`|region 960-1490, 60-232: cabin window yellow with a shadow that pours tea, cactus in bloom, chandelier over the ticket hall lit, four more lamps under water at x 1294, 1356, 1444, 1212|
|`mail_out`|`ah:found>=4095`, all twelve bits|region 696-764, 126-198: shelves empty and wiped, the lamp still on, the cap gone from its nail|
|`day`|`sx_day`|nine paper boats with candles, `drift` in both waters, each with a word on its sail from the harbor's list of ships: GULL ROCK, LITTLE MAY, HOME|

**Floor and front.** Gray planks along the picture, seams every 14 u, contrast 6 %, a wet shine along the edges only. In front: mooring posts x 240, 700, 1160 with two turns of rope (y 326-388), a barrel's belly x 940-980, the front water with a lamp under it at x 1180 that lights the deck's planks from below through the seams.

**Kit.** `deep.below`, `deep.ripples`, `live_water`, `pontoon`, `flood_marks`, `rowboat`, `fish_`, `bore.ring`, the car from `subway.outside` with another body color plate, `ladder`, `lantern`.

**Cheap if** water is a blue gradient; if anything above the water is brighter than the lamps below it (only the car's door and the signal are allowed to compete); if ripples run faster than breathing; if the tilt of the car is less than one can see at a glance.

### 6.5 `sx_kettle` Kettle Street, lower level (1440)

**The picture.** A stage. Left and right white walls stand forward; between them, 750 u long, a whole train stands in brown paper with string and a bow, on the FAR track. In front of it an empty track, polished; above it the name of the street in cobalt, as tall as a man. There is no dark corner and not one speck. The only dirt in this room is the player.

**Two tracks.** The paper train stands on the far one, foot y 180, so all its heights are 34 u less than in file 3 and every x stays. The near one, y 183-214, is free: here Number 9 comes in on Opening Day (file 4, 7.3), x 454-934, y 90-205.

|x|y|What|
|-|-|-|
|0-140|100-214|mouth x 8-88, tube x 128|
|150-280|96-214|private stair behind an iron gate x 186-242, PRIVATE. A. CRANE. 41 STEPS. y 120-134; door `hatch` x 214|
|290-430|40-214|front wall: bench A x 296-356, mirror x 372-412, y 118-176, bucket stand x 416-430|
|430-1180|78-180|the train, two cars x 430-800 and 810-1180; bow x 436-500, y 92-150; labels DO NOT OPEN UNTIL SEPTEMBER 2 x 560, 860, 1120, y 112-134; torn corner x 1076-1104, y 114-142; prop `paper` x 1090|
|554-866|20-68|KETTLE STREET, cobalt mosaic|
|540, 760, 1010|-28-166|speaking pipes, brass horn y 148-166, plates No. 41, No. 39, No. 37 y 132-144; props `pipe41`, `pipe39`, `pipe37`|
|948-998|180-214|bench B, its back to the track|
|1192|116-144|the platform clock, two faces, on a bracket|
|1204-1340|60-214|ticket hall: turnstiles x 1212 and 1328, paper band TO BE OPENED BY THE MAYOR y 176-184; oak window x 1236-1304, y 148-206|
|1350-1440|96-214|white iron door, mirror kick plate; arrival x 1396; mat WIPE YOUR FEET (1360, 236)|
|on the floor||fire buckets (420, 238), (660, 326), (900, 238), (1130, 322)|

**Details**

|At|What|
|-|-|
|(24-72, 120-200)|even the tunnel is tiled for the first ten meters|
|(128, 88-208)|the tube shines so that one sees oneself in it, long and thin|
|(168-262, 120-134)|**S1** PRIVATE. A. CRANE.: the A has been polished so often that only its shadow is left|
|(186-242, 138-214)|behind the gate nine of the 41 steps. **S2** On the seventh lies a child's glass marble. Nobody has picked it up, and around it it is dusted|
|(296-356, 176-190)|bench A with a card: DRY.|
|(306-340, 150-172)|**S3** a pyramid of empty polish tins, the top one open and half full|
|(372-412, 118-176)|the mirror, on its frame: YOU LOOK FINE. MIND THE FLOOR.|
|(416-430, 150-214)|brushes by size, seven of them, the smallest a toothbrush|
|(300-356, 104-116)|a glass case with seven pairs of white gloves, MON to SUN|
|(436-500, 92-150)|the bow: satin, 58 u, its ends reach the track, one end ironed flatter than the other|
|train, whole length|paper sags between the roof ribs, creases at every corner, fourteen loops of string, every knot sealed with red wax; windows and doors show through as soft rectangles|
|(610, 112-128)|**S4** behind one window under the paper a lamp is on. It has been on since 1939: "still drawing current"|
|(700, 140)|an ear-high round wear in the paper: somebody has listened whether it is well in there|
|(1076-1104, 114-142)|the torn corner: cream, a stripe of sea blue, tape in a cross, a card SORRY|
|(1150-1174, 148-164)|**S5** on the last corner a three cent stamp, postmarked, and in blue pencil: TOO LONG. RETURNED.|
|(554-866, 20-68)|every stone in place, and a single gold one over the second T, where none belongs|
|(540, 148-166)|**S6** only the horn of No. 41 is worn at the rim, and under it stands a footstool with a cushion: somebody listens to the program every night, sitting. (On Opening Day, `ah:day==3`, it is put away: here the train's door opens)|
|(760, 160)|the horn of No. 39 has a wad of cotton on a string, in case the singing gets too much|
|(948-998, 170-190)|bench B still has its price tag: $4. DO NOT SIT YET.|
|(1020-1050, 206-214)|white letters on the edge: MIND THE GAP. IT HAS BEEN CLEANED.|
|(1192, 130)|**S7** the clock is right: it shows the time of the device the game runs on (two hands as things, `Time.get_time_dict_from_system()`). It has no second hand: Miss Crisp does not care for hurry|
|(1212, 150)|a brass box CORRECT CHANGE, empty, with a thank-you note|
|(1244-1296, 152-176)|the ticket window: a pile of tickets squared with a ruler, a pen on a chain, on a velvet cushion the scissors for the mayor's ribbon|
|(1270, 180-206)|four oak drawers: WET, DRY, VERY DRY. **S8** The fourth says MONDAY|
|(1318-1336, 128-148)|**S9** under a glass dome on a small shelf lies one brown leaf. The plate: FOUND 1971.|
|(1344, 158)|**S10** one tile in four thousand is set upside down. Beside it, on the grout, a pencil cross and a date for every year it was allowed to stay|
|(1360, 236)|the mat WIPE YOUR FEET, and in front of it a smaller mat: AND THIS ONE.|
|(1366-1424, 186-210)|in the kick plate of the door one sees one's shoes|
|(1396, 100-112)|over the door, for those who leave: THANK YOU FOR NOT TOUCHING ANYTHING.|
|ceiling|cream, coffered, a hook for every globe and one hook too many, with a cap on it|

**Moves.** The clock; the lamp behind the paper flickers once a minute; the ribbon ends stir when a train passes far away; a feather duster on the cleaning cart in front turns in the draft; from the pipes the sound of the houses. More would be too much: here nothing moves without permission.

**Footprints and stains** are things: `print` 10 x 5 u, left and right, dull gray, alpha .5 to 0 in 20 s; `stain` 30 x 10; `puddle` 46 x 15.

**States**

|State|Condition|Region|What changes, exactly|
|-|-|-|-|
|`lit`|`sx_kettle_open`|540-880, 10-84 and 1244-1296, 144-170|seven small globes under the name, y 70-78, x 570 to 852 every 47 u, light it from below; a bunch of paper flowers in the ticket window|
|`one_stain`|`sx_kettle_open`|762-798, 294-306|the stain at (780, 300), with a thin frame of chalk around it and nothing else|
|`open1`|`sx_day`|990-1180, 70-214|the last 180 u are unwrapped: cream above, sea blue below, a gold line, LINE 4 and THE SEA in raised letters, clean windows, two faces in them. A plank with a rope rail over the near track, x 1060-1120. Bench B is sat on. Folded paper x 1010-1052, 12 u high, on it a ball of string with a label: STRING, LONG.|
|`open2`|`sx_day & lamps>=75`|640-1180, 70-214|the wrapping ends at x 640; five faces; the pile is 24 u high|
|`open3`|`sx_day & lamps>=100`|430-1180, 70-214|no paper left; nine faces; the bow stays on the nose. The lamp behind the window of S4 burns, and beside it sits Miss Crisp with a cup, for the first time without gloves|

**Floor and front.** Squares of 56 u, cream and pearl, difference 4 %; the floor mirrors at 22 %: globes as long soft streaks and the parcel as a warm brown band down to y 250 are painted; the figures are mirrored by the engine (META `reflect`, x 0-1440, y 214-344, alpha .22). In front: a cleaning cart x 1000-1056, y 340-388, bottles and the duster; a brass post with a velvet rope x 250-330, y 344-388.

**Kit.** `parcel.train`, `subway.outside`, `glaze`, `ul_mosaic`, `globe`, `ticket`, `turnstiles`, `stairs`, `bore.ring` tiled, floor with roughness .12 and a reflection pass.

**Cheap if** the paper is one flat brown; if the globes burn out the wall; if the room looks like a bathroom (oak, brass, paper and cobalt are what keeps it from that); if the floor's mirror is sharper than what it mirrors.

### 6.6 `sx_sea` Lamplight Pier, the platform (1920)

This room is three pictures and the way from one to the next. It is the end of everything that was dug, written, saved up and waited for, and it gets the most work.

**Picture 1, shut.** A hall as dark as a ship at night. Seven rounds of iron in brass rings, each wider than two men are tall, can only be guessed: the brass catches a little light. Far left stands one warm room of glass with a whole life in it, folded. In the middle a bent shutter lets one hand of green light in, and under it stands a saucer.

**Picture 2, the opening.** The shutters go up one after the other and every one lays a disc of green gold on the floor. Number 9 stands between us and two of the windows, with her long side to us, and **the sea shines through the train**: in at the far windows, past the heads of the guests, out at the near ones, five bars of light over the platform.

**Picture 3, for ever.** Seven windows full of evening water, the shell lamps lit, the colored lamps of the big wheel far above, broken into pieces by the waves.

**How the hall is built.** From front to back: platform (walk y 218-344); its edge at y 214; the track, y 183-214, dark, two rails, the far one visible at y 208; the window wall, foot y 183; behind it the sea. Between the pilasters a barrel vault of petrol tiles, over it a frieze y 24-44 of waves and gulls in relief, unlit.

|x|y|What|
|-|-|-|
|0-140|100-214|mouth x 8-88 with a buffer and a red lamp (after `sx_day` no buffer: the Loop begins here); tube x 128|
|150-270|96-214|stairs, brass handrail, way out x 200|
|280-446|92-212|the stationmaster's office, a box of glass; telephone hatch x 440, y 140-170; prop `seaphone`; on its roof the board FIRST TRAIN: DELAYED x 284-442, y 78-92; slave clock (362, 60)|
|460-1696|20-214|track hall. A moving train is cut off at x 466 and x 1696: there stand the office wall and the pilaster of the arch|
|520, 680, 840, 1000, 1160, 1320, 1480|49-183|windows 7 to 1, 140 u across, center y 116; twelve bolts; number plates y 186-192, 14 u, dull|
|600, 760, 920, 1080, 1240, 1400, 1560|20-183|pilasters 18 u wide, shell lamps y 126-140|
|1000|8-52|station clock with a second hand|
|962-986|150-206|the gong on its stand; its man stands at x 1000|
|1080|160-214|brass lever SHUTTERS. ALL.; a lamp hangs over it (1096, 96)|
|1174-1654|90-205|Number 9 when she is in; first door x 1240, her second door behind the booth|
|1570-1616|112-216|ticket window No. 1, a round oak booth|
|1630-1690|176-216|the bench, rope, cushion, RESERVED. MISS G. CRANE. y 176-184; prop `bench_g` x 1660|
|1700-1840|92-214|arrival arch, center x 1770, black; LAMPLIGHT PIER in white enamel over it, y 66-84|
|1850-1920|96-214|iron door; arrival x 1880|
|jobs of the timetable||trolley x 1500, tea urn x 620, shutter crank x 1160 (wheel on a post, y 168-206), four pairs of painted soles x 1280-1360, y 240, switchboard x 840 (post, y 164-206), gong x 1000|

**The office**, x 280-446, a picture in the picture. Every pane 40 u wide, lamp (330, 160).

|At|What|
|-|-|
|(292-350, 104-150)|forty-nine calendars, seven by seven, every day crossed off, not one cross crooked|
|(296-346, 168-212)|desk: ink, a ruler, a ledger, the second drawer a finger open, in it an envelope and signal wire|
|(330, 160)|the green shade lamp|
|(352-410, 184-212)|camp bed made like an envelope; under it, tied up, forty-nine bundles of paper|
|(356-376, 112-140)|**S1** two cups on hooks. One is worn. The other has a paper napkin in it, a card on a thread: VISITOR.|
|(384-404, 108-146)|a mirror, a comb, a clothes brush; a drawing pinned beside it: how a tie is tied|
|(412-432, 150-176)|gas ring and kettle, always just before the boil|
|(414-436, 112-140)|flags: red, green, green rolled for the holiday|
|(284-442, 78-92)|FIRST TRAIN: DELAYED. **S2** The D has been repainted so often that it stands out as thick as a finger|
|(290-324, 152-160)|a small board WEATHER TODAY: NONE. From `sx_day`: WEATHER TODAY: SEA.|

**Details, picture 1**

|At|What|
|-|-|
|(20-70, 150-214)|the buffer, its leather patched; nobody has ever touched it|
|(160-262, 196-212)|rubber boots in a row by size, nine pairs. **S3** The last pair is a child's, and in it, rolled, a pair of socks|
|(160-262, 130-190)|the handrail shines on one side only: he goes up on the right to look whether somebody is coming, and comes down on the same side|
|(270, 120-140)|enamel WAY OUT. THE STAIRS ARE THE RIGHT LENGTH, WE COUNTED.|
|(520-1480, 49-183)|shutters of five slats, gray paint, each with its number in white, 20 u, half in the dark|
|(680, 132-146)|**S4** shutter 6 has a clean oval at the height of an ear|
|(840, 170-180)|on the ring of window 5 stands a cloth, folded|
|(908-932, 142-178)|on the pilaster two squeegees on hooks: INSIDE, worn to the wood. **S5** OUTSIDE, still in its paper|
|(1000, 150-183)|shutter 4 is bent, its lowest slat stands off by a hand: a thread of green light, in which dust floats like plankton|
|(1000, 206-214)|the saucer under it, licked clean. **S6** On the platform's edge in chalk: FISH, and forty small ticks, each at the same height|
|(1000, 30)|the clock: white face, a red second hand, its ticks can be heard three meters away|
|(1080, 150-158)|a label on the lever: NOT YET.|
|(1240, 146-168)|on the pilaster a life belt LINE 4, dry since it was painted|
|(1222-1258, 214-218)|brass letters in the platform's edge where her first door will be: 1st DOOR. They have been polished every week|
|(1320, 180)|the ring of window 2 has thirteen bolts; one was left over|
|(1400, 126-140)|one of the seven shells is a real one|
|(1574-1612, 130-170)|ticket window: a roll of tickets on a spike. **S7** The first one one can see is No. 2|
|(1576-1610, 184-200)|under the counter a second counter, lower, with a cushion: for elbows of twelve years|
|(1630-1690, 160-214)|the bench; the cushion has a dent, in the nap of the velvet one sees the last stroke of the brush. **S8** Before it stands a footstool: he was told that a child would come, not how tall|
|(1700-1840, 64-90)|LAMPLIGHT PIER; one shell too many as an accent on the I|
|(1770, 120-214)|two rails out of the black arch, cobwebs none, a strip of white cloth tied across them to be torn by the first train|
|(1846, 130-170)|a rolled red carpet on the wall, tag 12 FT, ASK MR. DAY|
|(1885, 104)|over the iron door, for those who come in: PLEASE DO NOT MENTION THE TIME.|
|vault|a crack mended with brass staples, 41 of them, from window 4 to the arch|

**Behind the glass.** Three layers in the wall's holes: `sea_a` (parallax .82: brightness from above, shafts, bottom, the far piles), `sea_b` (.93: near piles, kelp, everything in the table), and on the same two parallaxes the living things as sprites. Three hours of it: `day` green, `gold`, `night`. Density 2, 1920 x 150 u.

|Window, x|In it|Day and gold|`night`|
|-|-|-|-|
|7, 520 (`P.win1`)|the piles of the pier|old paint in four layers: green, red, white, and at the very bottom the blue of the first year; somebody has painted even here. Mussels like a sleeve|a string of small bulbs reflected, upside down|
|6, 680 (`P.win4`)|kelp|the eel goes by from right to left. It takes nine seconds and one never sees the head|two eyes, far apart|
|5, 840 (`P.win3`)|the surface from below|twelve lamps in a row, twelve soft rounds, exactly even|the same twelve, golden, each with a trembling tail|
|4, 1000 (`P.win2`)|the fish of the saucer|a gray one, wide as a tray, mouth corners down; he stands in the middle and looks at whoever stands before him. He follows with his eyes|he sleeps, and he sleeps in the exact middle|
|3, 1160 (`P.win5`)|the surface|the keel of a rowing boat, one oar, and beside it a round shadow with a brim: somebody bends over and looks down|the keel at its rope, empty; a lantern's light on the water|
|2, 1320|open water|a school of forty fish that turns together, the lights of the wheel as colored coins|the wheel, whole, broken in pieces, turning|
|1, 1480|the bottom|**S9** on the sand stands a street lamp, upright, dark, small fish live in its lantern|the lamp. At a hundred lamps (`lamps>=100`) it burns|

Living things (sprites on the layers' parallax, `K.sprite` `drift`): 2 schools (strip 120 x 60, 8 frames, the turn in frames 5 to 8), 3 single fish in two sizes, 1 jellyfish, the eel (strip 260 x 30, 6 frames), the gray fish (sway 1 u, look strip of 5 positions), 2 ribbons of bubbles, the keel (sway).

**How the shutters are made.** `vis.rise` moves layers, not sprites (`core/room_visuals.gd` 493). So every shutter is a small LAYER of its own, 148 x 142 u, parallax .9995, between `sea_b` and `base`: `shutter1` at x 1406, `shutter2` 1246, `shutter3` 1086, `shutter4` 926, `shutter5` 766, `shutter6` 606, `shutter7` 446, all y 45. The wall has seven holes with alpha 0. Raised by 140 u a shutter disappears behind the wall. No. 4 is its own picture.

**Light on the platform.** Seven patches `sun7` to `sun1`, region center -96 to +126, y 22 to 322: the inside of the ring turns gold, two pilasters get an edge of light, the rails flash, and on the floor lies a disc, center 34 u east of the window, y 268, 156 x 48 u, leaning east because the sun stands low in the west; in it the shadow of the window's cross bolt and slow ripples (`deep.ripples`, 3 frames per second). Each patch is painted with all earlier ones lit (order 3, 5, 6, 7, 4, then 2, 1) and faded in by `show_state` while its shutter rises.

**The train.** `subway.shell(K, 1174, 'far')` and `(..., 'near')`: two pictures, 480 x 118 u, y 88-206, windows cut out. Between them sit and stand the guests as figures (feet y 186, seats y 176). The windows of the far wall are built 22 u lower than they really are: seen from 18 degrees above, the far windows stand 22 u higher in the picture than the near ones, and through the near ones one would look at paneling instead of the sea. Nobody will measure it, everybody will see it. The middle window (x 1414, `P.win6`) is shut during the hour, and a mirror: in it, 56 x 22 u, the whole platform with everybody on it (thing `mirror_win`, only on `ah:day==5`). At the opening and at the good-bye it is clear like the other four. The `near` picture has a third part below, y 214-268, additive: five bars of light, each 44 x 50 u, leaning east, which move with the train. A red tail lamp at x 1650, y 170.

**The opening, tick by tick** (scene `ah_open5`, file 4, 7.5; it starts from mood base):

|Tick|What the picture does|
|-|-|
|0|black, but for the lamp over Arthur (1096, 96) and the five yellow windows of the train. Lightmap at a third|
|60|one step. Arthur pulls the lever; deep down something rolls|
|105|shutters 1 and 2 rise behind the train, 45 ticks. Two crescents of green light appear over her roof, y 49-90; the five windows change from lamp yellow to sea green; the bar of the open door falls over Miss Crane's shoes. Rims in the shader turn from the lamp to the wall|
|140, 175, 210, 245|windows 3, 5, 6, 7, always away from her; the camera goes with them to x 760|
|250-330|the camera comes back to x 1130, and in passing one sees the whole row burn. Now Arthur, shutter 4 and the train's door are in one picture|
|330|no. 4 starts, screams, and stops halfway. The light on the floor is half a disc|
|390|it goes up. In the exact middle of the glass stands the gray fish|
|390-870|nothing. All forty fish of window 2 turn once, at 600. Pip's "Whoa." is the only text. Ambient `#a8c8a8`, bloom .75; the vault shows its color for the first time: it was never black, it is green|

**The hour.** With every window she has seen, `sea_gold` comes in over `sea_day` by one sixth (`mix`, 14.1, 240 ticks), and the seven discs with it. After the sixth the hall is gold.

**The good-bye, tick by tick** (scene `ah_open6`, file 4, 7.6; the camera stands still at center x 1414 and shows x 1174-1654, exactly the car):

|Tick|Train|What one sees|
|-|-|-|
|210|0|she sits on the far side, a dark back against the gold of window 2|
|420-560|0|she walks through the car; in each window she becomes a shadow, in each gap a face|
|560|0|last window, x 1528: she sits on our side, gold behind her hair|
|630|starts: 6 u a second, 22.5 u a second faster every second|Arthur (1270, 232) lifts the flag; the five bars of light begin to walk over the platform and over his boots|
|720|34 u|her window at x 1494; the hand goes up|
|900|255 u|her window at x 1273: exactly before Arthur, and there she waves|
|900-980|255-418 u|her tail passes x 1399 and window 1 is free: `sun1` comes in, 30 ticks; at 974 it passes x 1250: window 2, `sun2`. **The train leaves, and the platform gets brighter, not darker**|
|1020|514 u|the red tail lamp has left the picture; its red runs along the platform's edge for another 60 ticks|
|1020-1110|gone|two whole discs of light on the floor; at the edge of the left beam, half in it, stands Arthur, small, the flag down|

**Picture 3, mood `open`** (from the card on; also under `ah_cap`): sea `night`, shell lamps at full, the clock lit from inside. What has changed: the board reads FIRST TRAIN: ARRIVED, the last word in fresh paint; WEATHER TODAY: SEA.; no rope at the bench, a paper flower on the cushion; three pairs of boots are missing; the footstool stands at window 4, a child has stood on it, two prints; the saucer has become a plate, and on it lies a corner of pie; the strip of white cloth hangs in two halves at the arch; the label at the lever says YES.; **S10** the second cup in the office stands washed on the rack; OUTSIDE has been unwrapped, and wet boot prints lead up the stairs; on the rails lies a hat. Discs on the floor: blue green with a warm edge.

|State|Condition|What changes, exactly|
|-|-|-|
|`both_ways`|`ah:reply>=2`|region 1566-1620, 112-176: new sign on the booth, still smelling of paint: BOTH WAYS.|
|`lamp_deep`|`lamps>=100`|layer `sea_b`, x 1450-1510: the street lamp on the sea floor burns|

**Moves, picture 1:** second hand, kettle, the green thread, once in 25 s a shadow behind the gap; nothing else. **Picture 3:** water, fish, wheel, kettle, a paper garland, the red lamp.

**Floor and front.** Large dark slabs of 80 u, joints 4 %, wet shine under the windows only; a yellow line on the platform's edge, y 216, freshly painted every year. In front: a baggage cart x 700-770, y 346-388, two pillars of the platform roof x 480 and x 1720, 26 u wide, a hanging sign edge at x 1380, y -28 to -4. In the finale (`ah:day>=5`) the baggage cart is hidden.

**Kit.** `deep.window`, `deep.shutter`, `deep.sea`, `deep.ripples`, `subway.shell`, `portal`, `tube`, `stairs`, `ticket`, `bench`, `clock`, `water.fish_`, `water.rowboat`, `pier.piles`, `life.alive`, `K.sprite`.

**Cheap if** the sea is a blue wallpaper: it needs its light from above, a floor, distance and dirt in the water. If the seven shutters are seven copies without wear. If in the good-bye anything blinks, sparkles or zooms: nothing does. If the crescents over the train's roof are missing: they tell what is behind her before anyone says it. If the shut hall is simply black: brass edges at 30 % must show all seven rounds in the first second.

### 6.7 `bw_bigtop` The Big Top (1280)

**The picture.** A red ring under a cone of red and cream canvas. All lanes of the canvas run to one point above the picture, all heads look at one point in the middle of it: whoever stands on the star stands where every line of the room ends. A hundred and twenty people, a sky of bulbs, and through one gap in the east the night and the sea, so that one never forgets that this is a tent on a beach.

**Two pictures.** `house`: work light, warm, a little too honest, one sees patches, ropes, a thermos. `show`: the same place has disappeared; there is only a ring of light, a dark sea of heads with gold edges, and two crossed colors.

|x|y|What|
|-|-|-|
|0-56|96-214|canvas wall, trunk NOT THE ELEPHANT'S x 12-48, y 176-214, look x 30|
|60-316|96-212|west tiers, rows A to E, on the lowest riser ROW F. BRING A CUSHION.|
|318-342|-28-214|west king pole, spiral of red and cream; Benny's stool and bucket x 330|
|346-548|116-212|bandstand, floor y 150; piano x 372-432; bass x 470; riser x 492-546, y 118-160 with the drums, stool x 519; front board THE HIGH WATERS. REQUESTS: WALTZES ONLY. y 164-196|
|556-724|92-214|curtain, gap x 640; STRAND'S in bulbs y 74-90, over it a gilded walrus with a bow tie y 40-72|
|736-904|126-212|podium of 1620 AM: desk y 150-168, Tess x 790, telephones x 764 and x 818, ON AIR x 756, y 128-138, empty chair x 850; front board LIVE. ON THE AIR AND OFF IT.|
|938-962|-28-214|east king pole, card THE NET IS IN THE WASH; main switch x 966, y 140-168; broom|
|964-1060|96-212|east tiers, rows A to E|
|1064-1186|96-204|program board, eight posters 27 x 42 in two rows, chalk lines below; look x 1124|
|1196-1280|60-214|entrance flaps, EXIT. ALSO ENTRANCE.; spawn x 1090|
|344-936|218-344|the ring: star (640, 281), 60 x 25 u, cream in the sawdust|
|320-960|206-218 and 346-358|curb, 44 blocks, red and cream, a gold star on each; gaps of 60 u at x 320 and x 960|

**Canvas** (`bigtop.canvas`): 26 lanes from y 96 up to (640, -60), every lane a slightly different red, seams with double stitches, the folds sag between the ropes, brighter toward the crown. The wall below y 96 hangs straight. Trapeze platforms x 360 and x 920, y 36, bars x 480 and x 800, y 64.

**The seats.** This is the signature of the room: no two rows are alike. The city has brought its own chairs.

|Row|Heads at y|x|West tiers|East tiers|
|-|-|-|-|-|
|A|184|60-316 / 964-1060|green park benches from Meridian Plaza|striped deck chairs|
|B|164|60-294 / 964-1060|red stools from Dot's counter|gym benches from the rec center|
|C|144|60-272 / 972-1060|burgundy plush from the ORPHEUM, with number plates|planks on oil drums, YARD 6|
|D|124|60-214 / 984-1060|fish crates with cushions|bollards with life vests|
|E|104|60-184 / 996-1060|rattan bench of Number 9|one church pew, nobody knows whose|

**Who sits there** (`cast`; everybody else is `towna` to `townd` in 16 dresses, 46 in the west, 25 in the east, no dress twice within 60 u):

|Seat|Who|
|-|-|
|A, x 62 and 84|Biscuit with a paper crown, on a seat of his own; Mrs. Alvarez, who has bought him a ticket|
|A, x 128|Officer Price, off duty, peanuts; the shells lie in a heap under the man beside him|
|A, x 286 and 308|Dot with the thermos; Pip, standing on the bench, flag GO NICO, the N backwards|
|B, x 84|**S1** a boy looks through his binoculars the wrong way round and is content|
|B, x 106 and 128|**S2** a man in a Dog's jacket and a man in a Saint's jacket have one bag of popcorn. Both hands are in it|
|B, x 262|Otis in his motorman's cap|
|C, x 82 to 192|six people who keep still; from `sx_day` six white caps are laid over them (strip `caps_w`, 132 x 30, the same frames), and they are six inspectors, all in the same position|
|C, x 214 and 236|Odette with a notebook; Mr. Tuck, bolt upright, umbrella between his knees|
|D, x 84 and 106|Eli and Mara on one coat, one half of it each|
|D, x 196|Otto's mother, knitting something with two left sleeves|
|E, x 128 and 150|**S3** a lady with a very large hat; the man behind her has cut a hole into his program and looks through the brim|
|east A, x 980|Sal, a fish slice in his breast pocket; x 1024 Gus and his brother under one hat|
|east B, x 1002|Hank in his good shirt, asleep, applauding anyway|
|east C, x 1040|Rosa and both Hollises, four hands on one bag of taffy|
|east D, x 1018|Kiki draws all this|

**Details**

|At|What|
|-|-|
|(12-48, 176-214)|the trunk; somebody has underlined NOT. **S4** Out of its keyhole hangs a straw of hay, and a trail of peanut shells leads from it to the west tiers|
|(300, 200)|a card ROW F. BRING A CUSHION. Four people have, one has brought a cat|
|(330, 188-214)|stool, bucket, sponge, a towel with BENNY'S LADDER on it|
|(326, 96-150)|eleven notches in the west pole, one for every time Birdie has lifted it to sweep under it|
|(372-432, 116-176)|Walter's upright: a glass of milk, a page held by a clothespin, brass handles on both sides, worn|
|(470, 104-200)|the double bass wears a hat on its scroll; its player is late, a card on the strings: BACK AT EVENING 3|
|(492-546, 118-160)|**S5** the drums under a cloth. Everything on this stand is a little dusty. The cloth is ironed|
|(505-533, 150-160)|under its hem on the skin of the bass drum: R. N. + F. S.|
|(556-724, 40-90)|the walrus has one tusk of gold and one of cork|
|(640, 210)|at the curtain's gap the boards are worn into two hollows, one bigger than the other|
|(764, 146) and (818, 146)|two telephones, black and red; on the red one a strip of tape: MOTHER|
|(850, 150-196)|the empty chair, on it a cushion with an H|
|(780-800, 158)|index cards, a glass, a pencil with teeth marks|
|(905-936, 100-146)|**S6** between podium and pole a patch in the canvas: a blue work shirt, sewn in whole, and in its breast pocket there still is a pencil|
|(250, 28), (410, 12), (560, -4), (700, 10), (860, 30), (1010, 44), (1150, 36)|the other seven patches of file 2: awning, noodle curtain, pink leatherette, tarpaulin with a 6, burgundy with brass buttons, a mole's blanket, a signal flag|
|(604, 6)|**S7** a hole the size of a hand in the canvas has not been mended. There is a star in it, and it is a real one|
|(800, 60)|a gull sits on the trapeze bar and does not see why it should leave|
|(360, 24-40)|on the platform a bucket and a sandwich; Jett's name in chalk, spelled with three t's|
|(950, 120-140)|the card THE NET IS IN THE WASH.|
|(1210-1236, 110-150)|**S8** through the flaps one sees it: the net on a clothesline on the beach, with forty clothespins|
|(966, 140-168)|the switch, big as a pump handle: ON and SHHH|
|(1064-1186, 96-204)|posters painted by Birdie, spelling her own: OTTO THE IMOVABLE; chalk scores under them|
|(1100, 206-212)|an old woman's handbag, minded by nobody, for eight evenings|
|(1196-1280, 60-214)|outside: the beach, the moon's path, the piles of the pier, a queue of three; a hand-painted sign WE START WHEN YOU SIT|
|(1190-1200, 150-170)|a fire bucket: SAND. NOT A SANDPIT.; in it a small castle|
|curb, block at x 452|**S9** one of the 44 stars is upside down. It is the block Little Ed has painted|
|(640, 281)|the star; its paint is worn in the middle, by one pair of small feet over fifty years|
|sawdust|raked in rings around the star; every fight leaves it untidy, the next evening it is raked again|
|(410, 356) and (850, 350)|two balloons in the front row, one tied to a shoe|
|front row, x 700|**S10** one of the fourteen dark heads leans on the shoulder of the next one and sleeps, at every volume|

**`house` and `show`, line by line**

|Thing|`house`|`show`|
|-|-|-|
|light|two bare bulbs on cables (500, 40), (780, 40), every seat can be seen|only the ring, from above, its edge exactly on the curb; tiers at a third|
|canvas|red and cream, patches, seams|aubergine, only the lanes over the ring glow|
|people|colors, coats, hats|dark violet shapes with a gold edge toward the ring. **No head brighter than 45 %, no color stronger than 40 %**: fighters must win against them|
|cones|none|two, crossing at (640, 60), pink and blue, alpha .10, dust in them; they sway by 4 degrees in 9 s|
|sawdust|dull ochre|gold, darker toward the curb|
|curtain|half open, one sees a ladder and a broom behind it|closed, folds lit from below|
|STRAND'S|three bulbs dead|all burn, blink in two halves|
|strings|those that burn, at half|at full, the strongest warmth of the picture after the ring|
|engine|`set_darkness(0)`|`set_darkness(.30)`, two follow lights radius 84: `#fff0d8` on Nico, the guest's color on the guest|

**Eight strings, eight colors of light.** From the crown (640, -40) down to feet at x 64, 200, 330, 470, 810, 950, 1080, 1230, y 62-88; 26 bulbs each, sag 20 u. String *n* is there from the first day, dark; with `lamp:bt_<n>a` it burns, every fourth bulb in the guest's color, and lays a warm fall of light on the canvas and people below it down to y 170. Eight see-through patches `string1..8` in both moods. The eighth lights up from its foot to the crown in three pieces, 30 ticks each, during the bow.

|Evening|1 Duke|2 Rhea and Lou|3 Otto|4 Jett|5 Ruth Kowal|6 Mae|7 Birdie|8 all|
|-|-|-|-|-|-|-|-|-|
|cone and follow light|`#ffe08a`|`#ff6a4a`|`#ff9a3c`|`#ff5ac0`|`#cfe6ff`|`#9fe8d8`|`#8ad8ff`|all, one after the other|

**The crowd is the second musician.** `bigtop.crowd` draws real figures of the game in rows, front rows cover back rows, and writes strips at density 2. Each mood has its own, in its own light: `house` only `sit` and `up`, `show` all three.

|Strip|Size, frames|How it moves|
|-|-|-|
|`crowd_w`|256 x 136 at (60, 76), 16 u higher than in file 2, because row E stands up too: `sit` 2, `clap` 4, `up` 4|every person has his own beat: 70 % clap on it, 30 % one frame late, two never clap (Tuck nods, Otto's mother knits). `up` is a wave from west to east: a row stands up over 12 ticks, not at once|
|`crowd_e`|96 x 136 at (964, 76), the same|its own cast, not a mirror: the last 96 u of the west hold Dot, Pip, Otis and Tuck, and they cannot sit twice|
|`crowd_far`|1280 x 40 at y 54, 2|two rows of heads, nearly black; every 9 s a flashbulb at another place|
|`front_heads`|580 x 24 at (350, 350), 3|fourteen backs of heads, black violet with a gold rim; at BRAVO four hats go up|
|`an_tess`|56 x 56 at (762, 112), listen 2, talk 4, laugh 2, `look` 2|headphones, one hand on the left cup when somebody calls; `look`: she looks at the ring and forgets to talk|
|`an_walter`|56 x 60 at (376, 112), 6|hands never stop; at a BRAVO he looks up once|
|`an_benny`|40 x 52 at (312, 166), 4|on the stool, towel, feet do the steps of whoever fights|
|`an_drummer`|52 x 44 at (494, 112), 4 (`ah_drum_on`)|out of the light: one sees brushes, two hands, a brown sleeve, no face|
|`curtain`|164 x 122 at (558, 92), 3|breath; bulges once 40 ticks before a guest comes|

At 8 and 9 bulbs dust falls from the tiers, the bulbs swing and the bass's hat jumps. At BRAVO paper snow falls for 240 ticks, only outside x 420-860.

**The company** (`bt_company`, 420 x 72 at (430, 168), 4: stand, bow, up, wave), hand in hand, hats on: Rhea x 448, Lou 484, Duke 528, Otto 578, Jett 622, Mae 662, Ruth Kowal 704, Little Ed 752, Birdie 802, Walter 838. In `bow` everybody bows differently: Otto's hat falls, Duke catches it.

**Floor and front.** Sawdust `#d9a45c`, fine, rings of the rake at 3 % contrast, calm enough for every warning. In front: the arc of the curb y 346-358, below all feet; fourteen heads; a corner of a canvas rope x 40-90 and a popcorn bag x 1120-1160, y 352-388. Nothing in front between x 380 and x 900 is higher than y 350.

**Kit.** `bigtop.canvas`, `tiers`, `crowd`, `fair.bulb_row`, `fair.gilt`, `fair.popcorn`, `pier.lamp_string`, `inside.piano`, `neon.searchlight`, `deep.ripples` (moon in the gap), `K.anim`, `K.glow` for STRAND'S and the switch.

**Cheap if** two neighbors clap like one; if the same face sits twice in a row; if the lanes are ruler-straight stripes; if the bulbs are dots without wire, sag and cap; if the crowd is as bright as the ring; if the canvas above is empty black: the crown must be seen glowing.

## 7. Old rooms: painted states

All places were measured with a ruler in the shipped pictures. A region is x0-x1, y0-y1. Everything here is a patch of the existing room file with `requires`; nothing of the base is repainted. Every condition names its gate (file 5, 3.4), or New Game+ shows these things on its first day; inside the seven rooms the gate is always open and is not named.

|Room, state|Condition|Region|What is painted, exactly|
|-|-|-|-|
|`ul_vault` `lift_up`|`gate:line`|8-158, 98-232|Arch 1 of the vault (opening x 23-148, crown y 100): the coal wagon is gone, two chocks remain. In its place the cage x 50-124, y 116-214, folding grate half open, warm lamp inside; dial ABOVE, BELOW y 104-114; enamel LINE 4. SEA EXTENSION. 1 TON OR 12 PASSENGERS x 26-48, y 120-150. Light through the grate in five bars on the floor to y 232. The board HARD HATS BELOW x 159-185 stays|
|`ul_vault` `phone`|`act4_done`|322-356, 142-194|brass telephone x 326-342, y 162-186, black cord, the card 6:15 hung on the tie plate (328-341, 145-159). Lamp (349, 166), `K.flicker` `blink` only while it rings|
|`int_records` `hatch`|`gate:line & sx_hatch`|408-476, 176-240|between shelf and counter: the lid x 424-456, y 206-234 stands up against the shelf's foot, a hole of darkness before it, warm light from below on the drawers behind; the suitcase of records x 460-474 beside it. Three frames for opening (`hatch_lid`, thing). The counter in front hides y 236-262|
|`int_records` `wed_photo`|`act4_done & ah:wed`|508-532, 62-88|the one empty gray frame (511-528, 66-85) holds the wedding photograph, a little darker than the others, still new|
|`int_records` things|see file 4, section 4|counter top|`bag_door` (118, 262), later `bag_hook` x 560, y 150-190 on the frame of the roof door; `feather` 10 x 3 on the counter x 362; `mic_plug` on the counter x 330; the cat on the amplifier x 330, y 184: cream, one ear gray, name tag STATIC|
|`int_rec` `sam_letter`|`act4_done & ah_letter_3`|beside NOBODY FIGHTS ALONE|a sheet 14 x 18 in a thin frame, 3 degrees crooked. On its lower edge a thumb print in chalk|
|`int_canteen` `first`|`act4_done & ah_letter_7`|62-94, 120-138|a slate on two hooks under the big window: FIRST. The chalk is fresh every day|
|`up_velvet` `stand_a`, `stand_b`|`act4_done & !ah_letter_8`; `act4_done & ah_letter_8`|960-984, 182-218|today there is no flower stand at No. 12. `stand_a`: one with three legs, a pot of violets, leaning by 5 degrees toward the step. `stand_b`: it stands straight, under one leg a folded letter|
|`ul_train` `sea_stop`|`gate:line & sx_day`|1176-1228, 126-146|route chart over the middle window of the third car (x 1200): behind KESSLER, MILL CUT, FOUNDRY, SHORE a fifth dot with a hand-painted THE SEA; one drop of blue has run down to y 146|
|`oq_kettle` `window_open`, in both moods|`act4_done & ah_letter_12`|980-1004, 68-98|left window over the shop: sash up, the lamp stands on the sill outside, curtain out by a hand; its glow 40 u, `.20`, `slow`|
|`oq_kettle` `abel_open`|`act4_done & ah_letter_4`|208-226, 66-104|the window at x 217 stands open, an empty hook in the frame where a paper flower hung|
|`oq_kettle` mood `evening`|`a4_evening & !act4_done`, or `gate:line & ah:day==1`, or `act4_done & ah:evening`|whole|the same files, two more conditions. `evening` is a new key in the story's book: set when the last letter is the only one in the bag, cleared when he leaves the street after it. So Kettle Street keeps its lamps on until the last letter is delivered|
|`oq_roof` `chair_bulb`|`act4_done & ah:roof`|326-358, 108-206|from the string of bulbs (y 112) one bulb hangs down on a long cord, (341, 164), exactly over the crate between the two lawn chairs; on the brick below T + N '86 (y 188-196) a second line in the same chalk: '88|
|`oq_roof` city lights|`gate:lamps`, every lit lamp|y 100-182|drawn by the engine: one point of 2 u with a halo of 8 u in the district's color. The roof looks toward the sea, so the map is mirrored: x = 640 - 0.62 * map x. Heights: Uptown y 100-140, Neon Mile 142-152, Ironworks 148-156, Canal 152-162, Floodgate 140-148, Underline 158-164 (cold, as light from grates), Old Quarter 166-180, Boardwalk 136-146, Big Top 144-152 (red, close together), Line 4 134-142, in the sea, green, blurred, in one line|
|`bw_under` `tent`|`gate:bigtop`|800-1014, 118-212|canvas gone pink, lit from inside, eight patches; ridge hidden by the beam (its lower edge is y 126). The two piles x 912-922 and x 985-995 stand in front of it and frame the entrance (door x 950); BIG TOP in twenty bulbs between them y 128-142; ticket stool x 1000-1014 with cigar box and card PAY WHAT IT WAS WORTH. AFTERWARDS.; THIS WAS HERE FIRST on a stick at the sandcastle x 878. The gull has moved from its pile to the tent pole. Strips: canvas breath 4, queue 6|
|`bw_steps` `sandwich`|`gate:bigtop`|357-379, 190-224|board 22 x 32, BIG TOP. DOWN THE STAIRS. MIND THE WEED. with an arrow, x 368, right of the lamp post (340-352)|
|`bw_steps` `lid`|`gate:line & sx_sea_open`|556-612, 214-240|iron lid with a ring, LINE 4. STAFF cast in it, wet boot prints from it to the bench. It becomes a door on `sx_day` (file 3)|
|`bw_steps` `plaque`|`act4_done & ah:plaque`|486-554, 196-207|under FOR ARTHUR, WHO HATED THE SEA AND CAME EVERY DAY (489-552, 183-196) a second, narrow plate x 504-536: STILL DOES. New brass, four new screws, perfectly level|
|`bw_steps` `bench_two`|`act4_done & ah:bench`|536-562, 160-196, and things|**Arthur's bench afterwards.** Patch: in the jar on the rail (x 556) two kinds of flowers instead of one. Things on the bench, which is a prop (520, 225): a cushion with an anchor on his half (508, 212), crumbs, one patient gull (572, 218). On every other visit the two sit there as figures: he (508, 225), back to the sea, she (546, 225). On the visits between, the bench is empty, and under it stand a pair of rubber boots (500, 226) and a pair of small button shoes (512, 226), side by side: the man who hated the sea is in it, barefoot|
|`bw_midway` `hat_tree`|`gate:prizes`|690-722, 158-224|pole with thirteen hooks, foot of a merry-go-round horse, PRIZES. PAY THE WALRUS. y 196-206, a plush walrus with an open mouth and a coin slot; hats that are paid for are gone from their hooks, a tag THANK YOU hangs there|
|`oq_kettle` `line_plate`|`gate:line & sx_day`|1003-1015, 149-163|on the green pillar beside Rosie's door, right under the house number 41 (y 140-146): a round enamel plate, white on bottle green, a 4 and an arrow that points straight down|

**No plates for lamp keepers in the streets.** The strings show how many burn, the plate of file 5 (4.6) names who signed. Only the twelve lamps of the line have tags, in the bore (6.2).

**Lockstep:** patches in `int_records`, `oq_kettle` and `bw_steps` lie in rooms whose Act IV states are finished with `act4_done`; none of the regions above touches one of them except `rosie_open` in `oq_kettle`, over which `window_open` lies (`over='rosie_open'`).

## 8. The eight strings of lights

They exist (`game/assets/lamps/str_<place>.png`, made by `tools/art2/ui/gen_strings.py`): one bay of 160 x 44 u, 480 x 264 px, the dark bay above, the lit one below. Look and size stay. Under every lit bay lies a glow of 62 x 16 u at y 222 in the first color.

|Place|In one bay|Look|Glow|To do|
|-|-|-|-|-|
|`old_quarter`|9 plain bulbs|brown cloth cable, porcelain sockets|`#ffd98a`|one bulb of the nine is a little too big and a little too yellow: Dot had no other|
|`canal_market`|4 paper lanterns|red paper, black rims, tassels|`#ff6a4a`|only ONE of the four carries the patch; now all four do|
|`ironworks`|4 caged lamps|chain, red and black guards|`#ffb347`|one cage has a dent, the chain a carabiner|
|`neon_mile`|3 stars|glass tube, pink, cyan, yellow|`#ff5ac0`, `#6ff0ff`, `#ffe86a`|one point of the yellow star stays dark in the lit bay|
|`underline`|5 miners' lamps|on a black cable|`#cfe6ff`|today too much like Floodgate. Make them brass safety lamps with a hook and a wire mesh, numbers in chalk: 4, 8, 11, 12, 27|
|`floodgate`|3 ship's lanterns|rope, green copper|`#9fe8d8`|a knot instead of the ring at the middle one|
|`uptown`|4 milk globes with a crescent|thin brass rail instead of a cable|`#fff1dc`|nothing: here they are all alike, that is the joke|
|`boardwalk`|12 fair bulbs|four colors, striped cord|`#ffe28a`, `#ff7a8a`, `#8ad8ff`, `#a8f08a`|a paper flag every third bulb|

Dark means dark: glass gray, no rest of light. Between two bays the cord sags by 9 u, never less. For the tent the eight strings of 6.7, for the line the twelve lamps of 6.2 take their place.

## 9. Figures

### 9.1 The inspectors (`specs_line.py`, `wear_line.py`; models: `specs_desk.py`, `wear_desk.py`)

**What they share:** coat blue `#3a4f80`, shade `#26345a` (the `#22304a` of file 3 disappears in a tunnel); collar, cap band and piping signal red `#c8302e`; **white cap top `#f4efe2`**, black brim, a brass 4; brass buttons `#e8b45a`; an enamel oval with the number on the left breast; the right elbow darned in light gray by their own hand. In the dark one counts white dots: that is how many there are. Under the coats old, polished shoes; nobody carries anything that was made as a weapon.

|id|Starts from|Body, height|Clothes|Own accent|No.|How one knows the outline|
|-|-|-|-|-|-|-|
|`insp_brawler`|`desk_brawler`|`heavy`, 1.0|coat to the knee, belly, gray mustache|cream pouch, ticket punch on a chain|7|a bell|
|`insp_flanker`|`desk_flanker`|`slim`, .98, woman, 30|short jacket, rolled trousers, canvas shoes, cap back to front|red satchel, whistle on a cord|12|a triangle on two sticks|
|`insp_blocker`|`desk_blocker`|`heavy` with broad shoulders, 60|vest over shirt, sleeves rolled|barrier 44 u, red and white, a small lantern, WAIT|3|a gate|
|`insp_heavy`|`desk_heavy`|`big`, 1.12|shirt sleeves, suspenders, neckerchief|tan frame with two trunks|14|a wardrobe on legs|
|`insp_weapon`|`desk_weapon`|`tall`, woman, 50|yellow oilskin cape over the coat|pole with a lamp, red glass|21|a tent with a lamp|
|`insp_thrower`|`desk_thrower`|`slim`, clerk|vest, sleeve garters, green eyeshade under the cap, spectacles|tower of pastel hatboxes|40|a chimney with a tilt|

Pose set of a gang, and for all six: `watch` 3, `cap_off` 4, `sit_wall` 2, `salute` 3; B also `wipe` 4. Attack poses keep their manners: they hold with two fingers, point, ask for the way.

### 9.2 The others

|id|Starts from|Look|Poses beyond stand, walk, talk|
|-|-|-|-|
|Boggs|`insp_heavy` with `boss_scale` 1.08|gold band on the cap, No. 1, his own trunks: a W in white paint (readable from both sides), salt on both shoulders|`lift` 4, `loaded1..3` 2 each, `blind` 4 (a hatbox over his eyes), `sit_tea`|
|Miss Reed|`insp_weapon`|yellow sou'wester instead of the cap, three small glass drops red, amber, green in one ear|`salute`, `lamp_flash` 4, `wade`|
|`crisp`|`georgina` body, own dress|58, tall, gray bun as tight as a knot, spotless `#33466f` coat, white gloves, punch on a ribbon, key ring sorted by size|full set; `wipe` 6, `glove` 4, `clip` 4, `kneel_still` 2|
|`arthur`|`clerk` body with the height of `otis`|74, straight as a rule; navy frock coat, green at the seams `#2f4a44`, gold on the cap, white mustache, watch chain, the green flag rolled under his arm like a loaf, **rubber boots**|`run` 8, `watch` 4, `answer` 4, `flag_tap` 3, `flag_wave` 8 (straight arm), `phone` 4, `cap_off` 4, `sit` 4, `lantern`, `attention`, `offer` 4, `write` 4|
|`finch`|`mags` small sheet|71, white apron over a blue dress, cap on a hook of her cart, forearms|`pour` 6|
|`frank`|`gus` body, thinner|54, brown jacket, collar up, two brushes in the back pocket, good shoes once; Tess's curls gone gray, her freckles. Whoever has looked at Tess for five acts knows him before he says his name|`sit` 4, `drum` 4, `offer` 4, `wave_off` 3, `count` 4 (two fingers on his thigh)|
|`georgina_coat`|`georgina`, second outfit|gray coat to the calf, no brooch, hair not done; smaller than we know her because the shoulders hang|walk, stand, `look_up`, `sit`, `sit_back` (seen from behind), `sit_window`, `hand_up`, `wave` 6|
|`pair_nico_georgina`|the pair sheets|arm in arm, her step sets the pace|stand 2, walk 8|
|`pair_nico_tess`, new row `bow`|exists|hand in hand|`bow` 4|

Everybody else is a sheet that exists with a hat on it.

### 9.3 Portraits

In the frame of the shipped ones, light from the left, background in the room's color.

|Portrait|Faces|To see in it|
|-|-|-|
|`arthur`|neutral, happy, sad, surprised|in `happy` the mustache does it, the mouth does not|
|`boggs`|neutral, happy, sad|a grain of salt in one eyebrow|
|`reed`|neutral, happy, surprised|the light on her face is red, amber or green, one per expression|
|`crisp`|neutral, happy, surprised, sad|in `happy` one hair has come loose|
|`finch`|neutral, happy|steam across the lower edge|
|`inspector`|neutral, happy, surprised|cap a finger too low|
|`frank`|neutral, happy, sad|he looks past the frame; only in `happy` does he look at us|
|`lost`|one|a gray outline with a luggage label: NAME, FROM, TO, all three empty|
|`phone`|one|an old black telephone, the receiver lifted a crack|

### 9.4 Told apart in the dark

Test on every sheet: laid over the bore `wet` at a lightmap of .30, at 480 x 360. The cap must be the brightest thing after Nico's jacket (`#f2b632`), the accent must be readable as a shape, and the six outlines must be named correctly by somebody who has seen them once. Rim strength .44 to .52 in all tunnels (section 4). At most six sheets in a fight, Nico included.

## 10. Hats

One picture per hat, `tools/art2/chars/hats.py`, drawn like the `@prize` functions of `wear_prizes.py`: outline 1.2 u, light from the upper left, three tones, no shadow on the face, brim in front of the brow. Size is width x height in u at the size of a normal man. **Limit 30 wide, 22 above the brim holds for Nico only** (prizes); men in hats may be as tall as the joke is good. A hat that has to swallow painted hair is marked "covers". Shared pictures stand once, with everybody who wears them.

**Prizes** (looks: file 5, 8.2). There already: `cone` 24 x 26, `propeller` 26 x 20, `crown` 28 x 16, `tophat` 26 x 24.

|id|Size|Look|Also worn by|
|-|-|-|-|
|`colander`|28 x 16|white enamel, two handles, rust at one, tuft of hair through three holes||
|`paper`|28 x 13|white paper, red stripe, LUCKY SPOON|crew of The Burger, tinted yellow, no name|
|`popcorn`|24 x 22|red and white stripes, two kernels on the rim|covers|
|`bobble`|26 x 22|orange, cream stripe, pompom that lags one frame|loud men of the calls; a salt passenger|
|`boater`|30 x 12|straw, red band|the Strands' crew; hatbox (straw); a salt passenger|
|`miner`|26 x 17|yellow, lamp in front, a scratch|toll man of the calls|
|`motorman`|28 x 14|navy, patent peak, brass 4|Otis in the crowd|
|`lampshade`|30 x 22|mustard, pleats, fringe; nose visible below|hatbox; covers|
|`walrus`|30 x 24|gray plush, tusks over the brow, glass eyes that look up|covers|
|`inspector`|30 x 16|blue, white top, red band, brass 4, a size too big, resting on the ears|`trainee` (over his ears); the visiting inspector|

**The eight men of the calls** (sheets in file 1, 9.2)

|id|Size|Look|Pictures|
|-|-|-|-|
|`burger`|46 x 40|foam: bun with seeds, lettuce with a bite, cheese that hangs down, bun; each layer falls off by itself|4, covers|
|`admiral`|44 x 24|admiral's hat folded from a newspaper; one reads RIVER ALSO HERE TODAY|1|
|`steam_helmet`|30 x 30|orange hard hat, brass steam whistle, chain with a wooden grip|hat, steam 2|
|`mirror_ball`|36 x 36|the whole head in a ball of 60 tiles, each one gray or pink; a hatch at the eyes|open, shut; covers|
|`nine_candles`|34 x 34|helmet under so much wax that it is a cake; nine stumps of three lengths|hat, flame 4 x 6 with 3 frames|
|`cone`|24 x 26|as in the shop; he wears it absolutely straight|there|
|`tophat`, `lobster_top`|26 x 24; 40 x 36|the second time a red lobster sits on it and holds on|there; 1, claw 2 frames|
|`swan`|34 x 34|a napkin folded into a swan, starched, its beak points where he looks|1, collapsed 1|

**Everybody else**

|id|Size|Look|Worn by|
|-|-|-|-|
|`party`|14 x 20|paper cone, dots, elastic under the chin|crews; a salt passenger|
|`nightcap`|24 x 24|blue and cream stripes, tassel over one ear|odd call; Ruth Kowal in the tent; Mr. Dunmore; hatbox; a salt passenger|
|`bowler`|26 x 15|brown black, gray band|umbrella man; Otto in the tent; hatbox; the mime; a salt passenger|
|`flowers`|26 x 12|wreath of paper flowers, two wilted|odd call|
|`stage_dagger`|36 x 12|headband with a dagger in at one temple and out at the other, price tag on it|odd call|
|`flatcap`|28 x 11|gray herringbone|odd call; two salt passengers|
|`headscarf`|28 x 22|white dots on wine red, knot under the chin|Mrs. Tully|
|`good_hat`|30 x 16|plum felt, a pin with a pearl|the lady with the glove|
|`wool_cap`|24 x 14|bottle green, one hole|Olly|
|`major_cap`|18 x 9|officer's cap for a dog|Major|
|`chef`|24 x 26|starched, eleven pleats, a fork behind the band|Duke; the salt cook|
|`rain`|32 x 17|yellow oilskin, long at the neck|Rhea, Lou; hatbox (sou'wester)|
|`goggles`|26 x 10|leather, one lens cracked, worn on the brow|Jett|
|`feathers`|32 x 28|three ostrich feathers, white, on a boxer's headband|Mae|
|`crown51`|28 x 16|cardboard, gold foil, 1951 in glitter|Birdie|
|`towel`|26 x 12 at the neck|white, BENNY'S LADDER|Benny|
|`bonnet`|28 x 20|straw, green ribbon, three cherries, one bitten|hatbox; Miss Penhallow; a salt passenger|
|`fez`|18 x 17|red, tassel that turns with him|hatbox|
|`rain_umbrella`|40 x 20|a small open umbrella, handle as a chin strap|Mr. Pettibone|
|`feather_hat`|34 x 26|purple, one feather that points at whoever is complaining|Miss Quigley|
|`cook_cap`|26 x 12|white, frill, crumbs|Mrs. Oakes|
|`two_caps`|28 x 20|two caps of the line, one on the other: he works both shifts|Mr. Lamb|
|`headset`|28 x 18|bakelite, horn on a stalk before the mouth|Miss Tilly Marsh|
|`sailor`|24 x 9|white, a ribbon with HOLLOWAY, J. in it|Mr. Holloway; a salt passenger|
|`fox_fur`|32 x 14 at the neck|a fox who looks sorry|Mrs. Fitch|
|`brass_helmet`|28 x 18|polished, a chin strap in the mouth|Mr. Sprague|
|`green_shade`|28 x 8|celluloid, throws a green light on the nose|Mr. Ashby|
|`mouse_cap`|28 x 19|cap of the line; a mouse on it, sitting up, lying low|Mr. Tibbs, 2 frames|
|`headband88`|26 x 8|white terry, 88|the runner|
|`buttonhole`|7 x 9 at the lapel|white flower, fresh since two o'clock|the groom|
|`plumber`|26 x 15|white helmet, stickers of five firms|the plumber|
|`paper_crown`|20 x 12|gold paper from a cracker|Biscuit in the tent; the salt dog|

New: 49 hats, 63 pictures, together about .28 MB. Every hat is laid on the head anchor in `idle`, `walk`, `hurt_high` and `knockdown` and looked at once in a sheet (`hat_probe`).

## 11. Things, papers, icons

### 11.1 Papers

|Paper|Size (large view), look|
|-|-|
|**Ticket No. 1**|132 x 58 u, small 14 x 6. Buff card `#e9d9b0`, a frame of waves in line blue, corners a little round from a pocket. On it: LINE 4. SEA EXTENSION. / LAMPLIGHT PIER / GOOD FOR ONE CHILD, ONE WAY / SEPTEMBER 2, 1939 / 15 CENTS; in ink: Miss G. Crane; No. 1 in red. One fold across, smoothed out many times. After the opening one hole, punched in the shape of a fish|
|**The letter** (one design)|large 260 x 160, in the bag 28 x 18. Buff envelope, cut open never, one corner soft from water that did not get in. Round postmark BELLWETHER AUG 31 1939 and six wavy lines. Stamp three cents, plum `#7a4a68`: a train coming out of a wave. Back: a printed vignette, FIRST MAIL TO THE SEA. THE BEARER RIDES FREE ON OPENING DAY.|
|**Reply card of Miss Crane**|cream, gilt edge gone, twenty-five cent stamp of 1988 with the big wheel, handwriting that has signed leases for forty years|
|**The forty-nine**|a bundle 34 x 24 x 20 with signal wire, all addressed alike, the ink of each year a little different|
|**Note of the line**|telegram green, capitals, for messages of the inspectors|
|**Program of the tent**|yellow, red ink, one letter too many per evening|

**Twelve letters, twelve hands.** Same envelope; each has its own writing and one mark, so that one knows it in the bag without reading.

|No.|Hand|Mark|
|-|-|-|
|1 G. Pell, Board of Health|purple stamp letters|URGENT, faded to pink|
|2 J. Harker, City Transit|typewriter, the e jumps|an oil thumb|
|3 Sam|pencil, block letters, pressed hard|chalk dust in the fold|
|4 Abel|schoolboy script|instead of the dot on the i a tiny flower|
|5 Miss B. Hollis|violet ink|a ring of a medicine glass|
|6 Mrs. P. Crumb|carpenter's hand|one fish scale|
|7 The Opening Committee|printed, copperplate|a gold seal with a shovel|
|8 Gilbert Vance|large, slanting, generous|stamp upside down, POSTAGE DUE 3 CENTS|
|9 Mrs. E. Small|round, careful, two spelling mistakes corrected|a lion in crayon, lower left|
|10 Harbor City Novelty Company|window envelope|a rocket and the words IT WORKS|
|11 A. Day|as if drawn with a ruler|fifteen cent stamp, deep blue, the pier; on the back in the same ink NOT YET|
|12 G. Crane, aged twelve|child's hand, lines in pencil under it, rubbed out|to WHOEVER LIVES IN MY ROOM; a small window drawn where the sender goes|

### 11.2 Things in the rooms (`things/line.py`, `things/tent.py`, `things/calls.py`)

|Group|Pictures (size u, frames)|
|-|-|
|lost property, 12 x 12 each|number 88 on a pin; form in three colors; map with a river that is not ours; white flower in a cap of water; bill LEAK, LARGE; a small stand with nothing on it and a tag; list OCCUPANTS, NOBODY (26); phonograph needle on cotton; whistle; badge FIRST DAY|
|the line|handcar for the ride 190 x 62 with handle 8, wheels 6; trolley of trunks 60 x 44; trunk 26 x 22, 3 kinds; hatbox 18 x 16, 4 pastels, broken 3; sack 22 x 18; urn on wheels 24 x 40, steam; barrier 44 x 26; turnstile gate 40 x 40, arm 4; sleepers' bench 46 x 24 with 5 sleepers (mouse on hat, newspaper, mouth open, two caps, suitcase as pillow), awake 2; signal lamp 12 x 30 in 3 colors; bucket 16 x 14, tipped 2; cloth; `board_train` 14 x 6; `tally5` 14 x 8, 5 frames; `glass_amber`, `glass_green` 22; `hatch_lid` 32 x 28, 3 frames; `print`, `stain`, `puddle`; `icicle` 12 x 22, broken 2; clock hands for Kettle Street (hour, minute) and Lamplight Pier (hour, minute, second in red); `mirror_win` 56 x 22; `armchair`, `mugs`, `more` (6.1); `drawing1..3` 14 x 18 (a potato with a scarf; two ears and a yellow jacket; quite good, signed INSP. 14)|
|tent|pancake 14, 3 frames, and a pan; tuna 44 x 16, 2; sausages 34 x 14; cream pie 16 x 10, splash 4; bag of peanuts 12 x 16; hat with coins 20 x 12; molehill 40 x 16, 3; trampoline 90 x 24, 3; bar with rope 44 x 10; stool with bucket; Harold's box on casters 40 x 70; rolled tuna crate; flowers 3; mallet from the pier|
|calls (file 1, 14)|as listed there; every carried thing gets worse in readable steps: 1 whole, 2 a small mishap, 3 tied together, 4 still proud of itself. Wall letters: one brush alphabet of 18, painted white with wet edges, tinted by the gang; the eight finished words in the hands named in 8.4|

### 11.3 Records

Twenty labels of 40 u: black disc, label in two colors, big slab letter, one tiny picture under it. A paper sleeve comes with it, brown, a round hole, the shelf's red letter tag in the corner.

|A Arguments|B Breakfasts|C Cha-Cha|D Divorce|E Evenings Off|F First Flat|I Insomnia|J Just Dancing|L Landlords|M Mother, Mine|
|-|-|-|-|-|-|-|-|-|-|
|red, black: two mouths|egg yellow, blue: two eggs|orange, wine: two shoes|gray, pink: half a lamp|violet, cream: a slipper|green, white: one chair|night blue, yellow: a sheep, wide awake|cyan, red: a heel|brown, gold: a hand held open|rose, brown: an apron|

|N Night Trams|O One More|P Parades|Q Quiet, Please|R Rain|S Sundays|T the microphone|U Uncles|W Weddings|K Kettle Street|
|-|-|-|-|-|-|-|-|-|-|
|teal, yellow: a headlamp|red, cream: a cup|red, white, blue: a tuba|white on white: a finger|slate, silver: a drop|sky, gold: a plate|TESS, 9 in ballpoint on tape|olive, orange: a sofa with a dent|white, silver: a pair of shoes in one hand|green, gold: a kettle, the cap taken off|

**Prize records**, sleeves 40 u: Marquee Nights (pink bulbs on black), Low Tide (a boot in green water), Third Rail (one white line on brown), Both Ladies (two carousel horses, singing), Bellwether, Morning (a sun behind a chimney), Thirty-One Floors (an arrow between two numbers), Walk Me West, for piano (two chairs on a roof).

**Useful prizes:** elastic string on a card; bus pass, round corners, a photograph with eyes shut; Dot's thermos, red plaid; a pocket sewn from two fabrics.

### 11.4 Icons

**Door pictograms**, 26 x 26 u: white enamel on bottle green, strokes of 2 u, exactly ONE red part each.

|Stop|Picture|Stop|Picture|
|-|-|-|-|
|check|a punched ticket, the hole red|tide|a wave with a red arrow|
|gate|a barrier, its lantern red|mail|an envelope, the seal red|
|trunks|three trunks, one strap red|hush|a finger at a mouth, the lips red|
|lost|a suitcase with a question mark, red|clock|a face without numbers, the second hand red|
|phone|a receiver, the cord red|car|a handcar, one wheel red|
|tea|a cup, the tag red|parcel|a box, the bow red|
|dark|a lamp, the off switch red|express|an arrow through a door, red|
|box|three levers, one red|senior|a cap with two stars, red|
|choir|three open mouths, one tongue red|cake|a slice, the cherry red|
|whale|a spout over a rail, the spout red|moles|a shovel, the lamp red|
|turnstile|three arms, one red|last call|a bell, the clapper red|
|who's there|a keyhole, an eye, red|clear the track|a flag, red|

Small marks: cup, note, letter, NEW, each 9 u, cream. **Story icons** 24 x 24: `ticket` (No. 1), `mail_bottle` (green, a cork, paper in it), `mailbag` (leather, CITY MAIL, one buckle mended with string). **Gang mark** of the inspectors: a white cap from above, red ring. **Hat icons** are the hats at half size.

## 12. The wedding photograph (`cards/wedding.py`)

ROOM `oq_kettle`, STATE every evening lamp lit, VIEW (870, 1190, 62, 262), 1280 x 800. PRINT warm 1.04, fade .08, vignette .30, sat 1.06; a crease in the upper right corner, a thumb at the lower edge.

**The picture:** one long table in front of Rosie's, a whole street behind it, and only one person looks at us. Everybody else looks at somebody. Thirty glances, none of them wasted: whoever follows them always ends at the two in the middle or at an empty chair.

Table x 905-1165, front edge y 236, the cloth is a dust sheet from the pier with a pinned tag MR. DUCKS. On it: four kinds of plates, a pie with a six in frosting, the photograph of 1959 in its frame (x 1056), a stamp pad.

|x|Who|What one sees|
|-|-|-|
|888|Frank|on a crate, the snare between his knees, looks at the feet of the couple|
|906|Little Ed|kneeling, so that he fits in, two paper flowers in one fist|
|926|Benny|the tie he has lost a bet with|
|944|Wes, the plush walrus|on a chair of his own, bow tie|
|960|Otis|hand bell raised, mouth open: All aboard|
|980|Mrs. Alvarez|bends and looks under the table; there Pip, and Biscuit with the ring cushion, empty|
|1000|**Dot**|she is SITTING. The apron lies folded on her knees|
|1024|**Nico**|the clean yellow jacket, a paper flower in the buttonhole; startled by the flash he looks into the camera|
|1034, behind|the clerk|on a crate, stamp raised, spectacles crooked|
|1046|**Tess**|white dress, over it her mother's rose satin jacket; looks at him; in her hand the clipboard, on its sheet the signature the player has drawn|
|1074, 1092|Eli, Mara|the ledger is open; her hand on his sleeve keeps him from counting|
|1096, upper edge|Jett|upside down from the fire escape, tie falling into his face|
|1112|Price|the menu before his face; only the eyes show, and they are wet|
|1128|Arthur|looks at his watch, content|
|1142|nobody|a chair, a plate, a card: RESERVED. GEORGIE. NO RUSH.|
|1150|Duke|holds the bouquet as one holds a pan|
|1172|Birdie|in the background lifts the piano, Walter on it, playing|
|lower edge|Teddy|only his shadow, with the camera, one arm out: closer, closer|

Back row, small, between the heads: Otto (bareheaded), Rhea and Lou with a fish slice, Kiki with a brush behind her ear, Mags with a ladle, Rosa, both Hollises, Sal, Mae in the doorway with folded arms, Gus and his brother in his hat, Hank, Mrs. Lind and Abel, four inspectors in one line, cap tops bright, Mr. Tuck with an umbrella open over the cake. In the window over the shop (985-998, 72-95) stands the lamp.

**Second file** `wedding_light.webp`: LIGHT rectangle (978, 1006, 64, 100): the window, and what falls from it on Tess's shoulder. It stays when the picture fades.
**Build:** `person()` for all, `photo.move` for the shoulders that have to touch, `pose=dict(expr=...)` for every face; no two neighbors with the same expression. Figures in front at k 1.0, back row .86, tint 8 % toward `#ffb870`.
**Small copy** 20 x 16 u for the frame at Rosie's (section 7).

## 13. Music and sound (`tools/audio/gen_audio.py`)

### 13.1 Six pieces

*Walk Me West* goes up a fourth, up a third, two steps down, and comes home to D. Everything new is made of these four moves, and none of it comes home by itself: that is kept for the train.

|File|Tempo, form|Instruments|Relation to the song|Where|
|-|-|-|-|-|
|`line`|3/4, 96 BPM, B minor, 48 bars, 90 s, loop|vibraphone, clarinet, brushes, walking bass; the drum is a train: two soft double clicks per bar (`kick_soft` + `rim`)|the first line in minor, one third lower, ending open on F sharp. Bars 17 to 24 begin with its middle part, two bars note for note. The bass goes the song's way down, D C# B A, and always stops one step early|all of Line 4; Kettle Street two half steps higher (pitch 1.122)|
|`timetable`|5/4, 120 BPM, B minor, 36 bars, 90 s, loop|pizzicato strings, muted brass from bar 17, a wooden clock on every beat|the same line: three beats of waltz, two beats of looking at the watch. Two bars are 300 ticks, one minute on his board; the last beat before every full minute is empty|the fight at `sx_sea`|
|`bigtop`|2/4, 150 BPM, G major, 120 bars, 96 s, loop|piano, plucked bass, trumpet (`brass`)|a galop out of the song's middle part; in the trio (bars 65 to 96, C major) the trumpet plays the first line in long notes over the galloping piano|the show|
|`bigtop_drums`|the same take|with snare, brushes, kick, crash|at the end of every 16 bars the drums answer alone for two bars, in the rhythm of Frank's fingers. In the last bar of the loop comes the one beat his fingers always leave out|the show from `ah_drum_on`|
|`late_piano`|3/4, 60 BPM, D major, 24 bars, 72 s, loop|one piano, soft pedal, tape hiss, a chair|the first line, a note at a time, left hand in tenths, ends on A7 with the fourth: it waits|the three odd calls, off the air, under the narrator|
|`polka`|2/4, 120 BPM, G major, 8 bars, 8 s, once|tuba, clarinet, `post=old_record`, the needle jumps in bar 5|none. That is why she takes it off|`ah_drum`, on the record player|

First bars, in the generator's notation (12 steps a bar in 3/4, 20 in 5/4, 8 in 2/4):

```
line       mel   _ F#4 B4 | D5:8 C#5:2 B4:2 | C#5:8 D5:4 | B4:8 F#4:4 | _ E5 D5 | C#5:8 B4:4 | A4:8 B4:4 | F#4:12
           chord Bm | A | G | Em7 | A | D/F# | F#m7 | F#7sus4
line, 17   mel   G5:6 F#5:2 G5:2 A5:2 | B5:6 A5:2 G5:4 | F#5:8 E5:4 | D5:12 | E5:6 D5:2 E5:2 F#5:2 | G5:6 F#5:2 E5:4 | F#5:12 | _:12
           chord G | Em | D/A | Bm | Em | A | F#7sus4 | F#7
timetable  mel   D5:8 C#5:2 B4:2 _:8 | C#5:8 D5:4 _:8 | B4:8 F#4:4 _:8 | _:4 E5:4 D5:4 _:8
bigtop     mel   G5:3 F#5:1 G5:2 A5:2 | B5:3 A5:1 G5:4 | E5:3 D5:1 E5:2 F#5:2 | G5:4 D5:4 | C6:3 B5:1 A5:2 G5:2 | F#5:3 E5:1 D5:4 | A5:2 F#5:2 D5:2 F#5:2 | G5:4 _:4
           chord G | G/B | C | G/D | Am | D7 | D7 | G
late_piano mel   _ A4 D5 | F#5:12 | _ E5 D5 | E5:12 | _:8 F#5:4 | D5:12 | _:8 B4:4 | _:12
```

Form of `line`: vibraphone 8, with brushes 8, clarinet 8, wheels and bass alone 4, clarinet low with a vibraphone echo 8, bell and choir very soft 8, wheels alone 4. Form of `bigtop`: intro 8, A 16, A 16, B 16 (E minor, trumpet), A 8, trio 32, A 16, out 8.

**He strikes on the full minute, and one hears it.** In section 9 of file 3 the minute is read from the position of the music (`Audio.music_at()`, which exists), not from a counter of its own: hit-stops and a slow frame then never pull clock and song apart. Without sound the counter runs.

**The homecoming.** The horn of Number 9 is a D major chord. It is the chord `line` has been walking toward since the first tunnel. When she comes in at Kettle Street the music stops on its open F sharp, and the horn answers it. From `sx_day` on `sx_sea` plays `fair`, from above, through water (low pass 900 Hz). `walk_me_west_piano` starts at tick 390 of the opening and with "last verse" at tick 720 of the good-bye.

**Records** play the tracks of file 3 through the bus `tunnel`: 300 to 3,400 Hz, crackle at -34 dB, a room of 1.6 s, one loudspeaker that is late by 90 ms.

### 13.2 What a room sounds like

|Room|Bed|Now and then|Steps|
|-|-|-|-|
|Landing|`rain_loop` 1.4, very soft: the kettle|a drop, 70 ticks; the lift's rope|`footstep_a`|
|Bore|`wind_loop` .6|a penny (`coin` 1.6, -24 dB) under each step past a ring|own step again after 220 ms at -14 dB|
|Bore `deep`|`water_low` .8|`creak` every 9 s; `whale` once in a section|the same|
|Salt Street|nothing|`icicle` .6 at -30 dB after every blow, as an echo|`salt_step`|
|Canal|`water_low`|four drops into four buckets: A4, D5, F#5, E5 (baked into the loop, every 8 s); bubbles|`wood_knock` low|
|Kettle Street|`neon_buzz_loop` .5, soft: the globes|the clock; a door above, a dryer, laughter from the pipes|`footstep_a` 1.35|
|Lamplight Pier|`water_low` .5: the same four drops, an octave lower|second hand; a drop on iron|`footstep_a` .9, long room|
|Big Top `house`|`crowd_murmur_loop`, `surf_loop` far away|a cough, a chair|sawdust: `slippers` .8|
|Big Top `show`|`crowd_murmur_loop`, `crowd_clap_loop` by bulbs|`crowd_ooh`|the same|

### 13.3 Twenty-five new sounds

|File|Length|How it is built|Used for|
|-|-|-|-|
|`crowd_murmur_loop`|8 s loop|forty voices of `sing` without words, 200 to 900 Hz, a cough, a chair|tent|
|`crowd_clap_loop`|4 s loop|sixty `crack` per beat within 40 ms, two beats a second|tent, 4 to 7 bulbs; 1.6 times as fast at 8 and 9|
|`crowd_ooh`|1.2 s|choir, up a third, open mouth; pitch 1.25 is the gasp|tent, whale, shutters|
|`drum_roll`|3.2 s|snare roll that swells and stops dead|curtain|
|`tuna_slap`|.35 s|`thump` 140 to 60 Hz with a wet `crack`; at .8 the pie|evening 2, pies, buns|
|`piano_run`|1.0 s|white keys down and up, a thumb nail|Walter|
|`piano_drop`|2.4 s|`impact`, eleven strings, and one late, high note|evening 7|
|`spring`|.6 s|sine 180 to 520 Hz that wobbles 14 times a second|trampoline|
|`gong_soft`|4 s|`_metal` on 92 Hz, 80 ms to open|end of a stop|
|`flap_board`|.9 s|24 small clacks, faster, slower|boards|
|`door_iron`|.8 s|rising rattle, one stop of iron|three doors|
|`shutter_rise`|2.4 s|five slats over a chain, a brass stop at the end|shutters; the jam is the first .9 s|
|`tube_whoosh`|1.4 s|`whoosh` 300 to 1,800 to 400 Hz in a pipe of 170 Hz|brass tube|
|`ticket_punch`|.12 s|two clicks 35 ms apart|punches, tickets|
|`handcar_loop`|1.875 s loop|wheel pairs and one squeak: exactly one bar of `line`|ride|
|`salt_step`|.18 s|crunch, 900 to 2,600 Hz|Salt Street|
|`icicle`|.9 s|crack, a thin whistle down, shards with an A5 in them|icicles, salt|
|`water_low`|16 s loop|`surf` below 400 Hz, two drops of four notes|Canal, sea|
|`whale`|5 s|two sines, 60 to 48 and 120 to 150 Hz, slowly shaking, a very long room|bore|
|`train_horn`|2.2 s|D, F sharp, A, not quite together|Number 9|
|`fingers`|10.9 s|3/4 at 132 on wood, eight bars, four fingers of four pitches, complete. The short one is the same file stopped at 10.45 s|Frank|
|`beat_last`|.7 s|one brush on one snare, close|`ah_drum`|
|`meow`|.6 s|one voice, down a fifth, offended|calls, STATIC|
|`purr`|2 s loop|25 pulses a second, warm; at .55 it snores|cats, sleepers, dogs in hats|
|`tuba_blat`|.8 s|`brass` on B flat 1, the lips give way; at 2.4 it is a duck|calls, parades|

### 13.4 Everything else is there already

|Asked for as|Play|Asked for as|Play|
|-|-|-|-|
|`crowd_stamp_loop`|`crowd_clap_loop` .5 + `ball_thud`|`salt_ring`|`icicle` .6|
|`crowd_gasp`|`crowd_ooh` 1.25|`tile_step`|`footstep_a` 1.35|
|`splat`|`tuna_slap` .8|`cloth_squeak`|`gate_squeal` 2.0, short|
|`dig`|`crate_break` .6|`kettle_simmer`|`rain_loop` 1.4|
|`flap_one`|`clack` 1.3|`tunnel_air`|`wind_loop` .6|
|`tube_in`|`clack` + `tube_whoosh` 1.2|`deep_hum`|`water_low` .5|
|`tube_out`|`tube_whoosh` 1.2 + `land`|`triangle`|`desk_bell` 1.7|
|`trunk_roll`|`barrel_roll` .8|`snore`|`purr` .55|
|`trunk_burst`|`crate_break` .9|`knock_waltz`|`knock`, placed by code, 132 BPM|
|`shutter`|`shutter_rise`|`whistle_guard`|`whistle` 1.1, .35 s|
|`plate_down`|`plates` .8|`radio_yes`|`applause` through the bus `tunnel`|
|`quack`|`tuba_blat` 2.4|`zipper`|`shred` 1.9|

## 14. Size and speed

|Room|Pictures|MB|
|-|-|-|
|`sx_landing`|base, 6 patches, 4 things|.9|
|`sx_bore`|3 moods, `bulbs`, `daily`, doors|2.4|
|`sx_salt`|2 moods, hats, two passengers, 4 props|1.4|
|`sx_canal`|base, `lit`, `mail_out`, ripples, ropes|1.2|
|`sx_kettle`|base, `lit`, 3 openings, small ones|1.2|
|`sx_sea`|2 moods, 3 hours of sea in 2 layers, 7 shutters, 7 lights, train in 2 layers, fish|3.4|
|`bw_bigtop`|2 moods, 16 strings, crowd, 8 strips, company|3.2|
|old rooms|section 7|.6|
|figures|six inspectors 2.2, Crisp .4, Finch .1, Arthur .3, Frank .1, `georgina_coat` .15, pair .1|3.35|
|portraits, hats, things, icons, papers|sections 9 to 11|1.6|
|wedding card and its light||.35|
|music|`line` 1.0, `timetable` .9, `bigtop` 1.0, `bigtop_drums` 1.0, `late_piano` .6, `polka` .1|4.6|
|sounds|25|.5|
|**together**||**24.7**|

Of this about 21.4 go into `later4.pck` (file 5 plans 25.6, the limit is 30); Arthur, Frank, their portraits, patches of the town, hats, the card, `late_piano` and `polka` lie in the files that are there before the first door. The 4 MB left of that plan are quality: the seven rooms are saved at 92 instead of 88.

**Speed.** At most 40 moving parts per room, no strip above 256 x 136 u, no additive picture above 480 x 120 u except the ropes of the Canal. `bw_bigtop` in `show` with six fighters, crowd `clap` and two follow lights is the heaviest picture of the game: it is the one to measure, on the pad, before the second mood is painted. If it falls under 60, `crowd_far` stands still first, then the cones.

### 14.1 What the pictures ask of the engine

There already: `rise`, `show_state`, `refresh_state`, moods, `set_darkness`, `add_follow_light`, META `reflect`, sprites on the far layers, `Audio.music_at()`. New, all small, in `core/room_visuals.gd` unless another place is named:

|New|What it does|Where it is seen|
|-|-|-|
|`mix(names, alpha, secs)`|fades layers to a share between 0 and 1; a second call takes over from where the first one stands|the hour at Lamplight Pier: `sea_gold` by sixths|
|`train(x)` in the room script of `sx_sea`|moves the far picture, the guests, the near picture, the bars of light and the tail lamp together, cut off at x 466 and x 1696|opening, hour, good-bye; `sx_kettle` with x 454-934|
|`cam_lift(u, secs)` in the scene player|lifts the camera's center and brings it back; allowed only in scenes|the name in `ah_kettle`|
|`clock_hands(x, y, r, source)`|hands as things, `source` is `device` or `running`|Kettle Street, Lamplight Pier|
|`glint_near(points, 60, 14)`|one flash of 14 ticks per point when he comes within 60 u, once per pass|the pennies of the bore|
|`rope(signal)` in the room script of `sx_canal`|shows one of three strips, blinks amber, holds the ripples on red|Canal|
|`city_lights()` on `oq_roof`|one point per lit lamp (section 7)|the roof|
|conditions `line:services>=n`, `line:lost>=n`|counts for layers and things|Landing, Bore, Salt Street|

## 15. Order of work, cuts, checks

**Order.** 1. Gray stand-ins of all seven rooms: right widths, doors, holes, solid things; everybody else can work with them. 2. The builders of section 5. 3. `sx_sea` and `bw_bigtop`, because they are what people will talk about and because the other rooms borrow from them (window, ripples, shell of the car, crowd). 4. The six inspectors, tested in the dark. 5. `sx_bore` in three moods. 6. `sx_kettle`, `sx_salt`, `sx_canal`. 7. `sx_landing`, last of the seven: it quotes all others. 8. Arthur, Frank, Miss Crisp, Miss Crane's coat, the pair. 9. Old rooms, hats, things, icons. 10. The wedding card, last, because everybody is in it. Music and sound run beside this; `line` first, `fingers` second.

**Four hands at a time, no file twice:** each room is one file in `rooms/`; `district/sea_line.py` and the kit files belong to whoever does step 2; `things/` is split in three files; states of old rooms go into the old room files one after the other, never two people in one file.

**What falls first if time runs out,** in this order: the paper snow at BRAVO; the drift of paper boats; `crowd_far` in motion; the third unwrapping of the train; the deadlights in the bore; the second row of globes; the hats of the salt passengers; the own hats of the twelve seniors (they share `bowler`, `nightcap`, `bonnet`, `two_caps`). **What never falls:** the sea through the train, the crowd's own beat, the whale, the petals on the floor of Salt Street, the footprints in Kettle Street, the white caps, S1 to S10 of every room.

**Checks for every room,** done by the painter before he says it is finished:

|Check|How|
|-|-|
|the sentence|a stranger sees the picture for three seconds and says what it is; it must be the sentence of section 1|
|squint|120 px wide, beside the other six and beside the room next door|
|phone|cut at y 120: the echo of section 3 is there|
|calm strip|twelve figures at y 218-344 and four warning rings on it: every head, every ring can be read in gray|
|places|a debug layer draws the doors, props, arenas and lanes of files 2 to 4 over the picture; nothing painted stands more than 4 u beside its prop|
|walk|he goes from door to door: nothing sticks out of the wall at his feet, nothing in front covers a warning|
|states|every state alone, all together, and the two that lie over each other|
|third visit|ten small stories found by somebody who was only told that there are ten|
|the good-bye|at tick 900 her window stands at x 1273, at tick 1020 the lamp is out of the picture, and the floor at x 1300-1560 is brighter than at tick 600|
|speed|section 14|

## 16. What does not fit together, and the smallest change

|Where|What|Change|
|-|-|-|
|`4_story.md` 16, 17|the end station is `sx_pier`, has six windows at x 140-900, desk 900, telephone 940|it is `sx_sea` with seven windows (`3_line.md` 204-223); the places of section 2 hold: windows 520, 1000, 840, 680, 1160 and the train's own one at 1414, telephone 440|
|`3_line.md` 211|Number 9 comes in seen from the front, out of the arch|the train stands with its long side to us at x 1174-1654 (`4_story.md` 7.5, 7.6); out of the arch she only comes|
|`3_line.md` 191|the paper train stands at the platform, y 104-214, where Number 9 has to stop on Opening Day (`4_story.md` 787: "on the other track")|two tracks: paper train on the far one, 34 u higher, every x stays|
|`3_line.md` 55, 936|hatch of the record shop at (520, 292), patch x 496-544|behind the counter, x 440 (`4_story.md` 7.2); the armchair stands at x 490-512|
|`4_story.md` 13, 554|the cage opens into Salt Street, ticket barrier x 300|the lift ends in `sx_landing`; he enters Salt Street through the iron door x 1390 and meets the turnstiles at x 1250; first three words of the scene: "The iron door"|
|`4_story.md` 12|lever of the winding engine x 262|it is painted at x 210: prop at 224|
|`3_line.md` 223|`vis.rise(["shutter1"])` on sprites|`rise` moves layers by name (`core/room_visuals.gd` 493): the shutters are layers of their own (6.6)|
|`3_line.md` 82, 99|the ten finds stand at x 572-692, in front of the pigeonholes x 648-694|two boards of five, x 574-634, y 124-150|
|`3_line.md` 103|two inspectors play cards at x 590, where he wakes up (604)|they sit on the handcar, x 156 and 204|
|`3_line.md` 338|blue `#22304a`|`#3a4f80`, or six men disappear in the tunnel|
|`3_line.md` 214, `4_story.md` 588|"the only clock down here that runs" and "a clock that is right" in Kettle Street|in file 3: "the only clock down here with a second hand"|
|`2_bigtop.md` 52|ticket stool x 1000-1030|x 1000-1014, the lobster pots begin at 1017; the look spot of the board at `bw_steps` stays 356, the board is painted at 368|
|`2_bigtop.md` 100|`crowd_e` is `crowd_w` mirrored|its own cast: Dot, Pip, Otis and Mr. Tuck sit in the part that would be mirrored|
|`5_systems.md` 430|hat tree at x 812|x 706; at 812 the taffy puller of the shipped picture moves behind it. Harold then sits 224 u further east|
|`4_story.md` 803|route chart "over the door"|it hangs over the middle window of the third car, x 1200|
|`4_story.md` 1600, 1154|the evening of `oq_kettle` is needed again, for Opening Day and for letter 12, and no key says when|`ah:day==1` and a new book key `evening` (section 7)|
|`4_story.md` 1127|the flower stand of No. 12 is made straight|no stand is painted there today: patch `stand_a` from `act4_done`, `stand_b` after the letter|
|`4_story.md` 559-578|the inspectors call Nico "sir"|"young man": `3_line.md` 22 makes a point of it. After Opening Day he wears the cap, and "sir" is right|
|`4_story.md` 182, 471|music `velvet_piano`|the name is asked for as a SOUND in `act4/jobs_town.gd` 613-623 and exists nowhere: the loop is called `late_piano`|
|`5_systems.md` 775|three songs in the pack|five: `timetable` and `late_piano` are missing (section 14)|
|files 1 to 4|51 new sounds together, the limit is 25|section 13.3 and 13.4|
|condition language, `5_systems.md` 13.4|no word for the counts of the line|`line:services>=n` and `line:lost>=n`, read from `line_ever`, in the same way as `ah:`|
