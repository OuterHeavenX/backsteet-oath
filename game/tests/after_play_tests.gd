extends "res://tests/after_base.gd"
## Somebody who plays on and on: Night Calls off the real board and evenings in the tent, one after the other in ONE game, with two feet and
## one button. It finds what one job leaves behind for the next, and says how long everything takes, what it pays and what stays in memory.
##   COUNT=40 calls (the usual run: 3)   LEVEL=18   LAMPS=14   HEAT=..   BUTTON=punch|kick|both   SEED=1   GOD=0 (he can be knocked out)
##   ROWS=nc_a,nc_b (only these calls, one after the other, instead of what the board deals)

const PARTS := ["calls", "calls2", "calls3", "tent"]

var c: Node
var button := "punch"
var _stuck := 0
var _turns := 0
var _last := Vector2.ZERO

static func env(n: String, d: int) -> int:
	return int(OS.get_environment(n)) if OS.get_environment(n) != "" else d

func _calls() -> void: await _nights(env("SEED", 1), env("COUNT", 3), "punch")
func _calls2() -> void: await _nights(env("SEED", 1) + 1, env("COUNT", 3), "kick")
func _calls3() -> void: await _nights(env("SEED", 1) + 2, env("COUNT", 3), "punch")

## What is there now: nodes, nodes outside the tree, megabytes.
func _weight() -> Array:
	return [int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		snappedf(Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0, 0.1)]

func _nights(dice: int, count: int, with: String) -> void:
	await evening("oq_kettle", "x:900", {"level": env("LEVEL", 18), "lamps": env("LAMPS", 14)})
	GameState.set_flag("calls_told")
	for r in Content.rooms:                  # he knows the whole city
		if not r in BELOW:
			GameState.visited[r] = true
	c = After.parts.calls
	c.book().merge({"shows": 1, "slot": 0}, true)
	seed(dice)
	god = env("GOD", 1) == 1
	button = with if OS.get_environment("BUTTON") in ["", "both"] else OS.get_environment("BUTTON")
	var only: Array = Array(OS.get_environment("ROWS").split(",", false))
	if not only.is_empty():
		count = only.size()
	var from := [GameState.level, GameState.xp, GameState.stripes()]
	var won := 0
	var all := 0
	var kinds := {}
	if only.is_empty():
		c.open_board()
	for i in count:
		if OS.get_environment("BUTTON") == "both":
			button = ["punch", "kick"][i % 2]
		if not only.is_empty():              # each of them fresh, and well rested
			if i > 0:
				await press_sheet("stay")
				await until(func(): return After.job == null and not w.transitioning, 1800)
				await frames(30)
			nico().hp = GameState.max_hp()
			c.take(only[i], env("HEAT", 0), true)
		elif not await _next(i):
			break
		if not check2(await until(func(): return c.state == "call" and c.kind != null, 3600), "call %d begins (%s, %s)" % [i + 1, c.state, w.top_menu()]):
			break
		await frames(30)
		var id := str(c.row.id)
		var kind := str(c.row.kind)
		var heat: int = c.heat
		var t: int = await _play(24000)
		var res := [null]
		c.ended.connect(func(ok): res[0] = ok, CONNECT_ONE_SHOT)
		if not check2(c.state != "call", "%s has an end: %s" % [id, _where()]):
			break
		var n := 0
		while n < 5400 and not w.top_menu() is ResultSheet:        # what comes before the sheet: hands, hats, lamps, words
			if not w.dialogue.active and nico() != null and n % 40 == 0:
				await tap(button, 2)
			await frames(4)
			n += 4
		if not check2(w.top_menu() is ResultSheet, "%s ends with a sheet (%s, %s)" % [id, c.state, w.top_menu()]):
			break
		var m: ResultSheet = w.top_menu()
		all += t
		kinds[kind] = int(kinds.get(kind, 0)) + 1
		print("NOTE %2d %-14s %-7s heat %2d %5.1f s  %s  hp %3d%%  lamps %3d  %s  %s" % [i + 1, id, kind, heat, t / 60.0, "won " if res[0] == null and m.data.title != Act4Part.short("call dead") else "LOST",
			100 * nico().hp / GameState.max_hp() if nico() != null else 0, After.lamps.count(), str(_weight()), room().room_id])
		won += 1 if m.data.title != Act4Part.short("call dead") else 0
	if w.top_menu() is ResultSheet:
		await press_sheet("stay")
	check(await until(func(): return After.job == null and not w.transitioning, 1800), "the night has an end")
	await frames(90)
	tidy("after %d calls" % count)
	print("NOTE %d calls, %d won, %.1f minutes in the street, %.0f XP, kinds %s" % [count, won, all / 3600.0, Pay.grown(from), kinds])

func check2(ok: bool, what: String) -> bool:
	check(ok, what)
	return ok

## Off the sheet or the board to the next one: every other time he looks at the board, and there he takes any of the cards.
func _next(i: int) -> bool:
	if w.top_menu() is ResultSheet:
		var m: ResultSheet = w.top_menu()
		await press_sheet("more" if i % 2 == 1 and m.get("more") != null else "go")
		await until(func(): return w.top_menu() is CardBoard or c.state in ["call", "way", "air"] or w.transitioning or w.dialogue.active, 600)
	if not await until(func(): return w.top_menu() is CardBoard, 90 if i > 0 else 900):
		return true                      # the button led straight on
	await frames(10)
	var b: CardBoard = w.top_menu()
	var ids: Array = b.data.cards.filter(func(x): return x.get("open", false)).map(func(x): return str(x.id))
	if ids.is_empty():
		return check2(false, "there is something on the board")
	b._born = 0
	b._choose(ids[randi() % ids.size()])
	await frames(10)
	return true

func _where() -> String:
	return "nico %s %s, %s, foes %s, offers %s" % [nico().position.round() if nico() != null else null, nico().state if nico() != null else "", c.kind.counter() if c.kind != null else "",
		enemies().map(func(e): return "%s %s %s%s hp %d" % [e.enemy_id, e.position.round(), e.state, " hold" if e.hold else "", e.hp]), room().offers.map(func(o): return o.id)]

# ---------------------------------------------------------------- how he plays
func _play(limit: int) -> int:
	var t := 0
	while t < limit and c.state in ["call", "way"]:
		var p := nico()
		if p == null or room() == null or c.kind == null or c.state == "way" or w.transitioning or w.dialogue.active or not p.control_enabled:
			steer(Vector2.ZERO)
			await frames(4)
			t += 4
			continue
		var g := _goal(p)
		var d: Vector2 = g[0] - p.position
		if g[0] == Vector2.INF:
			steer(Vector2.ZERO)
			await frames(5)
			t += 5
		elif g[1] > 0.0 and absf(d.x) < g[1] and absf(d.y) < g[2]:
			steer(Vector2.ZERO)
			if signf(d.x) != float(p.facing) and absf(d.x) > 4.0:
				steer(Vector2(signf(d.x), 0))
				await frames(1)
			await tap(button, 2)
			await frames(int(g[3]))
			t += 4 + int(g[3])
			_stuck = 0
		elif _stuck > 9:                 # something stands in the way: round it, this side first
			_turns += 1
			var n := 16 + 8 * (_turns % 4)
			steer(Vector2(-0.5 * signf(d.x) if _turns % 3 == 0 else signf(d.x) * 0.4, 1.0 if _turns % 2 == 1 else -1.0))
			await frames(n)
			t += n
			_stuck = 0
		else:
			_stuck = _stuck + 1 if p.position.distance_to(_last) < 0.5 and p.state in ["idle", "walk", "run"] else 0
			_last = p.position
			steer(Vector2(0.0 if absf(d.x) < (14.0 if g[1] > 0.0 else 5.0) else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
			await frames(2)
			t += 2
	steer(Vector2.ZERO)
	return t

func _near(list: Array) -> Node2D:
	var best: Node2D = null
	for e in list:
		if best == null or e.position.distance_to(nico().position) < best.position.distance_to(nico().position):
			best = e
	return best

## [where he goes, how near he strikes (0 = he only goes there), how exactly in depth, frames he waits afterwards]
func _goal(p: Player) -> Array:
	var k: CallKind = c.kind
	var kind := str(c.row.kind)
	var foes := enemies().filter(func(e): return not (e is Boss and e.brain is BtGuest and e.brain.out))
	var near := _near(foes)
	var no := [Vector2.INF, 0.0, 0.0, 0]
	match kind:
		"odd":
			return _odd(k, p)
		"chase":
			if k.mode == "gone":
				return [Vector2(k.x1, 281), 0.0, 0.0, 0]
			if k.mode == "hide":
				var covers: Array = k._covers.filter(func(q): return not q[2]).map(func(q): return q[0])
				return [_near(covers).position + Vector2(0, 4), 30.0, 9.0, 0] if not covers.is_empty() else no
			if k.thief == null or not is_instance_valid(k.thief):
				return no
			if k.mode == "corner":
				return [_near(foes + [k.thief]).position, 28.0, 9.0, 0]
			return [k.thief.position, 0.0 if k.mode in ["spurt", "held"] else 40.0, 9.0, 0]
		"duel":
			if k._sat:
				return [p.position + Vector2(p.facing, 0), 30.0, 9.0, 10]
		"shutter", "paint":              # whoever is at work comes first
			if kind == "paint" and k._ladder != null:
				return [k._ladder.position, 30.0, 9.0, 0]
			var busy := foes.filter(func(e): return e.seek_spot != Vector2.INF)
			if not busy.is_empty():
				return [_near(busy).position, 30.0, 9.0, 0]
		"dark":
			if near == null or absf(near.position.x - p.position.x) > 150.0:
				var b: Dictionary = k._nearest_box(p.position.x, func(q): return not q.on)
				if not b.is_empty():
					return [b.at + Vector2(0, 24), 30.0, 26.0, 0]
		"walk", "carry":
			if near == null or absf(near.position.x - p.position.x) > (190.0 if kind == "walk" else 150.0):
				if kind == "carry" and not k.arm.held and is_instance_valid(k.arm.thing):
					return [k.arm.thing.position, 0.0, 0.0, 0]
				var to := Vector2(k.to_x(), 280.0)
				if kind == "walk" and k.last_leg():
					to.x = clampf(to.x, k.who.position.x - 60.0, k.who.position.x + 60.0)
				return [to, 0.0, 0.0, 0]
	if near != null:
		return [near.position, 30.0, 9.0, 0]
	var o := _offer(p)
	return [o, 16.0, 200.0, 10] if o != Vector2.INF else no

## The nearest thing to do: an offer that lies at a place.
func _offer(p: Player) -> Vector2:
	var best := Vector2.INF
	for o in room().offers:
		if o.reach.x > 1000.0:
			continue
		var at: Vector2 = o.at.position if o.at is Node2D else o.at
		if best == Vector2.INF or absf(at.x - p.position.x) < absf(best.x - p.position.x):
			best = at
	return best

func _odd(k: CallKind, p: Player) -> Array:
	var o = k.get("it")
	if o == null:
		return [Vector2.INF, 0.0, 0.0, 0]
	if str(c.row.id) == "nc_odd_cat" and o._sat:
		return [Vector2.INF, 0.0, 0.0, 0]
	var at := _offer(p)
	if at == Vector2.INF and (o.get("_walks") == true or o.get("_arm") == true):
		at = p.position + Vector2(-60.0 if o.get("_walks") == true else 60.0, 0)
	return [at, 15.0, 400.0, 10] if at != Vector2.INF else [Vector2.INF, 0.0, 0.0, 0]

# ---------------------------------------------------------------- the tent
## Evening after evening off the poster board, each from the curtain to the sheet.
func _tent() -> void:
	button = OS.get_environment("BUTTON") if OS.get_environment("BUTTON") in ["punch", "kick"] else "punch"
	await evening("bw_bigtop", "x:640", {"level": env("LEVEL", 18), "lamps": env("LAMPS", 40)})
	for f in ["bt_open", "bt_met"]:
		GameState.set_flag(f)
	god = env("GOD", 1) == 1
	seed(env("SEED", 1))
	var t: Node = After.parts.bigtop
	for i in range(env("FROM", 1), env("FROM", 1) + env("COUNT", 2)):
		t.raise(i)
		if not check2(await until(func(): return t.state == "bout", 2400), "evening %d begins (%s)" % [i, t.state]):
			return
		var from: int = room().ticks
		if not check2(await brawl(button, func(): return w.top_menu() is ResultSheet, 30000), "evening %d has an end (%s, bout %d)" % [i, t.state, t.bout]):
			return
		var m: ResultSheet = w.top_menu()
		print("NOTE evening %d: %d s, %s, stars %s, lamps %d, %s" % [i, (room().ticks - from) / 60, m.data.title, m.data.get("marks", []).map(func(x): return x[1]), After.lamps.count(), _weight()])
		await press_sheet("stay")
		check(await until(func(): return After.job == null and not w.transitioning, 1800), "evening %d: it is over" % i)
		await frames(90)
		tidy("evening %d" % i)
