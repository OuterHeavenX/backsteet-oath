# Tuning Sheet

All values come from `game/data/*.json`. Ticks are 1/60 s.

## Player growth
- Level cap 30. XP to next level: `round(40·L^1.5 + 20)` → L1→2 60, L5→6 467, L10→11 1285, L13→14 1895,
  L20→21 3598, L29→30 6267.
- Per level: +7 HP, +1 ATK, +1 DEF, +0.5 AGI, +0.5 TEC, +1 stat point (+6 HP when spent on HP). Balanced
  auto-spend cycles ATK→DEF→TEC→AGI→HP (on by default).
- Base L1: HP 60, ATK 5, DEF 4, AGI 5, TEC 5. Food caps: HP +30, other stats +8 each.
- Damage: physical `power × (1 + ATK·0.06)`; techniques `power × (1 + ATK·0.03 + TEC·0.05)`; weapons
  `(weapon + upgrade + move) × (1 + ATK·0.04 + TEC·0.03) × (1 + 0.06·mastery)`. Defense: `× 60 / (60 + DEF·2.5)`,
  minimum 1. Relaxed difficulty: incoming × 0.6, one attacker at a time, perfect-guard window +4 ticks.
- AGI: walk speed +1.5%/pt (cap +30%), −1 recovery tick per 6 AGI (cap −4), get-up protection +1 tick/pt.
- TEC: perfect-guard window 8 + TEC/4 ticks (cap +6), dizzy build-up +3%/pt.

## Expected progression (one run of the autoplay bot through 1.8.0-rc1, Normal, without shopping)
| District (tier) | Level entering → leaving | Bot deaths | Notes |
|---|---|---|---|
| Old Quarter (1) | 1 → 3 | 0 | Duke 210 HP |
| Canal Market (2) | 3 → 5 | 0 | Pikes 190 + 160 HP, Jett duel retreats at 50% |
| Ironworks (3) | 5 → 7 | 2 | Otto 520 HP, armored wind-ups |
| Neon Mile (4) | 7 → 9 | 4 | Jett 470 HP, dodges |
| Setback, Underline, Floodgate (5) | 9 → 13 | 6 | Kowal 420 HP, Holt 600 HP + 2 summons |
| Warehouse (6) | 13 → 14 | 3 | Rook 900 HP, phase 2 at 50% |
| Boardwalk + Uptown (7) | 14 → 18 | 8 | Birdie 1,040 HP, Quill 420 HP + the twins, Georgina's wrecking ball 720 HP. Other numbers: `tuning.json`, `act4` |

## Enemy scaling (multipliers by tier 1–8)
| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| HP | 1.0 | 1.35 | 1.75 | 2.15 | 2.6 | 3.0 | 3.5 | 4.0 |
| Power | 1.0 | 1.25 | 1.5 | 1.75 | 2.0 | 2.25 | 2.5 | 2.75 |
| DEF | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 |
| XP | 1.0 | 1.6 | 2.3 | 3.0 | 3.8 | 4.6 | 5.5 | 6.5 |
| Cash | 1.0 | 1.5 | 2.0 | 2.6 | 3.2 | 3.8 | 4.5 | 5.2 |

The first three acts use tiers 1–6 (New Game+ adds one, capped at 6), the boardwalk and uptown tier 7 (New Game+ adds nothing). Tier 8 appears
in Act IV for a Nico who begins it at level 23 or more, and in courier ambushes, whose tier is `2 + (level − 6) / 4`, between the street's own tier and 8.

Archetype base HP / XP: brawler 40/9, flanker 32/9, blocker 52/12, heavy 95/18, weapon 46/12, thrower 30/10.
At most 2 enemies hold attack tokens at once (1 on Relaxed or during boss fights; 3 in Act IV for a Nico who begins it at level 18 or more). Room population cap: 6 (5 on Relaxed).

## A Hundred Lamps (`data/after/*.json`)
- **Pay** (`tuning.pay` in `lamps.json`, `scripts/after/pay.gd`): XP is a share of the bar, 5 % for each nominal minute, times `1 + 0.15 · heat`,
  times the grade; cash $15 a minute times `1 + level / 20`, the heat and the grade; one ticket a minute (`+0.1 · heat`). A lamp is worth 3 tickets. At level 30 every full
  bar is a night stripe and ten tickets.
- **Foes** (`Pay.foes`): tier `2 + (level - 6) / 4`, not below the place's own, plus the heat, 8 at the most; every step beyond adds 12 % health and 6 %
  power. The first night of a district is held at its own tier.
- **Heat** (`calls.json`, `own.num.heat`): +1 for a call won, +2 for a hot one, -2 for a lost one, 10 at the most.
- **The bag of the line** (`line.json`, `own.num.bag`): a coin is 2 % of a bar, and every step of heat adds 25 % to it; riding on without sending
  adds 20 % a station, 60 % at the most; a knockout loses half of what is in the bag.
- **Prizes:** 25 cost 676 tickets together. One more turn of the brass key costs 40 and can be bought again and again. Won by the test player, which buys nothing:
  114 to 160 tickets at 40 lamps, 183 to 234 at 50, 288 to 337 at 60 to 65, 410 to 590 at 75, 684 to 1,077 at 90 and 1,018 to 1,370 at a hundred
  (several runs with different dice). The stripes after level 30 pay ten each.
- **What grows more slowly with the heat** (`calls.json`, `own.num`): from heat 4 on `soft` (dark, walk) takes up to 25 % off their blows and `lean`
  (haul, dark, walk) up to 30 % off their health, all of it at heat 10; whoever carries something meets men with 70 % of their health and half their
  force up to heat 3, 90 % and 80 % at heat 10 (`hp_10`, `power_10`). A call may say `gentle` itself: less force at heat 0, nothing of it left at heat 4.

**Night Calls, measured** (`after_play_tests`, Normal, GOD=0; each cell: won, seconds on average and at the most, health left when won). One button:
level 18, a player who does nothing but walk up and strike. Careful (`GOOD=1`): points spent, techniques learned, guards three blows of four; level 22 at heat
4, level 26 at heat 8. Every call three to seven times with each button at heat 0, once or twice for the careful player. The careful columns mix runs from
before and after the last small changes, so they show the order of size and no more.

| Kind | Heat 0, PUNCH | Heat 0, KICK | Careful, heat 4 | Careful, heat 8 |
|---|---|---|---|---|
| clear | 18 of 18, 33 s (52), 81 % | 22 of 22, 42 s (59), 64 % | 12 of 12, 49 s (82), 79 % | 12 of 12, 52 s (85), 84 % |
| shutter | 15 of 15, 102 s (111), 79 % | 15 of 15, 100 s (108), 69 % | 10 of 10, 105 s (115), 66 % | 10 of 10, 106 s (116), 48 % |
| paint | 24 of 24, 91 s (119), 64 % | 24 of 24, 99 s (121), 58 % | 13 of 16, 93 s (127), 60 % | 16 of 16, 91 s (112), 62 % |
| chase | 18 of 18, 34 s (45), 72 % | 18 of 18, 33 s (51), 72 % | 12 of 12, 45 s (64), 64 % | 12 of 12, 55 s (73), 56 % |
| duel | 12 of 12, 50 s (54), 77 % | 12 of 12, 43 s (47), 90 % | 7 of 8, 62 s (81), 44 % | 8 of 8, 59 s (66), 56 % |
| dark | 21 of 21, 82 s (118), 71 % | 21 of 21, 86 s (110), 59 % | 6 of 6, 116 s (136), 52 % | 4 of 5, 124 s (152), 39 % |
| walk | 21 of 21, 93 s (146), 72 % | 25 of 25, 111 s (202), 59 % | 7 of 7, 116 s (131), 59 % | 5 of 5, 140 s (164), 31 % |
| carry | 21 of 21, 127 s (169), 75 % | 21 of 21, 74 s (94), 83 % | 11 of 14, 106 s (181), 58 % | 9 of 14, 128 s (157), 50 % |
| haul | 15 of 15, 107 s (140), 79 % | 19 of 19, 109 s (144), 70 % | 5 of 5, 105 s (115), 71 % | 3 of 3, 136 s (155), 62 % |

- Heat 10, level 30, careful: 43 of 54; the ones with something in his arms 2 of 7. One button won 8 of 13 calls at heat 4 (level 18)
  and 6 of 13 at heat 8 (level 26); Relaxed leaves nearly twice as much health.
- **Played again since men walk round crates and booths** (level 18, heat 0, all 62 calls and hats twice with each button): PUNCH 124 of 124, 84 s and
  75 % health on average, KICK 122 of 124, 82 s and 70 %. Nothing got longer or harder. Lost once each: `nc_iy_board` and `nc_bw_ed`, and with
  KICK the older walking had lost them as often. Ed has five nerves like the others now and 280 ticks of peace after a hand on his sleeve (KICK 36 of 36,
  before that 21 of 24); the men of the switch house hit with three quarters of their force at heat 0 (KICK 23 of 24).
- `nc_cm_ring` was played again for longer with KICK after the table had been made: with six nerves the groom gave up in 5 of 13 calls, however healthy Nico
  was. He has the longest way and turns back on it, so he has eight now: 24 of 24 (18 KICK, 6 PUNCH, 121 to 192 s).
- **Close with one button at heat 0** (won, but now and then with less than 40 % left): `nc_nm_sign`, `nc_up_swan`, `nc_iy_agnes` with either;
  `nc_nm_corpse`, `nc_bw_queue`, `nc_ul_bulbs`, `nc_up_chairs`, `nc_up_tailor`, `nc_oq_court`, `nc_iy_board` with KICK.

**The Big Top, measured** (`after_evening_tests`, part `measure`, Normal; seconds of fight / times on the floor, one button, one to three evenings each):

| Evening | 18 PUNCH | 18 KICK | 24 PUNCH | 24 KICK | 30 PUNCH | 30 KICK |
|---|---|---|---|---|---|---|
| 1 Duke | 159 / 0 | 181 / 1 | 138 / 0 | 143 / 0 | 136 / 0 | 164 / 0 |
| 2 Rhea and Lou | 146 / 0 | 139 / 0 | 142 / 0 | 135 / 0 | 158 / 0 | 164 / 0 |
| 3 Otto | 121 / 0 | 132 to 210 / 0 to 2 | 124 / 0 | 130 / 0 | 118 / 0 | 279 / 2 |
| 4 Jett | 357 / 2 | 229 / 1 | 164 to 171 / 0 | 177 / 0 | 185 / 0 | 195 / 0 |
| 5 Kowal | 164 / 0 | 200 / 1 | 210 / 0 | 158 / 0 | 188 / 0 | 221 / 1 |
| 6 Mae | 173 / 0 | 167 / 0 | 162 / 0 | 164 / 0 | 161 / 0 | 169 / 0 |
| 7 Birdie | 130 / 0 | 155 / 0 | 141 / 0 | 165 / 0 | 152 / 0 | 159 to 166 / 0 |
| 8 everybody | 230 / 0 | 312 / 2 | 241 / 0 | 331 to 405 / 2 to 3 | 252 / 0 | 320 / 1 |

Mae's third star ("One whole round without going down") was out of reach: a call of 30 ticks, and every blow of hers threw him down: no clean round
in 60. With 72 ticks, the last 36 of them without following him, blows that only shake him unless she calls them out, and five of those in a row
instead of three before he falls, somebody who steps aside 40 to 46 ticks after the call has 8 to 12 clean rounds of 12, with one button or several,
at level 18, 24 and 30. The fight is as long as before (89 to 105 s) and costs him 0.3 to 0.4 lives instead of 0.9 to 1.3. All 24 words put him down when they
hit, the plain KICK too: before that whoever hammered KICK had the star without listening. (KICK alone, her whole evening, level 18, 24, 30 and Relaxed: 170,
166, 179, 163 s and 1.5, 1.3, 1.2, 0.9 lives, never knocked out; it was 170, 156, 180, 171 s and 1.4, 0.7, 1.1, 1.1.)

**Line 4:** Mr. Boggs takes 84, 58 and 91 s with PUNCH at level 18, 24 and 30, 87, 72 and 106 s with KICK; Miss Reed 92 to 98 and 109 to 127 s; Miss Crisp 65
to 78 and 88 to 178 s; Arthur's 6:15 on the pier 72 to 173 s. The Express at heat 5 to 8 is beaten in time 8 times of 8 with PUNCH, 9 of 12 with KICK.

## Economy
- Earnings: the bot banked **$2,354** over all four acts without spending (about $1,300 by Rook's defeat). The 37 side jobs pay
  $3,255 more when each is done once, plus Cup rematches at $25 each, courier runs and night runs.
- Food: $2–$15 (heal 12–110; the staff kitchen's One Olive costs $40 and heals 1). Medicine: bandage $10, tonic $25 (full), vitamin pack $30 (+3 max HP),
  smelling salts $15 (auto-revive).
- Manuals: $40–$240, total **$1,705** for all sixteen (one is also an escort reward). The six newest need levels
  16–26 before they can be bought.
- Workbench: four lines × five tiers, $3,035 for everything. Tiers 2 and 3 unlock in Acts II and III, tiers 4
  and 5 at levels 18 and 24.
- Respec $25 (after Act I). Bus fare $2. Defeat penalty: 20% of carried cash, max $40.
- Result: essentials and most manuals are affordable from normal play. No farming is required.

## Healing per district (shop that is closest to the action)
Old Quarter: Lucky Spoon. Canal Market: Fong's. Ironworks: Yard Canteen. Neon Mile: Starlight snack bar + Rosa's
Pharmacy. Floodgate/Warehouse: Bait & Tackle (Gus). Boardwalk: Strand's Taffy. Uptown: the Staff Kitchen.
