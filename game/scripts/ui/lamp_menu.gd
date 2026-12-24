class_name LampMenu
extends Menu
## A HUNDRED LAMPS: Bellwether by night, dark except around every lamp that burns (docs/AFTER_HOURS.md, The lamp map). Ten places to
## tap, a drawer with the lamps of the chosen one, one button that says how to get at a dark lamp. Everything there is to do in the
## evenings hangs together on this one screen. From the fiftieth lamp on there is a second button, the brass key: it lights a dozen
## lamps by hand, and it wants to be touched twice.
##
## The screen has three shapes: "wide" (640x360: the drawer slides over the map), "tall" (tablets: the drawer has the strip below),
## "long" (phones: the drawer stands beside the map).

const REACH := 60.0              # texels: how far from its nearest lamp a place still answers
const SHOW := 150                # ticks the map stays by itself when a milestone burns

var place := ""                  # opens on this one ("" = where he is, or where the fewest are missing)
var milestone := 0               # the 25th, 50th, 75th or 100th has just gone on: the map only shows it
var first := false               # Eli's list is new: everything he has earned lights up, one after the other

var shape := "wide"
var city: LampCity
var dots: LampDots
var drawer: PanelContainer
var open := false
var chosen := -1                 # which button of the drawer
var unknown: Dictionary = {}     # the first lamp of a place nobody has found yet: it has no buttons, only the next step
var on_map := true
var buttons: Array = []          # LampButton
var groups: Array = []           # what each button stands for: a list of lamps
var turned: Dictionary = {}      # button that stands for several lamps -> which of them it shows
var title: Label
var tally: Label
var words: Label
var says: Label
var go: SheetKit.Card
var key: SheetKit.Card           # the brass key; its first touch only asks
var _sure := 0                   # ticks it goes on asking
var count_label: Label
var bar: ColorRect
var body: Control
var _t := 0
var _new: Array = []             # lamps that light up while he watches
var _new_t := 0
var _shown := 0
var _slide := 0.0
var _up := 0.0                   # units the map lies higher, so that the chosen place stays in sight above the drawer
var plate: PanelContainer        # how many burn

func lamps() -> Node:
	return After.lamps

func data() -> Dictionary:
	return After.lamps.own()

func build() -> void:
	var vs := get_viewport_rect().size
	shape = "long" if vs.x >= 740.0 else ("tall" if vs.y >= 440.0 else "wide")
	dim = ColorRect.new()
	dim.color = Color("0b0a1c")
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	city = LampCity.new()
	add_child(city)
	dots = LampDots.new()
	dots.menu = self
	add_child(dots)
	_drawer(vs)
	_head(vs)
	_lay_out(vs)
	_open_on()
	first_focus = dots

func _ready() -> void:
	super._ready()
	if host and host.get("room") != null and is_instance_valid(host.room):
		host.room.visible = false      # the map covers the street: it need not be drawn

func _exit_tree() -> void:
	if host and host.get("room") != null and is_instance_valid(host.room):
		host.room.visible = true

# ---------------------------------------------------------------- the parts
func _head(vs: Vector2) -> void:
	plate = PanelContainer.new()
	var st := SheetKit.flat(Color(0.05, 0.035, 0.09, 0.86), 6.0, SheetKit.LINE, 1)
	st.content_margin_left = 10; st.content_margin_right = 10; st.content_margin_top = 1; st.content_margin_bottom = 6
	plate.add_theme_stylebox_override("panel", st)
	plate.position = Vector2(10, 8)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(plate)
	var v := UIKit.vbox(1)
	plate.add_child(v)
	count_label = SheetKit.label("", 18.0, UIKit.MUSTARD, UIKit.font_big)
	v.add_child(count_label)
	var line := Control.new()
	line.custom_minimum_size = Vector2(168, 2)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.draw.connect(func():
		var w := line.size.x
		line.draw_rect(Rect2(0, 0, w, 2), Color(1, 1, 1, 0.14))
		line.draw_rect(Rect2(0, 0, w * clampf(_shown / float(maxi(1, lamps().list().size())), 0.0, 1.0), 2), UIKit.MUSTARD)
		for m in data().get("milestones", []):
			if int(m) < lamps().list().size():
				line.draw_rect(Rect2(w * float(m) / lamps().list().size() - 0.75, -1.5, 1.5, 5), UIKit.CREAM if _shown >= int(m) else Color(1, 1, 1, 0.4)))
	v.add_child(line)
	set_meta("line", line)
	if milestone == 0:
		var back := back_card()
		back.custom_minimum_size = Vector2(64, 44)
		back.position = Vector2((vs.x if shape != "long" else minf(vs.x - 220.0, vs.y * LampCity.SIZE.x / LampCity.SIZE.y)) - 74, 8)
		add_child(back)

func _drawer(_vs: Vector2) -> void:
	drawer = PanelContainer.new()
	var st := SheetKit.flat(Color(0.062, 0.045, 0.086, 0.97), 0.0, SheetKit.LINE, 1)
	st.content_margin_left = 16; st.content_margin_right = 16; st.content_margin_top = 8; st.content_margin_bottom = 6
	drawer.add_theme_stylebox_override("panel", st)
	drawer.clip_contents = true
	add_child(drawer)
	body = Control.new()
	body.mouse_filter = Control.MOUSE_FILTER_PASS
	drawer.add_child(body)
	title = SheetKit.label("", 15.0, UIKit.CREAM, UIKit.font_big)
	body.add_child(title)
	tally = SheetKit.num("", 12.0, UIKit.DIM)
	body.add_child(tally)
	words = SheetKit.wrap("", 11.0, UIKit.CREAM)
	body.add_child(words)
	says = SheetKit.wrap("", 10.0, UIKit.DIM)
	body.add_child(says)
	go = SheetKit.button("", _go, 0.0, UIKit.MUSTARD)
	body.add_child(go)
	key = SheetKit.button("", _turn_key)
	key.visible = false
	body.add_child(key)
	drawer.visible = milestone == 0

func _lay_out(vs: Vector2) -> void:
	var ratio := LampCity.SIZE.x / LampCity.SIZE.y
	match shape:
		"wide":
			city.size = Vector2(vs.x, vs.x / ratio)
			drawer.size = Vector2(vs.x, 146)
		"tall":
			var h := minf(vs.y - 146.0, vs.x / ratio)
			city.size = Vector2(h * ratio, h)
			drawer.size = Vector2(vs.x, 146)
		"long":
			var w := minf(vs.x - 220.0, vs.y * ratio)
			city.size = Vector2(w, w / ratio)
			drawer.size = Vector2(vs.x - w, vs.y)
	if milestone > 0:                 # the whole screen for the one lamp
		city.size = Vector2(vs.x, vs.x / ratio) if vs.x / ratio <= vs.y else Vector2(vs.y * ratio, vs.y)
	_place_map(vs)
	dots.size = city.size
	var inner := Vector2(drawer.size.x - 32.0, drawer.size.y - 14.0)
	title.position = Vector2(0, -2)
	if shape == "long":
		words.position = Vector2(0, 200); words.size = Vector2(inner.x, 30)
		says.position = Vector2(0, 232); says.size = Vector2(inner.x, 60)
		var h := 40.0 if key.visible else 46.0
		go.position = Vector2(0, inner.y - h); go.size = Vector2(inner.x, h)
		key.position = Vector2(0, inner.y - (2.0 * h + 4.0 if go.visible else h)); key.size = Vector2(inner.x, h)
	else:
		var w := inner.x - 156.0 - (148.0 if key.visible and go.visible else 0.0)
		words.position = Vector2(0, 86); words.size = Vector2(w, 14)
		says.position = Vector2(0, 100); says.size = Vector2(w, 30)
		go.position = Vector2(inner.x - 140, 86); go.size = Vector2(140, 46)
		key.position = Vector2(inner.x - (288 if go.visible else 140), 86); key.size = Vector2(140, 46)

## Where the map lies. On a wide screen it moves up under the drawer, so that the chosen place stays in sight.
func _place_map(vs: Vector2) -> void:
	var at := Vector2.ZERO
	match shape:
		"wide":
			at = Vector2(0, -_up * _slide)
		"tall":
			at = Vector2((vs.x - city.size.x) * 0.5, (vs.y - 146.0 - city.size.y) * 0.5)
		"long":
			at = Vector2(0, (vs.y - city.size.y) * 0.5)
	if milestone > 0:
		at = (vs - city.size) * 0.5
	city.position = at.round()
	dots.position = city.position
	match shape:
		"wide":
			drawer.position = Vector2(0, vs.y - 146.0 * _slide)
		"tall":
			drawer.position = Vector2(0, vs.y - 146.0)
		"long":
			drawer.position = Vector2(city.size.x, 0)
	if shape == "wide" and milestone == 0:   # with the drawer open its head line has room for the count
		var low := _slide > 0.5
		plate.position = Vector2(vs.x - 186.0 - 14.0, drawer.position.y + 3.0) if low else Vector2(10, 8)
		plate.modulate.a = absf(_slide * 2.0 - 1.0)

func _want_up() -> float:
	if shape != "wide" or place == "" or not data().places.has(place):
		return 0.0
	var room := get_viewport_rect().size.y - 146.0
	return clampf(city.at(_v(data().places[place].pin)).y - room * 0.56, 0.0, city.size.y - room)

static func _v(a) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

# ---------------------------------------------------------------- what it shows when it opens
func _open_on() -> void:
	var seen := int(GameState.after.get("seen", 0))
	var burning: Dictionary = lamps().burning()
	var old: Array = []
	for l in lamps().list():
		if not burning.has(l.id):
			continue
		if milestone == 0 and int(burning[l.id]) > seen:
			_new.append(l)
		elif milestone > 0 and int(burning[l.id]) == milestone:
			_new.append(l)
		else:
			old.append(l)
	_new.sort_custom(func(a, b): return int(burning[a.id]) < int(burning[b.id]))
	if not first and _new.size() > 6:      # six light up before his eyes, the rest burns already
		old.append_array(_new.slice(0, _new.size() - 6))
		_new = _new.slice(_new.size() - 6)
	GameState.after["seen"] = lamps().count()
	city.show_lamps(old.map(func(l): return _v(l.at)))
	dots.dark = {}
	for l in _new:
		dots.dark[l.id] = true
	_shown = old.size()
	_count()
	if milestone > 0:
		return
	if place == "" or not data().places.has(place):
		place = _here()
	if first:
		words.text = After.lamps.short("lamp first")
		title.text = After.lamps.short("lamp title")
		tally.text = ""
		says.text = ""
		go.visible = false
		_slide = 1.0
		open = true
	else:
		choose(place, shape != "wide" or place != "")
		_slide = 1.0 if open else 0.0
	_up = _want_up()
	_place_map(get_viewport_rect().size)

## The place he stands in; when that is complete, the one where the fewest lamps are missing.
func _here() -> String:
	var d := str(Content.room(GameState.room).get("district", ""))
	if d == "sea_line":
		d = "line_4"
	if GameState.room == "bw_bigtop":
		d = "big_top"
	if data().places.has(d) and lamps().of(d)[0] < lamps().of(d)[1]:
		return d
	var best := ""
	var few := 999
	for p in data().places:
		var n: Array = lamps().of(p)
		if n[0] < n[1] and n[1] - n[0] < few and known(p):
			few = n[1] - n[0]
			best = p
	return best if best != "" else "old_quarter"

## Nobody has found the tent or the lift yet: the map says only what stands in Greyline's list.
func known(p: String) -> bool:
	return {"big_top": GameState.check("gate:bigtop") or lamps().of("big_top")[0] > 0,
		"line_4": GameState.check("gate:line") or lamps().of("line_4")[0] > 0}.get(p, true)

func _count() -> void:
	count_label.text = After.lamps.short("lamp count", _shown)
	(get_meta("line") as Control).queue_redraw()

func _physics_process(_d: float) -> void:
	_t += 1
	if _sure > 0:
		_sure -= 1
		if _sure == 0 and key.visible:
			_label(key, After.lamps.short("lamp key", lamps().turns_left()))
	var want := 1.0 if open else 0.0
	var up := _want_up()
	if _slide != want or absf(_up - up) > 0.5:
		_slide = move_toward(_slide, want, 0.09)
		_up = lerpf(_up, up, 0.16)
		_place_map(get_viewport_rect().size)
	if not _new.is_empty() and _t > 24:
		_new_t -= 1
		if _new_t <= 0:
			_light(_new.pop_front())
	elif milestone > 0 and _new.is_empty() and _t > SHOW:
		close()

func _light(l: Dictionary) -> void:
	dots.dark.erase(l.id)
	dots.flash(l.id)
	city.light(_v(l.at))
	_shown += 1
	_count()
	Audio.sfx("lamp_on", -6.0, 0.0)
	_new_t = (8 if l.get("kind", "") == "pier" else 20) if first else 45
	if _new.is_empty():
		_t = maxi(_t, 25)
		if first:
			first = false
			go.visible = true
			choose("old_quarter")

## A touch while lamps are still going on: all of them at once.
func hurry() -> bool:
	if _new.is_empty():
		return false
	for l in _new:
		dots.dark.erase(l.id)
	_shown += _new.size()
	_new.clear()
	city.show_lamps(lamps().list().filter(func(l): return lamps().burns(l.id)).map(func(l): return _v(l.at)))
	_count()
	if first:
		first = false
		go.visible = true
		choose("old_quarter")
	return true

# ---------------------------------------------------------------- a place is chosen
func choose(p: String, show_drawer: bool = true) -> void:
	place = p
	chosen = -1
	unknown = {}
	if show_drawer:
		open = true
	for b in buttons:
		b.queue_free()
	buttons.clear()
	groups.clear()
	turned.clear()
	var info: Dictionary = data().places[p]
	var n: Array = lamps().of(p)
	key.visible = false
	title.text = str(info.name).to_upper()
	tally.text = "%d OF %d" % n
	title.reset_size()
	tally.position = Vector2(title.size.x + 10.0, 2)
	dots.queue_redraw()
	if not known(p):
		words.text = After.lamps.short(("lamp tent found" if GameState.check("ah:tent") else "lamp tent") if p == "big_top" else "lamp line")
		unknown = lamps().in_place(p)[0]
		var next: Dictionary = lamps().way(unknown)         # nobody has been there, but somebody knows the next step
		says.text = str(next.get("says", ""))
		go.visible = next.has("do")
		if go.visible:
			_label(go, str(next.text))
		_lay_out(get_viewport_rect().size)
		_says_below()
		return
	var all: Array = lamps().in_place(p)
	var pier := all.filter(func(l): return l.get("kind", "") == "pier")
	if not pier.is_empty():
		groups.append(pier)
	if p == "big_top":
		for i in range(0, all.size(), 3):
			groups.append(all.slice(i, i + 3))
	else:
		for l in all:
			if not l in pier:
				groups.append([l])
	var x := 0.0
	var y := 30.0
	var inner := drawer.size.x - 32.0
	for i in groups.size():
		var g: Array = groups[i]
		var b := LampButton.new()
		b.menu = self
		b.group = g
		var w := 104.0 if g.size() > 3 else (54.0 if g.size() == 3 else (46.0 if groups.size() > 11 else 48.0))
		var gap := 5.0 if groups.size() > 11 else 8.0
		if shape == "long":
			gap = 4.0
			w = (inner - gap * 3.0) / 4.0 if g.size() <= 3 else (inner - gap) / 2.0
			if x + w > inner + 0.5:
				x = 0.0
				y += 52.0
		b.position = Vector2(x, y)
		b.size = Vector2(w, 48)
		x += w + gap
		b.pressed.connect(_lamp_pressed.bind(i))
		b.focus_entered.connect(_lamp_focused.bind(i))
		body.add_child(b)
		buttons.append(b)
	_first_dark()

## The first lamp that does not burn yet is chosen already: one touch on the button is enough.
func _first_dark() -> void:
	for i in groups.size():
		for k in groups[i].size():
			if not lamps().burns(groups[i][k].id):
				turned[i] = k
				_choose_lamp(i)
				return
	_choose_lamp(0)

func current() -> Dictionary:
	if chosen < 0 or chosen >= groups.size():
		return unknown
	return groups[chosen][int(turned.get(chosen, 0))]

func _choose_lamp(i: int) -> void:
	chosen = i
	var l := current()
	var burns: bool = lamps().burns(l.id)
	if burns:
		var s: Array = lamps().signed(l)
		words.text = After.lamps.short("lamp lit", lamps().number(l.id)).replace("{name}", l.name).replace("{by}", s[0])
		says.text = "\"%s\"" % s[1] if s[1] != "" else ""
	else:
		# "shy": its name would give something away; "off": a year, or words ("January 1979")
		words.text = After.lamps.short("lamp dark", lamps().number(l.id)).replace("{name}", "?" if l.get("shy", false) else str(l.name)) \
			.replace("{off}", l.off if l.off is String else str(int(l.off)))
		says.text = str(l.get("hint", ""))
	var way: Dictionary = {} if burns else lamps().way(l)
	if way.has("says"):
		says.text = str(way.says)
	go.visible = way.has("do")
	if go.visible:
		_label(go, str(way.text))
	_sure = 0
	key.visible = lamps().fits(l)
	if key.visible:
		_label(key, After.lamps.short("lamp key", lamps().turns_left()))
	for c in [go, key]:                        # from the two buttons back up to the lamp, not onto the map behind them
		var two := shape == "long"             # there one stands above the other
		c.focus_neighbor_top = c.get_path_to(key if two and c == go and key.visible else buttons[i])
		c.focus_neighbor_bottom = c.get_path_to(go if two and c == key and go.visible else c)
		c.focus_neighbor_left = c.get_path_to(key if not two and c == go and key.visible else c)
		c.focus_neighbor_right = c.get_path_to(go if not two and c == key and go.visible else c)
	_lay_out(get_viewport_rect().size)
	_says_below()
	dots.queue_redraw()
	for b in buttons:
		b.queue_redraw()

## Under the name of the lamp, whole: where the letters are large or the place is small, a size smaller, but never under a button.
func _says_below() -> void:
	var end := drawer.size.y - 8.0
	if shape == "long":
		words.position.y = (buttons.back().position.y + 54.0) if not buttons.is_empty() else 34.0
		for c in [go, key]:
			end = minf(end, c.position.y) if c.visible else end
	for size_ in [10.0, 9.0, 8.0, 7.0]:
		says.add_theme_font_size_override("font_size", SheetKit.fs(size_))
		if shape == "long":
			says.position.y = words.position.y + 16.0 * maxi(1, words.get_line_count()) + 4.0
		else:
			says.position.y = words.position.y + 14.0 * maxi(1, words.get_line_count()) + 1.0
		if says.position.y + says.get_line_count() * says.get_line_height() <= end:
			return

func _label(c: SheetKit.Card, s: String) -> void:
	c.text = s
	for l in c.box.get_children():
		if l is Label:
			l.text = s

## The first touch asks, the second one turns it: it is a dozen for good.
func _turn_key() -> void:
	var l := current()
	if l.is_empty() or not lamps().fits(l) or hurry():
		return
	if _sure == 0:
		_sure = 240
		_label(key, After.lamps.short("lamp sure"))
		Audio.sfx("ui_confirm", -8.0, 0.0)
		return
	dots.dark[l.id] = true
	lamps().turn(l.id)
	Audio.sfx("lock_click", -4.0)
	_light(l)
	GameState.after["seen"] = lamps().count()
	var i := chosen                  # it stays the chosen one: whoever signs has something to say
	var k := int(turned.get(i, 0))
	choose(place)
	turned[i] = k
	_choose_lamp(i)
	if InputPrompts.kind != "touch":
		buttons[i].grab_focus()

func _lamp_focused(i: int) -> void:
	on_map = false
	if chosen != i:
		_choose_lamp(i)

func _lamp_pressed(i: int) -> void:
	if hurry():
		return
	Audio.sfx("ui_confirm", -8.0, 0.0)
	if chosen == i and groups[i].size() > 1:
		turned[i] = (int(turned.get(i, 0)) + 1) % groups[i].size()
		_choose_lamp(i)
	elif chosen == i and not get_meta("tapped", false) and go.visible and InputPrompts.kind != "touch":
		_go()
	else:
		_choose_lamp(i)

func _go() -> void:
	var l := current()
	if l.is_empty() or lamps().burns(l.id):
		return
	var way: Dictionary = lamps().way(l)
	if not way.has("do"):
		return
	var no: String = After.why_not()
	if no != "":
		Audio.sfx("deny", -6.0, 0.0)
		says.text = no
		return
	way["do"].call()

# ---------------------------------------------------------------- fingers, sticks, keys
## The place whose nearest lamp is closest to `p` (texels), "" when nothing is near.
func nearest(p: Vector2, reach: float = REACH) -> String:
	var best := ""
	var d := reach
	for l in lamps().list():
		var e := _v(l.at).distance_to(p)
		if e < d:
			d = e
			best = l.place
	return best

func tap(at: Vector2) -> void:
	if hurry() or milestone > 0:
		return
	var p := nearest(city.texel(at))
	if p != "":
		Audio.sfx("ui_confirm", -8.0, 0.0)
		choose(p)
	elif shape == "wide":
		open = false
		dots.queue_redraw()

func step(dir: Vector2) -> void:
	if hurry() or milestone > 0:
		return
	var from := _v(data().places[place].pin) if place != "" else LampCity.SIZE * 0.5
	var best := ""
	var cost := INF
	for p in data().places:
		var d := _v(data().places[p].pin) - from
		if p == place or d.normalized().dot(dir) < 0.35:
			continue
		var c := d.length() * (2.0 - d.normalized().dot(dir))
		if c < cost:
			cost = c
			best = p
	if best != "":
		Audio.sfx("ui_move", -8.0, 0.0)
		choose(best)

func next_place(by: int) -> void:
	var keys: Array = data().places.keys()
	Audio.sfx("ui_move", -8.0, 0.0)
	choose(keys[(keys.find(place) + by + keys.size()) % keys.size()])
	_to_map()

func _to_map() -> void:
	on_map = true
	dots.grab_focus()

func _to_lamps() -> void:
	if buttons.is_empty():
		return
	on_map = false
	buttons[maxi(0, chosen)].grab_focus()

func _unhandled_input(event: InputEvent) -> void:
	if not is_top():
		return
	if milestone > 0:
		if event.is_action_pressed("ui_accept") or event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
			get_viewport().set_input_as_handled()
			if not hurry():
				close()
		return
	if event.is_action_pressed("ui_cancel") and not on_map:
		get_viewport().set_input_as_handled()
		_to_map()
		return
	var turn := 0
	if event is InputEventJoypadButton and event.pressed:
		turn = {JOY_BUTTON_LEFT_SHOULDER: -1, JOY_BUTTON_RIGHT_SHOULDER: 1}.get(event.button_index, 0)
	elif event is InputEventKey and event.pressed and not event.echo:
		turn = {KEY_Q: -1, KEY_E: 1}.get(event.physical_keycode, 0)
	if turn != 0:
		get_viewport().set_input_as_handled()
		next_place(turn)
		return
	super._unhandled_input(event)

## From the lamps up to the map, down to the button, and back.
func lamp_key(event: InputEvent, i: int) -> bool:
	if event.is_action_pressed("ui_up"):
		if shape == "long" and i >= 4:
			return false
		_to_map()
		return true
	if event.is_action_pressed("ui_down") and (go.visible or key.visible) and not (shape == "long" and i + 4 < buttons.size()):
		(go if go.visible else key).grab_focus()
		return true
	for by in [["ui_left", -1], ["ui_right", 1]]:      # by hand: on a wide screen the map lies under the drawer, and Godot would go there
		if event.is_action_pressed(by[0]):
			if i + by[1] >= 0 and i + by[1] < buttons.size():
				buttons[i + by[1]].grab_focus()
			return true
	return false

# ---------------------------------------------------------------- the lamps on the map: one picture, one draw call
class LampDots extends Control:
	var menu: LampMenu
	var dark: Dictionary = {}        # burns by now, but has not gone on yet before his eyes
	var _flash: Dictionary = {}
	var _t := 0.0

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL
		mouse_filter = Control.MOUSE_FILTER_STOP

	func flash(id: String) -> void:
		_flash[id] = 1.0

	func _process(delta: float) -> void:
		_t += delta
		for id in _flash.keys():
			_flash[id] -= delta * 1.6
			if _flash[id] <= 0.0:
				_flash.erase(id)
		queue_redraw()

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			menu.tap(event.position)
			accept_event()
			return
		for a in {"ui_left": Vector2.LEFT, "ui_right": Vector2.RIGHT, "ui_up": Vector2.UP, "ui_down": Vector2.DOWN}:
			if event.is_action_pressed(a):
				menu.step({"ui_left": Vector2.LEFT, "ui_right": Vector2.RIGHT, "ui_up": Vector2.UP, "ui_down": Vector2.DOWN}[a])
				accept_event()
				return
		if event.is_action_pressed("ui_accept"):
			if not menu.hurry():
				menu._to_lamps()
			accept_event()

	func _draw() -> void:
		var tex := SpriteLib.ui2("lamps")
		var k := size.x / LampCity.SIZE.x
		var places: Dictionary = menu.data().places
		var cur: String = menu.current().get("id", "")
		# the track under the sea, once somebody knows of it
		if menu.known("line_4"):
			var pts: Array = menu.lamps().in_place("line_4").map(func(l): return LampMenu._v(l.at) * k)
			pts.sort_custom(func(a, b): return a.x > b.x)
			for i in pts.size() - 1:
				draw_dashed_line(pts[i], pts[i + 1], Color(0.47, 1.0, 0.7, 0.34), 1.0, 3.0)
		for l in menu.lamps().list():
			if not menu.known(l.place):
				continue
			var info: Dictionary = places[l.place]
			var on: bool = menu.lamps().burns(l.id) and not dark.has(l.id)
			var at := LampMenu._v(l.at) * k
			var r := 5.5 if l.id != cur else 7.5 + 0.8 * sin(_t * 4.0)
			var col: Color = Color.WHITE
			if on and info.color.size() > 1:
				col = Color(str(info.color[menu.lamps().number(l.id) % info.color.size()]))
			var f: float = _flash.get(l.id, 0.0)
			if f > 0.0:
				draw_circle(at, 6.0 + 26.0 * (1.0 - f), Color(1.0, 0.9, 0.6, 0.35 * f), true, -1.0, true)
				r += 4.0 * f
			if tex:
				draw_texture_rect_region(tex, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), Rect2(int(info.lamp) * 128, 128 if on else 0, 128, 128), col if on else Color(1, 1, 1, 0.92))
			else:
				draw_circle(at, r * 0.6, Color(str(info.color[0])) if on else Color(0.3, 0.3, 0.4), true, -1.0, true)
		if menu.milestone > 0:
			return
		var font := UIKit.font_bold
		var fs := SheetKit.fs(8.5)
		for p in places:
			var here: bool = p == menu.place
			var s := str(places[p].name).to_upper() if menu.known(p) else "?"
			var at2 := LampMenu._v(places[p].at) * k
			var w := font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			at2.x = clampf(at2.x, w * 0.5 + 4.0, size.x - w * 0.5 - 4.0)
			draw_string_outline(font, at2 - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color(0.04, 0.03, 0.09, 0.9))
			draw_string(font, at2 - Vector2(w * 0.5, 0), s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIKit.CREAM if here else Color(0.72, 0.7, 0.86, 0.72))
			if here:
				draw_line(at2 + Vector2(-w * 0.5, 3), at2 + Vector2(w * 0.5, 3), Color(UIKit.MUSTARD, 0.9 if has_focus() else 0.5), 1.5)

# ---------------------------------------------------------------- one lamp (or three, or the pier's twelve) in the drawer
class LampButton extends Button:
	var menu: LampMenu
	var group: Array = []

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL
		SheetKit.style_card(self, 7.0)
		text = ""

	func _gui_input(event: InputEvent) -> void:
		if menu.lamp_key(event, menu.buttons.find(self)):
			accept_event()

	func _draw() -> void:
		var tex := SpriteLib.ui2("lamps")
		var mine: bool = menu.chosen >= 0 and menu.buttons.find(self) == menu.chosen
		if mine:
			draw_style_box(SheetKit.flat(Color(UIKit.MUSTARD, 0.14), 7.0, UIKit.MUSTARD, 1), Rect2(Vector2.ZERO, size))
		var info: Dictionary = menu.data().places[group[0].place]
		var n := group.size()
		var cur: String = menu.current().get("id", "") if mine else ""
		for i in n:
			var l: Dictionary = group[i]
			var on: bool = menu.lamps().burns(l.id)
			var col := Color.WHITE
			if on and info.color.size() > 1:
				col = Color(str(info.color[menu.lamps().number(l.id) % info.color.size()]))
			var side := 32.0 if n == 1 else (17.0 if n == 3 else 15.0)
			var at := Vector2(size.x * 0.5, 19.0)
			if n == 3:
				at = Vector2(size.x * 0.5 + (i - 1) * 15.0, 20.0 - (i % 2) * 3.0)
			elif n > 3:
				at = Vector2(12.0 + (i % 6) * 16.0, 11.0 + (i / 6) * 16.0)
			if l.id == cur and n > 1:
				draw_circle(at + Vector2(0, 1), side * 0.5 + 1.0, Color(UIKit.MUSTARD, 0.9), false, 1.2, true)
			draw_texture_rect_region(tex, Rect2(at - Vector2(side, side) * 0.5, Vector2(side, side)), Rect2(int(info.lamp) * 128, 128 if on else 0, 128, 128), col)
		var a: int = menu.lamps().number(group[0].id)
		var s := str(a) if n == 1 else "%d-%d" % [a, a + n - 1]
		draw_string(UIKit.font_num, Vector2(0, size.y - 4.0), s, HORIZONTAL_ALIGNMENT_CENTER, size.x, SheetKit.fs(8.5), UIKit.CREAM if mine else UIKit.DIM)
