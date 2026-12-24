extends "res://tests/after_base.gd"
## Four guests of the Big Top: Duke and his pancake, the Pike sisters and their tuna, Otto the bull, Jett on the trapeze
## (scripts/after/bt_guest.gd, bt_duke.gd, bt_pikes.gd, bt_otto.gd, bt_jett.gd). Every trick move by move, every main event with one
## button, and what happens when somebody leaves in the middle of it.
##
## MEASURE=1:18:punch,3:30:clever,.. with ONLY=measure plays these main events and prints how long they take and what they cost Nico
## (evening, level, punch / kick / clever: somebody who answers every trick).

const PARTS := ["whole_count", "duke", "pikes", "ten", "otto", "jett", "duke_wins", "pikes_wins", "otto_wins", "jett_wins", "broken_1", "broken_2",
	"broken_3", "broken_4", "idle", "company", "drummer", "measure"]

var lost := 0                        # health Nico has lost since _guest_in()

# ---------------------------------------------------------------- helpers
## The main event of evening `no`. The guest does nothing of his own until a test sets his clock.
func _guest_in(no: int, level: int = 18, quiet: bool = true) -> Node:
	await evening("bw_bigtop", "x:900", {"level": level, "lamps": 28})
	Settings.show_hints = OS.get_environment("SNAP") != ""
	var t: Node = await curtain_up(no, 2)
	lost = 0
	nico().damaged.connect(func(_a, n): lost += n)
	if quiet:
		_hush(t)
	return t

## They stand where they are, and their clocks do not run.
func _hush(t: Node) -> void:
	for g in t.guests:
		g.clock = 1 << 30
		g.b.hold = true

## His trick now. Waits until it has begun.
func _call(g: BtGuest) -> void:
	g.b.hold = false
	g.clock = 0
	check(await until(func(): return g.trick_on, 200), "%s: the trick begins" % g.id)

func _over(g: BtGuest, limit: int = 1500) -> bool:
	var ok: bool = await until(func(): return not g.trick_on, limit)
	for x in After.parts.bigtop.guests:
		x.clock = 1 << 30
		x.b.hold = true
	return ok

func _things(what: String) -> Array:
	return room().things.filter(func(x): return is_instance_valid(x) and x is AfterThing and x.pic == what)

func _told(t: Node, kind: String) -> int:
	return t.show.told.filter(func(x): return x[0] == kind).size()

## Does a bubble with these words stand in the ring?
func _says(text: String) -> bool:
	return room().bubbles.any(func(x): return is_instance_valid(x) and not x.is_queued_for_deletion() and x._label.text.replace("\n", " ").contains(text))

func _place(a: Actor, x: float, y: float) -> void:
	a.position = Vector2(x, y)
	a.vel = Vector2.ZERO

## Fights like brawl(), but `extra` is asked first in every round: true = it has done something itself.
func _fight(button: String, cond: Callable, limit: int, extra: Callable = Callable()) -> bool:
	var from := room().ticks
	while not cond.call() and room() != null and room().ticks - from < limit:
		if not extra.is_valid() or not await extra.call():
			await brawl(button, cond, 4)
	steer(Vector2.ZERO)
	return cond.call()

## Somebody who has understood the trick of the evening and answers it with one button.
func _clever(t: Node, no: int) -> bool:
	var p := nico()
	var g = t.guests[0]
	match no:
		1:
			if is_instance_valid(g.ring):
				var d: Vector2 = g.ring.position - p.position
				if absf(d.x) > 12.0 or absf(d.y) > 6.0:
					await _step(d)
					return true
		2:
			var lou = t.guests[1]
			if is_instance_valid(lou.strip) and is_instance_valid(lou.tuna):
				var dy: float = lou.strip.position.y - p.position.y
				var off: float = lou.tuna.position.x - p.position.x
				if absf(dy) > 5.0:
					await _step(Vector2(0, dy))
				elif lou.tuna.frame == 0 and signf(off) != float(p.facing) and absf(off) > 8.0:
					await _step(Vector2(off, 0))
				elif absf(off) < 66.0 and lou.tuna.frame == 0 and lou.tuna.lift < 30.0:
					steer(Vector2.ZERO)
					await tap("punch", 2)
				else:
					steer(Vector2.ZERO)
					await frames(1)
				return true
		3:
			if is_instance_valid(g.lane):
				if g.lane.hot() and absf(g.lane.position.y - p.position.y) < 26.0:
					await _step(Vector2(0, 40.0 if g.lane.position.y < 285.0 else -40.0))
					return true
				if g.lane.hot():
					steer(Vector2.ZERO)
					await frames(1)
					return true
		4:
			if is_instance_valid(g.strip) and g.hangs:
				var dx: float = 640.0 - p.position.x
				var near: float = absf(g.b.position.x - p.position.x)
				if absf(dx) > 20.0 and not g.strip.hot():
					await _step(Vector2(dx, 0))
				elif g.strip.hot() and near < 150.0 and p.z <= 0.0:
					steer(Vector2.ZERO)
					await tap("jump", 2)
				elif p.z > 14.0:
					await tap("kick", 2)
				else:
					steer(Vector2.ZERO)
					await frames(1)
				return true
	return false

func _step(d: Vector2) -> void:
	steer(Vector2(0.0 if absf(d.x) < 8.0 else signf(d.x), 0.0 if absf(d.y) < 3.0 else signf(d.y)))
	await frames(2)

## A whole main event. Returns [seconds, Nico's lives, stars].
func _whole(no: int, level: int, how: String) -> Array:
	var t: Node = await _guest_in(no, level, false)
	var from: int = room().ticks
	var by := {}                       # what it was that hurt him, in hundredths of a life
	nico().damaged.connect(func(a, n):
		var what: String = a.last_attacker.atk_id if is_instance_valid(a.last_attacker) and a.last_attacker.state == "attack" else "trick"
		by[what] = int(by.get(what, 0)) + roundi(100.0 * n / GameState.max_hp()))
	var extra := Callable()
	if how == "clever":
		extra = _clever.bind(t, no)
	var won: bool = await _fight("kick" if how == "kick" else "punch", func(): return t.state == "over", 60 * 240, extra)
	var secs: float = (room().ticks - from) / 60.0
	var r := [secs, float(lost) / GameState.max_hp(), t.show.stars.duplicate(), t.guests.map(func(g): return g.tricks)]
	check(won, "evening %d at level %d is won with %s" % [no, level, how])
	print("NOTE %d:%d:%s %.0f s, %.2f lives, %s, tricks %s, %s" % [no, level, how, r[0], r[1], r[2], r[3], by])
	return r

func _wins(no: int) -> void:
	for row in [[14, "punch"], [30, "kick"]]:
		var r := await _whole(no, row[0], row[1])
		check(r[3].all(func(n): return n >= 3), "wins: his trick was seen three times")
		await press_sheet("stay")
		await frames(40)
		tidy("wins %d" % no)

func _duke_wins() -> void:
	await _wins(1)

func _pikes_wins() -> void:
	await _wins(2)

func _otto_wins() -> void:
	await _wins(3)

func _jett_wins() -> void:
	await _wins(4)

## Whoever comes to Nico after a main event has him to himself: the one he has just beaten does not stand between them.
func _drummer() -> void:
	for no in [1, 2]:
		var t: Node = await _guest_in(no)
		GameState.after["story"] = {"list": 1, "drum": 2, "stand": 0}
		for l in Content.after.lamps.lamps:
			GameState.after.lamps[l.id] = 1
		await quiet_moment()
		for g in t.guests:
			_place(g.b, 700, 280)
			g.b.hp = 1
		await brawl("punch", func(): return t.state != "guest", 2400)
		check(await until(func(): return int(GameState.after.story.drum) == 3, 3000), "drummer: he comes after evening %d" % no)
		await frames(30)
		check(enemies().is_empty(), "drummer: evening %d: nobody else stands in the ring" % no)
		await snap("drummer_%d" % no)
		check(await until(func(): return w.top_menu() is ResultSheet, 14000), "drummer: evening %d: then the sheet" % no)
		await press_sheet("stay")
		await frames(60)
		tidy("drummer %d" % no)

func _measure() -> void:
	for row in OS.get_environment("MEASURE").split(",", false):
		var c := row.split(":")
		await _whole(int(c[0]), int(c[1]), c[2])
		After.parts.bigtop.give_up()
		await frames(30)

# ---------------------------------------------------------------- Duke
func _duke() -> void:
	var t: Node = await _guest_in(1)
	var g: BtGuest = t.guests[0]
	check(g.b.held == "sausages", "duke: a string of sausages instead of the chain")
	# he alone in the ring: he eats and stands wide open
	_place(nico(), 420, 300)
	_place(g.b, 760, 270)
	g.b.hp = int(g.b.max_hp * 0.9)
	await _call(g)
	await frames(7)
	await snap("duke_1_order")
	check(await until(func(): return is_instance_valid(g.ring), 60), "duke: the gold ring opens")
	check(absf(g.ring.position.x - 590.0) < 12.0, "duke: halfway between the two (%s)" % g.ring.position)
	check(g.ring.warn == 150, "duke: 150 ticks to get there")
	await frames(118)
	await snap("duke_2_ring")
	var hp: int = g.b.hp
	check(await until(func(): return g.pose == "talk", 120), "duke: alone in it, he eats")
	check(g.b.hp > hp and t.show.stars.get("pancake", 0) == 0, "duke: it does him good, and it is not on Nico's plate")
	await frames(30)
	check(not g.b.is_hittable() == false and g.act == "stand", "duke: he is wide open meanwhile")
	check(await _over(g), "duke: the trick ends")
	# Nico in it, together with him
	_place(nico(), 560, 280)
	_place(g.b, 700, 280)
	await _call(g)
	await until(func(): return is_instance_valid(g.ring), 60)
	_place(nico(), g.ring.position.x - 14.0, g.ring.position.y)
	god = false
	nico().hp = 50
	GameState.hp = 50
	await until(func(): return not is_instance_valid(g.ring), 200)
	check(t.show.stars.get("pancake", 0) == 1 and nico().hp > 50, "duke: \"Mine!\", with Duke beside him")
	check(_told(t, "answer") == 1, "duke: the house has seen it")
	await snap("duke_3_mine")
	god = true
	await _over(g)
	check(_things("pancake").is_empty(), "duke: nothing is left of it")
	# nobody
	_place(nico(), 420, 300)
	_place(g.b, 700, 280)
	await _call(g)
	await until(func(): return is_instance_valid(g.ring), 60)
	await frames(130)
	g.cost(g.b, 0.01, 1)
	await until(func(): return not is_instance_valid(g.ring), 100)
	check(t.show.stars.get("pancake", 0) == 1 and _things("pancake").size() == 1, "duke: floored in front of it: it lies in the sawdust")
	await frames(8)
	check(_says("Five-second rule!"), "duke: \"Five-second rule!\", from the floor")
	await snap("duke_4_floor")
	await _over(g)
	# nose to nose in a corner: the ring still opens away from both
	_place(nico(), 362, 340)
	_place(g.b, 392, 340)
	await _call(g)
	await until(func(): return is_instance_valid(g.ring), 60)
	check(g.ring.position.distance_to(nico().position) > 55.0 and g.ring.position.distance_to(g.b.position) > 55.0, "duke: at least sixty from each (%s)" % g.ring.position)
	await _over(g)
	# the pups: never more than two, and they go home with him
	g.b.hold = false
	for share in [0.7, 0.45, 0.2]:
		g.tricks = 3
		g.b.hp = int(g.b.max_hp * share)
		await frames(90)
	var pups := enemies().filter(func(e): return not e is Boss)
	check(pups.size() == 2, "duke: two pups, not six (%d)" % pups.size())
	g.b.hp = 1
	await until(func(): return t.state == "over", 200)
	check(t.state == "over" and pups.all(func(e): return not is_instance_valid(e) or e.dead or e.leaving != 0), "duke: he has tapped out, and they go home")
	await press_sheet("stay")
	await frames(30)
	tidy("duke")

# ---------------------------------------------------------------- the sisters
func _tuna_up(t: Node, y: float = 290.0) -> void:
	_place(nico(), 640, y)
	_place(t.guests[0].b, 560, 270)
	_place(t.guests[1].b, 720, 270)
	t.guests[0].b.hold = false
	await _call(t.guests[1])
	check(await until(func(): return is_instance_valid(t.guests[1].strip), 260), "pikes: they stand at both ends")

func _pikes() -> void:
	var t: Node = await _guest_in(2)
	var rhea: BtGuest = t.guests[0]
	var lou: BtGuest = t.guests[1]
	check(lou.sister() == rhea and rhea.sister() == lou, "pikes: they know each other")
	# out of the lane: four crossings, and nobody is hurt
	await _tuna_up(t)
	check(absf(rhea.b.position.x - 380.0) < 16.0 and absf(lou.b.position.x - 900.0) < 16.0, "pikes: Rhea west, Lou east")
	check(lou.strip.warn == 70, "pikes: 70 ticks of gold")
	await frames(40)
	await snap("pikes_1_fresh")
	_place(nico(), 640, 330)
	var before := lost
	var far := [0.0, 0]
	while lou.trick_on and is_instance_valid(lou.tuna):
		if lou.tuna.position.x < 420.0 and far[0] >= 0.0:
			far = [-1.0, far[1] + 1]
		elif lou.tuna.position.x > 860.0 and far[0] <= 0.0:
			far = [1.0, far[1] + 1]
		await frames(2)
	check(far[1] >= 4 and lost == before, "pikes: to and fro, and past him (%d)" % far[1])
	await _over(lou)
	check(rhea.tricks == lou.tricks and not rhea.trick_on, "pikes: both have counted it")
	# in the lane, asleep
	await _tuna_up(t)
	check(await until(func(): return nico().state == "knockdown", 400), "pikes: a fish in the face")
	check(absf(float(lost - before) / GameState.max_hp() - 0.08) < 0.02, "pikes: eight percent (%d)" % (lost - before))
	await frames(24)
	await snap("pikes_2_eye")
	await _over(lou)
	await frames(80)
	# PUNCH in time
	for sender in 2:
		await _tuna_up(t)
		var hp: int = lou.b.hp
		var x: float = lou.tuna.position.x
		nico().facing = 1
		check(await until(func(): return absf(lou.tuna.position.x - nico().position.x) < 50.0, 400), "pikes: here she comes")
		await tap("punch" if sender == 0 else "kick", 3)
		check(await until(func(): return t.show.stars.get("tuna", 0) == sender + 1, 20), "pikes: return to sender")
		if sender == 0:
			await frames(8)
			await snap("pikes_3_return")
		check(await until(func(): return lou.b.state == "knockdown", 200), "pikes: into Lou, who threw her")
		check(lou.b.hp < hp and x > 640.0, "pikes: that hurt")
		await until(func(): return lou.b.lying, 60)
		await frames(8)
		check(_says("BRENDA!"), "pikes: \"BRENDA! How could you!\"")
		if sender == 1:
			await snap("pikes_5_brenda")
		await _over(lou)
		await frames(100)
	# over it
	await _tuna_up(t)
	before = lost
	await until(func(): return absf(lou.tuna.position.x - nico().position.x) < 46.0, 400)
	await tap("jump", 3)
	await frames(40)
	check(lost == before and lou.tuna.position.x < 600.0, "pikes: JUMP, and she passes under him")
	await _over(lou)
	# Lou floored with the fish in her arms
	await _tuna_up(t)
	lou.cost(lou.b, 0.01, 1)
	check(await _over(lou, 200), "pikes: floored, she drops it")
	check(_things("tuna").is_empty() and room().lane_hazards.is_empty(), "pikes: the ring is empty again")
	t.give_up()
	await frames(30)
	tidy("pikes")

## One sister down: ten seconds for the other one.
func _ten() -> void:
	for quick in [true, false]:
		var t: Node = await _guest_in(2)
		var rhea: BtGuest = t.guests[0]
		var lou: BtGuest = t.guests[1]
		check(lou._mark() > lou.b.max_hp * 0.7, "ten: her health stops at 80 percent first")
		for g in t.guests:
			g.tricks = 3
		lou.b.hp = 1
		await until(func(): return lou.out, 60)
		await frames(70)
		if quick:
			await snap("pikes_4_ten")
		check(w.hud.timer_label.text == "9", "ten: the clock runs (%s)" % w.hud.timer_label.text)
		check(lou.b.state == "knockdown", "ten: Lou stays where she fell")
		check(rhea.moves().any(func(m): return m[0] == "e_throw"), "ten: Rhea throws fish as well now")
		if not quick:
			await until(func(): return w.hud.timer_label.text == "", 700)
			check(rhea.left == 0 and not rhea.out, "ten: the ten seconds are over, the fight is not")
			rhea.b.hold = true
			await frames(120)
			check(lou.b.state == "knockdown" and not rhea.trick_on, "ten: nobody plays catch alone")
		rhea.b.hp = 1
		await until(func(): return t.state == "over", 90)
		check(t.show.stars.get("both", 0) == (1 if quick else 0), "ten: both within ten seconds: %s" % quick)
		await frames(3)
		check(w.hud.timer_label.text == "", "ten: the clock is gone")
		await press_sheet("stay")
		await frames(30)
		tidy("ten")

# ---------------------------------------------------------------- Otto
func _otto() -> void:
	var t: Node = await _guest_in(3)
	var g: BtGuest = t.guests[0]
	check(not g.moves().any(func(m): return m[0] == "otto_charge"), "otto: the bull stands in place of the old charge")
	# out of his way
	_place(nico(), 560, 290)
	_place(g.b, 760, 270)
	await _call(g)
	await frames(30)
	check(absf(g.b.position.y - nico().position.y) < 3.0, "otto: he follows Nico's lane")
	await snap("otto_1_gold")
	await until(func(): return g.lane.hot(), 60)
	await frames(6)
	await snap("otto_2_red")
	_place(nico(), 560, 330)
	var hp: int = g.b.hp
	check(await until(func(): return t.show.stars.get("bull", 0) == 1, 300), "otto: OVERBOARD!")
	check(g.b.position.x < 344.0 and g.b.z > 5.0, "otto: he sits in row A")
	check(absf((hp - g.b.hp) / float(g.b.max_hp) - 0.12) < 0.02, "otto: twelve percent")
	await frames(14)
	await snap("otto_3_over")
	check(await until(func(): return g.act == "stand", 300), "otto: he climbs back in")
	await frames(20)
	await snap("otto_4_back")
	check(g.b.position.x > 344.0 and g.b.z == 0.0 and g.b.is_hittable() and not g.b.frozen, "otto: and stands there wide open")
	await _over(g)
	# in his way
	_place(nico(), 700, 290)
	_place(g.b, 480, 290)
	await _call(g)
	var before := lost
	check(await until(func(): return g.act == "stand", 500), "otto: he has hit somebody and stops")
	check(lost > before and g.b.position.x > 860.0 and g.b.position.x < 936.0, "otto: at the curb, inside (%d)" % g.b.position.x)
	check(t.show.stars.get("bull", 0) == 1, "otto: that does not count")
	await _over(g)
	# walked past him: the strip turns round with Nico
	await frames(60)
	_place(nico(), 600, 290)
	_place(g.b, 500, 290)
	await _call(g)
	await frames(10)
	_place(nico(), 420, 290)
	await frames(6)
	check(g.b.facing == -1 and g.lane.position.x < 500.0, "otto: whoever walks past him has him behind him")
	# blows while he scrapes do not floor him
	g.b.receive_hit(nico(), Content.attack("dropkick"), 5.0, 1)
	check(g.b.state == "attack", "otto: two hundred and eighty pounds do not fall over")
	_place(nico(), 420, 235)
	await _over(g)
	check(t.show.stars.get("bull", 0) == 2, "otto: over the other side as well")
	t.give_up()
	await frames(30)
	tidy("otto")

# ---------------------------------------------------------------- Jett
func _jett() -> void:
	var t: Node = await _guest_in(4)
	var g: BtGuest = t.guests[0]
	check(g.b.evade == 0.4, "jett: he dodges two blows in five")
	# stepped aside three times: he bows
	_place(nico(), 560, 290)
	_place(g.b, 700, 280)
	await _call(g)
	check(await until(func(): return is_instance_valid(g.strip), 260), "jett: up the rope")
	check(g.b.position.x > 880.0 and g.b.z > 60.0 and not g.b.is_hittable(), "jett: on the farther side")
	await frames(30)
	await snap("jett_1_heads_up")
	var before := lost
	_place(nico(), 560, 335)
	check(await until(func(): return g.b.position.x < 660.0, 200), "jett: he swings")
	check(g.b.z < 34.0, "jett: low in the middle (%d)" % g.b.z)
	await snap("jett_2_low")
	var passes := [1, g.strip]
	while g.hangs:
		if is_instance_valid(g.strip) and not is_same(g.strip, passes[1]):
			passes = [passes[0] + 1, g.strip]
			_place(nico(), 560, 335 if g.strip.position.y < 300.0 else 250)
		await frames(1)
	check(passes[0] == 3 and lost == before, "jett: three passes, and none of them met him (%d)" % passes[0])
	check(g.pose in ["bow", "victory"] and g.b.position.distance_to(Vector2(640, 281)) < 20.0, "jett: \"Thank you! Thank you!\"")
	await frames(16)
	await snap("jett_3_bow")
	await _over(g)
	check(g.b.z == 0.0 and not g.b.frozen, "jett: he is one of us again")
	# in the lane, asleep
	_place(nico(), 640, 290)
	_place(g.b, 700, 280)
	await _call(g)
	check(await until(func(): return nico().state == "knockdown", 500), "jett: boots first")
	check(absf(float(lost - before) / GameState.max_hp() - 0.06) < 0.02, "jett: six percent (%d)" % (lost - before))
	# the second pass: off the bar
	await until(func(): return is_instance_valid(g.strip) and g.strip.t < 5, 200)
	var off: bool = await _fight("kick", func(): return t.show.stars.get("bar", 0) == 1, 900, _clever.bind(t, 4))
	check(off, "jett: JUMP, then KICK, and he is off the bar")
	await frames(6)
	await snap("jett_4_off")
	check(await until(func(): return _says("I MEANT to!"), 150), "jett: \"I MEANT to!\"")
	check(await until(func(): return g.act == "stand" and g.b.state == "idle", 200), "jett: he sits up")
	check(g.b.is_hittable() and g.b.z == 0.0, "jett: he sits in the sawdust, wide open")
	await frames(20)
	await snap("jett_5_stars")
	await _over(g)
	check(_things("trapeze").is_empty() and room().lane_hazards.is_empty(), "jett: the ring is empty again")
	t.give_up()
	await frames(30)
	tidy("jett")

# ---------------------------------------------------------------- in the middle of it
## Knocked out in the middle of the trick, at three different moments, AGAIN each time; then he gives up in the middle of it.
func _broken(no: int) -> void:
	var t: Node = await _guest_in(no)
	for wait in [30, 110, 190, 270]:
		var g: BtGuest = t.guests[-1]
		_place(nico(), 560, 290)
		await _call(g)
		await frames(wait)
		if wait == 270:
			break
		floor_him()
		await until(func(): return w.top_menu() is ResultSheet, 900)
		var left: Array = room().things.filter(func(q): return not q in t.show.gifts and not str(q.get("pic")) in ["peanuts", "coin_hat", "trampoline"])      # what the front row has thrown may stay, and what belongs to the evening
		check(left.is_empty() and room().lane_hazards.is_empty(), "broken %d at %d: nothing of the trick is left (%s, %s)" % [no, wait,
			left.map(func(q): return q.get("pic")), room().lane_hazards.size()])
		await press_sheet("go")
		god = true
		check(await until(func(): return t.state == "guest", 300), "broken %d: AGAIN" % no)
		await frames(10)
		_hush(t)
		check(t.guests.all(func(x): return x.tricks == 0 and not x.b.frozen and x.b.z == 0.0 and x.b.visible), "broken %d: a fresh guest" % no)
		check(not nico().frozen and nico().hp == GameState.max_hp(), "broken %d: a fresh Nico" % no)
	t.give_up()
	await frames(60)
	tidy("broken %d" % no)

func _broken_1() -> void:
	await _broken(1)

func _broken_2() -> void:
	await _broken(2)

func _broken_3() -> void:
	await _broken(3)

func _broken_4() -> void:
	await _broken(4)

## Whoever does nothing at all sees it end.
func _idle() -> void:
	for no in [1, 2, 3, 4]:
		var t: Node = await _guest_in(no, 18, false)
		god = false
		var from: int = room().ticks
		check(await until(func(): return w.top_menu() is ResultSheet, 60 * 120), "idle %d: it comes to an end" % no)
		print("NOTE idle %d: %.0f s" % [no, (room().ticks - from) / 60.0])
		await press_sheet("stay")
		god = true
		await frames(30)
		check(t.state == "", "idle %d: over" % no)
		tidy("idle %d" % no)

## Evening 8 and the open ring: they look in for one trick, short, and somebody else stands in the ring as well.
func _company() -> void:
	var t: Node = await _guest_in(1)
	var others := {"otto": [], "jett": [], "duke": []}
	for id in others:
		var b: Boss = t.guest(id, Vector2(700, 260), 0.35)
		b.brain.visit = 20
		check(await until(func(): return b.brain.trick_on, 200), "company: %s comes for his trick" % id)
		check(await until(func(): return not b.brain.trick_on, 1200), "company: %s has done it" % id)
		check(b.brain.tricks == 1 and b.brain.marks().size() == 1, "company: once, and his health waits for that one time")
		await frames(200)
		check(b.brain.tricks == 1, "company: he only boxes now")
		b.hp = 2
		for i in 40:
			if not b.brain.out:
				b.receive_hit(nico(), Content.attack("punch_a"), 20.0, 1)
				await frames(6)
		check(b.brain.out and t.state == "guest", "company: %s has tapped out, the evening goes on" % id)
		await frames(120)
		room().remove_actor(b)
	var pair: Array = ["rhea", "lou"].map(func(id): return t.guest(id, Vector2(700, 260), 0.35))
	for b in pair:
		b.brain.visit = 20
	check(await until(func(): return pair[1].brain.trick_on, 200) and pair[0].brain.sister() == pair[1].brain, "company: the sisters find each other")
	check(await until(func(): return not pair[1].brain.trick_on, 1500), "company: the tuna has been round")
	check(pair[0].brain.tricks == 1 and pair[1].brain.tricks == 1, "company: once")
	var g: BtGuest = t.guests[0]
	g.pace = 0.67
	check(g.due() == 241 or g.due() == int(1080 * 0.67), "company: the open ring shortens his clock (%d)" % g.due())
	t.give_up()
	await frames(30)
	tidy("company")

# ---------------------------------------------------------------- the whole count
## Three pancakes, three fish sent back, Otto over the curb three times, Jett off the bar twice: with the two other stars of the evening in his
## pocket the last one brings the guest's hat, there and then.
func _whole_count() -> void:
	for row in [[1, "pancake", 3, "c", "chef"], [2, "tuna", 3, "b", "rain"], [3, "bull", 3, "c", "bowler"], [4, "bar", 2, "c", "goggles"]]:
		var no: int = row[0]
		var t: Node = await _guest_in(no)
		for k in ["a", "b", "c"]:
			if k != row[3]:
				GameState.set_flag("bt_%d%s" % [no, k])
		var g: BtGuest = t.guests[1] if no == 2 else t.guests[0]
		var star := "bt_%d%s" % [no, row[3]]
		var tries := 0
		while int(t.show.stars.get(row[1], 0)) < int(row[2]) and tries < 12:
			tries += 1
			check(not GameState.has_flag(star) and not GameState.has_prize(row[4]), "whole_count: %s is not his yet" % star)
			for x in t.guests:
				x.b.hp = x.b.max_hp
			if no == 2:
				await _tuna_up(t)
			else:
				_place(nico(), 560, 290)
				_place(g.b, 720, 280)
				await _call(g)
			var from := room().ticks
			while g.trick_on and room().ticks - from < 1500:
				if not await _clever(t, no):
					steer(Vector2.ZERO)
					await frames(1)
			steer(Vector2.ZERO)
			await _over(g)
			await frames(90)
		check(GameState.has_flag(star), "whole_count: %s after %d of %d (%d tries)" % [star, t.show.stars.get(row[1], 0), row[2], tries])
		check(GameState.has_prize(row[4]), "whole_count: and the hat of the evening, %s" % row[4])
		t.give_up()
		await frames(40)
		tidy("whole_count")
