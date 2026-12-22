extends RefCounted
## Small things of the evening on the pier that the painted rooms do not have: a row of bulbs coming on, the glow of a breaker
## that waits to be thrown, ladders, a rope, the antenna, a clipboard. Used by crew.gd; all sizes in world units. The pictures
## come out of tools/scenery/things/pier.py; what is drawn with lines and boxes below them is for whoever has none.

const Painted := preload("res://scripts/act4/stall_things.gd")
const UP := Vector2(0, 26.63)        # what is carried was photographed one metre above its foot
const INK := Color("1a1226")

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
	var open := false            # the string of the open fair hangs a little higher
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

	## The line of the painted string over x (bulb_line in tools/scenery/rooms/bw_midway.py): the light sits on its bulbs.
	func line(x: float) -> float:
		var sag := fmod(x, POST) / POST
		sag *= 1.0 - sag
		return top - 4.5 + 18.0 * sag if open else top + (6.0 if x >= 1200.0 and x < 1320.0 else 34.0) * sag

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
				var at := Vector2(x, line(x) + 2.6)
				halo(at, Vector2(14, 14) * sqrt(flash), Color(WARM, 0.34 * level * flash))
				halo(at, Vector2(5, 6) * sqrt(flash), Color(1.0, 0.86, 0.56, 0.8 * level))
				draw_circle(at, 1.7, Color(1.0, 0.90, 0.66, 0.9 * level), true, -1.0, true)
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
		draw_polyline(pts, Color(INK, 0.30), 2.8, true)
		draw_polyline(pts, Color(1.0, 0.80, 0.36, 0.45 + 0.3 * beat), 1.4, true)

	func _chevron(p: Vector2, d: Vector2, a: float) -> void:
		var side := Vector2(-d.y, d.x) * 5.0
		var pts := PackedVector2Array([p - d * 5.0 + side, p, p - d * 5.0 - side])
		for l in [[5.2, Color(INK, 0.8 * a)], [2.8, Color(1.0, 0.84, 0.38, a)]]:      # a round pen, like the lines of the pictures
			draw_polyline(pts, l[1], l[0], true)
			for q in pts:
				draw_circle(q, l[0] * 0.5, l[1], true, -1.0, true)

## A wooden ladder against the arch; `y` is where it stands on the ground. carry(): somebody has it on his shoulder,
## stand(): he puts it up. Four ladders, the very ones that lean there in the picture of the finished arch.
class Ladder extends Node2D:
	const SHOULDER := 31.0
	const WHERE := [896.0, 930.0, 1012.0, 1046.0]
	var which := 0
	var tall := 78.0
	var who: Actor
	var up := 1.0                # 1: it stands, 0: it lies on a shoulder
	var side := 1.0
	var foot := Vector2.ZERO

	static func put(room: Node, x: float, y: float) -> Ladder:
		var l := Ladder.new()
		l.position = Vector2(x, y)
		l.foot = l.position
		l.which = maxi(WHERE.find(x), 0)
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
		if Painted.Ink.draw(self, "crew_ladder", which, Vector2.ZERO, 0.6) if low > 0.0 else SpriteLib.draw_thing(self, "crew_ladder", which):
			return
		for s in [-1.0, 1.0]:
			draw_line(Vector2(s * 7.0, 0), Vector2(s * 5.5, -tall), DARK, 3.6, true)
			draw_line(Vector2(s * 7.0, 0), Vector2(s * 5.5, -tall), WOOD, 2.0, true)
		for i in int(tall / 9.0):
			var y := -5.0 - i * 9.0
			draw_line(Vector2(-6.4, y), Vector2(6.4, y), DARK, 2.8, true)
			draw_line(Vector2(-6.4, y), Vector2(6.4, y), WOOD.lightened(0.12), 1.4, true)

## The rope round one foot of the arch, from the knot to the hands of the one who pulls. let_go(): it lies on the planks.
class Rope extends Node2D:
	const KNOT := Vector2(12.0, -21.0)     # on the painted turns, seen from the foot of the arch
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
		if SpriteLib.has_thing("rope_coil"):
			var c := Coil.new()
			c.position = to + COIL
			room.world_node.add_child(c)
		return r

	func let_go() -> void:
		fallen = true

	func _process(dt: float) -> void:
		if fallen and slack < 1.0:
			slack = minf(1.0, slack + dt * 3.0)
			queue_redraw()

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "rope_turns", 0, a + Vector2(0, 1)):
			_hangs(a + KNOT)
			return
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

	## From the painted knot to his hands and on to the painted coil. Let go, it drops from the knot and lies along the planks.
	func _hangs(knot: Vector2) -> void:
		var coil := b + COIL + Vector2(-7, -5)
		var pull := PackedVector2Array()
		var rest := PackedVector2Array()
		for i in 25:
			var k := i / 24.0
			var taut := knot.lerp(b, k) + Vector2(0, sin(k * PI) * 5.0)
			var down := Vector2(lerpf(knot.x, coil.x, clampf((k - 0.16) / 0.84, 0.0, 1.0)), 0.0)
			down.y = lerpf(knot.y, 4.0, minf(k / 0.16, 1.0)) if k < 0.16 else lerpf(4.0, coil.y + 3.0, (k - 0.16) / 0.84) + sin(k * 17.0) * 2.6 * (1.0 - k)
			pull.append(taut.lerp(down, slack * slack))
			rest.append(b.lerp(coil, k) + Vector2(sin(k * PI) * 7.0, 0))
		if slack < 0.35:
			strand(self, rest)
		strand(self, pull)

	## A laid rope: ink, hemp, and the light on every turn of its strands.
	static func strand(on: CanvasItem, pts: PackedVector2Array) -> void:
		on.draw_polyline(pts, INK, 3.5, true)
		on.draw_polyline(pts, Color(0.70, 0.40, 0.28), 2.4, true)
		var left := 0.0
		for i in pts.size() - 1:
			var d := pts[i + 1] - pts[i]
			var long := d.length()
			d = d / maxf(long, 0.01)
			while left < long:
				var p := pts[i] + d * left
				var n := Vector2(-d.y, d.x) * 0.95
				on.draw_line(p - n - d * 0.7, p + n + d * 0.7, Color(0.95, 0.61, 0.41), 0.9, true)
				left += 2.3
			left -= long

## The rest of the rope at the feet of the one who pulls.
const COIL := Vector2(24.0, 28.5)
class Coil extends Node2D:
	func _draw() -> void:
		draw_texture_rect(Shine.glow(), Rect2(-15, -7, 32, 14), false, Color(0.05, 0.03, 0.08, 0.55))
		SpriteLib.draw_thing(self, "rope_coil")

## Ten feet of antenna on somebody's shoulder. It swings round when he turns: `turn` runs from 1 to -1 and back with him.
class Rod extends Node2D:
	const TIP := Vector2(-3.5, -72.0)      # the red lamp of the one that stands on her back
	const TIPS := [Vector2(75.1, -8.8), Vector2(64.9, -20.5), Vector2(37.1, -28.7), Vector2(-0.2, -30.1), Vector2(-37.5, -28.7), Vector2(-65.0, -20.3), Vector2(-75.3, -8.7)]      # and in the seven views of the one on her shoulder
	var who: Actor
	var turn := 1.0
	var upright := false         # carried up the wheel, on the back
	var _t := 0.0
	var _was := Vector2.ZERO
	var _lamp := Node2D.new()    # apart, for it burns when everything else is dark

	func _init() -> void:
		add_child(_lamp)
		_lamp.draw.connect(_shine)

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
		_t += dt
		turn = move_toward(turn, float(who.facing), dt * 5.0)
		position = Vector2(0, -34.0 - who.z)
		var at := Vector2(who.position.x, who.position.y - who.z)          # it gives a little with every step
		rotation = lerpf(rotation, 0.022 * sin(_t * 9.5) if at.distance_to(_was) > 0.05 else 0.0, minf(1.0, dt * 9.0))
		_was = at
		var d := lerpf(0.2, 1.0, _daylight())
		self_modulate = Color(d, d, d)
		queue_redraw()
		_lamp.queue_redraw()

	## 1 as a rule; next to nothing while the whole pier waits for its lamps.
	func _daylight() -> float:
		var vis = who.room.vis if who.room else null
		return clampf(vis.darkness, 0.0, 1.0) if vis else 1.0

	func _view() -> int:
		return clampi(roundi((1.0 - turn) * 3.0), 0, 6)

	## The lamp on its end: hardly noticed among all the others, the only one before they come on, and high up on the wheel it wants to be seen.
	func _shine() -> void:
		if who == null or not is_instance_valid(who) or not SpriteLib.has_thing("antenna_up" if upright else "antenna"):
			return
		var beat := 0.5 + 0.5 * sin(_t * 4.0)
		var far := 1.0 if upright else lerpf(0.9, 0.3, _daylight())
		var tip: Vector2 = TIP if upright else TIPS[_view()]
		for r in [16.0, 6.0]:
			_lamp.draw_texture_rect(Shine.glow(), Rect2(tip - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(1.0, 0.30, 0.22, (0.35 + 0.55 * beat) * far))

	func _draw() -> void:
		if upright:
			if Painted.Ink.draw(self, "antenna_up", 0, UP, 0.6):
				return
		elif Painted.Ink.draw(self, "antenna", _view(), UP, 0.6):
			return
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

## Otto's clipboard. `up` 1: he holds it out and points with it. `ticks` = men on his list who have signed.
class Clip extends Node2D:
	var who: Actor
	var late := false            # the same list by the light of the open fair
	var ticks := 0:
		set(v):
			ticks = clampi(v, 0, 4)
			queue_redraw()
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
		if Painted.Ink.draw(self, "clipboard_late", 0, UP, 0.5) if late else Painted.Ink.draw(self, "clipboard", ticks, UP, 0.5):
			return
		draw_rect(Rect2(-5, -7, 10, 14), DARK)
		draw_rect(Rect2(-4, -5.4, 8, 11.4), Color(0.95, 0.90, 0.78))
		draw_rect(Rect2(-2, -7.4, 4, 2.6), Color(0.72, 0.74, 0.80))
		for i in 3:
			draw_line(Vector2(-2.8, -2.4 + i * 2.8), Vector2(2.8, -2.4 + i * 2.8), Color(0.45, 0.38, 0.42), 0.8)
