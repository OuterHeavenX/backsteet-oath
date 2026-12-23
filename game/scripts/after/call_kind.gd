class_name CallKind
extends Node
## One kind of call: CLEAR THE CORNER, MIND THE SHOP, AFTER HIM! (docs/AFTER_HOURS.md, Calls). A kind is a script
## res://scripts/after/call_<kind>.gd with `extends CallKind`; calls.gd makes one for every call, plays it and throws it away. What a
## call has in common with the others (black, bus, night, record, bells, sheet) is the business of calls.gd; what everybody who
## stands in the street has in common (who they are, how strong, the loud one, their shouts, Tess's words) is here.
##
## The order: dress(room) while the screen is black, in every street of the call; play() once, from the moment Nico can move until it
## returns "won" or "lost"; tick() in every tick of the fight; clear() when it is over, however it ended; after(won) before the sheet.
##
## Rules: no `while` without an await; after every await ask alive(), and leave if it says no (he is down, he has hung up, the game
## was closed). Nothing may be hung on that only one button can solve: PUNCH alone wins, KICK alone wins, ACTION is only quicker.

## Who is still out at one in the morning, by the place on the lamp map: gang, and the paper cap or boater all of them wear.
const GANGS := {"old_quarter": ["dogs", "paper"], "canal_market": ["rats", ""], "ironworks": ["yard", ""], "neon_mile": ["saints", ""],
	"underline": ["moles", ""], "floodgate": ["grays", ""], "boardwalk": ["strands", "boater"], "uptown": ["desk", ""]}
const LETTERS := {"B": "brawler", "F": "flanker", "K": "blocker", "H": "heavy", "W": "weapon", "T": "thrower"}
## Groups of three; a fourth man is one more of the first letter. The word about them stands on the card (own.crews).
const MIXES := {"m1": "BBF", "m2": "FFT", "m3": "BHB", "m4": "TTB", "m5": "WWB", "m6": "KTK", "m7": "BWK"}
const LOUD_HATS := ["bobble", "propeller", "party"]

var calls: AfterPart                 # the part that runs the call: calls.gd
var row: Dictionary = {}             # its line in own.calls, own.hats or own.odd
var heat := 0
var r := 0                           # which try this is
var men: Array = []                  # everybody he has to deal with, down or not: Enemy
var said: Dictionary = {}            # which of Tess's lines of this kind have been heard
var room: Node:
	get: return Story.world.room if Story.world != null and is_instance_valid(Story.world) else null
var nico: Player:
	get: return room.player if room != null and is_instance_valid(room) else null
var _shout_t := 200
var _shouted: Array = []

# ---------------------------------------------------------------- to be overridden
## The street is loaded and nobody sees it yet: people and things are put where they belong. A call that goes through several streets
## is asked in each of them.
func dress(_room: Node) -> void:
	pass

func play() -> String:
	return "won"

## Every tick of the fight (not in a pause, not in the moment of a hard blow).
func tick() -> void:
	pass

## The bell that is this kind's own: [what it asks for, 1 = still to be had, 0 = lost, 2 = won]. [] = there is none.
func care() -> Array:
	return []

## What stands at the top of the screen, and below it: "" = the time the record still plays.
func counter() -> Array:
	return ["", ""]

## How much of it is done, 0 to 1: who loses with half of it done is paid a third all the same.
func share() -> float:
	return clampf(float(down()) / maxf(1.0, men.size()), 0.0, 1.0)

## What this kind has put into the street goes again. People who still stand are sent home by calls.gd.
func clear() -> void:
	pass

## Won: whatever happens before the sheet, while everybody can still be seen (a handshake, a man takes his hat off).
func after(_won: bool) -> void:
	pass

# ---------------------------------------------------------------- time
func alive() -> bool:
	return is_inside_tree() and calls != null and calls.mine(r) and calls.valid(room)

## Waits so many ticks of play. False = this try is over.
func wait(ticks: int) -> bool:
	return await until(func(): return false, ticks) or alive()

## Waits until `cond` holds. False = this try is over, or `limit` ticks have passed (ask alive() which).
func until(cond: Callable, limit: int = 0) -> bool:
	var t := 0
	while alive():
		if get_tree().paused:
			await get_tree().physics_frame
			continue
		if cond.call():
			return true
		t += 1
		if limit > 0 and t > limit:
			return false
		await get_tree().physics_frame
	return false

## A number of this kind: own.num.<kind>.<key> in data/after/calls.json; a pair is [normal, relaxed].
func n(key: String, fallback: float = 0.0) -> float:
	return calls.num(str(row.get("kind", "")), key, fallback)

# ---------------------------------------------------------------- who is there
func place() -> String:
	return str(row.get("place", ""))

## "B" -> "rats_brawler" in the Canal Market. A call may name another gang ("gang").
func one(letter: String) -> String:
	return "%s_%s" % [str(row.get("gang", GANGS.get(place(), GANGS.old_quarter)[0])), LETTERS.get(letter, "brawler")]

## A group of the call's mix: `count` men (0 = three, from heat 3 on four).
func crew(count: int = 0) -> Array:
	var m := str(MIXES.get(str(row.get("mix", "m1")), "BBF"))
	var k := count if count > 0 else 3 + (1 if heat >= 3 else 0)
	var res: Array = []
	for i in k:
		res.append(one(m[i % 3] if i < 3 else m[0]))
	return res

## How strong they are here, and what they have on their heads.
func strength() -> Dictionary:
	var p := Pay.foes(int(Content.enemies.district_tier.get(str(Content.room(str(row.room)).get("district", "")), 1)), heat)
	return {"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power, "hat": GANGS.get(place(), ["", ""])[1]}

## One of them stands at `at`. opts: those of Room.spawn_enemy; "hold" = he does not mind Nico until notice() or a blow.
func put(id: String, at: Vector2, opts: Dictionary = {}) -> Enemy:
	var o := strength()
	_lay(o, opts)
	var e: Enemy = room.spawn_enemy(id, room.clamp_ground(at), o)
	e.hold = opts.get("hold", false)
	_mark(e, opts)
	return e

## One of them walks into the picture from the east (1) or the west (-1).
func send(id: String, side: int, opts: Dictionary = {}) -> Enemy:
	var o := strength()
	_lay(o, opts)
	var e := Story._spawn_from_side(room, id, side, o)
	_mark(e, opts)
	return e

func _lay(o: Dictionary, opts: Dictionary) -> void:
	for k in opts:
		if k in ["hp_mult", "power_mult"]:
			o[k] = float(o.get(k, 1.0)) * float(opts[k])
		elif k != "hold":
			o[k] = opts[k]
	if opts.get("loud", false):
		o["hat"] = LOUD_HATS[(hash(str(row.id)) + men.size()) % LOUD_HATS.size()]
		o["hp_mult"] = float(o.get("hp_mult", 1.0)) * calls.num("loud", "hp", 1.4)

func _mark(e: Enemy, opts: Dictionary) -> void:
	men.append(e)
	e.set_meta("group", int(opts.get("group", 0)))
	if opts.get("loud", false):
		e.set_meta("loud", true)

func standing(group: int = -1) -> Array:
	return men.filter(func(e): return is_instance_valid(e) and not e.dead and not e.counted and (group < 0 or int(e.get_meta("group", 0)) == group))

func down() -> int:
	return men.size() - standing().size()

## They have seen him: whoever was busy with something stops.
func notice(group: int = -1) -> void:
	for e in standing(group):
		e.hold = false
		e.seek_spot = Vector2.INF

## How many may attack at once, and how many may be on their feet at once.
func tokens() -> int:
	return int(calls.num("crowd", "tokens_4" if heat >= 4 else "tokens", 2.0))

func most() -> int:
	return int(calls.num("crowd", "standing_7" if heat >= 7 else ("standing_3" if heat >= 3 else "standing"), 3.0))

# ---------------------------------------------------------------- the loud one
## Every group has one man in a hat. When he goes down first, whoever of his group is under 60 percent goes home. calls.gd calls this in
## every tick; a kind without loud ones simply has none.
func hearts() -> void:
	for e in men:
		if not is_instance_valid(e) or not e.get_meta("loud", false) or not (e.dead or e.counted):
			continue
		e.set_meta("loud", false)
		var g := int(e.get_meta("group", 0))
		var left := standing(g)
		if left.is_empty():
			continue
		tess("loud")
		loud_down(e, g)
		var home: Array = calls.own().get("home", [""])
		for m in left:
			if m.hp < m.max_hp * calls.num("loud", "home_under", 0.6):
				m.lose_heart(str(home[randi() % home.size()]) if randf() < 0.6 else "")
			else:
				m.aggression *= 0.5
	_shout_t -= 1
	if _shout_t <= 0:
		_shout_t = int(calls.num("loud", "every", 240.0))
		shout()

## The loud one of group `g` has gone down before the others.
func loud_down(_e: Enemy, _g: int) -> void:
	pass

## One of them says what his gang says (own.shouts), never the same twice in a call.
func shout(who: Enemy = null) -> void:
	var here := standing().filter(func(e): return e.state in ["idle", "walk"] and room.on_screen(e, -20.0))
	if who == null and not here.is_empty():
		var loud := here.filter(func(e): return e.get_meta("loud", false))
		who = loud[0] if not loud.is_empty() else here[randi() % here.size()]
	var list: Array = calls.own().get("shouts", {}).get(place(), []).filter(func(s): return not s in _shouted)
	if who != null and not list.is_empty() and nico != null and nico.state != "down":
		var s: String = list[randi() % list.size()]
		_shouted.append(s)
		room.call_out(who, s, 1.8)

# ---------------------------------------------------------------- Tess on the radio
## One of her lines for this kind (own.kinds.<kind>.<key>), once per call, low on the screen while the game goes on.
func tess(key: String) -> void:
	var t := str(calls.own().get("kinds", {}).get(str(row.get("kind", "")), {}).get(key, ""))
	if t != "" and not said.has(key):
		said[key] = true
		air(t)

func air(text: String, who: String = "tess_radio") -> void:
	calls.caption(who, text)

static func short(id: String, k = "") -> String:
	return Act4Part.short(id, k)
