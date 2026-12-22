extends RefCounted
## What moves at the stalls and is not in the painted room: racks of plates, balls, tin ducks, the light on the striker's
## tower and the name on its board, paper stars, the walrus. Everything draws itself and stands still while the game is paused.

const INK := Color(0.07, 0.05, 0.09)
const WOOD := Color(0.45, 0.28, 0.18)
const WOOD_LIGHT := Color(0.66, 0.44, 0.27)
const CHINA := Color(0.96, 0.94, 0.87)
const BLUE := Color(0.36, 0.52, 0.74)
const GOLD := Color(1.0, 0.80, 0.32)
const BEHIND := -12           # above the painted room, below everybody who stands on the boards

## The first of these sounds that is there: some of the fair's own come later than its scenes.
class Clatter:
	static func make(ids: Array, db: float = 0.0) -> void:
		for id in ids:
			if Audio.has_sfx(id):
				Audio.sfx(id, db)
				return

# ================================================================ the bottle stall
## A folding rack with eight plates, standing in a lane. When the last plate has gone it claps up again with eight new ones.
class Rack extends Node2D:
	var room: Node
	var again := 90
	var plates: Array = []               # true = still there
	var falling: Array = []              # [plate, ticks, sideways]
	var rise := 0.0                      # 0 = folded flat on the boards, 1 = up
	var folding := false
	var bare := 0

	static func put(r: Node, at: Vector2, refill: int) -> Rack:
		var k := Rack.new()
		k.room = r
		k.again = refill
		k.position = at
		k._fill()
		r.world_node.add_child(k)
		return k

	func _fill() -> void:
		plates = [true, true, true, true, true, true, true, true]
		bare = 0
		rise = 0.0

	func standing() -> int:
		return plates.count(true)

	## n plates fall, or as many as there are. Returns how many that were.
	func knock(n: int) -> int:
		var there: Array = range(plates.size()).filter(func(i): return plates[i])
		there.shuffle()
		n = mini(n, there.size())
		for i in n:
			plates[there[i]] = false
			falling.append([there[i], -3 * i, randf_range(-0.9, 0.3)])
		return n

	func fold() -> void:
		folding = true

	func _physics_process(_d: float) -> void:
		var was := rise
		rise = move_toward(rise, 0.0 if folding else 1.0, 0.08)
		if folding and rise <= 0.0:
			queue_free()
			return
		if rise >= 1.0 and was < 1.0:
			Clatter.make(["clack", "crate_break"], -10.0)
		for f in falling.duplicate():
			f[1] += 1
			if _way(f).y > -3.0:
				falling.erase(f)
				room.spawn_fx("shard_glass", position + Vector2(_way(f).x, 0), 3.0, null, 22, -1)
		if standing() == 0 and falling.is_empty() and not folding:
			bare += 1
			if bare >= again:
				_fill()
		queue_redraw()

	func _spot(i: int) -> Vector2:
		return Vector2(-13.0 + 8.7 * (i % 4), -7.6 if i < 4 else -18.6)

	func _way(f: Array) -> Vector2:
		var s: float = maxf(f[1], 0.0)
		return _spot(f[0]) + Vector2(f[2] * s, 0.14 * s * s)

	func _dish(at: Vector2, turn: float = 0.0) -> void:
		var squeeze := absf(cos(turn))
		draw_set_transform(at * Vector2(1, rise), 0.0, Vector2(maxf(squeeze, 0.18), maxf(rise, 0.05)))
		draw_circle(Vector2.ZERO, 4.9, INK)
		draw_circle(Vector2.ZERO, 4.3, CHINA)
		draw_arc(Vector2.ZERO, 2.9, 0.0, TAU, 16, BLUE, 0.8, true)

	func _draw() -> void:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.3))
		draw_circle(Vector2.ZERO, 21.0, Color(INK, 0.35))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, maxf(rise, 0.05)))
		for x in [-18.0, 18.0]:
			draw_line(Vector2(x, 0), Vector2(x, -24), INK, 3.6)
			draw_line(Vector2(x, -0.6), Vector2(x, -23.4), WOOD, 2.2)
		for y in [-2.8, -13.8]:
			draw_rect(Rect2(-19.5, y - 0.8, 39.0, 3.4), INK)
			draw_rect(Rect2(-19.0, y - 0.3, 38.0, 2.4), WOOD_LIGHT)
		for i in plates.size():
			if plates[i]:
				_dish(_spot(i))
		for f in falling:
			_dish(_way(f), float(f[1]) * 0.35)
		draw_set_transform(Vector2.ZERO)

## A baseball in the air. The stall moves it with step(), so it waits when the stall waits. Not the engine's projectile: this
## one hurts nobody and breaks nothing.
class Ball extends Node2D:
	var v := Vector2.ZERO                # along the boards, per tick
	var z := 0.0
	var vz := 0.0
	var fall := 0.0
	var shrink := 0.0                    # per tick, for a throw into the depth of a stall
	var t := 0
	var lane := 0
	var struck := false
	var skin: Sprite2D

	static func put(r: Node, at: Vector2, vel: Vector2, height: float) -> Ball:
		var b := Ball.new()
		b.position = at
		b.v = vel
		b.z = height
		var look := SpriteLib.weapon_info("baseball")
		b.skin = Sprite2D.new()
		b.skin.texture = look.texture
		b.skin.scale = Vector2.ONE * float(look.scale)
		b.skin.position.y = -height
		b.add_child(b.skin)
		r.world_node.add_child(b)
		return b

	func step() -> void:
		t += 1
		position += v
		vz -= fall
		z += vz
		skin.position.y = -z
		skin.rotation += 0.3 if v.x >= 0.0 else -0.3
		skin.scale *= 1.0 - shrink
		queue_redraw()

	func _draw() -> void:
		if struck:
			draw_line(Vector2(-v.x * 0.4, -z), Vector2(-v.x * 3.0, -z), Color(1.0, 0.95, 0.75, 0.45), 2.0)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.4))
		draw_circle(Vector2.ZERO, 3.6, Color(INK, 0.35))
		draw_set_transform(Vector2.ZERO)

## A rain of paper stars around `x`. `top` is the upper edge of the picture (a phone cuts some of the sky off).
class Stars extends Node2D:
	const COLS := [Color(1.0, 0.82, 0.35), Color(0.95, 0.45, 0.42), Color(0.98, 0.95, 0.85), Color(0.45, 0.75, 0.82)]
	var bits: Array = []                 # [place, speed, turn, size, colour]
	var t := 0

	static func rain(r: Node, x: float, top: float = 0.0) -> void:
		var s := Stars.new()
		for i in 90:
			s.bits.append([Vector2(x + randf_range(-250, 250), top + randf_range(-170, 30)), randf_range(1.2, 2.3), randf() * TAU, randf_range(3.4, 6.4), COLS[i % COLS.size()]])
		r.fx_root.add_child(s)

	func _physics_process(_d: float) -> void:
		t += 1
		if t > 330:
			queue_free()
			return
		for b in bits:
			b[2] += 0.07
			b[0] += Vector2(sin(b[2]) * 0.7, b[1])
		queue_redraw()

	func _draw() -> void:
		for b in bits:
			if b[0].y > 338.0:
				continue
			var pts := PackedVector2Array()
			for k in 10:
				var a: float = b[2] * 0.6 + TAU * k / 10.0
				pts.append(b[0] + Vector2(cos(a), sin(a) * maxf(absf(cos(b[2])), 0.3)) * float(b[3]) * (1.0 if k % 2 == 0 else 0.45))
			draw_colored_polygon(pts, b[4])

## The walrus on its way from hand to hand: `position` is where somebody stands, `up` how high they hold it.
class Plush extends Node2D:
	var skin := Sprite2D.new()

	static func put(r: Node, at: Vector2, up: float) -> Plush:
		var p := Plush.new()
		p.position = at
		dress(p.skin, 17.0)
		p.skin.position.y = -up
		p.add_child(p.skin)
		r.world_node.add_child(p)
		return p

	static func dress(s: Sprite2D, tall: float) -> void:
		s.texture = SpriteLib.icon("walrus_plush")
		s.scale = Vector2.ONE * (tall / maxf(s.texture.get_height(), 1.0))

## The walrus for the rest of the evening. While Nico stands he has it in both arms (his pose "hold_prize", the picture has the
## walrus in it); on his feet it rides at his side. His rest_pose is the switch: whoever needs his arms sets it to "" and
## back to "hold_prize" afterwards.
class Carried extends Sprite2D:
	const ON_FOOT := ["walk", "run", "jump", "land", "stroll"]
	var who: Actor

	static func give(a: Actor) -> void:
		a.rest_pose = "hold_prize"
		for c in a.get_children():
			if c is Carried:
				return
		var s := Carried.new()
		s.who = a
		Plush.dress(s, 15.0)
		s.visible = false
		a.add_child(s)

	func _process(_d: float) -> void:
		visible = who.rest_pose == "hold_prize" and who.anim in ON_FOOT and who.held == ""
		flip_h = who.facing < 0
		position = Vector2(who.facing * 6.0, -24.0 - who.z)

# ================================================================ the high striker
## The light that runs up and down the tower. `good` is how much of the top rings the bell, for the blow he is making.
class Light extends Node2D:
	const LOW := 212.0                   # the tower in the painted room: just over the pad ..
	const TOP := 138.0                   # .. and just under the bell
	const LAMPS := 13
	var at := 0.0                        # 0 = down at the pad, 1 = at the bell
	var good := 0.25
	var free := true                     # nobody plays: it runs by itself
	var t := 0
	var marks: Array = []                # [height, ticks, did it ring]
	var ring := 0

	static func put(r: Node, x: float) -> Light:
		var l := Light.new()
		l.position.x = x
		l.z_index = BEHIND
		r.add_child(l)
		return l

	func blow(k: float, rang: bool) -> void:
		marks.append([k, 70, rang])
		if rang:
			ring = 50

	func _physics_process(_d: float) -> void:
		if free:
			t += 1
			at = pingpong(t / 60.0, 1.0)
		ring = maxi(ring - 1, 0)
		for m in marks:
			m[1] -= 1
		marks = marks.filter(func(m): return m[1] > 0)
		queue_redraw()

	func _y(k: float) -> float:
		return lerpf(LOW, TOP, k)

	func _draw() -> void:
		draw_line(Vector2(0, LOW + 4), Vector2(0, TOP - 4), Color(INK, 0.8), 9.0)
		draw_line(Vector2(0, _y(1.0 - good)), Vector2(0, TOP - 3), Color(GOLD, 0.45), 9.0)
		for i in LAMPS:
			var k := i / float(LAMPS - 1)
			var on := clampf(1.0 - absf(at - k) * 8.0, 0.0, 1.0)
			var c := GOLD if k >= 1.0 - good else Color(0.95, 0.45, 0.30)
			if on > 0.0:
				draw_circle(Vector2(0, _y(k)), 6.5, Color(c, 0.35 * on))
			draw_circle(Vector2(0, _y(k)), 2.4, c.darkened(0.62 * (1.0 - on)))
		for m in marks:                  # a chalk mark where he hit it
			var a := minf(m[1] / 20.0, 1.0)
			draw_line(Vector2(-10, _y(m[0])), Vector2(10, _y(m[0])), Color(GOLD if m[2] else CHINA, a), 2.0)
		if ring > 0:
			var r := 9.0 + (50 - ring) * 0.5
			draw_arc(Vector2(0, TOP - 10), r, 0.0, TAU, 28, Color(GOLD, ring / 50.0), 2.0, true)
			draw_circle(Vector2(0, TOP - 10), 8.0, Color(GOLD, 0.5 * ring / 50.0))

## The champion's name on the board beside the tower.
class Board extends Node2D:
	static func put(r: Node, at: Vector2) -> void:
		for c in r.get_children():
			if c is Board:
				return
		var b := Board.new()
		b.position = at
		b.z_index = BEHIND
		var l := UIKit.heading("NICO", CHINA)
		l.scale = Vector2(0.75, 0.75)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.size = Vector2(48, 16)
		l.position = Vector2(-18, -7)
		b.add_child(l)
		r.add_child(b)

	func _draw() -> void:
		draw_rect(Rect2(-20, -9, 40, 17), INK)
		draw_rect(Rect2(-19, -8, 38, 15), WOOD)
		draw_rect(Rect2(-17, -6, 34, 11), Color(0.13, 0.17, 0.16))

# ================================================================ the ducks
## Tin ducks going round. A duck that was hit lies on its back until up_again().
class Ducks extends Node2D:
	const FROM := 1132.0
	const TO := 1342.0
	const GAP := 42.0
	const PACE := 0.77                   # per tick
	const HEIGHT := 166.0
	var shift := 0.0
	var flat := {}                       # duck -> ticks since it was hit
	var waking := 0

	static func put(r: Node) -> Ducks:
		var d := Ducks.new()
		d.z_index = BEHIND
		r.add_child(d)
		return d

	func count() -> int:
		return int((TO - FROM) / GAP)

	func x_of(i: int) -> float:
		return FROM + fposmod(i * GAP + shift, TO - FROM)

	func y_of(i: int) -> float:
		return HEIGHT + sin(x_of(i) * 0.075) * 5.0

	## The duck a ball at `x` meets (-1 = the wall).
	func at(x: float, reach: float) -> int:
		for i in count():
			if not flat.has(i) and absf(x_of(i) - x) <= reach:
				return i
		return -1

	func up_again() -> void:
		waking = 1

	func _physics_process(_d: float) -> void:
		shift += PACE
		for i in flat:
			flat[i] += 1
		if waking > 0:
			waking += 1
			if waking % 24 == 0:             # one after the other, as if nothing had happened
				if flat.is_empty():
					waking = 0
				else:
					flat.erase(flat.keys()[0])
					Clatter.make(["tin_hit", "metal_clang"], -18.0)
		queue_redraw()

	func _draw() -> void:
		draw_line(Vector2(FROM - 6, HEIGHT + 13), Vector2(TO + 6, HEIGHT + 13), Color(INK, 0.7), 4.0)
		for i in count():
			var x := x_of(i)
			var seen := clampf(minf(x - FROM, TO - x) / 10.0, 0.0, 1.0)      # out of one end of the track, in at the other
			var down := clampf(float(flat.get(i, 0)) / 7.0, 0.0, 1.0)
			draw_set_transform(Vector2(x, y_of(i) + 9.0 * down), 0.0, Vector2(1.0, lerpf(1.0, 0.22, down)))
			for c in [[1.4, Color(INK, seen)], [0.0, Color(0.93, 0.76, 0.32, seen)]]:
				draw_colored_polygon(PackedVector2Array([Vector2(-11 - c[0], -5 - c[0]), Vector2(-3, -3 - c[0]), Vector2(-4, 6 + c[0])]), c[1])
				draw_circle(Vector2(0, 1), 7.0 + c[0], c[1])
				draw_circle(Vector2(6, -7), 4.4 + c[0], c[1])
			draw_colored_polygon(PackedVector2Array([Vector2(9.5, -9), Vector2(15, -6.5), Vector2(9.5, -5)]), Color(0.88, 0.38, 0.22, seen))
			draw_circle(Vector2(7.2, -8), 1.1, Color(INK, seen))
			draw_arc(Vector2(-1, 1), 4.0, 0.3, 2.6, 8, Color(0.62, 0.45, 0.16, seen), 1.2)
		draw_set_transform(Vector2.ZERO)
