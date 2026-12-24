class_name LinePlatform
extends LineStop
## The platform of a station: where a section of a service ends (docs/AFTER_HOURS.md, Line 4). A script platform_<room>.gd extends it and
## brings the rule of its room: icicles, red means stop, stains, the timetable. line.gd deals what happens there (`kind`), pays for it
## and opens the station; a room without a script of its own has no special rule.
##
##   rush        two waves under the rule of the room; after Opening Day in turns "dodgers" (people without a ticket) and "drill"
##               (inspectors who practice the full minute on their new colleague)
##   quiet       nobody fights: the platform is alive, and he gets a little more of his health back
##   guardian    the first visit: seen, intro, the fight with everything the guardian has, open
##   guard       the same person again, for the pleasure of it, with a part of the health
##
## To be overridden: rule_on() rule_tick() rule_off() (called in the middle of a fight too, and rule_off() perhaps twice), work(e, i) (what
## the first wave is busy with until it notices him), quiet(), and guardian() only where the guardian is not simply a boss (Arthur).

const ARRIVE := {"sx_salt": 1390.0, "sx_canal": 1550.0, "sx_kettle": 1396.0, "sx_sea": 1880.0}
const SPAN := {"sx_salt": Vector2(380, 1020), "sx_canal": Vector2(560, 1200), "sx_kettle": Vector2(420, 1060), "sx_sea": Vector2(760, 1400)}
const RING := {"sx_salt": Vector2(220, 1180), "sx_canal": Vector2(460, 1200), "sx_kettle": Vector2(300, 1240), "sx_sea": Vector2(470, 1560)}
const GUARD := {"sx_salt": "boggs", "sx_canal": "reed", "sx_kettle": "crisp", "sx_sea": "arthur"}
const FIRST := {"sx_salt": "ah_salt_echo", "sx_canal": "", "sx_kettle": "ah_kettle", "sx_sea": "ah_arthur"}

var kind := "rush"
var ruling := false

## With the guardian on it nobody else is at work here.
func ahead() -> Array:
	if not kind in ["guardian", "guard"]:
		return super()
	var it := {"boggs": "boss_porter", "reed": "boss_signals", "crisp": "boss_crisp", "arthur": "boss_arthur"}
	return Ahead.of("line") + Ahead.of(self) + Ahead.of(str(it[GUARD[where()]])) + ["foe:" + GUARD[where()], "who:nico_hat"]

func play() -> Dictionary:
	var ok := false
	match kind:
		"quiet":
			ok = await quiet()
		"guardian", "guard":
			ok = await guardian(GUARD[where()], 1.0 if kind == "guardian" else line.num("platform", "guard_share", 0.6))
		_:
			ok = await rush()
	_rule(false)
	return {"coins": int(line.num("platform", kind, 3.0))} if ok and alive() else {}

func tick() -> void:
	if ruling:
		rule_tick()

func clear() -> void:
	_rule(false)

func where() -> String:
	return room.room_id

# ---------------------------------------------------------------- to be overridden
func rule_on() -> void:
	pass

func rule_tick() -> void:
	pass

func rule_off() -> void:
	pass

## What number `i` of the first wave is busy with until it notices him: an errand of the kind "stop", a pose.
func work(_e: Enemy, _i: int) -> void:
	pass

func quiet() -> bool:
	return await until(func(): return nico.position.x < span().x + 60.0, 1800) or alive()

# ---------------------------------------------------------------- what they have in common
func span() -> Vector2:
	return (RING if kind in ["guardian", "guard"] else SPAN)[where()]

func _rule(on: bool) -> void:
	if on == ruling:
		return
	ruling = on
	if on:
		rule_on()
	elif room != null:
		rule_off()

## Two waves. The first one stands about and works until he is near or has struck somebody, the second comes when one of it is left.
func rush() -> bool:
	var s := span()
	room.set_arena(s.x, maxf(s.y, nico.position.x + 20.0))
	var first := ids(mini(crew() + 1, 5))
	for i in first.size():
		var e := put(first[i], Vector2(lerpf(s.x + 90.0, s.y - 60.0, float(i) / maxi(1, first.size() - 1)), [246, 312, 270, 330, 254][i % 5]), {"hold": true})
		work(e, i)
	_rule(true)
	if not await until(func(): return standing().any(func(e): return not e.hold or absf(e.position.x - nico.position.x) < 160.0) or down() > 0, 1800) and not alive():
		return false
	notice()
	if nico.position.x < s.y:
		room.set_arena(s.x, s.y)
	# whoever practices the full minute takes his time: eleven of them were three minutes
	var more := mini(crew(), int(line.num("platform", "drill_second", 2.0))) if kind == "drill" else crew()
	if not await until(func(): return standing().size() <= 1) or not await fight(ids(more)):
		return false
	return await until(func(): return standing().is_empty())

## The guardian of the station with `share` of the health; true when it is over and won. The first time: seen, saved, the scene before
## the fight (intro_<id> of a part), and at the end the station is open. The tube, the saving and the scene afterwards are line.gd's.
func guardian(id: String, share: float) -> bool:
	var s := span()
	var b := boss(id, Vector2(lerpf(s.x, s.y, 0.4), 276), share)
	b.hold = true
	if kind == "guardian":
		line.station_seen(where())
		if FIRST[where()] != "":                        # what he sees when he comes out of the tunnel for the first time
			await After.on_event(room, FIRST[where()])
		if not alive():
			return false
		await After.boss_intro(room, id, [b])
		if not alive():
			return false
	room.set_arena(s.x, maxf(s.y, nico.position.x + 20.0))
	room.begin_boss_fight({}, [b])
	b.hold = false
	line.watch.rest = true
	_rule(true)
	if not await until(func(): return not is_instance_valid(b) or b.dead):
		return false
	for e in standing():
		e.lose_heart()
	if kind == "guardian":
		line.station_open(where())
	return true

## The body of a guardian. The row in data/after/inspectors.json is meant for tier 6; tier and heat of the service go on top.
func boss(id: String, at: Vector2, share: float = 1.0) -> Boss:
	var row: Dictionary = Content.enemies.bosses[id]
	var p := strength()
	return room.spawn_enemy(id, room.clamp_ground(at), {"drops": [], "boss": {
		"hp": int(float(row.hp) * share * Content.tier_mult("hp", p.tier) / Content.tier_mult("hp", 6) * float(p.hp_mult)),
		"power": float(row.power) * Content.tier_mult("power", p.tier) / Content.tier_mult("power", 6) * float(p.power_mult)}}) as Boss
