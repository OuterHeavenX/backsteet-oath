extends "res://tests/after_base.gd"
## What the evenings after the story do to a save, and what a save does to them: games finished in 1.8.0 and before, broken books,
## New Game+, a browser closed at any moment. The three saves in fixtures/saves_1_8_0 were played by the bot with the released game.

const PARTS := ["old", "broken", "there_and_back", "again", "second", "bag", "halfway", "sheet", "left", "small", "lost", "held_back"]
const OLD := "res://tests/fixtures/saves_1_8_0/save_%s.json"

func _load(path: String) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	GameState.reset_new_game()
	GameState.from_dict(d.data)
	Story.busy = false
	await _world()

func _old() -> void:
	await _load(OLD % "finished")
	check(After.lamps.count() == 0 and Pay.have() == 0 and GameState.has_flag("act4_done") and room() != null, "old: a game finished in 1.8.0 goes on, with an empty book (%s)" % JSON.stringify(GameState.after))
	check(After.lamps.look().is_empty() and After.job == null, "old: and nobody says lamp before Eli does")
	check(After.parts.story.due("int_diner") == "", "old: Dot has her word first")
	GameState.set_flag("act4_welcomed")
	check(After.parts.story.due("int_diner") == "ah_list" or not After.wants("ah_list"), "old: Eli has something to show him in the diner (%s)" % After.parts.story.due("int_diner"))
	GameState.set_flag("lamp_list")
	var got: Array = After.lamps.look()
	check(got.size() == 14 and After.lamps.count() == 14, "old: without a single side job fourteen lamps burn (%d)" % got.size())
	await _load(OLD % "finished_all")
	GameState.set_flag("lamp_list")
	After.lamps.look()
	check(After.lamps.count() == 28, "old: with every side job twenty-eight (%d)" % After.lamps.count())
	check(GameState.has_prize("pass"), "old: which is enough for the night bus")
	await _load(OLD % "underline")
	check(GameState.stage == "underline" and room() != null and nico() != null, "old: a game in the middle goes on where it was (%s)" % GameState.stage)
	check(GameState.check("gate:calls") == GameState.has_flag("calls_told"), "old: the calls begin with her words, not before")
	GameState.set_flag("calls_told")
	check(GameState.check("gate:calls") and not GameState.check("gate:lamps") and not GameState.check("gate:bigtop") and not GameState.check("gate:line"), "old: calls from the Underline on, the rest after the ending")
	for f in ["dockgate", "final", "floodgate", "return_home", "rooftops", "rook", "tess_raid", "tess_roof", "underline", "warehouse"]:
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/saves_1_7_2/save_%s.json" % f))
		GameState.reset_new_game()
		GameState.from_dict(d.data)
		check(GameState.after == {} and After.lamps.count() == 0, "old: %s from 1.7.2 comes without a book" % f)

## Whatever somebody has done to the file: the game starts, and what can be understood is kept.
func _broken() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 30, "list": true})
	var good: Dictionary = GameState.to_dict().duplicate(true)
	var books := {
		"not a table": 7, "a list": [1, 2], "empty": {}, "words": "lamps",
		"lamps as a list": {"lamps": ["pier_01"]}, "a number for a table": {"calls": 3, "story": "x", "purse": [], "prizes": 1, "wear": "cone", "line": false},
		"nonsense inside": {"lamps": {"pier_01": "one", "x": {}}, "purse": {"tickets": "many"}, "wear": {"nico": 5}, "brass": {"left": 900, "turned": 3}, "stripes": "two"},
		"too much": {"purse": {"tickets": 99999999, "ever": -4}, "stripes": -3, "brass": {"left": -2}}}
	for what in books:
		var d := good.duplicate(true)
		d["after"] = books[what]
		GameState.reset_new_game()
		GameState.from_dict(JSON.parse_string(JSON.stringify(d)))
		check(GameState.after is Dictionary, "broken, %s: there is a book" % what)
		check(Pay.have() >= 0 and Pay.have() <= 9999 and GameState.stripes() >= 0 and After.lamps.turns_left() <= Content.after.lamps.lamps.filter(func(l): return l.get("key", false)).size(), "broken, %s: its numbers are sound (%d, %d)" % [what, Pay.have(), After.lamps.turns_left()])
		check(GameState.worn("nico") == "" and not GameState.has_prize("cone"), "broken, %s: nobody wears a rumor" % what)
		if w and is_instance_valid(w):
			w.queue_free()
			await get_tree().process_frame
			await get_tree().process_frame
		Story.busy = false
		await _world()
		await frames(130)
		GameState.set_flag("lamp_list")        # with the book went the list; Eli shows it once more
		After.lamps.look()
		check(room() != null and nico() != null and After.lamps.count() >= 12, "broken, %s: and the evening begins (%d lamps)" % [what, After.lamps.count()])

## Everything there is to have, through the file and back, twice.
func _there_and_back() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 100})
	for id in After.prizes.table():
		After.prizes.give(id)
	After.prizes.wear("nico", "crown")
	After.prizes.wear("biscuit", "cone")
	After.prizes.wear("song", "rec_tide")
	Pay.add_tickets(812)
	After.lamps.give_key()
	GameState.after["calls"] = {"won": 41, "taken": 47, "heat": {"old_quarter": 7}, "best": {"nc_oq_first": [3, 3]}}
	GameState.after["story"] = {"list": 1, "drum": 4, "told_drum": 212, "sign": [[0.1, 0.4], [0.35, 0.72]]}
	GameState.after["line_ever"] = {"services": 12, "lost": ["runner", "twins"], "depth": 5}
	GameState.set_flag("nc_word_oq")
	var once = JSON.parse_string(JSON.stringify(GameState.to_dict()))
	GameState.reset_new_game()
	check(GameState.after == {}, "there and back: a new game knows nothing of it")
	GameState.from_dict(once)
	var twice = JSON.parse_string(JSON.stringify(GameState.to_dict()))
	check(JSON.stringify(once.get("after")) == JSON.stringify(twice.get("after")), "there and back: twice through the file and not a word is lost")
	check(After.lamps.count() == 100 and Pay.have() >= 812 and GameState.worn("nico") == "crown" and GameState.worn("biscuit") == "cone", "there and back: lamps, tickets, a crown and a dog with a cone")
	check(GameState.check("calls>=41 & !calls>=42 & ah:drum>=4 & line:lost>=2 & line:services>=12 & !line:services>=13"), "there and back: conditions read it")
	check(GameState.after.story.told_drum is int and GameState.after.story.sign[1][0] is float, "there and back: whole numbers stay whole, the signature stays a signature")

## New Game+: the city keeps its light, the story begins again and nobody says why there is more of it.
func _again() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 60})
	After.prizes.give("cone")
	After.prizes.wear("nico", "cone")
	for f in ["nc_uptown_1", "bt_2a", "sx_day", "ah_letter_3", "lamp_list", "prize_seen", "act4_done"]:
		GameState.set_flag(f)
	GameState.set_flag("boss_boggs")
	var n: int = After.lamps.count()
	GameState.start_new_game_plus()
	check(GameState.stage == "intro" and After.lamps.count() == n and GameState.has_flag("nc_uptown_1") and GameState.has_flag("sx_day"), "again: the lamps burn on (%d)" % After.lamps.count())
	check(not GameState.has_flag("act4_done") and not GameState.has_flag("boss_boggs"), "again: the story has not happened")
	check(not GameState.check("gate:calls") and not GameState.check("gate:lamps") and not GameState.check("gate:bigtop") and not GameState.check("gate:line") and not GameState.check("gate:prizes"), "again: and nothing of the evenings is open")
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	Story.busy = false
	await _world()
	await frames(200)
	check(room() != null and w.hud.job.plate_t <= 0.0 and not w.top_menu() is LampMenu, "again: no plate and no map in the first act")
	var loud: Array = []
	for r in Content.after.get("story", {}).get("due", []):
		if GameState.check(str(r[2])):
			loud.append(r[0])
	check(loud.is_empty(), "again: none of the scenes after the ending is due (%s)" % ", ".join(loud))

## The story told again with everything found already: no lamp sends him anywhere before the story does, and Tess knows nobody yet.
func _second() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 40})
	for f in ["bt_open", "sx_lift", "sx_hatch"]:
		GameState.set_flag(f)
	GameState.after["story"] = {"list": 1, "found": 4095, "given": 0, "card": 1, "phone": 1, "tent": 1, "off": 1}
	GameState.after["calls"] = {"won": 9}
	GameState.start_new_game_plus()
	SaveService.save_game()
	await close_and_load()
	for stage in ["intro", "underline", "a4_pier"]:
		GameState.set_stage(stage)
		var open: Array = After.lamps.list().filter(func(l): return not After.lamps.way(l).is_empty()).map(func(l): return l.id)
		check(open.is_empty(), "second, %s: no bus to where he has not been (%s)" % [stage, ", ".join(open.slice(0, 5))])
		check(After.parts.story.due("int_records") in ["", "ah_calls"], "second, %s: and Tess says nothing they have not lived through (%s)" % [stage, After.parts.story.due("int_records")])
	check(After.objective() == "", "second: nothing of the evenings is in the objective (%s)" % After.objective())
	for h in After.parts.hats.own().get("hats", []):
		After.parts.hats._map("best")[h.id] = [2, 90]
	for ids in After.parts.odds.WHERE.values():
		for id in ids:
			GameState.set_flag("nc_odd_" + id)
	var seen := 0
	for told in [false, true]:                 # nobody of theirs stands in the streets before Tess has told him about the calls
		GameState.set_stage("market")
		if told:
			GameState.set_stage("neon")
			GameState.set_stage("underline")
			GameState.set_flag("calls_told")
		for r in ["oq_chainlot", "cm_canalwalk", "iy_foundry"]:
			w.change_room(r, "x:420", true)
			await frames(150)
			var marks: Array = room().world_node.get_children().filter(func(c): return c is OddThings.Drawn)
			var men: Array = After.parts.hats.own().get("hats", []).filter(func(h): return npc(str(h.comes[0])) != null)
			check(room().room_id == r and (told or marks.is_empty() and men.is_empty()), "second, %s: %d marks and %d men with hats %s" % [r, marks.size(), men.size(), "now" if told else "too early"])
			seen += marks.size() + men.size() if told else 0
	check(seen > 1, "second: after the telephone they are there again (%d)" % seen)

## Letters that were still in his bag when the story began again: they wait there until its second ending.
func _bag() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 40})
	GameState.after["story"] = {"list": 1, "found": 1 + 16 + 1024, "given": 0, "l5b": 1}
	check(not After.parts.opening.pause_card().is_empty(), "bag: after the ending the pause menu shows them")
	GameState.start_new_game_plus()
	SaveService.save_game()
	await close_and_load()
	GameState.set_stage("act2")
	check(After.parts.opening.pause_card().is_empty(), "bag: in a new telling it does not")
	for row in [["cm_pier", "hollis_sister"], ["bw_carousel", "birdie"], ["int_diner", "dot"]]:
		w._load_room(row[0], "x:400")
		await quiet_moment()
		var n: NPC = npc(row[1])
		if n == null:
			n = room().spawn_npc(row[1], str(Act4Part.SPRITES.get(row[1], row[1])), nico().position + Vector2(40, 0), {"mode": "idle"})
		var took := [false]
		(func(): took[0] = await After.talk(room(), n)).call()
		await frames(200)
		check(not took[0] and not GameState.has_flag("ah_letter_5") and int(GameState.after.story.given) == 0, "bag: %s hears nothing of a letter (%s, %d)" % [row[1], took[0], int(GameState.after.story.given)])

## New Game+ begun in the middle of Opening Day and of a service: after the second ending neither goes on by itself.
func _halfway() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 60})
	GameState.after["story"] = {"list": 1, "asked": 1, "day": 3}
	GameState.after["line"] = {"on": true, "sec": 2, "stop": 1, "step": "doors", "hand": [], "took": [], "used": [], "rec": {}}
	GameState.start_new_game_plus()
	for f in flags_until("epilogue"):
		GameState.set_flag(f)
	GameState.stage = "epilogue"
	GameState.room = "oq_brickrow"
	GameState.spawn = "x:700"
	SaveService.save_game()
	await close_and_load()
	await frames(120)
	check(After.job == null and room().room_id == "oq_brickrow", "halfway: he wakes up in his street, and no job runs (%s, %s)" % [After.job, room().room_id])
	check(GameState.check("ah:asked & !ah:day"), "halfway: she will ask about Saturday again")
	check(not After.parts.line.resumes("sx_landing"), "halfway: the old service has gone home")

## The browser is closed while the sheet lies open that has just brought the twenty-fifth lamp: paid once, and the big map still comes.
func _sheet() -> void:
	await evening("oq_kettle", "x:700", {"lit": Content.after.lamps.lamps.filter(func(l): return not l.id in ["bt_1a", "sx_day"]).slice(0, 24).map(func(l): return l.id)})
	GameState.set_flag("calls_told")
	await frames(130)
	var had: int = After.lamps.count()
	for l in After.lamps.list():
		if After.lamps.count() >= 24:
			break
		if not After.lamps.burns(l.id):
			After.lamps.burning()[l.id] = After.lamps.count() + 1
	check(After.lamps.count() == 24, "sheet: twenty-four burn (%d, %d)" % [had, After.lamps.count()])
	check(After.start(After.parts.calls), "sheet: a call runs (%s)" % After.why_not())
	GameState.set_flag("bt_1a")
	var purse := Pay.have()
	After.finish(After.parts.calls, {"title": "T", "xp": 100, "cash": 50, "tickets": 5})
	check(await until(func(): return w.top_menu() is ResultSheet, 300), "sheet: it lies there")
	var cash := GameState.cash
	check(After.lamps.count() == 25 and Pay.have() == purse + 8, "sheet: paid, and twenty-five burn (%d, %d)" % [After.lamps.count(), Pay.have() - purse])
	await close_and_load()
	check(After.job == null and GameState.cash == cash and Pay.have() == purse + 8, "sheet: closed and opened again, nothing is paid twice and nothing is gone")
	check(await until(func(): return w.top_menu() is LampMenu and w.top_menu().milestone == 25, 600), "sheet: the map of the twenty-fifth comes after all")
	await until(func(): return w.top_menu() == null, 900)
	await close_and_load()
	await frames(300)
	check(w.top_menu() == null and After.lamps._marks.is_empty(), "sheet: once")

## Off to the title in the middle of a mural or a round, and into another game: nothing of the old one stands in its way.
func _left() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 20})
	After.lamps._plates.append("bt_1a")
	After.lamps._marks.append(50)
	After.lamps._busy = true
	Chains.paint_running = "paint1"
	Story.ladder_active = true
	Story.sparring = true
	await evening("oq_kettle", "x:700", {"lamps": 20})
	await frames(5)
	check(not "bt_1a" in After.lamps.untold() and After.lamps._marks.is_empty() and not After.lamps._busy, "left: no plate of another game")
	await quiet_moment()
	check(After.why_not() == "", "left: and an evening can begin (%s)" % After.why_not())

## Knocked out, and the page is closed while the sheet with the bad news still lies there: he wakes up as he would have after its button,
## and not with the one point of health he lay there with.
func _lost() -> void:
	var ways := {
		"a call": func():
			await evening("oq_kettle", "x:700", {"lamps": 28})
			After.parts.calls.take("nc_oq_suds", 0, true)
			await until(func(): return After.parts.calls.kind != null and nico() != null and not room().cutscene and not w.transitioning, 900),
		"the tent": func():
			await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
			await curtain_up(3, 2)}
	for what in ways:
		await ways[what].call()
		await frames(60)
		check(After.job != null, "lost: %s has begun" % what)
		floor_him()
		var over := await until(func(): return w.top_menu() is ResultSheet, 1800)
		check(over, "lost: %s ends with its sheet" % what)
		if not over:
			continue
		check(nico().hp <= 0, "lost: %s: he lies there" % what)
		await close_and_load()
		check(nico().hp == GameState.max_hp() and GameState.hp == GameState.max_hp(), "lost: %s, the page closed on the sheet: he is well again (%d of %d)" % [what, nico().hp, GameState.max_hp()])
		check(not nico().dead and w.can_open_menu(), "lost: %s: and on his feet" % what)
	# half a life, as after a bout at the gym, stays half a life: the save asks what he will get up with, not what is left while he lies
	await evening("oq_kettle", "x:700", {"lamps": 28})
	nico().hp = 0
	GameState.hp = 71
	w.autosave()
	check(GameState.hp == 71, "lost: saving takes nothing away from it (%d)" % GameState.hp)
	GameState.hp = 1
	await close_and_load()
	check(nico().hp == 71, "lost: he gets up with what he was given (%d)" % nico().hp)

func _small() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 100})
	for id in After.prizes.table():
		After.prizes.give(id)
	var best := {}
	for c in Content.after.calls.calls:
		best[c.id] = [9, 3]
	GameState.after["calls"] = {"won": 400, "taken": 444, "best": best, "met": {}, "heat": {}, "top": {}}
	var pts: Array = []
	for i in 160:
		pts.append([snappedf(i / 160.0, 0.001), snappedf(absf(sin(i * 0.2)), 0.001)])
	GameState.after["story"] = {"sign": pts}
	var size := JSON.stringify(GameState.to_dict().get("after")).length()
	check(size < 8192, "small: the fullest book is %d letters long" % size)
	await _between_rounds()

## A hat changed in the 3-2-1 of Big Mo's cup, and the page closed: the cup he has paid for begins again, and Mae is where she belongs.
func _between_rounds() -> void:
	for at in [["nm_backalley", "bigmo", "cup_running", []], ["int_rec", "mae", "ladder_running", ["ladder_champion"]]]:
		await evening(at[0], "x:420", {"lamps": 28, "flags": at[3]})
		if at[1] == "bigmo":
			Quests.start("cup")
		After.prizes.give("lampshade")
		await quiet_moment()
		check(npc(at[1]) != null, "between rounds: %s is there" % at[1])
		w.autosave()
		var before := FileAccess.get_file_as_string(SaveService.slot_path(SaveService.current_slot))
		GameState.set_flag(at[2])
		Story.busy = true
		room().lock_exits(true, "")
		if at[1] == "mae":
			for on in [true, false]:
				Story.ladder_active = on
				w.open_pause()
				await frames(3)
				var save: Array = _buttons_of(w.top_menu()).filter(func(b): return _said(b).begins_with("Save Game"))
				check(save.size() == 1 and save[0].disabled == on, "between rounds: by hand it can be saved %s" % ("after the bout" if on else "again"))
				w.close_all_menus()
				await frames(3)
		var m := PrizeMenu.wear_only()
		w.push_menu(m)
		await frames(5)
		m._show("lampshade")
		m._go()
		check(GameState.worn("nico") == "lampshade" and FileAccess.get_file_as_string(SaveService.slot_path(SaveService.current_slot)) == before, "between rounds: %s: a hat, and nothing is saved in the middle of it" % at[2])
		w.close_all_menus()
		Story.busy = false
		SaveService.save_game()
		await close_and_load()
		if at[1] == "bigmo":
			check(await until(func(): return Story.cup_timer > 0.0 and enemies().size() == 2, 900), "between rounds: a save from there: the cup he has paid for begins again")
			for i in 3:
				await until(func(): return enemies().size() >= [2, 3, 4][i], 900)
				kill_all()
				await frames(20)
			check(await until(func(): return Quests.state("cup") == "done", 1200) and "champion_wraps" in GameState.gear, "between rounds: and can be won")
		check(await until(func(): return not GameState.has_flag(at[2]) and npc(at[1]) != null, 900), "between rounds: a save from there: %s is there" % at[1])

## Big Mo holds his pipe, and he leaves for the title in the middle of the cup: in the game he opens then, nobody hands him one he never had.
func _held_back() -> void:
	await evening("nm_backalley", "x:420", {"lamps": 28})
	Quests.start("cup")
	await quiet_moment()
	nico().equip_weapon("pipe")
	GameState.set_flag("cup_entry")
	check(await until(func(): return Story.held_weapon_for_cup == "pipe" and nico().held == "", 600), "held back: Big Mo has the pipe")
	GameState.room = "oq_kettle"
	GameState.spawn = "x:700"
	GameState.set_flag("cup_running", false)
	SaveService.save_game()
	await close_and_load()
	await quiet_moment()
	check(Story.held_weapon_for_cup == "" and nico().held == "", "held back: and in the next game it is gone ('%s', '%s')" % [Story.held_weapon_for_cup, nico().held])
