# AFTER HOURS: creative brief for step 5 of Backstreet Oath (version 1.9.0)

You design, together with four others, the replayable part of a finished game. Read this whole file first. It is the frame; inside it
you decide. Where it gives a name, a rule or a line of dialogue, that is settled unless you have found a contradiction in the repo
(then say so in your report and propose the smallest change).

## 0. What was asked for
Wish list in their words: "what can we add to make the game at least 5hrs long, including the XP grinding, more story mode and more
side quests, longer side quests, a love story addition". And: "I love all of it, but i dont want the love story to be a side quest. I'd
like it part of the main mission". And: "I want to push the graphics to its max. Especially the background. I'd like a lot of details."
Now: **deeper subway tunnels, a second fight ladder, gangs flaring up again in cleared districts.** They play on an **iPad in the
browser with their thumbs**, sometimes with a pad. Everything must be fun with a finger: big choices, no tiny popups, no reading walls.

## 1. The umbrella: A HUNDRED LAMPS
When Greyline fenced off the pier in 1979 it also bought the city's lighting contract and switched off a hundred street lamps, one
street at a time: a dark street sells cheaper. Eli finds the list among the papers from Floor 31: *Schedule of Lamps Discontinued,
1979 to 1988. One hundred.* Every lamp needs a keeper who signs for it ("...and whoever keeps the lamps after them" is the licence's
phrase in Act IV). Lamps 1 to 12 are the pier's twelve, lit in Act IV.
- **It is the one screen for everything there is to do** after the ending: the city map at night, a hundred little lamps on it, dark or
  lit; tap a district and see its lamps, each with a short hint what lights it. "28 OF 100".
- 12 pier lamps + **16 for work the game already has** (chains, ladder, cup, courier ranks ..; exactly 16 existing conditions, so a
  player who did a lot starts with about 25) + **24 Night Calls** (8 districts x 3) + **24 Big Top** (8 evenings x 3 stars) +
  **24 Sea Extension** (12 letters + 12 others) = 100.
- Every lamp is felt in the world: each district has its own string of lights over its streets (bulbs, red paper lanterns, caged work
  lamps, neon stars, miners' lamps, ship's lanterns, milk-glass globes, coloured fair bulbs) that grows with its lamps.
- Milestones (25, 50, 75, 100) are story, not loot: see 5.
- Lamps, stars, letters, hats and tickets survive New Game+.

## 2. Loop A: NIGHT CALLS (gangs flaring up again)
Tess's show *Kettle Street After Dark* (midnight to three, 1620 AM) takes calls. "Caller, you're on the air." People report trouble,
Nico goes. She is the voice, he is the legs: this is what the two of them do together now.
- Begins in the middle of the main story, as soon as her station is on the air (after `tess_roof`, stage `underline`), so it is also the
  place to grind before Acts III and IV. Only in districts whose gang boss is beaten. Never during `quiet_streets()`, setpieces, the date.
- Two or three lines blink on her switchboard (a call board: big cards; opened at the booth in `int_records`, from the pause menu and the
  map). Take one, "Bus is outside", and Nico **is there** (no walking across the city to grind). 2 to 4 minutes each.
- **At least seven kinds**, so it never feels like the same three men: clear them out; keep a shop's shutter standing; stop painters
  before they finish; chase a thief through two or three streets; a duel inside a ring of their mates; a blackout (dark street, find
  three breakers); walk somebody home; carry something that must not be dropped. And the **odd calls** without a fight: one minute, funny
  or tender ("My cat is on your roof").
- Troublemakers: the ones who did not go home when their boss did. One **lieutenant per district** with a name, a gimmick and a silly hat.
- Three lamps per district. After that calls go on for ever: heat rises, foes and pay with it; best heat is kept.
- After a call: a result sheet with the XP bar filling, and two big buttons: NEXT CALL and STAY HERE.

## 3. Loop B: THE BIG TOP (second ladder)
Birdie finds the Strands' circus tent, folded since 1969, and wants to put on a show again. It opens after the ending (`act4_done`), on the pier.
Benny trains ("Nobody fights alone"), Walter Moss plays, Tess talks into a microphone at the ringside.
- One new room, `bw_bigtop`: ring with sawdust, a crowd in tiers that really moves, trapeze rig, bandstand, spotlights. The most festive
  picture of the game.
- **Eight evenings.** Each is a card of two short bouts and a main event with its own rule and its own guest of honour: the beaten bosses
  come back as friends in costume (duke, rhea and lou, otto, jett, mae, birdie, ... whoever canon allows). It is sport: handshakes, no blood.
- **Applause:** a meter that likes variety. Different moves one after the other raise it, the same one again lowers it. Full: the
  audience throws something useful into the ring, and it counts for a star.
- Three stars per evening (win; and two others that make you play differently). The eighth evening is Nico and Tess together, and ends in a bow.
- Afterwards the *open ring*: one bout after the other, how far do you get. Best round is kept.

## 4. Loop C: THE SEA EXTENSION (deeper tunnels)
On the platform at Kessler Street hangs an old poster, TAKE LINE 4 TO THE SEA; in Number 9 a card says LINE 4 GOES TO THE SEA (both are
already painted). It never did. Otis: forty years that card hung over his head. In 1937 to 1939 the city dug a deep-level line west, under
everything, to Lamplight Pier. It was to open on Saturday, September 2, 1939. Two nights before, the storm came. The city forgot it so
thoroughly that nobody told the stationmaster.
- **Way down:** the winding house in `ul_vault` ("CITY TRANSIT, WINDING HOUSE No. 1", a yellow sign HARD HATS .. BELOW, a wheel) has a cage lift.
- **Four stations under districts we know**, each a picture of its own: **Salt Street** (a cathedral of white salt), **Canal Low Level**
  (flooded; pontoons, lamps under water, the mail car of the first run half under), **Kettle Street** (deep under our own street: finished,
  spotless, a train of 1939 still in its wrapping paper. "A street that leads nowhere" had a station under it all along), **Lamplight Pier**
  (a hall with round brass-framed windows into the sea, behind iron shutters that have been down since the storm).
- **Shortcut:** from the Kettle Street station a private stair leads up to a hatch in the floor of Tess's record shop (No. 41 was the Cranes'
  house), under the suitcase Nico trips over every day. He knocks from below. That scene must be in it.
- **The people below:** the INSPECTORS, a new gang of six (brawler, flanker, blocker, heavy, weapon, thrower): people who had nowhere to
  go after 1971, given a cap and a timetable. Very correct. Nico travels **without a ticket**. "Tickets, please." Porters with trunks, a
  signalman with his lamp, a luggage clerk who throws hatboxes, a barrier as a shield.
- **A run** ("a service"): from an open station down the line; between two stations three stops, each a choice of two or three doors with
  signs that say what waits and what it pays; at the telephone Tess's voice comes back for a moment and she puts on a record: pick one of
  three, it helps for the rest of the run. The haul is only safe when it is sent up at a station: bank it or go on for more. Knocked out:
  half of what was not banked is gone, nothing else.
- **Dead letters:** the mail car carries the ceremonial first mail to the sea, August 31, 1939. Twelve letters, forty-nine years late.
  Nico is a courier. He delivers them in the city above: small doorstep scenes, funny and tender.
- After the opening the roles turn round: Nico gets an inspector's cap and checks the tickets of the fare dodgers: all gangs of the city.

### Arthur
Seagate Steps has a brass plate on the rail (painted since Act IV): **FOR ARTHUR, WHO HATED THE SEA AND CAME EVERY DAY.** Birdie put it
there when an old man who sat on that bench every morning stopped coming, in 1979. He is not dead. He is **Arthur Day, 74, stationmaster
of Lamplight Pier**, appointed 1939, the youngest the city ever had. He hates the sea because it drowned his line. He came every day
because that was his way to work. When the pier was fenced off he moved in below. Nobody ever abolished the position.
- Every evening at 6:15 he rings the winding house: "Lamplight Pier station. Platform clear. Is she running?" Since Number 9 runs
  again the rails hum. That is how it begins.
- He will not open the line: the first train leaves when the first passenger is aboard. **Ticket No. 1, September 2, 1939, was sold to
  Miss G. Crane, aged twelve.** He has kept her seat for forty-nine years, and written to her every year to apologize for the delay.
- Georgina in Act IV: "I looked back. Nobody waved." He waved. With the flag. She sat on the other side of the bus. That sentence is the
  heart of the whole thing; do not spend it early, do not explain it.
- His fight is by timetable: everything he does is announced and punctual to the second; you win by making him late.
- Birdie, when she sees him: "I put up a PLAQUE for you." Arthur: "I saw it. I didn't want to be a bother."
- The finale is Opening Day: Otis brings Number 9 in, the shutters rise one after the other, and the light of the sea comes into the hall.

## 5. The two of them (runs through all three loops; it is the main story going on, not a side quest)
- **Off the air:** between calls Tess and Nico talk, two to six lines at a time, about ten small moments, in order. Living together now:
  whose drawer, whose records, who gets up first, what they are afraid of. Warm, quick, dry; never sugary.
- **The silent caller:** some nights a line opens and nobody speaks. Only fingers, drumming on something. Birdie said it in Act IV: "Your
  father was a drummer. He was worse." The photograph of 1959 (the player owns it): "Five men in white jackets and a girl in a rose satin
  one." The band in the Big Top lacks a drummer. At the back somebody sits in who leaves before the lights come on. Tess decides what he
  gets, and it is not automatically forgiveness. Nico stands next to her, that is his whole part, and he does it well.
- **100 lamps:** the roof, the two lawn chairs, the whole city lit. *She* asks. She has rehearsed it for the air and cannot say it. He:
  "...Do I have to sign for it?" (her line from the gondola when he said he loved her). Then one photograph more: the wedding.
- Tender, everybody fully dressed, a hug, a kiss, held hands. Scenes can be skipped.

## 6. Canon you must not contradict (the game plays in September 1988, days after Act IV)
Nico Vale, about 23, courier, came home after two years. Tess Navarro, 23, owns Rosie's Records at 41 Kettle Street and runs the
station in it; her mother Rosie died on January 17, 1988, sang "Walk Me West" in the pier's band from 1959 (aged nineteen) to 1969. Walter Moss
wrote the waltz, played piano in Greyline's lift for nineteen years, was fetched out by Nico and Tess (quest harold3). Birdie Strand,
strongwoman 1951 to 1969, lives in the carousel. Georgina Crane, 61, owner of Greyline, born at 41 Kettle Street, was the pier's poster girl
"Georgie", left at twelve on the 6:15 bus in 1939, now sits in a cell; Dot (Lucky Spoon, open since 1938) brings her a plate on
Mondays; table three says RESERVED. GEORGIE. NO RUSH. "Last week she asked for syrup." Her father A. Crane opened the pier in 1928. Mr. Tuck
keeps the ticket house on Seagate Steps ("BACK"). Otis Bell, 78, forty years on Line 4 (1931 to 1971), Number 9 runs again (quest
train4). Kowal leads the Moles ("I'll still be retired when you get back"); the Moles live near Kessler Street. Duke cooks, Rhea and
Lou Pike sell fish, Otto runs the foundry floor, Jett runs a rooftop club for kids, Mae Okafor trains at Benny's, Big Mo has the arcade,
Officer Price clears old cases, Mara and Eli Reyes are friends. Sabine Holt, Sergeant Mott, Rook, Quill and Fell are out of the game
(in custody). The Chain Dogs are off the Old Quarter for good. American spelling. No real brands, games, films, books. Harold is a
fortune-telling walrus in a glass box, SPEAKS IN CAPITALS. Read how people talk in `game/data/dialogue.json` before you write a line.
**Tone:** short sentences, dry jokes, nobody explains a feeling. A box holds at most about 150 characters. A scene has 2 to 10 boxes.

## 7. What the engine can do (do not design against it)
- A **room** is one painted picture, 640 to 1920 units wide (320 u fill about the height of the screen, 480 to 640 u its width), walked left to
  right between y 218 (back) and y 344 (front); it can have **moods** (whole other light) and **states** (painted patches switched by flags),
  animated strips (steam, crowds, birds, water), props, doors, exits. A person is 48 u high. New rooms are made with Blender from Python
  (`tools/scenery`, see its README and ART_DIRECTION): seven at most for all three loops (landing, bore, four stations, Big Top).
- Waves: 2 to 6 fighters at once; archetypes brawler, flanker, blocker, heavy, weapon, thrower of eight gangs (dogs, rats, yard, saints,
  grays, moles, desk, strands) and the new inspectors, tiers 1 to 8; errands (a fighter walks to a spot and works until hit); named fighters with extra
  health and their own weapon; allies that fight along; Tess with her bat (Double Play); an escorted person; warned danger zones on the ground (strips and
  rings that hit, push, launch: tide, jets, rolling things); darkness with a light that follows; breakables; pickups; a clock and a second line at the top of the
  screen; toasts; big words; result cards; one text box with two to four answers.
- Bosses: any beaten boss can be fought again; a new one needs a brain script (as in `game/scripts/act4/boss_*.gd`).
- Controls on the iPad: a stick on the left; PUNCH, KICK, JUMP, GUARD, ACTION on the right. Every fight can be won with PUNCH alone or KICK alone.
- Progress: level cap 30 (XP to the next level: 40 * L^1.5 + 20); a normal player ends the story at about level 18; 18 to 30 is
  about 55,000 XP. Repeatable things pay XP as a **share of the present level's bar**, cash by level (model: `courier.gd`).
- Saves must stay compatible; nothing may break a run of the main story.
- Web: everything new goes into a fourth later file (`later4.pck`), at most about 30 MB, so be careful with pictures: a figure is about
  0.4 MB, a room 1.5 to 2.5 MB, a track of music about 1 MB.
- Hats: a small picture on the head anchor of a figure works in every pose. So **hats** are cheap: for lieutenants, circus guests, and as prizes
  for Nico (a miner's helmet, a motorman's cap, a traffic cone, a crown ..). Prize counter on the Midway, paid with fair tickets from all three loops.

## 8. Where to look (paths under /home/user/backsteet-oath)
`docs/ACT_FOUR.md` (how a design looks here; ids, tables, numbers), `game/scripts/act4/README.md` (how scenes are made), `game/data/*.json`,
`game/scripts/autoload/courier.gd` (repeatable jobs), `story.gd` about 2134 to 2440 (the ladder), `chains.gd` (night run 833 ff.),
`game_state.gd`, `game/scripts/core/room.gd`, `ui/map_menu.gd`, `ui/journal_menu.gd`, `ui/hud.gd`, `tools/scenery/ART_DIRECTION.md`.
Never `grep -r` through `tools/scenery` (9 GB of cache): use `git grep -n <pattern> -- <paths>`. (The five design files, the art book and the three critics were written from this brief; they lie beside it.)
