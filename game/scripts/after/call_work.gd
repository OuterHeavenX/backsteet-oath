class_name CallWork
extends CallKind
## What MIND THE SHOP and BRUSHES DOWN have in common: people who are at work somewhere and do not mind Nico until he hits them.
##
##   to_work(e, spot, "swing")      he walks there and works; any hit ends it (then he fights like everybody else)
##   if at_work(e): ..              once in every tick: he stands at his place, and job(e).t counts his ticks there
##   off_work(e)                    he stops by himself
##   idle_for(e)                    for how many ticks nobody has touched him

var _jobs: Dictionary = {}

func to_work(e: Enemy, spot: Vector2, anim: String, look: int = 0) -> void:
	e.hold = false
	e.seek_spot = room.clamp_ground(spot)
	_jobs[e] = {"spot": e.seek_spot, "anim": anim, "look": look, "t": 0, "still": 0, "round": 0, "last": e.position}

## A hot street has more men in it, not only harder ones: each of them has a little less in him.
func strength() -> Dictionary:
	var s := super.strength()
	s.hp_mult = float(s.hp_mult) * (1.0 - calls.num("crowd", "hot", 0.05) * heat)
	return s

func job(e: Enemy) -> Dictionary:
	return _jobs.get(e, {})

func off_work(e: Enemy) -> void:
	if _jobs.erase(e) and is_instance_valid(e):
		e.seek_spot = Vector2.INF
		e.scripted_anim = ""

func at_work(e: Enemy) -> bool:
	if not _jobs.has(e):
		return false
	var j: Dictionary = _jobs[e]
	if e.dead or e.seek_spot == Vector2.INF:       # a blow has ended it (Enemy.take_damage_and_react)
		_jobs.erase(e)
		return false
	if not e.state in ["idle", "walk"] or e.entering:
		return false
	var far := e.position.distance_to(j.spot)
	j.still = int(j.still) + 1 if e.position.distance_to(j.last) < 0.15 else 0
	j.last = e.position
	if far > 7.0 and not (far < 36.0 and int(j.still) > 24):
		if int(j.round) > 0:                       # something stood in his way: he goes round it, on our side
			j.round = int(j.round) - 1
			if int(j.round) == 0:
				e.seek_spot = j.spot
		elif int(j.still) > 24:
			j.round = 50
			e.seek_spot = Vector2(e.position.x + signf(j.spot.x - e.position.x) * 40.0, minf(e.position.y + 40.0, room.walk_bot - 6.0))
		e.scripted_anim = ""
		return false
	if far > 7.0:
		j.spot = e.position                        # as near as he can get
		e.seek_spot = j.spot
	if int(j.look) != 0:
		e.facing = int(j.look)
	j.t = int(j.t) + 1
	return true

## One stroke of an arm in every `every` ticks; in between he draws breath.
func stroke(e: Enemy, every: int, long: int = 24) -> void:
	var j := job(e)
	e.scripted_anim = str(j.get("anim", "")) if int(j.get("t", 0)) % every < long else ""

func _known(e: Enemy, opts: Dictionary) -> Enemy:
	e.set_meta("hit", room.ticks)
	e.damaged.connect(func(who, _amount): who.set_meta("hit", who.room.ticks))
	return super._known(e, opts)

func idle_for(e: Enemy) -> int:
	return room.ticks - int(e.get_meta("hit", 0))
