# BACKSTREET OATH - Audio Assets

All music and sound effects are **procedurally synthesized by tools/audio/gen_audio.py, original, project-owned**. No samples, recordings or third-party material are used; every melody is an original composition written for this game.

Rebuild everything with `python3 tools/audio/gen_audio.py` (Python 3 + numpy + ffmpeg/libvorbis). Output is deterministic. Use `--only id1,id2` to rebuild single assets and `--verify` to re-run the checks and regenerate this file.

## Format

- Music: `game/assets/audio/music/<id>.ogg`, Ogg Vorbis q5, 44.1 kHz **stereo**.
- SFX: `game/assets/audio/sfx/<id>.ogg`, Ogg Vorbis q5, 44.1 kHz **mono**.
- Looping music is an exact whole number of bars; the file length *is* the loop. In Godot import the looping files with **Loop = on, Loop Offset = 0** (AudioStreamOggVorbis `loop = true`). `victory`, `defeat` , `polka` and `tape` are one-shots. The `*_loop` SFX also loop with offset 0.
- Seamless loops: the arrangement is rendered past the loop end and the tail is wrapped onto the start; echo, room reverb, EQ and limiting are applied circularly, so the last sample flows into the first.
- Levels: music is normalised to about -16 LUFS integrated (BS.1770 K-weighting; `safe_hub` and `walk_me_west` -17, `line`, `timetable` and `polka` about -17, `setback`/`defeat`/`tape`/`late_piano` -18 for their quieter mood, `crane` -15.5; `bigtop` and `bigtop_drums` share one fixed gain so that they can be crossfaded) with a soft limiter, peaks below -1 dBFS after encoding. One-shot SFX are normalised by momentary loudness per category (impacts loudest, UI and footsteps soft); ambient loops sit at -25..-28 LUFS so they can play under music.

Total size of all OGG files: **31.88 MB** (197 files).

## Music

| id | file | duration | loop | bars | BPM | key | description | origin |
|---|---|---|---|---|---|---|---|---|
| `title` | `music/title.ogg` | 48.76 s | yes | 24 | 118.12 | D major | Anthemic, hopeful title theme; pulse lead over driving octave bass, harmony lift in the reprise | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `old_quarter` | `music/old_quarter.ogg` | 68.67 s | yes | 32 | 111.83 | G mixolydian | Home-district street funk; swung 16ths, clav stabs, organ answers, slap-style bass | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `canal_market` | `music/canal_market.ogg` | 61.81 s | yes | 32 | 124.25 | F major | Sunny calypso/ska bounce; steel-pan lead, offbeat skank, clave and timbales | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ironworks` | `music/ironworks.ogg` | 67.20 s | yes | 28 | 100.00 | E minor | Heavy industrial half-time groove; anvil, pipe and chain percussion, saw lead | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `neon_mile` | `music/neon_mile.ogg` | 61.81 s | yes | 32 | 124.25 | A minor | Night-time synth-pop; 16th arpeggios, gated snare, PWM lead with echo | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `floodgate` | `music/floodgate.ogg` | 65.31 s | yes | 36 | 132.30 | D harmonic minor | Tense storm chase; galloping bass, tremolo pulses, timpani and thunder | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `warehouse` | `music/warehouse.ogg` | 69.66 s | yes | 32 | 110.25 | C harmonic minor | Dark pulsing infiltration; heartbeat kick, eerie vibrato lead, metallic hits | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `underline` | `music/underline.ogg` | 79.82 s | yes | 32 | 96.22 | D minor | Subterranean tunnel groove; dripping bell echoes, sub bass, pipe and chain percussion | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `safe_hub` | `music/safe_hub.ogg` | 62.69 s | yes | 24 | 91.88 | F major | Relaxed swung diner/shop jazz; vibes lead, e-piano comping, walking bass, brushes | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `boss` | `music/boss.ogg` | 57.60 s | yes | 36 | 150.00 | F harmonic minor | Intense gang-boss fight; chromatic unison riff, 16th bass, brass alarm stabs | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `rook` | `music/rook.ogg` | 75.43 s | yes | 44 | 140.00 | B harmonic minor | Dramatic final boss; bell toll intro, choir, timpani, Neapolitan riff break, layered climax | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `setback` | `music/setback.ogg` | 37.93 s | yes | 12 | 75.93 | G harmonic minor | Somber, tense workshop-attacked cue; heartbeat, ticking clock, flute over e-piano | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ending` | `music/ending.ogg` | 79.82 s | yes | 32 | 96.22 | D major | Credits: triumphant title reprise, new warm credits melody, jazzy interlude, title bridge | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `walk_me_west` | `music/walk_me_west.ogg` | 94.29 s | yes | 44 | 84.00 | D major | Our song, the record from 1959: slow dance-hall waltz on the title theme; a singing lead, vibraphone, piano, upright bass and brushes, strings in the second verse, soft crackle | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `walk_me_west_piano` | `music/walk_me_west_piano.ogg` | 94.29 s | yes | 44 | 84.00 | D major | Our song on a grand piano in a lift, played by the man who wrote it: two hands, no band, no crackle | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `fair` | `music/fair.ogg` | 68.27 s | yes | 64 | 168.75 | D major | The same song whole and bright on the band organ of the lit pier; glockenspiel, oom-pah-pah, snare | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `boardwalk` | `music/boardwalk.ogg` | 68.57 s | yes | 48 | 126.00 | D minor | The same organ in the dark: sour pipes, two of them dead (F#5 "west", A5 "sea"), wind, sea and a limping pulse | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `uptown` | `music/uptown.ogg` | 68.67 s | yes | 32 | 111.83 | Eb major | The title theme taken over by a bank: too smooth strings and celesta over a clipped bossa | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crane` | `music/crane.ogg` | 73.47 s | yes | 72 | 176.40 | D harmonic minor | The wrecking ball on the pier: grinding waltz in D minor with iron and chains; in the middle the song answers in D major | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `victory` | `music/victory.ogg` | 3.95 s | no | - | 150.00 | C major | Short brass/pulse fanfare after a boss win | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `defeat` | `music/defeat.ogg` | 3.99 s | no | - | 120.27 | A minor | Short sad descending jingle | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `line` | `music/line.ogg` | 90.00 s | yes | 48 | 96.00 | B minor | Line 4 under the harbor: our song in B minor, never home; vibraphone, clarinet, brushes, a walking bass, and the wheels of a train for a drum | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `timetable` | `music/timetable.ogg` | 90.00 s | yes | 36 | 120.00 | B minor | The same line on Arthur's board, 5/4: pizzicato, a wooden clock, muted brass from bar 17; two bars are one minute, the last beat before every full minute is empty | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bigtop` | `music/bigtop.ogg` | 96.00 s | yes | 120 | 150.00 | G major | A galop for the circus ring out of the middle of our song: piano, plucked bass, trumpet; the band leaves room for a drummer who is not there | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bigtop_drums` | `music/bigtop_drums.ogg` | 96.00 s | yes | 120 | 150.00 | G major | The same take, sample for sample, with the drummer: he answers every 16 bars and has the last beat | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `late_piano` | `music/late_piano.ogg` | 72.00 s | yes | 24 | 60.00 | D major | Off the air: the first line of our song a note at a time, left hand in tenths, waiting on A7 with the fourth | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `polka` | `music/polka.ogg` | 8.00 s | no | - | 120.00 | G major | Eight bars of a polka from an old record, tuba and clarinet; the needle jumps in bar 5 | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |

BPM values are exact: the 16th-note is a whole number of samples (nominal tempo nudged by < 0.3 %). In `line`, `timetable` and `polka` the tempo itself is exact instead: 90.000, 90.000 and 8.000 s; two bars of `timetable` are 300 ticks of the game.

## Sound effects

| id | file | duration | loop | description | origin |
|---|---|---|---|---|---|
| `punch_light` | `sfx/punch_light.ogg` | 0.250 s | no | Light jab impact: low thump, noise crack, pitch drop | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `punch_heavy` | `sfx/punch_heavy.ogg` | 0.450 s | no | Heavy punch: deeper thump, sub boom, crunchy crack | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `kick_light` | `sfx/kick_light.ogg` | 0.280 s | no | Light kick impact with short air slap | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `kick_heavy` | `sfx/kick_heavy.ogg` | 0.500 s | no | Heavy kick: long low thump and crunch | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `whiff` | `sfx/whiff.ogg` | 0.220 s | no | Missed attack: band-passed noise sweep | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `block` | `sfx/block.ogg` | 0.160 s | no | Blocked hit: short leathery/metallic click | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `perfect_guard` | `sfx/perfect_guard.ogg` | 0.900 s | no | Perfect guard: bright ringing ping | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `hurt_player` | `sfx/hurt_player.ogg` | 0.340 s | no | Player hurt: gritty downward pitch blip (abstract, no voice) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `hurt_enemy` | `sfx/hurt_enemy.ogg` | 0.280 s | no | Enemy hurt: lower, grittier downward blip | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `fall` | `sfx/fall.ogg` | 0.600 s | no | Body hits the ground with a small bounce | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `land` | `sfx/land.ogg` | 0.200 s | no | Landing from a jump: short thud with grit | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `footstep_a` | `sfx/footstep_a.ogg` | 0.090 s | no | Soft footstep scuff (variant A) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `footstep_b` | `sfx/footstep_b.ogg` | 0.090 s | no | Soft footstep scuff (variant B) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `jump` | `sfx/jump.ogg` | 0.240 s | no | Jump: rising chip blip with air | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `pickup` | `sfx/pickup.ogg` | 0.240 s | no | Item pickup: two quick rising chip notes | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `drop` | `sfx/drop.ogg` | 0.320 s | no | Item dropped: small thud and bounce | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `cash` | `sfx/cash.ogg` | 0.470 s | no | Money pickup: bright two-note coin chime | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `cash_big` | `sfx/cash_big.ogg` | 1.000 s | no | Big money pickup: coin cascade and final chime | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `purchase` | `sfx/purchase.ogg` | 0.600 s | no | Shop purchase: register click and chime | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `deny` | `sfx/deny.ogg` | 0.300 s | no | Not allowed / cannot afford: low two-note buzz | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `eat` | `sfx/eat.ogg` | 0.480 s | no | Eating: three crunchy bites | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `drink` | `sfx/drink.ogg` | 0.600 s | no | Drinking: three gulps | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `heal` | `sfx/heal.ogg` | 0.900 s | no | Health restored: rising sparkle arpeggio | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `level_up` | `sfx/level_up.ogg` | 1.200 s | no | Level up: rising pulse arpeggio with bell chord | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `weapon_hit_blunt` | `sfx/weapon_hit_blunt.ogg` | 0.400 s | no | Bat/pipe-wood blunt hit: thock and thump | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `weapon_hit_metal` | `sfx/weapon_hit_metal.ogg` | 0.600 s | no | Metal weapon hit: clang over impact | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `weapon_hit_chain` | `sfx/weapon_hit_chain.ogg` | 0.500 s | no | Chain hit: rattling links and impact | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `weapon_swing` | `sfx/weapon_swing.ogg` | 0.300 s | no | Heavy weapon swing whoosh | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `throw` | `sfx/throw.ogg` | 0.250 s | no | Throw release whoosh | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bottle_break` | `sfx/bottle_break.ogg` | 0.750 s | no | Glass bottle shatter | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crate_break` | `sfx/crate_break.ogg` | 0.750 s | no | Wooden crate smashed to splinters | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `metal_clang` | `sfx/metal_clang.ogg` | 0.850 s | no | Big ringing metal clang (barrels, poles) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tire_bounce` | `sfx/tire_bounce.ogg` | 0.420 s | no | Rubber tire bounce | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ui_move` | `sfx/ui_move.ogg` | 0.045 s | no | Menu cursor move tick | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ui_confirm` | `sfx/ui_confirm.ogg` | 0.110 s | no | Menu confirm: rising two-note blip | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ui_cancel` | `sfx/ui_cancel.ogg` | 0.100 s | no | Menu cancel: falling two-note blip | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ui_open` | `sfx/ui_open.ogg` | 0.100 s | no | Menu open: upward blip sweep | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ui_close` | `sfx/ui_close.ogg` | 0.090 s | no | Menu close: downward blip sweep | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `door` | `sfx/door.ogg` | 0.850 s | no | Door: latch click, creak, close thump | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `dialogue_blip` | `sfx/dialogue_blip.ogg` | 0.035 s | no | Dialogue text blip (per character) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `quest_update` | `sfx/quest_update.ogg` | 0.650 s | no | Quest updated: two-note chime | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `quest_complete` | `sfx/quest_complete.ogg` | 1.300 s | no | Quest complete: chime triad with warm swell | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `boss_intro` | `sfx/boss_intro.ogg` | 2.700 s | no | Boss intro: riser into low boom, brass cluster and gong | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ko` | `sfx/ko.ogg` | 1.250 s | no | Knockout: heavy hit, boom, echoes and bell ring | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `dizzy` | `sfx/dizzy.ogg` | 1.200 s | no | Dizzy/stunned: warbling circling tones | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `grab` | `sfx/grab.ogg` | 0.250 s | no | Grab: cloth swish and soft thud | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `slam` | `sfx/slam.ogg` | 0.650 s | no | Body slam: very heavy thump and rumble | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `shockwave` | `sfx/shockwave.ogg` | 1.000 s | no | Shockwave: low boom with expanding whoosh | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `whistle` | `sfx/whistle.ogg` | 0.800 s | no | Trilling whistle (police/referee style) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crate_fall` | `sfx/crate_fall.ogg` | 0.850 s | no | Crate falls and lands with a bounce | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `alarm` | `sfx/alarm.ogg` | 2.400 s | no | Two-tone alarm siren | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `dog_bark` | `sfx/dog_bark.ogg` | 0.550 s | no | Stylized synth dog bark (two woofs) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `splash` | `sfx/splash.ogg` | 0.850 s | no | Water splash with bubbles | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crowd_cheer` | `sfx/crowd_cheer.ogg` | 2.800 s | no | Abstract crowd cheer swell with claps | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `countdown_tick` | `sfx/countdown_tick.ogg` | 0.120 s | no | Countdown tick beep | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bus_horn` | `sfx/bus_horn.ogg` | 0.900 s | no | City bus horn honk | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `save` | `sfx/save.ogg` | 0.900 s | no | Game saved: soft rising chime | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `guard_break` | `sfx/guard_break.ogg` | 0.750 s | no | Guard broken: shatter, thump, falling tone | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `charge` | `sfx/charge.ogg` | 1.000 s | no | Charging power: rising tremolo sweep | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tell_heavy` | `sfx/tell_heavy.ogg` | 0.300 s | no | Tell: slow heavy attack that can be guarded (one rising whoosh) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tell_unblock` | `sfx/tell_unblock.ogg` | 0.400 s | no | Tell: attack that cannot be guarded (low double thump with a growl) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tell_break` | `sfx/tell_break.ogg` | 0.320 s | no | Tell: guard-breaking attack (bright rising metallic ring) | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `surf` | `sfx/surf.ogg` | 3.600 s | no | One wave: rises, breaks, runs out over small stones | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `gulls` | `sfx/gulls.ogg` | 2.900 s | no | Gulls: three cries and a farther one | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `applause` | `sfx/applause.ogg` | 2.950 s | no | A small crowd that means it: about twenty people clapping, each in their own tempo | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `striker_bell` | `sfx/striker_bell.ogg` | 1.950 s | no | The bell at the top of the high striker | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ride_motor` | `sfx/ride_motor.ogg` | 3.400 s | no | Old carousel starts to turn: relay, belt, gears picking up speed | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `chain_rattle` | `sfx/chain_rattle.ogg` | 1.150 s | no | Heavy chain rattles and settles | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ball_thud` | `sfx/ball_thud.ogg` | 1.350 s | no | The wrecking ball hits a pier: enormous but short | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `lamp_on` | `sfx/lamp_on.ogg` | 1.250 s | no | A big old bulb comes on: clunk, filament, hum | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `lamp_off` | `sfx/lamp_off.ogg` | 0.300 s | no | A string of lamps goes out: one soft click | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `organ_wheeze` | `sfx/organ_wheeze.ogg` | 1.700 s | no | The band organ draws breath, the pipes slide up to pitch | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `barrel_roll` | `sfx/barrel_roll.ogg` | 1.500 s | no | A wooden barrel rolls past over planks | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `foghorn` | `sfx/foghorn.ogg` | 3.700 s | no | Foghorn, far away and warm, with echoes across the water | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `desk_bell` | `sfx/desk_bell.ogg` | 1.200 s | no | Hotel reception bell, one crisp tap | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `stamp` | `sfx/stamp.ogg` | 0.340 s | no | Rubber stamp on paper | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `intercom` | `sfx/intercom.ogg` | 1.450 s | no | Two polite notes from a lobby loudspeaker | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `camera_flash` | `sfx/camera_flash.ogg` | 1.100 s | no | Photo booth: shutter, flash bulb, charging whine | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `paper_slide` | `sfx/paper_slide.ogg` | 1.500 s | no | Rolling archive shelf stops hard, sheets of paper come down | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `hammer` | `sfx/hammer.ogg` | 0.500 s | no | Hammer drives a nail into wood, near | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `hammer_far` | `sfx/hammer_far.ogg` | 1.450 s | no | Three hammer blows some streets away | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `nail` | `sfx/nail.ogg` | 0.500 s | no | A nail falls on stone | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `nail_squeal` | `sfx/nail_squeal.ogg` | 0.620 s | no | A nail is pulled out of old wood | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `board` | `sfx/board.ogg` | 0.700 s | no | A loose board lands on others | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `paper` | `sfx/paper.ogg` | 0.420 s | no | A sheet of paper is taken or handed over | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `page_turn` | `sfx/page_turn.ogg` | 0.460 s | no | A page is turned | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `cloth` | `sfx/cloth.ogg` | 0.800 s | no | A dust sheet is pulled off something large | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `creak` | `sfx/creak.ogg` | 0.620 s | no | Old wood creaks | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `door_creak` | `sfx/door_creak.ogg` | 1.100 s | no | A door opens slowly | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `door_slam` | `sfx/door_slam.ogg` | 0.700 s | no | A door falls shut | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `gate_squeal` | `sfx/gate_squeal.ogg` | 1.450 s | no | The iron gate of the Midway opens after nine years | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bolt_drop` | `sfx/bolt_drop.ogg` | 0.900 s | no | An iron bolt falls on boards | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `gate_fold` | `sfx/gate_fold.ogg` | 0.850 s | no | A folding brass gate runs shut | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `car_door` | `sfx/car_door.ogg` | 0.500 s | no | The door of the incline car closes | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `car_bell` | `sfx/car_bell.ogg` | 1.300 s | no | The conductor rings twice | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `car_jerk` | `sfx/car_jerk.ogg` | 0.800 s | no | The incline car starts with a jerk | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `car_pass` | `sfx/car_pass.ogg` | 1.450 s | no | The other car goes by | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bus_arrive` | `sfx/bus_arrive.ogg` | 5.200 s | no | The 6:15 comes down Kettle Street and stops | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bus_door` | `sfx/bus_door.ogg` | 1.250 s | no | Its door folds open, or shut | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bus_leave` | `sfx/bus_leave.ogg` | 4.600 s | no | It pulls away without anybody | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `click` | `sfx/click.ogg` | 0.090 s | no | A small switch | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `lock_click` | `sfx/lock_click.ogg` | 0.240 s | no | A lock turns | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `clack` | `sfx/clack.ogg` | 0.140 s | no | Wood on wood, small | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `finger_snap` | `sfx/finger_snap.ogg` | 0.200 s | no | Somebody snaps their fingers | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `knock` | `sfx/knock.ogg` | 0.750 s | no | Three knocks on a door | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `door_bell` | `sfx/door_bell.ogg` | 1.100 s | no | The bell above a shop door | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `lift_bell` | `sfx/lift_bell.ogg` | 1.350 s | no | The lift has arrived | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `lift_button` | `sfx/lift_button.ogg` | 0.340 s | no | A lift button lights up | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `phone_ring` | `sfx/phone_ring.ogg` | 1.400 s | no | One ring of an old telephone | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `phone_click` | `sfx/phone_click.ogg` | 0.400 s | no | The receiver is put down | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `radio` | `sfx/radio.ogg` | 1.100 s | no | A radio is switched on and finds its station | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `radio_static` | `sfx/radio_static.ogg` | 1.200 s | no | Static swallows the programme | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `breaker` | `sfx/breaker.ogg` | 0.950 s | no | A big switch in a breaker box is thrown: spark and hum | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `breaker_off` | `sfx/breaker_off.ogg` | 0.800 s | no | The current goes away | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `valve` | `sfx/valve.ogg` | 0.750 s | no | A valve is opened: squeal and hiss | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `jet_shimmer` | `sfx/jet_shimmer.ogg` | 1.150 s | no | A jet of the fountain stands up | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `fountain_cough` | `sfx/fountain_cough.ogg` | 1.100 s | no | The fountain coughs three times | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `golf_hit` | `sfx/golf_hit.ogg` | 0.400 s | no | A golf ball leaves | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ball_stops` | `sfx/ball_stops.ogg` | 0.800 s | no | The wrecking ball is held by its chain | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `windows_on` | `sfx/windows_on.ogg` | 0.550 s | no | Forty lamps go on in the same second | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `windows_off` | `sfx/windows_off.ogg` | 0.550 s | no | Forty lamps go off in the same second | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bottle_clink` | `sfx/bottle_clink.ogg` | 0.550 s | no | Milk bottles knock together | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tin_hit` | `sfx/tin_hit.ogg` | 0.500 s | no | A tin duck falls over | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `shred` | `sfx/shred.ogg` | 0.900 s | no | A sheet of paper goes through the shredder | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bat_crack` | `sfx/bat_crack.ogg` | 0.600 s | no | An aluminium bat meets a ball | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `bat_tap` | `sfx/bat_tap.ogg` | 0.260 s | no | The bat taps the boards | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `plates` | `sfx/plates.ogg` | 1.350 s | no | A rack of china plates goes down, the last one spins | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `siren` | `sfx/siren.ogg` | 1.450 s | no | The hand siren of a fair stall: somebody has won | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `wood_knock` | `sfx/wood_knock.ogg` | 0.200 s | no | A ladder is set down on boards | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `coin` | `sfx/coin.ogg` | 0.350 s | no | A coin changes hands | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `slippers` | `sfx/slippers.ogg` | 0.300 s | no | Felt slippers on a pavement | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `cabin_creak` | `sfx/cabin_creak.ogg` | 1.200 s | no | A gondola of the wheel sways on its bolt | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `cart` | `sfx/cart.ogg` | 0.800 s | no | Two dodgems bump into each other | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `chain_rise` | `sfx/chain_rise.ogg` | 1.400 s | no | The crane winds its chain in | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `whoosh` | `sfx/whoosh.ogg` | 0.420 s | no | Something light goes through the air | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tape_runout` | `sfx/tape_runout.ogg` | 13.320 s | no | The tape runs on after the song, and somebody presses the key | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ours` | `sfx/ours.ogg` | 1.500 s | no | A stamp the size of a street, and a warm chord | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `surf_loop` | `sfx/surf_loop.ogg` | 12.000 s | yes | Seamless gentle sea under a pier: three unequal waves, water at the piles | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `fountain_loop` | `sfx/fountain_loop.ogg` | 10.000 s | yes | Seamless large fountain, a little too perfect: every jet exactly on time | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `wind_loop` | `sfx/wind_loop.ogg` | 10.000 s | yes | Seamless wind around the top of the wheel | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `rain_loop` | `sfx/rain_loop.ogg` | 10.000 s | yes | Seamless rain ambience loop with drips | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `street_loop` | `sfx/street_loop.ogg` | 10.000 s | yes | Seamless city ambience: distant traffic, murmur, passing cars | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `industrial_loop` | `sfx/industrial_loop.ogg` | 10.000 s | yes | Seamless factory ambience: hum, press thumps, steam, clinks | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `neon_buzz_loop` | `sfx/neon_buzz_loop.ogg` | 6.000 s | yes | Seamless neon-sign hum with flicker crackles | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crowd_murmur_loop` | `sfx/crowd_murmur_loop.ogg` | 8.000 s | yes | Seamless murmur of a tent full of people, a cough, a chair | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crowd_clap_loop` | `sfx/crowd_clap_loop.ogg` | 4.000 s | yes | Seamless: sixty people clap along, two beats a second | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `crowd_ooh` | `sfx/crowd_ooh.ogg` | 1.200 s | no | The whole tent says ooh, up a third | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `drum_roll` | `sfx/drum_roll.ogg` | 3.200 s | no | A snare roll that swells and stops dead | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tuna_slap` | `sfx/tuna_slap.ogg` | 0.350 s | no | A blow with a wet fish | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `piano_run` | `sfx/piano_run.ogg` | 1.000 s | no | A thumb nail over all the white keys, down and up | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `piano_drop` | `sfx/piano_drop.ogg` | 2.400 s | no | A piano comes down; one high string takes its time | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `spring` | `sfx/spring.ogg` | 0.600 s | no | A trampoline | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `gong_soft` | `sfx/gong_soft.ogg` | 4.000 s | no | A gong with a felt beater: the end of a stop | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `flap_board` | `sfx/flap_board.ogg` | 0.900 s | no | The letters of a station board turn over | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `door_iron` | `sfx/door_iron.ogg` | 0.800 s | no | An iron door rattles up to its stop | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `shutter_rise` | `sfx/shutter_rise.ogg` | 2.400 s | no | A shutter goes up: five slats, a chain, a brass stop; the first 0.9 s are the jam | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tube_whoosh` | `sfx/tube_whoosh.ogg` | 1.400 s | no | A capsule in a brass tube | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `ticket_punch` | `sfx/ticket_punch.ogg` | 0.120 s | no | A ticket is punched | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `salt_step` | `sfx/salt_step.ogg` | 0.180 s | no | A step on salt | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `icicle` | `sfx/icicle.ogg` | 0.900 s | no | An icicle of salt lets go, falls and breaks; one piece is an A | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `whale` | `sfx/whale.ogg` | 5.000 s | no | Something large on the other side of the tunnel wall | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `train_horn` | `sfx/train_horn.ogg` | 2.200 s | no | The horn of Number 9: a D major chord, not quite together | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `fingers` | `sfx/fingers.ogg` | 10.900 s | no | Four fingers on wood, eight bars of 3/4 at 132, complete; stopped at 10.45 s the last beat is missing | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `beat_last` | `sfx/beat_last.ogg` | 0.700 s | no | One brush on one snare: the last beat | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `meow` | `sfx/meow.ogg` | 0.600 s | no | One cat, offended | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tuba_blat` | `sfx/tuba_blat.ogg` | 0.800 s | no | A tuba whose lips give way | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `handcar_loop` | `sfx/handcar_loop.ogg` | 1.875 s | yes | Seamless handcar on rails: exactly one bar of `line` | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `water_low` | `sfx/water_low.ogg` | 16.000 s | yes | Seamless slow water under a vault; four drops in four buckets every 8 s | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `purr` | `sfx/purr.ogg` | 2.000 s | yes | Seamless purring; slower it snores | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |
| `tunnel_radio` | `sfx/tunnel_radio.ogg` | 4.000 s | yes | Seamless air of a small loudspeaker in a tiled hall: hiss, mains, a second speaker 90 ms away | procedurally synthesized by tools/audio/gen_audio.py, original, project-owned |

## Level report (measured from the decoded OGG files)

Peak = sample peak dBFS, RMS = whole-file RMS dBFS, LUFS = integrated loudness for loops / max momentary (300 ms) loudness for one-shots, Seam = |last-first sample| jump divided by the 99th-percentile sample-to-sample step (values around 1 or below mean the loop point is inaudible).

| id | type | peak dBFS | RMS dBFS | LUFS | seam | size KB |
|---|---|---|---|---|---|---|
| `title` | music | -3.07 | -18.84 | -16.0 | 0.33 | 952 |
| `old_quarter` | music | -4.05 | -18.17 | -16.0 | 0.42 | 1270 |
| `canal_market` | music | -3.28 | -17.83 | -16.0 | 0.07 | 1101 |
| `ironworks` | music | -2.76 | -18.64 | -16.1 | 0.14 | 1267 |
| `neon_mile` | music | -2.69 | -18.20 | -16.0 | 0.13 | 1233 |
| `floodgate` | music | -2.75 | -18.12 | -16.0 | 0.47 | 1196 |
| `warehouse` | music | -2.37 | -18.06 | -16.0 | 0.13 | 1330 |
| `underline` | music | -1.71 | -18.07 | -16.0 | 0.04 | 1425 |
| `safe_hub` | music | -3.30 | -18.73 | -16.9 | 0.15 | 1091 |
| `boss` | music | -3.85 | -17.75 | -16.0 | 0.64 | 1062 |
| `rook` | music | -2.19 | -17.88 | -16.0 | 0.51 | 1377 |
| `setback` | music | -6.07 | -19.28 | -18.0 | 0.10 | 601 |
| `ending` | music | -3.40 | -18.23 | -16.0 | 0.80 | 1469 |
| `walk_me_west` | music | -4.80 | -19.15 | -16.9 | 0.10 | 1458 |
| `walk_me_west_piano` | music | -2.68 | -19.97 | -17.4 | 0.02 | 1292 |
| `fair` | music | -2.54 | -18.74 | -16.0 | 0.52 | 1179 |
| `boardwalk` | music | -2.31 | -17.56 | -16.0 | 0.09 | 1231 |
| `uptown` | music | -2.91 | -18.25 | -16.0 | 0.22 | 1343 |
| `crane` | music | -1.93 | -17.38 | -15.6 | 0.19 | 1307 |
| `victory` | music | -4.33 | -19.80 | -14.0 | - | 71 |
| `defeat` | music | -7.00 | -20.29 | -16.2 | - | 81 |
| `line` | music | -2.97 | -18.91 | -17.0 | 0.35 | 1149 |
| `timetable` | music | -1.18 | -19.35 | -16.7 | 0.12 | 1202 |
| `bigtop` | music | -3.69 | -19.37 | -17.0 | 0.04 | 1480 |
| `bigtop_drums` | music | -1.78 | -17.79 | -15.8 | 0.12 | 1533 |
| `late_piano` | music | -3.97 | -22.92 | -18.4 | 0.01 | 785 |
| `polka` | music | -4.87 | -19.69 | -14.3 | - | 114 |
| `punch_light` | sfx | -1.26 | -11.44 | -13.9 | - | 5 |
| `punch_heavy` | sfx | -1.19 | -9.18 | -11.2 | - | 7 |
| `kick_light` | sfx | -1.12 | -11.11 | -13.4 | - | 6 |
| `kick_heavy` | sfx | -1.37 | -8.53 | -11.0 | - | 7 |
| `whiff` | sfx | -4.86 | -19.59 | -18.3 | - | 6 |
| `block` | sfx | -1.19 | -13.66 | -16.8 | - | 5 |
| `perfect_guard` | sfx | -5.25 | -20.57 | -14.0 | - | 8 |
| `hurt_player` | sfx | -3.10 | -14.85 | -14.1 | - | 8 |
| `hurt_enemy` | sfx | -6.49 | -14.43 | -15.0 | - | 7 |
| `fall` | sfx | -2.15 | -11.95 | -12.9 | - | 9 |
| `land` | sfx | -2.47 | -12.88 | -17.0 | - | 6 |
| `footstep_a` | sfx | -3.68 | -17.79 | -24.0 | - | 5 |
| `footstep_b` | sfx | -3.12 | -17.64 | -24.0 | - | 5 |
| `jump` | sfx | -5.06 | -17.01 | -18.0 | - | 7 |
| `pickup` | sfx | -6.78 | -18.55 | -17.1 | - | 6 |
| `drop` | sfx | -1.65 | -18.12 | -19.0 | - | 6 |
| `cash` | sfx | -8.53 | -20.46 | -16.0 | - | 6 |
| `cash_big` | sfx | -8.12 | -20.40 | -15.1 | - | 12 |
| `purchase` | sfx | -6.92 | -19.79 | -15.0 | - | 7 |
| `deny` | sfx | -11.86 | -16.23 | -17.0 | - | 8 |
| `eat` | sfx | -1.21 | -18.81 | -16.3 | - | 8 |
| `drink` | sfx | -7.72 | -17.56 | -17.0 | - | 8 |
| `heal` | sfx | -7.23 | -20.16 | -16.0 | - | 14 |
| `level_up` | sfx | -4.36 | -18.94 | -14.0 | - | 14 |
| `weapon_hit_blunt` | sfx | -1.64 | -11.17 | -12.0 | - | 6 |
| `weapon_hit_metal` | sfx | -4.23 | -13.85 | -12.0 | - | 8 |
| `weapon_hit_chain` | sfx | -1.44 | -14.07 | -12.1 | - | 9 |
| `weapon_swing` | sfx | -4.10 | -18.10 | -17.3 | - | 7 |
| `throw` | sfx | -4.86 | -19.74 | -18.3 | - | 7 |
| `bottle_break` | sfx | -3.32 | -20.13 | -13.1 | - | 9 |
| `crate_break` | sfx | -2.36 | -15.31 | -12.1 | - | 9 |
| `metal_clang` | sfx | -8.18 | -14.84 | -13.0 | - | 9 |
| `tire_bounce` | sfx | -4.45 | -14.10 | -14.0 | - | 6 |
| `ui_move` | sfx | -2.84 | -16.43 | -22.1 | - | 4 |
| `ui_confirm` | sfx | -6.12 | -17.49 | -20.1 | - | 5 |
| `ui_cancel` | sfx | -9.43 | -16.00 | -21.0 | - | 5 |
| `ui_open` | sfx | -5.53 | -16.98 | -21.2 | - | 5 |
| `ui_close` | sfx | -6.07 | -17.21 | -21.2 | - | 5 |
| `door` | sfx | -1.67 | -17.83 | -15.9 | - | 11 |
| `dialogue_blip` | sfx | -7.16 | -14.82 | -24.0 | - | 5 |
| `quest_update` | sfx | -7.95 | -19.45 | -17.0 | - | 6 |
| `quest_complete` | sfx | -3.74 | -20.02 | -15.0 | - | 15 |
| `boss_intro` | sfx | -1.45 | -17.18 | -12.6 | - | 27 |
| `ko` | sfx | -1.28 | -15.12 | -12.5 | - | 11 |
| `dizzy` | sfx | -14.31 | -23.11 | -19.2 | - | 16 |
| `grab` | sfx | -1.27 | -16.91 | -17.4 | - | 6 |
| `slam` | sfx | -1.40 | -9.85 | -11.0 | - | 9 |
| `shockwave` | sfx | -3.72 | -13.50 | -12.0 | - | 13 |
| `whistle` | sfx | -13.19 | -20.87 | -17.2 | - | 12 |
| `crate_fall` | sfx | -2.29 | -15.98 | -14.0 | - | 10 |
| `alarm` | sfx | -13.83 | -17.80 | -17.0 | - | 26 |
| `dog_bark` | sfx | -8.39 | -17.26 | -15.0 | - | 8 |
| `splash` | sfx | -2.36 | -21.42 | -15.3 | - | 12 |
| `crowd_cheer` | sfx | -4.65 | -20.00 | -16.2 | - | 32 |
| `countdown_tick` | sfx | -1.45 | -17.03 | -20.6 | - | 5 |
| `bus_horn` | sfx | -11.39 | -16.95 | -16.1 | - | 13 |
| `save` | sfx | -9.02 | -20.39 | -17.0 | - | 10 |
| `guard_break` | sfx | -1.45 | -15.24 | -12.1 | - | 10 |
| `charge` | sfx | -5.60 | -18.71 | -16.1 | - | 15 |
| `tell_heavy` | sfx | -6.98 | -18.21 | -18.1 | - | 7 |
| `tell_unblock` | sfx | -1.69 | -12.31 | -13.0 | - | 7 |
| `tell_break` | sfx | -3.20 | -17.34 | -15.1 | - | 8 |
| `surf` | sfx | -7.65 | -25.68 | -18.2 | - | 39 |
| `gulls` | sfx | -14.41 | -29.14 | -21.1 | - | 29 |
| `applause` | sfx | -3.47 | -21.54 | -17.2 | - | 36 |
| `striker_bell` | sfx | -3.64 | -21.84 | -14.0 | - | 11 |
| `ride_motor` | sfx | -7.51 | -17.96 | -16.0 | - | 35 |
| `chain_rattle` | sfx | -3.32 | -21.29 | -15.1 | - | 16 |
| `ball_thud` | sfx | -2.15 | -10.46 | -9.1 | - | 12 |
| `lamp_on` | sfx | -4.96 | -19.90 | -17.0 | - | 9 |
| `lamp_off` | sfx | -1.86 | -22.25 | -23.0 | - | 5 |
| `organ_wheeze` | sfx | -6.96 | -22.87 | -18.2 | - | 21 |
| `barrel_roll` | sfx | -2.41 | -18.67 | -14.1 | - | 18 |
| `foghorn` | sfx | -10.48 | -22.31 | -19.0 | - | 20 |
| `desk_bell` | sfx | -9.84 | -24.78 | -17.0 | - | 7 |
| `stamp` | sfx | -2.14 | -12.72 | -14.0 | - | 7 |
| `intercom` | sfx | -10.57 | -23.06 | -18.9 | - | 17 |
| `camera_flash` | sfx | -2.52 | -20.03 | -15.1 | - | 8 |
| `paper_slide` | sfx | -2.16 | -21.10 | -15.2 | - | 17 |
| `hammer` | sfx | -1.62 | -15.78 | -14.0 | - | 8 |
| `hammer_far` | sfx | -11.07 | -26.26 | -24.0 | - | 13 |
| `nail` | sfx | -10.80 | -29.49 | -24.0 | - | 7 |
| `nail_squeal` | sfx | -8.55 | -21.57 | -18.2 | - | 10 |
| `board` | sfx | -3.25 | -17.63 | -15.0 | - | 7 |
| `paper` | sfx | -11.64 | -26.72 | -22.3 | - | 7 |
| `page_turn` | sfx | -9.13 | -26.21 | -22.2 | - | 8 |
| `cloth` | sfx | -7.85 | -23.13 | -18.2 | - | 11 |
| `creak` | sfx | -8.05 | -22.07 | -20.2 | - | 11 |
| `door_creak` | sfx | -9.01 | -22.96 | -20.2 | - | 19 |
| `door_slam` | sfx | -1.73 | -14.23 | -13.0 | - | 10 |
| `gate_squeal` | sfx | -5.19 | -20.24 | -17.0 | - | 19 |
| `bolt_drop` | sfx | -3.21 | -21.30 | -17.0 | - | 8 |
| `gate_fold` | sfx | -4.92 | -22.13 | -18.1 | - | 10 |
| `car_door` | sfx | -3.59 | -17.49 | -17.0 | - | 6 |
| `car_bell` | sfx | -9.94 | -25.01 | -19.0 | - | 8 |
| `car_jerk` | sfx | -2.47 | -14.71 | -14.0 | - | 10 |
| `car_pass` | sfx | -5.01 | -22.53 | -16.2 | - | 18 |
| `bus_arrive` | sfx | -7.89 | -17.97 | -17.1 | - | 61 |
| `bus_door` | sfx | -6.57 | -23.16 | -19.2 | - | 12 |
| `bus_leave` | sfx | -8.92 | -18.62 | -17.1 | - | 50 |
| `click` | sfx | -2.38 | -21.28 | -24.3 | - | 5 |
| `lock_click` | sfx | -1.79 | -19.47 | -20.4 | - | 6 |
| `clack` | sfx | -1.98 | -17.29 | -20.1 | - | 5 |
| `finger_snap` | sfx | -1.80 | -20.82 | -20.4 | - | 6 |
| `knock` | sfx | -3.44 | -18.28 | -17.0 | - | 10 |
| `door_bell` | sfx | -13.14 | -27.92 | -20.0 | - | 9 |
| `lift_bell` | sfx | -12.99 | -25.49 | -19.0 | - | 9 |
| `lift_button` | sfx | -11.50 | -23.80 | -23.0 | - | 5 |
| `phone_ring` | sfx | -8.68 | -21.64 | -18.0 | - | 22 |
| `phone_click` | sfx | -5.06 | -21.69 | -21.0 | - | 6 |
| `radio` | sfx | -10.49 | -27.37 | -22.2 | - | 15 |
| `radio_static` | sfx | -9.89 | -26.97 | -22.2 | - | 16 |
| `breaker` | sfx | -1.39 | -16.12 | -12.0 | - | 8 |
| `breaker_off` | sfx | -1.88 | -16.31 | -14.0 | - | 12 |
| `valve` | sfx | -7.37 | -26.77 | -20.3 | - | 12 |
| `jet_shimmer` | sfx | -8.96 | -26.76 | -19.3 | - | 15 |
| `fountain_cough` | sfx | -5.25 | -22.83 | -17.2 | - | 12 |
| `golf_hit` | sfx | -2.11 | -23.95 | -19.9 | - | 7 |
| `ball_stops` | sfx | -4.52 | -16.09 | -13.0 | - | 8 |
| `windows_on` | sfx | -4.48 | -22.81 | -20.1 | - | 7 |
| `windows_off` | sfx | -3.36 | -23.17 | -21.1 | - | 6 |
| `bottle_clink` | sfx | -8.03 | -24.66 | -19.1 | - | 7 |
| `tin_hit` | sfx | -1.81 | -19.87 | -17.2 | - | 6 |
| `shred` | sfx | -10.38 | -20.42 | -17.2 | - | 12 |
| `bat_crack` | sfx | -4.99 | -17.07 | -13.0 | - | 9 |
| `bat_tap` | sfx | -3.24 | -20.77 | -21.0 | - | 5 |
| `plates` | sfx | -4.15 | -24.28 | -15.1 | - | 13 |
| `siren` | sfx | -8.94 | -19.56 | -18.0 | - | 20 |
| `wood_knock` | sfx | -1.98 | -16.33 | -19.0 | - | 5 |
| `coin` | sfx | -13.26 | -24.73 | -21.1 | - | 6 |
| `slippers` | sfx | -10.26 | -25.62 | -23.2 | - | 7 |
| `cabin_creak` | sfx | -12.66 | -25.86 | -23.0 | - | 11 |
| `cart` | sfx | -3.63 | -17.40 | -15.0 | - | 8 |
| `chain_rise` | sfx | -6.32 | -16.04 | -16.1 | - | 22 |
| `whoosh` | sfx | -8.92 | -23.99 | -20.2 | - | 8 |
| `tape_runout` | sfx | -2.40 | -32.34 | -20.0 | - | 137 |
| `ours` | sfx | -1.73 | -18.88 | -14.0 | - | 19 |
| `surf_loop` | sfx | -8.97 | -27.48 | -27.2 | 0.12 | 119 |
| `fountain_loop` | sfx | -14.52 | -29.46 | -27.2 | 0.35 | 99 |
| `wind_loop` | sfx | -13.74 | -28.35 | -28.2 | 0.56 | 101 |
| `rain_loop` | sfx | -15.28 | -29.26 | -26.2 | 0.27 | 105 |
| `street_loop` | sfx | -12.60 | -27.44 | -27.2 | 0.03 | 102 |
| `industrial_loop` | sfx | -9.07 | -24.15 | -25.1 | 0.20 | 102 |
| `neon_buzz_loop` | sfx | -16.08 | -27.98 | -28.0 | 1.94 | 68 |
| `crowd_murmur_loop` | sfx | -14.23 | -27.33 | -28.0 | 0.14 | 62 |
| `crowd_clap_loop` | sfx | -5.51 | -25.72 | -24.2 | 0.22 | 39 |
| `crowd_ooh` | sfx | -4.69 | -20.72 | -17.0 | - | 15 |
| `drum_roll` | sfx | -7.85 | -24.43 | -17.1 | - | 34 |
| `tuna_slap` | sfx | -1.28 | -13.70 | -13.7 | - | 7 |
| `piano_run` | sfx | -7.17 | -21.09 | -18.0 | - | 13 |
| `piano_drop` | sfx | -1.90 | -20.10 | -14.5 | - | 16 |
| `spring` | sfx | -5.28 | -18.70 | -16.9 | - | 6 |
| `gong_soft` | sfx | -5.38 | -23.96 | -18.0 | - | 29 |
| `flap_board` | sfx | -7.80 | -22.02 | -20.1 | - | 14 |
| `door_iron` | sfx | -6.63 | -16.73 | -15.0 | - | 11 |
| `shutter_rise` | sfx | -5.52 | -18.73 | -16.0 | - | 26 |
| `tube_whoosh` | sfx | -9.51 | -25.01 | -19.2 | - | 17 |
| `ticket_punch` | sfx | -1.87 | -17.12 | -20.1 | - | 5 |
| `salt_step` | sfx | -7.23 | -23.22 | -24.2 | - | 6 |
| `icicle` | sfx | -4.26 | -22.64 | -17.0 | - | 9 |
| `whale` | sfx | -9.21 | -23.70 | -20.0 | - | 15 |
| `train_horn` | sfx | -4.29 | -17.81 | -15.0 | - | 26 |
| `fingers` | sfx | -5.70 | -25.78 | -20.9 | - | 52 |
| `beat_last` | sfx | -2.42 | -21.88 | -17.2 | - | 11 |
| `meow` | sfx | -12.07 | -18.33 | -16.9 | - | 10 |
| `tuba_blat` | sfx | -7.20 | -15.33 | -16.0 | - | 14 |
| `handcar_loop` | sfx | -6.00 | -24.33 | -26.0 | 0.68 | 22 |
| `water_low` | sfx | -12.60 | -27.59 | -28.0 | 0.26 | 143 |
| `purr` | sfx | -10.36 | -24.97 | -26.0 | 0.12 | 22 |
| `tunnel_radio` | sfx | -18.23 | -31.09 | -30.2 | 0.29 | 43 |

Verification: all checks passed (format, channels, sample rate, whole-bar loop lengths, loop seams, peaks <= -1 dBFS, SFX length limits).
