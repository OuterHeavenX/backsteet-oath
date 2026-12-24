extends "res://tests/after_base.gd"
## The records of the line and what they do, the telephone, the Lower Landing, Arthur's wishes (scripts/after/line_records.gd,
## stop_phone.gd, landing.gd, line_wishes.gd).

const PARTS := ["each_a", "each_b", "each_c", "each_d", "each_e", "hand", "cards", "stack", "falls", "phone", "phone_ways", "landing", "landing_day", "wake", "wishes", "hooks"]

var worth := [null]

func _begin(level: int = 18, services: int = 2, more: Dictionary = {}) -> Node:
	var ever := {"services": services}
	ever.merge(more, true)
	await evening("sx_landing", "x:500", {"level": level, "lamps": 28, "after": {"line_ever": ever}})
	var l: Node = After.parts.line
	worth = [null]
	l.stopped.connect(func(v): worth[0] = v)
	return l

## Everything a record could have left on him or in his room.
func _fields() -> Dictionary:
	var p := nico()
	var res := {}
	for k in ["boost", "_ahead", "max_hp", "defense", "walk_speed", "run_speed", "always_run", "calm", "armor_light", "kb_scale", "combo_limit", "scripted_anim", "hat"]:
		res[k] = p.get(k)
	for k in ["warn_mult", "dry", "hushed", "token_cap"]:
		res[k] = room().get(k)
	return res.duplicate(true)

## One record, one TICKET CHECK, one button. `during` is asked in every frame (a thing of its own that this record needs).
func _one(l: Node, id: String, button: String, during: Callable = Callable()) -> void:
	worth[0] = null
	var before := _fields()
	l.records.put_on(id)
	await stop_at("check", {"sec": 2, "part": "B" if button == "kick" else "A"})
	check(l.has_record(id) and not nico().boost.is_empty(), "%s: it is on" % id)
	if during.is_valid():
		during.call()
	await brawl(button, func(): return worth[0] != null or int(l.records.told.get(id, 0)) > 0, 14000)
	await frames(5)
	await snap("rec_" + id)
	var ok: bool = await brawl(button, func(): return worth[0] != null, 14000)
	check(ok and worth[0].get("coins", 0) == 2, "%s: %s alone wins with it" % [id, button.to_upper()])
	check(int(l.records.told.get(id, 0)) > 0, "%s: one has seen it do something (%s)" % [id, l.records.told])
	l.records.end_service()
	await frames(40)
	var after := _fields()
	for k in before:
		check(before[k] == after[k], "%s: nothing is left of it: %s was %s, is %s" % [id, k, before[k], after[k]])
	check(l.records.discs == null and l.records.on.is_empty(), "%s: the disc is gone" % id)
	tidy(id)

func _hurt_him(share: float) -> void:
	god = false
	nico().hp = int(nico().max_hp * share)
	GameState.hp = nico().hp

func _each_a() -> void:
	var l := await _begin(16)
	await _one(l, "arguments", "punch")
	await _one(l, "breakfasts", "kick", func(): _egg())
	await _one(l, "chacha", "punch", func(): _huddle())
	await _one(l, "firstflat", "kick")

func _egg() -> void:
	_hurt_him(0.5)
	var hp := nico().hp
	enemies()[0].receive_hit(nico(), {"power": 1.0, "knockdown": true}, 1.0, -1)
	check(nico().hp == hp + int(round(nico().max_hp * 0.03)) and GameState.hp == nico().hp, "breakfasts: three percent (%d, %d)" % [hp, nico().hp])
	god = true

## All of them stand close together.
func _huddle() -> void:
	var i := 0
	for e in enemies():
		e.position = nico().position + Vector2(-60 - 12 * i, 8 * i)
		i += 1

func _each_b() -> void:
	var l := await _begin(30)
	await _one(l, "divorce", "punch", func(): _low_for(8.0))
	await _one(l, "insomnia", "kick")
	await _one(l, "dancing", "punch")
	await _one(l, "onemore", "kick")

## He stays low, but nobody floors him.
func _low_for(secs: float) -> void:
	for i in int(secs * 60.0):
		_hurt_him(0.3)
		await get_tree().physics_frame
	god = true

func _each_c() -> void:
	var l := await _begin(16)
	await _one(l, "parades", "punch")
	await _one(l, "quiet", "kick")
	await _one(l, "microphone", "punch")
	await _one(l, "weddings", "kick")

func _each_d() -> void:
	var l := await _begin(30)
	GameState.set_flag("sx_day")
	await _one(l, "sundays", "punch")
	await _one(l, "landlords", "kick")
	await _one(l, "kettle", "kick")
	await _one(l, "uncles", "punch", func(): _shove())

func _shove() -> void:
	var p := nico()
	p.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 1.0, 1, false)
	check(p.state == "hurt", "uncles: the first fall does not happen (%s)" % p.state)
	p.set_state("idle")
	p.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 1.0, 1, false)
	check(p.state == "knockdown", "uncles: the second one does (%s)" % p.state)

func _each_e() -> void:
	var l := await _begin(18)
	await _one(l, "evenings", "punch", func():
		var h := LaneHazard.strip(room(), Rect2(80, 300, 500, 40), {"warn": 80})
		check(h.warn == 120, "evenings: half as long again (%d)" % h.warn))
	await _one(l, "rain", "kick", func(): _water())
	await _one(l, "trams", "punch", func(): _throw())
	await _one(l, "mother", "kick", func(): _floor())

func _water() -> void:
	var p := nico()
	var h := LaneHazard.strip(room(), Rect2(60, 218, 1800, 126), {"warn": 70, "look": "water", "act": "hit", "share": 0.1})
	var who: Array = await h.struck
	check(not p in who, "rain: the water has not touched him")
	check(who.any(func(a): return a is Enemy), "rain: but the others")

func _throw() -> void:
	var p := nico()
	var box: Array = room().pickups.filter(func(q): return q.kind == "weapon")
	check(box.size() == 2, "trams: two hatboxes lie there")
	p.equip_weapon("hatbox", 1)
	p.facing = -1
	p.throw_held()
	var q: Projectile = room().projectiles[-1]
	check(q.pierce and absf(q.vx) > 500.0, "trams: twice as fast, through everybody (%d)" % q.vx)

func _floor() -> void:
	await frames(20)
	floor_him()
	check(await until(func(): return nico().hp > 0 and not nico().dead, 400), "mother: he gets up again")
	check(absf(nico().hp - nico().max_hp * 0.5) < nico().max_hp * 0.2 and not After.parts.line.has_record("mother"), "mother: with half his health, and only once")
	god = true

# ---------------------------------------------------------------- the pile
func _hand() -> void:
	var l := await _begin(18, 0)
	var rec: LineRecords = l.records
	check(rec.offer() == LineRecords.FIRST_HAND, "hand: the very first three")
	rec.put_on("rain")
	GameState.set_flag("sx_day")
	var both := 0
	var rare := 0
	for i in 300:
		rec.deal(i + 1)
		var h := rec.offer()
		check(h.size() == 3 and not "rain" in h, "hand: three, and never what plays")
		both += 1 if "divorce" in h and "mother" in h else 0
		rare += 1 if "kettle" in h else 0
		check(h == rec.offer(), "hand: the same number deals the same hand")
	check(both == 0, "hand: divorce and mother never together")
	GameState.after.story = {}
	check(rare == 0, "hand: no Kettle Street before Walter is out of the lift")
	GameState.quests["harold3"] = {"state": "done", "step": 0}
	for i in 300:
		rec.deal(i + 1)
		rare += 1 if "kettle" in rec.offer() else 0
	check(rare > 2 and rare < 60, "hand: Kettle Street is rare (%d of 300)" % rare)
	rec.put_on("mother")
	rec.put_on("onemore")
	rec.put_on("quiet")
	check(rec.on == ["mother", "onemore", "quiet"], "hand: three at most")
	rec.put_on("trams")
	for i in 60:
		rec.deal(i + 1)
		check(not "mother" in rec.offer(), "hand: mother only once a service")
	var kept := rec.state()
	rec.end_service()
	check(rec.on.is_empty() and rec.discs == null, "hand: off")
	rec.restore(JSON.parse_string(JSON.stringify(kept)))
	check(rec.on == ["onemore", "quiet", "trams"] and "mother" in rec.had, "hand: and on again after loading")
	rec.end_service()
	var got := []
	rec.heard.connect(func(id, n): got.append([id, n]))
	rec.put_on("trams")
	rec.put_on("uncles")
	check(got.size() == 1 and got[0][0] == "uncles" and GameState.after.line_ever.heard.size() == got[0][1], "hand: what is heard for the first time is said once")
	rec.end_service()
	tidy("hand")

func _cards() -> void:
	var l := await _begin(18, 0)
	var id := [""]
	(func(): id[0] = await l.records.choose("start")).call()
	check(await until(func(): return w.top_menu() is CardBoard, 300), "cards: they lie there")
	var m: CardBoard = w.top_menu()
	await frames(20)
	screen(m, "the first three")
	await snap("cards_start")
	m._born = 0
	m.cards[2].pressed.emit()
	check(await until(func(): return id[0] != "", 600) and id[0] == "arguments", "cards: the third one is on")
	check(Audio.current_music() == "neon_mile" and l.records.on == ["arguments"], "cards: and one hears it")
	await frames(30)
	for x in ["parades", "rain"]:
		l.records.put_on(x)
	(func(): id[0] = await l.records.choose("phone")).call()
	await until(func(): return w.top_menu() is CardBoard, 300)
	m = w.top_menu()
	await frames(20)
	check(m.data.cards[0].note != "", "cards: one reads what falls out")
	await snap("cards_phone")
	m._born = 0
	m._choose("")
	await until(func(): return id[0] == "", 300)
	check(l.records.on.size() == 3, "cards: back leaves everything as it is")
	l.records.end_service()
	await frames(40)
	tidy("cards")

## Ten records with the same stop, three at a time, and a guardian with the loudest of them.
func _stack() -> void:
	var l := await _begin(24)
	GameState.set_flag("sx_day")
	var t := 0
	for trio in [["quiet", "microphone", "parades"], ["weddings", "chacha", "arguments"], ["kettle", "firstflat", "dancing"], ["onemore", "trams", "insomnia"]]:
		for id in trio:
			l.records.put_on(id)
		worth[0] = null
		await stop_at("check", {"sec": 2 if t % 2 == 0 else 3})
		check(await brawl("punch" if t % 2 == 0 else "kick", func(): return worth[0] != null, 14000), "stack: %s do not hang the stop" % [trio])
		t += 1
		await frames(20)
	for id in ["parades", "microphone", "uncles"]:
		l.records.put_on(id)
	worth[0] = null
	await platform_at("sx_salt", "guard", {"sec": 1})
	check(await brawl("kick", func(): return worth[0] != null, 14000), "stack: nor a guardian")
	l.records.end_service()
	await frames(30)
	check(nico().boost.is_empty(), "stack: he has nothing on him")
	tidy("stack")

## Knocked out, standing still and thrown out in the middle, with everything on.
func _falls() -> void:
	var l := await _begin(18)
	for id in ["weddings", "quiet", "rain"]:
		l.records.put_on(id)
	await stop_at("check", {"sec": 2})
	await brawl("punch", func(): return l.records._guest != null, 1500)
	check(l.records._guest != null and l.records._guest.ally, "falls: one has changed sides")
	await snap("weddings")
	floor_him()
	check(await until(func(): return worth[0] != null, 900) and worth[0].is_empty(), "falls: knocked out is lost")
	god = true
	await frames(60)
	check(nico().boost.is_empty() and not room().dry and room().actors.filter(func(a): return a is Enemy).is_empty(), "falls: nothing of it is left, and nobody")
	worth[0] = null
	await stop_at("check", {"sec": 2})
	check(room().dry, "falls: the next stop has them again")
	l.records.end_service()
	check(nico().boost.is_empty() and not room().dry and l.records.stop == null, "falls: off in the middle of a fight")
	check(await brawl("kick", func(): return worth[0] != null, 14000), "falls: which goes on")
	await frames(30)
	l.records.put_on("parades")
	await stop_at("check", {"sec": 1})
	After.drop()
	await frames(5)
	check(l.records.on.is_empty() and l.records.discs == null, "falls: another save, and the pile is empty")

# ---------------------------------------------------------------- the telephone
func _take_card() -> void:
	if await until(func(): return w.top_menu() is CardBoard, 1200):
		var m: CardBoard = w.top_menu()
		m._born = 0
		m.cards[0].pressed.emit()

func _phone() -> void:
	var l := await _begin(18)
	var s: LineStop = await stop_at("phone", {"part": "B"})
	await frames(70)
	await snap("phone_rings")
	steer(Vector2(-1, -1))
	check(await until(func(): return s._picked, 900), "phone: walking up to it picks it up")
	steer(Vector2.ZERO)
	await until(func(): return w.dialogue.active, 600)
	await frames(12)
	await snap("phone_talk")
	_take_card()
	check(await until(func(): return worth[0] != null, 2400), "phone: and it comes to an end")
	check(l.records.on.size() == 1 and worth[0].get("coins", -1) == 0, "phone: with a record on")
	check(GameState.after.line_ever.tel.said == ["ah_tel1"], "phone: her first words")
	await frames(20)
	tidy("phone")
	var said := []
	for i in 20:
		said.append(s.next_words() if is_instance_valid(s) else _words_of(l))
	check(said.slice(0, 4) == ["ah_tel2", "ah_tel3", "ah_tel4", "ah_tel5"], "phone: the story's words in their order (%s)" % [said.slice(0, 4)])
	for i in range(1, said.size()):
		check(said[i] != said[i - 1] and (Content.captions.has(said[i]) or not Content.lines(said[i]).is_empty()), "phone: never the same twice running, and never nothing: %s" % said[i])
	GameState.set_flag("sx_hatch")
	check(_words_of(l) == "ah_tel6", "phone: through the floor, once the hatch is open")
	l.records.end_service()

func _words_of(l: Node) -> String:
	var s: LineStop = load("res://scripts/after/stop_phone.gd").new()
	s.part = l
	var id: String = s.next_words()
	s.free()
	return id

func _phone_ways() -> void:
	var l := await _begin(30)
	for button in ["punch", "kick"]:
		worth[0] = null
		var s: LineStop = await stop_at("phone", {"part": "B"})
		steer(Vector2.LEFT)
		await until(func(): return s.s_of(nico()) < 245.0, 600)
		steer(Vector2.ZERO)
		await frames(10)
		_take_card()
		await tap(button, 2)
		check(await until(func(): return worth[0] != null, 2400), "phone_ways: %s near it picks it up" % button)
		await frames(20)
	check(l.records.on.size() == 2, "phone_ways: two records by now")
	worth[0] = null
	await stop_at("phone", {"part": "A"})
	check(await until(func(): return worth[0] != null, 2400) and worth[0].get("coins", -1) == 0, "phone_ways: whoever stands still hears it stop")
	await frames(20)
	tidy("phone_ways, still")
	worth[0] = null
	var s2: LineStop = await stop_at("phone", {"part": "B"})
	nico().position = s2.at(120, 330)
	steer(Vector2.LEFT)
	check(await until(func(): return worth[0] != null, 600), "phone_ways: whoever walks past is through")
	steer(Vector2.ZERO)
	await frames(20)
	l.records.end_service()
	await frames(20)
	tidy("phone_ways")

# ---------------------------------------------------------------- the landing
func _visit(n: int, flags: Array = [], more: Dictionary = {}) -> void:
	var ever: Dictionary = {"services": n}
	ever.merge(more, true)
	GameState.after["line_ever"] = ever
	for f in flags:
		GameState.set_flag(f)
	check(await w.change_room("ul_vault", "x:400"), "landing: up")
	await until(func(): return not w.transitioning, 600)
	check(await w.change_room("sx_landing", "x:380"), "landing: and down again")
	await until(func(): return not w.transitioning, 600)
	await frames(20)

func _here() -> Array:
	return room().npcs.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion()).map(func(n): return n.npc_id)

## Everything in the room answers: every look spot and everybody who sits there. Boxes are tapped away.
func _all_answer(what: String) -> void:
	for pr in room().props.filter(func(p): return p.type == "look_spot" and not p.talk in ["sx_board", "sx_handcar"] and p.can_use()):
		if room().npcs.any(func(n): return is_instance_valid(n) and n.talkable and n.position.distance_to(pr.position) < 16.0):
			continue                         # (somebody sits in front of it, and the button is about him)
		var before: int = w.hud.get_instance_id()
		var spoke := [false]
		var id := GameState.pick(pr.talk, "")
		var known: bool = Story.use_of(id).is_valid() or Content.looks.has(id)
		check(known and before != 0, "%s: %s has an answer" % [what, id])
		(func():
			check(await ask(id), "%s: %s answers to the button" % [what, id])
			spoke[0] = true).call()
		check(await until(func(): return spoke[0], 900), "%s: %s comes to an end" % [what, id])
	for n in room().npcs.duplicate():
		if is_instance_valid(n) and n.talkable:
			var done := [false]
			(func():
				check(await ask(n.npc_id), "%s: %s answers to the button" % [what, n.npc_id])
				done[0] = true).call()
			check(await until(func(): return done[0], 900), "%s: %s has said it" % [what, n.npc_id])
	await frames(10)
	check(nico().calm.is_empty() and nico().control_enabled and not room().cutscene, "%s: and he can go" % what)

func _landing() -> void:
	await _begin(18, 0)
	check(_here().is_empty(), "landing: nobody at first")
	await snap("landing_0")
	await _all_answer("0 services")
	await _visit(1)
	check(_here() == ["finch"], "landing: Mrs. Finch after the first service")
	await _all_answer("1 service")
	await _visit(5, ["sx_salt_seen", "sx_salt_open", "sx_canal_seen"], {"lost": ["runner", "groom"], "seen": ["check", "gate", "tea"]})
	check("kowal" in _here() and "insp_lunch" in _here(), "landing: five services: somebody retired, somebody at lunch (%s)" % [_here()])
	await snap("landing_5")
	await _all_answer("5 services")
	var p := nico()
	GameState.hp = 10
	p.hp = 10
	check(await ask("sx_stove"), "landing: the stove answers")
	check(p.hp == p.max_hp and GameState.hp == p.max_hp, "landing: the stove mends him")
	await _visit(10, ["sx_canal_open", "sx_kettle_seen"], {"lost": ["runner", "groom", "mime"]})
	await _all_answer("10 services")
	await snap("landing_10")

func _landing_day() -> void:
	await _begin(30, 0)
	var stops: Array = Content.after.line.stops.keys()
	var lost: Array = Content.after.line.lost.map(func(l): return l.id)
	await _visit(20, ["sx_salt_open", "sx_canal_open", "sx_hatch", "sx_kettle_open", "sx_sea_open"], {"lost": lost, "seen": stops, "depth": 6, "bag": 31})
	check("reed" in _here() and not "boggs" in _here(), "landing_day: one of the two is on duty (%s)" % [_here()])
	await _all_answer("20 services")
	check(After.parts.landing._last_find == lost.size() - 2 or After.parts.landing._last_find >= -1, "landing_day: the shelf goes on")
	for i in lost.size():
		check(await ask("sx_shelf"), "landing_day: the shelf answers")
	await _visit(31, ["sx_day"], {"lost": lost, "seen": stops, "depth": 9, "bag": 44})
	await snap("landing_31")
	await _all_answer("31 services, after Opening Day")
	nico().position = Vector2(500, 281)
	await frames(80)
	await snap("landing_31_east")
	check(_here().size() + 1 <= 6, "landing_day: six sheets at most")
	check(After.parts.landing.notice().contains("FOUR MINUTES LATE"), "landing_day: the newest notice")
	check(await w.change_room("sx_bore", "x:1600"), "landing_day: the bore")
	await until(func(): return not w.transitioning, 600)
	await frames(20)
	await _all_answer("the bore")
	await snap("bore_notice")

func _wake() -> void:
	await _begin(18, 0)
	var la: Node = After.parts.landing
	for i in 9:
		if i > 0:
			await _visit([1, 3, 5, 6, 8, 10, 20, 31][i - 1], ["sx_salt_open"] if i == 3 else (["sx_canal_open"] if i == 5 else (["sx_day"] if i == 8 else [])), {"labels": i})
		var done := [false]
		(func():
			await la.wake(room(), "sx_salt")
			done[0] = true).call()
		await frames(70)
		if i in [0, 5]:
			await snap("wake_%d" % i)
		if i % 2 == 0:
			await tap("punch", 2)
		check(await until(func(): return done[0], 1200), "wake: he gets up (%d)" % i)
		check(nico().calm.is_empty() and nico().position.distance_to(la.FLOOR) < 3.0, "wake: beside the bench")
		check(int(GameState.after.line_ever.labels) == i + 1, "wake: the next label next time")
		check(nico().get_children().any(func(c): return c is Node2D and c.get_script() == la.Worn), "wake: he still wears it")
		await frames(30)
		if i == 5:
			await snap("wake_worn")
	check(w.hud.get_children().filter(func(c): return c.get_script() == la.Tag).is_empty(), "wake: no label is left on the screen")
	tidy("wake")
	SaveService.save_game()
	la.wake(room(), "sx_salt")
	await frames(40)
	await close_and_load()               # closed while the label swings: this took the whole program down
	await frames(30)
	check(room() != null and nico().control_enabled and nico().calm.is_empty(), "wake: closed while the label hangs there, and nothing goes on")

# ---------------------------------------------------------------- Arthur's wishes
func _wishes() -> void:
	var l := await _begin(18, 1)
	var x := LineWishes.new(l)
	var last := ""
	for i in 40:
		var id := x.deal(i + 1)
		check(id != "" and id != last and x.text() != "", "wishes: never the last one again (%s)" % id)
		check(not id in ["clean", "through", "late", "early", "asleep", "post"], "wishes: nothing he cannot do yet: %s" % id)
		last = id
	GameState.after.line_ever.services = 9
	for f in ["sx_kettle_open", "sx_sea_open", "sx_day"]:
		GameState.set_flag(f)
	for i in 100:
		check(x.deal(i + 1) != "post", "wishes: no sack before the letters are out of the mail car, or no door would ever have one")
	GameState.after.story["canal"] = 1
	var seen := {}
	for i in 400:
		seen[x.deal(i + 1)] = true
	check(seen.size() == 10, "wishes: all ten in the end (%d)" % seen.size())
	for row in [["asleep", "hush", {"coins": 3, "asleep": 5}, {"coins": 1, "asleep": 4}], ["asleep", "lastcall", {"coins": 3, "right": 5}, {"coins": 2, "right": 4, "wrong": 1}],
			["unseen", "dark", {"coins": 2}, {"coins": 1}], ["post", "mail", {"coins": 2, "secs": 44.0}, {"coins": 2, "secs": 46.0}],
			["found", "lost", {"coins": 2, "found": "mime"}, {"coins": 2}], ["early", "express", {"coins": 3, "left": 15.0}, {"coins": 3, "left": 14.0}]]:
		x.restore(row[0], false)
		x.book_stop(row[1], row[3])
		x.book_stop("check", row[2])
		x.book_stop(row[1], {})
		check(not x.done, "wishes: %s is not that easy" % row[0])
		x.book_stop(row[1], row[2])
		check(x.done, "wishes: %s has come true" % row[0])
	x.restore("clean", false)
	x.book_platform("sx_kettle", "rush", 1)
	x.book_platform("sx_salt", "rush", 0)
	check(not x.done, "wishes: he has lain on her floor")
	x.book_platform("sx_kettle", "rush", 0)
	check(x.done, "wishes: clean")
	x.restore("thirsty", false)
	x.book_stop("tea", {"coins": 0})
	x.book_platform("sx_salt", "rush", 0)
	check(not x.done, "wishes: he has had tea")
	x.book_stop("check", {"coins": 2})
	x.book_platform("sx_canal", "rush", 0)
	check(x.done, "wishes: thirsty")
	x.restore("through", false)
	l.book()["through"] = 2
	x.book_platform("sx_sea", "guard", 0)
	check(not x.done, "wishes: sent up once")
	l.book()["through"] = 3
	x.book_platform("sx_sea", "guard", 0)
	check(x.done, "wishes: the whole line")
	x.restore("hat", false)
	x.wears_hat("")
	check(not x.done, "wishes: no hat")
	x.wears_hat("bowler")
	check(x.done, "wishes: a hat")
	x.restore("late", false)
	x.book_late(9)
	check(not x.done, "wishes: nine minutes")
	x.book_late(10)
	check(x.done, "wishes: ten")
	l.book().erase("through")

## The hooks in the engine without a record: nobody notices them.
func _hooks() -> void:
	await _begin(18)
	var r := room()
	check(r.warn_mult == 1.0 and not r.dry and not r.hushed and nico().boost.is_empty(), "hooks: at rest")
	var fell := []
	r.floored.connect(func(who, _by, _d): fell.append(who))
	var e: Enemy = r.spawn_enemy("insp_brawler", nico().position + Vector2(30, 0), {"tier": 1, "drops": []})
	var hp := e.hp
	e.receive_hit(nico(), {"power": 5.0, "hitstun": 10}, 10.0, 1)
	var plain := hp - e.hp
	nico().boost = {"blow": func(_t, _d, raw): return raw * 3.0}
	hp = e.hp
	e.receive_hit(nico(), {"power": 5.0, "hitstun": 10}, 10.0, 1)
	check(absi(hp - e.hp - plain * 3) <= 2, "hooks: a blow three times as hard (%d, %d)" % [plain, hp - e.hp])
	for i in 3:
		e.receive_hit(nico(), {"power": 1.0, "knockdown": true}, 1.0, 1)
	check(fell.size() == 1, "hooks: he goes down once (%d)" % fell.size())
	r.hushed = true
	check(not e.start_attack("e_jab") and not r.request_token(e), "hooks: hushed")
	r.at_rest()
	check(not r.hushed and nico().boost.is_empty(), "hooks: at rest again")
	r.remove_actor(e)
	var secs := []
	for q in [1.0, 1.25]:
		nico().boost = {"pace": q}
		nico().position = Vector2(300, 300)
		steer(Vector2.RIGHT)
		await frames(60)
		secs.append(nico().position.x - 300.0)
		steer(Vector2.ZERO)
		await frames(20)
	check(absf(secs[1] / secs[0] - 1.25) < 0.05, "hooks: a quarter faster (%s)" % [secs])
	var took := []
	for q in [1.0, 1.2]:
		nico().boost = {"quick": q}
		nico().start_attack("punch_c")
		var t := 0
		while nico().state == "attack" and t < 120:
			t += 1
			await get_tree().physics_frame
		took.append(t)
		await frames(20)
	check(absf(float(took[0]) / took[1] - 1.2) < 0.1, "hooks: a fifth quicker (%s)" % [took])
	nico().boost = {}
