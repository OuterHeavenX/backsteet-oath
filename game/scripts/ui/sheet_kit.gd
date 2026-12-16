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
static func tab(text: String, active: bool, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text.to_upper()
	b.focus_mode = Control.FOCUS_ALL
	b.add_theme_font_override("font", tracked_font())
	b.add_theme_font_size_override("font_size", fs(9.0))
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
	b.pressed.connect(func():
		Audio.sfx("ui_confirm", -8.0, 0.0)
		cb.call())
	b.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	return b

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
	var _min_w := 0.0

	func _init() -> void:
		focus_mode = Control.FOCUS_ALL
		alignment = HORIZONTAL_ALIGNMENT_LEFT
		SheetKit.style_card(self)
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
		custom_minimum_size = Vector2(maxf(_min_w, m.x + left + right), m.y + pad.y * 2.0)

	func _draw() -> void:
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
