extends RefCounted
## What the side jobs of the pier have to show: Harold's cards, a glint on a page of music, the lamps of Rosie's telephone,
## something to eat in somebody's hand. Drawn here, because each of it is small and seen for a moment only.

const PAPER := Color(0.86, 0.79, 0.93)
const EDGE := Color(0.47, 0.32, 0.62)
const INK := Color(0.36, 0.16, 0.52)

## A star with four points, for things that glint.
class Star:
	static func on(c: CanvasItem, at: Vector2, r: float, col: Color) -> void:
		if r <= 0.3:
			return
		var pts := PackedVector2Array()
		for i in 8:
			pts.append(at + Vector2.from_angle(i * TAU / 8.0) * (r if i % 2 == 0 else r * 0.24))
		c.draw_colored_polygon(pts, col)

## One of Harold's fortunes, large. It comes out of the slot and stays in the upper half of the picture until the next one
## comes. `words` are printed on it; without words there are lines in a slanting hand that nobody can read from here (the text
## box has them); `blank` = he is out of ink.
class Card extends Control:
	const SIZE := Vector2(190, 104)
	var blank := false
	var _words := ""

	func setup(words: String, is_blank: bool) -> void:
		_words = words
		blank = is_blank
		size = SIZE
		pivot_offset = SIZE * 0.5
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		if words != "" and not blank:
			var l := UIKit.label(words, INK, 14, HORIZONTAL_ALIGNMENT_CENTER)
			l.add_theme_font_override("font", UIKit.font_bold)
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			l.mouse_filter = Control.MOUSE_FILTER_IGNORE
			l.position = Vector2(14, 10)
			l.size = SIZE - Vector2(28, 20)
			add_child(l)

	func come(from: Vector2, to: Vector2) -> void:
		position = from - SIZE * 0.5
		scale = Vector2(0.12, 0.12)
		rotation = -0.3
		var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(self, "position", to, 0.3)
		tw.tween_property(self, "scale", Vector2.ONE, 0.3)
		tw.tween_property(self, "rotation", 0.035, 0.3)

	## Its other side.
	func turn() -> void:
		var tw := create_tween()
		tw.tween_property(self, "scale:x", 0.02, 0.12)
		tw.tween_property(self, "scale:x", 1.0, 0.12)

	func away() -> void:
		var tw := create_tween()
		tw.tween_property(self, "modulate:a", 0.0, 0.12)
		tw.tween_callback(queue_free)

	func _draw() -> void:
		draw_rect(Rect2(Vector2(3, 4), SIZE), Color(0, 0, 0, 0.35))
		draw_rect(Rect2(Vector2.ZERO, SIZE), PAPER)
		draw_rect(Rect2(Vector2(4, 4), SIZE - Vector2(8, 8)), EDGE, false, 1.6)
		if blank or _words != "":
			return
		# two tusks for a trade mark, and three lines of a hand
		for s in [-1, 1]:
			draw_colored_polygon(PackedVector2Array([Vector2(95 + s * 3, 12), Vector2(95 + s * 9, 12), Vector2(95 + s * 5, 28)]), EDGE)
		for row in 3:
			var pts := PackedVector2Array()
			var n := 26 if row < 2 else 15
			for i in n:
				var x := 28.0 + i * 5.2 + (18.0 if row == 2 else 0.0)
				pts.append(Vector2(x + 2.0 * float(i % 2), 44.0 + row * 17.0 - (5.0 if (i * 7 + row * 3) % 5 < 2 else 1.5) * float(i % 2)))
			draw_polyline(pts, INK, 1.5, true)

## A card of his that has blown away: small, tilted, with a glint now and then.
class Lost extends Node2D:
	var _t := 0

	func _physics_process(_dt: float) -> void:
		_t += 1
		if _t % 4 == 0:
			queue_redraw()

	func _draw() -> void:
		draw_set_transform(Vector2.ZERO, -0.24, Vector2(1.0, 0.72))
		draw_rect(Rect2(-6.4, -5.4, 13.4, 9.4), Color(0, 0, 0, 0.35))
		draw_rect(Rect2(-7, -6, 13, 9), PAPER)
		draw_rect(Rect2(-6, -5, 11, 7), EDGE, false, 0.9)
		for y in [-3.2, -1.2]:
			draw_line(Vector2(-4, y), Vector2(3, y), INK, 0.8)
		draw_set_transform(Vector2.ZERO)
		var k := fmod(_t / 110.0, 1.0)
		if k < 0.22:
			Star.on(self, Vector2(5, -5), 7.0 * sin(k / 0.22 * PI), Color(1, 0.96, 0.8, 0.95))

## The corner of a page that wants to be turned, and which button does it.
class Glint extends Node2D:
	var left := 0           # ticks; 0 = nothing to do
	var _t := 0
	var _tag: Label

	func _ready() -> void:
		z_index = 5
		_tag = UIKit.outlined(UIKit.label("", UIKit.CREAM, 9), 5)
		UIKit.apply(_tag)
		_tag.position = Vector2(7, -16)
		add_child(_tag)

	func _physics_process(_dt: float) -> void:
		_t += 1
		_tag.visible = left > 0
		if left > 0:
			left -= 1
			_tag.text = str(InputPrompts.tag("interact"))
		queue_redraw()

	func _draw() -> void:
		if left > 0:
			Star.on(self, Vector2.ZERO, 7.0 + 3.0 * sin(_t * 0.25), Color(1, 0.94, 0.66))

## The buttons on the telephone at Rosie's, one lamp for every line.
class Lines extends Node2D:
	var on := 0
	var _t := 0

	func _physics_process(_dt: float) -> void:
		_t += 1
		if on > 0 and _t % 5 == 0:
			queue_redraw()

	func _draw() -> void:
		for i in on:
			var lit := (_t / 14 + i * 2) % 3 != 0
			var at := Vector2(i * 5.0 - 12.5, 0)
			draw_circle(at, 1.7, Color(1.0, 0.76, 0.3) if lit else Color(0.42, 0.2, 0.1))
			if lit:
				draw_circle(at, 4.2, Color(1.0, 0.7, 0.3, 0.22))

## Lemon ice in a paper cup, or a waffle shaped like a walrus. `left` = how much of it is still there (1 .. 0).
class Treat extends Node2D:
	var what := "lemon"
	var left := 1.0:
		set(v):
			left = v
			queue_redraw()

	func _draw() -> void:
		if what == "lemon":
			draw_circle(Vector2(0, -4.0), 3.6 * left, Color(0.98, 0.93, 0.5))
			draw_colored_polygon(PackedVector2Array([Vector2(-3.4, -4), Vector2(3.4, -4), Vector2(2.0, 3), Vector2(-2.0, 3)]), Color(0.95, 0.95, 0.98))
			return
		if left <= 0.05:
			return
		var c := Color(0.82, 0.56, 0.24)
		draw_circle(Vector2(0, -2), 4.8 * left, c)
		for s in [-1, 1]:                                # the tusks were extra
			draw_line(Vector2(s * 1.6, 1), Vector2(s * 1.6, 5.0 * left + 0.6), Color(0.99, 0.95, 0.86), 1.3)
			draw_line(Vector2(-3.4 * left, -2 + s * 1.5), Vector2(3.4 * left, -2 + s * 1.5), c.darkened(0.3), 0.7)
