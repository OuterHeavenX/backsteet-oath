extends "res://tests/act4_base.gd"
## Act IV, the stalls of the fair: Milk Bottle Alley on the way of the evening, the high striker and the duck pond beside it.
## The bottles are played by three pairs of hands: a normal one, a clumsy one and one that does nothing. All of them come to
## the end, and the suite notes how long each of them takes.

const PARTS := ["normal", "clumsy", "idle", "relaxed", "watch", "leave", "closed", "from_west", "live", "hands", "striker", "lever", "striker_away",
	"ducks", "ducks_miss", "alone", "gabby", "sunrise", "after", "companion", "new_game_plus", "skipped"]
const DATE := ["a4_arch_done", "a4_booth_done"]
const Painted := preload("res://scripts/act4/stall_things.gd")

func stalls() -> Node:
	return Act4.parts.stalls

func playing() -> Act4Stall:
	return Act4Stall.now if Act4Stall.playing(room()) else null

func evening(at: String = "x:640", more: Array = [], opts: Dictionary = {}) -> void:
	await start("bw_midway", at, "a4_date", DATE + more, opts)
	await quiet_moment()

func dollars() -> int:
	return GameState.cash

func since(t0: int) -> float:
	return (Engine.get_physics_frames() - t0) / 60.0

## Boxes are tapped away until the stall is being played (or `max_frames` are over).
func into_play(max_frames: int = 900) -> bool:
	return await until(func(): return playing() != null and playing().t > 2, max_frames)

func push(dir: String, ticks: int) -> void:
	act(dir, true)
	await frames(ticks)
	act(dir, false)
	await frames(2)

## One pair of hands at the bottles until the round is over. "normal": sees 0.35 s late where she has gone, waits until she is set and
## throws, then takes a breath. "clumsy": pushes and throws whenever it likes. "idle": nothing.
func bat(kind: String) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var see := 0
	var rest := 0
	var stop := -1
	while playing():
		var s := playing()
		var b: Dictionary = stalls().plate
		rest -= 1
		match kind:
			"normal":
				if b.stops != stop:
					stop = b.stops
					see = 21
				see -= 1
				if see > 0:
					await frames(1)
				elif s.lane != b.lane:
					await push("move_down" if b.lane > s.lane else "move_up", 6)
				elif b.set > 18 and rest <= 0 and s.standing:
					await tap("punch")
					rest = rng.randi_range(24, 50)
				else:
					await frames(1)
			"clumsy":
				if rest <= 0:
					rest = rng.randi_range(18, 60)
					if rng.randf() < 0.45:
						await push(["move_up", "move_down"][rng.randi() % 2], rng.randi_range(3, 34))
					else:
						await tap(["punch", "kick", "interact"][rng.randi() % 3])
				else:
					await frames(1)
			_:
				await frames(1)

## What has to be true after the bottles, however they went.
func prize_given(n: String) -> void:
	check(has_flag("a4_bottles_done"), "%s: the bottles are done" % n)
	check("walrus_plush" in GameState.gear, "%s: he has the walrus" % n)
	check(nico().rest_pose == "hold_prize", "%s: he holds it" % n)
	# on the evening of the fair he strolls and she walks beside him (date.gd); any other time neither
	check((nico().calm.is_empty() or nico().calm.get("date", false)) and nico().held == "", "%s: his hands are his own again (%s)" % [n, nico().held])
	check(not Story.busy and not room().cutscene and Act4Stall.now == null, "%s: nothing is left running" % n)
	check(w.hud.timer_label.text == "", "%s: the count is off the screen" % n)
	var t := npc("tess")
	check(t != null and t.mode in ["follow", "beside"] and t.held == "", "%s: Tess walks beside him without the bat (%s)" % [n, t.mode if t else "gone"])

func has_flag(f: String) -> bool:
	return GameState.has_flag(f)

## From the first step to the prize with these hands. Returns the round as it stood at its end.
func bottles(kind: String) -> Dictionary:
	var t0 := Engine.get_physics_frames()
	act("move_left", true)
	var out := {}
	if not await into_play():
		check(false, "%s: the stall begins" % kind)
		act("move_left", false)
		return out
	act("move_left", false)
	var t1 := Engine.get_physics_frames()
	var s := playing()
	await bat(kind)
	out = {"why": s.why, "hits": s.hits, "misses": s.misses, "play": since(t1), "left": s.left, "stops": stalls().plate.stops}
	check(await quiet_moment(), "%s: it comes to an end" % kind)
	out["all"] = since(t0)
	print("NOTE bottles, %s hands: %s, %d strikes, %d strays, %d stops, played %.1f s, with everything %.1f s" % [kind, out.why, out.hits, out.misses, out.stops, out.play, out.all])
	await frames(10)
	prize_given(kind)
	return out

# ================================================================ the bottles
func _normal() -> void:
	await evening()
	var money := dollars()
	var r := await bottles("normal")
	check(r.get("why") == "won", "normal: ten strikes (%s, %s)" % [r.get("why"), r.get("hits")])
	check(dollars() == money + 10, "normal: ten dollars (%d)" % (dollars() - money))
	check(float(r.get("play", 99)) < 34.0, "normal: before the clock runs out (%.1f)" % float(r.get("play", 99)))
	var racks_left := room().world_node.get_children().filter(func(c): return c.get_script() != null and "plates" in c)
	await frames(40)
	racks_left = racks_left.filter(func(c): return is_instance_valid(c) and not c.is_queued_for_deletion())
	check(racks_left.is_empty(), "normal: the racks are folded away (%d)" % racks_left.size())
	# the walrus goes with him into the next room, and the evening goes on
	act("move_left", true)
	await until(func(): return room() != null and room().room_id == "bw_carousel", 1500)
	act("move_left", false)
	await frames(20)
	check(room().room_id == "bw_carousel" and nico().rest_pose == "hold_prize", "normal: he carries it there too (%s, %s, %s)" % [room().room_id, nico().rest_pose, GameState.stage])

func _clumsy() -> void:
	await evening()
	var r := await bottles("clumsy")
	check(r.get("why") in ["won", "time"], "clumsy: to the end (%s)" % r.get("why"))

func _idle() -> void:
	await evening()
	var money := dollars()
	var r := await bottles("idle")
	check(r.get("why") == "time" and r.get("hits") == 0, "idle: the clock ends it (%s)" % r.get("why"))
	check(float(r.get("play", 0)) > 34.0 and float(r.get("play", 0)) < 42.0, "idle: 35 seconds and a few to begin (%.1f)" % float(r.get("play", 0)))
	check(absi(int(r.get("stops", 0)) - 16) <= 1, "idle: sixteen stops (%s)" % r.get("stops"))
	check(dollars() == money, "idle: no strikes, no money")

func _relaxed() -> void:
	await evening("x:640", [], {"relaxed": true})
	act("move_left", true)
	check(await into_play(), "relaxed: begins")
	act("move_left", false)
	var s := playing()
	check(s.goal == 7 and s.left > 44 * 60, "relaxed: seven strikes in 45 seconds (%d, %d)" % [s.goal, s.left])
	check(w.hud.timer_label.text == "STRIKES 0/7", "relaxed: the screen says so (%s)" % w.hud.timer_label.text)
	await bat("normal")
	check(s.why == "won" and s.hits == 7, "relaxed: won with seven (%s %d)" % [s.why, s.hits])
	await quiet_moment()
	prize_given("relaxed")

func _watch() -> void:
	await evening()
	answer = 1
	var t0 := Engine.get_physics_frames()
	var money := dollars()
	act("move_left", true)
	var said := {}
	var empty := false
	var both := 0                # ticks with one walrus on its way to him and another one in his arms
	for i in 2400:
		await frames(1)
		if nico().rest_pose == "hold_prize" and room().world_node.get_children().any(func(c): return c is Painted.Plush and not c.is_queued_for_deletion()):
			both += 1
		if room().cutscene:
			act("move_left", false)
		if playing():
			said["play"] = true
		empty = empty or (stalls().racks.size() == 3 and stalls().racks.all(func(r): return is_instance_valid(r) and r.standing() == 0))
		if "walrus_plush" in GameState.gear and not Story.busy and not room().cutscene and i > 60:
			break
	check(not said.has("play"), "watch: he does not have to throw")
	check(empty, "watch: all three racks are empty")
	check(both == 0, "watch: there is only one walrus (%d ticks with two)" % both)
	check(dollars() == money, "watch: no prize money for watching")
	print("NOTE bottles, watched: %.1f s with everything" % since(t0))
	await frames(10)
	prize_given("watch")

## He holds the stick to the side: the ball goes back on the counter, she shows him how it is done, and the walrus is his.
func _leave() -> void:
	await evening()
	act("move_left", true)
	check(await into_play(), "leave: begins")
	# the stick is still held from walking there: that is not yet "I am leaving"
	await frames(60)
	check(playing() != null, "leave: a stick still held from the way there does not end it")
	act("move_left", false)
	await frames(20)
	await tap("punch")
	var s := playing()
	await push("move_right", 30)
	check(playing() != null and nico().position.x > 401.0, "leave: half a second only turns him away (%.0f)" % nico().position.x)
	await frames(12)
	check(playing() != null and nico().position.x == 400.0 and nico().facing == -1, "leave: let go, and he is back")
	act("move_right", true)
	await until(func(): return playing() == null, 90)
	act("move_right", false)
	check(s != null and s.why == "left", "leave: holding the stick to one side is leaving (%s)" % (s.why if s else "?"))
	check(await quiet_moment(), "leave: comes to an end")
	await frames(10)
	prize_given("leave")

## The tab goes away in the middle: nothing was saved, so the stall asks again. After the prize it is over for good.
func _closed() -> void:
	await evening()
	w.autosave()
	act("move_left", true)
	check(await into_play(), "closed: begins")
	act("move_left", false)
	await tap("punch")
	await frames(60)
	await close_and_load()
	check(not has_flag("a4_bottles_done") and Act4Stall.now == null, "closed: as before the stall")
	check(await quiet_moment(), "closed: nothing holds him")
	await bottles("clumsy")
	await close_and_load()
	await frames(30)
	check(has_flag("a4_bottles_done") and "walrus_plush" in GameState.gear and nico().rest_pose == "hold_prize", "closed: done and saved, he still has it")
	await put(480, 280)
	await frames(60)
	check(not Story.busy and not room().cutscene, "closed: it does not begin again")

## From the carousel hall: the line at x 480 is behind him the moment he comes in. Nobody calls him from the other end of the street.
func _from_west() -> void:
	await evening("west")
	await frames(60)
	check(not Story.busy and not room().cutscene, "from_west: nothing begins at the door")
	await put(150, 280)
	act("move_right", true)
	check(await into_play(), "from_west: it begins when he gets to the counter")
	act("move_right", false)
	check(nico().position.distance_to(stalls().MOUND) < 2.0 and nico().facing == -1, "from_west: he stands where one throws")
	await bat("normal")
	await quiet_moment()
	prize_given("from_west")

## While it is played the buttons live and the menu opens, and the clock waits for the menu.
func _live() -> void:
	await evening()
	act("move_left", true)
	check(await into_play(), "live: begins")
	act("move_left", false)
	await tap("punch")
	var s := playing()
	check(not room().cutscene and nico().control_enabled, "live: not a cutscene")
	check(w.can_open_menu(), "live: the menu can be opened")
	check(s.running, "live: the first throw starts the clock")
	await frames(30)
	w.open_pause() if w.has_method("open_pause") else w.toggle_pause()
	await get_tree().create_timer(0.2, true).timeout
	check(get_tree().paused, "live: the menu is open")
	var left := s.left
	await get_tree().create_timer(1.0, true).timeout
	check(absi(s.left - left) <= 1, "live: the clock stands meanwhile (%d)" % (left - s.left))
	w.close_all_menus()
	get_tree().paused = false
	await frames(30)
	check(s.left < left, "live: and goes on afterwards")
	# nothing else begins, and nobody else is spoken to
	await play(func(): await room().talk_to(npc("strand_ed")), 60)
	check(not w.dialogue.active, "live: no other talk in the middle")
	await bat("normal")
	await quiet_moment()
	prize_given("live")

## The rules of a throw: a strike goes through her when she is set, everything else is a stray, and a ball comes back in 21 ticks.
func _hands() -> void:
	await evening()
	await put(520, 280)
	nico().equip_weapon("milk_bottle", 1)
	act("move_left", true)
	check(await into_play(), "hands: begins")
	act("move_left", false)
	check(room().pickups.any(func(p): return is_instance_valid(p) and p.position.x > 460.0), "hands: what he carried lies on the boards")
	await frames(30)
	var s := playing()
	check(nico().held == "baseball", "hands: a ball in his hand")
	await tap("punch")
	check(nico().held == "", "hands: thrown")
	await until(func(): return nico().held == "baseball", 40)
	check(nico().held == "baseball", "hands: the next one")
	await frames(30)
	check(s.hits == 1 and stalls().racks[1].standing() == 5, "hands: through her: a strike and three plates (%d, %d)" % [s.hits, stalls().racks[1].standing()])
	await push("move_up", 4)
	await frames(14)
	check(s.lane == 0 and absf(nico().position.y - 250.0) < 1.0, "hands: up is the next lane (%d %.0f)" % [s.lane, nico().position.y])
	if stalls().plate.lane != 0:
		var was: int = stalls().racks[0].standing()
		await tap("interact")
		await frames(50)
		check(s.misses == 1 and stalls().racks[0].standing() == was - 1, "hands: past her: one plate (%d)" % s.misses)
	await push("move_up", 40)
	check(s.lane == 0, "hands: there is no lane above the first")
	await push("move_down", 40)
	await frames(24)
	check(s.lane == 2, "hands: held, the stick goes on to the next lane (%d)" % s.lane)
	await bat("idle")
	await quiet_moment()
	prize_given("hands")

# ================================================================ the high striker
## One blow with the button `b` so that it lands while the light is at `k` or higher (or, down = true, at `k` or lower).
func blow(k: float, down: bool = false, b: String = "punch") -> void:
	var t: Node = stalls().tower
	await until(func():
		var soon: float = pingpong((playing().t + 8.0) / 60.0, 1.0) if playing() else 0.0
		return playing() == null or (soon <= k if down else soon >= k), 400)
	if t != null and playing():
		await tap(b)

func _striker() -> void:
	await start("bw_midway", "x:600", "a4_date", DATE + ["a4_bottles_done"], {"cash": 100})
	await quiet_moment()
	await put(556, 250)
	nico().equip_weapon("milk_bottle", 1)
	use("striker")
	check(await into_play(60), "striker: begins without a box")
	check(nico().held == "mallet" and nico().calm.is_empty(), "striker: the mallet is in his hand, his feet are free")
	check(nico().rest_pose == "", "striker: the walrus sits beside him")
	await frames(30)
	await blow(0.86)
	check(await until(func(): return has_flag("a4_striker_won"), 60), "striker: the bell")
	check(dollars() == 130, "striker: thirty dollars (%d)" % dollars())
	check(await quiet_moment(400), "striker: over by itself")
	check(nico().held == "milk_bottle", "striker: his own weapon is back (%s)" % nico().held)
	check(nico().rest_pose == "hold_prize", "striker: and the walrus")
	check(room().get_children().any(func(c): return c.get_child_count() > 0 and c.get_child(0) is Label and c.get_child(0).text == "NICO"), "striker: NICO on the board")
	# once more, for the honour
	use("striker")
	check(await into_play(60), "striker: open again")
	await frames(30)
	await blow(0.86)
	await until(func(): return playing() == null, 200)
	check(dollars() == 130, "striker: the money comes once (%d)" % dollars())
	await quiet_moment()
	await close_and_load()
	await frames(30)
	check(has_flag("a4_striker_won") and dollars() == 130 and nico().held != "mallet", "striker: saved, and the mallet stayed with Ed (%s)" % nico().held)

## Three misses: Birdie knows the lever.
func _lever() -> void:
	await start("bw_midway", "x:600", "a4_date", DATE + ["a4_bottles_done"])
	await quiet_moment()
	await put(556, 250)
	use("striker")
	check(await into_play(60), "lever: begins")
	await frames(30)
	var s := playing()
	for i in 3:
		await blow([0.2, 0.2, 0.2][i], true)
		await frames(42)
	check(await until(func(): return npc("birdie") != null, 60), "lever: Birdie comes")
	check(s.why == "lever" and s.hits == 0, "lever: after three misses (%s)" % s.why)
	check(await quiet_moment(900), "lever: over by itself")
	check(not has_flag("a4_striker_won") and nico().held == "", "lever: her bell is not his, and Ed has the mallet back")
	check(await until(func(): return npc("birdie") == null, 1200), "lever: she goes on her way")

func _striker_away() -> void:
	await start("bw_midway", "x:600", "a4_date", DATE + ["a4_bottles_done"])
	await quiet_moment()
	await put(556, 250)
	use("striker")
	await into_play(60)
	var s := playing()
	act("move_right", true)
	await until(func(): return playing() == null, 400)
	act("move_right", false)
	check(s != null and s.why == "left" and nico().held == "", "striker_away: walking off ends it, without the mallet (%s)" % (s.why if s else "?"))
	check(await quiet_moment(), "striker_away: nothing is left running")
	await put(556, 250)
	use("striker")
	await into_play(60)
	s = playing()
	await until(func(): return playing() == null, 3000)
	check(s != null and s.why == "time", "striker_away: who only stands there gives the mallet back in the end (%s)" % (s.why if s else "?"))
	await quiet_moment()

# ================================================================ the ducks
## Throws until no ball is left: at a duck that will be there, or (hit = false) between two.
func pond(hit: bool) -> void:
	var s := playing()
	for i in 1500:
		if playing() == null:
			break
		var d: Node = stalls().pond
		var near := 99.0
		for k in d.count():
			if not d.flat.has(k):
				near = minf(near, absf(d.x_of(k) + 29.0 * d.PACE - s.spot.x))
		if nico().held == "baseball" and (near < 2.0 if hit else near > 12.0):
			await tap("punch")
			await frames(6)
		else:
			await frames(1)

func _ducks() -> void:
	await start("bw_midway", "x:1300", "a4_date", DATE + ["a4_bottles_done"], {"cash": 100})
	await quiet_moment()
	await put(1238, 262)
	use("ducks")
	check(await into_play(), "ducks: begins")
	var s := playing()
	check(w.hud.timer_label.text == "DUCKS 0/5", "ducks: the count (%s)" % w.hud.timer_label.text)
	await pond(true)
	check(s.why == "balls" and s.hits >= 4, "ducks: good eyes hit them (%s, %d)" % [s.why, s.hits])
	check(dollars() == 100 + s.hits, "ducks: a dollar a duck (%d)" % (dollars() - 100))
	check(await quiet_moment(), "ducks: over")
	check(await until(func(): return stalls().pond.flat.is_empty(), 400), "ducks: they stand up again")
	answer = 1
	await use("ducks")
	await frames(20)
	check(playing() == null and not Story.busy, "ducks: leave them be")

func _ducks_miss() -> void:
	await start("bw_midway", "x:1300", "a4_date", DATE + ["a4_bottles_done"], {"cash": 100})
	await quiet_moment()
	await put(1216, 262)
	talk("strand_juggler")
	check(await into_play(), "ducks_miss: Cousin Oops asks as well")
	var s := playing()
	await pond(false)
	check(s.hits == 0 and s.misses == 5 and dollars() == 100, "ducks_miss: five for the wall (%d %d)" % [s.hits, s.misses])
	check(await quiet_moment(), "ducks_miss: over")
	await put(1238, 262)
	use("ducks")
	await into_play()
	act("move_left", true)
	await until(func(): return playing() == null, 120)
	act("move_left", false)
	check(await quiet_moment() and w.hud.timer_label.text == "", "ducks_miss: one can walk away from it")

# ================================================================ when they are open
## "Not without her."
func _alone() -> void:
	await start("bw_midway", "x:600", "a4_date")
	await quiet_moment()
	for id in ["striker", "ducks"]:
		await use(id)
		await frames(5)
		check(playing() == null and not w.dialogue.active and nico().held == "", "alone: %s, not without her" % id)
	for id in ["strand_barker", "strand_juggler"]:
		await talk(id)
		await frames(5)
		check(playing() == null and not has_flag("a4_bottles_done"), "alone: %s waits for her as well" % id)
	await put(480, 280)
	await frames(40)
	check(not Story.busy, "alone: the bottles do not begin")

func _gabby() -> void:
	await start("bw_midway", "x:560", "a4_date", ["a4_arch_done"])
	await quiet_moment()
	await talk("strand_barker")
	check(not has_flag("a4_bottles_done") and playing() == null, "gabby: the booth comes first")
	await evening("x:560")
	await put(500, 250)
	await put(472, 250)
	talk("strand_barker")
	check(await into_play(), "gabby: ACTION at the counter begins it too")
	await bat("idle")
	check(await quiet_moment(), "gabby: once, not twice")
	await frames(60)
	check(playing() == null and not Story.busy, "gabby: the event does not ask again")
	prize_given("gabby")
	await talk("strand_barker")
	check(not Story.busy, "gabby: afterwards he is only a man with a megaphone")

func _sunrise() -> void:
	await start("bw_midway", "x:600", "a4_sunrise", ["a4_four_seen"], {"cash": 100})
	await quiet_moment()
	check(nico().rest_pose == "", "sunrise: the walrus was for the evening")
	await put(556, 250)
	use("striker")
	check(await into_play(60), "sunrise: the striker is open")
	var home: Vector2 = npc("birdie").position if npc("birdie") else Vector2.ZERO
	await frames(30)
	for i in 3:
		await blow(0.2, true)
		await frames(42)
	check(await quiet_moment(900), "sunrise: over")
	check(npc("birdie") != null and await until(func(): return npc("birdie") != null and npc("birdie").position.distance_to(home) < 4.0, 900), "sunrise: Birdie goes back to where she sat")
	await put(1238, 262)
	use("ducks")
	check(await into_play(), "sunrise: the ducks too")
	await pond(true)
	await quiet_moment()

func _after() -> void:
	await start("bw_midway", "x:600", "epilogue", ["-a4_striker_won"], {"cash": 100})
	await quiet_moment()
	await frames(30)
	await put(556, 250)
	use("striker")
	check(await into_play(60), "after: the striker is open")
	await frames(30)
	await blow(0.86)
	check(await quiet_moment(500) and has_flag("a4_striker_won"), "after: and rings")
	await put(1216, 262)
	talk("strand_juggler")
	check(await into_play(), "after: the ducks are open")
	await pond(true)
	check(await quiet_moment(), "after: over")
	await put(480, 280)
	await frames(60)
	check(playing() == null, "after: the bottles belong to that evening")

## Tess walks beside him already (date.gd brought her): she bats, and afterwards she is as she was.
func _companion() -> void:
	await evening()
	await until(func(): return npc("tess") != null and npc("tess").mode == "beside", 120)
	var t: NPC = npc("tess")
	check(t != null and t.mode == "beside", "companion: the evening has brought her")
	await bottles("normal")
	await until(func(): return npc("tess") == t and t.mode == "beside", 60)
	check(npc("tess") == t and t.mode == "beside", "companion: the same Tess, beside him again")
	await put(556, 250)
	await frames(60)
	use("striker")
	await into_play(60)
	await frames(30)
	await blow(0.86)
	check(await quiet_moment(900), "companion: she has seen the bell")

func _new_game_plus() -> void:
	await evening("x:640", [], {"ng": 1})
	GameState.give_gear("walrus_plush")
	await bottles("normal")
	check(GameState.gear.count("walrus_plush") == 1, "new_game_plus: one walrus")

## On a touch screen there are no buttons in a scene: SKIP takes the siren, and the walrus on its way from the hook.
func _skipped() -> void:
	await evening()
	auto_dialogue = false
	Act4.parts["stalls"]._bottles(room())
	check(await until(func(): return w.dialogue.choosing or (w.dialogue.active and w.dialogue.lines.size() == 1), 400), "skipped: he is asked")
	w.dialogue._choose(1)                    # he would rather watch
	check(await until(func(): return not w.dialogue.active and room().cutscene, 60), "skipped: she bats")
	await frames(20)
	await tap("ui_cancel")
	await tap("ui_cancel")
	check(await until(func(): return w.dialogue.active, 30), "skipped: SKIP leads to the next box")
	w.dialogue._end()
	await frames(20)
	await tap("ui_cancel")
	await tap("ui_cancel")
	check(await until(func(): return w.dialogue.active, 30), "skipped: and to the one after")
	w.dialogue._end()
	auto_dialogue = true
	check(await quiet_moment(120), "skipped: over")
	prize_given("skipped")
