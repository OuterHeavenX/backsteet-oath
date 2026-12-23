class_name LetterCard
extends Control
## A letter of August 31, 1939, in three sides (docs/after_hours/4_story.md, Twelve letters): the envelope with its stamp, what stands in
## it, and the back. Every tap or any button turns it over; after the last side it goes away.
##
##   await LetterCard.read({"to": "Miss D. Kessler, 37 Kettle Street", "text": "..", "stamp": 3, "back": "NOT YET"})
##   await LetterCard.read({"text": "..", "reply": true})        her answer of 1988: one side, a modern stamp of 25 cents
##
## A room that goes away takes the card along: whoever waits here goes on.

const INK := Color("2b2f5e")


signal closed
var letter: Dictionary = {}
var side := 0
var sides: Array = ["front", "text", "back"]
var _t := 0.0
var _turn := 1.0                         # 0 .. 1: the card turns over

static func read(what: Dictionary) -> void:
	if Story.world == null or not is_instance_valid(Story.world) or Story.world.room == null:
		return
	var c := LetterCard.new()
	c.letter = what
	if what.get("reply", false):
		c.sides = ["text"]
	Story.world.ui_layer.add_child(c)
	var room: Node = Story.world.room
	while is_instance_valid(c) and not c.is_queued_for_deletion() and is_instance_valid(room) and room.is_inside_tree():
		await c.get_tree().process_frame
	if is_instance_valid(c) and not c.is_queued_for_deletion():
		c.queue_free()

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UIKit.apply(self)
	process_mode = Node.PROCESS_MODE_PAUSABLE
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.2)
	Audio.sfx("paper_slide", -4.0)

func _process(d: float) -> void:
	_t += d
	_turn = minf(_turn + d * 5.0, 1.0)
	queue_redraw()

func _input(e: InputEvent) -> void:
	var tap: bool = (e is InputEventScreenTouch or e is InputEventMouseButton) and e.is_pressed()
	var button: bool = e.is_pressed() and not e.is_echo() and ["interact", "punch", "kick", "jump", "guard", "ui_accept"].any(func(a): return e.is_action_pressed(a))
	if not tap and not button:
		return
	get_viewport().set_input_as_handled()
	if _t > 0.35:
		turn_over()

func turn_over() -> void:
	_t = 0.0
	if side >= sides.size() - 1:
		closed.emit()
		queue_free()
		return
	side += 1
	_turn = 0.0
	Audio.sfx("page_turn", -6.0)

func _draw() -> void:
	if size.y < 120.0:                       # not laid out yet
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.03, 0.09, 0.72))
	var w := minf(size.x * 0.62, (size.y - 60.0) * 1.5)
	var box := Vector2(w, w * (480.0 / 780.0 if sides[side] != "text" else 0.66))
	var k := absf(cos(_turn * PI)) if _turn < 1.0 else 1.0
	draw_set_transform(size * 0.5 + Vector2(0, -8), -0.012, Vector2(maxf(k, 0.04), 1.0))
	var r := Rect2(-box * 0.5, box)
	match str(sides[side]):
		"front":
			_picture("paper_letter", r)
			if int(letter.get("stamp", 3)) != 3:
				_stamp(Rect2(r.position + box * Vector2(0.80, 0.04), box * Vector2(0.17, 0.29)), int(letter.stamp))
			var at := r.position + box * Vector2(0.17, 0.60)
			for row in str(letter.get("to", "")).split(", "):
				draw_string(UIKit.font_bold, at, row, HORIZONTAL_ALIGNMENT_LEFT, box.x * 0.78, int(box.y * 0.088), INK)
				at.y += box.y * 0.108
		"text":
			if letter.get("reply", false):
				_picture("paper_reply", r)
			else:
				draw_rect(r.grow(2.0), Color("5b4630"))
				draw_rect(r, Color("efe0b8"))
				for i in range(1, 9):
					draw_line(r.position + Vector2(w * 0.05, box.y * i * 0.108), r.position + Vector2(w * 0.95, box.y * i * 0.108), Color(0.35, 0.42, 0.62, 0.16), 1.0)
				draw_line(r.position + Vector2(w * 0.5, 2), r.position + Vector2(w * 0.5, box.y - 2), Color(0.35, 0.22, 0.1, 0.12), 2.0)
			var text := str(letter.get("text", ""))
			var high := 0.0
			var fs := int(box.y * 0.088)
			var wide := box.x * (0.86 if not letter.get("reply", false) else 0.82)
			while fs > 9:
				high = UIKit.font_bold.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, wide, fs).y
				if high < box.y * (0.84 if not letter.get("reply", false) else 0.62):
					break
				fs -= 1
			var top := (box.y - high) * 0.5 if not letter.get("reply", false) else box.y * 0.32
			draw_multiline_string(UIKit.font_bold, r.position + Vector2((box.x - wide) * 0.5, top + UIKit.font_bold.get_ascent(fs)), text, HORIZONTAL_ALIGNMENT_LEFT, wide, fs, -1, Color("3a2a3a"))
		"back":
			_picture("paper_letter_back", r)
			if letter.has("back"):              # in pencil, by a careful hand
				draw_set_transform(size * 0.5 + Vector2(0, -8) + Vector2(box.x * 0.17, -box.y * 0.36), 0.12, Vector2(maxf(k, 0.04), 1.0))
				draw_string(UIKit.font_bold, Vector2.ZERO, str(letter.back), HORIZONTAL_ALIGNMENT_LEFT, -1, int(box.y * 0.10), Color(0.28, 0.26, 0.30, 0.86))
	draw_set_transform(Vector2.ZERO)
	if _t > 1.4:                             # a small arrow that breathes: there is more, or this was all
		var at := size * 0.5 + Vector2(w * 0.5 + 16.0, box.y * 0.5 - 18.0 + sin(_t * 4.0) * 2.0)
		draw_colored_polygon(PackedVector2Array([at, at + Vector2(0, 14), at + Vector2(10, 7)]), UIKit.MUSTARD)

func _picture(id: String, r: Rect2) -> void:
	var t: Texture2D = SpriteLib.tex("res://assets/papers/%s.webp" % id)
	if t != null:
		draw_texture_rect(t, r, false)
	else:
		draw_rect(r, Color("e6d2a0"))

## The stamp that gives him away: in 1939 a letter was three cents, this one says fifteen.
func _stamp(r: Rect2, cents: int) -> void:
	draw_rect(r.grow(1.5), Color("f4ecd6"))
	draw_rect(r.grow(-1.0), Color("2f5fa8"))
	draw_string(UIKit.font_num, r.position + Vector2(0, r.size.y * 0.66), str(cents), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, int(r.size.y * 0.5), Color("f4ecd6"))
	draw_string(UIKit.font_num, r.position + Vector2(0, r.size.y * 0.9), "CENTS", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, int(r.size.y * 0.18), Color("f4ecd6"))
