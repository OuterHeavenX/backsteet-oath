class_name SettingsMenu
extends Menu
## Audio, accessibility, difficulty, display and touch options. Saved immediately.

var info: Label

func build() -> void:
	var c := make_frame("SETTINGS", Vector2(380, 0))
	var sc := ScrollContainer.new()
	sc.custom_minimum_size = Vector2(360, 230)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	c.add_child(sc)
	var v := UIKit.vbox(2)
	sc.add_child(v)
	var S := Settings
	var items: Array = []
	items.append([Widgets.slider("Master volume", S.master_volume, func(x): S.master_volume = x; S.save_settings(), 340), "Overall volume."])
	items.append([Widgets.slider("Music", S.music_volume, func(x): S.music_volume = x; S.save_settings(), 340), "Music volume."])
	items.append([Widgets.slider("Sound effects", S.sfx_volume, func(x): S.sfx_volume = x; S.save_settings(), 340), "Hits, footsteps, menus."])
	items.append([Widgets.cycler("Difficulty", ["Normal", "Relaxed"], 0 if S.difficulty == "normal" else 1, func(i): S.difficulty = ["normal", "relaxed"][i]; S.save_settings(), 340), "Relaxed: 40% less damage taken, fewer enemies attack at once, wider perfect-guard window. All content stays."])
	items.append([Widgets.cycler("Screen shake", ["Off", "Low", "Full"], [0.0, 0.5, 1.0].find(snappedf(S.screen_shake, 0.5)), func(i): S.screen_shake = [0.0, 0.5, 1.0][i]; S.save_settings(), 340), "Camera shake on heavy hits."])
	items.append([Widgets.cycler("Hit flashes", ["Off", "Low", "Full"], [0.0, 0.5, 1.0].find(snappedf(S.flash, 0.5)), func(i): S.flash = [0.0, 0.5, 1.0][i]; S.save_settings(), 340), "White flash on hit and red flash on enemy wind-ups. Wind-ups still show a softer tint at Off."])
	items.append([Widgets.cycler("Effects", ["Full", "Reduced"], 0 if S.effects == "full" else 1, func(i): S.effects = ["full", "reduced"][i]; S.save_settings(), 340), "Reduced: fewer particles, no cast shadows, reflections or ambient steam and sparks. Helps slower devices."])
	items.append([Widgets.cycler("Colour grade & bloom", ["On", "Off"], 0 if S.post_fx else 1, func(i): S.post_fx = i == 0; S.save_settings(), 340), "A final film-like colour grade, vignette and a soft glow on bright lights. Turn off for more speed on slower devices. Applies on the next room."])
	items.append([Widgets.cycler("Cinematic bars", ["On", "Off"], 0 if S.cinematic_bars else 1, func(i): S.cinematic_bars = i == 0; S.save_settings(), 340), "Letterbox bars and a slight camera push during story scenes."])
	items.append([Widgets.cycler("Combat camera", ["Close", "Wide"], 0 if S.combat_camera == "close" else 1, func(i): S.combat_camera = "close" if i == 0 else "wide"; S.save_settings(), 340), "Close moves the camera in a little during fights so fighters are larger. Wide keeps the whole street in view."])
	items.append([Widgets.cycler("Combat guides", ["On", "Off"], 0 if S.combat_guides else 1, func(i): S.combat_guides = i == 0; S.save_settings(), 340), "A thin outline on Nico, rings under enemies standing in your lane, and a highlight on things you can pick up."])
	items.append([Widgets.cycler("Playtest log", ["Off", "On"], 1 if S.playtest_log else 0, func(i): S.playtest_log = i == 1; S.save_settings(), 340), "For playtests: notes when things first happen (first hit, tips, knockouts, purchases) in this save only. Nothing leaves the device. Read it under Pause > Help & tips > Playtest notes."])
	items.append([Widgets.cycler("Show FPS", ["Off", "On"], 1 if S.show_fps else 0, func(i): S.show_fps = i == 1; S.save_settings(), 340), "Frame rate and slowest recent frame in the corner. Handy when reporting how the game runs on your device."])
	items.append([Widgets.cycler("Text speed", ["Slow", "Normal", "Fast", "Instant"], S.text_speed, func(i): S.text_speed = i; S.save_settings(), 340), "Dialogue typing speed."])
	items.append([Widgets.cycler("Large text", ["Off", "On"], 1 if S.large_text else 0, func(i): S.large_text = i == 1; S.save_settings(); _apply_text(), 340), "Larger text for menus, HUD and dialogue."])
	items.append([Widgets.cycler("Control hints", ["On", "Off"], 0 if S.show_hints else 1, func(i): S.show_hints = i == 0; S.save_settings(), 340), "Short on-screen tips about controls."])
	items.append([Widgets.cycler("Touch controls", ["Auto", "On", "Off"], ["auto", "on", "off"].find(S.touch_controls), func(i): S.touch_controls = ["auto", "on", "off"][i]; S.save_settings(), 340), "Auto shows the on-screen pad when you touch the screen."])
	items.append([Widgets.cycler("Touch layout", ["Below the street", "Over the street"], 0 if S.touch_layout == "deck" else 1, func(i): S.touch_layout = "deck" if i == 0 else "overlay"; S.save_settings(), 340), "Below the street gives the buttons their own strip at the bottom of the screen, so your thumbs never cover the fight (on phones the top of the sky is trimmed to make room). Over the street puts them on top of the action."])
	items.append([Widgets.cycler("Stick deadzone", ["10%", "15%", "20%", "25%", "30%", "40%", "50%"], maxi(0, [0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5].find(snappedf(S.deadzone, 0.05))), func(i): S.deadzone = [0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5][i]; S.apply_input_map(); S.save_settings(), 340), "Raise this if your character drifts with a worn stick."])
	if not OS.has_feature("web"):
		items.append([Widgets.cycler("Fullscreen", ["Off", "On"], 1 if S.fullscreen else 0, func(i): S.set_fullscreen(i == 1), 340), "Toggle fullscreen (F11 also works)."])
	else:
		items.append([UIKit.button("Toggle fullscreen", func(): S.set_fullscreen(DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_FULLSCREEN), 340), "Browser fullscreen (itch.io's fullscreen button also works)."])
	for it in items:
		var ctl: Control = it[0]
		var desc: String = it[1]
		ctl.focus_entered.connect(func(): info.text = desc)
		v.add_child(ctl)
	info = UIKit.wrap_label("", 360, UIKit.DIM)
	c.add_child(info)
	var back := UIKit.button("Back", close, 120)
	c.add_child(back)
	first_focus = items[0][0]

func _apply_text() -> void:
	get_tree().root.theme = UIKit.build_theme()
	UIKit.apply(self)
	var w = host
	if w and w.get("dialogue"):
		UIKit.apply(w.dialogue)
		UIKit.apply(w.hud)
	rebuild()
