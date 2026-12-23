class_name LaneKind
extends CallKind
## What THE LIGHTS ARE OUT, SEE ME HOME, THIS SIDE UP and PUT THAT BACK have in common: groups that stand about until they see him, a way
## through one to three streets, marks on the ground, words in the air one after the other, and a watch that lets nothing hang.
##
##   leg, to_x(), dir()          the street of `path` he is in, where it ends, which way that is (1 = east)
##   if not await next_street(): return "lost"
##   crowd(g, x, count)          a group round `x` that has not seen him; rouse(g) = now it has, at most most() at a time
##   mark(at, rx, ry, k)         a gold oval on the ground, gone with the call
##   later(ticks, who, text)     a bubble in a moment: who = somebody, or a place
##   way(on)                     three gold chevrons before his feet show where it goes on, in a new street and when he stands about
##   says(key)                   one of the words of the row ("says"), the next one every time
##
## tick() of a kind calls common() first.

var leg := 0
var still := 0                       # ticks since the last blow, whoever got it
var _sum := 0
var _hot: Dictionary = {}            # groups that have seen him
var _marks: Array = []
var _later: Array = []               # [ticks, who, text]
var _turn: Dictionary = {}
var _heels := 0
var _way: Way = null
var _way_t := 420

# ---------------------------------------------------------------- the way
func path() -> Array:
	return row.get("path", [])

func from_x() -> float:
	return clampf(float(path()[leg][1]), 24.0, _wide(leg) - 24.0)

func to_x() -> float:
	return clampf(float(path()[leg][2]), 24.0, _wide(leg) - 24.0)

func dir() -> int:
	return 1 if float(path()[leg][2]) > float(path()[leg][1]) else -1

func last_leg() -> bool:
	return leg >= path().size() - 1

func _wide(i: int) -> float:
	return float(Content.room(str(path()[i][0])).get("width", 1600))

## How long the whole way is, and how far along it the place `x` in this street is.
func length() -> float:
	var sum := 0.0
	for p in path():
		sum += absf(float(p[2]) - float(p[1]))
	return maxf(sum, 1.0)

func along(x: float) -> float:
	var sum := 0.0
	for i in leg:
		sum += absf(float(path()[i][2]) - float(path()[i][1]))
	return sum + maxf(0.0, (x - float(path()[leg][1])) * dir())

func street() -> Dictionary:
	return calls.own().get("streets", {}).get(str(room.room_id), {})

## Nobody goes round a corner or through a door with them at his heels: true = there is nobody left who has seen him.
func at_peace() -> bool:
	if awake().is_empty():
		return true
	if _heels <= 0:
		_heels = 420
		room.call_out(nico, short("call heels %d" % (1 + randi() % 2)), 1.6)
	return false

func next_street() -> bool:
	leg += 1
	_hot.clear()
	_later.clear()
	return await calls.go_on(str(path()[leg][0]), "x:%d" % int(from_x() + dir() * 44.0), r)

# ---------------------------------------------------------------- groups
## `count` of them in a small ring round `x`, busy with each other; the last one wears the hat. opts: as in put().
func crowd(g: int, x: float, count: int, opts: Dictionary = {}) -> void:
	var ids := crew(count)
	for i in ids.size():
		var a := TAU * (i + 0.25) / ids.size()
		var e := put(ids[i], Vector2(x + cos(a) * 30.0, 276 + sin(a) * 26.0), opts.merged({"group": g, "hold": true, "loud": i == ids.size() - 1}))
		e.facing = 1 if e.position.x < x else -1

func rouse(g: int) -> void:
	if not _hot.has(g) and not standing(g).is_empty():
		_hot[g] = true
		shout()

func roused(g: int) -> bool:
	return _hot.has(g)

func awake() -> Array:
	return standing().filter(func(e): return not e.hold)

func _let_go() -> void:
	var up := awake().size()
	for g in _hot:
		for e in standing(g):
			if e.hold and up < most():
				e.hold = false
				up += 1

func nearest(list: Array, at: Vector2) -> Enemy:
	var best: Enemy = null
	for e in list:
		if best == null or e.position.distance_to(at) < best.position.distance_to(at):
			best = e
	return best

# ---------------------------------------------------------------- every tick
func common() -> void:
	_heels -= 1
	_let_go()
	for l in _later.duplicate():
		l[0] -= 1
		if l[0] <= 0:
			_later.erase(l)
			_speak(l[1], str(l[2]))
	var now := int(nico.hp) + down() * 100000
	for e in standing():
		now += int(e.hp)
	still = still + 1 if now == _sum else 0
	_sum = now
	if still > 0 and still % int(n("still", 900.0)) == 0:
		stirred()
	if still >= 2700 and not standing().is_empty():      # three quarters of a minute without a blow: the furthest has had enough
		still = 0
		var far := standing()
		far.sort_custom(func(a, b): return absf(a.position.x - nico.position.x) > absf(b.position.x - nico.position.x))
		far[0].lose_heart("")

## Nobody has hit anybody for a while: the nearest group comes to see who he is, whoever is stuck starts afresh.
func stirred() -> void:
	for e in awake():
		e.start_afresh()
	var e := nearest(standing().filter(func(m): return m.hold), nico.position)
	if e != null and awake().is_empty():
		rouse(int(e.get_meta("group", 0)))

func way(on: bool = true) -> void:
	if not is_instance_valid(_way):
		_way = Way.new()
		_way.z_index = -13
		room.add_child(_way)
		_way_t = 420
	var slow: bool = nico.vel.x * dir() < 20.0 and awake().is_empty()
	_way_t = maxi(_way_t - 1, 0) if not slow else mini(_way_t + 2, 420)
	var show := on and _way_t > 180 and (to_x() - nico.position.x) * dir() > 90.0
	_way.position = nico.position + Vector2(dir() * 52.0, 4.0)
	_way.side = dir()
	_way.modulate.a = move_toward(_way.modulate.a, 1.0 if show else 0.0, 0.05)
	_way.t += 1
	_way.queue_redraw()

func later(ticks: int, who: Variant, text: String) -> void:
	_later.append([ticks, who, text])

func _speak(who: Variant, text: String) -> void:
	if who is Vector2:
		room.call_from(who, text)
	elif is_instance_valid(who) and not who.dead:
		room.call_out(who, text, 1.7)

func says(key: String) -> String:
	var list: Array = row.get("says", {}).get(key, [])
	if list.is_empty():
		return ""
	_turn[key] = int(_turn.get(key, -1)) + 1
	return str(list[int(_turn[key]) % list.size()])

# ---------------------------------------------------------------- marks
func mark(at: Vector2, rx: float, ry: float, k: float, col: Color = CombatMarks.USE_COL) -> CombatMarks.Zone:
	var z := CombatMarks.Zone.new()
	z.position = at
	z.look(col, rx, ry, k)
	z.z_index = -14
	room.add_child(z)
	_marks.append(z)
	return z

func clear() -> void:
	for z in _marks:
		if is_instance_valid(z):
			z.queue_free()
	_marks.clear()
	_later.clear()
	if is_instance_valid(_way):
		_way.queue_free()

## A light on the ground that this call has brought: `on` is a place (a pool, a breaker) or somebody who carries it (a lantern, a flashlight;
## `off` is measured the way he looks). Returns its row in RoomVisuals.glows; its "energy" may be changed.
func lamp(on: Variant, radius: float, energy: float, off: Vector2 = Vector2.ZERO, col: Color = Night.LAMP) -> Dictionary:
	room.vis.add_follow_light(on if on is Actor else nico, radius, col, energy, off, true)
	if room.vis.glows.is_empty():
		return {}
	var g: Dictionary = room.vis.glows.back()
	if on is Vector2:
		for k in ["follow", "off"]:
			g.erase(k)
		g["flicker"] = ""
		g.x = on.x
		g.y = on.y
		g.spr.position = on
	g["ours"] = true
	return g

func no_lamp(g: Dictionary) -> void:
	if g.has("spr") and is_instance_valid(g.spr) and room != null and room.vis != null:
		g.spr.queue_free()
		room.vis.glows.erase(g)

## Where it goes on: three chevrons on the ground, one after the other.
class Way extends Node2D:
	var side := 1
	var t := 0
	func _init() -> void:
		modulate.a = 0.0
	func _draw() -> void:
		for i in 3:
			var x := side * 17.0 * i
			var k := 0.35 + 0.55 * maxf(0.0, sin(t * 0.1 - i * 0.9))
			draw_polyline(PackedVector2Array([Vector2(x, -9), Vector2(x + side * 11.0, 0), Vector2(x, 9)]), Color(CombatMarks.USE_COL, k), 4.0, true)
