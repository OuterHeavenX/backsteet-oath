class_name OddCall
extends AfterPiece
## What the twelve odd calls have in common (docs/after_hours/1_calls.md 11). One of them is a script odd_<id>.gd with `extends OddCall`:
## dress() while the screen is black, play() -> true when it is done, tick() in every tick, after() before the sheet, clear().
##
##   await choose([{"word": "SIT DOWN", "at": chair}])         he walks about until he does it there, whichever button; the number of the spot
##   await press("KNOCK", at, 4, each)                          one word on the button waits for a thumb
##   await say(row.meet)                                        boxes; await bub(her, "..") a bubble; await radio(line) a voice on the air
##   await go(at)  trail(who, at, 60.0)  await quiet(480)       he walks by himself; somebody comes along (every tick); nobody says anything
##
## Nobody can get stuck: after RING ticks without getting nearer the right place has a gold ring and its word stands on the button wherever
## he is; after ALONE ticks it happens by itself. Boxes turn by themselves when nobody taps them, only much later than one reads.

const RING := 720
const ALONE := 1320
const PACE := 60.0

var k: CallKind
var head: Array = ["", ""]           # the words at the top of the screen, where the design names some
var row: Dictionary:
	get: return k.row
var helped := false                  # the last choose() was done for him
var _watches := false                 # he has not touched anything since the last thing was done for him: the next comes sooner
var _hand := 0                       # ticks a word on the button has been waiting
var _push := 0

# ---------------------------------------------------------------- to be overridden
func dress() -> void:
	pass

func play() -> bool:
	return true

func tick() -> void:
	pass

func after() -> void:
	pass

func clear() -> void:
	pass

## It is done: whatever the city keeps of it is written down before the sheet.
func finished() -> void:
	GameState.set_flag(str(row.id))

# ---------------------------------------------------------------- he
## He strolls: no blow, no jump, no running; every button only means "yes".
func calm(pose: String = "stroll", speed: float = PACE) -> void:
	nico.set_calm({"speed": speed, "pose": pose, "keys": ["punch", "kick", "jump", "guard"], "drop": false})

func still(pose: String = "stroll") -> void:
	calm(pose, 0.0)

## Has any button been pressed just now?
func pressed() -> bool:
	var yes := false
	for a in ["punch", "kick", "jump", "guard", "interact"]:
		yes = nico.consume(a) or yes
	return yes

func steering() -> bool:
	return nico.control_enabled and nico.move_input.length() > 0.3

## He walks there by himself.
func go(to: Vector2, speed: float = PACE) -> bool:
	var was: Dictionary = nico.calm
	still(str(was.get("pose", "stroll")))
	var guard := 0
	while alive() and nico.position.distance_to(to) > speed / 60.0 and guard < 2400:
		if not get_tree().paused:
			guard += 1
			_towards(nico, to, speed)
		await get_tree().physics_frame
	if alive():
		nico.position = to
		nico.set_calm(was)
	return alive()

func _towards(a: Actor, to: Vector2, speed: float) -> void:
	var d := to - a.position
	if absf(d.x) > 1.0:
		a.facing = 1 if d.x > 0.0 else -1
	a.position = a.position.move_toward(to, speed / 60.0)

## Somebody comes along: called every tick. True when they are there.
func trail(who: Actor, to: Vector2, speed: float = 70.0, near: float = 2.0) -> bool:
	if not is_instance_valid(who):
		return true
	var there := who.position.distance_to(to) <= near
	who.scripted_anim = "" if there else "walk"
	if not there:
		_towards(who, to, speed)
	return there

## They walk there while the scene waits.
func bring(who: Actor, to: Vector2, speed: float = 70.0) -> bool:
	await until(func(): return trail(who, to, speed), 1800)
	return alive()

func person(id: String, sprite: String, at: Vector2, opts: Dictionary = {}) -> NPC:
	var o := {"mode": "idle", "talk": false}
	o.merge(opts, true)
	var n: NPC = room.spawn_npc(id, sprite, at, o)
	if opts.has("hat"):
		n.wear_hat(str(opts.hat), float(opts.get("hat_size", 1.0)))
	return n

# ---------------------------------------------------------------- what he does
## He walks about until he has chosen one of `spots`: {word, at (a place or a node), label, reach}. ACTION there does it, or any other button.
## `want` = the one he is helped to; "touch" = being there is enough. Returns its number; -1 = this try is over.
func choose(spots: Array, want: int = 0) -> int:
	var got := [-1]
	helped = false
	var idle := ALONE - 200 if _watches else 0
	var best := INF
	var ring: CombatMarks.Zone = null
	for i in spots.size():
		var s: Dictionary = spots[i]
		room.offer("odd%d" % i, str(s.word), str(s.get("label", s.word)).capitalize(), s.at, func(): got[0] = i, s.get("reach", Vector2(34, 60)))
	var help := func(): got[0] = -2
	while alive() and got[0] == -1:
		if not get_tree().paused and not room.cutscene:
			idle += 1
			if _watches and steering():
				_watches = false
				idle = RING - 240
			var goal := _place(spots[want].at)
			var d := nico.position.distance_to(goal)
			if spots[want].get("touch", false) and d < 40.0:
				got[0] = want
			if d < best - 12.0:
				best = d
				idle = mini(idle, RING - 240) if ring == null else idle
			if pressed():
				var o: Dictionary = room.offer_for(nico)
				if not o.is_empty():
					o.act.call()
			if ring == null and idle >= RING:
				ring = _ring(goal)
				room.offer("odd_help", str(spots[want].word), str(spots[want].get("label", spots[want].word)).capitalize(), nico, help, Vector2(9999, 9999))
			if ring != null:
				ring.position = goal
			if idle >= ALONE:
				_watches = true
				help.call()
		await get_tree().physics_frame
	if is_instance_valid(ring):
		ring.queue_free()
	if not alive():
		return -1
	room.withdraw()
	if got[0] == -2:
		helped = true
		var to := _place(spots[want].at)
		var beside: Vector2 = spots[want].get("stand", room.clamp_ground(Vector2(to.x + (18.0 if nico.position.x > to.x else -18.0), maxf(to.y, room.walk_top + 14.0))))
		if not await go(beside):
			return -1
		got[0] = want
	return got[0]

static func _place(at: Variant) -> Vector2:
	return at.position if at is Node2D else at

func _ring(at: Vector2) -> CombatMarks.Zone:
	var z := CombatMarks.Zone.new()
	z.position = at
	z.look(CombatMarks.USE_COL, 26.0, 10.0, 0.5)
	z.z_index = -14
	room.add_child(z)
	return z

## One word on the button, see AfterPart.gesture(); whoever does nothing sees it done.
func press(word: String, at: Vector2 = Vector2.INF, times: int = 1, each: Callable = Callable(), rest: int = 14) -> bool:
	_hand = ALONE - 600 if _watches else 1
	var ok: bool = await gesture(word, at, times, each, rest)
	_hand = 0
	return ok

# ---------------------------------------------------------------- what is said
## Boxes. Whoever does not tap them away sees them turn by themselves.
func say(lines: Array) -> bool:
	if not alive():
		return false
	await Story.world.say_lines(lines.map(func(l): return [l[0], l[1], l[2], {"hold": 3.0 + AfterPart.reading(str(l[2])) * 1.2}]))
	return alive()

## Words over somebody's head, or out of a window (`who` a place). Any button goes on, once one has had a look at them.
func bub(who: Variant, text: String, wait_for_it: bool = true) -> bool:
	if not alive():
		return false
	var secs := AfterPart.reading(text) + 0.5
	if who is Actor:
		if not is_instance_valid(who):
			return true
		part.make_room(room, who)
		room.call_out(who, Story.format_text(text), secs)
	else:
		room.call_from(who, Story.format_text(text), secs)
	return not wait_for_it or await quiet(int(secs * 60.0) + 6, 40)

## A voice on the air or on the telephone, low on the screen.
func radio(line: Array, wait_for_it: bool = true) -> bool:
	if not alive():
		return false
	part.caption(str(line[0]), str(line[2]))
	return not wait_for_it or await quiet(int((AfterPart.reading(str(line[2])) + 0.5) * 60.0), 40)

## Nothing happens for so many ticks. Whoever has seen enough of it presses a button, but not before `least`.
func quiet(ticks: int, least: int = 180) -> bool:
	var t := [0]
	nico.buf.clear()
	await until(func():
		t[0] += 1
		if t[0] < least:
			nico.buf.clear()
			return false
		return pressed() or t[0] >= ticks)
	return alive()

## A question (World.ask). PUNCH and KICK take the answer that is lit, and whoever cannot decide gives the first one in the end.
func question(options: Array) -> int:
	_asks = 0.0
	return await Story.world.ask(["nico", "neutral", "..."], options)

var _asks := 0.0
func _process(d: float) -> void:
	var box = Story.world.dialogue if Story.world != null and is_instance_valid(Story.world) else null
	if box == null or not box.choosing or not alive() or get_tree().paused:
		return
	_asks += d
	if _asks > 14.0 or (_asks > 0.5 and (Input.is_action_just_pressed("punch") or Input.is_action_just_pressed("kick"))):
		var rows: Array = box.choice_box.get_children().filter(func(c): return not c.is_queued_for_deletion())
		var i := rows.find_custom(func(c): return c.has_focus())
		box._choose(maxi(i, 0) if _asks <= 14.0 else 0)

# ---------------------------------------------------------------- every tick
func step() -> void:
	if nico != null and not nico.calm.is_empty():      # ACTION is for what is offered: he does not pick up a crate in the middle of a scene
		nico.calm["act"] = not room.offer_for(nico).is_empty()
	if not alive():
		return
	if _hand > 0:
		_hand += 1
		if _hand > ALONE - 300 and _hand % 50 == 0:
			nico.buf["guard"] = nico.tickc
	_edge()
	tick()

## He walks out of the street: then it was not tonight.
func _edge() -> void:
	var out := false
	if steering() and float(nico.calm.get("speed", 0.0)) > 0.0:
		var ex: Dictionary = room.data.get("exits", {})
		var stop := 8.5 + nico.half_w * 0.7
		out = (nico.move_input.x < -0.5 and nico.position.x <= stop and ex.has("west")) \
			or (nico.move_input.x > 0.5 and nico.position.x >= room.width - stop and ex.has("east"))
		if ex.has("south") and nico.move_input.y > 0.5 and nico.position.y >= room.walk_bot - 6.0:
			out = out or (nico.position.x >= float(ex.south.x0) and nico.position.x <= float(ex.south.x1))
	_push = _push + 1 if out else 0
	if _push > 30:
		_push = -9999
		After.parts.odds.walk_out(row)
