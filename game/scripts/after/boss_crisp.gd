extends Act4Boss
## Miss Enid Crisp, Inspector-in-Chief (docs/AFTER_HOURS.md; the design is 3_line.md 8.3): she guards almost everything, is quicker than
## Nico, and cannot bear a stain. Two of them, or one that has lain there too long, and she goes, kneels and wipes, and then every blow
## counts. The floor is kettle_floor.gd, buckets and staff are platform_sx_kettle.gd. Numbers: line.json, own.num.crisp.

const KNEEL := 11.0              # so far beside the stain her knees are

var ground: KettleFloor
var stop: Node                   # the platform; null when somebody lets her fight elsewhere
var spot: Dictionary = {}        # the stain she is after
var kneeling := 0
var walked := 0
var in_a_row := 0                # so many she wipes, then she has a word with whoever made them
var clean := 0                   # ticks without a stain
var armed := false               # she has straightened her gloves
var glove := 0
var answer := 0                  # ticks until she answers a blow she has stopped
var half := false
var bark_in := 240
var tired_of := 0                # she could not get there: for a while she does not look
var log := {"wiped": 0, "answers": 0, "spotless": 0, "kneel_hits": 0}

func n(key: String, fallback: float = 0.0) -> float:
	return After.parts.line.num("crisp", key, fallback)

func setup() -> void:
	b.keep = 58.0
	b.guard_chance = n("guard", 0.8)
	b.counter_attacks = false

func begin() -> void:
	ground = KettleFloor.of(room)
	stop = After.parts.line.stop
	After.parts.line.hint("sx_hint_crisp", 6.0)

## One of her sentences from own.crisp.
func bark(key: String, i: int = -1) -> void:
	var rows: Array = After.parts.line.own().crisp[key]
	say(str(rows[i if i >= 0 else randi() % rows.size()]))

func moves() -> Array:
	if armed:
		return [["crisp_spotless", 1.0, 0, 44]]
	return [["crisp_clip", 3.0, 0, 38], ["crisp_glove", 1.6, 0, 40]]

func tick() -> bool:
	if b.hp <= 0 or b.dead:
		return true
	if b.counter_pending > 0:                        # her answer is a glove, not an ordinary fist
		answer = maxi(answer, 8)
		b.counter_pending = 0
	if answer > 0:
		answer -= 1
		if answer == 0 and b.state in ["guard", "idle", "walk"] and spot.is_empty():
			log.answers += 1
			b.set_state("idle")
			b._face_target()
			b.start_attack("crisp_glove")
			return false
	tired_of = maxi(0, tired_of - 1)
	clean = clean + 1 if ground.stains.is_empty() else 0
	if not half and frac() <= 0.5:
		half = true
		bark("gentlemen", 0)
		if stop != null and is_instance_valid(stop) and stop.has_method("gentlemen"):
			stop.gentlemen()
	if glove > 0:
		return _gloves()
	if not spot.is_empty():
		return _wipe()
	if b.can_act() and b.state != "guard":
		if tired_of == 0 and (ground.count() >= 2 or ground.oldest() > int(n("wait", 360.0))) and _pick():
			return false
		if clean > int(n("spotless", 720.0)) and not armed:
			glove = 44
			clean = 0
			log.spotless += 1
			bark("spotless")
			Audio.sfx("cloth", -4.0)
			return false
	bark_in -= 1
	if bark_in <= 0:
		bark_in = randi_range(420, 640)
		bark("barks")
	return true

func _gloves() -> bool:
	glove -= 1
	if not b.can_act():
		glove = 0
		b.scripted_anim = ""
		return true
	b.vel = Vector2.ZERO
	b.scripted_anim = "glove"
	if glove == 0:
		b.scripted_anim = ""
		armed = true
	return false

func attack_over(id: String) -> void:
	if id == "crisp_spotless":
		armed = false

func _pick() -> bool:
	spot = ground.nearest(b.position, func(s): return s.by == null)
	if spot.is_empty():
		return false
	spot.by = b
	kneeling = 0
	walked = 0
	b.guard_chance = 0.0
	b.combo_limit = 999
	b.pending_attack = ""
	b._release_token()
	if log.wiped % 2 == 0:
		bark("stain")
	return true

func _let_be() -> void:
	if not spot.is_empty():
		spot.by = null
	spot = {}
	kneeling = 0
	b.scripted_anim = ""
	b.combo_limit = 6
	b.guard_chance = n("guard", 0.8)

func _wipe() -> bool:
	if not spot in ground.stains:                    # one of the gentlemen was quicker
		_let_be()
		return true
	if b.state in ["knockdown", "getup", "carried", "thrown"]:
		kneeling = 0
		return true
	if kneeling > 0:
		kneeling += 1
		b.vel = Vector2.ZERO
		if ground.wipe(spot, 1.0 / maxf(1.0, n("wipe", 84.0))):
			log.wiped += 1
			spot = {}
			in_a_row += 1
			if in_a_row >= int(n("in_a_row", 2.0)) or ground.stains.is_empty() or not _pick():
				_let_be()
				in_a_row = 0
				tired_of = int(n("on_her_feet", 260.0))
				answer = 16                          # and now you
			return false
		if b.can_act():
			b.scripted_anim = "wipe"
			return false
		return true
	if not b.can_act():
		return true
	if b.state == "guard":
		b.set_state("idle")
	walked += 1
	var side := -1.0 if b.position.x < spot.at.x else 1.0
	var goal: Vector2 = room.clamp_ground(spot.at + Vector2(side * KNEEL, 1.0))
	if b.position.distance_to(goal) > 5.0:
		if walked > 360:
			tired_of = 180
			_let_be()
			return true
		b.scripted_anim = ""
		b.intent = "approach"
		b._move_toward(goal, n("walk", 130.0))
		return false
	b.facing = -int(side)
	b.vel = Vector2.ZERO
	kneeling = 1
	b.scripted_anim = "wipe"
	return false

## On her way to a stain nothing stops her: a blow is brushed off like lint. It is on her knees that she can be beaten.
func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	if spot.is_empty():
		return raw
	return raw * (n("on_her_knees", 0.8) if kneeling > 0 else n("on_the_way", 0.35))

func soften(d: Dictionary) -> Dictionary:
	if spot.is_empty():
		return d
	if kneeling > 0:
		log.kneel_hits += 1
	var s := d.duplicate()
	s["knockdown"] = false
	s["launch"] = 0
	s["kb"] = 0
	s["hitstun"] = 5
	return s

## Two or three may slip through, then her hands are up again: on her feet she cannot be beaten into a corner.
func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	if spot.is_empty() and b.hp > 0 and b.state == "hurt" and b.combo_hits >= int(n("slips", 3.0)):
		b.set_state("guard")
		b.guard_t = 99
		b.guard_hold = 40
		b.combo_hits = 0
		b.on_blocked(_attacker)
	if kneeling > 0 and log.kneel_hits % 7 == 3:
		bark("hit")
	if b.hp <= 0:
		_let_be()

func beaten() -> void:
	_let_be()
