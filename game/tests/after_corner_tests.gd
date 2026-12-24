extends "res://tests/after_base.gd"
## Five kinds of Night Calls: clear, shutter, paint, chase, duel (scripts/after/call_*.gd), and the eight words that stay on the walls.
## One button wins every one of them; whoever stands still sees it end; a knock-out or giving up leaves the street clean.

const Words := preload("res://scripts/after/words.gd")
const PARTS := ["clear1", "clear2", "clear3", "clear4", "shutter1", "shutter2", "shutter3", "shutter4", "paint1", "paint2", "paint3", "paint4", "words",
	"chase1", "chase2", "chase3", "chase4", "chase5", "duel1", "duel2", "duel3", "duel4", "duel5", "still1", "still2", "still3", "still4", "still5", "still6",
	"down1", "down2", "down3", "down4", "down5", "rows1", "rows2", "rows3", "rows4", "hides"]

var c: Node
var took := 0

## Rings, plays it with one button, and writes down how long that takes. `wins`: times it has been won before (0 = form A).
func call_up(id: String, heat: int = 0, met: int = 0, level: int = 18) -> CallKind:
	await evening("oq_kettle", "x:900", {"level": level, "lamps": 14})
	c = After.parts.calls
	GameState.set_flag("calls_told")
	var kind: String = c.find(id).kind
	c.book()["met"] = {kind: met}
	c.book()["best"] = {id: [met, 0]} if met > 0 else {}
	seed(hash(id) + heat)
	var k: CallKind = await ring(id, heat)
	check(k != null, id + ": it begins")
	took = 0
	return k

func over() -> bool:
	return c.state != "call" and c.state != "way"

func finish(id: String, won: bool, what: String) -> void:
	check(over(), "%s %s: it comes to an end (%s)" % [id, what, c.state])
	if not over() and c.kind != null:
		print("NOTE  where: nico %s %s, %s; %s" % [nico().position.round(), nico().state, c.kind.get("mode"), enemies().map(func(e): return "%s %s %s hold %s hp %d" % [e.enemy_id, e.position.round(), e.state, e.hold, e.hp])])
	var res := [null]
	c.ended.connect(func(w2): res[0] = w2, CONNECT_ONE_SHOT)
	var b: Array = c.bells() if c.kind != null else []
	print("NOTE  %s %s heat %d: %.1f s, hp %d%%, record %s, bells %s" % [id, what, c.heat, took / 60.0, 100 * nico().hp / GameState.max_hp(), c.time(c.clock), b.map(func(x): return x[1])])
	await press_sheet("stay")
	check(res[0] == won, "%s %s: %s" % [id, what, "won" if won else "lost"])
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy(id + " " + what)

func fight(button: String, limit: int = 7200) -> void:
	var t0: int = Engine.get_physics_frames()
	await brawl(button, over, limit)
	took = Engine.get_physics_frames() - t0

## What somebody with one button does: `spot` = where he goes when nobody is near, INF = to whoever is nearest. A chase: he runs after the
## thief and strikes when he can reach him.
func play_one(button: String, limit: int = 15000) -> void:
	var t0: int = Engine.get_physics_frames()
	var t := 0
	var last := Vector2.ZERO
	var still_for := 0
	var turns := 0
	var told := 0
	while t < limit and not over():
		var p := nico()
		var k = c.kind
		if OS.get_environment("TRACE") != "" and t >= told and p != null and k != null:
			told = t + int(OS.get_environment("TRACE"))
			var more: String = str(k.walls.map(func(q): return snappedf(q.k, 0.1))) if c.row.kind == "paint" else ("%s lead %d stop %d thief %s" % [k.mode, k.lead, k._stop, [k.thief.position.round(), k.thief.state, k.thief.hp] if k.thief != null and is_instance_valid(k.thief) else null] if c.row.kind == "chase" else str(k.get("hp")))
			print("NOTE  %d nico %s %s | %s | %s" % [t, p.position.round(), p.state, more, enemies().map(func(e): return "%s%s %s%s %d" % [e.enemy_id.right(4), e.position.round(), e.state, "*" if e.seek_spot != Vector2.INF else "", e.hp])])
		if p == null or c.state == "way" or k == null or w.transitioning or not p.control_enabled:
			steer(Vector2.ZERO)
			await frames(3)
			t += 3
			continue
		var goal := Vector2.INF
		var hit := 30.0
		if c.row.kind == "chase":
			if k.mode == "gone":
				goal = Vector2(k.x1, 281)
				hit = 0.0
			elif k.mode == "hide":
				for q in k._covers:
					if not q[2] and (goal == Vector2.INF or absf(q[0].position.x - p.position.x) < absf(goal.x - p.position.x)):
						goal = q[0].position + Vector2(0, 4)
			elif k.thief != null and is_instance_valid(k.thief):
				goal = k.thief.position
				hit = 40.0
				if k.mode == "corner":
					hit = 28.0
					for e in enemies():
						if e.position.distance_to(p.position) < goal.distance_to(p.position):
							goal = e.position
				elif k.mode in ["spurt", "held"]:
					hit = 0.0
		elif c.row.kind == "duel" and k._sat:
			await tap(button, 2)
			await frames(10)
			t += 14
			continue
		else:
			var those := enemies()
			if c.row.kind in ["shutter", "paint"]:           # whoever is at work comes first
				var busy := those.filter(func(e): return e.seek_spot != Vector2.INF)
				those = busy if not busy.is_empty() else those
			if c.row.kind == "paint" and k._ladder != null and goal == Vector2.INF:
				goal = k._ladder.position
			for e in those:
				if goal == Vector2.INF or e.position.distance_to(p.position) < goal.distance_to(p.position):
					goal = e.position
		if goal == Vector2.INF:
			steer(Vector2.ZERO)
			await frames(4)
			t += 4
			continue
		var d := goal - p.position
		if hit > 0.0 and absf(d.x) < hit and absf(d.y) < 9.0:
			if signf(d.x) != float(p.facing):
				steer(Vector2(signf(d.x), 0))
				await frames(1)
			await tap(button, 2)
			t += 4
			still_for = 0
		elif still_for > 8:              # something stands in the way: round it, this side first
			turns += 1
			steer(Vector2(-0.5 * signf(d.x) if turns % 3 == 0 else 0.0, 1.0 if turns % 2 == 1 else -1.0))
			await frames(16 + 8 * (turns % 4))
			t += 28
			still_for = 0
		else:
			still_for = still_for + 1 if p.position.distance_to(last) < 0.5 and p.state in ["idle", "walk", "run"] else 0
			last = p.position
			steer(Vector2(0.0 if absf(d.x) < 14.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
			await frames(2)
			t += 2
	steer(Vector2.ZERO)
	took = Engine.get_physics_frames() - t0

func one(id: String, button: String, heat: int, met: int = 0, shot: Callable = Callable()) -> void:
	var k: CallKind = await call_up(id, heat, met)
	if k == null:
		return
	await snap(id + "_begin")
	if c.row.kind == "chase":
		_look_at_chase(id)
	god = OS.get_environment("NOGOD") == ""
	if shot.is_valid():
		await shot.call(k)
	await play_one(button)
	await snap(id + "_end")
	await finish(id, true, "%s form %s" % [button, k.form() if is_instance_valid(k) else "?"])

## Photographs of a chase while it runs: whoever has him for the first time, the hiding places, the dead end.
func _look_at_chase(id: String) -> void:
	var seen: Array = []
	while not over():
		var k = c.kind
		if k != null and c.state == "call" and not k.mode in seen and (k.mode != "run" or k.leg == 1 and k._t > 60 or k.leg == 0 and k._t > 200):
			seen.append(k.mode)
			await snap("%s_%s" % [id, k.mode])
		await frames(6)

func _clear1() -> void:
	await one("nc_oq_first", "punch", 0)
	await one("nc_ul_barber", "kick", 6)

func _clear2() -> void:
	await one("nc_oq_ball", "punch", 0, 2)
	await one("nc_iy_shift", "kick", 0)

func _clear3() -> void:
	await one("nc_fr_dog", "punch", 6)
	await one("nc_bw_queue", "kick", 0, 1)

func _clear4() -> void:
	await one("nc_iy_shift", "punch", 10, 2)
	await one("nc_oq_ball", "kick", 10)

func _shutter1() -> void:
	await one("nc_oq_suds", "punch", 0)

func _shutter2() -> void:
	await one("nc_cm_fong", "kick", 6)

func _shutter3() -> void:
	await one("nc_ul_lost", "punch", 10)

## His back against the shutter, a window, and what lies in the way.
func _shutter4() -> void:
	var k = await call_up("nc_fr_bait")
	await fight("kick", 1500)
	k.hp = 50.0
	for e in enemies():
		room().remove_actor(e)
	k._next = 600
	hands_off()
	await frames(30)                 # the last kick
	await until(func(): return nico().state == "idle", 200)
	nico().position = Vector2(k.x, 240)
	await frames(10)
	check(nico().context_short() == "BRACE", "shutter4: ACTION is offered (%s)" % nico().context_short())
	await tap("interact", 3)
	await frames(6)
	check(not nico().calm.is_empty(), "shutter4: his back is against it")
	await snap("shutter_brace")
	await until(func(): return nico().calm.is_empty(), 120)
	check(k.hp == 58.0, "shutter4: eight percent better (%.0f)" % k.hp)
	k.hp = 88.0
	await frames(6)
	await tap("interact", 3)
	await until(func(): return k._brace == 0 and nico().calm.is_empty(), 120)
	check(k.hp <= 90.0, "shutter4: never better than ninety")
	var e2: Enemy = k.put(k.one("B"), Vector2(k.x + 60, 300))
	e2.hold = true
	var hp: int = e2.hp
	k._window_side = 1
	k._open_window()
	var h: LaneHazard = room().lane_hazards.back()
	for i in 100:
		if i < 79:
			e2.position = h.position
		if i == 72:
			await snap("shutter_window")
		await frames(1)
	check(e2.hp < hp, "shutter4: whoever stands in the ring gets the minnows")
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("shutter4")

func _paint1() -> void:
	await one("nc_oq_court", "punch", 0)
	check(GameState.has_flag("nc_word_old_quarter"), "paint1: HOME")

func _paint2() -> void:
	await one("nc_bw_gate", "kick", 6, 2)

func _paint3() -> void:
	await one("nc_cm_kiki", "kick", 0)
	await one("nc_up_tailor", "punch", 10, 1)

## A bucket over somebody's head, the ladder, and letters that stay as they are.
func _paint4() -> void:
	var k = await call_up("nc_iy_agnes", 0, 2)
	check(k.form() == "B" and k._up != null, "paint4: one stands on a ladder")
	var up: Enemy = k._up
	nico().position = Vector2(up.position.x - 60.0, 240)
	await frames(30)
	await snap("paint_ladder")
	k._down_from_ladder(true)
	await frames(50)
	check(up.team == Actor.TEAM_ENEMY and up.z <= 1.0 and up.hp < up.max_hp, "paint4: and now he does not")
	var e: Enemy = k.walls[0].man
	var so_far: float = k.walls[0].k
	for i in 3:                       # (now and then another one walks through the throw)
		nico().position = Vector2(e.position.x + 80.0, e.position.y)
		nico().facing = -1
		nico().equip_weapon("bucket_paint", 1)
		await frames(4)
		await tap("punch", 3)
		if await until(func(): return k._blind.has(e), 60):
			break
	check(k._blind.has(e), "paint4: a bucket over his head")
	await frames(16)
	await snap("paint_blind")
	check(await until(func(): return not k._blind.has(e), 200), "paint4: for a while")
	check(k.walls[0].k - so_far < 0.6, "paint4: his letter stays as it is (%.2f)" % k.walls[0].k)
	c.give_up()
	await until(func(): return After.job == null and not w.transitioning, 900)
	await frames(60)
	tidy("paint4")

## The eight words, each in its street, and never without its flag.
func _words() -> void:
	var words: Node = After.parts.words
	await evening("oq_chainlot", "x:300", {"level": 18})
	GameState.set_flag("calls_told")
	for place in words.WORDS:
		var id: String = words.WORDS[place][0]
		await w.change_room(id, "x:300")
		check(not room().get_children().any(func(n): return n is Words.Finished), "words: nothing yet in " + id)
		GameState.set_flag("nc_word_" + place)
		await w.change_room(id, "x:300")
		check(room().get_children().any(func(n): return n is Words.Finished), "words: it hangs in " + id)
		var x: float = room().get_children().filter(func(n): return n is Words.Finished)[0].position.x
		nico().position = Vector2(clampf(x + 170.0, 40, room().width - 40), 290)
		await frames(60)
		await snap("word_" + place)

func _chase1() -> void:
	await one("nc_oq_tuba", "punch", 0)

func _chase2() -> void:
	await one("nc_cm_anchor", "kick", 6)

func _chase3() -> void:
	await one("nc_iy_book", "punch", 10)

func _chase4() -> void:
	await one("nc_nm_gloria", "kick", 0, 2)

func _chase5() -> void:
	await one("nc_up_portrait", "punch", 6)
	await one("nc_fr_horn", "kick", 0)

func _duel1() -> void:
	await one("nc_oq_benny", "punch", 0)
	await one("nc_oq_benny", "kick", 0, 1)

func _duel2() -> void:
	await one("nc_cm_mackerel", "kick", 6)
	await one("nc_cm_mackerel", "punch", 0, 1)

func _duel3() -> void:
	await one("nc_nm_stick", "punch", 6)

func _duel4() -> void:
	await one("nc_up_turn", "kick", 10)

func _duel5() -> void:
	await one("nc_oq_benny", "punch", 0, 2)

## He does nothing at all: it is lost, or over.
func still(id: String, heat: int = 0, met: int = 0) -> void:
	await call_up(id, heat, met)
	god = false
	var t0: int = Engine.get_physics_frames()
	check(await until(over, 9000), id + " still: it comes to an end")
	took = Engine.get_physics_frames() - t0
	await finish(id, false, "standing still")
	god = true

func _still1() -> void:
	await still("nc_oq_ball")

func _still2() -> void:
	await still("nc_oq_suds")

func _still3() -> void:
	await still("nc_oq_court")

func _still4() -> void:
	await still("nc_oq_tuba")

func _still5() -> void:
	await still("nc_oq_benny")

## .. in form B: nobody looks for the thief, nobody goes to the second corner.
func _still6() -> void:
	await still("nc_iy_book", 0, 2)
	await still("nc_ul_barber", 10, 2)

## Every row of these five kinds begins in its street and runs for ten seconds, in form B where there is one, and can be given up.
func rows(part: int) -> void:
	var all: Array = Content.after.calls.calls.filter(func(q): return q.get("kind", "") in ["clear", "shutter", "paint", "chase", "duel"])
	for i in all.size():
		if i % 4 != part:
			continue
		var k: CallKind = await call_up(str(all[i].id), 4, 2)
		if k == null:
			continue
		await play_one("punch" if i % 2 == 0 else "kick", 600)
		check(c.state in ["call", "way"] or w.top_menu() != null or c.state == "over", "%s: it runs" % all[i].id)
		check(room().actors.filter(func(a): return a is Enemy).map(func(a): return a.enemy_id).reduce(func(acc, x): return acc if x in acc else acc + [x], []).size() <= 5, "%s: not too many sheets" % all[i].id)
		if over():
			await press_sheet("stay")
		else:
			c.give_up()
		await until(func(): return After.job == null and not w.transitioning, 900)
		await frames(40)
		tidy(str(all[i].id))

func _rows1() -> void:
	await rows(0)

func _rows2() -> void:
	await rows(1)

func _rows3() -> void:
	await rows(2)

func _rows4() -> void:
	await rows(3)

## Knocked out in the middle: TRY AGAIN goes straight there, and then he hangs up.
func fallen(id: String, after: int, met: int = 0) -> void:
	await call_up(id, 0, met)
	await frames(after)
	floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 1200), id + " down: THE LINE WENT DEAD")
	god = true
	await press_sheet("go")
	check(await until(func(): return c.state == "call", 900), id + " down: and again")
	await frames(90)
	c.give_up()
	check(await until(func(): return After.job == null and not w.transitioning, 900), id + " down: he hangs up")
	await frames(60)
	tidy(id + " down")

func _down1() -> void:
	await fallen("nc_ul_barber", 200)

func _down2() -> void:
	await fallen("nc_cm_fong", 300)

func _down3() -> void:
	await fallen("nc_ul_kettle", 200, 2)

func _down4() -> void:
	await fallen("nc_nm_gloria", 120)

func _down5() -> void:
	await fallen("nc_cm_mackerel", 260)

## Hide and seek is played in the second street of a chase: every thief needs three covers there, on his way.
func _hides() -> void:
	for q in Content.after.calls.calls:
		if q.get("kind", "") != "chase":
			continue
		var way: Array = q.route[1]
		check(q.hide[0] == way[0], "hides: %s hides in %s, and his second street is %s" % [q.id, q.hide[0], way[0]])
		check(q.hide[1].size() == 3 and q.hide[1].all(func(x): return x > minf(way[1], way[2]) and x < maxf(way[1], way[2])), "hides: %s has three covers on his way" % q.id)
	await call_up("nc_up_portrait", 0, 2)
	god = true
	var k = c.kind
	k.thief.position.x = k.x1 + 30.0
	await until(func(): return k.mode == "gone", 300)
	nico().position.x = k.x1 + 40.0
	check(await until(func(): return c.state == "call" and k.mode == "hide", 600), "hides: the man in gloves is nowhere to be seen (%s)" % k.mode)
	await snap("hides")
	await play_one("punch")
	await finish("nc_up_portrait", true, "hide and seek")
