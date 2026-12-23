extends "res://tests/act4_base.gd"
## Act IV, evening 2, first half: Velvet Street, the ride up the hill, the plaza. See scripts/act4/velvet.gd.

const PARTS := ["two_days", "line", "line_hit", "lamps", "server", "server_hit", "nana", "nana_closed", "nana_late", "skipped", "radio", "ride", "ride_slow", "ride_lost",
	"ride_closed", "ride_ko", "model", "model_closed", "jets", "golf", "golf_past", "column", "lost_on_the_way", "strong", "relaxed", "through", "later"]
const UP := "a4_uptown"
const RIDE := ["a4_nana_met", "a4_two_days_seen", "a4_radio_1", "a4_radio_2"]
const TOP := ["a4_nana_met", "a4_two_days_seen", "a4_radio_1", "a4_radio_2", "a4_ride_done"]

func part() -> Act4Part:
	return Act4.parts["velvet"]

## Nothing is left of a scene: hands free, camera free, doors open, nobody frozen in a pose, leaning or dimmed.
func clean(what: String) -> void:
	check(not Story.busy and not room().cutscene and nico().control_enabled, "%s: his hands are free" % what)
	check(not room().exits_locked, "%s: the ways out are open" % what)
	check(room().cam_focus < 0.0 and room().cam_zoom == 0.0, "%s: the camera is free" % what)
	check(nico().scripted_anim == "" and absf(nico().rotation) < 0.001, "%s: Nico stands as always (%s)" % [what, nico().scripted_anim])

func waves(ids: Array) -> void:
	for id in ids:
		room().waves_done[id] = true
		GameState.wave_cleared(room().room_id, id)

func men(wid: String) -> Array:
	return enemies().filter(func(e): return e.wave_id == wid)

## Whoever is falling already is left to fall, or he would never touch the ground.
func kill_all() -> void:
	for e in enemies():
		if not (e is Boss) and (e.hp > 0 or e.state != "knockdown"):
			e.hp = 0
			e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

## Everything the bubbles have said since `listen`, in order.
var said: Array = []
var _heard := {}
var wide := 0.0                  # how far the plum door has been open since `listen`
func listen() -> void:
	said = []
	_heard = {}
	wide = 0.0

func ear() -> void:
	if room() == null:
		return
	for b in room().bubbles:
		if is_instance_valid(b) and not _heard.has(b.get_instance_id()):
			_heard[b.get_instance_id()] = true
			said.append(str(b._label.text).replace("\n", " "))
	if part().door != null and is_instance_valid(part().door):
		wide = maxf(wide, part().door.open)

## Waits until a mark on the ground is gone.
func over(h: LaneHazard) -> void:
	var id := h.get_instance_id()
	await until(func(): return not is_instance_id_valid(id), 600)

func hear(n: int, stop: Callable = func(): return false) -> bool:
	for i in n:
		if stop.call():
			return true
		await frames(1)
		ear()
	return stop.call()

func words(id: String) -> Array:
	return Content.bubbles.get(id, []).map(func(r): return Story.format_text(str(r[1])))

func heard(id: String) -> bool:
	return words(id).all(func(t): return t in said)

# ---------------------------------------------------------------- Kettle Street, two days later
## What is said on the air, in order, and whether the card has slid in, from now on.
func on_the_air(n: int) -> Array:
	var out: Array = []
	for i in n:
		await frames(1)
		if w.hud.card.visible and w.hud.card_name == "TWO DAYS" and not "TWO DAYS" in out:
			out.append("TWO DAYS")
		if w.hud.caption_box != null and w.hud.caption_box.modulate.a > 0.5:
			for l in w.hud.caption_box.get_children():
				if l is Label and l.text.length() > 20 and not l.text in out:
					out.append(l.text)
	return out

func aired(id: String) -> Array:
	return Content.captions.get(id, []).map(func(r): return Story.format_text(str(r[1])))

## The first evening ends with Birdie (act4_birdie_tests, _two_days). Here are the saves from before that: made anywhere on the way.
## Each gets the card once and everything Tess says once, wherever he walks in first.
func _two_days() -> void:
	await start("oq_kettle", "west", UP)
	var got := await on_the_air(900)
	check(got == ["TWO DAYS"] + aired("radio_spoon"), "two_days: from the pier to Kettle Street, the card and then her voice (%s)" % [got])
	check(nico().control_enabled and not room().exits_locked, "two_days: nothing holds him")
	w.change_room("bw_steps", "east")
	await until(func(): return room() != null and room().room_id == "bw_steps" and not SceneFlow.is_black(), 600)
	check(room().room_id == "bw_steps", "two_days: the way back to the pier is open")
	w.change_room("oq_kettle", "west")
	await until(func(): return room() != null and room().room_id == "oq_kettle" and not SceneFlow.is_black(), 600)
	got = await on_the_air(400)
	check(got.is_empty(), "two_days: nothing comes twice (%s)" % [got])
	w.change_room("up_velvet", "west")
	await until(func(): return room() != null and room().room_id == "up_velvet" and not SceneFlow.is_black(), 600)
	waves(["v1", "v2"])
	await put(430)
	got = await on_the_air(900)
	check(got == aired("radio_no6_1"), "two_days: No. 6 has only the rest of it (%s)" % [got])
	# by bus from the pier: Kettle Street is left out
	await start("up_velvet", "west", UP)
	got = await on_the_air(120)
	check(got == ["TWO DAYS"], "two_days: the card on Velvet Street (%s)" % [got])
	await frames(120)
	waves(["v1", "v2"])
	await put(430)
	got = await on_the_air(1200)
	check(got == aired("radio_spoon") + aired("radio_no6_1"), "two_days: and all of what she says (%s)" % [got])
	w.change_room("oq_kettle", "east")
	await until(func(): return room() != null and room().room_id == "oq_kettle" and not SceneFlow.is_black(), 600)
	got = await on_the_air(400)
	check(got.is_empty(), "two_days: and nothing of it on Kettle Street later (%s)" % [got])
	# another evening is none of this
	for s in ["a4_pier", "a4_tower", "a4_fair"]:
		await start("oq_kettle", "door:diner", s)
		got = await on_the_air(300)
		check(not "TWO DAYS" in got and not aired("radio_spoon")[0] in got, "two_days: not in stage %s (%s)" % [s, got])

# ---------------------------------------------------------------- Velvet Street
func _line() -> void:
	await start("up_velvet", "west", UP)
	check(has("a4_two_days_seen"), "line: the first visit has its card")
	await frames(30)
	check(w.hud.card.visible and "TWO DAYS" in str(w.hud.card_name), "line: it says TWO DAYS (%s)" % w.hud.card_name)
	check(not GameState.bus_stops.has("up_velvet"), "line: no bus stops here yet")
	var there: Array = room().npcs.filter(func(n): return n.npc_id == "desk")
	check(there.size() == 3 and there.all(func(n): return absf(n.position.x - 520.0) < 1.0), "line: three men stand at x 520")
	listen()
	await walk(384)
	await hear(4)
	check(men("v1").size() == 3 and room().find_npc("desk") == null, "line: now they are fighters (%d)" % men("v1").size())
	check(men("v1").all(func(e): return e.hold), "line: who wait")
	check(nico().control_enabled and room().exits_locked, "line: Nico has control, the street is shut")
	var spots := men("v1").map(func(e): return e.position)
	await hear(240)
	check(men("v1").size() == 3 and men("v1").map(func(e): return e.position) == spots, "line: they have not moved")
	await hear(900, func(): return heard("v1_start"))
	check(said.slice(0, 5) == words("v1_start"), "line: the five lines in order (%s)" % [said])
	await hear(66)
	var ys := men("v1").map(func(e): return absf(e.position.y - nico().position.y))
	check(ys.all(func(y): return y < 14.0), "line: they stand in one line in his lane (%s)" % [ys])
	await hear(60)
	check(men("v1").all(func(e): return not e.hold and e.seek_spot == Vector2.INF), "line: and fight")
	check(await clear_wave("v1"), "line: v1 can be won")
	clean("line")
	await start("up_velvet", "west", UP, ["a4_two_days_seen"])
	await frames(40)
	check(not w.hud.card.visible or not "TWO DAYS" in str(w.hud.card_name), "line: the card comes once")

func _line_hit() -> void:
	await start("up_velvet", "x:320", UP)
	await walk(384)
	await frames(30)
	var e: Enemy = men("v1")[1]
	e.take_damage_and_react(nico(), {"hitstun": 10}, 3.0, 1, false)
	await frames(6)
	check(men("v1").all(func(x): return not x.hold), "line_hit: whoever is hit does not wait for the end, nor do the others")
	kill_all()
	check(await clear_wave("v1"), "line_hit: over before the talk is")
	await frames(700)
	clean("line_hit")

## The stand-in picture of the street has no lamp of its own: this one is put up for the test.
func _lamps() -> void:
	await start("up_velvet", "west", UP, ["a4_two_days_seen"])
	var near := func() -> float: return room().vis.glows.reduce(func(sum, h): return sum + (float(h.energy) if absf(float(h.x) - 240.0) < 20.0 else 0.0), 0.0)
	var dim: float = near.call()
	await frames(150)
	check(near.call() > dim + 0.1, "lamps: they come on when he walks in from Kettle Street too (%.2f, then %.2f)" % [dim, near.call()])
	var g := {"spr": room().vis.new_glow(40.0), "x": 244.0, "y": 130.0, "r": 40.0, "color": Color.WHITE, "energy": 0.5, "rim": 0.5, "link": "",
		"flicker": "none", "phase": 0.0, "front": true, "off_t": 0.0}
	room().glow_front.add_child(g.spr)
	room().vis.glows.append(g)
	part()._lamps_come_on(room())
	check(float(g.energy) == 0.0, "lamps: still off when he comes in")
	await frames(130)
	check(absf(float(g.energy) - 0.5) < 0.001, "lamps: and on a moment later")

func _server() -> void:
	await start("up_velvet", "x:830", UP, ["a4_two_days_seen", "a4_radio_1"])
	waves(["v1"])
	listen()
	await walk(884)
	await hear(200, func(): return men("v2").size() == 5)
	check(men("v2").size() == 5 and room().exits_locked, "server: five of them, the street is shut")
	var s: Array = men("v2").filter(func(e): return e.named == "Process Server")
	check(s.size() == 1 and s[0].position.x < nico().position.x, "server: the man with the papers comes from the west")
	for e in men("v2"):
		if e != s[0]:
			e.hold = true
	put(700, 330)
	for i in [1, 2, 3, 4, 4]:
		var id := "v2_door_%d" % i
		var before: int = part().serves
		check(await hear(1500, func(): return part().serves > before), "server: he gets to the door (%d)" % (before + 1))
		check(s[0].position.distance_to(Vector2(1010, 232)) < 12.0, "server: and stands before it")
		var n := said.size()
		await hear(420, func(): return said.slice(n).size() >= words(id).size())
		check(said.slice(n) == words(id), "server: the door says %s (%s)" % [id, said.slice(n)])
		await hear(400, func(): return not s[0].errand.is_empty())
		check(absf(wide - 0.25) < 0.01, "server: a hand's breadth (%.2f)" % wide)
		check(part().door.open < 0.02 and absf(s[0].position.x - 950.0) < 16.0, "server: it shuts, he slides back (%d)" % s[0].position.x)
	check(heard("v2_start"), "server: he has said what he is here for")
	check(men("v2").size() == 5 and not has("a4_nana_met"), "server: none of this ends the fight")

func _server_hit() -> void:
	await start("up_velvet", "x:830", UP, ["a4_two_days_seen", "a4_radio_1"])
	waves(["v1"])
	await walk(884)
	await until(func(): return men("v2").size() == 5, 300)
	var s: Enemy = men("v2").filter(func(e): return e.named == "Process Server")[0]
	for e in men("v2"):
		if e != s:
			e.hold = true
	await until(func(): return part().serves == 1 and part().door.open > 0.2, 2000)
	s.take_damage_and_react(nico(), {"hitstun": 10}, 3.0, 1, false)
	await frames(30)
	check(part().door.open < 0.02 and s.errand.is_empty() and not s.hold, "server_hit: hit at the door, he fights and it shuts")
	await until(func(): return not s.errand.is_empty(), 700)
	check(not s.errand.is_empty(), "server_hit: left alone, he remembers his papers")
	await frames(20)
	s.take_damage_and_react(nico(), {"hitstun": 10}, 3.0, 1, false)
	await frames(2)
	check(s.errand.is_empty(), "server_hit: one blow stops him on his way")
	listen()
	s.hp = 0
	s.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	await hear(200, func(): return heard("v2_down"))
	check(heard("v2_down"), "server_hit: he has been served")
	check(await clear_wave("v2"), "server_hit: v2 can be won")
	check(await until(func(): return has("a4_nana_met"), 10), "server_hit: and leads to Odette")

func _to_nana(slow: bool = false) -> void:
	await start("up_velvet", "x:830", UP, ["a4_two_days_seen", "a4_radio_1"])
	waves(["v1"])
	auto_dialogue = not slow
	await walk(884)
	await clear_wave("v2")
	await frames(2)

func _nana() -> void:
	await _to_nana(true)
	check(has("a4_nana_met") and room().cutscene and room().exits_locked, "nana: the flag first, then the scene")
	check(GameState.bus_stops.has("up_velvet"), "nana: the bus stops here")
	listen()
	await hear(1500, func(): return w.dialogue.active or part().door.open > 0.0)
	check(heard("v2_down") and room().ticks > part().last_words, "nana: the man with the papers has said his line before her door opens")
	await until(func(): return w.dialogue.active, 1500)
	var o := npc("odette")
	check(o != null and o.position.distance_to(Vector2(1010, 236)) < 3.0 and o.facing == -1, "nana: she stands on her stoop")
	check(part().door.open > 0.9, "nana: the plum door is open all the way")
	check(nico().position.distance_to(Vector2(957, 267)) < 4.0 and nico().facing == 1, "nana: his shoe is off the brass (%s)" % nico().position)
	check(absf(room().cam_focus - 1000.0) < 1.0, "nana: the camera is on them")
	auto_dialogue = true
	check(await quiet_moment(), "nana: it ends")
	clean("nana")
	check(room().vis.life == null or room().vis.life.same_every > 0.0, "nana: the white windows have their beat")
	await frames(300)
	check(o.scripted_anim == "" and npc("odette") == o and o.talkable, "nana: she stays, as a neighbour (%s)" % o.scripted_anim)
	await put(990, 250)
	check(await talk("odette"), "nana: and can be spoken to")
	check(await quiet_moment(), "nana: also afterwards")

func _nana_closed() -> void:
	await _to_nana(true)
	await until(func(): return w.dialogue.active, 1500)
	await close_and_load()
	auto_dialogue = true
	await quiet_moment()
	check(room().room_id == "up_velvet" and has("a4_nana_met") and npc("odette") != null, "nana_closed: closed in the middle, she is there")
	clean("nana_closed")
	check(room().waves_done.has("v2") and GameState.bus_stops.has("up_velvet"), "nana_closed: nothing has to be done again")
	await walk(1740)
	act("move_right", true)
	await until(func(): return room() != null and room().room_id == "up_incline", 600)
	act("move_right", false)
	check(room().room_id == "up_incline", "nana_closed: the way to the hill is open")

func _nana_late() -> void:
	await _to_nana(true)
	auto_dialogue = true
	await start("up_velvet", "x:830", UP, ["a4_two_days_seen", "a4_radio_1"])
	waves(["v1"])
	await walk(884)
	await until(func(): return men("v2").size() == 5, 300)
	# he and the last of them go down in the same moment
	god = false
	nico().hp = 0
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	for i in 40:
		kill_all()
		await frames(2)
	check(room().waves_done.has("v2") and not has("a4_nana_met") and not room().cutscene, "nana_late: no scene over his body")
	await lose()
	await frames(20)
	check(room().room_id == "up_velvet" and absf(nico().position.x - 700.0) < 30.0, "nana_late: he gets up on his side of her door")
	check(not room().active_waves.has("v2"), "nana_late: nobody has to be beaten twice")
	await walk(860)
	check(await until(func(): return has("a4_nana_met"), 200), "nana_late: now she comes out")
	check(await quiet_moment(), "nana_late: and it ends")
	clean("nana_late")

## SKIP in the first box of a conversation, or the whole scene watched without a word.
func _skipped() -> void:
	for id in ["nana", "model"]:
		if id == "nana":
			await _to_nana(true)
		else:
			await start("up_plaza", "west", UP, TOP)
			auto_dialogue = false
			await walk(404)
		for i in 2:
			check(await until(func(): return w.dialogue.active, 1500), "skipped: %s, box %d" % [id, i])
			await frames(2)
			w.dialogue._end()
			await frames(2)
		check(await quiet_moment(), "skipped: %s ends" % id)
		clean("skipped %s" % id)
	auto_dialogue = true

func _radio() -> void:
	await start("up_velvet", "x:380", UP, ["a4_two_days_seen"])
	waves(["v1", "v2"])
	GameState.set_flag("a4_nana_met")
	check(not has("a4_radio_1"), "radio: not before he passes")
	await walk(440)
	await frames(10)
	check(has("a4_radio_1") and w.hud.caption_box != null, "radio: No. 6 is on")
	var box: Control = w.hud.caption_box
	await frames(20)
	var near: float = box.get_child(0).modulate.a
	await put(800)
	check(box.get_child_count() > 0 and box.get_child(0).modulate.a < near, "radio: fainter from further away")
	await frames(900)
	await put(1236)
	await walk(1250)
	listen()
	await hear(600, func(): return heard("radio_no6_out"))
	check(has("a4_radio_2") and heard("radio_no6_out"), "radio: just what?")
	clean("radio")
	# whoever runs on up the hill leaves her voice in the window, and hears those words another time
	await start("up_velvet", "x:1200", UP, RIDE + ["-a4_radio_2"])
	waves(["v1", "v2"])
	await walk(1245)
	await frames(30)
	box = w.hud.caption_box
	check(box != null and box.get_child_count() > 0, "radio: on the air again")
	await put(1745)
	act("move_right", true)
	await until(func(): return room() != null and room().room_id == "up_incline", 600)
	act("move_right", false)
	check(box.get_child_count() == 0 and not has("a4_radio_2"), "radio: not on the hill")

# ---------------------------------------------------------------- the ride
## Fells everybody until the car has arrived. Returns the ticks it took.
func to_the_top(limit: int = 9000, from: int = 0) -> int:
	for i in limit:
		if has("a4_ride_done") or room() == null:
			return i
		if i > from and i % 40 == 0:
			kill_all()
		await frames(1)
		ear()
	return limit

func _ride() -> void:
	await start("up_incline", "west", UP, RIDE)
	listen()
	check(not room().exits_locked, "ride: until then he may turn round")
	await walk(116)
	await hear(20)
	check(room().exits_locked and nico().control_enabled, "ride: the gates are shut, his hands are free")
	await hear(500, func(): return men("i1").size() == 4)
	check(men("i1").size() == 4 and men("i1").all(func(e): return e.position.x > 500.0), "ride: four step on over the rail")
	await hear(700, func(): return heard("ride_start"))
	check(heard("ride_start"), "ride: a parcel")
	check(await clear_wave("i1", 1500), "ride: i1 can be won")
	await hear(400, func(): return part().trays >= 5)
	check(part().trays == 5, "ride: five rings (%d)" % part().trays)
	check(heard("ride_other_car") or await hear(300, func(): return heard("ride_other_car")), "ride: car two (%s)" % [said])
	await hear(500, func(): return men("i2").size() == 3)
	check(men("i2").size() == 3 and not has("a4_ride_done"), "ride: three change cars")
	await hear(400, func(): return room().find_npc("car_waiter") == null)
	check(room().find_npc("car_waiter") == null and room().lane_hazards.is_empty(), "ride: car two is gone")
	await clear_wave("i2")
	await hear(3)
	check(has("a4_ride_done"), "ride: arrived")
	await hear(240)
	check(heard("ride_end"), "ride: do watch your step")
	clean("ride")
	check(room().find_npc("garden_dog") == null, "ride: no dog on board")
	await walk(930)
	act("move_right", true)
	await until(func(): return room() != null and room().room_id == "up_plaza", 600)
	act("move_right", false)
	check(room().room_id == "up_plaza", "ride: the plaza")
	await start("up_incline", "east", UP, TOP)
	await walk(100)
	check(not room().exits_locked and men("i1").is_empty(), "ride: the way back is a quiet one")

func _ride_slow() -> void:
	await start("up_incline", "west", UP, RIDE)
	listen()
	await walk(116)
	await until(func(): return men("i1").size() == 4, 600)
	for e in men("i1"):
		e.hold = true
	await hear(1100, func(): return heard("ride_dog"))
	check(heard("ride_dog"), "ride_slow: evening, dog")
	check(await hear(1700, func(): return room().active_waves.has("i2")), "ride_slow: after 35 seconds car two comes anyway")
	check(room().active_waves.has("i1"), "ride_slow: with the first four still there")
	check(await hear(600, func(): return heard("ride_other_car")), "ride_slow: they say so")
	await to_the_top(3000)
	await frames(200)
	check(has("a4_ride_done"), "ride_slow: it arrives")
	clean("ride_slow")

func _ride_lost() -> void:
	await start("up_incline", "west", UP, RIDE)
	await walk(300)
	await until(func(): return men("i1").size() >= 3, 600)
	await lose()
	check(room().room_id == "up_incline" and nico().position.x < 60.0 and not room().exits_locked, "ride_lost: back at the lower gate")
	await frames(60)
	await walk(116)
	check(await until(func(): return men("i1").size() >= 3, 700), "ride_lost: it begins again")
	await clear_wave("i1")
	await until(func(): return men("i2").size() >= 1, 900)
	await lose()                                      # and once more, under the other car
	check(nico().position.x < 60.0 and room().find_npc("car_waiter") == null, "ride_lost: and again")
	await walk(116)
	await until(func(): return men("i1").size() >= 3, 700)
	await to_the_top()
	await frames(200)
	check(has("a4_ride_done"), "ride_lost: the third time he arrives")
	clean("ride_lost")

func _ride_closed() -> void:
	await start("up_incline", "west", UP, RIDE)
	await walk(300)
	await until(func(): return men("i1").size() >= 3, 600)
	await clear_wave("i1")
	await close_and_load()
	await quiet_moment()
	check(room().room_id == "up_incline" and not has("a4_ride_done"), "ride_closed: still at the bottom of the hill")
	await walk(116)
	check(await until(func(): return men("i1").size() >= 3, 700), "ride_closed: the ride begins again")
	await to_the_top()
	await frames(200)
	check(has("a4_ride_done"), "ride_closed: and arrives")

## A tray fells the last of them while he lies there himself: no arrival over his body.
func _ride_ko() -> void:
	await start("up_incline", "west", UP, RIDE)
	await walk(300)
	await clear_wave("i1")
	await until(func(): return men("i2").size() >= 3, 900)
	god = false
	nico().hp = 0
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	for i in 40:
		kill_all()
		await frames(2)
	await frames(60)
	check(not has("a4_ride_done"), "ride_ko: not arrived")
	await lose()
	await frames(60)
	await walk(116)
	check(await until(func(): return men("i1").size() >= 3, 700), "ride_ko: once more")
	await to_the_top()
	check(has("a4_ride_done"), "ride_ko: arrives")

# ---------------------------------------------------------------- the plaza
func _model() -> void:
	await start("up_plaza", "west", UP, TOP)
	var m := npc("mara")
	check(m != null and m.position.distance_to(Vector2(520, 238)) < 2.0, "model: Mara is there")
	auto_dialogue = false
	await walk(404)
	await until(func(): return room().cutscene, 60)
	check(has("a4_model_seen") and room().cutscene, "model: the flag first")
	await until(func(): return w.dialogue.active, 600)
	check(nico().position.distance_to(Vector2(470, 262)) < 4.0 and nico().facing == 1 and m.facing == -1, "model: they look at it from both sides")
	auto_dialogue = true
	check(await quiet_moment(), "model: it ends")
	clean("model")
	await frames(400)
	check(npc("mara") == null, "model: she has gone west")
	await frames(60)
	await start("up_plaza", "west", UP, TOP + ["a4_model_seen"])
	check(npc("mara") == null, "model: and is not there the next time")

func _model_closed() -> void:
	await start("up_plaza", "west", UP, TOP)
	auto_dialogue = false
	await walk(404)
	await until(func(): return w.dialogue.active, 600)
	await close_and_load()
	auto_dialogue = true
	await quiet_moment()
	check(has("a4_model_seen") and room().room_id == "up_plaza", "model_closed: once is enough")
	clean("model_closed")
	await walk(700)
	clean("model_closed, further on")

func _jets() -> void:
	await start("up_plaza", "x:940", UP, TOP + ["a4_model_seen"])
	listen()
	await walk(1004)
	await hear(400, func(): return part().rows_blown == 1)
	check(part().rows_blown == 1 and heard("p2_start"), "jets: the first row shimmers (%s)" % [said])
	var h: LaneHazard = room().lane_hazards[0]
	check(h.act == "launch" and h.warn == 70 and h.half.is_equal_approx(Vector2(30, 45)), "jets: for 70 ticks, 60 by 90")
	for e in enemies():
		e.hold = true
	var e := enemies()[0] as Enemy
	e.position = h.position
	nico().position = h.position + Vector2(-90, 0)
	var full: int = e.hp
	await over(h)
	check(e.hp < full and absf(float(full - e.hp) / e.max_hp - 0.06) < 0.02, "jets: they throw up whoever stands there, 6%% (%d of %d)" % [full - e.hp, e.max_hp])
	check(nico().hp == nico().max_hp, "jets: and nobody beside it")
	var seen := {}
	for i in 4000:                                  # which row comes next is chance
		await frames(1)
		for l in room().lane_hazards:
			seen[int(l.position.x)] = true
		if seen.size() >= 3:
			break
	check(seen.size() >= 3, "jets: one row after the other (%s)" % [seen.keys()])
	await clear_wave("p2")
	await frames(4)
	check(room().lane_hazards.is_empty() or room().lane_hazards.all(func(l): return l.t > l.warn), "jets: they stop with the fight")
	var n: int = part().rows_blown
	await frames(300)
	check(part().rows_blown == n, "jets: for good")
	clean("jets")

func _golf() -> void:
	await start("up_plaza", "x:1320", UP, TOP + ["a4_model_seen"])
	waves(["p2"])
	var there: Array = room().npcs.filter(func(n): return n.npc_id == "desk")
	check(there.size() == 2 and there.all(func(n): return absf(n.position.x - 1700.0) < 1.0), "golf: two caddies stand between the last columns")
	listen()
	await put(1390, 284)
	await walk(1412)
	await hear(200, func(): return heard("p3_start"))
	check(heard("p3_start") and men("p3").size() >= 2, "golf: might we play through")
	for e in men("p3"):
		if e.seek_spot == Vector2.INF:
			e.hold = true
	await until(func(): return men("p3").size() == 4, 200)
	for e in men("p3"):
		if e.seek_spot == Vector2.INF:
			e.hold = true
			e.position = Vector2(1150, 250)
	# in the middle nothing stops the ball
	god = false
	nico().hp = nico().max_hp
	await hear(600, func(): return not room().lane_hazards.is_empty())
	var h: LaneHazard = room().lane_hazards[0]
	check(h.warn == 70 and h.arrow.x < 0.0 and h.position.x - h.half.x < 1150.0, "golf: the lane is marked, all the way west (%d)" % (h.position.x - h.half.x))
	check(absf(h.position.y - nico().position.y) < 12.0, "golf: his lane")
	await hear(400, func(): return nico().hp < nico().max_hp)
	var lost := float(nico().max_hp - nico().hp) / nico().max_hp
	check(absf(lost - 0.07) < 0.02, "golf: 7%% (%.3f)" % lost)
	check(not "Fore." in said, "golf: nobody has said anything yet")
	await hear(200, func(): return "Fore." in said)
	check("Fore." in said, "golf: fore, afterwards")
	# behind a column he is safe
	nico().hp = nico().max_hp
	await until(func(): return nico().state == "idle", 200)
	await put(1450, 248)
	await until(func(): return room().lane_hazards.is_empty(), 400)
	for i in 2:
		await until(func(): return not room().lane_hazards.is_empty(), 400)
		h = room().lane_hazards[0]
		check(h.position.x - h.half.x > 1610.0, "golf: the first column stops it (%d)" % (h.position.x - h.half.x))
		await over(h)
	check(nico().hp == nico().max_hp, "golf: behind a column he is safe")
	god = true

## A column is cover against the balls, and not against the men: they come round it, they do not walk against its foot.
## (With fixed seeds: a lucky long punch reaches over the foot now and then, so the hits say nothing.)
func _column() -> void:
	for lined in [1, 3]:
		await start("up_plaza", "x:1500", UP, TOP + ["a4_model_seen"])
		waves(["p2", "p3"])
		await frames(30)
		seed(lined)
		await put(1552, 242)
		var desk := []
		for i in lined:
			desk.append(room().spawn_enemy("desk_brawler", Vector2(1680 + 24 * i, 242), {"tier": 1}))
		var round_it := -1
		var on_the_spot := 0
		var last := {}
		for t in 600:
			await frames(1)
			for e in desk:
				if round_it < 0 and e.position.x < 1587.0 and (absf(e.position.y - 242.0) > 9.0 or e.position.x < 1553.0):
					round_it = t
				if e.state in ["walk", "run"] and last.get(e, Vector2.ZERO) == e.position:
					on_the_spot += 1
				last[e] = e.position
		check(round_it > 0 and round_it < 450, "column: %d of the desk, and one comes round it (after %d)" % [lined, round_it])
		check(on_the_spot < 60 * lined, "column: nobody walks against its foot (%d ticks)" % on_the_spot)

func _golf_past() -> void:
	await start("up_plaza", "x:1320", UP, TOP + ["a4_model_seen"])
	waves(["p2"])
	listen()
	await put(1400, 284)
	await walk(1412)
	await until(func(): return men("p3").size() == 4, 300)
	await put(1594, 284)
	await hear(60, func(): return heard("p3_past"))
	check(heard("p3_past"), "golf_past: sir is out of bounds")
	await hear(200)
	check(men("p3").all(func(e): return e.seek_spot == Vector2.INF), "golf_past: both fight with their clubs")
	var n: int = part().balls
	await hear(400)
	check(part().balls == n and room().lane_hazards.is_empty(), "golf_past: and nobody plays on")
	# the last corner: whoever is beaten towards it stays in the picture, and Nico with him
	var far := 0.0
	var k := 0
	for a in men("p3") + [nico()]:
		if a is Enemy:
			a.hold = true
		a.position = Vector2(1850, 246 + k * 17)
		a.take_damage_and_react(room().hazard_actor if a is Player else nico(), {"knockdown": true, "kb": 260, "launch": 160}, 1.0, 1, false)
		k += 1
	for i in 150:
		await frames(1)
		for a in men("p3") + [nico()]:
			if not a.state in ["idle", "walk"]:        # on their own feet they may go there
				far = maxf(far, a.position.x)
	check(k > 2 and far > 1870.0 and far <= room().width - 34.0, "golf_past: nobody is beaten into the last corner (%d of them, %d)" % [k, far])
	for e in men("p3"):
		e.hold = false
	check(await clear_wave("p3"), "golf_past: p3 can be won")
	clean("golf_past")
	await walk(1900)
	act("move_right", true)
	await until(func(): return room() != null and room().room_id == "up_lobby", 600)
	act("move_right", false)
	check(room().room_id == "up_lobby", "golf_past: the Atrium")

func _lost_on_the_way() -> void:
	await start("up_velvet", "x:830", UP, ["a4_two_days_seen", "a4_radio_1"])
	waves(["v1"])
	await walk(884)
	await until(func(): return men("v2").size() >= 3, 300)
	await lose()
	check(absf(nico().position.x - 700.0) < 30.0 and not room().exits_locked, "lost: Velvet Street, before the second fight")
	await start("up_plaza", "x:1390", UP, TOP + ["a4_model_seen"])
	waves(["p2"])
	await walk(1412)
	await until(func(): return men("p3").size() >= 2, 300)
	await lose()
	check(absf(nico().position.x - 1150.0) < 30.0, "lost: the plaza, after the fountain")
	check(room().npcs.filter(func(n): return n.npc_id == "desk").size() == 2, "lost: the caddies are back in their places")
	await walk(1412)
	check(await clear_wave("p3"), "lost: p3 can still be won")
	await start("up_plaza", "x:900", UP, TOP + ["a4_model_seen"])
	await walk(1004)
	await until(func(): return men("p2").size() >= 2, 300)
	await lose(true)
	check(room().room_id == GameState.hub_room, "lost: the way home")
	clean("lost")

func _strong() -> void:
	for flags in [["a4_band1"], ["a4_band1", "a4_band2"]]:
		for ng in [0, 2]:
			await start("up_velvet", "x:320", UP, ["a4_two_days_seen"] + flags, {"level": 30, "ng": ng})
			await walk(384)
			await frames(700)
			check(await clear_wave("v1"), "strong: v1 %s ng %d" % [flags, ng])
			await walk(884)
			await clear_wave("v2")
			check(await until(func(): return has("a4_nana_met"), 60) and await quiet_moment(), "strong: Odette %s ng %d" % [flags, ng])
	await start("up_incline", "west", UP, RIDE + ["a4_band2"], {"level": 30, "ng": 2})
	await walk(116)
	await until(func(): return part().trays > 0 or has("a4_ride_done"), 60)
	await clear_wave("i1", 2000)
	await until(func(): return part().trays > 0, 600)
	check(room().lane_hazards[0].warn == 58, "strong: shorter rings (%d)" % room().lane_hazards[0].warn)
	await to_the_top()
	check(has("a4_ride_done"), "strong: the ride in New Game+")
	await start("up_plaza", "x:1350", UP, TOP + ["a4_model_seen", "a4_band2"], {"level": 30, "ng": 2})
	waves(["p2"])
	await walk(1412)
	await frames(500)
	check(part().balls > 0, "strong: they play golf in New Game+ too")
	check(await clear_wave("p3"), "strong: p3 in New Game+")

func _relaxed() -> void:
	await start("up_incline", "west", UP, RIDE, {"relaxed": true})
	await walk(116)
	await clear_wave("i1", 2000)
	await until(func(): return part().trays > 0, 600)
	check(room().lane_hazards[0].warn == 97, "relaxed: longer rings (%d)" % room().lane_hazards[0].warn)
	await to_the_top()
	check(has("a4_ride_done"), "relaxed: the ride")
	await start("up_plaza", "x:940", UP, TOP + ["a4_model_seen"], {"relaxed": true})
	await walk(1004)
	await until(func(): return part().rows_blown == 1, 400)
	check(room().lane_hazards[0].warn == 95, "relaxed: longer shimmer (%d)" % room().lane_hazards[0].warn)
	await start("up_plaza", "x:1350", UP, TOP + ["a4_model_seen"], {"relaxed": true})
	waves(["p2"])
	await walk(1412)
	await until(func(): return not room().lane_hazards.is_empty(), 600)
	check(room().lane_hazards[0].warn == 95 and part().balls == 1, "relaxed: more time before the ball (%d)" % room().lane_hazards[0].warn)

## From the brass gate to the tower on foot, all boxes tapped away.
func _through() -> void:
	await start("up_velvet", "west", UP)
	for leg in [["up_velvet", ["v1", "v2"], 1750.0, "up_incline"], ["up_incline", ["i1", "i2"], 950.0, "up_plaza"], ["up_plaza", ["p2", "p3"], 1910.0, "up_lobby"]]:
		check(room().room_id == leg[0], "through: in %s" % leg[0])
		var i := 0
		while room() != null and room().room_id == leg[0] and i < 9000:
			act("move_right", not room().cutscene)
			if i % 45 == 0:
				kill_all()
			if i % 240 == 100:
				act("move_down" if i % 480 == 100 else "move_up", true)
			if i % 240 == 130:
				act("move_down", false)
				act("move_up", false)
			await frames(1)
			i += 1
		hands_off()
		await until(func(): return room() != null and not SceneFlow.is_black(), 300)
		await frames(30)
		check(room().room_id == leg[3], "through: from %s to %s (%d ticks)" % [leg[0], leg[3], i])
	for f in ["a4_two_days_seen", "a4_nana_met", "a4_ride_done", "a4_model_seen"]:
		check(has(f), "through: %s" % f)

## The rest of the act and afterwards: the rooms are only rooms, from either side.
func _later() -> void:
	for s in ["a4_tower", "a4_fair", "a4_sunrise", "epilogue"]:
		for r in [["up_velvet", "east", 100.0], ["up_incline", "east", 60.0], ["up_plaza", "west", 700.0]]:
			await start(r[0], r[1], s)
			if s == "epilogue":
				waves(["vp1", "vp2", "pp1"])
			await walk(r[2])
			check(enemies().is_empty() and not room().exits_locked, "later: %s in %s is quiet" % [r[0], s])
			check(room().find_npc("desk") == null, "later: nobody stands about (%s, %s)" % [r[0], s])
	await start("up_velvet", "x:1600", "a4_fair")
	check(GameState.bus_stops.has("up_velvet") and npc("odette") != null and part().door.open > 0.1, "later: by bus, and her light is on")

func has(f: String) -> bool:
	return GameState.has_flag(f)
