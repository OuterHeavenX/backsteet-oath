extends AfterPart
## The hundred lamps: which of them burn, who has signed for them, and what happens when one more goes on. A lamp burns for good once
## its condition was true ("if" in data/after/lamps.json, or the flag of its own name); GameState.after.lamps keeps its name and the
## how many-th it was, New Game+ too. Until Eli has found the list (flag lamp_list) nothing is written down and nobody says lamp.
##
##   After.lamps.count()                   how many burn
##   After.lamps.of("canal_market")        [burning, all] of a place on the map
##   After.lamps.look()                    lights whatever has been earned; the places that may earn one call it, and so does the clock
##   func milestone_25(room)               in any part: the scene when the 25th burns (50, 75, 100 likewise)
##   After.lamps.give_key()                the brass key from the scene at fifty: a dozen lamps he may light by hand ("key": true in the
##                                         list says which). It costs the three tickets, never the job: that stays open and pays later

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
	Pennies.hang(room)
	if has("lamp_list"):
		LampStrings.hang(room)
		CityLights.hang(room)
		if GameState.room == room.room_id and (After.job == null or After.job.get("state") != "lamp"):      # (he is brought to a lamp: it goes on before his eyes, and the sheet has it)
			look()
		for m in own().get("milestones", []):       # the game was closed between the last lamp and its map
			if has("lamp_due_%d" % int(m)) and not has("lamp_seen_%d" % int(m)) and not int(m) in _marks and GameState.check("gate:lamps"):
				_marks.append(int(m))

## Another save, the title screen: what was still to be announced belongs to the game that has been left.
func forget() -> void:
	_plates.clear()
	_marks.clear()
	_plate_t = 0
	_busy = false

## Nobody talks, fights, plays a scene, runs a job or looks at a menu.
func calm() -> bool:
	return After.job == null and world.can_open_menu() and not SceneFlow.busy and world.room.player != null and not world.room.combat_active() \
		and not Story.busy and not Story.ladder_active and not Story.sparring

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
	var hand := by_hand()
	for l in list():
		if burns(l.id) and not hand.has(l.id):
			continue
		if not GameState.check(condition(l)):
			continue
		if burns(l.id):              # lit with the brass key, and earned after all: the tickets come now
			hand.erase(l.id)
			Pay.add_tickets(int(own().get("tickets", 3)))
		else:
			fresh.append(l.id)
	if fresh.is_empty():
		return fresh
	var before := count()
	for id in fresh:
		burning()[id] = count() + 1
		if lamp(id).get("kind", "") != "pier":
			Pay.add_tickets(int(own().get("tickets", 3)))
		lit.emit(id)
	_passed(before)
	_plates.append_array(fresh)
	if After.job == null:
		save()
	return fresh

## What so many lamps bring by themselves: the scenes at 25, 50, 75 and 100, and the driver of the night bus.
func _passed(before: int) -> void:
	for m in own().get("milestones", []):
		if before < int(m) and count() >= int(m):
			flag("lamp_due_%d" % int(m))
			_marks.append(int(m))
	if count() >= int(own().get("pass_at", 25)) and not GameState.has_prize("pass"):
		After.prizes.give("pass")
		toast(short("lamp pass"))

# ---------------------------------------------------------------- the brass key
func _brass() -> Dictionary:
	return book("brass")

func give_key() -> void:
	if turns_left() <= 0 and by_hand().is_empty():       # (a book without a turn in it is no key: older saves have one from the first evening on)
		_brass()["left"] = int(own().get("key", 12))
		_brass()["turned"] = {}
		_brass()["given"] = 1

func turns_left() -> int:
	return int(_brass().get("left", 0))

## The hat tree sells more of them (prizes.gd): nobody who plays on stands before a lamp he can never light.
func more_turns(n: int = 1) -> void:
	_brass()["left"] = turns_left() + n

## Dark lamps the key would fit.
func dark_for_key() -> int:
	return list().filter(func(l): return bool(l.get("key", false)) and not burns(l.id)).size()

## Lamps that burn because somebody had a key, not because the job is done: {id: true}.
func by_hand() -> Dictionary:
	var t = _brass().get("turned")
	return t if t is Dictionary else {}

func fits(l: Dictionary) -> bool:
	return turns_left() > 0 and bool(l.get("key", false)) and not burns(l.id)

func turn(id: String) -> bool:
	if not fits(lamp(id)):
		return false
	var before := count()
	_brass()["left"] = turns_left() - 1
	by_hand()[id] = 1
	burning()[id] = before + 1
	lit.emit(id)
	_passed(before)
	save()
	return true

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

## What the button beside a dark lamp says and does: {text, do}, and "says" when there is something better to say than the hint. The
## part it belongs to knows (func lamp_way(lamp)); for the old jobs it is the bus to whoever has the work ("go" in the list: room and
## x). {} = there is no button.
func way(l: Dictionary) -> Dictionary:
	if not str(l.id).begins_with("nc_") and not GameState.check("gate:lamps"):
		return {}                    # a story told again: no bus goes to the pier before he has been there (the calls have a gate of their own)
	for head in HEADS:
		if str(l.id).begins_with(head):
			var p: AfterPart = After.parts.get(HEADS[head])
			return p.lamp_way(l) if p != null and p.has_method("lamp_way") else {}
	for q in own().get("jobs", {}).get(str(l.id), []):
		if Quests.is_active(q):          # he is at it: the step he is at, and there
			var at: Array = own().steps[q]
			var to: Array = _open_place(q, at[clampi(Quests.step(q), 0, at.size() - 1)])
			return {"text": by_bus(), "do": bus.bind(str(to[0]), int(to[1])), "says": Quests.step_text(q)}
	var then: Array = l.get("then", [])
	if not then.is_empty() and GameState.check(str(then[0])):
		return {"text": by_bus(), "do": bus.bind(str(then[1]), int(then[2])), "says": str(then[3])}
	if l.has("go"):
		return {"text": by_bus(), "do": bus.bind(str(l.go[0]), int(l.go[1]))}
	return {"text": by_bus(), "do": bus.bind(str(own().places[l.place].stop))}

## Some steps have several places (three letters, three witnesses, three parcels): the first one where he has not been yet.
func _open_place(q: String, to: Array) -> Array:
	if not to[0] is Array:
		return to
	for at in to:
		var been: bool = GameState.is_collected(str(at[3])) if str(at[2]) == "found" else int(GameState.quests[q].get("data", {}).get(at[2], 0)) & int(at[3]) != 0
		if not been:
			return at
	return to[0]

## What stands on the button for a ride with bus(): the driver's two dollars too, as on the list at the stop. (`there`: he needs no
## bus if he is in that room already.)
func by_bus(there: String = "") -> String:
	return short("lamp bus") + fare_word(", $%d", there)

func fare_word(form: String, there: String) -> String:
	return form % fare(there) if fare(there) > 0 else ""

func fare(there: String) -> int:
	return 0 if valid(world.room) and world.room.room_id == there else world.bus_fare()

func can_pay(there: String) -> bool:
	return GameState.cash >= fare(there)

## By bus, straight from the map: to a stop, or to a door further on (`x`). The driver takes his two dollars unless he knows the pass.
func bus(room_id: String, x: int = -1) -> void:
	var price: int = world.bus_fare()
	if not GameState.spend(price):
		Audio.sfx("deny", -6.0, 0.0)
		if world.top_menu() is LampMenu:
			world.top_menu().says.text = MapMenu.POOR      # (what is said on the street lies behind the map)
		else:
			toast(MapMenu.POOR)
		return
	Audio.sfx("bus_horn")
	world.close_all_menus()
	world.ride(room_id, "x:%d" % (x if x >= 0 else MapMenu.stop_x(room_id)), price)

# ---------------------------------------------------------------- the map
func pause_card() -> Dictionary:
	return {"text": "A hundred lamps", "sub": short("lamp count", count()).to_lower() + " burning", "do": open_map} if has("lamp_list") else {}

func open_map(place: String = "") -> void:
	var m := LampMenu.new()
	m.place = place
	world.push_menu(m)
	await m.closed
