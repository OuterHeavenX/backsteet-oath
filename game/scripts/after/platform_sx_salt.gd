extends LinePlatform
## SALT STREET (docs/after_hours/3_line.md 4.3): a cathedral that has grown. The rule of the room: somebody heavy hits the floor, and
## something falls from the ceiling. Every fall of a porter, of Mr. Boggs or of somebody who was thrown loosens an icicle just above it, and
## so does every fourth fall of anybody. The ring shows where; it falls on friend and foe.
## The four passengers of salt stand on the floor, and nothing knocks them over.

const PASSENGERS := ["salt_lady", "salt_boy", "salt_gentleman", "salt_nurse"]

var _falls := 0
var _rest := 0
var _was: Dictionary = {}            # who -> the state he was in at the last look
var crowd: LineManners.Crowd = null

## Where they stand: whoever rolls something along the floor asks for it.
static func passengers(r: Node) -> Array:
	return r.props.filter(func(p): return is_instance_valid(p) and p.type in PASSENGERS)

func rule_on() -> void:
	_was = {}
	_rest = 0

func rule_tick() -> void:
	_rest -= 1
	for a in room.actors:
		if not is_instance_valid(a) or not a is Enemy or a.ally:
			continue
		var id: int = a.get_instance_id()
		var before := str(_was.get(id, ""))
		var now: String = "lies" if a.lying and a.state in ["knockdown", "dead"] else "thrown" if a.state == "thrown" or before == "thrown" and a.state == "knockdown" else a.state
		if now == "lies" and before != "lies":
			_falls += 1
			if a.is_boss or a.arche_id == "heavy" or before == "thrown" or _falls % 4 == 0:
				_loosen(a.position)
		_was[id] = now

func _loosen(at_: Vector2) -> void:
	if _rest > 0:
		return
	_rest = int(line.num("icicle", "rest", 120.0))
	Audio.sfx("salt_step", 2.0, 0.0)
	var h := LaneHazard.ring(room, room.clamp_ground(at_), Vector2(34, 14), {"warn": line.num("icicle", "warn", 72.0), "act": "hit", "active": 3,
			"share": line.num("icicle", "share", 0.08), "jump": 0.0, "sfx": "icicle"})
	var i := Icicle.new()
	i.mark = h
	i.position = h.position
	room.add_thing(i)

func work(e: Enemy, i: int) -> void:
	var by: Array = passengers(room)
	if e.arche_id == "brawler" and i < by.size():             # every passenger is dusted once a day
		e.position = room.clamp_ground(by[i].position + Vector2(-21.0, 3.0))
		e.facing = 1
		e.scripted_anim = "wipe"
	else:
		e.facing = 1
		e.scripted_anim = {"blocker": "stand", "heavy": "stand", "weapon": "look_up", "thrower": "sit_wall", "flanker": "watch"}.get(e.arche_id, "stand")

func rule_off() -> void:
	_was = {}

## Nobody fights: they dust the passengers, one sweeps, one sleeps.
func quiet() -> bool:
	crowd = LineManners.Crowd.put(room, [
		{"sprite": "insp_blocker", "at": Vector2(1152, 262), "face": 1, "pose": "guard", "greet": "salute", "hear": [[0, "Barrier's down, young man."], [0, "It opens in the morning. Down here that takes a while."]]},
		{"sprite": "insp_brawler", "at": Vector2(989, 309), "face": 1, "pose": "wipe", "greet": "cap_off", "hear": [[1, "Seventeen years of tickets. Never once a passenger."]]},
		{"thing": ["sleeper_news", {"size": Vector2(50, 46)}], "at": Vector2(892, 224)},
		{"sprite": "insp_flanker", "at": Vector2(846, 238), "face": 1, "pose": "stand", "greet": "attention", "hear": [[3, "(Not so loud. That one's got the early shift.)"]]},
		{"sprite": "insp_brawler", "at": Vector2(706, 268), "face": 1, "pose": "watch", "hear": [[4, "I make it six fourteen."], [5, "Six fifteen."]]},
		{"sprite": "insp_weapon", "at": Vector2(738, 268), "face": -1, "pose": "watch"},
		{"sprite": "insp_thrower", "at": Vector2(618, 316), "face": 1, "pose": "bow", "greet": "salute", "hear": [[6, "There's more in the back. There's always more."]]},
		{"sprite": "insp_flanker", "at": Vector2(500, 296), "face": -1, "pose": "stand", "greet": "cap_fix", "hear": [[7, "Left side, please. Overtaking."]]},
		{"thing": ["mop", {"size": Vector2(11, 52)}], "at": Vector2(488, 297)}])
	return await super.quiet()

func clear() -> void:
	super.clear()
	if crowd != null and is_instance_valid(crowd):
		crowd.away()
	crowd = null

## It hangs, it comes down with the end of the warning, it lies there in pieces for a while.
class Icicle extends Node2D:
	const HIGH := 230.0
	const FALL := 20
	var mark: LaneHazard
	var left := 72
	var down := 0

	func tick() -> void:
		if down > 0:
			down += 1
			if down > 150:
				Story.world.room.remove_thing(self)
			elif down > 90:
				modulate.a = 1.0 - (down - 90) / 60.0
		elif mark == null or not is_instance_valid(mark) or mark.over_now:
			down = 1
			z_index = -3
		else:
			left = mark.warn - mark.t
			if left <= 0:
				down = 1
				z_index = -3
		queue_redraw()

	func _draw() -> void:
		var up := 0.0
		if down == 0:
			var k := clampf(1.0 - float(left) / FALL, 0.0, 1.0)
			up = HIGH * (1.0 - k * k)
			if k <= 0.0:                 # before it lets go it only sheds a little salt
				for i in 3:
					var q := fposmod(left * 3.0 + i * 41.0, HIGH)
					draw_circle(Vector2(sin(i * 7.0) * 9.0, -HIGH + (HIGH - q)), 0.9, Color(1, 1, 1, 0.75))
				return
		if not SpriteLib.draw_thing(self, "icicle", 0 if down == 0 else 1 if down < 40 else 2, Vector2(0, -up - 21.0 if down == 0 else -14.0)):
			draw_colored_polygon(PackedVector2Array([Vector2(-5, -up - 22), Vector2(5, -up - 22), Vector2(0, -up)]), Color("f6f0ea"))
