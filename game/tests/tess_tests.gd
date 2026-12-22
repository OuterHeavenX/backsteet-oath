extends Node
## Tess Navarro's story (docs/TESS_STORY.md): every beat on the main path, the gates between them, the ending
## additions, and saves from before the story existed.
## Run: godot --headless --fixed-fps 60 res://tests/tess_tests.tscn

var w: Node
var fails := 0
var passes := 0
var god := true
var auto_dialogue := true

func check(c: bool, n: String) -> void:
	if c:
		passes += 1
	else:
		fails += 1
		print("FAIL: ", n)

func act(a: String, on: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = a
	ev.pressed = on
	ev.strength = 1.0 if on else 0.0
	Input.parse_input_event(ev)

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		if god and w and is_instance_valid(w) and w.room and w.room.player:
			w.room.player.hp = w.room.player.max_hp
			GameState.hp = GameState.max_hp()
		if auto_dialogue and w and is_instance_valid(w) and w.dialogue.active and not w.dialogue.choosing and i % 4 == 0:
			act("ui_accept", true)
			await get_tree().physics_frame
			act("ui_accept", false)

func until(cond: Callable, max_frames: int = 600) -> bool:
	var i := 0
	while i < max_frames:
		if cond.call():
			return true
		await frames(1)
		i += 1
	return cond.call()

func room() -> Room:
	return w.room

func start_world(setup: Callable) -> void:
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	for a in ["move_left", "move_right", "move_up", "move_down", "punch", "kick", "guard", "interact", "run", "jump"]:
		act(a, false)
	get_tree().paused = false
	GameState.reset_new_game()
	Story.busy = false
	setup.call()
	w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().create_timer(1.0).timeout
	await frames(10)

func at(id: String, spawn: String, flags: Array, stage: String, keys: Array = []) -> Callable:
	return func():
		for f in flags:
			GameState.set_flag(f)
			if f.begins_with("boss_"):
				GameState.bosses[f.substr(5)] = true
		for k in keys:
			GameState.give_key(k)
		GameState.stage = stage
		GameState.room = id
		GameState.spawn = spawn

func enemies() -> Array:
	var out: Array = []
	for a in room().actors:
		if a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY:
			out.append(a)
	return out

func allies(id: String) -> Array:
	var out: Array = []
	for a in room().actors:
		if a is Enemy and a.team == Actor.TEAM_PLAYER and a.enemy_id == id:
			out.append(a)
	return out

func kill_all() -> void:
	for e in enemies():
		if e.hp <= 0:
			continue      # already falling: hitting it again keeps it in the air and it never lands to be knocked out
		e.min_hp = 0
		e.hp = 0
		e.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1, false)

## Keeps knocking out whatever the room sends until cond() holds.
func fight_until(cond: Callable, max_frames: int = 3000) -> bool:
	var i := 0
	while i < max_frames and not cond.call():
		if not enemies().is_empty() and not room().cutscene:
			kill_all()
		await frames(5)
		i += 5
	if not cond.call():
		print("  fight_until timed out: busy=%s cutscene=%s dialogue=%s enemies=%d room=%s" % [Story.busy, room().cutscene, w.dialogue.active, enemies().size(), room().room_id])
	return cond.call()

func idle() -> bool:
	return not Story.busy and not w.dialogue.active

func gate_visible(layer: String) -> bool:
	for L in room().vis.layers:
		if str(L.get("name", "")) == layer:
			return (L.node as Node2D).visible
	return false

## Tess as she is painted behind the glass of her shop
func in_window() -> bool:
	for g in room().vis.gated:
		if str(g.gate.get("file", "")).ends_with("an_tess.webp"):
			return (g.node as CanvasItem).visible
	return false

func has_gate(layer: String) -> bool:
	for L in room().vis.layers:
		if str(L.get("name", "")) == layer:
			return true
	return false

func save_roundtrip() -> void:
	var text := JSON.stringify(SaveService.build_payload())
	var d: Dictionary = JSON.parse_string(text)
	GameState.from_dict(d.data)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Audio.unlocked = true
	Settings.show_hints = true
	Settings.difficulty = "normal"
	test_data()
	await test_reunion()
	await test_reunion_late()
	await test_list()
	await test_neon()
	await test_tube()
	await test_garage()
	await test_roof()
	await test_kowal()
	await test_raid()
	test_ending_lines()
	await test_epilogue()
	await test_old_saves()
	print("TESS TESTS: %d passed, %d failed" % [passes, fails])
	get_tree().quit(fails)

# ---------------------------------------------------------------- data
func test_data() -> void:
	var order: Array = Content.story.order
	check(order.find("tess_list") == order.find("chain_dogs") + 1 and order.find("market") == order.find("tess_list") + 1,
		"tess_list sits between chain_dogs and market")
	check(order.find("tess_roof") == order.find("return_home") + 1 and order.find("underline") == order.find("tess_roof") + 1,
		"tess_roof sits between return_home and underline")
	check(order.find("tess_raid") == order.find("underline") + 1 and order.find("floodgate") == order.find("tess_raid") + 1,
		"tess_raid sits between underline and floodgate")
	for st in ["tess_list", "tess_roof", "tess_raid"]:
		check(str(Content.story.get("objectives", {}).get(st, "")) != "", "objective text for " + st)
	# a goal does not outlive its moment
	GameState.reset_new_game()
	GameState.stage = "tess_raid"
	GameState.room = "fr_bridge"
	check("Take the bus" in Story.objective_text(), "the raid, far away: take the bus")
	GameState.room = "oq_kettle"
	check(Story.objective_text() == "Get into Rosie's Records!", "the raid, on Kettle Street: Rosie's door (%s)" % Story.objective_text())
	GameState.room = "int_records"
	check("Mott" in Story.objective_text() and "Mott" in Story.objective_detail(), "the raid, inside: Mott (%s)" % Story.objective_text())
	GameState.stage = "floodgate"
	check(not "bus" in Story.objective_text(), "a save without Tess's raid keeps the short goal")
	GameState.set_flag("tess_raid_done")
	check("The bus stops outside the Lucky Spoon" in Story.objective_text(), "after the raid the goal names the bus")
	GameState.set_flag("alliance_seen")
	check(Story.objective_text() == "Hold the bridge with Jett's crew.", "they have met: now it is about the bridge (%s)" % Story.objective_text())
	GameState.reset_new_game()
	for id in ["tess_reunion_pre", "tess_reunion", "tess_reunion_late", "duke_list", "tess_list", "tess_radio_1", "tess_radio_2",
			"tess_neon_pre", "tess_neon", "tess_tube_found", "tess_tube_found_plain", "tess_go", "tess_roof_shop",
			"tess_roof_shop_plain", "tess_roof", "tess_radio_3", "kowal_deed", "tess_mayday", "tess_raid_pre", "tess_raid_after",
			"alliance_tess", "ending_card_tess", "ending_diner_tess", "tess_epilogue"]:
		check(not Content.lines(id).is_empty(), "dialogue " + id)
		for l in Content.lines(id):
			var sp := str(l[0])
			check(sp == "narrator" or Content.characters.has(sp), "speaker %s in %s is a character" % [sp, id])
	check(Content.lines("tess_raid_street").is_empty(), "the draft raid line is gone")
	check(not Content.lines("tess_roof").any(func(l): return "week she died" in str(l[2])), "the date on the deed is first read in Kowal's vault")
	check("Rosie's Records" in str(Content.lines("gus_rescue")[3][2]) and str(Content.lines("gus_rescue_plain")[3][2]) == "Greyline?" \
		and Content.lines("gus_rescue").size() == Content.lines("gus_rescue_plain").size(), "Nico knows Greyline from Tess, or asks who that is")
	for k in ["window_list", "transmitter_tube", "rosie_deed", "rosie_mixtape"]:
		check(Content.items.has(k), "item " + k)
	check(Content.items.rosie_mixtape.kind == "gear", "Rosie's Mixtape is gear")
	check(Content.enemies.bosses.has("tess") and Content.enemies.bosses.tess.get("ally_only", false), "Tess fights as an ally only")
	check(Content.room("int_records").get("safe", false) and Content.room("oq_roof").get("safe", false), "Rosie's and the roof are safe rooms")

# ---------------------------------------------------------------- Act I: the reunion
func test_reunion() -> void:
	await start_world(at("oq_kettle", "door:diner", ["intro_seen", "intro_done", "tutor_v2"], "find_mara"))
	check(has_gate("rosie_open") and not gate_visible("rosie_open"), "Rosie's shutters are down before Nico meets Tess")
	check(not GameState.check(str(Content.room("oq_kettle").doors[1].get("requires", ""))), "Rosie's door is locked before the reunion")
	room().player.position = Vector2(960, 290)
	check(await until(func(): return enemies().size() >= 2, 400), "two Chain Dogs at Rosie's window")
	check(await fight_until(func(): return GameState.has_flag("tess_met")), "the reunion plays once the Dogs are down")
	check(room().find_npc("tess") != null and not in_window(), "she stands in the street, so nobody stands in her window")
	await until(idle, 2400)
	check(in_window(), "back inside, she is in the window again")
	check(GameState.has_flag("tess_met") and "tess" in GameState.notes, "tess_met and her journal note")
	check(gate_visible("rosie_open"), "the shutter is up on screen as soon as Tess comes out")
	check(room().find_npc("tess") == null, "Tess goes back inside")
	check(GameState.stage == "find_mara", "the reunion does not move the main objective")
	check(GameState.check("tess_met"), "Rosie's door opens")
	save_roundtrip()
	check(GameState.has_flag("tess_met"), "tess_met survives a save")

func test_reunion_late() -> void:
	# a save past Duke that never met her: the quiet version, no fight
	await start_world(at("oq_kettle", "door:diner", ["intro_seen", "intro_done", "met_mara", "boss_duke"], "market"))
	room().player.position = Vector2(960, 290)
	check(await until(func(): return Story.busy, 200), "the late reunion starts on Kettle Street")
	check(enemies().is_empty(), "no Chain Dogs after Duke")
	await until(idle, 2400)
	check(GameState.has_flag("tess_met") and gate_visible("rosie_open"), "late reunion: met, shop open")
	check(in_window(), "late reunion: she is back at work behind the glass")

# ---------------------------------------------------------------- the list
func test_list() -> void:
	await start_world(at("int_records", "south", ["intro_seen", "intro_done", "met_mara", "tess_met", "boss_duke"], "tess_list", ["window_list"]))
	check(await until(func(): return Story.busy, 200), "the list scene starts on entering Rosie's")
	await until(idle, 3000)
	check(GameState.stage == "market" and GameState.has_flag("tess_list_done"), "showing Tess the list moves on to the market")
	check("tess_deed_claim" in GameState.notes, "journal: the deed claim")
	check(room().find_npc("tess") != null, "Tess stays behind the counter")
	check(not GameState.check(str(Content.room("int_records").doors[0].get("requires", ""))), "the stairs stay closed for now")

# ---------------------------------------------------------------- Act II: the Neon Mile
func test_neon() -> void:
	var flags := ["intro_seen", "intro_done", "met_mara", "tess_met", "tess_list_done", "boss_duke", "met_jett", "boss_pikes",
		"act1_done", "act2_started", "act2_card_seen", "rescued_gus", "boss_otto"]
	await start_world(at("nm_marquee", "west", flags, "neon"))
	for wid in ["n1", "n2", "n3"]:
		room().waves_done[wid] = true
	room().player.position = Vector2(780, 290)
	check(await until(func(): return not allies("tess").is_empty(), 400), "Tess fights alongside Nico on the Marquee Strip")
	check(await until(func(): return enemies().size() >= 3, 200), "three Neon Saints")
	var t: Enemy = allies("tess")[0] if not allies("tess").is_empty() else null
	check(t != null and t.max_hp >= 9999 and t.team == Actor.TEAM_PLAYER, "ally Tess cannot fall and is on Nico's side")
	check(await fight_until(func(): return GameState.has_flag("tess_neon_done")), "the argument plays after the fight")
	await until(idle, 2400)
	check(allies("tess").is_empty(), "the fighting Tess is gone after the scene")
	check(GameState.stage == "neon", "the Neon Mile objective is unchanged")

func test_tube() -> void:
	var flags := ["intro_seen", "intro_done", "met_mara", "boss_duke", "met_jett", "boss_pikes", "act1_done", "act2_started",
		"rescued_gus", "boss_otto"]
	await start_world(at("int_arcade", "south", flags + ["tess_met", "tess_neon_done"], "neon"))
	await until(func(): return GameState.stage == "rooftops" and idle(), 3000)
	check(GameState.has_key("transmitter_tube"), "the back room has Tess's tube")
	await start_world(at("int_arcade", "south", flags, "neon"))
	await until(func(): return GameState.stage == "rooftops" and idle(), 3000)
	check(not GameState.has_key("transmitter_tube"), "no tube for a save that never met Tess")

# ---------------------------------------------------------------- Act III: the roof
func _garage_flags() -> Array:
	return ["intro_seen", "intro_done", "met_mara", "boss_duke", "met_jett", "boss_pikes", "act1_done", "act2_started", "rescued_gus",
		"boss_otto", "arcade_backroom", "boss_jett", "setback_seen", "setback_fought"]

func test_garage() -> void:
	await start_world(at("int_garage", "south", _garage_flags() + ["tess_met", "tess_list_done", "tess_neon_done"], "return_home", ["transmitter_tube"]))
	await until(func(): return GameState.has_flag("act3_started") and idle(), 4000)
	check(GameState.stage == "tess_roof", "with the tube, Mara sends Nico next door")
	await start_world(at("int_garage", "south", _garage_flags(), "return_home"))
	await until(func(): return GameState.has_flag("act3_started") and idle(), 4000)
	check(GameState.stage == "underline", "without Tess, the garage goes straight to the Underline as before")

func test_roof() -> void:
	var flags := _garage_flags() + ["act3_started", "tess_met", "tess_list_done", "tess_neon_done"]
	await start_world(at("int_records", "south", flags, "tess_roof", ["transmitter_tube"]))
	check(await until(func(): return room().room_id == "oq_roof", 3000), "the scene moves up to the roof")
	await until(func(): return GameState.stage == "underline" and idle(), 4000)
	check(GameState.has_flag("tess_roof_done") and "rosie_mixtape" in GameState.gear, "the truth told, the mixtape given")
	check(not GameState.has_key("transmitter_tube"), "the tube is in the transmitter now")
	check("tess_truth" in GameState.notes, "journal: the truth")
	check(not room().cutscene and room().find_npc("tess") != null, "control returns on the roof with Tess there")
	check(GameState.room == "oq_roof", "a save made now loads on the roof")
	check(GameState.check(str(Content.room("int_records").doors[0].get("requires", ""))), "the stairs are open from now on")
	save_roundtrip()
	check("rosie_mixtape" in GameState.gear and GameState.stage == "underline", "the roof survives a save")
	# the roof's south exit goes back down to the shop
	check(Content.room("oq_roof").exits.south.to == "int_records", "the roof leads back down to Rosie's")
	# she broadcasts from up there: nobody behind the counter, a card on it, and she is where the card says
	w._load_room("int_records", "south")
	await frames(20)
	check(room().find_npc("tess") == null and _upstairs_card(), "her counter is empty and a card says where she is")
	w._load_room("oq_roof", "south")
	await frames(20)
	check(room().find_npc("tess") != null, "and there she is")
	GameState.stage = "tess_raid"
	w._load_room("oq_roof", "south")
	await frames(20)
	check(room().find_npc("tess") == null, "until the Gray Jackets come")

func _upstairs_card() -> bool:
	return room().world_node.get_children().any(func(c): return c.get_script() != null and c.get_script() == load(Story.KETTLE_THINGS).Upstairs)

func test_kowal() -> void:
	var flags := _garage_flags() + ["act3_started", "ul_entered", "ul_mid_seen", "kowal_intro_seen"]
	await start_world(at("ul_vault", "west", flags + ["tess_met", "tess_roof_done"], "underline"))
	Story.boss_defeated(room(), {"id": "kowal"}, [])
	await until(func(): return GameState.has_flag("boss_kowal") and idle(), 4000)
	check(GameState.stage == "tess_raid" and GameState.has_key("rosie_deed"), "after Kowal: the deed, the mayday, home to Tess")
	await start_world(at("ul_vault", "west", flags + ["tess_met"], "underline"))
	Story.boss_defeated(room(), {"id": "kowal"}, [])
	await until(func(): return GameState.has_flag("boss_kowal") and idle(), 4000)
	check(GameState.stage == "floodgate" and not GameState.has_key("rosie_deed"), "a save that met Tess late keeps the old road to the bridge")

func test_raid() -> void:
	var flags := _garage_flags() + ["act3_started", "tess_met", "tess_list_done", "tess_neon_done", "tess_roof_done", "boss_kowal"]
	# Kettle Street is crawling with Gray Jackets
	await start_world(at("oq_kettle", "door:diner", flags, "tess_raid", ["rosie_deed"]))
	var waves := []
	for wv in room().enc.get("waves", []):
		if GameState.check(str(wv.get("requires", ""))):
			waves.append(wv.id)
	check("tr1" in waves and "tr2" in waves, "two locked Gray Jacket waves on Kettle Street during the raid")
	# the booth
	await start_world(at("int_records", "south", flags, "tess_raid", ["rosie_deed"]))
	check(Story.can_retry_here(room()), "a knockout during the raid can retry in Rosie's")
	check(await until(func(): return room().boss_active and not room().boss_actors.is_empty(), 1200), "Sgt. Mott's boss bar")
	var mott: Enemy = room().boss_actors[0] if not room().boss_actors.is_empty() else null
	check(mott != null and mott.enemy_id == "sergeant" and mott.max_hp >= 500, "Mott, tougher than in the garage")
	check(room().find_npc("tess") != null, "Tess is in her booth")
	await fight_until(func(): return GameState.has_flag("tess_raid_done"), 4000)
	await until(idle, 3000)
	check(GameState.stage == "floodgate" and GameState.has_flag("tess_raid_done"), "the raid ends with the rally on the air")
	check(not GameState.has_key("rosie_deed") and "tess_deed" in GameState.notes, "Tess has the deed now")
	check(not room().boss_active, "the boss bar is cleared")
	check(not Story.can_retry_here(room()), "Rosie's is a safe room again")

# ---------------------------------------------------------------- the ending
func _line_index(lines: Array, speaker: String, text: String) -> int:
	for i in lines.size():
		if str(lines[i][0]) == speaker and (text == "" or text in str(lines[i][2])):
			return i
	return -1

func test_ending_lines() -> void:
	GameState.reset_new_game()
	var plain_cards: Array = Story.ending_card_lines()
	var plain_diner: Array = Story.ending_diner_lines()
	check(_line_index(plain_cards, "tess", "") < 0 and _line_index(plain_diner, "tess", "") < 0, "no Tess in the ending without her story")
	GameState.set_flag("tess_met")
	check(_line_index(Story.ending_diner_lines(), "tess", "") < 0, "meeting her is not enough for the diner line")
	GameState.set_flag("tess_raid_done")
	var cards: Array = Story.ending_card_lines()
	var mara := _line_index(cards, "mara", "")
	check(mara >= 0 and str(cards[mara + 1][0]) == "tess", "Tess's card follows Mara's")
	var diner: Array = Story.ending_diner_lines()
	var nico := _line_index(diner, "nico", "keep an eye on you two")
	check(nico >= 0 and str(diner[nico + 1][0]) == "tess" and "you three" in str(diner[nico + 1][2]), "'you three' follows Nico's line")
	check(diner.size() == plain_diner.size() + Content.lines("ending_diner_tess").size(), "only Tess's lines are added")

func test_epilogue() -> void:
	var flags := _garage_flags() + ["act3_started", "tess_met", "tess_roof_done", "tess_raid_done", "boss_kowal", "alliance",
		"boss_sabine", "found_eli", "boss_rook", "game_complete"]
	await start_world(at("int_diner", "south", flags, "epilogue"))
	var done := [false]
	var run := func():
		await Story._tess_epilogue()
		done[0] = true
	run.call()
	check(await until(func(): return room().room_id == "oq_kettle", 600), "the epilogue is on Kettle Street")
	check(await until(func(): return room().find_npc("tess") != null, 200), "Tess at the bus stop")
	check(await until(func(): return done[0], 3600), "the 6:15 scene plays through")
	check(room().world_node.get_children().any(func(c): return c.get("stop_x") != null and c.position.x < Story.TESS_BUS_BENCH.x), "a bus came, and went without her")
	check(room().cutscene, "the street stays a cutscene for the run summary")
	check(enemies().is_empty(), "nobody fights at the bus stop")

# ---------------------------------------------------------------- older saves
func test_old_saves() -> void:
	for name in ["save_market", "save_neon", "save_underline", "save_final"]:
		var f := FileAccess.open("res://tests/fixtures/saves_1_3/%s.json" % name, FileAccess.READ)
		var d: Dictionary = JSON.parse_string(f.get_as_text())
		GameState.reset_new_game()
		GameState.from_dict(d.data)
		check(not GameState.has_flag("tess_met"), "%s: an old save has not met Tess" % name)
		check(Content.story.order.has(GameState.stage), "%s: its stage is still in the story" % name)
		check(Story.ending_card_lines().size() == Content.lines("ending_cards").size(), "%s: the ending is unchanged" % name)
	# an old save mid-Act III can still meet her on Kettle Street, and keeps the old road to the bridge
	await start_world(func():
		var f := FileAccess.open("res://tests/fixtures/saves_1_3/save_underline.json", FileAccess.READ)
		var d: Dictionary = JSON.parse_string(f.get_as_text())
		GameState.from_dict(d.data)
		GameState.room = "oq_kettle"
		GameState.spawn = "door:diner")
	room().player.position = Vector2(960, 290)
	await until(func(): return GameState.has_flag("tess_met") and idle(), 2400)
	check(GameState.has_flag("tess_met") and GameState.stage == "underline", "an old Act III save meets Tess without losing its place")
