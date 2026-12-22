class_name RollingShelf
extends Node2D
## One of the three filing shelves on Floor 31. It stands at the wall beside its crank. ACTION at the crank, or a heavy blow
## that hits it: the shelf rattles, comes out on its rail and rolls through everybody in its strip, friend and foe. It is a
## moving picture, never a wall. While the crank rests it stands there for a while and rolls home.
## Numbers: tuning.json act4.quill (rattle, roll, crank_cd, shelf_him, shelf_men). The boss has a say in what happens to him
## and the twins: `touched`.

const W := 52.0              # its width
const H := 72.0
const TRAVEL := 150.0
const DEPTH := 20.0          # half the depth of the strip
const WALL_Y := 226.0
const RAIL_Y := 250.0
const BESIDE := 44.0         # from the crank to the middle of the shelf
const HOME_TICKS := 90
const Painted := preload("res://scripts/act4/stall_things.gd")
const HUB := Vector2(0, -24.1)          # the middle of its hand wheel, as tools/scenery/things/tower.py builds it
const RIM := 8.4                        # and how big that is: it turns as far as the shelf rolls

var room: Node
var crank: Prop
var dir := 1
var home := Vector2.ZERO
var t := -1                  # ticks since the crank was turned, -1 = at rest
var rattle := 36
var roll := 70
var rest := 300
var live := false            # a ring on the floor invites, and heavy blows count
var pulls := 0
var touched := Callable()    # (fighter, shelf) -> bool; true = somebody else has decided what becomes of him
var arms: Array = []         # who is filed in it: only the arms are to be seen
var met: Array = []
var ring: CombatMarks.Ring
var pic := "shelf_a"        # its picture: the letters of its crank
var shoe := false           # it stands on Quill's other shoe
var _books: Array = []

static func put(r: Node, c: Prop, way: int) -> RollingShelf:
	var s := RollingShelf.new()
	s.room = r
	s.crank = c
	s.dir = way
	s.home = Vector2(c.position.x + BESIDE * way, WALL_Y)
	s.position = s.home
	s.pic = "shelf_a" if c.position.x < 430.0 else ("shelf_h" if c.position.x < 700.0 else "shelf_q")
	if SpriteLib.has_thing("shelf_rail"):
		var rails := Rails.new()
		rails.position = Vector2(s.home.x, RAIL_Y)
		rails.scale.x = way
		rails.z_index = -5
		r.world_node.add_child(rails)
	r.world_node.add_child(s)
	s.ring = CombatMarks.Ring.new()
	s.ring.position = Vector2(c.position.x, WALL_Y + 9.0)
	s.ring.z_index = -4
	s.ring.visible = false
	r.world_node.add_child(s.ring)
	return s

func _ready() -> void:
	var g := RandomNumberGenerator.new()
	g.seed = int(home.x)
	for row in 4:
		var x := -W * 0.5 + 3.0
		while x < W * 0.5 - 6.0:
			var w := g.randf_range(3.0, 6.0)
			_books.append([row, x, w, g.randf_range(9.0, 13.0), [Color("c9b88a"), Color("a8553f"), Color("5d7a86"), Color("d9cfae"), Color("7d8a5a")][g.randi() % 5]])
			x += w + 0.6

func ready_now() -> bool:
	return t < 0

func rolling() -> bool:
	return t > rattle and t <= rattle + roll

## Turns the crank. False while it still rests from the last time.
func pull() -> bool:
	if t >= 0:
		Audio.sfx("metal_clang", -14.0)
		return false
	t = 0
	pulls += 1
	met = []
	roll = int(Act4Boss.num("quill", "roll", 70.0))
	rest = int(Act4Boss.num("quill", "crank_cd", 300.0))
	var a := minf(home.x, home.x + dir * TRAVEL) - W * 0.5
	var warn := int(Act4Boss.num("quill", "rattle", 36.0))
	var mark := LaneHazard.strip(room, Rect2(a, RAIL_Y - DEPTH, TRAVEL + W, DEPTH * 2.0),
		{"warn": [warn, int(warn * Content.tune("act4", "relaxed_timer", 1.35))], "act": "mark", "active": roll, "arrow": Vector2(dir, 0)})
	rattle = mark.warn
	Audio.sfx("chain_rattle" if Audio.has_sfx("chain_rattle") else "metal_clang", -5.0)
	return true

## Back at the wall at once (a scene needs it out of the way); out = true: pulled out on its rail, but not rolling.
func settle(out: bool = false) -> void:
	t = -1
	met = []
	shoe = out
	position = Vector2(home.x, RAIL_Y if out else WALL_Y)
	modulate.a = 1.0
	queue_redraw()

func _physics_process(_d: float) -> void:
	if RecordsThings.still(room) or not is_instance_valid(crank):
		return
	_show_ring()
	if t < 0:
		if live:
			_look_for_blow()
		_fade()
		if not arms.is_empty():
			queue_redraw()
		return
	t += 1
	if t <= rattle:
		crank.shake_t = 2
		position = Vector2(home.x + sin(t * 2.1) * 1.4, lerpf(WALL_Y, RAIL_Y, smoothstep(0.0, 1.0, float(t) / rattle)))
	elif t <= rattle + roll:
		if t == rattle + 1:
			Audio.sfx("ride_motor" if Audio.has_sfx("ride_motor") else "charge", -6.0)
		position = Vector2(home.x + dir * TRAVEL * float(t - rattle) / roll, RAIL_Y)
		if not room.cutscene:
			_run_over()
	elif t > rest - HOME_TICKS:
		var k := clampf(float(t - rest + HOME_TICKS) / HOME_TICKS, 0.0, 1.0)
		position = Vector2(home.x + dir * TRAVEL * (1.0 - smoothstep(0.0, 0.8, k)), lerpf(RAIL_Y, WALL_Y, smoothstep(0.8, 1.0, k)))
	if t >= maxi(rest, rattle + roll + 1):
		settle()
	_fade()
	queue_redraw()

## Nobody is ever lost behind it.
func _fade() -> void:
	var hides: bool = position.y > WALL_Y + 6.0 and room.actors.any(func(a): return a.visible and a.position.y < position.y and absf(a.position.x - position.x) < W * 0.5 + 6.0)
	var whole := modulate.a > 0.99
	modulate.a = move_toward(modulate.a, 0.5 if hides else 1.0, 0.08)
	if whole != (modulate.a > 0.99):
		queue_redraw()

func _run_over() -> void:
	for a in room.actors.duplicate():
		if not is_instance_valid(a) or a in met or a.dead or a.team == Actor.TEAM_NEUTRAL or a.state in ["carried", "thrown", "removed"]:
			continue
		if absf(a.position.x - position.x) > W * 0.5 + a.half_w * 0.35 or absf(a.position.y - RAIL_Y) > DEPTH:
			continue
		if touched.is_valid() and touched.call(a, self):
			met.append(a)
			continue
		if not a.is_hittable():
			continue
		met.append(a)
		var part := Act4Boss.num("quill", "shelf_him", 0.06) if a == room.player else Act4Boss.num("quill", "shelf_men", 0.35)
		a.receive_hit(room.hazard_actor, {"power": 0.0, "kb": 170, "launch": 130, "knockdown": true, "unblockable": true, "hitstun": 30,
			"sfx": "weapon_hit_metal", "hitstop": 4, "shake": 2}, float(a.max_hp) * part / a.defense_factor(), dir)

## Any heavy blow that reaches the crank turns it as well, whoever strikes it.
func _look_for_blow() -> void:
	for a in room.actors:
		if a.state != "attack" or a.dead or a.team == Actor.TEAM_NEUTRAL or a.attack_phase() != 1:
			continue
		var d: Dictionary = a.atk
		if (d.get("knockdown", false) or d.get("guard_break", false) or str(d.get("sfx", "")) in ["punch_heavy", "kick_heavy"]) and a.overlaps_target(crank, d):
			pull()
			return

func _show_ring() -> void:
	ring.visible = live and t < 0 and not room.cutscene
	if ring.visible:
		ring.look(Color(CombatMarks.USE_COL, 0.55 + 0.4 * sin(room.ticks * 0.12)), 20.0, 1.8)

## The rails in the floor. Two of the three shelves share a stretch, so only the ones that roll to the right have the words between them.
class Rails extends Node2D:
	func _draw() -> void:
		SpriteLib.draw_thing(self, "shelf_rail", 0 if scale.x > 0.0 else 1, Vector2.ZERO, Color(1, 1, 1, 0.9))

## What lies on it hangs back when it starts, and comes after it when it stops: 0 = nothing leans, 1 = to the left, 2 = to the right.
func _lean() -> int:
	if t < 6 or t > rattle + roll + 12:
		return 0
	if t <= rattle:
		return [0, 1, 0, 2][(t / 4) % 4]
	return 1 if (t <= rattle + roll) == (dir > 0) else 2

## With a line round it, except while one can look through it: then the line would show through as well.
func _paint(id: String, frame: int = 0, at: Vector2 = Vector2.ZERO, wide: float = 0.8) -> void:
	if modulate.a > 0.99:
		Painted.Ink.draw(self, id, frame, at, wide)
	else:
		SpriteLib.draw_thing(self, id, frame, at)

func _draw_painted() -> void:
	RecordsThings.shade(self, Vector2(0, -4), Vector2(36, 9), 0.4)
	if shoe:
		draw_set_transform(Vector2(-25, 0), 0.0, Vector2(-1, 1))
		_paint("quill_shoe", 0, Vector2.ZERO, 0.6)
	for i in arms.size():                # between the files on its left, between the files on its right
		var side := -1.0 if i == 0 else 1.0
		draw_set_transform(Vector2(side * 17.0, -36.0), side * (0.72 + 0.34 * sin(room.ticks * 0.2 + i * 2.0)))
		_paint("filed_arm", 1 if (room.ticks / 45 + i) % 3 == 2 else 0)
	draw_set_transform(Vector2.ZERO)
	_paint(pic, _lean())
	var a := PI * inverse_lerp(WALL_Y, RAIL_Y, position.y) + (position.x - home.x) / RIM
	draw_set_transform(HUB + Vector2(1.0, 1.6), a)
	SpriteLib.draw_thing(self, "shelf_wheel", 0, Painted.Ink.UP, Color(0.02, 0.08, 0.07, 0.4))
	draw_set_transform(HUB, a)
	_paint("shelf_wheel", 0, Painted.Ink.UP, 0.5)
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	if SpriteLib.has_thing(pic):
		_draw_painted()
		return
	if t >= 0:
		var a := minf(home.x, home.x + dir * TRAVEL) - W * 0.5 - position.x
		for y in [-3.0, 2.0]:
			draw_line(Vector2(a, RAIL_Y - position.y + y), Vector2(a + TRAVEL + W, RAIL_Y - position.y + y), Color(0.75, 0.78, 0.74, 0.55), 1.2)
	draw_rect(Rect2(-W * 0.5 - 2, -1, W + 4, 5), Color(0, 0, 0, 0.3))
	RecordsThings._box(self, Rect2(-W * 0.5, -H, W, H - 4), Color("2c4a40"))
	for row in 4:
		var y := -H + 3.0 + row * 16.4
		draw_rect(Rect2(-W * 0.5 + 2, y, W - 4, 14.6), Color("15241f"))
	for b in _books:
		var foot: float = -H + 17.6 + b[0] * 16.4
		draw_rect(Rect2(b[1], foot - b[3], b[2], b[3]), b[4])
		draw_rect(Rect2(b[1] + 0.8, foot - b[3] + 2.5, maxf(b[2] - 1.6, 0.8), 1.6), Color(1, 1, 1, 0.35))
	for x in [-W * 0.5 + 7.0, W * 0.5 - 7.0]:
		draw_circle(Vector2(x, -2.0), 3.6, RecordsThings.INK, true, -1.0, true)
		draw_circle(Vector2(x, -2.0), 1.6, Color("9aa39b"), true, -1.0, true)
	for i in arms.size():
		var root := Vector2(-12.0 + 24.0 * i, -36.0)
		var hand := root + Vector2(sin(room.ticks * 0.2 + i * 2.0) * 9.0, -22.0)
		draw_line(root, hand, RecordsThings.INK, 9.0, true)
		draw_line(root, hand, RecordsThings.GREEN.lightened(0.12), 6.4, true)
		draw_circle(hand, 4.0, RecordsThings.INK, true, -1.0, true)
		draw_line(hand - Vector2(3, 0), hand + Vector2(3, 0), Color.WHITE, 2.0, true)
		draw_circle(hand + Vector2(0, -3.6), 3.4, Color("d9a27c"), true, -1.0, true)
