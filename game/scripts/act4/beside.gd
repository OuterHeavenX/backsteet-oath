extends RefCounted
## Somebody who walks beside Nico from room to room: as fast as he does, always on the same side of him. When he turns round
## she turns too and is ahead instead of behind; when he stops she stops and looks at him. She needs an NPC in the mode
## "beside", which npc.gd leaves alone: date.gd calls tick() as long as nobody else has a use for her, and rest() otherwise.

const GAP := 23.0             # beside him ...
const DEPTH := -7.0           # ... and half a step nearer the houses
const STROLL := 82.0          # units a second; anything faster she walks properly
const FASTEST := 170.0

var room: Node
var who: NPC
var side := 1                 # she is east (1) or west (-1) of him
var wait_at := Vector2.INF    # she stays here instead, until he comes back
var gap := GAP
var pose := "stroll"
var _going := false
var _stuck := 0
var _still := 0

func _init(r: Node, n: NPC, s: int) -> void:
	room = r
	who = n
	side = s

func tick() -> void:
	var p: Player = room.player
	var goal := wait_at if wait_at != Vector2.INF else _place(p)
	var way := goal - who.position
	var far := way.length()
	if far > 330.0 and wait_at == Vector2.INF and not room.on_screen(who, -30.0):
		# too far behind to be seen: she comes in from the edge of the picture
		who.position = room.clamp_ground(Vector2(room.cam_left() - 16.0 if who.position.x < p.position.x else room.cam_right() + 16.0, goal.y))
	var want := Vector2.ZERO
	if far > (2.0 if _going else 7.0):
		_going = true
		var speed := minf(clampf(p.vel.length() + far * 2.0, 26.0, FASTEST), far * 30.0)
		want = way / far * speed
	else:
		_going = false
	who.vel = who.vel.move_toward(want, 620.0 / 60.0)
	_free_her(way, far)
	var v := who.vel.length()
	_still = _still + 1 if v < 6.0 else 0
	if absf(who.vel.x) > 12.0:
		who.facing = 1 if who.vel.x > 0.0 else -1
	elif _still > 14 and absf(p.position.x - who.position.x) > 4.0:
		who.facing = 1 if p.position.x > who.position.x else -1
	who.scripted_anim = pose if v >= 6.0 and v < STROLL and who.has_pose(pose) else ""

## Somebody else has her now, or a scene begins: she stands.
func rest() -> void:
	if _going or who.vel != Vector2.ZERO:
		_going = false
		if is_instance_valid(who):
			who.vel = Vector2.ZERO
			if who.scripted_anim == pose:
				who.scripted_anim = ""

## The place beside him. At the edge of the room or where something stands she changes sides.
func _place(p: Player) -> Vector2:
	var x: float = p.position.x + side * gap
	if x < room.edge_west() + 14.0 or x > room.edge_east() - 14.0:
		side = -side
	for s in [side, -side]:
		for d in [DEPTH, -DEPTH, 0.0]:
			var at := Vector2(p.position.x + s * gap, clampf(p.position.y + d, room.walk_top + 2.0, room.walk_bot - 2.0))
			if not room.point_blocked(at, 7.0):
				return at
	return p.position

## A crate or a lamp post in her way does not hold her for long: after half a second she squeezes past.
func _free_her(way: Vector2, far: float) -> void:
	var moved := who.position.distance_to(who.last_pos)
	_stuck = _stuck + 1 if far > 12.0 and moved < 0.25 else maxi(_stuck - 2, 0)
	if _stuck > 30:
		who.position += way.normalized() * 1.3
