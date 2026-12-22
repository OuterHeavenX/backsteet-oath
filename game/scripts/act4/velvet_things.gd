extends RefCounted
## What the scenes of velvet.gd need to have drawn by code: things that move or come and go, on top of the painted rooms.
## Each is a Node2D for room.world_node, which sorts by depth. Those with a `mark` follow a LaneHazard, so that they wait
## with it during hit-stop and menus. Most have a photograph (tools/scenery/things/town.py, uptown.py); the lines and boxes
## stand in for it as long as it is missing.

const BRASS := Color(0.86, 0.68, 0.34)
const BRASS_DARK := Color(0.42, 0.29, 0.14)
const BURGUNDY := Color(0.42, 0.10, 0.17)
const CREAM := Color(0.97, 0.93, 0.82)
const WARM := Color(1.0, 0.84, 0.54)

## The plum door of No. 12, its foot at `position`. open: 0 = shut, 0.25 = a hand's breadth, 1 = all the way. Only the open door
## and the light that falls out of it are drawn; the shut one is part of the picture. The painted one has its hinges on the left.
class Door extends Node2D:
	var tw: Tween
	var open := 0.0:
		set(v):
			open = v
			queue_redraw()

	func swing(to: float, secs: float) -> void:
		if tw:
			tw.kill()
		tw = create_tween()
		tw.tween_property(self, "open", to, secs)

	func _draw() -> void:
		if open <= 0.01:
			return
		var w := 28.0 * open
		if SpriteLib.has_thing("door_twelve"):
			var near := Color(WARM, 0.40 * minf(1.0, open * 4.0))
			var far := Color(WARM, 0.0)
			draw_polygon(PackedVector2Array([Vector2(14 - w, 0), Vector2(14, 0), Vector2(17 + 12 * open, 38), Vector2(9 - w * 1.6, 38)]), PackedColorArray([near, near, far, far]))
			SpriteLib.draw_thing(self, "door_twelve", 0 if open < 0.2 else 1 if open < 0.4 else 2 if open < 0.62 else 3 if open < 0.87 else 4)
			return
		draw_rect(Rect2(-14, -64, w, 64), Color(WARM, 0.94))
		draw_rect(Rect2(-14 + w, -64, 2.5, 64), Color(0.24, 0.08, 0.22))
		draw_colored_polygon(PackedVector2Array([Vector2(-14, 0), Vector2(-14 + w, 0), Vector2(-8 + w * 1.7, 34), Vector2(-16 - 10 * open, 34)]), Color(WARM, 0.30))

## A folding gate across one end of the car, seen from the side. shut: 0 = folded away at the back, 1 = right across.
class Gate extends Node2D:
	const DEPTH := 126.0
	const HIGH := 44.0
	var shut := 0.0:
		set(v):
			shut = v
			queue_redraw()

	func _draw() -> void:
		if shut <= 0.02 or SpriteLib.draw_thing(self, "car_gate", ceili(shut * 8.0) - 1):
			return
		var n := 9
		var last := Vector2.ZERO
		for i in n + 1:
			var foot := Vector2(-6.0 + 12.0 * i / n * shut, -DEPTH + DEPTH * i / n * shut)
			for w in [[4.0, BRASS_DARK], [2.0, BRASS]]:
				draw_line(foot, foot - Vector2(0, HIGH), w[1], w[0], true)
				if i > 0:
					draw_line(last, foot - Vector2(0, HIGH), w[1], w[0] * 0.7, true)
					draw_line(last - Vector2(0, HIGH), foot, w[1], w[0] * 0.7, true)
			last = foot

## The other car. Its back and roof stand behind the waiters, its side wall (front = true) hides their legs. The painted one (thing
## "tram") has everything in one picture, waiters too, and passes behind the posts of Nico's own car.
class Car extends Node2D:
	const HALF := 132.0
	var front := false

	func _draw() -> void:
		if not SpriteLib.thing("tram").is_empty():
			if not front:
				SpriteLib.draw_thing(self, "tram")
			return
		if front:
			draw_rect(Rect2(-HALF, -30, HALF * 2.0, 34), BURGUNDY)
			draw_rect(Rect2(-HALF, -32, HALF * 2.0, 4), BRASS)
			draw_rect(Rect2(-HALF, 2, HALF * 2.0, 5), BRASS_DARK)
			for x in [-HALF - 2.0, HALF - 8.0]:
				draw_circle(Vector2(x + 5.0, -18), 15.0, Color(WARM, 0.25), true, -1.0, true)
				draw_circle(Vector2(x + 5.0, -18), 6.0, WARM, true, -1.0, true)
			return
		draw_rect(Rect2(-HALF, -84, HALF * 2.0, 84), Color(0.12, 0.08, 0.13, 0.72))
		for i in 6:
			var x := -HALF + 3.0 + (HALF * 2.0 - 6.0) * i / 5.0
			draw_line(Vector2(x, -84), Vector2(x, 0), BRASS, 3.0, true)
		for i in 22:
			draw_rect(Rect2(-HALF - 6 + i * 12.55, -96, 12.55, 14), CREAM if i % 2 == 0 else BURGUNDY)

## A garden wall with washing over it, as it comes past the car. The dog behind it is a person of his own (velvet.gd).
class Wall extends Node2D:
	var look := 0:                # the painted wall has the dog on it: 0 he looks left, 1 right
		set(v):
			if v != look:
				look = v
				queue_redraw()

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "garden_wall", look):
			return
		draw_rect(Rect2(-110, -30, 220, 30), Color(0.44, 0.27, 0.24))
		draw_rect(Rect2(-114, -34, 228, 6), Color(0.62, 0.47, 0.40))
		for i in 11:
			draw_line(Vector2(-110 + i * 20, -28), Vector2(-110 + i * 20, -2), Color(0.30, 0.18, 0.17), 1.0)
		for x in [-96.0, 100.0]:
			draw_line(Vector2(x, -30), Vector2(x, -86), Color(0.25, 0.18, 0.15), 3.0, true)
		draw_line(Vector2(-96, -84), Vector2(100, -84), Color(0.85, 0.82, 0.76), 1.2, true)
		for r in [[-84, 30, 34, CREAM], [-46, 22, 28, Color(0.72, 0.82, 0.90)], [56, 26, 36, Color(0.90, 0.72, 0.70)]]:
			draw_rect(Rect2(r[0], -84, r[1], r[2]), r[3])

## A silver cloche on its way from the other car to a ring on the floor: it comes down in the tick in which the ring strikes.
class Toss extends Node2D:
	var room: Node
	var mark: LaneHazard
	var from := Vector2.ZERO
	var spr := Sprite2D.new()
	var k := 0.0
	const TURNS := 1.5           # somersaults of the painted one, twelve pictures each

	func throw(r: Node, h: LaneHazard, at: Vector2) -> void:
		room = r
		mark = h
		from = at
		position = Vector2(at.x, h.position.y)
		var info := SpriteLib.weapon_info("cloche")
		spr.texture = info.texture
		spr.scale = Vector2(info.scale, info.scale)
		spr.position = Vector2(0, at.y - h.position.y)
		spr.visible = not SpriteLib.has_thing("cloche")
		add_child(spr)
		room.world_node.add_child(self)

	func _draw() -> void:
		if not spr.visible:
			SpriteLib.draw_thing(self, "cloche", int(k * TURNS * 12.0), spr.position)

	func _process(_dt: float) -> void:
		if not is_instance_valid(mark) or mark.over_now or mark.t > mark.warn:
			if k > 0.9 and is_instance_valid(room):      # not when the mark was taken away before
				room.spawn_debris("debris_metal", position + Vector2(0, -4))
			queue_free()
			return
		k = float(mark.t) / float(maxi(mark.warn, 1))
		var at := from.lerp(mark.position, k)
		position = Vector2(at.x, mark.position.y)
		spr.position.y = at.y - mark.position.y - sin(PI * k) * 64.0
		spr.rotation = k * 9.0
		queue_redraw()

## One row of the fountain when it blows: columns of water at the depth of this node. They rise with the strike of `mark`.
class Spout extends Node2D:
	var mark: LaneHazard
	var xs: Array = []
	var age := -1

	func _physics_process(_dt: float) -> void:
		if age < 0:
			if not is_instance_valid(mark):
				queue_free()
				return
			if mark.t <= mark.warn:
				return
		age += 1
		queue_redraw()
		if age > 44:
			queue_free()

	func _draw() -> void:
		if age < 0:
			return
		var k := minf(age / 7.0, 1.0) * clampf((44.0 - age) / 18.0, 0.0, 1.0)
		if SpriteLib.has_thing("spout"):
			for i in xs.size():
				draw_set_transform(Vector2(xs[i], 0), 0.0, Vector2((0.72 + 0.28 * k) * (-1.0 if i % 2 else 1.0), k * (1.0 + 0.10 * sin(age * 0.7 + i * 2.1))))
				SpriteLib.draw_thing(self, "spout", age / 4 + i, Vector2.ZERO, Color(1, 1, 1, minf(1.0, k * 2.5)))
			draw_set_transform(Vector2.ZERO)
			return
		for i in xs.size():
			var h := (74.0 + 8.0 * sin(age * 0.7 + i * 2.1)) * k
			var x: float = xs[i]
			draw_line(Vector2(x, 0), Vector2(x, -h), Color(0.62, 0.86, 0.96, 0.42), 11.0, true)
			draw_line(Vector2(x, 0), Vector2(x, -h * 0.94), Color(0.90, 0.98, 1.0, 0.75), 4.5, true)
			draw_circle(Vector2(x, -h), 7.0 * k + 1.0, Color(0.94, 0.99, 1.0, 0.62 * k), true, -1.0, true)
			draw_circle(Vector2(x, 0), 9.0 * k + 1.0, Color(0.80, 0.94, 1.0, 0.30 * k), true, -1.0, true)

## A golf ball: it lies on the tee while the lane is marked, then rolls with the front of the mark until x = `stop`. `tock` is
## the sound with which a column stops it.
class Ball extends Node2D:
	var mark: LaneHazard
	var stop := 0.0
	var tock := ""
	var tee := 0.0
	var turn := 0.0

	func _process(_dt: float) -> void:
		if not is_instance_valid(mark) or mark.over_now:
			queue_free()
			return
		var x := tee
		if mark.t > mark.warn:
			x = clampf(mark.front_x(), stop + 5.0, tee)
			if x <= stop + 5.0 and tock != "":
				Audio.sfx(tock, -14.0)
				tock = ""
		turn += (position.x - x) * 0.2
		position = Vector2(x, mark.position.y)
		queue_redraw()

	func _draw() -> void:
		if SpriteLib.has_thing("golf_ball"):
			draw_set_transform(Vector2(1, 0), 0.0, Vector2(1.0, 0.36))
			draw_circle(Vector2.ZERO, 6.0, Color(0.05, 0.03, 0.11, 0.22), true, -1.0, true)
			draw_circle(Vector2.ZERO, 4.4, Color(0.05, 0.03, 0.11, 0.28), true, -1.0, true)
			draw_set_transform(Vector2.ZERO)
			SpriteLib.draw_thing(self, "golf_ball", roundi(turn / TAU * 8.0))
			return
		draw_circle(Vector2(1, 0), 4.6, Color(0, 0, 0, 0.35), true, -1.0, true)
		draw_circle(Vector2(0, -4), 4.6, Color(0.16, 0.13, 0.18), true, -1.0, true)
		draw_circle(Vector2(0, -4), 3.8, Color(0.98, 0.98, 0.96), true, -1.0, true)
		draw_circle(Vector2(cos(turn) * 1.8, -4 - sin(turn) * 1.8), 1.0, Color(0.70, 0.70, 0.74), true, -1.0, true)
