extends RefCounted
## Small things of Kettle Street that nobody has painted: a notice nailed to a door, a board of the fence on its way to the
## stack, the low sun that falls through the gap, two gulls. They draw themselves and go away by themselves.
## They stand in Room.world_node, so whoever is in front of them covers them.

## An Order of Clearance on a door. `lift` is how far above its node (which stands on the ground) it hangs.
class Notice extends Node2D:
	const SIZE := Vector2(15, 20)
	var lift := 47.0
	var age := 0.0
	var off := -1.0          # seconds since it came off; below 0 it still hangs
	var tilt := 0.0

	func _ready() -> void:
		tilt = randf_range(-0.05, 0.05)

	## Torn off, or it simply lets go: it sails to the ground and is gone.
	func fall() -> void:
		if off < 0.0:
			off = 0.0

	func hangs() -> bool:
		return off < 0.0

	func _process(dt: float) -> void:
		age += dt
		if off >= 0.0:
			off += dt
			if off > 1.5:
				queue_free()
		if off >= 0.0 or age < 0.4:
			queue_redraw()

	func _draw() -> void:
		var f := clampf(off / 1.1, 0.0, 1.0) if off >= 0.0 else 0.0
		var s := 1.0 + 0.5 * maxf(0.0, 1.0 - age / 0.14)        # it lands on the door
		var at := Vector2(sin(f * 9.0) * 7.0 * f, -lift + (lift - 3.0) * f * f)
		var a := 1.0 if off < 1.1 else clampf((1.5 - off) / 0.4, 0.0, 1.0)
		draw_set_transform(at, tilt + sin(f * 7.0) * 0.9 * f, Vector2(s, s * (1.0 - 0.55 * f)))
		var r := Rect2(-SIZE * 0.5, SIZE)
		draw_rect(r.grow(1.0), Color(0.13, 0.09, 0.16, 0.85 * a))
		draw_rect(r, Color(0.96, 0.93, 0.83, a))
		draw_rect(Rect2(-5.0, -8.0, 10.0, 2.0), Color(0.20, 0.17, 0.26, a))
		for i in 4:
			draw_rect(Rect2(-5.5, -4.0 + i * 2.6, 11.0 if i < 3 else 6.0, 0.9), Color(0.45, 0.42, 0.50, 0.8 * a))
		draw_circle(Vector2(4.0, 6.5), 2.0, Color(0.72, 0.16, 0.18, a), true, -1.0, true)
		if off < 0.0:
			for c in [Vector2(-6, -8.6), Vector2(6, -8.6), Vector2(-6, 8.6), Vector2(6, 8.6)]:
				draw_circle(c, 0.9, Color(0.35, 0.36, 0.42), true, -1.0, true)

## A board: it leans off the fence at `from` and comes to rest on the stack at `to` (its middle, seen from the node).
class Board extends Node2D:
	const LONG := 60.0
	const WIDE := 8.0
	var from := Vector2(40, -60)
	var to := Vector2(80, -8)
	var turn_from := PI * 0.5
	var turn_to := 0.0
	var secs := 0.8
	var t := 0.0

	func _process(dt: float) -> void:
		if t < secs:
			t += dt
			queue_redraw()

	func _draw() -> void:
		var f := clampf(t / secs, 0.0, 1.0)
		var e := f * f * (3.0 - 2.0 * f)
		draw_set_transform(from.lerp(to, e) + Vector2(0, -26.0 * sin(PI * e)), lerp_angle(turn_from, turn_to, e))
		var r := Rect2(-LONG * 0.5, -WIDE * 0.5, LONG, WIDE)
		draw_rect(r.grow(1.0), Color(0.13, 0.08, 0.12))
		draw_rect(r, Color(0.36, 0.23, 0.20))
		draw_rect(Rect2(r.position, Vector2(LONG, 2.0)), Color(0.80, 0.48, 0.27))        # the sun is on its edge
		for x in [-24.0, 24.0]:
			draw_circle(Vector2(x, 0.5), 1.1, Color(0.16, 0.11, 0.14), true, -1.0, true)

## The sun behind the fence: a hand of light along the street, wider with every board. `to` is how much of it there is.
class LowSun extends Node2D:
	var strength := 0.0
	var to := 0.0
	var reach := 1100.0
	var out := false         # the picture of the street has the light itself by now: fade and go

	func _ready() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = m

	func _process(dt: float) -> void:
		strength = move_toward(strength, 0.0 if out else to, dt * (0.5 if out else 1.4))
		if out and strength <= 0.0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		if strength <= 0.0:
			return
		var near := Color(1.0, 0.62, 0.26, 0.30 * strength)
		var far := Color(1.0, 0.45, 0.20, 0.0)
		var open := 34.0 * strength
		var x := 10.0            # there the fence stands across the road
		# on the ground, and a softer one on the house fronts
		draw_polygon(PackedVector2Array([Vector2(x, 46.0 - open * 0.5), Vector2(reach, 6.0), Vector2(reach, 126.0), Vector2(x, 46.0 + open)]),
			PackedColorArray([near, far, far, near]))
		near.a *= 0.55
		draw_polygon(PackedVector2Array([Vector2(x, -70.0 - open * 0.4), Vector2(reach * 0.7, -120.0), Vector2(reach * 0.7, -6.0), Vector2(x, -34.0 + open * 0.6)]),
			PackedColorArray([near, far, far, near]))

## Two gulls: they come over the fence and are gone over the roofs.
class Gulls extends Node2D:
	var t := 0.0

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()
		if t > 9.0:
			queue_free()

	func _draw() -> void:
		for g in [[0.0, Vector2(-10, -150), 62.0], [0.9, Vector2(-30, -128), 54.0]]:
			var u: float = t - float(g[0])
			if u < 0.0:
				continue
			var at: Vector2 = g[1] + Vector2(u * float(g[2]), -14.0 * u + 9.0 * sin(u * 1.3))
			var w := sin(u * 9.0) * (0.35 + 0.65 * maxf(0.0, sin(u * 1.1)))      # they glide, then beat their wings again
			var tip := 4.0 * w
			var pts := PackedVector2Array([at + Vector2(-9, -tip), at + Vector2(-4, -2.4 - tip * 0.4), at, at + Vector2(4, -2.4 - tip * 0.4), at + Vector2(9, -tip)])
			draw_polyline(pts, Color(0.16, 0.12, 0.20, 0.7), 3.4, true)
			draw_polyline(pts, Color(1.0, 0.97, 0.92), 2.0, true)
