class_name Menu
extends Control
## Base class for stacked menus. Full-screen dim + centered panel, reliable Back (ui_cancel),
## remembers focus, works with keyboard, controller, mouse and touch.

signal closed

var host: Node           # object with push_menu/pop_menu (World or Title)
var first_focus: Control
var back_allowed := true
var dim: ColorRect
var root_panel: PanelContainer
var content: VBoxContainer
var head_extra: HBoxContainer      # beside the title: chips (cash, playtime, ...)
var sheet_row: HBoxContainer       # make_sheet: list + detail card
var list_scroll: SheetKit.Scroll   # make_sheet: the list
var side: SheetKit.Detail          # make_sheet: the detail card (null without one)
var _last_focus: Control
var _faded := false
## A dialog over the menu that opened it (a question, a manual preview): that menu stays on screen, dimmed,
## instead of being hidden, so answering never seems to leave it. Only the top menu takes input.
var over_parent := false

func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP

## The menu sheet: a dark rounded card on a dimmed screen. With a title it gets a header (the title, room for
## chips in `head_extra`, and an always-visible Back card) over an accent rule. An empty title makes a plain
## dialog card (questions, choices).
func make_frame(title: String, min_size: Vector2 = Vector2(300, 200)) -> VBoxContainer:
	dim = ColorRect.new()
	dim.color = Color(0.02, 0.012, 0.035, 0.62 if over_parent else 0.74)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	root_panel = UIKit.panel(min_size)
	root_panel.add_theme_stylebox_override("panel", SheetKit.sheet_style())
	center.add_child(root_panel)
	content = UIKit.vbox(6)
	root_panel.add_child(content)
	if title != "":
		var head := UIKit.hbox(8)
		content.add_child(head)
		var h := SheetKit.label(title, 14.0, UIKit.CREAM, UIKit.font_big)
		h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		head.add_child(h)
		head_extra = UIKit.hbox(5)
		head_extra.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		head_extra.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		head.add_child(head_extra)
		if back_allowed:
			head.add_child(back_card())
		content.add_child(SheetKit.accent_rule())
	return content

## Full-size sheet like Status & Bag: the header, then a list on the left (scrolls; a drag works from any
## card) and a detail card on the right that explains the selected row (side_frac 0 = no detail card).
## Returns the list's VBox; the detail card is `side`.
func make_sheet(title: String, side_frac: float = 0.36, max_w: float = 800.0, max_h: float = 470.0) -> VBoxContainer:
	var vs := get_viewport_rect().size
	var w := clampf(vs.x - 24.0, minf(560.0, max_w), max_w)
	var h := clampf(vs.y - 16.0, minf(300.0, max_h), max_h)
	var c := make_frame(title, Vector2(w, h))
	sheet_row = UIKit.hbox(10)
	sheet_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.add_child(sheet_row)
	list_scroll = SheetKit.Scroll.new()
	sheet_row.add_child(list_scroll)
	side = null
	if side_frac > 0.0:
		side = SheetKit.Detail.new(clampf(w * side_frac, 170.0, 250.0))
		sheet_row.add_child(side)
	return list_scroll.body

## Always-visible Back control (touch and mouse), with the key or button that does the same.
func back_card() -> Control:
	var b := SheetKit.Card.new()
	b.text = "Back"
	b.hide_text()
	b.focus_mode = Control.FOCUS_NONE
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.box.add_child(SheetKit.caps("Back", 9.0, UIKit.CREAM))
	match InputPrompts.kind:
		"keyboard": b.box.add_child(SheetKit.keycap("Esc"))
		"gamepad": b.box.add_child(SheetKit.keycap("", SpriteLib.ui2_half("gp_b")))
	b.fit()
	b.pressed.connect(func():
		if back_allowed:
			Audio.sfx("ui_cancel", -6.0, 0.0)
			close())
	return b

func back_button() -> Control:
	return back_card()

func _ready() -> void:
	UIKit.apply(self)
	build()
	if root_panel and not _faded:
		_faded = true
		root_panel.modulate.a = 0.0
		create_tween().tween_property(root_panel, "modulate:a", 1.0, 0.12)
	await get_tree().process_frame
	focus_first()

## Override to construct the menu.
func build() -> void:
	pass

func focus_first() -> void:
	if first_focus and is_instance_valid(first_focus) and first_focus.is_visible_in_tree():
		first_focus.grab_focus()
		return
	var b := _find_focusable(self)
	if b:
		b.grab_focus()

func _find_focusable(n: Node) -> Control:
	for c in n.get_children():
		if c is Control and c.focus_mode == Control.FOCUS_ALL and c.is_visible_in_tree() and not (c is Button and c.disabled):
			return c
		var r := _find_focusable(c)
		if r:
			return r
	return null

func _unhandled_input(event: InputEvent) -> void:
	if not is_top():
		return
	if event.is_action_pressed("ui_cancel") or (event.is_action_pressed("pause") and not event.is_action_pressed("ui_accept")):
		if back_allowed:
			get_viewport().set_input_as_handled()
			Audio.sfx("ui_cancel", -6.0, 0.0)
			close()
	elif event is InputEventJoypadButton or event is InputEventKey:
		# recover focus if it was lost (e.g. after a mouse click on empty space)
		var f := get_viewport().gui_get_focus_owner()
		if f == null or not is_ancestor_of(f):
			focus_first()
			return
	for way in [1, -1]:
		if event.is_action_pressed("ui_down" if way > 0 else "ui_up", true):
			var next := beyond(get_viewport().gui_get_focus_owner(), way)
			if next != null:
				get_viewport().set_input_as_handled()
				next.grab_focus()
			return

## Whatever comes next below (`way` 1) or above (-1) and cannot be seen yet. The arrow keys only find what is in the window of a list:
## a page that begins with a long text (large letters on a small screen) would keep its cards to itself.
func beyond(from: Control, way: int) -> Control:
	if from == null or not is_ancestor_of(from):
		return null
	var here := from.get_global_rect()
	var best: Control = null
	var least := INF
	for b in _all_buttons(self):
		if b == from or b.focus_mode != Control.FOCUS_ALL or not b.is_visible_in_tree() or b is BaseButton and b.disabled:
			continue
		var r: Rect2 = b.get_global_rect()
		var far := r.position.y - here.end.y if way > 0 else here.position.y - r.end.y
		if far > -1.0 and far + absf(r.get_center().x - here.get_center().x) * 0.2 < least:
			least = far + absf(r.get_center().x - here.get_center().x) * 0.2
			best = b
	return best

func is_top() -> bool:
	if host and host.has_method("top_menu"):
		return host.top_menu() == self
	return true

func close() -> void:
	closed.emit()
	if host and host.has_method("pop_menu"):
		host.pop_menu(self)
	else:
		queue_free()

func remember_focus() -> void:
	_last_focus = get_viewport().gui_get_focus_owner()

func restore_focus() -> void:
	if _last_focus and is_instance_valid(_last_focus) and _last_focus.is_visible_in_tree():
		_last_focus.grab_focus()
	else:
		focus_first()

func rebuild() -> void:
	var idx := -1
	var f := get_viewport().gui_get_focus_owner()
	var btns := _all_buttons(self)
	if f:
		idx = btns.find(f)
	for c in get_children():
		c.queue_free()
	first_focus = null
	await get_tree().process_frame
	build()
	await get_tree().process_frame
	var nb := _all_buttons(self)
	if idx >= 0 and idx < nb.size():
		nb[idx].grab_focus()
	else:
		focus_first()

func _all_buttons(n: Node) -> Array:
	var out: Array = []
	for c in n.get_children():
		if c is BaseButton or c is Slider:
			out.append(c)
		out.append_array(_all_buttons(c))
	return out
