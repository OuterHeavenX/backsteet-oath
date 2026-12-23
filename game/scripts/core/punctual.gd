class_name Punctual
extends RefCounted
## The minute (docs/AFTER_HOURS.md, The inspectors): the staff of Line 4 strike on the minute. A round watch hangs over one of them. Its
## hand goes round, for the last ticks it glows, a gong is struck softly, and those whose turn it is stand to attention in front of
## Nico: then, for a short window, up to three of them may strike, one after the other and all from the same side, so that GUARD stops
## them all. Between the minutes nobody begins anything but the runners and the clerks, one of them at a time. Floor the one with the
## watch, and nobody knows what time it is, until the next man in the row picks it up. Whoever is down is left alone.
## It rules through Room.token_gate. Other gangs know no minute, and a guardian fights without one (`rest`).
##
##   var watch := Punctual.new()
##   watch.begin(room)                    from now on; everybody who comes later obeys as well
##   watch.tick()                         every tick of the fight
##   watch.no_time(300)                   nobody knows the time for so long (the watch lies on the floor)
##   watch.quiet = 150                    nobody begins anything for so long, and the watch stands still
##   watch.end()                          the usual rules
##
## Numbers: own.num.watch of line.json. What they do with the time between two minutes is after/line_manners.gd: it comes with the watch.

signal strike                        # the window opens
signal floored(keeper: Enemy)        # the one with the watch has gone down

const GANG := "insp"
const ANY_TIME := ["flanker", "thrower"]      # runners and clerks do not wait for the minute
const STEP_UP := 100                 # so long before the minute they walk to their places
const GLOW := 36
const LATE := 44                     # so long after the window whoever has not struck yet lets it be
const AFTER_FALL := 40               # nobody touches him for so long after he has got up
const PLACES := [Vector2(32, 0), Vector2(47, -15), Vector2(47, 15)]      # where they stand, seen from Nico: one step apart
const TURN := 13                     # and one after the other

static var _told := false            # the hint has been shown since the game was opened

var room: Node
var keeper: Enemy = null
var open := true
var lost := 0                        # ticks without a minute
var rest := false                    # a guardian fights by rules of his own: nobody has a minute then
var quiet := 0
var t := 0                           # where the hand stands
var minutes := 0                     # how often it has struck since begin()
var turn: Array = []                 # whose turn it is at the next minute
var face: Face
var manners := LineManners.new()
var _had: Array = []                 # who has had the watch already
var _side := 1

func begin(r: Node) -> void:
	end()
	room = r
	rest = false
	open = false
	lost = 0
	quiet = 0
	t = 0
	minutes = 0
	room.token_gate = _gate
	manners.begin(r)

func end() -> void:
	if room != null and is_instance_valid(room):
		_let_go()
		manners.end()
		if room.token_gate.is_valid() and room.token_gate.get_object() == self:
			room.token_gate = Callable()
	if face != null and is_instance_valid(face):
		face.queue_free()
	face = null
	keeper = null
	turn = []
	_had = []
	open = true
	room = null

func no_time(ticks: int) -> void:
	lost = maxi(lost, ticks)
	_drop()

static func num(key: String, fallback: float) -> float:
	var v = Content.after.get("line", {}).get("num", {}).get("watch", {}).get(key, fallback)
	return float(LaneHazard.warning(v)) if v is Array else float(v)

## Everybody in the room who works by the clock.
func staff() -> Array:
	return room.actors.filter(func(a): return is_instance_valid(a) and a is Enemy and a.gang == GANG and a.team == Actor.TEAM_ENEMY and not a.dead)

## Nico lies on the floor, or is on his way there or up again.
func fallen() -> bool:
	var p: Player = room.player
	return p != null and (p.dead or p.state in ["knockdown", "getup"])

# ---------------------------------------------------------------- who may
func _gate(e: Enemy) -> int:
	if e.gang != GANG:
		return -1
	if quiet > 0:
		return 0
	if rest:
		return -1
	var most := int(num("at_once", 3.0))
	if e.arche_id in ANY_TIME:
		if room.tokens.any(func(o): return is_instance_valid(o) and o != e and o is Enemy and o.arche_id in ANY_TIME):
			return 0
		return most if open else 1
	return most if open else 0

func tick() -> void:
	if room == null or not is_instance_valid(room) or room.player == null:
		return
	var men := staff()
	if fallen():
		if quiet == 0:
			_let_go()
		quiet = maxi(quiet, AFTER_FALL)
	manners.tick(self, men)
	if rest:
		quiet = maxi(0, quiet - 1)
		_put_away()
		return
	if quiet > 0:
		quiet -= 1
		return                       # the watch stands still as well
	if men.is_empty():
		_drop()
		return
	if keeper != null and (not is_instance_valid(keeper) or keeper.dead or not keeper in men or keeper.state in ["knockdown", "thrown", "carried"]):
		_floored(keeper if is_instance_valid(keeper) else null)
	if lost > 0:
		lost -= 1
		if lost == 0:
			_hand_on(men)
		return
	if keeper == null:
		_hand_on(men)
	if not men.any(func(e): return not e.hold and not e.entering and e.errand.is_empty()):
		return                       # they have not seen him yet
	if t == 0 and minutes == 0:
		t = int(num("minute", 240.0) * 0.25)          # the first minute comes a little sooner
	_run_on(men)

func _run_on(men: Array) -> void:
	t += 1
	var left := int(num("minute", 240.0)) - t
	if left <= STEP_UP and left > GLOW / 2 and turn.is_empty() and t % 10 == 0:
		_call_up(men)
	if left > 0 and left <= STEP_UP:
		_to_places(left)
	if left == GLOW:
		Audio.sfx("gong_soft", -7.0, 0.0)
		if not _told and int(GameState.after.get("line_ever", {}).get("services", 0)) < 2:
			_told = true
			room.world.hint(Act4Part.short("sx_hint_watch"), 7.0)
	if left <= 0:
		t = 0
		_strike(men)
	var window := int(num("window", 50.0))
	if open and t >= window:
		open = false
	if minutes > 0 and t == window + LATE:
		_too_late(men)

# ---------------------------------------------------------------- the minute
func ready(e: Enemy) -> bool:
	return is_instance_valid(e) and not e.dead and e.can_act() and not e.hold and not e.entering and not e.landing and e.leaving == 0 and e.errand.is_empty()

func _next(men: Array) -> Array:
	var p: Vector2 = room.player.position
	var res := men.filter(func(e): return not e.arche_id in ANY_TIME and not e in turn and ready(e) and e.seek_spot == Vector2.INF and not manners.has(e))
	res.sort_custom(func(a, b): return a.position.distance_squared_to(p) < b.position.distance_squared_to(p))
	return res

## The nearest ones walk to their places, all on the side of the first: they are honest, they come from the front.
func _call_up(men: Array) -> void:
	turn = []
	for e in _next(men).slice(0, int(num("at_once", 3.0))):
		turn.append(e)
	if turn.is_empty():
		return
	var p: Vector2 = room.player.position
	_side = 1 if turn[0].position.x >= p.x else -1
	if (p.x - room.edge_west() if _side < 0 else room.edge_east() - p.x) < 46.0:      # there is no room for them there
		_side = -_side
	for e in turn:
		e.seek_spot = _place(e, 0)

func _place(e: Enemy, i: int) -> Vector2:
	var p: Vector2 = room.player.position
	var off: Vector2 = PLACES[mini(i, 2)]
	var to: Vector2 = room.clamp_ground(p + Vector2(off.x * _side, off.y))
	return e._around(to) if e.target != null and is_instance_valid(e.target) else to

func _to_places(left: int) -> void:
	for i in range(turn.size() - 1, -1, -1):
		var e = turn[i]
		if not is_instance_valid(e) or e.dead or e.seek_spot == Vector2.INF or not ready(e):      # a blow has got in his way
			if is_instance_valid(e) and not e.dead and e.seek_spot != Vector2.INF:
				e.seek_spot = Vector2.INF
			turn.remove_at(i)
	for i in turn.size():
		var e: Enemy = turn[i]
		e.seek_spot = _place(e, i)
		var there := e.position.distance_to(e.seek_spot) < 9.0
		if there:
			e._face_target()
		e.scripted_anim = "attention" if there and left <= GLOW and e.has_pose("attention") else ""

func _strike(men: Array) -> void:
	open = true
	minutes += 1
	var most := int(num("at_once", 3.0))
	if turn.size() < most:
		for e in _next(men):
			if turn.size() < most and e.position.distance_to(room.player.position) < 150.0:
				turn.append(e)
	var n := 0
	for e in turn:
		if not is_instance_valid(e) or e.dead:
			continue
		e.seek_spot = Vector2.INF
		e.scripted_anim = ""
		if not e.can_act() or room.tokens.size() >= most:
			continue
		room.tokens.append(e)
		e.token = true
		e.intent = "attack"
		e.decide_cd = 10
		e.pending_attack = e.choose_attack()
		e.react_t = 3 + n * TURN
		n += 1
	turn = []
	Audio.sfx("clack", -5.0, 0.0)
	if minutes % 3 == 1 and keeper != null and not manners.first_words(self):
		manners.speak(keeper, "keeper", (minutes / 3) % 4)
	strike.emit()

## Whoever has had his chance and is still on his way puts his hands down again.
func _too_late(men: Array) -> void:
	for e in men:
		if e.token and e.state != "attack" and not e.arche_id in ANY_TIME:
			e._release_token()
			e.pending_attack = ""

func _let_go() -> void:
	open = false
	for e in staff():
		if e.token and e.state != "attack":
			e._release_token()
			e.pending_attack = ""
	for e in turn:
		if is_instance_valid(e) and not e.dead:
			e.seek_spot = Vector2.INF
			e.scripted_anim = ""
	turn = []

# ---------------------------------------------------------------- the watch
func _floored(e: Enemy) -> void:
	keeper = null
	_let_go()
	t = 0
	lost = maxi(lost, int(num("no_time", 300.0)))
	_drop()
	floored.emit(e)
	manners.no_time(self)

func _drop() -> void:
	if keeper != null and is_instance_valid(keeper):
		keeper.overhead = 0.0
	keeper = null
	if turn.size() > 0 and room != null:
		_let_go()
	if face != null and is_instance_valid(face):
		face.fall()

func _put_away() -> void:
	if keeper != null and is_instance_valid(keeper):
		keeper.overhead = 0.0
	keeper = null
	if face != null and is_instance_valid(face):
		face.queue_free()
	face = null

## The first time the one in the middle has it, then the next in the row who has not had it yet; the last man standing always has it.
func _hand_on(men: Array) -> void:
	var from: Vector2 = face.ground if face != null and is_instance_valid(face) else Vector2.INF
	var left := men.filter(func(e): return not e in _had and not e.state in ["knockdown", "thrown", "carried"] and not e.entering)
	if left.is_empty():
		left = men.filter(func(e): return not e.state in ["knockdown", "thrown", "carried"])
		if left.is_empty():
			return
		_had = []
	# a clerk throws from the back, and a runner has no patience with it: they have it when nobody else is left (or who stands in the middle)
	var slow := left.filter(func(e): return not e.arche_id in ANY_TIME or from == Vector2.INF and e.arche_id == "flanker")
	if not slow.is_empty():
		left = slow
	if from == Vector2.INF:
		left.sort_custom(func(a, b): return a.position.y < b.position.y)
		keeper = left[left.size() / 2]
	else:
		left.sort_custom(func(a, b): return a.position.distance_squared_to(from) < b.position.distance_squared_to(from))
		keeper = left[0]
	_had.append(keeper)
	keeper.overhead = 30.0
	t = 0
	if face == null or not is_instance_valid(face):
		face = Face.new()
		face.watch = self
		room.fx_root.add_child(face)
		face.position = keeper.position + Vector2(0, -keeper.height - 22.0)
	if from != Vector2.INF:
		Audio.sfx("clack", -9.0, 0.1)
		manners.argue(self, men)

## The watch itself: over a head, on its way there, or on the floor.
class Face extends Node2D:
	const R := 9.0
	const INK := Color(0.10, 0.07, 0.13)
	const BRASS := Color(0.93, 0.70, 0.27)
	const DIAL := Color(0.99, 0.96, 0.88)
	const RED := Color(0.86, 0.20, 0.17)
	var watch: Punctual
	var ground := Vector2.INF        # where it lies, INF = nobody has dropped it
	var vz := 0.0
	var z := 0.0
	var n := 0
	var beat := 0.0

	func _init() -> void:
		z_index = 26

	func fall() -> void:
		if ground == Vector2.INF:
			z = 60.0
			ground = position + Vector2(0, z)
			ground = watch.room.clamp_ground(ground)
			vz = 120.0

	func _physics_process(_d: float) -> void:
		if get_tree().paused or watch.room == null:
			return
		n += 1
		var k: Enemy = watch.keeper
		if k != null and is_instance_valid(k):
			ground = Vector2.INF
			var to := k.position + Vector2(0, -k.z - k.height - 22.0)
			position = to if position.distance_to(to) < 6.0 else position.lerp(to, 0.22)
		elif ground != Vector2.INF:
			vz -= 9.0
			z = maxf(0.0, z + vz / 60.0)
			if z == 0.0 and vz < -60.0:
				vz = -vz * 0.4
				Audio.sfx("clack", -10.0, 0.1)
			position = ground + Vector2(0, -z - 5.0)
		if watch.minutes > 0 and watch.t == 0 and watch.open:
			beat = 1.0
		beat = maxf(0.0, beat - 0.03)
		queue_redraw()

	func _draw() -> void:
		var lying := watch.keeper == null
		var whole: float = Punctual.num("minute", 240.0)
		var part := clampf(watch.t / whole, 0.0, 1.0)
		var left := int(whole) - watch.t
		var glow := 0.0 if lying or left > GLOW else 1.0 - float(left) / GLOW
		var now := not lying and watch.open
		if glow > 0.0 or now:
			var pulse := 0.6 + 0.4 * sin(n * 0.5) * Settings.flash
			draw_circle(Vector2.ZERO, R + 5.0 + 3.0 * glow, Color(1.0, 0.72, 0.28, 0.30 * (1.0 if now else glow) * pulse))
			draw_circle(Vector2.ZERO, R + 3.0, Color(1.0, 0.80, 0.36, 0.40 * (1.0 if now else glow)))
		if beat > 0.0:                   # the stroke of the gong
			draw_arc(Vector2.ZERO, R + 4.0 + 20.0 * (1.0 - beat), 0.0, TAU, 32, Color(1.0, 0.86, 0.5, beat * 0.8), 1.6, true)
		if lying:
			draw_set_transform(Vector2(0, 2), 0.35, Vector2(1.0, 0.72))
		draw_circle(Vector2(0, -R - 2.2), 2.4, INK, true, -1.0, true)
		draw_circle(Vector2(0, -R - 2.2), 1.5, BRASS, true, -1.0, true)
		draw_circle(Vector2.ZERO, R + 1.2, INK, true, -1.0, true)
		draw_circle(Vector2.ZERO, R, BRASS, true, -1.0, true)
		draw_circle(Vector2.ZERO, R - 1.8, RED if now else DIAL, true, -1.0, true)
		var hand := -PI * 0.5 + TAU * part
		if not lying and not now and part > 0.01:
			var pie := PackedVector2Array([Vector2.ZERO])
			for i in 25:
				var a := -PI * 0.5 + TAU * part * i / 24.0
				pie.append(Vector2(cos(a), sin(a)) * (R - 1.9))
			draw_colored_polygon(pie, Color(1.0, 0.66, 0.24).lerp(RED, glow) if glow > 0.0 else Color(0.95, 0.80, 0.52))
		for i in 4:
			var a := TAU * i / 4.0
			var v := Vector2(cos(a), sin(a))
			draw_line(v * (R - 3.4), v * (R - 2.0), INK if not now else DIAL, 1.0)
		if lying:                        # nobody knows
			draw_string(ThemeDB.fallback_font, Vector2(-3.2, 4.4), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, INK)
			draw_set_transform(Vector2.ZERO)
			return
		draw_line(Vector2.ZERO, Vector2(cos(hand), sin(hand)) * (R - 2.6), DIAL if now else INK, 1.7, true)
		draw_circle(Vector2.ZERO, 1.3, DIAL if now else INK, true, -1.0, true)
