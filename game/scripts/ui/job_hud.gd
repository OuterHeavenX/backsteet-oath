class_name JobHud
extends Control
## What a call, a bout or a ride puts on the screen (docs/AFTER_HOURS.md, On the screen), and the enamel plate of a street lamp that
## has just gone on. Everything is drawn over sky and roofs, away from both thumbs; whoever starts a job calls these, After.finish
## clears them:
##
##   hud.job.strip("APPLAUSE", 0.4, UIKit.MUSTARD, [0.5])     a slanted bar under the clock; marks are lines on it
##   hud.job.slip("HEAT 3", "level")                          a chip under Nico's plate
##   hud.job.board3([["6:15", "MIND THE DOORS"], ..])         the departure board at the right, the first row in mustard
##   hud.job.lamp_plate("LAMP 28: ..", "Signed: ..", 1)       the plate of a lamp, by itself gone after 170 ticks
##   hud.job.clear()

const BACK := Color(0.05, 0.035, 0.07, 0.72)

var strip_label := ""
var strip_col := UIKit.MUSTARD
var strip_marks: Array = []
var strip_text := ""             # a few words at the right end, "3 of 5"
var _v := 0.0
var _want := 0.0
var _hit := 0.0                  # the bar jumps for a moment when it moves
var slip_text := ""
var slip_icon: Texture2D
var _slip_new := 0.0
var rows: Array = []
var _flap: Array = [1.0, 1.0, 1.0]
var _old: Array = []
var plate_name := ""
var plate_sub := ""
var plate_lamp := 0
var plate_t := 0.0
const PLATE_SECS := 2.85

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)

func clear() -> void:
	strip()
	slip()
	board3()

## "" = off. `value` 0 to 1 may go beyond 1 (the bar is full then and glows).
func strip(label: String = "", value: float = 0.0, col: Color = UIKit.MUSTARD, marks: Array = [], text: String = "") -> void:
	if label != strip_label:
		_v = value
	elif value > _want + 0.001:
		_hit = 1.0
	strip_label = label
	_want = value
	strip_col = col
	strip_marks = marks
	strip_text = text
	queue_redraw()

## `icon`: a picture or the name of an icon.
func slip(text: String = "", icon = null) -> void:
	if text != slip_text and text != "":
		_slip_new = 1.0
	slip_text = text
	slip_icon = SpriteLib.icon(icon) if icon is String else icon
	queue_redraw()

## At most three rows of [left, right] or [left, right, true]: true = in mustard; without any the first one is.
func board3(list: Array = []) -> void:
	for i in 3:
		var a = list[i] if i < list.size() else null
		var b = rows[i] if i < rows.size() else null
		if a != b:
			_flap[i] = 0.0
	_old = rows
	rows = list
	queue_redraw()

func lamp_plate(title: String, sub: String = "", lamp: int = 0) -> void:
	plate_name = title
	plate_sub = sub
	plate_lamp = lamp
	plate_t = PLATE_SECS
	queue_redraw()

## Messages begin below whatever hangs here.
func below() -> float:
	if plate_t > 0.0:
		return 88.0
	return 66.0 if strip_label != "" else 0.0

func busy() -> bool:
	return strip_label != "" or not rows.is_empty()

func _process(delta: float) -> void:
	var again := false
	if _v != _want:
		_v = move_toward(_v, _want, delta * maxf(0.6, absf(_want - _v) * 5.0))
		again = true
	for k in ["_hit", "_slip_new"]:
		if get(k) > 0.0:
			set(k, maxf(0.0, get(k) - delta * 3.0))
			again = true
	for i in 3:
		if _flap[i] < 1.0:
			_flap[i] = minf(1.0, _flap[i] + delta * 7.5)
			again = true
	if plate_t > 0.0 and not get_tree().paused:
		plate_t -= delta
		again = true
	if again:
		queue_redraw()

func _draw() -> void:
	if strip_label != "":
		_draw_strip()
	if slip_text != "":
		_draw_slip()
	if not rows.is_empty():
		_draw_board()
	if plate_t > 0.0:
		_draw_lamp_plate()

func _words(f: Font, at: Vector2, s: String, fs: int, col: Color, w: float = -1.0, how: int = HORIZONTAL_ALIGNMENT_LEFT, ink: int = 4) -> void:
	draw_string_outline(f, at, s, how, w, fs, ink, Color(0.05, 0.03, 0.07, 0.92 * col.a))
	draw_string(f, at, s, how, w, fs, col)

func _draw_strip() -> void:
	var w := 220.0
	var x := (size.x - w) * 0.5
	_words(UIKit.font_bold, Vector2(x, 51), strip_label, 9, UIKit.CREAM, w, HORIZONTAL_ALIGNMENT_CENTER if strip_text == "" else HORIZONTAL_ALIGNMENT_LEFT)
	if strip_text != "":
		_words(UIKit.font_num, Vector2(x, 51), strip_text, 9, strip_col, w, HORIZONTAL_ALIGNMENT_RIGHT)
	var r := Rect2(x, 54 - _hit, w, 8 + _hit)
	draw_colored_polygon(HUD._skew_rect(r.grow(1.5), 3.0), Color(0.04, 0.03, 0.06, 0.9))
	draw_colored_polygon(HUD._skew_rect(r, 3.0), Color(0.2, 0.15, 0.24))
	var k := clampf(_v, 0.0, 1.0)
	if k > 0.0:
		var f := Rect2(r.position, Vector2(maxf(4.0, w * k), r.size.y))
		draw_colored_polygon(HUD._skew_rect(f, 3.0), strip_col.lightened(0.35 * _hit))
		draw_colored_polygon(HUD._skew_rect(Rect2(f.position, Vector2(f.size.x, 3.0)), 1.0), Color(1, 1, 1, 0.24))
	for m in strip_marks:
		var mx := x + w * float(m)
		draw_line(Vector2(mx + 2.0, r.position.y - 1.0), Vector2(mx, r.end.y + 1.0), UIKit.CREAM if _v >= float(m) else Color(1, 1, 1, 0.5), 1.5)

func _draw_slip() -> void:
	var f := UIKit.font_bold
	var w := f.get_string_size(slip_text, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x + (32.0 if slip_icon else 16.0)
	var r := Rect2(4, 60, minf(w, 170.0), 17)
	draw_colored_polygon(PackedVector2Array([r.position, Vector2(r.end.x + 5, r.position.y), Vector2(r.end.x, r.end.y), Vector2(r.position.x, r.end.y)]), BACK.lerp(Color(UIKit.MUSTARD, 0.8), _slip_new * 0.7))
	draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x, r.end.y), Color(UIKit.MUSTARD, 0.55), 1.0)
	var x := 12.0
	if slip_icon:
		draw_texture_rect(slip_icon, Rect2(8, 61, 15, 15), false)
		x = 27.0
	_words(f, Vector2(x, 72.5), slip_text, 10, UIKit.CREAM, -1.0, HORIZONTAL_ALIGNMENT_LEFT, 3)

func _draw_board() -> void:
	var over: bool = get_parent().world != null and get_parent().world.touch != null and get_parent().world.touch.visible and not get_parent().world.touch.docked
	var w := 176.0
	var x := size.x - w - (84.0 if over else 6.0)
	var y := 34.0 if over else 8.0
	var h := 15.0
	draw_style_box(SheetKit.flat(Color(0.03, 0.03, 0.04, 0.94), 3.0, Color(0.42, 0.4, 0.38), 1), Rect2(x - 4, y - 3, w + 8, h * rows.size() + 7))
	var hot := rows.any(func(r): return r.size() > 2 and r[2])
	for i in rows.size():
		var r: Array = rows[i]
		var yy := y + h * i
		var lit: bool = (r.size() > 2 and r[2]) or (not hot and i == 0)
		var col := UIKit.MUSTARD if lit else Color(0.93, 0.92, 0.88)
		var k: float = _flap[i]
		draw_rect(Rect2(x, yy, w, h - 1.5), Color(0.1, 0.1, 0.12))
		draw_line(Vector2(x, yy + h * 0.5 - 0.5), Vector2(x + w, yy + h * 0.5 - 0.5), Color(0, 0, 0, 0.7), 1.0)
		if k < 1.0:      # the flap turns: the letters are squeezed towards its hinge and open again
			var q := absf(cos(k * PI))
			draw_set_transform(Vector2(0, (yy + h * 0.5) * (1.0 - q)), 0.0, Vector2(1.0, maxf(0.06, q)))
			if k < 0.5 and i < _old.size():
				r = _old[i]
		draw_string(UIKit.font_num, Vector2(x + 4, yy + 10.5), str(r[0]), HORIZONTAL_ALIGNMENT_LEFT, 44, 10, col)
		draw_string(UIKit.font_bold, Vector2(x + 46, yy + 10.5), str(r[1]), HORIZONTAL_ALIGNMENT_LEFT, w - 50, 9, col)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

## White enamel, blue letters, two screws and a scratch: the kind of plate Greyline unscrewed a hundred times.
func _draw_lamp_plate() -> void:
	var t := PLATE_SECS - plate_t
	var inn := clampf(t / 0.28, 0.0, 1.0)
	var out := clampf(plate_t / 0.3, 0.0, 1.0)
	var k := minf(1.0 - pow(1.0 - inn, 3.0), out)
	var font := UIKit.font_big
	var tw := maxf(font.get_string_size(plate_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 11 if plate_sub != "" else 12).x, UIKit.font_bold.get_string_size(plate_sub, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x)
	var w := clampf(tw + 62.0, 200.0, minf(380.0, size.x - 20.0))
	var r := Rect2((size.x - w) * 0.5, lerpf(-44.0, 42.0, k), w, 40)
	var white := Color(0.95, 0.94, 0.89)
	var blue := Color(0.09, 0.15, 0.36)
	draw_style_box(SheetKit.flat(Color(0, 0, 0, 0.4), 6.0), Rect2(r.position + Vector2(0, 3), r.size))
	draw_style_box(SheetKit.flat(blue, 6.0, white, 2), r)
	draw_style_box(SheetKit.flat(Color(0, 0, 0, 0), 4.0, Color(white, 0.45), 1), r.grow(-4.0))
	for x in [r.position.x + 7.0, r.end.x - 7.0]:
		draw_circle(Vector2(x, r.position.y + 20.0), 1.8, Color(0.55, 0.55, 0.6), true, -1.0, true)
	var tex := SpriteLib.ui2("lamps")
	if tex:
		var on := 1 if t > 0.36 and not (t > 0.44 and t < 0.52) else 0
		if on:
			draw_circle(r.position + Vector2(28, 22), 19.0, Color(1.0, 0.85, 0.5, 0.22), true, -1.0, true)
		draw_texture_rect_region(tex, Rect2(r.position + Vector2(12, 3), Vector2(32, 32)), Rect2(plate_lamp * 128, on * 128, 128, 128))
	var x0 := r.position.x + 48.0
	if plate_sub == "":
		draw_string(font, Vector2(x0, r.position.y + 24.5), plate_name, HORIZONTAL_ALIGNMENT_LEFT, w - 60.0, 12, white)
		return
	draw_string(font, Vector2(x0, r.position.y + 18.5), plate_name, HORIZONTAL_ALIGNMENT_LEFT, w - 60.0, 11, white)
	draw_string(UIKit.font_bold, Vector2(x0, r.position.y + 31.0), plate_sub, HORIZONTAL_ALIGNMENT_LEFT, w - 60.0, 9, Color(1.0, 0.85, 0.5))
