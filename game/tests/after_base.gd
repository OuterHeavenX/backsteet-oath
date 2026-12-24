extends "res://tests/act4_base.gd"
## What the test suites of the evenings after the story have in common (scripts/after, docs/AFTER_HOURS.md). A suite is a script with
## `extends "res://tests/after_base.gd"`, a const PARTS := ["name", ..] and one function `_name()` for each part, plus a .tscn with
## that script on its root. Run: godot --headless --fixed-fps 60 res://tests/after_unit_tests.tscn        ONLY=a,b runs these parts alone

## The seven new places, and what lies in the browser's file for them (later4.pck, tools/export_web.py) besides their rooms.
const BELOW := ["sx_landing", "sx_bore", "sx_salt", "sx_canal", "sx_kettle", "sx_sea", "bw_bigtop"]
const OF_BELOW := ["sprites/chars/insp_", "sprites/chars/boggs.", "sprites/chars/reed.", "sprites/chars/finch.", "portraits2/inspector.", "portraits2/boggs.", "portraits2/reed.",
	"portraits2/finch.", "music/line.", "music/timetable.", "music/bigtop"]
var _was_below := false

## Whoever has not been in one of the seven new places may not have asked for anything out of their file: in the browser it may still be
## on its way.
func _ahead(what: String) -> void:
	_was_below = _was_below or BELOW.any(func(r): return GameState.visited.has(r)) or room().room_id in BELOW
	if _was_below:
		return
	for path in SpriteLib._tex.keys() + Audio._cache.keys():
		for f in OF_BELOW:
			if str(path).contains(f) and not _told_ahead.has(path):
				_told_ahead[path] = true
				check(false, "%s: %s lies in a file that nobody but the new places waits for" % [what, path])

var _told_ahead := {}

## A finished game in room `id` at `spawn`. opts: those of start(), and `lamps` (how many burn: the first of the list), `lit` (their
## ids), `after` (put into GameState.after as it is), `list` (false = Eli has not found the list yet).
func evening(id: String, spawn: String, opts: Dictionary = {}) -> void:
	if OS.get_environment("SNAP") != "":
		RenderingServer.render_loop_enabled = false
	if OS.get_environment("HOT") != "" and get_node_or_null("Hot") == null:
		var hot: Node = load("res://tests/hot.gd").new()
		hot.name = "Hot"
		add_child(hot)
	_was_below = _was_below or BELOW.any(func(r): return GameState.visited.has(r)) or id in BELOW
	var o := opts.duplicate()
	o["level"] = int(opts.get("level", 18))
	await start(id, spawn, "epilogue", (["lamp_list"] if opts.get("list", true) else []) + opts.get("flags", []), o)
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
	var stuck := 0                       # ticks against something solid
	var aside := 0                       # .. and then he steps round it, as anybody would
	var way := 1.0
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
			var was := p.position.x
			steer(Vector2(0.0 if absf(d.x) < 22.0 else signf(d.x), way if aside > 0 else 0.0 if absf(d.y) < 5.0 else signf(d.y)))
			await frames(2)
			t += 2
			aside = maxi(0, aside - 2)
			stuck = stuck + 2 if is_instance_valid(p) and p.state == "walk" and absf(d.x) >= 22.0 and absf(p.position.x - was) < 0.2 else 0
			if stuck > 40 and is_instance_valid(p) and room() != null:
				stuck = 0
				aside = 44
				way = 1.0 if p.position.y < (room().walk_top + room().walk_bot) * 0.5 else -1.0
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

var rode_by: Array = []                 # what stood behind every door he took
var wants_door := Callable()            # (ids of the doors) -> index: which one he takes; without it `door` of ride_on

## A ride on Line 4 (scripts/after/line.gd) with one thumb and one button, until `cond` holds: he walks to a door and strikes there,
## fights, and walks west when nobody is left. `at_tube`: "send", "ride" or "home"; `door`: which of them, from the east.
func ride_on(button: String, cond: Callable, max_frames: int = 20000, at_tube: Callable = func(): return "send", door: int = 0) -> bool:
	var line_: Node = After.parts.line
	var t := 0
	var stands := 0
	var was_x := 0.0
	while t < max_frames and not cond.call():
		var m: Control = w.top_menu() if is_instance_valid(w) else null
		if m is LineCards:
			m._born = -9999
			m._choose(at_tube.call())
		elif m is CardBoard and not m.cards.is_empty():
			m._born = -9999
			m._choose(str(m.cards[0].info.id))
		elif m is LineBoard or m is ResultSheet:
			return cond.call()
		elif room() == null or nico() == null or w.transitioning or line_._black != null:
			steer(Vector2.ZERO)
		elif line_.step == "doors" and not at_doors():
			steer(Vector2.ZERO)
		elif at_doors() and line_.signs.taken == "":
			var no: int = int(wants_door.call(line_.signs.cards.map(func(x): return str(x.row.id)))) if wants_door.is_valid() else door
			var c: Dictionary = line_.signs.cards[clampi(no, 0, line_.signs.cards.size() - 1)]
			var d: float = c.x - nico().position.x
			if absf(d) > 26.0:
				steer(Vector2(signf(d), 0))
			else:
				steer(Vector2.ZERO)
				await tap(button, 2)
				if line_.signs != null and line_.signs.taken != "":
					rode_by.append(line_.signs.taken)
		elif enemies().is_empty():
			# round whatever stands in his way
			stands = stands + 1 if absf(nico().position.x - was_x) < 0.5 else maxi(0, stands - 1)
			was_x = nico().position.x
			var round_ := 0.0 if stands < 6 else (1.0 if (stands / 40) % 2 == 0 else -1.0)
			steer(Vector2(-1, round_) if not w.dialogue.active and not room().cutscene else Vector2.ZERO)
		else:
			await brawl(button, func(): return cond.call() or enemies().is_empty() or w.top_menu() != null or line_._black != null, 40)
			t += 36
		await frames(3)
		t += 3
	steer(Vector2.ZERO)
	if not cond.call():
		print("NOTE stuck after %d: step %s, stop %s, room %s, arena %s, menu %s, paused %s, black %s, nico %s, foes %s, box %s, scene %s, book %s" % [t, line_.step, line_.stop, room().room_id if room() != null else "none", room().arena if room() != null else null,
			w.top_menu(), get_tree().paused, line_._black, [nico().position, nico().state, nico().control_enabled] if nico() else null, enemies().map(func(e): return [e.enemy_id, e.position.round(), e.state, e.leaving]), w.dialogue.active,
			room() != null and room().cutscene, JSON.stringify(line_.book())])
	return cond.call()

func at_doors() -> bool:
	var line_: Node = After.parts.line
	return line_.step == "doors" and line_.signs != null and is_instance_valid(line_.signs) and line_.signs.cards.all(func(c): return c.up >= 1.0) and line_._black == null

var _sheet_no := 0

## Presses the button of the open result sheet once it can be pressed: "go", "stay" or "more".
func press_sheet(button: String = "stay") -> void:
	if await until(func(): return w.top_menu() is ResultSheet, 900):
		await frames(20)
		await until(func(): return get_node("BlackWatch").dark_for == 0, 90)        # nobody presses what he cannot see
		var m: ResultSheet = w.top_menu()
		m.hurry()
		_sheet_no += 1
		await snap("sheet_%s_%d" % [name.trim_prefix("After").trim_suffix("Tests").to_lower(), _sheet_no])
		m.armed_at = 0               # a test runs faster than the clock on the wall
		var b: SheetKit.Card = m.get(button)
		if b != null:
			b.pressed.emit()
	await frames(30)

## The curtain of an evening in the tent goes up: from bout 0 or 1, or 2 = its main event alone. Returns the tent's script, bigtop.gd.
func curtain_up(no: int, from: int = 0) -> Node:
	var t: Node = After.parts.bigtop
	t.raise(no, from, from == 2)
	check(await until(func(): return t.state == ("guest" if from == 2 else "bout"), 1800), "curtain_up: evening %d has begun" % no)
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

## He stands before a thing, a person or an offer and presses a button, as a player has to: whoever calls the scene itself never learns that
## nobody can get at it (a job closes the street, and there only offers answer). `what` = id of an offer, `talk` of a look spot, or an npc.
## False = nothing there answers to him.
func press_at(what: String, button: String = "interact") -> bool:
	var at := Vector2.INF
	for o in room().offers:
		if o.id == what:
			at = o.at.position if o.at is Node2D else o.at
	for p in room().props:
		if at == Vector2.INF and str(p.get("talk")) == what and p.can_use():
			at = p.position
	var n: NPC = room().find_npc(what)
	if at == Vector2.INF and n != null:
		at = n.position + Vector2(-26.0 if n.position.x > 120.0 else 26.0, 2.0)
	if at == Vector2.INF:
		return false
	steer(Vector2.ZERO)
	for dy in [12.0, 24.0, 2.0]:
		await put(at.x, at.y + dy)
		await frames(3)
		if not room().find_context(nico()).is_empty():
			break
	if room().find_context(nico()).is_empty():
		return false
	await tap(button, 3)
	return true

## Somebody, or a look spot by its `talk`, is asked with ACTION and not by a call: he is put where the game itself says that the button is
## about it, and this comes back when the answer is over. limit 0 = as soon as he has pressed. False = no such place, or no answer.
func ask(what: String, limit: int = 6000) -> bool:
	var it: Node2D = room().find_npc(what)
	for p in room().props:
		if it == null and is_instance_valid(p) and GameState.pick(p.talk, "") == what and p.can_use():
			it = p
	if it == null:
		return false
	steer(Vector2.ZERO)
	var said := [0]                            # (whoever skips at the first box is through before the button is up again)
	var hear := func(_n): said[0] += 1
	w.dialogue.line_shown.connect(hear)
	var res := await _ask(what, it, limit, said)
	if w != null and is_instance_valid(w) and w.dialogue.line_shown.is_connected(hear):
		w.dialogue.line_shown.disconnect(hear)
	return res

func _ask(what: String, it: Node2D, limit: int, said: Array) -> bool:
	for i in 40:                               # nobody chats in a fight, nor while a scene or a sheet has just come up by itself
		kill_all()
		if w.top_menu() != null:
			print("NOTE ask: %s was up" % w.top_menu().get_script().resource_path.get_file())
			w.close_all_menus()
		await frames(20)
		if not await quiet_moment(60) or room().combat_active() or nico().input_lock > 0:
			continue
		for d in [Vector2(-26, 2), Vector2(26, 2), Vector2(-14, 10), Vector2(14, 10), Vector2(0, 14), Vector2(-32, 10), Vector2(32, 10), Vector2(0, 4)]:
			if not is_instance_valid(it):
				return false
			await put(room().clamp_ground(it.position + d).x, room().clamp_ground(it.position + d).y)
			if room().combat_active() or not await quiet_moment(60):
				break                          # (his steps have called somebody)
			if room().find_context(nico()).get("node") != it:
				continue
			var r := room()
			said[0] = 0
			await tap("interact", 3)
			if room() == r and room().combat_active() and not Story.busy and not w.dialogue.active and said[0] == 0:
				break                          # (somebody has come round the corner just as he pressed)
			if limit > 0 and await until(func(): return Story.busy or w.dialogue.active or room() != r, 20):
				return await until(func(): return not Story.busy and not w.dialogue.active, limit)
			return true
	print("NOTE ask: %s in %s at %s stands %s, talkable %s; busy %s, scene %s, lock %d; at %s the button is about %s; foes %d, closed %s" % [what, room().room_id, it.position.round(), it.get("mode"), it.get("talkable"), Story.busy, room().cutscene, nico().input_lock,
		nico().position.round(), room().find_context(nico()), enemies().size(), room().closed])
	return false

## He goes down for good, whatever happens to him otherwise.
func floor_him() -> void:
	god = false
	nico().hp = 0
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

## One press of a menu action ("ui_right", "ui_accept" ..), as a key or a pad would send it.
func key(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action
		e.pressed = down
		get_viewport().push_input(e)
	await get_tree().process_frame

## One press of a key as it stands on the keyboard: what it means there is for the game to say.
func letter_key(code: Key) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.physical_keycode = code
		e.keycode = code
		e.pressed = down
		get_viewport().push_input(e)
	await get_tree().process_frame

static func _buttons_of(n: Node, out: Array = []) -> Array:
	for c in n.get_children():
		if c is BaseButton and c.is_visible_in_tree():
			out.append(c)
		_buttons_of(c, out)
	return out

## A screen as it stands in this window: no button hangs over the edge or lies on another one, each is as large as a thumb, and
## the arrow keys alone get to every one of them (tabs, which have the shoulder buttons, excepted). A unit is about 1.8 points on a
## tablet and hardly more than one on a phone, so what is enough for a finger there depends on the window.
func screen(m: Menu, what: String, arrows := true) -> void:
	var vs := get_viewport().get_visible_rect().size
	var least := 34.0 if vs.x > 740.0 else 25.0
	if InputPrompts.kind != "touch":
		least = 20.0
	var all := _buttons_of(m)
	var bad: Array = []
	var by_finger: Array = []
	for i in all.size():
		var b: BaseButton = all[i]
		var r := b.get_global_rect()
		var cut := false                      # in a list or a row that moves: what is outside comes in
		var up: Node = b.get_parent()
		while up != null and up != m:
			cut = cut or (up is Control and up.clip_contents)
			if up is ScrollContainer and not up.follow_focus:
				by_finger.append(b)           # this list is pushed with a finger; from the first key on it follows the keys
			up = up.get_parent()
		if not cut and (r.position.x < -1.0 or r.position.y < -1.0 or r.end.x > vs.x + 1.0 or r.end.y > vs.y + 1.0):
			bad.append("%s sticks out %s" % [_said(b), r])
		if minf(r.size.x, r.size.y) < (minf(least, 22.0) if _said(b) == "Back" else least) and not b.disabled:
			bad.append("%s is only %d x %d" % [_said(b), r.size.x, r.size.y])
		for j in range(i + 1, all.size()):
			var other: Rect2 = all[j].get_global_rect().grow(-1.5)
			if not all[j].is_ancestor_of(b) and not b.is_ancestor_of(all[j]) and r.grow(-1.5).intersects(other) and not cut:
				bad.append("%s lies on %s" % [_said(b), _said(all[j])])
	check(bad.is_empty(), "screen %s: %s" % [what, "; ".join(bad.slice(0, 4))])
	if not arrows:                             # it has keys of its own
		return
	var left := all.filter(func(b): return not b.disabled and b.focus_mode == Control.FOCUS_ALL and not b in by_finger)
	var first := get_viewport().gui_get_focus_owner()
	if first == null or not m.is_ancestor_of(first):
		await key("ui_down")                   # after a click into nothing any arrow brings it back
	var todo: Array = [get_viewport().gui_get_focus_owner()]       # from where the menu begins, to each neighbor in the four directions
	var seen := {}
	while not todo.is_empty():
		var f: Control = todo.pop_back()
		if f == null or seen.has(f):
			continue
		seen[f] = true
		left.erase(f)
		for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			var next := f.find_valid_focus_neighbor(side)
			if next == null and side in [SIDE_TOP, SIDE_BOTTOM]:
				next = m.beyond(f, 1 if side == SIDE_BOTTOM else -1)
			todo.append(next)
	check(left.is_empty(), "screen %s: the arrow keys do not get to %s" % [what, ", ".join(left.map(_said))])

static func _said(b: BaseButton) -> String:
	var t := str(b.get("text")) if b.get("text") != null else ""
	return t if t != "" else str(b.name)

## Holds the stick that way; Vector2.ZERO lets go.
func steer(v: Vector2) -> void:
	act("move_right", v.x > 0.3)
	act("move_left", v.x < -0.3)
	act("move_down", v.y > 0.3)
	act("move_up", v.y < -0.3)

## Nothing of a job is left in the street or in the hands: call it when one is over, won, lost or given up.
func tidy(what: String) -> void:
	var r := room()
	_ahead(what)
	check(After.job == null, what + ": no job runs any more")
	check(not GameState.busy_evening, what + ": the streets are free again")
	check(not Story.busy, what + ": Story is not busy")
	check(not r.exits_locked, what + ": the exits are open")
	check(r.arena == Vector2.ZERO, what + ": no arena")
	# (what a station still has for him is no leftover: the open mail car, the stairs of Kettle Street; callers.gd offers it as soon as he is free)
	var waits: String = After.parts.callers._offered
	check(r.offers.all(func(o): return waits != "" and o.id == waits) and r.things.is_empty(), what + ": no offers, no loose things (%s, %d)" % [r.offers.map(func(o): return o.id), r.things.size()])
	check(not r.token_gate.is_valid() and r.token_cap == -1 and r.dark_brawl == 0.0 and r.returns.is_empty() and r.carry_v == Vector2.ZERO, what + ": the rules of the street are the usual ones")
	check(not nico().always_run and nico().calm.is_empty() and nico().control_enabled, what + ": he has himself in hand (%s, run %s, calm %s, control %s, %s '%s')" % [r.room_id, nico().always_run, nico().calm,
		nico().control_enabled, nico().state, nico().scripted_anim])
	check(nico().held == "" or not Content.weapon(nico().held).has("gentle"), what + ": nothing of theirs in his arms")
	check(not r.has_meta("night"), what + ": the night is over")
	check(not get_tree().paused and w.top_menu() == null, what + ": no menu open (%s)" % (w.top_menu().get_script().resource_path.get_file() if w.top_menu() != null else ""))
	check(w.hud.job.get_child_count() == 0 or not w.hud.job.busy(), what + ": the HUD is clear")
