extends AfterPart
## LINE 4 TO THE SEA (docs/AFTER_HOURS.md, Line 4): under the harbor, station by station. A service goes from the landing to the sea:
## three doors, a stop, three doors .. a platform, the tube. This file is one service from the start to the sheet; the stops are
## stop_<id>.gd (see line_stop.gd), the platforms platform_<room>.gd, the inspectors' minute core/punctual.gd, the guardians
## boss_porter/signals/crisp/arthur.gd. Data and words: data/after/line.json, the figures in data/after/inspectors.json.
##
## This is the frame the stops are built against: it plays one stop in the bore and nothing else.
##
##   After.parts.line.play_stop("check", {"sec": 2, "part": "B"})        or {"room": "sx_salt"}: on that platform
##   await After.parts.line.stopped                 (for tests) the stop is over: what it was worth, {} = lost

signal stopped(worth: Dictionary)

const STOP := "res://scripts/after/stop_%s.gd"
const PART_X := {"A": 60.0, "B": 760.0}
const PLATFORM_X := {"sx_salt": 390.0, "sx_canal": 570.0, "sx_kettle": 430.0, "sx_sea": 770.0}

var stop: LineStop = null
var sec := 1
var heat := 0
var records: Array = []              # ids of the records that play in this service, at most three
var watch := Punctual.new()
var _kinds: Array = ["brawler", "flanker", "blocker", "thrower"]

# ---------------------------------------------------------------- what the stops ask
## `count` fighters for this section: inspectors of the four kinds it has drawn, in turn.
func who(count: int, heavies: int = 1) -> Array:
	var res: Array = []
	for i in 60:
		var k: String = _kinds[i % _kinds.size()]
		if res.size() >= count:
			break
		if (k == "heavy" and res.count("insp_heavy") >= heavies) or (k == "thrower" and res.count("insp_thrower") >= 2):
			continue
		res.append("insp_" + k)
	return res

func crew(section: int, hot: int) -> int:
	return mini(int(num("crew", "max", 6.0)), int(num("crew", "base", 3.0)) + (1 if section >= 2 else 0) + (1 if section >= 5 else 0) + (1 if hot >= 4 else 0))

func strength(hot: int) -> Dictionary:
	var p := Pay.foes(int(Content.enemies.district_tier.get("sea_line", 5)), hot)
	return {"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power, "drops": []}

func has_record(id: String) -> bool:
	return id in records

## A foe of this stop has an errand of its own: the stop knows what it means (AfterPiece.errand).
func errand_stop(_room: Node, e: Enemy, event: String, i: int) -> void:
	if stop != null and is_instance_valid(stop):
		stop.errand(e, event, i)

# ---------------------------------------------------------------- one stop
func play_stop(id: String, o: Dictionary = {}) -> void:
	if not After.start(self):
		return
	run += 1
	var r := run
	sec = int(o.get("sec", 1))
	heat = int(o.get("heat", 0))
	var where := str(o.get("room", "sx_bore"))
	var ox: float = PLATFORM_X.get(where, PART_X[str(o.get("part", "A"))])
	if world.room.room_id != where and not await world.change_room(where, "x:%d" % int(ox + 600.0)) or not mine(r):
		return
	_drop_stop()
	stop = load(STOP % id).new()
	stop.name = "Stop"
	stop.part = self
	stop.r = r
	stop.id = id
	stop.sec = sec
	stop.heat = heat
	stop.ox = ox
	stop.part_name = "P" if where != "sx_bore" else str(o.get("part", "A"))
	add_child(stop)
	var room: Node = world.room
	room.player.position = stop.at(600, 281)
	room.set_arena(ox, ox + LineStop.LENGTH)
	room.close_street()
	watch.begin(room)
	stop.setup()
	var worth: Dictionary = await stop.play()
	if mine(r):
		_over(worth)

func tick(_room: Node) -> void:
	if stop != null:
		watch.tick()
		stop.tick()

func _over(worth: Dictionary) -> void:
	_drop_stop()
	watch.end()
	After.over(self)
	stopped.emit(worth)

func _drop_stop() -> void:
	if stop != null and is_instance_valid(stop):
		if valid(world.room if world != null else null):
			stop.clear()
		stop.queue_free()
	stop = null

func knocked_out(room: Node) -> bool:
	run += 1
	var r := run
	if await wait(room, 1.2) and mine(r):
		get_up(room)
		clear_foes(room)
		_over({})
	return true

func dropped() -> void:
	_drop_stop()
	watch.end()
