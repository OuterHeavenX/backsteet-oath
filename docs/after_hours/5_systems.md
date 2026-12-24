# 5. SYSTEMS: the hundred lamps, the map, pay, tickets, hats, sheets, saves, modules, tests (ids `lamp_*`, `prize_*`)

Read on top of the repo as it stood at commit 29da426 (the first pieces of the base are already in it, table 2). Sizes are game units (u); 1 u is
2 px at 1280x720, 1.6 points on an iPad, 1.1 points on a phone. `tx` are texels of `ui2/map_night.png` (960x520). 60 ticks are one second.

## 1. On one page

|What|Decision|
|-|-|
|Lamp|A condition that `GameState.check` can read. True once = lit for good, stored by id, never recomputed, kept in New Game+|
|Where the hundred stand|Pier 12, old work 16, Night Calls 24, Big Top 24, letters 12, Line 4 12|
|The list|Before Eli finds it (`lamp_list`) nobody says "lamp": sheets only show marks. When it is found, everything already earned lights up in one go|
|Lamp map|Full screen, one big picture, ten places to tap, a drawer with lamp buttons of 48 u, one button GO|
|In the street|A string of lights per district that grows from west to east; the more of it burns, the brighter the night in which the calls are played|
|Pay|5 % of the level bar per minute, $15 x (1 + level / 20) per minute, 1 ticket per minute, 3 tickets for every new lamp|
|18 to 30|2.5 to 3.6 hours, 28 to 100 lamps about 8 hours (calculated, table 7.4)|
|Prizes|24, together 640 tickets; a player with 100 lamps has earned about 715 (calculated, 8.2)|
|Sheets|One class for results, one for boards of cards. Two big buttons, Back is always the quiet one|
|Lost|Never cash, never a thing with a name. Closing the browser costs at most the call, the bout or the stop one is in|
|Teams|No third team. Who fights on Nico's side is an ally (`TEAM_PLAYER`), who watches is neutral|
|Web|Seven rooms, the inspectors and the new songs in `later4.pck`; whatever New Game+ needs in its first room (strings, hats, map) in `index.pck`|

## 2. What stands and what is missing

|Piece|Stands in|Still to do|
|-|-|-|
|Data overlay `data/after/{lamps,calls,bigtop,line,story}.json`, table `own`|`content.gd`, `tools/content/tables.py`|two more names in both lists, `prizes` behind `lamps` and `inspectors` behind `line`: one file, one owner (17)|
|Host `After`: parts, `job`, `knocked_out`, `drop`, `talk_first`; in work `why_not start finish over`|`scripts/after/after.gd`, `core/parts_host.gd`|objective in `start`, Mr. Hollis in `why_not` (13.2)|
|`AfterPart`: `own book num`; in work `beat` with its watch for standstill, `saves_here quit_word give_up`|`scripts/after/part.gd`|-|
|`GameState.after`, conditions `lamp:<id>`, `lamps>=n`, `busy_evening`; in work: flags that belong to the city, `gate:<name>`|`game_state.gd`|`After.clean()` (12), four more terms (13.4)|
|Night map, dark and lit, `LampCity`; in work the screen and its atlas|`ui2/map_night.png`, `map_lit.png`, `ui/lamp_city.gd`, `ui/lamp_menu.gd`, `ui2/lamps.png`|compare with 4|
|Hats on heads, `nico_hat`, `Actor.wear_hat(id)`|`core/actor.gd`, `tools/art2/chars/hats.py`|nine more hats, when he wears one, Biscuit (9)|
|In work: `lamps.gd`, `Pay`, `JobHud`|`scripts/after/`, `ui/job_hud.gd`|compare with 3, 7, 11|
|Result sheet, boards, prize counter, strings, night, bots|-|everything|

## 3. The Schedule of Lamps

### 3.1 Rules

- **Lighting.** `lamps.gd` looks through the dark lamps when a room is entered, when a job of the evening ends, and every 120 ticks while nobody talks, fights or is on a sheet. The first true condition writes `after.lamps[id] = n` (the how many-th it is), saves, then shows (4.6). Budget for one look at all hundred: 0.5 ms.
- **Before the list.** `lamp_list` is set by the story's scene with Eli (`ah_list`, in the diner, from `act4_welcomed` on). Until then nothing is written and nobody says lamp; call sheets show three small round marks per district, which fill. In that scene all true ones are written at once.
- **A lamp is worth 3 tickets**, also the old sixteen when the list is found (up to 48: the first hat is a present for work long done). The pier's twelve pay nothing. The 3 tickets for a first star in the Big Top's table are these same 3: `lamps.gd` pays them, once, nobody else.
- **The keeper signs.** Every lamp has a keeper and one sentence of theirs. That sentence is the reward one reads: it appears on the plate, and in the drawer whenever the lamp is touched again.
- **Changing keeper.** Lamp 2 only: from `sx_day` on "Arthur Day, in person" and "The glare is considerable." (`"later": {"sx_day": [..]}` in its entry). Birdie signed for a dead man; he signs for himself.
- **Letters.** Rows 77 to 88 are place holders: `story.json` brings `letters[n] = {place, at, name, keeper, says}` for the real door; the counts of a district and its string follow the data by themselves, no count is written down anywhere.
- **Big Top.** Keeper is the evening's guest, the sentence is his line `bye`; the text of stars b and c comes from `bigtop.json`.
- **Numbers stay.** The number is the line on Greyline's list, not the order in which they are lit. The last page reads: *Line 4, twelve lamps. Still drawing current. Location unknown.* Until the lift is found the map shows only that sentence for them.

### 3.2 The hundred

An id that stands alone is flag and lamp at once; otherwise the condition follows it. "Off" is the year in Greyline's list.

|No.|id = condition|Off|Place|On the map|Name|Keeper|Hint while dark|The keeper says|
|-|-|-|-|-|-|-|-|-|
|1|`pier_01`: `act4_done`|1979|Pier|116, 250|Top of Seagate Steps|Mr. Tuck|Burns since the night of the fair.|There is light, sir. Now there may be a queue.|
|2|`pier_02`: `act4_done`|1979|Pier|108, 238|The bench with the plate|Birdie Strand, for Arthur|Burns since the night of the fair.|He'd have complained about the glare.|
|3|`pier_03`: `act4_done`|1979|Pier|100, 250|The arch|Cousin Flip|Burns since the night of the fair.|I signed it upside down. It still counts.|
|4|`pier_04`: `act4_done`|1979|Pier|92, 238|The waffle stand|Whoever has the iron|Burns since the night of the fair.|There is a sign-up sheet. It has syrup on it.|
|5|`pier_05`: `act4_done`|1979|Pier|84, 250|Milk Bottle Alley|Cousin Gabby|Burns since the night of the fair.|Ladies and gentlemen! It goes ON! That's the act!|
|6|`pier_06`: `act4_done`|1979|Pier|76, 238|The High Striker|Little Ed|Burns since the night of the fair.|Didn't need the ladder.|
|7|`pier_07`: `act4_done`|1979|Pier|68, 250|Strand's Taffy Kitchen|Cousin Pepper|Burns since the night of the fair.|Somebody licked the bulb. I'm not saying who.|
|8|`pier_08`: `act4_done`|1979|Pier|60, 238|Harold's box|Harold|Burns since the night of the fair.|I SAW IT COMING.|
|9|`pier_09`: `act4_done`|1979|Pier|52, 250|The duck pond|Cousin Oops|Burns since the night of the fair.|I dropped the first two. This is the third.|
|10|`pier_10`: `act4_done`|1979|Pier|44, 238|The dodgems|Otto Kragg|Burns since the night of the fair.|Wired it myself. It'll outlive the cars.|
|11|`pier_11`: `act4_done`|1979|Pier|36, 250|The carousel|Birdie Strand|Burns since the night of the fair.|The horses look younger. I don't.|
|12|`pier_12`: `act4_done`|1979|Pier|28, 238|The last post before the sea|Nico and Tess|Burns since the night of the fair.|Two signatures. His is neater. Nobody mentions it.|
|13|`job_dog`: `quest:dog=done`|1980|Old Quarter|152, 188|The hydrant on Brickrow Lane|Mrs. Alvarez|Mrs. Alvarez on Brickrow Lane is missing a dog.|Biscuit signed too, mijo. With a foot.|
|14|`job_ladder`: `ladder_champion`|1980|Old Quarter|214, 172|Benny's front door|Coach Benny|Climb Benny's ladder to the top. Rec center, Brickrow Lane.|Leave it on. Somebody always comes late.|
|15|`job_diner`: `quest:diner4=done`|1980|Old Quarter|196, 214|The Lucky Spoon|Dot|Dot runs short of eggs, then of luck. Help her four times.|It was OFF? Hon, I thought that was my eyes.|
|16|`job_escort`: `quest:escort=done`|1981|Canal|302, 282|Hollis Books|Mr. Hollis|An old bookseller in the Canal Market is afraid of the walk home.|At last. I have been shelving by touch.|
|17|`job_runner`: `gear:bellwether_cap`|1981|Canal|318, 262|The parcel post, Market Gate|Teddy|Run three rush jobs for Teddy at Market Gate.|Extra! Extra! Lamp works! Nobody hurt!|
|18|`job_lightning`: `gear:lightning_jacket`|1981|Canal|352, 286|Fong's Noodles|Mr. Fong|Fifteen rush jobs for Teddy, eight of them gold.|Now people see the soup. That is good and bad.|
|19|`job_wall1`: `quest:paint1=done`|1983|Ironworks|470, 184|The wall on Bay 2|Hank|Kiki Moreno at Market Gate paints walls. The first is on the Foundry Floor.|Loud by day. Now it keeps the night shift up.|
|20|`job_wall2`: `quest:paint2=done`|1986|Neon|600, 228|The wall in Arcade Alley|Marv|Kiki's second wall is in Arcade Alley.|They stop to look. Then they buy fries. I love art.|
|21|`job_cup`: `quest:cup=done`|1986|Neon|638, 246|The ring in the alley|Big Mo|Win the Alley Cat Cup in Arcade Alley.|Champ! You're in the light now! Smile!|
|22|`job_wall4`: `quest:paint4=done`|1984|Underline|640, 392|The CLOSED bay|Kiki Moreno|Kiki's fourth wall is under the street, at Kessler Street.|Four walls, four lamps. I'm not crying. It's the paint.|
|23|`job_train`: `quest:train4=done`|1984|Underline|688, 396|Number 9's platform|Otis Bell|Otis Bell at Kessler Street wants to drive his train again.|She likes to see where she's going, son.|
|24|`job_wall3`: `quest:paint3=done`|1985|Floodgate|768, 296|The red boat, Dockside Gate|Gus Pereira|Kiki's third wall is down at the Dockside Gate.|You can see her from the water now. I went and checked.|
|25|`job_case`: `quest:case4=done`|1985|Floodgate|722, 308|The bench by the pump house|Officer Price|Officer Price has four old cases nobody wanted solved.|I signed my full name. First time in years I wanted to.|
|26|`job_velvet`: `quest:velvet4=done`|1987|Uptown|702, 160|The last brick house|Odette Vance|Odette Vance on Velvet Street has work for patient people.|It's late. So are you. Sit down, both of you.|
|27|`job_trolley`: `quest:trolley=done`|1987|Uptown|772, 128|The door marked DELIVERIES|Mags Doyle|Mags in the plaza kitchen has soup that has to walk.|Now I see what I'm cooking. That's not always a gift.|
|28|`job_harold`: `quest:harold4=done`|1979|Boardwalk|86, 218|The organ at the carousel|Walter Moss|Harold on the Midway knows of a man who wrote a waltz.|I have played in worse light, sir. For nineteen years.|
|29|`nc_old_quarter_1`|1980|Old Quarter|172, 230|The stoop of No. 12|The teen from No. 12|Answer a call from the Old Quarter.|Do I have to do anything? No? Great.|
|30|`nc_old_quarter_2`|1980|Old Quarter|238, 196|The Chain Lot gate|The kids from the lot|The Old Quarter has a trouble all its own. Answer that call, too.|We take turns. There is a list. The list is long.|
|31|`nc_old_quarter_3`|1980|Old Quarter|226, 246|Quinn Garage|Mara Quinn|Somebody in a silly hat keeps the Old Quarter awake. Send him home.|Eli wired it. I rewired it. Now it's lit.|
|32|`nc_canal_market_1`|1982|Canal|274, 296|Canal Walk, the long side|The canal jogger|Answer a call from the Canal Market.|Good. I kept meeting the same bench.|
|33|`nc_canal_market_2`|1982|Canal|376, 306|Sal's scale|Sal Bianchi|The Canal Market has a trouble all its own. Answer that call, too.|Honest light. You can see the eel now. Don't.|
|34|`nc_canal_market_3`|1982|Canal|346, 336|The end of Pier Square|Rhea and Lou Pike|Somebody in a silly hat keeps the Canal Market awake. Send him home.|It's mine. It's ours. It's OURS, Rhea. Fine.|
|35|`nc_ironworks_1`|1983|Ironworks|428, 222|The Yard Gate|The apprentice|Answer a call from the Ironworks.|They let me hold the ladder.|
|36|`nc_ironworks_2`|1983|Ironworks|508, 220|The canteen steps|The night shift|The Ironworks has a trouble all its own. Answer that call, too.|Four signatures and one gravy stain.|
|37|`nc_ironworks_3`|1983|Ironworks|444, 168|Switch House 4|The timer|Somebody in a silly hat keeps the Ironworks awake. Send him home.|It signed at 6:00. It will sign again at 6:00.|
|38|`nc_neon_mile_1`|1986|Neon|572, 258|Rosa's Pharmacy|Rosa|Answer a call from the Neon Mile.|Now I can read the prescriptions. No. I can't.|
|39|`nc_neon_mile_2`|1986|Neon|654, 284|Jett's rooftop|Jett|The Neon Mile has a trouble all its own. Answer that call, too.|They go home when it gets dark. So much for that.|
|40|`nc_neon_mile_3`|1986|Neon|606, 300|The steps of the Starlight|Pip and Lacey|Somebody in a silly hat keeps the Neon Mile awake. Send him home.|Best of nine who signs. It's four all.|
|41|`nc_underline_1`|1984|Underline|620, 352|The stairs at Kessler Street|The transit inspector|Answer a call from the Underline.|Lamp in order. I would like that noted.|
|42|`nc_underline_2`|1984|Underline|664, 404|Service Tunnel 3|The Moles|The Underline has a trouble all its own. Answer that call, too.|Too bright. We like it.|
|43|`nc_underline_3`|1984|Underline|726, 376|Top of the vault ladder|Ruth Kowal|Somebody in a silly hat keeps the Underline awake. Send him home.|I'm retired. I'll sign. I'm not dusting it.|
|44|`nc_floodgate_1`|1985|Floodgate|702, 326|Floodgate Bridge|The driver of the River Line|Answer a call from the Floodgate.|First time I stop there on purpose.|
|45|`nc_floodgate_2`|1985|Floodgate|762, 334|Pump Station Road|The pump house clerk|The Floodgate has a trouble all its own. Answer that call, too.|Signed, stamped, filed. In that order, for once.|
|46|`nc_floodgate_3`|1985|Floodgate|794, 318|The dockside crane|The tugboat crews|Somebody in a silly hat keeps the Floodgate awake. Send him home.|We steer by it. Please don't move it.|
|47|`nc_uptown_1`|1987|Uptown|726, 146|The stoops of Velvet Street|Mrs. Lind|Answer a call from Uptown.|Now I can see who is not saying hello.|
|48|`nc_uptown_2`|1987|Uptown|800, 120|The Hill Incline|Mr. Baptiste|Uptown has a trouble all its own. Answer that call, too.|Up, light. Down, light. I never asked for more.|
|49|`nc_uptown_3`|1987|Uptown|748, 110|The fountain on the plaza|Mr. Osei|Somebody in a silly hat keeps Uptown awake. Send him home.|Forty floors up there, and this is the light I like.|
|50|`nc_boardwalk_1`|1979|Boardwalk|126, 264|Under the Boards|Miss Hollis|Answer a call from the Boardwalk.|I collect shells. At my age one likes to see them.|
|51|`nc_boardwalk_2`|1979|Boardwalk|104, 268|The foot of the wheel|Eli Mercer|The Boardwalk has a trouble all its own. Answer that call, too.|They gave me a switch. Nobody should give me a switch.|
|52|`nc_boardwalk_3`|1979|Boardwalk|108, 222|The photo booth|Whoever is in it|Somebody in a silly hat keeps the Boardwalk awake. Send him home.|Four signatures. One of them is a kiss.|
|53|`bt_1a`|1979|Big Top|40, 372|Ticket flap, low lamp|Duke Brannigan|Win the first evening.||
|54|`bt_1b`|1979|Big Top|29, 372|Ticket flap, middle lamp|Duke Brannigan|The second star of the first evening.||
|55|`bt_1c`|1979|Big Top|18, 372|Ticket flap, high lamp|Duke Brannigan|The third star of the first evening.||
|56|`bt_2a`|1979|Big Top|42, 362|Water barrel, low lamp|Rhea and Lou Pike|Win the second evening.||
|57|`bt_2b`|1979|Big Top|32, 358|Water barrel, middle lamp|Rhea and Lou Pike|The second star of the second evening.||
|58|`bt_2c`|1979|Big Top|22, 353|Water barrel, high lamp|Rhea and Lou Pike|The third star of the second evening.||
|59|`bt_3a`|1979|Big Top|48, 355|King pole, low lamp|Otto Kragg|Win the third evening.||
|60|`bt_3b`|1979|Big Top|41, 346|King pole, middle lamp|Otto Kragg|The second star of the third evening.||
|61|`bt_3c`|1979|Big Top|35, 338|King pole, high lamp|Otto Kragg|The third star of the third evening.||
|62|`bt_4a`|1979|Big Top|57, 351|Trapeze platform, low lamp|Jett|Win the fourth evening.||
|63|`bt_4b`|1979|Big Top|55, 340|Trapeze platform, middle lamp|Jett|The second star of the fourth evening.||
|64|`bt_4c`|1979|Big Top|52, 329|Trapeze platform, high lamp|Jett|The third star of the fourth evening.||
|65|`bt_5a`|1979|Big Top|67, 351|Trapdoor, low lamp|Ruth Kowal|Win the fifth evening.||
|66|`bt_5b`|1979|Big Top|69, 340|Trapdoor, middle lamp|Ruth Kowal|The second star of the fifth evening.||
|67|`bt_5c`|1979|Big Top|72, 329|Trapdoor, high lamp|Ruth Kowal|The third star of the fifth evening.||
|68|`bt_6a`|1979|Big Top|76, 355|Red corner, low lamp|Mae Okafor|Win the sixth evening.||
|69|`bt_6b`|1979|Big Top|83, 346|Red corner, middle lamp|Mae Okafor|The second star of the sixth evening.||
|70|`bt_6c`|1979|Big Top|89, 338|Red corner, high lamp|Mae Okafor|The third star of the sixth evening.||
|71|`bt_7a`|1979|Big Top|82, 362|Bandstand, low lamp|Birdie Strand|Win the seventh evening.||
|72|`bt_7b`|1979|Big Top|92, 358|Bandstand, middle lamp|Birdie Strand|The second star of the seventh evening.||
|73|`bt_7c`|1979|Big Top|102, 353|Bandstand, high lamp|Birdie Strand|The third star of the seventh evening.||
|74|`bt_8a`|1979|Big Top|84, 372|Center ring, low lamp|The whole company|Win the eighth evening.||
|75|`bt_8b`|1979|Big Top|95, 372|Center ring, middle lamp|The whole company|The second star of the eighth evening.||
|76|`bt_8c`|1979|Big Top|106, 372|Center ring, high lamp|The whole company|The third star of the eighth evening.||
|77|`ah_letter_1`|1980|Old Quarter|180, 252|Door of letter 1|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|78|`ah_letter_2`|1980|Old Quarter|134, 226|Door of letter 2|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|79|`ah_letter_3`|1980|Old Quarter|256, 226|Door of letter 3|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|80|`ah_letter_4`|1982|Canal|290, 328|Door of letter 4|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|81|`ah_letter_5`|1982|Canal|396, 284|Door of letter 5|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|82|`ah_letter_6`|1983|Ironworks|500, 164|Door of letter 6|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|83|`ah_letter_7`|1983|Ironworks|404, 196|Door of letter 7|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|84|`ah_letter_8`|1986|Neon|566, 228|Door of letter 8|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|85|`ah_letter_9`|1985|Floodgate|742, 372|Door of letter 9|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|86|`ah_letter_10`|1987|Uptown|690, 126|Door of letter 10|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|87|`ah_letter_11`|1987|Uptown|808, 152|Door of letter 11|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|88|`ah_letter_12`|1979|Boardwalk|134, 250|Door of letter 12|Whoever gets the letter|Somebody behind this door has been waiting for mail since 1939.||
|89|`sx_salt_open`|1988|Line 4|520, 448|Salt Street|Wendell Boggs|The lift in the cargo vault goes deeper than the map.|I will carry it myself. I carry everything myself.|
|90|`sx_canal_open`|1988|Line 4|372, 448|Canal Low Level|Miss Reed|One station past Salt Street. Bring dry socks.|Green means it is on. Red means it is on and I am watching.|
|91|`sx_kettle_open`|1988|Line 4|216, 446|Kettle Street, lower level|Miss Enid Crisp|There is a station under Kettle Street. There always was.|It has been dusted. It will be dusted again at nine.|
|92|`sx_sea_open`|1988|Line 4|132, 416|Lamplight Pier, the platform|Arthur Day|Every evening at 6:15 somebody rings from the end of the line.|Lit at 6:15. On the dot.|
|93|`sx_day`|1988|Line 4|150, 428|The buffers at the end of the line|Otis Bell|The first train is forty-nine years behind. Bring it in.|Forty years I said to the sea. Now I can say it twice, son.|
|94|`sx_through`|1988|Line 4|320, 450|Signal 7, always green|The signal crew|Ride from the landing to the sea and send nothing up on the way.|He went by. He did not stop. We took our caps off.|
|95|`sx_lost5`|1988|Line 4|470, 450|The lost property window|Five who were found|Somebody is still down there. Bring five of them up.|We were not lost. We were waiting to be asked.|
|96|`sx_lost10`|1988|Line 4|560, 448|The stairs to the street|The last of the ten|Ten people went missing below. Bring up every one.|So that's a morning. I remember it longer.|
|97|`sx_asleep`|1988|Line 4|268, 450|The long bench|The night porters|Five people sleep on the benches. Let them, three times over.|Shh.|
|98|`sx_records`|1988|Line 4|421, 450|Telephone 4|Tess Navarro|Hear twelve different records in the tunnel. Ask her for another.|I was running out of songs with trains in them.|
|99|`sx_late15`|1988|Line 4|170, 438|The stationmaster's clock|Arthur Day|After Opening Day: make the stationmaster fifteen minutes late.|Fifteen minutes. I have written it down. In pencil.|
|100|`sx_depth6`|1988|Line 4|604, 442|Past the last station|Nobody|Do not get off at the last station.|There is nobody at this signal. It is signed anyway.|

### 3.3 Ten places

|Place|Label|Lamps|Its lamp|Color|Pin for the pad, tx|Bus stop|
|-|-|-|-|-|-|-|
|`old_quarter`|OLD QUARTER|9|plain bulbs|#ffd98a|196, 222|`oq_kettle`|
|`canal_market`|CANAL MARKET|8|red paper lanterns|#ff6a4a|330, 304|`cm_gate`|
|`ironworks`|IRONWORKS|6|caged work lamps|#ffb347|470, 196|`iy_gate`|
|`neon_mile`|NEON MILE|6|neon stars|#ff5ac0|612, 262|`nm_marquee`|
|`underline`|UNDERLINE|5|miners' lamps|#cfe6ff|664, 392|`fr_bridge`, then the ladder in `ul_vault`|
|`floodgate`|FLOODGATE|6|ship's lanterns|#9fe8d8|748, 322|`fr_bridge`|
|`uptown`|UPTOWN|7|milk-glass globes|#fff1dc|756, 134|`up_velvet`|
|`boardwalk`|BOARDWALK|17 (the pier's 12 and 5)|colored fair bulbs|#ffe28a #ff7a8a #8ad8ff #a8f08a|76, 238|`bw_steps`|
|`big_top`|BIG TOP|24, a fan of eight rays in the sea, one ray per evening|ring lamps|#ff7a7a|62, 352|`bw_steps`|
|`line_4`|LINE 4|12 on a dotted track from the Underline sign to the pier|signal lamps|#78ffb4|372, 448|`fr_bridge`|

A tap or the pad's stick chooses a place, never a single lamp: the place whose nearest lamp is closest to the finger, at most 60 tx away. The warehouse has no lamps and no calls (its gang never had a boss of its own to beat); on the map it stays dark until the hundredth burns. Then `LampCity` shows the lit picture from edge to edge.

### 3.4 Who sets the flags

|Flags|Set by|When|
|-|-|-|
|`nc_<district>_1`|calls|first call won there, odd calls count|
|`nc_<district>_2`|calls|a call of the kind only this district has|
|`nc_<district>_3`|calls|its man in the hat is sent home; the hat goes to the shelf (8.3). Heat begins only now|
|`bt_1a` to `bt_8c`|bigtop|a = evening won, b and c = its two other stars|
|`ah_letter_1` to `ah_letter_12`|story|the letter is in the right hand, before the first box of the scene|
|`sx_salt_open sx_canal_open sx_kettle_open sx_sea_open`|line|the station's guardian lets him through|
|`sx_day`|story|Opening Day is over|
|`sx_through`|line|from the landing to `sx_sea` in one service without sending up|
|`sx_lost5`, `sx_lost10`|line|five, ten of the lost people brought up (`line_ever.lost`)|
|`sx_asleep`|line|all five sleepers still asleep at the end of the stop, for the third time|
|`sx_records`|line|twelve different records heard (`line_ever.heard`)|
|`sx_late15`|line|Arthur 15 minutes late in the drill (`line_ever.late`)|
|`sx_depth6`|line|depth 6 in one service (`line_ever.depth`)|
|`lamp_list`|story|Eli's scene, before its first box|

Flags with the heads `nc_ bt_ sx_ ah_ lamp_ prize_` belong to the city: `GameState.set_flag` puts them into `after.flags`, `has_flag` looks there, New Game+ keeps them. Whoever writes `requires` for anything of these evenings therefore names the gate as well (`gate:line & sx_hatch`), or the hatch stands open on the first day of a new telling. What the story counts (`off 0 to 10`, `drum 0 to 8`) lies in its book, not in flags; conditions read it with `ah:key` and `ah:key>=n` (13.4).

|Gate|Condition|
|-|-|
|`gate:calls`|`nc_open & stage>=underline & !stage==tess_raid`|
|`gate:lamps`|`act4_done & lamp_list`|
|`gate:bigtop`|`act4_done & bt_open`|
|`gate:line`|`act4_done & sx_lift`|
|`gate:prizes`|`act4_done`|

## 4. The lamp map (`ui/lamp_menu.gd`, `class_name LampMenu extends Menu`)

### 4.1 Three shapes of one screen

|Screen|Map (`LampCity`)|Drawer|
|-|-|-|
|**wide** 640x360|(0, 0, 640, 347), slides up when the drawer is open so that the place's pin lies at y 150 or higher|at the bottom, 640x146, closed until a place is chosen|
|**tall**, height 440 and more (iPad 640x480, 640x447)|fits into 640 x (height - 146), centered: 617x334 or 556x301|at the bottom, 640x146, always open|
|**long**, width 740 and more (phone 779x360)|543x294 at the left, (0, 33)|at the right, 220 wide, full height, always open; lamp buttons four in a row|

- Over the map, top left (10, 8): plate 168x34, `28 OF 100` in Bungee 18, under it a hairline 148 u long that fills, with notches at 25, 50, 75.
- Top right (vs.x - 74, 8): BACK 64x44. That is the only other button on the map.
- Names of the places are written on the map, Barlow bold 9, dim; the chosen one cream, with a soft ring around its lamps.
- **Drawer, 640x146:**

|Part|Where in the drawer|What|
|-|-|-|
|name|(16, 8), Bungee 15|`CANAL MARKET`, behind it `3 OF 8`|
|lamps|(16, 38), buttons 48x48, 8 apart|one per lamp in the place's own shape, lit or dark, its number under it (size 8.5). Boardwalk: the pier's twelve are one button 104x48, each touch turns to the next of them. Big Top: eight buttons 54x48, one per evening, with three small lamps. Line 4: twelve of 46x48, 5 apart|
|text|(16, 94), 452 wide|line 1 size 11: `No. 33. Sal's scale. Off since 1982.` line 2 size 10: the hint, or `Signed: Sal Bianchi.` and his sentence in quotation marks|
|GO|(484, 94), 140x46, mustard|only for a dark lamp, table below|

|Dark lamp|Button|Does|
|-|-|-|
|old work|TAKE ME THERE|closes the menus; the bus to the stop of 3.3 ($2, free with the pass)|
|call|CALL BOARD|the board; one of its lines always comes from this district|
|Big Top|TO THE BIG TOP|`bw_bigtop`, or `bw_under` before the tent stands|
|letter in the bag|TAKE ME THERE|the stop of its district|
|letter not found, Line 4|TO THE LINE|`sx_landing`, or `fr_bridge` before the lift runs|

It opens on the place he is in; if that is complete, on the place where the fewest lamps are missing. The first dark lamp is chosen already: one touch on GO is enough.

### 4.2 Thumb, pad, keys

|Input|Map|Drawer|
|-|-|-|
|finger|nearest place; the empty sea closes the drawer (wide only)|lamp button: text; again on the same lamp: like GO|
|pad|stick or cross: nearest place in that direction; A goes down to the lamps; LB, RB next place|left, right; A = GO; B back up to the map|
|keys|arrows, Enter, Esc, Q and R as LB and RB (E confirms)|the same|

Back on the map closes. Nothing here asks a second time, nothing scrolls, no text is smaller than 8.5.

### 4.3 How it is drawn

- `LampCity` is one quad with a shader (night picture, lit picture, mask). The mask is written on the processor when lamps change, about 100 x 415 points: only when the screen opens and when a lamp is lit, never per frame.
- `LampDots`, one Control above it with one `_draw`: a hundred quads from one atlas `ui2/lamps.png` (720x144 tx, ten shapes, dark above, lit below, 24 u at density 3; on the map drawn 5 u large), the track of Line 4 and the ring. One texture, so one draw call; the names are a second one.
- The chosen lamp breathes: one extra sprite with a scale tween, so the hundred are not drawn again.
- Budget: six draw calls for the map, thirty for the drawer. The game behind it is paused as under every menu and not drawn (`world.room.visible = false` while the map covers it).

### 4.4 Ways in

|From|How|
|-|-|
|pause menu|a new row of two cards: THE HUNDRED LAMPS, `28 OF 100`, and CALL BOARD, `Three lines blinking` (6.3 says when it is gray)|
|city map|button LAMPS 96x40 in the head|
|call board and result sheet|button LAMPS in the foot; a touch on the row of a new lamp|
|by itself|at the end of Eli's scene, and when lamp 25, 50, 75 or 100 is lit: the map shows that lamp, counts, closes after 150 ticks or a touch. Then `After.on_event(room, "milestone_25")` (50, 75, 100): the story plays its scene there, or keeps it for his next visit|

### 4.5 The first time, and lamps since the last look

1. The map is black but for the sea. Text in the drawer: *Schedule of Lamps Discontinued, 1979 to 1988. One hundred.*
2. The pier's twelve light up from the arch to the sea, 8 ticks each, `lamp_on` a little higher every time.
3. The others that he has earned, in the order of their numbers, 20 ticks each, more than twelve share 240 ticks; the count runs along. At most 5.6 seconds; a touch finishes it at once.
4. The drawer opens on the Old Quarter.

Later, lamps lit since the last look (`after.lamps[id] > after.seen`) flicker on one after the other, 45 ticks each, when the map opens; six at most, the rest at once.

### 4.6 A lamp is lit: in the street, 170 ticks, no control taken

|Tick|What|
|-|-|
|0|`after.lamps[id]`, the 3 tickets, save. Only then anything is shown|
|0-60|a wave of light runs along the district's string over him, west to east, 4 ticks per lamp; at its end one more bay lights (5.2). `lamp_on`, once per bay on the screen|
|20-170|plate at the top center, 300x40, y 44: `LAMP 33: SAL'S SCALE` (Bungee 12), below `Signed: Sal Bianchi. 34 OF 100` (size 10)|
|170|the plate goes in 12 ticks|

- Several at once wait in line; three or more become one plate: `FOUR LAMPS. 37 OF 100`.
- During a job, a scene, a text box or a sheet it waits. If the job ends on a result sheet, the sheet has a row for it instead of the plate, and the wave runs when the sheet has closed.
- Where no string hangs (indoors, on the line) only the plate.

### 4.7 Texts (`short` in `lamps.json`)

|id|Text|
|-|-|
|`lamp title`|A HUNDRED LAMPS|
|`lamp count`|{n} OF 100|
|`lamp plate`|LAMP {n}: {name}|
|`lamp signed`|Signed: {by}. {n} OF 100|
|`lamp many`|{n} LAMPS. {all} OF 100|
|`lamp dark`|No. {n}. {name}. Off since {off}.|
|`lamp lit`|No. {n}. {name}. Signed: {by}.|
|`lamp first`|Schedule of Lamps Discontinued, 1979 to 1988. One hundred.|
|`lamp pick`|Tap a district.|
|`lamp tent`|Show ground, 24 lamps. The tent was never found.|
|`lamp line`|Line 4, twelve lamps. Still drawing current. Location unknown.|
|`lamp all`|All of them. Go home.|
|`lamp no parcel`|Not with a parcel under your arm.|
|`lamp no escort`|Walk Mr. Hollis home first.|
|`lamp no fight`|Finish this one first.|
|`lamp no now`|Not now.|

## 5. Strings of lights over the streets (`scripts/after/strings.gd`, `class_name LampStrings extends Node2D`)

### 5.1 One painted strip per district

`assets/lamps/str_<place>.webp`, 480x264 tx at density 3: 160x44 u of string dark above, the same lit below; painted by `tools/art2/ui/gen_strings.py`. Left and right end meet at the same height, the wire sags 12 u. About 35 KB each.

|Place|On 160 u hang|
|-|-|
|Old Quarter|9 plain bulbs in tin sockets|
|Canal Market|4 red paper lanterns, 14x16 u, one with a mended tear|
|Ironworks|4 work lamps in wire cages, a chain instead of a wire|
|Neon Mile|3 neon stars, 18 u, pink, blue, yellow; dark they are bent gray glass|
|Underline|5 miners' lamps on a cable with clamps|
|Floodgate|3 ship's lanterns, brass, they swing a little (1.5 u, 4 s)|
|Uptown|4 milk-glass globes, a crescent etched out of each|
|Boardwalk|12 fair bulbs in four colors|

### 5.2 How it hangs

- A street of width w has `floor(w / 160)` bays (Kettle Street 10, Canal Walk 12, Big Mo's Alley 4), the rest is split between both ends. Wire at y 30, lowest lamp at y 60: above every shop sign (they begin at y 62), below the roofs. Behind people and props: z -14, parallax 1.
- **Lit bays = ceil(bays x lit lamps / lamps of the place).** One lamp is one lit bay at least, all lamps are the whole street. Light begins at the west end (the light in this city comes from the sea), on the pier at the arch.
- The string of the Underline counts its own 5 and Line 4's 12; that of the Boardwalk its 5 and the Big Top's 24. The pier's own twelve have painted bulbs already (Act IV); there the new string hangs at y 40 over the Midway and Wheel Pier, at y 22 over the carousel.
- Dark strings hang from `lamp_list` on. Before that, nothing. In New Game+ everything hangs as it was, from the first minute.
- Exceptions stand in `lamps.json`, `strings.rooms`: `"nm_rooftops": {"y": 44}`, `"ul_station": {"y": 24}`, `"ul_tunnel": {"y": 24}`, `"ul_vault": {"y": 24}`, `"up_incline": {"skip": [0, 1]}`. Each of the 23 streets is looked at once with `tools/shots.sh` before the strip counts as done.

### 5.3 Light on the ground

Under every lit bay lies one flat glow in the string's color: (middle of the bay, y 222), 62x16 u, the ground kind, so `light_at` brightens whoever walks through it. That is what a phone sees: its picture begins at y 120, the string itself is above the edge and is not drawn there.

|Picture of the street|Lamps|Glow on the ground|
|-|-|-|
|bright day (Canal Market)|0.35|0.10|
|dusk (Old Quarter, Ironworks, Greyline Plaza)|0.60|0.22|
|rain (Floodgate)|0.80|0.30|
|evening and night (Velvet Street, Neon Mile, Boardwalk)|1.00|0.30|
|underground|0.90|0.34|
|any street during a call (6)|1.00|0.42|

Cost: one MultiMesh for the strips and one for the glows, two draw calls, half a megabyte of picture memory, 0.3 MB in `index.pck` for all eight.

## 6. The night of the calls (`scripts/after/night.gd`)

A call plays between midnight and three. The streets are painted by day and at dusk, so night falls over them as in `Story._night`, only better: **it gets lighter with every lamp the player has lit.** In a dark district he fights in the cone of one streetlight and hears them before he sees them; the same street with its nine lamps is warm from end to end. No text says so.

```
Night.fall(room, share)          share = lit lamps / lamps of the district, 0 to 1
  room.modulate   = lerp(cold, warm, share)                    cold (0.55, 0.70, 1.25), warm (0.80, 0.84, 1.10)
  vis.set_darkness(lerp(from, to, share), 0.01)                the level is the light that is left; 1 = day
  vis.add_follow_light(player, 110, NIGHT_WARM, 0.34 - 0.20 * share, Vector2(40, -8), true)
  every glow of the room.json x 1.5; every lamp_post, window and sign of it burns
  strings and their glows at full strength
Night.lift(room)                 puts everything back; called while the screen is black
```

|District|from|to|Colder and warmer than above|
|-|-|-|-|
|Canal Market|0.46|0.74|the sun must go: cold (0.48, 0.62, 1.22)|
|Old Quarter, Ironworks|0.52|0.80|-|
|Floodgate|0.54|0.80|the rain stays|
|Uptown|0.54|0.82|Plaza in its mood `late`|
|Underline|0.60|0.86|`modulate` stays white|
|Neon Mile|0.72|0.92|`modulate` only a third of the way|
|Boardwalk|0.78|0.94|mood `open`, `modulate` white|

Fighters stay readable at 0.46: every tell (`!`, the red glint) is drawn in `glow_front`, which no darkness touches, and foes carry a rim of 0.25 in the string's color. **Blackout** calls: strings out, level 0.30; each of the three breakers brings back a third of the string and 0.12.

## 7. Pay (`scripts/after/pay.gd`, `class_name Pay`, only static functions)

### 7.1 Formulas

```
xp(minutes, heat, grade)      = int(xp_needed(level) * 0.05 * minutes * (1 + 0.15 * heat) * grade)
cash(minutes, heat, grade)    = int(15 * minutes * (1 + level / 20) * (1 + 0.15 * heat) * grade)
tickets(minutes, heat, grade) = max(1, round(minutes * (1 + 0.10 * heat) * grade))
at level 30                     no XP; tickets + ceil(minutes / 2) instead
grade                           1.0 done, 1.2 clean (the job says what clean is), 0.6 done with a loss (shutter down, half the parcel)
foes(floor_tier, heat)        = t = max(2 + (level - 6) / 4, tier of the place) + heat;  tier = clamp(t, 1, 8);  over = max(0, t - 8)
                                over: health x (1 + 0.12 * over), power x (1 + 0.06 * over)
```

|Counts as|Minutes|
|-|-|
|odd call without a fight|1|
|call|3; chase and walk home 3.5; lieutenant 4|
|evening 1 to 7, evening 8|6, 8|
|open ring, per bout won|1|
|Line 4: a stop that is not a rest, a station|1 each; what the bag multiplies on top is the line's own rule (THROUGH)|

The Big Top's table ($90 x (1 + level / 20), 6 tickets) and the line's coin (2 % and $(5 + level / 2), two coins a minute) are these formulas in other words; they stay as their files have them. Calls take $15 a minute like the others, not 12. **At level 30 everybody pays tickets as above**, and nobody pays money for XP: cash has nothing left to buy by then, hats do.

Extras of the calls (bells, calls in a row, hot line, sign-off after nine calls) are factors on `grade` or a second `Pay.give`. They are not in 7.4: who plays well is faster than that table.

### 7.2 What it comes to (heat 0, everything won; "foes" = what the fighters pay by themselves)

|Level|Bar|Foe tier|Call, 3 min, 7 foes|Evening, 6 min, 9 foes|Whole line, 16 min, 30 foes|Courier, 4 streets, gold|Benny's ladder, all of it|
|-|-|-|-|-|-|-|-|
|8|925|2|138 + 130 XP, $63 + 48, 3 t|277 + 168, $126 + 61, 6 t|592 + 560, $336 + 206, 16 t|138, $65|675 + 591, $450|
|12|1,682|3|252 + 187, $72 + 64|504 + 241, $144 + 82|1,076 + 804, $384 + 275|252, $75|675 + 976, $450|
|18|3,074|5|461 + 310, $86 + 102|922 + 398, $171 + 132|1,967 + 1,329, $456 + 440|461, $89|675 + 1,182, $450|
|24|4,723|6|708 + 375, $99 + 121|1,416 + 482, $198 + 156|3,022 + 1,609, $528 + 522|708, $103|675 + 1,182, $450|
|30|-|8|$112 + 166, 5 t|$225 + 214, 9 t|$600 + 715, 24 t|$117|$450|

Per minute of play the three loops give 7 to 8 % of a bar at level 18; the courier gives about 5 (he walks home unpaid), the ladder 10 at level 18, 16 at level 12 and 5 at level 30, because it pays a fixed sum. The ladder stays as it is: early it is the best place, later it is not.

### 7.3 Rules around it

- XP for a job is given once, on the sheet, by `Pay.give()`, never in between; fighters pay as they fall, as everywhere. A level gained during the job shows its card when the sheet has closed.
- Won again pays the same. There is no limit per day.
- Fighters in the loops drop no weapons that stay and no food (`drops: []`), except where the job lays them out.
- The street patrols do not appear while a job runs, so nobody earns twice on the way.

### 7.4 How long it takes (calculated from these numbers with 45 s of sheet and board per call and one call in eight lost; not played)

|From, to|How|Hours|
|-|-|-|
|level 18 to 30|only calls, heat 0, 1, 2, 3|3.6, 3.1, 2.8, 2.5 (58, 50, 44, 40 calls)|
|level 18 to 30|only evenings, only the line|4.0, 4.0|
|level 12 to 18|only calls, heat 0 to 2|1.7 to 1.2|
|28 to 100 lamps|36 calls (2.3), 20 evenings (2.3), 11 services (2.4), 12 letters (0.7), scenes (0.6)|8.3|
|level 30 on that way||after 3.8, about lamp 65|

So a finished game gets about eight hours more by this calculation. The bots check it (16.2), a person has to confirm it.

## 8. Tickets and prizes

### 8.1 The counter

A hat tree, 30x64 u, stands on the Midway at (812, 224) in front of the closed curtain of the arm-wrestling booth (ARMS. RESTING.), from `gate:prizes` on. Prop `look_spot`, `talk: "prizes"`, label `Prizes`. Its sign: **PRIZES. PAY THE WALRUS.** Harold sits 118 u further west and answers in a voice from his box (930, 170). Tickets are counted, not carried: from the first call on (Act II) they lie in `after.purse`; before the pier is open the sheet says "The fair keeps them for you."

```json
"prize_first": [["harold","neutral","THE HATS ARE OVER THERE. THE TICKETS GO IN HERE."],
  ["harold","neutral","I CANNOT LEAVE THE BOX. I AM ALSO THE BOX."],
  ["nico","neutral","So who hands me the hat?"], ["harold","neutral","YOU HAVE ARMS."]],
"prize_none": [["harold","neutral","ZERO TICKETS. IT LOOKS THE SAME FROM BOTH SIDES."]],
"prize_all": [["harold","happy","THE TREE IS BARE. YOU ARE THE TREE NOW."]]
```

### 8.2 The twenty-four

|id|Name|Tickets|Look, or what it does|Harold|
|-|-|-|-|-|
|`colander`|Colander|8|white enamel, upside down, a tuft of hair through three holes|FOR PASTA AND FOR THOUGHTS.|
|`paper`|Service hat|10|folded paper, white with a red stripe, LUCKY SPOON|YOU STILL PAY FOR PIE.|
|`popcorn`|Popcorn bucket|12|red and white stripes, two kernels stuck to the rim|EMPTY. I CHECKED.|
|`bobble`|Bobble hat|12|knitted, orange, one cream stripe, a pompom|MRS. ALVAREZ MADE IT. IT BEGAN AS A SOCK.|
|`cone`|Traffic cone|14|stands already|YOU ARE NOW ROADWORKS.|
|`propeller`|Propeller cap|16|stands already|IT DOES NOT FLY. PEOPLE ALWAYS ASK.|
|`boater`|Straw boater|18|the Strands' own, red band|1928. A GOOD YEAR FOR STRAW.|
|`miner`|Miner's helmet|24|yellow, lamp in front; glows 40 u ahead of him in the dark|THE LAMP WORKS. IT IS NOT ON THE LIST.|
|`motorman`|Motorman's cap|24|navy, patent peak, brass 4|OTIS SAYS IT HAS TO SIT STRAIGHT.|
|`lampshade`|Lampshade|30|pleated, mustard, fringe|NUMBER 101.|
|`walrus`|Walrus|40|gray plush head, tusks over his brow|FINALLY. A GOOD LOOKING HAT.|
|`tophat`|Top hat|50|stands already|THE RABBIT IS EXTRA.|
|`crown`|Crown|120|stands already|HEAVY. THEY ALL SAY THAT.|
|`string`|Elastic string|15|Biscuit may wear whatever Nico does not|NOW THE DOG CAN TOO.|
|`rec_marquee`|Marquee Nights|12|record: `neon_mile`|LOUD ON BOTH SIDES.|
|`rec_tide`|Low Tide|12|record: `canal_market`|IT GOES OUT. THEN YOU TURN IT OVER.|
|`rec_rail`|Third Rail|12|record: `underline`|DO NOT TOUCH THE MIDDLE.|
|`rec_ladies`|Both Ladies|12|record: `fair`|THE HORSES KNOW THE WORDS.|
|`rec_morning`|Bellwether, Morning|12|record: `title`|I HAVE NEVER SEEN ONE. I FACE WEST.|
|`rec_floors`|Thirty-One Floors|12|record: `crane`|IT GOES UP. THEN IT STOPS.|
|`rec_waltz`|Walk Me West, for piano|25|record: `walk_me_west_piano`|I WOULD. BRING A HAND TRUCK.|
|`pass`|Night Bus Pass|40|the bus costs nothing, also from the lamp map|THE DRIVER KNOWS YOU. HE HAS QUESTIONS.|
|`thermos`|Thermos|50|after every wave of a call, every bout and every stop 15 % of his health comes back, on top of whatever else heals|COFFEE. NOT MINE. I HAVE TUSKS.|
|`pocket`|Extra pocket|60|seven places in the bag instead of six|ONE MORE. DO NOT PUT A FISH IN IT.|

Together 640. Earned on the way to a hundred lamps, by the numbers of 7: 48 for the sixteen old ones, 216 for new lamps, about 450 for jobs, 90 of these because level 30 pays in tickets. So the last prize is bought shortly before the last lamp, and the crown is something to save up for. The loud one on a street wears `bobble`, `boater` or `propeller` (`1_calls.md`): the same pictures. Hats have no numbers on them. The three useful things change comfort, not damage.

**Records.** The reel machine beside the booth in `int_records` (look spot (284, 224), `talk: "reels"`, label `Street music`) offers the owned ones and `Whatever the street plays`. The choice (`after.wear.song`) replaces the piece of a street in `play_room_music` whenever nobody else wants music: no job, no scene, no boss, no `music_if` that is true, outdoors only.

### 8.3 Won, not sold

|Hats|Given by|
|-|-|
|the eight of the men in the hats|`nc_<district>_3` (picture: `calls.json`, `lieutenants.<district>.hat`)|
|the eight guests'|all three stars of their evening (`bigtop.json`, `evenings[n].hat`)|
|the inspector's cap `inspector`|`sx_day`|

They hang on the same tree behind the thirteen, in the tab HATS, as gray outlines with the name of their owner until they are won. Thirty hats in all.

### 8.4 The screen (`ui/prize_menu.gd`)

|Part|At 640x360|
|-|-|
|tabs HATS, RECORDS, USEFUL|(12, 8), 120x44 each; LB, RB|
|tickets|right (vs.x - 150, 8), 138x44, Bungee 16|
|cards|(12, 58), four in a row, 112x56, 6 apart; HATS has two pages of 16 (page buttons 44x44 under the cards), the others one|
|on a card|picture at 1.5 at the left, beside it name (9) and price, or OWNED, or WORN|
|the mirror|(490, 58), 138 wide: Nico at 2.5 with the hat he touches, in `idle`; Biscuit beside him once the string is his; under it Harold's words (10)|
|button|(490, 296), 138x52: BUY, 14 TICKETS. WEAR. TAKE OFF. FOR BISCUIT. PLAY|
|BACK|(12, 308), 96x44|

One touch on a card shows it in the mirror, the button buys it, and he has it on. No question in between; hats can be had back for nothing because nothing was lost: a prize never disappears. The same screen without prices opens from Status & Bag, section Gear, card `Hat`.

## 9. Hats on heads

- What stands: `Actor.wear_hat(id)`, pictures in `assets/sprites/hats`, tilt in every sheet, `nico_hat` with his hair pressed flat. Tried on twelve poses from `idle` to `knockdown` with four hats: they sit in all of them. The tilt is what does it: it runs from -90 to +40 degrees, and lying on his back a mere point would put the hat on his forehead.
- **Nine more kinds.** From kinds that exist, only a color: `boater`, `miner` (lamphat), `motorman` (police), `bobble` (beanie_pom). To be drawn in `wear_prizes.py`: `colander`, `paper`, `popcorn`, `walrus`, `lampshade`. No wider than 30 u, no higher than 22 above the brim: a hat is always inside the picture.
- **When he wears it.** On streets, in fights, on the line, in the ring. When a scene takes the control (`room.cutscene`) he takes it off with a soft `cloth`, and puts it on again afterwards: whoever has something to tell him gets his face, and no scene of the story has to know about cones. In pair pictures (hug, dance) there is no hat.
- **Biscuit** has head points without tilt: `wear_hat(id, 0.62)` with an elastic string drawn under the chin. New second argument: the scale.
- **Foes and guests** get `opts.hat` in `spawn_enemy` (one line beside `sprite`). Without a new sheet it looks right on: all Chain Dogs and Neon Saints with tall hats (they cover the hair), `grays_flanker`, `desk_thrower`, `strands_flanker`, `strands_weapon`, Duke, Jett, Mae, Birdie, Benny, Walter. The others have a hat painted into their sheet; there only hats that swallow it work (cone, bucket, lampshade, top hat, colander). `rhea`, `kowal`, `otto` likewise. Never on `georgina`, `tess_fair`, `twins`, `ball`: their sheets have no tilt. Tess wears none: that hair does not go under anything.

## 10. Sheets and boards: one look

### 10.1 Rules for all of them

|Thing|u|px at 1280x720|Points on an iPad|
|-|-|-|-|
|main button|190x50|380x100|304x80|
|quiet button, page button|96x44, 44x44|192x88, 88x88|154x70, 70x70|
|card of a call|196x214|392x428|314x342|
|lamp button|48x48|96x96|77x77|
|smallest text, normal text, title|8.5, 10 to 11, 16|17, 20 to 22, 32|14, 16 to 18, 26|

- Everything is a `SheetKit.Card`: whole surface to touch, mustard frame when chosen, LINE frame otherwise. No list scrolls up and down; what does not fit has pages.
- The first touch while something still fills or counts only finishes it. Buttons answer 250 ms after that (`ARM_MS`, as in the shop), so that a thumb that was still punching chooses nothing.
- **Mustard left, quiet right.** The right thumb has just been punching; if it comes down once too often it lands on the button that changes nothing.
- Pad and keys: the mustard button is chosen from the start; A or Enter takes it, stick and arrows move, B or Esc is always the quiet button. No sheet closes by itself except the map at a milestone.
- **Back never loses anything**: on a board it closes the board, on a result it is STAY HERE, on a poster it goes back to the row.
- Colors and fonts from `UIKit` and `SheetKit`; the district's color (3.3) only as a band 4 u high at the upper edge of a card.

### 10.2 The result sheet (`ui/result_sheet.gd`, `class_name ResultSheet extends Menu`)

```gdscript
var answer: String = await ResultSheet.ask(world, {
	"title": "SAL'S STALL", "sub": "CALL 12", "mark": "CLEAN",        # CLEAN, HALF, or nothing
	"xp": [461, 310],                    # job, fighters. finish() pays the first and adds "from" (level and XP before) and "lamps"
	"cash": 86, "tickets": 3, "third": ["HEAT", "3"],                 # or ["BRAVOS", "2"], ["BAG", "8 COINS"]
	"rows": [["Time", "2:41"], ["Best heat", "4"]],                   # at most three
	"marks": [["HANDLED", true], ["BEFORE THE RECORD ENDED", true], ["NOTHING BROKEN", false]],      # bells, stars; at most three
	"lamps": ["nc_canal_market_1"], "quote": ["sal", "Honest work. I weighed it."],
	"go": ["NEXT CALL", "next", card], "stay": ["STAY HERE", "stay"],  # card (10.3) = the button shows what is next
	"more": ["OTHER LINES (2)", "board"]})                             # a strip above the quiet button, or nothing
```

|Part|Where, sheet 420x304 in the middle of the screen|Ticks|
|-|-|-|
|title, below it `sub`; `mark` as a slanted chip at the right|(16, 10), 16 and 9|0|
|marks: three bells or stars, a few words under each|(16, 40), 124x34 each|0 to 60, one every 20, `desk_bell`|
|XP bar, `LV 18` before it, `LV 19` behind it|(56, 82), 308x14|20 to 110: fills with a rising tick, at a new level it stops 40 ticks, flashes, `level_up`, runs on|
|`+461 the call   +310 the fight`|(56, 99), 9|with the bar|
|three fields: cash, tickets, third|(16, 116), 124x30, 8 apart|90 to 130, count up|
|rows, 16 each, three at most. With a new lamp one row, and below it the lamp in its color, 28 high, touch opens the map; without a lamp the quote has that place|(16, 152) to y 200|130|
|strip `more`, above the quiet button|(214, 206), 190x30|from the start|
|mustard button left, quiet button right|(16, 242) and (214, 242), 190x50; with a card the left one begins at y 206 and is 86 high|from the start|

At level 30 the bar is full and carries the tickets instead: `+2 TICKETS INSTEAD OF XP`. After a defeat there is no bar when nothing was earned.

|Loop|Title when lost|Mustard|Quiet|
|-|-|-|-|
|call|-|NEXT CALL with its card|STAY HERE|
|call lost|THE LINE WENT DEAD|TRY AGAIN|STAY HERE|
|evening|-|NEXT EVENING, after the eighth OPEN RING|STAY HERE|
|evening lost|NOT TONIGHT|AGAIN|CALL IT A NIGHT|
|service over, sent up or knocked out|FOUND PROPERTY|ANOTHER SERVICE|THAT'S IT|

At a station the choice is a board of three cards (10.3): SEND IT UP AND RIDE ON, RIDE ON, GO HOME.

### 10.3 Boards (`ui/card_board.gd`, `class_name CardBoard extends Menu`)

`await CardBoard.ask(world, {title, sub, cards, card = Vector2(196, 214), foot, focus})` returns the id of the card or `""`. It lays the cards in one row, centered; if they are wider than the screen the row is swiped sideways and snaps (posters of the Big Top: 132x196, four in the picture). A card is
`{id, head, band, art, text, marks: [true, false, false], pay: [xp in %, cash, tickets], min, state: open | locked | done, note}`.

**The call board**, three cards of 196x214 (which calls and in which roles: `1_calls.md` 3):

|On the card|Where|
|-|-|
|district in its color; right of it its three marks (from `lamp_list` on: its three lamps, the one this call can light blinks)|(12, 10), 12|
|sign of the kind 32x32 and its name, CLEAR THE CORNER|(12, 34), 12 bold|
|headline, the caller's first sentence, at most 60 letters, two rows|(12, 74), 10.5|
|the word about the crew|(12, 112), 9.5, dim|
|a piece of the XP bar as long as what it fills, `$86`, `3` with the ticket|(12, 150), 172 wide|
|flames for the heat of this district, `HEAT 3, BEST 4`|(12, 184), 9.5|

On a tall screen the cards are 250 high, the rest stays. Foot, 44 high: BACK; in the middle the clock of the show, `12:40`, with nine small bulbs; LAMPS 28. A hot line has a red band, a line without words only three dots. Ways in: the booth in `int_records` (look spot (235, 224), `talk: "switchboard"`, label `The board`); during the stage `underline` Tess on her roof; pause menu; city map; lamp map; OTHER LINES. When nobody calls, the board shows one line instead of cards (`1_calls.md` 2). Every other door asks `After.why_not()` and shows the sentence it returns as a toast.

### 10.4 Pause in the middle of a job

`Save Game`, the city map and both new cards are gray ("After this one."). `Quit to Title` stays. Above it a red button (`quit_word()` of the part names it, `give_up()` does it), asked once by `ConfirmMenu`: call `HANG UP` (counts as lost), Big Top `LEAVE THE RING`, line `LEAVE THE LINE` (as knocked out). Losing the focus of the window or the pad opens the pause menu as everywhere.

## 11. On the screen while playing (`ui/job_hud.gd`, `class_name JobHud`, reached as `hud.job`)

|Slot|Where|Looks|For|
|-|-|-|-|
|`strip(label, value, color, marks, text)`, `strip()` = off|top center, y 44 to 58: label 8.5 in caps, below a slanted bar 220x8|the old bar of the clock's family|applause, shutter, paint, the escorted one's nerves, breakers|
|`slip(text, icon)`, `slip()` = off|under the health plate, (6, 60), chip up to 170x16|`BAG 8 x1.25`, `HEAT 3`, `ROUND 7`|bag, heat, open ring|
|`board3(rows)`, `[]` = off|right, (vs.x - 176, 34), 170x46: three rows `6:15  MIND THE DOORS`, the next one in mustard|white letters on black, a flap turns in 8 ticks|Arthur's timetable, the drill|
|`lamp_plate(title, sub, lamp)`|top center, y 44, 300x40|the enamel plate of a street|4.6|
|clock and second line|as now, `hud.set_timer(text, sub)`|-|what is left to do; the record of a call with a small disc, `1:12`|

- The FPS line moves from (8, 58) to (8, 78). Toasts begin at y 66 while a strip or a plate is up. `strip`, `stamps` and `bulbs` use the same place and never meet: stamps and bulbs belong to Act IV. `board3` takes the place of the objective, which hides while a job runs.
- **iPad (4:3, buttons under the picture):** nothing lies near a thumb; all slots are over the picture as on 16:9.
- **Phone:** the picture is cut at the top, the slots are over sky and roofs; same places.
- **Buttons in the picture** (setting): PAUSE and BAG sit at the top right, `board3` therefore at vs.x - 260; the slots at the left and in the middle do not change. The boss bar keeps the bottom center alone.
- Only the job that put a slot up takes it down; `After.finish`, `over` and `drop` clear all of them (`hud.job.clear()`).

## 12. Saves

### 12.1 What `GameState.after` holds

```json
"after": {
 "v": 1,
 "lamps": {"pier_01": 1, "job_dog": 13, "nc_old_quarter_1": 26}, "seen": 26,
 "flags": {"lamp_list": true, "nc_old_quarter_1": true, "bt_1a": true, "sx_lift": true, "ah_letter_3": true},
 "purse": {"tickets": 14, "ever": 61},
 "prizes": {"cone": 1, "rec_rail": 1, "pass": 1, "inspector": 1},
 "wear": {"nico": "cone", "biscuit": "", "song": "rec_rail"},
 "calls":  {"won": 12, "show": 4, "row": 2, "heat": {"canal_market": 3}, "best": {"canal_market": 4}, "bells": {"nc_cm_anchor": 3}},
 "bigtop": {"evening": 3, "open_best": 7, "bravos": 9},
 "line":   {"on": true, "step": "doors", "bag": {"coins": 5.0, "xp": 305, "cash": 70, "tickets": 3}},
 "line_ever": {"services": 7, "lost": 3, "late": 4, "depth": 1, "heard": ["insomnia"], "gangs": ["dogs", "rats"]},
 "story":  {"list": 1, "off": 5, "drum": 2, "arthur": 1}}
```

- `lamps` holds lamps and nothing else, because `lamps>=n` counts its entries. Each piece writes only into its own book (`book()`); `purse`, `prizes`, `wear` belong to `prizes.gd`, `flags` to `set_flag`.
- `After.clean(d)` is called by `GameState.from_dict`: unknown lamps, prizes and flags with a wrong head go, numbers are clamped (tickets 0 to 9999, heat 0 to 10), a broken book becomes an empty one. It runs without the files of `later4.pck`.
- Whole size at 100 lamps about 6 KB of the 256 KB a slot may have. `SAVE_VERSION` stays 2: an older game ignores the entry, this one reads a save without it as empty.
- The card of a slot (`slot_info`) shows `28 LAMPS` behind the level as soon as there is one after `lamp_list`.

### 12.2 Old saves, New Game+

|Save|What happens|
|-|-|
|1.3 to 1.8, any stage|`after` is empty. The calls open at their stage, or at once if it is past|
|finished, 1.8|the next visit to the diner begins Eli's scene; then 12 to 28 lamps light at once, with 3 tickets for each old job|
|finished, then New Game+ begun before 1.9|old jobs count again when they are done again|
|New Game+ from 1.9 on|lamps, strings, tickets, hats, stars, letters, records of the tunnel, best heat, open ring stay. Doors open at the same places in the story as the first time (gates, 3.4), and are then as he left them. Hat on from the first street|

In New Game+ the foes of the loops get the cycle's extra like all others (`ng_mult`), and the pay `ng_mult("reward")`.

### 12.3 Closing the browser, going down

|Loop|Saved when|Browser closed in the middle|Knocked out|
|-|-|-|-|
|Call|at the stop of its street, as in any room; before the sheet|he wakes at the stop of that street, the call is back on the board as the first card, nothing lost|no menu: at the stop, full health; sheet THE LINE WENT DEAD; the heat of the district falls by 2; a third of the XP if half was done|
|Evening|at the curtain; every star the moment it is won|in front of the tent; stars stay|the ring's own way: AGAIN or CALL IT A NIGHT, half pay for bouts won|
|Service|at every hand of doors, at stations|the same hand of doors, same bag and health|the landing; half of the bag is paid, the rest is gone|
|Sheet open|before it opens|all paid, no sheet|-|
|Letter, scene|its flag before the first box|scene does not repeat, the lamp burns|-|

None of these counts as a knockout in `stats.deaths`, none costs cash, none shows the defeat menu (`After.knocked_out`, stands). `world.autosave()` does nothing while a job runs unless the job says so: `if After.job != null and not After.job.saves_here(): return` (calls: at the stop of the street; Big Top: never in the ring; line: at doors and stations).

## 13. Modules

### 13.1 Files

|File|Size, lines|Public|Used by|
|-|-|-|-|
|`scripts/after/after.gd` (stands, grows)|+90|`why_not start finish over`|everybody|
|`scripts/after/part.gd` (stands, grows)|+110|`beat clear_foes saves_here quit_word give_up knocked_out dropped`|all parts|
|`scripts/after/lamps.gd` part, reached as `After.lamps`|230|`look count of burns number signed told untold way open_map`|host, sheet, menus|
|`scripts/after/prizes.gd` part, `After.prizes`|190|`use_prizes use_reels buy wear has give_hat song`|host, world, bus, menus|
|`scripts/after/strings.gd`, `class_name LampStrings`|170|`hang wave set_share`|lamps, night|
|`scripts/after/night.gd`, `class_name Night`|100|`fall lift blackout breaker`|calls|
|`scripts/after/pay.gd`, `class_name Pay`|80|`xp cash tickets foes give have add_tickets spend_tickets`|all loops|
|`calls.gd bigtop.gd line.gd story.gd` parts and their helpers `call_*.gd bt_*.gd sx_*.gd ah_*.gd`|their designers|`talk_ use_ clear_ intro_ beaten_ errand_ enter leave knocked_out dropped saves_here milestone_25`|host|
|`ui/lamp_menu.gd lamp_dots.gd result_sheet.gd card_board.gd prize_menu.gd`|380, 90, 260, 280, 300|`ask` or `push_menu`|parts, pause, map|

`After.PARTS = ["lamps", "prizes", "calls", "bigtop", "line", "story"]`; `inspectors.json` belongs to the part `line`.

### 13.2 A job from the first to the last tick

```gdscript
func why_not() -> String                     # "" = go ahead, else the sentence for the toast
func start(part: AfterPart) -> bool          # home = {room, x}; saves; job = part. True at once when the part goes straight on
func finish(part, res: Dictionary, on := ["next"]) -> String
	# 1 slots and clock off   2 Pay.give   3 lamps.look   4 save   5 ResultSheet.ask   6 lamps.told: the wave of lights
	# 7 over(part), unless the answer is in `on`. Returns the word of the button: "next", "stay", "board"
func over(part: AfterPart) -> void           # the street belongs to itself again; from here on the part leaves the room alone
```

`start` also hides the objective, `over` brings it back. `Story._spawn_followers` returns at once while `GameState.busy_evening` (one new line): no dog and no ally of the story in a call's street, in the next room they are there again. With Mr. Hollis at his side nothing starts (`lamp no escort`), because the first room outside the market would end his quest.

A call: `why_not` → board → `start` → `world.change_room(street, side, true)` behind "Bus is outside" → `Night.fall` while it is black → the call → `finish`. NEXT CALL goes straight to the next street, OTHER LINES (`board`) and STAY HERE end the job: 40 ticks of black, `Night.lift`, the street has its own light back, and its patrols, its story and its doors wake up; then the board opens, or not.

### 13.3 Fighters of the evenings

`await beat(room, ["rats_brawler", {"id": "rats_heavy", "name": "Big Lou", "hat": "boater"}], {"heat": 2, "floor": 3, "sides": [1, -1]})` is true when the last one is down, false when the room is gone or `opts.stop` said so.

- Tier, health and power from `Pay.foes(floor_tier, heat)`: `{tier, hp, power}`, handed to `room.spawn_enemy` as `tier`, `hp_mult` and `power_mult` with `drops: []`. `power_mult` is new there, one line beside `hp_mult`.
- At most five on their feet at once (four under level 12), two of them attack at a time, one on Relaxed; the rest stands and shouts.
- **Watch for standstill:** 20 s without a blow by anybody: whoever is furthest away walks in anew from the nearer edge of the picture (`start_afresh`). 60 s: he is gone and counts as beaten. No call can hang on one man behind a crate.
- Allies: `Story._spawn_ally` becomes `Story.spawn_ally(room, id, at, opts)`; Tess with her bat is `bat(room)`.
- **No third team.** A third value in `Actor.team` would make two gangs hit each other (`hittables_for` only asks for "not mine, not neutral"), but thirty places count `TEAM_ENEMY` alone: waves, exits, attack tokens, camera, tips. What looks like two gangs is one gang and an ally, or two waves.

### 13.4 Hooks, in the order they are asked

|Moment|Order|State|
|-|-|-|
|entering a room|Story's own, Courier, Chains, Act4, **After** (`lamps.enter` hangs the string, `prizes.enter` the hat, then the loops, `story.enter` last)|stands|
|an event of `encounters.json`|Act4, After, Chains. In `room._update_events`: while `GameState.busy_evening`, only events with `"after": true`|in work|
|somebody spoken to|running job (`talk_first`), Act4, After, Chains, Story|stands|
|a prop used|by its name in `Story.prop_uses`; a name exists once in the whole game: `switchboard prizes reels` are mine|stands|
|wave cleared, boss before and after|Act4 or After by the name of the function; waves only in rooms with `after`|stands|
|Nico down|`After.knocked_out(room)`, then ladder and sparring, then the defeat menu|stands|
|autosave|job's `saves_here()`|in work, `world.autosave`|
|music of a room|`prizes.song()` before the room's own|new line, `world.play_room_music`|
|title, other save, new game|`After.drop()`, slots off, night off|stands, slots new|
|flags and conditions|heads of 3.4, `gate:<name>`; terms the others ask for: `ah:<key>` and `ah:<key>>=n` (book `story`), `calls>=n` (`calls.won`), `evenings>=n` (flags `bt_1a` to `bt_8a`), `letters>=n` (flags `ah_letter_*`)|heads and gates are being built, the rest new, `game_state.gd`|
|Act IV's harder fighters|`banded()` also asks `not GameState.busy_evening` (Miss Reed and the others who want a guard of the band read `GameState.band_value` themselves); the loops have their own scale, and without this uptown, the pier and the Big Top would count twice|in work, `enemy.gd`|
|a lamp may be due|`lamps.look()` on entering a room, every 120 ticks in a calm street, in `finish`|being built|

### 13.5 What is used as it is, what is opened

|There|Used|Opened|
|-|-|-|
|`courier.gd`|its rule for tiers and shares, `active()`|nothing|
|`chains.gd`, night run|the way it keeps patrols off|nothing|
|`story.gd`|`_say`, `_valid`, ladder's end without a menu|`_spawn_ally` gets a public name; `_night`/`_day` stay for the story|
|`world.gd`|`ride`, `change_room(.., true)`, `push_menu`, `toast`|`ride` asks for the pass; `open_lamps()`, `open_board()`|
|`room.gd`|`set_arena`, `lock_exits`, work lights and their contest (blackout), hazards, pickups|`spawn_enemy`: `power_mult`, `hat`|
|`npc.gd`|`escort` (walk home), `cower`, `wander`|nothing|
|`map_menu`, `pause_menu`, `status_menu`, `slot_menu`|frames and cards|one button, one row, one card, one word|
|`GameState.bag`|-|`bag_size()` instead of `Content.bag_size` in four places (`game_state.gd` 2, `shop_menu.gd`, `status_menu.gd`); prizes are read before the bag in `from_dict`|

## 14. Data files (`game/data/after/`)

Rule of all seven: pieces of the known tables (`rooms`, `lines`, `short`, `enemies`, ...) are laid over them; what only the part reads is in `own`; `"list+"` adds. One file, one owner.

**`lamps.json`**

```json
{"_about": "The hundred lamps of docs/AFTER_HOURS.md",
 "short": {"lamp count": "{n} OF 100"},
 "own": {
  "gates": {"calls": "nc_open & stage>=underline & !stage==tess_raid", "lamps": "act4_done & lamp_list"},
  "places": {"canal_market": {"name": "Canal Market", "color": ["#ff6a4a"], "pin": [330, 304], "at": [330, 356], "stop": "cm_gate", "lamp": 1,
                              "night": [0.46, 0.74, "#7a9eff"], "sky": "day"}},
  "milestones": [25, 50, 75, 100], "tickets": 3,
  "lamps": [{"id": "job_escort", "if": "quest:escort=done", "off": 1981, "place": "canal_market", "at": [302, 282],
    "name": "Hollis Books", "keeper": "Mr. Hollis", "hint": "An old bookseller in the Canal Market is afraid of the walk home.",
    "says": "At last. I have been shelving by touch."}],
  "strings": {"y": 30, "rooms": {"nm_rooftops": {"y": 44}, "up_incline": {"skip": [0, 1]}}}},
 "tuning": {"pay": {"xp": 0.05, "cash": 15, "tickets": 1, "heat": 0.15, "heat_tickets": 0.1, "over_hp": 0.12, "over_power": 0.06},
            "after": {"still": 1200, "gone": 3600}}}
```

**`prizes.json`**

```json
{"own": {"prizes": [{"id": "cone", "tab": "hats", "cost": 14, "name": "Traffic cone", "says": "YOU ARE NOW ROADWORKS."},
                    {"id": "rec_rail", "tab": "records", "cost": 12, "name": "Third Rail", "track": "underline", "says": "DO NOT TOUCH THE MIDDLE."},
                    {"id": "pass", "tab": "useful", "cost": 40, "name": "Night Bus Pass", "text": "The bus costs nothing.", "says": "THE DRIVER KNOWS YOU. HE HAS QUESTIONS."}]},
 "rooms": {
  "int_records": {"props+": [{"type": "look_spot", "x": 235, "y": 224, "talk": "switchboard", "label": "The board", "requires": "gate:calls"},
                             {"type": "look_spot", "x": 284, "y": 224, "talk": "reels", "label": "Street music", "requires": "gate:prizes"}]},
  "bw_midway": {"props+": [{"type": "look_spot", "x": 812, "y": 224, "talk": "prizes", "label": "Prizes", "requires": "gate:prizes"}]}},
 "lines": {"prize_first": [["harold", "neutral", "THE HATS ARE OVER THERE. THE TICKETS GO IN HERE."]]}}
```

The number of a lamp is its place in the list plus one; an entry without `if` uses its id as the condition; `later` holds another keeper from a condition on. The list is made from the table of 3.2 by a script, nobody types a hundred rows. When the table changes, the script runs again: rows 29 to 52 (hints), 93 to 100 (ids), `later` of lamp 2 and the gate `calls` are newer than the first `lamps.json`.

**What the systems read from the others.** More may stand there, these names are fixed:

```json
calls.json      own.lieutenants.canal_market = {"name": "..", "hat": ".."}; a card for the board as in 10.3
bigtop.json     own.evenings[] = {"title": "..", "guest": "duke", "name": "Duke Brannigan", "hat": "..", "stars": ["..", "..", ".."], "min": 6}
line.json       own.stations[] = {"id": "sx_salt", "name": "Salt Street", "flag": "sx_salt_open", "keeper": "Wendell Boggs"}
inspectors.json enemies.gangs.insp, enemies.district_tier.sea_line = 5, attacks, weapons, characters
story.json      own.letters[] = {"n": 1, "place": "old_quarter", "at": [180, 252], "room": "oq_brickrow", "name": "..", "keeper": "..", "says": ".."}
```

A room of these evenings has `"after": true` in `rooms` (that is how the host and the web packer know it) and the district `sea_line`, the tent `boardwalk`.

## 15. The web files

|File|Gets|MB, estimated|
|-|-|-|
|`later4.pck`, new|rooms `sx_landing sx_bore sx_salt sx_canal sx_kettle sx_sea bw_bigtop`|14.5|
||second picture of `sx_sea` (the shutters up), states, lifts, trains, crowd|3.5|
||six inspectors, guardians|3.6|
||songs `line`, `bigtop`, `bigtop_drums`|3.3|
||portraits, sounds of the line|0.7|
||**together**|**25.6 of 30**|
|`later3.pck`|whoever walks about in town afterwards: Arthur, the drummer, their portraits, the hat tree, things of the letters|1.2|
|`index.pck`|two night maps (stand), strips, lamp atlas, hats, `nico_hat`|1.8, to about 57|

- `export_web.py`: `dict(file="later4.pck", after=True, fetch="a4_tower", also=["audio/music/line.ogg", "audio/music/bigtop*.ogg", "sprites/chars/insp_*.png", ...])`. In `split()` a room with `after` goes to the pack with `after=True` before its district is asked. No `stage`: no other room ever needs this file.
- **Fetched** from stage `a4_tower` on (an hour of play before the first door), and at the title screen for every saved game that far.
- **Faster than the download:** all doors into the seven rooms, the lift, the hatch, GO on the lamp map and RIDE AGAIN use `change_room(id, spawn, true)`. The screen shows how much is there; after 8 s without a byte the button "Stay here for now". `After.start` comes after the door, so nothing has begun and nothing is lost.
- Whoever is loaded into one of the seven rooms (closed the browser below) waits on the same screen; "Stay here for now" leads to the title, as today.
- **A song in the shop** may lie in a later file: `use_reels` shows only records whose track is there.
- On an iPad three songs may be unpacked at once (`SONGS_IN_MEMORY`); `bigtop` and `bigtop_drums` never play together, the change is made at a curtain.

## 16. Tests and bots

### 16.1 Suites (`game/tests/`, base `after_base.gd extends act4_base.gd`)

|Suite|Proves|
|-|-|
|`after_unit`|exactly 100 lamps, 100 ids, every condition is understood by `check`, every place exists on the map, every keeper has a name; pay at levels 1, 8, 18, 29, 30 and heat 0, 10; tiers; sum of prices 640; no text over 150 letters, no long dash, no sentence twice|
|`after_saves`|a save without `after`; broken books; 100 lamps there and back; New Game+ keeps what 12.2 says and nothing else; closing in every state of 12.3; size under 8 KB; the 28 of an old finished game|
|`after_lamps`|each of the 100 conditions made true alone lights exactly its lamp; none lights before `lamp_list`; plate, wave, waiting line, milestones once; strings: bays for 0, 1, all in each of the 23 streets|
|`after_ui`|map, sheet, boards, counter at 640x360, 640x480, 640x447, 779x360: nothing overlaps, nothing outside, every button 44 u and more, reached with the pad alone and with Tab and Enter alone; Back from every screen; guard of 250 ms|
|`after_prizes`|buying, wearing, taking off; a hat on Nico in all 243 frames lies on his head (distance under 3 u) and inside the picture; off in scenes, on again; Biscuit; pass, thermos, pocket; records on the street and not in a scene|
|`after_calls`, `after_bigtop`, `after_line`, `after_scenes`|each kind, evening, stop and scene once won, once lost, once given up, once closed in the middle|
|`after_packs`|with `later4.pck` missing: every door shows the screen and leads back; nothing outside the seven rooms asks for a file of it|
|all old suites|unchanged and green; `campaign_tests` once more with `after` full (New Game+)|

`tests/fixtures/saves_1_8_0/`: three saves played by the bot, because none of the old ones has a single side job done: `finished_plain` (12 lamps), `finished_all` (28), `underline` (stage `underline`, `tess_roof_done`).

### 16.2 The bot `after_play.gd`

`AFTER_LOOP=calls|bigtop|line|all AFTER_COUNT=100 AFTER_LEVEL=18 AFTER_HEAT=0..10|up AFTER_MOVES=punch|kick|mixed AFTER_SEED=1 AFTER_DIFF=normal|relaxed`

It plays through the menus as a thumb would (first touch, 250 ms, mustard button), fights with the code of `autoplay.gd` (`_fight`, `_watch_fight`), and knows one goal per kind: the shutter, the painter, the thief, the breaker, the one who walks home, the thing that must not fall, the door with the best pay, hands off on red.

|Run|Must come out|
|-|-|
|100 calls from the first, level 18, mixed|no standstill, each kind at least 6 times, all eight hats, all 24 lamps by call 45, median 2:00 to 4:00, knocked out in at most 10 % below heat 3|
|60 calls in one district|heat 5 reached; knocked out in 20 to 40 % at heat 6 to 8|
|50 calls PUNCH only, 50 KICK only|every kind won at least once|
|8 evenings, three times|all won at level 18; a and one more star without trying; open ring to round 6 to 12|
|20 services, four of them through to the sea|every stop seen, no door leads nowhere, bag adds up|
|from 28 lamps to 100 with level 18|hours, level, tickets over time next to table 7.4; differs by more than a quarter: the numbers in `tuning.pay` are changed, not the code|

Report: one JSON line per job `{loop, id, heat, level, ticks, won, ko, xp_job, xp_foes, cash, tickets, hits, still, lamp}` and one table at the end. 100 calls take about 15 minutes at 20 times the speed.

### 16.3 Pictures and web

- `tools/shots.sh after`: the map (0, 28, 60, 100 lamps; three shapes), every sheet and board, the 23 streets with the string dark, half and full, by day and in the night of a call, every hat in five poses. Looked at by a person.
- `tools/webtest/after_test.js`: loads a finished save, opens the map by touch, takes one call, buys the cone, closes the page in the middle of the second call, loads again: where he stands, what he has.
- Frame time: a call in `cm_canalwalk` with twelve bays, six fighters and night must stay within 1 ms of the same fight without them (`tests/perf.gd`).

## 17. Who builds what

A is the ground and goes first (most of it is being built). Then B to K at the same time, each in a checkout of its own. **Nobody but A touches a file that existed before**; whoever needs a line there asks for it in his report, and A puts it in.

|Parcel|Writes only|Needs from the start|
|-|-|-|
|**A Ground**|`project.godot`, `content.gd`, `game_state.gd`, `story.gd`, `world.gd`, `core/{room,enemy,actor}.gd`, `ui/{hud,job_hud,pause_menu,map_menu,status_menu,slot_menu,shop_menu}.gd`, `after/{after,part,pay}.gd`, `tools/content/tables.py`, `tools/export_web.py`; plain first versions of `ResultSheet.ask` and `CardBoard.ask` (a box with answers)|-|
|**B Lamps**|`after/{lamps,strings,night}.gd`, `ui/lamp_*.gd`, `data/after/lamps.json`, `tools/art2/ui/gen_{lamps,strings}.py`, `assets/lamps`, `tests/after_lamps.gd`|A|
|**C Sheets, prizes**|`ui/{result_sheet,card_board,prize_menu}.gd`, `after/prizes.gd`, `data/after/prizes.json`, `tools/art2/chars/wear_prizes.py`, `assets/sprites/hats`, `tests/after_{ui,prizes}.gd`|A|
|**D Night Calls**|`after/calls.gd`, `after/call_*.gd`, `data/after/calls.json`, `tests/after_calls.gd`|A; night from B|
|**E Big Top**|`after/bigtop.gd`, `after/bt_*.gd`, `data/after/bigtop.json`, `tests/after_bigtop.gd`|A, stand-in of `bw_bigtop`|
|**F Line, the way**|`after/line.gd`, `after/sx_*.gd`, `data/after/line.json`, `tests/after_line.gd`|A, stand-ins of six rooms|
|**G Line, the people**|`after/boss_*.gd` (Boggs, Miss Reed, Miss Crisp, Arthur), `data/after/inspectors.json`, `tests/after_line_fights.gd`|A; `desk_*` sheets as stand-ins|
|**H Scenes**|`after/story.gd`, `after/ah_*.gd`, `data/after/story.json`, `tests/after_scenes.gd`|A; from D, E, F only names of anchors|
|**I Pictures**|the seven rooms in `tools/scenery` and `assets/bg2`; new states of `bw_under`, `bw_midway` (hat tree), `bw_steps`, `ul_vault`, `int_records` (hatch); things|the tables of files 2 and 3; delivers the gray stand-ins first, right widths, doors and spots|
|**J Figures, sound**|sheets and portraits in `tools/art2/chars` (without `wear_prizes.py`), `assets/audio`|names and moves from 2 and 3|
|**K Proof**|`tests/after_{base,unit,saves,packs,play}.gd`, `tests/fixtures/saves_1_8_0`, `tools/webtest/after_test.js`, `docs/AFTER_HOURS.md`|A; plays every merged state|

**Order of merging:** A, stand-ins of I and J, C, B, then D, E, F, G as they come, H, the real pictures and figures, K. After every merge: `tools/check.sh`, the suite of the parcel, the bot for ten jobs of every loop that is in. The boards and sheets of C replace the plain ones behind the same two functions, so D to G need no change that day.

**If time runs short,** this can stay out without a hole: records for the street, the mirror in the prize screen, Biscuit's string, strings in Uptown's Incline, the lined-up lamps since the last look. This cannot: the map, the sheet, the strings, the night that gets lighter, saves.

## 18. Where the repo is otherwise than one would think

|Where|Is so|Therefore|
|-|-|-|
|`story.gd` 1507, `encounters.json` 2309|during the stage `underline` Tess broadcasts from her roof; in the shop she is not there until the raid|the first scene of the calls and the board are on `oq_roof` during that stage|
|`docs/ACT_FOUR.md`, room pictures|streets are painted by day and at dusk|calls carry their own night (6)|
|phones|the picture is cut at y 120|light on the ground, plates on the screen (5.3)|
|`enemy.gd`, `banded()`|uptown, the pier, Front Desk and Strands are scaled by Act IV's band|off while a job runs (13.4)|
|`room.gd`, `_update_events`|every event of a street fires in every kind of evening|only events with `after` while a job runs|
|`game_state.gd` 238, 565|the bag's size is a constant and cuts the bag when a save is read|`bag_size()`, prizes are read first|
|`tests/fixtures`|none of the old saves has a side job done|three new ones (16.1)|
|`story.gd`, `_spawn_followers`|with Mr. Hollis at his side every room outside the market ends the quest `escort`|no job starts while it runs (13.2)|
|`dialogue.json` 180, 688|Eli is Eli Mercer, Mara is Mara Quinn|lamp 31 and everything Eli signs use these names|
|`encounters.json`, `warehouse`|no gang boss|no calls, no lamps there|
|sheets `twins`, `georgina`, `tess_fair`, `ball`|heads without tilt|no hats on them|
|`props` of the Midway|Harold's use belongs to `jobs_pier.gd`|the counter is a thing of its own, 118 u away|
