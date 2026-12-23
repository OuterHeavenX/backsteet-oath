extends "res://tests/after_base.gd"
## Line 4 to the sea: a service (scripts/after/line.gd), its stops (stop_<id>.gd) and platforms.

const PARTS := ["frame", "lose"]

func _frame() -> void:
	await evening("sx_landing", "x:500", {"level": 18, "lamps": 28, "after": {"line_ever": {"services": 2}}})
	var l: Node = After.parts.line
	var worth := [null]
	l.stopped.connect(func(v): worth[0] = v)
	var s: LineStop = await stop_at("check", {"sec": 2, "part": "B"})
	check(s != null and s.ox == 760.0 and room().room_id == "sx_bore", "frame: he is in the second half of the bore")
	check(enemies().size() == 3 and enemies().all(func(e): return e.hold), "frame: three of them stand in a row and wait")
	check(await brawl("punch", func(): return worth[0] != null, 14000), "frame: PUNCH alone wins TICKET CHECK")
	check(worth[0] is Dictionary and worth[0].get("coins", 0) == 2, "frame: two coins")
	await frames(30)
	tidy("frame")
	worth[0] = null
	s = await stop_at("check", {"sec": 1, "room": "sx_salt"})
	check(s != null and s.part_name == "P" and room().room_id == "sx_salt", "frame: the same on the platform of Salt Street")
	check(await brawl("kick", func(): return worth[0] != null, 14000), "frame: KICK alone wins it there")
	await frames(30)
	tidy("frame, platform")

func _lose() -> void:
	await evening("sx_landing", "x:500", {"level": 18, "lamps": 28})
	var worth := [null]
	After.parts.line.stopped.connect(func(v): worth[0] = v)
	await stop_at("check")
	floor_him()
	check(await until(func(): return worth[0] != null, 900) and worth[0].is_empty(), "lose: the stop is worth nothing")
	god = true
	await frames(60)
	check(nico().hp > 0 and enemies().is_empty(), "lose: and he is on his feet again")
	tidy("lose")
