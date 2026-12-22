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
	test_sheets()
	test_scene_anims()
	await test_conversation()
	await test_fight()
	await test_speakers()
	await test_poses()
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
		# the hand hangs down in a relaxed stand; a guard holds it up by the chin
		var hand: Vector2 = s.hand[int(s.anims.stand.frames[0])][0]
		check(hand.y > -26.0, "%s: the relaxed stand has its hands down (%.1f)" % [id, hand.y])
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

# ---------------------------------------------------------------- conversations
func test_conversation() -> void:
	await start_world(at("int_records", "south", PAST_DUKE, "market"))
	var p := room().player
	var t := room().find_npc("tess")
	check(t != null, "Tess is in her shop")
	await frames(3)
	check(t.anim == "stand", "a shopkeeper stands at ease when nobody fights (%s)" % t.anim)
	check(p.anim == "idle", "Nico keeps his guard while walking around (%s)" % p.anim)
	w.say_lines([["nico", "neutral", "A line that is long enough to be typed for quite a few frames, and then some more of it so that the gesture has time to go round at least once before the end."],
		["tess", "angry", "And an answer that is also long enough to be typed for quite a few frames."],
		["narrator", "neutral", "The needle finds the groove and neither of them says anything for a while."]])
	await frames(4)
	check(w.dialogue.speaker == "nico" and w.dialogue.is_talking(), "the box knows who speaks")
	check(room().speaking_actor() == p and p.anim == "talk", "Nico talks with his hands while his line is typed (%s)" % p.anim)
	check(t.anim == "stand", "Tess listens")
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
	check(w.dialogue.speaker == "narrator" and t.anim == "stand" and p.anim == "stand", "nobody talks over the narrator")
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
	check(w.dialogue.choosing and t.anim == "stand", "and then she waits for the answer (%s)" % t.anim)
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
