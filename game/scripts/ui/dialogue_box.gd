class_name DialogueBox
extends Control
## Portrait dialogue with typewriter text. Advance: Punch/Confirm/Grab/tap. Skip all: Back/Cancel.
## Lines: [speaker, emotion, text]. Choices return the selected index.
## A line that goes on by itself has a fourth entry: {"hold": secs} after its text stands there, or {"until": secs} since the
## conversation began (words to a song). Tapping still goes on at once; whoever reads ahead finds the last line waiting.

signal finished
signal line_shown(notes: Dictionary)      # a line has come up; its acting notes ({} without any), see Room.direct
signal line_advanced

const EMOTIONS := {"neutral": 0, "happy": 1, "angry": 2, "surprised": 3, "sad": 4, "tender": 5}
const PLAINER := {"tender": "happy"}      # the face of somebody whose portrait does not have that one
const FACE_ON := ["harold", "lost", "phone", "tape"]      # they look at us: turned round, nobody could read what is written there
## SKIP's size and its distance from the top-right corner of the screen (kept clear of rounded screen corners).
const SKIP_SIZE := Vector2(64, 24)
const SKIP_MARGIN := Vector2(12, 8)
## The narrowest screens (4:3 and a phone held upright) are 640 wide.
const WIDTH := 600.0

var panel: PanelContainer
var portrait: TextureRect
var portrait_frame: PanelContainer
var name_label: Label
var text_label: Label
var hint: Label
var choice_box: VBoxContainer
var lines: Array = []
var idx := 0
var shown := 0.0
var full_text := ""
var active := false
var choosing := false
## Who says the line on screen ("" when no conversation is open) and how. The room reads these to let that person gesture.
var speaker := ""
var emotion := "neutral"
var ask_talk := 0.0        # a question shows its whole text at once: seconds the speaker still gestures
var choice_result := -1
var skip_requested := false
var advance_cd := 0.0
var skip_btn: Button
var hbox: HBoxContainer
var portrait_spacer: Control
var portrait_left := true
var talk_t := 0.0
var play_t := 0.0            # seconds since the conversation began
var full_t := 0.0            # seconds since the present line stood there in full
var frame_over: TextureRect

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false

func _ready() -> void:
	UIKit.apply(self)
	panel = PanelContainer.new()
	panel.custom_minimum_size = Vector2(WIDTH, 84)
	UIKit.place(panel, Control.PRESET_CENTER_BOTTOM, -WIDTH / 2.0, -90, WIDTH, 84)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var ps := UIKit.panel_style(Color(0.075, 0.055, 0.1, 0.94), Color(0.95, 0.72, 0.23, 0.6), 1)
	ps.border_width_left = 0
	ps.border_width_right = 0
	ps.border_width_bottom = 0
	ps.border_width_top = 2
	ps.shadow_color = Color(0, 0, 0, 0.4)
	ps.shadow_size = 6
	ps.content_margin_left = 10
	ps.content_margin_right = 10
	ps.content_margin_top = 8
	var tbox := SpriteLib.ui2_box("dialog_box", 10.0)
	panel.add_theme_stylebox_override("panel", tbox if tbox else ps)
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN   # extra lines/choices grow upward, never into the control deck
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.gui_input.connect(_on_panel_input)
	add_child(panel)
	hbox = UIKit.hbox(10)
	panel.add_child(hbox)
	var h := hbox
	portrait_spacer = Control.new()
	portrait_spacer.custom_minimum_size = Vector2(102, 0)
	h.add_child(portrait_spacer)
	# The bust breaks out of the top of the panel (drawn above it, positioned every frame).
	portrait_frame = PanelContainer.new()
	var pf := StyleBoxFlat.new()
	pf.bg_color = Color(0.17, 0.12, 0.2, 0.96)
	pf.border_color = Color(0.95, 0.72, 0.23, 0.85)
	pf.set_border_width_all(1)
	pf.set_corner_radius_all(6)
	pf.anti_aliasing = true
	pf.shadow_color = Color(0, 0, 0, 0.45)
	pf.shadow_size = 5
	var tframe := SpriteLib.ui2_half("portrait_frame")
	if tframe:
		# 104 u brass frame; the 96 u bust sits 4 u inside and the frame art draws over it
		var bg := StyleBoxFlat.new()
		bg.bg_color = Color(0.13, 0.09, 0.16, 0.96)
		bg.set_corner_radius_all(3)
		bg.content_margin_left = 4; bg.content_margin_top = 4; bg.content_margin_right = 4; bg.content_margin_bottom = 4
		portrait_frame.add_theme_stylebox_override("panel", bg)
		frame_over = TextureRect.new()
		frame_over.texture = tframe
		frame_over.mouse_filter = Control.MOUSE_FILTER_IGNORE
		frame_over.size = Vector2(104, 104)
	else:
		portrait_frame.add_theme_stylebox_override("panel", pf)
	portrait_frame.size = Vector2(104, 104) if tframe else Vector2(98, 98)
	portrait_frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(portrait_frame)
	portrait = TextureRect.new()
	portrait.custom_minimum_size = Vector2(96, 96)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait.pivot_offset = Vector2(48, 96)
	portrait_frame.add_child(portrait)
	if frame_over:
		add_child(frame_over)
	var v := UIKit.vbox(2)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	name_label = UIKit.label("", UIKit.MUSTARD)
	if UIKit.font_big:
		name_label.add_theme_font_override("font", UIKit.font_big)
		name_label.add_theme_font_size_override("font_size", 11)
	v.add_child(name_label)
	text_label = UIKit.label("", UIKit.CREAM, UIKit.base_size() + 1)
	text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_label.custom_minimum_size = Vector2(380, 40)      # beside the bust; the panel stays WIDTH wide and the text takes what is left
	text_label.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(text_label)
	choice_box = UIKit.vbox(2)
	v.add_child(choice_box)
	var foot := UIKit.hbox(8)
	v.add_child(foot)
	hint = UIKit.label("", UIKit.DIM, 0, HORIZONTAL_ALIGNMENT_RIGHT)
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot.add_child(hint)
	# SKIP sits in the top-right corner of the screen, well away from the text box, so a thumb tapping through a
	# conversation can't end it by accident (it used to sit in the box's footer, next to "Tap to continue").
	skip_btn = Button.new()
	skip_btn.text = "SKIP >>"
	skip_btn.focus_mode = Control.FOCUS_NONE
	skip_btn.pressed.connect(func():
		Audio.sfx("ui_cancel", -6.0, 0.0)
		_end())
	UIKit.place(skip_btn, Control.PRESET_TOP_RIGHT, -(SKIP_SIZE.x + SKIP_MARGIN.x), SKIP_MARGIN.y, SKIP_SIZE.x, SKIP_SIZE.y)
	add_child(skip_btn)
	gui_input.connect(_on_panel_input)

func play(new_lines: Array) -> void:
	lines = new_lines
	idx = 0
	play_t = 0.0
	skip_requested = false
	active = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP   # tap anywhere on the street to continue
	skip_btn.visible = true
	Audio.duck_music(true)
	_show_line()
	await finished

func ask(prompt_line: Array, options: Array) -> int:
	lines = [prompt_line]
	idx = 0
	active = true
	visible = true
	choosing = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	skip_btn.visible = false
	choice_result = -1
	_show_line()
	shown = full_text.length()
	text_label.visible_characters = -1
	ask_talk = clampf(full_text.length() / maxf(Settings.text_cps(), 1.0), 0.6, 2.0)
	for c in choice_box.get_children():
		c.queue_free()
	var btns: Array = []
	for i in options.size():
		var b := UIKit.button("> " + str(options[i]), func(): _choose(i), 440)
		choice_box.add_child(b)
		btns.append(b)
	hint.text = ""
	await get_tree().process_frame
	if not choosing:                 # answered within this one frame: the buttons are gone, and `finished` has been called
		return choice_result
	if not btns.is_empty():
		btns[0].grab_focus()
	await finished
	return choice_result

func _choose(i: int) -> void:
	choice_result = i
	choosing = false
	for c in choice_box.get_children():
		c.queue_free()
	_end()

func _show_line() -> void:
	if idx >= lines.size():
		_end()
		return
	var line: Array = lines[idx]
	speaker = line[0]
	var emo: String = line[1] if line.size() > 1 else "neutral"
	emotion = emo
	ask_talk = 0.0
	full_text = Story.format_text(line[2] if line.size() > 2 else "")
	var ch: Dictionary = Content.characters.get(speaker, {})
	name_label.text = ch.get("name", speaker.capitalize()) if speaker != "narrator" else ""
	if line.size() > 3 and line[3] is Dictionary and line[3].has("as"):
		name_label.text = str(line[3]["as"])      # nobody has introduced themselves yet
	var pid: String = ch.get("portrait", "")
	var pinfo := SpriteLib.portrait_info(pid) if pid != "" else {"texture": null}
	var ptex: Texture2D = pinfo.texture
	# The player speaks from the left, everyone else from the right (a simple shot/reverse-shot).
	portrait_left = speaker in ["nico", "narrator"]
	hbox.move_child(portrait_spacer, 0 if portrait_left else hbox.get_child_count() - 1)
	name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if portrait_left else HORIZONTAL_ALIGNMENT_RIGHT
	if ptex:
		var ps := float(pinfo.size)
		var at := AtlasTexture.new()
		at.atlas = ptex
		var e := int(EMOTIONS.get(emo, 0))
		if ptex.get_width() < (e + 1) * ps:
			e = int(EMOTIONS[PLAINER.get(emo, "neutral")])
		at.region = Rect2(e * ps, 0, ps, ps)
		portrait.texture = at
		portrait.flip_h = not portrait_left and not pid in FACE_ON
		portrait_frame.visible = true
		portrait_spacer.visible = true
		if line != (lines[idx - 1] if idx > 0 else []):
			portrait.scale = Vector2(1.0, 0.94)
			var tw := portrait.create_tween()
			tw.tween_property(portrait, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		portrait.texture = null
		portrait_frame.visible = false
		portrait_spacer.visible = false
	_place_portrait()
	text_label.text = full_text
	text_label.add_theme_color_override("font_color", UIKit.CREAM if speaker != "narrator" else Color(0.85, 0.85, 0.95))
	shown = 0.0
	full_t = 0.0
	text_label.visible_characters = 0
	advance_cd = 0.12
	line_shown.emit(_acting(line))
	match InputPrompts.kind:
		"touch": hint.text = "Tap to continue"
		"gamepad": hint.text = "(A) Next   (B) Skip"
		_: hint.text = "%s or [Enter] Next   [Esc] Skip" % InputPrompts.tag("punch")
	if not _timing().is_empty():
		hint.text = ""

## A line that turns by itself: {"hold": seconds after the last letter} or {"until": seconds since the box opened}. The
## fourth part of a line may also hold "act" (poses) or "as" (the name plate); those lines wait for the player as usual.
func _timing() -> Dictionary:
	if idx < lines.size() and lines[idx].size() > 3 and lines[idx][3] is Dictionary and (lines[idx][3].has("hold") or lines[idx][3].has("until")):
		return lines[idx][3]
	return {}

func _run_timing(delta: float) -> void:
	play_t += delta
	var t := _timing()
	if t.is_empty() or choosing:
		return
	if shown >= full_text.length():
		full_t += delta
	if (t.has("until") and play_t >= float(t.until)) or (t.has("hold") and shown >= full_text.length() and full_t >= float(t.hold)):
		shown = full_text.length()
		text_label.visible_characters = -1
		advance_cd = 0.0
		_advance()

## What people do during a line: the entry "act" in the fourth part of the line, {"act": {"tess": "laugh"}}.
static func _acting(line: Array) -> Dictionary:
	var extra: Variant = line[3] if line.size() > 3 else null
	return extra.get("act", {}) if extra is Dictionary else {}

## True while the current speaker is talking: their text is still being typed (or a question was just asked).
func is_talking() -> bool:
	return active and (ask_talk > 0.0 if choosing else shown < full_text.length())

## The bust stands on the speaker's side of the panel, from the first picture of a line on.
func _place_portrait() -> void:
	var fw := portrait_frame.size.x
	var px := panel.position.x + 8.0 if portrait_left else panel.position.x + panel.size.x - fw - 8.0
	portrait_frame.position = Vector2(px, panel.position.y + panel.size.y - fw - 8.0)
	if frame_over:
		frame_over.position = portrait_frame.position

func _process(delta: float) -> void:
	if not active:
		return
	ask_talk = maxf(0.0, ask_talk - delta)
	if portrait_frame.visible:
		_place_portrait()
	if frame_over:
		frame_over.visible = portrait_frame.visible
		# a gentle bob while the line types out
		talk_t += delta
		var typing := shown < full_text.length() and not choosing
		portrait.position.y = (sin(talk_t * 14.0) * 0.6 - 0.6) if typing else 0.0
	if advance_cd > 0.0:
		advance_cd -= delta
	if not choosing and shown < full_text.length():
		var before := int(shown)
		shown += Settings.text_cps() * delta
		text_label.visible_characters = int(shown)
		if int(shown) > before and int(shown) % 3 == 0:
			Audio.sfx("dialogue_blip", -16.0, 0.08)
		if shown >= full_text.length():
			text_label.visible_characters = -1
	if not get_tree().paused:
		_run_timing(delta)

func _unhandled_input(event: InputEvent) -> void:
	if not active or choosing:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		_end()
		return
	if event.is_action_pressed("ui_accept") or event.is_action_pressed("punch") or event.is_action_pressed("interact") or event.is_action_pressed("jump"):
		get_viewport().set_input_as_handled()
		_advance()

func _on_panel_input(event: InputEvent) -> void:
	if not active or choosing:
		return
	if (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT) or (event is InputEventScreenTouch and event.pressed):
		_advance()

func _advance() -> void:
	if advance_cd > 0.0:
		return
	if shown < full_text.length():
		shown = full_text.length()
		text_label.visible_characters = -1
		advance_cd = 0.08
		return
	idx += 1
	line_advanced.emit()
	_show_line()

## Shuts the box without an answer: the room it belonged to has gone (World._load_room).
func close() -> void:
	if choosing:
		_choose(-1)
	else:
		_end()

func _end() -> void:
	if not active:
		return
	active = false
	choosing = false
	speaker = ""
	emotion = "neutral"
	ask_talk = 0.0
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Audio.duck_music(false)
	finished.emit()
