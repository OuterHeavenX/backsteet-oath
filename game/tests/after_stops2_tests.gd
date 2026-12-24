extends "res://tests/after_base.gd"
## Ten stops of Line 4 (scripts/after/stop_<id>.gd): HIGH WATER, THE MAIL, PEOPLE ASLEEP, LAST CALL, RUNAWAY, THE EXPRESS, CHOIR PRACTICE,
## PRIVATE PARTY, the whale, KNOCK FIRST. Each is won with PUNCH alone and with KICK alone, ends by itself, and leaves the bore clean when he
## is knocked out or gives up in the middle.

const PARTS := ["tide", "tide_kick", "wave", "mail", "mail_kick", "mail_late", "hush", "hush_kick", "sleepers", "lastcall", "car", "car_kick", "car_idle",
	"express", "express_kick", "express_late", "number9", "choir", "cake", "whale", "moles", "idle", "lost", "quit",
	"meet_a", "meet_b", "measure"]
const ALL := ["tide", "mail", "hush", "lastcall", "car", "express", "choir", "cake", "whale", "moles"]

var worth: Variant = null
var line: Node

func _down(level: int = 18, day: bool = false) -> void:
	await evening("sx_landing", "x:500", {"level": level, "lamps": 28, "after": {"line_ever": {"services": 4}}})
	if day:
		GameState.set_flag("sx_day")
	line = After.parts.line
	if not line.stopped.is_connected(_worth):
		line.stopped.connect(_worth)

func _worth(v: Dictionary) -> void:
	worth = v

func _over() -> bool:
	return worth != null

## One stop from the door to its end; `bot` plays it. Notes how long it took and returns what it was worth.
func _play(id: String, opts: Dictionary, what: String, bot: Callable) -> Dictionary:
	worth = null
	var s := await stop_at(id, opts)
	check(s != null and s.id == id, what + ": it has begun")
	var from: int = room().ticks
	await bot.call(s)
	check(_over(), what + ": it comes to an end")
	print("NOTE %s: %.1f s, %s" % [what, (room().ticks - from) / 60.0, worth])
	steer(Vector2.ZERO)
	if not _over():
		_stop_it()
	await frames(40)
	tidy(what)
	check(nico().modulate.a == 1.0 and nico().weapon_spr.self_modulate.a == 1.0 and room().walk_top == float(Content.room(room().room_id).walk[0]) and room().npcs.is_empty(), what + ": he and the room are as they were")
	return worth if worth is Dictionary else {}

func _stop_it() -> void:
	line.give_up()
	if After.job == line:                    # the frame has no pause menu yet
		line.run += 1
		line.clear_foes(room())
		line._over({})

func _fights(button: String) -> Callable:
	return func(_s): await brawl(button, _over, 14000)

func _waits(limit: int = 9000) -> Callable:
	return func(_s): await until(_over, limit)

func _coins(w: Dictionary, n: int, what: String) -> void:
	check(int(w.get("coins", -1)) == n, "%s: %d coins, not %s" % [what, n, w])

## How often a stop is won: MEASURE="express:kick:5:18:4:2,.." plays this stop with this button at heat 5, level 18, section 4, twice. SEED=1
func _measure() -> void:
	seed(int(OS.get_environment("SEED")) if OS.get_environment("SEED") != "" else 1)
	for q in OS.get_environment("MEASURE").split(",", false):
		var c := q.split(":")
		await _down(int(c[3]))
		var won := 0
		for i in int(c[5]):
			var got := await _play(c[0], {"sec": int(c[4]), "heat": int(c[2])}, q, _fights(c[1]))
			won += 1 if int(got.get("coins", 0)) > 0 else 0
		print("NOTE MEASURED %s: won %d of %s" % [q, won, c[5]])

# ---------------------------------------------------------------- HIGH WATER
func _tide() -> void:
	await _down(16)
	_coins(await _play("tide", {"sec": 2}, "tide, PUNCH, 16", _fights("punch")), 2, "tide")

func _tide_kick() -> void:
	await _down(30)
	_coins(await _play("tide", {"sec": 5, "part": "B"}, "tide, KICK, 30", _fights("kick")), 2, "tide_kick")

## The wave: who stands on a stone stays, who stands beside it is carried, who lies there goes the whole way.
func _wave() -> void:
	await _down(18)
	worth = null
	var s := await stop_at("tide", {"sec": 1})
	await until(func(): return s.standing().size() >= 3, 600)
	room().token_cap = 0
	await until(func(): return is_instance_valid(s.flood), 900)
	var st: Vector2 = s.stones[1].position
	nico().position = st
	var es: Array = s.standing()
	for e in es:
		e.hold = true
	es[0].position = st + Vector2(-170, -40)
	es[1].position = st + Vector2(-240, -20)
	es[1].set_state("knockdown")
	es[1].z = 30.0
	await frames(24)
	await snap("tide_gurgle")
	await until(func(): return not is_instance_valid(s.flood) or s.flood.t > s.flood.warn, 200)
	es[1].set_state("knockdown")
	es[1].z = 14.0
	var before: Array = es.map(func(e): return e.position.x)
	await until(func(): return s.flood == null or not is_instance_valid(s.flood) or s.flood.front_x() > s.ox + 230.0 and s.flood.t > s.flood.warn, 300)
	await snap("tide_wave")
	await frames(90)
	check(absf(nico().position.x - st.x) < 2.0, "wave: on the stone he stays where he is")
	check(es[0].position.x - before[0] > 90.0, "wave: whoever stands beside it is carried 110 units, %d" % (es[0].position.x - before[0]))
	check(es[1].position.x - before[1] > 200.0 and es[1].hp < es[1].max_hp, "wave: whoever lies there goes with it, %d" % (es[1].position.x - before[1]))
	_stop_it()
	await frames(20)
	tidy("wave")

# ---------------------------------------------------------------- THE MAIL
## What a thumb with one blow does: to the sack, west with it, throw it, after it; and whoever has it gets the blow.
func _postman(button: String) -> Callable:
	return func(s):
		var t := 0
		while not _over() and t < 14000:
			var p := nico()
			if not is_instance_valid(s) or p == null:
				await frames(4)
				t += 4
				continue
			var ahead: bool = enemies().any(func(e): return p.position.x - e.position.x > 10.0 and p.position.x - e.position.x < 100.0 and absf(e.position.y - p.position.y) < 14.0)
			if s.where == "nico":
				steer(Vector2(-1, 0))
				if ahead:
					await tap(button, 2)
			elif s.where == "runner" and is_instance_valid(s.runner):
				await _toward(s.runner.position, button)
			elif s.where == "ground" and is_instance_valid(s.sack):
				var close: Array = enemies().filter(func(e): return e.position.distance_to(p.position) < 34.0 and not e.lying)
				if close.is_empty():
					await _toward(s.sack.position, "")
				else:
					await _toward(close[0].position, button)
			else:
				steer(Vector2.ZERO)
			await frames(2)
			t += 4
		steer(Vector2.ZERO)

func _toward(to: Vector2, button: String) -> void:
	var d := to - nico().position
	if button != "" and absf(d.x) < 30.0 and absf(d.y) < 9.0:
		steer(Vector2.ZERO if signf(d.x) == float(nico().facing) else Vector2(signf(d.x), 0))
		await tap(button, 2)
	else:
		steer(Vector2(0.0 if absf(d.x) < (22.0 if button != "" else 6.0) else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))

func _mail() -> void:
	await _down(16)
	GameState.after["story"] = {"canal": 1, "found": 1}
	var got: Dictionary = await _play("mail", {"sec": 2}, "mail, PUNCH, 16", _postman("punch"))
	_coins(got, 2, "mail")
	check(got.get("letter", false), "mail: and one of the twelve letters is in the sack")
	worth = null                             # on his shoulder and in the air one sees the sack, never the weapon behind it
	var s := await stop_at("mail", {"sec": 1})
	room().token_cap = 0
	nico().position = s.sack.position
	check(await until(func(): return s.where == "nico", 300), "mail: he walks over it and has it")
	await frames(20)
	check(not nico().weapon_spr.visible, "mail: only the sack is on his shoulder")
	await snap("mail_shoulder")
	nico().facing = -1
	await tap("punch")
	check(await until(func(): return s.where == "air", 60), "mail: PUNCH throws it")
	await frames(6)
	check(s.where != "air" or not s._fly.spr.visible, "mail: only the sack flies")
	await snap("mail_air")
	_stop_it()
	await frames(60)

func _mail_kick() -> void:
	await _down(30)
	_coins(await _play("mail", {"sec": 4, "part": "B"}, "mail, KICK, 30", _postman("kick")), 2, "mail_kick")
	_coins(await _play("mail", {"sec": 2, "room": "sx_salt"}, "mail, on a platform", _postman("punch")), 2, "mail_kick, platform")

func _mail_late() -> void:
	await _down(18)
	_coins(await _play("mail", {"sec": 2}, "mail, nobody carries it", func(s):
		await until(func(): return s.where == "runner", 1200)
		await snap("mail_runner")
		await until(func(): return s.where == "theirs", 5400)
		await frames(130)
		await snap("mail_theirs")
		await until(_over, 1500)), 1, "mail_late")

# ---------------------------------------------------------------- PEOPLE ASLEEP
func _hush() -> void:
	await _down(16)
	var w := await _play("hush", {"sec": 3}, "hush, PUNCH, 16", _fights("punch"))
	check(int(w.get("coins", -1)) == maxi(0, 3 - (5 - int(w.get("asleep", 9))) / 2), "hush: a coin less for every two awake")

func _hush_kick() -> void:
	await _down(30)
	var w := await _play("hush", {"sec": 5}, "hush, KICK, 30", _fights("kick"))
	check(w.has("asleep"), "hush_kick: the sleepers are counted")

func _sleepers() -> void:
	await _down(18)
	worth = null
	var s := await stop_at("hush", {"sec": 1})
	var b = s.beds[2]
	s.noise(b.position + Vector2(20, 74))
	check(b.stir == 0, "sleepers: in front of the line nobody hears a thing")
	s.noise(b.position + Vector2(20, 20))
	check(b.stir > 0, "sleepers: behind it he stirs")
	await snap("hush_stir")
	await frames(60)
	check(not b.awake and b.stirred == 1, "sleepers: and sleeps on, once")
	nico().position = s.at(300, 262)
	god = true
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 10, "launch": 120}, 0.0, 1, false)
	await frames(60)
	await snap("hush_second")
	await until(func(): return b.awake, 120)
	check(b.awake, "sleepers: the second time he sits up")
	await frames(20)
	await snap("hush_awake")
	check(room().bubbles.all(func(x): return not is_instance_valid(x) or x.who == null or x._label.text.begins_with("(")), "sleepers: everybody whispers")
	_stop_it()
	await frames(20)
	tidy("sleepers")

# ---------------------------------------------------------------- LAST CALL
func _caller(button: String, wrong: bool) -> Callable:
	return func(s):
		var t := 0
		var shot := false
		while not _over() and t < 9000:
			if is_instance_valid(s) and s._left > 0:
				var want = s.beds.filter(func(b): return b.mark != 2 and (s._crackle(b.sign_, 4) == s._crackle(s._called, 4)) != wrong)
				if not want.is_empty():
					var d: Vector2 = want[0].position + Vector2(0, 12) - nico().position
					if absf(d.x) < 8.0:
						steer(Vector2(0, -1 if d.y < -14.0 else 0))
						if absf(d.y) < 24.0:
							if not shot and s._left < 300:
								shot = true
								await snap("lastcall_" + button)
							await tap(button, 2)
					else:
						steer(Vector2(signf(d.x), -1 if d.y < -14.0 else 0))
			else:
				steer(Vector2.ZERO)
			await frames(2)
			t += 4

func _lastcall() -> void:
	await _down(18, true)
	var w := await _play("lastcall", {"sec": 2}, "lastcall, PUNCH", _caller("punch", false))
	_coins(w, 3, "lastcall")
	check(int(w.get("right", 0)) == 5, "lastcall: five right shoulders")
	_coins(await _play("lastcall", {"sec": 2}, "lastcall, ACTION", _caller("interact", false)), 3, "lastcall")
	w = await _play("lastcall", {"sec": 2}, "lastcall, always the wrong one", _caller("kick", true))
	check(int(w.get("right", 9)) <= 1, "lastcall: wrong shoulders do not count")
	_coins(await _play("lastcall", {"sec": 2}, "lastcall, nobody comes", _waits()), 0, "lastcall")

# ---------------------------------------------------------------- RUNAWAY
func _driver(button: String) -> Callable:
	return func(s):
		var t := 0
		var shots := 0
		while not _over() and t < 6000:
			if is_instance_valid(s) and is_instance_valid(s.strip):
				var d: Vector2 = Vector2(s.car.position.x - 70.0, 280) - nico().position
				if shots == 0 and s.strip.t > 60:
					shots = 1
					await snap("car_trunk")
				if d.x < -6.0:
					steer(Vector2(-1, 0))
				elif nico().facing > 0:
					steer(Vector2(-1, 0))
				else:
					steer(Vector2.ZERO)
					await tap(button, 2)
				await frames(2)
			else:
				if shots == 1 and is_instance_valid(s) and s.v > 48.0:
					shots = 2
					await snap("car_fast")
				var step := [t]
				await brawl(button, func(): return _over() or is_instance_valid(s) and is_instance_valid(s.strip) or step[0] > t + 30, 20)
			t += 4

func _car() -> void:
	await _down(16)
	_coins(await _play("car", {"sec": 3}, "car, PUNCH, 16", _driver("punch")), 3, "car")

func _car_kick() -> void:
	await _down(30)
	_coins(await _play("car", {"sec": 5}, "car, KICK, 30", _driver("kick")), 3, "car_kick")

func _car_idle() -> void:
	await _down(18)
	_coins(await _play("car", {"sec": 3}, "car, he only stands there", _waits()), 3, "car_idle")
	check(nico().position.x < 260.0, "car_idle: and he has arrived all the same")

# ---------------------------------------------------------------- THE EXPRESS
func _express() -> void:
	await _down(16)
	_coins(await _play("express", {"sec": 3}, "express, PUNCH, 16", _fights("punch")), 3, "express")

func _express_kick() -> void:
	await _down(30)
	_coins(await _play("express", {"sec": 5, "part": "B"}, "express, KICK, 30", _fights("kick")), 3, "express_kick")
	_coins(await _play("express", {"sec": 3, "room": "sx_canal"}, "express, on a platform", _fights("punch")), 3, "express_kick, platform")
	await _play("express", {"sec": 5, "heat": 4}, "express, KICK, 30, heat 4", _fights("kick"))

func _express_late() -> void:
	await _down(18)
	_coins(await _play("express", {"sec": 3}, "express, nobody hurries", func(s):
		await until(func(): return is_instance_valid(s.lane) and s.lane.t > 70, 4000)
		await snap("express_warn")
		await until(func(): return is_instance_valid(s.train) and s.train.go > 0.0 and s.train.position.x < room().cam_x - 60.0, 400)
		await snap("express_late")
		await until(_over, 1200)), 0, "express_late")

func _number9() -> void:
	await _down(24, true)
	_coins(await _play("express", {"sec": 2}, "number 9", func(s):
		await brawl("punch", func(): return _over() or is_instance_valid(s.train), 9000)
		await until(func(): return _over() or is_instance_valid(s.train) and s.train.go > 0.0 and s.train.position.x < room().cam_x - 150.0, 500)
		await snap("number9")
		await until(_over, 1200)), 3, "number9")

# ---------------------------------------------------------------- the rare ones
func _singer(button: String, every: int) -> Callable:
	return func(s):
		var shot := false
		while not _over() and is_instance_valid(s):
			if s._t < 0:
				steer(Vector2(-1, 0) if nico().position.x > s.at(330).x and nico().control_enabled else Vector2.ZERO)
			else:
				steer(Vector2.ZERO)
				for i in 8:
					if s._t == s._due(i) - 2 and i % 8 < every:
						if i == 3 and not shot:
							shot = true
							await snap("choir")
						await tap(button, 2)
			await frames(1)

func _choir() -> void:
	await _down(18)
	var w := await _play("choir", {"sec": 2}, "choir, PUNCH", _singer("punch", 8))
	_coins(w, 2, "choir")
	check(int(w.get("rings", 0)) == 8, "choir: every ring was struck, %s" % w)
	_coins(await _play("choir", {"sec": 2}, "choir, KICK, five", _singer("kick", 5)), 1, "choir")
	_coins(await _play("choir", {"sec": 2}, "choir, he only listens", _waits()), 1, "choir")

func _cake() -> void:
	await _down(18)
	nico().hp = 40
	GameState.hp = 40
	var w := await _play("cake", {"sec": 2, "part": "B"}, "cake, PUNCH", func(s):
		steer(Vector2(-1, 0))
		await until(func(): return not nico().calm.is_empty(), 900)
		steer(Vector2.ZERO)
		await snap("cake_candle")
		await frames(16)
		await tap("punch", 2)
		await until(func(): return not s.cake.lit, 60)
		check(not s.cake.lit, "cake: one press, and the candle is out")
		await frames(60)
		await snap("cake_hats")
		await until(_over, 900))
	check(w.get("party", false) and nico().hp == GameState.max_hp(), "cake: full health, and hats from now on")
	check((await _play("cake", {"sec": 2, "part": "B"}, "cake, nobody blows", _waits())).get("party", false), "cake: the birthday child blows himself")

func _whale() -> void:
	await _down(18)
	var picks := func(s, looks: bool):
		if looks:
			await until(func(): return nico().position.x < 420.0, 900)
			await snap("whale_lamps")
			await until(func(): return s.deep.hum > 0.0, 900)
			await frames(120)
			await snap("whale_hum")
			await until(func(): return s.deep.gone_by != -1.0 and s.deep.gone_by < 480.0, 900)
			await snap("whale_answer")
		else:
			await frames(30)
			s._skip = true
		if await until(func(): return w.top_menu() is CardBoard, 1500):
			await frames(20)
			await snap("whale_records")
			var m: CardBoard = w.top_menu()
			m._born = 0
			m._choose("rain" if looks else "")
		await until(_over, 300)
	var got := await _play("whale", {"sec": 2}, "whale, all of it", func(s): await picks.call(s, true))
	check(got.get("whale", false) and line.has_record("rain"), "whale: and any record he likes")
	check((await _play("whale", {"sec": 2}, "whale, tapped away", func(s): await picks.call(s, false))).get("whale", false), "whale: it can be tapped away, and the shelf shut again")

func _moles() -> void:
	await _down(18)
	var w := await _play("moles", {"sec": 2, "part": "B"}, "moles, PUNCH", func(s):
		steer(Vector2(-1, 0))
		await until(func(): return nico().position.x < s.at(424).x, 900)
		steer(Vector2.ZERO)
		await frames(60)
		await snap("moles")
		steer(Vector2(0, -1))
		await until(func(): return nico().position.y < 238.0, 200)
		steer(Vector2.ZERO)
		await tap("punch", 2)
		await until(_over, 900))
	check(w.get("ahead", false), "moles: straight on to the station")
	check((await _play("moles", {"sec": 2, "part": "B"}, "moles, he only stands there", _waits())).get("ahead", false), "moles: she sends him")

# ---------------------------------------------------------------- it ends, whatever he does
func _idle() -> void:
	for id in ["tide", "hush"]:
		await _down(18)
		god = false
		await _play(id, {"sec": 2}, id + ", he only stands there", _waits(14000))
		god = true

func _lost() -> void:
	await _down(18)
	for id in ALL:
		worth = null
		var s := await stop_at(id, {"sec": 2, "part": "B" if id in ["cake", "moles"] else "A"})
		await until(func(): return not is_instance_valid(s) or not room().cutscene, 400)
		await frames(150)
		if room().cutscene:                      # nobody can hurt him there
			_stop_it()
		else:
			floor_him()
		check(await until(_over, 900) and worth.is_empty(), id + ": lost is worth nothing")
		god = true
		await frames(60)
		check(enemies().is_empty() and nico().hp > 0, id + ": he is on his feet, and alone")
		tidy(id + ", lost")
		check(room().walk_top == 218.0 and room().npcs.is_empty() and nico().modulate.a == 1.0, id + ", lost: the room is as it was")

func _quit() -> void:
	await _down(18, true)
	for id in ALL:
		for at_ in [20, 420]:
			worth = null
			await stop_at(id, {"sec": 1, "part": "B" if id in ["cake", "moles"] else "A"})
			await frames(at_)
			if w.top_menu() != null:
				w.top_menu()._born = 0
				w.top_menu()._choose("")
				await frames(10)
			if not _over():
				_stop_it()
			await frames(60)
			tidy("%s, given up after %d" % [id, at_])
			check(room().npcs.is_empty() and not Audio._held and room().vis.darkness > 0.9, id + ", given up: nobody and nothing is left")

# ---------------------------------------------------------------- a record and a stop that have to get on with each other
func _end_it(what: String) -> void:
	if not _over():
		_stop_it()
	line.records.end_service()
	await frames(40)
	tidy(what)

## NIGHT TRAMS puts two hatboxes behind the yellow line, EVENINGS OFF warns longer, the last door has nothing behind it.
func _meet_a() -> void:
	await _down(18)
	line.records.put_on("trams")
	worth = null
	var s := await stop_at("hush", {"sec": 3})
	room().token_cap = 0
	await frames(50)
	check(room().pickups.any(func(p): return p.kind == "weapon" and p.weapon_id == "hatbox" and p.position.y < s.LINE), "meet: the hatboxes lie behind the line")
	check(s.beds.all(func(b): return b.stir == 0 and b.stirred == 0), "meet: and wake nobody by lying there")
	await close_and_load()                   # closed in the middle of the whispering
	check(absf(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("SFX")) - linear_to_db(Settings.sfx_volume)) < 0.1, "meet: whoever closes the game there does not go on in whispers")
	await _down(18)
	line.records.put_on("evenings")
	worth = null
	s = await stop_at("choir", {"sec": 2})
	steer(Vector2(-1, 0))
	check(await until(func(): return is_instance_valid(s.ring), 1500), "meet: the first ring")
	steer(Vector2.ZERO)
	check(s.ring.warn == s.LEAD, "meet: it closes on the beat, however long everything else warns (%d)" % s.ring.warn)
	await _end_it("meet, choir")
	line._new_section(2)
	line.book()["stop"] = 2
	GameState.after.line_ever["services"] = 12
	check(not line.doors.can_come("moles", LineDoors.ALL), "meet: KNOCK FIRST is not the last door before the station")
	line.book()["stop"] = 1
	check(line.doors.can_come("moles", LineDoors.ALL), "meet: but the one before it")
	line.records.put_on("rain")
	worth = null
	s = await stop_at("car", {"sec": 4})
	god = false
	room().token_cap = 0
	check(await until(func(): return s._next >= 1, 1500), "meet: the first trunk hits the car")
	await frames(3)
	check(not nico().state in ["knockdown", "hitstun"] and int(line.records.told.get("rain", 0)) > 0, "meet: RAIN, and no trunk touches him (%s)" % nico().state)
	god = true
	await _end_it("meet, car")

## The small voice, and whoever stops to listen; the song out of the whale.
func _meet_b() -> void:
	await _down(18, true)
	line.records.put_on("microphone")
	worth = null
	var s := await stop_at("dark", {"sec": 1})
	room().token_cap = 0
	for h in s.hidden:
		if not h.found:
			s._found(h)
	line.records._clock["microphone"] = 1
	await frames(20)
	check(s.standing().size() > 0 and s.standing().all(func(e): return e.hold), "meet: all four found, and those who fight listen to the voice")
	check(not _over() and s.figures.is_empty(), "meet: that does not end it")
	check(await brawl("punch", _over, 7000) and int(worth.get("coins", 0)) == 2, "meet: all four found are two coins, %s" % [worth])
	await _end_it("meet, dark")
	line.records.put_on("microphone")
	worth = null
	s = await stop_at("lost", {"sec": 2})
	room().token_cap = 0
	await until(func(): return s._on, 1500)
	nico().position = s.standing(0)[0].position + Vector2(40, 0)
	await frames(60)
	line.records._clock["microphone"] = 1
	await frames(12)
	check(s.standing(0).any(func(e): return e.hold and line.records._listening.has(e)), "meet: SOMEBODY LOST: they look up as well")
	await _end_it("meet, lost")
	worth = null
	s = await stop_at("whale", {"sec": 2})
	await frames(30)
	s._skip = true
	if await until(func(): return w.top_menu() is CardBoard, 1500):
		w.top_menu()._born = 0
		w.top_menu()._choose("rain")
	await until(_over, 600)
	check(Audio.current_music() == str(line.records.rows().rain.plays[0]), "meet: the record out of the whale is the one he hears (%s)" % Audio.current_music())
	await _end_it("meet, whale")
