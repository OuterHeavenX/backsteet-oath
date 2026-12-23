class_name AfterPiece
extends Node
## A piece of an evening that is made, played once and thrown away: a call (call_kind.gd), a stop of the line (line_stop.gd). What such
## pieces have in common: time that stands still in menus, and the people who stand in the way.
##
## Rules: no `while` without an await; after every await ask alive(), and leave at once if it says no (he is down, he has given up, the
## game was closed). Nothing may hang on something only one button can solve: PUNCH alone wins, KICK alone wins, ACTION is only quicker.

var part: AfterPart                  # the part that runs it: calls.gd, line.gd
var r := 0                           # which try this is, see AfterPart.mine()
var heat := 0
var men: Array = []                  # everybody he has to deal with, down or not: Enemy
var room: Node:
	get: return Story.world.room if Story.world != null and is_instance_valid(Story.world) else null
var nico: Player:
	get: return room.player if room != null and is_instance_valid(room) else null

# ---------------------------------------------------------------- time
func alive() -> bool:
	return is_inside_tree() and part != null and part.mine(r) and part.valid(room)

## Waits so many ticks of play. False = this try is over.
func wait(ticks: int) -> bool:
	await until(func(): return false, ticks)
	return alive()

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

## One word on the ACTION button that waits for a thumb, see AfterPart.gesture().
func gesture(word: String, at: Vector2 = Vector2.INF, times: int = 1, each: Callable = Callable(), rest: int = 14) -> bool:
	return alive() and await part.gesture(room, word, at, times, each, rest) and alive()

# ---------------------------------------------------------------- who is there
## The options every one of them comes with: {tier, hp_mult, power_mult, hat}.
func strength() -> Dictionary:
	var p := Pay.foes(2, heat)
	return {"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power}

## One of them stands at `at`. opts: those of Room.spawn_enemy; hp_mult and power_mult count on top; "hold" = he does not mind Nico until
## notice() or a blow; "group" = a number of your own, see standing().
func put(id: String, at: Vector2, opts: Dictionary = {}) -> Enemy:
	var e: Enemy = room.spawn_enemy(id, room.clamp_ground(at), _opts(opts))
	e.hold = opts.get("hold", false)
	return _known(e, opts)

## One of them walks into the picture from the east (1) or the west (-1).
func send(id: String, side: int, opts: Dictionary = {}) -> Enemy:
	return _known(Story._spawn_from_side(room, id, side, _opts(opts)), opts)

func _opts(opts: Dictionary) -> Dictionary:
	var o := strength()
	for k in opts:
		if k in ["hp_mult", "power_mult"]:
			o[k] = float(o.get(k, 1.0)) * float(opts[k])
		elif not k in ["hold", "group"]:
			o[k] = opts[k]
	return o

func _known(e: Enemy, opts: Dictionary) -> Enemy:
	men.append(e)
	e.set_meta("group", int(opts.get("group", 0)))
	return e

func standing(group: int = -1) -> Array:
	return men.filter(func(e): return is_instance_valid(e) and not e.dead and not e.counted and (group < 0 or int(e.get_meta("group", 0)) == group))

func down() -> int:
	return men.size() - standing().size()

## Somebody whose errand is {"kind": "call"} in a call or {"kind": "stop"} on the line (see Enemy._run_errand: spots, ticks, again, keep, anim)
## has done it at spot `i` ("done"), or was hit before ("broken").
func errand(_e: Enemy, _event: String, _i: int) -> void:
	pass

## They have seen him: whoever was busy with something stops.
func notice(group: int = -1) -> void:
	for e in standing(group):
		e.hold = false
		e.seek_spot = Vector2.INF

## A few words from the table `short`; {n} in them becomes `k` (without a second argument it is taken out).
static func short(id: String, k = "") -> String:
	return Act4Part.short(id, k)
