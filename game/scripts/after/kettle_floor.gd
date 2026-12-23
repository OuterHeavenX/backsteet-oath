class_name KettleFloor
extends Node2D
## The floor of Kettle Street: the cleanest in the world. His footprints stay on it for twenty seconds, whoever falls leaves a stain, a
## bucket leaves a puddle. One node draws them all and lies there as long as the room does; what the staff make of it is the business of
## platform_sx_kettle.gd and boss_crisp.gd. It also sets the hands of the platform clock: down here it is as late as it is.
##
##   var floor := KettleFloor.of(room)
##   floor.stain(at)            somebody fell       floor.puddle(at)     a bucket: counts as two, and whoever walks through it has wet feet
##   floor.count()              0 to 6 or so        floor.nearest(at, func(s): return s.by == null)
##   floor.wipe(s, 1.0 / 60.0)  a sixtieth less of it; true when it is gone
##   floor.clean()

const MOST := 6                  # stains
const PRINTS := 60
const STEP := 22.0
const STAY := 1200               # ticks a print can be seen
const WET := 300                 # ticks his feet are wet

var room: Node
var stains: Array = []           # {at, wet, weight, age, left (1 to 0), by (who is wiping it)}
var prints: Array = []           # [at, foot, tick, wet, facing]
var wet := 0
var trail := 0                   # wet prints since the last stain
var made := 0                    # stains there have ever been
var _last := Vector2.INF
var _foot := 0
var _t := 0
var _hands: Array = []

static func of(r: Node) -> KettleFloor:
	var f: KettleFloor = r.get_node_or_null("KettleFloor")
	if f == null:
		f = KettleFloor.new()
		f.name = "KettleFloor"
		f.room = r
		f.z_index = -6                    # under everybody, and under the marks that warn
		r.add_child(f)
	return f

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	if room.vis != null and room.vis.life != null:
		for id in ["clock_hour", "clock_minute"]:
			_hands.append(room.vis.life.take_still(id))
	_set_clock()

func _set_clock() -> void:
	var now := Time.get_time_dict_from_system()
	for i in _hands.size():
		if is_instance_valid(_hands[i]):
			_hands[i].rotation = TAU * ((fposmod(now.hour, 12) + now.minute / 60.0) / 12.0 if i == 0 else now.minute / 60.0)

func stain(at: Vector2, puddle: bool = false) -> void:
	if stains.size() >= MOST:
		return
	at = Vector2(clampf(at.x, room.edge_west() + 26.0, room.edge_east() - 26.0), clampf(at.y, room.walk_top + 10.0, room.walk_bot - 8.0))
	for s in stains:
		if s.at.distance_to(at) < 20.0:             # not on top of another one: a stain wants a place of its own
			at.x += 24.0 if at.x >= s.at.x else -24.0
	made += 1
	stains.append({"at": at, "wet": puddle, "weight": 2 if puddle else 1, "age": 0, "left": 1.0, "by": null})
	queue_redraw()

func puddle(at: Vector2) -> void:
	stain(at, true)

func count() -> int:
	var n := 0
	for s in stains:
		n += int(s.weight)
	return n

func oldest() -> int:
	var n := 0
	for s in stains:
		n = maxi(n, int(s.age))
	return n

func nearest(to: Vector2, ok: Callable = Callable()) -> Dictionary:
	var best: Dictionary = {}
	for s in stains:
		if (not ok.is_valid() or ok.call(s)) and (best.is_empty() or s.at.distance_to(to) < best.at.distance_to(to)):
			best = s
	return best

func wipe(s: Dictionary, share: float) -> bool:
	s.left -= share
	if s.left <= 0.0:
		stains.erase(s)
		_shine(s.at)
	return s.left <= 0.0

func _shine(at: Vector2) -> void:
	room.spawn_fx("sparkle" if FX.has_v2("sparkle") else "dust", at, 0.0)
	Audio.sfx("gate_squeal", -20.0, 0.05, 2.0)

func clean() -> void:
	stains.clear()
	wet = 0
	trail = 0
	queue_redraw()

func _physics_process(_d: float) -> void:
	_t += 1
	if _t % 600 == 0:
		_set_clock()
	for s in stains:
		s.age += 1
	wet = maxi(0, wet - 1)
	_walk()
	while not prints.is_empty() and _t - int(prints[0][2]) > STAY:
		prints.pop_front()
	if _t % 6 == 0:
		queue_redraw()

func _walk() -> void:
	var p: Player = room.player
	if p == null or p.is_airborne() or p.lying:
		return
	for s in stains:
		if s.wet and absf(s.at.x - p.position.x) < 24.0 and absf(s.at.y - p.position.y) < 9.0:
			wet = WET
	if _last != Vector2.INF and p.position.distance_to(_last) < STEP:
		return
	_last = p.position
	_foot = 1 - _foot
	prints.append([p.position + Vector2(0, -2.0 if _foot == 0 else 2.0), _foot, _t, wet > 0, p.facing])
	if prints.size() > PRINTS:
		prints.pop_front()
	if wet > 0:
		trail += 1
		if trail >= 10:                             # ten wet feet are as good as a fall
			trail = 0
			stain(p.position)

func _draw() -> void:
	for q in prints:
		var a := 0.5 * (1.0 - float(_t - q[2]) / STAY) * (1.7 if q[3] else 1.0)
		draw_set_transform(q[0], 0.0, Vector2(q[4], 1.0))
		if not SpriteLib.draw_thing(self, "foot_print", q[1], Vector2.ZERO, Color(1, 1, 1, a)):
			draw_rect(Rect2(-5, -2, 10, 4), Color(0.4, 0.38, 0.4, a))
	draw_set_transform(Vector2.ZERO)
	for s in stains:
		var id := "tea_puddle" if s.wet else "foot_stain"
		var a := clampf(float(s.left) * 1.1, 0.0, 1.0)
		# a dark patch under the picture: on this floor everybody has to see it from the other end of the platform
		var wide := 27.0 if s.wet else 20.0
		draw_set_transform(s.at, 0.0, Vector2(1.0, 0.34))
		draw_circle(Vector2.ZERO, wide, Color(0.30, 0.24, 0.26, 0.34 * a), true, -1.0, true)
		draw_circle(Vector2(wide * 0.12, 0), wide * 0.72, Color(0.30, 0.22, 0.22, 0.30 * a), true, -1.0, true)
		draw_set_transform(Vector2.ZERO)
		if not SpriteLib.draw_thing(self, id, 0, s.at, Color(1, 1, 1, a)):
			draw_set_transform(s.at, 0.0, Vector2(1.0, 0.33))
			draw_circle(Vector2.ZERO, 23.0 if s.wet else 15.0, Color(0.42, 0.33, 0.28, 0.7 * a))
			draw_set_transform(Vector2.ZERO)
