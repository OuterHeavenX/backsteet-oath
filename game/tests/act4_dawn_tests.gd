extends "res://tests/act4_base.gd"
## The end of Act IV (scripts/act4/dawn.gd): sunrise on the pier, the evening on Kettle Street, the last picture, the cards.

const PARTS := ["after_fight", "later", "names", "closed", "walk", "other_way", "walk_skipped", "walk_cut", "walk_errands", "closed_walk", "last_picture", "last_wide", "last_skipped", "she_takes_his",
	"closed_cards", "table", "photographs", "welcome", "again",
	"sunrise_skipped", "sunrise_hurried", "welcome_busy"]
const DAWN := ["a4_four_seen", "boss_georgina"]
const EVENING := ["a4_four_seen", "boss_georgina", "a4_evening"]

# ---------------------------------------------------------------- what has been said
var said: Array = []            # every text that came up, in this order: boxes, bubbles over heads, captions, messages

func _physics_process(_dt: float) -> void:
	if w == null or not is_instance_valid(w):
		return
	if w.dialogue.active and w.dialogue.idx < w.dialogue.lines.size():
		_said(str(w.dialogue.lines[w.dialogue.idx][2]))
	if room():
		for b in room().bubbles:
			if is_instance_valid(b):
				_said(b._label.text.replace("\n", " "))
	for box in [w.hud.caption_box, w.hud.toast_box]:
		if box:
			for l in box.find_children("*", "Label", true, false):
				_said(l.text)

func _said(t: String) -> void:
	t = Story.format_text(t)
	if not t in said:
		said.append(t)

func words_of(id: String) -> Array:
	if Content.bubbles.has(id):
		return Content.bubbles[id].map(func(r): return Story.format_text(str(r[1])))
	if Content.captions.has(id):
		return Content.captions[id].map(func(r): return Story.format_text(str(r[1])))
	return Content.lines(id).map(func(r): return Story.format_text(str(r[2])))

## Every word of these pieces has come up, one piece after the other.
func heard(ids: Array, what: String) -> void:
	var at := -1
	for id in ids:
		var words := words_of(id)
		check(not words.is_empty(), "%s: %s has words" % [what, id])
		for t in words:
			var i := said.find(t)
			check(i > at, "%s: %s, '%s' came up in its place (%d after %d)" % [what, id, t.left(30), i, at])
			at = maxi(at, i)

func came(id: String) -> bool:
	return words_of(id).any(func(t): return t in said)

# ---------------------------------------------------------------- short cuts
func dawn() -> Act4Part:
	return Act4.parts["dawn"]

func lamps() -> int:
	return range(1, 13).filter(func(i): return GameState.has_flag("a4_lamp%d" % i)).size()

func to_street(frames_max: int = 9000) -> bool:
	return await until(func(): return room() != null and room().room_id == "oq_kettle", frames_max)

func evening(spawn: String = "x:1000", flags: Array = []) -> void:
	said.clear()
	await start("oq_kettle", spawn, "a4_sunrise", EVENING + flags)

## Until the stick is his.
func hands() -> bool:
	return await until(func(): return nico() != null and not nico().calm.is_empty() and not room().cutscene, 1200)

func shadows() -> Array:
	return room().bg_root.get_children().filter(func(n): return n is LongShadow and not n.is_queued_for_deletion())

func saved() -> Dictionary:
	var keep := GameState.to_dict()
	SaveService.load_game(SaveService.current_slot)
	var on_disk := {"flags": GameState.flags.duplicate(), "stage": GameState.stage, "room": GameState.room, "spawn": GameState.spawn}
	GameState.from_dict(keep)
	return on_disk

# ---------------------------------------------------------------- the parts
func _after_fight() -> void:
	said.clear()
	await start("bw_wheel", "x:1400", "a4_sunrise", ["a4_four_seen", "a4_ball_p2", "a4_dark", "fell_paid"])
	var fight := room()
	Story.busy = true
	fight.set_cutscene(true)
	GameState.defeat_boss("georgina")
	var over := [false]
	var run := func():
		await dawn().a4_dawn(fight)
		Story.busy = false       # what Story.boss_defeated does when the scene has come back
		over[0] = true
	run.call()
	check(await until(func(): return over[0], 900), "after_fight: the first call comes back")
	check(room() != fight and room().room_id == "bw_wheel", "after_fight: the pier is another room now")
	check(await until(func(): return Story.busy and room().cutscene, 200), "after_fight: and in it the scene runs")
	check(lamps() == 12 and not GameState.has_flag("a4_dark"), "after_fight: every string is lit (%d)" % lamps())
	check(GameState.key_items.get("georgie_ticket", 0) == 1, "after_fight: he has the ticket before the first word")
	check(nico().position.distance_to(Vector2(1300, 285)) < 2.0, "after_fight: Nico stands where he was")
	check(Audio.current_music() == "", "after_fight: no music (%s)" % Audio.current_music())
	# the two coins: the plate lies free between the two who have known each other for forty-nine years
	check(await until(func(): return npc("price") != null and came("a4_dawn_price"), 4000), "after_fight: Price has come")
	check(npc("price").position.x - npc("tess").position.x > 90.0 and npc("clerk").position.x > npc("price").position.x + 30.0, "after_fight: her words lie over nobody (%.0f %.0f %.0f)" % [npc("tess").position.x, npc("price").position.x, npc("clerk").position.x])
	check(await until(func(): return npc("dot") != null and npc("dot").scripted_anim == "offer", 6000), "after_fight: Dot holds out her plate")
	check(nico().position.x < npc("georgina").position.x - 15.0 and npc("dot").position.x > npc("georgina").position.x + 30.0, "after_fight: and nobody stands in front of it (%.0f %.0f %.0f)" % [nico().position.x, npc("georgina").position.x, npc("dot").position.x])
	check(await until(func(): return lamps() < 12, 8000), "after_fight: the strings go out")
	check(npc("georgina") == null and npc("price") == null and npc("officer_a") == null and npc("officer_b") == null, "after_fight: the four have gone")
	check(absf(npc("tess").position.x - nico().position.x - 22.0) < 2.0, "after_fight: Tess is beside him again")
	check(await to_street(1500), "after_fight: it leads to Kettle Street")
	check(lamps() == 0 and GameState.has_flag("a4_evening"), "after_fight: all lamps out, evening")
	heard(["a4_dawn_clerk", "a4_dawn_price", "a4_dawn_envelope", "a4_dawn_1", "a4_dawn_names", "a4_dawn_2", "a4_dawn_3", "a4_dawn_rights", "a4_dawn_bed"], "after_fight")
	check(GameState.key_items.get("georgie_ticket", 0) == 1, "after_fight: one ticket")
	check(await hands(), "after_fight: and there the stick is his")
	check(not SceneFlow.is_black(), "after_fight: one can see something")

func _later() -> void:
	said.clear()
	await start("bw_wheel", "east", "a4_sunrise", DAWN + ["a4_dark", "-a4_lamp3"], {"relaxed": true})
	check(await until(func(): return Story.busy and room().cutscene, 200), "later: whoever comes back finds the scene")
	check(nico().position.distance_to(Vector2(1300, 285)) < 2.0, "later: he stands in his place, whichever way he came")
	check(await to_street(), "later: and gets to the street")
	check(not came("a4_dawn_envelope"), "later: nothing about an envelope nobody has sent")
	heard(["a4_dawn_clerk", "a4_dawn_price", "a4_dawn_1", "a4_dawn_names", "a4_dawn_2", "a4_dawn_3", "a4_dawn_rights", "a4_dawn_bed"], "later")
	check(await hands(), "later: the stick is his")

func _names() -> void:
	GameState.reset_new_game()
	check(dawn()._names() == "a4_dawn_names", "names: three without the Cold Cases")
	GameState.quests["case2"] = {"state": "done", "step": 0, "data": {}}
	check(dawn()._names() == "a4_dawn_names_ray", "names: Ray after the second case")
	GameState.quests["case3"] = {"state": "active", "step": 0, "data": {}}
	check(dawn()._names() == "a4_dawn_names_ray", "names: a case that is open does not count")
	GameState.quests["case3"].state = "done"
	check(dawn()._names() == "a4_dawn_names_lena", "names: Lena after the third")

func _closed() -> void:
	said.clear()
	await start("bw_wheel", "x:1300", "a4_sunrise", DAWN)
	check(await until(func(): return came("a4_dawn_2"), 4000), "closed: as far as the brooch")
	await close_and_load()
	check(room().room_id == "bw_wheel" and GameState.stage == "a4_sunrise", "closed: he is on the pier again")
	check(await until(func(): return Story.busy and room().cutscene, 200), "closed: the scene begins again")
	check(await until(func(): return lamps() == 5, 9000), "closed: as far as the lamps")
	await close_and_load()
	check(await until(func(): return Story.busy and room().cutscene, 200), "closed: again")
	check(lamps() == 12, "closed: the lamps are on again (%d)" % lamps())
	check(GameState.key_items.get("georgie_ticket", 0) == 1, "closed: still one ticket")
	check(await to_street(), "closed: and it still leads on")

func _walk() -> void:
	await evening()
	check(await hands(), "walk: the stick is his")
	check(w.hud.card_name == "THE FIRST", "walk: the title card (%s)" % w.hud.card_name)
	check(Story.objective_text() == "Walk her west.", "walk: the objective")
	check(Audio.current_music() == "walk_me_west", "walk: her song")
	check(npc("towna") == null and npc("oq_busrider") == null and room().pickups.is_empty(), "walk: nobody else is out, and nothing lies about")
	check(shadows().size() == 9, "walk: long shadows for all nine (%d)" % shadows().size())
	var x := nico().position.x
	act("move_left", true)
	await frames(120)
	check(absf(x - nico().position.x - 90.0) < 4.0, "walk: 45 units a second (%.1f in two seconds)" % (x - nico().position.x))
	check(npc("tess").position.distance_to(nico().position + Vector2(22, 0)) < 1.5, "walk: she is on his arm")
	act("move_left", false)
	await frames(6)
	x = nico().position.x
	await frames(60)
	check(absf(x - nico().position.x) < 0.5, "walk: they may stop")
	for a in ["punch", "kick", "jump", "grab"]:
		await tap(a)
	check(nico().state in ["idle", "walk"] and nico().z == 0.0, "walk: no fighting (%s)" % nico().state)
	act("run", true)
	act("move_left", true)
	x = nico().position.x
	await frames(60)
	check(absf(x - nico().position.x - 45.0) < 3.0, "walk: no running (%.1f in a second)" % (x - nico().position.x))
	act("run", false)
	check(w.can_open_menu(), "walk: the menu can be opened")
	w.open_pause()
	x = nico().position.x
	for i in 30:
		await get_tree().physics_frame
	check(absf(x - nico().position.x) < 1.0, "walk: a pause is a pause")
	w.close_all_menus()
	get_tree().paused = false
	act("move_left", true)
	check(await until(func(): return room().cutscene, 3000), "walk: control goes at the bus stop")
	act("move_left", false)
	check(enemies().is_empty() and room().active_waves.is_empty(), "walk: nobody picks a fight tonight")
	heard(["a4_walk_1", "a4_walk_duke", "a4_walk_2", "a4_walk_mara", "a4_walk_3", "a4_walk_dot", "a4_walk_4", "a4_walk_birdie"], "walk")
	check(npc("birdie").position.x > 240.0, "walk: Birdie has gone the other way")
	check(nico().position.x < 151.0 and nico().calm.is_empty() and nico().led == Vector2.ZERO, "walk: he is himself again")
	check(await until(func(): return nico().scripted_anim == "sit" and npc("tess").scripted_anim == "sit", 600), "walk: they sit down")

func _other_way() -> void:
	await evening("west")                # whoever comes back from the sea
	check(await hands(), "other_way: the stick is his")
	check(absf(nico().position.x - 1000.0) < 2.0, "other_way: they set out at Rosie's all the same")
	await frames(15)
	await tap("interact")
	await frames(20)
	check(Act4Part.short("lock oq_kettle a4_walk") in said, "other_way: the door can wait")
	check(room().room_id == "oq_kettle", "other_way: and stays shut")
	act("move_right", true)
	await frames(10)
	check(Act4Part.short("lock oq_kettle a4_walk east") in said, "other_way: she says so")
	check(nico().facing == 1, "other_way: he has turned to her")
	await frames(100)
	check(absf(nico().position.x - 1000.0) < 1.0 and nico().facing == -1, "other_way: and is turned round again (%.0f, %d)" % [nico().position.x, nico().facing])
	act("move_right", false)
	act("move_up", true)
	await frames(60)
	act("move_up", false)
	check(absf(nico().position.y - 285.0) < 1.0, "other_way: up and down do nothing")
	check(room().room_id == "oq_kettle", "other_way: not into the shop either")
	act("move_left", true)
	await frames(60)
	act("move_left", false)
	check(nico().position.x < 965.0, "other_way: west goes on")

## Whoever has walked it before holds GUARD (or taps the button): the rest of the way passes in the dark.
func _walk_skipped() -> void:
	await evening()
	check(await hands(), "walk_skipped: the stick is his")
	var d: Node = dawn()
	act("move_left", true)
	await frames(200)
	act("move_left", false)
	check(d._skipper != null and nico().position.x < 900.0 and nico().position.x > 800.0, "walk_skipped: he has met Duke (%d)" % nico().position.x)
	act("guard", true)
	await frames(30)
	check(not room().cutscene, "walk_skipped: a short press does nothing")
	check(await until(func(): return room().cutscene, 60), "walk_skipped: held for three quarters of a second it does")
	act("guard", false)
	check(await until(func(): return nico().position.x < 151.0, 120), "walk_skipped: they are at the bus stop")
	check(npc("birdie").position.x > 240.0 and room().bubbles.all(func(b): return not is_instance_valid(b) or b.is_queued_for_deletion()), "walk_skipped: Birdie has passed them, and nobody goes on talking")
	check(await until(func(): return nico().scripted_anim == "sit" and npc("tess").scripted_anim == "sit" and not SceneFlow.is_black(), 900), "walk_skipped: they sit down, and one can see it")
	check(nico().calm.is_empty() and nico().led == Vector2.ZERO and not d._leave and not GameState.has_flag("act4_done"), "walk_skipped: the last picture is not skipped with it")

## Skipped while Alvarez and the dog are on their way to them: they do not come into the last picture afterwards.
func _walk_cut() -> void:
	await evening()
	check(await hands(), "walk_cut: the stick is his")
	act("move_left", true)
	check(await until(func(): return npc("alvarez").position.x > 360.0, 900), "walk_cut: Alvarez has set out")
	act("move_left", false)
	dawn()._skipper.pressed.emit()
	check(await until(func(): return nico().position.x < 151.0, 120), "walk_cut: they are at the bus stop")
	check(await until(func(): return nico().scripted_anim == "sit" and not SceneFlow.is_black(), 900), "walk_cut: they sit down")
	await frames(420)
	check(npc("alvarez").position.x == 780.0 and npc("biscuit").position.x == 806.0 and npc("birdie").position.x == 720.0, "walk_cut: who has passed them stays behind them (%d %d %d)" % [npc("alvarez").position.x, npc("biscuit").position.x, npc("birdie").position.x])
	check(["alvarez", "duke", "mara", "dot"].all(func(id): return npc(id) == null or npc(id).scripted_anim == "") and npc("birdie").scripted_anim == "carry", "walk_cut: nobody waves or walks on the spot")

## Side jobs of the street that were never finished: the ambush for Dot's eggs and coffee waits for another day, and the dog that
## runs after Nico stays with Alvarez.
func _walk_errands() -> void:
	await start("oq_kettle", "x:1000", "a4_sunrise", EVENING + ["follower_biscuit"], {"keys": KEYS + ["coffee_sack", "egg_basket"]})
	Quests.start("diner1")
	Quests.start("dog")
	check(await hands(), "walk_errands: the stick is his")
	var foes := 0
	act("move_left", true)
	for i in 1500:
		foes = maxi(foes, enemies().size())
		if nico().position.x < 151.0:
			break
		await frames(1)
	act("move_left", false)
	check(foes == 0, "walk_errands: nobody attacks two people who go home (%d)" % foes)
	check(await until(func(): return nico().scripted_anim == "sit" and not SceneFlow.is_black(), 900), "walk_errands: they sit down")
	var dogs: Array = room().npcs.filter(func(n): return is_instance_valid(n) and n.npc_id == "biscuit")
	check(dogs.size() == 1 and dogs[0].position.x > 400.0, "walk_errands: there is one Biscuit, and he has gone with Alvarez (%s)" % [dogs.map(func(n): return int(n.position.x))])
	await start("bw_gondola", "x:480", "a4_date", ["a4_arch_done", "a4_booth_done", "a4_bottles_done", "a4_dance_done", "a4_name_seen", "follower_biscuit"])
	check(npc("biscuit") == null and npc("tess") != null, "walk_errands: no dog in the cabin at the top of the wheel")
	await start("bw_carousel", "west", "a4_date", ["a4_arch_done", "follower_biscuit"])
	check(npc("biscuit") == null, "walk_errands: nor does one bark at the dance")
	await start("bw_carousel", "west", "epilogue", ["a4_done", "act4_done", "follower_biscuit"])
	check(npc("biscuit") != null, "walk_errands: on any other evening he may come along")
	await start("oq_brickrow", "west", "a4_date", ["follower_biscuit"])
	check(npc("biscuit") != null, "walk_errands: everywhere else he runs after Nico")

func _closed_walk() -> void:
	await evening()
	await hands()
	act("move_left", true)
	await until(func(): return nico().position.x < 700.0, 1200)
	act("move_left", false)
	await close_and_load()
	check(await hands(), "closed_walk: the stick is his again")
	check(absf(nico().position.x - 1000.0) < 2.0, "closed_walk: they set out from Rosie's again")
	check(w.hud.card_name != "THE FIRST", "closed_walk: the title card comes only once")
	act("move_left", true)
	check(await until(func(): return room().cutscene, 3000), "closed_walk: as far as the stoop")
	act("move_left", false)
	await frames(60)
	await close_and_load()
	check(await until(func(): return room().cutscene and nico().scripted_anim == "sit", 900), "closed_walk: the walk is behind them, they sit there")
	check(nico().position.distance_to(Vector2(102, 220)) < 2.0 and npc("tess").position.distance_to(Vector2(120, 220)) < 2.0, "closed_walk: in their places")
	check(npc("birdie").position.x > 240.0, "closed_walk: nobody is left in front of them")

func _last_picture() -> void:
	SceneFlow.busy = true            # the credits are another scene of the game: they would take this one away
	await evening("x:150", ["a4_walk_seen"])
	check(await until(func(): return came("a4_shadows_1"), 1500), "last_picture: the first words")
	check(nico().scripted_anim == "sit" and npc("tess").scripted_anim == "sit" and absf(npc("tess").position.y - nico().position.y) < 1.0, "last_picture: they sit, both of them (%s)" % npc("tess").scripted_anim)
	auto_dialogue = false            # somebody who takes his time
	await frames(1500)
	check(Audio.current_music() == "", "last_picture: the song does not start over (%s)" % Audio.current_music())
	auto_dialogue = true
	check(await until(func(): return not nico().calm.is_empty(), 3000), "last_picture: one last input")
	check(not GameState.has_flag("act4_done"), "last_picture: nothing is over yet")
	heard(["a4_shadows_1", "a4_tape", "a4_shadows_2"], "last_picture")
	check(nico().facing == 1 and npc("tess").facing == -1, "last_picture: he looks at her, she looks at the sea")
	await frames(30)
	act("guard", true)
	check(await until(func(): return room().couple != null, 60), "last_picture: GUARD, and he takes her hand")
	act("guard", false)
	await frames(90)
	var seen: Array = shadows().filter(func(s): return s._a > 0.05 and s.who.position.x < 200.0)
	check(seen.size() == 1, "last_picture: their two shadows are one (%d)" % seen.size())
	check(room().camera.zoom.x > 1.6 and npc("dot") == null, "last_picture: close to the two, and nobody looks on (%.2f)" % room().camera.zoom.x)
	check(seen.is_empty() or (seen[0].who.position.x + seen[0].reach < room().cam_x + room().view_width() * 0.5 and seen[0].reach > 150.0), "last_picture: both heads of the shadow are in the picture")
	auto_dialogue = false
	check(await until(func(): return w.dialogue.active, 900), "last_picture: the cards")
	var d := saved()
	check(d.flags.get("act4_done", false) and d.flags.get("game_complete", false), "last_picture: saved as finished before the first card")
	check(d.stage == "epilogue" and d.room == "int_diner" and d.spawn == "south", "last_picture: he will wake up in the diner (%s, %s, %s)" % [d.stage, d.room, d.spawn])
	check(not d.flags.get("a4_wide", false) and "a4_ending" in GameState.notes, "last_picture: tidy")
	check(room().room_id == "bw_gondola" and not nico().visible, "last_picture: the sea behind the cards")
	var rows: Array = dawn().cards()
	check(w.dialogue.lines.size() == rows.size() and rows.size() >= 14, "last_picture: %d cards" % rows.size())
	auto_dialogue = true
	check(await until(func(): return w.top_menu() is RunSummaryMenu, 3000), "last_picture: the numbers of the run")
	check(await until(light, 90), "last_picture: in the light, and a finger can press the button")
	check(rows.all(func(r): return Story.format_text(str(r[2])) in said), "last_picture: every card was shown")
	w.top_menu().close()
	await frames(20)
	check(Story.credits_return == "world" and not Story.busy, "last_picture: then the credits, and back into the world")
	await SceneFlow.fade_in(0.1)     # the credits come out of the dark, and at their end the world is loaded once more
	await close_and_load()
	check(room().room_id == "int_diner" and nico().hp == GameState.max_hp(), "last_picture: in the diner, in good health")
	check(await until(func(): return came("postgame_welcome"), 900), "last_picture: and is welcomed")
	SceneFlow.busy = false

## The dark sheet over everything has gone: it would swallow each touch, whatever menu is open under it.
func light() -> bool:
	return SceneFlow._rect.color.a < 0.01 and SceneFlow._rect.mouse_filter == Control.MOUSE_FILTER_IGNORE

## Whoever has seen it before may leave: one press shows SKIP, the second one takes it.
func _last_skipped() -> void:
	SceneFlow.busy = true
	for later in [false, true]:      # while the picture travels down the street, and in the silence after the tape
		await evening("x:150", ["a4_walk_seen"])
		var d: Node = dawn()
		if later:
			check(await until(func(): return came("a4_tape"), 4000), "last_skipped: the tape")
		else:
			check(await until(func(): return d._skipper != null and room().camera.position.x > 700.0, 1500), "last_skipped: the picture has begun its way")
		await frames(5)
		check(not d._skipper._btn.visible, "last_skipped: nothing lies over the picture")
		act("pause", true)
		await frames(3)
		act("pause", false)
		await frames(3)
		check(d._skipper._btn.visible and not GameState.has_flag("act4_done") and w.top_menu() == null, "last_skipped: the first press shows the button")
		auto_dialogue = false
		act("pause", true)
		await frames(3)
		act("pause", false)
		check(await until(func(): return GameState.has_flag("act4_done"), 150), "last_skipped: the second press ends it")
		check(await until(func(): return w.dialogue.active, 600), "last_skipped: the cards")
		check(room().room_id == "bw_gondola" and w.hud.visible and d._skipper == null and d.valid(room()), "last_skipped: nothing is left behind (%s, %s, %s)" % [room().room_id, w.hud.visible, d._leave])
		check(saved().flags.get("act4_done", false), "last_skipped: saved")
		await frames(400)
		check(room().room_id == "bw_gondola" and not came("a4_ours"), "last_skipped: the picture does not go on behind the cards")
		auto_dialogue = true
		check(await until(func(): return w.top_menu() is RunSummaryMenu, 3000), "last_skipped: the numbers of the run")
		check(await until(light, 90), "last_skipped: in the light, and a finger can press the button")
		w.top_menu().close()
		await frames(20)
	SceneFlow.busy = false

## A wide phone sees the street as far as Mara's truck in the last picture.
func _last_wide() -> void:
	var was: Vector2i = get_tree().root.size
	get_tree().root.size = Vector2i(1170, 540)
	SceneFlow.busy = true
	await evening("x:150", ["a4_walk_seen"])
	check(room().screen_width() > 740.0, "last_wide: a wide picture (%d)" % room().screen_width())
	check(await until(func(): return came("a4_shadows_1"), 1500), "last_wide: the first words")
	var there: Array = room().npcs.filter(func(n): return is_instance_valid(n) and n.npc_id != "tess" and n.position.x > room().cam_left() and n.position.x < room().cam_right())
	check(there.is_empty(), "last_wide: nobody looks on (%s)" % [there.map(func(n): return n.npc_id)])
	get_tree().root.size = was

func _she_takes_his() -> void:
	await start("oq_kettle", "x:700", "a4_date")
	var t: NPC = dawn().person(room(), "tess", Vector2(120, 220), {"facing": -1})
	await put(102, 222)
	dawn().open(room())
	var ticks := [0, false]
	var run := func():
		await dawn()._take_her_hand(room(), nico(), t)
		ticks[1] = true
	run.call()
	await tap("guard", 6)            # a short press is not a hand
	check(not ticks[1], "she_takes_his: it has to be held")
	while not ticks[1] and ticks[0] < 600:
		await frames(1)
		ticks[0] += 1
	check(ticks[0] > 330 and ticks[0] < 380, "she_takes_his: after six seconds (%d ticks)" % ticks[0])
	check(room().couple != null and nico().calm.is_empty() and w.hud.visible, "she_takes_his: hand in hand")

func _closed_cards() -> void:
	SceneFlow.busy = true
	await start("bw_steps", "west", "a4_sunrise", EVENING + ["a4_walk_seen"])
	auto_dialogue = false
	dawn()._ending()
	check(await until(func(): return w.dialogue.active and room().room_id == "bw_gondola", 900), "closed_cards: the first card")
	await close_and_load()
	check(room().room_id == "int_diner" and GameState.stage == "epilogue", "closed_cards: closed there, he is in the diner (%s, %s)" % [room().room_id, GameState.stage])
	check(GameState.has_flag("act4_done") and GameState.has_flag("game_complete"), "closed_cards: the game is won")
	auto_dialogue = true
	said.clear()
	check(await until(func(): return came("a4_welcome"), 900), "closed_cards: Dot says hello")
	check(await quiet_moment(), "closed_cards: and he is free")
	SceneFlow.busy = false

func _table() -> void:
	GameState.reset_new_game()
	var plain: Array = dawn().cards()
	var pairs := {}
	for row in Content.cards:
		if str(row[0]).begins_with("!"):
			pairs[str(row[0]).substr(1)] = str(row[1])
	for f in pairs:
		check(plain.any(func(l): return l[2] == pairs[f]), "table: without %s its other card" % f)
	for f in ["a4_box_benny", "a4_box_odette", "a4_box_henderson", "a4_box_precinct", "a4_box_strand", "a4_box_spoon", "fell_paid"]:
		GameState.set_flag(f)
	var full: Array = dawn().cards()
	check(full.size() == plain.size() + 3, "table: three more for whoever has opened everything (%d, %d)" % [plain.size(), full.size()])
	for f in pairs:
		check(not full.any(func(l): return l[2] == pairs[f]), "table: with %s only one of the two" % f)
	GameState.set_flag("fell_paid", false)
	GameState.set_flag("fell_exposed")
	check(dawn().cards().size() == full.size(), "table: Fell's garden, whichever way it came out")
	for l in full:
		check(l[1] in ["neutral", "happy", "sad", "surprised", "angry"], "table: %s has a mood (%s)" % [l[0], l[1]])
		check(l[0] == "narrator" or Content.character_name(l[0]) != "", "table: %s is somebody" % l[0])
	check(str(full[-1][0]) == "tuck", "table: Mr. Tuck has the last one")
	for l in full + plain:
		var pic := PhotoPile.picture_of(l)
		check(pic != "", "table: %s's card names its photograph" % l[0])
		if PhotoPile.has("tuck_back"):         # drawn: then all of them are
			check(PhotoPile.has(pic), "table: the photograph %s is there" % pic)

## The photographs fall on a pile with the cards, the pile does not grow for ever, and it is gone when the cards are over.
func _photographs() -> void:
	if not PhotoPile.has("tuck_back"):
		check(not PhotoPile.wanted(dawn().cards()), "photographs: none drawn yet, none wanted")
		return
	SceneFlow.busy = true
	await start("oq_kettle", "x:150", "a4_sunrise", EVENING + ["a4_walk_seen"])
	auto_dialogue = false
	dawn()._ending()
	check(await until(func(): return w.dialogue.active, 900), "photographs: the first card")
	var pile: PhotoPile = w.ui_layer.get_children().filter(func(c): return c is PhotoPile)[0]
	check(pile.pile.size() == 1 and pile.pile[0].id == PhotoPile.picture_of(w.dialogue.lines[0]), "photographs: its photograph")
	check(pile.get_index() < w.dialogue.get_index() and pile.get_index() > w.hud.get_index(), "photographs: over the film bars, under the words")
	var rows: int = w.dialogue.lines.size()
	for i in rows - 1:
		w.dialogue.advance_cd = 0.0
		w.dialogue.shown = 9999.0
		w.dialogue._advance()
		await frames(3)
	check(pile.count >= rows - 1 and pile.pile.size() == PhotoPile.KEEP, "photographs: %d fell, %d lie there" % [pile.count, pile.pile.size()])
	check(pile.pile[-1].id == "tuck_back", "photographs: the ticket house is the last")
	auto_dialogue = true
	check(await until(func(): return w.top_menu() is RunSummaryMenu, 1200), "photographs: then the numbers of the run")
	check(not is_instance_valid(pile) and SceneFlow.top_layer().get_child_count() == 1, "photographs: nothing of them is left")
	w.top_menu().close()
	await frames(20)
	SceneFlow.busy = false

func _welcome() -> void:
	said.clear()
	await start("int_diner", "south", "epilogue")
	check(not came("a4_welcome") and not Story.busy, "welcome: not at the door yet")
	act("move_left", true)
	await until(func(): return w.dialogue.active, 200)
	act("move_left", false)
	check(await until(func(): return came("postgame_welcome"), 900), "welcome: two steps in")
	heard(["a4_welcome", "postgame_welcome"], "welcome")
	check(await quiet_moment(), "welcome: he keeps control")
	check(GameState.has_flag("act4_welcomed") and GameState.has_flag("postgame_welcomed"), "welcome: once")
	said.clear()
	await close_and_load()
	await frames(500)
	check(not came("a4_welcome") and not came("postgame_welcome"), "welcome: not a second time")
	await start("int_diner", "south", "epilogue")
	said.clear()
	check(await until(func(): return came("a4_welcome"), 600), "welcome: also for whoever does not move")

func _again() -> void:
	await start("int_diner", "south", "epilogue", ["act4_welcomed", "postgame_welcomed", "a4_walk_seen"])
	for f in flags_until("epilogue"):
		check(GameState.has_flag(f), "again: %s is set" % f)
	GameState.give_key("georgie_ticket")
	GameState.start_new_game_plus()
	var left: Array = GameState.flags.keys().filter(func(f): return GameState.flags[f] and (str(f).begins_with("a4_") or str(f).begins_with("act4") or str(f).begins_with("boss_") or f == "game_complete"))
	check(left.is_empty(), "again: every flag of the act is gone (%s)" % ", ".join(left))
	check(GameState.bosses.is_empty() and not GameState.has_key("georgie_ticket"), "again: and the ticket")
	check(GameState.ng_cycle == 1 and GameState.stage != "epilogue", "again: New Game+ begins at the beginning (%s)" % GameState.stage)
	SaveService.save_game()
	await close_and_load()
	check(room() != null and nico() != null, "again: and can be played")

# ---------------------------------------------------------------- for somebody who sees it the second time
## The first press shows the button, the second one is the button.
func skip() -> void:
	await tap("ui_cancel")
	await tap("ui_cancel")

func _sunrise_skipped() -> void:
	said.clear()
	await start("bw_wheel", "x:1300", "a4_sunrise", DAWN)
	check(await until(func(): return Story.busy and room().cutscene and not SceneFlow.is_black(), 200), "sunrise_skipped: it runs")
	await skip()
	check(await until(func(): return w.dialogue.active, 200), "sunrise_skipped: SKIP leads to the first box")
	check(came("a4_dawn_1") and lamps() == 12, "sunrise_skipped: and not past it")
	check(npc("tess").position.distance_to(Vector2(1262, 276)) < 2.0, "sunrise_skipped: everybody is where the box finds them")
	w.dialogue._end()
	check(await to_street(240), "sunrise_skipped: that one skipped too, and it is evening")
	check(GameState.has_flag("a4_evening") and lamps() == 0 and GameState.key_items.get("georgie_ticket", 0) == 1, "sunrise_skipped: with everything the sunrise leaves behind")
	check(await hands(), "sunrise_skipped: the stick is his")

func _sunrise_hurried() -> void:
	said.clear()
	await start("bw_wheel", "x:1300", "a4_sunrise", DAWN)
	check(await until(func(): return Story.busy and room().cutscene and not SceneFlow.is_black(), 200), "sunrise_hurried: it runs")
	await skip()
	check(await until(func(): return came("a4_dawn_2"), 1500), "sunrise_hurried: the boxes are read")
	var dot_walks := await until(func(): return npc("dot") != null and npc("dot").position.x < 1800.0 and npc("dot").position.x > 1700.0, 600)
	check(dot_walks, "sunrise_hurried: whoever reads on sees the rest at its own pace")
	check(await to_street(), "sunrise_hurried: to the street")
	heard(["a4_dawn_1", "a4_dawn_names", "a4_dawn_2", "a4_dawn_3", "a4_dawn_rights", "a4_dawn_bed"], "sunrise_hurried")

## He opens the menu in the first seconds: Dot waits until it is shut.
func _welcome_busy() -> void:
	said.clear()
	await start("int_diner", "south", "epilogue", ["postgame_welcomed"])
	check(await until(func(): return not Story.busy and not room().cutscene and not SceneFlow.is_black(), 300), "welcome_busy: he has come in")
	w.open_pause()
	await frames(500)
	check(w.top_menu() != null and not w.dialogue.active and not came("a4_welcome"), "welcome_busy: nobody talks into the menu")
	w.close_all_menus()
	get_tree().paused = false
	await frames(5)
	auto_dialogue = false
	w.say("a4_post_juggler")
	await frames(420)
	check(not came("a4_welcome"), "welcome_busy: nor into somebody else's words")
	auto_dialogue = true
	check(await until(func(): return came("a4_welcome"), 900), "welcome_busy: then she says it")
	await quiet_moment()
