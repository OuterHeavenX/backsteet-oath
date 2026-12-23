extends Act4Part
## Kettle Street: the first moments of the act, the hammers, the queue, the fence. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
## Where a save stands in stage a4_west, and what enter() makes of it:
##   !a4_west_seen                      the cards, then Dot or the radio (_opening): once, in whatever room he is
##   !a4_hammer_seen                    hammering, louder the nearer the street is; the event a4_hammer
##   a4_hammer_seen, !a4_nails_done     he went down or closed the game: the three men are at the doors again (a4_nails)
##   a4_nails_done                      the line stands by the fence; the event a4_k2, the fight and then the fence
##   a4_fence_open                      closed in the last scene: all of it is his already, only the stage has to follow

const Things := preload("res://scripts/act4/west_things.gd")
const DateThings := preload("res://scripts/act4/date_things.gd")      # the SKIP button for scenes without a text box
const STREET := "oq_kettle"
const DOORS := [460.0, 700.0, 1030.0]            # where a notice goes up: Dot's, the laundry's, Rosie's
const NOTICE_Y := 172.0
const TEAR_AFTER := 600                          # ticks until Dot has seen enough of a notice
const DOT_SPOT := Vector2(430, 234)
const DOT_DOOR := Vector2(460, 228)
const TESS_SPOT := Vector2(960, 238)
const LINE := [Vector2(190, 282), Vector2(164, 282), Vector2(138, 282)]
const LINE_BUS := [Vector2(330, 282), Vector2(356, 282), Vector2(382, 282)]      # he got off the bus where the line would stand
const LINE_LOOKS := ["desk_brawler", "desk_blocker", "desk_brawler"]
## The street answers from its doors and windows: [seconds, where, words]. The second row of the words is the Front Desk's.
## The woman between the dryers; a guest in the window of the Lucky Spoon; the lit window over the laundry; the alley beside it.
const VOICES := [[2.3, Vector2(684, 152), "a4_nails_suds"], [6.0, Vector2(589, 163), "a4_nails_henderson"],
	[11.0, Vector2(703, 88), "a4_nails_abel"], [16.0, Vector2(872, 165), "a4_nails_garage"]]
## Three hammers, each in its own time: [the ticks of its blows, how long the round is].
const BEATS := [[[0, 34, 68, 102], 196], [[0, 27, 54], 151], [[0, 41, 82, 123, 146], 233]]
## Sounds that are still being made, and what stands in for them until then ("" = nothing does).
const SOUNDS := {"hammer": "weapon_hit_blunt", "hammer_far": "weapon_hit_blunt", "nail": "ui_move", "nail_squeal": "guard_break", "board": "crate_break",
	"paper": "ui_close", "door_bell": "door", "radio": "", "click": "ui_move", "gulls": ""}
const AT_EASE := ["idle", "walk", "run", "guard"]
## Where the two hammers lie, and where they stand with them: side by side, she a step nearer to the fence. [Nico's, Tess's]
const HAMMERS := [Vector2(150, 264), Vector2(110, 266)]
const AT_THE_FENCE := [Vector2(120, 264), Vector2(80, 266)]

var opener: Node = null          # the world whose first moments are playing
var on_air := false              # Tess is speaking on the radio, so she is not standing in the street
var nails: Dictionary = {}       # the fight at the doors: room, men, up (notices), torn, broken, over
var beat := 0
var soft := false                # the hammers go on under a conversation

# ---------------------------------------------------------------- coming in
func enter(room: Node) -> void:
	nails = {}
	soft = false
	_tess_is_out(room)
	if GameState.stage != "a4_west":
		return
	if has("a4_fence_open"):
		stage("a4_pier")
		return
	if not has("a4_west_seen"):
		on_air = room.room_id != "int_diner"
		_opening()
	elif not is_opening():
		on_air = false               # the game was closed while she was speaking
	if room.room_id != STREET:
		return
	var tess: NPC = room.find_npc("tess")
	if tess and on_air:
		room.remove_npc(tess)
	elif tess:
		tess.equip_weapon("bat")
	if has("a4_nails_done"):
		if not _line_beaten():
			_line_up(room)
	elif has("a4_hammer_seen"):
		a4_nails(room)

func defeat(_room: Node, _retrying: bool) -> void:
	nails = {}

## He gets up at Dot's door, whichever way he came: the men with the hammers do not wait until he has crossed the street.
func retry_oq_kettle() -> String:
	return "door:diner" if GameState.stage == "a4_west" else ""

## The picture of Rosie's window shows Tess at work exactly when she stands in the shop as a person of the game (encounters.json), unless the
## flag tess_out says that she is somewhere else. A scene that has her outside for a moment sets it itself (Story._tess_reunion).
func _tess_is_out(room: Node) -> void:
	var out: bool = has("tess_met") and not _tess_is_in()
	if has("tess_out") != out:
		flag("tess_out", out)
		if room.room_id == STREET:
			room.vis.refresh_state()

func _tess_is_in() -> bool:
	for n in Content.encounters.get("int_records", {}).get("npcs", []):
		if str(n.id) == "tess" and GameState.check(str(n.get("requires", ""))) and not (n.has("hide_if") and GameState.check(str(n.hide_if))):
			return true
	return false

# ---------------------------------------------------------------- the first moments of the act
func is_opening() -> bool:
	return is_instance_valid(opener) and opener == Story.world

func _opening() -> void:
	var w = Story.world
	if is_opening() or not is_instance_valid(w):
		return
	opener = w
	await _first_moments(w)
	on_air = false
	if is_instance_valid(w) and is_opening():
		opener = null
		_tess_comes_out(w.room)

## Off the air and out of her door, with the bat.
func _tess_comes_out(room) -> void:
	if not valid(room) or room.room_id != STREET or not has("tess_met") or has("a4_fence_open") or room.find_npc("tess") != null:
		return
	var tess := person(room, "tess", Vector2(1016, room.walk_top + 6.0), {"facing": -1})
	tess.equip_weapon("bat")
	if await walk(room, tess, TESS_SPOT, 60.0):
		face(tess, -1)

func _still(w) -> bool:
	return is_instance_valid(w) and Story.world == w and GameState.stage == "a4_west" and is_instance_valid(w.room)

func _time(w, secs: float) -> bool:
	await get_tree().create_timer(secs, false).timeout
	return _still(w)

## Nothing has the screen: no scene, no box, no menu, no fade.
func _idle(w) -> bool:
	return not w.transitioning and not w.defeated and not get_tree().paused and not SceneFlow.is_black() and not Story.busy and not w.dialogue.active \
		and is_instance_valid(w.room) and not w.room.cutscene and w.room.player != null and not w.room.player.dead

## The cards follow him from room to room, because nothing is locked. A new player comes from Story._act_four, which has set
## the flag and shown the first card; a save that was finished before Act IV existed wakes up wherever it was made.
func _first_moments(w) -> void:
	await get_tree().process_frame
	if not _still(w):
		return
	if not has("a4_west_seen"):
		# whatever the save was in the middle of (a brawl in the diner, the last train) is played to its end first
		while _still(w) and not _idle(w):
			await get_tree().physics_frame
		if not _still(w):
			return
		Act4.begin()
		flag("act3_done")
		save()
		var act := short("hud a4_act").split(" / ")
		card(act[0], act[1])
	var room = w.room
	var at_home: bool = room.room_id == "int_diner"
	if not await _time(w, 3.0):
		return
	card(short("hud a4_three_days"))
	if not await _time(w, 2.6):
		return
	if not at_home:
		await a4_open_radio(w)
	elif valid(room):
		await a4_open_diner(room)

func a4_open_diner(room) -> void:
	if not await until(room, func(): return _idle(world) and room.player.state in AT_EASE):
		return
	var dot := figure(room, "dot")
	open(room)
	pose(dot, "look_up")
	if dot:
		face(room.player, 1 if dot.position.x > room.player.position.x else -1)
	if not await wait(room, 1.0):
		return
	pose(dot, "")
	face(dot, -1)                    # the door
	if not await wait(room, 0.4):
		return
	if not await say(room, "a4_open_dot"):
		return
	face(dot, 1)
	close(room)

## Tess on the air. She waits while a scene or a box has the screen, and goes on in the next room.
func a4_open_radio(w) -> void:
	sound("radio", -6.0)
	if not await _time(w, 0.5):
		return
	for id in ["a4_open_radio", "a4_open_radio_met" if has("tess_met") else "a4_open_radio_plain"]:
		for row in Content.captions.get(id, []):
			while _still(w) and not _idle(w):
				await get_tree().physics_frame
			if not _still(w):
				return
			w.hud.caption(Content.character_name(str(row[0])), Story.format_text(str(row[1])), float(row[2]))
			if not await _time(w, float(row[2])):
				return
	sound("click", -8.0)

# ---------------------------------------------------------------- hammers
func _physics_process(_dt: float) -> void:
	var w = Story.world
	if GameState.stage != "a4_west" or has("a4_nails_done") or not has("a4_west_seen") or not is_instance_valid(w):
		return
	if not is_instance_valid(w.room) or w.is_sim_paused():
		return
	beat += 1
	if w.room.room_id == STREET:
		_blows(w.room)
	elif not has("a4_hammer_seen"):
		_far_blows(w.room)

## Everybody with a nail in front of him: the three who stand there before the scene, and the fighters at their doors.
func _blows(room) -> void:
	for a in room.actors:
		if not is_instance_valid(a) or a.has_meta("hands_down"):
			continue
		if a is NPC:
			if a.npc_id != "desk":
				continue
			if a.held == "":
				a.equip_weapon("mallet")
		elif not (a is Enemy) or a.dead or a.errand_t <= 0 or a.errand.get("kind", "") != "nail":
			continue
		if not a.has_meta("beat"):
			a.set_meta("beat", 0 if a.position.x < 600.0 else (1 if a.position.x < 860.0 else 2))
		var k: int = a.get_meta("beat")
		var bar: Array = BEATS[k]
		var t := posmod(beat + k * 37, int(bar[1]))
		for at in bar[0]:
			if t == at:
				a.scripted_anim = "hammer" if a.has_pose("hammer") else "swing"       # both strike at the ninth tick
				a.anim = ""                  # from its first picture again
			elif t == at + 9:
				var far := absf(a.position.x - room.player.position.x)
				sound("hammer", clampf(-2.0 - far / 60.0, -13.0, -2.0) - (9.0 if soft else 0.0), 0.08)
				room.spawn_fx("block_spark", a.position + Vector2(a.facing * 14, -1), 40.0)
			elif t == at + 21:
				a.scripted_anim = ""

## In the houses next door it is dull and half as loud, and only just there in the rest of the city.
func _far_blows(room) -> void:
	for k in BEATS.size():
		if (posmod(beat + k * 37, int(BEATS[k][1])) - 9) in BEATS[k][0]:
			sound("hammer_far", -12.0 if next_door(room.room_id) else -23.0, 0.1)

## Rooms with a way out onto Kettle Street, and the ones it leads to.
func next_door(id: String) -> bool:
	for pair in [[id, STREET], [STREET, id]]:
		var rd: Dictionary = Content.room(pair[0])
		var ways: Array = rd.get("doors", []) + rd.get("exits", {}).values()
		if ways.any(func(d): return str(d.to) == pair[1]):
			return true
	return false

func _hands_down(who: Array) -> void:
	for a in who:
		if is_instance_valid(a):
			a.set_meta("hands_down", true)
			a.scripted_anim = ""

func sound(id: String, db: float = 0.0, vary: float = 0.05) -> void:
	Audio.sfx(id if Audio.has_sfx(id) else SOUNDS.get(id, id), db, vary)

# ---------------------------------------------------------------- what the scenes here have in common
## A conversation in which something happens with certain boxes: {number of the box, from 0: Callable}. What a skipped
## box would have done is done at the end.
func say_with(room, id: String, cues: Dictionary) -> bool:
	if not valid(room):
		return false
	var left := cues.duplicate()
	var n := [0]
	var turn := func(_notes):
		if left.has(n[0]):
			left[n[0]].call()
			left.erase(n[0])
		n[0] += 1
	var box = world.dialogue
	box.line_shown.connect(turn)
	await Story._say(id)
	if is_instance_valid(box):
		box.line_shown.disconnect(turn)
	if valid(room):
		for f in left.values():
			f.call()
	return valid(room)

## Quick enough for a long way, never slower than a walk.
func pace(a: Actor, to: Vector2, secs: float = 2.6) -> float:
	return clampf(a.position.distance_to(to) / secs, 80.0, 170.0)

## His feet are on the ground and nobody is holding him: a scene may take over (and after three seconds it does anyway).
func _at_ease(room) -> bool:
	await until(room, func(): return room.player.dead or room.player.state in AT_EASE, 3.0)
	return valid(room) and not room.player.dead

## The ones who only stood there become the fighters of wave `wid`, each in his place and in the same tick. Returns the fighters.
func _swap(room, stand_ins: Array, wid: String, n: int) -> Array:
	room.start_wave(wid)
	var men: Array = []
	while valid(room) and men.is_empty():
		await get_tree().physics_frame
		if valid(room):
			men = room.actors.filter(func(a): return a is Enemy and a.wave_id == wid).slice(0, n)
	for i in mini(stand_ins.size(), men.size()):
		if is_instance_valid(stand_ins[i]):
			men[i].position = stand_ins[i].position
			men[i].facing = stand_ins[i].facing
	if valid(room):
		for s in stand_ins:
			if is_instance_valid(s):
				room.remove_npc(s)
	return men

func _later(room, secs: float, f: Callable) -> void:
	if await wait(room, secs):
		f.call()

# ---------------------------------------------------------------- a4_hammer
func _nailers(room) -> Array:
	var men: Array = room.npcs.filter(func(n): return is_instance_valid(n) and n.npc_id == "desk" and not n.has_meta("line"))
	men.sort_custom(func(a, b): return a.position.x < b.position.x)
	return men

func a4_hammer(room) -> void:
	# a save that was made on this street has the cards and the radio first. He may walk about meanwhile, or away
	while valid(room) and (is_opening() or not _idle(world) or room.combat_active() or room.player.position.x > 640.0 or not room.player.state in AT_EASE):
		await get_tree().physics_frame
	if not valid(room) or has("a4_hammer_seen"):
		return
	open(room, 540.0)
	flag("a4_hammer_seen")
	var p: Player = room.player
	var dot := person(room, "dot", DOT_SPOT, {"facing": 1})
	var men := _nailers(room)
	_hands_down(men.slice(0, 1))
	soft = true
	if not men.is_empty():
		face(men[0], -1)
	walk(room, dot, Vector2(500, 240), 60.0)
	if not await walk(room, p, Vector2(520, 290), pace(p, Vector2(520, 290))):
		return
	face(p, 1)
	face(dot, 1)
	# three nails, out of his mouth and into his glove, before he says a word
	for i in 3:
		sound("nail", -8.0, 0.2)
		if not await wait(room, 0.32):
			return
	var stop := func():
		_hands_down(men)
		for m in men:
			if is_instance_valid(m) and m.position.x > 600.0:
				face(m, -1)
	if not await say_with(room, "a4_hammer", {4: stop}):
		return
	sound("nail", -8.0, 0.2)
	walk(room, dot, DOT_SPOT, 70.0)
	close(room)
	a4_nails(room)

# ---------------------------------------------------------------- a4_nails
func a4_nails(room) -> void:
	var my := {"room": room, "men": [], "up": [], "torn": 0, "broken": {}, "over": false}
	nails = my
	soft = false
	room.lock_exits(true, short("lock oq_kettle a4_k1"))
	my.men = await _swap(room, _nailers(room), "a4_k1", 3)
	if not valid(room):
		return
	for e in my.men:
		if e.held == "":
			e.equip_weapon("mallet")
			e.set_meta("lent", true)      # his hands are what he fights with: the hammer stays where it falls
	_count(my)
	toast("a4_goal_nails", UIKit.MUSTARD)
	_voices(room)
	_dot_and_the_paper(room, my)
	_tess_calls(room, my)
	_later(room, 1.2, func():           # the first notice is up after four seconds
		if not my.over:
			hint("a4_hint_nails"))
	await room.wave_over("a4_k1")
	if not valid(room):
		return
	my.over = true
	world.hud.set_timer("")
	for u in my.up:
		if is_instance_valid(u.node):
			u.node.fall()
	room.lock_exits(false)
	flag("a4_nails_done")
	save()
	_line_up(room)
	my.talk = true                   # Dot has the last word before the next fight begins
	if not await wait(room, 0.7):
		return
	if not await bubbles(room, "a4_nails_end"):
		return
	my.talk = false
	if not room.active_waves.has("a4_k2") and not room.cutscene:
		toast("a4_goal_fence", UIKit.MUSTARD)

## A man at a door is done with it, or somebody hit him first (Enemy._run_errand, by way of Story.on_errand).
func errand_nail(room, e: Enemy, event: String, i: int) -> void:
	if e.has_meta("lent"):
		e.remove_meta("lent")
		if e.held != "":
			e.drop_weapon(true)
	if nails.get("room") != room or nails.over:
		return
	if event != "done":
		nails.broken[e.get_instance_id()] = true
		return
	var n := Things.Notice.new()
	n.position = Vector2(DOORS[i], room.walk_top + 1.0)
	n.lift = n.position.y - NOTICE_Y
	room.world_node.add_child(n)
	nails.up.append({"i": i, "node": n, "at": room.ticks})
	sound("board", -8.0)
	_count(nails)

## NOTICES 1/3. The clock of a rush job stands in the same place and wins; then a message has to do.
func _count(my: Dictionary) -> void:
	var text := short("hud a4_nails", my.up.size())
	if Courier.active():
		world.toast(text, UIKit.MUSTARD)
	else:
		world.hud.set_timer(text)

## Ten seconds of paper on a door are enough for Dot. She takes them down in the order in which they went up.
func _dot_and_the_paper(room, my: Dictionary) -> void:
	var dot: NPC = room.find_npc("dot")
	if dot == null:
		dot = person(room, "dot", DOT_SPOT, {"facing": 1})
	while valid(room) and not my.over:
		var due: Array = my.up.filter(func(u): return room.ticks - int(u.at) >= TEAR_AFTER)
		if due.is_empty():
			await get_tree().physics_frame
			continue
		var u: Dictionary = due[0]
		if not await walk(room, dot, Vector2(DOORS[u.i] - 12.0, room.walk_top + 12.0), 110.0) or my.over:
			return
		face(dot, 1)
		my.up.erase(u)
		my.torn += 1
		if is_instance_valid(u.node):
			u.node.fall()
		sound("paper")
		_count(my)
		var row: Array = Content.bubbles.get("a4_nails_dot_%d" % my.torn, [["dot", ""]])[0]
		if not await bubble(room, dot, str(row[1])):
			return
		if not my.up.any(func(o): return room.ticks - int(o.at) >= TEAR_AFTER - 180):
			if not await walk(room, dot, DOT_SPOT, 110.0):
				return
			face(dot, 1)

func _voices(room) -> void:
	var t := 0.0
	for v in VOICES:
		if not await wait(room, float(v[0]) - t):
			return
		t = float(v[0])
		if room.active_waves.has("a4_k2") or room.cutscene:
			return
		_voice(room, v[1], Content.bubbles.get(v[2], []))

func _voice(room, from: Vector2, rows: Array) -> void:
	for i in rows.size():
		var text := Story.format_text(str(rows[i][1]))
		if i == 0:
			room.call_from(from, text, reading(text))
			continue
		if not await wait(room, 1.5):
			return
		var man: Enemy = null
		for a in room.actors:
			if a is Enemy and not a.dead and a.errand.get("kind", "") == "nail" and (man == null or absf(a.position.x - from.x) < absf(man.position.x - from.x)):
				man = a
		if man:
			room.call_out(man, text, reading(text))

## Two of them have been stopped, the third is still at Rosie's door. She does not fight on this street, she points with her bat.
func _tess_calls(room, my: Dictionary) -> void:
	var tess: NPC = room.find_npc("tess")
	if tess == null or not has("tess_met"):
		return
	if tess.held == "":
		tess.equip_weapon("bat")
	var stopped := func(e): return not is_instance_valid(e) or e.dead or my.broken.has(e.get_instance_id())
	while valid(room) and not my.over:
		await get_tree().physics_frame
		if my.men.size() < 3 or not stopped.call(my.men[0]) or not stopped.call(my.men[1]):
			continue
		if stopped.call(my.men[2]) or my.men[2].errand.is_empty() or not valid(room):
			return
		face(tess, 1)
		pose(tess, "point_up")
		await bubbles(room, "a4_nails_tess")
		if is_instance_valid(tess):
			pose(tess, "")
		return

# ---------------------------------------------------------------- a4_k2
## That fight is won, only the scene behind it is still to come (the game was closed in it).
func _line_beaten() -> bool:
	return GameState.waves.get(STREET, {}).has("a4_k2")

## Three men form a line by the fence and wait. Where they would appear in plain sight they come out of a house.
func _line_up(room) -> void:
	if room.npcs.any(func(n): return is_instance_valid(n) and n.has_meta("line")):
		return
	var spots: Array = LINE if room.player.position.x > 300.0 else LINE_BUS
	for i in spots.size():
		var at: Vector2 = spots[i]
		var n: NPC = room.spawn_npc("desk", LINE_LOOKS[i], at, {"mode": "idle", "talk": false, "facing": 1 if spots == LINE else -1})
		n.set_meta("line", i)
		if i == 1:
			n.equip_weapon("umbrella")
		if room.on_screen(n, -10) and not SceneFlow.is_black():
			n.position = Vector2(at.x, room.walk_top + 4.0)
			n.modulate.a = 0.0
			n.create_tween().tween_property(n, "modulate:a", 1.0, 0.4)
			_into_line(room, n, at, 0.3 * i)

func _into_line(room, n: NPC, at: Vector2, after: float) -> void:
	var dir := n.facing
	if await wait(room, after) and is_instance_valid(n):
		await walk(room, n, at, 70.0)
		if is_instance_valid(n):
			n.facing = dir

func a4_k2(room) -> void:
	while valid(room) and (not _idle(world) or room.combat_active() or (nails.get("room") == room and nails.get("talk", false))):
		await get_tree().physics_frame
	if not valid(room):
		return
	room.lock_exits(true, short("lock oq_kettle a4_k2"))
	if not _line_beaten():
		var line: Array = room.npcs.filter(func(n): return is_instance_valid(n) and n.has_meta("line"))
		await _swap(room, line, "a4_k2", 3)
		if not valid(room):
			return
		_first_in_line(room)
		_truce(room, 3.0)
		_queue_hint(room)
		await room.wave_over("a4_k2")
		if not valid(room):
			return
		save()                       # the fight counts from here on, also when the scene is closed in the middle
	# in a scene the beaten stay lying where they are: so it waits until the last one is gone, about two seconds
	await until(room, func(): return not room.actors.any(func(a): return is_instance_valid(a) and a is Enemy and a.dead), 3.0)
	while valid(room) and (room.combat_active() or not _idle(world)):      # a rush job that ends here: its thieves come first
		await get_tree().physics_frame
	if not await _at_ease(room):
		return
	if has("tess_met"):
		await a4_fence(room)
	else:
		await a4_fence_nomet(room)

## The words belong to whoever stands in front when they are due.
func _first_in_line(room) -> void:
	for row in Content.bubbles.get("a4_k2", []):
		var who: Actor = room.player
		if str(row[0]) != "nico":
			who = null
			for a in room.manners.lines[0] + room.actors.filter(func(x): return x is Enemy and x.wave_id == "a4_k2"):
				if is_instance_valid(a) and not a.dead:
					who = a
					break
			if who == null:
				return
		if not await bubble(room, who, str(row[1])) or not room.active_waves.has("a4_k2"):
			return

## They shuffle into place and nobody hits, unless he does.
func _truce(room, secs: float) -> void:
	var was: int = room.token_cap
	room.token_cap = 0
	for i in int(secs * 60.0):
		for k in 2:
			room.manners.poke_cd[k] = maxi(int(room.manners.poke_cd[k]), 60)
		if room.actors.any(func(a): return a is Enemy and a.wave_id == "a4_k2" and a.hp < a.max_hp):
			break
		await get_tree().physics_frame
		if not valid(room):
			return
	room.token_cap = was

## Once he has seen a man fall over another one, or when he has not after twelve seconds.
func _queue_hint(room) -> void:
	await until(room, func(): return not room.manners.falling.is_empty() or not room.active_waves.has("a4_k2"), 12.0)
	if valid(room) and room.active_waves.has("a4_k2"):
		hint("a4_hint_queue")

# ---------------------------------------------------------------- a4_fence
## Everything the scene gives, before its first word.
func _papers(with_list: bool) -> void:
	flag("a4_fence_open")
	GameState.give_key("clearance_order")
	GameState.give_key("rook_note")
	GameState.add_note("a4_order")
	GameState.add_note("a4_plan")
	if with_list:
		GameState.give_key("window_list")

func _got(id: String) -> void:
	toast(id, UIKit.MUSTARD)
	sound("pickup", -4.0)

## Dot goes in and Price, who has held the door, comes out with her cup.
func _door_change(room, dot: Actor) -> bool:
	if not await walk(room, dot, DOT_DOOR, 45.0):
		return false
	sound("door_bell")
	gone(room, "dot")
	var price := person(room, "price", DOT_DOOR + Vector2(6, 0), {"facing": -1})
	return await walk(room, price, Vector2(468, 250), 40.0)

func _hold_out(room, who: String) -> void:
	room.act(who, "offer")

## What Price says once the plan is on the table: the list (if he has none), the horse, Rook.
func _price_tells(room, list: bool, pieces: Array) -> bool:
	if list:
		_hold_out(room, "price")
		_got("a4_got_list")
		if not await wait(room, 0.5) or not await say(room, "a4_fence_list"):
			return false
	for i in pieces.size():
		var last: bool = i == pieces.size() - 1
		if not await say_with(room, pieces[i], {1: _hold_out.bind(room, "price")} if last else {}):
			return false
	_got("a4_got_note")
	return true

## He turns his head. The fence, the light in its cracks, no music.
func _look_west(room) -> bool:
	Audio.stop_music(0.6)
	room.focus_camera(240.0, 1.0)
	face(room.player, -1)
	face(figure(room, "tess"), -1)
	return await wait(room, 1.5)

func a4_fence(room) -> void:
	# all questions first: the scene itself hands out the list
	var cool := not has("tess_roof_done")
	var list := not GameState.has_key("window_list")
	open(room, 410.0, 1.15)
	_papers(list)
	Audio.duck_music(true)
	var p: Player = room.player
	var dot := person_near(room, "dot", Vector2(440, 242))
	face(dot, -1)
	var tess := _tess_from(room, 620.0)
	walk(room, tess, Vector2(424, 290), 85.0)
	if not await walk(room, p, Vector2(372, 286), pace(p, Vector2(372, 286))):
		return
	face(p, 1)
	if not await until(room, func(): return tess.scripted_anim != "walk", 6.0) and not valid(room):
		return
	face(tess, -1)
	if cool and not await say(room, "a4_fence_cool_1"):
		return
	var pot: Array = Content.bubbles.get("a4_fence_pot", [])
	if not await bubble(room, dot, str(pot[0][1])):
		return
	room.call_out(dot, str(pot[1][1]), reading(str(pot[1][1])))
	if not await wait(room, 1.3) or not await _door_change(room, dot):
		return
	face(figure(room, "price"), -1)
	if not await say_with(room, "a4_fence_law", {0: _hold_out.bind(room, "tess"), 2: stamps}):
		return
	_hold_out(room, "tess")
	_got("a4_got_order")
	if not await _price_steps_up(room):
		return
	if not await _price_tells(room, list, ["a4_fence_horse_list" if list else "a4_fence_horse", "a4_fence_rook"]):
		return
	if not await _look_west(room):
		return
	if cool and not await say(room, "a4_fence_cool_2"):
		return
	await a4_fence_down(room)

func a4_fence_nomet(room) -> void:
	var list := not GameState.has_key("window_list")
	open(room, 410.0, 1.15)
	flag("tess_met")
	flag("tess_out")
	_papers(list)
	Audio.stop_music(1.5)
	var p: Player = room.player
	var dot := person_near(room, "dot", Vector2(440, 242))
	face(dot, 1)
	if not await walk(room, p, Vector2(372, 286), pace(p, Vector2(372, 286))):
		return
	face(p, 1)
	var paper := Things.Notice.new()          # it lies under his left shoe
	paper.lies = SpriteLib.has_thing("order_lies")
	paper.position = Vector2(368, 285.6) if paper.lies else Vector2(366, 288)
	paper.lift = 1.0
	paper.scale = Vector2.ONE if paper.lies else Vector2(1.0, 0.5)
	room.world_node.add_child(paper)
	sound("door")                             # the shutter of Rosie's
	var tess := _tess_from(room, 640.0)
	if not await walk(room, tess, Vector2(424, 290), 62.0):
		return
	face_each_other(p, tess)
	face(dot, -1)
	if not await say(room, "a4_fence_nomet_pot"):
		return
	if not await walk(room, dot, DOT_DOOR, 80.0):
		return
	sound("door_bell")
	gone(room, "dot")
	if not await wait(room, 1.5):
		return
	if not await say(room, "a4_fence_nomet"):
		return
	if not await wait(room, 2.0):
		return
	if is_instance_valid(paper):
		paper.queue_free()
	pose(p, "pickup")
	sound("paper", -6.0)
	if not await wait(room, 0.6):
		return
	pose(p, "")
	_hold_out(room, "nico")
	if not await wait(room, 0.8):
		return
	room.act_end()
	_hold_out(room, "tess")
	sound("door_bell")
	var price := person(room, "price", DOT_DOOR, {"facing": -1})
	if not await walk(room, price, Vector2(468, 250), 40.0):
		return
	face(price, -1)
	if not await say_with(room, "a4_fence_law", {0: _hold_out.bind(room, "tess"), 2: stamps}):
		return
	_hold_out(room, "tess")
	_got("a4_got_order")
	if not await _price_steps_up(room):
		return
	if not await _price_tells(room, list, ["a4_fence_nomet_rook_list" if list else "a4_fence_nomet_rook"]):
		return
	if not await _look_west(room):
		return
	await a4_fence_down(room)

## Somebody goes to `at` from where he is, or is there already when nobody could see him come.
func person_near(room, id: String, at: Vector2) -> NPC:
	var n: NPC = room.find_npc(id)
	if n == null or not room.on_screen(n, 0):
		return person(room, id, at)
	walk(room, n, at, pace(n, at, 1.6))
	return n

## Tess comes along the street from the right, out of the picture, her bat on her shoulder.
func _tess_from(room, x: float) -> NPC:
	var t := person(room, "tess", Vector2(maxf(x, room.cam_right() + 30.0), 290))
	t.equip_weapon("bat")
	return t

func _price_steps_up(room) -> bool:
	if not await wait(room, 0.7):
		return false
	var price := person(room, "price", Vector2(468, 250))
	if not await walk(room, price, Vector2(452, 272), 45.0):
		return false
	face(price, -1)
	return true

# ---------------------------------------------------------------- a4_fence_down
## Half a minute without a text box: SKIP goes straight to the open street.
func a4_fence_down(room) -> void:
	GameState.set_stage("a4_pier")            # quietly: the new objective comes up when there is something to see
	save()
	var p: Player = room.player
	var tess := person(room, "tess", Vector2(424, 290))
	var price := person(room, "price", Vector2(452, 272))
	var had := [p.held, p.held_dur]           # what he carries comes back into his hands afterwards
	p.held = ""
	p.weapon_spr.visible = false
	Audio.stop_music(1.0)
	room.focus_camera(240.0, 1.0)
	for q in room.pickups.duplicate():        # nothing else lies where the two hammers lie
		if is_instance_valid(q) and HAMMERS.any(func(at): return q.position.distance_to(at) < 34.0):
			q.position.x += 100.0
	var hammers := HAMMERS.map(func(at): return room.spawn_weapon_pickup("mallet", at, -1, 0.0))
	var props: Array = []                     # what the scene puts into the street besides
	var cut := [false]
	var skipper := DateThings.Skipper.new()
	skipper.quiet = true
	skipper.room = room
	skipper.pressed.connect(func(): cut[0] = true)
	room.add_child(skipper)
	walk(room, price, Vector2(210, 250), 60.0)
	await _pull_it_down(room, tess, hammers, props, cut)
	if not valid(room):
		return
	skipper.queue_free()
	if cut[0]:
		await SceneFlow.fade_out(0.3)
		if not valid(room):
			SceneFlow.fade_in(0.3)
			return
		for h in hammers:
			if is_instance_valid(h):
				room.remove_pickup(h)
		for q in props:
			if is_instance_valid(q):
				q.queue_free()
		for b in room.bubbles.duplicate():
			if is_instance_valid(b):
				b.queue_free()
		p.position = AT_THE_FENCE[0]
		p.scripted_anim = ""
		face(p, -1)
		price.position = Vector2(210, 250)
		dot_comes_out(room)
		room.vis.refresh_state(0.0)
	gone(room, "tess")
	room.act_end()
	p.held = ""
	p.weapon_spr.visible = false
	if had[0] != "":
		p.equip_weapon(had[0], had[1])
	if cut[0]:
		await SceneFlow.fade_in(0.4)
		if not valid(room):
			return
	room.lock_exits(false)
	close(room)
	Audio.duck_music(false)
	world.play_room_music(4.0)
	stage("a4_pier")
	toast("a4_fence_open", UIKit.MUSTARD)

## Comes back when the last board is down and Tess has gone through, or at once when `cut` is set.
func _pull_it_down(room, tess: NPC, hammers: Array, props: Array, cut: Array) -> void:
	var p: Player = room.player
	var there := [false, false, false]
	_with_hammer(room, p, hammers[0], there, 0, cut)
	_with_hammer(room, tess, hammers[1], there, 1, cut)
	_beside(room, "a4_fence_down_1", there, 2, cut)
	await until(room, func(): return cut[0] or not false in there, 14.0)
	if not valid(room) or cut[0]:
		return
	var sun := Things.LowSun.new()
	sun.position = Vector2(0, room.walk_top + 0.5)
	room.world_node.add_child(sun)
	props.append(sun)
	for k in 3:
		for a in [[p], [tess], [p, tess]][k]:
			pose(a, "swing")
			a.anim = ""
		sound("nail_squeal", -4.0, 0.15)
		if not await _unless_cut(room, 0.35, cut):
			return
		var b := Things.Board.new()
		b.which = k
		b.position = Vector2(0, room.walk_top + 2.0 + k)
		b.from = Vector2(46.0 - k * 10.0, -52.0)
		b.to = Vector2(74.0 + k * 8.0, -30.0)      # upright against the wall, where the picture has the stack afterwards
		b.turn_to = PI * 0.5 + 0.10 - k * 0.05
		room.world_node.add_child(b)
		props.append(b)
		sun.to = (k + 1) / 3.0
		if k == 0:
			dot_comes_out(room)
		if not await _unless_cut(room, 0.45, cut):
			return
		sound("board", -7.0)
		room.spawn_fx("dust", Vector2(80, room.walk_top + 14.0), 0.0)
		pose(p, "")
		pose(tess, "")
		if k < 2 and not await _unless_cut(room, 0.8, cut):
			return
	world.hud.screen_flash(0.35)
	room.vis.refresh_state(1.2)               # the arch, the steps, the sea; the boards stand in the picture from now on
	for b in props:
		if is_instance_valid(b) and b != sun:
			b.hand_over(1.3 if SpriteLib.has_thing("fence_board") else 0.0)
	sun.out = true
	var gulls := Things.Gulls.new()
	gulls.position = Vector2(20, room.walk_top)
	room.fx_root.add_child(gulls)
	sound("gulls", -4.0)
	if not await _unless_cut(room, 1.2, cut):
		return
	for row in Content.bubbles.get("a4_fence_down_2", []):
		if not cut[0] and not await bubble(room, str(row[0]), str(row[1])):
			return
	if not await _unless_cut(room, 2.0, cut):
		return
	tess.equip_weapon("bat")
	var out := [false]
	(func():
		await walk(room, tess, Vector2(20, 268), 60.0)
		out[0] = true).call()
	await until(room, func(): return cut[0] or out[0], 14.0)

## A pause that SKIP ends. False: the room is gone, or he has skipped.
func _unless_cut(room, secs: float, cut: Array) -> bool:
	await until(room, func(): return cut[0], secs)
	return valid(room) and not cut[0]

## Bubbles that run beside a scene, with a tick in `done` when the last one is gone. After SKIP the next one is not said any more.
func _beside(room, id: String, done: Array, i: int, cut: Array = [false]) -> void:
	for row in Content.bubbles.get(id, []):
		if cut[0] or not await bubble(room, str(row[0]), str(row[1])):
			break
	done[i] = true

## A walk that SKIP ends where he is: otherwise it would lead him on when the street is open and the stick is the player's again.
func _walk_unless_cut(room, a: Actor, to: Vector2, speed: float, cut: Array) -> bool:
	a.scripted_anim = "walk"
	while valid(room) and is_instance_valid(a) and not cut[0] and a.position.distance_to(to) > speed / 60.0:
		if not get_tree().paused:
			var d := (to - a.position).normalized()
			if absf(d.x) > 0.1:
				a.facing = int(signf(d.x))
			a.position += d * speed / 60.0
		await get_tree().physics_frame
	if not valid(room) or not is_instance_valid(a) or cut[0]:
		return false
	a.position = to
	a.scripted_anim = ""
	return true

## On the way to the fence each of them picks a hammer up and turns it round.
func _with_hammer(room, a: Actor, hammer: Pickup, there: Array, i: int, cut: Array) -> void:
	var at: Vector2 = HAMMERS[i] + Vector2(8, 0)
	if not await _walk_unless_cut(room, a, at, pace(a, at, 2.8), cut):
		return
	pose(a, "pickup")
	if not await wait(room, 0.35) or cut[0]:
		return
	if is_instance_valid(hammer):
		room.remove_pickup(hammer)
	a.equip_weapon("mallet")
	sound("pickup", -8.0)
	pose(a, "")
	if not await _walk_unless_cut(room, a, AT_THE_FENCE[i], 60.0, cut):
		return
	face(a, -1)
	there[i] = true

func dot_comes_out(room) -> void:
	sound("door_bell", -8.0)
	var dot := person(room, "dot", DOT_DOOR)
	if await walk(room, dot, Vector2(176, 246), 105.0):
		face(dot, -1)
