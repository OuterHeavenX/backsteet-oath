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

const PARTS := ["arena", "waves", "marks", "props_and_music", "bosses", "bus", "queue", "second_man", "shows", "errands", "bands", "double_play", "moving_parts", "screen", "two_files", "quiet_walk", "groups", "small_rules"]

func _ready() -> void:
	await get_tree().process_frame
	Settings.show_hints = false
	Settings.difficulty = "normal"
	var only := OS.get_environment("ONLY").split(",", false)      # ONLY=queue,shows runs these parts alone
	for part in PARTS:
		if only.is_empty() or part in only:
			await call("_" + part)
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
	var open_now := func(x): return not x.has("requires")      # Sam's letter only lies there after the fourth act
	var n: int = keep.props.filter(open_now).size()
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
	check(pr.index == keep.props.size() and pr.can_use(), "props: indexes stay those of the list")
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
	var all: int = Content.services.bus.stops.size()
	Content.services.bus["stops_if"] = {"fr_bridge": "t_never"}
	await start_world(at("oq_kettle", "x:200", ALL, "epilogue"))
	w.open_bus()
	await frames(6)
	var texts := []
	for b in w.top_menu()._all_buttons(w.top_menu()):
		texts.append(b)
	check(texts.size() == all, "bus: a stop whose condition fails is not on the list (%d buttons)" % texts.size())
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
	# not in the middle of the date: the way to the street is shut too
	for st in [["a4_date", "bw_steps", false], ["a4_fair", "bw_steps", true], ["a4_date", "oq_kettle", true]]:
		await start_world(at(st[1], "x:200", ALL + ["bw_gate_open"], st[0]))
		w.open_bus()
		await frames(4)
		check((w.top_menu() != null) == st[2], "bus: %s in stage %s: %s" % [st[1], st[0], "runs" if st[2] else "not tonight"])
		w.close_all_menus()
	# and whoever has a job to do tonight may leave it until morning: the journal says so
	Quests.start("harold1")
	GameState.stage = "a4_date"
	check(Quests.step_text("harold1").ends_with("It can wait until morning."), "the journal: tonight the jobs rest (%s)" % Quests.step_text("harold1"))
	GameState.stage = "a4_fair"
	check(not "morning" in Quests.step_text("harold1"), "the journal: and before that they do not")

# ------------------------------------------------------------------------------------------------ the gangs' manners
## Gangs with the rules of Act IV and somebody else's clothes.
func _gangs() -> void:
	if not Content.enemies.gangs.has("desk"):
		Content.enemies.gangs["desk"] = {"name": "The Front Desk", "weapons": ["bat"], "throw": "bottle", "queue": true, "next": ["Next, please."], "says": {"brawler": ["Allow me, sir."]}}
	if not Content.enemies.gangs.has("strands"):
		Content.enemies.gangs["strands"] = {"name": "The Strands", "weapons": ["bat"], "throw": "bottle", "announce": true, "calls": {"any": ["Ladies and gentlemen!"]}}

func fighter(id: String, x: float, y: float, opts: Dictionary = {}) -> Enemy:
	var o := {"tier": 7, "sprite": "grays_brawler"}
	o.merge(opts, true)
	return room().spawn_enemy(id, Vector2(x, y), o)

func _queue() -> void:
	_gangs()
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var r := room()
	var p := nico()
	p.position = r.clamp_ground(Vector2(700, 290))
	var men: Array = []
	for i in 4:
		men.append(fighter("desk_brawler", 880 + i * 30, 262 + i * 14))
	men.append(fighter("desk_flanker", 1010, 330))
	check(men[0].queues and not men[4].queues, "queue: the valet does not stand in line")
	var together := 0
	var most := 0
	var seen := 0
	for i in 260:
		await frames(1)
		var att := men.filter(func(e): return e.token).size()
		most = maxi(most, att)
		if i > 150 and r.manners.lines[0].size() == 4:
			seen += 1
			var first: Enemy = r.manners.lines[0][0]
			var ok := true
			for k in range(1, 4):
				var m: Enemy = r.manners.lines[0][k]
				if absf(m.position.y - first.position.y) > 14.0 or absf(absf(m.position.x - first.position.x) - 26.0 * k) > 24.0:
					ok = false
			together += 1 if ok else 0
	check(seen > 20 and together > seen / 3, "queue: they stand in line behind the first man (%d of %d ticks)" % [together, seen])
	check(most <= 2 and r.manners.lines[1].is_empty(), "queue: one line, never more than two attack (%d)" % most)
	# a bowling alley: a blow that travels knocks down the first, and the rest go over one after the other
	await _line_up(men, 800, 290)
	men[4].position = r.clamp_ground(Vector2(1100, 330))
	var hp0: int = men[3].hp
	men[0].receive_hit(p, {"knockdown": true, "kb": 100, "launch": 110, "sfx": "punch_heavy"}, 5.0, 1)
	var downs: Array = await _downs(men)
	check(downs[0] >= 0 and downs[1] < 0 and downs[2] < 0, "queue: an ordinary knockdown fells only the man it hits %s" % [downs])
	await _line_up(men, 800, 290)
	men[0].receive_hit(p, Content.attack("run_punch"), 5.0, 1)
	downs = await _downs(men)
	check(downs[0] >= 0 and downs[1] > downs[0] and downs[2] > downs[1] and downs[3] > downs[2], "queue: a running punch topples the line like dominoes %s" % [downs])
	var hurt: int = hp0 - men[3].hp
	var kick: float = p.calc_raw({"power": 12.0}) * men[3].defense_factor()
	check(men[4].state != "knockdown" and absf(hurt - kick) <= 2.0, "queue: only those behind him, each as hard as a kick (%d, %.1f)" % [hurt, kick])
	# something thrown bowls the first one over although a bottle alone never would
	await _line_up(men, 860, 290)
	p.position = r.clamp_ground(Vector2(740, 290))
	p.facing = 1
	p.equip_weapon("bottle")
	p.throw_held()
	check(await until(func(): return men[2].state == "knockdown", 90), "queue: a bottle thrown at the first fells the line")
	# the head goes down for good: the next steps up
	for e in men:
		e.hold = false
	await until(func(): return r.manners.lines[0].size() >= 3, 300)
	if r.manners.lines[0].size() >= 2:
		var head: Enemy = r.manners.lines[0][0]
		head.position.x = p.position.x + 160.0
		head.queues = false        # he leaves without falling into the others
		head.hp = 0
		head.take_damage_and_react(p, {"knockdown": true, "kb": 60, "launch": 100}, 0.0, -1, false)
		await frames(8)
		var l: Array = r.manners.lines[0]
		check(l.size() > 0 and l[0] != head and (l[0].keen > 0 or l[0].token), "queue: the next one steps up")
	Content.encounters["cm_canalwalk"] = keep

## The men stand still in a line, one behind the other, ready to be hit.
func _line_up(men: Array, x: float, y: float) -> void:
	for e in men:
		e.hold = true
	await until(func(): return men.all(func(e): return e.state == "idle" and e.invuln <= 0), 300)
	for i in 4:
		men[i].position = room().clamp_ground(Vector2(x + 26 * i, y))
		men[i].invuln = 0
	await frames(2)

## After how many ticks each of the first four goes down (-1: not at all).
func _downs(men: Array) -> Array:
	var out: Array = [-1, -1, -1, -1]
	for i in 40:
		await frames(1)
		for k in 4:
			if out[k] < 0 and men[k].state == "knockdown":
				out[k] = i
	return out

func _second_man() -> void:
	_gangs()
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var r := room()
	var p := nico()
	var men: Array = [fighter("desk_brawler", 760, 290), fighter("desk_brawler", 790, 290)]
	await frames(2)
	# the first one stands still in front of him, the second pokes past
	var pokes := 0
	var hits := 0
	var fell := false
	var last := false
	r.token_cap = 0
	for i in 500:
		p.position = r.clamp_ground(Vector2(700, 290))
		if r.manners.lines[0].size() == 2:
			var a: Enemy = r.manners.lines[0][0]
			var b: Enemy = r.manners.lines[0][1]
			a.position = r.clamp_ground(Vector2(728, 290))
			if b.state != "attack":
				b.position = r.clamp_ground(Vector2(754, 290))
			var now := b.state == "attack" and b.atk_id == "e_poke"
			if now and not last:
				pokes += 1
			last = now
		var was := p.state
		await frames(1)
		hits += 1 if p.state == "hurt" and was != "hurt" else 0      # (these tests keep his health full)
		fell = fell or p.state == "knockdown"
	check(pokes >= 2 and pokes <= 4, "second man: he pokes past the first every 150 ticks (%d in 500)" % pokes)
	check(hits >= 2 and not fell, "second man: it reaches Nico and does not floor him (%d)" % hits)
	Settings.difficulty = "relaxed"
	r.manners.poke_cd = [0, 0]
	var poked := false
	for i in 200:
		p.position = r.clamp_ground(Vector2(700, 290))
		await frames(1)
		poked = poked or men.any(func(e): return e.atk_id == "e_poke" and e.state == "attack")
	check(not poked and r.manners.count() == 1, "second man: on Relaxed he only waits")
	Settings.difficulty = "normal"
	# a strong save meets two lines, one on each side
	await start_world(at("cm_canalwalk", "x:700", ALL + ["a4_band1"], "epilogue"))
	r = room()
	p = nico()
	men = []
	for i in 4:
		men.append(fighter("desk_brawler", 860 + i * 30, 270 + i * 12))
	var both := 0
	for i in 600:
		p.position = r.clamp_ground(Vector2(700, 290))
		p.hp = p.max_hp
		await frames(1)
		var m: Manners = r.manners
		if m.lines[0].size() == 2 and m.lines[1].size() == 2 and signf(m.lines[0][0].position.x - p.position.x) != signf(m.lines[1][0].position.x - p.position.x):
			both += 1
	check(both > 200, "second line: against a strong save they come from both sides (%d of 600 ticks)" % both)
	Content.encounters["cm_canalwalk"] = keep

func _shows() -> void:
	_gangs()
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var r := room()
	var p := nico()
	p.position = r.clamp_ground(Vector2(700, 290))
	var e := fighter("strands_brawler", 730, 290)
	check(e.announces, "show: the Strands announce")
	var called := -1
	var struck := -1
	var bow := 0
	var guarded := false
	for i in 900:
		await frames(1)
		if called < 0 and e.calling > 0:
			called = i
			check(r.bubbles.size() > 0, "show: the call is in a bubble")
			await frames(1)
		if called >= 0 and struck < 0 and e.state == "attack":
			struck = i
		if e.bow_t > 0:
			bow += 1
			guarded = guarded or e.state == "guard"
		elif bow > 0:
			break
		p.position = r.clamp_ground(Vector2(700, 290))
	check(called >= 0 and struck - called >= 20, "show: the move comes a moment after the call (%d, %d)" % [called, struck])
	check(bow >= 18 and bow <= 22 and not guarded, "show: a bow of 20 ticks after a hit (%d)" % bow)
	# a hit in the middle of the announcement ends it
	e.calling = 20
	e.call_for = "e_jab"
	e.receive_hit(p, {"kb": 40, "sfx": "punch_light"}, 2.0, 1)
	check(e.calling == 0 and e.call_for == "", "show: a hit ends the announcement")
	Content.encounters["cm_canalwalk"] = keep

func _errands() -> void:
	_gangs()
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:300", ALL, "epilogue"))
	var r := room()
	var p := nico()
	p.position = r.clamp_ground(Vector2(300, 330))
	var log: Array = []
	Story.errand_calls["test_nail"] = func(_room, _e, event, i): log.append([event, i])
	var job := {"kind": "test_nail", "ticks": 60, "again": true, "spots": [[520, 240], [620, 240], [720, 240]]}
	var a := fighter("desk_brawler", 560, 250, {"errand": job})
	var b := fighter("desk_brawler", 700, 250, {"errand": job})
	await frames(5)
	check(a.errand_i != b.errand_i and a.errand_i >= 0, "errand: each takes a place of his own (%d, %d)" % [a.errand_i, b.errand_i])
	check(await until(func(): return log.size() >= 2, 400), "errand: they get it done")
	check(await until(func(): return log.size() >= 3 and a.errand.is_empty() and b.errand.is_empty(), 600), "errand: all three places, then they join the fight (%s)" % [log])
	check(log.all(func(l): return l[0] == "done"), "errand: nobody was disturbed")
	r.errand_done.clear()
	log.clear()
	var c := fighter("desk_brawler", 900, 250, {"errand": {"kind": "test_nail", "ticks": 200, "spots": [[900, 240]]}})
	await frames(40)
	c.receive_hit(p, {"kb": 40, "sfx": "punch_light"}, 2.0, 1)
	check(c.errand.is_empty() and log.size() == 1 and log[0][0] == "broken", "errand: one hit stops him")
	var d := fighter("desk_brawler", 940, 250, {"errand": {"kind": "test_nail", "ticks": 200, "keep": true, "spots": [[940, 240]]}})
	await frames(40)
	d.receive_hit(p, {"kb": 40, "sfx": "punch_light"}, 2.0, 1)
	check(not d.errand.is_empty() and d.errand_t == 0, "errand: a stubborn one starts over")
	Story.errand_calls.erase("test_nail")
	Content.encounters["cm_canalwalk"] = keep

func _bands() -> void:
	_gangs()
	var keep := quiet("cm_canalwalk")
	var hp: Array = []
	var react: Array = []
	var cap: Array = []
	for band in 3:
		var flags: Array = ALL.duplicate()
		if band > 0:
			flags.append("a4_band%d" % band)
		await start_world(at("cm_canalwalk", "x:300", flags, "epilogue"))
		var r := room()
		var men: Array = []
		for i in 5:
			men.append(fighter("desk_flanker", 900 + i * 40, 250 + i * 12))
			men[-1].hold = true
		hp.append(men[0].max_hp)
		react.append(men[0].react)
		cap.append(men.filter(func(e): return r.request_token(e)).size())
		r.tokens.clear()
		if band == 2:
			Settings.difficulty = "relaxed"
			check(men.filter(func(e): return r.request_token(e)).size() == 1, "band: Relaxed ignores the third attacker")
			r.tokens.clear()
			Settings.difficulty = "normal"
			var old := r.spawn_enemy("dogs_brawler", Vector2(1000, 300), {"tier": 3})
			check(not old.banded() and old.tier == 3, "band: the old gangs stay as they are")
	check(cap == [2, 3, 3], "band: two attackers, or three (%s)" % [cap])
	check(hp[0] == hp[1] and hp[2] > hp[0], "band: more health only in the second (%s)" % [hp])
	check(react[1] <= react[0] and react[2] <= react[0], "band: quicker reactions (%s)" % [react])
	Content.encounters["cm_canalwalk"] = keep

func _double_play() -> void:
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:500", ALL, "epilogue"))
	var r := room()
	var p := nico()
	p.position = r.clamp_ground(Vector2(500, 290))
	p.facing = 1
	var tess: NPC = r.spawn_npc("tess", "tess", Vector2(450, 300), {"mode": "batter", "talk": false})
	tess.equip_weapon("bat")
	r.batter = tess
	await frames(60)
	check(tess.position.x < p.position.x, "double play: she keeps a step behind him")
	p.equip_weapon("bottle")
	check(await until(func(): return absf(tess.position.x - 570.0) < 8.0 and absf(tess.position.y - 290.0) < 8.0, 240), "double play: she steps in front of him when he has something to throw (%s)" % tess.position)
	var a := dummy(720, 290)
	var b := dummy(790, 294)
	var c := dummy(760, 330)
	await frames(4)
	p.throw_held()
	var best := 0.0
	for i in 60:
		await frames(1)
		for pr in r.projectiles:
			best = maxf(best, absf(pr.vx))
	check(best > 380.0, "double play: the throw flies on faster (%.0f)" % best)
	check(a.state in ["knockdown", "getup"] and b.state in ["knockdown", "getup"], "double play: everybody in the lane goes down (%s %s)" % [a.state, b.state])
	check(c.state == "idle", "double play: nobody outside it")
	r.batter = null
	p.equip_weapon("bottle")
	var d := dummy(640, 290)
	await until(func(): return a.state == "idle", 200)
	tess.position = Vector2(560, 290)
	var before: int = d.hp
	p.throw_held()
	await frames(40)
	check(d.hp < before and d.state != "knockdown", "double play: without her a throw is a throw")
	Content.encounters["cm_canalwalk"] = keep

# ------------------------------------------------------------------------------------------------ wheels, rides, captions
func _moving_parts() -> void:
	await start_world(at("oq_kettle", "x:700", ALL, "epilogue"))
	var r := room()
	var life: RoomLife = r.vis.life
	var pic := "../_life/bird2.webp"
	life._make_spin({"type": "spin", "name": "test", "file": pic, "x": 700, "y": 150, "density": 2, "squash": 0.25, "speed": 60, "copies": 12, "pivot": [0, 0],
		"hang": [{"files": [pic], "count": 10, "r": 100, "density": 2, "ring": true, "skip": [3], "bob": [3, 2.0]},
			{"files": [pic], "count": 10, "r": 60, "density": 2, "ring": true, "z_near": 3, "z_far": 1}]})
	var wheel: Sprite2D = life.spins[-1].spr
	check(wheel.get_child_count() == 11, "wheel: one slice used twelve times")
	var horses: Array = life.drifts.filter(func(d): return d.get("wheel") == wheel)
	check(horses.size() == 19, "carousel: two rings of ten, one place empty (%d)" % horses.size())
	await frames(20)
	var ok := true
	var ways := {}
	for h in horses:
		var s: Sprite2D = h.spr
		var a: float = h.at + wheel.rotation
		ok = ok and s.z_index == (h.z_near if sin(a) > 0.0 else h.z_far) and absf(s.position.x - cos(a) * h.r) < 0.5
		if absf(sin(a)) > 0.3:
			ways["%s %s" % [sin(a) > 0.0, s.scale.x > 0.0]] = true
	check(ok, "carousel: the near half in front, everybody at their place")
	check(ways.size() == 2 and not (ways.has("true true") and ways.has("false true")), "carousel: the far half runs the other way %s" % [ways.keys()])
	var a0 := life.spin_angle("test")
	await frames(30)
	check(life.spin_angle("test") != a0, "wheel: it turns")
	var there: Array = life._facing("../_life/train2_el.webp", 1.0)
	var back: Array = life._facing("../_life/train2_el.webp", -1.0)
	check(there[0] != null and back[0] != null and there[0] != back[0] and float(back[1]) == 1.0 and float(back[2]) == -1.0,
		"train: its own picture for the way left, not a mirrored one")
	var plain: Array = life._facing("../_life/gull2.webp", -1.0)
	check(plain[0] != null and float(plain[1]) == -1.0 and float(plain[2]) == 1.0, "a gull has no second picture: mirrored")
	life.set_spin("test", 0.0, 0.3)
	await frames(40)
	a0 = life.spin_angle("test")
	await frames(20)
	check(is_equal_approx(life.spin_angle("test"), a0), "wheel: the story can stop it")
	var far: Dictionary = r.vis.layers.filter(func(L): return L.name != "base")[0]
	r.vis.rise([far.name], 60.0, 0.5)
	await frames(45)
	check(is_equal_approx((far.node as Node2D).position.y, 60.0), "ride: the far picture sinks (%.1f)" % (far.node as Node2D).position.y)

func _screen() -> void:
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	auto_dialogue = false
	var done := [false]
	var talk := func():
		await w.say_lines([["narrator", "neutral", "One.", {"hold": 0.2}], ["narrator", "neutral", "Two.", {"until": 2.0}], ["narrator", "neutral", "Three."]])
		done[0] = true
	talk.call()
	check(await until(func(): return w.dialogue.idx == 1, 180), "captions: a line goes on by itself")
	check(w.dialogue.hint.text == "", "captions: no word about tapping")
	check(await until(func(): return w.dialogue.idx == 2, 240) and w.dialogue.play_t >= 1.95, "captions: a line that waits for its moment (%.2f)" % w.dialogue.play_t)
	await frames(60)
	check(not done[0] and w.dialogue.idx == 2, "captions: an ordinary line waits for the player")
	act("ui_accept", true)
	await frames(2)
	act("ui_accept", false)
	await frames(20)
	act("ui_accept", true)
	await frames(2)
	act("ui_accept", false)
	await frames(6)
	check(done[0], "captions: and goes on when asked")
	auto_dialogue = true
	w.hud.set_bulbs(3, 12)
	check(w.hud.bulbs.visible and w.hud.bulbs_lit == 3.0, "lamps: shown as they are")
	w.hud.set_bulbs(4, 12)
	await frames(60)
	check(is_equal_approx(w.hud.bulbs_lit, 4.0), "lamps: the next one goes on")
	w.hud.set_bulbs(0, 0)
	check(not w.hud.bulbs.visible, "lamps: gone")
	# a device that cannot keep up is told once what helps
	var helps := func() -> int: return w.hud.toast_box.get_children().filter(func(p): return "Running slow" in str(p.get_meta("said", [""])[0])).size()
	var play := func(fps: float, secs: float):
		for i in int(fps * secs):
			PerfStats.tick(1.0 / fps, true)
	Settings.slow_told = false
	PerfStats.start_pieces()  # the clock of the pieces has run through all the parts before this one
	play.call(60.0, 30.0)
	await frames(3)
	check(not PerfStats.struggling() and helps.call() == 0, "slow device: nothing is said while the game runs well")
	play.call(30.0, 11.0)
	play.call(60.0, 6.0)
	play.call(30.0, 11.0)
	await frames(3)
	check(helps.call() == 0, "slow device: a few slow seconds are no reason")
	play.call(30.0, 6.0)
	await frames(3)
	check(PerfStats.struggling() and helps.call() == 1 and Settings.slow_told, "slow device: a quarter of a minute is")
	await frames(30)
	check(helps.call() == 1, "slow device: said once")
	PerfStats.slow_pieces = 0
	Content.encounters["cm_canalwalk"] = keep

## The web version: a street whose pictures are still on their way (Packs). Here the file is only pretended.
func _two_files() -> void:
	var keep := quiet("cm_canalwalk")
	var keep2 := quiet("cm_pier")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	check(Packs.packs.is_empty() and Packs.missing("cm_pier").is_empty(), "two files: nothing to wait for on a computer")
	var pack := {"file": "none.pck", "size": 1000, "rooms": ["cm_pier"], "state": "loading", "got": 420, "pause": 0.0}
	Packs.packs = [pack]
	check(Packs.missing("cm_canalwalk").is_empty() and Packs.missing("cm_pier") == pack, "two files: which street is missing")
	w.change_room("cm_pier", "west")
	await frames(90)
	check(room().room_id == "cm_canalwalk" and Packs._screen.visible and "42%" in Packs._text.text, "two files: the door waits and says so (%s)" % Packs._text.text)
	if OS.has_environment("PACKS_SHOT"):
		get_viewport().get_texture().get_image().save_png(OS.get_environment("PACKS_SHOT"))
	pack.state = "ready"
	check(await until(func(): return room() != null and room().room_id == "cm_pier" and not w.transitioning, 120) and not Packs._screen.visible, "two files: and opens when it is there")
	Packs.packs = []
	Content.encounters["cm_canalwalk"] = keep
	Content.encounters["cm_pier"] = keep2

func _quiet_walk() -> void:
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var p := nico()
	p.position = room().clamp_ground(Vector2(700, 290))
	p.equip_weapon("bat")
	p.set_calm({"pose": "victory", "speed": 60, "keys": ["kick"]})
	check(p.held == "", "quiet: he puts the bat down")
	act("move_right", true)
	act("run", true)
	await frames(60)
	act("run", false)
	var fast := absf(p.vel.x)
	check(fast > 50.0 and fast < 62.0 and p.scripted_anim == "victory", "quiet: he strolls in his pose (%.0f)" % fast)
	act("punch", true)
	await frames(3)
	act("punch", false)
	act("jump", true)
	await frames(3)
	act("jump", false)
	check(p.state in ["idle", "walk"], "quiet: no punches, no jumps (%s)" % p.state)
	act("kick", true)
	await frames(2)
	act("kick", false)
	check(p.consume("kick") and not p.consume("punch"), "quiet: the scene gets the button it asked for")
	act("move_right", false)
	p.set_calm({"pose": "victory", "speed": 0})
	await frames(30)
	var x := p.position.x
	act("move_left", true)
	await frames(30)
	act("move_left", false)
	check(absf(p.position.x - x) < 1.0, "quiet: whoever sits does not walk")
	p.set_calm({})
	act("punch", true)
	await frames(4)
	act("punch", false)
	check(p.state == "attack", "quiet: afterwards everything works again")
	Content.encounters["cm_canalwalk"] = keep

## How groups of fighters arrive: the sides of a street walked westward, the pauses between them, the ones who jump
## down from above, and a door that shuts in front of the rest.
func _groups() -> void:
	_gangs()
	var S := {"sprite": "grays_brawler"}
	var row := func(more: Dictionary) -> Dictionary:
		var o := {"id": "strands_brawler", "sprite": "grays_brawler", "tier": 7}
		o.merge(more, true)
		return o
	var keep := quiet("cm_canalwalk")
	Content.encounters["cm_canalwalk"] = {"waves": [
		{"id": "west", "manual": true, "from_east": true, "enemies": [row.call({}), row.call({}), row.call({}), row.call({}), row.call({}), row.call({})]},
		{"id": "there", "manual": true, "enemies": [row.call({"x": 600, "y": 250}), row.call({"x": 640, "y": 300}), row.call({"x": 1000, "y": 270})]},
		{"id": "lift", "manual": true, "gap": 40, "lock": true, "enemies": [row.call({"x": 1200, "y": 260}), row.call({"x": 1200, "y": 260}), row.call({"x": 1200, "y": 260}), row.call({"x": 1200, "y": 260})]},
		{"id": "drop", "manual": true, "drop": 45, "enemies": [row.call({}), row.call({})]}]}
	await start_world(at("cm_canalwalk", "x:1000", ALL, "epilogue"))
	var r := room()
	var p := nico()
	p.position = r.clamp_ground(Vector2(1000, 300))
	r.start_wave("west")
	var sides: Array = r.wave_queue.map(func(q): return q[3])
	check(sides == ["left", "left", "right", "left", "left", "right"], "groups: westward they come from the front, every third from behind %s" % [sides])
	check(r.wave_queue[1][0] - r.wave_queue[0][0] == 28, "groups: 28 ticks apart")
	r.wave_queue.clear()
	r.active_waves.clear()
	r.start_wave("there")
	await frames(3)
	var xs: Array = r.actors.filter(func(a): return a is Enemy).map(func(a): return roundi(a.position.x / 20.0) * 20)
	xs.sort()
	check(xs == [600, 640, 1000], "groups: who has a place stands there from the first moment %s" % [xs])
	for a in r.actors.duplicate():
		if a is Enemy:
			r.remove_actor(a)
	r.active_waves.clear()
	# the lift: two step in, the door shuts, two stay outside; when the two are down the wave is over
	r.start_wave("lift")
	check(r.exits_locked, "groups: the exits are locked meanwhile")
	await frames(60)
	var inside: Array = r.actors.filter(func(a): return a is Enemy)
	var out: int = r.close_wave("lift")
	check(inside.size() == 2 and out == 2, "groups: the door shuts in front of the rest (%d in, %d out)" % [inside.size(), out])
	for e in inside:
		e.hp = 0
		e.take_damage_and_react(p, {"knockdown": true, "kb": 60, "launch": 100}, 0.0, 1, false)
	check(await until(func(): return not r.active_waves.has("lift"), 60) and not r.exits_locked, "groups: and it ends with those who got in")
	await frames(100)
	# from above
	p.position = r.clamp_ground(Vector2(1000, 300))
	r.start_wave("drop")
	await frames(4)
	var marks: Array = r.world_node.get_children().filter(func(c): return c is DropMark)
	check(marks.size() == 1 and r.combat_active() and r.actors.filter(func(a): return a is Enemy and not a.dead).is_empty(), "groups: a shadow first")
	var spot: Vector2 = marks[0].position if not marks.is_empty() else Vector2.ZERO
	await frames(26)
	if OS.has_environment("DROP_SHOT"):
		get_viewport().get_texture().get_image().save_png(OS.get_environment("DROP_SHOT"))
	await frames(19)
	var up: Array = r.actors.filter(func(a): return a is Enemy and not a.dead)
	check(up.size() == 1 and up[0].z > 40.0 and absf(up[0].position.x - spot.x) < 2.0, "groups: then he jumps down onto it")
	await frames(60)
	check(up[0].z <= 0.0 and not up[0].landing and up[0].is_hittable(), "groups: and lands")
	Content.encounters["cm_canalwalk"] = keep

func _small_rules() -> void:
	_gangs()
	var keep := quiet("cm_canalwalk")
	await start_world(at("cm_canalwalk", "x:700", ALL, "epilogue"))
	var r := room()
	var e := fighter("desk_heavy", 900, 290, {"queue": false, "attacks": [["e_heavy_punch", 1]], "min_hp": 1, "hp_mult": 0.5})
	check(not e.queues and e.attack_list.size() == 1 and e.min_hp == 1, "rows: moves of his own, no queue, cannot be knocked out")
	e.apply_damage(99999, nico())
	check(e.hp == 1 and not e.dead, "rows: he stays at 1")
	r.remove_actor(e)
	# a beaten man in mid-air is not a ball: whoever goes on punching sends him up twice more at the most
	e = dummy(900, 290)
	e.hp = 1
	var blow := {"power": 6, "kb": 0, "launch": 150, "knockdown": true}
	e.receive_hit(nico(), blow, 60.0, 1)
	check(e.hp == 0 and e.state == "knockdown", "beaten: down he goes")
	var blows := 0
	var ticks := 0
	while is_instance_valid(e) and not e.dead and not e.lying and ticks < 400:
		if e.receive_hit(nico(), blow, 60.0, 1) == "hit":
			blows += 1
		ticks += 4
		await frames(4)
	check(blows <= 3 and ticks < 200, "beaten: he comes down although the blows go on (%d blows, %d ticks)" % [blows, ticks])
	await frames(150)
	check(not is_instance_valid(e) or e.dead, "beaten: and is gone")
	# doors that are not there at the moment, and a bus that does not stop in the middle of a fight
	var d := {"id": "t", "x": 700, "to": "int_noodle", "hide_if": "quiet_test"}
	r.data = r.data.duplicate(true)
	r.data["doors"] = [d]
	nico().position = Vector2(700, r.walk_top + 4)
	check(r.door_at(nico()) == d, "doors: open to whoever stands before it")
	GameState.set_flag("quiet_test")
	check(r.door_at(nico()).is_empty(), "doors: hide_if takes it away")
	r.lock_exits(true, "Not now!")
	var menus: int = w.menus.size() if "menus" in w else 0
	w.open_bus()
	check((w.menus.size() if "menus" in w else 0) == menus, "bus: no bus while the exits are locked")
	r.lock_exits(false)
	# the evenings on which the streets are quiet
	check(not GameState.quiet_streets(), "quiet streets: not in general")
	GameState.stage = "a4_date"
	check(GameState.quiet_streets() and Courier.offers().is_empty(), "quiet streets: on the evening of the fair")
	GameState.stage = "epilogue"
	GameState.set_flag("a4_evening")
	check(GameState.quiet_streets() and Story.objective_text() == "Walk her west.", "quiet streets: and on the last walk")
	GameState.set_flag("act4_done")
	check(not GameState.quiet_streets() and Story.objective_text() != "Walk her west.", "quiet streets: afterwards all is as before")
	# a finished save from before Act IV
	var order: Array = Content.story.order
	Content.story.order = order.duplicate()
	if not "a4_west" in order:
		Content.story.order.insert(order.find("epilogue"), "a4_west")
	GameState.flags.erase("act4_done")
	GameState.stage = "epilogue"
	var data: Dictionary = GameState.to_dict()
	GameState.from_dict(data)
	check(GameState.stage == "a4_west" and GameState.has_flag("act3_done"), "old saves: the story goes on in the west")
	GameState.stage = "epilogue"
	GameState.set_flag("act4_done")
	data = GameState.to_dict()
	GameState.from_dict(data)
	check(GameState.stage == "epilogue", "old saves: but only once")
	Content.story.order = order
	# strips never get shorter than 70 ticks, not even against the strongest
	GameState.set_flag("a4_band2")
	var h := LaneHazard.strip(r, Rect2(500, 280, 100, 28), {"warn": 70})
	var h2 := LaneHazard.ring(r, Vector2(600, 290), Vector2(30, 12), {"warn": 100})
	check(h.warn == 70 and h2.warn == 80, "marks: strips keep their 70 ticks, rings get shorter (%d, %d)" % [h.warn, h2.warn])
	h.cancel()
	h2.cancel()
	# clock, second line and the four stamps
	w.hud.set_timer("0:42", "HENDERSON, BENNY")
	w.hud.show_stamps(["LICENSED"], "OPEN")
	await frames(70)
	check(w.hud.stamps.visible and w.hud.timer_sub.text == "HENDERSON, BENNY", "screen: clock, second line and stamps")
	if OS.has_environment("STAMP_SHOT"):
		get_viewport().get_texture().get_image().save_png(OS.get_environment("STAMP_SHOT"))
	await frames(150)
	check(not w.hud.stamps.visible, "screen: the card goes away by itself")
	w.hud.set_timer("")
	Content.encounters["cm_canalwalk"] = keep
