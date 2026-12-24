extends "res://tests/act4_base.gd"
## The side jobs uptown (scripts/act4/jobs_town.gd): Odette's lamps, letters, van and brass, Mags's soup trolley; the Cold Cases
## before and after the act; and whether everybody and everything in the rooms of Act IV has words at every stage.

const PARTS := ["lamps", "lamps_lost", "letters", "van", "van_lost", "brass", "brass_shut", "trolley", "tipped", "trolley_left", "quiet",
	"easy", "again", "windows", "cases_before", "cases_after", "cases_ends", "journal", "things", "people"]
const DONE := {"state": "done", "step": 0, "data": {}}

var said: Array = []             # every text that came up, in this order: boxes, bubbles over heads, messages
var jobs: Dictionary = {}        # the quests the next game begins with

func _physics_process(_dt: float) -> void:
	if w == null or not is_instance_valid(w):
		return
	if w.dialogue.active and w.dialogue.idx < w.dialogue.lines.size():
		_said(str(w.dialogue.lines[w.dialogue.idx][2]))
	if room():
		for b in room().bubbles:
			if is_instance_valid(b):
				_said(b._label.text.replace("\n", " "))
	for l in w.hud.toast_box.find_children("*", "Label", true, false):
		_said(l.text)

func _said(t: String) -> void:
	t = Story.format_text(t)
	if not t in said:
		said.append(t)

func words_of(id: String) -> Array:
	if Content.bubbles.has(id):
		return Content.bubbles[id].map(func(r): return Story.format_text(str(r[1])))
	if Content.short.has(id):
		return [Story.format_text(str(Content.short[id]))]
	return Content.lines(id).map(func(r): return Story.format_text(str(r[2])))

## Every word of these pieces has come up.
func heard(ids: Array, what: String) -> void:
	for id in ids:
		var words := words_of(id)
		check(not words.is_empty() and words.all(func(t): return t in said), "%s: %s was said" % [what, id])

## A message at the top waits for the one before it.
func soon(id: String, what: String) -> void:
	await until(func(): return came(id), 600)
	heard([id], what)

func came(id: String) -> bool:
	return words_of(id).any(func(t): return t in said)

func _world() -> void:
	for q in jobs:
		GameState.quests[q] = jobs[q].duplicate(true)
	jobs = {}
	await super._world()

# ---------------------------------------------------------------- short cuts
func part() -> Act4Part:
	return Act4.parts["jobs_town"]

func data(qid: String, key: String) -> int:
	return int(GameState.quests.get(qid, {}).get("data", {}).get(key, 0))

func keys(id: String) -> int:
	return int(GameState.key_items.get(id, 0))

func marks(what: String) -> Array:
	return room().props.filter(func(p): return is_instance_valid(p) and p.talk is String and p.talk == what)

func window(i: int) -> Prop:
	for p in marks("velvet_lamp"):
		if int(p.get_meta("window")) == i:
			return p
	return null

## Fells whoever comes until `cond` holds.
func win(cond: Callable, max_frames: int = 3000) -> bool:
	for i in max_frames:
		if cond.call():
			return true
		if i % 12 == 0:
			kill_all()
		await frames(1)
	return cond.call()

## Speaks to somebody and waits until everything is said.
func talk(id: String) -> bool:
	var ok := await super.talk(id)
	await frames(2)
	return await quiet_moment(6000) and ok

func go(id: String, spawn: String) -> void:
	await quiet_moment()
	w.change_room(id, spawn)
	await until(func(): return room() != null and room().room_id == id and not SceneFlow.is_black() and not w.transitioning, 900)
	await frames(6)

func can_go(what: String) -> void:
	check(await quiet_moment(900) and not room().exits_locked and nico().control_enabled, "%s: he can go on" % what)

func shows(kind) -> bool:
	return not (room().get_children() + room().world_node.get_children()).filter(func(n): return is_instance_of(n, kind) and not n.is_queued_for_deletion()).is_empty()

# ================================================================ velvet1
func _lamps() -> void:
	said.clear()
	await start("up_velvet", "x:960", "a4_tower")
	check(npc("odette") != null and marks("velvet_lamp").is_empty(), "lamps: she is there, no window waits")
	await talk("odette")
	heard(["velvet1_offer"], "lamps")
	check(Quests.is_active("velvet1") and keys("window_lamp") == 4 and marks("velvet_lamp").size() == 4, "lamps: four lamps, four windows")
	check(marks("velvet_lamp").map(func(p): return p.position.x) == [1470.0, 1290.0, 1110.0, 830.0], "lamps: where the script has them")
	check("(0/4)" in Quests.step_text("velvet1"), "lamps: the journal counts (%s)" % Quests.step_text("velvet1"))
	await talk("odette")
	heard(["velvet1_wait"], "lamps")
	# he can stand at each of them and is offered that window, whatever else stands there
	for i in 4:
		await put(part().WINDOWS[i], 236)
		await frames(3)
		var c: Dictionary = room().find_context(nico())
		check(c.get("node") == window(i) and c.get("label") == Content.item("window_lamp").name, "lamps: ACTION at window %d (%s)" % [i + 1, c.get("label")])
	for i in [3, 0]:
		await play(func(): await Story.use_prop(room(), window(i)))
		await soon("velvet1_lamp_%d" % (i + 1), "lamps")
	check(data("velvet1", "lamps") == 9 and keys("window_lamp") == 2 and enemies().is_empty(), "lamps: two are lit, nobody minds")
	await put(1110, 250)
	Story.use_prop(room(), window(1))
	check(await until(func(): return enemies().size() == 4, 400), "lamps: at the third window four of them come")
	var ids: Array = enemies().map(func(e): return e.enemy_id)
	ids.sort()
	check(ids == ["desk_brawler", "desk_brawler", "desk_flanker", "desk_weapon"], "lamps: 2B 1F 1W (%s)" % [ids])
	check(room().exits_locked and not part()._lamps[1].lit and data("velvet1", "lamps") == 9, "lamps: that one is not lit yet")
	check(enemies().any(func(e): return e.position.x < nico().position.x) and enemies().any(func(e): return e.position.x > nico().position.x), "lamps: from both sides")
	await until(func(): return came("velvet1_fight"), 500)
	await frames(170)
	heard(["velvet1_fight"], "lamps")
	check(await win(func(): return data("velvet1", "lamps") == 11), "lamps: lit when they are down")
	await can_go("lamps")
	await soon("velvet1_lamp_2", "lamps")
	await play(func(): await Story.use_prop(room(), window(2)))
	await soon("velvet1_lamp_3", "lamps")
	check(enemies().is_empty() and data("velvet1", "lamps") == 15 and Quests.step("velvet1") == 1 and keys("window_lamp") == 0, "lamps: all four")
	check(marks("velvet_lamp").is_empty() and shows(part().Things.Lamp), "lamps: nothing waits any more")
	var cash := GameState.cash
	await talk("odette")
	heard(["velvet1_return"], "lamps")
	check(Quests.state("velvet1") == "done" and GameState.cash == cash + 80, "lamps: done and paid")
	await can_go("lamps, the end")
	await go("up_incline", "west")
	await go("up_velvet", "x:960")
	check(room().vis.life == null or room().vis.life.same_every == 0.0, "lamps: from now on they never switch together again")
	check(shows(part().Things.Lamp) or part()._painted(room(), "velvet1"), "lamps: they are still in the windows")
	await talk("odette")
	heard(["velvet2_offer"], "lamps: the next job")

## He falls at the third window, tries again, closes the game in between.
func _lamps_lost() -> void:
	jobs = {"velvet1": {"state": "active", "step": 0, "data": {"lamps": 5}}}
	await start("up_velvet", "x:700", "a4_tower", [], {"keys": KEYS + ["window_lamp", "window_lamp"]})
	check(marks("velvet_lamp").size() == 2 and part()._lamps.size() == 2, "lost: two in, two to go")
	await put(1470, 250)
	Story.use_prop(room(), window(3))
	await until(func(): return enemies().size() == 4, 400)
	await lose()
	check(room().room_id == "up_velvet" and absf(nico().position.x - 1470) < 60, "lost: he gets up at that window (%d)" % nico().position.x)
	check(data("velvet1", "lamps") == 5 and marks("velvet_lamp").size() == 2 and keys("window_lamp") == 2, "lost: it is still dark")
	await can_go("lost")
	await close_and_load()
	check(data("velvet1", "lamps") == 5 and marks("velvet_lamp").size() == 2 and keys("window_lamp") == 2, "lost: and after closing the game too")
	await put(1110, 250)
	Story.use_prop(room(), window(1))
	await until(func(): return enemies().size() == 4, 400)
	await lose(true)
	await can_go("lost, at the hub")
	check(Quests.is_active("velvet1"), "lost: the job goes on")
	await go("up_velvet", "west")
	check(nico().position.x < 80 and marks("velvet_lamp").size() == 2, "lost: he comes in where one comes in")
	await put(1110, 250)
	Story.use_prop(room(), window(1))
	check(await win(func(): return data("velvet1", "lamps") == 7), "lost: the third one now")
	await can_go("lost, won")
	await close_and_load()
	check(marks("velvet_lamp").size() == 1 and data("velvet1", "lamps") == 7, "lost: kept")
	await play(func(): await Story.use_prop(room(), window(3)))
	check(Quests.step("velvet1") == 1 and enemies().is_empty(), "lost: no second fight for the fourth")

# ================================================================ velvet2
func _letters() -> void:
	said.clear()
	jobs = {"velvet1": DONE}
	await start("int_canteen", "south", "a4_tower")
	check(npc("osei") == null, "letters: nobody there before the job")
	await go("up_velvet", "x:960")
	await talk("odette")
	heard(["velvet2_offer"], "letters")
	check(Quests.is_active("velvet2") and keys("velvet_mail") == 3 and "(0/3)" in Quests.step_text("velvet2"), "letters: three letters")
	await talk("odette")
	heard(["velvet2_wait"], "letters")
	var n := 0
	for row in [["int_rec", "lind"], ["int_canteen", "osei"], ["int_arcade", "baptiste"]]:
		await go(row[0], "south")
		var who := npc(row[1])
		check(who != null and who.talkable and who.position.distance_to(part().MAIL[row[1]].at) < 4.0, "letters: %s is in %s" % [row[1], row[0]])
		if who == null:
			continue
		check(who.display_name in ["Mr. Osei", "Mrs. Lind", "Mr. Baptiste"], "letters: by name (%s)" % who.display_name)
		check(await walk(who.position.x - 24) or await walk(who.position.x + 24), "letters: Nico gets to %s" % row[1])
		nico().position.y = who.position.y + 6.0
		await frames(3)
		check(room().find_context(nico()).get("node") == who, "letters: ACTION speaks to %s (%s)" % [row[1], room().find_context(nico()).get("label")])
		await talk(row[1])
		heard(["velvet2_" + row[1]], "letters")
		n += 1
		check(keys("velvet_mail") == 3 - n, "letters: handed over")
		check(is_instance_valid(who) and not who.talkable, "letters: %s has said it all" % row[1])
		if row[1] == "osei":
			await close_and_load()
			check(npc("osei") == null and keys("velvet_mail") == 1, "letters: closed on his way out, he is gone")
		elif row[1] == "lind":
			check(await until(func(): return npc("lind") == null, 900), "letters: she leaves by the south door")
		await can_go("letters, " + row[1])
	check(Quests.step("velvet2") == 1, "letters: all three")
	await go("up_velvet", "x:960")
	var cash := GameState.cash
	await talk("odette")
	heard(["velvet2_return"], "letters")
	check(Quests.state("velvet2") == "done" and GameState.cash == cash + 90, "letters: done and paid")
	check(not Quests.available("velvet3") and part()._van == null, "letters: the van has to wait for an evening")
	await talk("odette")
	heard(["odette_a4_2"], "letters")
	await go("int_rec", "south")
	check(npc("lind") == null, "letters: gone for good")

# ================================================================ velvet3
const BEFORE_VAN := {"velvet1": {"state": "done", "step": 1, "data": {"lamps": 15}}, "velvet2": {"state": "done", "step": 1, "data": {"mail": 7}}}

func _van() -> void:
	said.clear()
	jobs = BEFORE_VAN
	await start("up_velvet", "x:940", "a4_fair")
	check(part()._van != null and npc("osei") and npc("lind") and npc("baptiste") and marks("velvet_van").is_empty(), "van: it stands there, and all three of them")
	check(room()._blocked_box(1200, 240, 6.0, null) and not room()._blocked_box(1200, 262, 6.0, null), "van: nobody disappears behind it")
	room().talk_to(npc("odette"))
	check(await until(func(): return enemies().size() > 0, 1500), "van: they come")
	heard(["velvet3_offer"], "van")
	check(Quests.is_active("velvet3") and room().exits_locked, "van: the job runs")
	check(w.hud.timer_label.text.begins_with(words_of("hud velvet3_meter")[0]), "van: the meter (%s)" % w.hud.timer_label.text)
	# the first of them goes to see about the van: nobody carries until Nico has seen to him
	check(await until(func(): return part()._van.held, 1500), "van: somebody is at the van")
	await frames(4)
	var in_now := data("velvet3", "in")
	var there: Vector2 = npc("lind").position
	await frames(60)
	check(part()._van.held and data("velvet3", "in") == in_now and npc("lind").position == there, "van: and everything stops (%d)" % in_now)
	kill_all()
	await until(func(): return not part()._van.held, 600)
	await frames(60)
	check(data("velvet3", "in") > in_now and npc("lind").position != there, "van: it goes on (%d)" % data("velvet3", "in"))
	check(await win(func(): return data("velvet3", "in") >= 400, 6000), "van: a third is in")
	check(came("velvet3_30") and not came("velvet3_60"), "van: Mrs. Lind has the heavy end")
	check(await win(func(): return Quests.step("velvet3") == 1, 9000), "van: everything is in")
	heard(["velvet3_start", "velvet3_30", "velvet3_60", "velvet3_90"], "van")
	await can_go("van")
	check(part()._van == null and not room()._blocked_box(1200, 240, 6.0, null) and w.hud.timer_label.text == "", "van: gone")
	check(npc("osei") != null and npc("lind") != null and npc("baptiste") != null and not npc("osei").talkable, "van: three neighbours")
	var cash := GameState.cash
	await talk("odette")
	heard(["velvet3_return_1", "velvet3_return_2"], "van")
	check(Quests.state("velvet3") == "done" and GameState.cash == cash + 150, "van: done and paid")
	check(not Audio._music_a.stream_paused and not Audio._music_b.stream_paused, "van: the music goes on")
	await can_go("van, the end")
	check(part()._heap == null and not GameState.has_flag("a4_brass_up"), "van: the brass is still where it was")
	await talk("odette")
	heard(["odette_velvet3"], "van")
	await go("up_incline", "west")
	await go("up_velvet", "x:940")
	check(part()._heap != null and npc("osei") != null and GameState.has_flag("a4_brass_up"), "van: next time it is a heap")

func _van_lost() -> void:
	said.clear()
	jobs = BEFORE_VAN
	await start("up_velvet", "x:940", "a4_fair")
	room().talk_to(npc("odette"))
	check(await win(func(): return data("velvet3", "in") >= 350, 6000), "van_lost: a third is in")
	await until(func(): return enemies().size() > 0, 600)
	await lose()
	var kept := data("velvet3", "in")
	check(kept >= 350 and part()._van != null and marks("velvet_van").size() == 1, "van_lost: what is in stays in (%d)" % kept)
	check(absf(nico().position.x - 1000) < 60 and w.hud.timer_label.text == "", "van_lost: he gets up near by (%d)" % nico().position.x)
	check("%" in Quests.step_text("velvet3"), "van_lost: the journal knows (%s)" % Quests.step_text("velvet3"))
	await can_go("van_lost")
	await put(1112, 250)
	check(room().find_context(nico()).get("label") == "Moving Day", "van_lost: he can go on at the van (%s)" % room().find_context(nico()).get("label"))
	said.clear()
	Story.use_prop(room(), marks("velvet_van")[0])
	check(await win(func(): return data("velvet3", "in") >= 640, 6000), "van_lost: on from there")
	check(not came("velvet3_30") and came("velvet3_60"), "van_lost: nothing is said twice")
	SaveService.save_game()
	await close_and_load()
	check(data("velvet3", "in") >= 600 and part()._van != null, "van_lost: closed in the middle (%d)" % data("velvet3", "in"))
	said.clear()
	room().talk_to(npc("odette"))
	await until(func(): return enemies().size() > 0, 1500)
	heard(["velvet3_wait"], "van_lost")
	await lose(true)
	await can_go("van_lost, at the hub")
	await go("up_velvet", "west")
	Story.use_prop(room(), marks("velvet_van")[0])
	check(await win(func(): return Quests.step("velvet3") == 1, 6000), "van_lost: done at last")
	await can_go("van_lost, the end")
	await close_and_load()
	check(part()._van == null and Quests.step("velvet3") == 1 and npc("osei") != null, "van_lost: they live there")

# ================================================================ velvet4
func _brass_jobs() -> Dictionary:
	var j := BEFORE_VAN.duplicate(true)
	j["velvet3"] = {"state": "done", "step": 1, "data": {"in": 1000}}
	return j

func _brass() -> void:
	for i in 3:
		said.clear()
		jobs = _brass_jobs()
		await start("up_velvet", "x:960", "a4_fair", [], {"cash": 50})
		answer = i
		check(part()._heap != null and marks("line").is_empty(), "brass %d: a heap, and no line any more" % i)
		await talk("odette")
		heard(["velvet4_offer", part().ANSWERS[i], "velvet4_done"], "brass %d" % i)
		check(range(3).all(func(k): return k == i or not came(part().ANSWERS[k])), "brass %d: only that one" % i)
		check(Quests.state("velvet4") == "done" and data("velvet4", "pick") == i + 1, "brass %d: done" % i)
		check(GameState.cash == (350 if i == 0 else 50), "brass %d: the money ($%d)" % [i, GameState.cash])
		check("nana_cardigan" in GameState.gear, "brass %d: the cardigan" % i)
		await can_go("brass %d" % i)
		for visit in 2:
			check(part()._heap == null and shows(part().Things.Numbers) == (i == 1) and shows(part().Things.Hopscotch) == (i == 2), "brass %d: the street shows it (%d)" % [i, visit])
			await go("up_incline", "west")
			await go("up_velvet", "x:960")
		await talk("odette")
		heard(["odette_velvet4"], "brass %d" % i)

## The game is closed while she waits for his answer, and once more after it.
func _brass_shut() -> void:
	said.clear()
	jobs = _brass_jobs()
	await start("up_velvet", "x:960", "a4_fair", [], {"cash": 50})
	auto_dialogue = false
	room().talk_to(npc("odette"))
	await until(func(): return w.dialogue.active, 200)
	for i in 400:
		if w.dialogue.choosing:
			break
		await tap("ui_accept", 1)
	check(w.dialogue.choosing and Quests.is_active("velvet4"), "shut: she has asked")
	auto_dialogue = true
	await close_and_load()
	check(Quests.is_active("velvet4") and data("velvet4", "pick") == 0 and part()._heap != null, "shut: it is still a heap")
	answer = 2
	auto_dialogue = false
	room().talk_to(npc("odette"))
	await until(func(): return w.dialogue.active, 200)
	for i in 400:
		if w.dialogue.choosing:
			break
		await tap("ui_accept", 1)
	await frames(3)
	heard(["velvet4_wait"], "shut")
	w.dialogue._choose(2)
	await until(func(): return data("velvet4", "pick") == 3, 100)
	await frames(2)
	auto_dialogue = true
	await close_and_load()
	check(data("velvet4", "pick") == 3 and part()._heap == null and shows(part().Things.Hopscotch) and Quests.is_active("velvet4"), "shut: he has said it, she has not thanked him yet")
	await talk("odette")
	heard(["velvet4_hopscotch", "velvet4_done"], "shut")
	check(Quests.state("velvet4") == "done", "shut: done")

# ================================================================ the trolley
func _t() -> NPC:
	return part()._trolley if part()._trolley != null and is_instance_valid(part()._trolley) else null

## Nico keeps beside it and sees to whoever comes: half a second after they are in the picture, so that they can say what they have to say.
func beside_it(cond: Callable, max_frames: int = 6000) -> bool:
	var seen := 0
	for i in max_frames:
		if cond.call():
			return true
		seen = seen + 1 if enemies().any(func(e): return room().on_screen(e, -30.0)) else 0
		if seen >= 30:
			kill_all()
			seen = 0
		if _t() and nico() and not room().cutscene and absf(nico().position.x - _t().at.x) > 40.0:
			nico().position = room().clamp_ground(Vector2(_t().at.x - 26.0, _t().at.y + 16.0))
		await frames(1)
	return cond.call()

func _trolley() -> void:
	said.clear()
	answer = 3                     # Mags's menu: leave
	await start("int_kitchen", "south", "a4_tower", ["a4_cake_done", "a4_lobby_clear"])
	await talk("mags")
	heard(["trolley_offer"], "trolley")
	check(Quests.is_active("trolley"), "trolley: the job runs")
	await talk("mags")
	heard(["trolley_wait"], "trolley")
	await go("up_plaza", "door:deliveries")
	var t := _t()
	check(t != null and t.at.distance_to(Vector2(1270, 262)) < 12.0, "trolley: it stands outside DELIVERIES")
	if t == null:
		return
	await put(900)
	var x: float = t.at.x
	await frames(90)
	check(t.at.x == x or t.at.x - x < 3.0, "trolley: it does not roll without him")
	await put(1250, 290)
	await frames(60)
	check(t.at.x > x + 15.0, "trolley: with him it does (%d)" % t.at.x)
	await put(1330, 300)
	check(await until(func(): return enemies().size() == 3, 2000), "trolley: three on the Plaza")
	check(room().exits_locked, "trolley: until they are down")
	check(await beside_it(func(): return data("trolley", "at") == 1), "trolley: through the tower doors")
	heard(["trolley_start", "trolley_plaza"], "trolley")
	check(await until(func(): return _t() == null, 200), "trolley: it is inside")
	await can_go("trolley, at the doors")
	await put(1880, 284)
	await walk(1935)
	check(await until(func(): return room().room_id == "up_lobby" and not SceneFlow.is_black(), 900), "trolley: he walks after it")
	await frames(10)
	t = _t()
	check(t != null and t.at.x < 110 and shows(part().Things.Table), "trolley: it stands inside the doors, the table by the lifts")
	check(room().npcs.filter(func(n): return n.npc_id == "cleaner").size() == 12, "trolley: twelve cleaners")
	var cash := GameState.cash
	check(await beside_it(func(): return Quests.state("trolley") == "done", 9000), "trolley: the cleaners eat")
	heard(["trolley_half", "trolley_lobby", "trolley_done"], "trolley")
	check(GameState.cash >= cash + 80 and GameState.bag.count("staff_soup") == 2, "trolley: paid, and two soups (%s)" % [GameState.bag])
	await can_go("trolley, the end")
	check(room().npcs.filter(func(n): return n.npc_id == "cleaner" and absf(n.position.x - 1100) < 100).size() == 12 and npc("porter") != null, "trolley: all at the table")
	await go("up_plaza", "east")
	await go("up_lobby", "west")
	check(_t() == null and npc("cleaner") == null, "trolley: over")
	answer = 2
	await go("int_kitchen", "south")
	await talk("mags")
	heard(["mags_trolley"], "trolley")

## The Front Desk gets at it; it goes over; there is always another pot.
func _tipped() -> void:
	said.clear()
	jobs = {"trolley": {"state": "active", "step": 0, "data": {}}}
	await start("up_plaza", "x:1200", "a4_tower", ["a4_cake_done", "a4_lobby_clear"])
	await put(1330, 300)
	await until(func(): return enemies().size() == 3, 2500)
	await put(1290, 320)
	check(await until(func(): return _t() != null and _t().tip > 0.0, 3000), "tipped: they do hit it")
	check(nico().hp > 0 and not _t().over and room().find_context(nico()).get("node") != _t(), "tipped: it is no neighbour to talk to")
	check(await until(func(): return came("trolley_tip"), 9000), "tipped: over it goes, and Mags has heard it")
	check(await until(func(): return _t() != null and not _t().over and not SceneFlow.is_black(), 900), "tipped: another pot")
	check(room().room_id == "up_plaza" and _t().at.x < 1290 and _t().tip == 0.0 and data("trolley", "pots") == 1 and enemies().is_empty(), "tipped: at the kitchen door")
	check(absf(nico().position.x - 1240) < 40, "tipped: and he beside it (%d)" % nico().position.x)
	check(_t().blow < 0.2 and _t().blow > 0.1, "tipped: a little steadier (%.2f)" % _t().blow)
	await can_go("tipped")
	# in the Atrium: all the way back
	await go("int_kitchen", "south")
	GameState.quests.trolley.data = {"at": 1, "x": 500, "pots": 3}
	await go("up_lobby", "west")
	check(_t() != null and absf(_t().at.x - 500) < 4.0, "tipped: where he left it")
	await put(480, 296)
	_t().tip = 0.95
	check(_t().receive_hit(nico(), {}, 5.0, 1) == "hit" and _t().over, "tipped: once more")
	check(_t().receive_hit(nico(), {}, 5.0, 1) == "miss", "tipped: it cannot fall twice")
	check(await until(func(): return room() != null and room().room_id == "up_plaza" and _t() != null and not SceneFlow.is_black(), 1500), "tipped: back across the Plaza")
	check(data("trolley", "at") == 0 and data("trolley", "pots") == 4, "tipped: from the start")
	await can_go("tipped again")

## He goes away, falls, and closes the game on the way.
func _trolley_left() -> void:
	jobs = {"trolley": {"state": "active", "step": 0, "data": {}}}
	await start("up_plaza", "x:1240", "epilogue")
	check(room().waves_done.has("pp1"), "left: no patrol while the soup is on its way")
	await until(func(): return enemies().size() == 3, 2500)
	await lose()
	check(room().room_id == "up_plaza" and _t() != null and data("trolley", "x") <= 1352 and absf(nico().position.x - _t().at.x) < 70, "left: he gets up beside it (%d, %d)" % [nico().position.x, _t().at.x if _t() else -1.0])
	check(await beside_it(func(): return data("trolley", "x") > 1420 and enemies().is_empty()), "left: on")
	var x: float = _t().at.x
	await go("int_kitchen", "south")
	await go("up_plaza", "door:deliveries")
	check(absf(_t().at.x - x) < 30.0 and enemies().is_empty(), "left: it has waited (%d, %d)" % [x, _t().at.x])
	check(await beside_it(func(): return data("trolley", "at") == 1), "left: at the doors")
	await until(func(): return _t() == null, 200)
	await go("up_lobby", "west")
	check(await beside_it(func(): return data("trolley", "x") > 420 and enemies().is_empty()), "left: through the hall")
	SaveService.save_game()
	await close_and_load()
	check(room().room_id == "up_lobby" and _t() != null and _t().at.x > 400, "left: the game was closed (%d)" % (_t().at.x if _t() else -1.0))
	await go("up_plaza", "east")
	check(_t() == null, "left: it stays in the Atrium")
	await go("up_lobby", "west")
	check(await beside_it(func(): return Quests.state("trolley") == "done", 9000), "left: served")
	await can_go("left")

# ================================================================ the hours without jobs, the easy way, once more
func _quiet() -> void:
	for st in ["a4_tell", "a4_date", "a4_sunrise"]:
		jobs = {"velvet1": {"state": "active", "step": 0, "data": {"lamps": 3}}, "trolley": {"state": "active", "step": 0, "data": {}}}
		await start("up_velvet", "x:960", st)
		said.clear()
		check(marks("velvet_lamp").is_empty() and part()._lamps.size() == 2, "%s: no window waits, the two lamps burn" % st)
		if npc("odette"):
			await talk("odette")
			check(not came("velvet1_wait") and Quests.is_active("velvet1"), "%s: she speaks of other things (%s)" % [st, said.slice(0, 1)])
		await go("up_plaza", "west")
		check(_t() == null, "%s: no soup tonight" % st)
		if st != "a4_date":
			jobs = BEFORE_VAN
			await start("up_velvet", "x:960", st)
			check(part()._van == null and npc("osei") == null, "%s: no van" % st)
	await start("up_velvet", "x:960", "a4_uptown", ["a4_nana_met"])
	await talk("odette")
	check(Quests.is_active("velvet1"), "quiet: on the second evening the first job is there as soon as they have met")

func _easy() -> void:
	jobs = {"trolley": {"state": "active", "step": 0, "data": {}}}
	await start("up_plaza", "x:1200", "a4_fair", [], {"relaxed": true})
	check(is_equal_approx(_t().blow, 0.13), "easy: the trolley stands firmer (%.2f)" % _t().blow)
	jobs = BEFORE_VAN
	await start("up_velvet", "x:940", "a4_fair", [], {"relaxed": true})
	room().talk_to(npc("odette"))
	var most := [0]
	await until(func():
		most[0] = maxi(most[0], enemies().size())
		return most[0] >= 4 or data("velvet3", "in") > 300, 3000)
	check(most[0] == 3, "easy: three at a time (%d)" % most[0])
	check(await win(func(): return Quests.step("velvet3") == 1, 6000), "easy: moved in")

## New Game+: the cardigan is in the wardrobe already, everything else is new.
func _again() -> void:
	jobs = _brass_jobs()
	await start("up_velvet", "x:960", "a4_fair", [], {"ng": 1})
	GameState.give_gear("nana_cardigan")
	answer = 1
	await talk("odette")
	check(Quests.state("velvet4") == "done" and GameState.gear.count("nana_cardigan") == 1, "again: one cardigan is enough")
	jobs = {"velvet1": {"state": "active", "step": 0, "data": {"lamps": 3}}}
	await start("up_velvet", "x:1200", "epilogue", [], {"ng": 1, "level": 30})
	check(room().waves_done.is_empty() or enemies().is_empty(), "again: the patrols come later")
	await win(func(): return enemies().is_empty() and not room().combat_active(), 1200)
	await put(1290, 250)
	Story.use_prop(room(), window(2))
	check(await win(func(): return data("velvet1", "lamps") == 7), "again: the third lamp")

## The windows that switch together leave the common beat one by one (room_life.gd).
func _windows() -> void:
	await start("up_velvet", "west", "a4_tower")
	var life = room().vis.life
	check(life != null and life.windows.size() >= 6, "windows: this street has some")
	if life == null or life.windows.size() < 6:
		return
	for W in life.windows:
		W.kind = "same"
	life.start_same(8.0)
	await frames(10)
	var together := func() -> int: return life.windows.filter(func(W): return W.kind == "same").size()
	var all: int = life.windows.size()
	check(together.call() == all, "windows: all of them in one second")
	var at: float = life.windows[3].root.position.x + life.windows[3].w * 0.5
	life.stray(1, at)
	check(together.call() == all - 1 and life.windows[3].kind == "home", "windows: the one with the lamp goes its own way")
	life.stray(3, at)
	check(together.call() == all - 4, "windows: three more")
	life.start_same(0.0)
	await frames(30)
	check(together.call() == 0 and life.same_every == 0.0, "windows: then all")

# ================================================================ the Cold Cases, before the act's end and after it
const AFTER := ["case1_offer", "case4_offer", "case4_arrest", "case4_tess", "case4_money"]

func to_fell() -> bool:
	await quiet_moment()
	act("move_right", true)
	var there := await win(func(): return npc("fell") != null, 1500)
	act("move_right", false)
	return there

## Fell is a boss: he goes down last, and then he talks.
func beat_fell(cond: Callable) -> bool:
	for i in 9000:
		if cond.call():
			return true
		if i % 20 == 0:
			kill_all()
			for e in enemies():
				if e is Boss and e.hp > 0 and enemies().size() == 1:
					e.hp = 0
					e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
		await frames(1)
	return cond.call()

func _cases(stage: String, after: bool, end: int) -> void:
	var what := "cases (%s, %d)" % [stage, end]
	said.clear()
	await start("int_diner", "south", stage, ["game_complete"] if after else [], {"level": 26})
	var told := func(id: String) -> void:
		var id2: String = id + "_after" if after and id in AFTER else id
		heard([id2], what)
		if id in AFTER:
			var other: Array = words_of(id if after else id + "_after").filter(func(t): return not t in words_of(id2))
			check(other.all(func(t): return not t in said), "%s: %s, and nothing of the other version" % [what, id])
	check(npc("price") != null and Quests.available("case1"), "%s: she sits at Dot's" % what)
	await talk("price")
	told.call("case1_offer")
	for row in [["int_noodle", "fong"], ["int_books", "hollis"], ["cm_canalwalk", "sal"]]:
		await go(row[0], "south" if row[0] != "cm_canalwalk" else "x:500")
		check(npc(row[1]) != null, "%s: %s is there" % [what, row[1]])
		if npc(row[1]):
			await talk(row[1])
			told.call("case1_" + row[1])
	check(Quests.step("case1") == 1, "%s: three witnesses" % what)
	await go("int_diner", "south")
	await talk("price")
	told.call("case1_return")
	GameState.quests["case2"] = DONE.duplicate(true)
	GameState.quests["case3"] = {"state": "active", "step": 1, "data": {}}
	GameState.give_key("chop_logbook")
	await talk("price")
	told.call("case3_return")
	await talk("price")
	told.call("case4_offer")
	check(Quests.is_active("case4"), "%s: the last case" % what)
	await go("fr_dockgate", "west")
	answer = end
	check(await to_fell(), "%s: Fell is there" % what)
	var flags := ["fell_arrested", "fell_exposed", "fell_paid"]
	var cash := GameState.cash
	check(await beat_fell(func(): return GameState.has_flag(flags[end])), "%s: decided" % what)
	await can_go(what)
	told.call(["case4_arrest", "case4_tess", "case4_money"][end])
	heard(["case4_arrive", "case4_fell", "case4_beaten"], what)
	check(Quests.state("case4") == "done" and ("price_coat" in GameState.gear) == (end < 2) and GameState.cash >= cash + (600 if end == 2 else 0), "%s: done" % what)

func _cases_before() -> void:
	await _cases("a4_fair", false, 0)

func _cases_after() -> void:
	await _cases("epilogue", true, 0)

func _cases_ends() -> void:
	for after in [false, true]:
		for end in [1, 2]:
			said.clear()
			jobs = {"case1": DONE, "case2": DONE, "case3": DONE, "case4": {"state": "active", "step": 0, "data": {}}}
			await start("fr_dockgate", "west", "epilogue" if after else "a4_tower", ["game_complete"] if after else [], {"level": 26})
			answer = end
			await to_fell()
			var id: String = ["", "case4_tess", "case4_money"][end]
			check(await beat_fell(func(): return Quests.state("case4") == "done"), "cases_ends: %s, %s" % [id, after])
			await quiet_moment()
			heard([id + ("_after" if after else "")], "cases_ends")

## The journal: what to do next and what it pays, for every job of the act and at every step.
func _journal() -> void:
	await start("up_velvet", "x:960", "a4_fair")
	for q in ["harold1", "harold2", "harold3", "harold4", "velvet1", "velvet2", "velvet3", "velvet4", "trolley", "tuesday"]:
		GameState.quests[q] = {"state": "active", "step": 0, "data": {}}
		for step in Content.quests[q].get("steps", []).size():
			GameState.quests[q].step = step
			check(Quests.step_text(q).length() > 8, "journal: %s, step %d (%s)" % [q, step, Quests.step_text(q)])
		check(Quests.reward_text(q) != "", "journal: %s pays (%s)" % [q, Quests.reward_text(q)])
	check("$80" in Quests.reward_text("trolley") and "2" in Quests.reward_text("trolley"), "journal: the two soups (%s)" % Quests.reward_text("trolley"))
	check(Quests.reward_text("velvet4").contains(str(Content.item("nana_cardigan").name)), "journal: the cardigan (%s)" % Quests.reward_text("velvet4"))
	w.push_menu(JournalMenu.new())
	await frames(20)
	check(not w.menus.is_empty() and w.menus[-1] is JournalMenu, "journal: it opens with all of them")

# ================================================================ words for everybody, at every stage
## Every state of the act a player can be in: stage by stage, with the flags of that stage one after the other.
func states() -> Array:
	var out: Array = []
	var have: Array = ACT3.duplicate()
	for st in STAGES:
		for n in STAGES[st].size() + 1:
			var flags: Array = have + STAGES[st].slice(0, n)
			out.append([st if st != "epilogue" or "act4_done" in flags else "a4_sunrise", flags])      # the stage changes with the last card
		have += STAGES[st]
	return out

func set_state(row: Array, quests: Dictionary) -> void:
	GameState.reset_new_game()
	for f in row[1]:
		GameState.set_flag(f)
		if str(f).begins_with("boss_"):
			GameState.bosses[str(f).substr(5)] = true
	GameState.stage = row[0]
	GameState.quests = quests.duplicate(true)

func act4_rooms() -> Array:
	return Content.rooms.keys().filter(func(id): return str(id).begins_with("bw_") or str(id).begins_with("up_") or id in ["int_taffy", "int_kitchen"])

## Things: each has a function, a line that holds, or a conversation.
func _things() -> void:
	var mute := {}
	var known := {}
	for row in states():
		set_state(row, {})
		check(not Act4.parts.is_empty() and not After.parts.is_empty(), "things: the scenes of %s are made" % row[0])      # (PartsHost: late, for whoever asks)
		for rid in act4_rooms():
			for p in Content.rooms[rid].get("props", []):
				if not p.has("talk") or not GameState.check(str(p.get("requires", ""))) or (p.has("hide_if") and GameState.check(str(p.hide_if))):
					continue
				var id := GameState.pick(p.talk, "")
				if id == "":
					continue
				known[id] = true
				if Story.prop_uses.has(id):
					continue
				var line := ""
				for l in Content.looks.get(id, []):
					if GameState.check(str(l[0])):
						line = str(l[1])
						break
				if line == "" and not Content.dialogue.has(id):
					mute["%s / %s" % [rid, id]] = "%s with %s" % [row[0], row[1][-1]]
	check(known.size() > 20, "things: %d of them looked at" % known.size())
	for k in mute:
		check(false, "things: %s says nothing (%s)" % [k, mute[k]])
	for id in Content.looks:
		for l in Content.looks[id]:
			check(l.size() == 2 and str(l[1]) != "" and (" " in str(l[1]) or Content.dialogue.has(str(l[1]))), "things: %s, '%s'" % [id, str(l[1]).left(30)])

## People: each has a line of the table that holds and exists, a function of his own, or a shop.
func _people() -> void:
	var mute := {}
	var lines := {}
	for row in states():
		for quests in [{}, {"harold1": DONE, "harold2": DONE, "harold3": DONE, "velvet1": DONE, "velvet2": DONE, "velvet3": DONE}, {"harold1": DONE, "harold2": DONE, "harold3": DONE, "harold4": DONE,
				"velvet1": DONE, "velvet2": DONE, "velvet3": DONE, "velvet4": DONE, "trolley": DONE, "tuesday": DONE}]:
			set_state(row, quests)
			for rid in Content.encounters:
				for n in Content.encounters[rid].get("npcs", []):
					if n.get("talk", true) == false or not GameState.check(str(n.get("requires", ""))) or (n.has("hide_if") and GameState.check(str(n.hide_if))):
						continue
					if not (rid in act4_rooms() or n.get("a4", false)):
						continue
					var id := str(n.id)
					var line := ""
					for l in Content.npc_talk.get(id, []):
						if GameState.check(str(l.get("if", ""))):
							line = str(l.say)
							break
					if line != "":
						if not Content.dialogue.has(line):
							check(false, "people: %s, no conversation %s" % [id, line])
						if not lines.has("%s %s" % [id, line]):
							lines["%s %s" % [id, line]] = "%s, %s" % [row[0], row[1][-1]]
					elif not mute.has("%s / %s" % [rid, id]):
						mute["%s / %s" % [rid, id]] = "%s with %s%s" % [row[0], row[1][-1], "" if quests.is_empty() else ", %d jobs done" % quests.size()]
	if OS.get_environment("NOTES") != "":        # to read what everybody says, and from when on
		for k in lines:
			print("NOTE: %s from %s: %s" % [k, lines[k], words_of(k.get_slice(" ", 1))])
		for k in mute:
			print("NOTE: no line: %s (%s)" % [k, mute[k]])
	check(lines.size() > 20, "people: %d lines" % lines.size())
	for id in Content.npc_talk:
		for l in Content.npc_talk[id]:
			check(Content.dialogue.has(str(l.say)), "people: %s has the conversation %s" % [id, l.say])
