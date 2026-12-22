extends Node
## Act IV (docs/ACT_FOUR.md), played in the real world scene. First part: what the act added to the engine, tried out in old rooms
## with made-up fights: arenas, waves a scene starts, streets entered from the east, marks on the ground, usable props, music that
## follows the story, bosses met from the other side, the longer bus list.
## Run: godot --headless --fixed-fps 60 res://tests/act_four_tests.tscn

var w: Node
var fails := 0
var passes := 0
var god := true
var auto_dialogue := true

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

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		if god and w and is_instance_valid(w) and w.room and w.room.player:
			w.room.player.hp = w.room.player.max_hp
			GameState.hp = GameState.max_hp()
		if auto_dialogue and w and is_instance_valid(w) and w.dialogue.active and not w.dialogue.choosing and i % 4 == 0:
			act("ui_accept", true)
			await get_tree().physics_frame
			act("ui_accept", false)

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

func nico() -> Player:
	return w.room.player

func start_world(setup: Callable) -> void:
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	for a in ["move_left", "move_right", "move_up", "move_down", "punch", "kick", "guard", "interact", "run", "jump"]:
		act(a, false)
	get_tree().paused = false
	GameState.reset_new_game()
	Story.busy = false
	setup.call()
	w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().create_timer(1.0).timeout
	await frames(10)

func at(id: String, spawn: String, flags: Array, stage: String) -> Callable:
	return func():
		for f in flags:
			GameState.set_flag(f)
			if f.begins_with("boss_"):
				GameState.bosses[f.substr(5)] = true
		GameState.stage = stage
		GameState.room = id
		GameState.spawn = spawn

func enemies() -> Array:
	return room().actors.filter(func(a): return a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY)

func kill_all() -> void:
	for e in enemies():
		e.hp = 0
		e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

## An enemy that only stands there, for measuring.
func dummy(x: float, y: float, id: String = "dogs_brawler") -> Enemy:
	var e: Enemy = room().spawn_enemy(id, Vector2(x, y), {"tier": 1})
	e.hold = true
	return e

## Empties a room of its own fights and people while something is measured in it; put the returned record back afterwards.
func quiet(id: String) -> Dictionary:
	var keep: Dictionary = Content.encounters.get(id, {}).duplicate(true)
	Content.encounters[id] = {}
	return keep

const ALL := ["boss_duke", "met_jett", "tess_met"]

func _ready() -> void:
	await get_tree().process_frame
	Settings.show_hints = false
	Settings.difficulty = "normal"
	await _arena()
	await _waves()
	await _marks()
	await _props_and_music()
	await _bosses()
	await _bus()
	print("ACT FOUR TESTS: %d passed, %d failed" % [passes, fails])
	get_tree().quit(1 if fails else 0)

# ------------------------------------------------------------------------------------------------ one part of a room
func _arena() -> void:
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var r := room()
	r.set_arena(500, 1000)
	check(r.edge_west() == 500.0 and r.edge_east() == 1000.0, "arena: edges")
	var p := nico()
	p.position = r.clamp_ground(Vector2(700, 290))
	act("move_left", true)
	act("run", true)
	await frames(260)
	act("move_left", false)
	act("run", false)
	check(p.position.x >= 500.0 and p.position.x < 560.0, "arena: Nico stops at its west edge (x %.0f)" % p.position.x)
	check(r.clamp_ground(Vector2(1300, 290)).x <= 1000.0, "arena: nothing lands outside it")
	var e := dummy(1200, 290)
	e.hold = false
	await until(func(): return e.position.x < 1000.0, 400)
	check(e.position.x < 1000.0, "arena: whoever starts outside can walk in (x %.0f)" % e.position.x)
	await frames(90)
	var half: float = r.view_width() * 0.5
	check(r.cam_x + half <= maxf(1000.0, 500.0 + half * 2.0) + 2.0, "arena: the camera stays on it (x %.0f)" % r.cam_x)
	r.clear_arena()
	check(r.edge_west() == 0.0 and r.edge_east() == r.width, "arena: cleared")
	Content.encounters["cm_canalwalk"] = keep

# ------------------------------------------------------------------------------------------------ waves
func _waves() -> void:
	var keep: Dictionary = Content.encounters["cm_canalwalk"].duplicate(true)
	Content.encounters["cm_canalwalk"] = {"waves": [
		{"id": "t_scene", "manual": true, "at": 200, "enemies": [{"id": "dogs_brawler", "x": 900, "y": 300, "facing": -1, "sprite": "dogs_flanker", "name": "Mr. Test"}, ["dogs_brawler", 1]]},
		{"id": "t_east", "at": 1200, "from_east": true, "enemies": [["dogs_flanker", 1]]}],
		"events": [{"id": "t_calm", "at": 1000, "calm": true}]}
	await start_world(at("cm_canalwalk", "x:1700", ALL, "epilogue"))
	var r := room()
	await frames(40)
	check(enemies().is_empty(), "waves: nothing starts by itself, and x 1700 has not passed 1200 from the east")
	nico().position = r.clamp_ground(Vector2(1190, 290))
	await until(func(): return not enemies().is_empty(), 200)
	check(enemies().size() == 1 and enemies()[0].arche_id == "flanker", "waves: from_east starts when Nico comes from the east")
	kill_all()
	await until(func(): return r.waves_done.has("t_east"), 400)
	r.start_wave("t_scene")
	var named := func(): return r.actors.filter(func(a): return a is Enemy and a.display_name == "Mr. Test")
	await until(func(): return enemies().size() >= 2, 400)
	var m: Array = named.call()
	check(m.size() == 1 and absf(m[0].position.x - 900.0) < 120.0, "waves: a placed fighter already stands there")
	check(m.size() == 1 and m[0].char_id == "dogs_flanker", "waves: with a look of his own")
	var over := [false]
	var wait := func():
		await r.wave_over("t_scene")
		over[0] = true
	wait.call()
	await frames(30)
	check(not over[0], "waves: wave_over waits")
	kill_all()
	await until(func(): return over[0], 600)
	check(over[0], "waves: wave_over returns when the last one is down")
	Content.encounters["cm_canalwalk"] = keep

# ------------------------------------------------------------------------------------------------ marks on the ground
func _marks() -> void:
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var r := room()
	for e in enemies():
		r.remove_actor(e)
	god = false
	var p := nico()
	p.position = r.clamp_ground(Vector2(700, 300))
	var y := p.position.y
	# a strip that hits both teams after its warning
	var e := dummy(760, y)
	var hp := p.hp
	var h := LaneHazard.strip(r, Rect2(500, y - 14, 500, 28), {"warn": 30, "share": 0.10})
	check(r.hazards.size() == 1 and r.hazards[0].rx == 250.0, "marks: listed for whoever wants to keep away")
	await frames(24)
	check(p.hp == hp and e.hp == e.max_hp, "marks: nothing happens during the warning")
	await frames(14)
	check(p.hp < hp and e.hp < e.max_hp, "marks: then it hits friend and foe")
	check(absf(float(hp - p.hp) / p.max_hp - 0.10) < 0.02, "marks: a share of full health, whatever the defence (%d of %d)" % [hp - p.hp, p.max_hp])
	check(r.hazards.is_empty() and r.lane_hazards.is_empty() and not is_instance_valid(h) or h.is_queued_for_deletion(), "marks: gone afterwards")
	await until(func(): return p.can_act(), 240)
	# jumping over it, standing beside it
	hp = p.hp
	LaneHazard.strip(r, Rect2(500, p.position.y + 20, 500, 20), {"warn": 10})
	await frames(20)
	check(p.hp == hp, "marks: beside the strip is safe")
	LaneHazard.strip(r, Rect2(500, p.position.y - 14, 500, 28), {"warn": 16})
	await frames(4)
	act("jump", true)
	await frames(2)
	act("jump", false)
	await frames(26)
	check(p.hp == hp, "marks: a jump clears it")
	await until(func(): return p.can_act(), 240)
	# pushed, without damage
	var x := p.position.x
	LaneHazard.strip(r, Rect2(0, p.position.y - 14, 1900, 28), {"warn": 10, "act": "push", "push": Vector2(90, 0), "over": 60, "look": "water", "arrow": Vector2.RIGHT})
	await frames(90)
	check(absf(p.position.x - x - 90.0) < 8.0 and p.hp == hp, "marks: the tide carries, 90 units and no damage (%.0f)" % (p.position.x - x))
	# a ring that follows, locks and lets a walker go
	var locked := [false]
	var ring := LaneHazard.ring(r, p.position + Vector2(100, 0), Vector2(44, 18), {"warn": 70, "lock": 30, "follow": p, "speed": 240.0, "share": 0.14})
	ring.locked.connect(func(): locked[0] = true)
	await until(func(): return ring.t >= 38, 60)
	check(ring.position.distance_to(p.position) < 12.0 and not locked[0], "marks: the ring follows")
	await until(func(): return locked[0], 10)
	check(locked[0] and ring.t <= 42, "marks: it locks and says so")
	var spot := ring.position
	act("move_right", true)
	act("run", true)
	await ring.struck
	act("move_right", false)
	act("run", false)
	check(p.hp == hp, "marks: walking off in time saves him")
	check(not is_instance_valid(ring) or ring.position == spot, "marks: a locked ring stays where it is")
	# a front that runs along the strip
	await until(func(): return p.can_act(), 200)
	p.position = r.clamp_ground(Vector2(1000, 300))
	hp = p.hp
	LaneHazard.strip(r, Rect2(700, p.position.y - 14, 600, 28), {"warn": 10, "front": 420.0, "arrow": Vector2.RIGHT, "share": 0.05})
	await frames(30)
	check(p.hp == hp, "marks: the front has not arrived yet")
	await frames(34)
	check(p.hp < hp, "marks: it arrives")
	# caught, called off, and the warning times
	var who := [null]
	await until(func(): return p.can_act() and p.is_hittable(), 300)
	LaneHazard.ring(r, p.position, Vector2(30, 12), {"warn": 5, "act": "launch", "share": 0.0, "on_catch": func(a): who[0] = a})
	await frames(12)
	check(who[0] == p and p.z > 0.0, "marks: thrown up, and the owner hears about it")
	await until(func(): return p.can_act(), 240)
	hp = p.hp
	LaneHazard.ring(r, p.position, Vector2(30, 12), {"warn": 20})
	r.clear_lane_hazards()
	await frames(30)
	check(p.hp == hp and r.lane_hazards.is_empty(), "marks: called off in time")
	check(LaneHazard.warning(70) == 70 and LaneHazard.warning([10, 20]) == 10, "marks: warning on normal")
	Settings.difficulty = "relaxed"
	check(LaneHazard.warning(70) >= 94 and LaneHazard.warning([10, 20]) == 20, "marks: longer on Relaxed")
	Settings.difficulty = "normal"
	god = true
	Content.encounters["cm_canalwalk"] = keep

# ------------------------------------------------------------------------------------------------ props that speak, music that follows
func _props_and_music() -> void:
	var keep: Dictionary = Content.rooms["int_rec"].duplicate(true)
	var n: int = keep.props.size()
	Content.rooms["int_rec"].props.append({"type": "crate", "x": 300, "y": 250, "talk": [["t_never", "nothing"], ["", "t_use"]], "label": "The machine"})
	Content.rooms["int_rec"].props.append({"type": "crate", "x": 380, "y": 250, "requires": "t_never"})
	Content.rooms["int_rec"].props.append({"type": "crate", "x": 420, "y": 250, "hide_if": "boss_duke"})
	Content.rooms["int_rec"]["music_if"] = [["t_quiet", ""], ["t_loud", "boss"]]
	var used := [null]
	Story.prop_uses["t_use"] = func(_r, pr): used[0] = pr
	await start_world(at("int_rec", "south", ALL, "epilogue"))
	var r := room()
	check(r.props.size() == n + 1, "props: requires and hide_if leave them out (%d of %d)" % [r.props.size(), n + 1])
	var pr: Prop = r.props.back()
	check(pr.index == n and pr.can_use(), "props: indexes stay those of the list")
	nico().position = pr.position + Vector2(0, 10)
	var ctx := r.find_context(nico())
	check(ctx.get("label", "") == "The machine" and ctx.get("node") == pr, "props: the Action button offers it")
	r.talk_to(pr)
	await frames(3)
	check(used[0] == pr, "props: using it starts the scene behind it")
	check(Audio.current_music() == keep.get("music", "safe_hub") or not Audio.unlocked, "music: the room's own")
	check(GameState.pick([["t_quiet", ""], ["t_loud", "boss"]], "x") == "x", "pick: nothing holds")
	GameState.set_flag("t_loud")
	check(GameState.pick([["t_quiet", ""], ["t_loud", "boss"]], "x") == "boss", "pick: the first that holds")
	GameState.set_flag("t_quiet")
	check(GameState.pick([["t_quiet", ""], ["t_loud", "boss"]], "x") == "", "pick: an empty name is an answer")
	Story.prop_uses.erase("t_use")
	Content.rooms["int_rec"] = keep

# ------------------------------------------------------------------------------------------------ bosses
func _bosses() -> void:
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:1000", ALL, "epilogue"))
	var r := room()
	for e in enemies():
		r.remove_actor(e)
	GameState.set_flag("otto_intro_seen")
	nico().position = r.clamp_ground(Vector2(1000, 290))
	Story.start_boss(r, {"id": "otto", "from_east": true})
	await frames(5)
	var b: Array = r.boss_actors
	check(b.size() == 1 and b[0].position.x < 900.0 and b[0].facing == 1, "boss: from the east he stands on the left and looks right")
	r.set_arena(600, 1200)
	LaneHazard.ring(r, Vector2(700, 290), Vector2(30, 12), {"warn": 400})
	r.boss_actors.clear()
	r.boss_active = false
	r.clear_arena()
	r.clear_lane_hazards()
	r.lock_exits(false)
	r.focus_camera(900, 1.3)
	await frames(120)
	check(absf(r.camera.zoom.x - 1.3) < 0.03, "camera: a scene's own zoom (%.2f)" % r.camera.zoom.x)
	r.release_camera()
	await frames(150)
	check(r.camera.zoom.x < 1.25, "camera: and back")
	Content.encounters["cm_canalwalk"] = keep

# ------------------------------------------------------------------------------------------------ the bus
func _bus() -> void:
	var keep: Dictionary = Content.services.bus.duplicate(true)
	Content.services.bus["stops_if"] = {"fr_bridge": "t_never"}
	await start_world(at("oq_kettle", "x:200", ALL, "epilogue"))
	w.open_bus()
	await frames(6)
	var texts := []
	for b in w.top_menu()._all_buttons(w.top_menu()):
		texts.append(b)
	check(texts.size() == 5, "bus: a stop whose condition fails is not on the list (%d buttons)" % texts.size())
	w.close_all_menus()
	Content.services.bus = keep
	for id in ["iy_spur", "fr_dockgate"]:
		Content.services.bus.stops[id] = id
	w.open_bus()
	await frames(6)
	var menu: Node = w.top_menu()
	check(menu._all_buttons(menu).size() == 8, "bus: seven lines and the close button")
	check(menu.root_panel.size.y <= 352.0, "bus: a long list scrolls inside the frame (%.0f high)" % menu.root_panel.size.y)
	w.close_all_menus()
	for id in ["iy_spur", "fr_dockgate"]:
		Content.services.bus.stops.erase(id)
