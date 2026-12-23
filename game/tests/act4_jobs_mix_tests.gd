extends "res://tests/act4_base.gd"
## The side jobs of Act IV together: two of them in one room, one in the way of a story scene, one that is finished much later.

const PARTS := ["plaza", "street", "tuesday_and", "mid_tuesday", "in_fight", "left", "stages", "both_down", "crowd", "ng"]
const AFTER := ["act4_welcomed", "calls_told"]
const GEAR := ["the_record"]                 # she has given him the record already
func jobs() -> Node:
	return Act4.parts.jobs_pier

func date() -> Node:
	return Act4.parts.date

func after(at: String, spawn: String, flags: Array = [], opts: Dictionary = {}, done: Array = []) -> void:
	await start(at, spawn, "epilogue", AFTER + flags, opts)
	for g in GEAR:
		GameState.give_gear(g)
	for q in done:
		GameState.quests[q] = {"state": "done", "step": 1, "data": {}, "times": 1}
	if not done.is_empty():
		await again(at, spawn)
	await quiet_moment()

## The room once more, with what has been set since.
func again(at: String, spawn: String) -> void:
	w._load_room(at, spawn)
	await frames(30)

func to(at: String, spawn: String) -> void:
	w.change_room(at, spawn)
	await until(func(): return room() != null and room().room_id == at and not SceneFlow.is_black(), 600)
	await frames(20)

func heard(id: String) -> bool:
	return id in boxes

## Speaks to somebody and waits for the end of it.
func talk(id: String) -> bool:
	var n := npc(id)
	if n == null:
		check(false, "talk: nobody called %s in %s" % [id, room().room_id])
		return false
	return await play(func(): await Story.talk(room(), n), 9000)

## Which conversations have been on the screen.
func _process(_d: float) -> void:
	if w == null or not is_instance_valid(w) or not w.dialogue.active:
		return
	for id in ["harold1_offer", "harold1_wait", "harold1_return", "harold2_offer", "harold2_wait", "harold2_return", "harold2_return_roll", "harold2_return_early",
			"harold3_offer", "harold3_wait", "harold3_lift", "harold3_ask", "harold3_return", "harold4_wait", "harold4_organ_1", "harold4_organ_2", "harold4_air_1",
			"harold4_air_2", "harold4_done", "tuesday_offer", "tuesday_wait", "tuesday_1", "tuesday_2", "tuesday_3", "tuesday_4", "tuesday_5", "tuesday_6",
			"harold1_card1", "harold1_card2", "harold1_card3", "harold1_card4", "harold1_card5"]:
		if not id in boxes and w.dialogue.lines.size() == Content.lines(id).size() and str(w.dialogue.lines[0][2]) == str(Content.lines(id)[0][2]):
			boxes.append(id)

func said(text: String) -> bool:
	return room().bubbles.any(func(b): return is_instance_valid(b) and text in b._label.text.replace("\n", " "))

## Something that runs while the test looks at it; `over` is true when it has come to its end.
func beside(f: Callable) -> Dictionary:
	var it := {"over": false}
	var going := func():
		await f.call()
		it.over = true
	going.call()
	return it

func ended(it: Dictionary, max_frames: int = 6000) -> bool:
	return await until(func(): return it.over, max_frames)

func clean(what: String) -> void:
	await quiet_moment()
	check(not Story.busy and not room().cutscene and nico().control_enabled, "%s: he can move again" % what)
	check(nico().scripted_anim == "" and nico().visible and nico().calm.is_empty(), "%s: he stands as always (%s)" % [what, nico().scripted_anim])
	check(not date()._cabin and not date()._in_time, "%s: no scene is still running" % what)

func skip_now() -> void:
	act("guard", true)
	await frames(70)
	act("guard", false)
	await frames(4)

# ================================================================ Harold

func town() -> Node:
	return Act4.parts.jobs_town

func job(q: String, step: int = 0, data: Dictionary = {}) -> void:
	GameState.quests[q] = {"state": "active", "step": step, "data": data}

func done(q: String) -> void:
	GameState.quests[q] = {"state": "done", "step": 1, "data": {}, "times": 1}

## He keeps beside the trolley and fells whoever comes.
func push(cond: Callable, max_frames: int = 6000) -> bool:
	for i in max_frames:
		if cond.call():
			return true
		var t: NPC = town()._trolley
		if t != null and is_instance_valid(t) and not Story.busy and not room().cutscene:
			nico().position = room().clamp_ground(t.at + Vector2(-30, 14))
		if i % 10 == 0:
			kill_all()
		await frames(1)
	return cond.call()

## The soup, the ribbon, a card and Tess, all on the plaza in one go; then the Atrium, the lift, home.
func _plaza() -> void:
	await after("int_kitchen", "x:200", [], {"keys": KEYS + ["organ_roll"]}, ["harold1", "tuesday"])
	job("harold2")
	job("harold3")
	job("trolley")
	await to("up_plaza", "door:deliveries")
	await quiet_moment()
	check(town()._trolley != null and jobs()._beside != null, "plaza: the soup and Tess")
	check(await push(func(): return Chains._qdata("trolley").get("at", 0) == 1), "plaza: through the doors")
	await until(func(): return enemies().is_empty(), 200)
	if not Chains._qdata("harold2").get("down", false):
		await put(1500, 270)
		check(await until(func(): return room().active_waves.has("h2"), 900), "plaza: the manager still wants his say")
		check(await clear_wave("h2"), "plaza: h2")
	await until(func(): return Chains._qdata("harold2").get("down", false), 200)
	for i in 600:
		if GameState.has_key("ink_ribbon"):
			break
		for k in room().pickups:
			if is_instance_valid(k) and k.kind == "key":
				nico().position = room().clamp_ground(k.position)
		await frames(1)
	await frames(5)
	check(GameState.has_key("ink_ribbon") and Quests.step("harold2") == 1, "plaza: the ribbon")
	check(not room().exits_locked, "plaza: nobody is locked in")
	await to("up_lobby", "west")
	check(town()._trolley != null and jobs()._beside != null, "plaza: both are in the Atrium")
	check(await push(func(): return Quests.state("trolley") == "done", 9000), "plaza: supper")
	await quiet_moment()
	clean("plaza")
	check(not room().exits_locked and jobs()._beside != null and is_instance_valid(jobs()._beside.who), "plaza: Tess is with him")
	await to("up_lift", "door:lobby")
	for i in 4000:
		if room() != null and room().room_id == "bw_carousel" and Quests.state("harold3") == "done":
			break
		if i % 10 == 0 and room() != null and nico() != null:
			kill_all()
		await frames(1)
	check(Quests.state("harold3") == "done", "plaza: Walter is home")
	await quiet_moment()
	await to("bw_midway", "west")
	check(await use("harold"), "plaza: and the ink")
	check(Quests.state("harold2") == "done", "plaza: harold2")

## On Velvet Street with Tess: the lamps, then the van. Does she fight, and is she in nobody's way?
func _street() -> void:
	await after("up_velvet", "x:1000")
	job("harold3")
	job("velvet1", 0, {"lamps": 3})
	GameState.give_key("window_lamp", 2)
	await again("up_velvet", "x:1200")
	for i in 600:
		if i % 10 == 0:
			kill_all()
		await frames(1)
	await until(func(): return not room().combat_active() and npc("tess").held == "", 600)
	var pr: Prop = town()._marks.filter(func(m): return m.prop.get_meta("window") == 2)[0].prop
	await put(1290, 236)
	var it := beside(func(): await town().use_velvet_lamp(room(), pr))
	await until(func(): return enemies().size() >= 2, 400)
	check(Story.busy, "street: they come about the lamp")
	check(await until(func(): return npc("tess").held == "bat", 200), "street: at the third lamp she has her bat out")
	for i in 600:
		if it.over:
			break
		if i % 10 == 0:
			kill_all()
		await frames(1)
	check(it.over and GameState.quests.velvet1.data.lamps == 7, "street: lit")
	await frames(60)
	check(npc("tess").held == "" and npc("tess").mode == "beside", "street: the bat is away")
	done("velvet1")
	done("velvet2")
	await again("up_velvet", "x:1000")
	it = beside(func(): await Story.talk(room(), npc("odette")))
	await until(func(): return enemies().size() >= 2, 2000)
	check(await until(func(): return npc("tess").held == "bat", 200), "street: at the van too")
	for i in 9000:
		if it.over:
			break
		if i % 10 == 0:
			kill_all()
		await frames(1)
	check(it.over and Quests.step("velvet3") == 1, "street: moved in")
	clean("street")
	check(await talk("odette"), "street: the piano")
	check(Quests.state("velvet3") == "done" and jobs()._beside != null, "street: done, and she is still beside him")

## Tuesday is on when she asks him to fetch the pianist: both come to an end.
func _tuesday_and() -> void:
	await after("bw_steps", "x:700", [], {}, ["harold1"])
	GameState.quests["tuesday"] = {"state": "active", "step": 0, "data": {}}
	await again("bw_steps", "x:700")
	await put(930)
	await until(func(): return Chains._qdata("tuesday").get("met", false), 300)
	jobs()._that_is(room(), "lemon")
	await frames(30)
	await to("oq_kettle", "west")
	check(npc("tess") == null, "and: on Kettle Street she has a shop to look after")
	await to("int_records", "south")
	await talk("tess")
	await talk("tess")
	check(Quests.is_active("harold3") and Quests.is_active("tuesday"), "and: both")
	await quiet_moment()
	await to("oq_kettle", "door:records")
	check(npc("tess") != null and GameState.has_flag("tess_out"), "and: she is on the street with him, and not in her window too")
	GameState.quests.harold3.step = 1            # up in the lift he has said yes
	await to("bw_carousel", "x:820")
	await until(func(): return Quests.state("harold3") == "done", 1500)
	await quiet_moment()
	check(Quests.state("harold3") == "done", "and: Walter is home")
	check(Quests.is_active("tuesday"), "and: Tuesday goes on")
	await to("bw_midway", "west")
	check(jobs()._beside != null, "and: she comes along")
	jobs()._that_is(room(), "waffles")
	await frames(60)
	await to("bw_wheel", "east")
	await until(func(): return jobs()._seated != null, 2500)
	await put(330, 262)
	check(await until(func(): return Quests.state("tuesday") == "done", 5000), "and: a bench")
	clean("and")

## Walter plays for the street while it is Tuesday.
func _mid_tuesday() -> void:
	await after("bw_carousel", "x:700", [], {}, ["harold1", "harold2", "harold3"])
	job("tuesday", 0, {"met": true, "done": ["lemon"]})
	await again("bw_carousel", "x:700")
	check(jobs()._beside != null, "mid: she is with him")
	var it := beside(func(): await Story.talk(room(), npc("walter")))
	await until(func(): return date()._in_time, 1500)
	await frames(5)
	check(nico().control_enabled and nico().context_short() == "" and nico().current_context_text() == "", "mid: ACTION turns the page, it does not talk to anybody")
	skip_now()
	check(await ended(it, 9000), "mid: he has played")
	await quiet_moment()
	clean("mid")
	await frames(30)
	check(npc("tess") != null and jobs()._beside != null, "mid: it is still Tuesday, and she is still with him")

## Harold in the middle of the breakers.
func _in_fight() -> void:
	await start("bw_midway", "x:930", "a4_fair", ["a4_crew_done", "a4_lights_seen"])
	await until(func(): return enemies().size() > 0, 1500)
	check(enemies().size() > 0, "fight: they come about the breakers")
	await put(930, 250)
	await use("harold")
	check(not Quests.is_active("harold1") and not room().cutscene and nico().control_enabled and room().exits_locked, "fight: Harold waits, and the evening goes on")
	god = true
	check(await until(func(): return enemies().size() > 0, 1500), "fight: they still come")

## The journal names what is still missing once he has begun.
func _left() -> void:
	await after("int_kitchen", "x:200", [], {}, ["velvet1"])
	job("harold1", 0, {"cards": 0b10110})
	job("velvet2", 0, {"mail": 5})
	check(Quests.step_text("harold1").ends_with("(3/5) Not yet: Under the Boards, Greyline Plaza."), "left: two cards, by their places")
	check(Quests.step_text("velvet2").ends_with("(2/3) Not yet: Mrs. Lind."), "left: one letter, by name")
	job("harold1")
	job("velvet2")
	check(Quests.step_text("harold1").ends_with("(0/5)") and Quests.step_text("velvet2").ends_with("(0/3)"), "left: at first the line says it all itself")
	w.push_menu(JournalMenu.new())
	await get_tree().create_timer(0.5).timeout
	w.close_all_menus()

## Begun on the first evening, resting on the evenings that belong to others, finished after the act; every offer at every stage.
func _stages() -> void:
	await start("bw_midway", "x:900", "a4_uptown", ["boss_birdie", "a4_nana_met"])
	await use("harold")
	check(Quests.is_active("harold1"), "stages: begun on evening two")
	await to("up_velvet", "x:1040")
	for i in 900:
		if i % 10 == 0:
			kill_all()
		await frames(1)
	await quiet_moment()
	await talk("odette")
	check(Quests.is_active("velvet1"), "stages: the lamps too, on the first visit")
	GameState.quests["trolley"] = {"state": "active", "step": 0, "data": {"at": 1, "x": 500}}
	for st in ["a4_tell", "a4_date", "a4_sunrise"]:
		for f in flags_until(st):
			GameState.set_flag(f)
		GameState.stage = st
		for q in Content.quests:
			if Content.quests[q].giver in ["harold", "odette", "mags", "walter"] or q in ["harold3", "tuesday"]:
				check(not Quests.available(q), "stages: %s is not on offer in %s" % [q, st])
		await again("up_plaza", "x:1300")
		check(jobs()._card == null and town()._trolley == null, "stages: %s has the plaza to itself" % st)
	for f in flags_until("epilogue") + AFTER:
		GameState.set_flag(f)
	GameState.stage = "epilogue"
	await close_and_save_load()
	for id in CARDS_IN:
		await again(id, "x:300")
		for i in 400:
			if jobs()._card == null:
				break
			if is_instance_valid(jobs()._card) and not Story.busy:
				nico().position = jobs()._card.position
			if i % 10 == 0:
				kill_all()
			await frames(1)
	await quiet_moment()
	check(Quests.step("harold1") == 1, "stages: all five after the act (%s)" % Quests.step_text("harold1"))
	await again("up_lobby", "west")
	check(town()._trolley != null and absf(town()._trolley.at.x - 500) < 8, "stages: the soup is where it was three evenings ago")

const CARDS_IN := ["bw_under", "bw_carousel", "up_velvet", "up_plaza", "int_kitchen"]

func close_and_save_load() -> void:
	SaveService.save_game()
	await close_and_load()

## Nico goes down, and a moment later the pot does too.
func _both_down() -> void:
	for gap in [2, 50, 110]:
		await after("up_plaza", "x:1300")
		job("trolley", 0, {"x": 1400, "tip": 90})
		await again("up_plaza", "x:1380")
		await quiet_moment()
		var t: NPC = town()._trolley
		var r := room()
		god = false
		nico().hp = 0
		nico().take_damage_and_react(r.hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
		await frames(gap)
		if is_instance_valid(t):
			t._safe = 0
			t.receive_hit(dummy(1450, 290), {}, 5.0, 1)
			t._safe = 0
			t.receive_hit(nico(), {}, 5.0, 1)
		for i in 5:
			await get_tree().create_timer(0.8, true, false, true).timeout
			check(not w.dialogue.active, "both %d: nobody talks over TRY AGAIN" % gap)
		god = true
		get_tree().paused = false
		if w.top_menu():
			w.close_all_menus()
			w.retry_here(0)
			await until(func(): return room() != null and room() != r and nico() != null and not SceneFlow.is_black(), 600)
		check(await quiet_moment(900) and nico().hp > 0 and nico().control_enabled and town()._trolley != null, "both %d: up again beside the soup" % gap)
		check(int(Chains._qdata("trolley").get("pots", 0)) == 0, "both %d: a pot that falls after him does not count" % gap)

## Everything at once after the act, in the rooms where most of it happens: whoever stands there can be spoken to, and nobody twice.
func _crowd() -> void:
	await after("bw_carousel", "x:300", [], {}, ["harold1", "harold3", "velvet1", "velvet2"])
	job("harold2")
	job("trolley")
	job("tuesday", 0, {"met": true, "done": []})
	job("velvet3")
	for id in ["bw_steps", "bw_midway", "bw_carousel", "bw_wheel", "up_velvet", "up_plaza", "up_lobby", "int_records", "int_kitchen"]:
		await again(id, "x:300")
		var ids: Array = room().npcs.map(func(n): return n.npc_id).filter(func(n): return n != "cleaner")
		check(ids.all(func(n): return ids.count(n) == 1), "crowd: nobody is there twice in %s (%s)" % [id, ids])
		for n in room().npcs:
			if not n.talkable or n.mode == "beside" or n.npc_id == "cleaner":
				continue
			for i in 60:
				if i % 10 == 0:
					kill_all()
				await frames(1)
			await until(func(): return not Story.busy and not w.dialogue.active, 900)
			nico().position = room().clamp_ground(n.position + Vector2(20, 10))
			await frames(2)
			var c: Dictionary = room().find_context(nico()) if is_instance_valid(n) else {}
			if is_instance_valid(n) and c.get("node") != n and n.npc_id != "strand_tumbler":      # a crate stands before him
				check(false, "crowd: in %s ACTION beside %s means %s (%s, he %s at %s, %s)" % [id, n.npc_id, c.get("label", "-"), nico().position, n.talkable, n.position, n.mode])

## New Game+ from the epilogue: nothing of the jobs is left over, and the first of them can be had again.
func _ng() -> void:
	await after("int_kitchen", "x:200", ["walter_air", "a4_nana_met"], {}, ["harold1", "harold2", "harold3", "harold4", "velvet1", "velvet2", "velvet3", "trolley"])
	job("tuesday", 0, {"met": true, "done": ["lemon"]})
	job("velvet4", 0, {"pick": 3})
	GameState.give_key("ink_ribbon")
	GameState.start_new_game_plus()
	check(GameState.quests.is_empty() and not GameState.has_key("ink_ribbon") and not has_f("walter_air") and not has_f("act4_done"), "ng: a clean sheet")
	for f in flags_until("a4_uptown") + ["a4_nana_met"]:
		GameState.set_flag(f)
	GameState.stage = "a4_uptown"
	await again("up_velvet", "x:1040")
	check(town()._lamps.is_empty() and town()._van == null and town()._heap == null and town()._moved == null, "ng: the street is as it was")
	await again("bw_midway", "x:930")
	await use("harold")
	check(Quests.is_active("harold1"), "ng: it was windy in the box")

func has_f(f: String) -> bool:
	return GameState.has_flag(f)
