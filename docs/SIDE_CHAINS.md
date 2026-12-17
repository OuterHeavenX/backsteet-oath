# Four long side-quest chains

Step 2 of the longer-game plan, second part. Each chain is four side jobs in a row, from one giver, across several
districts, with its own new mechanic or set piece and a payoff you can see in the world. They sit alongside the
story at different points, so a player meets one in each act:

| Chain | Giver | Opens | Districts | Set piece |
|---|---|---|---|---|
| The Diner War | Dot, Lucky Spoon | Duke beaten, Canal Market open | Old Quarter, Canal Market | A franchise opens on Brickrow Lane; the last part is a brawl inside the diner and a boss |
| Bellwether in Colour | Kiki, Market Gate | Wet Paint done | Ironworks, Neon Mile, Floodgate, Underline | Hold the street while Kiki paints: a paint meter fills while crews keep coming |
| The Last Run | Otis, Kessler St. | Last Train Home done | Underline, Ironworks, Floodgate | An escort down the tunnel, then a fight on a moving train |
| Cold Cases | Officer Price, the diner | After the ending (postgame) | All six | Three old cases, clue by clue; a choice at the end |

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

## Bellwether in Colour (Kiki)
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
| 4. Still Running | Part 3 (and Kowal) | The CLOSED bay at Kessler St. Station | Otis's photo of Car 4, 1962 | Moles | $160, 450 XP, Kiki's Paint Jacket (ATK +2, DEF +2, AGI +1) |

Marv answers the high-score case first if it is open. Otis hands over his photo on the same platform as the last
wall, so Kiki walks down to meet Nico there, and Otis comes over to see the finished train.

## The Last Run (Otis)
Otis ran the Kessler Street line for forty years. Number 9 is still in the siding, and he wants to take her out one
last time.

| Part | What | Play |
|---|---|---|
| 1. Dead Man's Handle | Number 9 won't move without her control handle. | A Mole foreman, Digger Vos, carries it in Service Tunnel 3 (named, tougher). |
| 2. Juice | The line needs power from Switch House 4 at the Ironworks. | Ask Gus which breaker, then fight off a Yard Boys copper crew in the switch house and throw it. |
| 3. Walk the Line | Otis has to check the track himself. | Escort him the length of Service Tunnel 3; the Moles go for him. |
| 4. The Last Run | Number 9 rolls. | A new room: three cars of a moving train, the tunnel streaming past the windows. Greyline's last crew boards; their boss, Rail Dog Lutz, waits in the front car. Afterwards Otis offers night runs (repeatable, scaled to Nico's level). |

## Cold Cases (Officer Price)
After the ending, Price is a regular at the Lucky Spoon. Rook's ledger has payments going back twenty years, and
three of them match cases she never closed.

| Part | Case | Play |
|---|---|---|
| 1. The Fish Hall Fire | The Canal Market fish hall burned in '04. | Three witnesses: Mr. Fong, Sal and Mr. Hollis (3 clues). |
| 2. The Foreman | Ironworks foreman Ray Dukes vanished before a union vote. | His locker tag in a crate on the Rail Spur; his last letter from Hank. |
| 3. Hit and Run | A witness was run down on the Neon Mile. | The car went to a Saints chop crew on Arcade Row; their boss drops the logbook. |
| 4. The Gardener | All three cases paid the same fixer, Ambrose Fell, Greyline's old "community liaison". | His driver and muscle at Dock Gate, then Fell himself. **The choice:** call Price (he is arrested), give the files to Tess's show (everyone hears; he runs), or take his money and walk. Fell's last line points uptown, for Act IV. |

## Art
- Characters: Gil Vance (boss), inspector Pell, Ambrose Fell; Digger Vos and Rail Dog Lutz reuse the Mole heavy
  with their own names.
- Places: Brightside's storefront over Bell Mart (shown while the war is on), four mural overlays, and the train
  room (a new facade, with a scrolling tunnel layer behind the windows).
- Icons for the new key items and gear.

## Save compatibility
New quest ids, flags and items only. Old saves see the chains as soon as their conditions hold. The existing
quests (Wet Paint, Last Train Home) are unchanged; the chains begin when they are done.
