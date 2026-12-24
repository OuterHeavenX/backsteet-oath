class_name BtBoard
extends CardBoard
## The program of the Big Top (docs/after_hours/2_bigtop.md 4.1): nine posters on a line, pushed sideways by a finger, by the arrows or by
## the two buttons below; an evening that is not open yet hangs rolled up. A touch brings a poster to the front, with its rule, its stars,
## what it pays, and RAISE THE CURTAIN. Row, dragging and buttons are those of CardBoard.
##
##   var what: Dictionary = await BtBoard.choose(world, After.parts.bigtop, 3)        {} = nothing
##       {"do": "raise", "no": 3, "from": 0, "alone": false}, {"do": "go_on"}, {"do": "open", "from": 6}
##
## Also here: RuleCard, the card with the rule that hangs over the ring before the first bell.

const POSTER := Vector2(132, 196)
const BIG := Vector2(170, 252)
const PAPER := Color("ecd6ae")
const RED := Color("a8322c")
const INKY := Color("2a1720")
const OPEN := 9
## Whose faces hang there, and how the hat sits: [portrait, hat, x, y, width], all as shares of the portrait.
const FACES := {1: [["duke", "chef", 0.10, -0.24, 0.80]], 2: [["rhea", "rain", 0.05, -0.08, 0.92], ["lou", "rain", 0.05, -0.06, 0.92]],
	3: [["otto", "bowler", 0.07, -0.05, 0.94]], 4: [["jett", "goggles", 0.17, -0.13, 0.72]], 5: [["kowal", "nightcap", 0.02, -0.14, 0.94]],
	6: [["mae", "feathers", 0.20, -0.44, 0.62]], 7: [["birdie", "crown51", 0.20, -0.14, 0.50]], 8: [["tess", "", 0, 0, 0], ["nico", "", 0, 0, 0]]}

var tent: AfterPart
var at := 1                          # the poster he looks at
var front: Control                   # the one that has come forward, with everything beside it
var foot: Control
var title: Label
var steps: Array = []
var _answer_is: Dictionary = {}

static func choose(w: Node, t: AfterPart, focus: int = 1) -> Dictionary:
	var m := BtBoard.new()
	m.tent = t
	m.at = clampi(focus, 1, OPEN)
	w.push_menu(m)
	await m.answered
	return m._answer_is

func build() -> void:
	var vs := get_viewport_rect().size
	card_size = POSTER
	dim = ColorRect.new()
	dim.color = Color(0.035, 0.015, 0.03, 0.88)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	_born = Time.get_ticks_msec()
	var words: Dictionary = tent.own().get("board", {})
	var y := maxf(6.0, (vs.y - 348.0) * 0.5)
	title = SheetKit.label("%s, %d OF 24 STARS" % [str(words.get("head", "")), tent.star_count()], 17.0, UIKit.CREAM, UIKit.font_big)
	title.position = Vector2(18, y - (SheetKit.fs(17.0) - 17) * 0.7)       # large letters need the room above, there is a line below
	add_child(title)
	var who := SheetKit.label(str(words.get("ladder_won" if tent.has("ladder_champion") else "ladder_no", "")), 9.0, UIKit.DIM, UIKit.font_bold)
	who.position = Vector2(18, y + 22)
	add_child(who)
	if int(GameState.stats.get("ladder_best", 0)) == 0 and not tent.has("ladder_champion"):
		var text := str(words.get("ladder", ""))
		var l := SheetKit.label(text, 9.0, UIKit.DIM, UIKit.font_bold)
		l.position = Vector2(vs.x - 22.0 - UIKit.font_bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(9.0)).x, y + 22)
		add_child(l)
	var rule := SheetKit.accent_rule()
	rule.position = Vector2(18, y + 38)
	rule.size = Vector2(vs.x - 36, 2)
	add_child(rule)
	view = Control.new()
	view.position = Vector2(0, y + 48)
	view.size = Vector2(vs.x, 240)
	view.clip_contents = true
	view.mouse_filter = Control.MOUSE_FILTER_STOP
	view.gui_input.connect(_on_drag)
	view.draw.connect(func(): view.draw_line(Vector2(0, 15), Vector2(vs.x, 15), Color(0.72, 0.6, 0.42), 1.5, true))
	add_child(view)
	row = Control.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.add_child(row)
	for i in range(1, OPEN + 1):
		var b := Poster.new()
		b.board = self
		b.no = i
		b.size = POSTER
		b.position = Vector2((POSTER.x + GAP) * (i - 1), 20)
		row.add_child(b)
		cards.append(b)
	row.size = Vector2((POSTER.x + GAP) * OPEN - GAP, POSTER.y)
	first_focus = cards[at - 1]
	foot = Control.new()
	foot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	foot.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(foot)
	_bar(vs, y + 298.0)
	_x = _center_for(first_focus)
	_want = _x
	row.position.x = _x

## BACK, and one step to either side.
func _bar(vs: Vector2, y: float) -> void:
	var back := SheetKit.button(str(tent.own().get("board", {}).get("back", "BACK")), _back)
	back.position = Vector2(18, y)
	back.size = Vector2(100, FOOT)
	foot.add_child(back)
	for d in [-1, 1]:
		var b := SheetKit.button("<" if d < 0 else ">", step.bind(d))
		b.position = Vector2(vs.x - 18.0 - (112.0 if d < 0 else 52.0), y)
		b.size = Vector2(52, FOOT)
		foot.add_child(b)
		steps.append(b)

func step(d: int) -> void:
	at = clampi(at + d, 1, OPEN)
	Audio.sfx("ui_move", -8.0, 0.0)
	if front != null:
		bring(at)
	else:
		look_at_card(cards[at - 1])
		cards[at - 1].queue_redraw()

func _back() -> void:
	if front == null:
		_choose("")
		return
	front.queue_free()
	front = null
	view.visible = true
	look_at_card(cards[at - 1])
	cards[at - 1].grab_focus()

func _unhandled_input(event: InputEvent) -> void:
	if is_top() and front != null and (event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause")):
		get_viewport().set_input_as_handled()
		Audio.sfx("ui_cancel", -6.0, 0.0)
		_back()
	else:
		super._unhandled_input(event)

func _answer(what: Dictionary) -> void:
	if _out or Time.get_ticks_msec() < _born + ARM_MS:
		return
	_answer_is = what
	Audio.sfx("ui_confirm", -4.0, 0.0)
	_choose(str(what.do))

## The poster comes forward.
func bring(i: int) -> void:
	at = i
	if front != null:
		front.queue_free()
	view.visible = false
	var vs := get_viewport_rect().size
	front = Control.new()
	front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	front.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(front)
	var x := maxf(18.0, (vs.x - 604.0) * 0.5)
	var y := view.position.y - 2.0
	var pic := Control.new()
	pic.position = Vector2(x, y - 4.0)
	pic.size = BIG
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.draw.connect(func(): draw_poster(pic, tent, i, BIG.x / POSTER.x))
	front.add_child(pic)
	x += BIG.x + 22.0
	var w := minf(vs.x - x - 18.0, 412.0)
	var words: Dictionary = tent.own().get("board", {})
	var main: Control = null
	if not tent.open_no(i):
		_line(rolled(tent, i), Vector2(x, y + 90), w, 15.0, UIKit.MUSTARD, UIKit.font_big)
		(foot.get_child(0) as Control).grab_focus.call_deferred()
		return
	var key := "bt_%d" % i if i < OPEN else "bt_open_ring"
	_line(str(tent.own().get("posters", {}).get(key, ["", ""])[1]), Vector2(x, y), w, 9.5, UIKit.MUSTARD, UIKit.font_bold)
	_line(str(tent.own().get("cards", {}).get(key, "")), Vector2(x, y + 30), w, 14.0, UIKit.CREAM, UIKit.font_bold)
	if i < OPEN:
		main = _evening(i, x, y, w, words)
	else:
		main = _open_ring(x, y, w, words)
	main.grab_focus.call_deferred()

func _evening(i: int, x: float, y: float, w: float, words: Dictionary) -> Control:
	var sentences: Dictionary = tent.own().get("stars", {})
	var got: Array = tent.stars_of(i)
	for k in 3:
		var s := Star.new()
		s.on = got[k]
		s.position = Vector2(x, y + 97 + 21 * k)
		s.size = Vector2(16, 16)
		front.add_child(s)
		_line(str(sentences.get("bt_a" if k == 0 else "bt_%d%s" % [i, "abc"[k]], "")), Vector2(x + 24, y + 98 + 21 * k), w - 24.0, 11.0, UIKit.CREAM if got[k] else UIKit.DIM, UIKit.font_bold)
	var eight := i == 8
	var share := 0.0
	for v in tent.own().get("lists", {}).get("xp_8" if eight else "xp", []):
		share += float(v)
	_pay("%d%% of a level" % roundi(share * 100.0), int(tent.num("pay", "cash_8" if eight else "cash") * (1.0 + GameState.level / 20.0)), int(tent.num("pay", "tickets_8" if eight else "tickets")), Vector2(x, y + 164))
	var main := _go(str(words.get("go", "")), {"do": "raise", "no": i, "from": 0}, Vector2(x, y + 200), 220.0, UIKit.MUSTARD)
	var left: Dictionary = tent.left_open()
	var bx := x + 228.0
	var bw := w - 228.0
	if int(left.get("no", 0)) == i:
		main = _go(str(words.get("go_on_guest" if int(left.get("from", 1)) >= 2 else "go_on", "")), {"do": "go_on"}, Vector2(bx, y + 200), bw, UIKit.MUSTARD)
		bx = x
		bw = 220.0
	if tent.won(i):
		_go(str(words.get("second_only" if eight else "guest_only", "")), {"do": "raise", "no": i, "from": 1 if eight else 2, "alone": true}, Vector2(bx, y + (200.0 if bx > x else 248.0)), bw)
	return main

func _open_ring(x: float, y: float, w: float, words: Dictionary) -> Control:
	var best := int(tent.book().get("open_best", 0))
	var names: Array = words.get("names", [])
	var list: Array = tent.own().get("lists", {}).get("open_names", [])
	for k in names.size():
		var passed: bool = k < list.size() and best > int(list[k][1])
		var l := _line(str(names[k]), Vector2(x + (w * 0.5) * (k % 2), y + 74 + 17 * (k / 2)), w * 0.5, 11.0, UIKit.DIM if passed else UIKit.CREAM, UIKit.font_bold)
		if passed:                    # rubbed out with a finger, and still to be read
			var dash := ColorRect.new()
			dash.color = Color(UIKit.MUSTARD, 0.8)
			dash.position = l.position + Vector2(-2, 7)
			dash.size = Vector2(UIKit.font_bold.get_string_size(str(names[k]), HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(11.0)).x + 4.0, 1.5)
			dash.mouse_filter = Control.MOUSE_FILTER_IGNORE
			front.add_child(dash)
	_line(str(words.get("sailors", "")), Vector2(x, y + 110), w, 9.0, UIKit.DIM, UIKit.font_bold)
	_line("NICO VALE  %d" % best if best > 0 else "NICO VALE  ...", Vector2(x, y + 128), w, 13.0, UIKit.MUSTARD, UIKit.font_big)
	_pay("%d%% of a level a round" % roundi(Pay._n("xp", 0.05) * 100.0), Pay.cash(1.0), 1, Vector2(x, y + 164))
	var main := _go(str(words.get("from_1", "")), {"do": "open", "from": 1}, Vector2(x, y + 200), 220.0, UIKit.MUSTARD)
	var second := BtOpen.second_start(best)
	var left: Dictionary = tent.left_open()
	if int(left.get("no", 0)) == OPEN:
		main = _go(str(words.get("go_on_round", "")).replace("{n}", str(int(left.get("round", 1)))), {"do": "go_on"}, Vector2(x + 228, y + 200), w - 228.0, UIKit.MUSTARD)
	if second > 1:
		_go(str(words.get("from_n", "")).replace("{n}", str(second)), {"do": "open", "from": second}, Vector2(x + 228, y + 200) if int(left.get("no", 0)) != OPEN else Vector2(x, y + 248), w - 228.0 if int(left.get("no", 0)) != OPEN else 220.0)
	return main

func _line(text: String, pos: Vector2, w: float, fs: float, col: Color, font: Font) -> Label:
	var l := SheetKit.label(text, fs, col, font)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.position = pos
	l.size = Vector2(w, 12)
	front.add_child(l)
	return l

func _pay(xp: String, cash: int, tickets: int, pos: Vector2) -> void:
	var x := pos.x
	for part in [[xp, UIKit.XPC], ["$%d" % cash, UIKit.CASHC], ["%d ticket%s" % [tickets, "" if tickets == 1 else "s"], UIKit.MUSTARD]]:
		var l := _line(part[0], Vector2(x, pos.y), 200.0, 11.0, part[1], UIKit.font_num)
		l.autowrap_mode = TextServer.AUTOWRAP_OFF
		x += UIKit.font_num.get_string_size(part[0], HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(11.0)).x + 20.0

func _go(text: String, what: Dictionary, pos: Vector2, w: float, col: Color = Color(0, 0, 0, 0)) -> Control:
	var b := SheetKit.button(text, _answer.bind(what), 0.0, col)
	front.add_child(b)          # first of all: outside the tree fit() goes by an old measure
	var fs := 10.0
	var l: Label = b.box.get_child(0)
	while fs > 7.5 and UIKit.font_bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(fs)).x > w - 26.0:
		fs -= 0.5
	l.add_theme_font_size_override("font_size", SheetKit.fs(fs))
	l.clip_text = true
	b.clip_text = true          # its own words, unseen, would hold it open wider than its place
	b.fit()
	b.position = pos
	b.size = Vector2(w, FOOT)
	return b

# ---------------------------------------------------------------- paper
static func rolled(t: AfterPart, i: int) -> String:
	return str(t.own().get("board", {}).get("rolled", "")).replace("{n}", str(i - 1))

## A poster of 132 x 196 at `k` times its size: portrait with the hat, title, three stars. Put together from type and faces, never painted.
static func draw_poster(c: CanvasItem, t: AfterPart, i: int, k: float) -> void:
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2(k, k))
	var w := POSTER.x
	var h := POSTER.y
	if not t.open_no(i):
		c.draw_line(Vector2(24, -4), Vector2(24, 14), Color(0.72, 0.6, 0.42), 1.0, true)
		c.draw_line(Vector2(w - 24, -4), Vector2(w - 24, 14), Color(0.72, 0.6, 0.42), 1.0, true)
		c.draw_rect(Rect2(6, 12, w - 12, 20), PAPER.darkened(0.35))
		c.draw_rect(Rect2(6, 14, w - 12, 7), PAPER.darkened(0.16))
		c.draw_circle(Vector2(6, 22), 10.0, PAPER.darkened(0.5), true, -1.0, true)
		c.draw_circle(Vector2(6, 22), 5.0, PAPER.darkened(0.2), false, 1.5, true)
		c.draw_circle(Vector2(w - 6, 22), 10.0, PAPER.darkened(0.42), true, -1.0, true)
		c.draw_rect(Rect2(w * 0.5 - 7, 10, 14, 24), RED.darkened(0.2))
		c.draw_line(Vector2(w * 0.5, 34), Vector2(w * 0.5, 50), Color(0.72, 0.6, 0.42), 1.0, true)
		c.draw_rect(Rect2(16, 50, w - 32, 34), PAPER.darkened(0.08))
		_words(c, UIKit.font_bold, rolled(t, i), Rect2(18, 53, w - 36, 28), 9.0, INKY)
		c.draw_set_transform(Vector2.ZERO)
		return
	c.draw_rect(Rect2(3, 4, w, h), Color(0, 0, 0, 0.35))
	c.draw_rect(Rect2(0, 0, w, h), PAPER)
	c.draw_rect(Rect2(4, 4, w - 8, h - 8), RED, false, 1.5)
	var box := Rect2(9, 24, w - 18, 96)
	c.draw_rect(box, RED)
	var mid := Vector2(w * 0.5, 92)
	for a in 12:                      # the rays behind whoever is announced
		var u := Vector2.from_angle(TAU * a / 12.0)
		var v := Vector2.from_angle(TAU * (a + 0.5) / 12.0)
		var ray := Geometry2D.intersect_polygons(PackedVector2Array([mid, mid + u * 150.0, mid + v * 150.0]), PackedVector2Array([box.position, Vector2(box.end.x, box.position.y), box.end, Vector2(box.position.x, box.end.y)]))
		for poly in ray:
			c.draw_colored_polygon(poly, Color("c9503c"))
	if i == OPEN:
		_draw_bell(c, Vector2(w * 0.5, 74))
	else:
		_faces(c, FACES[i], box, k)
		_words(c, UIKit.font_big, "No. %d" % i, Rect2(8, 7, 40, 14) if i == 6 else Rect2(8, 7, w - 16, 14), 9.0, INKY)      # Mae's feathers need the room
	_words(c, UIKit.font_big, str(t.own().get("posters", {}).get("bt_%d" % i if i < OPEN else "bt_open_ring", [""])[0]), Rect2(8, 124, w - 16, 34), 12.0, INKY)
	if i < OPEN:
		var got: Array = t.stars_of(i)
		for s in 3:
			_star(c, Vector2(w * 0.5 + (s - 1) * 28.0, 174), 10.0, RED if got[s] else Color(INKY, 0.16))
	else:
		var best := int(t.book().get("open_best", 0))
		_words(c, UIKit.font_num, "BEST  %d" % best if best > 0 else "BEST  ...", Rect2(8, 166, w - 16, 16), 11.0, RED)
	c.draw_set_transform(Vector2.ZERO)

static func _faces(c: CanvasItem, list: Array, box: Rect2, k: float) -> void:
	var s := 74.0 if list.size() == 1 else 58.0
	for n in list.size():
		var f: Array = list[n]
		var left := box.get_center().x - s * 0.5 + (0.0 if list.size() == 1 else (n - 0.5) * 48.0)
		var top := box.end.y - s
		var pi := SpriteLib.portrait_info(str(f[0]))
		if pi.texture:
			c.draw_texture_rect_region(pi.texture, Rect2(left, top, s, s), Rect2(0, 0, float(pi.size), float(pi.size)))
		var hat := SpriteLib.hat(str(f[1])) if str(f[1]) != "" else {}
		if not hat.is_empty():
			var tw := s * float(f[4])
			c.draw_texture_rect(hat.texture, Rect2(left + s * float(f[2]), top + s * float(f[3]), tw, tw * hat.texture.get_height() / float(hat.texture.get_width())), false)
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2(k, k))

static func _words(c: CanvasItem, f: Font, s: String, r: Rect2, fs: float, col: Color) -> void:
	var size := fs
	while size > 7.0 and f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, SheetKit.fs(size)).y > r.size.y + 2.0:
		size -= 0.5
	var px := SheetKit.fs(size)
	var tall := f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, px).y
	c.draw_multiline_string(f, Vector2(r.position.x, r.position.y + (r.size.y - tall) * 0.5 + f.get_ascent(px)), s, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, px, -1, col)

static func _star(c: CanvasItem, p: Vector2, r: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 10:
		pts.append(p + Vector2(sin(i * PI / 5.0), -cos(i * PI / 5.0)) * (r if i % 2 == 0 else r * 0.45))
	c.draw_colored_polygon(pts, col)

static func _draw_bell(c: CanvasItem, p: Vector2) -> void:
	c.draw_line(p + Vector2(0, -34), p + Vector2(0, -22), INKY, 3.0)
	c.draw_circle(p, 24.0, INKY, true, -1.0, true)
	c.draw_circle(p, 22.0, Color("e6b04a"), true, -1.0, true)
	c.draw_circle(p + Vector2(-5, -6), 12.0, Color("f4d07c"), true, -1.0, true)
	c.draw_circle(p, 5.0, INKY, true, -1.0, true)
	c.draw_line(p, p + Vector2(20, 24), INKY, 3.0, true)
	c.draw_circle(p + Vector2(20, 24), 4.0, INKY, true, -1.0, true)

## One poster on the line: the finger always finds the whole of it.
class Poster extends Button:
	var board: BtBoard
	var no := 1

	func _ready() -> void:
		focus_mode = Control.FOCUS_ALL
		for s in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
			add_theme_stylebox_override(s, StyleBoxEmpty.new())
		var f := SheetKit.flat(Color(0, 0, 0, 0), 2.0, UIKit.MUSTARD, 3)
		f.draw_center = false
		f.set_expand_margin_all(3.0)
		add_theme_stylebox_override("focus", f)
		SheetKit.touchable(self)
		pressed.connect(func():
			if Time.get_ticks_msec() < board._born + ARM_MS:
				return
			Audio.sfx("ui_confirm", -8.0, 0.0)
			board.bring(no))
		focus_entered.connect(func():
			board.at = no
			board.look_at_card(self))
		gui_input.connect(func(ev):
			if ev is InputEventMouseMotion and ev.button_mask & MOUSE_BUTTON_MASK_LEFT:
				board.drag_by(ev.relative.x)
			elif ev is InputEventMouseButton and not ev.pressed:
				board._snap())

	func _draw() -> void:
		BtBoard.draw_poster(self, board.tent, no, 1.0)

class Star extends Control:
	var on := false

	func _draw() -> void:
		BtBoard._star(self, size * 0.5, size.x * 0.5, UIKit.MUSTARD if on else Color(1, 1, 1, 0.16))

## The card that hangs over the ring before the first bell: the title of the evening and its one rule, large. bigtop.gd takes it away.
class RuleCard extends Control:
	var title := ""
	var rule := ""
	var under := Rect2()                 # what it must not cover: Nico's name and health
	var _t := 0.0
	var _going := false

	func _ready() -> void:
		size = get_viewport_rect().size
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func leave() -> void:
		_going = true
		_t = minf(_t, 0.2)

	func _process(d: float) -> void:
		_t += -d if _going else d
		if _going and _t <= 0.0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := clampf(_t / 0.2, 0.0, 1.0)
		var w := minf(440.0, size.x - 40.0)
		var fs := SheetKit.fs(14.0)
		var tall := UIKit.font_bold.get_multiline_string_size(rule, HORIZONTAL_ALIGNMENT_CENTER, w - 36.0, fs).y if rule != "" else 0.0
		var h := 40.0 + tall + (10.0 if rule != "" else 0.0)
		var y := minf(62.0, size.y * 0.16)
		if (size.x - w) * 0.5 < under.end.x:       # a narrow screen: it hangs below his health, not over it
			y = maxf(y, under.end.y + 6.0)
		var r := Rect2((size.x - w) * 0.5, y - (1.0 - k) * (h + y + 18.0), w, h)
		draw_line(Vector2(r.position.x + 30, -10), Vector2(r.position.x + 30, r.position.y), Color(0.72, 0.6, 0.42), 1.5)
		draw_line(Vector2(r.end.x - 30, -10), Vector2(r.end.x - 30, r.position.y), Color(0.72, 0.6, 0.42), 1.5)
		draw_rect(Rect2(r.position + Vector2(3, 4), r.size), Color(0, 0, 0, 0.4))
		draw_rect(r, BtBoard.PAPER)
		draw_rect(r.grow(-4.0), BtBoard.RED, false, 1.5)
		BtBoard._words(self, UIKit.font_big, title, Rect2(r.position + Vector2(12, 9), Vector2(w - 24, 24)), 17.0, BtBoard.RED)
		if rule != "":
			draw_multiline_string(UIKit.font_bold, Vector2(r.position.x + 18, r.position.y + 38 + UIKit.font_bold.get_ascent(fs)), rule, HORIZONTAL_ALIGNMENT_CENTER, w - 36.0, fs, -1, BtBoard.INKY)
