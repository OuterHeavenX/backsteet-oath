class_name ControlsMenu
extends Menu
## Shows the actual current bindings and lets players rebind keyboard keys / pad buttons.

var waiting_action := ""
var waiting_slot := 0
var waiting_pad := false
var info: Label
var listen_cd := 0

func build() -> void:
	var v := make_sheet("CONTROLS", 0.0, 680.0, 470.0)
	if InputPrompts.kind == "touch" or Settings.touch_controls == "on":
		v.add_child(SheetKit.section("Touch"))
		v.add_child(SheetKit.panel_box(SheetKit.wrap("Left pad: move along the street and its depth; slide past the pad's ring (or double-tap) to run. PUNCH, KICK, JUMP and ACTION sit on the right, GUARD (hold) next to the pad. ACTION does what its label says: TALK, ENTER, PICK UP, LIFT, GRAB a dizzy foe, THROW. Tap the street or the text box to continue a conversation; SKIP (top right corner) ends it. BAG opens Status & Bag, PAUSE opens the menu. Settings > Touch layout puts the controls below the street or over it.", 9.5, UIKit.CREAM)))
		v.add_child(UIKit.spacer(2))
	v.add_child(SheetKit.section("Keyboard & controller"))
	v.add_child(SheetKit.wrap("Select a binding and press the new key or controller button. Esc/B cancels. Movement: WASD or arrow keys, or left stick / D-pad.", 9.5, UIKit.DIM))
	var cols := [SheetKit.fs(120), SheetKit.fs(82), SheetKit.fs(82), SheetKit.fs(100)]
	var hdr := UIKit.hbox(6)
	var names := ["Action", "Key 1", "Key 2", "Pad"]
	for i in 4:
		var l := SheetKit.caps(names[i], 7.5, UIKit.DIM)
		l.custom_minimum_size = Vector2(cols[i], 0)
		if i > 0:
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		hdr.add_child(l)
	v.add_child(hdr)
	var first: Control = null
	for a in Settings.GAME_ACTIONS:
		var h := UIKit.hbox(6)
		var l := SheetKit.label(Settings.ACTION_LABELS[a], 10.0, UIKit.CREAM)
		l.custom_minimum_size = Vector2(cols[0], 0)
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(l)
		var keys := Settings.key_names(a)
		for slot in 2:
			var kt := keys[slot] if slot < keys.size() else "-"
			var b := SheetKit.button(kt, func(): _listen(a, slot, false), cols[1 + slot])
			h.add_child(b)
			if first == null:
				first = b
		var pads: Array = Settings.pad_buttons(a)
		var pt := InputPrompts.PAD_NAMES.get(int(pads[0]), "Btn %d" % int(pads[0])) if pads.size() > 0 else "-"
		if a.begins_with("move_"):
			pt += " / L-Stick"
		elif a == "guard":
			pt += " / LT"
		elif a == "run":
			pt += " / RT"
		h.add_child(SheetKit.button(pt, func(): _listen(a, 0, true), cols[3]))
		v.add_child(h)
	var foot := UIKit.hbox(8)
	content.add_child(foot)
	foot.add_child(SheetKit.button("Reset to defaults", _reset, 150))
	info = SheetKit.wrap("", 10.0, UIKit.MUSTARD)
	info.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	foot.add_child(info)
	first_focus = first

func _listen(a: String, slot: int, pad: bool) -> void:
	waiting_action = a
	waiting_slot = slot
	waiting_pad = pad
	listen_cd = 8
	back_allowed = false
	info.text = "Press a %s for %s..." % ["controller button" if pad else "key", Settings.ACTION_LABELS[a]]

func _process(_d: float) -> void:
	if listen_cd > 0:
		listen_cd -= 1

func _input(event: InputEvent) -> void:
	if waiting_action == "" or listen_cd > 0 or not is_top():
		return
	if not event.is_pressed() or event.is_echo():
		return
	if (event is InputEventKey and event.physical_keycode == KEY_ESCAPE) or (event is InputEventJoypadButton and event.button_index == JOY_BUTTON_B and not waiting_pad):
		_cancel_listen("Cancelled.")
		get_viewport().set_input_as_handled()
		return
	if waiting_pad and event is InputEventJoypadButton:
		Settings.rebind(waiting_action, event)
		get_viewport().set_input_as_handled()
		_done()
	elif not waiting_pad and event is InputEventKey:
		if event.physical_keycode in [KEY_ESCAPE, KEY_F11]:
			return
		Settings.rebind(waiting_action, event, waiting_slot)
		get_viewport().set_input_as_handled()
		_done()

func _cancel_listen(msg: String) -> void:
	waiting_action = ""
	back_allowed = true
	info.text = msg

func _done() -> void:
	waiting_action = ""
	Audio.sfx("ui_confirm", -6.0, 0.0)
	await get_tree().process_frame
	back_allowed = true
	rebuild()

func _reset() -> void:
	var yes: bool = await ConfirmMenu.ask(host, "Reset all bindings to defaults?")
	if yes:
		Settings.reset_bindings()
		rebuild()
