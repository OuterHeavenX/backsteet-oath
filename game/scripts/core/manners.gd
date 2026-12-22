class_name Manners
extends RefCounted
## Two gangs fight by rules of their own (enemies.json, "gangs").
##
## "queue": true (the Front Desk) - they stand in line. One man attacks, the others wait 26 u apart behind him in his
## lane, and the next one steps up when he drops. A line is a bowling alley: whoever is knocked over takes everybody
## close behind along, one after the other. Valets (flankers) and waiters (throwers) do not queue.
##
## "announce": true (the Strands) - they call every move before it comes and take a bow when it lands. That part lives
## in Enemy; the words for both come from the gang's "calls", "says" and "next".

var room: Node = null
var line: Array = []          # the queue, first man first
var falling: Array = []       # dominoes: [ticks left, who, direction, attacker]
var turn_cd := 0
var chat_cd := 0
var last_head: Enemy = null

func _init(r: Node) -> void:
	room = r

func gap() -> float:
	return Content.tune("act4", "queue_gap", 26.0)

func reach() -> float:
	return Content.tune("act4", "queue_topple", 34.0)

func tick() -> void:
	if chat_cd > 0:
		chat_cd -= 1
	_fall()
	var before := line.size()
	line = line.filter(func(e): return _waits(e))
	for a in room.actors:
		if a is Enemy and a.queues and not line.has(a) and _waits(a):
			line.append(a)
	if line.is_empty():
		last_head = null
		return
	turn_cd -= 1
	if turn_cd <= 0:
		turn_cd = 24
		_about_turn()
	var head: Enemy = line[0]
	if head != last_head:
		# somebody dropped out in front: the next one steps up at once
		if last_head != null and before > line.size() - 1:
			head.decide_cd = 0
			head.keen = 40
			say(head, "next", 0.8)
		last_head = head

## Place in the line: 0 = attacks, -1 = does not queue.
func place(e: Enemy) -> int:
	return line.find(e)

## Where the man at this place stands: behind the first one, seen from the player.
func spot(e: Enemy) -> Vector2:
	var k := line.find(e)
	if k <= 0:
		return e.position
	var head: Enemy = line[0]
	var x: float = head.position.x + float(head.side) * gap() * k
	return Vector2(clampf(x, room.edge_west() + 10.0, room.edge_east() - 10.0), head.position.y)

func _waits(e) -> bool:
	return is_instance_valid(e) and room.actors.has(e) and e.queues and not e.dead and e.team == Actor.TEAM_ENEMY and not e.entering \
		and not e.hold and e.errand.is_empty() and e.protect == null and not e.state in ["knockdown", "getup", "dizzy", "carried", "thrown", "dead"]

## The player got behind the line (or it grew on his other side): the nearest man is the first now.
func _about_turn() -> void:
	if line.size() < 2 or line[0].token or line[0].target == null:
		return
	var tx: float = line[0].target.position.x
	var near: Enemy = line[0]
	for e in line:
		if absf(e.position.x - tx) < absf(near.position.x - tx):
			near = e
	if absf(line[0].position.x - tx) - absf(near.position.x - tx) > 30.0:
		line.sort_custom(func(a, b): return absf(a.position.x - tx) < absf(b.position.x - tx))
		last_head = line[0]
		last_head.decide_cd = 0

## Somebody who queues was knocked off his feet: whoever stands close behind him goes down too, a moment later.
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
		var raw: float = o.max_hp * Content.tune("act4", "queue_hurt", 0.05) / maxf(0.05, o.defense_factor())
		o.receive_hit(by, {"power": 0.0, "kb": 120, "launch": 100, "knockdown": true, "guard_break": true, "hitstun": 26, "hitstop": 1,
			"sfx": "fall", "fx": "dust"}, raw, int(f[2]))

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
