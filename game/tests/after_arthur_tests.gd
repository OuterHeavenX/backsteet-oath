extends "res://tests/after_base.gd"
## The last two platforms of line 4: Kettle Street with Miss Crisp, and THE 6:15 with the stationmaster nobody hits (scripts/after:
## platform_sx_kettle.gd boss_crisp.gd platform_sx_sea.gd boss_arthur.gd arthur.gd). The parts that end in a number play the whole fight
## at that level, once with every kind of player; they print how long it took.

const PARTS := ["crisp16", "crisp18", "crisp24", "crisp30", "stains", "crisp_scene", "kettle", "sea16", "sea18", "sea24", "sea30", "questions", "blows",
	"nothing", "late", "late_skip", "rows", "pier", "drill", "drill_again", "lost", "courtesy", "evenings"]

var worth := [null]
var took := 0

func _open(level: int, opts: Dictionary = {}) -> Node:
	var o := {"level": level, "lamps": 28, "after": {"line_ever": {"services": 3}}}
	o.merge(opts, true)
	await evening("sx_landing", "x:500", o)
	if OS.get_environment("RELAXED") != "":
		Settings.difficulty = "relaxed"
	var l: Node = After.parts.line
	if l.stopped.is_connected(_paid):
		l.stopped.disconnect(_paid)
	l.stopped.connect(_paid)
	return l

func _paid(v: Dictionary) -> void:
	worth[0] = v

func _ended() -> bool:
	return worth[0] != null

## Lets him play until it is over; how long that took is said in seconds of the game.
func _timed(what: String, play: Callable, lo: float, hi: float, over: Callable = _ended) -> void:
	var from: int = room().ticks
	await play.call(over)
	took = room().ticks - from if room() != null else 0
	var secs := took / 60.0
	print("NOTE %s: %.0f s%s" % [what, secs, "" if over.call() else " and it is NOT over"])
	check(over.call(), what + ": it comes to an end")
	check(secs >= lo and secs <= hi, "%s: %.0f s, between %d and %d wanted" % [what, secs, lo, hi])
	steer(Vector2.ZERO)

## WHO=PUNCH in the environment: only this kind of player.
func _wanted(who: String) -> bool:
	return OS.get_environment("WHO") in ["", who]

# ---------------------------------------------------------------- players
## Goes there; true when he stands there, two frames each time.
func _toward(at: Vector2, near: Vector2 = Vector2(5, 5)) -> bool:
	var d := at - nico().position
	var x := 0.0 if absf(d.x) <= near.x else signf(d.x)
	var y := 0.0 if absf(d.y) <= near.y else signf(d.y)
	var was: float = nico().position.x
	steer(Vector2(x, y if _round == 0 else 1.0))
	await frames(2)
	if x != 0.0 and _round == 0:                       # a crate on the way: a thumb steers round it
		_stuck = _stuck + 1 if nico() != null and nico().can_act() and absf(nico().position.x - was) < 0.3 else 0
		if _stuck > 10:
			_stuck = 0
			_round = 24
	_round = maxi(0, _round - 1)
	return x == 0.0 and y == 0.0

var _stuck := 0
var _round := 0

func _strike_at(at: Vector2, button: String) -> void:
	var d := at - nico().position
	if absf(d.x) < 30.0 and absf(d.y) < 9.0:
		steer(Vector2.ZERO if signf(d.x) == float(nico().facing) or absf(d.x) < 4.0 else Vector2(signf(d.x), 0))
		await tap(button, 2)
	else:
		steer(Vector2(0.0 if absf(d.x) < 22.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
		await frames(2)

## Hits whoever is nearest, with one button: the player who has not read a word.
func _plain(button: String) -> Callable:
	return func(over: Callable): await brawl(button, over, 21600)

## Spills buckets while she stands, and strikes while she kneels.
func _mess(over: Callable) -> void:
	var t := 0
	while t < 20000 and not over.call():
		t += 2
		var s = After.parts.line.stop
		var b: Boss = null
		for e in enemies():
			if e is Boss:
				b = e
		if s == null or b == null or nico() == null:
			await frames(4)
			continue
		var full: Array = s.buckets.filter(func(q): return is_instance_valid(q) and q.frame == 0)
		full.sort_custom(func(p, q): return p.position.distance_to(nico().position) < q.position.distance_to(nico().position))
		if b.brain.spot.is_empty() and s.ground.count() < 2 and not full.is_empty():
			await _strike_at(full[0].position, "punch")
		else:
			await _strike_at(b.position, "punch")

## The man with the little clock first, then a question, then whoever is nearest.
func _clever(over: Callable) -> void:
	await _sea_player(over, true, true, true)

func _asker(over: Callable) -> void:
	await _sea_player(over, false, true, false)

func _hitter(over: Callable) -> void:
	await _sea_player(over, true, false, true)

func _sea_player(over: Callable, men: bool, asks: bool, fights: bool) -> void:
	var t := 0
	while t < 24000 and not over.call():
		t += 2
		var s = After.parts.line.stop
		if s == null or nico() == null or s.flaps == null or s.over:
			steer(Vector2.ZERO)
			await frames(4)
			continue
		var him: NPC = s.arthur.him
		var who: Enemy = null
		if men:
			for r in s.rows:
				if r.state in ["man", "doing"] and s._foe(r) != null:
					who = r.man
		if who != null:
			await _strike_at(who.position, "punch")
		elif asks and s.arthur.can_ask():
			if await _toward(him.position + Vector2(24.0 if nico().position.x > him.position.x else -24.0, 0), Vector2(9, 7)):
				await tap("punch" if men else "interact", 2)      # his fists would hit whoever stands beside him as well
		elif fights and not enemies().is_empty():
			var near: Enemy = enemies()[0]
			for e in enemies():
				if e.position.distance_to(nico().position) < near.position.distance_to(nico().position):
					near = e
			await _strike_at(near.position, "punch")
		else:
			await _toward(him.position + Vector2(64.0 if nico().position.x > him.position.x else -64.0, 20), Vector2(14, 14))

func _idle(over: Callable) -> void:
	steer(Vector2.ZERO)
	await until(over, 24000)

# ---------------------------------------------------------------- Miss Crisp
func _crisp(level: int) -> void:
	for who in [["PUNCH", _plain("punch"), 55.0, 170.0], ["KICK", _plain("kick"), 55.0, 200.0], ["buckets", _mess, 40.0, 150.0]]:
		if not _wanted(who[0]):
			continue
		await _open(level)
		GameState.set_flag("sx_hatch")                  # else callers.gd offers him the stairs home as soon as she is beaten
		worth[0] = null
		await platform_at("sx_kettle", "guardian", {"sec": 3})
		await _boxes()
		check(room().boss_active, "crisp: the fight has begun")
		var s = After.parts.line.stop
		var b: Boss = enemies().filter(func(e): return e is Boss)[0]
		await _timed("Miss Crisp, level %d, %s" % [level, who[0]], who[1], who[2], who[3])
		if is_instance_valid(b) and b.brain != null:
			print("NOTE   ", b.brain.log, " stains ", KettleFloor.of(room()).made)
		check(_ended() and worth[0].get("coins", 0) == 4 and GameState.has_flag("sx_kettle_open"), "crisp: Kettle Street is open")
		await frames(40)
		tidy("crisp")

func _crisp16() -> void: await _crisp(16)
func _crisp18() -> void: await _crisp(18)
func _crisp24() -> void: await _crisp(24)
func _crisp30() -> void: await _crisp(30)

## Waits until all has been said and the fight runs; the boxes are tapped away by themselves.
func _boxes(limit: int = 1800) -> void:
	await frames(20)
	await until(func(): return not w.dialogue_active() and not room().cutscene and not Story.busy, limit)

func _stains() -> void:
	await _open(20)
	await platform_at("sx_kettle", "guard", {"sec": 3})
	var s = After.parts.line.stop
	var b: Boss = enemies()[0]
	check(s.buckets.size() == 4 and s.ground.count() == 0 and is_instance_valid(s.tiles), "stains: four buckets, no stain, five white tiles")
	await until(func(): return absf(b.position.x - nico().position.x) < 90.0, 600)
	await snap("crisp_stands")
	b.hold = true
	b.position = Vector2(800, 262)
	await until(func(): return nico().can_act(), 200)
	nico().position = Vector2(634, 326)
	nico().facing = 1
	await tap("punch", 2)
	await frames(24)
	check(s.ground.count() == 2, "stains: a blow at a bucket is as good as two")
	b.hold = false
	check(await until(func(): return b.brain.kneeling > 12, 500), "stains: she goes, kneels and wipes")
	var hp := b.hp
	nico().position = b.position + Vector2(-24, 0)
	nico().facing = 1
	await snap("crisp_wipes")
	for i in 5:
		await tap("punch", 2)
		await frames(12)
	check(b.hp < hp - 15 and b.brain.kneeling > 0 and b.state != "knockdown", "stains: every blow counts, and she wipes on")
	check(await until(func(): return s.ground.count() == 0, 400), "stains: then it is clean")
	nico().set_state("knockdown")
	nico().z = 6.0
	check(await until(func(): return s.ground.count() >= 1, 200), "stains: his own fall leaves one too")
	for x in [500, 700, 900, 1000, 800, 560, 620, 760]:
		s.ground.stain(Vector2(x, 300))
	check(s.ground.stains.size() == 6, "stains: six at most")
	b.hp = int(b.max_hp * 0.49)
	await frames(200)
	check(enemies().size() == 3, "stains: the gentlemen have come")
	await until(func(): return enemies().any(func(e): return e.scripted_anim == "wipe" and not e is Boss), 600)
	await snap("crisp_gentlemen")
	worth[0] = null
	After.parts.line.give_up()
	floor_him()
	await until(_ended, 900)
	god = true
	await frames(60)
	check(room().get_node("KettleFloor").stains.is_empty() and w.hud.get_children().all(func(c): return not c is LineFlaps), "stains: the floor is clean when he is carried out")
	tidy("stains, lost")

func _crisp_scene() -> void:
	await _open(20)
	await w.change_room("sx_kettle", "x:1000")
	GameState.set_flag("sx_kettle_open")
	GameState.set_flag("sx_hatch")               # or the stairs would offer themselves (callers.gd)
	for skip in [false, true]:
		var done := [false]
		var run := func():
			await After.boss_defeated(room(), "crisp")
			done[0] = true
		auto_dialogue = skip
		run.call()
		if not skip:
			await until(func(): return w.dialogue_active(), 400)
			await frames(50)
			await snap("crisp_after")
			auto_dialogue = true
		await _boxes(2400)
		check(await until(func(): return done[0], 1200), "crisp_scene: it comes to its end")
		check(not room().cutscene and not Story.busy and room().find_npc("crisp") != null, "crisp_scene: she stands at her stain")
	nico().position = Vector2(560, 290)
	steer(Vector2.LEFT)
	await frames(170)
	steer(Vector2.ZERO)
	var mop: NPC = room().find_npc("sx_mop")
	check(mop == null, "crisp_scene: the old man with the mop comes when the room is entered")
	await w.change_room("sx_kettle", "x:1000")
	steer(Vector2.LEFT)
	await frames(200)
	mop = room().find_npc("sx_mop")
	check(mop != null and mop.position.x > nico().position.x + 80.0, "crisp_scene: he follows at a distance")
	await snap("mop")
	steer(Vector2.RIGHT)
	await frames(6)
	check(mop.scripted_anim == "look_up", "crisp_scene: and looks at the ceiling")
	steer(Vector2.ZERO)
	tidy("crisp_scene")

func _kettle() -> void:
	await _open(22)
	for k in [["rush", "punch"], ["rush", "kick"]]:
		worth[0] = null
		await platform_at("sx_kettle", k[0], {"sec": 3})
		if k[1] == "punch":
			await frames(30)
			await snap("kettle_rush")
		await _timed("Kettle Street %s, %s" % k, _plain(k[1]), 10.0, 200.0)
		await frames(30)
		tidy("kettle " + k[1])
	worth[0] = null
	await platform_at("sx_kettle", "quiet", {"sec": 3})
	nico().position.x = 1110
	await frames(50)
	await snap("kettle_quiet_a")
	nico().position.x = 690
	await frames(60)
	await snap("kettle_quiet_b")
	check(enemies().is_empty() and After.parts.line.stop.hosts.size() == 6, "kettle: six people at work, nobody fights")
	steer(Vector2.LEFT)
	check(await until(_ended, 1500) and worth[0].get("coins", 0) == 1, "kettle: one coin for a quiet walk")
	steer(Vector2.ZERO)
	await frames(30)
	tidy("kettle, quiet")
	worth[0] = null
	await platform_at("sx_kettle", "quiet", {"sec": 3})
	check(await until(_ended, 2400), "kettle: whoever stands still is let through as well")
	await frames(30)

# ---------------------------------------------------------------- THE 6:15
func _sea(level: int) -> void:                    # (KICK alone at level 30: 130 to 217 s in ten tries)
	for who in [["PUNCH", _plain("punch"), 30.0, 200.0], ["KICK", _plain("kick"), 30.0, 260.0], ["the clever one", _clever, 30.0, 150.0]]:
		if not _wanted(who[0]):
			continue
		await _start_615(level)
		var s = After.parts.line.stop
		await _timed("THE 6:15, level %d, %s" % [level, who[0]], who[1], who[2], who[3], func(): return s.over)
		print("NOTE   ", s.log, " asked ", s.arthur.asked, " calls ", s.calls, " by ", s.ended, " at ", s.now)
		check(s.ended == "late" and After.parts.arthur.at_board(room()).hp > 0, "sea: he is late, and nobody has touched him")
		check(await until(_ended, 3600) and worth[0].get("coins", 0) == 4 and GameState.has_flag("sx_sea_open"), "sea: Lamplight Pier is open")
		await frames(40)
		tidy("sea")

func _start_615(level: int, opts: Dictionary = {}) -> void:
	await _open(level, opts)
	GameState.after["story"] = {"arthur": 2}          # else callers.gd goes on with its story as soon as the platform is over
	worth[0] = null
	await platform_at("sx_sea", "guardian", {"sec": 4})
	await _boxes()
	check(await until(func(): return After.parts.line.stop != null and After.parts.line.stop.mode == "615", 600), "615: it has begun")

func _sea16() -> void: await _sea(16)
func _sea18() -> void: await _sea(18)
func _sea24() -> void: await _sea(24)
func _sea30() -> void: await _sea(30)

func _alone(what: String, play: Callable, lo: float, hi: float) -> void:
	await _start_615(20)
	var s = After.parts.line.stop
	await _timed(what, play, lo, hi, func(): return s.over)
	print("NOTE   ", s.log, " asked ", s.arthur.asked, " calls ", s.calls, " at ", s.now)

func _questions() -> void:
	await _alone("nothing but questions", _asker, 60.0, 300.0)
	check(After.parts.line.stop.log.late == 0, "questions: no man was hit for it")
	check(await until(_ended, 3600), "questions: over")

func _blows() -> void:
	await _alone("nothing but blows at the men", _hitter, 50.0, 300.0)
	check(await until(_ended, 3600), "blows: over")

func _nothing() -> void:
	await _alone("nothing at all", _idle, 200.0, 306.0)
	var s = After.parts.line.stop
	check(s.calls == 2 and s.ended == "late" and s.now == 375, "nothing: twice on time, the third time he was feeding the fish")
	check(await until(_ended, 3600), "nothing: over")
	await frames(40)
	tidy("nothing")

## The end of the fight, step by step, once with the receiver held out and once waiting.
func _late() -> void:
	for answer in [true, false]:
		await _start_615(20)
		var s = After.parts.line.stop
		if answer:
			await frames(200)
			await snap("615_begins")
			await until(func(): return s.rows.any(func(r): return r.state == "man" and s._left(r.time) < 150.0), 900)
			nico().position = Vector2(s.rows[0].man.position.x - 90.0, 270)
			await frames(40)
			await snap("615_man")
		s.lose(s.hand - 1, "")
		for i in 12:                                    # one of the men before his feet is meant himself, then once more
			await until(func(): return s.arthur.can_ask() and nico().can_act(), 700)
			nico().position = s.arthur.him.position + Vector2(-26, 2)
			nico().facing = 1
			await tap("kick", 2)
			if s.over:
				break
			await frames(20)
		check(s.over and s.ended == "late", "late: the last question puts out the last lamp")
		check(GameState.has_flag("sx_sea_open") or await until(func(): return GameState.has_flag("sx_sea_open"), 60), "late: the station is open before the first word")
		check(await until(func(): return enemies().is_empty(), 30), "late: nobody fights any more")
		await until(func(): return s.now == 377, 3000)
		if answer:
			await snap("late_1")
		check(await until(func(): return room().offers.any(func(o): return o.id == "answer"), 300), "late: it rings for him")
		await frames(80)
		if answer:
			steer(Vector2.LEFT if nico().position.x > 440.0 else Vector2.RIGHT)
			nico().position.x = 540.0
			await frames(30)
			await snap("late_rings")
			await until(func(): return absf(nico().position.x - 440.0) < 24.0, 400)
			steer(Vector2.ZERO)
			await tap("punch", 2)
			await frames(20)
			check(nico().scripted_anim == "offer", "late: he holds the receiver out")
			await until(func(): return s.arthur.him.scripted_anim == "phone", 900)
			await frames(150)
			await snap("late_phone")
			await until(func(): return s.arthur.him.scripted_anim == "cap_off", 900)
			await frames(150)
			await snap("late_word")
		check(await until(_ended, 3000) and worth[0].get("coins", 0) == 4, "late: and it is won")
		check(nico().calm.is_empty() and room().find_npc("arthur") != null, "late: he stands at the telephone, the story goes on")
		await frames(30)
		tidy("late")

func _late_skip() -> void:
	await _start_615(20)
	var s = After.parts.line.stop
	s.lose(15, "")
	await frames(30)
	s._skip = true
	check(await until(_ended, 500) and GameState.has_flag("sx_sea_open"), "late_skip: tapped away, and it is won all the same")
	await frames(30)
	tidy("late_skip")
	# knocked out in the middle, and given up
	for how in ["down", "up"]:
		await _start_615(20)
		await frames(400)
		if how == "down":
			floor_him()
		else:
			After.parts.line.give_up()
			floor_him()
		check(await until(_ended, 900) and worth[0].is_empty(), "late_skip: lost is worth nothing")
		god = true
		await frames(60)
		check(not GameState.has_flag("sx_sea_open") and enemies().is_empty() and w.hud.bulbs_total == 0, "late_skip: the board is gone, the lamps too")
		tidy("late_skip, " + how)

## Every row by itself: what it does when nobody hinders it.
func _rows() -> void:
	await _start_615(20)
	var s = After.parts.line.stop
	for e in enemies():
		room().remove_actor(e)
	for id in ["LUGGAGE", "ROLL CALL", "WINDOWS", "TEA", "LAMPS", "RELIEF"]:
		s.rows.map(s._forget)
		s.rows.clear()
		s.rows.append(s._row(s.now + 1, id))
		nico().position = Vector2(1000, 300)
		nico().hp = nico().max_hp
		var r: Dictionary = s.rows[0]
		s.sub = 60.0
		check(await until(func(): return r.state == "doing" or r.state == "done", 400), "rows: %s begins" % id)
		if id in ["LUGGAGE", "ROLL CALL", "WINDOWS"]:
			await frames(60)
			await snap("row_%s" % id.to_lower().replace(" ", "_"))
			check(not r.h.is_empty(), "rows: %s has marked the floor" % id)
		check(await until(func(): return r.state == "done", 300) and r.mend == 0, "rows: %s is on time" % id)
		check(absf(s.sub) < 4.0 or OS.get_environment("SNAP") != "", "rows: %s to the second" % id)
		await frames(100 if id in ["LUGGAGE", "ROLL CALL"] else 30)
		if id in ["LUGGAGE", "ROLL CALL", "LAMPS"]:
			await snap("row_%s_2" % id.to_lower().replace(" ", "_"))
		await frames(260)
		await until(func(): return room().lane_hazards.is_empty(), 300)
	check(room().lane_hazards.is_empty(), "rows: nothing is left on the floor")
	s.over = true
	s.ended = "late"
	s._skip = true
	await until(_ended, 900)

func _pier() -> void:
	await _open(22)
	for k in [["rush", "punch"], ["rush", "kick"]]:
		worth[0] = null
		await platform_at("sx_sea", k[0], {"sec": 4})
		if k[1] == "punch":
			await frames(300)
			await snap("pier_rush")
		await _timed("Lamplight Pier %s, %s" % k, _plain(k[1]), 10.0, 200.0)
		await frames(30)
		tidy("pier " + k[1])
	worth[0] = null
	await platform_at("sx_sea", "quiet", {"sec": 4})
	nico().position.x = 1250
	await frames(60)
	await snap("pier_quiet")
	check(enemies().is_empty(), "pier: nobody fights")
	nico().position.x = 1000
	steer(Vector2.LEFT)
	check(await until(_ended, 2400) and worth[0].get("coins", 0) == 1, "pier: one coin for a quiet walk")
	steer(Vector2.ZERO)
	await frames(30)
	tidy("pier, quiet")
	GameState.set_flag("sx_day")
	worth[0] = null
	await platform_at("sx_sea", "dodgers", {"sec": 5})
	await _timed("Lamplight Pier, fare dodgers", _plain("punch"), 10.0, 200.0)
	await frames(30)
	tidy("pier, dodgers")

## After Opening Day he asks whoever speaks to him.
func _drill() -> void:
	await _open(20)
	GameState.set_flag("sx_day")
	await w.change_room("sx_sea", "x:560")
	var a: NPC = room().find_npc("arthur")
	check(a != null and a.talkable and absf(a.position.x - 462.0) < 4.0, "drill: Arthur stands at his board")
	nico().position = Vector2(488, 236)
	await frames(10)
	worth[0] = null
	auto_dialogue = false
	await tap("interact", 2)
	check(await until(func(): return w.dialogue_active() or w.top_menu() != null, 200), "drill: he offers it")
	await frames(50)
	await snap("drill_asks")
	auto_dialogue = true
	check(await until(func(): return After.parts.line.stop != null and After.parts.line.stop.mode == "drill", 600), "drill: LET'S GO")
	var s = After.parts.line.stop
	if s == null:
		return
	check(nico().position.x < 700.0, "drill: from where he stands")
	await frames(300)
	await snap("drill_runs")
	await _timed("the drill, a clever one", _clever, 140.0, 172.0, func(): return s.over)
	var late: int = s.late
	print("NOTE   LATE ", late, " ", s.log, " asked ", s.arthur.asked)
	check(late >= 15, "drill: a good one makes him a quarter of an hour late")
	await frames(110)
	await snap("drill_written")
	check(await until(_ended, 600) and int(worth[0].late) == late, "drill: LATE %d" % late)
	check(GameState.has_flag("sx_late15") and int(GameState.after.line_ever.late) >= 15, "drill: it stands in the book")
	await until(func(): return w.top_menu() is ResultSheet, 300)
	await frames(200)
	await snap("drill_sheet")
	await press_sheet("go")
	check(await until(func(): return After.parts.line.stop != null and After.parts.line.stop.mode == "drill", 400), "drill: AGAIN, straight away")
	GameState.set_flag("sx_late15", false)
	After.parts.line.stop.lose(14, "")
	check(not GameState.has_flag("sx_late15"), "drill: fourteen minutes are not fifteen")
	After.parts.line.stop.lose(1, "")
	check(GameState.has_flag("sx_late15"), "drill: the lamp is his with the fifteenth minute, whoever knocks him down afterwards")
	floor_him()
	await until(func(): return After.job == null, 900)
	god = true
	await frames(60)
	check(room().find_npc("arthur") != null, "drill: he is at his board again")
	tidy("drill")

func _drill_again() -> void:
	await _open(20)
	GameState.set_flag("sx_day")
	worth[0] = null
	await platform_at("sx_sea", "guard", {"sec": 4})
	check(await until(func(): return After.parts.line.stop.mode == "drill", 600), "drill_again: as the guard of the platform he asks for it himself")
	var s = After.parts.line.stop
	await _timed("the drill, PUNCH", _plain("punch"), 140.0, 172.0, func(): return s.over)
	print("NOTE   LATE ", s.late, " ", s.log, " asked ", s.arthur.asked)
	check(await until(_ended, 900) and int(worth[0].coins) == clampi(int(worth[0].late) / 4, 0, 5), "drill_again: a coin for four minutes")
	await frames(40)
	tidy("drill_again")

## At the hands of the men, without anybody to protect him: he goes down in the end, and is still worth nothing.
func _lost() -> void:
	for id in ["crisp_clip", "crisp_glove", "crisp_spotless"]:
		check(not Content.attack(id).is_empty(), "lost: %s is a blow the game knows" % id)
	for at in [["sx_kettle", "guardian"], ["sx_sea", "guardian"]]:
		await _open(16)
		worth[0] = null
		await platform_at(at[0], at[1], {"sec": 3})
		await _boxes()
		god = false
		var from: int = room().ticks
		check(await until(_ended, 20000), "lost: %s ends for somebody who stands still" % at[0])
		print("NOTE   standing still on %s: %d s, %s" % [at[0], (room().ticks - from) / 60, worth[0]])
		god = true
		await frames(60)
		tidy("lost " + at[0])

## On the pier as everywhere: nobody begins anything while he lies on the floor or has just got up, and "Sit down a minute" is meant.
func _courtesy() -> void:
	await _start_615(20)
	var s = After.parts.line.stop
	god = false
	for how in ["floor", "low"]:
		await until(func(): return After.parts.line.watch.quiet == 0 and nico().can_act() and s.window == 0, 900)
		s.window = 400
		await frames(30)
		if how == "floor":
			nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
		else:
			nico().hp = int(nico().max_hp * 0.15)
		await frames(3)
		var begun := []
		var was := {}
		var up := 0                    # ticks since he stands again. Forty of them are his (Punctual.AFTER_FALL); then it goes on, and somebody may be quick
		for i in 130:
			s.window = 400
			up = 0 if nico().state in ["knockdown", "getup"] else up + 1
			for e in enemies():
				if e.state == "attack" and was.get(e, "attack") != "attack" and (how == "low" or up < 40):
					begun.append("%s, tick %d, %s, up for %d" % [e.char_id, i, nico().state, up])
				was[e] = e.state
			await frames(1)
		if how == "floor":
			check(up >= 1, "courtesy: he is up again after 130 ticks (%s)" % nico().state)
			print("NOTE   courtesy: he stood for the last %d of 130 ticks" % up)
		check(begun.is_empty(), "courtesy, %s: nobody strikes meanwhile (%s)" % [how, begun])
		nico().hp = nico().max_hp
	s.window = 0
	god = true
	After.parts.line.give_up()
	await until(_ended, 900)
	await frames(60)
	tidy("courtesy")

## The record that makes every warning longer: the trolley still comes on the stroke of the minute.
func _evenings() -> void:
	await _start_615(20)
	var s = After.parts.line.stop
	check(s._pace(120.0, false) > 1.2 and s._pace(120.0, true) == 1.0, "evenings: after a pause the hand catches up with the song, but not while a mark lies on the floor")
	room().warn_mult = 1.5
	await until(func(): return s.rows.any(func(r): return r.id == "LUGGAGE" and not r.h.is_empty()), 1200)
	var h: LaneHazard = null
	for r in s.rows:
		if not r.h.is_empty():
			h = r.h[0]
	check(h != null, "evenings: the lane is marked")
	if h != null:
		var at: int = s.now
		await until(func(): return not is_instance_valid(h) or h.t >= h.warn, 400)
		check(absf(s._left(at + 1)) < 12.0, "evenings: it comes on the minute (%d ticks beside it)" % int(s._left(at + 1)))
	After.parts.line.give_up()
	await until(_ended, 900)
	await frames(60)
	tidy("evenings")
