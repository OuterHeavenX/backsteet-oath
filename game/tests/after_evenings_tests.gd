extends "res://tests/after_base.gd"
## The beginnings of the evenings, the ten moments off the air, twenty-five, fifty and seventy-five lamps, and what people say
## (scripts/after/story.gd). Every scene: due when it is due and never otherwise, played to its end, skipped at the first box, and the
## same book, places and rules afterwards.

const PARTS := ["due", "calls", "roofcall", "raid", "again", "list", "welcome", "tent", "walter", "card", "off_a", "off_b", "off_c", "off_d", "off_roof", "off_skip", "small", "m25", "m50", "m75",
	"hush", "save", "town_a", "town_b", "things", "ngplus"]

var skip_at := -1                # SKIP at this box of every conversation; -1 = let them talk
var said: Array = []             # every line that came up: "who: text"

func S() -> Node:
	return After.parts.story

## A finished evening in this room with that book of the story.
func at(id: String, book: Dictionary, opts: Dictionary = {}) -> void:
	var o := opts.duplicate()
	var after: Dictionary = opts.get("after", {}).duplicate(true)
	if int(book.get("drum", 0)) >= 7 and int(book.get("home", 0)) == 0:          # that evening they have talked at home already (callers.gd)
		book["home"] = 9
	after["story"] = book
	o["after"] = after
	for f in ["act4_welcomed", "postgame_welcomed", "calls_told"]:
		GameState.set_flag(f)
	o["flags"] = opts.get("flags", [])
	await evening("int_canteen", "x:300", o)
	for f in ["act4_welcomed", "postgame_welcomed", "calls_told"] + o.flags:
		GameState.set_flag(str(f).trim_prefix("-"), not str(f).begins_with("-"))
	for q in opts.get("quests", []):
		GameState.quests[q] = {"state": "done", "step": 0}
	for k in after:
		GameState.after[k] = after[k]
	_listen()
	await w.change_room(id, str(opts.get("spawn", "south")))

func _listen() -> void:
	said.clear()
	for r in Content.rooms:                  # he knows the town: calls only come from streets he has been in
		if not r in BELOW:
			GameState.visited[r] = true
	w.dialogue.line_shown.connect(func(_n):
		said.append("%s: %s" % [w.dialogue.speaker, w.dialogue.full_text])
		if skip_at >= 0 and w.dialogue.idx >= skip_at:
			w.dialogue.skip_btn.pressed.emit.call_deferred())

## The line that is up stands there completely: for a photograph.
func shot(n: String) -> void:
	if OS.get_environment("SNAP") == "":
		return
	auto_dialogue = false
	await frames(75)
	w.dialogue.shown = w.dialogue.full_text.length()
	await frames(2)
	await snap(n)
	auto_dialogue = true

func heard(part: String) -> bool:
	return said.any(func(l): return part in l)

## The board opens by itself after some of them: it is put away again.
func put_board_away() -> void:
	await frames(40)
	if w.top_menu() is CardBoard:
		w.close_all_menus()
		await frames(5)

func ended(what: String, secs: float = 40.0) -> void:
	check(await until(func(): return not Story.busy and not room().cutscene and not w.dialogue.active, int(secs * 60)), what + ": it comes to an end")
	await put_board_away()
	await frames(20)
	check(room().cam_focus < 0.0 and nico().control_enabled and nico().scripted_anim == "", what + ": he has himself back")
	check(S()._bits.is_empty(), what + ": nothing of it is left")

func begun(what: String) -> bool:
	var ok := await until(func(): return Story.busy, 300)
	check(ok, what + ": it begins")
	return ok

func _due() -> void:
	await at("int_canteen", {"list": 1}, {"lamps": 28})
	var s := S()
	var won := func(n): GameState.after["calls"] = {"won": n}
	check(s.due("int_records") == "ah_off1", "due: 28 lamps, and the first of the ten waits (%s)" % s.due("int_records"))
	s.book()["off"] = 1
	s.book()["off_at"] = s._deeds()
	check(s.due("int_records") == "", "due: never two through the same door")
	won.call(1)
	check(s.due("int_records") == "ah_off2", "due: after one more call the next one")
	s.book()["off"] = 2
	won.call(7)
	check(s.due("int_records") == "", "due: not with seven calls and 28 lamps")
	won.call(8)
	check(s.due("int_records") == "ah_off3", "due: with the eighth")
	GameState.set_flag("act4_done", false)
	check(s.due("int_records") == "", "due: his bag is a thing of the time after the ending")
	s.book()["off"] = 0
	GameState.stage = "underline"
	check(s.booth() == "oq_roof" and s.due("oq_roof") == "ah_off1" and s.due("int_records") == "", "due: while she broadcasts from the roof they talk up there")
	GameState.set_flag("calls_told", false)
	check(s.due("int_records") == "ah_calls", "due: but the telephone rings downstairs")
	for st in ["a4_pier", "a4_tower", "tess_raid", "a4_west", "a4_date"]:
		GameState.stage = st
		check(s.due("int_records") == "", "due: nobody calls in stage %s" % st)
	GameState.stage = "epilogue"
	GameState.set_flag("act4_done")
	GameState.set_flag("calls_told")
	for row in [[{"list": 1}, 49, ""], [{"list": 1}, 50, "ah_m50"], [{"list": 1, "m50": 1}, 74, ""], [{"list": 1, "m50": 1}, 75, "ah_m75"], [{}, 0, "ah_list"], [{"list": 1, "again": 1}, 0, "ah_list_again"]]:
		GameState.after["story"] = row[0].duplicate()
		GameState.after["lamps"] = {}
		for i in row[1]:
			GameState.after.lamps[Content.after.lamps.lamps[i].id] = i + 1
		check(s.due("int_diner") == row[2], "due: %d lamps, %s: %s in the diner (%s)" % [row[1], row[0], row[2], s.due("int_diner")])
	GameState.after["story"] = {"list": 1}
	for i in 30:
		GameState.after.lamps[Content.after.lamps.lamps[i].id] = i + 1
	check(s.due("oq_roof") == "", "due: whoever had 25 before the list has to light one more")
	s.book()["fresh"] = 1
	check(s.due("oq_roof") == "ah_m25", "due: then the roof")

func _calls() -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await at("int_records", {}, {"flags": ["-calls_told"]})
		var what := "calls %d" % skip
		await begun(what)
		check(GameState.has_flag("calls_told"), what + ": written down before the first word")
		if skip < 0:
			await until(func(): return heard("who do you call"), 1800)
			await shot("calls_booth")
			check(heard("I know a guy"), what + ": told") if await until(func(): return heard("I know a guy"), 900) else check(false, what + ": told")
		check(await until(func(): return After.job == After.parts.calls and After.parts.calls.row.get("id", "") == "nc_oq_first", 2400), what + ": and the first call begins by itself")
		check(await until(func(): return After.parts.calls.state == "call", 1800) and room().room_id == "oq_kettle", what + ": in the street")
		After.parts.calls.give_up()
		await frames(200)
		check(S().due("int_records") != "ah_calls", what + ": once")
	skip_at = -1

func _roofcall() -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await start("int_canteen", "x:300", "underline", ["tess_roof_done", "-tess_raid_done", "-act4_done", "-game_complete"], {"level": 9})
		GameState.stage = "underline"
		_listen()
		await w.change_room("int_records", "south")
		var what := "roofcall %d" % skip
		check(npc("tess") == null, what + ": nobody behind the counter")
		await begun(what)
		if skip < 0:
			await until(func(): return heard("on the RADIO"), 1800)
			await shot("calls_ring")
		check(await until(func(): return After.job == After.parts.calls, 2400), what + ": the first call begins")
		check(npc("tess") == null or room().room_id != "int_records", what + ": and nobody has come down for it")
		check(await until(func(): return After.parts.calls.state == "call", 1800), what + ": in the street")
		After.parts.calls.give_up()
		await frames(200)
	skip_at = -1

## The raid is over in the room he stands in: the telephone waits until he comes through the door again.
func _raid() -> void:
	await start("int_canteen", "x:300", "tess_raid", ["tess_roof_done", "-tess_raid_done", "-act4_done", "-game_complete"], {"level": 11})
	GameState.set_flag("calls_told", false)
	_listen()
	await w.change_room("int_records", "south")
	for i in 3000:
		await frames(1)
		if GameState.has_flag("tess_raid_done"):
			break
		if i % 20 == 0:
			for e in room().actors.duplicate():
				if e is Enemy and not e.dead and e.team == Actor.TEAM_ENEMY and e.hp > 0:
					e.hp = 0
					e.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1, false)
	check(GameState.has_flag("tess_raid_done"), "raid: it is over")
	check(await quiet_moment(1800), "raid: the scene behind it ends")
	await frames(300)
	check(not Story.busy and After.job == null and not GameState.has_flag("calls_told"), "raid: and the telephone does not ring into it (%s)" % GameState.stage)
	await w.change_room("oq_kettle", "x:900")
	await w.change_room("int_records", "south")
	check(await until(func(): return GameState.has_flag("calls_told"), 600), "raid: the next time it does")

## In New Game+ she tells it again, and the board opens: he has met the four men long ago.
func _again() -> void:
	await at("int_records", {"list": 1, "off": 4, "off_at": 99}, {"flags": ["-calls_told"], "after": {"calls": {"won": 5, "best": {"nc_oq_first": [1, 3]}}}})
	await begun("again")
	check(await until(func(): return w.top_menu() is CardBoard, 2400), "again: the board opens")
	w.close_all_menus()
	await frames(10)
	tidy("again")

func _list() -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await at("int_diner", {}, {"list": false, "flags": ["-lamp_list", "-calls_told"], "quests": ["train4"] if skip < 0 else []})
		var what := "list %d" % skip
		check(await until(func(): return Story.busy, 300), what + ": it begins")
		check(GameState.has_flag("lamp_list") and int(S().book().list) == 1 and GameState.has_key("lamp_list"), what + ": the clipboard is his before the first word")
		if skip < 0:
			await until(func(): return heard("somebody signs") or heard("Somebody signs"), 1800)
			await shot("list_window")
			await until(func(): return heard("The one outside your door"), 900)
			await until(func(): return npc("dot").scripted_anim == "write", 900)
			await frames(30)
			await snap("list_sign")
			await until(func(): return heard("just the light"), 900)
			await shot("list_lamp")
		check(await until(func(): return w.top_menu() is LampMenu, 1800), what + ": the map opens")
		await frames(30)
		if w.top_menu() is LampMenu:
			check(w.top_menu().first or After.lamps.count() > 0, what + ": it shows what burns")
			w.top_menu().hurry()
			await frames(5)
			w.top_menu().close()
		await ended(what)
		check(After.lamps.burns("job_diner") and After.lamps.burns("job_runner"), what + ": the lamp outside and the one at Rosie's burn")
		check(npc("dot").position == Vector2(380, 246) and npc("eli").position == Vector2(150, 262) and npc("mara").position == Vector2(200, 270), what + ": everybody is back")
		check(skip >= 0 or heard("rails are humming") and heard("three lines blinking"), what + ": what waits for him, as it is with him")
		check(S().due("int_diner") == "" and S()._bits.is_empty(), what + ": once")
		tidy(what)
	skip_at = -1

## The very first visit after the ending: Dot has her word, then nobody says anything for a moment, then Eli.
func _welcome() -> void:
	await at("int_diner", {}, {"list": false, "flags": ["-lamp_list", "-postgame_welcomed", "-act4_welcomed"]})
	check(await until(func(): return GameState.has_flag("postgame_welcomed") and said.size() > 0, 600), "welcome: Dot has a word with him")
	check(int(S().book().get("list", 0)) == 0, "welcome: and Eli waits")
	check(await until(func(): return int(S().book().get("list", 0)) == 1, 2400), "welcome: then it is his turn")
	check(await until(func(): return w.top_menu() is LampMenu, 2400), "welcome: and the map opens")
	await frames(30)
	w.top_menu().hurry()
	await frames(5)
	w.top_menu().close()
	await ended("welcome")
	tidy("welcome")

func _tent() -> void:
	await at("bw_carousel", {"list": 1}, {"spawn": "x:1090", "quests": ["harold3"], "flags": ["a4_lights_done", "-bt_open"]})
	await walk(950)
	await begun("tent")
	check(int(S().book().get("tent", 0)) == 1 and GameState.has_flag("bt_open"), "tent: Walter is out, so it is open before the first word")
	await until(func(): return heard("Don't eat the sandwich"), 1800)
	await shot("tent_canvas")
	if await until(func(): return not w.dialogue.active, 1800):
		await frames(45)
		await snap("tent_shoulder")
	check(await until(func(): return room() != null and room().room_id == "bw_bigtop", 3600), "tent: and it stands: he comes out inside")
	await frames(60)
	check(not Story.busy or w.dialogue.active, "tent: the tent has its own words")
	check(S().due("bw_carousel") == "" and S()._bits.all(func(b): return not is_instance_valid(b)), "tent: nothing left behind")

func _walter() -> void:
	skip_at = 0
	await at("bw_carousel", {"list": 1}, {"spawn": "x:1060", "flags": ["a4_lights_done", "-bt_open"]})
	check(await talk("birdie"), "walter: speaking to her does it too")
	skip_at = -1
	await ended("walter")
	check(room().room_id == "bw_carousel" and not GameState.has_flag("bt_open") and int(S().book().tent) == 1, "walter: no pianist, no curtain")
	check(After.objective() == "The tent needs a pianist. Tess knows which elevator. Rosie's Records.", "walter: what is missing stands under the picture (%s)" % After.objective())
	said.clear()
	await talk("birdie")
	check(heard("Go and get him"), "walter: she says it again")
	GameState.quests["harold3"] = {"state": "done", "step": 0}
	await frames(70)
	check(GameState.has_flag("bt_open"), "walter: he is out, and the tent is open")
	check(npc("birdie").position == Vector2(1010, 238), "walter: she stands where she stood")
	tidy("walter")

func _card() -> void:
	await at("ul_station", {"list": 1}, {"spawn": "x:300"})
	said.clear()
	check(not await S().talk_otis(room(), npc("otis")), "card: Number 9 comes first")
	for skip in [-1, 0]:
		skip_at = skip
		await at("ul_station", {"list": 1}, {"spawn": "x:300", "quests": ["train1", "train2", "train3", "train4"]})
		await put(390)
		if skip < 0:
			check(await ask("otis", 0), "card: Otis can be spoken to")
			await until(func(): return heard("isn't her"), 1200)
			await shot("card_rail")
		else:
			await talk("otis")
		await ended("card %d" % skip)
		check(int(S().book().get("card", 0)) == 1 and S().due("ul_vault") in ["ah_phone", ""], "card %d: a telephone is ringing" % skip)
		said.clear()
		answer = 1                       # (he asks whether he wants to ride tonight)
		check(await ask("otis", 0), "card %d: and once more" % skip)
		await frames(60)
		await quiet_moment()
		check(not heard("isn't her"), "card %d: once, and then he has his news (%s)" % [skip, str(said).left(120)])
		tidy("card %d" % skip)
		answer = 0
	skip_at = -1

## One of the ten: due, played or skipped, once, and everybody where they belong.
func one(no: int, skip: int = -1, shots: Dictionary = {}) -> void:
	skip_at = skip
	var id := "ah_off%d" % no
	var what := "%s %d" % [id, skip]
	await at("int_records", {"list": 1, "off": no - 1, "m25": 1, "m50": 1, "m75": 1, "drum": 8, "home": 0}, {"lamps": 90, "after": {"calls": {"won": 40}}})
	await begun(what)
	check(int(S().book().off) == no, what + ": in the book before the first word")
	var from := Engine.get_physics_frames()
	for part in shots:
		await until(func(): return heard(part), 1800)
		await shot(shots[part])
	if no == 8 and skip < 0:
		await until(func(): return not w.dialogue.active, 1800)
		await frames(90)
		await snap("off8_feather")
	if skip < 0 and no == 2:
		check(await until(func(): return nico().scripted_anim == "hold_hand", 2400), what + ": they get up hand in hand")
		for i in 3:
			await snap("off2_up_%d" % i)
			await frames(14)
	if skip < 0 and no in [5, 7]:
		check(await until(func(): return npc("tess").scripted_anim == ("tend" if no == 7 else "point_up"), 1800), what + ": at the right shelf")
		await frames(20)
		await snap("off%d_shelf" % no)
	await ended(what)
	var secs := (Engine.get_physics_frames() - from) / 60.0
	if skip < 0:
		print("NOTE %s: %.1f s with quick thumbs, %d boxes" % [id, secs, said.size()])
		check(said.size() == Content.lines(id).size() + (Content.lines("ah_off5_b").size() if no == 5 else 0), what + ": every line is heard (%d)" % said.size())
	else:
		check(secs < 14.0, what + ": SKIP goes straight to the end (%.1f s)" % secs)
	var t := npc("tess")
	check(t != null and t.talkable and (t.position == S().BOOTH and t.rest_pose == "headphones" or t.position == S().COUNTER and t.rest_pose == "lean_on"), what + ": she is at her lights or behind the counter")
	check(room().walk_top - 2.0 <= nico().position.y, what + ": he stands on the floor")
	check(S().due("int_records") != id, what + ": once")
	tidy(what)
	skip_at = -1

func _off_a() -> void:
	await one(1, -1, {"What's it sound like": "off1"})
	await one(2, -1, {"all over my request": "off2", "You're good at this": "off2_hand"})
	await one(3, -1, {"It's packed, Nico": "off3"})

func _off_b() -> void:
	await one(4, -1, {"longer telegrams": "off4"})
	await one(5, -1, {"So what did you do": "off5", "AWFUL": "off5_b"})

func _off_c() -> void:
	await one(6, -1, {"There's one.": "off6"})
	await one(7, -1, {"I said she's out": "off7"})
	await one(8, -1, {"Are we fighting": "off8", "What are you writing": "off8_write", "Arguments, Sept": "off8_talk"})

func _off_d() -> void:
	skip_at = -1
	await one(9, -1, {"You didn't look": "off9"})
	await one(10, -1, {"rest of your what": "off10"})

func _off_skip() -> void:
	for no in range(1, 11):
		await one(no, 0 if no % 2 == 0 else 1)

func _off_roof() -> void:
	for no in [1, 2]:
		await start("int_canteen", "x:300", "underline", ["tess_roof_done", "-tess_raid_done", "-act4_done", "-game_complete", "calls_told"], {"level": 9})
		GameState.stage = "underline"
		GameState.after["calls"] = {"won": 5}
		GameState.after["story"] = {"off": no - 1, "drum": 1}
		_listen()
		await w.change_room("oq_roof", "south")
		var what := "off_roof %d" % no
		await begun(what)
		await until(func(): return said.size() == 4, 1800)
		await shot("off_roof%d" % no)
		await ended(what)
		check(int(S().book().off) == no and npc("tess").position == S().UPSTAIRS and npc("tess").rest_pose == "headphones", what + ": she stands at the mast")
		tidy(what)
	# and on the way to the next call: up there too
	GameState.after["story"] = {"off": 0, "drum": 1}
	After.parts.calls.take("nc_oq_suds", 0)
	check(await until(func(): return room() != null and room().room_id == "oq_roof" and Story.busy, 900), "off_roof: NEXT CALL goes by way of the roof")
	check(await until(func(): return After.parts.calls.state == "call", 3600) and int(S().book().off) == 1, "off_roof: and then to the call he has chosen")

func _small() -> void:
	await at("int_records", {"list": 1, "off": 10, "drum": 8, "m25": 1, "m75": 1}, {"lamps": 90, "after": {"calls": {"won": 40}}})
	await frames(60)
	check(not Story.busy and room().bubbles.is_empty(), "small: nobody shouts across the shop")
	await put(330, 280)
	check(await until(func(): return room().bubbles.any(func(b): return is_instance_valid(b)), 120), "small: at the counter one of them says something")
	await frames(400)
	check(int(S().book().small) == 1 and nico().control_enabled, "small: one a visit, and he may walk on")
	tidy("small")

func _m25() -> void:
	await at("int_records", {"list": 1, "fresh": 1, "off": 1}, {"lamps": 26, "after": {"calls": {"won": 1}}})
	S().book()["off_at"] = S()._deeds()
	await w.change_room("int_records", "south")
	check(npc("tess") == null, "m25: she is not behind the counter")
	check(await until(func(): return not room().bubbles.is_empty(), 200), "m25: her voice comes down the stairs")
	for skip in [0, -1]:
		skip_at = skip
		S().book().erase("m25")
		await w.change_room("oq_roof", "south")
		var what := "m25 %d" % skip
		await begun(what)
		check(int(S().book().m25) == 1, what + ": in the book")
		if skip < 0:
			await until(func(): return heard("I'm counting"), 1800)
			await shot("m25")
			check(heard("tess: Twenty-six.") and heard("tess: Twenty-five."), what + ": she counts right (%s)" % str(said))
		check(await until(func(): return not room().cutscene and not w.dialogue.active, 1800), what + ": it is over")
		await frames(120)
		check(nico().scripted_anim == "sit" and npc("tess").scripted_anim == "sit", what + ": they stay sitting")
		act("move_left", true)
		await frames(40)
		act("move_left", false)
		check(nico().scripted_anim == "" and nico().control_enabled and nico().position.y >= 262.0 and nico().position.x < 362.0, what + ": until he gets up (%s)" % nico().position)
		check(S()._bits.is_empty() and S().due("oq_roof") == "", what + ": once")
		tidy(what)
	skip_at = -1

func _m50() -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await at("int_diner", {"list": 1}, {"lamps": 50})
		var what := "m50 %d" % skip
		await begun(what)
		check(After.lamps.turns_left() == 12 and GameState.has_key("lamp_key"), what + ": the key is his before the first word")
		if skip < 0:
			await until(func(): return heard("A brass key"), 900)
			await shot("m50_key")
		await ended(what)
		check(npc("dot").position == Vector2(380, 246) and S().due("int_diner") == "", what + ": once, and she is behind her counter")
		tidy(what)
	skip_at = -1

func _m75() -> void:
	for skip in [-1, 0]:
		skip_at = skip
		await at("int_diner", {"list": 1, "m50": 1}, {"lamps": 75})
		var what := "m75 %d" % skip
		await begun(what)
		if skip < 0:
			await until(func(): return heard("Jaywalking"), 1800)
			await shot("m75")
			await until(func(): return npc("price").scripted_anim == "wave", 1800)
			await frames(25)
			await snap("m75_wave")
		await ended(what)
		check(npc("eli").position == Vector2(150, 262) and npc("price").position == Vector2(600, 258) and S().due("int_diner") == "", what + ": everybody is back, once")
		tidy(what)
	skip_at = -1

func _hush() -> void:
	await at("int_diner", {"list": 1, "m50": 1, "m75": 1, "off": 9}, {"lamps": 75})
	await put(230, 300)
	check(await until(func(): return room().bubbles.filter(func(b): return is_instance_valid(b)).size() == 2, 240), "hush: two of them fall silent")
	check("int_diner" in S().book().get("hush", []), "hush: once in this room")
	await frames(300)
	check(room().bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion()).is_empty(), "hush: and not again")

## The game is closed in the middle of a scene and loaded again: only the words are gone.
func _save() -> void:
	for row in [["int_diner", {"list": 1}, 50, "ah_m50", "m50"], ["int_records", {"list": 1, "off": 4, "drum": 8, "m25": 1}, 45, "ah_off5", "off"]]:
		await at(row[0], row[1].duplicate(), {"lamps": row[2], "after": {"calls": {"won": 16}}})
		await begun("save " + row[3])
		await until(func(): return said.size() >= 2, 900)
		await close_and_load()
		await frames(60)
		await quiet_moment()
		check(int(S().book().get(row[4], 0)) > 0 and S().due(row[0]) != row[3], "save: %s does not come twice" % row[3])
		check(nico().control_enabled and npc("dot" if row[0] == "int_diner" else "tess") != null, "save: %s, and everybody is there" % row[3])

const TOWN := ["dot", "mara", "eli", "benny", "price", "alvarez", "gus", "mags", "pepper", "birdie", "walter", "tuck", "otto", "duke", "rhea", "lou", "jett", "kiki", "teddy", "otis",
	"mae", "odette", "pip", "lind", "strand_ed", "clerk"]

func _town_a() -> void:
	await _town(TOWN.slice(0, 13))
func _town_b() -> void:
	await _town(TOWN.slice(13))

## Everybody says the new thing first, then what they have always said, and nothing of it before its time.
func _town(who: Array) -> void:
	for x in [["l", {"list": 1, "card": 1}], ["o", {"list": 1, "card": 1, "opened": 3, "abel": 2}], ["w", {"list": 1, "card": 1, "opened": 3, "wed": 1, "abel": 2}]]:
		await at("int_canteen", x[1], {"spawn": "x:300", "lamps": 60, "flags": ["bt_open", "met_jett"], "quests": ["velvet4", "trolley", "harold3", "diner1", "diner2", "diner3", "diner4"], "after": {"calls": {"won": 9}}})
		answer = 2
		for q in Content.quests:                  # nobody waits for anything of his any more
			GameState.quests[q] = {"state": "done", "step": 0}
		for id in who:
			var line := "ah_%s_%s" % [id, x[0]]
			if not Content.dialogue.has(line):
				continue
			for n in room().npcs.duplicate():
				room().remove_npc(n)
			var opts := {"mode": "idle"}
			for r in Content.encounters.values():
				for e in r.get("npcs", []):
					if e.id == id and e.has("shop"):
						opts["shop"] = e.shop
			room().spawn_npc(id, id if SpriteLib.has_sheet(id) else "towna", nico().position + Vector2(40, 0), opts)
			said.clear()
			var want := Story.format_text(str(Content.lines(line)[0][2]))
			var got := 0
			var first := -1
			for i in 4:
				var n0 := said.size()
				var over := [false]
				var one_talk := func():
					await ask(id)
					over[0] = true
				one_talk.call()
				for k in 40:                       # whoever sells something opens his shop behind his words
					if await until(func(): return over[0], 30):
						break
					if w.top_menu() != null and not w.dialogue.active:
						w.close_all_menus()
				Story.busy = false
				if said.slice(n0).any(func(l): return want in l):
					got += 1
					if first < 0:
						first = i
			check(got > 0, "town: %s is heard within four talks (%s)" % [line, str(said).left(160)])
			check(got < 4, "town: %s, and not only that" % line)
	answer = 0
	await at("int_canteen", {"list": 1, "opened": 1, "wed": 1}, {"spawn": "x:300", "flags": ["-act4_done"]})
	for id in who:
		for row in Content.npc_talk.get(id, []):
			if str(row.say).begins_with("ah_"):
				check(not GameState.check(str(row.if)), "town: before the second ending nobody says %s" % row.say)

## Harold, and what hangs on the walls.
func _things() -> void:
	for row in [["int_records", {"list": 1, "wed": 1, "off": 1}, ["photo_1959", "wed_photo"]], ["int_rec", {"list": 1}, ["sam_letter"]], ["oq_kettle", {"list": 1}, ["rosie_window"]], ["bw_steps", {"list": 1, "plaque": 1}, ["arthur_plate", "arthur_jar"]]]:
		for i in 12:
			GameState.set_flag("ah_letter_%d" % (i + 1))
		await at(row[0], row[1], {"flags": ["a4_lights_done"] + range(12).map(func(i): return "ah_letter_%d" % (i + 1))})
		S().book()["off_at"] = S()._deeds()
		await quiet_moment()
		for id in row[2]:
			check(room().props.filter(func(p): return is_instance_valid(p) and str(p.talk) == id).size() == 1, "things: %s can be looked at in %s" % [id, row[0]])
			check(GameState.pick(Content.looks[id], "").length() > 20 and await Act4.look(room(), id), "things: and %s says something" % id)
	await at("bw_midway", {"list": 1, "m75": 1}, {"spawn": "x:900", "flags": ["a4_lights_done"], "lamps": 75})
	check(Content.looks.harold[0][1] == "I SAID ASK AGAIN. SHE ASKED." and GameState.pick(Content.looks.harold, "") == "SHE HAS A QUESTION. IT IS NOT FOR ME.", "things: Harold has a new card (%s)" % GameState.pick(Content.looks.harold, ""))

func _ngplus() -> void:
	await at("int_canteen", {"list": 1, "m25": 1, "off": 6, "opened": 2}, {"spawn": "x:300", "lamps": 40, "flags": ["-act4_done", "-act4_welcomed", "-calls_told"], "ng": 1})
	GameState.ng_cycle = 1
	for r in ["int_diner", "oq_roof", "oq_kettle", "ul_vault", "bw_steps"]:
		check(S().due(r) == "", "ngplus: nothing is told in %s before the second ending" % r)
	check(After.objective() == "", "ngplus: and nothing asked of him")
	await w.change_room("int_diner", "south")
	await frames(30)
	said.clear()
	answer = 3
	await talk("dot")
	check(heard("More lamps out there"), "ngplus: Dot has noticed")
	said.clear()
	await talk("dot")
	check(not heard("More lamps out there"), "ngplus: once")
	answer = 0
	for f in ["act4_done", "act4_welcomed", "postgame_welcomed"]:
		GameState.set_flag(f)
	check(S().due("int_diner") == "ah_list_again", "ngplus: after the ending Eli finds the list again (%s)" % S().due("int_diner"))
	await w.change_room("int_canteen", "x:300")
	said.clear()
	await w.change_room("int_diner", "south")
	await begun("ngplus")
	check(await until(func(): return w.top_menu() is LampMenu, 1800), "ngplus: and the map opens")
	check(heard("Still forty."), "ngplus: he has counted")
	w.close_all_menus()
	await frames(20)
	check(S().due("int_diner") != "ah_list_again", "ngplus: once (%s)" % S().due("int_diner"))      # Miss Crane's answer may lie there by now
	tidy("ngplus")
