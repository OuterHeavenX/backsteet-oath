extends "res://tests/after_base.gd"
## What goes on meanwhile: which scene is due where, and the scenes of scripts/after/story.gd and opening.gd.

const PARTS := ["due", "pointers", "mail_wait"]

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
