class_name SettingsMenu
extends Menu
## Audio, accessibility, difficulty, display and touch options. Saved immediately.

func build() -> void:
	var v := make_sheet("SETTINGS")
	var S := Settings
	var sections: Array = [
		["Audio", [
			[SheetKit.slider("Master volume", S.master_volume, func(x): S.master_volume = x; S.save_settings()), "Overall volume."],
			[SheetKit.slider("Music", S.music_volume, func(x): S.music_volume = x; S.save_settings()), "Music volume."],
			[SheetKit.slider("Sound effects", S.sfx_volume, func(x): S.sfx_volume = x; S.save_settings()), "Hits, footsteps, menus."],
		]],
		["Gameplay", [
			[SheetKit.cycler("Difficulty", ["Normal", "Relaxed"], 0 if S.difficulty == "normal" else 1, func(i): S.difficulty = ["normal", "relaxed"][i]; S.save_settings()), "Relaxed: 40% less damage taken, fewer enemies attack at once, wider perfect-guard window. All content stays."],
			[SheetKit.cycler("Combat camera", ["Close", "Wide"], 0 if S.combat_camera == "close" else 1, func(i): S.combat_camera = "close" if i == 0 else "wide"; S.save_settings()), "Close moves the camera in a little during fights so fighters are larger. Wide keeps the whole street in view."],
			[SheetKit.cycler("Combat guides", ["On", "Off"], 0 if S.combat_guides else 1, func(i): S.combat_guides = i == 0; S.save_settings()), "A thin outline on Nico, rings under enemies standing in your lane, and a highlight on things you can pick up."],
			[SheetKit.cycler("Control hints", ["On", "Off"], 0 if S.show_hints else 1, func(i): S.show_hints = i == 0; S.save_settings()), "Short on-screen tips about controls."],
			[SheetKit.cycler("Text speed", ["Slow", "Normal", "Fast", "Instant"], S.text_speed, func(i): S.text_speed = i; S.save_settings()), "Dialogue typing speed."],
		]],
		["Comfort & text", [
			[SheetKit.cycler("Large text", ["Off", "On"], 1 if S.large_text else 0, func(i): S.large_text = i == 1; S.save_settings(); _apply_text()), "Larger text for menus, HUD and dialogue."],
			[SheetKit.cycler("Screen shake", ["Off", "Low", "Full"], [0.0, 0.5, 1.0].find(snappedf(S.screen_shake, 0.5)), func(i): S.screen_shake = [0.0, 0.5, 1.0][i]; S.save_settings()), "Camera shake on heavy hits."],
			[SheetKit.cycler("Hit flashes", ["Off", "Low", "Full"], [0.0, 0.5, 1.0].find(snappedf(S.flash, 0.5)), func(i): S.flash = [0.0, 0.5, 1.0][i]; S.save_settings()), "White flash on hit and red flash on enemy wind-ups. Wind-ups still show a softer tint at Off."],
			[SheetKit.cycler("Cinematic bars", ["On", "Off"], 0 if S.cinematic_bars else 1, func(i): S.cinematic_bars = i == 0; S.save_settings()), "Letterbox bars and a slight camera push during story scenes."],
		]],
		["Graphics", [
			[SheetKit.cycler("Effects", ["Full", "Reduced"], 0 if S.effects == "full" else 1, func(i): S.effects = ["full", "reduced"][i]; S.save_settings()), "Reduced: fewer particles, no cast shadows, reflections or ambient steam and sparks. Helps slower devices."],
			[SheetKit.cycler("Colour grade & bloom", ["On", "Off"], 0 if S.post_fx else 1, func(i): S.post_fx = i == 0; S.save_settings()), "A final film-like colour grade, vignette and a soft glow on bright lights. Turn off for more speed on slower devices. Applies on the next room."],
			[SheetKit.cycler("Show FPS", ["Off", "On"], 1 if S.show_fps else 0, func(i): S.show_fps = i == 1; S.save_settings()), "Frame rate and slowest recent frame in the corner. Handy when reporting how the game runs on your device."],
			_fullscreen_item(),
		]],
		["Touch & controller", [
			[SheetKit.cycler("Touch controls", ["Auto", "On", "Off"], ["auto", "on", "off"].find(S.touch_controls), func(i): S.touch_controls = ["auto", "on", "off"][i]; S.save_settings()), "Auto shows the on-screen pad when you touch the screen."],
			[SheetKit.cycler("Touch layout", ["Below the street", "Over the street"], 0 if S.touch_layout == "deck" else 1, func(i): S.touch_layout = "deck" if i == 0 else "overlay"; S.save_settings()), "Below the street gives the buttons their own strip at the bottom of the screen, so your thumbs never cover the fight (on phones the top of the sky is trimmed to make room). Over the street puts them on top of the action."],
			[SheetKit.cycler("Stick deadzone", ["10%", "15%", "20%", "25%", "30%", "40%", "50%"], maxi(0, [0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5].find(snappedf(S.deadzone, 0.05))), func(i): S.deadzone = [0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5][i]; S.apply_input_map(); S.save_settings()), "Raise this if your character drifts with a worn stick."],
		]],
		["Playtest", [
			[SheetKit.cycler("Playtest log", ["Off", "On"], 1 if S.playtest_log else 0, func(i): S.playtest_log = i == 1; S.save_settings()), "For playtests: notes when things first happen (first hit, tips, knockouts, purchases) in this save only. Nothing leaves the device. Read it under Pause > Help & tips > Playtest notes."],
		]],
	]
	var touch := InputPrompts.kind == "touch"
	for sec in sections:
		if v.get_child_count() > 0:
			v.add_child(UIKit.spacer(2))
		v.add_child(SheetKit.section(sec[0]))
		for it in sec[1]:
			var ctl: Control = it[0]
			var desc: String = it[1]
			var nm := str(ctl.text).get_slice(":", 0)
			var hint := ""
			if ctl.has_meta("v"):
				hint = "Tap the bar to set a level." if touch else "Left/right changes it in 10% steps."
			elif ctl.has_meta("idx"):
				hint = "Tap to change it." if touch else "Left/right or confirm changes it."
			ctl.focus_entered.connect(func(): side.show_item(nm.to_upper(), UIKit.MUSTARD, desc, "", [], hint))
			v.add_child(ctl)
			if first_focus == null:
				first_focus = ctl
	side.show_item("SETTINGS", UIKit.MUSTARD, "Changes are saved straight away. Pick a row to see what it does.", "", [], "")

func _fullscreen_item() -> Array:
	var S := Settings
	if not OS.has_feature("web"):
		return [SheetKit.cycler("Fullscreen", ["Off", "On"], 1 if S.fullscreen else 0, func(i): S.set_fullscreen(i == 1)), "Toggle fullscreen (F11 also works)."]
	return [SheetKit.action("Toggle fullscreen", func(): S.set_fullscreen(DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_FULLSCREEN)), "Browser fullscreen (itch.io's fullscreen button also works)."]

func _apply_text() -> void:
	get_tree().root.theme = UIKit.build_theme()
	UIKit.apply(self)
	var w = host
	if w and w.get("dialogue"):
		UIKit.apply(w.dialogue)
		UIKit.apply(w.hud)
	rebuild()
