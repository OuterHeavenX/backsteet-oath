class_name ResultSheet
extends Menu
## What an evening's job has brought (docs/AFTER_HOURS.md, The result sheet): the bar of the level fills up, cash and tickets count,
## a lamp goes on, and two buttons say what now. The same sheet for the calls, the tent and the line; After.finish opens it.
##
##   var answer: String = await ResultSheet.ask(world, {
##       "title": "SAL'S STALL", "sub": "CALL 12", "mark": "CLEAN",     the chip at the right
##       "marks": [["HANDLED", true], ..],                              up to three bells or stars ("star": true for stars)
##       "from": [18, 1204, 0], "xp": [461, 310],                       before the job (level, XP, night stripes); the job's XP, the fighters' XP
##       "cash": 86, "tickets": 3, "third": ["HEAT", "3"],
##       "rows": [["Time", "2:41"], ..],                                up to three
##       "lamps": ["nc_canal_market_1"], "quote": ["sal", "Honest work. I weighed it."],
##       "go": ["NEXT CALL", "next", "Bell and Low, a shutter"],        the mustard button: its words, the answer, a second line
##       "stay": ["STAY HERE", "stay"], "more": ["OTHER LINES (2)", "board"]})
##
## The first touch while something still counts only finishes the counting, and the buttons answer a moment after that: a thumb that
## was still punching chooses nothing.

const SIZE := Vector2(420, 304)
const ARM_MS := 250
const FILL := [20, 110]              # ticks in which the bar fills
const COUNT := [90, 130]             # ... and the three fields count
const DONE := 134
const LAMP_WIDE := 276.0             # room for the name of a lamp, before the count

signal answered(word: String)

var data: Dictionary = {}
var paper: Control
var go: SheetKit.Card
var stay: SheetKit.Card
var more: SheetKit.Card
var t := 0
var armed_at := 0
var _level_shown := 0
var _hold := 0                       # ticks the bar stands still at a new level
var _xp := 0.0                       # how much of the XP is in the bar
var _total := 0
var _out := false

static func ask(w: Node, d: Dictionary) -> String:
	var m := ResultSheet.new()
	m.data = d
	w.push_menu(m)
	var word: String = await m.answered
	return word

func build() -> void:
	dim = ColorRect.new()
	dim.color = Color(0.02, 0.012, 0.035, 0.66)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	root_panel = PanelContainer.new()
	var st := SheetKit.sheet_style()
	st.content_margin_left = 0; st.content_margin_right = 0; st.content_margin_top = 0; st.content_margin_bottom = 0
	root_panel.add_theme_stylebox_override("panel", st)
	center.add_child(root_panel)
	paper = Control.new()
	paper.custom_minimum_size = SIZE
	paper.mouse_filter = Control.MOUSE_FILTER_PASS
	paper.draw.connect(_draw_paper)
	root_panel.add_child(paper)
	for x in data.get("xp", []):
		_total += int(x)
	_level_shown = int(data.get("from", [GameState.level])[0])
	var g: Array = data.get("go", ["GO ON", "next"])
	var s: Array = data.get("stay", ["STAY HERE", "stay"])
	go = SheetKit.button(str(g[0]), _answer.bind(str(g[1])), 0.0, UIKit.MUSTARD)
	stay = SheetKit.button(str(s[0]), _answer.bind(str(s[1])))
	var h := 66.0 if g.size() > 2 else 50.0
	if g.size() > 2:
		var l := SheetKit.line(str(g[2]), 9.0, UIKit.DIM)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var v := UIKit.vbox(1)
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var name_l := go.box.get_child(0)
		go.box.remove_child(name_l)
		v.add_child(name_l)
		v.add_child(l)
		go.box.add_child(v)
		go.fit()
	if data.has("more"):
		h = 92.0                             # as high as the two beside it
	_put(go, Rect2(16, 292 - h, 190, h))
	_put(stay, Rect2(214, 242, 190, 50) if data.has("more") else Rect2(214, 292 - h, 190, h))
	if data.has("more"):
		more = SheetKit.button(str(data.more[0]), _answer.bind(str(data.more[1])))
		_put(more, Rect2(214, 200, 190, 39))
	first_focus = go

## A button at its place. Its own words, which nobody sees, may not hold it open wider than that.
func _put(b: SheetKit.Card, r: Rect2) -> void:
	paper.add_child(b)
	b.clip_text = true
	b.custom_minimum_size = Vector2.ZERO      # reckoned before its letters had their font; `fit` does it again in the next frame
	b.position = r.position
	b.size = r.size

func _ready() -> void:
	super._ready()
	armed_at = Time.get_ticks_msec() + 999999

func done() -> bool:
	return t >= DONE and _xp >= _total

## Everything stands at its end.
func hurry() -> void:
	if done():
		return
	t = DONE
	_xp = _total
	_hold = 0
	_level_shown = GameState.level if _total > 0 else _level_shown
	armed_at = Time.get_ticks_msec() + ARM_MS
	Audio.sfx("cash", -8.0)
	paper.queue_redraw()

func _answer(word: String) -> void:
	if _out:
		return
	if not done():
		hurry()
		return
	if Time.get_ticks_msec() < armed_at:
		return
	_out = true
	close()
	answered.emit(word)

## Back is always the quiet button.
func _unhandled_input(event: InputEvent) -> void:
	if not is_top():
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		_answer(str(data.get("stay", ["", "stay"])[1]))
	elif event is InputEventMouseButton and event.pressed:
		hurry()
	else:
		super._unhandled_input(event)

func _physics_process(_d: float) -> void:
	if done():
		return
	t += 1
	if t > FILL[0] and _xp < _total:
		if _hold > 0:
			_hold -= 1
		else:
			var was := _place(_xp)
			_xp = minf(_total, _xp + maxf(1.0, _total / float(FILL[1] - FILL[0])))
			var now := _place(_xp)
			if now[0] > was[0] or now[2] > was[2]:
				_level_shown = now[0]
				_hold = 36
				Audio.sfx("level_up", -4.0)
			elif t % 6 == 0:
				Audio.sfx("countdown_tick", -16.0, 0.0)
	if t == COUNT[0] and (int(data.get("cash", 0)) > 0 or int(data.get("tickets", 0)) > 0):
		Audio.sfx("coin", -8.0)
	var marks: Array = data.get("marks", [])
	for i in marks.size():
		if t == 12 + 18 * i and marks[i][1]:
			Audio.sfx("desk_bell" if not data.get("star", false) else "striker_bell", -8.0, 0.0)
	if t == DONE and not data.get("lamps", []).is_empty():
		Audio.sfx("lamp_on", -4.0, 0.0)
	if done():
		armed_at = Time.get_ticks_msec() + ARM_MS
	paper.queue_redraw()

## [level, share of its bar, night stripes] after `n` more XP than he had before.
func _place(n: float) -> Array:
	var f: Array = data.get("from", [GameState.level, GameState.xp])
	var l := int(f[0])
	var x := float(f[1]) + n
	while l < GameState.MAX_LEVEL and x >= GameState.xp_needed(l):
		x -= GameState.xp_needed(l)
		l += 1
	var s := int(f[2]) if f.size() > 2 else 0
	while l >= GameState.MAX_LEVEL and x >= GameState.xp_needed(l):
		x -= GameState.xp_needed(l)
		s += 1
	return [l, x / GameState.xp_needed(l), s]

func _count(n: int) -> int:
	return int(round(n * clampf(float(t - COUNT[0]) / float(COUNT[1] - COUNT[0]), 0.0, 1.0)))

# ---------------------------------------------------------------- the paper
func _text(f: Font, at: Vector2, s: String, size: float, col: Color, w: float = -1.0, how: int = HORIZONTAL_ALIGNMENT_LEFT) -> void:
	paper.draw_string(f, at, s, how, w, SheetKit.fs(size), col)

func _draw_paper() -> void:
	var p := paper
	var lost: bool = data.get("lost", false)
	p.draw_line(Vector2(16, 36), Vector2(404, 36), UIKit.DANGER if lost else UIKit.MUSTARD, 2.0)
	var title := str(data.get("title", ""))
	var fs := 16.0
	while fs > 10.0 and UIKit.font_big.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(fs)).x > 270.0:
		fs -= 1.0
	_text(UIKit.font_big, Vector2(16, 28), title, fs, UIKit.CREAM)
	var mark := str(data.get("mark", ""))
	if mark != "":
		var mw := SheetKit.tracked_font().get_string_size(mark, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(9.0)).x + 18.0
		var r := Rect2(404 - mw, 10, mw - 4, 17)
		p.draw_colored_polygon(HUD._skew_rect(r, 4.0), UIKit.DANGER if lost else UIKit.MUSTARD)
		_text(SheetKit.tracked_font(), Vector2(r.position.x + 10, 22.5), mark, 9.0, Color.WHITE if lost else UIKit.INK)
	_text(UIKit.font_bold, Vector2(16, 49), str(data.get("sub", "")), 9.0, UIKit.DIM)
	var y := 56.0
	var marks: Array = data.get("marks", [])
	if not marks.is_empty():
		for i in marks.size():
			var on: bool = marks[i][1] and t >= 12 + 18 * i
			var x := 16.0 + 130.0 * i
			var pop := clampf(1.0 - (t - 12 - 18 * i) / 14.0, 0.0, 1.0) if on else 0.0
			_mark(Vector2(x + 9, y + 9), 8.0 + 4.0 * pop, on)
			var words := str(marks[i][0])
			var long := UIKit.font_bold.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(8.5)).x > 104.0      # a whole sentence takes two lines
			p.draw_multiline_string(UIKit.font_bold, Vector2(x + 22, y + (7.5 if long else 12.5)), words, HORIZONTAL_ALIGNMENT_LEFT, 106.0, SheetKit.snug(UIKit.font_bold, words, 106.0, 8.5, 2), 2, UIKit.CREAM if on else Color(UIKit.DIM, 0.7))
		y += 24.0
	else:
		y += 6.0
	# the bar of the level
	var pl := _place(_xp)
	var flash := _hold > 0 and (_hold / 5) % 2 == 0
	_text(UIKit.font_num, Vector2(16, y + 11.5), "LV %d" % pl[0], 11.0, UIKit.XPC if not flash else Color.WHITE)
	var bar := Rect2(60, y + 1, 288, 12)
	p.draw_colored_polygon(HUD._skew_rect(bar.grow(1.5), 4.0), Color(0, 0, 0, 0.6))
	p.draw_colored_polygon(HUD._skew_rect(bar, 4.0), Color(0.06, 0.16, 0.2))
	var f: Array = data.get("from", [GameState.level, 0])
	if int(f[0]) == pl[0] and pl[2] == (int(f[2]) if f.size() > 2 else 0):
		var old := clampf(float(f[1]) / GameState.xp_needed(int(f[0])), 0.0, 1.0)
		p.draw_colored_polygon(HUD._skew_rect(Rect2(bar.position, Vector2(maxf(5.0, bar.size.x * pl[1]), bar.size.y)), 4.0), UIKit.XPC)
		p.draw_colored_polygon(HUD._skew_rect(Rect2(bar.position, Vector2(maxf(5.0, bar.size.x * old), bar.size.y)), 4.0), Color(UIKit.XPC.darkened(0.35)))
	else:
		p.draw_colored_polygon(HUD._skew_rect(Rect2(bar.position, Vector2(maxf(5.0, bar.size.x * pl[1]), bar.size.y)), 4.0), UIKit.XPC if not flash else Color.WHITE)
	p.draw_colored_polygon(HUD._skew_rect(Rect2(bar.position + Vector2(1, 1), Vector2(maxf(4.0, bar.size.x * pl[1] - 2.0), 4)), 1.4), Color(1, 1, 1, 0.22))
	if pl[0] < GameState.MAX_LEVEL:
		_text(UIKit.font_num, Vector2(360, y + 11.5), "LV %d" % (pl[0] + 1), 11.0, UIKit.DIM)
	elif pl[2] > 0:
		HUD._stripes(p, Vector2(360, y + 2.0), pl[2], 10.0)
	var xp: Array = data.get("xp", [])
	var words := ""
	if xp.size() > 1 and int(xp[1]) > 0:
		words = "+%d XP %s   +%d the fight" % [int(xp[0]), str(data.get("for", "the job")), int(xp[1])]
	elif not xp.is_empty() and int(xp[0]) > 0:
		words = "+%d XP" % int(xp[0])
	_text(UIKit.font_bold, Vector2(60, y + 25), words, 9.0, UIKit.DIM)
	y += 32.0
	# three fields
	var third: Array = data.get("third", [])
	var fields := [["CASH", "$%d" % _count(int(data.get("cash", 0))), UIKit.CASHC], ["TICKETS", str(_count(int(data.get("tickets", 0)))), UIKit.MUSTARD]]
	if not third.is_empty():
		fields.append([str(third[0]), str(third[1]), UIKit.CREAM])
	var w := (388.0 - 8.0 * (fields.size() - 1)) / fields.size()
	for i in fields.size():
		var r := Rect2(16 + (w + 8.0) * i, y, w, 31)
		p.draw_style_box(SheetKit.flat(Color(1, 1, 1, 0.04), 6.0, SheetKit.LINE, 1), r)
		_text(SheetKit.tracked_font(), r.position + Vector2(9, 11), fields[i][0], 7.0, UIKit.DIM)
		_text(UIKit.font_num, r.position + Vector2(9, 26), fields[i][1], 13.0, fields[i][2])
	y += 37.0
	# what else there is to say: a lamp above all, then the numbers, then what somebody said
	var bottom := 197.0 if data.has("more") else (218.0 if data.get("go", []).size() > 2 else 236.0)      # above the buttons: three, a high one, a low one
	for id in data.get("lamps", []).slice(0, 1):
		var l: Dictionary = After.lamps.lamp(id)
		var on := t >= DONE
		var r2 := Rect2(16, y, 388, 27)
		p.draw_style_box(SheetKit.flat(Color(UIKit.MUSTARD, 0.13 if on else 0.05), 6.0, Color(UIKit.MUSTARD, 0.7 if on else 0.3), 1), r2)
		var tex := SpriteLib.ui2("lamps")
		if tex and not l.is_empty():
			p.draw_texture_rect_region(tex, Rect2(r2.position + Vector2(5, 1), Vector2(25, 25)), Rect2(int(After.lamps.own().places[l.place].lamp) * 128, 128 if on else 0, 128, 128))
			var plate := lamp_words(data.lamps)
			_text(UIKit.font_big, r2.position + Vector2(36, 17.5), plate, lamp_size(plate), UIKit.CREAM if on else UIKit.DIM)
			_text(UIKit.font_num, r2.position + Vector2(300, 17.5), Act4Part.short("lamp count", After.lamps.count()), 10.0, UIKit.MUSTARD if on else UIKit.DIM, 80, HORIZONTAL_ALIGNMENT_RIGHT)
		y += 32.0
	# what somebody says comes before the numbers: it has its line, or two, kept free
	var q: Array = data.get("quote", [])
	var quote := ""
	var tall := 0.0
	var n := 9.5
	if q.size() > 1:
		var who := Content.character_name(str(q[0]))
		quote = "%s: \"%s\"" % [who, q[1]] if who != "" else "\"%s\"" % q[1]
		tall = UIKit.font_bold.get_multiline_string_size(quote, HORIZONTAL_ALIGNMENT_LEFT, 388.0, SheetKit.fs(n)).y + 3.0
		while y + tall > bottom + 4.0 and n > 6.5:      # large letters shrink before somebody's words are left out
			n -= 0.5
			tall = UIKit.font_bold.get_multiline_string_size(quote, HORIZONTAL_ALIGNMENT_LEFT, 388.0, SheetKit.fs(n)).y + 3.0
	paper.set_meta("quote", quote if quote != "" and y + tall <= bottom + 4.0 else "")
	for row in data.get("rows", []):
		if y + 12.0 > bottom - tall:
			break
		_text(UIKit.font_bold, Vector2(18, y + 10), str(row[0]), 9.5, UIKit.DIM)
		_text(UIKit.font_num, Vector2(16, y + 10), str(row[1]), 10.0, UIKit.CREAM, 386, HORIZONTAL_ALIGNMENT_RIGHT)
		p.draw_line(Vector2(16, y + 14), Vector2(404, y + 14), Color(1, 1, 1, 0.05), 1.0)
		y += 16.0
	if quote != "" and y + tall <= bottom + 4.0:
		paper.draw_multiline_string(UIKit.font_bold, Vector2(18, y + 11), quote, HORIZONTAL_ALIGNMENT_LEFT, 388.0, SheetKit.fs(n), -1, Color(1.0, 0.9, 0.78))

## The line of the lamp, and how many more there are.
static func lamp_words(ids: Array) -> String:
	var l: Dictionary = After.lamps.lamp(ids[0])
	return Act4Part.short("lamp plate", After.lamps.number(ids[0])).replace("{name}", str(l.name).to_upper()) + ("  +%d" % (ids.size() - 1) if ids.size() > 1 else "")

## Its letters are as large as the space in front of the count allows.
static func lamp_size(words: String) -> float:
	var n := 9.5
	while n > 5.0 and UIKit.font_big.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(n)).x > LAMP_WIDE:
		n -= 0.5
	return n

func _mark(at: Vector2, r: float, on: bool) -> void:
	var col := UIKit.MUSTARD if on else Color(1, 1, 1, 0.13)
	if data.get("star", false):
		var pts := PackedVector2Array()
		for i in 10:
			var q := r if i % 2 == 0 else r * 0.45
			pts.append(at + Vector2(sin(i * PI / 5.0), -cos(i * PI / 5.0)) * q)
		paper.draw_colored_polygon(pts, col)
		return
	# a desk bell
	paper.draw_circle(at + Vector2(0, 1), r * 0.86, col, true, -1.0, true)
	paper.draw_rect(Rect2(at.x - r, at.y + 1, r * 2.0, r), SheetKit.SHEET_BG)
	paper.draw_rect(Rect2(at.x - r, at.y + 2, r * 2.0, r * 0.32), col)
	paper.draw_circle(at - Vector2(0, r * 0.95), r * 0.2, col, true, -1.0, true)
