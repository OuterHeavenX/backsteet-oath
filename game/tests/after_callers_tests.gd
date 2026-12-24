extends "res://tests/after_base.gd"
## The two who call (scripts/after/callers.gd): the drummer from the first card without words to the breakfast table, and the stationmaster
## from the telephone in the winding house to Ticket No. 1. Every scene: due when it is due and never otherwise, played to its end, skipped
## at every box, loaded in its middle; afterwards the room is as it was, and nothing comes twice.

const PARTS := ["due", "drum1", "drum2", "drum3", "drum3_slow", "drum4", "drum5", "drum6", "drum6_skip", "drum7_0", "drum7_1", "drum7_2", "drum7_skip", "kid", "home_0", "home_1", "home_2", "drum8", "line3",
	"rings", "evening3", "evening6", "evening7", "phone", "phone_skip", "salt", "canal", "kettle", "hatch", "hatch_skip", "hatch_left", "left_early", "hatch_later", "arthur", "arthur_skip", "plaque", "ticket",
	"line_kettle", "line_sea", "line_lost", "save_a", "save_b", "save_c", "visits",
	"boxes_drum3", "boxes_drum6", "boxes_drum7", "boxes_home", "boxes_arthur", "boxes_after", "save_hatch", "save_canal", "save_arthur", "save_ticket"]

var skip_at := -1                # SKIP at this box of every conversation; -1 = let them talk
var said: Array = []             # every line that came up: "who: text"
var took := 0

func S() -> Node:
	return After.parts.story

func C() -> Node:
	return After.parts.callers

func B() -> Dictionary:
	return S().book()

## A finished game in this room with that book of the story; the evenings and calls are over.
func at(id: String, book: Dictionary, opts: Dictionary = {}) -> void:
	var o := opts.duplicate()
	var after: Dictionary = opts.get("after", {}).duplicate(true)
	after["story"] = book
	o["after"] = after
	await evening("int_canteen", "x:300", o)
	for f in ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met"] + opts.get("flags", []):
		GameState.set_flag(str(f).trim_prefix("-"), not str(f).begins_with("-"))
	for k in after:
		GameState.after[k] = after[k]
	said.clear()
	for r in Content.rooms:
		if not r in BELOW:
			GameState.visited[r] = true
	w.dialogue.line_shown.connect(func(_n):
		said.append("%s: %s" % [w.dialogue.speaker, w.dialogue.full_text])
		if skip_at >= 0 and w.dialogue.idx >= skip_at:
			w.dialogue.skip_btn.pressed.emit.call_deferred())
	await w.change_room(id, str(opts.get("spawn", "south")))

## Off the air for good, so that nothing else is due in the shop.
const QUIET := {"list": 1, "card": 1, "off": 10, "m25": 1, "m50": 1, "m75": 1}
func book_(d: Dictionary) -> Dictionary:
	var b := QUIET.duplicate()
	b.merge(d, true)
	return b

func shot(n: String) -> void:
	if OS.get_environment("SNAP") == "":
		return
	auto_dialogue = false
	await frames(75)
	w.dialogue.shown = w.dialogue.full_text.length()
	await frames(2)
	await snap(n)
	auto_dialogue = true

func offered(id: String) -> bool:
	return room() != null and room().offers.any(func(o): return o.id == id)

func heard(part: String) -> bool:
	return said.any(func(l): return part in l)

func put_board_away() -> void:
	await frames(40)
	if w.top_menu() is CardBoard:
		w.close_all_menus()
		await frames(5)

## One scene, called as the game calls it.
func scene(id: String) -> void:
	took = Engine.get_physics_frames()
	After.on_event(room(), id)
	await frames(3)

func ended(what: String, secs: float = 70.0) -> void:
	var calm := [0]
	var ok := await until(func():
		calm[0] = calm[0] + 1 if not Story.busy and not room().cutscene and not w.dialogue.active and not w.transitioning else 0
		return calm[0] > 12, int(secs * 60))
	check(ok, what + ": it comes to an end")
	if not ok:
		print("NOTE   stuck: busy %s, cutscene %s, box %s, black %s, paused %s, menu %s, nico %s, said %s" % [Story.busy, room().cutscene, w.dialogue.active, w.transitioning, get_tree().paused, w.top_menu(),
			nico().position, said.slice(-2)])
	took = (Engine.get_physics_frames() - took) / 60
	await frames(8)
	await _clean(what)

func _clean(what: String) -> void:
	check(await until(func(): return SceneFlow._rect.color.a < 0.05, 60), what + ": it is light")
	var p := nico()
	check(room().cam_focus < 0.0, what + ": the camera is free")
	check(p.control_enabled and p.scripted_anim == "" and p.visible and p.calm.is_empty() and p.z < 0.5, what + ": he has himself back")
	check(S()._bits.is_empty() and C()._drum == null, what + ": nothing of it is left, nobody drums")
	check(not offered("hand") and not offered("cry"), what + ": no word is left on the button")
	check(w.hud.timer_label.text == "" or not w.hud.timer_label.is_visible_in_tree(), what + ": no clock runs")

func _due() -> void:
	await at("int_canteen", book_({}), {"lamps": 20})
	var s := S()
	var counts := func(calls: int, evenings: int):
		GameState.after["calls"] = {"won": calls}
		GameState.after["bigtop"] = {"done": range(1, evenings + 1)}
	for row in [[{}, 2, 0, ""], [{}, 3, 0, "ah_drum1"], [{"drum": 1}, 7, 0, ""], [{"drum": 1}, 8, 0, "ah_drum2"], [{"drum": 2}, 30, 0, ""], [{"drum": 4, "since4": 2}, 30, 0, ""],
			[{"drum": 4, "since4": 3}, 30, 0, "ah_drum5"], [{"drum": 8, "since8": 9}, 30, 0, ""], [{"drum": 8, "since8": 10}, 30, 0, "ah_line3"]]:
		GameState.after["story"] = book_(row[0])
		counts.call(row[1], row[2])
		check(s.line3() == row[3], "due: line three with %s after %d calls: '%s' (%s)" % [row[0], row[1], row[3], s.line3()])
	for row in [[{"drum": 3}, "int_records", "ah_drum4"], [{"drum": 7}, "int_records", "ah_home"], [{"drum": 7, "home": 3}, "int_records", ""], [{"drum": 7, "home": 4}, "int_records", "ah_drum8"],
			[{"drum": 8, "home": 6}, "int_records", ""], [{"arthur": 2}, "bw_steps", "ah_plaque"], [{"arthur": 2, "plaque": 1}, "bw_steps", ""], [{"card": 0}, "ul_vault", ""],
			[{}, "ul_vault", "ah_phone"], [{"phone": 1}, "ul_vault", ""], [{"phone": 1, "opened": 1}, "ul_vault", "ah_phone_after"]]:
		var b := book_(row[0])
		if int(b.card) == 0:
			b.erase("card")
		GameState.after["story"] = b
		check(s.due(row[1]) == row[2], "due: %s in %s: '%s' (%s)" % [row[0], row[1], row[2], s.due(row[1])])
	var all: Array = Content.after.lamps.lamps
	for i in all.size():
		GameState.after.lamps[all[i].id] = i + 1
	counts.call(0, 0)
	for row in [[0, "ah_drum1"], [1, "ah_drum2"], [4, "ah_drum5"]]:
		GameState.after["story"] = book_({"drum": row[0]})
		check(s.line3() == row[1], "due: a hundred lamps burn, and %s waits for nothing" % row[1])
	GameState.after["story"] = book_({"drum": 7, "home": 1, "roof": 1})
	check(s.due("int_records") == "ah_drum8", "due: a hundred lamps, and he knocks")

# ---------------------------------------------------------------- the drummer
## Each conversation is skipped at each of its boxes; `from` runs with everybody talking first.
func _shop(id: String, before: Dictionary, boxes: int, key: String, value: int, shots: Array = [], opts: Dictionary = {}) -> void:
	for skip in [-1] + range(boxes):
		skip_at = skip
		await at("int_records", book_(before), opts)
		if not Story.busy:
			await scene(id)
		var what := "%s, SKIP %d" % [id, skip]
		check(int(B().get(key, 0)) == value, what + ": written down before the first word")
		if skip < 0:
			for x in shots:
				await until(func(): return heard(x[0]), 3000)
				await shot(x[1])
		await ended(what)
		check(room().room_id == "int_records" and npc("tess") != null and npc("tess").talkable and npc("tess").scripted_anim == "", what + ": she is at her place")
		check(int(B().get(key, 0)) == value and S().due("int_records") != id and S().line3() != id, what + ": it does not come twice")
		if skip < 0:
			print("NOTE   %s: %d s" % [id, took])
	skip_at = -1

func _drum1() -> void: await _shop("ah_drum1", {}, 6, "drum", 1, [["Nobody speaks", "drum1"]], {"after": {"calls": {"won": 3}}})
func _drum2() -> void: await _shop("ah_drum2", {"drum": 1}, 6, "drum", 2, [["stops one beat", "drum2"]])
func _drum4() -> void: await _shop("ah_drum4", {"drum": 3}, 5, "drum", 4)
func _drum5() -> void: await _shop("ah_drum5", {"drum": 4}, 8, "drum", 5, [["All I've got", "drum5"]])
func _drum8() -> void: await _shop("ah_drum8", {"drum": 7, "home": 4}, 8, "drum", 8, [["on the beat", "drum8_door"], ["filed by", "drum8_shelf"]])
func _line3() -> void: await _shop("ah_line3", {"drum": 8, "home": 4, "since8": 10}, 0, "since8", 0)

func _home_0() -> void: await _home(0)
func _home_1() -> void: await _home(1)
func _home_2() -> void: await _home(2)
func _home(n: int) -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await at("int_records", book_({"drum": 7, "stand": n}))
		var what := "home %d, SKIP %d" % [n, skip]
		await until(func(): return Story.busy, 200)
		check(int(B().get("home", 0)) == 1, what + ": his first visit")
		await ended(what)
		check(heard(["How's the hand", "stood in front", "didn't say a word"][n]), what + ": what he has done comes up")
		for i in 3:
			await w.change_room("oq_kettle", "south")
			await w.change_room("int_records", "south")
		await frames(30)
		if Story.busy:
			await ended(what + ", the knock")
		check(int(B().home) == 4 and (S().due("int_records") == "ah_drum8" or int(B().drum) == 8), what + ": and three visits later there is a knock (%s)" % B())
	skip_at = -1

## The tent on an evening off: nobody in the ring but him.
func tent(book: Dictionary, flags: Array = []) -> void:
	await at("bw_bigtop", book_(book), {"flags": flags, "spawn": "x:700"})
	await frames(20)
	w.close_all_menus()

func _drum3() -> void:
	for skip in [-1, 0, 3, 8]:
		skip_at = skip
		await tent({"drum": 2})
		await scene("ah_drum3")
		var what := "drum3, SKIP %d" % skip
		check(int(B().drum) == 3, what + ": he has been told that he will be told")
		if skip < 0:
			await until(func(): return heard("What drums"), 1500)
			await shot("drum3_stool")
		check(await until(func(): return w.hud.timer_label.text != "", 4000), what + ": the clock runs")
		check(nico().control_enabled and not room().cutscene, what + ": he has the stick")
		steer(Vector2(1, 0))
		await until(func(): return nico().position.x > 700.0, 600)
		if skip < 0:
			await snap("drum3_clock")
		await until(func(): return int(B().drum) == 4, 900)
		steer(Vector2.ZERO)
		check(int(B().get("told_drum", 99)) <= 12, what + ": he walked (%s s)" % B().get("told_drum"))
		if skip < 0:
			await until(func(): return is_instance_valid(npc("tess")) and nico().scripted_anim == "sit" and npc("tess").scripted_anim == "broom" and npc("tess").position.x < 760.0 and npc("tess").position.y > 246.0, 2400)
			await snap("drum3_sweep")
			await until(func(): return not is_instance_valid(npc("tess")) or npc("tess").scripted_anim == "broom_up", 1200)
			await frames(20)
			await snap("drum3_stool_up")
		await ended(what)
		check(npc("tess") == null, what + ": she sits at her desk again")
		print("NOTE   drum3, SKIP %d: %d s" % [skip, took])
	skip_at = -1

func _drum3_slow() -> void:
	await tent({"drum": 2})
	await scene("ah_drum3")
	await until(func(): return w.hud.timer_label.text != "", 4000)
	check(await until(func(): return int(B().drum) == 4, 3600), "slow: whoever says nothing is asked")
	check(int(B().told_drum) >= 45, "slow: and knows how long it took him (%s)" % B().told_drum)
	await ended("slow")
	check(heard("0:4") or heard("0:5"), "slow: he says it himself")
	check(heard("There isn't one"), "slow: and she has the other answer")

func _bench_way(skip: int, call: bool, what: String) -> void:
	skip_at = skip
	await tent({"drum": 5})
	await scene("ah_drum6")
	check(int(B().drum) == 6, what + ": written down first")
	check(await until(func(): return room().room_id == "bw_under" and not w.transitioning, 2400), what + ": under the pier")
	await until(func(): return offered("cry"), 300)
	var t := 0
	while valid_() and offered("cry") and t < 1500:
		if call:
			steer(Vector2(-1, 0))
			if t % 80 == 60:
				await tap("punch")
		await frames(2)
		t += 2
		if t == 200:
			await snap("drum6_chase" if call else "drum6_alone")
	if call:
		var f := npc("frank")
		if f != null:
			await until(func(): return not is_instance_valid(f) or room().cutscene, 900)
	steer(Vector2.ZERO)

func valid_() -> bool:
	return room() != null and is_instance_valid(room()) and not w.transitioning

func _drum6() -> void:
	for call in [true, false]:
		var what := "drum6, %s" % ("he runs after him" if call else "nobody presses anything")
		await _bench_way(-1, call, what)
		if call:
			check(await until(func(): return heard("off your face"), 2400), what + ": he has to be overtaken")
			await shot("drum6_face")
			check(await until(func(): return heard("foundry"), 3000), what + ": the bench")
			await shot("drum6_bench")
		check(await until(func(): return heard("a word with Eli"), 9000), what + ": and the same evening she knows it")
		await ended(what)
		check(room().room_id == "bw_bigtop", what + ": in the tent")
		print("NOTE   %s: %d s" % [what, took])

func _drum6_skip() -> void:
	for skip in [0, 4, 7]:
		await _bench_way(skip, true, "drum6, SKIP %d" % skip)
		await ended("drum6, SKIP %d" % skip, 90)
		check(room().room_id == "bw_bigtop" and int(B().drum) == 6, "drum6, SKIP %d: back in the tent" % skip)
	skip_at = -1

func _stand_at(n: int, skip: int) -> void:
	skip_at = skip
	var what := "drum7, stands %d, SKIP %d" % [n, skip]
	await tent({"drum": 6})
	await scene("ah_drum7")
	check(int(B().drum) == 7 and GameState.has_flag("ah_drum_on"), what + ": written down first")
	check(await until(func(): return room().get_children().any(func(c): return c.get_script() != null and c.get("k") is Array and c.has_method("at")), 1800), what + ": three pools of light")
	if n >= 0:
		var to: Vector2 = C().MID + C().POOLS[n][0]
		var t := 0
		while t < 420 and not room().cutscene:
			var d := to - nico().position
			steer(Vector2(signf(d.x) if absf(d.x) > 6 else 0.0, signf(d.y) if absf(d.y) > 4 else 0.0))
			await frames(2)
			t += 2
			if t == 160 and skip < 0:
				await snap("drum7_pools_%d" % n)
		steer(Vector2.ZERO)
	check(await until(func(): return room().cutscene, 1200), what + ": she has arrived")
	check(int(B().stand) == maxi(n, 0), what + ": the ground knows it (%s)" % B().stand)
	if skip < 0:
		await until(func(): return heard("Watch my face"), 1800)
		await shot("drum7_face_%d" % n)
		await until(func(): return heard("Till the lights"), 4000)
		if n == 0:
			check(await until(func(): return is_instance_valid(npc("frank")) and npc("frank").scripted_anim == "sit_down", 1800), what + ": he sits down on the stool")
			await frames(45)
			await snap("drum7_stool")
	await ended(what, 90)
	check(int(B().get("kid", 0)) == (1 if n == 2 else 0), what + ": a good kid, now or tomorrow")
	check(heard("I was wondering") == (n == 2 and skip < 0) or skip >= 0, what + ": said or not")
	check(npc("frank") == null and npc("eli") == null and npc("tess") == null, what + ": everybody has gone to his place")
	print("NOTE   %s: %d s" % [what, took])

func _drum7_0() -> void: await _stand_at(0, -1)
func _drum7_1() -> void: await _stand_at(1, -1)
func _drum7_2() -> void: await _stand_at(2, -1)
func _drum7_skip() -> void:
	await tent({"drum": 7, "stand": 2, "kid": 1, "home": 2}, ["ah_drum_on"])
	nico().position = Vector2(505, 236)
	await frames(6)
	await tap("interact", 3)
	check(await until(func(): return heard("where to stand"), 300), "drum7: afterwards he can be spoken to at his drums")
	await quiet_moment()
	await _stand_at(-1, 0)
	await _stand_at(2, 4)
	skip_at = -1

func _kid() -> void:
	for skip in [false, true]:
		await at("bw_bigtop", book_({"drum": 7, "stand": 1, "home": 2}), {"spawn": "x:700", "flags": ["ah_drum_on"]})
		var t: Node = After.parts.bigtop
		t.raise(3, 0, false)
		check(await until(func(): return int(B().get("kid", 0)) == 1, 3000), "kid: on the next evening, before the first bout")
		took = Engine.get_physics_frames()
		if not skip:
			await until(func(): return npc("tess") != null and npc("tess").position.x < 640.0, 1500)
			await snap("kid")
		check(await until(func(): return t.state == "bout", 2400), "kid: and then the evening goes on")
		took = (Engine.get_physics_frames() - took) / 60
		print("NOTE   kid: %d s" % took)
		check(nico().control_enabled and npc("tess") == null, "kid: she sits again, he fights")
		t.give_up()
		await frames(100)

## Nobody opens the board: the telephone rings, and ACTION answers it.
func _rings() -> void:
	await at("int_records", book_({}), {"after": {"calls": {"won": 3}}})
	check(await until(func(): return offered("line3"), 600), "rings: LINE 3")
	check(not Story.busy and After.job == null, "rings: and nobody has to")
	nico().position = C().PHONE + Vector2(6, 6)
	await frames(10)
	await tap("interact", 3)
	check(await until(func(): return int(B().get("drum", 0)) == 1, 300), "rings: he has answered")
	await ended("rings")
	await frames(120)
	check(not offered("line3"), "rings: and it is quiet")

## The real thing: an evening is won, and the scene comes before its sheet.
func _won(no: int, drum: int, evenings: int, id: String) -> void:
	await at("bw_bigtop", book_({"drum": drum}), {"spawn": "x:700"})
	GameState.after["bigtop"] = {"done": range(1, evenings + 1)}
	for n in evenings:
		GameState.after.bigtop.get_or_add("stars", {})[str(n + 1)] = [1, 0, 0]
	var t := await curtain_up(no, 2)
	await frames(60)
	GameState.after["lamps"] = {}
	for l in Content.after.lamps.lamps:
		GameState.after.lamps[l.id] = 1
	kill_all()
	for g in t.guests:
		if is_instance_valid(g.b):
			g.b.hp = 1
	check(await brawl("punch", func(): return int(B().get("drum", 0)) == drum + 1, 9000), "%s: comes after an evening" % id)

func _evening3() -> void:
	await _won(3, 2, 3, "ah_drum3")
	await until(func(): return w.hud.timer_label.text != "", 4000)
	steer(Vector2(1, 0))
	await until(func(): return int(B().drum) == 4, 1200)
	steer(Vector2.ZERO)
	check(await until(func(): return w.top_menu() is ResultSheet, 4000), "evening3: then the sheet")
	await press_sheet("stay")
	check(After.job == null, "evening3: over")
	await ended("evening3")

func _evening6() -> void:
	await _won(5, 5, 5, "ah_drum6")
	check(await until(func(): return heard("a word with Eli"), 12000), "evening6: under the pier, on the bench, and back")
	check(await until(func(): return w.top_menu() is ResultSheet, 2400) and room().room_id == "bw_bigtop", "evening6: then the sheet")
	await press_sheet("stay")
	await ended("evening6")

func _evening7() -> void:
	await _won(7, 6, 7, "ah_drum7")
	check(await until(func(): return w.top_menu() is ResultSheet, 7000), "evening7: then the sheet")
	await press_sheet("stay")
	await ended("evening7")

# ---------------------------------------------------------------- the line
func _phone() -> void:
	await at("ul_vault", book_({}), {"spawn": "x:500"})
	await until(func(): return offered("phone"), 600)
	await frames(200)
	await snap("phone_rings")
	check(int(B().get("phone", 0)) == 0 and not GameState.has_flag("sx_lift"), "phone: it rings, and nothing else")
	nico().position = C().VAULT_PHONE + Vector2(10, 10)
	await frames(6)
	took = Engine.get_physics_frames()
	await tap("interact", 3)
	check(await until(func(): return int(B().get("phone", 0)) == 1, 200), "phone: he picks it up")
	check(GameState.has_flag("sx_lift") and GameState.has_flag("sx_mail_wait"), "phone: the way is open")
	await until(func(): return heard("The stationmaster. Is"), 1500)
	await shot("phone_voice")
	await until(func(): return heard("greased"), 3000)
	await shot("phone_lantern")
	await until(func(): return not w.dialogue.active, 600)
	check(await until(func(): return npc("otis").scripted_anim == "lever", 600), "phone: he pulls the lever")
	await frames(50)
	await snap("phone_lever")
	await frames(150)
	await snap("phone_cage")
	await until(func(): return heard("other end"), 2000)
	await shot("phone_lift")
	await ended("phone")
	check(npc("otis") != null, "phone: Otis stays at his wheel")
	print("NOTE   phone: %d s" % took)
	check(S().due("ul_vault") == "", "phone: once")
	B()["opened"] = 1
	await w.change_room("ul_station", "south")
	await w.change_room("ul_vault", "x:380")
	await until(func(): return offered("phone"), 600)
	nico().position = C().VAULT_PHONE + Vector2(10, 10)
	await frames(6)
	await tap("interact", 3)
	await until(func(): return int(B().phone) == 2, 200)
	await ended("phone_after")
	check(heard("lost his hat") and S().due("ul_vault") == "", "phone: after the opening he reports, once")

func _phone_skip() -> void:
	for skip in range(5):
		skip_at = skip
		await at("ul_vault", book_({}), {"spawn": "x:380"})
		await until(func(): return offered("phone"), 600)
		nico().position = C().VAULT_PHONE + Vector2(10, 10)
		await frames(6)
		await tap(["punch", "kick"][skip % 2], 3)
		await until(func(): return int(B().get("phone", 0)) == 1, 200)
		await ended("phone, SKIP %d" % skip)
		check(GameState.has_flag("sx_lift") and npc("otis") != null, "phone, SKIP %d: the cage is up" % skip)
	skip_at = -1

func _salt() -> void:
	for skip in [-1] + range(9):
		skip_at = skip
		await at("sx_landing", book_({"phone": 1}), {"flags": ["sx_lift", "sx_mail_wait"], "spawn": "x:500"})
		if skip < 0:
			took = Engine.get_physics_frames()
			After.parts.line.begin("landing")
			await until(func(): return heard("Good evening"), 1800)
			await shot("salt_mouth")
			check(await ride_on("punch", at_doors, 3000), "salt: and then the first ride")
			check(heard("freight"), "salt: he is freight")
			After.parts.line.give_up()
			await press_sheet("stay")
			check(await until(func(): return After.job == null, 900), "salt: over")
		else:
			await scene("ah_salt")
			await ended("salt, SKIP %d" % skip)
			check(npc("inspector") == null, "salt, SKIP %d: he has gone" % skip)
		check(int(B().get("salt", 0)) >= 1, "salt: once")
	skip_at = -1
	await platform_at("sx_salt", "guardian", {"sec": 1})
	check(await until(func(): return int(B().salt) == 2, 900), "salt: the second hello is on Salt Street")
	await until(func(): return enemies().any(func(e): return e is Boss and not e.hold), 3000)
	After.parts.line.give_up()
	await frames(60)

## The mail car: only locked before the station is his, then a bag, once.
func _canal() -> void:
	for skip in [-1] + range(5):
		skip_at = skip
		await at("sx_landing", book_({"phone": 1, "salt": 2}), {"flags": ["sx_lift", "sx_mail_wait", "sx_salt_open", "sx_salt_seen", "sx_canal_seen", "sx_day_no"]})
		await w.change_room("sx_canal", "x:600")
		await frames(30)
		check(await press_at("sx_mailcar"), "canal: the car answers")
		await frames(20)
		check(int(B().get("canal", 0)) == 0, "canal: locked before the station is open")
		GameState.set_flag("sx_canal_open")
		await frames(40)
		check(is_instance_valid(C()._zone) and offered("mailcar"), "canal: and afterwards a gold ring lies before it, and it offers itself")
		took = Engine.get_physics_frames()
		var with: String = ["interact", "punch", "kick"][(skip + 1) % 3]
		check(await press_at("mailcar", with), "canal: he stands before it")
		check(await until(func(): return int(B().get("canal", 0)) == 1, 60), "canal: %s opens it" % with)
		check(not offered("mailcar"), "canal: once")
		if skip < 0:
			await until(func(): return heard("undeliverable"), 1500)
			await shot("canal")
			await until(func(): return not w.dialogue.active, 3000)
			await frames(70)
			await snap("canal_sack")
		await ended("canal, SKIP %d" % skip)
		check(GameState.has_key("mailbag") and S().letter("found", 1) and not GameState.has_flag("sx_mail_wait"), "canal, SKIP %d: the bag, and the first letter" % skip)
		check(npc("inspector") == null and not is_instance_valid(C()._zone) or C()._zone.is_queued_for_deletion(), "canal: the ring is gone")
	skip_at = -1

func _kettle() -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open"]})
		await platform_at("sx_kettle", "guardian", {"sec": 3})
		check(int(B().get("kettle", 0)) == 1, "kettle: before Miss Crisp says a word")
		if skip < 0:
			await until(func(): return heard("That's US"), 1500)
			await shot("kettle_name")
		check(await until(func(): return enemies().any(func(e): return e is Boss and not e.hold), 3600), "kettle, SKIP %d: then she" % skip)
		check(room().cam_focus < 0.0, "kettle: the camera is his again")
		After.parts.line.give_up()
		await frames(60)
	skip_at = -1

## The stairs of an open Kettle Street. `hands` = the player knocks and pushes himself.
func _up(what: String, hands: bool, shots: bool = false) -> void:
	await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_seen", "sx_kettle_open"]})
	await w.change_room("sx_kettle", "x:330")
	check(await until(func(): return offered("stairs"), 300), what + ": the stairs offer themselves")
	nico().position = C().STAIRS + Vector2(4, 6)
	await frames(5)
	took = Engine.get_physics_frames()
	await tap("punch" if hands else "interact", 3)
	check(await until(func(): return GameState.has_flag("sx_hatch"), 400), what + ": written down first")
	check(await until(func(): return room().room_id == "int_records" and not w.transitioning, 900), what + ": and the picture is the shop")
	await until(func(): return Story.busy, 60)
	var t := 0
	while t < 5400 and (Story.busy or room().cutscene or w.dialogue.active):
		if hands and offered("hand"):
			await tap("kick")
		await frames(4)
		t += 4
		if shots and t % 4 == 0 and heard("it's the FLOOR") and not has_meta("s1"):
			set_meta("s1", true)
			await shot("hatch_knock")
		if shots and heard("Who's me") and not has_meta("s2"):
			set_meta("s2", true)
			await shot("hatch_bat")
		if shots and heard("Can I help you") and not has_meta("s3"):
			set_meta("s3", true)
			await shot("hatch_open")
	await ended(what)
	check(nico().position.x > 470.0 and npc("tess") != null and npc("tess").mode == "behind_counter", what + ": he stands in front of the counter, she behind it")

func _hatch() -> void:
	await _up("hatch", true, true)
	print("NOTE   hatch, with hands: %d s" % took)
	await _up("hatch, without hands", false)
	print("NOTE   hatch, nobody presses: %d s" % took)
	check(await ask("hatch", 0), "hatch: he can knock")
	check(await until(func(): return room().room_id == "sx_kettle" and not w.transitioning, 900), "hatch: a door for ever, down")
	await frames(40)
	check(not offered("stairs"), "hatch: and the stairs need no scene any more")

func _hatch_skip() -> void:
	for skip in range(8):
		skip_at = skip
		await _up("hatch, SKIP %d" % skip, skip % 2 == 0)
	skip_at = -1

## He leaves for the title at the second knock: what the scene still does then has no shop to do it in. A call on a street that is gone ends
## an exported game; here it is an error in the log, and the scene never comes back.
func _hatch_left() -> void:
	await at("int_records", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open"]})
	var back := [false]
	(func():
		await C()._knocks(room())
		back[0] = true).call()
	for i in 2:
		check(await until(func(): return offered("hand"), 900), "hatch_left: knock %d" % (i + 1))
		await tap("punch")
		await until(func(): return not offered("hand"), 60)
	w.queue_free()
	for i in 60:
		await get_tree().physics_frame
	check(back[0], "hatch_left: the scene has ended by itself")

## The scene begins while the picture already fades to the title, and the street goes away under his first steps. (Without a debugger a call
## on it ends the game: then this suite prints no result at all.)
func _left_early() -> void:
	for row in [["ah_canal", "sx_canal", {}], ["ah_line3", "int_records", {"since8": 12, "drum": 8}], ["ah_off5", "int_records", {"off": 4}]]:
		await at(row[1], book_(row[2]), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open"]})
		After.on_event(room(), row[0])
		await frames(4)
		check(Story.busy, "left_early, %s: it has begun" % row[0])
		w.queue_free()
		for i in 60:
			await get_tree().physics_frame
		check(not is_instance_valid(w), "left_early, %s: and the game goes on" % row[0])

## The scene broke off (the game was closed before the stairs): the stairs wait, and nothing else is shut.
func _hatch_later() -> void:
	await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open"]})
	await w.change_room("sx_kettle", "x:330")
	await frames(60)
	SaveService.save_game()
	await close_and_load()
	await frames(60)
	await w.change_room("sx_kettle", "x:330")
	check(await until(func(): return offered("stairs"), 300), "later: the stairs still wait")
	GameState.set_flag("sx_sea_open")
	await at("int_records", book_({"phone": 1, "arthur": 2, "price": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_sea_open"]})
	C().first_tess(room(), npc("tess"))
	await frames(5)
	check(GameState.has_flag("sx_hatch"), "later: on that Saturday there is a way down, whatever was closed before")
	await ended("later")

func _arthur() -> void:
	await _sea(-1)
	await _after_sea(-1)

func _sea(skip: int) -> void:
	skip_at = skip
	await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_hatch"]})
	took = Engine.get_physics_frames()
	await platform_at("sx_sea", "guardian", {"sec": 4})
	check(int(B().get("arthur", 0)) == 1, "arthur, SKIP %d: he has met him" % skip)
	if skip < 0:
		await until(func(): return heard("on foot"), 1500)
		await shot("arthur_board")
	check(await until(func(): return After.parts.line.stop != null and After.parts.line.stop.mode == "615", 3600), "arthur, SKIP %d: then 5:45" % skip)
	print("NOTE   arthur before, SKIP %d: %d s" % [skip, (Engine.get_physics_frames() - took) / 60])
	After.parts.line.give_up()
	await frames(100)

func _after_sea(skip: int) -> void:
	skip_at = skip
	var what := "arthur after, SKIP %d" % skip
	await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1, "arthur": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_hatch", "sx_sea_open"]})
	await w.change_room("sx_sea", "x:560")
	await frames(10)
	took = Engine.get_physics_frames()
	check(await until(func(): return int(B().get("arthur", 0)) == 2, 400), what + ": he sits down")
	check(GameState.has_key("ticket_one"), what + ": the ticket is his before the first word")
	if skip < 0:
		await until(func(): return heard("Quiet"), 1500)
		await shot("arthur_sits")
		await until(func(): return heard("Give me the ticket"), 4500)
		await until(func(): return not w.dialogue.active, 300)
		await frames(110)
		await snap("arthur_ticket")
	check(await until(func(): return room().room_id == "bw_steps" and not w.transitioning, 3000), what + ": he takes him up his own stairs")
	if skip < 0:
		await frames(150)
		await snap("plaque_flowers")
		await until(func(): return heard("DEAD"), 1800)
		await shot("plaque_dead")
		await until(func(): return heard("in uniform"), 3000)
		await shot("plaque_lifted")
	await ended(what)
	check(int(B().get("plaque", 0)) == 1 and S().due("bw_steps") == "", what + ": his bench, once")
	print("NOTE   %s: %d s" % [what, took])

func _arthur_skip() -> void:
	for skip in [0, 1, 4]:
		await _sea(skip)
	for skip in [0, 2, 3, 7]:
		await _after_sea(skip)
	skip_at = -1

func _plaque() -> void:
	await at("bw_steps", book_({"arthur": 2, "plaque": 1}), {"spawn": "x:300"})
	await frames(60)
	check(not Story.busy, "plaque: not twice")
	for skip in [-1] + range(7):
		skip_at = skip
		await at("bw_steps", book_({"arthur": 2}), {"spawn": "x:300"})
		await until(func(): return Story.busy, 300)
		check(int(B().get("plaque", 0)) == 1, "plaque, SKIP %d: written down first" % skip)
		await ended("plaque, SKIP %d" % skip)
		check(npc("arthur") != null and npc("arthur").z < 0.5 and npc("birdie") != null, "plaque: both are on the ground")
		check(heard("STILL DOES") or skip >= 0, "plaque: STILL DOES")
	skip_at = -1

func _ticket() -> void:
	for skip in [-1] + range(7):
		skip_at = skip
		await at("int_diner", book_({"arthur": 2, "opened": 0}), {"spawn": "south", "flags": ["sx_sea_open"]})
		B().erase("opened")
		await quiet_moment()
		var price := npc("price")
		if price == null:
			price = room().spawn_npc("price", "price", Vector2(600, 258), {"mode": "idle"})
		took = Engine.get_physics_frames()
		check(await ask("price", 0), "price, SKIP %d: she can be spoken to" % skip)
		await frames(4)
		check(int(B().get("price", 0)) == 1, "price, SKIP %d: written down first" % skip)
		await ended("price, SKIP %d" % skip)
		if skip < 0:
			print("NOTE   price: %d s" % took)
		await w.change_room("int_records", "south")
		await quiet_moment()
		await put_board_away()
		took = Engine.get_physics_frames()
		check(await ask("tess", 0), "tess, SKIP %d: she can be spoken to" % skip)
		await frames(4)
		check(int(B().get("asked", 0)) == 1, "ask, SKIP %d: written down first" % skip)
		if skip < 0:
			await until(func(): return heard("open Saturdays"), 1500)
			await shot("ask_tess")
		await ended("ask, SKIP %d" % skip)
		if skip < 0:
			print("NOTE   ask: %d s" % took)
		check(GameState.has_flag("sx_hatch"), "ticket: ready for the day itself")
	skip_at = -1

## With a guardian who has just lost, through the line itself.
func _line(where: String, sec: int, book: Dictionary, flags: Array, done: Callable) -> void:
	await at("sx_landing", book_(book), {"flags": flags, "after": {"line_ever": {"services": 4}, "line": {}}, "level": 24})
	var l: Node = After.parts.line
	l.begin("sx_canal" if sec == 3 else "sx_kettle")
	check(await until(func(): return l.stop is LinePlatform or l.step == "record", 2400), "line: a service (%s)" % l.step)
	l.sec = sec
	took = Engine.get_physics_frames()
	await _through(l, where)
	check(await until(done, 9000), "line: %s ends as it should" % where)

func _through(l: Node, where: String) -> void:
	l._curtain(false)
	await ride_on("punch", func(): return GameState.has_flag(where + "_open") or l.stop is LinePlatform and l.stop.kind == "guardian" and room().room_id == where, 14000)
	if not GameState.has_flag(where + "_open"):
		await until(func(): return GameState.has_flag(where + "_open") or enemies().any(func(e): return e is Boss and not e.hold), 4000)
	for i in 40:
		if GameState.has_flag(where + "_open"):
			break
		await ride_on("punch", func(): return GameState.has_flag(where + "_open"), 600)

func _line_kettle() -> void:
	var quits := [""]
	await _line("sx_kettle", 3, {"phone": 1, "salt": 2, "canal": 1, "kettle": 1}, ["sx_lift", "sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open", "sx_kettle_seen"],
		func():
			if room() != null and room().room_id == "int_records" and offered("hand"):
				quits[0] += After.parts.line.quit_word()
			return w.top_menu() is ResultSheet)
	check(quits[0] == "", "line: nobody goes home in the middle of the knocking (%s)" % quits[0])
	check(room().room_id == "int_records" and GameState.has_flag("sx_hatch"), "line: Kettle Street ends in the shop, with its sheet (%s)" % room().room_id)
	await press_sheet("stay")
	await until(func(): return After.job == null and not w.transitioning, 600)
	check(room().room_id == "int_records" and After.job == null and nico().control_enabled, "line: and he is at home")

func _line_sea() -> void:
	await _line("sx_sea", 4, {"phone": 1, "salt": 2, "canal": 1, "kettle": 1, "hatch": 1, "arthur": 1}, ["sx_lift", "sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open", "sx_kettle_seen",
		"sx_kettle_open", "sx_hatch", "sx_sea_seen"], func(): return w.top_menu() is ResultSheet)
	check(room().room_id == "bw_steps" and int(B().arthur) == 2 and int(B().get("plaque", 0)) == 1, "line: Lamplight Pier ends at his bench (%s)" % room().room_id)
	await press_sheet("stay")
	await until(func(): return After.job == null and not w.transitioning, 600)
	check(room().room_id == "bw_steps" and nico().control_enabled and nico().scripted_anim == "", "line: and there he stays")

## A fight lost between two scenes: the seen ones do not come again, and the way down stays open.
func _line_lost() -> void:
	await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1}), {"flags": ["sx_lift", "sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open"], "after": {"line_ever": {"services": 4}, "line": {}}})
	var l: Node = After.parts.line
	for i in 2:
		said.clear()
		await platform_at("sx_kettle", "guardian", {"sec": 3})
		await until(func(): return enemies().any(func(e): return e is Boss and not e.hold), 3600)
		check(heard("That's US") == (i == 0), "lost %d: the name on the wall, once" % i)
		floor_him()
		await until(func(): return l.stop == null and After.job == null or w.top_menu() != null, 1500)
		god = true
		w.close_all_menus()
		get_tree().paused = false
		await until(func(): return After.job == null, 900)
		After.job = null
		await w.change_room("sx_landing", "x:500")
		await frames(30)
		check(GameState.has_flag("sx_lift") and After.why_not() == "", "lost %d: the way down is open" % i)

# ---------------------------------------------------------------- the middle of a scene
func _close(id: String, room_: String, book: Dictionary, flags: Array, line: String, key: String, value: int, again: String) -> void:
	await at(room_, book_(book), {"flags": flags, "spawn": "x:380"})
	await frames(30)
	w.close_all_menus()
	if not Story.busy:
		await scene(id)
	await until(func(): return room() != null and offered("phone") or heard(line), 1500)
	if offered("phone"):
		nico().position = C().VAULT_PHONE + Vector2(10, 10)
		await frames(6)
		await tap("interact", 3)
	check(await until(func(): return heard(line), 3000), "save, %s: in its middle" % id)
	await close_and_load()
	await frames(30)
	check(int(B().get(key, 0)) >= value, "save, %s: the book has it (%s)" % [id, B()])
	for i in 2:
		if again != "":
			await until(func(): return Story.busy, 200)
		await ended("save, %s, %d" % [id, i], 90)
		await w.change_room("oq_kettle", "south")
		await w.change_room("int_records" if room_ == "bw_bigtop" else room_, "x:300")
	check(S().due(room().room_id) != id and S().line3() != id, "save, %s: it does not come again" % id)

func _save_a() -> void:
	await _close("ah_drum2", "int_records", {"drum": 1}, [], "SCHEDULE", "drum", 2, "")
	await _close("ah_drum5", "int_records", {"drum": 4}, [], "I was four", "drum", 5, "")
	await _close("ah_drum8", "int_records", {"drum": 7, "home": 4}, [], "on the beat", "drum", 8, "")

func _save_b() -> void:
	await _close("ah_drum3", "bw_bigtop", {"drum": 2}, [], "left foot", "drum", 3, "ah_drum4")
	check(int(B().drum) == 4, "save: whoever left the tent without a word tells her in the shop")
	await _close("ah_drum7", "bw_bigtop", {"drum": 6}, [], "Watch my face", "drum", 7, "ah_home")
	check(GameState.has_flag("ah_drum_on"), "save: he sits at his drums all the same")

func _save_c() -> void:
	await _close("ah_phone", "ul_vault", {}, [], "Is she running", "phone", 1, "")
	check(GameState.has_flag("sx_lift"), "save: the cage is there")
	await _close("ah_plaque", "bw_steps", {"arthur": 2}, [], "DEAD", "plaque", 1, "")

## Who is there on every visit, and who is not.
func _visits() -> void:
	await at("int_canteen", book_({"drum": 8, "arthur": 2, "plaque": 1, "bench": 1, "home": 9}))
	GameState.set_flag("sx_sea_open")
	var there := []
	var bench := []
	for i in 6:
		await w.change_room("int_diner", "south")
		await frames(10)
		there.append(npc("frank") != null)
		await w.change_room("bw_steps", "x:300")
		await frames(10)
		bench.append(npc("arthur") != null)
		if i < 2:
			await snap("bench_%d" % i)
			await w.change_room("sx_sea", "x:300")
			await frames(10)
			check((npc("arthur") != null) != bench[i], "visits: he is either on his bench or at his board (%d)" % i)
	check(there == [true, false, false, true, false, false], "visits: Frank has breakfast on every third (%s)" % [there])
	check(bench == [true, false, true, false, true, false], "visits: Arthur's bench on every other one (%s)" % [bench])

# ---------------------------------------------------------------- SKIP at every single box, and the game closed at the rest of the places
func _boxes_drum3() -> void:
	for skip in range(1, 9):
		skip_at = skip
		await tent({"drum": 2})
		await scene("ah_drum3")
		check(await until(func(): return w.hud.timer_label.text != "", 4000), "boxes, drum3 %d: the clock runs" % skip)
		steer(Vector2(1, 0))
		await until(func(): return int(B().drum) == 4, 900)
		steer(Vector2.ZERO)
		await ended("boxes, drum3 %d" % skip)
		check(npc("tess") == null and room().room_id == "bw_bigtop", "boxes, drum3 %d: she sits at her desk again" % skip)
	skip_at = -1

func _boxes_drum6() -> void:
	for skip in [1, 2, 3, 5, 6, 8, 9]:
		await _bench_way(skip, true, "boxes, drum6 %d" % skip)
		await ended("boxes, drum6 %d" % skip, 120)
		check(room().room_id == "bw_bigtop" and int(B().drum) == 6 and npc("frank") == null and npc("tess") == null, "boxes, drum6 %d: back in the tent, and nobody is there twice" % skip)
	skip_at = -1

func _boxes_drum7() -> void:
	for skip in [1, 2, 3, 5, 6, 7, 8]:
		await _stand_at(skip % 3, skip)
		check(npc("frank") == null and npc("tess") == null and npc("eli") == null, "boxes, drum7 %d: nobody is left in the ring" % skip)
	skip_at = -1

func _boxes_home() -> void:
	for skip in range(8):
		skip_at = skip
		for stand in 3:
			if stand != skip % 3:
				continue
			await at("int_records", book_({"drum": 7, "stand": stand}), {"spawn": "x:380"})
			await until(func(): return Story.busy, 300)
			await ended("boxes, home %d" % skip)
			check(int(B().home) >= 1 and npc("tess") != null, "boxes, home %d: heard" % skip)
		await at("int_records", book_({"drum": 7, "stand": 1, "home": 5}), {"spawn": "x:380"})
		await until(func(): return Story.busy, 300)
		await ended("boxes, breakfast %d" % skip)
		check(int(B().drum) == 8 and npc("frank") != null, "boxes, breakfast %d: he stays for it" % skip)
	skip_at = -1

func _boxes_arthur() -> void:
	for skip in [2, 3, 5, 6, 7, 8]:
		await _sea(skip)
	skip_at = -1

func _boxes_after() -> void:
	for skip in [1, 4, 5, 6, 8, 9]:
		await _after_sea(skip)
	skip_at = -1

## The game goes away in the middle of a box and comes back: he has his hands free, and what the scene brings is his.
func _closed_at(what: String, line: String, key: String, value: int) -> void:
	check(await until(func(): return heard(line), 5000), "closed, %s: in its middle" % what)
	await close_and_load()
	said.clear()
	w.dialogue.line_shown.connect(func(_n): said.append("%s: %s" % [w.dialogue.speaker, w.dialogue.full_text]))
	await frames(30)
	check(int(B().get(key, 0)) >= value, "closed, %s: the book has it (%s)" % [what, B()])
	await until(func(): return After.job == null or After.parts.line.step == "cards", 1200)

func _save_hatch() -> void:
	for line in ["it's the FLOOR", "What's the password", "We're a STOP"]:
		await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_seen", "sx_kettle_open"]})
		await w.change_room("sx_kettle", "x:330")
		await until(func(): return offered("stairs"), 300)
		C()._up_the_stairs(room())
		await _closed_at("hatch", line, "hatch", 1)
		await ended("closed, hatch")
		check(GameState.has_flag("sx_hatch") and room() != null, "closed, hatch: the way home is open (%s)" % room().room_id)
		await w.change_room("int_records", "x:300")
		await ended("closed, hatch, at home")
		check(npc("tess") != null and nico().visible, "closed, hatch: and there they are")

func _save_canal() -> void:
	await at("sx_landing", book_({"phone": 1, "salt": 2}), {"flags": ["sx_lift", "sx_mail_wait", "sx_salt_open", "sx_salt_seen", "sx_canal_seen", "sx_canal_open"]})
	await w.change_room("sx_canal", "x:600")
	await frames(30)
	await press_at("mailcar")
	await _closed_at("canal", "undeliverable", "canal", 1)
	await ended("closed, canal")
	check(GameState.has_key("mailbag") and S().letter("found", 1), "closed, canal: the bag is his")

func _save_arthur() -> void:
	for line in ["Quiet", "She bought it herself"]:
		await at("sx_landing", book_({"phone": 1, "salt": 2, "canal": 1, "kettle": 1, "arthur": 1}), {"flags": ["sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_hatch", "sx_sea_open"]})
		await w.change_room("sx_sea", "x:560")
		await _closed_at("arthur", line, "arthur", 2)
		await ended("closed, arthur")
		check(GameState.has_key("ticket_one") and "Price" in Story.objective_text(), "closed, arthur: and he knows where to go (%s)" % Story.objective_text())
		await w.change_room("sx_sea", "x:560")
		await frames(60)
		check(npc("arthur") != null and not Story.busy, "closed, arthur: he is at his board")
		await w.change_room("bw_steps", "x:300")
		check(await until(func(): return heard("DEAD"), 1500), "closed, arthur: the bench is still to come")
		await ended("closed, the bench")

func _save_ticket() -> void:
	await at("int_diner", book_({"arthur": 2}), {"spawn": "south", "flags": ["sx_sea_open"]})
	await quiet_moment()
	C().first_price(room(), npc("price"))
	await _closed_at("price", "TRAIN TICKET", "price", 1)
	await ended("closed, price")
	check("Ask Tess" in Story.objective_text(), "closed, price: on to Tess (%s)" % Story.objective_text())
	await w.change_room("int_records", "x:380")
	await quiet_moment()
	C().first_tess(room(), npc("tess"))
	await _closed_at("tess", "mother's name", "asked", 1)
	await ended("closed, tess")
	check(GameState.has_flag("sx_hatch") and "Saturday" in Story.objective_text(), "closed, tess: and then it is Saturday (%s)" % Story.objective_text())
