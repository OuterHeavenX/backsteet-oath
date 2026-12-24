# 4. THE STORY OF AFTER HOURS

What this file decides: every scene and every conversation outside the ring and outside a fight, with its final words, its place, its condition and what it leaves behind. Fights, runs, calls and evenings are in files 1 to 3, lamps, tickets, hats and saves in file 5.

**How to read it.** Sizes are game units, 60 ticks are one second, `(x, y)` is where the feet are. All blocks marked `json` are pieces of ONE file, `game/data/after/story.json` (tables `lines`, `bubbles`, `captions`, `short`, `looks`, `npc`, `characters`, `items`, `encounters`, `story`, `own`; a name ending in `<` is laid in front, in `+` behind, see `Content.lay_over`). Merge them with a script, do not type them again: take every code block of this file that is marked `json` and lay the dictionaries into each other; no key occurs twice. A box is `[speaker, mood, text]`, a bubble `[speaker, text]`, a caption `[speaker, text, seconds]`. The scenes are functions of the same name in `game/scripts/after/story.gd` (`extends AfterPart`). A line may be split or a pose changed when the engine asks for it; a word is not changed.

**Places of others.** The rooms of file 2 and 3 are named here `bw_bigtop`, `sx_salt`, `sx_canal`, `sx_kettle`, `sx_pier`. Where a scene needs a spot in them it names an ANCHOR; its number comes from the file that owns the room and goes before the one in this table.

|Anchor|What stands there|Taken here as|
|-|-|-|
|`V.phone`|`ul_vault`: brass wall telephone on the brick pillar between bay 2 and bay 3|(334, 224)|
|`V.wheel`|`ul_vault`: the lever of the winding engine, bay 2|(262, 224)|
|`S.gate`|`sx_salt`: ticket barrier, first thing east of the cage|300|
|`C.car`, `C.walk`|`sx_canal`: open door of the sunken mail car; the pontoon before it|700; 660|
|`K.sign`, `K.stair`, `K.door`|`sx_kettle`: KETTLE STREET in tile; foot of the private stair; first door of a train that has stopped|640; 1100; 520|
|`P.arthur`, `P.phone`, `P.door`|`sx_pier`: the stationmaster's desk; his telephone; first door of a train that has stopped, its long side towards us|900; 940; 1240|
|`P.win1` to `P.win6`|`sx_pier`: the six round windows, from left to right|140 to 900|
|`B.tess`, `B.piano`, `B.drums`, `B.flap`, `B.mid`|`bw_bigtop`: ringside table; piano; drum stool behind it; way out at the back; middle of the ring|from file 2|

## 1. The story on one page

Three people in this city went away and said nothing. Nico was two years late. Frank Sorrel, who played the drums behind Rosie Navarro and is Tess's father, is nineteen years late and has lived two bus stops away. A railroad is forty-nine years late, and its stationmaster has apologized every year. **Everything in After Hours is something that arrives late and is taken in anyway, or is not; and somebody has to stand at the door and decide.** That is Tess, four times: for a ticket, for a drummer, for a letter, and last for herself.

**The love story goes on with its own two flaws.** He used to tell her late: this time it takes him six seconds. She can only say things into a microphone: this time she meets the one man in Bellwether a microphone does not reach, and has to say it to his face, and then again. After that she can ask Nico. She thinks the microphone is off.

|Hook, already in the game|Where it is paid here|
|-|-|
|"Your father was a drummer. He was worse." (`a4_name_1`)|section 5|
|"Next time somebody offers you a deal about me, I hear it first." "Same day." (`a4_late_3`)|`ah_drum4`, `ah_drum6`, `ah_roof_3`|
|YOU HAVEN'T TOLD HER 0:07, "...Personal best." (`a4_tell`)|`ah_drum4`|
|"It's a BUS, Nico. It has a schedule." (`tess_neon`)|`ah_drum6_tell`, `ah_drum7_1`, `ah_drum8`|
|KNOCK ON THE BEAT, the sign on the booth door in `int_records`|`ah_drum8`|
|"I'd carry the suitcases." (`tess_epilogue`), "You trip over it every day." (`tuesday_1`)|`ah_hatch`|
|FOR ARTHUR, WHO HATED THE SEA AND CAME EVERY DAY, and the jar somebody still fills (`bw_steps`)|`ah_plaque`, letter 11|
|"I looked back. Nobody waved." "I had four plates on my arm." (`a4_dawn_3`)|`ah_open6`, once, and nowhere before|
|"You know what it cost me? Bus fare." (`a4_crown_3`)|`ah_open1`|
|The door frame, G. 1933 to '39|`ah_open2`, letter 12|
|"There's a Vance sells hamburgers. No relation." (`a4_nana_1`)|letter 8|
|"Don't ask about the eel." (`sal_chat`)|letter 6, and a window on Opening Day|
|BIRDIE STRAND LIFTS A PIANO. AND THE PIANIST. (the wall in `bw_carousel`)|the wedding photograph|
|"I love you. That's the whole package." "...Do I have to sign for it?" (`a4_gondola`)|`ah_roof_2`, the other way round|
|"Is it still going?" "I think you have to turn it off." (the tape, `a4_tape`)|`ah_roof_4`, word for word|
|"You're not looking at the camera in the last one." (`photo_strip`)|the last line under the wedding photograph|

**Two new people.** *Arthur Day*, 74, stationmaster: speaks for the railroad ("we regret"), says sir, Miss and madam, is never in a hurry and never late, apologizes before he hits. *Frank Sorrel*, 54, drummer: short sentences, a man who has got used to answering the wrong question; he looks at mouths and feet, never into eyes for long. He is deaf since 1969. **Nobody in this file says "sorry".** Arthur regrets, in the name of the line; the others do something about it.

**Sizes.** About 570 boxes in 140 short pieces (a scene is mostly two or three pieces with something happening in between), 70 bubbles, 74 lines of people in the street, 13 letters: about 40 minutes of reading, spread over all three loops; a player who wants only the lamps can skip every one of them. Longest stretch without playing: 14 boxes. The roof is longer, and the player signs in the middle of it.

## 2. When what happens

### 2.1 The book
Everything here is kept in `GameState.after.story` (New Game+ keeps it), not in flags. One new term for conditions, in `GameState._term`: `ah:key` is true when `after.story.key` is set and not 0; `ah:key>=n` and `ah:key==n` compare. Next to it `calls>=n` (calls won), `evenings>=n` (Big Top evenings won at least once), `letters>=n` (delivered); `lamps>=n` exists.

`list fresh(a lamp has come on since the list) tent card phone(1 answered, 2 once more after the opening) salt canal kettle hatch arthur(1 met, 2 beaten) plaque asked price day(0 to 6, the step of Opening Day that is on) opened cap reply(1, 2) off(0 to 10) drum(0 to 8) told_drum(seconds) stand(0 next to her, 1 between them, 2 where she can see him) home kid m25 m50 m75 roof wed bench(letter 11 is delivered) abel(1 letter 4 is delivered, 2 they have met) since4 since8`, `found` and `given` (bits of the twelve letters), `l5b l11a`, `sign` (his signature, at most 160 points).

### 2.2 The rules
1. **One scene per visit.** Whoever comes into a room gets at most one scene that starts by itself. If several are due, the first in the table of 2.3 plays, the others wait for the next visit.
2. **Never in the way.** None of them starts during `quiet_streets()`, a wave, a call, a bout or a run, nor in the stages `tess_raid`, `a4_tell`, `a4_date`, `a4_sunrise`.
3. **Set first, then speak.** Book entry and things are given before the first box; SKIP ends the conversation and leaves everybody where the last direction puts them. Stretches without words that last longer than eight seconds carry `Things.Skipper`. The exceptions are played, not told: `drum>=4` is set when he reaches her, `day` at each step of Opening Day, `roof` when he has signed.
4. **NEXT CALL goes through the booth** when a moment of section 4 is due: `int_records` loads at `x:226`, the moment plays, the call board opens by itself.
5. **The card without words.** When a step of the silent caller is due (1, 2, 5), the call board shows one card more: LINE 3, `...`, PAYS NOTHING. It stays until it is taken; taking it plays the scene. Whoever never opens the board hears the telephone ring in the shop instead and answers it with ACTION at (226, 238).

### 2.3 Scenes that start by themselves, in order of precedence
|Id|Room, x|Condition|
|-|-|-|
|`ah_calls`|`int_records`, 0|`!ah_calls_seen`, and either `stage==underline & tess_roof_done` (she is upstairs) or `tess_raid_done` and she stands behind the counter. The one scene here with an ordinary flag: it belongs to the main story and comes again in New Game+|
|`ah_list`|`int_diner`, 0|`act4_welcomed & !ah:list`|
|`ah_open1` to `ah_open6`|section 7|`ah:day>=1 & !ah:opened`|
|`ah_reply1`|`int_diner`, 0|`ah:opened & lamps>=40 & !ah:reply`, two visits after Opening Day at the earliest|
|`ah_m50`, `ah_m75`|`int_diner`, 0|`ah:list & lamps>=50 & !ah:m50`; `ah:m50 & lamps>=75 & !ah:m75`|
|`ah_roof`|`oq_roof`, 0|`lamps>=100 & !ah:roof`|
|`ah_m25`|`oq_roof`, 0; in `int_records` her voice from the stairs calls him up|`ah:fresh & lamps>=25 & !ah:m25`|
|`ah_drum4`|`int_records`, 0|only if he left the tent without telling her: `ah:drum==3`|
|`ah_home`|`int_records`, 0|`ah:drum>=7 & !ah:home`|
|`ah_drum8`|`int_records`, 0|`ah:home & !ah:drum>=8`, three visits later|
|`ah_off1` to `ah_off10`|`int_records`, 0|section 4|
|`ah_phone`|`ul_vault`, 0|`ah:card & !ah:phone`|
|`ah_phone_after`|`ul_vault`, 0|`ah:opened`, once|
|`ah_drum3`, `ah_drum6`, `ah_drum7`|`bw_bigtop`, after the main event, before the lights|section 5|
|`ah_plaque`|`bw_steps`|follows `ah_arthur_after`; alone on the next visit if that was broken off|
|`ah_abel`|`oq_kettle`|the first visit after letter 4|

By speaking to somebody: `ah_tent` (Birdie, `bw_carousel`), `ah_card` (Otis), `ah_ask_tess` (Tess), `ah_price` (Price), `ah_day` (Tess), the letters (section 8).
Everything in this file that belongs to the time after the ending carries `act4_done` in its condition as well, so that nobody congratulates Nico on his wedding in the first act of New Game+.

## 3. How it begins

### 3.1 In the middle of the main story: `ah_calls`
**She is upstairs** (stage `underline`, the night after the roof). `int_records`, he comes in from the street. Nobody behind the counter, the booth is dark, its telephone rings (`phone_ring`, every 90 ticks, a small light on the switchboard at x 208 blinks with it). Her voice comes from the stairs, `voice` at (588, 170):

```json
{"bubbles": {"ah_calls_up": [["tess", "Nico! Line two! The phone's down THERE and I'm up HERE!"]]},
 "lines": {
 "ah_calls_ring": [
  ["nico", "neutral", "Rosie's Records. We're closed. I think."],
  ["alvarez", "angry", "There are four men with chains on my street, young man, and not one of them is on a leash!"],
  ["tess_radio", "happy", "Caller, you're on the air. That's not a wrong number you've got there. That's a delivery boy."],
  ["nico", "surprised", "I'm on the RADIO?"],
  ["tess_radio", "happy", "You're on the radio. Say something useful."],
  ["nico", "neutral", "...I'm on my way. The rest can wait ten minutes."],
  ["tess_radio", "neutral", "You heard him, Kettle Street. If there's trouble on your corner, call me. I know a guy."]],
 "ah_calls_booth": [
  ["tess", "neutral", "You've got good timing. I've got three lines blinking and two hands."],
  ["nico", "neutral", "What do they want?"],
  ["tess", "neutral", "The bosses went home. Some of the boys didn't get the memo. People call me before they call the police."],
  ["nico", "happy", "And who do you call?"],
  ["tess", "happy", "I know a guy."]]}}
```
He walks to the booth by himself (250, 240), `phone`. On "I'm on the RADIO?" his own voice comes back half a second late out of the radio on the counter (`radio`, short, x 400). After the last box the call board opens by itself with one card, the easiest call of the Old Quarter. From here on the ON AIR lamp over the booth (x 192) is lit whenever the board has calls.

**She is in the shop** (the player has waited, or it is after the raid): Tess (196, 238) in the booth, `headphones`, three lights blinking, Nico (250, 240): `ah_calls_booth`. Then the same board.

Before the ending nobody mentions lamps. Calls won early count: their lamps come on, one after the other, when Eli opens the list.

### 3.2 After the ending: `ah_list`
`int_diner`, first time in the room after Dot's welcome (`act4_welcomed`); if he is already in it, when he walks towards the door. Eli (150, 262) `sit` with a stack of gray files, Mara (200, 270), Dot (380, 246) behind the counter, Nico walks to (250, 268). It is evening; outside the window the lamp at the curb is dark. That is seen before anybody says it.

```json
{"lines": {
 "ah_list_1": [
  ["eli", "neutral", "I've been reading Greyline's mail. It's legal now. It's still awful."],
  ["nico", "neutral", "What's that one?"],
  ["eli", "neutral", "'Schedule of Lamps Discontinued, 1979 to 1988.' One hundred. They bought the city's lights and switched off one street at a time."],
  ["mara", "angry", "A dark street sells cheaper."],
  ["eli", "happy", "But look. Every lamp has a line for a keeper. Somebody signs, and the city has to switch it on. It's their own form."],
  ["dot", "neutral", "Which one's mine, hon?"],
  ["eli", "neutral", "The one outside your door."]],
 "ah_list_2": [
  ["dot", "neutral", "Last time I signed for a whole neighborhood."],
  ["nico", "happy", "This one's just the light."]],
 "ah_list_3": [
  ["dot", "neutral", "And Birdie called. She's found something in the loft. It's either a tent or a whale."],
  ["mara", "neutral", "And Otis called. His rails are humming, and there's no train on them."],
  ["eli", "neutral", "And Tess called. She says you know what she wants. Line two."],
  ["nico", "happy", "I've only got two feet."],
  ["dot", "happy", "Then eat something first, hon."]],
 "ah_list_3_no9": [
  ["dot", "neutral", "And Birdie called. She's found something in the loft. It's either a tent or a whale."],
  ["mara", "neutral", "And Otis called. He says Number 9 won't dig herself out."],
  ["eli", "neutral", "And Tess called. She says you know what she wants. Line two."],
  ["nico", "happy", "I've only got two feet."],
  ["dot", "happy", "Then eat something first, hon."]]}}
```
1. After part 1 Dot comes round the counter (she never does that without a plate) and signs, `write`, 60 ticks. The lamp outside the window buzzes, blinks twice and stays (`lamp_on`; light falls across the floor, x 300 to 420). Dot looks at it, not at the paper. Part 2.
2. The map of the hundred lamps opens for the first time, by itself: the twelve of the pier come on in one row, then one by one what he has earned already, 8 ticks each, then the number. Closing it goes on.
3. Part 3. (`ah_list_3_no9` as long as `quest:train4` is not done; Otis's job is then the way to loop C.) SKIP: the map is shown even so, once.

The clipboard with the list is a thing he owns now (`lamp_list`). He carries it for the rest of the file, and it is what she asks him to bring to the roof.

### 3.3 The tent: `ah_tent`
`bw_carousel`, speaking to Birdie (1010, 238), after the list. She has a mountain of folded canvas on her shoulder (`hold`), red and cream, a rope end drags. Nico takes a corner (`carry`) and is pulled one step forward. After the last box the canvas goes through the door with both of them behind it; the next picture is file 2's.

```json
{"lines": {"ah_tent": [
  ["birdie", "happy", "Grab that end, son. No, the other end. It's got about nine."],
  ["nico", "surprised", "What is it?"],
  ["birdie", "neutral", "The Strands' big top. Folded since '69. There's a sandwich in it somewhere. Don't eat the sandwich."],
  ["nico", "neutral", "And what goes in it?"],
  ["birdie", "happy", "People, son! Two at a time. They shake hands, they knock each other about, they take a bow."],
  ["nico", "neutral", "A fight."],
  ["birdie", "neutral", "A SHOW. In a fight nobody claps."],
  ["nico", "happy", "Who'd come?"],
  ["birdie", "happy", "I've written to everybody you ever beat up. They've all said yes."]]}}
```

### 3.4 The rail: `ah_card`
`ul_station`, speaking to Otis, `quest:train4=done`. He is not at his post: he kneels at the edge of the platform (430, 240) with one hand on the rail. Nico (462, 240) does the same (`kneel_fix`). A hum so low that the iPad hardly plays it, so it is also seen: the water in a bucket at x 480 has rings in it, once a second.

```json
{"lines": {"ah_card": [
  ["otis", "neutral", "Put your hand on the rail, son. No. Flat."],
  ["nico", "surprised", "It's humming."],
  ["otis", "neutral", "And Number 9's been asleep since supper. That isn't her. That's from further on."],
  ["nico", "neutral", "What's further on?"],
  ["otis", "sad", "LINE 4 GOES TO THE SEA. That card hung over my head for forty years. Every summer some kid asked me if it was true."],
  ["nico", "neutral", "What did you tell them?"],
  ["otis", "sad", "'Not today.' They dug for two years, '37 to '39. Then came the storm, and nobody ever mentioned it again."],
  ["otis", "neutral", "There's a telephone in the winding house. It rings every evening at 6:15. I never picked it up. It isn't my line."]]}}
```

## 4. Off the air
Ten times two people who work nights and live over the shop. They play when he comes back from something, before the next thing, and each one is over in fifteen seconds. Unless the table says otherwise: a long record is running (low, `velvet_piano`), the ON AIR lamp is off, Tess (196, 238) in the booth with one headphone off her ear, Nico (250, 240) leaning in its door. While she sits upstairs (stage `underline`) numbers 1 and 2 play on `oq_roof`, Tess (318, 266), Nico (368, 268). After the last line half a second of nothing, then she turns back to her lights and the board opens.

|No.|Due at|What is seen|
|-|-|-|
|1|2 calls, or 16 lamps|He is out of breath. He tries not to be.|
|2|5 calls, or 22|He sits on the armchair (500, 236), she kneels before him (522, 240), `kneel_fix`, with the first aid tin. Bandage on his left hand for the next two visits.|
|3|8 calls, or 30; `act4_done`|Since the ending his courier bag has stood by the street door, x 118. She stands beside it, foot against it (140, 240). Afterwards it is gone, and a hook by the roof door (x 560) has a bag on it for good.|
|4|12, or 36|Morning light. She comes down the stairs (560, 240) with a slip of paper, he comes in from the street and stops at (470, 240). The only one that is seen by day.|
|5|15, or 42|She behind the counter (382, 254), he before it (424, 270). He puts a record on the counter as if it were evidence. Eight bars of polka from the listening post (534); she files it, second shelf from the bottom.|
|6|18, or 48|A trumpet on the air. She watches the clock, not him.|
|7|21, or 55|A request slip in her hand. After the last line both kneel at the lowest shelf of the record wall (330 and 352, 244), side by side, `kneel_fix`, and look for it, 3 s.|
|8|24, or 62|He at the foot of the stairs (520, 240), she on the last step (572, 240) with the bat over her shoulder. From upstairs a gull (`gulls`), then something falls. A white feather lies on the counter from now on.|
|9|28, or 70|He at the bins (70, 240), back to the window. Outside the 6:15: brakes, door, away; the light of its windows walks along the record wall, 90 ticks. His head does not move. She looks at him the whole time.|
|10|88 lamps, `ah:m75`|She stands in the booth with her back to the door, index cards in her hand, speaking into a microphone that is not plugged in: the plug lies on the counter, x 330.|

```json
{"lines": {
 "ah_off1": [
  ["tess", "neutral", "What's it sound like out there? The show."],
  ["nico", "neutral", "You're in every window. I run down the street and I don't miss a word."],
  ["tess", "happy", "...And the coughing?"],
  ["nico", "happy", "That's in every window too."]],
 "ah_off2": [
  ["tess", "neutral", "Hold still."],
  ["nico", "neutral", "It's nothing."],
  ["tess", "neutral", "It's nothing all over my request cards."],
  ["nico", "neutral", "You're good at this. When you came off Benny's roof, I..."],
  ["tess", "happy", "Fainted."],
  ["nico", "neutral", "It was YOUR knee. It was a lot of knee."]],
 "ah_off3": [
  ["tess", "neutral", "You live upstairs. Your bag lives by the door."],
  ["nico", "neutral", "It's handy there."],
  ["tess", "neutral", "It's packed, Nico."],
  ["nico", "neutral", "...It's not packed. I just never unpacked it."],
  ["tess", "neutral", "Second drawer. I moved my socks. Don't make a speech."],
  ["nico", "tender", "Which half's mine?"],
  ["tess", "happy", "It's a DRAWER. It doesn't have halves."]],
 "ah_off4": [
  ["nico", "neutral", "You're asleep when I go out. I'm asleep when you come up."],
  ["tess", "neutral", "That's what the coffee pot's for."],
  ["nico", "surprised", "You read the notes?"],
  ["tess", "neutral", "'Gone. Back.' That's not a note. That's a telegram."],
  ["nico", "neutral", "It says 'back'."],
  ["tess", "tender", "Yeah. I read that part twice."]],
 "ah_off5": [
  ["nico", "neutral", "I own one record. Where does it go?"],
  ["tess", "surprised", "It's POLKA."],
  ["nico", "neutral", "It was a dime. I had a room in the city and nothing to play it on."],
  ["tess", "neutral", "So what did you do with it?"],
  ["nico", "neutral", "Looked at it."],
  ["tess", "tender", "...Give it here."]],
 "ah_off5_b": [
  ["tess", "happy", "That's AWFUL. U, for Uncles."]],
 "ah_off6": [
  ["tess", "neutral", "Ninety seconds of trumpet. Quick. One thing you're scared of."],
  ["nico", "neutral", "The phone at six in the morning. You?"],
  ["tess", "neutral", "That the red light's on, and I'm talking, and nobody's out there."],
  ["nico", "neutral", "There's one."],
  ["tess", "happy", "I know. I can hear you run."]],
 "ah_off7": [
  ["tess", "neutral", "A man called for Mom today. He wanted to know if she still had that trumpet record."],
  ["nico", "neutral", "What did you say?"],
  ["tess", "sad", "I said she's out."],
  ["nico", "neutral", "...What did he say?"],
  ["tess", "neutral", "He'll try again Tuesday."],
  ["nico", "tender", "I can pick up on Tuesday."],
  ["tess", "neutral", "No. Help me find the record."]],
 "ah_off8": [
  ["tess", "angry", "The window stays OPEN."],
  ["nico", "angry", "It's STUCK open. There's a gull in the kitchen."],
  ["tess", "angry", "It's been stuck since I was four! You get used to the gulls!"],
  ["nico", "neutral", "...Are we fighting?"],
  ["tess", "neutral", "We're discussing. I'm only holding the bat because I was dusting."],
  ["nico", "neutral", "What are you writing?"],
  ["tess", "happy", "'Arguments, September.' It goes under A."],
  ["nico", "happy", "Who won?"],
  ["tess", "happy", "It's a compilation."]],
 "ah_off9": [
  ["tess", "neutral", "You didn't look."],
  ["nico", "neutral", "At what?"],
  ["tess", "neutral", "The 6:15. It went by. You always look."],
  ["nico", "neutral", "...Was it on time?"],
  ["tess", "tender", "You didn't LOOK, Nico."],
  ["nico", "happy", "I'm in J. There's a lot of J."]],
 "ah_off10": [
  ["tess", "tender", "...and I would like, for the rest of my..."],
  ["tess", "surprised", "You're not supposed to be back!"],
  ["nico", "neutral", "I'm early."],
  ["tess", "angry", "You're never EARLY!"],
  ["nico", "neutral", "For the rest of your what?"],
  ["tess", "neutral", "Week. For the rest of my week. Rain. It's the weather report."],
  ["nico", "neutral", "It's dry out."],
  ["tess", "neutral", "Then it's a very good report."]]}}
```
Number 8 plants letter 12 (the window sticks), number 9 answers `a4_dawn_3` and the first picture of the game without anybody saying so. When all ten are over a line of these turns up over their heads now and then, at the booth, when he comes in and nothing is due (`bubbles`, one per visit, in order, then from the start):

```json
{"bubbles": {
 "ah_small1": [["tess", "Coffee's cold."], ["nico", "I like it cold."], ["tess", "Liar."]],
 "ah_small2": [["nico", "Funk's in the B's."], ["tess", "He likes Breakfasts."]],
 "ah_small3": [["tess", "You've got soot on you."], ["nico", "It's salt."], ["tess", "It's BLACK, Nico."]],
 "ah_small4": [["nico", "What's playing?"], ["tess", "Us, in about a minute."]],
 "ah_small5": [["tess", "Second drawer won't shut."], ["nico", "I bought a shirt."], ["tess", "...One WHOLE shirt."]]}}
```

## 5. The drummer
Frank Sorrel played behind Rosie from 1959 to 1969. He had been losing his hearing since 1966 and told nobody; Rosie noticed and counted him in, every night, two fingers behind her back. In the winter of 1969 the second ear went. He would not be the man she had to carry together with a child, so he left, two bus stops, to the one place where nobody notices a deaf man: the drop hammer in Otto Kragg's foundry. Since Tess is on the air he calls the station. He holds the receiver against his jaw, feels the buzz of her voice, and drums what he can remember of a waltz. He always leaves out the last beat. That one was Rosie's.

**What Tess has to learn, and why it is this man.** She can say anything to a microphone. A microphone is no use here.

**On the photograph of 1959** (pinned to the booth window, x 214) four men look into the camera and one looks at the singer's feet. It has a look spot from the start; nobody points at it.

|Step|Due|Where|What he learns|
|-|-|-|-|
|1|3 calls won, or 1 evening|the wordless card, booth|Somebody calls and does not speak.|
|2|8 calls, or 2 evenings; `act4_done`|the wordless card, booth|It is a waltz, one beat short.|
|3|3 evenings; `ah:drum>=2`|the tent, after the main event|His name.|
|4|at once|the tent|**He tells her.** The clock runs.|
|5|3 calls after step 4, or 5 evenings|the wordless card, booth|She tells him everything. He hangs up.|
|6|5 evenings; `ah:drum>=5`|the tent, then the bench outside|Where he was, why, and what he is afraid of. Told to her the same day.|
|7|7 evenings; `ah:drum>=6`|the tent|**Where Nico stands.** What she decides.|
|8|three visits to Rosie's after 7|the booth|He knocks.|

From evening 2 to evening 6 somebody drums along in the last third of the main event: brushes, very light, under Walter's piano. Whoever looks sees a man's back behind the piano. When the lights come on the stool is still turning.

### 5.1 Steps 1 and 2: `ah_drum1`, `ah_drum2`
Booth. Tess (196, 238), Nico (250, 240). Finger drumming on wood, close to the receiver, 3/4, 132 beats a minute; the last beat of every eighth bar is missing (`fingers_short`).

```json
{"lines": {
 "ah_drum1": [
  ["tess_radio", "neutral", "Caller, you're on the air."],
  ["narrator", "neutral", "Nobody speaks. Somewhere, fingers drum on wood."],
  ["tess_radio", "happy", "Take your time. We're open till three."],
  ["narrator", "neutral", "The fingers stop. They start again. Then a click."],
  ["nico", "neutral", "Wrong number?"],
  ["tess", "neutral", "Wrong numbers hang up FAST."]],
 "ah_drum2": [
  ["tess", "neutral", "Line three. It's my drummer."],
  ["nico", "surprised", "He's got a name?"],
  ["tess", "neutral", "He's got a SCHEDULE. Listen. One, two, three. One, two, three. Who calls a radio station to drum a WALTZ?"],
  ["tess_radio", "neutral", "Sir, we have people who do that with instruments."],
  ["narrator", "neutral", "He keeps going. He stops one beat before the end."],
  ["tess", "angry", "Every time! One short! It drives me up the WALL."]],
 "ah_drum2_b": [
  ["narrator", "neutral", "Far away, one finger taps it back."],
  ["tess", "surprised", "...Huh."]]}}
```
Between `ah_drum2` and `ah_drum2_b` she taps the missing beat on the microphone with her pencil, once. Three seconds of line noise. After "...Huh." Nico looks at the photograph on the booth window a moment too long (his head only, 40 ticks), and says nothing. That silence costs him nothing yet: he does not know, he only wonders.

### 5.2 Step 3, a name: `ah_drum3`
`bw_bigtop`, after the third main event. The applause is over, the tent dark, one work lamp over the piano. Walter at `B.piano` plays the last page. Nico at `B.piano` + (60, 14). Behind Walter the drum stool turns, slower and slower, 5 s, and stops.

```json
{"lines": {
 "ah_drum3": [
  ["nico", "neutral", "Who's that on the drums?"],
  ["walter", "neutral", "What drums, sir?"],
  ["nico", "neutral", "The ones that just stopped."],
  ["walter", "neutral", "I don't turn around, sir. If you turn around, he goes."],
  ["walter", "sad", "I'd know that left foot anywhere. It's always a hair early."],
  ["nico", "neutral", "What's his name?"],
  ["walter", "sad", "Frank Sorrel. He kept time, sir. It's the only thing he ever kept."],
  ["nico", "surprised", "...Does Tess know?"],
  ["walter", "neutral", "I was hoping you'd be quicker than I've been, sir."]]}}
```

### 5.3 Step 4, he tells her: `ah_drum4`
The box closes and the clock is at the top of the screen, the one from Act IV, **counting up: YOU HAVEN'T TOLD HER 0:00.** No hint, no arrow. Tess stands at `B.tess` and winds up a cable, `B.piano` is 330 units away: six seconds. He has the stick; nothing is in the way but sawdust. When he is within 40 units of her the clock stops (`told_drum`) and the scene plays. After 45 s she comes to him. Whoever stops playing in between (`drum` is 3) finds her at Rosie's next time: the scene plays there, with the slow answer, and what she sweeps is the shop.

```json
{"lines": {
 "ah_drum4_1": [
  ["nico", "neutral", "The man on the drums is your father. Frank Sorrel. Walter knew his foot."],
  ["tess", "neutral", "...How long have you known?"]],
 "ah_drum4_fast": [
  ["nico", "neutral", "{told_drum}. I walked. It's sawdust."],
  ["tess", "tender", "...Personal best."]],
 "ah_drum4_slow": [
  ["nico", "sad", "{told_drum}. I was looking for a good way to say it."],
  ["tess", "neutral", "There isn't one. That's why you run."]],
 "ah_drum4_2": [
  ["tess", "neutral", "One, two, three."],
  ["nico", "neutral", "What?"],
  ["tess", "angry", "Line three, Nico! That's HIM! I told him to use an INSTRUMENT!"],
  ["nico", "tender", "What do you want to do?"],
  ["tess", "neutral", "Sweep. I want to sweep this ring. Don't help."]]},
 "bubbles": {"ah_drum4": [["tess", "You're not helping."], ["nico", "No."], ["tess", "Good."]]}}
```
`ah_drum4_fast` up to 12 s. Then she takes the broom from the tent pole and sweeps the ring from left to right, along the whole picture, 9 s; he sits down on the ring's edge (`sit`), where she can see him, and does not help. The bubbles come at the third second. When she reaches the drums she sweeps around the stool, carefully, and leaves it standing as it was. Dark. (Skipper after 2 s.)

### 5.4 Step 5, four minutes: `ah_drum5`
Booth. He puts a record on at the listening post (534) by himself, she puts her hand flat on the switch and **the ON AIR lamp goes out: seen big, with its click.** (On the roof, later, she will believe the same click.) Drumming in the receiver.

```json
{"lines": {
 "ah_drum5_1": [
  ["tess", "neutral", "Put a record on. A long one."],
  ["tess", "neutral", "I know it's you."],
  ["narrator", "neutral", "The drumming stops."],
  ["tess", "sad", "I was four. All I've got is a breakfast table that wouldn't keep still."],
  ["tess", "angry", "She told people it was a choir. At Christmas I held her hand, and it kept TAPPING. The doctor said that was the stroke."],
  ["tess", "sad", "It was your part."],
  ["tess", "angry", "Say something."],
  ["narrator", "neutral", "Nothing. Then, very carefully: one, two, three. Click."]],
 "ah_drum5_2": [
  ["tess", "angry", "...He heard all that. And he DRUMMED."],
  ["nico", "neutral", "I was behind you. Should I have said something?"],
  ["tess", "neutral", "No. But next time stand where I can see you. I say it better when I can see you."]]}}
```
Between the parts 2 s. The receiver stays in her hand. The last line is the only hint for step 7 and is not repeated.

### 5.5 Step 6, the bench: `ah_drum6`
After the fifth evening. As soon as the main event is over a man in a brown jacket goes out through `B.flap`, 60 units a second, a pair of brushes in his back pocket. The player follows (exit), `bw_midway`, night, empty; Frank walks west, always 70 units ahead however fast Nico is. ACTION calls after him; after 6 s Nico calls by himself.

```json
{"bubbles": {"ah_drum6_a": [["nico", "Mr. Sorrel."]], "ah_drum6_b": [["nico", "Mr. Sorrel? Wait up."]], "ah_drum6_c": [["nico", "FRANK!"]]},
 "lines": {
 "ah_drum6_1": [
  ["frank", "surprised", "You'll have to stand in front of me, son. I get it off your face."],
  ["nico", "surprised", "...You can't hear."],
  ["frank", "neutral", "The left one went in '66. The right one in '69. I watch the feet."],
  ["nico", "neutral", "You call her. Every week."],
  ["frank", "neutral", "I hold it against my jaw. I can feel her pick up. She buzzes higher than her mother."],
  ["nico", "sad", "She told you everything. On that telephone."],
  ["frank", "neutral", "She talked for four minutes. Best four minutes I've had in years. What did she say?"],
  ["nico", "neutral", "...She'll want to tell you that herself."],
  ["frank", "sad", "That's what I'm afraid of. She'll say it once, and I'll miss it."]],
 "ah_drum6_2": [
  ["nico", "neutral", "Where've you been?"],
  ["frank", "neutral", "Kragg's foundry. The drop hammer. Everybody's deaf there. Nobody asks."],
  ["nico", "surprised", "That's two stops."],
  ["frank", "sad", "Rosie counted me in. Two fingers, behind her back, every night, so nobody would know. She had a kid to count for."],
  ["frank", "neutral", "So I left. I thought I was doing her a favor."],
  ["nico", "neutral", "I did somebody that favor once. It wasn't one."],
  ["frank", "neutral", "Don't tell the girl you saw me."],
  ["nico", "neutral", "Can't. House rule. Same day."]],
 "ah_drum6_tell": [
  ["nico", "neutral", "He can't hear, Tess. Not since '69. On the phone he only got the buzz."],
  ["tess", "surprised", "Not one WORD?"],
  ["nico", "neutral", "He said it was the best four minutes he's had in years."],
  ["tess", "angry", "That was the best thing I ever said on a TELEPHONE!"],
  ["tess", "neutral", "...Where is he?"],
  ["nico", "neutral", "The foundry. Two stops."],
  ["tess", "angry", "There's a BUS, Nico!"],
  ["tess", "neutral", "He always goes before the lights come on. Who does the lights?"],
  ["nico", "neutral", "Eli."],
  ["tess", "neutral", "I'm going to have a word with Eli."]]}}
```
1. None of the three calls makes him turn. He stops only when the player has run past him and stands in front of him (Nico's x at least 30 units west of his). That is the scene: the player finds out with his feet. After 20 s Frank stops by himself at the rail and sees Nico's shadow.
2. Part 1, face to face, 44 units apart, both under one lamp so that Frank can see the mouth. When Nico looks away Frank loses him: on "...She'll want to tell you" Nico looks at the sea and Frank bends to see his face.
3. They walk to the bench at `bw_wheel` x 1020 (played, `walk_together`, 5 s), sit down, surf. Part 2. Frank's fingers drum on the wood of the bench the whole time, one beat short.
4. Fade, `bw_bigtop`: he comes in through `B.flap` and has the stick; Tess is at `B.tess`, the only lamp is hers. When he is with her: `ah_drum6_tell`. There is no other way out of this evening.

### 5.6 Step 7, where Nico stands: `ah_drum7`
After the seventh main event. Dark, brushes, piano. Frank gets up before the last chord as always, takes his jacket, five steps towards the flap. Then **every lamp in the tent comes on at once** (`breaker`, 0 ticks, no fade). He stands in the middle of the light with his jacket in his hand. Eli is hanging from the big lever at the tent pole.

```json
{"bubbles": {"ah_drum7_eli": [["eli", "Was that right? Tell me that was right."]], "ah_drum7_a": [["tess", "Nico. You're in my light."]], "ah_drum7_end": [["tess", "There."]]},
 "short": {"ah_where": "Where do you stand?"},
 "lines": {
 "ah_drum7_1": [
  ["frank", "neutral", "I was just going."],
  ["tess", "neutral", "I know. Watch my face."],
  ["tess", "neutral", "Nineteen years. Two stops. There's a BUS."],
  ["frank", "neutral", "It goes right past the hammer. I used to look who was on it."],
  ["tess", "neutral", "You stood at the gate in January. You were tapping on the rail. I thought you were cold."],
  ["frank", "sad", "I couldn't tell when they'd finished singing."],
  ["frank", "sad", "That time on the telephone. The long one. I only got the buzz."],
  ["tess", "neutral", "...Then I'll say it again."],
  ["narrator", "neutral", "She says it again. All of it, slowly. Walter plays, so nobody else can hear. It takes two waltzes."]],
 "ah_drum7_2": [
  ["tess", "neutral", "The band's short a drummer. That's not forgiveness. That's a vacancy."],
  ["frank", "neutral", "What are the hours?"],
  ["tess", "neutral", "Till the lights come on. Every night. That's the job."]],
 "ah_drum7_kid": [
  ["tess", "neutral", "And I was a good kid. In case you were wondering."],
  ["frank", "sad", "...I was wondering."]]}}
```
**The choice is made with the stick, not in a box.** Tess lays the microphone on her table (`click`, seen big) and walks into the ring, slowly, 34 units a second. With `M` = `B.mid`: Frank stands at M + (44, 0), she stops at M + (0, 0), so that he can see her. For as long as she walks and 3 s longer the player has the stick, the line `ah_where` at the top, and three soft pools of light on the sawdust:

|Where, radius|Book `stand`|What it does|
|-|-|-|
|M + (-26, 12), 22: **next to her**|0|She takes his hand without looking and holds on. For the length of two waltzes.|
|M + (22, 8), 16: **between the two of them**|1|She waits. Bubble `ah_drum7_a`. She takes his sleeve and moves him aside like a chair; he stays there, where he has been put.|
|M + (92, 6), 26: **behind Frank, where she can see him**|2|She looks at him over Frank's shoulder, once, and nods. Then she talks. She does not stop once. `ah_drum7_kid` follows part 2.|

Whoever stands nowhere in particular, or skips, stands next to her. No answer is wrong; only the third is what she asked for.

During the narrator's box no words are shown and nothing is explained: camera on the two of them from the side, 8 s, `velvet_piano`; Frank's fingers, which have never stopped, stop. After part 2 (and the kid) he hangs his jacket over the stool, sits down, picks up the brushes, and **plays one single beat: the one that was always missing** (`beat_last`). 1 s. `ah_drum7_end`. From now on he is on the drums on every evening until the last lamp is out, also in the eighth one's bow.

### 5.7 At home, and the door: `ah_home`, `ah_drum8`
`ah_home`, the next time at Rosie's; she behind the counter, he before it.

```json
{"lines": {
 "ah_home_0": [
  ["tess", "neutral", "How's the hand?"],
  ["nico", "neutral", "I can feel two of the fingers."],
  ["tess", "happy", "They were long waltzes."],
  ["tess", "neutral", "...I forgot to tell him something."],
  ["nico", "neutral", "What?"],
  ["tess", "neutral", "That I was a good kid."],
  ["nico", "tender", "He's got hours now. Tell him tomorrow."]],
 "ah_home_1": [
  ["tess", "neutral", "You stood in front of me."],
  ["nico", "neutral", "I know."],
  ["tess", "neutral", "I had it."],
  ["nico", "neutral", "I know."],
  ["tess", "tender", "It was nice, though. Don't do it again."],
  ["tess", "neutral", "...I forgot to tell him something. That I was a good kid."],
  ["nico", "tender", "He's got hours now. Tell him tomorrow."]],
 "ah_home_2": [
  ["tess", "neutral", "You didn't say a word in there."],
  ["nico", "neutral", "You didn't need one."],
  ["tess", "tender", "No. But I could see you."]],
 "ah_drum8_1": [
  ["tess", "surprised", "...That's on the beat."],
  ["frank", "neutral", "There's a sign."],
  ["tess", "neutral", "Nobody ever DOES it."],
  ["frank", "neutral", "I took the bus."],
  ["nico", "neutral", "How long was it?"],
  ["frank", "sad", "Eleven minutes. I always thought it was longer."]],
 "ah_drum8_2": [
  ["frank", "neutral", "What's all this?"],
  ["tess", "neutral", "Everything I've got. It's filed by what it's for."],
  ["frank", "neutral", "And where would I be?"],
  ["tess", "neutral", "L, for Late. It's a good shelf. He's on it."],
  ["nico", "happy", "There's room."],
  ["tess", "neutral", "And B is for Breakfasts. We have ours at noon. We work nights."],
  ["frank", "neutral", "I can't promise I'll keep still."],
  ["tess", "happy", "The table's used to it."]]},
 "bubbles": {
 "ah_kid_1": [["tess", "I was a GOOD KID!"], ["frank", "...Say again?"]],
 "ah_kid_2": [["tess", "I was a good kid."], ["frank", "...I was wondering."]],
 "ah_line3": [["tess", "Good night, Mr. Sorrel."]]}}
```
- After `stand` 0 or 1, on the next evening in the tent, before the first bout: Tess shouts `ah_kid_1` across the whole ring. He shows her his ear and shrugs. She walks all the way over (5 s, the crowd is quiet), stands in front of him and says `ah_kid_2`. Book `kid`.
- `ah_drum8`: Tess and Nico in the booth, talking about nothing. On the booth door, KNOCK ON THE BEAT, somebody knocks: one, two, three, one, two, three, **the whole waltz and the last beat too** (`knock_waltz`, 4 s). She does not turn round at once. Then the door. Frank in the brown jacket, cap in both hands (268, 242). Part 1. He walks along the record wall to x 330 and reads the labels from A; part 2. Before "And where would I be?" his fingers begin on the edge of the shelf.
- **For ever:** every tenth call the wordless card comes back. Taking it plays the fingers, eight bars, now complete, and `ah_line3`. It pays 1 ticket. It says so: PAYS A LITTLE.
- He never calls her anything but "miss" and she never calls him anything but "Mr. Sorrel" in this version. Leave it.

## 6. The line

### 6.1 The telephone at 6:15: `ah_phone`
`ul_vault`. The telephone at `V.phone` rings as soon as he is in the room (`phone_ring`, echo of the nave) and goes on until he picks it up; a card hangs over it, 6:15, and the lamp beside it blinks. ACTION. Arthur's voice comes out of the wall: portrait of an old black telephone, name `A voice on the line`.

```json
{"lines": {
 "ah_phone_1": [
  ["arthur", "neutral", "Lamplight Pier station. Platform clear. Is she running?", {"as": "A voice on the line"}],
  ["nico", "surprised", "...Who is this?"],
  ["arthur", "neutral", "The stationmaster. Is she running?", {"as": "A voice on the line"}],
  ["nico", "neutral", "Number 9? Yes. She's running."],
  ["arthur", "neutral", "...Then I must ask you to keep the line clear. We are expecting a passenger.", {"as": "A voice on the line"}]],
 "ah_phone_2": [
  ["otis", "neutral", "You picked it up."],
  ["nico", "neutral", "It's the stationmaster. At Lamplight Pier."],
  ["otis", "surprised", "Lamplight Pier hasn't GOT a station."],
  ["nico", "neutral", "It's got a stationmaster."],
  ["otis", "neutral", "Forty years I greased that wheel, every spring. I asked what was on the other end. They said, 'Just grease it.'"]],
 "ah_phone_3": [
  ["otis", "surprised", "...That's what's on the other end."],
  ["otis", "neutral", "'Hard hats below', it says. I've only got the one cap. Mind your head, son."]]}}
```
1. Part 1. On "Yes. She's running." there are 90 ticks of line noise, and in it, small, a chair falling over.
2. Otis comes in from the west (30, 236) with a lantern, walks to (300, 236). Part 2. He goes to `V.wheel` and pulls the lever: the winding engine of 1931 turns, all of it, belts, dust, 5 s; out of the floor in bay 3 rises a cage with a lamp burning in it that nobody has switched on.
3. Part 3. The way down is open (file 3).

### 6.2 What he finds below, one thing in each station
Each plays once, when he comes to that station for the first time, before the first fight there.

**Salt Street, `ah_salt`.** The cage door opens; white pillars, white dust, an echo. Two seconds of nothing. Nico goes three steps, stops: bubble. The echo comes back twice, smaller, as bubbles without a speaker at x + 200 and x + 340. Behind the barrier (`S.gate`) a lamp goes on over a man with a cap and a ticket punch.

```json
{"bubbles": {"ah_salt_hello": [["nico", "Hello?"]], "ah_salt_echo": [["narrator", "...lo?"], ["narrator", "...lo?"]]},
 "lines": {"ah_salt": [
  ["inspector", "neutral", "Good evening, sir. Tickets, please."],
  ["nico", "neutral", "There aren't any trains."],
  ["inspector", "neutral", "That's no reason not to have a ticket, sir."],
  ["nico", "neutral", "Where do I buy one?"],
  ["inspector", "neutral", "The ticket office opens with the line, sir."],
  ["nico", "neutral", "And when does the line open?"],
  ["inspector", "neutral", "When the first passenger is aboard, sir. With a ticket."],
  ["nico", "neutral", "...I'm a courier."],
  ["inspector", "neutral", "Then you're freight, sir. PORTERS!"]]}}
```
Then the wave of file 3. After it, over the last one down: `inspector`, bubble, "Do keep to the left, sir."

**Canal Low Level, `ah_canal`.** ACTION at the open door of the mail car (`C.car`). Lamps under water; through the car's windows one sees mail slots, and black water up to the third row.

```json
{"bubbles": {"ah_salt_left": [["inspector", "Do keep to the left, sir."]]},
 "lines": {"ah_canal": [
  ["narrator", "neutral", "A mail car, in the canal up to its windows. FIRST MAIL TO THE SEA. AUGUST 31, 1939."],
  ["narrator", "neutral", "Twelve slots, twelve names. The water came in, and the letters went on down the line without the train."],
  ["inspector", "neutral", "That mail is undeliverable, sir."],
  ["nico", "neutral", "There's no such thing. There's just late."],
  ["nico", "neutral", "...Forty-nine years. And I felt bad about two."]]}}
```
The inspector stands on the pontoon (`C.walk`) with his cap under his arm, because this is a grave to him. Nico takes the canvas bag off its hook, water runs out of it, 60 ticks. He owns `mailbag` (list of the twelve names, each with a check mark once it is delivered) and letter 1. The other eleven lie along the line (file 3).

**Kettle Street, `ah_kettle`.** He comes out of the bore into light. The camera leaves him, slides along the platform past clean benches, a clock that is right, a train in brown paper and string, up to the wall (`K.sign`), 5 s, no music, only the clock. Then the words. Then he takes his cap off, if he wears one.

```json
{"lines": {"ah_kettle": [
  ["narrator", "neutral", "Clean tiles. A clock that is right. A train, still in its wrapping paper. And on the wall, as tall as a man: KETTLE STREET."],
  ["nico", "surprised", "...That's US."]]}}
```

### 6.3 The hatch: `ah_hatch`
At `K.stair` a narrow iron stair goes up, a door sign says PRIVATE. CRANE. He goes up into black. **The player knocks**: one prompt, KNOCK, and every press of ACTION is a knock from below; after each of the first three comes one box of part 1 (after 8 s without a press he knocks by himself). **The picture is Rosie's by night**, `int_records`; he is not in it. Tess (196, 238) in the booth, on the air, red lamp lit.

```json
{"lines": {
 "ah_hatch_1": [
  ["tess_radio", "neutral", "...and that was for Mrs. Lind. This is Kettle Street After Dark, and that's... somebody knocking."],
  ["tess_radio", "neutral", "It isn't the door."],
  ["tess_radio", "surprised", "Kettle Street, it's the FLOOR. Stay on the line."]],
 "ah_hatch_2": [
  ["nico", "neutral", "Tess? It's me."],
  ["tess", "surprised", "Who's me?"],
  ["nico", "neutral", "There's a suitcase on me."],
  ["tess", "happy", "You trip over it every day. Now you know how it feels."],
  ["nico", "neutral", "It's very heavy."],
  ["tess", "neutral", "It's records. What's the password?"],
  ["nico", "neutral", "...Late."],
  ["tess", "happy", "Correct."]],
 "ah_hatch_3": [
  ["nico", "happy", "Can I help you?"],
  ["tess", "neutral", "You went out by the front door."],
  ["nico", "neutral", "There's a station. It says Kettle Street on it."],
  ["tess", "surprised", "Nine years they told us this street leads nowhere."],
  ["nico", "happy", "We're a stop."],
  ["tess", "tender", "...We're a STOP."],
  ["tess_radio", "happy", "False alarm, Kettle Street. He lives here."]]}}
```
1. Three knocks (`wood_knock`), and with each of them the counter's bell jumps. Funk the cat is off his ladder and gone.
2. She takes the bat from beside the counter, `bat_walk` to (408, 256), raises it over the floor behind the counter. Part 2; his boxes are his voice from below (portrait dark, sound through wood).
3. The prompt is now PUSH: PUNCH three times, each lifts lid and suitcase a hand's breadth and drops them again; at the third she pushes the suitcase aside with her foot (scrape, 60 ticks). The lid (x 440) stands up behind the counter, and up comes Nico, head, shoulders, dust, until he stands behind the counter like a shopkeeper; the counter hides the rest. He puts both hands on it. Part 3. On "We're a STOP." she lets the bat sink without noticing.
4. The last box she says into the booth's microphone from where she stands, across the whole shop. In every window of the street the light of the radios (not shown; it is in the sound: a dog, somebody laughing).

From now on the hatch is a door between `int_records` (440, 262) and `K.stair`, both ways, always. The suitcase stands beside it, not on it. Whoever comes up through it hears the counter's bell.

### 6.4 The stationmaster: `ah_arthur`, `ah_arthur_after`
`sx_pier`. One lamp, six iron shutters, black. Arthur (`P.arthur`) under the lamp at his desk, watch in hand, cap straight, brushed coat, 74. Behind him the board. The clock over him goes with a click every second and is the only sound.

```json
{"lines": {
 "ah_arthur": [
  ["narrator", "neutral", "A board with one line on it. FIRST TRAIN: DELAYED. The D has been repainted many times."],
  ["arthur", "neutral", "Good evening. You have come on foot."],
  ["nico", "neutral", "There's no train."],
  ["arthur", "neutral", "There is a train. She is delayed. Passengers arrive by train. Everybody else is an obstruction."],
  ["nico", "neutral", "You're the stationmaster."],
  ["arthur", "neutral", "Appointed August 1, 1939. Arthur Day. The youngest the city ever had."],
  ["nico", "surprised", "...Arthur. Who hated the sea?"],
  ["arthur", "neutral", "It drowned my line, young man. You'd take it personally too."],
  ["arthur", "neutral", "It is now 6:11. I clear the platform at 6:12. I advise you to hold on to something."]],
 "ah_arthur_after_1": [
  ["arthur", "surprised", "6:16."],
  ["arthur", "sad", "I have never been late before."],
  ["nico", "neutral", "How's it feel?"],
  ["arthur", "neutral", "...Quiet."],
  ["nico", "neutral", "Number 9's at Kessler Street. Otis can bring her down. You can open."],
  ["arthur", "neutral", "I can't. The first train leaves when the first passenger is aboard."]],
 "ah_arthur_after_2": [
  ["narrator", "neutral", "Ticket No. 1. September 2, 1939. One child, one way. MISS G. CRANE, AGED TWELVE."],
  ["arthur", "neutral", "She bought it herself. In dimes. I've kept her seat."],
  ["nico", "surprised", "G. Crane. GEORGINA Crane?"],
  ["arthur", "happy", "You know her? Is she well? Is she taller?"],
  ["nico", "neutral", "She fenced off your pier. In '79."],
  ["arthur", "neutral", "She was upset. We'd kept her waiting."],
  ["nico", "neutral", "She's sixty-one. She's in jail."],
  ["arthur", "neutral", "...Is there a station?"],
  ["nico", "neutral", "I'm a courier, Mr. Day. Give me the ticket."]]}}
```
- At "I have never been late before." he sits down on a trunk (`sit`). His watch hangs from its chain and nobody winds it.
- Between the parts he gets up and goes to the desk (played: the player walks beside him, 140 units). He unlocks the lowest drawer. In it, on green baize, one ticket and nothing else. (In the drawer above it lie forty-nine envelopes; he opens that one, too, looks at Nico, and shuts it again without a word.)
- After the last box he gives it with both hands (`offer`, 90 ticks). Nico owns `ticket_one`. The ticket fills the screen once, 3 s, as an item card.
- If the player says goodbye by the door instead, nothing is lost: Arthur stands at the board and says part 2 when spoken to.

### 6.5 Daylight: `ah_plaque`
Arthur takes him up his own stair, "It is on my way, sir" (bubble), and it comes out at `bw_steps` behind the bench (520, 225), below the plate on the rail. Evening light. He sits down where he always sat, back to the plate, and does not look at the sea. Birdie comes from the west (380, 236) with flowers for the jar. Tuck in his window (745, 238).

```json
{"bubbles": {"ah_arthur_way": [["arthur", "It is on my way, sir."]]},
 "lines": {
 "ah_plaque_1": [
  ["arthur", "neutral", "It's brighter than I left it."],
  ["birdie", "surprised", "...You're DEAD."],
  ["arthur", "neutral", "Good evening, madam."],
  ["birdie", "angry", "I put up a PLAQUE for you!"],
  ["arthur", "neutral", "I saw it. I didn't want to be a bother."],
  ["birdie", "angry", "Nine YEARS I've put flowers in that jar!"],
  ["arthur", "neutral", "They were very nice. I changed the water."]],
 "ah_plaque_2": [
  ["arthur", "surprised", "Madam. I'm in uniform."],
  ["tuck", "neutral", "Shall I have the plate amended, madam?"],
  ["birdie", "happy", "Leave it up. Put STILL DOES."]]}}
```
Between the parts the flowers fall, and she picks him up, all of him, like a child that has been lost at a fair (`carry`), and does not put him down until the scene is over. State of the room from then on: under the plate a second, smaller one, new brass, very straight: STILL DOES.

### 6.6 Delivering Ticket No. 1: `ah_price`, `ah_ask_tess`, `ah_day`
Objective: *Deliver Ticket No. 1. Officer Price knows the address.* `int_diner`, speaking to Price (600, 258), Dot behind the counter; then Tess behind hers, (382, 254).

```json
{"lines": {
 "ah_price": [
  ["nico", "neutral", "I've got a delivery for somebody in your jail."],
  ["price", "neutral", "What is it?"],
  ["nico", "neutral", "A train ticket."],
  ["price", "angry", "Kid. I can't hand a prisoner a TRAIN TICKET."],
  ["nico", "neutral", "It's from 1939. It's for one stop."],
  ["price", "neutral", "...One hour. Down at 5:15, back on the 6:15. Officially, she's identifying a railroad."],
  ["dot", "neutral", "The 6:15. ...It would be, hon."]],
 "ah_ask_tess": [
  ["nico", "neutral", "There's one way down that a lady of sixty-one can take. It's our stairs."],
  ["tess", "neutral", "She signed my mother's name."],
  ["nico", "neutral", "I know. I can ask Otis for a ladder."],
  ["tess", "neutral", "...I'm open Saturdays."],
  ["nico", "tender", "Tess."],
  ["tess", "neutral", "Browsing's free. That's all I'm saying."]],
 "ah_day": [
  ["tess", "neutral", "I've swept behind the counter. Don't read anything into it. Is it Saturday?"]]}}
```
On "She signed my mother's name." she goes on sorting records and one of them goes into the wrong box; after his "I know." she takes it out again. `ah_day` is a question, asked whenever she is spoken to from now on, until it is answered with yes: **It's Saturday. / Not yet.** Before the first yes the room says once, as a toast: *Opening Day takes about ten minutes. Everybody will be there.*

### 6.7 Tess on the line
At the telephones between two stations her voice comes back and she puts on a record (file 3). Each time one of these is said first, in this order, one per telephone; 9 to 12 then go on for ever, in any order, never the same twice running.

```json
{"lines": {
 "ah_tel1": [["tess_radio", "surprised", "How are you calling me? There's no phone down there."], ["nico", "neutral", "There is. It's very clean."]],
 "ah_tel2": [["tess_radio", "happy", "You're on the air. Say hello to Kettle Street."], ["nico", "neutral", "...Hello, Kettle Street."]],
 "ah_tel3": [["tess_radio", "neutral", "What's it like?"], ["nico", "neutral", "White. Like somebody forgot to color it in."]],
 "ah_tel4": [["tess_radio", "neutral", "Mrs. Alvarez wants to know if it's damp."], ["nico", "neutral", "Tell her it's a canal."]],
 "ah_tel5": [["tess_radio", "neutral", "There's a sandwich in your left pocket."], ["nico", "happy", "There was."]],
 "ah_tel6": [["tess_radio", "surprised", "I just heard you. Not on the phone. Through the FLOOR."]],
 "ah_tel7": [["tess_radio", "neutral", "Dot wants to know if anybody feeds that stationmaster. She's already packing."]],
 "ah_tel8": [["tess_radio", "happy", "I've got a fare dodger on line two. He says it won't happen again, and could you let go of his ear."]],
 "ah_tel9": [["tess_radio", "neutral", "Still there?"], ["nico", "neutral", "Still here."]],
 "ah_tel10": [["tess_radio", "happy", "You're late. Don't ask for what. I'm working on it."]],
 "ah_tel11": [["tess_radio", "neutral", "Pick one. Quick. The kettle's on."]],
 "ah_tel12": [["tess_radio", "neutral", "Don't lick anything."]]}}
```
Number 6 after the hatch, 7 after Arthur is beaten, 8 after the opening; whichever is not due yet is passed over. After `drum>=8`, once: `tess_radio`, "There's a man at my breakfast table. He's keeping the toast in time." After the wedding number 9 has another answer: "Still here." "Good. You signed for it."

```json
{"lines": {
 "ah_tel13": [["tess_radio", "happy", "There's a man at my breakfast table. He's keeping the toast in time."]],
 "ah_tel9_wed": [["tess_radio", "neutral", "Still there?"], ["nico", "neutral", "Still here."], ["tess_radio", "happy", "Good. You signed for it."]]}}
```

## 7. Opening Day
Saturday, September 17, 1988. Forty-nine years and fifteen days late. Six steps, one after the other, about ten minutes, no fight. Each step is saved when it begins (`day` 1 to 6); whoever puts the iPad down comes back to the beginning of that step. Nobody can leave the road. SKIP works in every conversation; the one stretch that asks twice is step 6.

**Who comes.** Always: Dot, Eli, Mara, Otis, Birdie, Pip, Tess, Price, four inspectors. **And everybody whose letter Nico has delivered**: on the back of each envelope is printed FIRST MAIL TO THE SEA. THE BEARER RIDES FREE ON OPENING DAY. So the platform is as full as the player has made it.

### 7.1 Step 1, the bus stop: `ah_open1`
Card SATURDAY. `oq_kettle`, the evening picture with all its lamps, `day=1`. Nico alone at the stop (150, 250), clean jacket. The bus comes, the 5:15. First Price gets out, then holds the door for a small woman in a gray coat. She has no bag and does not know where to put her hands. She looks at the street from one end to the other.

```json
{"lines": {"ah_open1": [
  ["price", "neutral", "One hour. Officially, we're looking at a railroad."],
  ["nico", "neutral", "What'd it cost you? To come back?"],
  ["price", "neutral", "Fifty cents. I paid. She doesn't carry change."],
  ["georgina", "neutral", "It used to be longer."],
  ["nico", "neutral", "It is again."]]},
 "bubbles": {
 "ah_walk1": [["abel", "Occupied!"]],
 "ah_walk2": [["dot", "Don't stop, Georgie! They're going down while they're hot!"]],
 "ah_walk3": [["pip", "Is that HER? She's little."]],
 "ah_walk4": [["alvarez", "Biscuit! Let the lady PAST!"]]}}
```
Played: he walks her home, x 150 to 1030, `walk_together` at 52 units a second, Price ten steps behind. She walks on the side of the houses. Bubbles as they pass: Abel's window at No. 8 (x 230); Dot in the diner's door with four plates on her arm (460), who then goes ahead of them, fast; Pip on the stoop (700); Mrs. Alvarez (840). At x 900 Duke stands on his ladder with the squeegee; he takes his cap off and says nothing at all, and neither does she. At Rosie's door she stops one step before the threshold.

### 7.2 Step 2, the shop: `ah_open2`
`int_records`, `day=2`. No music, the reel is still. Tess behind the counter (382, 254). Georgina in the street door (96, 262), Nico behind her (70, 270).

```json
{"lines": {
 "ah_open2_1": [
  ["georgina", "neutral", "May I come in?"],
  ["tess", "neutral", "It's a shop."]],
 "ah_open2_2": [
  ["georgina", "neutral", "My father used a carpenter's pencil. He always added half an inch."],
  ["tess", "neutral", "...So did Mom."],
  ["georgina", "neutral", "Does the window still stick?"]],
 "ah_open2_letter": [
  ["tess", "neutral", "Up and left."],
  ["georgina", "surprised", "...Who told you that?"],
  ["tess", "neutral", "You did. It came in the mail."],
  ["tess", "neutral", "The stairs are behind the counter. Mind the suitcase."]],
 "ah_open2_plain": [
  ["tess", "neutral", "Every day of my life."],
  ["georgina", "neutral", "Up and left."],
  ["tess", "neutral", "...The stairs are behind the counter. Mind the suitcase."]]}}
```
1. After "It's a shop." Georgina walks through the whole room, 9 s, alone, past the booth, the wall, the photograph of 1959, and does not touch anything. Tess follows her with her eyes and with nothing else.
2. She stops at the roof door (552, 240). On the left post the marks G. 1933 to '39, on the right T. She puts her hand on the topmost G; it is level with her ribs. Part 2.
3. `ah_open2_letter` if letter 12 is delivered, otherwise `ah_open2_plain`. In the second case, 2 s after "Up and left.", Tess looks at the ceiling.
4. Tess opens the lid herself and holds it. Georgina goes down first. Tess takes the microphone with the long cord off its hook, and comes along.

### 7.3 Step 3, Kettle Street station: `ah_open3`
`sx_kettle`, `day=3`. The guests are on the platform, in their good things, not one of them quite sure where to stand. The paper train waits on the other track. In the tunnel a light, a hum, then the horn of Number 9: Otis brings her in, polished, a paper garland on the headlamp, and stops with the first door at `K.door` to the inch. He leans out of his window:

```json
{"bubbles": {"ah_open3_otis": [["otis", "All aboard for the SEA!"], ["otis", "...Forty years I've wanted to say that."]]},
 "lines": {"ah_open3": [
  ["inspector", "neutral", "Tickets, please."],
  ["georgina", "neutral", "One child. One way."],
  ["inspector", "neutral", "...Quite in order, madam."],
  ["inspector", "neutral", "And you, sir?"],
  ["nico", "neutral", "Freight."],
  ["inspector", "neutral", "Freight rides up front. And you, miss?"],
  ["tess", "neutral", "Press."]]}}
```
After "One child. One way." the inspector takes off his white gloves to hold the ticket. The punch (`click`) is heard in the whole hall. Then everybody gets on at once.

### 7.4 Step 4, the ride: `ah_open4`
`ul_train`, `day=4`, 24 s, he has the stick and may walk through the car. Georgina sits by the window, hands on her knees, looking straight ahead. Dot sits opposite with four plates. Nobody eats. Tess stands in the middle with one arm around the pole. The route chart over the door, which ends at SHORE, has one more station painted on it, still wet.

```json
{"captions": {"ah_open4": [
  ["tess_radio", "Good evening, Bellwether. I'm on a train to the sea.", 3.2],
  ["tess_radio", "I'll say that again.", 2.2],
  ["tess_radio", "I'm on a TRAIN. To the SEA.", 3.0],
  ["tess_radio", "If you're on Kettle Street and you felt the floor move: that's us.", 3.6],
  ["otis", "Next stop... hold on. I've never said this one.", 3.2],
  ["otis", "Lamplight Pier.", 2.8]]}}
```

### 7.5 Step 5, the light: `ah_open5`
`sx_pier`, `day=5`. The train is in, its doors are open, and nobody gets out: they have made way for her. The hall is black but for the lamp over Arthur (`P.arthur`), who stands at attention with the flag under his arm and his other hand on a brass lever.

|Ticks|What|
|-|-|
|0|Georgina in the door of the train (`P.door`). She looks down at the gap.|
|60|Her foot touches the platform. **One step, and he pulls the lever.** `chain_rise`, somewhere, deep.|
|105|The shutter of window 6 goes up. One bar of low green sun falls across the platform and over her shoes.|
|150, 195, 240, 285, 330|5, 4, 3, 2, 1: one after the other, away from her, down the whole length of the hall. With each the light grows; the camera goes with it to the left and is back with her when the last one is up. Behind the glass the sea at five in the afternoon, sun from the side, fish.|
|390|The last one jams halfway. Arthur looks at his watch. It goes up.|
|390 to 870|Eight seconds without a word. First line of `walk_me_west`, only the piano. The guests come out of the train behind her. Nobody speaks. Then somebody (Pip) says "Whoa." as a bubble.|

```json
{"bubbles": {"ah_open5_pip": [["pip", "Whoa."]]},
 "lines": {
 "ah_open5": [
  ["arthur", "neutral", "Lamplight Pier. Lamplight Pier. Mind the gap."],
  ["arthur", "neutral", "Miss Crane. The line regrets the delay."],
  ["georgina", "neutral", "How late are we?"],
  ["arthur", "neutral", "Forty-nine years, fifteen days and four minutes, Miss. The four minutes were the lady with the plates."],
  ["dot", "angry", "They were HOT!"],
  ["georgina", "neutral", "You might have written."],
  ["arthur", "neutral", "I did, Miss. Every year. There's been no collection."],
  ["price", "neutral", "I'll have to check those for files."],
  ["price", "neutral", "...They're fine."]]}}
```
On "Every year." he takes a bundle out of the desk's second drawer, forty-nine envelopes tied with signal wire, and gives it to her with both hands. Price turns it over once and gives it back.

**The hour, played.** At the top: `THE 6:15 LEAVES IN 57 MINUTES` and below it `Show Miss Crane the windows (0 OF 6)`. She takes his arm (`stroll`). They walk along the six windows in whatever order the player likes; at each one she stops by herself (within 30 units), looks out for 2 s, and something is said. Each window moves the clock by nine minutes, so that it is 6:12 after the sixth. Between windows the guests stand about with plates; whoever they pass says one thing as a bubble, and each of them can be spoken to. Nobody hurries anybody: only the windows move the clock. After four real minutes the clock moves by itself.

|Window|What is outside|Said|
|-|-|-|
|1|The piles of the pier, barnacles, and under them old paint|`ah_win1`|
|2|A flat, offended fish, very close|`ah_win2`|
|3|From above, long and shaking, the lights of the twelve lamps|`ah_win3`|
|4|Nothing. Then, from left to right, for six seconds, the eel. It does not end.|`ah_win4_sal` if letter 6 is delivered, otherwise `ah_win4`|
|5|The surface, seen from below; a hat, and someone under it who is looking down|`ah_win5_gus` if letter 10 is delivered, otherwise `ah_win5`|
|6|Only light. In the glass the hall behind her, with all the people in it|`ah_win6`|

```json
{"lines": {
 "ah_win1": [
  ["georgina", "neutral", "That's the underside of the pier. My father told everybody he'd painted that, too."],
  ["nico", "neutral", "There's paint. Under the barnacles."],
  ["georgina", "surprised", "...So he did."]],
 "ah_win2": [
  ["pip", "surprised", "There's a FISH looking at me."],
  ["georgina", "neutral", "It wants to know what you paid."]],
 "ah_win3": [
  ["georgina", "neutral", "Twelve. You can count them from underneath."],
  ["nico", "neutral", "Is that good?"],
  ["georgina", "neutral", "My father would have charged extra for this side."]],
 "ah_win4": [
  ["georgina", "surprised", "What was THAT?"],
  ["nico", "neutral", "Don't ask about the eel."]],
 "ah_win4_sal": [
  ["sal", "neutral", "Don't look at the big one."],
  ["georgina", "surprised", "Which big one?"],
  ["sal", "surprised", "...Don't WAVE at him."]],
 "ah_win5": [
  ["georgina", "neutral", "Somebody's looking down at us."],
  ["nico", "neutral", "They can see the light from up there."],
  ["georgina", "neutral", "...Good."]],
 "ah_win5_gus": [
  ["gus", "neutral", "That's my brother's hat. He can see a light under the water. He called me. He could hardly talk."],
  ["georgina", "neutral", "What did you tell him it was?"],
  ["gus", "happy", "I said it's exactly what he thinks it is."]],
 "ah_win6": [
  ["georgina", "neutral", "I own forty buildings. Not one of them has a window like this."],
  ["nico", "neutral", "What do you see?"],
  ["georgina", "neutral", "The platform. You can see the whole platform in it."]]},
 "bubbles": {
 "ah_hour_dot": [["dot", "Eat, hon. Nobody ever eats at a station. That's why they look like that."]],
 "ah_hour_otis": [["otis", "Forty years I said 'not today'. I'd like to find every one of those kids."]],
 "ah_hour_birdie": [["birdie", "He's got a broom closet with a bed in it! I've got a whole CAROUSEL!"]],
 "ah_hour_mara": [["mara", "Those shutters hadn't moved since '39. I oiled them with a BUCKET."]],
 "ah_hour_eli": [["eli", "I counted the passengers. Twice. I always count twice."]],
 "ah_hour_pip": [["pip", "Can fish see in?"]],
 "ah_hour_price": [["price", "Officially, I'm not here. Is there any more of that pie?"]],
 "ah_hour_inspector": [["inspector", "First passenger in forty-nine years, sir. I ironed my cap."]],
 "ah_hour_arthur": [["arthur", "FIRST TRAIN: ARRIVED. I've had that word ready since 1939, sir."]],
 "ah_hour_benny": [["benny", "Sam would've hated this. He got seasick in the bath."]],
 "ah_hour_hollis": [["hollis_sister", "My headache's gone. I can hear the FISH."]],
 "ah_hour_hank": [["hank", "The men who dug it eat first. The Mayor can wait."]],
 "ah_hour_ed": [["strand_ed", "It's very nice. I'm not tired."]],
 "ah_hour_abel": [["abel", "Occupied!"], ["lind", "By BOTH of us."]],
 "ah_hour_tess": [["tess", "A man with a boat called. There's a light under the water. What does he do?"], ["nico", "What did you tell him?"], ["tess", "Wave."]],
 "ah_hour_odette": [["tess", "Odette's on the line. She's not coming. She says she's waving."]]}}
```
`ah_hour_arthur` at his board, on which one word has been changed; the paint is still wet, he has a drop of it on his cuff. `ah_hour_tess` at the telephone; she says "Wave." without looking up, and it is not explained to anybody.

### 7.6 Step 6, the 6:15: `ah_open6`
`day=6`. With the sixth window the clock over the desk begins to be heard again. The light has gone from green to gold. Price is at `P.door`: `ah_time`, answers **Yes. / Not yet.** (after "Not yet" he asks again in 30 s; the third time he does not ask). The guests stand in a loose half circle on the left. Georgina in front of the open door with the bundle under her arm, Arthur one step from her with the flag, Dot at the front of the others, four empty plates on her arm.

```json
{"lines": {
 "ah_time": [["price", "neutral", "It's 6:12, kid. Is that everything?"]],
 "ah_open6": [
  ["price", "neutral", "That's the hour."],
  ["georgina", "sad", "I looked back, that morning. Nobody waved."],
  ["arthur", "neutral", "I did, Miss. With the flag."],
  ["arthur", "neutral", "You were sitting on the other side."]]}}
```
**After that there is not one more word until the card.** No text box, no bubble, no look on Nico's face that explains it. The camera stays level, all of the platform side of the train in the picture, and does not move in.

|Ticks|What is seen|What is heard|
|-|-|-|
|0|Nobody moves. Georgina looks at Arthur.|the clock|
|120|She turns round and gets in. Price after her.|her shoes, two steps of iron|
|210|Through the windows: she goes to a seat on the far side, as somebody does who expects nobody, and sits down. One sees her back.||
|330|Arthur shuts the door himself, tries the handle, steps back one step, takes out his watch.|door|
|420|**In the car she stands up.** She walks the length of it, through the light of four windows, to the last one on our side, and sits down there. One sees her face.|nothing|
|570|He looks at his watch. He waits for the second hand. He blows his whistle.|the clock clicks: 6:15; `whistle_guard`, then the horn|
|630|The train begins to move, 6 units a second, slowly growing to 60. Arthur lifts the flag and waves. Slowly, with a straight arm, three times, 70 ticks each, as it is written in the rules.|couplings, one after the other|
|720|Her window comes towards him. She lifts her hand. It is not a wave yet. It is only up.|`walk_me_west`, last verse, piano, very soft|
|800|Dot puts the plates down on the platform. One. Two. Three. Four. Then she waves with both arms.|four plates on stone, 20 ticks apart|
|900|The hand in the window waves. Once, and then again.||
|1020|The red lamp of the last car goes into the tunnel. The flag comes down. **He does not look at his watch.**|water|
|1110|Fade. Card **LINE 4 / GOES TO THE SEA**, 4 s.|the last chord|

Skipper: the first press shows SKIP, the second goes to the card. The stage direction for whoever animates this: he has practiced it for forty-nine years, and he does it a little too fast the first time.

### 7.7 The cap: `ah_cap`
`opened` is set with the card. The same hall, night behind the glass, lamps lit, everybody gone. Four plates on the platform; Nico squats and picks them up, one after the other. Arthur (`P.arthur`) writes in his book.

```json
{"lines": {"ah_cap": [
  ["arthur", "neutral", "6:15, sir. To the second."],
  ["arthur", "neutral", "You have traveled without a ticket since the day you came. I keep a list."],
  ["nico", "neutral", "I'm freight."],
  ["arthur", "neutral", "You're an inspector. It was the only way to settle the paperwork."],
  ["nico", "surprised", "Do I say it?"],
  ["arthur", "neutral", "You say it politely."],
  ["nico", "happy", "...Tickets, please."]]}}
```
He puts the cap on him himself and sets it straight, one finger's breadth over the brows. Hat `inspector`, note `ah_open`, lamp for the opening (file 5), save. From now on the fare dodgers (file 3).

### 7.8 How things are afterwards
**The telephone, once more: `ah_phone_after`.** The next time he comes through `ul_vault` the telephone rings. This time he has the first word.

```json
{"lines": {
 "ah_phone_after": [
  ["nico", "neutral", "Winding house."],
  ["arthur", "happy", "Lamplight Pier station. Platform is NOT clear."],
  ["arthur", "happy", "There's a child with an ice cream. There's a dog. There's a man who has lost his hat. ...It's wonderful."],
  ["nico", "happy", "Is she running?"],
  ["arthur", "happy", "Every fifteen minutes, sir."]],
 "ah_reply1": [
  ["dot", "neutral", "She's read every one of those letters, hon. All forty-nine."],
  ["nico", "neutral", "What's in them?"],
  ["dot", "neutral", "She says they're all the same. She read them all anyway."],
  ["dot", "neutral", "And this one's for you to carry. It's for the stationmaster."],
  ["nico", "surprised", "She wrote BACK?"],
  ["dot", "happy", "She paid for the stamp herself. In dimes."]],
 "ah_reply2_1": [
  ["nico", "neutral", "There's mail, Mr. Day."],
  ["arthur", "neutral", "There is no delivery at this station, sir. There never was."],
  ["nico", "happy", "There is now."]],
 "ah_reply2_2": [
  ["arthur", "sad", "'Both ways.' We never printed a return, sir. Nobody asked."],
  ["nico", "neutral", "How long does it take to print one?"],
  ["arthur", "happy", "There's no hurry, sir. ...I have never said that before."]]}}
```
**The answer: `ah_reply1`, `ah_reply2`.** Dot gives him a letter; he takes it to `P.arthur` (objective *Mail for the stationmaster*). Arthur opens it with a paper knife that has never been used. The letter card, new paper, a twenty-five cent stamp, very good handwriting:

```json
{"own": {"reply": {"stamp": 25, "text": "Dear Mr. Day, I have your letters of 1940 to 1988 and have read them in order. The delay is accepted. Kindly stop apologizing. When I am at liberty I shall take the train again. One ticket, please. Both ways. G. Crane. P.S. A seat on the platform side."}}}
```

All forty-nine of his say the same: *Dear Miss Crane, owing to weather your train is delayed. We hope to resume shortly. A. Day, Stationmaster.* They can be read nowhere; Dot says it, and that is enough.

|Who|Where from now on|
|-|-|
|Arthur|At his board in `sx_pier`. On every other visit, once letter 11 is delivered, on the bench at `bw_steps` (508, 225), back to the sea, Birdie (546, 225) beside him, a sandwich between them|
|The inspectors|One at each station behind the barrier, greets Nico with two fingers to the cap|
|Pip|`sx_kettle`: is allowed to unwrap one yard of the paper train a day. It gets shorter in three states: after the opening, at 75 lamps, at 100|
|Dot|On Mondays out until noon; on table three there is syrup|
|Abel and Mrs. Lind|After letter 4, on the bench in `oq_kettle` (1258 and 1284, 232)|
|Frank|On the drums in `bw_bigtop`; at noon, on every third visit, on the last stool in `int_diner` (560, 262), fingers on the counter|
|Georgina|Is not seen again until the end of this version. She is heard of on Mondays (section 10). Her chair in the wedding photograph is empty, with a plate|

## 8. Twelve dead letters
**What a delivery is.** With the letter in the bag the person has a small envelope over the head (`prop`, bobbing) and on the map. Speaking to them plays part A; the letter fills the screen; part B. Nico never opens one himself. The letter card: first the envelope (postmark AUG 31 1939, a three cent stamp, all of it a little wavy from the water), a tap turns to the letter in big type, another tap to the back, printed: FIRST MAIL TO THE SEA. THE BEARER RIDES FREE ON OPENING DAY. Each delivery lights the lamp nearest to that door and gives file 3's pay. After Opening Day the letters can still be delivered; the guests then ride by themselves.

**Order.** Free, with two exceptions: 11 can be found early but not delivered before its time; 12 lies in the bag only when the other eleven are delivered.

|No.|From|To, on the envelope|Today|Where|
|-|-|-|-|-|
|1|G. Pell, City Board of Health|Miss D. Kessler, The Lucky Spoon, 37 Kettle Street|Dot, with Price on his stool|`int_diner` 380|
|2|J. Harker, Superintendent, City Transit|Motorman O. Bell, Line 4|Otis|`ul_station` 430|
|3|Sam|Ben, Brickrow Lane, over the tannery|Benny|`int_rec` 400|
|4|Abel, 8 Kettle Street|Miss Vera Olsen, 6 Velvet Street|Mrs. Lind|`up_velvet` 1196 after `velvet3`, before that `int_rec` 140|
|5|Miss B. Hollis, Pier Square|The Pharmacist, Marquee Strip|Rosa, then Miss Hollis|`int_pharmacy` 400, then `cm_pier` 200|
|6|Mrs. P. Crumb|Bianchi & Son, Fish, Canal Walk|Sal|`cm_canalwalk` 514|
|7|The Opening Committee|The Canteen, Foundry Yard|Hank|`int_canteen` 400|
|8|Gilbert Vance|Mrs. O. Vance, 12 Velvet Street|Odette|`up_velvet` 1010|
|9|Mrs. E. Small|Strand's Circus, wherever it is|Little Ed|`bw_midway` 610|
|10|Harbor City Novelty Company|Masters J. and G. Pereira, Floodgate Road|Gus|`int_bait` 400|
|11|A. Day|Miss B. Strand, The Carousel|Birdie|`bw_carousel` 1010|
|12|G. Crane, aged twelve|Whoever Lives in My Room, 41 Kettle Street|Tess|`oq_kettle`, his own door, 1030|

```json
{"own": {"letters": [
 {"no": 1, "npc": "dot", "room": "int_diner", "text": "Dear Miss Kessler: Kitchen clean. Floor clean. Coffee strong enough to inspect itself. Grade A. As regards the pie, I have referred the matter to the police. Respectfully, G. Pell, Inspector."},
 {"no": 2, "npc": "otis", "room": "ul_station", "text": "Motorman Bell: You have been chosen to drive the first train to the sea. Saturday, September 2, due at Lamplight Pier at 6:15 sharp. Clean collar. Your mother may ride up front. Do not be late. J. Harker, Superintendent."},
 {"no": 3, "npc": "benny", "room": "int_rec", "text": "Ben, Ma says you took on three of them behind the tannery by yourself. You won. I am proud and I am furious. Do not ever do that again. Nobody fights alone. Wait for me. I'm home Sunday. Your brother, Sam"},
 {"no": 4, "npc": "lind", "room": "up_velvet", "text": "Dear Vera, I have two tickets for Saturday. The first train, by the window. I'll be at Kessler Street at half past five with a flower, so you'll know me. (You know me.) If you don't come, I'll understand. Abel"},
 {"no": 5, "npc": "rosa", "room": "int_pharmacy", "text": "Dear Sir, I have a headache. May one take the brown bottle and the blue bottle together? I shall touch neither until I hear from you. Kindly answer soon. Yours faithfully, B. Hollis (Miss)"},
 {"no": 6, "npc": "sal", "room": "cm_canalwalk", "text": "Dear Mr. Bianchi, The eel I bought on Tuesday is not dead. He is in the bathtub. He has eaten the soap. My husband has named him Edward, so cooking is out of the question. Please advise. Mrs. P. Crumb"},
 {"no": 7, "npc": "hank", "room": "int_canteen", "text": "Gentlemen, For the opening of Lamplight Pier station please send 400 plates of stew, hot, for the men who dug it. They are to eat first, before the Mayor. Saturday, half past five. The City pays. P.S. Make it 401. The stationmaster is thin."},
 {"no": 8, "npc": "odette", "room": "up_velvet", "text": "Dear Cousin Odette, I am opening a hamburger stand and thought of you at once. The family has always been so close. A loan of forty dollars would do it. We could call it Vance's. Your loving cousin, Gilbert"},
 {"no": 9, "npc": "strand_ed", "room": "bw_midway", "text": "Dear Sirs, My son Edwin has run away to join you. He is nine. He does not like onions. He will say he is not tired. Please see that he wears the vest. He may come home when he has had enough. His mother, E. Small"},
 {"no": 10, "npc": "gus", "room": "int_bait", "text": "Dear Masters Pereira, Thank you for your order of one (1) Submarine, seats two. We regret to say that it is made of cardboard. The picture was an artist's idea. We enclose your $4.95 and our apologies. Harbor City Novelty Company"},
 {"no": 11, "npc": "birdie", "room": "bw_carousel", "due": "ah:plaque & ah:l11a", "stamp": 15, "back": "NOT YET", "text": "Dear Miss Strand, Thank you for the plaque. The screws are first class. There has been one small error. I am alive. I would have said so at once, but then you would have stopped bringing the flowers. Yours faithfully, A. Day, Stationmaster"},
 {"no": 12, "npc": "tess", "room": "oq_kettle", "due": "letters>=11", "text": "Dear Whoever, On Saturday I ride the first train, and after that I shall live on the pier with my horse. You may have my room. Rules: 1. The window sticks. Push up and left. 2. The door frame is for measuring only. 3. Leave a lamp on, so I can find it from the sea. G. Crane, aged twelve"}]}}
```

### 8.1 One to six
```json
{"lines": {
 "ah_l1_a": [["dot", "neutral", "The Board of Health? In '39? Give it here, hon."]],
 "ah_l1_b": [
  ["dot", "angry", "The POLICE?"],
  ["price", "neutral", "It's been on my desk since I started, Dot. It was there before the desk."],
  ["dot", "neutral", "And?"],
  ["price", "happy", "I'm still gathering evidence. Another slice, please."]],
 "ah_l2_a": [["otis", "neutral", "That's the Superintendent's hand. He only ever wrote to you when you were fired."]],
 "ah_l2_b": [
  ["otis", "sad", "...They picked ME."],
  ["otis", "sad", "I thought they'd picked Dawson. I didn't speak to Dawson for thirty years."],
  ["nico", "neutral", "It says, 'Do not be late.'"],
  ["otis", "happy", "Ha! Then what are we standing here for?"]],
 "ah_l2_b_open": [
  ["otis", "sad", "...They picked ME. I thought it was Dawson. I didn't speak to Dawson for thirty years."],
  ["nico", "happy", "You drove her anyway."],
  ["otis", "happy", "I did, didn't I? Before anybody asked me."],
  ["otis", "neutral", "I'd better call Dawson."]],
 "ah_l3_a": [["benny", "neutral", "That's Sam. My brother. He pressed so hard you could read it from the back."]],
 "ah_l3_b": [
  ["benny", "sad", "'Nobody fights alone.' Forty years I've been telling kids that."],
  ["benny", "sad", "I thought I made it up."],
  ["nico", "neutral", "Do you want it back in the envelope?"],
  ["benny", "neutral", "No. Put it up there, next to the banner. He had it first."]],
 "ah_l4_a": [
  ["nico", "neutral", "Miss Vera Olsen?"],
  ["lind", "surprised", "Nobody's called me that since 1941."]],
 "ah_l4_b": [
  ["lind", "sad", "That boy never wrote. I always SAID that boy never wrote."],
  ["nico", "neutral", "He's at number eight, Kettle Street. He says he's always occupied."],
  ["lind", "angry", "I'd have been there at FIVE!"],
  ["lind", "neutral", "Occupied. ...We'll see about that."]],
 "ah_l5_a": [["rosa", "neutral", "'To the Pharmacist.' Well. That's me, these days."]],
 "ah_l5_b": [
  ["rosa", "angry", "The brown and the BLUE? Never! Who is this?"],
  ["nico", "neutral", "Mr. Hollis's sister. She's on Pier Square."],
  ["rosa", "surprised", "Is she all right?"],
  ["nico", "neutral", "She's very careful."],
  ["rosa", "neutral", "Here. The white one, twice a day, with water. RUN."]],
 "ah_l5_c": [
  ["hollis_sister", "surprised", "Is that from the pharmacist?"],
  ["nico", "neutral", "The white one. Twice a day, with water."],
  ["hollis_sister", "happy", "At last. I've had that headache since 1939."]],
 "ah_l6_a": [["sal", "neutral", "Bianchi & Son. That's my father. I'm the 'and Son'."]],
 "ah_l6_b": [
  ["sal", "surprised", "The EEL? That's where he came from?"],
  ["sal", "neutral", "...Edward. We've been calling him Phil."],
  ["nico", "neutral", "How long do eels live?"],
  ["sal", "neutral", "Don't ask about the eel."]]}}
```
1. Price holds the fork in the air for the whole of B. The health inspector of today (`pell`), a grandson, is not told.
2. Otis reads standing at attention. Part B is `ah_l2_b_open` after Opening Day. He puts the letter behind the glass of Number 9's timetable.
3. Benny gets the reading glasses out first and turns away from the ring. State of the room: the letter hangs beside NOBODY FIGHTS ALONE, a little crooked; nobody straightens it.
4. Mrs. Lind reads it twice, puts on her hat and goes out of the picture to the west, past Nico, without a good-bye. On the next visit to `oq_kettle` she stands under the window of No. 8 (230, 236), an old paper flower comes sailing out of it, bubbles `ah_abel`. After that the two are on the bench.
5. The second half is a run without a clock: `white_bottle`, three districts; she stands at her door at `cm_pier` (200, 226) whatever else is going on there. Delivered only then.
6. After "He came from?" the canal behind the stall makes one big slow wave (`splash`), and two bubbles come up, each as large as a hat. Both look at them until they burst.

```json
{"bubbles": {"ah_abel": [["lind", "HALF PAST FIVE, Abel?"], ["abel", "...I was early!"]]}}
```

### 8.2 Seven to ten
```json
{"lines": {
 "ah_l7_a": [["hank", "angry", "If that's a bill, take it outside like a gentleman."]],
 "ah_l7_b": [
  ["hank", "surprised", "'They are to eat first.' Somebody wrote that DOWN?"],
  ["nico", "neutral", "In 1939."],
  ["hank", "sad", "Six of those men sit at my window table every noon. They never said a word."],
  ["hank", "neutral", "Four hundred and one. And the Mayor can wait."]],
 "ah_l8_a": [["odette", "neutral", "Has that been opened? No? Then give it here."]],
 "ah_l8_b": [
  ["nico", "neutral", "It says 'cousin'."],
  ["odette", "neutral", "It says forty dollars. There's a Vance sells hamburgers. No relation. We had it checked."],
  ["nico", "happy", "What letter?"],
  ["odette", "happy", "I'm beginning to see what that girl sees in you."]],
 "ah_l9_a": [["strand_ed", "neutral", "Hit the pad. Not m... 'Strand's Circus.' That's us."]],
 "ah_l9_b": [
  ["strand_ed", "surprised", "That's my DAD. He ran away to the circus when he was nine."],
  ["strand_ed", "sad", "He always said nobody noticed. He said he was very quiet."],
  ["nico", "neutral", "It says he can come home when he's had enough."],
  ["strand_ed", "happy", "He never had enough. He had ME."],
  ["strand_ed", "neutral", "...So that's why I have to wear the vest."]],
 "ah_l10_a": [["gus", "surprised", "Masters Pereira? That's me and my brother."]],
 "ah_l10_b": [
  ["gus", "happy", "The SUBMARINE! We saved up all summer. We painted the dock for it."],
  ["nico", "neutral", "There's $4.95 in there."],
  ["gus", "sad", "...He still gets up at five and looks at the water. I always thought it was the weather."],
  ["nico", "neutral", "Do you want to tell him?"],
  ["gus", "neutral", "That it was cardboard? ...No. Let him look."]]}}
```
7. State of `int_canteen`: a slate at the window table, FIRST. From now on the six old men there have their plates before anybody else is served.
8. Odette folds the letter three times during the second box and puts it under the short leg of the flower stand (state: the stand is straight). Then Nico's "What letter?".
9. Little Ed holds the letter between two fingers like a butterfly. He is the only one who asks to have the envelope too.
10. Through the window of the shop one sees his brother's back, hat, on the dock, looking at the water. He has a use on Opening Day (window 5).

### 8.3 Eleven, which is not what it seems
Same bag, same postmark. But the stamp is fifteen cents, the paper is dry, and in pencil on the back it says NOT YET. Trying to deliver it before its time gives a toast: *NOT YET. In pencil. Somebody ought to be asked.* The postmark is real: the date stamp on Arthur's desk has shown August 31, 1939 since that night, because no mail has gone out since. He wrote it in the winter of 1979, when the plaque went up, and put it into the only mail there was.

First he is asked (`P.arthur`, or on his bench; book `l11a`), then it goes to Birdie:

```json
{"lines": {
 "ah_l11_ask": [
  ["nico", "neutral", "There's one in the bag that says NOT YET on the back. In pencil."],
  ["arthur", "surprised", "Is that still there?"],
  ["nico", "neutral", "It's got a fifteen cent stamp. In '39 a letter was three."],
  ["arthur", "neutral", "...I suppose it's yet."]],
 "ah_l11_a": [["birdie", "neutral", "August 31, 1939? I was a kid. I didn't know anybody with a stamp."]],
 "ah_l11_b": [
  ["birdie", "surprised", "...He could have SAID."],
  ["nico", "neutral", "He did. It says NOT YET on the back."],
  ["birdie", "happy", "Hold my barrel, son."]]},
 "bubbles": {"ah_l11_out": [["birdie", "ARTHUR!"]],
  "ah_bench": [["arthur", "I still can't stand it. Look at it. Showing off."], ["birdie", "Eat your sandwich, Arthur."]]}}
```
She puts the barrel into his arms (`hold`), he sinks to his knees with it, she is out of the door; from outside, small, `ah_l11_out`. On the next visit both sit on the bench at Seagate Steps, `ah_bench`.

### 8.4 Twelve, the last
It lies at the bottom of the bag when the bag is otherwise empty. `oq_kettle`, evening; at his own door (1030) the prompt is KNOCK, not ENTER. He knocks. Tess opens, headphones round her neck.

```json
{"lines": {
 "ah_l12_a": [
  ["tess", "neutral", "You live here."],
  ["nico", "neutral", "It's a delivery."]],
 "ah_l12_b": [
  ["tess", "neutral", "...Up and left. I've been hitting that window with a SHOE for twenty years."],
  ["nico", "neutral", "She was twelve."],
  ["tess", "neutral", "She stole my house, Nico."],
  ["tess", "neutral", "...She was twelve FIRST."]],
 "ah_l12_b_open": [
  ["tess", "neutral", "'Push up and left.' She told me that already. It works."],
  ["nico", "neutral", "She was twelve."],
  ["tess", "neutral", "She stole my house, Nico."],
  ["tess", "neutral", "...She was twelve FIRST."]]},
 "bubbles": {"ah_l12_up": [["tess", "Up and left! It WORKS!"]], "ah_l12_lamp": [["tess", "Tell Dot. On Monday. The window's on."]]}}
```
Between the third and the fourth box of B she steps out into the street and looks up at the window over the shop, 2 s, and he looks at her. Then she goes in. He stays outside. Above: a jerk, the window flies open (`ah_l12_up` from the window, (1010, 96); a gull leaves). 2 s. A lamp is put on the sill and lit (`lamp_on`). `ah_l12_lamp`. The lamp burns there from now on by day and by night; it is one of the hundred and the only one that is not in a street. `ah_l12_b_open` after Opening Day (then without the jerk; the window opens like butter).

## 9. Twenty-five, fifty, seventy-five, a hundred

### 9.1 Twenty-five: `ah_m25`
In the shop her voice from the stairs, `ah_m25_up`; the door to the roof stands open. `oq_roof`, night. She sits in her lawn chair (`ROOF_CHAIRS[0]`), his is empty; he sits down by himself. The city: the lamps he has lit are there, in their places, few and far apart.

```json
{"bubbles": {"ah_m25_up": [["tess", "Come up! And bring the coffee! It's about light!"]]},
 "lines": {
 "ah_m25_1": [
  ["tess", "neutral", "I used to sit up here and count the windows going out."],
  ["nico", "neutral", "And now?"],
  ["tess", "happy", "{lamps_less}."]],
 "ah_m25_2": [
  ["tess", "happy", "{lamps}."],
  ["nico", "happy", "That one buzzes. I told them it buzzes."],
  ["tess", "tender", "Shh. I'm counting."]]}}
```
`{lamps}` is the number in words, `{lamps_less}` one less. Between the parts, far off in the picture, the lamp that was lit last comes on, and the buzz arrives one second after the light. They stay sitting; 4 s; then the player has the stick. Whoever does not touch it stays sitting with her as long as he likes.

### 9.2 Fifty: `ah_m50`
`int_diner`. Dot (380, 246) still in her coat, a basket on the counter; she has just come from the bus.

```json
{"lines": {"ah_m50": [
  ["dot", "neutral", "It's Monday, hon. She ate the lot. Then she gave me this."],
  ["narrator", "neutral", "A brass key. The tag is in very good handwriting: STREET LAMPS, ALL DISTRICTS. G.C."],
  ["dot", "neutral", "And she said, don't look at the numbers on that list. Look at the dates."],
  ["nico", "surprised", "...The first one she ever switched off was ours. Outside Rosie's."],
  ["nico", "neutral", "Why that one?"],
  ["dot", "sad", "She could see it from the tower. She said it kept her awake."],
  ["dot", "neutral", "I told her it's back on."],
  ["nico", "neutral", "What did she say?"],
  ["dot", "happy", "She asked for seconds."]]}}
```
Nico owns `lamp_key`. What it does (file 5): on the map the hint of every dark lamp is now shown in full.

### 9.3 Seventy-five: `ah_m75`
`int_diner`. Eli (150, 262) with Price's notebook in his hand, Price (600, 258), Dot. When Nico comes in all three stop talking.

```json
{"lines": {"ah_m75": [
  ["nico", "neutral", "Is something wrong with Tess?"],
  ["eli", "surprised", "No! Why? No."],
  ["nico", "neutral", "She asked Price about witnesses."],
  ["price", "neutral", "...To a crime."],
  ["nico", "surprised", "What crime?"],
  ["price", "neutral", "Jaywalking."],
  ["nico", "neutral", "She measured my finger. She said it was for the BAT."],
  ["eli", "neutral", "I have to go and count something."],
  ["dot", "happy", "Eat your pie, hon."]]}}
```
From then on people stop talking when he comes into a room (bubbles over two people, `...`, once per room), and Harold has a new card (10.3).

### 9.4 A hundred, the roof: `ah_roof`
With the hundredth lamp every light in the city goes on once more, all together (file 5). At Rosie's nobody is behind the counter; a note sticks to the booth where FOR N. always sticks: **FOR N. ROOF. BRING THE CLIPBOARD.** The door to the roof is open and light falls through it. Objective: *There is a note on Tess's booth.*

`oq_roof`, night. The picture begins over the city, 5 s: a hundred lamps, eight colors, down to the sea. Then down to the roof: two lawn chairs, the string of bulbs, the transmitter (425) with its red lamp lit. She stands at (318, 266), her back to the stairs, index cards in one hand, the microphone in the other.

```json
{"lines": {
 "ah_roof_1": [
  ["tess", "neutral", "Good evening, Bellwether."],
  ["nico", "neutral", "It's just me."],
  ["tess", "neutral", "I KNOW it's just you. That's the problem."],
  ["tess", "neutral", "I had this. I did it in the shop. Suds & Duds stopped the dryers."],
  ["nico", "neutral", "What does the card say?"],
  ["tess", "neutral", "'Pause here.'"],
  ["nico", "tender", "Take your time. I'm early, for once."],
  ["tess", "neutral", "This one isn't for the show."]],
 "ah_roof_2": [
  ["tess", "tender", "Marry me. That's the whole package."],
  ["nico", "tender", "...Do I have to sign for it?"],
  ["tess", "happy", "Clipboard."],
  ["nico", "tender", "You're asking me with a FORM."],
  ["tess", "tender", "You like forms."]],
 "ah_roof_3": [
  ["nico", "tender", "Somebody offered me a deal about you."],
  ["tess", "surprised", "When?"],
  ["nico", "tender", "Just now. Same day. You hear it first."],
  ["tess", "tender", "And? Say it out loud. I'm in radio."],
  ["nico", "tender", "Yes."]],
 "ah_roof_4": [
  ["tess", "surprised", "Is it still going?"],
  ["nico", "neutral", "I think you have to turn it off."],
  ["tess", "neutral", "I know how to turn it off."],
  ["nico", "tender", "...So why don't you?"],
  ["tess", "tender", "Shut up, Nico."]]},
 "captions": {
 "ah_roof_cards": [
  ["eli", "Something's coming down. It says, 'Don't call it a coincidence.'", 3.4],
  ["mara", "Eli. Put it DOWN.", 2.2]],
 "ah_roof_air": [
  ["narrator", "\"...Yes.\"", 2.0],
  ["dot", "We HEARD that, hon!", 2.0],
  ["abel", "Occupied!", 1.6],
  ["birdie", "ABOUT TIME!", 2.0]]},
 "short": {"ah_sign": "Sign with your finger.", "ah_sign_pad": "Hold {punch} and move the stick. {kick} signs for you.", "ah_101": "100 OF 100. AND ONE."}}
```

|After|What happens|
|-|-|
|"This one isn't for the show."|She puts her hand flat on the transmitter's switch, the same movement and the same click as in `ah_drum5`. The red lamp goes out. She hangs the microphone on its nail between the two chairs, where it hears everything, and turns her back on the transmitter. She lets the index cards sail over the parapet, all of them; they turn in the light of the string. From below `ah_roof_cards`. **During the second caption the red lamp behind her flickers and comes on again.** The camera has it in the picture, at the right edge, and does nothing about it. Neither of the two sees it.|
|She turns to him|No microphone, no cards, her hands do not know what to do. Everything that hums has stopped. 90 ticks. Then the first box of `ah_roof_2`.|
|"...the whole package."|4 s. Only the city.|
|"Clipboard."|He pulls it out from under his jacket (`offer`). The sheet fills the screen: the last page of the *Schedule of Lamps Discontinued*, line 100 with its signature, and below it, in her handwriting: **101. The roof, 41 Kettle Street. Two keepers.** Under it her name, already signed, and a second line with an X. The two boxes about the form are spoken over it.|
|**The player signs**|`ah_sign`. A field of 200 by 56 units, a blue ballpoint line that follows the finger; big buttons AGAIN and DONE. With a pad or keys: `ah_sign_pad`. After 20 s without a stroke, with SKIP, and for the campaign bot, Nico writes *N. Vale* himself. Nobody checks what it says. The signature is kept (`sign`) and shown on the wedding photograph, in the lamp list under 101 and in the journal.|
|`ah_roof_3`|They stand 24 units apart. On "Yes." he says it as he would say it to her, quietly.|
|**Half a second later**|out of forty open windows, half a second late as every radio is: *"...Yes."* His own voice, from below, all over the street. `ah_roof_air`. Then all of it: applause, somebody bangs a pan, Number 9's horn from under the ground, a bus, a dog, the dryers. Both of them turn their heads, very slowly, to the red lamp.|
|`ah_roof_4`|**The words are the ones on the tape** (`a4_tape`). Both notice at the third box; one sees it, they do not say it. On "Shut up, Nico." she kisses him (pair `kiss`) and feels for the switch behind her with one hand. Caption *Click.* The red lamp goes out. It is quiet.|
|2 s|Between the two lawn chairs a bulb comes on that has never burned before. Toast `ah_101`. Music: `walk_me_west`, sung. They sit down. 6 s. Fade.|

The book `roof` is set when he has signed. Up to then the scene begins again from the note.

### 9.5 The photograph: `ah_wed`
It follows the fade at once: one photograph falls, like the ending cards (rows in the form of the table `cards`, shown by the same `PhotoPile`). Picture id `wedding`, one picture, four taps.

```json
{"own": {"wedding": [
 ["", "They got married on Kettle Street, on a Sunday. He was forty minutes early. She was forty-one.", "narrator neutral. The whole table, everybody.", "wedding"],
 ["", "The clerk checked everything twice. Licensed, open, lit, with patrons. Noted.", "clerk neutral. Same picture.", ""],
 ["", "This is the only known photograph of Dot sitting down.", "dot surprised. Same picture.", ""],
 ["", "He's looking at the camera in this one. She isn't.", "tess tender. Same picture.", ""]]},
 "bubbles": {"ah_wed_file": [["nico", "It's on tape. The whole thing. W?"], ["tess", "Y."]]}}
```
`tools/scenery/cards/wedding.py`: ROOM `oq_kettle`, evening, every lamp lit; VIEW (870, 1190, 62, 262). One long table in front of Rosie's, from x 905 to 1165, all of them behind it, facing us, two or three rows. The cloth is a dust sheet from the pier and still has its tag, MR. DUCKS.

|x|Who, and what they do|
|-|-|
|888|Frank on a crate with a snare drum and brushes. He is the only one who looks at the couple's feet.|
|906|Little Ed, kneeling, so that he fits in; two paper flowers left in his hand|
|926|Benny in a tie. The tie is losing.|
|944|Wes the plush walrus on a chair of his own, with a bow tie|
|960|Otis with the hand bell, mouth open|
|980|Mrs. Alvarez, looking under the table, where Pip and Biscuit are, with a ring cushion and no rings|
|1000|**Dot, sitting.** She does not know what one does with one's hands.|
|1024|**Nico**, courier jacket, the clean one, a paper flower in the buttonhole, startled by the flash, **looks into the camera**|
|1046|**Tess**, white dress, over it Rosie's rose satin jacket, **looks at him**. One hand on the clipboard. On its sheet the player's signature|
|1034, behind|The clerk on a crate, stamp raised|
|1056, on the table|The photograph of 1959, leaning against a glass|
|1074, 1092|Eli with the ledger; Mara, her hand on his sleeve, holds him back from counting|
|1096, top edge|Jett, upside down, in the middle of a backflip. Nobody looks.|
|1112|Price holds the menu up in front of the face. Only the eyes are to be seen, and they are wet.|
|1128|Arthur, flag rolled up, looking at his watch, content|
|1142|An empty chair, a plate under a napkin, a card: RESERVED. GEORGIE. NO RUSH.|
|1150|Duke, who has the bouquet and would like not to have it|
|1172|**Birdie lifts the piano. And the pianist.** Walter plays on.|
|lower edge|The shadow of a boy with a cap and a camera: Teddy|

Back row, small, between the heads: Otto, Rhea and Lou with a fish slice, Kiki with a brush behind her ear, Mags with the ladle, Rosa, both Hollises, Sal, Mae in the doorway with folded arms, Gus and his brother in his hat, Hank, Mrs. Lind and Abel, four inspectors in one line, Tuck with an umbrella. In the window over the shop the lamp: it is the light that stays on while the picture fades (`wedding_light.webp`).

Afterwards, `int_records`, the next evening: the photograph hangs in the one frame on the shop's wall that has always been empty (522, 78), look spot. The two stand below it, `ah_wed_file` (Y is for YES). `wed` is set. **From this wall one can see again**, big choices, one box: *Opening Day. / The lights come on. / The roof. / The wedding.* (played as memories: nothing is counted, nothing is changed).

## 10. What people say
Three times something new for everybody: `_l` while the lamps come on, `_o` after Opening Day, `_w` after the wedding. The rows go in front of everything the person has said so far, in the order w, o, l:

```python
for who in PEOPLE:                       # everybody of whom a line ah_<who>_<x> exists below
    npc[who + "<"] = [{"if": "act4_done & " + c, "say": f"ah_{who}_{x}", "turn": True}
                      for x, c in (("w", "ah:wed"), ("o", "ah:opened"), ("l", "ah:list")) if f"ah_{who}_{x}" in lines]
```
**`turn` is new** (three lines in `Story._chat`): such a row is passed over if it was the last thing this person said. So the new line and the old ones take turns, and nothing of Act IV gets lost.

### 10.1 The town
```json
{"lines": {
 "ah_dot_l": [["dot", "happy", "That lamp outside buzzes, hon. I like it. It sounds like somebody's home."]],
 "ah_dot_w": [["dot", "happy", "I sat down for eleven minutes at your wedding, hon. Don't tell anybody."]],
 "ah_mara_l": [["mara", "neutral", "Greyline wired those lamps with whatever was lying around. I found a fork in one."]],
 "ah_mara_o": [["mara", "happy", "Six shutters, forty-nine years of salt. Five went up on the first pull. I'm not mad about the sixth."]],
 "ah_mara_w": [["mara", "happy", "The rings are brass. From Number 9's old headlamp. Otis cried on them. They're polished."]],
 "ah_eli_l": [["eli", "happy", "Every lamp needs a Form 12. I've got a hundred Form 12s. I've never been happier."]],
 "ah_eli_o": [["eli", "happy", "I sold the first regular ticket. To myself. I was very polite about it."]],
 "ah_eli_w": [["eli", "happy", "I counted the guests. Twice. Nobody asked me to."]],
 "ah_benny_l": [["benny", "neutral", "I heard that last one on the radio, kid. You're still dropping your right."]],
 "ah_benny_o": [["benny", "neutral", "Took the train to the sea. Stood the whole way. Good for the legs."]],
 "ah_benny_w": [["benny", "happy", "All those years I told you to keep your hands up. And you go and give one away."]],
 "ah_price_l": [["price", "neutral", "Fewer calls at the station. People ring your girl first. I'd be insulted, but she's faster."]],
 "ah_price_o": [["price", "neutral", "My report's one line long. 'Railroad confirmed.'"]],
 "ah_price_w": [["price", "neutral", "Officially, I wasn't at your wedding. Officially, I didn't cry."]],
 "ah_alvarez_l": [["alvarez", "neutral", "Biscuit stops at every lamp now. There are so MANY of them. We need two hours."]],
 "ah_alvarez_o": [["alvarez", "happy", "Biscuit rode the train with his head out of the window. In a TUNNEL."]],
 "ah_alvarez_w": [["alvarez", "neutral", "Biscuit carried the rings. Then he carried them further. We got them back."]],
 "ah_gus_l": [["gus", "neutral", "My brother counts the harbor lamps from the dock. He gets a different number every night."]],
 "ah_gus_o": [["gus", "happy", "I set switches for thirty years. Nobody ever sent me a train that went somewhere nice."]],
 "ah_gus_w": [["gus", "happy", "Chowder for sixty. I cried in it. It's better that way."]],
 "ah_mags_l": [["mags", "neutral", "There's a lamp over the kitchen door now. First time anybody can see who does the cooking."]],
 "ah_mags_o": [["mags", "neutral", "I send soup down to that old fellow. The bowl comes back washed, with a receipt."]],
 "ah_mags_w": [["mags", "happy", "Somebody finally ordered the wedding cake and went through with it."]],
 "ah_pepper_l": [["pepper", "neutral", "Popcorn's a dollar. Family pays two. We know how much you eat."]],
 "ah_pepper_o": [["pepper", "happy", "They come up out of the SEA now, with their coats on. I sold eleven towels."]],
 "ah_pepper_w": [["pepper", "happy", "The taffy was a present. The bill's for the bag."]],
 "ah_birdie_l": [["birdie", "neutral", "I've got a hundred seats and ninety-nine cushions. Somebody's going to be cross."]],
 "ah_birdie_o": [["birdie", "happy", "He brings me the paper at 5:40. To the minute. I used to sleep till nine."]],
 "ah_birdie_w": [["birdie", "happy", "I lifted the piano, son. AND the pianist. He's put on weight since '51."]],
 "ah_walter_l": [["walter", "neutral", "My first teacher said I play everything in three, sir. She didn't mean it kindly."]],
 "ah_walter_o": [["walter", "happy", "There's an echo down there, sir. Very musical. It waits its turn."]],
 "ah_walter_w": [["walter", "happy", "I played it to the end, sir. Nobody got off."]],
 "ah_tuck_l": [["tuck", "neutral", "There's a lamp at my window, sir. I can now see the queue. There still isn't one."]],
 "ah_tuck_o": [["tuck", "happy", "There is a queue, sir. Eleven people. I've had to sit down."]],
 "ah_tuck_w": [["tuck", "neutral", "I was asked to bring the umbrella, sir. It didn't rain. One likes to be ready."]],
 "ah_otto_l": [["otto", "neutral", "My crew hangs the lamps. Straight. Crooked comes out of their pay."]],
 "ah_otto_o": [["otto", "neutral", "My old man always said he dug a train to the sea. We thought it was the beer."]],
 "ah_otto_w": [["otto", "happy", "Strongest table I ever built. Birdie danced on it."]],
 "ah_duke_l": [["duke", "neutral", "More light. You know what that means? I can see every streak I missed."]],
 "ah_duke_o": [["duke", "neutral", "They've got windows down there with the OCEAN on the other side. Don't tell them I do windows."]],
 "ah_duke_w": [["duke", "angry", "I caught the bouquet. Nobody say anything."]],
 "ah_rhea_l": [["rhea", "neutral", "People stay out later. People who stay out later buy fish."]],
 "ah_rhea_o": [["rhea", "neutral", "There's a window on the sea at that station. Lou stands there and takes orders."]],
 "ah_rhea_w": [["rhea", "neutral", "We gave you a fish slice. It's ours. I mean, it's yours."]],
 "ah_lou_l": [["lou", "happy", "Moonlight mackerel! It's the same mackerel! They don't KNOW that!"]],
 "ah_lou_o": [["lou", "happy", "I point at one and say, 'That one, ma'am?' They LOVE it."]],
 "ah_lou_w": [["lou", "happy", "It's legit! I've got the receipt! It's MY receipt!"]],
 "ah_jett_l": [["jett", "happy", "Parkour club can see where it lands now. It's a whole new sport."]],
 "ah_jett_o": [["jett", "neutral", "Nana won't take the train. She says if the sea wants to see her, it knows the address."]],
 "ah_jett_w": [["jett", "neutral", "I did a backflip at your wedding. Nobody saw. You were BUSY."]],
 "ah_kiki_l": [["kiki", "surprised", "I've been painting in the dark for years. Turns out that one's GREEN."]],
 "ah_kiki_o": [["kiki", "happy", "Arthur wants a mural. Any color I like, he says, as long as it's on time."]],
 "ah_kiki_w": [["kiki", "happy", "I'm putting you both on a wall. Hold still. No. Hold HANDS."]],
 "ah_teddy_l": [["teddy", "happy", "Extra! Extra! Lamp comes on! I've sold that headline fifty times!"]],
 "ah_teddy_o": [["teddy", "happy", "Extra! Extra! Train arrives! It's only news the first time. I'm milking it."]],
 "ah_teddy_w": [["teddy", "happy", "Extra! Extra! Delivery boy delivered! I've been saving that one."]],
 "ah_otis_l": [["otis", "neutral", "She's humming again. Or that's my knee. They're about the same age."]],
 "ah_otis_o": [["otis", "sad", "'Does this one go to the sea?' A little girl asked me that today. I had to sit down."]],
 "ah_otis_w": [["otis", "happy", "I rang the bell at your wedding. Force of habit. Mind the gap."]],
 "ah_mae_l": [["mae", "neutral", "Benny's got me in a circus tent. With a BOW. I asked for a belt."]],
 "ah_mae_o": [["mae", "neutral", "I run the platform end to end now. Best cardio in town. They punch my ticket every lap."]],
 "ah_mae_w": [["mae", "neutral", "I stood by the door at your wedding. In case anybody objected."]],
 "ah_odette_l": [["odette", "neutral", "They've put a lamp outside my door. It's straight. I'm getting used to it."]],
 "ah_odette_o": [["odette", "neutral", "I was invited to the sea. I telephoned. I waved. One can overdo things."]],
 "ah_odette_w": [["odette", "happy", "I knitted you something for two. You'll have to learn to walk in it."]],
 "ah_pip_o": [["pip", "happy", "I'm allowed one yard of paper a day. ONE. I'm saving the front for last."]],
 "ah_lind_o": [["lind", "happy", "He kept that flower. It's flat as a stamp. He gave it to me ANYWAY."]],
 "ah_strand_ed_l": [["strand_ed", "neutral", "Auntie says in the tent I can hit people back. I have to say please."]],
 "ah_strand_ed_w": [["strand_ed", "happy", "I made all the flowers. There were two left. I kept the two."]],
 "ah_clerk_w": [["clerk", "neutral", "The form for two keepers has two lines. I had wondered when somebody would use the second one."]]}}
```

### 10.2 Rows with a reason of their own
In front of the rows above, also with `turn`:

```json
{"npc": {
 "dot<": [
  {"if": "act4_done & ah:reply & letters>=12", "say": "ah_dot_window", "turn": true},
  {"if": "act4_done & ah:wed", "say": "ah_dot_cake", "turn": true},
  {"if": "act4_done & ah:opened", "say": "ah_dot_mon", "turn": true}],
 "walter<": [{"if": "act4_done & ah:drum>=7 & !ah:wed", "say": "ah_walter_drum", "turn": true}],
 "otto<": [{"if": "act4_done & ah:drum>=6 & !ah:opened", "say": "ah_otto_drum", "turn": true}],
 "arthur": [
  {"if": "ah:reply & !ah:reply>=2", "say": "ah_reply2_1"},
  {"if": "ah:wed", "say": "ah_arthur_w", "turn": true},
  {"if": "ah:opened", "say": "ah_arthur_o", "turn": true},
  {"if": "ah:opened", "say": "ah_arthur_o2", "turn": true},
  {"if": "ah:arthur>=2", "say": "ah_arthur_wait"}],
 "frank": [
  {"if": "ah:drum>=8", "say": "ah_frank_diner", "turn": true},
  {"if": "ah:stand>=2", "say": "ah_frank_2", "turn": true},
  {"if": "ah:stand>=1", "say": "ah_frank_1", "turn": true},
  {"say": "ah_frank_0"}],
 "inspector": [{"if": "ah:opened", "say": "ah_inspector_o"}]},
 "lines": {
 "ah_dot_mon": [["dot", "neutral", "She asked if he always waves that slowly. I said, he's had time to practice, hon."]],
 "ah_dot_window": [["dot", "neutral", "I told her the window's on. She didn't say anything, hon. She looked out of hers."]],
 "ah_dot_cake": [["dot", "happy", "I brought her cake. She left me a tip, hon. Fifteen cents. She carries CHANGE now."]],
 "ah_walter_drum": [["walter", "happy", "I've turned around, sir. He's still there."]],
 "ah_otto_drum": [["otto", "neutral", "Sorrel? Nineteen years on my big hammer. Never late, never said a word. I thought he was rude."]],
 "ah_arthur_wait": [["arthur", "neutral", "She may come at any moment, sir. I should not like to be sitting down."]],
 "ah_arthur_o": [["arthur", "happy", "Every fifteen minutes, sir. I have had to buy a second pencil."]],
 "ah_arthur_o2": [["arthur", "neutral", "A gentleman asked me yesterday what there is to see here. I said, the timetable."]],
 "ah_arthur_w": [["arthur", "happy", "The ceremony began four minutes late, sir. I have decided not to write it down."]],
 "ah_frank_0": [["frank", "neutral", "I saw her hand. Is yours all right?"]],
 "ah_frank_1": [["frank", "neutral", "You got in front of her. I'd have done the same, son. It would've been wrong, too."]],
 "ah_frank_2": [["frank", "neutral", "She says you know where to stand. That's most of it, son."]],
 "ah_frank_diner": [["frank", "happy", "I have breakfast on Kettle Street now. Twice, if I drum on the counter in here."]],
 "ah_inspector_o": [["inspector", "happy", "Mind the gap, sir. We have one now."]]}}
```
`ah_dot_mon` is the only place where Step 6 is mentioned again, and only like this.

### 10.3 Things that say something
```json
{"looks": {
 "harold<": [
  ["act4_done & ah:wed", "I SAID ASK AGAIN. SHE ASKED."],
  ["act4_done & ah:m75", "SHE HAS A QUESTION. IT IS NOT FOR ME."]],
 "photo_1959": [
  ["ah:drum>=7", "Rosie, nineteen. Five men in white jackets. One of them counts by her feet."],
  ["", "Rosie, nineteen. Five men in white jackets. Four of them look at the camera."]],
 "vault_phone": [
  ["ah:opened", "It rings whenever something nice has happened."],
  ["", "Brass, black cord. A card hangs over it: 6:15."]],
 "arthur_plate": [
  ["ah:plaque", "FOR ARTHUR, WHO HATED THE SEA AND CAME EVERY DAY. Below it, new and very straight: STILL DOES."]],
 "arthur_jar": [
  ["ah:plaque", "Fresh flowers. Fresh water. Neither of them ever noticed that there were two of them doing this."]],
 "hatch": [["", "A suitcase full of records, on a hatch, on a railroad."]],
 "pier_board": [
  ["ah:opened", "FIRST TRAIN: ARRIVED. The paint is a slightly different black."],
  ["", "FIRST TRAIN: DELAYED."]],
 "wed_photo": [["ah:wed", "Everybody. Dot, sitting. He's looking at the camera."]],
 "rosie_window": [["letters>=12", "The window's open. There's a lamp in it. You can see it from the sea."]],
 "paper_train": [["ah:opened", "Pip was here. One yard."], ["", "A train of 1939, in brown paper and string. DO NOT OPEN BEFORE SATURDAY."]],
 "sam_letter": [["", "Sam's letter. It hangs a little crooked. Nobody straightens it."]]}}
```

## 11. The tables for the program
```json
{"characters": {
 "arthur": {"name": "Arthur Day", "portrait": "arthur"},
 "frank": {"name": "Frank Sorrel", "portrait": "frank"},
 "inspector": {"name": "Inspector", "portrait": "inspector"}},
 "items": {
 "lamp_list": {"name": "The Clipboard", "kind": "key", "icon": "manifest", "desc": "Schedule of Lamps Discontinued, 1979 to 1988. One hundred lines for somebody's name."},
 "mailbag": {"name": "First Mail to the Sea", "kind": "key", "icon": "satchel", "desc": "Twelve letters of August 31, 1939. A little wet. A little late."},
 "ticket_one": {"name": "Ticket No. 1", "kind": "key", "icon": "ticket", "desc": "One child, one way. Paid in dimes."},
 "white_bottle": {"name": "The White One", "kind": "key", "icon": "bottle", "desc": "Twice a day, with water. For Miss Hollis, Pier Square."},
 "lamp_key": {"name": "A Brass Key", "kind": "key", "icon": "gate_key", "desc": "STREET LAMPS, ALL DISTRICTS. G.C."}},
 "story": {"notes": {
 "ah_lamps": "Greyline switched off a hundred street lamps. Every one needs a keeper who signs for it. I have the clipboard.",
 "ah_line": "Line 4 goes to the sea after all. Nobody told the stationmaster that it doesn't.",
 "ah_ticket": "Ticket No. 1 was sold to Georgina Crane, aged twelve. He has kept her seat.",
 "ah_drummer": "Frank Sorrel played the drums on the pier until 1969. He is Tess's father. He is two stops away.",
 "ah_open": "The first train to the sea was forty-nine years, fifteen days and four minutes late.",
 "ah_roof": "Lamp 101. The roof, 41 Kettle Street. Two keepers."}},
 "encounters": {
 "int_records": {"events+": [{"id": "ah_visit", "at": 0, "requires": "tess_roof_done | tess_raid_done"}]},
 "int_diner": {"events+": [{"id": "ah_visit", "at": 0, "requires": "act4_welcomed"}],
  "npcs+": [{"id": "frank", "x": 560, "y": 262, "pose": "sit", "facing": -1, "requires": "act4_done & ah:drum>=8"}]},
 "oq_roof": {"events+": [{"id": "ah_visit", "at": 0, "requires": "tess_roof_done"}]},
 "oq_kettle": {"events+": [{"id": "ah_visit", "at": 0, "requires": "act4_done"}]},
 "ul_vault": {"events+": [{"id": "ah_visit", "at": 0, "requires": "act4_done"}]},
 "bw_steps": {"events+": [{"id": "ah_visit", "at": 0, "requires": "act4_done"}],
  "npcs+": [{"id": "arthur", "x": 508, "y": 225, "pose": "sit", "facing": 1, "requires": "act4_done & ah:bench"},
   {"id": "birdie", "x": 546, "y": 225, "pose": "sit", "facing": -1, "requires": "act4_done & ah:bench"}]}},
 "own": {
 "due": [
  ["ah_calls", "int_records", "!ah_calls_seen & stage==underline & tess_roof_done | !ah_calls_seen & tess_raid_done | !ah_calls_seen & act4_done"],
  ["ah_list", "int_diner", "act4_welcomed & !ah:list"],
  ["ah_reply1", "int_diner", "act4_done & ah:opened>=3 & lamps>=40 & !ah:reply"],
  ["ah_m50", "int_diner", "act4_done & ah:list & lamps>=50 & !ah:m50"],
  ["ah_m75", "int_diner", "act4_done & ah:m50 & lamps>=75 & !ah:m75"],
  ["ah_roof", "oq_roof", "act4_done & lamps>=100 & !ah:roof"],
  ["ah_m25", "oq_roof", "act4_done & ah:fresh & lamps>=25 & !ah:m25"],
  ["ah_drum4", "int_records", "act4_done & ah:drum==3"],
  ["ah_home", "int_records", "act4_done & ah:drum>=7 & !ah:home"],
  ["ah_drum8", "int_records", "act4_done & ah:home>=4 & !ah:drum>=8"],
  ["ah_off1", "int_records", "!ah:off & calls>=2 | act4_done & !ah:off & lamps>=16"],
  ["ah_off2", "int_records", "ah:off==1 & calls>=5 | act4_done & ah:off==1 & lamps>=22"],
  ["ah_off3", "int_records", "act4_done & ah:off==2 & calls>=8 | act4_done & ah:off==2 & lamps>=30"],
  ["ah_off4", "int_records", "act4_done & ah:off==3 & calls>=12 | act4_done & ah:off==3 & lamps>=36"],
  ["ah_off5", "int_records", "act4_done & ah:off==4 & calls>=15 | act4_done & ah:off==4 & lamps>=42"],
  ["ah_off6", "int_records", "act4_done & ah:off==5 & calls>=18 | act4_done & ah:off==5 & lamps>=48"],
  ["ah_off7", "int_records", "act4_done & ah:off==6 & calls>=21 | act4_done & ah:off==6 & lamps>=55"],
  ["ah_off8", "int_records", "act4_done & ah:off==7 & calls>=24 | act4_done & ah:off==7 & lamps>=62"],
  ["ah_off9", "int_records", "act4_done & ah:off==8 & calls>=28 | act4_done & ah:off==8 & lamps>=70"],
  ["ah_off10", "int_records", "act4_done & ah:off==9 & ah:m75 & lamps>=88"],
  ["ah_plaque", "bw_steps", "act4_done & ah:arthur>=2 & !ah:plaque"],
  ["ah_abel", "oq_kettle", "act4_done & ah:abel==1"],
  ["ah_phone", "ul_vault", "act4_done & ah:card & !ah:phone"],
  ["ah_phone_after", "ul_vault", "act4_done & ah:opened & !ah:phone>=2"]],
 "after_bout": [
  ["ah_drum3", "act4_done & ah:drum==2 & evenings>=3"],
  ["ah_drum6", "act4_done & ah:drum==5 & evenings>=5"],
  ["ah_drum7", "act4_done & ah:drum==6 & evenings>=7"]],
 "line3": [
  ["ah_drum1", "!ah:drum & calls>=3 | !ah:drum & evenings>=1"],
  ["ah_drum2", "act4_done & ah:drum==1 & calls>=8 | act4_done & ah:drum==1 & evenings>=2"],
  ["ah_drum5", "ah:drum==4 & ah:since4>=3 | ah:drum==4 & evenings>=5"],
  ["ah_line3", "ah:drum>=8 & ah:since8>=10"]],
 "objectives": [
  ["ah:day>=5 & !ah:opened", "Show Miss Crane the windows."],
  ["ah:day & !ah:opened", "Walk Miss Crane to her train."],
  ["ah:asked & !ah:day", "Everything is ready. Tell Tess when it's Saturday."],
  ["ah:price & !ah:asked", "Georgina Crane would have to come through the shop. Ask Tess."],
  ["ah:arthur>=2 & !ah:price", "Deliver Ticket No. 1. Officer Price knows the address."],
  ["ah:phone & !ah:arthur>=2", "Take the cage down. Somebody is waiting for a train."],
  ["ah:card & !ah:phone", "A telephone is ringing in the winding house, at the east end of the Underline."],
  ["lamps>=100 & !ah:roof", "There is a note on Tess's booth."],
  ["ah:reply & !ah:reply>=2", "Mail for the stationmaster of Lamplight Pier."],
  ["ah:list & quest:train4=done & !ah:card", "Otis hears something in the rails. Kessler Street Station."],
  ["ah:wed", "A hundred lamps, and one. Stay as long as you like."],
  ["ah:list", "Light the hundred lamps. The list is on the map."]]}}
```
- **One event per room.** `ah_visit(room)` fires on every visit, asks `own.due` from the top for the first row of this room whose condition holds, sets its book entry and plays it. Nothing due: it returns at once. `ah_calls` also waits until Tess is in the house (upstairs, or behind the counter). As long as she sits upstairs `oq_roof` answers for the rows of `int_records`, `ah_calls` excepted. Opening Day is not in the table: while `day` is set and `opened` is not, the step of that number runs, whatever room the save was made in.
- **Counters that count by themselves:** `home` starts at 1 and grows with every visit to `int_records`, `opened` with every visit to `int_diner`; `since4` and `since8` with every finished call after step 4 and 8 (`ah_line3` sets `since8` back to 0). `letters>=n` counts the bits of `given`.
- `own.after_bout` is asked after the main event of an evening **and after every open ring**, so whoever plays all eight evenings in one go loses nothing. In the eighth evening the drums are Frank's from the start if `drum>=7`; otherwise the stool is turning, as before.
- Frank sits in the diner on every third visit, Arthur on his bench on every other one; the part takes them out of the room again otherwise.
- Letters: `own.letters` (section 8) with `given`. `ah_l<no>_a`, card, `ah_l<no>_b`; `_b_open` instead of `_b` if it exists and `ah:opened`.
- The placeholders `{told_drum}`, `{lamps}`, `{lamps_less}` go into `Story.format_text`.

## 12. New Game+
- `GameState.after` comes along, so all of the book does: lamps stay lit, letters delivered, the signature, the photograph.
- **Comes again, every time:** `ah_calls` after `tess_roof`. It is part of the main story.
- **Never comes again:** everything else in this file. It has happened.
- **Until the second ending the city keeps quiet about it.** `act4_done` is wiped, and with it (every condition carries it) all lines of section 10, the hatch, the plate STILL DOES, Frank, Abel and Mrs. Lind on the bench, the window lamp, the wedding photograph. What stays is the light: the lamps burn from the first evening on, and nobody in the first act can say why. Dot, once, in the first scene in her diner of a second run (`lamps>=1 & !act4_done`): `ah_ng_dot`.
- **After the second ending** Eli has found the list again: `ah_list_again` instead of `ah_list`, then the map. Unfinished stories go on at their next step, finished people stand where they ended.
- Whoever has not signed yet when New Game+ begins finds the note on the booth after the second ending.

```json
{"lines": {
 "ah_ng_dot": [["dot", "neutral", "More lamps out there than I remember, hon. I'm not complaining."]],
 "ah_list_again": [
  ["eli", "neutral", "I found the list again."],
  ["nico", "neutral", "And?"],
  ["eli", "happy", "Still {lamps}. I counted twice."]]}}
```

## 13. What others have to provide
**Figures and portraits (3 and 1).** *Arthur Day* (sheet from `clerk`: long dark coat, cap with a gold cord, white mustache): stand, walk, attention, sit, offer, look at watch, wave with the flag (8 frames, straight arm), write. *Frank Sorrel* (from `gus`: brown jacket, brushes in the back pocket): stand, walk, sit, drum (4 frames), offer, wave him off. The gang's sheet for *Inspector* from file 3, its portrait once. Portrait: an old black telephone for `A voice on the line` as long as nobody has seen him. Everybody else exists.

**Pictures.** Patches in shipped rooms: `ul_vault` telephone with card; `bw_steps` plate STILL DOES; `int_records` hatch lid (3 frames) and suitcase, bag at the door, hook with bag, white feather, wedding photograph; `int_rec` Sam's letter; `int_canteen` slate; `up_velvet` straight flower stand; `oq_kettle` lamp in the window over the shop, open window; `ul_train` the fresh station on the route chart; `oq_roof` city lights by number of lamps (bright points at runtime, one per lamp) and the bulb between the chairs. In `sx_pier`: six shutters that open one by one, Number 9 with see-through windows on our side in which a figure can be seen walking and sitting; the eel (a strip 640 units long, passing in 6 s), the fish, the hat. Card `wedding` with its light layer. Icons: ticket, bottle. Mood `evening` of `oq_kettle` also for `ah:day==1`, letter 12 and `ah_abel`.

**Sounds.** `fingers_short`, `fingers_full` (eight bars, wood, once dry and once through a telephone), `knock_waltz`, `beat_last` (one stroke of a brush on a snare), `shutter` (iron, 45 ticks), `whistle_guard` (short, correct), `train_horn`, `plate_down` on stone, `polka` (eight bars, out of a bad needle), `radio_yes` (a breath of applause out of forty small loudspeakers). The voice in the radios is written, not spoken.

**Engine.** Terms `ah:`, `calls>=`, `evenings>=`, `letters>=`; `turn` in talk rows; a letter card (three sides); the signature field; the clock from Act IV with another caption (`YOU HAVEN'T TOLD HER`); a clock that is moved by windows instead of by time; three pools of light that know who stands in them; the wordless card on the call board (file 1); one of the sixteen lamps a finished story always has must be the one outside the Lucky Spoon and one the one outside Rosie's (file 5).

## 14. Where things do not fit, and what was decided
1. `BRIEF.md` 6 calls Mara and Eli "Reyes"; in the game they are Mara Quinn and Eli Mercer (`game/data/story.json:188` and `190`). Here no surname is used.
2. `BRIEF.md` 2 opens the call board at the booth from stage `underline` on; in that stage Tess is upstairs (`TESS_ON_ROOF` in `game/scripts/autoload/story.gd`, about line 1507; `game/data/encounters.json:2309`, `hide_if`). Decided: she calls down, he picks up (3.1). Nothing has to be moved.
3. `BRIEF.md` 6: "The Chain Dogs are off the Old Quarter for good." The first call therefore speaks of men with chains and not of Chain Dogs.
4. She "came home to bury her" (`tess_list`) and so was not there when Rosie died; but she knows that Rosie could not hold a pen in December. Decided: she was there at Christmas (`ah_drum5_1`), and went back.
5. Little Ed calls Birdie "Auntie" (`a4_u2`), so he cannot have been nine in 1939. Letter 9 is about his father.
6. The seat: the 6:15 of 1939 was a bus, the train of 1988 is a train. "The other side" is only said about the bus; the train repeats the picture without saying so.
7. Forty-nine letters: 1940 to 1988, one each September 2. The brief says "every year"; Dot says the number once (`ah_reply1`).
8. The poster TAKE LINE 4 TO THE SEA (`tools/scenery/rooms/ul_station.py:500`) hangs at x 546, where Number 9 stands after `train4`. Otis therefore quotes the card inside the car.
9. The route chart ends at SHORE (`tools/scenery/rooms/ul_train.py:352`). It gets one more station, wet paint (7.4).
10. `oq_kettle` has its evening only on `a4_evening & !act4_done`. It is needed three times more (see 13).
11. "After Hours" is the title of a film. The words stay in documents and folder names; the player reads A HUNDRED LAMPS.
