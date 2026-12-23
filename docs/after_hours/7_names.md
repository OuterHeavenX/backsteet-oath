# 7. NAMES OF PICTURES (binding for whoever paints and for whoever writes scripts)

A picture is asked for by its name, and a unit test compares both sides. So nobody invents a name: what is missing here is asked for, not guessed. Sizes are screen units (28 u are one meter), width x height, foot in the middle of the lower edge unless a line says otherwise. "3" behind a size = frames, counted from 0. Descriptions: `6_art.md` 11.2, `1_calls.md` 6 to 11, `3_line.md` 5.2, `2_bigtop.md` 8 to 9.

## 7.1 Rendered things (`tools/scenery/things/<group>.py`, in the game `SpriteLib.draw_thing(self, "<name>", frame, at)`)

### Made by the painter of the room, in that room's light

|Name|Size, frames|What, frame by frame|
|-|-|-|
|**group `sx_landing`**|||
|`tally5`|14 x 8, 5|one bundle of the tally on the wall: 1, 2, 3, 4 strokes, 4 strokes and the cross stroke; upper left corner is the anchor|
|`more`|44 x 22|the second field of the tally, headed ROOM FOR MORE.; upper left corner|
|`armchair`|52 x 54|(440, 242) wine red, turned to the fire, darning mushroom|
|`mugs`|104 x 20|ten mugs on hooks x 126-230, y 122-142; upper left corner|
|`board_train`|14 x 6|the brass train on the gold line; center|
|`glass_amber`, `glass_green`|22 x 22|a station's glass on the line board, lit from inside; center. Dark glass is in the wall|
|`handcar`|190 x 62, 8|the car of the ride from the side, nose left; the handle goes once down and up in 8 frames, the wheels turn on by an eighth; nobody on it. Grips at frame 0: written into the report|
|**group `sx_bore`**|||
|`drawing_1`, `drawing_2`, `drawing_3`|14 x 18|Nico as the inspectors draw him, on the notice board: a potato with a scarf; two ears and a yellow jacket; quite good, signed INSP. 14|
|**group `sx_salt`**|||
|`icicle`|12 x 22, 3|hangs (anchor: upper middle); lies broken; crumbs|
|**group `sx_kettle`**|||
|`foot_print`|10 x 5, 2|left, right, from above, walking to the right; center|
|`foot_stain`|30 x 10|center|
|`tea_puddle`|46 x 15|center|
|**group `sx_sea`**|||
|`mirror_win`|56 x 22|the whole platform with everybody on it, in the train's middle window; center|
|`train_far`, `train_near`|480 x 118|Number 9, wall with seats and wall with doors, windows cut out; anchor: left end of the car, y 206|
|`train_beams`|480 x 54|five bars of light on the platform, to be drawn additive; anchor: left end of the car, y 214|
|`paper_train`|only if it has to move; else it stays in the picture of `sx_kettle`||
|**group `bw_bigtop`**|||
|`company`|420 x 72, 4|the ten guests hand in hand with their hats on: stand, bow, up, wave (`6_art.md` 6.7); upper left corner is the anchor, (430, 168)|

The light of Opening Day in `sx_sea`: `room.vis.mix(["sea_gold_a", "sea_gold_b"], n / 7.0, 0.5)`; a shutter: `room.vis.rise(["shutter3"], -150, 1.5)`. The strips of the tent (`6_art.md` 6.7) are named `crowd_w crowd_e an_tess an_walter an_benny an_drummer curtain front_heads`, with `acts` (`sit clap up`; Tess `listen talk laugh look`; Benny, Walter, the drummer `play`, `look`; the curtain `breathe`, `bulge`): `room.vis.life.play("crowd_w", "clap")`, once and back `play("crowd_w", "up", "clap")`.

`sx_kettle` shows Number 9 on the near track (x 454-934) with the same `train_far`, `train_near`. The seven shutters are LAYERS `shutter1` to `shutter7` of `sx_sea`; light states `sun1` to `sun7`; layers `sea_day_a sea_day_b sea_gold_a sea_gold_b sea_night_a sea_night_b`.

### Group `line` (light of `ul_station`)

|Name|Size, frames|What|
|-|-|-|
|`trunk_a`, `trunk_b`, `trunk_c`|26 x 22|three trunks: brown, green, red, each with other labels|
|`trunk_cart`|60 x 44|the trolley, loaded with five|
|`hatbox`|18 x 16, 4|the four pastels: rose, mint, sky, cream|
|`hatbox_open`|24 x 18, 3|it bursts: lid up, sides out, flat|
|`mail_sack`|22 x 18|CITY MAIL|
|`tea_urn`|24 x 40, 4|Mrs. Finch's urn on wheels, steam in four steps|
|`barrier_wait`|44 x 26|the barrier WAIT, standing by itself|
|`turnstile`|40 x 40, 4|the arm turns by a quarter of its way per frame|
|`sleeper_mouse`, `sleeper_news`, `sleeper_mouth`, `sleeper_caps`, `sleeper_case`|50 x 46, 2|an inspector asleep on a bench 46 wide: a mouse on the cap; under a newspaper; mouth open; two caps, one over the eyes; a suitcase as pillow. Frame 1: awake, sitting bolt upright|
|`signal_lamp`|12 x 30, 3|red, amber, green: painted lit, the script darkens the one that is off|
|`lever_red lever_amber lever_green`|18 x 36, 3|a lever of the signal box, its grip in its own color: upright, half, pulled|
|`ticket_up`|22 x 15, 2|what somebody holds up over his head, anchor in the middle: a ticket with a red stub; an empty dark slip with a question mark|
|`rope_ladder`|20 x 80|let down beside the wall for somebody who has been found|
|`bucket`|16 x 14, 2|standing, tipped|
|`line_phone`|40 x 46, 4|the telephone of Line 4 on the wall of the tunnel: a small shelf with a brass edge, a black apparatus on it, its number 4 on enamel. Hangs; rings, leaning left; rings, leaning right; the receiver is off, its cord hangs out of the picture. Lower middle of the shelf|
|`notice_paper`|24 x 30|a typed notice on a nail: red head line, gray lines, a stamp. Center|
|`blanket_lap`|32 x 24|a red and white checked blanket over the knees of somebody who sits and looks to the right (hips at 12 from the left, knees at 28): folds, fringe. Lower middle|
|`pier_stone`|78 x 42|HIGH WATER: a block of the old pier to stand on, seen from slightly above: the upper face reaches from 39 left to 39 right of the anchor, 15 up and 14 down, worn, with an iron ring; its wet side 10 deep below. Anchor: middle of the upper face|
|`mole_hole`|92 x 104|KNOCK FIRST: a hole in the tunnel wall as large as a person, broken bricks round its edge, boards that hold it, black inside, far away a lamp. Lower middle|
|`earth_heap`|66 x 28|the heap beside it, a shovel in it. Lower middle|
|`deck_chair`|74 x 56, 2|striped red and cream, on a wooden frame, for somebody who lies in it and looks to the right: 0 what is behind her (back rest, seat), 1 what is before her (arm rest, front leg, the end of a blanket, a thermos on the ground at the left). Lower middle, 4 above the edge|
|`triangle`|18 x 24, 2|a triangle on a red string, hanging from a finger: still; struck (bright). Anchor: the upper end of the string|
|`party_cake`|50 x 52|a trunk with a white cloth, on it a small lemon cake with one candle (not burning: the flame is the script's, its place is 50 above the ground). Lower middle|
|`cloth`|16 x 8|a folded white cloth|
|`hatch_lid`|32 x 30, 3|the lid behind the record shop's counter: shut, half, against the shelf. Light of `int_records`|
|`find_pin88 find_form find_map find_flower find_bill find_stand find_list find_needle find_whistle find_badge`|12 x 12|lost property, in this order: number 88 on a pin; a form in three colors; a map with a river that is not ours; a white flower in a cap of water; a bill LEAK, LARGE; a small stand with nothing on it and a tag; a list OCCUPANTS, NOBODY (26); a phonograph needle on cotton; a whistle; a badge FIRST DAY. Center|

### Group `tent` (light of `bw_midway@open`)

|Name|Size, frames|What|
|-|-|-|
|`pancake`|16 x 14, 3|turning in the air: flat, on edge, flat with the brown side. Center|
|`pan`|26 x 10|Duke's pan. Center of the handle's end|
|`tuna`|44 x 16, 2|flying; lying, one eye on Nico|
|`tuna_crate`|40 x 28, 2|the rolling crate: turned by an eighth|
|`pie_splash`|34 x 26, 4|cream pie on a face: hits, spreads, slides, drops. Center|
|`peanuts`|12 x 16|a bag|
|`coin_hat`|20 x 12|a hat with coins|
|`molehill`|40 x 16, 3|grows, stands, collapses|
|`trampoline`|90 x 24, 3|at rest, pressed, overshooting|
|`trapeze`|44 x 100|bar with two ropes; anchor: middle of the bar|
|`corner_stool`|26 x 26|stool with bucket and sponge|
|`harold_box`|40 x 70, 2|Harold's glass case on casters; asleep, awake (eyes lit)|
|`bouquet`|14 x 16, 3|three small bunches of paper flowers|

Already there: the mallet (`game/assets/weapons2/mallet.png`), barrels (`rally_barrel.gd`), umbrella.

Stills of the room `bw_bigtop`, mood `show`, `requires='never'` (the script shows them with `room.vis.show_state(name, on)` while it hides the strip of the same person): `stool_empty` (Benny is in the ring: his stool alone, region 315-353, 162-224), `stand_empty` (Birdie has Walter and his piano over her head: the bandstand's wall and platform without them, region about 366-432, 96-216), `desk_empty` (Tess is in the ring: the radio desk without her, region about 766-820, 96-172).

### Group `calls` (light of `oq_kettle`)

|Name|Size, frames|What|
|-|-|-|
|`loot_tuba`|34 x 30|carried on a shoulder. Center|
|`loot_anchor`|24 x 24|for the basket of a bicycle (`moved_bike`). Center|
|`loot_book`|16 x 12|VOLUME TWO. Center|
|`loot_gloria`|20 x 30, 2|a parrot in a cage: looks left, looks right. Center|
|`loot_horn`|30 x 22|the bridge's foghorn. Center|
|`loot_portrait`|34 x 42|a founder in oil, gold frame, very satisfied. Center|
|`carry_cake`, `carry_clock`, `carry_plates`, `carry_ship`, `carry_tomato`, `carry_lobster`, `carry_swan`|about 30 x 40, 4 each|0 whole, 1 a small mishap, 2 tied together, 3 still proud of itself. Cake with 100, 75, 50, 25 candles; a grandfather clock 24 x 58; a tower of 40 plates; a ship in a bottle, three masts; a tomato plant in a pot; a lobster in a bucket, whose mood falls; an ice swan, goose, duck, puddle. Anchor: the middle of the lower edge, where both hands hold it|
|`haul_counter`|64 x 34|`nc_cm_stall`: THE COUNTER|
|`haul_scales haul_ice haul_stool haul_eel haul_sign`|30 x 30|the scales; a block of ice; Lou's stool; the eel in its tank; the sign FRESH. MOSTLY.|
|`haul_tvbig haul_tvon haul_radios haul_antenna haul_armchair haul_box`|36 x 32|`nc_nm_sparky`: the big set; the one that is on (picture: a face); two radios; an antenna; the armchair (54 x 44); a box REGRETS|
|`haul_tub`|64 x 40|`nc_ul_tub`: the tub with the man in it, holding a brush|
|`haul_mat haul_soap haul_tubstool haul_duck haul_towel`|20 x 16|mat, soap, stool, rubber duck, towel|
|`haul_pond`|64 x 26|`nc_bw_ducks`: the pond|
|`haul_ducks haul_bell haul_bear haul_oneduck`|30 x 26|six tin ducks in a row; the bell; the big bear (44 x 58); one duck|
|`haul_aunt`|32 x 52|`nc_up_chairs`: an aunt on a chair, knitting|
|`haul_chair`|22 x 34, 4|blue, yellow, red, green|
|`haul_radio`|20 x 14|a table radio|
|`wall_letters`|14 x 18, 18|one brush alphabet, white with wet edges (tinted by the game), in this order: `A C D E F H I K L N O P R S T U V Y`. Lower left corner|
|`shutter_dent`|46 x 60, 4|dents over a shutter 46 wide: 20, 40, 60, 80 percent. Lower middle|
|`word_home word_lamp word_agnes word_sorry word_kettle word_nico word_come word_chair`|up to 150 x 40|the eight finished words of 8.4, each in its own hand: HOME; the street lamp made of the T; AGNES in gold leaf; SORRY IT TOOK SO LONG, getting smaller; KETTLE'S ON; NICO in chalk and a figure taller than the house; COME IN; PULL UP A CHAIR. Lower left corner. They begin with the letter that stands on the wall already, at the same size and place as in `wall_letters`|
|`chalk_line`|10 x 126|a chalk line across the lane. Upper end|
|`tin_dollar`|16 x 20|a tin with 1 DOLLAR on it|
|`laid_table`|60 x 40|a table laid for two, with a candle, two chairs|
|`bulb_heap`|50 x 18|a heap of bulbs|
|`gate_lever`|14 x 34, 2|up, down|
|`tin_lantern`|10 x 14|a tin with a candle in it, holes punched. Upper middle|
|`gloves_nine`|9 x 14, 9|nine single gloves on a post's top; number 4 (the fifth) is cream, two buttons, one missing|
|`gloves_two`|14 x 14|the two cream gloves, one in the other|
|`chalk_cross`|22 x 8|on the ground. Center|
|`hop_more`|260 x 14|chalk squares ELEVEN to TWENTY in another handwriting. Left end|
|`umbrella_card`|14 x 40|an umbrella on a railing with a card TAKE IT. Upper middle|
|`star_switch`|12 x 18, 2|a switch STARS, up, down|
|`cards_small`|20 x 12, 4|four small cards: WIDE AWAKE; AT WORK; FREE. PLEASE DON'T SING.; Harold's card, yellow, framed|
|`folding_seat`|22 x 34|a folding chair with a cup on it|
|`cat_sit cat_walk cat_lie`|26 x 24|the orange cat Funk: sits 2 (tail), walks 6, lies 2 (breathes)|
|`duck_walk`|14 x 12, 4|one of four ducks|
|`major_seat`|26 x 26, 2|two ears and a cap over a sill|
|`radio_hanger`|22 x 30|a portable radio, a coat hanger as its antenna|

The sky over the Neon Mile: `game/assets/fx2/stars.webp`, 640 x 240 u at density 2.

### Things of the story scenes: group `story` (light of the room each is used in)

Anchor: foot = the middle of the lower edge, hand = the hand that holds it. `_bit(.., {"own_light": true})` in `story.gd` leaves them untinted.

|Name|Size, frames|Anchor, what, who draws it|
|-|-|-|
|`record_case`|28 x 21|foot. The suitcase full of records beside the hatch; `callers.gd _suitcase`|
|`arthur_trunk`|34 x 15|foot. Canvas over wood, packed since 1939, label THE SEA; `callers.gd _trunk`|
|`hand_flowers`|18 x 22|hand. Late summer flowers tied with string; `callers.gd _flowers`|
|`hand_lantern`|10 x 16, 2|hand. The flame moves, the glow stays in the script; `callers.gd _lantern`|
|`record_box`|26 x 24, 2|foot. 0 red, A - M; 1 blue, N - Z; `callers.gd _box`|
|`drum_stool`|16 x 16, 4|foot. One turn, a quarter per frame; `callers.gd _stool`|
|`aid_tin`|19 x 18|foot. First aid, open, on the floor beside Nico's chair; `story.gd ah_off2`|
|`long_lever`|15 x 25|foot, the hub 15 up. Post and quadrant in the winding house; `callers.gd _long_lever`|
|`lever_arm`|5 x 24|the hub, upright, the script turns it; `callers.gd _long_lever`|
|`broom`|14 x 46|the middle where the bristles touch the floor, upright, the script turns it; `callers.gd _broom`|
|`cable_coil`|46 x 34|hand. Half wound up, its end trails to the right; `callers.gd _cable`|
|`mic_stand`|78 x 54|the foot of the stand is 17 to the left of the anchor, the red plug ends 55 to the right; `story.gd _microphone`|
|`canvas_roll`|84 x 36, 2|middle. 0 hangs between two people, 1 lies over one shoulder; `story.gd _canvas`|
|`photo_1959`|16 x 12|middle, den 6. Pinned to the pane of the booth; `story.gd _photograph`|
|`white_feather`|20 x 6|middle, den 6; `story.gd _feather`|
|`curb_lamp`|9 x 52, 2|foot. 0 dark, 1 burning; its light stays in the script; `story.gd _draw_curb`|
|`gray_files`|24 x 16|foot = the table top; `story.gd ah_list`|
|`third_sandwich`|7 x 8, 3|foot. 1 has a bite out of it; `story.gd _sandwich`|
|`plate_roof`|25 x 8|foot. Below them; `story.gd ah_m25`|
|`letter_bundle`|13 x 12|middle, den 6. Forty-nine letters and red signal wire; `opening.gd _bundle`|
|`arrived_plate`|72 x 11|middle. Lies over the right half of the board, its letters where the painted board of the evenings after has them; `opening.gd _arrived_plate`|
|`roof_note`|26 x 18|middle, den 6. FOR N. ROOF. BRING THE CLIPBOARD.; `opening.gd _note_on_the_booth`|
|`air_lamp`|7 x 9, 2|foot. The red lamp on her transmitter: 0 off, 1 on (the name `signal_lamp` belongs to group `line`); `opening.gd _red_lamp`|
|`request_card`|9 x 7, 4|middle, den 6. 0 a card, 1 its empty back, 2 a telegram (8 x 10), 3 the pad (9 x 11); `story.gd _paper`, `opening.gd _cards`, `_sailing`|
|`spoon_plate`|13 x 5, 2|middle, den 6. A plate of the Lucky Spoon: 0 empty, 1 something hot on it; `day_guest.gd plate`|
|`lamp_wreath`|24 x 26|middle. Nine paper flowers round the head lamp of Number Nine; `train_nine.gd _flowers`|
|`wet_sack`|16 x 21|foot. CITY MAIL off its hook; the drops stay in the script; `callers.gd _wet_bag`|

## 7.2 Weapons (`game/assets/weapons2/`, icons `icons2/w_<id>.png`), by hand with `tools/art2/ui/gen_items.py`

`signal_pole` (length 55, lamp 3.5 below the tip, like the one in the sheets `insp_weapon` and `reed`), `hatbox`, `cream_pie`, `sausages`, `bucket_paint` (a bucket of paint, thrown over heads). The first four have stand-ins.

## 7.3 Hats still to draw (`tools/art2/chars/wear_night.py`, sizes in `6_art.md` 10)

`major_cap bonnet fez rain_umbrella feather_hat sailor fox_fur brass_helmet headband88 buttonhole paper_crown plumber`. Not needed any more: hats of the seniors 7 to 12 (`green_shade mouse_cap two_caps headset cook_cap`).

## 7.4 Icons and papers (`tools/art2/ui`)

|Name|Where|What|
|-|-|-|
|`dr_check dr_gate dr_trunks dr_lost dr_phone dr_tea dr_dark dr_box dr_choir dr_whale dr_turnstile dr_who dr_tide dr_mail dr_hush dr_car dr_express dr_senior dr_cake dr_moles dr_last dr_clear`|`icons2/`|the door pictograms, white enamel on bottle green, exactly one red part (`6_art.md` 11.4)|
|`mk_cup mk_note mk_letter mk_new`|`icons2/`|small marks of a door card, 9 u, cream|
|`white_bottle mailbag ticket1 p_tuna p_whistle insp_mark`|`icons2/`|the bottle, the mailbag, ticket No. 1, a tuna, a brass whistle, the gang mark (a white cap from above, red ring)|
|`paper_ticket`, `paper_ticket_hole`|`assets/papers/*.webp`|ticket No. 1 large, 132 x 58 u at density 3; with the hole|
|`paper_letter`, `paper_letter_back`|`assets/papers/`|the envelope of 1939, 260 x 160 u, address left blank, and its back with the vignette|
|`paper_reply`|`assets/papers/`|the cream reply card, blank|
|`paper_note`|`assets/papers/`|telegram green, blank|
|`paper_program`|`assets/papers/`|the tent's program, yellow and red, blank fields for names|
|`letter_1` to `letter_12`|`icons2/`|the twelve envelopes small, 28 x 18 u at density 4, each with its hand and its mark (`6_art.md` 11.1)|
|`disc_a` to `disc_w`, `disc_k`, `disc_t`|`icons2/`|the twenty shelf labels, 40 u (`6_art.md` 11.3)|
|`rec_marquee rec_tide rec_rail rec_ladies rec_morning rec_floors rec_waltz`|`icons2/`|the seven records sold for tickets|

Icons of hats, prizes and kinds of calls exist (`icons_loops.py`).
