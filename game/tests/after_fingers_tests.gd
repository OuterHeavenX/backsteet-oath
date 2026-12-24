extends "res://tests/after_answers_tests.gd"
## What after_answers does not look at. First the marks the odd calls and the men in hats leave in the streets (after_answers knows only a town in
## which nobody has rung yet): `marks` and `hatmen` walk through those rooms in the same way. Then a finger on the glass, with large letters: for
## one thing of each family a real InputEventScreenTouch goes through the window, on the ACTION button or on the menu itself, and the word on
## the button has to be the one of the thing.

func all_parts() -> Array:
	return ["marks_a", "marks_b", "hatmen_a", "hatmen_b", "street", "door41", "stops", "trunk", "menus", "tent", "tube"]

# ---------------------------------------------------------------- the town when every call has been answered
const MARKED := ["int_records", "oq_chainlot", "oq_kettle", "cm_canalwalk", "iy_foundry", "nm_rooftops", "nm_marquee", "ul_tunnel", "fr_dockgate", "bw_steps", "bw_midway", "up_velvet"]

func _marked(ids: Array, night: bool, wanted: Array) -> void:
	var opts := _later(90, {"roof": 0, "wed": 0})
	opts.flags += ODD + ["nc_odd_window_at1", "nc_odd_window_two", "nc_odd_reception_e"]
	opts.after.calls.merge({"best": {}, "gloves": 1})
	for h in HATS:
		opts.after.calls.best[h] = [1, 0]
	var seen: Array = []
	for id in ids:
		await _walk_through("%s, every call answered" % id, func():
			await evening("int_canteen", "x:300", opts)
			for q in Content.quests:
				if not Quests.is_active(q):
					GameState.quests[q] = {"state": "done", "step": 0}
			GameState.night = night
			await w.change_room(id, _spawn_of(id))
			seen.append_array(_looks().keys().map(func(k): return k.get_slice("@", 0))))
	for x in wanted:
		check(x in seen, "marks: %s is there" % x)

func _marks_a() -> void: await _marked(MARKED.slice(0, 6), true, ["look:odd_cat", "look:odd_door", "look:odd_ida", "look:odd_stars"])
func _marks_b() -> void: await _marked(MARKED.slice(6), true, ["look:odd_umbrella", "look:harold"])

func _hat_rooms() -> Array:
	return After.parts.calls.own().hats.map(func(h): return [str(After.parts.hats.lamp_of(h.place)[0]), "npc:" + str(h.comes[0])])
func _hatmen(of: Array) -> void:
	await _marked(of.map(func(r): return r[0]), false, of.map(func(r): return r[1]))
func _hatmen_a() -> void: await _hatmen(_hat_rooms().slice(0, 4))
func _hatmen_b() -> void: await _hatmen(_hat_rooms().slice(4))

# ---------------------------------------------------------------- the finger
func _touch(at: Vector2, down: bool) -> void:
	var ev := InputEventScreenTouch.new()
	ev.position = get_tree().root.get_final_transform() * at
	ev.pressed = down
	Input.parse_input_event(ev)

func _tip(at: Vector2) -> void:
	for down in [true, false]:
		_touch(at, down)
		for i in 6:
			await get_tree().process_frame

## The menus wait a moment by the clock on the wall before they take anything.
func _wall(ms: int = 420) -> void:
	var from := Time.get_ticks_msec()
	while Time.get_ticks_msec() - from < ms:
		await get_tree().process_frame

func _button(action: String) -> Vector2:
	return w.touch.buttons.filter(func(x): return x.action == action)[0].pos

func _tablet(on := true) -> void:
	Settings.touch_controls = "on" if on else "auto"
	Settings.large_text = on
	UIKit.build_theme()
	InputPrompts.kind = "touch" if on else "keyboard"
	InputPrompts.set_process_input(not on)
	w.touch._refresh_active()
	await frames(4)

func _before(at: Vector2) -> void:
	nico().position = room().clamp_ground(at)
	await frames(14)

func _look_spot(talk: String) -> void:
	for p in room().props:
		if is_instance_valid(p) and GameState.pick(p.talk, "") == talk:
			await _before(p.position + Vector2(0, 10))

## ACTION on the glass, with this word on it, and then this holds.
func _act(what: String, word: String, cond: Callable) -> bool:
	check(w.touch.action_live and w.touch.action_label == word, "finger: %s: %s stands on the button (%s)" % [what, word, w.touch.action_label])
	auto_dialogue = false
	await _tip(_button("interact"))
	var ok := await until(cond, ANSWER)
	auto_dialogue = true
	check(ok, "finger: %s answers" % what)
	return ok

## The middle of a button of the menu that is open.
func _on(what: String, b: Control, cond: Callable) -> bool:
	await _wall()
	if not is_instance_valid(b) or not b.is_visible_in_tree():
		check(false, "finger: %s: there is such a button" % what)
		return false
	await _tip(b.get_global_rect().get_center())
	var ok := await until(cond, ANSWER)
	check(ok, "finger: %s" % what)
	return ok

func _with_words(m: Control, words: String) -> Control:
	for b in _buttons_of(m):
		if words in str(b.get("text")) or b.find_children("*", "Label", true, false).any(func(l): return words in l.text):
			return b
	return null

## People, look spots, the door and the board of the line.
func _street() -> void:
	await evening("sx_landing", "x:700", _later(28))
	await _calm()
	await _tablet()
	var someone: NPC = room().npcs.filter(func(n): return n.talkable)[0]
	await _before(someone.position + Vector2(-24, 2))
	await _act("a person", "TALK", func(): return w.dialogue.active or Story.busy or not room().bubbles.is_empty())
	await _settle(room())
	await _look_spot("sx_handcar")
	await _act("a look spot", "LOOK", func(): return w.dialogue.active or Story.busy or w.hud.toast_box.get_child_count() > 0)
	await _settle(room())
	await _look_spot("sx_board")
	if await _act("the line board", "LOOK", func(): return w.top_menu() is LineBoard):
		var m: LineBoard = w.top_menu()
		var other: Control = m.glasses.filter(func(g): return g.id != m.at)[0]
		var id: String = other.id
		await _on("a station on the line board", other, func(): return m.at == id)
		await _on("the start on the line board", m.start, func(): return After.job != null and not w.top_menu() is LineBoard)
	_job_away()
	await evening("oq_kettle", "x:700", {"lamps": 20})
	await _calm()
	await _tablet()
	var d: Dictionary = room().data.doors.filter(func(x): return x.id == "records")[0]
	await _before(Vector2(d.x, room().walk_top + 6.0))
	await _act("a door", "ENTER", func(): return room() != null and room().room_id == "int_records")
	await _tablet(false)

## The twelfth letter: he knocks, turns it over twice and puts it away, everything on the glass.
func _door41() -> void:
	await evening("int_canteen", "x:300", _later(60, {"opened": 0, "wed": 0, "roof": 0, "day": 0, "found": 4095, "given": 2047, "reply": 0}))
	GameState.give_key("mailbag")
	await w.change_room("oq_kettle", "x:900")
	await _calm()
	await _tablet()
	await _before(Vector2(1030, 236))
	await _act("the twelfth letter", "KNOCK", func(): return Story.busy)
	var up := func(): return w.ui_layer.get_children().filter(func(c): return c is LetterCard and not c.is_queued_for_deletion())
	if check2(await until(func(): return not up.call().is_empty(), 1800), "finger: the letter comes up"):
		var c: LetterCard = up.call()[0]
		for i in 3:
			await frames(40)
			check(not up.call().is_empty() and c.side == i, "finger: side %d of the letter" % i)
			await _tip(get_viewport().get_visible_rect().size * 0.5)
			await frames(4)
		check(up.call().is_empty(), "finger: the letter is put away")
	await _settle(room())
	await _tablet(false)

func check2(ok: bool, what: String) -> bool:
	check(ok, what)
	return ok

## The mail car, and one thing of every kind of stop.
func _stops() -> void:
	var b := {"list": 1, "card": 1, "phone": 1, "salt": 2, "off": 10, "m25": 1, "m50": 1, "m75": 1}
	await evening("int_canteen", "x:300", {"lamps": 28, "after": {"story": b}, "flags": OPEN.filter(func(f): return not f in ["sx_hatch", "sx_day"]) + ["sx_mail_wait"]})
	await w.change_room("sx_canal", "x:640")
	await _calm()
	await _tablet()
	if check2(await until(func(): return not room().offers.is_empty(), 300), "finger: the mail car offers itself"):
		await _before(Vector2(730, 246))
		await _act("the mail car", "LOOK", func(): return Story.busy)
	await _settle(room())
	for id in ["phone", "tea", "box", "lastcall", "moles", "choir"]:
		_job_away()
		await evening("sx_landing", "x:900", {"lamps": 20})
		await _tablet()
		await stop_at(id)
		var t := 0
		while t < 3000 and (room().offers.is_empty() or not nico().control_enabled or w.dialogue.active or not nico().calm.get("act", true)):
			if t % 60 == 0:
				kill_all()
			await frames(6)
			t += 6
		if not check2(not room().offers.is_empty(), "finger: %s offers something" % id):
			continue
		var o: Dictionary = room().offers[0]
		if not o.at is Player:                       # (the telephone is picked up by whoever stands right before it, so not from there)
			await _before((o.at.position if o.at is Node2D else o.at) + Vector2(42 if id == "phone" else -12, 8))
		var a := _state()
		await _act("stop " + id, str(o.word), func(): return not _changed(a, _state()).is_empty())
	_job_away()
	await _tablet(false)

## A trunk comes rolling, and PUNCH on the glass bursts it.
func _trunk() -> void:
	await evening("sx_landing", "x:900", {"lamps": 20})
	await _tablet()
	var s = await stop_at("trunks")
	for i in 4000:
		if s.burst > 0:
			break
		for r in s.rolling:
			if r.trunk != null and is_instance_valid(r.trunk) and nico().position.x > r.trunk.position.x and nico().position.x - r.trunk.position.x < 62.0:
				nico().position.y = clampf(r.strip.position.y, room().walk_top + 1, room().walk_bot - 1)
				nico().facing = -1
				_touch(_button("punch"), true)
				await frames(3)
				_touch(_button("punch"), false)
				break
		await frames(1)
	check(s.burst > 0, "finger: a trunk bursts")
	_job_away()
	await _tablet(false)

## PAUSE, the hundred lamps, a district, a lamp and its bus; the hat tree; the board of the calls.
func _menus() -> void:
	await evening("oq_kettle", "x:700", _later(40, {"roof": 0, "wed": 0}))
	await _calm()
	await _tablet()
	await _tip(_button("pause"))
	if check2(await until(func(): return w.top_menu() is PauseMenu, 60), "finger: PAUSE") \
			and await _on("the hundred lamps in the pause menu", _with_words(w.top_menu(), "undred lamps"), func(): return w.top_menu() is LampMenu):
		var m: LampMenu = w.top_menu()
		m.hurry()
		var l: Dictionary = After.lamps.list().filter(func(x): return x.place != m.place and not After.lamps.burns(x.id) and After.lamps.way(x).has("do"))[0]
		var at := Vector2.INF
		var r: Rect2 = m.city.get_global_rect()
		for x in range(int(r.position.x), int(r.end.x), 4):
			for y in range(int(r.position.y), int(r.end.y), 4):
				if m.city.texel(m.city.get_global_transform().affine_inverse() * Vector2(x, y)).distance_to(Vector2(l.at[0], l.at[1])) < 3.0:
					at = Vector2(x, y)
		await _wall()
		await _tip(at)
		check(await until(func(): return m.place == l.place, 60), "finger: the district %s (%s)" % [l.place, m.place])
		var i := 0
		for k in m.groups.size():
			if m.groups[k].any(func(x): return x.id == l.id):
				i = k
		if m.chosen != i:                              # (a second touch on the lamp that is chosen already is its bus)
			await _on("a lamp", m.buttons[i], func(): return m.chosen == i)
		await _on("Take me there", m.go, func(): return w.transitioning or w.top_menu() == null)
		await until(func(): return not w.transitioning, 900)
	await evening("bw_midway", "x:640", _later(60, {"roof": 0, "wed": 0}))
	Pay.add_tickets(300)
	GameState.set_flag("ah_prizes")
	await _calm()
	await _tablet()
	await _look_spot("prizes")
	if await _act("the hat tree", "LOOK", func(): return w.top_menu() is PrizeMenu):
		var m: PrizeMenu = w.top_menu()
		var cell: Control = m.cells.filter(func(c): return not GameState.has_prize(c.id) and c.id != m.chosen)[0]
		var id: String = cell.id
		await _on("a prize", cell, func(): return m.chosen == id)
		await _on("buying it", m.go, func(): return GameState.has_prize(id))
		m.close()
		await frames(4)
	await evening("int_records", "x:235", {"lamps": 28, "after": {"story": {"list": 1, "off": 9, "drum": 8}, "calls": {"open_met": 1}}, "flags": ["calls_told"]})
	for r in ["oq_kettle", "oq_brickrow", "cm_gate", "cm_canalwalk", "iy_gate", "iy_spur"]:      # (only from streets he knows does anybody ring)
		GameState.visited[r] = true
	await _calm()
	await _tablet()
	await _look_spot("switchboard")
	if await _act("the board of the calls", "LOOK", func(): return w.top_menu() is CardBoard or w.dialogue.active):
		if check2(await until(func(): return w.top_menu() is CardBoard, 2400), "finger: the cards lie there"):
			await _on("a card of the calls", w.top_menu().cards.filter(func(c): return c.info.get("open", true))[0], func(): return not w.top_menu() is CardBoard)
	_job_away()
	await _tablet(false)

## The posters, the curtain, and the sheet at the end.
func _tent() -> void:
	await evening("bw_bigtop", "x:900", {"lamps": 28, "level": 24, "flags": ["bt_open", "bt_met"]})
	await _calm()
	await _tablet()
	await _look_spot("bt_board")
	if await _act("the posters", "LOOK", func(): return w.top_menu() is BtBoard):
		var m: BtBoard = w.top_menu()
		if m.front == null:
			await _on("a poster", m.cards[0], func(): return m.front != null)
		await _on("the curtain", _with_words(m, "RAISE"), func(): return After.job != null and w.top_menu() == null)
		if check2(await brawl("punch", func(): return w.top_menu() is ResultSheet, 24000), "finger: the evening has an end"):
			await _wall(1200)
			w.top_menu().hurry()
			await _wall(1200)
			await _on("STAY HERE", w.top_menu().stay, func(): return not w.top_menu() is ResultSheet)
	_job_away()
	await _tablet(false)

## At the brass tube.
func _tube() -> void:
	await evening("sx_landing", "x:900", {"lamps": 28, "flags": OPEN})
	await _tablet()
	After.parts.line.begin("landing", 0)
	if check2(await ride_on("punch", func(): return w.top_menu() is LineCards, 30000), "finger: he gets to the tube"):
		await _on("a card at the tube", w.top_menu().cards[-1], func(): return not w.top_menu() is LineCards)
	_job_away()
	await _tablet(false)
