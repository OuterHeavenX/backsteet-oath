class_name PrizeMenu
extends Menu
## The hat tree of the fair (docs/AFTER_HOURS.md, Prizes): hats, records, useful things. One touch shows a thing in the mirror, one
## button buys it, and he has it on. The same screen opens without prices from Status & Bag (`wardrobe`) and at the reel machine
## (`only` = one page).

const TABS := [["hats", "HATS"], ["records", "RECORDS"], ["useful", "USEFUL"]]
const PAGE := 16

var tab := "hats"
var only := false
var wardrobe := false                # only what he owns, no prices
var page := 0
var chosen := ""
var tabs: Array = []
var cells: Array = []
var grid: Control
var mirror: Mirror
var go: SheetKit.Card
var dog: SheetKit.Card
var purse: Label
var words: Label
var name_l: Label
var _flip: Array = []
var _new := ""                       # bought a moment ago
var _new_at := -99                   # .. in this frame

## What he owns, without prices: from Status & Bag.
static func wear_only() -> PrizeMenu:
	var m := PrizeMenu.new()
	m.wardrobe = true
	return m

func build() -> void:
	var vs := get_viewport_rect().size
	dim = ColorRect.new()
	dim.color = Color("140f22")
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var w := minf(vs.x, 860.0)
	var x0 := (vs.x - w) * 0.5 + 12.0
	var right := (vs.x + w) * 0.5 - 12.0
	var mw := 138.0 if w < 700.0 else 190.0
	var top := 8.0
	if not only:
		for i in TABS.size():
			var b := SheetKit.tab(TABS[i][1], TABS[i][0] == tab, _tab.bind(TABS[i][0]))
			b.focus_mode = Control.FOCUS_NONE
			b.position = Vector2(x0 + i * 126.0, top)
			b.size = Vector2(118, 44)
			add_child(b)
			tabs.append(b)
	else:
		var h := SheetKit.label("STREET MUSIC" if tab == "records" else "", 16.0, UIKit.CREAM, UIKit.font_big)
		h.position = Vector2(x0, top + 10)
		add_child(h)
	purse = SheetKit.label("", 15.0, UIKit.MUSTARD, UIKit.font_big)
	purse.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	purse.position = Vector2(right - 200, top + 11)
	purse.size = Vector2(200, 20)
	purse.visible = not wardrobe and not only
	add_child(purse)
	grid = Control.new()
	grid.position = Vector2(x0, 60)
	grid.size = Vector2(right - x0 - mw - 14.0, vs.y - 60.0 - 58.0)
	grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(grid)
	mirror = Mirror.new()
	mirror.position = Vector2(right - mw, 60)
	mirror.size = Vector2(mw, clampf(vs.y - 60.0 - 176.0, 120.0, 230.0))
	add_child(mirror)
	name_l = SheetKit.label("", 11.0, UIKit.CREAM, UIKit.font_big)
	name_l.position = Vector2(right - mw, mirror.position.y + mirror.size.y + 5.0)
	name_l.size = Vector2(mw, 14)
	name_l.clip_text = true
	add_child(name_l)
	words = SheetKit.wrap("", 9.5, UIKit.DIM)
	words.position = Vector2(right - mw, name_l.position.y + 17.0)
	words.size = Vector2(mw, 44)
	add_child(words)
	go = SheetKit.button("", _go, 0.0, UIKit.MUSTARD)
	go.position = Vector2(right - mw, vs.y - 60.0)
	go.size = Vector2(mw, 52)
	add_child(go)
	dog = SheetKit.button("For Biscuit", _go_dog)
	dog.position = Vector2(right - mw - 112.0, vs.y - 52.0)
	dog.size = Vector2(104, 44)
	add_child(dog)
	var back := back_card()
	back.position = Vector2(x0, vs.y - 52.0)
	back.size = Vector2(96, 44)
	add_child(back)
	for i in 2:
		var f := SheetKit.button(["<", ">"][i], _page.bind([-1, 1][i]))
		f.focus_mode = Control.FOCUS_NONE
		f.position = Vector2(x0 + 106.0 + 50.0 * i, vs.y - 52.0)
		f.size = Vector2(44, 44)
		add_child(f)
		_flip.append(f)
	_fill()

func _ready() -> void:
	super._ready()
	if host and host.get("room") != null and is_instance_valid(host.room):
		host.room.visible = false

func _exit_tree() -> void:
	if host and host.get("room") != null and is_instance_valid(host.room):
		host.room.visible = true

func ids() -> Array:
	var all: Array = After.prizes.of_tab(tab)
	if wardrobe or only:
		all = all.filter(func(id): return GameState.has_prize(id))
	if only and tab == "records":
		all = ["street"] + all
	return all

func _tab(id: String) -> void:
	if tab == id:
		return
	tab = id
	page = 0
	chosen = ""
	for i in tabs.size():
		SheetKit.set_tab_active(tabs[i], TABS[i][0] == tab)
	_fill()
	focus_first()

func _page(by: int) -> void:
	var n := ceili(ids().size() / float(PAGE))
	page = (page + by + n) % maxi(1, n)
	chosen = ""
	Audio.sfx("page_turn", -10.0)
	_fill()
	focus_first()

func _fill() -> void:
	for c in cells:
		c.queue_free()
	cells.clear()
	var all := ids()
	var here := all.slice(page * PAGE, page * PAGE + PAGE)
	var cols := 4 if grid.size.x < 560.0 else 5
	var rows := ceili(PAGE / float(cols))
	var gap := 6.0
	var cw := (grid.size.x - gap * (cols - 1)) / cols
	var ch := minf(74.0, (grid.size.y - gap * (rows - 1)) / rows)
	first_focus = null
	for i in here.size():
		var c := Cell.new()
		c.menu = self
		c.id = here[i]
		c.position = Vector2((cw + gap) * (i % cols), (ch + gap) * (i / cols))
		c.size = Vector2(cw, ch)
		c.pressed.connect(_press.bind(c.id))
		c.focus_entered.connect(_show.bind(c.id))
		grid.add_child(c)
		cells.append(c)
		if c.id == chosen or first_focus == null:
			first_focus = c
	for f in _flip:
		f.visible = all.size() > PAGE
	if here.is_empty():
		chosen = ""
		_show("")
	else:
		_show(chosen if chosen in here else here[0])

func _show(id: String) -> void:
	chosen = id
	if id != _new:
		_new = ""
	purse.text = "%d TICKETS" % Pay.have() if Pay.have() != 1 else "1 TICKET"
	var p: Dictionary = After.prizes.prize(id)
	var mine := GameState.has_prize(id)
	var kind := str(p.get("tab", ""))
	name_l.text = str(p.get("name", "Whatever the street plays" if id == "street" else "")).to_upper()
	words.text = str(p.get("does", "")) if mine and p.has("does") else str(p.get("says", ""))
	if p.has("again"):
		words.text = str(p.does).replace("{n}", str(After.lamps.turns_left()))
	if id == "" and wardrobe:
		words.text = Act4Part.short("prize nothing")
	mirror.dog = GameState.has_prize("string")
	mirror.dog_hat = GameState.worn("biscuit")
	mirror.hat = id if kind == "hats" and id != mirror.dog_hat else GameState.worn("nico")      # (what the dog has on is seen on the dog)
	mirror.spin = kind == "records" or id == "street"
	mirror.icon = kind == "useful"
	mirror.id = id
	mirror.queue_redraw()
	var t := ""
	if id == "street":
		t = "" if GameState.worn("song") == "" else "Play"
	elif id == "":
		t = ""
	elif not mine:
		t = "Buy, %d tickets" % int(p.cost) if p.has("cost") else ""
	elif kind == "hats":
		t = "Take off" if GameState.worn("nico") == id else "Wear"
	elif kind == "records":
		t = "Stop" if GameState.worn("song") == id else "Play"
	_label(go, t)
	go.visible = t != ""
	go.disabled = not mine and p.has("cost") and Pay.have() < int(p.cost)
	dog.visible = kind == "hats" and mine and GameState.has_prize("string")
	_label(dog, "Off, Biscuit" if GameState.worn("biscuit") == id else "For Biscuit")
	for c in cells:
		c.queue_redraw()

static func _label(c: SheetKit.Card, t: String) -> void:
	c.text = t
	for k in c.box.get_children():
		if k is Label:
			k.text = t

func _press(id: String) -> void:
	var again := chosen == id and InputPrompts.kind != "touch"
	_show(id)
	if again and go.visible and not go.disabled:
		_go()

func _go() -> void:
	var id := chosen
	if id == _new and Engine.get_process_frames() - _new_at < 20:
		return                           # the second tap of a quick thumb: it does not take off again what the first one bought
	var p: Dictionary = After.prizes.prize(id)
	var kind := str(p.get("tab", ""))
	if id == "street":
		After.prizes.wear("song", "")
	elif not GameState.has_prize(id):
		if not After.prizes.buy(id):
			Audio.sfx("deny", -6.0, 0.0)
			return
		Audio.sfx("purchase", -4.0)
		_new = id
		_new_at = Engine.get_process_frames()
		if kind == "hats":
			After.prizes.wear("nico", id)
		elif kind == "records":
			After.prizes.wear("song", id)
	elif kind == "hats":
		After.prizes.wear("nico", "" if GameState.worn("nico") == id else id)
		Audio.sfx("cloth", -6.0)
	elif kind == "records":
		After.prizes.wear("song", "" if GameState.worn("song") == id else id)
	if kind == "records" or id == "street":
		host.play_room_music(0.6)
	_keep()
	_show(id)
	mirror.jump()

func _go_dog() -> void:
	After.prizes.wear("biscuit", "" if GameState.worn("biscuit") == chosen else chosen)
	Audio.sfx("dog_bark", -10.0)
	_keep()
	_show(chosen)
	mirror.jump()

## What he wears is saved like what he buys. In the middle of a fight, a cup or a bout it waits for the next door, like everything else.
func _keep() -> void:
	if is_instance_valid(host.room) and not host.room.combat_active() and not host.room.exits_locked and not Story.busy:
		host.autosave()

func _unhandled_input(event: InputEvent) -> void:
	if is_top() and not only:
		# LB and RB, Q and R as in the journal: E presses whatever is chosen, in every menu
		var turn := -1 if event.is_action_pressed("ui_page_up") else (1 if event.is_action_pressed("ui_page_down") else 0)
		if turn != 0:
			get_viewport().set_input_as_handled()
			var i := 0
			for k in TABS.size():
				if TABS[k][0] == tab:
					i = k
			_tab(TABS[(i + turn + TABS.size()) % TABS.size()][0])
			return
	super._unhandled_input(event)

# ---------------------------------------------------------------- one thing on the tree
class Cell extends Button:
	var menu: PrizeMenu
	var id := ""

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL
		text = ""
		SheetKit.style_card(self, 7.0)
		SheetKit.touchable(self)

	func _draw() -> void:
		var p: Dictionary = After.prizes.prize(id)
		var mine := GameState.has_prize(id) or id == "street"
		var on := (id in [GameState.worn("nico"), GameState.worn("song")] and id != "") or (id == "street" and GameState.worn("song") == "")
		if menu.chosen == id:
			draw_style_box(SheetKit.flat(Color(UIKit.MUSTARD, 0.14), 7.0, UIKit.MUSTARD, 1), Rect2(Vector2.ZERO, size))
		var pic := Rect2(0, 2, size.x, size.y - 24.0)
		var for_sale: bool = p.has("cost")
		var shade := Color(0.30, 0.28, 0.36, 0.85) if str(p.get("tab", "")) == "useful" else Color(0, 0, 0, 0.55)      # a hat is known by its outline, a card is not
		PrizeMenu.paint(self, id, pic, Color.WHITE if mine or for_sale else shade)
		var name_ := str(p.get("name", "The street")) if mine or for_sale else str(p.get("of", "???"))
		draw_string(UIKit.font_bold, Vector2(4, size.y - 4.5 - SheetKit.fs(7.5)), name_, HORIZONTAL_ALIGNMENT_CENTER, size.x - 8.0, SheetKit.fs(8.5), UIKit.CREAM if mine or for_sale else UIKit.DIM)
		var tag := "WORN" if on and str(p.get("tab", "")) == "hats" else ("PLAYING" if on else ("OWNED" if mine and id != "street" else (str(int(p.cost)) + " TICKETS" if for_sale else "TO BE WON")))
		if id == "street" and not on:
			tag = ""
		draw_string(UIKit.font_num, Vector2(4, size.y - 3.0), tag, HORIZONTAL_ALIGNMENT_CENTER, size.x - 8.0, SheetKit.fs(7.5),
			UIKit.MUSTARD if on else (UIKit.DIM if mine or not for_sale else (UIKit.CASHC if Pay.have() >= int(p.cost) else UIKit.DANGER.lightened(0.25))))

## The picture of a prize in the middle of `r`: a hat, a record with its color, the icon of a useful thing.
static func paint(c: Control, id: String, r: Rect2, tint: Color = Color.WHITE, turn: float = 0.0) -> void:
	var p: Dictionary = After.prizes.prize(id)
	var mid := r.get_center()
	match str(p.get("tab", "records" if id == "street" else "")):
		"hats":
			var h := SpriteLib.hat(id)
			if h.is_empty():
				return
			var s: Vector2 = h.texture.get_size()
			var k := minf(minf(r.size.x / s.x, r.size.y / s.y), 0.75)
			c.draw_texture_rect(h.texture, Rect2(mid - s * k * 0.5, s * k), false, tint)
		"records":
			var side := minf(r.size.x, r.size.y)
			var sleeve := SpriteLib.tex("res://assets/icons2/%s.png" % id)
			if sleeve and turn == 0.0:                   # on the shelf: the painted sleeve, its record looks out on the right
				c.draw_texture_rect(sleeve, Rect2(mid - Vector2(side, side) * 0.5, Vector2(side, side)), false, tint)
				return
			var rad := side * (0.36 if sleeve else 0.46)      # it plays: the record turns, the sleeve leans in front of it
			var lean := Rect2(mid + Vector2(-side * 0.5 - rad * 0.24, -side * 0.24), Vector2(side, side) * 0.76)
			if sleeve:
				mid += Vector2(rad * 0.5, -side * 0.1)
			var col := Color(str(p.get("color", "#8a8494")))
			c.draw_circle(mid, rad, Color(0.06, 0.05, 0.08) * tint, true, -1.0, true)
			for i in 3:
				c.draw_circle(mid, rad * (0.92 - 0.16 * i), Color(1, 1, 1, 0.07), false, 0.7, true)
			c.draw_arc(mid, rad * 0.8, turn - 0.4, turn + 0.3, 10, Color(1, 1, 1, 0.22), rad * 0.18, true)
			c.draw_circle(mid, rad * 0.4, col, true, -1.0, true)
			c.draw_circle(mid + Vector2(cos(turn), sin(turn)) * rad * 0.24, rad * 0.06, Color(1, 1, 1, 0.6), true, -1.0, true)
			c.draw_circle(mid, rad * 0.06, Color(0.06, 0.05, 0.08), true, -1.0, true)
			if sleeve:
				c.draw_texture_rect(sleeve, lean, false, tint)
		"useful":
			var ic := SpriteLib.icon(str(p.get("icon", "")))
			if ic:
				var q := minf(minf(r.size.x, r.size.y), 64.0) * 0.92
				c.draw_texture_rect(ic, Rect2(mid - Vector2(q, q) * 0.5, Vector2(q, q)), false, tint)

# ---------------------------------------------------------------- the mirror: Nico with it on, and the dog beside him
class Mirror extends Control:
	var id := ""
	var hat := ""
	var dog := false
	var dog_hat := ""
	var spin := false
	var icon := false
	var _t := 0.0
	var _jump := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		clip_contents = true

	func jump() -> void:
		_jump = 1.0

	func _process(delta: float) -> void:
		_t += delta
		_jump = maxf(0.0, _jump - delta * 2.6)
		queue_redraw()

	func _draw() -> void:
		draw_style_box(SheetKit.flat(Color(0.17, 0.13, 0.25), 10.0, Color(UIKit.MUSTARD, 0.55), 2), Rect2(Vector2.ZERO, size))
		draw_colored_polygon(PackedVector2Array([Vector2(size.x * 0.12, 4), Vector2(size.x * 0.3, 4), Vector2(size.x * 0.1, size.y - 4), Vector2(4, size.y - 4), Vector2(4, size.y * 0.4)]), Color(1, 1, 1, 0.035))
		var floor_y := size.y - 14.0
		draw_line(Vector2(6, floor_y), Vector2(size.x - 6, floor_y), Color(1, 1, 1, 0.08), 1.0)
		if spin:
			PrizeMenu.paint(self, id, Rect2(8, 8, size.x - 16, size.y - 24), Color.WHITE, _t * 3.4)
			return
		if icon:
			PrizeMenu.paint(self, id, Rect2(8, 8, size.x - 16, size.y - 24))
			return
		var k := clampf((size.y - 34.0) / 62.0, 1.6, 2.6)
		var hop := sin(_jump * PI) * 7.0
		if dog:
			_figure("biscuit", "sit", Vector2(size.x * 0.76, floor_y), k * 0.8, dog_hat, -1, 0.62)
		_figure("nico_hat" if hat != "" and not SpriteLib.hat(hat).is_empty() else "nico", "idle", Vector2(size.x * (0.38 if dog else 0.5), floor_y - hop), k, hat, 1, 1.0)

	func _figure(who: String, pose: String, at: Vector2, k: float, on: String, dir: int, hs: float) -> void:
		var s := SpriteLib.character(who)
		if s.get("texture") == null:
			return
		var a: Dictionary = s.anims.get(pose, s.anims.idle)
		var f := int(a.frames[int(_t * float(a.fps)) % a.frames.size()])
		var sc := float(s.scale) * k
		draw_set_transform(Vector2(at.x, floor(at.y)), 0.0, Vector2(1.0, 0.24))
		draw_circle(Vector2.ZERO, 11.0 * k, Color(0, 0, 0, 0.3), true, -1.0, true)
		var m := Transform2D(0.0, Vector2(sc * dir, sc), 0.0, at)
		draw_set_transform_matrix(m)
		draw_texture_rect_region(s.texture, Rect2(s.offs[f], s.rects[f].size), s.rects[f])
		var h := SpriteLib.hat(on) if on != "" else {}
		if not h.is_empty() and f < s.head.size():
			draw_set_transform_matrix(m * Transform2D(s.tilt[f], Vector2(hs, hs), 0.0, s.head[f] / float(s.scale)))
			draw_texture(h.texture, h.at)
		draw_set_transform_matrix(Transform2D.IDENTITY)
