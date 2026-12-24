extends "res://tests/after_base.gd"
## Night Calls: one call from tap to tap (scripts/after/calls.gd), the board, and the kinds of calls.

const PARTS := ["frame", "lose", "hang", "way", "hangway", "late", "ownloss", "falls", "swept", "holdout", "decided", "oddly", "stacked", "hotter"]

func _frame() -> void:
	await evening("oq_kettle", "x:900", {"level": 18, "lamps": 14})
	var c: Node = After.parts.calls
	GameState.set_flag("calls_told")
	var over := [null]
	c.ended.connect(func(won): over[0] = won)
	var k: CallKind = await ring("nc_oq_ball")
	check(k != null and room().room_id == "oq_chainlot", "frame: the bus takes him there")
	check(GameState.night and room().has_meta("night"), "frame: it is night")
	check(room().closed and nico().control_enabled, "frame: the street is closed, and he can move")
	check(After.job == c and enemies().size() == 3, "frame: three men stand there")
	check(w.hud.job.bell_rows.size() == 2, "frame: two bells")
	check(w.hud.timer_label.text == "CORNER 0/%d" % k._all(), "frame: how many are down (%s)" % w.hud.timer_label.text)
	check(k.warn([70, 95]) == 70 and not k.twist("rain") and c.gift("candle") == 0 and c.gift("candle", 1) == 1 and c.gift("candle", -1) == 0,
		"frame: warnings, twists, gifts")
	check(Story.errand_calls.has("call") and Story.errand_calls.has("stop"), "frame: foes of a call and of a stop may run errands")
	await snap("call_begin")
	check(await brawl("punch", func(): return c.state == "over", 9000), "frame: PUNCH alone wins it")
	await snap("call_handled")
	check(await until(func(): return w.top_menu() is ResultSheet, 600), "frame: the sheet comes")
	await frames(150)
	await snap("call_sheet")
	await press_sheet("stay")
	check(over[0] == true, "frame: it was won")
	check(await until(func(): return After.job == null and not w.transitioning, 600), "frame: he stays")
	await frames(60)
	check(room().room_id == "oq_chainlot" and not GameState.night, "frame: in the same street by day")
	check(c.book().get("won", 0) == 1 and c.known("nc_oq_ball")[0] == 1, "frame: and it is written down")
	tidy("frame")

func _lose() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	god = false
	var k: CallKind = await ring("nc_oq_ball", 2)
	check(k != null and k.heat == 2, "lose: heat 2")
	for i in 2:
		nico().hp = 0
		nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "lose: THE LINE WENT DEAD, not the usual menu")
		await press_sheet("go")
		check(await until(func(): return c.state == "call", 900), "lose: TRY AGAIN goes straight there")
		check(c.heat == maxi(0, 1 - i) and nico().hp == GameState.max_hp(), "lose: a little less hot, and he is fresh (%d)" % c.heat)
		await frames(20)
	god = true
	var before: int = GameState.cash
	check(await brawl("kick", func(): return c.state == "over", 9000), "lose: KICK alone wins it")
	await press_sheet("stay")
	check(GameState.cash > before, "lose: paid")
	check(c.book().get("won", 0) == 1, "lose: once")
	check(await until(func(): return After.job == null and not w.transitioning, 600), "lose: he stays")
	await frames(60)
	tidy("lose")

## A call that goes on in the next street: the record plays on, its time stands still, and only who was beaten counts.
func _way() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	c.scripts = {"clear": "res://tests/after_two_streets.gd"}
	var k: CallKind = await ring("nc_oq_ball")
	var foes := enemies()
	check(foes.size() == 2, "way: two men in the first street")
	check(await brawl("punch", func(): return c.state == "way", 3000), "way: one is down, and on it goes")
	var left: int = c.clock
	check(await until(func(): return c.state == "call", 600), "way: into the next street")
	check(room().room_id == "oq_brickrow" and GameState.night and room().closed and nico().control_enabled, "way: by night, and closed")
	check(left - c.clock < 20, "way: the time of the record stood still (%d)" % (left - c.clock))
	check(enemies().size() == 2 and k.standing().size() == 2 and not foes.any(func(e): return is_instance_valid(e)), "way: whoever stood in the last street stayed there")
	check(c.plays() == Content.room("oq_chainlot").get("music", "") and k.form() == "A", "way: the record is still the same")
	check(await brawl("kick", func(): return c.state == "over", 3000), "way: and won there")
	await press_sheet("stay")
	check(await until(func(): return After.job == null and not w.transitioning, 600), "way: he stays")
	await frames(60)
	check(room().room_id == "oq_brickrow" and not GameState.night and c.plays() == "", "way: in the second street, by day")
	tidy("way")

## The same, and he hangs up in the second street.
func _hangway() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	c.scripts = {"clear": "res://tests/after_two_streets.gd"}
	await ring("nc_oq_ball")
	await brawl("punch", func(): return c.state == "way", 3000)
	await until(func(): return c.state == "call", 600)
	c.give_up()
	check(await until(func(): return After.job == null and not w.transitioning, 600), "hangway: he hangs up")
	await frames(60)
	check(room().room_id == "oq_brickrow" and c.plays() == "" and not GameState.night, "hangway: and stands in the second street by day")
	tidy("hangway")

func _hang() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	await ring("nc_oq_ball")
	c.give_up()
	check(await until(func(): return After.job == null and not w.transitioning, 600), "hang: he hangs up")
	await frames(60)
	check(room().room_id == "oq_chainlot" and not GameState.night, "hang: and stands there by day")
	tidy("hang")

## The record is over while he falls: the shutter has held, and what is decided stays decided.
func _late() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	var res := [null]
	c.ended.connect(func(won): res[0] = won)
	await ring("nc_oq_suds")
	floor_him()
	c.clock = 1
	check(await until(func(): return c.state == "over", 60) and not w.defeated, "late: the last note while he falls (%s)" % nico().state)
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "late: the sheet comes all the same (%s, %s)" % [c.state, nico().state])
	check(not nico().dead and nico().hp > 0, "late: and he is on his feet")
	await press_sheet("stay")
	check(res[0] == true and c.book().get("won", 0) == 1, "late: the shop has been minded")
	check(await until(func(): return After.job == null and not w.transitioning, 600), "late: it is over")
	await frames(60)
	check(not nico().dead and nico().hp > 0 and not w.defeated, "late: he can go on")
	god = true
	tidy("late")

## Lost in the way of its kind (the shutter is up), not knocked out: that costs heat just the same. And what is over cannot be hung up.
func _ownloss() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	c.book()["heat"] = {"old_quarter": 5}
	var k: CallKind = await ring("nc_oq_suds", 5)
	check(c.quit_word() != "", "ownloss: he may hang up")
	k.hp = 0.0
	check(await until(func(): return c.state == "over", 600) and c.quit_word() == "", "ownloss: now it is too late for that")
	await until(func(): return w.top_menu() is ResultSheet, 900)
	check(c.board.heat_of("old_quarter") == 3 and int(c.book().get("lost_row", 0)) == 1, "ownloss: two steps cooler (%d)" % c.board.heat_of("old_quarter"))
	god = false
	nico().hp = 20
	await press_sheet("go")
	check(await until(func(): return c.state == "call", 900) and nico().hp == GameState.max_hp(), "ownloss: he tries again well rested (%d)" % nico().hp)
	god = true
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	await frames(60)
	tidy("ownloss")

## He goes down at the end of a street, behind the thief: he is not carried into the next one, the line goes dead.
func _falls() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	var k: CallKind = await ring("nc_oq_tuba")
	k.thief.position.x = k.x1 - 30.0
	check(await until(func(): return k.mode == "gone", 300), "falls: the thief is round the corner")
	nico().position.x = k.x1 - 90.0
	floor_him()
	nico().position.x = k.x1 - 40.0
	check(await until(func(): return w.top_menu() is ResultSheet, 1200), "falls: the line went dead (%s, %s)" % [c.state, nico().state])
	check(room().room_id == "oq_kettle", "falls: in the street where he lies")
	await press_sheet("go")
	check(await until(func(): return c.state == "call", 900), "falls: and again")
	god = true
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	await frames(60)
	tidy("falls")

## The last three go home at once: their numbers stand above each other, one of them says something, and their money is not left lying.
func _swept() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	var k: CallKind = await ring("nc_oq_suds")
	for i in 4:
		k.put("dogs_brawler", nico().position + Vector2(60.0 + i * 6.0, 0))
	room().spawn_weapon_pickup("broom", nico().position + Vector2(90, 20), 0, 0.0)
	room().spawn_cash(40, nico().position + Vector2(-120, 20))
	await frames(4)
	var before: int = GameState.cash
	c.clock = 1
	await until(func(): return c.state == "over", 60)
	await frames(2)
	var words: Array = room().fx_root.get_children().filter(func(f): return f is FX and f.has_meta("words"))
	check(words.size() >= 4, "swept: everybody's numbers (%d)" % words.size())
	for i in words.size():
		for j in i:
			check(absf(words[i].position.y - words[j].position.y) > 9.0 or absf(words[i].position.x - words[j].position.x) >= 50.0, "swept: %d and %d can both be read" % [i, j])
	check(room().bubbles.filter(func(b): return is_instance_valid(b) and b.who != null).size() <= 1, "swept: one of them speaks")
	await snap("swept")
	await until(func(): return c.state == "over" and w.top_menu() is ResultSheet, 600)
	check(room().pickups.filter(func(p): return p.kind in ["weapon", "cash"]).is_empty(), "swept: nothing lies about")
	check(GameState.cash >= before + 40, "swept: the money is his")
	await press_sheet("stay")
	await until(func(): return After.job == null and not w.transitioning, 600)
	await frames(60)
	tidy("swept")

## Where the record is the time he has to hold out, nobody makes it longer to do him a favor.
func _holdout() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	var row: Dictionary = c.find("nc_cm_fong")
	var usual: int = c.record(row)
	Settings.difficulty = "relaxed"
	check(c.record(row) <= usual and usual <= 6000, "holdout: Relaxed holds the shutter no longer than others (%d, %d)" % [c.record(row), usual])
	check(c.record(c.find("nc_ul_barber")) > 6000, "holdout: but has longer for the rest")
	Settings.difficulty = "normal"
	check(not c.board.twist_fits("tess", row), "holdout: four minutes with Tess are not for a shutter")

## The man in the hat, or the man in the ring, has had his last blow, and Nico goes down in the same moment: it is won, he is helped up.
func _decided() -> void:
	for id in ["nc_hat_cm", "nc_oq_benny"]:
		await evening("oq_kettle", "x:900", {"level": 18})
		var c: Node = After.parts.calls
		var res := [null]
		c.ended.connect(func(won): res[0] = won)
		var k: CallKind = await ring(id)
		if id == "nc_hat_cm":
			nico().position = k.man.position + Vector2(-60, 0)
			check(await until(func(): return k.on, 1200), "decided: the fight with the hat has begun")
			floor_him()
			k.man.take_damage_and_react(nico(), {"hitstun": 10, "kb": 20}, 99999.0, 1, true)
		else:
			floor_him()
			k._sits()
		check(k.decided() and nico().hp <= 0, "decided: %s, both of them are down" % id)
		for i in 400:                    # a thumb for the hand he holds out, and for the chalk
			if w.top_menu() is ResultSheet:
				break
			await tap("punch", 2)
			await frames(8)
		check(await until(func(): return w.top_menu() is ResultSheet, 300), "decided: %s, the sheet comes (%s)" % [id, c.state])
		check(is_equal_approx(Engine.time_scale, 1.0) and not nico().dead, "decided: %s, he stands, and time runs as always (%.1f)" % [id, Engine.time_scale])
		await press_sheet("stay")
		check(res[0] == true, "decided: %s is won" % id)
		await until(func(): return After.job == null and not w.transitioning, 600)
		await frames(60)
		god = true
		tidy("decided " + id)

## An odd call cannot be lost: hanging up costs no heat, and the pause menu does not say it does.
func _oddly() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	c.book()["heat"] = {"canal_market": 5}
	await ring("nc_odd_reception")
	check(not "lost" in c.quit_ask() and not "lost" in c.quit_note(), "oddly: nothing is lost (%s)" % c.quit_ask())
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	check(c.board.heat_of("canal_market") == 5 and int(c.book().get("lost_row", 0)) == 0, "oddly: as hot as before (%d)" % c.board.heat_of("canal_market"))
	check(c.board.cards()[0].id == "nc_odd_reception", "oddly: and it is on the board again")
	await frames(60)
	tidy("oddly")

## Two numbers at once over an older one that has risen a little: each has its own line.
func _stacked() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var at: Vector2 = nico().position + Vector2(0, -50)
	room().float_text(at, "+1 XP")
	var words := func() -> Array: return room().fx_root.get_children().filter(func(f): return f.has_meta("words") and not f.is_queued_for_deletion()).map(func(f): return f.position.y)
	await until(func(): return words.call()[0] <= at.y - 14.0, 60)
	room().float_text(at, "+2 XP")
	room().float_text(at, "+3 XP")
	var ys: Array = words.call()
	ys.sort()
	check(ys.size() == 3 and ys[1] - ys[0] >= 13.9 and ys[2] - ys[1] >= 13.9, "stacked: three lines, none on another (%s)" % [ys])
	tidy("stacked")

## Heat begins only when all three lamps of a district burn. The sheet of the call that lights the third says so, once, and from the next
## one on it grows with every call he wins there.
func _hotter() -> void:
	await evening("oq_kettle", "x:900", {"level": 18, "lamps": 28})
	var c: Node = After.parts.calls
	for f in ["calls_told", "nc_old_quarter_2", "nc_old_quarter_3"]:
		GameState.set_flag(f)
	c.book().merge({"shows": 1, "at": {"old_quarter": 1}, "won": 9, "taken": 9}, true)
	var heats: Array = []
	var quotes: Array = []
	for i in 3:
		await ring("nc_oq_ball")
		for k in 200:
			if w.top_menu() is ResultSheet:
				break
			if c.state == "call":
				kill_all()
			await frames(15)
		check(w.top_menu() is ResultSheet and c.known("nc_oq_ball")[0] == i + 1, "hotter: call %d is won" % i)
		quotes.append(str(w.top_menu().data.get("quote", ["", ""])[1]))
		heats.append(c.board.heat_of("old_quarter"))
		if i == 0:
			w.top_menu().hurry()
			await frames(40)
			await snap("hotter")
		await press_sheet("stay")
		await until(func(): return After.job == null and not w.transitioning, 900)
		await quiet_moment()
	check(heats == [0, 1, 2], "hotter: nothing yet, then a step with every call (%s)" % [heats])
	check("hotter" in quotes[0] and not "hotter" in quotes[1] and not "hotter" in quotes[2], "hotter: and he is told so, once (%s)" % [quotes])
	tidy("hotter")
