extends RefCounted
## What the side jobs of the pier have to show: Harold's cards, a page of music and the glint on it, the lamps of Rosie's
## telephone, something to eat in somebody's hand. The pictures come out of tools/scenery/things/pier.py; what is drawn with
## lines and boxes below them is for whoever has none.

const Painted := preload("res://scripts/act4/stall_things.gd")
const UP := Vector2(0, 26.63)        # what hangs or is held was photographed one metre above its foot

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
			if SpriteLib.has_thing("fortune_card"):       # beside the portrait of the one who knows, as large as it fits
				l.position = Vector2(56, 12)
				l.size = Vector2(120, 78)
				var px := 14
				while px > 9 and UIKit.font_bold.get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_CENTER, l.size.x, px).y > l.size.y:
					px -= 1
				l.add_theme_font_size_override("font_size", px)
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
		if SpriteLib.has_thing("fortune_card"):
			var n := 2 if blank else 0 if _words != "" else 1
			for i in 5:                                   # its shadow: itself, five times, softer to the rim
				SpriteLib.draw_thing(self, "fortune_card", n, Vector2(95, 104) + Vector2(2, 3) + Vector2.from_angle(i * TAU / 5.0) * 2.0, Color(0.05, 0.02, 0.08, 0.11))
			SpriteLib.draw_thing(self, "fortune_card", n, Vector2(95, 104))
			return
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

## A card of his that has blown away: small, tilted, with a glint now and then. `n` = which of the five, each lies where its
## words say it does; `given` = it is in somebody's hand.
class Lost extends Node2D:
	const WHERE := ["card_down", "card_round", "card_up", "card_wet", "card_soup"]
	const SHINE := [Vector2(6, -8), Vector2(-8, -4), Vector2(3, -39), Vector2(5, -5), Vector2(-8, -5)]
	var n := 0
	var given := false
	var _t := 0

	func _physics_process(_dt: float) -> void:
		_t += 1
		if _t % 4 == 0:
			queue_redraw()

	func _draw() -> void:
		if given and Painted.Ink.draw(self, "card_hand", 0, UP, 0.5):
			return
		if not given and SpriteLib.has_thing(WHERE[n]):
			if n in [0, 1, 4]:
				draw_texture_rect(SpriteLib.tex("res://assets/fx2/glow_soft.png"), Rect2(-13, -7, 28, 14), false, Color(0.05, 0.03, 0.08, 0.5))
			Painted.Ink.draw(self, WHERE[n], 0, Vector2.ZERO, 0.5)
			var g := fmod(_t / 110.0, 1.0)
			if g < 0.22:
				Star.on(self, SHINE[n], 7.0 * sin(g / 0.22 * PI), Color(1, 0.96, 0.8, 0.95))
			return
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

## The music on Walter's organ. turn(): a leaf goes over, whoever's finger it was.
class Page extends Node2D:
	var _over := -1.0

	func turn() -> void:
		_over = 0.0

	func _process(dt: float) -> void:
		if _over >= 0.0:
			_over += dt / 0.42
			if _over >= 1.0:
				_over = -1.0
			queue_redraw()

	func _draw() -> void:
		Painted.Ink.draw(self, "waltz_page", 0 if _over < 0.0 else 1 + mini(int(_over * 3.0), 2), UP, 0.4)

## What Walter plays on. "walter_piano": Rosie's upright (`still` = its lid is down). "walter_console": the key desk of the
## carousel organ (`still` = under its dust sheet). It is solid; the keys are on its right, so whoever plays sits there and looks left.
class Keys extends Node2D:
	const FOOT := {"walter_piano": Rect2(-13, -6, 28, 10), "walter_console": Rect2(-13, -6, 28, 10)}
	var what := "walter_piano"
	var still := false:
		set(v):
			still = v
			queue_redraw()

	static func put(room: Node, which: String, at: Vector2, is_still: bool) -> Keys:
		for n in room.world_node.get_children():
			if n is Keys and n.what == which:
				n.still = is_still
				return n
		var k := Keys.new()
		k.what = which
		k.still = is_still
		k.position = at
		room.world_node.add_child(k)
		var foot: Rect2 = FOOT[which]
		room.blockers.append(Rect2(at + foot.position, foot.size))
		return k

	func _draw() -> void:
		draw_texture_rect(SpriteLib.tex("res://assets/fx2/glow_soft.png"), Rect2(-25, -10, 52, 18), false, Color(0.05, 0.0, 0.1, 0.55))
		if SpriteLib.draw_thing(self, what, 1 if still else 0):
			return
		draw_rect(Rect2(-13, -36, 16, 36), Color(0.42, 0.22, 0.14))
		draw_rect(Rect2(3, -22, 12, 5), Color(0.96, 0.9, 0.78) if not still else Color(0.42, 0.22, 0.14))
		draw_rect(Rect2(11, -17, 3, 17), Color(0.34, 0.17, 0.11))

## The buttons on the telephone at Rosie's, one lamp for every line.
class Lines extends Node2D:
	var on := 0:
		set(v):
			on = v
			queue_redraw()
	var _t := 0

	func _physics_process(_dt: float) -> void:
		_t += 1
		if on > 0 and _t % 5 == 0:
			queue_redraw()

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "phone_lines"):
			for i in on:                                  # each on its own button
				if (_t / 14 + i * 2) % 3 != 0:
					var key := Vector2(-6.8 + 2.72 * i, -3.8)
					draw_texture_rect(SpriteLib.tex("res://assets/fx2/glow_soft.png"), Rect2(key - Vector2(5, 5), Vector2(10, 10)), false, Color(1.0, 0.62, 0.22, 0.75))
					draw_circle(key, 1.15, Color(1.0, 0.88, 0.55), true, -1.0, true)
			return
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
		var bitten := clampi(roundi((1.0 - left) * 4.3), 0, 4)
		if what == "lemon" and Painted.Ink.draw(self, "treat_lemon", bitten, UP, 0.5):
			return
		if what != "lemon" and Painted.Ink.draw(self, "treat_waffle", bitten, UP, 0.5):       # the tusks go last
			return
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
