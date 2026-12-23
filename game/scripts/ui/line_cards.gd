class_name LineCards
extends CardBoard
## At the brass tube of a station (docs/AFTER_HOURS.md, Line 4): SEND IT UP, RIDE ON or GO HOME, with the true numbers. There is no Back: he
## stands at the tube, and it asks.
##
##   var word: String = await LineCards.choose(world, line, {"ride": true})        "send", "ride", "home"
##       ride false = the line ends here; a bag that has just gone up needs no sending
##
## Also here: LineCards.Tag, the luggage label he wakes up with.

var line: AfterPart
var opts: Dictionary = {}

static func choose(w: Node, l: AfterPart, o: Dictionary) -> String:
	var m := LineCards.new()
	m.line = l
	m.opts = o
	var none: bool = l.bag.empty()
	var loop: bool = LineDoors.loop(l.sec + 1)
	var cards: Array = []
	if o.get("ride", true) and not none:
		cards.append({"id": "send", "head": l.words("send"), "text": l.words("send_sub"), "band": "#4fc08d", "pic": "tube"})
	if o.get("ride", true):
		var sub: String = l.words("ride_loop" if loop else ("ride_empty" if none else "ride_sub"))
		cards.append({"id": "ride", "head": l.words("ride"), "text": sub.replace("{x}", LineBag.times(l.bag.through(0 if none else 1))), "band": "#e0a02c", "pic": "door"})
	cards.append({"id": "home", "head": l.words("home"), "text": l.words("home_sub"), "band": "#7fa8e0", "pic": "stairs"})
	var b: Dictionary = l.bag.whole()
	m.data = {"title": l.station_name(LineDoors.station(l.sec)), "sub": l.words("bag_empty") if none else "", "cards": cards, "card": Vector2(196, 176),
		"focus": cards[0].id, "bag": b, "draw": m._middle}
	w.push_menu(m)
	var word: String = await m.answered
	return word

func _foot(vs: Vector2, y: float) -> void:
	var b: Dictionary = data.bag
	if line.bag.empty():
		return
	var x := vs.x * 0.5 - 150.0
	var sack := TextureRect.new()
	sack.texture = SpriteLib.icon("satchel")
	sack.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sack.position = Vector2(x, y + 4)
	sack.size = Vector2(28, 28)
	add_child(sack)
	x += 38.0
	for part in [[line.words("bag"), UIKit.CREAM, UIKit.font_big], ["%d XP" % int(b.xp), UIKit.XPC, UIKit.font_num], ["$%d" % int(b.cash), UIKit.CASHC, UIKit.font_num], ["%d ticket%s" % [int(b.tickets), "" if int(b.tickets) == 1 else "s"], UIKit.MUSTARD, UIKit.font_num]]:
		var l := SheetKit.label(part[0], 14.0, part[1], part[2])
		l.position = Vector2(x, y + 9)
		add_child(l)
		x += (part[2] as Font).get_string_size(part[0], HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(14.0)).x + 18.0

func _unhandled_input(event: InputEvent) -> void:
	if is_top() and (event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause")):
		get_viewport().set_input_as_handled()       # there is no way back into the platform: one of them it is
	else:
		super._unhandled_input(event)

## The middle of a card: a small drawing of what will happen, and one sentence.
func _middle(c: BoardCard, info: Dictionary, r: Rect2) -> void:
	var m := Vector2(r.get_center().x, r.position.y + 28.0)
	var brass := Color("d8a840")
	match str(info.pic):
		"tube":
			c.draw_rect(Rect2(m + Vector2(-11, -26), Vector2(22, 52)), Color("3a2a1c"))
			c.draw_rect(Rect2(m + Vector2(-9, -26), Vector2(18, 52)), brass.darkened(0.25))
			c.draw_rect(Rect2(m + Vector2(-9, -26), Vector2(6, 52)), brass.lightened(0.25))
			c.draw_texture_rect(SpriteLib.icon("satchel"), Rect2(m + Vector2(-12, -10), Vector2(24, 24)), false)
			_arrow(c, m + Vector2(30, 0), Vector2.UP, UIKit.CREAM)
		"door":
			var pts := PackedVector2Array([m + Vector2(-24, 26)])
			for i in 13:
				var a := PI + PI * i / 12.0
				pts.append(m + Vector2(cos(a) * 24.0, sin(a) * 24.0))
			pts.append(m + Vector2(24, 26))
			c.draw_colored_polygon(pts, Color(0.02, 0.015, 0.03))
			pts.append(pts[0])
			c.draw_polyline(pts, Color("8a7a62"), 4.0, true)
			_arrow(c, m + Vector2(0, 8), Vector2.LEFT, UIKit.MUSTARD)
			var x := LineBag.times(line.bag.through(0 if line.bag.empty() else 1))
			c._t(UIKit.font_big, m + Vector2(36, 14), x, 19.0, UIKit.MUSTARD)
		"stairs":
			for i in 5:
				c.draw_rect(Rect2(m + Vector2(-30 + i * 12, 20 - i * 10), Vector2(60 - i * 12, 10)), Color("7a6a86").lightened(0.07 * i))
			c.draw_circle(m + Vector2(24, -30), 13.0, Color(1.0, 0.85, 0.5, 0.25), true, -1.0, true)
			c.draw_circle(m + Vector2(24, -30), 6.0, Color(1.0, 0.88, 0.6), true, -1.0, true)
	c.draw_multiline_string(UIKit.font_bold, Vector2(12, r.position.y + 78.0), str(info.text), HORIZONTAL_ALIGNMENT_LEFT, c.size.x - 24.0, SheetKit.fs(12.5), 4, UIKit.CREAM)

static func _arrow(c: CanvasItem, at: Vector2, dir: Vector2, col: Color) -> void:
	var side := dir.orthogonal()
	c.draw_colored_polygon(PackedVector2Array([at + dir * 13.0, at + side * 9.0, at + side * 3.5, at + side * 3.5 - dir * 12.0, at - side * 3.5 - dir * 12.0, at - side * 3.5, at - side * 9.0]), col)

## The luggage label on his jacket, large: a manila tag on a string, one sentence. Gone after its reading time, or with the next touch.
class Tag extends Control:
	var text := ""
	var _t := 0.0
	var _secs := 3.5
	var _going := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		process_mode = Node.PROCESS_MODE_PAUSABLE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func _ready() -> void:
		_secs = Act4Part.reading(text) + 1.4

	func over() -> bool:
		return _going and _t >= 0.2

	func _input(e: InputEvent) -> void:
		if _t > 0.6 and not _going and e.is_pressed() and (e is InputEventScreenTouch or e is InputEventMouseButton or e is InputEventKey or e is InputEventJoypadButton or e is InputEventAction):
			_go()

	func _go() -> void:
		_going = true
		_t = 0.0

	func _process(d: float) -> void:
		_t += d
		if not _going and _t > _secs:
			_go()
		queue_redraw()

	func _draw() -> void:
		var k := clampf(_t / 0.3, 0.0, 1.0) if not _going else 1.0 - clampf(_t / 0.2, 0.0, 1.0)
		var swing := 0.05 * sin(_t * 5.0) * exp(-_t * 1.2) if not _going else 0.0
		var w := minf(400.0, size.x - 60.0)
		var fs := SheetKit.fs(16.0)
		var f := UIKit.font_bold
		var tall := f.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, w - 92.0, fs).y
		var h := maxf(76.0, tall + 34.0)
		draw_set_transform(Vector2(size.x * 0.5, size.y * 0.30 - 60.0 * (1.0 - k)), -0.035 + swing)
		var a := Vector2(-w * 0.5, -h * 0.5)
		var pts := PackedVector2Array([a + Vector2(26, 0), a + Vector2(w, 0), a + Vector2(w, h), a + Vector2(26, h), a + Vector2(0, h - 22), a + Vector2(0, 22)])
		var low := PackedVector2Array()
		for p in pts:
			low.append(p + Vector2(3, 5))
		draw_colored_polygon(low, Color(0, 0, 0, 0.4 * k))
		draw_colored_polygon(pts, Color(Color("dcb87c"), k))
		pts.append(pts[0])
		draw_polyline(pts, Color(Color("8a5c30"), k), 2.0, true)
		draw_circle(a + Vector2(24, h * 0.5), 9.0, Color(Color("a8322c"), k), true, -1.0, true)
		draw_circle(a + Vector2(24, h * 0.5), 4.5, Color(0.07, 0.05, 0.08, k), true, -1.0, true)
		draw_polyline(PackedVector2Array([a + Vector2(24, h * 0.5), a + Vector2(-26, h * 0.5 - 30), a + Vector2(-60, h * 0.5 - 84)]), Color(Color("c9b48c"), k), 2.0, true)
		draw_multiline_string(f, a + Vector2(56, (h - tall) * 0.5 + f.get_ascent(fs)), text, HORIZONTAL_ALIGNMENT_LEFT, w - 74.0, fs, -1, Color(Color("33201a"), k))
		draw_set_transform(Vector2.ZERO)

## The same tag on his jacket, as small as it is there; it stays until he leaves the room.
class SmallTag extends Node2D:
	func _draw() -> void:
		draw_line(Vector2(0, -3), Vector2(1, 0), Color("c9b48c"), 0.8, true)
		draw_rect(Rect2(-2.5, 0, 7, 5), Color("5a3a20"))
		draw_rect(Rect2(-2, 0.5, 6, 4), Color("dcb87c"))
