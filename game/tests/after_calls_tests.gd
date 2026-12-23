extends "res://tests/after_base.gd"
## Night Calls: one call from tap to tap (scripts/after/calls.gd), the board, and the kinds of calls.

const PARTS := ["frame", "lose", "hang"]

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
	check(await brawl("punch", func(): return c.state == "over", 9000), "frame: PUNCH alone wins it")
	check(await until(func(): return w.top_menu() is ResultSheet, 600), "frame: the sheet comes")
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

func _hang() -> void:
	await evening("oq_kettle", "x:900", {"level": 18})
	var c: Node = After.parts.calls
	await ring("nc_oq_ball")
	c.give_up()
	check(await until(func(): return After.job == null and not w.transitioning, 600), "hang: he hangs up")
	await frames(60)
	check(room().room_id == "oq_chainlot" and not GameState.night, "hang: and stands there by day")
	tidy("hang")
