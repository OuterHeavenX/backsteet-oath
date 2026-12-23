extends "res://tests/act4_base.gd"
## Act IV, Kettle Street: the first moments in the diner and elsewhere, the hammers, the queue, and the fence in all its versions.

const PARTS := ["act_three", "diner", "diner_left", "radio", "radio_closed", "street_save", "hammer", "nails_alone", "nails_lost", "tess_calls", "line", "line_near", "by_bus",
	"fence", "fence_list", "fence_cool", "fence_nomet", "fence_nomet_list", "fence_fell", "fence_skip", "closed", "skipped", "from_east", "rush_job", "quests", "modes", "neighbors"]
const STREET := "oq_kettle"
const DONE := ["a4_hammer_seen", "a4_nails_done"]
const FRESH := ["-a4_west_seen", "-act3_done"]

var heard: Array = []            # every box, bubble, caption, card, toast and counter in the order in which it came up
var skip_boxes := false          # Esc instead of tapping through

# ---------------------------------------------------------------- what is on the screen
func frames(n: int) -> void:
	for i in n:
		await super.frames(1)
		_listen()
		if skip_boxes and w and is_instance_valid(w) and w.dialogue.active:
			act("ui_cancel", true)
			await get_tree().physics_frame
			act("ui_cancel", false)

func _heard(t: String) -> void:
	if t != "" and not heard.has(t):
		heard.append(t)

func _listen() -> void:
	if w == null or not is_instance_valid(w) or room() == null:
		return
	if w.dialogue.active:
		_heard(w.dialogue.full_text)
	for b in room().bubbles:
		if is_instance_valid(b) and b._label:
			_heard(b._label.text.replace("\n", " "))
	for box in [w.hud.toast_box, w.hud.caption_box, w.hud.hint_panel]:
		if box:
			for l in box.find_children("*", "Label", true, false):
				_heard(l.text)
	_heard(w.hud.card_name)
	_heard(w.hud.timer_label.text)

func rows(id: String) -> Array:
	if Content.dialogue.has(id):
		return Content.lines(id).map(func(l): return Story.format_text(str(l[2])))
	if Content.bubbles.has(id):
		return Content.bubbles[id].map(func(l): return Story.format_text(str(l[1])))
	if Content.captions.has(id):
		return Content.captions[id].map(func(l): return Story.format_text(str(l[1])))
	return [Act4Part.short(id)]

func came(id: String) -> bool:
	return rows(id).all(func(t): return t in heard)

## These pieces came up, whole and in this order; none of `never` did (told by its first line).
func words(what: String, ids: Array, never: Array = []) -> void:
	var last := -1
	for id in ids:
		check(came(id), "%s: %s is heard" % [what, id])
		var at := heard.find(rows(id)[0])
		check(at < 0 or at > last, "%s: %s comes in its place" % [what, id])
		last = maxi(last, at)
	for id in never:
		check(not rows(id)[0] in heard, "%s: %s is not heard" % [what, id])

# ---------------------------------------------------------------- on the street
func west() -> Act4Part:
	return Act4.parts["west"]

func street(spawn: String, flags: Array = [], opts: Dictionary = {}) -> void:
	heard.clear()
	await start(STREET, spawn, "a4_west", flags, opts)

func men(wid: String) -> Array:
	return enemies().filter(func(e): return e.wave_id == wid)

func fell(e: Enemy) -> void:
	if is_instance_valid(e) and not e.dead:
		e.hp = 0
		e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

## A man who is falling already is left to fall: hit every few ticks he would stay in the air.
func kill_all() -> void:
	for e in enemies():
		if e.hp > 0 and not (e is Boss):
			fell(e)

func fighting(wid: String, max_frames: int = 1800) -> bool:
	var ok := await until(func(): return room() != null and room().active_waves.has(wid) and not men(wid).is_empty(), max_frames)
	await frames(4)
	return ok

## The open fence is a layer of the street's picture: it is seen, and nothing of the closed one is.
func fence_in_picture() -> bool:
	var open := false
	for g in room().vis.gated:
		if is_instance_valid(g.node) and g.gate.get("requires", "") == "a4_fence_open":
			open = g.node.visible
		elif is_instance_valid(g.node) and g.gate.get("unless", "") == "a4_fence_open" and g.node.visible:
			return false
	return open

## The hammers are down; he walks to the line and it is beaten.
func at_fence(flags: Array = [], opts: Dictionary = {}) -> void:
	await street("x:430", DONE + flags, opts)
	await walk(345)
	check(await fighting("a4_k2"), "the line waits at the fence")
	check(await clear_wave("a4_k2"), "the line is beaten")

func fence_opens(what: String, max_frames: int = 9000) -> bool:
	var ok := await until(func(): return GameState.stage == "a4_pier" and not Story.busy and not room().cutscene, max_frames)
	check(ok, "%s: the fence comes down (stage %s, busy %s)" % [what, GameState.stage, Story.busy])
	await frames(30)
	return ok

## What every version of the scene leaves behind.
func after_the_fence(what: String) -> void:
	check(GameState.has_flag("a4_fence_open") and GameState.has_flag("tess_met"), "%s: the flags" % what)
	for k in ["clearance_order", "rook_note", "window_list"]:
		check(int(GameState.key_items.get(k, 0)) == 1, "%s: he has one %s (%s)" % [what, k, GameState.key_items.get(k, 0)])
	for n in ["a4_order", "a4_plan"]:
		check(n in GameState.notes, "%s: note %s" % [what, n])
	var p := nico()
	check(p.control_enabled and not room().cutscene and not Story.busy, "%s: his hands are his own" % what)
	check(p.scripted_anim == "" and p.held != "mallet", "%s: no pose, no hammer left (%s, %s)" % [what, p.scripted_anim, p.held])
	check(not room().exits_locked and room().cam_focus < 0.0, "%s: ways and camera are free" % what)
	check(w.hud.timer_label.text == "", "%s: no counter left" % what)
	check(fence_in_picture(), "%s: the picture shows the open fence" % what)
	check(npc("tess") == null, "%s: Tess has gone ahead" % what)
	check(npc("dot") != null and npc("price") != null, "%s: Dot and Price stay" % what)
	check(GameState.stage == "a4_pier" and came("a4_fence_open"), "%s: the next stage is announced" % what)

func out_west(what: String) -> void:
	await walk(-10, 2400)
	await until(func(): return room() != null and room().room_id == "bw_steps" and not SceneFlow.is_black(), 900)
	check(room().room_id == "bw_steps", "%s: the west exit leads to the steps (%s)" % [what, room().room_id])

# ---------------------------------------------------------------- the first moments
func _act_three() -> void:
	heard.clear()
	await start("rw_floor", "x:560", "rook", ["-boss_rook", "-act3_done"])
	Story._rook_ending(room())
	var men_before := false
	for i in 9000:
		await frames(1)
		if GameState.stage != "a4_west" and room() and room().room_id == STREET and npc("desk") != null:
			men_before = true
		if GameState.stage == "a4_west" and came("a4_open_dot"):
			break
	check(not men_before, "act_three: nobody hammers in the last picture of Act III")
	await quiet_moment()
	words("act_three", ["a4_open_dot"], ["a4_open_radio"])
	check("ACT IV" in heard and "THREE DAYS" in heard, "act_three: both cards")
	check(room().room_id == "int_diner" and nico().control_enabled, "act_three: he stands in the diner with his hands free")
	check(GameState.has_flag("act3_done") and GameState.has_flag("a4_west_seen"), "act_three: the flags")
	await close_and_load()
	check(room().room_id == "int_diner" and GameState.stage == "a4_west", "act_three: it was saved")

func _diner() -> void:
	for lv in [[14, 0], [19, 1], [25, 2]]:
		heard.clear()
		await start("int_diner", "south", "a4_west", FRESH, {"level": lv[0]})
		await until(func(): return came("a4_open_dot"), 1500)
		check(await quiet_moment(), "diner: the scene ends")
		words("diner", ["a4_open_dot"], ["a4_open_radio"])
		check(heard.find("ACT IV") >= 0 and heard.find("ACT IV") < heard.find("THREE DAYS"), "diner: the cards, one after the other")
		check(GameState.band() == lv[1], "diner: level %d is band %d (%d)" % [lv[0], lv[1], GameState.band()])
		check(GameState.has_flag("act3_done"), "diner: Act III is closed")
		check(nico().control_enabled and npc("dot").scripted_anim == "" and room().cam_focus < 0.0, "diner: nothing is left of the scene")
	# only once
	heard.clear()
	await close_and_load()
	await frames(500)
	check(not "ACT IV" in heard and not came("a4_open_dot"), "diner: only once")
	# ACTION on Dot works while the men hammer
	auto_dialogue = false
	Story.talk(room(), npc("dot"))
	await frames(20)
	check(w.dialogue.active, "diner: Dot can be spoken to")
	auto_dialogue = true

## He runs out before Dot has said a word.
func _diner_left() -> void:
	heard.clear()
	await start("int_diner", "south", "a4_west", FRESH)
	await frames(40)
	w.change_room(STREET, "door:diner")
	await until(func(): return room() != null and room().room_id == STREET, 300)
	await frames(60)
	check(not GameState.has_flag("a4_hammer_seen"), "diner_left: the men wait until the cards are over")
	check(await until(func(): return came("a4_hammer"), 2400), "diner_left: then they speak")
	check("THREE DAYS" in heard, "diner_left: the second card follows him")
	words("diner_left", [], ["a4_open_dot", "a4_open_radio"])
	check(await fighting("a4_k1"), "diner_left: and the nailing begins")

func _radio() -> void:
	for met in [true, false]:
		heard.clear()
		await start("cm_gate", "x:500", "a4_west", FRESH + ([] if met else ["-tess_met", "-tess_roof_done", "-tess_raid_done", "-tess_truth_told"]))
		check(nico().control_enabled, "radio: nothing holds him")
		await until(func(): return came("a4_open_radio"), 1500)
		if met:
			w.change_room("oq_brickrow", "east")          # the radio plays on in the next room
			await until(func(): return room() != null and room().room_id == "oq_brickrow", 300)
		await until(func(): return not west().is_opening(), 1500)
		words("radio", ["a4_open_radio", "a4_open_radio_met" if met else "a4_open_radio_plain"], ["a4_open_radio_plain" if met else "a4_open_radio_met", "a4_open_dot"])
		check("ACT IV" in heard and "THREE DAYS" in heard, "radio: both cards")
		check(GameState.has_flag("act3_done") and GameState.has_flag("a4_west_seen"), "radio: the flags")
		check(not west().is_opening() and not Story.busy, "radio: over")

## A finished 1.7.2 save that was made on Kettle Street itself.
func _street_save() -> void:
	heard.clear()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/saves_1_7_2/save_final.json"))
	GameState.reset_new_game()
	GameState.from_dict(d.data)
	GameState.room = STREET
	GameState.spawn = "door:records"
	Story.busy = false
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	await _world()
	check(npc("tess") == null, "street_save: she is on the air, not in the street")
	check(room().npcs.filter(func(n): return n.npc_id == "desk").size() == 3, "street_save: three men at three doors")
	check(npc("duke") == null, "street_save: Duke has gone home")
	await walk(560)
	await until(func(): return came("a4_open_radio_met"), 1500)
	check(not GameState.has_flag("a4_hammer_seen"), "street_save: the radio first")
	check(await until(func(): return came("a4_hammer"), 2400), "street_save: then the men")
	words("street_save", ["a4_open_radio", "a4_open_radio_met", "a4_hammer"], ["a4_open_dot"])
	check(npc("tess") != null and absf(npc("tess").position.x - 960.0) < 60.0 and npc("tess").held == "bat", "street_save: Tess is before her shutter, bat in hand")
	check(GameState.has_flag("tess_out"), "street_save: and not in her window")

## The game is closed while she is on the air and opened again at once: she is not on the air any more, so she stands in the street.
func _radio_closed() -> void:
	await street("door:records", ["-a4_west_seen"])
	await until(func(): return GameState.has_flag("a4_west_seen"), 600)
	check(npc("tess") == null, "radio_closed: she is on the air")
	await close_and_load()
	await frames(20)
	check(npc("tess") != null, "radio_closed: back in the street, and so is she")

# ---------------------------------------------------------------- hammers
func _hammer() -> void:
	await street("door:diner")
	var stand := []
	for n in west()._nailers(room()):
		stand.append(n.position)
	check(stand.size() == 3, "hammer: three men")
	check(await until(func(): return came("a4_hammer"), 1800), "hammer: they speak")
	words("hammer", ["a4_hammer"])
	check(absf(nico().position.x - 520.0) < 3.0 and nico().facing == 1, "hammer: Nico looks up at the first man (%s)" % nico().position)
	check(await fighting("a4_k1", 300), "hammer: the fight begins")
	var now := men("a4_k1")
	check(now.size() == 3, "hammer: three fighters (%d)" % now.size())
	for i in mini(now.size(), 3):
		check(now[i].position.distance_to(stand[i]) < 14.0, "hammer: fighter %d stands where the man stood (%s, %s)" % [i, now[i].position, stand[i]])
		check(now[i].held == "mallet", "hammer: fighter %d has his hammer" % i)
	check(npc("desk") == null, "hammer: nobody is there twice")
	check(room().exits_locked and nico().control_enabled, "hammer: locked in, hands free")
	await frames(20)
	check(w.hud.timer_label.text == Act4Part.short("hud a4_nails", 0), "hammer: the counter (%s)" % w.hud.timer_label.text)
	check(came("a4_goal_nails"), "hammer: the goal")

## He looks on: all three notices go up, Dot takes them down again.
func _nails_alone() -> void:
	await street("door:diner", ["a4_hammer_seen"])
	check(await fighting("a4_k1"), "nails_alone: they start")
	await put(1350, 330)
	var most := 0
	var tick := 0
	for i in 2600:
		await frames(1)
		most = maxi(most, west().nails.up.size())
		if west().nails.torn >= 3:
			break
	check(most >= 2, "nails_alone: notices go up (%d)" % most)
	check(west().VOICES.all(func(v): return v[1].y < 180.0), "nails_alone: the street speaks from its windows, not over the heads of the men")
	for n in 4:
		if n <= most:
			check(Act4Part.short("hud a4_nails", n) in heard, "nails_alone: the counter shows %d" % n)
	words("nails_alone", ["a4_nails_suds", "a4_nails_henderson"])
	for id in ["a4_nails_abel", "a4_nails_garage"]:          # whether the Front Desk has an answer depends on who is still nailing
		check(rows(id)[0] in heard, "nails_alone: %s is heard" % id)
	words("nails_alone", ["a4_nails_dot_1", "a4_nails_dot_2", "a4_nails_dot_3"], ["a4_nails_end"])
	check(west().nails.torn == 3 and west().nails.up.is_empty(), "nails_alone: Dot has torn down all three")
	await clear_wave("a4_k1")
	check(await until(func(): return came("a4_nails_end"), 600), "nails_alone: Dot points west")
	await frames(240)
	check(GameState.has_flag("a4_nails_done") and w.hud.timer_label.text == "" and not room().exits_locked, "nails_alone: over")
	check(came("a4_goal_fence"), "nails_alone: the next goal")
	check(room().world_node.get_children().filter(func(c): return c.has_method("hangs") and c.hangs()).is_empty(), "nails_alone: no notice hangs")
	check(tick == 0 and not Story.busy, "nails_alone: nothing is left")

## Down among the hammers: up again at the diner door, or in the diner, or in the browser tomorrow.
func _nails_lost() -> void:
	await street("door:diner")
	await until(func(): return came("a4_hammer"), 1800)
	Settings.show_hints = true
	check(await fighting("a4_k1"), "nails_lost: the fight")
	await frames(90)
	check(w.hud.hint_label.text == Act4Part.short("a4_hint_nails") and w.hud.timer_label.text.contains("0/3"), "nails_lost: how to stop them, before the first notice is up (%s, %s)" % [w.hud.hint_label.text, w.hud.timer_label.text])
	Settings.show_hints = false
	check("Stop the nailing" in Story.objective_text(), "nails_lost: the objective (%s)" % Story.objective_text())
	fell(men("a4_k1")[0])
	await frames(30)
	await lose()
	check(room().room_id == STREET and absf(nico().position.x - 460.0) < 40.0, "nails_lost: he gets up at Dot's door (%s)" % nico().position)
	heard.clear()
	check(await fighting("a4_k1", 600), "nails_lost: they nail again")
	check(men("a4_k1").size() == 3 and room().exits_locked, "nails_lost: all three of them")
	await frames(120)
	words("nails_lost", ["a4_goal_nails"], ["a4_hammer"])
	await lose(true)
	check(room().room_id == "int_diner", "nails_lost: the way back is the diner (%s)" % room().room_id)
	check(w.hud.timer_label.text == "" and not room().exits_locked, "nails_lost: no counter in the diner")
	await frames(60)
	w.change_room(STREET, "door:diner")
	await until(func(): return room() != null and room().room_id == STREET, 300)
	check(await fighting("a4_k1", 600), "nails_lost: they are still there")
	await close_and_load()
	if room().room_id != STREET:
		w.change_room(STREET, "door:diner")
		await until(func(): return room() != null and room().room_id == STREET, 300)
	check(await fighting("a4_k1", 1800), "nails_lost: and after closing the game")
	await clear_wave("a4_k1")
	await until(func(): return came("a4_nails_end"), 600)
	await close_and_load()
	check(room().room_id == STREET and GameState.has_flag("a4_nails_done"), "nails_lost: the win was saved")
	check(room().npcs.filter(func(n): return n.has_meta("line")).size() == 3, "nails_lost: the line stands by the fence")
	check("line" in Story.objective_text(), "nails_lost: and the objective says so")

## People walk by, but never two of the same look at once; and the boy from the stoop stays at home while the notices go up.
func _neighbors() -> void:
	await street("x:620", DONE)
	check(npc("oq_stoop") == null, "neighbors: nobody on the stoop that evening")
	var most := 0
	var twins := 0
	for i in 600:
		await frames(10)
		var looks: Array = room().npcs.filter(func(n): return is_instance_valid(n) and n.npc_id == "passerby" and room().on_screen(n, 0.0)).map(func(n): return n.char_id)
		most = maxi(most, looks.size())
		twins += int(looks.any(func(l): return looks.count(l) > 1))
	check(most >= 2 and twins == 0, "neighbors: up to %d walk by, and no two look the same (%d times)" % [most, twins])
	await start(STREET, "x:620", "a4_pier", DONE + ["a4_fence_open"])
	check(npc("oq_stoop") != null, "neighbors: later he sits there again")

func _tess_calls() -> void:
	for met in [true, false]:
		await street("door:diner", ["a4_hammer_seen"] + ([] if met else ["-tess_met"]))
		check(await fighting("a4_k1"), "tess_calls: the fight")
		check((npc("tess") != null) == met, "tess_calls: she is there when he has met her")
		var three := men("a4_k1")
		await frames(20)
		fell(three[0])
		fell(three[1])
		await until(func(): return came("a4_nails_tess"), 200)
		check(came("a4_nails_tess") == met, "tess_calls: one left (%s)" % met)
		fell(three[2])
		await frames(200)
		if met:
			check(npc("tess").scripted_anim == "" and npc("tess").position.distance_to(Vector2(960, 238)) < 4.0, "tess_calls: she stays where she stood")

# ---------------------------------------------------------------- the line
func _line() -> void:
	await street("door:diner", DONE, {"cash": 50})
	check(not fence_in_picture(), "line: the fence is shut")
	var line: Array = room().npcs.filter(func(n): return n.has_meta("line"))
	check(line.size() == 3, "line: three men wait (%d)" % line.size())
	check(absf(line[0].position.x - line[1].position.x) == 26.0, "line: 26 apart")
	await frames(400)
	check(not room().active_waves.has("a4_k2"), "line: they wait for him")
	check(npc("tess") != null and npc("dot") != null, "line: Tess and Dot are in the street")
	var places := line.map(func(n): return n.position.x)
	await walk(350)
	check(await fighting("a4_k2"), "line: the fight begins")
	check(room().exits_locked, "line: locked in")
	var three := men("a4_k2").slice(0, 3)
	for i in 3:
		check(absf(three[i].position.x - places[i]) < 12.0, "line: fighter %d stands where the man stood" % i)
	god = false
	var hp := nico().hp
	await frames(165)
	check(nico().hp == hp, "line: nobody hits while they shuffle into place")
	god = true
	check(await until(func(): return came("a4_k2"), 600), "line: who is first")
	check(await until(func(): return came("a4_hint_queue") or not Settings.show_hints, 900), "line: the hint about bowling")
	check(men("a4_k2").size() == 4, "line: with the valet there are four (%d)" % men("a4_k2").size())
	await lose()
	check(absf(nico().position.x - 460.0) < 40.0, "line: he gets up at Dot's door")
	check(room().npcs.filter(func(n): return n.has_meta("line")).size() == 3 and not room().active_waves.has("a4_k2"), "line: they have formed it again")
	await walk(345)
	check(await fighting("a4_k2"), "line: once more")
	await clear_wave("a4_k2")
	await fence_opens("line")

## The last hammer falls at the bus stop: the line comes out of the houses, behind him.
func _line_near() -> void:
	await street("door:diner", ["a4_hammer_seen"])
	check(await fighting("a4_k1"), "line_near: the hammers")
	await put(200, 300)
	await clear_wave("a4_k1")
	await until(func(): return came("a4_nails_end"), 600)
	check(await fighting("a4_k2", 900), "line_near: the line")
	words("line_near", ["a4_nails_end"])
	for e in men("a4_k2").slice(0, 3):
		check(absf(e.position.x - nico().position.x) > 40.0, "line_near: nobody appears on top of him (%s)" % e.position)
	check(await until(func(): return came("a4_k2"), 900), "line_near: they speak")
	await clear_wave("a4_k2")
	await fence_opens("line_near")
	after_the_fence("line_near")

## The bus stops where the line would stand: the hammers come first all the same, and the line forms east of him.
func _by_bus() -> void:
	await street("x:150")
	check(await until(func(): return came("a4_hammer"), 1800), "by_bus: the men speak to him")
	check(absf(nico().position.x - 520.0) < 3.0, "by_bus: he has walked up to them")
	check(await fighting("a4_k1"), "by_bus: the hammers")
	await clear_wave("a4_k1")
	await until(func(): return came("a4_nails_end"), 600)
	await frames(200)
	# he goes for a ride and comes back
	w.change_room("cm_gate", "x:500")
	await until(func(): return room() != null and room().room_id == "cm_gate", 300)
	await frames(60)
	w.change_room(STREET, "x:150")
	await until(func(): return room() != null and room().room_id == STREET, 300)
	check(await fighting("a4_k2", 900), "by_bus: the line")
	for e in men("a4_k2").slice(0, 3):
		check(e.position.x > nico().position.x + 60.0, "by_bus: they stand east of him (%s)" % e.position)
	await clear_wave("a4_k2")
	await fence_opens("by_bus")
	after_the_fence("by_bus")

# ---------------------------------------------------------------- the fence
func _fence() -> void:
	await street("x:430", DONE)
	nico().equip_weapon("wood_bat", 5)
	await walk(345)
	check(await fighting("a4_k2"), "fence: the line")
	nico().equip_weapon("wood_bat", 5)
	await clear_wave("a4_k2")
	var stamped := [false, true]
	var apart := [999.0, 0.0]            # how near to each other they stand with their hammers, and how far in depth
	await until(func():
		var t := npc("tess")
		if t and nico().held == "mallet" and t.held == "mallet" and nico().scripted_anim != "walk" and t.scripted_anim != "walk":
			apart[0] = minf(apart[0], absf(nico().position.x - t.position.x))
			apart[1] = maxf(apart[1], absf(nico().position.y - t.position.y))
		if w.hud.stamps.visible:
			stamped[0] = true
			stamped[1] = stamped[1] and w.hud.stamps.have.is_empty() and w.hud.stamps.fresh == ""
		return GameState.stage == "a4_pier" and not Story.busy and not room().cutscene, 9000)
	await frames(30)
	words("fence", ["a4_fence_pot", "a4_fence_law", "a4_got_order", "a4_fence_horse", "a4_fence_rook", "a4_got_note", "a4_fence_down_1", "a4_fence_down_2", "a4_fence_open"],
		["a4_fence_cool_1", "a4_fence_cool_2", "a4_fence_list", "a4_got_list", "a4_fence_nomet_pot", "a4_fence_nomet"])
	check(stamped[0] and stamped[1], "fence: the four stamps are dealt, all grey (%s)" % [stamped])
	check(apart[0] >= 38.0 and apart[0] < 60.0 and apart[1] < 6.0, "fence: they pull it down side by side (%s)" % [apart])
	after_the_fence("fence")
	check(nico().held == "wood_bat" and nico().held_dur == 5, "fence: he has his bat back (%s %d)" % [nico().held, nico().held_dur])
	check(room().world_node.get_children().filter(func(c): return c.get_script() != null and "west_things" in str(c.get_script().resource_path)).is_empty(), "fence: boards and light are gone")
	await frames(420)
	check(not room().active_waves.has("a4_k2") and not Story.busy, "fence: nothing starts again")
	await out_west("fence")
	check(npc("tess") != null, "fence: Tess waits on the steps")
	w.change_room(STREET, "west")
	await until(func(): return room() != null and room().room_id == STREET, 300)
	await frames(120)
	check(npc("dot") == null and npc("price") == null and npc("desk") == null and npc("tess") == null, "fence: everybody has gone home")
	check(fence_in_picture() and not Story.busy, "fence: and the fence stays open")

func _fence_list() -> void:
	await at_fence([], {"keys": ["satchel", "manifest", "photo", "ledger"]})
	await fence_opens("fence_list")
	words("fence_list", ["a4_fence_pot", "a4_fence_law", "a4_got_order", "a4_got_list", "a4_fence_list", "a4_fence_horse_list", "a4_fence_rook", "a4_got_note", "a4_fence_down_1", "a4_fence_down_2"],
		["a4_fence_horse", "a4_fence_cool_1", "a4_fence_nomet"])
	after_the_fence("fence_list")

func _fence_cool() -> void:
	await at_fence(["-tess_roof_done", "-tess_truth_told", "-tess_raid_done"])
	await fence_opens("fence_cool")
	words("fence_cool", ["a4_fence_cool_1", "a4_fence_pot", "a4_fence_law", "a4_fence_horse", "a4_fence_rook", "a4_fence_cool_2", "a4_fence_down_1", "a4_fence_down_2"],
		["a4_fence_list", "a4_fence_nomet"])
	after_the_fence("fence_cool")
	await out_west("fence_cool")

const STRANGERS := ["-tess_met", "-tess_roof_done", "-tess_truth_told", "-tess_raid_done"]
func _fence_nomet() -> void:
	await at_fence(STRANGERS)
	check(npc("tess") == null, "fence_nomet: he has not seen her yet")
	await fence_opens("fence_nomet")
	words("fence_nomet", ["a4_fence_nomet_pot", "a4_fence_nomet", "a4_fence_law", "a4_got_order", "a4_fence_nomet_rook", "a4_got_note", "a4_fence_down_1", "a4_fence_down_2"],
		["a4_fence_pot", "a4_fence_horse", "a4_fence_list", "a4_fence_cool_1", "a4_fence_cool_2", "a4_nails_tess", "a4_fence_nomet_rook_list"])
	after_the_fence("fence_nomet")
	check(room().fired_events.get("tess_reunion") == null, "fence_nomet: the old first meeting does not follow")
	await put(1000, 300)
	await frames(240)
	check(not Story.busy and room().fired_events.get("tess_reunion") == null, "fence_nomet: not even in front of her shop")
	await out_west("fence_nomet")

func _fence_nomet_list() -> void:
	await at_fence(STRANGERS, {"keys": ["satchel", "ledger"]})
	await fence_opens("fence_nomet_list")
	words("fence_nomet_list", ["a4_fence_nomet_pot", "a4_fence_nomet", "a4_fence_law", "a4_got_list", "a4_fence_list", "a4_fence_nomet_rook_list", "a4_got_note", "a4_fence_down_1"],
		["a4_fence_horse", "a4_fence_horse_list", "a4_fence_nomet_rook"])
	after_the_fence("fence_nomet_list")

## What became of Fell changes nothing here, nor does a half-finished Cold Case.
func _fence_fell() -> void:
	for f in ["fell_arrested", "fell_exposed", "fell_paid", ""]:
		var q := {"case1": "done", "case2": "done", "case3": "done", "case4": "done"} if f != "" else {"case1": "active"}
		await street("x:430", DONE + ([f] if f != "" else []))
		for k in q:
			GameState.quests[k] = {"state": q[k], "step": 0, "data": {}}
		await walk(345)
		await fighting("a4_k2")
		await clear_wave("a4_k2")
		await fence_opens("fence_fell %s" % f)
		words("fence_fell %s" % f, ["a4_fence_pot", "a4_fence_law", "a4_fence_horse", "a4_fence_rook", "a4_fence_down_2"])
		after_the_fence("fence_fell %s" % f)

## The browser is closed in the middle of it.
func _closed() -> void:
	await at_fence()
	await until(func(): return rows("a4_fence_law")[0] in heard, 3000)
	check(GameState.has_flag("a4_fence_open"), "closed: everything is his before the first word")
	await close_and_load()
	heard.clear()
	check(GameState.stage == "a4_west" and room().room_id == STREET, "closed: he is back in the street (%s)" % GameState.stage)
	await frames(60)
	check(room().npcs.filter(func(n): return n.has_meta("line")).is_empty(), "closed: the line is beaten already")
	await walk(345)
	await until(func(): return came("a4_fence_down_1"), 6000)
	check(not room().active_waves.has("a4_k2"), "closed: nobody fights again")
	words("closed", ["a4_fence_pot", "a4_fence_law", "a4_fence_down_1"])
	await close_and_load()
	heard.clear()
	await frames(200)
	check(GameState.stage == "a4_pier" and not Story.busy and not room().cutscene, "closed: with the hammer in his hand: the fence is open")
	check(fence_in_picture() and GameState.has_key("rook_note"), "closed: the picture, the note")
	check(nico().held != "mallet", "closed: and no hammer")
	await out_west("closed")

## Esc at every box.
func _skipped() -> void:
	skip_boxes = true
	heard.clear()
	await start("int_diner", "south", "a4_west", FRESH)
	await until(func(): return not west().is_opening(), 1500)
	check(await quiet_moment(), "skipped: the diner")
	w.change_room(STREET, "door:diner")
	await until(func(): return room() != null and room().room_id == STREET, 300)
	check(await fighting("a4_k1", 2400), "skipped: the hammers")
	check(room().npcs.filter(func(n): return n.npc_id == "desk").is_empty(), "skipped: nobody is there twice")
	await clear_wave("a4_k1")
	await frames(200)
	await walk(345)
	check(await fighting("a4_k2"), "skipped: the line")
	await clear_wave("a4_k2")
	await fence_opens("skipped")
	after_the_fence("skipped")
	check(came("a4_got_order") and came("a4_got_note"), "skipped: he is told what he got")
	await out_west("skipped")
	skip_boxes = false

## Half a minute of hammers without a text box: SKIP leaves the same street behind, whenever it comes.
func _fence_skip() -> void:
	for after in [20, 200, 420, 700, 1100]:
		heard.clear()
		await at_fence()
		nico().equip_weapon("wood_bat", 5)
		check(await until(func(): return GameState.stage == "a4_pier" and _skip_button() != null, 9000), "fence_skip %d: SKIP is there" % after)
		await frames(after)
		var b := _skip_button()
		var t0 := room().ticks
		if b != null:
			b.pressed.emit()
			b.pressed.emit()
		check(await until(func(): return not Story.busy and not room().cutscene, 9000), "fence_skip %d: it is over" % after)
		check(b == null or room().ticks - t0 < 240, "fence_skip %d: soon (%d ticks)" % [after, room().ticks - t0])
		var moved := 0.0
		var talks := false
		for i in 150:
			moved = maxf(moved, absf(nico().position.x - 120.0))
			talks = talks or room().bubbles.any(func(q): return is_instance_valid(q) and not q.is_queued_for_deletion() and q.who == nico())
			await frames(1)
		check(moved < 1.0, "fence_skip %d: he stays at the fence, no scene walks him on (%.0f)" % [after, moved])
		check(not talks, "fence_skip %d: nobody goes on talking about the hammers" % after)
		after_the_fence("fence_skip %d" % after)
		check(nico().held == "wood_bat" and nico().held_dur == 5, "fence_skip %d: he has his bat back (%s %d)" % [after, nico().held, nico().held_dur])
		check(room().world_node.get_children().filter(func(c): return c.get_script() != null and "west_things" in str(c.get_script().resource_path)).is_empty(), "fence_skip %d: boards and light are gone" % after)
		check(room().pickups.filter(func(q): return is_instance_valid(q) and str(q.get("weapon_id")) == "mallet").is_empty() and _skip_button() == null, "fence_skip %d: no hammer lies about, no button either" % after)
		check(not SceneFlow.is_black() and SceneFlow._rect.color.a < 0.05, "fence_skip %d: the light is on" % after)
	await out_west("fence_skip")

func _skip_button() -> Node:
	for c in room().get_children():
		if c is CanvasLayer and c.has_signal("pressed") and not c.is_queued_for_deletion():
			return c
	return null

## On foot from Brickrow Lane, past Rosie's.
func _from_east() -> void:
	heard.clear()
	await start("oq_brickrow", "x:200", "a4_west")
	await walk(-10, 2400)
	await until(func(): return room() != null and room().room_id == STREET, 600)
	await frames(60)
	check(npc("tess") != null and npc("tess").held == "bat", "from_east: Tess stands before her shutter")
	await walk(700, 2400)
	check(not GameState.has_flag("a4_hammer_seen") and enemies().is_empty(), "from_east: nobody minds him before that")
	await walk(600, 900)
	check(await until(func(): return came("a4_hammer"), 1800), "from_east: the hammers")
	check(await fighting("a4_k1"), "from_east: the fight")
	# no door opens for him, and nothing else wakes up when he runs past them all to the far end of the street
	await put(1030, 222)
	room().try_door(room().door_at(nico()))
	await frames(30)
	check(room().room_id == STREET and Act4Part.short("lock oq_kettle a4_k1") in heard, "from_east: he cannot leave while they nail")
	await put(1500, 300)
	await frames(200)
	var others := enemies().filter(func(e): return e.wave_id != "a4_k1")
	check(others.is_empty(), "from_east: no patrol joins in (%s)" % [others.map(func(e): return e.enemy_id)])

## Teddy's parcel for Kettle Street: the clock runs on, the thieves come when the street has nothing else to say.
func _rush_job() -> void:
	heard.clear()
	await start("oq_brickrow", "x:200", "a4_west")
	Courier.begin({"dest": STREET, "hops": 3, "limit": 600.0})
	await walk(-10, 2400)
	await until(func(): return room() != null and room().room_id == STREET, 600)
	await until(func(): return not enemies().is_empty(), 200)
	for i in 400:                      # the thieves at the east end, if they are quick enough
		if i % 10 == 0:
			kill_all()
		await frames(1)
	if Courier.active():
		check(false, "rush_job: the parcel is delivered at the east end")
	await walk(560, 2400)
	check(await until(func(): return came("a4_hammer"), 2400), "rush_job: then the hammers")
	# another one that is due in the pause after the line
	check(await fighting("a4_k1"), "rush_job: the fight")
	Courier.begin({"dest": STREET, "hops": 3, "limit": 600.0})
	await frames(40)
	check(w.hud.timer_label.text.begins_with("NOTICES") or w.hud.timer_label.text.begins_with("PARCEL"), "rush_job: one counter at a time (%s)" % w.hud.timer_label.text)
	await clear_wave("a4_k1")
	await frames(300)
	await walk(345)
	check(await fighting("a4_k2"), "rush_job: the line")
	Courier._drop(room())              # it waits for the end of this fight, and then the thieves are here
	await clear_wave("a4_k2")
	await frames(90)
	check(not room().cutscene and not enemies().is_empty(), "rush_job: the thieves come before the scene")
	for i in 900:
		if i % 10 == 0:
			kill_all()
		await frames(1)
		if room().cutscene:
			break
	await fence_opens("rush_job")
	after_the_fence("rush_job")

## Side jobs with a fight on this street or in the diner.
func _quests() -> void:
	await street("door:diner", ["a4_hammer_seen"], {"keys": KEYS + ["coffee_sack", "egg_basket"]})
	GameState.quests["diner1"] = {"state": "active", "step": 0, "data": {}}
	GameState.quests["diner2"] = {"state": "active", "step": 0, "data": {}}
	check(await fighting("a4_k1"), "quests: the hammers")
	await put(700, 300)
	await frames(100)
	await put(1200, 300)
	await frames(100)
	check(room().active_waves.keys() == ["a4_k1"], "quests: Brightside waits its turn (%s)" % [room().active_waves.keys()])
	await clear_wave("a4_k1")
	await until(func(): return came("a4_nails_end"), 600)
	await walk(345, 2400)
	await fighting("a4_k2")
	await clear_wave("a4_k2")
	await fence_opens("quests")
	await put(640, 300)
	await frames(200)
	check(room().active_waves.has("dn_amb"), "quests: and comes when the fence is down (%s)" % [room().active_waves.keys()])
	# the last fight of the Diner War, saved in the diner: it is fought before the act begins
	await start("int_diner", "south", "a4_west", FRESH)
	GameState.quests["diner4"] = {"state": "active", "step": 0, "data": {}}
	GameState.set_flag("a4_west_seen", false)
	SaveService.save_game()
	heard.clear()
	await close_and_load()
	await frames(240)
	check(not "ACT IV" in heard and Story.busy, "quests: no card during the dinner rush")
	var both := false
	for i in 4000:
		await frames(1)
		if w.dialogue.active and w.dialogue.full_text in rows("a4_open_dot") and not enemies().is_empty():
			both = true
		if i % 20 == 0:
			for e in enemies():
				if e.hp > 0:
					fell(e)                # Gil Vance too
		if came("a4_open_dot"):
			break
	check(came("diner4_after"), "quests: the Diner War is won")
	check(came("a4_open_dot") and not both, "quests: Dot speaks when the diner is quiet")

## Relaxed, New Game+, a strong save: the street is still won and the fence still falls.
func _modes() -> void:
	for m in [{"relaxed": true, "level": 9}, {"ng": 1}, {"ng": 2, "level": 30}, {"level": 25}]:
		await street("door:diner", ["a4_band2"] if m.get("level", 0) >= 23 else [], m)
		var what := "modes %s" % [m]
		await until(func(): return came("a4_hammer"), 1800)
		check(await fighting("a4_k1"), "%s: the hammers" % what)
		await frames(120)
		check(men("a4_k1").size() >= 3, "%s: three or more (%d)" % [what, men("a4_k1").size()])
		check(west().nails.men.size() == 3 and west().nails.men.all(func(e): return is_instance_valid(e)), "%s: the three are the three" % what)
		await clear_wave("a4_k1")
		await frames(300)
		await walk(345, 2400)
		check(await fighting("a4_k2"), "%s: the line" % what)
		await clear_wave("a4_k2")
		await fence_opens(what)
