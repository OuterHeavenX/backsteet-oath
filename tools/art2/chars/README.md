# People: quiet scenes

How a sheet is built: the docstrings of `gen_chars2.py`, `poses.py`, `rig.py` and `pair.py`. This page is for whoever writes a scene. 1 unit (u) = 2 texels; a person is 48 u tall. The *anchor* is `actor.position`, the ground point; *in front* is the side they face.

## Poses

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand` | everybody | 6 | at ease; what people do in a conversation anyway | hands hang |
| `sit` | all seven | 5 | bench, stool, stoop, lawn chair | seat 11 u above the anchor; hips 3.6 behind it, feet 3 to 8 in front |
| `sit_talk` | all seven | 4 | comes by itself when somebody in `sit` has a line | as `sit` |
| `carry`, `carry_walk` | Nico | 2, 6 | what he has lifted lies on both hands; his near arm passes before his hair (everybody else hides both arms behind the head) | the thing stands on `carry_pt`, the top of his head, 50 up |
| `wave`, `cheer` | all seven | 4 | hello; hooray | arm goes up once, then only the hand moves |
| `phone` | all seven | 4 | on the telephone | the receiver and its cord are in the picture |
| `lean` | Nico, Tess | 4 | back against a rail | rail 27 u high; feet 4 to 7 in front. At a shop counter: y = counter y + 1 |
| `lean_on` | Nico, Tess | 4 | forearms on a rail or counter | 27 u high, hands 10 to 12 in front. In front of a counter y + 1, behind it y - 8 |
| `laugh` | Nico, Tess | 4 | bends over laughing | |
| `shy` | Nico, Tess | 4 | hand on the neck, looks down and back up | |
| `look_up`, `point_up` | Nico, Tess | 3 | the lamps, the wheel, a red light on a mast | |
| `offer` | Nico, Tess | 3 | holds something small out, or reads it | both hands 12 in front, 24 up |
| `stroll` | Nico, Tess | 8 | hands in pockets; becomes `stand` when they stop | keeps step with the ground, 40 to 50 u/s |
| `hold_hand`, `hold_hand_back` | Nico, Tess | 3 | holds the other one's hand in front / behind | hand 11 in front (behind), 18.6 up: facing each other both `hold_hand`, 22 u apart |
| `stroll_hold`, `stroll_hold_back` | Nico, Tess | 8 | hand in hand; becomes `hold_hand`(`_back`) when they stop | same way, 22 u apart, same speed: the one behind `stroll_hold`, the one ahead `stroll_hold_back` |
| `hold_prize` | Nico, Tess | 4 | arms round the plush walrus (nobody can walk with it) | the plush is in the picture |
| `slump` | Nico, Tess | 3 | on the floor against a wall | wall 10 behind the anchor |
| `headphones` | Tess | 4 | on the air | |
| `kneel_fix` | Tess | 4 | works on a radio | the radio is in the picture, on the floor 11 to 24 in front |
| `climb` | Tess | 4 | up a ladder, her back to us | hands on rails 18 to 19 u apart, 33 to 42 up; feet on rungs 0 and 7 up; the ladder is not in the picture; loops at 7 fps, move her up yourself |
| `back` | Tess | 3 | stands with her back to us, head back, eyes on something high; in the band jacket LAMPLIGHT can be read | |
| `bat` | Tess | 4 | at ease, bat on her shoulder | the bat is in the picture, as in the next two |
| `bat_walk` | Tess | 8 | walks off with the bat on her shoulder; at ease (`bat`) when she stops | |
| `bat_tap` | Tess | 2 | set in a lane: taps the boards twice, then waits, bat low | |
| `swing` | Tess | 7 | the aluminium bat, from the shoulder through; 21 ticks, plays once | hit at tick 9: 15 to 34 in front, 28 up |
| `sit`, `sit_talk` | Odette, Walter | 4 | a seat 14 u high. Walter's stool is in his picture, Odette's seat is not | hips 3 behind the anchor, feet 4 to 8 in front |
| `water` | Odette | 4 | a dented can over a flower pot, held in the near hand; one last drop now and then | spout 20 to 25 in front, 17 to 21 up |
| `knit` | Odette | 4 | on her own green kitchen chair (in the picture, seat 14 u), a yellow scarf, the ball on the floor | ball 14 in front, chair back 9 behind |
| `peek` | Odette | 3 | leans round a door, both hands on its edge | door edge 12 to 13 in front, hands 23 to 28 up |
| `look_down`, `look_up`, `laugh`, `offer`, `wave` | Odette | 2 to 4 | looks at a shoe; at the sky; laughs into her hand; holds something small out | `offer`: 13 in front, 26 up |
| `play` | Walter | 6 | on his stool (in the picture, seat 14 u) at the piano, eyes shut | keys 25 u high, 12 to 18 in front; he faces the piano: for a piano whose keys end at x, he stands at x + 11 and faces left |
| `sit` | Walter | 4 | stops playing and listens, hands on his knees | same stool, same place |
| `page` | Walter | 4 | turns a sheet of music (0.7 s), plays once, ends with the hands over the keys | the sheet 12 to 22 in front, 30 to 45 up |
| `offer`, `look_up`, `wave` | Walter | 2 to 4 | | `offer`: 13 in front, 26 up |

The Strands (`wear_strands.py`; the six = barker `strands_brawler`, tumbler `_flanker`, board man `_blocker`, Little Ed `_heavy`, mallet girl `_weapon`, juggler `_thrower`):

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand` | the six, Birdie, Pepper | 5 | a fist on the hip; Little Ed his hands in front of him | |
| `bow` | the six | 4, once | hat off, a wide sweep, folded at the hip; the last picture is held | the hat reaches 28 in front, hand 12 up; the mallet girl bows without a hat |
| `hammer` | the six; the three hired at the arch (`yard_brawler`, `yard_heavy`, `saints_flanker`) | 4 | nails something above the head; the mallet is in the picture | mallet head lands 11 in front, 52 up; feet stay |
| `cheer`, `look_up` | the six, Birdie (`cheer` also Pepper) | 4, 3 | as Nico's | |
| `offer` | the six, Birdie, Pepper | 3 | one hand held out: a ticket; juggler a ball, Little Ed a paper flower between two fingers, Birdie a small parcel in tissue paper, Pepper a taffy | hand 15 in front, 27 up; Little Ed 18 and 33, Birdie 17 and 30 |
| `crawl` | barker | 4 | on all fours, the hat stays on | 42 long, 34 high with the hat; 30 to 40 u/s |
| `sit` | Little Ed | 4 | on a bench that is too small, looks at his knees and up once | seat 14 up |
| `shy` | Little Ed | 4 | looks at his shoes, wiggles one, looks up | |
| `sit` | Birdie | 4 | on the boards, one foot in both hands; laughs about it in between | on the floor, no seat; feet reach 18 in front, 44 high |
| `sleep` | Birdie | 4 | sits, chin on her chest, a bubble at the nose | seat 14 up |
| `lean_on` | Birdie | 4 | one elbow on a rail, the other fist on the hip | rail 27 up, hand 16 in front |
| `hold` | Birdie | 2 | both arms up, holding a barrel over her head (the barrel is not in the picture) | hands 52 up, 11 behind and 12 in front |
| `slam`, `carry` | Birdie | 3 | her clap; her hug (`e_grab` plays `carry`) | |
| `laugh`, `wave` | Birdie, Pepper | 4 | | |

The Front Desk (`wear_desk.py`; the six = doorman `desk_brawler`, valet `_flanker`, umbrella man `_blocker`, porter `_heavy`, caddy `_weapon`, waiter `_thrower`; and `tuck`, `porter`):

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand` | the six, Tuck, the young porter | 6, 5 | hands behind the back, rises on his toes now and then; the waiter's napkin over his arm; the young porter his hands before the apron, looks round for the right floor | |
| `attention` | the six, Tuck, the young porter | 3 | a start, then heels together, chin up, hands at the seams; held | the umbrella man has his umbrella upright beside his foot |
| `bow` | the six, Tuck, the young porter | 4, once | a deep bow, one hand before the waist, one behind; 0.8 s, the last picture is held (`victory` is the same) | nothing further than 16 in front |
| `look_up` | the six, Tuck, the young porter | 3 | hands behind the back, head back, eyes on something high | |
| `cap_off` | the six, Tuck, the young porter | 4 or 3, once | takes the cap off and holds it before the chest; waiter and Tuck a hand on the heart; 0.8 s, then held | cap 10 to 22 in front, 25 up |
| `hammer` | doorman | 5, once | nails a notice; the mallet is the one in his hand (`equip_weapon`), not in the picture; 21 ticks | hit at tick 9: hand 13 in front, 38 up, mallet head 25 to 30 in front, 42 up |
| `knock` | doorman | 3, once | two polite knocks, then he listens; 28 ticks | door 17 to 18 in front, 37 up; knocks at ticks 5 and 14 |
| `dust_off` | doorman | 4, once | brushes a speck from the sleeve of the man beside him, twice, and is content; 52 ticks | the sleeve 18 in front, 30 to 33 up |
| `touch_cap` | doorman | 4, once | two fingers to the peak, a small nod; 38 ticks, then held | |
| `wave` | caddy | 4 | shy, small, looks at his shoes in between; the club under his far arm is in the picture | hand 11 in front, 36 up |
| `offer` | waiter, Tuck, the young porter | 3 | held out: waiter a card on a small plate, Tuck his folded white gloves (bare hands), the porter a ticket | hand 15 in front, 28 up; Tuck 17 and 33; the porter 14 and 26 |
| `sit`, `sit_talk` | Tuck | 4 | bolt upright on a low sofa, the napkin still in his collar; the sofa is not in the picture | seat 14 up; hips 3 behind the anchor, feet 5 to 7 in front; his coat tails lie 10 to 14 behind |
| `eat` | Tuck | 4 | stands, soup plate in the far hand, spoon in the near one, napkin in the collar; closes his eyes after each spoonful | plate 10 to 16 in front, 30 up |
| `gloves` | Tuck | 6, once | sits on the floor and pulls off his white gloves finger by finger, then bare hands on his knees; 5 s, the last part goes on breathing | on the floor, no seat; hips 6 behind, feet reach 17 in front |
| `wave` | Tuck | 4 | from the wrist, as one waves to a departing car | hand 13 in front, 43 up |
| `shelter` | umbrella man | 8 | walks and holds a big umbrella over somebody (the umbrella is not in the picture) | the stick 12 in front, fist 33 up |
| `guard` | umbrella man, Tuck | 2 | the open umbrella, burgundy and cream, before him | reaches 30 in front, from 9 to 50 up |
| `carry`, `carry_walk` | the young porter | 2, 6 | a box on both hands before him; the box is not in the picture | hands 12 in front, 23 up; stride 26 |

Pose key `weapon_behind`: what the game puts into the hand is drawn behind the figure in this picture (a club over the shoulder, a shut umbrella behind an open one).

The inspectors of Line 4 (`wear_line.py`, `specs_line.py`; the six = ticket inspector `insp_brawler` No. 7, runner `_flanker` No. 12, barrier man `_blocker` No. 3, porter `_heavy` No. 14, signalwoman `_weapon` No. 21, luggage clerk `_thrower` No. 40; and the guardians `boggs`, `reed`, and `finch` with the tea). "All eight" = the six, Boggs, Miss Reed:

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand`, `attention` | all eight | 2 | hands behind the back; a start, then heels together. The signalwoman and Miss Reed keep the pole upright before them | lamp 15 in front, 51 up |
| `watch` | all eight | 3 | takes out the pocket watch, looks, looks up; goes on looking | watch 14 in front, 35 up |
| `cap_off` | all eight | 4, once | the cap before the chest; the last picture is held | |
| `salute` (= `victory`) | all eight | 3, once | two fingers to the peak; held | |
| `cap_fix` | all eight | 3, once | the cap has slipped, both hands put it straight; held | |
| `bow`, `look_up` | all eight | 4 once, 3 | as the Front Desk | |
| `sit`, `sleep` | all eight | 2 | on a bench, hands on the knees; chin on the chest, cap over the eyes | seat 14 up; hips 3 to 4 behind the anchor, feet 9 to 13 in front |
| `sit_wall` | all eight | 2 | on the floor, back to a wall, breathing | wall 10 behind the anchor, feet 18 in front |
| `wipe` | ticket inspector | 4 | a cloth, small circles | 20 in front, 36 up |
| `guard`, `swing` | barrier man | 2, 5 | the barrier stands before him; he pushes it forward (contact 2) | guard: 10 to 35 in front; push: to 46 |
| `throw` | porter | 4 | a trunk over his head in the first two pictures, one left on his back; from the contact on his hands are empty: the trunk in the air belongs to the game | |
| `lift` | Boggs | 4, once | bends, takes hold, stands up with it on both forearms; held. What he lifts is not in the picture | hands 17 in front, 15 up; at the end 15 and 39 |
| `loaded1`, `loaded2`, `loaded3` | Boggs | 2 | walks with one, two, three trunks before him, W.B. on each | hands 16 in front, 30 up; the pile reaches 32 in front, 13 up for each trunk |
| `blind` | Boggs | 4 | a hatbox over his eyes, both hands feeling the way | |
| `sit_tea` | Boggs | 2 | on an upright trunk (in the picture, 14 up), a cup in both hands | |
| `lamp_flash` | Miss Reed | 4 | swings the lamp up and holds it, rays round the glass; contact 2, then 2 and 3 in turn | lamp 17 in front, 78 up |
| `wade` | Miss Reed | 4 | walks through water: cut off 9 above the anchor, foam on the line | the anchor stays on the bottom of the canal |
| `pour` | Mrs. Finch | 6, once | the pot in the far hand, the cup in the near one; ends with the full cup held out | cup 14 in front, 26 up |
| `offer` | Mrs. Finch | 3 | a steaming cup on a saucer | 15 in front, 27 up |

The pole of `insp_weapon` and `reed` is in the sheet in every fighting picture (`DRAWN_WITH` in actor.gd: the game does not draw `signal_pole` a second time). It is 55 long, the lamp 3.5 below its tip.

Old friends (`wear_friends.py`; Tess = `tess` and `tess_fair`):

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `pockets` | Nico | 4 | both hands in the pockets of his jacket, weight on one leg; looks at his shoe and lifts its toe | |
| `hold_sleeve` | Nico | 3 | somebody BEHIND him has him by the cuff: the arm goes back, the hand hangs from it; a glance back now and then | cuff 8 behind, 25 up. Not for holding somebody ahead of him: that is `hold_hand` |
| `hold_sleeve` | Tess | 3 | the cuff of the man in front of her between thumb and forefinger; she looks away, half a smile, then at him | fingers 14 in front, 26 up. Behind Nico in `hold_sleeve`, both looking the same way: 22 u apart. Also face to face, 22 u, when he stands in `guard` |
| `climb` | Nico | 4 | up a ladder, his back to us; same measures and rhythm as Tess's, so they can climb one behind the other | rails 18 to 19 u apart, feet on rungs 0 and 7 up; the ladder is not in the picture; move him up yourself. Not for a single post: the hands are too far apart |
| `lock_up` | Tess | 6, once, 0.73 s | the key into a lock behind her, round, click (0.36 s), out, hand into her pocket: that is held | lock 16 behind the anchor, 22 up; stand her that far from the door with her back to it |
| `notebook` | Price | 8 | opens her pocket book, writes three words, looks up, snaps it shut (2.2 s), rests; round after 4.8 s | book 10 in front, 30 up |
| `write` | Dot | 6 | the pencil from behind her ear (once), two lines on the order pad, a look over it, again | pad 9 in front, 26 up |
| `offer` | Dot | 3 | an empty diner plate, flat on one hand | plate 5 to 19 in front, its top 19 to 20 up: what is put on it (a coin, a cup) goes to 12 in front, 20 up |
| `cheer` | Pip | 5 | both fists up, jumps on the spot, 0.6 s a jump | feet 11 off the ground, fists 41 up |
| `sit` | `towna` to `townd` | 4 | the jogger with his elbows on his knees; the clerk with the case on his lap; the boy slumped, fists in his pouch; the lady with an arm round her shopping | seat 11 up, hips 3 behind the anchor, feet 4 to 9 in front |
| `look_up` | `towna` to `townd`, Dot | 3 | shades his eyes; a hand at the tie; hands in the pouch; a hand on her heart; Dot with the pad at her side | |
| `doze` | `towna` to `townd` | 4 | as `sit`, chin on the chest, breathing slowly | seat 11 up, as `sit` |
| `lie` | `towna` to `townd` | 2 | on the back, eyes shut, breathing slowly: the last picture of `knockdown` with a sleeping face | on the floor; the head is behind the anchor. Set `lying = true` as well, so that the shadow is long |

The House and the crane (`wear_tower.py`, `ball.py`):

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand` | all five | 3 to 5 | Quill both hands on the ivory crow; the twins arms hanging, fists shut; Mags fists on her hips | cane tip 11 in front of him |
| `talk` | Quill | 4 | the lecture: finger up, the book open, the cane under his arm | finger 17 in front, 46 up; cane reaches 20 behind |
| `offer` | Quill, Georgina, Mags | 3, 3, 4 | Quill an envelope with a red seal, Georgina something small and round, Mags a steaming bowl in both hands | Quill 17 in front, 33 up; Georgina 14, 25; Mags 16, 28 |
| `bend` | Quill | 3 | bends down to somebody on the floor and holds out the envelope | hand 20 in front, 13 up |
| `sit_floor` | Quill | 4 | on the floor against a shelf, legs out, glasses crooked | no seat; back at 11 behind, shoes 15 in front, 37 high |
| `reach` | Quill | 3 | as `sit_floor`, stretches after a paper that is out of reach | hand 17 in front, 26 up |
| `bend` | twins | 3 | both hands at the ground, picks up a sheet | hands 12 to 16 in front |
| `attention` | twins | 3 | heels together, chin up | |
| `sit`, `sit_talk` | twins | 3 | fists on the knees | seat 14 up |
| `sit`, `sit_talk` | Georgina | 4 | hands in her lap, looks down at them once | seat 14 up |
| `sit_offer` | Georgina | 3 | sits and holds out an envelope | seat 14 up; hand 11 in front, 25 up |
| `look_up`, `wave` | Georgina, clerk, Mags | 2 to 4 | | |
| `look_down` | Georgina | 3 | at what lies in her open hand | hand 9 in front, 23 up |
| `brooch` | Georgina | 4 | her hand goes to the golden horse and stays | |
| `lean` | Georgina | 4 | one arm along the sill of the cab, the other hand at her chin; says a word now and then | sill 28 up, reaches 16 in front |
| `lean_on` | Georgina | 3 | both hands on a rail | rail 28 up, 14 in front |
| `lever` | Georgina | 4 | both hands on a tall lever, pulls it towards her, lets it go back; the lever is in the picture | its foot 14 in front, knob 48 up |
| `lamps` | Georgina | 4, once | straightens up, the hands leave the lever, the light of many lamps on her face; the last two are held | as `lever` |
| `slump` | Georgina | 3 | sits bent, hands between her knees, on something 16 up | the anchor is at the SEAT, the feet hang 15 below it |
| `stamp` | clerk | 4 | raises the stamp, brings it down on the board he holds, looks at it | board 10 in front, 22 up |
| `sit` | clerk | 4 | the stamp on his knee; his feet do not reach the floor | seat 14 up, shoes 5 above the floor |
| `cheer` | clerk, Mags | 4 | | |
| `laugh` | Mags | 4 | | |

### The last hour (`specs_sea.py`, `wear_sea.py`)

Benches, crates and windows are not in the pictures. "once" = plays once, the last picture stays.

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand`, `attention`, `look_down` | Arthur | 2 | the green flag under his near arm | |
| `run` | Arthur | 8 | upright, one hand on the cap | |
| `watch` | Arthur | 4, once | takes the watch out, reads it, is content | |
| `answer` | Arthur | 4 | turns, one hand open, then goes on talking | hand 12 in front, 28 up |
| `flag_tap` | Arthur | 3, once | taps the floor with the rolled flag, twice (contact 1) | 11 in front |
| `flag_wave` | Arthur | 8 | straight arm, from low in front over the cap to the back and down again, 69 ticks at 7 fps | needs 45 to each side, 76 up |
| `phone` | Arthur | 4 | the receiver, the other hand smooths his coat | |
| `cap_off`, `lantern`, `offer` | Arthur | 4, once | cap before the chest; lantern raised; a ticket in the open hand | lantern 14 in front, 40 up |
| `sit` | Arthur | 4, once | sits down slowly (1.3 s) | seat 14 up; hips 4 behind, feet 5 to 8 in front |
| `sit_talk` | Arthur | 2 | | as `sit` |
| `write`, `write_book` | Arthur | 4 | at the high desk; `write_book` only has the book, for a desk that is in the room | desk 8 to 23 in front, its top 22 to 27 up |
| `hurt_high` .. `knockdown`, `down`, `getup`, `dizzy` | Arthur | | he sits on the floor, bolt upright, and holds his cap | |
| `wipe` | Crisp | 6 | on both knees, the cloth goes round | the stain is 7 to 15 in front |
| `kneel_still` | Crisp | 2 | the same, the cloth in her hand, and does not wipe | cloth 9 in front, off the floor |
| `glove`, `clip` | Crisp | 4, once | pulls the glove tight; punches a ticket (contact 2) | |
| `offer`, `cap_off` | Crisp | 4, once | a punched ticket; a hand on her heart (she has no cap) | |
| `sit`, `sit_talk` | Frank | 4, 2 | on a crate | seat 14 up; hips 4 behind, feet 6 to 9 in front |
| `drum` | Frank | 4 | brushes on the snare; the drum is in the picture | drum 8 to 23 in front, 19 up |
| `drum_air` | Frank | 4 | the same seat, two fingers on his knee, one beat short | |
| `count` | Frank | 4 | standing, two fingers on his thigh | |
| `offer`, `wave_off` | Frank | 4, 3, once | an open, empty hand; waves somebody off | hand 15 in front, 27 up |
| `look_up`, `hand_up` | Georgina in the coat (`georgina_coat`) | 3 | `hand_up` once: a hand rises half and stops | |
| `sit` | `georgina_coat` | 2 | | seat 14 up |
| `sit_back` | `georgina_coat` | 2 | seen from behind; nothing is drawn below 7 u: the bench stands before her | 16 wide |
| `sit_window` | `georgina_coat` | 2 | looks to the LEFT in the sheet itself (facing 1); only the upper half matters | seat 14 up |
| `wave` | `georgina_coat` | 6 | small, then larger, then with the whole arm; the last goes on | |

`arthur_hat` is Arthur without his cap: `wear_hat` takes it by itself when another hat goes on his head. Portraits: `arthur`, `crisp`, `frank`, `lost`, `phone` have their room behind them (`wear_sea.ROOM`; None takes it away).

The ball: `idle` (hangs), `fall`, `slam` (strikes the boards, contact 1), `stuck`, `stuck_hit`, `hurt`, `lift`, `sweep` (flies towards its front), `broken`; the names every fighter needs point to these. The anchor is on the floor, its lowest point 2 below it; 40 across, shackle at 43; the chain is not in the picture (crane_rig.gd draws it).

### The ring (`wear_ring.py`)

Guests of the Big Top and people of the last line. Chairs, stools, the trapeze and the hole are not in the pictures. "once" = plays once, the last picture stays.

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `bow` | Rhea, Lou, Duke, Otto, Jett, Mae, Kowal, Birdie, Benny | 4, once | each in their own way: a nod, a wide arm, stiff as a board, the hard hat at the chest, one leg back, gloves together, a hand's breadth, the real thing, both fists at the chest | Lou, Jett and Birdie need 30 to each side; a weapon hangs behind |
| `deck` | Kowal | 4 | lies in a deck chair, breathes, opens one eye now and then | anchor = that of the chair; seat 8 up at 9 behind; middle of the head 32 up at 10 behind, boots to 27 in front |
| `deck_talk` | Kowal | 2 | the head comes up, eyes open | as `deck` |
| `deck_point` | Kowal | 2, once | a thumb at what is before her, to the right | fist 8 in front, 32 up, the thumb 4 further |
| `darn` | Kowal | 4 | a red sock over one hand, needle and thread up and down | seat 14 up; hips 4 behind, feet 6 to 9 in front |
| `darn_talk` | Kowal | 2 | looks up, sock and needle in her lap | as `darn` |
| `dig` | Kowal | 4 | both hands shovel sawdust away between her feet; heap and crumbs are in the picture | flies up to 20 behind |
| `stuck` | Kowal | 2 | up to her hips in the ground, cross | ground line 21 above her soles: what is below is cut off by the game |
| `spin_kick`, `slide`, `uppercut` | Mae | 5, 4, 6 | what Nico learns from manuals, with his numbers | contact 1, 1, 2 |
| `sit` | Mae | 3 | on a corner stool, forearms on her knees | seat 16 up |
| `hang` | Jett | 3 | from a trapeze bar: legs behind, straight, in front; the script chooses (`loop_t` = 0, 1, 2 in every tick) | hands where `carry` has them, 52 up; he hangs 7 before them, so that arms and hands stay beside a hat; feet 9 off the ground |

### The story (`wear_story.py`)

Gestures the story scenes describe (`docs/after_hours/4_story.md`). Rail, broom, lever, bench and stool are not in the pictures. `<name>_talk` = the same with a talking mouth, two pictures, taken by itself while that person speaks.

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand`, `look_up` | Otis | 4, 2 | a thumb in the cardigan, off his post | |
| `sit`, `sit_talk` | Otis, Price | 4, 2 | upright, hands on the thighs | seat 11 to 14 up; hips 4 behind, feet 6 to 9 in front |
| `wave` | Otis, Price | 3 | the near hand beside the brim, never before the face | hand 15 to 17 in front |
| `stand` | Price | 4 | both fists on the belt | |
| `feel`, `feel_talk` | Otis, Nico | 3, 2 | on one knee, a flat hand on a rail that hums, the head bent to it, eyes shut; talking, the head comes up | hand on the ground, 12 (Otis) or 13 (Nico) in front |
| `drive` | Otis | 4 | at the window of a driver's cab, both hands low at the controls | hands 10 to 13 in front, 23 up |
| `lever` | Otis | 4, once | pulls a long lever down with both hands (`callers.gd _long_lever` draws it) | hands from 31 up, 15 in front, to 17 up, 12 in front |
| `hold_still`, `hold_still_talk` | Nico | 3, 2 | sits, his near hand held out to be bandaged | seat 11 up; hand 12 in front, 16 up |
| `tend`, `tend_talk` | Tess | 4, 2 | on both knees, two hands at work: on his hand (25 before him, 1 or 2 nearer to us), at a low shelf | hands 11 to 15 in front, 14 to 18 up |
| `write`, `write_talk` | Tess | 4, 2 | a card in one hand, a pencil in the other | |
| `broom`, `broom_talk`, `broom_up` | Tess | 4, 2, 1 | short steps behind a broom (`stride`), standing with it and talking, standing with it and looking up | the near hand is the upper one, the far one 8.6 further down the stick; `hand_angle()` = the direction of the stick from the upper hand to the floor, `callers.gd _broom` draws it there |
| `sit_down` | Frank | 3, once | lowers himself onto a stool | seat 11 up, hips 4 behind |
| `brushes`, `brush_beat` | Frank | 2; 3, once | sits at the drums of the bandstand, a brush in each hand; one beat, then he holds still (`drum` has a snare drum of its own in the picture) | seat as `sit` |
| `cap_hold`, `cap_hold_talk` | Frank | 3, 2 | bareheaded, his cap in both hands before his belly (the cap is in the picture, a wheat-colored one) | |
| `look_up` | Frank | 2 | reads the labels on a high shelf | |
| `cap_off` | Duke | 2 | his cap at his chest, his eyes on the ground | |

`birdie`: `cradle`, `cradle_talk` = somebody sits on her two forearms, 13 in front of her and 11 up, pose `sit`, drawn behind her arms (Arthur, `ah_plaque`).

`dot_coat` is Dot in her good coat (`specs_story.py`), for the evening she comes back from supper: only `idle`, `walk`, `talk`, `stand`, `sit`, `sit_talk`, `wave`, `look_up`, `offer`.

All seven: Nico, Tess, Mara, Eli, Dot, Kiki, Benny. A name somebody has no drawing for falls back to `stand`, `talk` or `walk`. Tess in the band jacket is `tess_fair`: every pose of hers, no headphones. Portraits: Nico and Tess have a sixth face, `tender`; everybody else looks `happy` instead.

## The couple

`assets/sprites/chars/pair_nico_tess.png/.json`, made by `gen_chars2.py --pair nico,tess`, and `pair_nico_tess_fair` (Tess in the band jacket). The anchor is the ground point midway between them. `spots` in the JSON says where the two are in the picture.

| name | pictures | apart | |
|-|-|-|-|
| `dance` | 8 | 16.4 u | a slow dance, 8 steps at 5 fps |
| `hug` | 5 | 22.8 u | 1.25 s to come together, then holds and breathes |
| `squeeze` | 5 | 22.8 u | only `pair_eli_mara`: a hug that takes his breath away |
| `kiss` | 6 | 19.2 u | 1.6 s to lean in, then holds |
| `forehead` | 3 | 17.6 u | foreheads together |
| `shoulder` | 4 | 13.6 u | on a bench with its seat at 11 u, both look the same way, her head on his shoulder; he sits ahead of her |
| `bow` | 4, once | 20.8 u | only `pair_nico_tess`: hand in hand, both look right and bow |
| `dance_twirl` | 8 | 18.6 u | he lifts his hand, she turns under it once: 0.8 s, ends in the hold and goes on as `dance` by itself |
| `dance_dip` | 6 | 16.4 u | she leans back over his arm, both laughing: 1.3 s, up again and on as `dance` by itself |

`pair_nico_georgina`: Nico and Georgina in her gray coat, arm in arm: `stand` 2, `walk` 8 (stride 21 u, both look right). A new row for a couple that exists: `--pair nico,tess --redraw bow` puts it below the old pictures, which stay the same to the bit.

## In a scene

    room.set_cutscene(true)
    await room.walk_to(room.player, Vector2(300, 268))     # whoever is told to walk gets up and lets go first
    room.act("tess", "sit", -1)                            # pose; look: 1, -1, "nico" (towards him), "-nico" (her back to him)
    room.act("tess", "")                                   # back to herself
    room.pair_start("nico", "tess", "dance")               # in place of the two, half-way between them (or at a Vector2)
    room.pair_start("nico", "tess", "kiss")                # the same couple goes on to something else
    room.couple.position += Vector2(1, 0)                  # the two go along, and so does the camera
    room.pair_end()                                        # they step apart to the distance they had before (at most 40 u from the middle)
    await room.pair_meet("nico", "tess", "hug")            # walk up to each other first, however far apart they are
    await room.walk_together("nico", "tess", Vector2(480, 290))   # hand in hand, until the middle between them is there
    room.set_cutscene(false)                               # ends every pose and the couple, also after a skip

Begin a couple from 22 u apart (14 on a bench): the last bit is a quick step.

`walk_together` does the whole hand-in-hand walk: whoever is ahead leads, the hands stay together to the unit, and there they stand hand in hand until the next pose. Call it without `await` and they talk on the way (for a gesture they stop, then walk on). They do not walk round things, so choose a free way. `walk_to` with a `stroll` pose walks at exactly the speed it is given (40 to 50); every other walk brakes a little, the player more than the others.

What begins while the player has control (no cutscene) stays until `room.act_end()`. A conversation in between may change it with its notes; when it is over, everybody is back in the pose they were in, and a dancing couple dances on. Nico can walk about, punch and be hit in such a pose (his blows are seen, then the pose returns), so end it when a fight begins. While he is half of a couple he has no control over himself: a dance that is played reads the keys itself.

A weapon Nico is holding is out of sight in every pose that needs the hands, and back when the pose ends.

Somebody who always sits or leans gets it from the room: `"pose": "sit"` in the `npcs` row of `encounters.json` or in the options of `spawn_npc`.

In `dialogue.json` a line can carry the acting, next to `hold` and `until`:

    ["tess", "happy", "Ha... Nico, that's terrible.", {"act": {"tess": "laugh"}}]
    ["nico", "tender", "Can I kiss you?", {"act": {"nico": ["stand", "tess"]}}]
    ["narrator", "neutral", "...", {"act": {"nico+tess": "kiss"}}]          "" lets them go; ["shoulder", 356] puts the middle at x 356

`wave`, `laugh`, `shy`, `look_up`, `point_up`, `cheer` and `offer` end with their line (repeat them to hold them longer); every other pose stays until the next one. Nobody has a seated laugh or a seated kiss: let them get up first.

To look at it: `tools/shots.sh` steps `npc:tess:330:290`, `act:tess:sit:-1`, `pair:nico:tess:dance[:x:y]`, `pair`, `together:nico:tess:<x>:<y>`, `line:<n>`, `line:end`.
