class_name TrickSign
extends Control
## The sign of the Big Top, under the row of bulbs: what the house remembers. Two plates, the older trick at the left (dim), the last one
## at the right (bright). A new trick pushes the old ones over, the same one again shakes the right plate, and under the left one hangs a
## garland with a paper flower for every BRAVO of the evening (beside the plates the voice from the desk has its place). See HUD.set_sign().

const PLATE := Vector2(86, 13)
const GAP := 4.0
const PUSH := 8.0 / 60.0             # seconds until a new plate stands in its place
const ASK := 40.0 / 60.0             # so long hangs the small word AGAIN?
const BRIGHT := Color(1.0, 0.86, 0.42)
const PAPER := [Color("f06a7a"), Color("f2b83a"), Color("8ad8ff")]

var old := ""
var last := ""
var flowers := 0
var _gone := ""                      # the plate that is being pushed out
var _push := 0.0
var _ask := 0.0
var _bloom := 0.0

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false

func put(a: String, b: String, shake: bool, count: int) -> void:
	if visible and b != last and b != "":
		_gone = old
		_push = PUSH
	if shake:
		_ask = ASK
	elif b != last:
		_ask = 0.0
	if b == "":                      # a BRAVO wipes both, nothing is pushed any more
		_push = 0.0
	if count > flowers:
		_bloom = 0.3
	old = a
	last = b
	flowers = count
	visible = true
	queue_redraw()

## How far down it hangs, with so many flowers.
static func tall(count: int) -> float:
	return PLATE.y + (13.0 if count > 0 else 0.0)

func away() -> void:
	visible = false
	old = ""
	last = ""
	flowers = 0
	_push = 0.0
	_ask = 0.0

func _process(delta: float) -> void:
	if not visible or (_push <= 0.0 and _ask <= 0.0 and _bloom <= 0.0):
		return
	_push = maxf(_push - delta, 0.0)
	_ask = maxf(_ask - delta, 0.0)
	_bloom = maxf(_bloom - delta, 0.0)
	queue_redraw()

func _draw() -> void:
	var u := _push / PUSH
	var step := PLATE.x + GAP
	var x := size.x * 0.5 - PLATE.x - GAP * 0.5
	var shake := sin(_ask * 70.0) * 2.4 * clampf((_ask - 0.3) / 0.36, 0.0, 1.0)
	if u > 0.0 and _gone != "":
		_plate(x - step * (1.0 - u), _gone, 0.0, u * 0.7)
	_plate(x + step * u, old, u, 1.0)
	_plate(x + step + shake + step * 0.35 * u, last, 1.0, 1.0 - u * u)
	if _ask > 0.0:
		var a := clampf(_ask * 6.0, 0.0, 1.0)
		draw_set_transform(Vector2(x + step + PLATE.x - 14.0, PLATE.y + 3.0), deg_to_rad(-6.0))
		_words("AGAIN?", Vector2(-34, 5), 68.0, 12, Color(1.0, 0.72, 0.60, a))
		draw_set_transform(Vector2.ZERO)
	var n := mini(flowers, 8)
	var thread := PackedVector2Array([Vector2(x + 2.0, PLATE.y + 1.0)])
	var at := PackedVector2Array()
	for i in n:
		var u2 := (i + 0.5) / n
		at.append(Vector2(x + PLATE.x * (0.5 + (u2 - 0.5) * minf(1.0, n * 0.15 + 0.1)), PLATE.y + 5.0 + 3.0 * sin(PI * u2)))
		thread.append(at[i])
	thread.append(Vector2(x + PLATE.x - 2.0, PLATE.y + 1.0))
	if n > 0:
		draw_polyline(thread, Color(0.05, 0.03, 0.07, 0.85), 2.4, true)
		draw_polyline(thread, Color("b99a64"), 1.0, true)
	for i in n:
		_flower(at[i], 1.0 + (2.0 * _bloom if i == flowers - 1 else 0.0), PAPER[i % PAPER.size()])

## `light` 1 = the last trick, 0 = the older one. An empty plate is a dark board with two screws.
func _plate(x: float, s: String, light: float, alpha: float) -> void:
	var r := Rect2(Vector2(x, 0), PLATE)
	draw_rect(r.grow(1.0), Color(0.05, 0.03, 0.07, 0.9 * alpha))
	var face := Color("3a1420").lerp(Color("8e1f2c"), light) if s != "" else Color("241620")
	draw_rect(r, Color(face, 0.95 * alpha))
	draw_rect(r.grow(-1.0), Color(BRIGHT.darkened(0.45 * (1.0 - light)), (0.75 if s != "" else 0.22) * alpha), false, 1.0)
	if s != "":
		_words(s, Vector2(x, 10), PLATE.x, 10, Color(BRIGHT.lerp(Color("c9b48c"), 1.0 - light), alpha))

func _words(s: String, at: Vector2, w: float, fs: int, col: Color) -> void:
	var f: Font = UIKit.font_bold if UIKit.font_bold else UIKit.body_font()
	while fs > 7 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w - 6.0:
		fs -= 1
	draw_string_outline(f, at, s, HORIZONTAL_ALIGNMENT_CENTER, w, fs, 3, Color(0.05, 0.03, 0.07, 0.9 * col.a))
	draw_string(f, at, s, HORIZONTAL_ALIGNMENT_CENTER, w, fs, col)

func _flower(at: Vector2, k: float, col: Color) -> void:
	draw_circle(at, 5.2 * k, Color(0.05, 0.03, 0.07, 0.8), true, -1.0, true)
	for i in 5:
		draw_circle(at + Vector2.from_angle(TAU * i / 5.0 - 0.3) * 2.6 * k, 2.0 * k, col, true, -1.0, true)
	draw_circle(at, 1.5 * k, Color("fff3c4"), true, -1.0, true)
