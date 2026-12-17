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
	test_diner_data()
	test_scaling()
	await test_diner1()
	await test_diner_ambush()
	await test_diner2()
	await test_diner3()
	await test_diner4()
	await test_diner4_knockout()
	await test_diner_overlays()
	await test_old_saves()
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
