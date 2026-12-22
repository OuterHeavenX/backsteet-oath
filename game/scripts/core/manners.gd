class_name Manners
extends RefCounted
## Two gangs fight by rules of their own (enemies.json, "gangs").
##
## "queue": true (the Front Desk) - they stand in line. The first man attacks, the others wait 26 u apart behind him in
## his lane, and the next one steps up when he drops. A line is a bowling alley: a blow that travels ("bowls" in
## attacks.json: a jump kick, a running punch, a Shoulder Charge, anything thrown) and knocks a man down takes everybody
## close behind along, one after the other. Meanwhile the second man pokes past the first now and then (attack e_poke).
## Against a strong save there are two lines, one on each side of Nico; on Relaxed one line and no poking.
## Valets (flankers) and waiters (throwers) do not queue.
##
## "announce": true (the Strands) - they call every move before it comes and take a bow when it lands. That part lives
## in Enemy; the words for both come from the gang's "calls", "says" and "next".

var room: Node = null
var lines: Array = [[], []]   # the queues, first man first; the second one is used only against a strong save
var falling: Array = []       # dominoes: [ticks left, who, direction, attacker]
var heads: Array = [null, null]
var poke_cd: Array = [0, 0]
var turn_cd := 0
var chat_cd := 0

func _init(r: Node) -> void:
	room = r
	poke_cd = [_poke_every(), _poke_every()]

func gap() -> float:
	return Content.tune("act4", "queue_gap", 26.0)

func reach() -> float:
	return Content.tune("act4", "queue_topple", 34.0)

func _poke_every() -> int:
	return int(Content.tune("act4", "poke_every", 150.0))

## How many lines there may be.
func count() -> int:
	return 1 if Settings.difficulty == "relaxed" else clampi(int(GameState.band_value("queue_heads", 1.0)), 1, 2)

func tick() -> void:
	if chat_cd > 0:
		chat_cd -= 1
	_fall()
	var before := [lines[0].size(), lines[1].size()]
	for i in 2:
		lines[i] = lines[i].filter(func(e): return _waits(e))
	for a in room.actors:
		if a is Enemy and a.queues and line_of(a) < 0 and _waits(a):
			lines[1 if count() > 1 and lines[1].size() < lines[0].size() else 0].append(a)
			before[line_of(a)] += 1
	if lines[0].is_empty() and lines[1].is_empty():
		heads = [null, null]
		return
	_share_out()
	turn_cd -= 1
	if turn_cd <= 0:
		turn_cd = 24
		for i in 2:
			_about_turn(i)
	for i in 2:
		_next_please(i, before[i])
		_poke(i)

## In which line somebody stands (-1: in none), and at which place there: 0 = attacks, -1 = does not queue.
func line_of(e: Enemy) -> int:
	return 0 if lines[0].has(e) else (1 if lines[1].has(e) else -1)

func place(e: Enemy) -> int:
	var i := line_of(e)
	return -1 if i < 0 else lines[i].find(e)

## Where the man at this place stands: behind the first one, seen from the player.
func spot(e: Enemy) -> Vector2:
	var k := place(e)
	if k <= 0:
		return e.position
	var head: Enemy = lines[line_of(e)][0]
	var x: float = head.position.x + float(head.side) * gap() * k
	return Vector2(clampf(x, room.edge_west() + 10.0, room.edge_east() - 10.0), head.position.y)

## On which side of the player the first man of a line belongs: with two lines, one on each side.
func side_for(e: Enemy) -> int:
	if line_of(e) == 1 and not lines[0].is_empty() and lines[0][0] != e:
		return -int(lines[0][0].side)
	return e.side

func _waits(e) -> bool:
	return is_instance_valid(e) and room.actors.has(e) and e.queues and not e.dead and e.team == Actor.TEAM_ENEMY and not e.entering \
		and not e.hold and e.errand.is_empty() and e.protect == null and not e.state in ["knockdown", "getup", "dizzy", "carried", "thrown", "dead"]

## Nobody waits behind three men while the other line has nobody: the last one changes over.
func _share_out() -> void:
	if count() < 2:
		if not lines[1].is_empty():
			lines[0].append_array(lines[1])
			lines[1] = []
		return
	var long := 0 if lines[0].size() >= lines[1].size() else 1
	if lines[long].size() - lines[1 - long].size() >= 2:
		lines[1 - long].append(lines[long].pop_back())

## Somebody dropped out in front: the next one steps up at once.
func _next_please(i: int, before: int) -> void:
	if lines[i].is_empty():
		heads[i] = null
		return
	var head: Enemy = lines[i][0]
	if head == heads[i]:
		return
	if heads[i] != null and before > lines[i].size() - 1:
		head.decide_cd = 0
		head.keen = 40
		say(head, "next", 0.8)
	heads[i] = head

## The second man is not idle: past the first one's shoulder, with a clear tell and not very hard.
func _poke(i: int) -> void:
	if poke_cd[i] > 0:
		poke_cd[i] -= 1
	if lines[i].size() < 2 or poke_cd[i] > 0 or Settings.difficulty == "relaxed" or room.cutscene:
		return
	var e: Enemy = lines[i][1]
	if e.target == null or not e.can_act() or not e.state in ["idle", "walk"]:
		return
	var d: Dictionary = Content.attack("e_poke")
	var dx := absf(e.target.position.x - e.position.x)
	if dx > float(d.x[1]) - 4.0 or absf(e.target.position.y - e.position.y) > float(d.depth) - 1.0:
		return
	poke_cd[i] = _poke_every()
	e._face_target()
	e.scripted_anim = ""
	e._launch_attack("e_poke")

## The player got behind the line (or it grew on his other side): the nearest man is the first now.
func _about_turn(i: int) -> void:
	var line: Array = lines[i]
	if line.size() < 2 or line[0].token or line[0].target == null:
		return
	var tx: float = line[0].target.position.x
	var near: Enemy = line[0]
	for e in line:
		if absf(e.position.x - tx) < absf(near.position.x - tx):
			near = e
	if absf(line[0].position.x - tx) - absf(near.position.x - tx) > 30.0:
		line.sort_custom(func(a, b): return absf(a.position.x - tx) < absf(b.position.x - tx))
		heads[i] = line[0]
		line[0].decide_cd = 0

## A blow that travels knocked somebody in the queue off his feet: whoever stands close behind him goes down too, a
## moment later.
func struck(e: Enemy, dir: int, attacker: Actor) -> void:
	if dir == 0:
		return
	for o in room.actors:
		if not (o is Enemy) or o == e or not o.queues or o.dead or not o.is_hittable() or o.state == "knockdown":
			continue
		var dx: float = o.position.x - e.position.x
		if dx * dir <= 0.0 or absf(dx) > reach() or absf(o.position.y - e.position.y) > 16.0:
			continue
		if falling.any(func(f): return f[1] == o):
			continue
		falling.append([5, o, dir, attacker])

func _fall() -> void:
	if falling.is_empty():
		return
	for f in falling.duplicate():
		f[0] = int(f[0]) - 1
		if int(f[0]) > 0:
			continue
		falling.erase(f)
		var o = f[1]
		if not is_instance_valid(o) or o.dead or not o.is_hittable():
			continue
		var by: Actor = f[3] if is_instance_valid(f[3]) else room.hazard_actor
		var power := {"power": Content.tune("act4", "queue_power", 12.0)}
		var raw: float = by.calc_raw(power) if by is Player else float(power.power)
		o.receive_hit(by, {"power": 0.0, "kb": 120, "launch": 100, "knockdown": true, "guard_break": true, "bowls": true, "hitstun": 26,
			"hitstop": 1, "sfx": "fall", "fx": "dust"}, raw, int(f[2]))

## A line out of the gang's own list, now and then (never more than one bubble every two seconds or so).
func say(e: Enemy, key: String, chance: float = 0.3) -> void:
	if chat_cd > 0 or randf() > chance:
		return
	var g: Dictionary = Content.enemies.get("gangs", {}).get(e.gang, {})
	var from = g.get(key, [])
	if typeof(from) == TYPE_DICTIONARY:
		from = from.get(e.arche_id, [])
	if typeof(from) != TYPE_ARRAY or from.is_empty():
		return
	chat_cd = 130
	room.call_out(e, str(from[randi() % from.size()]))
