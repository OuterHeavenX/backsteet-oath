class_name LineBoard
extends Menu
## The board in the Lower Landing (docs/AFTER_HOURS.md, Line 4): where a service begins, how hot, and what Arthur would like today. Five glasses
## on the gold line, the landing in the east as on the wall: dark = nobody has been there, amber = its guardian is still there and the
## service begins with him on the platform, green = open, and it goes on from there. A second touch on the same glass starts.
##
##   var what: Dictionary = await LineBoard.choose(world, line)        {} = nothing, or {"from": "sx_salt", "heat": 2}

signal answered

const ARM_MS := 250
const GLASS := Vector2(100, 116)         # what a finger finds: more than 88 points on every screen
const GREEN := Color("17352b")
const GOLD := Color("d8a840")
const CREAM := Color("f2ecd8")

var line: AfterPart
var at := "landing"
var heat := 0
var glasses: Array = []
var start: SheetKit.Card
var note: Label
var heat_label: Label
var heat_note: Label
var steps: Array = []
var _what: Dictionary = {}
var _born := 0
var _out := false

static func choose(w: Node, l: AfterPart) -> Dictionary:
	var m := LineBoard.new()
	m.line = l
	w.push_menu(m)
	await m.answered
	return m._what

func build() -> void:
	var vs := get_viewport_rect().size
	_born = Time.get_ticks_msec()
	dim = ColorRect.new()
	dim.color = Color(0.02, 0.03, 0.03, 0.88)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var day: bool = line.day()
	var wish: Dictionary = line.wish_row()
	var tall := 232.0 + (56.0 if day else 0.0) + (38.0 if not wish.is_empty() else 0.0) + 56.0
	var low: bool = day and tall + 10.0 > vs.y           # a wide screen or a phone: the heat stands between BACK and START
	if low:
		tall -= 42.0
	var w := minf(vs.x - 24.0, 620.0)
	var x := (vs.x - w) * 0.5
	var y := maxf(6.0, (vs.y - tall) * 0.5)
	var back := Control.new()
	back.position = Vector2(x, y)
	back.size = Vector2(w, 224)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back.draw.connect(_draw_board.bind(back))
	add_child(back)
	at = line.last_from()
	heat = clampi(int(line.book().get("hot", 0)), 0, line.top_heat())
	var gap := (w - 24.0 - 5.0 * GLASS.x) / 4.0
	var all := ["landing"] + LineDoors.STATIONS
	for i in 5:
		var g := Glass.new()
		g.board = self
		g.id = all[i]
		g.state = line.glass(all[i])
		g.size = GLASS
		g.position = Vector2(x + w - 12.0 - GLASS.x - (GLASS.x + gap) * i, y + 48)
		add_child(g)
		glasses.append(g)
		if g.id == at:
			first_focus = g
	note = SheetKit.label("", 12.0, CREAM, UIKit.font_bold)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.position = Vector2(x + 16, y + 176)
	note.size = Vector2(w - 32, 40)
	add_child(note)
	y += 232.0
	if not wish.is_empty():
		var l := SheetKit.label("%s  %s" % [line.words("wish"), str(wish.say)], 11.0, UIKit.MUSTARD, UIKit.font_bold)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.position = Vector2(x + 4, y)
		l.size = Vector2(w - 8, 32)
		add_child(l)
		y += 34.0 if low else 38.0
	if day:
		heat_note = SheetKit.label("", 10.5, UIKit.DIM, UIKit.font_bold)
		heat_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		heat_note.position = Vector2(x + 4, y) if low else Vector2(x + 236, y + 9)
		heat_note.size = Vector2(w - 8, 16) if low else Vector2(w - 240, 34)
		add_child(heat_note)
		if low:
			y += 18.0
		var hx := x + (130.0 if low else 0.0)
		for d in [-1, 1]:
			var b := SheetKit.button("-" if d < 0 else "+", hotter.bind(d))
			b.position = Vector2(hx + (0.0 if d < 0 else (152.0 if low else 164.0)), y)
			b.size = Vector2(54, 50) if low else Vector2(60, 48)
			add_child(b)
			steps.append(b)
		heat_label = SheetKit.label("", 15.0, UIKit.CREAM, UIKit.font_big)
		heat_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		heat_label.position = Vector2(hx + (56 if low else 62), y + 14)
		heat_label.size = Vector2(94 if low else 100, 20)
		add_child(heat_label)
		if not low:
			y += 56.0
	var b := SheetKit.button(line.words("back"), _choose.bind(false))
	b.position = Vector2(x, y)
	b.size = Vector2(120, 50)
	add_child(b)
	start = SheetKit.button(line.words("start"), _choose.bind(true), 0.0, UIKit.MUSTARD)
	start.position = Vector2(x + w - (230 if low else 250), y)
	start.size = Vector2(230 if low else 250, 50)
	add_child(start)
	_tell()

## The board is read by itself: no bars behind it.
func _ready() -> void:
	super._ready()
	if host and host.get("hud") != null:
		host.hud.visible = false

func _exit_tree() -> void:
	if host and is_instance_valid(host) and host.get("hud") != null and is_instance_valid(host.hud):
		host.hud.visible = true

func pick(id: String) -> void:
	if at == id and Time.get_ticks_msec() > _born + ARM_MS:
		_choose(true)
		return
	at = id
	for g in glasses:
		if g.id == id:
			g.grab_focus()
	_tell()

func hotter(d: int) -> void:
	heat = clampi(heat + d, 0, line.top_heat())
	_tell()

func _tell() -> void:
	note.text = line.from_text(at)
	start.disabled = line.glass(at) == "dark"
	for g in glasses:
		g.queue_redraw()
	if heat_label != null:
		heat_label.text = "%s %d" % [line.words("heat"), heat]
		heat_note.text = line.words("heat_sub").replace("{p}", str(roundi(heat * line.num("bag", "heat_pay", 0.25) * 100.0))) if heat > 0 else line.words("heat_none")
		steps[0].disabled = heat <= 0
		steps[1].disabled = heat >= line.top_heat()

func _choose(go: bool) -> void:
	if _out or (go and line.glass(at) == "dark"):
		return
	_out = true
	if go:
		Audio.sfx("ui_confirm", -4.0, 0.0)
		_what = {"from": at, "heat": heat}
	close()
	answered.emit()

func _unhandled_input(event: InputEvent) -> void:
	if is_top() and (event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause")):
		get_viewport().set_input_as_handled()
		Audio.sfx("ui_cancel", -6.0, 0.0)
		_choose(false)
	else:
		super._unhandled_input(event)

func _draw_board(c: Control) -> void:
	var r := Rect2(Vector2.ZERO, c.size)
	c.draw_style_box(SheetKit.flat(Color(0, 0, 0, 0.5), 8.0), Rect2(Vector2(0, 5), r.size))
	c.draw_style_box(SheetKit.flat(GREEN, 8.0, CREAM, 2), r)
	c.draw_style_box(SheetKit.flat(Color(0, 0, 0, 0), 5.0, Color(GOLD, 0.6), 1), r.grow(-6.0))
	for p in [Vector2(13, 13), Vector2(r.end.x - 13, 13), Vector2(13, r.end.y - 13), Vector2(r.end.x - 13, r.end.y - 13)]:
		c.draw_circle(p, 2.4, Color("8a8f86"), true, -1.0, true)
	c.draw_string(UIKit.font_big, Vector2(24, 28), line.words("title"), HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(16.0), CREAM)
	c.draw_string(UIKit.font_bold, Vector2(24, 43), line.words("board_sub"), HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(9.5), Color(CREAM, 0.7))
	var y := 48.0 + 40.0
	c.draw_line(Vector2(20, y), Vector2(r.end.x - 62.0, y), GOLD.darkened(0.45), 9.0)
	c.draw_line(Vector2(20, y), Vector2(r.end.x - 62.0, y), GOLD, 6.0)

## One station: its glass and its name; the whole field answers.
class Glass extends Button:
	var board: LineBoard
	var id := ""
	var state := "dark"

	func _ready() -> void:
		focus_mode = Control.FOCUS_ALL
		for s in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
			add_theme_stylebox_override(s, StyleBoxEmpty.new())
		var f := SheetKit.flat(Color(1, 1, 1, 0.05), 7.0, UIKit.MUSTARD, 2)
		add_theme_stylebox_override("focus", f)
		pressed.connect(func():
			Audio.sfx("ui_move", -6.0, 0.0)
			board.pick(id))

	func _draw() -> void:
		var m := Vector2(size.x * 0.5, 40)
		var on := board.at == id
		var col: Color = {"dark": Color("2a3a36"), "amber": Color("f0a030"), "green": Color("5fd08a")}[state]
		if state != "dark":
			draw_circle(m, 34.0, Color(col, 0.16), true, -1.0, true)
		if on:
			draw_circle(m, 29.0, UIKit.MUSTARD, false, 3.0, true)
		draw_circle(m, 23.0, Color("8a6a2c"), true, -1.0, true)
		draw_circle(m, 20.0, Color("e6c06a"), false, 2.0, true)
		draw_circle(m, 18.0, col, true, -1.0, true)
		draw_circle(m + Vector2(-6, -7), 5.0, Color(1, 1, 1, 0.5 if state != "dark" else 0.12), true, -1.0, true)
		var words: String = board.line.words("glass_" + id)
		var fs := SheetKit.fs(10.0)
		if id == "sx_kettle" and board.line.wrapped():         # nobody has unwrapped this one yet
			var p := Rect2(9, 74, size.x - 18, 26)
			draw_set_transform(Vector2(0, 1), -0.03)
			draw_rect(p, Color("a87c4c"))
			draw_rect(Rect2(p.position, Vector2(p.size.x, 4)), Color("c0956a"))
			draw_line(p.position + Vector2(0, 13), p.position + Vector2(p.size.x, 13), Color("e8dcbc"), 1.2, true)
			draw_line(p.position + Vector2(38, 0), p.position + Vector2(38, 26), Color("e8dcbc"), 1.2, true)
			draw_set_transform(Vector2.ZERO)
			return
		draw_multiline_string(UIKit.font_big, Vector2(0, 84), words, HORIZONTAL_ALIGNMENT_CENTER, size.x, fs, 2, LineBoard.CREAM if state != "dark" else Color(LineBoard.CREAM, 0.5))
