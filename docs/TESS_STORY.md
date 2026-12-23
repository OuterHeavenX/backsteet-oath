# Tess Navarro: the love story in the main campaign

Step 2 of the longer-game plan. Tess's story is part of the main mission: three new story stages, scenes that
play on the critical path, a fight beside Tess, a raid with two street waves and a boss rematch. Every scene can
be skipped like any other.

## Who she is
- **Tess Navarro**, Nico's age. Grew up above her mother's shop, Rosie's Records on Kettle Street, three doors
  from the Lucky Spoon. Quick, dry, stubborn. Played shortstop at Benny's; still swings a bat like she means it.
- Two years ago she and Nico were going to leave Bellwether together on the 6:15 bus: she had a place at a
  broadcasting school in the city. That morning Nico got on alone and never said why. She went a month later
  on her own.
- Rosie died last winter. At the funeral Greyline produced a deed saying Rosie had sold them the shop. Tess
  stayed to fight it, reopened the shop behind its shutters and started **Kettle Street After Dark** on
  1620 AM from the back room: a late-night show that keeps the street talking to itself.
- Someone paid Rosie's bills for two years with money orders from the city, never signed. (It was Nico.)

## Why Nico left (revealed on the roof, Act III)
The night before the bus, Victor Rook found Nico at Benny's. Rook had bought up Rosie's debts. Get on the bus
alone, keep walking, tell no one, and Rook would tear up the paper; take Tess, or tell her, and Rosie loses the
shop by Friday. Nico left alone. He sent money every month. Rook forged the deed anyway the week Rosie died.
This is what Rook means in the garage: "You left. I stayed."

## Stages added to `story.json` `order`
| Stage | Between | Objective |
|---|---|---|
| `tess_list` | `chain_dogs` → `market` | Show Tess the Chain Dogs' window list at Rosie's Records on Kettle Street. |
| `tess_roof` | `return_home` → `underline` | Take the transmitter tube to Tess at Rosie's Records on Kettle Street. |
| `tess_raid` | `underline` → `floodgate` | Gray Jackets are raiding Tess's station! Take the bus from Floodgate Bridge to Kettle Street. |

Comparisons such as `stage>=market` keep their meaning: each new stage sits before the stage that follows it.

## Beats
| # | Where | What | Gameplay |
|---|---|---|---|
| 1 | Kettle Street, find_mara | **Reunion.** Two Chain Dogs with bricks at Rosie's shutters ("number four on the list"). Tess rolls up the shutter with a bat: "I had them." Frosty. | Replaces the old k0 street wave: same two Dogs, now at her window. The shop opens (lit facade, door). |
| 2 | Duke's defeat | Duke hands over the **window list**: Rosie's Records at the top, "G.C. wants this one empty first." | New stage `tess_list`. |
| 3 | Rosie's Records | **The list.** Rosie died; the forged deed; the anonymous money orders. Her listeners saw Wharf Rats carry a satchel into the Canal Market. | Sets `market`. Bus from Kettle Street. |
| 4 | after the Pike sisters | **Radio 1.** Kettle Street After Dark: a caller says the Yard Boys guard Switch House 4 like a bank; a dedication "to a delivery boy who's two years late". | Points at the Act II objective. |
| 5 | after Otto | **Radio 2.** Her last transmitter tube is dying; the Saints cleaned out Sparky's TV on the Neon Mile; she is going there herself tomorrow. | Sets up beat 6. |
| 6 | Marquee Strip, neon | **Tess on the Neon Mile.** Saints hassling her outside Sparky's. Fight side by side (Tess fights as an ally). Then the **argument**: "You don't get to fix my life in a weekend and leave again." The tubes went to the Saints' money room. | New ally fight (3 Saints). |
| 7 | Starlight back room | A crate of Sparky's tubes tagged NAVARRO. | Key item `transmitter_tube`, given only if Nico has met Tess (a shorter line if he skipped the Neon Mile scene). |
| 8 | after the garage raid | Stage `tess_roof`. Mara: "Go. Take her the tube. I need an hour with this tow truck anyway." | Only with the tube; otherwise the story goes straight to `underline` as before. |
| 9 | Rosie's Records → Rosie's Roof | **The roof.** The transmitter lights up; the antenna on the roof; Nico finally explains. Tess gives him Rosie's mixtape. She goes back on air and names Greyline. Act III card. | New room `oq_roof` (its stairs in the shop open after this scene); gear `rosie_mixtape` (TEC +2, AGI +1). |
| 10 | after Kowal | Among the vault's deeds: **Rosie's Records, signed by Rosalind Navarro three weeks after she died.** Then Kowal's radio catches 1620 AM: Gray Jackets at Tess's door. Stage `tess_raid`. | Key item `rosie_deed`. Only after the roof scene; otherwise the story goes straight to `floodgate`. |
| 11 | Kettle Street, Rosie's Records | **The raid.** Gray Jackets on the street (two locked waves), Sergeant Mott inside smashing records, Tess barricaded in the booth still broadcasting. | Street waves + Mott rematch (double HP, boss bar) with two tier-5 Gray Jackets. Retrying after a knockout restarts in the shop. |
| 12 | Rosie's Records | Nico gives her the deed. She goes on air and calls Kettle Street to Floodgate Bridge. Stage `floodgate`. | |
| 13 | Floodgate Bridge | The alliance arrives "because the girl on the radio said so"; Dot, Benny and neighbours are in the crowd lines. | Alliance dialogue variant, after the raid only. |
| 14 | Ending | Tess at the diner; **epilogue at the 6:15 bus stop**: the bus comes, they let it go. | Only after the raid. Since 1.8.0 Act IV begins right after it, and her ending card comes at the end of that act, for everybody. |

## Save compatibility
- New flags only (`tess_met`, `tess_list_done`, `tess_neon_done`, `tess_roof_done`, `tess_raid_done`), three new
  key items and one gear item. Nothing existing is renamed.
- Each later scene checks the earlier one, so a save that skipped a beat (or predates this step) keeps a working
  path:
  - The reunion has no stage limit. An older save meets Tess the next time it walks past her shop, in a quieter
    version without the fight once Duke is down.
  - No reunion, no tube in the Starlight back room. No tube, no roof stage: the garage leads straight to the
    Underline. No roof scene, no raid: Kowal's defeat leads straight to Floodgate Bridge.
  - Tess appears at the alliance, at the diner and in the epilogue only after the raid.
- Old saves' `waves.oq_kettle.k0` entries (the street fight the reunion replaced) are harmless.
- New Game+ clears flags, so the story replays.

## Where it lives
- Scenes: the "Tess Navarro" section of `game/scripts/autoload/story.gd`, plus hooks in Duke's, Kowal's, the
  arcade's and the garage's existing scenes, the alliance and the ending.
- Data: written by `tools/content/tess_story_data.py` (dialogue, Tess's chat chain, stages, objectives, notes,
  items, rooms, waves, credits). It is idempotent: run it again after editing it.
- Art: Tess's sprite and portrait (`tools/art2/chars/specs_extra.py`, red headphones round her neck); the shop
  interior and the roof (`tools/scenery/rooms/int_records.py`, `oq_roof.py`); the open shop front on Kettle Street that
  appears once Tess is met (state `rosie_open` of `tools/scenery/rooms/oq_kettle.py`); four item icons.
- Tests: `game/tests/tess_tests.tscn` plays every beat, both reunion versions, the gating above, the ending lines,
  the epilogue and 1.3 saves.

## The second half
It came with Act IV in 1.8.0 (the evening at the fair, the sunrise, the walk home): `docs/ACT_FOUR.md`, section 7.
