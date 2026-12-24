extends "res://tests/after_person.gd"
## Somebody who plays on and on: Night Calls off the real board and evenings in the tent, one after the other in ONE game, with two feet and
## one button. It finds what one job leaves behind for the next, and says how long everything takes, what it pays and what stays in memory.
##   COUNT=40 calls (the usual run: 3)   LEVEL=18   LAMPS=14   HEAT=..   BUTTON=punch|kick|both   SEED=1   GOD=0 (he can be knocked out)   RELAXED=1
##   ROWS=nc_a,nc_b (only these calls, one after the other, instead of what the board deals; each at LEVEL, with full health; one that has no
##   end after 233 seconds is given up and called HANG). The health in the line is what he had left when the call was over.
##   GOOD=1: somebody who plays with care. He has spent his points and learned the techniques of his level, guards three blows of four that
##   come from the front, steps off marked ground, trips whoever hides behind his arms, sets down what he carries before he fights and
##   minds it there, goes to a word that is nearly done, to whoever reaches for the one he takes home, and drums on the van before it is full.
## The part `whole`: from a finished game of 1.8.0 on, lamp by lamp, whatever burns next (see there).
## The part `monkey`: any button at any time, and the evenings have to stand it (see there, too).

const PARTS := ["calls", "calls2", "calls3", "tent", "whole", "monkey"]

var _nerves := -1                    # what is left of them when the walk is over
var c: Node
var button := "punch"
var _stuck := 0
var _turns := 0
var _last := Vector2.ZERO
var _seen_blow := {}                 # careful: the attacks he has already made up his mind about, enemy -> [tick it began, does he see it]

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
	await evening("oq_kettle", "x:900", {"level": env("LEVEL", 18), "lamps": env("LAMPS", 14), "relaxed": env("RELAXED", 0) == 1})
	GameState.set_flag("calls_told")
	for r in Content.rooms:                  # he knows the whole city
		if not r in BELOW:
			GameState.visited[r] = true
	c = After.parts.calls
	c.book().merge({"shows": 1, "slot": 0}, true)
	seed(dice)
	god = env("GOD", 1) == 1
	button = with if OS.get_environment("BUTTON") in ["", "both"] else OS.get_environment("BUTTON")
	if env("GOOD", 0) == 1:
		_learned()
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
			GameState.level = env("LEVEL", 18)
			GameState.xp = 0
			nico().hp = GameState.max_hp()
			GameState.hp = GameState.max_hp()
			c.take(only[i], env("HEAT", 0), true)
		elif not await _next(i):
			break
		if not check2(await until(func(): return c.state == "call" and c.kind != null, 3600), "call %d begins (%s, %s)" % [i + 1, c.state, w.top_menu()]):
			break
		await frames(30)
		var id := str(c.row.id)
		var kind := str(c.row.kind)
		var heat: int = c.heat
		var t: int = await _play(24000 if only.is_empty() else 14000)
		var left: int = 100 * maxi(0, nico().hp if nico() != null else 0) / GameState.max_hp()
		if c.state == "call" and not only.is_empty():
			print("NOTE %2d %-14s %-7s heat %2d %5.1f s  HANG  %s" % [i + 1, id, kind, heat, t / 60.0, _where()])
			c.give_up()
			await until(func(): return After.job == null and not w.transitioning, 1800)
			continue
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
		print("NOTE %2d %-14s %-7s heat %2d %5.1f s  %s  hp %3d%%  lamps %3d  %s  %s%s" % [i + 1, id, kind, heat, t / 60.0, "won " if res[0] == null and m.data.title != Act4Part.short("call dead") else "LOST",
			left, After.lamps.count(), str(_weight()), room().room_id, "  nerves %d" % _nerves if _nerves >= 0 else ""])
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
	_nerves = -1
	while t < limit and c.state in ["call", "way"]:
		var p := nico()
		if c.kind != null and "nerves" in c.kind:      # somebody he sees home: how much more would he have stood?
			_nerves = c.kind.nerves
		if env("GOOD", 0) == 1 and p != null and room() != null and c.kind != null and p.control_enabled and c.state == "call" and not w.transitioning and not w.dialogue.active and await _careful(p):
			t += 3
			continue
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
	if env("GOOD", 0) == 1:
		var first := _first_things(k, kind, foes)
		if not first.is_empty():
			return first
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

# ---------------------------------------------------------------- somebody who plays with care (GOOD=1)
## What he has learned by this level, and his points in everything alike.
func _learned() -> void:
	for k in Content.skills:
		if not GameState.has_skill(k) and int(Content.skills[k].get("level", 1)) <= GameState.level:
			GameState.skills.append(k)
	GameState.points = GameState.level - 1
	var i := 0
	while GameState.points > 0 and i < 300:
		GameState.spend_point(GameState.alloc.keys()[i % GameState.alloc.size()])
		i += 1

## What his hands do before he thinks of going anywhere: true = that took three ticks.
func _careful(p: Player) -> bool:
	if not p.state in ["idle", "walk", "run", "guard"]:
		return false
	for h in room().lane_hazards:            # off the marked ground
		if h.team == Actor.TEAM_ENEMY or h.act == "mark" or h.skip.has(p):
			continue
		var d: Vector2 = p.position - h.position
		if not h.holds(p) and not (h.front > 0.0 and absf(d.y) < h.half.y and absf(d.x) < h.half.x):
			continue
		if h.is_ring:
			steer(Vector2(1 if d.x > 0.0 else -1, 0))
		else:
			var up := d.y < 0.0
			if up and h.position.y - h.half.y < room().walk_top + 6.0:
				up = false
			elif not up and h.position.y + h.half.y > room().walk_bot - 6.0:
				up = true
			steer(Vector2(0, -1 if up else 1))
		act("guard", false)
		await frames(3)
		return true
	var threat: Enemy = null
	var hides: Enemy = null
	var close := 0
	for e in enemies():
		var d: Vector2 = e.position - p.position
		if absf(d.x) > 60.0 or absf(d.y) > 16.0 or e.state == "knockdown":
			continue
		close += 1
		if e.state == "guard" and absf(d.x) < 40.0:
			hides = e
		if e.state == "attack" and e.atk_t <= int(e.atk.get("startup", 4)) + int(e.atk.get("active", 3)) and signf(-d.x) == float(e.facing):
			var began: int = Engine.get_physics_frames() - e.atk_t
			if absi(int(_seen_blow.get(e, [-99, false])[0]) - began) > 6:
				_seen_blow[e] = [began, randf() < 0.75]
			if _seen_blow[e][1]:
				threat = e
	var arm: Armful = c.kind.get("arm") if str(c.row.kind) == "carry" else null
	if arm != null and arm.held and enemies().any(func(e): return absf(e.position.x - p.position.x) < 130.0 and not e.hold):
		act("guard", false)
		steer(Vector2.ZERO)
		await tap("interact", 2)
		await frames(6)
		return true
	if p.is_carrying_heavy() or (arm != null and arm.held):
		return false
	if arm != null and is_instance_valid(arm.thing) and absf(arm.thing.position.x - p.position.x) < 24.0 and absf(arm.thing.position.y - p.position.y) < 24.0 and close == 0 and room().offers.any(func(o): return o.id == "take"):
		act("guard", false)
		steer(Vector2.ZERO)
		await tap("interact", 2)
		await frames(4)
		return true
	if threat != null:
		var side := signf(threat.position.x - p.position.x)
		if threat.atk.get("unblockable", false) or threat.atk.get("guard_break", false):       # nothing for his arms: a step to the side
			act("guard", false)
			steer(Vector2(-side, 1 if p.position.y < (room().walk_top + room().walk_bot) * 0.5 else -1))
			await frames(3)
			return true
		if side != float(p.facing) and p.state != "guard":
			steer(Vector2(side, 0))
			await frames(1)
		steer(Vector2.ZERO)
		act("guard", true)
		await frames(3)
		return true
	if (hides != null or close >= 3) and p.held == "" and GameState.has_skill("sweep") and randf() < (0.5 if hides != null else 0.2):
		steer(Vector2.ZERO)
		act("guard", true)
		await frames(2)
		await tap("punch", 2)
		act("guard", false)
		await frames(2)
		return true
	act("guard", false)
	return false

## What he goes for before whoever is nearest: [] = nothing.
func _first_things(k: CallKind, kind: String, foes: Array) -> Array:
	match kind:
		"haul":
			var full: int = k._of("van").size()
			if k._rest <= 0 and (k._leave > 0 or full >= int(k.n("full", 4.0)) - 1) and not k._gone:
				return [Vector2(k.van.position.x, k.van.position.y + 22.0), 78.0, 9.0, 0]
			var loads := foes.filter(func(e): return e.scripted_anim == "carry_walk")
			loads.sort_custom(func(a, b): return absf(a.position.x - k._tail.x) < absf(b.position.x - k._tail.x))
			if not loads.is_empty():
				return [loads[0].position, 30.0, 9.0, 0]
		"paint":
			var at: Vector2 = nico().position    # the nearest of them, unless a word is nearly done somewhere else
			var best := [Vector2.INF, INF]
			for q in k.walls:
				if q.done or q.man == null or not is_instance_valid(q.man):
					continue
				var far: float = absf(q.man.position.x - at.x)
				var slack: float = (k.word.length() - q.k) / (k.word.length() - 1.0) * k._word_takes - far * 0.6
				var score: float = slack - 10000.0 if slack < 500.0 else far
				if score < best[1]:
					best = [k._ladder.position if q.man == k._up and k._ladder != null else q.man.position, score]
			var by := _near(foes)                # whoever stands before him is dealt with first, if there is time for it
			if by != null and best[1] > -5000.0 and by.position.distance_to(at) < 90.0:
				return [by.position, 30.0, 9.0, 0]
			if best[0] != Vector2.INF:
				return [best[0], 30.0, 9.0, 0]
		"walk":                              # whoever reaches for the one he takes home
			if is_instance_valid(k.who):
				var grabs := foes.filter(func(e): return e.has_meta("going") and e.position.distance_to(k.who.position) < 130.0)
				if not grabs.is_empty():
					return [_near(grabs).position, 30.0, 9.0, 0]
		"carry":                             # whoever is about to kick what stands on the ground
			var boots := foes.filter(func(e): return e.has_meta("boot"))
			if not boots.is_empty() and not k.arm.held:
				return [_near(boots).position, 30.0, 9.0, 0]
	return []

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

# ---------------------------------------------------------------- the whole part
## Somebody who has finished the story opens the list, picks one of the dark lamps, takes the way it offers, plays what comes, and goes
## wherever a scene waits for him. One line for every step with the minutes of the game, and a sum at the end.
##   SAVE=finished_all|finished|<absolute path>   UNTIL=100 lamps (the usual run: three more)   MINUTES=900   TRIES=3 for each lamp
##   KEY=0: the brass key stays in his pocket (how hard is a lamp by itself?)
##   LAMP=<id>: only this one   KEEP=<folder>: after every new lamp a save, save_<number>.json   BUTTON SEED GOD as above
## What a person does besides fighting is in after_person.gd.
var _from := 0                       # the tick it began with
var _tries := {}                     # lamp -> how often he has gone for it
var _astray := {}                    # lamp -> how often something else came of it: another card, or the man in the hat was not due yet
var _other_card := false
var _seen := {}                      # scene -> minute
var _sheets := 0
var _downs := 0

func _minutes() -> float:
	return (Engine.get_physics_frames() - _from) / 3600.0

func _whole() -> void:
	var file: String = OS.get_environment("SAVE") if OS.get_environment("SAVE") != "" else "finished_all"
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file if file.begins_with("/") else "res://tests/fixtures/saves_1_8_0/save_%s.json" % file))
	if w and is_instance_valid(w):
		w.queue_free()
		await frames(2)
	GameState.reset_new_game()
	GameState.from_dict(d.get("data", d))
	Story.busy = false
	await _world()
	seed(env("SEED", 1))
	god = env("GOD", 1) == 1
	button = OS.get_environment("BUTTON") if OS.get_environment("BUTTON") in ["punch", "kick"] else "punch"
	fist = button
	c = After.parts.calls
	_from = Engine.get_physics_frames()
	if not After.wants("ah_list"):             # the scenes that open the four doors are not there: they stand open
		for f in ["lamp_list", "calls_told", "bt_open", "bt_met", "sx_lift"]:
			GameState.set_flag(f)
		After.lamps.look()
	for f in OS.get_environment("FLAGS").split(",", false):
		GameState.set_flag(f)
	var goal := env("UNTIL", 0)
	var grown := [GameState.level, GameState.xp, GameState.stripes()]
	print("NOTE from %s: level %d, %d lamps, $%d" % [file, GameState.level, After.lamps.count(), GameState.cash])
	var idle := 0
	if not GameState.has_flag("act4_welcomed"):         # Dot has a word with him first, and behind her stands Eli with the list
		await w.change_room("int_diner", "door:out" if Content.room("int_diner").get("doors", []).any(func(d): return d.id == "out") else "x:300")
		await until(func(): return GameState.has_flag("act4_welcomed"), 3600)
		print("NOTE %6.1f min  Dot's welcome: %s" % [_minutes(), GameState.has_flag("act4_welcomed")])
	var last_evening := false
	var refused := 0
	_kept = After.lamps.count()
	while _minutes() < env("MINUTES", 900):
		if not check2(await _calm(), "whole: he has his hands free again (%s)" % _state()):
			break
		_keeps()
		if last_evening:
			break
		if await offers_here():
			await _whatever({"id": ""})
			continue
		if await _scene_waits() or await _told(deliver, "a letter") or await _told(errand, Story.objective_text()) or await _told(line_three, "line three"):
			continue
		if goal == 0:                        # the usual run: it goes on, and that is all it wants to know
			goal = After.lamps.count() + 3
		if After.lamps.count() >= goal and (goal < 100 or GameState.check("ah:wed")):
			if goal < 100:
				break
			last_evening = true               # every lamp burns, they are married: what does he do tonight?
		if await _with_the_key():
			continue
		var l := _next_lamp()
		if l.is_empty() and After.lamps.count() < 100:
			print("NOTE no dark lamp is left that he knows a way to: %s" % [After.lamps.list().filter(func(x): return not After.lamps.burns(x.id)).map(func(x): return x.id)])
			break
		elif l.is_empty():                   # an evening in the tent, for its own sake or because the drummer only plays there
			l = After.lamps.lamp("bt_%da" % (1 + randi() % 8))
		var before: int = After.lamps.count()
		var at := _minutes()
		if After.lamps.burns(l.id):          # (a lamp that burns has no button on the map)
			if await travel("bw_bigtop"):
				await press_at("bt_board")
		elif not await lamp_map(l):
			refused += 1
			if not check2(refused < 12, "whole: the map takes him somewhere (%s, %s)" % [l.id, After.why_not()]):
				break
			continue
		refused = 0
		_tries[l.id] = int(_tries.get(l.id, 0)) + 1
		_other_card = str(l.id).begins_with("nc_") and str(l.id).ends_with("_3") and not After.parts.calls.board.hat_due(str(l.place))
		await _whatever(l)
		var got: int = After.lamps.count() - before
		idle = 0 if got > 0 else idle + 1
		print("NOTE %6.1f min  %-14s %d. try %5.1f min  %+d lamps = %3d  level %d.%02d  %d tickets  $%d  %s%s" % [_minutes(), l.id, _tries[l.id], _minutes() - at, got, After.lamps.count(), GameState.level,
			int(100.0 * GameState.xp / GameState.xp_needed(GameState.level)), Pay.have(), GameState.cash, room().room_id if room() != null else "?", "" if After.lamps.burns(l.id) else "   (still dark)"])
		if _other_card and not After.lamps.burns(l.id) and int(_astray.get(l.id, 0)) < 6:      # that was not a try for this lamp at all
			_tries[l.id] -= 1
			_astray[l.id] = int(_astray.get(l.id, 0)) + 1
	print("NOTE whole: %.1f minutes, %d lamps, level %d, %.0f XP, %d tickets, $%d, %d sheets, %d times on the floor, scenes %s" % [_minutes(), After.lamps.count(), GameState.level, Pay.grown(grown), Pay.have(),
		GameState.cash, _sheets, _downs, _seen])
	print("NOTE whole: with the key %s, tries %s" % [After.lamps.by_hand().keys(), _tries])
	print("NOTE whole: story %.1f min with every box tapped away, %.1f min of reading in it; %s" % [scenes / 3600.0, reading / 60.0, Story.objective_text()])
	print("NOTE whole: %s" % str(_weight()))
	check(After.lamps.count() >= goal or OS.get_environment("UNTIL") != "", "whole: three more lamps (%d of %d)" % [After.lamps.count(), goal])

var _kept := 0
## KEEP=<folder>: the save of this moment, whenever a lamp has gone on.
func _keeps() -> void:
	var n: int = After.lamps.count()
	if n == _kept:
		return
	_kept = n
	print("NOTE %6.1f min  LAMP %d  level %d  %d tickets  $%d" % [_minutes(), n, GameState.level, Pay.have(), GameState.cash])
	var to := OS.get_environment("KEEP")
	if to != "":
		DirAccess.make_dir_recursive_absolute(to)
		var f := FileAccess.open("%s/save_%d.json" % [to, n], FileAccess.WRITE)
		f.store_string(JSON.stringify(GameState.to_dict()))
		f.close()

## He has gone somewhere to press or to speak: what came of it, and how long it was.
func _told(what: Callable, name_: String) -> bool:
	var at := _minutes()
	if not await what.call():
		return false
	await _whatever({"id": ""}, 1800)
	await _calm()
	print("NOTE %6.1f min  %s, %.1f min, now in %s" % [_minutes(), name_, _minutes() - at, room().room_id if room() != null else "?"])
	return true

## A lamp he has failed at three times, and the list says the brass key fits.
func _with_the_key() -> bool:
	if not GameState.has_key("lamp_key") or env("KEY", 1) == 0:
		return false
	for l in After.lamps.list():
		if bool(l.get("key", false)) and not After.lamps.burns(l.id) and int(_tries.get(l.id, 0)) >= 3:
			if After.lamps.turns_left() == 0 and not await buy_a_turn():
				return false
			await _calm()
			var ok := await lamp_map(l, "key")
			check(ok, "whole: the brass key lights %s" % l.id)
			print("NOTE %6.1f min  %-14s with the brass key after %d tries: %s, %d turns left" % [_minutes(), l.id, _tries[l.id], ok, After.lamps.turns_left()])
			return ok
	return false

## Everything that can hold a fight or a scene up, for the note about an evening that does not come to its end.
func _stand() -> String:
	var r: Room = room()
	if r == null:
		return "no room"
	var who: Array = r.actors.filter(func(x): return is_instance_valid(x)).map(func(x): return "%s %s t%d z%.1f hp%d%s%s%s '%s'" % [x.enemy_id if x is Enemy else x.char_id,
		x.state, x.state_t, x.z, x.hp, " frozen" if x.frozen else "", " in the scene" if x.get_meta("cutscene_active", false) else "", " scripted" if x.get_meta("scripted_freeze", false) else "", x.scripted_anim])
	return "paused %s, down %s, state of the job %s, %s" % [get_tree().paused, w.defeated, str(After.job.get("state")) if After.job != null else "-", who.slice(0, 8)]

func _state() -> String:
	return "job %s, busy %s, scene %s, box %s, black %s, under way %s, menu %s, room %s, nico %s" % [After.job.name if After.job != null else "none", Story.busy, room() != null and room().cutscene, w.dialogue.active,
		SceneFlow.is_black(), w.transitioning, _class_of(w.top_menu()), room().room_id if room() != null else "none", nico().position if nico() != null else null]

func _class_of(m: Control) -> String:
	if m == null:
		return "none"
	var kind: Script = m.get_script()
	while kind != null and kind.get_global_name() == &"" and kind.get_base_script() != null:
		kind = kind.get_base_script()
	return str(kind.get_global_name()) if kind != null else m.get_class()

## Everything that is still open is put away, everything that still talks is heard.
func _calm() -> bool:
	var free := 0
	for i in 5400:
		var m: Control = w.top_menu()
		if After.job != null and not Story.busy and not w.dialogue.active and m == null:
			await _whatever({"id": ""})                 # a scene has led him straight into an evening: he plays it
		elif m is ResultSheet:
			await press_sheet("stay")
		elif m is CardBoard or m is LineBoard or m is LampMenu or m != null:
			await _put_away(m)
			await frames(6)
		elif After.job == null and room() != null and nico() != null and not Story.busy and not room().cutscene and not w.dialogue.active and not SceneFlow.is_black() and not w.transitioning:
			if not enemies().is_empty() and (room().exits_locked or room().combat_active()):      # somebody has been waiting for him here
				await brawl(button, func(): return w.top_menu() != null or After.job != null or enemies().is_empty(), 1800)
				free = 0
				continue
			free += 1
			if free > 40 and not nico().control_enabled:      # he sits somewhere, beside somebody, until he wants to get up
				await tap("move_right", 3)
				free = 20
			elif free > 40:
				return true
		else:
			free = 0
		await frames(1)
	return false

func _put_away(m: Control) -> void:
	if m.get("_born") != null:
		m._born = -9999
	if m is DefeatMenu:            # one of its two buttons, as everybody has to
		_downs += 1
		if not await pick(button_with(m, "street again" if not m.boss_retry else "Retry") if m.retry_enabled and randf() < 0.5 else button_with(m, "Wake up")):
			check(false, "whole: the menu after a defeat answers the keys")
			w.respawn_at_hub(m.loss)
		return
	if m is LineCards:             # the tube asks, and there is no BACK: he goes home
		await pick_card(m, "home")
		await frames(6)
		return
	var name_: String = m.get_script().resource_path.get_file()
	await menus_away()
	if is_instance_valid(m) and w.top_menu() == m:
		check(false, "whole: %s goes away with the key for BACK" % name_)
		m.close()

## A scene that waits in some room (story.gd, own.due): he goes there.
func _scene_waits() -> bool:
	var story: Node = After.parts.story
	for row in Content.after.story.due:
		var where: String = story._place(row) if story.has_method("_place") else str(row[1])
		var id: String = story.due(where)
		if id != str(row[0]) or int(_seen.get(id, 0)) >= 2:
			continue
		_seen[id] = int(_seen.get(id, 0)) + 1
		var at := _minutes()
		if room().room_id == where and not await travel("oq_kettle"):      # these scenes wait for him to come in
			await _calm()
		if not await travel(where):
			await _calm()
			if story.due(where) == id and not await travel(where):
				print("NOTE he does not get to %s for %s: %s" % [where, id, _state()])
				continue
		var from := Engine.get_physics_frames()
		var other := false              # one scene a visit: with this one the stationmaster's mail may have come due, and that is first in the row
		var heard: Array = []
		while story.due(where) == id and Engine.get_physics_frames() - from < 7200:
			var plays: bool = Story.busy or w.dialogue.active or (room() != null and room().cutscene)
			if other and not plays:
				break
			other = other or plays
			if w.dialogue.active and not w.dialogue.lines.is_empty() and not str(w.dialogue.lines[0][-1]) in heard:
				heard.append(str(w.dialogue.lines[0][-1]))
			if w.top_menu() != null:
				await _put_away(w.top_menu())
			elif After.job != null:
				await _whatever({"id": ""})
			elif room() != null and nico() != null and not room().cutscene and not Story.busy and not w.dialogue.active:
				if not enemies().is_empty():
					await brawl(button, func(): return w.top_menu() != null or enemies().is_empty(), 1200)
				elif not room().offers.is_empty():          # a telephone that rings: somebody has to pick it up
					await press_at(str(room().offers[0].id))
			await frames(3)
		var done: bool = story.due(where) != id or other
		check(done, "whole: the scene %s is played when he comes to %s (%s)" % [id, where, _state()])
		check(await _calm(), "whole: %s lets him go again (%s)" % [id, _state()])
		print("NOTE %6.1f min  %-14s scene in %s, %.1f min%s" % [_minutes(), id, where, _minutes() - at, "" if story.due(where) != id else ", still due, and this was said: %s" % [heard]])
		return true
	return false

## One of the dark lamps he knows a way to, those first that he has tried least.
func _next_lamp() -> Dictionary:
	var best: Array = []
	var least := env("TRIES", 3)
	for l in After.lamps.list():
		if After.lamps.burns(l.id) or not After.lamps.way(l).has("do") or (OS.get_environment("PLACE") != "" and str(l.place) != OS.get_environment("PLACE")):
			continue
		if OS.get_environment("LAMP") != "" and str(l.id) != OS.get_environment("LAMP"):
			continue
		if str(l.id).begins_with("bt_") and not After.parts.bigtop.open_no(int(str(l.id).substr(3, 1))):      # that poster is still rolled up
			continue
		if OS.get_environment("UNTIL") == "" and not str(l.id).substr(0, 3) in ["nc_", "bt_"]:      # the usual run is short: calls and the tent
			continue
		var n := int(_tries.get(l.id, 0))
		if n < least:
			least = n
			best = []
		if n == least and n < env("TRIES", 3):
			best.append(l)
	return best[randi() % best.size()] if not best.is_empty() else {}

## The lamp's way has brought him somewhere, or straight into something: he plays it, whatever it is, until nothing happens any more.
func _whatever(l: Dictionary, limit: int = 90000) -> void:
	var from := Engine.get_physics_frames()
	var still := 0
	var looked := 6 if l.id == "" else 0         # nothing in particular has brought him here
	var ended := false
	var told := 1
	while Engine.get_physics_frames() - from < limit:
		if Engine.get_physics_frames() - from > told * 14400:           # four minutes for one lamp: what is he doing?
			told += 1
			print("NOTE stand: %s" % _stand())
			print("NOTE %6.1f min  still after %s: %s, foes %s, at work %s" % [_minutes(), l.id, _state(), enemies().map(func(e): return [e.enemy_id, e.position.round(), e.state]) if room() != null else [],
				[c.state, c.row.get("id", "") if c.row is Dictionary else "", c.clock] if After.job == c else (After.job.book() if After.job != null and After.job.has_method("book") else {})])
		var m: Control = w.top_menu()
		var j: Node = After.job
		if m is ResultSheet:
			_sheets += 1
			ended = true
			if str(l.id).begins_with("nc_"):
				print("NOTE %6.1f min  %-14s the sheet says: %s" % [_minutes(), l.id, str(m.data.get("title", m.data.keys())).left(80)])
			await press_sheet("go" if l.id != "" and randf() < 0.35 and not After.lamps.burns(l.id) else "stay")
		elif m is LineCards:
			await _tube(m, str(l.id))
		elif m is BtBoard:
			await _poster(m, 0 if ended else (clampi(int(str(l.id).substr(3, 1)), 1, 8) if str(l.id).begins_with("bt_") else After.parts.bigtop.due_no()))
		elif m is LineBoard:
			if ended:
				m._choose(false)
			else:
				await _begins(m, str(l.id))
		elif m is CardBoard:
			var open: Array = m.data.cards.filter(func(x): return x.get("open", true)).map(func(x): return str(x.id))
			if ended or open.is_empty():
				await menus_away()
			else:
				var card := str("line3" if "line3" in open else open[0] if randf() < 0.8 else open[randi() % open.size()])
				_other_card = _other_card or card != str(open[0])
				print("NOTE %6.1f min  %-14s he takes %s of %s, heat %d" % [_minutes(), l.id, card, open, c.board.heat_for(card) if card != "line3" else 0])
				await pick_card(m, card)
		elif m != null:
			await _put_away(m)
		elif room() == null or nico() == null or w.transitioning or w.dialogue.active or room().cutscene or Story.busy:
			steer(Vector2.ZERO)
			still = 0
		elif j == c:
			if c.state in ["call", "way"] and c.kind != null:
				await _play(24000)
			elif Engine.get_physics_frames() % 40 < 3:
				await tap(button, 2)
			still = 0
		elif j == After.parts.bigtop:
			if j.ring != null and j.state == "bout" and ended and Engine.get_physics_frames() - from > 28800:      # the open ring goes on for up to 35 rounds: after eight minutes he has seen enough
				print("NOTE %6.1f min  he leaves the open ring in round %s" % [_minutes(), j.ring.at])
				j.give_up()
				await frames(60)
			if j.no >= 1 and j.no <= 8:
				var piece := Engine.get_physics_frames()
				while Engine.get_physics_frames() - piece < 600 and After.job == j and w.top_menu() == null and not Story.busy:
					await tent_step(str(l.id))
				hands_off()
			else:
				await brawl(button, func(): return w.top_menu() != null or After.job != j or Story.busy, 1200)
			still = 0
		elif j == After.parts.line:
			var any := randi() % 3
			still = 0
			if (j.lingers() or enemies().is_empty()) and w.top_menu() == null and await offers_here():                # what waits on the platform, before he goes to the tube
				continue
			if await at_the_clock(j.stop):
				continue
			var some := func() -> bool: return room() != null and ((j.lingers() and room().offers.any(func(o): return int(tried.get("%s:%s" % [room().room_id, o.id], 0)) < 2)) \
				or (enemies().is_empty() and _free() and room().offers.any(func(o): return not str(o.id).begins_with("door:") and int(tried.get("%s:%s:%d:%d" % [room().room_id, o.id, int(j.ever().get("services", 0)), int(j.book().get("stop", 0))], 0)) < 1)))
			var clock := func() -> bool: return j.stop != null and j.stop.get("rows") != null and j.stop.rows.any(func(r): return r.state in ["man", "doing"] and r.man is Enemy)
			wants_door = func(ids): return door_for(str(l.id), ids) if door_for(str(l.id), ids) >= 0 else any
			await ride_on(button, func(): return w.top_menu() is ResultSheet or w.top_menu() is LineCards or After.job != j or some.call() or clock.call(), 6000)
			wants_door = Callable()
		elif j != null:
			still = 0
			if j == After.parts.opening and room() != null and nico() != null:       # the hour with Miss Crane: from window to window
				if not room().offers.is_empty():
					await tap(button, 2)
				elif room().get("couple") != null and is_instance_valid(room().couple):
					var to: float = j._nearest(room().couple.position.x)
					steer(Vector2(signf(to - room().couple.position.x) if absf(to - room().couple.position.x) > 4.0 else 0.0, 0))
					await frames(6)
					steer(Vector2.ZERO)
		else:
			still += 1
			if still == 60 and not ended and looked < 6:
				await _look_round(looked, str(l.id))
				looked += 1
				still = 0 if looked < 6 else still
			if still > 240 or (ended and still > 60):
				break
		await frames(3)
	steer(Vector2.ZERO)

## The posters: with the arrows to the evening, and its curtain up. 0 = he goes back.
func _poster(m: BtBoard, no: int) -> void:
	m._born = -9999
	if no == 0:
		await menus_away()
		return
	if m.front == null:
		await pick(m.cards[no - 1])
	for i in 9:
		if m.at != no:
			await key("ui_right" if m.at < no else "ui_left")
	await frames(4)
	await key("ui_accept")
	await frames(4)
	if is_instance_valid(m) and w.top_menu() == m:
		check(false, "whole: the poster of evening %d answers (at %d, focus %s)" % [no, m.at, get_viewport().gui_get_focus_owner()])
		await menus_away()

## The board in the landing: where he starts, how hot.
func _begins(m: LineBoard, id: String) -> void:
	m._born = -9999
	var from: String = "landing" if id == "sx_through" or randf() < 0.4 else str(After.parts.line.last_from())
	if id.begins_with("ah_letter_") and GameState.check("sx_canal_open & !ah:canal"):       # the mail car is one station past Salt Street
		from = "sx_salt"
	for g in m.glasses:
		if g.id == from and m.at != from:
			await pick(g)
	if m.at != from:
		note_once("the board of the line does not take %s, he starts from %s" % [from, m.at])
	if w.top_menu() == m:
		await pick(m.start)
	if is_instance_valid(m) and w.top_menu() == m:
		check(false, "whole: the board of the line answers")
		await menus_away()

## At the tube: with an empty bag he rides on, a full one he sends up half of the time, and somebody who is nearly down goes home. For one
## lamp nothing may go up on the way.
func _tube(m: LineCards, id: String = "") -> void:
	var cards: Array = m.data.cards.map(func(x): return str(x.id))
	var long: bool = not id in ["sx_depth6", "sx_through"] and int(After.parts.line.book().get("sec", 0)) >= 9      # enough for one evening
	var word := "home" if long or not "ride" in cards or nico().hp < GameState.max_hp() * 0.35 else ("send" if "send" in cards and id != "sx_through" and (id == "sx_depth6" or randf() < 0.5) else "ride")
	await pick_card(m, word)
	await frames(6)

## He is where the way has led him, and nothing has begun by itself: the board of this place, whoever stands near, whatever can be used.
func _look_round(turn: int, id: String = "") -> void:
	var here: String = room().room_id
	if here == "bw_bigtop":
		await press_at("bt_board")
	elif here == "sx_landing" and id == "sx_late15" and GameState.has_flag("sx_day"):       # it is Arthur whom he has to ask: up on the pier and down his stairs
		if await travel("sx_sea") and await until(func(): return _free(), 600):
			await press_at("arthur")
	elif here == "sx_sea" and id == "sx_late15":
		await alone()
		await up_to("arthur")
	elif here == "sx_landing":
		await press_at("sx_board")
	else:
		var near: Array = room().npcs.filter(func(n): return is_instance_valid(n) and n.talkable and After.wants("talk_" + n.npc_id)).map(func(n): return [n.npc_id, n.position.x]) \
			+ room().props.filter(func(p): return p.talk != "" and p.can_use() and After.wants("use_" + p.talk)).map(func(p): return [p.talk, p.position.x])
		near = near.filter(func(n): return absf(n[1] - nico().position.x) < 320.0)
		near.sort_custom(func(a, b): return absf(a[1] - nico().position.x) < absf(b[1] - nico().position.x))
		if turn < near.size():
			await press_at(str(near[turn][0]))

# ---------------------------------------------------------------- any button at any time
## Nobody plays like this, and nothing may break by it: directions, blows, ACTION, PAUSE, BACK and the arrows in no order at all, in the middle of
## fights and scenes and in every menu; every third time with fingers that land anywhere on the glass. Again and again he is put before another
## beginning: a call, an evening, a service, a door. He may never be left where no button does anything. When his time is up, whatever still
## runs is played to its end, given up as in the pause menu, or the game is closed there and loaded again; and then the street has to be as it was.
##   MINUTES=4 (of the game)   SEED=1   SAVE=finished_all|finished   KIND=call|tent|line|walk,.. (only these)   HANDS=pad|touch   GOD=0
var _dice := RandomNumberGenerator.new()

func _monkey() -> void:
	var file: String = OS.get_environment("SAVE") if OS.get_environment("SAVE") != "" else "finished_all"
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/saves_1_8_0/save_%s.json" % file))
	if w and is_instance_valid(w):
		w.queue_free()
		await frames(2)
	GameState.reset_new_game()
	GameState.from_dict(d.data)
	for f in ["act4_welcomed", "lamp_list", "calls_told", "bt_open", "bt_met", "sx_lift", "sx_hatch"]:
		GameState.set_flag(f)
	Story.busy = false
	await _world()
	_dice.seed = env("SEED", 1)
	seed(env("SEED", 1))
	god = env("GOD", 0) == 1
	auto_dialogue = false
	c = After.parts.calls
	_from = Engine.get_physics_frames()
	var kinds := Array((OS.get_environment("KIND") if OS.get_environment("KIND") != "" else "call,call,tent,tent,line,line,walk,walk").split(","))
	var rows: Array = []
	for table in ["calls", "hats", "odd"]:
		rows.append_array(c.own().get(table, []).map(func(r): return str(r.id)))
	var dark: Array = After.lamps.list().filter(func(l): return not After.lamps.burns(l.id)).map(func(l): return str(l.id))
	var n := 0
	while _minutes() < env("MINUTES", 4):
		n += 1
		var kind: String = str(kinds[_dice.randi() % kinds.size()])
		var fingers: bool = OS.get_environment("HANDS") == "touch" or (OS.get_environment("HANDS") == "" and _dice.randf() < 0.33)
		_hands("touch" if fingers else "keyboard")
		for i in _dice.randi() % 4:                 # the evenings go by: a few lamps more, and other scenes are due
			if not dark.is_empty():
				GameState.after.lamps[dark.pop_at(_dice.randi() % dark.size())] = After.lamps.count() + 1
		GameState.level = mini(30, GameState.level + _dice.randi() % 2)
		GameState.hp = GameState.max_hp()
		var what := kind
		match kind:
			"call":
				what = rows[_dice.randi() % rows.size()]
				c.take(what, _dice.randi() % 11, true)
			"tent":
				await w.change_room("bw_bigtop", "x:640")
				var no := 1 + _dice.randi() % 9
				what = "evening %d" % no
				if no > 8:
					After.parts.bigtop.open_ring(1)
				else:
					After.parts.bigtop.raise(no, _dice.randi() % 3, _dice.randf() < 0.3)
			"line":
				await w.change_room("sx_landing", "x:440")
				var stations: Array = ["landing"] + ["salt", "canal", "kettle"].slice(0, _dice.randi() % 4)
				what = "line from " + str(stations[-1])
				After.parts.line.begin(str(stations[-1]), _dice.randi() % 6)
			"walk":
				var open: Array = Content.rooms.keys().filter(func(id): return not (Content.room(id).get("doors", []).is_empty() and Content.room(id).get("exits", {}).is_empty()))
				what = str(open[_dice.randi() % open.size()])          # (the moving train has no way out: only a scene goes there)
				await w.change_room(what, "x:%d" % _dice.randi_range(60, int(Content.room(what).width) - 60))
		var fine: bool = await _fumble(_dice.randi_range(900, 7200), fingers)
		hands_off()
		if not check2(fine, "monkey: %d (%s, %s): nothing he did changed anything for a minute and a half: %s | %s" % [n, what, "fingers" if fingers else "pad", _state(), _stand()]):
			break
		var way := _dice.randi() % 3
		auto_dialogue = true
		if way == 0 and After.job != null and w.can_open_menu() and After.job.quit_word() != "":
			After.job.give_up()
		elif way == 1 and not w.defeated:
			await close_and_load()
			c = After.parts.calls
			_hands("touch" if fingers else "keyboard")
		var calm: bool = await _calm()
		check(calm, "monkey: %d (%s, %s, then %s): he has his hands free again: %s | %s" % [n, what, "fingers" if fingers else "pad", ["given up", "closed", "played on"][way], _state(), _stand()])
		if not calm:
			break
		tidy("monkey: %d (%s, %s, then %s)" % [n, what, "fingers" if fingers else "pad", ["given up", "closed", "played on"][way]])
		print("NOTE %6.1f min  monkey %d: %s, %s, then %s" % [_minutes(), n, what, "fingers" if fingers else "pad", ["given up", "closed", "played on"][way]])
		auto_dialogue = false
		if not is_instance_valid(w) or room() == null:
			break
	auto_dialogue = true
	_hands("keyboard")
	print("NOTE monkey: %d beginnings, %d lamps, level %d, %s" % [n, After.lamps.count(), GameState.level, _weight()])

## On the glass or at the keys: the deck with the pad and the five buttons comes and goes with it.
func _hands(kind: String) -> void:
	Settings.touch_controls = "on" if kind == "touch" else "auto"
	InputPrompts.kind = kind
	InputPrompts.set_process_input(kind != "touch")          # (what the test sends as an action would count as a pad)
	w.touch._refresh_active()

## Everything that moves when somebody presses something. As long as it changes, the game answers.
func _sign() -> String:
	var m: Control = w.top_menu()
	var f := get_viewport().gui_get_focus_owner()
	return str([room().room_id if room() != null else "", nico().position.round() if nico() != null else Vector2.ZERO, nico().state if nico() != null else "",
		w.dialogue.idx if w.dialogue.active else -1, m.get_instance_id() if m != null else 0, f.get_instance_id() if f != null else 0,
		str(After.job.get("state")) if After.job != null else "", SceneFlow.is_black(), room() != null and room().cutscene])

## So many ticks of anything. False = for ninety seconds nothing has changed any more.
func _fumble(ticks: int, fingers: bool) -> bool:
	var end := Engine.get_physics_frames() + ticks
	var last := ""
	var since := Engine.get_physics_frames()
	while Engine.get_physics_frames() < end or (Engine.get_physics_frames() - since > 600 and Engine.get_physics_frames() - since < 5400):
		if not is_instance_valid(w):
			return false
		var now := _sign()
		if now != last:
			last = now
			since = Engine.get_physics_frames()
		elif Engine.get_physics_frames() - since >= 5400:
			if not await _looks(now):
				return false
			since = Engine.get_physics_frames()
		var m: Control = w.top_menu()
		if m is ConfirmMenu or m is SlotMenu or m is SettingsMenu:       # not out of the game, and nobody else's saves
			await key("ui_cancel")
			await _wait(4)
		elif m is DefeatMenu:
			await _put_away(m)
			await _wait(4)
		elif fingers and m != null and _dice.randf() < 0.25:
			await _touch_a_button(m)
		elif fingers:
			await _poke()
		elif m != null:
			var r := _dice.randf()
			await key(["ui_up", "ui_down", "ui_left", "ui_right"][_dice.randi() % 4] if r < 0.55 else ("ui_accept" if r < 0.85 else ("ui_cancel" if r < 0.96 else "pause")))
			await _wait(_dice.randi_range(1, 10))
		else:
			await _press()
	return true

## What can be pressed in a menu, with its middle: all but the ways out of the game.
func _buttons(m: Control) -> Array:
	var out: Array = []
	for b in m.find_children("*", "BaseButton", true, false):
		var words := str(b.get("text"))
		if b.is_visible_in_tree() and not b.disabled and not ["Quit", "New Game", "Load"].any(func(x): return x in words):
			var at: Vector2 = b.get_global_rect().get_center()
			if get_tree().root.get_visible_rect().has_point(at):
				out.append(at)
	return out

func _touch_a_button(m: Control) -> void:
	var all := _buttons(m)
	if not all.is_empty():
		await _touch_here(all[_dice.randi() % all.size()])

func _touch_here(at: Vector2) -> void:
	_glass(0, at, true)
	await _wait(5)
	_glass(0, at, false)
	await _wait(12)

## Bad luck or the end? Somebody who looks tries every button there is, one after the other, then PAUSE, then ACTION.
func _looks(was: String) -> bool:
	hands_off()
	await _wait(20)
	var m: Control = w.top_menu()
	print("NOTE monkey: nothing moves, he looks: %s, %d buttons" % [_state(), _buttons(m).size() if m != null else 0])
	if m != null:
		for at in _buttons(m):
			await _touch_here(at)
			if not is_instance_valid(m) or _sign() != was:
				return true
	for b in ["pause", "ui_cancel", "interact"]:
		await key(b)
		await _wait(20)
		if _sign() != was:
			return true
	return false

func _wait(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		if god and is_instance_valid(w) and nico() != null:
			nico().hp = nico().max_hp

## One hand on the stick, the other anywhere.
func _press() -> void:
	var r := _dice.randf()
	if r < 0.4:
		steer(Vector2(_dice.randi_range(-1, 1), _dice.randi_range(-1, 1)))
		act("run", _dice.randf() < 0.3)
	var b: String = ["punch", "kick", "jump", "interact", "guard"][_dice.randi() % 5]
	var x := _dice.randf()
	if x < 0.02:
		b = "pause"
	elif x < 0.03:
		b = "status"
	elif x < 0.09:
		b = "ui_cancel"
	elif x < 0.2:
		b = "ui_accept"
	if b in ["pause", "status"]:
		await key(b)
	else:
		act(b, true)
		await _wait(_dice.randi_range(1, 30 if b == "guard" else 6))
		act(b, false)
	await _wait(_dice.randi_range(1, 14))

## A finger or two, most of the time where thumbs are.
func _poke() -> void:
	var size: Vector2 = get_tree().root.get_visible_rect().size
	for i in 1 + _dice.randi() % 2:
		var at := Vector2(_dice.randf() * size.x, _dice.randf() * size.y)
		if _dice.randf() < 0.6:
			at = Vector2(_dice.randf_range(10, 170) if i == 0 else _dice.randf_range(size.x - 190.0, size.x - 6.0), _dice.randf_range(size.y - 150.0, size.y - 6.0))
		_glass(i, at, true)
		await _wait(_dice.randi_range(1, 8))
		if _dice.randf() < 0.4:
			for k in _dice.randi_range(2, 20):
				var by := Vector2(_dice.randf_range(-9, 9), _dice.randf_range(-9, 9))
				at += by
				var ev := InputEventScreenDrag.new()
				ev.index = i
				ev.position = get_tree().root.get_final_transform() * at
				ev.relative = by
				Input.parse_input_event(ev)
				await _wait(1)
		_glass(i, at, false)
	await _wait(_dice.randi_range(1, 10))

func _glass(i: int, at: Vector2, down: bool) -> void:
	var ev := InputEventScreenTouch.new()
	ev.index = i
	ev.position = get_tree().root.get_final_transform() * at
	ev.pressed = down
	Input.parse_input_event(ev)
