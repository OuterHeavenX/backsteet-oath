extends "res://tests/act4_base.gd"
## Act IV, the strike crew, the lights and the antenna (scripts/act4/crew.gd): from the hiring at the arch to Rook's call.

const PARTS := ["hiring", "hiring_lost", "hiring_closed", "lights", "tess_helps", "switched_off", "one_minute", "lights_lost",
	"lights_closed", "other_side", "blows", "antenna", "skipped", "call", "alone", "wheel", "hard_ways",
	"punch_alone", "kick_alone"]
const FAIR := ["a4_tonight_seen"]
const LIGHTS := ["a4_tonight_seen", "a4_crew_done"]

func part() -> Act4Part:
	return Act4.parts["crew"]

func men(id: String = "strike_man") -> Array:
	return room().npcs.filter(func(n): return is_instance_valid(n) and n.npc_id == id)

func timer() -> String:
	return w.hud.timer_label.text

func toasts() -> Array:
	return w.hud.toast_box.get_children().map(func(p): return p.get_child(0).text)

func lit() -> Array:
	return [1, 2, 3].filter(func(n): return GameState.has_flag("a4_brk%d" % n))

func due() -> int:
	return int(part().job.get("due", 0))

## What is going on, for a check that failed.
func where() -> String:
	var foes := enemies().map(func(e): return "%s %s hp%d (%d,%d) %s" % [e.enemy_id, e.wave_id, e.hp, e.position.x, e.position.y, e.state])
	return "lit %s due %d active %s queue %d dropping %d stopped %s tess %s cutscene %s busy %s sim %s foes %s" % [lit(), due(),
		room().active_waves.keys(), room().wave_queue.size(), room().dropping, part().job.get("stopped", {}), part().job.get("tess", "-"),
		room().cutscene, Story.busy, w.is_sim_paused(), foes]

## Fells everybody who still stands. (kill_all() in quick succession keeps them falling, and nobody is ever down.)
func fell_all() -> void:
	for e in enemies():
		if e.hp > 0:
			e.hp = 0
			e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

func hit(e: Enemy) -> void:
	e.take_damage_and_react(nico(), {"kb": 40}, 3.0, 1, false)

## Stands in front of breaker `n` and throws it with ACTION. (Somebody who has just been hit throws nothing: then once more.)
func throw(n: int) -> void:
	for k in 4:
		await until(func(): return nico().state in ["idle", "walk", "run"], 120)
		await put(part().BOXES[n - 1], 232.0)
		await tap("interact")
		await frames(2)
		if lit().has(n):
			return

func crew_at_the_arch(flags: Array = [], opts: Dictionary = {}) -> void:
	await start("bw_steps", "east", "a4_fair", flags, opts)

func to_the_lights(flags: Array = LIGHTS, spawn: String = "east", opts: Dictionary = {}) -> void:
	await start("bw_midway", spawn, "a4_fair", flags, opts)

# ---------------------------------------------------------------- the hiring
func _hiring() -> void:
	await crew_at_the_arch()
	await frames(50)
	check(GameState.has_flag("a4_tonight_seen") and w.hud.card.visible, "hiring: the card TONIGHT")
	check(men().size() == 4 and enemies().is_empty(), "hiring: four men wait at the arch, nobody fights yet (%d)" % men().size())
	check(Audio.current_music() == "", "hiring: surf, no music (%s)" % Audio.current_music())
	await walk(1165)
	await until(func(): return enemies().size() == 4, 200)
	await frames(3)
	check(enemies().size() == 4 and men().is_empty(), "hiring: the four fight now, nobody stands there twice (%d, %d)" % [enemies().size(), men().size()])
	check(enemies().all(func(e): return e.display_name == "Strike Crew" and e.position.x < 1100), "hiring: they stand where they stood")
	check(room().exits_locked and room().lock_reason == "Otto is talking to them.", "hiring: the ways out are shut (%s)" % room().lock_reason)
	check(Audio.current_music() == "", "hiring: still no music before the first blow")
	hit(enemies()[0])
	await frames(5)
	check(Audio.current_music() == "boardwalk", "hiring: the first blow starts the music (%s)" % Audio.current_music())
	await until(func(): return npc("otto") != null and timer() != "", 400)
	check(timer() == "HIRED 0/4", "hiring: HIRED 0/4 (%s)" % timer())
	check(nico().control_enabled and not room().cutscene, "hiring: Nico keeps his hands")
	var foes := enemies()
	foes[1].hp = 0
	foes[1].take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	await until(func(): return men().size() == 1, 400)
	check(men().size() == 1 and enemies().size() == 3, "hiring: he gets up as a neighbour")
	check(not men()[0].is_hittable() and men()[0].held == "", "hiring: without his iron, and nobody can hit him")
	await until(func(): return timer() == "HIRED 1/4", 1200)
	check(timer() == "HIRED 1/4", "hiring: the first is hired (%s)" % timer())
	await until(func(): return men()[0].z > 30.0, 900)
	check(men()[0].z > 30.0 and men()[0].z < 40.0, "hiring: and climbs up the arch, not to the top of the ladder (%.0f)" % men()[0].z)
	check(men()[0].facing == (1 if men()[0].position.x < 971.0 else -1), "hiring: his face to the arch")
	await until(func(): return men()[0].anim == "hammer", 200)
	check(men()[0].anim == "hammer", "hiring: and nails (%s)" % men()[0].anim)
	fell_all()
	await until(func(): return GameState.has_flag("a4_crew_done"), 400)
	check(GameState.has_flag("a4_crew_done"), "hiring: all are down, that is written down at once")
	check(room().exits_locked, "hiring: Otto is still talking to them")
	check(not "The way is clear." in toasts(), "hiring: and nobody says the way is clear")
	await until(func(): return timer() == "HIRED 3/4", 1500)
	check(men().size() == 4, "hiring: four neighbours (%d)" % men().size())
	await until(func(): return room().cutscene, 1500)
	check(await quiet_moment(2400), "hiring: the talk ends by itself")
	check(not room().exits_locked and timer() == "", "hiring: exits open, no counter left")
	check(npc("otto") == null and men().size() == 4 and men().all(func(n): return n.z > 30.0), "hiring: Otto has gone ahead, four men on ladders")
	check(nico().control_enabled and absf(nico().position.x - 1010) < 30, "hiring: control back, he stands before the arch (%d)" % nico().position.x)
	check(GameState.stage == "a4_fair", "hiring: stage as before")
	# and again: they are at work, nobody fights
	await start("bw_steps", "west", "a4_fair", LIGHTS)
	await walk(700)
	await frames(100)
	check(enemies().is_empty() and men().size() == 4 and not room().exits_locked, "hiring: later they only hammer")
	await start("bw_midway", "east", "a4_fair", LIGHTS)
	check(npc("otto") != null and absf(npc("otto").position.x - 1700) < 2, "hiring: Otto stands on the Midway")

func _hiring_lost() -> void:
	await crew_at_the_arch(FAIR)
	await walk(1165)
	await until(func(): return enemies().size() == 4, 200)
	var one: Enemy = enemies()[0]
	one.hp = 0
	one.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	await until(func(): return timer() == "HIRED 1/4", 1500)
	await lose()
	await frames(20)
	check(room().room_id == "bw_steps" and men().size() == 4 and enemies().is_empty(), "lost: they wait again (%d)" % men().size())
	check(timer() == "" and not GameState.has_flag("a4_crew_done") and not room().exits_locked, "lost: nothing is left of the first try")
	await walk(1165)
	await until(func(): return enemies().size() == 4, 300)
	check(enemies().size() == 4, "lost: the same four")
	fell_all()
	await until(func(): return GameState.has_flag("a4_crew_done"), 600)
	await until(func(): return room().cutscene, 2400)
	check(await quiet_moment(2400), "lost: the second try leads to the end")
	check(not room().exits_locked, "lost: exits open")

func _hiring_closed() -> void:
	await crew_at_the_arch(FAIR)
	await walk(1165)
	await until(func(): return enemies().size() == 4, 200)
	await frames(30)
	fell_all()
	await until(func(): return GameState.has_flag("a4_crew_done"), 600)
	await frames(30)
	await close_and_load()
	await frames(60)
	check(GameState.has_flag("a4_crew_done") and enemies().is_empty() and men().size() == 4, "closed: they are hired")
	check(not room().exits_locked and nico().control_enabled, "closed: and the way is free")
	await walk(-20)
	await until(func(): return room() != null and room().room_id == "bw_midway", 600)
	check(room().room_id == "bw_midway", "closed: he gets to the Midway (%s, x %d)" % [room().room_id, nico().position.x])
	await frames(20)
	await close_and_load()
	check(room().room_id == "bw_midway" and npc("tess") != null, "closed: Tess waits there")

# ---------------------------------------------------------------- the lights
func _lights() -> void:
	await to_the_lights()
	part().defeat(room(), true)
	check(part().again, "lights: who gets up here in the middle of the lights is not greeted again")
	GameState.stage = "a4_pier"
	part().defeat(room(), true)
	check(not part().again, "lights: who fell here on the first evening is")
	GameState.stage = "a4_fair"
	check(npc("tess") != null and npc("strand_barker") != null, "lights: Tess and the Strands are there")
	await walk(1830)
	await frames(10)
	check(room().exits_locked and room().lock_reason == "Get the lights on!", "lights: locked (%s)" % room().lock_reason)
	check(nico().control_enabled, "lights: nobody loses control")
	await until(func(): return due() == 1, 600)
	check(due() == 1 and timer() == "LIGHTS 0/3", "lights: the first breaker glows (%s)" % timer())
	check(room().batter == npc("tess"), "lights: Tess fights along")
	await throw(1)
	await frames(5)
	check(lit() == [1] and timer() == "LIGHTS 1/3", "lights: ACTION throws it (%s)" % str(lit()))
	check(due() == 0, "lights: nothing glows until the doorman is stopped")
	await until(func(): return part().job.man.has(1), 600)
	var man: Enemy = part().job.man.get(1)
	check(man != null and not man.errand.is_empty(), "lights: one of them has an errand")
	await until(func(): return room().on_screen(man, 0), 600)
	hit(man)
	await frames(4)
	check(man.errand.is_empty() and due() == 2, "lights: one hit, and the next breaker glows (%d)" % due())
	# the second with a blow, the men of the first wave are still there
	await put(1096, 232)
	nico().facing = -1
	await tap("punch")
	await frames(20)
	check(lit() == [1, 2], "lights: a PUNCH throws the second (%s)" % str(lit()))
	await until(func(): return part().job.man.has(2), 900)
	if part().job.man.has(2):
		hit(part().job.man[2])
	await frames(4)
	check(due() == 3, "lights: the third glows (%d)" % due())
	await put(636, 232)
	nico().facing = 1
	await tap("kick")
	await frames(30)
	check(lit() == [1, 2, 3], "lights: a KICK throws the third (%s)" % str(lit()))
	check(not GameState.has_flag("a4_lights_done"), "lights: but the men are still there")
	for i in 60:
		fell_all()
		await frames(15)
		if GameState.has_flag("a4_lights_done"):
			break
	check(GameState.has_flag("a4_lights_done"), "lights: all lit, all down: " + where())
	var old := room()
	await until(func(): return room() != null and room() != old, 900)
	await frames(8)
	check(room().room_id == "bw_midway" and Story.busy, "lights: the same place again, open")
	await until(func(): return GameState.stage == "a4_date" and w.dialogue.active, 900)
	check(GameState.stage == "a4_date", "lights: without a cut to the antenna (%s)" % GameState.stage)
	check(await quiet_moment(3600), "lights: and the scene ends")
	_after_the_antenna("lights")

func _after_the_antenna(n: String) -> void:
	check(GameState.stage == "a4_date" and GameState.has_flag("a4_lights_done"), "%s: stage a4_date" % n)
	check(not room().exits_locked and not room().cutscene and nico().control_enabled and not Story.busy, "%s: hands and ways are free" % n)
	check(timer() == "" and room().batter == null, "%s: no counter, no batter" % n)
	check(absf(room().vis.darkness - 1.0) < 0.01, "%s: the light is on (%.2f)" % [n, room().vis.darkness])
	check(Audio.current_music() == "fair", "%s: the fair plays (%s)" % [n, Audio.current_music()])
	for id in ["strand_barker", "strand_juggler", "strand_tumbler", "strand_ed", "otto"]:
		check(npc(id) != null, "%s: %s is at his stall" % [n, id])
	check(enemies().is_empty(), "%s: nobody fights" % n)

## Nico only fights: she throws every breaker after ten seconds, and it all comes to its end.
func _tess_helps() -> void:
	await to_the_lights()
	await put(1700)
	await until(func(): return due() == 1, 900)
	var t0 := Engine.get_physics_frames()
	await until(func(): return lit() == [1], 1200)
	var secs := (Engine.get_physics_frames() - t0) / 60.0
	check(lit() == [1] and secs > 9.0 and secs < 16.0, "tess: she throws the first after ten seconds (%.1f)" % secs)
	for i in 400:
		await frames(20)
		fell_all()
		if GameState.has_flag("a4_lights_done"):
			break
	check(GameState.has_flag("a4_lights_done"), "tess: she throws the others too (%s)" % str(lit()))
	await until(func(): return GameState.stage == "a4_date", 1500)
	check(await quiet_moment(3600), "tess: to the end")
	_after_the_antenna("tess")

func _switched_off() -> void:
	await to_the_lights()
	await put(1700)
	await until(func(): return due() == 1, 900)
	await throw(1)
	await put(1850, 330)
	await until(func(): return lit().is_empty(), 1500)
	check(lit().is_empty() and timer() == "LIGHTS 0/3", "off: the doorman puts it out (%s)" % timer())
	await frames(3)
	check(due() == 1, "off: the same breaker glows again")
	await throw(1)
	await frames(3)
	check(lit() == [1], "off: and is thrown again")
	var man = part().job.man.get(1)
	check(is_instance_valid(man) and not man.errand.is_empty(), "off: nobody has touched him, he goes back to it")
	check(room().active_waves.has("l1") and enemies().size() <= 3, "off: no second wave for that (%d)" % enemies().size())
	fell_all()
	await until(func(): return due() == 2, 300)
	check(due() == 2, "off: with him down the next one glows")
	await throw(2)
	await put(1850, 330)
	await until(func(): return lit() == [1], 1800)
	check(lit() == [1] and timer() == "LIGHTS 1/3", "off: the second has a doorman of its own, and the first stays lit (%s)" % where())

func _one_minute() -> void:
	await to_the_lights(LIGHTS + ["a4_brk1", "a4_brk2"], "x:1080")
	for i in 60:
		fell_all()
		await frames(15)
		if due() == 3:
			break
	check(due() == 3 and timer() == "LIGHTS 2/3", "minute: two are lit, the third glows (%s)" % timer())
	await throw(3)
	await put(1000, 330)
	var offs := 0
	var was := true
	for i in 6000:
		await frames(1)
		var now: bool = GameState.has_flag("a4_brk3")
		if was and not now:
			offs += 1
		was = now
		if part().job.held:
			break
	check(offs > 0, "minute: he puts it out while nobody stops him (%d times)" % offs)
	check(part().job.held and GameState.has_flag("a4_brk3"), "minute: then Tess has her back against the box, and it is lit")
	await frames(600)
	check(GameState.has_flag("a4_brk3") and absf(npc("tess").position.x - 654) < 20, "minute: nobody gets past her (%d)" % npc("tess").position.x)
	for i in 40:
		fell_all()
		await frames(15)
	check(GameState.has_flag("a4_lights_done"), "minute: the rest is a fight")

func _lights_lost() -> void:
	await to_the_lights()
	await put(1700)
	await until(func(): return due() == 1, 900)
	await throw(1)
	await until(func(): return part().job.man.has(1), 900)
	fell_all()
	await until(func(): return due() == 2, 900)
	await throw(2)
	await until(func(): return enemies().size() > 0, 900)
	await lose()
	await frames(30)
	check(room().room_id == "bw_midway" and absf(nico().position.x - 1080) < 40, "lost: he gets up at the last lit breaker (%d)" % nico().position.x)
	check(lit() == [1, 2], "lost: what was lit is lit (%s)" % str(lit()))
	await until(func(): return timer() != "", 600)
	check(timer() == "LIGHTS 2/3" and room().exits_locked, "lost: it goes on at once (%s)" % timer())
	await until(func(): return enemies().size() > 0, 900)
	check(enemies().size() > 0, "lost: the men of the last stretch come again")
	check(npc("tess").position.distance_to(nico().position) < 160, "lost: Tess is with him")
	for i in 60:
		fell_all()
		await frames(10)
		if due() == 3:
			break
	check(due() == 3, "lost: and then the third glows")
	await lose(true)
	check(room().room_id != "bw_midway" and GameState.stage == "a4_fair", "lost: or he wakes up at home (%s)" % room().room_id)
	check(timer() == "" and not Story.busy, "lost: nothing hangs over from there")
	await start("bw_midway", "east", "a4_fair", LIGHTS + ["a4_brk1", "a4_brk2"])
	await put(1800)
	await until(func(): return timer() != "", 600)
	check(timer() == "LIGHTS 2/3", "lost: when he comes back two are lit (%s)" % timer())

func _lights_closed() -> void:
	await to_the_lights()
	await put(1700)
	await until(func(): return due() == 1, 900)
	await throw(1)
	await until(func(): return enemies().size() > 0, 900)
	await close_and_load()
	await put(1700)
	await frames(60)
	check(lit() == [1] and timer() == "LIGHTS 1/3", "closed: the first is still lit (%s)" % timer())
	for i in 80:
		fell_all()
		await frames(10)
		if due() == 2:
			break
	check(due() == 2, "closed: it goes on with the second (%d)" % due())
	# in the middle of the change of the picture
	GameState.set_flag("a4_brk2")
	GameState.set_flag("a4_brk3")
	GameState.set_flag("a4_lights_done")
	w.autosave()
	await close_and_load()
	await until(func(): return GameState.stage == "a4_date", 900)
	check(GameState.stage == "a4_date", "closed: the open fair begins by itself")
	await until(func(): return w.dialogue.active, 1200)
	await close_and_load()
	await frames(90)
	check(await quiet_moment(900), "closed: after her first word it is ten o'clock")
	_after_the_antenna("closed")

func _other_side() -> void:
	await to_the_lights(LIGHTS, "door:ladder")
	await frames(40)
	check(room().exits_locked, "side: it begins wherever he comes in")
	await until(func(): return due() == 1, 1500)
	check(due() == 1 and npc("tess").position.distance_to(nico().position) < 200, "side: Tess has run to meet him (%d)" % npc("tess").position.x)
	await tap("interact")
	check(lit().is_empty(), "side: only the glowing breaker can be thrown")
	await to_the_lights(["a4_tonight_seen"], "east")
	await walk(1500)
	await frames(60)
	check(not room().exits_locked and due() == 0, "side: without the crew nobody starts the lights")

## PUNCH alone and KICK alone reach the box from where one stands to hit it.
func _blows() -> void:
	for b in ["punch", "kick"]:
		for y in [226.0, 236.0]:
			await to_the_lights()
			await put(1700)
			await until(func(): return due() == 1, 900)
			await put(1543, y)
			nico().facing = 1
			await tap(b)
			await frames(24)
			check(lit() == [1], "blows: %s from y %d" % [b, int(y)])
	var box: Prop = part()._box(room(), 1)
	check(not box.is_hittable(), "blows: a lit breaker is no target")

# ---------------------------------------------------------------- the antenna, the call, the walk
func _antenna() -> void:
	await start("bw_midway", "east", "a4_fair", LIGHTS + ["a4_brk1", "a4_brk2", "a4_brk3", "a4_lights_done"])
	await until(func(): return w.dialogue.active, 1500)
	check(GameState.stage == "a4_date", "antenna: the stage is set before the first word")
	check(absf(nico().position.x - 700) < 3 and absf(npc("tess").position.x - 660) < 3, "antenna: both stand at the pole")
	check(nico().position.y <= 252.0 and npc("tess").position.y <= 252.0, "antenna: above the box their words are in")
	check(await quiet_moment(3600), "antenna: it ends")
	_after_the_antenna("antenna")
	await until(func(): return npc("tess") == null, 900)
	check(npc("tess") == null, "antenna: she has gone west")
	check(nico().scripted_anim in ["", "stroll"], "antenna: no pose is left (%s)" % nico().scripted_anim)

## Every box skipped in the moment it opens: everybody ends up where they belong all the same.
func _skipped() -> void:
	auto_dialogue = false
	await crew_at_the_arch(FAIR)
	await walk(1165)
	await until(func(): return enemies().size() == 4, 200)
	fell_all()
	await until(func(): return w.dialogue.active, 3000)
	w.dialogue._end()
	check(await quiet_moment(900), "skipped: the hiring ends")
	check(not room().exits_locked and nico().control_enabled and npc("otto") == null and nico().scripted_anim == "", "skipped: the way is free")
	await start("bw_midway", "east", "a4_fair", LIGHTS + ["a4_brk1", "a4_brk2", "a4_brk3", "a4_lights_done"])
	await until(func(): return w.dialogue.active, 1500)
	w.dialogue._end()
	check(await quiet_moment(900), "skipped: the antenna ends")
	_after_the_antenna("skipped")
	await walk(740, 300)
	check(part().tape and str(nico().calm.get("pose", "")) == "stroll", "skipped: he strolls, and Rook rings")
	auto_dialogue = true

func _call() -> void:
	await start("bw_midway", "x:700", "a4_date", LIGHTS)
	await frames(120)
	check(not part().tape, "call: it waits for his first step")
	act("move_right", true)
	await frames(30)
	check(part().tape and nico().control_enabled, "call: then Rook rings, and Nico walks on")
	var x0 := nico().position.x
	await frames(120)
	var pace := (nico().position.x - x0) / 2.0
	check(pace > 35.0 and pace < 60.0, "call: he strolls (%.0f a second)" % pace)
	act("move_right", false)
	await put(1900)
	act("move_right", true)
	await until(func(): return room() != null and room().room_id == "bw_steps", 400)
	act("move_right", false)
	await frames(60)
	check(part().tape, "call: the tape goes on on the Steps")
	check(nico().calm.is_empty(), "call: where he may run")
	await put(300)
	await until(func(): return GameState.has_flag("a4_call_heard"), 2200)
	check(GameState.has_flag("a4_call_heard") and not part().tape, "call: to its last word")
	await start("bw_midway", "x:700", "a4_date", LIGHTS + ["a4_call_heard"])
	await walk(760)
	await frames(60)
	check(not part().tape and nico().calm.is_empty(), "call: once only")
	# the stalls answer while he strolls, and he may go in to Pepper: the tape goes on in there
	await start("bw_midway", "x:900", "a4_date", LIGHTS)
	await walk(925)
	await frames(10)
	await put(930, 232)
	await tap("interact")
	check(Act4Part.short("a4_harold") in toasts(), "call: ACTION on a stall while he strolls (%s)" % str(toasts()))
	check(await until(func(): return cards().has("NOT WITHOUT HER."), 200), "call: and Harold prints what they all say (%s)" % str(cards()))
	await put(760, 220)
	act("move_up", true)
	await until(func(): return room() != null and room().room_id == "int_taffy", 200)
	act("move_up", false)
	await frames(60)
	check(room().room_id == "int_taffy" and part().tape, "call: it is heard in the taffy kitchen too (%s)" % room().room_id)
	# he goes home in the middle of it
	await start("bw_midway", "x:700", "a4_date", LIGHTS)
	act("move_right", true)
	await frames(200)
	act("move_right", false)
	check(part().tape, "call: a second tape")
	await close_and_load()
	await frames(30)
	check(not part().tape and not GameState.has_flag("a4_call_heard"), "call: closed in the middle, it will begin again")

func _alone() -> void:
	await start("bw_midway", "x:700", "a4_date", LIGHTS + ["a4_call_heard"])
	var heard := {}
	act("move_right", true)
	for i in 1500:
		await frames(1)
		if room() == null or room().room_id != "bw_midway":
			break
		for b in room().bubbles:
			if is_instance_valid(b) and b.who is NPC:
				heard[b.who.npc_id] = true
	act("move_right", false)
	for id in ["pepper", "strand_juggler", "strand_tumbler", "otto"]:
		check(heard.has(id), "alone: %s has seen that there is one of him" % id)
	await until(func(): return room() != null and room().room_id == "bw_steps", 300)
	check(room().room_id == "bw_steps", "alone: and he comes to the Steps")
	await start("bw_midway", "x:700", "a4_date", LIGHTS + ["a4_call_heard", "a4_arch_done"])
	await walk(900)
	check(npc("pepper") == null, "alone: with Tess nobody says that")

func _wheel() -> void:
	part().climb_until = Time.get_ticks_msec() + 60000
	await start("bw_wheel", "east", "a4_date", LIGHTS)
	check(npc("tess") != null and npc("tess").z > 20, "wheel: she climbs")
	await until(func(): return npc("tess") == null, 1200)
	check(npc("tess") == null and nico().control_enabled, "wheel: out of sight")
	part().climb_until = 0
	await start("bw_wheel", "east", "a4_date", LIGHTS)
	check(npc("tess") == null, "wheel: later nobody is there")

## Relaxed and New Game+: the same way through.
func _hard_ways() -> void:
	for o in [{"relaxed": true}, {"ng": 3, "level": 30}]:
		var n := "relaxed" if o.has("relaxed") else "ng+"
		await crew_at_the_arch(FAIR, o)
		await walk(1165)
		await until(func(): return enemies().size() == 4, 200)
		check(enemies().size() == 4, "%s: four men (%d)" % [n, enemies().size()])
		await frames(200)
		fell_all()
		await until(func(): return GameState.has_flag("a4_crew_done"), 900)
		await until(func(): return room().cutscene, 2400)
		check(await quiet_moment(2400), "%s: hired" % n)
		await to_the_lights(LIGHTS, "east", o)
		await put(1700)
		await until(func(): return due() == 1, 900)
		for i in 500:
			await frames(12)
			fell_all()
			if due() > 0:
				await throw(due())
			if GameState.has_flag("a4_lights_done"):
				break
		check(GameState.has_flag("a4_lights_done"), "%s: the lights are on: %s" % [n, where()])
		await until(func(): return GameState.stage == "a4_date", 1500)
		check(await quiet_moment(3600), "%s: the fair is open" % n)

# ---------------------------------------------------------------- one button
## A very plain player: he walks up to the nearest of them and uses one button, he never throws a breaker and never guards.
## Returns how long it took in seconds and how many of his own lives that would have cost him.
func plain_fight(button: String, done: Callable, limit: float) -> Array:
	var lost := [0]
	var hurt := func(_a, d): lost[0] += d
	nico().damaged.connect(hurt)
	var life := float(nico().max_hp)
	var held := {}
	var t := 0
	while t < limit * 60.0 and not done.call():
		var want := {}
		var e: Enemy = null
		for f in enemies():
			if f.hp > 0 and (e == null or f.position.distance_to(nico().position) < e.position.distance_to(nico().position)):
				e = f
		if e != null and nico().control_enabled:
			var d := e.position - nico().position
			if absf(d.y) > 6.0:
				want["move_down" if d.y > 0 else "move_up"] = true
			if absf(d.x) > 28.0:
				want["move_right" if d.x > 0 else "move_left"] = true
			elif absf(d.y) <= 10.0:
				nico().facing = 1 if d.x > 0 else -1
				if t % 9 == 0:
					want[button] = true
		for a in ["move_left", "move_right", "move_up", "move_down", button]:
			if want.has(a) != held.has(a):
				act(a, want.has(a))
		held = want
		await frames(1)
		t += 1
	hands_off()
	return [t / 60.0, lost[0] / maxf(life, 1.0)]

func one_button(button: String, level: int) -> void:
	await crew_at_the_arch(FAIR, {"level": level})
	await walk(1165)
	await until(func(): return enemies().size() == 4, 200)
	var r := await plain_fight(button, func(): return GameState.has_flag("a4_crew_done"), 150.0)
	print("NOTE: %s, level %d: the crew in %.0f s, %.1f lives" % [button, level, r[0], r[1]])
	check(GameState.has_flag("a4_crew_done"), "%s alone, level %d: the crew" % [button, level])
	await to_the_lights(LIGHTS, "east", {"level": level})
	await walk(1830)
	r = await plain_fight(button, func(): return GameState.has_flag("a4_lights_done"), 300.0)
	print("NOTE: %s, level %d: the lights in %.0f s, %.1f lives; %s" % [button, level, r[0], r[1], where()])
	check(GameState.has_flag("a4_lights_done"), "%s alone, level %d: the lights" % [button, level])

func _punch_alone() -> void:
	await one_button("punch", 14)
	await one_button("punch", 24)

func _kick_alone() -> void:
	await one_button("kick", 14)

## What stands on the cards that are held up in front of the picture.
func cards() -> Array:
	var out := []
	for c in room().find_children("*", "Control", true, false):
		if "words" in c:
			out.append(str(c.words))
		elif c is Label:
			out.append(c.text)
	return out
