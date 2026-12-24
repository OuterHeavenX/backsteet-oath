extends "res://tests/after_tale_tests.gd"
## The same story in the orders nobody thought of: one kind of evening and nothing else, the second telling, a game that is closed in the
## middle of a scene, a dog and a crate at his side, old saves. What a player reads at the top and hears is written down as in the tale.

const ORDERS := ["calls", "letters", "second", "second_all", "broken", "bye", "company", "plain", "old", "shop", "minute", "evening"]

func all_parts() -> Array:
	return ORDERS

func top() -> String:
	return Story.objective_text()

## What a scene may only say when something else has been heard: [scene, what has to come first].
const KNOWS := [["ah_drum2", "ah_drum1"], ["ah_drum3", "ah_drum2"], ["ah_drum5_1", "ah_drum4_2"], ["ah_drum6_1", "ah_drum5_1"], ["ah_drum7_1", "ah_drum6_1"], ["ah_drum8_1", "ah_drum7_1"],
	["ah_price", "ah_arthur_after_1"], ["ah_ask_tess", "ah_price"], ["ah_day", "ah_ask_tess"], ["ah_reply1", "ah_cap"], ["ah_reply2_1", "ah_reply1"], ["ah_l11_a", "ah_l11_ask"], ["ah_off2", "ah_off1"],
	["ah_off3", "ah_off2"], ["ah_off4", "ah_off3"], ["ah_off5", "ah_off4"], ["ah_off6", "ah_off5"], ["ah_off7", "ah_off6"], ["ah_off9", "ah_off7"], ["ah_off10", "ah_off9"], ["ah_roof_1", "ah_drum8_1"]]

func in_order(what: String) -> void:
	for row in KNOWS:
		if row[0] in came:
			check(row[1] in came and came.find(row[1]) < came.find(row[0]), "%s: %s knows of %s (%s)" % [what, row[0], row[1], came])
	for id in came:
		if str(id).begins_with("ah_") and not str(id) in ["ah_tent_walter", "ah_list_again"] and not Content.lines(id).is_empty() and not talk_row(id):
			check(came.count(id) == 1, "%s: %s is heard once (%d)" % [what, id, came.count(id)])

func talk_row(id: String) -> bool:
	for who in Content.npc_talk:
		for row in Content.npc_talk[who]:
			if str(row.get("say", "")) == id:
				return true
	return false

func calls_and_shop(rounds: int, each: int, lamps_each: int) -> void:
	for i in rounds:
		calls(each)
		for l in After.lamps.list():
			if str(l.id).begins_with("nc_") and not After.lamps.burns(l.id) and lamps_each > 0 and After.lamps.count() < 28 + (i + 1) * lamps_each:
				GameState.set_flag(l.id)
				After.lamps.burning()[l.id] = After.lamps.count() + 1
				After.lamps.lit.emit(l.id)
		await visit("int_records")
		say("     off %s, %d calls" % [B().get("off", 0), int(s().book("calls").won)])

# ---------------------------------------------------------------- calls, then the tunnel, then the tent
func _calls() -> void:
	await from_save("finished_all")
	await settle("the save")
	await visit("int_diner")
	await visit("int_records")
	await calls_and_shop(14, 3, 3)
	for id in ["int_diner", "oq_roof", "int_diner"]:
		await visit(id)
	check("ah_m50" in came or After.lamps.count() < 50, "calls: fifty lamps are noticed (%d)" % After.lamps.count())
	say("came after the calls: %s" % [came])
	in_order("calls")
	check("carousel" in top() or "Kessler" in top(), "calls: the top says what else waits (%s)" % top())
	for q in ["train4", "harold3"]:
		GameState.quests[q] = {"state": "done", "step": 0}
	await visit("ul_station", "x:300")
	await speak("otis")
	await visit("ul_vault", "x:380")
	for id in ["sx_salt", "sx_canal", "sx_kettle", "sx_sea"]:
		await station(id)
	await visit("int_diner")
	await speak("price")
	await visit("int_records")
	await speak("tess")
	await speak("tess", false)
	await opening_day()
	for i in 3:
		await visit("int_diner")
	await visit("bw_carousel", "x:900")
	await speak("birdie")
	for no in range(1, 9):
		await evening_won(no)
		await visit("int_records")
	say("came: %s" % [came])
	say("book: %s" % [B()])
	in_order("calls")

# ---------------------------------------------------------------- letters and telephones out of turn
func _letters() -> void:
	await from_save("finished_all")
	await settle("the save")
	# down the line before Eli has read the mail, and up again
	GameState.quests["train4"] = {"state": "done", "step": 0}
	await visit("ul_vault", "x:380")
	await visit("ul_station", "x:300")
	say(" before the list > %s, offers %s" % [top(), room().offers.map(func(x): return x.id)])
	await visit("int_diner")
	await visit("ul_station", "x:300")
	await speak("otis")
	await visit("ul_vault", "x:380")
	for id in ["sx_salt", "sx_canal"]:
		await station(id)
	for i in 11:
		o().letter_found()
	say(" eleven letters > %s, card %s" % [top(), o().pause_card()])
	await visit("bw_carousel", "x:900")
	await speak("birdie")
	await speak("birdie")
	for no in [10, 4, 1, 9]:
		await letter(no)
	await station("sx_kettle")
	await station("sx_sea")
	await visit("int_diner")
	await speak("price")
	await visit("int_records")
	await speak("tess")
	await speak("tess", false)
	await opening_day()
	for i in 4:
		await visit("int_diner")
	lamps(45)
	await visit("int_diner")
	await visit("sx_sea", "x:600")
	await speak("arthur")
	await visit("sx_sea", "x:600")
	await speak("arthur")
	say(" reply %s, telephone %s > %s" % [B().get("reply"), B().get("phone"), top()])
	await visit("ul_vault", "x:380")
	for no in [2, 3, 5, 6, 7, 8]:
		await letter(no)
	await visit("bw_carousel", "x:900")
	await speak("birdie", false)
	await settle("birdie runs")
	await visit("oq_kettle", "x:900")
	check(s().letter("found", 12) and room().offers.any(func(x): return x.id == "letter12"), "letters: the twelfth is for his own door")
	say("came: %s" % [came])
	say("book: %s" % [B()])
	in_order("letters")

# ---------------------------------------------------------------- the second telling
const ROOMS := ["int_records", "int_diner", "oq_roof", "oq_kettle", "ul_vault", "ul_station", "bw_steps", "bw_carousel"]

func again_with(n: int, more: Dictionary, without: Array) -> void:
	await finished("", more, n, without)
	var stays: Dictionary = GameState.after.duplicate(true)
	GameState.start_new_game_plus()
	check(GameState.after.lamps == stays.lamps, "second %d: the lamps burn on" % n)
	came.clear()
	for stage in STAGES.keys() + ["epilogue"]:
		for f in flags_until(stage):
			GameState.set_flag(f)
			if str(f).begins_with("boss_"):
				GameState.bosses[str(f).substr(5)] = true
		GameState.stage = stage
		if stage == "epilogue":
			break
		var from := came.size()
		for id in ["int_records", "oq_kettle"]:
			await w.change_room(id, "x:300")
			await frames(200)
			if After.job != null:                      # her four men again: they have their own suite
				After.parts.calls.give_up()
				await settle("her four men")
		say(" %d, %s: due %s, line3 %s, list %s, top %s, came %s" % [n, stage, ROOMS.map(func(r): return s().due(r)).filter(func(x): return x != ""), s().line3(), GameState.has_flag("lamp_list"), top(), came.slice(from)])
		check(not came.slice(from).any(func(x): return str(x).begins_with("ah_") and not str(x).left(8) in ["ah_calls", "ah_off1", "ah_off2", "ah_drum1"]), "second %d, %s: the evenings keep quiet (%s)" % [n, stage, came.slice(from)])
	GameState.quests["harold3"] = {"state": "done", "step": 0}
	for id in ROOMS + ["int_diner", "int_records"]:
		await visit(id)
	say(" %d came: %s" % [n, came])
	say(" %d book: %s   keys %s   notes %s" % [n, B(), GameState.key_items, GameState.notes])
	check(came.count("ah_list_again") == 1, "second %d: the list is found again, once" % n)
	check(not "ah_list_1" in came, "second %d: nobody explains the list twice" % n)

func _second() -> void:
	await again_with(0, {"drum": 0, "off": 0}, EVERYTHING.keys().filter(func(k): return not k in ["drum", "off", "list"]))
	await again_with(40, {"drum": 4, "off": 4, "found": 127, "given": 15, "day": 2, "phone": 1}, ["opened", "reply", "l11a", "plaque", "bench", "home", "kid", "m50", "m75", "price", "asked", "day"])

func _second_all() -> void:
	await again_with(100, {"roof": 1, "wed": 1, "wed_file": 1, "off": 10}, [])
	check("A hundred lamps, and one" in top(), "second 100: nothing is left to do (%s)" % top())

## The telephone in the winding house rings, and he has to go there.
func pick_up() -> void:
	check(await until(func(): return room() != null and room().offers.any(func(x): return x.id == "phone"), 1200), "it rings")
	await until(func(): return not w.transitioning and not SceneFlow.is_black() and nico().control_enabled, 600)
	nico().position = After.parts.callers.VAULT_PHONE + Vector2(10, 10)
	await frames(30)
	await tap("interact", 3)

# ---------------------------------------------------------------- closed in the middle
## [room, book, without, lamps, flags to take away, name, the box at which it is closed]
func _broken() -> void:
	for row in [["ah_list_1", "int_diner", {}, ["list"], 28], ["ah_calls", "int_records", {"off": 3}, [], 28], ["ah_off3", "int_records", {"off": 2, "drum": 4}, ["roof"], 60],
			["ah_m50", "int_diner", {}, ["m50", "m75"], 60], ["ah_m75", "int_diner", {}, ["m75"], 80], ["ah_m25_1", "oq_roof", {}, ["m25"], 40], ["ah_reply1", "int_diner", {}, ["reply"], 60],
			["ah_phone_1", "ul_vault", {}, ["phone", "arthur", "plaque", "price", "asked", "day", "opened", "reply"], 40], ["ah_phone_after", "ul_vault", {"phone": 1}, [], 60],
			["ah_drum4_1", "int_records", {"drum": 3, "drum_at": 1}, [], 60], ["ah_drum8_1", "int_records", {"drum": 7}, [], 60], ["ah_home_0", "int_records", {"drum": 7}, ["home"], 60],
			["ah_plaque_1", "bw_steps", {}, ["plaque", "opened", "day", "asked", "price", "reply", "bench"], 60], ["ah_roof_1", "oq_roof", {}, [], 100], ["ah_roof_2", "oq_roof", {}, [], 100]]:
		await finished("", row[2], row[4], row[3])
		if row[0] == "ah_calls":
			GameState.set_flag("calls_told", false)
		w.change_room(row[1], "x:%d" % int(float(Content.room(row[1]).width) * 0.5))
		if row[1] == "ul_vault":
			await pick_up()
		var there: bool = await until(func(): return w.dialogue.active and (row[0] in came or row[0] == "ah_calls" and came.any(func(x): return str(x).begins_with("ah_calls"))), 3600)
		check(there, "broken: %s has begun (%s)" % [row[0], came])
		var known := came.duplicate()
		await close_and_load()
		_listen()
		came.clear()
		await settle("broken " + row[0])
		await visit(row[1])
		say("BROKEN %s: before %s, after %s, room %s, book %s, top %s" % [row[0], known, came, room().room_id, [B().get("drum"), B().get("phone"), B().get("plaque"), B().get("roof", 0), B().get("wed", 0)], top()])

## The words of a guardian who is beaten for the first time belong to whoever closes the game in the middle of them.
func _bye() -> void:
	for row in [["sx_salt", 1, "sx_boggs_after"], ["sx_canal", 2, "sx_reed_after"], ["sx_kettle", 3, "sx_crisp_after"]]:
		await finished("sx_landing", {}, 40, ["price", "asked", "day", "opened", "reply", "l11a", "plaque", "arthur", "hatch", "bench"])
		await settle("the landing")
		GameState.after["line"] = {"on": true, "from": "landing", "sec": row[1], "stop": 0, "seed": 7, "hand": [], "took": [], "used": [], "out": [], "through": 0, "rec": {}, "bun": 0, "heat": 0, "hot": 0, "wish": "",
			"last": {}, "depth": row[1], "step": "cards", "words": row[0], "kinds": [], "gangs": []}
		GameState.set_flag(row[0] + "_open")
		GameState.room = row[0]
		GameState.spawn = "x:500"
		SaveService.save_game(SaveService.current_slot)
		var all: Array = Content.lines(row[2]).map(func(l): return str(l[2]).left(30))
		var last: String = str(Content.lines(row[2])[-1][2]).left(30)
		var heard_: Array = []
		for n in 2:
			heard_ = []
			await close_and_load()
			w.dialogue.line_shown.connect(func(_n): heard_.append(w.dialogue.full_text.left(30)))
			check(await until(func(): return heard_.any(func(x): return x in all), 1800), "bye %s: his words come on try %d (%s)" % [row[0], n + 1, heard_])
		check(await until(func(): return last in heard_, 3600), "bye %s: to the last of them (%s)" % [row[0], heard_])
		check(await until(func(): return After.parts.line.step == "cards" and not room().cutscene and not w.dialogue.active, 2400), "bye %s: and the service goes on" % row[0])
		check(not GameState.after.line.has("words"), "bye %s: they are said" % row[0])
		heard_ = []
		if row[0] != "sx_kettle":
			await close_and_load()
			w.dialogue.line_shown.connect(func(_n): heard_.append(w.dialogue.full_text.left(30)))
			await frames(300)
			check(not heard_.any(func(x): return x in all), "bye %s: once (%s)" % [row[0], heard_])
		if After.job != null:
			After.parts.line.dropped() if After.parts.line.has_method("dropped") else null
			After.job = null

# ---------------------------------------------------------------- the next call by way of the shop
func _shop() -> void:
	await finished("int_canteen", {"drum": 7, "home": 1, "off": 3}, 60)
	var c: Node = After.parts.calls
	check(s().due("int_records") == "ah_off4", "shop: a moment is due (%s)" % s().due("int_records"))
	After.start(c)
	c.run += 1
	await play(func(): await c._shop("ah_off4", c.run), 12000)
	check(came.count("ah_off4") == 1, "shop: it is heard once (%s)" % [came])
	check(int(B().home) == 2, "shop: one visit is one visit (%d)" % int(B().home))
	c._no_curtain()
	After.over(c)
	c.state = ""
	await visit("oq_kettle")
	await visit("int_records")
	check(int(B().home) == 3, "shop: and so is the next (%d)" % int(B().home))

# ---------------------------------------------------------------- with fast text, large letters, relaxed, without hints
func _plain() -> void:
	Settings.text_speed = 2
	Settings.large_text = true
	Settings.difficulty = "relaxed"
	Settings.show_hints = false
	await tale()
	_all_done()
	Settings.text_speed = 1
	Settings.large_text = false
	Settings.difficulty = "normal"

# ---------------------------------------------------------------- what he has with him
const COMPANY := [["ah_off3", "int_records", {"off": 2, "drum": 4}, [], 60], ["ah_m50", "int_diner", {}, ["m50", "m75"], 60], ["ah_phone_1", "ul_vault", {}, ["phone", "arthur", "plaque", "price", "asked", "day", "opened",
	"reply"], 40], ["ah_drum4_1", "int_records", {"drum": 3, "drum_at": 1}, [], 60], ["ah_plaque_1", "bw_steps", {}, ["plaque", "opened", "day", "asked", "price", "reply", "bench"], 60], ["ah_list_1", "int_diner", {}, ["list"], 28],
	["ah_m25_1", "oq_roof", {}, ["m25"], 40], ["ah_roof_1", "oq_roof", {}, [], 100]]

func _company() -> void:
	for how in ["dog", "tuna", "pipe", "hat", "low"]:
		for row in COMPANY:
			await finished("oq_kettle", row[2], row[4], row[3])
			if how == "dog":
				GameState.set_flag("follower_biscuit")
			elif how == "hat":
				GameState.after.get_or_add("prizes", {})
				After.prizes.give("inspector")
				After.prizes.wear("nico", "inspector")
			god = how != "low"
			w.change_room(row[1], "x:%d" % int(float(Content.room(row[1]).width) * 0.5))
			await until(func(): return room() != null and room().room_id == row[1] and nico() != null, 600)
			if how in ["tuna", "pipe"]:
				nico().equip_weapon(how)
			elif how == "low":
				nico().hp = 3
				GameState.hp = 3
			elif how == "dog":
				check(npc("biscuit") != null, "company dog: he is in %s" % row[1])
			if row[1] == "ul_vault":
				await pick_up()
			check(await until(func(): return w.dialogue.active and row[0] in came, 3000), "company %s: %s begins (%s)" % [how, row[0], came])
			await frames(20)
			await snap("%s_%s" % [how, row[0]])
			check(row[0] != "ah_roof_1" or nico().held == "", "company %s: he asks her with empty hands" % how)
			await settle("company %s, %s" % [how, row[0]])
			check(how != "low" or GameState.hp > 0, "company low, %s: he stands" % row[0])
	god = true

# ---------------------------------------------------------------- old saves
func _old() -> void:
	_loud = OS.get_environment("LOG") != ""
	for dir in ["saves_1_3/save_final", "saves_1_7_2/save_final", "saves_1_7_2/save_tess_raid", "saves_1_7_2/save_tess_roof", "saves_1_8_0/save_finished", "saves_1_8_0/save_finished_all"]:
		if w and is_instance_valid(w):
			w.queue_free()
			await frames(2)
		var text := FileAccess.get_file_as_string("res://tests/fixtures/%s.json" % dir)
		check(SaveService.import_text(text, SaveService.current_slot), "old %s: it is taken" % dir)
		check(SaveService.load_game(SaveService.current_slot), "old %s: it loads" % dir)
		Story.busy = false
		came.clear()
		await _world()
		_listen()
		await settle("old " + dir)
		say("OLD %s: stage %s, act4 %s, room %s > %s" % [dir, GameState.stage, GameState.has_flag("act4_done"), room().room_id, top()])
		if not GameState.has_flag("act4_done"):
			for id in ["int_records", "int_diner", "oq_kettle"]:
				await w.change_room(id, "x:300")
				await frames(300)
				say("    %s: due %s, came %s, black %s > %s" % [id, s().due(id), came, SceneFlow.is_black(), top()])
			continue
		for id in ["int_diner", "oq_kettle", "int_diner", "oq_kettle", "int_records"]:
			var n: int = After.lamps.count()
			await visit(id)
			say("    %s: %d -> %d lamps, came %s > %s" % [id, n, After.lamps.count(), came, top()])
		calls(3)
		GameState.set_flag("nc_old_quarter_1")
		await visit("int_records")
		say("    after three calls: %d lamps, came %s > %s" % [After.lamps.count(), came, top()])

# ---------------------------------------------------------------- the first minute after the ending
func _minute() -> void:
	_loud = OS.get_environment("LOG") != ""
	for how in ["new", "welcomed", "all"]:            # just after the ending; Dot has had her word; every job of 1.8.0 done
		if how == "all":
			await from_save("finished_all")
		else:
			await start("int_diner", "x:300", "epilogue", ["act4_welcomed", "postgame_welcomed"] if how == "welcomed" else [], {"level": 16})
		came.clear()
		_listen()
		var was := ""
		var from := Engine.get_physics_frames()
		for i in 60 * 90:
			await frames(1)
			var now := "top '%s' | hint '%s' | box '%s' | menu %s" % [top(), w.hud.hint_label.text if "hint_label" in w.hud else "", w.dialogue.full_text.left(40) if w.dialogue.active else "", w.top_menu()]
			if now != was:
				was = now
				say("MINUTE %5.1f s  %s" % [(Engine.get_physics_frames() - from) / 60.0, now])
			if i % 60 == 0 and nico() != null and not room().cutscene and not w.dialogue.active:
				nico().position.x = minf(nico().position.x + 6.0, room().width - 60.0)
			var m: Control = w.top_menu()
			if m != null and i % 200 == 199:
				await snap("minute_map_" + how)
				m.close()
		check(GameState.has_flag("lamp_list") and "three lines blinking" in top(), "minute, %s: within a minute and a half he has the list, and knows where to go (%s)" % [how, top()])

# ---------------------------------------------------------------- the last letter
## With nothing but his own letter in the bag it is evening on Kettle Street, and not any more when he comes back after it.
func _evening() -> void:
	await finished("int_canteen", {"given": 2047}, 60)
	GameState.city_flags().erase("ah_letter_12")
	await visit("oq_kettle", "x:960")
	check(room().vis.mood == "evening", "evening: the lamps are on (%s)" % room().vis.mood)
	await snap("evening_street")
	nico().position = Vector2(1030, 232)
	await frames(10)
	await tap("interact", 3)
	await until(func(): return w.dialogue.active, 900)
	await frames(40)
	await snap("evening_door")
	await settle("letter 12", 200.0)
	check("ah_l12_a" in came and room().vis.mood == "evening", "evening: as long as he is there")
	nico().position = Vector2(960, 260)
	await frames(60)
	await snap("evening_after")
	await visit("int_diner")
	await visit("oq_kettle", "x:960")
	check(room().vis.mood == "", "evening: and then the street is as always (%s)" % room().vis.mood)
	await snap("evening_over")
	# a call in this street has its own night
	await finished("int_canteen", {"given": 2047}, 60)
	After.start(After.parts.calls)
	await w.change_room("oq_kettle", "x:300")
	check(room().vis.mood == "", "evening: not in a call (%s)" % room().vis.mood)
	After.over(After.parts.calls)
