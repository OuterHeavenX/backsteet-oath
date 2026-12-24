class_name CardBoard
extends Menu
## A board with a few large cards of which one is taken: the calls of the night, the evenings of the Big Top, the doors of the line
## (docs/AFTER_HOURS.md, Boards). `await CardBoard.ask(world, {..})` returns the id of the card, "" = none.
##
##   title, sub       at the top
##   cards            [{id, head, band (a color), kind, icon (Texture2D), text, note, pay: [share of the XP bar, cash, tickets],
##                      marks: [true, false, false], tag, open (false = gray, `note` says why), hot}]
##   card             size of one, Vector2(196, 214)
##   foot             {left: words, mid: words, buttons: [[words, id], ..]}   (the first button is Back)
##   focus            the id that is chosen at first
##   draw             func(control, card, rect): paints the middle of a card instead of the icon and the text
##
## One row, never a list: if the cards are wider than the screen, the row is pushed sideways, by finger, stick or arrows.

signal answered(id: String)

const ARM_MS := 250
const GAP := 10.0
const FOOT := 44.0

var data: Dictionary = {}
var row: Control                     # holds the cards, moves sideways
var view: Control
var cards: Array = []
var card_size := Vector2(196, 214)
var _x := 0.0
var _want := 0.0
var _born := 0
var _out := false
var _drag := false
var _drag_x := 0.0
var _moved := 0.0

static func ask(w: Node, d: Dictionary) -> String:
	var m := CardBoard.new()
	m.data = d
	w.push_menu(m)
	var id: String = await m.answered
	return id

func build() -> void:
	var vs := get_viewport_rect().size
	card_size = data.get("card", card_size)
	if vs.y >= 440.0:
		card_size.y += 36.0
	dim = ColorRect.new()
	dim.color = Color(0.025, 0.015, 0.05, 0.82)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	_born = Time.get_ticks_msec()
	var y := maxf(6.0, (vs.y - card_size.y - 46.0 - FOOT - 18.0) * 0.5)
	var title := SheetKit.label(str(data.get("title", "")), 18.0, UIKit.CREAM, UIKit.font_big)
	title.position = Vector2(18, y - (SheetKit.fs(18.0) - 18) * 0.7)       # large letters need the room above, there is a line below
	add_child(title)
	if str(data.get("sub", "")) != "":
		var sub := SheetKit.label(str(data.sub), 10.0, UIKit.DIM)
		sub.position = Vector2(18, y + 23)
		add_child(sub)
	var rule := SheetKit.accent_rule()
	rule.position = Vector2(18, y + 39)
	rule.size = Vector2(vs.x - 36, 2)
	add_child(rule)
	view = Control.new()
	view.position = Vector2(0, y + 48)
	view.size = Vector2(vs.x, card_size.y)
	view.clip_contents = true
	view.mouse_filter = Control.MOUSE_FILTER_STOP
	view.gui_input.connect(_on_drag)
	add_child(view)
	row = Control.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.add_child(row)
	var x := 0.0
	for c in data.get("cards", []):
		var b := BoardCard.new()
		b.board = self
		b.info = c
		b.size = card_size
		b.position = Vector2(x, 0)
		x += card_size.x + GAP
		row.add_child(b)
		cards.append(b)
		if str(c.get("id", "")) == str(data.get("focus", "")) and not b.disabled:
			first_focus = b
	row.size = Vector2(maxf(0.0, x - GAP), card_size.y)
	if cards.is_empty():
		var none := SheetKit.wrap(str(data.get("none", "")), 11.0, UIKit.CREAM)
		none.position = Vector2(vs.x * 0.5 - 180, view.position.y + 60)
		none.size = Vector2(360, 60)
		none.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		add_child(none)
	_foot(vs, view.position.y + card_size.y + 10.0)
	if first_focus == null:
		for b in cards:
			if not b.disabled:
				first_focus = b
				break
	_x = _center_for(first_focus)
	_want = _x
	row.position.x = _x

func _foot(vs: Vector2, y: float) -> void:
	var f: Dictionary = data.get("foot", {})
	var x := 18.0
	for b in [["Back", ""]] + f.get("buttons", []):
		var c := SheetKit.button(str(b[0]), _choose.bind(str(b[1])))
		c.position = Vector2(x, y)
		c.size = Vector2(maxf(96.0, SheetKit.fs(10.0) * 0.62 * str(b[0]).length() + 26.0), FOOT)
		x += c.size.x + 8.0
		add_child(c)
		if first_focus == null and cards.all(func(k): return k.disabled):
			first_focus = c
	for part in [["mid", HORIZONTAL_ALIGNMENT_CENTER], ["right", HORIZONTAL_ALIGNMENT_RIGHT]]:
		if str(f.get(part[0], "")) != "":
			var l := SheetKit.label(str(f[part[0]]), 11.0, UIKit.MUSTARD if part[0] == "right" else UIKit.DIM, UIKit.font_bold)
			l.horizontal_alignment = part[1]
			l.position = Vector2(x if part[0] == "mid" else vs.x - 218.0, y + 13)
			l.size = Vector2(vs.x - x - 220.0 if part[0] == "mid" else 200.0, 16)
			add_child(l)

## The board is read by itself: no bars and no goal behind its title.
func _ready() -> void:
	super._ready()
	if host and host.get("hud") != null:
		host.hud.visible = false

func _exit_tree() -> void:
	if host and is_instance_valid(host) and host.get("hud") != null and is_instance_valid(host.hud):
		host.hud.visible = true

## Where the row has to lie so that this card is in the middle.
func _center_for(b: Control) -> float:
	var w := view.size.x
	if row.size.x <= w - 36.0:
		return (w - row.size.x) * 0.5
	var x := b.position.x if b != null and b.get_parent() == row else 0.0
	return clampf(w * 0.5 - x - card_size.x * 0.5, w - 18.0 - row.size.x, 18.0)

func look_at_card(b: Control) -> void:
	_want = _center_for(b)

func _on_drag(event: InputEvent) -> void:
	if row.size.x <= view.size.x - 36.0:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_drag = event.pressed
		_drag_x = event.global_position.x
		_moved = 0.0
		if not event.pressed:
			_snap()
	elif event is InputEventMouseMotion and _drag:
		drag_by(event.global_position.x - _drag_x)
		_drag_x = event.global_position.x

func drag_by(dx: float) -> void:
	_moved += absf(dx)
	_x = clampf(_x + dx, view.size.x - 60.0 - row.size.x, 60.0)
	_want = _x
	row.position.x = _x
	if _moved > 8.0:
		SheetKit.cancel_press()

func _snap() -> void:
	var best: Control = null
	for b in cards:
		if best == null or absf(b.position.x + _x + card_size.x * 0.5 - view.size.x * 0.5) < absf(best.position.x + _x + card_size.x * 0.5 - view.size.x * 0.5):
			best = b
	if best:
		look_at_card(best)

func _process(delta: float) -> void:
	if row and _x != _want and not _drag:
		_x = move_toward(lerpf(_x, _want, minf(1.0, delta * 12.0)), _want, delta * 20.0)
		row.position.x = _x

func _choose(id: String) -> void:
	if _out or Time.get_ticks_msec() < _born + ARM_MS:
		return
	_out = true
	close()
	answered.emit(id)

func _unhandled_input(event: InputEvent) -> void:
	if not is_top():
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		Audio.sfx("ui_cancel", -6.0, 0.0)
		_choose("")
	else:
		super._unhandled_input(event)

## One card. Everything on it is drawn, so that the finger always finds the card itself.
class BoardCard extends Button:
	var board: CardBoard
	var info: Dictionary = {}

	func _ready() -> void:
		focus_mode = Control.FOCUS_ALL
		text = ""
		disabled = not info.get("open", true)
		SheetKit.style_card(self, 9.0)
		SheetKit.touchable(self)
		pressed.connect(func():
			Audio.sfx("ui_confirm", -6.0, 0.0)
			board._choose(str(info.get("id", ""))))
		focus_entered.connect(func():
			Audio.sfx("ui_move", -10.0, 0.0)
			board.look_at_card(self))
		gui_input.connect(func(ev):
			if ev is InputEventMouseMotion and ev.button_mask & MOUSE_BUTTON_MASK_LEFT:
				board.drag_by(ev.relative.x)
			elif ev is InputEventMouseButton and not ev.pressed:
				board._snap())

	func _t(f: Font, at: Vector2, s: String, fs: float, col: Color, w: float = -1.0, how: int = HORIZONTAL_ALIGNMENT_LEFT) -> void:
		draw_string(f, at, s, how, w, SheetKit.fs(fs), col)

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var on := not disabled
		var band := Color(str(info.get("band", "#e0a02c"))) if on else Color(0.4, 0.38, 0.45)
		draw_style_box(SheetKit.flat(Color(band, 0.95), 4.0), Rect2(8, 0, w - 16, 4))
		if info.get("hot", false):
			draw_style_box(SheetKit.flat(Color(UIKit.DANGER, 0.15), 8.0), Rect2(2, 4, w - 4, h - 6))
		_t(UIKit.font_big, Vector2(12, 24), str(info.get("head", "")).to_upper(), 11.0, band.lightened(0.25) if on else UIKit.DIM, w - 24.0)
		var marks: Array = info.get("marks", [])
		for i in marks.size():
			var at := Vector2(w - 16.0 - 13.0 * (marks.size() - 1 - i), 20)
			draw_circle(at, 4.6, Color(0, 0, 0, 0.5), true, -1.0, true)
			draw_circle(at, 3.6, band.lightened(0.3) if marks[i] else Color(1, 1, 1, 0.16), true, -1.0, true)
		var free := Rect2(12, 34, w - 24, h - 34 - 62)
		if board.data.has("draw"):
			board.data.draw.call(self, info, free)
		else:
			var pic = info.get("icon")
			var icon: Texture2D = SpriteLib.icon(pic) if pic is String else pic
			var x := 12.0
			if icon:
				draw_texture_rect(icon, Rect2(12, 34, 32, 32), false, Color.WHITE if on else Color(1, 1, 1, 0.4))
				x = 50.0
			_t(UIKit.font_bold, Vector2(x, 54), str(info.get("kind", "")), 11.0, UIKit.CREAM if on else UIKit.DIM, w - x - 10.0)
			var words := str(info.get("text", ""))
			var room_for := h - (76.0 if str(info.get("tag", "")) != "" else (60.0 if on and (info.get("pay", []) as Array).size() >= 3 else 34.0)) - 84.0
			draw_multiline_string(UIKit.font_bold, Vector2(12, 84), words, HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, SheetKit.snug(UIKit.font_bold, words, w - 24.0, 10.5, 6, room_for), 6, Color(1.0, 0.93, 0.84) if on else UIKit.DIM)
			_t(UIKit.font_bold, Vector2(12, h - 66), str(info.get("tag", "")), 9.0, UIKit.DIM, w - 24.0)
		if not on:
			var why := str(info.get("note", ""))
			draw_multiline_string(UIKit.font_bold, Vector2(12, h - 40), why, HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, SheetKit.snug(UIKit.font_bold, why, w - 24.0, 9.5, 2), 2, UIKit.MUSTARD)
			return
		var pay: Array = info.get("pay", [])
		if pay.size() >= 3:
			var y := h - 50.0
			draw_line(Vector2(12, y - 8), Vector2(w - 12, y - 8), Color(1, 1, 1, 0.08), 1.0)
			var bw := (w - 24.0) * 0.42
			draw_colored_polygon(HUD._skew_rect(Rect2(12, y, bw, 7), 2.5), Color(0.06, 0.16, 0.2))
			draw_colored_polygon(HUD._skew_rect(Rect2(12, y, maxf(4.0, bw * clampf(float(pay[0]), 0.0, 1.0)), 7), 2.5), UIKit.XPC)
			_t(UIKit.font_num, Vector2(12 + bw + 12, y + 7.5), "$%d" % int(pay[1]), 10.0, UIKit.CASHC)
			_t(UIKit.font_num, Vector2(12, y + 7.5), str(int(pay[2])), 10.0, UIKit.MUSTARD, w - 24.0 - 17.0, HORIZONTAL_ALIGNMENT_RIGHT)
			draw_texture_rect(SpriteLib.icon("ticket"), Rect2(w - 12.0 - 14.0, y - 3.5, 14, 14), false)
		var note := str(info.get("note", ""))
		draw_string(UIKit.font_bold, Vector2(12, h - 20), note, HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, SheetKit.snug(UIKit.font_bold, note, w - 24.0, 9.5, 1), UIKit.CREAM if info.get("hot", false) else UIKit.DIM)
