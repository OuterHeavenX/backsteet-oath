extends AfterPart
## LINE 4 TO THE SEA (docs/AFTER_HOURS.md, Line 4): under the harbor, station by station. A service goes from the landing to the sea:
## three doors, a stop, three doors .. a platform, the tube. This file is one service from the start to the sheet; the stops are
## stop_<id>.gd (see line_stop.gd), the platforms platform_<room>.gd, the inspectors' minute core/punctual.gd, the guardians
## boss_porter/signals/crisp/arthur.gd. Data and words: data/after/line.json, the figures in data/after/inspectors.json.
##
## This is the frame the stops and platforms are built against: it plays one of them and nothing else.
##
##   After.parts.line.play_stop("check", {"sec": 2, "part": "B"})        or {"room": "sx_salt"}: on that platform
##   After.parts.line.play_platform("sx_salt", "guardian", {"sec": 1})   rush, dodgers, drill, quiet, guardian, guard: see line_platform.gd
##   await After.parts.line.stopped                 (for tests) it is over: what it was worth, {} = lost

signal stopped(worth: Dictionary)

const STOP := "res://scripts/after/stop_%s.gd"
const PLATFORM := "res://scripts/after/platform_%s.gd"
const PART_X := {"A": 60.0, "B": 760.0}
const PLATFORM_X := {"sx_salt": 390.0, "sx_canal": 570.0, "sx_kettle": 430.0, "sx_sea": 770.0}

var stop: LineStop = null
var sec := 1
var heat := 0
var records := LineRecords.new()
var watch := Punctual.new()
var _kinds: Array = ["brawler", "flanker", "blocker", "thrower"]      # the four kinds of inspectors of this section
var _gangs: Array = ["rats", "saints"]                                # its two gangs, if it has dodgers

func _ready() -> void:
	records.line = self

# ---------------------------------------------------------------- what the stops ask
## Opening Day is over: the roles have turned round, and own.stops.<id>.day says what a sign says now.
func day() -> bool:
	return GameState.has_flag("sx_day")

## This section is full of people without a ticket, from two old gangs, instead of inspectors who practice: after Opening Day every
## other one.
func dodging() -> bool:
	return day() and sec % 2 == 1

## One of the twelve letters lies in this stop (the tea urn, a pocket, a coat, the sack): show the envelope, and say so in the result.
func letter_in(_id: String) -> bool:
	return false

## Who is lost next (a row of own.lost); when everybody has been found, one of them again: they do get lost.
func lost_next() -> Dictionary:
	var all: Array = own().get("lost", []).filter(func(l): return GameState.check(str(l.get("req", ""))))
	var found: Array = book("line_ever").get("lost", [])
	var left := all.filter(func(l): return not l.id in found)
	return left[0] if not left.is_empty() else all[randi() % all.size()]

## A hat out of a box: whoever is hit by one wears it, Nico until the next station.
func wear(who_: Actor, hat: String) -> void:
	who_.wear_hat(hat)

## `count` fighters for this section: inspectors of the four kinds it has drawn, or people of its two gangs, in turn.
func who(count: int, heavies: int = 1) -> Array:
	var res: Array = []
	if dodging():
		for i in count:
			res.append("%s_%s" % [_gangs[i % 2], ["brawler", "flanker", "weapon"][(i / 2) % 3]])
		return res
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
	return records.has(id)

## A foe of this stop has an errand of its own: the stop knows what it means (AfterPiece.errand).
func errand_stop(_room: Node, e: Enemy, event: String, i: int) -> void:
	if stop != null and is_instance_valid(stop):
		stop.errand(e, event, i)

# ---------------------------------------------------------------- one stop, one platform
func play_stop(id: String, o: Dictionary = {}) -> void:
	var where := str(o.get("room", "sx_bore"))
	var ox: float = PLATFORM_X.get(where, PART_X[str(o.get("part", "A"))])
	var s: LineStop = load(STOP % (id if ResourceLoader.exists(STOP % id) else "check")).new()
	s.id = id
	s.ox = ox
	s.part_name = "P" if where != "sx_bore" else str(o.get("part", "A"))
	await _play(s, where, ox + LineStop.LENGTH - 20.0, o)

## The platform of a station; `kind` as in line_platform.gd. He comes out of the tunnel in the east.
func play_platform(where: String, kind: String, o: Dictionary = {}) -> void:
	var own_rule := PLATFORM % where
	var p: LinePlatform = load(own_rule).new() if ResourceLoader.exists(own_rule) else LinePlatform.new()
	p.id = kind
	p.kind = kind
	p.part_name = "P"
	p.ox = PLATFORM_X[where]
	await _play(p, where, LinePlatform.ARRIVE[where], o)

func _play(s: LineStop, where: String, x: float, o: Dictionary) -> void:
	if not After.start(self):
		s.free()
		return
	run += 1
	var r := run
	sec = int(o.get("sec", 1))
	heat = int(o.get("heat", 0))
	if world.room.room_id != where and not await world.change_room(where, "x:%d" % int(x)) or not mine(r):
		s.free()
		return
	_drop_stop()
	stop = s
	s.name = "Stop"
	s.part = self
	s.r = r
	s.sec = sec
	s.heat = heat
	add_child(s)
	var room: Node = world.room
	room.player.position = Vector2(x, 281)
	if not s is LinePlatform:
		room.set_arena(s.ox, s.ox + LineStop.LENGTH)
	room.close_street()
	watch.begin(room)
	records.speak()
	s.setup()
	records.begin_stop(s)
	var worth: Dictionary = await s.play()
	if mine(r):
		_over(worth)

## The first visit to a station: from now on a service can begin here, whatever becomes of him.
func station_seen(where: String) -> void:
	GameState.set_flag(where + "_seen")

## Its guardian has made way: the station is open for good.
func station_open(where: String) -> void:
	GameState.set_flag("boss_" + LinePlatform.GUARD[where])
	GameState.set_flag(where + "_open")

func tick(_room: Node) -> void:
	if stop != null:
		watch.tick()
		stop.tick()
		records.tick()

func _over(worth: Dictionary) -> void:
	_drop_stop()
	watch.end()
	After.over(self)
	stopped.emit(worth)

func _drop_stop() -> void:
	records.end_stop()
	if stop != null and is_instance_valid(stop):
		if valid(world.room if world != null else null):
			stop.clear()
		stop.queue_free()
	stop = null

func plays() -> String:
	return records.track()

func knocked_out(room: Node) -> bool:
	if records.knocked_out():
		return true
	run += 1
	var r := run
	if await wait(room, 1.2) and mine(r):
		get_up(room)
		clear_foes(room)
		_over({})
	return true

func dropped() -> void:
	_drop_stop()
	records.end_service()
	watch.end()
