class_name LineFlaps
extends Control
## The departure board of Lamplight Pier, upper middle of the screen: black flaps with cream letters. On the left the clock in large
## figures, beside it the next three rows: time, service, state. Whatever changes turns over, clack.
##
##   var board := LineFlaps.put(world.hud, stop)            it goes with `stop`, however that ends
##   board.clock(345)                                       minutes: 5:45
##   board.rows([["5:47", "LUGGAGE", ""], ["5:49", "TEA", "LATE 1"], ..])
##   board.words = "A QUARTER OF AN HOUR IN HAND"           what stands under the row of lamps (hud.set_bulbs), which moves down for it
##   board.tally("LATE 7", "BEST 12")                       instead of lamps: two words under the board
##   board.away()

const W := 300.0
const H := 60.0
const TOP := 5.0
const FREE := 201.0              # so far reach Nico's face, bar and money; on a narrow screen the board makes room for them
const CREAM := Color(0.95, 0.92, 0.82)
const COLS := {"ON TIME": Color(0.56, 0.86, 0.60), "LATE": Color(1.0, 0.72, 0.26), "CANCELLED": Color(1.0, 0.45, 0.34)}

var hud: HUD
var whose: Node
var words := "":
	set(v):
		words = v
		queue_redraw()
var _digits := ["", "", ""]
var _was := ["", "", ""]
var _turn := [1.0, 1.0, 1.0]
var _rows: Array = []
var _rows_was: Array = []
var _rows_turn := [1.0, 1.0, 1.0]
var _tally := ["", ""]
var _tally_hit := 0.0

static func put(on: HUD, stop: Node) -> LineFlaps:
	var b := LineFlaps.new()
	b.hud = on
	b.whose = stop
	b.add_to_group("hangs")
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.place(b, Control.PRESET_CENTER_TOP, -W * 0.5, TOP, W, H + 36.0)
	on.add_child(b)
	on.move_child(b, on.bulbs.get_index())
	b._hang(true)
	return b

## The middle of the screen, or as far to the right as it has to be. The lamps go with it.
func _stand() -> void:
	var x := maxf(0.0, FREE + W * 0.5 - hud.size.x * 0.5)
	if offset_left != x - W * 0.5:
		offset_left = x - W * 0.5
		offset_right = x + W * 0.5
		hud.bulbs.offset_left = x - 90.0
		hud.bulbs.offset_right = x + 90.0

## The row of lamps hangs under the board as long as there is one, and messages begin below both.
func _hang(on: bool) -> void:
	var y := TOP + H + 1.0 if on else 25.0
	hud.bulbs.offset_top = y
	hud.bulbs.offset_bottom = y + 12.0
	hud.bulbs_words = 14.0 if on else 0.0
	_ends(on)
	if on:
		_stand()
	else:
		hud.bulbs.offset_left = -90.0
		hud.bulbs.offset_right = 90.0

## The board with the two words under it ends here: bubbles hang below that, and messages (HUD.hangs_to, HUD.board_to).
func _ends(on: bool) -> void:
	var low := TOP + H + (3.0 if _tally[0] == "" else 25.0)
	set_meta("to", low)
	hud.board_to = low + 3.0 if on else 0.0

func away() -> void:
	if is_queued_for_deletion():
		return
	if is_instance_valid(hud):
		_hang(false)
		hud.set_bulbs(0.0, 0)
	queue_free()

static func time(minutes: int) -> String:
	return "%d:%02d" % [minutes / 60, minutes % 60]

func clock(minutes: int, loud: bool = true) -> void:
	var now := time(minutes)
	var parts := [now.get_slice(":", 0), now.right(2).left(1), now.right(1)]
	for i in 3:
		if parts[i] != _digits[i]:
			_was[i] = _digits[i]
			_digits[i] = parts[i]
			_turn[i] = 0.0
	if loud:
		Audio.sfx("clack", -13.0, 0.04, 1.3)

func rows(list: Array) -> void:
	for i in 3:
		var a = list[i] if i < list.size() else null
		var b = _rows[i] if i < _rows.size() else null
		if a != b:
			_rows_turn[i] = 0.0
	_rows_was = _rows
	_rows = list

func tally(left: String, right: String = "") -> void:
	if left != _tally[0]:
		_tally_hit = 1.0
	_tally = [left, right]
	if is_instance_valid(hud):
		_ends(true)
	queue_redraw()

func _process(delta: float) -> void:
	if not is_instance_valid(whose) or not whose.is_inside_tree():
		away()
		return
	_stand()
	var again := false
	for t in [_turn, _rows_turn]:
		for i in 3:
			if t[i] < 1.0:
				t[i] = minf(1.0, t[i] + delta * 8.0)
				again = true
	if _tally_hit > 0.0:
		_tally_hit = maxf(0.0, _tally_hit - delta * 2.5)
		again = true
	if again:
		queue_redraw()

func _draw() -> void:
	var box := Rect2(0, 0, W, H)
	draw_rect(box.grow(3.0), Color(0.05, 0.035, 0.05, 0.96))
	draw_rect(box.grow(2.0), Color(0.62, 0.49, 0.24), false, 1.0)
	for i in 3:
		_card(Rect2([5.0, 40.0, 66.0][i], 6.0, [26.0, 24.0, 24.0][i], 48.0), _digits[i], _was[i], _turn[i])
	for y in [22.0, 38.0]:
		draw_circle(Vector2(35.5, y), 2.0, CREAM, true, -1.0, true)
	for i in 3:
		_row(i, Rect2(98.0, 4.0 + 18.0 * i, W - 102.0, 16.0))
	if words != "":
		_say(Vector2(0, H + 23.0), words, 8, CREAM, W)
	if _tally[0] != "":
		_say(Vector2(0, H + 19.0 + _tally_hit * 2.0), _tally[0], 14 + int(3.0 * _tally_hit), COLS.LATE, W if _tally[1] == "" else W * 0.56, HORIZONTAL_ALIGNMENT_CENTER if _tally[1] == "" else HORIZONTAL_ALIGNMENT_RIGHT)
		_say(Vector2(W * 0.60, H + 18.0), _tally[1], 9, CREAM, W * 0.4, HORIZONTAL_ALIGNMENT_LEFT)

func _say(at: Vector2, s: String, fs: int, col: Color, w: float, how: int = HORIZONTAL_ALIGNMENT_CENTER) -> void:
	draw_string_outline(UIKit.font_bold, at, s, how, w, fs, 4, Color(0.05, 0.03, 0.07, 0.92))
	draw_string(UIKit.font_bold, at, s, how, w, fs, col)

## One flap: the old letter folds up to its hinge, the new one opens out of it.
func _card(r: Rect2, now: String, was: String, k: float) -> void:
	draw_rect(r, Color(0.115, 0.11, 0.13))
	var q := absf(cos(k * PI)) if k < 1.0 else 1.0
	var mid := r.get_center().y
	draw_set_transform(Vector2(0, mid * (1.0 - q)), 0.0, Vector2(1.0, maxf(0.06, q)))
	draw_string(UIKit.font_num, Vector2(r.position.x, mid + 13.0), was if k < 0.5 else now, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 36, CREAM)
	draw_set_transform(Vector2.ZERO)
	draw_line(Vector2(r.position.x, mid), Vector2(r.end.x, mid), Color(0, 0, 0, 0.75), 1.4)

func _row(i: int, r: Rect2) -> void:
	draw_rect(r, Color(0.115, 0.11, 0.13))
	draw_line(Vector2(r.position.x, r.get_center().y), Vector2(r.end.x, r.get_center().y), Color(0, 0, 0, 0.6), 1.0)      # behind the letters: across them a 6 reads as an 8
	var k: float = _rows_turn[i]
	var from: Array = _rows_was if k < 0.5 else _rows
	var q := absf(cos(k * PI)) if k < 1.0 else 1.0
	var mid := r.get_center().y
	if i < from.size():
		var row: Array = from[i]
		var state := str(row[2])
		draw_set_transform(Vector2(0, mid * (1.0 - q)), 0.0, Vector2(1.0, maxf(0.06, q)))
		draw_string(UIKit.font_num, Vector2(r.position.x + 5.0, mid + 4.0), str(row[0]), HORIZONTAL_ALIGNMENT_LEFT, 34, 11, CREAM)
		draw_string(UIKit.font_bold, Vector2(r.position.x + 40.0, mid + 3.7), str(row[1]), HORIZONTAL_ALIGNMENT_LEFT, 88, 10, UIKit.MUSTARD if row.size() > 3 and row[3] else CREAM)
		draw_string(UIKit.font_bold, Vector2(r.end.x - 66.0, mid + 3.5), state, HORIZONTAL_ALIGNMENT_RIGHT, 62, 9, COLS.get("LATE" if state.begins_with("LATE") else state, CREAM))
		draw_set_transform(Vector2.ZERO)
