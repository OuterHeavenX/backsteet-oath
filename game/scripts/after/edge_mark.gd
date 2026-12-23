class_name EdgeMark
extends Node2D
## Small signs at the edge of the picture for what goes on outside it: a wall that is being painted, a thief who is far ahead. They
## point there and say a few letters. One for each side; the nearest wins.
##
##   EdgeMark.put(room, func(): return [[x, "HAL_"], [x2, "TO__"]])      asked in every tick; whoever is in the picture gets no sign

const Y := 128.0

var room: Node
var ask := Callable()
var _show := [["", 0.0], ["", 0.0]]        # west, east: words, how clearly
var _t := 0

static func put(r: Node, what: Callable) -> EdgeMark:
	var m := EdgeMark.new()
	m.room = r
	m.ask = what
	m.z_index = 40
	r.add_thing(m, r.fx_root)
	return m

func tick() -> void:
	_t += 1
	var best := [INF, INF]
	var words := ["", ""]
	if ask.is_valid():
		for w in ask.call():
			var x := float(w[0])
			var i := 0 if x < room.cam_left() else 1
			var far: float = room.cam_left() - x if i == 0 else x - room.cam_right()
			if far > 4.0 and far < best[i]:
				best[i] = far
				words[i] = str(w[1])
	for i in 2:
		if words[i] != "":
			_show[i][0] = words[i]
		_show[i][1] = move_toward(float(_show[i][1]), 1.0 if words[i] != "" else 0.0, 0.08)
	queue_redraw()

func _draw() -> void:
	var f: Font = UIKit.font_bold if UIKit.font_bold != null else ThemeDB.fallback_font
	for i in 2:
		var a := float(_show[i][1])
		if a <= 0.0:
			continue
		var s := -1.0 if i == 0 else 1.0
		var x: float = (room.cam_left() + 9.0 if i == 0 else room.cam_right() - 9.0) + s * 2.0 * sin(_t * 0.15)
		var tip := PackedVector2Array([Vector2(x + s * 5.0, Y), Vector2(x - s * 5.0, Y - 8.0), Vector2(x - s * 5.0, Y + 8.0)])
		draw_colored_polygon(tip, Color(CombatMarks.USE_COL, a))
		draw_polyline(PackedVector2Array([tip[0], tip[1], tip[2], tip[0]]), Color(CombatMarks.INK, a * 0.8), 1.4, true)
		var t := str(_show[i][0])
		var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		var at := Vector2(x - s * 10.0 - (0.0 if i == 0 else w), Y + 4.0)
		draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 4, Color(CombatMarks.INK, a))
		draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1.0, 0.95, 0.82, a))
