extends Act4Part
## The strike crew changes sides, the lights, the antenna on the wheel. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
## bw_steps, stage a4_fair: four men wait at the arch; whoever goes down in wave st1 gets up as a neighbour and queues for Otto
## (a4_otto). bw_midway: three breakers, three waves, three stretches of light (a4_lights); then night falls, the room is loaded
## again as the open fair, and Tess takes her antenna west (a4_antenna). Stage a4_date until the arch: Rook's call from the
## loudspeakers (_tape) and a fair that sells nothing to somebody who is alone (_alone).

const Things := preload("res://scripts/act4/crew_things.gd")

const DESK := Vector2(975, 232)                         # where Otto stands and hires
const LADDERS := [896.0, 1046.0, 930.0, 1012.0]         # x of the ladders on the arch, in the order the men take them
const RUNG := 32.0                                      # the fourth rung: over it their mallets reach the letters, and the ladder goes on
const MIDDLE := 971.0                                   # of the arch: everybody works towards it
const BOXES := [1560.0, 1080.0, 650.0]                  # the three breakers, in the order they are thrown
const STRETCH := [[1440.0, 1920.0], [960.0, 1440.0], [480.0, 960.0]]
const CALLERS := [["strand_barker", 1640.0], ["strand_tumbler", 1270.0], ["strand_ed", 596.0]]
const KEEPERS := [["a4_alone_pepper", "pepper", 815.0], ["a4_alone_juggler", "strand_juggler", 1200.0],
	["a4_alone_tumbler", "strand_tumbler", 1430.0], ["a4_alone_otto", "otto", 1700.0]]
const STROLLERS := [[392, 304, -1], [446, 236, -1], [522, 328, -1], [596, 262, -1], [778, 236, 1], [930, 318, 1], [972, 246, 1]]      # away from the two at the pole
const UNDER_THE_WHEEL := [Vector2(700, 250), Vector2(660, 246)]      # he and she, above the text box

var crew: Dictionary = {}        # the hiring, as long as Nico is in the room: waiting, hired, total, ladders
var job: Dictionary = {}         # the lights, the same: see _begin_job()
var again := false               # he got up where he fell: nobody says the first words twice
var tape := false                # Rook's call is running
var climb_until := 0             # Tess is on the wheel until then (msec)

func enter(room: Node) -> void:
	crew = {}
	job = {}
	match str(room.room_id):
		"bw_steps": _steps(room)
		"bw_midway": _midway(room)
		"bw_wheel": _wheel(room)

func leave(_room: Node) -> void:
	crew = {}
	job = {}

func defeat(room: Node, retrying: bool) -> void:
	again = retrying and room != null and str(room.room_id) == "bw_midway" and GameState.stage == "a4_fair"

# ---------------------------------------------------------------- small helpers
## One tick in which the game really ran: neither a menu nor a lesson holds it. False when the room has gone.
func beat(room) -> bool:
	await get_tree().physics_frame
	while valid(room) and (get_tree().paused or world.is_sim_paused()):
		await get_tree().physics_frame
	return valid(room)

## The first of these sounds that is there: the act's own come later than its scenes.
func sound(ids: Array, db: float = 0.0) -> void:
	for id in ids:
		if Audio.has_sfx(id):
			Audio.sfx(id, db)
			return

func _of_wave(room: Node, wid: String) -> Array:
	return room.actors.filter(func(a): return is_instance_valid(a) and a is Enemy and a.wave_id == wid and not a.dead)

## Does the room's own picture change with this flag? Then what is drawn here only bridges the moment.
func _painted(room: Node, f: String) -> bool:
	return room.vis.gated.any(func(g): return f in str(g.gate.get("requires", "")))

## People whose time has come while Nico is in the room (a room reads its list only when it is built).
func _people_now(room: Node) -> void:
	for n in room.enc.get("npcs", []):
		if room.find_npc(str(n.id)) == null and GameState.check(str(n.get("requires", ""))) and not (n.has("hide_if") and GameState.check(str(n.hide_if))):
			room.spawn_npc(str(n.id), str(n.get("sprite", n.id)), Vector2(float(n.x), float(n.y)), n)

## One step of somebody who walks while the game goes on. True when he has arrived.
func _step(n: NPC, to: Vector2, speed: float) -> bool:
	var d := to - n.position
	if d.length() <= speed / 60.0:
		n.position = to
		n.scripted_anim = ""
		return true
	n.position += d.normalized() * speed / 60.0
	n.scripted_anim = "walk"
	if absf(d.x) > 1.0:
		n.facing = int(signf(d.x))
	return false

# ================================================================ 1. the hiring (bw_steps, wave st1)
func _steps(room: Node) -> void:
	if GameState.stage != "a4_fair":
		return
	if room.waves_done.has("st1"):
		flag("a4_crew_done")               # beaten is beaten, whatever a save has forgotten: nobody waits for them twice
	if has("a4_crew_done"):
		crew = {"ladders": []}
		var men: Array = room._wave_def("st1").get("enemies", [])
		for i in men.size():
			_up(room, room.spawn_npc("strike_man", str(men[i].get("sprite", men[i].id)), Vector2.ZERO, {"mode": "hired", "talk": false}), i, true)
		return
	_they_wait(room)
	if not has("a4_tonight_seen"):
		flag("a4_tonight_seen")
		# a district that has just grown quiet has a card of its own: one after the other
		if await wait(room, 0.7) and await until(room, func(): return world.hud.card_t <= 0.0):
			card(short("hud a4_fair"))

## They stand there before the fight, busy with the arch. When the wave starts, the fighters take their places in one tick.
func _they_wait(room: Node) -> void:
	var men: Array = []
	var rope: Things.Rope = null
	for r in room._wave_def("st1").get("enemies", []):
		var n: NPC = room.spawn_npc("strike_man", str(r.get("sprite", r.id)), room.clamp_ground(Vector2(float(r.get("x", 980)), float(r.get("y", 280)))),
			{"mode": "idle", "talk": false, "facing": int(r.get("facing", -1))})
		if r.has("weapon"):
			n.equip_weapon(str(r.weapon))
		if "heavy" in str(r.id):
			rope = Things.Rope.put(room, Vector2(872, 221), n.position + Vector2(-9, -27))
		men.append(n)
	if not await until(room, func(): return not _of_wave(room, "st1").is_empty()):
		return
	# not a "lock" of the wave: that would open, and say so, with Otto still in the middle of it
	lock(room, str(room._wave_def("st1").get("lock_text", "")))
	for n in men:
		room.remove_npc(n)
	if rope:
		rope.let_go()
	var foes := _of_wave(room, "st1")
	crew = {"waiting": [], "hired": 0, "total": foes.size(), "ladders": []}
	for e in foes:
		e.defeated.connect(_man_down.bind(room))
	_hiring(room, foes)
	# surf and nothing else until the first blow
	var hp: int = room.player.hp
	if await until(room, func(): return room.player.hp < hp or foes.any(func(e): return not is_instance_valid(e) or e.hp < e.max_hp)):
		music(str(Content.room("bw_steps").get("music", "boardwalk")), 0.3)

## He lies there for a second. Then he gets up, without his iron, and it is somebody with two girls and a truck.
func _man_down(e: Actor, room: Node) -> void:
	var sheet := str((e as Enemy).enemy_id)
	var at := e.position
	for i in 60:
		if not await beat(room):
			return
		if is_instance_valid(e):
			at = e.position
	var n: NPC = room.spawn_npc("strike_man", sheet, room.clamp_ground(at), {"mode": "hired", "talk": false, "facing": 1 if at.x < DESK.x else -1})
	n.set_state("getup")
	if is_instance_valid(e):
		room.remove_actor(e)
	if crew.has("waiting"):
		crew.waiting.append(n)

## Otto hires them one after the other while the fight goes on. It is a queue, politely.
func _hiring(room: Node, foes: Array) -> void:
	var words: Array = Content.bubbles.get("a4_otto_start", [])
	var near: Array = foes.filter(func(e): return is_instance_valid(e) and not e.dead)
	near.sort_custom(func(a, b): return absf(a.position.x - room.player.position.x) < absf(b.position.x - room.player.position.x))
	if not await bubble(room, near[0] if not near.is_empty() else null, str(words[0][1])):
		return
	var otto := person(room, "otto", Vector2(970, 219), {"facing": 1})
	otto.mode = "hired"
	crew.clip = Things.Clip.put(otto)
	_count_men()
	_line(room)
	walk(room, otto, DESK, 26.0)
	if not await bubble(room, otto, str(words[1][1])):
		return
	while int(crew.hired) < int(crew.total):
		if not await beat(room):
			return
		if crew.waiting.is_empty():
			face(otto, 1 if room.player.position.x > otto.position.x else -1)
			continue
		var n: NPC = crew.waiting[0]
		if n.position.distance_to(_place(0)) > 2.0:
			continue
		var k := int(crew.hired) + 1
		if k <= 2:
			face(otto, 1)          # for the last two he does not look up, he only writes
		for row in Content.bubbles.get("a4_otto_%d" % mini(k, 4), []):
			if not await bubble(room, n if str(row[0]) == "strike_man" else otto, str(row[1]), maxf(1.6, reading(str(row[1])))):
				return
		crew.hired = k
		crew.waiting.erase(n)
		sound(["clack", "ui_confirm"], -8.0)
		_count_men()
		_up(room, n, k - 1)

func _count_men() -> void:
	world.hud.set_timer(short("hud a4_hired", int(crew.get("hired", 0))))
	if is_instance_valid(crew.get("clip")):
		crew.clip.ticks = int(crew.get("hired", 0))

## The place of number `i` in the queue in front of Otto.
func _place(i: int) -> Vector2:
	return DESK + Vector2(29.0 + 21.0 * i, 7.0 + 3.0 * (i % 2))

func _line(room: Node) -> void:
	while await beat(room) and int(crew.get("hired", 0)) < int(crew.get("total", 0)):
		for i in crew.waiting.size():
			var n: NPC = crew.waiting[i]
			if n.state != "getup" and _step(n, _place(i), 92.0):
				n.facing = -1

## He fetches a ladder from the inside of the arch, puts it up under the letters, climbs and hammers. `there`: he has been
## at it for a while.
func _up(room: Node, n: NPC, i: int, there: bool = false) -> void:
	var x: float = LADDERS[i % LADDERS.size()]
	var foot := Vector2(x, room.walk_top + 2.0)
	if there:
		n.position = foot
		n.z = RUNG
		if not _painted(room, "a4_crew_done"):
			crew.ladders.append(Things.Ladder.put(room, x, room.walk_top + 1.0))
	else:
		if not await walk(room, n, Vector2(DESK.x + 4.0, room.walk_top + 2.0), 96.0):
			return
		var l := Things.Ladder.put(room, x, room.walk_top + 1.0)
		crew.ladders.append(l)
		l.carry(n)
		if not await walk(room, n, foot, 80.0):
			return
		if is_instance_valid(l):
			l.stand()
			sound(["wood_knock", "weapon_hit_blunt"], -16.0)
		if not await wait(room, 0.4):
			return
	n.set_meta("scripted_freeze", true)
	n.frozen = true
	face(n, 1 if x < MIDDLE else -1)
	while n.z < RUNG:
		n.z += 0.7
		n.scripted_anim = "walk"
		if not await beat(room):
			return
	# a few blows, a look at what they have done, each in his own time
	var t := 47 * i
	while await beat(room) and is_instance_valid(n):
		t += 1
		var k := t % (190 + 24 * i)
		n.scripted_anim = "hammer" if k < 144 and n.has_pose("hammer") else "swing" if k % 60 < 22 else "stand" if n.has_pose("stand") else "hammer"
		if n.anim == "hammer" and n.anim_frame == 4 and n.anim_frame != int(n.get_meta("nailed", 0)) and room.on_screen(n, 0):
			sound(["hammer", "weapon_hit_blunt"], -20.0)
		n.set_meta("nailed", n.anim_frame)

func clear_st1(room: Node) -> void:
	flag("a4_crew_done")          # first of all: closed now, nobody fights them again
	save()
	# the ways out stay shut until the queue is through
	await until(room, func(): return int(crew.get("hired", 9)) >= int(crew.get("total", 0)), 60.0)
	if valid(room):
		await a4_otto(room)

func a4_otto(room: Node) -> void:
	open(room, 990.0)
	world.hud.set_timer("")
	var nico: Player = room.player
	var otto := person(room, "otto", DESK, {"facing": 1})
	if _painted(room, "a4_crew_done"):
		for l in crew.get("ladders", []):
			l.queue_free()
	room.vis.refresh_state()
	walk(room, otto, Vector2(975, 238), 24.0)
	var to := Vector2(1010, 262)
	if not await walk(room, nico, to, clampf(nico.position.distance_to(to) / 1.6, 70.0, 230.0)):
		return
	face_each_other(nico, otto)
	if not await say(room, "a4_otto"):
		return
	stamps("OPEN")
	if not await wait(room, 1.4):
		return
	walk(room, otto, Vector2(970, 219), 14.0)        # back through the arch: next time he stands on the Midway
	if not await wait(room, 1.6):
		return
	gone(room, "otto")
	unlock(room)
	close(room)
	save()

# ================================================================ 2. the lights (bw_midway)
func _midway(room: Node) -> void:
	if GameState.stage == "a4_fair" and not has("a4_lights_done"):
		_hang_lamps(room)
		if has("a4_crew_done"):
			for c in CALLERS:
				person(room, str(c[0]), Vector2(float(c[1]), 230.0), {"facing": 1})
	elif GameState.stage == "a4_date" and not has("a4_arch_done"):
		_alone(room)

## What the room's picture does not show of the lamps is drawn: Birdie's end, and the third stretch, which is only painted
## as part of the open fair.
func _hang_lamps(room: Node) -> void:
	var rows: Array = []
	for n in [1, 2, 3]:
		rows.append(Things.Lamps.put(room, STRETCH[n - 1][0], STRETCH[n - 1][1], not _painted(room, _brk(n)), has(_brk(n))))
	if has("boss_birdie") and not _painted(room, "boss_birdie"):
		Things.Lamps.put(room, 0.0, 480.0, true, true)
	job = {"rows": rows}

func _brk(n: int) -> String:
	return "a4_brk%d" % n

func _lit() -> int:
	return [1, 2, 3].filter(func(n): return has(_brk(n))).size()

func _count_lights() -> void:
	world.hud.set_timer(short("hud a4_lights", _lit()))

func _box(room: Node, n: int) -> Prop:
	for p in room.props:
		if is_instance_valid(p) and GameState.pick(p.talk, "") == "breaker%d" % n:
			return p
	return null

## job: on, t (ticks), due (the breaker that glows, 0 = none), mark (its glow), glow (how long), first {n: tick it first came
## on}, begun {n}, man {n: who comes to put it out}, errand {n}, stopped {n}, spoke {n}, tess ("" = she fights along), held.
func a4_lights(room: Node) -> void:
	var last := 0
	for n in [1, 2, 3]:
		if has(_brk(n)):
			last = n
	if not job.has("rows"):
		_hang_lamps(room)
	job.merge({"on": true, "t": 0, "due": 0, "mark": null, "glow": 0.0, "first": {}, "begun": {}, "man": {}, "errand": {},
		"stopped": {}, "spoke": {}, "tess": "", "held": false}, true)
	lock(room, "lock bw_midway a4_lights")
	var nico: Player = room.player
	var first := last == 0 and not again
	again = false
	if first:
		var tess := person(room, "tess", Vector2(1760, 240), {"facing": -1})
		if absf(nico.position.x - tess.position.x) > 260.0:          # he came from the other side: she runs to meet him
			bat(room)
			await until(room, func(): return absf(nico.position.x - tess.position.x) < 90.0, 12.0)
		else:
			pose(tess, "look_up")
		if not await bubbles(room, "a4_lights_start"):
			return
		pose(tess, "")
		toast("a4_breaker")
	else:
		person(room, "tess", room.clamp_ground(nico.position + Vector2(38, 7)), {"facing": -1})
	bat(room)
	_count_lights()
	# what is lit already stays lit; the men of the last stretch come once more, unless they were beaten
	for n in range(1, last + 1):
		if has(_brk(n)):
			job.first[n] = 0
			job.begun[n] = true
			job.stopped[n] = n < last or room.waves_done.has("l%d" % n)
	if last > 0 and not job.stopped.get(last, true):
		room.start_wave("l%d" % last)
	while await beat(room):
		if room.cutscene or world.dialogue_active():
			continue
		job.t += 1
		for n in [1, 2, 3]:
			if job.begun.has(n) and not job.stopped[n]:
				_watch_man(room, n)
		var due := _due()
		if due != int(job.due):
			_mark(room, due)
		if due > 0 and str(job.tess) == "":
			job.glow += 1.0 if room.enemies_alive() == 0 else 0.34     # in a fight she has a bat to swing, and waits longer
			if float(job.glow) >= num("lights", "tess_after", 10.0) * 60.0:
				_tess_throws(room, due)
		if job.first.has(3) and str(job.tess) == "" and int(job.t) - int(job.first[3]) > int(num("lights", "hold_after", 60.0) * 60.0):
			_tess_holds(room)
		if _lit() == 3 and job.begun.has(3) and _men_down(room):
			break
	if valid(room):
		await _night_falls(room)

func _men_down(room: Node) -> bool:
	return room.enemies_alive() == 0 and room.wave_queue.is_empty() and not ["l1", "l2", "l3"].any(func(w): return room.active_waves.has(w))

## The breaker that wants to be thrown: the first dark one, as soon as the man of the one before has been stopped.
func _due() -> int:
	for n in [1, 2, 3]:
		if not has(_brk(n)):
			return n if n == 1 or job.stopped.get(n - 1, false) else 0
	return 0

func _mark(room: Node, n: int) -> void:
	for i in [1, 2, 3]:
		var p := _box(room, i)
		if p:
			p.on_hit = Callable()
			p.depth_r = maxf(p.footprint.y / 2.0, 3.0)
	if job.get("mark") != null and is_instance_valid(job.mark):
		job.mark.queue_free()
	job.mark = null
	job.due = n
	job.glow = 0.0
	var box := _box(room, n)
	if box:
		job.mark = Things.Due.put(room, box)
		box.depth_r = 15.0           # it hangs on the wall: whoever stands in front of it reaches it
		box.on_hit = func(_who): _throw(room, n)

func use_breaker1(room: Node, _pr: Prop) -> void:
	await _use_box(room, 1)

func use_breaker2(room: Node, _pr: Prop) -> void:
	await _use_box(room, 2)

func use_breaker3(room: Node, _pr: Prop) -> void:
	await _use_box(room, 3)

func _use_box(room: Node, n: int) -> void:
	if int(job.get("due", 0)) == n:
		_throw(room, n)
	else:
		await Act4.look(room, "breaker%d" % n)

## ACTION, any blow, or Tess: the stretch comes on with a thump.
func _throw(room: Node, n: int) -> void:
	if not job.get("on", false) or has(_brk(n)):
		return
	flag(_brk(n))
	_mark(room, 0)
	sound(["breaker", "metal_clang"])
	sound(["ball_thud", "slam"], -5.0)
	room.shake(7)
	room.spawn_fx("block_spark", Vector2(BOXES[n - 1], 223.0), 24.0)
	(job.rows[n - 1] as Things.Lamps).run(BOXES[n - 1], 0.5)
	room.vis.refresh_state(0.5)
	_count_lights()
	save()
	if not job.first.has(n):
		job.first[n] = job.t
	if not job.begun.has(n):
		job.begun[n] = true
		job.stopped[n] = false
		bubbles(room, _brk(n))
		room.start_wave("l%d" % n)
	elif not job.stopped[n] and is_instance_valid(job.man.get(n)):
		job.man[n].errand = job.errand[n].duplicate(true)         # nobody has touched him yet: he goes back to it

## The doorman who looks at nobody. He is stopped by one hit; after a minute he gives it up by himself.
func _watch_man(room: Node, n: int) -> void:
	if not job.man.has(n):
		for e in _of_wave(room, "l%d" % n):
			if str(e.errand.get("kind", "")) == "switch":
				e.errand["ticks"] = LaneHazard.warning(num("lights", "switch", 120.0))
				job.man[n] = e
				job.errand[n] = e.errand.duplicate(true)
				e.damaged.connect(func(_a, _d): _stopped(n))
		if not job.man.has(n) and room.waves_done.has("l%d" % n):
			_stopped(n)
		return
	var man = job.man[n]
	if not is_instance_valid(man) or man.dead:
		_stopped(n)
		return
	if man.errand.is_empty() and has(_brk(n)) or int(job.t) - int(job.first.get(n, 0)) > int(num("lights", "hold_after", 60.0) * 60.0) and n < 3:
		man.errand = {}
		_stopped(n)
		return
	var at_it: bool = man.errand_t > 0 and has(_brk(n))
	if at_it and job.mark == null:
		job.mark = Things.Due.put(room, _box(room, n))
		job.mark.waiting = false
	if job.mark != null and not job.mark.waiting:
		job.mark.finger = float(man.errand_t) / maxf(float(man.errand.get("ticks", 120)), 1.0) if at_it else 0.0
	if not job.spoke.has(n) and has(_brk(n)) and absf(man.position.x - float(BOXES[n - 1])) < 120.0 and room.on_screen(man, 0):
		job.spoke[n] = true
		bubbles(room, "a4_switch_%d" % n, {"desk": man})

func _stopped(n: int) -> void:
	if not job.get("on", false) or job.stopped.get(n, false):
		return
	job.stopped[n] = true
	if job.mark != null and is_instance_valid(job.mark) and not job.mark.waiting:
		job.mark.queue_free()
		job.mark = null

func errand_switch(room: Node, e: Enemy, event: String, i: int) -> void:
	room.errand_done.erase("switch:%d" % i)          # a breaker is never switched off for good
	var n := int(str(e.wave_id).trim_prefix("l"))
	if event != "done" or not job.get("on", false) or not has(_brk(n)) or job.held:
		return
	flag(_brk(n), false)
	_mark(room, 0)
	sound(["breaker_off", "ui_cancel"], 2.0)
	(job.rows[n - 1] as Things.Lamps).out()
	room.vis.refresh_state(0.2)
	_count_lights()
	bubbles(room, "a4_off_%d" % n)

func _tess_throws(room: Node, n: int) -> void:
	job.tess = "throws"
	var t := bat(room, false)
	if not await walk(room, t, Vector2(BOXES[n - 1] + 15.0, 234.0), 140.0):
		return
	if int(job.due) == n:
		face(t, -1)
		if not job.has("said"):
			job["said"] = true
			bubbles(room, "a4_tess_throws")
		pose(t, "kneel_fix")
		if not await wait(room, 0.4):
			return
		if int(job.due) == n:
			_throw(room, n)
		pose(t, "")
	job.tess = ""
	bat(room)

## A minute after the third came on: she puts her back against the box, and nobody gets past her any more.
func _tess_holds(room: Node) -> void:
	job.tess = "holds"
	var t := bat(room, false)
	if not await walk(room, t, Vector2(BOXES[2] + 4.0, 231.0), 160.0):
		return
	job.held = true
	if not has(_brk(3)):
		_throw(room, 3)
	if is_instance_valid(job.man.get(3)):
		job.man[3].errand = {}
	_stopped(3)
	t.equip_weapon("bat")
	face(t, 1 if room.player.position.x > t.position.x else -1)
	pose(t, "lean")
	await bubbles(room, "a4_tess_holds")

## All three are lit and the men are down: dusk sinks into night until only the bulbs are left. The rest is a4_antenna, in the
## same place, loaded again with the picture of the open fair.
func _night_falls(room: Node) -> void:
	flag("a4_lights_done")
	open(room)
	job["on"] = false
	_mark(room, 0)
	world.hud.set_timer("")
	save()
	bat(room, false)
	Audio.stop_music(1.4)
	if not await wait(room, 0.7):
		return
	room.vis.set_darkness(0.10, 1.4)
	if not await wait(room, 1.7):
		return
	unlock(room)
	var r := await go("bw_midway", "x:700", 0.45)
	if r != null and not r.fired_events.has("a4_antenna"):
		r.fired_events["a4_antenna"] = true
		await a4_antenna(r)

## He gets up at the last lit breaker.
func retry_bw_midway() -> String:
	if GameState.stage != "a4_fair" or not has("a4_crew_done") or has("a4_lights_done"):
		return ""
	var at: float = BOXES[0]
	for n in [1, 2, 3]:
		if has(_brk(n)):
			at = BOXES[n - 1]
	return "x:%d" % int(at)

# ================================================================ 3. the fair opens, and ninety feet up
## Follows the lights without a cut. After the game was closed in between it starts by itself, with the night.
func a4_antenna(room: Node) -> void:
	open(room, 680.0, 1.0)
	if not SceneFlow.is_black():
		if not await wait(room, 0.45):
			return
		await dark(true, 0.25)
		if not valid(room):
			return
	GameState.set_stage("a4_date")       # written down with the first word: closed before that, the fair opens once more
	_people_now(room)
	var nico: Player = room.player
	nico.position = UNDER_THE_WHEEL[0]
	nico.facing = -1
	var tess := person(room, "tess", UNDER_THE_WHEEL[1], {"facing": -1})
	Things.Rod.put(tess)
	if not await _the_fair_opens(room):
		return
	# she turns round with ten feet of antenna; he has done this all his life
	face(tess, 1)
	sound(["whiff"], -6.0)
	pose(nico, "pickup")
	if not await wait(room, 0.55):
		return
	pose(nico, "")
	if not await wait(room, 0.25):
		return
	room.act("tess", "point_up")
	room.act("nico", "look_up")
	save()
	if not await say(room, "a4_antenna"):
		return
	room.act_end()
	stamps("LIT")
	_tess_leaves(room, tess)
	face(nico, -1)
	if not await wait(room, 2.6):
		return
	pose(nico, "shy")                    # he brushes at his jacket once; it does not help
	if not await wait(room, 1.1):
		return
	pose(nico, "")
	close(room)
	world.hud.refresh_objective()
	save()
	toast("a4_date_first")
	_alone(room)

## The moment itself. In: a dark street, the bulbs, the surf. Then one thump, everything is on, the wheel starts to turn and the
## music with it, and everybody stops and looks up.
func _the_fair_opens(room: Node) -> bool:
	Audio.stop_music(0.05)
	var rows: Array = []
	for s in STRETCH + [[0.0, 480.0]]:
		var l: Things.Lamps = Things.Lamps.put(room, s[0], s[1], true, true)
		l.stay = false
		l.open = true
		rows.append(l)
	room.vis.set_darkness(0.10, 0.01)
	var wheels: Array = room.vis.life.spins if room.vis.life else []
	var speeds: Array = wheels.map(func(S): return S.want)
	for S in wheels:
		S.speed = 0.0
		S.want = 0.0
	var folk: Array = []
	for i in STROLLERS.size():
		var n: NPC = room.spawn_npc("passerby", str(RoomLife.PASSERS[(i * 3) % RoomLife.PASSERS.size()]), Vector2(STROLLERS[i][0], STROLLERS[i][1]),
			{"mode": "stand", "talk": false, "facing": STROLLERS[i][2]})
		folk.append(n)
	var men: Array = []
	for i in 3:                          # the Front Desk on its way out, in a line
		men.append(room.spawn_npc("leaving", ["desk_brawler", "desk_flanker", "desk_blocker"][i], Vector2(800 + 27 * i, 266 + 3 * (i % 2)),
			{"mode": "stand", "talk": false, "facing": 1}))
	await dark(false, 0.5)
	if not await wait(room, 0.8):
		return false
	sound(["breaker", "metal_clang"])
	sound(["ball_thud", "slam"], -3.0)
	room.shake(8)
	room.vis.set_darkness(1.0, 1.1)
	for l in rows:
		l.run(l.x1, 0.45)
	for i in wheels.size():
		wheels[i].want = speeds[i]
		wheels[i].acc = absf(float(speeds[i])) / 3.0
	Audio.play_music("fair", 0.15)
	if not await wait(room, 0.5):
		return false
	sound(["crowd_cheer"], -9.0)
	for n in folk + men:
		face(n, -1)
	room.act("nico", "look_up")
	room.act("tess", "look_up")
	if not await wait(room, 2.0):
		return false
	room.act_end()
	for i in folk.size():
		_stroll(room, folk[i], int(STROLLERS[i][2]), 34.0 + 3.0 * (i % 3))
	for n in men:
		_stroll(room, n, 1, 62.0)
	return true

## Somebody goes his way during a scene and becomes an ordinary passer-by when it is over.
func _stroll(room: Node, n: NPC, dir: int, speed: float) -> void:
	face(n, dir)
	while await beat(room) and is_instance_valid(n) and room.cutscene:
		n.scripted_anim = "walk"
		n.position.x += dir * speed / 60.0
		if not room.on_screen(n, 60) or n.position.x < 16.0 or n.position.x > room.width - 16.0:
			room.remove_npc(n)
			return
	if valid(room) and is_instance_valid(n):
		n.scripted_anim = ""
		n.pass_dir = dir
		n.walk_speed = speed
		n.mode = "pass"

## West, with the rod on her shoulder. At the high striker Little Ed ducks as well.
func _tess_leaves(room: Node, tess: NPC) -> void:
	climb_until = Time.get_ticks_msec() + 90000
	walk(room, tess, Vector2(60, 262), 78.0)
	var ed: NPC = room.find_npc("strand_ed")
	if ed and await until(room, func(): return not is_instance_valid(tess) or tess.position.x < ed.position.x + 46.0, 12.0) and is_instance_valid(ed):
		pose(ed, "cower")
		if not await wait(room, 0.7):
			return
		pose(ed, "")
	if await until(room, func(): return not is_instance_valid(tess) or tess.position.x < 64.0, 12.0) and is_instance_valid(tess):
		room.remove_npc(tess)

## Whoever goes after her to the wheel in the next minute sees her climb.
func _wheel(room: Node) -> void:
	if GameState.stage != "a4_date" or has("a4_arch_done") or Time.get_ticks_msec() > climb_until:
		return
	var t := person(room, "tess", Vector2(1500, room.walk_top + 1.0), {"facing": -1})
	Things.Rod.put(t, true)
	t.set_meta("scripted_freeze", true)
	t.frozen = true
	t.z = 34.0
	while await beat(room) and t.z < 230.0:
		t.z += 0.3
		t.scripted_anim = "walk"
	if valid(room):
		room.remove_npc(t)

# ================================================================ 4. ten o'clock: the call, the stalls (stage a4_date)
## He walks the whole fair alone. Every keeper starts his cry, sees that there is one of him, and answers.
func _alone(room: Node) -> void:
	person(room, "pepper", Vector2(815, room.walk_top + 1.0), {"facing": 1})
	var otto: NPC = room.find_npc("otto")
	var clip: Things.Clip = Things.Clip.put(otto) if otto else null
	if clip:
		clip.late = true
	var nico: Player = room.player
	if not has("a4_call_heard"):
		nico.set_calm({"speed": Content.tune("act4", "stroll", 45.0), "pose": "stroll"})
		_tape(room, nico.position)
	var said := {}
	while await beat(room) and said.size() < KEEPERS.size() and not has("a4_arch_done"):
		if room.cutscene or Story.busy:
			continue
		for k in KEEPERS:
			var who: NPC = room.find_npc(k[1])
			if who and not said.has(k[0]) and absf(nico.position.x - float(k[2])) < 90.0:
				said[k[0]] = true
				face(who, 1 if nico.position.x > who.position.x else -1)
				bubbles(room, k[0])
				if who == otto and clip:
					_points(room, otto, clip)

## Otto has not sold a ticket in his life. He points at the gate with his clipboard.
func _points(room: Node, otto: NPC, clip: Things.Clip) -> void:
	otto.mode = "hired"                  # looks where he points, not at Nico
	face(otto, 1)
	clip.want = 1.0
	if await wait(room, 2.6):
		clip.want = 0.0
		otto.mode = "idle"

## Rook's one call, from the loudspeakers. It starts with Nico's first step and it is a tape: it goes on wherever on the pier he
## goes, stands still while a scene speaks, and begins again only if he left the pier before its end.
func _tape(room: Node, from: Vector2) -> void:
	if not await until(room, func(): return not room.cutscene and room.player.position.distance_to(from) > 1.5) or tape:
		return
	tape = true
	for row in Content.captions.get("a4_rook_call", []):
		var left := int(float(row[2]) * 60.0)
		var shown := false
		while left > 0:
			await get_tree().physics_frame
			if not _on_air():
				_tape_off(false)
				return
			if has("a4_arch_done"):      # she is there: he has better things to listen to
				_tape_off(true)
				return
			var r = Story.world.room
			if get_tree().paused or not is_instance_valid(r) or r.cutscene or Story.busy or Story.world.dialogue_active():
				shown = false
				continue
			if not shown:
				shown = true
				Audio.duck_music(true)
				Story.world.hud.caption(Content.character_name(str(row[0])), Story.format_text(str(row[1])), left / 60.0)
			if str(row[1]) == "...Hands up.":
				_head_up(r.player)
			left -= 1
	_tape_off(true)

func _tape_off(heard: bool) -> void:
	tape = false
	Audio.duck_music(false)
	if heard:
		flag("a4_call_heard")
	if Story.world != null and is_instance_valid(Story.world):
		Story.world.hud.caption("", "", 0.0)
		var r = Story.world.room
		if is_instance_valid(r) and str(r.player.calm.get("pose", "")) in ["stroll", "look_up"]:
			r.player.set_calm({})        # and now he may run

func _on_air() -> bool:
	return Story.world != null and is_instance_valid(Story.world) and GameState.stage == "a4_date" \
		and str(Content.room(GameState.room).get("district", "")) == "boardwalk"

## If he stands still on "Hands up." he lifts his head.
func _head_up(p: Player) -> void:
	if not p.calm.is_empty():
		p.calm["pose"] = "look_up" if p.move_input == Vector2.ZERO else "stroll"
