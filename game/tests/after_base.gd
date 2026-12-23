extends "res://tests/act4_base.gd"
## What the test suites of the evenings after the story have in common (scripts/after, docs/AFTER_HOURS.md). A suite is a script with
## `extends "res://tests/after_base.gd"`, a const PARTS := ["name", ..] and one function `_name()` for each part, plus a .tscn with
## that script on its root. Run: godot --headless --fixed-fps 60 res://tests/after_unit_tests.tscn        ONLY=a,b runs these parts alone

## A finished game in room `id` at `spawn`. opts: those of start(), and `lamps` (how many burn: the first of the list), `lit` (their
## ids), `after` (put into GameState.after as it is), `list` (false = Eli has not found the list yet).
func evening(id: String, spawn: String, opts: Dictionary = {}) -> void:
	if OS.get_environment("SNAP") != "":
		RenderingServer.render_loop_enabled = false
	var o := opts.duplicate()
	o["level"] = int(opts.get("level", 18))
	await start(id, spawn, "epilogue", ["lamp_list"] if opts.get("list", true) else [], o)
	var all: Array = Content.after.lamps.lamps
	var lit: Array = opts.get("lit", all.slice(0, int(opts.get("lamps", 0))).map(func(l): return l.id))
	GameState.after["lamps"] = {}
	for i in lit.size():
		GameState.after.lamps[lit[i]] = i + 1
	for k in opts.get("after", {}):
		GameState.after[k] = opts.after[k]

## A photograph of this moment: <folder>/<n>.png, if SNAP=<folder> is set and the game has a window (xvfb-run, without --headless). In an
## ordinary run nothing happens, so the calls may stay in a test. Between the photographs nothing is drawn: such a run is about as
## quick as one without a window.
func snap(n: String) -> void:
	var to := OS.get_environment("SNAP")
	if to == "" or DisplayServer.get_name() == "headless":
		return
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [to, n])
	RenderingServer.render_loop_enabled = false

## Swings, kicks or whatever `button` does until `cond` holds; Nico goes to the nearest of them by himself. For fights that a test has
## to win with one button.
func brawl(button: String, cond: Callable, max_frames: int = 7200) -> bool:
	var t := 0
	while t < max_frames and not cond.call():
		var p := nico()
		if p == null or room() == null:
			await frames(4)
			t += 4
			continue
		var near: Enemy = null
		for e in enemies():
			if e is Boss and e.brain is BtGuest and e.brain.out:
				continue                 # he has tapped out and lies there until his partner is done
			if near == null or e.position.distance_to(p.position) < near.position.distance_to(p.position):
				near = e
		if near == null:
			steer(Vector2.ZERO)
			await frames(6)
			t += 6
			continue
		var d := near.position - p.position
		if absf(d.x) < 30.0 and absf(d.y) < 9.0:
			steer(Vector2.ZERO if signf(d.x) == float(p.facing) else Vector2(signf(d.x), 0))
			await tap(button, 2)
			t += 4
		else:
			steer(Vector2(0.0 if absf(d.x) < 22.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
			await frames(2)
			t += 2
	steer(Vector2.ZERO)
	return cond.call()

## A call begins at once, without its words on the telephone. Returns the kind that runs (CallKind), null if it did not begin.
func ring(id: String, heat: int = 0) -> CallKind:
	var c: Node = After.parts.calls
	c.take(id, heat, true)
	if not await until(func(): return c.state == "call", 900):
		return null
	await frames(30)
	return c.kind

## Presses the button of the open result sheet once it can be pressed: "go", "stay" or "more".
func press_sheet(button: String = "stay") -> void:
	if await until(func(): return w.top_menu() is ResultSheet, 900):
		await frames(20)
		var m: ResultSheet = w.top_menu()
		m.hurry()
		m.armed_at = 0               # a test runs faster than the clock on the wall
		var b: SheetKit.Card = m.get(button)
		if b != null:
			b.pressed.emit()
	await frames(30)

## The curtain of an evening in the tent goes up: from bout 0 or 1, or 2 = its main event alone. Returns the tent's script, bigtop.gd.
func curtain_up(no: int, from: int = 0) -> Node:
	var t: Node = After.parts.bigtop
	t.raise(no, from, from == 2)
	check(await until(func(): return t.state == ("guest" if from == 2 else "bout"), 900), "curtain_up: evening %d has begun" % no)
	await frames(20)
	return t

## One stop of the line by itself. opts: sec, heat, part "A" or "B", or room = on that platform. Returns the LineStop.
func stop_at(id: String, opts: Dictionary = {}) -> LineStop:
	var l: Node = After.parts.line
	l.play_stop(id, opts)
	check(await until(func(): return l.stop != null and l.stop.id == id and not w.transitioning, 900), "stop_at: %s has begun" % id)
	await frames(6)
	return l.stop

## The platform of a station, see LinePlatform for the kinds. opts: sec, heat.
func platform_at(where: String, kind: String, opts: Dictionary = {}) -> LinePlatform:
	var l: Node = After.parts.line
	l.play_platform(where, kind, opts)
	check(await until(func(): return l.stop is LinePlatform and l.stop.kind == kind and room().room_id == where and not w.transitioning, 900), "platform_at: %s, %s has begun" % [where, kind])
	await frames(6)
	return l.stop as LinePlatform

## He goes down for good, whatever happens to him otherwise.
func floor_him() -> void:
	god = false
	nico().hp = 0
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

## Holds the stick that way; Vector2.ZERO lets go.
func steer(v: Vector2) -> void:
	act("move_right", v.x > 0.3)
	act("move_left", v.x < -0.3)
	act("move_down", v.y > 0.3)
	act("move_up", v.y < -0.3)

## Nothing of a job is left in the street or in the hands: call it when one is over, won, lost or given up.
func tidy(what: String) -> void:
	var r := room()
	check(After.job == null, what + ": no job runs any more")
	check(not GameState.busy_evening, what + ": the streets are free again")
	check(not Story.busy, what + ": Story is not busy")
	check(not r.exits_locked, what + ": the exits are open")
	check(r.arena == Vector2.ZERO, what + ": no arena")
	check(r.offers.is_empty() and r.things.is_empty(), what + ": no offers, no loose things")
	check(not r.token_gate.is_valid() and r.token_cap == -1 and r.dark_brawl == 0.0 and r.returns.is_empty() and r.carry_v == Vector2.ZERO, what + ": the rules of the street are the usual ones")
	check(not nico().always_run and nico().calm.is_empty() and nico().control_enabled, what + ": he has himself in hand")
	check(nico().held == "" or not Content.weapon(nico().held).has("gentle"), what + ": nothing of theirs in his arms")
	check(not r.has_meta("night"), what + ": the night is over")
	check(not get_tree().paused and w.top_menu() == null, what + ": no menu open")
	check(w.hud.job.get_child_count() == 0 or not w.hud.job.busy(), what + ": the HUD is clear")
