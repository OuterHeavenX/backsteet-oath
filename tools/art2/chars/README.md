# People: quiet scenes

How a sheet is built: the docstrings of `gen_chars2.py`, `poses.py`, `rig.py` and `pair.py`. This page is for whoever writes a scene. 1 unit (u) = 2 texels; a person is 48 u tall. The *anchor* is `actor.position`, the ground point; *in front* is the side they face.

## Poses

| name | who | pictures | what for | hands, seat, distance |
|-|-|-|-|-|
| `stand` | everybody | 6 | at ease; what people do in a conversation anyway | hands hang |
| `sit` | all seven | 5 | bench, stool, stoop, lawn chair | seat 11 u above the anchor; hips 3.6 behind it, feet 3 to 8 in front |
| `sit_talk` | all seven | 4 | comes by itself when somebody in `sit` has a line | as `sit` |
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
| `hammer` | the six | 4 | nails something above the head; the mallet is in the picture | mallet head lands 11 in front, 52 up; feet stay |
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

The ball: `idle` (hangs), `fall`, `slam` (strikes the boards, contact 1), `stuck`, `stuck_hit`, `hurt`, `lift`, `sweep` (flies towards its front), `broken`; the names every fighter needs point to these. The anchor is on the floor, its lowest point 2 below it; 40 across, shackle at 43; the chain is not in the picture (crane_rig.gd draws it).

All seven: Nico, Tess, Mara, Eli, Dot, Kiki, Benny. A name somebody has no drawing for falls back to `stand`, `talk` or `walk`. Tess in the band jacket is `tess_fair`: every pose of hers, no headphones. Portraits: Nico and Tess have a sixth face, `tender`; everybody else looks `happy` instead.

## The couple

`assets/sprites/chars/pair_nico_tess.png/.json`, made by `gen_chars2.py --pair nico,tess`, and `pair_nico_tess_fair` (Tess in the band jacket). The anchor is the ground point midway between them. `spots` in the JSON says where the two are in the picture.

| name | pictures | apart | |
|-|-|-|-|
| `dance` | 8 | 16.4 u | a slow dance, 8 steps at 5 fps |
| `hug` | 5 | 22.8 u | 1.25 s to come together, then holds and breathes |
| `kiss` | 6 | 19.2 u | 1.6 s to lean in, then holds |
| `forehead` | 3 | 17.6 u | foreheads together |
| `shoulder` | 4 | 13.6 u | on a bench with its seat at 11 u, both look the same way, her head on his shoulder; he sits ahead of her |
| `dance_twirl` | 8 | 18.6 u | he lifts his hand, she turns under it once: 0.8 s, ends in the hold and goes on as `dance` by itself |
| `dance_dip` | 6 | 16.4 u | she leans back over his arm, both laughing: 1.3 s, up again and on as `dance` by itself |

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
