extends "res://tests/after_base.gd"
## Seven stops of Line 4 (scripts/after/stop_<check gate trunks lost tea dark box>.gd) and what two of them become after Opening Day:
## PUNCH alone, KICK alone, whoever stands still, whoever is knocked out in the middle.

const PARTS := ["check", "check_day", "gate", "gate_idle", "turnstile", "turnstile_idle", "trunks", "trunks_idle", "lost", "lost_again", "lost_idle", "lost_wait", "tea", "dark", "dark_fight",
	"dark_idle", "who", "who_idle", "box", "box_wrong", "lose_a", "lose_b"]

var worth: Variant = null
var began := 0
var cur: LineStop = null
var last: Dictionary = {}            # what the stop had counted when it ended
var talks := 0                       # conversations with boxes since the stop began

func _line(level: int = 16, day: bool = false, ever: Dictionary = {"services": 2}) -> void:
	await evening("sx_landing", "x:500", {"level": level, "lamps": 28, "after": {"line_ever": ever}})
	if day:
		GameState.set_flag("sx_day")
	if not After.parts.line.stopped.is_connected(_ended):
		After.parts.line.stopped.connect(_ended)

func _ended(v: Dictionary) -> void:
	last = {}
	for k in ["stopped", "wrong", "found", "burst", "sent", "_walked"]:
		last[k] = cur.get(k)
	worth = v

func _count_talks(s: LineStop) -> void:
	var on := false
	while is_instance_valid(s) and is_instance_valid(w):
		if w.dialogue.active and not on:
			talks += 1
		on = w.dialogue.active
		await get_tree().process_frame

func _begin(id: String, opts: Dictionary = {}) -> LineStop:
	worth = null
	talks = 0
	var s := await stop_at(id, opts)
	cur = s
	_count_talks(s)
	began = Engine.get_physics_frames()
	return s

func _over() -> bool:
	return worth != null

## It is over: how long it took, and what is left of it.
func _done(what: String, coins: int) -> void:
	steer(Vector2.ZERO)
	check(worth is Dictionary and int(worth.get("coins", -1)) == coins, "%s: %d coins (%s)" % [what, coins, worth])
	print("NOTE %s: %.0f s" % [what, (Engine.get_physics_frames() - began) / 60.0])
	await frames(40)
	tidy(what)
	check(room().npcs.is_empty() and enemies().is_empty(), what + ": nobody is left in the tunnel")
	check(w.hud.timer_label.text == "", what + ": no clock at the top")

func _go(to: Vector2, near: float = 6.0) -> void:
	var d := to - nico().position
	steer(Vector2(0.0 if absf(d.x) < near else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))

# ---------------------------------------------------------------- ticket check
func _check() -> void:
	await _line()
	var s := await _begin("check", {"sec": 1})
	await until(func(): return nico() != null and s.t > 20)
	steer(Vector2.LEFT)
	await until(func(): return s.said.has("Tickets, please."), 600)
	steer(Vector2.ZERO)
	await frames(20)
	await snap("check_row")
	check(await brawl("punch", _over, 9000), "check: PUNCH alone")
	await _done("check, PUNCH", 2)
	await _line(30)
	s = await _begin("check", {"sec": 5, "room": "sx_canal"})
	brawl("kick", _over, 12000)
	await until(func(): return worth != null or s.down() > 0)
	await frames(12)
	await snap("check_time")
	check(await until(_over, 12000), "check: KICK alone, six of them on a platform")
	await _done("check, KICK", 2)

func _check_day() -> void:
	await _line(24, true)
	await _begin("check", {"sec": 1})
	check(await brawl("punch", _over, 9000), "check_day: they buy their tickets")
	await _done("check after Opening Day, dodgers", 2)
	await _begin("check", {"sec": 2, "part": "B"})
	check(await brawl("kick", _over, 9000), "check_day: the drill")
	await _done("check after Opening Day, drill", 2)

# ---------------------------------------------------------------- the barrier
func _gate() -> void:
	await _line()
	var s := await _begin("gate", {"sec": 1})
	brawl("punch", _over, 9000)
	await until(func(): return s._left > 0 and s._left < 1500)
	await snap("gate")
	await until(func(): return s._left == 0, 3000)
	await frames(70)
	await snap("gate_open")
	check(await until(_over, 3000), "gate: PUNCH alone")
	await _done("gate, PUNCH", 2)
	await _line(30)
	await _begin("gate", {"sec": 4, "part": "B", "heat": 3})
	check(await brawl("kick", _over, 9000), "gate: KICK alone")
	await _done("gate, KICK", 2)

func _gate_idle() -> void:
	await _line()
	await _begin("gate", {"sec": 3})
	check(await until(_over, 4000), "gate: it opens by itself")
	await _done("gate, standing still", 2)

## A thumb that knows only `button`: it waits in the lane and taps whoever is meant, and runs after whoever runs.
func _inspect(s: LineStop, button: String, all: bool = false) -> void:
	var i := 0
	while worth == null and i < 9000:
		var goal: Dictionary = {}
		for p in s.people:
			if p.who == null or not is_instance_valid(p.who) or not p.state in ["come", "run"] or not (p.bad or all) or s.s_of(p.who) > 540.0:
				continue
			if goal.is_empty() or p.state == "run" or p.who.position.x < goal.who.position.x and goal.state != "run":
				goal = p
		var to: Vector2 = goal.who.position + Vector2(0, 14) if not goal.is_empty() else s.at(350, 276)
		if not goal.is_empty() and nico().position.distance_to(to) < 26.0:
			steer(Vector2.ZERO)
			await tap(button, 2)
			await frames(14)
			i += 18
		else:
			_go(to)
			await frames(2)
			i += 2
	steer(Vector2.ZERO)

func _turnstile() -> void:
	await _line(16, true)
	var s := await _begin("gate", {"sec": 1})
	_inspect(s, "punch")
	await until(func(): return s.people.any(func(p): return p.bad and p.slip != null))
	await frames(25)
	await snap("turnstile")
	check(await until(_over, 6000) and last.stopped == 4, "turnstile: PUNCH alone stops all four")
	await _done("turnstile, PUNCH", 3)
	s = await _begin("gate", {"sec": 2, "part": "B"})
	await _inspect(s, "kick")
	await _done("turnstile, KICK", 3)

func _turnstile_idle() -> void:
	await _line(30, true)
	await _begin("gate", {"sec": 1})
	check(await until(_over, 6000), "turnstile: they walk past him")
	await _done("turnstile, standing still", 1)
	var s := await _begin("gate", {"sec": 1})
	await _inspect(s, "interact", true)
	check(last.stopped >= 3, "turnstile: ACTION, and everybody is asked")
	await _done("turnstile, everybody", 3 if last.stopped == 4 else 2)

# ---------------------------------------------------------------- left luggage
func _trunks() -> void:
	await _line()
	var s := await _begin("trunks", {"sec": 1})
	brawl("punch", _over, 9000)
	await until(func(): return s.rolling.any(func(q): return q.trunk != null and is_instance_valid(q.trunk) and q.trunk.position.x > s.ox + 240.0))
	await snap("trunks")
	await until(func(): return nico().hat != "" or worth != null, 2400)
	await frames(6)
	await snap("trunks_hat")
	check(await until(_over, 6000), "trunks: PUNCH alone")
	await _done("trunks, PUNCH", 2)
	await _line(30)
	s = await _begin("trunks", {"sec": 4, "part": "B"})
	check(await brawl("kick", _over, 9000), "trunks: KICK alone")
	await _done("trunks, KICK", 2)

func _trunks_idle() -> void:
	await _line()
	var s := await _begin("trunks", {"sec": 3, "part": "B"})
	# he stands in the middle and strikes at every trunk that comes
	put(s.ox + 420.0, 280.0)
	while worth == null and Engine.get_physics_frames() - began < 4000:
		var near: Array = s.rolling.filter(func(q): return q.trunk != null and is_instance_valid(q.trunk) and absf(q.trunk.position.x - nico().position.x) < 54.0 and q.trunk.position.x < nico().position.x and absf(q.strip.position.y - nico().position.y) < 22.0)
		if not near.is_empty() and nico().state in ["idle", "walk"]:
			nico().facing = -1
			await tap("punch", 2)
		await frames(2)
	print("NOTE trunks: %d burst with PUNCH in time" % last.burst)
	check(last.burst >= 3, "trunks: a blow in time bursts them")
	await _done("trunks, standing still", 2)

# ---------------------------------------------------------------- somebody lost
func _lost() -> void:
	await _line(16, false, {"services": 2, "lost": []})
	var s := await _begin("lost", {"sec": 1})
	brawl("punch", _over, 9000)
	await until(func(): return s.said.has("walk") or worth != null)
	await frames(20)
	await snap("lost_walk")
	await until(func(): return s.home or worth != null, 6000)
	await frames(20)
	await snap("lost_ladder")
	check(await until(_over, 6000), "lost: PUNCH alone")
	check(worth.get("found", "") == "runner" and talks == 2, "lost: number 88 is home, with all his words")
	await _done("lost, PUNCH", 2)
	After.parts.line.book("line_ever")["lost"] = ["runner", "tuesday", "tour"]
	await _begin("lost", {"sec": 3, "room": "sx_kettle"})
	check(await brawl("kick", _over, 9000) and worth.get("found", "") == "groom", "lost: KICK alone, on a platform")
	await _done("lost, KICK", 2)

func _lost_again() -> void:
	await _line(30, false, {"services": 9, "lost": ["runner", "tuesday", "tour", "groom", "plumber", "mime", "census", "courier2", "teacher", "trainee"]})
	await _begin("lost", {"sec": 5, "part": "B"})
	check(await brawl("punch", _over, 9000), "lost_again: somebody he knows")
	check(talks == 0, "lost_again: and no boxes")
	await _done("lost, found before", 2)

func _lost_idle() -> void:
	await _line(16, false, {"services": 2, "lost": []})
	var s := await _begin("lost", {"sec": 2, "room": "sx_salt"})
	check(await until(_over, 7000), "lost: he runs the rest by himself")
	check(last._walked > 4000, "lost: after 75 seconds")
	await _done("lost, standing still", 2)

## Nobody bars the way any more, only Nico himself: he waits in the lost man's lane, and then right where the ladder hangs.
func _lost_wait() -> void:
	for x in [300.0, 40.0]:
		await _line(16, false, {"services": 2, "lost": []})
		var s := await _begin("lost", {"sec": 1})
		await until(func(): return s._on, 1500)
		kill_all()
		var spot := Vector2(s.at(x).x, s._lane if x > 110.0 else room().walk_top + 20.0)
		await put(spot.x, spot.y)
		check(await until(_over, 1500), "lost_wait: he gets past whoever waits at %d (he is at %d)" % [x, s.s_of(s.who) if is_instance_valid(s) and is_instance_valid(s.who) else -1])
		check(nico().position.distance_to(spot) < 3.0, "lost_wait: and does not push him away")
		await _done("lost, Nico waits at %d" % x, 2)

# ---------------------------------------------------------------- tea
func _tea() -> void:
	await _line()
	god = false
	for how in ["punch", "kick", "interact", ""]:
		var s := await _begin("tea", {"sec": 1})
		nico().hp = 40
		steer(Vector2.LEFT)
		await until(func(): return nico().position.x < s.at(385).x, 600)
		steer(Vector2.ZERO)
		if how != "":
			await tap(how, 2)
		if how == "punch":
			await until(func(): return s.finch.scripted_anim == "offer", 300)
			await frames(8)
			await snap("tea")
		check(await until(_over, 900) and worth.get("bun", false), "tea: '%s' and a bun" % how)
		check(nico().hp >= 40 + int(0.44 * nico().max_hp), "tea: 45 percent")
		await _done("tea, '%s'" % how, 0)
	await _begin("tea", {"sec": 2})
	nico().hp = 40
	check(await until(_over, 3000) and nico().hp > 60, "tea: she brings it to whoever does not come")
	await _done("tea, standing still", 0)
	nico().hp = int(nico().max_hp * 0.2)
	check(LineKit.eat_bun(nico()) and nico().hp > nico().max_hp * 0.35 and not LineKit.eat_bun(nico()), "tea: the bun")
	god = true

# ---------------------------------------------------------------- lamps out
## Along the lane that is furthest from her lamp, and round her.
func _sneak(s: LineStop) -> void:
	while worth == null and not s.seen and Engine.get_physics_frames() - began < 4000:
		var l: Dictionary = s.lamps[0]
		for m in s.lamps:
			if absf(m.who.position.x - nico().position.x) < absf(l.who.position.x - nico().position.x):
				l = m
		var y := 338.0 if l.who.position.y < 290.0 else 226.0
		var near: bool = absf(l.who.position.x - nico().position.x) < 190.0 and l.who.position.x < nico().position.x + 60.0
		if near and absf(nico().position.y - y) > 8.0:
			steer(Vector2(0, signf(y - nico().position.y)))
		else:
			_go(Vector2(s.ox + 14.0, y))
		await frames(2)
	steer(Vector2.ZERO)

func _dark() -> void:
	await _line()
	var s := await _begin("dark", {"sec": 1})
	_sneak(s)
	await until(func(): return nico().position.x < s.at(400).x, 900)
	await snap("dark")
	check(await until(_over, 4000) and worth.get("unseen", false), "dark: past her unseen")
	await _done("dark, unseen", 3)
	s = await _begin("dark", {"sec": 3, "part": "B"})
	check(s.lamps.size() == 2, "dark: two lamps from the third section on")
	await _sneak(s)
	await brawl("punch", _over, 9000)
	print("NOTE dark with two lamps: %s" % worth)
	await frames(60)
	tidy("dark, two lamps")

func _dark_fight() -> void:
	await _line()
	var s := await _begin("dark", {"sec": 2, "part": "B"})
	brawl("punch", _over, 9000)
	await until(func(): return s.seen)
	await frames(50)
	await snap("dark_seen")
	check(await until(_over, 9000), "dark: PUNCH alone")
	await _done("dark, PUNCH", 2)
	await _line(30)
	await _begin("dark", {"sec": 4})
	check(await brawl("kick", _over, 9000), "dark: KICK alone")
	await _done("dark, KICK", 2)

func _dark_idle() -> void:
	await _line()
	var s := await _begin("dark", {"sec": 1})
	check(await until(func(): return s.seen, 3600), "dark: she looks into his corner in the end")
	check(await brawl("punch", _over, 6000), "dark: and then it is a fight")
	await _done("dark, waited", 2)

# ---------------------------------------------------------------- who's there
func _seek(s: LineStop, button: String) -> void:
	while worth == null and Engine.get_physics_frames() - began < 7000:
		if enemies().any(func(e): return not e.hold):
			var p := nico()
			var near: Enemy = null
			for e in enemies():
				if not e.hold and (near == null or e.position.distance_to(p.position) < near.position.distance_to(p.position)):
					near = e
			var d := near.position - p.position
			if absf(d.x) < 30.0 and absf(d.y) < 9.0:
				steer(Vector2.ZERO if signf(d.x) == float(p.facing) else Vector2(signf(d.x), 0))
				await tap(button, 2)
			else:
				_go(near.position, 22.0)
				await frames(2)
			continue
		var left: Array = s.hidden.filter(func(h): return not h.found and is_instance_valid(h.who))
		if left.is_empty():
			steer(Vector2.ZERO)
			await frames(4)
			continue
		left.sort_custom(func(a, b): return a.who.position.distance_to(nico().position) < b.who.position.distance_to(nico().position))
		var d: Vector2 = left[0].who.position - nico().position
		if absf(d.x) < 60.0 and absf(d.y) < 6.0:
			steer(Vector2.ZERO if signf(d.x) == float(nico().facing) else Vector2(signf(d.x), 0))
		else:
			_go(left[0].who.position - Vector2(44.0 * signf(d.x), 0))
		await frames(2)
	steer(Vector2.ZERO)

func _who() -> void:
	await _line(16, true)
	var s := await _begin("dark", {"sec": 1})
	check(s.hidden.size() == 4 and s.hidden.any(func(h): return h.who.position.x > 190.0 and h.who.position.x < 540.0 and h.who.position.y < 226.0), "who: one of them stands between the ribs")
	_seek(s, "punch")
	await frames(60)
	await snap("who_dark")
	await until(func(): return s.found >= 1)
	await frames(14)
	await snap("who")
	check(await until(_over, 7000) and last.found == 4, "who: PUNCH alone finds all four")
	await _done("who's there, PUNCH", 2)
	s = await _begin("dark", {"sec": 2, "part": "B"})
	await _seek(s, "kick")
	await _done("who's there, KICK", 2)

func _who_idle() -> void:
	await _line(30, true)
	await _begin("dark", {"sec": 1})
	check(await until(_over, 4000), "who: the light goes on by itself")
	await _done("who's there, standing still", 0)

# ---------------------------------------------------------------- signal box
func _levers(s: LineStop, button: String, wrong: bool = false) -> void:
	while worth == null and Engine.get_physics_frames() - began < 6000:
		if s.showing or s.done != "":
			steer(Vector2.ZERO)
			await frames(4)
			continue
		var i: int = s.row[s.given]
		if wrong:
			i = (i + 1) % 3
		var x: float = s.at(s.X[i] - 18.0).x
		if absf(nico().position.x - x) > 5.0 or absf(nico().position.y - 238.0) > 6.0:
			_go(Vector2(x, 238.0), 5.0)
			await frames(1)
		elif nico().facing < 0:
			steer(Vector2.RIGHT)
			await frames(2)
		else:
			steer(Vector2.ZERO)
			await tap(button, 2)
			await frames(26)

func _box() -> void:
	await _line()
	var s := await _begin("box", {"sec": 1, "part": "B"})
	check(s.row.size() == 3, "box: a row of three")
	await until(func(): return s.levers.any(func(l): return l.on > 0))
	await frames(10)
	await snap("box")
	for b in ["punch", "kick", "interact"]:
		if b != "punch":
			s = await _begin("box", {"sec": 2, "part": "B"})
		await _levers(s, b)
		check(worth.get("road", false) and last.wrong == 0, "box: %s alone, CLEAR ROAD" % b)
		await _done("box, " + b, 1)
	After.parts.line.book("line_ever")["services"] = 16
	s = await _begin("box", {"sec": 1, "part": "B"})
	check(s.row.size() == 5, "box: five of them after fifteen services")
	await _levers(s, "punch")
	await _done("box, five", 1)

func _box_wrong() -> void:
	await _line(30)
	var s := await _begin("box", {"sec": 1, "part": "B"})
	_levers(s, "punch", true)
	await until(func(): return s.done == "herself", 3000)
	await frames(100)
	await snap("box_herself")
	check(await until(_over, 1200) and not worth.has("road") and last.wrong == 3, "box: after three mistakes she does it herself")
	await _done("box, three mistakes", 0)
	await _begin("box", {"sec": 1, "part": "B"})
	check(await until(_over, 3000), "box: and when he only stands there")
	await _done("box, standing still", 0)

# ---------------------------------------------------------------- knocked out in the middle
func _down(day: bool, list: Array) -> void:
	await _line(16, day)
	for id in list:
		for after in [40, 300]:
			await _begin(id, {"sec": 3, "part": "B" if id == "box" else "A"})
			await frames(after)
			if worth != null:
				continue
			After.parts.line.give_up() if after == 300 else null
			floor_him()
			check(await until(_over, 900) and worth.is_empty(), "lose: %s after %d ticks is worth nothing" % [id, after])
			god = true
			await frames(60)
			tidy("lose, " + id)
			check(nico().hp > 0 and enemies().is_empty() and room().npcs.is_empty(), "lose, %s: he is on his feet and alone" % id)
			check(absf(room().vis._dark_target - 1.0) < 0.01, "lose, %s: the lights are on" % id)

func _lose_a() -> void:
	await _down(false, ["check", "gate", "trunks", "lost"])

func _lose_b() -> void:
	await _down(false, ["tea", "dark", "box"])
	await _down(true, ["gate", "dark"])
