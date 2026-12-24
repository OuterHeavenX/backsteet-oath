extends "res://tests/after_base.gd"
## One evening of the Big Top from the poster to the house lights (scripts/after/bigtop.gd), the posters (ui/bt_board.gd), the open
## ring (bt_open.gd), the people in the tent, and everything that can go wrong on the way: scripts/after/*.gd of the tent.

const PARTS := ["board", "posters", "people", "punch", "kick", "sisters", "thrice", "in_the_way", "leave", "go_on", "guest_only", "stands", "stars", "hats", "eight", "open_punch", "open_kick", "open_low", "open_all", "ways", "looks", "helpers", "sits_in", "measure"]

func tent() -> Node:
	return After.parts.bigtop

func in_tent(opts: Dictionary = {}) -> void:
	await evening("bw_bigtop", "x:900", opts)
	GameState.set_flag("bt_open")
	GameState.set_flag("bt_met")
	GameState.after["bigtop"] = opts.get("book", {}).duplicate(true)
	for f in opts.get("won", []):
		GameState.set_flag(f)
	tent()._crew(true)               # the room was built before the tent was open

## Presses the button with these words, wherever it is on the open menu.
func press(words: String) -> bool:
	var m: Control = w.top_menu()
	if m == null:
		return false
	if m is BtBoard:
		m._born = 0
	for b in m.find_children("*", "Button", true, false):
		if b is SheetKit.Card and not b.is_queued_for_deletion() and b.is_visible_in_tree() and b.find_children("*", "Label", true, false).any(func(l): return l.text == words):
			b.pressed.emit()
			return true
	return false

func on_board() -> bool:
	return await until(func(): return w.top_menu() is BtBoard, 300)

func see(what: String) -> bool:
	if w.top_menu() == null:
		return false
	return w.top_menu().find_children("*", "Label", true, false).any(func(l): return what in l.text and l.is_visible_in_tree() and not l.is_queued_for_deletion())

func give(id: String) -> void:
	nico().equip_weapon(id, 7)

func beat_all(button: String, cond: Callable, limit: int = 12000) -> bool:
	return await brawl(button, cond, limit)

## The quick way through: everybody who may fall falls.
func mow(cond: Callable, limit: int = 4000) -> bool:
	var t := 0
	while t < limit and not cond.call():
		if tent().fighting():
			for e in enemies():
				if e is Boss:
					e.brain.tricks = 9
					e.min_hp = 1
					e.hp = 1
					e.brain.was_hit(nico(), {})
				elif not e.entering:
					e.hp = 0
					e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 100}, 0.0, 1, false)
		await frames(6)
		t += 6
	return cond.call()

# ---------------------------------------------------------------- the posters
func _board() -> void:
	await in_tent({"won": ["bt_1a", "bt_1c"], "book": {"best": {}}})
	tent().program()
	check(await on_board(), "board: it opens")
	var m: BtBoard = w.top_menu()
	check(m.at == 2 and m.cards.size() == 9, "board: on the first evening he has not won (%d)" % m.at)
	check(see("2 OF 24 STARS"), "board: the stars are counted")
	await frames(30)
	await snap("board_row")
	m._born = 0
	m.bring(2)
	await frames(10)
	check(see("RAISE THE CURTAIN") and see("What flies can fly back") and see("Send the tuna back"), "board: rule, stars, button")
	check(not see("ONLY THE GUEST"), "board: not won, so no short way")
	await snap("board_front")
	m.step(-1)
	await frames(10)
	check(see("ONLY THE GUEST"), "board: the first evening is won")
	await snap("board_front_won")
	m.bring(4)
	await frames(6)
	check(see("AFTER EVENING 3") and not see("RAISE THE CURTAIN"), "board: the fourth hangs rolled up")
	press("BACK")
	await frames(6)
	check(m.front == null and w.top_menu() == m, "board: back to the line")
	for b in m.find_children("*", "Button", true, false):
		if b.is_visible_in_tree():
			check(b.size.x >= 44.0 and b.size.y >= 44.0, "board: every button is large enough for a thumb (%s)" % b.size)
	press("BACK")
	await frames(20)
	check(w.top_menu() == null and After.job == null, "board: and away")
	tidy("board")

## From the second evening on somebody drums along in the last third of the main event, until the story has told who.
func _sits_in() -> void:
	var c: Node = After.parts.callers
	for no in [2, 3, 7]:
		await in_tent({"won": range(1, no).map(func(i): return "bt_%da" % i)})
		tent().raise(no, 2, true)
		check(await until(func(): return tent().state == "guest", 4000), "sits in, evening %d: the main event" % no)
		god = true
		await frames(60)
		check(not c.sits_in, "sits in, evening %d: nobody at first" % no)
		for g in tent().guests:
			g.b.hp = int(g.b.max_hp * 0.3)
		await frames(50)
		check(c.sits_in == (no < 7), "sits in, evening %d: %s" % [no, "somebody drums along" if no < 7 else "in the seventh he does not come"])
		check((Audio._current_music == "bigtop_drums") == (no < 7), "sits in, evening %d: one hears it (%s)" % [no, Audio._current_music])
		var there: Array = room().vis.life.reels.filter(func(x): return x.name == "an_drummer" and is_instance_valid(x.spr) and x.spr.is_visible_in_tree())
		check((there.size() > 0) == (no < 7), "sits in, evening %d: one sees him (%d)" % [no, there.size()])
		await frames(90)
		await snap("sits_in_%d" % no)
		tent().give_up()
		await press_sheet("stay")
		await until(func(): return After.job == null, 1200)
		await frames(50)
		check(not c.sits_in, "sits in, evening %d: and he is gone" % no)
		tidy("sits in, evening %d" % no)

func _posters() -> void:
	var all: Array = []
	for i in range(1, 9):
		all.append("bt_%da" % i)
	await in_tent({"won": all + ["bt_3b", "bt_8c"], "book": {"open_best": 14, "run": {"no": 3, "from": 1, "stars": {}, "hp": 90, "points": 40}}})
	tent().program(5)
	await on_board()
	var m: BtBoard = w.top_menu()
	await frames(40)
	await snap("posters_mid")
	for i in [3, 8, 9]:
		m.bring(i)
		await frames(8)
		for l in m.front.get_children():
			check(l.position.x + l.size.x <= get_viewport().get_visible_rect().size.x - 8.0, "posters: %d keeps inside the edge (%s at %s, %s wide)" % [i, l.get("text"), l.position, l.size.x])
		await snap("posters_%d" % i)
		if i == 3:
			check(see("GO ON: SECOND BOUT") and see("ONLY THE GUEST") and see("RAISE THE CURTAIN"), "posters: three ways into evening three")
		elif i == 8:
			check(see("ONLY THE SECOND BOUT"), "posters: evening eight has its second bout")
		else:
			check(see("FROM ROUND 1") and see("FROM ROUND 6") and see("NICO VALE  14"), "posters: the open ring from the block below his best")
	var vs := get_viewport().get_visible_rect().size
	for l in m.front.get_children():
		check(l.position.x >= 0 and l.position.x + l.size.x <= vs.x + 1.0 and l.position.y + l.size.y <= vs.y, "posters: %s is on the screen" % l)
	m.bring(3)
	await frames(4)
	press("GO ON: SECOND BOUT")
	check(await until(func(): return tent().state == "bout", 600), "posters: GO ON goes on")
	check(tent().no == 3 and tent().bout == 1 and nico().hp > 0 and is_equal_approx(tent().show.points, 40.0), "posters: with the second bout, and the house as warm as it was")
	tent().give_up()
	await frames(90)
	tidy("posters")

func _people() -> void:
	await in_tent()
	GameState.after.bigtop = {}
	GameState.set_flag("bt_met", false)
	check(await ask("birdie", 0), "people: Birdie can be spoken to")
	check(await on_board(), "people: Birdie tells him, then the posters")
	check(GameState.has_flag("bt_met") and (w.top_menu() as BtBoard).at == 1, "people: on evening one")
	w.top_menu()._born = 0
	w.top_menu()._back()
	await frames(20)
	check(await ask("birdie", 0), "people: and a second time")
	check(await on_board(), "people: Birdie opens the board")
	w.top_menu()._born = 0
	w.top_menu()._back()
	await frames(20)
	check(not Story.busy, "people: and is done with it")
	for kind in ["none", "part", "champ"]:
		GameState.after.bigtop.erase("benny")
		GameState.stats["ladder_best"] = 0 if kind == "none" else 4
		GameState.set_flag("ladder_champion", kind == "champ")
		auto_dialogue = false
		check(await ask("benny", 0), "people: Benny can be spoken to")
		await frames(12)
		check(w.dialogue.active and w.dialogue.lines[0][2] == Content.lines("bt_benny_" + kind)[0][2], "people: Benny knows how far he came (%s)" % kind)
		auto_dialogue = true
		await until(func(): return not w.dialogue.active and not Story.busy, 300)
	auto_dialogue = false
	check(await ask("benny", 0), "people: Benny can be spoken to")
	check(await until(func(): return w.dialogue.choosing, 300), "people: the second time he has his shop")
	check(w.dialogue.choice_box.get_child_count() == 3, "people: shop, chat, leave, and no ladder in the tent")
	answer = 2
	auto_dialogue = true
	await until(func(): return not w.dialogue.active and not Story.busy, 300)
	for id in ["use_bt_tess", "use_bt_walter"]:
		check(await ask(id.trim_prefix("use_"), 0), "people: %s: there is a place for it" % id)
		await frames(10)
		check(w.dialogue.active, "people: %s has something to say" % id)
		await until(func(): return not w.dialogue.active and not Story.busy, 300)
	await frames(10)
	tidy("people")

# ---------------------------------------------------------------- an evening
func _whole(button: String, no: int, level: int, opts: Dictionary = {}) -> void:
	await in_tent(opts.merged({"level": level}))
	give("bat")
	var was := nico().held
	var had: int = Pay.have()
	var t := tent()
	var from := Time.get_ticks_msec()
	t.raise(no)
	check(await until(func(): return t.state == "bout", 1100), "%s %d: the curtain goes up" % [button, no])
	check(room().find_npc("birdie") == null and nico().held == "" and w.hud != null, "%s %d: Birdie is behind the curtain, his hands are empty" % [button, no])
	var ticks0: int = room().ticks
	check(await beat_all(button, func(): return t.bout == 1), "%s %d: the first bout" % [button, no])
	check(t.left_open().get("from", 0) == 1, "%s %d: the pause is written down" % [button, no])
	check(await beat_all(button, func(): return t.state in ["hello", "guest"]), "%s %d: the second" % [button, no])
	check(await until(func(): return t.state == "guest", 1200), "%s %d: the guest has said hello" % [button, no])
	check(await beat_all(button, func(): return t.state == "over", 16000), "%s %d: the main event" % [button, no])
	print("NOTE %s evening %d level %d: %d s" % [button, no, level, (room().ticks - ticks0) / 60])
	check(GameState.has_flag("bt_%da" % no) and t.left_open().is_empty(), "%s %d: the star is his before a word is said" % [button, no])
	await until(func(): return w.top_menu() is ResultSheet, 1500)
	check(w.top_menu() is ResultSheet and w.top_menu().data.title == "THE HOUSE STANDS", "%s %d: the sheet" % [button, no])
	check(SpriteLib.sheets().size() <= 8, "%s %d: no more than eight sheets (%s)" % [button, no, SpriteLib.sheets()])
	await press_sheet("stay")
	await until(func(): return After.job == null and not SceneFlow.is_black(), 200)
	check(nico().held == was and nico().held_dur == 7, "%s %d: his bat is back (%s, %d)" % [button, no, nico().held, nico().held_dur])
	check(room().find_npc("birdie") != null and room().find_npc("benny") != null, "%s %d: everybody is back in his place" % [button, no])
	check(Pay.have() >= had + 6, "%s %d: six tickets" % [button, no])
	check(room().vis.mood == "" and room().vis._dark_target == 1.0, "%s %d: the house is lit" % [button, no])
	await frames(20)
	tidy("%s %d" % [button, no])

func _punch() -> void:
	await _whole("punch", 1, 14)

func _kick() -> void:
	await _whole("kick", 3, 30, {"won": ["bt_1a", "bt_2a"]})

func _sisters() -> void:
	await in_tent({"level": 18, "won": ["bt_1a"]})
	var t := tent()
	t.raise(2, 2, true)
	check(await until(func(): return t.state == "guest", 1200), "sisters: both are there")
	check(t.guests.size() == 2 and t.guests.all(func(g): return g.b.hat == "rain" and g.b.scripted_anim == "" and g.b.modulate.a == 1.0), "sisters: each with a rain hat")
	check(boxes_heard("bt_e2_hello"), "sisters: they say hello the first time")
	await beat_all("punch", func(): return t.state == "over", 16000)
	check(await until(func(): return w.top_menu() is ResultSheet, 1500), "sisters: both shake hands")
	check(t._met(2) == 2, "sisters: and are friends")
	check(t.guests.all(func(g): return g.b.state in ["idle", "walk"]), "sisters: nobody is left on the floor %s" % [t.guests.map(func(g): return [g.id, g.b.state, g.b.anim, g.b.hp])])
	w.top_menu().hurry()
	await frames(30)
	await press_sheet("more")
	check(await until(func(): return t.state == "guest", 900), "sisters: ONLY THE GUEST, straight from the sheet")
	check(t.only and t.bout == 2, "sisters: nothing but them")
	t.give_up()
	await frames(90)
	tidy("sisters")

func boxes_heard(_id: String) -> bool:
	return tent()._met(tent().no) >= 1

## The same bout lost three times, won at the fourth, and paid once.
func _thrice() -> void:
	await in_tent({"level": 18})
	give("bat")
	var t := tent()
	t.raise(1)
	await until(func(): return t.state == "bout", 1100)
	await mow(func(): return t.bout == 1)
	await until(func(): return t.state == "bout", 400)
	var level := GameState.level
	var from := [GameState.level, GameState.xp, GameState.stripes()]
	var paid := 0
	for i in 3:
		floor_him()
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "thrice: NOT TONIGHT (%d)" % i)
		paid += int(w.top_menu().data.xp[0])
		if i == 0:
			w.top_menu().hurry()
			await snap("not_tonight")
			check(w.top_menu().data.title == "NOT TONIGHT" and paid == int(GameState.xp_needed(level) * 0.03 * GameState.ng_mult("reward")), "thrice: half of the first bout (%d)" % paid)
		w.top_menu().hurry()
		await frames(20)
		w.top_menu().armed_at = 0
		w.top_menu().go.pressed.emit()
		god = true
		var n := [0]
		check(await until(func(): n[0] += 1; return t.state == "bout", 200) and n[0] < 120, "thrice: from AGAIN to the bell %d ticks" % n[0])
		check(t.bout == 1 and t.tries == i + 1 and not w.defeated and nico().hp == nico().max_hp, "thrice: the same bout, fresh")
		check(t._nuts != null, "thrice: peanuts on the star")
		await frames(30)
		if i == 2:
			await snap("again_tips")
	nico().position = t._nuts.position
	god = false
	nico().hp = 20
	await get_tree().physics_frame
	await get_tree().physics_frame
	check(nico().hp > 20 and t._nuts == null, "thrice: he eats them")
	god = true
	await mow(func(): return t.state == "over", 9000)
	await until(func(): return w.top_menu() is ResultSheet, 1500)
	paid += int(w.top_menu().data.xp[0])
	var whole := int(GameState.xp_needed(level) * 0.30 * GameState.ng_mult("reward"))
	check(GameState.level != level or absi(paid - whole) <= 4, "thrice: everything is paid once (%d of %d)" % [paid, whole])
	check(Pay.grown(from) >= paid, "thrice: and it has arrived")
	await press_sheet("stay")
	await frames(60)
	check(nico().held == "bat", "thrice: the bat is back")
	tidy("thrice")

## LEAVE THE RING at every moment of an evening.
func _leave() -> void:
	await in_tent({"level": 18, "book": {"met": {"1": 2}}})
	var t := tent()
	for where in ["curtain", "bout", "pause", "hello", "guest", "over"]:
		give("bat")
		t.raise(1)
		var there := func(): return t.state == where
		await frames(24)
		if where != "curtain":
			await mow(there, 6000)
		check(t.state == where, "leave: he is there (%s, %s)" % [where, t.state])
		if where == "over":
			await frames(30)
		var had := Pay.grown([GameState.level, GameState.xp, GameState.stripes()])
		t.give_up()
		await frames(80)
		check(After.job == null and nico().held == "bat" and had == 0, "leave: out of it, and the bat is back (%s)" % where)
		check(t.left_open().is_empty(), "leave: nothing is left open (%s)" % where)
		check(room().actors.all(func(a): return a == nico() or a is NPC or a == room().hazard_actor), "leave: nobody of theirs stands about (%s)" % where)
		tidy("leave " + where)

## The browser is closed in every pause.
func _go_on() -> void:
	await in_tent({"level": 18, "won": ["bt_1a"]})
	give("bat")
	var t := tent()
	t.raise(1)
	await until(func(): return t.state == "bout", 1100)
	t.show.count("pancake", 3)
	await frames(4)
	check(GameState.has_flag("bt_1c"), "go on: a star is his the moment he has earned it")
	for pause in [1, 2]:
		await mow(func(): return t.state == "pause" and t.bout == pause, 4000)
		await frames(10)
		t.show.points = 77.0
		t._note_run(t.left_open())
		await close_and_load()
		t = tent()
		check(room().room_id == "bw_under" and absf(nico().position.x - 950.0) < 20.0, "go on: he stands before the tent (%s, %d)" % [room().room_id, nico().position.x])
		check(nico().held == "bat" and not GameState.after.bigtop.has("coat"), "go on: with his bat")
		check(GameState.has_flag("bt_1c") and After.job == null, "go on: and with his star")
		await w.change_room("bw_bigtop", "x:900")
		await frames(20)
		give("bat")                  # nobody carries one from room to room
		check(int(t.left_open().get("from", 0)) == pause, "go on: the poster remembers pause %d" % pause)
		t.program(1)
		await on_board()
		w.top_menu()._born = 0
		w.top_menu().bring(1)
		await frames(5)
		check(press("GO ON: SECOND BOUT" if pause == 1 else "GO ON: THE GUEST"), "go on: the button says so")
		var want := "bout" if pause == 1 else "guest"
		check(await until(func(): return t.state == want, 1500), "go on: and there he is")
		check(t.bout == pause and t.show.stars.get("pancake", 0) == 3, "go on: the counters as well")
	await mow(func(): return w.top_menu() is ResultSheet, 5000)
	check(t.left_open().is_empty(), "go on: a win closes the book")
	await press_sheet("stay")
	await frames(60)
	tidy("go on")

func _guest_only() -> void:
	await in_tent({"level": 18, "won": ["bt_1a"], "book": {"met": {"1": 2}}})
	var t := tent()
	t.raise(1, 2, true)
	check(await until(func(): return t.state == "guest", 600), "only: Duke at once")
	await mow(func(): return w.top_menu() is ResultSheet, 5000)
	check(int(w.top_menu().data.xp[0]) == int(GameState.xp_needed(18) * 0.16 * GameState.ng_mult("reward")) and int(w.top_menu().data.cash) == 0, "only: 16 percent, no purse")
	await press_sheet("go")
	check(await until(func(): return t.no == 2 and t.state == "bout", 1300), "only: NEXT EVENING goes straight on")
	check(SpriteLib.sheets().size() <= 8, "only: Duke's people have left the memory (%s)" % [SpriteLib.sheets()])
	t.give_up()
	await frames(80)
	tidy("only")

## He does nothing at all: it ends.
func _stands() -> void:
	await in_tent({"level": 14})
	var t := tent()
	t.raise(1)
	await until(func(): return t.state == "bout", 1100)
	god = false
	check(await until(func(): return w.top_menu() is ResultSheet, 9000), "stands: whoever does nothing is knocked out")
	god = true
	await press_sheet("stay")
	await frames(60)
	tidy("stands")

func _stars() -> void:
	await in_tent({"level": 18})
	var t := tent()
	t.raise(1, 2)
	await until(func(): return t.state == "guest", 1200)
	t.show.count("bravo", 3)
	await frames(3)
	check(GameState.has_flag("bt_1b") and not GameState.has_flag("bt_1a"), "stars: the second one")
	floor_him()
	await until(func(): return w.top_menu() is ResultSheet, 900)
	check(w.top_menu().data.marks[1][1] and not w.top_menu().data.marks[0][1], "stars: it stands on the sheet of an evening he has lost")
	god = true
	await press_sheet("stay")
	await frames(60)
	check(After.lamps.burns("bt_1b"), "stars: and its lamp burns")
	tidy("stars")

## The hat of a guest: with the last of his three stars, whichever that is, once, and he has a line about it on the sheet.
func _hats() -> void:
	for no in range(1, 9):
		var last: String = "abc"[no % 3]                # won last, or the second or the third star last, on an evening he then loses
		await in_tent({"level": 18, "won": ["a", "b", "c"].filter(func(k): return k != last).map(func(k): return "bt_%d%s" % [no, k]), "book": {"met": {str(no): 2}, "open_met": 1}})
		var t := tent()
		var row: Dictionary = t.evening(no)
		check(not GameState.has_prize(row.hat) and SpriteLib.hat(row.hat).get("texture") != null, "hats: evening %d, not yet" % no)
		t.raise(no, 1 if no == 8 else 2, true)
		check(await until(func(): return t.fighting(), 1500), "hats: evening %d begins" % no)
		if last == "a":
			check(await mow(func(): return w.top_menu() is ResultSheet, 9000), "hats: evening %d is won" % no)
		else:
			t.show.count(str(row[last][0]), int(row[last][1]))
			await frames(3)
			check(GameState.has_prize(row.hat), "hats: evening %d, the last star of the three, and it is his" % no)
			if no == 1:
				await snap("hat_toast")
			floor_him()
			await until(func(): return w.top_menu() is ResultSheet, 1200)
			god = true
		check(GameState.has_prize(row.hat) and w.top_menu() is ResultSheet and w.top_menu().data.get("quote", []) == row.gives, "hats: evening %d, the guest has a line about it" % no)
		if w.top_menu() is ResultSheet:
			w.top_menu().hurry()
			await frames(40)
			await snap("hat_%d" % no)
		await press_sheet("stay")
		await frames(60)
		t.raise(no, 1 if no == 8 else 2, true)
		await until(func(): return t.fighting(), 1500)
		floor_him()
		await until(func(): return w.top_menu() is ResultSheet, 1200)
		god = true
		check(w.top_menu() is ResultSheet and not w.top_menu().data.has("quote"), "hats: evening %d, he says it once" % no)
		await press_sheet("stay")
		await frames(60)
	var m := PrizeMenu.new()
	w.push_menu(m)
	await frames(20)
	await screen(m, "hats, the tree")
	m.close()
	await frames(10)
	tidy("hats")

func _eight() -> void:
	await in_tent({"level": 18, "won": ["bt_7a", "bt_8a"], "book": {"open_met": 1}})
	var t := tent()
	t.raise(8, 1, true)
	check(await until(func(): return t.state == "bout", 900), "eight: only the second bout")
	check(enemies().any(func(e): return e.display_name == "Mr. Tuck"), "eight: Mr. Tuck and his line")
	await mow(func(): return w.top_menu() is ResultSheet, 4000)
	check(int(w.top_menu().data.xp[0]) == int(GameState.xp_needed(18) * 0.08 * GameState.ng_mult("reward")), "eight: its share")
	await press_sheet("go")
	check(await until(func(): return t.ring != null and t.state == "bout", 1500), "eight: after the last evening comes the open ring")
	t.give_up()
	await frames(80)
	t.raise(8)
	await until(func(): return t.state == "bout", 1300)
	await mow(func(): return w.top_menu() is ResultSheet, 9000)
	check(SpriteLib.sheets().size() <= 8, "eight: at most eight sheets (%s)" % [SpriteLib.sheets()])
	await press_sheet("stay")
	await frames(60)
	tidy("eight")

# ---------------------------------------------------------------- the open ring
func ring_up(from: int, book: Dictionary = {}, level: int = 18) -> Node:
	var all: Array = range(1, 9).map(func(i): return "bt_%da" % i)
	await in_tent({"level": level, "won": all, "book": book})
	tent().open_ring(from)
	check(await until(func(): return tent().state == "bout", 1300), "ring_up: round %d" % from)
	return tent()

func _open_punch() -> void:
	var t: Node = await ring_up(1, {}, 14)
	await frames(20)
	await snap("open_ring")
	for k in range(1, 6):
		check(await beat_all("punch", func(): return t.ring == null or t.ring.won >= k, 12000), "open: PUNCH alone wins round %d" % k)
	await until(func(): return t.ring.at == 6 and t.state == "bout", 1500)
	check(t.ring.at == 6 and t.rules.size() == (1 if BtRule.make("returns", t) != null else 0), "open: the next block, its rule")
	t.give_up()
	await frames(80)
	tidy("open punch")

func _open_kick() -> void:
	var t: Node = await ring_up(31, {"open_best": 35}, 30)
	for k in range(31, 34):
		check(await beat_all("kick", func(): return t.ring == null or t.ring.won >= k, 14000), "open: KICK alone wins round %d" % k)
	t.give_up()
	await frames(80)
	tidy("open kick")

## Knocked out in round 7: rounds 1 to 5 and half of round 6. Then a question, a closed browser, a bow.
func _open_low() -> void:
	var t: Node = await ring_up(1)
	answer = 1
	await mow(func(): return t.ring.won == 6, 6000)
	check(GameState.after.bigtop.open_best == 6 and t.ring.wraps == 1, "open: the record grows with every round, his hands are wrapped")
	var o: BtOpen = t.ring
	var want := int(o.safe.xp) + int(o.rest.xp * 0.5)
	check(int(o.safe.xp) >= int(GameState.xp_needed(18) * 0.29) and int(o.rest.xp) > 0, "open: five rounds are worth six minutes, and safe")
	await until(func(): return t.state == "bout", 400)
	floor_him()
	await until(func(): return w.top_menu() is ResultSheet, 900)
	god = true
	check(w.top_menu().data.title == "ROUND 6" and int(w.top_menu().data.xp[0]) == want, "open: the safe part and half of the rest (%s, %d of %d)" % [w.top_menu().data.title, w.top_menu().data.xp[0], want])
	w.top_menu().hurry()
	await snap("open_sheet")
	await press_sheet("go")
	check(await until(func(): return t.ring != null and t.ring.at == 1 and t.state == "bout", 900), "open: AGAIN from the first round")
	auto_dialogue = false
	await mow(func(): return w.dialogue.active, 6000)
	check(w.dialogue.choosing or await until(func(): return w.dialogue.choosing, 200), "open: Benny asks")
	await snap("benny_asks")
	auto_dialogue = true
	await close_and_load()
	t = tent()
	check(room().room_id == "bw_under" and int(t.left_open().get("round", 0)) == 6, "open: closed at the question, and round 6 is waiting")
	await w.change_room("bw_bigtop", "x:900")
	await frames(20)
	t.go_on()
	check(await until(func(): return t.state == "bout" and t.ring.at == 6, 900), "open: GO ON: ROUND 6")
	check(int(t.ring.safe.xp) > 0, "open: with what was safe")
	answer = 3
	await mow(func(): return w.top_menu() is ResultSheet, 9000)
	check(w.top_menu().data.title == "ROUND 10" and not w.top_menu().data.lost, "open: a bow after ten (%s)" % w.top_menu().data.title)
	check(t.left_open().is_empty(), "open: nothing is left open")
	await press_sheet("go")
	check(await until(func(): return t.ring != null and t.ring.at == 1 and t.state == "bout", 900), "open: AGAIN after GO ON starts at the first round")
	check(int(t.ring.safe.xp) == 0 and t._left.is_empty(), "open: and with nothing in his pocket, so nothing is paid twice")
	t.give_up()
	await frames(80)
	answer = 0
	tidy("open low")

func _open_all() -> void:
	var t: Node = await ring_up(1)
	var most := [0, ""]
	var over_five := [0]
	var seen := {}
	answer = 2
	while t.ring != null and w.top_menu() == null:
		var o: BtOpen = t.ring
		if SpriteLib.sheets().size() > most[0]:
			most[0] = SpriteLib.sheets().size()
			most[1] = "%d %s" % [o.at, SpriteLib.sheets()]
		over_five[0] = maxi(over_five[0], enemies().size())
		if not seen.has(o.at) and t.state in ["bout", "guest"]:
			seen[o.at] = 1
			if o.at in [15, 32]:
				check(enemies().size() > 0 and Pay.foes(7, o.block()).tier == 8, "all: round %d is harder" % o.at)
		await mow(func(): return false, 6)
	check(seen.size() == 35, "all: 35 rounds (%d)" % seen.size())
	check(most[0] <= 8, "all: at most eight sheets at any time (%d in round %s)" % most)
	check(over_five[0] <= 5, "all: at most five on their feet (%d)" % over_five[0])
	check(w.top_menu() is ResultSheet and w.top_menu().data.title == "ROUND 35", "all: then everybody applauds")
	check(int(GameState.after.bigtop.open_best) == 35 and int(w.top_menu().data.tickets) >= 42, "all: written down, %d tickets" % int(w.top_menu().data.tickets))
	await press_sheet("stay")
	await frames(60)
	answer = 0
	tidy("open all")

# ---------------------------------------------------------------- from outside
func _ways() -> void:
	await evening("oq_kettle", "x:600", {"level": 18, "after": {"story": {"list": 1}, "bigtop": {}}})
	var t := tent()
	var l: Dictionary = After.lamps.lamp("bt_4b")
	check(t.pause_card().is_empty() and not GameState.check("gate:bigtop"), "ways: no tent yet, no card")
	check("carousel" in str(t.lamp_way(l).get("says", "")), "ways: the lamp sends him to Birdie (%s)" % t.lamp_way(l).get("says", ""))
	GameState.set_flag("bt_open")
	check(t.pause_card().sub == "0 of 24 stars  ·  bus $2" and not t.pause_card().off, "ways: a card in the pause menu (%s)" % t.pause_card().sub)
	t.lamp_way(l).do.call()
	check(await until(func(): return room() != null and room().room_id == "bw_bigtop" and not w.transitioning, 600), "ways: by bus into the tent")
	check(await until(func(): return GameState.has_flag("bt_met") and w.top_menu() is BtBoard, 600), "ways: Birdie says hello first")
	w.top_menu()._born = 0
	w.top_menu()._back()
	await frames(20)
	check(t.objective() != "", "ways: the line at the top knows tonight's evening (%s)" % t.objective())
	GameState.set_flag("bt_1a")
	check(t.due_no() == 2, "ways: evening two is next")
	tidy("ways")

## Only for photographs.
func _looks() -> void:
	await in_tent({"level": 18, "won": ["bt_1a"]})
	var t := tent()
	await snap("house")
	t.raise(2)
	await frames(60)
	await snap("a_dark")
	await until(func(): return w.ui_layer.get_children().any(func(c): return c is BtBoard.RuleCard), 900)
	await frames(30)
	await snap("b_card")
	await until(func(): return t.state == "bout", 900)
	await frames(50)
	await snap("c_bout")
	await mow(func(): return t.state == "pause", 3000)
	await frames(80)
	await snap("d_out")
	await mow(func(): return t.state == "hello", 3000)
	auto_dialogue = false
	await until(func(): return w.dialogue.active, 900)
	await frames(40)
	await snap("e_hello")
	auto_dialogue = true
	await until(func(): return t.state == "guest", 900)
	await frames(30)
	await snap("f_guest")
	await mow(func(): return t.state == "over", 3000)
	auto_dialogue = false
	await until(func(): return nico().scripted_anim == "offer", 600)
	await frames(8)
	await snap("g_hand")
	auto_dialogue = true
	await until(func(): return w.top_menu() is ResultSheet, 900)
	w.top_menu().hurry()
	await snap("h_sheet")
	await press_sheet("stay")
	await frames(60)
	check(After.job == null, "looks: over")

## The two useful prizes: Brenda lies ready where the evening begins, and once in it the whistle brings a friend when he is low.
func _helpers() -> void:
	await evening("bw_bigtop", "x:640", {"level": 18, "lamps": 40})
	for id in ["tuna", "brass_whistle"]:
		After.prizes.give(id)
	god = false
	var t := await curtain_up(1)
	check(room().pickups.any(func(q): return q.kind == "weapon" and q.weapon_id == "tuna"), "helpers: Brenda lies ready")
	var friends := func(): return room().actors.filter(func(a): return a is Enemy and a.team == Actor.TEAM_PLAYER)
	await frames(60)
	check(friends.call().is_empty(), "helpers: nobody comes while he is well")
	nico().hp = int(GameState.max_hp() * 0.2)
	check(await until(func(): return friends.call().size() == 1, 120), "helpers: somebody comes running")
	await snap("friend")
	god = true
	nico().hp = GameState.max_hp()
	check(await brawl("punch", func(): return t.state == "pause", 9000), "helpers: the first bout ends")
	check(await until(func(): return friends.call().is_empty(), 900), "helpers: he goes home when it is quiet")
	check(await until(func(): return t.state == "bout", 1200), "helpers: the second bout")
	god = false
	nico().hp = int(GameState.max_hp() * 0.2)
	await frames(120)
	check(friends.call().is_empty(), "helpers: once an evening")
	god = true
	t.give_up()
	await press_sheet("stay")
	check(await until(func(): return After.job == null and not w.transitioning, 1200), "helpers: over")
	await frames(60)
	tidy("helpers")

## Somebody who has read the card: three fists, a kick, a kick from the air, and from the beginning. He knows nothing of the guests' tricks.
var _turn := 0
func _varied(over: Callable) -> void:
	var p := nico()
	var c = After.parts.bigtop.company
	if c != null and is_instance_valid(c.mark):      # OURS: into the ring, and PUNCH when it closes
		var way: Vector2 = c.mark.position - p.position
		steer(Vector2(0.0 if absf(way.x) < 12.0 else signf(way.x), 0.0 if absf(way.y) < 5.0 else signf(way.y)))
		if c.mark.t >= c.mark.warn - 6:
			steer(Vector2.ZERO)
			await tap("punch", 2)
		await frames(1)
		return
	_turn += 1
	var near := func() -> bool: return enemies().any(func(e): return not (e is Boss and e.brain is BtGuest and e.brain.out) and absf(e.position.x - p.position.x) < 34.0 and absf(e.position.y - p.position.y) < 10.0)
	match _turn % 3:
		0:
			await brawl("punch", over, 34)
		1:
			await brawl("kick", func(): return over.call() or (p.state == "attack" and p.atk_id.begins_with("kick")), 40)
			await until(func(): return p.state != "attack", 40)
		2:
			if near.call() and p.state in ["idle", "walk"]:
				await tap("jump", 2)
				await frames(9)
				await tap("kick", 2)
				await until(func(): return p.z <= 0.0 and p.state != "attack", 60)
			else:
				_turn -= 1
				await frames(1)
				await brawl("punch", func(): return over.call() or near.call(), 20)

## Nico stands on the very spot where the guest of the evening wants to stop: the evening goes on all the same.
func _in_the_way() -> void:
	for no in [3, 2, 7]:
		await in_tent({"won": range(1, 9).map(func(i): return "bt_%da" % i)})
		var t := tent()
		t.raise(no, 2)
		check(await until(func(): return not t.guests.is_empty(), 1500), "in the way, evening %d: the guest is announced" % no)
		nico().position = Vector2(t.guests[0].b.position.x + 3.0, 257.0)
		await until(func(): return t.fighting(), 900)
		check(t.fighting(), "in the way, evening %d: the fight begins (%s)" % [no, t.state])
		t.give_up()
		await frames(90)
	# and if anything else should ever keep a guest from getting there, the evening does not wait for him
	await in_tent({"won": ["bt_1a"]})
	var late := tent()
	late.raise(1, 2)
	await until(func(): return not late.guests.is_empty(), 1500)
	late.guests[0].b.set_physics_process(false)
	var pin := func(): late.guests[0].b.position.y -= 1.4 if late.guests[0].b.position.y > 240.0 else 0.0
	get_tree().physics_frame.connect(pin)
	await until(func(): return late.fighting(), 900)
	get_tree().physics_frame.disconnect(pin)
	late.guests[0].b.set_physics_process(true)
	check(late.fighting(), "in the way: the fight begins all the same (%s)" % late.state)
	late.give_up()
	await frames(90)

## Nobody holds a hand over him here: MEASURE="3:24:kick,9:18:punch:relaxed" plays evening 3 (9 = the open ring) at that level with one
## button and says what it costs: seconds of fight, how often he went down and got up again (AGAIN, in the ring: how far he got). A fifth word is the round, or the bout, he begins with.
func _measure() -> void:
	for row in OS.get_environment("MEASURE").split(",", false):
		var c := row.split(":")
		var no := int(c[0])
		var t: Node
		if no == 9:
			t = await ring_up(int(c[4]) if c.size() > 4 else 1, {"open_met": 1}, int(c[1]))
			answer = int(OS.get_environment("BENNY"))
		else:
			await in_tent({"level": int(c[1]), "won": range(1, 9).map(func(i): return "bt_%da" % i)})
			t = tent()
			t.raise(no, int(c[4]) if c.size() > 4 else 0)
			await until(func(): return t.fighting(), 1500)
		god = false
		Settings.difficulty = "relaxed" if c.size() > 3 and c[3] == "relaxed" else "normal"       # (start() puts it back)
		var lost := [0]
		var by := {}                      # what it was that hurt him, in hundredths of a life
		var hit := func(a, n):
			lost[0] += n
			var from: Actor = a.last_attacker if is_instance_valid(a.last_attacker) else null
			var what: String = "trick" if from == null else (from.char_id + ":" + from.atk_id if from.state == "attack" else from.char_id)
			by[what] = int(by.get(what, 0)) + roundi(100.0 * n / GameState.max_hp())
		nico().damaged.connect(hit)
		var falls := 0
		var marks: Array = []
		var was := ""
		var fight := 0
		var began := room().ticks
		var low := 1.0
		while falls < 6 and room().ticks - began < 60 * 1500:
			var now := "R%d" % t.ring.at if t.ring != null else "%d%s" % [t.bout, "" if no != 8 or t.company == null or t.bout < 2 else ".%d" % t.company.reached]
			if now != was:
				marks.append("%s@%ds %.1f" % [now, fight / 60, float(lost[0]) / GameState.max_hp()])
				was = now
			if t.fighting():
				var a := room().ticks
				if c[2] == "varied":
					await _varied(func(): return not t.fighting())
				else:
					await brawl(c[2], func(): return not t.fighting(), 30)
				fight += room().ticks - a
				low = minf(low, float(nico().hp) / GameState.max_hp())
			else:
				steer(Vector2.ZERO)
				await frames(4)
			if w.top_menu() is ResultSheet:
				if not w.top_menu().data.lost:
					break
				falls += 1
				marks.append("down@%ds %.1f, the guest at %s" % [fight / 60, float(lost[0]) / GameState.max_hp(), t.guests.filter(func(g): return is_instance_valid(g.b)).map(func(g): return "%d%%" % roundi(100.0 * g.b.hp / g.b.max_hp))])
				if no == 9:
					break
				await press_sheet("go")
				await until(func(): return t.fighting(), 600)
		var d: Dictionary = w.top_menu().data if w.top_menu() is ResultSheet else {}
		print("NOTE %s: %s, %d s of fight, fell %d times, %.1f lives, %s, best row %d, pays %s" % [row, d.get("title", "?"), fight / 60, falls, float(lost[0]) / GameState.max_hp(),
			t.show.stars if t.show != null else {}, t.top_blows, [d.get("xp", 0), GameState.xp_needed(GameState.level), d.get("cash", 0), d.get("tickets", 0)]])
		if falls < 6 and not w.top_menu() is ResultSheet:
			print("NOTE HANG %s: state %s, bout %d, nico %s, foes %s, offers %s, box %s, cutscene %s" % [row, t.state, t.bout, [nico().position, nico().state, nico().control_enabled],
				enemies().map(func(e): return [e.enemy_id, e.position, e.state, e.hp, e.hold]), room().offers.map(func(o): return o.id), w.dialogue.active, room().cutscene])
		print("NOTE   ", " | ".join(marks))
		print("NOTE   ", by)
		god = true
		Settings.difficulty = "normal"
		if w.top_menu() is ResultSheet:
			await press_sheet("stay")
		else:
			t.give_up()
		await frames(90)
