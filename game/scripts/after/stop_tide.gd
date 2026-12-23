extends LineStop
## HIGH WATER: the harbor is a guest down here. Every eight seconds it gurgles, the two stones turn gold, and a wave runs through from the
## west: it carries everybody 110 units east who does not stand on a stone or is in the air. It does not hurt.
## The fun of it is theirs: a man who is on the floor, dizzy or in the air when the wave comes goes with it, all the way, and loses a
## quarter of his health on the way. And whoever of them stands nearest to a stone wants to be on it as well.

const STONES := [Vector2(170, 246), Vector2(430, 316)]
const RUN := 620.0                   # how fast the wave comes, units a second
const FIRST := 300                   # the first one comes early: a rule one has seen is a rule

var stones: Array = []
var flood: LaneHazard = null
var foam: Wave = null
var swept: Dictionary = {}           # fighter -> ticks he still rides
var _t := 0
var _on := false
var _climber: Enemy = null

func setup() -> void:
	room.vis.show_state("water")
	if not room.vis.gated.any(func(g): return g.name == "water"):
		LineProps.Water.new().put(room, Vector2.ZERO, -7)
	for p in STONES:
		stones.append(LineProps.Stone.new().put(room, at(p.x, p.y), -4))

func play() -> Dictionary:
	_t = int(n("every", 480.0)) - FIRST
	_on = true
	var ok := await fight(ids(crew()))
	_on = false
	return {"coins": 2} if ok else {}

func tick() -> void:
	for a in swept.keys():
		swept[a] -= 1
		if not is_instance_valid(a) or swept[a] <= 0:
			swept.erase(a)
			continue
		a.position = room.move_actor(a, Vector2(4.6, 0))
	if is_instance_valid(flood):
		_wash()
		return
	for s in stones:
		s.beckon = move_toward(s.beckon, 0.0, 0.05)
	if not _on:
		return
	_t += 1
	if _t >= int(n("every", 480.0)) - LaneHazard.warning(n("warn", 84.0)):
		_t = 0
		_gurgle()

func _dry(a: Actor) -> bool:
	return stones.any(func(s): return s.holds(a))

func _gurgle() -> void:
	flood = LaneHazard.strip(room, LineProps.strip_y(room, -2.0, room.walk_bot - room.walk_top + 2.0), {"warn": int(n("warn", 84.0)), "look": "water", "act": "push",
		"push": Vector2(n("push", 110.0), 0), "over": 60, "front": RUN, "arrow": Vector2.RIGHT, "warn_sfx": "fountain_cough", "sfx": "surf", "on_catch": _caught})
	foam = null
	var best := 170.0
	for e in standing():
		for s in stones:
			var d: float = e.position.distance_to(s.position)
			if d < best and not e.token and not e.entering and not e.hold:
				best = d
				_climber = e
				e.seek_spot = s.position
	if is_instance_valid(_climber) and randf() < 0.6:
		room.call_out(_climber, _say("stone"), 1.4)

func _wash() -> void:
	flood.skip = room.actors.filter(_dry)
	for s in stones:
		s.beckon = move_toward(s.beckon, 1.0, 0.12)
	if flood.t <= flood.warn:
		return
	if foam == null:
		foam = Wave.new()
		foam.put(room, Vector2.ZERO, 6)
		foam.of = flood
		room.impulse(Vector2(1, 0), 1.6)
	for e in standing():
		if not swept.has(e) and absf(e.position.x - flood.front_x()) < 30.0 and not _dry(e) and (e.state in ["knockdown", "thrown", "dizzy"] or e.lying):
			_take(e)
	if flood.over_now or flood.t >= flood.warn + flood.active:
		if is_instance_valid(_climber):
			_climber.seek_spot = Vector2.INF
		_climber = null

## He was on his way down, or down already: the harbor has him.
func _take(e: Enemy) -> void:
	swept[e] = 75
	e.apply_damage(maxi(1, int(e.max_hp * 0.25)), nico)
	e.set_state("knockdown")
	e.lying = false
	e.vz = 120.0
	e.z = maxf(e.z, 2.0)
	room.spawn_fx("splash", e.position, 10.0)
	Audio.sfx("splash", 1.0)
	room.float_text(e.position + Vector2(0, -52), "SPLASH", Color(0.7, 0.96, 1.0))
	if swept.size() == 1:
		room.call_out(e, _say("wet"), 1.5)

func _caught(a: Actor) -> void:
	room.spawn_fx("splash", a.position, 4.0)
	Audio.sfx("splash", -5.0 if a != nico else -1.0)

func _say(key: String) -> String:
	var list: Array = LineProps.words(self, key)
	return list[randi() % list.size()]

func clear() -> void:
	room.vis.show_state("water", false)
	if is_instance_valid(flood):
		flood.cancel()
	LineProps.sweep(room)

## The wave itself: a wall of foam as deep as the floor, knee-high, running with the front of the LaneHazard.
class Wave extends LineProps.Drawn:
	var of: LaneHazard
	var x := 0.0
	func tick() -> void:
		super()
		if is_instance_valid(of):
			x = of.front_x()
		else:
			x += RUN / 60.0
		if x > room.edge_east() + 80.0 or t > 120:
			room.remove_thing(self)
	func _draw() -> void:
		var crest := PackedVector2Array()             # its edge from the wall to the front
		for j in 33:
			var y := 212.0 + j * 4.4
			crest.append(Vector2(x + 7.0 * sin(j * 0.33 + t * 0.12) + 3.0 * sin(j * 0.9 - t * 0.2) + (y - 280.0) * 0.12, y))
		for k in 5:                                   # behind it the water is higher, and runs out
			var body := crest.duplicate()
			for j in 33:
				body.append(crest[32 - j] + Vector2(-26.0 - 34.0 * k, 0))
			draw_colored_polygon(body, Color(0.38, 0.78, 0.80, 0.17 - 0.02 * k))
		for j in 32:
			var h := 10.0 + 4.0 * sin(j * 0.7 + t * 0.35)
			var a := crest[j]
			var b := crest[j + 1]
			_quad(a + Vector2(-20, 0), a + Vector2(-3, -h), b + Vector2(-3, -h + 1.5), b + Vector2(-20, 1), Color(0.55, 0.88, 0.88, 0.55))
			_quad(a + Vector2(-3, -h), a + Vector2(5, 1), b + Vector2(5, 1.5), b + Vector2(-3, -h + 1.5), Color(0.24, 0.62, 0.68, 0.75))
			draw_circle(a + Vector2(-2, -h), 3.4 + 1.3 * sin(t * 0.5 + j * 1.9), Color(0.97, 1.0, 1.0, 0.95), true, -1.0, true)
			if j % 3 == 0:
				draw_circle(a + Vector2(6.0 + 5.0 * absf(sin(t * 0.3 + j)), -3.0 - 6.0 * absf(sin(t * 0.23 + j * 2.0))), 1.5, Color(1, 1, 1, 0.85), true, -1.0, true)
			if j % 4 == 1:
				draw_line(a + Vector2(-30.0 - 9.0 * (j % 5), 0), a + Vector2(-58.0 - 14.0 * (j % 3), 0), Color(0.95, 1.0, 1.0, 0.5), 1.8, true)

	## Where the edge bends far a quad may fold; the engine takes that from a primitive, not from a polygon.
	func _quad(a: Vector2, b: Vector2, c: Vector2, d: Vector2, col: Color) -> void:
		draw_primitive(PackedVector2Array([a, b, c, d]), PackedColorArray([col, col, col, col]), PackedVector2Array())
