extends RefCounted
## Small things of the evening on the pier that are drawn here because no picture has them: a row of bulbs coming on, the glow
## of a breaker that waits to be thrown, ladders, a rope, the antenna, a clipboard. Used by crew.gd; all sizes in world units.

const WARM := Color(1.0, 0.82, 0.48)
const WOOD := Color(0.60, 0.42, 0.26)
const DARK := Color(0.16, 0.10, 0.12)

## What the things that shine have in common: a soft round light.
class Shine extends Node2D:
	static func glow() -> Texture2D:
		var t := SpriteLib.tex("res://assets/fx2/glow_soft.png")
		return t if t else RoomVisuals._fallback_glow()

	func halo(at: Vector2, r: Vector2, c: Color) -> void:
		draw_texture_rect(glow(), Rect2(at - r, r * 2.0), false, c)

## A stretch of bulbs on its wire. run() lets them come on one after the other from `from_x`, out() puts them all out.
## `stay` = false: only the run is seen and fades again, because the room's own picture shows the lamps from then on.
class Lamps extends Shine:
	const EVERY := 16.0
	const POST := 120.0
	var x0 := 0.0
	var x1 := 0.0
	var top := 126.0
	var stay := true
	var from_x := 0.0
	var secs := 0.5
	var t := 0.0
	var on := false
	var level := 0.0             # how bright the whole stretch is
	var _busy := false

	static func put(room: Node, a: float, b: float, stays: bool = true, lit: bool = false) -> Lamps:
		var l := Lamps.new()
		l.x0 = a
		l.x1 = b
		l.stay = stays
		l.z_index = -10          # over the painted wall, behind everybody
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		l.material = m
		l.on = lit
		l.t = 99.0 if lit else 0.0
		l.level = 1.0 if lit and stays else 0.0
		room.add_child(l)
		return l

	func run(from: float, in_secs: float = 0.5) -> void:
		from_x = from
		secs = maxf(in_secs, 0.05)
		t = 0.0
		on = true
		level = 1.0
		_busy = true

	func out() -> void:
		on = false
		_busy = true

	func _process(dt: float) -> void:
		if not _busy:
			return
		t += dt
		if not on:
			level = move_toward(level, 0.0, dt * 7.0)
			_busy = level > 0.0
		elif t > secs + 0.4:
			if stay:
				_busy = false
			else:
				level = move_toward(level, 0.0, dt * 1.6)
				_busy = level > 0.0
		queue_redraw()

	func _draw() -> void:
		if level <= 0.0:
			return
		var far := maxf(absf(from_x - x0), absf(x1 - from_x))
		var shown := 0.0
		var x := x0 + EVERY * 0.5
		while x < x1:
			var since := t - secs * absf(x - from_x) / maxf(far, 1.0)
			if since > 0.0:
				var flash := 1.0 + 1.4 * maxf(0.0, 1.0 - since / 0.25)      # every bulb jumps a little when it comes on
				var sag := fmod(x, POST) / POST
				var at := Vector2(x, top + 34.0 * sag * (1.0 - sag))
				halo(at, Vector2(13, 13) * sqrt(flash), Color(WARM, 0.34 * level * flash))
				draw_circle(at, 1.5, Color(1.0, 0.95, 0.8, level))
				shown += 1.0
			x += EVERY
		var part := shown * EVERY / maxf(x1 - x0, 1.0)
		halo(Vector2((x0 + x1) * 0.5, 262.0), Vector2((x1 - x0) * 0.62, 74.0), Color(WARM, 0.20 * level * part))

## The breaker that is due: it glows, it hums, and at the edge of the picture an arrow says where it is.
class Due extends Shine:
	var room: Node
	var at := Vector2.ZERO       # the middle of the box
	var foot := Vector2.ZERO
	var t := 0.0
	var finger := 0.0            # 0..1: how far a gloved finger is from switching a lit one off
	var waiting := true          # it wants to be thrown; false: it is on, only the finger is shown

	static func put(r: Node, p: Prop) -> Due:
		var d := Due.new()
		d.room = r
		d.foot = p.position
		d.at = p.position - Vector2(0, clampf(p.cur_height() * 0.6, 14.0, 34.0))
		r.fx_root.add_child(d)
		return d

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()

	func _draw() -> void:
		var beat := 0.5 + 0.5 * sin(t * 5.0)
		if waiting:
			halo(at, Vector2(34, 34) * (1.0 + 0.10 * beat), Color(1.0, 0.76, 0.30, 0.34 + 0.22 * beat))
			halo(at, Vector2(13, 13), Color(1.0, 0.93, 0.70, 0.75))
			var tip := at + Vector2(0, -24.0 - 3.0 * beat)
			_chevron(tip, Vector2(0, 1), 1.0)
			_ground(beat)
		if finger > 0.0:
			draw_arc(at, 15.0, 0.0, TAU, 40, Color(0.08, 0.04, 0.08, 0.6), 4.0, true)
			draw_arc(at, 15.0, -PI * 0.5, -PI * 0.5 + TAU * minf(finger, 1.0), 40, Color(1.0, 0.36, 0.28), 2.6, true)
		if room == null or not is_instance_valid(room):
			return
		var west: float = room.cam_left() + 16.0
		var east: float = room.cam_right() - 16.0
		if (waiting or finger > 0.0) and (at.x < west - 10.0 or at.x > east + 10.0):
			var dir := -1.0 if at.x < west else 1.0
			var edge := Vector2(west if dir < 0.0 else east, 206.0)
			halo(edge, Vector2(20, 26), Color(1.0, 0.76, 0.30, 0.35 + 0.2 * beat))
			for i in 3:
				var k := fposmod(t * 1.6 - i * 0.28, 1.0)
				_chevron(edge + Vector2(-dir * 8.0 + dir * 7.0 * i, 0), Vector2(dir, 0), 0.35 + 0.65 * (1.0 - k))

	func _ground(beat: float) -> void:
		var pts := PackedVector2Array()
		for i in 33:
			pts.append(foot + Vector2(cos(TAU * i / 32.0) * (20.0 + 2.0 * beat), 10.0 + sin(TAU * i / 32.0) * 6.0))
		draw_polyline(pts, Color(1.0, 0.80, 0.36, 0.45 + 0.3 * beat), 1.4, true)

	func _chevron(p: Vector2, d: Vector2, a: float) -> void:
		var side := Vector2(-d.y, d.x) * 5.0
		var pts := PackedVector2Array([p - d * 5.0 + side, p, p - d * 5.0 - side])
		draw_polyline(pts, Color(0.08, 0.04, 0.08, 0.7 * a), 4.6, true)
		draw_polyline(pts, Color(1.0, 0.86, 0.42, a), 2.4, true)

## A wooden ladder against the arch; `y` is where it stands on the ground. carry(): somebody has it on his shoulder,
## stand(): he puts it up.
class Ladder extends Node2D:
	const SHOULDER := 31.0
	var tall := 78.0
	var who: Actor
	var up := 1.0                # 1: it stands, 0: it lies on a shoulder
	var side := 1.0
	var foot := Vector2.ZERO

	static func put(room: Node, x: float, y: float) -> Ladder:
		var l := Ladder.new()
		l.position = Vector2(x, y)
		l.foot = l.position
		room.world_node.add_child(l)
		return l

	func carry(a: Actor) -> void:
		who = a
		up = 0.0
		_process(0.0)

	func stand() -> void:
		who = null

	func _process(dt: float) -> void:
		if is_instance_valid(who):
			side = float(who.facing)
			position = who.position + Vector2(0, 0.6)
			queue_redraw()
		elif up < 1.0:
			up = minf(1.0, up + dt * 3.4)
			position = position.lerp(foot, up)
			queue_redraw()

	func _draw() -> void:
		var low := 1.0 - up
		draw_set_transform_matrix(Transform2D(low * PI * 0.5 * side, Vector2(0, -SHOULDER * low)) * Transform2D(0.0, Vector2(0, tall * 0.5 * low)))
		for s in [-1.0, 1.0]:
			draw_line(Vector2(s * 7.0, 0), Vector2(s * 5.5, -tall), DARK, 3.6, true)
			draw_line(Vector2(s * 7.0, 0), Vector2(s * 5.5, -tall), WOOD, 2.0, true)
		for i in int(tall / 9.0):
			var y := -5.0 - i * 9.0
			draw_line(Vector2(-6.4, y), Vector2(6.4, y), DARK, 2.8, true)
			draw_line(Vector2(-6.4, y), Vector2(6.4, y), WOOD.lightened(0.12), 1.4, true)

## The rope round one foot of the arch, from the knot to the hands of the one who pulls. let_go(): it lies on the planks.
class Rope extends Node2D:
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var slack := 0.0
	var fallen := false

	static func put(room: Node, from: Vector2, to: Vector2) -> Rope:
		var r := Rope.new()
		r.position = Vector2(0, from.y - 1.0)
		r.a = Vector2(from.x, 0)
		r.b = to - r.position
		room.world_node.add_child(r)
		return r

	func let_go() -> void:
		fallen = true

	func _process(dt: float) -> void:
		if fallen and slack < 1.0:
			slack = minf(1.0, slack + dt * 3.0)
			queue_redraw()

	func _draw() -> void:
		var tie := a + Vector2(0, -22.0 * (1.0 - slack))
		var hand := b.lerp(Vector2(b.x - 6.0, 34.0), slack)
		var pts := PackedVector2Array()
		for i in 17:
			var k := i / 16.0
			var p := tie.lerp(hand, k)
			p.y += sin(k * PI) * (5.0 + 5.0 * slack) + sin(k * 19.0) * 3.0 * slack
			pts.append(p)
		draw_polyline(pts, DARK, 3.4, true)
		draw_polyline(pts, Color(0.80, 0.68, 0.46), 1.8, true)
		for i in 3:
			draw_line(tie + Vector2(-9, -3 + i * 3), tie + Vector2(6, -4 + i * 3), Color(0.72, 0.60, 0.40), 1.6, true)

## Ten feet of antenna on somebody's shoulder. It swings round when he turns: `turn` runs from 1 to -1 and back with him.
class Rod extends Node2D:
	var who: Actor
	var turn := 1.0
	var upright := false         # carried up the wheel, on the back

	static func put(a: Actor, up: bool = false) -> Rod:
		var r := Rod.new()
		r.who = a
		r.turn = float(a.facing)
		r.upright = up
		a.add_child(r)
		return r

	func _process(dt: float) -> void:
		if who == null or not is_instance_valid(who):
			return
		turn = move_toward(turn, float(who.facing), dt * 5.0)
		position = Vector2(0, -34.0 - who.z)
		queue_redraw()

	func _draw() -> void:
		var tip := Vector2(turn * 74.0, -9.0 - 8.0 * (1.0 - absf(turn)))
		var tail := Vector2(-turn * 32.0, 3.0)
		if upright:
			tip = Vector2(-5.0, -58.0)
			tail = Vector2(-3.0, 30.0)
		draw_line(tail, tip, DARK, 3.2, true)
		draw_line(tail, tip, Color(0.78, 0.80, 0.86), 1.6, true)
		var d := (tip - tail).normalized()
		var n := Vector2(-d.y, d.x)
		for i in 4:
			var p := tip - d * (4.0 + i * 11.0)
			var w := 5.0 + i * 1.8
			draw_line(p - n * w, p + n * w, DARK, 2.4, true)
			draw_line(p - n * w, p + n * w, Color(0.86, 0.88, 0.92), 1.2, true)

## Otto's clipboard. `up` 1: he holds it out and points with it.
class Clip extends Node2D:
	var who: Actor
	var up := 0.0
	var want := 0.0

	static func put(a: Actor) -> Clip:
		var c := Clip.new()
		c.who = a
		a.add_child(c)
		return c

	func _process(dt: float) -> void:
		if who == null or not is_instance_valid(who):
			return
		if up != want:
			up = move_toward(up, want, dt * 5.0)
			queue_redraw()
		var f := float(who.facing)
		position = Vector2(f * (7.0 + 9.0 * up), -26.0 - 9.0 * up)
		rotation = f * lerpf(0.25, 1.15, up)

	func _draw() -> void:
		draw_rect(Rect2(-5, -7, 10, 14), DARK)
		draw_rect(Rect2(-4, -5.4, 8, 11.4), Color(0.95, 0.90, 0.78))
		draw_rect(Rect2(-2, -7.4, 4, 2.6), Color(0.72, 0.74, 0.80))
		for i in 3:
			draw_line(Vector2(-2.8, -2.4 + i * 2.8), Vector2(2.8, -2.4 + i * 2.8), Color(0.45, 0.38, 0.42), 0.8)
