extends AfterPart
## The eight words (docs/after_hours/1_calls.md 8.4). Men with buckets come to write HALF PRICE, TOLL, CLOSED on a wall, and never get
## further than a few letters. When such a call has been won for the first time somebody who lives there finishes the word in his own way,
## and it stays for good: flag nc_word_<place>. This part hangs it in its street; call_paint.gd writes the letters.
##
##   After.parts.words.hang(room, "old_quarter", true)      the word appears, letter by letter; without `true` it hangs there
##   Words.left(x, "TOLL")                                  where the first letter on a wall at x stands; both words begin there

## The place on the lamp map -> [street, picture, what it says, color, size of the letters]
const WORDS := {
	"old_quarter": ["oq_chainlot", "word_home", "HOME", ["e8534a", "f2b63c", "4aa3d8", "6cc26a"], 26],
	"canal_market": ["cm_gate", "word_lamp", "T", ["ffd27a"], 30],
	"ironworks": ["iy_spur", "word_agnes", "AGNES", ["e2b23e"], 24],
	"neon_mile": ["nm_marquee", "word_sorry", "SORRY IT TOOK SO LONG", ["f6e9d2"], 17],
	"underline": ["ul_tunnel", "word_kettle", "KETTLE'S ON", ["f2ead8"], 20],
	"floodgate": ["fr_pumpstation", "word_nico", "NICO", ["f4f1ea", "f7c6d4", "bfe0f2", "f4f1ea"], 24],
	"boardwalk": ["bw_steps", "word_come", "COME IN", ["fbf7ee"], 24],
	"uptown": ["up_velvet", "word_chair", "PULL UP A CHAIR", ["e9d9a8"], 16]}
const STEP := 15.0
const BASE := 172.0                  # the foot of the letters: above the heads of whoever stands before the wall

func root() -> String:
	return "calls"

func enter(room) -> void:
	for place in WORDS:
		if WORDS[place][0] == room.room_id and GameState.check("gate:calls & nc_word_%s" % place):
			hang(room, place)

func hang(room, place: String, fresh: bool = false) -> Node2D:
	if not WORDS.has(place) or WORDS[place][0] != room.room_id:
		return null
	for c in room.get_children():
		if c is Finished:
			return c
	var w := Finished.new()
	w.row = WORDS[place]
	w.shown = 0.0 if fresh else 1.0
	for c in own().get("calls", []):
		if c.get("kind", "") == "paint" and c.get("place", "") == place:
			w.position = Vector2(left(float(c.x[0]), str(c.word)), BASE)
	w.z_index = -12
	room.add_child(w)
	return w

static func left(x: float, word: String) -> float:
	return maxf(10.0, x - word.length() * STEP * 0.5)

## The finished word. A picture of its own, or until it is painted, the letters in their colors.
class Finished extends Node2D:
	var row: Array = []
	var shown := 1.0

	func _process(d: float) -> void:
		if shown < 1.0:
			shown = minf(1.0, shown + d * 0.9)
			queue_redraw()

	func _draw() -> void:
		if SpriteLib.has_thing(str(row[1])):
			SpriteLib.draw_thing(self, str(row[1]), 0, Vector2.ZERO, Color(1, 1, 1, shown))
			return
		var f: Font = UIKit.font_big if UIKit.font_big != null else ThemeDB.fallback_font
		var t := str(row[2])
		var fs := float(row[4])
		var at := Vector2.ZERO
		if t == "T":                 # a street lamp made of a T
			var glow := Color(1.0, 0.85, 0.5)
			for i in 4:
				draw_circle(Vector2(7, -30), 20.0 - i * 4.0, Color(glow, 0.10 * shown))
			draw_line(Vector2(7, 0), Vector2(7, -28), Color("f2ead8", shown), 3.0)
			draw_line(Vector2(0, -28), Vector2(14, -28), Color("f2ead8", shown), 3.0)
			draw_circle(Vector2(7, -34), 4.0, Color(glow, shown))
			return
		for i in t.length():
			if float(i) / t.length() > shown:
				break
			var c := t[i]
			var size := int(fs)
			if t.begins_with("SORRY"):
				size = maxi(7, int(fs - i * 0.5))        # he ran out of wall
			var tilt := (0.10 * sin(i * 2.3)) if t in ["COME IN", "NICO", "HOME"] else 0.0
			draw_set_transform(at, tilt)
			if t == "HOME" and c == "O":
				draw_circle(Vector2(9, -9), 9.0, Color("1a1226"))
				draw_circle(Vector2(9, -9), 8.0, Color("d9732e"))
				draw_line(Vector2(1, -9), Vector2(17, -9), Color("7a3416"), 1.0)
				draw_line(Vector2(9, -17), Vector2(9, -1), Color("7a3416"), 1.0)
				at.x += 20.0
				continue
			var col := Color(str(row[3][i % row[3].size()]))
			draw_string_outline(f, Vector2.ZERO, c, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 4, Color("1a1226"))
			draw_string(f, Vector2.ZERO, c, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
			at.x += f.get_string_size(c, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + 1.0
		draw_set_transform(Vector2.ZERO)
		if t == "NICO":              # and next to it somebody taller than the house
			var x := at.x + 14.0
			var chalk := Color("f4f1ea", shown)
			draw_polyline(PackedVector2Array([Vector2(x + 16, 0), Vector2(x + 16, -16), Vector2(x + 25, -24), Vector2(x + 34, -16), Vector2(x + 34, 0)]), chalk, 1.6)
			draw_arc(Vector2(x, -32), 4.0, 0, TAU, 12, chalk, 1.6)
			draw_line(Vector2(x, -28), Vector2(x, -12), chalk, 1.6)
			draw_polyline(PackedVector2Array([Vector2(x - 6, 0), Vector2(x, -12), Vector2(x + 6, 0)]), chalk, 1.6)
			draw_line(Vector2(x - 8, -22), Vector2(x + 8, -24), chalk, 1.6)
