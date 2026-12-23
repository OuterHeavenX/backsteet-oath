extends "res://tests/after_base.gd"
## Night Calls: one call from tap to tap (scripts/after/calls.gd), the board, and the kinds of calls.

const PARTS := ["frame", "lose", "hang", "way", "hangway"]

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
