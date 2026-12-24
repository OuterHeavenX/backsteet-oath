extends "res://tests/after_base.gd"
## The minute, the manners of the inspectors, two stops and the first two guardians of Line 4 (core/punctual.gd, after/line_manners.gd,
## stop_senior.gd, stop_drill.gd, platform_sx_salt.gd, platform_sx_canal.gd, boss_porter.gd, boss_signals.gd, guards.gd).
## LEVEL=16,24 measures the guardians at other levels than 18, RELAXED=1 on the gentler setting.

const PARTS := ["minute", "rhythm", "manners", "senior", "traits", "drill", "salt", "canal", "still", "quiet", "scenes", "trunks", "behind", "packed", "all_round", "lost", "again", "beside", "service_won", "service_cut",
	"boggs_punch", "boggs_kick", "boggs_trick", "reed_punch", "reed_kick", "reed_trick"]

var worth = null
var hurt := 0                    # what Nico has lost since the count began
var tight := 0                   # the most who struck at once

func _line() -> Node:
	return After.parts.line

func _go(level: int = 18, opts: Dictionary = {}) -> void:
	var o := {"level": level, "lamps": 28, "after": {"line_ever": {"services": 2}}}
	o.merge(opts, true)
	await evening("sx_landing", "x:500", o)
	if not _line().stopped.is_connected(_on_stopped):
		_line().stopped.connect(_on_stopped)
	worth = null

func _on_stopped(v: Dictionary) -> void:
	worth = v

func _over_now() -> bool:
	return worth != null

func _done(what: String) -> void:
	steer(Vector2.ZERO)
	hands_off()
	await frames(30)
	tidy(what)
	worth = null

func _count() -> void:
	hurt = 0
	var p := nico()
	if not p.damaged.is_connected(_on_hurt):
		p.damaged.connect(_on_hurt)

func _on_hurt(_a: Actor, n: int) -> void:
	hurt += n

func _boss() -> Boss:
	for e in enemies():
		if e is Boss:
			return e
	return null

func _striking() -> int:
	return enemies().filter(func(e): return e.state == "attack").size()

# ---------------------------------------------------------------- the minute
func _minute() -> void:
	await _go(18)
	var s := await stop_at("check", {"sec": 2, "part": "A"})
	var w0: Punctual = _line().watch
	check(w0.face != null and w0.keeper == s.men[1], "minute: the one in the middle has the watch")
	check(w0.t == 0, "minute: it stands still until they have seen him")
	s.notice()
	await put(s.ox + 380.0)
	var early := 0
	var together := 0
	var strikes := [0]
	w0.strike.connect(func(): strikes[0] += 1)
	for i in 2400:
		await frames(1)
		var hitting := enemies().filter(func(e): return e.state == "attack" and not e.arche_id in Punctual.ANY_TIME)
		together = maxi(together, _striking())
		if not w0.open and w0.t > 50 + 60 and not hitting.is_empty():
			early += 1
		if w0.keeper != null and i > 700 and w0.t > 214 and w0.t < 218 and w0.turn.size() > 1:
			await snap("minute_glow")
		if w0.open and w0.t == 20 and hitting.size() > 1:
			await snap("minute_strike")
		if i > 900 and strikes[0] >= 4:
			break
	check(strikes[0] >= 4, "minute: it strikes, %d times" % strikes[0])
	check(together >= 2 and together <= 3, "minute: up to three at once, seen %d" % together)
	check(early == 0, "minute: and nobody of them in between, %d ticks" % early)
	# the watch on the floor
	await until(func(): return w0.keeper != null and w0.quiet == 0 and w0.keeper.state in ["idle", "walk"], 900)
	var k: Enemy = w0.keeper
	k.invuln = 0
	k.receive_hit(nico(), {"knockdown": true, "launch": 150, "kb": 80}, 1.0, 1)
	await frames(8)
	check(w0.keeper == null and w0.lost > 280, "minute: floor the one with the watch, and nobody knows the time")
	await frames(60)
	await snap("minute_lost")
	var struck := 0
	for i in 220:
		await frames(1)
		struck += enemies().filter(func(e): return e.state == "attack" and not e.arche_id in Punctual.ANY_TIME).size()
	check(struck == 0, "minute: and nobody strikes, %d" % struck)
	check(await until(func(): return w0.keeper != null, 600) and w0.keeper != k, "minute: the next one takes it")
	await frames(20)
	await snap("minute_argue")
	# nobody touches a man who is down
	nico().receive_hit(room().hazard_actor, {"knockdown": true, "launch": 150, "kb": 80}, 1.0, 1)
	var bad := 0
	for i in 200:
		await frames(1)
		if w0.fallen():
			bad += enemies().filter(func(e): return e.state == "attack" and e.atk_t <= 1).size()
		if i == 60:
			await snap("minute_caps")
	check(bad == 0, "minute: nobody begins anything while he lies there")
	check(await brawl("punch", _over_now, 12000), "minute: and PUNCH alone wins")
	await _done("minute")

## Somebody who only stands there, in the middle of the hall: how many strike with every gong, how far apart, and is it quiet in between?
func _rhythm() -> void:
	await _go(18)
	for sec in [1, 3]:
		var s := await stop_at("check", {"sec": sec, "part": "A" if sec == 1 else "B"})
		s.notice()
		await put(s.ox + 640.0)
		var w0: Punctual = _line().watch
		var at: Array = []
		var blows: Array = []
		w0.strike.connect(func():
			at.append(Engine.get_physics_frames())
			blows.append(0))
		var was := {}
		var most := 0
		for i in 2600:
			await frames(1)
			var now := {}
			for e in enemies():
				if e.state == "attack":
					now[e] = true
					if not was.has(e) and not blows.is_empty():
						blows[-1] += 1
			most = maxi(most, _striking())
			was = now
			if at.size() >= 7:
				break
		var gaps := range(1, at.size()).map(func(i): return at[i] - at[i - 1])
		print("NOTE rhythm, section %d: %d men, blows per minute %s, ticks between %s, %d at once" % [sec, enemies().size(), blows, gaps, most])
		var good := blows.slice(0, -1).filter(func(n): return n >= 2).size()
		check(good * 4 >= (blows.size() - 1) * 3, "rhythm: with a gong comes more than one blow, %d of %d" % [good, blows.size() - 1])
		check(at.size() >= 4, "rhythm: the minute comes round, %d times" % at.size())
		check(most <= 3, "rhythm: never more than three at once, %d" % most)
		floor_him()
		await until(_over_now, 900)
		god = true
		await _done("rhythm")

func _manners() -> void:
	await _go(18)
	var s := await stop_at("check", {"sec": 1, "part": "B"})
	var m: LineManners = _line().watch.manners
	for e in s.men:
		room().remove_actor(e)
	s.men.clear()
	var heavy: Enemy = s.put("insp_heavy", s.at(260, 300))
	var k: Enemy = s.put("insp_blocker", s.at(200, 260))
	var clerk: Enemy = s.put("insp_thrower", s.at(120, 285))
	var b: Enemy = s.put("insp_brawler", s.at(230, 270))
	await frames(4)
	heavy.facing = 1
	var before := heavy.hp
	nico().position = heavy.position + Vector2(-20, 0)
	heavy.receive_hit(nico(), {"kb": 0, "hitstun": 4}, 20.0, 1)
	var lost := before - heavy.hp
	check(lost > 0 and lost <= int(20.0 * heavy.defense_factor() * 0.5) + 1, "manners: from behind the trunks take half, %d" % lost)
	for i in 4:
		heavy.invuln = 0
		heavy.set_state("idle")
		heavy.facing = 1
		heavy.receive_hit(nico(), {"kb": 0, "hitstun": 4}, 20.0, 1)
	check(heavy.ai_speed > 60.0, "manners: they burst, and he is quicker, %.0f" % heavy.ai_speed)
	check(is_same(heavy.sheet, SpriteLib.character("insp_heavy_free")), "manners: and his back is empty")
	await frames(20)
	await snap("porter_free")
	nico().position = s.at(300)
	var pr: Projectile = room().spawn_projectile(clerk, "hatbox", nico().position + Vector2(-24, 0), 30.0, 1, 1)
	await until(func(): return nico().hat != "", 40)
	check(nico().hat != "", "manners: the hat is on his head: " + nico().hat)
	await snap("manners_hat")
	# a ticket inspector sits up and says thank you
	b.hp = 1
	b.receive_hit(nico(), {"knockdown": true, "launch": 120}, 30.0, -1)
	await until(func(): return not LineManners.Rest.here(room()).is_empty() and LineManners.Rest.here(room())[0].there, 400)
	check(is_instance_valid(b) and b.scripted_anim == "sit_wall", "manners: a beaten inspector sits against the wall")
	await frames(40)
	await snap("manners_wall")
	await frames(200)
	check(is_instance_valid(b) and room().actors.has(b), "manners: and does not vanish")
	god = false
	nico().hp = int(nico().max_hp * 0.15)
	GameState.hp = nico().hp
	await frames(3)
	check(_line().watch.quiet > 100, "manners: Sit down a minute. It's allowed.")
	await frames(30)
	await snap("manners_low")
	god = true
	await frames(150)
	check(await brawl("kick", _over_now, 12000), "manners: KICK alone wins")
	await _done("manners")

# ---------------------------------------------------------------- the stops
func _senior() -> void:
	await _go(16)
	for x in [["punch", {"sec": 1, "part": "A"}], ["kick", {"sec": 2, "part": "B"}], ["punch", {"sec": 3, "room": "sx_salt"}]]:
		var s := await stop_at("senior", x[1])
		var who: String = s.man.named
		check(s.men.size() == 3 and who != "", "senior: %s and two helpers" % who)
		steer(Vector2.LEFT)
		await until(func(): return s.s_of(nico()) < 440.0, 300)
		steer(Vector2.ZERO)
		await frames(30)
		await snap("senior_" + str(x[1].get("part", "P")))
		var t := Engine.get_physics_frames()
		check(await brawl(x[0], _over_now, 9000) and worth.get("coins", 0) == 3, "senior: %s alone beats %s" % [x[0], who])
		print("NOTE senior, %s: %.0f s" % [x[0], (Engine.get_physics_frames() - t) / 60.0])
		await _done("senior")

func _traits() -> void:
	await _go(30)
	var script: Script = load("res://scripts/after/stop_senior.gd")
	var seen := {}
	for i in 14:
		var s := await stop_at("senior", {"sec": 1 + i % 2, "part": "A"})
		var gift: String = s.man.gift
		if not seen.has(gift):
			seen[gift] = true
			s.notice()
			nico().position = s.at(330)
			match gift:
				"iron":
					s.man.set_state("idle")
					check(s.man.receive_hit(nico(), {"hitstun": 20}, 5.0, -1) == "armor", "traits: a light blow does not stop iron")
				"twice":
					s.man.hp = 1
					s.man.receive_hit(nico(), {"knockdown": true, "launch": 120}, 50.0, -1)
					await frames(150)
					check(not s.man.dead and s.man.hp > 1, "traits: he gets up once more")
					s.man.hp = 1
					s.man.invuln = 0
					s.man.receive_hit(nico(), {"knockdown": true, "launch": 120}, 50.0, -1)
					await frames(90)
					check(s.man.dead, "traits: but only once")
				"loud":
					nico().position = s.man.position + Vector2(44, 0)
					s._bark = 1
					s.man.set_state("idle")
					var x0 := nico().position.x
					for j in 330:                    # he does not shout while it is his turn to strike
						await frames(1)
						s.man.position.y = nico().position.y
						if absf(nico().position.x - x0) > 30.0:
							break
					check(absf(nico().position.x - x0) > 30.0, "traits: the loud one pushes him away, %.0f" % (nico().position.x - x0))
				"soft":
					s.men[1].hp = 10
					s.man.on_hit_landed(nico(), "hit")
					check(s.men[1].hp > 10, "traits: his blows do his helpers good")
		_line().give_up()
		if not _over_now():
			floor_him()
			await until(_over_now, 600)
			god = true
		await _done("traits")
		if seen.size() >= 5:
			break
	check(script != null and seen.size() >= 4, "traits: seen %s" % ", ".join(seen.keys()))

func _drill() -> void:
	await _go(24)
	GameState.set_flag("sx_day")
	var s := await stop_at("drill", {"sec": 2, "part": "B"})
	check(enemies().size() >= 4 and enemies().all(func(e): return e.gang == "insp" and e.hold), "drill: they stand to attention")
	steer(Vector2.LEFT)
	await until(func(): return s.s_of(nico()) < 455.0, 300)
	steer(Vector2.ZERO)
	await frames(24)
	await snap("drill")
	var t := Engine.get_physics_frames()
	check(await brawl("punch", _over_now, 14000) and worth.get("coins", 0) == 3, "drill: PUNCH alone")
	print("NOTE drill, punch: %.0f s" % ((Engine.get_physics_frames() - t) / 60.0))
	await _done("drill")
	await stop_at("drill", {"sec": 2, "part": "A"})
	check(await brawl("kick", _over_now, 14000), "drill: KICK alone")
	await _done("drill, kick")

# ---------------------------------------------------------------- the platforms
func _salt() -> void:
	await _go(16)
	await platform_at("sx_salt", "rush", {"sec": 1})
	await snap("salt_work")
	var fell := [0]
	var seen := {}
	var all := func() -> bool:
		for x in room().things:
			if is_instance_valid(x) and x.get_script() != null and "HIGH" in x and not seen.has(x):
				seen[x] = true
				fell[0] += 1
		return _over_now()
	check(await brawl("kick", all, 14000) and worth.get("coins", 0) == 3, "salt: KICK alone wins the platform")
	check(fell[0] > 0, "salt: something fell from the ceiling, %d" % fell[0])
	await _done("salt")
	GameState.set_flag("sx_day")
	await platform_at("sx_salt", "dodgers", {"sec": 1})
	check(enemies().all(func(e): return e.gang != "insp"), "salt: people without a ticket")
	check(await brawl("punch", _over_now, 14000), "salt: PUNCH alone, dodgers")
	await _done("salt, dodgers")

func _canal() -> void:
	await _go(24)
	var p := await platform_at("sx_canal", "rush", {"sec": 2})
	p.notice()
	await put(p.span().y - 60.0)
	check(await until(func(): return p.color == "red", 5000), "canal: the lamp turns red")      # (a fall while it is amber sets it back to green)
	await frames(2)                                                                       # the step they are in ends with the first tick of red
	var e0: Enemy = enemies()[0]
	var x0 := e0.position
	await frames(30)
	await snap("canal_red")
	check(e0.position.distance_to(x0) < 1.0 or not e0.frozen, "canal: the inspectors stand like posts (%s %s, moved %.1f)" % [e0.enemy_id, e0.state, e0.position.distance_to(x0)])
	check(enemies().filter(func(e): return e.frozen).size() * 2 > enemies().size(), "canal: nearly all of them, %s" % [enemies().map(func(e): return [e.enemy_id, e.state, e.frozen])])
	# (somebody who was struck just before lies there while it is red, and that is no sin: then the next red will do)
	await until(func(): return p.color == "red" and p.t < 40 and nico().can_act() and not After.parts.line.watch.fallen(), 6000)
	steer(Vector2.LEFT)
	await until(func(): return p.guilty, 60)
	steer(Vector2.ZERO)
	check(p.guilty, "canal: whoever walks on red gets wet (%s, moved %.1f, %s %s)" % [p.color, p.moved, nico().state, nico().vel])
	await frames(9)
	await snap("canal_jet")
	check(await brawl("punch", _over_now, 14000) and worth.get("coins", 0) == 3, "canal: PUNCH alone wins the platform")
	await _done("canal")
	GameState.set_flag("sx_day")
	for kind in ["dodgers", "drill"]:
		await platform_at("sx_canal", kind, {"sec": 3 if kind == "dodgers" else 2})
		var over: bool = await brawl("kick", _over_now, 14000)
		check(over, "canal: KICK alone, %s (nico %s %s; %s)" % [kind, nico().position.round() if nico() != null else null, nico().state if nico() != null else "", enemies().map(func(e): return [e.enemy_id, e.position.round(), e.state, e.hp, e.scripted_anim, e.frozen])])
		await _done("canal, " + kind)

## Standing still through ten reds costs nothing.
func _still() -> void:
	await _go(18)
	var p := await platform_at("sx_canal", "guard", {"sec": 2})
	_count()
	var reds := 0
	var cost := 0
	var tight_ := 0
	var shielded := true
	while reds < 10 and _boss() != null:
		if not await until(func(): return p.color == "red" or _over_now(), 1200) or _over_now():
			break
		reds += 1
		if room().player.state in ["knockdown", "getup"]:
			await until(func(): return p.color != "red", 200)
			continue
		var h := hurt
		shielded = shielded and nico().invuln > 0
		await until(func(): return p.color != "red", 200)
		cost += hurt - h
		tight_ = maxi(tight_, _striking())
	check(reds >= 10 and cost == 0, "still: ten reds cost nothing, %d reds, %d" % [reds, cost])
	check(shielded, "still: safe from the first tick of a red on")
	floor_him()
	await until(_over_now, 600)
	god = true
	await _done("still")

func _quiet() -> void:
	await _go(18)
	for where in ["sx_salt", "sx_canal"]:
		var p := await platform_at(where, "quiet", {"sec": 1})
		check(enemies().is_empty() and p.crowd.who.size() >= 8, "quiet: they are at work in " + where)
		steer(Vector2.LEFT)
		var shots := {"sx_salt": [1130.0, 880.0, 690.0], "sx_canal": [1360.0, 950.0, 800.0]}
		for i in 3:
			await until(func(): return nico().position.x < shots[where][i], 900)
			steer(Vector2.ZERO)
			await frames(40)
			await snap("quiet_%s_%d" % [where.trim_prefix("sx_"), i])
			steer(Vector2.LEFT)
		check(await until(_over_now, 2400) and worth.get("coins", 0) == 1, "quiet: he walks through")
		await _done("quiet, " + where)
	await platform_at("sx_salt", "quiet", {"sec": 1})
	check(await until(_over_now, 2400), "quiet: standing still comes to an end")
	await _done("quiet, still")

# ---------------------------------------------------------------- the guardians
func _scenes() -> void:
	await _go(18)
	for x in [["sx_salt", "boggs"], ["sx_canal", "reed"]]:
		_line().play_platform(x[0], "guardian", {"sec": 1})
		await until(func(): return w.dialogue.active, 1500)
		await frames(20)
		await snap("intro_" + x[1])
		check(await until(func(): return room().boss_active, 2400), "scenes: %s has said good evening" % x[1])
		await frames(30)
		await snap("fight_" + x[1])
		var b := _boss()
		check(b.boss_id == x[1] and GameState.has_flag(x[0] + "_seen"), "scenes: and the fight runs")
		await frames(260)
		b.hp = 1
		b.invuln = 0
		b.set_state("idle")
		await brawl("punch", _over_now, 1800)
		check(worth is Dictionary and worth.get("coins", 0) == 4 and GameState.has_flag(x[0] + "_open"), "scenes: the station is open")
		await _done("scenes, " + x[1])
		boxes.clear()
		After.boss_defeated(room(), x[1])
		await until(func(): return w.dialogue.active, 900)
		await frames(10)
		await snap("after_" + x[1])
		check(await quiet_moment(1800), "scenes: what %s says afterwards" % x[1])
		await frames(20)
		check(not room().cutscene, "scenes: and he has his hands back")

func _trunks() -> void:
	await _go(18)
	await platform_at("sx_salt", "guard", {"sec": 1})
	var b := _boss()
	var brain = b.brain
	await frames(4)
	check(brain.trunks.size() == 3, "trunks: three of them stand there")
	# three in a row
	for i in 3:
		var x = brain._trunk(b.position + Vector2(-80, 0))
		nico().position = b.position + Vector2(-104, 0)
		nico().facing = 1
		x.receive_hit(nico(), {}, 5.0, 1)
		await until(func(): return brain.catches == i + 1, 90)
		check(brain.catches == i + 1, "trunks: he catches number %d" % (i + 1))
		await frames(12)
		await snap("trunks_%d" % (i + 1))
	check(brain.mode == "blind", "trunks: the third blinds him")
	await until(func(): return brain.step == "sit", 500)
	await frames(30)
	await snap("trunks_blind")
	await until(func(): return brain.mode == "stalk", 500)
	# never through a passenger
	brain._done()
	var lady: Prop = room().props.filter(func(p): return p.type == "salt_gentleman")[0]
	b.position = lady.position + Vector2(-150, 0)
	nico().position = lady.position + Vector2(60, 0)
	brain._trunk(b.position + Vector2(-24, 0))
	b.set_state("idle")
	brain.mine = brain._nearest()
	brain._go("fetch")
	check(await until(func(): return brain.mode == "manners", 200), "trunks: not with a passenger in the lane")
	await snap("trunks_manners")
	var y := lady.position.y - 4.0
	var past := 0
	for d in [-1, 1]:
		for off in [-14, -6, 0, 6, 14]:
			var x = brain._trunk(Vector2(lady.position.x - d * 90.0, y + off))
			x.release(Vector2(lady.position.x - d * 90.0, y + off), d, 190.0, 0.0)
			await until(func(): return not is_instance_valid(x) or x.mode != "rolls", 200)
			if is_instance_valid(x) and (x.position.x - lady.position.x) * d > 0.0 and absf(off) <= 13:
				past += 1
			x.vanish()
	check(past == 0, "trunks: none ever rolls through a passenger, %d" % past)
	# like a parcel
	brain._done()
	nico().position = b.position + Vector2(24, 0)
	nico().invuln = 0
	nico().set_state("idle")
	b.facing = 1
	b.set_state("idle")
	b.start_attack("boggs_lift")
	check(await until(func(): return nico().state == "carried", 60), "trunks: he lifts Nico")
	await frames(30)
	await snap("trunks_parcel")
	check(await until(func(): return nico().state != "carried", 120), "trunks: and sets him down")
	brain._done()
	nico().position = b.position + Vector2(170, 0)
	b.hp = int(b.max_hp * 0.45)
	check(await until(func(): return brain.mode == "all", 200), "trunks: all of it, then")
	await frames(130)
	await snap("trunks_all")
	floor_him()
	await until(_over_now, 600)
	god = true
	await _done("trunks")

## One of the passengers stands between them, in the same lane, and Nico does not move: nobody stands behind her for ever.
func _behind() -> void:
	await _go(16)
	for x in [["sx_salt", "salt_gentleman"], ["sx_salt", "salt_boy"], ["sx_canal", "crate"]]:
		await platform_at(x[0], "guard", {"sec": 1})
		var b := _boss()
		await frames(20)
		var between: Array = room().props.filter(func(p): return p.type == x[1] and p.position.x > room().edge_west() + 80.0 and p.position.x < room().edge_east() - 80.0)
		if between.is_empty():
			print("NOTE behind: nothing like %s here" % x[1])
		for d in [30.0, 70.0]:
			if between.is_empty():
				break
			var y: float = between[0].position.y - 2.0
			nico().position = Vector2(between[0].position.x + d, y)
			b.position = Vector2(between[0].position.x - 40.0, y)
			b.set_state("idle")
			_count()
			check(await until(func(): return hurt > 0, 1200), "behind: %s comes round the %s, %d" % [b.boss_id, x[1], d])
			nico().invuln = 0
			await until(func(): return nico().state == "idle", 300)
		floor_him()
		await until(_over_now, 900)
		god = true
		await _done("behind")

## Nico stands quite still with trunks packed round him, and there is no way to his side: Mr. Boggs does not wander to and fro for ten
## seconds, he fetches one of them.
func _packed() -> void:
	await _go(16)
	await platform_at("sx_salt", "guard", {"sec": 1})
	var b := _boss()
	await frames(20)
	for i in 4:
		for x in b.brain.trunks.duplicate():
			x.vanish()
		await frames(4)
		b.brain._go("stalk")
		for at in [Vector2(942, 267), Vector2(888, 266), Vector2(911, 260)]:
			b.brain._trunk(at)
		b.brain.next = 330                      # he has just rolled one
		nico().position = Vector2(908, 244)
		b.position = Vector2([908, 912, 903, 899][i], 281)
		b.pending_attack = ""
		b.set_state("idle")
		b.remove_meta("detour")
		_count()
		var t := 0
		while t < 900 and hurt == 0 and b.brain.mode == "stalk":
			nico().position = Vector2(908, 244)
			await frames(1)
			t += 1
		print("NOTE packed %d: %d ticks, then %s, hurt %d" % [i, t, b.brain.mode, hurt])
		check(t < 300, "packed %d: he does something about it, %d ticks" % [i, t])
		await until(func(): return b.state in ["idle", "walk"] and nico().state == "idle", 400)
	floor_him()
	await until(_over_now, 900)
	god = true
	await _done("packed")

## Knocked out in the middle, given up in the pause menu, and nobody who does nothing stands there for ever.
func _lost() -> void:
	await _go(30)
	for x in [["senior", "sx_bore"], ["drill", "sx_bore"], ["guard", "sx_salt"], ["guard", "sx_canal"], ["rush", "sx_canal"]]:
		for how in ["down", "up"]:
			if x[0] in ["senior", "drill"]:
				await stop_at(x[0], {"sec": 2})
			else:
				await platform_at(x[1], x[0], {"sec": 2})
			await frames(330)
			if how == "down":
				floor_him()
				check(await until(_over_now, 900) and worth.is_empty(), "lost: %s, knocked out" % x[0])
				god = true
			else:
				_line().give_up()
				if After.job != null:              # the frame's own way out is not built yet
					floor_him()
					await until(_over_now, 900)
					god = true
			await frames(60)
			await _done("lost, %s %s" % [x[0], how])
	god = false
	await stop_at("senior", {"sec": 1})
	var t := Engine.get_physics_frames()
	var ended := false
	for i in 14000:
		await frames(1)
		if _over_now():
			ended = true
			break
	check(ended, "lost: whoever stands still sees it end, %.0f s" % ((Engine.get_physics_frames() - t) / 60.0))
	god = true
	await _done("lost, still")

func _again() -> void:
	await _go(16)
	for x in [["sx_salt", "punch"], ["sx_canal", "kick"]]:
		await platform_at(x[0], "guard", {"sec": 1})
		var t := Engine.get_physics_frames()
		check(await brawl(x[1], _over_now, 14000) and worth.get("coins", 0) == 4, "again: %s alone, %s" % [x[1], x[0]])
		print("NOTE again %s, %s: %.0f s" % [x[0], x[1], (Engine.get_physics_frames() - t) / 60.0])
		await _done("again")

## Nico stands close to Mr. Boggs, and a trunk stands where Mr. Boggs would like to have his feet: he strikes all the same. Once in the
## middle, once with the end of the platform behind Nico.
## A trunk between them, behind Boggs or behind Nico, wherever the two of them stand: he always finds a way to strike.
func _all_round() -> void:
	await _go(18)
	_line().play_platform("sx_salt", "guard", {"sec": 1})
	await until(func(): return room().boss_active, 3000)
	var b := _boss()
	await until(func(): return b.brain.trunks.size() == 3, 120)
	var bad := 0
	var n := 0
	for px in [700.0, 260.0]:
		for side in [1.0, -1.0]:
			for gap in [24.0, 32.0, 38.0, 70.0]:
				for dy in [-7.0, 0.0, 7.0]:
					for k in [0.5, 1.0, -0.6]:
						var pos := Vector2(px, 292)
						var bp := pos + Vector2(side * gap, 0)
						if bp.x < room().edge_west() + 12 or bp.x > room().edge_east() - 12:
							continue
						b.brain._done()
						b.brain.next = 9999
						b.brain.all_done = true
						b.brain.all_next = 9999
						b.set_state("idle")
						b._release_token()
						b.hp = b.max_hp
						b.position = bp
						for i in 3:
							b.brain.trunks[i].stand(Vector2(px + side * gap * k, 292 + dy) if i == 0 else Vector2(1000 - 500 * int(px > 600), 340))
						n += 1
						_count()
						var ok := false
						for i in 420:
							if b.brain.mode != "stalk" or b.state == "attack":
								ok = true
								break
							nico().position = pos
							b.brain.next = 9999
							await frames(1)
						if not ok:
							bad += 1
							print("NOTE   all_round: nico %s side %d gap %d dy %d k %.1f: b %s %s token %s, he wants %s" % [pos, side, gap, dy, k, b.position.round(), b.state, b.token, b.pending_attack])
						nico().set_state("idle")
	check(bad == 0 and n > 80, "all_round: he never walks on the spot (%d of %d)" % [bad, n])
	# and he may have set his heart on lifting Nico, with a trunk between them that his arms do not reach over
	for heart in [["he", "boggs_lift", true], ["anybody", "e_grab", false]]:
		b.brain._done()
		b.brain.next = 9999
		b.brain.all_next = 9999
		b.set_state("idle")
		b.position = Vector2(736, 292)          # beyond its foot, and there he stays
		b.brain.trunks[0].stand(Vector2(712, 299))
		b.pending_attack = str(heart[1])
		b.decide_cd = 1
		var took := 0
		for i in 700:
			nico().position = Vector2(700, 292)
			b.brain.next = 9999
			await frames(1)
			took += 1
			if b.state == "attack" or b.brain.mode != "stalk":
				break
		check(took < (120 if heart[2] else 600), "all_round: he takes another one when his arms are too short (%s, after %d ticks)" % [heart[0], took])
		nico().set_state("idle")
	_line().give_up()
	await until(_over_now, 600)
	await _done("all_round")

func _beside() -> void:
	# the third: right above him, with a trunk on one side and a lamp post on the way to the other
	for x in [[Vector2(982, 306), Vector2(998, 309), [Vector2(980, 316)]], [Vector2(1140, 270), Vector2(1178, 270), [Vector2(1166, 268), Vector2(1166, 281)]],
			[Vector2(997, 276), Vector2(998, 309), [Vector2(980, 316)]]]:
		await _go(18)
		_line().play_platform("sx_salt", "guard", {"sec": 1})
		await until(func(): return room().boss_active, 3000)
		var b := _boss()
		await until(func(): return b.brain.trunks.size() == 3, 120)
		for i in 3:
			b.brain.trunks[i].position = x[2][i] if i < x[2].size() else Vector2(300, 250)
		b.position = x[0]
		b.brain.next = 9999
		b.brain.all_done = true
		_count()
		for i in 1100:                           # (his arms may be too short for the blow he has chosen: after four seconds he takes another)
			if hurt > 0 or b.brain.mode != "stalk" or b.state == "attack":
				break
			nico().position = x[1]
			await frames(1)
		check(hurt > 0 or b.brain.mode != "stalk" or b.state == "attack", "beside: he does not walk on the spot beside him (%s at %s)" % [b.state, b.position.round()])
		_line().give_up()
		await until(_over_now, 600)
		await _done("beside")

const STATIONS := {"sx_salt": "boggs", "sx_canal": "reed", "sx_kettle": "crisp", "sx_sea": "arthur"}

## A service that begins on the platform of a station he has seen and not opened: its guardian. `night` = after Opening Day.
func _at_guardian(where: String, night: Array = []) -> void:
	await evening("sx_landing", "x:500", {"level": 22, "lamps": 28, "after": {"line_ever": {"services": 4, "seen": ["check"]}}})
	for id in STATIONS:
		GameState.set_flag(id + "_seen")
		if id == where:
			break
		GameState.set_flag(id + "_open")
	for f in night:
		GameState.set_flag(f)
	var l := _line()
	l.begin(where)
	for i in 3000:
		await frames(1)
		var m = w.top_menu()
		if m is CardBoard and not m.cards.is_empty():
			m._born = -9999
			m._choose(str(m.cards[0].info.id))
		if l.stop is LinePlatform and l.stop.ruling and l._black == null:
			break
	check(l.stop is LinePlatform and l.stop.kind == "guardian" and l.stop.ruling, "%s: the guardian waits (%s, %s)" % [where, l.step, l.stop])

## Won in a service: the fight, the scene after it, and on to the cards with nothing left over.
func _service_won() -> void:
	for where in STATIONS:
		await _at_guardian(where)
		var l := _line()
		if where == "sx_sea":
			await frames(200)
			l.stop.lose(20, "")
		else:
			_boss().hp = 1
			_boss().brain.set("half", true)
		var after := [0]
		var most := 0
		for i in 9000:
			if w.top_menu() is LineCards or w.top_menu() is ResultSheet:
				break
			if room() != null and room().cutscene and l.stop == null:
				after[0] += 1
				var same: int = room().actors.filter(func(a): return is_instance_valid(a) and a.char_id == STATIONS[where] and a.visible and a.modulate.a > 0.3 and not a.is_queued_for_deletion()).size()
				if same > most:
					most = same
			if l.stop != null and l.stop.kind == "guardian" and where != "sx_sea" and _boss() != null:
				await brawl("kick", func(): return _boss() == null, 30)
			elif l.stop == null and i % 200 == 199:
				steer(Vector2(-1, 0))
			await frames(1)
		print("NOTE %s won: %d ticks of scene, %d of him at once, menu %s, music %s, room %s, arena %s" % [where, after[0], most, w.top_menu(), Audio.current_music(), room().room_id, room().arena])
		check(after[0] > 0, "%s: the scene after the fight is played" % where)
		check(most <= 1, "%s: there is only one of him (%d)" % [where, most])
		check(w.top_menu() != null, "%s: and the evening goes on" % where)
		w.close_all_menus()
		get_tree().paused = false
		l.give_up()
		await press_sheet("stay")
		await until(func(): return After.job == null, 900)
		await _done(where + ", won")

## Given up, knocked out or closed at the worst moment.
func _service_cut() -> void:
	var moments := {
		"sx_salt": func(): return nico().state == "carried",
		"sx_canal": func(): return _line().stop.color == "red" and _line().stop.t > 20,
		"sx_kettle": func(): return _boss() != null and _boss().brain.kneeling > 5,
		"sx_sea": func(): return room().offers.any(func(o): return o.id == "answer")}
	for where in STATIONS:
		for how in ["up", "down", "closed"]:
			if where == "sx_sea" and how == "down":
				continue                          # nobody fights any more by then
			await _at_guardian(where)
			var l := _line()
			var b := _boss()
			for i in 2400:
				if moments[where].call():
					break
				if where == "sx_salt":
					b.brain.next = 999
					if b.state != "attack" and b.brain.mode == "stalk" and nico().state != "carried":
						nico().position = b.position + Vector2(24 * b.facing, 0)
						if b.can_act():
							b.start_attack("boggs_lift")
				elif where == "sx_kettle" and i == 30:
					l.stop.ground.puddle(b.position + Vector2(40, 0))
				elif where == "sx_sea" and i == 60:
					l.stop.lose(20, "")
				await frames(1)
			var what := "%s %s" % [where, how]
			check(moments[where].call(), what + ": the moment has come")
			if how == "closed":
				await close_and_load()
				check(await until(func(): return l_stop() is LinePlatform and l_stop().kind == "guardian" and _line()._black == null, 1500), what + ": loaded, the guardian is there again")
				await until(func(): return l_stop() != null and l_stop().ruling, 900)
				check(nico().state != "carried" and nico().calm.is_empty(), what + ": he stands on his own feet")
				_line().give_up()
			elif how == "up":
				l.give_up()
			else:
				floor_him()
			await press_sheet("stay")
			await until(func(): return After.job == null, 1200)
			god = true
			await frames(60)
			check(room().room_id == "sx_landing" and nico().state in ["idle", "walk", "getup"] and nico().carrier == null, what + ": he is on the landing, on his feet (%s, %s)" % [room().room_id, nico().state])
			check(w.hud.bulbs_total == 0 and not w.hud.get_children().any(func(c): return c is LineFlaps or c.get_script() != null and "part" in c and "shout" in c), what + ": no lamp and no board on the screen")
			check(Audio.current_music() != "timetable", what + ": his music is over")
			await _done(what)

func l_stop() -> LineStop:
	return _line().stop

func _measure(where: String, how: String) -> void:
	var levels := OS.get_environment("LEVEL").split(",", false)
	for level in levels if not levels.is_empty() else PackedStringArray(["18"]):
		await _go(int(level))
		if OS.get_environment("RELAXED") != "":
			Settings.difficulty = "relaxed"
		_line().play_platform(where, "guardian", {"sec": 1})
		await until(func(): return room().boss_active, 3000)
		_count()
		tight = 0
		var t := Engine.get_physics_frames()
		var won := false
		if how == "trick":
			won = await _clever(where, 12000)
		else:
			won = await brawl(how, _busy, 12000)
		var secs := (Engine.get_physics_frames() - t) / 60.0
		print("NOTE %s level %s, %s: %.0f s, %.2f lives, %d at once" % [where, level, how, secs, float(hurt) / GameState.max_hp(), tight])
		check(won, "%s: %s alone wins" % [where, how])
		check(tight <= 3, "%s: never more than three at once" % where)
		await _done(where)
		for x in room().get_tree().get_nodes_in_group("sx_resting"):
			room().remove_actor(x.e)

func _busy() -> bool:
	if not _over_now():
		tight = maxi(tight, _striking())
		_look_for_standstill()
	return _over_now()

var _hp := 0
var _since := 0

## Nobody has touched the guardian for fifteen seconds: where do they all stand?
func _look_for_standstill() -> void:
	var b := _boss()
	var now := Engine.get_physics_frames()
	if b == null or b.hp != _hp:
		_hp = b.hp if b != null else 0
		_since = now
	elif now - _since > 900:
		_since = now
		var trunks: Array = b.brain.trunks.map(func(x): return "%s%s" % [x.mode, x.position.round()]) if "trunks" in b.brain else []
		print("NOTE standstill: %s %s %s mode %s, nico %s %s %s, %s" % [b.boss_id, b.position.round(), b.state, b.brain.mode, nico().position.round(), nico().state, nico().held, trunks])

## Somebody who has understood it: he sends Mr. Boggs his trunks, and he lets go of everything on red.
func _clever(where: String, most: int) -> bool:
	var t := 0
	while t < most and not _busy():
		t += 2
		var b := _boss()
		if b == null:
			await brawl("punch", _busy, 60)
			continue
		var p := nico()
		if where == "sx_canal":
			var red: bool = _line().stop.color == "red" or _line().stop.color == "amber" and _line().stop.t > _line().stop.length("amber") - 14
			if red:
				steer(Vector2.ZERO)
				await frames(2)
			else:
				await _at(b.position, "punch", 28.0)
			continue
		var best = null
		if b.brain.mode in ["stalk", "loaded", "fetch"]:
			for x in b.brain.trunks:
				if is_instance_valid(x) and x.mode == "stands" and absf(x.position.x - b.position.x) < 260.0 and (best == null or x.position.distance_to(p.position) < best.position.distance_to(p.position)):
					best = x
		if best == null:
			await _at(b.position, "punch", 28.0)
		else:
			var side := -signf(b.position.x - best.position.x)
			var to: Vector2 = best.position + Vector2(side * 26.0, 0)
			if p.position.distance_to(to) > 9.0:
				var d := to - p.position
				if signf(p.position.x - best.position.x) != side and absf(p.position.y - best.position.y) < 18.0:
					d = Vector2(d.x, 30.0 if p.position.y > best.position.y or best.position.y < 245.0 else -30.0)
				steer(Vector2(0.0 if absf(d.x) < 5.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
				await frames(2)
			elif p.facing != int(-side):
				steer(Vector2(-side, 0))
				await frames(2)
			else:
				steer(Vector2.ZERO)
				await tap("punch", 2)
	return _over_now()

func _at(to: Vector2, button: String, reach: float) -> void:
	var d := to - nico().position
	if absf(d.x) < reach and absf(d.y) < 9.0:
		steer(Vector2.ZERO if signf(d.x) == float(nico().facing) else Vector2(signf(d.x), 0))
		await tap(button, 2)
	else:
		steer(Vector2(0.0 if absf(d.x) < reach - 8.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
		await frames(2)

func _boggs_punch() -> void:
	await _measure("sx_salt", "punch")

func _boggs_kick() -> void:
	await _measure("sx_salt", "kick")

func _boggs_trick() -> void:
	await _measure("sx_salt", "trick")

func _reed_punch() -> void:
	await _measure("sx_canal", "punch")

func _reed_kick() -> void:
	await _measure("sx_canal", "kick")

func _reed_trick() -> void:
	await _measure("sx_canal", "trick")
