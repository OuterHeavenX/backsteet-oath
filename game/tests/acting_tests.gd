extends Node
## Acting: people stand at ease and talk with their hands in conversations, the poses made for scenes, the pictures of
## two people together, and that a skipped scene leaves nobody in a pose, invisible or missing.
## Run: godot --headless --fixed-fps 60 res://tests/acting_tests.tscn

var w: Node
var fails := 0
var passes := 0

func check(c: bool, n: String) -> void:
	if c:
		passes += 1
	else:
		fails += 1
		print("FAIL: ", n)

func act(a: String, on: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = a
	ev.pressed = on
	ev.strength = 1.0 if on else 0.0
	Input.parse_input_event(ev)

func press(a: String) -> void:
	act(a, true)
	await frames(1)
	act(a, false)

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		if w and is_instance_valid(w) and w.room and w.room.player:
			w.room.player.hp = w.room.player.max_hp
			GameState.hp = GameState.max_hp()

func until(cond: Callable, max_frames: int = 600) -> bool:
	var i := 0
	while i < max_frames:
		if cond.call():
			return true
		await frames(1)
		i += 1
	return cond.call()

func room() -> Room:
	return w.room

func start_world(setup: Callable) -> void:
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	for a in ["move_left", "move_right", "move_up", "move_down", "punch", "kick", "guard", "interact", "run", "jump", "ui_accept", "ui_cancel"]:
		act(a, false)
	get_tree().paused = false
	GameState.reset_new_game()
	Story.busy = false
	setup.call()
	w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().create_timer(1.0).timeout
	await frames(10)

func at(id: String, spawn: String, flags: Array, stage: String, keys: Array = []) -> Callable:
	return func():
		for f in flags:
			GameState.set_flag(f)
			if f.begins_with("boss_"):
				GameState.bosses[f.substr(5)] = true
		for k in keys:
			GameState.give_key(k)
		GameState.stage = stage
		GameState.room = id
		GameState.spawn = spawn

const PAST_DUKE := ["intro_seen", "intro_done", "tutor_v2", "met_mara", "tess_met", "boss_duke", "tess_list_done"]

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Audio.unlocked = true
	Settings.show_hints = true
	Settings.difficulty = "normal"
	var only := OS.get_environment("ONLY")      # one test alone, by its name: ONLY=second_phase
	if only != "":
		await call("test_" + only)
		print("ACTING TESTS: %d passed, %d failed" % [passes, fails])
		get_tree().quit(fails)
		return
	test_sheets()
	test_scene_anims()
	await test_conversation()
	await test_framing()
	await test_bubbles()
	await test_messages_wait()
	await test_locked_edge()
	await test_tips_leave()
	await test_beaten_bosses()
	await test_fight()
	await test_speakers()
	await test_poses()
	await test_couple()
	await test_notes()
	await test_loose_ends()
	await test_skips()
	await test_second_phase()
	await test_arrest()
	await test_six_fifteen()
	await test_price()
	await test_first_acts()
	await test_last_look()
	await test_no_way_back()
	await test_won_too_late()
	await test_won_and_gone()
	await test_on_the_spot()
	await test_after_the_blow()
	await test_side_jobs_gone()
	print("ACTING TESTS: %d passed, %d failed" % [passes, fails])
	get_tree().quit(fails)

# ---------------------------------------------------------------- sheets
func _all_sheets() -> Array:
	var out: Array = []
	for f in ResourceLoader.list_directory("res://assets/sprites/chars/"):
		if str(f).ends_with(".png"):
			out.append(str(f).trim_suffix(".png"))
	return out

func test_sheets() -> void:
	var ids := _all_sheets()
	check(ids.size() > 70, "the character sheets are listed (%d)" % ids.size())
	for id in ids:
		if id == "biscuit" or id.begins_with("pair_"):
			continue
		var s := SpriteLib.character(id)
		check(s.anims.has("stand"), "%s has a relaxed stand" % id)
		if not s.anims.has("stand"):
			continue
		# the hand hangs down in a relaxed stand; a guard holds it up by the chin (a tall man's hangs higher)
		var hand: Vector2 = s.hand[int(s.anims.stand.frames[0])][0]
		check(hand.y > minf(-26.0, s.height * -0.42), "%s: the relaxed stand has its hands down (%.1f)" % [id, hand.y])
		check(SpriteLib.anim_def(s, "no_such_pose") == s.anims.idle, "%s: an unknown animation falls back to idle" % id)
		check(SpriteLib.anim_def(s, "sit").frames.size() > 0 and SpriteLib.anim_def(s, "lean") != s.anims.idle or s.anims.stand == s.anims.idle,
			"%s: a pose it does not have falls back to standing at ease" % id)
	var dog := SpriteLib.character("biscuit")
	check(not dog.anims.has("stand") and SpriteLib.anim_def(dog, "stand") == dog.anims.idle, "Biscuit stands like a dog")

## The poses made for quiet scenes (tools/art2/chars/README.md) and who has them.
const EVERYDAY := ["stand", "sit", "sit_talk", "wave", "cheer", "phone"]
const LOVERS := ["lean", "lean_on", "laugh", "shy", "look_up", "point_up", "stroll", "hold_hand", "hold_hand_back",
	"stroll_hold", "stroll_hold_back", "offer", "hold_prize", "slump"]

func test_scene_anims() -> void:
	for id in ["nico", "tess", "mara", "eli", "dot", "kiki", "benny"]:
		var s := SpriteLib.character(id)
		var want: Array = EVERYDAY.duplicate()
		if id in ["nico", "tess"]:
			want.append_array(LOVERS)
		if id == "tess":
			want.append_array(["headphones", "kneel_fix"])
		for a in want:
			check(s.anims.has(a), "%s has %s" % [id, a])
			if not s.anims.has(a):
				continue
			var ad: Dictionary = s.anims[a]
			var drawn := {}
			for f in ad.frames:
				drawn[f] = true
				if f < 0 or f >= s.rects.size():
					check(false, "%s %s: frame %d is in the sheet" % [id, a, f])
			check(drawn.size() >= 3 and ad.loop and ad.fps >= 4.0 and ad.fps <= 10.0, "%s %s is animated (%d pictures, %.0f fps)" % [id, a, drawn.size(), ad.fps])
			check(ad.loop_from < ad.frames.size(), "%s %s comes back to one of its own steps" % [id, a])
			check((ad.stride > 0.0) == a.begins_with("stroll"), "%s %s: only a stroll covers ground" % [id, a])
			for f in ad.frames:
				# everything stays on the ground point: something touches the floor in every picture
				var bottom: float = s.offs[f].y + s.rects[f].size.y
				if bottom < 0.0 or bottom > 12.0:
					check(false, "%s %s: feet on the ground (%.0f)" % [id, a, bottom])
					break
		# the talk frame still sets the height, and whoever sits is a good deal smaller
		check(absf(s.offs[int(s.anims.talk.frames[0])].y * s.scale + s.height) < 1.1, "%s: the first talk frame sets the height" % id)
		var sit: int = s.anims.sit.frames[0]
		check(-s.offs[sit].y * s.scale < s.height - 3.0, "%s is lower sitting than standing" % id)

# ---------------------------------------------------------------- the picture during a conversation
## Where a height of the street is on the screen.
func on_screen_y(y: float) -> float:
	var c := room().camera
	return (y - c.position.y) * c.zoom.y + get_viewport().get_visible_rect().size.y * 0.5

func test_framing() -> void:
	await start_world(at("oq_kettle", "x:900", PAST_DUKE, "market"))
	var p := room().player
	var box: DialogueBox = w.dialogue
	var before := room().camera.position.y
	for y in [300.0, 260.0]:
		p.position = Vector2(900, y)
		p.last_pos = p.position
		w.say_lines([["nico", "neutral", "He stands where the text box is going to be, at the very front of the street."], ["dot", "happy", "And she is somewhere else."]])
		await frames(100)
		var top := box.panel.get_global_rect().position.y
		if y < 290.0:
			check(on_screen_y(y) <= top + 1.0, "his feet are above the box (%.0f, box from %.0f)" % [on_screen_y(y), top])
		check(on_screen_y(y - 24.0) < top - 12.0, "whoever talks is seen above the box (%.0f, box from %.0f)" % [on_screen_y(y - 24.0), top])
		check(on_screen_y(Room.PICTURE_END) >= Room.VIEW_H - 0.5, "and nothing beyond the picture (%.1f)" % on_screen_y(Room.PICTURE_END))
		for side in 2:
			await frames(4)
			var r := box.panel.get_global_rect()
			var f := box.portrait_frame.get_global_rect()
			check(r.size.x <= DialogueBox.WIDTH + 0.5 and r.position.x >= 0.0 and r.end.x <= 640.0, "the box fits on the narrowest screen (%.0f to %.0f)" % [r.position.x, r.end.x])
			check(box.portrait_frame.visible and f.position.x >= r.position.x and f.end.x <= r.end.x, "and so does the bust (%.0f to %.0f)" % [f.position.x, f.end.x])
			check((f.position.x < 320.0) == (box.speaker == "nico"), "on the side of %s" % box.speaker)
			box.advance_cd = 0.0
			box.shown = 9999.0
			box._advance()
		await frames(120)
	check(not box.active and absf(room().camera.position.y - before) < 1.0, "afterwards the street is where it was (%.1f, %.1f)" % [room().camera.position.y, before])
	room().set_cutscene(true)
	p.position = Vector2(900, 318)
	w.say_lines([["nico", "neutral", "In a scene the black bar hides the end of the picture."]])
	await frames(130)
	var over := box.panel.get_global_rect().position.y
	check(on_screen_y(318.0) <= over + 1.0, "with black bars even the front of the street is seen (%.0f, box from %.0f)" % [on_screen_y(318.0), over])
	check(on_screen_y(Room.PICTURE_END) >= Room.VIEW_H - w.hud.bar_h() - 0.5, "and the bar covers the end of the picture")
	box._end()
	room().set_cutscene(false)
	w.dialogue.ask(["dot", "neutral", "A question with long answers?"], ["The longest answer anybody in this town has ever given to a simple question", "No."])
	await frames(5)
	check(box.panel.get_global_rect().size.x <= DialogueBox.WIDTH + 0.5, "answers do not push the box over the edge (%.0f)" % box.panel.get_global_rect().size.x)
	box._choose(1)
	# a blow at the end of the street must not show what lies behind the picture
	p.position = Vector2(room().width - 30.0, 300)
	await frames(90)
	room().cam_kick = Vector2(6, 0)
	await frames(1)
	check(room().camera.position.x + room().view_width() * 0.5 <= room().width + 0.1, "a kick at the end of the street stays inside it (%.1f)" % (room().camera.position.x + room().view_width() * 0.5))
	# nor may the view, when it widens again after a fight there
	var foe: Enemy = room().spawn_enemy("dogs_brawler", p.position + Vector2(-60, 0), {})
	foe.hold = true
	await frames(120)
	var near := room().camera.zoom.x
	room().remove_actor(foe)
	var beyond := 0.0
	for i in 500:
		await frames(1)
		beyond = maxf(beyond, room().camera.position.x + room().view_width() * 0.5 - room().width)
	check(near > room().camera.zoom.x + 0.05 and beyond <= 0.1, "nor does the view look out of it after a fight there (zoom %.2f to %.2f, %.1f units beyond)" % [near, room().camera.zoom.x, beyond])

## Words over people's heads: whoever speaks later speaks above, and nobody speaks from behind a boss's bar.
func test_bubbles() -> void:
	await start_world(at("oq_kettle", "x:900", PAST_DUKE, "market"))
	var r := room()
	var p := r.player
	p.position = Vector2(900, 300)
	p.last_pos = p.position
	var said := ["No wires, folks!", "Watch my left!", "Hold still for the picture, all of you, please!"]
	for i in 3:
		var n := r.spawn_npc("townb", "townb", Vector2(880 + i * 14, 296 + i * 3), {"mode": "idle", "talk": false})
		r.call_out(n, said[i], 3.0)
		await frames(6)
	await frames(30)
	var up: Array = r.bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion())
	check(up.size() == 3, "three people speak at once (%d)" % up.size())
	for i in up.size():
		for k in range(i + 1, up.size()):
			check(not up[i].rect().intersects(up[k].rect()), "bubble %d leaves bubble %d readable (%s, %s)" % [k, i, up[i].rect(), up[k].rect()])
	if up.size() == 3:
		check(up[2].rect().position.y < up[0].rect().position.y, "the last one to speak is at the top")
	w.hud.boss_box.visible = true
	r.call_from(Vector2(900, 352), "Barrel, Auntie!", 2.0)
	await frames(4)
	var b = r.bubbles.back()
	var c := r.camera
	var low: float = (b.position.y + 5.0 - c.position.y) * c.zoom.y + get_viewport().get_visible_rect().size.y * 0.5
	check(low <= w.hud.boss_box.get_global_rect().position.y, "a voice from the front stays above the boss bar (%.0f, bar from %.0f)" % [low, w.hud.boss_box.get_global_rect().position.y])
	w.hud.boss_box.visible = false
	w.hud.toast("A message at the top of the picture.")
	w.hud.toast("And a second one under it.")
	await frames(20)
	r.call_from(Vector2(r.cam_x, 60.0), "Up here, sir!", 2.0)
	await frames(4)
	b = r.bubbles.back()
	var notes := 0.0
	for note in w.hud.toast_box.get_children():
		notes = maxf(notes, note.get_global_rect().end.y)
	var head: float = (b.position.y - b.box.y - c.position.y) * c.zoom.y + get_viewport().get_visible_rect().size.y * 0.5
	check(notes > 40.0 and head >= notes, "a voice from above is read under the messages (%.0f, messages to %.0f)" % [head, notes])
	for old in w.hud.toast_box.get_children() + r.bubbles:
		old.free()
	r.bubbles.clear()
	w.hud.show_card("Mr. Pettibone", "Lost Umbrellas")
	await frames(24)
	var tall := r.spawn_npc("townb", "townb", Vector2(r.cam_left() + 120.0, r.walk_top + 4.0), {"mode": "idle", "talk": false})
	tall.overhead = 26.0                      # something hangs over his head already (the watch of an inspector)
	r.call_out(tall, "Forty-one black ones, and not one of them is yours, sir.", 3.0)
	await frames(6)
	b = r.bubbles.back()
	var edge: float = w.hud.card.get_global_rect().position.y + w.hud.card_edge()
	head = b.get_global_transform_with_canvas().origin.y - b.box.y * b.get_global_transform_with_canvas().get_scale().y
	check(w.hud.card_t > 0.0 and b.who == tall and head >= edge, "words under a name card hang below it (%.0f, card to %.0f)" % [head, edge])
	await until(func(): return w.hud.card_t <= 0.0, 200)
	var still: float = b.position.y if is_instance_valid(b) else INF
	await frames(10)
	check(is_instance_valid(b) and absf(b.position.y - still) < 1.0, "and do not jump up when it has gone")

## A message, the LEVEL UP card and a new objective do not lie over somebody who is talking: they come when he has finished.
func test_messages_wait() -> void:
	await start_world(at("oq_kettle", "x:900", PAST_DUKE, "market"))
	var h: Control = w.hud
	var shown := func() -> Array: return h.toast_box.find_children("*", "Label", true, false).map(func(l): return l.text)
	for p in h.toast_box.get_children():
		p.free()
	w.toast("Before the talk, long ago.")
	await frames(100)
	w.toast("Just before the talk.")
	w._on_leveled(9, {"hp": 6})
	await frames(5)
	check(shown.call().size() == 2 and h.levelup.visible, "with nobody talking both are shown at once")
	w.say_lines([["dot", "neutral", "Hush, everybody. I am talking."], ["dot", "neutral", "Still talking."]])
	await frames(4)
	w.toast("In the middle of the talk.")
	await frames(30)
	check(shown.call().is_empty() and not h.levelup.visible, "nothing lies over the talk (%s)" % ", ".join(shown.call()))
	w.dialogue.close()
	await frames(6)
	check(shown.call() == ["Just before the talk.", "In the middle of the talk."], "afterwards what nobody has read is shown (%s)" % ", ".join(shown.call()))
	check(h.levelup.visible, "and so is the LEVEL UP card")
	# many at once: every one of them has its time on the screen
	await frames(300)
	w.say_lines([["dot", "neutral", "I have a lot for you."]])
	await frames(4)
	for i in 5:
		w.toast("Thing %d." % i)
	w.dialogue.close()
	var seen := {}
	for i in 500:
		await frames(1)
		for t in shown.call():
			seen[t] = int(seen.get(t, 0)) + 1
	check(seen.size() == 5 and seen.values().all(func(n): return n > 100), "five messages after a talk, and all of them can be read (%s)" % seen)
	room().set_cutscene(true)
	h.levelup.visible = false
	w._on_leveled(10, {"hp": 6})
	await frames(70)
	check(not h.levelup.visible, "no card during a scene")
	h.set_timer("1:20", "Kitchen phone: DELIVERIES, on the plaza.")
	await frames(20)
	check(h.timer_sub.get_global_rect().end.y <= h.bar_top.get_global_rect().end.y + 1.0, "both lines of the clock stand in the black bar (%.0f, %.0f)" % [h.timer_sub.get_global_rect().end.y, h.bar_top.get_global_rect().end.y])
	h.set_timer("")
	room().set_cutscene(false)
	await frames(6)
	check(h.levelup.visible, "it comes when Nico can move again")

## A fight holds Nico a step inside the street: walking against that edge, he is told why, once.
func test_locked_edge() -> void:
	await start_world(at("oq_brickrow", "x:300", PAST_DUKE, "market"))
	var h: Control = w.hud
	var said := func() -> int: return h.toast_box.get_children().filter(func(p): return p.has_meta("said") and p.get_meta("said")[0] == "The street is not receiving.").size()
	var r := room()
	r.lock_exits(true, "The street is not receiving.")
	r.player.position = Vector2(60, 300)
	act("move_left", true)
	await frames(24)
	check(said.call() == 0 and room() == r, "nothing is said on the way there")
	await until(func(): return said.call() > 0, 200)
	check(said.call() == 1 and r.player.position.x > 6.0, "at the edge it is (x %.0f)" % r.player.position.x)
	await frames(150)
	check(said.call() <= 1 and h.toast_box.get_children().filter(func(p): return p.has_meta("born") and h._clock - p.get_meta("born") < 1.5).is_empty(), "and not again at once")
	act("move_left", false)
	r.lock_exits(false)
	await frames(10)
	act("move_left", true)
	check(await until(func(): return room() != r and is_instance_valid(room()), 300), "afterwards the way is open")
	act("move_left", false)

## What the screen says about the bottle, and for how long.
func test_tips_leave() -> void:
	await start_world(at("oq_chainlot", "x:300", PAST_DUKE, "market"))
	var t: Tutor = w.tutor
	for id in Tutor.ORDER:
		GameState.flags["tip_" + id] = Tutor.DONE
	GameState.flags["tip_throw"] = Tutor.ARMED
	var r := room()
	r.spawn_weapon_pickup("pipe", r.player.position + Vector2(40, 0), 5, 0.0)
	await frames(8)
	check(t.shown == "throw" and t.current_text().begins_with("Pick things up") and not t.current_text().contains("bottle"), "a pipe is not a bottle (%s)" % t.current_text())
	r.spawn_weapon_pickup("bottle", r.player.position + Vector2(60, 0), 1, 0.0)
	await frames(4)
	check(t.current_text().contains("the bottle"), "a bottle is one (%s)" % t.current_text())
	await frames(int(Tutor.ENOUGH_SECONDS * 60.0) + 60)
	check(t.shown == "" and t.state("throw") == Tutor.SKIPPED, "whoever does not want to throw is left in peace after a while")

## A beaten boss speaks from the ground, with Nico standing before him, and both can be seen.
func test_beaten_bosses() -> void:
	for row in [["oq_chainlot", "chain_dogs", ["intro_seen", "intro_done", "tutor_v2", "met_mara", "tess_met", "duke_intro_seen"], 1, "beaten"],
			["cm_pier", "pikes", ["intro_seen", "intro_done", "tutor_v2", "met_mara", "tess_met", "tess_list_done", "boss_duke", "pikes_intro_seen"], 2, "one_knee"]]:
		await start_world(at(row[0], "x:500", row[2], row[1]))
		var r := room()
		for wv in r.enc.get("waves", []):
			r.waves_done[wv.id] = true
		r.active_waves.clear()
		r.wave_queue.clear()
		for a in r.actors.duplicate():
			if a is Enemy:
				r.remove_actor(a)
		Story.start_boss(r, r.enc.boss)
		var bosses := func() -> Array: return r.actors.filter(func(a): return a is Boss and is_instance_valid(a))
		check(await until(func(): return bosses.call().size() == row[3] and not w.dialogue.active and not r.cutscene, 900), "%s: the fight" % row[0])
		for b in bosses.call():
			b.hp = 1
			b.position.x = r.width - 50.0
			b.min_hp = 0
			b.take_damage_and_react(r.hazard_actor, {"knockdown": true, "kb": 60}, 50.0, 1, false)
		check(await until(func(): return w.dialogue.active, 900), "%s: they speak" % row[0])
		await frames(100)
		var p := r.player
		var near := 999.0
		for b in bosses.call():
			near = minf(near, absf(b.position.x - p.position.x))
			check(b.scripted_anim == row[4], "%s: %s speaks from the ground (%s)" % [row[0], b.boss_id, b.scripted_anim])
			check(b.position.x > r.cam_left() + 14.0 and b.position.x < r.cam_right() - 14.0, "%s: %s is in the picture" % [row[0], b.boss_id])
			check(not b.weapon_spr.visible or b.weapon_spr.self_modulate.a == 0.0, "%s: %s is not seen holding a weapon" % [row[0], b.boss_id])
		check(near > 30.0 and near < 70.0, "%s: Nico stands before them (%.0f)" % [row[0], near])
		check(p.position.x > r.cam_left() + 14.0 and p.position.x < r.cam_right() - 14.0, "%s: and is in the picture" % row[0])

# ---------------------------------------------------------------- conversations
func test_conversation() -> void:
	await start_world(at("int_records", "south", PAST_DUKE, "market"))
	var p := room().player
	var t := room().find_npc("tess")
	check(t != null, "Tess is in her shop")
	await frames(3)
	check(t.anim == "lean_on", "a shopkeeper leans on her counter when nobody fights (%s)" % t.anim)
	check(p.anim == "idle", "Nico keeps his guard while walking around (%s)" % p.anim)
	w.say_lines([["nico", "neutral", "A line that is long enough to be typed for quite a few frames, and then some more of it so that the gesture has time to go round at least once before the end."],
		["tess", "angry", "And an answer that is also long enough to be typed for quite a few frames."],
		["narrator", "neutral", "The needle finds the groove and neither of them says anything for a while."]])
	await frames(4)
	check(w.dialogue.speaker == "nico" and w.dialogue.is_talking(), "the box knows who speaks")
	check(room().speaking_actor() == p and p.anim == "talk", "Nico talks with his hands while his line is typed (%s)" % p.anim)
	check(t.anim == "lean_on", "Tess listens")
	var seen := {}
	for i in 60:
		await frames(1)
		seen[p.anim_frame] = true
	check(seen.size() >= 3, "the gesture moves (%d different frames)" % seen.size())
	w.dialogue.advance_cd = 0.0
	await press("ui_accept")          # shows the rest of the line at once
	await frames(3)
	check(not w.dialogue.is_talking() and w.dialogue.active, "the line is complete")
	check(p.anim == "stand" and room().speaking_actor() == null, "and rests once it is complete (%s)" % p.anim)
	w.dialogue.advance_cd = 0.0
	await press("ui_accept")
	await frames(4)
	check(w.dialogue.speaker == "tess" and t.anim == "talk" and p.anim == "stand", "then Tess talks and Nico listens")
	check(room().talk_pace() > 1.0, "an angry line makes her hands quicker")
	w.dialogue.advance_cd = 0.0
	w.dialogue._advance()
	w.dialogue.advance_cd = 0.0
	w.dialogue._advance()
	await frames(4)
	check(w.dialogue.speaker == "narrator" and t.anim == "lean_on" and p.anim == "stand", "nobody talks over the narrator")
	await press("ui_cancel")
	await frames(3)
	check(not w.dialogue.active and p.anim == "idle", "after the conversation Nico has his guard back (%s)" % p.anim)
	check(w.dialogue.speaker == "", "nobody speaks when the box is closed")
	# a question: the whole text is there at once, the speaker still moves for a moment
	w.ask(["tess", "neutral", "Do you want to hear the rest of it?"], ["Yes", "No"])
	await frames(4)
	check(t.anim == "talk", "a question is asked with a gesture (%s)" % t.anim)
	await until(func(): return not w.dialogue.is_talking(), 240)
	await frames(2)
	check(w.dialogue.choosing and t.anim == "lean_on", "and then she waits for the answer (%s)" % t.anim)
	w.dialogue._choose(0)
	await frames(2)

func test_fight() -> void:
	await start_world(at("oq_kettle", "door:diner", PAST_DUKE, "market"))
	var r := room()
	var p := r.player
	for a in r.actors.duplicate():
		if a != p and a is NPC:
			r.remove_npc(a)
	r.set_cutscene(true)
	p.position = Vector2(500, 290)
	var ally := r.spawn_enemy("tess", Vector2(460, 280), {"ally": true})
	var foe := r.spawn_enemy("dogs_brawler", Vector2(640, 290), {})
	var town := r.spawn_npc("marv", "marv", Vector2(420, 250), {"mode": "cower", "talk": false})
	var dog := r.spawn_npc("biscuit", "biscuit", Vector2(440, 300), {"mode": "idle", "talk": false})
	await frames(4)
	for a in [p, ally, foe]:
		check(a.anim == "stand", "%s stands at ease in a scene (%s)" % [a.char_id, a.anim])
	check(town.anim == "cower", "somebody who cowers goes on cowering (%s)" % town.anim)
	check(dog.anim == "idle", "Biscuit is not made to stand like a person (%s)" % dog.anim)
	ally.scripted_anim = "victory"
	await frames(2)
	check(ally.anim == "victory", "a scripted pose wins over the relaxed stand")
	ally.scripted_anim = ""
	foe.state = "walk"
	await frames(2)
	check(foe.anim == "stand", "somebody frozen in mid-stride does not walk on the spot (%s)" % foe.anim)
	p.set_state("guard")
	await frames(1)
	p._update_visual()
	check(p.anim == "guard", "a raised guard stays a guard (%s)" % p.anim)
	p.set_state("idle")
	foe.state = "idle"
	await frames(2)
	r.set_cutscene(false)
	await frames(1)
	await get_tree().physics_frame
	for a in [p, ally, foe]:
		check(a.anim != "stand" and a.anim != "talk", "%s is ready to fight on the first tick (%s)" % [a.char_id, a.anim])
	# in a fight the neighbours' fighting sheets put their guard up again
	var mara := r.spawn_npc("mara", "mara", Vector2(380, 240), {"mode": "idle", "talk": false})
	await frames(3)
	check(mara.anim == "idle", "Mara has her fists up while there is a fight on (%s)" % mara.anim)
	r.remove_actor(foe)
	await frames(3)
	check(mara.anim == "stand", "and lowers them when it is over (%s)" % mara.anim)
	# a taunt that a scene cuts short
	var foe2 := r.spawn_enemy("dogs_brawler", Vector2(640, 290), {})
	foe2.taunt_t = 40
	foe2.scripted_anim = "victory"
	r.set_cutscene(true)
	await frames(3)
	check(foe2.anim == "stand", "a taunt does not go on through a conversation (%s)" % foe2.anim)
	r.remove_actor(foe2)
	# walking off: feet move, and they do not leave backwards
	r.set_cutscene(false)
	mara.position = p.position + Vector2(-30, 0)
	Story._walk_off(r, mara, Vector2(p.position.x - 200.0, mara.position.y))
	await frames(6)
	check(mara.anim == "walk" and mara.facing == -1 and mara.vis_facing == -1, "someone leaving walks, and looks where they go (%s %d)" % [mara.anim, mara.vis_facing])
	check(await until(func(): return r.find_npc("mara") == null, 400), "and is gone at the end")

func test_speakers() -> void:
	await start_world(at("oq_kettle", "door:diner", PAST_DUKE, "market"))
	var r := room()
	r.set_cutscene(true)
	r.player.position = Vector2(500, 290)
	r._update_camera(true)
	var far := r.spawn_enemy("dogs_brawler", Vector2(r.width - 40, 290), {})
	var near := r.spawn_enemy("dogs_flanker", Vector2(560, 290), {})
	var mott := r.spawn_enemy("sergeant", Vector2(600, 260), {})
	var jett := r.spawn_enemy("jett_cm", Vector2(420, 260), {})
	var t := r.spawn_npc("tess", "tess", Vector2(470, 250), {"mode": "idle", "talk": false})
	await frames(3)
	check(r.actor_for("nico") == r.player, "nico is the player")
	check(r.actor_for("tess") == t, "an NPC by id")
	check(r.actor_for("tess_radio") == t, "Tess's radio voice is Tess when she is in the room")
	check(r.actor_for("mott") == mott, "Sergeant Mott by his enemy id")
	check(r.actor_for("jett") == jett, "Jett of the Canal Walk is Jett")
	check(r.actor_for("dogs") == near and near != far, "a gang's line goes to one of them on screen")
	check(r.actor_for("saints") == null and r.actor_for("narrator") == null and r.actor_for("") == null, "nobody for a voice that is not here")
	w.dialogue.play([["dogs", "angry", "A line that is long enough to be typed for quite a few frames."]])
	await frames(4)
	check(near.anim == "talk" and far.anim == "stand", "one Chain Dog talks, the other one listens (%s, %s)" % [near.anim, far.anim])
	w.dialogue._end()
	await frames(2)

# ---------------------------------------------------------------- poses
func test_poses() -> void:
	await start_world(at("int_records", "south", PAST_DUKE, "market"))
	var r := room()
	var p := r.player
	var t := r.find_npc("tess")
	r.set_cutscene(true)
	t.scripted_anim = "sit"
	await frames(3)
	check(t.anim == "sit", "Tess sits (%s)" % t.anim)
	w.say_lines([["tess", "neutral", "A line that is long enough to be typed for quite a few frames while she is sitting down."],
		["nico", "neutral", "And an answer that is also long enough to be typed for quite a few frames."]])
	await frames(4)
	check(t.anim == "sit_talk", "whoever sits and speaks talks sitting (%s)" % t.anim)
	w.dialogue.advance_cd = 0.0
	w.dialogue._advance()
	await frames(2)
	check(t.anim == "sit", "and sits still again at the end of the line (%s)" % t.anim)
	await press("ui_cancel")
	await frames(2)
	r.set_cutscene(true)
	# the way into a pose plays once
	p.scripted_anim = "wave"
	await frames(2)
	var first := p.anim_frame
	var again := 0
	for i in 200:
		await frames(1)
		if i > 20 and p.anim_frame == 0:
			again += 1
	check(p.anim == "wave" and first == 0 and again == 0, "a wave raises the arm once and then only the hand moves (%d %d)" % [first, again])
	# strolling keeps step with the ground, and a stroller who stops stands
	p.scripted_anim = "stroll"
	p.position = Vector2(200, 280)
	await frames(8)
	check(p.anim == "stand", "a stroller who is not moving stands (%s)" % p.anim)
	var used := {}
	p.frozen = true
	for i in 90:
		p.position.x += 0.7
		await frames(1)
		used[p.anim_frame] = true
	check(p.anim == "stroll" and used.size() == 8, "and strolls while moving (%s, %d steps)" % [p.anim, used.size()])
	p.frozen = false
	p.scripted_anim = "stroll_hold"
	await frames(10)
	check(p.anim == "hold_hand", "a couple that stops keeps holding hands (%s)" % p.anim)
	p.scripted_anim = "no_such_pose"
	await frames(2)
	check(SpriteLib.anim_def(p.sheet, p.anim) == p.sheet.anims.idle and p.body.visible, "a pose nobody has drawn shows the idle, not a hole")
	p.scripted_anim = ""
	t.scripted_anim = ""
	r.set_cutscene(false)
	await frames(2)
	# two people standing about do not blink in step
	var a := r.spawn_npc("mara", "mara", Vector2(300, 260), {"mode": "idle", "talk": false})
	var b := r.spawn_npc("eli", "eli", Vector2(325, 260), {"mode": "idle", "talk": false})
	await frames(3)
	check(a.anim == "stand" and b.anim == "stand" and absf(a.loop_t - b.loop_t) > 0.5, "neighbours do not breathe in step")

# ---------------------------------------------------------------- two people in one picture
func test_couple() -> void:
	await start_world(at("oq_roof", "south", PAST_DUKE, "market"))
	var r := room()
	var p := r.player
	var t := r.spawn_npc("tess", "tess", Vector2(322, 290), {"mode": "idle", "talk": false, "facing": -1})
	p.position = Vector2(300, 290)
	r.set_cutscene(true)
	var c := r.pair_start("nico", "tess", "dance")
	check(c != null and c.char_id == "pair_nico_tess" and not c.visible and p.visible, "they first step together")
	await frames(12)
	check(c.visible and not p.visible and not t.visible and c.anim == "dance", "then one picture stands in for the two")
	check(c.position == Vector2(311, 290) and c.visual.scale.x > 0.0 and c.shadow.visible, "half-way between them, with a shadow")
	var lt: Color = r.light_at(c.position)
	check((c.mat.get_shader_parameter("light_tint") as Vector3).is_equal_approx(Vector3(lt.r, lt.g, lt.b)), "in the light of the room")
	check(absf(p.position.x - 302.8) < 0.1 and absf(t.position.x - 319.2) < 0.1 and p.facing == 1 and t.facing == -1, "the unseen two are where the picture shows them (%.1f %.1f)" % [p.position.x, t.position.x])
	check(r.pair_start("nico", "tess", "kiss") == c, "the same couple goes on to something else")
	await frames(2)
	check(c.anim == "kiss" and absf(t.position.x - p.position.x - 19.2) < 0.1, "a kiss (%s)" % c.anim)
	c.position += Vector2(40, 10)
	await frames(2)
	check(absf((p.position.x + t.position.x) * 0.5 - 351.0) < 0.1 and p.position.y == 300.0, "the two go where the couple goes")
	r.pair_end()
	check(r.couple == null and p.visible and t.visible, "both are back at once")
	await frames(12)
	check(not is_instance_valid(c) and absf(p.position.x - 340.0) < 0.1 and absf(t.position.x - 362.0) < 0.1, "and as far apart as before (%.1f %.1f)" % [p.position.x, t.position.x])
	# mirrored, and with the names the other way round
	p.position = Vector2(340, 290)
	t.position = Vector2(318, 290)
	c = r.pair_start("tess", "nico", "hug")
	await frames(12)
	check(c != null and c.one == p and c.visual.scale.x < 0.0 and p.position.x > t.position.x and p.facing == -1 and t.facing == 1, "Nico on the right: the picture is mirrored")
	r.pair_start("nico", "tess", "shoulder")
	await frames(2)
	check(c.visual.scale.x > 0.0 and p.position.x > t.position.x and p.facing == 1 and t.facing == 1, "on a bench he keeps his side and both look the same way")
	r.set_cutscene(false)
	await frames(2)
	check(r.couple == null and p.visible and t.visible and not is_instance_valid(c), "the end of the scene brings them back")
	# begun while the player has control: a conversation in between does not part them
	c = r.pair_start("nico", "tess", "dance")
	await frames(12)
	r.set_cutscene(true)
	r.set_cutscene(false)
	check(c != null and r.couple == c and c.visible, "a dance the player takes part in outlives a conversation")
	r.act_end()
	check(r.couple == null and p.visible and t.visible, "until act_end")
	# whoever walks away or leaves the room lets go
	r.set_cutscene(true)
	c = r.pair_start("nico", "tess", "forehead")
	await frames(12)
	r.walk_to(t, Vector2(430, 290))
	check(r.couple == null and p.visible and t.visible, "whoever is told to walk lets go")
	await until(func(): return not t.get_meta("cutscene_active", false), 300)
	c = await r.pair_meet("nico", "tess", "hug")
	await frames(12)
	check(c != null and c.visible and absf(c.position.x - (p.position.x + t.position.x) * 0.5) < 0.1, "they walk up to each other")
	r.remove_npc(t)
	check(r.couple == null and p.visible, "Nico is back when Tess leaves the room")
	check(r.pair_start("nico", "tess", "dance") == null and p.visible, "no couple without her")
	var m := r.spawn_npc("mara", "mara", Vector2(320, 290), {"mode": "idle", "talk": false})
	check(r.pair_start("nico", "mara", "dance") == null and p.visible and m.visible, "nobody disappears for a picture that has not been drawn")
	r.set_cutscene(false)

# ---------------------------------------------------------------- acting notes in a line of dialogue
func _face() -> int:
	var at: AtlasTexture = w.dialogue.portrait.texture
	return int(at.region.position.x / at.region.size.x)

func _next_line() -> void:
	w.dialogue.shown = w.dialogue.full_text.length()
	w.dialogue.advance_cd = 0.0
	w.dialogue._advance()
	await frames(2)

func test_notes() -> void:
	await start_world(at("int_records", "south", PAST_DUKE, "market"))
	var r := room()
	var p := r.player
	var t := r.find_npc("tess")
	var text := "A line that is long enough to be typed for quite a few frames."
	await frames(2)
	check(t.anim == "lean_on" and t.scripted_anim == "", "Tess leans on her counter when nothing is going on (%s)" % t.anim)
	w.say_lines([["tess", "tender", text, {"act": {"tess": "laugh", "nico": ["sit", "-tess"]}}], ["nico", "neutral", text],
		["tess", "neutral", text, {"act": {"nico+tess": "hug"}, "hold": 1.0}], ["mara", "tender", text]])
	await frames(3)
	check(t.anim == "laugh" and p.anim == "sit" and p.facing == -1, "a line's notes: she laughs, he sits with his back to her (%s, %s, %d)" % [t.anim, p.anim, p.facing])
	check(_face() == 5, "the tender face (%d)" % _face())
	await _next_line()
	check(t.anim == "lean_on" and p.anim == "sit_talk", "a gesture ends with its line, a pose stays (%s, %s)" % [t.anim, p.anim])
	await _next_line()
	check(r.couple != null, "two names with a plus are a couple")
	await _next_line()
	check(_face() == 1, "whoever has no tender face looks happy (%d)" % _face())
	await press("ui_cancel")
	await frames(3)
	_tidy("a skipped conversation")
	check(DialogueBox._acting(["a", "b", "c"]).is_empty() and DialogueBox._acting(["a", "b", "c", {"hold": 1.0}]).is_empty(), "lines without notes")
	# the notes in the data name people and poses that exist
	var seen := 0
	for id in Content.dialogue:
		for l in Content.dialogue[id]:
			var notes := DialogueBox._acting(l)
			seen += notes.size()
			for who in notes:
				var pose := str(notes[who][0] if notes[who] is Array else notes[who])
				var ids: PackedStringArray = str(who).split("+")
				var s := SpriteLib.character("pair_" + "_".join(ids) if ids.size() == 2 else ids[0])
				if pose != "" and not s.anims.has(pose):
					check(false, "%s: nobody has drawn %s for %s" % [id, pose, who])
	check(seen > 40, "acting notes in dialogue.json (%d)" % seen)

# ---------------------------------------------------------------- what a scene can stumble over
func test_loose_ends() -> void:
	await start_world(at("oq_roof", "south", PAST_DUKE, "market"))
	var r := room()
	var p := r.player
	var text := "A line that is long enough to be typed for quite a few frames."
	var t := r.spawn_npc("tess", "tess", Vector2(322, 290), {"mode": "idle", "talk": false, "facing": -1})
	p.position = Vector2(300, 290)
	# a pose begun while the player has control outlives a conversation that changes it
	r.act("tess", "hold_hand", 1)
	await frames(3)
	check(t.anim == "hold_hand" and t.facing == 1, "she keeps looking where the scene has her look (%d)" % t.facing)
	w.say_lines([["tess", "happy", text, {"act": {"tess": "laugh"}}], ["tess", "neutral", text], ["tess", "neutral", text, {"act": {"tess": "sit"}}]])
	await frames(3)
	check(t.anim == "laugh", "she laughs during her line (%s)" % t.anim)
	await _next_line()
	check(t.scripted_anim == "hold_hand", "and holds hands again after it (%s)" % t.scripted_anim)
	await _next_line()
	check(t.anim in ["sit", "sit_talk"], "a pose in the conversation (%s)" % t.anim)
	await press("ui_cancel")
	await frames(3)
	check(not r.cutscene and t.scripted_anim == "hold_hand", "after the conversation it is as before (%s)" % t.scripted_anim)
	w.say_lines([["tess", "happy", text, {"act": {"tess": "laugh"}}]])
	await frames(3)
	await press("ui_cancel")
	await frames(3)
	check(t.scripted_anim == "hold_hand", "skipped in the middle of a gesture too (%s)" % t.scripted_anim)
	r.act_end()
	check(t.scripted_anim == "", "until act_end")
	# he can move about in such a pose: a punch looks like a punch
	r.act("nico", "stroll", -1)
	await frames(8)
	check(p.anim == "stand", "a stroll at rest (%s)" % p.anim)
	await press("punch")
	await frames(3)
	check(p.state == "attack" and p.anim != "stroll" and p.anim != "stand", "a punch is seen (%s, %s)" % [p.state, p.anim])
	await until(func(): return p.state == "idle", 120)
	r.act_end()
	# no pipe in a hand that holds something else
	p.equip_weapon("pipe", 5)
	r.act("nico", "offer")
	await frames(2)
	check(p.held == "pipe" and p.weapon_spr.self_modulate.a == 0.0, "the pipe is out of sight while he hands something over")
	r.act("nico", "")
	await frames(2)
	check(p.weapon_spr.self_modulate.a == 1.0, "and back in his hand afterwards")
	p.position = Vector2(230, 290)
	# half of a couple: no control over himself, a real step to get there, and nobody runs back to where they came from
	var c := r.pair_start("nico", "tess", "dance")
	await frames(6)
	check(p.visible and p.anim == "walk" and t.anim == "walk" and not p.control_enabled, "they walk the last bit (%s, %s)" % [p.anim, t.anim])
	await frames(24)
	check(c.visible and not p.visible and not p.stepping, "and are one picture")
	w.say_lines([["tess", "happy", text, {"act": {"nico+tess": "kiss"}}]])
	await frames(3)
	check(c.anim == "kiss" and r.couple == c, "a kiss in between (%s)" % c.anim)
	await press("ui_cancel")
	await frames(3)
	check(r.couple == c and c.anim == "dance" and not p.control_enabled, "then they dance on, and he still has no control over himself (%s)" % c.anim)
	r.pair_end()
	await frames(30)
	check(p.control_enabled and p.visible and t.visible and t.position.x - p.position.x <= 80.5 and not p.stepping, "he has it back; they stay near each other (%.0f)" % (t.position.x - p.position.x))
	# hand in hand: at the same speed they stay as far apart as their hands are long, whoever leads
	r.set_cutscene(true)
	for lead in [t, p]:
		var behind: Actor = p if lead == t else t
		behind.position = Vector2(250, 290)
		lead.position = Vector2(272, 290)
		r.act(behind, "stroll_hold", 1)
		r.act(lead, "stroll_hold_back", 1)
		r.walk_to(behind, Vector2(350, 296), 45.0)
		r.walk_to(lead, Vector2(372, 296), 45.0)
		var far := 0.0
		var steps := 0
		var walked := true
		while lead.get_meta("cutscene_active", false) and steps < 400:
			await frames(1)
			steps += 1
			far = maxf(far, (lead.position - behind.position - Vector2(22, 0)).length())
			walked = walked and (steps < 4 or steps > 100 or (lead.anim == "stroll_hold_back" and behind.anim == "stroll_hold"))
		check(far < 1.0 and walked, "%s leads by the hand: at most %.1f units off (%d ticks)" % [lead.char_id, far, steps])
		await frames(12)
		check(lead.anim == "hold_hand_back" and behind.anim == "hold_hand", "standing they still hold hands (%s, %s)" % [lead.anim, behind.anim])
		r.act(lead, "")
		r.act(behind, "")
	# the same in one call, from further apart, with a conversation on the way
	p.position = Vector2(400, 290)
	t.position = Vector2(340, 284)
	r.walk_together("nico", "tess", Vector2(240, 292))
	await until(func(): return t.scripted_anim == "stroll_hold_back", 200)
	await frames(12)
	check(p.scripted_anim == "stroll_hold" and p.facing == -1 and t.facing == -1, "to the left Tess leads (%s)" % p.scripted_anim)
	w.say_lines([["tess", "happy", text, {"act": {"tess": "laugh"}}], ["nico", "tender", text], ["tess", "tender", text]])
	await frames(4)
	var stop := t.position
	await frames(20)
	check(t.anim == "laugh" and t.position == stop, "she stops to laugh")
	await _next_line()
	await frames(20)
	check(t.anim == "stroll_hold_back" and p.anim == "stroll_hold" and t.position.x < stop.x - 10.0, "and they walk on (%s, %s)" % [t.anim, p.anim])
	check((p.position - t.position - Vector2(22, 0)).length() < 0.1, "hand in hand (%.2f)" % (p.position.x - t.position.x))
	await until(func(): return absf((p.position.x + t.position.x) * 0.5 - 240.0) < 0.1, 400)
	await frames(12)
	check(p.anim == "hold_hand" and t.anim == "hold_hand_back" and p.position.y == 292.0, "there they stand, still hand in hand (%s, %s)" % [p.anim, t.anim])
	await press("ui_cancel")
	r.walk_together("tess", "nico", Vector2(420, 290))
	await frames(40)
	r.set_cutscene(false)
	await frames(3)
	var here := p.position
	await frames(20)
	check(p.scripted_anim == "" and t.scripted_anim == "" and p.control_enabled and p.position.distance_to(here) < 1.0, "the end of the scene stops them")
	t.position = Vector2(322, 290)
	# a slow stroll may take longer than ten seconds
	r.set_cutscene(true)
	p.position = Vector2(80, 290)
	r.act("nico", "stroll", 1)
	r.walk_to(p, Vector2(260, 290), 14.0)
	await until(func(): return not p.get_meta("cutscene_active", false), 1500)
	check(p.position.distance_to(Vector2(260, 290)) < 4.0, "a slow stroll arrives (%.0f)" % p.position.x)
	r.set_cutscene(false)
	# the couple itself is cleared away, or one of the two is gone without a word
	r.set_cutscene(true)
	p.position = t.position - Vector2(22, 0)
	c = r.pair_start("nico", "tess", "hug")
	await frames(12)
	r.remove_actor(c)
	await frames(2)
	check(r.couple == null and p.visible and t.visible and not is_instance_valid(c), "a couple that is cleared away gives both back")
	c = r.pair_start("nico", "tess", "hug")
	await frames(12)
	r.actors.erase(t)
	r.npcs.erase(t)
	t.queue_free()
	await frames(4)
	check(r.couple == null and p.visible and not is_instance_valid(c), "Nico is seen again when his partner is gone")
	check(r.act(t, "sit") == null and r.act("tess", "sit") == null, "nobody to put into a pose")
	# who speaks: of two with the same name the one still standing; a taunt does not wipe out a scene's pose
	var one := r.spawn_enemy("dogs_flanker", Vector2(330, 280))
	var two := r.spawn_enemy("dogs_flanker", Vector2(360, 300))
	one.dead = true
	check(r.actor_for("dogs_flanker") == two and r.actor_for("dogs") == two, "the one still standing speaks")
	two.taunt_t = 40
	r.act(two, "slump")
	await frames(3)
	check(two.scripted_anim == "slump", "an enemy who was taunting keeps the pose a scene gives him (%s)" % two.scripted_anim)
	r.remove_actor(one)
	r.remove_actor(two)
	r.set_cutscene(false)
	_tidy("the loose ends")

# ---------------------------------------------------------------- skipping
## Nobody sits in the street, is hidden or missing.
func _tidy(what: String) -> void:
	var r := room()
	var bad: Array = []
	for a in r.actors:
		if a != r.hazard_actor and (a is Couple or not a.visible or a.scripted_anim != ""):
			bad.append("%s %s" % [a.char_id, a.scripted_anim])
	var y := r.player.position.y
	check(bad.is_empty() and r.couple == null and r.player.visible and y >= r.walk_top and y <= r.walk_bot, "%s: everybody is themselves again %s" % [what, bad])

## Waits for the next conversation, goes on to line n and skips the rest.
func _skip_at(n: int) -> void:
	await until(func(): return w.dialogue.active, 1200)
	while w.dialogue.active and w.dialogue.idx < n:
		await _next_line()
	await frames(9)
	await press("ui_cancel")
	await frames(2)

func _knock_out_all() -> void:
	for e in room().actors.duplicate():
		if e is Enemy and not e.dead and e.team == Actor.TEAM_ENEMY and e.hp > 0:
			e.hp = 0
			e.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1, false)

const LATE := ["intro_seen", "intro_done", "tutor_v2", "met_mara", "tess_met", "boss_duke", "tess_list_done", "met_jett", "boss_pikes", "act1_done",
	"act2_started", "rescued_gus", "boss_otto", "arcade_backroom", "boss_jett", "setback_seen", "setback_fought", "act3_started", "tess_neon_done"]

func test_skips() -> void:
	var idle := func(): return not Story.busy and not w.dialogue.active and not room().cutscene
	for n in [0, 2, 13]:
		await start_world(at("int_records", "south", ["intro_seen", "intro_done", "tutor_v2", "met_mara", "tess_met", "boss_duke"], "tess_list"))
		await _skip_at(n)
		await until(idle, 900)
		_tidy("the list, skipped at line %d" % n)
		check(GameState.stage == "market" and room().find_npc("tess") != null, "the list, skipped at line %d: the story goes on" % n)
	for n in [0, 3, 20, 21, 24]:
		await start_world(at("int_records", "south", LATE, "tess_roof"))
		await _skip_at(2)
		await until(func(): return room().room_id == "oq_roof", 600)
		await _skip_at(n)
		await _skip_at(1)
		await _skip_at(0)
		await until(idle, 900)
		_tidy("the roof, skipped at line %d" % n)
		check(GameState.stage == "underline" and room().find_npc("tess") != null and room().find_npc("tess").position.y >= room().walk_top, "the roof, skipped at line %d: Tess can be talked to" % n)
	for n in [2, 6, 11]:
		await start_world(at("int_records", "south", LATE + ["tess_roof_done", "boss_kowal"], "tess_raid"))
		await _skip_at(1)
		check(await until(func(): return room().find_npc("tess") != null and room().find_npc("tess").anim == "headphones", 60), "Tess stays on the air during the fight")
		for i in 60:
			_knock_out_all()
			await frames(10)
			if w.dialogue.active:
				break
		if n < 11:
			await _skip_at(n)
		else:
			await _read_to("Then let's get you more")
			check(not _shown("on_air"), "the lamp over the booth is dark until she flips the switch")
			await _read_to("ON AIR")
			check(_shown("on_air"), "and burns the moment she does")
			await press("ui_cancel")
			await frames(2)
		await until(idle, 900)
		_tidy("the raid, skipped at line %d" % n)
		check(GameState.has_flag("tess_raid_done") and room().find_npc("tess") != null, "the raid, skipped at line %d: the story goes on" % n)
		check(_shown("on_air"), "the raid, skipped at line %d: she is on the air" % n)
	# knocked out and back: they do not tell him everything again
	await start_world(at("int_records", "south", LATE + ["tess_roof_done", "boss_kowal", "tess_raid_seen"], "tess_raid"))
	await until(func(): return w.dialogue.active, 1200)
	check(w.dialogue.lines.size() <= 2 and "cut that wire" in str(w.dialogue.lines[0][2]), "a second try at Mott begins with his last word (%d lines)" % w.dialogue.lines.size())
	await _skip_at(0)
	check(await until(func(): return room().boss_active, 600), "and with the fight")
	await start_world(at("oq_kettle", "door:diner", ["intro_seen", "intro_done", "tutor_v2", "met_mara", "boss_duke"], "market"))
	room().player.position = Vector2(960, 290)
	await _skip_at(3)
	await until(idle, 900)
	_tidy("the reunion")
	await start_world(at("int_diner", "south", LATE + ["tess_roof_done", "tess_raid_done", "boss_rook", "game_complete"], "epilogue"))
	Story._tess_epilogue()
	await until(func(): return room().room_id == "oq_kettle", 600)
	await until(func(): return w.dialogue.active, 600)
	var bench := room().find_npc("tess")
	await frames(3)
	check(bench != null and bench.anim in ["sit", "sit_talk"], "Tess waits for the 6:15 on the bench")
	await _skip_at(2)
	check(not await until(func(): return w.dialogue.active, 240), "one SKIP is enough for the whole bus stop")
	check(bench.visible and room().player.visible and room().couple == null and room().player.scripted_anim != "shy", "the bus stop, skipped: both are there")

## Goes on in the conversation, or waits for the next one, until somebody says these words.
func _read_to(words: String) -> bool:
	for i in 60:
		await until(func(): return w.dialogue.active, 1200)
		if not w.dialogue.active:
			return false
		if words in str(w.dialogue.lines[w.dialogue.idx][2]):
			return true
		await _next_line()
	return false

func _shown(state: String) -> bool:
	return room().vis.gated.any(func(g): return g.name == state and bool(g.on))

## Between the two halves of the last fight of Act III Rook makes a speech. However long somebody reads: he hits nobody, he stands on
## his feet and looks at Nico, and what is still flying does no harm either. His coat comes off when the words say so.
func test_second_phase() -> void:
	for dx in [22.0, -160.0]:
		await start_world(at("rw_floor", "x:470", LATE + ["tess_roof_done", "tess_raid_done", "boss_kowal", "alliance", "boss_sabine", "found_eli",
			"rook_intro_seen"], "rook"))
		var r := room()
		check(await until(func(): return r.boss_active and not r.cutscene and not r.boss_actors.is_empty(), 900), "Rook, %d: the fight has begun" % int(dx))
		var b: Boss = r.boss_actors[0]
		var p := r.player
		b.position = p.position + Vector2(dx, 0)
		b.facing = -1 if dx > 0.0 else 1
		b.start_attack("e_heavy_punch")
		b.hp = int(b.max_hp * 0.45)
		check(await until(func(): return w.dialogue.active, 600), "Rook, %d: he has something to say at half health" % int(dx))
		p.hp = 60
		GameState.hp = 60
		r.spawn_projectile(b, "bottle", p.position + Vector2(-60.0, 0.0), 30.0, 1, 1)
		for i in 300:
			await get_tree().physics_frame
		check(p.hp == 60 and p.state == "idle" and w.dialogue.active, "Rook, %d: five seconds before an open box cost Nico nothing (%d of 60, %s)" % [int(dx), p.hp, p.state])
		check(b.state == "idle" and not b.is_airborne() and signf(p.position.x - b.position.x) == float(b.facing) and signf(b.position.x - p.position.x) == float(p.facing),
			"Rook, %d: they stand and look at each other" % int(dx))
		check(absf(b.position.x - p.position.x) >= 50.0, "Rook, %d: a step apart (%d)" % [int(dx), int(absf(b.position.x - p.position.x))])
		check(b.char_id != "rook_p2", "Rook, %d: he still wears his coat" % int(dx))
		await _next_line()
		await frames(30)
		check(b.char_id == "rook_p2" and b.held == "pipe", "Rook, %d: now it comes off" % int(dx))
		while w.dialogue.active:
			await _next_line()
		check(await until(func(): return not r.cutscene and not w.dialogue.active and not b.hold, 900), "Rook, %d: and on it goes" % int(dx))
		var from := b.position
		check(await until(func(): return b.position.distance_to(from) > 8.0 or b.state == "attack", 300), "Rook, %d: he fights again" % int(dx))

	# with his back to the wall he has no room for that step: he speaks where he stands
	for xs in [[1085.0, 1105.0], [40.0, 18.0]]:
		await start_world(at("rw_floor", "x:470", LATE + ["tess_roof_done", "tess_raid_done", "boss_kowal", "alliance", "boss_sabine", "found_eli",
			"rook_intro_seen"], "rook"))
		var r := room()
		await until(func(): return r.boss_active and not r.cutscene and not r.boss_actors.is_empty(), 900)
		var b: Boss = r.boss_actors[0]
		r.player.position = Vector2(xs[0], 270)
		b.position = Vector2(xs[1], 270)
		b.hp = int(b.max_hp * 0.45)
		check(await until(func(): return w.dialogue.active, 200), "Rook at the wall, %d: nobody waits for a step he cannot take" % int(xs[1]))
		check(signf(b.position.x - r.player.position.x) == r.player.facing and b.facing == -r.player.facing, "Rook at the wall, %d: they look at each other" % int(xs[1]))

## Rook on his knees, and who arrests him is in the picture. Then the Lucky Spoon, with room for everybody.
func test_arrest() -> void:
	for x in [560.0, 60.0, 900.0]:
		await start_world(at("rw_floor", "x:%d" % int(x), LATE + ["tess_roof_done", "tess_raid_done", "boss_kowal", "alliance", "boss_sabine", "found_eli"], "rook"))
		var r := room()
		Story._rook_ending(r)
		await _read_to("under arrest")
		var who := {}
		for id in ["price", "mara", "eli"]:
			who[id] = r.find_npc(id)
		check(not null in who.values(), "the arrest at %d: Price, Mara and Eli have come in" % int(x))
		if null in who.values():
			continue
		var p := r.player
		var free := true
		for a in who.values() + [p]:
			for b in who.values() + [p]:
				if a != b and a.position.distance_to(b.position) < 26.0:
					free = false
		check(free, "the arrest at %d: nobody stands in anybody %s" % [int(x), (who.values() + [p]).map(func(n): return n.position.round())])
		check(absf(who.mara.position.x - p.position.x) < absf(who.eli.position.x - p.position.x), "the arrest at %d: Mara is a step ahead of Eli" % int(x))
		check(who.values().all(func(n): return n.position.x > r.cam_left() + 8.0 and n.position.x < r.cam_right() - 8.0), "the arrest at %d: all of them are in the picture" % int(x))
	await _read_to("the Lucky Spoon was full again")
	var jett := room().find_npc("jett")
	check(room().player.position.distance_to(Story.ENDING_NICO) < 6.0 and room().player.facing == 1, "the Lucky Spoon: Nico stands with the others and looks at Dot")
	check(jett != null and absf(jett.position.y - Story.ENDING_NICO.y) < 6.0, "and Jett is not behind the words")

## The 6:15: it comes, it stands with its door open while they talk, it goes, and they are still there.
func test_six_fifteen() -> void:
	await start_world(at("int_diner", "south", LATE + ["tess_roof_done", "tess_raid_done", "boss_rook", "game_complete"], "epilogue"))
	Story._tess_epilogue()
	await until(func(): return room().room_id == "oq_kettle" and w.dialogue.active, 900)
	var bus: Node2D = null
	for c in room().world_node.get_children():
		if c.get("stop_x") != null:
			bus = c
	check(bus != null and not bus.visible, "6:14: no bus yet")
	if bus == null:
		return
	await _read_to("turns the corner")
	await frames(200)
	check(bus.visible and bus.position.x + bus.NOSE > room().cam_right() - 2.0, "round the corner, not in the picture yet (%d)" % int(bus.position.x))
	await _read_to("hisses to a stop")
	await frames(60)
	var p := room().player
	check(bus.stands and bus.door > 0.9, "it stands with its door open")
	check(bus.position.x + bus.NOSE > p.position.x + 14.0 and bus.position.x + bus.NOSE < p.position.x + 80.0, "right beside them, and hides nobody (%d)" % int(bus.position.x + bus.NOSE))
	await _read_to("Nobody waves")
	await _next_line()
	await until(func(): return w.dialogue.active, 1200)
	check(not bus.stands and bus.position.x + bus.TAIL < room().find_npc("tess").position.x, "it has gone past, and both are still there")
	await _read_to("jazz section")
	await press("ui_cancel")
	await frames(60)

## What Officer Price has to say is not for the ears of Gray Jackets.
func test_price() -> void:
	await start_world(at("fr_pumpstation", "west", LATE + ["tess_roof_done", "tess_raid_done", "boss_kowal", "alliance", "alliance_seen"], "dockgate"))
	var r := room()
	r.waves_done["q1"] = true
	r.player.position = Vector2(960, 280)
	await until(func(): return r.enemies_alive() > 0, 900)
	r.player.position = Vector2(1180, 280)
	await frames(60)
	check(r.enemies_alive() > 0 and not w.dialogue.active and not GameState.has_flag("met_price"), "Price waits while they fight around her")
	for i in 60:
		_knock_out_all()
		await frames(10)
		if w.dialogue.active:
			break
	check(w.dialogue.active and str(w.dialogue.lines[0][0]) == "price" and r.enemies_alive() == 0, "then she speaks, and nobody is left to listen")
	await _skip_at(9)
	await until(func(): return not Story.busy and not w.dialogue.active, 600)
	check(GameState.has_flag("met_price") and not r.cutscene and "ledger_needed" in GameState.notes, "and he knows about the ledger")
	# nobody gets past her: who runs from the last of them, or speaks to her in the middle of the fight, hears the same words
	for x in [1800, 1210]:
		await start_world(at("fr_pumpstation", "west", LATE + ["tess_roof_done", "tess_raid_done", "boss_kowal", "alliance", "alliance_seen"], "dockgate"))
		r = room()
		r.waves_done["q1"] = true
		r.waves_done["q2"] = true
		r.player.position = Vector2(960, 280)
		await until(func(): return r.enemies_alive() > 0, 900)
		r.player.position = Vector2(x, 244)
		await frames(3)
		if x < 1500:
			await press("interact")
		check(await until(func(): return w.dialogue.active, 400) and "Dana Price" in str(w.dialogue.lines[0][2]) and r.on_screen(r.find_npc("price"), 0.0), "she introduces herself first, also at %d" % x)
		await _skip_at(9)
		check(await until(func(): return not Story.busy and not w.dialogue.active and not r.cutscene, 300) and GameState.has_flag("met_price"), "and he can go on from %d" % x)

# ---------------------------------------------------------------- Acts I and II: what the words say is to be seen
## Goes on to line n of the conversation that is open (or opens next). False when it ended before.
func _to_line(n: int) -> bool:
	await until(func(): return w.dialogue.active, 1200)
	while w.dialogue.active and w.dialogue.idx < n:
		w.dialogue.shown = w.dialogue.full_text.length()
		w.dialogue.advance_cd = 0.0
		w.dialogue._advance()
		await frames(2)
	await frames(2)
	return w.dialogue.active

func _beaten(ids: Array, at_x: float) -> void:
	for id in ids:
		var b := room().spawn_enemy(id, Vector2(at_x + 30.0 * ids.find(id), 270), {})
		b.dead = true
	room().player.position = Vector2(at_x - 90.0, 280)

func test_first_acts() -> void:
	var idle := func(): return not Story.busy and not w.dialogue.active and not room().cutscene
	# the first meeting: "standing in the doorway with a baseball bat"
	await start_world(at("oq_kettle", "door:diner", ["intro_seen", "intro_done", "tutor_v2"], "find_mara"))
	room().player.position = Vector2(960, 290)
	await _skip_at(1)
	for i in 60:
		_knock_out_all()
		await frames(10)
		if GameState.has_flag("tess_met"):
			break
	check(await _to_line(0) and room().find_npc("tess").anim == "bat_tap", "Tess stands in her door with the bat")
	check(await _to_line(13) and room().find_npc("tess").anim == "bat" and room().find_npc("tess").facing == 1, "she keeps it on her shoulder when she turns away")
	await _skip_at(0)
	await until(idle, 900)
	_tidy("the first meeting")
	check(room().find_npc("tess") == null, "and takes it inside")
	# Jett leaves the canal while the line about it is read, also when the talk was skipped
	for n in [4, 1]:
		await start_world(at("cm_canalwalk", "x:1250", PAST_DUKE + ["jett_intro_seen"], "market"))
		await until(func(): return not room().boss_actors.is_empty() and not Story.busy, 400)
		Story.boss_retreat(room(), room().boss_actors[0])
		await _to_line(n)
		if n == 4:
			await frames(90)
			check(w.dialogue.active and room().actor_for("jett") == null, "Jett is over the rail before the line ends")
		await _skip_at(0)
		await until(idle, 300)
		check(await until(func(): return room().actor_for("jett") == null, 120) and GameState.stage == "pikes", "Jett is gone, skipped at line %d" % n)
	# "That night": the radio plays on a dark pier without the sisters, and daylight comes back
	for skip in [false, true]:
		await start_world(at("cm_pier", "x:500", PAST_DUKE + ["met_jett", "pikes_intro_seen"], "pikes"))
		_beaten(["rhea", "lou"], 660.0)
		Story.boss_defeated(room(), {"id": "pikes"}, [])
		await _skip_at(4)
		await until(func(): return w.dialogue.active and w.dialogue.full_text.begins_with("That night"), 600)
		check(room().vis.darkness < 0.5 and room().modulate.b > room().modulate.r * 1.5, "the radio plays at night (%.2f)" % room().vis.darkness)
		check(not room().actors.any(func(a): return a is Boss), "the Pike sisters have gone home")
		await _skip_at(0 if skip else 5)
		await until(idle, 900)
		check(is_equal_approx(room().vis.darkness, 1.0) and room().modulate == Color.WHITE and room().glow_front.get_children().all(func(g): return not g.is_queued_for_deletion()),
			"it is day again (skipped: %s)" % skip)
		check(GameState.stage == "ironworks" and GameState.has_flag("act2_started") and room().player.scripted_anim == "" and not SceneFlow.is_black(), "and the story goes on")
	# the arcade: both in the picture from the first box, and he bolts while the line says so
	await start_world(at("int_arcade", "south", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "tess_neon_done"], "neon"))
	await _to_line(0)
	var jett := room().find_npc("jett")
	check(room().on_screen(jett, 40.0) and room().on_screen(room().player, 40.0) and absf(jett.position.x - room().player.position.x) < 90.0, "Nico and Jett stand before each other")
	await _to_line(4)
	await frames(100)
	check(w.dialogue.active and (room().find_npc("jett") == null or jett.position.x < 200.0), "Jett is out of the picture before the line ends")
	await _skip_at(0)
	await _skip_at(0)
	await until(idle, 900)
	check(GameState.stage == "rooftops" and room().find_npc("jett") == null, "the arcade: the story goes on")
	# the roof: Teddy comes running into the picture; nobody waits for him when the talk was skipped before
	for n in [7, 2]:
		await start_world(at("nm_rooftops", "x:900", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "arcade_backroom"], "rooftops"))
		for id in ["r1", "r2", "r3"]:
			room().waves_done[id] = true
		_beaten(["jett"], 980.0)
		Story.boss_defeated(room(), {"id": "jett"}, [])
		await _to_line(n)
		await frames(100)
		var teddy := room().find_npc("teddy")
		if n == 7:
			check(teddy != null and room().on_screen(teddy, 20.0) and room().on_screen(room().actor_for("jett"), 20.0) and absf(teddy.position.x - room().player.position.x) < 80.0, "Teddy stands before Nico with his news")
		else:
			check(teddy == null, "no Teddy before his line")
		await _skip_at(0)
		await until(idle, 600)
		check(await until(func(): return room().find_npc("teddy") == null, 400) and GameState.stage == "return_home", "the roof, left at line %d: Teddy has run ahead" % n)
	# the garage: "hauling boxes out the roll-up door"
	await start_world(at("oq_brickrow", "x:130", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "boss_jett"], "return_home"))
	await _to_line(0)
	var men := room().actors.filter(func(a): return a is Enemy and a.team == Actor.TEAM_ENEMY)
	check(men.size() == 4 and men.filter(func(a): return a.held == "crate").size() == 2, "Mott and three men, two of them with boxes (%d)" % men.size())
	check(men.all(func(a): return room().on_screen(a, 10.0)) and room().on_screen(room().player, 20.0), "all of them in the picture, and Nico")
	await _skip_at(0)
	await until(func(): return not room().cutscene, 200)
	check(men.all(func(a): return a.held != "crate" and not a.hold), "they put the boxes down to fight")
	for i in 90:
		_knock_out_all()
		await frames(10)
		if GameState.has_flag("setback_fought"):
			break
	check(GameState.has_flag("setback_fought") and not room().exits_locked, "the garage is saved")
	# he may also come home through the rail tunnel or from the Chain Lot
	for spawn in ["door:tunnel", "east", "x:900"]:
		await start_world(at("oq_brickrow", spawn, PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "boss_jett"], "return_home"))
		var unseen := 0
		while not w.dialogue.active and unseen < 60:
			await frames(1)
			unseen += 0 if room().on_screen(room().player, 0.0) else 1
		var mott := room().actor_for("mott")
		check(unseen == 0 and mott.position.x < room().player.position.x - 60.0 and mott.facing == 1 and room().player.facing == -1, "home from %s: always in the picture, and face to face with Mott (%d, %s, %s)" % [spawn, unseen, mott.position.round(), room().player.position.round()])
		men = room().actors.filter(func(a): return a is Enemy and a.team == Actor.TEAM_ENEMY)
		check(men.all(func(a): return room().on_screen(a, 0.0)), "home from %s: the men are in the picture" % spawn)
	# the second try: no talk, no boxes, the same four
	await start_world(at("oq_brickrow", "x:130", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "boss_jett", "setback_seen"], "return_home"))
	await until(func(): return not room().boss_actors.is_empty(), 300)
	men = room().actors.filter(func(a): return a is Enemy and a.team == Actor.TEAM_ENEMY)
	check(men.size() == 4 and not w.dialogue.active and men.all(func(a): return a.held != "crate" and not a.hold), "the second try at the garage goes straight to the fight")
	# inside: Rook "walks out into the evening", and Mara speaks about him when he is gone
	for n in [9, 3]:
		await start_world(at("int_garage", "south", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "boss_jett", "setback_seen", "setback_fought"], "return_home"))
		await _skip_at(0)
		await until(func(): return room().find_npc("rook") != null and w.dialogue.active, 600)
		await _to_line(8 if n == 9 else n)
		if n == 9:
			await frames(150)
			check(w.dialogue.active and room().find_npc("rook") == null and room().player.facing == 1, "Rook has left when Mara asks about him")
		await _skip_at(0)
		await _skip_at(0)
		await _skip_at(0)
		await until(idle, 900)
		check(await until(func(): return room().find_npc("rook") == null, 200) and GameState.has_flag("act3_started") and GameState.has_key("cassette"), "the garage, skipped at line %d: Rook goes and the story goes on" % n)

func _fight_here(id: String, spawn: String, flags: Array, stage: String) -> Array:
	await start_world(at(id, spawn, flags, stage))
	var r := room()
	for wv in r.enc.get("waves", []):
		r.waves_done[wv.id] = true
	r.active_waves.clear()
	r.wave_queue.clear()
	for a in r.actors.duplicate():
		if a is Enemy:
			r.remove_actor(a)
	Story.start_boss(r, r.enc.boss)
	await frames(2)
	return r.actors.filter(func(a): return a is Boss)

## What the critics of the finished game stumbled over: who stands where when it counts.
func test_last_look() -> void:
	var idle := func(): return not Story.busy and not w.dialogue.active and not room().cutscene
	# whoever is beaten at a wall is not hidden by what stands there, and neither is Nico
	for row in [["rw_floor", "rook", "rook", [40.0, 1090.0]], ["oq_chainlot", "duke", "chain_dogs", [770.0, 1400.0]], ["iy_foundry", "otto", "foundry", [40.0, 720.0]],
			["cm_pier", "pikes", "pikes", [700.0, 1260.0]]]:
		for x in row[3]:
			await start_world(at(row[0], "x:%d" % int(clampf(x - 60.0, 40.0, 1000.0)), LATE, "x"))
			_beaten(["rhea", "lou"] if row[1] == "pikes" else [row[1]], x)
			room().player.position.x = clampf(x - 90.0, 20.0, room().width - 20.0)
			var them := room().actors.filter(func(a): return a is Boss)
			await Story._face_to_face(room(), them, "one_knee")
			await frames(60)
			var p := room().player
			check((them + [p]).all(func(a): return Story._in_the_open(room(), a.position)), "%s, beaten at %d: everybody can be seen %s" % [row[1], int(x), (them + [p]).map(func(a): return a.position.round())])
			check(absf(them[0].position.x - p.position.x) > 40.0 and signf(them[0].position.x - p.position.x) == p.facing and them[0].facing == -p.facing, "%s, beaten at %d: face to face" % [row[1], int(x)])
	# and he finds his way round a stack that stands between them
	await start_world(at("iy_foundry", "x:240", LATE, "x"))
	_beaten(["otto"], 420.0)
	room().player.position = Vector2(262, 238)
	Story._face_to_face(room(), room().actors.filter(func(a): return a is Boss), "one_knee")
	await frames(240)
	check(absf(room().player.position.x - room().actor_for("otto").position.x) < 70.0, "Nico walks round the crates to Otto %s" % room().player.position.round())
	# also out from behind one, without walking on the spot before it
	for row in [["iy_foundry", "otto", Vector2(304, 228), Vector2(204, 270)], ["oq_chainlot", "duke", Vector2(768, 331), Vector2(810, 254)],
			["fr_dockgate", "sabine", Vector2(845, 220), Vector2(850, 270)], ["rw_floor", "rook", Vector2(73, 226), Vector2(124, 270)]]:
		await start_world(at(row[0], "x:600", LATE, "x"))
		_beaten([row[1]], 500.0)
		var him: Actor = room().actors.filter(func(a): return a is Boss)[0]
		him.position = row[3]
		room().player.position = row[2]
		room().set_cutscene(true)
		var there := [false]
		var go := func():
			await Story._face_to_face(room(), [him], "one_knee")
			there[0] = true
		go.call()
		check(await until(func(): return there[0], 260) and absf(room().player.position.x - him.position.x) < 70.0, "%s: Nico comes out from behind what he stands at %s" % [row[1], room().player.position.round()])
	# nobody whom a scene sends somewhere walks on the spot: round what stands in the way, or not at all when there is no way
	for row in [["iy_foundry", Vector2(304, 228), Vector2(204, 270), true], ["fr_dockgate", Vector2(845, 220), Vector2(700, 262), true], ["oq_kettle", Vector2(500, 280), Vector2(500, 120), false]]:
		await start_world(at(row[0], "x:600", LATE, "x"))
		var one: Actor = room().player
		one.position = row[1]
		room().set_cutscene(true)
		var came := [false]
		var walk := func():
			await room().walk_to(one, row[2], 90.0)
			came[0] = true
		walk.call()
		check(await until(func(): return came[0], 330) and (one.position.distance_to(row[2]) < 4.0) == row[3], "%s: a scene sends him from %s to %s and he %s %s" % [row[0], row[1], row[2],
			"gets there" if row[3] else "gives up in time", one.position.round()])
		check(one.state == "idle" and not one.get_meta("cutscene_active", false), "%s: and then he stands" % row[0])
	# introductions: he looks at them and they at him, also at the far end of the room
	for row in [["oq_chainlot", "chain_dogs"], ["iy_foundry", "foundry"]]:
		for x in [1400, 960]:
			var b: Boss = (await _fight_here(row[0], "x:%d" % x, PAST_DUKE.filter(func(f): return f != "boss_duke"), row[1]))[0]
			await until(func(): return w.dialogue.active, 300)
			var p := room().player
			check(absf(b.position.x - p.position.x) >= Story.MEETING and signf(b.position.x - p.position.x) == p.facing and b.facing == -p.facing, "%s speaks to Nico's face at %d (%s, %s)" % [b.boss_id, x, b.position.round(), p.position.round()])
			await _skip_at(0)
	# the sister who falls first is still there when the other one is down
	var two: Array = await _fight_here("cm_pier", "x:600", PAST_DUKE + ["met_jett", "pikes_intro_seen"], "pikes")
	await until(func(): return not room().boss_actors.is_empty() and idle.call(), 300)
	for b in two:
		b.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60}, 99999.0, 1, false)
		await frames(300 if b == two[0] else 1)
		check(is_instance_valid(two[0]) and two[0].visible, "the first of the Pike sisters stays where she fell")
	await until(func(): return w.dialogue.active, 900)
	check(room().actors.filter(func(a): return a is Boss and a.visible and a.scripted_anim == "one_knee").size() == 2, "both Pike sisters speak")
	# Eli: she shouts at him and hugs him, not Nico; skipped, nobody stays in the embrace
	for n in [4, 3, 0]:
		await start_world(at("rw_office", "x:60", LATE + ["boss_kowal", "alliance", "boss_sabine"], "warehouse"))
		Story._eli_found(room())
		await _to_line(mini(n, 2))
		var eli := room().find_npc("eli")
		var mara := room().find_npc("mara")
		if n > 0:
			check(eli.facing == 1 and mara.facing == -1 and mara.position.x > eli.position.x + 15.0 and room().player.position.x < eli.position.x - 25.0, "Mara and Eli look at each other, and nobody hides anybody")
			await _to_line(3)
			await frames(40)
			check(room().couple != null and room().couple.visible and not mara.visible, "Mara hugs Eli")
		if n == 4:
			await _to_line(4)
			await frames(60)
			check(room().couple == null and eli.visible and mara.visible and eli.facing == -1, "and lets him go to talk to Nico")
		await _skip_at(0)
		await until(idle, 900)
		check(GameState.has_flag("found_eli") and room().couple == null and (not is_instance_valid(eli) or eli.visible) and (not is_instance_valid(mara) or mara.visible), "the office, left at line %d: the story goes on" % n)
	# the bridge: two guys, then the others
	for tess in [true, false]:
		for n in [5, 0]:
			await start_world(at("fr_bridge", "x:300", LATE + ["boss_kowal"] + (["tess_raid_done"] if tess else []), "floodgate"))
			var crew := func() -> int: return room().actors.filter(func(a): return a is Enemy and a.ally).size()
			await _to_line(1 if n > 0 else 0)
			check(crew.call() == 2, "\"That's... two guys.\" (%d)" % crew.call())
			if n > 0:
				await _to_line(3)
				check(crew.call() == 4, "the Pike sisters come on Lou's line (%d)" % crew.call())
				await _to_line(5)
				await frames(150)
				check(crew.call() == 5 and room().on_screen(room().actor_for("duke"), 0.0) and room().actor_for("duke").scripted_anim == "", "Duke on his")
			await _skip_at(0)
			await until(func(): return not room().cutscene, 200)
			await frames(200)
			var them := room().actors.filter(func(a): return a is Enemy and a.ally)
			check(them.size() == 5 and them.all(func(a): return a.scripted_anim == "" and not a.frozen), "all five fight, left at line %d" % n)
	# the garage: a box is held, it does not float over the cap
	await start_world(at("oq_brickrow", "x:130", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto", "boss_jett"], "return_home"))
	await _to_line(0)
	for m in room().actors.filter(func(a): return a is Enemy and a.held == "crate"):
		check(m.weapon_spr.position.y > -20.0 and m.weapon_spr.position.x > 5.0, "he holds the box before his chest %s" % m.weapon_spr.position)
	# the Mile: Tess goes while the line says so, bat and all
	for n in [11, 1]:
		await start_world(at("nm_marquee", "x:800", PAST_DUKE + ["met_jett", "boss_pikes", "boss_otto"], "neon"))
		await _skip_at(0)
		for i in 60:
			_knock_out_all()
			await frames(10)
			if w.dialogue.active:
				break
		await _to_line(n)
		var t := room().find_npc("tess")
		if n == 11:
			var from := t.position.x
			await frames(40)
			check(w.dialogue.active and t.anim == "bat_walk" and absf(t.position.x - from) > 30.0 and signf(t.position.x - room().player.position.x) == t.facing, "Tess walks away from him with the bat on her shoulder")
		else:
			check(t.anim == "bat", "Tess has the bat on her shoulder")
		await _skip_at(0)
		await until(idle, 300)
		await frames(10)
		t = room().find_npc("tess")
		check(t == null or t.anim == "bat_walk", "and walks on when the scene is over, left at line %d (%s)" % [n, t.anim if t != null else ""])
		check(await until(func(): return room().find_npc("tess") == null, 400) and GameState.has_flag("tess_neon_done"), "Tess has gone, left at line %d" % n)
	# midnight on the roof is dark, and the next evening is not
	for n in [2, 0]:
		await start_world(at("int_records", "south", LATE, "tess_roof"))
		await _skip_at(0)
		await until(func(): return room().room_id == "oq_roof", 600)
		await _skip_at(0)
		await until(func(): return w.dialogue.active and w.dialogue.full_text.begins_with("Midnight"), 600)
		check(room().vis.darkness < 0.7 and room().modulate.b > room().modulate.r * 1.5, "midnight on the roof (%.2f)" % room().vis.darkness)
		await _to_line(n)
		await _skip_at(0)
		await _skip_at(0)
		await until(idle, 900)
		check(is_equal_approx(room().vis.darkness, 1.0) and room().modulate == Color.WHITE and not SceneFlow.is_black() and room().player.scripted_anim == "", "evening again, left at line %d" % n)

## Won, but the scene that follows the fight does not come to its end: he is beaten in the same moment, or out of the door already.
func test_no_way_back() -> void:
	var idle := func(): return not Story.busy and not w.dialogue.active and not room().cutscene
	# Otto and Nico go down together: nobody speaks over the menu, and the second try is a fight again
	for wait in [40, 75]:
		await _fight_here("iy_foundry", "x:860", PAST_DUKE + ["met_jett", "boss_pikes", "otto_intro_seen"], "foundry")
		await until(func(): return not room().boss_actors.is_empty() and idle.call(), 300)
		var hit := {"knockdown": true, "kb": 60}
		room().boss_actors[0].take_damage_and_react(room().hazard_actor, hit, 99999.0, 1, false)
		for i in wait:
			await get_tree().physics_frame
		room().player.take_damage_and_react(room().hazard_actor, hit, 99999.0, 1, false)
		var spoke := false
		for i in 900:
			await get_tree().process_frame
			spoke = spoke or w.dialogue.active
		check(w.defeated and w.top_menu() != null and not spoke, "beaten %d ticks after Otto: only the menu speaks" % wait)
		await w.retry_here(0)
		check(await until(func(): return idle.call() and not w.defeated and room().player.hp > 0, 300) and not GameState.has_flag("boss_otto"), "and he can try again")
	# beside the way out when Otto goes down, and running for it: the door waits until he has said his last words
	await _fight_here("iy_foundry", "x:860", PAST_DUKE + ["met_jett", "boss_pikes", "otto_intro_seen"], "foundry")
	await until(func(): return not room().boss_actors.is_empty() and idle.call(), 300)
	room().player.position = Vector2(60, 280)
	room().boss_actors[0].take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60}, 99999.0, 1, false)
	act("move_left", true)
	await until(func(): return w.dialogue.active or room() == null or room().room_id != "iy_foundry", 900)
	act("move_left", false)
	check(w.dialogue.active and room() != null and room().room_id == "iy_foundry", "nobody leaves before Otto has spoken")
	for i in 6:
		if await until(func(): return w.dialogue.active, 120):
			await _skip_at(0)
	check(await until(idle, 900) and GameState.has_flag("boss_otto") and not room().exits_locked, "then the way is open")
	# out of the office before Eli could open his mouth: the guards are back, and so is the scene
	await start_world(at("rw_office", "x:60", LATE + ["boss_kowal", "alliance", "boss_sabine"], "warehouse"))
	room().waves_done["o0"] = true
	GameState.wave_cleared("rw_office", "o0")
	room().player.position = Vector2(230, 280)
	await until(func(): return room().enemies_alive() > 0, 900)
	for i in 60:
		_knock_out_all()
		await frames(5)
		if room().waves_done.has("o1"):
			break
	check(room().waves_done.has("o1") and not room().exits_locked, "the guards of the office are beaten")
	await w.change_room("rw_storage", "east")
	check(not GameState.has_flag("found_eli"), "and he is out of the door")
	await w.change_room("rw_office", "west")
	room().player.position = Vector2(230, 280)
	for i in 120:
		_knock_out_all()
		await frames(10)
		if w.dialogue.active:
			break
	check(w.dialogue.active and str(w.dialogue.lines[0][0]) == "eli", "back in the office he finds Eli all the same")
	await _skip_at(0)
	check(await until(idle, 900) and GameState.has_flag("found_eli"), "and the way to Rook is open")

const TOWN := PAST_DUKE + ["met_jett", "boss_pikes", "act1_done", "act2_started"]

func _hit(a: Actor, dmg: float) -> void:
	a.take_damage_and_react(room().hazard_actor, {"knockdown": true, "kb": 60}, dmg, 1, false)

## Nico goes down, and a moment later the fight is won all the same (a bottle still in the air, a friend, a blow in the same tick):
## whoever has something to say about it waits for the next try.
func test_won_too_late() -> void:
	for row in [["Jett on the canal", "cm_canalwalk", "x:1260", PAST_DUKE + ["jett_intro_seen"], "market", "met_jett"],
			["Rook at half health", "rw_floor", "x:470", LATE + ["tess_roof_done", "tess_raid_done", "boss_kowal", "alliance", "boss_sabine", "found_eli", "rook_intro_seen"], "rook", "boss_rook"],
			["Mott at Rosie's", "int_records", "south", LATE + ["tess_roof_done", "boss_kowal", "tess_raid_seen"], "tess_raid", "tess_raid_done"],
			["the bridge", "fr_bridge", "x:300", LATE + ["boss_kowal", "tess_raid_done", "alliance_seen"], "floodgate", "alliance"]]:
		await start_world(at(row[1], row[2], row[3], row[4]))
		if row[1] == "int_records":
			await _skip_at(0)
		check(await until(func(): return room().enemies_alive() > 0 and not room().cutscene and not w.dialogue.active, 900), "%s: the fight has begun" % row[0])
		if row[1] == "fr_bridge":
			await until(func():
				if int(GameState.stats.defeated) < 8:
					_knock_out_all()
				return int(GameState.stats.defeated) >= 8 and room().enemies_alive() == 4, 3000)
		GameState.level = GameState.MAX_LEVEL      # (nobody is saved by the experience for the last man)
		_hit(room().player, 99999.0)
		for i in 5:
			await get_tree().physics_frame
		if room().boss_active and row[1] != "int_records":
			room().boss_actors[0].hp = int(room().boss_actors[0].max_hp * 0.3)
		else:
			_knock_out_all()
		var spoke := false
		for i in 900:
			await get_tree().process_frame
			spoke = spoke or w.dialogue.active
		check(w.defeated and w.top_menu() != null and not spoke and not GameState.has_flag(row[5]), "%s: nobody speaks over the defeat menu" % row[0])
		w.dialogue.close()
		await w.retry_here(0)
		check(await until(func(): return not w.defeated and room().player.hp > 0 and (room().player.control_enabled or w.dialogue.active), 600), "%s: and he can try again" % row[0])

## The last man is down, and the scene that belongs to the fight begins half a second later: the way out opens after it.
func test_won_and_gone() -> void:
	for row in [["Mott at Rosie's", "int_records", "south", LATE + ["tess_roof_done", "boss_kowal", "tess_raid_seen"], "tess_raid", "tess_raid_done"],
			["the Mile", "nm_marquee", "x:800", TOWN + ["boss_otto"], "neon", "tess_neon_done"],
			["Switch House 4", "int_switch", "south", TOWN, "ironworks", "rescued_gus"],
			["the bridge", "fr_bridge", "x:300", LATE + ["boss_kowal", "tess_raid_done", "alliance_seen"], "floodgate", "alliance"]]:
		await start_world(at(row[1], row[2], row[3], row[4]))
		var fought := false
		var gap := 0
		for i in 3000:
			await frames(1)
			if GameState.has_flag(row[5]):
				break
			if w.dialogue.active:
				await _skip_at(0)
			fought = fought or room().exits_locked
			if fought and not room().exits_locked and not room().cutscene and not GameState.has_flag(row[5]):
				gap += 1
			if i % 20 == 0:
				_knock_out_all()
		check(GameState.has_flag(row[5]) and gap == 0, "%s: nobody is out of the door before the scene (%d ticks)" % [row[0], gap])
		check(await until(func(): return not Story.busy and not room().exits_locked and not room().cutscene, 900), "%s: and then it is open" % row[0])

## There is no floor on his side of Tess: he goes to the other one, and not out of the street.
func test_on_the_spot() -> void:
	await start_world(at("nm_marquee", "x:800", TOWN + ["boss_otto"], "neon"))
	await _skip_at(0)
	await until(func(): return room().enemies_alive() > 0 and room().player.control_enabled, 300)
	for i in 900:
		if i % 10 == 0:
			_knock_out_all()
		if room().cutscene:
			break
		room().actor_for("tess").position = Vector2(30, 280)
		room().player.position = Vector2(18, 280)
		await frames(1)
	check(await until(func(): return w.dialogue.active, 400) and room().player.position.x > 20.0, "the Mile: no floor on his side of Tess, and both are in the picture %s" % room().player.position.round())

## Between the last blow and the last words: the lights of the vault come back before Nico walks up to Kowal, and the lift of the
## archive waits as well.
func test_after_the_blow() -> void:
	await _fight_here("ul_vault", "x:560", LATE + ["tess_roof_done", "kowal_intro_seen"], "underline")
	await until(func(): return not room().boss_actors.is_empty() and not Story.busy, 300)
	var kowal: Boss = room().boss_actors[0]
	room().begin_light_contest(kowal.position)
	await frames(60)
	check(room().vis.darkness < 0.9, "half of the lights are out (%.2f)" % room().vis.darkness)
	room().player.position = Vector2(clampf(kowal.position.x - 300.0, 40.0, 900.0), 280)
	_hit(kowal, 99999.0)
	await until(func(): return room().cutscene, 300)
	await frames(2)
	check(room().lit_lights() == room().work_lights.size() and not w.dialogue.active, "the lights are on as soon as Kowal is beaten")
	await until(func(): return w.dialogue.active, 600)
	check(room().vis.darkness > 0.95, "and she speaks in the light (%.2f)" % room().vis.darkness)
	await _fight_here("up_archive", "x:500", LATE + ["boss_kowal", "alliance", "boss_sabine", "found_eli", "boss_rook", "a4_paper_done", "quill_intro_seen"], "a4_tower")
	await until(func(): return not room().boss_actors.is_empty() and not Story.busy, 300)
	for b in room().boss_actors.duplicate():
		_hit(b, 99999.0)
	await until(func(): return room().boss_done, 300)
	await frames(20)
	check(room().boss_done and room().exits_locked and not GameState.has_flag("boss_quill"), "nobody leaves Quill lying there")
	check(await until(func(): return GameState.has_flag("boss_quill"), 300) and not room().exits_locked, "and afterwards the lift is free")

## The same in the side jobs that end with a fight and a scene: Brightside's back office, the dinner rush, the copper crew.
func test_side_jobs_gone() -> void:
	for row in [["diner3", 0, "oq_brickrow", "x:1080"], ["diner4", 0, "int_diner", "south"], ["train2", 1, "int_switch", "south"]]:
		await start_world(func():
			at(row[2], row[3], LATE + ["act1_done"], "underline").call()
			GameState.quests[row[0]] = {"state": "active", "step": row[1], "data": {}})
		var over := func(): return GameState.quests[row[0]].state == "done" or int(GameState.quests[row[0]].step) > row[1]
		var fights := 0
		var gap := 0
		for i in 6000:
			await frames(1)
			if w.dialogue.active:
				await _skip_at(0)
			if over.call():
				break
			if room().enemies_alive() > 0 and room().exits_locked:
				fights += 1
			if fights > 0 and not room().exits_locked and not room().cutscene:
				gap += 1
			if i % 20 == 0:
				_knock_out_all()
		check(over.call() and fights > 0 and gap <= 3, "%s: nobody is out of the door before the scene (%d ticks)" % [row[0], gap])
		check(await until(func(): return not Story.busy and not room().exits_locked and not room().cutscene, 900), "%s: and then it is open" % row[0])
