"""The words of Act IV, third file: evening 3, the night and the ending (docs/ACT_FOUR.md, sections 5.2, 6.3, 7 to 11).

Format: README.md in this folder. Four tables more than the README names, because this evening needs them:
- TOASTS[id] = text      small text at the edge of the screen, nothing stops
- LOCKS['room what']     what a shut exit says
- HUD[id] = text         counters and title cards ({n} is the only thing the game fills in)
- CARDS = [[condition, text, picture hint, picture], ..]   the ending cards in order; the first row of a pair that holds is shown
Speaker 'tess' is Tess in denim, 'tess_fair' in the rose satin jacket (from a4_arch to a4_gondola), 'tess_radio' her voice
from a loudspeaker. 'narrator' in CAPTIONS is the song: a lead instrument plays the voice, the words are only shown.
The boxes show plain text only: a stressed word is in CAPITALS, as in the shipped lines, and Georgina stresses nothing
before the eighth lamp.
Where a direction does not name camera, light or music, the room's own go on.
"""
from collections import OrderedDict as OD

LINES, BUBBLES, CAPTIONS, CHAT, LOOKS, SCENES = OD(), OD(), OD(), OD(), OD(), OD()
TOASTS, LOCKS, HUD = OD(), OD(), OD()
CARDS, NOTES = [], []

N, T, F, R, D, G, B = 'nico', 'tess', 'tess_fair', 'tess_radio', 'dot', 'georgina', 'birdie'

HUD['a4_fair'] = "TONIGHT"
HUD['a4_hired'] = "HIRED {n}/4"
HUD['a4_lights'] = "LIGHTS {n}/3"
HUD['a4_strikes'] = "STRIKES {n}"        # n is "3/10", in Relaxed "3/7"
HUD['a4_ducks'] = "DUCKS {n}/5"
HUD['a4_sunrise'] = "FOUR IN THE MORNING"
HUD['a4_first'] = "THE FIRST"

# ==================================================================== 1. the hiring fight (bw_steps, wave st1, stage a4_fair)
BUBBLES['a4_otto_start'] = [
    ['strike_man', "Nothing personal, pal. It's hourly."],
    ['otto', "Kid! Mind their hands. I'm hiring."],
]
BUBBLES['a4_otto_1'] = [
    ['strike_man', "Eleven bucks an hour, man. I got two girls and a truck payment."],
    ['otto', "Twelve. Same work. Backwards."],
]
BUBBLES['a4_otto_2'] = [['strike_man', "Twelve?"], ['otto', "Twelve."]]
BUBBLES['a4_otto_3'] = [['strike_man', "Twelve?"], ['otto', "Twelve."]]
BUBBLES['a4_otto_4'] = [['strike_man', "Twelve?"], ['otto', "Twelve."]]
LINES['a4_otto'] = [
    ['otto', 'neutral', "Good crew. They know where every bolt is. An hour ago they were taking them out."],
    [N, 'happy', "And they changed sides for one more dollar."],
    ['otto', 'happy', "I'd have paid thirteen."],
]
SCENES['a4_otto'] = [
    ('do', "Starts by itself with wave st1: Nico comes from Kettle Street and passes x 1180 walking west. Dusk, everything shut, "
           "surf, no music until the first blow, then the fight track. Card TONIGHT (HUD a4_fair) the first time he stands here in "
           "stage a4_fair. Four Strike Crew men wait under the arch with crowbars and a rope round one of its feet: brawlers (1020, 270) "
           "and (950, 310), the heavy (905, 285), the flanker (1060, 246). The wave has its own shout, \"Strike Crew! It all comes down "
           "tonight!\" Exits lock with \"Otto is talking to them.\" Nico keeps full control until all four are down."),
    ('bubbles', 'a4_otto_start'),
    ('do', "On the second bubble Otto walks out of the arch from behind, (970, 219) to (975, 232), clipboard under his arm, and stays "
           "there facing the fight. Nobody can hit him. HUD HIRED 0/4."),
    ('do', "Every man who goes down lies for 60 ticks, then gets up as a neighbour (NPC on the same sheet, no crowbar) and turns to "
           "Otto. Their two bubbles play, 1.6 s each, HUD counts up, a soft clack of the clipboard; then he takes a ladder that leans "
           "on the inside of the arch and climbs up under the letters. First man:"),
    ('bubbles', 'a4_otto_1'),
    ('do', "Second, third and fourth man, one after the other. Otto looks up for the second. For the third and fourth he does not: he "
           "only writes. If two get up at once, the second waits his turn; it is a queue, politely."),
    ('bubbles', 'a4_otto_2'),
    ('bubbles', 'a4_otto_3'),
    ('bubbles', 'a4_otto_4'),
    ('set', 'a4_crew_done'),
    ('do', "Control goes for the three boxes only. Region `bunting` appears: ladders and new flags on the arch, the four men hammering "
           "on them. Nico walks to (1010, 262) and faces west; Otto at (975, 238) faces east. Camera on x 990."),
    ('say', 'a4_otto'),
    ('do', "The stamp card comes up for 3 s, OPEN turns red, thump. Autosave. Exits open, control back. From now on Otto stands on the "
           "Midway at (1700, 238)."),
]

# ==================================================================== 2. the lights (bw_midway, stage a4_fair)
BUBBLES['a4_lights_start'] = [
    [N, "You look-"],
    [T, "Lights first. Compliments later."],
]
BUBBLES['a4_brk1'] = [['strand_barker', "Ladies and gentlemen: the DODGEMS! They hum!"]]
BUBBLES['a4_brk2'] = [['strand_tumbler', "The ducks! The ducks are GOING!"]]
BUBBLES['a4_brk3'] = [['strand_ed', "...Pretty."]]
BUBBLES['a4_switch_1'] = [['desk', "Lights out, sir. It has been past closing since '79."]]
BUBBLES['a4_switch_2'] = [['desk', "Allow me, sir. You've left something on."]]
BUBBLES['a4_switch_3'] = [['desk', "They'll only want dusting, sir."]]
BUBBLES['a4_off_1'] = [[T, "Who put my dodgems to bed?"]]
BUBBLES['a4_off_2'] = [[T, "Who put my ducks to bed?"]]
BUBBLES['a4_off_3'] = [[T, "Who put the taffy to bed?"]]
BUBBLES['a4_tess_throws'] = [[T, "I've got it."]]
BUBBLES['a4_tess_holds'] = [[T, "I've got this one. You've got him."]]
TOASTS['a4_breaker'] = "The breaker is glowing. ACTION, or just hit it."
TOASTS['harold_fight'] = "Harold never tells fortunes in the middle of a fight."
LOCKS['bw_midway a4_lights'] = "Get the lights on!"
SCENES['a4_lights'] = [
    ('do', "Event at x 1840, walking west from the gate. Dusk, sheets on everything except the stretch x 0-480, which has been lit since "
           "Birdie. Tess in denim, sleeves up, at (1760, 240) with a string of dead bulbs round her neck; she looks up at the dodgem roof, "
           "not at him. She is a fighting ally from here on. Both exits lock. Nobody loses control at any point of this scene."),
    ('bubbles', 'a4_lights_start'),
    ('do', "HUD LIGHTS 0/3 and the toast a4_breaker. The breaker at x 1560 glows and hums. ACTION or any blow throws it; after 10 s Tess "
           "walks over and does it, with the bubble a4_tess_throws. Sound `breaker`, a thump you can feel, the stretch x 1440-1920 comes on "
           "bulb by bulb in half a second, the sheet slides off the dodgems."),
    ('set', 'a4_brk1'),
    ('bubbles', 'a4_brk1'),
    ('do', "Wave l1 (Front Desk) walks in from the west. One doorman does not look at anybody: he goes straight to the breaker, bubble "
           "a4_switch_1, and lifts a gloved finger to it (120 undisturbed ticks). One hit and he fights. If he manages it the stretch goes "
           "dark, the flag is cleared, the breaker glows again and Tess calls a4_off_1. As soon as he is stopped the next breaker glows."),
    ('do', "The same at x 1080 with wave l2: Tess's bubble a4_tess_throws only the first time she has to help; a4_switch_2; a4_off_2."),
    ('set', 'a4_brk2'),
    ('bubbles', 'a4_brk2'),
    ('do', "The same at x 650 with wave l3: a4_switch_3, a4_off_3. 60 s after the third first came on Tess puts her back against the "
           "box, bat across her knees, and nobody gets past her any more: bubble a4_tess_holds."),
    ('set', 'a4_brk3'),
    ('bubbles', 'a4_brk3'),
    ('set', 'a4_lights_done'),
    ('do', "Runs when three are lit and the men are down. HUD off. Mood `open` fades in over 3 s: the dusk sinks into night, the last "
           "sheets go up like sails and are gone, the stalls are stocked, twenty walkers come in from the gate. At the same time the wheel "
           "in the distance lights up from the hub outwards and begins to turn. Music `fair` starts on that turn. Everybody on the Midway "
           "stops and looks up for 2 s, the men from the Front Desk too, on their way out. Exits open, autosave, then at once a4_antenna."),
]
LINES['a4_antenna'] = [
    [N, 'surprised', "That's ninety feet."],
    [T, 'happy', "That's why it's called an antenna. On the floor it's a stick."],
    [T, 'neutral', "From the roof I reach the bottom of the hill. From up there I get uptown. And everybody with a boat."],
    [T, 'neutral', "They can lose a file. They can't lose a broadcast."],
    [T, 'neutral', "Half the windows on Duke's list are empty now. So I've filled them. Otto ran one lead from the street to the pier. "
                   "Just in case."],
    [N, 'neutral', "In case of what?"],
    [T, 'happy', "Ten o'clock. Under the arch. I'll be the one who's early."],
]
TOASTS['a4_bus_date'] = "The driver looks at Tess, looks at you, and shuts the door. Not tonight."
TOASTS['a4_date_first'] = "Ten o'clock, under the arch. That's one whole fair from here."
SCENES['a4_antenna'] = [
    ('set', 'stage a4_date'),
    ('do', "Follows the lights without a cut; after a reload it starts at once. Short scene, control goes. Nico is brought to (700, 285), "
           "Tess to (660, 280) by the service pole. She has a ten-foot antenna rod on her shoulder and turns round with it; he ducks without "
           "looking, as if he had done it all his life. She points up (pose point_up) at the top of the wheel, he looks up (look_up). "
           "Camera on x 680, zoom 1.0, wheel in the picture."),
    ('say', 'a4_antenna'),
    ('do', "The stamp card for 3 s: LIT turns red, thump. Tess walks off west with the rod, x 660 to 60; at the high striker Little Ed "
           "ducks as well. Nico looks after her, then down at his jacket, and brushes at it once. It does not help. Control back, "
           "autosave, toast a4_date_first."),
]

# ==================================================================== 3. ten o'clock: the call, the stalls, the arch (stage a4_date)
CAPTIONS['a4_rook_call'] = [
    [R, "Good evening, Bellwether. Tonight you're listening to a tape. I've got somewhere to be.", 3.6],
    [R, "One caller before the music. Go ahead, you're on.", 2.6],
    ['rook', "I'd like to dedicate one.", 2.2],
    [R, "Name?", 1.2],
    ['rook', "No.", 1.4],
    [R, "...They only give you one phone call in there.", 2.8],
    ['rook', "Yes.", 1.6],
    [R, "Then who's it for?", 1.8],
    ['rook', "It's for the kid in the corner. Chin down.", 2.8],
    ['rook', "...Hands up.", 2.4],
    [R, "And?", 1.4],
    ['rook', "He knows the rest.", 2.8],
]
BUBBLES['a4_alone_pepper'] = [['pepper', "Fresh taffy! Fresh... oh. Not without her."]]
BUBBLES['a4_alone_juggler'] = [['strand_juggler', "Win a duck! Win a... no. Not without her."]]
BUBBLES['a4_alone_tumbler'] = [['strand_tumbler', "Four poses, one dime! One pose, one... Not without her."]]
BUBBLES['a4_alone_otto'] = [['otto', "Not without her."]]
SCENES['a4_rook_call'] = [
    ('do', "Starts with Nico's first step in stage a4_date, wherever he is on the Midway, and once only. He never loses control. The words "
           "come out of the loudspeakers on the lamp posts, a little hollow, over `fair` turned down to a third. It is a tape: if he leaves "
           "for the Steps the captions simply go on there. If he is standing still on \"...Hands up.\" he lifts his head (look_up). After "
           "the last line the music comes back up."),
    ('captions', 'a4_rook_call'),
]
SCENES['a4_alone'] = [
    ('do', "Stage a4_date, before a4_arch_done: Nico walks the whole fair from x 700 to the gate alone, 25 s. When he comes within 90 u, "
           "each keeper starts his cry, sees that there is one of him, and answers. One bubble each, once: Pepper leaning out of the taffy "
           "window x 815, Cousin Oops at the ducks x 1200, Cousin Flip at the photo booth x 1430, and last Otto at the dodgems x 1700, who "
           "has not sold a ticket in his life and only points at the gate with his clipboard. ACTION on any stall gives the same three "
           "words (LOOKS)."),
    ('bubbles', 'a4_alone_pepper'),
    ('bubbles', 'a4_alone_juggler'),
    ('bubbles', 'a4_alone_tumbler'),
    ('bubbles', 'a4_alone_otto'),
]
LINES['a4_arch'] = [
    [N, 'surprised', "You're early."],
    [F, 'happy', "Forty minutes."],
    [N, 'surprised', "You're wearing it."],
    [F, 'neutral', "It's Mom's. It still smells like the pier. Yours smells like a bus."],
    [N, 'neutral', "This IS the clean one."],
    [F, 'tender', "The law says 'patrons'. Plural. You're one, I'm one. Legally, that's a date."],
    [N, 'happy', "That's the most legal I've ever been."],
]
SCENES['a4_arch'] = [
    ('do', "bw_steps, mood `open`: night, five hundred bulbs behind the gate, the arch lit. Event at x 900, Nico coming east out of the "
           "gate. `fair` from far away, surf close by. Tess in the rose satin jacket stands at (960, 238) with her back to him, looking up "
           "Kettle Street, the way he always comes. She has not heard him. Control goes; Nico stops at (905, 262) and for 1.5 s just stands."),
    ('set', 'a4_arch_done'),
    ('do', "He speaks to her back. On her first line she turns round slowly, not surprised. Camera on x 935, zoom 1.2. On \"You're wearing "
           "it.\" she turns the collar up with one finger (pose shy). On \"the clean one\" he looks down at himself."),
    ('say', 'a4_arch'),
    ('do', "The stamp card for 3 s: PATRONS turns red, thump. All four are red now and stay a second longer than usual. She goes ahead "
           "of him through the gate, the first three steps backwards, so as not to miss his face. Autosave, control back. From "
           "here on she is beside him (companion, does not fight, waits at doors)."),
]
LOCKS['bw_steps a4_date'] = "Kettle Street can wait for one waltz."

# ==================================================================== 4. the walk through the fair (bubbles, she walks beside him)
BUBBLES['a4_fair_gate'] = [[F, "Stay close. If I lose you I'm not putting out an announcement."]]
BUBBLES['a4_fair_dodgems'] = [
    [F, "You drive like you deliver."],
    [N, "On time?"],
    [F, "Into things."],
]
BUBBLES['a4_fair_ducks'] = [
    [F, "Nine years in the dark and they still come round again."],
    [N, "Stubborn."],
    [F, "I like them."],
]
BUBBLES['a4_fair_harold'] = [
    [F, "Don't ask Harold about us."],
    [N, "What did he say?"],
    [F, "He said ASK AGAIN."],
]
BUBBLES['a4_fair_taffy'] = [
    [N, "We owe her for eleven rides."],
    [F, "Twelve, after tonight."],
]
BUBBLES['a4_fair_waffles'] = [
    [F, "You're carrying it like a parcel."],
    [N, "It is a parcel."],
    [F, "It's a WALRUS."],
]
SCENES['a4_fair_walk'] = [
    ('do', "bw_midway, stage a4_date from a4_arch_done, music `fair`. Tess walks beside him (tess_fair, companion), at a fight's length "
           "away from nobody: there are no fights tonight. Six exchanges, each once, each when both are within 60 u of the spot and no "
           "stall is being played; 1.6 s for a short bubble, 2.6 s for a long one. Nico keeps full control and nothing waits for them; "
           "if he walks on, they talk while walking."),
    ('do', "x 1820, just inside the gate. She has him by the sleeve for two steps."),
    ('bubbles', 'a4_fair_gate'),
    ('do', "x 1660, dodgems. A car rattles past behind the rail and hits another one on \"Into things.\""),
    ('bubbles', 'a4_fair_dodgems'),
    ('do', "x 1235, the duck gallery. Skipped if he starts the ducks first; then it comes when they walk on."),
    ('bubbles', 'a4_fair_ducks'),
    ('do', "x 930, Harold. His glass eye follows them; it is painted so that it always does."),
    ('bubbles', 'a4_fair_harold'),
    ('do', "x 760, the taffy window. Pepper holds up a slate with eleven strokes on it, and the chalk."),
    ('bubbles', 'a4_fair_taffy'),
    ('do', "x 95, the waffle stand, only with a4_bottles_done: Nico has the plush walrus under his arm (hold_prize)."),
    ('bubbles', 'a4_fair_waffles'),
]

# ==================================================================== 5. the photo booth (x 1390)
LINES['a4_booth_ask'] = [[F, 'happy', "Four poses, one dime. I've got the dime. You've got the face."]]
BUBBLES['a4_booth_in'] = [
    [F, "Move over."],
    [N, "There is no over."],
]
BUBBLES['a4_booth_mid'] = [[F, "That's my foot."]]
LINES['a4_booth_look'] = [
    [F, 'happy', "You're not looking at the camera in this one."],
    [N, 'neutral', "It said four poses."],
    [F, 'neutral', "That's not a pose."],
    [F, 'happy', "Here. You keep it. Don't deliver it to anybody."],
]
LINES['a4_booth_posed'] = [
    [F, 'happy', "You're not looking at the camera in this one."],
    [N, 'neutral', "I was busy."],
    [F, 'happy', "There's no ROOM in there to be busy."],
    [F, 'happy', "Here. You keep it. Don't deliver it to anybody."],
]
TOASTS['a4_booth_keys'] = "PUNCH, KICK or JUMP for a pose. Or don't."
TOASTS['a4_booth_got'] = "Photo Strip. A keepsake."
TOASTS['a4_next_bottles'] = "Milk Bottle Alley is at the west end. She's already swinging something."
SCENES['a4_booth'] = [
    ('do', "Event at x 1390, or ACTION on the booth. She takes his sleeve and pulls; he takes one step he did not plan. Cousin Flip at "
           "(1430, 238) holds the curtain open and looks discreetly at the sky, upside down."),
    ('ask', 'a4_booth_ask', ["Get in.", "In a minute."]),
    ('do', "\"In a minute.\" lets him go; the booth asks again when he comes back or after 15 s beside it. The stall helper ends it if he "
           "walks 200 u away. After \"Get in.\":"),
    ('set', 'a4_booth_done'),
    ('set', 'item photo_strip'),
    ('do', "Both vanish behind the curtain; it bulges once on each side. Below the hem: his shoes and hers, toes against toes, then side "
           "by side. The camera closes in on the booth, zoom 1.3. Toast a4_booth_keys. Live, not a cutscene: PUNCH, KICK and JUMP are read, "
           "nothing else."),
    ('bubbles', 'a4_booth_in'),
    ('do', "Four white flashes under the curtain, 90 ticks apart, a click and a whirr each. Each prints what Nico is doing at that tick: "
           "PUNCH a flex, KICK a boot, JUMP only his shoes, nothing: he is looking at her, and she at the lens. Between the second and the "
           "third flash one shoe steps on another:"),
    ('bubbles', 'a4_booth_mid'),
    ('do', "Silence for 40 ticks after the last flash; the shoes do not come out at once. Then the curtain. The strip drops into the slot "
           "and is shown large for 3 s, four pictures one below the other. Tess holds it, Nico looks over her shoulder. If at least one "
           "picture shows him looking at her: a4_booth_look, and she has her thumb beside that one. If all four are poses: a4_booth_posed. "
           "Skipped: all four look at her."),
    ('say', 'a4_booth_look'),
    ('do', "He puts the strip inside his jacket, not in the bag. Toasts a4_booth_got, then a4_next_bottles. Autosave."),
]

# ==================================================================== 6. Three Strikes (Milk Bottle Alley, x 480)
LINES['a4_strikes_ask'] = [
    ['strand_barker', 'happy', "Ladies and gentlemen! Strikes win prizes! The plates are my aunt's, so throw like you mean it!"],
]
BUBBLES['a4_strikes_ready'] = [[F, "Only counts if it comes through me. Watch the bat, not the jacket."]]
# a ball that passes her: one of these, in any order, never the same twice running
BUBBLES['a4_strikes_miss'] = [
    [F, "That one was yours."],
    [F, "I was over HERE."],
    [F, "Wrong address."],
    [F, "I'm the one with the bat."],
    [F, "You nearly hit Ed. Ed cries."],
    [F, "Two years on a bike and no aim at all."],
    [F, "That plate had it coming. Still no."],
    [F, "Were you waving at somebody?"],
]
# a ball that goes through her: every second or third strike, never all of them
BUBBLES['a4_strikes_hit'] = [
    [F, "THERE."],
    [F, "Delivered."],
    [F, "Again. Same place. Oh, no, I've moved."],
    [F, "Three plates. That's a family of plates."],
    [F, "Don't look so surprised."],
    [F, "Mom would have whistled."],
]
BUBBLES['a4_strikes_time'] = [['strand_barker', "Ten seconds! Hold on to your aunts!"]]
BUBBLES['a4_strikes_win'] = [['strand_barker', "The SIREN! Somebody hide the good plates!"]]
BUBBLES['a4_strikes_lose'] = [
    [F, "We scared them, at least."],
    ['strand_barker', "House rule: scared counts!"],
]
LINES['a4_strikes_skip'] = [
    [N, 'surprised', "Where did you learn that?"],
    [F, 'happy', "Shortstop. Three years."],
]
LINES['a4_strikes_prize'] = [
    [N, 'neutral', "That's a seal."],
    ['strand_barker', 'neutral', "It's a walrus. Tusks are extra."],
    [F, 'happy', "I won him. You carry him."],
]
TOASTS['a4_strikes_keys'] = "PUNCH throws. Up and down pick the lane. Wait until she's set."
TOASTS['a4_next_dance'] = "Somebody is tuning the organ in the carousel hall."
SCENES['a4_strikes'] = [
    ('do', "Event at x 480 with a4_booth_done, or ACTION at the counter. Cousin Gabby at (470, 238) with a paper megaphone, plush walruses "
           "over his head, none with tusks. Tess has already taken a bat from the hook and is looking along it."),
    ('ask', 'a4_strikes_ask', ["Step right up.", "You throw, I'll watch."]),
    ('set', 'a4_bottles_done'),
    ('set', 'item walrus_plush'),
    ('do', "First option. Nico is set at (400, 285) facing west, Tess at (330, 285) with the bat, three racks of eight plates at x 215 in "
           "the lanes y 250, 285 and 320. Toast a4_strikes_keys. HUD STRIKES 0/10 and a clock, 35 s (Relaxed 45, and seven strikes are "
           "enough). A baseball is always in his hand, a new one 21 ticks after a throw. PUNCH throws along his lane, up and down move him "
           "one lane. Live the whole time; no menu locks."),
    ('bubbles', 'a4_strikes_ready'),
    ('do', "Every 130 ticks (Relaxed 180) she steps to another lane, 16 stops in all, and taps her bat twice on the boards when she is "
           "set. A ball through her: crack of the bat, three plates go, HUD counts, now and then a bubble from a4_strikes_hit. A ball past "
           "her: one plate, one bubble from a4_strikes_miss, 1.4 s. Never two bubbles at once. Empty racks clap up again after 90 ticks. "
           "Ten seconds before the end:"),
    ('bubbles', 'a4_strikes_time'),
    ('do', "Ten strikes: siren, a rain of paper stars, $10, bubble a4_strikes_win. Fewer when the clock ends: one last plate falls by "
           "itself, a small crash, and she says a4_strikes_lose. Either way the prize."),
    ('do', "Second option, also used for skipping: Nico stands at (440, 262), hands in his pockets. Tess throws up four balls and hits "
           "four, 6 s, all three racks are empty and the last ball rings the siren. Then the two boxes a4_strikes_skip, and the prize."),
    ('do', "The prize, control goes for three boxes, camera centre x 425, zoom 1.15. Gabby takes the smallest walrus from the "
           "hook with both hands. Tess puts it in "
           "Nico's arms (pose hold_prize) and pats its head, then, after a moment, his."),
    ('say', 'a4_strikes_prize'),
    ('do', "Autosave, control back, toast a4_next_dance. He carries the walrus until the end of the evening."),
]

# ==================================================================== 7. free all night: the high striker and the ducks
BUBBLES['a4_striker_low'] = [['strand_ed', "WET SOCK."]]
BUBBLES['a4_striker_mid'] = [['strand_ed', "PIANO TEACHER."]]
BUBBLES['a4_striker_high'] = [['strand_ed', "STEVEDORE. Nearly."]]
BUBBLES['a4_striker_bell'] = [['strand_ed', "BELL! He did the BELL!"]]
BUBBLES['a4_striker_bell_tess'] = [[F, "Don't look at me like that. ...All right. That was good."]]
BUBBLES['a4_striker_birdie'] = [[B, "It's the lever. It's always been the lever."]]
TOASTS['a4_striker_keys'] = "Stand on the pad and hit it while the light is at the top."
TOASTS['a4_striker_won'] = "$30. The board now says NICO."
SCENES['a4_striker'] = [
    ('do', "ACTION at the pad x 560, open from a4_lights_done on. Little Ed at (610, 238) hands him the mallet with two fingers. Toast "
           "a4_striker_keys. A light runs up and down the tower, 60 ticks each way. Any blow while he stands on the pad counts: light in "
           "the lowest third a4_striker_low, middle a4_striker_mid, just under the top quarter a4_striker_high."),
    ('do', "In the top quarter (bigger for a finisher or a heavy manual move): the bell, a4_striker_bell, the first time $30, NICO on the "
           "board and the toast a4_striker_won. With Tess beside him a4_striker_bell_tess, 1 s later."),
    ('set', 'a4_striker_won'),
    ('do', "Three misses in a row: Birdie comes past, looks at the tower, looks at him, and taps the lever with one finger. Bell."),
    ('bubbles', 'a4_striker_birdie'),
]
LINES['a4_ducks_ask'] = [['strand_juggler', 'happy', "Five balls! A dollar a duck! I dropped the sixth one somewhere!"]]
BUBBLES['a4_ducks_hit'] = [
    ['strand_juggler', "Duck!"],
    ['strand_juggler', "Another duck!"],
    [F, "Sorry, duck."],
]
BUBBLES['a4_ducks_miss'] = [
    ['strand_juggler', "That was the wall, sir. We like the wall."],
    [F, "It's looking at you."],
    [F, "They've had a hard decade."],
]
BUBBLES['a4_ducks_end'] = [['strand_juggler', "They'll be round again! They always are!"]]
SCENES['a4_ducks'] = [
    ('do', "ACTION at the duck gallery x 1235, open from a4_lights_done on. Cousin Oops at (1200, 238)."),
    ('ask', 'a4_ducks_ask', ["Five balls.", "Leave them be."]),
    ('do', "Five throws with the code of the bottle stall, HUD DUCKS 0/5, one lane, tin ducks running left to right at y 160-172. $1 a "
           "duck. A bubble for every second throw, Tess's only if she is there. Afterwards the ducks he hit stand up again by themselves."),
    ('bubbles', 'a4_ducks_end'),
]

# ==================================================================== 8. the dance (bw_carousel, 11.55)
CAPTIONS['a4_song'] = [
    ['narrator', "Walk me west, where the street runs out,", 10.0],
    ['narrator', "Where the lamps lean down to the sea.", 10.0],
    ['narrator', "If you're early, don't hang about.", 10.0],
    ['narrator', "If you're late, walk west to me.", 10.0],
]
CAPTIONS['a4_song_heard'] = [                 # the dance: as he hears it. He finds out about the missing word in the last line
    ['narrator', "Walk me ...., where the street runs out,", 10.0],
    ['narrator', "Where the lamps lean down to the sea.", 10.0],
    ['narrator', "If you're early, don't hang about.", 10.0],
    ['narrator', "If you're late, walk west to me.", 10.0],
]
CAPTIONS['a4_song_short'] = [
    ['narrator', "If you're early, don't hang about.", 7.0],
    ['narrator', "If you're late, walk west to me.", 8.0],
]
LINES['a4_dance_ask'] = [[F, 'neutral', "Five to twelve. The board outside says last waltz."]]
BUBBLES['a4_dance_dont'] = [[F, "I know. I've SEEN you. Come here."]]
BUBBLES['a4_dance_fetch'] = [[F, "I'll lead."]]
BUBBLES['a4_dance_feet'] = [
    [N, "Where do my feet go?"],
    [F, "Not there."],
]
BUBBLES['a4_dance_terrible'] = [
    [F, "You're terrible at this."],
    [N, "I know."],
    [F, "Don't stop."],
]
BUBBLES['a4_dance_dip'] = [[F, "Was that on PURPOSE?"]]
BUBBLES['a4_dance_twirl'] = [[F, "Again."]]
BUBBLES['a4_dance_west'] = [[N, "...West. It's WEST. I thought there was a guy."]]
BUBBLES['a4_dance_guy'] = [
    [F, "...Wes."],
    [F, "Nine years. You were jealous of a DIRECTION."],
]
SCENES['a4_dance'] = [
    ('do', "Event at x 640 with a4_bottles_done, coming in from the Midway. Mood `ride`, but the ride stands still and only every fourth "
           "row of bulbs is on; the panes are black, with the sea behind them. Birdie at the organ (880, 236), sleeves rolled up, oil can, "
           "one hand on the rusty lid. A dozen people along the glass, y 222, who make room. `fair` runs down like a clock and stops. "
           "Nico looks for somewhere to put the walrus and sets it on the ticket box x 760, facing the floor."),
    ('ask', 'a4_dance_ask', ["May I?", "I don't dance."]),
    ('do', "\"May I?\": she does not answer; she walks out to (560, 285), turns round and holds out her hand (pose offer). \"I don't "
           "dance.\": bubble a4_dance_dont, she takes his sleeve, the light waits at his feet, and the whole thing lasts 15 s instead of 40 "
           "(captions a4_song_short; of the bubbles only the last two sets)."),
    ('do', "Music `walk_me_west` from its first bar, played by Birdie on the organ. An ellipse of light, 96 x 36, lies on the floor at "
           "(560, 285) with Tess in it. Everything around it goes down to half. The camera goes with the light, zoom 1.15. "
           "Live, no menus: Nico walks in and she takes his hand "
           "(pair picture dance). If he has not come after 8 s, she fetches him:"),
    ('bubbles', 'a4_dance_fetch'),
    ('do', "From here the light carries them in a slow figure of eight over x 420-700, y 250-325, 26 u/s. The stick only turns and leans "
           "them. On the first beat of each bar the floor pulses: PUNCH or KICK then is a dip (dance_dip), JUMP a twirl (dance_twirl), and "
           "each one lights another row of bulbs. Nothing is counted. Pressing nothing for 40 s is also a dance. The song's words stand "
           "at the foot of the picture, one line every 10 s. In the first one the place of the word that the scratch has eaten stays "
           "empty (a4_song is the whole text, for Walter's waltz):"),
    ('captions', 'a4_song_heard'),
    ('do', "At second 4, he looks down at his shoes:"),
    ('bubbles', 'a4_dance_feet'),
    ('do', "At second 14, after \"Where the lamps lean down to the sea.\" has stood for a while. 1.2 s between the second and the third:"),
    ('bubbles', 'a4_dance_terrible'),
    ('do', "The first dip and the first twirl each bring one bubble, never while another is up. Later ones bring none."),
    ('bubbles', 'a4_dance_dip'),
    ('bubbles', 'a4_dance_twirl'),
    ('do', "From second 20 on nobody says anything. In the last line, second 33, the melody plays the one note that the scratch on their "
           "tape has always eaten. The word \"west\" in the caption is a little brighter than the rest. Nico stops dead. She walks into him. "
           "The organ goes on alone for two bars."),
    ('bubbles', 'a4_dance_west'),
    ('do', "She leans back far enough to see his face."),
    ('bubbles', 'a4_dance_guy'),
    ('do', "She laughs until she has to hold on to him, forehead on his shoulder (pose laugh, then dance held still). The last chord. All "
           "the rows of bulbs come on together, however many he lit himself. The people along the glass clap, softly, as one does after "
           "midnight."),
    ('set', 'a4_dance_done'),
    ('do', "Goes on into a4_name without a cut."),
]

# ==================================================================== 9. the name
LINES['a4_name_1'] = [
    [F, 'surprised', "It has a name."],
    [N, 'neutral', "...I went east."],
    [F, 'happy', "You went EAST. You're going to be unbearable about it."],
    [B, 'neutral', "She sang it for ten years. Then he got in an elevator and didn't get out. She told people it was a choir so nobody would ask "
                   "her to sing it."],
    [F, 'neutral', "Is he my-"],
    [B, 'neutral', "No. Your father was a drummer. He was worse."],
    [F, 'neutral', "She never told me she was good."],
]
BUBBLES['a4_name_birdie'] = [[B, "She thought you could hear it."]]
LINES['a4_name_2'] = [
    [F, 'surprised', "W. Moss. Nico. The ELEVATOR."],
    [N, 'neutral', "After sunrise."],
    [F, 'neutral', "Both of us."],
]
BUBBLES['a4_name_token'] = [[B, "Good for one ride. Eli's got the lever. Hold on to something."]]
TOASTS['a4_name_got'] = "Organ Roll. Brass Ride Token, a keepsake."
TOASTS['a4_next_wheel'] = "The wheel is through the far doors."
SCENES['a4_name'] = [
    ('set', 'item organ_roll'),
    ('set', 'item ride_token'),
    ('do', "Control goes. A crack like a pistol shot: Birdie has the lid off. She stands at the organ with half a hundredweight of iron "
           "under one arm as if it were a tray. Nico (800, 285) and Tess (830, 272) come over, a step apart again; neither quite knows "
           "what to do with the hand that was being held a moment ago. Camera x 850, zoom 1.25. She wipes the brass plate "
           "inside with her thumb, and it is shown "
           "large for 3 s, with the paper roll under it: WALK ME WEST. Below, in purple ink, a slanting hand: W. MOSS."),
    ('say', 'a4_name_1'),
    ('do', "On \"nobody would ask her to sing it\" Tess puts her palm flat on the roll. After her last line nothing for 1.5 s. Birdie looks "
           "for somewhere to put the lid, does not find it, and keeps it."),
    ('bubbles', 'a4_name_birdie'),
    ('do', "2 s. Tess bends over the roll again, to have somewhere to look. Then she straightens up very fast."),
    ('say', 'a4_name_2'),
    ('do', "Birdie takes a brass token out of her apron, lays it in Tess's hand and closes her fingers round it with two of her own. She "
           "nods at the far doors, x 60."),
    ('bubbles', 'a4_name_token'),
    ('do', "Toast a4_name_got, note a4_song, autosave, control back, toast a4_next_wheel. Nico fetches the walrus from the ticket box. "
           "Behind them the ride starts, and people climb on."),
]

# ==================================================================== 10. the wheel (bw_gondola; the only scene over ten boxes)
LINES['a4_gondola_window'] = [
    [F, 'neutral', "Which window's mine?"],
    [N, 'neutral', "The one that's on."],
    [N, 'neutral', "I used to look for it from the city."],
    [F, 'happy', "You can't see it from the city."],
    [N, 'neutral', "No. I checked."],
]
BUBBLES['a4_gondola_hand'] = [[F, "You can breathe, you know."]]
LINES['a4_gondola_delivery'] = [[N, 'neutral', "I've got one more delivery. It's two years late."]]
LINES['a4_gondola_tube'] = [[F, 'happy', "Is it a radio tube?"]]
LINES['a4_gondola_card'] = [[F, 'happy', "Is it a postcard?"]]
LINES['a4_gondola_love'] = [
    [N, 'neutral', "No."],
    [F, 'happy', "A money order?"],
    [N, 'neutral', "I love you. That's the whole package."],
]
LINES['a4_gondola_sign'] = [[F, 'surprised', "...Do I have to sign for it?"]]
LINES['a4_gondola_ask'] = [
    [N, 'neutral', "Can I kiss you?"],
    [F, 'surprised', "You're ASKING?"],
    [N, 'happy', "I'm trying it out."],
]
CAPTIONS['a4_gondola_song'] = [
    ['narrator', "If you're early, don't hang about.", 5.0],
    ['narrator', "If you're late, walk west to me.", 6.0],
]
CAPTIONS['a4_gondola_below'] = [
    ['mara', "Eli. It's stopped. With them at the TOP.", 2.6],
    ['eli', "I've never operated anything correctly in my life. You're welcome.", 4.2],
]
LINES['a4_gondola_night'] = [
    [F, 'tender', "I'm going to need a microphone for this. Give me a night."],
    [N, 'happy', "Take your time. I'm early, for once."],
]
SCENES['a4_gondola'] = [
    ('set', 'a4_date_done'),
    ('set', 'stage a4_sunrise'),
    ('do', "Shot 1, 10 s. Picture `cabin`. Both on the bench (sit): Nico (463, 246), Tess (497, 246), the walrus on her other side, by the "
           "window, all three facing the sea. The cabin sways, the city sinks 60 u: first the noise of the fair goes, then the music, thinner and thinner, then there is "
           "only wind. Below them every district they know, each the size of a hand. Nobody speaks. She puts her sleeve to the glass and "
           "rubs a hole in the mist, and looks through it. No input is read yet."),
    ('do', "Shot 2. Still climbing, slower. Neither looks at the other; both look down at Kettle Street. On \"The one that's on.\" the red "
           "lamp on Rosie's roof, the size of a pinhead, is the only red one in the picture."),
    ('say', 'a4_gondola_window'),
    ('do', "She turns her head and looks at him for the length of a breath. He goes on looking at the lamp."),
    ('do', "Shot 3. Live pose mode, one icon, a hand, over the two of them: hold GUARD for 20 ticks and he takes her hand (pair pictures hands..). Nobody "
           "says anything then; she looks at the two hands, and out of the window again, and does not let go. After 6 s without it she "
           "takes his hand herself, and says:"),
    ('bubbles', 'a4_gondola_hand'),
    ('do', "Shot 4. The top is close, the wheel slows. 2 s of wind."),
    ('say', 'a4_gondola_delivery'),
    ('if', 'tess_roof_done', [('say', 'a4_gondola_tube')], [('say', 'a4_gondola_card')]),
    ('do', "She is enjoying herself: on her second guess she laughs (pose laugh). He does not. On his last line she stops laughing; the "
           "picture does not move, nothing is played, no cut."),
    ('say', 'a4_gondola_love'),
    ('do', "3 s. The wind. The cabin creaks once. She says it very quietly:"),
    ('say', 'a4_gondola_sign'),
    ('do', "Shot 5. He turns to her on the bench, all of him, for the first time since they got in."),
    ('say', 'a4_gondola_ask'),
    ('do', "Without taking her eyes off him she gives the walrus a push, and it looks out of the window. Then she takes hold of his "
           "jacket, the clean one, with one hand. Cut before anything else happens."),
    ('set', 'a4_wide'),
    ('do', "Shot 6, 11 s. Picture `wide`: the lit wheel from the sea, centre (480, 235). One gondola at the very top with two small dark "
           "shapes in it. Music `walk_me_west` from the third line. After 3 s the two shapes are one. The bulbs run once around the rim, "
           "from the top down both sides, meet at the bottom, and the wheel stops."),
    ('captions', 'a4_gondola_song'),
    ('do', "Shot 7. Still `wide`. Very small voices from below, and a crowd that has begun to cheer without knowing why."),
    ('captions', 'a4_gondola_below'),
    ('do', "Shot 8. The scene clears a4_wide, back to `cabin`; the wheel turns again, the city comes up. Her head is on his shoulder (pair "
           "picture shoulder), her eyes are shut. The walrus has the window seat. The music is on its last notes."),
    ('say', 'a4_gondola_night'),
    ('do', "2 s. The music goes out. His eyes are shut now, too. Far out on the black water a barge switches on its lights, one after the "
           "other, like somebody going through a house. Only the walrus sees it. 3 s, then fade to black and the title card FOUR IN THE "
           "MORNING. Room bw_midway, spawn x:1240, autosave."),
]

# ==================================================================== 11. four in the morning (bw_midway)
LINES['a4_four'] = [
    [D, 'happy', "It's four in the morning and nobody's gone home, hon."],
    [T, 'neutral', "Eli says they count if they're asleep."],
    [N, 'neutral', "Do they?"],
    [T, 'happy', "They're very committed patrons."],
    [D, 'neutral', "Two hours. Then we're a street."],
]
BUBBLES['a4_horn'] = [[T, "That's not a gull."]]
SCENES['a4_four'] = [
    ('set', 'a4_four_seen'),
    ('do', "The lamps are on, the stalls are open, the music plays to itself at a quarter. Twenty patrons sleep under blankets, on the "
           "counters, in the dodgems, one on the high striker pad; Birdie at (500, 238), arms folded, asleep on her feet. Dot at (1290, "
           "238) by her urn, x 1325, coat over her apron, slippers. Nico at (1240, 285), Tess at (1262, 270) in denim again, with a paper "
           "cup in both hands. Dot gives him his (pose offer): full health. Everybody speaks softly; the boxes come in a little "
           "slower. Camera centre x 1265, "
           "zoom 1.15."),
    ('say', 'a4_four'),
    ('do', "Dot goes back to pouring. Autosave, control back, objective of a4_sunrise. Tess is at his side as an ally, bat on her shoulder. "
           "At x 420, going west, a horn, far out, very low; two or three patrons turn over in their sleep. Both stop for a second."),
    ('bubbles', 'a4_horn'),
]

# ==================================================================== 12. the crane (bw_wheel)
LINES['georgina_intro'] = [
    [G, 'neutral', "Good morning, Mr. Vale. I would stand away from the rail. It is the first thing to go."],
    [G, 'neutral', "Thirty-nine men on the payroll and not one works past midnight. My father taught me this machine when I was nine."],
    [N, 'neutral', "It's a nice machine."],
    [G, 'neutral', "It is a very nice machine."],
]
TOASTS['a4_hint_ring'] = "Keep walking. When the ring turns red, step off it."
TOASTS['a4_hint_stuck'] = "It's stuck. Hit it."
TOASTS['a4_hint_sweep'] = "JUMP, or leave the lane."
TOASTS['a4_hint_east'] = "East. Homeward."
TOASTS['a4_hint_dark'] = "Lead the ring west, away from the lamps."
TOASTS['a4_hint_cross'] = "Stand on the gold cross. When it turns red, step off."
TOASTS['a4_meatloaf'] = "Meatloaf, in foil. Still hot. From Kettle Street. (+60)"
TOASTS['a4_wrench'] = "A wrench. Scratched into the handle: BRING THIS BACK. M.Q."
# phase 1, the drop
BUBBLES['a4_crane_ring'] = [[G, "Do look down, Mr. Vale. Everybody looks up."]]
BUBBLES['a4_crane_caught'] = [[G, "It doesn't stop for people. I did mention it."]]
BUBBLES['a4_crane_first'] = [[T, "It's stuck! Hit it!"], [G, "Kindly don't lean on that."]]
BUBBLES['a4_crane_hit_1'] = [[G, "That is 1928 iron. You are hitting an heirloom."]]
BUBBLES['a4_crane_hit_2'] = [[G, "My father would have liked you. He was no judge of people."]]
BUBBLES['a4_crane_half'] = [[G, "Very well. The long way round."]]
# phase 2, the sweep
BUBBLES['a4_tuck_line'] = [['tuck', "Good morning, sir. A straight line, gentlemen. Straighter."]]
BUBBLES['a4_tuck_swept'] = [['tuck', "Perhaps not quite so straight."]]
BUBBLES['a4_tuck_bell'] = [['tuck', "...You rang, sir?"]]
BUBBLES['a4_crane_jump'] = [[G, "You jump like a carousel horse. Up, down, and no further on."]]
BUBBLES['a4_crane_play'] = [[T, "Throw me something!"]]
BUBBLES['a4_crane_jam'] = [[T, "It's in the rail! Go!"], [G, "That rail was always in the way."]]
BUBBLES['a4_tess_goes'] = [[T, "I've got to go to work."]]
BUBBLES['a4_tuck_out'] = [['tuck', "I believe I shall take the evening off, sir."]]
# phase 3, the roll call
BUBBLES['a4_crane_dark'] = [[G, "A dark pier is a closed pier. You are quite alone out there, Mr. Vale."]]
CAPTIONS['a4_call'] = [
    [R, "Kettle Street.", 1.8],
    [R, "Nobody fights alone.", 2.6],
    [R, "If you're there, plug something in.", 2.8],
]
ROLL = [
    ("Number eight.", 'abel', "Occupied! I'm seventy-four. I'm always occupied!", "Occupied! AGAIN! I'm STILL seventy-four!"),
    ("Number twelve.", 'oq_stoop', "Occupied. Whatever.", "Occupied. AGAIN. What. Ever."),
    ("Number sixteen.", 'garage_man', "Occupied! By a CAR! It's NEW!", "Occupied! AGAIN! Mind the PAINT!"),
    ("Thirty-seven. The Lucky Spoon.", D, "Occupied since 1938. Eat something, hon.", "Occupied! AGAIN! And I've got a pie in, hon."),
    ("Twenty-two.", 'alvarez', "I live on Brickrow! I am VISITING! Occupied!", "Occupied! AGAIN! I dropped a STITCH!"),
    ("Thirty-nine. The laundry.", 'suds', "Occupied! Rinse cycle!", "Occupied! AGAIN! Spin cycle!"),
    ("Twenty-six.", 'duke', "Occupied. I broke this window. I'm IN this window.", "Occupied! AGAIN! I've fixed worse. I've BROKEN worse."),
    ("Forty-three.", 'mara', "Occupied. I brought tools. Heads up.", "Occupied! AGAIN! I brought spare fuses!"),
    ("Thirty-one.", 'jett', "Occupied. My grandma says hi. By phone. She's not leaving her house either.",
     "Occupied! AGAIN! Grandma says that was rude."),
    ("Thirty-three.", 'henderson', "They burned one house on us. This one's occupied.", "Occupied! AGAIN! We've had practice."),
    ("Thirty-five.", 'eli_mom', "Occupied! Eli, stand up straight!", "Occupied! AGAIN! Eli, don't slouch!"),
    ("Forty-one. Top of the list.", 'pip', "Occupied! By ME!", "Occupied! AGAIN! STILL me!"),
]
for _i, (_call, _who, _answer, _again) in enumerate(ROLL, 1):
    BUBBLES['a4_roll_%d' % _i] = [[R, _call], [_who, _answer]] + ([['biscuit', "Arf!"]] if _who == 'alvarez' else [])
    BUBBLES['a4_again_%d' % _i] = [[_who, _again]]
BUBBLES['a4_again'] = [['narrator', "Occupied! AGAIN!"]]
BUBBLES['a4_crane_at_1'] = [[G, "One lamp is not a pier, Mr. Vale."]]
BUBBLES['a4_crane_at_4'] = [[G, "...Since 1938. I remember the paint."]]
BUBBLES['a4_crane_at_8'] = [[G, "I sent them LETTERS. One does not answer a letter with a wrench."]]
BUBBLES['a4_crane_at_12'] = [[G, "...There is a child in forty-one."]]
BUBBLES['a4_crane_out'] = [[G, "That one is closed."], [G, "Closed again."], [G, "Do tell them how late it is."]]
CAPTIONS['a4_eleven'] = [
    [R, "There's a man on this pier.", 2.2],
    [R, "I've got something to say to him and I'm not saying it to you people.", 2.6],
    [R, "His name is Nico Vale.", 2.2],
    [R, "I love him.", 2.4],
    [R, "That was not a coincidence.", 2.4],
    [R, "Now plug something in.", 2.2],
]
BUBBLES['a4_crane_stand'] = [[R, "Stand on it!"]]
BUBBLES['a4_crane_wheel'] = [
    [G, "That is not what the wheel is FOR!"],
    ['eli', "It only has the ONE lever!"],
]
BUBBLES['a4_crane_again'] = [[G, "You do come back, Mr. Vale. I had heard that about you."]]
SCENES['a4_crane'] = [
    ('do', "bw_wheel, stage a4_sunrise, boss trigger at x 560 going west, Tess beside him with her bat. The fair is lit behind them, the "
           "wheel turns, empty. A horn, close. From the left the black hull slides in behind the rail, CRANE & DAUGHTER in faded letters, "
           "taller than the lamps; its arm leaves the picture at the top. The lit glass cab, y 125-200, stops at x 300 with the cream coat "
           "in it. Music out. Control goes, Nico (520, 285), Tess (560, 270), both look up. She looks out of the cab window, one elbow on "
           "the sill, as if she had stopped to ask the way. Camera centre x 420, zoom 1.0: the cab and the two of them in one picture."),
    ('say', 'georgina_intro'),
    ('do', "She winds the window up. Music `crane`. Exits lock with \"If you leave, so do the lamps.\" All of her lines from here on are "
           "bubbles from the cab, each once, never while a ring is red. Pictures of her: lever, leaning out, looking at the lamps, hand on "
           "the brooch. Control back."),
    ('do', "Phase 1, arena x 40-1000: the ring follows, turns red, stands, the ball falls. With the first ring the toast a4_hint_ring and:"),
    ('bubbles', 'a4_crane_ring'),
    ('do', "If the ball ever catches him: a4_crane_caught. The first time it sticks in the planks: toast a4_hint_stuck and"),
    ('bubbles', 'a4_crane_first'),
    ('do', "After the first full opening a4_crane_hit_1, after the second a4_crane_hit_2. At half health, or after 75 s, she lifts the ball "
           "out over the sea; a4_crane_half; gold arrow east, toast a4_hint_east."),
    ('bubbles', 'a4_crane_half'),
    ('do', "Phase 2, arena x 480-1440: red strip on Nico's lane, chains, the ball crosses at knee height, toast a4_hint_sweep. Wave w1: Mr. "
           "Tuck without his gloves and three men come from the hall and form a queue, in exactly that lane."),
    ('bubbles', 'a4_tuck_line'),
    ('do', "The first time the ball goes through the queue all four fly; from the floor, hat still on:"),
    ('bubbles', 'a4_tuck_swept'),
    ('do', "His desk bell stands at x 960 (ACTION, a4_tuck_bell, first time only). The first time Nico clears the ball with JUMP: "
           "a4_crane_jump. Tess waits at the bandstand rail with her bat; the first bottle he picks up: a4_crane_play. When the ball jams in "
           "the rail: a4_crane_jam. At the end of the phase she leans the bat against the bandstand, carefully, and says a4_tess_goes."),
    ('bubbles', 'a4_tess_goes'),
    ('do', "She runs up the wheel stairs, x 1480, and climbs out of the picture. Mr. Tuck, flat on his back, hat on his chest:"),
    ('bubbles', 'a4_tuck_out'),
    ('do', "Phase 3, arena x 920-1880. The ball comes down on the junction box x 1130. Every lamp dies, the wheel stops, music out; mood "
           "`dark`, the stamp card for 2 s, LIT goes grey without a sound. Left: Nico's follow light, the crane's searchlight, the sea."),
    ('set', 'a4_dark'),
    ('bubbles', 'a4_crane_dark'),
    ('do', "3 s of dark. Then a crackle from the one loudspeaker that hangs on Otto's lead. Captions, no music under them:"),
    ('captions', 'a4_call'),
    ('do', "Music `crane` comes back low. Boss bar becomes twelve dark bulbs, toast a4_hint_dark. One address every 360 ticks (New Game+ "
           "480), sooner after every hit on the ball: Tess reads the number (caption size, by bulb n, 1.2 s), the answer stands beside the "
           "bulb for at least 2.4 s, string n comes on (a4_lamp n). a4_roll_1 to a4_roll_11. The voices come from the east, over water."),
    ('bubbles', 'a4_roll_1'),
    ('do', "Her answers, 1 s after theirs: a4_crane_at_1; a4_crane_at_4 (she has let go of the lever and is looking at the lamps); "
           "a4_crane_at_8. At 4 a meatloaf in foil flies in from the east and stops at his feet (a4_meatloaf), at 5 wave w2 comes out of "
           "the dark in the west, at 8 a wrench arrives like the meatloaf (a4_wrench)."),
    ('do', "A ball that lands under a lit string puts it out: a4_crane_out, the three in turn. After 150 ticks the same address tries again "
           "with its a4_again_n; short of space, \"Occupied! AGAIN!\" (a4_again) in the voice of that address will do."),
    ('do', "Eleven strings. Everything stops: the ball hangs still, the men from the Front Desk stand and listen, one of them takes his cap "
           "off. Music out. Her hand is on the brooch. Nico has control and may walk about; nothing can hurt him. Captions, 14 s:"),
    ('captions', 'a4_eleven'),
    ('do', "1 s. Then the last number and the last voice, much too loud, right into the microphone at Rosie's:"),
    ('bubbles', 'a4_roll_12'),
    ('do', "String twelve, and with it the whole wheel, spoke by spoke, and it begins to turn. The stamp card: LIT turns red, thump. Music "
           "back, in major. In the cab, quietly:"),
    ('bubbles', 'a4_crane_at_12'),
    ('do', "Then she puts her hand back on the lever, because that is what she came for. A gold cross on the planks at x 1440, toast "
           "a4_hint_cross; after 8 s Tess calls from the top of the wheel:"),
    ('bubbles', 'a4_crane_stand'),
    ('do', "The ring comes, turns red, he steps off, the ball goes between the spokes. Eli at (1612, 236) shuts his eyes and throws the "
           "lever. The wheel winds the chain in like wool; the arm bends down to the deck, slowly, and lies there."),
    ('bubbles', 'a4_crane_wheel'),
    ('set', 'boss_georgina'),
    ('do', "All sound out. Autosave at x:1300. One second of white, then the room again with the picture `sunrise`: a4_dawn."),
]
SCENES['a4_crane_again'] = [
    ('do', "After a defeat in phase 2 or 3 the fight starts here at once, x 960 or x 1400, in the phase reached; no boxes. In phase 3 the "
           "strings already lit stay lit and the call is not repeated: the next number follows after 3 s."),
    ('bubbles', 'a4_crane_again'),
]

# ==================================================================== 13. dawn, the walk west, the closing image (_act4_ending)
HUD['a4_stamp_five'] = "NOTED"
BUBBLES['a4_dawn_clerk'] = [
    ['eli', "Two hundred and twelve patrons. I counted twice."],
    ['clerk', "Sunrise. Licensed, open, lit, with patrons. Kettle Street leads... to the sea. Noted."],
]
BUBBLES['a4_dawn_price'] = [['price', "Somebody signed for every file on that shelf. I brought the two who didn't."]]
BUBBLES['a4_dawn_envelope'] = [['price', "An envelope came for Ray Dukes's wife. For once it was the right kind."]]
LINES['a4_dawn_1'] = [
    [T, 'neutral', "You signed my mother's name."],
    [G, 'neutral', "I sign a great many names."],
    [T, 'neutral', "She was three weeks dead."],
]
LINES['a4_dawn_names'] = [['price', 'neutral', "The Hendersons. Gus Pereira. Rosalind Navarro."]]
LINES['a4_dawn_names_ray'] = [['price', 'neutral', "Ray Dukes. The Hendersons. Gus Pereira. Rosalind Navarro."]]
LINES['a4_dawn_names_lena'] = [['price', 'neutral', "Ray Dukes. Lena Ortiz. The Hendersons. Gus Pereira. Rosalind Navarro."]]
LINES['a4_dawn_2'] = [
    [G, 'sad', "...Which of them were mine?"],
    ['price', 'neutral', "All of them. That's what a signature is."],
]
LINES['a4_dawn_3'] = [
    [D, 'neutral', "Table three. One short stack, fifteen cents. Forty-nine years on the spike, Georgie."],
    [G, 'sad', "I looked back. Nobody waved."],
    [D, 'sad', "I had four plates on my arm. I couldn't wave."],
    [G, 'sad', "...I don't carry change."],
]
BUBBLES['a4_dawn_rights'] = [
    ['price', "You have the right to remain silent."],
    [G, "I never have."],
]
BUBBLES['a4_dawn_bed'] = [[T, "Nobody's leaving. They're just going to bed."]]
SCENES['a4_dawn'] = [
    ('set', 'item georgie_ticket'),
    ('do', "Runs at once in bw_wheel, spawn x:1300, whenever boss_georgina holds and a4_evening does not; also after a reload. No control "
           "until the walk. Picture `sunrise`: the light comes from the right, over the city, where the sun has never been, and every "
           "shadow points out to sea. All twelve strings and the wheel still lit, pale against the day. The crane's arm lies across the "
           "planks at x 1150; the barge leans on the pier. Surf, gulls, no music. Camera x 1310, zoom 1.15."),
    ('do', "Shot 1, 8 s. Nico at (1300, 285), looking at the crane. Steps on iron. Tess, in denim, comes down the wheel stairs from x 1480, "
           "walking at first; by x 1400 she is not walking any more. She does not stop in front of him, she walks straight into him: pair "
           "picture hug at x 1311, 3 s. Nobody says anything. Then she stands at (1336, 285), and he still has hold of her sleeve."),
    ('do', "Shot 2. From the right the city clerk, a small man (any town sheet will do), to (1420, 262), stamp in one hand, ink "
           "pad in the other. Eli "
           "beside him at (1446, 262) with a ledger he has written in all night."),
    ('bubbles', 'a4_dawn_clerk'),
    ('do', "On \"Noted.\" the stamp card comes up, four red stamps, and the fifth comes down across all of them: NOTED. The loudest thump "
           "of the five. Card off after 2 s."),
    ('do', "Shot 3. Georgina steps off the arm of the crane on to the planks at (1200, 262). Nobody helps her and nobody stops her. She "
           "looks at the boards under her shoes, then up. The horse on her collar catches the sun."),
    ('do', "Shot 4. Price at (1390, 300) in her long coat, two officers behind her at (1418, 312) and (1440, 300). Tess has turned to face "
           "Georgina and let go of Nico; he stays where he is."),
    ('bubbles', 'a4_dawn_price'),
    ('if', 'fell_paid', [('do', "Price, half turned to Nico, lower:"), ('bubbles', 'a4_dawn_envelope')], []),
    ('do', "Tess takes two steps, to (1262, 276). She does not raise her voice at any point. Camera x 1240, zoom 1.25."),
    ('say', 'a4_dawn_1'),
    ('do', "Price opens a notebook but does not look into it."),
    ('if', 'quest:case3=done', [('say', 'a4_dawn_names_lena')],
     [('if', 'quest:case2=done', [('say', 'a4_dawn_names_ray')], [('say', 'a4_dawn_names')])]),
    ('do', "1.5 s. Georgina's hand goes to the brooch and stays there."),
    ('say', 'a4_dawn_2'),
    ('do', "Shot 5. Surf and gulls go down to nothing. Slippers on planks, from far right. Dot walks in from x 1880 past Eli, the clerk and "
           "the officers, who move aside, an empty plate in one hand, the way one brings a bill, and an old ticket with a hole in it in the "
           "other. She stops at (1240, 268), an arm's length from Georgina. Her steps are the only sound."),
    ('say', 'a4_dawn_3'),
    ('do', "Shot 6. Nobody moves. Then Nico goes through his pockets, the left one, the right one, the jacket; walks round to her "
           "other side, (1178, 284), and holds out a dime and a nickel, to Georgina, not to Dot (pose offer). She takes them. She looks at "
           "them for 2 s. She puts them on Dot's plate, which nobody hides: one coin; then the plate, large, for a second, and the other. "
           "Dot writes across the ticket and gives it to Nico; it was his money. Price has come up on the "
           "other side, no handcuffs."),
    ('bubbles', 'a4_dawn_rights'),
    ('do', "Price and Georgina walk off east between the two officers, not fast. At the doors, x 1880, Georgina stops and looks back. Dot "
           "has the plate under her arm and one hand free. She waves (pose wave): once, not much. Georgina goes in."),
    ('do', "Shot 7. Tess is beside Nico again, (1322, 285) and (1300, 285), both looking out to sea. Behind them a click. The scene clears "
           "a4_lamp1 to a4_lamp12, 0.4 s apart: the strings go out one by one, from the city to the sea, twelve soft clicks. At the second "
           "Nico's shoulders go up and his fists with them. Tess takes his sleeve."),
    ('bubbles', 'a4_dawn_bed'),
    ('do', "He looks at his fists, and lowers them. The last lamp. Music `walk_me_west`, the first line only, no words shown. Fade to "
           "black, 2 s."),
]

CAPTIONS['a4_walk_1'] = [['narrator', "Walk me west, where the street runs out,", 4.0]]
CAPTIONS['a4_walk_2'] = [['narrator', "Where the lamps lean down to the sea.", 4.0]]
CAPTIONS['a4_walk_3'] = [['narrator', "If you're early, don't hang about.", 4.0]]
CAPTIONS['a4_walk_4'] = [['narrator', "If you're late, walk west to me.", 4.0]]
BUBBLES['a4_walk_duke'] = [['duke', "That pane's mine. I break it, I buy it. I bought it."]]
BUBBLES['a4_walk_mara'] = [['mara', "Look at him. Not one parcel."]]
BUBBLES['a4_walk_dot'] = [[D, "Kitchen's open till the sun's done, hon."]]
BUBBLES['a4_walk_birdie'] = [[B, "Lamps at eight! I could use a delivery boy!"]]
SCENES['a4_walk'] = [
    ('set', 'a4_walk_seen'),
    ('set', 'a4_evening'),
    ('do', "Title card THE FIRST, only the first time. oq_kettle, mood `evening`, spawn x:1000, autosave, objective \"Walk her west.\" The "
           "sun stands exactly at the west end of the street, very low, and shines down the whole length of it: gold windows, shadows "
           "twenty times as long as the people, no fence. Music `walk_me_west`, whole, out of the loudspeaker over Rosie's door. Nico at "
           "(1000, 285). Tess in denim pulls the shop door shut, x 1030, comes to him and takes his arm. She says nothing. There is nothing "
           "to say: the sun is at the end of the street."),
    ('do', "Control: the stick starts and stops them, pose stroll_hold, 45 u/s, no running, no fighting. 19 s if nobody stops, and it is "
           "all right to stop. Doors, exits and the bus answer \"Later. It won't wait.\"; the stick to the east answers \"Other way.\" and "
           "Tess turns him round by the arm. The camera goes 60 u ahead of them, so that the sun never leaves the picture. One "
           "line of the song at x 960, 760, 560 and 360, one neighbour between each two."),
    ('captions', 'a4_walk_1'),
    ('do', "x 870, Duke on a ladder at a new pane, squeegee; he can see himself in it. Pip on the step of Rosie's behind them waves with "
           "both arms."),
    ('bubbles', 'a4_walk_duke'),
    ('captions', 'a4_walk_2'),
    ('do', "x 660, Mara sitting on the fender of the tow truck, wiping a wrench."),
    ('bubbles', 'a4_walk_mara'),
    ('captions', 'a4_walk_3'),
    ('do', "x 460, Dot in the open door of the Lucky Spoon, arms free. Mrs. Alvarez and Biscuit at x 520 are coming back from the sea; one "
           "of them is wet. She waves her knitting."),
    ('bubbles', 'a4_walk_dot'),
    ('captions', 'a4_walk_4'),
    ('do', "x 260, Birdie coming up from the gate with a crate of bulbs on her shoulder, going the other way."),
    ('bubbles', 'a4_walk_birdie'),
    ('do', "Everybody they pass lifts a hand (pose wave). Nico waves back with his free one, each time a beat too late. After x 250 there "
           "is nobody left in front of them, only light. At x 150, beside the old bus stop, control goes: a4_shadows."),
]

LINES['a4_shadows_1'] = [
    [N, 'neutral', "You said my name on the air."],
    [T, 'neutral', "Total coincidence."],
    [N, 'surprised', "You're not fading it."],
]
CAPTIONS['a4_tape'] = [
    ['tape_girl', "Is it still going?", 2.4],
    ['tape_boy', "I think you have to turn it off.", 2.8],
    ['tape_girl', "I know how to turn it off.", 2.4],
    ['tape_boy', "...So why don't you?", 3.0],
    ['tape_girl', "Shut up, Nico.", 2.4],
    ['narrator', "Click.", 1.6],
]
LINES['a4_shadows_2'] = [
    [T, 'tender', "I love you. I wanted to say it once without a microphone."],
    [T, 'happy', "You're in my light."],
    [N, 'happy', "YOUR light?"],
]
BUBBLES['a4_ours'] = [[T, "OURS!"]]
SCENES['a4_shadows'] = [
    ('do', "They sit down on the stoop of No. 31, beside the open gate: Nico (102, 220), Tess (120, 220), both sit, facing west. Between "
           "them and the arch hangs the one board that is left of the fence: TO THE SEA. Under the arch the sun, on the water, and the "
           "wheel, lit."),
    ('do', "The camera jumps to Rosie's door, x 1030, to the place on the pavement where two very long shadows end. It follows them down "
           "the whole street, 9 s, past every lit window, the length of the walk they have just made, and comes to rest on the two people "
           "they belong to: zoom 1.35, centre x 237. Left the gate, the sun, the sea and the lit wheel; the rest of the picture is their "
           "shadows. The song has got to its last line, and through it."),
    ('say', 'a4_shadows_1'),
    ('do', "This is the place where she has turned it down every night at three. The last chord. Then hiss: the tape runs on. One-shot "
           "`tape`, from the far end of the street, small and clear. Neither of them looks at the other. He looks at his shoes."),
    ('captions', 'a4_tape'),
    ('do', "On \"Shut up, Nico.\" both begin to smile, in different directions. After the click 3 s of nothing but surf. Do not shorten "
           "this. No music from here to the end. She says the next words to the sea, not to him:"),
    ('say', 'a4_shadows_2'),
    ('do', "On the first box he turns his whole head to look at her, and his shadow falls across her face; that is what the second one is "
           "about. After the third the big gold bubble from Birdie's fight pops up over both of them, one bubble, two tails, the same "
           "sound:"),
    ('bubbles', 'a4_ours'),
    ('do', "It bursts into small lights. 1 s. The last input of the act, one icon, a hand: hold GUARD and he takes hers (pair picture "
           "shoulder). After 6 s without it she takes his, without a word this time. Their two shadows at the other end of the street "
           "become one."),
    ('do', "4 s of nothing but light. Fade to white, not to black."),
    ('set', 'act4_done'),
    ('set', 'game_complete'),
    ('do', "Before any card, also when skipped: note a4_ending, stage epilogue, room int_diner, spawn `south`, full health, save. Then the "
           "ending cards (CARDS), run summary, credits, diner, a4_welcome."),
]

# ==================================================================== 14. side jobs: Harold Knows (harold1 to harold4)
# Harold speaks by cards: capitals, a clack, a dime each. He is a mechanical walrus and never explains how.
LINES['harold1_offer'] = [
    ['harold', 'neutral', "FIVE OF MY CARDS BLEW AWAY."],
    [N, 'surprised', "You're in a glass box."],
    ['harold', 'neutral', "IT WAS WINDY IN THE BOX."],
    [N, 'neutral', "Where did they go?"],
    ['harold', 'neutral', "DOWN. ROUND. UP. WET. SOUP."],
    [N, 'happy', "I've had worse addresses."],
]
LINES['harold1_wait'] = [['harold', 'neutral', "DOWN. ROUND. UP. WET. SOUP. THAT IS TWO DIMES."]]
LINES['harold1_card1'] = [['narrator', 'neutral', "A damp card, purple ink: YOU WILL FIND THIS."]]
LINES['harold1_card2'] = [['narrator', 'neutral', "A card under a horse's hoof: YOU ARE GOING IN CIRCLES. ENJOY THEM."]]
LINES['harold1_card3'] = [['narrator', 'neutral', "A card stuck in the mailbox: A LADY IS KNITTING AT YOU."]]
LINES['harold1_card4'] = [['narrator', 'neutral', "A card floating face up: DO NOT SIT ON THE BENCH. IT IS FOR DISPLAY."]]
LINES['harold1_card5'] = [['narrator', 'neutral', "A card under a soup bowl: DO NOT ORDER THE OLIVE."]]
LINES['harold1_return'] = [
    ['harold', 'neutral', "FIVE. I COUNTED ON MY FLIPPERS."],
    [N, 'neutral', "You've got two flippers."],
    ['harold', 'neutral', "IT TOOK A WHILE."],
    [N, 'happy', "So what do I get?"],
    ['harold', 'neutral', "OLDER. ALSO SIXTY DOLLARS."],
]
SCENES['harold1'] = [
    ('do', "bw_midway, ACTION on Harold x 930. Every card is a clack, a dime and a small purple card that slides out and is shown large; "
           "his jaw opens and shuts once per card, never in time with it. The five cards lie at bw_under (540, 236), bw_carousel (980, 238), "
           "up_velvet (1290, 236), up_plaza (1350, 236), int_kitchen (590, 240): DOWN, ROUND, UP, WET, SOUP, in that order. They can be "
           "found in any order; item fortune_card with the first."),
    ('say', 'harold1_offer'),
    ('do', "ACTION on a card, or walking over it, picks it up: one box each, then on. Harold says harold1_wait until he has all five."),
    ('say', 'harold1_card1'),
    ('say', 'harold1_card2'),
    ('say', 'harold1_card3'),
    ('say', 'harold1_card4'),
    ('say', 'harold1_card5'),
    ('do', "Back at Harold. The cards go into the slot one after the other, five clacks, and he looks fuller."),
    ('say', 'harold1_return'),
]
LINES['harold2_offer'] = [
    [N, 'neutral', "This one's blank."],
    ['harold', 'neutral', "IT SAYS I AM OUT OF INK."],
    [N, 'neutral', "What color?"],
    ['harold', 'neutral', "PURPLE. A WALRUS HAS STANDARDS."],
    ['harold', 'neutral', "GREYLINE'S MAIL ROOM BOUGHT THE LAST OF IT. THE MANAGER GOLFS."],
    [N, 'happy', "Of course he does."],
]
LINES['harold2_wait'] = [['harold', 'neutral', "PURPLE. NOT LILAC."]]
BUBBLES['harold2_fight'] = [
    ['desk', "That ribbon is requisitioned, sir. In triplicate."],
    [N, "Sign here."],
]
BUBBLES['harold2_down'] = [['desk', "I shall... need... a receipt."]]
LINES['harold2_return'] = [
    ['harold', 'neutral', "AH. 1928. A GOOD YEAR."],
    ['narrator', 'neutral', "A new card drops. Fresh purple, in a slanting hand, as if somebody hummed while he wrote it."],
]
LINES['harold2_return_roll'] = [
    [N, 'surprised', "That's the hand on the organ roll. W. Moss wrote you, too."],
    ['harold', 'neutral', "SHE GOT THE WALTZ. I GOT THE JOKES."],
]
LINES['harold2_return_early'] = [
    [N, 'neutral', "Same hand on every card. Who writes these?"],
    ['harold', 'neutral', "HE WENT UP. HE HAS NOT COME DOWN."],
]
SCENES['harold2'] = [
    ('do', "Offer at Harold (930, 224), Nico in front of him at (930, 262): the card that slides out is empty on both sides; Nico turns it over, twice."),
    ('say', 'harold2_offer'),
    ('do', "up_plaza x 1560: the Mail Room Manager (caddy sheet, 1.6 times the health, ink on his white gloves) with 2B 1K 1T. Before the "
           "first blow harold2_fight, when he falls harold2_down; he drops ink_ribbon."),
    ('bubbles', 'harold2_fight'),
    ('bubbles', 'harold2_down'),
    ('do', "Back at Harold. Nico opens the little door in the plinth, puts the ribbon in, shuts it. The walrus shudders from tusk to tail."),
    ('say', 'harold2_return'),
    ('if', 'has:organ_roll', [('say', 'harold2_return_roll')], [('say', 'harold2_return_early')]),
]
LINES['harold3_offer'] = [
    [T, 'neutral', "Put your jacket on. We're fetching a pianist."],
    [N, 'surprised', "He's still up there? Greyline's shut."],
    [T, 'neutral', "They shut the building. Nobody told the elevator."],
    [N, 'neutral', "What do we say to him?"],
    [T, 'neutral', "I've been practicing that since sunrise. I've got as far as hello."],
]
LINES['harold3_wait'] = [[T, 'neutral', "The Atrium, then the elevator. I'm right behind you. I'm still on hello."]]
LINES['harold3_lift'] = [
    ['walter', 'neutral', "Which floor, please?"],
    [T, 'neutral', "Hello."],
    [T, 'neutral', "...I'm Rosie Navarro's daughter."],
    ['narrator', 'neutral', "He stops playing. It is the first time anybody has heard the elevator."],
    ['walter', 'sad', "You stand like her. As if the floor owed you money."],
    ['walter', 'neutral', "I'm afraid the management won't care for this, miss."],
]
BUBBLES['harold3_fight'] = [
    ['desk', "The music stays with the building, sir."],
    [T, "He's not music. He's a MAN."],
]
LINES['harold3_ask'] = [
    [T, 'neutral', "Nineteen years. Why didn't you ever get off?"],
    ['walter', 'neutral', "Nobody ever asked me to get off."],
    [T, 'neutral', "I'm asking."],
    ['walter', 'sad', "And Rosie? Is she-"],
    [T, 'sad', "In January."],
    ['walter', 'sad', "...I used to listen for her. On every floor."],
    [T, 'neutral', "She told everybody it was a choir."],
    ['walter', 'happy', "A choir! She'd have hated a choir."],
    [N, 'neutral', "Ground floor, Mr. Moss?"],
    ['walter', 'happy', "Yes. I believe that's where they keep the door."],
]
LINES['harold3_return'] = [
    [B, 'neutral', "You're late, Moss."],
    ['walter', 'neutral', "Nineteen years. The elevator was slow."],
    [B, 'happy', "Lid's oiled. The stool still wobbles."],
    ['walter', 'happy', "Good. I never could find the beat without it."],
]
SCENES['harold3'] = [
    ('do', "After the ending, given by Tess at Rosie's, whatever became of the first two. She comes along (companion, then ally)."),
    ('say', 'harold3_offer'),
    ('do', "up_lift. Walter at the piano (290, 238), playing the waltz too smoothly. Nico stops at (400, 285), Tess goes on alone to "
           "(330, 262). The doors shut behind them, the lift starts. Camera centre x 330, zoom 1.15; no music but "
           "his."),
    ('say', 'harold3_lift'),
    ('do', "Ding, between two floors, where there is no floor. The door x 870 opens and 2B 1F 1K step in, queueing. Tess is an ally; zoom 1.0. Nobody "
           "touches the piano, the Front Desk least of all."),
    ('bubbles', 'harold3_fight'),
    ('do', "When they are down the doors shut on the last \"Next, please.\" Walter has put the lid down over the keys to keep them safe and "
           "has both hands on it. Tess sits down at the free end of his bench, facing the other way."),
    ('say', 'harold3_ask'),
    ('do', "He takes his hat from a hook where it has hung since 1969 and blows the dust off it. Fade. bw_carousel: Walter at (880, 236) in "
           "front of the organ, Birdie at (930, 240) with her arms folded, Nico and Tess at (820, 285) and (790, 280). Camera "
           "centre x 860, zoom 1.15; the organ is silent, surf outside."),
    ('say', 'harold3_return'),
]
LINES['harold4_offer'] = [
    ['walter', 'neutral', "She was nineteen. She said waltzes were for old people. I wrote one so she'd be wrong."],
    [N, 'neutral', "And was she?"],
    ['walter', 'happy', "She sang it for ten years. She never once admitted it."],
    ['walter', 'neutral', "I'd like to play it right, one more time. Here, for the street? Or on the young lady's radio?"],
]
LINES['harold4_wait'] = [['walter', 'neutral', "No hurry, sir. I've got the hang of waiting."]]
LINES['harold4_organ_1'] = [
    ['walter', 'neutral', "You turn the pages, sir. When I nod."],
    [N, 'surprised', "I can't read music."],
    ['walter', 'happy', "Neither can the horses. Watch the head, not the notes."],
]
LINES['harold4_organ_2'] = [
    [T, 'neutral', "She was wrong, Mr. Moss."],
    ['walter', 'happy', "...Would you put that in writing, miss?"],
]
LINES['harold4_air_1'] = [
    [R, 'happy', "Kettle Street After Dark. With me is Mr. Walter Moss. He's never been on the radio, and he put on a tie for it."],
    ['walter', 'neutral', "Can they see it?"],
    [R, 'neutral', "No."],
    ['walter', 'happy', "They'll hear it."],
]
LINES['harold4_air_2'] = [
    [R, 'neutral', "That's every line lit. Caller one, you're... Ma'am? Are you all right?"],
    ['walter', 'neutral', "That's the last line. It does that."],
    [T, 'neutral', "She was wrong, Mr. Moss."],
    ['walter', 'happy', "...Would you put that in writing, miss?"],
]
LINES['harold4_done'] = [
    ['walter', 'happy', "The walrus lent me this for the small notes. He says keep it. He says you need it more."],
]
TOASTS['harold4_got'] = "Harold's Monocle (TEC +3, AGI +1)."
SCENES['harold4'] = [
    ('do', "bw_carousel, Walter at the organ (880, 236)."),
    ('ask', 'harold4_offer', ["Here, at the organ. For the street.", "On the air, with Tess."]),
    ('if', 'walter_organ', [
        ('do', "First option; the flag walter_organ is set before the first box. Evening, mood `ride`: the whole street stands between "
               "the horses and nobody rides. Walter at the organ, Nico at (905, 250) beside the music stand, Tess at (840, 285)."),
        ('say', 'harold4_organ_1'),
        ('do', "Music `walk_me_west`, whole, the words as captions. Live: when Walter nods, a glint on the page, ACTION turns it. A missed "
               "page costs nothing, he turns it with his elbow and plays on. After the last chord 2 s of nothing, then applause."),
        ('captions', 'a4_song'),
        ('say', 'harold4_organ_2'),
    ], [
        ('do', "Second option; the flag walter_air is set before the first box. int_records at night, ON AIR red: Walter at the old piano "
               "x 300, Tess at the desk x 400 with headphones, Nico in the door frame."),
        ('say', 'harold4_air_1'),
        ('do', "Music `walk_me_west`, whole, the words as captions. On the last line every lamp on the telephone begins to blink. She "
               "takes the headphones off after her first box."),
        ('captions', 'a4_song'),
        ('say', 'harold4_air_2'),
    ]),
    ('do', "He takes a monocle on a string from his waistcoat and holds it out (pose offer). Toast harold4_got."),
    ('say', 'harold4_done'),
]

# ==================================================================== 15. Same Time Tuesday
LINES['tuesday_offer'] = [
    [T, 'happy', "It's Tuesday."],
    [N, 'neutral', "It's Thursday."],
    [T, 'neutral', "That isn't the point. Under the arch. Two things and a bench."],
]
LINES['tuesday_wait'] = [[T, 'neutral', "Two things and a bench. I didn't make the rules. I did, but still."]]
BUBBLES['tuesday_arch'] = [
    [N, "You're early."],
    [T, "You're earlier."],
]
BUBBLES['tuesday_one'] = [[T, "That's one."]]
BUBBLES['tuesday_two'] = [[T, "That's two. Bench."]]
LINES['tuesday_1'] = [
    [N, 'neutral', "Two suitcases, that morning. What was in the second one?"],
    [T, 'neutral', "Records."],
    [N, 'surprised', "A whole suitcase of records."],
    [T, 'happy', "You were supposed to carry it."],
    [N, 'neutral', "...I'd carry it now."],
    [T, 'happy', "It's behind the counter. You trip over it every day."],
]
LINES['tuesday_2'] = [
    [T, 'happy', "A lady rang in from uptown. She wanted to know where I'd been all these years."],
    [N, 'neutral', "What did you tell her?"],
    [T, 'neutral', "Turn the dial right until it won't go any further. That's me."],
    [N, 'neutral', "And?"],
    [T, 'happy', "She asked for a waltz. They ALL ask for the waltz."],
]
LINES['tuesday_3'] = [
    [T, 'neutral', "I sang it today. In the shop. Door shut, sign turned."],
    [N, 'neutral', "And?"],
    [T, 'neutral', "Suds & Duds stopped the dryers. Then they clapped. Through the wall."],
    [N, 'happy', "So you're good."],
    [T, 'neutral', "I'm loud. Mom was good."],
    [N, 'happy', "Nobody stops a dryer for loud."],
]
LINES['tuesday_4'] = [
    [T, 'neutral', "You're tapping."],
    [N, 'neutral', "I'm sitting."],
    [T, 'happy', "Most of you is. Your foot's on a delivery."],
    [N, 'neutral', "There's nothing to deliver."],
    [T, 'neutral', "How's that feel?"],
    [N, 'happy', "Like the bus is late and I don't mind."],
]
LINES['tuesday_5'] = [
    [N, 'neutral', "Dot took the Monday bus again. With a plate under a napkin."],
    [T, 'neutral', "What do they talk about?"],
    [N, 'neutral', "Nothing. Dot waits for the plate."],
    [T, 'neutral', "And Georgina just eats?"],
    [N, 'neutral', "Last week she asked for syrup."],
    [T, 'happy', "...For her, that's a speech."],
]
LINES['tuesday_6'] = [
    [T, 'neutral', "He needs a name. You can't live with a walrus and call him 'the walrus'."],
    [N, 'neutral', "He's got one."],
    [T, 'surprised', "Since when?"],
    [N, 'happy', "Wes."],
    [T, 'happy', "The man you were jealous of for nine years."],
    [N, 'happy', "I got to know him."],
]
SCENES['tuesday'] = [
    ('do', "Given by Tess at Rosie's or on the street, after the ending, as often as he likes."),
    ('say', 'tuesday_offer'),
    ('do', "bw_steps, night, arch lit. She stands under it at (960, 238) in denim; from there she is his companion. Any two of: high "
           "striker, ducks, bottles, booth, the wheel, a lemon ice, a waffle, a turn on the carousel. A bubble after each."),
    ('bubbles', 'tuesday_arch'),
    ('bubbles', 'tuesday_one'),
    ('bubbles', 'tuesday_two'),
    ('do', "The bench at the pier's end, bw_wheel x 300 (after the wheel: x 1020). Both `sit`, Nico (288, 232), Tess (314, 232), facing the "
           "sea; for tuesday_6 the walrus sits between them. One talk, the next in order each time, then from the start. `fair` turned "
           "down to half, surf. After the last box 2 s without words; she leans on him (pair picture shoulder); then control and reward. "
           "One of these six per visit:"),
    ('say', 'tuesday_1'),
    ('say', 'tuesday_2'),
    ('say', 'tuesday_3'),
    ('say', 'tuesday_4'),
    ('say', 'tuesday_5'),
    ('say', 'tuesday_6'),
]
BUBBLES['wheel_again'] = [
    [T, "Still on."],
    [N, "Still on."],
]
TOASTS['wheel_again_alone'] = "From up here every street goes somewhere."
SCENES['wheel_again'] = [
    ('do', "Door at bw_wheel x 1500 after the ending, 20 s in bw_gondola, picture `cabin`, music `fair` fading with height. With Tess: both "
           "sit as in a4_gondola, and at the top they look down at the red lamp on Rosie's roof and say the two bubbles, she first. Alone: "
           "Nico sits on the left side of the bench, as if the other half were taken, and the toast wheel_again_alone comes up "
           "at the top. PUNCH, KICK or "
           "ACTION ends the ride early."),
    ('bubbles', 'wheel_again'),
]

# ==================================================================== 16. what people say (CHAT): evening 3 and after the ending
EVE3 = 'stage>=a4_fair & !act4_done'


def chat(npc, cond, lid, *boxes):
    """One talk row and its lines; rows of one person are tried in the order written."""
    LINES[lid] = [list(b) for b in boxes]
    CHAT.setdefault(npc, []).append({'if': cond, 'say': lid})


chat('dot', 'stage==a4_sunrise', 'a4_chat_dot_urn', [D, 'happy', "Drink up, hon. That pot's got two hours in it, and so have you."])
chat('dot', EVE3, 'a4_chat3_dot', [D, 'happy', "Kitchen's closing early, hon. First time since '38. I'm told there's a fair."])
chat('mara', EVE3, 'a4_chat3_mara', ['mara', 'neutral', "I wired the wheel. If it hums, don't lean on it."])
chat('eli', 'a4_lights_done & !act4_done', 'a4_chat3_eli', ['eli', 'surprised', "They gave me a lever. Nobody should give me a lever."])
chat('eli', EVE3, 'a4_chat3_eli_early', ['eli', 'neutral', "Mara says the wheel only has one lever. I asked which one. She just looked at me."])
chat('jett', EVE3, 'a4_chat3_jett', ['jett', 'happy', "I'm sitting in somebody's window tonight. Tess said bring a lamp. Don't ask me."])
chat('benny', EVE3, 'a4_chat3_benny', ['benny', 'happy', "Twenty kids, one fair, no ring. I'm bringing ice."])
chat('price', EVE3, 'a4_chat3_price', ['price', 'neutral', "I'm off duty till sunrise. Then I'm really not."])
chat('alvarez', EVE3 + ' & quest:dog=done', 'a4_chat3_alvarez', ['alvarez', 'happy', "I'm taking my knitting to Kettle Street tonight. I'm not allowed to say why."])
chat('gus', EVE3, 'a4_chat3_gus', ['gus', 'neutral', "I'm bringing the boat round. Fish don't sleep either."])

chat('otto', 'a4_crew_done & !act4_done', 'a4_chat3_otto', ['otto', 'neutral', "Four men, one night, every bolt. Building's just wrecking with better manners."])
chat('birdie', 'stage==a4_sunrise', 'a4_chat_birdie_asleep', [B, 'neutral', "Zzz... tusks are extra... zzz."])
chat('birdie', 'stage==a4_date & a4_dance_done', 'a4_chat_birdie_wheel', [B, 'happy', "Go on. The wheel won't ride itself. Well. With Eli on it, it might."])
chat('birdie', 'stage==a4_date', 'a4_chat_birdie_floor', [B, 'happy', "Floor's swept, organ's wound. What are you talking to ME for?"])
chat('birdie', EVE3, 'a4_chat3_birdie', [B, 'neutral', "The lid's nearly loose. You bring me my lamps, I'll bring you a name."])

chat('tess', 'stage==a4_date & a4_arch_done & !a4_booth_done', 'a4_chat_tess_booth', [F, 'happy', "Booth. Dime. You. In that order."])
chat('tess', 'stage==a4_date & a4_booth_done & !a4_bottles_done', 'a4_chat_tess_bottles', [F, 'happy', "I was promised plates. Loud ones."])
chat('tess', 'stage==a4_date & a4_bottles_done & !a4_dance_done', 'a4_chat_tess_organ', [F, 'neutral', "I can hear an organ. So can you. Stop pretending."])
chat('tess', 'stage==a4_date & a4_dance_done', 'a4_chat_tess_wheel', [F, 'neutral', "Ninety feet. After you."])
chat('tess', 'stage==a4_sunrise', 'a4_chat_tess_4am', [T, 'neutral', "Finish your coffee. I want you awake for this."])
chat('tess', 'act4_done', 'a4_post_tess', [T, 'happy', "I play it at three. All of it."])
chat('birdie', 'act4_done', 'a4_post_birdie', [B, 'happy', "We opened yesterday, and we open tomorrow. I'm getting the hang of it."])
chat('tuck', 'act4_done', 'a4_post_tuck', ['tuck', 'neutral', "Good evening, sir. There is no queue. I find I rather miss it."])
chat('odette', 'act4_done', 'a4_post_odette', ['odette', 'neutral', "No flowers this week. I may have to buy my own."])
chat('mags', 'act4_done', 'a4_post_mags', ['mags', 'happy', "First night we ever served the front of the house. They asked for seconds."])
chat('pepper', 'act4_done', 'a4_post_pepper', ['pepper', 'happy', "You're family now. Family pays four dollars."])
chat('walter', 'quest:harold4=done & walter_organ', 'a4_post_walter_organ', ['walter', 'happy', "The left pedal sticks, sir. So did I, for nineteen years."])
chat('walter', 'quest:harold4=done & walter_air', 'a4_post_walter_air', ['walter', 'happy', "I had a letter from a listener, sir. She asked what floor I was on."])

chat('strand_barker', 'act4_done', 'a4_post_barker', ['strand_barker', 'happy', "Ladies! And gentlemen! We've got BOTH now!"])
chat('strand_barker', 'stage==a4_sunrise', 'a4_chat_barker_4am', ['strand_barker', 'neutral', "Ladies and gentlemen... shh. They're asleep. They're all asleep."])
chat('strand_tumbler', 'stage>=a4_date', 'a4_post_tumbler', ['strand_tumbler', 'happy', "Nine years of handstands for seagulls. They never clapped. Not once."])
chat('strand_juggler', 'stage>=a4_date', 'a4_post_juggler', ['strand_juggler', 'happy', "I only dropped two tonight! Out of THREE!"])
chat('strand_ed', 'stage>=a4_date', 'a4_post_ed', ['strand_ed', 'neutral', "Hit the pad. Not me. People hit me."])

LINES['a4_welcome'] = [[D, 'happy', "Sit down, hon. You've got nowhere to be. How's that feel?"]]
SCENES['a4_welcome'] = [
    ('do', "int_diner, spawn `south`, once for every save after the last card, the run summary and the credits. Dot behind the counter; "
           "she says it when he is two steps in, without looking up from the pan. He keeps control."),
    ('set', 'act4_welcomed'),
    ('say', 'a4_welcome'),
]
LINES['a4_record'] = [
    [T, 'neutral', "The label's been missing since before I could read. So I made it a new one."],
    [N, 'happy', "'Walk Me West.'"],
    [T, 'happy', "Three words. I'm getting better at those."],
]
TOASTS['a4_record_got'] = "The Record. A keepsake."
SCENES['a4_record'] = [
    ('do', "int_records, the first time Nico speaks to Tess with act4_welcomed. She takes a black disc from under the counter "
           "(pose offer). Toast a4_record_got."),
    ('set', 'item the_record'),
    ('say', 'a4_record'),
]

# ==================================================================== 17. things to look at that change in the last stages (LOOKS)
ALONE = 'stage==a4_date & !a4_arch_done'
LOOKS['telescope'] = [
    ['act4_done', "Kettle Street. You can see the diner's lights from here."],
    ['stage==a4_sunrise', "The barge has its lights on. It's closer than a barge should be."],
    ['stage==a4_date', "She's waving. Not at you. At the telescope."],
    ['stage==a4_fair', "A barge. A long way out. It hasn't moved all day."],
]
LOOKS['harold'] = [
    ['act4_done', "OPEN TOMORROW. YES, THAT ONE."],
    ['stage==a4_sunrise', "SOMETHING HEAVY IS COMING INTO YOUR LIFE."],
    [ALONE, "NOT WITHOUT HER."],
    ['stage==a4_date', "HOLD THE WALRUS AND THE GIRL'S HAND. DO NOT MIX THEM UP."],
    ['stage==a4_fair', "SHE ALREADY TOLD YOU. YOU WERE TALKING."],
]
for stall in ('dodgems', 'lemon', 'waffles', 'ducks', 'striker', 'booth', 'bottles'):
    LOOKS[stall] = [[ALONE, "\"Not without her.\""]]
LOOKS['booth'] += [['a4_booth_done & !act4_done', "Somebody has left the curtain open. The seat is still warm."],
                   ['act4_done', "FOUR POSES, ONE DIME. Or three poses, and one that isn't."]]
LOOKS['ducks'] += [['stage==a4_sunrise', "The ducks are still going round. Nobody has the heart to stop them."]]
LOOKS['dodgems'] += [['stage==a4_sunrise', "A patron in every car, all asleep. One of them is still steering."],
                     ['', "Eight cars. Every bumper has the same phone number painted on it. QUINN GARAGE."]]
LOOKS['lemon'] += [['', "LEMON ICE, 10c. Somebody has painted the ten over a five. Twice."]]
LOOKS['waffles'] += [['', "One waffle, shaped like a walrus. Tusks are extra."]]
LOOKS['urn'] = [['stage==a4_sunrise', "Dot's coffee. It's been up all night too. (Full health.)"]]
LOOKS['kids_photo'] = [
    ['a4_booth_done', "Two kids, one candy floss, AUG. '79. THEY OWE ME FOR ELEVEN RIDES. Pinned next to it: four new pictures. TWELVE."],
]
LOOKS['table_three'] = [['act4_done', "RESERVED. GEORGIE. NO RUSH."]]
LOOKS['ticket_house'] = [['act4_done', "The card in the window. The last three words are crossed out. BACK."],
                         ['stage>=a4_fair', "BACK IN 5 MINUTES. It has said so since 1979."]]
LOOKS['breaker1'] = [['a4_brk1', "It hums. In a good way."]]
LOOKS['breaker2'] = [['a4_brk2', "It hums. The ducks hum back."]]
LOOKS['breaker3'] = [['a4_brk3', "It hums. Somebody has hung a coat on it already."]]
LOOKS['bandstand'] = [['stage>=a4_date', "LAST WALTZ 11.55. The chalk is new. The time isn't."]]
LOOKS['pole12'] = [['act4_done', "No. 12, back on her pole. The gold is worn off where a child's knees go."]]

# ==================================================================== 18. toasts, objectives in small steps, shut doors
TOASTS['a4_walk_objective'] = "Walk her west."
LOCKS['bw_wheel a4_crane'] = "If you leave, so do the lamps."
LOCKS['oq_kettle a4_walk'] = "Later. It won't wait."
LOCKS['oq_kettle a4_walk east'] = "Other way."

# ==================================================================== 19. Cold Cases after the ending: five shipped scenes, complete
# Used instead of the shipped ids (same name without _after) while act4_done holds. Dates as in section 16 of the plan.
LINES['case1_offer_after'] = [
    ['price', 'neutral', "She told the grand jury everything except three weeks. For those she said, ask Ambrose."],
    ['price', 'neutral', "Nico. Sit down a minute. I've been going through Rook's ledger, the copy Eli made."],
    ['price', 'sad', "Twenty years of payments. Most of them I can't touch. But three land in the same week as cases I never closed."],
    ['price', 'neutral', "First one: the fish hall fire at the Canal Market, '68. Nobody hurt, thank God, but forty stalls gone overnight. "
                         "Arson, I always said. Nobody would talk."],
    ['price', 'happy', "People talk to you. Mr. Fong, Sal and old Mr. Hollis were all there that night. Ask them what they saw."],
    [N, 'neutral', "And if they saw something?"],
    ['price', 'neutral', "Then you bring it to me, and this time I write it down properly."],
]
LINES['case4_offer_after'] = [
    ['price', 'neutral', "Thursday. Fell's car comes down to Dock Gate with a driver and a couple of Rook's old Gray Jackets."],
    ['price', 'happy', "I've got backup now. Honest ones. I'd still rather he talked to you first."],
    ['price', 'neutral', "Get to him. Get him talking. Whatever happens after that is your call. You've earned that much."],
]
LINES['case4_arrest_after'] = [
    ['narrator', 'neutral', "Price is already walking up from the gate. She must have followed the car the whole way."],
    ['price', 'neutral', "Ambrose Fell. You're under arrest for Ray Dukes and Lena Ortiz, and I'll think of a few more on the drive."],
    ['fell', 'happy', "You think I was the top of anything, Officer? You've already got the top. I hear she keeps a very tidy cell."],
    ['price', 'neutral', "I've been uptown. Nico, take this. My old coat. It's been in my locker since I made sergeant. You've earned it."],
]
LINES['case4_tess_after'] = [
    [N, 'neutral', "No deal. Everything in that car goes to the radio."],
    ['fell', 'surprised', "The radio? You can't put that on the radio!"],
    ['fell', 'angry', "You think I was the top of anything? You've met the top. She had the manners. I had the shears."],
    ['narrator', 'neutral', "Fell leaves the files and runs for the gate. That night, Tess reads every page on air."],
    [T, 'neutral', "This is the late show. Pour a coffee, Bellwether. This one's long, and every word of it is true."],
    ['narrator', 'neutral', "In the morning there's a coat waiting for you at the Lucky Spoon, with a note in Price's handwriting: 'Good call.'"],
]
LINES['case4_money_after'] = [
    ['narrator', 'neutral', "The envelope is thick. Fell smiles like a man who has done this before."],
    ['fell', 'happy', "Sensible boy. The people I answered to could have used sensible boys."],
    ['narrator', 'neutral', "His car pulls out through the gate. Somewhere across town, Price is waiting in a booth at the Lucky Spoon."],
]

# ==================================================================== 20. the ending cards, in order
# Speaker and mood of the shipped cards stand in the hint. Backdrop of all: the lit pier from the sea (bw_gondola, `wide`,
# without the two figures), music `ending`, a tap for each; the fourth word is the photograph that falls on the pile
# (game/assets/cards/<it>.webp). Where two rows differ only in "!", one of them is shown.
CARDS += [
    ['', "Greyline's permits were revoked, and this time they stayed revoked. Everett Quill represents himself. He says the client is "
         "difficult.", "narrator neutral. A brass plate being unscrewed from a marble wall.", "quill_plate"],
    ['', "Georgina Crane told the grand jury everything. It took nine days. On Mondays Dot takes the bus. She brings a plate.",
     "georgina neutral. A bus seat, a plate under a napkin on the lap of an apron.", "georgina_bus"],
    ['fell_exposed | fell_paid', "She also gave them Ambrose Fell's address. He was pruning.", "fell surprised. Roses, a pair of shears, a hat "
     "on the gatepost that is not his.", "fell_roses"],
    ['a4_box_benny', "Victor Rook pleaded guilty. At sentencing he asked the judge for one thing: that Benny's Rec Center stay open. The "
     "lease turned up in a box. It says BENNY on it now.", "rook sad. The gym door, a cardboard box marked BENNY on the step.", "rook_box"],
    ['!a4_box_benny', "Victor Rook pleaded guilty. At sentencing he asked the judge for one thing: that Benny's Rec Center stay open.",
     "rook sad. The gym door, light behind it.", "rook_gym"],
    ['', "Eli Mercer testified against Greyline. The neighborhood held a pancake breakfast every Sunday until his mother's bills were paid.",
     "eli happy, as shipped.", "eli_pancakes"],
    ['', "Mara Quinn rebuilt the garage. The new sign says QUINN & MERCER REPAIRS. Eli is a terrible mechanic. Mara keeps him anyway.",
     "mara happy, as shipped.", "mara_garage"],
    ['', "Tess Navarro won Rosie's Records back with a deed signed by a woman three weeks dead. Kettle Street After Dark still runs midnight "
         "to three. They can hear it uptown.", "tess happy. The antenna on top of the wheel, a red lamp at its tip.", "tess_wheel"],
    ['a4_box_odette', "Jett Vance started a free rooftop club for Neon Mile kids. His grandmother still lives on Velvet Street. So do eleven "
     "other people.", "jett happy. Velvet Street, twelve lit windows, no two lamps alike.", "jett_twelve"],
    ['!a4_box_odette', "Jett Vance started a free rooftop club for Neon Mile kids. His grandmother still lives on Velvet Street.",
     "jett happy. Velvet Street, one plum door.", "jett_street"],
    ['', "Gus Pereira testified too, then retired to his brother's bait shop. The clam chowder got even better.", "gus happy, as shipped.", "gus_chowder"],
    ['', "The Pike sisters went legit. Mostly. Their fish stand is the best on the canal.", "lou happy, as shipped.", "pikes_fish"],
    ['', "Duke Brannigan paid for every broken window on Kettle Street. Personally. With a squeegee.", "duke sad, as shipped.", "duke_squeegee"],
    ['a4_box_henderson', "Otto Kragg became foreman of the crew rebuilding the rail houses. On time and under budget. The Hendersons got the "
     "first key.", "otto neutral. A new front door on Rail Street, a key with a ribbon.", "otto_key"],
    ['!a4_box_henderson', "Otto Kragg became foreman of the crew rebuilding the rail houses. On time and under budget.", "otto neutral, as "
     "shipped.", "otto_houses"],
    ['', "Captain Holt now runs security for the Canal Market. Nobody kicks over the fish.", "sabine neutral, as shipped.", "holt_market"],
    ['', "Officer Price made detective. Officially, she still never met Nico Vale.", "price happy, as shipped.", "price_badge"],
    ['a4_box_precinct', "Eleven officers returned their envelopes. The captain asked if he could keep the fruit basket.",
     "price neutral. Follows her card as a second tap. A desk with eleven envelopes in a row, and a fruit basket held very tightly.", "price_envelopes"],
    ['a4_box_strand', "Lamplight Pier opens every evening except when it rains. It has not yet closed for rain. Nobody can find what it owed.",
     "birdie happy. Umbrellas on the carousel, everybody riding.", "pier_umbrellas"],
    ['!a4_box_strand', "Lamplight Pier opens every evening except when it rains. It has not yet closed for rain.",
     "birdie happy. Umbrellas on the carousel, everybody riding.", "pier_umbrellas"],
    ['a4_box_spoon', "Dot framed one letter from Greyline. It hangs over the fryer.", "dot happy. A frame, spotted with fat. 'A GENEROUS "
     "OFFER'.", "dot_frame"],
    ['', "Mr. Tuck keeps the ticket house on Seagate Steps. The card in the window says BACK.", "tuck neutral. The ticket window from "
     "outside, one white cuff, no gloves. Last card: the light in the little house stays on when the picture fades.", "tuck_back"],
]

# ==================================================================== 21. remarks for whoever builds the scenes and draws the portraits
NOTES += [
    "Song: the words never have a speaker's name. Show them at the foot of the picture without a box.",
    "Flags: a4_dance_done is set when the dance is over (it is played, not told), everything else before the first box of its scene.",
    "a4_dawn names: three versions, longest first (case3, case2, neither). Rosalind Navarro is always the last name.",
    "Dot's wave at the end of shot 6 is not in the plan. It answers 'I looked back. Nobody waved.' without a word: 2 s, keep it.",
    "Booth: a4_booth_look if at least one picture has him looking at her, a4_booth_posed if all four are poses.",
    "Bottle stall: miss remarks in random order, never the same twice running; hits only every second or third time.",
    "BUBBLES that end in a list of single lines for one moment (a4_strikes_miss, a4_strikes_hit, a4_ducks_hit, a4_ducks_miss, a4_crane_out) "
    "are pools: one line is taken each time. All others are played in order.",
    "Roll call: a4_roll_n = Tess's number, then the answer; a4_again_n = the same address after its string was put out.",
    "a4_strikes: the barker (Cousin Gabby) keeps Milk Bottle Alley, the juggler the ducks, the tumbler the booth, Little Ed the striker, as "
    "in the npc rows of section 5.",
    "Changed shipped scenes: case1_offer_after, case4_offer_after, case4_arrest_after, case4_tess_after, case4_money_after replace the ids "
    "without _after while act4_done holds. The other Cold Cases texts stay.",
    "Side jobs: _offer, _wait and _return as in the shipped chains; harold1_card1 to 5 in the order of the places; tuesday_1 to 6 in turn.",
    "LOOKS['bottles'], ['ticket_house'], ['bandstand'] and ['pole12'] are extra: use them if the prop gets a talk mark, else leave them out.",
    "New faces and moods in this file: birdie neutral, happy; georgina neutral, sad; tuck, odette, harold, strand_ed neutral; walter neutral, "
    "happy, sad; tess_fair neutral, happy, surprised; strand_barker neutral, happy; strand_juggler, strand_tumbler, mags, pepper happy.",
    "CHAT rows of evening 3 use stage>=a4_fair & !act4_done, so the rows of evening 2 must end with stage<a4_fair.",
]
