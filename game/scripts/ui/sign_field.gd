class_name SignField
extends Control
## The clipboard with line 101 (docs/after_hours/4_story.md, The roof): her name stands there already, the second line has an X. He signs
## with a finger or a mouse; with keys or a pad PUNCH holds the pen down and the stick leads it; KICK, or twenty seconds in which nobody
## writes anything, and he signs by himself.
##
##   var strokes: Array = await SignField.ask("100. ..", "101. The roof, 41 Kettle Street. Two keepers.")
##   SignField.write(node, strokes, Rect2(..), color, width)       the same signature again, as small as you like
##
## What comes back is a short list of strokes, each [x0, y0, x1, y1, ..] in the units of the field (200 x 56), 160 points in all at most.

const FIELD := Vector2(200, 56)
const MOST := 160
const PEN := Color("2a45b0")
const PATIENCE := 20.0
const NICO := [[8, 45, 15, 9, 29, 43, 36, 7], [43, 43, 44, 44], [56, 10, 68, 45, 83, 7],
	[99, 28, 91, 26, 84, 34, 88, 43, 96, 39, 100, 28, 100, 41, 107, 41, 116, 20, 116, 6, 111, 9, 111, 40, 118, 42, 128, 33, 127, 26, 120, 28, 119, 39, 127, 44, 142, 36, 170, 30]]
const TESS := [[8, 12, 34, 9], [22, 11, 18, 44], [30, 34, 40, 31, 38, 25, 31, 29, 32, 41, 44, 39, 53, 26, 49, 31, 55, 39, 47, 44], [58, 39, 66, 25, 63, 31, 69, 39, 60, 45],
	[84, 45, 89, 10, 102, 43, 109, 7], [118, 30, 112, 38, 118, 43, 124, 29, 126, 42, 132, 28, 138, 42, 146, 27, 150, 39, 158, 29, 160, 41, 176, 33]]

signal signed(strokes)
var strokes: Array = []
var above := ""
var line := ""
var _pen := Vector2(24, 34)
var _down := false
var _hand := -1.0                         # he writes himself: how far he has got, in points
var _own: Array = []
var _still := 0.0
var _t := 0.0
var _over := -1.0
var _again: Button
var _done: Button
var _hint: Label

static func ask(line_above: String, line_new: String) -> Array:
	var world: Node = Story.world
	if world == null or not is_instance_valid(world) or world.room == null:
		return NICO
	var s := SignField.new()
	s.above = line_above
	s.line = line_new
	world.ui_layer.add_child(s)
	var room: Node = world.room
	var got: Array = []
	s.signed.connect(func(x): got.append(x))
	while got.is_empty() and is_instance_valid(s) and is_instance_valid(room) and room.is_inside_tree():
		await s.get_tree().process_frame
	if is_instance_valid(s):
		s.queue_free()
	return got[0] if not got.is_empty() else NICO

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UIKit.apply(self)
	_hint = UIKit.label(Act4Part.short("ah_sign" if InputPrompts.kind == "touch" else "ah_sign_pad"), UIKit.CREAM, 0, HORIZONTAL_ALIGNMENT_CENTER)
	_hint.text = Story.format_text(_hint.text)
	add_child(_hint)
	_again = UIKit.button("AGAIN", func(): _wipe(), 90.0)
	_done = UIKit.button("DONE", func(): finish(), 90.0)
	for b in [_again, _done]:
		b.focus_mode = Control.FOCUS_NONE
		b.alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.custom_minimum_size.y = 40.0
		add_child(b)
	resized.connect(_lay)
	_lay.call_deferred()
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.25)
	Audio.sfx("paper_slide", -4.0)

func board() -> Rect2:
	var w := minf(size.x * 0.66, (size.y - 66.0) * 1.62)
	return Rect2(Vector2((size.x - w) * 0.5, 12.0), Vector2(w, w / 1.62))

func field() -> Rect2:
	var b := board()
	var w := b.size.x * 0.62
	return Rect2(b.position + Vector2(b.size.x * 0.32, b.size.y * 0.97 - w * FIELD.y / FIELD.x), Vector2(w, w * FIELD.y / FIELD.x))

func _lay() -> void:
	var b := board()
	_hint.position = Vector2(0, b.end.y + 14.0)
	_hint.size = Vector2(size.x, 18)
	_again.position = Vector2(maxf(b.position.x - 104.0, 8.0), b.end.y - 40.0)
	_done.position = Vector2(minf(b.end.x + 14.0, size.x - 98.0), b.end.y - 40.0)

func _wipe() -> void:
	if _over < 0.0 and _hand < 0.0:
		strokes = []
		_still = 0.0
		Audio.sfx("paper", -8.0)

func points() -> int:
	return strokes.reduce(func(n, s): return n + s.size() / 2, 0)

## A field without a stroke is not signed: then he does it himself.
func finish() -> void:
	if _over >= 0.0 or _hand >= 0.0:
		return
	if points() < 2:
		by_himself()
		return
	_down = false
	_over = 0.0

func by_himself() -> void:
	if _over >= 0.0 or _hand >= 0.0:
		return
	strokes = []
	_down = false
	_hand = 0.0
	_own = NICO

func _press(at: Vector2) -> void:
	_pen = at.clamp(Vector2.ZERO, FIELD)
	_down = true
	_still = 0.0
	if points() < MOST:
		strokes.append([int(_pen.x), int(_pen.y)])

func _lead(at: Vector2) -> void:
	_pen = at.clamp(Vector2.ZERO, FIELD)
	if not _down or strokes.is_empty():
		return
	_still = 0.0
	var s: Array = strokes.back()
	if points() < MOST and Vector2(s[-2], s[-1]).distance_to(_pen) > 2.6:
		s.append_array([int(_pen.x), int(_pen.y)])

func _input(e: InputEvent) -> void:
	if _over >= 0.0 or _hand >= 0.0 or _t < 0.3:
		if e.is_pressed():
			get_viewport().set_input_as_handled()
		return
	if e is InputEventMouse or e is InputEventScreenTouch or e is InputEventScreenDrag:
		if e is InputEventScreenDrag or e is InputEventScreenTouch and Input.is_emulating_mouse_from_touch():
			return                         # the mouse that every finger brings along writes
		var f := field()
		var at: Vector2 = (e.position - f.position) / f.size * FIELD
		if e is InputEventMouseMotion:
			if _down:
				_lead(at)
		elif e.is_pressed() and f.grow(10.0).has_point(e.position):
			_press(at)
			get_viewport().set_input_as_handled()
		elif not e.is_pressed():
			_down = false
		return
	if e.is_action_pressed("kick") or e.is_action_pressed("ui_cancel"):
		by_himself()
	elif e.is_action_pressed("interact") or e.is_action_pressed("guard"):
		finish()
	elif e.is_action_pressed("punch"):
		_press(_pen)
	elif e.is_action_released("punch"):
		_down = false
	else:
		return
	get_viewport().set_input_as_handled()

func _process(d: float) -> void:
	_t += d
	if _over >= 0.0:
		_over += d
		if _over > 0.9:
			_over = -INF
			signed.emit(strokes)
	elif _hand >= 0.0:
		var before := int(_hand)
		_hand += d * 26.0
		var left := int(_hand)
		strokes = []
		for s in _own:
			var n: int = mini(left, s.size() / 2)
			if n > 0:
				strokes.append(s.slice(0, n * 2))
				_pen = Vector2(s[n * 2 - 2], s[n * 2 - 1])
			left -= s.size() / 2
			if left <= 0:
				break
		if before == 0 and _hand >= 1.0:
			Audio.sfx("paper", -10.0)
		if left > 0:
			_hand = -1.0
			_over = 0.0
	else:
		_still += d
		var v := Input.get_vector("move_left", "move_right", "move_up", "move_down")
		if v.length() > 0.25:
			_lead(_pen + v * d * 95.0)
		if _still > PATIENCE and points() < 2 or _still > PATIENCE * 2.0:
			if points() < 2:
				by_himself()
			else:
				finish()
	queue_redraw()

func _draw() -> void:
	if size.y < 120.0:                       # not laid out yet
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.03, 0.10, 0.66))
	var b := board()
	draw_rect(b.grow(9.0), Color("241510"))
	draw_rect(b.grow(7.0), Color("8a5a34"))
	draw_rect(Rect2(b.position + Vector2(b.size.x * 0.40, -12), Vector2(b.size.x * 0.20, 18)), Color("20242e"))
	draw_rect(Rect2(b.position + Vector2(b.size.x * 0.41, -11), Vector2(b.size.x * 0.18, 15)), Color("a9b2bd"))
	draw_rect(b, Color("f3ecd8"))
	var ink := Color("40424e")
	var u := b.size.x / 330.0
	draw_string(UIKit.font_num, b.position + Vector2(14, 27) * u, "SCHEDULE OF LAMPS DISCONTINUED, 1979 TO 1988", HORIZONTAL_ALIGNMENT_LEFT, 300.0 * u, int(10.5 * u), ink)
	draw_line(b.position + Vector2(14, 33) * u, b.position + Vector2(316, 33) * u, ink, u)
	draw_string(UIKit.font_small, b.position + Vector2(14, 49) * u, above, HORIZONTAL_ALIGNMENT_LEFT, 300.0 * u, int(9.5 * u), Color(ink, 0.62))
	draw_line(b.position + Vector2(14, 55) * u, b.position + Vector2(316, 55) * u, Color(ink, 0.35), u * 0.6)
	draw_string(UIKit.font_bold, b.position + Vector2(14, 73) * u, line, HORIZONTAL_ALIGNMENT_LEFT, 302.0 * u, int(12.0 * u), ink)
	var f := field()
	var hers := Rect2(f.position + Vector2(0, -f.size.y * 0.86), f.size * 0.86)
	write(self, TESS, hers, Color("b03a4a"), 1.5 * u)
	draw_line(hers.position + Vector2(-8 * u, hers.size.y * 0.86), hers.position + Vector2(hers.size.x, hers.size.y * 0.86), Color(ink, 0.6), u * 0.7)
	draw_rect(f, Color(0.95, 0.80, 0.30, 0.10 + 0.05 * sin(_t * 3.0)))
	draw_line(f.position + Vector2(-8 * u, f.size.y * 0.84), f.position + Vector2(f.size.x, f.size.y * 0.84), Color(ink, 0.7), u * 0.8)
	for s in [Vector2(1, 1), Vector2(1, -1)]:
		var x := f.position + Vector2(-20 * u, f.size.y * 0.68)
		draw_line(x - s * 5.0 * u, x + s * 5.0 * u, Color("b03a4a"), 1.8 * u)
	write(self, strokes, f, PEN, 1.9 * u)
	if _over < 0.0 and (InputPrompts.kind != "touch" or _hand >= 0.0):
		var p := f.position + _pen / FIELD * f.size
		draw_line(p, p + Vector2(9, -17) * u, Color("1c2a66"), 4.4 * u)
		draw_line(p + Vector2(1.6, -3.0) * u, p + Vector2(9, -17) * u, PEN.lightened(0.25), 2.8 * u)

## Strokes with round ends; the corners of a quick hand are softened.
static func write(on: CanvasItem, what: Array, r: Rect2, col: Color, width: float = 1.6) -> void:
	for s in what:
		var pts := PackedVector2Array()
		for i in s.size() / 2:
			pts.append(r.position + Vector2(s[i * 2], s[i * 2 + 1]) / FIELD * r.size)
		if pts.size() == 1:
			on.draw_circle(pts[0], width * 0.7, col)
			continue
		var fine := PackedVector2Array()
		for i in pts.size() - 1:
			var a := pts[maxi(i - 1, 0)]
			var d := pts[mini(i + 2, pts.size() - 1)]
			for k in 5:
				fine.append(pts[i].cubic_interpolate(pts[i + 1], a, d, k / 5.0))
		fine.append(pts[-1])
		on.draw_polyline(fine, col, width, true)
		on.draw_circle(fine[0], width * 0.5, col)
		on.draw_circle(fine[-1], width * 0.5, col)
