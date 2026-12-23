# Four long side-quest chains

Step 2 of the longer-game plan, second part. Each chain is four side jobs in a row, from one giver, across several
districts, with its own new mechanic or set piece and a payoff you can see in the world. They sit alongside the
story at different points, so a player meets one in each act:

| Chain | Giver | Opens | Districts | Set piece |
|---|---|---|---|---|
| The Diner War | Dot, Lucky Spoon | Duke beaten, Canal Market open | Old Quarter, Canal Market | A franchise opens on Brickrow Lane; the last part is a brawl inside the diner and a boss |
| Bellwether in Color | Kiki, Market Gate | Wet Paint done | Ironworks, Neon Mile, Floodgate, Underline | Hold the street while Kiki paints: a paint meter fills while crews keep coming |
| The Last Run | Otis, Kessler St. | Last Train Home done | Underline, Ironworks, Floodgate | An escort down the tunnel, then a fight on a moving train |
| Cold Cases | Officer Price, the diner | Rook beaten (before 1.8.0: after the ending) | Old Quarter, Canal Market, Ironworks, Neon Mile, Floodgate | Three old cases, clue by clue; a choice at the end |

Every part is a normal side job: it shows in the journal with its own steps and reward, it can be dropped and
picked up again, and its state is in `GameState.quests`, so saves carry it. Every scene can be skipped. Quest ids
are `diner1-4`, `paint1-4`, `train1-4` and `case1-4`; each part opens when the part before it is done (and, for
Kiki and Otis, when the story has reached the street the part happens in).

## The Diner War (Dot)
A franchise, **Brightside Grill**, moves into the old Bell Mart on Brickrow Lane: bright plastic, a jingle, and
Greyline money behind it. Its regional manager, **Gil Vance**, wants the Lucky Spoon's corner.

| Part | What | Play |
|---|---|---|
| 1. Supply Line | Brightside bought out Dot's egg and coffee suppliers. | Get coffee from Mr. Fong (Canal Market) and eggs from Mrs. Alvarez's rooftop hens (Brickrow Lane). Brightside's "street team" jumps Nico on Kettle Street on the way back. |
| 2. Bad Press | Fake flyers: "LUCKY SPOON FAILED INSPECTION." | Three flyer crews on Kettle Street, Brickrow Lane and the Market Gate; each leader drops a flyer stack (3/3). |
| 3. The Inspector | Health inspector Pell comes to shut Dot down on Friday. | Break into Brightside's back office at night (a locked fight) for the envelope of cash with Pell's name on it. Show Pell; he tears up the citation. |
| 4. Grand Opening | Vance sends his crew to wreck the diner during the dinner rush. | Two waves inside the Lucky Spoon, then Gil Vance (boss). Brightside closes; the plywood goes back up on Bell Mart. Dot adds a new dish to the menu. |

## Bellwether in Color (Kiki)
After Wet Paint, Kiki wants a wall in every district. Each part: fetch one thing Kiki needs from a local, then hold
the street while she paints (`chains.gd`, `_paint_wall`). Kiki is already waiting at the wall when Nico brings the
paint; walking up to it starts the job and locks the street.

- **The paint meter** (HUD: `MURAL n%`) fills over 45 seconds of clean work while the district's crew keeps
  arriving from both ends, one every 4.5 seconds (3.5 after the halfway mark), at most four on their feet.
- Anyone from the crew within 70 px of Kiki stops the brush ("get them off Kiki!"). Every third arrival is a
  **tagger** who walks straight to the wall and stays there until Nico hits him; after that he fights like the rest.
- Three or more of them standing slows her to half speed ("too many of them!").
- The mural appears on the wall strip by strip, left to right, as she paints, and Kiki moves along the wet edge.
- Progress is kept in the quest's data (`paint`, per-mille). If Nico is knocked out, the wall stays as far as she
  got and the job stays active; walking back up to it picks up from there. The journal shows `(mural n%)`.
- When the meter is full the rest of the crew is just a fight; then Kiki names the mural, pays, and moves on.
  A finished mural stays in the street from then on (layer `mural_paintN`, `"requires": "quest:paintN=done"`).
- Crews use the street's own tier, or one below Nico's level band if he has outgrown it (`Chains.fight_tier`).

| Part | Opens after | Wall | Fetch | Crew | Reward |
|---|---|---|---|---|---|
| 1. Iron Hearts | Wet Paint, Otto | Bay 2 at the Foundry Yard | Furnace orange from Hank's canteen | Yard Boys | $70, 200 XP |
| 2. Never Sleeps | Part 1, Jett | The Saints' tag wall on Arcade Row | Glow Golf UV lamps from Marv at the Starlight | Neon Saints | $90, 260 XP |
| 3. Not For Sale | Part 2, Sabine | Greyline's PRIVATE PROPERTY hoarding at Dock Gate | Marine paint from Gus at the bait shop | Gray Jackets | $110, 320 XP |
| 4. Still Running | Part 3 (and Kowal) | The CLOSED bay at Kessler St. Station | Otis's photo of Car 4, 1931 | Moles | $160, 450 XP, Kiki's Paint Jacket (ATK +2, DEF +2, AGI +1) |

Marv answers the high-score case first if it is open. Otis hands over his photo on the same platform as the last
wall, so Kiki walks down to meet Nico there, and Otis comes over to see the finished train.

## The Last Run (Otis)
Otis ran the Kessler Street line for forty years. Greyline has a scrap order for Number 9, the last train on the
line, sitting in the vault siding since '79. He wants to take her out once more before the scrappers come.

| Part | Opens after | Where | Play | Reward |
|---|---|---|---|---|
| 1. Dead Man's Handle | Last Train Home | Service Tunnel 3, past the work cart (x 1320) | Digger Vos (a named Mole heavy, 1.8x health) and two Moles; the handle drops where he falls. The fight comes back until Nico has it. | $90, 260 XP |
| 2. Juice | Part 1 | The bait shop, then Switch House 4 | Gus spent two days tied up in that switch house and knows the panel: breaker 4-C. The Copper Crew (five Yard Boys) is stripping the wiring; clear them and throw the breaker. | $110, 300 XP |
| 3. Walk the Line | Part 2 | Kessler St. Station to the east end of Service Tunnel 3 | Otis follows Nico as an escort (the Moles go for him). Three stops: Moles off the walkway, a tie across the track where Otis stops to shift it (he can't keep behind Nico for that one), and a last crew. He catches up before each stop. The usual tunnel patrols stay away on the walk. | $120, 340 XP |
| 4. The Last Run | Part 3 | Number 9 (`ul_train`) | Three cars of a moving train. The tunnel streams past the windows and the car lurches every few seconds. A Gray Jacket crew in car 1, a mixed crew in car 2, and in car 3 Rail Dog Lutz (boss, heavy armour) with a helper; at half health he calls two more off the roof. Otis drives from the cab and lets Nico off at Kessler St. | $200, 520 XP, Otis's Motorman's Gloves (ATK +3, AGI +1) |

**Night runs.** After the last run, Otis offers a night run whenever Nico talks to him: the same three cars with
Greyline's leftovers (a Night Boss in car 3), paying $40 + $15 per tier, counted in `stats.night_runs`.

**Failing and retrying.** If Otis goes down on the walk, or Nico leaves the station and the tunnel, or is knocked
out, the walk ends and Otis asks again from his platform. Number 9 has no exits: getting up after a knockout aboard
starts the ride from the back car; waking at the hub leaves the last run waiting at the platform. A save made aboard
with no ride due steps off at Kessler St. Courier ambushes never happen aboard (the room is `"scene": true`).

## Cold Cases (Officer Price)
Once Rook is beaten, Price is a regular at the Lucky Spoon (a booth by the jukebox, `int_diner`, `requires:
act3_done | game_complete`). Rook's ledger has payments going back twenty years, and three of them match cases she never
closed. Talking to her starts the next case, takes in what Nico found, or reminds him where to look
(`chains.gd`, `_price`). Clue items are key items, so they show in the inventory and survive saves.

| Part | Case | Play | Reward |
|---|---|---|---|
| 1. The Fish Hall Fire | The Canal Market fish hall burned in '68. | Three witnesses: Mr. Fong (Noodle Bar), Sal (Canal Walk) and Mr. Hollis (bookshop). Each tells what they saw instead of opening their shop; the journal counts `(n/3)`. Who has talked is kept as bits in the quest's data (`w`). | $120, 400 XP |
| 2. The Foreman | Ironworks foreman Ray Dukes vanished in '73, a week before the union vote. | His locker tag is in crate 4 on the Rail Spur (the crate holds it only while the case is open). Hank at the canteen gives Nico Ray's last letter. Price takes both. | $140, 450 XP |
| 3. Hit and Run | Lena Ortiz, a witness to the fire, was run down on the Neon Mile in '69. | Behind Arcade Row the Saints' chop crew jumps Nico: Chop Boss (a Saints heavy, 2x health) and three of his crew. The boss drops the logbook. The fight comes back until Nico has it. | $160, 500 XP |
| 4. The Gardener | All three cases paid the same fixer, Ambrose Fell, Greyline's old "community liaison". | At Dock Gate Fell waits by the fence. His driver (1.5x health) and two Gray Jackets first; then Fell walks over, talks, and fights himself (boss, 520 HP, Mae's moves). At half health he shouts "Gentlemen!" and two more Gray Jackets come in from both ends. Beaten, he gets on his knees and bargains. | $150, 700 XP |

**The choice** (`Chains._case_fell`):

| Answer | What happens | Flag | Extra |
|---|---|---|---|
| Call Price | She walks up from the gate (she followed the car) and arrests him. | `fell_arrested` | Price's old coat (DEF +3, AGI +1) |
| Give Tess the files | Tess reads them on the air that night; Fell runs, but everyone has heard. | `fell_exposed` | Price's old coat |
| Take the money | Fell's car pulls out through the gate. Price hears about it. | `fell_paid` | $600 instead of the coat |

Price's line at the diner afterwards follows the flag. Either way, Fell's last word points uptown: the people he
answered to "don't live down here", the opening for Act IV. Cases use tier 6 crews, or one below Nico's level band
(`Chains.fight_tier`). If Nico is knocked out at Dock Gate, the case stays open and the meeting plays again.

## Art
- Characters: Gil Vance (boss), inspector Pell, Rail Dog Lutz (boss: long grey coat, flat cap, beard), Ambrose
  Fell (boss: cream suit, round glasses, grey moustache, green bow tie); Digger Vos and the Chop Boss are named
  gang heavies.
- Places: Brightside's storefront over Bell Mart (a state of `tools/scenery/rooms/oq_brickrow.py`, shown while the war is on),
  Kiki's four walls (`tools/scenery/kit/murals.py`, one state in each of their rooms) and Number 9
  (`tools/scenery/rooms/ul_train.py`: three maroon-and-cream cars, the tunnel two scrolling layers behind the windows).
- Icons for the new key items and gear.

## Save compatibility
New quest ids, flags and items only. Old saves see the chains as soon as their conditions hold. The existing
quests (Wet Paint, Last Train Home) are unchanged; the chains begin when they are done.
