extends "res://tests/act4_base.gd"
## The coffee at four in the morning and the last fight (scripts/act4/crane.gd, boss_crane.gd).
## The parts bot_* play the whole fight as a player with one button does, or as the campaign's bot does: they measure whether it can
## be won and how long it takes.

## bot_campaign16 is the level a player has at this point; bot_* otherwise play at level 14, the lowest the act is made for.
const PARTS := ["four", "horn", "intro", "skip", "drop", "pause", "clock", "sweep", "bell", "dark", "roll", "out", "eleven", "alone",
	"retry1", "retry2", "retry3", "retry4", "closed", "hub", "load", "morning", "numbers", "bot_punch", "bot_kick", "bot_campaign", "bot_campaign16", "bot_relaxed", "wound", "phone"]
const DAWN := "a4_sunrise"

func brain():
	for a in room().actors:
		if a is Boss and a.boss_id == "georgina":
			return a.brain
	return null

func rig() -> Node2D:
	return Act4.parts["crane"].rig

func lamps() -> int:
	var n := 0
	for i in range(1, 13):
		n += 1 if GameState.has_flag("a4_lamp%d" % i) else 0
	return n

## The fight from its first ring on, without the boxes. opts as in start().
func begin(phase: int = 1, flags: Array = [], opts: Dictionary = {}) -> void:
	var fl := ["a4_four_seen", "georgina_intro_seen"]
	if phase >= 2:
		fl.append("a4_ball_p2")
	if phase >= 3:
		fl.append_array(["a4_ball_p3", "a4_dark"])
	await start("bw_wheel", "x:700" if phase == 1 else ("x:960" if phase == 2 else "x:1400"), DAWN, fl + flags, opts)
	if phase == 1:
		await walk(550)
	await until(func(): return room().boss_active and brain() != null and brain().part != null, 300)

func mode() -> String:
	var b = brain()
	return b.mode if b != null else "gone"

func until_mode(m: String, limit: int = 900) -> bool:
	return await until(func(): return mode() == m, limit)

## Ends an opening the quick way: a blow worth `raw`.
func strike(raw: float = 900.0) -> int:
	var b: Boss = brain().b
	var before := b.hp
	b.receive_hit(nico(), {"power": 1, "kb": 200, "launch": 200, "knockdown": true, "hitstun": 20}, raw, 1)
	return before - b.hp

# ---------------------------------------------------------------- four in the morning
func _four() -> void:
	await start("bw_midway", "x:1240", DAWN, ["-a4_four_seen"])
	nico().hp = 20
	god = false
	check(await until(func(): return Story.busy, 120), "four: the scene starts by itself")
	check(room().npcs.filter(func(n): return str(n.npc_id).begins_with("patron")).size() == 18, "four: eighteen patrons asleep")
	check(await until(func(): return w.dialogue.active, 900), "four: they talk")
	check(absf(nico().position.x - 1240.0) < 2.0 and absf(npc("tess").position.x - 1262.0) < 2.0, "four: he and she stand by the urn")
	check(nico().hp == nico().max_hp, "four: the coffee gives him all his health back")
	check(GameState.has_flag("a4_four_seen"), "four: the flag is set before the first box")
	check(await quiet_moment(2400), "four: it ends")
	god = true
	check(npc("tess").mode == "batter" and npc("tess").held == "bat", "four: Tess comes along with her bat")
	check(npc("dot").talkable and nico().scripted_anim == "" and nico().get_node_or_null("PaperCup") == null, "four: Dot pours on, the cups are gone")
	check(not room().cutscene and nico().control_enabled, "four: control is his")
	check(await talk("dot"), "four: Dot can be talked to")
	await close_and_load()
	check(room().room_id == "bw_midway" and not Story.busy and npc("tess") != null and npc("tess").mode == "batter", "four: after a restart Tess is still there")

func _horn() -> void:
	await start("bw_midway", "x:620", DAWN, ["a4_four_seen"])
	check(await walk(300, 900), "horn: he walks on to x 300")
	check(Act4.parts["crane"].horn_heard, "horn: it was heard at x 420")
	await quiet_moment()
	await walk(-40, 900)
	check(await until(func(): return room() and room().room_id == "bw_carousel", 400), "horn: the way west is open")
	await quiet_moment()
	check(npc("tess") != null and npc("tess").mode == "batter", "horn: Tess is with him on the carousel")

# ---------------------------------------------------------------- the beginning
func _intro() -> void:
	await start("bw_wheel", "east", DAWN, ["a4_four_seen"])
	check(npc("eli") != null, "intro: Eli stands at his lever")
	check(await walk(600), "intro: he walks west")
	act("move_left", true)
	check(await until(func(): return room().cutscene, 240), "intro: she comes at x 560")
	act("move_left", false)
	check(await until(func(): return w.dialogue.active, 900), "intro: she talks")
	check(absf(rig().cab_x - 262.0) < 3.0, "intro: the cab stands between two lamp posts, at x 262")
	check(room().actor_for("georgina") is NPC, "intro: the lady talks, not the ball")
	check(absf(nico().position.x - 520.0) < 3.0 and absf(npc("tess").position.x - 560.0) < 3.0, "intro: they stand and look up")
	check(await until(func(): return not room().cutscene and room().boss_active, 1200), "intro: the fight begins")
	check(room().exits_locked and room().lock_reason == "If you leave, so do the lamps.", "intro: the way out is shut, in her words (%s)" % room().lock_reason)
	var over := 0
	while mode() != "follow" and over < 400:
		check(room().hazards.is_empty() or w.hud.card_t <= 0.0, "intro: no ring under her name")
		await frames(1)
		over += 1
	check(mode() == "follow" and w.hud.card_t <= 0.0, "intro: her name has gone, the first ring is on the ground (%d ticks)" % over)
	check(room().hazards.size() == 1, "intro: whoever plays by the marks can see it")
	check(GameState.has_flag("georgina_intro_seen") and Audio.current_music() == "crane", "intro: seen, and her music plays (%s)" % Audio.current_music())
	check(room().arena == Vector2(40, 1000), "intro: the first range (%s)" % room().arena)

func _skip() -> void:
	await start("bw_wheel", "x:700", DAWN, ["a4_four_seen"])
	auto_dialogue = false
	act("move_left", true)
	await until(func(): return w.dialogue.active, 900)
	act("move_left", false)
	for i in 400:
		if room().boss_active and not room().cutscene:
			break
		await tap("ui_accept", 1)
	check(room().boss_active and nico().control_enabled and nico().scripted_anim == "", "skip: tapped through, the fight runs")
	# and with the skip button
	for row in [["bw_midway", "x:1240", ["-a4_four_seen"]], ["bw_wheel", "x:700", ["a4_four_seen"]]]:
		await start(row[0], row[1], DAWN, row[2])
		if row[0] == "bw_wheel":
			act("move_left", true)
		check(await until(func(): return w.dialogue.active, 900), "skip: %s talks" % row[0])
		act("move_left", false)
		await tap("ui_cancel", 2)
		check(await until(func(): return not room().cutscene and not w.dialogue.active and nico().control_enabled, 240), "skip: %s goes on at once" % row[0])
	auto_dialogue = true

# ---------------------------------------------------------------- phase 1
func _drop() -> void:
	await begin()
	var b: Boss = brain().b
	check(await until_mode("follow", 200), "drop: a ring")
	check(b.lying and not b.is_hittable(), "drop: nobody reaches the ball in the air")
	var ring: LaneHazard = brain().ring
	check(ring.warn - ring.lock == 54 and ring.lock == 54, "drop: 54 ticks following, 54 red (%d, %d)" % [ring.warn - ring.lock, ring.lock])
	check(await until_mode("red", 600), "drop: it turns red")
	check(room().token_cap == 0, "drop: no man starts while it is red")
	var where := ring.position
	check(where.distance_to(nico().position) < 6.0, "drop: right under him")
	put(where.x, where.y + 24)
	var hp0 := nico().hp
	god = false
	check(await until_mode("stuck", 90), "drop: it lands")
	await frames(8)
	check(nico().hp == hp0, "drop: a step to the side is enough")
	check(b.position.distance_to(where) < 1.0 and b.z == 0.0 and room().token_cap == 1, "drop: it sticks where the ring was")
	check(b.is_hittable(), "drop: now it can be hit")
	# with his own hands
	nico().position = where + Vector2(-26, 2)
	nico().facing = 1
	var before := b.hp
	for i in 5:
		await tap("punch")
		await frames(9)
	check(b.hp < before and b.position.distance_to(where) < 1.0 and mode() == "stuck", "drop: his punches count and do not move it (%d)" % (before - b.hp))
	strike(4000)
	check(before - b.hp == int(ceil(b.max_hp * 0.25)), "drop: one opening costs it a quarter at most (%d of %d)" % [before - b.hp, b.max_hp])
	check(await until_mode("follow", 240), "drop: up again")
	god = true
	# and now he stands still
	hp0 = nico().max_hp
	god = false
	nico().hp = hp0
	check(await until_mode("stuck", 700), "drop: the next one lands")
	await frames(3)
	check(absf((hp0 - nico().hp) / float(hp0) - 0.14) < 0.02, "drop: whoever stands in it loses 14 %% (%d of %d)" % [hp0 - nico().hp, hp0])
	check(nico().state in ["knockdown", "getup", "hurt"], "drop: and falls")
	god = true
	await until(func(): return nico().state == "idle", 300)
	check(brain().said.has("a4_crane_ring") and brain().said.has("a4_crane_first") and brain().said.has("a4_crane_caught"), "drop: she said her lines")
	await until_mode("stuck", 900)
	strike(4000)
	check(b.hp == int(ceil(b.max_hp * 0.5)), "drop: phase 1 ends at half its health (%d)" % b.hp)
	await put(300, 285)
	check(await until_mode("wait", 400), "drop: the ball goes out to sea")
	check(room().actors.filter(func(a): return a is Boss).size() == 1, "drop: there is one ball, also in phase 2")
	check(GameState.has_flag("a4_ball_p2") and rig().east and brain().phase == 2, "drop: phase 2, an arrow east")
	check(room().arena.x <= 40.0 + 480.0 and room().arena.y == 1440.0, "drop: the way east is open (%s)" % room().arena)
	# he does not come: the ring comes for him
	put(300, 285)
	check(await until(func(): return mode() == "follow" and brain().outside, 500), "drop: whoever stays gets the ring there")
	await until_mode("stuck", 400)
	check(strike(4000) == 0, "drop: and this one costs it nothing")
	await until_mode("wait", 300)
	await put(700, 285)
	check(await until(func(): return room().arena == Vector2(480, 1440), 60), "drop: inside, the next range closes")

## Nobody is punished for being down: no ring turns red while Nico is hit, down or getting up.
func _pause() -> void:
	await begin()
	await until_mode("red", 700)
	await until_mode("follow", 700)
	for k in 8:
		nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 1.0, 1, false)
		var ok := true
		for i in 40:
			await frames(1)
			ok = ok and not (mode() == "red" and nico().state in ["knockdown", "getup"])
		check(ok, "pause: it waits while he is down (%d)" % k)
		if mode() == "red":
			break
	check(await until_mode("red", 500), "pause: and goes on when he stands")

func _clock() -> void:
	await begin()
	await until_mode("follow", 300)          # the clock starts when her name has gone
	var b: Boss = brain().b
	brain().phase_t = 75 * 60 - 200
	check(await until(func(): return brain().phase == 2, 900), "clock: after 75 seconds she has enough of phase 1")
	check(b.hp == int(ceil(b.max_hp * 0.5)), "clock: phase 2 starts at half")
	await put(700, 285)
	await until(func(): return mode() == "aim", 400)
	brain().phase_t = 75 * 60 - 60
	check(await until(func(): return brain().phase == 3, 1500), "clock: and of phase 2")
	check(await until(func(): return npc("tess") == null, 1500), "clock: Tess has gone up the wheel")

# ---------------------------------------------------------------- phase 2
func _sweep() -> void:
	await begin(2)
	var b: Boss = brain().b
	check(b.hp == int(ceil(b.max_hp * 0.5)), "sweep: half its health")
	check(room().active_waves.has("w1"), "sweep: Mr. Tuck and his men are coming")
	check(await until_mode("aim", 500), "sweep: a red strip")
	var strip: LaneHazard = brain().strip
	check(strip.hot() and strip.warn == 70, "sweep: red from the start, 70 ticks")
	check(absf(strip.position.y - nico().position.y) < 8.0, "sweep: on his lane")
	# he jumps
	await until_mode("cross", 200)
	god = false
	var hp0 := nico().hp
	await until(func(): return absf(brain().strip.front_x() - nico().position.x) < 90.0 if brain().strip != null else true, 200)
	act("jump", true)
	await frames(4)
	act("jump", false)
	await until(func(): return mode() != "cross", 200)
	check(nico().hp == hp0, "sweep: a jump clears it")
	god = true
	await until(func(): return brain().said.has("a4_crane_jump"), 10)
	check(brain().said.has("a4_crane_jump"), "sweep: she has an opinion about it")
	check(await until(func(): return mode() == "aim" and brain().back, 500), "sweep: and back again")
	await put(nico().position.x, 300 if brain().lane < 280 else 250)
	check(await until_mode("stuck", 400), "sweep: it jams in the rail")
	check(absf(b.position.y - 234.0) < 1.0 and absf(b.position.x - nico().position.x) < 200.0, "sweep: within reach (%s, he %s)" % [b.position, nico().position])
	nico().position = b.position + Vector2(-26, 3)
	nico().facing = 1
	var before := b.hp
	await tap("kick")
	await frames(14)
	check(b.hp < before, "sweep: it can be hit there")
	strike(4000)
	# the queue
	check(await until(func(): return brain().tuck != null and not brain().tuck.entering, 900), "sweep: Mr. Tuck is here")
	check(await until(func(): return brain().said.has("a4_tuck_line"), 400), "sweep: he wants a straight line")
	check(await until(func(): return mode() == "aim", 1200), "sweep: the next strip")
	var men: Array = enemies().filter(func(a): return not (a is Boss))
	check(men.size() >= 3, "sweep: his men are with him (%d)" % men.size())
	for a in men:
		a.hp = a.max_hp
		a.set_state("idle")
		a.position = Vector2(clampf(nico().position.x + 60 + 26 * men.find(a), 500, 1420), brain().lane + 14)
	await frames(30)
	check(men.all(func(a): return absf(a.position.y - brain().lane) < 3.0), "sweep: they stand in the red lane, in a line")
	var hp := men.map(func(a): return a.hp)
	await until(func(): return mode() != "aim" and mode() != "cross", 400)
	var fell := 0
	for i in men.size():
		if not is_instance_valid(men[i]) or men[i].hp < hp[i]:
			fell += 1
	check(fell == men.size(), "sweep: the ball goes through the queue (%d of %d)" % [fell, men.size()])
	check(await until(func(): return brain().said.has("a4_tuck_swept"), 200), "sweep: perhaps not quite so straight")
	# a bottle, and the end
	nico().equip_weapon("milk_bottle")
	check(await until(func(): return npc("tess") != null and npc("tess").mode == "batter", 60), "sweep: throw me something")
	brain().b.hp = 1
	brain().phase_t = 99999
	check(await until(func(): return brain().phase == 3, 1500), "sweep: phase 2 ends")
	check(GameState.has_flag("a4_ball_p3") and await until(func(): return enemies().size() == 1, 240), "sweep: nobody of the Front Desk stands any more (%d)" % enemies().size())
	check(await until(func(): return npc("tess") == null, 1500), "sweep: Tess is on the wheel")

func _bell() -> void:
	await begin(2)
	await until(func(): return brain().tuck != null and not brain().tuck.entering, 900)
	await quiet_moment()
	check(await use("wheel_bell"), "bell: it can be rung")
	check(Act4.parts["crane"].rang, "bell: he cannot help himself")
	Act4.parts["crane"].rang = false

# ---------------------------------------------------------------- phase 3
func _dark() -> void:
	await begin(2)
	brain().phase_t = 99999
	await until(func(): return brain().phase == 3 and mode() == "wait", 1500)
	await put(1130, 230)
	check(await until(func(): return GameState.has_flag("a4_dark"), 500), "dark: the ball crushes the junction box")
	check(await until(func(): return not room().cutscene, 600), "dark: control comes back")
	check(room().vis == null or room().vis._dark_target < 0.8, "dark: it is dark")
	var hurt := false
	var hp0 := nico().max_hp
	god = false
	nico().hp = hp0
	for i in 1500:
		await frames(1)
		hurt = hurt or nico().hp < hp0
		if brain().rolling:
			break
	check(brain().rolling and not hurt, "dark: nothing touches him during the call")
	god = true
	check(w.hud.bulbs.visible and w.hud.bulbs_total == 12 and w.hud.bulbs_want == 0, "dark: twelve dark bulbs")
	check(room().arena == Vector2(920, 1880), "dark: the last range")
	await put(934, 285)
	await frames(90)
	var west: float = room().cam_x - room().view_width() * 0.5
	check(west < 860.0, "dark: nobody fights at the edge of the picture (it begins at %.0f)" % west)
	check(await until(func(): return lamps() == 1, 900), "dark: number eight is occupied")

func _roll() -> void:
	await begin(3)
	check(w.hud.bulbs.visible and not Story.busy, "roll: at once, no boxes")
	var at := {}
	var seen := 0
	var t0 := room().ticks
	var gave := {}
	for i in 9000:
		await frames(1)
		if lamps() > seen:
			seen = lamps()
			at[seen] = room().ticks - t0
		if seen >= 4 and not gave.has(4) and room().pickups.any(func(p): return p.kind == "heal"):
			gave[4] = true
		if seen >= 8 and not gave.has(8) and (room().pickups.any(func(p): return p.kind == "weapon" and p.weapon_id == "wrench")):
			gave[8] = true
		if mode() == "stuck" and brain().hits == 0:
			strike(50)
		if mode() == "red" and nico().position.x > 1090:
			nico().position.x = 1000
		if mode() == "still":
			break
	check(seen == 11, "roll: eleven strings (%d)" % seen)
	var gap := 9999
	for n in range(2, 12):
		gap = mini(gap, int(at.get(n, 0)) - int(at.get(n - 1, 0)))
	check(gap >= 150, "roll: never sooner than 150 ticks after the last (%d)" % gap)
	print("roll: strings at ", at.values())
	check(gave.has(4) or nico().hp == nico().max_hp, "roll: supper from Kettle Street")
	check(gave.has(8), "roll: Mara's wrench")
	check(room().waves_done.has("w2") or room().active_waves.has("w2"), "roll: the second wave came out of the dark")
	check(brain().said.has("a4_crane_at_1") and brain().said.has("a4_crane_at_4") and brain().said.has("a4_crane_at_8"), "roll: her answers")

func _out() -> void:
	await begin(3, ["a4_lamp1", "a4_lamp2", "a4_lamp3"])
	check(brain().next == 4 and w.hud.bulbs_want == 3, "out: three strings stay lit")
	await put(1780, 285)
	check(await until(func(): return brain().out > 0, 1200), "out: a ball under a lit string puts it out")
	var n: int = brain().out
	check(n == 2 and not GameState.has_flag("a4_lamp2") and w.hud.bulbs_out == 1, "out: string two, a gap in the row (%d, %d)" % [n, w.hud.bulbs_out])
	await put(1000, 285)
	var t0 := room().ticks
	check(await until(func(): return GameState.has_flag("a4_lamp2"), 400), "out: they try again")
	check(room().ticks - t0 <= 160 and w.hud.bulbs_out == -1, "out: after 150 ticks (%d)" % (room().ticks - t0))
	check(await until(func(): return lamps() == 4, 900), "out: and the row goes on")

func _eleven() -> void:
	var lit := []
	for i in range(1, 12):
		lit.append("a4_lamp%d" % i)
	await begin(3, lit)
	check(await until_mode("still", 900), "eleven: everything stops")
	god = false
	var hp0 := nico().max_hp
	nico().hp = hp0
	await walk(1300, 200)
	check(nico().control_enabled, "eleven: he can walk about")
	check(not w.hud.prompt_label.is_visible_in_tree(), "eleven: nothing asks him to ring a bell now")
	check(await until(func(): return lamps() == 12, 1500), "eleven: number forty-one")
	check(await until(func(): return brain().phase == 4, 900), "eleven: one last ring")
	check(w.hud.prompt_label.visible, "eleven: and the prompts are back")
	check(nico().hp == hp0, "eleven: nothing has touched him")
	check(rig().cross and rig().spokes == 12, "eleven: the whole wheel, and a gold cross")
	god = true
	await put(1440, 281)
	check(await until(func(): return brain() == null or brain().last, 1200), "eleven: the ring stands on the cross")
	await put(1440, 312)
	god = false
	nico().hp = 5
	check(await until(func(): return GameState.has_flag("boss_georgina"), 300), "eleven: the ball goes through the spokes")
	check(nico().hp == 5, "eleven: he has stepped off")
	god = true
	await _after("eleven")

## The fight's own end, and the scene of the morning behind it as soon as there is one: that one leads on to the street.
func _over() -> bool:
	return await until(func(): return room() != null and nico() != null and (room().room_id != "bw_wheel" or
		(not Story.busy and not room().cutscene and not w.dialogue.active and not SceneFlow.is_black())), 15000)

## After the fight nothing of it is left, and he is free (or the next builder's scene plays).
func _after(who: String) -> void:
	check(GameState.room == "bw_wheel" and GameState.spawn == "x:1300", "%s: saved at x 1300 (%s)" % [who, GameState.spawn])
	check(await _over(), "%s: the end comes to an end" % who)
	if room().room_id != "bw_wheel":
		return
	check(not room().boss_active and not room().exits_locked and room().arena == Vector2.ZERO and room().token_cap == -1, "%s: nothing is locked" % who)
	check(brain() == null and room().hazards.is_empty() and not w.hud.bulbs.visible, "%s: ball, marks and bulbs are gone" % who)
	check(not GameState.has_flag("a4_dark") and not GameState.has_flag("a4_ball_p2") and not GameState.has_flag("a4_ball_p3") and lamps() == 12, "%s: the flags" % who)
	check(nico().min_hp == 0 and nico().control_enabled, "%s: he is himself" % who)

func _alone() -> void:
	var lit := []
	for i in range(1, 13):
		lit.append("a4_lamp%d" % i)
	lit.pop_back()
	await begin(3, lit)
	brain().roll_t = 1
	await until(func(): return brain() != null and brain().phase == 4, 3000)
	var t0 := room().ticks
	await put(1000, 330)
	check(await until(func(): return GameState.has_flag("boss_georgina"), 3000), "alone: whoever does not see the cross wins too")
	print("alone: after ", snappedf((room().ticks - t0) / 60.0, 0.1), " s")
	await _over()

# ---------------------------------------------------------------- losing
func _retry1() -> void:
	await begin()
	await until_mode("follow", 300)
	await lose()
	check(room().room_id == "bw_wheel" and absf(nico().position.x - 700.0) < 30.0 and not room().boss_active, "retry1: back in front of her (%s)" % nico().position)
	boxes.clear()
	var word: String = Content.bubbles["a4_crane_again"][0][1]
	var under := 0
	var named := false
	w._carded.clear()                        # as on another day: her name comes again
	act("move_left", true)
	for i in 900:
		await frames(1)
		if room().boss_active:
			act("move_left", false)
		if w.hud.card_t > 0.0 and room().bubbles.any(func(b): return is_instance_valid(b) and b._label.text.replace("\n", " ") == word):
			under += 1
		named = named or w.hud.card_t > 0.0
		if named and w.hud.card_t <= 0.0 and mode() == "follow":
			break
	act("move_left", false)
	check(room().boss_active and mode() == "follow", "retry1: it starts again")
	check(under == 0, "retry1: her first word does not stand under her name (%d ticks)" % under)
	check(not w.dialogue.active and not room().cutscene and brain().said.has("a4_crane_again"), "retry1: no boxes, one line")

func _retry2() -> void:
	await begin(2)
	await until_mode("aim", 600)
	await lose()
	check(await until(func(): return room().boss_active and brain() != null and brain().phase == 2, 200), "retry2: at once, in phase 2")
	check(absf(nico().position.x - 960.0) < 40.0 and room().arena == Vector2(480, 1440), "retry2: at x 960 (%s)" % nico().position)
	check(room().active_waves.has("w1"), "retry2: Mr. Tuck again")
	check(npc("tess") != null, "retry2: and Tess")
	check(room().exits_locked, "retry2: the way out is shut")

func _retry3() -> void:
	await begin(3)
	await until(func(): return lamps() == 2, 2400)
	await lose()
	check(await until(func(): return room().boss_active and brain() != null and brain().rolling, 200), "retry3: at once, in the dark")
	check(absf(nico().position.x - 1400.0) < 40.0 and lamps() == 2 and w.hud.bulbs_want == 2, "retry3: two strings stay lit (%d, %s)" % [lamps(), nico().position])
	check(npc("tess") == null, "retry3: Tess is on the wheel")
	var t0 := room().ticks
	check(await until(func(): return lamps() == 3, 600), "retry3: the next number")
	check(room().ticks - t0 < 330, "retry3: after three seconds (%d ticks)" % (room().ticks - t0))
	# saved by hand and closed here
	SaveService.save_game(SaveService.current_slot)
	await close_and_load()
	check(await until(func(): return room().boss_active and brain() != null and brain().rolling, 300), "retry3: a restart goes on there too")
	check(lamps() >= 2, "retry3: with the strings of the last save (%d)" % lamps())

## Down under the gold cross: straight back to it.
func _retry4() -> void:
	var lit := []
	for i in range(1, 13):
		lit.append("a4_lamp%d" % i)
	await begin(3, lit)
	check(await until(func(): return brain().phase == 4 and mode() == "follow", 300), "retry4: the last ring at once")
	check(rig().cross and rig().spokes == 12 and w.hud.bulbs_want == 12, "retry4: with all the lamps on")
	await lose()
	check(await until(func(): return brain() != null and brain().phase == 4 and rig().cross, 300), "retry4: and again after a defeat")
	await put(1440, 281)
	check(await until(func(): return GameState.has_flag("boss_georgina"), 1500), "retry4: and it can be won from there")

## The game is closed while the wheel winds the crane in: everything is decided by then.
func _closed() -> void:
	var lit := []
	for i in range(1, 13):
		lit.append("a4_lamp%d" % i)
	await begin(3, lit)
	await put(1440, 281)
	check(await until(func(): return GameState.has_flag("boss_georgina"), 1500), "closed: she is beaten")
	await frames(120)
	await close_and_load()
	check(room().room_id == "bw_wheel" and GameState.has_flag("boss_georgina") and not GameState.has_flag("a4_dark") and lamps() == 12, "closed: it stays decided")
	check(brain() == null and not w.hud.bulbs.visible, "closed: the fight does not come back")
	check(await _over(), "closed: and nobody is stuck")

func _hub() -> void:
	await begin(3, ["a4_lamp1", "a4_lamp2"])
	await until_mode("follow", 300)
	await lose(true)
	check(room().room_id != "bw_wheel" and not w.hud.bulbs.visible, "hub: at home, no bulbs (%s)" % room().room_id)
	check(lamps() == 0 and not GameState.has_flag("a4_dark") and not GameState.has_flag("a4_ball_p2") and not GameState.has_flag("a4_ball_p3"), "hub: the fight is reset")
	await start("bw_wheel", "x:700", DAWN, ["a4_four_seen", "georgina_intro_seen"])
	check(not room().boss_active and nico().control_enabled, "hub: and waits at x 560")

func _load() -> void:
	await start("bw_wheel", "x:700", DAWN, ["a4_four_seen"])
	await walk(550)
	await until(func(): return room().boss_active and mode() == "follow", 2400)
	await close_and_load()
	check(room().room_id == "bw_wheel" and not room().boss_active and nico().control_enabled, "load: closed in phase 1, the save is from before the fight")
	check(npc("tess") != null, "load: Tess is with him")

func _morning() -> void:
	await start("bw_wheel", "x:1300", DAWN, ["a4_four_seen", "boss_georgina"])
	check(await _over(), "morning: whoever comes back after the fight is not stuck")

func _numbers() -> void:
	await begin(1, [], {"relaxed": true})
	await until_mode("follow", 300)
	var r: LaneHazard = brain().ring
	check(r.warn - r.lock == 74 and r.lock == 72, "numbers: Relaxed 74 and 72 (%d, %d)" % [r.warn - r.lock, r.lock])
	check(int(brain().val("stuck", 0)) == 270, "numbers: Relaxed sticks for 270")
	await begin(3, [], {"relaxed": true})
	check(int(brain().val("follow", 0)) == 58 and int(brain().val("stuck", 0)) == 110 and int(brain().val("lift", 0)) == 48, "numbers: Relaxed, in the dark")
	await begin(3)
	check(int(brain().val("follow", 0)) == 42 and int(brain().val("lock", 0)) == 54 and int(brain().val("stuck", 0)) == 78 and int(brain().val("lift", 0)) == 36, "numbers: in the dark")
	await begin(1, [], {"ng": 1})
	check(int(brain().val("stuck", 0)) == 144, "numbers: New Game+ sticks for 144")
	await begin(2, ["a4_band2"], {"level": 25})
	check(int(brain().val("follow", 0)) == 38 and int(brain().val("lock", 0)) == 48, "numbers: a strong save, 38 and 48")
	check(int(room().wave_alive.get("w1", 0)) == 5, "numbers: and one man more")

# ---------------------------------------------------------------- played with one button
var axis := {}
var cd := 0
var combo := 0

func steer(v: Vector2) -> void:
	for row in [["move_left", v.x < -0.3], ["move_right", v.x > 0.3], ["move_up", v.y < -0.3], ["move_down", v.y > 0.3]]:
		if axis.get(row[0], false) != row[1]:
			axis[row[0]] = row[1]
			act(row[0], row[1])

## Out of every marked place by the shortest way (the rule of the campaign's bot, tests/autoplay.gd).
func dodge() -> bool:
	var r := room()
	var p := nico()
	for h in r.hazards:
		var rx := float(h.get("rx", 22.0)) + 8.0
		var ry := float(h.get("ry", 14.0)) + 6.0
		var d: Vector2 = p.position - h.pos
		if absf(d.x) >= rx or absf(d.y) >= ry:
			continue
		var ways := []
		if h.pos.y - ry > r.walk_top:
			ways.append([ry + d.y, Vector2(0, -1)])
		if h.pos.y + ry < r.walk_bot:
			ways.append([ry - d.y, Vector2(0, 1)])
		if h.pos.x - rx > 24.0:
			ways.append([(rx + d.x) * 0.8, Vector2(-1, 0)])
		if h.pos.x + rx < r.width - 24.0:
			ways.append([(rx - d.x) * 0.8, Vector2(1, 0)])
		if ways.is_empty():
			continue
		ways.sort_custom(func(a, b): return a[0] < b[0])
		steer(ways[0][1])
		return true
	return false

func target(all: bool) -> Actor:
	var best: Actor = null
	var bd := INF
	for a in enemies():
		if a is Boss and not all and not a.is_hittable():
			continue
		var d := absf(a.position.x - nico().position.x) + absf(a.position.y - nico().position.y) * 2.0
		if a is Boss:
			d *= 0.6
		if d < bd:
			bd = d
			best = a
	return best

## The campaign's bot blocks most of the wind-ups it sees coming.
func guards(p: Player) -> bool:
	for a in enemies():
		if a.state == "attack" and a.attack_phase() == 0:
			var dx: float = p.position.x - a.position.x
			if absf(dx) >= 80 or absf(p.position.y - a.position.y) >= 26:
				continue
			if a.atk.get("unblockable", false):
				steer(Vector2(signf(dx), 1.0 if p.position.y < 290 else -1.0))
				return true
			if signf(dx) == float(a.facing) and randf() < 0.85:
				steer(Vector2(signf(-dx), 0) if signf(-dx) != float(p.facing) and absf(dx) > 2 else Vector2.ZERO)
				act("guard", true)
				return true
	act("guard", false)
	return p.state == "guard"

## Plays until the fight is won or lost. how: "punch", "kick" (a player with one button who sees which way the arrow points) or
## "campaign" (the bot of the campaign: it goes for the ball in the air as well, and it blocks).
func fight(how: String, limit: int = 26000) -> Dictionary:
	hands_off()
	axis.clear()
	god = false
	var r := room()
	var t0 := r.ticks
	var log := {"phases": {}, "low": 999, "falls": 0, "lost": {}}
	var was := ""
	var trail: Array = []
	var hp := nico().hp
	for i in limit:
		await frames(1)
		if room() != r or nico() == null or GameState.has_flag("boss_georgina"):
			break
		var p := nico()
		if p.dead or w.top_menu() != null:
			break
		var b = brain()
		if b != null and b.ring != null and is_instance_valid(b.ring) and i % 5 == 0:
			trail.append("%d:%s %.0f,%.0f %s" % [b.ring.t, str(b.mode)[0], p.position.x, p.position.y, p.state + ("" if p.control_enabled else "!") + ("*" if r.cutscene else "")])
			if trail.size() > 16:
				trail.pop_front()
		if b != null and not log.phases.has(b.phase):
			log.phases[b.phase] = snappedf((r.ticks - t0) / 60.0, 0.1)
		log.low = mini(log.low, p.hp)
		if p.hp < hp and b != null:              # where his health goes: the phase, who did it, how much
			var by := p.last_attacker
			var key := "%d %s" % [b.phase, by.arche_id if by is Enemy and not (by is Boss) else "ball"]
			if OS.get_environment("CRANE_LOG") != "" and key.ends_with("ball"):
				print("  hit t=%d phase %d %s ball %s he %s %s, before %s, marks %s, its own %s" % [r.ticks - t0, b.phase, b.mode, b.at, p.position, p.state, was,
					r.lane_hazards.map(func(h): return [h.t, h.warn, h.position]), axis])
				print("     ", trail)
			if not log.lost.has(key):
				log.lost[key] = []
			log.lost[key].append(hp - p.hp)
		hp = p.hp
		if p.state == "knockdown" and was != "knockdown":
			log.falls += 1
		was = p.state
		cd -= 1
		if r.cutscene or not p.control_enabled:
			steer(Vector2.ZERO)
			continue
		if dodge():
			if how == "campaign":
				act("guard", false)
			continue
		if how == "campaign" and guards(p):
			continue
		var e := target(how == "campaign")
		if e == null:
			var go := Vector2.ZERO
			if rig() != null and rig().east:
				go.x = 1.0
			elif rig() != null and rig().cross:
				go = (Vector2(1440, 285) - p.position)
				go = go.normalized() if go.length() > 6.0 else Vector2.ZERO
			steer(go)
			continue
		var d := e.position - p.position
		var side := -signf(d.x) if d.x != 0.0 else -1.0
		var want := e.position.x + side * 24.0
		var mv := Vector2.ZERO
		if absf(d.y) > 3.0:
			mv.y = signf(d.y)
		if absf(p.position.x - want) > 6.0 and (absf(d.x) > 32 or absf(d.x) < 12):
			mv.x = signf(want - p.position.x)
		steer(mv)
		if cd <= 0 and absf(d.y) <= 5 and absf(d.x) <= 36 and absf(d.x) >= 6:
			if signf(d.x) != float(p.facing):
				steer(Vector2(signf(d.x), 0))
				continue
			combo += 1
			var button := "kick" if how == "kick" or (how == "campaign" and combo % 4 == 0) else "punch"
			act(button, true)
			await frames(2)
			act(button, false)
			cd = 20 if button == "kick" else 7
	hands_off()
	axis.clear()
	log.secs = snappedf((r.ticks - t0) / 60.0, 0.1) if is_instance_valid(r) else -1.0
	log.won = GameState.has_flag("boss_georgina")
	god = true
	return log

func _bot(who: String, how: String, opts: Dictionary) -> void:
	await begin(1, [], opts)
	var full := nico().max_hp
	var res: Dictionary = await fight(how)
	print("%s: %s in %s s, phases at %s, lowest health %d of %d, falls %d, strings %d, lost %s" % [who, "won" if res.won else "LOST", res.secs, res.phases, res.low, full, res.falls, lamps(), res.lost])
	check(res.won, "%s: the fight can be won" % who)
	check(not res.won or res.secs < 330.0, "%s: in reasonable time (%s s)" % [who, res.secs])
	if res.won:
		await _after(who)

func _bot_punch() -> void:
	await _bot("bot_punch", "punch", {})

func _bot_kick() -> void:
	await _bot("bot_kick", "kick", {})

func _bot_campaign() -> void:
	await _bot("bot_campaign", "campaign", {})

func _bot_campaign16() -> void:
	await _bot("bot_campaign16", "campaign", {"level": 16})

func _bot_relaxed() -> void:
	await _bot("bot_relaxed", "punch", {"relaxed": true})

## The wheel winds the crane in for eight seconds without a word: SKIP leads to the morning, and from there to the first box.
func _wound() -> void:
	var lit := ["a4_four_seen", "georgina_intro_seen", "a4_ball_p2", "a4_ball_p3", "a4_dark"]
	for i in 12:
		lit.append("a4_lamp%d" % (i + 1))
	await start("bw_wheel", "x:1400", DAWN, lit)
	await until(func(): return room().boss_active, 300)
	await put(1440, 281)
	check(await until(func(): return GameState.has_flag("boss_georgina"), 1500), "wound: she is beaten")
	var fight := room()
	await frames(40)
	check(fight.cutscene and not w.dialogue.active, "wound: the wheel turns")
	await tap("ui_cancel")
	await tap("ui_cancel")
	check(await until(func(): return room() != null and room() != fight and Story.busy and room().cutscene, 260), "wound: the sun is up at once")
	check(GameState.has_flag("boss_georgina") and lamps() == 12 and not GameState.has_flag("a4_dark") and npc("price") == null, "wound: everything is decided, and the morning begins at its beginning")

## On a phone the sky is cut off and Nico's plate lies where her cab is: what she says is on the screen all the same.
func _phone() -> void:
	var was := [Settings.touch_controls, Settings.touch_layout, InputPrompts.kind]
	Settings.touch_controls = "on"
	Settings.touch_layout = "deck"
	InputPrompts.kind = "touch"
	Settings.changed.emit()
	var size := get_tree().root.size
	get_tree().root.size = Vector2i(1560, 720)
	await begin()
	check(w.playfield_top() < 0.0, "phone: the sky is cut off")
	var her := npc("georgina")
	for scene in [false, true]:
		room().set_cutscene(scene)
		await frames(40)
		her.position.x = room().cam_left() + 60.0
		room().call_out(her, "A dark pier is a closed pier. You are quite alone out there, Mr. Vale.", 3.0)
		room().call_from(Vector2(room().cam_right() - 120.0, 64), "Stand on it!", 3.0)
		await frames(20)
		var up := room().bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion() and (b.who == her or b.who == null))
		check(up.size() == 2, "phone: two voices (%d)" % up.size())
		for b in up:
			var at: Transform2D = b.get_global_transform_with_canvas()
			var top: float = at.origin.y - b.box.y * at.get_scale().y
			var over: Control = w.hud.bar_top if scene else w.hud.plate
			var low: float = over.get_global_rect().end.y if scene or b.who == her else 0.0
			check(top >= low, "phone: '%s' is not hidden (%s, %.0f under %.0f)" % [b._label.text.left(12), "scene" if scene else "fight", top, low])
	room().set_cutscene(false)
	Settings.touch_controls = was[0]
	Settings.touch_layout = was[1]
	InputPrompts.kind = was[2]
	get_tree().root.size = size
	Settings.changed.emit()
