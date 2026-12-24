extends "res://tests/after_base.gd"
## What goes on meanwhile: which scene is due where, and the scenes of scripts/after/story.gd and opening.gd.

const PARTS := ["due", "pointers", "mail_wait", "to_the_tent", "old_jobs", "by_the_map", "down_there", "coffee", "not_one_silent", "drawer", "looks", "she_is_out"]

func _due() -> void:
	await evening("int_canteen", "x:300", {"level": 18, "lamps": 28})
	var s: Node = After.parts.story
	check(After.parts.opening.book() == s.book() and After.parts.opening.own() == s.own(), "due: both files write into one book")
	for row in Content.after.story.due + Content.after.story.after_bout + Content.after.story.line3:
		var id := str(row[0])
		check([Content.dialogue, Content.bubbles, Content.captions].any(func(d): return d.keys().any(func(k): return str(k).begins_with(id))), "due: %s has words" % id)
	s.book()["home"] = 1
	for i in 2:
		var shop := Room.new()
		shop.room_id = "int_records"
		s._visits(shop)
		s._visits(shop)                          # on the way to the next call the room is asked twice
		check(s.book().home == 2 + i, "due: visits count, each of them once")
		shop.free()
	s.set_letter("found", 3)
	check(s.letter("found", 3) and not s.letter("found", 1) and s.next_letter() == 1, "due: letters are bits")
	check(GameState.check("ah:found"), "due: and the conditions read the book")
	s.book()["told_drum"] = 6
	check(Story.format_text("At {told_drum}: {lamps}, {lamps_less}") == "At 0:06: twenty-eight, twenty-seven", "due: words of its own")

## Whoever only reads the line at the top of the screen, the journal and the lamp map finds everything: each of them names the next step
## exactly as long as it is one.
func _pointers() -> void:
	await evening("int_canteen", "x:300", {"level": 22, "lamps": 50})
	for f in ["act4_welcomed", "calls_told", "bt_open", "bt_met", "sx_lift", "sx_salt_open", "sx_canal_open"]:
		GameState.set_flag(f)
	var s: Node = After.parts.story
	var calm := {"list": 1, "card": 1, "tent": 1, "phone": 1, "salt": 2, "off": 10, "m25": 1, "drum": 2}
	GameState.after["story"] = calm.duplicate()
	check("mail car" in Story.objective_text(), "pointers: the first letters (%s)" % Story.objective_text())
	var letter: Dictionary = After.lamps.lamp("ah_letter_2")
	check("mail car" in str(After.lamps.way(letter).get("says", "")) and After.lamps.way(letter).has("do"), "pointers: the lamp of a letter names the mail car (%s)" % [After.lamps.way(letter)])
	s.book()["canal"] = 1
	check("THE MAIL" in str(After.lamps.way(letter).get("says", "")), "pointers: and then the door (%s)" % [After.lamps.way(letter)])
	s.set_letter("found", 2)
	check(not After.lamps.way(letter).has("says") and After.lamps.way(letter).has("do"), "pointers: and once it is in the bag it goes straight there (%s)" % [After.lamps.way(letter)])
	check("Dot" in Story.objective_text() and s.due("int_diner") == "ah_m50", "pointers: fifty lamps, and Dot waits (%s, %s)" % [Story.objective_text(), s.due("int_diner")])
	s.book()["m50"] = 1
	check(not "Dot" in Story.objective_text() and s.due("int_diner") == "", "pointers: and then she does not (%s, %s)" % [Story.objective_text(), s.due("int_diner")])
	for l in After.lamps.list().slice(50, 75):
		GameState.after.lamps[l.id] = After.lamps.count() + 1
	check("stop talking" in Story.objective_text() and s.due("int_diner") == "ah_m75", "pointers: at seventy-five they whisper there (%s, %s)" % [Story.objective_text(), s.due("int_diner")])
	s.book()["m75"] = 1
	check(not "stop talking" in Story.objective_text() and s.due("int_diner") == "", "pointers: once (%s)" % Story.objective_text())
	check("hundred lamps" in Story.objective_detail(), "pointers: the journal speaks of the lamps (%s)" % Story.objective_detail())
	# the cage is new: that first. Once he has been down, the short way to the tent is not hidden behind the long one to the sea.
	for k in ["canal", "m50", "m75", "salt"]:
		s.book()[k] = 1
	s.book().erase("tent")
	GameState.set_flag("bt_open", false)
	GameState.after["line_ever"] = {}
	check("cage" in Story.objective_text(), "pointers: the telephone has rung, and the cage waits (%s)" % Story.objective_text())
	GameState.after.line_ever["services"] = 1
	check("Birdie" in Story.objective_text(), "pointers: he has been down, and Birdie has found something (%s)" % Story.objective_text())
	s.book()["tent"] = 1
	GameState.set_flag("bt_open")
	check("cage" in Story.objective_text(), "pointers: the tent stands: down again (%s)" % Story.objective_text())
	# the line is not there yet: the map names the step that is next, not the one after it
	GameState.set_flag("sx_lift", false)
	s.book().erase("phone")
	check("telephone" in str(After.parts.line.lamp_way({}).get("says", "")), "pointers: first the telephone (%s)" % [After.parts.line.lamp_way({})])
	s.book().erase("card")
	check("Otis" in str(After.parts.line.lamp_way({}).get("says", "")), "pointers: before that, Otis (%s)" % [After.parts.line.lamp_way({})])

## A patrol is about, and he has a letter for her: she only chats, and he is told what to do first. When nobody is left she takes it.
func _mail_wait() -> void:
	await evening("cm_canalwalk", "x:360", {"level": 22, "lamps": 40})
	for f in ["act4_welcomed", "calls_told", "bt_open", "bt_met", "sx_lift", "sx_salt_open", "sx_canal_open"]:
		GameState.set_flag(f)
	GameState.after["story"] = {"list": 1, "card": 1, "tent": 1, "phone": 1, "salt": 2, "canal": 1, "off": 10, "m25": 1, "drum": 2}
	GameState.give_key("mailbag")
	var s: Node = After.parts.story
	s.set_letter("found", 6)
	await frames(60)
	var sal := npc("sal")
	check(sal != null, "mail_wait: Sal is on the canal")
	var foe: Enemy = room().spawn_enemy("rats_brawler", Vector2(sal.position.x + 260.0, 300.0)) if room().has_method("spawn_enemy") else null
	if foe == null:
		return
	foe.frozen = true
	await frames(10)
	check(room().combat_active(), "mail_wait: somebody is in the way")
	var told := func(): return w.hud.toast_box.get_children().any(func(c): return "behind you" in str(c.get_meta("said", [""])[0]))
	check(await press_at("sal"), "mail_wait: she answers")
	check(await until(told, 90), "mail_wait: first the ones behind you")
	await quiet_moment()
	check(not s.letter("given", 6), "mail_wait: and she has no letter yet")
	kill_all()
	await until(func(): return not room().combat_active(), 900)
	await quiet_moment()
	check(await press_at("sal"), "mail_wait: again")
	check(await until(func(): return s.letter("given", 6), 1200), "mail_wait: now she takes it")

# ---------------------------------------------------------------- who only reads the screen
## Nobody of the gangs is about.
func alone() -> void:
	for i in 40:
		if not room().combat_active():
			return
		kill_all()
		await frames(15)

## Whatever they say, to its end; a letter is read and put away.
func hear_out() -> void:
	var free := 0
	for i in 3600:
		await frames(1)
		var card: Array = w.ui_layer.get_children().filter(func(c): return c is LetterCard)
		if not card.is_empty() and i % 40 == 0:
			card[0].turn_over()
		free = free + 1 if card.is_empty() and room() != null and nico() != null and not Story.busy and not room().cutscene and not w.dialogue.active and not SceneFlow.is_black() and not w.transitioning else 0
		if free > 20:
			return
	check(false, "he has his hands free again (busy %s, scene %s, menu %s, room %s)" % [Story.busy, room().cutscene, w.top_menu(), room().room_id])

## Stands him in front of whatever is within `far` of him, one spot after the other: what a button would do there, in the words on the button.
func round_here(far: float = 170.0) -> Array:
	var x := nico().position.x
	var res: Array = []
	for dx in range(-int(far), int(far) + 1, 14):
		for y in [room().walk_top + 6.0, room().walk_top + 30.0]:
			nico().position = room().clamp_ground(Vector2(x + dx, y))
			var c: Dictionary = room().find_context(nico())
			if not c.is_empty():
				var who = c.get("node")
				var said := str(c.get("label", ""))
				if who is NPC:
					said = who.npc_id
				elif c.has("door"):
					said = "to " + str(c.door.get("to", ""))
				if not said in res:
					res.append(said)
	nico().position.x = x
	return res

## The button beside a dark lamp, pressed. True = he is in room `id`.
func take_me(lamp_id: String, id: String) -> bool:
	var way: Dictionary = After.lamps.way(After.lamps.lamp(lamp_id))
	if not way.has("do"):
		return false
	await alone()
	await hear_out()
	After.lamps.open_map(str(After.lamps.lamp(lamp_id).place))
	await frames(20)
	var m := w.top_menu() as LampMenu
	if m == null:
		return false
	m.hurry()
	if m.unknown.is_empty():
		for i in m.groups.size():
			for k in m.groups[i].size():
				if m.groups[i][k].id == lamp_id:
					m.turned[i] = k
					m._choose_lamp(i)
	check(m.go.visible and str(way.get("says", m.says.text)) == m.says.text, "%s: the map shows its words and the button (%s)" % [lamp_id, m.says.text])
	m._go()
	var there := await until(func(): return room() != null and room().room_id == id and not w.transitioning and w.top_menu() == null and nico() != null, 900)
	await frames(60)
	return there

func book_of(b: Dictionary, flags: Array = [], quests: Dictionary = {}) -> void:
	GameState.after["story"] = b.duplicate()
	for r in Content.rooms:                    # he knows the town, or nobody from there would call
		if not Content.rooms[r].has("after"):
			GameState.visited[r] = true
	for f in flags:
		GameState.set_flag(f)
	for q in quests:
		GameState.quests[q] = {"state": "active" if quests[q] is int else str(quests[q]), "step": quests[q] if quests[q] is int else 0, "data": {}}
	w.hud.refresh_objective()

## Between Eli's list and the first evening. The tent is up when Walter is back, and nobody says so but the line at the top.
func _to_the_tent() -> void:
	await evening("int_canteen", "x:300", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed"]})
	book_of({"list": 1, "off": 10})
	check("Rosie's Records" in str(After.lamps.way(After.lamps.lamp("nc_uptown_1")).get("says", "")), "to_the_tent: before Tess has asked him a lamp of the calls names her")
	check(await take_me("nc_uptown_1", "oq_kettle") and "to int_records" in round_here(), "to_the_tent: and brings him to her door")
	GameState.set_flag("calls_told")
	check("the tent" not in Story.objective_text() and "loft" in Story.objective_text(), "to_the_tent: then Birdie (%s)" % Story.objective_text())
	check(await take_me("bt_3b", "bw_carousel"), "to_the_tent: the lamps of the tent bring him to her, though nobody has found it")
	await hear_out()
	if int(After.parts.story.book().get("tent", 0)) == 0:
		check(await press_at("birdie"), "to_the_tent: she answers")
	check(await until(func(): return int(After.parts.story.book().get("tent", 0)) == 1, 900), "to_the_tent: she has shown him what she has")
	await hear_out()
	check("pianist" in Story.objective_text() and "Rosie's Records" in Story.objective_text(), "to_the_tent: a pianist is missing, and it says who knows (%s)" % Story.objective_text())
	check(await take_me("bt_1a", "oq_kettle") and "to int_records" in round_here(), "to_the_tent: it brings him to Tess and not to Birdie once more")
	await w.change_room("int_records", "x:380")
	await hear_out()
	for i in 3:                                 # (she may have something else on her mind first)
		if not Quests.is_active("harold3"):
			check(await press_at("tess"), "to_the_tent: she answers")
			await frames(60)
			await hear_out()
	check(await until(func(): return Quests.is_active("harold3"), 600), "to_the_tent: and puts her jacket on")
	await hear_out()
	check("Atrium" in Story.objective_text(), "to_the_tent: with her to the elevator (%s)" % Story.objective_text())
	check(Quests.step_text("harold3") == str(After.lamps.way(After.lamps.lamp("job_harold")).get("says", "")), "to_the_tent: his own lamp says the step (%s)" % [After.lamps.way(After.lamps.lamp("job_harold"))])
	Quests.set_step("harold3", 1)
	check("carousel" in Story.objective_text(), "to_the_tent: home with him (%s)" % Story.objective_text())
	GameState.quests["harold3"] = {"state": "done", "step": 0}
	await evening_goes_on("bw_midway", "x:1000")
	check(GameState.has_flag("bt_open") and "tent is up" in Story.objective_text(), "to_the_tent: he is back, and it says that the tent is up (%s)" % Story.objective_text())
	check("to bw_under" in round_here(40.0), "to_the_tent: down this ladder")
	GameState.after.story["card"] = 1
	GameState.after.story["phone"] = 1
	GameState.set_flag("sx_lift")
	check("tent is up" in Story.objective_text(), "to_the_tent: also when there is a lift to take (%s)" % Story.objective_text())
	await w.change_room("bw_under", "x:930")
	await hear_out()
	check("to bw_bigtop" in round_here(40.0), "to_the_tent: and there is its door (%s)" % [round_here(40.0)])
	await w.change_room("bw_bigtop", "x:1100")
	await until(func(): return GameState.has_flag("bt_met"), 600)
	check(not "tent is up" in Story.objective_text(), "to_the_tent: once he has been there it is said no more (%s)" % Story.objective_text())
	check("carousel" in str(After.lamps.way(After.lamps.lamp("job_harold")).get("says", "")), "to_the_tent: the waltz waits at the organ")

func evening_goes_on(id: String, spawn: String) -> void:
	await w.change_room(id, spawn)
	await frames(80)

## The old jobs: the lamp brings him to whoever has the work, or, when he is at it, to where the step he is at can be done.
func _old_jobs() -> void:
	await evening("int_canteen", "x:300", {"cash": 5000, "flags": ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_met"], "lit": []})
	var none := {"list": 1, "off": 10, "tent": 1, "card": 1, "off_at": 1}
	book_of(none)
	for l in After.lamps.list():
		if not l.has("go") or GameState.check(After.lamps.condition(l)):
			continue
		var there: Dictionary = After.lamps.way(l)
		check(await take_me(l.id, str(l.go[0])), "old_jobs: %s: he is there" % l.id)
		await hear_out()
		var found := round_here(90.0)
		check(found.any(func(c): return c.begins_with("to ") or c in ["alvarez", "teddy", "kiki", "bigmo", "otis", "odette"]), "old_jobs: %s: somebody answers there (%s, %s)" % [l.id, l.go, found])
	for id in Content.after.lamps.jobs:
		for q in Content.after.lamps.jobs[id]:
			var steps: Array = Content.quests[q].steps
			var at: Array = Content.after.lamps.steps[q]
			check(at.size() == steps.size(), "old_jobs: %s: as many places as steps (%d, %d)" % [q, at.size(), steps.size()])
			for i in at.size():
				GameState.quests = {q: {"state": "active", "step": i, "data": {}}}
				var way: Dictionary = After.lamps.way(After.lamps.lamp(id))
				check(way.has("do") and str(way.get("says", "")) == Quests.step_text(q), "old_jobs: %s step %d says what to do (%s)" % [q, i, way.get("says", "")])
				for to in at[i] if at[i][0] is Array else [at[i]]:
					check(not Content.room(str(to[0])).is_empty() and int(to[1]) < int(Content.room(str(to[0])).width), "old_jobs: %s step %d: a place that exists (%s)" % [q, i, to])
	# three letters, three witnesses, three parcels: the map goes on to the next one, in whatever order he finds them
	for row in [["job_velvet", "velvet2", "mail", 7], ["job_case", "case1", "w", 7], ["job_lightning", "parcels", "found", 3]]:
		var places: Array = Content.after.lamps.steps[row[1]][0]
		check(places.size() == 3, "old_jobs: %s has three places" % row[1])
		for first in 3:
			GameState.quests = {row[1]: {"state": "active", "step": 0, "data": {}}}
			for to in places:
				GameState.collected.erase(str(to[3]))
			for k in 2:                              # two of the three, beginning with another one each time
				var done: Array = places[(first + k) % 3]
				if row[2] == "found":
					GameState.mark_collected(str(done[3]))
				else:
					GameState.quests[row[1]].data[row[2]] = int(GameState.quests[row[1]].data.get(row[2], 0)) | int(done[3])
			var last: Array = places[(first + 2) % 3]
			var bound: Array = After.lamps.way(After.lamps.lamp(row[0])).do.get_bound_arguments()
			check(str(bound[0]) == str(last[0]) and int(bound[1]) == int(last[1]), "old_jobs: %s: only %s is left, and that is where he goes (%s)" % [row[1], last, bound])
	GameState.quests = {}
	for f in ["wed", "opened"]:                 # whoever has not found her dog hears nothing of what he does by now
		GameState.after.story[f] = 1
	for l in After.lamps.list():
		GameState.after.lamps[l.id] = 1
	check(not Content.npc_talk.alvarez.any(func(r): return "ah_" in str(r.say) and GameState.check(str(r.get("if", "")))), "old_jobs: Mrs. Alvarez still misses him")

## Every letter in the bag, by the button beside its lamp, and into the right hands by ACTION.
func _by_the_map() -> void:
	await evening("int_canteen", "x:300", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met", "sx_lift", "sx_salt_open", "sx_canal_open"], "lit": []})
	book_of({"list": 1, "tent": 1, "card": 1, "phone": 1, "salt": 2, "canal": 1, "off": 10, "drum": 2, "m25": 1})
	var s: Node = After.parts.story
	check(not After.lamps.way(After.lamps.lamp("ah_letter_12")).has("do") and "eleven" in str(After.lamps.way(After.lamps.lamp("ah_letter_12")).says), "by_the_map: the twelfth comes last, and the map says so")
	for no in range(1, 11):
		var id := "ah_letter_%d" % no
		s.set_letter("found", no)
		var to: Array = After.parts.opening._where(no)
		check(await take_me(id, str(to[0])), "by_the_map: letter %d: the way to %s" % [no, to[0]])
		await hear_out()
		await alone()
		var given := func(): return s.letter("given", no) or int(s.book().get("l5b", 0)) == 1 and no == 5
		for i in 4:                             # (a patrol comes by, and first it is their turn)
			if not given.call():
				await alone()
				check(await press_at(str(After.parts.opening._letter(no).npc)), "by_the_map: letter %d: somebody is there and answers" % no)
				await until(given, 60)
				await hear_out()
		check(given.call(), "by_the_map: letter %d is delivered" % no)
		await alone()
		if no == 5:
			check("Miss Hollis" in str(After.lamps.way(After.lamps.lamp(id)).get("says", "")), "by_the_map: the bottle goes to somebody else")
			check(await take_me(id, "cm_pier"), "by_the_map: to Pier Square")
			await hear_out()
			check(await press_at("hollis_sister"), "by_the_map: she answers")
			check(await until(func(): return s.letter("given", 5), 600), "by_the_map: and has her answer")
			await hear_out()
	s.set_letter("found", 11)
	var way := After.lamps.way(After.lamps.lamp("ah_letter_11")) as Dictionary
	check("first train" in str(way.get("says", "")), "by_the_map: NOT YET: first the train (%s)" % way.get("says", ""))
	s.book()["arthur"] = 2
	GameState.set_flag("sx_sea_open")
	GameState.set_flag("sx_kettle_open")
	for row in [[["price"], "ah_price", "oq_kettle", "Price"], [["asked"], "", "oq_kettle", "Tess"], [["-"], "", "oq_kettle", "Saturday"]]:
		way = After.lamps.way(After.lamps.lamp("sx_day"))
		check(str(row[3]) in str(way.get("says", "")), "by_the_map: the first train: %s (%s)" % [row[3], way.get("says", "")])
		check(await take_me("sx_day", str(row[2])), "by_the_map: up here, not in the tunnel")
		check(round_here().any(func(c): return c in ["to int_diner", "to int_records"]), "by_the_map: and a door (%s)" % [round_here()])
		s.book()[row[0][0]] = 1
	s.book().merge({"day": 7, "opened": 5, "plaque": 1, "bench": 1, "bench_n": 1})
	GameState.set_flag("sx_day")
	for id in ["ah_letter_11", "sx_late15"]:
		s.book()["bench_n"] = int(s.book().bench_n) + 2 - int(s.book().bench_n) % 2 + 1
		check(await take_me(id, "sx_sea"), "by_the_map: %s: to Arthur" % id)
		await hear_out()
		answer = 1
		check(await press_at("arthur"), "by_the_map: %s: he is at his board" % id)
		await until(func(): return w.dialogue.active, 300)
		await hear_out()
	check(int(s.book().get("l11a", 0)) == 1, "by_the_map: he was asked")
	check(await take_me("ah_letter_11", "bw_carousel"), "by_the_map: now to Birdie")
	await hear_out()
	check(await press_at("birdie"), "by_the_map: she answers")
	await frames(60)
	await hear_out()
	check(await until(func(): return s.letter("given", 11) and s.letter("found", 12), 1200), "by_the_map: and the last one comes out of the bag")

## Below: he is not told to take a cage he has just left; a gate he has not gone through and a ticket he has not taken stay on the list.
func _down_there() -> void:
	await evening("ul_vault", "x:300", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met", "sx_lift"], "lit": []})
	book_of({"list": 1, "tent": 1, "card": 1, "phone": 1, "salt": 2, "off": 10, "drum": 2, "m25": 1})
	check("Take the cage" in Story.objective_text() and round_here(300.0).has("to sx_landing"), "down_there: the cage (%s, %s)" % [Story.objective_text(), round_here(300.0)])
	await w.change_room("sx_landing", "x:380")
	await hear_out()
	check("line board" in Story.objective_text(), "down_there: he is down there, and it says what next (%s)" % Story.objective_text())
	check(await press_at("sx_board"), "down_there: the board answers")
	check(await until(func(): return w.top_menu() is LineBoard, 300), "down_there: and opens")
	w.top_menu().close()
	await frames(10)
	GameState.set_flag("sx_salt_open")
	GameState.set_flag("sx_canal_open")
	check("mail car" in Story.objective_text(), "down_there: the mail car comes first (%s)" % Story.objective_text())
	After.parts.story.book()["canal"] = 1
	GameState.set_flag("sx_kettle_open")
	await w.change_room("int_canteen", "x:300")
	check("gate" in Story.objective_text(), "down_there: the gate at Kettle Street is not forgotten (%s)" % Story.objective_text())
	await w.change_room("sx_kettle", "x:500")
	await frames(60)
	check(room().offers.any(func(o): return o.id == "stairs"), "down_there: and it is there")
	GameState.set_flag("sx_hatch")
	GameState.set_flag("sx_sea_open")
	After.parts.story.book()["arthur"] = 1
	await w.change_room("sx_landing", "x:380")     # the game was closed out there, and he wakes in the landing
	await hear_out()
	check("ticket" in Story.objective_text(), "down_there: the ticket, not one more service through the whole tunnel (%s)" % Story.objective_text())
	await w.change_room("bw_steps", "x:585")
	await frames(30)
	check("ticket" in Story.objective_text() and "to sx_sea" in round_here(60.0), "down_there: his ticket, and his stairs (%s, %s)" % [Story.objective_text(), round_here(60.0)])

## Twenty-five lamps: she waits on the roof, and somebody has to say so. And what the tickets are for.
func _coffee() -> void:
	await evening("int_canteen", "x:300", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met"], "lamps": 26})
	book_of({"list": 1, "tent": 1, "card": 1, "phone": 1, "salt": 2, "off": 10, "drum": 2, "fresh": 1})
	check("roof" in Story.objective_text(), "coffee: she waits on the roof (%s)" % Story.objective_text())
	GameState.after["purse"] = {"tickets": 11, "ever": 11}
	var said := func(): return w.hud.toast_box.get_children().any(func(c): return "hat tree" in str(c.get_meta("said", [""])[0]))
	await w.change_room("oq_kettle", "x:1030")
	check(await until(said, 400), "coffee: eleven tickets, and what they are for")
	await hear_out()
	check("to int_records" in round_here(40.0), "coffee: the door of the shop")
	await w.change_room("oq_roof", "x:200")
	check(await until(func(): return int(After.parts.story.book().get("m25", 0)) == 1, 900), "coffee: there she is")
	check(not "roof" in Story.objective_text(), "coffee: and then it is said no more (%s)" % Story.objective_text())

## Not one lamp of the hundred is dark without a word that helps, at any station of the way.
func _not_one_silent() -> void:
	await evening("int_canteen", "x:300", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed"], "lit": []})
	var all := ["calls_told", "bt_open", "bt_met", "sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_sea_open", "sx_day"]
	for i in all.size() + 1:
		var b := {"list": 1, "off": 10, "drum": 2, "m25": 1}
		if i >= 1: b["tent"] = 1
		if i >= 3: b["card"] = 1
		if i >= 4: b["phone"] = 1
		if i >= 6: b["canal"] = 1
		if i >= 8: b["arthur"] = 2
		if i >= 9: b.merge({"price": 1, "asked": 1, "day": 7, "opened": 3, "plaque": 1})
		book_of(b, all.slice(0, i), {"train4": "done", "harold3": "done"} if i >= 2 else {})
		var silent: Array = []
		for l in After.lamps.list():
			var way: Dictionary = After.lamps.way(l)
			if not GameState.check(After.lamps.condition(l)) and not way.has("do") and not way.has("says"):
				silent.append(l.id)
			if str(l.id).ends_with("_3") and str(l.id).begins_with("nc_") and i > 0:
				check("other two" in str(way.get("says", "")), "not_one_silent: no man in a hat yet, and it says when (%s)" % l.id)
		check(silent.is_empty(), "not_one_silent: after %s nothing is said about %s" % [all[i - 1] if i > 0 else "the list", silent])
	await tidy("not_one_silent")
	check("BRAVOS" not in str(After.lamps.way(After.lamps.lamp("bt_5b")).says) and "Evening 1" in str(After.lamps.way(After.lamps.lamp("bt_5b")).says), "not_one_silent: the fifth evening comes after the others")
	check("Three BRAVOS" in str(After.lamps.way(After.lamps.lamp("bt_1b")).says), "not_one_silent: what the second star is for (%s)" % After.lamps.way(After.lamps.lamp("bt_1b")).says)
	check(await take_me("bt_5b", "bw_bigtop"), "not_one_silent: into the tent")
	await hear_out()
	check(await press_at("bt_board"), "not_one_silent: the posters answer")
	check(await until(func(): return w.top_menu() is BtBoard, 200) and w.top_menu().at == 1, "not_one_silent: and the one that is open lies in front")

## Whatever the drawer of the lamp map has to say stands in it whole, on every screen and in large letters, beside its buttons and not under them.
func _drawer() -> void:
	await evening("int_canteen", "x:300", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met", "sx_lift"], "lit": []})
	book_of({"list": 1, "tent": 1, "card": 1, "phone": 1, "off": 10, "m50": 1, "found": 1040, "l5b": 1})
	After.lamps.give_key()
	var large := Settings.large_text
	for size in [Vector2i(1280, 720), Vector2i(1194, 834), Vector2i(2338, 1080)]:
		for big in [false, true]:
			get_tree().root.size = size
			Settings.large_text = big
			UIKit.build_theme()
			After.lamps.open_map("old_quarter")
			await frames(20)
			var m := w.top_menu() as LampMenu
			m.hurry()
			var bad: Array = []
			for l in After.lamps.list():
				var steps := [["", 0]]
				for q in Content.after.lamps.jobs.get(l.id, []):
					for i in Content.quests[q].steps.size():
						steps.append([q, i])
				for step in steps:
					GameState.quests = {} if step[0] == "" else {step[0]: {"state": "active", "step": step[1], "data": {}}}
					if m.place != l.place or m.current().get("id", "") != l.id:
						m.choose(l.place)
						for i in m.groups.size():
							if l in m.groups[i]:
								m.turned[i] = m.groups[i].find(l)
								m._choose_lamp(i)
					else:
						m._choose_lamp(m.chosen)
					var low := m.says.position.y + m.says.get_line_count() * m.says.get_line_height()
					var floor_ := m.body.size.y + 6.0
					if m.shape == "long":
						for b in [m.go, m.key]:
							floor_ = minf(floor_, b.position.y) if b.visible else floor_
					if low > floor_ and m.says.text != "":
						bad.append("%s %s: %d > %d, %s" % [l.id, step, low, floor_, m.says.text])
			check(bad.is_empty(), "drawer: %s%s: %d do not fit: %s" % [size, ", large" if big else "", bad.size(), bad.slice(0, 3)])
			m.close()
			await frames(10)
	Settings.large_text = large
	UIKit.build_theme()
	get_tree().root.size = Vector2i(1280, 720)

## Photographs of the texts that are new (SIZE, TOUCH, LARGE: see tests/README.md).
func _looks() -> void:
	await evening("oq_kettle", "x:900", {"cash": 500, "flags": ["act4_welcomed", "postgame_welcomed", "calls_told"], "lit": After.lamps.list().slice(0, 13).map(func(l): return l.id), "level": 22})
	book_of({"list": 1, "tent": 1, "off": 10, "m25": 1, "fresh": 1})
	await alone()
	w.hud.refresh_objective()
	w.toast(Act4Part.short("prize tree", 11), UIKit.MUSTARD)
	await frames(30)
	await snap("top_pianist")
	for f in [["bt_open"], ["bt_met", "sx_lift"]]:
		for x in f:
			GameState.set_flag(x)
	GameState.after.story.merge({"card": 1, "phone": 1, "arthur": 2, "price": 1, "asked": 1, "day": 7, "opened": 2, "reply": 1})
	GameState.set_flag("sx_canal_open")
	GameState.after.story["canal"] = 1
	w.hud.refresh_objective()
	w.toast(Act4Part.short("bt_hat", "Champion's nightcap"), UIKit.MUSTARD)
	w.toast(Act4Part.short("ah_mail_wait"), UIKit.CREAM)
	await frames(30)
	await snap("top_mail")
	for f in ["bt_open", "bt_met", "sx_lift", "sx_canal_open"]:
		GameState.set_flag(f, false)
	book_of({"list": 1, "tent": 1, "off": 10, "m25": 1, "fresh": 1, "m50": 1})
	After.lamps.give_key()
	for row in [["big_top", -1, {}], ["line_4", -1, {}], ["uptown", 0, {"velvet2": 0}], ["ironworks", 0, {"paint1": 1}], ["neon_mile", 4, {}], ["old_quarter", 9, {}]]:
		GameState.quests = {}
		for q in row[2]:
			GameState.quests[q] = {"state": "active", "step": row[2][q], "data": {}}
		After.lamps.open_map(row[0])
		await frames(40)
		var m := w.top_menu() as LampMenu
		m.hurry()
		if row[1] >= 0:
			m._choose_lamp(row[1])
		await frames(30)
		await snap("map_" + row[0])
		m.close()
		await frames(20)
	for row in [["hot", "THE WHOLE STREET'S AWAKE", ["nc_old_quarter_3"], ["tess", Act4Part.short("call hotter")]], ["hat", "CATCH OF THE DAY", ["bt_2c"], ["rhea", Act4Part.short("bt_hat", "Fisherman's sou'wester")]]]:
		w.push_menu(_sheet(row))
		await frames(200)
		check(w.top_menu() is ResultSheet and w.top_menu().paper.get_meta("quote", "") != "", "looks: the sheet, and what somebody says on it is there")
		await snap("sheet_" + row[0])
		w.close_all_menus()
		await frames(20)
	GameState.after["purse"] = {"tickets": 64, "ever": 90}
	var p := PrizeMenu.new()
	p.tab = "useful"
	w.push_menu(p)
	await frames(30)
	await snap("prizes_turn")
	w.close_all_menus()
	await w.change_room("sx_landing", "x:380")
	await frames(90)
	await snap("landing")

func _sheet(row: Array) -> ResultSheet:
	var m := ResultSheet.new()
	m.data = {"title": row[1], "sub": "CALL 23", "marks": [["HANDLED", true]], "from": [22, 100, 0], "xp": [461, 310], "cash": 86, "tickets": 3, "third": ["HEAT", "1"], "lamps": row[2], "quote": row[3],
		"go": ["NEXT CALL", "next", "Four men and a trombone"], "stay": ["STAY HERE", "stay"], "more": ["OTHER LINES (2)", "board"]}
	return m

## Whoever has begun to fetch Walter and does something else first has Tess beside him in her jacket: nothing sends him to ask her. And three
## things that wait only for somebody who closed the game, or stayed away from the roof, at the wrong moment.
func _she_is_out() -> void:
	var flags := ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met", "sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_hatch", "sx_sea_open"]
	await evening("int_canteen", "x:300", {"cash": 500, "flags": flags, "lit": []})
	var b := {"list": 1, "tent": 1, "card": 1, "phone": 1, "salt": 2, "canal": 1, "arthur": 2, "plaque": 1, "price": 1, "off": 10, "drum": 2, "m25": 1}
	for more in [{}, {"asked": 1}]:
		b.merge(more)
		book_of(b, [], {"harold3": 0})
		check("Atrium" in Story.objective_text(), "she_is_out: %s: first the elevator (%s)" % [more, Story.objective_text()])
		check(await take_me("sx_day", "up_lobby"), "she_is_out: and the map brings him there")
		await w.change_room("int_records", "x:300")
		await hear_out()
		check(npc("tess") != null and npc("tess").mode == "beside" and not After.parts.story.quiet(room()), "she_is_out: in the shop she stands beside him with her jacket on, and this is not the time to ask")
		Quests.set_step("harold3", 1)
		check("carousel" in Story.objective_text(), "she_is_out: then home with him (%s)" % Story.objective_text())
		check("carousel" in w.hud.obj_label.text, "she_is_out: at the top of the screen too, at once (%s)" % w.hud.obj_label.text)
		GameState.quests["harold3"] = {"state": "done", "step": 0}
		check("Tess" in Story.objective_text() and "Walter" not in Story.objective_text(), "she_is_out: and then she can be asked (%s)" % Story.objective_text())
		await hear_out()
		await until(func(): return w.can_open_menu(), 600)
		await frames(70)
		check(w.hud.obj_label.text == "> " + Story.objective_text(), "she_is_out: and the top of the screen follows by itself (%s)" % w.hud.obj_label.text)
		await w.change_room("int_canteen", "x:300")
	# he has met Arthur, and not yet taken his ticket
	b.merge({"arthur": 1}, true)
	for k in ["asked", "price"]:
		b.erase(k)
	book_of(b)
	check("ticket" in str(After.lamps.way(After.lamps.lamp("sx_day")).get("says", "")), "she_is_out: the first train: Arthur has a ticket (%s)" % [After.lamps.way(After.lamps.lamp("sx_day"))])
	check(await take_me("sx_day", "sx_sea"), "she_is_out: and it lies down there")
	check(await until(func(): return int(After.parts.story.book().get("arthur", 0)) == 2, 1200), "she_is_out: he gives it to him")
	# the game was closed before they went up the stairs: the eleventh letter asks for the plaque
	await evening("int_canteen", "x:300", {"cash": 500, "flags": flags + ["sx_day"], "lit": []})
	b.merge({"arthur": 2, "price": 1, "asked": 1, "day": 7, "opened": 5, "found": 2047, "given": 1023}, true)
	b.erase("plaque")
	book_of(b)
	check(await take_me("ah_letter_11", "bw_steps"), "she_is_out: letter 11: first up to the pier")
	check(await until(func(): return int(After.parts.story.book().get("plaque", 0)) == 1, 900), "she_is_out: the plaque")
	await hear_out()
	check(await take_me("ah_letter_11", "sx_sea"), "she_is_out: then to Arthur")
	await hear_out()
	check(await press_at("arthur"), "she_is_out: he answers")
	check(await until(func(): return int(After.parts.story.book().get("l11a", 0)) == 1, 600), "she_is_out: and has been asked")
	await hear_out()
	# a hundred lamps, and he has never been on the roof: what waits there now is no coffee
	await evening("int_canteen", "x:300", {"flags": flags + ["sx_day"], "lamps": 100})
	b.merge({"plaque": 1, "drum": 8, "home": 5, "fresh": 1, "m50": 1, "m75": 1}, true)
	b.erase("m25")
	for d in [7, 8]:
		b["drum"] = d
		book_of(b)
		check(("coffee" in Story.objective_text()) == (After.parts.story.due("oq_roof") == "ah_m25"), "she_is_out: drummer %d: the roof (%s, %s)" % [d, Story.objective_text(), After.parts.story.due("oq_roof")])
