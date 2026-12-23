extends Node
## Visual check: renders key moments to PNG (run with a display, e.g. xvfb-run). In a browser: tools/webtest/scene_test.js.
var out := ""

## What to photograph comes from the environment. A page has none and brings its own.
static func env(key: String) -> String:
	if not OS.has_feature("web"):
		return OS.get_environment(key)
	return str(JavaScriptBridge.eval("(window.__shot || {})['%s'] || ''" % key, true))

func _ready() -> void:
	out = env("SHOTS_DIR")
	if out == "":
		out = "user://shots"
	DirAccess.make_dir_recursive_absolute(out)
	Audio.unlocked = true
	Settings.slow_told = true      # photographs are taken on slow machines
	fast = env("SHOT_FAST") != ""
	RenderingServer.render_loop_enabled = not fast
	if env("SHOT_EFFECTS") != "":
		Settings.effects = env("SHOT_EFFECTS")
	if env("SHOT_LARGE") != "":
		Settings.large_text = true
	if env("SHOT_TOUCH") != "":
		Settings.touch_controls = "on"
		if env("SHOT_TOUCH_LAYOUT") != "":
			Settings.touch_layout = env("SHOT_TOUCH_LAYOUT")
		InputPrompts.kind = "touch"
	if env("SHOT_LARGE") != "":
		Settings.large_text = true
		UIKit.build_theme()
	var room_id := env("SHOT_ROOM")
	GameState.reset_new_game()
	if room_id != "":
		for f in env("SHOT_FLAGS").split(",", false):
			GameState.set_flag(f)
		var st := env("SHOT_STAGE")
		if st != "":
			GameState.stage = st
		# SHOT_QUESTS=mural,radio:active,paint2:active:1:400  -> side jobs to start in a given state (default: done), at this step, with
		# this much of Kiki's wall painted (per mille)
		for q in env("SHOT_QUESTS").split(",", false):
			var qp := q.split(":")
			GameState.quests[qp[0]] = {"state": qp[1] if qp.size() > 1 else "done", "step": int(qp[2]) if qp.size() > 2 else 0,
					"data": {"paint": int(qp[3])} if qp.size() > 3 else {}}
		if env("SHOT_AFTER") != "":             # what he has done after hours, as JSON: {"lamps": {"nc_oq1": 1}, "tickets": 40}
			GameState.after = JSON.parse_string(env("SHOT_AFTER"))
		GameState.room = room_id
		GameState.spawn = env("SHOT_SPAWN") if env("SHOT_SPAWN") != "" else "west"
	if env("SHOT_NG") != "":
		GameState.ng_cycle = int(env("SHOT_NG"))
		GameState.new_game_plus = true
	var w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().create_timer(1.2).timeout
	await _shot("a_start")
	var steps := env("SHOT_STEPS").split(";", false)
	var i := 0
	for s in steps:
		var parts := s.split(":")
		match parts[0]:
			"wait": await get_tree().create_timer(float(parts[1])).timeout
			"part":
				# part:<name>:<method>  calls a method of a part of Act IV or of After, with the room if it takes one (part:dawn:_ending)
				var one: Act4Part = Act4.parts[parts[1]] if Act4.parts.has(parts[1]) else After.parts[parts[1]]
				if one.get_method_argument_count(parts[2]) > 0:
					one.call(parts[2], w.room)
				else:
					one.call(parts[2])
			"until", "do":
				# until:<box|ask|live|flag name>:<at most so many seconds>: waits for a moment of a scene (live = it lets him move)
				if parts[0] == "until" and parts.size() == 3 and parts[1].is_valid_identifier():
					var most := Time.get_ticks_msec() + int(float(parts[2]) * (12000.0 if OS.has_feature("web") else 1000.0))      # a page drawn by software is slow
					while Time.get_ticks_msec() < most:
						if (w.dialogue.active and (parts[1] == "box" or (parts[1] == "ask" and w.dialogue.choosing))) or GameState.has_flag(parts[1]) \
								or (parts[1] == "live" and Story.busy and w.room and not w.room.cutscene):
							break
						await get_tree().process_frame
					continue
				# until:<expression> waits until it holds (20 s at most), do:<expression> runs it once; both know room, player and boss
				var ex := Expression.new()
				ex.parse(s.substr(parts[0].length() + 1), ["room", "player", "boss"])
				for k in (1200 if parts[0] == "until" else 1):
					var them: Array = w.room.boss_actors
					if ex.execute([w.room, w.room.player, them[0] if not them.is_empty() else null], null, false):
						break
					await get_tree().physics_frame
			"press":
				_act(parts[1], true)
				await get_tree().create_timer(float(parts[2]) if parts.size() > 2 else 0.05).timeout
				_act(parts[1], false)
			"hold": _act(parts[1], true)
			"release": _act(parts[1], false)
			"shot":
				await _shot(parts[1])
			"quiet":            # quiet: no tutorial boxes; quiet:all: no words and bars over the picture either
				Settings.show_hints = false
				if parts.size() > 1:
					w.hud.visible = false
			"cash": GameState.cash = int(parts[1])
			"hat":                                # hat:<id>: Nico puts it on (hat: = takes it off)
				GameState.after["wear"] = {"nico": parts[1]}
				GameState.after["prizes"] = {parts[1]: 1}
				w.room.dress_player()
			"shopask":
				# shopask:<upgrade|food|respec|skill>:<id>:<row text prefix>: select a row and press it, as a tap would
				var sm := w.top_menu() as ShopMenu
				if sm:
					for b in sm._all_buttons(sm):
						if b is Button and str(b.text).begins_with(parts[3]):
							b.grab_focus()
							break
					sm.lock_until = 0
					match parts[1]:
						"upgrade": sm._buy_upgrade(parts[2])
						"food": sm._buy_food(parts[2])
						"respec": sm._respec()
						"skill": sm._buy_skill(parts[2], "")
			"spawn":
				var r = w.room
				r.spawn_enemy(parts[1], r.player.position + Vector2(float(parts[2]), float(parts[3])))
			"room":
				w._load_room(parts[1], parts[2] if parts.size() > 2 else "west")
				await get_tree().create_timer(0.8).timeout
			"boss":
				var r2 = w.room
				var b = r2.spawn_enemy(parts[1], r2.player.position + Vector2(float(parts[2]), 0), {})
				r2.boss_actors = [b]
				r2.boss_active = true
				w.boss_bar([b])
				Audio.play_music("boss")
			"xp":
				GameState.add_xp(int(parts[1]))
				GameState.add_cash(int(parts[2]) if parts.size() > 2 else 0)
				w.room.player.refresh_stats()
				w.hud.levelup.visible = false
			"weapon":
				w.room.player.equip_weapon(parts[1])
			"hp":
				# set current HP (for shop / status previews at less than full health)
				GameState.hp = clampi(int(parts[1]), 1, GameState.max_hp())
				w.room.player.hp = GameState.hp
			"learn":
				GameState.learn(parts[1])
			"points":
				GameState.points = int(parts[1])
			"bag":
				for id in parts[1].split(",", false):
					GameState.add_to_bag(id)
			"key":
				for id in parts[1].split(",", false):
					GameState.give_key(id)
			"gear":
				for id in parts[1].split(",", false):
					GameState.give_gear(id)
			"mastery":
				# mastery:short:3  -> set a weapon family's mastery level (0-7) for screenshots
				var msteps: Array = [0] + GameState.MASTERY_STEPS
				GameState.mastery[parts[1]] = msteps[clampi(int(parts[2]), 0, msteps.size() - 1)]
			"life":
				# test harness: rebuild the room's background life from a fixture JSON (tests/fixtures/life/)
				var lm = JSON.parse_string(FileAccess.get_file_as_string(parts[1] if parts[1].begins_with("res://") else "res://tests/fixtures/life/" + parts[1]))
				var v = w.room.vis
				if v.life:
					v.life.queue_free()
				v.life = RoomLife.new()
				w.room.add_child(v.life)
				v.life.build(v, lm, v.bg_root_ref, v.fg_root_ref)
			"dark":                              # dark:<name>: every lamp of the room whose name begins like this goes out and stays out
				for P in w.room.vis.life.patches:
					if str(P.name).begins_with(parts[1]):
						P.merge({"pattern": "blink", "period": 4.0, "duty": 0.0}, true)
			"bosshp":
				for b in w.room.boss_actors:
					if is_instance_valid(b):
						b.hp = int(b.max_hp * float(parts[1]))
			"tp":
				w.room.player.position = Vector2(float(parts[1]), float(parts[2]))
			"attack":
				# force the n-th enemy to start an attack now (for capturing tells): attack:<index>:<attack id>
				var foes: Array = []
				for a in w.room.actors:
					if a is Enemy and not a.dead:
						foes.append(a)
				if int(parts[1]) < foes.size():
					var foe: Enemy = foes[int(parts[1])]
					foe.facing = 1 if w.room.player.position.x > foe.position.x else -1
					foe.set_state("idle")
					foe._launch_attack(parts[2])
			"foe":
				# foe:<index>:<x>:<y>[:<health>]  puts the n-th enemy (as in "attack") somewhere, with so much health left
				var them: Array = w.room.actors.filter(func(a): return a is Enemy and not a.dead)
				if int(parts[1]) < them.size():
					them[int(parts[1])].position = Vector2(float(parts[2]), float(parts[3]))
					if parts.size() > 4:
						them[int(parts[1])].hp = int(parts[4])
			"freeze":
				for a in w.room.actors:
					if a is Enemy:
						a.hold = parts.size() < 2 or parts[1] != "off"
			"flag":
				GameState.set_flag(parts[1])
			"refresh":
				# refresh[:secs]  show what the story changed in the picture of this room (after flag / quest steps)
				w.room.vis.refresh_state(float(parts[1]) if parts.size() > 1 else 0.9)
			"quest":
				# quest:<id>[:<state>[:<step>]]  set a side job's state mid-run (default: done)
				GameState.quests[parts[1]] = {"state": parts[2] if parts.size() > 2 else "done", "step": int(parts[3]) if parts.size() > 3 else 0, "data": {}}
			"story":
				# story:<method>  call a Story method that takes the current room (e.g. story:_seat_ending_guests)
				Story.call(parts[1], w.room)
			"story0":
				# story0:<method>  start a Story scene that takes no arguments (e.g. story0:_tess_epilogue)
				Story.call(parts[1])
			"npc":
				# npc:<id>:<x>:<y>  somebody who only stands there
				w.room.spawn_npc(parts[1], parts[1], Vector2(float(parts[2]), float(parts[3])), {"mode": "idle", "talk": false})
			"thing":
				# thing:<script in act4>:<Class or ->:<x>:<y>[:<prop>=<value>,..]  one thing of a scene, without the scene, in the light the scenes give it
				var made = load("res://scripts/act4/%s.gd" % parts[1])
				var put: Node2D = made.new() if parts[2] == "-" else made.get_script_constant_map()[parts[2]].new()
				for kv in (parts[5].split(",", false) if parts.size() > 5 else []):
					put.set(kv.get_slice("=", 0), str_to_var(kv.get_slice("=", 1)))
				put.position = Vector2(float(parts[3]), float(parts[4]))
				put.modulate = w.room.light_at(put.position)
				w.room.world_node.add_child(put)
			"act":
				# act:<who>:<pose>[:<look>]  a pose for a scene (Room.act); look: 1, -1, "nico", "-nico"
				w.room.act(parts[1], parts[2], (int(parts[3]) if parts[3].is_valid_int() else parts[3]) if parts.size() > 3 else 0)
			"pair":
				# pair:<a>:<b>:<pose>[:<x>:<y>]  two people as one picture; "pair" alone brings them back
				if parts.size() > 3:
					w.room.pair_start(parts[1], parts[2], parts[3], Vector2(float(parts[4]), float(parts[5])) if parts.size() > 5 else Vector2.INF)
				else:
					w.room.pair_end()
			"together":
				# together:<a>:<b>:<x>:<y>[:<speed>]  two people walk hand in hand (Room.walk_together); the steps go on meanwhile
				w.room.walk_together(parts[1], parts[2], Vector2(float(parts[3]), float(parts[4])), float(parts[5]) if parts.size() > 5 else 45.0)
			"line":
				# line:<n>  waits for the next conversation if none is open and goes on to its line n (from 0); line:end closes it
				var limit := Time.get_ticks_msec() + 15000
				while not w.dialogue.active and Time.get_ticks_msec() < limit:
					await get_tree().process_frame
				while w.dialogue.active and parts[1] != "end" and w.dialogue.idx < int(parts[1]):
					w.dialogue.shown = w.dialogue.full_text.length()
					w.dialogue.advance_cd = 0.0
					w.dialogue._advance()
					await get_tree().physics_frame
				if parts[1] == "end":
					w.dialogue._end()
			"talk":
				# talk:<npc id>  start a conversation with an NPC in the room (as if the player walked up and pressed Action)
				var who = w.room.find_npc(parts[1])
				if who != null:
					w.room.player.position = who.position + Vector2(-26, 2)
					w.room.talk_to(who)
			"wavedone":
				w.room.waves_done[parts[1]] = true
			"killboss":
				for b in w.room.boss_actors.duplicate():
					if is_instance_valid(b):
						b.hp = 1
						b.take_damage_and_react(w.room.player, {"knockdown": true, "kb": 120, "launch": 140, "power": 99}, 99.0, 1, false)
			"killall":
				for a in w.room.actors.duplicate():
					if a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY:
						a.hp = 0
						a.take_damage_and_react(w.room.hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1, false)
			"dlg":
				# advance dialogue for N seconds
				var t_end := Time.get_ticks_msec() + int(float(parts[1]) * 1000.0)
				while Time.get_ticks_msec() < t_end:
					if w.dialogue.active:
						_act("ui_accept", true)
						await get_tree().create_timer(0.05).timeout
						_act("ui_accept", false)
					await get_tree().create_timer(0.12).timeout
			"menu":
				match parts[1]:
					"pause": w.open_pause()
					"status": w.push_menu(StatusMenu.new())
					"status_tab":
						var sm := StatusMenu.new()
						sm.tab = int(parts[2])
						w.push_menu(sm)
					"shop": w.open_shop(parts[2])
					"journal": w.push_menu(JournalMenu.new())
					"builds": w.push_menu(BuildGuideMenu.new())
					"manual": ManualPreviewMenu.ask(w, parts[2], parts[3] if parts.size() > 3 else "")
					"map": w.push_menu(MapMenu.new())
					"settings": w.push_menu(SettingsMenu.new())
					"help": w.push_menu(HelpMenu.new())
					"tips": w.push_menu(TipsMenu.new())
					"controls": w.push_menu(ControlsMenu.new())
					"playtest": w.push_menu(PlaytestMenu.new())
					"slots":
						var sl := SlotMenu.new()
						sl.mode = parts[2]
						w.push_menu(sl)
					"bus":
						var bm := MapMenu.new()
						bm.bus_mode = true
						w.push_menu(bm)
					"confirm": ConfirmMenu.ask(w, "Quit to the title screen? Progress since your last autosave (last room entered) will be kept; anything after it is lost.")
					"defeat":
						var dm := DefeatMenu.new()
						dm.loss = 24
						dm.retry_enabled = true
						w.push_menu(dm)
					"summary": w.push_menu(RunSummaryMenu.new())
					"close": w.close_all_menus()
		i += 1
	await _shot("z_end")
	get_tree().quit()

func _act(a: String, on: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = a
	ev.pressed = on
	ev.strength = 1.0 if on else 0.0
	Input.parse_input_event(ev)

## SHOT_FAST=1 (tools/shots.sh then runs the game at a fixed step): only the photographs are drawn, the waits between them pass as fast as the machine
## can count. Good for long rounds through many rooms; leave it off where the drawing itself is under test.
var fast := false
var drawn_at := 0
func _shot(name: String) -> void:
	if fast:
		await get_tree().process_frame
		RenderingServer.force_draw(true, (Engine.get_process_frames() - drawn_at) / 60.0)
		drawn_at = Engine.get_process_frames()
	else:
		await RenderingServer.frame_post_draw
	if OS.has_feature("web"):      # the test photographs the page
		print("shot ", name)
		while str(JavaScriptBridge.eval("window.__shot_taken || ''", true)) != name:
			await get_tree().process_frame
		return
	var img := get_viewport().get_texture().get_image()
	img.save_png(out + "/" + name + ".png")
	print("shot ", name)
