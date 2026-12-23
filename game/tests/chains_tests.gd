extends Node
## The long side-quest chains (docs/SIDE_CHAINS.md): every step of each chain played through in the real world
## scene, the gates between the steps, the storefront overlays, late-game scaling, and saves from before the chains.
## Run: godot --headless --fixed-fps 60 res://tests/chains_tests.tscn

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

func tap(a: String) -> void:
	act(a, true)
	await frames(2)
	act(a, false)
	await frames(2)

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

func at(id: String, spawn: String, flags: Array, stage: String, keys: Array = [], quests: Dictionary = {}) -> Callable:
	return func():
		for f in flags:
			GameState.set_flag(f)
			if f.begins_with("boss_"):
				GameState.bosses[f.substr(5)] = true
		for k in keys:
			GameState.give_key(k)
		for q in quests:
			var v: Array = quests[q]
			GameState.quests[q] = {"state": v[0], "step": v[1] if v.size() > 1 else 0, "data": {}}
		GameState.stage = stage
		GameState.room = id
		GameState.spawn = spawn

func enemies() -> Array:
	var out: Array = []
	for a in room().actors:
		if a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY:
			out.append(a)
	return out

func kill_all() -> void:
	for e in enemies():
		if e.hp <= 0:
			continue
		e.min_hp = 0
		e.hp = 0
		e.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1, false)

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

func has_gate(layer: String) -> bool:
	for L in room().vis.layers:
		if str(L.get("name", "")) == layer:
			return true
	return false

func save_roundtrip() -> void:
	var text := JSON.stringify(SaveService.build_payload())
	var d: Dictionary = JSON.parse_string(text)
	GameState.from_dict(d.data)

## Talks to an NPC the way the interact button does, without walking over. Lines advance on their own.
func talk(id: String) -> void:
	var n: NPC = room().find_npc(id)
	if n == null:
		check(false, "npc %s is in %s" % [id, room().room_id])
		return
	var run := func(): await Story.talk(room(), n)
	run.call()
	await frames(4)

## Picks option `choice` in the next question.
func answer(choice: int) -> bool:
	if not await until(func(): return w.dialogue.active and w.dialogue.choosing, 900):
		return false
	for k in choice:
		await tap("ui_down")
	await tap("ui_accept")
	await frames(4)
	return true

func close_menus() -> void:
	await frames(6)
	while w.top_menu() != null:
		await tap("ui_cancel")
		await frames(4)

func key_pickups(id: String) -> Array:
	var out: Array = []
	for p in room().pickups:
		if is_instance_valid(p) and p.kind == "key" and p.key_id == id and not p.collected:
			out.append(p)
	return out

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Audio.unlocked = true
	Settings.show_hints = true
	Settings.difficulty = "normal"
	var only := OS.get_environment("ONLY").split(",", false)       # ONLY=case1,case2 runs these parts alone
	for part in ["diner_data", "scaling", "diner1", "diner_ambush", "diner2", "diner3", "diner4",
			"diner4_knockout", "diner_overlays", "paint_data", "paint_offer", "paint_wall", "paint_knockout", "paint_walls_2_to_4",
			"train_data", "train1", "train2", "train3", "train3_failures", "train4", "train_knockout",
			"case_data", "case1", "case2", "case3", "case4_choices", "case3_knockout", "case4_knockout",
			"old_saves"]:
		if only.is_empty() or part in only:
			await call("test_" + part)
	print("CHAINS TESTS: %d passed, %d failed" % [passes, fails])
	get_tree().quit(fails)

# ================================================================ The Diner War (Dot)
# tess_met: Tess's reunion on Kettle Street would otherwise play first (tests/tess_tests.gd covers it)
const DINER_FLAGS := ["intro_seen", "intro_done", "met_mara", "boss_duke", "dot_meal_done", "tess_met"]

func test_diner_data() -> void:
	for q in ["diner1", "diner2", "diner3", "diner4"]:
		check(Content.quests.has(q) and str(Content.quests[q].get("giver", "")) == "dot", "quest %s, given by Dot" % q)
	check(str(Content.quests.diner2.requires) == "quest:diner1=done" and str(Content.quests.diner4.requires) == "quest:diner3=done",
		"each Diner War job waits for the one before")
	for id in ["diner1_offer", "diner1_fong", "diner1_alvarez", "diner1_return", "diner2_offer", "diner2_return", "diner3_offer",
			"diner3_pell_wait", "diner3_backdoor", "diner3_found", "diner3_pell", "diner4_offer", "diner4_start", "diner4_rush",
			"diner4_crash", "diner4_gil", "diner4_after", "pell_chat_1"]:
		check(not Content.lines(id).is_empty(), "dialogue " + id)
		for l in Content.lines(id):
			var sp := str(l[0])
			check(sp == "narrator" or Content.characters.has(sp), "speaker %s in %s is a character" % [sp, id])
	for k in ["coffee_sack", "egg_basket", "flyer_k", "flyer_b", "flyer_g", "pell_envelope", "spoon_jacket", "victory_stack"]:
		check(Content.items.has(k), "item " + k)
		var icon := str(Content.items.get(k, {}).get("icon", k))
		check(ResourceLoader.exists("res://assets/icons2/%s.png" % icon), "icon for " + k)
	check(Content.items.spoon_jacket.kind == "gear" and Content.items.victory_stack.kind == "food", "the jacket is gear, the stack is food")
	check(SpriteLib.has_pickup2("flyer"), "the flyer bundles have their own pickup art")
	check(Content.enemies.bosses.has("gil"), "Gil Vance is a boss")
	for c in ["gil", "pell"]:
		check(Content.characters.has(c), "character " + c)
		check(ResourceLoader.exists("res://assets/sprites/chars/%s.png" % c), "sprite for " + c)
		check(ResourceLoader.exists("res://assets/portraits2/%s.png" % c), "portrait for " + c)
	var diner: Dictionary = Content.shops.diner
	check("victory_stack" in diner.stock and str(diner.get("stock_if", {}).get("victory_stack", "")) == "quest:diner4=done",
		"the Victory Stack is on Dot's menu once the Diner War is won")

func test_scaling() -> void:
	GameState.reset_new_game()
	GameState.level = 1
	check(Chains.fight_tier(null, 2) == 2 and is_equal_approx(Chains.boss_hp_mult(null, 2), 1.0), "a chain fight at level 1 keeps its street tier")
	GameState.level = 20
	check(Chains.fight_tier(null, 2) == 5, "at level 20 a tier-2 chain fight steps up to tier 5")
	check(is_equal_approx(Chains.boss_hp_mult(null, 2), 2.2), "and a tier-2 chain boss gets 2.2x health")
	GameState.level = 30
	check(Chains.fight_tier(null, 2) == 5 and Chains.fight_tier(null, 6) == 6 and Chains.fight_tier(null, 8) == 6,
		"chain fights never go above tier 6")
	GameState.level = 1

func test_diner1() -> void:
	await start_world(at("int_diner", "south", DINER_FLAGS, "chain_dogs"))
	check(not Quests.available("diner1"), "the Diner War waits until the market opens")
	await start_world(at("int_diner", "south", DINER_FLAGS, "market"))
	check(Quests.available("diner1"), "after Duke, Dot has a job")
	await talk("dot")
	await until(idle, 2400)
	check(Quests.is_active("diner1") and GameState.has_flag("brightside_open"), "Dot's offer starts Supply Line and Brightside opens")
	check(Quests.step_text("diner1").ends_with("(0/2)"), "the journal counts the groceries (0/2)")
	# a second talk is Dot's usual menu
	await talk("dot")
	check(await until(func(): return w.dialogue.active and w.dialogue.choosing, 600), "while the job runs, Dot opens her usual menu")
	await answer(3)
	await close_menus()
	await until(idle, 600)
	# Fong's coffee
	await start_world(at("int_noodle", "south", DINER_FLAGS, "market", [], {"diner1": ["active", 0]}))
	await talk("fong")
	await until(idle, 2400)
	check(GameState.has_key("coffee_sack") and Quests.step("diner1") == 0, "Fong hands over the coffee")
	check(Quests.step_text("diner1").ends_with("(1/2)"), "the journal says (1/2)")
	await talk("fong")
	check(await until(func(): return w.dialogue.active and w.dialogue.choosing, 600), "once he has given it, Fong is his usual self")
	await answer(3)
	await close_menus()
	# Mrs. Alvarez's eggs
	await start_world(at("oq_brickrow", "west", DINER_FLAGS + ["brightside_open"], "market", ["coffee_sack"], {"diner1": ["active", 0]}))
	await talk("alvarez")
	await until(idle, 2400)
	check(GameState.has_key("egg_basket") and Quests.step("diner1") == 1, "Mrs. Alvarez's eggs move the job on")
	# back to Dot
	await start_world(at("int_diner", "south", DINER_FLAGS + ["brightside_open"], "market", ["coffee_sack", "egg_basket"], {"diner1": ["active", 1]}))
	var cash := GameState.cash
	await talk("dot")
	await until(idle, 2400)
	check(Quests.state("diner1") == "done", "Dot takes the groceries: Supply Line is done")
	check(not GameState.has_key("coffee_sack") and not GameState.has_key("egg_basket"), "the groceries are handed over")
	check(GameState.cash >= cash + 40, "Supply Line pays $40")

func test_diner_ambush() -> void:
	await start_world(at("oq_kettle", "door:diner", DINER_FLAGS + ["brightside_open"], "market", ["coffee_sack", "egg_basket"], {"diner1": ["active", 1]}))
	room().player.position = Vector2(620, 290)
	check(await until(func(): return enemies().size() >= 3, 400), "Brightside's street team jumps Nico on Kettle Street with the groceries")
	check(room().exits_locked, "the street is locked for the ambush")
	await fight_until(func(): return enemies().is_empty() and not room().exits_locked, 1500)
	check(not room().exits_locked, "the street opens once the team is down")
	check(GameState.has_key("coffee_sack") and GameState.has_key("egg_basket"), "Nico keeps the groceries")

func test_diner2() -> void:
	var flags := DINER_FLAGS + ["brightside_open"]
	await start_world(at("int_diner", "south", flags, "market", [], {"diner1": ["done"]}))
	await talk("dot")
	await until(idle, 2400)
	check(Quests.is_active("diner2"), "Bad Press starts at the Lucky Spoon")
	# Kettle Street's flyer captain drops a bundle
	await start_world(at("oq_kettle", "door:diner", flags, "market", [], {"diner1": ["done"], "diner2": ["active", 0]}))
	room().player.position = Vector2(1160, 290)
	check(await until(func(): return enemies().size() >= 3, 400), "a Brightside street team on Kettle Street")
	var captain := false
	for e in enemies():
		if e.display_name == "Flyer Captain":
			captain = true
	check(captain, "led by a Flyer Captain")
	await fight_until(func(): return enemies().is_empty(), 1500)
	check(await until(func(): return not key_pickups("flyer_k").is_empty() or GameState.has_key("flyer_k"), 300), "the captain drops the flyers")
	for p in key_pickups("flyer_k"):
		room().player.position = p.position
	check(await until(func(): return GameState.has_key("flyer_k"), 300), "Nico picks up the bundle")
	check(Quests.step("diner2") == 0 and Quests.step_text("diner2").ends_with("(1/3)"), "the journal counts the flyers (1/3)")
	# the other two streets: the waves are there until their bundle is taken
	await start_world(at("oq_brickrow", "west", flags, "market", ["flyer_k"], {"diner1": ["done"], "diner2": ["active", 0]}))
	var on := []
	for wv in room().enc.get("waves", []):
		if GameState.check(str(wv.get("requires", ""))):
			on.append(wv.id)
	check("fly_b" in on, "Brickrow Lane has its flyer team")
	GameState.give_key("flyer_b")
	Quests.on_key_item("flyer_b")
	check(not GameState.check(str(_wave("oq_brickrow", "fly_b").get("requires", ""))), "and loses it once the bundle is taken")
	GameState.give_key("flyer_g")
	Quests.on_key_item("flyer_g")
	check(Quests.step("diner2") == 1, "three bundles: back to Dot")
	await start_world(at("int_diner", "south", flags, "market", ["flyer_k", "flyer_b", "flyer_g"], {"diner1": ["done"], "diner2": ["active", 1]}))
	await talk("dot")
	await until(idle, 2400)
	check(Quests.state("diner2") == "done" and not GameState.has_key("flyer_g"), "Bad Press is done and the flyers are binned")

func _wave(rid: String, wid: String) -> Dictionary:
	for wv in Content.encounters.get(rid, {}).get("waves", []):
		if str(wv.get("id", "")) == wid:
			return wv
	return {}

func test_diner3() -> void:
	var flags := DINER_FLAGS + ["brightside_open"]
	var done := {"diner1": ["done"], "diner2": ["done"]}
	await start_world(at("int_diner", "south", flags, "market", [], done))
	check(room().find_npc("pell") == null, "no inspector before the job")
	await talk("dot")
	await until(idle, 2400)
	check(Quests.is_active("diner3"), "The Inspector starts")
	var pell: NPC = room().find_npc("pell")
	check(pell != null and pell.talkable, "Inspector Pell is at the counter and can be talked to")
	await talk("pell")
	await until(idle, 1200)
	check(Quests.step("diner3") == 0, "without proof, Pell just sniffs")
	# Brightside's back office on Brickrow Lane
	var active := done.duplicate()
	active["diner3"] = ["active", 0]
	await start_world(at("oq_brickrow", "west", flags, "market", [], active))
	room().player.position = Vector2(1070, 290)
	check(await until(func(): return Story.busy, 300), "the back office scene starts at the old Bell Mart")
	check(await until(func(): return enemies().size() >= 3, 1500), "Brightside's night crew")
	var manager := false
	for e in enemies():
		if e.display_name == "Night Manager":
			manager = true
	check(manager, "with a Night Manager")
	check(await fight_until(func(): return GameState.has_key("pell_envelope"), 2500), "the envelope is in the office")
	await until(idle, 2400)
	check(Quests.step("diner3") == 1, "The Inspector moves on to Pell")
	check(not GameState.check(str(_event("oq_brickrow", "dn_backdoor").get("requires", ""))), "the back office does not replay")
	# back to Pell
	active["diner3"] = ["active", 1]
	await start_world(at("int_diner", "south", flags, "market", ["pell_envelope"], active))
	await talk("pell")
	await until(idle, 2400)
	check(Quests.state("diner3") == "done" and GameState.has_flag("pell_flipped"), "Pell folds: The Inspector is done")
	check(not GameState.has_key("pell_envelope"), "Pell keeps the envelope")
	check(await until(func(): return room().find_npc("pell") == null, 900), "Pell walks out")

func _event(rid: String, eid: String) -> Dictionary:
	for e in Content.encounters.get(rid, {}).get("events", []):
		if str(e.get("id", "")) == eid:
			return e
	return {}

func test_diner4() -> void:
	var flags := DINER_FLAGS + ["brightside_open", "pell_flipped"]
	var done := {"diner1": ["done"], "diner2": ["done"], "diner3": ["done"]}
	await start_world(at("int_diner", "south", flags, "market", [], done))
	await talk("dot")
	check(await answer(1), "Dot asks if Nico is staying for the rush")
	check(await until(func(): return w.dialogue.active and w.dialogue.choosing, 600), "'Not yet' goes on to Dot's usual menu")
	await answer(3)
	await close_menus()
	await until(idle, 600)
	check(Quests.state("diner4") != "active", "'Not yet' does not start the job")
	await talk("dot")
	check(await answer(0), "asked again")
	await until(func(): return Quests.is_active("diner4"), 1200)
	check(Quests.is_active("diner4"), "'I'll be here' starts Grand Opening")
	check(Story.can_retry_here(room()), "a knockout during the rush retries in the diner")
	check(await until(func(): return Story.busy, 600), "the dinner rush starts")
	check(await until(func(): return room().find_npc("gil") != null, 2400), "Gil Vance watches from the door")
	check(await fight_until(func(): return room().boss_active, 4000), "two crews, then Gil's boss bar")
	var gil: Enemy = room().boss_actors[0] if not room().boss_actors.is_empty() else null
	check(gil != null and gil.enemy_id == "gil", "Gil Vance fights")
	var gil_hp: int = gil.max_hp if gil else 0
	check(room().find_npc("gil") == null, "the Gil who watched is gone once the fighting Gil is in")
	check(room().exits_locked, "nobody leaves until Gil is down")
	check(await fight_until(func(): return GameState.has_flag("brightside_closed"), 4000), "Gil goes down")
	await until(idle, 3000)
	check(Quests.state("diner4") == "done", "Grand Opening is done")
	check("spoon_jacket" in GameState.gear, "Dot gives Nico her opening-day jacket")
	check(not room().boss_active and not room().exits_locked, "boss bar gone and the diner open again")
	check(not Story.can_retry_here(room()), "the diner is a safe room again")
	check(GameState.check(str(Content.shops.diner.stock_if.victory_stack)), "the Victory Stack is on the menu")
	save_roundtrip()
	check(Quests.state("diner4") == "done" and GameState.has_flag("brightside_closed") and "spoon_jacket" in GameState.gear,
		"the win survives a save")
	# the late version: a level 20 Nico gets a tougher Gil
	await start_world(func():
		at("int_diner", "south", flags, "rooftops", [], done.merged({"diner4": ["active", 0]})).call()
		GameState.level = 20)
	check(await fight_until(func(): return room().boss_active, 4000), "the late rush reaches Gil")
	var gil2: Enemy = room().boss_actors[0] if not room().boss_actors.is_empty() else null
	check(gil2 != null and gil_hp > 0 and gil2.max_hp > gil_hp * 2.0, "a late Gil has more than twice the health (%d vs %d)" % [gil2.max_hp if gil2 else 0, gil_hp])
	await fight_until(func(): return GameState.has_flag("brightside_closed"), 4000)
	await until(idle, 3000)

func test_diner4_knockout() -> void:
	var flags := DINER_FLAGS + ["brightside_open", "pell_flipped"]
	var active := {"diner1": ["done"], "diner2": ["done"], "diner3": ["done"], "diner4": ["active", 0]}
	# getting up right there restarts the rush
	await start_world(at("int_diner", "south", flags, "market", [], active))
	check(await until(func(): return enemies().size() >= 3, 2400), "the rush is on")
	w.retry_here(0)
	await frames(90)
	check(Quests.is_active("diner4"), "retrying keeps Grand Opening going")
	check(await until(func(): return Story.busy and room().find_npc("gil") != null, 2400), "and the rush starts over")
	# waking up at the diner ends the night; Dot asks again
	await until(func(): return enemies().size() >= 3, 2400)
	GameState.hub_room = "int_diner"
	w.respawn_at_hub(0)
	await frames(120)
	check(Quests.state("diner4") == "failed", "waking up at the hub loses the night")
	check(not Story.busy and enemies().is_empty() and room().find_npc("gil") == null, "and the diner is calm: no brawl on waking up")
	await talk("dot")
	check(await answer(0), "Dot asks again")
	check(await until(func(): return Quests.is_active("diner4") and Story.busy, 1200), "and the rush can be fought again")
	await fight_until(func(): return GameState.has_flag("brightside_closed"), 5000)
	await until(idle, 3000)
	check(Quests.state("diner4") == "done", "a second try can still win it")

func test_diner_overlays() -> void:
	await start_world(at("oq_brickrow", "west", DINER_FLAGS, "market"))
	check(has_gate("brightside_open") and has_gate("brightside_shut"), "Brickrow Lane has both Brightside layers")
	check(not gate_visible("brightside_open") and not gate_visible("brightside_shut"), "the Bell Mart is boarded up before the Diner War")
	await start_world(at("oq_brickrow", "west", DINER_FLAGS + ["brightside_open"], "market"))
	check(gate_visible("brightside_open") and not gate_visible("brightside_shut"), "the Brightside Grill is open during the Diner War")
	await start_world(at("oq_brickrow", "west", DINER_FLAGS + ["brightside_open", "brightside_closed"], "market"))
	check(not gate_visible("brightside_open") and gate_visible("brightside_shut"), "and shut after it")

# ================================================================ older saves
func test_old_saves() -> void:
	for name in ["save_market", "save_neon", "save_underline", "save_final"]:
		var f := FileAccess.open("res://tests/fixtures/saves_1_3/%s.json" % name, FileAccess.READ)
		var d: Dictionary = JSON.parse_string(f.get_as_text())
		GameState.reset_new_game()
		GameState.from_dict(d.data)
		for q in ["diner1", "diner2", "diner3", "diner4"]:
			check(Quests.state(q) == "inactive", "%s: %s has not started" % [name, q])
		check(not GameState.has_flag("brightside_open"), "%s: the Bell Mart is still boarded up" % name)
		check(Quests.available("diner1") == GameState.check("boss_duke & stage>=market"), "%s: Supply Line is offered once past Duke" % name)
		for q in ["paint1", "paint2", "paint3", "paint4"]:
			check(Quests.state(q) == "inactive", "%s: %s has not started" % [name, q])
		check(Quests.available("paint1") == GameState.check("quest:mural=done & boss_otto"), "%s: Iron Hearts is offered after Wet Paint and Otto" % name)
		for q in ["train1", "train2", "train3", "train4"]:
			check(Quests.state(q) == "inactive", "%s: %s has not started" % [name, q])
		check(Quests.available("train1") == GameState.check("quest:punch=done"), "%s: Dead Man's Handle is offered after Last Train Home" % name)
		for q in ["case1", "case2", "case3", "case4"]:
			check(Quests.state(q) == "inactive", "%s: %s has not started" % [name, q])
		check(Quests.available("case1") == GameState.has_flag("game_complete"), "%s: the Fish Hall Fire is offered after the ending" % name)

# ================================================================ Bellwether in Colour (Kiki)
const PAINT_ROOMS := {"paint1": "iy_foundry", "paint2": "nm_arcade", "paint3": "fr_dockgate", "paint4": "ul_station"}
const PAINT_AT := {"paint1": 1120.0, "paint2": 980.0, "paint3": 720.0, "paint4": 620.0}

func _kiki_flags() -> Array:
	return ["intro_seen", "intro_done", "met_mara", "boss_duke", "met_jett", "boss_pikes", "act1_done", "act2_started", "rescued_gus",
		"boss_otto", "arcade_backroom", "boss_jett", "setback_seen", "setback_fought", "act3_started", "ul_entered", "ul_mid_seen",
		"kowal_intro_seen", "boss_kowal", "alliance", "boss_sabine", "tess_met", "tess_list_done", "tess_neon_done", "tess_roof_done",
		"tess_raid_done", "mural_seen", "dot_meal_done"]

func _set_boss(b: String) -> void:
	GameState.set_flag("boss_" + b)
	GameState.bosses[b] = true

func test_paint_data() -> void:
	for q in PAINT_ROOMS:
		check(Content.quests.has(q) and str(Content.quests[q].get("giver", "")) == "kiki", "%s is one of Kiki's jobs" % q)
		check(Content.quests.get(q, {}).get("steps", []).size() == 2, "%s: get the paint, hold the wall" % q)
		check(not _event(PAINT_ROOMS[q], "pt_wall" + q.right(1)).is_empty(), "%s: Kiki's wall is in %s" % [q, PAINT_ROOMS[q]])
		check(Content.items.has(str(Chains.PAINT[q].item)), "%s: %s is an item" % [q, Chains.PAINT[q].item])
		check(Content.lines(q + "_offer").size() > 0 and Content.lines(q + "_fetch").size() > 0 and Content.lines(q + "_done").size() > 0,
			"%s: offer, fetch and finish lines" % q)
	check(str(Content.items.get("paint_jacket", {}).get("kind", "")) == "gear", "Kiki's Paint Jacket is gear")
	check(str(Content.quests.paint4.reward.get("gear", "")) == "paint_jacket", "the last wall pays the jacket")
	GameState.reset_new_game()
	check(not Quests.available("paint1"), "no Bellwether in Colour before Wet Paint")
	GameState.quests["mural"] = {"state": "done", "step": 0, "data": {}}
	check(not Quests.available("paint1"), "Iron Hearts waits for Otto")
	_set_boss("otto")
	check(Quests.available("paint1") and not Quests.available("paint2"), "Iron Hearts first")
	GameState.quests["paint1"] = {"state": "done", "step": 1, "data": {}}
	check(not Quests.available("paint2"), "Never Sleeps waits for Jett")
	_set_boss("jett")
	check(Quests.available("paint2"), "then Never Sleeps")
	GameState.quests["paint2"] = {"state": "done", "step": 1, "data": {}}
	_set_boss("kowal")
	check(not Quests.available("paint3"), "Not For Sale waits for Sabine")
	_set_boss("sabine")
	check(Quests.available("paint3"), "then Not For Sale")
	GameState.quests["paint3"] = {"state": "done", "step": 1, "data": {}}
	check(Quests.available("paint4"), "then Still Running")
	GameState.quests["paint4"] = {"state": "active", "step": 1, "data": {"paint": 420}}
	check(Quests.step_text("paint4").ends_with("(mural 42%)"), "the journal shows how far the wall got: " + Quests.step_text("paint4"))

func test_paint_offer() -> void:
	await start_world(at("cm_gate", "west", _kiki_flags(), "warehouse", [], {"mural": ["done"]}))
	await talk("kiki")
	await until(idle, 1500)
	check(Quests.is_active("paint1") and Quests.step("paint1") == 0, "Kiki wants a wall in every district: Iron Hearts")
	await talk("kiki")
	await until(idle, 900)
	check(Quests.step("paint1") == 0 and not GameState.has_key("furnace_orange"), "she sends Nico to Hank for the paint")
	await start_world(at("int_canteen", "south", _kiki_flags(), "warehouse", [], {"mural": ["done"], "paint1": ["active", 0]}))
	await talk("hank")
	await until(idle, 1500)
	check(GameState.has_key("furnace_orange") and Quests.step("paint1") == 1, "Hank's furnace orange")
	await talk("hank")
	check(await until(func(): return w.dialogue.active and w.dialogue.choosing, 900), "after that, Hank's counter as usual")
	await answer(3)
	await close_menus()
	await until(idle, 600)
	# Marv: the high-score case gets his attention first
	var q2 := {"mural": ["done"], "paint1": ["done"], "paint2": ["active", 0], "score": ["active", 0]}
	await start_world(at("int_arcade", "south", _kiki_flags(), "warehouse", [], q2))
	await talk("marv")
	await until(idle, 1500)
	check(GameState.has_key("arcade_log") and not GameState.has_key("uv_lamps"), "Marv answers the high-score case first")
	await talk("marv")
	await until(idle, 1500)
	check(GameState.has_key("uv_lamps") and Quests.step("paint2") == 1, "then hands over the Glow Golf lamps")
	var q3 := {"mural": ["done"], "paint1": ["done"], "paint2": ["done"], "paint3": ["active", 0]}
	await start_world(at("int_bait", "south", _kiki_flags(), "warehouse", [], q3))
	await talk("gus")
	await until(idle, 1500)
	check(GameState.has_key("marine_paint") and Quests.step("paint3") == 1, "Gus's marine paint")
	var q4 := {"mural": ["done"], "paint1": ["done"], "paint2": ["done"], "paint3": ["done"], "paint4": ["active", 0]}
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], q4))
	room().player.position = Vector2(400, 290)
	check(room().find_npc("kiki") == null, "no Kiki on the platform before Otis's photo")
	await talk("otis")
	await until(idle, 1500)
	check(GameState.has_key("line_photo") and Quests.step("paint4") == 1, "Otis's photo from 1931")
	var k: NPC = room().find_npc("kiki")
	check(k != null and k.position.x > room().cam_right() - 40.0, "Kiki comes down to meet Nico, from off-screen")
	check(await until(func(): return k != null and is_instance_valid(k) and absf(k.position.x - Chains._paint_x("paint4", 0.0)) < 4.0, 900),
		"and walks to the CLOSED bay")

## The unfinished mural, shown as far as Kiki got.
func _strips_shown(qid: String) -> bool:
	for L in room().vis.layers:
		if str(L.get("name", "")) == "mural_" + qid:
			var node: Node2D = L.node
			var spr := node.get_child(node.get_child_count() - 1) as Sprite2D
			return node.visible and spr.material is ShaderMaterial and float(spr.material.get_shader_parameter("reach")) > 0.0
	return false

func _clear_waves() -> void:
	for wv in room().enc.get("waves", []):
		room().waves_done[wv.id] = true

func _taggers() -> Array:
	return enemies().filter(func(e): return e.seek_spot != Vector2.INF)

func test_paint_wall() -> void:
	var q := {"mural": ["done"], "paint1": ["active", 1]}
	await start_world(at("iy_foundry", "west", _kiki_flags(), "warehouse", ["furnace_orange"], q))
	var kiki: NPC = room().find_npc("kiki")
	check(kiki != null and absf(kiki.position.x - Chains._paint_x("paint1", 0.0)) < 4.0, "Kiki waits at Bay 2 with her rollers")
	check(has_gate("mural_paint1") and not gate_visible("mural_paint1"), "Bay 2 is still bare")
	_clear_waves()
	var cash := GameState.cash
	room().player.position = Vector2(PAINT_AT.paint1, 290)
	check(await until(func(): return Chains.paint_running == "paint1", 1500), "Kiki starts painting")
	check(room().exits_locked, "nobody leaves while she paints")
	check(w.hud.timer_label.text.begins_with("MURAL"), "the HUD shows the mural meter: " + w.hud.timer_label.text)
	get_tree().paused = true      # as any menu does
	var before := Chains._paint_pct("paint1")
	for i in 120:
		await get_tree().physics_frame
	check(is_equal_approx(Chains._paint_pct("paint1"), before) and _taggers().is_empty(), "while a menu is open nobody paints and nobody comes (%.3f, %.3f)" % [before, Chains._paint_pct("paint1")])
	get_tree().paused = false
	check(await until(func(): return not _taggers().is_empty(), 300), "the first of the Yard Boys heads straight for the wall")
	var tg: Enemy = _taggers()[0] if not _taggers().is_empty() else null
	check(tg != null and tg.tier >= 3, "the Foundry crew is at least tier 3")
	check(await until(func(): return tg != null and is_instance_valid(tg) and tg.seek_spot != Vector2.INF and tg.position.distance_to(tg.seek_spot) < 8.0, 1200),
		"left alone, the tagger walks right up to Kiki")
	await frames(2)
	var p0 := Chains._paint_pct("paint1")
	await frames(90)
	check(is_equal_approx(Chains._paint_pct("paint1"), p0), "with a tagger at the wall, the brush stops (%.3f)" % p0)
	check("Kiki" in w.hud.timer_label.text, "and the meter says why: " + w.hud.timer_label.text)
	tg.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60}, 0.0, 1, false)
	check(tg.seek_spot == Vector2.INF, "a hit pulls the tagger off the wall; now he fights Nico")
	check(await fight_until(func(): return Quests.state("paint1") == "done", 7000), "Kiki finishes Iron Hearts")
	await until(idle, 2400)
	check(not GameState.has_key("furnace_orange"), "the paint is on the wall now")
	check(gate_visible("mural_paint1"), "IRON HEARTS is on Bay 2")
	check(not _strips_shown("paint1"), "nothing half-painted is left")
	check(not room().exits_locked and w.hud.timer_label.text == "", "exits open, meter gone")
	check(GameState.cash >= cash + 70, "Kiki pays $70")
	check(await until(func(): return room().find_npc("kiki") == null, 900), "Kiki heads off to the next district")
	save_roundtrip()
	check(Quests.state("paint1") == "done", "the wall survives a save")
	await start_world(at("iy_foundry", "west", _kiki_flags(), "warehouse", [], {"mural": ["done"], "paint1": ["done"]}))
	check(gate_visible("mural_paint1") and room().find_npc("kiki") == null, "a later visit: the mural, and no Kiki")

func _kill_free() -> void:
	for e in enemies():
		if not e.hold:
			e.min_hp = 0
			e.hp = 0
			e.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1, false)

func test_paint_knockout() -> void:
	var q := {"mural": ["done"], "paint1": ["active", 1]}
	await start_world(at("iy_foundry", "west", _kiki_flags(), "warehouse", ["furnace_orange"], q))
	_clear_waves()
	room().player.position = Vector2(PAINT_AT.paint1, 290)
	await until(func(): return Chains.paint_running == "paint1", 1500)
	# nobody up: full speed
	for i in 30:
		_kill_free()
		await frames(1)
	var a0 := Chains._paint_pct("paint1")
	for i in 120:
		_kill_free()
		await frames(1)
	var clean := Chains._paint_pct("paint1") - a0
	check(clean > 0.035 and clean < 0.055, "a clear street paints at full speed (%.3f in 2 s)" % clean)
	# three of them up, none near her: half speed
	var held: Array = []
	for i in 3:
		var e: Enemy = room().spawn_enemy("yard_brawler", Vector2(980.0 - i * 24.0, 300.0 - i * 10.0), {"tier": 3})
		e.hold = true
		held.append(e)
	var b0 := Chains._paint_pct("paint1")
	for i in 120:
		_kill_free()
		await frames(1)
	var crowd := Chains._paint_pct("paint1") - b0
	check(crowd > clean * 0.35 and crowd < clean * 0.65, "a crowd slows her to half speed (%.3f)" % crowd)
	check("too many" in w.hud.timer_label.text, "and the meter says so: " + w.hud.timer_label.text)
	for e in held:
		e.hold = false
	# knocked out at the wall, getting up right there
	var kept := Chains._paint_pct("paint1")
	w.retry_here(0)
	await frames(90)
	check(Quests.is_active("paint1") and Quests.step("paint1") == 1, "a knockout does not end the job")
	check(Chains.paint_running == "" and w.hud.timer_label.text == "", "the meter stops")
	check(absf(Chains._paint_pct("paint1") - kept) < 0.02, "what she painted stays painted (%.2f)" % kept)
	check(room().find_npc("kiki") != null, "Kiki is still at Bay 2")
	check(_strips_shown("paint1"), "the wall shows as far as she got")
	check(Quests.step_text("paint1").contains("mural"), "the journal too: " + Quests.step_text("paint1"))
	_clear_waves()
	room().player.position = Vector2(PAINT_AT.paint1, 290)
	check(await until(func(): return Chains.paint_running == "paint1", 1500), "walking back up starts take two")
	check(Chains._paint_pct("paint1") >= kept - 0.02, "from where she left off")
	# waking up at the hub instead: the job and the paint are both still there
	GameState.hub_room = "int_diner"
	w.respawn_at_hub(0)
	await frames(120)
	check(Quests.is_active("paint1") and Chains._paint_pct("paint1") >= kept - 0.02, "waking up at the hub keeps the job and the paint")
	check(not Story.busy and Chains.paint_running == "", "and nothing is left running")

func test_paint_walls_2_to_4() -> void:
	var done := {"mural": ["done"]}
	for q in ["paint2", "paint3", "paint4"]:
		var qs := done.duplicate()
		qs[q] = ["active", 1]
		var item := str(Chains.PAINT[q].item)
		await start_world(func():
			at(PAINT_ROOMS[q], "west", _kiki_flags(), "warehouse", [item], qs).call()
			GameState.quests[q].data["paint"] = 900)
		check(room().find_npc("kiki") != null, "%s: Kiki is at the wall" % q)
		check(_strips_shown(q), "%s: the wall shows the 90%% she already painted" % q)
		_clear_waves()
		room().player.position = Vector2(PAINT_AT[q], 290)
		check(await until(func(): return Chains.paint_running == q, 1500), "%s: she picks up where she left off" % q)
		if q == "paint4":
			check(room().find_npc("otis") != null, "Otis is on the platform")
		check(await fight_until(func(): return Quests.state(q) == "done", 5000), "%s: the wall is finished" % q)
		await until(idle, 2400)
		check(gate_visible("mural_" + q) and not GameState.has_key(item), "%s: the mural is up" % q)
		if q == "paint4":
			var otis: NPC = room().find_npc("otis")
			check(otis != null and absf(otis.position.x - (Chains._paint_x("paint4", 1.0) - 70.0)) < 6.0, "Otis comes down the platform to see it")
			check("paint_jacket" in GameState.gear, "Kiki gives Nico her paint jacket")
		done[q] = ["done"]
	save_roundtrip()
	for q in ["paint2", "paint3", "paint4"]:
		check(Quests.state(q) == "done", "%s survives a save" % q)

# ================================================================ The Last Run (Otis)
func _otis_q(extra: Dictionary) -> Dictionary:
	var q := {"mural": ["done"], "punch": ["done"]}
	q.merge(extra, true)
	return q

func _train_layer() -> Dictionary:
	for L in room().vis.layers:
		if str(L.get("name", "")) == "tunnel":
			return L
	return {}

func test_train_data() -> void:
	var prev := ""
	for q in ["train1", "train2", "train3", "train4"]:
		var d: Dictionary = Content.quests.get(q, {})
		check(not d.is_empty() and str(d.get("giver", "")) == "otis", "%s is one of Otis's jobs" % q)
		if prev != "":
			check(str(d.get("requires", "")) == "quest:%s=done" % prev, "%s follows %s" % [q, prev])
		prev = q
	check(str(Content.quests.train1.requires) == "quest:punch=done", "the chain opens after Last Train Home")
	check(str(Content.quests.train4.reward.get("gear", "")) == "motorman_gloves", "the last run pays Otis's gloves")
	var g: Dictionary = Content.item("motorman_gloves")
	check(str(g.get("kind", "")) == "gear" and int(g.bonus.get("atk", 0)) == 3 and int(g.bonus.get("agi", 0)) == 1, "Motorman's Gloves: ATK +3, AGI +1")
	check(str(Content.item("deadman_handle").get("kind", "")) == "key", "the dead man's handle is a key item")
	check(FileAccess.file_exists("res://assets/pickups2/deadman_handle.png"), "the handle has its own ground pickup art")
	var b: Dictionary = Content.enemies.bosses.get("lutz", {})
	check(str(b.get("script", "")) == "heavy" and str(b.get("sprite", "")) == "lutz", "Rail Dog Lutz fights as a heavy")
	var rd: Dictionary = Content.room("ul_train")
	check(bool(rd.get("scene", false)) and rd.get("exits", {}).is_empty() and rd.get("doors", []).is_empty(), "Number 9 is a scene-only room with no exits")
	var reachable := false
	for rid in Content.rooms:
		for side in Content.rooms[rid].get("exits", {}):
			if str(Content.rooms[rid].exits[side].get("to", "")) == "ul_train":
				reachable = true
		for dd in Content.rooms[rid].get("doors", []):
			if str(dd.get("to", "")) == "ul_train":
				reachable = true
	check(not reachable, "no street or door leads onto Number 9")

func test_train1() -> void:
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], _otis_q({})))
	check(Quests.available("train1"), "Dead Man's Handle is on offer")
	await talk("otis")
	await until(idle, 900)
	check(Quests.is_active("train1"), "Otis asks for his handle")
	await talk("otis")
	await until(idle, 900)
	check(Quests.is_active("train1") and Quests.step("train1") == 0, "without the handle he just reminds Nico")
	# Digger Vos in Service Tunnel 3
	await start_world(at("ul_tunnel", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["active"]})))
	room().player.position = Vector2(1330, 290)
	check(await until(func(): return room().active_waves.has("tr_vos"), 600), "Digger Vos's crew comes out past the work cart")
	await until(func(): return enemies().size() >= 3, 400)
	var vos: Enemy = null
	for e in enemies():
		if e.display_name == "Digger Vos":
			vos = e
	check(vos != null and vos.drops.size() == 1 and str(vos.drops[0].get("key", "")) == "deadman_handle", "Digger Vos carries the handle")
	check(room().exits_locked, "and the tunnel is locked while he's up")
	await fight_until(func(): return enemies().is_empty() and not room().active_waves.has("tr_vos"), 2400)
	await until(func(): return not key_pickups("deadman_handle").is_empty(), 120)
	var pk: Array = key_pickups("deadman_handle")
	check(pk.size() == 1, "the handle drops where he falls")
	if pk.size() == 1:
		room().player.position = pk[0].position
	check(await until(func(): return GameState.has_key("deadman_handle"), 300), "Nico picks it up")
	check(Quests.step_text("train1") != "", "the journal follows along")
	# back to Otis
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", ["deadman_handle"], _otis_q({"train1": ["active"]})))
	await talk("otis")
	await until(idle, 900)
	check(Quests.state("train1") == "done" and not GameState.has_key("deadman_handle"), "Otis takes his handle back")

func test_train2() -> void:
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"]})))
	await talk("otis")
	await until(idle, 900)
	check(Quests.is_active("train2") and Quests.step("train2") == 0, "Juice: Otis needs the line powered")
	# Gus knows the panel
	await start_world(at("int_bait", "south", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["active"]})))
	await talk("gus")
	await until(idle, 900)
	check(Quests.step("train2") == 1, "Gus names breaker 4-C")
	await close_menus()
	check(w.top_menu() == null, "talking to Gus about the breaker does not open his shop")
	# the copper crew at Switch House 4
	await start_world(at("int_switch", "south", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["active", 1]})))
	check(await until(func(): return not enemies().is_empty(), 900), "the copper crew is waiting in Switch House 4")
	var named := true
	for e in enemies():
		named = named and e.display_name == "Copper Crew"
	check(named, "they're the Copper Crew")
	check(await fight_until(func(): return Quests.step("train2") == 2, 3000), "with them gone, Nico throws breaker 4-C")
	await until(idle, 900)
	check(not room().exits_locked, "the switch house opens up again")
	# and tells Otis
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["active", 2]})))
	await talk("otis")
	await until(idle, 900)
	check(Quests.state("train2") == "done", "Otis feels the rail come alive")

func _escort() -> NPC:
	var o: NPC = room().find_npc("otis")
	return o if o != null and o.escort else null

## Moves Nico (and Otis behind him) along the tunnel, clearing each fight on the way.
func _walk_otis_to(x: float) -> void:
	var o := _escort()
	room().player.position = Vector2(x, 290)
	if o:
		o.position = Vector2(x - 30.0, 284)
	await frames(10)

func test_train3() -> void:
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["done"]})))
	await talk("otis")
	check(await answer(0), "Otis asks Nico to walk the line with him")
	await until(idle, 900)
	check(Quests.is_active("train3"), "Walk the Line is under way")
	var o := _escort()
	check(o != null and o.team == Actor.TEAM_PLAYER and o.follow_target == room().player, "Otis follows Nico as an escort")
	w.change_room("ul_tunnel", "west")
	await frames(60)
	await until(func(): return room().room_id == "ul_tunnel" and not w.transitioning, 300)
	check(_escort() != null, "he comes along into Service Tunnel 3")
	check(room().waves_done.has("utr"), "the usual Mole patrol stays away on the walk")
	for k in [[430.0, 1], [1010.0, 2], [1490.0, 3]]:
		await _walk_otis_to(k[0])
		check(await until(func(): return not enemies().is_empty(), 900), "stop %d: Moles come for Otis" % k[1])
		if k[1] == 2:
			check(_escort() != null and _escort().mode == "idle", "at the fallen tie he stops to shift it")
		check(await fight_until(func(): return enemies().is_empty() and idle(), 2400), "stop %d: cleared" % k[1])
		check(_escort() != null and _escort().mode == "follow", "stop %d: and he walks on" % k[1])
		o = _escort()
		if o:
			o.hp = o.max_hp
	await _walk_otis_to(1810.0)
	check(await until(func(): return Quests.state("train3") == "done", 1500), "at the vault siding: there's Number 9")
	await until(idle, 900)
	check(await until(func(): return room().find_npc("otis") == null, 900), "Otis heads back to his platform")

func test_train3_failures() -> void:
	# Otis knocked down on the walk
	await start_world(at("ul_tunnel", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["done"], "train3": ["active"]})))
	var o := _escort()
	check(o != null, "an escort Otis is with Nico on a walk in progress")
	if o:
		o.min_hp = 0
		o.hp = 0
		o.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 60}, 0.0, 1, false)
	check(await until(func(): return Quests.state("train3") == "failed", 600), "Otis going down ends the walk")
	await until(idle, 900)
	check(room().find_npc("otis") == null, "and he goes home")
	# he asks again from the platform
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["done"], "train3": ["failed"]})))
	check(room().find_npc("otis") != null, "Otis is back on the platform")
	await talk("otis")
	check(await answer(0), "and asks to try again")
	await until(idle, 900)
	check(Quests.is_active("train3") and _escort() != null, "the walk starts over")
	# leaving the line
	w.change_room("nm_rooftops", "east")
	await frames(60)
	await until(func(): return room().room_id == "nm_rooftops" and not w.transitioning, 300)
	check(Quests.state("train3") == "failed" and room().find_npc("otis") == null, "walking off the line sends Otis home")
	# knocked out with him
	await start_world(at("ul_tunnel", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["done"], "train3": ["active"]})))
	GameState.hub_room = "int_diner"
	w.respawn_at_hub(0)
	await frames(120)
	check(Quests.state("train3") == "failed", "a knockout on the walk ends it too")

## Rides Number 9 to the end: walks Nico through the cars and clears each fight.
func _ride(done: Callable, max_frames: int = 9000) -> bool:
	var i := 0
	while i < max_frames and not done.call():
		if room().room_id == "ul_train" and not room().cutscene and not w.dialogue.active:
			if enemies().is_empty():
				room().player.position = Vector2(minf(room().player.position.x + 120.0, 1180.0), 290)
			else:
				kill_all()
		await frames(5)
		i += 5
	return done.call()

func test_train4() -> void:
	var q := _otis_q({"train1": ["done"], "train2": ["done"], "train3": ["done"]})
	await start_world(at("ul_station", "west", _kiki_flags(), "warehouse", [], q))
	await talk("otis")
	check(await answer(0), "Otis asks Nico aboard")
	check(await until(func(): return room().room_id == "ul_train" and not w.transitioning, 600), "Number 9 leaves Kessler St. Station")
	check(Quests.is_active("train4"), "The Last Run is under way")
	await until(func(): return not room().cutscene and idle(), 900)
	var cab: NPC = room().find_npc("otis")
	check(cab != null and cab.position.x > 1380.0, "Otis drives from the cab")
	var L := _train_layer()
	check(not L.is_empty() and float(L.get("scroll", 0.0)) > 0.0, "the tunnel layer is marked to scroll")
	if not L.is_empty():
		var x0: float = (L.spr as Sprite2D).region_rect.position.x
		await frames(20)
		check(absf((L.spr as Sprite2D).region_rect.position.x - x0) > 1.0, "and the tunnel streams past the windows")
	check(room().player.position.x < 60.0, "Nico boards at the back of the train")
	# car by car
	room().player.position = Vector2(130, 290)
	check(await until(func(): return not enemies().is_empty(), 600), "car 1: the scrap crew comes through the gangway")
	check(await _ride(func(): return room().boss_active), "cars 1 and 2 cleared, Lutz waits in car 3")
	var lutz: Enemy = room().boss_actors[0] if not room().boss_actors.is_empty() else null
	check(lutz != null and lutz.display_name == "Rail Dog Lutz", "Rail Dog Lutz")
	if lutz:
		var before := enemies().size()
		lutz.hp = int(lutz.max_hp * 0.45)
		await frames(10)
		check(enemies().size() >= before + 2, "at half health he calls his crew off the roof")
	check(await _ride(func(): return Quests.state("train4") == "done"), "Lutz goes down and the last run is done")
	check("motorman_gloves" in GameState.gear, "Otis gives Nico his motorman's gloves")
	check(await until(func(): return room().room_id == "ul_station" and not w.transitioning, 900), "Number 9 pulls back into Kessler St. Station")
	await until(idle, 900)
	# a night run
	var cash := GameState.cash
	await talk("otis")
	check(await answer(0), "Otis offers a night run")
	check(await until(func(): return room().room_id == "ul_train" and not w.transitioning, 600), "Number 9 goes out again")
	var pay := 40 + 15 * Chains.fight_tier(room(), Chains.TRAIN_TIER)
	check(await _ride(func(): return room().room_id == "ul_station" and not w.transitioning), "three crews later she's back")
	check(int(GameState.stats.get("night_runs", 0)) == 1, "the night run is counted")
	check(GameState.cash >= cash + pay, "and paid ($%d)" % pay)
	check(not Chains.night_run, "and over")
	save_roundtrip()
	check(Quests.state("train4") == "done" and "motorman_gloves" in GameState.gear, "the last run survives a save")

func test_train_knockout() -> void:
	var q := _otis_q({"train1": ["done"], "train2": ["done"], "train3": ["done"], "train4": ["active"]})
	await start_world(at("ul_train", "west", _kiki_flags(), "warehouse", [], q))
	check(room().room_id == "ul_train" and room().find_npc("otis") != null, "a save made aboard starts the ride again")
	await until(func(): return not room().cutscene and idle(), 900)
	room().player.position = Vector2(130, 290)
	await until(func(): return not enemies().is_empty(), 600)
	w.retry_here(0)
	await frames(120)
	check(room().room_id == "ul_train" and Quests.is_active("train4"), "getting up aboard: the ride starts over")
	check(room().player.position.x < 60.0 and enemies().is_empty(), "from the back of the train")
	GameState.hub_room = "int_diner"
	w.respawn_at_hub(0)
	await frames(120)
	check(Quests.is_active("train4") and not Story.busy, "waking up at the hub: the last run waits at the platform")
	# an old save made aboard with no ride due steps off at the station
	await start_world(at("ul_train", "west", _kiki_flags(), "warehouse", [], _otis_q({"train1": ["done"], "train2": ["done"], "train3": ["done"], "train4": ["done"]})))
	check(await until(func(): return room().room_id == "ul_station" and not w.transitioning, 600), "with no ride due, Nico steps off at Kessler St.")

# ================================================================ Cold Cases (Officer Price)
func _post_flags() -> Array:
	return _kiki_flags() + ["boss_rook", "found_eli", "act3_done", "act4_done", "game_complete", "postgame_welcomed", "boss_mae"]

func _case_q(extra: Dictionary) -> Dictionary:
	var q := {}
	q.merge(extra, true)
	return q

func test_case_data() -> void:
	var prev := ""
	for q in ["case1", "case2", "case3", "case4"]:
		var d: Dictionary = Content.quests.get(q, {})
		check(not d.is_empty() and str(d.get("giver", "")) == "price", "%s is one of Price's cases" % q)
		if prev != "":
			check(str(d.get("requires", "")) == "quest:%s=done" % prev, "%s follows %s" % [q, prev])
		prev = q
	check(str(Content.quests.case1.requires) == "act3_done | game_complete", "Cold Cases opens after Rook's defeat")
	var c: Dictionary = Content.item("price_coat")
	check(str(c.get("kind", "")) == "gear" and int(c.bonus.get("def", 0)) == 3 and int(c.bonus.get("agi", 0)) == 1, "Price's Trench Coat: DEF +3, AGI +1")
	for k in ["locker_tag", "dukes_letter", "chop_logbook"]:
		check(str(Content.item(k).get("kind", "")) == "key", "%s is a key item" % k)
	check(str(Content.enemies.bosses.get("fell", {}).get("sprite", "")) == "fell", "Ambrose Fell is a boss with his own sprite")
	# Price's booth only exists after the ending
	await start_world(at("int_diner", "south", _kiki_flags() + ["boss_rook"], "rook"))
	check(room().find_npc("price") == null, "before the ending Price isn't at the Lucky Spoon")

func test_case1() -> void:
	await start_world(at("int_diner", "south", _post_flags(), "epilogue"))
	check(room().find_npc("price") != null, "after the ending Price has a booth at the Lucky Spoon")
	await talk("price")
	await until(idle, 900)
	check(Quests.is_active("case1"), "she opens the fish hall fire")
	check(Quests.step_text("case1").contains("(0/3)"), "the journal counts witnesses: " + Quests.step_text("case1"))
	var q := {"case1": ["active"]}
	for wit in [["int_noodle", "fong"], ["cm_canalwalk", "sal"], ["int_books", "hollis"]]:
		var bits := int(GameState.quests.case1.data.get("w", 0))
		await start_world(func():
			at(wit[0], "west" if wit[0] == "cm_canalwalk" else "south", _post_flags(), "epilogue", [], q).call()
			GameState.quests.case1.data["w"] = bits)
		await talk(wit[1])
		await until(idle, 900)
		check(int(GameState.quests.case1.data.get("w", 0)) & int(Chains.CASE_WITNESS[wit[1]]) != 0, "%s tells Nico what they saw" % wit[1])
		check(w.top_menu() == null, "%s's shop stays shut while they talk about the fire" % wit[1])
		q = {"case1": ["active", Quests.step("case1")]}
		if wit[1] == "fong":
			# asked once already: Fong's counter opens as usual
			await talk("fong")
			await frames(30)
			check(int(GameState.quests.case1.data.get("w", 0)) == 1, "asking Fong again doesn't count twice")
			await close_menus()
	check(Quests.step("case1") == 1, "with all three statements, back to Price")
	var bits2 := int(GameState.quests.case1.data.get("w", 0))
	await start_world(func():
		at("int_diner", "south", _post_flags(), "epilogue", [], {"case1": ["active", 1]}).call()
		GameState.quests.case1.data["w"] = bits2)
	await talk("price")
	await until(idle, 900)
	check(Quests.state("case1") == "done", "Price writes it down properly this time")
	save_roundtrip()
	check(Quests.state("case1") == "done", "and it survives a save")

func test_case2() -> void:
	await start_world(at("int_diner", "south", _post_flags(), "epilogue", [], {"case1": ["done"]}))
	await talk("price")
	await until(idle, 900)
	check(Quests.is_active("case2") and Quests.step("case2") == 0, "the Foreman")
	await start_world(at("iy_spur", "west", _post_flags(), "epilogue", [], {"case1": ["done"], "case2": ["active"]}))
	for wv in room().enc.get("waves", []):
		room().waves_done[wv.id] = true
	var crate: Prop = null
	for pr in room().props:
		if is_instance_valid(pr) and pr.index == 4:
			crate = pr
	check(crate != null and str(crate.contents.get("key", "")) == "locker_tag", "Ray's locker tag is in a crate by the pipe stack")
	if crate:
		crate.break_open()
	await until(func(): return not key_pickups("locker_tag").is_empty(), 120)
	var pk: Array = key_pickups("locker_tag")
	if pk.size() == 1:
		room().player.position = pk[0].position
	check(await until(func(): return Quests.step("case2") == 1, 300), "picking up the tag sends Nico to Hank")
	await start_world(at("int_canteen", "south", _post_flags(), "epilogue", ["locker_tag"], {"case1": ["done"], "case2": ["active", 1]}))
	await talk("hank")
	await until(idle, 900)
	check(Quests.step("case2") == 2 and GameState.has_key("dukes_letter"), "Hank hands over Ray's letter")
	check(w.top_menu() == null, "without opening the canteen menu")
	await start_world(at("int_diner", "south", _post_flags(), "epilogue", ["locker_tag", "dukes_letter"], {"case1": ["done"], "case2": ["active", 2]}))
	await talk("price")
	await until(idle, 900)
	check(Quests.state("case2") == "done" and not GameState.has_key("locker_tag") and not GameState.has_key("dukes_letter"), "Price reads the letter: a name, Fell")

func test_case3() -> void:
	await start_world(at("int_diner", "south", _post_flags(), "epilogue", [], {"case1": ["done"], "case2": ["done"]}))
	await talk("price")
	await until(idle, 900)
	check(Quests.is_active("case3"), "Hit and Run")
	await start_world(at("nm_arcade", "west", _post_flags(), "epilogue", [], {"case1": ["done"], "case2": ["done"], "case3": ["active"]}))
	room().player.position = Vector2(710, 290)
	var boss: Array = []
	check(await until(func():
		for e in enemies():
			if e.display_name == "Chop Boss":
				boss.append(e)
				return true
		return false, 1500), "the chop crew's boss comes at Nico")
	if not boss.is_empty():
		var cb: Enemy = boss[0]
		check(cb.drops.size() == 1 and str(cb.drops[0].get("key", "")) == "chop_logbook", "and he has the logbook on him")
		check(cb.tier >= Chains.fight_tier(room(), Chains.CASE_TIER) - 1, "the crew is scaled for the postgame (tier %d)" % cb.tier)
	await fight_until(func(): return enemies().is_empty() and idle(), 3000)
	await until(func(): return not key_pickups("chop_logbook").is_empty(), 120)
	var pk: Array = key_pickups("chop_logbook")
	if pk.size() == 1:
		room().player.position = pk[0].position
	check(await until(func(): return Quests.step("case3") == 1, 300), "Nico picks up the logbook")
	await start_world(at("int_diner", "south", _post_flags(), "epilogue", ["chop_logbook"], {"case1": ["done"], "case2": ["done"], "case3": ["active", 1]}))
	await talk("price")
	await until(idle, 900)
	check(Quests.state("case3") == "done" and not GameState.has_key("chop_logbook"), "paid in full by A. Fell")

## Plays the Dock Gate meeting up to Fell's offer and answers it. `meet_cash`: Nico's cash on arrival.
var meet_cash := 0
func _meet_fell(choice: int) -> bool:
	var q := {"case1": ["done"], "case2": ["done"], "case3": ["done"], "case4": ["active"]}
	await start_world(at("fr_dockgate", "west", _post_flags(), "epilogue", [], q))
	meet_cash = GameState.cash
	room().player.position = Vector2(530, 290)
	check(await until(func(): return room().find_npc("fell") != null, 900), "Fell's car is at Dock Gate")
	if not await fight_until(func(): return room().boss_active, 4000):
		return false
	var fell: Enemy = room().boss_actors[0]
	check(fell.display_name == "Ambrose Fell" and room().exits_locked, "Ambrose Fell fights, and Dock Gate is shut")
	var before := enemies().size()
	fell.hp = int(fell.max_hp * 0.45)
	await frames(10)
	check(enemies().size() >= before + 2, "at half health he calls two more Gray Jackets")
	if not await fight_until(func(): return w.dialogue.active and w.dialogue.choosing, 4000):
		return false
	return await answer(choice)

func test_case4_choices() -> void:
	await start_world(at("int_diner", "south", _post_flags(), "epilogue", [], {"case1": ["done"], "case2": ["done"], "case3": ["done"]}))
	await talk("price")
	await until(idle, 900)
	check(Quests.is_active("case4"), "the Gardener")
	# call Price
	check(await _meet_fell(0), "beaten, Fell offers money (call Price)")
	check(await until(func(): return Quests.state("case4") == "done", 900), "the case is closed")
	check(GameState.has_flag("fell_arrested") and "price_coat" in GameState.gear, "Price arrests Fell and gives Nico her coat")
	await until(idle, 900)
	check(not room().exits_locked and not Story.busy, "Dock Gate opens again")
	# give Tess the files
	check(await _meet_fell(1), "beaten, Fell offers money (Tess)")
	check(await until(func(): return Quests.state("case4") == "done", 900), "the files go to the late show")
	check(GameState.has_flag("fell_exposed") and not GameState.has_flag("fell_arrested") and "price_coat" in GameState.gear, "Fell runs, everybody hears, and Price leaves her coat")
	# take the money
	check(await _meet_fell(2), "beaten, Fell offers money (take it)")
	check(await until(func(): return Quests.state("case4") == "done", 900), "Nico walks away")
	check(GameState.has_flag("fell_paid") and not ("price_coat" in GameState.gear), "no coat for taking the money")
	check(GameState.cash >= meet_cash + Chains.FELL_BRIBE + 150, "but $%d and the job's pay" % Chains.FELL_BRIBE)
	await until(idle, 900)
	save_roundtrip()
	check(GameState.has_flag("fell_paid") and Quests.state("case4") == "done", "the choice survives a save")
	# and Price remembers
	await start_world(func():
		at("int_diner", "south", _post_flags(), "epilogue", [], {"case1": ["done"], "case2": ["done"], "case3": ["done"], "case4": ["done"]}).call()
		GameState.set_flag("fell_paid"))
	var lines: Array = []
	var opts: Array = Content.npc_talk.get("price", [])
	for o in opts:
		if not o.has("if") or GameState.check(str(o["if"])):
			lines.append(str(o.say))
			break
	check(lines == ["price_paid"], "Price knows Nico took the money")

func test_case3_knockout() -> void:
	var q := {"case1": ["done"], "case2": ["done"], "case3": ["active"]}
	await start_world(at("nm_arcade", "west", _post_flags(), "epilogue", [], q))
	room().player.position = Vector2(710, 290)
	await until(func(): return not enemies().is_empty(), 1500)
	w.retry_here(0)
	await frames(120)
	check(Quests.is_active("case3") and not Story.busy, "knocked out behind the arcade: the case stays open")
	room().player.position = Vector2(710, 290)
	check(await until(func():
		for e in enemies():
			if e.display_name == "Chop Boss":
				return true
		return false, 1500), "and the chop crew comes back when Nico walks up again")

func test_case4_knockout() -> void:
	var q := {"case1": ["done"], "case2": ["done"], "case3": ["done"], "case4": ["active"]}
	await start_world(at("fr_dockgate", "west", _post_flags(), "epilogue", [], q))
	room().player.position = Vector2(530, 290)
	await until(func(): return not enemies().is_empty(), 1200)
	w.retry_here(0)
	await frames(120)
	check(Quests.is_active("case4") and not Story.busy, "knocked out at Dock Gate: the case stays open")
	room().player.position = Vector2(530, 290)
	check(await until(func(): return room().find_npc("fell") != null, 900), "and Fell is back when Nico walks up again")
