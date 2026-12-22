extends "res://tests/act4_base.gd"
## The Crown, the run to the telephone and the door frame at Rosie's (scripts/act4/tell.gd). See act4_base.gd.

const PARTS := ["crown", "crown_close", "fell", "courier", "run", "clock", "phone", "phone_slow", "phone_paid", "phone_close",
	"here", "here_talk", "here_else", "frame", "frame_close", "frame_out", "skip", "modes"]
const HER := ["boss_quill", "a4_line_dead", "a4_cake_done", "a4_lobby_clear", "a4_bell_out", "a4_lift_done", "a4_paper_done"]

var texts: Array = []            # every box that was shown, as it was read

func _open(id: String, spawn: String, stage: String, flags: Array = [], opts: Dictionary = {}) -> void:
	await start(id, spawn, stage, flags, opts)
	_listen()

func _listen() -> void:
	texts.clear()
	w.dialogue.line_shown.connect(func(_n): texts.append(w.dialogue.full_text))

## All boxes of this conversation were shown.
func heard(id: String) -> bool:
	return not Content.lines(id).is_empty() and Content.lines(id).all(func(l): return texts.any(func(t): return _same(str(t), str(l[2]))))

func _same(shown: String, line: String) -> bool:
	return shown == line if not "{told}" in line else shown.ends_with(line.get_slice("{told}", 1))

func tell() -> Node:
	return Act4.parts["tell"]

func told() -> float:
	return float(GameState.stats.get("a4_told", 0.0))

func timer() -> String:
	return w.hud.timer_label.text

## Nothing of a scene is left: he can walk, the camera and the exits are free, nobody holds a pose.
func clean(what: String) -> void:
	var r := room()
	check(not Story.busy and not r.cutscene and nico().control_enabled, what + ": he has control again")
	check(r.cam_focus < 0.0 and r.cam_zoom == 0.0 and not r.exits_locked, what + ": camera and exits are free")
	check(nico().scripted_anim == "" and nico().calm.is_empty() and r.couple == null and nico().visible, what + ": no pose is left (%s)" % nico().scripted_anim)

## Through the door at x: walks there and pushes up.
func door(x: float, to: String) -> bool:
	await walk(x, 1500, true)
	nico().position = room().clamp_ground(Vector2(x, 222))
	for i in 5:
		act("move_up", true)
		await frames(20)
		act("move_up", false)
		if await until(func(): return room() != null and room().room_id == to and not w.transitioning, 90):
			return true
	return false

## Presses SKIP whenever somebody talks, until `cond` holds. Returns how often that was, -1 when it took too long.
func skipping(cond: Callable, limit: int) -> int:
	auto_dialogue = false
	var n := 0
	for i in limit:
		if cond.call():
			auto_dialogue = true
			return n
		if w and is_instance_valid(w) and w.dialogue.active:
			w.dialogue.skip_btn.pressed.emit()
			n += 1
		await frames(1)
	auto_dialogue = true
	return -1

## East until a scene takes over.
func into_scene(limit: int = 1500) -> bool:
	act("move_right", true)
	var ok: bool = await until(func(): return room().cutscene, limit)
	hands_off()
	return ok

# ---------------------------------------------------------------- the Crown
func _crown() -> void:
	await _open("up_crown", "door:stairs", "a4_tower", HER)
	var g := npc("georgina")
	check(g != null and g.position.distance_to(Vector2(400, 236)) < 2.0 and g.facing == 1, "she sits on the sofa and looks at the city")
	check(GameState.pick(Content.room("up_crown").music_if, "x") == "", "no music up here")
	await walk(210)
	check(await until(func(): return room().cutscene, 60), "the talk begins at x 200")
	check(room().exits_locked and "stay a moment" in room().lock_reason, "the stairs are shut (%s)" % room().lock_reason)
	check(await until(func(): return heard("a4_crown_2") and not room().cutscene, 2400), "the half at the sofa is over")
	check(heard("a4_crown_sofa") and heard("a4_crown_1") and heard("a4_crown_fell_none"), "sofa, name, roses")
	check(not GameState.has_flag("a4_crown_seen") and nico().control_enabled and not nico().calm.is_empty(), "he walks after her himself")
	await walk(300, 400)
	await door(90, "up_archive")
	check(room().room_id == "up_crown", "the stairs stay shut while she waits")
	await walk(632, 1500)
	await frames(5)
	check(GameState.has_flag("a4_crown_seen") and GameState.stage == "a4_tower", "the second half begins where the campaign bot stops, 8 short of 640")
	check(await until(func(): return GameState.stage == "a4_tell", 1800), "the offer is made")
	check(heard("a4_crown_3"), "every line beside the horse")
	check(g.position.distance_to(Vector2(744, 238)) < 3.0 and g.facing == -1, "she stands beside No. 12")
	check(nico().facing == -1, "he has turned round already")
	await frames(20)
	check(told() < 1.0 and timer().begins_with("YOU HAVEN'T TOLD HER 0:0"), "the clock starts at 0:00 (%s)" % timer())
	check("DELIVERIES" in w.hud.timer_sub.text, "the way is under it")
	clean("crown")
	check(Audio._current_music == "uptown" or Audio._pending_music == "uptown", "the music is back")
	check(SaveService.load_game(SaveService.current_slot) and GameState.stage == "a4_tell", "it is saved")

func _crown_close() -> void:
	await _open("up_crown", "door:stairs", "a4_tower", HER)
	w.autosave()
	await walk(210)
	await until(func(): return heard("a4_crown_2") and not room().cutscene, 2400)
	await walk(480, 600)
	await close_and_load()
	_listen()
	check(room().room_id == "up_crown" and not GameState.has_flag("a4_crown_seen"), "closed on the way along the glass")
	check(npc("georgina").position.x < 410.0, "she is on the sofa again")
	await walk(210)
	check(await until(func(): return heard("a4_crown_sofa"), 900), "it begins again at the sofa")
	# closed in the second half by a save from somewhere else: he is on his way
	await _open("up_archive", "door:stairs", "a4_tower", HER + ["a4_crown_seen"])
	check(GameState.stage == "a4_tell" and timer() != "", "a save with a4_crown_seen goes on with the run")

func _fell() -> void:
	for how in ["arrested", "exposed", "paid"]:
		await _open("up_crown", "x:190", "a4_tower", HER + ["fell_" + how])
		await walk(210)
		await until(func(): return heard("a4_crown_2"), 2000)
		check(heard("a4_crown_fell_" + how), "the roses, Fell " + how)
		check(not heard("a4_crown_fell_none"), "only one line about the roses, " + how)

func _courier() -> void:
	await _open("up_crown", "door:stairs", "a4_tower", HER)
	for before in [{"state": "inactive", "step": 0, "data": {"intro": true}}, {"state": "done", "step": 0, "times": 2, "data": {"intro": true, "runs": 2, "gold": 1}}]:
		GameState.quests["courier"] = before.duplicate(true)
		Courier.begin({"dest": "up_velvet", "hops": 3, "limit": 200.0})
		await frames(5)
		check(Courier.active() and timer().begins_with("PARCEL"), "a parcel is on its way")
		Courier.call_off()
		await frames(5)
		check(not Courier.active() and timer() == "", "the job is over and its clock gone")
		check(Quests.state("courier") == before.state and Courier.runs() == int(before.data.get("runs", 0)) and int(Courier.data().get("lost", 0)) == 0 and int(Courier.data().get("late", 0)) == 0, "no penalty (%s)" % Quests.state("courier"))
	Courier.begin({"dest": "up_velvet", "hops": 3, "limit": 200.0})
	await walk(210)
	await until(func(): return room().cutscene, 60)
	await frames(2)
	check(not Courier.active() and Quests.state("courier") != "failed", "the talk in the Crown ends it")

# ---------------------------------------------------------------- the run
func _run() -> void:
	await _open("up_crown", "x:650", "a4_tell")
	var t0 := Engine.get_physics_frames()
	check(npc("georgina") != null and timer() != "", "she stands there, the clock runs")
	check(await door(90, "up_archive"), "down the stairs")
	check(tell().said.has("run_crown"), "she speaks to the window")
	await frames(30)
	check(timer().begins_with("YOU HAVEN'T"), "the clock is back after a room load (%s)" % timer())
	check(npc("harrow") != null and npc("stone") != null, "the twins collect the papers")
	act("run", true)
	act("move_left", true)
	check(await until(func(): return nico().position.x < 110.0, 480), "nothing stands in the way of somebody who only holds left (x %.0f)" % nico().position.x)
	hands_off()
	check(await door(90, "up_lift"), "to the lift")
	check(tell().said.has("run_archive"), "they point the way")
	# the ride belongs to the part "lobby": either it takes him down by itself, or he walks through
	if not await until(func(): return room() != null and room().room_id == "up_lobby", 20):
		await quiet_moment(900)
		if room().room_id == "up_lift":
			check(await door(90, "up_lobby"), "out of the lift")
	check(room().room_id == "up_lobby", "in the Atrium")
	check(npc("doorman") != null and npc("tuck") != null, "the doorman and Mr. Tuck")
	await frames(40)
	check(tell().said.has("run_lobby_1"), "the doorman says where")
	act("run", true)
	act("move_left", true)
	check(await until(func(): return room() != null and room().room_id == "up_plaza" and not w.transitioning, 700), "the lobby is one straight run")
	check(tell().said.has("run_lobby_2"), "Mr. Tuck knows the door")
	check(room().room_id == "up_plaza" and enemies().is_empty(), "nobody fights him on the plaza")
	act("run", true)
	act("move_left", true)
	check(await until(func(): return nico().position.x < 1330.0, 500), "and so is the plaza (x %.0f)" % nico().position.x)
	hands_off()
	check(tell().said.has("run_plaza_1") and tell().said.has("run_plaza_2") and not tell().said.has("run_wrong_way"), "caddy and umbrella")
	var man := npc("umbrella_man")
	check(await until(func(): return man.held == "umbrella" and man.scripted_anim == "" and man.position.x > 1300.0, 90), "the umbrella is shut again after three steps (x %.0f)" % man.position.x)
	check(room().bubbles.any(func(b): return is_instance_valid(b) and b.who == man), "and he says which door")
	var fast := told()
	check(await door(1240, "int_kitchen"), "DELIVERIES")
	print("NOTE the run took %.1f s to the door" % fast)
	check(fast > 10.0 and fast < 45.0, "a run is under 45 s (%.1f)" % fast)
	check(told() < float(Engine.get_physics_frames() - t0) / 60.0, "loading rooms does not count")
	check(enemies().is_empty(), "nobody fights him")
	# the wrong way: the incline is shut, and he says so once
	await _open("up_plaza", "x:1000", "a4_tell")
	await walk(20, 1500, true)
	act("move_left", true)
	await frames(60)
	hands_off()
	check(room().room_id == "up_plaza" and tell().said.has("run_wrong_way"), "the car is full of cake")

func _clock() -> void:
	await _open("up_archive", "x:500", "a4_tell")
	var a := told()
	await frames(120)
	check(absf(told() - a - 2.0) < 0.1, "one step per tick (%.2f)" % (told() - a))
	w.open_pause()
	await get_tree().process_frame
	a = told()
	for i in 60:
		await get_tree().physics_frame
	check(absf(told() - a) < 0.05, "it stands still in the menu")
	w.close_all_menus()
	get_tree().paused = false
	await frames(5)
	auto_dialogue = false
	w.say("tess_a4_2")
	await frames(5)
	a = told()
	await frames(60)
	check(absf(told() - a) < 0.05 and timer() != "", "and while somebody talks")
	auto_dialogue = true
	await quiet_moment()
	w.change_room("up_lift", "door:archive")
	await until(func(): return room() != null and room().room_id == "up_lift" and not w.transitioning, 200)
	await frames(10)
	check(timer().begins_with("YOU HAVEN'T"), "after the next room it goes on")
	a = told()
	w.autosave()
	await close_and_load()
	check(told() >= a - 0.1 and timer() != "", "and after closing the game (%.1f, %.1f)" % [a, told()])

# ---------------------------------------------------------------- the telephone
func _call(secs: float, flags: Array = [], opts: Dictionary = {}) -> void:
	await _open("int_kitchen", "south", "a4_tell", flags, opts)
	GameState.stats["a4_told"] = secs
	await walk(505)
	check(await until(func(): return GameState.has_flag("a4_told"), 30), "the call begins at x 500")
	check(timer() == "", "the clock is off")
	check(await until(func(): return room() != null and room().room_id == "int_records" and not SceneFlow.is_black(), 3600), "home, to Rosie's")
	await quiet_moment()
	check(GameState.stage == "a4_tell" and nico().position.x < 120.0, "at the door of the shop, still a4_tell")
	clean("phone")

func _phone() -> void:
	var cash := GameState.cash
	await _call(12.0)
	cash = GameState.cash
	check(heard("a4_phone_1") and heard("a4_phone_fast") and heard("a4_phone_2") and heard("a4_phone_3"), "the fast one, whole")
	check(texts.any(func(t): return str(t).begins_with("0:1") and str(t).ends_with(". I ran.")), "he says how long")
	check(not heard("a4_phone_fell") and cash == 200, "nothing about Fell")
	var tess := npc("tess")
	check(tess != null and tess.position.distance_to(Vector2(590, 240)) < 3.0, "she stands at the door frame")

func _phone_slow() -> void:
	await _call(60.0)
	check(heard("a4_phone_mid") and not heard("a4_phone_fast"), "a minute")
	await _call(125.0)
	check(heard("a4_phone_slow") and not heard("a4_phone_mid"), "two minutes: he walked some of it")

func _phone_paid() -> void:
	await _call(12.0, ["fell_paid"], {"cash": 5000})
	check(heard("a4_phone_fell") and GameState.cash == 4400, "six hundred for Ray's wife ($%d left)" % GameState.cash)
	await _call(12.0, ["fell_paid"], {"cash": 301})
	check(GameState.cash == 151, "never more than half ($%d left)" % GameState.cash)
	await _call(12.0, ["fell_paid"], {"cash": 0})
	check(GameState.cash == 0, "a poor man owes it")

func _phone_close() -> void:
	await _open("int_kitchen", "south", "a4_tell")
	await frames(5)
	check(timer() != "" and w.hud.timer_sub.text == "", "the clock runs in the kitchen too, but does not send him to the plaza")
	w.autosave()
	await walk(505)
	await until(func(): return heard("a4_phone_1"), 900)
	await close_and_load()
	check(not GameState.has_flag("a4_told") and timer() != "", "closed in the call: it still has to be made")
	check("staff kitchen" in Story.objective_text() and "DELIVERIES" in Story.objective_detail(), "the objective is the telephone")
	# she knows, and he is up there again: the telephone leads home, and the gate of the plaza is open
	await _open("int_kitchen", "south", "a4_tell", ["a4_told"])
	await frames(60)
	check(room().room_id == "int_kitchen" and timer() == "" and not room().cutscene, "told: he may stand about in the kitchen")
	check("back of the shop" in Story.objective_text() and "Rosie's" in Story.objective_detail(), "the objective is the shop now (%s)" % Story.objective_text())
	await walk(505)
	check(await until(func(): return room() != null and room().room_id == "int_records", 900), "from the telephone he is taken home")
	await quiet_moment()
	check(texts.is_empty(), "without a second call")
	clean("taken home")
	await _open("up_plaza", "x:200", "a4_tell", ["a4_told"])
	check(npc("carman") == null, "nobody points the way any more")
	await walk(-30, 600, true)
	check(await until(func(): return room() != null and room().room_id == "up_incline" and not w.transitioning, 200), "or he takes the car down")

# ---------------------------------------------------------------- face to face
func _here() -> void:
	await _open("int_records", "south", "a4_tell", ["fell_paid"], {"cash": 100})
	check(timer().begins_with("YOU HAVEN'T") and not GameState.has_flag("a4_told"), "she is there, he has not told her")
	await frames(60)
	check(not room().cutscene, "nothing before he is near her")
	await walk(300)
	check(await until(func(): return GameState.has_flag("a4_told"), 30), "within 120 of her it begins")
	check(await quiet_moment(2400), "it comes to an end")
	check(heard("a4_tell_here_1") and heard("a4_phone_fell") and GameState.cash == 50, "all of it, and Fell")
	check(timer() == "" and GameState.stage == "a4_tell", "the clock is off, the evening not over")
	clean("here")
	await walk(200)
	check(await until(func(): return npc("tess").position.x > 585.0, 600), "she goes to the door frame")
	check(await into_scene() and GameState.has_flag("a4_frame_seen"), "the frame follows at x 560")
	check(await quiet_moment(3600) and GameState.stage == "a4_fair", "and closes the evening")

func _here_talk() -> void:
	await _open("int_records", "x:300", "a4_tell")
	var r := room()
	check(await until(func(): return GameState.has_flag("a4_told"), 240), "loaded beside her")
	await quiet_moment(2400)
	check(room() == r and heard("a4_tell_here_1"), "told in the shop")
	await until(func(): return npc("tess").position.x > 585.0 and npc("tess").talkable, 600)
	await talk("tess")
	await quiet_moment(4000)
	check(GameState.has_flag("a4_frame_seen") and heard("a4_frame_1"), "speaking to her at the frame is the frame")
	clean("frame by ACTION")

func _here_else() -> void:
	await _open("oq_kettle", "x:700", "a4_tell")
	room().spawn_npc("tess", "tess", Vector2(860, 280), {"mode": "idle"})
	Act4.parts["tell"].a4_tell_here(room())
	await walk(760)
	check(await until(func(): return heard("a4_tell_here_1"), 900), "it begins in the street too")
	check(await until(func(): return room() != null and room().room_id == "int_records", 900), "and goes on at Rosie's")
	await quiet_moment()
	clean("elsewhere")

# ---------------------------------------------------------------- the door frame
func _frame() -> void:
	await _open("int_records", "south", "a4_tell", ["a4_told"])
	check(npc("tess").position.distance_to(Vector2(590, 240)) < 3.0 and npc("tess").facing == -1, "Tess at the frame")
	check(room().vis == null or room().vis._dark_target < 0.9, "the shop is dark")
	await frames(120)
	check(not room().cutscene, "he has control")
	check(await into_scene() and nico().position.x >= 545.0 and nico().position.x <= 552.0, "it begins beside her, where the campaign bot stops (%.0f)" % nico().position.x)
	check(await until(func(): return heard("a4_frame_1"), 1500) and await until(func(): return npc("dot") != null, 60), "Dot has come in")
	check(await until(func(): return room().couple != null, 3000), "a hug at the end")
	check(heard("a4_frame_2") and heard("a4_frame_3"), "every line")
	check(await quiet_moment(900), "it ends")
	check(GameState.stage == "a4_fair" and "a4_gc" in GameState.notes and GameState.has_flag("a4_frame_seen"), "flag, note, stage")
	clean("frame")
	check(GameState.has_flag("a4_tonight_seen") and npc("tess") == null and npc("dot") == null, "a day has gone by: he is alone in the shop")
	check(nico().position.distance_to(Vector2(496, 233)) < 6.0 and nico().scripted_anim == "" and nico().visible, "and stands before the armchair (%s)" % str(nico().position))
	check(room().vis == null or room().vis._dark_target == 1.0, "the light is as it was")
	check(SaveService.load_game(SaveService.current_slot) and GameState.stage == "a4_fair", "saved")

func _frame_close() -> void:
	await _open("int_records", "south", "a4_tell", ["a4_told"])
	w.autosave()
	await into_scene()
	await until(func(): return heard("a4_frame_1"), 1500)
	await close_and_load()
	_listen()
	check(GameState.stage == "a4_tell" and not GameState.has_flag("a4_frame_seen") and not GameState.has_flag("a4_tonight_seen"), "closed in the middle: it is still to come")
	await into_scene()
	check(await until(func(): return GameState.has_flag("a4_tonight_seen"), 4000) and heard("a4_frame_1") and SceneFlow.is_black(), "and it comes, and the day goes by on the black")
	await close_and_load()
	check(GameState.stage == "a4_fair" and GameState.has_flag("a4_frame_seen") and GameState.has_flag("a4_tonight_seen") and npc("tess") == null and not room().cutscene, "closed on the black: it is that evening")

func _frame_out() -> void:
	await _open("int_records", "south", "a4_tell", ["a4_told"])
	w.change_room("oq_kettle", "door:records")
	await until(func(): return room() != null and room().room_id == "oq_kettle" and not w.transitioning, 200)
	await frames(120)
	check(room().room_id == "oq_kettle" and timer() == "", "he may walk out, no clock")
	w.change_room("int_records", "south")
	await until(func(): return room() != null and room().room_id == "int_records" and not w.transitioning, 200)
	check(npc("tess").position.x > 580.0, "she is still at the frame")
	await into_scene()
	check(await until(func(): return GameState.stage == "a4_fair" and not room().cutscene, 4000), "the scene comes")
	w.change_room("oq_kettle", "door:records")
	await until(func(): return room() != null and room().room_id == "oq_kettle" and not w.transitioning, 200)
	w.change_room("int_records", "south")
	await until(func(): return room() != null and room().room_id == "int_records" and not w.transitioning, 200)
	await frames(60)
	check(npc("tess") == null and not room().cutscene, "afterwards she is at the pier")

## Every conversation is skipped at once: the same end, everybody in place, and SKIP pressed no more than once for each.
func _skip() -> void:
	await _open("up_crown", "x:190", "a4_tower", HER)
	await walk(203)
	var n: int = await skipping(func(): return not room().cutscene and not nico().calm.is_empty(), 1500)
	check(n > 0 and n <= 4, "the sofa: %d x SKIP" % n)
	await walk(645)
	n = await skipping(func(): return GameState.stage == "a4_tell" and not room().cutscene, 1500)
	check(n == 1, "the horse: %d x SKIP" % n)
	await frames(10)
	clean("crown skipped")
	check(GameState.has_flag("a4_crown_seen") and told() < 1.0 and npc("georgina").position.distance_to(Vector2(744, 238)) < 3.0, "flag, clock, Georgina")
	await _open("int_kitchen", "x:470", "a4_tell", ["fell_paid"], {"cash": 5000})
	await walk(505)
	n = await skipping(func(): return room() != null and room().room_id == "int_records" and not room().cutscene and not SceneFlow.is_black(), 2400)
	check(n > 0 and n <= 5 and GameState.has_flag("a4_told") and GameState.cash == 4400, "the call: %d x SKIP" % n)
	await frames(10)
	clean("call skipped")
	auto_dialogue = false
	await walk(560)
	n = await skipping(func(): return GameState.stage == "a4_fair" and not room().cutscene, 2400)
	check(n > 0 and n <= 3, "the door frame: %d x SKIP" % n)
	await frames(10)
	clean("frame skipped")
	check(GameState.has_flag("a4_tonight_seen") and npc("tess") == null and npc("dot") == null and nico().position.y >= 233.0, "the next evening here too, he on the floor of the shop")
	await _open("int_records", "x:300", "a4_tell")
	n = await skipping(func(): return GameState.has_flag("a4_told") and not room().cutscene and npc("tess").position.x > 585.0 and npc("tess").talkable, 2400)
	check(n == 1, "face to face: %d x SKIP" % n)

## New Game+, Relaxed, and nobody there who should be.
func _modes() -> void:
	await _open("up_crown", "x:190", "a4_tower", HER, {"ng": 2, "relaxed": true, "level": 30})
	GameState.stats["a4_told"] = 500.0
	await walk(210)
	await until(func(): return heard("a4_crown_2") and not room().cutscene, 2400)
	await walk(645)
	check(await until(func(): return GameState.stage == "a4_tell", 1800) and told() < 1.0, "a second evening starts at 0:00 again")
	await _open("up_archive", "door:stairs", "a4_fair")
	await frames(30)
	check(npc("harrow") == null and timer() == "" and tell().said.is_empty(), "after the run nobody points the way")
	await _open("up_plaza", "x:1500", "a4_uptown")
	check(npc("caddy") == null and timer() == "", "nor before it")
