extends "res://tests/act4_base.gd"
## The Atrium (the cake, the bell, Mr. Tuck) and the lift: rooms up_lobby and up_lift.

const PARTS := ["arrive", "thrown", "down", "hit", "late", "away", "bells", "stops", "quick", "mine", "trout", "supper", "retry", "closed",
	"lift", "brisk", "liftretry", "liftdown", "strong", "hub"]

var said := {}                    # every bubble that was over somebody's head, without its line breaks
var men := {}                     # wave id -> {instance id: true} of everybody who came
var _seen_room: Room = null

func _physics_process(_d: float) -> void:
	if room() == null:
		return
	if room() != _seen_room:          # both lists are about the present room
		_seen_room = room()
		said = {}
		men = {}
	for b in room().bubbles:
		if is_instance_valid(b):
			said[_plain(b._label.text)] = true
	for a in room().actors:
		if is_instance_valid(a) and a is Enemy and a.wave_id != "":
			if not men.has(a.wave_id):
				men[a.wave_id] = {}
			men[a.wave_id][a.get_instance_id()] = true

func _plain(t: String) -> String:
	return t.replace("\n", "").replace(" ", "")

func heard(id: String, i: int = -1) -> bool:
	var rows: Array = Content.bubbles[id]
	for k in rows.size():
		if (i < 0 or i == k) and not said.has(_plain(Story.format_text(rows[k][1]))):
			return false
	return true

## One blow for each: whoever is falling already is left to fall.
func kill_all() -> void:
	for e in enemies():
		if e.hp > 0 or e.state != "knockdown":
			e.hp = 0
			e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

func came(wid: String) -> int:
	return men.get(wid, {}).size()

func has(f: String) -> bool:
	return GameState.has_flag(f)

func fresh(id: String, spawn: String, flags: Array = [], opts: Dictionary = {}) -> void:
	await start(id, spawn, "a4_tower", ["-a4_cake_done", "-a4_lobby_clear", "-a4_bell_out", "-a4_lift_done"] + flags, opts)

## Walks in until the porter has put the box into his arms.
func with_cake() -> void:
	await walk(150)
	check(await until(func(): return nico().held == "cake_box", 500), "the porter brings the cake")

func clean(n: String) -> void:
	check(not Story.busy and not room().cutscene and nico().control_enabled and nico().calm.is_empty() and nico().scripted_anim == "", n + ": his hands are his own again")

# ---------------------------------------------------------------- the cake
func _arrive() -> void:
	said = {}
	await start("up_lobby", "west", "a4_uptown", [], {"cash": 100})
	check(GameState.stage == "a4_tower", "the first step into the Atrium is the stage a4_tower")
	check(Audio._current_ambient == "fountain_loop", "the fountain is heard through the doors")
	check(not room().exits_locked and enemies().is_empty(), "everybody is polite")
	await with_cake()
	check(has("a4_cake_offered") and not has("a4_cake_done"), "offered, not done")
	var x := nico().position.x
	await tap("jump", 6)
	check(nico().z == 0.0 and nico().held == "cake_box", "no jumping with a cake")
	check(nico().overhead >= 18.0, "words stand above the box")
	check(await walk(1078, 1800), "he can walk the whole way with it")
	check(nico().position.x > x + 800, "and it was a long way")
	check(await until(func(): return has("a4_cake_done"), 300), "a4_cake_done when it arrives")
	check(nico().overhead == 0.0, "and on his head again")
	check(has("a4_cake_there") and nico().held == "" and GameState.cash == 108, "three dollars and five: $%d" % GameState.cash)
	check(enemies().is_empty(), "nobody fights before the lid is open")
	check(await until(func(): return room().active_waves.has("a1"), 900), "then the line forms by itself")
	clean("after the cake")
	check(room().exits_locked, "and the doors are shut")
	for id in ["a4_cake", "cake_rope", "cake_tip_1", "cake_nico", "cake_arrive"]:
		check(heard(id), "said: " + id)
	await frames(200)
	check(heard("lobby_start") and came("a1") == 4, "a line, if you please: %d men" % came("a1"))
	await frames(420)
	check(came("hop") == 0, "the first bell never rings")
	await until(func(): return came("hop") > 0, 600)
	check(came("hop") == 1 and heard("bell_run_1"), "the second one does")

func _thrown() -> void:
	await fresh("up_lobby", "west")
	await with_cake()
	await walk(330)
	await tap("punch")
	check(await until(func(): return has("a4_cake_done"), 60), "a thrown cake is the end of it")
	check(nico().held == "" and not has("a4_cake_there"), "it is out of his hands")
	check(await until(func(): return heard("cake_thrown"), 60), "one does not throw a cake")
	check(await until(func(): return room().active_waves.has("a1"), 500), "and the fight begins")
	clean("after the throw")
	# ACTION in front of the desk reads the card, elsewhere it throws
	await fresh("up_lobby", "west")
	await with_cake()
	nico().position = Vector2(700, 258)
	await frames(4)
	await tap("interact")
	await frames(4)
	check(nico().held == "cake_box" and not has("a4_cake_done"), "ACTION at the desk bell: both arms full")
	await put(980, 300)
	await tap("interact")
	check(await until(func(): return has("a4_cake_done") and nico().held == "", 60), "ACTION elsewhere throws it")

func _down() -> void:
	await fresh("up_lobby", "west")
	await with_cake()
	await walk(500)
	await tap("guard")
	check(await until(func(): return heard("cake_down"), 90), "sir has put down the cake")
	check(nico().held == "" and room().pickups.any(func(k): return k.weapon_id == "cake_box"), "it stands on the marble")
	check(await until(func(): return room().active_waves.has("a1"), 500), "the fight begins")
	clean("after putting it down")

func _hit() -> void:
	await fresh("up_lobby", "west")
	await with_cake()
	await walk(340)
	await put(374, 250)            # a guest is in front of him
	await tap("kick")
	check(await until(func(): return heard("cake_hit"), 90), "sir, with a cake in your arms")
	check(has("a4_cake_done") and nico().held == "cake_box", "he still has it")
	check(await until(func(): return room().active_waves.has("a1"), 500), "the fight begins")
	await frames(60)
	await tap("punch")
	await frames(20)
	check(nico().held == "", "and he can throw it at them")

func _late() -> void:
	await fresh("up_lobby", "west")
	await with_cake()
	await frames(3500)
	check(not has("a4_cake_done"), "58 seconds are not a minute")
	check(await until(func(): return heard("cake_late"), 400), "after a minute the thirty-first floor has telephoned")
	check(await until(func(): return room().active_waves.has("a1"), 500), "and the fight begins")
	clean("too late")

func _away() -> void:
	await fresh("up_lobby", "west")
	await with_cake()
	await walk(-10, 900)
	check(await until(func(): return room() != null and room().room_id == "up_plaza" and nico() != null, 300), "he can carry it out of the house")
	await quiet_moment()
	check(nico().held == "" and nico().calm.is_empty() and not has("a4_cake_done"), "outside his hands are empty")
	said = {}
	await start("up_lobby", "west", "a4_tower", ["-a4_cake_done", "-a4_lobby_clear", "-a4_bell_out", "-a4_lift_done", "a4_cake_offered"])
	await with_cake()
	await frames(160)
	check(heard("cake_again") and not heard("a4_cake", 0), "sir, you forgot the cake")

# ---------------------------------------------------------------- the bell
## The line stands; the cake was thrown (so all three bells may ring).
func at_line(opts: Dictionary = {}) -> void:
	await fresh("up_lobby", "x:1000", ["a4_cake_done"], opts)
	check(await until(func(): return came("a1") >= 1, 300), "the line forms")

## The four of the line are felled as they come, until the switchboard is Tess's and nobody is left.
func fell_line() -> void:
	for i in 200:
		if has("a4_bell_out") and enemies().is_empty() and room().wave_queue.is_empty():
			break
		kill_all()
		await frames(10)
	check(has("a4_bell_out"), "the switchboard is Tess's")

## The men of the line stay where they are, so that a test can look at the bellhop alone.
func hold_line() -> void:
	await until(func(): return came("a1") == 4, 300)
	await frames(80)
	for e in enemies():
		if e.wave_id == "a1":
			e.hold = true

func cloches() -> Array:
	return room().pickups.filter(func(k): return is_instance_valid(k) and k.weapon_id == "cloche")

func toasted(id: String) -> bool:
	return w.hud.toast_box.get_children().any(func(p): return p.get_child(0).text == Act4Part.short(id))

func _bells() -> void:
	await at_line({"level": 30})
	await hold_line()
	await put(1000, 330)      # out of the bellhop's way: if one of the four stands on his path, he goes round him towards us
	for i in 3:
		var rung := await until(func(): return came("bell%d" % (i + 1)) == 2, 1500)
		check(rung, "nobody stops him: bell %d brings two valets (%s)" % [i + 1, "" if rung else str([Act4.parts["lobby"]._run_end, room().wave_queue.size(),
			enemies().map(func(e): return [e.wave_id, e.position.round(), e.state, e.errand.get("kind", ""), e.errand_stuck])])])
		await put(1000, 330)
		for e in enemies():
			if e.wave_id.begins_with("bell"):
				e.hp = 0
				e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	check(heard("bell_run_1") and heard("bell_run_2") and heard("bell_run_3") and heard("bell_rung"), "he announces each of them")
	check(await until(func(): return has("a4_bell_out"), 900), "after the third Tess has the switchboard")
	check(room().active_waves.has("a1"), "the fight goes on under it")
	check(Audio._current_ambient == "", "the fountain is off")
	await frames(60 * 6)
	check(came("hop") >= 3 and not enemies().any(func(e): return e.wave_id == "hop"), "no more bellhops")
	await until(func(): return heard("a4_jam_nico"), 1200)
	check(heard("a4_jam_nico"), "she didn't say his name")
	await fell_line()
	for i in 6:
		room().spawn_weapon_pickup("cloche", Vector2(700 + 30 * i, 320), 3, 0.0)
	await frames(30)
	check(cloches().size() == 3 and cloches().all(func(k): return k.position.x > 780.0), "three cloches may lie about, the oldest go (%d)" % cloches().size())
	var early: Array = []
	check(await until(func():
		if toasted("bell_yours") and not room().active_waves.has("tuck1"):
			early.append(1)
		return room().active_waves.has("tuck1"), 1500), "then Mr. Tuck")
	check(boxes.has("a4_tuck") or has("a4_tuck_met"), "with his three lines")
	check(cloches().is_empty(), "on a clean floor")
	check(await until(func(): return toasted("bell_yours"), 300) and early.is_empty() and nico().control_enabled, "the bell is his when he can use it, not over Tuck's head")

func _stops() -> void:
	await at_line({"level": 30})
	await hold_line()
	for i in 3:
		check(await until(func(): return enemies().any(func(e): return e.wave_id == "hop"), 1500), "a bellhop runs")
		await frames(60)
		for e in enemies():
			if e.wave_id == "hop":
				nico().position = e.position + Vector2(-6, 2)
		await frames(6)
		check(not enemies().any(func(e): return e.wave_id == "hop") and npc("bellhop") != null, "touched, he resigns")
		check(await until(func(): return heard("bell_stopped_%d" % (i + 1)), 120), "and says why (%d)" % (i + 1))
		if i < 2:
			check(not has("a4_bell_out"), "not the last one yet")
	check(came("bell1") + came("bell2") + came("bell3") == 0, "no valets")
	check(await until(func(): return has("a4_bell_out"), 200), "the third ends it")
	check(await until(func(): return npc("bellhop") == null, 1500), "they walk out by the front door")

func _quick() -> void:
	await at_line({"level": 30})
	await until(func(): return came("a1") == 4, 60)
	var last: Enemy = enemies()[3]
	for e in enemies():
		if e != last:
			e.hp = 0
			e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	check(await until(func(): return has("a4_bell_out"), 90), "three at one blow: the switchboard is Tess's")
	check(came("hop") == 0, "a quick player never sees the bellhop")
	check(not last.hold and not last.dead, "and the last man does not stand there like a post")
	await fell_line()
	var t0: int = room().ticks
	for i in 90:                   # nobody is left: a tap takes the next thing she says
		if room().active_waves.has("tuck1"):
			break
		await tap("punch")
		await frames(20)
	check(room().active_waves.has("tuck1") and room().ticks - t0 < 1000, "Tuck does not wait for a bell nobody rang: %.1f s" % ((room().ticks - t0) / 60.0))
	clean("Tuck")
	check(room().exits_locked, "still locked")

func _mine() -> void:
	await at_line({"level": 30})
	await until(func(): return came("a1") == 4, 200)
	await frames(80)               # until they have formed up
	for e in enemies():
		e.max_hp = 4000
		e.hp = 4000
	GameState.set_flag("a4_bell_out")
	await put(690, 262)
	for i in enemies().size():
		enemies()[i].position = Vector2(770 + 40 * i, 240 + 25 * i)
	await use("bell")
	await frames(100)
	var row := enemies()
	check(row.size() == 4 and row.all(func(e): return absf(e.position.y - nico().position.y) < 2.0 and e.hold), "one line in his lane")
	check(heard("bell_mine"), "you rang, sir?")
	nico().facing = 1
	nico().position = Vector2(712, nico().position.y)
	nico().start_attack("shoulder")
	var down := {}
	for i in 90:
		await frames(1)
		for e in row:
			if is_instance_valid(e) and e.state in ["knockdown", "getup"]:
				down[e.get_instance_id()] = true
	check(down.size() == 4, "a Shoulder Charge fells the whole line: %d" % down.size())
	await frames(150)
	check(row.filter(func(e): return is_instance_valid(e) and e.queues).size() == 3 and not row.any(func(e): return is_instance_valid(e) and e.hold), "afterwards everybody is himself again")
	await put(690, 262)
	await use("bell")
	await frames(20)
	check(not enemies().any(func(e): return e.hold), "not again so soon")

# ---------------------------------------------------------------- Mr. Tuck
func at_tuck(opts: Dictionary = {}) -> void:
	await fresh("up_lobby", "x:1000", ["a4_cake_done", "a4_bell_out"], opts)
	check(await until(func(): return came("tuck1") == 3, 1200), "Mr. Tuck and two doormen")
	check(await quiet_moment(300), "the fight is on")

func tuck() -> Enemy:
	for e in enemies():
		if e.char_id == "tuck":
			return e
	return null

func _trout() -> void:
	await at_tuck({"level": 14})
	var t := tuck()
	check(t != null and t.display_name == "Mr. Tuck" and t.held == "umbrella", "he has his name and his umbrella")
	t.hp = int(t.max_hp * 0.45)
	check(await until(func(): return npc("waiter") != null, 300), "at half health he orders his supper")
	god = false
	nico().hp = 40
	GameState.hp = 40
	var want := int(GameState.max_hp() * 0.25)
	nico().invuln = 999999
	nico().position = room().clamp_ground(npc("waiter").position + Vector2(-20, 6))
	await frames(5)
	check(nico().hp >= 40 + want - 1 and GameState.hp == nico().hp, "Nico eats it: %d of %d" % [nico().hp, GameState.max_hp()])
	god = true
	check(await until(func(): return heard("supper_nico"), 700), "that was the trout, sir")
	check(await until(func(): return npc("waiter") == null, 900), "the waiter goes")
	await finish_tuck()

func finish_tuck() -> void:
	await clear_wave("tuck1")
	check(await until(func(): return has("a4_lobby_clear") and GameState.gear.has("white_gloves"), 200), "flag and gloves")
	check(await until(func(): return npc("tuck") != null and nico().control_enabled and not room().exits_locked, 400), "he sits at his desk, the doors are open")
	clean("after Tuck")
	check(absf(npc("tuck").position.x - 640) < 2 and tuck() == null, "there is only one of him")
	check(room().pickups.filter(func(k): return k.weapon_id == "umbrella").size() == 1, "and of his umbrella")
	await until(func(): return heard("tuck_gloves"), 900)
	check(heard("tuck_down") and heard("tuck_gloves"), "the other lift, and the gloves")
	await put(1180, 224)
	act("move_up", true)
	await until(func(): return room() != null and room().room_id == "up_lift", 300)
	act("move_up", false)
	check(room().room_id == "up_lift", "and the lift takes him")

func _supper() -> void:
	await at_tuck({"level": 14})
	var t := tuck()
	t.hp = int(t.max_hp * 0.4)
	check(await until(func(): return npc("waiter") != null, 300), "supper is ordered")
	await put(700, 330)
	var hp := t.hp
	var t0: int = room().ticks
	var most := 0.0
	var last: Vector2 = npc("waiter").position
	while room().ticks - t0 < 380 and npc("waiter"):
		await frames(1)
		if npc("waiter"):
			most = maxf(most, npc("waiter").position.distance_to(last))
			last = npc("waiter").position
		nico().position = room().clamp_ground(Vector2(t.position.x - 300, 330))
	check(most < 6.5, "the waiter walks, he does not fly: %.1f" % most)
	check(await until(func(): return heard("supper_tuck"), 120), "do excuse me, sir, it's the trout")
	check(t.hp > hp and t.hp <= hp + int(t.max_hp * 0.14) + 1, "14 percent: %d -> %d of %d" % [hp, t.hp, t.max_hp])
	await frames(10)
	check(t.guard_chance == 0.0 and t.hold, "and he stands wide open")
	use("bell")                    # called to attention with his mouth full
	await frames(110)
	check(t.guard_chance > 0.0 and not t.hold, "for a second and a half")
	await frames(150)
	check(t.guard_chance > 0.0 and not t.hold, "and after the bell he has his umbrella up again")
	# struck down before his supper: the waiter turns round, nothing hangs
	await finish_tuck()

# ---------------------------------------------------------------- defeat, closing the game
func _retry() -> void:
	await at_line()
	await lose()
	check(room().room_id == "up_lobby" and not has("a4_bell_out") and has("a4_cake_done"), "beaten in the line: no cake again")
	men = {}
	await walk(140)
	check(await until(func(): return came("a1") >= 1, 400), "the line forms again")
	await fell_line()
	await until(func(): return came("tuck1") == 3, 2400)
	await quiet_moment(300)
	await lose()
	check(absf(nico().position.x - 1010) < 30 or room().cutscene, "with the bell out he gets up at Tuck's lift: x %d" % nico().position.x)
	men = {}
	said = {}
	check(await until(func(): return room().active_waves.has("tuck1"), 700), "Tuck comes again, without his speech")
	check(came("a1") == 0, "and nobody before him")
	await quiet_moment(200)
	clean("after the second try")

func _closed() -> void:
	await fresh("up_lobby", "west")
	await with_cake()
	await close_and_load()
	check(nico().held == "", "closed with the cake: it is gone")
	await with_cake()
	await tap("punch")
	await until(func(): return has("a4_cake_done"), 60)
	await close_and_load()
	check(has("a4_cake_done"), "closed after the throw: no second cake")
	men = {}
	await walk(140)
	check(await until(func(): return came("a1") >= 1, 400), "but the line")
	for i in 60:
		kill_all()
		await frames(5)
		if has("a4_bell_out"):
			break
	check(has("a4_bell_out"), "the jam")
	await close_and_load()
	men = {}
	check(has("a4_bell_out"), "saved with the first red lamp")
	await walk(140)
	check(await until(func(): return came("tuck1") == 3, 900), "closed during the jam: Tuck is next")
	await quiet_moment(300)
	await close_and_load()
	men = {}
	await walk(140)
	check(await until(func(): return came("tuck1") == 3, 900), "closed in Tuck's fight: he comes again")
	await clear_wave("tuck1")
	await until(func(): return has("a4_lobby_clear"), 100)
	await close_and_load()
	check(has("a4_lobby_clear") and GameState.gear.has("white_gloves") and npc("tuck") != null, "closed at the end: nothing is lost")
	check(enemies().is_empty() and not room().exits_locked, "and the house is quiet")
	await walk(300)
	check(not Story.busy and room().active_waves.is_empty(), "for good")

func _hub() -> void:
	await at_tuck()
	await lose(true)
	check(room().room_id != "up_lobby" and GameState.stage == "a4_tower", "the way back to the hub")
	clean("at the hub")
	check(has("a4_bell_out") and has("a4_cake_done") and not has("a4_lobby_clear"), "the switchboard stays Tess's")
	await start("up_lobby", "west", "a4_tower", ["a4_cake_done", "a4_bell_out", "a4_tuck_met", "-a4_lobby_clear", "-a4_lift_done"])
	await walk(140)
	check(await until(func(): return room().active_waves.has("tuck1"), 700), "and Tuck when he is back")

# ---------------------------------------------------------------- the lift
## These words stand in the text box.
func in_the_box(words: String) -> bool:
	return w.dialogue.find_children("*", "", true, false).any(func(n): return (n is Label or n is RichTextLabel) and words in n.text)

## Rides to the top; `press`: on which floors he presses CLOSE as soon as it does something.
func ride(press: Array) -> Dictionary:
	var out := {"men": 0, "floors": 0, "unseen": 0}      # unseen: doors that opened outside the picture
	var part = Act4.parts["lobby"]
	for f in ["f4", "f8", "f12", "f20", "f27"]:
		if f in press:
			await until(func(): return absf(part._ride.level - int(f.substr(1))) < 0.01, 1600)      # he waits at the button
			await put(620, 236)
		if not await until(func(): return part._ajar, 1600):
			check(false, "the door opens on " + f)
			return out
		out.floors += 1
		if not f in press:
			await frames(40)
		if nico().position.x > 320.0 and room().cam_right() < 890.0:
			out.unseen += 1
		if f in press:
			await use("lift_button")
			check(await until(func(): return part._shut, 60), "CLOSE shuts it on " + f)
		else:
			await until(func(): return not part._ajar, 400)
		out.men += came(f)
		await clear_wave(f, 600) if room().active_waves.has(f) else await frames(2)
	return out

func at_lift(opts: Dictionary = {}) -> void:
	await fresh("up_lift", "door:lobby", ["a4_cake_done", "a4_bell_out", "a4_lobby_clear"], opts)
	check(await until(func(): return has("a4_lift_ride"), 100), "the pianist")
	check(await quiet_moment(1800), "and his three lines")

func arrived() -> void:
	check(await until(func(): return has("a4_lift_done"), 900), "Floor 31")
	clean("Floor 31")
	check(not room().exits_locked, "both doors open")
	check(await until(func(): return heard("lift_31"), 900), "you didn't finish it")

func _lift() -> void:
	await at_lift({"level": 30})
	check(room().exits_locked, "not between floors")
	await put(870, 224)
	check(room().door_at(nico()).is_empty(), "no word of Floor 31 before it is there")
	await put(620, 236)
	await use("lift_button")
	check(not Act4.parts["lobby"]._shut and not room().cutscene, "between two floors the button is something to read")
	var r := await ride([])
	check(r.men == 14, "slow hands meet fourteen: %d" % r.men)
	check(r.unseen == 0, "the picture takes in every door that opens")
	check(room().cam_focus < 0.0, "and lets go of it afterwards")
	check(heard("lift_f4") and heard("lift_hint") and heard("lift_f27"), "he calls the floors and explains the button")
	check(not heard("lift_brisk") and not heard("lift_shut_1"), "nobody was shut out")
	await arrived()
	await put(npc("walter").position.x + 26.0, npc("walter").position.y + 14.0)
	await tap("interact")
	check(await until(func(): return w.dialogue.active and in_the_box("Up or down, sir?"), 200), "the pianist answers whoever speaks to him")
	check(await quiet_moment(900), "and goes on playing")
	await put(870, 224)
	check(room().door_at(nico()).get("id", "") == "archive", "Floor 31, the gate is open")
	act("move_up", true)
	await until(func(): return room() != null and room().room_id == "up_archive", 300)
	act("move_up", false)
	check(room().room_id == "up_archive", "on to Records")

func _brisk() -> void:
	await at_lift({"level": 30})
	var r := await ride(["f4", "f8", "f12", "f20", "f27"])
	check(r.men <= 5 and r.floors == 5, "quick hands meet five or fewer: %d" % r.men)
	check(heard("lift_shut_1") and heard("lift_shut_2"), "they take the next one")
	check(heard("lift_brisk") == (r.men < 5), "very brisk, when nobody got in at all")
	await frames(40)
	check(npc("desk") == null, "nobody is left standing in the doorway")
	await arrived()
	# hit while his finger is on it: the door stays open
	await fresh("up_lift", "door:lobby", ["a4_cake_done", "a4_bell_out", "a4_lobby_clear", "a4_lift_ride"])
	await until(func(): return Act4.parts["lobby"]._ajar, 900)
	await put(620, 236)
	use("lift_button")
	await frames(8)
	nico().take_damage_and_react(room().hazard_actor, {"kb": 40, "hitstun": 30}, 0.0, 1, false)
	await frames(40)
	check(not Act4.parts["lobby"]._shut, "a blow takes his finger off the button")

func _liftretry() -> void:
	await at_lift()
	await until(func(): return came("f4") == 2, 1200)
	await clear_wave("f4")
	await until(func(): return came("f8") >= 1, 1200)
	await lose()
	men = {}
	check(room().room_id == "up_lift" and nico().position.x < 130 and not has("a4_lift_done"), "the ride begins again at the bottom")
	check(await until(func(): return came("f4") >= 1, 700), "at the fourth floor, and without the talk")
	await close_and_load()
	men = {}
	check(await until(func(): return came("f4") >= 1, 900), "closed on the way: the same")
	clean("a new ride")

func _liftdown() -> void:
	said = {}
	await start("up_lift", "door:archive", "a4_tell", ["-a4_told"])
	check(await until(func(): return room().cutscene, 60), "down, sir?")
	var n := 0
	while room().cutscene and n < 900:
		await frames(1)
		n += 1
	check(n > 240 and n < 420, "about five seconds of lift music: %.1f" % (n / 60.0))
	check(heard("a4_lift_down"), "he can play quicker")
	clean("down")
	check(absf(Audio._active_music.pitch_scale - 2.0) < 0.01 or not Audio._active_music.playing, "and he does")
	await walk(80, 900, true)
	check(await until(func(): return room() != null and room().room_id == "up_lobby", 200), "a running man goes straight through the door")
	check(enemies().is_empty() and not room().exits_locked, "nobody stands in his way")
	# back into it by mistake: nothing happens, he can leave again
	await start("up_lift", "door:lobby", "a4_tell", ["-a4_told"])
	await frames(90)
	check(not room().cutscene and not room().exits_locked, "from the wrong side the lift just stands there")

func _strong() -> void:
	for o in [{"ng": 2, "level": 30}, {"relaxed": true}]:
		await at_line(o)
		await frames(20)
		var kept := enemies().filter(func(e): return [790.0, 1108.0, 1288.0].any(func(x): return absf(e.position.x - x) < 4.0)).size()
		check(kept >= 2, "whoever stood there politely is one of the line: %d %s" % [kept, o])
		await frames(120)
		kill_all()
		await until(func(): return has("a4_bell_out"), 300)
		for i in 12:
			kill_all()
			await frames(20)
		check(await until(func(): return came("tuck1") >= 3, 2400), "Tuck comes %s" % [o])
		check(enemies().filter(func(e): return e.wave_id == "tuck1" and absf(e.position.y - 280.0) < 14.0 and e.position.x < 1170.0).size() >= 3, "with both his men %s" % [o])
		await quiet_moment(300)
		await clear_wave("tuck1")
		check(await until(func(): return has("a4_lobby_clear"), 300), "and goes %s" % [o])
	await at_lift({"ng": 2, "level": 30})
	var r := await ride(["f8"])
	check(r.men >= 14, "New Game+: one more a floor: %d" % r.men)
	check(came("f8") == 0 and heard("lift_brisk"), "and quick hands leave them all outside")
	await arrived()
