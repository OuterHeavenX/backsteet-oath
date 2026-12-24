extends Control
## Title screen. Waits for a first press (browser audio policy), then shows the main menu.

var menus: Array = []
var menu_layer: CanvasLayer
var press_label: Label
var main_box: VBoxContainer
var started := false
var blink := 0.0
var logo: TextureRect
var street: TitleStreet
var drift_t := 0.0
var _rest := NEVER                      # pictures until the next part is made, see _warm_up
const NEVER := 1 << 40

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(1.0).timeout.connect(Packs.start)      # web: the later districts, once the title stands
	get_tree().paused = false
	get_tree().root.theme = UIKit.build_theme()
	UIKit.apply(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build_street()
	var logo_tex := SpriteLib.ui2("logo")
	var top := CenterContainer.new()
	UIKit.place(top, Control.PRESET_CENTER_TOP, -200, 8, 400, 120)
	add_child(top)
	if logo_tex:
		logo = TextureRect.new()
		logo.texture = logo_tex
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		logo.custom_minimum_size = Vector2(400, 120)
		logo.pivot_offset = Vector2(200, 60)
		top.add_child(logo)
		logo.modulate.a = 0.0
		logo.scale = Vector2(1.12, 1.12)
		var tw := logo.create_tween()
		tw.tween_property(logo, "modulate:a", 1.0, 0.6)
		tw.parallel().tween_property(logo, "scale", Vector2.ONE, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		var l := UIKit.heading("BACKSTREET OATH")
		l.add_theme_font_size_override("font_size", 28)
		top.add_child(l)
	var sub := UIKit.label("BELLWETHER  ·  1988", UIKit.CREAM, 0, HORIZONTAL_ALIGNMENT_CENTER)
	UIKit.place(sub, Control.PRESET_CENTER_TOP, -100, 126, 200, 12)
	sub.add_theme_color_override("font_outline_color", UIKit.INK)
	sub.add_theme_constant_override("outline_size", 4)
	add_child(sub)
	press_label = UIKit.label("PRESS ANY BUTTON", UIKit.MUSTARD)      # where the menu will be: he stands in the middle
	UIKit.place(press_label, Control.PRESET_BOTTOM_LEFT, 34, -58, 240, 14)
	press_label.add_theme_color_override("font_outline_color", UIKit.INK)
	press_label.add_theme_constant_override("outline_size", 4)
	add_child(press_label)
	var ver := UIKit.label("v%s  -  Godot 4.7.2  -  an original game" % SaveService.GAME_VERSION, UIKit.DIM)
	UIKit.place(ver, Control.PRESET_BOTTOM_LEFT, 6, -14, 300, 10)
	ver.add_theme_color_override("font_outline_color", UIKit.INK)
	ver.add_theme_constant_override("outline_size", 3)
	add_child(ver)
	main_box = UIKit.vbox(2)
	UIKit.place(main_box, Control.PRESET_BOTTOM_LEFT, 34, -192, 176, 170)
	main_box.visible = false
	add_child(main_box)
	menu_layer = CanvasLayer.new()
	menu_layer.layer = 20
	add_child(menu_layer)
	if Audio.unlocked:
		_start()
	if range(1, SaveService.SLOTS + 1).any(func(i): return _far(SaveService.slot_info(i))):
		_rest = 50

## A saved game that has come to the later acts.
func _far(si: Dictionary) -> bool:
	return int(si.get("ng_cycle", 0)) > 0 or GameState.stage_index(str(si.get("stage", ""))) >= GameState.stage_index("neon")

## If there is one, the scenes of Act IV and of the evenings after it are read while the title stands (PartsHost.warm_up): one piece, then a
## few pictures without. What is still missing when a game begins comes behind its curtain.
func _warm_up() -> void:
	_rest -= 1
	if _rest <= 0:
		_rest = 5
		if not Act4.warm_up() and not After.warm_up():
			_rest = NEVER

func _process(delta: float) -> void:
	_warm_up()
	drift_t += delta
	if logo and logo.modulate.a >= 1.0:
		logo.position.y = sin(drift_t * 0.8) * 1.2
	if not started:
		blink += delta
		press_label.modulate.a = 0.55 + 0.45 * cos(blink * 3.2)
		press_label.text = {"touch": "TAP TO START", "gamepad": "PRESS ANY BUTTON"}.get(InputPrompts.kind, "PRESS ANY KEY")

func _input(event: InputEvent) -> void:
	if not event is InputEventMouseMotion:
		_rest = maxi(_rest, 30)
	if started:
		return
	if (event is InputEventKey or event is InputEventJoypadButton or event is InputEventMouseButton or event is InputEventScreenTouch) and event.is_pressed():
		get_viewport().set_input_as_handled()
		Audio.unlocked = true
		_start()

func _start() -> void:
	if started:
		return
	started = true
	press_label.visible = false
	Audio.play_music("title", 0.5)
	_build_main()

func _build_main() -> void:
	for c in main_box.get_children():
		c.queue_free()
	main_box.visible = true
	var btns: Array = []
	var entry := func(text: String, cb: Callable) -> SheetKit.Card:
		var c := SheetKit.action(text, cb)
		c.pad.y = 5.0 if InputPrompts.kind == "touch" else 2.5
		c.set_min_width(180)
		return c
	if SaveService.any_save():
		btns.append(entry.call("Continue", _continue))
	btns.append(entry.call("New Game", func(): _slots("new")))
	if SaveService.any_completed_save():
		btns.append(entry.call("New Game+", func(): _slots("ngplus")))
	if SaveService.any_save():
		btns.append(entry.call("Load Game", func(): _slots("load")))
	btns.append(entry.call("Manage Saves", func(): _slots("manage")))
	btns.append(entry.call("Settings", func(): push_menu(SettingsMenu.new())))
	btns.append(entry.call("Controls", func(): push_menu(ControlsMenu.new())))
	btns.append(entry.call("Credits", func(): Story.credits_return = "title"; SceneFlow.goto("res://scenes/credits.tscn")))
	if not OS.has_feature("web"):
		btns.append(entry.call("Quit", func(): get_tree().quit()))
	btns[0].accent = UIKit.MUSTARD
	for b in btns:                       # as tall as a finger likes, as long as all of them fit below the logo
		b.most = (get_viewport_rect().size.y - 22.0 - 106.0) / btns.size() - 2.0
		b.fit()
		main_box.add_child(b)
	main_box.modulate.a = 0.0
	await get_tree().process_frame
	# It stands on the lower edge and grows upward: with a finished game it has more entries than fit below its usual place.
	main_box.offset_top = -maxf(192.0, main_box.get_combined_minimum_size().y + 20.0)
	main_box.modulate.a = 1.0
	btns[0].grab_focus()

func _continue() -> void:
	var slot := SaveService.most_recent_slot()
	if slot > 0 and SaveService.load_game(slot):
		start_loaded_game()

func _slots(mode: String) -> void:
	var m := SlotMenu.new()
	m.mode = mode
	push_menu(m)

func start_new_game(slot: int) -> void:
	GameState.reset_new_game()
	Story.new_game()
	SaveService.current_slot = slot
	SaveService.save_game(slot)
	_close_menus()
	SceneFlow.goto("res://scenes/world.tscn")

## New Game+ from a completed save in `slot`: keep the character, restart the story, save to the same slot.
func start_new_game_plus(slot: int) -> void:
	GameState.start_new_game_plus()
	Story.new_game()
	SaveService.current_slot = slot
	SaveService.save_game(slot)
	_close_menus()
	SceneFlow.goto("res://scenes/world.tscn")

func start_loaded_game() -> void:
	_close_menus()
	SceneFlow.goto("res://scenes/world.tscn")

func _close_menus() -> void:
	for m in menus:
		m.queue_free()
	menus.clear()

# menu host interface
func push_menu(m: Control) -> void:
	if not menus.is_empty():
		menus[-1].remember_focus()
		# a dialog over a menu (Menu.over_parent) leaves that menu on screen behind it
		if not (m is Menu and m.over_parent):
			menus[-1].visible = false
	m.host = self
	menus.append(m)
	menu_layer.add_child(m)
	main_box.visible = false

func pop_menu(m: Control) -> void:
	menus.erase(m)
	m.queue_free()
	if menus.is_empty():
		_build_main()
	else:
		menus[-1].visible = true
		menus[-1].restore_focus()

func top_menu() -> Control:
	return menus[-1] if not menus.is_empty() else null

func toast(_m: String) -> void:
	pass


## Kettle Street at the last light. Whoever has seen the story through finds the fence gone, the pier lit, and is not alone.
func _build_street() -> void:
	if TitleStreet.exists():
		if not Settings.pier_lit and SaveService.any_finished_act_four():      # stays so when that save goes on to New Game+
			Settings.pier_lit = true
			Settings.save_settings()
		street = TitleStreet.make(Settings.pier_lit)
		street.still = Settings.flash < 0.5
		add_child(street)
	else:
		var cr := ColorRect.new()
		cr.color = Color(0.16, 0.1, 0.16)
		cr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(cr)
	var vig := TextureRect.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(0, 0, 0, 0), Color(0.05, 0.01, 0.08, 0.42)])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.52, 0.45)
	gt.fill_to = Vector2(1.25, 0.45)
	vig.texture = gt
	vig.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	vig.stretch_mode = TextureRect.STRETCH_SCALE
	vig.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vig.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(vig)
