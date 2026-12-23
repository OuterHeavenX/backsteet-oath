#!/usr/bin/env python3
"""Act IV, evening 2: uptown, the tower and the run to the telephone. Written from docs/ACT_FOUR.md.

The format is described in README.md. Beside the usual tables this file has
- GANG_SAYS, GANG_NEXT: the Front Desk's words for gangs.desk "says" (by kind) and "next" (enemies.json),
- TOASTS, HUD: short words of the game itself (toasts, the names that fly up in the Paper Trail; title card, clock, counters),
- LOCKS['room what']: what a shut door or a running fight says,
- NAMES[lines id]: the name plate somebody wears in that piece instead of his own (see text_west.py).
Where a direction does not name camera, light or music, the room's own go on.

Coordinates are those of the plan: x along the street, y depth (218 at the houses, 344 at the kerb).
"Flag first" means: set it before the first box, so that skipping the scene loses nothing.
"""
import collections

OD = collections.OrderedDict
LINES, BUBBLES, CAPTIONS, CHAT, LOOKS, SCENES = OD(), OD(), OD(), OD(), OD(), OD()
GANG_SAYS, GANG_NEXT, TOASTS, HUD, LOCKS, NAMES = OD(), OD(), OD(), OD(), OD(), OD()

EVENING_2 = 'stage>=a4_uptown & stage<=a4_tell'

# ---------------------------------------------------------------- the Front Desk

GANG_SAYS['desk'] = OD([
    ('brawler', ["Allow me, sir.", "After you, sir.", "Do watch your head, sir.", "The way out is this way, sir."]),
    ('flanker', ["Your coat, sir?", "May I take that, sir? And that?", "I'll have sir brought round."]),
    ('blocker', ["Do mind the rain, sir.", "Dreadful weather, sir.", "One does like to stay dry, sir."]),
    ('heavy', ["Is that heavy, sir? Good.", "Where would sir like this?", "Sir travels light. I'll help."]),
    ('weapon', ["Fore.", "Playing through, sir.", "Sir is in the rough."]),
    ('thrower', ["Your supper, sir.", "Compliments of the chef, sir.", "Careful, sir. The plate is hot."]),
])
GANG_NEXT['desk'] = ["Next, please.", "I believe I'm next.", "Thank you for waiting, sir.", "Who's next? Ah. I am."]

# ---------------------------------------------------------------- up_velvet

BUBBLES['v1_start'] = [
    ['desk', "Good evening, sir. Are you expected?"],
    ['nico', "I'm a delivery."],
    ['desk', "Deliveries wait in line, sir."],
    ['nico', "There's no line."],
    ['desk', "There is now, sir."],
]
BUBBLES['v2_start'] = [['desk', "Papers for the lady at number twelve."]]
BUBBLES['v2_door_1'] = [['odette', "Wrong house."], ['desk', "I do beg your pardon."]]
BUBBLES['v2_door_2'] = [['desk', "It says twelve on the door, madam."], ['odette', "It's an old door."]]
BUBBLES['v2_door_3'] = [['desk', "When might madam be in?"], ['odette', "When you're out."]]
BUBBLES['v2_door_4'] = [['odette', "Try a white one. They never argue."]]
BUBBLES['v2_down'] = [['desk', "I appear... to have been served."]]

LINES['a4_nana_1'] = [
    ['odette', 'neutral', "You're the delivery boy. My Jett does an impression of you. It's unkind. It's very good."],
    ['nico', 'surprised', "Mrs. Vance?"],
    ['odette', 'neutral', "Odette. There's a Vance sells hamburgers. No relation. We had it checked."],
    ['odette', 'neutral', "Those papers make twelve. They offered me a view. I said I've got a view. I look at them."],
]
LINES['a4_nana_2'] = [
    ['nico', 'neutral', "Who lives in the white ones?"],
    ['odette', 'neutral', "Nobody. Mr. Osei had that one. Piano, every Sunday, the same wrong note. You'd be surprised what you miss."],
    ['odette', 'happy', "The car at the end goes up the hill. When you get there, wipe your feet. On them."],
]

CAPTIONS['radio_spoon'] = [
    ['tess_radio', "This is Kettle Street After Dark. It's barely dark. I'm starting early.", 4.2],
    ['tess_radio', "If there's a letter from Greyline on your kitchen table, call me. I'm collecting the set.", 4.8],
]
CAPTIONS['radio_no6_1'] = [
    ['tess_radio', "If you're on Velvet Street, turn me up. I hear your new neighbors are very quiet.", 4.6],
]
CAPTIONS['radio_no6_2'] = [
    ['tess_radio', "Somebody asked me today how far this station goes.", 3.0],
    ['tess_radio', "I get as far as the bottom of the hill, and then it's just-", 3.4],
]
BUBBLES['radio_no6_out'] = [['nico', "Just what?"]]

HUD['a4_two_days'] = "TWO DAYS"

SCENES['a4_two_days'] = [
    ('do', "The second evening begins on Kettle Street, in front of the Lucky Spoon. After Birdie (SCENES birdie_defeat) the card "
           "a4_two_days has stood on black. Any other save in stage a4_uptown without the flag a4_two_days_seen gets it as a title "
           "card, 2.5 s, when it first walks in here or on Velvet Street. Control on. Dot's radio in the window, once:"),
    ('captions', 'radio_spoon'),
]
SCENES['v1'] = [
    ('do', "Early evening; the first time the street lamps come on while he walks in, the windows are on already."),
    ('do', "Wave v1, x 380, plain. Three men stand across the pavement at x 520, y 250, 280 and 310, and bow. Nico keeps "
           "control. On 'There is now, sir' the three step into one line in his lane: that is their queue."),
    ('bubbles', 'v1_start'),
]
SCENES['a4_radio'] = [
    ('do', "Nothing stops for this. The radio stands in the open window of No. 6, x 500, y 170; the captions come from "
           "there and get quieter with the distance. Part 1 the first time Nico passes x 420 with v1 down (and radio_spoon "
           "before it, if he has not heard that on Kettle Street)."),
    ('captions', 'radio_no6_1'),
    ('do', "Part 2 the first time he passes x 1240 after a4_nana. On the last word, x 1300, static eats her voice and the "
           "static fades out by x 1450. Nico looks back over his shoulder for a second (only if he stands still)."),
    ('captions', 'radio_no6_2'),
    ('bubbles', 'radio_no6_out'),
]
SCENES['v2'] = [
    ('do', "Wave v2, x 880, exits locked. The process server (long coat, a roll of papers with a ribbon) walks east along "
           "y 236 behind two umbrellas to Odette's door, x 1010. The waiter and the caddy take care of Nico."),
    ('bubbles', 'v2_start'),
    ('do', "Each time he stands at the door for 180 ticks undisturbed: three knocks, the plum door opens a hand's breadth, "
           "one warm strip of light on his face, the words, and the door shuts on his nose. He slides back 60 u, dusts "
           "himself and starts again. First time v2_door_1, second _2, third _3, from the fourth on always _4."),
    ('bubbles', 'v2_door_1'),
    ('do', "When he goes down (once):"),
    ('bubbles', 'v2_down'),
]
SCENES['a4_nana'] = [
    ('do', "Starts when v2 is down; the exits stay shut until the end. Flag first."),
    ('set', 'a4_nana_met'),
    ('do', "Control off. Three locks click one after the other and the plum door, x 1010, opens all the way for the first "
           "time; warm light on the stoop. Odette comes out, small, plum cardigan, a little watering can, and stops at "
           "(1010, 236) facing west. Nico walks to (968, 266) and faces east. Camera on x 1000."),
    ('do', "He has stopped with one shoe on the brass line where it bends round her stoop. She looks at the shoe, not at "
           "him, until he takes it off the brass. Half a second. No words."),
    ('say', 'a4_nana_1'),
    ('do', "On 'I look at them' she turns east. Exactly now all forty white windows go out and on again in the same second "
           "(start the 8 s beat of the windows here). Nico turns to look as well, then back."),
    ('say', 'a4_nana_2'),
    ('do', "She waters a geranium. The can has been empty all along; she goes on watering. She stays at (1010, 236) as a "
           "townsperson. Exits open, control, the bus stop at x 1620 lights up; toasts velvet_bus and velvet_on."),
]
TOASTS['velvet_bus'] = "The bus stops here now: Velvet Street."
TOASTS['velvet_on'] = "The hill car leaves from the east end of the street."

# ---------------------------------------------------------------- up_incline

BUBBLES['ride_start'] = [
    ['desk', "Guests to the front, staff to the rear. And sir is...?"],
    ['nico', "A parcel."],
    ['desk', "Parcels travel outside, sir."],
    ['desk', "Sunset is included, sir. Guests get the long one."],
]
BUBBLES['ride_dog'] = [['nico', "Evening."]]
BUBBLES['ride_other_car'] = [
    ['desk', "Car two, sir. With the compliments of the kitchen."],
    ['desk', "Changing cars, sir. Do excuse me."],
]
BUBBLES['ride_end'] = [['desk', "Greyline Plaza. Do watch... your step."]]
TOASTS['ride_rings'] = "The other car! Keep out of the rings."

SCENES['a4_ride'] = [
    ('do', "Event at x 110. Nico keeps control all the way. Both brass gates fold shut and lock, the bell at the driver's "
           "stand rings twice, x 870, the car starts with a jerk: everybody leans west for 12 ticks. The gardens begin to "
           "slide (90 u over the whole ride). i1 steps on over the rail at x 700, two doormen, a valet, an umbrella."),
    ('bubbles', 'ride_start'),
    ('do', "After about 12 s a garden wall comes past at arm's length with washing on it and one astonished dog, who turns "
           "his head after Nico. If Nico is not being hit just then:"),
    ('bubbles', 'ride_dog'),
    ('do', "After 35 s, or as soon as i1 is down: a bell from above, two lamps, and the other car comes down past them in "
           "6 s, y 150, full of waiters standing at attention with silver cloches. Five rings on the floor, 40 ticks "
           "apart, 72 ticks of warning each. i2 steps across: a doorman, a porter with a trunk, a waiter. Toast ride_rings."),
    ('bubbles', 'ride_other_car'),
    ('do', "Both waves down: the last man, on the floor, says the line, the bell rings once, the car stops, everybody leans "
           "east for 12 ticks. Flag, gates open."),
    ('set', 'a4_ride_done'),
    ('bubbles', 'ride_end'),
]

# ---------------------------------------------------------------- up_plaza

LINES['a4_model_1'] = [
    ['nico', 'surprised', "Mara? How'd you get up here?"],
    ['mara', 'neutral', "Toolbox. Nobody stops a toolbox. Now look at this. White towers, private beach, tiny umbrellas."],
    ['nico', 'neutral', "Where's Kettle Street?"],
    ['mara', 'angry', "The gray ramp. LOADING BAY 4. That's Dot, that's Tess, that's everybody. We're where the trucks turn around."],
]
LINES['a4_model_2'] = [
    ['mara', 'neutral', "And there's the name, in brass. G.C. Grand Crescent. It's not a person. It's a building."],
    ['nico', 'neutral', "So we've been mad at a building."],
    ['mara', 'happy', "I've been mad at buildings before. You start with the pipes."],
]
BUBBLES['p2_start'] = [['desk', "Do mind the water feature, sir."]]
BUBBLES['p3_start'] = [['desk', "Might we play through, sir?"]]
BUBBLES['p3_past'] = [['desk', "Sir is out of bounds."]]
TOASTS['plaza_jets'] = "The water comes up where it shimmers."
TOASTS['plaza_golf'] = "A ball stops at the first column. The middle has none."

SCENES['a4_model'] = [
    ('do', "Event at x 400, calm. Flag first; Mara, who stands at (520, 238) as a townsperson until now, stays for the scene."),
    ('set', 'a4_model_seen'),
    ('do', "Control off. Glass pavilion, x 300-700, the model on its table at x 400-600, lit from below: the only thing on "
           "the plaza with a lamp you can see. Mara has her toolbox in one hand and her nose on the glass, facing west to "
           "the model. Nico walks to (470, 262), faces east. Camera on x 500, a little closer than usual."),
    ('say', 'a4_model_1'),
    ('do', "Nico bends down until his face is level with the ramp. It is as long as his thumb. He stays there a moment."),
    ('say', 'a4_model_2'),
    ('do', "Mara goes west with her toolbox, out of the picture at x 28. At the pavilion's end, x 310, she stops at a small "
           "brass valve, gives it half a turn without looking and walks on. The fountain coughs once. (Only a joke; it "
           "explains why the jets misbehave in p2.) Control."),
]
SCENES['p2'] = [
    ('do', "Wave p2, x 1000. The row that will blow next shimmers for 70 ticks. Toast plaza_jets at the first shimmer."),
    ('bubbles', 'p2_start'),
]
SCENES['p3'] = [
    ('do', "Wave p3, x 1410. Two caddies stand between the last columns, (1700, 264) and (1700, 304), and touch their caps. "
           "The first ball comes 150 ticks later, with the toast plaza_golf. 'Fore.' is always said after the ball has passed. "
           "When Nico is past x 1590 for the first time, the nearer caddy says p3_past and fights with his club. Nobody is "
           "driven closer than 40 u to the end of the plaza: the camera cannot follow there."),
    ('bubbles', 'p3_start'),
    ('bubbles', 'p3_past'),
]

# ---------------------------------------------------------------- up_lobby

BUBBLES['a4_cake'] = [
    ['porter', "You! You carry things! Carry this!"],
    ['nico', "Where to?"],
    ['porter', "The lifts! The thirty-first floor ordered a LEMON cake."],
    ['nico', "And this one's...?"],
    ['porter', "Not lemon. Walk quickly, sir."],
]
BUBBLES['cake_rope'] = [['desk', "The cake is coming through. The rope, if you please."]]
BUBBLES['cake_tip_1'] = [['townb', "Cake! How thoughtful. Do buy yourself something small."]]
BUBBLES['cake_tip_2'] = [['townd', "We simply adore what you people do. What is it you people do?"]]
BUBBLES['cake_tip_3'] = [
    ['townb', "Is that for me?"],
    ['nico', "No."],
    ['townb', "The story of my evening. Here's a dollar."],
]
BUBBLES['cake_nico'] = [['nico', "...I should have carried cake from the start."]]
BUBBLES['cake_arrive'] = [
    ['desk', "For the thirty-first floor. Five dollars, sir, and our gratitude."],
    ['desk', "...Sir. This is not lemon."],
]
BUBBLES['cake_thrown'] = [['desk', "One does not throw a cake, sir."]]
BUBBLES['cake_down'] = [['desk', "Sir has put down the cake. On the marble."]]
BUBBLES['cake_hit'] = [['desk', "Sir. With a cake in your arms."]]
BUBBLES['cake_late'] = [['desk', "The thirty-first floor has telephoned, sir. It has stopped hoping."]]
BUBBLES['cake_again'] = [['porter', "Sir! You forgot the cake!"]]

BUBBLES['lobby_start'] = [['desk', "Gentlemen. A line, if you please."]]
BUBBLES['bell_run_1'] = [['desk', "Ringing for assistance, sir."]]
BUBBLES['bell_run_2'] = [['desk', "Ringing again, sir."]]
BUBBLES['bell_run_3'] = [['desk', "I do apologize for the noise, sir."]]
BUBBLES['bell_rung'] = [['desk', "You rang?"]]
BUBBLES['bell_stopped_1'] = [['desk', "Oh, thank you, sir."]]
BUBBLES['bell_stopped_2'] = [['desk', "I never wanted to do bells, sir."]]
BUBBLES['bell_stopped_3'] = [['desk', "My mother will be so pleased, sir."]]

CAPTIONS['a4_jam'] = [
    ['tess_radio', "Good evening, Greyline.", 2.2],
    ['tess_radio', "I have two hundred listeners on hold for your complaints line.", 3.8],
    ['tess_radio', "And if a delivery boy down there hears his name tonight, that is a total coincidence.", 5.0],
]
BUBBLES['a4_jam_nico'] = [['nico', "She didn't say my name."]]
CAPTIONS['a4_jam_hold'] = [
    ['tess_radio', "Line one is Mrs. Henderson. She made notes.", 3.0],
    ['tess_radio', "Please hold.", 1.8],
]
BUBBLES['bell_mine'] = [['desk', "You rang, sir?"]]

LINES['a4_tuck'] = [
    ['tuck', 'neutral', "Good evening again, sir. Tuck, head concierge. I carried the umbrella at the seaside."],
    ['nico', 'neutral', "It wasn't raining."],
    ['tuck', 'neutral', "One likes to be ready, sir. The lift behind me is for guests. I am for everybody else."],
]
BUBBLES['tuck_supper'] = [['tuck', "My supper, if you please."]]
BUBBLES['supper_nico'] = [
    ['desk', "For the thirty-first floor, sir?"],
    ['nico', "That's me."],
    ['tuck', "That was the trout, sir."],
]
BUBBLES['supper_tuck'] = [['tuck', "Do excuse me, sir. It's the trout."]]
BUBBLES['tuck_down'] = [['tuck', "I shall have to ask you... to use... the other lift."]]
BUBBLES['tuck_gloves'] = [['tuck', "Do take the gloves, sir. They were never made for this."]]

TOASTS['cake'] = "Carry the cake to the elevators. Everybody loves cake."
TOASTS['bell'] = "Catch the bellhop before he rings."
TOASTS['bell_yours'] = "The bell is yours now. Ring it, then run through the line."
TOASTS['supper'] = "Get to the tray before it gets to him."
TOASTS['lobby_clear'] = "The elevator is free. Records is on Floor 31."

SCENES['a4_cake'] = [
    ('do', "Event at x 120, stage a4_tower. Nico keeps control. A flustered porter comes from the ropes, x 240, at a run and "
           "puts a white cake box in his arms (weapon cake_box, carried); it is so big that Nico looks round the side of "
           "it. a4_cake_done is NOT set here but when the carrying ends (it is played, not told). Toast cake. Whoever leaves "
           "the room meets the porter again: cake_again instead of a4_cake."),
    ('bubbles', 'a4_cake'),
    ('do', "While he carries it nobody attacks. At x 240 a doorman unhooks the velvet rope and bows."),
    ('bubbles', 'cake_rope'),
    ('do', "Three guests in evening clothes stand at x 400, 620 and 860, y 246 (sprites townb, townd, townb). Each turns, "
           "says the line and puts a dollar on the lid: $1, coin sound. A guest pays before a1 can start."),
    ('bubbles', 'cake_tip_1'), ('bubbles', 'cake_tip_2'), ('bubbles', 'cake_tip_3'),
    ('do', "At x 980, to himself:"),
    ('bubbles', 'cake_nico'),
    ('do', "x 1080: he has arrived. A doorman takes the box, $5, lifts the lid, smells it, and the room goes quiet: the "
     "chandelier stops, four heads turn. The first bell never rings. If the carrying ended in another way, one of these "
     "instead: thrown cake_thrown, put down cake_down, hit somebody cake_hit, 60 s cake_late."),
    ('bubbles', 'cake_arrive'),
    ('set', 'a4_cake_done'),
    ('do', "The room locks itself and a4_lobby begins at once."),
]
SCENES['a4_lobby'] = [
    ('do', "Event a4_lobby, wave a1. The doors lock (LOCKS up_lobby)."),
    ('bubbles', 'lobby_start'),
    ('do', "Every 12 s a bellhop runs from the kitchen hatch, x 1400, to the desk bell, x 670; at the start of each run "
           "bell_run_1, _2, _3, toast bell at the first. If he rings: one clear note, bell_rung, two valets come from the lifts. "
           "Touched before that he drops his cap, says bell_stopped_1, _2 or _3, and walks out of the front door, x 28."),
    ('bubbles', 'bell_run_1'), ('bubbles', 'bell_rung'), ('bubbles', 'bell_stopped_1'),
    ('do', "After the third, or when a1 is down to one man: flag first. The forty lamps of the switchboard, x 560-780, turn "
           "red one after the other, left to right, in 1.5 s. The chandelier goes out, picture 'late', the fountain "
           "outside dies away, music down to half. The fight goes on; the captions run over it, from the loudspeakers."),
    ('set', 'a4_bell_out'),
    ('captions', 'a4_jam'),
    ('do', "Nico stands still for half a second if nobody is hitting him."),
    ('bubbles', 'a4_jam_nico'),
    ('captions', 'a4_jam_hold'),
    ('do', "All forty lamps blink in the same beat. Whenever Nico rings: bell_mine, everybody in line. The toast that says so, "
           "bell_yours, waits for Mr. Tuck's last box."),
    ('bubbles', 'bell_mine'),
    ('do', "a1 down. The right-hand lift, x 1180, opens with a soft bell. Mr. Tuck comes out with his umbrella, two doormen "
           "behind him, one behind the other, and stops at (1100, 280) facing west. Nico is set at (1010, 280) facing east. "
           "Control off. Camera centre x 1055, zoom 1.1; red light from the switchboard."),
    ('say', 'a4_tuck'),
    ('do', "Tuck opens the umbrella indoors. Wave tuck1. At half health he snaps his fingers: tuck_supper, toast supper, and a waiter "
     "walks from x 1400 with a silver tray, 390 ticks. If Nico gets there first supper_nico (25% health). If it arrives "
     "Tuck tucks in a napkin, supper_tuck, heals 14% and stands open for 90 ticks."),
    ('bubbles', 'tuck_supper'), ('bubbles', 'supper_nico'), ('bubbles', 'supper_tuck'),
    ('do', "tuck1 down. Flag and gear first. Tuck sits on the floor at his desk, x 640, the umbrella beside him, and pulls "
           "off his gloves finger by finger. The doors open, the lift stays lit. Toast lobby_clear."),
    ('set', 'a4_lobby_clear'), ('set', 'gear white_gloves'),
    ('bubbles', 'tuck_down'), ('bubbles', 'tuck_gloves'),
]

# ---------------------------------------------------------------- up_lift

LINES['a4_lift'] = [
    ['nico', 'surprised', "I know that one."],
    ['walter', 'neutral', "No, sir. Nobody does."],
    ['walter', 'sad', "It's thirty-one floors long, sir. Everybody gets off before the end."],
]
NAMES['a4_lift'] = OD([('walter', "The pianist")])
BUBBLES['lift_f4'] = [['walter', "Fourth floor. Doors, and the men who hold them."]]
BUBBLES['lift_hint'] = [['walter', "The brass button shuts the doors, sir. Nobody ever presses it."]]
BUBBLES['lift_f8'] = [['walter', "Eighth floor. Coats."]]
BUBBLES['lift_f12'] = [['walter', "Twelfth. Umbrellas. It has never once rained on twelve."]]
BUBBLES['lift_f20'] = [['walter', "Twentieth. Indoor golf. I'd stay low, sir."]]
BUBBLES['lift_f27'] = [['walter', "Twenty-seventh. Supper, sir. From a distance."]]
BUBBLES['lift_shut_1'] = [['desk', "We'll take the next one, sir."]]
BUBBLES['lift_shut_2'] = [['desk', "Not at all, sir. After you."]]
BUBBLES['lift_brisk'] = [['walter', "Very brisk, sir."]]
BUBBLES['lift_31'] = [
    ['walter', "Thirty-one. Records. That's you, sir."],
    ['nico', "You didn't finish it."],
    ['walter', "No, sir."],
]
BUBBLES['a4_lift_down'] = [
    ['walter', "Down, sir?"],
    ['nico', "As fast as it goes."],
    ['walter', "It has one speed, sir. I can play quicker."],
]
SCENES['a4_lift'] = [
    ('do', "Event at 0. Nico comes in at x 90; the double doors shut behind him. The house music stops. Walter Moss sits at "
           "the small grand, x 240, his back half turned, and plays walk_me_west, piano alone, slowly, as if to himself. "
           "Nico walks to (300, 270) and stops in the middle of a step. Four bars before the first box. Control off. Camera "
           "centre x 270, zoom 1.15; the light of the floors slides "
           "over the lid of the piano."),
    ('say', 'a4_lift'),
    ('do', "Control. The dial moves, floors fall past the three windows. At 4, 8, 12, 20 and 27 a bell, Walter's line, and the "
     "door at x 870 opens. He never stops playing; he only turns the page when somebody lands near the piano. At floor 4, "
     "if CLOSE has not been pressed after 2 s: lift_hint."),
    ('bubbles', 'lift_f4'), ('bubbles', 'lift_hint'), ('bubbles', 'lift_f8'), ('bubbles', 'lift_f12'),
    ('bubbles', 'lift_f20'), ('bubbles', 'lift_f27'),
    ('do', "When the button shuts men out, one of them says lift_shut_1 or _2 through the closing gap, bowing. The first "
           "time nobody at all got in: lift_brisk."),
    ('bubbles', 'lift_shut_1'), ('bubbles', 'lift_shut_2'), ('bubbles', 'lift_brisk'),
    ('do', "Floor 31: flag, the door at x 870 stays open, green light falls in. Walter lifts his hands from the keys in the "
           "middle of a bar. It is very quiet."),
    ('set', 'a4_lift_done'),
    ('bubbles', 'lift_31'),
]

# ---------------------------------------------------------------- up_archive

BUBBLES['paper_start'] = [
    ['desk', "Only filing, sir."],
    ['nico', "That's a shredder."],
    ['desk', "We file very thoroughly, sir."],
]
BUBBLES['paper_run_2'] = [['desk', "We are not running, sir. We are filing briskly."]]
BUBBLES['paper_run_3'] = [['desk', "The last two, gentlemen. Do mind the corners."]]
BUBBLES['paper_hit'] = [['desk', "I was... carrying that, sir."]]

TOASTS['paper'] = "Stop the boxes. The cranks work."
TOASTS['box_henderson'] = "HENDERSON: one house, burned to order. They kept the receipt."
TOASTS['box_odette'] = "ODETTE V.: every family they moved off Velvet Street, and where to."
TOASTS['box_strand'] = "STRAND: what the pier owes. The sum was changed four times, always upwards."
TOASTS['box_benny'] = "BENNY: the lease on the gym. Somebody has penciled PARKING LOT on it."
TOASTS['box_spoon'] = "LUCKY SPOON: polite letters to Dot. She wrote her answers on the backs."
TOASTS['box_precinct'] = "PRECINCT: eleven envelopes, eleven badge numbers, one fruit basket."
HUD['paper_saved'] = "FILES SAVED {n}/6"             # the names stand under it, see a4_paper
TOASTS['box_lost'] = "Too late. {n} is in the bin now, in strips."
TOASTS['boxes_lost'] = "Too late. {n} are in the bin now, in strips."
TOASTS['paper_some_lost'] = "What went in is still in the bin. Strips can be read."

LINES['bin_henderson'] = [['narrator', 'neutral', "HENDERSON, in strips. Enough is left to read: 'one house', 'one match', 'paid'."]]
LINES['bin_odette'] = [['narrator', 'neutral', "ODETTE V., in strips. Eleven names and where they were sent. Laid side by side, it reads like a street."]]
LINES['bin_strand'] = [['narrator', 'neutral', "STRAND, in strips. What the pier owed is confetti now. Good luck to whoever has to add it up."]]
LINES['bin_benny'] = [['narrator', 'neutral', "BENNY, in strips. One long one is still whole. It says PARKING LOT, and who asked for it."]]
LINES['bin_spoon'] = [['narrator', 'neutral', "LUCKY SPOON, in strips, except for one letter. The shredder choked on the gravy."]]
LINES['bin_precinct'] = [['narrator', 'neutral', "PRECINCT, in strips. Eleven badge numbers. You can shred a number. It's still a number."]]

SCENES['a4_paper'] = [
    ('do', "Event at x 170. The lift door, x 90, and the stairs, x 1040, are shut until it is over. Nico keeps control. The "
           "shredder at x 960 starts with a cough; paper snow. paper1: two men with a box each at (330, 250) and (330, 322), "
           "two umbrellas at (700, 270) and (860, 300). Each box shows its name on the lid. Toast paper."),
    ('bubbles', 'paper_start'),
    ('do', "4 s later paper2 from x 430, 4 s after that paper3 from x 530."),
    ('bubbles', 'paper_run_2'), ('bubbles', 'paper_run_3'),
    ('do', "A man who is hit drops his box: the name flies up large, HUD 'FILES SAVED 1/6' and the names, $20, flag a4_box_<name>, toast "
           "box_<name>. The first one dropped also gets paper_hit. A box that goes in: toast box_lost (boxes_lost for two at once), no sound but the "
           "shredder."),
    ('bubbles', 'paper_hit'),
    ('do', "When all six are decided and the men are down: flag. If any was lost, toast paper_some_lost."),
    ('set', 'a4_paper_done'),
]

LINES['quill_intro'] = [
    ['quill', 'neutral', "Mr. Vale. My condolences."],
    ['nico', 'surprised', "Nobody's died."],
    ['quill', 'happy', "I like to be early."],
    ['nico', 'neutral', "Which of you is which?"],
    ['stone', 'neutral', "That's privileged."],
]
NAMES['quill_intro'] = OD([('stone', "One of them")])
LINES['quill_intro_fell'] = [
    ['quill', 'happy', "You and I have done business before. Six hundred dollars. I keep receipts."],
]
# One of these at random every 6 to 8 s while he keeps his distance.
BUBBLES['quill_talk'] = [
    ['quill', "Strictly speaking, you are trespassing. I always speak strictly."],
    ['quill', "I advise you to settle, Mr. Vale. On the floor."],
    ['quill', "Do step off the fine print, Mr. Vale."],
    ['quill', "I have never lost a case. I have mislaid one or two."],
    ['quill', "Everything in here is in triplicate. Except you."],
    ['quill', "The client is elsewhere. The client is always elsewhere."],
]
BUBBLES['quill_cane'] = [['quill', "May I approach?"], ['quill', "Point of order."]]
BUBBLES['quill_papers'] = [['quill', "You have been served."], ['quill', "Sign here. And here. And here."]]
BUBBLES['quill_objection_harrow'] = [['harrow', "OBJECTION!"], ['quill', "Sustained."]]
BUBBLES['quill_objection_stone'] = [['stone', "OBJECTION!"], ['quill', "Thank you, Mr. Stone."]]
BUBBLES['quill_filed_harrow'] = [['harrow', "I appear to be under H."]]
BUBBLES['quill_filed_stone'] = [['stone', "It's dark in S, Mr. Quill."]]
BUBBLES['quill_out_harrow'] = [['harrow', "I rest... my case."]]
BUBBLES['quill_out_stone'] = [['stone', "No further... questions."]]
BUBBLES['quill_retainer_harrow'] = [['quill', "Your retainer, Mr. Harrow. Do get up."]]
BUBBLES['quill_retainer_stone'] = [['quill', "Your retainer, Mr. Stone. You're on the clock."]]
BUBBLES['quill_paid_harrow'] = [['harrow', "Much obliged. Where were we?"]]
BUBBLES['quill_paid_stone'] = [['stone', "Refreshed, Mr. Quill."]]
BUBBLES['quill_burst_harrow'] = [['quill', "That was petty cash!"], ['harrow', "No fee, no feet."]]
BUBBLES['quill_burst_stone'] = [['quill', "That was petty cash!"], ['stone', "Then I'll lie here."]]
BUBBLES['quill_shelf'] = [['quill', "My precedents!"]]
BUBBLES['quill_half'] = [['quill', "I shall be billing you for this."]]
BUBBLES['quill_down_twins'] = [['harrow', "We bill by the hour."], ['stone', "That was the hour."]]
TOASTS['quill_crank'] = "Stand in a ring at the shelves and press ACTION."
TOASTS['quill_envelope'] = "A white envelope wakes a twin. Get to Quill first."

SCENES['quill_intro'] = [
    ('do', "Boss trigger x 560. Quill waits at (760, 270) facing west, Harrow at (720, 250), Stone at (800, 290), hands folded. "
           "Nico stops at (600, 270) facing east. The last paper snow comes down. Camera on x 700. Autosave before it."),
    ('set', 'quill_intro_seen'),
    ('say', 'quill_intro'),
    ('if', 'fell_paid', [
        ('do', "Quill takes a folded slip from his waistcoat, reads it with pleasure, and puts it back."),
        ('say', 'quill_intro_fell')], []),
    ('do', "Quill taps his cane on the floor once. The twins take off their jackets, fold them and hang them on the crank "
           "at x 820. Control, music boss."),
]
SCENES['quill_fight'] = [
    ('do', "State talk: one line of quill_talk at random, never the same twice running. quill_cane and quill_papers have two "
           "lines each, one at random, when he strikes or throws. The other lists here are said in order."),
    ('bubbles', 'quill_talk'), ('bubbles', 'quill_cane'), ('bubbles', 'quill_papers'),
    ('do', "State objection: the twin who steps in shouts, big and red; Quill answers half a second later."),
    ('bubbles', 'quill_objection_harrow'), ('bubbles', 'quill_objection_stone'),
    ('do', "State filed: from behind the shelf, muffled, over the waving arm. Quill touched by a shelf: quill_shelf."),
    ('bubbles', 'quill_filed_harrow'), ('bubbles', 'quill_filed_stone'), ('bubbles', 'quill_shelf'),
    ('do', "A twin at 1 health: quill_out_*. Quill bends down with the envelope: quill_retainer_*; the twin gets up: "
           "quill_paid_*; the envelope bursts: quill_burst_*. Toast quill_envelope at the first one, quill_crank after 12 s "
           "without a crank. Half health, once: quill_half."),
    ('bubbles', 'quill_out_harrow'), ('bubbles', 'quill_out_stone'), ('bubbles', 'quill_retainer_harrow'),
    ('bubbles', 'quill_retainer_stone'), ('bubbles', 'quill_paid_harrow'), ('bubbles', 'quill_paid_stone'),
    ('bubbles', 'quill_burst_harrow'), ('bubbles', 'quill_burst_stone'), ('bubbles', 'quill_half'),
]

LINES['quill_defeat_1'] = [
    ['quill', 'neutral', "You looked under L. Everybody looks under L. It's under C. It never lapsed, by the way. Nobody asked."],
    ['nico', 'surprised', "'A. CRANE & DAUGHTER, 1928, and whoever keeps the lamps after them.' ...That's Birdie."],
]
LINES['quill_defeat_2'] = [
    ['nico', 'happy', "It's for you."],
    ['tess', 'neutral', "You shook my hand at my mother's funeral."],
    ['quill', 'neutral', "I shake everyone's hand. It's billable."],
    ['tess', 'angry', "The deed you gave me says December. The one in your tunnel says February. She'd been dead three weeks."],
    ['quill', 'neutral', "We like to have a spare."],
    ['tess', 'neutral', "...Nico. Is there anything heavy near him?"],
    ['nico', 'happy', "I already used it."],
]
SCENES['quill_defeat'] = [
    ('do', "Quill is down. Flags, key and note first; the twins are swapped for two townspeople at (720, 250) and (800, 290) "
           "and put their jackets back on, while Quill sits down among his papers at (780, 276), one shoe off."),
    ('set', 'boss_quill'), ('set', 'item pier_licence'), ('set', 'note a4_licence'),
    ('bubbles', 'quill_down_twins'),
    ('do', "Control off. Quill points with his cane at a drawer under the crank x 820, letter C. Nico goes to (836, 250), "
           "opens it and takes out one yellow sheet with a lamp and a horse on it. Camera on x 830."),
    ('say', 'quill_defeat_1'),
    ('do', "The card with the four stamps comes up: LICENSED turns red, thump. In the silence after it the black telephone on "
           "the clerk's desk, x 880, rings. All four look at it. Quill reaches out for it; Nico is quicker, lifts the "
           "receiver, listens for a second and holds it down to Quill at arm's length (pose offer)."),
    ('say', 'quill_defeat_2'),
    ('do', "Quill looks up at the shelf that has rolled over his other shoe. Nico puts the receiver back to his own ear. "
           "a4_missing follows without a cut."),
]
BUBBLES['a4_missing'] = [
    ['price', "It's Price. There's a shelf up there marked MISSING. What's the handwriting like?"],
    ['nico', "Angry."],
    ['price', "That's my handwriting. That's my whole year."],
    ['price', "Vale, whatever you do, don't go up tho-"],
    ['nico', "Go up where?"],
]
SCENES['a4_missing'] = [
    ('do', "Flag at the first bubble. Control is back. The cord has got into the shredder, x 960: the telephone slides along "
           "the floor from x 880 to x 950, with little jerks, slowly enough to arrive together with her last word (about 13 s), "
           "and Price's words hang over it, not over Nico. "
           "Nico may walk about; MISSING is at x 210. Walking up to the private stairs, x 1040, ends the call at once."),
    ('set', 'a4_line_dead'),
    ('bubbles', 'a4_missing'),
    ('do', "Her last word goes in with the telephone: a crunch, a last ring, chopped small. A dead receiver hangs out of the "
     "shredder from now on. Before 'Go up where?' one second of nothing; the lamp over the door PRIVATE, x 1040, is the only "
     "thing in the room that still hums."),
]

# ---------------------------------------------------------------- up_crown

LINES['a4_crown_sofa'] = [
    ['georgina', 'neutral', "Mr. Vale. Do sit. Everyone is afraid of the sofa."],
    ['nico', 'surprised', "You're the lady from the steps."],
]
NAMES['a4_crown_sofa'] = OD([('georgina', "The lady")])
LINES['a4_crown_1'] = [
    ['georgina', 'neutral', "Georgina Crane. I only use the initials on paper."],
    ['nico', 'neutral', "We thought you were a building."],
    ['georgina', 'happy', "I own forty. People do confuse us."],
]
LINES['a4_crown_fell_arrested'] = [['georgina', 'neutral', "The roses are tired. Ambrose did the flowers. He's away."]]
LINES['a4_crown_fell_exposed'] = [['georgina', 'neutral', "The roses are tired. Ambrose did them beautifully... until your girl read him out on the radio."]]
LINES['a4_crown_fell_paid'] = [['georgina', 'happy', "Ambrose does the flowers. He says you can be reasoned with."]]
LINES['a4_crown_fell_none'] = [['georgina', 'neutral', "You're looking at the roses. Ambrose does the flowers."]]
LINES['a4_crown_2'] = [
    ['georgina', 'neutral', "People say you can't go home again. Of course you can. You make an offer."],
]
LINES['a4_crown_3'] = [
    ['georgina', 'sad', "Number twelve. I was twelve when we left, on the 6:15. Forty years to buy her back, and she doesn't go round any more."],
    ['nico', 'neutral', "I left on that bus too, lady. I came back. You know what it cost me? Bus fare."],
    ['georgina', 'neutral', "Here is my offer. Number forty-one stays: shop, girl, little aerial. The pier stays dark, and she never hears why."],
    ['georgina', 'neutral', "You've kept one secret for her own good. You're good at it."],
    ['nico', 'angry', "That was Rook."],
    ['georgina', 'neutral', "Victor carried it. The wording was mine."],
    ['nico', 'angry', "Where's your phone?"],
    ['georgina', 'neutral', "I had it taken out. The nearest is in the staff kitchen. You'll get as far as the door, and think of something kinder."],
    ['nico', 'neutral', "Time me."],
]
SCENES['a4_crown'] = [
    ('do', "Event at x 200. No music at all; far below, traffic. No lamp in the room: the city through the glass wall, x "
           "480-960, is the light, with one black gap in it. A courier job still running ends here without penalty. The "
           "stairs, x 90, are shut until the end. Control off."),
    ('do', "Georgina Crane sits on the white sofa at (400, 236), cream coat, horse brooch, looking at the city; a vase of "
           "white roses on a low table at x 440. She does not turn round until she says his name. Nico stops at (300, 270), "
           "facing east. After 'the sofa' he looks at it, then at his jeans, and stays standing. Camera on x 360."),
    ('say', 'a4_crown_sofa'),
    ('do', "She holds out a hand, without the white glove, and he does not take it. From here on the plate says Georgina Crane."),
    ('say', 'a4_crown_1'),
    ('do', "He looks at the roses. (Wilted if Fell is gone, fresh if not.) She turns one the right way round."),
    ('if', 'fell_arrested', [('say', 'a4_crown_fell_arrested')], [
        ('if', 'fell_exposed', [('say', 'a4_crown_fell_exposed')], [
            ('if', 'fell_paid', [('say', 'a4_crown_fell_paid')], [('say', 'a4_crown_fell_none')])])]),
    ('say', 'a4_crown_2'),
    ('do', "She gets up and walks along the glass to the golden horse, unhurried, and stops at (744, 238) facing west, one hand on "
     "its neck. Control: Nico walks after her himself, the whole city beside him. At x 640 the second half starts. (If the "
     "game is closed before that, the scene starts again from the sofa.)"),
    ('set', 'a4_crown_seen'),
    ('do', "Control off. Nico at (650, 262), facing east. Camera on x 690, a little closer, so that the black gap in the city "
           "stands between their two heads."),
    ('say', 'a4_crown_3'),
    ('do', "After 'The wording was mine' nothing for two seconds; the red lamp on the roof edge goes on, off, on. On 'Time "
           "me.' he is already turning round. She does not look after him, she looks at the gap. Stage a4_tell, autosave, "
           "control, and in the same moment the clock starts: YOU HAVEN'T TOLD HER 0:00. All of this also when skipped."),
    ('set', 'stage a4_tell'),
]

# ---------------------------------------------------------------- the run, a4_tell

HUD['tell_clock'] = "YOU HAVEN'T TOLD HER"
HUD['tell_way'] = "Kitchen phone: DELIVERIES, on the plaza."

BUBBLES['run_crown'] = [['georgina', "Do mind the steps, Mr. Vale."]]
BUBBLES['run_archive'] = [['harrow', "Kitchen phone. Across the plaza."], ['stone', "No charge."]]
BUBBLES['run_lobby_1'] = [['desk', "Kitchen, sir. Across the plaza."]]
BUBBLES['run_lobby_2'] = [['tuck', "The revolving door sticks, sir. Push."]]
BUBBLES['run_plaza_1'] = [['desk', "The fairway is clear, sir."]]
BUBBLES['run_plaza_2'] = [['desk', "The door with the light on, sir."]]
BUBBLES['run_wrong_way'] = [['desk', "The car is full of cake, sir."]]

SCENES['a4_tell'] = [
    ('do', "The run. Nobody fights, nobody stands in his way, every line is said while he passes and each only once. HUD: the "
           "clock counts up, tell_clock with the time, under it small tell_way. It counts play only: it stands still "
           "in menus, scenes and while a room loads. {told} is what it shows at the first box of the call."),
    ('do', "up_crown, on the way to the stairs, x 90; she speaks to the window:"),
    ('bubbles', 'run_crown'),
    ('do', "up_archive, from x 1040 to x 90. The dead receiver swings at x 930. The twins stand at x 700, collect Quill's "
           "papers and point west without looking up:"),
    ('bubbles', 'run_archive'),
    ('do', "up_lift: a4_lift_down, 5 s. Nico stops at (600, 280) and looks at the dial. Walter starts walk_me_west; after "
           "his last line he plays it at double speed. Bell, the door at x 90 opens by itself."),
    ('bubbles', 'a4_lift_down'),
    ('do', "up_lobby, picture 'late', forty red lamps blinking. A doorman at x 1080 holds the rope aside, Tuck sits on a white "
           "sofa at x 860 with his napkin still in and points at the front doors:"),
    ('bubbles', 'run_lobby_1'), ('bubbles', 'run_lobby_2'),
    ('do', "up_plaza, picture 'late': fountain off, half the tower dark. A caddy at x 1740 lifts his cap; an umbrella man at "
           "x 1400 holds his umbrella over Nico for three steps. The only light is the door DELIVERIES, x 1240, and behind it "
           "a telephone is ringing, louder the nearer he comes. West of x 900 run_wrong_way."),
    ('bubbles', 'run_plaza_1'), ('bubbles', 'run_plaza_2'), ('bubbles', 'run_wrong_way'),
]

LINES['a4_phone_1'] = [
    ['tess', 'neutral', "Vale? Floor 31 went dead on me. I've been calling every phone in that building."],
    ['nico', 'neutral', "G.C. is Georgina Crane. It's Rook's deal again. You keep the shop, the street goes, and I don't tell you why."],
    ['tess', 'neutral', "How long have you known?"],
]
LINES['a4_phone_fast'] = [
    ['nico', 'neutral', "{told}. I ran."],
    ['tess', 'happy', "...Personal best."],
]
LINES['a4_phone_mid'] = [
    ['nico', 'neutral', "{told}. I ran."],
    ['tess', 'happy', "...Still a personal best. Breathe, Nico."],
]
LINES['a4_phone_slow'] = [
    ['nico', 'sad', "{told}. I walked some of it."],
    ['tess', 'neutral', "That's not two years."],
    ['nico', 'neutral', "No."],
]
LINES['a4_phone_2'] = [
    ['tess', 'neutral', "What did you say to her?"],
    ['nico', 'neutral', "'Where's your phone?'"],
    ['nico', 'neutral', "And there's a man in the elevator who plays our song."],
    ['tess', 'surprised', "...Say that one again."],
]
LINES['a4_phone_fell'] = [
    ['nico', 'sad', "One more. I took six hundred dollars from Fell. Before the fence."],
    ['tess', 'sad', "...That one's late."],
    ['tess', 'neutral', "Give it to Ray's wife."],
]
LINES['a4_phone_3'] = [
    ['tess', 'neutral', "Georgina. With a G. ...Come home, I have to look at something. You can walk."],
]
BUBBLES['a4_phone_mags'] = [['mags', "I heard nothing. Eat something on the way."]]

SCENES['a4_phone'] = [
    ('do', "Event at x 500 in int_kitchen, by itself. The wall phone, x 560, is ringing. Flag first, clock off. Nico goes to "
           "(548, 262), facing east, takes the receiver (pose phone) and has to breathe twice before he can say a word. Mags "
           "at (400, 246) turns her back and polishes a pan that is clean. The plates go round on their rail. Camera centre x "
           "520, zoom 1.2; no music, only the kitchen."),
    ('set', 'a4_told'),
    ('say', 'a4_phone_1'),
    ('do', "One plate goes all the way past, x 320 to 480. That long."),
    ('if', 'told<45', [('say', 'a4_phone_fast')], [
        ('if', 'told<120', [('say', 'a4_phone_mid')], [('say', 'a4_phone_slow')])]),
    ('say', 'a4_phone_2'),
    ('if', 'fell_paid', [
        ('do', "He turns to the wall. The $600 leave his money (never more than half of it)."),
        ('say', 'a4_phone_fell')], []),
    ('say', 'a4_phone_3'),
    ('do', "Click. He hangs up very carefully. Mags puts a paper bag into his hand without turning round."),
    ('bubbles', 'a4_phone_mags'),
    ('do', "Fade. Load int_records, spawn south (85, 330), stage still a4_tell. Control."),
]

LINES['a4_tell_here_1'] = [
    ['nico', 'neutral', "G.C. is Georgina Crane. It's Rook's deal again. You keep the shop, the street goes, and I don't tell you why."],
    ['tess', 'neutral', "How long have you known?"],
    ['nico', 'neutral', "{told}. I ran."],
    ['tess', 'happy', "You ran. Past a perfectly good phone."],
    ['nico', 'neutral', "And there's a man in the elevator who plays our song."],
    ['tess', 'surprised', "...Say that one again."],
]
SCENES['a4_tell_here'] = [
    ('do', "Only if a save ever puts him in front of Tess in stage a4_tell without a4_told: starts when he is within 120 u of "
           "her, wherever that is. Flag first, clock off. Both face each other, 40 u apart. He is out of breath. "
           "Camera on the two, zoom 1.15, the music down to a third."),
    ('set', 'a4_told'),
    ('say', 'a4_tell_here_1'),
    ('if', 'fell_paid', [('say', 'a4_phone_fell')], []),
    ('do', "In int_records a4_frame follows when he comes to x 560; anywhere else fade to int_records, spawn south."),
]

LINES['a4_frame_1'] = [
    ['tess', 'neutral', "That's me. T, every birthday, till I was fourteen. Now look at the other side."],
    ['nico', 'surprised', "G. 1933 to '39."],
    ['tess', 'neutral', "I thought it was a boy called Gee. I was jealous of him."],
    ['nico', 'neutral', "Not Gee. G.C."],
]
LINES['a4_frame_2'] = [
    ['dot', 'neutral', "That's Georgie Crane. She had pancakes the morning she left."],
    ['tess', 'surprised', "You KNEW?"],
    ['dot', 'neutral', "Nobody asked me, hon. You asked a policewoman."],
]
LINES['a4_frame_3'] = [
    ['tess', 'sad', "...She wants my house because it's hers."],
    ['nico', 'tender', "Yours goes higher."],
    ['tess', 'neutral', "We've got till sunrise on the first. If you've got errands, run them. Then come and open a fair."],
]
HUD['a4_next_evening'] = "THE NEXT EVENING"      # on the black, over a4_fair, TONIGHT
BUBBLES['a4_wake'] = [['nico', "...I slept through Wednesday."]]
SCENES['a4_frame'] = [
    ('do', "int_records at night, the shop dark, one lamp at the back. Tess is not behind the counter: she stands at (590, 240) "
           "by the frame of the back door, x 588, denim, a torch in her hand, facing the wood. Nico has control and walks "
           "there; event at x 560. Flag and note first."),
    ('set', 'a4_frame_seen'), ('set', 'note a4_gc'), ('set', 'stage a4_fair'),
    ('do', "Control off. Nico at (556, 246), facing east. Camera on x 570, close. The torch shows pencil marks: T. 1969 to '79, "
           "up to her shoulder; under them, under old paint, G. 1933 to '39, up to her elbow. For the first two boxes both look at "
           "the wood, and the marks are shown large in a round picture."),
    ('say', 'a4_frame_1'),
    ('do', "Light from the street: Dot has come in through the front, x 85, a plate under foil in her hand (she sent one "
           "sandwich, she brings the second). She walks to (516, 262) and reads the marks past them, without her glasses."),
    ('say', 'a4_frame_2'),
    ('do', "Nobody says anything. Tess puts her thumb on the lowest G. It is as high as a counter."),
    ('say', 'a4_frame_3'),
    ('do', "On 'Yours goes higher' he has the flat of his hand on the topmost T; she looks at the hand, not at him. Dot puts "
           "the plate on the counter, x 400, and goes. They hold each other, and the picture goes dark. On the black HUD "
           "a4_next_evening and a4_fair (which is then not said again at the arch); autosave. The light comes back with a low sun: he "
           "wakes in the armchair, x 500, she has gone ahead."),
    ('set', 'a4_tonight_seen'),
    ('bubbles', 'a4_wake'),
]

# ---------------------------------------------------------------- side jobs: Velvet Street

LINES['velvet1_offer'] = [
    ['odette', 'neutral', "Forty windows over there. On, off, on, all in the same second. Not one of them is having an evening."],
    ['nico', 'neutral', "Who switches them?"],
    ['odette', 'neutral', "A clock. A man comes on Thursdays to dust it."],
    ['odette', 'happy', "I have four lamps and no two match. Put them in four of those windows. I want to see this street blink out of turn."],
    ['nico', 'surprised', "The houses aren't locked?"],
    ['odette', 'neutral', "Who'd steal nothing?"],
]
LINES['velvet1_wait'] = [['odette', 'neutral', "Four lamps, four white windows. Not the brick ones. The brick ones have people in them."]]
LINES['velvet1_return'] = [
    ['odette', 'happy', "Look at that. A goose, a ship and a fringe, all out of step. You could have an argument in there now."],
    ['nico', 'happy', "You miss the arguments?"],
    ['odette', 'neutral', "Through these walls? Every word."],
]
TOASTS['velvet1_lamp_1'] = "A brass goose with a bulb in it. No. 10 looks embarrassed, then pleased."
TOASTS['velvet1_lamp_2'] = "A lamp with a fringe. The curtain has never met a fringe."
TOASTS['velvet1_lamp_3'] = "A reading lamp with a bent neck. It looks busy already."
TOASTS['velvet1_lamp_4'] = "A ship in a bottle, lit from inside. It looks as if it's going somewhere."
BUBBLES['velvet1_fight'] = [
    ['desk', "The windows are arranged, sir."],
    ['nico', "Not any more."],
]
SCENES['velvet1'] = [
    ('do', "Odette at (1010, 236). Offer, key window_lamp. Four marks at the windows x 830, 1110, 1290 and 1470, y 222: ACTION "
           "puts a lamp on the sill (toasts velvet1_lamp_1 to velvet1_lamp_4 go with the windows, west to east; the goose is "
           "Mr. Osei's) and that window leaves the common beat."),
    ('say', 'velvet1_offer'),
    ('do', "At the third window, whichever it is, 2B 1F 1W come from both sides before the lamp is lit; it lights when they "
           "are down."),
    ('bubbles', 'velvet1_fight'),
    ('do', "Back at Odette. Behind him the forty windows fall out of step for good, one, three, then all of them."),
    ('say', 'velvet1_return'),
]

LINES['velvet2_offer'] = [
    ['odette', 'neutral', "Three families. Greyline moved them somewhere nicer. That's all the letter said. 'Somewhere nicer.' No address."],
    ['odette', 'neutral', "So I kept their mail. I only read one. It was open."],
    ['nico', 'surprised', "It was open?"],
    ['odette', 'happy', "It was when I'd finished."],
    ['odette', 'neutral', "Mr. Osei eats at the Yard Canteen. Mrs. Lind is at Benny's, hitting something. Mr. Baptiste is at the arcade."],
    ['odette', 'neutral', "Take them their letters. Tell them there's a lamp on."],
]
LINES['velvet2_wait'] = [['odette', 'neutral', "Osei at the Yard Canteen, Lind at Benny's, Baptiste at the Starlight Arcade. The bus stops right there."]]
LINES['velvet2_osei'] = [
    ['nico', 'neutral', "Mail, Mr. Osei. From Velvet Street."],
    ['osei', 'surprised', "Somewhere nicer, they said. I live over a forge. The cups walk."],
    ['nico', 'neutral', "There's a lamp on in your window. It's a goose."],
    ['osei', 'happy', "Then somebody had better be in. Coat, hat, metronome. There. I'm packed."],
]
LINES['velvet2_lind'] = [
    ['nico', 'neutral', "Mrs. Lind? Velvet Street says there's a lamp on."],
    ['lind', 'neutral', "Somewhere nicer. It's over a bowling alley. Ten pins, every night, till two. So I come here and hit back."],
    ['nico', 'neutral', "Can you pack?"],
    ['lind', 'happy', "I've got two bags here. One's been packed since March. The other one's Benny's."],
]
LINES['velvet2_baptiste'] = [
    ['nico', 'neutral', "Mr. Baptiste? There's a letter. And a lamp on."],
    ['baptiste', 'neutral', "Somewhere nicer. I'm sixty-eight and I live above a pinball hall. I hold the record. I hate it."],
    ['nico', 'happy', "Odette says come home."],
    ['baptiste', 'happy', "Let me lose this ball. ...There. Packed."],
]
LINES['velvet2_return'] = [
    ['nico', 'happy', "They're coming home. All three."],
    ['odette', 'neutral', "Osei too? Then somebody will offer to tune that piano. Nobody is to tune that piano."],
    ['odette', 'happy', "Now we need a van. Come by when you have an evening. And elbows."],
]
SCENES['velvet2'] = [
    ('do', "Odette at (1010, 236), three envelopes, key velvet_mail. The other three are townspeople while the job runs: Mr. "
           "Osei on the stool in int_canteen (200, 296), Mrs. Lind at the punching bag in int_rec (140, 300), Mr. Baptiste at "
           "the machines in int_arcade (620, 300). Any order. Each walks out of the south door after his last word."),
    ('say', 'velvet2_offer'), ('say', 'velvet2_osei'), ('say', 'velvet2_lind'), ('say', 'velvet2_baptiste'),
    ('say', 'velvet2_return'),
]

LINES['velvet3_offer'] = [
    ['odette', 'neutral', "Three families, one van, one piano. And here come the gloves, to say the lift is for guests."],
    ['nico', 'neutral', "There's no elevator in these houses."],
    ['odette', 'happy', "I told them that. They've gone to look it up."],
    ['odette', 'neutral', "Keep them off the van till everything's inside."],
]
LINES['velvet3_wait'] = [['odette', 'neutral', "The van's still half full and the gloves are still at the door. Have another go at them."]]
BUBBLES['velvet3_start'] = [['desk', "The lift is for guests, sir."], ['nico', "There IS no lift!"]]
BUBBLES['velvet3_30'] = [['lind', "I've got the heavy end! You hit somebody!"]]
BUBBLES['velvet3_60'] = [['baptiste', "Left! The other left! Mind the lamp!"]]
BUBBLES['velvet3_90'] = [['osei', "Gently! She's never been in tune, but she's never been DROPPED!"]]
LINES['velvet3_return_1'] = [['odette', 'neutral', "Hush. Listen."]]
LINES['velvet3_return_2'] = [
    ['odette', 'happy', "There it is. There's the wrong note."],
    ['nico', 'happy', "That's terrible."],
    ['odette', 'happy', "That's Sunday."],
]
HUD['velvet3_meter'] = "MOVED IN"
SCENES['velvet3'] = [
    ('do', "The van at x 1200, back doors open to the houses. The meter fight of the murals, HUD velvet3_meter. Every third man "
           "makes for the van; the carrying stops while one is within 40 u of it. Osei, Lind and Baptiste walk to and fro "
           "between van and doors with chairs, a birdcage, at the end the piano; nobody attacks them."),
    ('say', 'velvet3_offer'),
    ('bubbles', 'velvet3_start'), ('bubbles', 'velvet3_30'), ('bubbles', 'velvet3_60'), ('bubbles', 'velvet3_90'),
    ('do', "Done: curtains, a pram, a bicycle. Back at Odette, x 1010:"),
    ('say', 'velvet3_return_1'),
    ('do', "A piano from an upper window at x 830, 5 s, a slow tune, and near the end one note that is plainly wrong. The "
           "player stops, tries again, and plays it wrong again. Odette nods."),
    ('say', 'velvet3_return_2'),
]

LINES['velvet4_offer'] = [
    ['odette', 'neutral', "Your mechanic had that brass line up by lunch. Two hundred yards. It went around my stoop like I was a puddle."],
    ['odette', 'neutral', "Now it's a heap, and somebody has to say what it is. I've said plenty on this street. You say."],
]
LINES['velvet4_sell'] = [['odette', 'happy', "Three hundred dollars. Do you know what they paid to put it down? Buy yourself a coat that shuts."]]
LINES['velvet4_numbers'] = [['odette', 'happy', "No two the same size. I was firm with her about that. Nobody here will ever be 'the white one' again."]]
LINES['velvet4_hopscotch'] = [['odette', 'happy', "One to ten, in solid brass. It's still a line. Only now you have to hop."]]
LINES['velvet4_done'] = [
    ['odette', 'neutral', "Here. Plum wool. I knit these at people. This one I knitted at you."],
    ['nico', 'happy', "It fits."],
    ['odette', 'neutral', "Of course it fits. I've been looking at you for days."],
]
LINES['velvet4_wait'] = [['odette', 'neutral', "That brass isn't going to decide for itself. It's tried."]]
SCENES['velvet4'] = [
    ('do', "Odette at (1010, 236), a heap of brass strip at x 940 where the line used to begin its bend."),
    ('ask', 'velvet4_offer', ["Sell it for scrap. ($300)", "House numbers. Mara can cut them.", "Leave it for the hopscotch."]),
    ('do', "Half a second of black, no more, then the result can be seen: nothing at all; twelve brass numbers beside twelve "
           "doors; a grid of ten brass squares in the pavement at x 780, with the old chalk inside it."),
    ('do', "Say the one that was chosen:"),
    ('say', 'velvet4_sell'), ('say', 'velvet4_numbers'), ('say', 'velvet4_hopscotch'),
    ('say', 'velvet4_done'),
]

# ---------------------------------------------------------------- side job: the trolley

LINES['trolley_offer'] = [
    ['mags', 'neutral', "Twelve cleaners, every night. They mop up after dinner. Nobody has ever once brought them any."],
    ['nico', 'neutral', "And tonight?"],
    ['mags', 'happy', "Tonight there's soup, the gloves are lying down, and I've found myself a plumber with two arms."],
    ['mags', 'neutral', "Across the plaza, through the doors, the table by the elevators. One wheel has opinions. Don't let it tip."],
]
LINES['trolley_wait'] = [['mags', 'neutral', "Soup doesn't walk, plumber. Across the plaza, into the Atrium. Gently."]]
LINES['trolley_tip'] = [['mags', 'neutral', "I heard that from in here. There's another pot. There's always another pot."]]
LINES['trolley_done'] = [
    ['narrator', 'neutral', "Twelve mops go down. Nobody says a word until the second spoon."],
    ['porter', 'surprised', "Is there a thirteenth bowl? ...It isn't lemon, is it?"],
    ['nico', 'happy', "It's soup."],
    ['porter', 'happy', "Thank heaven."],
]
BUBBLES['trolley_start'] = [['nico', "Table for twelve."]]
BUBBLES['trolley_plaza'] = [['desk', "Soup is served from the left, sir."]]
BUBBLES['trolley_half'] = [['nico', "Easy. Easy. ...That wheel does have opinions."]]
BUBBLES['trolley_lobby'] = [['desk', "That trolley is for guests, sir."], ['nico', "So are they. Tonight."]]
SCENES['trolley'] = [
    ('do', "Escort code. The trolley stands at (1270, 262) outside DELIVERIES on the plaza, steam, a ladle, twelve bowls that "
           "chatter. It rolls east on its own while Nico is within 90 u, to the tower doors, then in up_lobby from x 60 to the "
           "table at x 1100. Every blow it takes tips it a little further; bowls chatter louder."),
    ('say', 'trolley_offer'),
    ('bubbles', 'trolley_start'), ('bubbles', 'trolley_plaza'), ('bubbles', 'trolley_half'), ('bubbles', 'trolley_lobby'),
    ('do', "Tipped over: soup on the granite, half a second of silence, trolley_tip, back to the kitchen door."),
    ('say', 'trolley_tip'),
    ('do', "Arrived: twelve cleaners in blue at a table with a white cloth, x 1040-1160, y 236, mops against the lift doors, "
           "and at the end of it the porter with the cake, holding a spoon."),
    ('say', 'trolley_done'),
]

# ---------------------------------------------------------------- things to look at

LOOKS['line'] = [['', "PROPERTY LINE. Somebody has drawn a hopscotch grid across it."]]
LOOKS['pond'] = [['', "WATER BY APPOINTMENT. There are no ducks. They didn't call ahead."]]
LOOKS['display'] = [['', "A velvet bench. FOR DISPLAY. Nobody has ever found out of what."]]
LOOKS['founders'] = [
    ['a4_crown_seen', "THE FOUNDERS. The empty oval is hers. She never sat for it."],
    ['', "THE FOUNDERS. Three bronze heads and one empty oval. The plate under it says G.C."],
]
LOOKS['bell'] = [
    ['a4_lobby_clear', "One clear note. Nobody comes. Best service they've had all year."],
    ['a4_cake_done', "PLEASE RING FOR ANYTHING. The bellhop would rather you didn't."],
    ['', "PLEASE RING FOR ANYTHING. You have both arms full."],
]
LOOKS['lift_button'] = [
    ['a4_lift_done', "CLOSE. The doors have seen enough of you for one evening."],
    ['', "CLOSE. The shiniest button in the building. Nobody has ever pressed it."],
]
LOOKS['missing'] = [
    ['!a4_line_dead', "MISSING. One long shelf of police files. Somebody has signed for every one of them."],
    ['', "Every police file that ever got lost. The newest ones are in Price's handwriting. It looks angry."],
]
LOOKS['crank1'] = [['boss_quill', "A to G. The handle says HANDLE WITH CARE. The shelf went for a walk anyway."]]
LOOKS['crank2'] = [['boss_quill', "Forty-nine photographs of Kettle Street, one a year. All taken from the bus stop."]]
LOOKS['crank3'] = [['boss_quill', "Two hooks, no jackets. The drawer marked C is still open."]]
LOOKS['bin'] = [
    ['!a4_box_henderson', 'bin_henderson'],
    ['!a4_box_odette', 'bin_odette'],
    ['!a4_box_strand', 'bin_strand'],
    ['!a4_box_benny', 'bin_benny'],
    ['!a4_box_spoon', 'bin_spoon'],
    ['!a4_box_precinct', 'bin_precinct'],
    ['', "Paper snow. Six names came in here, and all six are getting out again."],
]
LOOKS['horse12'] = [['', "No. 12. The gold is worn off where a child's knees go."]]
LOOKS['kitchen_phone'] = [
    ['a4_told', "OUTSIDE LINE. The receiver still smells of soup and running."],
    ['', "STAFF CALLS, OUTSIDE LINE. Under it, in pencil: YOUR MOTHER WOULD LIKE TO HEAR FROM YOU."],
]

# ---------------------------------------------------------------- what people say, evening 2 (table 8.1)

LINES['dot_a4_2'] = [['dot', 'neutral', "Greyline's been on hold with that girl since six, hon. I sent her a sandwich."]]
LINES['tess_a4_2'] = [['tess', 'neutral', "Go on up. I'll be on the phone to them. All of them."]]
LINES['mara_a4_2_before'] = [['mara', 'neutral', "There's a car on that hill with a very nice motor. I'm going up for a look. With a toolbox."]]
LINES['mara_a4_2'] = [['mara', 'angry', "I saw their model. There's a tiny ramp where Dot is."]]
LINES['eli_a4_2'] = [['eli', 'neutral', "I kept their books. They file everything. That's how you get them."]]
LINES['jett_a4_2_before'] = [['jett', 'happy', "My nana's at number twelve, Velvet Street. Plum door. She'll say something about your shoes."]]
LINES['jett_a4_2'] = [['jett', 'happy', "You met Nana? Did she feed you? No? She's deciding."]]
LINES['benny_a4_2'] = [['benny', 'neutral', "Read that note again, kid. He was always better with a pencil."]]
LINES['price_a4_2'] = [['price', 'neutral', "If you get upstairs, look for a shelf with my files on it."]]
LINES['price_a4_2_after'] = [['price', 'happy', "We got cut off. I said don't go up those stairs. ...You went up those stairs."]]
LINES['alvarez_a4_2'] = [['alvarez', 'neutral', "Biscuit won't walk past that gate. He sits down and looks at the sea."]]
LINES['gus_a4_2'] = [['gus', 'neutral', "Low water at ten. That pier's got legs like a heron."]]

CHAT['dot'] = [{'if': EVENING_2, 'say': 'dot_a4_2'}]
CHAT['tess'] = [
    {'if': 'stage==a4_tell & !a4_told', 'say': 'a4_tell_here_1'},
    {'if': 'stage==a4_uptown | stage==a4_tower', 'say': 'tess_a4_2'},
]
CHAT['mara'] = [
    {'if': 'stage==a4_uptown & !a4_model_seen', 'say': 'mara_a4_2_before'},
    {'if': EVENING_2, 'say': 'mara_a4_2'},
]
CHAT['eli'] = [{'if': EVENING_2, 'say': 'eli_a4_2'}]
CHAT['jett'] = [
    {'if': EVENING_2 + ' & a4_nana_met', 'say': 'jett_a4_2'},
    {'if': EVENING_2, 'say': 'jett_a4_2_before'},
]
CHAT['benny'] = [{'if': EVENING_2, 'say': 'benny_a4_2'}]
CHAT['price'] = [
    {'if': EVENING_2 + ' & a4_line_dead', 'say': 'price_a4_2_after'},
    {'if': EVENING_2, 'say': 'price_a4_2'},
]
CHAT['alvarez'] = [{'if': EVENING_2 + ' & quest:dog=done', 'say': 'alvarez_a4_2'}]
CHAT['gus'] = [{'if': EVENING_2, 'say': 'gus_a4_2'}]

# New people. Offers and reminders of their jobs go above these rows.
LINES['odette_a4_2'] = [['odette', 'neutral', "Jett called. He wants to know if I've fed you. I said you look late, not hungry."]]
LINES['odette_a4_3'] = [['odette', 'neutral', "There's a fair, I hear. I'm not leaving this house for it. Tell it I'll wave."]]
LINES['odette_velvet3'] = [['odette', 'happy', "Sundays at four. He's never late and he's never right."]]
LINES['odette_velvet4'] = [['odette', 'happy', "That cardigan was knitted straight. Do it a favor and stand up in it."]]
CHAT['odette'] = [
    {'if': 'quest:velvet4=done', 'say': 'odette_velvet4'},
    {'if': 'quest:velvet3=done', 'say': 'odette_velvet3'},
    {'if': EVENING_2, 'say': 'odette_a4_2'},
    {'if': 'stage>=a4_fair & !act4_done', 'say': 'odette_a4_3'},
]
LINES['walter_a4_2'] = [['walter', 'neutral', "Up or down, sir? It's always been one or the other."]]
NAMES['walter_a4_2'] = OD([('walter', "The pianist")])
CHAT['walter'] = [{'if': '!quest:harold3=done', 'say': 'walter_a4_2'}]
LINES['mags_a4_1'] = [['mags', 'neutral', "My youngest was a Chain Dog. Was. He folds napkins now. You should see the edges."]]
LINES['mags_a4_ring'] = [['mags', 'neutral', "It's been ringing since the lights went. I don't pick it up. It isn't for me."]]
LINES['mags_a4_told'] = [['mags', 'happy', "Forty years of kitchens. I've seen plenty of men run out of one. Never saw one run in."]]
LINES['mags_trolley'] = [['mags', 'happy', "Twelve bowls came back licked. First clean plates I ever got from upstairs."]]
CHAT['mags'] = [
    {'if': 'stage==a4_tell & !a4_told', 'say': 'mags_a4_ring'},
    {'if': 'quest:trolley=done', 'say': 'mags_trolley'},
    {'if': 'a4_told & !act4_done', 'say': 'mags_a4_told'},
    {'if': '!a4_told', 'say': 'mags_a4_1'},
]

# ---------------------------------------------------------------- shut doors and running fights

LOCKS['up_velvet v1'] = "\"Residents only, sir.\""
LOCKS['up_velvet v2'] = "He's walking to Odette's door!"
LOCKS['up_velvet a4_nana'] = "Somebody is unlocking a plum door."
LOCKS['up_incline a4_ride'] = "The gates are shut until the top."
LOCKS['up_plaza west'] = "\"The car is full of cake, sir.\""
LOCKS['up_plaza p2'] = "\"Do mind the water feature.\""
LOCKS['up_plaza p3'] = "\"The House is not receiving, sir.\""
LOCKS['up_lobby a4_lobby'] = "\"The doors are for people who are leaving, sir.\""
LOCKS['up_lobby lift'] = "\"The lifts are for people with appointments, sir.\""
LOCKS['up_lift a4_lift'] = "Not between floors."
LOCKS['up_lift archive'] = "Not there yet. The pianist turns a page."
LOCKS['up_archive a4_paper'] = "Those boxes first!"
LOCKS['up_archive stairs'] = "PRIVATE. The lettering is very sure of itself."
LOCKS['up_crown a4_crown'] = "\"Do stay a moment longer, Mr. Vale.\""

NOTES = [
    "The dialogue box shows plain text only, so the plan's *lemon* is LEMON here, as the shipped lines stress a word.",
    "NAMES: 'Walter Moss' on a plate would answer 'W. Moss' an evening early (from a4_dance_done on it is his own name). Georgina is "
    "'The lady' until she says who she is. And Stone's plate must not answer the question he refuses to answer.",
    "('if', 'told<45') and 'told<120' mean GameState.stats.a4_told in seconds. That is not a term of GameState.check().",
    "a4_crown_seen is set before a4_crown_3, not before a4_crown_1: the walk along the glass is played, and a game closed "
    "there must begin again at the sofa.",
    "quill_talk, quill_cane and quill_papers: one line at random. All other BUBBLES are said in order.",
    "LOOKS bin: reading a lost box sets its flag a4_box_<name>, for the ending line, not for the $20; the next ACTION then "
    "finds the next one.",
    "Cake guests are the sprites townb and townd (evening clothes); bubbles show no name.",
    "CHAT tess, first row: run SCENES a4_tell_here, not only the text.",
    "velvet1_wait to velvet4_wait, trolley_wait: the reminder when the giver is spoken to while the job runs.",
    "velvet4 has no flags for the choice in the plan; no later line depends on it.",
    "New faces and moods: odette neutral, happy; quill neutral, happy; harrow and stone neutral; tuck neutral; walter neutral, "
    "sad; georgina neutral, happy, sad; mags neutral, happy; porter (portrait desk) surprised, happy. osei, lind and baptiste "
    "have no portrait.",
]
