extends Act4Boss
## Georgina Crane, in a crane (docs/ACT_FOUR.md, 6.3; the words: SCENES['a4_crane']; the numbers: act4.crane in the tuning).
## The body in the room is the wrecking ball. In the air nobody can reach it; it can be hit while it sticks in the planks or in the
## rail. She sits in the cab behind the rail (crane_rig.gd), and nobody ever hits her.
##
##   1 drop    a ring follows Nico, turns red and stands, the ball comes down and sticks
##   2 sweep   a red strip on his lane, the ball crosses at knee height, once each way, then it jams in the rail
##   3 roll    the pier is dark, the drop goes on, and twelve addresses answer: each one lights a string of lamps
##   4 cross   twelve strings: he leads the ring onto the gold cross, the ball goes through the spokes, the wheel winds the crane in
##
## Damage ends phases 1 and 2 (or their clock does). In phase 3 it only brings the next address forward: she loses to the street.
## The staged moments between the phases are in crane.gd.

const G := "crane"
const HIGH := 205.0            # how high the ball hangs while she aims
const AWAY := 330.0            # out of the picture
const FALL := 14               # ticks from up there to the planks
const RAIL_Y := 234.0          # where the rail catches it
const CROSS := Vector2(1440, 281)
const WEST := 84.0             # so much of the pier can be seen beyond the western end of the last range
const ARENAS := [Vector2(40, 1000), Vector2(40, 1000), Vector2(480, 1440), Vector2(920, 1880), Vector2(920, 1880)]

var part: Node                 # crane.gd
var rig: Node2D
var phase := 1
var mode := "wait"             # wait, follow, red, stuck, lift, rest, aim, cross, swing, away, scene, still
var clock := 0                 # ticks in this mode
var phase_t := 0
var at := Vector2.ZERO         # the ball, on the ground
var ring: LaneHazard
var strip: LaneHazard
var outside := false           # the ring that comes for him because he does not follow the arrow
var open_t := 0
var capped := -1               # since when this opening has cost it as much as one opening may
var hits := 0
var openings := 0
var rest_t := 0
var sweeps := 0
var way := 1                   # the direction of the present sweep
var back := false              # the second pass, the one that ends in the rail
var lane := 281.0
var front_was := 0.0
var jam_x := 0.0
var tuck: Enemy
var queue: Array = []          # his men, standing in the red lane
# what she has to say: never while a mark is red, and no mark turns red while she says it
var lines: Array = []
var quiet_until := 0
var said := {}
var later: Array = []          # [ticks left, Callable]
# the roll call
var rolling := false
var step := "wait"             # wait, number, answer, again
var next := 1
var roll_t := 0
var since := 0                 # ticks since the last string came on
var sooner := false
var barked := false
var out := 0                   # the string that has been put out: only one at a time, and the row waits for it
var out_t := 0
var held_t := 0                # what is left of the pause while they try again
var outs := 0
var spared := false            # one string at most goes out between two addresses, or the row would never end
var audience: Array = []       # the men who have stopped working
# the gold cross
var cross_t := 0
var last := false              # the ring that stands on the cross
var struck := 0                # ticks since a blow, counted down: sparks

# ---------------------------------------------------------------- what the body asks
func setup() -> void:
	own_end = true
	b.guard_chance = 0.0
	b.kb_scale = 0.0
	b.half_w = 16.0
	b.depth_r = 8.0
	b.liftable = false
	b.z = AWAY
	b.lying = true

func begin() -> void:
	part = Act4.parts["crane"]
	rig = part.rig_for(room, b)
	phase = 3 if GameState.has_flag("a4_ball_p3") else (2 if GameState.has_flag("a4_ball_p2") else 1)
	b.min_hp = 1
	if phase == 2:
		b.hp = _half()
	_go("wait")

func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	return raw if mode == "stuck" else -1.0

func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	hits += 1
	struck = 15
	b.anim = ""                          # the sparks begin again with every blow
	_put(at, 0.0)

# ---------------------------------------------------------------- numbers
## Phase 3 has some numbers of its own, and so have the strongest saves and New Game+. A pair is [normal, relaxed].
func val(key: String, fallback: float) -> float:
	var all: Dictionary = Content.tuning.get("act4", {}).get(G, {})
	var v = all.get(key, fallback)
	if phase >= 3 and all.get("p3", {}).has(key):
		v = all.p3[key]
	var relaxed := Settings.difficulty == "relaxed"
	var n := float(v[1 if relaxed else 0]) if v is Array else float(v)
	if not relaxed and GameState.band() == 2 and all.get("band2", {}).has(key):
		n = minf(n, float(all.band2[key]))
	if ng() and key == "stuck":
		n = minf(n, num("ng", "stuck", 144.0))
	return n

func _half() -> int:
	return int(ceil(b.max_hp * val("half", 0.5)))

func _floor() -> int:
	return _half() if phase == 1 else 1

# ---------------------------------------------------------------- the body
## Where the ball is. Called every tick: whatever a blow or a push has done to it is undone.
func _put(p: Vector2, height: float) -> void:
	at = p
	b.position = p
	b.z = maxf(height, 0.0)
	b.vz = Actor.GRAVITY * Actor.DT if height > 0.0 else 0.0
	b.vel = Vector2.ZERO
	b.lying = mode != "stuck"            # nobody can hit it now, and nobody tries to
	if b.state != "idle":
		b.set_state("idle")
	b.facing = 1
	b.combo_hits = 0
	b.dizzy_meter = 0.0

func _go(m: String) -> void:
	mode = m
	clock = 0

## Which of its pictures the ball shows (tools/art2/chars/ball.py). In a scene the scene says so.
func _look() -> void:
	var pose := ""
	struck = maxi(struck - 1, 0)
	match mode:
		"red":
			var left := ring.warn - ring.t if ring != null and is_instance_valid(ring) else FALL + 1
			pose = "slam" if left <= 5 else "fall" if left <= FALL else ""        # the second picture of "slam" is the blow itself
		"stuck":
			pose = "stuck_hit" if struck > 0 else "slam" if clock < 16 and b.anim == "slam" else "stuck"
		"lift":
			pose = "lift" if clock < 32 else ""
		"cross", "swing":
			pose = "sweep"
			b.facing = way                       # the streaks are behind it
	b.scripted_anim = pose if b.has_pose(pose) else ""

func tick() -> bool:
	clock += 1
	var p := nico()
	if p == null or p.dead:
		_hush(false)
		_put(at, b.z)
		return false
	for l in later.duplicate():
		l[0] -= 1
		if l[0] <= 0:
			later.erase(l)
			l[1].call()
	_talk()
	_watch()
	_see_west()
	if phase <= 2 and not mode in ["wait", "away", "scene"]:
		phase_t += 1
	match mode:
		"wait": _wait()
		"away": _swing_away()
		"follow", "red": _drop()
		"stuck": _stuck()
		"lift": _lift()
		"rest": _rest()
		"aim", "cross": _sweep()
		"swing": _into_the_rail()
		"still": _put(at, move_toward(b.z, 128.0, 2.0))
	if phase == 4:
		_last_stand()
	if rolling:
		_roll()
	if phase == 4 or mode == "still":
		_listen()
	if mode != "scene":
		_drive()
		_look()
	return false

## The cab stays about 200 units from Nico, on the side the ball comes from, where nothing on the pier hides her.
func _drive() -> void:
	var x := nico().position.x
	if mode in ["aim", "cross"]:
		rig.cab_to = rig.clear_view(x - way * 200.0, x)
		return
	if last:
		rig.cab_to = rig.HOME
		return
	var d: float = rig.cab_to - x
	if absf(d) > 300.0 or absf(d) < 96.0:
		var side := -1.0 if x > 280.0 else 1.0
		rig.cab_to = rig.clear_view(x + side * 200.0, x)

# ---------------------------------------------------------------- words
## One of the BUBBLES of the script, all of its lines, only once in a fight. They come as soon as nothing is red.
func says(id: String) -> void:
	if not said.has(id):
		said[id] = true
		lines.append_array(Content.bubbles.get(id, []))

func red() -> bool:
	return mode in ["red", "aim", "cross"]

func talking() -> bool:
	return room.ticks < quiet_until or not lines.is_empty()

func _talk() -> void:
	if lines.is_empty() or room.ticks < quiet_until or red() or room.world.hud.card_t > 0.0:      # not under her own name
		return
	var r: Array = lines.pop_front()
	var secs := Act4Part.reading(str(r[1]))
	quiet_until = room.ticks + int(secs * 60.0) + 9
	part.line_from(room, str(r[0]), str(r[1]), secs)

## No mark turns red while he is hit or down, or while she talks: she cannot aim and shout.
func _must_wait() -> bool:
	return talking() or nico().state in ["hurt", "knockdown", "getup", "dizzy"]

## While a mark is red no man starts an attack. At other times it is one of them after the other: the ball is the opponent here.
func _hush(on: bool) -> void:
	room.token_cap = 0 if on else 1
	if not on:
		return
	for a in _men():
		if a.state != "attack" and a.pending_attack != "":
			a.pending_attack = ""
			a._release_token()
	for i in 2:
		room.manners.poke_cd[i] = maxi(int(room.manners.poke_cd[i]), 8)

func _men() -> Array:
	return room.actors.filter(func(a): return a is Enemy and a != b and not a.dead and a.team == Actor.TEAM_ENEMY)

## In the dark he is told to lead the ring west: there the picture shows a piece of the pier beyond the end of the range, and nobody
## fights at its edge. A scene has the camera for itself.
func _see_west() -> void:
	if phase < 3 or mode == "scene" or room.cutscene or room.cam_zoom > 0.0:
		return
	room.cam_focus = room._target_cam_x() - WEST * clampf(1.0 - (nico().position.x - ARENAS[phase].x) / 320.0, 0.0, 1.0)

# ---------------------------------------------------------------- the phases
func inside() -> bool:
	return phase == 1 or nico().position.x >= ARENAS[phase].x + 18.0

## Between two phases the ball hangs out over the sea until he has come east. Whoever does not come gets the ring where he is.
func _wait() -> void:
	_put(Vector2(ARENAS[phase].x + 170.0, 285), AWAY)
	if phase == 1 and room.world.hud.card_t > 0.0:      # first her name, then her first word, then the ring
		return
	if inside():
		_begin_phase()
	elif not rig.east:                   # somebody who has saved west of it by hand
		rig.east = true
		part.toast("a4_hint_east", UIKit.MUSTARD)
	elif clock >= 300 and not _must_wait():
		outside = true
		_begin_ring()

func _begin_phase() -> void:
	phase_t = 0
	openings = 0
	rig.east = false
	room.set_arena(ARENAS[phase].x, ARENAS[phase].y)
	match phase:
		1:
			part.toast("a4_hint_ring")
			says("a4_crane_ring")
			_begin_ring()
		2:
			part.second(room, self)
			_pause(40)
		_:
			if GameState.has_flag("a4_dark"):
				start_roll(180)
			else:
				_go("scene")
				part.lights_out(room, self)

func _phase_over() -> bool:
	return phase <= 2 and (b.hp <= _floor() or phase_t >= int(val("phase_max", 75.0) * 60.0))

func _end_phase() -> void:
	phase += 1
	GameState.set_flag("a4_ball_p%d" % phase)
	_hush(false)
	b.min_hp = 1
	if phase == 2:
		b.hp = _half()               # always, also when the clock ended phase 1
	room.set_arena(minf(ARENAS[phase - 1].x, nico().position.x - 60.0), ARENAS[phase].y)
	room.world.phase_beat()
	rig.east = true
	part.toast("a4_hint_east", UIKit.MUSTARD)
	if phase == 2:
		says("a4_crane_half")
	else:
		part.second_over(room, tuck)
	_go("away")

func _swing_away() -> void:
	var k := clampf(clock / 80.0, 0.0, 1.0)
	_put(at.move_toward(Vector2(ARENAS[phase].x + 170.0, 226), 5.0), lerpf(b.z, AWAY, k * k))
	if clock >= 80:
		_go("wait")

func _next() -> void:
	if outside:
		outside = false
		_go("wait")
		clock = 120
	elif _phase_over():
		_end_phase()
	elif phase == 2:
		_pause(24)
	else:
		_begin_ring()

# ---------------------------------------------------------------- the ring
func _begin_ring() -> void:
	var lock := maxi(int(val("lock", 54.0)), int(val("lock_min", 48.0)))
	var warn := int(val("follow", 54.0)) + lock
	var to: Node2D = part.cross_mark(room) if _by_herself() else nico()
	var from := Vector2(at.x, clampf(at.y, room.walk_top + 8.0, room.walk_bot - 8.0))
	if from.distance_to(to.position) > 110.0:
		from = to.position + (from - to.position).normalized() * 110.0
	ring = LaneHazard.ring(room, from, Vector2(val("rx", 36.0), val("ry", 15.0)), {"warn": [warn, warn], "lock": lock, "follow": to,
		"share": val("drop", 0.14), "skip": [b], "on_catch": _caught})
	part.sound(["chain_rise", "chain_rattle"], -8.0)
	_go("follow")

func _drop() -> void:
	if ring == null or not is_instance_valid(ring) or ring.over_now:
		ring = null
		_lift_off()
		return
	var left := ring.warn - ring.t
	if mode == "follow":
		if left <= ring.lock and (_must_wait() or (_by_herself() and not _on_cross(ring.position))):
			ring.t = ring.warn - ring.lock - 1        # the next tick would turn it red
		elif ring.hot():
			_go("red")
			part.sound(["chain_rise", "crate_fall"], -3.0)
			if not _by_herself():
				# never right under him: the shorter way out is always the one to the open side of the street
				var mid: float = (room.walk_top + room.walk_bot) * 0.5
				ring.position.y = nico().position.y + (-3.5 if nico().position.y < mid else 3.5)
				ring._entry.pos = ring.position
			if phase == 4 and _on_cross(ring.position):
				last = true
				ring.position = CROSS
				ring._entry.pos = CROSS
				nico().min_hp = 1                      # the last one cannot cost him the fight
	if mode == "red" or phase >= 3:          # in the dark they leave him alone as long as a ring is on the ground at all
		_hush(true)
	if mode == "red":
		if left > FALL and nico().state in ["hurt", "knockdown", "getup", "dizzy"]:
			ring.t -= 1                      # nobody has to get up under it
	var h := HIGH + 5.0 * sin(clock * 0.12)
	if mode == "red":
		h += minf(clock, 20) * 0.6
		if left <= FALL:
			var k := 1.0 - clampf(float(left) / FALL, 0.0, 1.0)
			h *= 1.0 - k * k
	_put(at.move_toward(ring.position, 5.0 if mode == "follow" else 11.0), h)
	if mode == "red" and left <= 0 and ring.t > ring.warn:
		_land()

func _land() -> void:
	at = ring.position
	ring = null
	_hush(false)
	_thud(at)
	if last:
		_through_the_wheel()
		return
	if rolling:
		_string_hit(at.x)
	_open(int(val("stuck", 192.0)) if not outside else 40)
	if not said.has("a4_crane_first") and not outside:
		part.toast("a4_hint_stuck")
		says("a4_crane_first")

func _thud(where: Vector2) -> void:
	part.sound(["ball_thud", "slam"])
	room.shake(6)
	room.do_hitstop(3)
	room.spawn_fx("dust", where, 0.0)
	room.spawn_fx("shockwave", where, 0.0)
	room.spawn_debris("debris_wood", where + Vector2(0, -8))

## Somebody has been caught. The men of the Front Desk lose more than Nico does: the lane is the better answer to a queue.
func _caught(a: Actor) -> void:
	if a == nico():
		says("a4_crane_caught")
		return
	a.hp = maxi(0, a.hp - int(a.max_hp * val("men", 0.3)))
	if a == tuck and not said.has("a4_tuck_swept"):
		said["a4_tuck_swept"] = true
		later.append([50, func(): part.from_the_floor(room, tuck, "a4_tuck_swept")])

# ---------------------------------------------------------------- it sticks: now
## The ball can be hit for `ticks`. One opening costs it a quarter of its health at most, so everybody sees two in a phase.
func _open(ticks: int) -> void:
	_go("stuck")
	hits = 0
	capped = -1
	open_t = ticks
	if phase >= 3:
		b.hp = b.max_hp
	b.min_hp = b.hp if outside else maxi(_floor(), b.hp - int(ceil(b.max_hp * val("cap", 0.25))))
	_put(at, 0.0)

func _stuck() -> void:
	_put(at, 0.0)
	if phase == 3:
		_hush(clock < 40)            # in the dark the first moment of an opening belongs to him
	if hits > 0 and b.hp <= b.min_hp and capped < 0:
		capped = clock
	if clock >= open_t or (capped >= 0 and clock >= capped + 26):
		_lift_off()

func _lift_off() -> void:
	if hits > 0:
		openings += 1
		if phase == 1 and openings <= 2:
			says("a4_crane_hit_%d" % openings)
		if rolling:
			_bring_forward()
	hits = 0
	part.sound(["chain_rattle", "weapon_hit_chain"], -6.0)
	_go("lift")

func _lift() -> void:
	var n := maxf(1.0, val("lift", 60.0))
	var k := clampf(clock / n, 0.0, 1.0)
	_put(at, maxf(b.z, HIGH * k * k * (3.0 - 2.0 * k)))
	if clock >= n:
		_next()

# ---------------------------------------------------------------- the sweep
## A short pause, then the next pass; the first one of a pair, unless `again`.
func _pause(ticks: int, again: bool = false) -> void:
	back = again
	rest_t = ticks
	_go("rest")

func _rest() -> void:
	_put(at, move_toward(b.z, 150.0, 5.0))
	if clock >= rest_t and not _must_wait():
		_mark_lane()

func _mark_lane() -> void:
	var p := nico().position
	if back:
		way = -way
	else:
		way = 1 if sweeps % 2 == 0 else -1
		sweeps += 1
	lane = clampf(p.y, room.walk_top + 14.0, room.walk_bot - 14.0)
	var x0 := maxf(room.arena.x, room.cam_left() - 10.0)
	var x1 := minf(room.arena.y, room.cam_right() + 10.0)
	if back:
		# a good arm's length past him it swings up into the rail and stays there
		jam_x = _free_x(clampf(p.x + way * 120.0, room.arena.x + 60.0, room.arena.y - 60.0))
		if way > 0:
			x1 = jam_x + 12.0
		else:
			x0 = jam_x - 12.0
	strip = LaneHazard.strip(room, Rect2(x0, lane - 12.0, maxf(x1 - x0, 60.0), 24.0), {"warn": val("sweep_warn", 70.0), "lock": 9999,
		"front": val("sweep_speed", 420.0), "arrow": Vector2(way, 0), "share": val("sweep", 0.1), "skip": [b], "on_catch": _caught})
	if not said.has("sweep"):
		said["sweep"] = true
		part.toast("a4_hint_sweep")
	part.sound(["chain_rattle", "weapon_hit_chain"], -2.0)
	_go("aim")

## Where the rail is free: not behind a bench or the bell.
func _free_x(x: float) -> float:
	for pr in room.props:
		if is_instance_valid(pr) and pr.position.y < 246.0 and absf(pr.position.x - x) < 44.0:
			return pr.position.x + (46.0 if x >= pr.position.x else -46.0)
	return x

func _sweep() -> void:
	if strip == null or not is_instance_valid(strip) or strip.over_now:
		strip = null
		_hush(false)
		_line_over()
		_pause(26, true)                 # and back again
		return
	_hush(true)
	_line_up()
	var start := strip.position.x - strip.half.x if way > 0 else strip.position.x + strip.half.x
	if mode == "aim":
		if nico().state in ["knockdown", "getup"] and strip.t < strip.warn:
			strip.t -= 1                 # nobody has to get up in front of it
		_put(at.move_toward(Vector2(start - way * 34.0, lane), 14.0), move_toward(b.z, 46.0, 5.0))
		if strip.t > strip.warn:
			front_was = strip.front_x()
			part.sound(["ball_thud", "weapon_swing"], -7.0)
			_go("cross")
		return
	var x := strip.front_x()
	var p := nico()
	if (x - p.position.x) * way >= 0.0 and (front_was - p.position.x) * way < 0.0 and p.z > strip.jump and absf(p.position.y - lane) <= strip.half.y \
			and not p.state in ["hurt", "knockdown"]:
		says("a4_crane_jump")
	front_was = x
	_put(Vector2(x, lane), 6.0)
	if back and (x - jam_x) * way >= 0.0:
		strip.cancel()
		strip = null
		_hush(false)
		_line_over()
		_go("swing")

## "A straight line, gentlemen. Straighter." Whoever stands near him goes on standing in his old lane, however red it is.
func _line_up() -> void:
	for a in _men():
		if a.entering or absf(a.position.x - nico().position.x) > 280.0 or not a.state in ["idle", "walk", "run", "guard"]:
			continue
		if not a in queue:
			queue.append(a)
		a.hold = true
		a.vel = Vector2.ZERO
		a.scripted_anim = "walk" if absf(a.position.y - lane) > 2.0 else ""
		a.position.y = move_toward(a.position.y, lane, 0.9)

func _line_over() -> void:
	for a in queue:
		if is_instance_valid(a):
			a.hold = false
			a.scripted_anim = ""
	queue.clear()

func _into_the_rail() -> void:
	var k := clampf(clock / 12.0, 0.0, 1.0)
	_put(Vector2(jam_x, lerpf(lane, RAIL_Y, k)), 6.0 + 26.0 * sin(k * PI))
	if clock < 12:
		return
	_put(Vector2(jam_x, RAIL_Y), 0.0)
	_thud(at)
	Audio.sfx("metal_clang", -2.0)
	says("a4_crane_jam")
	_open(int(val("jam", 180.0)))

## Tuck and the things of phase 2 that wait for something to happen.
func _watch() -> void:
	if phase == 2 and not said.has("a4_crane_play") and Content.weapon(nico().held).get("family", "") == "throwable":
		said["a4_crane_play"] = true
		part.play_ball(room)
	if tuck == null and phase == 2:
		for a in room.actors:
			if a is Enemy and a.named == "Mr. Tuck":
				tuck = a
	if tuck == null or not is_instance_valid(tuck):
		return
	if not said.has("a4_tuck_line") and not tuck.dead and not tuck.entering and room.on_screen(tuck, 24.0) and not red():
		said["a4_tuck_line"] = true
		part.bubbles(room, "a4_tuck_line", {"tuck": tuck})
	if tuck.dead and tuck.state == "dead" and tuck.state_t > 40 and not GameState.has_flag("a4_dark"):
		tuck.state_t = 40            # flat on his back, hat on his chest: he stays until the lamps go out

# ---------------------------------------------------------------- the roll call
func rows(n: int) -> Array:
	return Content.bubbles.get("a4_roll_%d" % n, [])

static func lamp_on(n: int) -> bool:
	return GameState.has_flag("a4_lamp%d" % n)

## The row of addresses begins, or goes on after a defeat: strings that are lit stay lit.
func start_roll(ticks: int) -> void:
	phase = 3
	next = 1
	out = 0
	for n in range(1, 13):
		if lamp_on(n):
			next = n + 1
	if next > 12:                    # he went down under the gold cross: straight back to it
		part.all_lit(room)
		last_stand()
		return
	for n in range(1, next):
		if not lamp_on(n):
			out = n
			out_t = ticks
	step = "wait"
	roll_t = ticks
	since = 9999
	rolling = true
	part.bulbs()
	_begin_ring()

func _roll() -> void:
	since += 1
	if out > 0:
		out_t -= 1
	if step != "wait" or out == 0 or roll_t > 30:       # the pause goes on while a string is dark, the next address does not come
		roll_t -= 1
	match step:
		"wait":
			if out > 0:
				if out_t <= 0:
					_say_again()
			elif roll_t <= 0:
				if next <= 11:
					step = "number"
					roll_t = 72
					part.words_at(next, str(rows(next)[0][0]), str(rows(next)[0][1]), 1.2)
					part.sound(["radio_static", "ui_open"], -12.0)
				elif lines.is_empty() and later.is_empty():
					_eleven()
		"number":
			if roll_t <= 0:
				step = "answer"
				barked = false
				spared = false
				since = 0
				roll_t = _speak(next, rows(next)[1], 2.4)
				part.lamp(room, next, true)
		"answer":
			if roll_t > 0:
				return
			if rows(next).size() > 2 and not barked:
				barked = true
				part.words_at(next, str(rows(next)[2][0]), str(rows(next)[2][1]), 0.9)
				Audio.sfx("dog_bark", -6.0)
				roll_t = 54
				return
			_what_comes_of(next)
			next += 1
			step = "wait"
			roll_t = maxi(6, int(num("ng", "address", 480.0) if ng() else val("address", 360.0)) - 72 - since)
			if sooner:
				_bring_forward()
			if next > 11:
				roll_t = 30
		"again":
			if roll_t <= 0:
				step = "wait"
				roll_t = maxi(held_t, 30)

func _speak(n: int, r: Array, least: float) -> int:
	var secs := clampf(Act4Part.reading(str(r[1])), least, 4.6)
	part.words_at(n, str(r[0]), str(r[1]), secs)
	return int(secs * 60.0)

## An opening in which he hit the ball brings the next address forward, but never sooner than 150 ticks after the last string.
func _bring_forward() -> void:
	sooner = step != "wait"
	if not sooner:
		roll_t = mini(roll_t, maxi(0, int(val("address_min", 150.0)) - since))

## What an answer brings along: her opinion a second later, supper, trouble from the west, a wrench.
func _what_comes_of(n: int) -> void:
	if n in [1, 4, 8]:
		later.append([60, func():
			part.her_pose("lamps" if n == 4 else "lever")
			says("a4_crane_at_%d" % n)])
	match n:
		4: part.gift(room, "meatloaf")
		5: room.start_wave("w2")
		8: part.gift(room, "wrench")

## A ball that comes down under a lit string puts it out.
func _string_hit(x: float) -> void:
	var n := int(ceil((rig.STRING_EAST - x) / rig.STRING_W))
	if n < 1 or n > 12 or out > 0 or spared or not lamp_on(n):
		return
	spared = true
	out = n
	out_t = int(val("again", 150.0))
	part.lamp(room, n, false)
	room.spawn_debris("debris_glass", Vector2(x, 160))
	lines.append(Content.bubbles["a4_crane_out"][outs % 3])
	outs += 1

func _say_again() -> void:
	held_t = roll_t
	step = "again"
	roll_t = _speak(out, Content.bubbles["a4_again_%d" % out][0], 1.7)
	part.lamp(room, out, true)
	out = 0

func _eleven() -> void:
	rolling = false
	if ring != null and is_instance_valid(ring):
		ring.cancel()
	ring = null
	_hush(true)
	_go("still")
	part.eleven(room, self)

## The men from the Front Desk stand and listen, one of them with his cap in his hand. They do not work past midnight: from now on
## they are bystanders, nobody hits them and they hit nobody.
func _listen() -> void:
	for a in _men():
		if a.state in ["idle", "walk", "run", "guard", "attack"] and a.z <= 0.0:
			a.pending_attack = ""
			a._release_token()
			a.team = Actor.TEAM_NEUTRAL
			a.set_state("idle")
			audience.append(a)
	for a in audience:
		if is_instance_valid(a) and not a.dead:
			a.hold = true
			a.vel = Vector2.ZERO
			a.scripted_anim = "cap_off" if a == audience[0] and a.has_pose("cap_off") else ("stand" if a.has_pose("stand") else "")

# ---------------------------------------------------------------- the gold cross
func last_stand() -> void:
	phase = 4
	cross_t = 0
	rig.cross = true
	part.toast("a4_hint_cross", UIKit.MUSTARD)
	_go("lift")

func _last_stand() -> void:
	if last:
		return
	cross_t += 1
	if cross_t == int(val("call", 8.0) * 60.0) and not _on_cross(nico().position):
		part.from_the_wheel(room, "a4_crane_stand")
	if _by_herself() and mode == "follow" and ring != null:
		ring.follow = part.cross_mark(room)

## Whoever does not see the cross, or cannot get there: after a while she aims at the wheel by herself.
func _by_herself() -> bool:
	return phase == 4 and cross_t >= int(val("alone", 25.0) * 60.0)

func _on_cross(p: Vector2) -> bool:
	var d := p - CROSS
	return pow(d.x / 40.0, 2.0) + pow(d.y / 18.0, 2.0) <= 1.0

## The ball goes between the spokes. That is the end of it: crane.gd winds it in (beaten_georgina).
func _through_the_wheel() -> void:
	nico().min_hp = 0
	rig.cross = false
	room.token_cap = -1
	_go("scene")
	b.min_hp = 0
	b.hp = 0
	b._begin_death()
