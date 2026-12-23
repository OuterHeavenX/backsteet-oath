extends BtGuest
## Jett Vance, goggles and a leather cap (docs/after_hours/2_bigtop.md 8.5). HEADS UP!: up the rope at the end that is farther from Nico,
## then three swings along Nico's lane, low in the middle of the ring. The strip turns red when he lets go of the pole. Any trick from the
## air within reach takes him off the bar; if nobody does, he lands in the middle and bows.

const POLES := [366.0, 914.0]
const AIR := ["jump_punch", "jump_kick", "heel_drop", "slam_land", "dropkick", "rising_kick", "dragon_uppercut"]
const GRIP := 50.0                   # the bar above his feet

var strip: LaneHazard
var bar: AfterThing
var hangs := false

func setup() -> void:
	super()
	words = "bt_jett"
	b.combo_limit = 5
	b.evade = 0.4

func due() -> int:
	return clock_of("bar")

func clear() -> void:
	super()
	away(strip)
	away(bar)
	strip = null
	bar = null
	_let_go()
	if is_instance_valid(b):
		b.lie_time = 34
		b.getup_invuln = 30
		b.lean = 0.0

func _take_hold() -> void:
	hangs = true
	b.set_state("idle")
	b.vel = Vector2.ZERO
	b.vz = 0.0
	b.set_meta("scripted_freeze", true)
	b.frozen = true
	b.invuln = 1 << 20
	b.scripted_anim = "hang"              # both hands where "carry" has them

func _let_go() -> void:
	if hangs and is_instance_valid(b):
		b.remove_meta("scripted_freeze")
		b.frozen = false
		b.invuln = 0
		b.scripted_anim = ""
	hangs = false

# ---------------------------------------------------------------- HEADS UP!
func trick() -> void:
	var side := 0 if nico().position.x > (edge(-1) + edge(1)) * 0.5 else 1
	spot = Vector2(float(POLES[side]), b.position.y)
	gait = 270.0
	safe = true
	b.heavy = true
	act = "go"
	if not await when(arrived, 170) and over():
		return
	act = "off"
	tell(0)
	Audio.sfx("tell_heavy", -4.0, 0.0)
	_take_hold()
	b.facing = 1 if side == 0 else -1
	var top := _height(0.0)
	bar = AfterThing.put(room, "trapeze", b.position, {"size": Vector2(44, 100), "color": Color(0.55, 0.42, 0.30, 0.55), "lift": top + GRIP})
	var ropes := Ropes.new()
	ropes.bar = bar
	bar.add_child(ropes)
	for i in 30:
		if not await ticks(1):
			return
		b.z = top * (i + 1.0) / 30.0
	tent.hint_once("bt_hint_4b")
	var end := side
	for n in (1 if visit >= 0 else int(tn("bar", "passes", 3.0))):
		var word := await _swing(end)
		if word == "over":
			return
		if word == "off":
			await _in_the_sawdust()
			return
		end = 1 - end
	await _bows()

func _height(u: float) -> float:
	return tn("bar", "low", 26.0) + tn("bar", "high", 60.0) * pow(2.0 * u - 1.0, 2.0)

## One pass from that pole to the other. "there", "off" (knocked off the bar) or "over".
func _swing(end: int) -> String:
	var half := tn("bar", "lane", 13.0)
	var y := clampf(nico().position.y, 232.0, 332.0)
	var dir := 1 if end == 0 else -1
	strip = LaneHazard.strip(room, Rect2(edge(-1), y - half, edge(1) - edge(-1), half * 2.0), {"warn": pair("bar", "warn"), "lock": int(tn("bar", "red", 30.0)),
			"act": "mark", "active": 1 << 20, "arrow": Vector2(dir, 0), "lock_sfx": "whoosh"})
	b.facing = dir
	while not strip.hot():
		if not await ticks(1):
			return "over"
		b.position.y = move_toward(b.position.y, y, 2.5)
		b.lean = sin(strip.t * 0.12) * 0.12
		b.loop_t = 1.0
		_hold_bar()
	var met := false
	var time := int(tn("bar", "swing", 90.0))
	for i in time:
		if not await ticks(1):
			return "over"
		var u := (i + 1.0) / time
		b.position = Vector2(lerpf(float(POLES[end]), float(POLES[1 - end]), u), y)
		b.z = _height(u)
		b.lean = (0.5 - u) * 0.9 * dir
		b.loop_t = 0.0 if u < 0.35 else 1.0 if u < 0.65 else 2.0      # legs behind him, straight down, before him
		_hold_bar()
		if _taken_off():
			return "off"
		if not met:
			met = _meets_nico(dir)
	b.lean = 0.0
	away(strip)
	return "there"

func _hold_bar() -> void:
	bar.position = b.position + Vector2(0, -1)
	bar.lift = b.z + GRIP

## A trick from the air that comes near enough: his sleeve will do.
func _taken_off() -> bool:
	var p := nico()
	return p.state == "attack" and p.atk_id in AIR and absf(p.position.x - b.position.x) <= tn("bar", "reach", 44.0) \
			and absf(p.z - b.z) <= tn("bar", "tall", 40.0) and absf(p.position.y - b.position.y) <= tn("bar", "lane", 13.0) + 6.0

func _meets_nico(dir: int) -> bool:
	var p := nico()
	if p.z > 12.0 or b.z > 46.0 or absf(p.position.x - b.position.x) > 20.0 or absf(p.position.y - b.position.y) > tn("bar", "lane", 13.0):
		return false
	return hit_nico(tn("bar", "hit", 0.08), dir, {"sfx": "kick_heavy"}) != "miss"

func _in_the_sawdust() -> void:
	var p := nico()
	var dir := 1 if b.position.x >= p.position.x else -1
	away(strip)
	b.lean = 0.0
	safe = false
	_let_go()
	b.lie_time = 8
	b.getup_invuln = 0
	room.spawn_fx("hit_heavy", Vector2(b.position.x, b.position.y - b.z - 24.0), 0.0)
	show.count("bar")
	show.answer("jett")
	crowd()
	cost(b, tn("bar", "cost", 0.12), dir, {"sfx": "kick_heavy", "hitstop": 8})
	room.trick.emit(p.atk_id, b, "hit", true)
	if over():
		return
	act = "stand"
	pose = "dizzy"
	away(bar)
	if not await when(func(): return b.state == "idle", 120) and over():
		return
	tell(1)
	room.spawn_fx("stars", Vector2(0, -b.height - 4), 0.0, b, int(tn("bar", "down", 150.0)))
	await open_for(int(tn("bar", "down", 150.0)), "dizzy")

## Nobody has touched him: down into the middle of the ring, and he takes it as a triumph.
func _bows() -> void:
	away(bar)
	b.scripted_anim = "jump"
	var from := b.position
	var z0 := b.z
	Audio.sfx("whoosh")
	for i in 34:
		if not await ticks(1):
			return
		var u := (i + 1.0) / 34.0
		b.position = from.lerp(Vector2(640, 281), u)
		b.z = lerpf(z0, 0.0, u) + 4.0 * 36.0 * u * (1.0 - u)
	b.z = 0.0
	_let_go()
	Audio.sfx("land")
	room.spawn_fx("land_dust", b.position, 0.0)
	safe = false
	tell(2)
	await open_for(int(tn("bar", "bow", 40.0)), "bow" if b.has_pose("bow") else "victory")

## The picture of the trapeze ends a hundred units above the bar. The ropes go on from there, up into the dome.
class Ropes extends Node2D:
	const TOP := 95.0                    # .. of the picture, and the two ropes in it
	const AT := [-17.8, 17.4]
	var bar: AfterThing

	func _process(_d: float) -> void:
		queue_redraw()

	func _draw() -> void:
		for x in AT:
			draw_line(Vector2(x, -bar.lift - TOP), Vector2(x, -bar.lift - TOP - 260.0), Color("93705c"), 1.1)
