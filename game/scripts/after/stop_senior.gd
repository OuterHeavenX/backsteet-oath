extends LineStop
## SENIOR STAFF: somebody with a department (own.seniors: name, kind, trait, hat, first words) and two helpers. The kind is one of this
## section's four. One trait each:
##   iron    a blow that does not floor him does not stop him
##   quick   he is a third quicker
##   loud    every now and then he barks: whoever stands in the ring is pushed away, nothing else
##   twice   he gets up once more, with 30 percent
##   soft    his blows do half, and each one does his helpers good
## In his pocket there may be one of the twelve letters: it falls out, and whoever comes near it has it.

static var _last := ""               # never the same one twice running

var man: Senior = null
var envelope: AfterThing = null
var _bark := 200
var _ring: LaneHazard = null
var _pushed: Array = []              # [whom, ticks, step]

func setup() -> void:
	var row := _pick()
	man = put("insp_" + str(row.kind), at(262, 281), {"body": Senior, "name": str(row.name), "hat": str(row.hat), "hold": true,
			"hp_mult": n("hp_relaxed" if Settings.difficulty == "relaxed" else "hp", 2.2)}) as Senior
	man.facing = 1
	man.words = str(row.says)
	man.title = str(row.dept)
	man.gift = str(row.trait)
	man.share = n("twice", 0.3)
	man.team_of = standing
	match man.gift:
		"quick":
			man.ai_speed *= n("quick", 1.35)
			man.walk_speed = man.ai_speed
		"soft":
			man.power_mult *= n("soft", 0.5)
	var by := _helpers()
	for i in 2:
		var e := put(by[i], at(306, 247 if i == 0 else 318), {"hold": true})
		e.facing = 1
		e.scripted_anim = "stand"
	man.scripted_anim = "stand"

## A senior of a kind this section has drawn; the helpers are of its other kinds.
func _pick() -> Dictionary:
	var kinds := _kinds()
	var all: Dictionary = line.own().get("seniors", {})
	var names: Array = all.keys().filter(func(k): return str(all[k].kind) in kinds and k != _last)
	if names.is_empty():
		names = all.keys().filter(func(k): return k != _last)
	_last = names[randi() % names.size()]
	return all[_last]

func _kinds() -> Array:
	var res: Array = []
	for e in ids(6):
		var k := str(e).get_slice("_", 1)
		if str(e).begins_with("insp_") and not k in res:
			res.append(k)
	return res if not res.is_empty() else ["brawler", "blocker", "weapon"]

func _helpers() -> Array:
	var kinds := _kinds().filter(func(k): return "insp_" + k != man.enemy_id and k != "heavy")
	while kinds.size() < 2:
		kinds.append("brawler")
	return ["insp_" + str(kinds[0]), "insp_" + str(kinds[1])]

func play() -> Dictionary:
	if not await until(func(): return s_of(nico) < 450.0 or down() > 0, 600) and not alive():
		return {}
	Story.world.boss_bar([man])
	if not man.dead:
		room.call_out(man, man.words, Act4Part.reading(man.words))
	await until(func(): return standing().any(func(e): return not e.hold) or s_of(nico) < 320.0, 110)
	if not alive():
		return {}
	if is_instance_valid(man):             # (who is strong enough has him down and gone before he has said his sentence)
		man.scripted_anim = ""
	notice()
	if not await until(func(): return not is_instance_valid(man) or man.dead):
		return {}
	Story.world.boss_bar(null)
	var worth := {"coins": int(info().get("coins", 3))}
	if line.letter_in("senior"):
		if not await _letter():
			return {}
		worth["letter"] = true
	if not await until(func(): return standing().is_empty()):
		return {}
	return worth

## It slips out of his coat. He need not pick it up: a courier does not walk past a letter.
func _letter() -> bool:
	var from: Vector2 = man.position if is_instance_valid(man) else nico.position + Vector2(30, 0)
	envelope = AfterThing.put(room, "hand_envelope", room.clamp_ground(from + Vector2(0, 5)), {"size": Vector2(18, 14), "lift": -28.0})
	Audio.sfx("cloth", -8.0)
	await until(func(): return envelope.position.distance_to(nico.position) < 26.0 and nico.can_act(), 360)
	if not alive():
		return false
	envelope.gone()
	envelope = null
	Audio.sfx("quest_update")
	room.spawn_fx("sparkle", nico.position, 40.0)
	return true

func tick() -> void:
	for x in _pushed:
		x[1] -= 1
		if is_instance_valid(x[0]) and not x[0].dead:
			x[0].position = room.move_actor(x[0], x[2])
	_pushed = _pushed.filter(func(x): return x[1] > 0)
	if man == null or not is_instance_valid(man) or man.dead or man.hold or man.gift != "loud" or line.watch.quiet > 0:
		return
	_bark -= 1
	if _bark <= 0 and man.state in ["idle", "walk"] and not man in line.watch.turn and man.position.distance_to(nico.position) < 90.0:
		_bark = 420
		man._release_token()
		_ring = LaneHazard.ring(room, man.position, Vector2(_loud(1, 70.0), _loud(1, 70.0) * 0.4), {"warn": int(_loud(2, 48.0)), "act": "mark", "follow": man, "speed": 200.0,
				"warn_sfx": "tell_heavy"})
		line.watch.manners.pose(man, "talk", _ring.warn + 14)
		_shove_after(_ring)

func _loud(i: int, fallback: float) -> float:
	var v: Array = line.own().get("num", {}).get("senior", {}).get("loud", [])
	return float(v[i]) if i < v.size() else fallback

func _shove_after(h: LaneHazard) -> void:
	await h.struck
	if not alive() or not is_instance_valid(man) or man.dead or man.seek_spot == Vector2.INF:      # a blow has shut his mouth
		return
	room.call_out(man, man.words.to_upper(), 1.4)
	Audio.sfx("whistle", -3.0, 0.0)
	room.spawn_fx("shockwave", man.position, 0.0)
	room.shake(2)
	for a in room.actors:
		if a == man or a.dead or a.team == Actor.TEAM_NEUTRAL or a.is_airborne():
			continue
		var d: Vector2 = a.position - man.position
		if pow(d.x / _loud(1, 70.0), 2.0) + pow(d.y / (_loud(1, 70.0) * 0.4), 2.0) <= 1.0:
			_pushed.append([a, 16, Vector2((1.0 if d.x >= 0.0 else -1.0) * _loud(0, 60.0) / 16.0, 0)])

func clear() -> void:
	if _ring != null and is_instance_valid(_ring):
		_ring.cancel()
	if envelope != null and is_instance_valid(envelope):
		envelope.gone()
	Story.world.boss_bar(null)

## One of them with a trait of his own.
class Senior extends Enemy:
	var gift := ""
	var words := ""
	var title := ""                 # his department: world.boss_bar writes it under his name
	var share := 0.3
	var team_of: Callable            # who his helpers are
	var _again := false

	func in_armor_window() -> bool:
		return super.in_armor_window() or gift == "iron" and state in ["idle", "walk", "run", "attack"]

	func _knockdown_state() -> void:
		if gift == "twice" and not _again and hp <= 0 and not is_airborne():
			_again = true
			hp = int(max_hp * share)
			spent_hits = 0
			lie_time = 70
			room.call_from(position + Vector2(0, -26), words, 1.8)
		super._knockdown_state()

	func on_hit_landed(target_: Node, res: String) -> void:
		super.on_hit_landed(target_, res)
		if gift != "soft" or res != "hit" or not target_ is Player or not team_of.is_valid():
			return
		for e in team_of.call():
			if e != self and e.hp < e.max_hp:
				e.hp = mini(e.max_hp, e.hp + int(e.max_hp * 0.15))
				room.float_text(e.position + Vector2(0, -54), "+", UIKit.CASHC)
