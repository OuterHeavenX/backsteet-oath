extends Node
## Completes all six side jobs through real interactions (walk up, Grab/Talk, dialogue choices).
## Combat inside quests is shortcut (enemies are knocked out directly) because combat is covered
## by the autoplay bot; this test verifies quest triggers, steps, rewards, journal and persistence.
## Run: godot --headless --fixed-fps 60 res://tests/quest_tests.tscn

var w: Node
var fails := 0
var passes := 0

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
		if w and w.room and w.room.player:
			w.room.player.hp = w.room.player.max_hp
			GameState.hp = GameState.max_hp()

func tap(a: String) -> void:
	act(a, true)
	await frames(2)
	act(a, false)
	await frames(2)

func goto_room(id: String, spawn: String = "west") -> void:
	w.close_all_menus()
	w.change_room(id, spawn)
	await frames(40)
	while w.transitioning:
		await frames(5)
	await frames(20)

func walk_to(x: float, y: float, limit: int = 2400) -> void:
	var p: Player = w.room.player
	var last := p.position
	var still := 0
	var detour := 0
	var dy_sign := 1.0
	for i in limit:
		if w.dialogue.active:
			await advance_dialogue()
		var d := Vector2(x, y) - p.position
		if d.length() < 6:
			break
		var want_y := d.y
		if detour > 0:
			detour -= 1
			want_y = dy_sign * 50.0
		_axis("move_right", d.x > 4); _axis("move_left", d.x < -4)
		_axis("move_down", want_y > 3); _axis("move_up", want_y < -3)
		_knock_out_enemies()
		await frames(1)
		if p.position.distance_to(last) < 0.3 and p.state in ["walk", "idle"]:
			still += 1
		else:
			still = 0
		last = p.position
		if still > 10 and detour <= 0:
			var mid: float = (w.room.walk_top + w.room.walk_bot) * 0.5
			dy_sign = 1.0 if p.position.y < mid else -1.0
			detour = 40
			still = 0
	for a in ["move_right", "move_left", "move_down", "move_up"]:
		held[a] = false
		act(a, false)
	await frames(2)

var held := {}
func _axis(a: String, on: bool) -> void:
	if on or bool(held.get(a, false)):
		held[a] = on
		act(a, on)

func _knock_out_enemies() -> void:
	for e in w.room.actors.duplicate():
		if e is Enemy and e.team == Actor.TEAM_ENEMY and not e.dead and not e.entering and w.room.on_screen(e, 0) and e.state != "knockdown" and not e.lying:
			e.hp = 0
			e.take_damage_and_react(w.room.player, {"knockdown": true, "kb": 120, "launch": 120}, 0.0, 1, false)

func advance_dialogue(choice: int = 0) -> void:
	for i in 400:
		if not w.dialogue.active:
			return
		if w.dialogue.choosing:
			for k in choice:
				await tap("ui_down")
			await tap("ui_accept")
		else:
			await tap("ui_accept")
		await frames(2)

func talk_to(npc_id: String, choice: int = 0) -> void:
	var n: NPC = w.room.find_npc(npc_id)
	if n == null:
		check(false, "npc %s present in %s" % [npc_id, w.room.room_id])
		return
	var off := 24.0 if n.position.x > 60 else -24.0
	var ty: float = n.position.y + (18.0 if n.mode == "behind_counter" else 2.0)
	await walk_to(n.position.x - off, clampf(ty, w.room.walk_top, w.room.walk_bot))
	await tap("interact")
	await frames(6)
	await advance_dialogue(choice)
	await frames(6)
	while w.top_menu() != null:
		await tap("ui_cancel")
		await frames(4)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Audio.unlocked = true
	GameState.reset_new_game()
	for f in ["intro_done", "intro_seen", "met_mara", "boss_duke", "met_jett"]:
		GameState.set_flag(f)
	GameState.bosses["duke"] = true
	GameState.stage = "neon"
	GameState.add_cash(200)
	GameState.room = "oq_brickrow"
	GameState.spawn = "west"
	w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().create_timer(1.0).timeout
	await q_dog()
	await q_tools()
	await q_escort()
	await q_parcels()
	await q_courier()
	await q_score()
	await q_cup()
	# persistence: everything survives a save/load round trip
	var before := JSON.stringify(GameState.quests)
	SaveService.save_game(3)
	GameState.reset_new_game()
	SaveService.load_game(3)
	check(JSON.stringify(GameState.quests) == before, "quest state persists through save/load")
	SaveService.delete_slot(3)
	print("QUEST TESTS: %d passed, %d failed" % [passes, fails])
	get_tree().quit(fails)

func q_dog() -> void:
	await talk_to("alvarez")
	check(Quests.is_active("dog") and GameState.has_key("leash"), "dog quest starts with leash")
	await goto_room("iy_spur")
	await talk_to("biscuit")

	check(GameState.has_flag("follower_biscuit") and Quests.step("dog") == 1, "Biscuit found and following")
	await goto_room("oq_brickrow")
	check(w.room.find_npc("biscuit") != null, "Biscuit follows across rooms")
	var cash0 := GameState.cash
	await talk_to("alvarez")
	check(Quests.state("dog") == "done" and GameState.cash >= cash0 + 40 and GameState.bag.count("empanada") == 2, "dog quest reward")

func q_tools() -> void:
	await goto_room("int_garage", "south")
	await talk_to("mara")
	check(Quests.is_active("tools"), "tools quest starts")
	await goto_room("cm_canalwalk")
	var p: Player = w.room.player
	await walk_to(1250, 290)
	await walk_to(1360, 290)
	await frames(200)
	var seen_vic := false
	for i in 600:
		_knock_out_enemies()
		for e in w.room.actors:
			if e is Enemy and e.named == "Sticky Vic":
				seen_vic = true
		for pk in w.room.pickups.duplicate():
			if pk.kind == "key" and pk.key_id == "toolbox" and pk.z < 1.0:
				await walk_to(pk.position.x, pk.position.y)
		if GameState.has_key("toolbox"):
			break
		await frames(1)
	check(seen_vic or GameState.has_key("toolbox"), "Sticky Vic appears (or his toolbox drop was collected)")
	check(GameState.has_key("toolbox") and Quests.step("tools") == 1, "toolbox recovered")
	await goto_room("int_garage", "south")
	await talk_to("mara")
	check(Quests.state("tools") == "done" and GameState.upgrade_tier("grip") >= 1, "tools reward (grip tape)")

func q_escort() -> void:
	await goto_room("int_books", "south")
	await talk_to("hollis", 0)
	check(Quests.is_active("escort"), "escort starts")
	await goto_room("cm_gate", "door:books")
	check(w.room.find_npc("hollis") != null, "Hollis follows outside")
	await goto_room("cm_canalwalk")
	await walk_to(1880, 300)
	await goto_room("cm_pier")
	await walk_to(260, 290)
	await frames(60)
	await advance_dialogue()
	await frames(60)
	check(Quests.state("escort") == "done" and GameState.has_skill("heel"), "escort reward (Heel Drop)")

func q_parcels() -> void:
	await goto_room("cm_gate")
	await talk_to("teddy")
	check(Quests.is_active("parcels"), "parcels quest starts")
	for spot in [["cm_canalwalk", 6], ["iy_gate", 5], ["nm_marquee", 6]]:
		await goto_room(spot[0])
		var target: Prop = null
		for pr in w.room.props:
			if pr.index == spot[1]:
				target = pr
		check(target != null and target.contents.has("key"), "parcel hidden in %s" % spot[0])
		if target:
			await walk_to(target.position.x - 20, clampf(target.position.y + 4, w.room.walk_top, w.room.walk_bot))
			if target.breakable:
				target.break_open()
			else:
				target.lifted()
			await frames(40)
			for pk in w.room.pickups.duplicate():
				if pk.kind == "key":
					await walk_to(pk.position.x, pk.position.y)
			await frames(10)
	check(int(GameState.key_items.get("parcel", 0)) == 3 and Quests.step("parcels") == 1, "3 parcels collected")
	await goto_room("cm_gate")
	await talk_to("teddy")
	check(Quests.state("parcels") == "done" and "courier_sneakers" in GameState.gear, "parcels reward (sneakers)")

## Fights the ambush at a courier drop (enemies are knocked out as they arrive) until the job ends.
func _clear_drop(limit: int = 1500) -> void:
	for i in limit:
		if not Courier.active():
			break
		for e in w.room.actors.duplicate():
			if e is Enemy and e.team == Actor.TEAM_ENEMY and not e.dead and e.state != "knockdown" and not e.lying:
				e.hp = 0
				e.take_damage_and_react(w.room.player, {"knockdown": true, "kb": 120, "launch": 120}, 0.0, 1, false)
		await frames(2)
	await frames(30)

func q_courier() -> void:
	await goto_room("cm_gate")
	check(Courier.unlocked() and Quests.available("courier"), "rush jobs unlock after Return to Sender")
	var offers := Courier.offers()
	check(offers.size() >= 2, "Teddy offers at least two rush jobs (%d)" % offers.size())
	for o in offers:
		check(GameState.visited.has(str(o.dest)) and not str(o.dest) in Courier.NO_DROP, "offer goes to a known street: %s" % o.dest)
	check(offers.size() < 2 or int(offers[0].hops) <= int(offers[-1].hops), "offers run from short to long")
	var cash0 := GameState.cash
	var xp0 := GameState.xp + GameState.level * 100000
	await talk_to("teddy", 0)
	check(Courier.active(), "talking to Teddy and picking a job starts a run")
	var j := Courier.job()
	check(str(j.get("dest", "")) == str(offers[0].dest), "the picked job is the one running")
	await frames(20)
	check(str(w.hud.timer_label.text).begins_with("PARCEL"), "the HUD shows the parcel clock")
	check(float(Courier.job().left) < float(j.limit), "the clock runs")
	check(Courier.dest_in_text(), "the journal names the destination")
	# no buses on a rush job
	w.open_bus()
	await frames(4)
	check(w.top_menu() == null, "the bus is refused during a rush job")
	# the clock stops while paused
	var left0 := float(Courier.job().left)
	w.open_pause()
	await frames(30)
	check(absf(float(Courier.job().left) - left0) < 0.05, "the clock stops while the game is paused")
	w.close_all_menus()
	get_tree().paused = false
	await frames(4)
	# a save made mid-run resumes the run
	SaveService.save_game(3)
	var saved := JSON.stringify(GameState.quests.courier)
	GameState.quests.erase("courier")
	SaveService.load_game(3)
	check(Courier.active() and str(Courier.job().dest) == str(j.dest), "a mid-run save resumes the run (%s)" % saved.left(60))
	SaveService.delete_slot(3)
	# deliver: the drop is always contested
	await goto_room(str(j.dest))
	await frames(60)
	var foes := 0
	for e in w.room.actors:
		if e is Enemy and e.team == Actor.TEAM_ENEMY and not e.dead:
			foes += 1
	check(foes >= 3, "an ambush waits at the drop (%d)" % foes)
	await _clear_drop()
	check(Quests.state("courier") == "done" and Courier.runs() == 1, "parcel delivered")
	check(Courier.golds() == 1, "a quick run is rated gold")
	check(GameState.cash > cash0 and GameState.xp + GameState.level * 100000 > xp0, "delivery pays cash and XP")
	check(str(w.hud.timer_label.text) == "", "the parcel clock leaves the HUD")
	# rank: the third delivery makes Nico a Runner and Bellwether sends the cap
	Courier.data()["runs"] = 2
	var o2: Dictionary = Courier.offers()[0]
	Courier.begin(o2)
	await goto_room(str(o2.dest))
	await _clear_drop()
	check(Courier.runs() == 3 and Courier.rank_name() == "Runner" and "bellwether_cap" in GameState.gear, "courier rank Runner earns the Bellwether Cap")
	# late: the clock reaching zero fails the run
	Courier.begin(Courier.offers()[0])
	Courier.job()["left"] = 0.05
	await frames(10)
	check(Quests.state("courier") == "failed" and int(Courier.data().get("late", 0)) == 1 and not Courier.active(), "running out of time fails the run")
	check(Quests.available("courier"), "a failed run can be retried")
	# knocked out: the parcel is lost
	Courier.begin(Courier.offers()[0])
	Story.on_defeat_reset()
	check(Quests.state("courier") == "failed" and int(Courier.data().get("lost", 0)) == 1, "a knockout loses the parcel")
	# ambushers follow Nico's level
	var lv := GameState.level
	GameState.level = 30
	check(Courier.tier_for("cm_gate") == 8, "level 30 ambushers are tier 8")
	GameState.level = 6
	check(Courier.tier_for("oq_kettle") == 2 and Courier.tier_for("rw_dock") == 6, "low-level ambushers keep the street's tier")
	GameState.level = lv
	await goto_room("cm_gate")

func q_score() -> void:
	await goto_room("int_arcade", "south")
	await talk_to("lacey")
	check(Quests.is_active("score"), "score quest starts")
	await talk_to("pip")
	await talk_to("marv")
	await talk_to("townc")
	check(Quests.step("score") == 1, "three clues gathered")
	await talk_to("lacey", 2)
	check(Quests.state("score") == "done" and "token_jacket" in GameState.gear, "score reward for correct verdict")

func q_cup() -> void:
	await goto_room("nm_arcade")
	var cash0 := GameState.cash
	await talk_to("bigmo", 0)
	check(GameState.has_flag("cup_entry"), "cup entry paid")
	await goto_room("nm_backalley", "south")
	for i in 600:
		if Story.cup_timer > 0.0 and Story.cup_timer < 90.0:
			break
		await frames(1)
	var left := Story.cup_timer
	get_tree().paused = true      # as any menu does
	for i in 120:
		await get_tree().physics_frame
	check(left > 0.0 and is_equal_approx(Story.cup_timer, left), "the clock of the Cup stands still while a menu is open (%.2f, %.2f)" % [left, Story.cup_timer])
	get_tree().paused = false
	for i in 60 * 40:
		if not GameState.has_flag("cup_running") and i > 200:
			break
		_knock_out_enemies()
		if w.dialogue.active:
			await advance_dialogue()
		await frames(1)
	await advance_dialogue()
	check(Quests.state("cup") == "done" and "champion_wraps" in GameState.gear, "cup won")
	cash0 = GameState.cash
	await talk_to("bigmo", 0)                                       # another round, paid for where he stands: it begins there and then
	for i in 600:
		if Story.cup_timer > 0.0 and GameState.has_flag("cup_running"):
			break
		await frames(1)
	check(GameState.cash == cash0 - 10 and GameState.has_flag("cup_running") and not GameState.has_flag("cup_entry") and w.room.room_id == "nm_backalley",
		"a second Cup begins in the alley, without leaving it first")
	for i in 60 * 40:
		if not GameState.has_flag("cup_running") and i > 200:
			break
		_knock_out_enemies()
		if w.dialogue.active:
			await advance_dialogue()
		await frames(1)
	await advance_dialogue()
	check(GameState.quests.cup.times == 2 and not Story.busy, "and is won like the first")
