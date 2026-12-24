extends Act4Part
## The side jobs uptown. For Odette Vance on Velvet Street: four lamps in four dark windows (velvet1), three letters to people who
## were moved away (velvet2), their van (velvet3), and what becomes of the brass line (velvet4). For Mags in the staff kitchen: a
## trolley full of soup across the Plaza (trolley). Called by act4.gd; the words are in tools/content/act4/text_uptown.py, the
## plan is docs/ACT_FOUR.md, what is drawn is in jobs_town_things.gd and soup_trolley.gd.
##
## Where a job stands is in its quest's data, in whole numbers, so that a closed game goes on from there:
##   velvet1  lamps  one bit for each window with a lamp in it, west to east
##   velvet2  mail   one bit for each letter handed over
##   velvet3  in     how much has been carried in, in thousandths
##   velvet4  pick   1 sold, 2 house numbers, 3 hopscotch (0 = nobody has said yet)
##   trolley  at     0 on the Plaza, 1 in the Atrium;  x  how far;  tip  how far over, in hundredths;  pots  how many it has cost
##
## In the hours when the streets are empty (GameState.quiet_streets) the jobs rest: no marks, no van, no trolley, no offers.

const Things := preload("res://scripts/act4/jobs_town_things.gd")
const Due := preload("res://scripts/act4/crew_things.gd").Due
const SoupTrolley := preload("res://scripts/act4/soup_trolley.gd")
const DT := 1.0 / 60.0

# ---- velvet1
const WINDOWS := [830.0, 1110.0, 1290.0, 1470.0]
const STAND := 222.0                 # where he stands to reach the sill ..
const SILL := 186.0                  # .. and where the sill is
const LAMP_MEN := ["desk_brawler", "desk_flanker", "desk_brawler", "desk_weapon"]
# ---- velvet2
const MAIL := {
	"osei": {"room": "int_canteen", "at": Vector2(200, 296), "bit": 1, "pose": "sit", "facing": 1},
	"lind": {"room": "int_rec", "at": Vector2(140, 300), "bit": 2, "pose": "", "facing": 1},
	"baptiste": {"room": "int_arcade", "at": Vector2(620, 300), "bit": 4, "pose": "", "facing": 1}}
const SOUTH_DOOR := Vector2(85, 340)
# ---- velvet3
const VAN := Vector2(1200, 250)
const TAIL := Vector2(1112, 244)     # where the ramp ends
const DOORS := {"osei": Vector2(808, 226), "lind": Vector2(1070, 228), "baptiste": Vector2(1330, 230)}
const HOME := {"osei": Vector2(852, 238), "lind": Vector2(1196, 234), "baptiste": Vector2(1440, 236)}
const VAN_MEN := ["desk_flanker", "desk_brawler", "desk_brawler", "desk_flanker", "desk_weapon", "desk_blocker"]
const PIANO_FROM := 0.86             # the last thing out of the van
const PIANO_Y := 243.0
# ---- velvet4
const HEAP := Vector2(940, 236)
const GRID := Vector2(780, 240)
const PICKS := ["Sell it for scrap. ($300)", "House numbers. Mara can cut them.", "Leave it for the hopscotch."]
const ANSWERS := ["velvet4_sell", "velvet4_numbers", "velvet4_hopscotch"]
# ---- the trolley: its way through both rooms and who comes when it has got so far
const SOUP := [
	{"way": [Vector2(1270, 262), Vector2(1420, 284), Vector2(1888, 284)], "lock": "up_plaza p3",
		"men": [[1350.0, "trolley_plaza", ["desk_brawler", "desk_flanker", "desk_brawler"]], [1650.0, "", ["desk_thrower", "desk_brawler"]]]},
	{"way": [Vector2(60, 284), Vector2(990, 284), Vector2(1100, 266)], "lock": "up_lobby a4_lobby",
		"men": [[330.0, "trolley_lobby", ["desk_brawler", "desk_flanker", "desk_blocker"]], [700.0, "", ["desk_weapon", "desk_flanker", "desk_brawler"]]]}]
const HALFWAY := 200.0               # half of the whole way is just inside the Atrium
const TABLE := Vector2(1100, 238)
const TABLE_FOOT := Rect2(1042, 228, 116, 12)
const BLUE := Color(0.72, 0.84, 1.18)

var _marks: Array = []               # [{prop, due}] of whatever waits for a hand
var _lamps: Dictionary = {}          # window -> Lamp
var _van: Node2D = null
var _movers: Array = []              # [{npc, door, out, load, who, trip}]
var _heap: Node2D = null
var _moved: Node2D = null
var _trolley: NPC = null
var _table: Node2D = null
var _hall: Array = []                # the cleaners
var _coming := false                 # an ambush is still walking in
var _back := ""                      # where he gets up again when he falls in one of these fights
var _hushed := false

func enter(room: Node) -> void:
	_marks = []
	_lamps = {}
	_van = null
	_movers = []
	_heap = null
	_moved = null
	_trolley = null
	_table = null
	_hall = []
	_coming = false
	_back = ""
	match str(room.room_id):
		"up_velvet": _street(room)
		"up_plaza": _soup(room, 0)
		"up_lobby": _soup(room, 1)
		_: _somewhere_nicer(room)

func leave(_room: Node) -> void:
	if _hushed:
		_hush(false)

func defeat(_room: Node, retrying: bool) -> void:
	if not retrying:
		_back = ""

func retry_up_velvet() -> String:
	return _back

func retry_up_plaza() -> String:
	return _back

func retry_up_lobby() -> String:
	return _back

# ---------------------------------------------------------------- small tools
func _kept(qid: String, key: String) -> int:
	return int(GameState.quests.get(qid, {}).get("data", {}).get(key, 0))

func _keep(qid: String, key: String, v: int) -> void:
	if GameState.quests.has(qid):
		if not GameState.quests[qid].has("data"):
			GameState.quests[qid]["data"] = {}
		GameState.quests[qid].data[key] = v

## How far a job is, behind its line in the journal (act4.gd).
func count_velvet1(step: int) -> String:
	return " (%d/4)" % _bits_set(_kept("velvet1", "lamps")) if step == 0 else ""

func count_velvet2(step: int) -> String:
	if step != 0:
		return ""
	var bits := _kept("velvet2", "mail")
	var left: Array = MAIL.keys().filter(func(id): return bits != 0 and not bits & int(MAIL[id].bit)).map(func(id): return Content.character_name(id))
	return " (%d/3)%s" % [_bits_set(bits), " Not yet: %s." % ", ".join(left) if not left.is_empty() else ""]

func count_velvet3(step: int) -> String:
	var inn := _kept("velvet3", "in")
	return " (%d%%)" % int(inn / 10.0) if step == 0 and inn > 0 else ""

func _bits_set(bits: int) -> int:
	var n := 0
	while bits > 0:
		n += bits & 1
		bits >>= 1
	return n

func _running(qid: String, step: int) -> bool:
	return Quests.is_active(qid) and Quests.step(qid) == step

## One tick of play. Menus, hit-stop and open text boxes do not count.
func _tick(room) -> bool:
	if not valid(room):
		return false
	var t: int = room.ticks
	while valid(room) and room.ticks == t:
		await get_tree().physics_frame
	return valid(room)

## Does the room's own picture show this job's result? Then nothing has to be drawn for it.
func _painted(room, qid: String) -> bool:
	return room.vis != null and room.vis.gated.any(func(g): return ("quest:%s=done" % qid) in str(g.gate.get("requires", "")))

func _repaint(room) -> void:
	if valid(room) and room.vis:
		room.vis.refresh_state(1.0)

## A place that waits for ACTION: it glows, and an arrow at the edge of the screen shows the way to it.
func _mark(room, at: Vector2, talk: String, label: String) -> Prop:
	var pr := Prop.new()
	room.world_node.add_child(pr)
	pr.setup(room, "look_spot", at, -1, {})
	pr.talk = talk
	pr.use_label = label
	room.props.push_front(pr)        # before the mailbox and the planters that stand there
	_marks.append({"prop": pr, "due": Due.put(room, pr)})
	return pr

func _unmark(room, pr: Prop) -> void:
	for m in _marks:
		if m.prop == pr:
			m.due.queue_free()
			_marks.erase(m)
			break
	room.props.erase(pr)
	pr.queue_free()

## For as long as Nico is here the street belongs to the job: the patrols of the later evenings stay away.
func _street_is_ours(room) -> void:
	for wv in room.enc.get("waves", []):
		room.waves_done[wv.id] = true

func _calm(room) -> bool:
	return await until(room, func(): return not room.combat_active())

## The first of them says it as soon as he can be seen; the fight does not wait for it.
func _call_out(room, id: String) -> void:
	var seen := func() -> bool:
		var e := figure(room, "desk")
		return e != null and room.on_screen(e, -24.0)
	await until(room, seen, 5.0)
	if valid(room) and figure(room, "desk") != null:
		await bubbles(room, id)

func _life(room):
	return room.vis.life if room.vis else null

func _hush(on: bool) -> void:
	_hushed = on
	Audio.hold_music(on)
	Audio.hush_ambient(on, 0.4)

# ================================================================ Velvet Street
func _street(room: Node) -> void:
	var quiet: bool = GameState.quiet_streets()
	for i in WINDOWS.size():
		if _kept("velvet1", "lamps") & (1 << i):
			if Quests.state("velvet1") != "done" or not _painted(room, "velvet1"):
				_lamp(room, i).lit = true
			if _life(room) and Quests.is_active("velvet1"):
				_life(room).stray(1, WINDOWS[i])
	if Quests.state("velvet3") == "done" or _running("velvet3", 1):
		_moved_in(room, not quiet)
	if Quests.state("velvet4") == "done" or _kept("velvet4", "pick") > 0:
		_show_brass(room)
	elif not quiet and (Quests.available("velvet4") or Quests.is_active("velvet4")):
		_heap = Things.put(room, Things.Heap.new(), HEAP)
		if not has("a4_brass_up"):              # Mara had it up by lunch: the painted street loses its line as well
			flag("a4_brass_up")
			if room.vis:
				room.vis.refresh_state(0.0)
	if quiet:
		return
	if _running("velvet1", 0):
		_window_marks(room)
	if Quests.available("velvet3") or _running("velvet3", 0):
		_van_up(room)

func talk_odette(room: Node, npc: NPC) -> bool:
	if not has("a4_nana_met") or GameState.quiet_streets():
		return false
	if Quests.is_active("velvet1"):
		if Quests.step("velvet1") == 0:
			await say(room, "velvet1_wait")
		else:
			await _out_of_step(room, npc)
	elif Quests.available("velvet1"):
		if await say(room, "velvet1_offer"):
			Quests.start("velvet1")
			GameState.give_key("window_lamp", 4)
			_window_marks(room)
			save()
	elif Quests.is_active("velvet2"):
		if Quests.step("velvet2") == 0:
			await say(room, "velvet2_wait")
		elif await say(room, "velvet2_return"):
			Quests.complete("velvet2")
			save()
	elif Quests.available("velvet2"):
		if await say(room, "velvet2_offer"):
			Quests.start("velvet2")
			GameState.give_key("velvet_mail", 3)
			save()
	elif Quests.is_active("velvet3"):
		if Quests.step("velvet3") >= 1:
			await _sunday(room, npc)
		elif await say(room, "velvet3_wait"):
			await _keep_them_off(room)
	elif Quests.available("velvet3") and _van != null:      # she says "come by": the van is there when he does
		if await say(room, "velvet3_offer"):
			Quests.start("velvet3")
			save()
			await _keep_them_off(room)
	elif Quests.is_active("velvet4") or (Quests.available("velvet4") and _heap != null):
		await _what_is_it(room)
	else:
		return false
	return true

# ---------------------------------------------------------------- velvet1: four lamps
func _window_marks(room) -> void:
	for i in WINDOWS.size():
		if not _kept("velvet1", "lamps") & (1 << i):
			var pr := _mark(room, Vector2(WINDOWS[i], STAND), "velvet_lamp", str(Content.item("window_lamp").get("name", "")))
			pr.set_meta("window", i)

func _lamp(room, i: int) -> Node2D:
	if not _lamps.has(i):
		var l := Things.Lamp.new()
		l.kind = i
		_lamps[i] = Things.put(room, l, Vector2(WINDOWS[i], SILL), true, false)
	return _lamps[i]

## A lamp goes onto the sill. At the third window, whichever that is, the Front Desk comes about it first.
func use_velvet_lamp(room: Node, prop: Prop) -> void:
	if not _running("velvet1", 0) or room.combat_active():
		return
	var i := int(prop.get_meta("window", 0))
	var bits := _kept("velvet1", "lamps")
	var lamp := _lamp(room, i)
	Story.busy = true
	Audio.sfx("wood_knock", -8.0)
	if _bits_set(bits) == 2:
		_street_is_ours(room)
		_back = "x:%d" % int(WINDOWS[i])
		_call_out(room, "velvet1_fight")
		if not await Story._fight(room, LAMP_MEN, short("lock up_velvet v1"), [1, -1]):
			return
		_back = ""
	if not await wait(room, 0.35):
		return
	lamp.lit = true
	Audio.sfx("lamp_on")
	if _life(room):
		_life(room).stray(1, WINDOWS[i])
	_unmark(room, prop)
	_keep("velvet1", "lamps", bits | (1 << i))
	GameState.take_key("window_lamp")
	toast("velvet1_lamp_%d" % (i + 1))
	if _kept("velvet1", "lamps") == 15:
		await wait(room, 0.8)
		if valid(room):
			Quests.set_step("velvet1", 1)
	Story.busy = false
	save()

## Odette sees the other forty go wrong: one window, three, then all of them.
func _out_of_step(room, npc: NPC) -> void:
	open(room, 1230.0)
	pose(npc, "idle")                 # or she turns round to him
	face(npc, 1)
	face(room.player, 1)
	var life = _life(room)
	for n in [1, 3]:
		if not await wait(room, 0.8):
			return
		Audio.sfx("lamp_off", -8.0)
		if life:
			life.stray(n, 1260.0)
	if not await wait(room, 0.8):
		return
	Audio.sfx("windows_off", -6.0)
	if life:
		life.start_same(0.0)
	await wait(room, 1.0)
	pose(npc, "")
	if not await say(room, "velvet1_return"):
		return
	Quests.complete("velvet1")
	_repaint(room)
	if _painted(room, "velvet1"):
		for l in _lamps.values():
			l.queue_free()
		_lamps = {}
	close(room)
	save()

# ---------------------------------------------------------------- velvet2: three letters
## Three rooms in three older districts, "somewhere nicer": whoever has not had his letter yet is there.
func _somewhere_nicer(room: Node) -> void:
	if not _running("velvet2", 0) or GameState.quiet_streets():
		return
	for id in MAIL:
		var m: Dictionary = MAIL[id]
		if m.room == str(room.room_id) and not _kept("velvet2", "mail") & int(m.bit):
			var n := person(room, id, m.at, {"talk": true, "facing": m.facing})
			if m.pose != "" and n.has_pose(m.pose):
				n.rest_pose = m.pose
			if id == "lind":
				_hits_back(room, n)

func talk_osei(room: Node, npc: NPC) -> bool:
	return await _letter(room, npc)

func talk_lind(room: Node, npc: NPC) -> bool:
	return await _letter(room, npc)

func talk_baptiste(room: Node, npc: NPC) -> bool:
	return await _letter(room, npc)

func _letter(room, npc: NPC) -> bool:
	var bit := int(MAIL[npc.npc_id].bit)
	if not _running("velvet2", 0) or _kept("velvet2", "mail") & bit:
		return false
	npc.talkable = false
	face_each_other(room.player, npc)
	if not await say(room, "velvet2_" + npc.npc_id):
		return true
	_keep("velvet2", "mail", _kept("velvet2", "mail") | bit)
	GameState.take_key("velvet_mail")
	if _kept("velvet2", "mail") == 7:
		Quests.set_step("velvet2", 1)
	save()
	_packs_up(room, npc)
	return true

## Packed in one line, and out of the south door.
func _packs_up(room, npc: NPC) -> void:
	npc.mode = "leave"
	npc.rest_pose = ""
	var bag := _load(npc, "case")
	bag.position = Vector2(8, -14)
	if not await walk(room, npc, SOUTH_DOOR, 74.0) or not is_instance_valid(npc):
		return
	Audio.sfx("door", -8.0)
	var tw := npc.create_tween()
	tw.tween_property(npc, "modulate:a", 0.0, 0.3)
	await wait(room, 0.35)
	if valid(room) and is_instance_valid(npc):
		room.remove_npc(npc)

## Mrs. Lind and the punching bag: ten pins, every night, till two.
func _hits_back(room, npc: NPC) -> void:
	while await wait(room, 1.15):
		if not is_instance_valid(npc) or not npc.talkable:
			return
		if Story.busy or absf(room.player.position.x - npc.position.x) < 60.0:
			continue
		npc.facing = 1
		Audio.sfx("punch_light", -17.0)
		var tw := npc.create_tween()
		tw.tween_property(npc.visual, "position:x", 6.0, 0.08)
		tw.tween_property(npc.visual, "position:x", 0.0, 0.2)

func _load(npc: NPC, kind: String) -> Node2D:
	var l := Things.Load.new()
	l.kind = kind
	npc.add_child(l)
	return l

# ---------------------------------------------------------------- velvet3: the van
func _van_up(room) -> void:
	_van = Things.put(room, Things.Van.new(), VAN)
	var foot: Rect2 = Things.Van.FOOT
	room.blockers.append(Rect2(foot.position + VAN, foot.size))
	var n := 0
	for id in DOORS:
		var p := person(room, id, TAIL + Vector2(-26.0 * n, 4.0 * (n % 2)), {"mode": "leave", "facing": -1})
		var l := _load(p, Things.Load.KINDS[n])
		l.visible = false
		_movers.append({"npc": p, "door": DOORS[id], "out": true, "load": l, "who": n, "trip": 0})
		n += 1
	_van.full = 1.0 - _kept("velvet3", "in") / 1000.0
	if _running("velvet3", 0):
		_mark(room, TAIL, "velvet_van", str(Content.quests.velvet3.name))

func use_velvet_van(room: Node, _prop: Prop) -> void:
	if _running("velvet3", 0) and not room.combat_active():
		Story.busy = true
		await _keep_them_off(room)
		Story.busy = false

## Everything has to get from the van into three houses while the Front Desk comes in from both sides: Kiki's wall again
## (chains.gd). Every third man makes for the van, and as long as one of them is at it nobody carries. What is in stays in,
## so a knockout costs the fight, not the furniture.
func _keep_them_off(room) -> void:
	if not await _calm(room) or _van == null:
		return
	Story.busy = true
	_street_is_ours(room)
	for m in _marks.duplicate():
		_unmark(room, m.prop)
	_back = "x:1000"
	lock(room, str(Content.quests.velvet3.steps[0]))
	_call_out(room, "velvet3_start")
	var inn := _kept("velvet3", "in") / 1000.0
	var seconds := maxf(num("van", "seconds", 48.0), 1.0)
	var reach := num("van", "near", 40.0)
	var most := int(num("van", "men", 4.0))
	var said := {}
	for row in [[0.30, "velvet3_30"], [0.60, "velvet3_60"], [0.90, "velvet3_90"]]:
		if inn >= row[0]:
			said[row[1]] = true
	var piano: Node2D = null
	var next := 0.5
	var side := 1
	var came := 0
	while inn < 1.0:
		if not await _tick(room):
			return
		next -= DT
		if next <= 0.0 and room.enemies_alive() < most:
			var e: Enemy = Story._spawn_from_side(room, VAN_MEN[came % VAN_MEN.size()], side)
			if came % 3 == 0:
				e.queues = false              # he does not wait his turn, he goes to see about the van
				e.seek_spot = TAIL + Vector2(randf_range(-10.0, 14.0), randf_range(6.0, 18.0))
			came += 1
			side = -side
			next = 0.8 if came == 1 else (4.5 if inn < 0.5 else 3.5)
		var held := _at_the_van(room, reach)
		_van.held = held
		if not held:
			inn = minf(1.0, inn + DT / seconds)
			_keep("velvet3", "in", int(inn * 1000.0))
			_van.full = 1.0 - inn
		if inn >= PIANO_FROM and piano == null:
			piano = Things.put(room, Things.Piano.new(), Vector2(TAIL.x - 30.0, PIANO_Y))
		_carry(piano, inn, not held)
		for row in [[0.30, "velvet3_30"], [0.60, "velvet3_60"], [0.90, "velvet3_90"]]:
			if inn >= row[0] and not said.has(row[1]):
				said[row[1]] = true
				bubbles(room, row[1])
		if world and world.hud:
			world.hud.set_timer("%s %d%%" % [short("hud velvet3_meter"), int(inn * 100.0)])
	_van.held = false
	if world and world.hud:
		world.hud.set_timer("")
	for a in room.actors:
		if a is Enemy:
			(a as Enemy).seek_spot = Vector2.INF
	if not await _calm(room):
		return
	unlock(room)
	_back = ""
	if not await wait(room, 0.5):
		return
	open(room)
	await dark(true, 0.35)
	if not valid(room):
		return
	_van_gone(room, piano)
	Quests.set_step("velvet3", 1)
	_moved_in(room, true)
	await dark(false, 0.35)
	close(room)
	save()

## Is one of them within reach of the van? A few steps are enough to stop everybody.
func _at_the_van(room, reach: float) -> bool:
	var foot := Rect2(Things.Van.FOOT.position + VAN - Vector2(24, 0), Things.Van.FOOT.size + Vector2(24, 0))
	for a in room.actors:
		if a is Enemy and not a.dead and not a.entering and a.team == Actor.TEAM_ENEMY and a.state != "knockdown" and not a.lying:
			var near := Vector2(clampf(a.position.x, foot.position.x, foot.end.x), clampf(a.position.y, foot.position.y, foot.end.y))
			if near.distance_to(a.position) < reach:
				return true
	return false

## Three people between a van and three doors, each with something in his arms on the way in; at the end all of them and the piano.
func _carry(piano: Node2D, inn: float, moving: bool) -> void:
	if piano != null:
		piano.position.x = lerpf(TAIL.x - 30.0, DOORS.osei.x + 6.0, (inn - PIANO_FROM) / (1.0 - PIANO_FROM))
	for m in _movers:
		var n: NPC = m.npc
		if not is_instance_valid(n):
			continue
		var to: Vector2 = m.door if m.out else TAIL
		var pace := 62.0
		if piano != null:
			to = Vector2(piano.position.x, PIANO_Y) + [Vector2(-34, 1), Vector2(34, 1), Vector2(-66, 12)][m.who]
			pace = 110.0
			m.load.visible = false
		elif moving:
			m.load.visible = m.out
		if not moving:
			pose(n, "carry" if m.load.visible else "idle")
			continue
		var d := to - n.position
		if d.length() <= pace * DT:
			n.position = to
			if piano == null:
				m.out = not m.out
				if m.out:
					m.trip += 1
					m.load.kind = Things.Load.KINDS[(m.who + m.trip * 4) % Things.Load.KINDS.size()]
				else:
					Audio.sfx("wood_knock", -20.0)
		else:
			n.position += d.normalized() * pace * DT
			if absf(d.x) > 1.0:
				n.facing = 1 if d.x > 0.0 else -1
		if piano != null and d.length() < 6.0:
			n.facing = [1, -1, 1][m.who]                # one walks backwards, one pushes, one gives directions
		pose(n, "carry_walk" if m.load.visible or (piano != null and m.who < 2) else "walk")
		m.load.position = Vector2(n.facing * 9.0, -22)

func _van_gone(room, piano: Node2D) -> void:
	for m in _movers:
		if is_instance_valid(m.npc):
			room.remove_npc(m.npc)
	_movers = []
	if is_instance_valid(piano):
		piano.queue_free()
	if _van:
		var foot: Rect2 = Things.Van.FOOT
		room.blockers.erase(Rect2(foot.position + VAN, foot.size))
		_van.queue_free()
		_van = null

## Three houses with somebody in them: the neighbours are about, and a pram and a bicycle stand there.
func _moved_in(room, about: bool) -> void:
	if about:
		for id in HOME:
			var n := person(room, id, HOME[id], {"mode": "wander", "facing": 1})
			n.talkable = id == "lind" and After.parts.has("opening") and After.parts.opening.carries(4)      # there is a letter for her
	if _moved == null and (Quests.state("velvet3") != "done" or not _painted(room, "velvet3")):
		_moved = Things.put(room, Things.Moved.new(), Vector2(1352, 224))

## Sundays at four. The tune, note by note: [half tones from the first, seconds until the next]; -1 seconds means the wrong one.
const TUNE := [[0, 0.55], [-3, 0.55], [2, 0.55], [0, 0.8], [5, 0.55], [4, 0.55], [2, 0.55], [1, -0.9]]
const AGAIN := [[4, 0.55], [2, 0.7], [1, -1.2]]

func _sunday(room, npc: NPC) -> void:
	if not await say(room, "velvet3_return_1"):
		return
	open(room, 930.0)
	pose(npc, "idle")
	face(npc, -1)
	face(room.player, -1)
	_hush(true)
	if not await _piano(room):
		return
	_hush(false)
	pose(npc, "nod")
	await wait(room, 0.7)
	pose(npc, "")
	if not await say(room, "velvet3_return_2"):
		return
	Quests.complete("velvet3")
	_repaint(room)
	if _moved != null and _painted(room, "velvet3"):
		_moved.queue_free()
		_moved = null
	close(room)
	save()

## From an upper window of No. 10. The recording is `velvet_piano`, eight seconds, in the rhythm above; without it a bell plays.
func _piano(room) -> bool:
	var notes: Node2D = Things.put(room, Things.Notes.new(), Vector2(830, 128), true, false)
	notes.z_index = 20
	var keys := Things.Keys.new()
	room.add_child(keys)
	var own: bool = Audio.has_sfx("velvet_piano")
	if not await wait(room, 0.5):
		return false
	if own:
		Audio.sfx("velvet_piano", 0.0, 0.0)
	for tune in [TUNE, AGAIN]:
		for n in tune:
			if not own:
				keys.strike(n[0])
			notes.sing(n[1] < 0.0)
			if not await wait(room, absf(n[1])):
				return false
		if tune == TUNE and not await wait(room, 0.7):
			return false
	notes.queue_free()
	keys.queue_free()
	return true

# ---------------------------------------------------------------- velvet4: the brass
func _what_is_it(room) -> void:
	var pick := _kept("velvet4", "pick")
	if pick == 0:
		var words := "velvet4_wait"
		if not Quests.is_active("velvet4"):
			Quests.start("velvet4")
			save()
			words = "velvet4_offer"
		pick = 1 + clampi(await ask(room, words, PICKS), 0, PICKS.size() - 1)
		if not valid(room):
			return
		_keep("velvet4", "pick", pick)
		if pick == 1:
			GameState.add_cash(300)
			Audio.sfx("cash_big")
		save()
		open(room)
		await dark(true, 0.25)
		if not valid(room):
			return
		if _heap:
			_heap.queue_free()
			_heap = null
		_show_brass(room)
		await dark(false, 0.25)
		close(room)
	if not await say(room, ANSWERS[pick - 1]) or not await say(room, "velvet4_done"):
		return
	Quests.complete("velvet4")
	_repaint(room)
	save()

## What the street has got out of it. (Sold: nothing at all.)
func _show_brass(room) -> void:
	match _kept("velvet4", "pick"):
		2: Things.put(room, Things.Numbers.new(), Vector2.ZERO, true)
		3: Things.put(room, Things.Hopscotch.new(), GRID, true)

# ================================================================ the trolley
func talk_mags(room: Node, npc: NPC) -> bool:
	if GameState.check("stage==a4_tell & !a4_told"):
		await Story._chat(npc)            # the phone rings, and it is not for her
		return true
	if not GameState.quiet_streets():
		if Quests.available("trolley"):
			if await say(room, "trolley_offer"):
				Quests.start("trolley")
				save()
			return true
		if Quests.is_active("trolley"):
			await say(room, "trolley_wait")
	if valid(room):
		await Story._hub_keeper(room, npc)
	return true

## It stands where it was left, in the room where it was left.
func _soup(room: Node, here: int) -> void:
	if not _running("trolley", 0) or GameState.quiet_streets() or _kept("trolley", "at") != here:
		return
	var way: Array = SOUP[here].way
	_trolley = SoupTrolley.put(room, SoupTrolley.on_way(way, float(_kept("trolley", "x"))), way)
	_trolley.speed = num("trolley", "speed", 38.0)
	_trolley.near = num("trolley", "near", 90.0)
	# every pot that went over leaves him a little more: nobody has to be good at this
	_trolley.blow = maxf(num("trolley", "blow", 20.0) / 100.0 * pow(num("trolley", "pot", 0.85), _kept("trolley", "pots")), 0.06)
	_trolley.tip = clampf(_kept("trolley", "tip") / 100.0, 0.0, 0.9)
	_street_is_ours(room)
	if here == 1:
		_cleaners(room)
	_walk_it(room, _trolley, here)

func _walk_it(room, t: NPC, here: int) -> void:
	var men: Array = SOUP[here].men
	var met := {}
	for i in men.size():
		met[i] = t.at.x > men[i][0]
	var begun: bool = here == 1 or t.at.x > SOUP[0].way[0].x + 2.0 or _kept("trolley", "pots") > 0
	var half: bool = here == 0 or t.at.x > HALFWAY
	var locked := false
	while await _tick(room) and is_instance_valid(t):
		_back = "x:%d" % int(maxf(t.at.x - 26.0, 30.0))
		if t.over:
			await _spill(room, t)
			return
		if not begun and t.v > 0.0:
			begun = true
			bubbles(room, "trolley_start")
		if not half and t.at.x >= HALFWAY:
			half = true
			bubbles(room, "trolley_half")
		if room.enemies_alive() == 0 and not _coming:
			if locked:
				locked = false
				unlock(room)
			# only what is won is kept: whoever goes away in the middle of a fight finds it before that fight
			_keep("trolley", "x", int(t.at.x))
			_keep("trolley", "tip", int(t.tip * 100.0))
		for i in men.size():
			if not met[i] and t.at.x >= men[i][0] and room.enemies_alive() <= 1 and not _coming:
				met[i] = true
				locked = true
				lock(room, SOUP[here].lock)
				_ambush(room, men[i])
		if t.arrived() and room.enemies_alive() == 0 and not _coming and not Story.busy:
			if here == 0:
				await _through_the_doors(room, t)
			else:
				await _supper(room, t)
			return

func _ambush(room, row: Array) -> void:
	_coming = true
	if str(row[1]) != "":
		_call_out(room, row[1])
	var side := 1
	for id in row[2]:
		Story._spawn_from_side(room, id, side)
		side = -side
		if not await wait(room, 0.4):
			return
	_coming = false

## Into the tower, a few steps ahead of him.
func _through_the_doors(room, t: NPC) -> void:
	t.going = false
	_keep("trolley", "at", 1)
	_keep("trolley", "x", 0)
	_back = ""
	Audio.sfx("door", -4.0)
	var tw := t.create_tween().set_parallel()
	tw.tween_property(t, "at:x", room.width + 20.0, 1.0)
	tw.tween_property(t, "self_modulate:a", 0.0, 0.8)
	save()
	await wait(room, 1.1)
	if valid(room) and is_instance_valid(t):
		room.remove_npc(t)
		_trolley = null

## Over it goes. Nobody says anything for half a second; then Mags does, from the other side of the Plaza.
func _spill(room, t: NPC) -> void:
	Story.busy = true
	_back = ""
	for a in room.actors:
		if a is Enemy:
			a.frozen = true
	room.set_cutscene(true)
	Audio.sfx("metal_clang")
	Audio.sfx("plates")
	Audio.sfx("splash", -2.0)
	room.shake(6)
	_keep("trolley", "at", 0)
	_keep("trolley", "x", 0)
	_keep("trolley", "tip", 0)
	_keep("trolley", "pots", _kept("trolley", "pots") + 1)
	if not await wait(room, 0.5):
		return
	_hush(true)
	if not await wait(room, 0.6):
		return
	_hush(false)
	if not await say(room, "trolley_tip"):
		return
	if await go("up_plaza", "door:deliveries") != null:
		await dark(false, 0.4)

## Twelve people who mop up after dinner, behind a table that was never laid for them.
func _cleaners(room) -> void:
	_table = Things.put(room, Things.Table.new(), TABLE)
	room.blockers.append(TABLE_FOOT)
	var own: bool = SpriteLib.has_sheet("cleaner")
	for i in 12:
		var n: NPC = room.spawn_npc("cleaner", "cleaner" if own else ["towna", "townb", "townc", "townd"][i % 4],
			Vector2(958.0 + i * 25.0, 223.0 + (i % 2) * 6.0), {"mode": "leave", "talk": false, "facing": -1 if i % 3 else 1})
		if not own:
			n.modulate = BLUE
		var mop := Things.Mop.new()
		mop.position = Vector2(8.0 * n.facing, 1)
		mop.look = i
		n.add_child(mop)
		_hall.append({"npc": n, "mop": mop})

const SEATS := [Vector2(1046, 227), Vector2(1061, 227), Vector2(1077, 227), Vector2(1092, 227), Vector2(1108, 227), Vector2(1123, 227),
	Vector2(1139, 227), Vector2(1154, 227), Vector2(1026, 236), Vector2(1012, 244), Vector2(1056, 254), Vector2(1144, 254)]

func _supper(room, t: NPC) -> void:
	open(room, 1104.0)
	_back = ""
	t.going = false
	t.escort = false
	t.team = Actor.TEAM_NEUTRAL
	t.tip = 0.0
	# twelve mops go down
	var doors: Node2D = Things.put(room, Things.Mop.new(), Vector2(1182, 219))
	doors.many = 12
	Audio.sfx("wood_knock", -4.0)
	for i in _hall.size():
		if is_instance_valid(_hall[i].npc):
			_hall[i].mop.queue_free()
			_sits_down(room, _hall[i].npc, SEATS[i])
	var porter := person(room, "porter", Vector2(1262, 242), {"mode": "leave", "facing": -1})
	walk(room, porter, Vector2(1180, 241), 62.0)
	for i in 12:
		if not await wait(room, 0.13):
			return
		_table.bowls = i + 1
		Audio.sfx("plates", -18.0, 0.15)
	if not await wait(room, 0.8):
		return
	_table.cake = true
	if is_instance_valid(porter):
		var spoon := Things.Spoon.new()
		spoon.position = Vector2(-8.5, -17)         # his hands; it leans away from him, or it would be in his eye
		spoon.rotation = -0.5
		porter.add_child(spoon)
	if not await say(room, "trolley_done"):
		return
	Quests.complete("trolley")
	close(room)
	save()

func _sits_down(room, n: NPC, at: Vector2) -> void:
	if await walk(room, n, at, 92.0) and is_instance_valid(n):
		n.facing = 1 if at.x < TABLE.x else -1
		pose(n, "eat" if n.has_pose("eat") else "carry")
