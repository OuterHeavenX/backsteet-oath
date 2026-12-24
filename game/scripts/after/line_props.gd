class_name LineProps
extends RefCounted
## What several stops of the line share: a thumb that is waited for only so long, the sleepers of PEOPLE ASLEEP and LAST CALL, and
## things nobody has painted, drawn with lines: the worn yellow line, the stones of HIGH WATER, the water itself.
##
##   if await LineProps.thumb(self, "BLOW", 240): ..          any of the five buttons, or false after 240 ticks: nothing hangs on it
##   var s := LineProps.Sleeper.lie(room, "sleeper_news", at(200, 226))
##   LineProps.letter(room, nico.position)                    the envelope that was found rises and is looked at
##   LineProps.heal(nico, 0.3)
##
## Whatever is put here lives in Room.things; clear() of the stop takes it away with LineProps.sweep(room).

const KEYS := ["punch", "kick", "jump", "guard"]

static func thumb(s: LineStop, word: String, limit: int) -> bool:
	var p: Player = s.nico
	var hit := [false]
	p.set_calm({"speed": 0.0, "pose": "", "keys": KEYS, "drop": false})
	s.room.offer("thumb", word, word, p, func(): hit[0] = true, Vector2(9999, 9999))
	await s.until(func(): return pressed(p, hit), limit)
	if s.alive():
		s.room.withdraw("thumb")
		p.set_calm({})
	return hit[0]

## Has one of the blows been pressed since the last question? (Only in a calm stretch: a fight eats them itself.)
static func pressed(p: Player, hit: Array, keys: Array = KEYS) -> bool:
	for k in keys:
		if p.consume(k):
			hit[0] = true
	return hit[0]

static func heal(p: Player, share: float) -> void:
	p.hp = mini(GameState.max_hp(), p.hp + roundi(GameState.max_hp() * share))
	GameState.hp = p.hp
	GameState.stats_changed.emit()
	Audio.sfx("heal")

static func letter(room: Node, from: Vector2) -> void:
	Letter.new().put(room, from, 30)
	Audio.sfx("paper_slide", -2.0)

## What is said in this stop: own.stop_words.<id>.<key>, a sentence or a list of them.
static func words(s: LineStop, key: String) -> Variant:
	return s.line.own().get("stop_words", {}).get(s.id, {}).get(key, "")

## A thing of a stop, see AfterThing.put(). sweep() takes it away again.
static func thing(room: Node, id: String, at: Vector2, opts: Dictionary = {}) -> AfterThing:
	var t := AfterThing.put(room, id, at, opts)
	t.set_meta("stop", true)
	return t

## Everything a stop has put into the room is gone: the next one begins behind the same door.
static func sweep(room: Node) -> void:
	for t in room.things.duplicate():
		if is_instance_valid(t) and t.has_meta("stop"):
			if t is AfterThing:
				t.gone()
			else:
				room.remove_thing(t)

static func strip_y(room: Node, from: float, to: float) -> Rect2:
	return Rect2(room.arena.x, room.walk_top + from, room.arena.y - room.arena.x, to - from)

# ---------------------------------------------------------------- things
class Drawn extends Node2D:
	var room: Node
	var t := 0
	func tick() -> void:
		t += 1
		queue_redraw()
	func put(r: Node, at: Vector2, z: int, under: Node = null) -> Drawn:
		room = r
		position = at
		z_index = z
		set_meta("stop", true)
		r.add_thing(self, under)
		return self
	func ellipse(at: Vector2, rx: float, ry: float, c: Color) -> void:
		var pts := PackedVector2Array()
		for i in 28:
			pts.append(at + Vector2(cos(TAU * i / 28.0) * rx, sin(TAU * i / 28.0) * ry))
		draw_colored_polygon(pts, c)

class Letter extends Drawn:
	func tick() -> void:
		super()
		if t > 120:
			room.remove_thing(self)
	func _draw() -> void:
		var up := 52.0 + 18.0 * minf(1.0, t / 24.0)
		var a := clampf((120.0 - t) / 20.0, 0.0, 1.0)
		var pic := SpriteLib.icon("mk_letter")
		draw_circle(Vector2(0, -up), 17.0 + sin(t * 0.1), Color(1.0, 0.86, 0.45, 0.22 * a), true, -1.0, true)
		draw_texture_rect(pic, Rect2(-11, -up - 11, 22, 22), false, Color(1, 1, 1, a))

## A line that has been swept for forty-nine years.
class YellowLine extends Drawn:
	var long := 560.0
	func tick() -> void:
		pass
	func _draw() -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = 1939
		var x := 0.0
		while x < long:
			var w := minf(rng.randf_range(26.0, 46.0), long - x)
			draw_rect(Rect2(x, -2.2, w, 4.4), Color(0.93, 0.74, 0.20, rng.randf_range(0.62, 0.86)))
			for i in 3:                                   # feet have been here
				draw_rect(Rect2(x + rng.randf_range(0.0, w - 5.0), rng.randf_range(-2.2, 1.0), rng.randf_range(2.0, 6.0), 1.3), Color(0.30, 0.24, 0.18, 0.55))
			x += w + rng.randf_range(0.0, 3.0)

## A block of the old pier to stand on. `call` = 1: get up here now.
class Stone extends Drawn:
	const HALF := Vector2(37, 15)
	var beckon := 0.0
	func holds(a: Actor) -> bool:
		return absf(a.position.x - position.x) <= HALF.x + 4.0 and absf(a.position.y - position.y) <= HALF.y + 3.0
	func _draw() -> void:
		var top := PackedVector2Array([Vector2(-37, 9), Vector2(-33, -15), Vector2(31, -15), Vector2(37, 8), Vector2(34, 14), Vector2(-34, 14)])
		if not SpriteLib.draw_thing(self, "pier_stone"):
			draw_colored_polygon(PackedVector2Array([Vector2(-37, 9), Vector2(-34, 14), Vector2(34, 14), Vector2(37, 8), Vector2(38, 18), Vector2(33, 24), Vector2(-34, 24), Vector2(-38, 18)]), Color("4b4238"))
			draw_colored_polygon(top, Color("a89a80"))
			draw_polyline(PackedVector2Array([Vector2(-33, -15), Vector2(31, -15), Vector2(37, 8)]), Color("d8cba8"), 1.4, true)
			for l in [[-20, -9, -6, -11], [6, 2, 21, 0], [-26, 5, -14, 6]]:
				draw_line(Vector2(l[0], l[1]), Vector2(l[2], l[3]), Color("7c705c"), 1.2, true)
		var foam := Batch.new()                           # the water licks at its foot
		for i in 9:
			foam.circle(Vector2(-34 + i * 8.5, 23.0 + sin(t * 0.09 + i)), 1.7, Color(0.9, 1.0, 1.0, 0.55))
		foam.draw(self)
		if beckon > 0.0:
			var c := Color(CombatMarks.USE_COL, beckon * (0.65 + 0.35 * sin(t * 0.3)))
			draw_colored_polygon(top, Color(c, c.a * 0.28))
			var rim := top.duplicate()
			rim.append(top[0])
			draw_polyline(rim, c, 2.4, true)

## A hand's breadth of harbor on the floor, as long as the picture of the room has none of its own.
class Water extends Drawn:
	func _draw() -> void:
		var x0: float = room.cam_left() - 30.0
		var x1: float = room.cam_right() + 30.0
		draw_rect(Rect2(x0, 215, x1 - x0, 174), Color(0.16, 0.44, 0.46, 0.34))
		draw_rect(Rect2(x0, 215, x1 - x0, 2), Color(0.75, 0.98, 0.95, 0.35))
		for j in 12:
			var y := 224.0 + j * 13.0
			var step := 86.0 + j * 7.0
			var x := floorf(x0 / step) * step + fposmod(t * (0.10 + 0.02 * j) + j * 31.0, step)
			while x < x1:
				var w := 12.0 + j * 1.6 + 5.0 * sin(t * 0.04 + j + x)
				draw_line(Vector2(x, y), Vector2(x + w, y + sin(t * 0.05 + x) * 0.8), Color(0.80, 1.0, 0.97, 0.20 + 0.10 * sin(t * 0.06 + j * 2.0 + x)), 1.2, true)
				x += step

## Somebody asleep on a bench. Three letters z: fast asleep; one: the next noise wakes him. With a label: LAST CALL.
class Sleeper extends Drawn:
	var pic: AfterThing
	var stirred := 0                 # how often he has been disturbed
	var stir := 0                    # ticks until he decides
	var awake := false
	var sign_ := ""
	var mark := 0                    # of the label: 1 = he is the nearest, 2 = that was right
	const STIR := 40

	static func lie(r: Node, id: String, at: Vector2) -> Sleeper:
		var s := Sleeper.new()
		s.pic = LineProps.thing(r, id, at, {"size": Vector2(50, 46), "solid": Vector2(44, 9), "color": Color("3a4a70")})
		s.put(r, at, 6)
		return s

	func disturb() -> bool:
		if awake or stir > 0:
			return false
		stir = STIR
		return true

	## True in the tick in which he sits up.
	func turns() -> bool:
		if stir <= 0:
			return false
		stir -= 1
		pic.shake_t = 2 if stir % 8 < 4 else 0
		if stir > 0:
			return false
		stirred += 1
		if stirred >= 2:
			wake(true)
		return awake

	func wake(on: bool) -> void:
		awake = on
		pic.frame = 1 if on else 0

	func _draw() -> void:
		var f: Font = UIKit.font_bold if UIKit.font_bold != null else ThemeDB.fallback_font
		if not awake and stir == 0:
			for i in (3 if stirred == 0 else 1):
				var k := fposmod(t / 130.0 + i / 3.0, 1.0)
				var at := Vector2(6.0 + 13.0 * k + 2.0 * sin(k * 9.0), -46.0 - 24.0 * k)
				var c := Color(0.96, 0.94, 1.0, sin(k * PI) * 0.95)
				draw_string_outline(f, at, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, 9 + int(5.0 * k), 3, Color(CombatMarks.INK, c.a))
				draw_string(f, at, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, 9 + int(5.0 * k), c)
		elif stir > 0:
			var c := CombatMarks.DANGER_COL if stirred > 0 else CombatMarks.USE_COL
			draw_arc(Vector2(0, -60), 5.0 + 12.0 * stir / STIR, 0.0, TAU, 30, Color(CombatMarks.INK, 0.7), 4.6, true)
			draw_arc(Vector2(0, -60), 5.0 + 12.0 * stir / STIR, 0.0, TAU, 30, c, 2.6, true)
			draw_circle(Vector2(0, -60), 3.0, c, true, -1.0, true)
		if sign_ != "":
			_label(f)

	## A luggage label on a string, as large as it has to be to be read while walking.
	func _label(f: Font) -> void:
		var w := f.get_string_size(sign_, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x + 14.0
		var box := Rect2(-w * 0.5, 4, w, 15)
		draw_line(Vector2(0, -8), Vector2(0, 5), Color("d8c8a0"), 1.2, true)
		draw_rect(box.grow(1.5), CombatMarks.INK)
		draw_rect(box, Color("bfe0a8") if mark == 2 else Color("ffe9a8") if mark == 1 else Color("f0e2bc"))
		if mark == 1:
			draw_rect(box.grow(2.5), CombatMarks.USE_COL, false, 2.0)
		draw_string(f, Vector2(box.position.x + 7.0, 15.0), sign_, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color("2a1c14"))

const PICS := ["sleeper_mouse", "sleeper_news", "sleeper_mouth", "sleeper_caps", "sleeper_case"]
const BEDS := [110.0, 200.0, 310.0, 420.0, 510.0]

static func five(s: LineStop) -> Array:
	var res: Array = []
	for i in 5:
		res.append(Sleeper.lie(s.room, PICS[i], s.at(BEDS[i], s.room.walk_top + 10.0)))
	return res
