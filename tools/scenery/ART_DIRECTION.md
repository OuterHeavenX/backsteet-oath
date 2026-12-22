# Art direction: every room at a glance

One city, one evening after another, 1988. Bellwether is a harbour town that a developer called Greyline wants to empty and
sell. Every picture shows both sides: people who live here and make do with wit, and somebody who is measuring their walls.
`README.md` explains how to build; this file says **what**.

## The bar

`rooms/oq_kettle.py` is the bar, not the limit. A room is good when

* a player who stops for ten seconds finds ten things, and three of them make them smile or swallow;
* squinting, one big shape and one light carry the picture, and no other room has the same ones;
* you can tell the district from a cut-out of 100 x 100 units;
* something moves at any moment, but never two attention-seekers side by side;
* the fight in front stays easy to read (calm ground, no bright small things between y 172 and 214 where heads are).

Variety is a rule: before you build, look at the neighbours (their room files and pictures in `out/`). Do not repeat their roof
line, their trick or their joke. **Signature jokes belong to one room only**; the lists below say which.

## Districts

| district | hour | light | colours | sound of the place |
| --- | --- | --- | --- | --- |
| old_quarter | golden dusk | low sun from the left, long shadows | brick, cream, teal, neon red | supper, laundry, somebody's radio |
| canal_market | late afternoon | high warm sun from the left, clean air | gold, teal water, ochre, coral, sage, white | gulls, haggling, bicycle bells |
| ironworks | the last ember of dusk | cold blue-grey, one hot colour from furnaces | steel, soot, rust, furnace orange | shift horn, points clanking |
| neon_mile | wet night | the signs are the light | plum, magenta, cyan, yellow on black glass | bass through a wall, wet tyres |
| floodgate | storm at the end of the day | soft grey-teal, sodium lamps the only warmth | concrete, rust, foam, amber | rain, chains, a fog horn |
| warehouse | night at the port | greenish floodlight, a moon now and then | concrete, sick green, hazard yellow | forklift, a radio nobody listens to |
| underline | no hour | islands of lamp light in green dark | glazed tile, moss, warm bulbs | drips, a far accordion |

Greyline's hand is recognisable everywhere and never loud: lower-case slate lettering `greyline`, white notices, survey posts with
grey ribbon, doors boarded with new plywood. The nearer to the port and to uptown, the more of it.

Two things to plant on horizons, small and far: the **Greyline tower** (uptown, the tallest slab, a cold white crown) and the
**boardwalk wheel** (a ring of dots by the sea). One of them at most per picture, and only where the list says so.

Radios everywhere are tuned to 1620: Tess's pirate station. One per district is enough.

## The rooms

State names in `code` are layers with conditions; build them with `STATES`. Names marked (api) are used by the game's code and must be
exactly these. "Poster" = Eli's MISSING poster: always its own small state `eli_gone_*` that removes it when `boss_rook` is set
(see `oq_kettle`), never part of the base for ever.

### Old Quarter

* **oq_kettle** (1600) Main street of small shops; the diner is the heart. Done.
* **oq_brickrow** (1760) *The lane where every stoop has an owner.* Low rowhouses with washing strung across, Quinn Garage as a glowing
  box in the middle, the rec center, and at the east end a black brick viaduct that closes the lane like a wall, its arch the only
  bright hole; the River Line crosses on top. Signature: Mrs. Alvarez's hen house on the roof, a chalk boxing ring on the pavement.
  States: `brightside_open`, `brightside_shut` (api), `ransack` on `stage==return_home` (smoke stain, filing boxes, roller door bent
  half up), `tunnel_gate` unless `boss_otto` (chain-link gate, chain, NO ENTRY), `partners` on `game_complete | act3_done` (new sign
  QUINN & MERCER REPAIRS), poster.
* **oq_chainlot** (1440) *The lot where a terrace was torn down.* The party wall still carries wallpaper, a fireplace and half a staircase,
  open to the biggest evening sky of the game; chain-link fence throws its net of shadow; the Dog House is a clubhouse made of car
  parts. RIVERVIEW LOFTS billboard. Signature: the kennel PRINCESS. States: `gate_open` on `boss_duke` (view through the
  underpass to Market Gate), `ball_court` on `boss_duke` (new net, fresh chalk lines, children's jackets as goal posts), poster.
* **oq_roof** (640) *The whole city as a map of lights.* Night. Greyline tower and boardwalk wheel both allowed here, far apart. Rosie's
  transmitter glows, two lawn chairs, a string of bulbs. Calm behind the two heads (x 250 to 420, y 180 to 270). Signature:
  "T + N '86" scratched into the parapet. This is the most tender picture of the game. States: `wheel_lit` on `a4_lights_done` (the wheel is
  a dark ring against the sea until then), `crown_dark` on `act4_done` (the tower's white crown goes out).
* **int_diner** (640) *Supper at Dot's.* A long warm room, kitchen pass with order wheel, the street in the window. Seats where
  people sit in the story (see sheet). Signature: PIE FIXES MOST THINGS, grade A certificate. States: poster; `reserved` on `act4_done`: a small
  hand-written card RESERVED (SUNDAYS) on table three, x 80.
* **int_garage** (640) *A workshop that knows two brothers.* Car on the lift, painted tool outlines with one missing. States: `ransacked` on
  `stage==return_home`, `partners` on `game_complete | act3_done`, poster. Signature: NO SMOKING. THAT MEANS YOU, ELI.
* **int_rec** (640) *A gym that is also a parish hall.* Sun shafts with dust through high wired windows onto the ring. Banner NOBODY FIGHTS
  ALONE. Signature: a ball stuck in a truss for eleven years with a note under it.
* **int_records** (640) *Rosie's whole life, alphabetically.* Booth with a window, listening corner, fairy lights up the stairs. States: `on_air` on
  `tess_raid_done | stage>=floodgate` (lamp lit, red light on the ceiling), `raid` on `stage==tess_raid` (rack down, panes
  broken, black shards). Signature: a request note "FOR N." by the booth window. The frame of the roof door (x 588) carries a child's pencil marks:
  on the right T. 1969 to 79, on the left lower and much older ones, G. 1933 to 39 (nobody explains them until Act IV). State `mark_n` on
  `act4_done`: a third, fresh and crooked: N., 1988.

### Canal Market

* **cm_gate** (1600) *The iron arch.* A cast arch as high as the picture, CANAL MARKET in letters, behind it water, a barge, gables. Four different
  trades on every stall row. Mural wall under the arch: `mural_tagged` (unless `quest:mural=done`) and `mural_done` (api). Signature: a sofa
  being hoisted into a gable window; the shop cat asleep between books.
* **cm_canalwalk** (1920) *Water from end to end.* Reflections do the work: painted gables, a house barge, work boats, MILL CUT BRIDGE that people fight
  on (deck y 252 to 316, water on both sides). The brightest room of the game. Signature: a swan family that ignores everybody.
  One emptied house with FUTURE HOME OF CANAL COURT.
* **cm_pier** (1440) *The end of the land.* Fish hall of iron and glass left, open sea in the middle, drawbridge right: `bridge_up` unless
  `boss_pikes`, `bridge_down` on `boss_pikes` (api; both cover the same rectangle, the lamp belongs to them). Ironworks across the water,
  the boardwalk wheel on the horizon (`kit/seagate.py` has it): dark, and `wheel_lit` on `a4_lights_done`. Signature: a gull stealing a fish head. HOLLIS
  door at x 200.
* **int_noodle** (640) *Red and gold steam.* Round window with the canal, noodles drying, ducks, tea tins. Signature: the scorched old noodle cart kept
  like a relic.
* **int_books** (640) *A canyon of books.* Green lamps, a rolling ladder, one beam of dust. Signature: THE MILL CLOSED. WE DID NOT.

### Ironworks

* **iy_gate** (1600) *The gate of the giant.* Works gate with a lettered arch, behind it two blast furnaces and a coal conveyor crossing the sky; slag tip
  glowing on its rim. Signature: DAYS SINCE LAST ACCIDENT with a chalked 0; a works clock stopped at 3:40.
* **iy_spur** (1920) *Rails, and one warm window.* Hopper wagons, signal gantry, a switch house on brick legs with its lit cabin, the canteen as an island of tea and steam,
  a tunnel that breathes. States: `tunnel_chained` unless `boss_otto`, `switch_dark` unless `rescued_gus` (boarded window with light in the cracks). Its SHED and factory
  front must differ from iy_gate's. Signature: a sleeper bench with a chess game left standing.
* **iy_foundry** (1440) *The mouth.* The furnace fills the middle of the picture, everything else is cut out of the dark by its light. Pouring stream, ladle,
  sparks. `mural_paint1` (api, on `quest:paint1=done`), `gate_open` on `boss_otto`. Signature: the thermocouple dial lettered HER MOOD.
* **int_canteen** (640) *The warmest room in the cold district.* Steamed windows with a finger-drawn face, a row of helmets with names, a tea urn as tall as a child.
  Signature: NO CREDIT (OTTO).
* **int_switch** (800) *The brain of the yard.* A wall-wide track diagram with lamps that change, brass lever frame, block bells, the yard below the windows. Breaker 4-C with
  its red handle and chalk skull at x 650 to 665, telephone. State: `gus_held` unless `rescued_gus` (cut rope, tin plate, tally). Signature: 9 = DO NOT.

### Neon Mile

* **nm_marquee** (1760) *Bulbs that run.* The ORPHEUM's canopy and blade sign, SPARKY'S TV with a wall of sets that all play (Tess's scene, x 848 to 972), pizza, pharmacy cross, LOUNGE.
  Signature: marquee with crooked letters and the ladder still standing there. State: poster. Act IV: a **brass gate** at x 1690 in the last, elegant
  apartment block (a door 36 u wide): soft white light and a clipped hedge behind the bars, a plate RESIDENTS ONLY at y 140 to 152, under it scratched into the
  stone "Says who?". It is there from the start and shut; state `velvet_open` on `stage>=a4_uptown` (one wing open).
* **nm_arcade** (1600) *A street that wants your coins.* STARLIGHT ARCADE as a light box, the alley a black gap, HOTEL ARDENT with a dead letter, fire escapes; the one at the east end (x 1536 to
  1590) has its ladder down. `mural_paint2` (api, on `quest:paint2=done`). Signature: taken TVs in the pawn window with SPARKY'S labels. State: poster.
* **nm_backalley** (640) *A ring made of headlights.* Crowd behind the fence, bets on a window sill, a hand-painted banner, steam. Opaque, no sky. Signature: NO BLADES. NO BATS. NO CRYING.
  and three alley cats.
* **nm_rooftops** (1600) *Above the noise.* The DRINK FIZZ billboard seen with its scaffolding and light spill, skylights glowing from below, a pigeon loft (GRANDMA'S BIRDS), the street far below
  in the gaps; Greyline tower uptown with its lit crown (`crown_dark` on `act4_done`). Huts stand ON the roof. Fire-escape head at the east edge. Signature: CITY WATER - NOT FOR DIVING.
* **int_arcade** (800) *Dark carpet, bright screens.* Every screen plays a different invented game. Back-room door at x 640 to 684 (`backroom` on `arcade_backroom`: ajar, counting table).
  Signature: a bear for 50,000 tickets.
* **int_pharmacy** (640) *White light at three in the morning.* Drawers to the ceiling, show globes, magenta rain in the side window. State: poster. Signature: a scale that prints YOUR WEIGHT AND FORTUNE.

### Floodgate Road

* **fr_bridge** (1760) *A steel cage in the storm.* Two riveted trusses, near and far, waves below, a tug fighting the current, one lit window in the tender's cabin. A boardwalk fair poster at the bus
  stop. Hatch of the service ladder at x 0 to 40. Signature: rods and a folding stool left on the parapet, the bucket full of rain.
* **fr_pumpstation** (1920) *The machine that keeps the city dry.* Brick pump house with tall windows and flywheels turning behind them, flood gates with water forcing through, the bait shop's small
  yellow window. Signature: MIND THE HOOKS. Flood lines on the wall without years.
* **fr_dockgate** (1440) *The promise and the fence.* A hoarding with spotless white towers against rusty containers, a search light that sweeps. `mural_paint3` (api, on `quest:paint3=done`, hoarding x 640 to 1000,
  y 100 to 129), `gate_open` on `boss_sabine` (gate x 1370 to 1440), `fells_car` on `quest:case4=active`. Signature: a rose in a flower pot at the foot of the fence.
* **int_bait** (640) *Dry, small, smells of chowder.* Stove with the pot, tanks with minnows, rain on the pane, a fish with a pipe. Signature: photo of two brothers on a red boat.

### Rook's Warehouse

* **rw_dock** (1600) *Seven doors, seven stories.* Each dock holds what was taken from somebody: barber chairs, a shop sign, prams. States: `gate_whole` unless `mara_arrived`, `gate_smashed` on `mara_arrived` (tow truck nose at x 0 to
  70, one headlight, steam). Signature: chalk LATE x3 under a dent from the inside.
* **rw_storage** (1920) *A neighbourhood on shelves.* Racks like a cathedral, a conveyor that runs, a crane rail over x 860 to 1180, rain on the skylights, the office shutter at x 1850 to 1920 (open). Signature: a bundle of
  KETTLE ST signs. Crates for UPTOWN.
* **rw_office** (960) *The plan.* Wall-high plan board with photographs and crosses, HOLDING behind wired glass, a safe, a door with red light behind. State: `after` on `found_eli` (door open, cot empty), poster with a dart.
  Signature: tally marks and one drawn window with a sun.
* **rw_floor** (1120) *An arena under a crane.* GREYLINE banner in the middle, whole and readable; moonlight in four shafts; Rook's glass box on stilts, a photo of Kettle Street on his desk lamp. State: `gate_light` on `boss_rook`
  (police light through the gap). Signature: a chess board worn into the floor paint, barely visible.

### Underline

* **ul_station** (1600) *Kessler Street, closed.* Tiles gone green, a stair with street light falling down it (x 0 to 86), track pit behind the platform, the flat wall for `mural_paint4` (api, on `quest:paint4=done`, x 611 to 830, y 46 to
  146), tunnel mouth with a red signal at the east end. Signature: the clock stopped at 11:58 and the ticket window with a curtain.
* **ul_tunnel** (1920) *A long dark with a home in it.* Ribs, cables, drips; in the middle the Moles' camp, warm as a kitchen; at the east end Number 9 under dust sheets (`siding_empty` on `quest:train4=done`: rails and dust sheets on the ground). Signature:
  DON'T, IT'S THE KETTLE on the fuse board.
* **ul_vault** (1120) *A cathedral for stolen paper.* Brick arches, the winding engine, boxes with street names, engine-built work lights (leave their places free). State: `ladder_open` on `boss_kowal` (gate open, day and rain falling
  in). Signature: the foreman's radio with "1620" on a strip of tape.
* **ul_train** (1440) *Number 9.* Three cars seen from inside, windows alpha 0. Rattan, enamel, straps that sway together. Signature: a conductor's cap on a seat, OTIS + THE 9 drawn in the dust.

## Act IV

Fifteen places that nobody has seen yet. `docs/ACT_FOUR.md` (sections 3.1 to 3.4) says **where** everything stands, to the unit; the words
of the game (`game/data/dialogue.json`, tables `looks`, `lines`, `a4_ids`) say what people read and point at. This part says how it
looks. If they disagree: words of the game first, then the plan, then this.

| district | hour | light | colours | sound of the place |
| --- | --- | --- | --- | --- |
| boardwalk | the last quarter of an hour of the sun, and what comes after | see the four hours below | apricot, rose, violet; rust and salt; candy stripes, gold leaf, four thousand warm bulbs | surf, gulls, an organ with missing notes |
| uptown | the blue hour, just after rain | cold white slots nobody can find the lamp of; warm light only where people are | cobalt, white stone, black granite, brass, plum | fountains, lift bells, nothing |

**The boardwalk is old, poor and loved.** Everything has been painted eleven times and mended with something from the kitchen. The hand
that shows is Birdie Strand's: big, square, capital letters, white paint, labels sewn on, clothes pegs in every pocket. It smells of
sugar, tar and seaweed.

**Uptown is rich, new and nobody's.** Everything is perfect once and then repeated. Stone without one stain, windows without one
fingerprint, lower-case steel letters, no visible lamp, no bin, no dog. Signs are polite and mean it. What lives there came in by the
back door: a geranium, steam, a hopscotch grid, a pencil note under a printed one.

### The four hours of the boardwalk

| picture | sky and sea | light | people's edge (`rim`, `ambient`) |
| --- | --- | --- | --- |
| `dusk` | apricot at the horizon through rose to violet above; a few long torn clouds lit from below; sun disc half a hand over the water; the sea is copper with violet troughs and one blinding path | low from the **left**, warm; long violet shadows to the right | #ffb070 [-.8,.3], #e8d0e0 |
| `night` (moods `open` and the wheel's main picture) | deep violet-blue, small clear stars, a thin moon low over the sea, the city's glow at the right edge | the bulbs: amber mostly, with rose, mint and white; pools of gold on wet planks, coloured slivers on the water | #ffc060 [0,.6], #c8b8e8 |
| `dark` (four in the morning) | blue-black, more stars than ever, the moon gone, a band of cold mist on the sea | almost none: starlight from above, edges in cold blue; big readable silhouettes, floor just light enough to see a red ring on it | #a8c0ff [0,.8], #8890b8 |
| `dawn` | lemon and rose behind the roofs of Kettle Street at the **right**, mint above, the last two stars at the left; the sea pale silver, quite flat | low from the **right**, where the sun has never been in this game; long blue shadows to the **left**; everything looks washed | #ffd0a0 [.9,.3], #ffe8dc |

Horizon always at y 150. The same clouds at dusk, in the night (dark, edges lit from below) and at dawn: it is one night.
`district/boardwalk.py` offers the skies as layers: `sea_dusk`, `sea_night`, `sea_dark`, `sea_dawn` (each sky with its painted sea and
horizon in one picture), `coast_*` (the bluff of the town with the back of Kettle Street and Rosie's red lamp at the right, only where a room
wants it), `wheel_*` (the far wheel, its hub where the room needs it), and `mist` for `dark`.

### Uptown's hours

`blue`: cobalt above, a thin strip of lemon and apricot left on the horizon, the first stars; wet stone doubles everything. `late` (after one in the
morning): the sky is violet-black, the city below has gone to bed, half of the tower is dark, and what is lit is lit from below and behind:
steam, red lamps, a torch. Rim #cfe0ff [-.4,.6], ambient #c4d0f0 (late: #ffb0a0 [.5,.5], #a8a8c8). Kitchen and Odette's lamp: #ffc890.
Layers of `district/uptown.py`: `sky_blue`, `sky_late`, `city_below` (the whole of Bellwether as a carpet of lights with the harbour behind it and **one
black gap, the pier**), `hill` (terraced gardens with pale villas), `tower` (the Greyline tower close, seven times as large as from the Old
Quarter, cold white crown), `cloud` (a slow bank below the edge of the Plaza).

### The boardwalk, place by place

* **bw_steps** (1280) *Where the city simply stops.* The biggest empty space of the game: sky, sea, a white balustrade. One shape: the sun's path, straight
  into the picture. Paving slabs give way to planks; sand has blown up the steps and lies in the corners in small dunes. To find: the four flags
  (the town, the pier, a striped bathing suit somebody ran up instead, and an empty line that ticks against its pole); a bench with a brass plate
  FOR ARTHUR, WHO HATED THE SEA AND CAME EVERY DAY; nine single gloves stuck on the railing spikes, one for every winter; the ticket house with its
  blind down, the yellowed card BACK IN 5 MINUTES, a mug on the sill and a plant that has grown out through the broken pane; the price board (ADULTS 50c,
  CHILDREN 25c, GROWN MEN WHO SHOULD KNOW BETTER 50c); the poster of the girl on the golden horse, sun-bleached to pink and blue; the
  ghost of CRANE'S under LAMPLIGHT; tally marks behind the last panel, nine rows, the newest still white; the shelter's timetable of 1979 with "ha"
  in ballpoint. *Moves:* the sea, flags, a gull that lands on a post, sand. *`open`*: the arch is a crown of bulbs, the ticket house glows like a lantern, the wheel
  stands lit behind everything and lies upside down in the water. Signature: **the gloves**.
* **bw_under** (1440) *A cathedral of black legs.* Dark above, one blinding slit of sea behind. Light comes through the gaps of the boards and lies on sand, piles
  and people's shoulders in stripes. Three depths of piles, crusted: mussels, weed, barnacles with a clean line at the height of the tide; rope,
  chains, a swallow's nest, a kite in the beams, coins glittering under the ticket window's place (they have been falling through for thirty years);
  a bottle with a letter, a doll's shoe, a lost straw hat on a nail with FOUND over it; children's heights cut into one pile. The heart N.V. + T.N. with
  LATE under it is the only pale, clean spot at eye level. Feet walk overhead in the slits. *Region `bulbs`*: the stripes turn amber, rose and mint and sway
  a little. Signature: **the coins**.
* **bw_midway** (1920) *A street of ghosts, and then a street of sweets.* Two complete pictures of the same buildings. **Shut:** every stall under a white dust sheet, ironed,
  hemmed, pinned with pegs, its name sewn on a tag (MR. DUCKS, THE BELL. DO NOT WAKE, WAFFLES); the sheets glow rose on the sunny side and are violet
  on the other; one can guess what is under them. Between them brooms, a deck chair, Birdie's washing line with nine striped tops, a bucket of
  whitewash, a cat asleep on DODGEMS. **Open:** the sheets are gone. Candy stripes, mirrors, gold scrolls, hand-painted signs with too many exclamation marks,
  500 bulbs in chasing rows, tin ducks, jars, steam, balloons, a queue; reflections on the planks. Every stall has a keeper from the Strand
  family, all with the same nose. To find: a waffle shaped like a walrus; LEMON ICE 10c over an old 5; the strength scale (WET SOCK, POSTMAN, SOMEBODY'S AUNT,
  STEVEDORE); prizes nobody ever won with the year on them; the photo booth's strip of samples, four strangers who fall in love downwards;
  THIS MACHINE IS HONEST. IT IS NOT NICE.; eight dodgems in eight colours with a phone number on each bumper. *Moves:* sheets breathe / ducks, taffy
  arms, sparks, balloons, a chasing arrow. Signature: **the ironed ghosts**.
* **bw_carousel** (1120) *An indoor forest of horses.* An eight-sided hall of iron and glass, sixty years of salt on the panes, the last sun coming through them in long
  dusty bars. The ride is the only gold thing: carved scallops, mirrors in shells, a painted canopy with eight views of a sea that is bluer than the
  real one, twenty horses, each with a name on its bridle (GUSTAV, PRUDENCE, MRS. P., LIGHTNING II), wild eyes, chipped ears, one with a bandage. In the half dark they all look
  this way. The wall: nineteen medals on nails with dust shadows, the bill of 1951 (LIFTS A PIANO. AND THE PIANIST.), the photograph half behind the
  belt; the camp bed made with corners like a knife, slippers, a kettle on a ring, nine calendars. The organ has a wooden conductor with one arm. *`ride`*:
  the ride is lit, a thousand warm points turn over the floor and up the walls, the panes are blue with night. Signature: **the horses' faces**.
* **bw_wheel** (1920) *Planks into the sea and a wheel too big for the screen.* Three complete pictures. **Night fair:** the lower third of the wheel fills the right half, spokes like
  a cathedral window, every second bulb amber or white; the bandstand is a small iron cage of light with music stands and somebody's cardigan
  over a chair; twelve strings of lamps along the rail; stars; the sea black with gold cuts. **Dark:** the same as silhouettes against starlight and mist; the
  wheel a drawing in dark blue; far right a few warm windows of the town. Each `lampN` strip lights one string, its stretch of planks and its piece of rail,
  warm and near. **Dawn:** sun from the right; wet planks, streamers, a lost shoe, a cup on the rail, broken planks where the ball fell, the barge tied
  up and small; everything tired and clean. To find: the mooring posts wear knitted hats; brass strip HIGH WATER, 1953, AND WE DANCED; LAST WALTZ 11.55; the
  gondolas have names of islands. Signature: **the size of the wheel**.
* **bw_gondola** (960) *Above everything.* `cabin`: brass rail, cream paint, red leather, initials of forty summers scratched into the door, a small lamp turned off. Below and behind lies the
  whole game: from left to right the sea, the pier as a string of gold beads, Kettle Street, the canal like a ribbon, the pink smear of the Neon Mile, one glowing chimney
  of the Ironworks, the port's green floodlights, the hill with its cold white crown and, tiny, Rosie's red lamp. Every district is the size of a hand and
  can still be recognised; regions switch each on when its boss is beaten. `wide`: the wheel from the sea, a ring of light and its reflection, one gondola at
  the very top. This is the postcard of the game: keep it simple and enormous. Signature: **finding your own street**.
* **int_taffy** (640) *A pink kitchen that never stops pulling.* Tiles in rose and cream, copper kettles, the machine with its arms folding a rope of taffy, hooks with
  striped ropes, jars like organ pipes (LEMON, CLOVE, SEA SALT, REGRET, MORE LEMON), forty photographs of children with sticky faces, the '79 one at x 540, a shelf
  of plush walruses (blue-grey, white cap with a navy band, red neckerchief, no tusks). Window on the Midway: sheets before, bulbs after. Behind the counter a sign: NO CREDIT.
  NOT EVEN FAMILY. ESPECIALLY FAMILY. Signature: **the jars**.

### Uptown, place by place

* **up_velvet** (1760) *One street, cut in two by a line of brass.* Left of x 780 four brick houses that grew for a hundred years: each window another colour, washing, a cat, a
  bicycle, a radio in the window of No. 6, chalk on the pavement that stops at x 776 as if cut with a knife. Right of it white houses, all one house, forty windows with one curtain
  and one lamp, six bay trees clipped to the same ball, a brass bell nobody has touched; behind one single window the lamp stands on the floor because nobody lives there.
  In the middle No. 12, Odette's: brick, plum door, geraniums in soup tins, lace, one warm lamp; the brass line walks politely round her stoop. Then the station of the
  incline: brass, glass, a clock without numbers (YOU WILL BE TOLD). Behind it all the hill with two small lit cars and the tower. *Moves:* the forty lamps go off and on in the same
  second; washing; cars. States: `quest:velvet1=done` the lamps fall out of step; `quest:velvet3=done` different curtains, a pram, a bicycle, a real cat in one window; `quest:velvet4=done` no line,
  the hopscotch goes on across. Signature: **the line round Odette's stoop**.
* **up_incline** (960) *A drawing room on rails.* An open summer car in blue and cream with brass posts and a striped canvas roof; behind it gardens slide by at arm's length: a table laid for two,
  a gardener asleep, a dog that cannot believe it, a swimming pool with one shoe. Three painted steps on the floor: GUESTS, GUESTS, STAFF. The velvet bench has a rope round it, the plank has
  the shine of fifty years. Lanterns. Later the roofs, then the whole lit city far below. *Moves:* the three layers behind, the fringe, the bell cord. Signature: **GUESTS, GUESTS, STAFF**.
* **up_plaza** (1920) *Black mirror.* Granite under a skin of water: tower, columns, fountain and flags stand on their own heads in it. Six flags, all the same flag. The glass pavilion THE GRAND CRESCENT with
  the model of a white city: tiny trees, tiny white people without faces, and where the pier should be a grey ramp, LOADING BAY 4. The pond WATER BY APPOINTMENT, the bench FOR DISPLAY, a tree in a
  corset of steel, a service wall that is suddenly brick, warm and steaming with a hatch and a chalk board (SOUP. STILL SOUP.). Behind the edge: cloud, lights, the black gap. The tower's
  foot fills the right end like a cliff. *`late`*: fountain still, slots out, half the tower asleep, the steam lit from the open hatch as the only colour. *`act4_done`*: children in the fountain, a paper boat, a toy pier on the model.
  Signature: **the faceless little people of the model**.
* **up_lobby** (1440) *A cathedral for waiting.* Marble in two whites, columns that go up out of the picture, three glass lifts climbing like lanterns while their reflections sink, a chandelier
  like frozen rain. THE FOUNDERS: three bronze heads and an empty oval, G.C. The desk is an altar with one brass bell and forty small lamps behind it; clocks BELLWETHER, MONEY, LUNCH (LUNCH is
  always five past one). White sofas with a card PLEASE DO. NOT., orchids that are all exactly alike, a mop bucket hidden behind the third column with a paperback in it. Kitchen hatch at x 1400, the one crooked, warm hole in the wall.
  *`late`*: chandelier off, forty red lamps blinking, the marble has turned pink and black. Signature: **the clocks**.
* **up_lift** (960) *A flat that goes up.* Walnut, quilted plum, mirrors, a small grand piano that has worn four dents into the carpet, a chandelier that swings a little late, three windows with the shaft falling past
  (bricks, a painted number, somebody's lunch on a ledge, a pigeon that lives there). Over the door a half-moon dial with a brass hand and one floor whose number has been polished away: 13. Signature: **the lunch on the ledge**.
* **up_archive** (1120) *Winter made of paper.* Rolling shelves of dark green steel to the ceiling, brass cranks, green lamps, glass tubes with capsules racing through them, snowdrifts of shredded paper, box
  labels in four handwritings, one per clerk. Labels to find: PROMISES, KEPT (one thin folder); PROMISES, OTHER (six metres); LAUGHTER, COMPLAINTS ABOUT. The shelf MISSING. The wall of
  forty-nine photographs of Kettle Street, one a year, always from the bus stop: the same street, more and more boards. The shredder is a grand old machine with a brass mouth and a plate PLEASE FEED. Signature: **the forty-nine photographs**.
* **up_crown** (960) *Silence with a view.* White carpet, one white sofa, no picture on the walls, a glass wall over the whole city and one black gap in it. The only thing with a face is the golden horse No. 12, moonlit, a brass plate on her
  bridle, her gold worn off where a knee goes; behind her in the glass her reflection looks out to sea. One cup with lipstick on the sill. A small red light on the roof edge breathes. Signature: **the horse**.
* **int_kitchen** (640) *The engine room.* Copper, steam, orange light, a row of ranges, plates circling on a rail, white jackets on hooks with names inked inside the collars, order slips like bunting, a coat rail with twelve coats that have
  seen weather. The wall phone with numbers in pencil all around it. Yesterday's wedding cake with one slice out and a fork in it. A board: DAYS SINCE SOMEBODY SAID THANK YOU, and a 0 that has been
  chalked over so often that it is grey. After `act4_done` it says 1. Signature: **the board**.

### Who builds what

| file | holds |
| --- | --- |
| `kit/pier.py` | planks and deck, iron rail, lamp standards with strings of bulbs, balustrade, flagpoles, ticket house, arch, shelter, gate, turnstiles, piles with growth, the wheel (segment, legs, hub, gondolas, platform, hut), bandstand, mooring posts, the salvage barge as scenery |
| `kit/fair.py` | stalls shut (dust sheets) and open, milk bottle alley, high striker, duck gallery, lemon and waffle stands, dodgem hall, photo booth, Harold, carousel hall, ride, horses, organ, taffy kitchen, prizes, bulbs that chase |
| `district/boardwalk.py` | the four hours: skies, coast, far wheel, light, look |
| `kit/marble.py` | everything uptown out of doors: white and brick houses, brass line, incline station and car, granite and its mirror, fountain, pavilion with the model, columns, flags, tower foot, service wall |
| `kit/grand.py` | everything uptown indoors: lobby, desk, lifts, chandelier, sofas, founders, lift cabin, piano, rolling shelves, tubes, shredder, crown, kitchen |
| `district/uptown.py` | blue hour and late: skies, city below, hill, tower, cloud, light, look |
| `kit/props_a4.py` | the new prop types (`p_<type>`), used by `kit/props.py` |
