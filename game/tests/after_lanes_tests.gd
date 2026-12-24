extends "res://tests/after_base.gd"
## Four kinds of calls: THE LIGHTS ARE OUT, SEE ME HOME, THIS SIDE UP, PUT THAT BACK (scripts/after/call_dark.gd, call_walk.gd, call_carry.gd,
## call_haul.gd). Every one is played with one button by a small player who knows nothing: he walks on, and strikes whoever is near.
## TIMES prints how long that took.

const PARTS := ["dark", "darkkick", "darkhot", "darkidle", "candle", "walk", "walkkick", "walkhot", "walkidle", "traits", "traits2", "carry", "carrykick", "carryhot", "carryidle", "things", "things2",
	"haul", "haulkick", "haulhot", "haulidle", "pieces", "falls", "hangs", "alldark", "allwalk", "allwalk2", "allcarry", "allcarry2", "allhaul", "swans", "rest", "rest2", "warm", "warm2", "waits", "lies", "corner", "beside"]

var _over = null
var _hurt := 0
var _stuck := 0
var _was := Vector2.ZERO

func _begin(id: String, heat: int, mortal: bool = false, met: int = 0) -> CallKind:
	await evening("oq_kettle", "x:900", {"level": 18, "lamps": 14})
	var c: Node = After.parts.calls
	if not c.ended.is_connected(_ended):
		c.ended.connect(_ended)
	_over = null
	c._map("met")["dark"] = met
	c._map("met")["walk"] = met
	c._map("met")["carry"] = met
	god = not mortal
	var k: CallKind = await ring(id, heat)
	check(k != null, "%s: it begins" % id)
	return k

func _ended(won: bool) -> void:
	_over = won

func _done() -> bool:
	return After.parts.calls.state == "over" or _over != null

## The rest of a call: the sheet, STAY HERE, and a clean street.
func _finish(what: String, won: Variant = true) -> void:
	steer(Vector2.ZERO)
	await press_sheet("stay")
	check(await until(func(): return After.job == null and not w.transitioning, 900), what + ": he stays")
	if won != null:
		check(_over == won, what + ": %s" % ("won" if won else "lost"))
	await frames(60)
	check(room().npcs.all(func(q): return not q.npc_id in ["walker", "house"]), what + ": nobody of the call is left")
	tidy(what)

## A player with one button. He goes to whoever is near, otherwise on: to the box that hums, along the street, to what he has dropped.
func _play(button: String, k: CallKind, limit: int = 16000) -> int:
	var c: Node = After.parts.calls
	var t := 0
	while t < limit and not _done():
		var p := nico()
		if p == null or room() == null or c.state != "call" or c.kind != k:
			steer(Vector2.ZERO)
			await frames(4)
			t += 4
			continue
		if not p.has_meta("felt"):
			p.set_meta("felt", true)
			p.damaged.connect(func(_a, n): _hurt += n)
		var kind := str(k.row.kind)
		var reach: float = {"dark": 150.0, "walk": 190.0, "carry": 150.0, "haul": 2000.0}.get(kind, 2000.0)
		var near: Enemy = null
		for e in k.standing():
			if absf(e.position.x - p.position.x) < reach and (near == null or e.position.distance_to(p.position) < near.position.distance_to(p.position)):
				near = e
		var goal := Vector2.INF
		var strike := false
		if near != null:
			goal = near.position
			strike = true
		elif kind == "dark":
			var b: Dictionary = k._nearest_box(p.position.x, func(q): return not q.on)
			if not b.is_empty():
				goal = b.at + Vector2(0, 24)
				strike = true
			else:
				for e in k.standing():
					goal = e.position
		elif kind == "carry" and not k.arm.held and is_instance_valid(k.arm.thing):
			goal = k.arm.thing.position
		elif kind in ["walk", "carry"]:
			goal = Vector2(k.to_x(), 280.0)
			if kind == "walk":                # beside whoever he brings home, not at the end of the street without him
				goal.x = clampf(goal.x, k.who.position.x - 60.0, k.who.position.x + 60.0)
		if goal == Vector2.INF:
			steer(Vector2.ZERO)
			await frames(6)
			t += 6
			continue
		var d := goal - p.position
		if strike and absf(d.x) < 30.0 and absf(d.y) < (26.0 if near == null else 9.0):
			steer(Vector2.ZERO if signf(d.x) == float(p.facing) or absf(d.x) < 4.0 else Vector2(signf(d.x), 0))
			await tap(button, 2)
			t += 4
		else:
			_stuck = _stuck + 1 if p.position.distance_to(_was) < 0.4 else 0
			_was = p.position
			if _stuck > 20:                  # a crate: round it
				steer(Vector2(signf(d.x), 1.0 if p.position.y < 285.0 else -1.0))
				await frames(24)
				t += 24
				_stuck = 0
				continue
			steer(Vector2(0.0 if absf(d.x) < (22.0 if strike else 5.0) else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
			await frames(2)
			t += 2
	steer(Vector2.ZERO)
	return t

func _run(id: String, heat: int, button: String, mortal: bool = false, met: int = 0) -> void:
	var k := await _begin(id, heat, mortal or heat == 0, met)
	if k == null:
		return
	var long: int = After.parts.calls.long
	_hurt = 0
	var t: int = await _play(button, k)
	var left: int = After.parts.calls.clock
	print("NOTE TIMES %s heat %d %s form %s: %d s, record %d of %d s left, care %s, hurt %d of %d, state %s" % [id, heat, button, k.form() if is_instance_valid(k) else "?", t / 60, left / 60, long / 60,
		k.care() if is_instance_valid(k) else "?", _hurt, GameState.max_hp(), After.parts.calls.state])
	if not _done() and is_instance_valid(k) and nico() != null:
		print("NOTE where: he %s, %s, foes %s" % [nico().position, k.counter(), k.standing().map(func(e): return [e.position, e.state, e.hold, e.seek_spot, e.token])])
		if k.get("who") != null:
			print("NOTE walker %s leg %d to %d, back %d busy %d told %s doing %s" % [k.who.position, k.leg, k.to_x(), k._back, k._busy, k._told, k._doing])
	check(_done(), "%s %s: it has an end" % [id, button])
	await _finish("%s %s" % [id, button], true if heat < 6 else null)

# ---------------------------------------------------------------- won with one button
func _dark() -> void:
	await _run("nc_ul_bulbs", 0, "punch")

func _darkkick() -> void:
	await _run("nc_fr_pumps", 0, "kick")

func _darkhot() -> void:
	await _run("nc_nm_sign", 10, "punch", false, 2)

func _walk() -> void:
	await _run("nc_oq_sleep", 0, "punch")

func _walkkick() -> void:
	await _run("nc_cm_ring", 0, "kick")

func _walkhot() -> void:
	await _run("nc_nm_corpse", 10, "punch", false, 2)

func _carry() -> void:
	await _run("nc_cm_clock", 0, "punch")

func _carrykick() -> void:
	await _run("nc_oq_cake", 0, "kick")

func _carryhot() -> void:
	await _run("nc_ul_tomato", 10, "punch", false, 2)

func _haul() -> void:
	await _run("nc_cm_stall", 0, "punch")

func _haulkick() -> void:
	await _run("nc_bw_ducks", 0, "kick")

func _haulhot() -> void:
	await _run("nc_ul_tub", 10, "punch")

# ---------------------------------------------------------------- all the others, one after the other
func _alldark() -> void:
	for id in ["nc_cm_boats", "nc_iy_board", "nc_bw_taffy"]:
		await _run(id, 0, "punch", false, 2)

func _allwalk() -> void:
	for id in ["nc_ul_inspector", "nc_fr_relief"]:
		await _run(id, 0, "punch")

func _allwalk2() -> void:
	for id in ["nc_bw_ed", "nc_up_odette"]:
		await _run(id, 0, "kick")

func _allcarry() -> void:
	for id in ["nc_iy_ship", "nc_nm_plates"]:
		await _run(id, 0, "punch")

func _allcarry2() -> void:
	for id in ["nc_bw_lobster", "nc_up_swan"]:
		await _run(id, 0, "kick")

func _allhaul() -> void:
	for id in ["nc_nm_sparky", "nc_up_chairs"]:
		await _run(id, 0, "kick")

# ---------------------------------------------------------------- whoever stands still
func _idle(id: String, limit: int) -> void:
	var k := await _begin(id, 0, true)
	var t := 0
	while t < limit and not _done():
		await frames(10)
		t += 10
	print("NOTE TIMES %s: standing still ends after %d s" % [id, t / 60])
	check(_done(), id + ": standing still comes to an end")
	await _finish(id + " idle", false)

func _darkidle() -> void:
	await _idle("nc_ul_bulbs", 20000)

func _walkidle() -> void:
	await _idle("nc_cm_ring", 10000)

func _carryidle() -> void:
	await _idle("nc_oq_cake", 10000)

func _haulidle() -> void:
	await _idle("nc_cm_stall", 10000)

# ---------------------------------------------------------------- what every kind can do
func _candle() -> void:
	await evening("oq_kettle", "x:900", {"level": 18, "lamps": 14})
	var c: Node = After.parts.calls
	if not c.ended.is_connected(_ended):
		c.ended.connect(_ended)
	_over = null
	c.gift("candle", 1)
	var k: CallKind = await ring("nc_ul_bulbs")
	check(c.gift("candle") == 0 and is_equal_approx(k._lantern.r, 150.0), "candle: used up, and the light is wider")
	check(k.boxes.size() == 3 and enemies().size() == 6, "candle: three boxes, two men each")
	check(k.boxes[1].at.x - k.boxes[0].at.x >= 350.0 and k.boxes[2].at.x - k.boxes[1].at.x >= 350.0, "candle: far from each other")
	check(room().vis._dark_target < 0.35, "candle: the street is black (%.2f)" % room().vis._dark_target)
	await frames(60)
	await snap("dark_begin")
	var e: Enemy = k.standing(1)[1]
	put(e.position.x - 100.0, e.position.y)
	await frames(20)
	check(e.get_meta("blind"), "candle: at a hundred steps he sees nobody")
	put(e.position.x - 46.0, e.position.y)
	await until(func(): return not e.get_meta("blind"), 60)
	check(not e.get_meta("blind"), "candle: right before him he does")
	await snap("dark_men")
	kill_all()
	await frames(100)
	for i in 3:
		put(k.boxes[i].at.x + 8.0, 248.0)
		await frames(20)
		check(nico().context_short() == "SWITCH ON", "candle: the word is on the button (%s)" % nico().context_short())
		if i == 1:
			await snap("dark_box")
		await tap("interact")
		await frames(12)
		check(k.lit == i + 1, "candle: %d of them on" % k.lit)
		if i == 0:
			await frames(40)
			await snap("dark_one")
			k._off(k.boxes[0])
			check(k.lit == 0 and k.care()[1] == 0, "candle: out again, and the bell is gone")
			k.throw(k.boxes[0])
	check(await until(func():
		kill_all()
		for b in k.boxes if is_instance_valid(k) else []:
			k.throw(b)
		return _done(), 1200), "candle: won (%d standing, %d due)" % [k.standing().size(), k._due.size()])
	await snap("dark_won")
	await _finish("candle")

func _traits() -> void:
	var k := await _begin("nc_oq_sleep", 0)
	var x: float = k.who.position.x
	await frames(150)
	await snap("walk_way")
	await frames(30)
	check(absf(k.who.position.x - x) < 2.0 and k.nerves == 3, "sleep: he stands still at first")
	await snap("walk_sleep")
	await frames(120)
	check(k.who.position.x < x - 10.0, "sleep: then he walks")
	put(k.who.position.x + 40.0, 280.0)
	await frames(6)
	check(nico().context_short() == "WAIT HERE", "sleep: he can be told to wait")
	await tap("interact")
	x = k.who.position.x
	await frames(60)
	check(k.who.position.x < x - 20.0, "sleep: and does not")
	k._touch(k.standing()[0])
	check(k.nerves == 2 and k.care()[1] == 0, "sleep: a nerve")
	await _hang_up("sleep")
	k = await _begin("nc_cm_ring", 0)
	kill_all()
	check(k.pools.size() > 4, "ring: pools of light")
	check(Night.strings(room()) == null or Night.strings(room()).ground == 0.0, "ring: the strings are out")
	put(k.who.position.x + 30.0, 284.0)
	await frames(6)
	await tap("interact")
	x = k.who.position.x
	await frames(60)
	check(absf(k.who.position.x - x) < 3.0 and nico().context_short() == "COME ON", "ring: WAIT HERE holds him")
	await tap("interact")
	check(await until(func():
		kill_all()
		return k._back > 0, 2400), "ring: cold feet")
	await snap("walk_ring")
	await until(func(): return k._back == 0, 300)
	check(k._back == 0, "ring: he comes round by himself")
	await _hang_up("ring")

func _traits2() -> void:
	var k := await _begin("nc_nm_corpse", 0)
	var e: Enemy = k.standing(0)[0]
	k.who.position = Vector2(e.position.x - 50.0, 280)
	k.rouse(0)
	await frames(12)
	check(int(e.get_meta("flee", 0)) > 0, "corpse: he runs")
	await snap("walk_corpse")
	await _hang_up("corpse")
	k = await _begin("nc_bw_ed", 0)
	e = k.standing(0)[0]
	e.hold = false
	e.position = k.who.position + Vector2(30, 0)
	k._touch(e)
	await frames(8)
	check(e.state == "knockdown" and k.nerves == 4, "ed: he jumps, and they fall over")
	await snap("walk_ed")
	await _hang_up("ed")
	k = await _begin("nc_up_odette", 0)
	e = k.standing(0)[0]
	e.hold = false
	e.position = k.who.position + Vector2(34, 0)
	k._stands = 0
	k._swing = 1
	await frames(5)
	check(e.state == "knockdown" and k.who.scripted_anim == "swing", "odette: she can do that herself")
	await snap("walk_odette")
	await _hang_up("odette")
	k = await _begin("nc_fr_relief", 0)
	kill_all()
	k._stands = 0
	k.who.position.x = 410.0
	put(404.0, 290.0)
	await frames(30)
	check(nico().context_short() == "ARM", "gaps: ARM (%s)" % nico().context_short())
	await snap("walk_gap")
	await tap("interact")
	for i in 20:
		put(k.who.position.x + 10.0, 290.0)
		await frames(12)
	check(await until(func(): return k._next == 1, 200), "gaps: over the first one")
	await _hang_up("gaps")

func _hang_up(what: String) -> void:
	After.parts.calls.give_up()
	check(await until(func(): return After.job == null and not w.transitioning, 600), what + ": he hangs up")
	await frames(60)
	tidy(what)

func _things() -> void:
	var k := await _begin("nc_oq_cake", 0)
	check(k.arm.held and nico().held == "carry_cake", "cake: in his arms")
	check(w.hud.timer_label.text == "CANDLES 75", "cake: seventy-five (%s)" % w.hud.timer_label.text)
	await frames(170)
	await snap("carry_cake")
	for i in 3:
		k._last = -99
		k._hit(null, "hit", false, {})
	check(k.cracks == 0 and k._wobble > 0, "cake: three blows and it wobbles")
	k._last = -99
	k._hit(null, "hit", false, {})
	await frames(4)
	check(k.cracks == 1 and w.hud.timer_label.text == "CANDLES 50", "cake: a fourth one costs candles")
	check(nico().context_short() == "SET DOWN", "cake: the word")
	await tap("interact")
	await frames(6)
	check(not k.arm.held and nico().held == "" and is_instance_valid(k.arm.thing), "cake: it stands there")
	await frames(20)
	check(nico().context_short() == "PICK UP", "cake: the word (%s)" % nico().context_short())
	await tap("interact")
	await frames(4)
	check(k.arm.held, "cake: up again")
	put(1270.0, 250.0)
	await frames(4)
	await tap("interact")
	await frames(4)
	check(k._on_shelf and k.counter()[1] != "", "cake: on the bench")
	await snap("carry_shelf")
	nico().facing = 1
	put(1262.0, 246.0)
	await tap("punch")
	await frames(12)
	check(k.arm.held, "cake: PUNCH takes it up as well")
	nico().receive_hit(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 3.0, 1)
	await frames(4)
	check(not k.arm.held and is_instance_valid(k.arm.thing) and room().pickups.all(func(q): return q.weapon_id != "carry_cake"), "cake: he falls, it stands on the ground")
	k._safe = 0
	k.crack()
	k._safe = 0
	k.crack()
	check(await until(func(): return _done(), 300), "cake: three, and it is over")
	await _finish("cake", false)

func _things2() -> void:
	var k := await _begin("nc_iy_ship", 0)
	k.rouse(0)
	var e: Enemy = k.standing(0)[0]
	await frames(3)
	e.position = nico().position + Vector2(-50, 0)
	await frames(4)
	check(e.hold and int(e.get_meta("saw")) > 0, "ship: he stands and wonders")
	await snap("carry_ship")
	check(await until(func(): return not e.hold, 200), "ship: but not forever")
	await _hang_up("ship")
	k = await _begin("nc_bw_lobster", 0)
	k.rouse(0)
	e = k.standing(0)[0]
	await frames(3)
	nico().facing = -1
	e.position = nico().position + Vector2(-20, 0)
	var hp := e.hp
	await frames(6)
	check(e.hp < hp, "lobster: snap")
	await _hang_up("lobster")
	k = await _begin("nc_up_swan", 0)
	k._t = int(k.n_list("melts")[0]) - 2
	await frames(6)
	check(k.cracks == 1 and k.counter()[0] == "GOOSE", "swan: a goose (%s)" % [k.counter()])
	await _hang_up("swan")

func _pieces() -> void:
	var k := await _begin("nc_cm_stall", 0)
	check(k._of("arms").size() == 1, "pieces: they are at it already")
	check(k.jobs.size() == 2 and k.standing().size() == 3, "pieces: two at work, one stands guard (%d)" % k.standing().size())
	await snap("haul_begin")
	check(await until(func(): return k._of("arms").any(func(q): return q.big), 2400), "pieces: the counter comes out, with two of them")
	var p = k._of("arms").filter(func(q): return q.big)[0]
	check(p.big and p.who.size() == 2, "pieces: both ends")
	await frames(240)
	await snap("haul_big")
	p.who[0].e.take_damage_and_react(nico(), {"hitstun": 10, "kb": 30}, 4.0, 1, true)
	await until(func(): return p.state == "ground", 60)
	check(p.state == "ground", "pieces: one blow, and it lies there")
	await snap("haul_drop")
	put(p.thing.position.x + 20.0, p.thing.position.y)
	nico().facing = -1
	var x: float = p.thing.position.x
	await tap("kick")
	await frames(40)
	check(p.state == "shop" or p.thing.position.x < x - 30.0, "pieces: KICK sends it home")
	for q in k.pieces:
		if q.state == "ground" and k._arm == null:
			k._nico_takes(q)
	if k._arm != null:
		check(nico().held == "carry_piece", "pieces: in his arms")
		await snap("haul_arms")
		put(324.0, 260.0)
		check(await until(func(): return k._arm == null and nico().held == "", 60), "pieces: and home")
	while k._of("van").size() < 4:
		var q = k._of("shop")[0]
		k._make(q, k._tail)
		k._in(q)
	check(k._leave > 0 and k.counter()[0].begins_with("THE VAN LEAVES"), "pieces: four, and the engine runs")
	put(k.van.position.x - 20.0, 262.0)
	await frames(4)
	await snap("haul_leaves")
	for i in 4:
		k._bang()
	check(k._leave < 0 and k._of("ground").size() >= 1, "pieces: four blows, and one slides out")
	await _hang_up("pieces")

# ---------------------------------------------------------------- knocked out in the middle
func _falls() -> void:
	for id in ["nc_cm_boats", "nc_bw_ed", "nc_nm_plates", "nc_up_chairs"]:
		var k := await _begin(id, 1)
		check(k != null, id)
		await frames(240)
		floor_him()
		check(await until(func(): return w.top_menu() is ResultSheet, 900), id + ": the line went dead")
		await _finish(id + " down", false)

func _hangs() -> void:
	for id in ["nc_iy_board", "nc_ul_inspector", "nc_ul_tomato", "nc_nm_sparky"]:
		await _begin(id, 10, false, 2)
		await frames(300)
		await _hang_up(id)


## How long they take at heat 6 (nobody has to win there with one button and no skill).
func _warm() -> void:
	await _run("nc_ul_bulbs", 6, "punch", false, 1)
	await _run("nc_ul_inspector", 6, "punch", false, 1)

func _warm2() -> void:
	await _run("nc_oq_cake", 6, "punch", false, 1)
	await _run("nc_cm_stall", 6, "punch", false, 1)

func _swans() -> void:
	for b in ["punch", "kick"]:
		await _run("nc_up_swan", 0, b)

func _rest() -> void:
	await _run("nc_nm_corpse", 0, "punch")
	await _run("nc_ul_tomato", 0, "punch")

func _rest2() -> void:
	await _run("nc_ul_tub", 0, "punch")

## Told to wait, or left standing before the gap, and nobody comes back for him: he goes on by himself in the end.
func _waits() -> void:
	var k := await _begin("nc_cm_ring", 0)
	kill_all()
	await put(k.who.position.x + 30.0, 284.0)
	await frames(6)
	await tap("interact")
	check(k._told, "waits: WAIT HERE")
	await put(700.0, 284.0)
	var alone := func() -> bool:
		kill_all()
		return not k._told and k._doing == "COMING"
	check(await until(alone, 3600), "waits: the street is empty, and he comes by himself (%s)" % k._doing)
	await _hang_up("waits")
	k = await _begin("nc_fr_relief", 0)
	kill_all()
	k._stands = 0
	k.who.position.x = 410.0
	await put(404.0, 290.0)
	await frames(30)
	await tap("interact")
	await put(800.0, 290.0)
	await frames(30)
	check(k._doing == "BESIDE ME", "waits: he says what he waits for (%s)" % k._doing)
	check(await until(func(): return k._next == 1, 3600), "waits: and dares the gap alone")
	await _hang_up("waits gap")

## Mr. Somers walks on while Nico fights far behind him: he waits at the corner, and the call is not over the moment the last man falls.
func _corner() -> void:
	var k := await _begin("nc_oq_sleep", 0)
	kill_all()
	k.who.position.x = k.to_x() - k.dir() * 20.0
	await put(k.to_x() - k.dir() * 500.0, 284.0)
	var e: Enemy = k.put(k.one("B"), nico().position + Vector2(200, 0), {"group": 10})
	e.hp = 99999
	e.max_hp = 99999
	await frames(2100)
	check(After.parts.calls.state == "call", "corner: he waits at the corner while Nico fights")
	e.hp = 1
	kill_all()
	await frames(240)
	check(After.parts.calls.state == "call", "corner: the last one falls, and it goes on (%s)" % After.parts.calls.state)
	await _hang_up("corner")

## The lamp goes out, and he stands in the dark: the line at the top says what he waits for, and after a while he comes by himself.
func _beside() -> void:
	var k := await _begin("nc_cm_ring", 0, false, 2)
	check(k.form() == "B", "beside: the short cut")
	kill_all()
	k._stands = 0
	k._dark_from = k.who.position.x - 60.0
	k._dark_to = k.who.position.x + 200.0
	await put(k.who.position.x + 500.0, 284.0)
	await until(func(): return k._waits > 5, 300)
	check(k.counter()[1] == k.short("call walk beside me"), "beside: STAY CLOSE (%s)" % k.counter()[1])
	var x: float = k.who.position.x
	var alone := func() -> bool:
		kill_all()                       # two more come from behind: they are not what he waits for
		return k.who.position.x > x + 40.0
	check(await until(alone, 2400), "beside: and he goes on in the end")
	await _hang_up("beside")

## What lies about stays within reach and stays where it was put.
func _lies() -> void:
	var k := await _begin("nc_iy_ship", 0)
	await put(1424.0, 290.0)
	await frames(4)
	await tap("interact")
	await frames(4)
	for i in 3:
		var e: Enemy = k.standing()[0]
		e.position = k.arm.thing.position - Vector2(20, 0)
		k._safe = 0
		k.cracks = 0
		k.errand(e, "done", 0)
	check(k.arm.thing.position.x <= room().edge_east() - 11.0, "lies: kicked, and still in the street (%d)" % k.arm.thing.position.x)
	await _hang_up("lies")
	k = await _begin("nc_cm_stall", 0)
	for j in k.jobs.duplicate():
		k._drop(j)
	kill_all()
	await frames(120)
	var p = k._of("ground")[0]
	p.thing.position = Vector2(760, 270)
	k._kick(p)
	k._nico_takes(p)
	await frames(20)
	k._arm._by_hand()
	var x: float = p.thing.position.x
	await frames(60)
	check(p.state == "ground" and absf(p.thing.position.x - x) < 1.0, "lies: set down, it does not slide off (%s)" % p.state)
	await _hang_up("lies haul")
