extends LineStop
## THE MAIL: a wet sack at the east end, the brass tube at the west end. He walks over it and has it on his shoulder; PUNCH, KICK and
## ACTION throw it ahead, and it floors whom it meets. A runner carries a sack that lies about back to where it came from: "Return to
## sender." Who is hit drops it. There is always somebody new. After 75 seconds two colleagues come and carry it the last bit themselves.
##
## The sack has one place at a time (`where`): ground, nico, air, runner, done. In his hands and in the air it is the weapon "mail_sack"
## of the engine, but what one sees is always the same picture, which follows it.

const TUBE := 40.0
const REACH := 26.0                  # so near the tube takes it

var sack: AfterThing = null
var where := "ground"
var runner: Enemy = null
var _lies := 0
var _rest := 0                       # ticks before he can take it up again (he has just thrown it)
var _pace := 0.0                     # what the runner's own speed is
var _next := 0
var _came := 0
var _fly: Projectile = null
var _secs := 0
var _on := false
var _team: Array = []
var _runner_id := "insp_flanker"
var _ring: CombatMarks.Zone

func setup() -> void:
	sack = LineProps.thing(room, "mail_sack", at(540, 281), {"size": Vector2(22, 18), "color": Color("9a8a68")})
	_ring = CombatMarks.Zone.new()
	_ring.position = at(TUBE, room.walk_top + 14.0)
	_ring.look(CombatMarks.USE_COL, 30.0, 12.0, 0.7)
	_ring.z_index = -5
	room.add_child(_ring)
	EdgeMark.put(room, _marks).set_meta("stop", true)
	_team = ids(4).filter(func(i): return not i.ends_with("_flanker"))
	_runner_id = "%s_flanker" % str(ids(1)[0]).get_slice("_", 0)
	for i in 2:
		_somebody(i)

func _marks() -> Array:
	if where == "nico":
		return [[_ring.position.x, short("sx_mail_tube")]]
	return [[sack.position.x, short("sx_mail_sack")]] if is_instance_valid(sack) and where != "done" else []

## The first two are there already: a runner who has an eye on the sack, and one in his way.
func _somebody(i: int) -> void:
	_came += 1
	var id: String = _runner_id if i % 2 == 0 else _team[(i / 2) % _team.size()]
	if i < 2:
		put(id, at(400 - 150 * i, 300 - 40 * i))
	else:
		send(id, 1 if i % 4 == 0 else -1)

func play() -> Dictionary:
	_on = true
	var ok := await until(func(): return where == "done", int(n("secs", 75.0) * 60.0))
	_on = false
	if not alive():
		return {}
	for e in standing():
		e.lose_heart()
	var res := {"coins": 2}
	if not ok:
		res.coins = 1
		if not await _for_us():
			return {}
	res["secs"] = _secs / 60
	if line.letter_in("mail"):
		res["letter"] = true
		LineProps.letter(room, nico.position)
	return res if await wait(70) else {}

func tick() -> void:
	if not is_instance_valid(sack) or where == "done":
		return
	if _on:
		_secs += 1
		_next += 1
		if standing().size() < 3 and _next >= 120:
			_next = 0
			_somebody(_came)
	_rest = maxi(0, _rest - 1)
	match where:
		"ground": _ground()
		"nico": _nico()
		"air": _air()
		"runner": _runner()
	if _on and where != "done" and sack.position.x - ox <= TUBE + REACH and where != "runner":
		_in()

func _ground() -> void:
	_lies += 1
	sack.lift = 0.0
	var d := nico.position - sack.position
	if _on and _rest == 0 and absf(d.x) < 20.0 and absf(d.y) < 13.0 and nico.state in ["idle", "walk", "run"] and nico.carried_actor == null and not nico.dead:
		if nico.held != "":
			nico.drop_weapon()
		nico.equip_weapon("mail_sack", 1)
		nico.weapon_spr.self_modulate.a = 0.0
		where = "nico"
		Audio.sfx("pickup", -3.0)
		return
	if not _on or _lies < 30:
		return
	if not is_instance_valid(runner) or runner.dead or runner.counted:
		runner = null
		var best := INF
		for e in standing():
			if str(e.enemy_id) == _runner_id and not e.entering and e.position.distance_to(sack.position) < best:
				best = e.position.distance_to(sack.position)
				runner = e
		if runner != null:
			_pace = runner.ai_speed
	if runner == null or not runner.can_act():
		return
	if runner.position.distance_to(sack.position) > 24.0:
		runner.seek_spot = sack.position
	elif _lies >= 90:
		where = "runner"
		runner.ai_speed = 70.0
		runner.scripted_anim = "carry_walk"
		Audio.sfx("cloth", -4.0)

func _nico() -> void:
	sack.position = nico.position + Vector2(0, 1)
	sack.lift = nico.z + nico.height + 1.0
	sack.flip = nico.facing < 0
	if nico.held == "mail_sack":
		return
	nico.weapon_spr.self_modulate.a = 1.0
	_fly = null
	for p in room.projectiles:
		if p.weapon_id == "mail_sack" and not p.done:
			_fly = p
	if _fly != null:
		_fly.vx = signf(_fly.vx) * 172.0        # 90 units ahead
		_fly.spr.visible = false
		where = "air"
	else:
		_drop(sack.position)

func _air() -> void:
	if is_instance_valid(_fly) and not _fly.done:
		sack.position = _fly.position
		sack.lift = _fly.z
		return
	_drop(sack.position)

func _runner() -> void:
	var gone: bool = not is_instance_valid(runner) or runner.dead or not runner.can_act() or runner.leaving != 0
	if gone:
		_let_go()
		_drop(sack.position)
		return
	sack.position = runner.position + Vector2(0, 1)
	sack.lift = runner.height + 1.0
	runner.seek_spot = at(590, 300)
	if s_of(runner) > 565.0:
		room.call_out(runner, str(LineProps.words(self, "back")), 1.6)
		_let_go()
		_drop(sack.position)

func _let_go() -> void:
	if is_instance_valid(runner):
		runner.ai_speed = _pace
		runner.scripted_anim = ""
		runner.seek_spot = Vector2.INF
	runner = null

func _drop(p: Vector2) -> void:
	_drop_pickups()
	sack.position = room.clamp_ground(p)
	sack.lift = 0.0
	where = "ground"
	_lies = 0
	_rest = 18
	Audio.sfx("land", -5.0, 0.04, 0.8)

## Up it goes: the tube takes everything that says CITY MAIL.
func _in() -> void:
	if nico.held == "mail_sack":
		nico.held = ""
		nico.weapon_spr.visible = false
		nico.weapon_spr.self_modulate.a = 1.0
		nico.set_state("idle")
	where = "done"
	_let_go()
	for p in room.projectiles.duplicate():
		if p.weapon_id == "mail_sack":
			p.finish()
	_drop_pickups()
	_up.call_deferred()

func _drop_pickups() -> void:
	for k in room.pickups.duplicate():
		if k.kind == "weapon" and k.weapon_id == "mail_sack":
			room.remove_pickup(k)

func _up() -> void:
	var tube := at(TUBE, room.walk_top - 2.0)
	Audio.sfx("clack")
	if not await sack.move_to(tube.x, 260.0, tube.y):
		return
	Audio.sfx("tube_whoosh", 0.0, 0.0, 1.2)
	room.shake(2)
	await until(func():
		sack.lift += 7.0
		sack.modulate.a = clampf(1.6 - sack.lift / 90.0, 0.0, 1.0)
		return sack.lift > 150.0, 60)
	if is_instance_valid(sack):
		sack.gone()

## Seventy-five seconds are over. Two of them cannot watch it any longer.
func _for_us() -> bool:
	if nico.held == "mail_sack":
		nico.held = ""
		nico.weapon_spr.visible = false
		nico.weapon_spr.self_modulate.a = 1.0
		nico.set_state("idle")
	if where != "ground":
		_let_go()
		_drop(sack.position)
	where = "theirs"
	var two: Array = []
	for i in 2:
		var b: NPC = room.spawn_npc("mail_%d" % i, "insp_brawler" if i == 0 else "insp_blocker", at(-30.0 - 34.0 * i, sack.position.y - 2.0 + 8.0 * i), {"talk": false, "facing": 1})
		two.append(b)
		_walk(b, sack.position + Vector2(-20.0 - 30.0 * i, 2.0 + 6.0 * i), 150.0)
	if not await until(func(): return absf(two[0].position.x - sack.position.x) < 26.0, 420) and not alive():
		return false
	line.pose(two[0], "cap_off")
	room.call_out(two[0], str(LineProps.words(self, "theirs")), 1.9)
	if not await wait(110):
		return false
	room.call_out(two[1], str(LineProps.words(self, "got")), 2.0)
	line.pose(two[0], "")
	for i in 2:
		two[i].facing = -1
		_walk(two[i], at(TUBE + 8.0 + 26.0 * i, room.walk_top + 8.0 + 8.0 * i), 130.0, "carry_walk" if i == 0 else "walk")
	if not await until(func():
			sack.position = two[0].position + Vector2(0, 1)
			sack.lift = two[0].height + 1.0
			return two[0].position.x <= at(TUBE + 10.0).x, 420) and not alive():
		return false
	where = "done"
	_up()
	line.pose(two[0], "salute")
	line.pose(two[1], "salute")
	return await wait(60)

func _walk(who: NPC, to: Vector2, speed: float, anim: String = "run") -> void:
	line.walk(room, who, to, speed, anim)

func clear() -> void:
	if is_instance_valid(_ring):
		_ring.queue_free()
	if nico.held == "mail_sack":
		nico.held = ""
		nico.weapon_spr.visible = false
		if nico.state == "carry":
			nico.set_state("idle")
	nico.weapon_spr.self_modulate.a = 1.0
	for p in room.projectiles.duplicate():
		if p.weapon_id == "mail_sack":
			p.finish()
	_drop_pickups()
	for i in 2:
		line.gone(room, "mail_%d" % i)
	LineProps.sweep(room)
