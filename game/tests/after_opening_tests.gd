extends "res://tests/after_base.gd"
## The end of the evenings after the story (scripts/after/opening.gd): twelve letters, Opening Day in its six steps, the reply, the roof and
## the wedding. The hands of these tests press a button now and then (`pace`), nothing at all, or SKIP wherever it can be pressed.

const PARTS := ["asked", "day_12", "day_34", "day_5", "day_hour", "day_6", "day_skipped", "day_loaded", "day_still", "day_punch", "day_kick", "found", "letters_a", "letters_b", "lind", "hollis", "birdie",
	"twelfth", "twelfth_closed", "reply", "roof", "roof_skipped", "wedding", "sign", "train"]

func op() -> Node:
	return After.parts.opening

func book() -> Dictionary:
	return op().book()

func s() -> Node:
	return After.parts.story

const READY := {"list": 1, "fresh": 1, "card": 1, "phone": 1, "arthur": 2, "price": 1, "asked": 1, "off": 10, "drum": 7, "m25": 1, "m50": 1, "m75": 1, "home": 1}

func ready_for_it(id: String, x: int, more: Dictionary = {}, lamps := 60, flags: Array = []) -> void:
	var b := READY.duplicate()
	b.merge(more, true)
	await evening(id, "x:%d" % x, {"lamps": lamps, "after": {"story": b}})
	GameState.give_gear("the_record")
	for f in ["act4_welcomed", "postgame_welcomed", "calls_told", "tess_roof_done"] + flags:      # (Dot has said her welcome long ago)
		GameState.set_flag(f)
	var e := Quests.state("velvet3")
	if e != "done":
		GameState.quests["velvet3"] = {"state": "done", "step": 0}

## What the player does while a scene runs until `cond` holds: "press" one button every 0.7 s, "still" nothing (boxes excepted), "skip".
func hands(cond: Callable, max_frames: int, how: String = "press", button: String = "punch") -> bool:
	var i := 0
	while i < max_frames and not cond.call():
		await frames(1)
		i += 1
		if w == null or not is_instance_valid(w):
			continue
		if i % 30 == 0:
			for c in w.ui_layer.get_children():
				if c is LetterCard:
					c.turn_over()
		if how == "skip" and i % 12 == 0:
			if w.dialogue.active and not w.dialogue.choosing:
				w.dialogue.skip_btn.pressed.emit()
			if is_instance_valid(op()._skipper) and i % 24 == 0:
				op()._skipper.pressed.emit()
			for c in w.ui_layer.get_children():
				if c is SignField:
					c.by_himself()
		elif how == "press" and i % 42 == 0 and not w.dialogue.active:
			await tap(button, 2)
			i += 4
	if not cond.call():
		print("NOTE after %d: day %s, room %s, box %s, scene %s, black %s, skipper %s, job %s, nico %s" % [i, book().get("day"), room().room_id if room() else "-", w.dialogue.active,
			room().cutscene if room() else "-", SceneFlow.is_black(), op()._skipper, After.job, nico().position if nico() else "-"])
	return cond.call()

func begin(step: int, more: Dictionary = {}) -> void:
	await ready_for_it("int_records", 300, more)
	RoomVisuals.asked = op().ASKED.duplicate()
	await quiet_moment()
	if not After.start(op()):
		print("NOTE no start: %s, busy %s, scene %s, quiet %s, moving %s" % [After.why_not(), Story.busy, room().cutscene, GameState.quiet_streets(), w.transitioning])
	book()["day"] = step
	op()._day()

func day_is(n: int) -> Callable:
	return func(): return int(book().get("day", 0)) >= n

func sheets_live() -> int:
	return room().actors.filter(func(a): return is_instance_valid(a) and not a is Couple).size()

# ---------------------------------------------------------------- Opening Day
func _asked() -> void:
	await ready_for_it("int_records", 300, {"asked": 0})
	book().erase("asked")
	check(not await op().talk_tess(room(), npc("tess")), "asked: not before the shop is swept")
	book()["asked"] = 1
	answer = 1
	await frames(130)
	await quiet_moment()
	check(await play(func(): check(await ask("tess"), "tess can be spoken to")), "tess comes to an end")
	check(int(book().get("day", 0)) == 0 and After.job == null, "asked: not yet means not yet")
	check(book().has("day_told"), "asked: she says how long it takes")
	answer = 0
	room().remove_meta("ah_not_yet")
	check(await play(func(): check(await ask("tess"), "tess can be spoken to")), "tess comes to an end")
	check(await until(func(): return After.job == op() and room() != null and room().room_id == "oq_kettle", 600), "asked: it is Saturday")
	check(int(book().day) == 1, "asked: step one")
	check(room().vis.mood == "evening", "asked: in the evening")
	op().dropped()

func _day_12() -> void:
	await begin(1)
	await until(func(): return room() != null and room().room_id == "oq_kettle" and not SceneFlow.is_black(), 600)
	await frames(330)
	await snap("d1_bus")
	await hands(func(): return room().find_npc("georgina") != null and w.dialogue.active, 2400, "still")
	await snap("d1_talk")
	auto_dialogue = false
	await frames(30)
	auto_dialogue = true
	await hands(func(): return room().couple != null and room().couple.position.x > 240, 3000)
	check(room().couple != null, "one: they walk arm in arm")
	await snap("d1_abel")
	act("move_left", true)
	var x: float = room().couple.position.x
	await frames(100)
	act("move_left", false)
	check(absf(room().couple.position.x - x) < 3.0, "one: he may stand and look at the street")
	await hands(func(): return room().couple == null or room().couple.position.x > 520, 1500)
	await snap("d1_dot")
	await hands(func(): return room().couple == null or room().couple.position.x > 880, 1500, "still")
	await snap("d1_duke")
	check(sheets_live() <= 8, "one: at most eight sheets (%d)" % sheets_live())
	check(await hands(day_is(2), 2400), "one: to the door of the shop")
	await until(func(): return room().room_id == "int_records" and not SceneFlow.is_black(), 600)
	check(Audio.current_music() == "", "two: the shop has no music (%s)" % Audio.current_music())
	await hands(func(): return room().find_npc("georgina") != null and room().find_npc("georgina").position.x > 300, 2400, "still")
	await snap("d2_walk")
	await hands(func(): return w.dialogue.active, 1500, "still")
	await snap("d2_ribs")
	check(await hands(day_is(3), 2400), "two: down the stairs")
	op().dropped()

func _day_34() -> void:
	await begin(3, {"abel": 2})
	await until(func(): return room() != null and room().room_id == "sx_kettle" and not SceneFlow.is_black(), 600)
	await frames(60)
	check(room().find_npc("crisp") != null, "three: Inspector Crisp is on duty")
	await hands(func(): return is_instance_valid(op().nine) and op().nine.x < 460.0, 1200, "still")
	await frames(40)
	await snap("d3_in")
	await hands(func(): return w.dialogue.active and w.dialogue.idx >= 2, 1800, "still")
	await snap("d3_ticket")
	await hands(func(): return is_instance_valid(op()._guests.get("dot")) and op()._guests.dot.lifted, 2400)
	await frames(60)
	await snap("d3_board")
	check(sheets_live() <= 8, "three: at most eight sheets (%d)" % sheets_live())
	check(await hands(day_is(4), 2400, "still"), "three: she leaves with everybody")
	await until(func(): return room().room_id == "ul_train" and not SceneFlow.is_black(), 900)
	check(not room().cutscene and nico().control_enabled, "four: he can walk about in the car")
	await frames(330)
	await snap("d4_ride")
	check(room().room_id == "ul_train", "four: nobody throws him out")
	act("move_right", true)
	var x: float = nico().position.x
	await frames(60)
	act("move_right", false)
	check(nico().position.x > x + 20.0, "four: and does")
	check(await hands(day_is(5), 2400, "still"), "four: next stop")
	op().dropped()

func _day_5() -> void:
	await begin(5, {"abel": 2})
	await until(func(): return room() != null and room().room_id == "sx_sea" and not SceneFlow.is_black(), 900)
	await frames(80)
	await snap("d5_dark")
	await hands(func(): return is_instance_valid(npc("georgina")) and op().nine.beams > 0.9, 1200)
	await snap("d5_two")
	await hands(func(): return op()._heights.has(7), 600, "still")
	await frames(30)
	await snap("d5_all")
	await hands(func(): return float(op()._heights.get(4, 0)) == 150.0, 600, "still")
	await frames(240)
	await snap("d5_fish")
	await hands(func(): return w.dialogue.active and w.dialogue.idx >= 6, 2400, "still")
	await snap("d5_letters")
	await hands(func(): return not w.dialogue.active or w.dialogue.idx >= 8, 900, "still")
	await snap("d5_price")
	check(sheets_live() <= 8, "five: at most eight sheets (%d)" % sheets_live())
	await hands(func(): return book().has("hour") and room().couple != null, 1800)
	check(room().couple != null and not room().cutscene, "five: the hour begins, and he has the stick")
	await frames(40)
	await snap("d5_hour")
	room().couple.position.x = 420.0                 # the board: ARRIVED
	w.hud.visible = false
	await frames(150)
	await snap("d5_board")
	w.hud.visible = true
	op().dropped()

## Six windows, in his own order, with a save in the middle.
func _day_hour() -> void:
	await begin(5, {"hour": 64, "abel": 2})
	await until(func(): return room() != null and room().room_id == "sx_sea" and room().couple != null, 900)
	check(await _to_window(1160), "hour: whoever goes west comes by the keel")
	check(await _to_window(1000), "hour: the gray fish")
	await snap("h_fish")
	check(op()._seen() == 2, "hour: two of six")
	await close_and_load()
	check(After.job == op() and room().room_id == "sx_sea", "hour: loaded, the hour goes on")
	await until(func(): return room() != null and room().couple != null, 900)
	check(op()._seen() == 2, "hour: she remembers the fish")
	for x in [840, 680, 520]:
		check(await _to_window(x), "hour: window %d" % x)
	await snap("h_520")
	check(await _to_window(1414), "hour: the mirror")
	check(await hands(day_is(6), 600, "still"), "hour: it is 6:12")
	op().dropped()

func _to_window(x: float) -> bool:
	var before: int = op()._seen()
	var t := 0
	while t < 2400 and room() != null and room().couple != null and op()._seen() == before:
		steer(Vector2(signf(x - room().couple.position.x), 0))
		await frames(2)
		t += 2
	steer(Vector2.ZERO)
	await hands(func(): return room().couple == null or not room().cutscene, 900, "still")
	if op()._seen() != before + 1:
		print("NOTE window %d: %d then %d after %d, at %s, book %s, box %s, scene %s" % [x, before, op()._seen(), t, room().couple.position if room().couple else "-", book().get("hour"), w.dialogue.active, room().cutscene])
	return op()._seen() == before + 1

func _day_6() -> void:
	await begin(6, {"hour": 127, "abel": 2})
	answer = 1
	await until(func(): return room() != null and room().room_id == "sx_sea" and w.dialogue.active, 900)
	await until(func(): return room().couple != null, 600)
	check(room().couple != null, "six: not yet: another half minute")
	answer = 0
	await hands(func(): return w.dialogue.active and w.dialogue.lines.size() == 4, 4000, "still")
	await hands(func(): return not w.dialogue.active and op().nine.gone < 0 and op().nine.place_of(npc("georgina")) > 0.0, 2000, "still")
	await frames(110)
	await snap("d6_sits")
	await hands(func(): return op().nine.gone >= 95, 1200, "still")
	await snap("d6_hand")
	await hands(func(): return op().nine.gone >= 275, 1200, "still")
	await snap("d6_waves")
	check(npc("arthur").scripted_anim == "flag_wave", "six: he waves with the flag")
	check(not w.dialogue.active, "six: not one word")
	await hands(func(): return op().nine.gone >= 385, 1200, "still")
	await snap("d6_gone")
	check(not has_flag("sx_day"), "six: the line opens with the card")
	await until(func(): return has_flag("sx_day"), 900)
	await frames(60)
	await snap("d6_card")
	check(int(book().opened) == 1 and int(book().day) == 7, "six: it is open")
	await until(func(): return room() != null and room().vis.mood == "open" and not SceneFlow.is_black(), 1200)
	await frames(50)
	await snap("d6_plates")
	await hands(func(): return w.dialogue.active and w.dialogue.idx >= 5, 3000)
	await snap("d6_cap")
	check(await hands(func(): return After.job == null, 3000), "six: the day is over")
	await quiet_moment()
	tidy("opening day")
	check(GameState.has_prize("inspector"), "six: his cap")
	check(npc("arthur") != null and npc("arthur").position.distance_to(After.parts.arthur.BOARD) < 2.0, "six: Arthur stands at his board")
	check(room().vis.mood == "open", "six: the sea stays")
	After.lamps.look()
	check(After.lamps.burning().has("sx_day"), "six: a lamp of its own")

func has_flag(f: String) -> bool:
	return GameState.has_flag(f)

func _day_skipped() -> void:
	await begin(1)
	check(await hands(func(): return After.job == null, 16000, "skip"), "skipped: to the end")
	await quiet_moment()
	tidy("skipped day")
	check(has_flag("sx_day") and int(book().opened) >= 1 and GameState.has_prize("inspector"), "skipped: loses only the words")
	check(room().room_id == "sx_sea" and npc("georgina") == null and npc("price") == null, "skipped: they have gone home")

## Closed in every step: the same step begins again.
func _day_loaded() -> void:
	await ready_for_it("int_records", 300)
	await quiet_moment()
	op().saturday()
	for n in range(1, 7):
		await hands(func(): return int(book().get("day", 0)) >= n and room() != null and room().room_id == ["", "oq_kettle", "int_records", "sx_kettle", "ul_train", "sx_sea", "sx_sea"][n] and not SceneFlow.is_black(), 9000, "skip")
		await frames(20)
		w.autosave()
		await close_and_load()
		check(int(book().day) == n and After.job == op(), "loaded: step %d goes on" % n)
	check(await hands(func(): return After.job == null and int(book().get("opened", 0)) > 0, 9000, "skip"), "loaded: and to the end")
	await quiet_moment()
	await close_and_load()
	check(After.job == null and room().room_id == "sx_landing" and int(book().opened) == 1, "loaded: an ordinary evening, and the line begins at its landing")

## Whoever never touches anything but the boxes sees the whole day.
func _day_still() -> void:
	await begin(1)
	check(await hands(day_is(5), 14000, "still"), "still: he does nothing, and it goes on")
	After.drop()                     # as the title screen does it: with the job, or the day goes on in the next part

## The whole day with one thumb: how long it takes stands in the note.
func _whole(button: String) -> void:
	await begin(1)
	var from := Engine.get_physics_frames()
	check(await hands(func(): return After.job == null, 60000, "press", button), "whole day with %s alone" % button)
	print("NOTE %s alone: the day takes %.1f minutes" % [button, (Engine.get_physics_frames() - from) / 3600.0])
	await quiet_moment()
	tidy("day with " + button)

func _day_punch() -> void:
	await _whole("punch")

func _day_kick() -> void:
	await _whole("kick")

# ---------------------------------------------------------------- the letters
func give_letter(no: int) -> void:
	s().set_letter("found", no)
	GameState.give_key("mailbag")

func _found() -> void:
	await ready_for_it("int_records", 300)
	op().letter_found()
	check(s().letter("found", 1) and GameState.has_key("mailbag"), "found: the first letter and its bag")
	check(op().pause_card().get("sub", "") != "", "found: the bag says for whom (%s)" % op().pause_card())
	for i in 10:
		op().letter_found()
	check(s().next_letter() == 0 and not s().letter("found", 12), "found: eleven, and the twelfth is not among them")
	op().letter_found()
	for no in range(1, 12):
		var l: Dictionary = After.lamps.lamp("ah_letter_%d" % no)
		var way: Dictionary = op().letter_way(l)
		check(way.has("do") and op()._address(no).length() > 3, "found: a way to letter %d (%s)" % [no, op()._address(no)])
	var to: Array = op()._where(4)
	check(to[0] == "up_velvet", "found: Mrs. Lind has moved")

func _deliver(no: int, id: String, r: String, x: int) -> void:
	await ready_for_it(r, x, {}, 20)
	give_letter(no)
	if r == "up_velvet":                       # everybody has moved in there: it is the way with the hundred lamps that needs it
		GameState.quests["velvet3"] = {"state": "done", "step": 9}
	await w.change_room(r, "x:%d" % x)         # through the door, with the letter in his bag: whoever is there has to answer to a button
	await frames(140)
	await quiet_moment()
	var n := npc(id)
	check(n != null, "letter %d: %s is in %s" % [no, id, r])
	if n == null:
		return
	var over := [false]
	(func():
		check(await ask(id), "letter %d: %s answers to ACTION" % [no, id])
		over[0] = true).call()
	if no == 1:
		await until(func(): return Story.busy, 600)
		await frames(20)
		check(npc("price").scripted_anim == "sit", "letter 1: Price is on her stool")
	await hands(func(): return w.ui_layer.get_children().any(func(c): return c is LetterCard) or over[0], 1200, "still")
	check(not over[0], "letter %d: there is a card" % no)
	if no in [1, 9]:
		await frames(24)
		await snap("letter_%d" % no)
	if no == 1 and await hands(func(): return w.dialogue.active and w.dialogue.idx >= 1 and not w.ui_layer.get_children().any(func(c): return c is LetterCard), 2400, "still"):
		await snap("letter_1_price")
	check(await hands(func(): return over[0], 3000, "still"), "letter %d: read out" % no)
	await quiet_moment()

func _letters_a() -> void:
	for row in [[1, "dot", "int_diner", 300], [2, "otis", "ul_station", 380], [3, "benny", "int_rec", 340], [6, "sal", "cm_canalwalk", 460]]:
		await _deliver(row[0], row[1], row[2], row[3])
		check(s().letter("given", row[0]) and has_flag("ah_letter_%d" % row[0]), "letter %d: delivered, and a lamp" % row[0])
	tidy("letters")

func _letters_b() -> void:
	for row in [[7, "hank", "int_canteen", 340], [8, "odette", "up_velvet", 960], [9, "strand_ed", "bw_midway", 560], [10, "gus", "int_bait", 340]]:
		await _deliver(row[0], row[1], row[2], row[3])
		check(s().letter("given", row[0]) and has_flag("ah_letter_%d" % row[0]), "letter %d: delivered, and a lamp" % row[0])
	tidy("letters")

func _lind() -> void:
	await _deliver(4, "lind", "up_velvet", 1140)
	check(int(book().get("abel", 0)) == 1, "lind: she has somewhere to be")
	await w.change_room("oq_kettle", "x:420")
	await hands(func(): return int(book().abel) == 2, 1200, "still")
	await frames(90)
	await snap("abel")
	await hands(func(): return not Story.busy, 1200, "still")
	check(npc("abel") != null and npc("lind") != null and npc("abel").position.x > 1200, "lind: both on the bench")
	tidy("abel")

func _hollis() -> void:
	await _deliver(5, "rosa", "int_pharmacy", 340)
	check(not has_flag("ah_letter_5") and GameState.has_key("white_bottle") and op().carries(5), "hollis: the answer is still on its way")
	await w.change_room("cm_pier", "x:260")
	await frames(30)
	GameState.quests["escort"] = {"state": "done", "step": 0}
	await w.change_room("cm_pier", "x:260")
	await frames(40)
	check(npc("hollis_sister") != null and SpriteLib.has_sheet(npc("hollis_sister").char_id), "hollis: Miss Hollis waits, and there is a picture of her")
	check(await play(func(): check(await ask("hollis_sister"), "hollis_sister can be spoken to")), "hollis_sister comes to an end")
	check(has_flag("ah_letter_5") and not GameState.has_key("white_bottle") and not op().carries(5), "hollis: forty-nine years, and now")
	tidy("hollis")

func _birdie() -> void:
	await ready_for_it("bw_carousel", 940, {"plaque": 1, "opened": 1, "day": 7}, 40, ["sx_day", "boss_birdie"])
	give_letter(11)
	check(not op().due_now(11), "birdie: somebody ought to be asked")
	check(await play(func(): check(await ask("birdie"), "birdie can be spoken to")), "birdie comes to an end")
	check(op().carries(11), "birdie: not yet")
	await w.change_room("sx_sea", "x:560")
	await frames(40)
	check(npc("arthur") != null, "birdie: Arthur is at his board")
	check(await play(func(): check(await ask("arthur"), "arthur can be spoken to")), "arthur comes to an end")
	check(book().has("l11a"), "birdie: it is yet")
	tidy("arthur asked")
	await _deliver_eleven()

func _deliver_eleven() -> void:
	await w.change_room("bw_carousel", "x:940")
	await frames(60)
	var over := [false]
	(func():
		check(await ask("birdie"), "birdie can be spoken to")
		over[0] = true).call()
	check(await hands(func(): return over[0], 4000, "still"), "birdie: she runs")
	check(npc("birdie") == null and int(book().bench) >= 1 and has_flag("ah_letter_11"), "birdie: and is gone")
	tidy("birdie")
	await w.change_room("bw_steps", "x:420")
	await frames(60)
	check(npc("arthur") != null and npc("birdie") != null, "birdie: two sandwiches on the pier")

func _twelfth() -> void:
	await ready_for_it("int_diner", 300, {"found": 2047, "given": 2046}, 40)
	await frames(130)
	await quiet_moment()
	nico().position = npc("dot").position + Vector2(40, 10)
	var over := [false]
	(func():
		check(await ask("dot"), "dot can be spoken to")
		over[0] = true).call()
	await hands(func(): return over[0], 3000, "still")
	check(op().carries(12), "twelfth: there is one more in the bag")
	await w.change_room("oq_kettle", "x:960")
	await frames(60)
	check(room().offers.any(func(o): return o.id == "letter12"), "twelfth: he can knock at his own door")
	check(await press_at("letter12"), "twelfth: and does")
	await hands(func(): return w.dialogue.active and w.dialogue.lines.size() == 4, 3000, "still")
	await snap("l12_door")
	await hands(func(): return room().find_npc("tess") == null and not w.dialogue.active, 2400, "still")
	var dark := func(): return room().world_node.get_children().any(func(c): return c.has_meta("window_lamp"))
	check(await until(dark, 600), "twelfth: the sash goes up on a dark room")
	await frames(50)
	await snap("l12_dark")
	check(await until(func(): return not dark.call(), 900), "twelfth: and then there is light")
	await frames(20)
	await snap("l12_window")
	check(await hands(func(): return not Story.busy, 1500, "still"), "twelfth: to the end")
	check(has_flag("ah_letter_12") and int(book().given) == 4095, "twelfth: twelve of twelve")
	tidy("twelfth")
	await w.change_room("oq_kettle", "x:960")
	await frames(30)
	check(not room().offers.any(func(o): return o.id == "letter12"), "twelfth: never twice")

## The game is closed while the last of the eleven is being read: the letter is delivered, and the twelfth is in the bag all the same.
func _twelfth_closed() -> void:
	await ready_for_it("int_diner", 300, {"found": 2047, "given": 2046}, 40)
	await frames(130)
	await quiet_moment()
	auto_dialogue = false
	nico().position = npc("dot").position + Vector2(40, 10)
	Story.talk(room(), npc("dot"))
	check(await until(func(): return s().letter("given", 1) and w.dialogue.active, 600), "twelfth_closed: she has her letter, and they talk")
	await close_and_load()
	auto_dialogue = true
	await frames(60)
	check(has_flag("ah_letter_1") and not op().carries(1), "twelfth_closed: delivered is delivered")
	check(op().carries(12), "twelfth_closed: there is one more in the bag")
	await w.change_room("oq_kettle", "x:960")
	await frames(60)
	check(room().offers.any(func(o): return o.id == "letter12"), "twelfth_closed: he can knock at his own door")

func _reply() -> void:
	await ready_for_it("int_diner", 300, {"opened": 3, "day": 7}, 60, ["sx_day"])
	op().enter(room())
	check(await hands(func(): return int(book().get("reply", 0)) == 1 and not Story.busy, 2400, "still"), "reply: she wrote back")
	tidy("reply one")
	await w.change_room("sx_sea", "x:540")
	await frames(60)
	var over := [false]
	(func():
		check(await ask("arthur"), "arthur can be spoken to")
		over[0] = true).call()
	await hands(func(): return w.ui_layer.get_children().any(func(c): return c is LetterCard) or over[0], 1200, "still")
	await frames(24)
	await snap("reply")
	check(await hands(func(): return over[0], 2400, "still") and int(book().reply) == 2, "reply: both ways")
	tidy("reply two")

# ---------------------------------------------------------------- the roof
func _roof() -> void:
	await ready_for_it("int_records", 300, {"drum": 8, "opened": 4, "day": 7, "home": 5, "reply": 2, "phone": 2}, 100, ["sx_day"])
	await quiet_moment()
	await w.change_room("int_records", "x:300")
	await frames(50)
	check(npc("tess") == null and room().offers.any(func(o): return o.id == "roof_note"), "roof: a note on the booth, nobody behind the counter")
	await snap("note")
	await w.change_room("oq_roof", "south")
	await until(func(): return Story.busy, 600)
	check(not book().has("roof"), "roof: asked first, written down when he has signed")
	await frames(200)
	await snap("roof_city")
	await hands(func(): return w.dialogue.active and w.dialogue.idx >= 4, 2400, "still")
	await snap("roof_1")
	await hands(func(): return not w.dialogue.active, 2400, "still")
	await frames(170)
	await snap("roof_cards")
	await hands(func(): return w.ui_layer.get_children().any(func(c): return c is SignField), 4000, "still")
	await frames(30)
	var f: SignField = w.ui_layer.get_children().filter(func(c): return c is SignField)[0]
	check(minf(f._done.size.x, f._done.size.y) >= 34.0, "roof: DONE is as large as a thumb")
	await until(func(): return not is_instance_valid(f) or f._over >= 0.0, 2400)
	await snap("roof_sign")
	check(await hands(func(): return book().has("roof"), 600, "still"), "roof: he has signed by himself after a while")
	check(book().sign.size() > 1, "roof: and the signature is kept")
	await hands(func(): return room().couple != null, 3600, "still")
	await frames(60)
	await snap("roof_kiss")
	await hands(func(): return nico().scripted_anim == "sit" or SceneFlow.is_black(), 1200, "still")
	await frames(60)
	await snap("roof_chairs")
	await hands(func(): return int(book().get("wed", 0)) == 1 and w.dialogue.active, 1200, "still")
	await frames(50)
	await snap("wedding")
	check(await hands(func(): return not Story.busy, 2400, "still"), "roof: to the end")
	await quiet_moment()
	tidy("roof")
	check(npc("tess") != null and npc("tess").talkable, "roof: she is still up there")
	await w.change_room("int_records", "x:460")
	await frames(120)
	await snap("wall")
	check(book().has("wed_file"), "roof: it is on the wall and on tape")

func _roof_skipped() -> void:
	await ready_for_it("oq_roof", 300, {"drum": 8, "opened": 4, "day": 7, "home": 5, "reply": 2, "phone": 2}, 100, ["sx_day"])
	await w.change_room("oq_roof", "south")
	check(await hands(func(): return int(book().get("wed", 0)) == 1 and not Story.busy, 5000, "skip"), "roof skipped: loses only the words")
	await quiet_moment()
	tidy("roof skipped")
	check(book().has("sign") and GameState.check("ah:wed"), "roof skipped: signed and married")
	await w.change_room("oq_roof", "south")
	await frames(200)
	check(not Story.busy, "roof skipped: never twice")

func _wedding() -> void:
	await ready_for_it("int_records", 460, {"drum": 8, "opened": 4, "wed": 1, "roof": 1, "home": 5, "day": 7, "reply": 2, "phone": 2, "tent": 1}, 100, ["sx_day", "bt_open", "bt_met"])
	GameState.quests["train4"] = {"state": "done", "step": 0}
	await w.change_room("int_records", "x:460")
	await frames(30)
	check(room().props.any(func(q): return is_instance_valid(q) and GameState.pick(q.talk, "") == "wed_photo"), "wedding: one can look at the photograph")
	check(s().objective().begins_with("A hundred lamps, and one"), "wedding: nothing is left to do (%s)" % s().objective())

# ---------------------------------------------------------------- the pieces
func _sign() -> void:
	await ready_for_it("int_records", 300)
	var got: Array = []
	(func(): got.append(await SignField.ask("100. x", "101. y"))).call()
	await frames(40)
	var f: SignField = w.ui_layer.get_children().filter(func(c): return c is SignField)[0]
	var r := f.field()
	for i in 60:
		var at := r.position + Vector2(r.size.x * (0.1 + i * 0.012), r.size.y * (0.5 + 0.3 * sin(i * 0.5)))
		var e: InputEvent
		if i == 0:
			e = InputEventMouseButton.new()
			e.button_index = MOUSE_BUTTON_LEFT
			e.pressed = true
		else:
			e = InputEventMouseMotion.new()
		e.position = at
		e.global_position = at
		f._input(e)
	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_LEFT
	up.position = r.get_center()
	f._input(up)
	check(f.strokes.size() == 1 and f.points() > 20 and f.points() <= SignField.MOST, "sign: a finger writes (%d points)" % f.points())
	f._wipe()
	check(f.points() == 0, "sign: AGAIN")
	act("punch", true)
	await key("punch")
	f._press(Vector2(20, 30))
	act("move_right", true)
	await frames(50)
	act("move_right", false)
	act("punch", false)
	check(f.points() > 6, "sign: PUNCH and the stick write as well (%d)" % f.points())
	f.finish()
	await until(func(): return not got.is_empty(), 200)
	check(not got.is_empty() and got[0].size() >= 1, "sign: it comes back")

func _train() -> void:
	await ready_for_it("sx_sea", 1200, {}, 20, ["sx_kettle_open"])
	var n := TrainNine.put(room(), 1204.0, 466.0, 1696.0)
	var dot := DayGuest.put(room(), "dot", Vector2(1300, 230))
	n.board(dot, 126.0)
	await n.go(1500.0, 1174.0, 1.0)
	check(absf(n.x - 1174.0) < 0.6, "train: to the inch (%.1f)" % n.x)
	check(absf(dot.position.x - 1300.0) < 0.6, "train: whoever rides comes along")
	n.pull_out()
	await frames(270)
	check(absf(n.x - (1174.0 - TrainNine.way(n.gone))) < 0.1, "train: she leaves by the book")
	check(TrainNine.way(90) > 33.0 and TrainNine.way(90) < 36.0 and absf(TrainNine.way(270) - 255.0) < 3.0, "train: 34 units after 90 ticks, 255 after 270")
	await frames(330)
	check(not dot.visible, "train: in the tunnel nobody is seen")
	n.take_away()
	dot.gone()
	check(room().things.is_empty(), "train: nothing stays")
