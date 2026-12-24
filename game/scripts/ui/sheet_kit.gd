class_name SheetKit
extends RefCounted
## Building blocks for the character-sheet menus (Status & Bag). They borrow the HUD's slanted shapes (skewed
## bars, parallelogram badges) and add a quieter modern layer: rounded cards that get a mustard focus ring
## instead of turning solid mustard, tracked small-caps section titles, pill chips and pip meters.
## Everything is sized in UI units and scales with Large Text through fs().

const SHEET_BG := Color(0.062, 0.045, 0.086, 0.975)
const HEAD_BG := Color(1, 1, 1, 0.03)
const CARD := Color(0.125, 0.092, 0.165, 0.94)
const CARD_HI := Color(0.18, 0.135, 0.235, 0.98)
const CARD_DOWN := Color(0.26, 0.19, 0.12, 0.98)
const LINE := Color(1, 1, 1, 0.075)
const PINK := Color("ff5d8f")
const STAT_COL := {"hp": Color("e5484d"), "atk": Color("ff8a3d"), "def": Color("5b9dff"), "agi": Color("4fd18b"), "tec": Color("b47cff")}
const STAT_NAME := {"hp": "Max HP", "atk": "Attack", "def": "Defense", "agi": "Agility", "tec": "Technique"}
## Where a stat's number comes from, in bar order. Colours are shared by the bars and the legend.
const SOURCES := ["base", "level", "points", "food", "gear"]
const SOURCE_NAME := {"base": "Base", "level": "Levels", "points": "Points", "food": "Food", "gear": "Gear"}

static var _tracked: FontVariation

## Font size scaled for Large Text (sizes are written for the normal 10-unit body text).
static func fs(n: float) -> int:
	return int(round(n * float(UIKit.base_size()) / 10.0))

## The largest size up to `n` in which these words fit into so many lines of this width (and into `tall` units, if given): large
## letters shrink before anything is cut off.
static func snug(f: Font, text: String, wide: float, n: float, lines: int, tall: float = 0.0) -> int:
	var px := fs(n)
	while px > 7:
		var h := f.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, wide, px).y
		if h <= f.get_height(px) * lines + 1.0 and (tall <= 0.0 or h <= tall):
			break
		px -= 1
	return px

## Barlow Bold with a little letter spacing, for small capital labels.
static func tracked_font() -> Font:
	if _tracked == null:
		_tracked = FontVariation.new()
		_tracked.base_font = UIKit.font_bold if UIKit.font_bold else UIKit.font_small
		_tracked.spacing_glyph = 1
	return _tracked

static func source_color(src: String, stat: String) -> Color:
	match src:
		"base": return Color(0.5, 0.45, 0.44)
		"level": return STAT_COL.get(stat, UIKit.CREAM)
		"points": return UIKit.MUSTARD
		"food": return UIKit.CASHC
		_: return UIKit.XPC

## Same parallelogram as the HUD bars: the top edge is pushed right by sk.
static func skew_poly(r: Rect2, sk: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(r.position.x + sk, r.position.y), Vector2(r.end.x + sk, r.position.y),
		Vector2(r.end.x, r.end.y), Vector2(r.position.x, r.end.y)])

static func flat(bg: Color, radius: float = 5.0, border: Color = Color(0, 0, 0, 0), bw: int = 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(int(radius))
	if bw > 0:
		s.border_color = border
		s.set_border_width_all(bw)
	s.anti_aliasing = true
	return s

# ---------------------------------------------------------------- labels
static func label(text: String, size: float = 10.0, color: Color = UIKit.CREAM, font: Font = null) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", color)
	l.add_theme_font_size_override("font_size", fs(size))
	if font:
		l.add_theme_font_override("font", font)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func caps(text: String, size: float = 8.5, color: Color = UIKit.DIM) -> Label:
	return label(text.to_upper(), size, color, tracked_font())

static func num(text: String, size: float = 12.0, color: Color = UIKit.CREAM) -> Label:
	return label(text, size, color, UIKit.font_num)

static func wrap(text: String, size: float = 10.0, color: Color = UIKit.CREAM) -> Label:
	var l := label(text, size, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.custom_minimum_size = Vector2(40, 0)
	return l

## "SECTION ----------- right" header.
static func section(title: String, right: String = "", color: Color = UIKit.MUSTARD) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	h.add_child(caps(title, 8.5, color))
	var line := ColorRect.new()
	line.color = Color(color.r, color.g, color.b, 0.22)
	line.custom_minimum_size = Vector2(8, 1)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(line)
	if right != "":
		h.add_child(num(right, 10.0, UIKit.DIM))
	return h

## Slanted pill with text (level badge, cash, "2 POINTS", "ACTIVE").
static func chip(text: String, bg: Color, fg: Color, size: float = 9.0) -> PanelContainer:
	var p := PanelContainer.new()
	var s := flat(bg, 2.0)
	s.skew = Vector2(0.25, 0.0)
	s.content_margin_left = 6; s.content_margin_right = 6; s.content_margin_top = 0; s.content_margin_bottom = 0
	p.add_theme_stylebox_override("panel", s)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_child(label(text, size, fg, UIKit.font_num))
	return p

## Small key hint ("Q", "R", "Esc") or a controller glyph when a texture is given.
static func keycap(text: String, tex: Texture2D = null) -> Control:
	if tex:
		var r := UIKit.icon_rect(tex, fs(13))
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		return r
	var p := PanelContainer.new()
	var s := flat(Color(1, 1, 1, 0.08), 3.0, Color(1, 1, 1, 0.28), 1)
	s.border_width_bottom = 2
	s.content_margin_left = 4; s.content_margin_right = 4; s.content_margin_top = 0; s.content_margin_bottom = 1
	p.add_theme_stylebox_override("panel", s)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_child(label(text, 9.0, UIKit.CREAM, UIKit.font_bold))
	return p

## Slim scrollbar for the sheet's lists (the shared theme's bar has no padding and collapses to nothing).
static func style_scroll(sc: ScrollContainer) -> void:
	var bar := sc.get_v_scroll_bar()
	var track := flat(Color(1, 1, 1, 0.05), 2.0)
	track.content_margin_left = 2; track.content_margin_right = 2; track.content_margin_top = 2; track.content_margin_bottom = 2
	var grab := flat(Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.75), 2.0)
	grab.content_margin_left = 2; grab.content_margin_right = 2; grab.content_margin_top = 6; grab.content_margin_bottom = 6
	var grab_hi := grab.duplicate()
	grab_hi.bg_color = UIKit.MUSTARD
	bar.add_theme_stylebox_override("scroll", track)
	bar.add_theme_stylebox_override("scroll_focus", track)
	bar.add_theme_stylebox_override("grabber", grab)
	bar.add_theme_stylebox_override("grabber_highlight", grab_hi)
	bar.add_theme_stylebox_override("grabber_pressed", grab_hi)

## Thin horizontal gradient used as an accent rule under the header.
static func accent_rule(height: float = 2.0) -> TextureRect:
	var g := Gradient.new()
	g.set_color(0, UIKit.MUSTARD)
	g.set_color(1, Color(PINK.r, PINK.g, PINK.b, 0.0))
	g.add_point(0.45, PINK)
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.width = 256
	gt.height = 1
	var r := TextureRect.new()
	r.texture = gt
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_SCALE
	r.custom_minimum_size = Vector2(16, height)
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r

static func passthrough(n: Node) -> void:
	for c in n.get_children():
		if c is Control:
			c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		passthrough(c)

## The menu sheet itself: dark, rounded, with a soft shadow.
static func sheet_style() -> StyleBoxFlat:
	var s := flat(SHEET_BG, 10.0, LINE, 1)
	s.shadow_color = Color(0, 0, 0, 0.55)
	s.shadow_size = 14
	s.shadow_offset = Vector2(0, 4)
	s.content_margin_left = 12; s.content_margin_right = 12; s.content_margin_top = 10; s.content_margin_bottom = 10
	return s

## One line of text that is cut with "..." when the row is narrow (the detail card shows it whole).
static func line(text: String, size: float = 10.0, col: Color = UIKit.CREAM, font: Font = null) -> Label:
	var l := label(text, size, col, font)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return l

static func grid(cols: int = 2, gap: int = 6) -> GridContainer:
	var g := GridContainer.new()
	g.columns = cols
	g.add_theme_constant_override("h_separation", gap)
	g.add_theme_constant_override("v_separation", gap)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return g

static func spacer_h() -> Control:
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return sp

## Small panel with a big number over a caption (career numbers, run summary).
static func tile(caption: String, value: String, col: Color = UIKit.CREAM, value_size: float = 13.0) -> PanelContainer:
	var p := PanelContainer.new()
	var ps := flat(Color(1, 1, 1, 0.035), 6.0, LINE, 1)
	ps.content_margin_left = 8; ps.content_margin_right = 6; ps.content_margin_top = 3; ps.content_margin_bottom = 4
	p.add_theme_stylebox_override("panel", ps)
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(num(value, value_size, col))
	v.add_child(caps(caption, 7.0, UIKit.DIM))
	p.add_child(v)
	return p

## Quiet rounded box for text that is read, not pressed (notes, explanations).
static func panel_box(child: Control, bg: Color = Color(1, 1, 1, 0.035)) -> PanelContainer:
	var p := PanelContainer.new()
	var s := flat(bg, 6.0, LINE, 1)
	s.content_margin_left = 9; s.content_margin_right = 9; s.content_margin_top = 5; s.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", s)
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(child)
	return p

# ---------------------------------------------------------------- touch scrolling
## The button a finger went down on, so a scroll that starts on it cancels the tap (scrolling never buys,
## eats or changes a setting).
static var _pressing: WeakRef

## Lets a drag that starts on this button scroll the list it is in; the tap is cancelled if it does.
static func touchable(b: BaseButton) -> void:
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.button_down.connect(func(): SheetKit._pressing = weakref(b))

## Called when a list starts scrolling under a finger: the button it started on lets go without acting.
## (Disabling a button clears its press; it is enabled again straight away.)
static func cancel_press() -> void:
	if _pressing == null:
		return
	var b = _pressing.get_ref()
	_pressing = null
	if b is BaseButton and not b.disabled:
		b.disabled = true
		b.disabled = false

# ---------------------------------------------------------------- buttons
## Card button: a rounded row or tile. Content goes in `box` (an HBox laid out inside the padding).
## The button keeps its `text` (tests and screen readers use it) but does not draw it when content is used.
static func card(text: String, cb: Callable, show_text: bool = false) -> Card:
	var c := Card.new()
	c.text = text
	if not show_text:
		c.hide_text()
	c.pressed.connect(func():
		Audio.sfx("ui_confirm", -6.0, 0.0)
		cb.call())
	c.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	return c

## List row: optional icon, a bold name and one dim line, plus an optional control on the right (a price,
## a chip, pips). The button keeps `text` for tests and screen readers.
static func item(text: String, cb: Callable, name: String, sub: String = "", sub_col: Color = UIKit.DIM, icon: Texture2D = null, right: Control = null) -> Card:
	var c := card(text, cb)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if icon:
		var ic := UIKit.icon_rect(icon, fs(20))
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.box.add_child(ic)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(line(name, 10.0, UIKit.CREAM, UIKit.font_bold))
	if sub != "":
		var sl := line(sub, 8.5, sub_col)
		v.add_child(sl)
		c.set_meta("sub_label", sl)
	c.box.add_child(v)
	if right:
		right.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c.box.add_child(right)
	c.fit()
	return c

## Menu entry (pause, help, title): a name, an optional one-line explanation, and a chevron.
static func action(text: String, cb: Callable, sub: String = "", accent_col: Color = Color(0, 0, 0, 0)) -> Card:
	var c := item(text, cb, text, sub)
	c.chevron = true
	c.accent = accent_col
	c.fit()
	return c

## Plain button card with its text centred (dialog answers, Buy, Leave).
static func button(text: String, cb: Callable, min_w: float = 0.0, accent_col: Color = Color(0, 0, 0, 0)) -> Card:
	var c := card(text, cb)
	var l := label(text, 10.0, UIKit.CREAM, UIKit.font_bold)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	c.box.add_child(l)
	c.accent = accent_col
	c.set_min_width(min_w)
	return c

## On/off card with a switch. Confirm, a tap, or left/right flips it.
static func toggle(label_text: String, on_text: String, off_text: String, value: bool, on_change: Callable) -> Card:
	var c := Card.new()
	c.text = label_text
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.box.add_child(line(label_text, 10.0, UIKit.CREAM))
	var state := caps(on_text if value else off_text, 8.0, UIKit.MUSTARD if value else UIKit.DIM)
	state.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.box.add_child(state)
	var sw := Switch.new()
	sw.on = value
	c.box.add_child(sw)
	c.hide_text()
	c.fit()
	var flip := func(v: bool):
		sw.on = v
		sw.queue_redraw()
		state.text = (on_text if v else off_text).to_upper()
		state.add_theme_color_override("font_color", UIKit.MUSTARD if v else UIKit.DIM)
		Audio.sfx("ui_move", -8.0, 0.0)
		on_change.call(v)
	c.pressed.connect(func(): flip.call(not sw.on))
	c.gui_input.connect(func(ev: InputEvent):
		if ev.is_action_pressed("ui_left") or ev.is_action_pressed("ui_right"):
			flip.call(not sw.on)
			c.accept_event())
	c.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	return c

## Setting with a list of values: the name on the left, the value on the right (a switch for Off/On).
## Confirm or a tap steps forward; left/right step either way. `text` stays "Name:  < Value >".
static func cycler(label_text: String, options: Array, current: int, on_change: Callable) -> Card:
	var c := Card.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.set_meta("idx", clampi(current, 0, options.size() - 1))
	c.box.add_child(line(label_text, 10.0, UIKit.CREAM))
	var is_switch := options.size() == 2 and options.has("On") and options.has("Off")
	var val := label("", 9.5, UIKit.MUSTARD, UIKit.font_bold)
	val.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var sw: Switch = null
	if is_switch:
		val = caps("", 8.0, UIKit.MUSTARD)
		val.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c.box.add_child(val)
		sw = Switch.new()
		c.box.add_child(sw)
	else:
		var pill := PanelContainer.new()
		var ps := flat(Color(1, 1, 1, 0.06), 9.0)
		ps.content_margin_left = 7; ps.content_margin_right = 7; ps.content_margin_top = 0; ps.content_margin_bottom = 1
		pill.add_theme_stylebox_override("panel", ps)
		pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var ph := HBoxContainer.new()
		ph.add_theme_constant_override("separation", 5)
		ph.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ph.add_child(label("<", 9.5, UIKit.DIM, UIKit.font_bold))
		ph.add_child(val)
		ph.add_child(label(">", 9.5, UIKit.DIM, UIKit.font_bold))
		pill.add_child(ph)
		c.box.add_child(pill)
	var refresh := func():
		var v := str(options[int(c.get_meta("idx"))])
		c.text = "%s:  < %s >" % [label_text, v]
		if sw:
			sw.on = v == "On"
			sw.queue_redraw()
			val.text = v.to_upper()
			val.add_theme_color_override("font_color", UIKit.MUSTARD if sw.on else UIKit.DIM)
		else:
			val.text = v
	refresh.call()
	c.hide_text()
	c.fit()
	var step := func(d: int):
		var i := (int(c.get_meta("idx")) + d + options.size()) % options.size()
		c.set_meta("idx", i)
		refresh.call()
		Audio.sfx("ui_move", -8.0, 0.0)
		on_change.call(i)
	c.pressed.connect(func(): step.call(1))
	c.gui_input.connect(func(ev: InputEvent):
		if ev.is_action_pressed("ui_left"):
			step.call(-1)
			c.accept_event()
		elif ev.is_action_pressed("ui_right"):
			step.call(1)
			c.accept_event())
	c.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	return c

## Volume-style setting (0..1) with a ten-step bar. Left/right move 10%; tapping the bar sets that level;
## confirm (or a tap elsewhere on the row) steps up and wraps to 0 after 100%. `text` keeps the old form.
static func slider(label_text: String, value: float, on_change: Callable) -> Card:
	var c := Card.new()
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.set_meta("v", value)
	c.box.add_child(line(label_text, 10.0, UIKit.CREAM))
	var bar := SkewBar.new(fs(7))
	bar.custom_minimum_size = Vector2(fs(96), fs(7))
	bar.max_v = 1.0
	c.box.add_child(bar)
	var pct := num("", 11.0, UIKit.CREAM)
	pct.custom_minimum_size = Vector2(fs(30), 0)
	pct.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	pct.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.box.add_child(pct)
	var refresh := func():
		var v: float = c.get_meta("v")
		var n := int(round(v * 10.0))
		c.text = "%s:  %s%s %d%%" % [label_text, "#".repeat(n), ".".repeat(10 - n), int(round(v * 100))]
		bar.segs = [[v, UIKit.MUSTARD]]
		bar.queue_redraw()
		pct.text = "%d%%" % int(round(v * 100))
	refresh.call()
	c.hide_text()
	c.fit()
	var set_v := func(v: float):
		c.set_meta("v", clampf(snappedf(v, 0.1), 0.0, 1.0))
		refresh.call()
		on_change.call(float(c.get_meta("v")))
		Audio.sfx("ui_move", -6.0, 0.0)
	c.gui_input.connect(func(ev: InputEvent):
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			c.set_meta("tap", ev.position)
		elif ev.is_action_pressed("ui_left"):
			set_v.call(float(c.get_meta("v")) - 0.1)
			c.accept_event()
		elif ev.is_action_pressed("ui_right"):
			set_v.call(float(c.get_meta("v")) + 0.1)
			c.accept_event())
	c.pressed.connect(func():
		var v: float = c.get_meta("v")
		if c.has_meta("tap"):
			var p: Vector2 = c.get_meta("tap")
			c.remove_meta("tap")
			var r := Rect2(bar.position + c.box.position, bar.size).grow_individual(4, 8, 4, 8)
			if r.has_point(p):
				set_v.call(clampf((p.x - r.position.x - 4.0) / maxf(1.0, bar.size.x), 0.0, 1.0))
				return
		set_v.call(v + 0.1 if v < 0.99 else 0.0))
	c.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	return c

static func style_card(b: Button, radius: float = 6.0) -> void:
	var n := flat(CARD, radius, LINE, 1)
	var h := flat(CARD_HI, radius, Color(1, 1, 1, 0.16), 1)
	var p := flat(CARD_DOWN, radius, Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.6), 1)
	var d := flat(Color(0.1, 0.08, 0.12, 0.6), radius, LINE, 1)
	var f := flat(Color(0, 0, 0, 0), radius + 1.0, UIKit.MUSTARD, 2)
	f.draw_center = false
	f.set_expand_margin_all(1.0)
	var pad := 5.0 if InputPrompts.kind == "touch" else 3.0
	for s in [n, h, p, d]:
		s.content_margin_left = 9; s.content_margin_right = 9; s.content_margin_top = pad; s.content_margin_bottom = pad + 1
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", h)
	b.add_theme_stylebox_override("pressed", p)
	b.add_theme_stylebox_override("hover_pressed", p)
	b.add_theme_stylebox_override("disabled", d)
	b.add_theme_stylebox_override("focus", f)
	for k in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		b.add_theme_color_override(k, UIKit.CREAM)
	b.add_theme_color_override("font_disabled_color", UIKit.DIM)

## Slanted tab: mustard when active, glass when not.
static func tab(text: String, active: bool, cb: Callable, upper: bool = true) -> Button:
	var b := Button.new()
	b.text = text.to_upper() if upper else text
	b.focus_mode = Control.FOCUS_ALL
	b.add_theme_font_override("font", tracked_font())
	b.add_theme_font_size_override("font_size", fs(9.0))
	set_tab_active(b, active)
	b.pressed.connect(func():
		Audio.sfx("ui_confirm", -8.0, 0.0)
		cb.call())
	b.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	b.custom_minimum_size.y = thumb()
	return b

## The least height of whatever a finger has to hit. On a phone (a long screen) everything is half the size it has on a tablet.
static func thumb() -> float:
	if InputPrompts.kind != "touch":
		return 20.0
	var tree := Engine.get_main_loop() as SceneTree
	return 34.0 if tree != null and tree.root.get_visible_rect().size.x > 740.0 else 26.0

static func set_tab_active(b: Button, active: bool) -> void:
	var base := flat(UIKit.MUSTARD if active else Color(1, 1, 1, 0.055), 2.0)
	var hov := flat(UIKit.MUSTARD.lightened(0.15) if active else Color(1, 1, 1, 0.12), 2.0)
	var foc := flat(Color(0, 0, 0, 0), 2.0, UIKit.CREAM, 1)
	foc.draw_center = false
	foc.set_expand_margin_all(1.5)
	var pad := 5.0 if InputPrompts.kind == "touch" else 3.0
	for s in [base, hov, foc]:
		s.skew = Vector2(0.3, 0.0)
		s.content_margin_left = 12; s.content_margin_right = 12; s.content_margin_top = pad; s.content_margin_bottom = pad
	b.add_theme_stylebox_override("normal", base)
	b.add_theme_stylebox_override("hover", hov)
	b.add_theme_stylebox_override("pressed", hov)
	b.add_theme_stylebox_override("hover_pressed", hov)
	b.add_theme_stylebox_override("focus", foc)
	var fg := UIKit.INK if active else UIKit.DIM
	var fgh := UIKit.INK if active else UIKit.CREAM
	b.add_theme_color_override("font_color", fg)
	b.add_theme_color_override("font_focus_color", fg)
	b.add_theme_color_override("font_hover_color", fgh)
	b.add_theme_color_override("font_pressed_color", fgh)
	b.add_theme_color_override("font_hover_pressed_color", fgh)

## Round counter on a tab (unspent points).
static func badge_on(b: Control, text: String) -> void:
	var p := PanelContainer.new()
	var s := flat(PINK, 7.0)
	s.content_margin_left = 3; s.content_margin_right = 3; s.content_margin_top = 0; s.content_margin_bottom = 0
	p.add_theme_stylebox_override("panel", s)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := label(text, 8.0, Color.WHITE, UIKit.font_num)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p.add_child(l)
	b.add_child(p)
	# pinned to the button's top-right corner, overhanging it a little
	p.anchor_left = 1.0; p.anchor_right = 1.0; p.anchor_top = 0.0; p.anchor_bottom = 0.0
	p.offset_left = -7.0; p.offset_right = -7.0; p.offset_top = -6.0; p.offset_bottom = -6.0

# ---------------------------------------------------------------- custom controls
class Card extends Button:
	## Rounded card; `box` holds its content. accent draws a coloured stripe on the left edge.
	var box: HBoxContainer
	var accent := Color(0, 0, 0, 0)
	var chevron := false
	var pad := Vector2(9, 4)
	var most := INF                  # no taller than this for a finger's sake, where a whole list has to fit on the screen
	var _min_w := 0.0

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL
		alignment = HORIZONTAL_ALIGNMENT_LEFT
		SheetKit.style_card(self)
		SheetKit.touchable(self)
		if InputPrompts.kind == "touch":
			pad.y = 6
		box = HBoxContainer.new()
		box.add_theme_constant_override("separation", 7)
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(box)
		box.set_anchors_preset(Control.PRESET_FULL_RECT)
		box.minimum_size_changed.connect(fit)

	func hide_text() -> void:
		for k in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color", "font_disabled_color"]:
			add_theme_color_override(k, Color(0, 0, 0, 0))

	func set_min_width(w: float) -> void:
		_min_w = w
		fit()

	## Size the card from its content and lay the content out inside the padding.
	func fit() -> void:
		var left := pad.x + (4.0 if accent.a > 0.0 else 0.0)
		var right := pad.x + (10.0 if chevron else 0.0)
		box.offset_left = left
		box.offset_right = -right
		box.offset_top = pad.y
		box.offset_bottom = -pad.y
		var m := box.get_combined_minimum_size()
		custom_minimum_size = Vector2(maxf(_min_w, m.x + left + right), maxf(m.y + pad.y * 2.0, minf(SheetKit.thumb(), most)))

	func _draw() -> void:
		box.modulate.a = 0.45 if disabled else 1.0
		if accent.a > 0.0:
			var r := Rect2(Vector2(3, 5), Vector2(3, maxf(2.0, size.y - 10.0)))
			draw_style_box(SheetKit.flat(accent, 1.5), r)
		if chevron:
			var c := Vector2(size.x - pad.x - 3.0, size.y * 0.5)
			var col := UIKit.MUSTARD if has_focus() else UIKit.DIM
			draw_polyline(PackedVector2Array([c + Vector2(-3, -4), c, c + Vector2(-3, 4)]), col, 1.5, true)

class SkewBar extends Control:
	## Slanted bar made of coloured segments: [[value, colour], ...] against max_v.
	var segs: Array = []
	var max_v := 1.0
	var sk := 2.0
	var back := Color(1, 1, 1, 0.07)
	var fill := 1.0

	func _init(h: float = 6.0) -> void:
		custom_minimum_size = Vector2(30, h)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER
		sk = clampf(h * 0.4, 1.0, 3.0)

	func set_fill(v: float) -> void:
		fill = v
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, Vector2(size.x - sk, size.y))
		if r.size.x <= 2.0:
			return
		draw_colored_polygon(SheetKit.skew_poly(r.grow(1.0), sk), Color(0.02, 0.012, 0.035, 0.85))
		draw_colored_polygon(SheetKit.skew_poly(r, sk), back)
		var x := 0.0
		for s in segs:
			var w: float = r.size.x * clampf(float(s[0]) / maxf(max_v, 0.001), 0.0, 1.0) * fill
			w = minf(w, r.size.x - x)
			if w < 0.5:
				continue
			draw_colored_polygon(SheetKit.skew_poly(Rect2(Vector2(x, 0), Vector2(w, r.size.y)), sk), s[1])
			x += w
		if x >= 1.0:
			draw_colored_polygon(SheetKit.skew_poly(Rect2(Vector2.ZERO, Vector2(x, maxf(1.0, r.size.y * 0.38))), sk * 0.38), Color(1, 1, 1, 0.18))

class Pips extends Control:
	## n slanted pips, `on` of them lit (mastery, workbench tiers).
	var n := 5
	var on := 0
	var col := UIKit.MUSTARD
	var pw := 9.0

	func _init(count: int, lit: int, colour: Color, h: float = 7.0) -> void:
		n = count
		on = lit
		col = colour
		pw = h * 1.4
		custom_minimum_size = Vector2(count * (pw + 3.0) + 2.0, h)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		var sk := size.y * 0.35
		for i in n:
			var r := Rect2(Vector2(i * (pw + 3.0), 0), Vector2(pw, size.y))
			if i < on:
				draw_colored_polygon(SheetKit.skew_poly(r, sk), col)
				draw_colored_polygon(SheetKit.skew_poly(Rect2(r.position, Vector2(pw, size.y * 0.4)), sk * 0.4), Color(1, 1, 1, 0.22))
			else:
				draw_colored_polygon(SheetKit.skew_poly(r, sk), Color(1, 1, 1, 0.08))

class Badge extends Control:
	## Stat icon on a slanted tile tinted with the stat colour.
	var tex: Texture2D
	var col := UIKit.CREAM

	func _init(t: Texture2D, colour: Color, sz: float) -> void:
		tex = t
		col = colour
		custom_minimum_size = Vector2(sz + 4.0, sz)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		var sk := 4.0
		var r := Rect2(Vector2.ZERO, Vector2(size.x - sk, size.y))
		draw_colored_polygon(SheetKit.skew_poly(r, sk), Color(col.r, col.g, col.b, 0.2))
		var p := SheetKit.skew_poly(r, sk)
		p.append(p[0])
		draw_polyline(p, Color(col.r, col.g, col.b, 0.85), 1.0, true)
		if tex:
			var s := size.y * 0.72
			draw_texture_rect(tex, Rect2(Vector2((size.x - s) * 0.5, (size.y - s) * 0.5), Vector2(s, s)), false)

class Plus extends Control:
	## "+" disc shown on stat rows while there are points to spend.
	func _init(sz: float) -> void:
		custom_minimum_size = Vector2(sz, sz)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		var c := size * 0.5
		var rad := minf(size.x, size.y) * 0.5
		draw_circle(c, rad, UIKit.MUSTARD, true, -1.0, true)
		var a := rad * 0.5
		draw_line(c - Vector2(a, 0), c + Vector2(a, 0), UIKit.INK, 2.0, true)
		draw_line(c - Vector2(0, a), c + Vector2(0, a), UIKit.INK, 2.0, true)

class Switch extends Control:
	## On/off switch drawn inside a toggle card.
	var on := false

	func _init() -> void:
		custom_minimum_size = Vector2(SheetKit.fs(26), SheetKit.fs(13))
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		var rad := size.y * 0.5
		draw_style_box(SheetKit.flat(UIKit.MUSTARD if on else Color(1, 1, 1, 0.12), rad), r)
		var kx := size.x - rad if on else rad
		draw_circle(Vector2(kx, rad), rad - 2.0, UIKit.INK if on else UIKit.CREAM, true, -1.0, true)

class Portrait extends Control:
	## Nico's face in a mustard frame with the level badge across the bottom edge.
	var level_text := ""

	func _init(sz: float) -> void:
		custom_minimum_size = Vector2(sz, sz)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		size_flags_vertical = Control.SIZE_SHRINK_CENTER

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		draw_style_box(SheetKit.flat(Color(0.2, 0.13, 0.22), 6.0, UIKit.MUSTARD, 1), r)
		var pi := SpriteLib.portrait_info("nico")
		if pi.texture:
			var ps := float(pi.size)
			draw_texture_rect_region(pi.texture, r.grow(-1.5), Rect2(0, 0, ps, ps))
		if level_text != "":
			var fn: Font = UIKit.font_num
			var fsz := SheetKit.fs(10)
			var tw := fn.get_string_size(level_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x
			var b := Rect2(Vector2(-4, size.y - fsz * 0.75), Vector2(tw + 10.0, fsz + 1.0))
			draw_colored_polygon(SheetKit.skew_poly(b.grow(1.0), 3.0), UIKit.INK)
			draw_colored_polygon(SheetKit.skew_poly(b, 3.0), UIKit.MUSTARD)
			draw_string(fn, Vector2(b.position.x + 5.0, b.end.y - fsz * 0.18), level_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, UIKit.INK)

class Stripes extends Control:
	## Faint diagonal lines behind the header, clipped to its rounded card.
	func _init() -> void:
		clip_contents = true
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var step := 7.0
		var x := -size.y
		var col := Color(1, 1, 1, 0.028)
		while x < size.x:
			draw_line(Vector2(x, size.y), Vector2(x + size.y, 0), col, 2.0)
			x += step

class Scroll extends ScrollContainer:
	## A sheet list: slim bar, a gutter so content clears it, and drag-to-scroll that also works when the
	## finger starts on a card (cards pass the drag on; the tap is cancelled once the list moves). While touch
	## is in use, focusing a card does not pull the list around, so a finger that lands on a half-visible
	## card can scroll from there without a jump.
	var body: VBoxContainer

	func _init(sep: int = 5, gutter: int = 8) -> void:
		horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		scroll_deadzone = 8
		size_flags_horizontal = Control.SIZE_EXPAND_FILL
		size_flags_vertical = Control.SIZE_EXPAND_FILL
		SheetKit.style_scroll(self)
		var m := MarginContainer.new()
		m.add_theme_constant_override("margin_right", gutter)
		m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		add_child(m)
		body = VBoxContainer.new()
		body.add_theme_constant_override("separation", sep)
		body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		m.add_child(body)
		scroll_started.connect(SheetKit.cancel_press)
		_on_device(InputPrompts.kind)

	func _enter_tree() -> void:
		if not InputPrompts.device_changed.is_connected(_on_device):
			InputPrompts.device_changed.connect(_on_device)

	func _exit_tree() -> void:
		if InputPrompts.device_changed.is_connected(_on_device):
			InputPrompts.device_changed.disconnect(_on_device)

	func _on_device(kind: String) -> void:
		follow_focus = kind != "touch"

class Detail extends PanelContainer:
	## The card on the right of a sheet that explains whatever is selected: a title in the item's colour,
	## optional legend rows, the description, what it would change (brighter, so numbers read first), a hint.
	var title: Label
	var extra: VBoxContainer
	var body: Label
	var strong: Label
	var hint: Label
	var actions: VBoxContainer   # under the text, never scrolled away: an in-menu question and its buttons (empty = hidden)

	func _init(w: float) -> void:
		custom_minimum_size = Vector2(w, 0)
		size_flags_vertical = Control.SIZE_EXPAND_FILL
		set_color(UIKit.MUSTARD)
		var outer := VBoxContainer.new()
		outer.add_theme_constant_override("separation", 6)
		add_child(outer)
		var sc := SheetKit.Scroll.new(6, 2)
		outer.add_child(sc)
		actions = VBoxContainer.new()
		actions.add_theme_constant_override("separation", 5)
		actions.visible = false
		outer.add_child(actions)
		var v := sc.body
		title = SheetKit.wrap("", 12.0, UIKit.MUSTARD)
		title.add_theme_font_override("font", UIKit.font_big)
		v.add_child(title)
		extra = VBoxContainer.new()
		extra.add_theme_constant_override("separation", 2)
		extra.visible = false
		v.add_child(extra)
		body = SheetKit.wrap("", 10.0, UIKit.DIM)
		v.add_child(body)
		strong = SheetKit.wrap("", 10.0, UIKit.CREAM)
		strong.visible = false
		v.add_child(strong)
		hint = SheetKit.wrap("", 8.5, UIKit.DIM)
		hint.visible = false
		v.add_child(hint)

	func set_color(col: Color) -> void:
		var s := SheetKit.flat(Color(0.1, 0.074, 0.135, 0.96), 8.0)
		s.border_color = col
		s.border_width_top = 2
		s.content_margin_left = 10; s.content_margin_right = 8; s.content_margin_top = 9; s.content_margin_bottom = 8
		add_theme_stylebox_override("panel", s)

	## Fill the card. legend: Controls (rows) to show under the title.
	func show_item(t: String, col: Color, text: String, strong_text: String = "", legend: Array = [], hint_text: String = "") -> void:
		title.text = t
		title.add_theme_color_override("font_color", col)
		set_color(col)
		for ch in extra.get_children():
			ch.queue_free()
		for r in legend:
			extra.add_child(r)
		extra.visible = not legend.is_empty()
		body.text = text
		body.visible = text != ""
		set_strong(strong_text)
		hint.text = hint_text
		hint.visible = hint_text != ""

	func set_strong(text: String, warn: bool = false) -> void:
		strong.text = text
		strong.visible = text != ""
		strong.add_theme_color_override("font_color", UIKit.MUSTARD if warn else UIKit.CREAM)

	## A legend row: a coloured pip, a name and an optional value on the right.
	static func legend_row(name: String, value: String, col: Color) -> HBoxContainer:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 6)
		h.add_child(SheetKit.Pips.new(1, 1, col, SheetKit.fs(6)))
		var l := SheetKit.label(name, 9.5, UIKit.CREAM)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		if value != "":
			h.add_child(SheetKit.num(value, 11.0, UIKit.CREAM))
		return h
