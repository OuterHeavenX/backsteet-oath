extends "res://tests/act4_base.gd"
## The date: the arch, the walk through the fair, the photo booth, the dance and the name of the song, the top of the wheel, and
## the record. What the player may do wrong counts as much as what they do right: they skip, walk off, wait, close the game.

const PARTS := ["arch", "beside", "doors", "chat", "fair", "booth", "booth_posed", "booth_later", "booth_waits", "dance", "dance_moves", "dance_short",
	"dance_skipped", "name_again", "gondola", "gondola_hand", "gondola_skipped", "gondola_closed", "off_the_wheel", "record", "evening", "all_the_way"]
const ARCH := ["a4_arch_done"]
const DateThings := preload("res://scripts/act4/date_things.gd")
const BOOTH := ["a4_arch_done", "a4_booth_done"]
const BOTTLES := ["a4_arch_done", "a4_booth_done", "a4_bottles_done"]
const DANCED := ["a4_arch_done", "a4_booth_done", "a4_bottles_done", "a4_dance_done", "a4_name_seen"]

var said: Array = []         # every bubble that was up, in order
var read: Array = []         # every caption

## As frames(), but it writes down the bubbles and the captions.
func watch(cond: Callable, max_frames: int) -> int:
	for i in max_frames:
		if cond.call():
			return i
		await frames(1)
		note()
	return -1

func note() -> void:
	if room() == null:
		return
	for b in room().bubbles:
		if is_instance_valid(b) and not b.is_queued_for_deletion() and not b._label.text.replace("\n", " ") in said:
			said.append(b._label.text.replace("\n", " "))
	if w.hud.caption_box and w.hud.caption_box.get_child_count() > 0:
		var l: Label = w.hud.caption_box.get_child(w.hud.caption_box.get_child_count() - 1)
		if not l.text in read:
			read.append(l.text)

func heard(id: String, tell := false) -> bool:
	for row in Content.bubbles.get(id, []):
		if not Story.format_text(str(row[1])) in said:
			if tell:
				print("NOTE not heard: ", row, " of ", said.slice(-8))
			return false
	return true

## Waits for the question of a scene. (While boxes are tapped away nobody sees it: it is answered in the same tick.)
func asked(max_frames: int) -> bool:
	auto_dialogue = false
	var yes := await watch(func(): return w.dialogue.choosing, max_frames) >= 0
	auto_dialogue = true
	return yes

func tess() -> NPC:
	return npc("tess")

func date() -> Node:
	return Act4.parts["date"]

func press_cancel() -> void:
	act("ui_cancel", true)
	await frames(2)
	act("ui_cancel", false)
	await frames(2)

## In a wordless stretch the first press only shows the button.
func skip() -> void:
	var s: Node = date()._skipper
	if s and is_instance_valid(s) and s.quiet and not w.dialogue.active and not s._btn.visible:
		await press_cancel()
		check(s._btn.visible, "the first press shows SKIP")
	await press_cancel()

func ready_again(what: String) -> void:
	check(nico().control_enabled and not room().cutscene and not Story.busy, "%s: Nico can walk again" % what)
	check(nico().visible and tess() != null and tess().visible, "%s: both can be seen" % what)
	check(room().cam_focus < 0.0, "%s: the camera is free" % what)
	check(nico().modulate == Color.WHITE or not GameState.has_flag("a4_dance_done"), "%s: the light is off him" % what)
	check(absf(nico().lean) < 0.01 and (tess() == null or absf(tess().lean) < 0.01), "%s: nobody leans" % what)

# ---------------------------------------------------------------- 1. the arch
func _arch() -> void:
	await start("bw_steps", "west", "a4_date")
	var t := tess()
	check(t != null and t.char_id == "tess_fair" and t.facing == 1, "arch: she stands there with her back to him")
	act("move_right", true)
	var back := true
	await until(func(): return Story.busy, 1500)
	for i in 100:
		await frames(1)
		if not w.dialogue.active:
			back = back and tess().facing == 1
	act("move_right", false)
	check(back, "arch: she does not hear him")
	check(await quiet_moment(2400), "arch: comes to an end")
	check(GameState.has_flag("a4_arch_done"), "arch: the flag is set")
	check(tess().position.x < nico().position.x, "arch: she has gone ahead of him")
	check(tess().facing == -1, "arch: she goes west")
	ready_again("arch")
	await frames(5)
	check(nico().calm.get("speed", 0.0) > 0.0, "arch: he strolls from here on")
	check(await walk(1262), "arch: he can walk east")
	act("move_right", true)
	await frames(90)
	act("move_right", false)
	check(room().room_id == "bw_steps", "arch: Kettle Street waits")
	await close_and_load()
	check(GameState.has_flag("a4_arch_done") and tess() != null and tess().mode == "beside", "arch: she is beside him after loading")
	# from the street, or by bus
	await start("bw_steps", "east", "a4_date")
	check(await until(func(): return w.dialogue.active, 1500) and nico().position.x > tess().position.x, "arch: also from the other side")
	check(tess().facing == -1, "arch: with her back to him there too")
	check(await quiet_moment(2400) and tess().position.x < nico().position.x, "arch: and she leads the way")
	ready_again("arch from the street")
	# every box skipped at once
	await start("bw_steps", "x:860", "a4_date")
	auto_dialogue = false
	act("move_right", true)
	await until(func(): return w.dialogue.active, 900)
	act("move_right", false)
	await skip()
	check(await quiet_moment(900) and GameState.has_flag("a4_arch_done"), "arch: can be skipped")
	ready_again("arch skipped")

# ---------------------------------------------------------------- 2. beside him
func _beside() -> void:
	await start("bw_midway", "east", "a4_date", BOOTH)
	for r in date().FAIR:
		GameState.set_flag(r[0])
	var t := tess()
	check(t != null and t.mode == "beside", "beside: she comes in with him")
	await frames(30)
	var far := 0.0
	var slides := 0
	act("move_left", true)
	for i in 420:
		await frames(1)
		if i > 60:
			far = maxf(far, absf(t.position.x - nico().position.x))
	check(far < 40.0, "beside: she keeps up with him (%.0f)" % far)
	check(t.facing == -1, "beside: she looks where she goes")
	act("move_left", false)
	await frames(60)
	check(t.vel.length() < 4.0 and nico().vel.length() < 4.0, "beside: she stops when he stops")
	check(t.facing == (1 if nico().position.x > t.position.x else -1), "beside: and looks at him")
	# he turns round: she turns too and does not run round him
	var side := signf(t.position.x - nico().position.x)
	act("move_right", true)
	await frames(90)
	check(signf(t.position.x - nico().position.x) == side, "beside: she stays on her side of him")
	check(t.facing == 1, "beside: she has turned round with him")
	act("move_right", false)
	# up and down, and into a corner
	act("move_down", true)
	await frames(120)
	act("move_down", false)
	await frames(30)
	check(absf(t.position.y - nico().position.y) < 16.0, "beside: up and down as well")
	# he runs into nobody: things and doors come before her
	await put(1235, 240)
	await frames(60)
	var c: Dictionary = room().find_context(nico())
	check(c.get("node") != t or c.is_empty(), "beside: the pond is offered before her")
	await put(1310, 300)
	await frames(90)
	c = room().find_context(nico())
	check(c.get("node") == t, "beside: where nothing else is he can speak to her")
	# teleported far away she is there again soon
	await put(700, 300)
	await frames(200)
	check(absf(t.position.x - nico().position.x) < 45.0, "beside: she finds him wherever he is")
	# nothing but strolling
	await tap("punch")
	await tap("jump")
	check(nico().state in ["idle", "walk"], "beside: nobody punches on a date")

func _doors() -> void:
	await start("bw_midway", "x:760", "a4_date", BOOTH)
	await put(760, 226)
	var r := room()
	act("move_up", true)
	await until(func(): return room() != r, 300)
	act("move_up", false)
	await quiet_moment(600)
	check(room().room_id == "int_taffy" and tess() == null, "doors: she waits outside")
	r = room()
	w.change_room("bw_midway", "door:taffy")
	await until(func(): return room() != r and room() != null, 600)
	await quiet_moment(600)
	check(tess() != null and absf(tess().position.x - nico().position.x) < 40.0, "doors: and is there when he comes out")
	r = room()
	await put(40, 300)
	act("move_left", true)
	await until(func(): return room() != r and room() != null, 600)
	act("move_left", false)
	await quiet_moment(600)
	check(room().room_id == "bw_carousel" and tess() != null and tess().mode == "beside", "doors: she comes into the hall with him")
	# somewhere else he is himself, and she is not there
	r = room()
	w.change_room("oq_kettle", "west")
	await until(func(): return room() != r and room() != null, 600)
	await quiet_moment(900)
	await frames(20)
	check(nico().calm.is_empty() and (tess() == null or tess().mode != "beside"), "doors: on Kettle Street he can fight")
	# out of the date she is not a companion any more
	await start("bw_midway", "east", "a4_fair")
	check(tess() == null or tess().mode != "beside", "doors: not before the date")
	check(nico().calm.is_empty(), "doors: before the date he walks as always")

## Who speaks to her on the way hears what comes next, and she walks on beside him afterwards.
func _chat() -> void:
	for row in [["bw_midway", "east", ARCH, "a4_chat_tess_booth"], ["bw_midway", "x:1100", BOOTH, "a4_chat_tess_bottles"],
			["bw_midway", "x:300", BOTTLES, "a4_chat_tess_organ"], ["bw_wheel", "x:900", DANCED, "a4_chat_tess_wheel"]]:
		await start(row[0], row[1], "a4_date", row[2])
		for r in date().FAIR:
			GameState.set_flag(r[0])
		await frames(40)
		auto_dialogue = false
		room().talk_to(tess())
		await frames(10)
		check(w.dialogue.active and str(w.dialogue.lines[0][2]) == str(Content.lines(row[3])[0][2]), "chat: %s" % row[3])
		auto_dialogue = true
		check(await quiet_moment(600), "chat: ends")
		await walk(nico().position.x + (100.0 if nico().position.x < 1000.0 else -100.0))
		check(tess().mode == "beside" and absf(tess().position.x - nico().position.x) < 45.0, "chat: she walks on with him")

func _fair() -> void:
	await start("bw_midway", "east", "a4_date", BOOTH)
	said = []
	act("move_left", true)
	await watch(func(): return nico().position.x < 640.0, 2400)
	act("move_left", false)
	var still := [0]
	await watch(func():
		still[0] = 0 if date()._fair_on else still[0] + 1
		return still[0] > 5, 1200)
	for r in date().FAIR:
		if r[0] == "a4_fair_waffles":
			check(not GameState.has_flag(r[0]), "fair: the walrus comes later")
			continue
		check(GameState.has_flag(r[0]), "fair: %s was talked about on the way" % r[0])
		check(heard(r[0], true), "fair: all of %s was heard" % r[0])
	var n := said.size()
	said = []
	await walk(1240)
	await frames(300)
	note()
	check(said.is_empty(), "fair: each only once")
	check(n >= 12, "fair: %d bubbles" % n)
	await start("bw_midway", "x:300", "a4_date", BOTTLES)
	said = []
	await frames(20)
	check(nico().rest_pose == "hold_prize", "fair: he holds the walrus")
	act("move_left", true)
	await watch(func(): return nico().position.x < 110.0, 900)
	act("move_left", false)
	await watch(func(): return heard("a4_fair_waffles"), 700)
	check(heard("a4_fair_waffles"), "fair: like a parcel")

# ---------------------------------------------------------------- 3. the photo booth
func _booth() -> void:
	await start("bw_midway", "x:1520", "a4_date", ARCH)
	said = []
	act("move_left", true)
	check(await asked(1500), "booth: the booth asks")
	act("move_left", false)
	check(nico().position.y <= 250.0 and tess().position.y <= 250.0, "booth: they stand above the box with the answers (%.0f, %.0f)" % [nico().position.y, tess().position.y])
	check(await watch(func(): return GameState.has_flag("a4_booth_done"), 600) >= 0, "booth: in they go")
	await watch(func(): return not room().cutscene, 600)
	check(not nico().visible and not tess().visible, "booth: behind the curtain")
	check(Story.busy and nico().calm.has("keys"), "booth: the buttons are poses")
	# first picture a flex, third a boot, the others nothing
	await tap("punch")
	await watch(func(): return GameState.stats.get("a4_photo", "") != "llll" or room().cutscene, 1200)
	check(await quiet_done(1800), "booth: comes to an end")
	var ph: String = GameState.stats.get("a4_photo", "")
	check(ph.length() == 4 and "l" in ph, "booth: four pictures, %s" % ph)
	check("photo_strip" in GameState.gear, "booth: the strip is his")
	check(heard("a4_booth_in") and heard("a4_booth_mid"), "booth: they were heard")
	ready_again("booth")
	await close_and_load()
	check(GameState.stats.get("a4_photo", "") == ph, "booth: the strip is saved")

func quiet_done(n: int) -> bool:
	return await watch(func(): return not Story.busy and not room().cutscene and not w.dialogue.active, n) >= 0

func _booth_posed() -> void:
	await start("bw_midway", "x:1500", "a4_date", ARCH)
	act("move_left", true)
	check(await asked(1500), "the booth asks")
	act("move_left", false)
	await until(func(): return GameState.has_flag("a4_booth_done") and not room().cutscene, 900)
	var keys := ["punch", "kick", "jump", "punch"]
	var i := 0
	while not room().cutscene and i < 60:
		await tap(keys[mini(i / 6, 3)])
		await frames(9)
		i += 1
	check(await quiet_done(1800), "booth_posed: comes to an end")
	var ph: String = GameState.stats.get("a4_photo", "")
	check(ph.length() == 4 and not "l" in ph, "booth_posed: four poses (%s)" % ph)
	ready_again("booth_posed")
	# skipped: he looks at her in all of them
	await start("bw_midway", "x:1440", "a4_date", ARCH)
	act("move_left", true)
	check(await asked(1500), "the booth asks")
	act("move_left", false)
	await until(func(): return GameState.has_flag("a4_booth_done") and not room().cutscene, 900)
	await tap("kick")
	date()._skipper.pressed.emit()
	check(await quiet_done(900), "booth_posed: SKIP leads out")
	check(GameState.stats.get("a4_photo", "") == "llll" and "photo_strip" in GameState.gear, "booth_posed: skipped, he looks at her")
	ready_again("booth skipped")

func _booth_later() -> void:
	answer = 1
	await start("bw_midway", "x:1480", "a4_date", ARCH)
	act("move_left", true)
	check(await asked(1500), "the booth asks")
	await quiet_moment(600)
	check(not GameState.has_flag("a4_booth_done"), "booth_later: not now")
	ready_again("booth_later")
	await until(func(): return nico().position.x < 1190.0, 900)
	act("move_left", false)
	await frames(60)
	check(tess().position.x > 1360.0, "booth_later: she stays at the booth (%.0f)" % tess().position.x)
	answer = 0
	act("move_right", true)
	check(await asked(900), "booth_later: asked again when he comes back")
	act("move_right", false)
	check(await until(func(): return GameState.has_flag("a4_booth_done"), 900), "booth_later: now")
	date()._skipper.pressed.emit()
	check(await quiet_done(2400), "booth_later: comes to an end")

func _booth_waits() -> void:
	# he comes from the other side: nobody is asked at the far end of the Midway
	await start("bw_midway", "west", "a4_date", ARCH)
	await frames(120)
	check(not Story.busy, "booth_waits: nothing happens at the west end")
	answer = 1
	act("move_right", true)
	check(await asked(2400), "booth_waits: asked at the booth")
	act("move_right", false)
	await quiet_moment(600)
	answer = 0
	check(absf(nico().position.x - 1390.0) < 60.0, "booth_waits: he is beside it")
	check(await asked(1100), "booth_waits: and again after a while")
	await until(func(): return GameState.has_flag("a4_booth_done"), 600)
	date()._skipper.pressed.emit()
	await quiet_done(2400)
	# ACTION on the booth: afterwards it is only something to look at
	check(await use("booth"), "booth_waits: afterwards a look")

# ---------------------------------------------------------------- 4. the dance, 5. the name
func to_the_floor() -> void:
	said = []
	read = []
	await start("bw_carousel", "x:760", "a4_date", BOTTLES)
	check(npc("birdie") != null and absf(npc("birdie").position.x - 880.0) < 2.0, "dance: Birdie is at the organ")
	act("move_left", true)
	check(await asked(1200), "dance: he is asked")
	act("move_left", false)
	check(nico().position.y <= 252.0 and tess().position.y <= 254.0 and room().cam_level < 0.0, "dance: they stand above the box with the answers (%.0f, %.0f)" % [nico().position.y, tess().position.y])
	var guests: Array = room().npcs.filter(func(g): return is_instance_valid(g) and g.npc_id.begins_with("guest_"))
	var lines := {}
	for g in guests:
		lines[int(g.position.y)] = true
	check(guests.size() >= 12 and lines.size() >= 6, "dance: people stand about, not in a row (%d of them in %d depths)" % [guests.size(), lines.size()])
	check(guests.filter(func(g): return g.rest_pose == "dance").size() == 2, "dance: two couples dance already")
	check(date()._boxed != null and nico().rest_pose != "hold_prize", "dance: the walrus has a seat")

func after_the_name(what: String) -> void:
	check(GameState.has_flag("a4_dance_done") and GameState.has_flag("a4_name_seen"), "%s: danced, and it has a name" % what)
	check(int(GameState.key_items.get("organ_roll", 0)) == 1 and "ride_token" in GameState.gear, "%s: the roll and the token" % what)
	check("a4_song" in GameState.notes, "%s: the song is written down" % what)
	ready_again(what)
	check(room().arena == Vector2.ZERO, "%s: the floor is open" % what)
	check(room().couple == null and tess().mode == "beside", "%s: they walk side by side again" % what)
	await frames(10)
	check(nico().rest_pose == "hold_prize", "%s: the walrus is under his arm again" % what)

## The clock of the dance goes with the song that is heard, also after the picture stood still for a moment.
func _song_clock() -> void:
	var s: RefCounted = preload("res://scripts/act4/our_song.gd").new()
	var real := [0.0]
	s.ear = func(): return real[0]
	var bars := 0
	for i in 1200:
		real[0] = i / 60.0 + (0.0 if i < 300 else 0.8)      # at 5 s the tablet stumbles for 0.8 s
		bars += 1 if s.tick() else 0
		if i == 290:
			check(absf(s.at - real[0]) < 0.05, "clock: with the song (%.2f, %.2f)" % [s.at, real[0]])
	check(absf(s.at - real[0]) < 0.1, "clock: with it again after a stumble (%.2f, %.2f)" % [s.at, real[0]])
	check(bars == int(s.at / s.BAR) + 1, "clock: and no bar is left out (%d)" % bars)
	s.ear = func(): return -1.0
	var was: float = s.at
	for i in 60:
		s.tick()
	check(absf(s.at - was - 1.0) < 0.01, "clock: without sound it counts the ticks")

func _dance() -> void:
	await to_the_floor()
	var t0 := 0
	check(await watch(func(): return not room().cutscene and Story.busy, 900) >= 0, "dance: the light waits")
	# he does nothing at all: she fetches him, and they dance
	await frames(5)
	check(date()._skipper._btn.offset_top > 40.0, "dance: SKIP does not lie over the objective (%.0f)" % date()._skipper._btn.offset_top)
	check(await watch(func(): return heard("a4_dance_fetch"), 700) >= 0, "dance: she fetches him")
	check(await watch(func(): return not nico().control_enabled and Story.busy, 400) >= 0, "dance: she has him")
	var x0 := INF
	var x1 := -INF
	var n := 0
	var laughs := 0             # ticks in which she laughs, and he stands still beside her and not in front of her
	var pushing := false
	var dark := 0.0             # how far the light has ever been from the two
	var last := nico().position
	while not GameState.has_flag("a4_dance_done") and n < 4200:
		await frames(1)
		note()
		n += 1
		x0 = minf(x0, tess().position.x)
		x1 = maxf(x1, tess().position.x)
		if n > 60 and room().couple != null:
			for c in room().get_children():
				if c is DateThings.Spot and c.want > 0.0:
					dark = maxf(dark, c.position.distance_to(room().couple.position))
		var now: bool = tess().scripted_anim == "laugh" and room().couple == null
		if now != pushing:
			pushing = now
			act("move_right", pushing)                    # whoever is still pushing the stick does not walk out of it
		if now and nico().position.distance_to(last) < 1.0 and absf(nico().position.x - tess().position.x) > 9.0 and nico().position.distance_to(tess().position) < 40.0:
			laughs += 1
		last = nico().position
	act("move_right", false)
	check(GameState.has_flag("a4_dance_done"), "dance: standing about is also a dance (%d ticks)" % n)
	check(n > 2400 and n < 3600, "dance: it lasts as long as the song (%d ticks)" % n)
	check(dark < 14.0, "dance: the light stays on them (%.1f away at most)" % dark)
	check(laughs > 60, "dance: she laughs, and he stays (%d ticks)" % laughs)
	check(x0 < 450.0 and x1 > 670.0, "dance: across the whole floor (%.0f to %.0f)" % [x0, x1])
	for id in ["a4_dance_feet", "a4_dance_terrible", "a4_dance_west", "a4_dance_guy"]:
		check(heard(id), "dance: %s" % id)
	check(not heard("a4_dance_dip") and not heard("a4_dance_twirl"), "dance: nothing about moves nobody made")
	check(read.size() >= 3, "dance: the words of the song (%s)" % str(read))
	_song_clock()
	check("Walk me ...., where the street runs out," in read and not "Walk me west, where the street runs out," in read, "dance: he hears it as he has always heard it")
	check(date()._bulbs.lit() == 12, "dance: all the bulbs in the end")
	check(await watch(func(): return GameState.has_flag("a4_name_seen") and not Story.busy, 4200) >= 0, "dance: goes on into the name")
	check(heard("a4_name_birdie") and heard("a4_name_token"), "dance: what Birdie has to say")
	await after_the_name("dance")
	check(await until(func(): return npc("guest_4") == null, 1500), "dance: people climb on the ride")
	check(npc("guest_3") != null and npc("guest_3").scripted_anim == "" and absf(npc("guest_3").lean) < 0.01, "dance: and one couple dances on")

func _dance_moves() -> void:
	await to_the_floor()
	await watch(func(): return not room().cutscene and Story.busy, 900)
	act("move_left", true)
	check(await watch(func(): return not nico().control_enabled, 420) >= 0, "dance_moves: he walks into the light")
	act("move_left", false)
	# the pause menu: the song and the two of them stand still
	await frames(120)
	get_tree().paused = true
	await frames(2)
	var was: Vector2 = tess().position
	await frames(90)
	check(tess().position == was and not nico().control_enabled, "dance_moves: a pause is a pause")
	get_tree().paused = false
	var before: int = date()._bulbs.lit()
	var n := 0
	while not GameState.has_flag("a4_dance_done") and n < 4200:
		if n % 110 == 0 and n < 1500:
			await tap(["punch", "jump", "kick"][(n / 110) % 3])
		if n == 700:
			act("move_left", true)
		if n == 900:
			act("move_left", false)
			act("move_right", true)
		if n == 1100:
			act("move_right", false)
			check(date()._bulbs.lit() > before + 3, "dance_moves: each lights a row (%d)" % date()._bulbs.lit())
		await frames(1)
		note()
		n += 1
	check(heard("a4_dance_dip") and heard("a4_dance_twirl"), "dance_moves: she has noticed")
	check(await watch(func(): return GameState.has_flag("a4_name_seen") and not Story.busy, 4200) >= 0, "dance_moves: to the end")
	await after_the_name("dance_moves")

func _dance_short() -> void:
	answer = 1
	await to_the_floor()
	await watch(func(): return not room().cutscene and Story.busy, 1200)
	check(heard("a4_dance_dont"), "dance_short: she has seen him")
	var n := await watch(func(): return GameState.has_flag("a4_dance_done"), 3000)
	check(n > 600 and n < 2100, "dance_short: is shorter (%d ticks)" % n)
	check(heard("a4_dance_west", true) and heard("a4_dance_guy", true) and heard("a4_dance_guy") and not heard("a4_dance_feet"), "dance_short: only the last words")
	check(await watch(func(): return GameState.has_flag("a4_name_seen") and not Story.busy, 4200) >= 0, "dance_short: to the end")
	await after_the_name("dance_short")

func _dance_skipped() -> void:
	await to_the_floor()
	await watch(func(): return not room().cutscene and Story.busy, 900)
	await frames(30)
	auto_dialogue = false
	date()._skipper.pressed.emit()
	check(await until(func(): return GameState.has_flag("a4_dance_done"), 300), "dance_skipped: SKIP ends the dance")
	await until(func(): return w.dialogue.active, 900)
	await skip()
	check(await quiet_moment(900), "dance_skipped: the second SKIP ends all of it")
	await after_the_name("dance_skipped")
	# in the middle of the figure of eight
	auto_dialogue = true
	await to_the_floor()
	await until(func(): return not room().cutscene and Story.busy, 900)
	act("move_left", true)
	await until(func(): return not nico().control_enabled, 420)
	act("move_left", false)
	await frames(300)
	await tap("jump")
	await frames(8)
	date()._skipper.pressed.emit()
	check(await until(func(): return GameState.has_flag("a4_name_seen") and not Story.busy, 3600), "dance_skipped: also out of a twirl")
	await after_the_name("dance_skipped in the middle")

func _name_again() -> void:
	await to_the_floor()
	await until(func(): return not room().cutscene and Story.busy, 900)
	date()._skipper.pressed.emit()
	await until(func(): return w.dialogue.active and GameState.has_flag("a4_dance_done"), 1200)
	await close_and_load()
	check(room().room_id == "bw_carousel" and GameState.has_flag("a4_dance_done"), "name_again: the dance is not danced twice")
	check(await until(func(): return GameState.has_flag("a4_name_seen") and not Story.busy, 4200), "name_again: but the words come again")
	await after_the_name("name_again")
	await close_and_load()
	await frames(30)
	check(not Story.busy and tess() != null, "name_again: and then never more")

# ---------------------------------------------------------------- 6. the top of the wheel
func at_the_top(flags: Array = [], opts: Dictionary = {}) -> void:
	said = []
	read = []
	await start("bw_wheel", "x:1500", "a4_date", DANCED + flags, opts)
	check(tess() != null and tess().mode == "beside", "gondola: she is on Wheel Pier with him")
	w.change_room("bw_gondola", "x:480")
	await until(func(): return room() != null and room().room_id == "bw_gondola", 600)

func in_the_morning(what: String) -> void:
	check(room() != null and room().room_id == "bw_midway", "%s: down on the Midway" % what)
	check(GameState.stage == "a4_sunrise" and GameState.has_flag("a4_date_done") and not GameState.has_flag("a4_wide"), "%s: four in the morning" % what)
	check(not Story.busy and nico().control_enabled and nico().visible, "%s: Nico can walk" % what)
	check(nico().calm.is_empty() and nico().rest_pose == "" and not w.hud.hush, "%s: as always" % what)
	check(tess() == null or tess().mode != "beside", "%s: the date is over" % what)

func _gondola() -> void:
	await at_the_top()
	var a := nico()
	var apart: float = tess().position.x - a.position.x
	check(a.scripted_anim == "sit" and tess().scripted_anim == "sit" and absf(apart - 34.0) < 3.0, "gondola: both sit from the first picture on, close enough for a hand (%.1f)" % apart)
	check(is_instance_valid(date()._boxed) and date()._boxed.position.x > tess().position.x + 20.0, "gondola: the walrus has her other side")
	var wide := 0
	var n := 0
	var held := 0               # ticks in which the two of them are one picture, hand in hand
	var near := 0.0             # how close the picture from the sea comes to the one gondola
	while n < 9000 and (room() == null or room().room_id == "bw_gondola"):
		await frames(1)
		note()
		n += 1
		if room() and room().couple != null and room().couple.scripted_anim.begins_with("hands"):
			held += 1
		if GameState.has_flag("a4_wide"):
			wide += 1
			near = maxf(near, room().camera.zoom.x)
	check(heard("a4_gondola_hand"), "gondola: she takes his hand herself")
	check(held > 600, "gondola: from then on nobody lets go (%d ticks)" % held)
	check(near > 1.8, "gondola: the picture goes up to the two in the top gondola (%.2f)" % near)
	check(wide > 900 and wide < 1300, "gondola: the picture from the sea (%d ticks)" % wide)
	for row in Content.captions.a4_gondola_song + Content.captions.a4_gondola_below:
		check(str(row[1]) in read, "gondola: %s" % row[1])
	check(await until(func(): return room() != null and not Story.busy and not SceneFlow.is_black(), 900), "gondola: comes to an end (%d ticks)" % n)
	in_the_morning("gondola")
	await close_and_load()
	check(GameState.stage == "a4_sunrise" and room().room_id == "bw_midway", "gondola: the morning is saved")

func _gondola_hand() -> void:
	await at_the_top(["-tess_roof_done"], {"relaxed": true})
	check(await watch(func(): return room().get_children().any(func(c): return c.has_signal("done")), 3000) >= 0, "gondola_hand: a hand is offered")
	act("guard", true)
	await frames(26)
	act("guard", false)
	check(await until(func(): return room().couple != null and room().couple.scripted_anim == "hands_his", 60), "gondola_hand: he takes it, in a picture of the two")
	await watch(func(): return w.dialogue.active, 600)
	check(not heard("a4_gondola_hand"), "gondola_hand: he took hers, nobody says anything")
	check(await until(func(): return room() != null and room().room_id == "bw_midway" and not Story.busy, 9000), "gondola_hand: to the end")
	in_the_morning("gondola_hand")

func _gondola_skipped() -> void:
	await at_the_top([], {"ng": 1})
	auto_dialogue = false
	await frames(60)
	await skip()
	await until(func(): return w.dialogue.active, 600)
	await skip()
	check(await until(func(): return room() != null and room().room_id == "bw_midway" and not Story.busy and not SceneFlow.is_black(), 1500), "gondola_skipped: twice SKIP and the night is over")
	in_the_morning("gondola_skipped")
	# box by box: every wordless stretch still leads on
	await at_the_top()
	auto_dialogue = false
	for i in 400:
		if room() == null or room().room_id != "bw_gondola":
			break
		if w.dialogue.active:
			await frames(6)
			w.dialogue._advance()
			await frames(2)
			w.dialogue._advance()
		else:
			date()._skips = mini(date()._skips, 1)
			await frames(20)
	check(await until(func(): return room() != null and room().room_id == "bw_midway" and not Story.busy, 9000), "gondola_skipped: box by box")
	in_the_morning("box by box")

func _gondola_closed() -> void:
	await at_the_top()
	await until(func(): return w.dialogue.active, 2400)
	await frames(60)
	await close_and_load()
	# (whoever wakes up in the gondola is in the scene again after a few ticks: what counts is what has been saved)
	var now := GameState.to_dict()
	SaveService.load_game(SaveService.current_slot)
	check(room() != null and GameState.stage == "a4_date" and not GameState.has_flag("a4_date_done"), "gondola_closed: nothing is lost (%s, %s)" % [GameState.room, GameState.stage])
	GameState.from_dict(now)
	if room().room_id != "bw_gondola":
		w.change_room("bw_gondola", "x:480")
		await until(func(): return room() != null and room().room_id == "bw_gondola", 600)
	await frames(30)
	date()._skips = 2
	check(await until(func(): return room() != null and room().room_id == "bw_midway" and not Story.busy, 9000), "gondola_closed: the wheel turns once more")
	in_the_morning("gondola_closed")

func _off_the_wheel() -> void:
	await start("bw_gondola", "x:480", "a4_sunrise")
	check(await until(func(): return room() != null and room().room_id == "bw_midway" and not Story.busy, 900), "off_the_wheel: nobody stays up there")
	in_the_morning("off_the_wheel")

# ---------------------------------------------------------------- after the act
func _record() -> void:
	await start("int_records", "south", "epilogue", ["act4_welcomed", "calls_told"])
	if npc("tess") == null:
		room().spawn_npc("tess", "tess", Vector2(300, 240), {"mode": "idle"})
	check(await talk("tess"), "record: she speaks to him")
	check(Story.busy and npc("tess").scripted_anim == "offer", "record: she holds it out")
	check(await quiet_moment(1200), "record: comes to an end")
	check("the_record" in GameState.gear, "record: the record is his")
	check(nico().control_enabled and not Story.busy, "record: he can go")
	auto_dialogue = false                    # she may have something else to say by now (Harold's jobs), but not this
	Act4.talk(room(), npc("tess"))
	await frames(90)
	check(not w.dialogue.active or w.dialogue.lines[0][2] != Content.lines("a4_record")[0][2], "record: only once")
	w.dialogue._end()
	auto_dialogue = true

# ---------------------------------------------------------------- the whole evening, on foot
func _evening() -> void:
	await start("bw_steps", "west", "a4_date")
	check(await walk(960) or GameState.has_flag("a4_arch_done"), "evening: to the arch")
	check(await until(func(): return GameState.has_flag("a4_arch_done") and not Story.busy, 2400), "evening: the arch")
	act("move_left", true)
	await until(func(): return room() != null and room().room_id == "bw_midway", 2400)
	check(await until(func(): return GameState.has_flag("a4_booth_done") and not Story.busy, 4200), "evening: the booth")
	await until(func(): return nico().position.x < 470.0, 2400)
	GameState.set_flag("a4_bottles_done")            # Milk Bottle Alley has a suite of its own
	await until(func(): return room() != null and room().room_id == "bw_carousel", 2400)
	check(await until(func(): return GameState.has_flag("a4_name_seen") and not Story.busy, 7200), "evening: the dance")
	await until(func(): return room() != null and room().room_id == "bw_wheel", 2400)
	act("move_left", false)
	check(room().room_id == "bw_wheel" and tess() != null, "evening: Wheel Pier")
	await walk(1500)
	await put(1500, 226)
	act("move_up", true)
	await until(func(): return room() != null and room().room_id == "bw_gondola", 600)
	act("move_up", false)
	check(await until(func(): return room() != null and room().room_id == "bw_midway" and not Story.busy, 9000), "evening: the wheel")
	in_the_morning("evening")

## Whoever simply walks on from the booth to the bottles hears all three, the last one to its end.
func _all_the_way() -> void:
	await start("bw_midway", "x:1370", "a4_date", ["a4_arch_done", "a4_booth_done", "a4_fair_gate", "a4_fair_dodgems"])
	await quiet_moment()
	var seen := []
	act("move_left", true)
	for i in 2400:
		await frames(1)
		for b in room().bubbles:
			if is_instance_valid(b) and not b._label.text in seen:
				seen.append(b._label.text)
		if GameState.has_flag("a4_bottles_done"):
			break
	act("move_left", false)
	check(GameState.has_flag("a4_bottles_done"), "all_the_way: Cousin Gabby asks")
	for id in ["a4_fair_ducks", "a4_fair_harold", "a4_fair_taffy"]:
		for r in Content.bubbles[id]:
			check(CallBubble.broken(Story.format_text(str(r[1]))) in seen, "all_the_way: %s, '%s'" % [id, r[1]])
