extends LineKit
## LAMPS OUT: a signalwoman walks up and down with her lamp, and its ring is the only thing to be afraid of. Past her unseen, or a fight
## in the half dark. White caps are all one sees of the others, and they look the other way. From the third section on two lamps.
## After Opening Day WHO'S THERE: now the lamp is Nico's. Four people without a ticket stand very still in the dark, one of them where
## the whale has its ribs (or among the twelve jackets). Two pay, two fight.

const RING := Vector2(54, 20)
const AHEAD := 46.0
const SHADE := Color(0.55, 0.55, 0.64)      # the others by the wall, below their caps
const OUT := 26.0                    # so far west he is through
const LANES := [252.0, 312.0, 281.0, 330.0, 236.0]

var lamps: Array = []                # {who, ring, way, turn, leg, seen}
var caps_lit: Array = []
var seen := false
var _tested := 0                     # who has whispered already
# who's there
var hidden: Array = []               # {who, t, found}
var found := 0
var _ring: CombatMarks.Zone
var _left := 0

func setup() -> void:
	dim(n("level", 0.28), 0.4)
	glow(nico, 62.0 if not line.day() else 40.0, 0.34, Vector2(0, -6))
	if line.day():
		_hide()
		return
	var caps := ids(6).filter(func(i): return i != "insp_weapon")
	for i in 2 if sec >= 3 else 1:
		var e := put("insp_weapon", at([210, 420][i], LANES[i]), {"hold": true})
		e.facing = [-1, 1][i]
		lamps.append({"who": e, "ring": mark(e.position, RING.x, RING.y, 0.35, Color(1.0, 0.72, 0.26)), "way": e.facing, "turn": 0, "leg": i, "seen": 0,
			"light": glow(e, 78.0, 0.62, Vector2(AHEAD, 0), Color(1.0, 0.78, 0.42))})
	for i in mini(4, maxi(2, crew() - lamps.size())):
		var e := put(caps[i % caps.size()], at([150, 182, 404, 436][i], 224), {"hold": true})
		e.facing = [-1, -1, -1, 1][i]
		pose(e, "stand")
		e.modulate = SHADE
		caps_lit.append(glow(e, 13.0, 0.95, Vector2(-1, -53), Color(1.0, 1.0, 0.95), false))

func play() -> Dictionary:
	if line.day():
		return await _who_is_there()
	await until(func(): return seen or s_of(nico) <= OUT, 2700)
	if not alive():
		return {}
	if not seen and s_of(nico) <= OUT:
		return {"coins": 3, "unseen": true} if await _through() else {}
	if not seen:                         # he waits in his corner until morning: she comes and looks
		_caught(lamps[0])
	if not await until(func(): return standing().size() <= 1):
		return {}
	if crew() > men.size() and not await fight(ids(crew() - men.size()), {"max": 3}):
		return {}
	if not await until(func(): return standing().is_empty()):
		return {}
	dim(1.0 if _dark < 0.0 else _dark, 0.8)
	return {"coins": 2} if await ending() else {}

func tick() -> void:
	super()
	if line.day():
		_search()
	elif not seen:
		for l in lamps:
			_patrol(l)
		_whisper()
		if men.any(func(e): return is_instance_valid(e) and not e.hold):       # he has struck one of them
			_caught(lamps[0])

# ---------------------------------------------------------------- her round
func _patrol(l: Dictionary) -> void:
	var e: Enemy = l.who
	if not is_instance_valid(e) or not e.hold:
		return
	if l.turn > 0:
		l.turn -= 1
		pose(e, "stand")
		if l.turn == 0:
			e.facing = int(l.way)
	else:
		if step(e, at(470 if l.way > 0 else 96, LANES[l.leg % LANES.size()]), n("speed", 50.0)):
			l.way = -l.way
			l.leg += 1
			l.turn = 40
		if t % 46 == 0:                  # the handle wants oil: one hears where she is
			Audio.sfx("creak", clampf(-6.0 - absf(e.position.x - nico.position.x) * 0.05, -26.0, -6.0), 0.02, 1.7)
	var spot := e.position + Vector2(e.facing * AHEAD, 0)
	l.ring.position = spot
	var d := nico.position - spot
	var inside := pow(d.x / (RING.x + 4.0), 2.0) + pow(d.y / (RING.y + 3.0), 2.0) <= 1.0
	var close := e.position.distance_to(nico.position)
	if inside or close < 20.0 or (nico.state == "run" and close < 110.0):
		if l.seen == 0:
			Audio.sfx("tell_heavy", -10.0)
		l.seen += 1
	else:
		l.seen = maxi(0, l.seen - 1)
	var k: float = clampf(l.seen / n("seen", 18.0), 0.0, 1.0)
	l.ring.look(Color(1.0, 0.72 - 0.42 * k, 0.26), RING.x, RING.y, 0.35 + 0.65 * k)
	if l.seen >= n("seen", 18.0):
		_caught(l)

## Two old people by the wall who are really looking the other way.
func _whisper() -> void:
	if _tested > 1 or t % 6 != 0:
		return
	for e in standing():
		if e.enemy_id != "insp_weapon" and not e.has_meta("spoke") and e.position.distance_to(nico.position) < 52.0:
			e.set_meta("spoke", true)
			_tested += 1
			room.call_out(e, str(line.own().says_more.whisper[[2, 5][_tested - 1]]), 2.0, Color(0.80, 0.78, 0.86))
			return

func _lights_up() -> void:
	seen = true
	for m in lamps:
		m.ring.visible = false
	for g in caps_lit:
		g["energy"] = 0.0
	for e in standing():
		e.modulate = Color.WHITE

func _caught(l: Dictionary) -> void:
	_lights_up()
	Audio.sfx("whistle", -6.0)
	dim(n("half", 0.62), 0.5)
	var e = l.who
	if is_instance_valid(e) and not e.dead:
		e.facing = 1 if nico.position.x > e.position.x else -1
		room.call_out(e, str(words("dark", "who")), 1.9)
	notice()

func _through() -> bool:
	_lights_up()
	dim(_dark, 0.9)
	Audio.sfx("lamp_on")
	var rest: Array = []
	for e in standing():
		rest.append(stand_in(e))
	if not await wait(30):
		return false
	for f in rest:
		f.facing = -1
		pose(f, "cap_fix")
	var last: NPC = rest[-1] if rest.size() < 2 else rest[1]
	room.call_out(last, str(line.own().says_more.whisper[5]), 2.0, Color(0.80, 0.78, 0.86))
	return await wait(80)

# ---------------------------------------------------------------- who's there
func _hide() -> void:
	_left = int(n("look", 40.0) * 60.0)
	_ring = mark(nico.position, RING.x, RING.y, 0.7, LAMP)
	glow(nico, 84.0, 0.75, Vector2(AHEAD, 0))
	var spots: Array = [[88, 300], [420, 326], [500, 232], [208, 330], [330, 290], [540, 318], [130, 236]]
	spots.shuffle()
	spots.push_front([318, 220] if part_name == "A" else [262, 220])      # between the ribs; behind the jackets
	var gangs: Array = line._gangs
	var poses := ["guard", "cower", "throw", "carry"]
	for i in 4:
		var e := put("%s_%s" % [gangs[i % 2], ["brawler", "flanker"][(i / 2) % 2]], at(spots[i][0], spots[i][1]), {"hold": true})
		e.facing = [-1, 1].pick_random()
		pose(e, poses[i])
		e.modulate = Color(1, 1, 1, 0.16)
		hidden.append({"who": e, "t": 0.0, "found": false})

func _no_ticket(e: Enemy) -> void:
	if not line.day():
		super(e)                         # hidden people do not answer before they are found

func _who_is_there() -> Dictionary:
	timer("sx_who", 0)
	if not await until(func(): return (found >= 4 or _left <= 0) and not _busy()):
		return {}
	Story.world.hud.set_timer("")
	dim(_dark, 0.7)
	Audio.sfx("lamp_on")
	var rest := standing()
	if rest.is_empty():
		return {"coins": 2} if await ending() else {}
	for e in rest:                       # the light goes on, and they stand there like that
		var f := stand_in(e)
		f.modulate = Color.WHITE
		pose(f, "cower")
	room.call_out(figures[-1], str(line.own().says_more.whisper[3]), 1.8)
	return {"coins": 1 if found >= 2 else 0} if await wait(80) else {}

## Somebody who has been found is still at it. (Whoever only stands and listens to a record holds still as well: `hold` says nothing.)
func _busy() -> bool:
	var up := standing()
	return hidden.any(func(h): return h.found and h.who in up)

func _search() -> void:
	var spot := nico.position + Vector2(nico.facing * AHEAD, 0)
	_ring.position = spot
	for h in hidden:
		var e = h.who
		if h.found:
			continue
		if not is_instance_valid(e):
			h.found = true
			continue
		var d: Vector2 = e.position - spot
		var inside: bool = pow(d.x / (RING.x + 5.0), 2.0) + pow(d.y / (RING.y + 6.0), 2.0) <= 1.0 or e.position.distance_to(nico.position) < 18.0
		h.t = clampf(h.t + (1.0 if inside else -0.5), 0.0, 18.0)
		e.modulate = Color(1, 1, 1, 0.16 + 0.84 * h.t / 18.0)
		if h.t >= 18.0 or not e.hold:
			_found(h)
	if found >= 4 or _busy():
		return
	_left -= 1
	if _left % 420 == 0 and _left > 0:   # nobody can hold his breath for ever
		var still := hidden.filter(func(h): return not h.found)
		if not still.is_empty():
			var h: Dictionary = still.pick_random()
			room.call_out(h.who, str(line.own().says_more.whisper[[1, 3].pick_random()]), 1.3, Color(0.80, 0.78, 0.86))
	if _left % 60 == 0 and _left <= 300 and _left > 0:
		Audio.sfx("countdown_tick", -8.0)

func _found(h: Dictionary) -> void:
	h.found = true
	found += 1
	var e: Enemy = h.who
	e.modulate = Color.WHITE
	timer("sx_who", found)
	Audio.sfx("finger_snap")
	if not said.has("tickets"):
		said["tickets"] = true
		room.call_out(nico, "Tickets, please.", 1.4)
	var says: Dictionary = line.own().dodgers
	if found % 2 == 1 and e.hold:        # this one has the fifteen cents, somewhere
		room.float_text(e.position + Vector2(0, -58), "TICKET", UIKit.MUSTARD)
		Audio.sfx("coin", -8.0)
		e.lose_heart(str(says.dodge_beaten.pick_random()))
		return
	e.hold = false
	e.scripted_anim = ""
	later(30, e, str(says.dodge_says[e.gang].pick_random()))
