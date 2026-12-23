extends "res://tests/act4_base.gd"
## Act IV: every new place can be entered and left again, and every kind of finished 1.7.2 save finds the way into the act.

const PARTS := ["places", "old_saves", "rook_leads_on", "ending_again", "quiet_evenings", "helpers"]
const FIXTURES := "res://tests/fixtures/saves_1_7_2/save_%s.json"

func _places() -> void:
	for id in Content.rooms:
		var rd: Dictionary = Content.room(id)
		if rd.district not in ["boardwalk", "uptown"] and id not in ["int_taffy", "int_kitchen"]:
			continue
		var spawns: Array = rd.get("spawns", {}).keys()
		await start(id, str(spawns[0]) if not spawns.is_empty() else "west", "epilogue")
		check(room() != null and room().room_id == id, "places: %s loads" % id)
		check(nico() != null and room().clamp_ground(nico().position).distance_to(nico().position) < 1.0, "places: %s puts Nico on the ground" % id)
		await frames(20)
		var ways: Array = []
		for k in ["exits", "doors"]:
			var v: Variant = rd.get(k, [])
			ways.append_array(v.values() if v is Dictionary else v)
		check(not ways.is_empty(), "places: %s has a way out" % id)
		for ex in ways:
			check(Content.rooms.has(str(ex.to)), "places: %s leads to %s" % [id, ex.to])

func _old_saves() -> void:
	for f in ["final", "rook", "warehouse", "tess_raid", "tess_roof", "return_home", "rooftops", "underline", "floodgate", "dockgate"]:
		var p := FIXTURES % f
		if not FileAccess.file_exists(p):
			check(false, "old_saves: %s is missing" % f)
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(p))
		var before := str(d.data.story.stage)
		GameState.reset_new_game()
		GameState.from_dict(d.data)
		if before == "epilogue":
			check(GameState.stage == "a4_west" and GameState.has_flag("act3_done"), "old_saves: %s stands at the start of Act IV (%s)" % [f, GameState.stage])
			check(GameState.has_flag("game_complete"), "old_saves: %s may still start New Game+" % f)
		else:
			check(GameState.stage == before, "old_saves: %s is where it was (%s)" % [f, GameState.stage])
		if w and is_instance_valid(w):
			w.queue_free()
			await get_tree().process_frame
			await get_tree().process_frame
		Story.busy = false
		await _world()
		check(room() != null and nico() != null, "old_saves: %s is playable" % f)
		if before == "epilogue":
			check(GameState.has_flag("a4_west_seen"), "old_saves: %s has seen the card ACT IV" % f)

func _rook_leads_on() -> void:
	await start("rw_floor", "x:560", "rook", ["-boss_rook", "-act3_done"])
	GameState.set_flag("boss_rook", false)
	Story._rook_ending(room())
	await until(func(): return GameState.stage == "a4_west" and room() != null and room().room_id == "int_diner" and GameState.has_flag("a4_west_seen"), 6000)
	await quiet_moment()
	check(GameState.stage == "a4_west", "rook: his defeat leads to Act IV (%s)" % GameState.stage)
	check(room().room_id == "int_diner", "rook: Nico is in the diner (%s)" % room().room_id)
	check(not GameState.has_flag("game_complete"), "rook: the game is not over")
	check(GameState.has_flag("act3_done") and GameState.has_key("ledger"), "rook: Act III is closed, the ledger is his")

## The browser is closed while they sit in the diner, and again at the bus stop: the pictures come back, Rook does not.
func _ending_again() -> void:
	for at in ["int_diner", "oq_kettle"]:
		await start("rw_floor", "x:560", "rook", ["-boss_rook", "-act3_done", "tess_raid_done", "tess_met"])
		GameState.set_flag("boss_rook", false)
		Story._rook_ending(room())
		await until(func(): return room() != null and room().room_id == at and w.dialogue.is_talking(), 6000)
		check(room() != null and room().room_id == at, "again: the story has come to %s" % at)
		var kept := SaveService._read_valid(SaveService.current_slot)
		check(str(kept.get("data", {}).get("story", {}).get("stage", "")) == "rook", "again: it was saved on the way")
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
		Story.busy = false
		GameState.reset_new_game()
		check(SaveService.load_game(SaveService.current_slot), "again: the save can be read")
		check(GameState.check("boss:rook") and GameState.has_flag("act3_done"), "again: Rook stays beaten")
		await _world()
		await until(func(): return w.dialogue.is_talking(), 600)
		check(room().room_id == "int_diner" and room().cutscene and w.dialogue.is_talking(), "again: they sit in the diner and talk (%s)" % room().room_id)
		check(room().find_npc("price") == null and room().enemies_alive() == 0, "again: nobody else is there")
		await until(func(): return GameState.stage == "a4_west" and room() != null and room().room_id == "int_diner" and GameState.has_flag("a4_west_seen"), 6000)
		await quiet_moment()
		check(GameState.stage == "a4_west" and not room().cutscene, "again: and the evening goes on to Act IV (%s)" % GameState.stage)

func _quiet_evenings() -> void:
	for s in ["a4_tell", "a4_date", "a4_sunrise"]:
		GameState.reset_new_game()
		GameState.stage = s
		check(GameState.quiet_streets(), "quiet: no patrol during %s" % s)

## What part.gd offers to all scenes.
func _helpers() -> void:
	await start("bw_steps", "x:700", "a4_pier", ["a4_view_seen"])
	Story.busy = true
	var p: Act4Part = Act4.parts["west"]
	var t: NPC = p.bat(room())
	await frames(30)
	check(t != null and t.mode == "batter" and room().batter == t and t.held == "bat", "helpers: Tess fights along")
	p.bat(room(), false)
	check(room().batter == null and t.held == "", "helpers: and stops")
	p.open(room(), 900.0, 1.0)
	check(room().cutscene, "helpers: a scene begins")
	p.stamps("OPEN", 1.0)
	var got := {}
	var run := func(): got["room"] = await p.go("bw_midway", "east")
	run.call()
	await until(func(): return got.has("room"), 900)
	check(got.get("room") != null and room().room_id == "bw_midway", "helpers: the scene goes on in the next room")
	await p.dark(false, 0.1)
	p.close(room())
	check(not room().cutscene and not Story.busy, "helpers: and ends there")
