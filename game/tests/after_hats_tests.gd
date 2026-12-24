extends "res://tests/after_base.gd"
## The eight men in hats (scripts/after/call_hat.gd, hat_<xx>.gd) and what becomes of them (hats.gd). A part <xx>_punch or <xx>_kick is a
## whole call won with that one button; "ways" and "idle" and "down" are the calls that do not go as planned.
## MEASURE=1 LEVEL=14 HEAT=6 GOD=0 in the environment change how the calls are played, to see how long they last; REPEAT=10 plays only the
## fight, ten times, and counts how often it is won.

const HATS := ["oq", "cm", "iy", "nm", "ul", "fr", "bw", "up"]
const PARTS := ["oq_punch", "oq_kick", "cm_punch", "cm_kick", "iy_punch", "iy_kick", "nm_punch", "nm_kick", "ul_punch", "ul_kick", "fr_punch", "fr_kick",
	"bw_punch", "bw_kick", "up_punch", "up_kick", "idle", "down", "hang", "again", "hot", "later", "card", "chalk", "pockets"]
## What must have happened in a fight before it can be over (HatMan.log).
const SEEN := {"oq": ["layer", "nc_foam"], "cm": ["line", "toll"], "iy": ["shift|pfft"], "nm": ["finale", "bow"], "ul": ["candle"], "fr": ["gate", "guarded"],
	"bw": ["removed", "twice"], "up": ["answered|begins"]}

func _oq_punch() -> void: await _win("oq", "punch")
func _oq_kick() -> void: await _win("oq", "kick")
func _cm_punch() -> void: await _win("cm", "punch")
func _cm_kick() -> void: await _win("cm", "kick")
func _iy_punch() -> void: await _win("iy", "punch")
func _iy_kick() -> void: await _win("iy", "kick")
func _nm_punch() -> void: await _win("nm", "punch")
func _nm_kick() -> void: await _win("nm", "kick")
func _ul_punch() -> void: await _win("ul", "punch")
func _ul_kick() -> void: await _win("ul", "kick")
func _fr_punch() -> void: await _win("fr", "punch")
func _fr_kick() -> void: await _win("fr", "kick")
func _bw_punch() -> void: await _win("bw", "punch")
func _bw_kick() -> void: await _win("bw", "kick")
func _up_punch() -> void: await _win("up", "punch")
func _up_kick() -> void: await _win("up", "kick")

func env(key: String, fallback: int) -> int:
	return int(OS.get_environment(key)) if OS.get_environment(key) != "" else fallback

func calls() -> Node:
	return After.parts.calls

## He walks up to him, and the fight has begun.
func meet(xx: String, heat: int = 0) -> CallHat:
	var k: CallHat = await ring("nc_hat_" + xx, heat)
	check(k != null and is_instance_valid(k.man), xx + ": he stands there")
	await snap(xx + "_1_street")
	steer(Vector2(signf(k.man.position.x - nico().position.x), 0))
	await until(func(): return k.on or w.dialogue.active, 600)
	steer(Vector2.ZERO)
	check(await until(func(): return k.on, 900), xx + ": the fight begins")
	return k

## Whatever button he has: he presses it until the sheet lies there.
func press_through(button: String, cond: Callable, limit: int = 3600) -> bool:
	var t := 0
	while t < limit and not cond.call():
		await tap(button, 2)
		await frames(6)
		t += 8
	return cond.call()

func _often(xx: String, button: String, times: int) -> void:
	var won := 0
	var secs: Array = []
	for i in times:
		await _night("oq_kettle", "x:900", {"level": env("LEVEL", 18), "lamps": 14})
		god = env("GOD", 1) == 1
		var k := await meet(xx, env("HEAT", 0))
		var from: int = room().ticks
		await brawl(button, func(): return calls().state == "over" or not is_instance_valid(k) or k.fallen, 21000)
		if is_instance_valid(k) and k.fallen:
			won += 1
			secs.append((room().ticks - from) / 60)
		god = true
		calls().give_up()
		await until(func(): return After.job == null and not w.transitioning, 900)
		await frames(40)
	secs.sort()
	print("NOTE often %s %s level %d heat %d: won %d of %d, seconds %s" % [xx, button, env("LEVEL", 18), env("HEAT", 0), won, times, secs])

## An evening on which the telephone has rung before: until then there are neither calls nor men in hats.
func _night(id: String, spawn: String, opts: Dictionary) -> void:
	var o := opts.duplicate()
	o["flags"] = opts.get("flags", []) + ["calls_told"]
	await evening(id, spawn, o)

func _win(xx: String, button: String) -> void:
	if env("REPEAT", 0) > 0:
		await _often(xx, button, env("REPEAT", 0))
		return
	var level := env("LEVEL", 18)
	await _night("oq_kettle", "x:900", {"level": level, "lamps": 14})
	god = env("GOD", 1) == 1
	var c := calls()
	var k := await meet(xx, env("HEAT", 0))
	var brain := k.brain
	var from := [room().ticks]
	var cash: int = GameState.cash
	_watch(xx, k)
	await brawl(button, func(): return c.state == "over" or not is_instance_valid(k) or k.fallen, 21000)
	var won: bool = is_instance_valid(k) and k.fallen
	if env("MEASURE", 0) == 1:
		print("NOTE %s %s level %d heat %d: %s in %d s, health %d%%, %s" % [xx, button, level, env("HEAT", 0), "won" if won else "LOST",
			(room().ticks - from[0]) / 60, 100 * nico().hp / GameState.max_hp(), brain.log])
	check(won, "%s: %s alone wins it" % [xx, button])
	if not won:
		return
	for id in SEEN[xx]:
		check(Array(id.split("|")).any(func(o): return brain.log.has(o)), "%s: %s has happened (%s)" % [xx, id, brain.log])
	god = true
	await snap(xx + "_5_blow")
	check(await until(func(): return not room().offers.is_empty(), 2400), xx + ": the word stands on the button")
	await frames(10)
	check(str(room().offers[0].word) == str(k.row.act) if not room().offers.is_empty() else false, xx + ": it is " + str(k.row.act))
	await snap(xx + "_6_word")
	_watch_end(xx, k)
	check(await press_through(button, func(): return w.top_menu() is ResultSheet), xx + ": the gesture ends it, and the sheet comes")
	check(GameState.cash >= cash, "%s: he has all his money again (%d, %d)" % [xx, cash, GameState.cash])
	check(GameState.has_prize(CallHat.SHELF[xx]), xx + ": the hat lies on the shelf")
	await press_sheet("stay")
	check(await until(func(): return After.job == null and not w.transitioning, 600), xx + ": he stays")
	await frames(60)
	check(Engine.time_scale == 1.0, xx + ": time runs as always")
	tidy(xx)
	check(await until(func(): return After.lamps.burns("nc_%s_3" % str(c.find("nc_hat_" + xx).place)), 300), xx + ": and the third lamp of the district burns")
	var him := str(c.find("nc_hat_" + xx).comes[0])
	if After.parts.hats.lamp_of(str(c.find("nc_hat_" + xx).place))[0] == room().room_id:
		check(npc(him) != null and npc(him).hat == "", xx + ": and he stands under his lamp, without the hat")

## Photographs of his trick, only when somebody looks.
func _watch(xx: String, k: CallHat) -> void:
	if OS.get_environment("SNAP") == "":
		return
	await frames(40)
	await snap(xx + "_2_begins")
	var want := {"oq": func(): return k.brain.layer == 2 and k.man.state == "attack", "cm": func(): return is_instance_valid(k.brain._fish) and k.brain._fish.t > 80,
		"iy": func(): return k.brain.log.has("pfft") and k.brain.open > 20, "nm": func(): return k.brain.trick_on and is_instance_valid(k.brain._dots) and k.brain._dots.k > 0.7,
		"ul": func(): return k.brain.candles == 5, "fr": func(): return is_instance_valid(k.brain._water) and k.brain._water.t > 120,
		"bw": func(): return k.brain.acts == 2 and k.man.state == "attack", "up": func(): return k.brain.log.has("dish") and room().lane_hazards.size() > 0}
	if await until(func(): return not is_instance_valid(k) or k.fallen or want[xx].call(), 12000) and is_instance_valid(k) and not k.fallen:
		await snap(xx + "_3_trick")
	var more := {"up": func(): return k.brain.bowing, "iy": func(): return k.man.hat == "whistle_on", "bw": func(): return k.brain.away and k.brain.removed == 1}
	if more.has(xx) and is_instance_valid(k) and await until(func(): return not is_instance_valid(k) or k.fallen or more[xx].call(), 9000) and is_instance_valid(k) and not k.fallen:
		await frames(20)
		await snap(xx + "_4_more")

func _watch_end(xx: String, k: CallHat) -> void:
	if OS.get_environment("SNAP") == "":
		return
	await until(func(): return not is_instance_valid(k) or room() != null and room().offers.is_empty(), 200)
	await frames(100 if xx != "up" else 190)
	await snap(xx + "_7_after")

# ---------------------------------------------------------------- not as planned
## Nobody presses anything: somebody comes to him, and it is lost.
func _idle() -> void:
	for xx in HATS:
		await _night("oq_kettle", "x:900", {"level": 14})
		god = false
		var c := calls()
		await ring("nc_hat_" + xx)
		var t0: int = room().ticks
		check(await until(func(): return w.top_menu() is ResultSheet, 14400), "idle %s: standing still comes to an end" % xx)
		print("NOTE idle %s: %d s" % [xx, (room().ticks - t0) / 60])
		god = true
		await press_sheet("stay")
		check(await until(func(): return After.job == null and not w.transitioning, 600), "idle %s: he stays" % xx)
		await frames(60)
		check(int(c.known("nc_hat_" + xx)[0]) == 0, "idle %s: it is lost" % xx)
		tidy("idle " + xx)

## Knocked out in the middle of his trick, and TRY AGAIN.
func _down() -> void:
	for xx in HATS:
		await _night("oq_kettle", "x:900", {"level": 18})
		var c := calls()
		var k := await meet(xx, 1)
		k.man.hp = int(k.man.max_hp * 0.5)
		await until(func(): return k.brain.trick_on or k.brain.get("away") == true, 700)
		await frames(20)
		floor_him()
		check(await until(func(): return w.top_menu() is ResultSheet, 900), "down %s: the sheet of a lost call" % xx)
		god = true
		await press_sheet("go")
		check(await until(func(): return c.state == "call" and c.heat == 0, 900), "down %s: once more" % xx)
		await frames(30)
		check(is_instance_valid(c.kind.man) and c.kind.man.hat == c.kind.brain.wears() and Engine.time_scale == 1.0, "down %s: he stands there as if nothing had been" % xx)
		c.give_up()
		await until(func(): return After.job == null and not w.transitioning, 600)
		await frames(60)
		tidy("down " + xx)

## He hangs up: before the fight, in the middle of it, and in the gesture.
func _hang() -> void:
	for xx in HATS:
		await _night("oq_kettle", "x:900", {"level": 18})
		var c := calls()
		var cash: int = GameState.cash
		var k := await meet(xx)
		await until(func(): return k.brain.trick_on or k.brain.t > 200, 900)
		await frames(30)
		c.give_up()
		check(await until(func(): return After.job == null and not w.transitioning, 600), "hang %s: he hangs up" % xx)
		await frames(60)
		check(GameState.cash >= cash, "hang %s: nobody keeps his dollars" % xx)
		tidy("hang " + xx)
		k = await meet(xx)
		k.man.hp = 1
		if xx == "bw":
			k.brain.acts = 2
		k.brain.out = true
		k.fell()
		check(await until(func(): return not room().offers.is_empty(), 2400), "hang %s: the word" % xx)
		c.give_up()
		check(await until(func(): return After.job == null and not w.transitioning, 600), "hang %s: he hangs up before he does it" % xx)
		await frames(60)
		tidy("hang %s, second" % xx)

## Met again he has fewer words, and Nico holds out the pencil.
func _again() -> void:
	for xx in HATS:
		await _night("oq_kettle", "x:900", {"level": 18, "after": {"calls": {"best": {"nc_hat_" + xx: [1, 2]}, "met": {"hat": 1}}}})
		boxes.clear()
		var k := await meet(xx, 6)
		check(k.again, "again %s: he remembers" % xx)
		k.man.hp = 1
		k.brain.out = true
		k.fell()
		check(await until(func(): return not room().offers.is_empty(), 1200), "again %s: the word" % xx)
		check(not room().offers.is_empty() and str(room().offers[0].word) == Act4Part.short("hat pencil"), "again %s: the pencil" % xx)
		if xx in ["bw", "ul"]:
			await snap("again_" + xx)
		check(await press_through("kick", func(): return w.top_menu() is ResultSheet), "again %s: signed" % xx)
		await press_sheet("stay")
		await until(func(): return After.job == null and not w.transitioning, 600)
		await frames(60)
		tidy("again " + xx)

## Heat 10: nobody is quicker than his warning, and never more people than may stand there.
func _hot() -> void:
	for xx in HATS:
		await _night("oq_kettle", "x:900", {"level": 26})
		var k := await meet(xx, 10)
		var most := 0
		var sheets := {}
		var stop := [false]
		brawl("punch", func(): return stop[0] or not is_instance_valid(k) or k.fallen, 3000)
		for i in 300:
			await frames(10)
			if not is_instance_valid(k) or k.fallen:
				break
			most = maxi(most, k.standing().size())
			for a in room().actors:
				if is_instance_valid(a) and a != room().hazard_actor:
					sheets[a.char_id] = true
			for h in room().lane_hazards:
				check(h.warn >= (48 if h.is_ring else 59), "hot %s: a warning of %d" % [xx, h.warn])
		stop[0] = true
		await frames(30)
		check(most <= 3, "hot %s: %d on their feet" % [xx, most])
		check(sheets.size() <= 6, "hot %s: sheets %s" % [xx, sheets.keys()])
		print("NOTE hot %s: %d on their feet, health left %d%%" % [xx, most, 100 * k.man.hp / k.man.max_hp if is_instance_valid(k) else 0])
		calls().give_up()
		await until(func(): return After.job == null and not w.transitioning, 600)
		await frames(40)
		tidy("hot " + xx)

## Speaks to him and hears him out (room.talk_to does not wait for the end of it).
func _hears(who: String) -> bool:
	await talk(who)
	var spoke := await until(func(): return w.dialogue.active, 60)
	return await until(func(): return not w.dialogue.active and not room().cutscene, 900) and spoke

## A stamped card makes the next call worth a tenth more, and only that one.
func _card() -> void:
	var got: Array = []
	for i in 2:
		await _night("oq_kettle", "x:900", {"level": 18, "after": {"calls": {"gift": {"xp": 1 - i}}}})
		var k := await meet("oq")
		var before := [GameState.level, GameState.xp, GameState.stripes()]
		k.man.hp = 1
		k.brain.out = true
		k.fell()
		await until(func(): return not room().offers.is_empty(), 2400)
		check(await press_through("kick", func(): return w.top_menu() is ResultSheet), "card: the sheet")
		await press_sheet("stay")
		await until(func(): return After.job == null and not w.transitioning, 600)
		got.append(Pay.grown(before))
		check(calls().gift("xp") == 0, "card: it is used up")
		tidy("card")
	check(absf(float(got[0]) / maxf(1.0, got[1]) - 1.1) < 0.02, "card: a tenth more (%s)" % [got])

## Under his lamp: three things to say, one thing to do for him in every show.
func _later() -> void:
	var c: Array = Content.after.calls.hats
	for h in c:
		var at: Array = [""]
		for l in Content.after.lamps.lamps:
			if l.id == "nc_%s_3" % h.place:
				at = l["in"]
		await _night(str(at[0]), "x:%d" % (int(at[1]) - 14), {"level": 18, "after": {"calls": {"best": {h.id: [1, 2]}, "shows": 2}}})
		for r in Content.rooms:                  # he knows the whole city: there are three lines, and three others
			if not r in BELOW:
				GameState.visited[r] = true
		# the book is written after the street was built, so he comes in once more
		await w.change_room(str(at[0]), "x:%d" % (int(at[1]) - 14), true)
		await until(func(): return not w.transitioning, 300)
		await frames(10)
		var who := str(h.comes[0])
		check(npc(who) != null, "later %s: he stands there" % h.place)
		if npc(who) == null:
			continue
		if h.place in ["canal_market", "uptown"]:
			await frames(30)
			await snap("later_" + h.place)
		nico().hp = 20
		var tickets := Pay.have()
		var on_line: Array = calls().board.cards().map(func(e): return str(e.id))
		god = false                      # it would fill him up without any soup
		check(await _hears(who), "later %s: he talks" % h.place)
		var g: Node = calls()
		var got := {"old_quarter": nico().hp > 20 + GameState.max_hp() * 0.2, "canal_market": true,      # his is the crossing, below
			 "ironworks": g.gift("xp") == 1, "neon_mile": nico().hp > 20 + GameState.max_hp() * 0.1,
			"underline": g.gift("candle") == 1, "floodgate": nico().hp > 20 + GameState.max_hp() * 0.35, "boardwalk": Pay.have() == tickets + 1, "uptown": g.board.cards().size() == 3 and not g.board.cards().any(func(e): return on_line.has(str(e.id)))}
		check(got[h.place], "later %s: his service (%s, before %s)" % [h.place, g.board.cards().map(func(e): return str(e.id)), on_line])
		var hp: int = nico().hp
		await _hears(who)
		god = true
		check(nico().hp == hp and g.gift("xp") <= 1 and g.gift("candle") <= 1 and Pay.have() <= tickets + 1, "later %s: once in a show" % h.place)
		if h.place == "canal_market":
			GameState.after.calls["tin"] = 3901
			var cash: int = GameState.cash
			for i in 12:
				put(900.0 if i % 2 == 0 else 1020.0, 290.0)
				await frames(4)
			check(GameState.cash == cash + 10 and After.parts.hats.left() == 3891, "later: ten crossings, ten dollars (%d, %d)" % [GameState.cash - cash, After.parts.hats.left()])

## Whoever strikes the admiral every time he bends down sees his line all the same.
func _chalk() -> void:
	await _night("oq_kettle", "x:900", {"level": 18})
	var k := await meet("cm")
	kill_all()
	var t := 0
	while t < 1500 and k.brain.lines.is_empty():
		if k.brain.pose == "sweep":
			k.man.take_damage_and_react(nico(), {"hitstun": 10, "kb": 20}, 1.0, 1, true)
		await frames(6)
		t += 6
	check(not k.brain.lines.is_empty(), "chalk: he draws it in the end (%d s)" % (t / 60))
	calls().give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	await frames(60)
	tidy("chalk")

## Nobody gets a dollar back that he has not paid, and what the two of them have to say is said.
func _pockets() -> void:
	await _night("oq_kettle", "x:900", {"level": 18})
	var k := await meet("cm")
	kill_all()
	GameState.cash = 0
	k.brain._toll(null)
	check(k.brain.paid == 0, "pockets: an empty pocket pays nothing (%d)" % k.brain.paid)
	GameState.cash = 5
	k.brain._toll(null)
	check(k.brain.paid == 1 and GameState.cash == 4, "pockets: a full one pays one (%d)" % GameState.cash)
	var c = k.brain.draw_line_at(nico().position.x + 10.0)
	c.here[nico()] = -1
	nico().position.x = c.position.x + 10.0
	nico().z = 20.0
	k.brain._watch(c, nico())
	check(k.brain._said.has(2), "pockets: over it in a jump, and he has a word about running")
	After.parts.calls.give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	check(GameState.cash == 5, "pockets: hung up, and the dollar is back (%d)" % GameState.cash)
	await frames(60)
	k = await meet("iy")
	kill_all()
	k.brain.shifts = 3
	k.brain._said.clear()
	k.brain._shift()
	check(k.brain._said.has(2) and not k.brain._said.has(0) and k.due == 0, "pockets: he pulls a fourth time, and nobody comes")
	After.parts.calls.give_up()
	await until(func(): return After.job == null and not w.transitioning, 600)
	await frames(60)
	tidy("pockets")
