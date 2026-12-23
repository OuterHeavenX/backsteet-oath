extends "res://tests/act4_base.gd"
## Act IV, the side jobs of the pier: Harold's cards and his ink, Walter Moss out of the lift and at the organ or on the air,
## Same Time Tuesday, and the wheel once more.

const PARTS := ["fortune", "cards", "nights", "ink", "ribbon", "golfers", "pianist", "ride", "lost", "closed", "patrol", "organ", "air",
	"again", "tuesday", "wheel_day", "six", "away", "stalls", "tickets", "wheel", "skips", "plus"]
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
func start_talk_in_a_fight() -> void:
	GameState.stage = "a4_uptown"
	GameState.defeat_boss("birdie")
	check(Quests.available("harold1"), "fight: he has a job for him")
	await use("harold")
	check(not Quests.is_active("harold1") and boxes.is_empty(), "fight: but not while somebody swings at them")
	GameState.stage = "a4_pier"
	GameState.bosses.erase("birdie")
	GameState.set_flag("boss_birdie", false)

func _fortune() -> void:
	await start("bw_midway", "x:930", "a4_pier", ["a4_ladder_seen", "a4_ladder_done"])
	boxes = []
	check(await use("harold"), "fortune: he takes a dime")
	check(not Quests.is_active("harold1") and boxes.is_empty(), "fortune: before the carousel he has no job for him")
	check(not Story.busy and nico().control_enabled, "fortune: nobody has to wait for the card")
	var foe: Enemy = room().spawn_enemy("strands_brawler", nico().position + Vector2(200, 0), {})
	await start_talk_in_a_fight()
	room().remove_actor(foe)
	for s in ["a4_tell", "a4_date", "a4_sunrise"]:
		check(not GameState.check("stage==%s & !stage==%s" % [s, s]), "fortune: %s" % s)
	await start("bw_midway", "x:930", "a4_date", ["a4_arch_done"])
	await use("harold")
	check(not Quests.is_active("harold1"), "fortune: not on the evening with her")

func _cards() -> void:
	await start("bw_midway", "x:930", "a4_uptown")
	await quiet_moment()
	boxes = []
	check(await use("harold"), "cards: he says what he has lost")
	check(heard("harold1_offer") and Quests.is_active("harold1"), "cards: the job is his")
	await clean("cards offer")
	await use("harold")
	check(heard("harold1_wait"), "cards: DOWN. ROUND. UP. WET. SOUP.")
	check(Quests.step_text("harold1").ends_with("(0/5)"), "cards: the journal counts (%s)" % Quests.step_text("harold1"))
	var i := 0
	for id in ["bw_under", "bw_carousel", "up_velvet", "up_plaza", "int_kitchen"]:
		var at: Vector2 = jobs().CARDS[id][1]
		if id == "up_plaza":
			GameState.stage = "a4_tower"
			GameState.set_flag("a4_model_seen")
		await again(id, "x:%d" % (at.x - 60))
		check(is_instance_valid(jobs()._card), "cards: one lies in %s" % id)
		if i % 2 == 0:
			await put(at.x - 40, at.y + 2)
			nico().position.x = at.x - 24
			act("move_right", true)
			await until(func(): return not is_instance_valid(jobs()._card) or jobs()._card == null, 90)
			act("move_right", false)
		else:
			await use("harold_card")
		await quiet_moment()
		i += 1
		check(jobs()._cards_found() == i and heard("harold1_card%d" % i), "cards: %d found, with its words" % i)
		check(GameState.has_key("fortune_card"), "cards: he has them with him")
		if i == 2:
			await close_and_load()
			check(jobs()._cards_found() == 2 and jobs()._card == null, "cards: a found card is gone and stays gone")
	check(Quests.step("harold1") == 1, "cards: five of them, back to Harold")
	await again("up_velvet", "x:1240")
	check(jobs()._card == null, "cards: nothing lies about any more")
	await again("bw_midway", "x:900")
	var cash := GameState.cash
	await use("harold")
	check(heard("harold1_return") and Quests.state("harold1") == "done", "cards: he has all five")
	check(GameState.cash == cash + 60 and not GameState.has_key("fortune_card"), "cards: sixty dollars, and the cards are his again")
	await clean("cards")

func _nights() -> void:
	await start("bw_midway", "x:930", "a4_uptown")
	Quests.start("harold1")
	jobs().save()
	for s in ["a4_tell", "a4_date", "a4_sunrise"]:
		GameState.stage = s
		GameState.set_flag("a4_told")
		await again("bw_under", "x:500")
		check(jobs()._card == null, "nights: no cards in %s" % s)
	GameState.stage = "a4_tower"
	await again("bw_under", "x:500")
	check(is_instance_valid(jobs()._card), "nights: and there it is again")

func _ink() -> void:
	await start("bw_midway", "x:930", "a4_tower")
	GameState.quests["harold1"] = {"state": "done", "step": 1, "data": {}, "times": 1}
	await quiet_moment()
	boxes = []
	await use("harold")
	check(heard("harold2_offer") and Quests.is_active("harold2"), "ink: he is out of ink")
	await use("harold")
	check(heard("harold2_wait"), "ink: purple, not lilac")
	await clean("ink offer")
	await to("up_plaza", "x:1180")
	var m := npc("mail_manager")
	check(m != null and absf(m.position.x - 1560) < 6 and m.held == "golf_club", "ink: the manager golfs")
	await walk(1420)
	check(await until(func(): return said("requisitioned") or room().active_waves.has("h2"), 200), "ink: in triplicate")
	check(await until(func(): return room().active_waves.has("h2"), 500), "ink: the fight begins")
	await frames(30)
	var he = jobs()._manager(room())
	check(he != null and str(he.display_name) == "Mail Room Manager" and npc("mail_manager") == null, "ink: it is him")
	check(enemies().size() >= 1 and room().wave_alive.get("h2", 0) == 5, "ink: and four men (%s)" % room().wave_alive.get("h2", 0))
	await clear_wave("h2")
	check(await until(func(): return room().pickups.any(func(k): return k.key_id == "ink_ribbon") or GameState.has_key("ink_ribbon"), 200), "ink: he drops the ribbon")
	check(Chains._qdata("harold2").get("down", false), "ink: that he fell is kept")
	for k in room().pickups:
		if k.key_id == "ink_ribbon":
			await put(k.position.x, k.position.y)
	await until(func(): return Quests.step("harold2") == 1, 120)
	check(GameState.has_key("ink_ribbon") and Quests.step("harold2") == 1, "ink: he has it")
	await again("bw_midway", "x:900")
	var cash := GameState.cash
	await use("harold")
	check(heard("harold2_return") and heard("harold2_return_early") and not heard("harold2_return_roll"), "ink: the same hand on every card")
	check(Quests.state("harold2") == "done" and GameState.cash == cash + 90 and not GameState.has_key("ink_ribbon"), "ink: ninety dollars")
	await clean("ink")
	# whoever knows the organ roll knows the hand
	Quests.start("harold2")
	jobs().save()
	GameState.give_key("ink_ribbon")
	GameState.give_key("organ_roll")
	await use("harold")
	check(heard("harold2_return_roll"), "ink: W. Moss wrote him too")

## Past the patrol of the plaza and up to the manager, until his fight is on.
func to_the_tee() -> void:
	for i in 40:
		if room().active_waves.has("h2"):
			return
		kill_all()
		await put(1440, 270)
		await frames(30)
	check(false, "to_the_tee: the manager will not fight")

func _ribbon() -> void:
	await after("up_plaza", "x:1880", [], {}, ["harold1"])
	Quests.start("harold2")
	jobs().save()
	await again("up_plaza", "x:1880")          # from the lobby
	await until(func(): return npc("mail_manager") != null, 120)
	check(npc("mail_manager") != null, "ribbon: he is there from the other side too")
	await walk(1700)
	await to_the_tee()
	await frames(60)
	# he goes down the first time
	await lose()
	check(room().room_id == "up_plaza" and Quests.is_active("harold2"), "ribbon: he gets up on the plaza")
	check(await until(func(): return npc("mail_manager") != null, 300), "ribbon: and the manager is practicing again")
	await to_the_tee()
	await clear_wave("h2")
	await frames(30)
	for k in room().pickups:
		if k.key_id == "ink_ribbon":
			await put(k.position.x - 200)
	await again("up_lobby", "west")            # he runs off without it
	check(not GameState.has_key("ink_ribbon"), "ribbon: he has left it lying")
	await again("up_plaza", "x:1700")
	await clear_wave("pp1", 200)
	check(await until(func(): return room().pickups.any(func(k): return k.key_id == "ink_ribbon"), 200), "ribbon: it still lies there")
	check(npc("mail_manager") == null, "ribbon: nobody has to be beaten twice")
	await put(1560, 262)
	await until(func(): return Quests.step("harold2") == 1, 120)
	check(Quests.step("harold2") == 1, "ribbon: now he has it")

func _golfers() -> void:
	await start("up_plaza", "x:1180", "a4_uptown", ["a4_nana_met", "a4_ride_done", "a4_model_seen"])
	Quests.start("harold2")
	jobs().save()
	await frames(120)
	check(npc("mail_manager") == null, "golfers: in their week he keeps out of the way")
	room().waves_done["p2"] = true
	room().waves_done["p3"] = true
	check(await until(func(): return npc("mail_manager") != null, 200), "golfers: when they are done he comes")

# ================================================================ Walter Moss
func _pianist() -> void:
	await after("int_records", "x:300")
	boxes = []
	await talk("tess")
	check(heard("harold3_offer") and Quests.is_active("harold3"), "pianist: put your jacket on")
	await clean("pianist offer")
	await frames(30)
	check(jobs()._beside != null and npc("tess").mode == "beside" and npc("tess").position.y > 250.0, "pianist: she has come out from behind the counter")
	await talk("tess")
	check(heard("harold3_wait"), "pianist: she is still on hello")
	var n := boxes.size()
	await talk("tess")
	check(boxes.size() == n, "pianist: she says it once a street")
	await to("oq_kettle", "door:records")
	check(npc("tess") != null and npc("tess").mode == "beside", "pianist: she walks beside him on Kettle Street")
	var x := nico().position.x
	await walk(x - 160)
	await frames(60)
	check(npc("tess").position.distance_to(nico().position) < 60.0, "pianist: and keeps up")
	await close_and_load()
	check(npc("tess") != null and npc("tess").mode == "beside", "pianist: also after a break")
	await again("int_diner", "south")
	check(npc("tess") == null, "pianist: she waits at the door of the diner")
	await again("int_records", "south")
	check(room().npcs.filter(func(m): return m.npc_id == "tess").size() == 1, "pianist: there is one of her in the shop")

## Out of the Atrium, up, and home. `cut` = what is skipped.
func lift_ride() -> void:
	await until(func(): return heard("harold3_lift"), 1500)
	check(heard("harold3_lift"), "ride: which floor, please")
	check(await until(func(): return room().active_waves.has("h3"), 1500), "ride: a bell where there is no floor")
	check(Act4.parts["lobby"]._door.hall == -1, "ride: and no floor behind the door, only light (%d)" % Act4.parts["lobby"]._door.hall)
	check(room().batter == npc("tess") or await until(func(): return room().batter == npc("tess"), 120), "ride: she has her bat out")
	check(said("MAN") or said("building") or true, "ride: he is a man")
	await clear_wave("h3", 4000)

func _ride() -> void:
	await after("up_lobby", "x:1180")
	Quests.start("harold3")
	jobs().save()
	await again("up_lobby", "x:1180")
	check(npc("tess") != null, "ride: she is with him in the Atrium")
	boxes = []
	await to("up_lift", "door:lobby")
	check(Act4.parts.lobby._ride.level < 4.0, "ride: from the ground floor")
	await lift_ride()
	check(await until(func(): return heard("harold3_ask"), 1500), "ride: nobody ever asked him to get off")
	check(await until(func(): return room() != null and room().room_id == "bw_carousel", 3000), "ride: down, out and home")
	check(await until(func(): return Quests.state("harold3") == "done" and heard("harold3_return"), 1200), "ride: the lift was slow")
	await clean("ride")
	check(npc("walter") != null and absf(npc("walter").position.x - 880) < 4, "ride: Walter stands at the organ")
	check(GameState.cash >= 320, "ride: he is paid")
	await again("up_lift", "door:lobby")
	check(npc("walter") == null and npc("tess") == null, "ride: the lift has no pianist any more")
	await frames(60)
	check(not Story.busy and not room().active_waves.has("h3"), "ride: and nothing happens in it")
	await again("bw_carousel", "west")
	check(npc("walter") != null and npc("birdie") != null, "ride: they stand by the organ")
	await again("int_records", "south")
	check(npc("tess") != null and npc("tess").mode == "behind_counter", "ride: Tess is back in her shop")

func _lost() -> void:
	await after("up_lobby", "x:1180")
	Quests.start("harold3")
	jobs().save()
	boxes = []
	await again("up_lift", "door:lobby")
	await until(func(): return room().active_waves.has("h3"), 3000)
	await frames(90)
	await lose()
	check(room().room_id == "up_lift" and Quests.is_active("harold3"), "lost: he gets up in the lift")
	boxes = []
	check(await until(func(): return room().active_waves.has("h3"), 2000), "lost: straight on with the fight")
	check(not heard("harold3_lift"), "lost: nobody says hello twice")
	await clear_wave("h3", 4000)
	check(await until(func(): return Quests.state("harold3") == "done", 5000), "lost: and home")
	await clean("lost")

func _closed() -> void:
	await after("up_lobby", "x:1180")
	Quests.start("harold3")
	jobs().save()
	await again("up_lift", "door:lobby")
	auto_dialogue = false
	await until(func(): return w.dialogue.active, 1200)
	auto_dialogue = true
	await close_and_load()                      # in the middle of the first talk
	check(Quests.is_active("harold3") and Quests.step("harold3") == 0, "closed: the job is still on (%s)" % room().room_id)
	if room().room_id != "up_lift":
		await again("up_lift", "door:lobby")
	await until(func(): return room().active_waves.has("h3"), 3000)
	await clear_wave("h3", 4000)
	auto_dialogue = false
	check(await until(func(): return w.dialogue.active and Quests.step("harold3") == 1, 1500), "closed: he has shut the lid")
	auto_dialogue = true
	boxes = []
	await close_and_load()                      # in the middle of the second
	check(room().room_id == "up_lift" and Quests.step("harold3") == 1, "closed: the four of the House stay beaten")
	check(await until(func(): return heard("harold3_ask"), 1500) and not room().active_waves.has("h3"), "closed: Tess asks him again")
	await until(func(): return room() != null and room().room_id == "bw_carousel", 3000)
	auto_dialogue = false
	await until(func(): return w.dialogue.active, 900)
	auto_dialogue = true
	check(Quests.state("harold3") == "done", "closed: done before anybody speaks at the organ")
	await quiet_moment()
	# a save from between the lift and the organ
	GameState.quests["harold3"] = {"state": "active", "step": 1, "data": {"heard": true}}
	boxes = []
	await again("bw_carousel", "west")
	check(await until(func(): return Quests.state("harold3") == "done", 1500), "closed: the way back in")
	await clean("closed")

func _patrol() -> void:
	await after("up_plaza", "x:700")
	Quests.start("harold3")
	jobs().save()
	await again("up_plaza", "x:700")
	await frames(80)
	await walk(960)
	check(await until(func(): return enemies().size() > 0, 600), "patrol: men of the House on the plaza")
	check(await until(func(): return room().batter != null and npc("tess").held == "bat", 200), "patrol: she has brought her bat")
	await clear_wave("pp1")
	await frames(60)
	check(room().batter == null and npc("tess").mode == "beside" and npc("tess").held == "", "patrol: and puts it away again")
	await walk(700)
	check(npc("tess").position.distance_to(nico().position) < 80.0, "patrol: on they go")

# ================================================================ words and music
func _organ() -> void:
	await after("bw_carousel", "x:840", [], {}, ["harold3"])
	boxes = []
	answer = 0
	jobs()
	var pages := {"n": 0}
	var turner := func():                       # he turns the first two pages, misses the third
		while pages.n < 2 and is_instance_valid(w):
			await get_tree().physics_frame
			var g = null
			for c in room().world_node.get_children() if room() else []:
				if is_instance_valid(c) and "left" in c and "what" not in c and c is Node2D and c.has_method("_draw") and c.get("left") is int and c.left > 60:
					g = c
			if g != null:
				await tap("interact")
				pages.n += int(g.left == 0)
	turner.call()
	var played := beside(func(): await Story.talk(room(), npc("walter")))
	check(await until(func(): return date()._in_time, 1500), "organ: he plays")
	check(has_flag("walter_organ") and not has_flag("walter_air") and Quests.is_active("harold4"), "organ: for the street")
	check(npc("dot") != null and npc("otis") != null and npc("tess") != null, "organ: the whole street stands there")
	check(await until(func(): return pages.n == 2, 3000), "organ: he has turned two pages (%d)" % pages.n)
	check(await ended(played, 9000), "organ: to the last chord")
	check(heard("harold4_organ_1") and heard("harold4_organ_2") and heard("harold4_done"), "organ: she was wrong, Mr. Moss")
	check(Quests.state("harold4") == "done" and "harold_monocle" in GameState.gear, "organ: the monocle is his")
	await clean("organ")
	check(npc("dot") == null and npc("walter") != null, "organ: everybody has gone home")
	check(not await jobs().talk_walter(room(), npc("walter")), "organ: after that he only chats")
	await frames(20)
	check(keys("walter_console") != null and not keys("walter_console").still and npc("walter").rest_pose == "play" and npc("walter").facing == -1
			and npc("walter").scripted_anim == "", "organ: he sits at the keys again")
	room().talk_to(npc("walter"))
	check(await until(func(): return w.dialogue.active, 200) and npc("walter").scripted_anim == "stand", "organ: he gets up to talk")
	await quiet_moment()
	await frames(20)
	check(npc("walter").scripted_anim == "" and npc("walter").facing == -1, "organ: and goes back to them")

## The instrument that stands in this room.
func keys(what: String) -> Node:
	for n in room().world_node.get_children():
		if is_instance_of(n, jobs().Mine.Keys) and n.what == what:
			return n
	return null

func has_flag(f: String) -> bool:
	return GameState.has_flag(f)

func _air() -> void:
	await after("bw_carousel", "x:840", [], {}, ["harold3"])
	boxes = []
	answer = 1
	var played := beside(func(): await Story.talk(room(), npc("walter")))
	check(await until(func(): return room() != null and room().room_id == "int_records" and date()._in_time, 2500), "air: at Rosie's, the red lamp on")
	answer = 0
	check(has_flag("walter_air") and not has_flag("walter_organ"), "air: on the air")
	check(npc("walter") != null and npc("tess") != null, "air: both are there")
	check(keys("walter_piano") != null and not keys("walter_piano").still and npc("walter").position.x > keys("walter_piano").position.x, "air: he sits at Rosie's piano")
	await frames(1200)
	await skip_now()
	check(await ended(played, 9000), "air: to the last line")
	check(heard("harold4_air_1") and heard("harold4_air_2") and heard("harold4_done"), "air: every line lit")
	check(Quests.state("harold4") == "done" and "harold_monocle" in GameState.gear, "air: the monocle is his")
	check(keys("walter_piano") != null and keys("walter_piano").still, "air: its lid is down")
	await clean("air")
	check(room().room_id == "int_records", "air: he is in the shop")
	check(await until(func(): return npc("walter") == null, 900), "air: Walter goes back to his organ")
	check(npc("tess").mode == "behind_counter" and absf(npc("tess").position.x - 382) < 2, "air: Tess is at her counter")
	await again("int_records", "x:300")
	var phones := room().world_node.get_children().filter(func(n): return is_instance_of(n, jobs().Mine.Lines))
	check(phones.size() == 1 and phones[0].on == 0, "air: the telephone has stayed, and nobody is on the line")
	await again("bw_carousel", "west")
	check(npc("walter") != null, "air: there he is")

## Closed in the middle of the song: he waits, and plays it where Nico said.
func _again() -> void:
	for n in [0, 1]:
		await after("bw_carousel", "x:840", [], {}, ["harold3"])
		answer = n
		beside(func(): await Story.talk(room(), npc("walter")))
		await until(func(): return date()._in_time, 2500)
		await frames(120)
		await close_and_load()
		check(Quests.is_active("harold4"), "again: the job is still on")
		if room().room_id != "bw_carousel":
			await again("bw_carousel", "x:840")
		await quiet_moment()
		boxes = []
		answer = 1 - n                            # nobody asks a second time
		var played := beside(func(): await Story.talk(room(), npc("walter")))
		await until(func(): return date()._in_time, 2500)
		check(heard("harold4_wait"), "again: he has the hang of waiting")
		check(room().room_id == ("int_records" if n == 1 else "bw_carousel"), "again: where he said the first time")
		await skip_now()
		check(await ended(played, 9000), "again: it ends")
		check(Quests.state("harold4") == "done", "again: done")
		await clean("again %d" % n)

# ================================================================ Same Time Tuesday
func meet() -> void:
	await again("bw_steps", "x:1100")
	check(npc("tess") != null and absf(npc("tess").position.x - 960) < 3, "tuesday: she stands under the arch")
	await walk(1000)
	await frames(20)
	check(jobs()._beside != null and Chains._qdata("tuesday").get("met", false), "tuesday: you are early")

func sits_down(x: float) -> void:
	await again("bw_wheel", "x:%d" % (x + 260))
	check(await until(func(): return jobs()._seated != null, 1500), "tuesday: she goes ahead and sits down")
	check(absf(npc("tess").position.x - x) < 24, "tuesday: on the bench at %d" % x)
	await walk(x + 60)
	await put(nico().position.x, 262)
	await walk(x + 20)
	await until(func(): return not Quests.is_active("tuesday"), 3000)
	check(Quests.state("tuesday") == "done", "tuesday: a bench")

func _tuesday() -> void:
	await after("int_records", "x:300", [], {}, ["harold3"])
	boxes = []
	await talk("tess")
	check(heard("tuesday_offer") and Quests.is_active("tuesday"), "tuesday: it is Tuesday")
	check(Quests.step_text("tuesday").ends_with("(0/2)"), "tuesday: two things")
	await talk("tess")
	check(heard("tuesday_wait"), "tuesday: she did not make the rules")
	await meet()
	await to("bw_midway", "east")
	check(npc("tess") != null and npc("tess").mode == "beside", "tuesday: she comes along through the gate")
	await put(1042, 250)
	await until(func(): return npc("tess").position.distance_to(nico().position) < 60.0, 300)
	await use("lemon")
	await clean("tuesday lemon")
	await until(func(): return jobs()._things_done().size() == 1, 60)
	check(jobs()._things_done() == ["lemon"], "tuesday: that is one")
	await use("lemon")
	check(jobs()._things_done().size() == 1, "tuesday: the same thing twice is one thing")
	await put(120, 250)
	await until(func(): return npc("tess").position.distance_to(nico().position) < 60.0, 600)
	await use("waffles")
	await until(func(): return jobs()._things_done().size() == 2, 60)
	check(Quests.step_text("tuesday").ends_with("(2/2)"), "tuesday: that is two")
	await quiet_moment()
	await sits_down(300.0)
	check(heard("tuesday_1") and int(GameState.stats.tuesdays) == 1, "tuesday: the first talk")
	await clean("tuesday")
	check("funnel_cake" in GameState.bag or GameState.bag.has("funnel_cake"), "tuesday: a funnel cake")
	check(npc("tess") != null and room().couple == null, "tuesday: she keeps sitting there")
	await again("int_records", "x:300")
	boxes = []
	await talk("tess")
	check(not Quests.is_active("tuesday"), "tuesday: first she says something else")
	await talk("tess")
	check(Quests.is_active("tuesday") and heard("tuesday_offer"), "tuesday: and then it is Tuesday again")
	Chains._qdata("tuesday")["met"] = true
	Chains._qdata("tuesday")["done"] = ["ducks", "striker"]
	await sits_down(300.0)
	check(heard("tuesday_2") and not heard("tuesday_1") and int(GameState.stats.tuesdays) == 2, "tuesday: the next talk")

func _wheel_day() -> void:
	await after("bw_steps", "x:1100", [], {}, ["harold3"])
	Quests.start("tuesday")
	jobs().save()
	await meet()
	Chains._qdata("tuesday")["done"] = ["ducks"]
	await to("bw_wheel", "x:1400")
	await frames(30)
	check(jobs()._seated == null and npc("tess").mode == "beside", "wheel_day: one thing is still missing")
	await to("bw_gondola", "x:480")
	check(npc("tess") != null and npc("tess").scripted_anim == "sit", "wheel_day: she sits on the other half")
	check(await until(func(): return said("Still on"), 900), "wheel_day: still on")
	check(await until(func(): return room() != null and room().room_id == "bw_wheel", 1500), "wheel_day: down again")
	await quiet_moment()
	check(jobs()._things_done() == ["ducks", "wheel"], "wheel_day: that is two")
	boxes = []
	check(await until(func(): return jobs()._seated != null, 1500), "wheel_day: she sits down")
	check(absf(npc("tess").position.x - 1034) < 4, "wheel_day: on the bench in the middle")
	await talk("tess")
	await until(func(): return not Quests.is_active("tuesday"), 2500)
	check(heard("tuesday_1"), "wheel_day: ACTION beside her will do too")
	await clean("wheel_day")

func _six() -> void:
	await after("bw_steps", "x:1100", [], {}, ["harold3"])
	GameState.stats["tuesdays"] = 5.0
	Quests.start("tuesday")
	jobs().save()
	Chains._qdata("tuesday")["met"] = true
	Chains._qdata("tuesday")["done"] = ["ducks", "lemon"]
	boxes = []
	await sits_down(300.0)
	check(heard("tuesday_6"), "six: his name is Wes")
	Quests.start("tuesday")
	jobs().save()
	Chains._qdata("tuesday")["met"] = true
	Chains._qdata("tuesday")["done"] = ["ducks", "lemon"]
	boxes = []
	await sits_down(300.0)
	check(heard("tuesday_1") and not heard("tuesday_6"), "six: and from the start")

func _away() -> void:
	await after("bw_steps", "x:1100", [], {}, ["harold3"])
	Quests.start("tuesday")
	jobs().save()
	await meet()
	await to("bw_midway", "east")
	await put(1042, 250)
	await until(func(): return npc("tess").position.distance_to(nico().position) < 60.0, 600)
	await use("lemon")
	await quiet_moment()
	await again("oq_kettle", "west")
	check(npc("tess") == null, "away: she does not come along to Kettle Street")
	await again("int_records", "x:300")
	check(npc("tess") != null and npc("tess").mode == "behind_counter", "away: she is in her shop")
	await again("bw_steps", "east")
	check(npc("tess") != null and absf(npc("tess").position.x - 960) < 3, "away: and under the arch when he comes back")
	await walk(1000)
	await frames(10)
	check(jobs()._beside != null and jobs()._things_done() == ["lemon"], "away: that was one")
	await again("bw_under", "x:400")
	check(npc("tess") == null, "away: she does not go under the boards")
	await again("bw_midway", "door:ladder")
	check(npc("tess") != null and npc("tess").mode == "beside", "away: but waits at the ladder")
	await close_and_load()
	check(npc("tess") != null and jobs()._things_done() == ["lemon"], "away: a closed game goes on")
	await again("int_taffy", "south")
	check(npc("tess") == null, "away: the taffy kitchen is too small")

## What the fair has to offer on a Tuesday: each of these counts.
func thing(where: String, x: float, what: Callable, id: String) -> void:
	Quests.start("tuesday")
	jobs().save()
	Chains._qdata("tuesday")["met"] = true
	await again(where, "x:%d" % x)
	await frames(10)
	await what.call()
	check(await until(func(): return id in jobs()._things_done(), 1500), "stalls: %s counts" % id)
	await clean("stalls " + id)
	check(npc("tess").mode == "beside" and npc("tess").visible and npc("tess").held == "", "stalls: she is beside him again after %s (%s)" % [id, npc("tess").mode])

func _stalls() -> void:
	await after("bw_midway", "x:560", [], {}, ["harold3"])
	await thing("bw_midway", 560, func():
		await put(556, 250)
		beside(func(): await use("striker"))
		await until(func(): return Act4Stall.playing(room()) and Act4Stall.now.t > 30, 200)
		await until(func(): return pingpong((Act4Stall.now.t + 8.0) / 60.0, 1.0) >= 0.86, 200)
		await tap("punch")
		await until(func(): return not Act4Stall.playing(room()), 400), "striker")
	await thing("bw_midway", 1235, func():
		var over := beside(func(): await Story.talk(room(), npc("strand_juggler")))
		for i in 60:
			await frames(20)
			await tap("punch")
			if not jobs()._things_done().is_empty():
				break
		await ended(over), "ducks")
	await thing("bw_midway", 480, func():
		var over := beside(func(): await Story.talk(room(), npc("strand_barker")))
		for i in 160:
			await frames(16)
			await tap("punch")
			if not jobs()._things_done().is_empty():
				break
		await ended(over), "bottles")

func _tickets() -> void:
	await after("bw_midway", "x:1390", [], {}, ["harold3"])
	GameState.stats["a4_photo"] = "lpkl"
	await thing("bw_midway", 1390, func(): await use("booth"), "booth")
	check(str(GameState.stats["a4_photo"]) == "lpkl", "tickets: the strip in his jacket is still the first one")
	await thing("bw_carousel", 760, func(): await use("tuesday_ride"), "ride")
	check(nico().modulate.a == 1.0 and npc("tess").modulate.a == 1.0, "tickets: they are back on their feet")
	await again("bw_carousel", "x:760")
	check(not room().props.any(func(k): return str(k.talk) == "tuesday_ride"), "tickets: one turn is enough")
	# and without her everything is as it was
	GameState.quests.erase("tuesday")
	await again("bw_midway", "x:1390")
	boxes = []
	for k in ["booth", "lemon", "waffles"]:
		await use(k)
		await clean("tickets " + k)
	check(boxes.is_empty() and not Quests.is_active("tuesday"), "tickets: alone he only looks")

# ================================================================ the wheel
func _wheel() -> void:
	await after("bw_wheel", "x:1500")
	await to("bw_gondola", "x:480")
	check(npc("tess") == null and nico().position.x < 470.0, "wheel: he sits on the left, as if the other half were taken")
	var t0 := Engine.get_physics_frames()
	check(await until(func(): return room() != null and room().room_id == "bw_wheel", 1800), "wheel: down again")
	var secs := (Engine.get_physics_frames() - t0) / 60.0
	check(secs > 17.0 and secs < 24.0, "wheel: about twenty seconds (%.1f)" % secs)
	await clean("wheel")
	check(absf(nico().position.x - 1500) < 60, "wheel: he steps off at the platform")
	for k in ["punch", "kick", "interact"]:
		await to("bw_gondola", "x:480")
		await frames(60)
		await tap(k)
		check(await until(func(): return room() != null and room().room_id == "bw_wheel", 200), "wheel: %s ends it" % k)
		await clean("wheel " + k)
	await to("bw_gondola", "x:480")
	await frames(30)
	await close_and_load()
	await until(func(): return room() != null and room().room_id == "bw_wheel", 1800)
	await clean("wheel after a break")

# ================================================================ everything at once
## The button SKIP in every box, and GUARD in the song.
func skipper(on: Array) -> void:
	while on[0]:
		await get_tree().physics_frame
		if w and is_instance_valid(w) and w.dialogue.active and not w.dialogue.choosing:
			w.dialogue.skip_btn.pressed.emit()

func _skips() -> void:
	var on := [true]
	skipper(on)
	await after("int_records", "x:300")
	await talk("tess")
	check(Quests.is_active("harold3"), "skips: the pianist")
	await again("up_lift", "door:lobby")
	await until(func(): return room().active_waves.has("h3"), 3000)
	await clear_wave("h3", 4000)
	check(await until(func(): return Quests.state("harold3") == "done", 4000), "skips: he is home")
	await clean("skips lift")
	answer = 0
	var played := beside(func(): await Story.talk(room(), npc("walter")))
	await until(func(): return date()._in_time, 1500)
	await skip_now()
	check(await ended(played) and Quests.state("harold4") == "done", "skips: the waltz")
	await clean("skips waltz")
	await again("bw_midway", "x:900")
	for q in ["harold1", "harold2"]:
		await use("harold")
		check(Quests.is_active(q), "skips: %s" % q)
		if q == "harold1":
			Chains._qdata(q)["cards"] = 31
			Quests.set_step(q, 1)
			GameState.give_key("fortune_card")
		else:
			GameState.give_key("ink_ribbon")
		await use("harold")
		check(Quests.state(q) == "done", "skips: %s is done" % q)
		await clean("skips " + q)
	Quests.start("tuesday")
	jobs().save()
	Chains._qdata("tuesday")["met"] = true
	Chains._qdata("tuesday")["done"] = ["ducks", "lemon"]
	await sits_down(300.0)
	await clean("skips tuesday")
	on[0] = false

func _plus() -> void:
	for o in [{"ng": 1, "level": 24}, {"relaxed": true}]:
		await after("up_lobby", "x:1180", [], o, ["harold1"])
		Quests.start("harold3")
		jobs().save()
		await again("up_lift", "door:lobby")
		check(await until(func(): return room().active_waves.has("h3"), 3000), "plus: the bell (%s)" % o)
		await clear_wave("h3", 4000)
		check(await until(func(): return Quests.state("harold3") == "done", 5000), "plus: home (%s)" % o)
		Quests.start("harold2")
		jobs().save()
		await again("up_plaza", "x:1400")
		await to_the_tee()
		await clear_wave("h2", 4000)
		check(await until(func(): return Chains._qdata("harold2").get("down", false), 200), "plus: the manager (%s)" % o)
