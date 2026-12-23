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
  times the grade; cash $15 a minute times `1 + level / 20`; one ticket a minute (`+0.1 · heat`). A lamp is worth 3 tickets. At level 30 every full
  bar is a night stripe and ten tickets.
- **Foes** (`Pay.foes`): tier `2 + (level - 6) / 4`, not below the place's own, plus the heat, 8 at the most; every step beyond adds 12 % health and 6 %
  power. The first night of a district is held at its own tier.
- **Heat** (`calls.json`, `own.num.heat`): +1 for a call won, +2 for a hot one, -2 for a lost one, 10 at the most.
- **The bag of the line** (`line.json`, `own.num.bag`): a coin is 2 % of a bar at depth 1; riding on without sending adds 20 % a station, 60 % at the
  most; a knockout loses half of what is in the bag.
- **Prizes:** 25 cost 640 tickets together; a player with a hundred lamps has won about 700.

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
