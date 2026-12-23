extends "res://tests/act4_base.gd"
## Act IV from the fence to the big ticket: Seagate Steps, the beach under the boards, the Midway.

const PARTS := ["first_sight", "catchup", "steps_fight", "lady", "tide", "under", "late", "late_truth", "ladder_man", "midway", "gate",
	"double_play", "porch", "beside", "defeat", "closed_game", "through", "through_cold", "skipped", "lost", "other_side", "crowded"]
## A save that missed the roof, and one that never met Tess before the fence.
const NO_ROOF := ["-tess_roof_done", "-tess_truth_told"]
const NO_ROOF_NO_RAID := ["-tess_roof_done", "-tess_truth_told", "-tess_raid_done"]
const NEVER_MET := ["-tess_roof_done", "-tess_truth_told", "-tess_raid_done", "-met_jett"]
const FEW_KEYS := ["satchel", "manifest", "window_list"]

var said: Array = []           # every bubble that has been shown: its words
var told: Array = []           # every box: [name plate, words]

func _physics_process(_d: float) -> void:
	if w == null or not is_instance_valid(w) or room() == null:
		return
	for b in room().bubbles:
		if is_instance_valid(b) and not b.has_meta("noted"):
			b.set_meta("noted", true)
			said.append(b._label.text.replace("\n", " "))      # long ones are broken into rows
	if w.dialogue.active:
		var row := [w.dialogue.name_label.text, w.dialogue.full_text]
		if told.is_empty() or told[-1] != row:
			told.append(row)

func _words(id: String) -> Array:
	return Content.bubbles[id].map(func(r): return Story.format_text(str(r[1])))

func _heard(id: String) -> bool:
	return _words(id).all(func(t): return said.has(t))

func _missing(id: String) -> String:
	return str(_words(id).filter(func(t): return not said.has(t)))

func _tess() -> NPC:
	return npc("tess")

func _begin(id: String, spawn: String, flags: Array = [], opts: Dictionary = {}) -> void:
	await start(id, spawn, "a4_pier", flags, opts)
	for row in [["a4_lady_seen", "bw_steps", "s1"], ["a4_late_seen", "bw_under", "u1"], ["a4_ladder_seen", "bw_under", "u2"], ["a4_ladder_done", "bw_midway", "m1"]]:
		if has_flag(row[0]):              # whoever has come that far has won these fights
			GameState.wave_cleared(row[1], row[2])
			if id == row[1]:
				room().waves_done[row[2]] = true
	said.clear()
	told.clear()

## Nobody is left in a pose, in the dark or without control when a scene has ended.
func _all_free(what: String) -> void:
	check(not Story.busy and not room().cutscene and nico().control_enabled, what + ": control is back")
	check(room().cam_focus < 0.0 and room().cam_zoom == 0.0, what + ": the camera is free")
	check(nico().scripted_anim == "", what + ": Nico is out of his pose (%s)" % nico().scripted_anim)
	check(not room().exits_locked, what + ": the ways are open")

const VIEWED := ["a4_view_seen"]
const LADY := ["a4_view_seen", "a4_lady_seen"]
const LATE := ["a4_view_seen", "a4_lady_seen", "a4_late_seen"]
const LADDER := ["a4_view_seen", "a4_lady_seen", "a4_late_seen", "a4_ladder_seen"]
const GATE := ["a4_view_seen", "a4_lady_seen", "a4_late_seen", "a4_ladder_seen", "a4_ladder_done", "bw_gate_open"]

# ---------------------------------------------------------------- Seagate Steps
func _first_sight() -> void:
	for raid in [true, false]:
		await _begin("bw_steps", "east", [] if raid else ["-tess_raid_done"])
		await frames(60)
		check(Audio.current_music() == "", "first sight: only surf at first")
		check(_tess() != null and _tess().rest_pose == "lean", "first sight: Tess leans against the shelter")
		await walk(1178)
		check(await until(func(): return Story.busy, 60), "first sight: the scene starts at x 1180")
		check(has_flag("a4_view_seen"), "first sight: its flag is set before the first box")
		var least := [9999.0]
		await until(func():
			least[0] = minf(least[0], room().cam_x)
			return not Story.busy, 2400)
		check(least[0] < 500.0, "first sight: the camera has been out at sea (%.0f)" % least[0])
		check(told.size() == (5 if raid else 6), "first sight: %d boxes" % told.size())
		_all_free("first sight")
		check(nico().position.distance_to(Vector2(1100, 266)) < 20.0, "first sight: Nico stands where the houses end")
		await frames(60)
		check(Audio.current_music() == "boardwalk", "first sight: then there is music")
		check(await until(func(): return _heard("a4_view_go"), 500), "first sight: what she says as she goes")
		check(await until(func(): return _tess().position.distance_to(Vector2(90, 240)) < 4.0, 900), "first sight: she goes to the gate")
		await frames(20)
		check(_tess().talkable, "first sight: she can be spoken to there")
		told.clear()
		await talk("tess")
		await quiet_moment()
		check(told.size() == 1 and "stair to the beach" in str(told[0][1]), "first sight: she knows the way %s" % str(told))
	# whoever stands still hears the music after eight seconds
	await _begin("bw_steps", "east")
	await frames(400)
	check(Audio.current_music() == "", "first sight: no music for eight seconds")
	await frames(120)
	check(Audio.current_music() == "boardwalk", "first sight: music after eight seconds")

func has_flag(f: String) -> bool:
	return GameState.has_flag(f)

func _catchup() -> void:
	for flags in [NO_ROOF, NO_ROOF_NO_RAID]:
		await _begin("bw_steps", "east", flags, {"keys": FEW_KEYS})
		await frames(30)
		check(_tess() != null and _tess().facing == -1, "catchup: her back is turned to him")
		await walk(1178)
		check(await until(func(): return Story.busy, 60), "catchup: the scene starts")
		await until(func(): return not Story.busy, 3000)
		check(has_flag("a4_view_seen"), "catchup: seen")
		check(told.size() == (7 if flags == NO_ROOF else 9), "catchup: %d boxes" % told.size())
		check(told.any(func(r): return "vault" in str(r[1])) == (flags == NO_ROOF_NO_RAID), "catchup: the deed in the vault only for who does not know it")
		_all_free("catchup")
		await frames(200)
		check(npc("tess") != null and npc("tess").position.x < 1000.0, "catchup: she is on her way")

func _steps_fight() -> void:
	for relaxed in [false, true]:
		await _begin("bw_steps", "x:960", VIEWED, {"relaxed": relaxed, "ng": 1 if relaxed else 0})
		await frames(300)
		await walk(896)
		check(await until(func(): return room().active_waves.has("s1"), 120), "s1: starts at x 900")
		check(room().exits_locked, "s1: the ways are locked")
		var quiet := [true]
		check(await until(func():
			if said.is_empty() and enemies().any(func(e): return e.state == "attack"):
				quiet[0] = false
			return said.has(_words("a4_s1")[0]), 420), "s1: the barker speaks")
		check(quiet[0], "s1: nobody strikes before that")
		var near: Array = enemies().filter(func(e): return absf(e.position.x - nico().position.x) < 125.0)
		check(not near.is_empty(), "s1: he has come up to Nico")
		await frames(20)
		check(enemies().all(func(e): return not e.hold and e.seek_spot == Vector2.INF), "s1: then they are free to fight")
		check(await until(func(): return _heard("a4_s1"), 900), "s1: all that is said")
		var e: Enemy = enemies()[0]
		e.take_bow()
		await frames(3)
		check(await clear_wave("s1"), "s1: down")
		check(not room().exits_locked, "s1: open again")
		check(await until(func(): return _heard("a4_s1_end"), 400), "s1: the voices behind the gate")
	# who strikes first does not have to listen
	await _begin("bw_steps", "x:960", VIEWED)
	await frames(300)
	await walk(896)
	await until(func(): return enemies().size() > 0, 200)
	enemies()[0].receive_hit(nico(), {"power": 0.0, "kb": 10, "hitstun": 5}, 3.0, 1)
	await frames(6)
	check(enemies().all(func(e): return not e.hold), "s1: a blow starts it at once")
	await clear_wave("s1")

func _lady() -> void:
	await _begin("bw_steps", "x:960", VIEWED)
	await frames(300)
	await walk(890)
	await clear_wave("s1")
	await frames(4)
	check(npc("georgina") != null and npc("tuck") != null, "lady: she stands there after the fight %s" % str([room().waves_done, has_flag("a4_lady_seen"), GameState.stage, room().npcs.size()]))
	check(npc("tuck") != null and npc("tuck").anim == "idle", "lady: and the man with the umbrella has one (%s)" % (npc("tuck").anim if npc("tuck") else ""))
	await put(900.0, 290.0)
	await until(func(): return _heard("a4_s1_end"), 500)
	check(not has_flag("a4_lady_seen"), "lady: she waits for him")
	await walk(856)
	check(await until(func(): return Story.busy, 700), "lady: the scene starts")
	var looks := {}
	await until(func():
		if w.dialogue.active and npc("georgina"):
			looks[str(w.dialogue.lines[w.dialogue.idx][2])] = npc("georgina").facing
		return not Story.busy, 2400)
	check(told.size() == 6, "lady: six boxes (%d)" % told.size())
	for l in Content.lines("a4_lady"):
		check(looks.get(str(l[2]), 0) == (1 if "doing its job" in str(l[2]) else -1), "lady: she has the poster and him before her, but for one word to her man (%s %s)" % [looks.get(str(l[2]), 0), l[2]])
	check(nico().position.x < 740.0, "lady: he stands on that side (%d)" % nico().position.x)
	check(told.all(func(r): return r[0] in ["The lady", "The man with the umbrella", "Nico Vale", "Nico"]), "lady: nobody says who she is %s" % str(told.map(func(r): return r[0])))
	_all_free("lady")
	check(await until(func(): return npc("georgina") == null and npc("tuck") == null, 900), "lady: they are gone")
	# the fight has carried him past her; and the same again for a game that was closed before she spoke
	await _begin("bw_steps", "x:960", VIEWED)
	await frames(300)
	await walk(890)
	await put(420.0, 300.0)
	await clear_wave("s1")
	check(await until(func(): return Story.busy, 900), "lady: also when he is west of her")
	await quiet_moment(2400)
	check(nico().position.distance_to(Vector2(716, 284)) < 12.0, "lady: he stops on that side")
	GameState.set_flag("a4_lady_seen", false)
	w.autosave()
	await close_and_load()
	check(npc("georgina") != null, "lady: she stands there again after loading")

# ---------------------------------------------------------------- Under the Boards
func _tide() -> void:
	for relaxed in [false, true]:
		await _begin("bw_under", "x:1300", LADY, {"relaxed": relaxed})
		await put(1300, 330)
		var e := dummy(1200, 325)
		var dry := dummy(1100, 260)
		var t: Node2D = Act4.parts["steps"].tide
		check(t != null, "tide: there is one")
		check(await until(func(): return not room().lane_hazards.is_empty(), 700), "tide: the foam line")
		check(has_flag("a4_tide_told"), "tide: it is explained the first time")
		var h: LaneHazard = room().lane_hazards[0]
		check(h.warn == (95 if relaxed else 70), "tide: warning of %d ticks" % h.warn)
		var x0 := nico().position.x
		var e0 := e.position.x
		var hp := nico().hp
		god = false
		await until(func(): return room().lane_hazards.is_empty(), 300)
		await frames(3)
		check(absf(nico().position.x - x0 - 90.0) < 14.0, "tide: carries Nico %.0f u" % (nico().position.x - x0))
		check(absf(e.position.x - e0 - 90.0) < 20.0, "tide: and the others %.0f u" % (e.position.x - e0))
		check(absf(dry.position.x - 1100.0) < 14.0, "tide: the upper half stays dry (%.0f)" % dry.position.x)
		check(nico().hp == hp, "tide: nobody is hurt")
		god = true
		check(await until(func(): return t.t < 0, 200), "tide: the water runs off again")
		check(await until(func(): return not room().lane_hazards.is_empty(), 560), "tide: and comes back")

func _under() -> void:
	await _begin("bw_under", "east", LADY)
	await frames(200)
	await walk(1046)
	check(await until(func(): return room().active_waves.has("u1"), 100), "u1: starts at x 1050")
	check(room().exits_locked, "u1: locked")
	var early := [false]
	await until(func():
		if not _heard("a4_u1") and enemies().size() > 0 and said.is_empty():
			early[0] = true
		return room().dropping > 0, 400)
	check(said.has(_words("a4_u1")[0]) and not early[0], "u1: first the voices, then the shadows")
	check(await until(func(): return enemies().size() >= 2, 300), "u1: then the men")
	check(await clear_wave("u1"), "u1: down")
	check(_heard("a4_u1"), "u1: both voices")

func _late() -> void:
	await _begin("bw_under", "x:860", LADY)
	GameState.wave_cleared("bw_under", "u1")
	room().waves_done["u1"] = true
	await frames(20)
	check(_tess() != null and _tess().rest_pose == "lean_on" and _tess().position.distance_to(Vector2(664, 244)) < 2.0, "late: Tess leans there already")
	await walk(756)
	check(await until(func(): return Story.busy, 60), "late: the scene starts at x 760")
	var seen := {}
	await until(func():
		seen[_tess().scripted_anim] = true
		seen["n:" + nico().scripted_anim] = true
		seen["zoom"] = maxf(float(seen.get("zoom", 1.0)), room().camera.zoom.x)
		return not Story.busy, 3600)
	check(told.size() == 8, "late: eight boxes (%d)" % told.size())
	check(seen.has("lean_on") and seen.has("offer") and seen.has("n:point_up"), "late: the acting %s" % str(seen.keys()))
	check(float(seen.zoom) > 1.2, "late: close to them")
	_all_free("late")
	check(_tess().mode == "batter" and room().batter == _tess() and _tess().held == "bat", "late: she takes the bat")
	check(await until(func(): return _heard("a4_late_go"), 400), "late: which way it is")

func _late_truth() -> void:
	await _begin("bw_under", "x:860", LADY + NO_ROOF, {"keys": FEW_KEYS})
	GameState.gear.erase("rosie_mixtape")
	GameState.wave_cleared("bw_under", "u1")
	room().waves_done["u1"] = true
	await frames(20)
	check(_tess().rest_pose == "offer", "truth: her hand is on the word")
	await walk(756)
	await until(func(): return Story.busy, 60)
	check(has_flag("a4_late_seen") and has_flag("tess_truth_told") and GameState.check("gear:rosie_mixtape"), "truth: flags and tape before the first box")
	check(Audio.current_music() == "", "truth: no music at all")
	var seen := {}
	var wave := [false]
	await until(func():
		seen[_tess().scripted_anim] = true
		seen["n:" + nico().scripted_anim] = true
		wave[0] = wave[0] or Act4.parts["steps"].tide.t > 60
		return not Story.busy, 4200)
	check(told.size() == 10, "truth: ten boxes (%d)" % told.size())
	check(seen.has("laugh") and seen.has("hold_hand") and seen.has("n:hold_hand") and seen.has("n:shy"), "truth: the acting %s" % str(seen.keys()))
	check(wave[0], "truth: a wave comes in and goes out")
	_all_free("truth")
	check(await until(func(): return _heard("a4_late_tape"), 700), "truth: the tape")
	check(Audio.current_music() == "boardwalk", "truth: the music is back")
	check(await until(func(): return _tess().mode == "batter", 200), "truth: she takes the bat")
	check(await until(func(): return _heard("a4_late_go"), 300), "truth: which way it is")
	# he runs on while she is still talking: the fight at the ladder finds her with the bat, and nothing is lost
	await _begin("bw_under", "x:860", LADY + NO_ROOF, {"keys": FEW_KEYS})
	room().waves_done["u1"] = true
	await walk(756)
	await until(func(): return Story.busy, 60)
	await until(func(): return not Story.busy, 4200)
	await walk(470, 600, true)
	check(await until(func(): return room().active_waves.has("u2"), 60), "truth: u2 starts")
	check(await until(func(): return _tess().mode == "batter", 60), "truth: she has the bat at once")
	check(await until(func(): return _heard("a4_late_tape") and _heard("a4_u2"), 1500), "truth: everything is said one after the other; missing %s %s" % [_missing("a4_late_tape"), _missing("a4_u2")])

func _ladder_man() -> void:
	await _begin("bw_under", "x:560", LATE)
	await frames(300)
	await walk(476)
	check(await until(func(): return room().active_waves.has("u2"), 60), "u2: starts at x 480")
	await frames(10)
	var ed: Enemy = Act4.parts["steps"].figure(room(), "strands_heavy")
	check(ed != null and ed.named == "Little Ed" and ed.position.distance_to(Vector2(170, 236)) < 10.0, "u2: Little Ed holds the ladder")
	check(ed.hold, "u2: he does not move")
	check(await until(func(): return said.has(_words("a4_u2")[0]), 200), "u2: he is sorry")
	check(await until(func(): return not ed.hold, 300), "u2: then he fights")
	check(await until(func(): return _heard("a4_u2"), 600), "u2: what they think of him")
	check(_tess() != null and _tess().mode == "batter", "u2: Tess is there")
	check(await clear_wave("u2"), "u2: down")
	await put(120, 228)
	await frames(40)
	await tap("interact")
	check(await until(func(): return room() != null and room().room_id == "bw_midway", 300), "u2: up the ladder")

# ---------------------------------------------------------------- the Midway
func _midway() -> void:
	for ng in [0, 1]:
		await _begin("bw_midway", "door:ladder", LATE, {"ng": ng, "relaxed": ng == 1})
		check(await until(func(): return Story.busy, 30), "ladder: the scene starts at once")
		check(has_flag("a4_ladder_seen"), "ladder: seen")
		check(await until(func(): return said.size() >= 2, 700), "ladder: the barker on the counter")
		var up := func(): return room().npcs.filter(func(n): return is_instance_valid(n) and str(n.npc_id).begins_with("strand_") and n.modulate.a > 0.9)
		check(await until(func(): return up.call().size() == 5, 90), "ladder: five straw boaters")
		check(enemies().is_empty() and not room().active_waves.has("m1"), "ladder: no fight yet")
		check(await until(func(): return not Story.busy, 700), "ladder: then control")
		check(_heard("a4_ladder_1"), "ladder: the first piece")
		await frames(2)
		check(room().active_waves.has("m1") and room().exits_locked, "ladder: and the fight")
		check(enemies().size() == 5, "ladder: %d of them where they stood" % enemies().size())
		check(room().npcs.filter(func(n): return is_instance_valid(n) and str(n.npc_id).begins_with("strand_")).is_empty(), "ladder: nobody twice")
		check(nico().position.distance_to(Vector2(1000, 240)) < 16.0 and _tess().mode == "batter", "ladder: both at their places")
		check(await until(func(): return _heard("a4_ladder_2"), 900), "ladder: the second piece over the fight")
		check(room().pickups.filter(func(p): return p.kind == "weapon" and p.position.x > 870 and p.position.x < 1140).size() >= 4, "ladder: four bottles stand about")
		await _gate_scene("ladder")

func _gate_scene(what: String) -> void:
	told.clear()
	check(await clear_wave("m1"), what + ": m1 is down")
	check(has_flag("a4_ladder_done") and has_flag("bw_gate_open"), what + ": the gate counts as open at once")
	check(await until(func(): return Story.busy, 30), what + ": the scene after it")
	var far := [0.0]
	await until(func():
		far[0] = maxf(far[0], _tess().position.x - nico().position.x)
		return not Story.busy, 3600)
	check(told.size() == 7, what + ": seven boxes (%d)" % told.size())
	check(far[0] > 200.0 or nico().position.x > 1500.0, what + ": she has been at the gate (%.0f)" % far[0])
	_all_free(what)

func _gate() -> void:
	# the song, once, on the way; interrupted by Little Ed it is finished after him
	for roof in [true, false]:
		await _begin("bw_midway", "door:ladder", LADDER + ([] if roof else ["-tess_roof_done"]))
		var id := "a4_sheets" if roof else "a4_sheets_tape"
		check(await until(func(): return room().active_waves.has("m1"), 400), "gate: after a lost fight it starts again by itself")
		await _gate_scene("gate")
		if roof:
			check(await until(func(): return _heard(id), 900), "gate: who is Wes")
		else:
			await until(func(): return said.has(_words(id)[0]), 300)
			await walk(426, 900, true)
			await until(func(): return room().active_waves.has("m2"), 60)
			await clear_wave("m2")
			check(await until(func(): return _heard(id), 1500), "gate: who is Wes, the rest after the fight; missing %s of %s" % [_missing(id), said])
		await frames(140)
		check(has_flag("a4_sheets_seen"), "gate: once")
	# the way back to the steps is open, and she comes along
	await walk(1916, 1500, true)
	check(await until(func(): return room() != null and room().room_id == "bw_steps", 400), "gate: back to the steps")
	await quiet_moment(300)
	check(_tess() != null and _tess().mode == "batter", "gate: with her")
	check(room().npcs.filter(func(n): return is_instance_valid(n) and n.npc_id == "tess").size() == 1, "gate: only one of her")

func _double_play() -> void:
	await _begin("bw_midway", "x:1000", GATE + ["a4_sheets_seen"])
	check("carousel" in Story.objective_text(), "play: the objective of the Midway")
	GameState.set_flag("a4_ladder_done", false)
	check("Clear the Midway" in Story.objective_text(), "play: the objective while the Strands stand in the way")
	GameState.set_flag("a4_ladder_seen", false)
	check("ladder" in Story.objective_text(), "play: the objective of the beach")
	GameState.set_flag("a4_late_seen", false)
	check("stairs" in Story.objective_text(), "play: the objective of the steps")
	GameState.set_flag("a4_late_seen")
	GameState.set_flag("a4_ladder_seen")
	GameState.set_flag("a4_ladder_done")
	await frames(30)
	for i in 4:
		said.clear()
		var foe := dummy(1230, 290)
		await put(960, 290)
		nico().facing = 1
		nico().equip_weapon("milk_bottle", 1)
		check(await until(func(): return said.has(_words("a4_play_call")[i % 3]), 240), "play: call no. %d" % (i + 1))
		await frames(80)
		check(absf(_tess().position.x - nico().position.x - 70.0) < 12.0 and absf(_tess().position.y - nico().position.y) < 8.0, "play: she stands ahead of him in his lane")
		nico().throw_held()
		check(await until(func(): return said.has(_words("a4_play_hit")[0]), 200), "play: double play no. %d" % (i + 1))
		await frames(120)
		check(foe.hp < foe.max_hp, "play: it hits")
		check(said.has(_words("a4_play_hit")[1]) == (false), "play: no cousin there, no praise")
		if is_instance_valid(foe):
			room().remove_actor(foe)
	# thrown past her, in another lane
	said.clear()
	await put(960, 290)
	nico().facing = 1
	nico().equip_weapon("milk_bottle", 1)
	await frames(100)
	_tess().position.y = 330.0
	_tess().frozen = true
	_tess().set_meta("scripted_freeze", true)
	nico().throw_held()
	check(await until(func(): return said.has(_words("a4_play_wide")[0]), 200), "play: past her")
	_tess().set_meta("scripted_freeze", false)
	# a cousin who sees the first one has something to say about it
	await _begin("bw_midway", "x:1000", LATE + ["a4_ladder_seen", "a4_ladder_done", "a4_sheets_seen"])
	Act4.parts["steps"]._plays = 0
	var juggler := dummy(1260, 290, "strands_thrower")
	juggler.max_hp = 9999
	juggler.hp = 9999
	await put(960, 290)
	nico().facing = 1
	nico().equip_weapon("milk_bottle", 1)
	await frames(100)
	nico().throw_held()
	check(await until(func(): return _heard("a4_play_hit"), 400), "play: the first one is praised")
	# she also helps herself, but never against a boss
	var foe := dummy(nico().position.x - 60, nico().position.y + 6)
	foe.max_hp = 200
	foe.hp = 200
	room().remove_actor(juggler)
	check(await until(func(): return foe.hp < 200, 500), "play: whoever comes too close to her gets the bat")

func _porch() -> void:
	await _begin("bw_midway", "x:520", GATE + ["a4_sheets_seen"])
	await frames(300)
	await walk(426)
	check(await until(func(): return room().active_waves.has("m2"), 60), "m2: starts at x 430")
	await frames(20)
	var ed: Enemy = Act4.parts["steps"].figure(room(), "strands_heavy")
	check(ed != null and ed.named == "Little Ed" and ed.position.x < 200.0 and ed.scale.x > 1.05, "m2: Little Ed comes out of the porch, larger")
	check(await until(func(): return _heard("a4_m2"), 700), "m2: stew")
	check(await until(func(): return ed.seek_spot == Vector2.INF, 100), "m2: he fights")
	check(await clear_wave("m2"), "m2: down")
	check(await until(func(): return _heard("a4_m2_end"), 700), "m2: Auntie answers")
	check(await until(func(): return npc("strand_barker") == null, 900), "m2: the barker is inside")
	_all_free("m2")
	await walk(-10, 900, true)
	check(await until(func(): return room() != null and room().room_id == "bw_carousel", 400), "m2: the way to Birdie is open")
	check(_tess() != null, "m2: and Tess comes along")

# ---------------------------------------------------------------- what can go wrong
## Wherever he goes on the pier she is there; before the carving and after Birdie she is not.
func _beside() -> void:
	for id in ["bw_steps", "bw_under", "bw_midway", "bw_carousel", "int_taffy"]:
		await _begin(id, "west" if id != "int_taffy" else "south", GATE + ["a4_sheets_seen"])
		await frames(10)
		check(_tess() != null and _tess().mode == "batter" and room().batter == _tess() and absf(_tess().position.x - nico().position.x) < 80.0, "beside: in %s" % id)
	await _begin("bw_midway", "x:1800", GATE + ["a4_sheets_seen"])
	await frames(200)
	await walk(560, 1500, true)
	check(absf(_tess().position.x - nico().position.x) < 160.0, "beside: she keeps up with him (%.0f u)" % absf(_tess().position.x - nico().position.x))
	await start("bw_midway", "x:1800", "a4_uptown")
	await frames(10)
	check(_tess() == null, "beside: not after Birdie")
	await _begin("bw_steps", "x:600", LADY)
	await frames(10)
	check(_tess() != null and _tess().mode == "idle", "beside: not before the carving")
	await _begin("oq_kettle", "west", GATE)
	await frames(10)
	check(npc("tess") == null or npc("tess").mode != "batter", "beside: not on Kettle Street")

func _defeat() -> void:
	await _begin("bw_under", "east", LATE)
	await frames(300)
	await put(520)
	await walk(470)
	await until(func(): return room().active_waves.has("u2"), 100)
	await frames(90)
	await lose()
	check(room().room_id == "bw_under" and nico().position.x > 600.0 and nico().position.x < 800.0, "defeat: he gets up beside the carving (%.0f)" % nico().position.x)
	await frames(30)
	check(_tess() != null and _tess().mode == "batter", "defeat: Tess is there")
	said.clear()
	await walk(470)
	check(await until(func(): return room().active_waves.has("u2"), 400), "defeat: and the fight starts again")
	check(await until(func(): return _heard("a4_u2"), 900), "defeat: with what they say")
	# he goes down together with the last of m1: the gate still opens
	await _begin("bw_midway", "door:ladder", LADDER)
	await until(func(): return room().active_waves.has("m1"), 400)
	await until(func(): return enemies().size() >= 5, 300)
	god = false
	nico().hp = 0
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	await clear_wave("m1")
	check(not has_flag("a4_ladder_done"), "defeat: nobody opens a gate for a man on the ground")
	await get_tree().create_timer(2.6).timeout
	god = true
	w.close_all_menus()
	get_tree().paused = false
	told.clear()
	w.retry_here(0)
	check(await until(func(): return has_flag("a4_ladder_done"), 900), "defeat: the scene comes after he is back")
	await until(func(): return not Story.busy, 3600)
	check(told.size() == 7, "defeat: all of it (%d)" % told.size())
	_all_free("defeat")

## The browser is closed in the middle of each scene.
func _closed_game() -> void:
	await _begin("bw_steps", "east")
	w.autosave()
	await walk(1178)
	await until(func(): return Story.busy, 60)
	await frames(200)
	await close_and_load()
	check(not has_flag("a4_view_seen"), "closed: the view starts again")
	await walk(1178)
	check(await until(func(): return Story.busy, 90), "closed: and does")
	await until(func(): return not Story.busy, 2400)
	_all_free("closed view")
	await _begin("bw_under", "x:860", LADY + NO_ROOF, {"keys": FEW_KEYS})
	GameState.wave_cleared("bw_under", "u1")
	room().waves_done["u1"] = true
	w.autosave()
	await walk(756)
	await until(func(): return Story.busy, 60)
	await frames(400)
	await close_and_load()
	check(not has_flag("a4_late_seen") and not has_flag("tess_truth_told"), "closed: the truth starts again")
	await walk(756)
	check(await until(func(): return Story.busy, 200), "closed: and does")
	await until(func(): return not Story.busy, 4200)
	await close_and_load()
	check(has_flag("a4_late_seen") and _tess() != null and _tess().mode == "batter", "closed: after it she is at his side")
	check(GameState.gear.count("rosie_mixtape") == 1, "closed: one tape")
	await _begin("bw_midway", "door:ladder", LADDER)
	await until(func(): return room().active_waves.has("m1"), 400)
	await clear_wave("m1")
	await until(func(): return Story.busy, 30)
	await frames(100)
	w.autosave()
	await close_and_load()
	check(has_flag("a4_ladder_done") and has_flag("bw_gate_open"), "closed: the gate is open")
	check(await until(func(): return _heard("a4_sheets"), 900), "closed: and the song is still talked about")
	await quiet_moment(300)
	_all_free("closed gate")

## From the fence to the porch as a player goes, who only walks, fights and taps the boxes away.
func _way(flags: Array, keys: Array, what: String) -> void:
	await _begin("bw_steps", "east", flags, {"keys": keys})
	var rooms := {}
	var t := 0
	var goal := {"bw_steps": 300.0, "bw_under": 120.0, "bw_midway": -10.0}
	while t < 700 and room() != null and room().room_id in goal:
		t += 1
		rooms[room().room_id] = true
		var id := str(room().room_id)
		if Story.busy or room().cutscene or SceneFlow.is_black():
			await frames(10)
			continue
		if not enemies().is_empty():
			kill_all()
			await frames(12)
			continue
		if room().exits_locked:
			await frames(10)
			continue
		var x: float = goal[id]
		if absf(nico().position.x - x) > 14.0 or x < 0.0:
			await walk(x, 40, true)
		else:
			await put(x, 228)
			await frames(20)
			await tap("interact")
			await frames(30)
	await frames(20)
	check(room() != null and room().room_id == "bw_carousel", what + ": he gets to the carousel (%s, %d steps)" % [room().room_id if room() else "-", t])
	check(has_flag("a4_view_seen") and has_flag("a4_lady_seen") and has_flag("a4_late_seen") and has_flag("a4_ladder_seen") and has_flag("a4_ladder_done") and has_flag("bw_gate_open"), what + ": with all the flags")
	check(_tess() != null, what + ": and with her")

func _through() -> void:
	await _way([], KEYS, "through")

func _through_cold() -> void:
	await _way(NEVER_MET, FEW_KEYS, "never met")
	check(has_flag("tess_truth_told") and GameState.check("gear:rosie_mixtape"), "never met: the truth is told, and he has the tape")

# ---------------------------------------------------------------- impatient, beaten, or from the wrong side
## Lets a scene run while every conversation is skipped the moment it opens.
func _skipping(max_frames: int = 3000) -> bool:
	auto_dialogue = false
	var ok := await until(func():
		if w.dialogue.active:
			w.dialogue._end()
		return not Story.busy, max_frames)
	auto_dialogue = true
	return ok

func _skipped() -> void:
	for flags in [[], NEVER_MET]:
		var cold: bool = not flags.is_empty()
		await _begin("bw_steps", "east", flags, {"keys": FEW_KEYS if cold else KEYS})
		await frames(30)
		await walk(1178)
		await until(func(): return Story.busy, 60)
		check(await _skipping(), "skipped: the view ends")
		_all_free("skipped view")
		check(nico().position.distance_to(Vector2(1100, 266)) < 20.0 and _tess().position.x < 1080.0, "skipped: both stand where the houses end")
		await _begin("bw_under", "x:860", LADY + flags, {"keys": FEW_KEYS if cold else KEYS})
		room().waves_done["u1"] = true
		await walk(756)
		await until(func(): return Story.busy, 60)
		check(await _skipping(), "skipped: the carving ends")
		_all_free("skipped carving")
		check(has_flag("a4_late_seen") and has_flag("tess_truth_told") and GameState.check("gear:rosie_mixtape") == cold, "skipped: flags and tape are his all the same")
		check(await until(func(): return _tess().mode == "batter" and _tess().scripted_anim == "", 900), "skipped: she has the bat and no pose left")
		check(room().world_node.get_node_or_null("BatAtThePile") == null, "skipped: there is one bat")
	await _begin("bw_steps", "x:960", VIEWED)
	await frames(300)
	await walk(890)
	await put(300, 226)              # at the stair to the beach already, and in a hurry
	await clear_wave("s1")
	await tap("interact")
	await frames(30)
	check(room().room_id == "bw_steps" and Story.busy, "skipped: nobody slips away before the lady has spoken")
	check(await _skipping(), "skipped: the lady ends")
	_all_free("skipped lady")
	await _begin("bw_midway", "door:ladder", LADDER)
	await until(func(): return room().active_waves.has("m1"), 400)
	await clear_wave("m1")
	await until(func(): return Story.busy, 30)
	check(await _skipping(), "skipped: the gate scene ends")
	_all_free("skipped gate")
	check(has_flag("bw_gate_open") and has_flag("a4_ladder_done"), "skipped: the gate is open")

func _lost() -> void:
	await _begin("bw_steps", "east", VIEWED)
	await frames(300)
	await walk(896)
	await until(func(): return room().active_waves.has("s1"), 200)
	await frames(200)
	await lose()
	check(room().room_id == "bw_steps" and nico().position.x > 1200.0, "lost: he gets up at the fence")
	check(not room().exits_locked and not Story.busy, "lost: and nothing is shut")
	check(_tess() != null and _tess().position.distance_to(Vector2(90, 240)) < 4.0, "lost: Tess is at the gate")
	said.clear()
	await walk(896)
	check(await until(func(): return _heard("a4_s1"), 1500), "lost: they say it all again")
	check(await clear_wave("s1"), "lost: and this time they go down")
	await _begin("bw_midway", "door:ladder", GATE + ["a4_sheets_seen"])
	await frames(300)
	await walk(426, 900, true)
	await until(func(): return room().active_waves.has("m2"), 200)
	await frames(120)
	await lose()
	check(room().room_id == "bw_midway" and _tess() != null and _tess().mode == "batter", "lost: at the porch, and she is there")
	await walk(426, 900, true)
	check(await until(func(): return room().active_waves.has("m2"), 200), "lost: Little Ed comes again")
	check(await clear_wave("m2"), "lost: and goes down")
	# back to the diner in the middle of the family meeting, and up the ladder again
	await _begin("bw_midway", "door:ladder", LADDER)
	await until(func(): return room().active_waves.has("m1"), 400)
	await frames(60)
	await lose(true)
	check(room().district != "boardwalk" and not Story.busy, "lost: back at the hub (%s)" % room().room_id)
	check(npc("tess") == null or npc("tess").mode != "batter", "lost: without a bat behind him")
	await w._load_room("bw_midway", "door:ladder")
	await frames(20)
	check(await until(func(): return room().active_waves.has("m1"), 500), "lost: the family has waited")
	check(_tess() != null and _tess().mode == "batter", "lost: and so has she")

## From the ladder side, when all is done down there; and the water at the end of the room.
func _other_side() -> void:
	await _begin("bw_under", "door:ladder", GATE + ["a4_sheets_seen"])
	await frames(400)
	check(room().active_waves.is_empty() and enemies().is_empty() and not Story.busy, "other side: nobody is left under the boards")
	check(_tess() != null and _tess().mode == "batter", "other side: she has come down with him")
	await put(1420, 330)
	var t: Node2D = Act4.parts["steps"].tide
	await until(func(): return t.t < 0, 400)
	t.come_in()
	await until(func(): return t.t < 0, 400)
	check(room().room_id == "bw_under" and nico().position.x <= room().width, "other side: the water carries nobody out of the room (%.0f)" % nico().position.x)
	await walk(1470, 300)
	check(await until(func(): return room() != null and room().room_id == "bw_steps", 300), "other side: up the stair")
	await quiet_moment(300)
	check(_tess() != null and _tess().mode == "batter" and room().active_waves.is_empty(), "other side: with her, and no fight")
	await walk(-20, 900, true)
	check(await until(func(): return room() != null and room().room_id == "bw_midway", 400), "other side: through the gate from outside")
	await quiet_moment(300)
	check(_tess() != null and _tess().mode == "batter" and nico().position.x > 1700.0, "other side: on the Midway together")

## Three bubbles are all the screen takes, and the Strands shout a lot: what the script says is heard all the same.
func _crowded() -> void:
	await _begin("bw_midway", "x:1000", GATE + ["a4_sheets_seen"])
	await frames(20)
	var men := []
	for x in [860, 900, 1100, 1140]:
		men.append(dummy(x, 300, "strands_thrower"))
	var shout := func():
		for m in men:
			room().call_out(m, "Three throws a dime!", 4.0)
	shout.call()
	var part: Act4Part = Act4.parts["steps"]
	var run := func():
		await part._banter(room(), "a4_ladder_2")
	run.call()
	for i in 14:
		shout.call()
		await frames(60)
	check(_heard("a4_ladder_2"), "crowded: every line is heard; missing %s" % _missing("a4_ladder_2"))
	check(room().bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion()).size() <= 3, "crowded: and never more than three at once")
