extends Act4Part
## Velvet Street, the hill incline, the plaza. Called by act4.gd; the words are in
## tools/content/act4/text_uptown.py, the plan is docs/ACT_FOUR.md (3.4, and 5.2 numbers 4 to 7), how scenes are made is in
## README.md beside this file. What is drawn by code here (the light in the door, the other car, ..) is in velvet_things.gd.
##
## oq_kettle: TWO DAYS, and Tess on Dot's radio: here the second evening begins (birdie.gd ends the first)
## up_velvet: three men in a line (v1) - the radio of No. 6 - the man with the papers (v2) - Odette (a4_nana)
## up_incline: the ride with the other car (a4_ride)     up_plaza: the model (a4_model) - the fountain (p2) - the golfers (p3)

const Things := preload("res://scripts/act4/velvet_things.gd")

const RADIO := Vector2(500, 170)       # the open window of No. 6
const DOTS_RADIO := 520.0              # in the window of the Lucky Spoon
const DOOR := Vector2(1010, 219)       # the foot of Odette's plum door, No. 12
const TEE_X := 1700.0                  # where the golfers stand
const OUT_OF_BOUNDS := 1590.0          # past this they fight
const ELBOW_ROOM := 40.0               # nobody is beaten further into the last corner of the plaza: the picture ends there
## Ids of the far layers in the incline's picture, and how far each sinks from the bottom of the hill to the top.
const SLOPE := {"gardens": 90.0, "roofs": 48.0, "skyline": 22.0}

var door: Node2D            # Things.Door of this visit
var serves := 0             # how often he has knocked at it
var on_air := false         # the radio of No. 6 is talking
var last_words := 0         # until this tick of the room the process server is still saying something
var trays := 0              # rings under the other car, this ride
var rows_blown := 0         # rows of the fountain that have been marked, this visit
var balls := 0              # golf balls, this visit

func enter(room) -> void:
	match str(room.room_id):
		"oq_kettle": _kettle(room)
		"up_velvet": _velvet(room)
		"up_incline": _incline(room)
		"up_plaza": _plaza(room)

## Where he gets up again after a defeat: not at the far end of a street he has already fought his way along.
func retry_up_velvet() -> String:
	var r = world.room
	return "x:700" if GameState.stage == "a4_uptown" and r.waves_done.has("v1") and not has("a4_nana_met") else ""

func retry_up_incline() -> String:
	return "west" if GameState.stage == "a4_uptown" else ""        # the ride begins again at the bottom of the hill

func retry_up_plaza() -> String:
	var r = world.room
	return "x:1150" if GameState.stage == "a4_uptown" and r.waves_done.has("p2") else ""

# ---------------------------------------------------------------- small tools
## Waits `n` ticks of play: menus, hit-stop and text boxes do not count. False when the room went away.
func _ticks(room, n: int = 1) -> bool:
	var i := 0
	while i < n:
		await get_tree().physics_frame
		if not valid(room):
			return false
		if not get_tree().paused and room.hitstop <= 0 and not world.is_sim_paused():
			i += 1
	return true

func _up(e) -> bool:
	return is_instance_valid(e) and not e.dead

## The first sound there is of these ids: its own one, or the nearest until that is made.
func _sound(ids: String, db: float = 0.0) -> void:
	Audio.sfx(_first_sound(ids), db)

func _first_sound(ids: String) -> String:
	for id in ids.split(" "):
		if Audio.has_sfx(id):
			return id
	return ""

## While somebody says a line of the story the gang keeps its set phrases to itself: they would cut him short.
func bubble(room, who, text: String, secs: float = 0.0) -> bool:
	if valid(room):
		room.manners.chat_cd = maxi(room.manners.chat_cd, int((secs if secs > 0.0 else reading(text)) * 60.0))
	return await super.bubble(room, who, text, secs)

func _row(id: String, i: int) -> String:
	var rows: Array = Content.bubbles.get(id, [])
	return str(rows[i][1]) if i < rows.size() else ""

## Somebody of a wave who can be seen: he says the line.
func _one_of(room, wid: String):
	var men: Array = room.actors.filter(func(a): return a is Enemy and a.wave_id == wid and not a.dead)
	for e in men:
		if room.on_screen(e, -10):
			return e
	return men[0] if not men.is_empty() else null

func _pace(a: Actor, to: Vector2) -> float:
	return clampf(a.position.distance_to(to) / 2.2, 70.0, 170.0)

func _pose_first(a, names: Array) -> void:
	for n in names:
		if a.has_pose(n):
			a.scripted_anim = n
			return

## The fighters of a wave who have a place of their own ("x" in the data), as they will be sent in.
func _placed(room, wid: String) -> Array:
	var list: Array = []
	for e in room._wave_def(wid).get("enemies", []):
		if e is Array:
			for i in int(e[1]):
				list.append({"id": e[0]})
		else:
			list.append(e)
	if GameState.ng_cycle > 0:
		list = room.ngplus_wave(list)
	return list.filter(func(e): return e.has("x"))

## They stand there before their wave begins, as people who only stand; when it begins they change places with the fighters
## in one tick. Returns the fighters, or nothing when the room went away first.
func _standing(room, wid: String) -> Array:
	var there: Array = []
	for e in _placed(room, wid):
		var at := Vector2(float(e.x) + 14.0 * there.filter(func(n): return absf(n.position.y - float(e.y)) < 2.0).size(), float(e.y))
		there.append(room.spawn_npc("desk", str(e.id), at, {"talk": false, "facing": int(e.get("facing", -1))}))
	var men: Array = []
	while men.size() < there.size():
		await get_tree().physics_frame
		if not valid(room):
			return []
		if room.active_waves.has(wid):
			men = room.actors.filter(func(a): return a is Enemy and a.wave_id == wid)
	men = men.slice(0, there.size())
	for i in men.size():
		men[i].position = there[i].position
		men[i].facing = there[i].facing
		room.remove_npc(there[i])
	return men

# ---------------------------------------------------------------- Kettle Street, two days later
## Whoever comes out of Birdie's hall has seen the card on black. A save from before the evening ended there gets it when he walks
## in here, or on Velvet Street if he never does. What she says first belongs to this street; No. 6 has the rest of it.
func _kettle(room) -> void:
	if GameState.stage != "a4_uptown":
		return
	if not has("a4_two_days_seen"):
		flag("a4_two_days_seen")
		_two_days(room)
		if not await wait(room, 3.0):
			return
	if has("a4_radio_0") or has("a4_radio_1"):
		return
	if not await until(room, func(): return not room.cutscene and not Story.busy and not SceneFlow.is_black()) or not await wait(room, 0.6):
		return
	flag("a4_radio_0")
	_sound("radio", -6.0)
	await _on_air(room, "radio_spoon", DOTS_RADIO)

# ---------------------------------------------------------------- Velvet Street
func _velvet(room) -> void:
	serves = 0
	last_words = 0
	door = Things.Door.new()
	door.position = DOOR
	room.world_node.add_child(door)
	var met := has("a4_nana_met")
	if met:
		door.open = 0.3             # from now on her light is on the stoop
		_white_windows(room)
		_bus_lamp(room)
	if not GameState.stage in ["a4_uptown", "a4_tower"]:
		return
	if not met:
		GameState.bus_stops.erase("up_velvet")      # the bus stops here once Odette knows him, and not in the middle of a fight
	if not has("a4_two_days_seen"):
		flag("a4_two_days_seen")
		_two_days(room)
	if GameState.stage == "a4_uptown":
		if not room.waves_done.has("v1"):
			_lamps_come_on(room)            # (the card has mostly been on the black before Kettle Street)
			_line_of_three(room)
		if not room.waves_done.has("v2"):
			_process_server(room)
		elif not met:
			_nana_waits(room)
	_radio(room)

func _two_days(room) -> void:
	if await wait(room, 0.4):
		card(short("hud a4_two_days"))

## Early evening: the street lamps come on while he walks in, the windows are on already.
func _lamps_come_on(room) -> void:
	var lamps: Array = []
	for g in room.vis.glows if room.vis else []:
		if room.props.any(func(p): return p.type == "lamp_post" and absf(p.position.x - float(g.x)) < 20.0):
			lamps.append([g, float(g.energy)])
			g.energy = 0.0
	if lamps.is_empty() or not await _ticks(room, 80):
		return
	_sound("lamp_on", -8.0)
	for i in 30:
		for l in lamps:
			l[0].energy = float(l[1]) * (i + 1) / 30.0
		if not await _ticks(room):
			return

## Three men across the pavement, very polite. Nico has his hands free all the time; whoever is hit does not wait for the end.
func _line_of_three(room) -> void:
	var men: Array = await _standing(room, "v1")
	if men.is_empty():
		return
	for e in men:
		e.hold = true
	_wait_politely(room, men)
	await _bow(room, men)
	var rows: Array = Content.bubbles.get("v1_start", [])
	for i in rows.size():
		if not valid(room) or not men.any(_up):
			return
		if i == rows.size() - 1:
			_fall_in(room, men)
		var first = men.filter(_up)[0]
		if not await bubble(room, "nico" if str(rows[i][0]) == "nico" else first, str(rows[i][1])):
			return

func _wait_politely(room, men: Array) -> void:
	while await _ticks(room):
		if men.any(func(e): return not _up(e) or not e.hold):
			for e in men:
				if _up(e):
					e.hold = false
					e.scripted_anim = ""
			return

func _bow(room, men: Array) -> void:
	await _ticks(room, 8)
	for e in men:
		if _up(e) and e.hold:
			_pose_first(e, ["bow", "pickup"])
	await _ticks(room, 34)
	for e in men:
		if _up(e) and e.hold:
			e.scripted_anim = ""

## "There is now, sir.": they step into one line in his lane. From there on the queue goes by itself (Manners).
func _fall_in(room, men: Array) -> void:
	var line := men.filter(_up)
	var p: Vector2 = room.player.position
	line.sort_custom(func(a, b): return absf(a.position.x - p.x) < absf(b.position.x - p.x))
	var side := 1.0 if line[0].position.x > p.x else -1.0
	for k in line.size():
		line[k].hold = false
		line[k].seek_spot = room.clamp_ground(Vector2(p.x + side * (66.0 + 26.0 * k), p.y))
	await _ticks(room, 70)
	for e in line:
		if _up(e):
			e.seek_spot = Vector2.INF

## Tess from the window of No. 6. Nothing stops for it.
func _radio(room) -> void:
	var free := func(): return not room.cutscene and not Story.busy
	if not has("a4_radio_1"):
		if not await until(room, func(): return free.call() and room.waves_done.has("v1") and room.player.position.x >= 420.0):
			return
		flag("a4_radio_1")
		if has("a4_radio_0") or await _on_air(room, "radio_spoon"):      # he has not come by the Lucky Spoon: then here
			await _on_air(room, "radio_no6_1")
		if not valid(room):
			return
	if has("a4_radio_2"):
		return
	if not await until(room, func(): return free.call() and has("a4_nana_met") and room.player.position.x >= 1240.0):
		return
	if not await _on_air(room, "radio_no6_2"):
		return
	flag("a4_radio_2")                          # whoever runs on to the hill before her last word hears it another time
	_sound("radio_static", -4.0 - 22.0 * clampf((room.player.position.x - 1300.0) / 150.0, 0.0, 1.0))      # gone by x 1450
	var p: Player = room.player
	var stands: bool = p.control_enabled and p.state == "idle" and p.vel.length() < 2.0
	var was := p.facing
	if stands:
		p.facing = -1
	await bubble(room, "nico", _row("radio_no6_out", 0))
	if stands and valid(room) and p.state == "idle":
		p.facing = was

## Whoever leaves the street leaves her voice in the window.
func leave(_room) -> void:
	_hush()

func _hush() -> void:
	if on_air and world:
		world.hud.caption("", "", 0.0)
	on_air = false

## Captions that come from the window: the further away he is, the fainter they get. True when all of it was said.
func _on_air(room, id: String, x: float = RADIO.x) -> bool:
	on_air = true
	for row in Content.captions.get(id, []):
		world.hud.caption(Content.character_name(str(row[0])), Story.format_text(str(row[1])), float(row[2]))
		for i in int(float(row[2]) * 60.0):
			var k := clampf(1.05 - absf(room.player.position.x - x) / 1900.0, 0.55, 1.0)
			for c in world.hud.caption_box.get_children():
				c.modulate.a = k
			if not await _ticks(room) or not on_air:
				return false
	on_air = false
	return true

# ---------------------------------------------------------------- the man with the papers
## The errand itself runs in enemy.gd: he walks to the door and stands there. What the door says to it is errand_serve.
func _process_server(room) -> void:
	var e = null
	while e == null:
		if not await _ticks(room):
			return
		for a in room.actors:
			if a is Enemy and a.wave_id == "v2" and str(a.errand.get("kind", "")) == "serve":
				e = a
	while _up(e) and not room.on_screen(e, 14):
		if not await _ticks(room):
			return
	if _up(e):
		bubble(room, e, _row("v2_start", 0))
	var at := DOOR
	while _up(e):
		at = e.position
		if not await _ticks(room):
			return
	if not valid(room):
		return
	var text := _row("v2_down", 0)
	last_words = room.ticks + int(reading(text) * 60.0)
	voice(room, at + Vector2(0, -20), text)

func errand_serve(room, e, event: String, _i: int) -> void:
	if event == "done":
		await _knocks(room, e)
	else:
		await _cools_down(room, e)

## Nobody has laid a hand on him: he knocks, the door answers a hand's breadth wide, and shuts on his nose.
func _knocks(room, e) -> void:
	serves += 1
	e.hold = true
	e.facing = 1
	var id := "v2_door_%d" % mini(serves, 4)
	for i in 3:
		_pose_first(e, ["knock", "punch_a"])
		_sound("knock block", -14.0)
		if not await _served_in_peace(room, e, 8):
			return
		e.scripted_anim = ""
		if not await _served_in_peace(room, e, 9):
			return
	_sound("door_creak door", -8.0)
	door.swing(0.25, 0.22)
	for row in Content.bubbles.get(id, []):
		var text := str(row[1])
		if str(row[0]) == "odette":
			voice(room, DOOR + Vector2(-6, -46), text)
		else:
			bubble(room, e, text)
		if not await _served_in_peace(room, e, int(reading(text) * 60.0) + 8):
			return
	door.swing(0.0, 0.07)
	_sound("door_slam slam", -4.0)
	room.shake(1)
	_pose_first(e, ["hurt_low"])
	for i in 20:
		e.position = room.move_actor(e, Vector2(-3, 0))
		if not await _served_in_peace(room, e, 1):
			return
	_pose_first(e, ["dust_off", "talk"])
	if await _served_in_peace(room, e, 44):
		_to_the_door(room, e)

## Waits; when somebody hits him meanwhile the door shuts at once, and he remembers that he is a fighter.
func _served_in_peace(room, e, n: int) -> bool:
	for i in n:
		if not await _ticks(room):
			return false
		if not _up(e) or not e.hold:
			if door.open > 0.0:
				door.swing(0.0, 0.07)
				_sound("door_slam slam", -8.0)
			if _up(e):
				_cools_down(room, e)
			return false
	return true

## Hit, he fights. Left alone for a few seconds he goes back to his papers.
func _cools_down(room, e) -> void:
	var calm := 0
	var hp: int = e.hp
	while calm < int(num("serve", "again", 240.0)):
		if not await _ticks(room) or not _up(e):
			return
		calm = calm + 1 if e.hp == hp else 0
		hp = e.hp
	while not e.can_act():
		if not await _ticks(room) or not _up(e):
			return
	_to_the_door(room, e)

func _to_the_door(room, e) -> void:
	for row in room._wave_def("v2").get("enemies", []):
		if row is Dictionary and row.has("errand"):
			room.errand_done.erase("serve:0")
			e.hold = false
			e.scripted_anim = ""
			e.errand_t = 0
			e.errand_spot = Vector2.INF
			e.errand = row.errand.duplicate(true)

# ---------------------------------------------------------------- Odette
func clear_v2(room) -> void:
	_nana(room)            # nobody waits for it: story.gd looks at the room again after this, and the room may be gone by then

## The street was cleared and yet they have not met (he went down in the same moment): she still comes out when he passes.
func _nana_waits(room) -> void:
	if await until(room, func(): return room.ticks > 60 and room.player.position.x >= 840.0 and not room.cutscene and not Story.busy):
		await _nana(room)

func _nana(room) -> void:
	if has("a4_nana_met") or GameState.stage != "a4_uptown" or room.player.dead:
		return
	flag("a4_nana_met")
	GameState.bus_stops["up_velvet"] = true
	save()
	for c in world.hud.toast_box.get_children():      # "The way is clear." - not before she has had her say
		c.queue_free()
	lock(room, "up_velvet a4_nana")
	open(room, 1000.0)
	room.clear_lane_hazards()
	_hush()
	var p: Player = room.player
	if not await _ticks(room, 2):                     # when the man with the papers was the last one: let him have his line first
		return
	await until(room, func(): return p.state in ["idle", "walk", "run", "carry"], 3.0)
	if not valid(room):
		return
	var here := [false]
	var spot := Vector2(968, 266)
	var come := func():
		await walk(room, "nico", spot, _pace(p, spot))
		here[0] = true
	come.call()
	await until(room, func(): return room.ticks > last_words)
	for i in 3:                                       # three locks, one after the other
		_sound("lock_click lamp_off ui_move", -2.0)
		if not await wait(room, 0.3):
			return
	_sound("door_creak door", -4.0)
	door.swing(1.0, 0.5)
	var o := person(room, "odette", Vector2(1010, 221), {"facing": -1, "talk": true})
	o.modulate.a = 0.0
	o.create_tween().tween_property(o, "modulate:a", 1.0, 0.3)
	if not await walk(room, o, Vector2(1010, 236), 26.0):
		return
	o.facing = -1
	if not await until(room, func(): return here[0]):
		return
	# He has stopped with one shoe on the brass line where it bends round her stoop. She looks at the shoe.
	p.facing = 1
	_pose_first(o, ["look_down"])
	if not await wait(room, 0.75):
		return
	if not await _step_back(room, p, Vector2(957, 267)):
		return
	if not await wait(room, 0.25):
		return
	o.scripted_anim = ""
	if not await wait(room, 0.25):
		return
	if not await say(room, "a4_nana_1"):
		return
	# "I look at them.": forty windows go out and come back in the same second.
	o.facing = 1
	if not await wait(room, 0.35):
		return
	_white_windows(room)
	_sound("windows_off lamp_off ui_move", -4.0)
	_pose_first(p, ["look_up"])
	if not await wait(room, 0.5):
		return
	_sound("windows_on lamp_on", -10.0)
	if not await wait(room, 0.8):
		return
	p.scripted_anim = ""
	p.facing = 1
	o.facing = -1
	if not await wait(room, 0.3):
		return
	if not await say(room, "a4_nana_2"):
		return
	_waters(room, o)
	_bus_lamp(room)
	unlock(room)
	close(room)
	world.hud.refresh_objective()
	toast("velvet_bus", UIKit.MUSTARD)
	if await wait(room, 1.6):
		toast("velvet_on")

## One small step back, still looking at whoever stands in front of him.
func _step_back(room, a: Actor, to: Vector2) -> bool:
	a.scripted_anim = "walk"
	var from := a.position
	for i in 16:
		a.position = from.lerp(to, (i + 1) / 16.0)
		await get_tree().physics_frame
		if not valid(room):
			return false
	a.scripted_anim = ""
	return true

## She waters a geranium. The can has been empty all along; she goes on watering.
func _waters(room, o: NPC) -> void:
	o.facing = 1
	var names := ["water", "talk"]
	_pose_first(o, names)
	var was := o.scripted_anim
	if await wait(room, 4.0) and is_instance_valid(o) and o.scripted_anim == was:
		o.scripted_anim = ""

## All windows of the white houses go out and on again in the same second, now and every eight seconds from now on. Once Odette's
## lamps stand in four of them (velvet1) each has an evening of its own.
func _white_windows(room) -> void:
	if room.vis and room.vis.life:
		room.vis.life.start_same(0.0 if GameState.check("quest:velvet1=done") else 8.0)

func _bus_lamp(room) -> void:
	if room.vis == null or not room.vis.v2:
		return
	for pr in room.props:
		if is_instance_valid(pr) and pr.type == "bus_stop":
			var g: Sprite2D = room.vis.new_glow(54.0)
			g.position = pr.position + Vector2(0, -38)
			room.vis.paint_glow(g, Color(1.0, 0.86, 0.58), 0.0)
			room.glow_front.add_child(g)
			g.create_tween().tween_method(func(k: float): room.vis.paint_glow(g, Color(1.0, 0.86, 0.58), k), 0.0, 0.42, 0.5)

# ---------------------------------------------------------------- the hill incline
func _incline(room) -> void:
	trays = 0
	if has("a4_ride_done"):
		_height_follows(room)

func a4_ride(room) -> void:
	lock(room, "up_incline a4_ride")
	var gates: Array = []
	for x in [16.0, 944.0]:
		var g := Things.Gate.new()
		g.position = Vector2(x, room.walk_bot)
		room.world_node.add_child(g)
		g.create_tween().tween_property(g, "shut", 1.0, 0.45)
		gates.append(g)
	_sound("gate_fold chain_rattle metal_clang", -6.0)
	if not await _ticks(room, 36):
		return
	await _bell(room, 2)
	if not await _ticks(room, 16):
		return
	_lean(room, -1.0)
	var other := int(num("ride", "other", 35.0) * 60.0)
	_slide(room, 0.45, other / 60.0)
	room.start_wave("i1")
	_come_aboard(room, "i1")
	_first_words(room)
	_garden_wall(room)
	var t := 0
	while t < other and not room.waves_done.has("i1"):
		if not await _ticks(room):
			return
		t += 1
	_slide(room, 0.9, 30.0)
	await _other_car(room)
	# to the top, as soon as nobody is left standing
	if not valid(room):
		return
	var at: Vector2 = room.player.position
	while valid(room) and not (room.waves_done.has("i1") and room.waves_done.has("i2")):
		for a in room.actors:
			if a is Enemy and not a.dead:
				at = a.position
		if not await _ticks(room):
			return
	if not valid(room) or room.player.dead:
		return                                        # a tray felled the last one, but he lies there himself: once more
	flag("a4_ride_done")
	save()
	voice(room, at + Vector2(0, -20), _row("ride_end", 0))
	_slide(room, 1.0, 1.5)
	if not await _ticks(room, 50):
		return
	await _bell(room, 1)
	_lean(room, 1.0)
	if not await _ticks(room, 24):
		return
	_sound("gate_fold chain_rattle metal_clang", -6.0)
	for g in gates:
		var tw: Tween = g.create_tween()
		tw.tween_property(g, "shut", 0.0, 0.45)
		tw.tween_callback(g.queue_free)
	unlock(room)

func _first_words(room) -> void:
	if await _ticks(room, 60):
		await bubbles(room, "ride_start")

## Whoever is new in this wave climbs over the rail.
func _come_aboard(room, wid: String) -> void:
	var known: Array = []
	while valid(room) and not room.waves_done.has(wid):
		for a in room.actors:
			if a is Enemy and a.wave_id == wid and not a.get_instance_id() in known:
				known.append(a.get_instance_id())
				a.z = 30.0
				a.landing = true
				a.leash = true
		await get_tree().physics_frame

func _bell(room, n: int) -> void:
	for i in n:
		_sound("car_bell desk_bell metal_clang", -6.0)
		if not await _ticks(room, 20):
			return

## The car starts or stops with a jerk: everybody leans for 12 ticks (-1 = west).
func _lean(room, dir: float) -> void:
	_sound("car_jerk land", -2.0)
	room.impulse(Vector2(dir, 0), 4.0)
	for i in 12:
		var k := sin(PI * (i + 1) / 12.0) * 0.13 * dir
		for a in room.actors:
			if is_instance_valid(a) and not a.lying:
				a.rotation = k if i < 11 else 0.0
				if not a.is_airborne() and a.team != Actor.TEAM_NEUTRAL:
					a.position = room.move_actor(a, Vector2(dir * 0.5, 0))
		if not await _ticks(room):
			return
	for a in room.actors:
		if is_instance_valid(a):
			a.rotation = 0.0

## The hill goes past: the far layers sink to `k` (0 = at the bottom, 1 = at the top) within `secs`.
func _slide(room, k: float, secs: float) -> void:
	if room.vis == null:
		return
	for L in room.vis.layers:
		if SLOPE.has(L.name):
			room.vis.rise([L.name], SLOPE[L.name] * k - float(L.get("rise", 0.0)), secs)

## Later on the car is only a way up or down: how high it is goes with the place he has walked to.
func _height_follows(room) -> void:
	if room.vis == null or not room.vis.layers.any(func(L): return SLOPE.has(L.name)):
		return
	var k: float = room.player.position.x / room.width
	while valid(room):
		k = lerpf(k, clampf(room.player.position.x / room.width, 0.0, 1.0), 0.06)
		_slide(room, k, 0.01)
		await get_tree().physics_frame

## Where something passes that is outside the car: a painted thing right behind the painted posts, a drawn one among the people.
func _beyond(room, painted: bool) -> Node2D:
	return room.vis.life.behind() if painted and room.vis and room.vis.life else room.world_node

## Other people's washing at arm's length, and one astonished dog who turns his head after Nico.
func _garden_wall(room) -> void:
	if not await _ticks(room, int(num("ride", "dog", 12.0) * 60.0)) or has("a4_ride_done"):
		return
	var wall := Things.Wall.new()
	var x: float = room.cam_right() + 130.0
	var goal: float = room.cam_left() - 150.0
	wall.position = Vector2(x, 214)
	var painted := not SpriteLib.thing("garden_wall").is_empty()      # then it passes behind the posts, and he is in the picture
	_beyond(room, painted).add_child(wall)
	var dog: NPC = room.spawn_npc("garden_dog", "biscuit", Vector2(x + 18.0, 189), {"talk": false})
	dog.visual.visible = not painted
	dog.no_shadow = painted
	var step := (x - goal) / 300.0
	var said := false
	while wall.position.x > goal:
		if not await _ticks(room):
			return
		wall.position.x -= step
		dog.position = Vector2(wall.position.x + 18.0, 189)
		var p: Player = room.player
		dog.facing = 1 if p.position.x > dog.position.x else -1
		wall.look = maxi(dog.facing, 0)
		if not said and absf(p.position.x - dog.position.x) < 90.0 and not p.dead and p.state in ["idle", "walk", "run", "guard", "attack", "carry"]:
			said = true
			bubble(room, "nico", _row("ride_dog", 0))
	wall.queue_free()
	room.remove_npc(dog)

## Car two comes down past them in six seconds: waiters at attention, five silver cloches, and three men who change cars.
func _other_car(room) -> void:
	await _bell(room, 1)
	if not valid(room):
		return
	var painted := not SpriteLib.thing("tram").is_empty()
	var car: Array = []                                # [back, front]
	for f in [false, true]:
		var c := Things.Car.new()
		c.front = f
		_beyond(room, painted).add_child(c)
		car.append(c)
	var staff: Array = []
	for i in 5:
		staff.append(room.spawn_npc("car_waiter", "desk_thrower", Vector2(-300, 150), {"talk": false, "facing": -1}))
		staff[i].visual.visible = not painted
		staff[i].no_shadow = painted
	var x0: float = room.cam_right() + 160.0
	var x1: float = room.cam_left() - 170.0
	var n := int(num("ride", "pass", 6.0) * 60.0)
	var place := func(k: float):
		var at := Vector2(lerpf(x0, x1, k), lerpf(136.0, 164.0, k))
		car[0].position = at - Vector2(0, 3)
		car[1].position = at + Vector2(0, 3)
		for i in staff.size():
			staff[i].position = at + Vector2(-92 + i * 46, 0)
			staff[i].facing = -1
	place.call(0.0)
	_sound("car_pass ride_motor", -6.0)
	for t in n:
		if not await _ticks(room):
			return
		place.call(float(t) / n)
		if t == 50:
			toast("ride_rings", UIKit.MUSTARD)
			_cloches(room, staff)
			bubble(room, staff[1], _row("ride_other_car", 0))
		if t == n / 2:
			room.start_wave("i2")
			_come_aboard(room, "i2")
			_changing_cars(room)
	for c in car:
		c.queue_free()
	for s in staff:
		room.remove_npc(s)

## The first who has found a place on this side says it: there may still be a crowd here.
func _changing_cars(room) -> void:
	if await _ticks(room, 45) and await until(room, func(): return _one_of(room, "i2") != null or room.waves_done.has("i2")):
		var one = _one_of(room, "i2")
		if one:
			bubble(room, one, _row("ride_other_car", 1))

## Five rings on the floor. The first one is where he stands, so he has to move; the others are where he might go.
func _cloches(room, staff: Array) -> void:
	var off := [Vector2.ZERO, Vector2(62, 20), Vector2(-56, -18), Vector2.ZERO, Vector2(-66, 16)]
	for i in int(num("ride", "rings", 5.0)):
		var at: Vector2 = room.clamp_ground(room.player.position + off[i % off.size()])
		var h := LaneHazard.ring(room, at, Vector2(num("ride", "rx", 36.0), num("ride", "ry", 15.0)),
			{"warn": num("ride", "warn", 72.0), "lock": 22, "share": num("ride", "take", 0.05), "sfx": "metal_clang", "kb": 90.0})
		trays += 1
		var from = staff[(i * 2 + 1) % staff.size()]
		Things.Toss.new().throw(room, h, (from.position if is_instance_valid(from) else at) + Vector2(0, -44))
		_sound("whiff", -8.0)
		if not await _ticks(room, int(num("ride", "every", 40.0))):
			return

# ---------------------------------------------------------------- the plaza
func _plaza(room) -> void:
	rows_blown = 0
	balls = 0
	if GameState.stage != "a4_uptown":
		return
	if not room.waves_done.has("p2"):
		_fountain(room)
	if not room.waves_done.has("p3"):
		_golfers(room)

func a4_model(room) -> void:
	flag("a4_model_seen")
	save()
	var m := person(room, "mara", Vector2(520, 238), {"facing": -1})
	open(room, 500.0, 1.16)
	m.facing = -1
	var p: Player = room.player
	var spot := Vector2(470, 262)
	if not await walk(room, "nico", spot, _pace(p, spot)):
		return
	p.facing = 1
	if not await wait(room, 0.4):
		return
	if not await say(room, "a4_model_1"):
		return
	# He bends down until his face is level with the ramp. It is as long as his thumb.
	m.facing = -1
	_pose_first(p, ["pickup"])
	if not await wait(room, 1.3):
		return
	p.scripted_anim = ""
	if not await wait(room, 0.25):
		return
	if not await say(room, "a4_model_2"):
		return
	# West with her toolbox. At the pavilion's end she gives a small brass valve half a turn, without looking.
	if not await walk(room, m, Vector2(310, 238), 105.0):
		return
	_pose_first(m, ["pickup"])
	_sound("valve ui_move", -2.0)
	if not await wait(room, 0.45):
		return
	m.scripted_anim = ""
	_cough(room)
	close(room)
	await walk(room, m, Vector2(20, 240), 105.0)
	gone(room, "mara")

## The fountain clears its throat. It explains why the jets misbehave a little later.
func _cough(room) -> void:
	var s := Things.Spout.new()
	s.age = 0
	s.xs = [800.0, 820.0, 840.0]
	s.position = Vector2(0, 270)
	room.world_node.add_child(s)
	_sound("fountain_cough splash", -8.0)

func _machine(room, id: String) -> Dictionary:
	for m in room.enc.get("machines", []):
		if m.id == id:
			return m
	return {}

## Four rows of jets (encounters.json, "machines"): one after the other shimmers, then throws up whoever stands on it.
func _fountain(room) -> void:
	var m := _machine(room, "jets")
	var wid := str(m.get("wave", ""))
	while not room.active_waves.has(wid):
		if not await _ticks(room):
			return
	if not await _ticks(room, 30):
		return
	var one = _one_of(room, wid)
	if one:
		bubble(room, one, _row("p2_start", 0))
	if not await _ticks(room, 60):
		return
	var rects: Array = m.get("rects", [])
	var last := -1
	while valid(room) and room.active_waves.has(wid):
		last = _next_row(room, rects, last)
		var r: Array = rects[last]
		var h := LaneHazard.strip(room, Rect2(float(r[0]), float(r[2]), float(r[1] - r[0]), float(r[3] - r[2])),
			{"warn": m.get("warn", 70), "active": int(m.get("active", 24)), "act": "launch", "share": float(m.get("take", 0.06)), "look": "water",
			"sfx": str(m.get("sfx", "splash"))})
		_sound("jet_shimmer", -8.0)
		for y in [264.0, 291.0, 318.0]:
			var s := Things.Spout.new()
			s.mark = h
			s.xs = [float(r[0]) + 10.0, (float(r[0]) + float(r[1])) * 0.5, float(r[1]) - 10.0]
			s.position = Vector2(0, y)
			room.world_node.add_child(s)
		if rows_blown == 0:
			toast("plaza_jets")
		rows_blown += 1
		for i in int(m.get("every", 210)):
			if not await _ticks(room):
				return
			if not room.active_waves.has(wid):
				if is_instance_valid(h) and h.t <= h.warn:
					h.cancel()
				return

## Never the same row twice, and every other time the one nearest to Nico, so that standing still is no answer.
func _next_row(room, rects: Array, last: int) -> int:
	var x: float = room.player.position.x
	var others := range(rects.size()).filter(func(i): return i != last)
	others.sort_custom(func(a, b): return absf((rects[a][0] + rects[a][1]) * 0.5 - x) < absf((rects[b][0] + rects[b][1]) * 0.5 - x))
	return others[0] if randf() < 0.5 else others[randi() % others.size()]

# ---------------------------------------------------------------- the golfers
func _on_tee(e) -> bool:
	return _up(e) and e.seek_spot != Vector2.INF

## Two caddies between the last columns. Each in turn steps into Nico's lane, the lane is marked, the ball rolls. Whoever gets
## close to them, or hits one of them from afar, has a fighter with a club before him.
func _golfers(room) -> void:
	var men: Array = await _standing(room, "p3")
	if men.is_empty():
		return
	_elbow_room(room)
	for e in men:
		e.seek_spot = e.position
		_pose_first(e, ["touch_cap", "talk"])
	bubble(room, men[0], _row("p3_start", 0))
	var every := int(num("golf", "every", 150.0))
	var t := 0
	while room.active_waves.has("p3"):
		if room.player.position.x > OUT_OF_BOUNDS and not room.player.dead:
			await _out_of_bounds(room, men)
			return
		var tee := men.filter(_on_tee)
		if tee.is_empty():
			return
		if t == 50:
			for e in tee:
				e.scripted_anim = ""
		if t >= every and t % every == 0:
			balls += 1
			_drive(room, tee[(balls - 1) % tee.size()], men)
		if not await _ticks(room):
			return
		t += 1

## The camera cannot follow to the very end: whoever is beaten into the last corner would be half out of the picture. On their own
## feet they may go there.
func _elbow_room(room) -> void:
	while room.active_waves.has("p3"):
		for a in room.actors:
			if is_instance_valid(a) and a.position.x > room.width - ELBOW_ROOM and (a.lying or a.state in ["hurt", "knockdown", "dizzy", "getup"]):
				a.position.x = maxf(a.position.x - 6.0, room.width - ELBOW_ROOM)
				a.vel.x = minf(a.vel.x, 0.0)
		if not await _ticks(room):
			return

func _drive(room, e, men: Array) -> void:
	var y := clampf(room.player.position.y, room.walk_top + 10.0, room.walk_bot - 10.0)
	e.seek_spot = Vector2(TEE_X, y)
	for o in men:
		if o != e and _on_tee(o) and absf(o.seek_spot.y - y) < 30.0:
			o.seek_spot = Vector2(TEE_X + 16.0, y + (42.0 if y < 281.0 else -42.0))
	var t := 0
	while _on_tee(e) and absf(e.position.y - y) > 6.0 and t < 70:
		if not await _ticks(room):
			return
		t += 1
	if not _on_tee(e):
		return
	e.facing = -1
	var stop := _ball_stops(room, y)
	var h := LaneHazard.strip(room, Rect2(stop, y - 11.0, TEE_X - 18.0 - stop, 22.0), {"warn": num("golf", "warn", 70.0),
		"share": num("golf", "take", 0.07), "front": num("golf", "speed", 260.0), "arrow": Vector2.LEFT, "skip": men,
		"sfx": _first_sound("golf_hit weapon_hit_blunt")})
	if balls == 1:
		toast("plaza_golf")
	var ball := Things.Ball.new()
	ball.mark = h
	ball.stop = stop
	ball.tock = _first_sound("ball_stops block") if stop > _off_the_course(room) else ""
	ball.tee = TEE_X - 18.0
	ball.position = Vector2(ball.tee, y)
	room.world_node.add_child(ball)
	var swung := false
	while is_instance_valid(h) and not h.over_now:
		if h.t <= h.warn and not _on_tee(e):
			h.cancel()                                # somebody has disturbed him: no ball
			return
		if h.t > h.warn - 8 and not swung:
			swung = true
			_pose_first(e, ["swing"])
		if h.t > h.warn + 14 and _on_tee(e):
			e.scripted_anim = ""
		if h.t > h.warn and h.front_x() < maxf(room.player.position.x - 20.0, stop):
			break
		if not await _ticks(room):
			return
	if _up(e) and not e.lying:
		if _on_tee(e):
			e.scripted_anim = ""
		room.call_out(e, _fore(), 1.4)                    # always after the ball

## The caddies' word is the first in the gang's own list (GANG_SAYS desk weapon).
func _fore() -> String:
	return str(Content.enemies.get("gangs", {}).get("desk", {}).get("says", {}).get("weapon", [""])[0])

## How far a ball rolls west along this depth: to the first column in its way. The middle has none. A column stops whatever
## touches it, so a man who stands beside its foot is covered as well.
func _ball_stops(room, y: float) -> float:
	var x := TEE_X - 40.0
	while x > _off_the_course(room) and not [-9.0, 0.0, 9.0].any(func(d): return room.point_blocked(Vector2(x, y + d), 6.0)):
		x -= 4.0
	return x

## A ball that nothing stops rolls out of the picture.
func _off_the_course(room) -> float:
	return maxf(room.cam_left() - 60.0, 1010.0)

func _out_of_bounds(room, men: Array) -> void:
	var tee := men.filter(_on_tee)
	var p: Vector2 = room.player.position
	tee.sort_custom(func(a, b): return a.position.distance_to(p) < b.position.distance_to(p))
	for i in tee.size():
		if not _on_tee(tee[i]):
			continue
		tee[i].seek_spot = Vector2.INF
		tee[i].scripted_anim = ""
		tee[i].decide_cd = 0
		tee[i].keen = 60
		if i == 0:
			bubble(room, tee[i], _row("p3_past", 0))
			if not await _ticks(room, 120):
				return
