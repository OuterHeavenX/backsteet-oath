extends "res://tests/after_base.gd"
## What the evenings after the story lean on in the engine: tricks and blows that are told, hats that fly, offers of ACTION, foes who go
## home, the dark, throws that come back, a load that must not break, moving ground, guests with numbers of their own, talk that takes
## turns, conditions, the cards of the pause menu, closed streets, what is left when a job is over, other people behind the curtain.

const PARTS := ["tricks", "hats", "offers", "hearts", "dark", "gate", "returns", "gentle", "deck", "guests", "words", "pause", "street", "up",
	"resume", "company", "cast", "mood", "patrol", "overlay", "names", "key", "stripes", "bells", "tones", "strips", "things", "gesture", "asks", "made", "early", "shelves"]

func _tricks() -> void:
	await evening("oq_kettle", "x:700")
	var seen: Array = []
	var got: Array = []
	room().trick.connect(func(what, target, result, floored): seen.append([what, target, result, floored]))
	room().nico_hit.connect(func(from, result, floored, _blow): got.append([from, result, floored]))
	var e := dummy(nico().position.x + 26.0, nico().position.y)
	await frames(4)
	nico().facing = 1
	await tap("kick")
	await frames(30)
	check(seen.size() == 1 and seen[0][0] == "kick" and seen[0][1] == e and seen[0][2] == "hit", "tricks: a kick is told once (%s)" % [seen])
	check(await until(func(): return e.state == "idle" and nico().state == "idle", 300), "tricks: both stand again (%s, %s)" % [e.state, nico().state])
	seen.clear()
	e.hp = 1
	e.position = nico().position + Vector2(26, 0)
	e.vel = Vector2.ZERO
	await frames(2)
	nico().facing = 1
	await tap("kick")
	await frames(30)
	check(seen.size() == 1 and seen[0][3], "tricks: the last kick floors him (%s)" % [seen])
	seen.clear()
	await frames(60)
	var d := dummy(nico().position.x + 90.0, nico().position.y)
	nico().equip_weapon("crate")
	nico().facing = 1
	nico().throw_held()
	await frames(60)
	check(seen.any(func(s): return s[0] == "thrown" and s[1] == d), "tricks: a crate that hits is a throw (%s)" % [seen])
	got.clear()
	god = false
	d.position = nico().position + Vector2(24, 0)
	nico().receive_hit(d, {"kb": 40, "hitstun": 10}, 5.0, -1)
	nico().invuln = 0
	nico().state = "guard"
	nico().guard_t = 30
	nico().facing = 1
	nico().receive_hit(d, {"kb": 40, "hitstun": 10}, 5.0, -1)
	god = true
	check(got.size() == 2 and got[0][1] == "hit" and got[1][1] == "block", "tricks: blows on Nico are told, blocked ones too (%s)" % [got])

func _hats() -> void:
	await evening("oq_kettle", "x:700")
	var e := dummy(nico().position.x + 60.0, nico().position.y)
	e.wear_hat("cone")
	check(e.hat == "cone", "hats: a foe wears one")
	var h := e.lose_hat(1)
	check(h != null and e.hat == "" and room().things.has(h), "hats: it flies off and the room moves it")
	check(await until(func(): return h.down, 240), "hats: it lands")
	check(absf(h.position.x - e.position.x) < 160.0, "hats: not far away")
	h.lies = 30
	check(await until(func(): return not is_instance_valid(h), 90), "hats: it fades")
	check(e.lose_hat() == null, "hats: no hat, nothing flies")
	GameState.set_flag("follower_biscuit")
	GameState.after["prizes"] = {"cone": 1, "string": 1}
	GameState.after["wear"] = {"nico": "", "biscuit": "cone"}
	await w.change_room("oq_kettle", "x:600", true)
	await quiet_moment()
	var dog := npc("biscuit")
	check(dog != null and dog.hat == "cone", "hats: Biscuit has his on in the next street as well")
	# his own hat comes off for a scene: neither sheet is unpacked a second time for that
	GameState.after.wear["nico"] = "cone"
	room().dress_player()
	var both := func() -> bool: return SpriteLib.sheets().has("nico") and SpriteLib.sheets().has("nico_hat")
	check(nico().hat == "cone" and both.call(), "hats: on his head, and both sheets are at hand")
	var flat: Dictionary = SpriteLib.character("nico_hat")
	room().set_cutscene(true)
	check(nico().hat == "" and both.call(), "hats: off for a scene")
	await room().change_cast(["dogs_brawler"])
	check(both.call(), "hats: also when others come into the street")
	room().set_cutscene(false)
	check(nico().hat == "cone" and is_same(nico().sheet, flat), "hats: on again, the same sheet as before")
	GameState.after.wear["nico"] = ""
	room().dress_player()
	check(nico().hat == "" and not SpriteLib.sheets().has("nico_hat"), "hats: hung on the hook, and nothing of it stays in memory")
	# whoever threw somebody may be gone before that one lands
	var up := dummy(nico().position.x + 90.0, nico().position.y)
	var by := dummy(nico().position.x + 60.0, nico().position.y)
	up.thrower = by
	up.set_state("thrown")
	up.z = 12.0
	room().actors.erase(by)
	by.free()
	await frames(40)
	check(is_instance_valid(up) and up.state != "thrown", "hats: a flying man comes down although his thrower is gone (%s)" % (up.state if is_instance_valid(up) else "gone"))

func _offers() -> void:
	await evening("oq_kettle", "x:700")
	var n := [0]
	room().offer("shake", "SHAKE", "Shake his hand", nico().position + Vector2(10, 0), func(): n[0] += 1)
	await frames(2)
	check(nico().context_short() == "SHAKE" and "Shake his hand" in nico().current_context_text(), "offers: the button says what it does")
	await tap("interact")
	await frames(4)
	check(n[0] == 1, "offers: ACTION does it")
	nico().equip_weapon("crate")
	await frames(2)
	check(nico().context_short() == "SHAKE", "offers: also with full arms")
	await put(nico().position.x + 120.0, nico().position.y)
	check(nico().context_short() == "THROW", "offers: only there")
	room().withdraw("shake")
	check(room().offers.is_empty(), "offers: taken back")

## One word on the button that waits for a thumb: any of the five buttons, one press at a time, and he does not strike meanwhile.
func _gesture() -> void:
	await evening("oq_kettle", "x:700")
	var part: AfterPart = After.parts.calls
	var p := nico()
	var seen := []
	var res := [null]
	act("punch", true)
	await frames(2)
	var go := func(): res[0] = await part.gesture(room(), "CLAP", p.position + Vector2(30, 0), 3, func(i): seen.append(i))
	go.call()
	await frames(20)
	act("punch", false)
	check(p.context_short() == "CLAP" and seen.is_empty(), "gesture: the word stands on the button, and a button held since before does not count")
	for b in ["punch", "kick", "interact"]:
		await tap(b)
		await frames(24)
		check(p.state in ["idle", "walk"], "gesture: %s is not a blow" % b)
	check(seen == [0, 1, 2] and res[0] == true, "gesture: three presses, one after the other (%s)" % [seen])
	check(p.calm.is_empty() and room().offers.is_empty(), "gesture: his hands are his own again")
	go.call()
	await frames(4)
	part.run += 1
	await frames(4)
	check(res[0] == false and p.calm.is_empty(), "gesture: another try has begun, nobody waits for it any more")
	tidy("gesture")

## A thing that any blow and anything thrown strikes, that stands in the way, that can be used, and that is gone when the job is.
func _things() -> void:
	await evening("oq_kettle", "x:700")
	var p := nico()
	var n := {"hit": 0, "use": 0}
	var t := AfterThing.put(room(), "no_such_picture", p.position + Vector2(34, 0), {"size": Vector2(40, 50), "solid": Vector2(36, 10),
			"hit": func(_who): n.hit += 1, "use": ["BANG", "Bang on it", func(): n.use += 1]})
	await frames(4)
	check(p.context_short() == "BANG", "things: ACTION is offered")
	for b in ["punch", "kick", "interact"]:
		p.facing = 1
		await tap(b)
		await frames(40)
	check(n.hit == 2 and n.use == 1, "things: PUNCH and KICK strike it, ACTION uses it (%s)" % [n])
	var x := p.position.x
	steer(Vector2.RIGHT)
	await frames(60)
	steer(Vector2.ZERO)
	check(p.position.x < t.position.x - 10.0, "things: he cannot walk through it (%d of %d)" % [p.position.x, t.position.x])
	check(not await_moved(t), "things: it stands")
	var there: bool = await t.move_to(t.position.x + 60.0, 240.0)
	check(there and t.position.x > x + 80.0, "things: it slides")
	n.hit = 0
	p.equip_weapon("brick")
	p.facing = 1
	await tap("interact")
	check(await until(func(): return n.hit == 1, 90), "things: a brick strikes it as well")
	room().at_rest()
	await frames(3)
	check(not is_instance_valid(t) and room().offers.is_empty() and room().props.all(func(q): return is_instance_valid(q)), "things: gone with the job")

func await_moved(t: Node2D) -> bool:
	return absf(t.position.x - nico().position.x) > 200.0

func _hearts() -> void:
	await evening("oq_kettle", "x:700")
	var e := dummy(nico().position.x + 80.0, nico().position.y)
	e.hold = false
	var cash := GameState.xp + GameState.level * 100000
	e.lose_heart("My feet hurt.")
	await frames(3)
	check(e.counted and e.leaving == 1 and not e in room().hittables_for(nico()), "hearts: he counts, he goes, nobody hits him")
	check(GameState.xp + GameState.level * 100000 > cash, "hearts: he pays like a beaten one")
	check(await until(func(): return not is_instance_valid(e), 900), "hearts: he is gone in the end")
	var out := dummy(nico().position.x + 80.0, nico().position.y)
	var left := room().take_out(out)
	check(left.get_child_count() == 1 and out.counted, "hearts: taken out over the curb he leaves his picture and counts")
	left.queue_free()

func _dark() -> void:
	await evening("oq_kettle", "x:300")
	room().dark_brawl = 60.0
	var a := dummy(800.0, 290.0)
	var b := dummy(826.0, 290.0)
	a.hold = false
	b.hold = false
	await frames(2)
	check(room().pick_target(a) == b and b in room().hittables_for(a), "dark: far from him they take each other for him")
	var hp := a.hp + b.hp
	check(await until(func(): return not is_instance_valid(a) or not is_instance_valid(b) or a.hp + b.hp < hp, 900), "dark: and they do hit each other")
	room().dark_brawl = 0.0
	check(room().pick_target(b) == nico(), "dark: with the lights on only him")

func _gate() -> void:
	await evening("oq_kettle", "x:700")
	var men: Array = []
	for i in 5:
		men.append(dummy(500.0 + 80.0 * i, 290.0))
	var got := men.filter(func(e): return room().request_token(e)).size()
	check(got == 2, "gate: the usual two at once (%d)" % got)
	for e in men:
		room().release_token(e)
	room().token_gate = func(e): return 0 if e == men[0] else 4
	check(not room().request_token(men[0]), "gate: 0 = he may not")
	got = men.filter(func(e): return room().request_token(e)).size()
	check(got == 4, "gate: four at once when the rule says so (%d)" % got)
	room().token_gate = Callable()

func _returns() -> void:
	await evening("oq_kettle", "x:700")
	room().returns = {"reach": 64.0, "depth": 12.0, "ticks": 14}
	var seen: Array = []
	room().trick.connect(func(what, _t, _r, _f): seen.append(what))
	var e := dummy(nico().position.x + 150.0, nico().position.y)
	nico().facing = 1
	var pr := room().spawn_projectile(e, "crate", e.position + Vector2(-14, 0), 28.0, -1, 1)
	await until(func(): return not is_instance_valid(pr) or absf(pr.position.x - nico().position.x) < 70.0, 120)
	await tap("punch")
	await frames(6)
	check("return" in seen, "returns: a punch in time sends it back (%s)" % [seen])
	var hp := e.hp
	await frames(50)
	check(e.dead or e.hp < hp, "returns: it finds whoever threw it")
	room().returns = {}

func _gentle() -> void:
	Content.weapons["test_cake"] = {"name": "Cake", "family": "throwable", "carry": true, "attack": "", "power": 0, "durability": 1, "gentle": {"speed": 0.85, "kick": 0.6}}
	await evening("oq_kettle", "x:700")
	var got: Array = []
	room().nico_hit.connect(func(_a, result, floored, _b): got.append([result, floored]))
	nico().equip_weapon("test_cake")
	var e := dummy(nico().position.x + 22.0, nico().position.y)
	await frames(4)
	nico().facing = 1
	var hp := e.hp
	await tap("punch")
	await frames(24)
	check(nico().held == "test_cake" and e.hp < hp, "gentle: PUNCH shoves and keeps it")
	e.hold = true                     # the punch has woken him: from here on he only stands there again
	nico().receive_hit(e, {"kb": 40, "hitstun": 10}, 5.0, -1)
	check(nico().held == "test_cake" and got == [["hit", false]], "gentle: an ordinary blow does not take it from him (%s)" % [got])
	await frames(60)
	act("guard", true)
	await frames(6)
	check(nico().state == "guard" and signf(e.position.x - nico().position.x) != float(nico().facing), "gentle: GUARD turns his back")
	got.clear()
	nico().invuln = 0
	nico().receive_hit(e, {"kb": 40, "hitstun": 10}, 50.0, -1)
	act("guard", false)
	check(got == [["back", false]] and nico().held == "test_cake", "gentle: his back takes it (%s)" % [got])
	room().remove_actor(e)
	await frames(30)
	await tap("jump")
	await frames(4)
	check(not nico().is_airborne(), "gentle: no jumping")
	check(nico().context_short() == "SET DOWN", "gentle: the button says so")
	await tap("interact")
	await frames(6)
	check(nico().held == "" and room().pickups.any(func(p): return p.weapon_id == "test_cake"), "gentle: ACTION sets it down")
	Content.weapons.erase("test_cake")

func _deck() -> void:
	await evening("oq_kettle", "x:700")
	room().carry_rect = Rect2(600, 200, 200, 150)
	room().carry_v = Vector2(60, 0)
	var x := nico().position.x
	await frames(30)
	check(nico().position.x > x + 20.0, "deck: moving ground takes him along (%.0f)" % (nico().position.x - x))
	room().carry_v = Vector2.ZERO
	x = nico().position.x
	await frames(20)
	check(absf(nico().position.x - x) < 1.0, "deck: and lets him stand")

func _guests() -> void:
	await evening("oq_kettle", "x:700", {"ng": 2})
	var plain: Boss = room().spawn_enemy("duke", Vector2(900, 290), {})
	var guest: Boss = room().spawn_enemy("duke", Vector2(1000, 290), {"boss": {"hp": 1150, "speed": 78, "xp": 0, "cash": 0}, "no_ng": true, "brain": "res://tests/quiet_brain.gd"})
	check(guest.max_hp == 1150 and guest.xp_reward == 0, "guests: a boss comes with numbers of his own (%d)" % guest.max_hp)
	check(plain.max_hp != 1150, "guests: the real one keeps his")
	check(guest.brain != null and plain.brain == null, "guests: and with a head of his own")
	guest.evade = 1.0
	guest.evade_cd = 0
	guest.hold = false
	guest.position = nico().position + Vector2(40, 0)
	guest.set_state("idle")
	guest.notice_attack(nico())
	check(guest.state == "jump", "guests: who is told to jump out of the way does")
	room().remove_actor(plain)
	room().remove_actor(guest)

func _words() -> void:
	await evening("oq_kettle", "x:700", {"after": {"story": {"drum": 3, "opened": 1}}})
	for row in [["ah:drum", true], ["ah:drum>=3", true], ["ah:drum>=4", false], ["ah:drum==3", true], ["ah:drum==2", false], ["ah:off==0", true], ["!ah:opened", false], ["ah:reply", false], ["act4_done & ah:drum==3", true]]:
		check(GameState.check(row[0]) == row[1], "words: %s is %s" % row)
	var said: Array = []
	Content.npc_talk["test_man"] = [{"if": "act4_done", "say": "t_one", "turn": true}, {"if": "ah:opened", "say": "t_two", "turn": true}, {"if": "ah:reply", "say": "t_never", "turn": true}, {"if": "", "say": "t_always"}]
	for id in ["t_one", "t_two", "t_never", "t_always"]:
		Content.dialogue[id] = [["nico", "neutral", id]]
	var who: NPC = room().spawn_npc("test_man", "alvarez", Vector2(760, 280), {})
	for i in 4:
		await play(func(): await Story._chat(who))
		said.append(str(Story._turns.get("test_man", "-")))
	check(said == ["t_one", "t_two", "", "t_one"], "words: what neighbours say takes turns, then the old line, then from the top (%s)" % [said])
	Content.npc_talk.erase("test_man")

func _pause() -> void:
	await evening("oq_kettle", "x:700", {"lamps": 28})
	var cards: Array = After.pause_cards()
	check(cards.size() >= 1 and "28" in str(cards[0].sub), "pause: the lamps have a card (%s)" % [cards])
	await tidy("pause")

## A piece that runs as a job and is gone again at the end of the test.
func _dummy_part() -> AfterPart:
	var p: AfterPart = load("res://tests/after_dummy.gd").new()
	p.name = "dummy"
	After.add_child(p)
	After.parts["dummy"] = p
	return p

func _no_dummy(p: AfterPart) -> void:
	After.parts.erase("dummy")
	p.queue_free()

func _street() -> void:
	await evening("oq_kettle", "x:700")
	var p := _dummy_part()
	check(After.why_not() == "" and After.start(p), "street: a job begins (%s)" % After.why_not())
	check(p.dressed == ["oq_kettle"] and room().closed, "street: its rules hold at once")
	var stop: Node = room().props.filter(func(q): return q.type == "bus_stop")[0]
	await put(stop.position.x, stop.position.y + 6.0)
	check(room().find_context(nico()).is_empty(), "street: no bus while somebody is on the line (%s)" % [room().find_context(nico())])
	var door: Dictionary = room().data.doors[0]
	await put(float(door.x), room().walk_top + 2.0)
	check(room().find_context(nico()).is_empty(), "street: no doors either")
	room().try_door(door)
	await frames(4)
	check(room().room_id == "oq_kettle" and not w.transitioning, "street: not even by pushing up")
	var man: NPC = room().spawn_npc("somers", "alvarez", nico().position + Vector2(20, 0), {})
	await frames(2)
	check(room().find_context(nico()).is_empty(), "street: neighbors wait")
	man.on_job = true
	check(room().find_context(nico()).get("node") == man, "street: whoever belongs to the call can be spoken to")
	room().remove_npc(man)
	await put(30.0, 290.0)
	steer(Vector2(-1, 0))
	await frames(70)
	steer(Vector2.ZERO)
	check(room().room_id == "oq_kettle" and nico().position.x > 4.0, "street: the west side is shut (%.0f)" % nico().position.x)
	await put(room().width - 30.0, 290.0)
	steer(Vector2(1, 0))
	await until(func(): return room() != null and room().room_id != "oq_kettle", 240)
	steer(Vector2.ZERO)
	await until(func(): return not w.transitioning, 240)
	check(room().room_id == "oq_brickrow" and p.dressed == ["oq_kettle", "oq_brickrow"] and room().closed, "street: the east side is open, and the rules come along (%s)" % [p.dressed])
	room().lock_exits(true, "Not yet!")
	room().set_arena(200, 700)
	room().offer("x", "X", "x", Vector2.ZERO, func(): pass)
	room().token_cap = 1
	room().token_gate = func(_e): return 0
	room().returns = {"reach": 1.0}
	room().dark_brawl = 40.0
	nico().always_run = true
	nico().set_calm({"speed": 40})
	RoomVisuals.asked["oq_kettle"] = ""
	var r := p.run
	check(p.mine(r), "street: this try is the present one")
	After.over(p)
	check(not p.mine(r) and RoomVisuals.asked.is_empty(), "street: when it is over no scene of it goes on")
	await tidy("street")
	_no_dummy(p)

func _up() -> void:
	await evening("oq_kettle", "x:700")
	var p := _dummy_part()
	After.start(p)
	var r := p.run
	god = false
	nico().hp = 0
	nico().take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	check(await until(func(): return p.falls == 1 and not nico().dead, 600), "up: the job sees to him")
	god = true
	check(nico().hp == roundi(GameState.max_hp() * 0.5) and GameState.hp == nico().hp and nico().state == "getup", "up: he gets up with half of it (%d, %s)" % [nico().hp, nico().state])
	check(not p.mine(r) and p.mine(p.run), "up: the scenes of the lost try stop")
	await frames(90)
	check(w.top_menu() == null and not w.defeated and nico().control_enabled, "up: no menu, he can go on")
	After.over(p)
	await tidy("up")
	_no_dummy(p)

func _resume() -> void:
	await evening("oq_kettle", "x:700")
	var p := _dummy_part()
	p.here = "oq_brickrow"
	GameState.set_flag("follower_biscuit")
	w._load_room("oq_brickrow", "x:500", true)
	await quiet_moment()
	check(After.job == p and p.dressed == ["oq_brickrow"] and room().closed, "resume: a saved ride goes on where it was closed (%s)" % [p.dressed])
	check(npc("biscuit") == null, "resume: without the dog")
	check(After.home.room == "oq_brickrow", "resume: and knows where it is")
	After.over(p)
	p.asked = 0
	await w.change_room("oq_kettle", "x:600", true)
	check(After.job == null and p.asked == 0, "resume: only when a game is loaded")
	await tidy("resume")
	_no_dummy(p)

func _company() -> void:
	await evening("oq_kettle", "x:700")
	check(After.why_not() == "", "company: alone he may go")
	var h: NPC = room().spawn_npc("hollis", "hollis", nico().position + Vector2(-30, 0), {"escort": true, "mode": "follow"})
	check(After.company(room()) == h and "Hollis" in After.why_not(), "company: not with Mr. Hollis (%s)" % After.why_not())
	room().remove_npc(h)
	await frames(2)
	var soup: NPC = room().spawn_npc("trolley", "mags", nico().position + Vector2(-30, 0), {"escort": true, "mode": "leave"})
	check("soup" in After.why_not(), "company: nor with the soup, and nobody has a trolley on his arm (%s)" % After.why_not())
	room().remove_npc(soup)
	await frames(2)
	Chains.paint_running = "paint1"
	check(After.why_not() != "", "company: not with a brush in his hand")
	Chains.paint_running = ""
	Story.busy = true
	check(After.why_not() != "", "company: not in the middle of a story")
	Story.busy = false
	check(After.why_not() == "", "company: then again")

func _cast() -> void:
	await evening("oq_kettle", "x:700")
	var a: NPC = room().spawn_npc("kiki", "kiki", Vector2(500, 280), {})
	SpriteLib.character("walter")
	await room().change_cast(["birdie", "kiki"])
	check("kiki" in SpriteLib.sheets() and "birdie" in SpriteLib.sheets() and "nico" in SpriteLib.sheets(), "cast: who is here stays, who comes is there")
	check(not "walter" in SpriteLib.sheets(), "cast: whoever nobody wears is gone")
	room().remove_npc(a)
	await room().change_cast([])
	check(not "kiki" in SpriteLib.sheets(), "cast: and who has left as well (%s)" % [SpriteLib.sheets()])

func _mood() -> void:
	await evening("bw_steps", "x:700")
	check(room().vis.mood == "open", "mood: the story's picture (%s)" % room().vis.mood)
	RoomVisuals.asked["bw_steps"] = ""
	await w.change_room("bw_steps", "x:700", true)
	await quiet_moment()
	check(room().vis.mood == "", "mood: another one is asked for (%s)" % room().vis.mood)
	RoomVisuals.asked["bw_steps"] = "not_painted"
	await w.change_room("bw_steps", "x:700", true)
	await quiet_moment()
	check(room().vis.mood == "open", "mood: one that is not painted does not count")
	RoomVisuals.asked.clear()

## While a call runs nothing of the main story starts in the same street: no waves, no boss.
func _patrol() -> void:
	await evening("oq_kettle", "x:700")
	var p := _dummy_part()
	After.start(p)
	var enc: Dictionary = room().enc.duplicate(true)
	enc["waves"] = [{"id": "zz1", "at": 0, "enemies": [["dogs_brawler", 900, 290]]}, {"id": "zz2", "at": 0, "after": true, "enemies": [["dogs_brawler", 940, 290]]}]
	enc["boss"] = {"id": "nobody", "enemies": [["duke", 900, 290]], "at": 0}
	room().enc = enc
	await put(960.0, 290.0)
	await frames(90)
	check(not room().active_waves.has("zz1") and not room().waves_done.has("zz1") and not room().boss_active, "patrol: the story's own fights wait")
	check(room().active_waves.has("zz2") or room().waves_done.has("zz2") or not room().wave_queue.is_empty() or not enemies().is_empty(), "patrol: those of the evenings begin")
	enc["waves"] = []
	enc.erase("boss")
	for e in enemies():
		room().remove_actor(e)
	After.over(p)
	_no_dummy(p)

func _overlay() -> void:
	var t := {"props": [{"id": "bench", "x": 10}, {"type": "crate", "x": 20}], "waves": [{"id": "a", "n": 1}]}
	Content.lay_over(t, {"props~": {"bench": {"x": 15, "hide_if": "sx_day"}, "1": {"x": 25}}, "waves~": {"a": {"n": 2}}, "props+": [{"id": "new"}]})
	check(t.props[0].x == 15 and t.props[0].hide_if == "sx_day" and t.props[1].x == 25 and t.waves[0].n == 2 and t.props.size() == 3, "overlay: one entry of a list can be changed (%s)" % [t])
	check(not t.has("props~"), "overlay: and leaves no name behind")
	check(Content.load_errors.is_empty(), "overlay: the files of the evenings fit (%s)" % [Content.load_errors])

## The first part that has a function gets the call: two with the same name would swallow each other.
func _names() -> void:
	var mine := AfterPart.new()
	var common := mine.get_method_list().map(func(m): return str(m.name))
	mine.free()
	var seen := {}
	var twice: Array = []
	for host in [Act4, After]:
		for n in host.parts:
			for m in host.parts[n].get_script().get_script_method_list():
				var f := str(m.name)
				if f in common or f.begins_with("_") or f.begins_with("talk_") or f.begins_with("retry_") or f.begins_with("@"):
					continue
				if f.begins_with("errand_") or f.begins_with("use_") or f.begins_with("clear_") or f.begins_with("intro_") or f.begins_with("beaten_") or f.begins_with("ah_") or f.begins_with("a4_") or f.begins_with("count_"):
					if seen.has(f) and not f in ["use_booth", "use_harold"]:        # (the Tuesday job hands that one on to the date, a night call hands Harold back to his job)
						twice.append("%s in %s and %s" % [f, seen[f], n])
					seen[f] = n
	check(twice.is_empty() and seen.size() > 60, "names: no two pieces answer the same call (%s, %d names)" % [twice, seen.size()])

## The brass key: a dozen lamps by hand. It takes no job away and pays no tickets before the job is done.
func _key() -> void:
	await evening("int_diner", "west")
	var lamps = After.lamps
	GameState.set_flag("lamp_list")
	lamps.look()
	tidy("key")
	var b_star: Dictionary = lamps.lamp("bt_2b")
	check(not lamps.fits(b_star) and lamps.turns_left() == 0, "key: nobody has one yet")
	lamps.give_key()
	lamps.give_key()
	check(lamps.turns_left() == 12, "key: a dozen turns, however often it is given (%d)" % lamps.turns_left())
	check(lamps.fits(b_star) and not lamps.fits(lamps.lamp("bt_2a")) and not lamps.fits(lamps.lamp("ah_letter_3")) and not lamps.fits(lamps.lamp("nc_ironworks_3")) \
		and not lamps.fits(lamps.lamp("sx_day")), "key: it fits a second star, not a won evening, a letter, a hat or Opening Day")
	var had := Pay.have()
	var n: int = lamps.count()
	check(lamps.turn("bt_2b") and lamps.burns("bt_2b") and lamps.count() == n + 1 and lamps.turns_left() == 11 and Pay.have() == had, "key: the lamp burns, one turn less, no tickets")
	check(not lamps.turn("bt_2b") and not GameState.check("bt_2b") and GameState.check("lamp:bt_2b"), "key: once is enough, and the star itself is still to be had")
	GameState.from_dict(JSON.parse_string(JSON.stringify(GameState.to_dict())))
	check(lamps.turns_left() == 11 and lamps.by_hand().has("bt_2b"), "key: it lies in the save")
	GameState.set_flag("bt_2b")
	lamps.look()
	check(Pay.have() == had + 3 and lamps.count() == n + 1 and lamps.by_hand().is_empty(), "key: done after all, the three tickets come and nothing burns twice (%d)" % (Pay.have() - had))
	lamps.look()
	check(Pay.have() == had + 3, "key: they come once")
	lamps.open_map("big_top")
	await frames(20)
	var m = w.top_menu()
	m.choose("big_top")
	check(m.current().id == "bt_1a" and not m.key.visible, "key: the evening itself wants to be won (%s)" % m.current().get("id", ""))
	m.hurry()
	m._lamp_pressed(0)
	check(m.key.visible, "key: the drawer offers it for the second star (%s)" % m.current().get("id", ""))
	var dark: String = m.current().id
	m._turn_key()
	check(not lamps.burns(dark), "key: the first touch only asks")
	m._turn_key()
	check(lamps.burns(dark) and m.current().id == dark and not m.key.visible, "key: the second one turns it, and the lamp stays chosen")
	m.close()
	await frames(10)
	# a save of 1.9.0-rc1: Dot has handed him the key, and it has not one turn. A key that has been used up stays used up.
	for row in [[{"left": 0, "turned": {}}, {"m50": 1}, 12], [{"left": 0, "turned": {}, "given": 1}, {"m50": 1}, 0], [{"left": 5, "turned": {}}, {"m50": 1}, 5], [{"left": 0, "turned": {}}, {}, 0]]:
		var d = JSON.parse_string(JSON.stringify(GameState.to_dict()))
		d.after["brass"] = row[0]
		d.after["story"] = row[1]
		for i in 2:
			GameState.from_dict(JSON.parse_string(JSON.stringify(d)))
			d = GameState.to_dict()
		check(lamps.turns_left() == row[2], "key: %s, %s: %d turns (%d)" % [row[0], row[1], row[2], lamps.turns_left()])

## At the last level the bar goes on: stripes and tickets, and the sheet of a job counts them.
func _stripes() -> void:
	await evening("oq_kettle", "x:700")
	GameState.level = GameState.MAX_LEVEL
	GameState.points = 0
	GameState.xp = GameState.xp_needed(GameState.MAX_LEVEL) - 100
	GameState.after.erase("stripes")
	var hp := GameState.max_hp()
	var had := Pay.have()
	var from := [GameState.level, GameState.xp, GameState.stripes()]
	GameState.add_xp(250)
	check(GameState.stripes() == 1 and GameState.xp == 150 and Pay.have() == had + 10 and GameState.max_hp() == hp, "stripes: a full bar is one stripe and ten tickets")
	check(Pay.grown(from) == 250, "stripes: what he has gained is counted across the full bar (%d)" % Pay.grown(from))
	check(w.hud.levelup.visible, "stripes: the card says so")
	var r := ResultSheet.new()
	r.data = {"from": from, "xp": [250, 0]}
	check(r._place(0)[2] == 0 and r._place(250)[2] == 1 and absf(r._place(250)[1] - 150.0 / GameState.xp_needed(30)) < 0.001, "stripes: the sheet's bar runs over too")
	r.free()
	check(Pay.xp(2.0) == int(GameState.xp_needed(30) * 0.05 * 2.0 * GameState.ng_mult("reward")), "stripes: jobs pay their share of the bar at the last level as well")
	var keep = JSON.parse_string(JSON.stringify(GameState.to_dict()))
	GameState.after.stripes = 0
	GameState.from_dict(keep)
	check(GameState.stripes() == 1, "stripes: they lie in the save")

func _bells() -> void:
	await evening("oq_kettle", "x:700")
	var j: JobHud = w.hud.job
	j.bells([["UNDER 1:10", 1], ["NO SPILL", 1]])
	check(j.busy() and j.below() > 60.0 and j._bell_words > 3.0, "bells: two of them hang there with their words")
	await frames(260)
	check(j._bell_words == 0.0, "bells: the words go after four seconds (%.1f)" % j._bell_words)
	var over := range(0, 80).filter(func(n): return JobHud.going(n / 20.0).x > 0.0 and JobHud.going(n / 20.0).y < 1.0)
	check(over.is_empty() and JobHud.going(3.0) == Vector2.ONE and JobHud.going(0.0) == Vector2.ZERO, "bells: they only move together once the words have faded (%s)" % [over])
	j.bells([["UNDER 1:10", 1], ["NO SPILL", 0]])
	check(j._bell_hit[1] == 1.0 and j._bell_words > 1.0, "bells: one that is lost moves and says once more which it was")
	j.clear()
	check(not j.busy() and j.bell_rows.is_empty(), "bells: gone with the rest")

## What is written down for good about Line 4 answers conditions, a room says how its sound is played, a shy lamp keeps its name to itself.
func _tones() -> void:
	await evening("oq_kettle", "x:700")
	check(Audio._ambient.pitch_scale == 1.0, "tones: a street sounds as it always did")
	var book: Dictionary = GameState.after.get_or_add("line_ever", {})
	check(not GameState.check("line:services>=1"), "tones: no service yet")
	book.services = 3
	book.lost = ["lost_runner", "lost_mime"]
	check(GameState.check("line:services>=3") and not GameState.check("line:services>=4"), "tones: a number counts")
	check(GameState.check("line:lost>=2") and not GameState.check("line:lost>=3"), "tones: a list counts by its length")
	check(GameState.check("line:services>=9 | line:lost>=1"), "tones: such conditions can be joined")
	await w.change_room("sx_bore", "x:900")
	check(is_equal_approx(Audio._ambient.pitch_scale, 0.6) and is_equal_approx(Audio._ambient.volume_db, -14.0), "tones: the wind of the bore is deep (%s, %s)" % [Audio._ambient.pitch_scale, Audio._ambient.volume_db])
	Audio.hush_ambient(true, 0.0)
	Audio.hush_ambient(false, 0.0)
	check(is_equal_approx(Audio._ambient.volume_db, -14.0), "tones: and comes back as loud as it was")
	await w.change_room("oq_kettle", "x:700")
	check(Audio._ambient.pitch_scale == 1.0, "tones: the street is itself again")
	GameState.set_flag("sx_lift")
	After.lamps.open_map("line_4")
	await frames(20)
	var m = w.top_menu()
	m.hurry()
	var found := false
	for i in m.groups.size():
		for k in m.groups[i].size():
			if m.groups[i][k].id == "sx_kettle_open":
				m.turned[i] = k
				m._choose_lamp(i)
				found = true
	check(found and "?" in m.words.text and not "Kettle" in m.words.text, "tones: the wrapped station says no name (%s)" % m.words.text)
	m.close()
	await frames(10)

## Painted things that obey: a crowd that sits, claps or jumps up once, a layer that comes in by shares.
func _strips() -> void:
	await evening("bw_midway", "x:600")
	var vis: RoomVisuals = room().vis
	check(not vis.life.reels.is_empty() and not vis.life.play("nobody", "sit"), "strips: nobody of that name here")
	var R: Dictionary = vis.life.reels[0]
	R.merge({"name": "crowd", "acts": {"sit": [0, 1, 4.0], "up": [0, 2, 20.0]}}, true)
	check(vis.life.play("crowd", "sit") and R.act == "sit" and R.order == [0], "strips: it sits")
	vis.life.play("crowd", "up", "sit")
	check(R.act == "up" and R.order.size() == 2, "strips: it jumps up")
	await frames(20)
	check(R.act == "sit" and R.then == "", "strips: once, and sits down again")
	var L: Dictionary = vis.layers.filter(func(l): return l.name != "base" and l.node.visible)[0]
	vis.mix([L.name], 0.5, 0.1)
	await frames(12)
	check(is_equal_approx(L.node.modulate.a, 0.5), "strips: half of the layer (%s)" % L.name)
	vis.mix([L.name], 0.0, 0.1)
	await frames(12)
	check(not L.node.visible, "strips: at nothing it is not drawn")
	vis.mix([L.name], 1.0, 0.1)
	await frames(2)
	check(L.node.visible and L.node.modulate.a < 0.9, "strips: it comes in from nothing")
	await frames(12)
	check(is_equal_approx(L.node.modulate.a, 1.0), "strips: and is all there")

## Somebody else who wants to begin while a job runs changes nothing about it: the sheet still counts from where that one began.
func _asks() -> void:
	await evening("oq_kettle", "x:700")
	check(After.start(After.parts.calls), "asks: a call runs")
	var from: Array = After.began.duplicate()
	GameState.add_xp(50)
	check(not After.start(After.parts.bigtop) and After.job == After.parts.calls and After.began == from, "asks: the tent has to wait, and the call keeps its beginning (%s, %s)" % [from, After.began])
	After.over(After.parts.calls)
	tidy("asks")

## The parts are made while the title stands, behind the curtain, or when somebody asks for them first.
func _made() -> void:
	await evening("oq_kettle", "x:700")
	check(After.parts.size() == After.PARTS.size() and Act4.parts.size() == Act4.PARTS.size(), "made: after the ending all of them are there (%d, %d)" % [After.parts.size(), Act4.parts.size()])
	check(After._waiting.is_empty() and not After.warm_up() and not Act4.warm_up(), "made: nothing is left to do")
	check(After.parts.keys() == After.PARTS and Act4.parts.keys() == Act4.PARTS, "made: in their order")
	check(Story.prop_uses.has("hatch") and Story.prop_uses.has("sx_mailcar") and Story.prop_uses.size() > 40, "made: the things of the rooms know whom to call (%d)" % Story.prop_uses.size())
	var keep := GameState.to_dict()
	var uses := Story.prop_uses.duplicate()
	var errands := Story.errand_calls.duplicate()
	var host: PartsHost = load("res://scripts/act4/act4.gd").new()      # a second one, from its first moment on
	add_child(host)
	check(host._made.is_empty() and host._waiting.size() == Act4.PARTS.size(), "made: nobody is there before somebody asks")
	GameState.reset_new_game()
	check(host.parts.keys() == ["west"] and host.wants("retry_oq_kettle") and not host.wants("talk_tuck"), "made: a new game asks for one of them (%s)" % [host.parts.keys()])
	check(host.warm_up() and host.parts.size() == 2, "made: one more behind every curtain (%d)" % host.parts.size())
	GameState.stage = "dockgate"
	check(host.parts.keys() == Act4.PARTS and not host.warm_up(), "made: when the story needs them all are there (%d)" % host.parts.size())
	check(Story.prop_uses.harold.get_object() == After.parts.odds and Story.prop_uses.booth.get_object().get_parent() == host,
		"made: Harold's machine belongs to the evenings, however late the parts of Act IV are made")
	host.free()
	Story.prop_uses = uses
	Story.errand_calls = errands
	GameState.from_dict(JSON.parse_string(JSON.stringify(keep)))
	var title: Control = load("res://scenes/title.tscn").instantiate()
	add_child(title)
	var saved: bool = range(1, SaveService.SLOTS + 1).any(func(i): return title._far(SaveService.slot_info(i)))
	check((title._rest <= 50) == saved and title._far({"stage": "a4_date"}) and title._far({"stage": "intro", "ng_cycle": 1}) and not title._far({"stage": "market"}) and not title._far({}), "made: the title only begins with it for a game that needs it")
	title._rest = 3
	for i in 30:
		await get_tree().process_frame
	check(title._rest > 1000000, "made: and stops when all are there")
	title.queue_free()
	await get_tree().process_frame
	get_tree().root.theme = UIKit.build_theme()

## A new game does not wait for the later acts (PartsHost.needed): nothing of theirs may lie open while they are still missing.
func _early() -> void:
	await evening("oq_kettle", "x:700")      # (without a world all of them are there at once)
	var keep := GameState.to_dict()
	var flags: Array = ["intro_done", "tess_met", "met_mara", "mara_arrived", "met_price", "met_jett", "dog_found", "found_eli", "dot_meal_done", "act1_done",
		"act2_started", "tess_list_done", "arcade_backroom", "cup_entry", "ladder_offered", "ladder_champion", "weights_returned", "mural_seen"]
	for host in [[Act4, "dockgate"], [After, "neon"]]:
		var own := {}                       # everything a part answers to: name -> true
		for p in host[0].parts.values():
			for m in p.get_method_list():
				own[str(m.name)] = true
		var open: Array = []
		var looked := 0
		for s in Content.story.order.slice(0, GameState.stage_index(host[1])):
			GameState.reset_new_game()
			GameState.stage = s
			for with in [[], flags]:
				for f in with:
					GameState.set_flag(f)
				check(host[0].needed() == (1 if host[0] == Act4 else 0), "early: %s, nobody waits (%d)" % [s, host[0].needed()])
				for id in Content.rooms:
					if str(Content.room(id).get("district", "")) in ["boardwalk", "uptown", "sea_line"]:
						continue                 # nobody comes there before
					for pr in Content.room(id).get("props", []):
						var what: String = GameState.pick(pr.get("talk", ""), "")
						looked += 1
						if own.has("use_" + what) and GameState.check(str(pr.get("requires", ""))):
							open.append([s, id, what])
					for ev in Content.encounters.get(id, {}).get("events", []):
						looked += 1
						if own.has(str(ev.id)) and GameState.check(str(ev.get("requires", ""))) and not (ev.has("hide_if") and GameState.check(str(ev.hide_if))):
							open.append([s, id, ev.id])
		check(open.is_empty() and looked > 1000, "early: nothing lies open (%d looked at, %s)" % [looked, open.slice(0, 6)])
	GameState.from_dict(JSON.parse_string(JSON.stringify(keep)))
	for s in ["neon", "underline", "a4_west"]:
		GameState.stage = s
		check(After.needed() == After.PARTS.size(), "early: %s, all of them" % s)
	GameState.stage = "intro"
	GameState.ng_cycle = 1
	check(After.needed() == After.PARTS.size() and Act4.needed() == Act4.PARTS.size(), "early: a second telling, all of them")
	GameState.from_dict(JSON.parse_string(JSON.stringify(keep)))

## What is loaded behind the curtain with a job: the lists name real things, no script plays a sound its list does not know
## (else: python3 tools/content/after_ahead.py), and what a job held is let go of with it.
func _shelves() -> void:
	var lists: Dictionary = SpriteLib._read_json(Ahead.FILE)
	var wrong: Array = []
	var seen: Dictionary = {}
	var shelf := [SpriteLib._tex.duplicate(), SpriteLib._chars.duplicate()]
	for of in lists:
		if lists[of] is Array:
			for e in lists[of]:
				seen[e] = true
	for e in seen.keys() + Ahead.FIGHT:
		var id: String = e.get_slice(":", 1)
		var there := true
		match e.get_slice(":", 0):
			"sfx": there = ResourceLoader.exists("res://assets/audio/sfx/%s.ogg" % id)
			"foe": there = not Ahead.foe(id).is_empty()
			_:
				var made := SpriteLib.stand_ins.size()
				there = Ahead.one(e) != null and SpriteLib.stand_ins.size() == made      # (a colored block is not a picture)
		if not there:
			wrong.append(e)
	SpriteLib._tex = shelf[0]                 # a street of the old city never sees all of this together
	SpriteLib._chars = shelf[1]
	check(seen.size() > 150 and wrong.is_empty(), "ahead: every name in the lists is a thing of the game %s" % [wrong])
	var play := RegEx.create_from_string("Audio\\.play\\(\"(\\w+)\"")
	for of in lists:
		var path := "res://scripts/after/%s.gd" % of
		if lists[of] is Array and FileAccess.file_exists(path):
			for m in play.search_all(FileAccess.get_file_as_string(path)):
				var e := "sfx:" + m.get_string(1)
				if not e in lists[of] and not e in Ahead.FIGHT:
					wrong.append("%s %s" % [of, e])
	check(wrong.is_empty(), "ahead: every sound of a script is in its list %s" % [wrong])
	await evening("oq_kettle", "x:700")
	check(After.start(After.parts.calls), "ahead: a call runs")
	Ahead.turn_to(["foe:rats_weapon", "thing:trunk_a"])
	check(Ahead._held.has("who:rats_weapon") and Ahead._held.has("thing:trunk_a"), "ahead: a job holds its figures and things (%s)" % [Ahead._held.keys()])
	After.over(After.parts.calls)
	check(Ahead._held.is_empty(), "ahead: and lets go of them when it is over")
	tidy("shelves")
