extends RefCounted
## What the side jobs uptown need and no picture has: Odette's four lamps on four sills, the removal van and what comes out of it, a
## piano, a heap of brass and what becomes of it, the cleaners' table. The foot of a thing is its position. Most of them have been
## photographed (tools/scenery/things/town.py); what is drawn here in lines and boxes stands in for them as long as a picture is
## missing. Used by jobs_town.gd.

const BRASS := Color(0.86, 0.66, 0.28)
const BRASS_LIGHT := Color(1.0, 0.88, 0.56)
const BRASS_DARK := Color(0.50, 0.34, 0.12)
const WOOD := Color(0.52, 0.32, 0.20)
const WOOD_DARK := Color(0.32, 0.18, 0.13)
const DARK := Color(0.10, 0.09, 0.13)

## Puts a thing into the room: among the people (sorted by its foot), or flat on the wall or the ground behind them all.
static func put(room: Node, thing: Node2D, at: Vector2, flat: bool = false, tint: bool = true) -> Node2D:
	thing.position = at
	if flat:
		thing.z_index = -10
		room.add_child(thing)
	else:
		room.world_node.add_child(thing)
	if tint and not (thing is Sketch and thing.painted()):
		thing.modulate = room.light_at(at)
	return thing

class Sketch extends "res://scripts/act4/crew_things.gd".Shine:
	const LATE := "a4_bell_out & !act4_done"      # lobby.gd: the hours in which the tower sleeps

	## The name of its picture. The light of its room is in there already, so it takes no tint.
	func picture() -> String:
		return ""

	func painted() -> bool:
		return picture() != "" and SpriteLib.has_thing(picture())

	func _ready() -> void:
		if painted():
			modulate = Color.WHITE

	## Some things have a second picture for the light after hours.
	func by_hour(id: String) -> String:
		return id + "_late" if SpriteLib.has_thing(id + "_late") and GameState.check(LATE) else id

	## The soft shadow under a painted thing: the cut-out has none.
	func shade(c: Vector2, r: Vector2, a: float = 0.32) -> void:
		var n := 16 if r.x > 40.0 else 8       # a wide one would show its rings
		for i in n:
			oval(c, r * (1.0 - 0.52 * i / n), Color(0.05, 0.03, 0.11, a * 1.44 / n))

	## A breath of steam.
	func puff(c: Vector2, r: float, a: float) -> void:
		halo(c, Vector2(r, r) * 1.7, Color(1, 1, 1, a))

	func oval(c: Vector2, r: Vector2, col: Color) -> void:
		var pts := PackedVector2Array()
		var n := 40 if r.x > 40.0 else 22
		for i in n:
			pts.append(c + Vector2(cos(TAU * i / n) * r.x, sin(TAU * i / n) * r.y))
		draw_colored_polygon(pts, col)

	func box(x0: float, y0: float, x1: float, y1: float, col: Color) -> void:
		draw_rect(Rect2(x0, y0, x1 - x0, y1 - y0), col)

	func poly(p: Array, col: Color) -> void:
		draw_colored_polygon(PackedVector2Array(p), col)

	func wire(p: Array, col: Color, w: float = 1.2) -> void:
		draw_polyline(PackedVector2Array(p), col, w, true)

# ================================================================ velvet1
## One of Odette's lamps on its sill. No two match.
class Lamp extends Sketch:
	var kind := 0                # 0 the goose, 1 the fringe, 2 the bent neck, 3 the ship in a bottle
	var lit := false
	var level := 0.0
	const WINDOW := [5.475, -5.4, 4.17, -9.17]      # from where he stands to the middle of the window behind which it burns

	## A whole window with the lamp in it, exactly over the one in the room's picture. 0 dark, 1 lit.
	func picture() -> String:
		return ["lamp_goose", "lamp_fringe", "lamp_reader", "lamp_bottle"][kind]

	func _process(dt: float) -> void:
		var to := 1.0 if lit else 0.0
		if level != to:
			level = move_toward(level, to, dt * 4.0)
			queue_redraw()

	func _draw() -> void:
		if painted():
			var at := Vector2(WINDOW[kind], 0)
			halo(at + Vector2(0, -14), Vector2(34, 34), Color(1.0, 0.80, 0.45, 0.42 * level))
			SpriteLib.draw_thing(self, picture(), 0, at)
			SpriteLib.draw_thing(self, picture(), 1, at, Color(1, 1, 1, level))
			halo(at + Vector2(0, -10), Vector2(20, 20), Color(1.0, 0.86, 0.55, 0.20 * level))
			return
		if level > 0.0:
			halo(Vector2(0, -9), Vector2(36, 28), Color(1.0, 0.80, 0.45, 0.42 * level))
		var warm := Color(0.45, 0.36, 0.30).lerp(Color(1.0, 0.92, 0.66), level)
		match kind:
			0:
				oval(Vector2(-1, -4.6), Vector2(5.6, 3.6), BRASS)
				oval(Vector2(-1.4, -4.8), Vector2(3.4, 2.1), warm)
				wire([Vector2(3.2, -6), Vector2(4.8, -9), Vector2(4.2, -12.4)], BRASS, 2.0)
				draw_circle(Vector2(4.6, -13), 1.9, BRASS_LIGHT)
				poly([Vector2(6, -13.6), Vector2(9, -12.6), Vector2(6, -12)], BRASS_DARK)
				box(-3, -1.2, 2, 0, BRASS_DARK)
			1:
				box(-0.7, -7, 0.7, -1, WOOD_DARK)
				oval(Vector2(0, -0.8), Vector2(3.6, 1.1), WOOD_DARK)
				poly([Vector2(-3, -15), Vector2(3, -15), Vector2(6.4, -7.6), Vector2(-6.4, -7.6)], Color(0.72, 0.26, 0.30).lerp(Color(1.0, 0.62, 0.42), level))
				for i in 11:
					draw_line(Vector2(-6.2 + i * 1.24, -7.6), Vector2(-6.2 + i * 1.24, -5.2), BRASS_LIGHT, 0.6, true)
			2:
				oval(Vector2(-2, -0.9), Vector2(4.0, 1.3), Color(0.20, 0.36, 0.34))
				wire([Vector2(-2, -1), Vector2(-3.6, -8), Vector2(0, -13), Vector2(3.6, -12)], Color(0.24, 0.44, 0.40), 1.4)
				poly([Vector2(2, -14), Vector2(5.4, -12.4), Vector2(7.2, -7.4), Vector2(0.4, -9.4)], Color(0.24, 0.46, 0.42))
				draw_line(Vector2(1.0, -9.0), Vector2(6.8, -7.2), warm, 1.6, true)
			3:
				oval(Vector2(-1, -4.6), Vector2(6.6, 3.7), Color(0.60, 0.80, 0.82, 0.55).lerp(Color(1.0, 0.92, 0.70, 0.75), level))
				box(5, -5.6, 9, -3.6, Color(0.60, 0.80, 0.82, 0.6))
				box(8.6, -5.8, 10, -3.4, WOOD)
				poly([Vector2(-4.6, -3.6), Vector2(2.6, -3.6), Vector2(1.4, -2.2), Vector2(-3.4, -2.2)], WOOD_DARK)
				poly([Vector2(-0.8, -7.4), Vector2(-0.8, -4), Vector2(-3.8, -4)], Color(0.97, 0.94, 0.86))
				poly([Vector2(-0.4, -7.0), Vector2(-0.4, -4), Vector2(2.2, -4)], Color(0.90, 0.86, 0.76))
				box(-6, -1.2, 5, 0, WOOD_DARK)

# ================================================================ velvet3
## The removal van along the kerb, its open tail to the west. `held`: the gloves are at it and nobody carries, the lights blink.
class Van extends Sketch:
	const FOOT := Rect2(-64, -34, 128, 34)       # the ground it takes, from its position
	const SIDE := Color(0.93, 0.87, 0.72)
	const RED := Color(0.72, 0.25, 0.20)
	const LAMPS := [Vector2(-53.6, -27.5), Vector2(69, -43.3)]      # of the painted one: tail and front
	const LEFT := [0.78, 0.52, 0.28, 0.14]       # more than this: frame 0 (up to the roof), 1, 2, 3 (only the piano); then blankets and the cat
	var held := false
	var full := 1.0              # how much is still inside
	var t := 0.0

	func picture() -> String:
		return "van"

	## The painted ramp and the far door, which stands open, are things of their own, each sorted by its own foot: people walk
	## in front of them and behind them. The shadow lies under everybody.
	func _ready() -> void:
		super()
		if painted():
			y_sort_enabled = true
			for row in [["van_ramp", Vector2(-88, -11)], ["van_leaf", Vector2(-96, -17)]]:
				var part := Part.new()
				part.id = row[0]
				part.position = row[1]
				add_child(part)
			var under := Part.new()
			under.z_index = -10
			add_child(under)

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()

	func _blink(at: Vector2) -> void:
		halo(at, Vector2(17, 13), Color(1.0, 0.56, 0.16, 0.85))
		draw_circle(at, 2.0, Color(1.0, 0.86, 0.50), true, -1.0, true)

	func _draw() -> void:
		if painted():
			var inside := 0
			while inside < LEFT.size() and full <= LEFT[inside]:
				inside += 1
			SpriteLib.draw_thing(self, "van", inside)
			if held and fmod(t, 0.7) < 0.38:
				for at in LAMPS:
					_blink(at)
			return
		oval(Vector2(-4, -1), Vector2(78, 6), Color(0, 0, 0, 0.34))
		poly([Vector2(-80, -15), Vector2(-64, -12), Vector2(-88, 0), Vector2(-106, 0)], WOOD)             # the ramp
		wire([Vector2(-80, -15), Vector2(-106, 0)], WOOD_DARK, 1.0)
		poly([Vector2(-64, -68), Vector2(-80, -62), Vector2(-80, -14), Vector2(-64, -11)], DARK)          # the hold
		for i in 3:
			if full > i * 0.32:
				var y := -14.0 - i * 13.0
				poly([Vector2(-78, y - 11), Vector2(-66, y - 11), Vector2(-66, y + 1), Vector2(-78, y)], [WOOD, Color(0.36, 0.46, 0.56), Color(0.60, 0.46, 0.30)][i])
		poly([Vector2(-80, -62), Vector2(-92, -57), Vector2(-92, -18), Vector2(-80, -14)], SIDE.darkened(0.25))
		box(-64, -68, 32, -12, SIDE)
		box(-64, -68, 32, -64, SIDE.lightened(0.35))
		box(-64, -36, 32, -30, RED)
		box(-64, -28, 32, -26, RED)
		box(-62, -62, -46, -15, SIDE.darkened(0.10))              # the other door, folded back along its side
		draw_rect(Rect2(-62, -62, 16, 47), SIDE.darkened(0.35), false, 0.9)
		box(-50, -42, -48, -36, DARK)
		poly([Vector2(32, -52), Vector2(47, -52), Vector2(59, -35), Vector2(68, -31), Vector2(68, -12), Vector2(32, -12)], RED)
		poly([Vector2(36, -48), Vector2(46, -48), Vector2(55, -35), Vector2(36, -35)], Color(0.55, 0.70, 0.80))
		poly([Vector2(38, -48), Vector2(42, -48), Vector2(44, -35), Vector2(38, -35)], Color(0.82, 0.92, 0.96))
		draw_line(Vector2(34, -52), Vector2(34, -13), RED.darkened(0.35), 0.9, true)
		box(64, -26, 69, -21, Color(1.0, 0.94, 0.74))
		box(-66, -12, 70, -8.5, Color(0.17, 0.16, 0.20))
		for x in [-42.0, 48.0]:
			draw_circle(Vector2(x, -8), 9.4, Color(0.11, 0.11, 0.14))
			draw_circle(Vector2(x, -8), 4.8, Color(0.70, 0.72, 0.76))
			draw_circle(Vector2(x, -8), 1.6, Color(0.30, 0.31, 0.36))
		if held and fmod(t, 0.7) < 0.38:
			for x in [-63.0, 67.0]:
				_blink(Vector2(x, -15))

	## The ramp or the open door (sorted by its own foot, drawn from the van's), or the shadow of it all.
	class Part extends Sketch:
		var id := ""

		func _draw() -> void:
			if id != "":
				SpriteLib.draw_thing(self, id, 0, -position)
				return
			shade(Vector2(-84, -4), Vector2(24, 5), 0.24)
			draw_set_transform(Vector2(6, -14), -0.13)
			shade(Vector2.ZERO, Vector2(80, 14), 0.46)
			draw_set_transform(Vector2.ZERO)

## What one person carries, at the height of the hands.
class Load extends Sketch:
	const KINDS := ["chair", "box", "cage", "lamp", "case", "rug", "clock", "cactus", "fish"]
	var kind := "chair":
		set(k):
			kind = k
			queue_redraw()

	func picture() -> String:
		return "load"

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "load", KINDS.find(kind)):
			return
		match kind:
			"chair":
				for x in [-5.0, 4.0]:
					box(x, -2, x + 1.3, 9, WOOD_DARK)
				box(-6, -4, 6, -1.4, WOOD)
				box(4.2, -16, 5.8, -3, WOOD)
				box(-5.4, -16, -3.8, -3, WOOD_DARK)
				box(-5, -15, 5.4, -12, WOOD)
			"box", "clock", "cactus", "fish":
				box(-8, -8, 8, 5, Color(0.70, 0.54, 0.36))
				box(-1.4, -8, 1.4, 5, Color(0.84, 0.74, 0.56))
			"cage":
				box(-6, 4, 6, 6, BRASS_DARK)
				draw_arc(Vector2(0, -5), 6.0, PI, TAU, 16, BRASS, 1.0, true)
				for i in 5:
					draw_line(Vector2(-6.0 + i * 3.0, -5.0 - sqrt(maxf(0.0, 36.0 - pow(-6.0 + i * 3.0, 2)))), Vector2(-6.0 + i * 3.0, 4), BRASS, 0.7, true)
				draw_arc(Vector2(0, -13), 1.8, 0, TAU, 12, BRASS, 0.8, true)
				oval(Vector2(0, 0.6), Vector2(2.6, 1.8), Color(0.98, 0.84, 0.26))
				draw_circle(Vector2(2.0, -1.0), 1.3, Color(0.98, 0.84, 0.26))
			"lamp":
				box(-0.7, -14, 0.7, 9, BRASS_DARK)
				oval(Vector2(0, 9), Vector2(4, 1.2), BRASS_DARK)
				poly([Vector2(-3, -23), Vector2(3, -23), Vector2(6.5, -14), Vector2(-6.5, -14)], Color(0.36, 0.56, 0.44))
			"case":
				box(-8, -6, 8, 4, Color(0.42, 0.24, 0.22))
				box(-8, -2, 8, -0.8, BRASS)
				draw_arc(Vector2(0, -6), 2.4, PI, TAU, 10, WOOD_DARK, 1.2, true)
			"rug":
				box(-15, -5, 15, 2, Color(0.56, 0.22, 0.26))
				oval(Vector2(15, -1.5), Vector2(1.8, 3.6), Color(0.86, 0.70, 0.50))
				draw_arc(Vector2(15, -1.5), 1.6, 0, TAU, 12, WOOD_DARK, 0.6, true)

## Mr. Osei's piano on its little wheels.
class Piano extends Sketch:
	var t := 0.0

	func picture() -> String:
		return "piano_dolly"

	func _process(dt: float) -> void:
		t += dt
		if painted():
			queue_redraw()

	func _draw() -> void:
		if painted():
			shade(Vector2(0, -3), Vector2(31, 5), 0.42)
			var x := position.x                          # small wheels, old paving
			draw_set_transform(Vector2(0, -0.5 * absf(sin(x * 0.21))), 0.007 * sin(x * 0.13))
			SpriteLib.draw_thing(self, "piano_dolly")
			halo(Vector2(-16.3, -43), Vector2(11, 11) * (1.0 + 0.12 * sin(t * 9.0) * sin(t * 5.3)), Color(1.0, 0.78, 0.40, 0.50))      # the one that burns
			draw_set_transform(Vector2.ZERO)
			return
		oval(Vector2(0, 0), Vector2(28, 3.4), Color(0, 0, 0, 0.32))
		for x in [-20.0, 20.0]:
			draw_circle(Vector2(x, -2), 2.4, DARK)
		box(-25, -6, 25, -3.6, WOOD_DARK)
		box(-23, -38, 23, -6, Color(0.36, 0.16, 0.12))
		box(-25, -40, 25, -37, Color(0.52, 0.26, 0.18))
		box(-20, -34, 20, -25, Color(0.44, 0.20, 0.15))
		box(-24, -23, 24, -19, Color(0.52, 0.26, 0.18))
		box(-21, -22.4, 21, -20, Color(0.96, 0.94, 0.88))
		for i in 13:
			if not i % 7 in [2, 6]:
				box(-19.6 + i * 3.1, -22.4, -18.2 + i * 3.1, -21, DARK)
		for x in [-9.0, 9.0]:
			draw_line(Vector2(x, -30), Vector2(x, -26), BRASS_LIGHT, 1.2, true)

## A pram and a bicycle: somebody lives here. Only until the room's own picture has them.
class Moved extends Sketch:
	func picture() -> String:
		return "moved_pram"

	func _draw() -> void:
		if painted():
			shade(Vector2(-4, -3), Vector2(31, 5))
			shade(Vector2(-150, -3), Vector2(31, 5))
			SpriteLib.draw_thing(self, "moved_pram")
			SpriteLib.draw_thing(self, "moved_bike", 0, Vector2(-149, 0))      # between two doors
			return
		for x in [-6.0, 7.0]:
			draw_arc(Vector2(x, -4), 4.0, 0, TAU, 20, DARK, 1.2, true)
		poly([Vector2(-11, -17), Vector2(11, -17), Vector2(8, -8), Vector2(-8, -8)], Color(0.24, 0.34, 0.52))
		draw_colored_polygon(PackedVector2Array([Vector2(-1, -17), Vector2(-1, -27), Vector2(-7, -25), Vector2(-11, -17)]), Color(0.32, 0.44, 0.64))
		wire([Vector2(11, -17), Vector2(17, -23)], BRASS, 1.3)
		var b := Vector2(-116, 0)
		for x in [-11.0, 11.0]:
			draw_arc(b + Vector2(x, -8), 8.0, 0, TAU, 26, DARK, 1.3, true)
		wire([b + Vector2(-11, -8), b + Vector2(-5, -19), b + Vector2(7, -19), b + Vector2(0, -8), b + Vector2(-11, -8)], Color(0.80, 0.30, 0.22), 1.6)
		wire([b + Vector2(0, -8), b + Vector2(-6, -21), b + Vector2(-9, -21)], Color(0.80, 0.30, 0.22), 1.6)
		wire([b + Vector2(11, -8), b + Vector2(6.4, -22), b + Vector2(11, -24)], Color(0.80, 0.30, 0.22), 1.6)

## The notes that come out of an upper window. The wrong one falls down.
class Notes extends Sketch:
	var up: Array = []           # [age, side, wrong]

	func sing(wrong: bool) -> void:
		up.append([0.0, randf_range(-7.0, 7.0), wrong])

	func _process(dt: float) -> void:
		for n in up:
			n[0] += dt
		up = up.filter(func(n): return n[0] < 1.8)
		queue_redraw()

	func _draw() -> void:
		for n in up:
			var k: float = n[0] / 1.8
			var at := Vector2(n[1] + sin(k * 7.0) * 3.0, -30.0 * k)
			var col := Color(1.0, 0.94, 0.72, 1.0 - k * k)
			if n[2]:
				at = Vector2(n[1] + 16.0 * k, -10.0 * sin(k * PI) + 34.0 * k * k)
				col = Color(1.0, 0.45, 0.36, 1.0 - k * k)
			draw_set_transform(at, 0.9 * k if n[2] else 0.12 * sin(k * 9.0), Vector2.ONE * 1.6)
			for look in [[Color(0.10, 0.07, 0.15, col.a), 0.8], [col, 0.0]]:      # ink around it, like everything here
				var fat: float = look[1]
				oval(Vector2.ZERO, Vector2(2.6 + fat, 1.9 + fat), look[0])
				wire([Vector2(2.2, -0.4), Vector2(2.2, -8.4), Vector2(3.4, -6.6), Vector2(5.4, -5.4), Vector2(5.0, -3.4)], look[0], 1.1 + fat * 2.0)
				draw_circle(Vector2(5.0, -3.4), 0.55 + fat, look[0], true, -1.0, true)
				draw_circle(Vector2(2.2, -8.4), 0.55 + fat, look[0], true, -1.0, true)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## A piano upstairs, as long as there is no recording of it: one struck bell, low, a note at a time.
class Keys extends Node:
	const VOICE := "res://assets/audio/sfx/lift_bell.ogg"
	var voices: Array = []
	var turn := 0

	func _ready() -> void:
		for i in 4:
			var p := AudioStreamPlayer.new()
			p.bus = "SFX"
			if ResourceLoader.exists(VOICE):
				p.stream = load(VOICE)
			add_child(p)
			voices.append(p)

	func strike(semitones: float, db: float = -7.0) -> void:
		var p: AudioStreamPlayer = voices[turn % voices.size()]
		turn += 1
		if p.stream and Audio.unlocked:
			p.pitch_scale = pow(2.0, (semitones - 10.0) / 12.0)
			p.volume_db = db
			p.play()

# ================================================================ velvet4
## Two hundred yards of brass strip, taken up and thrown down beside the stoop.
class Heap extends Sketch:
	var t := 0.0

	func picture() -> String:
		return "heap"

	func _process(dt: float) -> void:
		t += dt
		queue_redraw()

	func _draw() -> void:
		if painted():
			shade(Vector2(2, -3), Vector2(40, 7), 0.40)
			SpriteLib.draw_thing(self, "heap")
			_glint()
			return
		oval(Vector2(0, 0), Vector2(34, 6), Color(0, 0, 0, 0.32))
		for i in 15:
			var w := 30.0 - (i * 5) % 13
			var h := 5.0 + (i * 7) % 16
			var x := -6.0 + (i * 11) % 13
			var pts := []
			for k in 9:
				var a := PI * k / 8.0
				pts.append(Vector2(x - cos(a) * w, -sin(a) * h - 0.6 * i * 0.4))
			wire(pts, [BRASS_DARK, BRASS, BRASS_LIGHT][i % 3], 1.8 if i % 3 == 0 else 1.3)
		wire([Vector2(24, -2), Vector2(38, -9), Vector2(44, -7)], BRASS, 1.4)
		wire([Vector2(-22, -4), Vector2(-39, -1)], BRASS_LIGHT, 1.2)
		_glint()

	func _glint() -> void:
		var k := fmod(t, 3.2)
		if k < 0.5:
			halo(Vector2(-8.0 + k * 40.0, -15), Vector2(12, 9), Color(1.0, 0.92, 0.62, 0.8 * sin(k * TAU)))

## Twelve numbers on twelve houses, cut out of the line. No two the same size. The middle of the lower edge of each: on the doors,
## and hers, the biggest, on the bricks under her window (the door is full of advice).
class Numbers extends Sketch:
	const SPOTS := [Vector2(197.5, 165), Vector2(308.5, 163), Vector2(534.5, 166), Vector2(723.5, 164), Vector2(808.5, 168), Vector2(1043.5, 204),
		Vector2(1078, 167), Vector2(1161, 168.5), Vector2(1245, 167), Vector2(1328, 168.5), Vector2(1411, 167.5), Vector2(1495, 166)]
	const SIZES := [15.0, 11.0, 18.0, 12.5, 16.0, 21.0, 10.0, 17.0, 13.0, 19.0, 14.0, 9.0]

	func picture() -> String:
		return "number"

	func _draw() -> void:
		if painted():
			for i in SPOTS.size():
				for look in [[Vector2(0.8, 1.1), Color(0.08, 0.05, 0.14, 0.6)], [Vector2.ZERO, Color(1.16, 1.12, 1.04)]]:
					draw_set_transform(SPOTS[i] + look[0], [-0.05, 0.03, 0.0, 0.06][i % 4])
					SpriteLib.draw_thing(self, "number", i, Vector2.ZERO, look[1])
			draw_set_transform(Vector2.ZERO)
			return
		var f: Font = UIKit.font_big
		if f == null:
			return
		for i in SPOTS.size():
			var s: float = SIZES[i] / 48.0
			var word := str(i * 2 + 2)
			var at: Vector2 = SPOTS[i] - Vector2(SIZES[i] * 0.3 * word.length(), 0)
			for shift in [[Vector2(0.9, 1.1), Color(0.10, 0.07, 0.05, 0.7)], [Vector2(-0.4, -0.5), BRASS_LIGHT], [Vector2.ZERO, BRASS]]:
				draw_set_transform(at + shift[0], [-0.05, 0.03, 0.0, 0.06][i % 4], Vector2(s, s))
				draw_string(f, Vector2.ZERO, word, HORIZONTAL_ALIGNMENT_LEFT, -1, 48, shift[1])
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## One to ten in solid brass in the pavement, with the old chalk still inside.
class Hopscotch extends Sketch:
	const W := 14.0
	const D := 9.0
	const CELLS := [[0, 0.5], [1, 0.5], [2, 0.5], [3, 0.0], [3, 1.0], [4, 0.5], [5, 0.0], [5, 1.0], [6, 0.0], [6, 1.0]]

	## The painted one lies line for line on the chalk in the room's picture.
	func picture() -> String:
		return "hopscotch"

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "hopscotch"):
			return
		var f: Font = UIKit.font_bold
		for i in CELLS.size():
			var p := Vector2((CELLS[i][0] - 3.5) * W, (CELLS[i][1] - 1.0) * D)
			box(p.x + 1, p.y + 1, p.x + W - 1, p.y + D - 1, Color(1, 1, 1, 0.07))
			wire([p + Vector2(2.2, 2.4), p + Vector2(W - 2.6, 1.9), p + Vector2(W - 2.0, D - 2.2), p + Vector2(2.6, D - 1.8), p + Vector2(2.2, 2.4)], Color(1, 1, 1, 0.42), 0.7)
			draw_rect(Rect2(p + Vector2(0.4, 0.8), Vector2(W, D)), BRASS_DARK, false, 1.8)
			draw_rect(Rect2(p, Vector2(W, D)), BRASS, false, 1.5)
			draw_line(p, p + Vector2(W, 0), BRASS_LIGHT, 0.6, true)
			if f:
				draw_set_transform(p + Vector2(4.4, D - 2.0), 0.0, Vector2(0.16, 0.12))
				draw_string(f, Vector2.ZERO, str(i + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, 48, Color(1, 1, 1, 0.72))
				draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

# ================================================================ the trolley
## The cleaners' table with its white cloth. `bowls` of them are filled, `cake`: the porter's stands at the end.
class Table extends Sketch:
	const HALF := 60.0
	var bowls := 0:
		set(n):
			bowls = n
			queue_redraw()
	var cake := false
	var t := 0.0

	func picture() -> String:
		return by_hour("table")

	func _process(dt: float) -> void:
		t += dt
		if bowls > 0:
			queue_redraw()

	func _draw() -> void:
		if painted():
			shade(Vector2(0, -3), Vector2(HALF + 8, 7), 0.40)
			SpriteLib.draw_thing(self, picture())
			var dusk := Color(0.86, 0.78, 0.90) if picture().ends_with("_late") else Color.WHITE
			for row in 2:                                   # the far row first
				for i in range(row, bowls, 2):
					var at := Vector2(-52.0 + (i / 2) * 18.0 + row * 7.0, -21.4 + row * 2.9)
					SpriteLib.draw_thing(self, "soup_bowl", 1, at, dusk)
					for n in 2:
						var up := fposmod(t * 0.42 + i * 0.17 + n * 0.5, 1.0)
						puff(at + Vector2(sin(up * 5.0 + i) * 1.8, -6.0 - up * 13.0), 2.0 + up * 3.4, 0.30 * sin(up * PI))
			if cake:
				SpriteLib.draw_thing(self, "cake_lemon", 0, Vector2(54, -20), dusk)
			return
		oval(Vector2(0, 0), Vector2(HALF + 6, 6), Color(0, 0, 0, 0.30))
		for x in [-54.0, 52.0]:
			box(x, -12, x + 2.4, 0, STEEL_)
		poly([Vector2(-HALF, -22), Vector2(HALF, -22), Vector2(HALF + 3, -15), Vector2(-HALF - 3, -15)], Color(0.99, 0.99, 0.97))
		var hem := [Vector2(-HALF - 3, -15), Vector2(HALF + 3, -15)]
		for i in 21:
			hem.append(Vector2(HALF + 3 - i * (HALF * 2 + 6) / 20.0, -5.0 + (1.6 if i % 2 == 0 else 0.0)))
		poly(hem, Color(0.90, 0.91, 0.94))
		for i in 6:
			draw_line(Vector2(-48.0 + i * 19.0, -14), Vector2(-49.0 + i * 19.6, -5), Color(0.80, 0.82, 0.88), 0.8, true)
		for i in bowls:
			var c := Vector2(-52.0 + (i / 2) * 18.0 + (i % 2) * 7.0, -20.0 + (i % 2) * 3.6)
			poly([c + Vector2(-3.6, -1.8), c + Vector2(3.6, -1.8), c + Vector2(1.8, 1.2), c + Vector2(-1.8, 1.2)], Color(0.86, 0.87, 0.90))
			oval(c + Vector2(0, -1.8), Vector2(3.6, 1.1), Color(0.86, 0.50, 0.20))
			var k := fposmod(t * 0.5 + i * 0.17, 1.0)
			draw_circle(c + Vector2(sin(k * 5.0 + i) * 1.6, -4.0 - k * 12.0), 1.2 + k * 2.4, Color(1, 1, 1, 0.16 * sin(k * PI)))
		if cake:
			box(48, -27, 58, -19, Color(0.98, 0.95, 0.88))
			box(48, -27, 58, -25, Color(0.96, 0.84, 0.42))

	const STEEL_ := Color(0.46, 0.50, 0.58)

## Mops: one in somebody's hands, or a row of them against a door.
class Mop extends Sketch:
	var many := 1:
		set(n):
			many = n
			queue_redraw()
	var look := 0                # which of the four: no two people hold the same one

	func picture() -> String:
		return "mop"

	func _draw() -> void:
		if many > 1 and SpriteLib.has_thing("mops_twelve"):
			shade(Vector2(0, -3), Vector2(50, 5))
			SpriteLib.draw_thing(self, by_hour("mops_twelve"))
			return
		if SpriteLib.draw_thing(self, "mop", look):
			return
		for i in many:
			var x := (i - (many - 1) * 0.5) * 5.4
			var top := Vector2(x + 4.0 - (i % 3), -46.0 - (i * 5) % 7)
			draw_line(Vector2(x, -5), top, Color(0.80, 0.62, 0.38), 1.3, true)
			poly([Vector2(x - 1.4, -7), Vector2(x + 1.4, -7), Vector2(x + 3.6, 0), Vector2(x - 3.6, 0)], Color(0.86, 0.87, 0.88))
			for k in 3:
				draw_line(Vector2(x - 0.8 + k * 0.8, -6), Vector2(x - 2.4 + k * 2.4, 0), Color(0.62, 0.65, 0.70), 0.6, true)

## A soup spoon in the porter's hand.
class Spoon extends Sketch:
	func _draw() -> void:
		if preload("res://scripts/act4/stall_things.gd").Ink.draw(self, "soup_spoon", 0, Vector2.ZERO, 0.5):
			return
		draw_line(Vector2(0, 0), Vector2(3, -9), Color(0.86, 0.89, 0.94), 1.2, true)
		oval(Vector2(3.6, -11), Vector2(1.8, 2.6), Color(0.86, 0.89, 0.94))
