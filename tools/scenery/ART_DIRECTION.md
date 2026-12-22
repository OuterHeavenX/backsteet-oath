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

The rooms of Act IV (uptown and the boardwalk) and what Act IV changes in the rooms above are listed at the end of this file once the
story plan is final.
