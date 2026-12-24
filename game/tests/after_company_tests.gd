extends "res://tests/after_base.gd"
## The last evening of the Big Top (scripts/after/bt_company.gd, bt_benny.gd): Tess in the ring, the line of the Front Desk, OURS!, the pairs,
## her hand, Benny, the bow, and the whole evening with one button at three levels.

const PARTS := ["five", "line", "three", "ours", "curb", "early", "punch", "kick", "hand", "kept", "again", "benny_punch", "benny_kick", "benny_14", "benny_30", "seen",
	"bow", "bow_tap", "bow_skip", "bow_again", "still", "quit", "quit_bow", "drummer6", "drummer7", "second", "all_18", "all_24", "all_30"]

var most := 0                        # fighter sheets in memory at once, and when
var fulls: Array = []

func _physics_process(_d: float) -> void:
	var n := SpriteLib.sheets().size()
	if n > most:
		most = n
		fulls = SpriteLib.sheets()

func _open(level: int = 18, from: int = 0, seen: bool = true) -> Node:
	await evening("bw_bigtop", "x:900", {"level": level, "lamps": 28})
	if seen:
		GameState.after["bigtop"] = {"met": {"8": 2}, "seen": {"bt_e8_desk": 1, "bt_benny_in": 1, "bt_hint_8": 1}}
	var t: Node = After.parts.bigtop
	t.raise(8, from)
	check(await until(func(): return t.state == "bout", 2400), "the last evening has begun")
	most = 0
	return t

## The main event, from its pair `i` on (4 = Benny).
func _pair(i: int, level: int = 18, seen: bool = true) -> Node:
	await evening("bw_bigtop", "x:900", {"level": level, "lamps": 28})
	if seen:
		GameState.after["bigtop"] = {"met": {"8": 2}, "seen": {"bt_e8_desk": 1, "bt_benny_in": 1, "bt_hint_8": 1}}
	var t: Node = After.parts.bigtop
	t.raise(8, 2, true)
	await until(func(): return t.company != null, 600)
	t.company.reached = i
	check(await until(func(): return t.state == "guest", 1800), "pair %d comes in" % i)
	most = 0
	return t

func _clock() -> float:
	return Engine.get_physics_frames() / 60.0

## Everybody in the ring stands still, for what is only about Nico and Tess.
func _nobody_moves(t: Node) -> void:
	for a in t.company._foes():
		a.hold = true
		a.seek_spot = Vector2.INF

func _count(t: Node, what: String) -> int:
	return int(t.show.stars.get(what, 0))

# ---------------------------------------------------------------- the bouts
func _line() -> void:
	var early := [0]
	(func():
		await until(func(): return After.parts.bigtop.company != null and After.parts.bigtop.company.harold != null, 1500)
		await until(func(): return w.dialogue_active(), 1500)
		early[0] = 1
		await snap("c_desk")).call()
	var t: Node = await _open(18, 0, false)
	var c: BtCompany = t.company
	check(early[0] == 1, "line: she asks him before the first bell")
	check(GameState.after.bigtop.seen.has("bt_e8_desk"), "line: Harold has been asked")
	check(c.harold.position.x == BtCompany.MIKE.x and room().find_npc("tess") == c.tess and room().batter == c.tess, "line: he is at the microphone, she is in the ring")
	await frames(60)
	await snap("c_bout1")
	check(await brawl("kick", func(): return t.bout == 1, 9000), "line: KICK alone wins the first bout")
	await until(func(): return t.state == "bout", 600)
	check(room().pickups.filter(func(x): return x.weapon_id == "cream_pie").size() == 3, "line: three pies lie there")
	check(await until(func(): return c.lined == 5 and c.line_t > 90, 900), "line: five of them have come")
	var ys: Array = t.men.map(func(e): return roundi(e.position.y))
	var xs: Array = t.men.map(func(e): return roundi(e.position.x))
	check(ys.max() - ys.min() <= 12 and absi(xs[0] - xs[4]) > 90, "line: they stand in line %s %s" % [xs, ys])
	await snap("c_line")
	check(await brawl("punch", func(): return t.bout == 2, 9000), "line: PUNCH alone wins the second")
	t.give_up()
	await frames(60)
	tidy("line")

func _three() -> void:
	var t: Node = await _open(18, 1)
	var c: BtCompany = t.company
	await until(func(): return c.lined == 5 and c.line_t > 60, 900)
	nico().position = Vector2(640 - c.line_side * 150.0, BtCompany.LANE)
	nico().facing = c.line_side
	nico().equip_weapon("cream_pie", 1)
	await frames(50)
	check(absf(c.tess.position.y - nico().position.y) < 10.0, "three: she stands in his lane")
	await snap("c_play")
	await tap("punch", 2)
	await frames(90)
	check(_count(t, "three") == 1 and GameState.has_flag("bt_8c"), "three: one throw, hit on by her, floors three (%s)" % str(c.throw))
	check(await until(func(): return t.men.size() == 5 and c.lined == -1, 1800), "three: the line does not stand there for ever")
	t.give_up()
	await frames(60)
	tidy("three")

# ---------------------------------------------------------------- OURS!
func _ours() -> void:
	var t: Node = await _pair(1)
	var c: BtCompany = t.company
	for button in ["punch", "kick"]:
		_nobody_moves(t)
		await until(func(): return nico().state == "idle" and c.swinging.is_empty(), 300)
		var hp: Array = t.guests.map(func(g): return g.b.hp)
		var had := _count(t, "ours")
		nico().position = Vector2(620, 290)
		t.guests[0].b.position = Vector2(560, 286)
		t.guests[1].b.position = Vector2(700, 296)
		t.show.warm(100.0)
		check(await until(func(): return c.mark != null, 60), "ours: the ring opens")
		_nobody_moves(t)
		await frames(50)
		if button == "punch":
			await snap("c_ring")
		nico().position = c.mark.position + Vector2(6, 2)
		await until(func(): return c.mark == null or c.mark.t >= c.mark.warn - 6, 300)
		await tap(button, 2)
		check(await until(func(): return not c.swinging.is_empty(), 20), "ours: %s and both swing" % button)
		await until(func(): return int(c.swinging.get("t", 99)) >= BtCompany.CONTACT, 30)
		if button == "punch":
			await snap("c_ours")
		await frames(16)
		if button == "punch":
			await snap("c_ours2")
		check(_count(t, "ours") == had + 1, "ours: counted")
		check(t.guests[0].b.hp < hp[0] and t.guests[1].b.hp < hp[1] and t.guests[0].b.state == "knockdown", "ours: it floors both of them %s" % str(hp))
		await frames(60)
		check(nico().calm.is_empty() and nico().control_enabled, "ours: he has himself in hand again")
		check(t.guests.all(func(g): return g.b.tired > 0 or g.b.state != "idle"), "ours: they are out of breath")
	t.give_up()
	await frames(60)
	tidy("ours")

## At the curb, when he walks away, and when he lies on the floor at that moment.
func _curb() -> void:
	var t: Node = await _pair(0)
	var c: BtCompany = t.company
	for x in [362.0, 918.0]:
		_nobody_moves(t)
		nico().position = Vector2(x, 236)
		c.tess.position = Vector2(x + (20 if x < 640 else -20), 240)
		t.show.warm(100.0)
		await until(func(): return c.mark != null, 90)
		check(c.mark != null and c.mark.position.x > 380.0 and c.mark.position.x < 900.0, "curb: the ring lies inside")
		var had := _count(t, "ours")
		steer(Vector2(1 if x < 640 else -1, 0))
		check(await until(func(): return c.mark == null, 300), "curb: he walks away, and it is over")
		steer(Vector2.ZERO)
		await frames(6)
		if x < 640:
			await snap("c_mostly")
		await frames(50)
		check(_count(t, "ours") == had, "curb: she did it alone, that is not OURS")
		check(c.swinging.is_empty() and c.tess.scripted_anim != "swing", "curb: and goes on")
	t.show.warm(100.0)
	await until(func(): return c.mark != null, 90)
	await frames(70)
	nico().receive_hit(room().hazard_actor, {"power": 0.0, "knockdown": true, "kb": 10, "launch": 120}, 1.0, 1)
	await until(func(): return nico().state == "knockdown", 10)
	var was: int = c.mark.t
	await frames(20)
	check(c.mark != null and absi(c.mark.t - was) <= 2, "curb: she waits while he lies there")
	check(await until(func(): return c.mark == null, 400), "curb: and then it goes on")
	await frames(60)
	t.show.warm(100.0)
	await until(func(): return c.mark != null, 90)
	t.give_up()
	await frames(60)
	check(room().lane_hazards.is_empty(), "curb: no ring is left")
	tidy("curb")

## BRAVO with the last man of a bout: it waits for the next bell.
func _early() -> void:
	var t: Node = await _open(18, 0)
	var c: BtCompany = t.company
	await until(func(): return t.men.size() == 4, 400)
	for e in t.men:
		e.hp = 1
	var almost := func() -> bool:      # the last man, and nobody before him, brings the house down
		var up: int = t.men.filter(func(e): return is_instance_valid(e) and not e.dead).size()
		if t.state == "bout" and up > 0:
			t.show.points = 95.0 if up == 1 else 60.0
		return t.state == "pause"
	await brawl("punch", almost, 3000)
	await frames(30)
	check(c.owed and c.mark == null, "early: BRAVO, but no ring in the pause (%d points)" % t.show.points)
	check(await until(func(): return c.mark != null, 1200), "early: it opens in the next bout")
	check(t.state == "bout" and t.bout == 1, "early: at its first man")
	t.give_up()
	await frames(60)
	tidy("early")

# ---------------------------------------------------------------- two by two
func _through(button: String) -> void:
	var t: Node = await _pair(0)
	var from := _clock()
	var seen: Array = []
	var shown := {}
	while t.state != "over" and _clock() - from < 420.0:
		var ids: Array = t.guests.map(func(g): return g.id)
		if t.state == "guest" and not ids.is_empty() and not ids in seen:
			seen.append(ids)
			print("NOTE %s: %s at %d s, sheets %d %s" % [button, ids, _clock() - from, SpriteLib.sheets().size(), SpriteLib.sheets()])
			if ids[0] == "duke":
				await snap("c_pair_" + button)
		for g in t.guests:
			if g.tricks > 0:
				shown[g.id] = g.tricks
		await brawl(button, func(): return t.state != "guest" or ids != t.guests.map(func(g): return g.id), 60)
		if t.state == "hello" and ids == ["rhea", "lou"]:
			await until(func(): return t.guests.is_empty() or t.guests[0].b.lean != 0.0, 120)
			await frames(14)
			await snap("c_home_" + button)
			await until(func(): return not t.guests.is_empty() and t.guests[0].id == "duke", 200)
			await frames(26)
			await snap("c_swap_" + button)
		elif t.state == "hello":
			await frames(10)
	print("NOTE %s: done after %d s, tricks %s, bravos %d, ours %d" % [button, _clock() - from, shown, _count(t, "bravo"), _count(t, "ours")])
	check(t.state == "over", "%s alone gets through the main event" % button)
	check(seen == [["rhea", "lou"], ["duke", "otto"], ["jett", "mae"], ["kowal", "birdie"], ["benny"]], "%s: two by two, and last Benny %s" % [button, seen])
	check(["lou", "duke", "otto", "jett"].all(func(id): return shown.get(id, 0) == 1), "%s: everybody's trick once %s" % [button, shown])
	check(most <= 8, "%s: at most eight sheets, %d %s" % [button, most, fulls])
	await press_sheet("stay")
	await frames(60)
	tidy(button)

func _punch() -> void:
	await _through("punch")

func _kick() -> void:
	await _through("kick")

# ---------------------------------------------------------------- down
func _hand() -> void:
	var t: Node = await _pair(1)
	var c: BtCompany = t.company
	await frames(120)
	floor_him()
	check(await until(func(): return c.lifting, 300), "hand: the house is quiet, and she comes")
	var gone := [0]
	check(await until(func(): gone[0] += int(not nico().visible); return c.tess.scripted_anim == "hold_hand", 240), "hand: she holds it out to him")
	for i in 70:
		gone[0] += int(not nico().visible)
		await frames(1)
	check(gone[0] == 0, "hand: he lies there all the while (%d ticks unseen)" % gone[0])
	await snap("c_hand")
	var near: Array = t.guests.filter(func(g): return absf(g.b.position.x - nico().position.x) < 78.0)
	check(near.is_empty(), "hand: everybody keeps away")
	check(await until(func(): return t.state == "guest", 300), "hand: and it goes on")
	check(nico().visible, "hand: and everybody can see him")
	check(absf(nico().hp - GameState.max_hp() * 0.35) < 3.0, "hand: with a third of his health (%d)" % nico().hp)
	check(await until(func(): return c.mark != null, 60), "hand: OURS! at once")
	check(w.top_menu() == null and not w.defeated, "hand: no sheet")
	await frames(200)
	t.company._drop_ring()
	floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "hand: only once an evening")
	await press_sheet("go")
	check(await until(func(): return t.state == "guest", 900), "hand: AGAIN")
	check(t.guests[0].id == "duke" and c.helped, "hand: the pair he fell to, not the first one again")
	check(c.tess.position.distance_to(nico().position) < 90.0 and nico().hp == GameState.max_hp(), "hand: both stand there, fresh")
	floor_him()
	await press_sheet("stay")
	await frames(60)
	tidy("hand")

## Whoever falls after the first pair goes on with the second, and with every OURS he had until then.
func _kept() -> void:
	var t: Node = await _pair(0)
	t.show.count("ours", 2)
	for g in t.guests:
		g.tricks = 9
		g.b.hp = 1
		g.tap_out()
	check(await until(func(): return t.company.reached == 1 and t.state == "guest", 1500), "kept: the second pair")
	t.show.count("ours", 1)
	t.company.helped = true
	floor_him()
	check(await until(func(): return w.top_menu() is ResultSheet, 900), "kept: NOT TONIGHT")
	await press_sheet("go")
	await until(func(): return t.state == "guest", 900)
	check(t.company.reached == 1 and int(t.show.stars.get("ours", 0)) == 2, "kept: two OURS from the pair he has beaten (%s)" % t.show.stars)
	t.give_up()
	await frames(60)
	tidy("kept")

## The same bout three times, without a trace of the last one.
func _again() -> void:
	var t: Node = await _open(14, 1)
	for i in 3:
		await until(func(): return t.men.size() == 5, 900)
		check(room().pickups.filter(func(x): return x.weapon_id == "cream_pie").size() == 3, "again: three pies, not more")
		check(room().npcs.filter(func(n): return n.npc_id == "tess").size() == 1, "again: one Tess")
		floor_him()
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "again: in a bout nobody helps him")
		await press_sheet("go")
		check(await until(func(): return t.state == "bout", 300), "again: quickly")
	t.give_up()
	await frames(60)
	tidy("again")

# ---------------------------------------------------------------- Benny
func _benny(button: String, level: int, limit: float) -> void:
	var t: Node = await _pair(4, level)
	check(t.guests.size() == 1 and t.guests[0].id == "benny" and t.guests[0].b.hat == "", "benny: he has taken the towel off")
	var from := _clock()
	await frames(60)
	if button == "punch" and level == 18:
		await snap("c_benny")
	await brawl(button, func(): return t.state != "guest", 9000)
	print("NOTE benny %s at level %d: %d s, ours %d" % [button, level, _clock() - from, _count(t, "ours")])
	check(t.state == "over" and _clock() - from <= limit, "benny: %s alone within %d s" % [button, limit])
	check(t.guests[0].b.state != "knockdown" and t.guests[0].b.hp > 1, "benny: nobody knocks him down (%s, %d)" % [t.guests[0].b.state, t.guests[0].b.hp])
	await press_sheet("stay")
	await frames(60)
	tidy("benny")

func _benny_punch() -> void:
	await _benny("punch", 18, 100.0)

func _benny_kick() -> void:
	await _benny("kick", 18, 100.0)

func _benny_14() -> void:
	await _benny("punch", 14, 100.0)

func _benny_30() -> void:
	await _benny("punch", 30, 100.0)

func _seen() -> void:
	var t: Node = await _pair(4, 18, false)
	check(GameState.after.bigtop.seen.has("bt_benny_in"), "seen: he has introduced himself")
	var b: Boss = t.guests[0].b
	var p := nico()
	t.company.tess.every = 100000
	t.company.tess.strike_cd = 100000
	t.show.hers = 0
	t.show.sign = ["", "ROUNDHOUSE"]
	var hit := func(id: String, d: Dictionary) -> int:
		b.hold = true
		b.set_state("idle")
		b.invuln = 0
		b.hp = b.max_hp
		p.position = b.position + Vector2(-24, 0)
		p.start_attack(id)
		p.atk_t = 0
		t.guests[0].told = {"what": "", "start": -99, "new": false}
		b.receive_hit(p, d, 50.0, 1)
		return b.max_hp - b.hp
	var light: int = hit.call("punch_a", {})
	var fresh: int = hit.call("punch_c", {})
	var old: int = hit.call("kick_c", {})
	await snap("c_seen")
	t.show.turn()
	var after_her: int = hit.call("kick_c", {})
	check(absi(light * 2 - fresh) <= 2 and fresh > 0, "seen: a light blow counts half (%d, %d)" % [light, fresh])
	check(old == 0, "seen: Seen it.")
	check(after_her == fresh, "seen: right after one of hers it is new")
	t.give_up()
	await frames(60)
	tidy("seen")

# ---------------------------------------------------------------- the bow
func _to_the_bow(seen: bool) -> Node:
	var t: Node = await _pair(4, 18, seen)
	t.guests[0].b.hp = t.guests[0].b._mark() if t.guests[0].b.has_method("_mark") else 2
	check(await until(func(): return t.state == "over", 200), "bow: Benny lowers his hands")
	check(await until(func(): return t.won(8), 60), "bow: the evening is his before the first word")
	return t

func _to_the_sheet(t: Node, what: String) -> void:
	check(await until(func(): return w.top_menu() is ResultSheet, 3000), what + ": the sheet comes")
	await press_sheet("stay")
	await frames(60)
	check(t.show == null and t.company == null and room().find_npc("tess") == null, what + ": everybody has gone home")
	tidy(what)

func _bow() -> void:
	var t: Node = await _to_the_bow(false)
	var c: BtCompany = t.company
	var from := _clock()
	check(await until(func(): return not c.things.is_empty(), 1200), "bow: the company comes out")
	await frames(40)
	await snap("c_row")
	check(await until(func(): return room().couple != null, 1500), "bow: without a press they bow by themselves")
	await frames(24)
	await snap("c_bow")
	check(await until(func(): return c.things.size() >= 8, 3000), "bow: flowers")
	await frames(60)
	await snap("c_flowers")
	await until(func(): return After.paying or w.top_menu() != null, 3000)
	await frames(2)
	await snap("c_last")
	check(await until(func(): return w.top_menu() is ResultSheet, 3000), "bow: and the sheet")
	var talks: Array = t.show.told.filter(func(x): return x[0] == "say" and x[1] == "bt_bow")
	check(talks.size() == 3, "bow: three times (%d)" % talks.size())
	print("NOTE bow: %d s when nobody presses anything" % (_clock() - from))
	await _to_the_sheet(t, "bow")

func _bow_tap() -> void:
	var t: Node = await _to_the_bow(false)
	var c: BtCompany = t.company
	var bows := 0
	var from := _clock()
	while bows < 3 and _clock() - from < 60.0:
		if room().offers.any(func(o): return o.id == "bow"):
			check(nico().context_short() == "TAKE A BOW", "bow_tap: the word lies on ACTION (%s)" % nico().context_short())
			await frames(14)
			if bows == 0:
				await snap("c_take")
			await tap(["interact", "punch", "kick"][bows], 2)
			check(await until(func(): return room().couple != null, 20), "bow_tap: a press, and they bow")
			bows += 1
		await frames(4)
	check(bows == 3, "bow_tap: three times")
	print("NOTE bow_tap: %d s" % (_clock() - from))
	await _to_the_sheet(t, "bow_tap")

func _bow_skip() -> void:
	for at in [20, 200, 500]:
		var t: Node = await _to_the_bow(false)
		await frames(at)
		t.company.cut = true
		var from := _clock()
		check(await until(func(): return w.top_menu() is ResultSheet, 600), "bow_skip: over at once")
		check(t.won(8) and nico().calm.is_empty() and room().couple == null, "bow_skip: and nothing is lost")
		await _to_the_sheet(t, "bow_skip")
		check(_clock() - from < 12.0, "bow_skip: quickly")

func _bow_again() -> void:
	var t: Node = await _to_the_bow(true)
	var from := _clock()
	check(await until(func(): return w.top_menu() is ResultSheet, 1500), "bow_again: short")
	print("NOTE bow_again: %d s" % (_clock() - from))
	check(_clock() - from < 16.0, "bow_again: under sixteen seconds when he has seen it")
	await _to_the_sheet(t, "bow_again")

# ---------------------------------------------------------------- nothing hangs
func _still() -> void:
	var t: Node = await _pair(1)
	god = false
	var from := _clock()
	check(await until(func(): return t.company.helped, 9000), "still: whoever stands there goes down")
	check(await until(func(): return w.top_menu() is ResultSheet, 9000), "still: twice, and it is over")
	print("NOTE still: %d s" % (_clock() - from))
	god = true
	await press_sheet("stay")
	await frames(60)
	tidy("still")

func _quit() -> void:
	for i in [0, 2, 4]:
		var t: Node = await _pair(i)
		await frames(250)
		t.give_up()
		await frames(70)
		check(room().find_npc("tess") == null, "quit: she goes home as well")
		tidy("quit %d" % i)
	var t: Node = await _pair(0)       # while the pairs change
	for g in t.guests:
		g.tricks = 1
		g.b.hp = 1
	await until(func(): return t.state == "hello", 300)
	await frames(30)
	t.give_up()
	await frames(70)
	tidy("quit between two pairs")

func _quit_bow() -> void:
	for at in [60, 260, 700]:
		var t: Node = await _to_the_bow(false)
		await frames(at)
		t.give_up()
		await frames(90)
		check(room().couple == null and not room().cutscene, "quit_bow: nobody stands there hand in hand")
		tidy("quit_bow %d" % at)

## ONLY THE SECOND BOUT, for the throw that floors three.
## The drummer comes when he comes, on the last evening too: then the company has gone home, and nobody stands in his way.
func _drummer(drum: int) -> void:
	var t: Node = await _to_the_bow(true)
	t.only = false                   # (for the test only the end of the evening was played)
	GameState.after["story"] = {"list": 1, "drum": drum, "stand": 0}
	for l in Content.after.lamps.lamps:
		GameState.after.lamps[l.id] = 1
	check(await until(func(): return int(GameState.after.story.drum) == drum + 1, 3000), "drummer %d: he comes after the last evening" % drum)
	await frames(40)
	check(room().things.all(func(x): return not is_instance_valid(x) or x.pic != "company"), "drummer %d: the company does not stand in the ring any more" % drum)
	check(t._spots.all(func(x): return is_instance_valid(x) and is_instance_valid(x.who)), "drummer %d: no light without somebody in it" % drum)
	await snap("d%d_a" % drum)
	await frames(260)
	await snap("d%d_b" % drum)
	await until(func(): return room().find_npc("tess") != null and room().room_id == "bw_bigtop" and not w.transitioning, 9000)
	await frames(60)
	await snap("d%d_c" % drum)
	check(await until(func(): return w.top_menu() is ResultSheet, 14000), "drummer %d: then the sheet" % drum)
	await press_sheet("stay")
	await frames(90)
	tidy("drummer %d" % drum)

func _drummer6() -> void:
	await _drummer(5)

func _drummer7() -> void:
	await _drummer(6)

func _second() -> void:
	await evening("bw_bigtop", "x:900", {"level": 18, "lamps": 28})
	var t: Node = After.parts.bigtop
	t.raise(8, 1, true)
	await until(func(): return t.state == "bout", 1500)
	check(await brawl("kick", func(): return t.state == "over", 9000), "second: KICK alone wins it")
	await press_sheet("stay")
	await frames(60)
	check(not GameState.after.bigtop.has("run"), "second: nothing is left open")
	tidy("second")

# ---------------------------------------------------------------- the whole evening
func _whole(level: int) -> void:
	var t: Node = await _open(level, 0)
	var from := _clock()
	var marks: Array = []
	var was := ""
	while t.state != "over" and _clock() - from < 640.0:
		var now := "%d %s" % [t.bout, t.guests.map(func(g): return g.id)]
		if now != was:
			was = now
			marks.append("%s %ds" % [now, _clock() - from])
		await brawl("punch", func(): return t.state != "bout" and t.state != "guest", 120)
		if not t.state in ["bout", "guest"]:
			await frames(10)
	print("NOTE all %d: %d s, ours %d, bravos %d, sheets %d; %s" % [level, _clock() - from, _count(t, "ours"), _count(t, "bravo"), most, marks])
	check(t.state == "over" and _clock() - from < 600.0, "all %d: PUNCH alone within ten minutes" % level)
	check(most <= 8, "all %d: at most eight sheets (%d: %s)" % [level, most, fulls])
	await press_sheet("stay")
	await frames(60)
	tidy("all")

func _all_18() -> void:
	await _whole(18)

func _all_24() -> void:
	await _whole(24)

func _all_30() -> void:
	await _whole(30)

## Five times OURS, each asked for by a full row of lamps and set off by one blow in the ring: the star, and the towel with it.
func _five() -> void:
	var t: Node = await _pair(1)
	var c: BtCompany = t.company
	for k in ["a", "c"]:
		GameState.set_flag("bt_8" + k)
	for i in 8:
		if GameState.has_flag("bt_8b"):
			break
		_nobody_moves(t)
		await until(func(): return nico().state == "idle" and c.swinging.is_empty(), 300)
		for g in t.guests:
			g.b.hp = g.b.max_hp
		nico().position = Vector2(620, 290)
		t.guests[0].b.position = Vector2(560, 286)
		t.guests[1].b.position = Vector2(700, 296)
		t.show.warm(100.0)
		await until(func(): return c.mark != null, 60)
		await frames(50)
		nico().position = c.mark.position + Vector2(6, 2)
		await until(func(): return c.mark == null or c.mark.t >= c.mark.warn - 6, 300)
		await tap(["punch", "kick"][i % 2], 2)
		await until(func(): return not c.swinging.is_empty(), 20)
		await frames(90)
	check(_count(t, "ours") == 5 and GameState.has_flag("bt_8b"), "five: OURS, five of them (%d)" % _count(t, "ours"))
	check(GameState.has_prize("towel"), "five: and Benny's towel")
	t.give_up()
	await frames(60)
	tidy("five")
