extends "res://tests/after_base.gd"
## Line 4 to the sea: a service (scripts/after/line.gd), its stops (stop_<id>.gd) and platforms.

const PARTS := ["frame", "lose", "platforms", "guardian", "dodgers", "drill_men"]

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

## The four platforms without a rule of their own: two waves, a quiet one, and the same person twice.
func _platforms() -> void:
	await evening("sx_landing", "x:500", {"level": 22, "lamps": 28, "after": {"line_ever": {"services": 2}}})
	var worth := [null]
	After.parts.line.stopped.connect(func(v): worth[0] = v)
	var p: LinePlatform = await platform_at("sx_canal", "rush", {"sec": 2})
	check(enemies().size() == 5 and enemies().all(func(e): return e.hold), "platforms: five of them are at work on the platform")
	check(await brawl("punch", func(): return worth[0] != null, 14000) and worth[0].get("coins", 0) == 3, "platforms: two waves, three coins")
	await frames(30)
	tidy("platforms")
	worth[0] = null
	p = await platform_at("sx_kettle", "quiet")
	check(enemies().is_empty(), "platforms: nobody fights on a quiet one")
	steer(Vector2.LEFT)
	check(await until(func(): return worth[0] != null, 3000) and worth[0].get("coins", 0) == 1, "platforms: one coin for walking through")
	steer(Vector2.ZERO)
	await frames(30)
	tidy("platforms, quiet")

func _guardian() -> void:
	await evening("sx_landing", "x:500", {"level": 22, "lamps": 28})
	var worth := [null]
	After.parts.line.stopped.connect(func(v): worth[0] = v)
	await platform_at("sx_salt", "guardian", {"sec": 1})
	var b: Boss = enemies().filter(func(e): return e is Boss)[0]
	check(b.boss_id == "boggs" and GameState.has_flag("sx_salt_seen") and not GameState.has_flag("sx_salt_open"), "guardian: Mr. Boggs waits, Salt Street has been seen")
	var full := b.max_hp
	check(await brawl("kick", func(): return worth[0] != null, 14000), "guardian: KICK alone wins")
	check(worth[0].get("coins", 0) == 4 and GameState.has_flag("sx_salt_open") and GameState.has_flag("boss_boggs"), "guardian: and the station is open")
	await frames(30)
	tidy("guardian")
	worth[0] = null
	await platform_at("sx_salt", "guard", {"sec": 1})
	b = enemies().filter(func(e): return e is Boss)[0]
	check(absf(b.max_hp - 0.6 * full) < 3.0, "guardian: the next time he comes with 60 percent")
	floor_him()
	check(await until(func(): return worth[0] != null, 900) and worth[0].is_empty(), "guardian: lost is worth nothing")
	god = true
	await frames(60)
	check(not room().boss_active and enemies().is_empty(), "guardian: and nobody is left on the platform")
	tidy("guardian, lost")

## After Opening Day: people without a ticket in the odd sections, inspectors in the even ones. And three records at most.
func _dodgers() -> void:
	await evening("sx_landing", "x:500", {"level": 24, "lamps": 28})
	GameState.set_flag("sx_day")
	var l: Node = After.parts.line
	var worth := [null]
	l.stopped.connect(func(v): worth[0] = v)
	await stop_at("check", {"sec": 3})
	check(l.dodging() and enemies().size() == 3 and enemies().all(func(e): return e.gang in ["rats", "saints"]), "dodgers: two old gangs in the third section")
	await snap("dodgers")
	check(await brawl("punch", func(): return worth[0] != null, 14000) and worth[0].get("coins", 0) == 2, "dodgers: every one of them has bought a ticket")
	await frames(30)
	tidy("dodgers")
	worth[0] = null
	await stop_at("check", {"sec": 2, "part": "B"})
	check(not l.dodging() and enemies().all(func(e): return e.gang == "insp"), "dodgers: inspectors in the second")
	l.give_up()
	check(await until(func(): return worth[0] != null, 900) and worth[0].is_empty() and enemies().is_empty(), "dodgers: given up in the pause menu")
	await frames(60)
	for id in ["rain", "quiet", "mother", "sundays"]:
		l.records.put_on(id)
	check(l.records.on == ["quiet", "mother", "sundays"] and l.has_record("mother") and not l.has_record("rain"), "records: three play, the oldest has made room")
	l.records.spent["mother"] = true
	check(not l.has_record("mother") and l.records.offer().size() == 3 and not "kettle" in l.records.rows().keys().filter(func(i): return i in l.records.offer(20)), "records: what is used up is over, and the rare one waits")
	l.records.end_service()
	check(l.records.on.is_empty(), "records: the service is over")
	check(l.lost_next().get("id", "") == "runner", "somebody lost: the runner is the first")
	tidy("dodgers, records")

## Whoever practices the full minute takes his time: at heat 5 the drill must not bring eleven of them.
func _drill_men() -> void:
	for where in ["stop", "platform"]:
		await evening("sx_landing", "x:500", {"level": 20, "lamps": 28, "after": {"line_ever": {"services": 9}}})
		GameState.set_flag("sx_day")
		var l: Node = After.parts.line
		var worth := [null]
		var most := [0]
		l.stopped.connect(func(v): worth[0] = v, CONNECT_ONE_SHOT)
		if where == "stop":
			l.play_stop("drill", {"sec": 2, "heat": 5})
		else:
			l.play_platform("sx_canal", "drill", {"sec": 2, "heat": 5})
		await until(func(): return l.stop != null, 900)
		check(await brawl("punch", func():
			if l.stop != null and is_instance_valid(l.stop):
				most[0] = maxi(most[0], l.stop.men.size())
				for e in l.stop.standing():
					e.hp = mini(e.hp, 10)
			return worth[0] != null, 14000), "drill_men, %s: it ends" % where)
		check(most[0] == 7 and worth[0] is Dictionary and worth[0].get("coins", 0) == 3, "drill_men, %s: five and two (%d, %s)" % [where, most[0], worth[0]])
		await quiet_moment()
