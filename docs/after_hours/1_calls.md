# NIGHT CALLS (designer 1, ids `nc_*`)

**How to read it.** Units as in `docs/ACT_FOUR.md`: screen 640x360, a person 48 u, people walk between y 218 and y 344, 60 ticks are one second. B F K H W T mean brawler, flanker, blocker, heavy, weapon man, thrower. **T** is the tier of the foes, **H** the heat (0 to 10). JSON blocks are data for `game/data/calls.json`, ready to paste; every text is final. "(5)" means: the picture of it belongs to designer 5.

## 1. One page

Kettle Street After Dark, 1620 AM, midnight to three. Tess has three lines. Somebody rings, Nico goes. A call is two to four minutes, one clear thing to do, one joke, one line at the end, and the next line is blinking already.

**The idea to fight for.** The men who still make trouble are the ones **nobody ever told to go home**. The mascot was never paid. The shift boss works until four, and the works clock stopped at twenty to four. The corporal was to be relieved in March. The night watch took one nap and woke up alone in the dark. In every district one of them wears a ridiculous hat (the lieutenant, chapter 9). Nico beats him, and then he gives him the one thing nobody gave him: a place. **The third lamp of each district is kept by the man who was the trouble there.** From then on he stands under it, is useful, and rings the show himself: "Long-time trouble, first-time caller."

**What makes "one more" for hours**
1. The next card is printed on the NEXT CALL button before the last man has stopped falling. One tap and Nico is on the bus.
2. A show has nine calls, 12:00 to 2:40, sign-off at 3:00. The clock on the board says how many are left.
3. Nine kinds that ask for nine different things; 53 calls whose callers have a new problem the second time; 11 twists; 8 men in hats, who come back; 12 odd calls that each leave something behind in the city.
4. Heat per district, with a best mark on the map.
5. Being slow is not punished. When Tess's record is over and he is still out there, she has to fill the air herself, and that is worth hearing.

**The nine kinds, the men in hats, the odd calls**

|id|Name on the card|In one line|Minutes|Record|XP of the bar|Tickets|
|-|-|-|-|-|-|-|
|`clear`|CLEAR THE CORNER|two groups; drop the loud one and the rest lose heart|2.5|110 s|12%|2|
|`shutter`|MIND THE SHOP|keep a shutter whole until the record ends|2|100 s|10%|2|
|`paint`|BRUSHES DOWN|three men paint three walls at once; stop them letter by letter|2.5|110 s|12%|2|
|`chase`|AFTER HIM!|run a thief down through two or three streets|2|80 s|10%|2|
|`duel`|YOU AND HIM|one man in a ring of his mates, with a house rule|2|90 s|10%|2|
|`dark`|THE LIGHTS ARE OUT|a black street, three breakers that hum|3|150 s|15%|3|
|`walk`|SEE ME HOME|bring somebody home from lamp to lamp|3|150 s|15%|3|
|`carry`|THIS SIDE UP|both hands full of something that breaks|3|150 s|15%|3|
|`haul`|PUT THAT BACK|they are carrying a home into a van; bring it back|3|140 s|15%|3|
|`hat`|SOMEBODY IN A HAT|a lieutenant|4|200 s|25%|5|
|`odd`|ODD CALL|no fight, one minute|1|none|6%|1|

What the beaten men pay by themselves comes on top (about 8% of the bar at level 18).

## 2. When, and where

**Opens** with flag `nc_open`, set at the end of designer 4's first scene in the booth (`int_records`, first visit with `tess_roof_done | tess_truth_told | act4_done`). From then on the board opens at the booth (x 235, ACTION "THE BOARD"), from the pause menu and from the map.

|District|Lines light up from|Story stage at that point|
|-|-|-|
|`old_quarter`|`boss_duke`|open at the start|
|`canal_market`|`boss_pikes`|open at the start|
|`ironworks`|`boss_otto`|open at the start|
|`neon_mile`|`boss_jett`|open at the start|
|`underline`|`boss_kowal`|`tess_raid`, playable from `floodgate`|
|`floodgate`|`boss_sabine`|`warehouse`|
|`boardwalk`|`boss_birdie`|`a4_uptown`|
|`uptown`|`act4_done`|after the ending|

So 22 calls and 6 odd calls are there before Act III: the place to grind.

**No show** (the board opens, all lamps dark, one line instead of cards):

|When|The line on the board|
|-|-|
|`tess_raid`|the board cannot be opened|
|`a4_pier`, `a4_tower`, `a4_fair` (Tess is at his side)|"BACK TOMORROW. T." on a paper cup, and nothing else|
|`quiet_streets()`|["tess","neutral","All three lines are dark. Leave it. Nights like that don't grow on trees."]|
|a parcel job, a ladder bout, the Cup, an escort, a night run is running|["tess_radio","neutral","One thing at a time, Vale. Finish that one. The lines will still be here."]|
|a fight is going on; inside Rook's warehouse and inside Greyline's tower|the button is gray|

## 3. The board

**How often.** There is no timer. While the lines are open three cards lie on the board, and the moment a call ends the next line lights up. In the open city Tess mentions it: after 90 s in a street without a fight or a scene, once per street and at most twice an hour, one of her `nudge` lines (12.1), and the lamp next to the pause button blinks for 8 s. The city has no clock: taking a call makes it midnight, STAY HERE makes it what it was.

**Three cards** (two on the very first board), each at least 180x210 logical px, all of it one button. On a card, from top to bottom: district (color and lamp shape of its string (5)), kind (name and icon), headline, the word about the crew, reward (the piece of the XP bar it fills, dollars, tickets), flames if the district has heat, and a small lamp if this call can light one.

**The three roles**

|Card|What it is|
|-|-|
|1, *the lamp*|the open district with the fewest burning lamps (then the one longest not visited), and in it exactly what is missing: lamp 3 due: the hat (from 12:40 on); lamp 2 missing: a call of the district's own kind; else a call not played yet. With all 24 burning: the district with the lowest best heat|
|2, *the other one*|another district, another kind, none of the last two kinds played|
|3, *the surprise*|an odd call, if the last one is at least 4 calls ago (chance 25%, at 1:00 always); else the **hot line**, if a district has its three lamps (that district at H+2, one twist more, pay x1.25, red card); else like card 2|

Rules for all: no district twice, no kind twice, never the place of the last call, never a caller of the last eight calls. Calls never played come before played ones. The dice are seeded with the number of calls taken, so closing the game changes nothing.

**Calls not taken.** After every call one of the two others stays (marked "still holding"), the other one hangs up, and the paper strip of the board prints how it ended without him: the call's `gone` line. It always ended well. The neighbors did it. Nothing is lost, the call comes back later.

**The clock of a show.** `nc_show` runs from 0 to 8 and stands on the board as 12:00, 12:20, 12:40, 1:00, 1:20, 1:40, 2:00, 2:20, 2:40.

|Slot|Rule|
|-|-|
|12:00, 12:20|no hot line, no hat|
|1:00|card 3 is an odd call|
|2:40|LAST CALL: card 1 is a hat if any district has one due (chapter 9), or somebody who found the hat (chapter 7); otherwise the hot line. Whatever he takes pays x1.5|
|3:00|**sign-off**: 15% of the bar, 3 tickets, `nc_shows` +1, her closing line (12.4), and the board starts again at 12:00|

A show has no end in real time: STAY HERE, saving, switching off keep the slot. Each call won in a row within a show adds 4% XP and cash (at most +32%). A lost call sets this bonus to 0, not the clock.

**The first three calls are fixed**, because they teach: board one has two cards, `nc_oq_suds` (its record lasts 70 s, five men down are enough for the second bell) and `nc_oq_ball`; whichever is left stays for board two, next to `nc_cm_anchor`; board three always has `nc_odd_cat` (and then 1:00 has no odd call in this show). Whoever plays the first two has lit his first lamp after six minutes.

**The word about the crew** is honest. It names the mix, and players learn to read it:

|Mix|Fighters per group of three|The word on the card|From level|
|-|-|-|-|
|`m1`|B B F|"Nothing clever. All elbows."|1|
|`m2`|F F T|"Quick ones. Don't blink."|1|
|`m3`|B H B|"One of them is a wardrobe."|10|
|`m4`|T T B|"They throw things."|1|
|`m5`|W W B|"They brought tools."|1|
|`m6`|K T K|"They hide behind each other."|12|
|`m7`|B W K, then H F T|"A bit of everything."|14|

A fourth man is one more of the first letter.

## 4. A call from tap to tap

|Ticks|What happens|
|-|-|
|0|tap on a card: `phone_click`, the card grows, the picture goes black in 18 ticks, `bus_arrive`|
|18|the two boxes of the call stand on black (portrait: the caller's, or the lamp of the line). The street loads behind them. Two taps, or hold to skip|
|after the last box|caption "Bus is outside." (12.1), `bus_door`, `change_room(room, "x:<at>")`, 24 ticks of fade-in|
|+40|Nico has control. Hint line of the kind (first three times only), HUD on|
|..|the call|
|T0|the condition is met: `do_hitstop(14)`, big word "HANDLED.", whoever still stands walks off|
|T0+50|if a lamp is due: the lamp scene (8.2), 240 ticks, a tap ends it|
|then|**the three ticks**, below|

From tap to control at most 9 s, from the last blow to the next tap 2 s.

**The three ticks** are one sheet (5) that slides in from below; nothing on it needs a tap.
1. *Result* (ticks 0 to 90): the three bells ring one after the other, 20 ticks apart (`desk_bell`), lit or dark, three words under each. The XP bar fills.
2. *One line* (tick 90): the caller's `end` line, next to the lamp of his line.
3. *Next call* (tick 130): the left button **is** the next card (headline, kind, district, reward), under it NEXT CALL. The right button: STAY HERE. A narrow strip above them, OTHER LINES (2), opens the whole board. All three work from tick 40 on.

STAY HERE: the night fades out of the street in 60 ticks, its own people come back on the next visit. Caption: ["tess_radio","neutral","I'll put a long one on. Come home when you're ready."]

**Where the two of them talk** (scenes: designer 4). A moment plays when NEXT CALL is pressed, before the bus, and can be skipped; if the call just finished was one of `nc_odd_fourteen`, `nc_odd_harold`, `nc_odd_glove` or a hat, it waits for the next one.
- *Off the air*: after won call number 2, 4, 7, 10, 14, 18, 22, 27, 32, 38.
- *The silent caller*: after won call number 6, 12, 20, 30. It is a line that blinks on the board without a card; the board itself opens only afterwards.

## 5. Rules for all kinds

**Night.** Every call plays at night, in streets the player knows by day or at dusk: `Story._night` (story.gd 678) with the street's `night` from 8.3 as `light`, one glow (radius 70, 0.7) at each of its `pools`, and a light of radius 110 around Nico where `night` is under 0.6. The district's string of lamps (5) hangs over it and glows. The Midway and Seagate Steps are used in their mood `open` and not darkened.

**The street belongs to the call:** `Story.busy = true`, all waves of the room are marked done as in `Chains._paint_wall`, exits locked except where the kind says otherwise ("Not yet. Somebody's on the line."), shops closed, passers-by gone.

**Foes.** T = `clampi(2 + (level - 6) / 4, tier of the district, 8)` + H. Above 8 every step gives 12% more health and 6% more power. Crews are named in table 8.1; the gang sheets are the shipped ones. At most two sheets per group and three per call, so Nico, Tess and one named man always fit into six.

|H|Standing at once|Attackers at once|
|-|-|-|
|0 to 2|3|2|
|3 to 6|4|3 from H 4|
|7 to 10|5|3|

**The loud one.** Every group has one man in a hat (three pictures for all gangs: bobble hat, propeller cap, party hat), 1.4 times the health, and he shouts. When he falls first, every man of his group under 60% health goes home at once ("I'm only here because of him."), and the others are half as eager. They pay their full XP either way.

**The record.** While he is out she plays one record; its length is the par time of the call. HUD second line: a small black disc and `1:12`. When it is over the music stops, the street is suddenly quiet, and Tess has to fill the air: a caption from 12.1 every 900 ticks. Nothing is lost but the second bell.

**Three bells.** 1: handled. 2: before the record ended. 3: the care bell of the kind. The second and the third are worth 10% cash each; all three one ticket more. The best result of every call is kept.

**Losing.** Knocked out, or the kind's own way to lose. Nothing is taken. The screen goes dark, no defeat menu (a branch like the ladder's in `world.gd` 473), Nico stands at the stop with full health, and the sheet says THE LINE WENT DEAD. Two buttons: TRY AGAIN (same call, H one lower), STAY HERE. If at least half was done it still pays a third of the XP. Two lost in a row: the next board offers no hot line.

**Relaxed:** records, warnings and stun times x1.35.
**Level 30:** the XP share is paid as money, $25 per minute, times heat.
**Money:** `minutes x 12 x (1 + level / 20) x (1 + 0.15 H)`.
**Nobody gets stuck:** `room.patience` stays on; every kind below has an end by itself; whoever closes the game in a call wakes at the stop of that street with the call back on the board as card 1.
**One button is enough:** every kind can be won with PUNCH alone and with KICK alone. Where ACTION is named, a blow does the same.

## 6. The kinds

For each: what it asks, what stands on the screen, what the thumb does, how it ends, the care bell, and form B. **Form A** is played the first two times a kind is won, from then on A and B take turns.

### 6.1 `clear`: CLEAR THE CORNER
- *Start.* Nico gets off 260 u away from group 1 (3 men, H 3+: 4). They have not seen him; they are busy with their **pastime**. They notice him at 150 u, after a hit, or after 300 ticks.
- *Rule.* Group 1, then group 2 (one man more) from both sides as soon as one man of group 1 is left. H 5+: a third group of 3.
- *HUD.* `CORNER 0/7`; the loud one wears his hat and a shout every 240 ticks.
- *Thumb.* Look for the hat behind the others, get to him, and half the fight walks home. The pastime is a thing to use once:

|Pastime|What stands there|One use|
|-|-|-|
|`cards`|a crate as a table, coins on it|lift and throw it; $8 fall off|
|`radio`|a radio on the ground, playing the show|a blow changes the station: all of them hold their ears, 90 ticks|
|`grill`|an oil drum with sausages|ACTION: two sausages (15% health each); a blow: it rolls through the lane (`LaneHazard` strip, `front` 220)|
|`ball`|a basketball|any blow sends it down the lane at 300 u/s, knocks down the first two|
|`lean`|they lean on a door|the first blow at one of them lets all of them fall over|
|`work`|they shovel nothing into nothing|the shovels lie about as weapons|
|`queue`|they stand in line|works like the Front Desk's queue: a shoulder charge bowls through it|

- *Won.* Everybody down or gone. *Lost.* Only knocked out.
- *Care bell.* LOUD ONES FIRST.
- *Form B, two corners.* The groups stand at both ends of the street, 900 u apart. The one he does not visit gets one man more every 1200 ticks (at most two).
- *Engine.* `spawn_enemy` with `hold`, `Story._fight` sides, `prop.on_hit`, `Projectile` kind `roll`. New: "loses heart" (`Story._walk_off` for an enemy, counted as down).

### 6.2 `shutter`: MIND THE SHOP
- *Rule.* The shutter has 100%. Every second man is a basher (`errand` `bash`, 60 ticks, `again`, spots door x -14 and +14): each stroke 3%, weapon man 5%, heavy 8%. A hit breaks his errand and he fights. One man comes every 420 ticks (H 5+: 330), from both ends in turn.
- *HUD.* `SHUTTER 82%` and the disc; the shutter itself bends in four steps (decal).
- *Thumb.* Stay near the door. Nobody within 70 u: ACTION at the shutter, BRACE, 45 ticks, he puts his back against it: +8%, up to 90.
- *WINDOW!* Every 720 ticks somebody upstairs shouts it, a gold ring (44x18) appears 90 to 130 u beside the door for 80 ticks, then what the shop has in plenty comes down: whoever of them stands in it lies flat (12% of his health). Nico only gets wet. Lure them. Suds: wet towels. Fong: soup. Tool store: a sack of bolts. Lost Property: umbrellas, from the hatch. Bait: a bucket of minnows.
- *Won.* The record ends; whoever stands lets the shutter be. *Lost.* 0%.
- *Bells.* 2: EIGHT MEN DOWN (here the record is the clock; form B: ten). 3: SHUTTER OVER 70%.
- *Form B, two doors.* Both shutters of the call (`x`) with 60% each, 250 to 480 u apart; the bashers change sides every 900 ticks and the owner shouts which.
- *Engine.* `errand`, `LaneHazard.ring` (look `gold`, `team` enemy), `Chains._paint_wall` for the arrivals.

### 6.3 `paint`: BRUSHES DOWN
- *Rule.* Three painters at three walls, each with a bucket. Errand `letter`, `again`: a whole word takes 1500 ticks, the letters evenly spaced (HALF PRICE one every 167, TOLL one every 500). The first letter of each word is already on the wall when he arrives. One hit stops a painter and he fights; left alone for 600 ticks he goes back to his wall. When all three are down: *second coat*, two painters and a guard of the crew's mix. A guard of two stands at the middle wall from the start.
- *HUD.* The three words fill up as they are painted: `H A _ _ _`, one under the disc for each wall.
- *Thumb.* Run. Decide which wall first. A thing thrown from afar stops a brush as well; the bucket next to him is a weapon (throwable `bucket`): whoever gets it over his head walks about blind for 90 ticks and hits everybody.
- *Won.* All painters down with at least one word unfinished. *Lost.* Three finished words.
- *Care bell.* NO WORD PAST ITS MIDDLE.
- **What stays.** The first letter always stays, and the owner finishes the word in his own way. HALF PRICE becomes HOME, CLOSED becomes COME IN (8.4). Eight words on eight walls, for good.
- *Form B, ladders.* The middle painter stands on a ladder (`crew_ladder`), out of reach. Any blow at the ladder brings him down.
- *Engine.* `errand`, `seek_spot`, `prop.on_hit`, decals per letter (one alphabet picture for all gangs, tinted).

### 6.4 `chase`: AFTER HIM!
- *Rule.* The thief starts 150 u ahead with the loot on his shoulder and runs the `route` of the call (chapter 10). His speed is 0.90 of Nico's running speed, for 90 ticks after a hit 1.15. A blow or a grab from behind is a **hold**: he falls (40 ticks), loses something (his cap, a shoe, his jacket) and runs on. The third hold is the end.
- *HUD.* `LEAD 45 FT` (3 u are one foot), second line what he has: `HE HAS THE TUBA`.
- *Thumb.* In a chase the stick alone runs (no double tap). Every 240 ticks he throws something back along the lane: JUMP over it or change the lane (`LaneHazard` strip, `front` 220, `jump` 12, `warn` 70). At one and two thirds of every street after the first, one of his mates stands in one lane.
- Streets change at the exit; the lead goes along (at most 260 u).
- *The end of the street.* The last street is a dead end. There he turns round with two mates. His health there is 1.6 times a flanker's, minus a third for every hold.
- *Won.* Third hold, or down in the dead end. *Lost.* Lead over 420 u for 300 ticks.
- *Care bell.* THREE HOLDS, before the dead end.
- *Form B, hide and seek.* In the last street but one he has vanished. Three covers are marked (barrel, crate, door). Every 120 ticks the right one gives a sign (a sneeze, a shoe, a honk). A blow at the right one is a free hold; behind a wrong one sit pigeons, a mate, or two people who say "Occupied!"
- **Each thief is different** (`quirk` in the call): `honk` the loot sounds at every step and hit; `wheels` on a bicycle, 1.05 of Nico's speed, never changes the lane, and every 420 ticks the anchor pulls him over, 60 ticks; `reads` he looks into the book and walks into a lamp post every 300 ticks, 50 ticks; `feathers` a trail that stays; `polite` at every third of a street he stops for 40 ticks, lets a passer-by go first and says "Pardon me."
- *Engine.* `errand` with waypoints and `speed`, `world.change_room`, `LaneHazard`. New: `player.always_run`, thief carried over between rooms.

### 6.5 `duel`: YOU AND HIM
- *Rule.* `set_arena(ring - 170, ring + 170)`. Six mates stand around (NPCs on two gang sheets: four behind at y 222, one at each end). Whoever is driven into the last 20 u gets pushed back in by them, 70 u, 14 ticks: both of them.
- *The man.* Named, 3 times the health of his kind, one **habit** (table in chapter 10). His big blow is announced with a shout 40 ticks ahead.
- *Every 900 ticks somebody cheats:* a foot at the edge (strip 40 u wide, warn 70, trips) or a weapon thrown in, which falls in the middle and belongs to whoever is quicker.
- *HUD.* The bar with his name. Second line the **house rule**, drawn by lot: NO JUMPING, NO GUARD, NO THROWS, HANDS ONLY, FEET ONLY, SHAKE HANDS FIRST (ACTION in front of him within 5 s). Breaking it costs the bell and a "BOO!", nothing else.
- *Won.* At 10% he sits down and holds out his hand; ACTION shakes it (+$10). H 4+: two of the mates do not accept the result. *Lost.* Only knocked out.
- *Care bell.* HOUSE RULE KEPT.
- *Form B, next.* Three men one after the other, each 1.2 times, without a break.
- *Engine.* `set_arena`, `spawn_npc`, `spawn_enemy` with `name`, `hp_mult`, `attacks`, `min_hp`.

### 6.6 `dark`: THE LIGHTS ARE OUT
- *Rule.* The street is black (`set_darkness` at 0.35 of its `night`), Nico carries a light of radius 110 (150 with Norris's candle). Three breakers (prop `breaker_box`) are hidden at three of the places in 8.3. ACTION or any blow throws one: a third of the street comes back with a thump (0.55 of its `night`, 0.78, all of it).
- *Finding them.* They hum: `neon_buzz_loop` grows from 600 u on, HUD `LIGHTS 1/3` with a second line `HUM` and up to five strokes; every 150 ticks a spark that is seen from 320 u.
- *Who is there.* Two men at each breaker. In the dark they only see him within 60 u, and **in the dark their blows hit each other** (half damage). One of the two has a flashlight, so he is a moving spot. They call: "Who's that?" "Me." "Which me?" When a breaker is on, one of them walks to switch it off again (`errand` `switch`, 120 ticks).
- *Won.* Three on and everybody down. *Lost.* Only knocked out.
- *Care bell.* NONE WENT OUT AGAIN.
- *Form B, the false hum.* A fourth thing hums (`hum` of the call). By dice two men jump out of the dark next to it, or nobody does.
- *Engine.* `set_darkness`, `add_follow_light`, `prop.on_hit`, `act4/crew.gd` breakers. New: `room.dark_brawl` in `hittables_for`.

### 6.7 `walk`: SEE ME HOME
- *Rule.* The passenger walks to his door by himself (900 to 3000 u, 50 u/s). Nobody can be hurt: he has five **nerves**. A man who touches him costs one; he jumps back 60 u and is left alone for 180 ticks. More than 260 u behind Nico he waits by himself.
- **From lamp to lamp.** Under a burning lamp (36 u to both sides, the pool of light is bright) nobody touches him. ACTION within 60 u of him: WAIT HERE, again: COME ON. So: park him under a lamp, clear the dark stretch, fetch him.
- *HUD.* `NERVES` with five dots, second line `WAITING` or `COMING`.
- *Foes.* Three groups, 2, 2 and 3, in the three widest gaps between two `pools` along the path. One of each goes for the passenger (`seek_spot`), the others for Nico.
- *Won.* He is at his door. *Lost.* No nerves left: "I'll take the bus!"
- *Care bell.* NOT ONE NERVE.
- *Form B, the short cut.* Halfway a lamp goes out as he comes near: that stretch has to be walked side by side.
- **Each passenger is different** (`trait`):

|`trait`|What he does|
|-|-|
|`asleep`|walks 34 u/s, never stops, WAIT HERE does not work: the way has to be clear before he comes. Three nerves, HUD `HE'S STILL ASLEEP`|
|`coldfeet`|turns round every 240 u; ACTION: "Other way."|
|`corpse`|whoever of them comes within 40 u sees her face and runs for 120 ticks, each man once|
|`measures`|stops at four marks for 100 ticks and writes it down|
|`gaps`|stops at every joint of the bridge; ACTION: ARM, 60 u side by side, both slowly|
|`big`|hides behind Nico, which does not work; when he is frightened he jumps, and everybody within 60 u falls over (four nerves in this draft; built with five, like the others)|
|`odette`|has an umbrella and hits a man herself every 360 ticks; the dots are called PATIENCE|

- *Engine.* `npc.gd` `escort`, `follow`. New: mode `home` (walk to x, wait, come on), touch instead of damage.

### 6.8 `carry`: THIS SIDE UP
- *Rule.* From A to B with both arms full. Hit in the front or knocked down: one **crack** of three. ACTION sets it down and picks it up. On the ground one man of every group goes for it (`errand` `kickit`, 90 ticks: a crack). On a **shelf** (bench, crate, step; two per street, gold ring) nobody touches it.
- *Thumb.* With full arms PUNCH is a shove with the hip and KICK a kick, 60% of the damage each; GUARD turns his back (no crack, 4% of his health); no jump. Walking 0.85, running only where the thing allows it. So: to the shelf, down with it, fight, on.
- *HUD.* The thing with its own count (`CANDLES 75`), second line the disc.
- *Foes.* Three groups, 2, 2 and 3, at 25%, 55% and 80% of the path; they step out at 180 u.
- *Won.* At the door. *Lost.* Three cracks. *Care bell.* NOT ONE CRACK.
- **Each thing is different** (`thing`):

|`thing`|Its count|Its nature|
|-|-|-|
|`cake`|CANDLES 75, 50, 25|60 ticks of running blow out 25|
|`clock`|LATE 11, 9, 5 MIN|strikes every 900 ticks; whoever is within 400 u comes to look|
|`plates`|PLATES 31, 22, 9|two quick turns within 30 ticks: a crack|
|`ship`|MASTS 3, 2, 1|every man who comes within 60 u for the first time stops for 60 ticks: "How'd you get it IN there?"|
|`tomato`|LEAVES 3, 2, 1|may be run with, and may be set down anywhere: nobody wants to be the one who steps on it|
|`lobster`|TEMPER 3, 2, 1|pinches whoever stands in front within 24 u: 30 ticks|
|`swan`|SWAN, GOOSE, DUCK|melts: a crack by itself at 2:00 and 2:50|

- *Form B, two trips.* Two things; the second waits on a shelf, and somebody has seen it.
- *Engine.* `weapons.json` `carry`, `errand`. New: the weapon flag `gentle` (set down instead of throw, shove, cracks).

### 6.9 `haul`: PUT THAT BACK
- *Rule.* Four men carry six pieces out of a door into a van (`van`, `van_ramp`), one after the other: loaded 44 u/s, two men on a big piece 30 u/s, empty 80 u/s. Hit one and he drops it. A dropped piece lies there; with nobody within 90 u for 120 ticks somebody of the house runs out and carries it back in. Two guards stand at the van.
- *Reinforcements.* Whenever a mover is down another climbs out of the van, eight in all.
- *HUD.* `IN THE VAN 1/6`; each piece shouts its name when it falls ("LOU'S STOOL!").
- *Thumb.* The big pieces first. Banging at the back of the van (4 blows, once every 300 ticks) lets one piece slide out again.
- *Won.* All eight movers and both guards down. *Lost.* With the fourth piece in, the engine starts: `THE VAN LEAVES IN 10`. Whoever bangs one out in time stops it.
- *Care bell.* THE VAN IS EMPTY.
- *Form B, two doors.* The van stands in the middle, pieces come from both sides.
- *Engine.* the errand `shred` of the Paper Trail (`records.gd`) with `box`, `prop.on_hit`.

### 6.10 Twists

One twist from the third call on in 50% of the calls, H 1+ always one, H 4+ two. The card says so in one line.

|id|The line on the card|What changes|Not with|
|-|-|-|-|
|`rain`|"It's raining on both of you."|`RainLayer`; whoever is knocked down slides 40% farther, stopping takes 8 ticks longer|`underline`, foundry, `floodgate` (always rains)|
|`tess`|"Long record. I'm coming with you."|Tess and her bat (`bat(room)`), four things to throw lie about: Double Play. The record lasts 240 s. Every fifth call at the latest|`duel`, `walk`, `hat`|
|`sleepers`|"There's a baby asleep. Finally."|four windows; breaking a thing, throwing a man or a can is a noise, five noises and the baby is awake: the care bell is gone. Father at the window: "Thank you. THANK you."|`shutter`|
|`shy`|"One of them only came for the ride."|he stands aside with his hands up and does not count. Left alone, he goes home at the end and leaves $20. Hit: "Ow. Fair."|`duel`|
|`big`|"One of them had to duck under the awning."|one heavy with 1.6 times the health|level under 10|
|`roofs`|"They're coming over the roofs."|half of them jump down (wave key `drop`, 45)|`underline`, `bw_midway`|
|`fog`|"You can't see the street from the street."|foes farther than 170 u are gray shapes; mist over the ground|only `canal_market`, `floodgate`, `boardwalk`|
|`payday`|"They've been paid."|three times the cash, every second one has a weapon|-|
|`window`|"The whole street's at the window."|five hits in a row: somebody throws something useful (8% health, a broom, bottles), at most every 600 ticks|`dark`|
|`friend`|"You've got company."|from `act3_done`: an old friend fights along for 40 s (8.1, `Story._spawn_ally`)|`duel`, `hat`|
|`street`|the district's line, 8.1|the thing in the ground of that street wakes up|where 8.1 has none|

## 7. Heat

Heat belongs to a district and starts when its three lamps burn.
- A call won there: H +1, a hot line +2, up to 10. Lost: -2, never under 0. It never cools by itself.
- `best` is the highest H at which a call was won; the map shows it as a flame with a number (5). It survives New Game+, H starts again at 0.
- Pay (XP share, cash) x(1 + 0.15 H).

|H|What is new, on top of the tier|
|-|-|
|1|always one twist|
|3|one man more in every group|
|4|two twists; a third attacker|
|5|the man under the third lamp helps, once per call, 25 s: "Not on my street."|
|6|**somebody found the hat**: at 2:40 (and every sixth call in the district) a stranger wears a hat like the lieutenant's and fights with his tricks. The real one stands by and comments (9.3)|
|7|the next group comes when one man is left; five stand at once|
|8|warnings 15% shorter, never under 48 ticks (strips never under 70)|
|10|the RED LINE: all calls of the district are form B, records 10% shorter; the card burns|

## 8. The eight districts

### 8.1 Who is there

|District|Crew, name on the bar|Sheets|Why they are still out at one in the morning|
|-|-|-|-|
|`old_quarter`|Street Team|`dogs_*` with a yellow paper cap (hat)|paid by the coupon, forty thousand coupons left. The Chain Dogs are off these streets for good; these are other men|
|`canal_market`|Wharf Rats|`rats_*`|they kept the bridge tolls and the bicycles|
|`ironworks`|Yard Boys|`yard_*`|a night shift that does not exist|
|`neon_mile`|Neon Saints|`saints_*`|still waiting to be discovered|
|`underline`|Moles|`moles_*`|find it too bright now|
|`floodgate`|Gray Jackets|`grays_*`|nobody relieved them|
|`boardwalk`|Inland Strands|`strands_*` with a straw boater (hat)|cousins, twice removed. Birdie's own people are friends|
|`uptown`|Front Desk|`desk_*`|their last week, and they want to finish well|

`Preview.district_gang` is not used for calls; the crew comes from this table.

**The twist `street`**, one per district, only in these rooms:

|District|Rooms|The line on the card|What happens (`LaneHazard`, team: everybody)|
|-|-|-|-|
|OQ|`oq_kettle`, `oq_brickrow`|"The 1:10 bus is late, and making up for it."|strip y 318-344 over the whole street, `front` 420 from the west, `warn` 110 with `bus_horn`, every 900. Launches; a foe loses 12% of his health, Nico 6|
|CM|`cm_gate`, `cm_pier`|"Somebody dropped the fish."|three patches 90x16 around the middle; whoever runs over one or is knocked down on it slides 70 u. Walking is safe|
|IY|`iy_gate`|"There's a cart loose on the front rails."|strip y 320-344, `front` 260 from the east, `warn` 90 with `chain_rattle`, every 780. Launches, 15% / 8|
|NM|`nm_marquee`, `nm_arcade`|"Harbor Cabs has a new driver."|strip y 318-344, `front` 380, from both sides in turn, `warn` 110 with `car_pass`, every 840. Launches, 12% / 6|
|UL|`ul_station`, `ul_tunnel`|"The pipes are in a mood."|rings 40x14 under three spots around Nico, `warn` 72 with `valve`, every 420. 5% / 4, thrown back 60 u|
|FR|`fr_pumpstation`|"Gate 1 opens when it feels like it."|strip x 780-960, all lanes, `warn` 90 with `alarm`, every 900, 120 ticks long. Pushes 160 u to the east, knocks down foes|
|BW|`bw_under`|"The tide's coming in. It always does."|the `tide` of the room|
|UP|`up_plaza`|"The fountain's on a timer. Nobody knows whose."|the `jets` of the room|

**Shouts, men who go home, friends** (bubbles, at most 60 characters; one every 240 ticks, never twice in a call):

```json
{"shouts":{
"old_quarter":["Two for one! You're the one!","We're not closed, we're BETWEEN BURGERS!","Take a coupon! TAKE IT!","I get paid by the pocket!","Have a Brightside day! Or else!"],
"canal_market":["Everything here fell off a boat. You're next.","That's a toll bridge. That's a toll puddle.","Nobody TOLD us to stop!","Give us the bike! ...Where's your bike?","We were here before the water!"],
"ironworks":["You can't stop a shift! It's a SHIFT!","Hard hat area! How hard's your head?","I've got nineteen hours in already!","Somebody's paying for this! ...Somebody is, right?","Clock in or get out!"],
"neon_mile":["Not the hair!","Is this the radio? Are we ON the radio?","I'm somebody! I'm nearly somebody!","You're standing in my light!","Say my name right! It's got a Z!"],
"underline":["Topsider! He smells of weather!","Put that light OUT!","I can hear your shoes!","It was nice and dark in here!","Who left the stairs open?"],
"floodgate":["This area's closed! ...Which area is this?","I'll have to report this! ...To who?","Papers! Any papers!","We were told to hold! Nobody said what!","I've had the same sandwich since June!"],
"boardwalk":["We were removed for ARTISTIC reasons!","We're the ORIGINAL cousins!","Is that the sea? It's bigger than we said!","Catch me, Wendell! ...Wendell?","And for our next trick: you!"],
"uptown":["It is my last week, sir. I'd like to finish well.","Your complaint has been heard, sir. By me.","One moment, sir. ...Now, sir.","Mind the step, sir. I am the step.","Might I take your coat, sir? With you in it?"]},
"home":["I'm only here because of him.","He had the bus money!","My mother said home by two.","Well, that's my evening.","I never liked the hat.","Good night. ...Sorry. Habit."],
"friends":{
"old_quarter":{"ally":["duke"],"in":[["duke","happy","Heard it on the radio! Leave some for me, delivery!"]],"out":[["duke","happy","That's my break over! I've got pans!"]]},
"canal_market":{"ally":["rhea","lou"],"in":[["rhea","neutral","Lou! Left side!"],["lou","angry","I'm ALWAYS left side!"]],"out":[["lou","surprised","Who's watching the stall? ...Rhea? Who's watching the stall?"]]},
"ironworks":{"ally":["otto"],"in":[["otto","neutral","On time."]],"out":[["otto","neutral","And under budget."]]},
"neon_mile":{"ally":["jett"],"in":[["jett","happy","Delivery Boy! You started without me!"]],"out":[["jett","neutral","I was never here. Tell everybody I was here."]]},
"underline":{"ally":["kowal"],"in":[["kowal","neutral","I was having tea."]],"out":[["kowal","neutral","It'll still be warm."]]},
"floodgate":{"ally":["price"],"in":[["price","neutral","I'm off duty. This is me, off duty."]],"out":[["price","neutral","I'll need you to forget the last forty seconds."]]},
"boardwalk":{"ally":["strands_heavy"],"in":[["strand_ed","neutral","Excuse me. Sorry. Excuse me."]],"out":[["strand_ed","happy","Good night, everybody. Sorry."]]},
"uptown":{"ally":["mae"],"in":[["mae","happy","Benny can't sleep. He sent me instead."]],"out":[["mae","happy","Right hand UP, Vale! He says hi!"]]}}}
```

Officer Price has no fighter's sheet: she stands at the edge and blows her whistle every 300 ticks, and every foe within 200 u stands still for 60.

### 8.2 The three lamps

|Lamp|Lights when|
|-|-|
|1|two calls of any kind won in the district (odd ones count)|
|2|the district's **own call** won with two bells or more (marked `"own":true` in chapter 10)|
|3|the lieutenant of the district has fallen (his card comes when 1 and 2 burn, or after four calls won there)|

|Lamp|Room, x|Who signs|His line (bubble)|
|-|-|-|-|
|`nc_lamp_oq1`|`oq_kettle` 870|Suds & Duds|"Does it need washing?"|
|`nc_lamp_oq2`|`oq_kettle` 1350|Mrs. Somers|"Leave it on. He'll find it."|
|`nc_lamp_oq3`|`oq_brickrow` 1000|Norbert Pym|"It's just a lamp? I don't have to BE the lamp?"|
|`nc_lamp_cm1`|`cm_gate` 580|Mr. Fong|"Lamps fix everything! Except Wharf Rats."|
|`nc_lamp_cm2`|`cm_gate` 990|Mr. Amsel|"It will come on eleven minutes late."|
|`nc_lamp_cm3`|`cm_canalwalk` 960|Barney Crisp|"No charge."|
|`nc_lamp_iy1`|`iy_spur` 620|Hank|"It'll outlast the crane."|
|`nc_lamp_iy2`|`iy_gate` 1350|the apprentice|"I've got TWO keys now!"|
|`nc_lamp_iy3`|`iy_gate` 285|Sig Olsen|"Dusk to dawn. Look at that. It's got an END."|
|`nc_lamp_nm1`|`nm_marquee` 1120|Rosa|"Good. Fewer of you will walk into things."|
|`nc_lamp_nm2`|`nm_arcade` 500|Lacey|"It's mine. Pip gets to hold the ladder."|
|`nc_lamp_nm3`|`nm_marquee` 1390|Johnny Encore|"I'll stand still, then."|
|`nc_lamp_ul1`|`ul_tunnel` 345|the man with the tomato|"It'll think it's the sun."|
|`nc_lamp_ul2`|`ul_station` 870|Otis Bell|"Forty years I kept a lamp. Nobody ever had me sign for one."|
|`nc_lamp_ul3`|`ul_station` 1270|Norris|"It hums. I like that it hums."|
|`nc_lamp_fr1`|`fr_pumpstation` 640|Gus|"Salt laughs at regular bulbs. This one's off a boat."|
|`nc_lamp_fr2`|`fr_pumpstation` 1465|Josie, six, in crayon|"I can do the J."|
|`nc_lamp_fr3`|`fr_pumpstation` 965|Corporal Binns|"Good evening. ...I'm practicing."|
|`nc_lamp_bw1`|`bw_under` 120|Little Ed|"I counted it. One."|
|`nc_lamp_bw2`|`bw_midway` 1235|Cousin Gabby|"Ladies and gentlemen... a BULB!"|
|`nc_lamp_bw3`|`bw_steps` 970|Reggie Strand|"I'm going to hold it with BOTH hands!"|
|`nc_lamp_up1`|`up_velvet` 470|the tenant and her aunt|"Bring a chair."|
|`nc_lamp_up2`|`up_velvet` 85|the tailor of No. 2|"I'll take it up an inch."|
|`nc_lamp_up3`|`up_plaza` 1355|Mr. Lisle|"For how many? ...Everybody. Very good, sir."|

**The lamp scene**, 240 ticks, before the result sheet; from tick 60 on a tap ends it:

|Tick|Picture|
|-|-|
|0|HUD off, `focus_camera` glides to the lamp (45 ticks). Is it in another street: 12 ticks black, that street, 12 ticks up|
|45|the keeper walks into the dark place under it, a pencil behind the ear|
|60|he signs a card on his knee (`paper`), his line as a bubble|
|120|`lamp_on`; glow radius 0 to 90 in 30 ticks; the string (5) catches it, `windows_on` in the nearest house|
|150|he looks up. Nobody says anything|
|240|the sheet|

### 8.3 The streets

`night` is the `light` of `Story._night`. `pools` are the lit places (lamp posts and doors, 36 u to both sides): glow at night, safe spots in `walk`, no foes in them at the start. `shelves` are for `carry`. `breakers` are the places for `dark`. x in screen units.

```json
{"oq_kettle":{"night":0.55,"stop":150,"pools":[113,280,460,733,960,1030,1380,1520],"shelves":[1270,1460],"windows":[[1345,120],[1407,120],[1470,120]]},
"oq_brickrow":{"night":0.55,"pools":[118,200,450,640,912,980,1240,1400,1540],"shelves":[265,822,1130]},
"oq_chainlot":{"night":0.55,"pools":[190,380,712,1165],"shelves":[1165]},
"cm_gate":{"night":0.42,"stop":120,"pools":[110,190,500,660,990,1210,1320,1530],"shelves":[832,1373],"breakers":[190,560,910,1373]},
"cm_canalwalk":{"night":0.42,"pools":[50,150,510,750,960,1195,1250,1820],"shelves":[510,1195],"breakers":[230,510,680,1195,1430,1700]},
"cm_pier":{"night":0.42,"pools":[200,315,520,1132],"shelves":[60,520]},
"iy_gate":{"night":0.80,"stop":100,"pools":[285,500,660,1000,1350,1460],"shelves":[380,1180]},
"iy_spur":{"night":0.80,"pools":[300,550,968,1150,1500,1680,1810],"shelves":[620,1530],"breakers":[300,720,1290,1690]},
"iy_foundry":{"night":0.80,"pools":[600,720,955,1250],"shelves":[400,955]},
"nm_marquee":{"night":0.85,"stop":120,"pools":[235,290,490,760,965,1120,1390,1500,1690],"shelves":[620,1240]},
"nm_arcade":{"night":0.85,"pools":[100,260,500,800,1290,1415,1520],"shelves":[676,1200],"breakers":[290,690,890,1270,1560]},
"nm_backalley":{"night":0.80,"pools":[320]},
"nm_rooftops":{"night":0.85,"pools":[170,405,850,1185,1340]},
"ul_station":{"night":0.80,"pools":[160,250,500,730,1000,1175,1392],"shelves":[260,1000],"breakers":[100,340,870,1120,1330,1470]},
"ul_tunnel":{"night":0.80,"pools":[210,345,580,935,1185,1560,1810],"shelves":[700,1100]},
"fr_bridge":{"night":0.70,"stop":120,"pools":[120,400,650,900,1010,1400]},
"fr_pumpstation":{"night":0.70,"pools":[430,640,965,1280,1465,1783],"breakers":[60,430,780,1155,1640]},
"fr_dockgate":{"night":0.70,"pools":[195,420,640,1048,1240]},
"bw_steps":{"night":1.0,"stop":1130,"pools":[28,300,710,850,970],"shelves":[90,520]},
"bw_under":{"night":0.75,"pools":[120,420,760,1049,1250],"shelves":[620,300]},
"bw_midway":{"night":1.0,"pools":[610,760,870,1000,1235,1560,1770],"shelves":[1300,1700],"breakers":[650,1080,1560]},
"up_velvet":{"night":0.85,"stop":1620,"pools":[85,240,307,533,723,1010,1285,1495],"shelves":[620,1390]},
"up_incline":{"night":0.85,"pools":[60,480,900],"shelves":[480]},
"up_plaza":{"night":0.85,"pools":[290,700,1240,1420,1700],"shelves":[1180,700]}}
```

Of `breakers` with more than three places the dice take three, at least 350 u apart. In `fr_bridge` the joints are at 440, 880, 1320 (50 u wide, painted; nobody falls in).

### 8.4 The eight words

When a paint call is won for the first time, the finished word stays on its first wall for good (decal `nc_word_*`, flag `nc_word_<district>`). In later calls the letters under it are washed off at the end, 60 ticks.

|Room, x|They came to write|They got to|It says now|Who finished it, how it looks|
|-|-|-|-|-|
|`oq_chainlot` 190|HALF PRICE|H|HOME|the kids, four colors, the O is a ball|
|`cm_gate` 450|TOLL|T|a street lamp|Kiki. The T is the lamp in her mural now, somebody leans on it|
|`iy_spur` 150|AUCTION|A|AGNES|the fitter, gold leaf, ruler-straight|
|`nm_marquee` 750|SAINTS|S|SORRY IT TOOK SO LONG|Sal the pizza man, small, getting smaller to the right because he ran out of wall|
|`ul_tunnel` 1180|KEEP OUT|K|KETTLE'S ON|three Moles under supervision, very even|
|`fr_pumpstation` 1440|NO ENTRY|N|NICO|Josie, chalk, next to him a figure taller than the house|
|`bw_steps` 650|CLOSED|C|COME IN|Birdie, white paint, crooked|
|`up_velvet` 130|PRIVATE|P|PULL UP A CHAIR|the tailor, copperplate|

## 9. The eight men in hats

### 9.1 What they have in common

- **One idea each.** The trick of his hat is the fight. He has no more than two blows of his own besides it.
- Health 280 x the factor of the tier (a brawler has 40); his two men come with him, two more at two thirds and at one third of the bar, three standing at most (H rules on top). Boss bar with his name, the hat as its icon.
- No blow of his has less than 36 ticks of warning, none does more than 9 (at tier 1).
- The last blow knocks the hat off (30 ticks of slow motion); it turns in the air and lands in front of Nico: `pickup`, the hat goes to the shelf (5). The men look at each other and go home.
- **Then one gesture, one button.** He sits on the curb and says what nobody told him. The big ACTION button shows a word (`ZIPPER`, `CLAP`, `SALUTE`); nothing goes on until the thumb does it, and any of the five buttons will do. That is the end of every hat call, and it is never skipped by accident: the tap that skips boxes does not press it.
- Then the lamp scene (8.2), then the sheet. From the next visit on he stands under his lamp, day and night, without the hat, and has a **service** once per show and three things to say, in turn.
- After `act4_done` all eight come to designer 4's evenings if he calls for them (`nc_keeper_<district>`).

|District|Name, bar|Sheet, weapon|Hat (on the head anchor)|Room, arena|The gesture|His service, once per show|
|-|-|-|-|-|-|-|
|OQ|Norbert Pym, THE BURGER|`dogs_blocker`, road sign|a foam hamburger, 46x40 u, four layers|`oq_brickrow` 860-1380|ZIPPER|pie: 25% health|
|CM|Barney Crisp, THE ADMIRAL|`rats_weapon`, broom|an admiral's hat folded from a newspaper|`cm_canalwalk` 750-1170|WIPE IT OFF|a dollar back for every crossing, 10 a visit|
|IY|Sig Olsen, OVERTIME|`yard_heavy`, wrench|a hard hat with a steam whistle and a chain|`iy_gate` 180-760|PULL IT|stamps the card: next call +10% XP|
|NM|Johnny Encore, THE LAST ACT|`saints_flanker`, none|a mirror ball, he looks out of a hatch|`nm_marquee` 1120-1680|CLAP|a soda: full Focus|
|UL|Norris, NINE CANDLES|`moles_heavy`, shovel|a miner's helmet with nine candles, so much wax that it looks like a cake|`ul_station` 900-1500|SCREW IT IN|a candle: light 150 in the next dark call|
|FR|Corporal Binns, THE PASSWORD|`grays_blocker`, baton|a traffic cone|`fr_pumpstation` 640-1280|SALUTE|soup: 40% health|
|BW|Reggie Strand, TWICE REMOVED|`strands_brawler`, later a mallet|a top hat; the second time there is a lobster on it|`bw_steps` 330-1240|PULL HIM UP|one fair ticket|
|UP|Mr. Lisle, YOUR TABLE|`desk_brawler`, a tray|a napkin folded into a swan|`up_plaza` 1000-1500|SIT DOWN|three other lines on the board|

### 9.2 One by one

**OQ. Norbert Pym, THE BURGER.** The mascot of the Brightside Grill. He was hired by telephone.

|Trick and blows|Ticks|What it does|
|-|-|-|
|foam|always|a blow from the front does 20% and pushes Nico back 30 u. The finisher of a combo, a blow from behind, a throw, a thrown thing count in full. With every quarter of the bar a layer tears off (BUN, LETTUCE, PATTY, BUN); he is faster after it (56, 70, 86, 104 u/s), and happier|
|he turns|40|the way to his back|
|TWO FOR ONE|48 warning|two pushes with the foam, 90 u each, 40 ticks apart, 7|
|the sign|36|a swing, reach 52, 6|

One button: every finisher counts. The torn layers stay on the ground as cushions: whoever is thrown onto one bounces once more.

**CM. Barney Crisp, THE ADMIRAL.** He kept the toll for people who never came to collect it.

|Trick and blows|Ticks|What it does|
|-|-|-|
|the line|errand, 30|he draws a chalk line across the bridge where he stands, two at most, a new one every 600. Nico steps over it: "-$1", "That's a DOLLAR!", and two mackerel fly along his lane (strip, `warn` 70, 5). Jumping over it is free|
|he pays too|90|when a blow drives him over his own line he stops, counts coins and is open, damage x1.5|
|low sweep|36|jump over it, 6|
|long push|48|70 u, 5|

One button: every knockdown carries him 60 to 80 u, so he keeps paying. At the end the money comes back, all of it.

**IY. Sig Olsen, OVERTIME.** He is off at four. The works clock behind him stopped at twenty to four when the others walked out.

|Trick and blows|Ticks|What it does|
|-|-|-|
|the whistle|50, every 700|he pulls the chain. Done: shift change, his men trot off and two fresh ones come (three times at most). Hit while he pulls: "pfft", every man sits down for his break, 150 ticks, he too for 60|
|wrench from above|48|ring 30x12, 9|
|SAFETY FIRST|48|runs 120 u with his head down, 7; into a floodlight mast: 90 ticks dizzy|

One button: any hit stops the whistle.

**NM. Johnny Encore, THE LAST ACT.** An act goes off when they clap. Nobody clapped.

|Trick and blows|Ticks|What it does|
|-|-|-|
|the finale|90 dark, every 600|the street goes dark, the dots of the ball drift over the ground and gather where he will come down (ring 44x16, `warn` 72, 9)|
|the bow|80|after every landing he bows and waits for applause: open, x1.5|
|spin|36|6, both sides|
|three quick slaps|36|3 each|

One button: he is fast (110 u/s), but he always bows.

**UL. Norris, NINE CANDLES.** The Moles' night watch. The note on the hammock says WAKE ME IF THEY COME. All the bulbs of the station lie around him.

|Trick and blows|Ticks|What it does|
|-|-|-|
|candles|always|the station is at 0.25; the light is his hat: radius 230 with nine, 25 less with each. With every eighth of the bar one goes out. **He never leaves his light.** In the dark Nico is safe from him and has only his men there, who hear him at 60 u|
|shovel swing|36|7|
|shovel on the ground|60|ring 50x18, 9|
|five candles|once|he fights faster and calls out the number after each blow|
|one candle|-|the fight is over. He holds both hands around it. Blows do nothing any more|

One button: he stands in the light like on a stage, any combo reaches him.

**FR. Corporal Binns, THE PASSWORD.** He was to be relieved in March.

|Trick and blows|Ticks|What it does|
|-|-|-|
|the lever|errand 45, every 700|at the post between the gates (x 965). He calls it: "Gate ONE!" (815-925) or "Gate TWO!" (1000-1105). The water shoots across all lanes for 120 ticks (`warn` 90), carries everybody 160 u and knocks them down: his men and him as well|
|the lever is for everybody|-|ACTION or a blow at it does the same. A hit breaks his errand|
|guard|-|from the front only a finisher opens it, 60 ticks|
|baton|36|6|

One button: stand on the far side of the gate he calls; he walks through the water himself every second time.

**BW. Reggie Strand, TWICE REMOVED.** Birdie put him out twice. He came back twice.

|Trick and blows|Ticks|What it does|
|-|-|-|
|everything twice|24 apart|each of his blows comes a second time, in the same lane. After the second he is open, 60 ticks|
|first act|60% of the bar|top hat. Slap 36, 6; run 48, 90 u, 6. At its end a blow sends him over the rail (`Story._over_the_rail`), `splash`, HUD `REMOVED: ONCE`, 240 ticks of nothing|
|second act|40%|he comes up the beach stairs (x 300), wet, a lobster on the hat, with the mallet of the striker: ring 40x14, `warn` 60, 9, twice. Where he drips, people slide|
|second end|-|over the rail again. Two hands come up on the rail|

One button: guard or walk away twice, then hit.

**UP. Mr. Lisle, YOUR TABLE.** The maitre d' of the Crown. He has set a table on the Plaza, white cloth, one candle, two chairs (x 1240).

|Trick and blows|Ticks|What it does|
|-|-|-|
|"After you, sir."|90|he bows and does not begin. A blow now does 25% and is answered after 24 ticks with the tray, 4. Nobody hits him for 90 ticks (moving and guarding are allowed): he has to begin himself, three quick steps, he misses, 120 ticks open, x1.5|
|the course|48|from two thirds on a waiter brings a covered dish and he throws the cover along the lane, 6|
|his men|-|stand in line and wait until he has finished|

After three answered blows the hint line says LET HIM GO FIRST. One button: slower, still won (the blows during the bow count).

```json
[{"id":"nc_hat_oq","kind":"hat","room":"oq_brickrow","at":820,"x":[1120],"arena":[860,1380],"who":"alvarez","card":"A burger as big as a door",
"air":[["alvarez","surprised","There's a hamburger on Brickrow Lane, mijo. As big as a door. It's shouting at my hens."],["tess_radio","happy","A hamburger. Bellwether, I have waited my whole career for this call. Nico, bring napkins."]],
"comes":["nc_norbert","happy","Welcome to Brightside! You're our one thousandth customer! Nobody has ever been so sorry!"],
"mid":["My bun! There's a DEPOSIT on that!","That was the lettuce. ...That's better, actually.","There's AIR in here!"],
"falls":[["nc_norbert","sad","They said, wear it till we call you. ...Nobody called."],["nc_norbert","sad","And I can't reach the zipper."]],"act":"ZIPPER",
"after":[["nc_norbert","surprised","...It's cool out. When did it get cool out?"],["nico","neutral","Go home, Norbert."],["nc_norbert","sad","They never paid me. Not one Friday. What do I tell my mother?"],["nico","neutral","Tell her you've got a lamp. This one needs somebody."],["nc_norbert","surprised","...Do I have to wear anything?"]],
"end":["alvarez","happy","He came and apologized to the hens, mijo. One by one. Nobody ever apologized to them before."],
"later":[["nc_norbert","happy","Pie? It's Dot's. It's real. I cry a bit every time."],["nc_norbert","neutral","I still say 'Have a Brightside day.' On the bus. People move away."],["nc_norbert","happy","My mother came to see the lamp. She brought a chair. She thought I was in insurance."]]},
{"id":"nc_hat_cm","kind":"hat","room":"cm_canalwalk","at":560,"x":[960],"arena":[750,1170],"who":"townb","card":"A dollar for the footbridge",
"air":[["townb","angry","I've crossed that footbridge for thirty years. Tonight a man in a paper hat wants a dollar. And fifty cents for looking at it."],["tess_radio","neutral","Don't pay him, sir. And don't look at it. Nico, the Mill Cut Bridge has an admiral."]],
"comes":["nc_crisp","angry","Halt! This bridge is one dollar! Looking at it is fifty cents, and you've BEEN looking!"],
"mid":["That's a DOLLAR!","One dollar. To me. From me. ...I'll need a receipt.","No running on the toll!"],
"falls":[["nc_crisp","sad","...Fine. No charge. Don't tell the bridge."],["nc_crisp","neutral","It's all in the tin. Every dollar. They said, stand here, we'll come by for it on Friday."],["nico","neutral","Which Friday?"],["nc_crisp","sad","...They didn't say which."]],"act":"WIPE IT OFF",
"after":[["nc_crisp","surprised","That's four thousand crossings in there. What do I do with four thousand crossings?"],["nico","neutral","Give them back. One at a time. There's a lamp to see by."]],
"end":["townb","happy","I went across and back. Twice. For nothing. I don't even live on the other side."],
"later":[["nc_crisp","neutral","One dollar. Thank you for crossing. Three thousand nine hundred and something to go."],["nc_crisp","happy","A lady went over it eleven times today. I think she's saving up."],["nc_crisp","neutral","You can look at the bridge. Looking's on the house."]]},
{"id":"nc_hat_iy","kind":"hat","room":"iy_gate","at":60,"x":[420],"arena":[180,760],"who":"hank","card":"Nobody goes home till four",
"air":[["hank","neutral","There's a fella at the gate with a steam whistle on his hat. Got nine men workin'. He says nobody goes home till four."],["tess_radio","surprised","Hank, that clock's been stopped at twenty to four since you all walked out. ...Oh no. Nico, somebody has to tell him."]],
"comes":["nc_olsen","angry","Nobody goes home before four! It's twenty to! It's been twenty to since TUESDAY!"],
"mid":["Shift change! Fresh men! Where do they all COME from?","That's... that's break! Ten minutes! Everybody sit!","You're late, new guy! You're ALL late!"],
"falls":[["nc_olsen","neutral","What time is it, kid?"],["nico","neutral","What does the clock say?"],["nc_olsen","sad","Twenty to four. I'm off at four. It's been a very long twenty minutes."]],"act":"PULL IT",
"after":[["nc_olsen","surprised","...That's four."],["nico","neutral","That's four. Go home, Mr. Olsen."],["nc_olsen","sad","I don't know how you do just the one shift."],["nico","neutral","There's a lamp here. On at dusk, off at dawn."],["nc_olsen","surprised","And then it STOPS? ...That's the best shift I ever heard of."]],
"end":["hank","happy","He had the stew. Now he's asleep on my bench with his boots off. Nobody blow nothin'."],
"later":[["nc_olsen","happy","Give me your card. ...There. On time. You don't know what that does for me."],["nc_olsen","surprised","I went home. I've got a kitchen. Did you know I've got a kitchen?"],["nc_olsen","happy","Dawn comes EVERY day? And I get to leave every time?"]]},
{"id":"nc_hat_nm","kind":"hat","room":"nm_marquee","at":1060,"x":[1390],"arena":[1120,1680],"who":"nc_lowlight","card":"The last act won't leave",
"air":[["nc_lowlight","neutral","The Low Light. Our last act won't leave. He's got a mirror ball on his head, and he's taken the sidewalk. People are crossing over."],["tess_radio","neutral","Is he any good? ...Say no more. Nico, go and get him off."]],
"comes":["nc_encore","happy","Ladies! Gentlemen! Delivery boys! You may clap... NOW!"],
"mid":["...Nobody? Tough street.","And for my LAST number! Again!","Is this thing on? It's on my HEAD, it must be on!"],
"falls":[["nc_encore","sad","...Was I good? Be honest. No. Don't."],["nico","neutral","It's over, Johnny. You can go off."],["nc_encore","sad","An act goes off when they clap. That's the rule. I've been on since August."]],"act":"CLAP",
"after":[["nc_encore","surprised","...Oh."],["nc_encore","happy","Thank you. You've been... Thank you. Good night."],["nico","neutral","There's a lamp over the door. It needs somebody under it."],["nc_encore","surprised","Is it a follow spot?"],["nico","neutral","It doesn't follow anybody."]],
"end":["nc_lowlight","happy","He's holding the door for us now. He bows to everybody. Some of them go out and come in again."],
"later":[["nc_encore","happy","One soda, on the house. Don't clap. ...You can clap a little."],["nc_encore","neutral","They go in sad and they come out singing. I hold the door. I've got the best seat there is."],["nc_encore","happy","A moth did eleven minutes under here last night. I clapped. Somebody has to."]]},
{"id":"nc_hat_ul","kind":"hat","room":"ul_station","at":820,"x":[1270],"arena":[900,1500],"who":"otis","card":"All my bulbs, and nine candles",
"air":[["otis","neutral","Somebody's taken every bulb off my platform, and he's sitting at the far end with all of them. And candles. On his hat."],["tess_radio","neutral","Candles. On his hat. ...Nico, when you get there, leave the big light on."]],
"comes":["nc_norris","angry","That's close enough! These are MINE! I counted them! Nine!"],
"mid":["Seven! Seven's fine! Seven's a LOT!","Five! That's... that's still plenty!","Two. I had two when I was little. Two's all right."],
"falls":[["nc_norris","sad","...Don't. Please. It's the last one."],["nc_norris","sad","I was the night watch. WAKE ME IF THEY COME. It's on the note. I woke up, and everybody was gone."],["nico","neutral","Somebody came, Norris. I'm waking you."]],"act":"SCREW IT IN",
"after":[["nc_norris","surprised","...It hums."],["nico","neutral","They all hum."],["nc_norris","neutral","Could you stay a minute? Just till I'm used to it."],["nico","neutral","I've got a minute."]],
"end":["otis","happy","Every bulb's back. He handed them up to me one at a time. He'd polished them."],
"later":[["nc_norris","neutral","Take a candle with you. I can spare one. I've got a lamp now."],["nc_norris","happy","I've changed the note. It says NIGHT WATCH, WIDE AWAKE. It's mostly true."],["nc_norris","neutral","When I can't sleep I count it. One. ...I like that it's one. You can't lose count."]]},
{"id":"nc_hat_fr","kind":"hat","room":"fr_pumpstation","at":560,"x":[965],"arena":[640,1280],"who":"pump_clerk","card":"He wants the password",
"air":[["pump_clerk","surprised","There's a Gray Jacket at the flood gates with a traffic cone on his head. He wants the password. There is no password."],["tess_radio","neutral","Has anybody told him it's over? ...Nobody. Of course nobody. Nico, go and tell him."]],
"comes":["nc_binns","angry","Halt! Password! ...No! That was YESTERDAY'S password!"],
"mid":["Gate ONE!","Gate TWO!","That is NOT the password! That is a FIST!"],
"falls":[["nc_binns","sad","...Permission to be relieved, sir? It's been since March."]],"act":"SALUTE",
"after":[["nico","neutral","You're relieved, Corporal."],["nc_binns","surprised","...Who's relieving me, sir?"],["nico","neutral","Nobody. It's over. But there's a lamp here, if you like standing."],["nc_binns","neutral","And what do I do if somebody comes?"],["nico","neutral","Say good evening."]],
"end":["pump_clerk","happy","He said 'Good evening.' A year I went through that gate, and nobody ever said good evening."],
"later":[["nc_binns","neutral","Good evening, sir. There's soup. It's regulation. I added carrots."],["nc_binns","surprised","A lady said good evening BACK, sir. There's nothing about that in the book."],["nc_binns","neutral","I kept the cone, sir. For parking."]]},
{"id":"nc_hat_bw","kind":"hat","room":"bw_steps","at":1130,"x":[850],"arena":[330,1240],"who":"birdie","card":"Reggie. Again",
"air":[["birdie","neutral","Reggie's on my Steps again, dear. He's a cousin, twice removed. I removed him myself, both times."],["tess_radio","happy","Then it's Nico's turn, Birdie. He does a very nice removal."]],
"comes":["nc_reggie","happy","Ladies and gentlemen! The REAL Strands! Accept no imitations! Especially not Auntie!"],
"mid":["And once AGAIN!","That's ONCE! It's always TWICE!","There's something on my hat, isn't there."],
"falls":[["nc_reggie","sad","...Removed again. You'd think I'd be used to it."]],"act":"PULL HIM UP",
"after":[["birdie","neutral","You're dripping on my Steps, Reginald."],["nc_reggie","sad","I'm going, Auntie. I know the way."],["birdie","neutral","You'll stay right there and hold that lamp. You always held it well, dear. It's everything else you drop."],["birdie","neutral","I've put you down for Sundays."],["nc_reggie","surprised","...In PEN?"]],
"end":["birdie","happy","He's in my kitchen in a blanket, dear. He's removed three slices of cake."],
"later":[["nc_reggie","happy","Here, a ticket. Auntie says it's all right. I ASKED this time."],["nc_reggie","surprised","It's still in pen. I go and look at it every morning."],["nc_reggie","happy","I haven't been removed in nine days! That's my record! It was my record yesterday, too!"]]},
{"id":"nc_hat_up","kind":"hat","room":"up_plaza","at":960,"x":[1240],"arena":[1000,1500],"who":"mags","card":"He's asking if they've booked",
"air":[["mags","neutral","The Crown's shut, and nobody told the maitre d'. He's set a table on the Plaza. He's asking people if they've booked."],["tess_radio","neutral","Have they? ...No. Nico, you have a table at two o'clock."]],
"comes":["nc_lisle","neutral","Do you have a reservation, sir? No? Then allow me to have one. About you."],
"mid":["After you, sir.","If sir insists...","The soup, sir. It is coming to you directly."],
"falls":[["nc_lisle","neutral","...Your table is ready, sir. It has been ready for some time."],["nico","neutral","Who's it for?"],["nc_lisle","sad","A party of two, eight o'clock. Nobody rang to cancel."]],"act":"SIT DOWN",
"after":[["nc_lisle","surprised","...I have never sat at one, sir. One sees the whole Plaza from here."],["nico","neutral","There's a lamp by the pond. It needs somebody who's good at waiting."],["nc_lisle","neutral","And for how many is the lamp, sir?"],["nico","neutral","Everybody."],["nc_lisle","happy","...I shall need a larger book."]],
"end":["mags","neutral","He ate my soup. Sitting down. First time I ever saw that man sit. Then he folded the napkin."],
"later":[["nc_lisle","neutral","The three lines do not please, sir? Allow me to bring you three others."],["nc_lisle","neutral","A party of four ducks, sir. They had not called ahead. I found them something by the water."],["nc_lisle","happy","A gentleman asked for a quiet corner. I gave him the Plaza. He was very moved, sir."]]}]
```

**The gestures, tick by tick**

|Word|What is seen and heard|
|-|-|
|ZIPPER|a zipper sound, 40 ticks; the last bun falls to both sides; a thin man in a T-shirt stands in it, steam rises from him|
|WIPE IT OFF|Nico's shoe goes over the chalk line, three strokes with three taps (`paper_slide`); the white cloud drifts off over the water|
|PULL IT|the whistle, long, 120 ticks (`whistle` at half pitch). Every Yard Boy in the street stops, looks up, puts his shovel down and walks to the bus. In the background one window after the other goes out|
|CLAP|every tap is one clap of Nico's. After the third a window claps along, after the fifth the street (`applause`, 180 ticks). Johnny takes the ball off to hear it|
|SCREW IT IN|Nico on tiptoe under the empty socket, three quarter turns with three taps, `lamp_on`. The note WAKE ME turns yellow in the light. Nico sits down next to him for 90 ticks|
|SALUTE|Nico does it badly. Binns does it perfectly, 60 ticks, and then his arm comes down like something that has been up since March|
|PULL HIM UP|two hands on the rail, three pulls, a wet cousin lies on the planks; the lobster walks off by itself|
|SIT DOWN|Nico sits down at the table. 120 ticks. Then Mr. Lisle pulls out the other chair, looks around, and sits down as well. The candle. That is the party of two|

**Mr. Lisle's ducks.** From his lamp on four ducks swim on the pond of the Plaza (x 1310-1400, `WATER BY APPOINTMENT`), one large, three small, 6 u/s, and turn round when Nico comes. He has them in the book.

**Crisp's tin.** The number on it counts down from 4,000 with every crossing. At 3,900 he says: ["nc_crisp","happy","That's a hundred. At this rate I'm an honest man in eleven years."]

### 9.3 Somebody found the hat

From H 6 on (chapter 7) a stranger has picked up a hat like it. The same trick, 80% of the health, and **he wears it wrong**: one number of the trick is turned round. The real one is on the telephone and later at the edge of the fight; he cannot watch it.

```json
[{"id":"nc_old_oq","kind":"hat","of":"nc_hat_oq","name":"THE OTHER BURGER","card":"Somebody found a bun","wrong":"back to front: the foam protects his back, his front is bare",
"air":[["nc_norbert","neutral","Long-time trouble, first-time caller. Norbert. I was the burger. There's men at my lamp, and one of them's got a bun."],["tess_radio","surprised","Somebody found a bun. Nico, the lunch rush is back."]],
"say":"He's got it on BACKWARDS! The lettuce goes in FRONT!","end":["nc_norbert","neutral","I showed him where the zipper is. He cried. We had pie."]},
{"id":"nc_old_cm","kind":"hat","of":"nc_hat_cm","name":"THE VICE ADMIRAL","card":"TWO dollars for a bridge","wrong":"two dollars, both lines at once, and he forgets to step over them himself: he pays every time",
"air":[["nc_crisp","angry","Admiral Crisp, retired. Some kid's on my bridge in my hat, charging TWO dollars. Two! That's robbery!"],["tess_radio","neutral","Inflation, Barney. He's on his way."]],
"say":"TWO dollars! For a FOOTBRIDGE! I'd never have DREAMED of it!","end":["nc_crisp","neutral","I showed him the tin. I showed him the ledger. He's gone very quiet."]},
{"id":"nc_old_iy","kind":"hat","of":"nc_hat_iy","name":"UNDERTIME","card":"That's MY whistle","wrong":"he blows it whenever he likes, every 300 to 500 ticks, 30 ticks long; at each whistle one man comes and one goes home",
"air":[["nc_olsen","angry","Somebody's blowing my whistle, and it's not even the HOUR! You can't just blow it when you FEEL like it!"],["tess_radio","neutral","He said that with a straight face, folks. Go, Nico."]],
"say":"That's not a shift! That's a PARADE!","end":["nc_olsen","neutral","He'd been up since Monday. I took him home. He's asleep in the kitchen. I've got a kitchen."]},
{"id":"nc_old_nm","kind":"hat","of":"nc_hat_nm","name":"THE UNDERSTUDY","card":"He's wearing it backwards","wrong":"the dots gather on the wrong side: he lands at the mirrored spot on the other side of Nico",
"air":[["nc_encore","sad","It's Johnny. There's a new boy with my mirror ball. He's wearing it BACKWARDS. ...The crowd likes him."],["tess_radio","neutral","Oh, Johnny. Nico, go and give the new boy some notes."]],
"say":"He bowed too EARLY! You WAIT for it!","end":["nc_encore","happy","I clapped for him. He went all red. I told him, that's how it gets you."]},
{"id":"nc_old_ul","kind":"hat","of":"nc_hat_ul","name":"EIGHT CANDLES","card":"He only lit eight","wrong":"he does not fight, he runs from Nico and his men stand between; it ends at three candles, or when he is driven under Norris's lamp",
"air":[["nc_norris","sad","It's Norris. Somebody's got a hat like mine, with the candles. He only lit eight. He must be so scared."],["tess_radio","neutral","...Go easy on him, Nico. Norris, stay by your lamp."]],
"say":"Over here! It's light over here! There's room!","end":["nc_norris","happy","There's two of us now. We take turns being awake."]},
{"id":"nc_old_fr","kind":"hat","of":"nc_hat_fr","name":"PRIVATE CONE","card":"He asked ME for the password","wrong":"he opens both gates at once and stands between them",
"air":[["nc_binns","neutral","Corporal Binns, lamp duty. There's a man at the gates in a cone. He asked me for the password. I told him. It's 'good evening.'"],["tess_radio","happy","Best password in town. Nico, go and relieve him."]],
"say":"The left lever is the LEFT gate, sir! It's painted on it!","end":["nc_binns","happy","He's relieved, sir. I did it myself. I had to look up how."]},
{"id":"nc_old_bw","kind":"hat","of":"nc_hat_bw","name":"THREE TIMES REMOVED","card":"He says he's ME","wrong":"every blow comes three times, and the third one misses by a lane",
"air":[["nc_reggie","angry","There's a fellow on the Steps saying he's ME! He's been removed three times! That's just showing off!"],["tess_radio","neutral","Four, after tonight."]],
"say":"THREE? It's TWICE! It's in the NAME!","end":["nc_reggie","surprised","He can swim. I never could. I never told anybody."]},
{"id":"nc_old_up","kind":"hat","of":"nc_hat_up","name":"THE SECOND SITTING","card":"The folding is a disgrace","wrong":"he says 'After you' and begins himself after 45 ticks; that is when he is open",
"air":[["nc_lisle","neutral","Good evening, madam. A person is wearing my napkin. The folding is a disgrace. I should like to cancel him."],["tess_radio","neutral","For when, Mr. Lisle? ...For now. Nico, party of one."]],
"say":"One says 'After you,' and then one MEANS it.","end":["nc_lisle","neutral","I have shown him the swan, madam. He can do a boat. It is a beginning."]}]
```

## 10. The calls

53 calls with a fight. `air` is what goes over the air before the bus, `end` stands on the result sheet. From the second time on `again` replaces the first box (with two boxes it replaces both), later the two versions take turns. `gone` is printed on the strip when nobody went. `who` calls; ids that are not in `characters.json` yet are listed in 12.5.

|Field|Meaning|
|-|-|
|`at`|x where Nico gets off. No `stop` in 8.3: he comes out of the dark at `at`|
|`x`|`clear`: place of group 1, second place (group 2 of form B). `shutter`: the shutter, second shutter for form B. `paint`: three walls, the first keeps its word|
|`mix`|crew for the first time (chapter 3); afterwards the dice, among the mixes the level allows|
|`route`, `path`|room, from x, to x, in order. The seams are the exits of `rooms.json`|
|`hide`|form B of `chase`: room, three covers|
|`door`, `van`, `pieces`|`haul`; the first piece and those marked `*` are big (two men)|
|`ring`, `men`|`duel`: middle of the ring; name, sheet, habit of the first, second, third time (form B: all three)|
|`hum`|form B of `dark`: what hums, and is no breaker|
|`own`|the call that lights lamp 2|
|`req`|condition in the language of `GameState.check`, on top of the open district|
|`rec`|length of the record, if it is not the one of the kind|

**Habits** (`men`):

|id|What he always does|
|-|-|
|`drops_left`|after every third blow his left hand sinks: 40 ticks open|
|`wide`|big swings only: warning 60, damage x1.6|
|`shoes`|new shoes. After every blow he looks whether they are still clean, 50 ticks|
|`fish`|before the big blow he throws a mackerel along the lane (strip, `warn` 70, 5)|
|`clinch`|grabs (36) and holds on for 90 ticks; three taps of any button and he lets go|
|`counts`|counts aloud, "One. Two.", and hits on three. Every fourth time he forgets three|
|`threes`|left, left, right. The right one is the big one|
|`threes_back`|right, right, left|
|`crowd`|after a blow that lands he turns round to be cheered: 50 ticks open|
|`thanks`|"Excuse me, sir." 40 ticks before every blow, "Thank you, sir." for every one he takes|
|`blinks`|shuts his eyes when he hits. One lane aside, and he hits a friend|

### 10.1 Old Quarter

```json
[{"id":"nc_oq_suds","kind":"shutter","room":"oq_kettle","at":420,"x":[733,460],"mix":"m1","rec":70,"throws":"wet towels","who":"suds","card":"They want into the laundry",
"air":[["suds","neutral","Suds and Duds. I've got eleven loads drying and a street team at the door. They want to put a coupon in every pocket."],["tess_radio","happy","Hold the door, Suds, he's on the bus. One of those loads is his."]],
"end":["suds","happy","Not one coupon got in. His shirts are done. The gray one used to be white, didn't it?"],
"again":[["suds","surprised","They're back. This time they brought their own laundry. I don't know what to charge them."]],
"gone":"Suds let them in after all. They folded for two hours. Two of them start Monday."},
{"id":"nc_oq_tuba","kind":"chase","room":"oq_brickrow","at":40,"route":[["oq_brickrow",190,1760],["oq_chainlot",0,1165]],"hide":["oq_brickrow",[265,822,1130]],"loot":"THE TUBA","quirk":"honk","mix":"m2","who":"nc_lindqvist","card":"Somebody has my tuba",
"air":[["nc_lindqvist","sad","They took my tuba. Right out of the window. I only ever practice after midnight, when it's quiet."],["tess_radio","neutral","Nobody on Brickrow Lane saw a thing, folks. Nobody on Brickrow Lane is even sorry. He's on his way, Mr. Lindqvist."]],
"end":["nc_lindqvist","happy","It's got a dent. It plays a B flat now. It never did before."],
"again":[["nc_lindqvist","sad","The tuba's gone again. This time they left money. That hurts more."]],
"gone":"The tuba came home by itself. Nobody can run with one for long."},
{"id":"nc_oq_ball","kind":"clear","room":"oq_chainlot","at":300,"x":[690,1165],"pastime":"ball","mix":"m1","who":"lot_kid","card":"They're on our ball court",
"air":[["lot_kid","sad","There's guys on our ball court and they won't give it back. My mom thinks I'm asleep. I'm whispering."],["tess_radio","neutral","Go to bed, kid. He'll win it back tonight, and you can have it at breakfast."]],
"end":["lot_kid","surprised","Did he win? Did he do the thing where he picks a guy up? ...I'm IN bed. I'm calling from bed."],
"again":[["lot_kid","surprised","They're on the court again. One of them's actually good. Can you tell him he can stay?"]],
"gone":"The kid's mother went out there in her slippers. The court is free."},
{"id":"nc_oq_sleep","kind":"walk","own":true,"room":"oq_chainlot","at":1060,"path":[["oq_chainlot",1000,0],["oq_brickrow",1760,0],["oq_kettle",1600,1380]],"trait":"asleep","sheet":"townb","hat":"nightcap","mix":"m2","who":"nc_somers","card":"My husband's sleepwalking",
"air":[["nc_somers","neutral","My husband's sleepwalking again. He's down by the ball court in his good slippers. Don't wake him. He has a meeting at eight."],["tess_radio","neutral","Walk him home, Nico. Quietly. If anybody swings at him, he's never to know."]],
"end":["nc_somers","happy","He's in bed. He says he dreamed about a nice young man hitting people. He says it was very restful."],
"again":[["nc_somers","surprised","He's out again. He's taken the briefcase this time."]],
"gone":"Mr. Somers walked home by himself. He stopped at every crossing and looked both ways."},
{"id":"nc_oq_court","kind":"paint","room":"oq_chainlot","at":560,"x":[190,1060,1330],"word":"HALF PRICE","mix":"m2","who":"lot_neighbor","card":"HALF PRICE, on our wall",
"air":[["lot_neighbor","surprised","We painted a court on the lot. Lines, hoops, everything. They're out there now, writing HALF PRICE across the whole thing."],["tess_radio","angry","That wall's had enough writing on it from people who don't live there. Go, Nico."]],
"end":["lot_neighbor","happy","They got the H done. The kids turned it into HOME. Now they want to paint AWAY at the other end."],
"again":[["lot_neighbor","surprised","The buckets are out again. One of them read the wall and asked me what HOME is selling."]],
"gone":"The whole block came down and stood in front of the wall. You can't paint a whole block."},
{"id":"nc_oq_benny","kind":"duel","room":"oq_brickrow","at":1240,"ring":1475,"men":[["THE YOUNG MAN","dogs_brawler","drops_left"],["HIS BROTHER","dogs_brawler","wide"],["NEW SHOES","dogs_flanker","shoes"]],"who":"benny","card":"I'm being called out",
"air":[["benny","neutral","There's a young man outside my gym, calling me out. I'd go, but I've got my slippers on, and he'd never live it down."],["tess_radio","happy","Stay in, Benny. Nico, keep that right hand up. He'll be at the window, counting."]],
"end":["benny","happy","You dropped it twice. ...Good round, kid. The young man's in here now, hitting the bag. He drops his left."],
"again":[["benny","neutral","There's another one out there. He says he's the first one's brother. Same chin."]],
"gone":"Benny made the young man a sandwich. He's jumping rope in there now."},
{"id":"nc_oq_cake","kind":"carry","room":"oq_kettle","at":460,"path":[["oq_kettle",460,1600],["oq_brickrow",0,1400]],"thing":"cake","mix":"m1","req":"act4_done","who":"dot","card":"Cake for Mr. Abel",
"air":[["dot","happy","Hon, Mr. Abel turns seventy-five tonight. The cake's on my counter, the party's at Benny's, and there's a street team in between."],["tess_radio","surprised","Seventy-five candles, and she's lit them already. Don't run, Nico. And don't breathe out."]],
"end":["abel","happy","Seventy-five! I wished for a good fight and a cake. I saw the fight from the window."],
"again":[["dot","neutral","Mr. Abel says one birthday wasn't enough. He's seventy-five, hon. I'm not arguing with him."]],
"gone":"Dot carried the cake herself, with a skillet in the other hand. Not a candle went out."}]
```

### 10.2 Canal Market

```json
[{"id":"nc_cm_anchor","kind":"chase","room":"cm_gate","at":130,"route":[["cm_gate",280,1600],["cm_canalwalk",0,1920],["cm_pier",0,450]],"hide":["cm_canalwalk",[230,680,1195]],"loot":"AN ANCHOR","quirk":"wheels","mix":"m1","who":"nc_chandler","card":"An anchor. On a bicycle",
"air":[["nc_chandler","neutral","Pell and Daughters, ship supplies. A man's ridden off on our delivery bike. With the delivery on it. It's an anchor."],["tess_radio","happy","An anchor. On a bicycle. Take your time, Nico. He'll want to stop long before he can."]],
"end":["nc_chandler","neutral","We've got the anchor back. The bike's bent. He asked if we were hiring. We're thinking about it."],
"again":[["nc_chandler","surprised","The bike's gone again. We'd taken the anchor off it. He came back for the anchor."]],
"gone":"The man with the bicycle made it as far as the first hill. It wasn't even a hill."},
{"id":"nc_cm_fong","kind":"shutter","room":"cm_gate","at":330,"x":[660,990],"mix":"m5","throws":"soup","who":"fong","card":"Rats at my shutter!",
"air":[["fong","angry","Wharf Rats at my shutter! They want soup! They already owe me for three hundred bowls!"],["tess_radio","neutral","Hold the shutter, Nico. Mr. Fong has a pot and an upstairs window. Stand a little to the left."]],
"end":["fong","happy","Noodles fix everything! From the second floor, they even fix Wharf Rats!"],
"again":[["fong","surprised","They came back with money! For ONE bowl! Two hundred ninety-nine to go, and now they want extra noodles!"]],
"gone":"Mr. Fong opened the shutter and handed them the bill. Three hundred bowls. They ran."},
{"id":"nc_cm_clock","kind":"carry","own":true,"room":"cm_gate","at":990,"path":[["cm_gate",990,1600],["cm_canalwalk",0,1920],["cm_pier",0,200]],"thing":"clock","mix":"m5","who":"nc_amsel","card":"One grandfather clock, gently",
"air":[["nc_amsel","neutral","Clocks Mended. I have a grandfather clock for Miss Hollis. It's been eleven minutes late since 1952. She likes it that way."],["tess_radio","neutral","Don't shake it, Nico. If it gets there on time, she'll send it back."]],
"end":["nc_amsel","happy","Eleven minutes late, on the dot. She cried a little. So did I. Good hands, that boy."],
"again":[["nc_amsel","neutral","Miss Hollis sent the clock back. She says it was only ten minutes late. I've had a word with it."]],
"gone":"Mr. Amsel pushed the clock over himself, in a baby carriage. It struck all the way. People waved."},
{"id":"nc_cm_ring","kind":"walk","room":"cm_gate","at":100,"path":[["cm_gate",130,1600],["cm_canalwalk",0,960]],"trait":"coldfeet","sheet":"townc","hat":"flowers","mix":"m2","who":"nc_groom","card":"She's waiting on the bridge",
"air":[["nc_groom","surprised","I've got a ring, and she's waiting in the middle of the footbridge. There are men all the way there, and I've got my good shoes on."],["tess_radio","happy","The sign says proposals in the middle only, and a rule's a rule. Nico, get him to the middle."]],
"end":["nc_groom","happy","She said yes! She said it to your delivery boy first, it was dark. But then she said it to me."],
"again":[["nc_groom","happy","It's our anniversary. One week. She wants me to do it again, exactly the same, with the men and everything."]],
"gone":"She got tired of waiting and came to him. He'd already knelt. In a puddle. She said yes to all of it."},
{"id":"nc_cm_boats","kind":"dark","room":"cm_canalwalk","at":60,"mix":"m1","hum":"two people in a boat under the bridge, humming the same song","who":"nc_boats","card":"Four boats and no light",
"air":[["nc_boats","neutral","Boats by the Hour. Four couples out on the canal, and somebody's killed the lamps. One of them just told me I have lovely eyes."],["tess_radio","surprised","Do you? ...Never mind. Three breakers, Nico. Bring them in before it gets serious."]],
"end":["nc_boats","neutral","Four boats out, four boats in. Not the same couples. They all seem very happy."],
"again":[["nc_boats","surprised","The lamps are out again. I've got nine boats on the water tonight. Nine! Word got around."],["tess_radio","happy","Three breakers, Nico. Hurry, or I'll have to marry somebody on the air."]],
"gone":"The couples rowed home by ear. There was a lot of 'Is that you?' and a lot of 'No.'"},
{"id":"nc_cm_stall","kind":"haul","room":"cm_pier","at":720,"door":320,"van":1060,"pieces":["THE COUNTER","THE SCALES","THE ICE*","LOU'S STOOL","THE EEL","THE SIGN"],"mix":"m1","req":"act3_done","who":"rhea","card":"Somebody's stealing OUR stall",
"air":[["rhea","angry","Somebody's stealing our stall. Ours. Piece by piece. Do you have any idea how that feels?"],["tess_radio","neutral","Rhea, half this city knows how that feels. He's on his way. Count your fish."]],
"end":["lou","surprised","All back. The counter, the ice, the fish. And two bicycles we've never seen before. We're giving them BACK, Rhea."],
"again":[["rhea","neutral","They're at the stall again. Lou wants to call the police. I've never seen Lou want to call the police."],["tess_radio","happy","Tell Lou it's all right to want that. Nico's closer."]],
"gone":"Lou sat on the counter and sang until they put everything back. Lou knows one song."},
{"id":"nc_cm_mackerel","kind":"duel","room":"cm_pier","at":560,"ring":800,"men":[["ELEVEN MACKEREL","rats_heavy","fish"],["HIS COUSIN","rats_brawler","clinch"],["SOMEBODY'S UNCLE","rats_weapon","counts"]],"req":"stage>=floodgate","who":"sal","card":"He fights for mackerel",
"air":[["sal","neutral","There's a big kid on Pier Square who'll fight anybody for a mackerel. He's won eleven. They're MY mackerel."],["tess_radio","neutral","So he's a professional. Nico, go and win a fish. Sal will weigh it honest."]],
"end":["sal","happy","Eleven mackerel back, and the kid's working it off. Strong boy. He can hold the eel. Nobody can hold the eel."],
"again":[["sal","neutral","The kid's got a cousin. The cousin wants to fight for the eel. The eel's not worried."],["tess_radio","neutral","Nico, go and stand up for the eel. It can't hurt to have a friend like that."]],
"gone":"Sal weighed the eleven mackerel on the honest scales. It came to nine. The big kid went home to think."},
{"id":"nc_cm_kiki","kind":"paint","room":"cm_gate","at":860,"x":[450,290,1310],"word":"TOLL","mix":"m2","req":"quest:mural=done","who":"kiki","card":"They're painting over your face",
"air":[["kiki","angry","The Rats are out with rollers. They want to write TOLL across your face, courier. Across MY version of your face."],["tess_radio","neutral","I've seen the original. Save the mural."]],
"end":["kiki","happy","They got one T on. I made it a street lamp. Go on, find it. You can't tell, can you?"],
"again":[["kiki","neutral","Rollers again. One of them wants to know if I take students. He can ask me when he's put the roller down."]],
"gone":"Kiki got there first with two ladders. She painted them into the mural. They're holding up the bridge."}]
```

### 10.3 Ironworks

```json
[{"id":"nc_iy_shift","kind":"clear","room":"iy_gate","at":120,"x":[480,1200],"pastime":"work","mix":"m5","who":"hank","card":"A shift that doesn't exist",
"air":[["hank","neutral","There's seven of 'em in the yard, workin' a shift that don't exist. They asked me when it's over. I said, boys, it never started."],["tess_radio","neutral","Seven men, and nobody to send them home. Nico, go and be the whistle."]],
"end":["hank","happy","Quiet as Sunday. One of 'em asked about real work. I gave him an apron. He looks good in it."],
"again":[["hank","neutral","Same seven, same yard. I asked 'em who's payin'. They all looked at each other."]],
"gone":"Hank rang the dinner bell. They clocked out by themselves. All seven had the stew."},
{"id":"nc_iy_book","kind":"chase","room":"iy_spur","at":1118,"route":[["iy_spur",968,0],["iy_gate",1600,100]],"hide":["iy_spur",[780,620,300]],"loot":"VOLUME TWO","quirk":"reads","mix":"m1","who":"nc_library","card":"He took volume two",
"air":[["nc_library","neutral","The Lending Library, in the boxcar. A man has just run off with volume two. He has NOT read volume one."],["tess_radio","surprised","You hear that? He'll be completely lost. Catch him, Nico. For his own sake."]],
"end":["nc_library","neutral","He's in the reading corner with volume one, crying. It's chapter nine. Everybody cries at chapter nine."],
"again":[["nc_library","sad","He finished volume two. There is no volume three. He didn't believe me. He's run off with the catalog."]],
"gone":"He brought volume two back himself. 'Who ARE all these people?' he said. He's on volume one now."},
{"id":"nc_iy_board","kind":"dark","room":"iy_spur","at":1150,"mix":"m5","hum":"a refrigerator with a man in it, who is hot","who":"nc_switch4","card":"I can't see the board",
"air":[["nc_switch4","neutral","Switch House 4. Somebody's pulled three breakers and run. I can't leave the board, and I can't see the board."],["tess_radio","neutral","Breakers hum when they're off, Nico. It's a kind of sulking. Follow the hum."]],
"end":["nc_switch4","neutral","All green. One's yellow. That one's always been yellow."],
"again":[["nc_switch4","neutral","Switch House 4. It's dark again. I know where everything is by now. I'd just like to see it."]],
"gone":"The night man found all three breakers by falling over them. He's keeping a list of what hurts."},
{"id":"nc_iy_agnes","kind":"paint","room":"iy_spur","at":560,"x":[150,780,1400],"word":"AUCTION","mix":"m1","who":"nc_fitter","card":"Nobody paints Agnes",
"air":[["nc_fitter","angry","I've been getting Agnes ready for eleven years. Last coat went on Sunday. There's men out here with brushes, writing AUCTION."],["tess_radio","neutral","Nobody writes on Agnes but the man who's getting her ready. Run, Nico."]],
"end":["nc_fitter","neutral","They got an A on her. I've done the rest. Well. It's her name."],
"again":[["nc_fitter","angry","They're back with the brushes. She's got her name on now. They've got no excuse. They can read it."]],
"gone":"The fitter sat in the cab and sounded her whistle till they left. Eleven years, and it still works."},
{"id":"nc_iy_key","kind":"shutter","own":true,"room":"iy_gate","at":1080,"x":[1350,1000],"mix":"m1","throws":"a sack of bolts","who":"yard_apprentice","card":"They gave me the KEY",
"air":[["yard_apprentice","surprised","It's my first night! They gave me the key to the tool store and said don't open it. There's nine men asking me to open it!"],["tess_radio","happy","Then you're doing fine, kid. Don't open it. He's on the bus."]],
"end":["yard_apprentice","happy","I didn't open it! Hank says I can have the key again tomorrow. I'm going to be so TIRED."],
"again":[["yard_apprentice","surprised","It's my second night! It's eleven men now! One of them said please!"]],
"gone":"The apprentice lost the key. Everybody helped him look, the nine men too. It was in his hat."},
{"id":"nc_iy_ship","kind":"carry","room":"iy_foundry","at":955,"path":[["iy_foundry",955,0],["iy_spur",1920,550]],"thing":"ship","mix":"m3","req":"act3_done","who":"otto","card":"It's a ship. In a bottle",
"air":[["otto","neutral","I built a ship in a bottle. Took four months. It goes over the stove at Hank's. I got hands for building. Not for carrying."],["tess_radio","surprised","Otto Kragg makes tiny ships. Bellwether, I need a minute. ...Both hands, Nico."]],
"end":["otto","neutral","Not a mast broke. ...Nobody saw you carry that, right? Good. Me neither."],
"again":[["otto","neutral","I made another one. There's a smaller bottle in it. With a ship. ...Don't say anything."],["tess_radio","happy","I'm not saying anything. ...Nico, he made a SMALLER one."]],
"gone":"Otto carried it himself, four steps at a time, and sat down after each four. He got there at dawn."}]
```

### 10.4 Neon Mile

```json
[{"id":"nc_nm_sparky","kind":"haul","room":"nm_marquee","at":640,"door":965,"van":330,"pieces":["THE BIG SET","THE ONE THAT'S ON","TWO RADIOS","THE ANTENNA","THE ARMCHAIR*","THE REGRETS"],"mix":"m2","who":"nc_sparky","card":"I was watching that",
"air":[["nc_sparky","neutral","Sparky's TV, Repairs and Regrets. They're carrying out the window display. One of them's still on. I was watching that."],["tess_radio","neutral","Nico, try to get it back before the end of the picture."]],
"end":["nc_sparky","neutral","All back in the window. I missed the end, but I can guess. She married the other one."],
"again":[["nc_sparky","surprised","The sets are walking again. It's the same picture. This time I'd really like to see who she marries."]],
"gone":"Sparky watched the end of the picture through the back of the van. They let him sit on the bumper."},
{"id":"nc_nm_corpse","kind":"walk","room":"nm_marquee","at":460,"path":[["nm_marquee",490,1760],["nm_arcade",0,1415]],"trait":"corpse","sheet":"towna","hat":"stage_dagger","mix":"m1","who":"nc_corpse","card":"I'm the body in Act Two",
"air":[["nc_corpse","neutral","I'm the body in Act Two at the Orpheum. I'd like to walk home, and I can't get the knife off. People are being strange about it."],["tess_radio","neutral","See her to the Hotel Ardent, Nico. If anybody screams, that's a review."]],
"end":["nc_corpse","happy","Two men fainted. Eleven years on the stage, and nobody ever fainted. Can he walk me home every night?"],
"again":[["nc_corpse","happy","It's the body again. They've given me a line now. I say 'Argh.' I'd like to practice it on the way home."]],
"gone":"The body walked home alone. The whole Mile stepped aside. She waved."},
{"id":"nc_nm_stick","kind":"duel","own":true,"room":"nm_arcade","at":280,"ring":500,"men":[["DEUCE","saints_brawler","threes"],["DEUCE, REMATCH","saints_brawler","threes_back"],["PLAYER TWO","saints_flanker","crowd"]],"who":"pip","card":"Nobody leaves till he's beaten",
"air":[["pip","surprised","There's a guy at the Starlight who won't let anybody leave till somebody beats him! Lacey beat him at three games! That's not what he MEANT!"],["tess_radio","happy","Tell Lacey well done. Nico's coming to beat him the other way."]],
"end":["pip","happy","You did it! He says he feels much better! Lacey says she beat him first, and she wants that on the radio."],
"again":[["pip","surprised","The guy's back! He says he wants a rematch! With Lacey! But he'll warm up on Nico!"],["tess_radio","happy","Tell Lacey to stretch. Nico's on the bus."]],
"gone":"Lacey beat him at a fourth game. He went home and told his mother about it."},
{"id":"nc_nm_sign","kind":"dark","room":"nm_arcade","at":1415,"mix":"m2","hum":"the vending machine, and somebody who is trying to get his quarter back","who":"nc_ardent","card":"They think we're a dentist",
"air":[["nc_ardent","neutral","Hotel Ardent. The sign lost its T in June. Tonight it lost the rest. I've got people at the door asking if we're a dentist."],["tess_radio","neutral","Three breakers, Nico. Get the man his letters back. The ones he still has."]],
"end":["nc_ardent","happy","HO EL. Beautiful. One day, the T."],
"again":[["nc_ardent","neutral","Somebody gave us a T. It's from a tire shop. Now the whole sign's gone out. I think the others are offended."]],
"gone":"The porter stood on the steps all night and shouted HOTEL. They're full."},
{"id":"nc_nm_daughter","kind":"paint","room":"nm_marquee","at":480,"x":[750,160,1240],"word":"SAINTS","mix":"m4","who":"nc_daughter","card":"It took Dad nineteen years",
"air":[["nc_daughter","angry","Sal and Daughter Pizza. I'm Daughter. It took Dad nineteen years to add that word, and they're about to write SAINTS on it."],["tess_radio","neutral","Not that word. Not tonight. Run, Nico."]],
"end":["nc_daughter","neutral","They got an S on. Dad finished it. It says SORRY IT TOOK SO LONG. He says he was only fixing the wall."],
"again":[["nc_daughter","surprised","It's Daughter. Dad's already out there with the pizza peel. He's sixty-eight. Please hurry, before he wins."]],
"gone":"Dad came out and read them the sign, slowly, all of it. They bought two slices and left."},
{"id":"nc_nm_plates","kind":"carry","room":"nm_arcade","at":100,"path":[["nm_arcade",100,0],["nm_marquee",1760,490]],"thing":"plates","mix":"m2","who":"nc_orpheum","card":"Thirty-one plates, whole",
"air":[["nc_orpheum","neutral","Orpheum, stage door. She throws thirty-one plates at him in Act Three. The new ones are at the pawn shop. Curtain's in three minutes."],["tess_radio","neutral","So he carries them across the Mile without a scratch, and then she breaks them."]],
"end":["nc_orpheum","neutral","Thirty-one plates, not a chip. She missed him with every single one. Either she's tired, or she's forgiven him."],
"again":[["nc_orpheum","surprised","Stage door. We need plates again. She's stopped missing."],["tess_radio","surprised","Is he all right? ...Is the show any better? ...Fine. Nico, thirty-one plates."]],
"gone":"They did Act Three with thirty-one pancakes. Nobody left early. They're keeping it in."},
{"id":"nc_nm_gloria","kind":"chase","room":"nm_rooftops","at":555,"route":[["nm_rooftops",405,0],["nm_arcade",1600,800],["nm_backalley",320,540]],"hide":["nm_arcade",[1520,1270,890]],"loot":"GLORIA","quirk":"feathers","mix":"m2","req":"act3_done","who":"jett","card":"Somebody's got Gloria",
"air":[["jett","angry","Delivery Boy! Gloria finally came home, and some Saint's run off with her! Nana's best pigeon! He's on the roofs!"],["tess_radio","neutral","Jett, the pigeon can FLY. ...He hung up. Go on, Nico. Up."]],
"end":["jett","happy","She's home. She beat you here by ten minutes. The PIGEON, Delivery Boy. The pigeon."],
"again":[["jett","neutral","It's Gloria again. ...She let herself be taken, Delivery Boy. I think she likes the ride."]],
"gone":"Gloria got bored and flew home. The man with the cage is still walking around with it."}]
```

### 10.5 Underline

```json
[{"id":"nc_ul_barber","kind":"clear","room":"ul_tunnel","at":260,"x":[580,1185],"pastime":"cards","mix":"m1","who":"nc_barber","card":"Half a haircut",
"air":[["nc_barber","neutral","Barber, Tunnel 3. They're fighting around my chair, and I've got a customer with half a haircut."],["tess_radio","neutral","Nico, be quick. That man can't come up into daylight like that."]],
"end":["nc_barber","happy","Other half's done. He looks respectable. He says it's the first time anybody ever fought over him."],
"again":[["nc_barber","surprised","Barber, Tunnel 3. Same customer. He wants it back the way it was. Half. He says people talked to him."]],
"gone":"The barber finished in the dark, by ear. It's shorter on the left. He's calling it a style."},
{"id":"nc_ul_bulbs","kind":"dark","own":true,"room":"ul_station","at":60,"mix":"m5","hum":"a Mole asleep on a bench, who hums in his sleep","who":"otis","card":"Blacker than '71",
"air":[["otis","neutral","Kessler Street Station. Somebody's been at the breakers. It's blacker than '71 down here, and I was there for '71."],["tess_radio","neutral","Stay where you are, Otis. Nico, he'll be the one with the whistle."]],
"end":["otis","happy","There she is. You forget how green she is."],
"again":[["otis","surprised","Dark again. I've been giving a gentleman directions for ten minutes. I think he's the fire hose."]],
"gone":"Otis found the breakers by himself. Forty years on one platform. They were where he left them."},
{"id":"nc_ul_inspector","kind":"walk","room":"ul_station","at":1010,"path":[["ul_station",1040,1600],["ul_tunnel",0,1760]],"stops":["ul_tunnel",[210,580,1185,1560]],"trait":"measures","sheet":"townb","mix":"m1","who":"line_inspector","card":"The inspector, on foot",
"air":[["line_inspector","neutral","Transit inspector. I'm to walk Tunnel 3 and write down what I see. I'd like to see fewer men with shovels."],["tess_radio","neutral","Let him measure whatever he wants, Nico. That's how we get trains."]],
"end":["line_inspector","neutral","'Walls dry. Track sound. One courier, excellent.' There was a box for remarks. Nobody ever uses the box."],
"again":[["line_inspector","neutral","Transit inspector. They've asked me to measure it again. It'll be the same length. I'd like to be sure."]],
"gone":"The inspector measured the men with the shovels. They stood up straight for it."},
{"id":"nc_ul_tub","kind":"haul","room":"ul_tunnel","at":460,"door":700,"van":210,"pieces":["THE TUB","THE MAT","THE SOAP","THE STOOL","THE DUCK","THE TOWEL"],"mix":"m1","who":"nc_bather","card":"They're taking the tub",
"air":[["nc_bather","neutral","Tunnel 3. It's bath night, and they're carrying off the tub. I'm in it. I'm dressed. It's a cold tunnel."],["tess_radio","surprised","And he took the telephone with him. Nico, bring that man back to his wall."]],
"end":["nc_bather","happy","Back against the wall, and it's still warm. Somebody hung a towel up. Nobody ever hung a towel up."],
"again":[["nc_bather","neutral","It's the man in the tub. I'm moving again. I've brought a book this time."]],
"gone":"They set the tub down by themselves. It's heavy with a man in it, and he'd started giving directions."},
{"id":"nc_ul_tomato","kind":"carry","room":"ul_tunnel","at":345,"path":[["ul_tunnel",345,0],["ul_station",1600,44]],"thing":"tomato","mix":"m1","who":"nc_gardener","card":"It's never seen the sky",
"air":[["nc_gardener","neutral","I've grown a tomato down here. Just the one. It's never seen the sky. I'd like it to, before we eat it."],["tess_radio","happy","That's the whole show, Bellwether. We can all go home. ...Carry it up, Nico. Careful on the stairs."]],
"end":["nc_gardener","happy","It's on the top step now, looking at the moon. We've decided not to eat it."],
"again":[["nc_gardener","neutral","There's a second one. Smaller. It's heard about the sky from the first one."]],
"gone":"Eleven people carried the tomato up together. They took turns."},
{"id":"nc_ul_kettle","kind":"paint","room":"ul_tunnel","at":900,"x":[1180,690,1560],"word":"KEEP OUT","mix":"m5","who":"kowal","card":"KEEP OUT, on my kitchen",
"air":[["kowal","neutral","I'm retired. I was having tea. Now there's three of my old crew writing KEEP OUT on my own kitchen wall."],["tess_radio","neutral","Nico, Ruth Kowal is having tea. I'd hate to be the reason she has to get up."]],
"end":["kowal","neutral","They got the K done. I handed them the brush and made them finish it. KETTLE'S ON. Nice even letters."],
"again":[["kowal","neutral","They're at my wall again. I asked them why. They said it's warm here. ...They could have knocked."],["tess_radio","neutral","Nico, go and teach three men to knock."]],
"gone":"Ruth Kowal got up. That was all she did. She got up."},
{"id":"nc_ul_lost","kind":"shutter","room":"ul_station","at":540,"x":[250,730],"mix":"m1","throws":"umbrellas","who":"nc_lost","card":"He lost forty-one umbrellas",
"air":[["nc_lost","neutral","Lost Property, Kessler Street. There's men at my hatch claiming everything. One says he lost forty-one umbrellas."],["tess_radio","neutral","Make him describe them, sir. One at a time. Nico, hold that hatch."]],
"end":["nc_lost","sad","Nothing went out. One fellow described his umbrella perfectly. It WAS his. It's been here since '66. I felt awful."],
"again":[["nc_lost","neutral","Lost Property. They're back, with forms. One wrote, 'Item lost: everything.' I've had to stamp it."],["tess_radio","neutral","That's not a claim, sir, that's a poem. Nico, hold that hatch."]],
"gone":"He gave one of them the wrong umbrella. It turned out to be the right one. They both had to sit down."}]
```

### 10.6 Floodgate

```json
[{"id":"nc_fr_bait","kind":"shutter","room":"fr_pumpstation","at":300,"x":[640,430],"mix":"m6","throws":"a bucket of minnows","who":"gus","card":"They want to search the worms",
"air":[["gus","neutral","Bait shop. Gray Jackets out front, want to search the place. For what? They won't say. I don't think they know."],["tess_radio","neutral","Don't let them in, Gus. They'll put the worms in alphabetical order."]],
"end":["gus","neutral","Shutter's up, chowder's on. One of them asked me what he'd been guarding all year. I said, you tell me, son."],
"again":[["gus","neutral","Gray Jackets again. They've brought a warrant. It's a napkin. They spelled it right, though."]],
"gone":"Gus let them search. They found worms. They asked if they could have some."},
{"id":"nc_fr_relief","kind":"walk","room":"fr_bridge","at":90,"rec":110,"path":[["fr_bridge",120,1010]],"trait":"gaps","sheet":"townc","hat":"cap","mix":"m1","who":"nc_tender","card":"He's afraid of the gaps",
"air":[["nc_tender","neutral","Bridge hut. My relief's at the bus stop. He's nineteen, it's his first night, and he's afraid of the gaps. There's two."],["tess_radio","neutral","Take his arm at the gaps, Nico. And don't tell him what's under them."]],
"end":["nc_tender","happy","He's here. Kettle's on. He says he crossed the last one by himself. He says you looked away on purpose."],
"again":[["nc_tender","neutral","Bridge hut. He's at the stop again. He's fine with the gaps now. He says he'd still like the company."],["tess_radio","neutral","Then talk to him, Nico. You can do that. I've heard you."]],
"gone":"The old tender went out and met him halfway. They crossed the last gap with their eyes shut, both of them."},
{"id":"nc_fr_wall","kind":"paint","own":true,"room":"fr_pumpstation","at":990,"x":[1440,1210,1740],"word":"NO ENTRY","mix":"m6","who":"nc_father","card":"She drew us a house",
"air":[["nc_father","sad","My daughter chalked a house on our container. A door, a cat, the three of us. They've come with gray paint, writing NO ENTRY."],["tess_radio","angry","Gray. Of course it's gray. Run, Nico."]],
"end":["nc_father","happy","They got an N on it. Josie knows an N. She's made it NICO. You're bigger than the house."],
"again":[["nc_father","surprised","They're back with the gray. Josie asked if they've got any blue. One of them went to look."],["tess_radio","surprised","...He went to LOOK? Nico, go easy on that one."]],
"gone":"Josie came out in her nightgown and asked what the word was for. Nobody could tell her."},
{"id":"nc_fr_dog","kind":"clear","room":"fr_dockgate","at":800,"x":[1190,420],"pastime":"lean","mix":"m6","who":"nc_watch","card":"They've met the dog",
"air":[["nc_watch","neutral","Night watch, the Co-op. Seven men at my fence. The sign says BEWARE OF THE DOG. They've met the dog. They're not bewaring."],["tess_radio","neutral","How big is the... never mind. Nico, the dog wants backup."]],
"end":["nc_watch","neutral","They've gone. The dog thinks it was him. Nobody tell him."],
"again":[["nc_watch","neutral","Night watch. Same seven, and they've brought him a biscuit. He took it. I don't know whose side he's on."],["tess_radio","happy","He's undercover, sir. Nico, go and back him up."]],
"gone":"The dog barked once. He'd been saving it. They left."},
{"id":"nc_fr_pumps","kind":"dark","room":"fr_pumpstation","at":300,"names":["MABEL","DORIS","PEARL"],"mix":"m5","hum":"Pearl. She coughs","who":"pump_clerk","card":"Pearl's making a noise",
"air":[["pump_clerk","surprised","Pump Station 2. Somebody cut the power. Mabel's out, Doris is out, and Pearl's making a noise. The water's not out. The water's IN."],["tess_radio","neutral","Three pumps, three breakers, Nico. Be nice to Pearl. She's had a cold."]],
"end":["pump_clerk","happy","All three turning. Doris started first. Don't tell Mabel."],
"again":[["pump_clerk","sad","They're out again. I've been talking to them so they don't worry. I've run out of things to say."]],
"gone":"The clerk turned all three by hand and talked to them while he did it. Pearl's cold is better."},
{"id":"nc_fr_horn","kind":"chase","room":"fr_bridge","at":700,"route":[["fr_bridge",865,1760],["fr_pumpstation",0,1920],["fr_dockgate",0,1390]],"hide":["fr_pumpstation",[780,1155,1640]],"loot":"THE FOGHORN","quirk":"honk","mix":"m1","who":"nc_tug","card":"My foghorn's been stolen",
"air":[["nc_tug","angry","Tug Red Lady, by the bridge. Somebody's stolen my foghorn. He won't get far. He keeps trying it."],["tess_radio","neutral","...Yes. We can hear him from here. Follow the noise, Nico."]],
"end":["nc_tug","happy","She's back on. I gave one long one to say thanks. If that woke you, Floodgate, you were sleeping wrong."],
"again":[["nc_tug","surprised","Red Lady. The horn's gone again. I can hear it. He's got BETTER at it."]],
"gone":"The man with the foghorn asked a policewoman the way. He asked her through the foghorn."}]
```

### 10.7 Boardwalk

```json
[{"id":"nc_bw_ducks","kind":"haul","own":true,"room":"bw_midway","at":1500,"door":1235,"van":1850,"pieces":["THE POND","SIX DUCKS","SIX MORE DUCKS","THE BELL","THE BIG BEAR*","ONE DUCK"],"mix":"m1","who":"strand_barker","card":"They're stealing the ducks",
"air":[["strand_barker","surprised","Ladies and gentlemen! Our own cousins are stealing the ducks! The OTHER cousins! The ones from inland!"],["tess_radio","surprised","There are MORE of them? ...Nico, put the ducks back. In order, if you can tell."]],
"end":["strand_barker","happy","Every duck home, folks! Nose to tail! One's facing the wrong way, and honestly, he looks happier!"],
"again":[["strand_barker","surprised","Ladies and gentlemen! The ducks! AGAIN! At this point they know the way!"],["tess_radio","neutral","Nico, turn them around at the corner."]],
"gone":"Gabby sold the inland cousins tickets to steal the ducks. Eleven of them paid."},
{"id":"nc_bw_lobster","kind":"carry","room":"bw_under","at":1040,"path":[["bw_under",1040,120],["bw_midway",1000,1920],["bw_steps",0,440]],"thing":"lobster","mix":"m2","who":"nc_lobster","card":"A guest is checking out",
"air":[["nc_lobster","neutral","Lobster Hotel, under the boards. A guest is checking out after nine years. He'd like to be carried to the rail. He dislikes bumps."],["tess_radio","neutral","You heard the gentleman. Both hands, Nico. Mind the claws, he's emotional."]],
"end":["nc_lobster","neutral","He went in without looking back. They never do. ...Vacancies: six."],
"again":[["nc_lobster","neutral","Lobster Hotel. He came back. He says it was wet. He'd like to give it one more try."]],
"gone":"The guest walked to the sea by himself. It took till morning. He stopped twice to look at the lights."},
{"id":"nc_bw_taffy","kind":"dark","room":"bw_midway","at":800,"mix":"m4","hum":"Harold. THAT IS ME, he says","who":"pepper","card":"My sleeve's in the taffy",
"air":[["pepper","surprised","Strand's Taffy! Power's out in the middle of a pull! It's setting, and my sleeve's in it! This is a four-dollar emergency!"],["tess_radio","neutral","Three breakers on the Midway, Nico. You've met them."]],
"end":["pepper","happy","I'm out. The sleeve isn't. New flavor. That's four dollars."],
"again":[["pepper","surprised","Taffy! Lights are out! I've got BOTH sleeves in now! It's a special order! That's eight dollars!"]],
"gone":"Pepper ate her way out. It took an hour. She charged herself four dollars."},
{"id":"nc_bw_ed","kind":"walk","room":"bw_midway","at":560,"path":[["bw_midway",610,1000],["bw_under",120,1250]],"trait":"big","sheet":"strands_heavy","hat":"","mix":"m1","who":"strand_ed","card":"It's Ed. It's dark out",
"air":[["strand_ed","neutral","It's Ed. I live under the boards. It's dark, and there's people. Could somebody walk me home? Sorry."],["tess_radio","neutral","Nico, go and walk the biggest man in Bellwether home. If he wants to hold your hand, you let him."]],
"end":["strand_ed","happy","I'm in. The lamp's on. I counted the posts so I wouldn't think. There's forty-one. Thank you. Sorry."],
"again":[["strand_ed","neutral","It's Ed. I'm not scared tonight. I just thought he might be passing. Sorry."],["tess_radio","happy","He's passing, Ed. He's been passing all night."]],
"gone":"All the cousins walked Ed home. He still counted the posts."},
{"id":"nc_bw_gate","kind":"paint","room":"bw_steps","at":480,"x":[650,40,970],"word":"CLOSED","mix":"m1","who":"birdie","card":"That word again",
"air":[["birdie","neutral","They've come with a bucket to write CLOSED on my pier, dear. I've had nine years of that word."],["tess_radio","angry","Not one letter, Birdie. ...All right, one. He's on the bus."]],
"end":["birdie","happy","They got the C done, dear. I finished it for them. COME IN. It's crooked, but it's true."],
"again":[["birdie","happy","The bucket's back, dear. I told them they'd missed a spot. They hadn't. I like watching your boy run."],["tess_radio","happy","It's a good run, Birdie. He's on the bus."]],
"gone":"Birdie held the ladder for them. Then she let go of the ladder."},
{"id":"nc_bw_queue","kind":"clear","room":"bw_steps","at":1130,"x":[700,1000],"pastime":"queue","mix":"m1","req":"act4_done","who":"tuck","card":"The wrong sort of queue",
"air":[["tuck","neutral","Good evening, madam. There is a queue at the ticket house. I had been missing one. This is not the one I was missing."],["tess_radio","neutral","Nico, Mr. Tuck would like his queue shortened. From the front."]],
"end":["tuck","neutral","Most satisfactory. The queue is lying down. I find I prefer it."],
"again":[["tuck","surprised","Good evening, madam. The queue has returned. It has brought folding chairs. One has to admire it."]],
"gone":"Mr. Tuck put up the sign, BACK IN 5 MINUTES. They're still waiting. They've made friends."}]
```

### 10.8 Uptown

```json
[{"id":"nc_up_chairs","kind":"haul","room":"up_velvet","at":820,"door":460,"van":1180,"pieces":["MY AUNT","THE BLUE CHAIR","THE YELLOW CHAIR","THE RED CHAIR","THE GREEN CHAIR","THE RADIO"],"mix":"m1","who":"velvet_tenant","card":"My aunt was on that chair",
"air":[["velvet_tenant","angry","Velvet Street. We sit out every night to hear you. Tonight they've come to collect the chairs. My aunt was still on hers."],["tess_radio","surprised","You sit outside? For THIS? ...Nico. Get them their chairs. I need a second."]],
"end":["velvet_tenant","happy","All the chairs are out again. We're turning you up. Say something nice about my aunt."],
"again":[["velvet_tenant","neutral","It's the chairs again. My aunt's trying to sit on all four of them. She can't keep that up."],["tess_radio","happy","Hold on, ma'am. Nico, go. And this next one's for the aunt."]],
"gone":"The aunt stayed on her chair. They carried her three blocks, and she showed them the sights."},
{"id":"nc_up_portrait","kind":"chase","own":true,"room":"up_plaza","at":1700,"route":[["up_plaza",1550,0],["up_incline",960,0],["up_velvet",1760,60]],"hide":["up_velvet",[70,130,190]],"loot":"THE PORTRAIT","quirk":"polite","mix":"m1","who":"nc_wife","card":"My husband says let it go",
"air":[["nc_wife","neutral","A man in gloves has run off with my husband's portrait. My husband's on the other line. He says let it go."],["tess_radio","neutral","Sir, it's your face. ...He's hung up. Nico, bring it back and we'll vote."]],
"end":["nc_wife","neutral","It's back over the fireplace. My husband would like to know how far the man could have got."],
"again":[["nc_wife","surprised","The portrait's gone again. I've found the ladder. It's my husband's."],["tess_radio","happy","Sir, if you're listening: ours is faster. Nico, go."]],
"gone":"The man in gloves got tired of being looked at. He left it on a bench, facing the hedge."},
{"id":"nc_up_swan","kind":"carry","room":"up_plaza","at":1240,"path":[["up_plaza",1240,0],["up_incline",960,0],["up_velvet",1760,620]],"thing":"swan","mix":"m1","who":"mags","card":"One ice swan, melting",
"air":[["mags","neutral","I've got an ice swan nobody ate. There's a wedding on Velvet Street at two. Two night porters. It's when they're both off."],["tess_radio","neutral","Hurry, Nico. Every minute it looks more like a duck."]],
"end":["mags","happy","It got there as some kind of a bird. They cried. Nobody up here ever brought those two anything."],
"again":[["mags","neutral","It's the porters. They've been married a month. They want another bird. They said any bird."]],
"gone":"The swan went by taxi and arrived as a glass of water. They drank it, both of them, half each."},
{"id":"nc_up_turn","kind":"duel","room":"up_plaza","at":660,"ring":940,"men":[["NUMBER NINE","desk_weapon","thanks"],["A COLLEAGUE","desk_brawler","thanks"],["THE WAITING LIST","desk_blocker","blinks"]],"who":"desk","card":"I should like my turn",
"air":[["desk","neutral","Good evening, madam. In nine years I never reached the front of the queue. I should like my turn. Is he free at two?"],["tess_radio","neutral","Nico. Somebody wants an appointment."]],
"end":["desk","happy","Thank you, sir. It was everything I'd hoped. I shall lie here a moment and remember it."],
"again":[["desk","neutral","Good evening, madam. A colleague heard about my evening. He wonders if there is a waiting list."]],
"gone":"He waited on the Plaza till sunrise. He says it was a very good queue. He was first in it."},
{"id":"nc_up_odette","kind":"walk","room":"nm_marquee","at":1060,"path":[["nm_marquee",1120,1690],["up_velvet",0,1010]],"trait":"odette","sheet":"odette","hat":"","mix":"m1","who":"odette","card":"I was not crossing",
"air":[["odette","angry","Odette Vance, number twelve. I'm walking home from cards, and two pairs of gloves keep helping me across. I'm not crossing."],["tess_radio","neutral","Go and walk with her, Nico. She's in no danger. I'm thinking of the gloves."]],
"end":["odette","happy","He walks properly. My Jett never walks, he arrives. Tell the girl she may keep this one."],
"again":[["odette","neutral","Odette Vance. Cards again. I won eleven dollars, and now four pairs of gloves want to carry it for me."]],
"gone":"Mrs. Vance got home by herself. The gloves didn't. They're in her hall, sorting the mail."},
{"id":"nc_up_tailor","kind":"paint","room":"up_velvet","at":860,"x":[130,400,660],"word":"PRIVATE","mix":"m6","who":"nc_tailor","card":"PRIVATE, on the brick side",
"air":[["nc_tailor","angry","Number two, Velvet Street. Hems while you wait. They're on the brick side with a stencil. It's going to say PRIVATE."],["tess_radio","angry","On the BRICK side? Nico. Quick."]],
"end":["nc_tailor","happy","They only managed the P. I finished it. PULL UP A CHAIR. My lettering is better than my hems."],
"again":[["nc_tailor","neutral","Number two. The stencil again. One of them has a button hanging by a thread. I can't look at anything else."]],
"gone":"The tailor measured all three of them while they painted. They forgot what they'd come for."}]
```

## 11. The odd calls

Twelve calls without a fight, about a minute each, one after the third ordinary call at the latest. **Each one leaves something behind in the city.**

Rules for all: `player.set_calm({"speed":60,"pose":"stroll","keys":true})`, no crew, no health bar, no bells, no record running out; HUD only where it is named. They cannot be lost. If nothing happens for 12 s the thing to press gets its gold ring. Leaving the street ends the call without pay ("It's all right. Another time."), and it comes back. An odd call on the board never hangs up; it has time. The big words (`HOLD THE LIGHT`) are the ACTION button. Three of them are **once only** (`"once":true`); the others come again after 20 calls with the `again` line, but only when no new one is left.

|id|District, needs|What the thumb does|What stays|
|-|-|-|-|
|`nc_odd_cat`|OQ (always the first)|sits still|an orange cat in the shop|
|`nc_odd_fourteen`|OQ, `boss_duke`|walks slowly|a lamp over a door without a house|
|`nc_odd_window`|OQ|throws a man through a window|he waves from it|
|`nc_odd_reception`|CM|finds a signal and holds it|two people dance there|
|`nc_odd_ida`|IY, `boss_otto`|chooses polite words for a furnace|her dial stays on SWEET|
|`nc_odd_stars`|NM, `boss_jett`|switches off the Neon Mile|a switch for the stars|
|`nc_odd_nothing`|NM, `act3_done`|teaches a policewoman to lean|she leans|
|`nc_odd_toll`|UL|plays tins with PUNCH and KICK|two hundred lanterns|
|`nc_odd_dog`|FR|holds a leash|a dog in the guard booth|
|`nc_odd_glove`|BW|tries nine gloves|two gloves, one in the other|
|`nc_odd_harold`|BW|knocks on a walrus|an answer, nine years late|
|`nc_odd_hopscotch`|UP|jumps to a beat|an umbrella to take|

### 11.1 The cat on the roof
`oq_roof`. No bus: ["tess_radio","neutral","No bus. Take the stairs."] He comes out of the roof door (x 122).
1. An orange cat sits by the tomatoes (x 250). HUD `THE CAT`, below `SHE HAS SEEN YOU`. Nearer than 70 u and she is gone: to the transmitter (402), then to the end of the parapet (520). Tess hears her steps through the ceiling (`caps`).
2. After the second try the lawn chair (325) gets the gold ring. SIT DOWN. HUD `SIT STILL`. While no button and no stick is touched she comes 40 u closer every 120 ticks, and at the fourth time she is on his lap (`purr`). Touching anything: one step back.
3. The telephone line is still open: `lap`. At "She's been watching me" the camera glides to the white cat, painted on the parapet at x 570 since the first day of the game.
4. She follows him down the stairs.

*What stays:* the cat lives in `int_records` (on the amplifier, x 330) and is called STATIC. ACTION: she purrs. During a show she sometimes lies on one of the three lines of the board: that card has a paw on it.

```json
{"id":"nc_odd_cat","card":"My cat is on your roof",
"air":[["nc_catlady","sad","My cat is on your roof."],["tess_radio","surprised","On MY roof? Ma'am, that's right over my head. ...I can hear it walking."]],
"caps":["It's over the window now.","Now it's over the sink.","It's stopped. What did you do?"],
"lap":[["nc_catlady","neutral","Have you got her? Is she white?"],["nico","neutral","She's orange."],["nc_catlady","surprised","...Mine's white."],["nico","neutral","There's a white one on the wall. She's been watching me the whole time."],["nc_catlady","happy","That's her. She does that. Leave her, then. I only wanted to know."]],
"end":["tess_radio","surprised","...So whose is the orange one? Nico? Why is it coming down the stairs?"],
"again":[["nc_catlady","neutral","My cat's on your roof again. I don't want her back. I just like somebody to go and look."]]}
```

### 11.2 Number fourteen (once)
`oq_chainlot`, the red door at x 712 that nobody demolished. An old woman in a good coat waits at x 60.
1. TAKE HER ARM. She walks 44 u/s; if Nico pulls, she stops: "Not so fast. We're walking." At x 200, 430, 540, 640 the lines of `walk` as bubbles. No music, only the lot at night, and from x 540 on very softly a radio in a kitchen.
2. At the door `door`. She cannot find the keyhole in the dark: HOLD THE LIGHT. A small light on the lock, 60 ticks, `lock_click`, 90 ticks of nothing.
3. `locked`. She gives Nico the key and goes on alone, to the bus.

*What stays:* a lamp over the door, every night. The door says on ACTION: "Locked. As it should be." Keepsake `nc_key_fourteen`, "Key to No. 14. It fits one door. There is nothing behind it. It's locked."

```json
{"id":"nc_odd_fourteen","once":true,"card":"Walk me to my door",
"air":[["nc_tully","neutral","I'd like somebody to walk me to my door. Number fourteen. It isn't far. There's no house on it anymore, just the door."],["tess_radio","neutral","...He's on his way, ma'am. He walks slow when you ask him to."]],
"walk":[["nc_tully","neutral","They gave us nine days. You'd be surprised what you pack."],["nc_tully","neutral","Mind the step. ...There was a step."],["nc_tully","happy","The kitchen was on this side. You could smell it from the corner."],["nc_tully","neutral","The piano was behind that wall. Nobody could play it. We never could get it out, either."]],
"door":[["nc_tully","neutral","Forty years I locked this door, every night. The last night there was so much to carry. I never locked it."],["nc_tully","sad","I've lain awake over it, you know."]],
"locked":[["nc_tully","happy","There. Now I can sleep."],["nc_tully","neutral","You have the key. Somebody ought to be able to get in."]],
"end":["nc_tully","neutral","I'm home now. The other one. The radio's on. You needn't say anything, dear."]}
```

### 11.3 Five foot two
`oq_kettle`, Kettle Arms. A small man in pajamas under three open windows (x 1345, 1407, 1470, all lit). On the sills: a sick plant, a bowling trophy, a fish tank. The dice choose which one is his.
1. `meet`, then the hint for his window.
2. LIFT (he is carried like a crate, but he talks). Three gold rings on the ground. THROW, or any blow: up in an arc, 50 ticks.
3. *Wrong window:* `plates`, somebody says "Oh! ...Good evening." After 120 ticks he comes out of the front door (x 1380) with something in his hand: first a slice of cake, then a hand of cards. Again.
4. *Right window:* the light goes on, `right`, he leans out: `keys`.

*What stays:* he leans out whenever Nico passes at night and calls "Evening!" If he landed at Mrs. Dooley's first, there are two heads at that window from the next night on.

```json
{"id":"nc_odd_window","card":"I'm five foot two. I measured",
"air":[["nc_tenant","neutral","I'm locked out. My window's open. It's on the second floor. I'm five foot two. I've measured."],["tess_radio","neutral","Our man can lift things, sir. He can also throw them. I'm only saying both."]],
"meet":[["nc_tenant","neutral","Evening. It's one of those three. They look different from the inside."]],
"hint":{"plant":["nc_tenant","neutral","There's a plant in mine. It isn't doing well."],"trophy":["nc_tenant","neutral","There's a bowling trophy in mine. It isn't for bowling."],"fish":["nc_tenant","neutral","There's a fish in mine. He'll be looking out for me."]},
"wrong":[["nc_tenant","neutral","That was Mrs. Dooley's. She gave me cake."],["nc_tenant","neutral","Those are the card players. I'm down two dollars."]],
"right":[["nc_tenant","happy","That's it! That's my bed! I'm IN it!"]],
"keys":[["nc_tenant","surprised","...Would you believe it. The keys were in my pajamas."]],
"end":["nc_tenant","happy","I could have used the door. But nobody's thrown me anywhere since I was four."],
"end_wrong":["nc_tenant","happy","I could have used the door. But then I'd never have met Mrs. Dooley."],
"again":[["nc_tenant","happy","It's me. Five foot two. I've got the keys this time. I'd just like to go in the other way."]]}
```

### 11.4 Reception
`cm_canalwalk`, the bench at x 510. An old couple, a portable radio with a coat hanger for an antenna, nothing but crackle.
1. TAKE THE RADIO. HUD `SIGNAL` with five strokes. One of three places (x 330, 760, 1100, by dice; y 225 to 245, at the railing) is the good one; from 400 u on the crackle gets thinner and the song comes through.
2. There: HOLD IT UP. He stands with the radio over his head, 480 ticks. The two come after him and dance (`pair_townb_townd`). Tess over the radio: `dance`. If he moves: crackle, they stop in the middle of a step: "We'll wait."
3. `after`.

*What stays:* a chalk cross on the ground. On every later night they dance there, with a little music.

```json
{"id":"nc_odd_reception","card":"She thinks it's my feet",
"air":[["nc_dancer","neutral","We dance to your show, my wife and I, down by the canal. Tonight we only get crackle. She thinks it's my feet."],["tess_radio","happy","It's never the feet, sir. It's the bridge. Nico, go and be an antenna."]],
"meet":[["nc_dancer","neutral","Here, it's not heavy. The antenna's from the closet."]],
"dance":[["tess_radio","neutral","This one's for two people at the canal. I can't see them. I'd like everybody to pretend they can't, either."]],
"after":[["nc_dancerw","happy","Forty-four years. He still counts."],["nc_dancer","neutral","...three, four. Yes."]],
"end":["nc_dancer","happy","We've put a chalk mark where you stood. In case it's ever you again."],
"again":[["nc_dancer","neutral","It's the two of us at the canal. The chalk washed off. We've tried four spots. I've stepped on her twice."]]}
```

### 11.5 Good night, Ida
`iy_foundry`. The dial HER MOOD (x 600) stands on CROSS. The furnace man's wife is on the wall telephone the whole time and hears everything.
1. *She is hungry.* A shovel at x 660, a heap of coal at x 560. Ida's door (x 720) opens for 60 ticks in every 120. Three shovels while it is open. Door closed: `metal_clang`, the coal lies on the ground, "She's shut. Wait for her."
2. *Two questions* with `world.ask`. `asks`: text, what the dial does, what the wife says. RUN means: a ring of sparks (`warn` 60), Nico steps back, asks again.
3. GOOD NIGHT, IDA. The dial goes to SWEET, the glow turns from orange to gold, a deep hum (`foghorn`, half pitch, quiet), 180 ticks.

*What stays:* the dial stays on SWEET. At x 680 a folding chair and a cup. ACTION there: "Good evening, Ida." She hums.

```json
{"id":"nc_odd_ida","card":"Say good night to a furnace",
"air":[["nc_idawife","neutral","My husband looks after Little Ida, at the foundry. He's lost his voice. Somebody has to say good night to her, or she sulks till noon."],["tess_radio","neutral","Little Ida is a furnace, folks. Nico, go and be polite to a furnace."]],
"feed":[["nc_idawife","neutral","Feed her first. He always feeds her first. He feeds her before me."]],
"asks":[[["Good evening, Ida.","SWEET, one notch",["nc_idawife","happy","That's how he does it."]],["Hello, furnace.","RUN",["nc_idawife","surprised","You didn't say FURNACE, did you?"]],["Nice door.","SWEET, half a notch",["nc_idawife","surprised","...Huh. Nobody ever said that to her."]]],
[["He sends his love.","SWEET, one notch",["nc_idawife","neutral","He does, too. I've stopped minding."]],["He says behave.","RUN",["nc_idawife","surprised","He would NEVER say that!"]],["You're very warm.","SWEET, one notch",["nc_idawife","happy","She knows. She likes to hear it."]]]],
"after":[["nc_idawife","happy","I heard that from my kitchen. He's smiling. He's writing something. It says, 'Same time tomorrow?'"]],
"end":["nc_idawife","neutral","His voice is back. First word he said was 'Ida.' I'm choosing not to mind."],
"again":[["nc_idawife","neutral","My husband's voice is fine now. She won't have it. She wants the polite one."]]}
```

### 11.6 There's only signs
`nm_rooftops`. Olly, seven, coat over his pajamas, at the telescope (x 1340) with a library book.
1. `meet`.
2. Four switches: x 170, 615, 850 (the soda sign), 1185. ACTION or a blow, `lamp_off`, a quarter of the roofs goes dark. After each one Olly counts (`count`).
3. It is still orange down there. Tess: `mile`. 150 ticks nothing happens. Then the signs of the Neon Mile go out from left to right, five times `windows_off`, each lower than the last; the Low Light is the last one.
4. HUD off, the camera rises 90 u, **480 ticks of stars** (one picture, 640x240, over the sky; street noise fades; people have come out and look up). `stars`, then the big word: WAVE. Both wave.
5. `lights`. The Mile comes back from right to left, `applause` from below.

*What stays:* a switch next to the telescope, STARS: eight seconds of them, on any night.

```json
{"id":"nc_odd_stars","card":"There's only signs",
"air":[["nc_olly","neutral","My book says there are stars over Bellwether. I've looked. There's only signs."],["tess_radio","neutral","They're up there, Olly. There's just a lot of city in the way. Stay by the telescope. Nico's going to turn some of it off."]],
"meet":[["nc_olly","neutral","Page forty. It's a bear. Do you see a bear?"],["nico","neutral","I see soda."]],
"count":["One! ...That's a plane.","One! It's not moving!","Three! I've got three!","...It's still orange down there."],
"mile":[["tess_radio","neutral","Neon Mile, this is Tess. There's a boy on a roof who's never seen a star. I need everything off. One minute. Please."]],
"stars":[["nc_olly","surprised","There's MILLIONS."],["nc_olly","neutral","...Do they know about us?"],["nico","neutral","I don't know. Wave."]],
"lights":[["tess_radio","neutral","...All right, Mile. Lights."]],
"end":["nc_olly","happy","I found the bear. It was behind the soda the whole time."],
"again":[["nc_olly","neutral","It's Olly. I told my class. They'd like to see it too. It's four kids. ...It's nine kids."]]}
```

### 11.7 Nothing to report
`nm_marquee`. Officer Price stands next to the lamp at x 290 like a second lamp.
1. `meet`. She looks over at the doughnut shop three times (x 235). ACTION there: DOUGHNUTS, two, one dollar. Bring them: `eat`.
2. LEAN: Nico leans against the lamp post. She does it as well, straight as a ruler: `lean`. LEAN once more, slower: now she has it.
3. Side by side, 420 ticks. A cat crosses the street. A cab. A man lifts his hat: "Evening, officer." She takes out her notebook: `note`.

*What stays:* on every later night she leans there, with a doughnut.

```json
{"id":"nc_odd_nothing","card":"I'd like to report nothing","req":"act3_done",
"air":[["price","neutral","This is Officer Price. I'd like to report nothing. Eleven blocks of it. I don't know what to do with my hands."],["tess_radio","surprised","...Nothing at all? Stay calm, officer. I'm sending somebody."]],
"meet":[["price","neutral","You're here about the nothing."],["nico","neutral","Where was it?"],["price","neutral","Everywhere."]],
"eat":[["price","neutral","I don't eat on duty."],["nico","neutral","Are you on duty?"],["price","surprised","...I don't know. What does it feel like when you're not?"]],
"lean":[["price","neutral","Like this?"],["nico","neutral","You're guarding it."]],
"note":[["price","neutral","One forty-two. A man said good evening. ...No further action."]],
"end":["price","neutral","If you tell anybody about the doughnut, I'll arrest you. ...Is there another one?"],
"again":[["price","happy","Officer Price. Nothing again. There's more of it than last time. I brought my own doughnut."]]}
```

### 11.8 Singing goes free
`ul_tunnel`, the toll list at x 445: ON FOOT 1 TIN, SINGING FREE. A man, a broom across the track, a wall of tins.
1. He plays on the tins and Nico answers: PUNCH is the low tin (`tin_hit`, pitch 0.8), KICK the high one (1.3). Two notes, three notes, four notes; 60 ticks per note, both thumbs see the row of dots. Wrong: "That's another song. Also nice. Once more." The second mistake in a round counts as right: "Close enough. It's a tunnel."
2. After each round one more voice of the tunnel hums along (the barber, the man in the tub, the one with the tomato).
3. Everybody stops. SING. One note (`foghorn`, high, short). 90 ticks of silence. `sung`.
4. `opener`. Along the tunnel, bubble after bubble: "Beans?" "BEANS?" "BEANS!"

*What stays:* the empty tins hang along the tunnel with candles in them. A new line on the toll list: COURIER: FREE. PLEASE DON'T SING.

```json
{"id":"nc_odd_toll","card":"Two hundred tins, no opener",
"air":[["nc_toll","neutral","Toll gate, Tunnel 3. One tin on foot, singing goes free. Nobody sings. I've got two hundred tins here, and no opener."],["tess_radio","happy","Nico. How's your voice? ...No, don't tell me. Bellwether, turn your radios down."]],
"meet":[["nc_toll","neutral","You'll have to do it properly. It's on the sign. I'll start you off."]],
"sung":[["nc_toll","neutral","...Go through. Go through as often as you like. You never have to do that again."]],
"opener":[["nico","neutral","There's an opener on my keys."],["nc_toll","surprised","...BEANS!"]],
"end":["nc_toll","happy","Beans at one, peaches at half past, and one with no label at two. It was also peaches."],
"again":[["nc_toll","neutral","Toll gate. We're down to the ones with no labels. We'd like somebody here when we open them."]]}
```

### 11.9 Eight inches
`fr_dockgate`, the kennel at x 1190, BEWARE OF THE DOG. Out comes Major, eight inches high. He walks in front, 50 u/s, to the west; Nico keeps within 60 u of him (a line as a leash). Pull, and Major sits down until everybody has stopped pulling.
1. x 1090, a traffic cone. He barks three times (`dog_bark`, pitch 1.4). At the third the cone falls over. `cone`.
2. x 820, the hoarding PRIVATE PROPERTY. He reads it, head on one side. Then he lifts a leg. 200 ticks. Nico turns his back. `sign`.
3. x 420, the guard booth of the Gray Jackets, empty since the summer. He goes in, turns round three times, sits down on the chair. Two ears in the window. GOOD DOG.

*What stays:* he is on duty there, with a cap. When Nico passes he barks, once. On the kennel hangs a card: AT WORK.

```json
{"id":"nc_odd_dog","card":"He's eight inches tall",
"air":[["nc_watch","neutral","Night watch, the Co-op. My knee's gone, and the dog needs his walk. His name's Major. He's eight inches tall. Don't mention it to him."],["tess_radio","neutral","Nobody's mentioning it. Nico, don't mention it."]],
"cone":[["tess_radio","neutral","What was that?"],["nico","neutral","A cone. It's been dealt with."]],
"sign":[["tess_radio","neutral","It's gone quiet. What's he doing?"],["nico","neutral","He's answering the sign."]],
"end":["nc_watch","happy","He won't come home. He says he's on duty. I've brought him his blanket and my old cap."],
"again":[["nc_watch","neutral","Night watch. Major's been standing at the door since ten with the leash in his mouth. He won't say what he wants."]]}
```

### 11.10 Nine gloves (once)
`bw_steps`, the rail. On its posts (x 355 to 603, every 31 u) sit nine single gloves, one for every winter the pier was shut; they have been in the picture since Act IV. A woman of sixty in a good hat holds up her left hand: a cream glove, two buttons, one missing.
1. TRY THIS ONE at any post; he brings her the glove. The wrong ones get the lines of `wrong` in this order. After two of them the bubble with her glove appears again, larger.
2. The fifth (x 479) is hers. `right`. 60 ticks.
3. `walrus_open`, or `walrus_done` if 11.11 has been played.
4. PUT THEM TOGETHER.

*What stays:* two gloves on the fifth post, one in the other. After every sign-off (chapter 3) another post has a pair, until all nine have one.

```json
{"id":"nc_odd_glove","once":true,"card":"Nine gloves and no hands",
"air":[["nc_glove","neutral","I've got one glove. I've had it nine years. They tell me there's a railing on the Steps with nine gloves and no hands."],["tess_radio","neutral","Hold yours up to the telephone, ma'am. ...No. You're right. Nico'll come and look."]],
"wrong":[["nc_glove","neutral","Too big. That's somebody's husband."],["nc_glove","neutral","That's a child's. Put it back where it can be seen."],["nc_glove","neutral","That's a left one. I've got a left one."],["nc_glove","happy","No. But what a color."]],
"right":[["nc_glove","surprised","...It's cold."],["nc_glove","neutral","The wind was terrible, the night they closed. He said, hold on to your hat. So I held on to my hat."]],
"walrus_open":[["nc_glove","neutral","Then I went and asked the walrus something, to cheer myself up. And all the lights went out. I never did get the answer."]],
"walrus_done":[["nc_glove","happy","Then I went and asked the walrus something. ...I heard his answer on the radio. He was right, you know."]],
"together":[["nc_glove","neutral","I've gotten used to cold hands. Put them up there together, would you? They'll have a lot to tell each other."]],
"end":["nc_glove","happy","Eight to go. Say it on the radio, dear. It's a long railing, but somebody's been keeping it tidy."],
"stay":["tess_radio","neutral","If one of your hands is colder than the other, Bellwether: the Steps, by the railing. There's eight left."]}
```

### 11.11 Something in his throat (once)
`bw_midway`, Harold in his glass case (x 930).
1. "KNOCK." Four blows, of any kind; each time something falls into the tray and he says a line of `out`: a button, four dimes ($0.40, really paid), a tooth, a card, yellow at the edges.
2. `card_lines`. Then READ IT, into the pay phone on his case: `read`.
3. If 11.10 has been played: `known`.

The closing line on the sheet ties the two calls together, whichever came first. Nobody explains it.

*What stays:* the card hangs in the case, framed. From now on Harold prints one card per show, free: a word about a lamp that is still dark (`lamps`, one per district; the string of designer 5 decides which).

```json
{"id":"nc_odd_harold","once":true,"card":"SOMETHING IN MY THROAT",
"air":[["harold","neutral","GOOD EVENING. THIS IS HAROLD. I HAVE SOMETHING IN MY THROAT."],["tess_radio","surprised","Harold? How are you even calling?"],["harold","neutral","COLLECT."]],
"meet":[["harold","neutral","KNOCK."]],
"out":["NOT MINE.","THOSE ARE YOURS. YOU WERE IMPATIENT.","ALSO NOT MINE.","THAT IS IT."],
"card_lines":[["nico","neutral","It's dated. That's the last night of the pier."],["harold","neutral","A LADY ASKED ME SOMETHING. I WAS PRINTING. THEY TURNED ME OFF."],["nico","neutral","What did she ask?"],["harold","neutral","THAT IS BETWEEN HER AND ME."],["nico","neutral","...It says YES."],["harold","neutral","IT WAS A GOOD QUESTION."]],
"read":[["tess_radio","neutral","If you asked Harold something on the last night of the pier: it's yes. He won't tell us what it was. But it's yes."]],
"known":[["nico","neutral","I think I know who that was."],["harold","neutral","I KNOW YOU KNOW. IT IS ON THE SIGN."]],
"end":["harold","neutral","SHE HAD ONE GLOVE ON."],
"lamps":{"old_quarter":"KETTLE STREET IS DARKER THAN IT LOOKS. IT LOOKS DARK.","canal_market":"A LAMP IS OUT BY THE WATER. THE WATER HAS NOT NOTICED.","ironworks":"SOMETHING IS OUT AT THE IRONWORKS. IT IS NOT THE MEN.","neon_mile":"THE MILE HAS ONE THOUSAND LIGHTS. IT IS SHORT ONE.","underline":"GO DOWN. BRING A MATCH.","floodgate":"IT IS DARK AT THE GATES. SAY GOOD EVENING.","boardwalk":"LOOK BEHIND YOU. NOT NOW. LATER.","uptown":"SOMEBODY RICH IS SITTING IN THE DARK. HE HAS NOT NOTICED EITHER."}}
```

### 11.12 How does it go?
`up_velvet`, eight chalk squares from x 690 to 790; the eighth lies across the brass line.
1. `meet`. Nico shows it: the stick to the right and JUMP on the beat, 36 ticks apart, 10 early or late is fine. Each square is one wooden note higher. Mistakes do not matter, he is only showing.
2. HOLD THE UMBRELLA.
3. *His turn.* JUMP is now a bubble of Nico's, "HOP!", and the man jumps on it. He hesitates before the fourth and before the eighth square (30 ticks later than the beat): the thumb has to wait for him. Too early: he stands on one leg and rows with his arms, 40 ticks. Before the eighth: `line`.
4. He lands on the other side and throws up his arms. One window goes on. Somebody claps. Then four windows. `clap`. He hops back by himself, without a mistake.

*What stays:* an umbrella hangs on the railing at x 640, with a card, TAKE IT (weapon `umbrella`, always there). The squares go on to TWENTY, along the white houses, in another handwriting.

```json
{"id":"nc_odd_hopscotch","card":"How does it go?",
"air":[["nc_umbrella","neutral","There's a hopscotch on Velvet Street. I'm fifty-four. I own two umbrellas. Nobody's looking. How does it go?"],["tess_radio","neutral","Two umbrellas. Nico, this is an emergency."]],
"meet":[["nc_umbrella","neutral","Good evening. I've read about it. I understand there is a stone."]],
"line":[["nc_umbrella","surprised","...That's the brass line."],["nico","neutral","That's square eight."]],
"clap":[["nc_umbrella","surprised","...They were looking."],["nico","neutral","They're clapping."],["nc_umbrella","happy","Then I'll go back the way I came."]],
"end":["nc_umbrella","happy","I only own the one umbrella now. I needed a hand free."],
"again":[["nc_umbrella","happy","Good evening. I've told the office about it. There are six of us here. We've all brought umbrellas."]]}
```

## 12. Small lines

### 12.1 The bus, and the air

`bus`: caption after the last box of a call, never twice in a row; the first call always gets the first line. `nudge`: chapter 3. `dead`: when the record is over, every 900 ticks, each at most once per show; a line that begins with `+` only comes after the one before it.

```json
{"bus":["Bus is outside.","Bus is outside. The driver says hello. He says it like he's tired.","Bus is outside. Somebody left a sandwich on your seat. It's from me.","Bus is outside. You're the only passenger. Sit where you like.","Bus is outside. He's put a sign in the front. It says NOT AGAIN.","Bus is outside. It's been outside for a while. It didn't want to say.","Bus is outside. He asked if he gets a dedication. I said, drive.","Bus is outside. He's learned to take the corner. Hold on anyway."],
"dead":["That was the whole record. I'm now reading you the back of a cereal box. Riboflavin.","Still here. I've alphabetized my pencils.","Kettle Street After Dark, now with silence. You heard it here first.","I'm out of records on this side of the room. The other side needs shoes.","This is the sound of me drinking coffee. ...And that was it.","I know a poem. I know half a poem.","My mother would have sung something here. I'm going to hum. You've been warned.","Weather: some.","A listener asks if he's all right. He's late. That's how you know it's him.","I've got a cowbell. I'm not going to use it. I just want you to know.","+...I used it.","Traffic report. There's a bus. It's parked.","I could turn the record over. It's the same song, but sadder.","If you're just tuning in: so am I."],
"nudge":["Three lines, Vale. I'm only saying.","Somebody on two. They say it isn't urgent. It's always urgent.","The board's lit up like a birthday. Whenever you like.","No hurry. I've got a whole box of records and most of a sandwich."],
"dead_cat":["Somebody just walked across the desk. Thank you, Static. That was Static."]}
```

### 12.2 While he is out

`hint`: under the HUD, the first three times a kind is played. The others are captions of Tess's (`tess_radio`), at most two per call.

```json
{"clear":{"hint":"One of them wears a hat. When he goes down, the rest lose heart.","loud":"That was the loud one. I could hear him from here.","half":"Halfway, by the sound of it.","last":"One left. He's thinking about it."},
"shutter":{"hint":"Hit whoever hits the shutter. Nobody near: ACTION puts your back against it.","half":"That's the second chorus. Hold on till the trumpet.","low":"I can hear that shutter from here, and I'm across town.","last":"Last verse. Nobody gets in till he's done singing."},
"paint":{"hint":"One hit stops a brush. They paint three walls at once.","half":"Which wall? I can't see walls. It's radio.","word":"They finished one. Somebody has to look at that over breakfast.","last":"That's the last bucket."},
"chase":{"hint":"Hold the stick. Jump what he throws. Hit him from behind.","hold":"That's one. He's still going?","hold2":"That's two. I'd sit down, if I were him.","far":"He's getting away. Take the corners tighter. ...I say that sitting down."},
"duel":{"hint":"The ring pushes back. Watch what he always does.","half":"I'd do the commentary, but I'd have to make it up. ...And somebody's DOWN!","cheat":"Somebody booed. I heard it.","last":"Shake his hand when you're done. It's that kind of street."},
"dark":{"hint":"A breaker that's off hums. The louder, the closer.","one":"One's on. I saw that from the window.","two":"That's two. Somebody down there just said 'Oh.'","out":"It's gone dark again. Somebody doesn't like the view."},
"walk":{"hint":"Nobody touches them under a lamp. ACTION: WAIT HERE. ACTION: COME ON.","start":"Slowly, Nico. Walk like there's nowhere you have to be.","nerve":"I heard that. Ask if they're all right.","last":"Last stretch. You can see the door, can't you?"},
"carry":{"hint":"Set it down on a bench before you fight. ACTION puts it down.","crack":"What was that? ...Don't tell me.","half":"Both hands, Nico. BOTH hands.","last":"Nearly there. Don't celebrate."},
"haul":{"hint":"What they drop goes back inside. Bang on the van and something slides out.","in":"One's in the van. It's all right. Vans have doors.","half":"Ask them where it's going. ...On second thought, don't.","last":"Somebody's already putting the furniture back. I can hear them disagreeing."}}
```

### 12.3 The line went dead

In turn, on the sheet after a lost call. Nobody was hurt, somebody else was there.

```json
[["tess_radio","neutral","They're all right. They rang to ask if YOU were."],["tess_radio","neutral","Sit down a minute. They said they'd hold."],["tess_radio","neutral","That one got away. Happens on the radio all the time."],["tess_radio","neutral","Still there? Good. That's the half I was worried about."]]
```

### 12.4 Three o'clock

One of them at each sign-off, in this order; from the seventh show on by dice.

```json
[["tess_radio","neutral","Three o'clock. Nine calls, and nobody's sitting in the dark who doesn't want to. Good night, Bellwether. Go home, Vale."],
["tess_radio","happy","That was Kettle Street After Dark. The courier's shoes would like to say something. ...They're asleep."],
["tess_radio","neutral","Three o'clock. If you didn't get through tonight, leave a lamp on. We'll see it."],
["tess_radio","happy","That's the show. Somebody out there still owns a tuba. Good night to everybody who lives underneath it."],
["tess_radio","neutral","Three o'clock. This is where I take the headphones off, and it gets quiet. ...Listen to that. That's you."],
["tess_radio","happy","The lines are going to sleep. I'm told that's a thing people do as well. Good night."]]
```

### 12.5 New speakers

For `characters.json`; all with `"portrait":""` (the lamp of the caller's line is shown instead, see chapter 4).

```json
{"nc_lindqvist":"Mr. Lindqvist","nc_somers":"Mrs. Somers","nc_chandler":"Pell & Daughters","nc_amsel":"Mr. Amsel","nc_groom":"Man with a Ring","nc_boats":"Boats by the Hour","nc_library":"Lending Library","nc_switch4":"Switch House 4","nc_fitter":"Fitter, Shed 5","nc_sparky":"Sparky","nc_corpse":"The Body in Act Two","nc_ardent":"Hotel Ardent","nc_daughter":"Daughter","nc_orpheum":"Orpheum, Stage Door","nc_lowlight":"The Low Light","nc_barber":"Barber, Tunnel 3","nc_bather":"Man in a Tub","nc_gardener":"Tunnel 3, Tomatoes","nc_lost":"Lost Property","nc_tender":"Bridge Hut","nc_father":"No. 1, Top Floor","nc_watch":"Night Watch","nc_tug":"Tug Red Lady","nc_lobster":"Lobster Hotel","nc_wife":"Couple on Two Phones","nc_tailor":"No. 2, Velvet Street",
"nc_norbert":"Norbert Pym","nc_crisp":"Barney Crisp","nc_olsen":"Sig Olsen","nc_encore":"Johnny Encore","nc_norris":"Norris","nc_binns":"Corporal Binns","nc_reggie":"Reggie Strand","nc_lisle":"Mr. Lisle",
"nc_catlady":"Lady with a Cat","nc_tully":"Mrs. Tully","nc_tenant":"Man in Pajamas","nc_dancer":"Man at the Canal","nc_dancerw":"His Wife","nc_idawife":"Furnace Man's Wife","nc_olly":"Olly","nc_toll":"Toll Gate","nc_glove":"Lady with One Glove","nc_umbrella":"Man with Two Umbrellas"}
```

## 13. For the builder

### 13.1 What is kept

|Key|Value|Meaning|
|-|-|-|
|`nc_open`|flag|the lines are open (set by designer 4's first scene in the booth)|
|`nc_show`, `nc_row`|0 to 8|slot of the running show; calls won in a row in it|
|`nc_board`, `nc_hold`|three ids, one id|the cards that lie there and the one still holding: a save does not reroll them|
|`nc_taken`, `nc_won`, `nc_shows`|int|calls taken (seed of the dice), won (Off the air, silent caller), sign-offs (pairs of gloves)|
|`nc_calls`|id: [won, best bells]|`again` and form B come from `won`|
|`nc_last`|2 kinds, 8 callers, 1 room|what may not come next|
|`nc_heat`, `nc_best`|district: 0 to 10|chapter 7|
|`nc_service`|district: number of the show|when the keeper was last useful|
|`nc_lamp_*`, `nc_word_*`, `nc_keeper_*`, `nc_odd_*`|flags|8.2, 8.4, 9, 11|

A save without these keys starts at 0; a save after `act4_done` gets all eight districts at once, and the first three calls are the fixed ones there as well. New Game+ keeps `nc_best`, `nc_shows`, the best bells and the hats; everything else starts again.

### 13.2 What the engine does not have yet

|New|Where|Lines|For|
|-|-|-|-|
|`world.call_lost()`: a branch in `on_player_defeated` like the ladder's|`world.gd` 470|20|all|
|`room.gesture(word, at)`: the word on the ACTION button, waits for a fresh press|`hud.gd`|35|chapters 9, 11|
|a hat on the head anchor of any fighter, which can fall off|`actor.gd` (5 needs the same for prizes)|40|all|
|`room.token_max`; `enemy.apply_heat(h)` through `hp_mult` and `power_mult`|`room.gd` 974, `enemy.gd`|15|heat|
|`enemy.lose_heart()`: turns round, a line of `home`, walks off, counts as beaten, pays|`enemy.gd`|25|`clear`|
|`player.always_run`|`player.gd`|6|`chase`|
|the thief between two rooms: health, holds, lead go with `change_room`|`chase.gd`|60|`chase`|
|weapon flag `gentle`: ACTION sets down, PUNCH shoves, KICK at 60%, GUARD turns his back|`player.gd`, `weapons.json`|70|`carry`|
|passenger: `npc.gd` mode `home` with `path`, `nerves`, `wait()`, `come()`, touch radius 26|`npc.gd`|90|`walk`|
|`room.dark_brawl`: farther than 60 u from Nico foes are targets for foes, half damage|`room.gd` 940|12|`dark`|
|errands `bash`, `letter`, `piece`, `kickit`, `line`, `whistle`, `lever` (`switch` exists)|`Story.on_errand`, passed on to `Calls`|10|kinds|
|a carried thing in both hands of a foe and on the shoulder of a runner|`enemy.gd`, `errand.box` exists|15|`haul`, `chase`|

One script per kind (about 120 lines), eight hats (about 90 each), twelve odd calls (about 80 each), board, show and pay (about 350): 3,200 lines in all.

### 13.3 The first show, as it has to feel

|Clock|Cards|Played|Then|
|-|-|-|-|
|12:00|Suds; the ball court|Suds, 70 s|three bells, the bar jumps, the next card lies on the button already|
|12:20|the ball court (still holding); the anchor; one more|the ball court|two calls won in the Old Quarter: **the first lamp**, after six minutes. Suds signs: "Does it need washing?"|
|12:40|the anchor; the cat; one more|the cat|no fight. An orange cat comes down the stairs|
|1:00|no second odd call in the first show|the clock for Miss Hollis|the first time ACTION means "gently"|
|1:20, 1:40|chapter 3|`dark`, `shutter`|Tess has to fill the air for the first time, because somebody could not find a breaker|
|2:00, 2:20|chapter 3|own call of the Old Quarter|second lamp there. The next card 1 is a hamburger|
|2:40|LAST CALL|the hamburger|ZIPPER. The third lamp of the Old Quarter. Its string burns|
|3:00|sign-off|-|about 32 minutes, two levels|

The dice are weighted so that this can happen: in the first show card 1 always belongs to the Old Quarter until its three lamps burn, and the rule about the last place does not count for it.

### 13.4 Tests

|Test|Passes when|
|-|-|
|data|every block of this file parses; boxes at most 150 characters, cards 34, shouts 60; every `who`, room, sheet and exit exists; one `own` per district|
|one button|a PUNCH bot and a KICK bot each win every kind in form A and all eight hats at the district's tier, H 0, in 8 of 10 runs|
|do nothing|every kind ends by itself or brings the foes to Nico within 240 s|
|board|2,000 boards per stage: no closed district, no district or kind twice, no call whose `req` is false, 1:00 has an odd call while there is one|
|nothing left behind|after won, lost and closed calls: `Story.busy`, locks, arena, darkness, `always_run`, `gentle`, calm, hats, timer are all back|
|saving|in every slot and in the middle of every kind: same board, the call is card 1|
|heat|H 0 to 10 at levels 18 and 30: no strip under 70 ticks, no ring under 48, never more than five foes, never more than six sheets|
|rhythm|tap to control at most 540 ticks, last blow to NEXT CALL at most 120|
|eyes|one picture of every call at tick 120, of the eight gestures and of what the twelve odd calls leave behind|

## 14. Pictures and sounds

Nobody needs a new character sheet: people are existing sheets with something on their head.

|Group|What|Pictures|
|-|-|-|
|hats of the eight|burger (4 layers), admiral, whistle helmet (2: steam), mirror ball (2: hatch), candle helmet (flames separate), cone, top hat, top hat with lobster, napkin swan|14|
|hats of the crews|yellow paper cap, straw boater; the loud ones: bobble hat, propeller cap, party hat|5|
|hats of the others|nightcap, flowers, stage dagger on a headband, cap, headscarf (Mrs. Tully, `townd`), good hat (the lady with the glove, `townd`), bowler (umbrella man, `clerk`), wool cap (Olly, `teddy` at 0.85), miner's cap (toll man, `townb`)|9|
|loot|tuba, anchor for the basket of `moved_bike`, book, cage with Gloria, foghorn, portrait|6|
|carried, with every step of damage|cake, grandfather clock, plates, ship in a bottle, tomato in a pot, lobster in a bucket, swan (swan, goose, duck, puddle)|24|
|removed|counter, scales, ice, stool, eel tank, sign; three TV sets, radios, antenna, armchair, box REGRETS; tub with man, mat, soap, rubber duck, towel; duck pond, row of ducks, bell, bear; chair (4 tints), aunt on a chair, table radio|24|
|walls|one brush alphabet (18 letters, tinted), eight finished words, a bent shutter in 4 steps|30|
|props|paint bucket (weapon), chalk line, tin with a number, laid table with two chairs, heap of bulbs, lever at the gate post, breaker with spark, nine gloves and the pair, tin lantern, framed card, chalk cross, squares to twenty, small cards (WIDE AWAKE, AT WORK, TAKE IT, the toll line)|24|
|animals|orange cat (sit, walk, lie, on the lap), four ducks; Major is `biscuit` at 0.6 with the cap|3 strips|
|sky|stars over the Neon Mile, 640x240|1|

**Sounds, new:** `meow`, `purr`, `quack`, `tuba_blat`, `zipper`. Everything else is there (`tin_hit`, `whistle`, `foghorn`, `lock_click`, `desk_bell`, `applause`, `neon_buzz_loop`, `dog_bark` in other pitches).
**Music:** the record of a call is the fight track of its district, from the start, once. **When it is over the music stops**, and the rest of the fight happens in the sounds of the street, with Tess in between. One new quiet piano loop for 11.2, 11.10 and 11.11.
**Size:** about 4 MB of pictures, 0.5 MB of sound.

## 15. If time runs short

Goes first: form B of `haul`, `shutter` and `duel`; then "he wears it wrong" (9.3 comes with the tricks of the original); then the twists `roofs`, `payday`, `fog`; then `nc_odd_ida` and `nc_odd_toll`; then the kind `haul` (its five calls become `clear`, the texts still fit).
Never goes: the eight gestures, the strips of the calls nobody took, the next card on the button, the first letter that stays, the silence when the record is over.
