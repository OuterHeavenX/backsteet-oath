extends "res://tests/after_base.gd"
## The house of the Big Top (scripts/after/bt_applause.gd, bt_rules.gd, the sign in ui/hud.gd): what counts as a trick, what it is worth,
## BRAVO and its gifts, the star in the middle, the voice at the desk, and the rules of the evenings, each with one button alone.
## RUNS=20 plays the first bout and the main event of evening 1 so often with the two players of "bots".

const PARTS := ["whole_count", "count", "swings", "bravo", "gifts", "stars", "air", "eyes", "pose", "returns", "curb", "lap", "above", "lamps", "barrels", "turns", "again",
	"still", "leave", "words", "e2_punch", "e2_kick", "e3_punch", "e3_kick", "e4_punch", "e4_kick", "e5_punch", "e5_kick", "e7_punch", "e7_kick", "bots"]

var tent: Node:
	get: return After.parts.bigtop
var show: BtShow:
	get: return tent.show

## The first bout of evening `no`, everybody in the ring, and all of them stand at the west side and wait.
func quiet_ring(no: int, level: int = 18) -> void:
	await evening("bw_bigtop", "x:900", {"level": level, "lamps": 28})
	await curtain_up(no)
	check(await until(func(): return tent.men.size() >= tent.evening(no).bouts[0].size(), 400), "ring %d: all of them are in" % no)
	await frames(50)
	park()
	check(await until(func(): return nico().state == "idle" and enemies().all(func(e): return e.state in ["idle", "walk"]), 300), "ring %d: everybody stands" % no)
	park()
	nico().position = Vector2(700, 296)
	await frames(4)
	show.begin()
	await frames(2)

func park() -> void:
	var i := 0
	for e in enemies():
		e.hold = true
		e.guard_chance = 0.0
		e.errand = {}
		e.position = Vector2(384 + (i % 2) * 40, 250 + i * 22)
		e.vel = Vector2.ZERO
		i += 1

func told(what: String, id: String = "") -> int:
	return show.told.filter(func(x): return x[0] == what and (id == "" or str(x[1]) == id)).size()

## He does `what` and it meets `men` of them at once; `down` of them fall.
func does(what: String, men: int = 1, down: int = 0) -> float:
	var before := show.points
	var foes := enemies()
	for i in men:
		room().trick.emit(what, foes[i], "hit", i < down)
	await frames(16)
	return show.points - before

func _count() -> void:
	await quiet_ring(1)
	check(show.get_script().resource_path.ends_with("bt_applause.gd"), "count: the real house")
	check(show.points == 20.0 and w.hud.bulbs.visible and w.hud.bulbs_total == 10 and w.hud.trick_sign.visible, "count: twenty points, ten bulbs, the sign")
	check(await does("spin_sweep", 3, 3) == 15.0, "count: a sweep through three men on a fresh sign gives 6 + 1 + 4 + 4 (%s)" % show.points)
	check(show.sign == ["", "SWEEP"] and w.hud.trick_sign.last == "SWEEP", "count: it hangs there")
	check(await does("punch_a") == 0.0 and await does("punch_b") == 0.0 and show.sign == ["", "SWEEP"], "count: light openers are nothing")
	check(await does("kick") == 6.0 and show.sign == ["SWEEP", "KICK"], "count: a new one, +6")
	check(await does("spin_sweep") == 2.0 and show.sign == ["KICK", "SWEEP"], "count: the older one, +2")
	check(await does("spin_sweep") == -3.0, "count: the same again, -3")
	check(w.hud.trick_sign._ask > 0.0, "count: AGAIN?")
	await snap("again")
	check(await does("spin_sweep") == -5.0 and told("air", "again") == 1, "count: and again, -5")
	await does("spin_sweep")
	await does("spin_sweep")
	check(show.points == 10.0 or show.points > 10.0, "count: never under ten (%s)" % show.points)
	for i in 6:
		await does("spin_sweep")
	check(show.points == 10.0, "count: one bulb always burns")
	var at := show.points
	room().trick.emit("kick_c", enemies()[0], "block", false)
	await frames(16)
	check(show.points == at and show.sign[1] == "SWEEP", "count: a blocked blow is nothing")
	room().trick.emit("perfect", enemies()[0], "perfect", false)
	check(show.points == at + 6.0 and show.sign[1] == "SWEEP", "count: a perfect guard, +6, and it stays off the sign")
	show.points = 60.0
	room().nico_hit.emit(enemies()[0], "hit", false, {})
	check(show.points == 58.0, "count: he is hit, -2")
	room().nico_hit.emit(enemies()[0], "hit", true, {})
	check(show.points == 52.0, "count: he is floored, -6")
	room().nico_hit.emit(enemies()[0], "block", false, {})
	check(show.points == 52.0, "count: his guard costs nothing")
	await frames(290)
	check(show.points == 52.0, "count: five seconds of patience")
	await frames(120)
	check(show.points < 50.0 and show.points > 40.0, "count: then the house cools slowly (%s)" % show.points)
	show.points = 21.0
	await frames(120)
	check(show.points == 20.0, "count: down to twenty, not further")
	check(await does("kick_c", 1, 1) == 7.0, "count: a new one that floors him, 6 + 1")
	show.points = 30.0
	for e in enemies():
		e.hp = 0
		e.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 10, "launch": 80}, 0.0, 1, false)
	check(await until(func(): return tent.state == "pause", 400), "count: the bout is over")
	await frames(3)
	check(show.points >= 38.0 and show.points <= 42.0, "count: the last man, +10 (%s)" % show.points)
	tent.give_up()
	await frames(20)
	check(not w.hud.bulbs.visible and not w.hud.trick_sign.visible and w.hud.bulbs_words == 0.0, "count: nothing is left on the screen")
	await frames(40)
	tidy("count")

## Real blows, not told ones.
func _swings() -> void:
	await quiet_ring(1)
	var foes := enemies()
	for i in 3:
		foes[i].position = nico().position + Vector2(20 + i * 3, -3 + i * 3)
		foes[i].max_hp = 5000
		foes[i].hp = 5000
	foes[3].position = Vector2(380, 250)
	nico().facing = 1
	await tap("punch")
	await frames(40)
	check(show.sign == ["", ""], "swings: one light punch leaves the sign empty (%s)" % [show.sign])
	await until(func(): return nico().state == "idle", 60)
	for i in 3:                                    # the punch has set them free: one of them may be swinging back already
		foes[i].hold = true
		foes[i].set_state("idle")
		foes[i].position = nico().position + Vector2(24 + i * 3, -3 + i * 3)
	nico().set_state("idle")
	nico().facing = 1
	await tap("kick")
	await frames(40)
	check(show.sign[1] == "KICK" and told("air", "down") <= 1, "swings: a kick is a KICK (%s)" % [show.sign])
	check(await until(func(): return nico().state == "idle", 120), "swings: ready")
	var p := show.points
	foes[0].position = nico().position + Vector2(24, 0)
	foes[0].set_state("dizzy")
	foes[1].position = nico().position + Vector2(105, 0)
	foes[2].position = nico().position + Vector2(130, 2)
	nico()._grab_enemy(foes[0])
	await frames(20)
	nico().facing = 1
	nico().throw_carried()
	await frames(120)
	check(show.sign == ["KICK", "THROW"], "swings: a man thrown into another is one THROW (%s)" % [show.sign])
	check(show.points - p >= 11.0, "swings: 6 for the throw, 1 and 4 for the two on the floor (%s)" % (show.points - p))
	tent.give_up()
	await frames(40)
	tidy("swings")

func _bravo() -> void:
	await quiet_ring(1)
	show.points = 96.0
	await does("kick")
	check(show.stars.get("bravo", 0) == 1 and show.points == 20.0 and show.sign == ["", ""], "bravo: full, one BRAVO, twenty points, an empty sign")
	check(w.hud.trick_sign.flowers == 1, "bravo: a flower")
	check(w.hud.bulbs_lit > 7.0, "bravo: the bulbs run down, they do not jump (%s)" % w.hud.bulbs_lit)
	await snap("bravo")
	await frames(64)
	check(absf(w.hud.bulbs_lit - 2.0) < 0.4, "bravo: within a second (%s)" % w.hud.bulbs_lit)
	check(show.gifts.size() == 2 and room().pickups.filter(func(q): return q.weapon_id == "cream_pie").size() == 2, "bravo: two pies")
	check(show.gifts[0].position.distance_to(show.gifts[1].position) > 13.0, "bravo: not on one spot")
	show.warm(100.0)
	check(show.stars.bravo == 2, "bravo: warm() fills it as well")
	await frames(50)
	check(room().pickups.any(func(q): return q.weapon_id == "mallet" and q.durability == 8), "bravo: the mallet")
	show.add(80.0)
	await frames(50)
	check(show.gifts.any(func(g): return g.kind == "coins"), "bravo: a hat with coins")
	var cash := GameState.cash
	var hat: Node = show.gifts.filter(func(g): return g.kind == "coins")[0]
	nico().position = hat.position
	await frames(4)
	check(GameState.cash == cash + 10 + GameState.level, "bravo: walked over, his (%d)" % (GameState.cash - cash))
	check(GameState.has_flag("bt_1b"), "bravo: three of them are star b")
	await frames(800)
	check(show.gifts.is_empty() and room().pickups.is_empty(), "bravo: what nobody wants is swept up")
	tent.give_up()
	await frames(40)
	tidy("bravo")

func _gifts() -> void:
	await quiet_ring(1)
	var kinds := {}
	for x in [350.0, 420.0, 640.0, 860.0, 930.0]:
		for y in [220.0, 290.0, 343.0]:
			nico().position = Vector2(x, y)
			nico().hp = int(nico().max_hp * (0.4 if x == 640.0 else 1.0))
			var had: Array = show.gifts.duplicate()
			show.gift()
			for g in show.gifts:
				if g in had:
					continue
				kinds[g.kind] = true
				check(g.position.x >= 370.0 and g.position.x <= 910.0 and g.position.y >= 218.0 and g.position.y <= 344.0, "gifts: inside (%s)" % g.position)
				check(enemies().all(func(e): return absf(e.position.x - g.position.x) >= 20.0 or absf(e.position.y - g.position.y) >= 11.0), "gifts: on nobody (%s)" % g.position)
				check(g.position.distance_to(nico().position) > 20.0, "gifts: beside him, not on him")
				check(x != 640.0 or g.kind == "peanuts", "gifts: whoever is hurt gets peanuts (%s)" % g.kind)
	check(kinds.size() == 4, "gifts: all four kinds (%s)" % [kinds.keys()])
	show._sweep()
	await frames(4)
	god = false
	show.ovation = true
	nico().hp = int(nico().max_hp * 0.4)
	GameState.hp = nico().hp
	nico().position = Vector2(600, 290)
	show.lay("peanuts", Vector2(640, 281))
	await frames(6)
	nico().position = Vector2(640, 281)
	await frames(6)
	check(absf(float(nico().hp) / nico().max_hp - 0.6) < 0.02 and GameState.hp == nico().hp, "gifts: peanuts, a fifth of his health (%d of %d)" % [nico().hp, nico().max_hp])
	god = true
	var foe: Enemy = enemies()[0]
	nico().position = foe.position + Vector2(-70, 0)
	nico().facing = 1
	nico().equip_weapon("cream_pie")
	nico().throw_held()
	await until(func(): return foe.state == "dizzy" or room().things.any(func(x): return "who" in x), 60)
	check(room().things.any(func(x): return "who" in x), "gifts: cream")
	await until(func(): return foe.state == "dizzy", 60)
	check(foe.state == "dizzy", "gifts: a pie, stars, and cream in his face (%s)" % foe.state)
	await snap("pie")
	tent.give_up()
	await frames(40)
	check(show == null and room().pickups.is_empty(), "gifts: nothing stays in the ring (%s)" % [room().pickups.map(func(q): return [q.kind, q.weapon_id, q.position])])
	tidy("gifts")

func _stars() -> void:
	await quiet_ring(2)
	show.count("tuna")
	check(w.hud.toast_box.get_child_count() > 0 and not GameState.has_flag("bt_2b"), "stars: TUNA 1/3")
	show.count("tuna", 2)
	check(GameState.has_flag("bt_2b"), "stars: earned, and his at once")
	var toasts: int = w.hud.toast_box.get_child_count()
	show.count("tuna")
	check(w.hud.toast_box.get_child_count() == toasts, "stars: said once")
	floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "stars: he loses the evening")
	await frames(3)
	check(not w.hud.trick_sign.visible and not w.hud.bulbs.visible, "stars: the sheet has the screen for itself")
	await press_sheet("stay")
	await frames(40)
	check(GameState.has_flag("bt_2b") and not GameState.has_flag("bt_2a"), "stars: the star stays")
	tidy("stars")
	await curtain_up(2, 2)
	var said := told("count")
	show.count("tuna", 3)
	check(told("count") == said + 1 and w.hud.toast_box.get_children().all(func(c): return c.is_queued_for_deletion() or not "TUNA" in str(c.get_meta("said", [""])[0])), "stars: not a second time")
	tent.give_up()
	await frames(40)
	tidy("stars2")

func _air() -> void:
	await quiet_ring(1)
	show.air("open")
	await frames(3)
	check(told("said") >= 1 and "smells like 1969" in str(show.told.filter(func(x): return x[0] == "said")[0][1]), "air: she says good evening")
	check(room().bubbles.any(func(b): return is_instance_valid(b) and b.spot.x == 790.0) or show.gap < 260, "air: from her desk")
	show.gap = 0
	show.waiting = {}
	show.air("throw")
	show.air("bravo")
	show.air("down")
	await frames(3)
	check(told("said") == 2 and "Full house" in show.told.back()[1], "air: the more important one wins (%s)" % [show.told.back()])
	show.air("low")
	await frames(300)
	check(told("said") == 2, "air: not two within six seconds")
	await frames(70)
	check(told("said") == 3 and "wobbling" in show.told.back()[1], "air: one waits (%s)" % [show.told.back()])
	show.gap = 0
	show.air("bravo")
	await frames(3)
	check(told("said") == 3, "air: each of them once an evening")
	check(show._line("wave").is_empty() and not show._line("half").is_empty(), "air: what she has no line for comes out of the pool")
	show.say("bt_lost_air", "1")
	check(told("said") == 4, "air: say() does not wait")
	tent.give_up()
	await frames(20)
	GameState.set_flag("bt_1a")
	await curtain_up(1)
	var lines := {}
	for i in 60:
		lines[show._line("down")[2]] = true
	check(lines.size() == 3, "air: in every repeat her own line or one of the pool (%d)" % lines.size())
	tent.give_up()
	await frames(20)
	tidy("air")

func _eyes() -> void:
	await quiet_ring(1)
	var foe: Enemy = enemies()[0]
	nico().facing = 1
	foe.position = nico().position + Vector2(-50, 0)
	foe.facing = 1
	show.points = 30.0
	foe.start_attack("e_heavy" if not Content.attack("e_heavy").is_empty() else foe.choose_attack(), {"anim": "attack_a", "startup": 30, "active": 2, "recovery": 10, "power": 1, "x": [0, 5], "z": [0, 5]})
	await frames(4)
	check(told("behind") == 0, "eyes: a cold house says nothing")
	await frames(60)
	foe.position = nico().position + Vector2(-50, 0)
	nico().facing = 1
	show.points = 50.0
	foe.start_attack("e_heavy", {"anim": "attack_a", "startup": 30, "active": 2, "recovery": 10, "power": 1, "x": [0, 5], "z": [0, 5]})
	await frames(4)
	check(told("behind") == 1, "eyes: BEHIND YOU!")
	await snap("behind")
	await frames(60)
	foe.position = nico().position + Vector2(-50, 0)
	nico().facing = 1
	foe.start_attack("e_heavy", {"anim": "attack_a", "startup": 30, "active": 2, "recovery": 10, "power": 1, "x": [0, 5], "z": [0, 5]})
	await frames(4)
	check(told("behind") == 1, "eyes: not all the time")
	god = false
	nico().hp = int(nico().max_hp * 0.2)
	await frames(4)
	check(show.points >= 80.0 and show.act == "up", "eyes: under a quarter the house stands up for him")
	show.points = 30.0
	await frames(4)
	check(show.points == 30.0, "eyes: once an evening")
	tent.give_up()
	await frames(40)
	tidy("eyes")

func _pose() -> void:
	await quiet_ring(1)
	nico().position = Vector2(640, 281)
	await frames(3)
	check(nico().context_short() == "SHOW OFF" and GameState.after.bigtop.seen.has("bt_hint_star"), "pose: the star offers itself, with a hint (%s)" % nico().context_short())
	await snap("star")
	enemies()[0].position = Vector2(600, 281)
	await frames(3)
	check(nico().context_short() != "SHOW OFF", "pose: not with somebody beside him")
	park()
	await frames(3)
	var p := show.points
	await tap("interact")
	await frames(20)
	check(nico().scripted_anim == "cheer" and not nico().calm.is_empty(), "pose: he shows off")
	await frames(70)
	check(nico().calm.is_empty() and show.points == p + 15.0 and told("air", "pose") == 1, "pose: undisturbed, +15 (%s)" % (show.points - p))
	await frames(4)
	check(nico().context_short() != "SHOW OFF", "pose: once a bout")
	show.star_free = true
	await frames(3)
	await tap("interact")
	await frames(20)
	p = show.points
	await tap("punch")
	await frames(6)
	check(nico().calm.is_empty() and nico().state == "attack" and show.points == p, "pose: any button ends it, and does what it always does (%s)" % nico().state)
	await frames(30)
	show.star_free = true
	await frames(3)
	await tap("interact")
	await frames(10)
	god = false
	nico().receive_hit(enemies()[0], {"kb": 20, "hitstun": 10}, 3.0, 1)
	god = true
	await frames(4)
	check(nico().calm.is_empty() and told("air", "pose") == 1, "pose: a blow ends it as well")
	await frames(30)
	show.star_free = true
	nico().position = Vector2(640, 281)
	await frames(3)
	await tap("interact")
	await frames(10)
	tent.give_up()
	await frames(40)
	tidy("pose")

# ---------------------------------------------------------------- the rules
func bottle(from: float, dir: int, dy: float = 0.0) -> Projectile:
	return room().spawn_projectile(enemies()[0], "bottle", Vector2(from, nico().position.y + dy), 30.0, dir, 1)

func _returns() -> void:
	await quiet_ring(2)
	for b in ["punch", "kick"]:
		await until(func(): return nico().state == "idle", 60)
		var p := show.points
		nico().position = Vector2(700, 296)
		nico().facing = -1
		var x := bottle(580.0, 1)
		await until(func(): return x.position.x > 648.0, 60)
		await tap(b)
		await frames(3)
		check(is_instance_valid(x) and x.team == nico().team, "returns: %s in time sends it back" % b)
		check(show.points >= p + 7.0, "returns: +8 (%s)" % (show.points - p))
		await frames(40)
	check(told("small", "return") == 2 and told("air", "return") >= 1 and GameState.after.bigtop.seen.has("bt_hint_2"), "returns: told, with a hint")
	tent.rule("returns").resting = true
	check(room().returns.is_empty(), "returns: it rests while the guest does the same")
	tent.rule("returns").resting = false
	check(not room().returns.is_empty(), "returns: and comes back")
	tent.set_rules([])
	check(room().returns.is_empty(), "returns: gone in the middle of a round")
	tent.give_up()
	await frames(40)
	tidy("returns")

func _curb() -> void:
	await quiet_ring(3)
	var before: int = enemies().size()
	for side in [-1, 1]:
		var e: Enemy = enemies()[0]
		var x: float = 640.0 + side * 270.0
		e.position = Vector2(x, 290)
		nico().position = Vector2(x - side * 24.0, 290)
		nico().facing = side
		await frames(2)
		e.receive_hit(nico(), {"knockdown": true, "kb": 160, "launch": 150}, 5.0, side)
		await frames(4)
		if side == 1:
			await snap("out")
		check(await until(func(): return not is_instance_valid(e), 60), "curb: over he goes (%d)" % side)
	check(show.stars.get("out", 0) == 2 and enemies().size() == before - 2 and told("small", "out") == 2, "curb: two are out, each counted once (%s)" % [show.stars])
	var mid: Enemy = enemies()[0]
	mid.position = Vector2(640, 290)
	await frames(2)
	mid.receive_hit(nico(), {"knockdown": true, "kb": 160, "launch": 150}, 5.0, 1)
	await frames(80)
	check(is_instance_valid(mid) and show.stars.out == 2, "curb: not from the middle")
	var thrown: Enemy = enemies()[1] if enemies()[0] == mid else enemies()[0]
	thrown.position = Vector2(870, 290)
	nico().position = Vector2(850, 290)
	nico().facing = 1
	await frames(2)
	nico()._grab_enemy(thrown)
	await frames(20)
	nico().throw_carried()
	check(await until(func(): return show.stars.out == 3, 90), "curb: a man thrown over is out as well")
	await frames(16)
	check(show.sign[1] == "THROW", "curb: and it was a THROW (%s)" % [show.sign])
	await frames(40)
	tent.set_rules([])
	await frames(3)
	check(room().things.all(func(x): return not "arc" in x), "curb: nobody is still being passed along")
	tent.give_up()
	await frames(40)
	tidy("curb")

func _lap() -> void:
	await quiet_ring(3)
	for side in [-1, 1]:
		show.points = 60.0
		var hp := nico().hp
		nico().position = Vector2(640.0 + side * 272.0, 290)
		await frames(2)
		nico().invuln = 0
		nico().receive_hit(enemies()[0], {"knockdown": true, "kb": 150, "launch": 150}, 0.0, side)
		check(await until(func(): return nico().has_meta("scripted_freeze"), 30), "lap: he goes over himself (%d)" % side)
		await frames(50)
		check(absf(nico().position.x - 640.0) > 300.0, "lap: into somebody's lap")
		if side == 1:
			await snap("lap")
		check(await until(func(): return not nico().has_meta("scripted_freeze"), 150), "lap: and comes back")
		check(nico().hp == hp and absf(nico().position.x - 640.0) < 297.0, "lap: unhurt")
		check(show.points <= 50.0, "lap: it costs him applause (%s)" % show.points)
		await frames(40)
	check(told("air", "lap") == 2, "lap: Tess sees it")
	tent.give_up()
	await frames(40)
	tidy("lap")

func _above() -> void:
	await quiet_ring(4)
	await snap("springs")
	var tops: Array = []
	for at in [Vector2(640, 330), Vector2(470, 300)]:
		nico().position = at
		await until(func(): return nico().state == "idle" and nico().z <= 0.0, 90)
		await tap("jump")
		var top := [0.0]
		await until(func():
			top[0] = maxf(top[0], nico().z)
			return top[0] > 5.0 and nico().z <= 0.0, 200)
		tops.append(top[0])
	check(tops[1] / tops[0] > 1.5 and tops[1] / tops[0] < 1.75, "above: the trampoline, 1.6 times as high (%s)" % [tops])
	var hurt: Array = []
	for rule_on in [true, false]:
		if not rule_on:
			tent.set_rules([])
			await frames(3)
		var e: Enemy = enemies()[0]
		await until(func(): return nico().state == "idle" and e.state in ["idle", "walk"], 400)
		e.hold = true
		e.max_hp = 4000
		e.hp = 4000
		nico().position = Vector2(620, 330)
		e.position = Vector2(646, 330)
		nico().facing = 1
		await frames(2)
		show.points = 20.0
		await tap("jump")
		await frames(6)
		await tap("kick")
		await until(func(): return e.hp < 4000, 60)
		hurt.append(4000 - e.hp)
		await frames(16)
		if rule_on:
			check(show.sign[1] == "FLYING KICK" and show.points >= 32.0, "above: twice the points (%s, %s)" % [show.points, show.sign])
			check(show.stars.get("above", 0) == 1, "above: and it counts")
	check(absf(float(hurt[0]) / maxf(hurt[1], 1.0) - 2.0) < 0.15, "above: twice the damage (%s)" % [hurt])
	check(room().things.all(func(x): return not x is AfterThing), "above: the trampolines go with the rule")
	tent.give_up()
	await frames(40)
	tidy("above")

func _lamps() -> void:
	await quiet_ring(5)
	var r: BtRule = tent.rule("lamps")
	check(room().work_lights.size() == 4 and r.lit() == 4, "lamps: four of them burn")
	for i in 4:
		r.put_out(i)
	await frames(3)
	check(r.lit() == 0 and told("air", "dark") == 1 and told("air", "lamp") >= 1, "lamps: all dark, and Tess says so")
	await frames(40)
	await snap("dark")
	check(await does("kick", 2, 2) == 0.0, "lamps: nobody claps for what he cannot see")
	for b in ["punch", "kick", "interact"]:
		var i := ["punch", "kick", "interact"].find(b)
		var l: Node2D = room().work_lights[i]
		await until(func(): return nico().state == "idle", 60)
		nico().position = Vector2(l.position.x - 16.0, 232)
		nico().facing = 1
		await frames(3)
		await tap(b)
		await frames(20)
		check(room().work_lights[i].lit, "lamps: %s lights it again" % b)
	check(told("small", "lamp") == 3 and told("air", "relit") >= 1, "lamps: three small answers")
	await frames(40)
	await snap("lit")
	r.light(3)
	for e in enemies():
		e.hold = false
	r.clock = 1
	check(await until(func(): return is_instance_valid(r.mole), 120), "lamps: a mole has an errand")
	nico().position = Vector2(900, 340)
	check(await until(func(): return r.lit() < 4, 700), "lamps: and puts one out")
	check(enemies().filter(func(e): return not e.errand.is_empty()).size() <= 1, "lamps: one at a time")
	r.light(0)
	r.light(1)
	r.light(2)
	r.light(3)
	r.mole = null
	r.clock = 1
	await until(func(): return is_instance_valid(r.mole), 120)
	var m: Enemy = r.mole
	if is_instance_valid(m):
		m.receive_hit(nico(), {"kb": 20, "hitstun": 10}, 1.0, 1)
		await frames(30)
		check(m.errand.is_empty() and r.lit() == 4, "lamps: one blow stops him")
	tent.set_rules([])
	await frames(3)
	check(room().work_lights.is_empty() and room().offers.filter(func(o): return str(o.id).begins_with("bt_lamp")).is_empty(), "lamps: nothing stays behind")
	tent.give_up()
	await frames(40)
	check(room().vis._dark_target == 1.0, "lamps: and it is light")
	tidy("lamps")

func _barrels() -> void:
	await quiet_ring(7)
	var r: BtRule = tent.rule("barrels")
	for b in ["punch", "kick"]:
		park()
		nico().position = Vector2(820, 300)
		nico().facing = -1
		enemies()[0].position = Vector2(560, 300)
		var hp: int = enemies()[0].hp
		r.clock = 1
		check(await until(func(): return is_instance_valid(r.keg), 60), "barrels: one comes")
		await frames(50)
		if b == "punch":
			await snap("barrel")
		check(room().lane_hazards.size() == 1 and nico().hp == nico().max_hp, "barrels: its lane is marked first")
		await until(func(): return not is_instance_valid(r.keg) or r.keg.position.x > 780.0, 200)
		await tap(b)
		await frames(3)
		check(is_instance_valid(r.keg) and r.keg.his, "barrels: %s in time knocks it back" % b)
		await until(func(): return not is_instance_valid(r.keg) or r.keg.done, 200)
		check(not is_instance_valid(enemies()[0]) or enemies()[0].hp < hp, "barrels: into his friends")
		await frames(80)
	check(told("small", "return") == 2, "barrels: two small answers")
	park()
	nico().position = Vector2(820, 300)
	nico().facing = -1
	r.clock = 1
	await until(func(): return is_instance_valid(r.keg) and r.keg.position.x > 740.0, 200)
	act("guard", true)
	check(await until(func(): return not is_instance_valid(r.keg) or r.keg.mode == 1, 90), "barrels: GUARD catches it")
	await snap("caught")
	act("guard", false)
	await tap("punch")
	await frames(2)
	check(is_instance_valid(r.keg) and r.keg.his, "barrels: PUNCH throws it back")
	await frames(120)
	park()
	nico().position = Vector2(820, 300)
	nico().invuln = 0
	var got := [0]
	room().nico_hit.connect(func(_a, res, down, _d): got[0] += int(res == "hit" and down))
	god = false
	r.clock = 1
	check(await until(func(): return got[0] > 0, 300), "barrels: whoever stands there is bowled over")
	god = true
	await frames(100)
	r.clock = 1
	await until(func(): return is_instance_valid(r.keg) and not r.keg.done, 60)
	nico().position = Vector2(820, 240)
	await frames(200)
	check(got[0] == 1, "barrels: out of its lane nothing happens")
	r.clock = 1
	await until(func(): return is_instance_valid(r.keg) and not r.keg.done, 60)
	await frames(30)
	tent.give_up()
	await frames(40)
	tidy("barrels")

func _turns() -> void:
	await quiet_ring(8)
	tent.company.tess.every = 1 << 20      # she who fights along has the evening off: another one stands in for her
	tent.company.tess.strike_cd = 1 << 20
	var tess: NPC = room().spawn_npc("tess", "tess", Vector2(600, 300), {})
	var foe: Enemy = enemies()[0]
	await does("kick")
	var p := show.points
	foe.receive_hit(tess, {"kb": 10, "hitstun": 10}, 4.0, 1)
	await frames(3)
	check(told("turn") >= 1 and show.points == p + 3.0, "turns: her hit, +3 (%s)" % (show.points - p))
	check(w.hud.trick_sign.last == "TESS" and w.hud.trick_sign.old == "KICK", "turns: the right plate reads TESS")
	await snap("tess")
	check(await does("kick") == 6.0, "turns: after hers even the same is new")
	check(await does("kick") == -3.0, "turns: once")
	foe.receive_hit(tess, {"kb": 10, "hitstun": 10}, 4.0, 1)
	await frames(200)
	check(w.hud.trick_sign.last == "KICK", "turns: after three seconds it is over")
	room().remove_npc(tess)
	tent.give_up()
	await frames(40)
	tidy("turns")

## Knocked out in the middle, three times in a row: the ring is as it was at the bell, whatever the rule has put into it.
func _again() -> void:
	for no in [3, 4, 5, 7]:
		await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
		await curtain_up(no)
		for i in 2:
			await until(func(): return tent.men.size() >= 3, 400)
			show.add(200.0)
			show.points = 70.0
			if no == 5:
				tent.rule("lamps").put_out(1)
			if no == 7:
				tent.rule("barrels").clock = 1
			await frames(30)
			floor_him()
			await press_sheet("go")
			check(await until(func(): return tent.state == "bout", 300), "again %d: AGAIN" % no)
			await frames(2)
			check(show.points == 20.0 and show.sign == ["", ""] and show.gifts.is_empty() and room().pickups.is_empty() and show.stars.is_empty(), "again %d: a fresh house" % no)
			check(tent.rules.size() == 1 and room().work_lights.size() == (4 if no == 5 else 0), "again %d: the rule once" % no)
			check(room().things.filter(func(x): return x is AfterThing and x.pic != "peanuts").size() == {4: 2, 5: 4}.get(no, 0), "again %d: its things once (%s)" % [no, room().things.map(func(x): return x.get("pic"))])
			check(no != 5 or tent.rule("lamps").lit() == 4, "again %d: all lamps burn" % no)
		floor_him()
		await press_sheet("stay")
		await frames(40)
		tidy("again %d" % no)

## Whoever does nothing sees it end.
func _still() -> void:
	for no in [5, 7]:
		await evening("bw_bigtop", "x:900", {"level": 14, "lamps": 28})
		await curtain_up(no)
		god = false
		check(await until(func(): return w.top_menu() is ResultSheet, 9000), "still %d: he is knocked out" % no)
		god = true
		await press_sheet("stay")
		await frames(40)
		tidy("still %d" % no)

func _leave() -> void:
	for no in [2, 3, 4, 5, 7, 8]:
		await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
		await curtain_up(no)
		await frames(120)
		show.gift()
		await frames(20)
		tent.give_up()
		await frames(40)
		check(not w.hud.trick_sign.visible and not room().pickups.any(func(q): return q.kind == "weapon"), "leave %d: nothing on the screen or in the ring" % no)
		tidy("leave %d" % no)

func _words() -> void:
	var o: Dictionary = Content.after.bigtop
	for e in o.air:
		for k in o.air[e]:
			check(str(o.air[e][k][2]).length() <= 100, "words: %s %s is short enough" % [e, k])
	for k in o.air_pool:
		for r in o.air_pool[k]:
			check(str(r[2]).length() <= 100, "words: pool %s is short enough" % k)
	for r in Content.bubbles.bt_house:
		check(str(r[1]).length() <= 80, "words: a shout is short enough")
	for id in Content.short:
		if str(id).begins_with("bt_hint_"):
			check(str(Content.short[id]).length() <= 64, "words: %s is a hint, not a page" % id)
	await frames(1)

# ---------------------------------------------------------------- one button from the first bell to the guest
func one_button(no: int, button: String, level: int) -> void:
	await evening("bw_bigtop", "x:900", {"level": level, "lamps": 28})
	await curtain_up(no)
	var t0: int = Engine.get_physics_frames()
	check(await brawl(button, func(): return tent.state == "guest" or tent.state == "hello", 14000), "%d %s: both bouts are won at level %d (%s)" % [no, button, level, tent.state])
	print("NOTE evening %d %s level %d: two bouts %d s, stars %s, bravos %d" % [no, button, level, (Engine.get_physics_frames() - t0) / 60, show.stars, int(show.stars.get("bravo", 0))])
	tent.give_up()
	await frames(40)
	tidy("%d %s" % [no, button])

func _e2_punch() -> void:
	await one_button(2, "punch", 14)
func _e2_kick() -> void:
	await one_button(2, "kick", 30)
func _e3_punch() -> void:
	await one_button(3, "punch", 30)
func _e3_kick() -> void:
	await one_button(3, "kick", 14)
func _e4_punch() -> void:
	await one_button(4, "punch", 14)
func _e4_kick() -> void:
	await one_button(4, "kick", 30)
func _e5_punch() -> void:
	await one_button(5, "punch", 30)
func _e5_kick() -> void:
	await one_button(5, "kick", 14)
func _e7_punch() -> void:
	await one_button(7, "punch", 14)
func _e7_kick() -> void:
	await one_button(7, "kick", 30)

# ---------------------------------------------------------------- two players
## Three tricks in turn, PUNCH PUNCH PUNCH, KICK, PUNCH KICK, by somebody who reads the sign: when he stands still again he does the one
## that does not hang there.
func three_in_turn(cond: Callable, max_frames: int) -> bool:
	var ways := {"COMBO": ["punch", "punch", "punch"], "KICK": ["kick"], "ROUNDHOUSE": ["punch", "kick"]}
	var move: Array = []
	var t := 0
	var calm := 0
	while t < max_frames and not cond.call():
		var p := nico()
		var near: Enemy = null
		for e in enemies():
			if near == null or e.position.distance_to(p.position) < near.position.distance_to(p.position):
				near = e
		var d := near.position - p.position if near != null else Vector2.INF
		if near == null or not p.state in ["idle", "walk", "run", "attack"]:
			steer(Vector2.ZERO)
			move = []
			await frames(4)
			t += 4
			continue
		calm = calm + 2 if p.state != "attack" else 0
		if move.is_empty() and p.state != "attack" and absf(d.x) < 30.0 and absf(d.y) < 9.0:
			steer(Vector2.ZERO if signf(d.x) == float(p.facing) else Vector2(signf(d.x), 0))
			if calm >= 14:
				for word in ["COMBO", "KICK", "ROUNDHOUSE"]:
					if move.is_empty() and not show.knows(word):
						move = ways[word].duplicate()
				calm = 0
		elif move.is_empty() and p.state != "attack":
			steer(Vector2(0.0 if absf(d.x) < 22.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
		if not move.is_empty():
			steer(Vector2.ZERO)
			await tap(move.pop_front(), 2)
			await frames(9)
			t += 11
		await frames(2)
		t += 2
	steer(Vector2.ZERO)
	return cond.call()

func play_as(bot: String, cond: Callable, limit: int) -> void:
	if bot == "three":
		await three_in_turn(cond, limit)
	else:
		await brawl("punch", cond, limit)

## What the house has counted so far: how often every trick, what it was worth together, what he took.
func ledger() -> String:
	if show == null:
		return "gone"
	var names := {}
	var sum := 0.0
	for x in show.told:
		if x[0] in ["trick", "hurt"]:
			names[x[1]] = int(names.get(x[1], 0)) + 1
		if x[0] == "trick":
			sum += float(x[2])
	return "%s, tricks worth %d, %d ticks" % [names, sum, show.t - 1000]

func _bots() -> void:
	var runs := maxi(1, int(OS.get_environment("RUNS")))
	var who := OS.get_environment("BOT")
	for bot in ([who] if who != "" else ["three", "punch"]):
		var got: Array = []
		var secs: Array = []
		for i in runs:
			await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
			await curtain_up(1)
			god = false
			var t0: int = Engine.get_physics_frames()
			var done := func(): return tent.state in ["pause", "over"]
			await play_as(bot, done, 6000)
			var n := int(show.stars.get("bravo", 0)) if show != null else 0
			print("NOTE bout: ", ledger())
			tent.give_up()
			await frames(20)
			await curtain_up(1, 2)
			var end := func(): return tent.state == "over" or tent.state == ""
			await play_as(bot, end, 9000)
			n += int(show.stars.get("bravo", 0)) if show != null else 0
			print("NOTE guest: ", ledger())
			got.append(n)
			secs.append((Engine.get_physics_frames() - t0) / 60)
			tent.give_up()
			god = true
			await frames(30)
		print("NOTE bot %s: BRAVOS in the first bout and the main event %s, seconds %s" % [bot, got, secs])
		if bot == "three":
			check(got.filter(func(n): return n >= 3).size() * 5 >= runs * 3, "bots: three in turn reach the star in most runs %s" % [got])
		else:
			check(got.all(func(n): return n <= 1), "bots: PUNCH alone at most one %s" % [got])

# ---------------------------------------------------------------- the whole count
## Three and two BRAVOS, seven men over the curb and twelve hits from the air, by blows alone: his own buttons fill the lamps.
func _whole_count() -> void:
	for no in [1, 5]:
		await quiet_ring(no)
		await _until_star("bt_%db" % no, func(i): return ["punch", "punch", "punch", "kick", "jump", "run"][i % 6])
	await quiet_ring(4)
	await _until_star("bt_4b", func(_i): return "jump")
	await quiet_ring(3)
	await _until_star("bt_3b", func(_i): return "curb")

func _until_star(star: String, what: Callable) -> void:
	god = true
	var i := 0
	while not GameState.has_flag(star) and i < 260:
		var foes: Array = enemies().filter(func(e): return e.state in ["idle", "walk"])
		if foes.is_empty():
			await frames(4)
			i += 1
			continue
		var e: Enemy = foes[i % foes.size()]
		e.hold = true
		e.hp = e.max_hp
		var how: String = what.call(i)
		i += 1
		await until(func(): return nico().state == "idle" and nico().z <= 0.0, 120)
		if how == "curb":                        # his back to the curb, and three blows with the feet and hands: the third one floors
			e.position = Vector2(916, 290)
			e.vel = Vector2.ZERO
			nico().position = Vector2(892, 290)
			nico().facing = 1
			for k in 3:
				await tap("punch", 2)
				await frames(11)
			await frames(30)
			continue
		nico().position = Vector2(620, 300)
		e.position = Vector2(646 if how != "run" else 720, 300)
		e.vel = Vector2.ZERO
		nico().facing = 1
		await frames(2)
		match how:
			"jump":
				await tap("jump")
				await frames(6)
				await tap("kick")
				await frames(30)
			"run":
				act("run", true)
				steer(Vector2(1, 0))
				await frames(16)
				await tap("punch", 2)
				steer(Vector2.ZERO)
				act("run", false)
				await frames(24)
			_:
				await tap(how, 2)
				await frames(12)
	check(GameState.has_flag(star), "whole_count: %s with his own hands and feet (%s, %d)" % [star, show.stars, i])
	tent.give_up()
	await frames(60)
	tidy("whole_count " + star)
