extends Control
## Scrolling credits over the picture of the title. Returns to the title or into postgame free roam.
## Faster: PUNCH, confirm, or a finger (mouse button) held on the picture. Out: SKIP in the corner, Esc, (B) or Menu.

const WIDE := 400.0

var scroll: VBoxContainer
var skip: Button
var hint: Label
var speed := 18.0
var done := false
var _kind := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().root.theme = UIKit.build_theme()
	UIKit.apply(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color(0.07, 0.05, 0.09)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	if TitleStreet.exists():
		var street := TitleStreet.make(Settings.pier_lit or (Story.credits_return == "world" and GameState.has_flag("a4_lights_done")), false)
		street.still = Settings.flash < 0.5
		street.modulate = Color(0.4, 0.34, 0.43)
		add_child(street)
	scroll = UIKit.vbox(4)
	scroll.mouse_filter = Control.MOUSE_FILTER_IGNORE
	scroll.position = Vector2(get_viewport_rect().size.x / 2.0 - WIDE / 2.0, get_viewport_rect().size.y + 10)
	scroll.size = Vector2(WIDE, 0)
	add_child(scroll)
	var logo := SpriteLib.ui2("logo")
	if logo:
		var tr := TextureRect.new()
		tr.texture = logo
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE        # as on the title; at its own size it pushes every line aside
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.custom_minimum_size = Vector2(WIDE, 120)
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		scroll.add_child(tr)
	for entry in Content.story.get("credits", []):
		var l: Label
		if entry.begins_with("#"):
			l = UIKit.heading(entry.substr(1))
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			scroll.add_child(UIKit.spacer(8))
		else:
			l = UIKit.label(entry, UIKit.CREAM, 0, HORIZONTAL_ALIGNMENT_CENTER)
		l.custom_minimum_size = Vector2(WIDE, 0)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_ink(l)
		scroll.add_child(l)
	hint = UIKit.label("", UIKit.CREAM)
	UIKit.place(hint, Control.PRESET_BOTTOM_LEFT, 6, -14, 400, 10)
	_ink(hint)
	add_child(hint)
	skip = Button.new()
	skip.text = "SKIP >>"
	skip.focus_mode = Control.FOCUS_NONE
	skip.pressed.connect(_finish)
	UIKit.place(skip, Control.PRESET_TOP_RIGHT, -(DialogueBox.SKIP_SIZE.x + DialogueBox.SKIP_MARGIN.x), DialogueBox.SKIP_MARGIN.y, DialogueBox.SKIP_SIZE.x, DialogueBox.SKIP_SIZE.y)
	add_child(skip)
	Audio.play_music("ending", 1.0)

func _ink(l: Label) -> void:
	l.add_theme_color_override("font_outline_color", UIKit.INK)
	l.add_theme_constant_override("outline_size", 4)

func _process(delta: float) -> void:
	if done:
		return
	if InputPrompts.kind != _kind:
		_kind = InputPrompts.kind
		hint.text = "Hold a finger on the picture to speed up" if _kind == "touch" \
			else "Hold %s to speed up   -   %s to skip" % [InputPrompts.tag("punch"), InputPrompts.tag("pause")]
	var fast := Input.is_action_pressed("punch") or Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	scroll.position.x = get_viewport_rect().size.x / 2.0 - WIDE / 2.0        # a tablet may be turned round
	scroll.position.y -= speed * (4.0 if fast else 1.0) * delta
	if scroll.position.y + scroll.size.y < -20:
		_finish()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
		_finish()

func _finish() -> void:
	if done:
		return
	done = true
	if Story.credits_return == "world":
		SceneFlow.goto("res://scenes/world.tscn")
	else:
		SceneFlow.goto("res://scenes/title.tscn")
