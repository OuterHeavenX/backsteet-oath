class_name RecordsThings
extends RefCounted
## Small things of Floor 31 that are drawn, not painted: the boxes on the men's arms, paper snow, Quill's three sheets and
## his white envelope, the yellow licence, the black telephone on its cord, two folded jackets.

const INK := Color("1a1220")
const PAPER := Color(0.95, 0.92, 0.84)
const GREEN := Color("1f5140")
const Painted := preload("res://scripts/act4/stall_things.gd")

static func _box(n: Node2D, r: Rect2, c: Color, edge: float = 1.0) -> void:
	n.draw_rect(r.grow(edge), INK)
	n.draw_rect(r, c)

## The soft shadow of a painted thing: many thin ovals in one another, so that none of them shows an edge.
static func shade(n: CanvasItem, at: Vector2, r: Vector2, a: float = 0.3) -> void:
	for i in 16:
		n.draw_set_transform(at, 0.0, r * (1.0 - 0.055 * i))
		n.draw_circle(Vector2.ZERO, 1.0, Color(0.02, 0.03, 0.06, a / 12.0))
	n.draw_set_transform(Vector2.ZERO)

## The simulation stands still (a menu, a conversation, hit-stop): things that move by themselves wait with it.
static func still(room) -> bool:
	return room == null or not is_instance_valid(room) or room.hitstop > 0 or (room.world != null and room.world.is_sim_paused())

## A cardboard box on somebody's arms, with a name on its lid.
class FileBox extends Node2D:
	const NAMES := ["HENDERSON", "ODETTE V.", "STRAND", "BENNY", "LUCKY SPOON", "PRECINCT"]          # in the order of its pictures
	var who: Actor
	var words := ""
	var fed := 0.0            # 0 to 1: how much of it the shredder has eaten
	var t := 0.0
	func setup(a: Actor, name_on_it: String) -> void:
		who = a
		words = name_on_it
		a.visual.add_child(self)
		_process(0.0)
	func _process(d: float) -> void:
		if not is_instance_valid(who):
			return
		t += d
		position = who.hand_point(true) + Vector2(0, fed * 12.0)
		rotation = 0.07 * sin(t * 34.0) if fed > 0.0 else (0.05 * sin(t * 12.0) if who.state == "walk" or who.state == "run" else 0.0)
		scale.x = -1.0 if who.visual.scale.x < 0.0 else 1.0          # a name is never mirrored
	func _draw() -> void:
		var i := NAMES.find(words)
		if i >= 0 and Painted.Ink.draw(self, "file_box", i):
			return
		var f: Font = UIKit.font_bold
		var tw := f.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
		var w := maxf(34.0, tw + 8.0)
		RecordsThings._box(self, Rect2(-w * 0.5 + 2, -8, w - 4, 8), Color(0.66, 0.50, 0.32))
		RecordsThings._box(self, Rect2(-w * 0.5, -18, w, 11), Color(0.90, 0.84, 0.70))
		draw_string(f, Vector2(-tw * 0.5, -9.7), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, INK)

## The box he has let go of: it comes down beside him, bursts, and lies there for a while with everything that was in it.
class BoxDown extends Node2D:
	const FALL := 20
	const LIES := 330
	var room: Node
	var i := 0
	var way := 1
	var t := 0
	static func drop(r: Node, from: Vector2, name_on_it: String, side: int) -> void:
		if not SpriteLib.has_thing("file_box_open"):
			return
		var b := BoxDown.new()
		b.room = r
		b.i = maxi(FileBox.NAMES.find(name_on_it), 0)
		b.way = side
		b.position = r.clamp_ground(from + Vector2(side * 30, 3))
		r.world_node.add_child(b)
	func _physics_process(_d: float) -> void:
		if RecordsThings.still(room):
			return
		t += 1
		if t == FALL:
			Audio.sfx("paper_slide" if Audio.has_sfx("paper_slide") else "fall", -8.0)
			room.spawn_directional_debris("scrap_paper", position + Vector2(0, -8), way, 5, false)
		if t > LIES:
			modulate.a -= 0.04
			if modulate.a <= 0.0:
				queue_free()
				return
		queue_redraw()
	func _draw() -> void:
		if t < FALL:
			var k := float(t) / FALL
			RecordsThings.shade(self, Vector2.ZERO, Vector2(18, 5) * (0.5 + 0.5 * k), 0.3 * k)
			draw_set_transform(Vector2(-way * 30.0 * (1.0 - k), -48.0 * (1.0 - k) - 34.0 * k * (1.0 - k) * 2.0 - 8.0), way * 2.4 * k)
			Painted.Ink.draw(self, "file_box", i, Vector2(0, 8))
			draw_set_transform(Vector2.ZERO)
			return
		var b := 1.0 - 0.16 * maxf(0.0, 1.0 - (t - FALL) / 7.0)          # it gives a little when it lands
		RecordsThings.shade(self, Vector2(2, -3), Vector2(31, 8), 0.34)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(way * (2.0 - b), b))
		if t < LIES:
			Painted.Ink.draw(self, "file_box_open", 0)
		else:                         # going: the line round it would show through
			SpriteLib.draw_thing(self, "file_box_open")
		draw_set_transform(Vector2.ZERO)

## Shredded paper that comes down everywhere while the machine runs. `on` = false: what is in the air still falls.
class PaperSnow extends Node2D:
	var room: Node
	var on := true
	var bits: Array = []       # [x, y, fall, phase, spin, ground]
	var t := 0.0
	func _process(dt: float) -> void:
		if room == null or not is_instance_valid(room):
			return
		t += dt
		if on and bits.size() < (44 if Settings.effects_full() else 14) and randf() < 0.4:
			bits.append([room.vis_left() + randf() * room.screen_width(), 62.0, randf_range(18, 34), randf() * TAU, randf_range(2, 4),
				randf_range(room.walk_top, room.walk_bot)])
		for b in bits:
			b[1] += b[2] * dt
			b[0] += sin(t * 1.5 + b[3]) * 12.0 * dt
		bits = bits.filter(func(b): return b[1] < b[5])
		queue_redraw()
	func _draw() -> void:
		if SpriteLib.has_thing("paper_scrap"):
			for b in bits:          # strips and curls, some of them nearer than others
				var big := 0.8 + 0.5 * fposmod(b[3] * 7.0, 1.0)
				draw_set_transform(Vector2(b[0], b[1]), sin(t * b[4] + b[3]) * 1.4, Vector2(big, big * (0.35 + 0.65 * absf(cos(t * b[4] + b[3])))))
				SpriteLib.draw_thing(self, "paper_scrap", int(b[3] * 10.0), Painted.Ink.UP, Color(1, 1, 1, 0.95))
			draw_set_transform(Vector2.ZERO)
			return
		for b in bits:
			draw_set_transform(Vector2(b[0], b[1]), sin(t * b[4] + b[3]), Vector2(1.0, 0.3 + 0.7 * absf(cos(t * b[4] + b[3]))))
			draw_rect(Rect2(-2.2, -1.1, 4.4, 2.2), Color(PAPER, 0.85))
		draw_set_transform(Vector2.ZERO)

## One of the three sheets Quill serves: slow, in its own lane. Whoever stands between two lanes or jumps is not served;
## a blow tears it up.
class Sheet extends Node2D:
	const SPEED := 90.0
	const REACH := 300.0
	const DEPTH := 6.5
	var room: Node
	var by: Boss
	var dir := 1
	var raw := 10.0
	var way := 0.0
	func _physics_process(_d: float) -> void:
		if RecordsThings.still(room):
			return
		if room.cutscene or not is_instance_valid(by) or by.dead or by.hp <= 0:
			tear()
			return
		var step := SPEED * Actor.DT
		position.x += dir * step
		way += step
		queue_redraw()
		var p: Player = room.player
		var d := p.position - position
		if absf(d.y) <= 10.0 and p.state == "attack" and p.attack_phase() == 1 and absf(d.x) < 36.0 and signf(-d.x) == float(p.facing):
			Audio.sfx("grab", -6.0)
			tear()
		elif absf(d.x) < 11.0 and absf(d.y) <= DEPTH and p.z < 16.0 and p.is_hittable():
			p.receive_hit(by, {"power": 6, "kb": 70, "hitstun": 16, "sfx": "punch_light", "thrown": true}, raw, dir)
			tear()
		elif way > REACH or position.x < room.edge_west() or position.x > room.edge_east():
			tear()
	func tear() -> void:
		if is_queued_for_deletion():
			return
		room.spawn_directional_debris("scrap_paper", position + Vector2(0, -26), dir, 4, false)
		queue_free()
	func _draw() -> void:
		if SpriteLib.has_thing("writ"):
			RecordsThings.shade(self, Vector2.ZERO, Vector2(10, 3.4), 0.3)
			draw_set_transform(Vector2(0, -26.0 + sin(way * 0.09) * 1.5), 0.16 * sin(way * 0.12) * dir)
			Painted.Ink.draw(self, "writ", int(way / 9.0), Painted.Ink.UP)
			draw_set_transform(Vector2.ZERO)
			return
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.36))
		draw_circle(Vector2.ZERO, 8.0, Color(0, 0, 0, 0.28), true, -1.0, true)
		draw_set_transform(Vector2(0, -26.0 + sin(way * 0.09) * 1.5), 0.16 * sin(way * 0.12) * dir)
		RecordsThings._box(self, Rect2(-7, -9, 14, 18), PAPER)
		for i in 4:
			draw_line(Vector2(-4.5, -5.5 + i * 3.2), Vector2(4.5 if i < 3 else 0.5, -5.5 + i * 3.2), Color(INK, 0.55), 0.8)
		draw_set_transform(Vector2.ZERO)

## Something small in somebody's hand: Quill's envelope (the only white thing in the room), the yellow licence, a slip.
class InHand extends Node2D:
	const PICTURES := {"envelope": "hand_envelope", "slip": "hand_slip", "licence": "hand_licence"}
	var who: Actor
	var kind := "envelope"
	func setup(a: Actor, k: String) -> void:
		who = a
		kind = k
		a.visual.add_child(self)
		_process(0.0)
	func _process(_d: float) -> void:
		if is_instance_valid(who):
			position = who.hand_point() + Vector2(3, -2)
			scale.x = -1.0 if who.visual.scale.x < 0.0 else 1.0          # what is written on it is never mirrored
	func _draw() -> void:
		if SpriteLib.has_thing(PICTURES[kind]):
			if kind == "envelope":
				for i in 8:          # it shines
					draw_circle(Vector2.ZERO, 17.0 - i * 1.4, Color(1, 1, 1, 0.045), true, -1.0, true)
			Painted.Ink.draw(self, PICTURES[kind], 0, Painted.Ink.UP)
			return
		if kind == "envelope":
			draw_circle(Vector2.ZERO, 12.0, Color(1, 1, 1, 0.22), true, -1.0, true)
			RecordsThings._box(self, Rect2(-8, -5.5, 16, 11), Color.WHITE)
			draw_polyline(PackedVector2Array([Vector2(-8, -5.5), Vector2(0, 1), Vector2(8, -5.5)]), Color(INK, 0.6), 0.9, true)
			draw_circle(Vector2(0, 1), 1.9, Color("b3261e"), true, -1.0, true)
		elif kind == "slip":
			RecordsThings._box(self, Rect2(-4, -6, 8, 12), Color(0.93, 0.86, 0.68))
		else:
			RecordsThings._box(self, Rect2(-7, -10, 14, 18), Color(0.96, 0.84, 0.46))
			draw_circle(Vector2(-2.5, -5), 2.0, Color(1.0, 0.97, 0.80), true, -1.0, true)          # a lamp
			draw_polyline(PackedVector2Array([Vector2(0, -2), Vector2(2, -5), Vector2(4.5, -4), Vector2(3, -1), Vector2(3, 1), Vector2(0, 1), Vector2(0, -2)]), Color(INK, 0.75), 0.9, true)
			for i in 2:
				draw_line(Vector2(-4.5, 3.5 + i * 2.2), Vector2(4.5, 3.5 + i * 2.2), Color(INK, 0.5), 0.7)

## The black telephone. On the clerk's desk it is a prop; from here it rings (`rings`), its cord follows the receiver to
## whoever holds it (`to`), and once it lies on the floor (`body`) the cord runs into the shredder (`into`).
class Phone extends Node2D:
	const DESK_Y := 224.0          # where the desk stands (rooms.json)
	var z := 26.0
	var body := false
	var rings := false
	var to: Actor
	var into := Vector2.INF
	var t := 0.0
	func _process(dt: float) -> void:
		t += dt
		if body:
			z = maxf(0.0, z - dt * 90.0)
		queue_redraw()
	func _curve(a: Vector2, b: Vector2, sag: float) -> void:
		var pts := PackedVector2Array()
		if SpriteLib.has_thing("phone_floor"):          # a curly one, like the one that hangs from the desk
			var far := a.distance_to(b)
			var n := clampi(int(far * 2.6), 40, 260)
			for i in n + 1:
				var q := float(i) / n
				pts.append(a.lerp(b, q) + Vector2(0, sag * 4.0 * q * (1.0 - q)) + Vector2.from_angle(q * far * 1.9) * (1.5 if sag > 5.0 else 1.0))
			draw_polyline(pts, INK, 0.9, true)
			return
		for i in 25:
			var k := float(i) / 24.0
			pts.append(a.lerp(b, k) + Vector2(0, sag * 4.0 * k * (1.0 - k) + sin(k * 60.0) * 0.8))
		draw_polyline(pts, INK, 1.6, true)
	func _draw() -> void:
		var at := Vector2(0, -z)
		if to != null and is_instance_valid(to):
			var h := to.hand_point()
			_curve(at + Vector2(0, -4), to.position - position + Vector2(h.x * to.facing, h.y), 14.0)
		if into != Vector2.INF:
			_curve(at + Vector2(6, -3), into - position, 3.0)
		if not body:          # the whole desk, as the room has it: only the receiver is somewhere else
			SpriteLib.draw_thing(self, "desk_phone", 3 if to != null and is_instance_valid(to) else (1 + int(t * 18.0) % 2 if rings else 0), Vector2(0, DESK_Y - position.y))
		elif SpriteLib.has_thing("phone_floor"):
			RecordsThings.shade(self, Vector2(-4, -1), Vector2(21, 5.5), 0.34 * (1.0 - z / 40.0))
			Painted.Ink.draw(self, "phone_floor", 0 if z > 0.0 else [0, 1, 0, 2][int(position.x / 2.4) % 4], at)
			for i in 2:                  # somebody is still talking in it
				var k := fposmod(t * 1.3 + i * 0.5, 1.0)
				draw_arc(at + Vector2(-20, -5), 3.5 + 6.0 * k, PI * 0.95, PI * 1.45, 8, Color(1.0, 0.95, 0.8, 0.75 * (1.0 - k)), 1.0, true)
		else:
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.36))
			draw_circle(Vector2.ZERO, 11.0, Color(0, 0, 0, 0.3), true, -1.0, true)
			draw_set_transform(at + Vector2(0, sin(t * 90.0) * 0.8 if rings else 0.0))
			draw_colored_polygon(PackedVector2Array([Vector2(-10, 0), Vector2(-7, -8), Vector2(7, -8), Vector2(10, 0)]), Color("1c1a22"))
			draw_circle(Vector2(0, -3.5), 3.0, Color("d9cfae"), true, -1.0, true)
			draw_line(Vector2(-9, -10), Vector2(9, -10), Color("0e0c12"), 4.0, true)
			draw_set_transform(Vector2.ZERO)
		if rings:
			for i in 3:
				var k := fposmod(t * 1.8 + i * 0.33, 1.0)
				for s in [-1.0, 1.0]:
					draw_arc(at + Vector2(0, -6), 10.0 + 14.0 * k, -0.6 if s > 0.0 else PI - 0.6, 0.6 if s > 0.0 else PI + 0.6, 10, Color(1.0, 0.93, 0.7, 0.8 * (1.0 - k)), 1.5, true)

## Two bottle-green jackets, folded over the crank at x 820 for as long as the twins work.
class Jackets extends Node2D:
	func _draw() -> void:
		if Painted.Ink.draw(self, "twin_jackets"):
			return
		for i in 2:
			var x := -13.0 + i * 15.0
			RecordsThings._box(self, Rect2(x, -34, 12, 15), GREEN.lightened(0.10 * i))
			draw_polyline(PackedVector2Array([Vector2(x + 2, -34), Vector2(x + 6, -28), Vector2(x + 10, -34)]), Color(PAPER, 0.9), 1.0, true)

## What lies about Quill when he sits: a dozen of his papers and the shoe he has lost.
class Mess extends Node2D:
	func _draw() -> void:
		if SpriteLib.draw_thing(self, "quill_mess"):
			return
		var g := RandomNumberGenerator.new()
		g.seed = 31
		for i in 12:
			var at := Vector2(g.randf_range(-46, 42), g.randf_range(-5, 13))
			draw_set_transform(at, g.randf_range(-0.7, 0.7), Vector2(1.0, 0.5))
			draw_rect(Rect2(-5, -6.5, 10, 13), Color(INK, 0.45))
			draw_rect(Rect2(-4.4, -5.9, 8.8, 11.8), PAPER.darkened(0.06 * (i % 3)))
			for k in 3:
				draw_line(Vector2(-2.8, -3.2 + k * 2.8), Vector2(2.8, -3.2 + k * 2.8), Color(INK, 0.4), 0.7)
		draw_set_transform(Vector2(-27, 9), -0.25)
		draw_colored_polygon(PackedVector2Array([Vector2(-7, 1.5), Vector2(-7, -4), Vector2(-2, -4.5), Vector2(1, -2), Vector2(6, -1.5), Vector2(8, 1.5)]), INK)
		draw_line(Vector2(-6, -4), Vector2(-2.5, -4.2), Color(0.45, 0.32, 0.22), 1.4, true)
		draw_set_transform(Vector2.ZERO)
