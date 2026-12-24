extends "res://tests/after_base.gd"
## Three guests of the Big Top: Ruth Kowal and the molehill, Mae and the echo, Birdie and the piano (scripts/after/bt_kowal.gd,
## bt_mae.gd, bt_birdie.gd). Every trick move by move, every main event with one button, and what happens when somebody leaves in the
## middle of it.
##
## MEASURE=5:18:punch,7:30:clever,.. with ONLY=measure plays these main events and prints how long they take and what they cost Nico
## (evening, level, punch / kick / clever: somebody who answers every trick).

const PARTS := ["whole_count", "mole", "lamps", "echo", "words", "words2", "rounds", "crossed", "all_back", "mid_call", "shaken", "clean_punch", "clean_kick", "catch", "piano", "dropped", "ends", "kowal_wins", "mae_wins", "birdie_wins",
	"broken_5", "broken_6", "broken_7", "idle", "company", "ring", "measure"]

var lost := 0                        # health Nico has lost since _guest_in()

# ---------------------------------------------------------------- helpers
## The main event of evening `no`. The guest does nothing of his own until a test sets his clock.
func _guest_in(no: int, level: int = 18, quiet: bool = true) -> Node:
	await evening("bw_bigtop", "x:900", {"level": level, "lamps": 28})
	Settings.show_hints = OS.get_environment("SNAP") != ""
	var t: Node = await curtain_up(no, 2)
	lost = 0
	nico().damaged.connect(func(_a, n): lost += n)
	if quiet:
		_hush(t)
	return t

func _hush(t: Node) -> void:
	for g in t.guests:
		g.clock = 1 << 30
		g.b.hold = true

## His trick now. Waits until it has begun.
func _call(g: BtGuest) -> void:
	g.b.hold = false
	g.clock = 0
	check(await until(func(): return g.trick_on, 200), "%s: the trick begins" % g.id)

func _over(g: BtGuest, limit: int = 1500) -> bool:
	var ok: bool = await until(func(): return not g.trick_on, limit)
	_hush(After.parts.bigtop)
	return ok

func _things(what: String) -> Array:
	return room().things.filter(func(x): return is_instance_valid(x) and x is AfterThing and x.pic == what)

func _told(t: Node, kind: String, what: String = "") -> int:
	return t.show.told.filter(func(x): return x[0] == kind and (what == "" or x[1] == what)).size()

func _says(text: String) -> bool:
	return room().bubbles.any(func(x): return is_instance_valid(x) and not x.is_queued_for_deletion() and x._label.text.replace("\n", " ").contains(text))

func _toasted(text: String) -> bool:
	return w.hud.toast_box.get_children().any(func(x): return text in str(x.get_meta("said", [""])[0]))

func _place(a: Actor, x: float, y: float) -> void:
	a.position = Vector2(x, y)
	a.vel = Vector2.ZERO

func _part_of(who: Actor, n: int) -> float:
	return float(n) / who.max_hp

## One landed blow of his, as the room would tell it.
func _lands(b: Boss, what: String, raw: float = 1.0) -> void:
	b.receive_hit(nico(), {"power": 1, "hitstun": 4, "kb": 0}, raw, 1)
	room().trick.emit(what, b, "hit", false)

func _step(d: Vector2) -> void:
	steer(Vector2(0.0 if absf(d.x) < 8.0 else signf(d.x), 0.0 if absf(d.y) < 3.0 else signf(d.y)))
	await frames(2)

## Fights like brawl(), but `extra` is asked first in every round: true = it has done something itself.
func _fight(button: String, cond: Callable, limit: int, extra: Callable = Callable()) -> bool:
	var from := room().ticks
	while not cond.call() and room() != null and room().ticks - from < limit:
		if not extra.is_valid() or not await extra.call():
			await brawl(button, cond, 4)
	steer(Vector2.ZERO)
	return cond.call()

## Somebody who has understood the trick of the evening and answers it with one button.
func _clever(t: Node, no: int) -> bool:
	var p := nico()
	var g = t.guests[0]
	match no:
		5:
			if g.under and is_instance_valid(g.ring):
				var away := Vector2(0, 0)
				if g.ring.hot():
					away.x = 40.0 if g.ring.position.x < 640.0 else -40.0
					if absf(g.ring.position.x - p.position.x) > 46.0:
						steer(Vector2.ZERO)
						await frames(1)
						return true
				await _step(away)
				return true
		6:
			if g.trick_on and g.act == "off" and g.b.state == "attack":
				if absf(g.b.position.y - p.position.y) > 34.0:
					steer(Vector2.ZERO)
					await frames(1)
				else:
					await _step(Vector2(0, 40.0 if g.b.position.y < 285.0 else -40.0))
				return true
		7:
			if is_instance_valid(g.barrel) and is_instance_valid(g.lane):
				var dy: float = g.lane.position.y - p.position.y
				var off: float = g.barrel.position.x - p.position.x
				if absf(dy) > 6.0:
					await _step(Vector2(0, dy))
				elif signf(off) != float(p.facing) and absf(off) > 8.0:
					await _step(Vector2(off, 0))
				elif g.barrel.mode == 2 and signf(off) == -float(g.barrel.dir) and absf(off) < 24.0 + g.barrel.speed * 0.12:
					steer(Vector2.ZERO)
					await tap("punch", 2)
				else:
					steer(Vector2.ZERO)
					await frames(1)
				return true
			if is_instance_valid(g.ring):
				await _step(Vector2(70.0 if g.ring.position.x < 640.0 else -70.0, 0))
				return true
	return false

## A whole main event. Returns [seconds, Nico's lives, stars, tricks].
func _whole(no: int, level: int, how: String) -> Array:
	var t: Node = await _guest_in(no, level, false)
	var from: int = room().ticks
	var extra := Callable()
	if how == "clever":
		extra = _clever.bind(t, no)
	var won: bool = await _fight("kick" if how == "kick" else "punch", func(): return t.state == "over", 60 * 240, extra)
	var secs: float = (room().ticks - from) / 60.0
	var r := [secs, float(lost) / GameState.max_hp(), t.show.stars.duplicate(), t.guests[0].tricks]
	check(won, "evening %d at level %d is won with %s" % [no, level, how])
	print("NOTE %d:%d:%s %.0f s, %.2f lives, %s, tricks %s" % [no, level, how, r[0], r[1], r[2], r[3]])
	return r

func _wins(no: int) -> void:
	for row in [[14, "punch"], [30, "kick"]]:
		var r := await _whole(no, row[0], row[1])
		check(r[3] >= 3, "wins: the trick was seen three times")
		await press_sheet("stay")
		await frames(40)
		tidy("wins %d" % no)

func _kowal_wins() -> void:
	await _wins(5)

func _mae_wins() -> void:
	await _wins(6)

func _birdie_wins() -> void:
	await _wins(7)

func _measure() -> void:
	for row in OS.get_environment("MEASURE").split(",", false):
		var c := row.split(":")
		await _whole(int(c[0]), int(c[1]), c[2])
		After.parts.bigtop.give_up()
		await frames(30)

func _leave(t: Node, what: String) -> void:
	t.give_up()
	await frames(40)
	tidy(what)
	check(room().work_lights.is_empty() and room().npcs.all(func(n): return n.npc_id != "bt_walter"), what + ": no lamps, no second Walter")

# ---------------------------------------------------------------- Ruth Kowal
func _mole() -> void:
	var t: Node = await _guest_in(5)
	var g: BtGuest = t.guests[0]
	# he stands there and looks
	_place(nico(), 560, 290)
	_place(g.b, 760, 280)
	await _call(g)
	check(_says("GOING DOWN!"), "mole: \"GOING DOWN!\"")
	await frames(28)
	await snap("kowal_1_down")
	check(await until(func(): return g.under, 60), "mole: gone")
	check(not g.b.visible and not g.b.is_hittable(), "mole: nobody sees her, nobody hits her")
	check(g.ring.warn == 148 and g.ring.lock == 48, "mole: 148 ticks, the last 48 red")
	await frames(50)
	await snap("kowal_2_runs")
	await until(func(): return g.ring.hot(), 100)
	check(g.ring.position.distance_to(nico().position) < 12.0, "mole: it runs after him")
	await frames(10)
	await snap("kowal_3_red")
	var before := lost
	check(await until(func(): return not g.under, 80), "mole: up she comes")
	check(nico().state == "knockdown" and absf(_part_of(nico(), lost - before) - float(After.parts.bigtop.own().num.mole.hit)) < 0.02, "mole: he flies, and it costs what the table says (%d)" % (lost - before))
	await frames(8)
	await snap("kowal_4_up")
	check(await _over(g), "mole: she stands there again")
	check(g.b.visible and g.b.z == 0.0 and t.show.stars.get("mole", 0) == 0, "mole: that does not count")
	await frames(90)
	# he walks on, and steps off it when it is red
	for how in ["step", "jump"]:
		_place(nico(), 560, 290)
		_place(g.b, 760, 280)
		await _call(g)
		await until(func(): return is_instance_valid(g.ring) and g.ring.hot(), 300)
		before = lost
		if how == "step":
			steer(Vector2(-1, 0))
			await frames(42)
			steer(Vector2.ZERO)
		else:
			await until(func(): return g.ring.t > g.ring.warn - 12, 100)
			await tap("jump", 3)
		check(await until(func(): return not g.under, 80), "mole: up she comes")
		check(lost == before and _told(t, "answer") > 0, "mole: %s, and she has missed" % how)
		await frames(26)
		check(_says("...Wrong floor."), "mole: \"...Wrong floor.\"")
		await snap("kowal_5_" + how)
		var hp: int = g.b.hp
		_place(nico(), g.b.position.x - 26.0, g.b.position.y)
		nico().facing = 1
		for i in 3:
			await tap("punch", 2)
			await frames(13)
		check(g.b.hp < hp and g.b.state != "knockdown" and absf(g.b.position.x - nico().position.x) < 40.0, "mole: every blow counts, and none knocks her over")
		if how == "step":
			await snap("kowal_6_stuck")
		check(await _over(g, 260), "mole: she climbs out")
		check(g.b.z == 0.0 and _things("molehill").is_empty(), "mole: nothing is left of it")
	check(t.show.stars.get("mole", 0) == 2, "mole: twice on the plate")
	# he hides at the curb, and he lies on his back when it is red
	_place(nico(), 352, 336)
	_place(g.b, 420, 330)
	await _call(g)
	await until(func(): return is_instance_valid(g.ring) and g.ring.hot(), 300)
	nico().receive_hit(room().hazard_actor, {"knockdown": true, "launch": 220, "kb": 20, "unblockable": true}, 1.0, 1)
	check(await _over(g, 500), "mole: in the corner, and floored: it still comes to an end")
	check(g.b.position.x > 340.0 and g.b.position.y < 345.0, "mole: she is in the ring (%s)" % g.b.position)
	await _leave(t, "mole")

func _lamps() -> void:
	for no in [5, 3]:                  # her own evening, and one without the rule: she brings it along
		var t: Node = await _guest_in(no) if no == 5 else await _guest_in(3)
		var g: BtGuest = t.guests[0]
		if no != 5:
			g.b.brain.visit = 0
			var b: Boss = t.guest("kowal", Vector2(700, 270), 0.6)
			g = b.brain
			await frames(4)
			g.clock = 1 << 30
			_place(t.guests[0].b, 900, 250)
		check(room().work_lights.size() == 4 and room().lit_lights() == 4, "lamps %d: four lamps burn" % no)
		check(t.rule("lamps").resting, "lamps: the moles have the night off")
		_place(nico(), 420, 330)
		_place(g.b, 640, 270)
		g.b.hold = false
		g.lamp_cd = 1
		check(await until(func(): return g.swings, 300), "lamps: she walks to one and swings")
		if no == 5:
			await frames(10)
			await snap("kowal_7_lamp")
		check(await until(func(): return room().lit_lights() == 3, 60), "lamps: out it goes")
		check(await until(func(): return g.lamp < 0 and g.act == "", 80), "lamps: and she fights on")
		# a blow stops her
		g.b.tired = 0
		g.lamp_cd = 1
		check(await until(func(): return g.swings, 400), "lamps: the next one")
		g.b.receive_hit(nico(), {"power": 5, "hitstun": 20, "kb": 60}, 5.0, 1)
		await frames(40)
		check(room().lit_lights() == 3 and g.lamp < 0, "lamps: a hit stops her, the light is saved")
		g.b.hold = true
		# he lights the dark one again, with a blow
		var i := 0
		while room().work_lights[i].lit:
			i += 1
		_place(nico(), room().work_lights[i].position.x - 18.0, 232)
		nico().facing = 1
		await tap("punch", 3)
		await frames(20)
		check(room().lit_lights() == 4, "lamps: PUNCH lights it again")
		await _leave(t, "lamps %d" % no)

# ---------------------------------------------------------------- Mae
func _echo() -> void:
	var t: Node = await _guest_in(6)
	var g: BtGuest = t.guests[0]
	# whoever stands there gets it back
	_place(nico(), 560, 290)
	_place(g.b, 600, 290)
	g.b.hold = false
	_lands(g.b, "punch_c")
	g.clock = 0
	check(await until(func(): return g.trick_on, 100), "echo: she has seen it")
	check(_says("YOURS! COMBO!"), "echo: \"YOURS! COMBO!\"")
	await frames(16)
	await snap("mae_1_yours")
	var before := lost
	check(await until(func(): return g.met == "hit", 90), "echo: and there it is")
	check(lost > before and t.show.stars.get("copied", 0) == 1 and _told(t, "small", "echo") == 0, "echo: it hits whoever stands there")
	check(await _over(g, 200), "echo: over")
	await frames(90)
	# whoever steps aside when she calls it
	for what in ["kick", "punch_c", "slam_land", "spin_sweep", "run_punch", "thrown_body"]:
		_place(nico(), 560, 270)
		_place(g.b, 600, 270)
		await frames(4)
		g.b.hold = false
		_lands(g.b, what)
		g.clock = 0
		await until(func(): return g.trick_on, 100)
		await frames(14)                    # so long it takes to read it
		before = lost
		var had := _told(t, "small", "echo")
		steer(Vector2(0, 1))
		await until(func(): return not g.firm, 200)
		steer(Vector2.ZERO)
		check(lost == before and _told(t, "small", "echo") == had + 1, "echo: %s: stepped aside, and the house has seen it" % what)
		if what == "kick":
			await frames(6)
			check(g.act == "stand" and g.b.is_hittable(), "echo: she stands open")
			await snap("mae_2_open")
		await _over(g, 200)
		await frames(30)
	check(t.show.stars.get("copied", 0) == 6, "echo: six different ones (%d)" % t.show.stars.get("copied", 0))
	# nobody talks her out of it with blows
	_place(nico(), 560, 270)
	_place(g.b, 590, 270)
	g.b.hold = false
	_lands(g.b, "kick")
	g.clock = 0
	await until(func(): return g.trick_on, 100)
	for i in 3:
		g.b.receive_hit(nico(), Content.attack("punch_c"), 4.0, 1)
		await frames(6)
	check(g.b.state == "attack", "echo: blows hurt her, they do not stop her")
	await _over(g, 200)
	# only light blows, and her health waits: the light one will do
	g.tricks = 0
	g.b.hold = false
	g.b.hp = int(g.b.max_hp * 0.8)
	g.word = ""
	g.clock = 0
	_lands(g.b, "punch_a")
	check(await until(func(): return g.trick_on, 200), "echo: nobody waits for ever for a trick with a name")
	await _over(g, 200)
	await _leave(t, "echo")

## Every word of the sign: her answer, photographed at its best moment. Half of them each.
func _all_words(from: int, to: int) -> void:
	var t: Node = await _guest_in(6)
	var g: BtGuest = t.guests[0]
	var all: Array = t.own().signs.keys() + ["thrown", "swing_short", "swing_long"]
	for w in t.own().signs.values() + ["PROP"]:
		check(t.own().echo.has(w) and not Content.attack(str(t.own().echo.get(w, ""))).is_empty(), "words: %s has an answer" % w)
	for what in all.slice(from, to):
		_place(nico(), 560, 280)
		nico().set_state("idle")
		nico().facing = 1
		_place(g.b, 640, 280)
		if what.begins_with("swing"):
			nico().equip_weapon("mallet" if what == "swing_short" else "bat")
		await frames(2)
		g.b.hold = false
		_lands(g.b, what)
		g.clock = 0
		await until(func(): return g.trick_on, 100)
		var d := [false]
		check(await until(func(): return d[0] or g.b.state == "attack" and g.b.atk.get("telegraph", false) == false and g.b.atk_t >= int(g.b.atk.get("startup", 0)) + 2, 200), "words: %s comes" % what)
		await snap("word_%s" % what)
		check(await _over(g, 260), "words: %s ends" % what)
		check(g.b.held == "" and g.b.spin == 0.0 and g.b.z == 0.0, "words: %s: her hands are empty again" % what)
		nico().held = ""
		nico().weapon_spr.visible = false
		await frames(70)
	await _leave(t, "words")

func _words() -> void:
	await _all_words(0, 13)

func _words2() -> void:
	await _all_words(13, 26)

func _rounds() -> void:
	for pick in 3:
		var t: Node = await _guest_in(6)
		var g: BtGuest = t.guests[0]
		g.tricks = 3
		g.fell = pick == 0               # he went down in the first round, so the star is still open in the second
		var clean := 0 if pick == 0 else 1
		_place(nico(), 700, 300)
		_place(g.b, 640, 300)
		god = false
		nico().hp = int(nico().max_hp * 0.4)
		GameState.hp = nico().hp
		auto_dialogue = false
		g.b.hp = int(g.b.max_hp * 0.6)
		check(await until(func(): return g.corner, 10), "rounds: the bell")
		check(await until(func(): return w.dialogue.choosing, 500), "rounds: Benny asks")
		check(nico().position.distance_to(Vector2(372, 240)) < 6.0 and g.b.position.distance_to(Vector2(908, 240)) < 6.0, "rounds: both are in their corners")
		check(not g.b.is_hittable() and t.show.stars.get("round", 0) == clean, "rounds: nobody can be hit; a whole round without lying down")
		if pick == 0:
			await frames(20)
			await snap("mae_3_corner")
		var hp := nico().hp
		w.dialogue._choose(pick)
		await frames(20)
		if pick == 0:
			await snap("mae_4_round")
		check(await until(func(): return not g.corner, 200), "rounds: and on")
		check(nico().control_enabled and not room().cutscene and g.b.is_hittable() and _things("corner_stool").is_empty(), "rounds: the stool is gone, they fight")
		match pick:
			0: check(absf(_part_of(nico(), nico().hp - hp) - 0.25) < 0.02, "rounds: water")
			1: check(g.wraps == 1.15, "rounds: wraps")
			2: check(t.show.points >= 58.0, "rounds: the whistle (%d)" % t.show.points)
		check(g.round_no == 2, "rounds: round 2")
		# he lies down in this one
		nico().receive_hit(room().hazard_actor, {"knockdown": true, "launch": 160, "kb": 40, "unblockable": true}, 1.0, 1)
		await frames(4)
		check(g.fell and _toasted("The next bell starts a clean round") == (pick == 0), "rounds: as long as he wants the star the game says that this round is spoiled")
		await frames(96)
		g.b.hp = int(g.b.max_hp * 0.3)
		check(await until(func(): return w.dialogue.choosing, 700), "rounds: the second bell")
		check(t.show.stars.get("round", 0) == clean, "rounds: that one does not count")
		w.dialogue._choose(0)
		auto_dialogue = true
		check(await until(func(): return not g.corner, 200) and g.round_no == 3 and g.wraps == 1.0, "rounds: the third and last, with the old wraps")
		if pick == 0:
			g.b.hp = 1
			await until(func(): return t.state == "over", 200)
			check(t.show.stars.get("round", 0) == clean + 1, "rounds: the last one ends with her")
			await press_sheet("stay")
			await frames(30)
			tidy("rounds")
		else:
			# he leaves in the corner
			god = true
			await _leave(t, "rounds")

## Every word of the table comes back in earnest: it reaches whoever stands there, also the dashes, and misses whoever is out of her lane.
func _all_back() -> void:
	var t: Node = await _guest_in(6)
	var g: BtGuest = t.guests[0]
	var seen := {}
	for what in t.own().signs.keys() + ["swing_long"]:
		var word: String = BtShow.word(what)
		if seen.has(word):
			continue
		seen[word] = true
		for aside in [false, true]:
			_place(nico(), 560, 280)
			nico().set_state("idle")
			_place(g.b, 600, 280)
			if word == "PROP":
				nico().equip_weapon("bat")
			await frames(2)
			g.tricks = 1
			g.b.hold = false
			_lands(g.b, what)
			g.clock = 0
			await until(func(): return g.trick_on and g.b.state == "attack", 150)
			var before := lost
			await frames(34)
			check(not str(g.b.atk.anim) in ["jump_kick", "jump_punch", "dropkick"], "all back: %s: she stands on the floor while she calls it (%s)" % [word, g.b.atk.anim])
			steer(Vector2(0, 1) if aside else Vector2.ZERO)
			await until(func(): return not g.firm, 260)
			steer(Vector2.ZERO)
			check((lost > before) != aside, "all back: %s: %s" % [word, "he has stepped aside, and it misses" if aside else "it hits whoever stands there"])
			check((nico().state == "knockdown") != aside, "all back: %s: what she calls out puts him down (%s)" % [word, nico().state])
			await _over(g, 260)
			nico().held = ""
			nico().weapon_spr.visible = false
			await until(func(): return nico().state == "idle" and g.b.state == "idle", 200)
	check(seen.size() == t.own().echo.size(), "all back: that was the whole table (%d of %d)" % [seen.size(), t.own().echo.size()])
	await _leave(t, "all back")

## The call lasts more than a second, so everything can end in the middle of it: her round, her evening, his.
func _mid_call() -> void:
	for how in ["bell", "beaten", "floored", "give_up"]:
		var t: Node = await _guest_in(6)
		var g: BtGuest = t.guests[0]
		_place(nico(), 560, 280)
		_place(g.b, 600, 280)
		g.tricks = 2 if how != "bell" else 1
		g.b.hold = false
		_lands(g.b, "slam_land")
		g.clock = 0
		await until(func(): return g.trick_on and g.b.state == "attack", 150)
		await frames(20)
		check(g.b.zone.visible and g.b.tell.visible, "mid call, %s: her mark lies on the floor" % how)
		match how:
			"bell":
				g.b.hp = int(g.b.max_hp * 0.6)
				check(await until(func(): return g.corner, 260) and not g.b.zone.visible and not g.b.in_armor_window() and not g.firm, "mid call: the bell waits for the blow, then both go")
				check(await until(func(): return not g.corner, 1500) and g.b.scripted_anim == "" and g.round_no == 2, "mid call: round two")
			"beaten":
				g.b.hp = 1
				var before := lost
				check(await until(func(): return g.out, 10), "mid call: whoever has nothing left does not finish the word")
				await frames(10)
				check(lost == before and not g.b.zone.visible and not g.b.tell.visible and not g.b.in_armor_window() and g.b.spin == 0.0, "mid call: and nothing of it is left")
				await until(func(): return w.top_menu() is ResultSheet, 1500)
				await press_sheet("stay")
				await frames(30)
				tidy("mid call, " + how)
				continue
			"floored":
				floor_him()
				check(await until(func(): return w.top_menu() is ResultSheet, 900), "mid call: he goes down for good, and the sheet comes")
				await press_sheet("stay")
				await frames(60)
				tidy("mid call, " + how)
				continue
		await _leave(t, "mid call, " + how)

## Her unannounced blows only shake him, however hard they are: the third star of the evening is a question of listening.
func _shaken() -> void:
	var t: Node = await _guest_in(6)
	var g: BtGuest = t.guests[0]
	for what in ["rook_uppercut", "e_counter", "jett_dash", "rook_combo"]:
		_place(nico(), 560, 290)
		_place(g.b, 584, 290)
		g.b.facing = -1
		nico().dizzy_meter = 0.0
		nico().combo_hits = 0
		await frames(2)
		var before := lost
		g.b.start_attack(what)
		var down := false
		for i in 50:
			await frames(1)
			down = down or nico().state == "knockdown"
		check(lost > before and not down, "shaken: %s hits him, and he stays on his feet (lost %d, %s)" % [what, lost - before, nico().state])
		await until(func(): return nico().state == "idle" and g.b.state == "idle", 200)
	# the same thing called out: that one counts
	_place(nico(), 560, 290)
	_place(g.b, 590, 290)
	g.b.hold = false
	_lands(g.b, "kick_c")
	g.word = "RISING KICK"
	g.from = "kick_c"
	g.clock = 0
	check(await until(func(): return nico().state == "knockdown", 260) and g.trick_on, "shaken: what she has called out floors him")
	await _over(g, 260)
	await _leave(t, "shaken")
	await frames(30)
	check(nico().combo_limit == 3, "shaken: and in the street three in a row floor him, as ever (%d)" % nico().combo_limit)

## One button and the stick, and more than half a second until he believes his ears: he steps out of her lane whenever she calls. Three
## evenings, and in at least two of them a whole round without lying on the floor (measured: 66 clean rounds of 72, in 24 evenings of 24).
func _clean(button: String) -> void:
	var stars := 0
	for i in 3:
		seed(i + 7)
		var t: Node = await _guest_in(6, 24, false)
		await until(func(): return t.fighting(), 1500)
		god = false
		var heard := 0
		var away := 0.0
		for k in 30000:
			if w.top_menu() is ResultSheet or t.show == null:
				break
			if not t.fighting():
				act(button, false)
				steer(Vector2.ZERO)
				await frames(4)
				continue
			var g: BtGuest = t.guests[0]
			var d: Vector2 = g.b.position - nico().position
			heard = heard + 1 if g.trick_on and g.b.state == "attack" else 0
			if heard > 36:
				if away == 0.0:
					away = 1.0 if nico().position.y < 281.0 else -1.0
				act(button, false)
				steer(Vector2(0, away))
			else:
				away = 0.0
				var near: bool = absf(d.x) < 30.0 and absf(d.y) < 9.0
				act(button, near and k % 4 < 2)
				if near:
					steer(Vector2.ZERO if signf(d.x) == float(nico().facing) else Vector2(signf(d.x), 0))
				else:
					steer(Vector2(0.0 if absf(d.x) < 22.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
			await frames(1)
		act(button, false)
		steer(Vector2.ZERO)
		god = true
		var n: int = t.show.stars.get("round", 0) if t.show != null else 0
		print("NOTE  clean %s: %d of 3 rounds without lying down, %s" % [button, n, w.top_menu().data.get("title", "?") if w.top_menu() is ResultSheet else "no sheet"])
		stars += 1 if n > 0 else 0
		if w.top_menu() is ResultSheet:
			check(not w.top_menu().data.lost, "clean %s: and he wins" % button)
			await press_sheet("stay")
		await frames(30)
	check(stars >= 2, "clean %s: whoever listens gets the star (%d of 3 evenings)" % [button, stars])

func _clean_punch() -> void:
	await _clean("punch")

func _clean_kick() -> void:
	await _clean("kick")


## One blow across both marks: one bell. And whoever gives up while Benny asks.
func _crossed() -> void:
	var t: Node = await _guest_in(6)
	var g: BtGuest = t.guests[0]
	g.tricks = 3
	g.b.hp = int(g.b.max_hp * 0.2)
	check(await until(func(): return g.corner, 10), "crossed: the bell")
	check(await until(func(): return not g.corner, 900), "crossed: round 2")
	check(g.rung == 2 and g.round_no == 2, "crossed: both marks are behind her")
	await frames(120)
	check(not g.corner, "crossed: it rings once, and this round is the last")
	await _leave(t, "crossed")
	t = await _guest_in(6)
	g = t.guests[0]
	g.tricks = 3
	auto_dialogue = false
	g.b.hp = int(g.b.max_hp * 0.6)
	await until(func(): return g.corner, 10)
	await frames(50)
	auto_dialogue = true
	await _leave(t, "crossed, on the way")

# ---------------------------------------------------------------- Birdie
func _catch() -> void:
	var t: Node = await _guest_in(7)
	var g: BtGuest = t.guests[0]
	# aside
	_place(nico(), 560, 290)
	_place(g.b, 620, 280)
	await _call(g)
	check(await until(func(): return is_instance_valid(g.lane), 200), "catch: a barrel, a lane")
	check(absf(g.b.position.x - nico().position.x) > 130.0 and g.lane.warn == 70, "catch: from a good distance, 70 ticks")
	await frames(34)
	await snap("birdie_1_catch")
	var before := lost
	_place(nico(), 560, 336)
	check(await _over(g, 400) and lost == before, "catch: out of the lane is an answer too")
	# asleep
	_place(nico(), 560, 290)
	await _call(g)
	check(await until(func(): return nico().state == "knockdown", 500), "catch: caught with the nose")
	check(absf(_part_of(nico(), lost - before) - 0.08) < 0.02, "catch: eight percent (%d)" % (lost - before))
	await _over(g)
	await frames(90)
	# GUARD
	_place(nico(), 560, 290)
	await _call(g)
	await until(func(): return is_instance_valid(g.lane), 200)
	nico().facing = 1 if g.b.position.x > nico().position.x else -1
	act("guard", true)
	check(await until(func(): return g.sent == 1, 300), "catch: GUARD catches it")
	act("guard", false)
	check(await until(func(): return is_instance_valid(g.barrel) and g.barrel.holder == g.b, 200), "catch: and she has it again")
	_place(nico(), nico().position.x, 336)
	await _over(g)
	# five in one game
	for round in 2:
		_place(nico(), 560, 290)
		await _call(g)
		await until(func(): return is_instance_valid(g.lane), 200)
		check(int(t.show.stars.get("rally", 0)) == 0, "catch: a new game counts from one")
		var hp: int = g.b.hp
		var seen := false
		while g.trick_on and g.act != "stand":
			await _clever(t, 7)
			if g.sent == 3 and not seen and round == 0:
				seen = true
				await snap("birdie_2_rally")
		if g.sent == 5:
			check(t.show.stars.get("rally", 0) == 5, "catch: five on the plate")
			check(_part_of(g.b, hp - g.b.hp) > 0.12, "catch: on her foot")
			await frames(8)
			await snap("birdie_3_foot")
			await _over(g)
			break
		await _over(g)
		await frames(60)
	check(g.sent == 5, "catch: five returns can be done (%d)" % g.sent)
	await _leave(t, "catch")

func _fetch(t: Node, x: float = 640.0) -> BtGuest:
	var g: BtGuest = t.guests[0]
	_place(nico(), x, 290)
	_place(g.b, 500, 270)
	g.b.hp = int(g.b.max_hp * (0.6 if g.pianos == 0 else 0.3))
	await _call(g)
	check(await until(func(): return g.carries, 500), "piano: she has it over her head")
	return g

func _piano() -> void:
	var t: Node = await _guest_in(7)
	var g: BtGuest = t.guests[0]
	_place(nico(), 600, 290)
	_place(g.b, 500, 270)
	g.b.hp = int(g.b.max_hp * 0.6)
	await _call(g)
	check(await until(func(): return is_instance_valid(g.piano), 300), "piano: she stands at the bandstand")
	await frames(24)
	await snap("birdie_4_lift")
	check(await until(func(): return g.carries, 100), "piano: up")
	check(g.b.is_hittable() and is_instance_valid(g.piano.walter), "piano: with Walter on it")
	await frames(60)
	check(_says("B flat"), "piano: \"I'm holding on to B flat, Miss Strand.\"")
	await snap("birdie_5_carry")
	var hp: int = g.b.hp
	check(await _fight("punch", func(): return g.left <= 3, 600), "piano: blows count down")
	await snap("birdie_6_three")
	check(await _fight("punch", func(): return not g.carries, 600), "piano: at 0 she sets it down")
	check(g.b.hp < hp and lost == 0, "piano: her arms were full all the time")
	check(await until(func(): return t.show.stars.get("gentle", 0) == 1, 60), "piano: like a cake")
	await frames(36)
	await snap("birdie_7_cake")
	check(g.b.is_hittable() and g.act == "stand", "piano: wide open")
	var u: int = g.piano.get_instance_id()
	check(await _over(g, 300) and is_instance_id_valid(u), "piano: she fights on, and it rolls home by itself")
	await frames(50)
	await snap("birdie_8_home")
	check(await until(func(): return not is_instance_id_valid(u), 200), "piano: it is home")
	check(room().npcs.all(func(n): return n.npc_id != "bt_walter"), "piano: and so is Walter")
	# at the other end of the ring, with one point of health left: she sets it down first
	g = await _fetch(t, 900)
	g.b.hp = 1
	g.tricks = 3
	check(await _fight("kick", func(): return not g.carries, 900), "piano: KICK does it as well")
	check(not g.out and t.state == "guest", "piano: nobody is beaten with a piano over her head")
	check(await until(func(): return t.show.stars.get("gentle", 0) == 2, 60), "piano: twice, and never dropped")
	check(await _fight("punch", func(): return t.state == "over", 600), "piano: and now she can be")
	await press_sheet("stay")
	await frames(30)
	tidy("piano")

func _dropped() -> void:
	var t: Node = await _guest_in(7)
	var g: BtGuest = await _fetch(t)
	# he stands there and watches her come
	check(await until(func(): return is_instance_valid(g.ring), 500), "dropped: too long, and she lets go")
	check(g.ring.warn == 72 and g.ring.lock == 48, "dropped: 72 ticks, the last 48 red")
	await frames(38)
	await snap("birdie_9_falls")
	var before := lost
	check(await until(func(): return lost > before, 80), "dropped: BOOM")
	check(absf(_part_of(nico(), lost - before) - 0.13) < 0.02, "dropped: thirteen percent (%d)" % (lost - before))
	await frames(12)
	await snap("birdie_10_boom")
	await frames(30)
	check(_says("All of them."), "dropped: \"That was the wrong note, Miss Strand. All of them.\"")
	check(await _over(g, 400) and t.show.stars.get("gentle", 0) == 0, "dropped: no star tonight")
	await frames(130)
	# he runs away from her until she has had enough, and steps off the ring
	g = await _fetch(t)
	var from: int = room().ticks
	while g.trick_on and not is_instance_valid(g.ring) and room().ticks - from < 700:
		if absf(g.b.position.x - nico().position.x) < 120.0:
			await _step(Vector2(60.0 if g.b.position.x < 640.0 else -60.0, 330.0 - nico().position.y))
		else:
			steer(Vector2.ZERO)
			await frames(1)
	check(room().ticks - from > 380 and is_instance_valid(g.ring), "dropped: seven seconds (%d)" % (room().ticks - from))
	before = lost
	steer(Vector2(1.0 if g.ring.position.x < 640.0 else -1.0, 0))
	await frames(70)
	steer(Vector2.ZERO)
	check(await _over(g, 400) and lost == before, "dropped: next to him")
	check(await until(func(): return room().things.is_empty(), 200), "dropped: it rolls home from there as well")
	await _leave(t, "dropped")

## The evening is over, or Nico is, while she holds it.
func _ends() -> void:
	var t: Node = await _guest_in(7)
	var g: BtGuest = await _fetch(t)
	floor_him()
	await until(func(): return w.top_menu() is ResultSheet, 900)
	check(room().things.is_empty() and room().npcs.all(func(n): return n.npc_id != "bt_walter"), "ends: he is down, and the piano is back where it was")
	await press_sheet("go")
	god = true
	await until(func(): return t.state == "guest", 300)
	await frames(10)
	_hush(t)
	g = await _fetch(t)
	await _leave(t, "ends")

# ---------------------------------------------------------------- in the middle of it
## Knocked out in the middle of the trick, at three different moments, AGAIN each time; then he gives up in the middle of it.
func _broken(no: int) -> void:
	var t: Node = await _guest_in(no)
	for wait in [20, 90, 170, 60]:
		var g: BtGuest = t.guests[-1]
		_place(nico(), 560, 290)
		_place(g.b, 620, 290)
		if no == 6:
			g.b.hold = false
			_lands(g.b, "punch_c")
		await _call(g)
		await frames(wait)
		if wait == 60:
			break
		floor_him()
		await until(func(): return w.top_menu() is ResultSheet, 900)
		check(room().things.filter(func(x): return not x is AfterThing or not x.pic in ["", "peanuts"]).is_empty() and room().lane_hazards.is_empty(), "broken %d at %d: nothing of the trick is left" % [no, wait])
		await press_sheet("go")
		god = true
		check(await until(func(): return t.state == "guest", 300), "broken %d: AGAIN" % no)
		await frames(10)
		_hush(t)
		check(t.guests.all(func(x): return x.tricks == 0 and not x.b.frozen and x.b.z == 0.0 and x.b.visible), "broken %d: a fresh guest" % no)
		check(not nico().frozen and nico().hp == GameState.max_hp(), "broken %d: a fresh Nico" % no)
	await _leave(t, "broken %d" % no)

func _broken_5() -> void:
	await _broken(5)

func _broken_6() -> void:
	await _broken(6)

func _broken_7() -> void:
	await _broken(7)

## Whoever does nothing at all sees it end.
func _idle() -> void:
	for no in [5, 6, 7]:
		var t: Node = await _guest_in(no, 18, false)
		god = false
		var from: int = room().ticks
		check(await until(func(): return w.top_menu() is ResultSheet, 60 * 120), "idle %d: it comes to an end" % no)
		print("NOTE idle %d: %.0f s" % [no, (room().ticks - from) / 60.0])
		await press_sheet("stay")
		god = true
		await frames(30)
		check(t.state == "", "idle %d: over" % no)
		tidy("idle %d" % no)

## Evening 8: they look in for one trick, short, and somebody else stands in the ring as well.
func _company() -> void:
	var t: Node = await _guest_in(1)
	for id in ["kowal", "mae", "birdie"]:
		var b: Boss = t.guest(id, Vector2(700, 260), 0.35)
		var g = b.brain
		g.visit = 20
		_place(nico(), 560, 290)
		if id == "mae":
			await frames(4)
			_lands(b, "kick")
		check(await until(func(): return g.trick_on, 300), "company: %s comes for the trick" % id)
		if id == "birdie":
			while g.trick_on and g.act != "stand":
				await _one_back(g)
			check(g.sent <= 1, "company: Birdie has one barrel, and no piano")
		check(await until(func(): return not g.trick_on, 1200), "company: %s has done it" % id)
		check(g.tricks == 1 and g.marks().size() == 1, "company: once, and the health waits for that one time")
		b.hp = int(b.max_hp * 0.3)
		await frames(200)
		check(g.tricks == 1 and room().work_lights.is_empty() and not (id == "mae" and g.corner), "company: %s only boxes now" % id)
		b.hp = 2
		for i in 60:
			if not g.out:
				b.receive_hit(nico(), Content.attack("punch_a"), 20.0, 1)
				await frames(6)
		check(g.out and t.state == "guest", "company: %s has tapped out, the evening goes on" % id)
		await frames(120)
		room().remove_actor(b)
	await _leave(t, "company")

func _one_back(g) -> void:
	var p := nico()
	if is_instance_valid(g.barrel) and is_instance_valid(g.lane):
		var off: float = g.barrel.position.x - p.position.x
		p.position.y = g.lane.position.y
		p.facing = 1 if off > 0.0 else -1
		if g.barrel.mode == 2 and absf(off) < 40.0:
			await tap("punch", 2)
			return
	await frames(1)

## The open ring: 60 percent of the health, the clock a third shorter, no corners, and the others in the ring as well.
func _ring() -> void:
	for row in [[21, "kowal"], [26, "mae"], [31, "birdie"]]:
		await evening("bw_bigtop", "x:900", {"level": 24, "lamps": 28, "after": {"bigtop": {"open_met": 1}}})
		var t: Node = After.parts.bigtop
		t.open_ring(row[0] + 4)
		check(await until(func(): return t.state == "guest" and not t.guests.is_empty(), 1500), "ring: %s in round %d" % [row[1], row[0] + 4])
		var g: BtGuest = t.guests[0]
		check(g.id == row[1] and g.pace < 0.7, "ring: a shorter clock (%s)" % g.pace)
		var from: int = room().ticks
		var corners := [false]
		var won: bool = await _fight("punch", func():
			corners[0] = corners[0] or g is BtGuest and g.get("corner") == true
			return g.out, 60 * 170)
		check(won and not corners[0], "ring: PUNCH alone, and no corners")
		print("NOTE ring %s: %.0f s, tricks %d" % [row[1], (room().ticks - from) / 60.0, g.tricks])
		t.give_up()
		await frames(60)
		tidy("ring " + str(row[1]))

# ---------------------------------------------------------------- the whole count
## Kowal digs three times and comes up beside him, Mae copies seven different things: the star, and the guest's hat with it.
func _whole_count() -> void:
	for no in [5, 6]:
		var t: Node = await _guest_in(no)
		for k in ["a", "b"] if no == 5 else ["a", "c"]:
			GameState.set_flag("bt_%d%s" % [no, k])
		var g: BtGuest = t.guests[0]
		var star := "bt_5c" if no == 5 else "bt_6b"
		var things := ["kick", "punch_c", "slam_land", "spin_sweep", "run_punch", "thrown_body", "jump_kick", "punch_a", "sweep", "throw"]
		var tries := 0
		while not GameState.has_flag(star) and tries < 10:
			_place(nico(), 560, 290 if no == 5 else 270)
			_place(g.b, 760 if no == 5 else 600, 280 if no == 5 else 270)
			await frames(4)
			if no == 5:
				await _call(g)
				await until(func(): return is_instance_valid(g.ring) and g.ring.t > g.ring.warn - 12, 400)
				await tap("jump", 3)
			else:
				g.b.hold = false
				_lands(g.b, things[tries])
				g.clock = 0
				await until(func(): return g.trick_on, 100)
			tries += 1
			await _over(g, 600)
			await frames(60)
		check(GameState.has_flag(star), "whole_count: %s after %d tries (%s)" % [star, tries, t.show.stars])
		check(GameState.has_prize("nightcap" if no == 5 else "feathers"), "whole_count: and the hat of the evening")
		await _leave(t, "whole_count")
