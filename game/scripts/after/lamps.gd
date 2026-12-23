extends AfterPart
## The hundred lamps: which of them burn, who has signed for them, and what happens when one more goes on. A lamp burns for good once
## its condition was true ("if" in data/after/lamps.json, or the flag of its own name); GameState.after.lamps keeps its name and the
## how many-th it was, New Game+ too. Until Eli has found the list (flag lamp_list) nothing is written down and nobody says lamp.
##
##   After.lamps.count()                   how many burn
##   After.lamps.of("canal_market")        [burning, all] of a place on the map
##   After.lamps.look()                    lights whatever has been earned; the places that may earn one call it, and so does the clock
##   func milestone_25(room)               in any part: the scene when the 25th burns (50, 75, 100 likewise)

const EVERY := 120               # ticks between two looks at the dark ones
const PLATE := 170               # ticks one plate stays

signal lit(id: String)

var _t := 0
var _plates: Array = []          # lamps that burn and have not been announced yet
var _plate_t := 0
var _marks: Array = []           # milestones whose scene has not been played yet
var _busy := false

func _physics_process(_d: float) -> void:
	if world == null or not is_instance_valid(world) or not has("lamp_list"):
		return
	_t += 1
	if _t % EVERY == 0 and calm():
		look()
	if _plate_t > 0:
		_plate_t -= 1
	elif not _plates.is_empty() and calm():
		_announce()
	elif not _marks.is_empty() and not _busy and calm():
		_milestone(_marks.pop_front())

func enter(room: Node) -> void:
	if has("lamp_list"):
		LampStrings.hang(room)
		if GameState.room == room.room_id:
			look()

## Nobody talks, fights, runs a job or looks at a menu.
func calm() -> bool:
	return After.job == null and world.can_open_menu() and not SceneFlow.busy and world.room.player != null and not world.room.combat_active() \
		and not Story.ladder_active and not Story.sparring

# ---------------------------------------------------------------- what burns
func list() -> Array:
	return own().get("lamps", [])

func burning() -> Dictionary:
	if not GameState.after.get("lamps") is Dictionary:
		GameState.after["lamps"] = {}
	return GameState.after.lamps

func burns(id: String) -> bool:
	return burning().has(id)

func count() -> int:
	return burning().size()

## The line of a lamp in Greyline's list, counted from 1; 0 = there is no such lamp.
func number(id: String) -> int:
	for i in list().size():
		if list()[i].id == id:
			return i + 1
	return 0

func lamp(id: String) -> Dictionary:
	var n := number(id)
	return list()[n - 1] if n > 0 else {}

func condition(l: Dictionary) -> String:
	return str(l.get("if", l.id))

func in_place(place: String) -> Array:
	return list().filter(func(l): return l.place == place)

func of(place: String) -> Array:
	var all := in_place(place)
	return [all.filter(func(l): return burns(l.id)).size(), all.size()]

## Whoever signs for a lamp and what they say about it: somebody else may take one over ("later": {condition: [keeper, words]}).
func signed(l: Dictionary) -> Array:
	var later: Dictionary = l.get("later", {})
	for c in later:
		if GameState.check(c):
			return later[c]
	return [str(l.get("keeper", "")), str(l.get("says", ""))]

# ---------------------------------------------------------------- one more
## Lights every dark lamp whose condition holds by now. Returns their names. The save comes first, then the show.
func look() -> Array:
	if not has("lamp_list"):
		return []
	var fresh: Array = []
	for l in list():
		if not burns(l.id) and GameState.check(condition(l)):
			fresh.append(l.id)
	if fresh.is_empty():
		return fresh
	var before := count()
	for id in fresh:
		burning()[id] = count() + 1
		if lamp(id).get("kind", "") != "pier":
			Pay.add_tickets(int(own().get("tickets", 3)))
		lit.emit(id)
	for m in own().get("milestones", []):
		if before < int(m) and count() >= int(m):
			_marks.append(int(m))
	_plates.append_array(fresh)
	if After.job == null:
		save()
	return fresh

## Lamps that a result sheet has shown already: no plate in the street for them.
func told(ids: Array) -> void:
	for id in ids:
		_plates.erase(id)

func untold() -> Array:
	return _plates.duplicate()

func _announce() -> void:
	var ids := _plates.duplicate()
	_plate_t = PLATE + 30
	if ids.size() >= 3:
		_plates.clear()
		world.hud.job.lamp_plate(short("lamp many", _word(ids.size())).replace("{all}", str(count())))
	else:
		var l := lamp(ids[0])
		_plates.pop_front()
		world.hud.job.lamp_plate(short("lamp plate", number(l.id)).replace("{name}", str(l.name).to_upper()),
			short("lamp signed", int(burning()[l.id])).replace("{by}", signed(l)[0]), int(own().places[l.place].lamp))
	Audio.sfx("lamp_on", -4.0, 0.0)
	var s := Night.strings(world.room)
	if s != null:
		s.wave()

static func _word(n: int) -> String:
	return ["NO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN", "ELEVEN", "TWELVE"][n] if n <= 12 else str(n)

func _milestone(n: int) -> void:
	_busy = true
	if has("lamp_seen_%d" % n):
		_busy = false
		return
	flag("lamp_seen_%d" % n)
	save()
	var m := LampMenu.new()
	m.milestone = n
	world.push_menu(m)
	await m.closed
	if world.room != null:
		await After.on_event(world.room, "milestone_%d" % n)
	_busy = false

# ---------------------------------------------------------------- how to get at a dark one
const HEADS := {"nc_": "calls", "bt_": "bigtop", "sx_": "line", "ah_": "story"}

## What the button beside a dark lamp says and does: {text, do}. The part it belongs to knows (func lamp_way(lamp)); for the old jobs
## it is the bus to the nearest stop. {} = there is no button.
func way(l: Dictionary) -> Dictionary:
	for head in HEADS:
		if str(l.id).begins_with(head):
			var p: AfterPart = After.parts.get(HEADS[head])
			return p.lamp_way(l) if p != null and p.has_method("lamp_way") else {}
	return {"text": short("lamp bus"), "do": bus.bind(str(own().places[l.place].stop))}

## By bus, straight from the map. The driver takes his two dollars unless he knows the pass.
func bus(stop: String) -> void:
	var fare: int = world.bus_fare()
	if not GameState.spend(fare):
		toast("Not enough cash for the fare.")
		return
	Audio.sfx("bus_horn")
	world.close_all_menus()
	world.ride(stop, "x:%d" % MapMenu.stop_x(stop), fare)

# ---------------------------------------------------------------- the map
func pause_card() -> Dictionary:
	return {"text": "A hundred lamps", "sub": short("lamp count", count()).to_lower() + " burning", "do": open_map} if has("lamp_list") else {}

func open_map(place: String = "") -> void:
	var m := LampMenu.new()
	m.place = place
	world.push_menu(m)
	await m.closed
