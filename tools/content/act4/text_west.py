"""Act IV, evening 1: Kettle Street, Seagate Steps, Under the Boards, the Midway, the carousel, the taffy kitchen.

The words and the stage directions of docs/ACT_FOUR.md for the stages a4_west and a4_pier. README.md says what the tables
are. Beyond that list this file has REPLACE (shipped texts that change), GANG_CALLS and GANG_SAYS (read by
act_four_data.py), TOASTS (hints and short messages), HUD (title cards and counters), LOCKS['room what'] (what a locked way
out says; the ones from the plan stand in data/*.json too, word for word) and NAMES (the name plate somebody wears in one
piece while his own name would give something away). The other two files use the same tables. check_text.py reads all three
as one script: run it after every change.

Coordinates are room units, (x, y) on the ground. "Control off" is a cutscene, "control on" means the player can walk and
fight. Where a direction does not name camera, light or music, the room's own go on.
A toast, a hint or a card is named by its id in TOASTS or HUD. Every 'set' stands before the first box, so a skipped scene
leaves the same save behind as a watched one.
"""
import collections

OD = collections.OrderedDict
NEU, HAP, ANG, SAD, SUR = 'neutral', 'happy', 'angry', 'sad', 'surprised'
EVENING_1 = 'stage==a4_west | stage==a4_pier'

REPLACE = OD()
LINES = OD()
BUBBLES = OD()
CAPTIONS = OD()
CHAT = OD()
LOOKS = OD()
SCENES = OD()
GANG_CALLS = OD()
GANG_SAYS = OD()
TOASTS = OD()
HUD = OD()
LOCKS = OD()
NAMES = OD()

# ---------------------------------------------------------------------------------------------------- the end of Act III

# Only the first row is new. The guests still slot in behind it, Tess behind "keep an eye on you two".
REPLACE['ending_diner'] = [
    ['narrator', NEU, "And one evening, the Lucky Spoon was full again."],
    ['eli', NEU, "Dot, can I get a coffee? I promise I'll drink this one."],
    ['dot', HAP, "On the house. Everything's on the house tonight."],
    ['jett', HAP, "Everything? Then I'll have one of everything."],
    ['dot', ANG, "Not you."],
    ['mara', HAP, "So, Nico. You staying this time?"],
    ['nico', HAP, "Somebody's got to keep an eye on you two."],
    ['narrator', NEU, "Nico pulls a battered clipboard out of his jacket."],
    ['nico', HAP, "Oh, Dot. Delivery. One neighborhood. Slightly dented. Sign here."],
    ['dot', NEU, "...Do I have to tip?"],
    ['nico', HAP, "First one's free."],
]

# ------------------------------------------------------------------------------------------- the first minutes of Act IV

LINES['a4_open_dot'] = [
    ['dot', NEU, "Hon, either that's the roof or somebody's nailing my door shut."],
    ['nico', NEU, "The roof just said 'pardon the noise'."],
    ['dot', ANG, "Then it's the door. Go and pardon them back."],
]
CAPTIONS['a4_open_radio'] = [
    ['tess_radio', "Kettle Street, if you're hearing hammers, that's not your radio.", 4.5],
]
CAPTIONS['a4_open_radio_met'] = [
    ['tess_radio', "And if anybody knows a man with a bicycle: tell him the bus is quicker.", 4.5],
]
CAPTIONS['a4_open_radio_plain'] = [
    ['tess_radio', "The bus still stops here. For now.", 3.5],
]

SCENES['a4_open_diner'] = [
    ('do', "Runs once, on the first frame of stage a4_west (!a4_west_seen), if the room is int_diner: straight after Act III "
           "(spawn south, (85, 330), full health) or in a finished save that was made here. In any other room SCENES "
           "a4_open_radio runs instead. Control on, nothing is locked, the room's own music."),
    ('set', 'act3_done'),
    ('set', 'a4_west_seen'),
    ('set', 'a4_band1 or a4_band2, from his level (18 to 22, 23 and up)'),
    ('do', "Card 'ACT IV / WEST' for 3 s, then card 'THREE DAYS' for 2.5 s. From the first frame there is hammering in the "
           "street: three hammers, each in its own time, dull behind the door. It goes on in a loop until a4_hammer starts."),
    ('do', "When the second card has gone, control off. Dot (380, 246) stops wiping the counter, looks up at the ceiling "
           "(look_up, 1 s), then at the door. Nico turns to her where he stands. If he has left the room by now, the three "
           "boxes are dropped."),
    ('say', 'a4_open_dot'),
    ('do', "Control on. Dot goes back to wiping, harder than before."),
]
SCENES['a4_open_radio'] = [
    ('do', "The same moment in any room but int_diner. Control on, nothing stops, nothing is locked."),
    ('set', 'act3_done'),
    ('set', 'a4_west_seen'),
    ('set', 'a4_band1 or a4_band2, from his level (18 to 22, 23 and up)'),
    ('do', "Card 'ACT IV / WEST' for 3 s, then card 'THREE DAYS' for 2.5 s. Hammering in a loop, quieter with the distance: full "
           "in oq_kettle, dull and half as loud in int_records and in the rooms next door, only just there anywhere else. When "
           "the cards have gone, a radio crackles for half a second and Tess speaks over the picture."),
    ('captions', 'a4_open_radio'),
    ('if', 'tess_met', [('captions', 'a4_open_radio_met')], [('captions', 'a4_open_radio_plain')]),
    ('do', "A click. The hammering goes on until a4_hammer starts."),
]

# ------------------------------------------------------------------------------------------------------------- oq_kettle

LINES['a4_hammer'] = [
    ['desk', NEU, "Your building closes at sunrise on the first. Do mind the step."],
    ['dot', ANG, "I've minded that step for fifty years."],
    ['nico', ANG, "That's Greyline's paper. They revoked your permits."],
    ['desk', NEU, "This isn't a permit, sir. It's an order. It was signed in '79."],
    ['nico', NEU, "I'm a courier. That's the wrong address."],
    ['desk', NEU, "Three doors and one young man, gentlemen. In any order."],
]

BUBBLES['a4_nails_suds'] = [
    ['suds', "You're nailing my dryer vent!"],
    ['desk', "It is a sealed dryer vent now, madam."],
]
BUBBLES['a4_nails_henderson'] = [
    ['henderson', "They burned one on us already."],
]
BUBBLES['a4_nails_abel'] = [
    ['abel', "Some of us are seventy-four!"],
    ['desk', "Many happy returns, sir."],
]
BUBBLES['a4_nails_garage'] = [
    ['garage_man', "Not on the garage! It's NEW!"],
    ['desk', "And very nice it is, sir."],
]
BUBBLES['a4_nails_tess'] = [['tess', "Vale! One left! He's got MY door!"]]
BUBBLES['a4_nails_dot_1'] = [['dot', "It's good paper. I'll line the pie tins."]]
BUBBLES['a4_nails_dot_2'] = [['dot', "Two. I've got a lot of pie tins."]]
BUBBLES['a4_nails_dot_3'] = [['dot', "That's the set."]]
BUBBLES['a4_nails_end'] = [
    ['dot', "There's more of them by the fence, hon."],
    ['dot', "They've formed a line. I think it's for you."],
]
BUBBLES['a4_k2'] = [
    ['desk', "One at a time, gentlemen."],
    ['nico', "Who's first?"],
    ['desk', "You are, sir. Every time."],
]

BUBBLES['a4_fence_pot'] = [
    ['dot', "Paper reads worse on an empty stomach."],
    ['dot', "I'll put a pot on, hon."],
]
LINES['a4_fence_law'] = [
    ['tess', NEU, "By-law Nine. A street that's led nowhere for nine years may be closed. They fenced off the pier in '79 and waited."],
    ['nico', SUR, "That pier's been shut since we were fourteen."],
    ['tess', HAP, "So it's rested. If it's licensed, open, lit and has patrons when that sun comes up, this street leads somewhere."],
]
LINES['a4_fence_horse'] = [
    ['price', NEU, "It's signed G.C., like Duke's list. I looked them up. Forty-one G.C.s. One is a racehorse."],
    ['nico', NEU, "What did the horse say?"],
    ['price', NEU, "He wants a lawyer."],
]
LINES['a4_fence_list'] = [
    ['price', NEU, "Duke gave me this. Every house on the street, in order. 'Empty by the first. G.C.'"],
]
LINES['a4_fence_horse_list'] = [
    ['price', NEU, "Same initials on the order. I looked them up. Forty-one G.C.s. One is a racehorse."],
    ['nico', NEU, "What did the horse say?"],
    ['price', NEU, "He wants a lawyer."],
]
LINES['a4_fence_rook'] = [
    ['price', NEU, "Rook knows which. But Greyline holds the lease on Benny's. One word from Rook and the gym's a parking lot."],
    ['price', HAP, "So he asked for a pencil."],
    ['narrator', NEU, "A page from a police notebook, in pencil: 'You keep walking east, Nico. Ask what's west.'"],
]
# she has met him, but nobody ever went up on the roof
LINES['a4_fence_cool_1'] = [
    ['tess', NEU, "You. The shop's open. That still doesn't mean you're invited."],
]
LINES['a4_fence_cool_2'] = [
    ['tess', NEU, "We're not talking. We're opening a fence."],
]
# she has not met him at all
LINES['a4_fence_nomet_pot'] = [
    ['dot', SUR, "Oh. Oh, this one needs coffee. I'll put a pot on, hon."],
]
LINES['a4_fence_nomet'] = [
    ['tess', NEU, "Nico Vale. You're two years late and you're standing on my notice."],
    ['nico', SAD, "Tess. I heard-"],
    ['tess', SAD, "Mom died. January 17th. I came home to bury her. You didn't."],
]
LINES['a4_fence_nomet_rook'] = [
    ['price', NEU, "It's signed G.C. Rook knows who. But Greyline holds the lease on Benny's. One word from Rook and the gym's a parking lot."],
    ['price', HAP, "So he asked for a pencil."],
    ['narrator', NEU, "A page from a police notebook, in pencil: 'You keep walking east, Nico. Ask what's west.'"],
]
LINES['a4_fence_nomet_rook_list'] = [
    ['price', NEU, "Rook knows who that is. But Greyline holds the lease on Benny's. One word from Rook and the gym's a parking lot."],
    ['price', HAP, "So he asked for a pencil."],
    ['narrator', NEU, "A page from a police notebook, in pencil: 'You keep walking east, Nico. Ask what's west.'"],
]
BUBBLES['a4_fence_down_1'] = [
    ['tess', "They left us their hammers."],
    ['nico', "Very good hammers."],
]
BUBBLES['a4_fence_down_2'] = [
    ['dot', "Nine years I've had that sunset second-hand."],
    ['nico', "I stopped seeing that fence."],
    ['tess', "That's what it was for."],
]

SCENES['a4_hammer'] = [
    ('do', "Event at x 620 or less (from the diner door x 460, the bus stop x 150, or walking in from the east), as soon as no "
           "other fight is on. Three desk NPCs hammer at (560, 236), (700, 236) and (1030, 236); Dot (430, 234) stands at her "
           "door with a coffee pot. If tess_met: Tess (960, 238) before her own shutter, bat on her shoulder. Control off."),
    ('set', 'a4_hammer_seen'),
    ('do', "The loop of hammering stops being a loop: now the blows belong to the three men, and those at 700 and 1030 go on, "
           "softly, under the talk. Nico walks to (520, 290) and looks up at the first man. Dot steps to (500, 240), between "
           "him and her door, facing east. The man at 560 faces west. He has a rolled notice under one arm and takes three "
           "nails out of his mouth, one by one, before he speaks. Camera centre x 540."),
    ('say', 'a4_hammer'),
    ('do', "On the fifth box all hammers stop at once and the two others look round. After the last box the first man puts one "
           "nail back into his mouth. Dot goes back to (430, 234). In one tick the three NPCs become the fighters of wave "
           "a4_k1 in the same places, exits lock, control on. Go on with SCENES a4_nails."),
]
SCENES['a4_nails'] = [
    ('do', "Wave a4_k1, control on. HUD 'NOTICES 0/3', toast a4_goal_nails, then hint a4_hint_nails. The three men nail at the doors x 460, "
           "700 and 1030 (240 undisturbed ticks a notice). The street answers from doors and windows, each voice once: "
           "2.3 s in the woman between the dryers (684, 152), 6 s a guest in the window of the Lucky Spoon (589, 163), 11 s the "
           "lit window over the laundry (703, 88), 16 s the alley beside it (872, 165). None of them hangs over the pavement, or "
           "the men with the hammers seem to say it. The answer of the Front Desk comes 1.5 s later over the nearest man who is still nailing; if none is, it is "
           "left out. The voices also run out if the fight is over sooner."),
    ('bubbles', 'a4_nails_suds'),
    ('bubbles', 'a4_nails_henderson'),
    ('bubbles', 'a4_nails_abel'),
    ('bubbles', 'a4_nails_garage'),
    ('do', "If tess_met, once, as soon as the men at x 560 and 700 have been stopped and the one at Rosie's door (1030) is still "
           "nailing: Tess (960, 238) calls. She does not fight on this street; she stands on her step and points with the bat."),
    ('bubbles', 'a4_nails_tess'),
    ('do', "10 s after a notice went up Dot walks to it and tears it down (the counter goes back by one). Her line depends on "
           "how many she has torn down by then: 1, 2, 3. If no notice ever went up she says none of them."),
    ('bubbles', 'a4_nails_dot_1'),
    ('bubbles', 'a4_nails_dot_2'),
    ('bubbles', 'a4_nails_dot_3'),
    ('do', "When all three men are down: every notice comes off, the hammers stay where they fell, exits open, autosave."),
    ('set', 'a4_nails_done'),
    ('bubbles', 'a4_nails_end'),
    ('do', "Toast a4_goal_fence. Control on throughout. The next men stand at the west end; wave a4_k2 starts when Nico comes to x 360."),
]
SCENES['a4_k2'] = [
    ('do', "Wave a4_k2 at x 360: two brawlers, an umbrella man and a valet, from both sides, exits locked. Control on. The line "
           "forms in front of Nico, 26 u apart. The first man says the bubbles while they shuffle into place (nobody hits "
           "for these 3 s). When the second man falls because the first one was knocked into him, or after 12 s, show the "
           "hint a4_hint_queue."),
    ('bubbles', 'a4_k2'),
    ('do', "When all are down: SCENES a4_fence if tess_met, otherwise SCENES a4_fence_nomet."),
]
SCENES['a4_fence'] = [
    ('do', "Starts when wave a4_k2 is down and tess_met holds. Look up every condition of this scene now, before the first "
           "'set': the scene itself hands out window_list. Control off, exits stay locked."),
    ('set', 'a4_fence_open'),
    ('set', 'item clearance_order'),
    ('set', 'item rook_note'),
    ('set', 'note a4_order'),
    ('set', 'note a4_plan'),
    ('if', '!has:window_list', [('set', 'item window_list and its shipped note')], []),
    ('do', "The picture of the street does not change yet (refresh_state only in a4_fence_down). Nico walks to (372, 286) and "
           "faces east. Dot stands at (440, 242) with three torn notices under her arm. Tess comes in from the right, bat on "
           "her shoulder, from x 620 to (424, 290), and takes the top one out from under Dot's arm. Camera centre x 410, "
           "zoom 1.15. Music down to half."),
    ('if', '!tess_roof_done', [('say', 'a4_fence_cool_1')], []),
    ('bubbles', 'a4_fence_pot'),
    ('do', "With the second bubble Dot goes in at the diner door (460, 228); the bell over it rings. She has to be gone before the "
           "initials are said. "
           "Price holds the door for her and comes out, a cup in her hand, and stops at (468, 250). Tess reads, one finger "
           "on the line."),
    ('say', 'a4_fence_law'),
    ('do', "With the third box the card of the four stamps comes up for 3 s, all grey: LICENSED, OPEN, LIT, PATRONS. Tess "
           "folds the notice and puts it into his jacket without asking; toast a4_got_order. Price drinks, pulls a face, "
           "drinks again, and walks to (452, 272)."),
    ('if', '!has:window_list', [
        ('do', "Price takes a folded sheet out of her cap and gives it to Nico (offer). Toast a4_got_list."),
        ('say', 'a4_fence_list'),
        ('say', 'a4_fence_horse_list'),
    ], [
        ('say', 'a4_fence_horse'),
    ]),
    ('say', 'a4_fence_rook'),
    ('do', "On the second box she tears a small page out of her notebook and holds it out to him (offer). After the third, toast "
           "a4_got_note, and Nico "
           "turns his head and looks along the street to the west: 1.5 s, no music. The camera goes with his look, centre x "
           "240: the fence across the road, orange light in the cracks. Tess follows it too."),
    ('if', '!tess_roof_done', [('say', 'a4_fence_cool_2')], []),
    ('do', "Go on with SCENES a4_fence_down."),
]
SCENES['a4_fence_nomet'] = [
    ('do', "Instead of a4_fence for a save that never met Tess: her first scene, whichever way he came. Starts when wave a4_k2 "
           "is down. Look up the conditions now, before the first 'set'. Control off, exits stay locked."),
    ('set', 'tess_met'),
    ('set', 'a4_fence_open'),
    ('set', 'item clearance_order'),
    ('set', 'item rook_note'),
    ('set', 'note a4_order'),
    ('set', 'note a4_plan'),
    ('if', '!has:window_list', [('set', 'item window_list and its shipped note')], []),
    ('do', "Nico walks to (372, 286); one torn notice lies under his left shoe. Dot (440, 242). Behind them the shutter of "
           "Rosie's (1030, 228) goes up. Tess comes out with a bat and walks the whole way, x 640 to (424, 290), without "
           "hurry. Dot looks from her to him. Camera centre x 410, zoom 1.15, music fades out."),
    ('say', 'a4_fence_nomet_pot'),
    ('do', "Dot goes in at (460, 228), quickly; the bell over the door rings. Then nobody says anything for 1.5 s."),
    ('say', 'a4_fence_nomet'),
    ('do', "2 s of silence. Nico lifts his foot, picks up the notice, wipes the shoe print off with his sleeve and holds it out "
           "to her (offer). She takes it and reads, so that she does not have to look at him. Price comes out of the diner "
           "with a cup, sees the two of them, and stays by the door (468, 250)."),
    ('say', 'a4_fence_law'),
    ('do', "With the third box the card of the four stamps comes up for 3 s, all grey: LICENSED, OPEN, LIT, PATRONS. She "
           "gives him the notice back, folded very small; toast a4_got_order. Price clears her throat and walks to (452, 272)."),
    ('if', '!has:window_list', [
        ('do', "Price takes a folded sheet out of her cap and gives it to Nico (offer). Toast a4_got_list."),
        ('say', 'a4_fence_list'),
        ('say', 'a4_fence_nomet_rook_list'),
    ], [
        ('say', 'a4_fence_nomet_rook'),
    ]),
    ('do', "On the second box of the last three she tears a small page out of her notebook and holds it out to him (offer); "
           "after the third, toast a4_got_note. Nico looks along the street to the west, 1.5 s; the camera goes with his look, "
           "centre x 240: the fence, orange "
           "light in the cracks. Go on with SCENES a4_fence_down."),
]
SCENES['a4_fence_down'] = [
    ('set', 'stage a4_pier'),
    ('do', "The second half of both versions, 14 s, control off, no boxes. Two hammers lie at (150, 264) and (110, 266). Nico "
           "walks to (120, 264), Tess to (80, 266), side by side; on the way each picks one up and turns it round to the claw. Price walks "
           "to (210, 250). Camera centre x 240, zoom 1.0. No music from here on."),
    ('bubbles', 'a4_fence_down_1'),
    ('do', "Nails squeal. The first board comes off (Nico), a hand of low sunlight falls along the "
           "whole street. 1.6 s later the second (Tess), then the third, together. They stack the boards at x 68 to 94. With "
           "the third call vis.refresh_state(1.2): state fence_open, the iron arch SEAGATE, steps, sea, low sun, the dark "
           "wheel. Two gulls. Dot has come out with the pot and stands at (176, 246), one hand over her eyes."),
    ('bubbles', 'a4_fence_down_2'),
    ('do', "2 s of nothing but gulls. Tess walks out through the arch (x 20) without looking round. Autosave, "
           "the new objective, toast a4_fence_open, exits open, control on; the street's music comes back over 4 s. Dot and "
           "Price stay until the room is left."),
]

# -------------------------------------------------------------------------------------------------------------- bw_steps

LINES['a4_view_j'] = [
    ['tess', NEU, "You filed all of it under J."],
    ['nico', NEU, "It's jazz."],
    ['tess', ANG, "There are twenty-six letters, Nico. They're all free.", {'act': {'tess': ['stand', 'nico']}}],
]
LINES['a4_view_late'] = [
    ['tess', NEU, "You still walk like you're late."],
    ['nico', NEU, "I am late."],
    ['tess', NEU, "Not as late as Mom. Price found a deed for No. 41 in Kowal's vault, down the tunnel. Signed February 9th. "
                     "She'd been dead three weeks."],
    ['nico', SAD, "Even then she'd have read it first.", {'act': {'tess': ['stand', 'nico']}}],
]
LINES['a4_view_sea'] = [
    ['nico', SUR, "It's smaller.", {'act': {'nico': ['look_up', -1]}}],
    ['tess', NEU, "You're bigger. Don't get used to it.", {'act': {'tess': ['stand', 'nico']}}],
]
LINES['a4_catchup_1'] = [
    ['tess', SAD, "You missed the lawyer. He shook my hand at Mom's funeral and gave me a deed."],
    ['tess', ANG, "It says she sold them the shop in December. In December she couldn't hold a pen."],
]
LINES['a4_catchup_vault'] = [
    ['tess', NEU, "Price found another one in Kowal's vault, down the tunnel. Same shop, same signature. February 9th."],
    ['tess', ANG, "Mom died on January 17th. She'd been dead three weeks."],
]
LINES['a4_catchup_2'] = [
    ['tess', NEU, "And for two years somebody paid her bills. Money orders from the city, no name. She called him her secret admirer."],
    ['nico', SAD, "...That was me."],
    ['tess', SUR, "That was YOU?", {'act': {'tess': ['stand', 'nico']}}],
]
BUBBLES['a4_view_go'] = [
    ['tess', "I'll get the gate."],
    ['tess', "Shout if somebody hits you."],
]
BUBBLES['a4_s1'] = [
    ['strand_barker', "Ladies and gentlemen! The fair is CLOSED!"],
    ['nico', "There's just me."],
    ['strand_barker', "Ladies and gentleMAN!"],
    ['strand_tumbler', "Come back never!"],
]
BUBBLES['a4_s1_end'] = [
    ['strands', "Auntie's going to hear about this!"],
    ['strands', "Auntie hears EVERYTHING!"],
]
LINES['a4_lady'] = [
    ['georgina', NEU, "She had her own horse, you know. That girl."],
    ['nico', NEU, "You knew her?"],
    ['georgina', NEU, "Slightly.", {'act': {'georgina': ['', 'nico']}}],
    ['tuck', NEU, "The car is waiting, madam."],
    ['georgina', NEU, "Then it is doing its job.", {'act': {'georgina': ['', 'tuck']}}],
    ['georgina', NEU, "Mind the tide, young man. It doesn't stop for people."],
]
NAMES['a4_lady'] = OD([('georgina', "The lady"), ('tuck', "The man with the umbrella")])
LINES['a4_tess_gate'] = [
    ['tess', NEU, "Bolted from inside. There's a stair to the beach back there and a ladder under the boards. First one down wins."],
]

SCENES['bw_steps_first'] = [
    ('do', "First time in the room, from Kettle Street: Nico at (1252, 291), walking west, control on. For 8 s there is no music, "
           "only surf and gulls; then the track boardwalk fades in over 4 s. The event a4_view (or a4_catchup) comes at x "
           "1180, after about a second, and does not start the music sooner."),
]
SCENES['a4_view'] = [
    ('do', "Event at x 1180, stage a4_pier, tess_roof_done. Tess leans against the bus shelter (1150, 240), pose lean, and looks "
           "at him. Control off. Nico stops at (1184, 268). Camera centre x 1160. Surf, gulls, no music yet."),
    ('set', 'a4_view_seen'),
    ('if', 'tess_raid_done', [('say', 'a4_view_j')], [
        ('say', 'a4_view_late'),
        ('do', "She laughs once, against her will, and puts the back of her hand to her mouth."),
    ]),
    ('do', "Both walk west, she first, to (1064, 250) and (1100, 266), and stop in the middle of a step: here the houses end. "
           "The camera leaves them and glides to centre x 480 in 3.5 s: open sky, the path of the sun on the water, the whole "
           "dark wheel. It stays 1.5 s and comes back in 1.5 s. Nobody has moved."),
    ('say', 'a4_view_sea'),
    ('do', "Tess is already walking. She goes out of the picture to the west and is at the gate, (90, 240), "
           "when Nico gets there. Control on; the bubbles come over her as she goes."),
    ('bubbles', 'a4_view_go'),
]
SCENES['a4_catchup'] = [
    ('do', "Instead of a4_view if tess_roof_done is missing, whether they had met before tonight or not. Event at x 1180. Tess "
           "stands at (1150, 240) with her back to him and runs a thumb along the nine rows of tally marks on the last panel "
           "of the fence. Control off. Nico stops at (1192, 268). Camera centre x 1160, zoom 1.1. Surf, no music."),
    ('set', 'a4_view_seen'),
    ('do', "She talks to the fence, not to him."),
    ('say', 'a4_catchup_1'),
    ('if', '!tess_raid_done', [('say', 'a4_catchup_vault')], []),
    ('do', "She lets go of the fence and starts to walk, he a step behind, to (1064, 250) and (1100, 266)."),
    ('say', 'a4_catchup_2'),
    ('do', "On the last box she has turned right round. 2.5 s: she looks at him, he looks at his shoes. Then she looks away, and "
           "there is the sea. The camera glides to centre x 480 in 3.5 s, stays 1.5 s, comes back in 1.5 s."),
    ('say', 'a4_view_sea'),
    ('do', "She walks off west, to the gate (90, 240). Control on; the bubbles come over her as she goes."),
    ('bubbles', 'a4_view_go'),
]
SCENES['a4_s1'] = [
    ('do', "Wave s1 at x 900, exits locked, control on: two barkers, a tumbler, a juggler, out of the arch and the ticket house, "
           "two in three from the west. The first barker stops 90 u in front of Nico, lifts his boater and speaks; the fight "
           "starts with his first word. With the first bow of one of them, hint a4_hint_bow."),
    ('bubbles', 'a4_s1'),
    ('do', "When all are down: two voices from behind the gate, bubbles at x 40, y 200, nobody to be seen."),
    ('bubbles', 'a4_s1_end'),
]
SCENES['a4_lady'] = [
    ('do', "Event at x 860 after s1, no fight on. She stands before the poster of the girl on the golden horse, (783, 238), grey "
           "coat, white gloves, a small gold horse on her collar, facing west, looking up at it (look_up). Beside her (808, 242) a "
           "very upright man holds an umbrella; it is not raining. Control off. Nico walks past them and stops at (716, 284), "
           "facing east, so that she has the poster and him before her. Camera centre x 800, zoom 1.15. Music down to a third, "
           "surf."),
    ('do', "Nobody knows her yet: the name plates are those of NAMES, 'The lady' and 'The man with the umbrella'."),
    ('set', 'a4_lady_seen'),
    ('say', 'a4_lady'),
    ('do', "She takes her eyes off the poster on the third box, for him, and turns her back to both only for 'Then it is doing "
           "its job.' Before the last one she straightens a corner of the poster with one gloved finger and looks past him, at "
           "the sign TO THE BEACH. Then she and the umbrella walk east at 40 u/s in the lane y 246 and out at x 1270; behind "
           "the houses a car door shuts, very softly. Control on as soon as they are 30 u past x 850."),
]

# -------------------------------------------------------------------------------------------------------------- bw_under

BUBBLES['a4_u1'] = [
    ['strand_barker', "Somebody's under our fair!"],
    ['strand_tumbler', "Down the hatch, cousins!"],
]
LINES['a4_late_1'] = [
    ['nico', SUR, "Who wrote LATE?"],
    ['tess', NEU, "You were. Forty minutes."],
    ['nico', NEU, "I was fourteen."],
    ['tess', HAP, "You were consistent."],
]
LINES['a4_late_2'] = [
    ['nico', NEU, "That's the week we made our tape. You still fade it out early."],
    ['tess', NEU, "The end's private."],
]
LINES['a4_late_3'] = [
    ['tess', NEU, "Forty minutes I can live with. Next time somebody offers you a deal about me, I hear it first."],
    ['nico', NEU, "Same day. You can sign for it."],
]
# the version for a save that missed the roof
LINES['a4_late_truth_1'] = [
    ['tess', SAD, "I carved that. Forty minutes late, and I was mad for a week. What do I carve for two years, Nico?"],
    ['nico', SAD, "Rook had your mom's debts. All of them. Take you with me, or tell you why, and Rosie loses the shop by Friday."],
    ['tess', ANG, "You could have told me that. I had a bat.", {'act': {'tess': ['stand', 'nico']}}],
    ['nico', SAD, "That's why I didn't.", {'act': {'nico': ['shy', 'tess']}}],
]
LINES['a4_late_truth_2'] = [
    ['tess', SAD, "I stood at that stop with two suitcases until 7:30."],
    ['nico', SAD, "I watched you from the back window. All the way to the bridge."],
]
LINES['a4_late_truth_3'] = [
    ['tess', NEU, "Two years of money orders. You couldn't put in a note?", {'act': {'tess': ['stand', 'nico']}}],
    ['nico', SAD, "I'm better with other people's mail."],
    ['tess', NEU, "Next time somebody offers you a deal about me, I hear it first."],
    ['nico', NEU, "Same day. You can sign for it."],
]
BUBBLES['a4_late_tape'] = [
    ['tess', "Here. Mom's mixtape."],
    ['tess', "'Songs for Fighting the Landlord.'"],
    ['tess', "She'd want it to go somewhere loud."],
]
BUBBLES['a4_late_go'] = [
    ['tess', "Ladder's that way. Stay on the dry side."],
]
BUBBLES['a4_u2'] = [
    ['strand_ed', "Can't let you up. Auntie said. Sorry."],
    ['tess', "He's enormous."],
    ['nico', "He's sorry, though."],
]

SCENES['a4_u1'] = [
    ('do', "Wave u1 at x 1050, exits locked, control on. First the planks creak at y 130 and two voices come down through the "
           "gaps, bubbles at y 150 over x 980 and 1100. Then the round shadows and the falling dust, then the men. The first "
           "time the foam line of the tide shows, hint a4_hint_tide."),
    ('bubbles', 'a4_u1'),
]
SCENES['a4_late'] = [
    ('do', "Event at x 760 after u1, no fight on, tess_roof_done. Tess has come down first: (664, 244), pose lean_on, one shoulder "
           "against the wide pile, bat beside her, facing east. The heart is in the pile between them, x 700, y 146 to 176: "
           "N.V. + T.N., and under it, in other handwriting, LATE. Control off. Nico stops at (742, 246), facing west, and "
           "reads. Camera centre x 704, zoom 1.25. Music very low; surf; feet overhead."),
    ('set', 'a4_late_seen'),
    ('say', 'a4_late_1'),
    ('do', "He holds a hand flat over his own head and then to the heart: it is at the height of his chest now. She does not help."),
    ('say', 'a4_late_2'),
    ('do', "She rubs the salt out of the L with her thumb. When she speaks again she looks at the word, not at him. 1 s."),
    ('say', 'a4_late_3'),
    ('do', "She holds his eye a little longer than the joke needs, nods once, and takes the bat. From here she is his fighting "
           "ally until boss_birdie. Toast a4_tess_ally, then a4_goal_ladder; zoom back to 1.0, control on."),
    ('bubbles', 'a4_late_go'),
]
SCENES['a4_late_truth'] = [
    ('do', "The same event for a save without tess_roof_done. Places as in a4_late: Tess (664, 244), Nico (742, 246), the heart "
           "with LATE between them, camera centre x 704, zoom 1.25. But she does not lean: she has her hand flat on the word. "
           "No music at all, only surf. Control off."),
    ('set', 'a4_late_seen'),
    ('set', 'tess_truth_told'),
    ('set', 'item rosie_mixtape'),
    ('say', 'a4_late_truth_1'),
    ('do', "She laughs, one breath, and it goes wrong halfway. She turns to the water. 1.5 s."),
    ('say', 'a4_late_truth_2'),
    ('do', "3 s without a word. A wave comes in and goes out again. Somebody walks across the boards overhead."),
    ('say', 'a4_late_truth_3'),
    ('do', "She takes a cassette out of her jacket and puts it into his hand; her hand stays there half a second too long. "
           "Zoom back to 1.0, control on, the track boardwalk fades in over 4 s."),
    ('bubbles', 'a4_late_tape'),
    ('do', "Toasts a4_got_tape, a4_tess_ally, a4_goal_ladder. She takes the bat. From here she is his fighting ally until "
           "boss_birdie. The door to the roof of Rosie's opens (tess_truth_told)."),
    ('bubbles', 'a4_late_go'),
]
SCENES['a4_u2'] = [
    ('do', "Wave u2 at x 480, exits locked, control on, Tess fights with him. Little Ed stands before the ladder (170, 236) and "
           "holds it with one hand, as if it might run away. He speaks as soon as he is on the screen; the others come while "
           "he does."),
    ('bubbles', 'a4_u2'),
]

# ------------------------------------------------------------------------------------------------------------- bw_midway

BUBBLES['a4_ladder_1'] = [
    ['tess', "They ironed the dust sheets."],
    ['strand_barker', "Ladies and gentlemen! LOOK who it is!"],
    ['strand_barker', "You owe us for eleven rides!"],
]
BUBBLES['a4_ladder_2'] = [
    ['nico', "I was fourteen!"],
    ['strand_tumbler', "You were TALL!"],
    ['tess', "He really wasn't."],
    ['strand_barker', "Places, cousins!"],
]
BUBBLES['a4_play_call'] = [
    ['tess', "Here! Over the plate!"],
    ['tess', "Belt high, Vale!"],
    ['tess', "Throw it, don't deliver it!"],
]
BUBBLES['a4_play_hit'] = [
    ['tess', "Double play!"],
    ['strand_juggler', "Oh, that was GOOD."],
]
BUBBLES['a4_play_wide'] = [
    ['tess', "Same lane, Vale. SAME one."],
]
LINES['a4_ladder_after_1'] = [
    ['tess', NEU, "I had them."],
    ['nico', NEU, "There were five."],
    ['tess', HAP, "I had two of them. You're improving."],
]
LINES['a4_ladder_after_2'] = [
    ['nico', NEU, "You said my name on the air last week."],
    ['tess', NEU, "I say lots of names."],
    ['nico', HAP, "Twice."],
    ['tess', NEU, "Total coincidence."],
]
BUBBLES['a4_sheets'] = [
    ['nico', "Who's Wes, anyway?"],
    ['tess', "Who?"],
    ['nico', "In our song. 'Walk me, Wes.'"],
    ['tess', "There's a scratch, Nico. It could be anybody."],
]
BUBBLES['a4_sheets_tape'] = [
    ['nico', "You still fade our tape out early."],
    ['tess', "The end's private."],
    ['nico', "And who's Wes? 'Walk me, Wes.'"],
    ['tess', "There's a scratch, Nico. It could be anybody."],
]
BUBBLES['a4_m2'] = [
    ['strand_ed', "Me again."],
    ['tess', "Did he GROW?"],
    ['strand_ed', "Auntie made stew."],
]
BUBBLES['a4_m2_end'] = [
    ['strand_barker', "Auntie! They won't stop!"],
    ['birdie', "Then send them IN, dear."],
]

SCENES['a4_ladder'] = [
    ('do', "Event on the first entry, up the ladder: Nico at (1000, 240), Tess climbs out behind him to (1040, 250). Dusk, both "
           "sides of the street under white dust sheets that breathe. For 1.5 s nothing else. Control off for the first "
           "piece. Camera centre x 960, zoom 1.0."),
    ('set', 'a4_ladder_seen'),
    ('do', "On the second bubble a sheet at x 860 is pulled away: a barker stands on a counter, arms wide. Five heads in straw "
           "boaters come up behind the stalls, two on the left, three on the right."),
    ('bubbles', 'a4_ladder_1'),
    ('do', "Control on, wave m1 starts, exits locked, the gate at x 1845 is bolted. The second piece goes on over the fight."),
    ('bubbles', 'a4_ladder_2'),
    ('do', "Four milk bottles stand about at (880, 262), (930, 316), (1080, 260) and (1130, 320). The first time Nico picks one up: "
           "hint 'Throw it to Tess.' and she runs ahead into his lane and taps her bat. a4_play_call has three calls, one each "
           "time he picks something up, in turn. a4_play_hit after the first throw that goes through her, later only her half "
           "of it; a4_play_wide when a throw passes her by."),
    ('bubbles', 'a4_play_call'),
    ('bubbles', 'a4_play_hit'),
    ('bubbles', 'a4_play_wide'),
]
SCENES['a4_ladder_after'] = [
    ('do', "Starts when wave m1 is down. Control off. Nico stays where he is, Tess comes to 46 u east of him; they look at each "
           "other. Both out of breath, she hides it. Camera on the two, zoom 1.15."),
    ('set', 'a4_ladder_done'),
    ('set', 'bw_gate_open'),
    ('say', 'a4_ladder_after_1'),
    ('do', "She walks out of the picture to the right. The camera stays on Nico, who waits (3 s). From the "
           "right: a bat against iron, a pause, a bat against iron harder, a long squeal, a heavy bolt falling on wood. A strip "
           "of evening light from the east lies down on the boards. She walks back in, blowing rust off her hands, to the same "
           "place. Toast a4_gate_open."),
    ('say', 'a4_ladder_after_2'),
    ('do', "He says nothing and looks very pleased. She goes first, west. Toast a4_goal_carousel, control on, exits open, "
           "autosave. The way to "
           "Harold (930) and to the taffy kitchen (760) is free."),
]
SCENES['a4_sheets'] = [
    ('do', "Bubbles on the way from the gate to the carousel, once, control on: they start 1 s after a4_ladder_after ends, or as "
           "soon as the two walk again, 2 s each. If wave m2 (x 430) starts first, what is left is said after that fight. "
           "The organ in the music has holes where the words would be."),
    ('if', 'tess_roof_done', [('bubbles', 'a4_sheets')], [('bubbles', 'a4_sheets_tape')]),
]
SCENES['a4_m2'] = [
    ('do', "Wave m2 at x 430, exits locked, control on. Little Ed comes out of the glass porch at x 150, drawn a tenth larger than "
           "under the boards."),
    ('bubbles', 'a4_m2'),
    ('do', "When all are down the last barker crawls into the porch (x 60); a warm voice answers from inside, bubble at x 40, y 190. "
           "Exits open."),
    ('bubbles', 'a4_m2_end'),
]

# ----------------------------------------------------------------------------------------------------------- bw_carousel

LINES['birdie_intro'] = [
    ['birdie', NEU, "Nine years of men with clipboards. Have you got a clipboard, son?"],
    ['nico', SUR, "...It's for deliveries."],
    ['birdie', HAP, "CATCH!"],
]
BUBBLES['birdie_again'] = [['birdie', "Again? That's the spirit, son."]]
BUBBLES['birdie_barrel'] = [['strands', "Barrel, Auntie!"]]
BUBBLES['birdie_toss'] = [['birdie', "CATCH!"]]
BUBBLES['birdie_caught'] = [['nico', "Signed for!"]]
BUBBLES['birdie_count'] = [['narrator', "1"], ['narrator', "2"], ['narrator', "3"]]
BUBBLES['birdie_back_1'] = [['birdie', "Oh, he's GOOD!"]]
BUBBLES['birdie_back_2'] = [['birdie', "Again! AGAIN!"]]
BUBBLES['birdie_sit'] = [['birdie', "My FOOT!"], ['birdie', "...Lovely arm, son."]]
BUBBLES['birdie_missed'] = [['birdie', "Use your hands, son! You've got two!"]]
BUBBLES['birdie_dodged'] = [['birdie', "It's CATCH, son. Not WATCH."]]
BUBBLES['birdie_clap'] = [['birdie', "Big hand, everybody!"]]
BUBBLES['birdie_hug'] = [['birdie', "Come here, you!"]]
BUBBLES['birdie_stalk'] = [['birdie', "I used to lift pianos, son!"]]
BUBBLES['birdie_music'] = [
    ['birdie', "Somebody start the music!"],
    ['nico', "It's broken."],
    ['tess', "No. It's ours."],
]
BUBBLES['birdie_mine'] = [['tess', "MINE!"]]
BUBBLES['birdie_yours'] = [['tess', "YOURS!"]]
BUBBLES['birdie_wrong_lane'] = [['tess', "MINE, Vale. It's a short word."]]
BUBBLES['birdie_ours'] = [['tess', "OURS!"]]
BUBBLES['birdie_ours_hit'] = [['birdie', "NOW you're playing!"]]
BUBBLES['birdie_ours_missed'] = [['tess', "...Mostly mine."]]

BUBBLES['birdie_down'] = [
    ['birdie', "Nobody's sent one back since '61!"],
]
LINES['birdie_defeat_1'] = [
    ['birdie', NEU, "I've been opening tomorrow for nine years. Nobody ever came to say which tomorrow."],
    ['tess', HAP, "Day after tomorrow. One night, till the sun's up. All we need is the license."],
    ['birdie', NEU, "Greyline borrowed the file in '79. They said they'd bring it back tomorrow."],
    ['nico', NEU, "There's a name painted out on your arch."],
    ['birdie', NEU, "The Cranes? Old man died broke in '40. There was a girl. Nobody ever heard."],
]
BUBBLES['birdie_belt'] = [
    ['birdie', "Here, son. It goes with the medals. Nineteen. One's for pie."],
    ['nico', "Which one?"],
    ['birdie', "The big one."],
]
LINES['birdie_defeat_2'] = [
    ['tess', SUR, "That's my mother. She told me she sang in a choir."],
    ['birdie', NEU, "Not in that jacket. She left it on a hook in '69. I kept the moths off.", {'act': {'tess': ['', 'birdie']}}],
]
LINES['birdie_defeat_3'] = [
    ['birdie', NEU, "Last waltz of the night, that tune. We stopped playing it when the man who wrote it stopped coming."],
    ['tess', SAD, "What's it called?"],
    ['birdie', HAP, "It's on the lid. Lid's rusted shut. Give me two days and some oil."],
]
BUBBLES['birdie_defeat_end'] = [
    ['tess', "You get the license. I'll take their phones."],
    ['birdie', "Mind yourself up there. They count the spoons."],
]
LINES['a4_birdie_lid'] = [
    ['birdie', HAP, "The lid moved, son. A hair. I've had slower dances."],
]

SCENES['birdie_intro'] = [
    ('do', "Boss event at x 700, coming from the Midway (east), exits locked, autosave before. The hall is half dark, twenty horses "
           "look at the door, the ride stands still. Control off. Nico stops at (700, 290), facing west. Tess goes to the ride "
           "lever (760, 238), bat in hand; nobody will attack her there. Birdie stands at (470, 285), facing east, striped "
           "top, silver bun, medal belt, sleeves up, and dusts a full barrel she holds in one hand. Camera centre x 585."),
    ('say', 'birdie_intro'),
    ('do', "On the second box Nico puts the clipboard behind his back. The third box is short: with its tap the barrel is already "
           "in the air, the fight is on (state toss, her first throw), control on. Music boss. If birdie_intro_seen is set "
           "(a second try), clear a4_carousel and leave the boxes out: only the bubble birdie_again."),
    ('bubbles', 'birdie_again'),
]
SCENES['birdie_fight'] = [
    ('do', "What is shouted when (ACT_FOUR.md 6.1). All bubbles, nothing stops. Each new rule shows its hint once: "
           "birdie_hint_catch, birdie_hint_clap, birdie_hint_pair, birdie_hint_ours."),
    ('do', "toss: a cousin rolls the barrel in from the near edge."),
    ('bubbles', 'birdie_barrel'),
    ('do', "She lifts it and shouts; the gold strip lies in Nico's lane for the whole warning."),
    ('bubbles', 'birdie_toss'),
    ('do', "He catches it the first time. After every catch of his the number hangs in the air over the barrel, large, no bubble "
           "and no speaker: 1, 2, 3."),
    ('bubbles', 'birdie_caught'),
    ('bubbles', 'birdie_count'),
    ('do', "She catches his first and his second return."),
    ('bubbles', 'birdie_back_1'),
    ('bubbles', 'birdie_back_2'),
    ('do', "His third lands on her foot: she sits on the floor and holds it (state sit). The second bubble 1 s after the first."),
    ('bubbles', 'birdie_sit'),
    ('do', "A barrel knocks him down / he stepped out of the lane or jumped it. Each at most every second time."),
    ('bubbles', 'birdie_missed'),
    ('bubbles', 'birdie_dodged'),
    ('do', "stalk: with the clap that sends the wave along the floor / before the hug / once, about 20 s in."),
    ('bubbles', 'birdie_clap'),
    ('bubbles', 'birdie_hug'),
    ('bubbles', 'birdie_stalk'),
    ('do', "music, the first time at half health: 90 ticks, nobody can be hit, both stand still. She shouts it at the ceiling. Tess "
           "pulls the lever: set a4_carousel, the lamps under the canopy come on, the ride turns, the organ plays the track "
           "boardwalk with its holes. Nico and Tess look at each other over the first hole."),
    ('set', 'a4_carousel'),
    ('bubbles', 'birdie_music'),
    ('do', "pair: the pink striped lane through Tess, then the solid blue lane through Nico; she calls both, a fifth of a second "
           "apart. If he stands in hers she floors him."),
    ('bubbles', 'birdie_mine'),
    ('bubbles', 'birdie_yours'),
    ('bubbles', 'birdie_wrong_lane'),
    ('do', "ours: she calls it as she runs to him; the gold ring opens. Hit or miss, the big gold bubble OURS! pops up over the "
           "two of them (it comes back in the last scene of the act, so it needs a picture of its own)."),
    ('bubbles', 'birdie_ours'),
    ('do', "He hit it / he missed it and she hits it alone."),
    ('bubbles', 'birdie_ours_hit'),
    ('bubbles', 'birdie_ours_missed'),
]
SCENES['birdie_defeat'] = [
    ('do', "Birdie is down. Control off. She lies on her back where she fell and laughs until the medals ring; the bubble comes "
           "over her. The ride slows down and stops, the organ goes on, softly, with its holes."),
    ('set', 'boss_birdie'),
    ('set', 'gear medal_belt'),
    ('set', 'item band_photo'),
    ('set', 'stage a4_uptown'),
    ('bubbles', 'birdie_down'),
    ('do', "Nico gives her a hand and is nearly pulled over himself. They stand: Birdie (470, 262), Nico (520, 280), Tess comes "
           "from the lever to (566, 262). Camera centre x 515, zoom 1.15."),
    ('say', 'birdie_defeat_1'),
    ('do', "Birdie walks to the wall (250, 240), Nico to (318, 262), Tess to (190, 244). Camera centre x 254, zoom 1.3. She lifts the "
           "champion's belt off its nail and hangs it round Nico's neck, because it goes round him twice. Toast "
           "a4_got_belt. Behind it, for the first time whole, the photograph (x 225, y 150 to 182): five men in white "
           "jackets and a girl in a rose satin one. State belt_off."),
    ('bubbles', 'birdie_belt'),
    ('do', "Tess has not heard a word of that. She stands right before the photograph, (226, 236), seen from behind. 2 s. She "
           "turns round when Birdie answers."),
    ('say', 'birdie_defeat_2'),
    ('do', "Birdie reaches past the frame: on a hook hangs the jacket, rose satin, under tissue paper. She lays it over Tess's "
           "arms. Tess does not put it on; she holds it as if it could wake up (3 s, only the organ). Then she turns her head "
           "towards the organ."),
    ('say', 'birdie_defeat_3'),
    ('do', "Birdie knocks on the lid of the organ, twice. Behind the frame a small print of the same photograph is stuck; she "
           "gives it to Nico (offer), the big one stays on the wall. Toast a4_got_photo. The stretch of lamps at her end of the "
           "Midway comes on (state lamps_w there). From now on Birdie stands at (1010, 238). Tess goes out east, the jacket "
           "over her arm, the bubbles over their heads."),
    ('bubbles', 'birdie_defeat_end'),
    ('do', "Birdie goes to her organ, and that is the end of the evening: the picture goes dark, two knocks on the lid, a wheeze. On "
           "black the card a4_two_days (text_uptown.py), 2.4 s. The second evening begins in front of the Lucky Spoon (door "
           "x 460): control on, exits open, autosave, objective of stage a4_uptown, Tess on Dot's radio (SCENES a4_radio). "
           "Whoever closes the game in the middle of this scene wakes up there too, and gets the card there."),
]

# ------------------------------------------------------------------------------------------------------------- int_taffy

LINES['a4_pepper_enemy'] = [
    ['pepper', NEU, "We're enemies. That's four dollars."],
]
LINES['a4_pepper_peace'] = [
    ['pepper', HAP, "We're friends now. That's four dollars."],
]
LINES['a4_kids_photo'] = [
    ['narrator', NEU, "Forty photographs of children. In one: two of them, one cotton candy. AUG. '79. THEY OWE ME FOR ELEVEN RIDES."],
]
LINES['a4_kids_photo_tess'] = [
    ['narrator', NEU, "Forty photographs of children. In one: two of them, one cotton candy. AUG. '79. THEY OWE ME FOR ELEVEN RIDES."],
    ['tess', NEU, "That was my cotton candy."],
    ['nico', NEU, "I was holding it for you."],
]

SCENES['a4_taffy'] = [
    ('do', "Cousin Pepper (400, 246) behind the counter, folding taffy, never looking up. Talking to her says her row of CHAT and "
           "opens the shop 'taffy' (greeting in the shop's data). She serves everybody: before the peace too, while her "
           "brothers and cousins are fighting him outside. No fight ever in here."),
]

# ------------------------------------------------------------------------------------------------------------ spoken to

LINES['a4_e1_dot_0'] = [['dot', NEU, "It's not the roof, hon. I looked up."]]
LINES['a4_e1_dot'] = [['dot', NEU, "I've got a pie in the oven and an order on the door, hon. The pie's first."]]
LINES['a4_e1_mara_0'] = [['mara', ANG, "That's the wrong hammer for a door. I'm not even mad about the door."]]
LINES['a4_e1_mara'] = [['mara', NEU, "Nine years I've been parking against that fence."]]
LINES['a4_e1_eli_0'] = [['eli', SAD, "Nobody hammers that politely. I don't like it."]]
LINES['a4_e1_eli'] = [['eli', SAD, "I looked up By-law Nine. It's real. I hate it."]]
LINES['a4_e1_jett'] = [['jett', HAP, "Nana says they send her flowers. She sends them back. With notes."]]
LINES['a4_e1_benny'] = [['benny', NEU, "Victor's keeping his mouth shut for this roof. First time he ever did."]]
LINES['a4_e1_price_0'] = [['price', NEU, "I sat down four minutes ago, kid. Go and see if it's a crime."]]
LINES['a4_e1_price'] = [['price', NEU, "Forty-one G.C.s, kid. I'm on twenty-six."]]
LINES['a4_e1_alvarez'] = [['alvarez', HAP, "Biscuit bit a man in gloves. The man apologized to Biscuit."]]
LINES['a4_e1_gus'] = [['gus', NEU, "They said Greyline was finished. Finished what?"]]

# The rows ending in _0 are for the minutes before anybody has read the notice or the by-law.
CHAT['dot'] = [
    {'if': 'stage==a4_west & !a4_hammer_seen', 'say': 'a4_e1_dot_0'},
    {'if': EVENING_1, 'say': 'a4_e1_dot'},
]
CHAT['tess'] = [
    {'if': 'stage==a4_pier & a4_view_seen & !a4_late_seen', 'say': 'a4_tess_gate'},
]
CHAT['mara'] = [
    {'if': 'stage==a4_west', 'say': 'a4_e1_mara_0'},
    {'if': 'stage==a4_pier', 'say': 'a4_e1_mara'},
]
CHAT['eli'] = [
    {'if': 'stage==a4_west', 'say': 'a4_e1_eli_0'},
    {'if': 'stage==a4_pier', 'say': 'a4_e1_eli'},
]
CHAT['jett'] = [{'if': EVENING_1, 'say': 'a4_e1_jett'}]
CHAT['benny'] = [{'if': 'stage==a4_pier', 'say': 'a4_e1_benny'}]
CHAT['price'] = [
    {'if': 'stage==a4_west', 'say': 'a4_e1_price_0'},
    {'if': 'stage==a4_pier', 'say': 'a4_e1_price'},
]
CHAT['alvarez'] = [{'if': 'stage==a4_west & quest:dog=done | stage==a4_pier & quest:dog=done', 'say': 'a4_e1_alvarez'}]
CHAT['gus'] = [{'if': EVENING_1, 'say': 'a4_e1_gus'}]
CHAT['pepper'] = [
    {'if': '!boss_birdie', 'say': 'a4_pepper_enemy'},
    {'if': 'boss_birdie & !act4_done', 'say': 'a4_pepper_peace'},
]
CHAT['birdie'] = [{'if': 'boss_birdie & stage<a4_fair', 'say': 'a4_birdie_lid'}]

# -------------------------------------------------------------------------------------------------------- things to see

# act_four_data.py puts the rows of text_fair.py behind these, so none of them may hold on the third evening or later.
LOOKS['telescope'] = [['stage<a4_fair', "The end of the pier. Somebody has hung up washing."]]
LOOKS['harold'] = [
    ['stage<a4_uptown', "YOU OWE FOR ELEVEN RIDES."],
    ['stage<a4_fair', "NEVER SHAKE HANDS WITH A MAN WHO COUNTS THEM."],
]
LOOKS['dodgems'] = [['stage<a4_fair', "Eight cars. Every bumper has the same phone number painted on it. QUINN GARAGE."]]
LOOKS['lemon'] = [['stage<a4_fair', "LEMON ICE, 10c. Somebody has painted the ten over a five. Twice."]]
LOOKS['waffles'] = [['stage<a4_fair', "One waffle, shaped like a walrus. Tusks are extra."]]
LOOKS['medals'] = [
    ['boss_birdie', "Nineteen medals, a bill from 1951, and no belt any more: five men in white jackets and a girl in a rose satin one."],
    ['', "Nineteen medals. A bill from 1951: BIRDIE STRAND LIFTS A PIANO. AND THE PIANIST. A photograph, half behind a belt."],
]
LOOKS['kids_photo'] = [
    ['a4_late_seen & !boss_birdie', 'a4_kids_photo_tess'],
    ['!a4_booth_done', 'a4_kids_photo'],
]
# These four start something later on; the rows here are only for the fair under its dust sheets.
LOOKS['striker'] = [['stage<a4_fair', "HIGH STRIKER, from WET SOCK to STEVEDORE. The bell wears a little dust sheet of its own."]]
LOOKS['ducks'] = [['stage<a4_fair', "Tin ducks, nose to tail under a sheet. They stopped halfway round in '79."]]
LOOKS['booth'] = [['stage<a4_fair', "FOUR POSES, ONE DIME. The curtain is drawn. No shoes under it."]]
LOOKS['breaker1'] = [['stage<a4_fair', "The switch for this stretch of lamps. A card hangs on it: TOMORROW."]]
LOOKS['breaker2'] = [['stage<a4_fair', "Another switch, another card: TOMORROW."]]
LOOKS['breaker3'] = [['stage<a4_fair', "The third switch. The card says TOMORROW. Under it, in pencil: OR THE DAY AFTER."]]

# ------------------------------------------------------------------------------------------------- the Strands, fighting

# Called out 26 ticks before the move and shown for a second: short, or nobody can read them.
GANG_CALLS['strands'] = OD([
    ('e_jab', ["Ladies and gentlemen: my elbow!", "Watch my left!", "Nothing up my sleeve!"]),
    ('e_cross', ["And now the right!", "The other elbow!"]),
    ('e_hook', ["Round the corner!", "The scenic route!"]),
    ('e_kick', ["Behold: a shoe!", "Size eleven!"]),
    ('e_heavy_punch', ["Stand well back, folks!", "Test my strength!", "One ticket to the moon!"]),
    ('e_grab', ["Family photo!", "Hold still for the picture!"]),
    ('e_charge', ["Coming through! Sorry!", "Mind your backs!"]),
    ('e_throw', ["Fresh milk!", "Three throws a dime!", "Mind the glass, sir!"]),
    ('e_jump_kick', ["And UP we go!", "Without a net!", "Eyes on the sky!"]),
    ('e_swing', ["Ring that bell!", "Who's a winner?"]),
    ('e_shove', ["Read the board, sir!", "This way out!"]),
    ('any', ["Ladies and gentlemen!", "For my next trick!", "Drum roll, please!", "Never tried before!"]),
])
# With the bow, after a move that landed.
GANG_SAYS['strands'] = OD([
    ('brawler', ["Thank you! Thank you!", "You're too kind!", "Two shows a night!"]),
    ('flanker', ["Ta-da!", "I landed it!", "No wires, folks!"]),
    ('thrower', ["Oops.", "I MEANT that one!", "...Did that hit him?"]),
    ('heavy', ["Sorry.", "Are you all right?", "Was that too hard?"]),
    ('blocker', ["It's on the board, sir!", "Both sides! Read both sides!"]),
    ('weapon', ["Ding!", "We have a WINNER!"]),
])

# ----------------------------------------------------------------------------------------------- cards, hints, messages

HUD['a4_act'] = "ACT IV / WEST"
HUD['a4_three_days'] = "THREE DAYS"
HUD['a4_nails'] = "NOTICES {n}/3"
TOASTS['a4_hint_nails'] = "Hit a man with a hammer and he stops hammering."
TOASTS['a4_hint_queue'] = "A line is a bowling alley. A running {punch} or a jump kick takes all of them."
TOASTS['a4_hint_bow'] = "They bow when they land one. That's your cue."
TOASTS['a4_goal_nails'] = "Three men, three doors. Stop the nailing."
TOASTS['a4_goal_fence'] = "West, to the fence."
TOASTS['a4_goal_ladder'] = "The ladder at the far end goes up to the Midway."
TOASTS['a4_goal_carousel'] = "Follow the organ: the glass hall at the west end."
TOASTS['a4_got_order'] = "Got the Order of Clearance."
TOASTS['a4_got_note'] = "Got Rook's Note."
TOASTS['a4_got_list'] = "Got Duke's Window List."
TOASTS['a4_got_tape'] = "Got Rosie's Mixtape (TEC +2, AGI +1)."
TOASTS['a4_got_belt'] = "Got Birdie's Medal Belt (ATK +3, HP +10)."
TOASTS['a4_got_photo'] = "Got the Photograph, 1959."
TOASTS['a4_fence_open'] = "Kettle Street is open to the west."
TOASTS['a4_tess_ally'] = "Tess is with you."
TOASTS['a4_hint_tide'] = "The tide carries everybody east. The upper half of the beach stays dry."
TOASTS['a4_hint_play'] = "Throw it to Tess."
TOASTS['a4_gate_open'] = "The gate to Seagate Steps is open. The bus stops there now."
TOASTS['a4_harold'] = "Harold takes a dime and thinks it over."
TOASTS['birdie_hint_catch'] = "The gold lane is yours. Hold {guard} in it: catch the barrel and send it back."
TOASTS['birdie_hint_clap'] = "{jump} over the wave."
TOASTS['birdie_hint_pair'] = "Pink lane: hers. Blue lane: yours."
TOASTS['birdie_hint_ours'] = "Stand in the gold ring. {punch} when the circles meet."

LOCKS['oq_kettle west'] = "Light comes through the boards. So does a seagull, faintly."
LOCKS['oq_kettle a4_k1'] = "They're still nailing!"
LOCKS['oq_kettle a4_k2'] = "\"Do mind the step, sir.\""
LOCKS['bw_steps west'] = "CLOSED FOR THE SEASON. The sign doesn't say which season."
LOCKS['bw_steps s1'] = "\"Fair's closed! Come back never!\""
LOCKS['bw_under u1'] = "They come down between the piles!"
LOCKS['bw_under u2'] = "Little Ed is holding the ladder."
LOCKS['bw_midway east'] = "Bolted from this side. Tess is working on it."
LOCKS['bw_midway m1'] = "Family meeting. You are the subject."
LOCKS['bw_midway m2'] = "Little Ed again. Bigger."
LOCKS['bw_carousel west'] = "No lamps past here yet. The dark starts at the second plank."
LOCKS['bw_carousel boss'] = "\"You don't leave in the middle of a game, son.\""

NOTES = [
    "Read the conditions of a scene once, before its first 'set'. a4_fence hands out window_list itself; asked again later, "
    "has:window_list would be true and Price would skip her line.",
    "NAMES: in these pieces the plate shows that name and not the one in characters.json. Portraits stay as they are.",
    "REPLACE ending_diner: the new narrator row takes the place of Dot's 'Well, look at this', so Story.ending_diner_lines still "
    "slots the guests in at index 1. The card with the same sentence leaves the ending cards.",
    "CallBubble draws one line. Break anything over 34 characters into two. Time on the screen: 1.2 s plus 0.045 s a letter, "
    "never under 1.6 s; the next bubble of the same piece comes 0.2 s after the last one has gone.",
    "Several bubbles have a speaker without a body: suds, henderson, abel, garage_man (doors and windows), strands behind the "
    "gate, Birdie's voice from the porch. They need a call_out at a point, not over an actor.",
    "GANG_SAYS strands are the words with the bow. Enemy reads 'says' only for gangs that do not announce; take_bow has to ask "
    "for them (Manners.say(self, 'says', 0.5)).",
    "TOASTS, HUD, LOCKS and NAMES are not in the README's list and act_four_data.py does not read them yet. The lock texts are "
    "those of the plan's JSON, word for word; new is only 'bw_carousel boss'.",
    "birdie_count: three large numbers in the air, no bubble, no speaker. OURS! needs a big gold bubble of its own; the last scene "
    "of the act uses it again.",
    "birdie_ours_hit, _missed, birdie_missed, birdie_dodged and the three calls of a4_play_call are choices of the moment, not a "
    "sequence. All other bubble pieces run in the order in which they stand.",
    "Rows of CHAT and LOOKS are put one behind the other, west, uptown, fair, and the first that holds wins: a row here must "
    "not hold any more when a later file has something to say.",
    "Harold: a dime goes in, toast a4_harold, then the card from LOOKS in capitals, as it stands.",
    "Portraits: desk neutral; georgina neutral; tuck neutral; birdie neutral, happy; pepper neutral, happy. The cousins and the "
    "voices from the doors only have bubbles and need no face for this evening.",
    "Poses used: look_up, offer, lean, lean_on. New small actions: taking nails out of the mouth, turning a hammer round to the "
    "claw, measuring his height against the heart, blowing rust off her hands. All of them can be left out.",
]
