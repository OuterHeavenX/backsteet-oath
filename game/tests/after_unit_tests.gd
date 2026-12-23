extends "res://tests/after_base.gd"
## What the evenings after the story lean on in the engine: tricks and blows that are told, hats that fly, offers of ACTION, foes who go
## home, the dark, throws that come back, a load that must not break, moving ground, guests with numbers of their own, talk that takes
## turns, conditions, the cards of the pause menu.

const PARTS := ["tricks", "hats", "offers", "hearts", "dark", "gate", "returns", "gentle", "deck", "guests", "words", "pause"]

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
	seen.clear()
	e.hp = 1
	e.position = nico().position + Vector2(26, 0)
	e.vel = Vector2.ZERO
	await frames(40)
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
