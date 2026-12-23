extends BtGuest
## Birdie Strand, the tin crown of 1951 (docs/after_hours/2_bigtop.md 8.8). Two tricks:
##
##   CATCH!   her game with the barrels from the carousel (act4/boss_birdie.gd), without pairs: PUNCH or KICK in time sends it back, GUARD
##            catches it, out of the lane is an answer too. The fifth return lands on her foot.
##   piano    at two thirds and at one third of her health she fetches the upright from the bandstand, with Walter on it, still playing, and
##            carries it after Nico. The number over it counts his blows down; at 0 she sets it down like a cake. Too slow, or too long too
##            near without a blow, and she lets go. It rolls home by itself.
##
## While she carries she cannot be beaten: what hits her then is caught by her armor, and only was_hit() lets anybody tap out.

const Barrel := preload("res://scripts/act4/rally_barrel.gd")
const HOP := 165.0
const SOON := 22                     # ticks a barrel takes at least, however near he stands: time to see it and to hit it
const REST := {"otto_slam": 48, "e_heavy_punch": 26, "e_grab": 34}
const LEAST := [0.5, 0.18]           # her health waits here until the first, the second piano has been played
const FETCH := Vector2(424, 240)     # where she stands to take it down from the bandstand

var barrel: Barrel
var lane: LaneHazard
var ring: LaneHazard
var piano: Upright
var pianos := 0
var sent := 0
var thrown := false
var left := 0                        # blows until she sets it down
var quiet := 0                       # ticks since the last of them
var carries := false
var took := 0                        # blows in a row
var took_at := 0
var shrug_from := 300
var fed_up := false
var last := ""
var count := {}

func setup() -> void:
	super()
	words = "bt_birdie"
	b.guard_chance = 0.12
	b.kb_scale = 0.45
	b.half_w = 12.0
	b.keep = 60.0
	if visit < 0:
		SpriteLib.character("walter")    # unpacked now, not in the middle of the fight

func begin() -> void:
	super()
	b.damaged.connect(_struck)
	_barrels_rest(true)

func due() -> int:
	return int(tn("catch", "every", 420.0) * (0.5 if tricks == 0 else 1.0) * pace)

func moves() -> Array:
	return [["e_heavy_punch", 3.0, 0, 45], ["otto_slam", 2.0, 0, 110], ["e_grab", 1.0, 0, 40]]

## The barrels of the evening are hers until she is out.
func _barrels_rest(on: bool) -> void:
	var r: BtRule = tent.rule("barrels")
	if r != null:
		r.resting = on

func tap_out() -> void:
	_barrels_rest(false)
	super()

func _piano_due() -> bool:
	var at: Array = tent.own().lists.piano_at
	return visit < 0 and pianos < at.size() and frac() <= float(at[pianos]) + 0.005

func _mark() -> int:
	var least := super()
	return maxi(least, int(b.max_hp * LEAST[pianos])) if visit < 0 and pianos < LEAST.size() else least

func tick() -> bool:
	if not trick_on and not out and _piano_due():
		clock = mini(clock, 20)
	if b.state == "attack" and b.atk_id != last:
		last = b.atk_id
		if last == "otto_slam":
			_now_and_then("birdie_clap")
		elif last == "e_grab":
			_now_and_then("birdie_hug")
	elif b.state != "attack":
		last = ""
	return super()

func update() -> void:
	super()
	if fed_up and b.tired <= 0:
		fed_up = false
		b.facing = 1 if nico().position.x >= b.position.x else -1
		b._launch_attack("otto_slam")

func attack_over(what: String) -> void:
	b.tired = int(REST.get(what, 0))

## Nobody boxes a woman who lifts pianos into a corner: after five blows in a row she shrugs them off with a clap.
func was_hit(attacker: Actor, d: Dictionary) -> void:
	if not trick_on:
		took = took + 1 if t - took_at < 150 else 1
		took_at = t
		if took >= int(num("birdie", "shrug_after", 5.0)) and t >= shrug_from:
			took = 0
			shrug_from = t + int(num("birdie", "shrug_every", 540.0))
			fed_up = true
	super(attacker, d)

func throw(what: String) -> bool:
	if what != "birdie_toss":
		return false
	thrown = true
	return true

func clear() -> void:
	super()
	away(lane)
	away(ring)
	lane = null
	ring = null
	if is_instance_valid(barrel) and not barrel.done:
		barrel.smash()
	barrel = null
	carries = false
	if is_instance_valid(piano):
		piano.go_home()                  # it needs nobody for that; when the try is over it is gone by itself
	piano = null
	if is_instance_valid(b):
		b.led = Vector2.ZERO
		b.overhead = 0.0
		if b.state == "attack" and b.atk_id in ["birdie_toss", "birdie_carry"]:
			b.set_state("idle")

func trick() -> void:
	if _piano_due():
		await _carry()
	else:
		await _catch()

## The first time, the third, the fifth: a joke that comes every time is none.
func _now_and_then(row: String, i: int = 0) -> void:
	count[row] = int(count.get(row, 0)) + 1
	if count[row] % 2 == 1:
		line(row, i)

# ---------------------------------------------------------------- CATCH!
func _catch() -> void:
	act = "off"
	firm = true
	sent = 0
	if int(show.stars.get("rally", 0)) < int(tn("catch", "returns", 5.0)):
		show.stars.erase("rally")        # five in ONE game
	if not await _hop():
		return
	var half := tn("barrels", "lane", 14.0)
	var y := clampf(nico().position.y, room.walk_top + half, room.walk_bot - half - 4.0)
	barrel = Barrel.new()
	barrel.place(room, Vector2(b.position.x - b.facing * 46.0, room.walk_bot + 22.0))
	barrel.roll(b.position + Vector2(b.facing * 12.0, 3.0), 38)
	Audio.sfx("barrel_roll", -3.0)
	if tricks == 1:
		room.call_from(Vector2(b.position.x - b.facing * 50.0, room.walk_bot + 4.0), str(Content.bubbles.birdie_barrel[0][1]), 1.2)
	for i in 38:
		if not await ticks(1):
			return
		_into_lane(y)
	barrel.hold(b)
	Audio.sfx("grab")
	if absf(nico().position.x - b.position.x) < 110.0 and not await _hop():      # he has come after her: with him under her nose it is no game
		return
	y = clampf(nico().position.y, room.walk_top + half, room.walk_bot - half - 4.0)
	lane = LaneHazard.strip(room, Rect2(edge(-1), y - half, edge(1) - edge(-1), half * 2.0), {"warn": pair("barrels", "warn"), "act": "mark",
			"active": 1 << 20, "look": "gold", "arrow": Vector2(b.facing, 0), "warn_sfx": "tell_heavy"})
	line("birdie_toss")
	tent.hint_once("bt_hint_7")
	var wind := lane.warn
	var speed := 150.0
	var need := 1 if visit >= 0 else int(tn("catch", "returns", 5.0))
	while true:
		if not await _throw(wind, y):
			return
		var how := await _to_him(y, speed)
		if how == "over":
			return
		if how != "sent":
			away(lane)
			_now_and_then("birdie_missed" if how == "hit" else "birdie_dodged")
			await ticks(30)
			return
		barrel.fly(1 if b.position.x > barrel.position.x else -1, y, speed * 1.4)
		if not await _to_her(y):
			return
		if sent >= need:
			break
		barrel.hold(b)
		Audio.sfx("grab")
		line("birdie_back_%d" % (1 + (sent - 1) % 2))
		if sent >= 2 and absf(nico().position.x - b.position.x) < 90.0 and not await _hop():       # a game of catch needs room
			return
		speed *= tn("tuna", "gain", 1.15)
		wind = 14
	await _my_foot()

## Off to a good distance: a big jump for a big woman.
func _hop() -> bool:
	var p := nico().position
	var best := b.position.x
	var least := INF
	for x in range(int(edge(-1)) + 30, int(edge(1)) - 29, 10):
		var miles := absf(x - b.position.x) + maxf(0.0, HOP - absf(x - p.x)) * 8.0
		if miles < least:
			least = miles
			best = float(x)
	var from := b.position
	var to := Vector2(best, clampf(p.y, room.walk_top + 14.0, room.walk_bot - 18.0))
	b.set_state("idle")
	b.vel = Vector2.ZERO
	b.facing = 1 if p.x > to.x else -1
	if absf(to.x - from.x) < 24.0:
		return not over()
	b.scripted_anim = "jump"
	b.invuln = 60
	Audio.sfx("jump", -3.0)
	var time := clampi(int(absf(to.x - from.x) / 4.6), 24, 52)
	for i in time:
		if not await ticks(1):
			return false
		var u := (i + 1.0) / time
		b.position = from.lerp(to, u)
		b.vz = 0.0
		b.z = 4.0 * (18.0 + time * 0.5) * u * (1.0 - u)
	b.z = 0.0
	b.vz = 0.0
	b.invuln = 0
	b.scripted_anim = ""
	room.shake(3)
	room.spawn_fx("land_dust", b.position, 0.0)
	Audio.sfx("slam", -8.0)
	return true

func _into_lane(y: float) -> void:
	b.position.y = move_toward(b.position.y, y, 1.6)
	b.facing = 1 if nico().position.x >= b.position.x else -1

## The wind-up stands on its last picture until the warning is over.
func _throw(wind: int, y: float) -> bool:
	thrown = false
	var go := wind
	while not thrown:
		if not await ticks(1):
			return false
		go -= 1
		_into_lane(y)
		if b.state != "attack" or b.atk_id != "birdie_toss":
			b.scripted_anim = ""
			b.start_attack("birdie_toss")
			b.atk_t = maxi(0, int(b.atk.startup) - maxi(go, 1))
		if go > 0:
			b.atk_t = mini(b.atk_t, int(b.atk.startup) - 1)
	return true

## Down the lane to Nico: "sent" back, he is "hit", it is "past" him, or the fight is "over".
func _to_him(y: float, speed: float) -> String:
	var p := nico()
	var half := tn("barrels", "lane", 14.0)
	barrel.fly(b.facing, y, speed)
	lane.arrow = Vector2(b.facing, 0)
	var n := 0
	while true:
		if not await ticks(1):
			return "over"
		n += 1
		var ahead := (p.position.x - barrel.position.x) * barrel.dir
		var touch := p.half_w + 9.0
		barrel.speed = clampf((ahead - touch) / maxi(SOON - n, 1) * 60.0, 0.0, speed) if n < SOON else speed
		if ahead < -60.0 or barrel.position.x < edge(-1) or barrel.position.x > edge(1):
			barrel.smash()
			return "past"
		if absf(p.position.y - y) > half + (8.0 if p.state == "guard" else 2.0) or ahead < -14.0 or not p.is_hittable():
			continue
		var time := maxf((ahead - touch) / speed * 60.0, SOON - n)
		if p.state == "guard" and ahead < touch + 14.0:
			_sent_one()
			Audio.sfx("grab")
			barrel.hold(p)
			p.invuln = maxi(p.invuln, 18)
			p.vel = Vector2.ZERO
			p.set_state("throw")
			for i in 9:
				if not await ticks(1):
					return "over"
			Audio.sfx("throw")
			return "sent"
		# the first one takes almost any blow, the fifth wants one that is meant
		var early := int(p.atk.get("startup", 4)) + int(p.atk.get("active", 3)) + 2 - sent * 2
		if p.state == "attack" and p.z < 14.0 and time <= tn("returns", "window", 14.0) - sent and p.atk_t <= maxi(early, 2):
			_sent_one()
			Audio.sfx("weapon_hit_blunt", 2.0)
			room.do_hitstop(4)
			room.impulse(Vector2(-barrel.dir, 0), 1.6)
			return "sent"
		if n >= SOON and ahead <= touch and p.z < 20.0:
			var way: int = barrel.dir
			barrel.smash()
			hit_nico(tn("barrels", "hit", 0.08), way, {"sfx": "weapon_hit_blunt", "unblockable": true}, room.hazard_actor)
			return "hit"
	return "over"

func _sent_one() -> void:
	sent += 1
	nico().facing = -barrel.dir
	room.big_word(str(sent), Vector2(barrel.position.x, barrel.position.y - 92.0), 0.95, Color(1.0, 0.86, 0.32), 34)
	room.spawn_fx("hit_heavy", Vector2(barrel.position.x, barrel.position.y - barrel.z - 8.0), 0.0)
	if visit < 0:
		show.count("rally")
	show.small("return")
	show.air("rally" if sent > 1 else "return")

func _to_her(y: float) -> bool:
	while (b.position.x - barrel.position.x) * barrel.dir > b.half_w + 6.0:
		if not await ticks(1):
			return false
		_into_lane(y)
	return true

func _my_foot() -> void:
	var dir: int = barrel.dir
	barrel.smash()
	away(lane)
	b.set_state("idle")
	show.answer("birdie")
	crowd()
	cost(b, tn("catch", "foot", 0.14), dir, {"knockdown": false, "kb": 0, "sfx": "weapon_hit_blunt", "hitstop": 7, "shake": 4})
	if over():
		return
	line("birdie_sit", 0)
	if not await open_for(60, "sit"):
		return
	line("birdie_sit", 1)
	await open_for(int(tn("catch", "sit", 150.0)) - 60, "sit")

# ---------------------------------------------------------------- the piano
func _carry() -> void:
	safe = true
	b.heavy = true
	spot = FETCH
	gait = 210.0
	act = "go"
	if not await when(arrived, 200) and over():
		return
	act = "off"
	b.set_state("idle")
	b.vel = Vector2.ZERO
	b.facing = 1 if nico().position.x >= b.position.x else -1
	tell(0)
	Audio.sfx("grab")
	pianos += 1
	piano = Upright.take(room, b)
	var lift := int(tn("piano", "lift", 50.0))
	for i in lift:
		if not await ticks(1):
			return
		b.scripted_anim = "hold"
		piano.lift_off((i + 1.0) / lift)
		if i == lift - 12:
			_walter(1)
	b.overhead = 74.0
	left = int(tn("piano", "blows", 6.0))
	piano.number = left
	quiet = 0
	carries = true
	safe = false
	b.invuln = 0
	firm = true
	tent.hint_once("bt_hint_7b")
	show.air("trick")
	var near := 0
	for i in int(tn("piano", "carry", 420.0)):
		_after_nico()
		if not await ticks(1):
			return
		quiet += 1
		if left <= 0:
			await _like_a_cake()
			return
		var close := absf(nico().position.x - b.position.x) < tn("piano", "near", 40.0) and absf(nico().position.y - b.position.y) < 24.0
		near = near + 1 if close and quiet > 30 else 0       # whoever hits her keeps her busy, whoever only stands there does not
		if near >= int(tn("piano", "near_ticks", 60.0)):
			break
	await _lets_go()

## Both arms are full: she walks, and that is all. An attack that never comes is what makes her armor.
func _after_nico() -> void:
	if b.state != "attack" or b.atk_id != "birdie_carry":
		b.start_attack("birdie_carry", {"anim": "hold", "startup": 1 << 20, "active": 1, "recovery": 1, "power": 0, "armor": [0, 1 << 20]})
	var to := nico().position - b.position
	b.facing = 1 if to.x >= 0.0 else -1
	if absf(to.x) < 28.0 and absf(to.y) < 5.0:
		b.led = Vector2.ZERO
		b.vel = Vector2.ZERO
	else:
		b.led = to.normalized() * tn("piano", "speed", 46.0)
	b.scripted_anim = "hold"
	piano.sway = sin(t * 0.13) * (0.05 if b.led != Vector2.ZERO else 0.02)

func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	return super(attacker, d, raw * 0.5 if carries else raw)

func _struck(_who: Actor, _n: int) -> void:
	if carries and left > 0:
		left -= 1
		quiet = 0
		if is_instance_valid(piano):
			piano.number = left
			piano.jolt = 10
		Audio.sfx("piano_run", -14.0, 0.2)

func _arms_free() -> void:
	carries = false
	b.led = Vector2.ZERO
	b.vel = Vector2.ZERO
	b.overhead = 0.0
	b.set_state("idle")
	piano.number = 0
	piano.sway = 0.0

func _like_a_cake() -> void:
	_arms_free()
	act = "off"
	safe = true
	b.scripted_anim = "offer"
	tell(2)
	var side := -1.0 if nico().position.x >= b.position.x else 1.0       # not onto his feet
	if absf(b.position.x + side * 40.0 - 640.0) > 270.0:
		side = -side
	piano.put_down(Vector2(b.position.x + side * 36.0, b.position.y - 4.0), 34)
	if not await ticks(36):
		return
	Audio.sfx("piano_run", -4.0, 0.0)
	show.count("gentle")
	show.answer("birdie")
	crowd()
	safe = false
	b.invuln = 0
	look = int(side)
	if not await open_for(24, "lean_on"):
		return
	_walter(3)
	if not await open_for(int(tn("piano", "open", 180.0)) - 24, "lean_on"):
		return
	piano.go_home()

func _lets_go() -> void:
	var r: Array = tent.own().lists.piano_r
	var p := nico().position
	var at := Vector2(clampf(p.x, edge(-1) + 40.0, edge(1) - 40.0), clampf(p.y, room.walk_top + 20.0, room.walk_bot - 20.0))
	ring = LaneHazard.ring(room, at, Vector2(float(r[0]), float(r[1])), {"warn": int(tn("piano", "warn", 72.0)), "lock": int(tn("piano", "red", 48.0)),
			"act": "launch", "share": tn("piano", "hit", 0.13), "skip": [b], "warn_sfx": "tell_break"})
	_arms_free()
	act = "off"
	b.scripted_anim = "throw"
	piano.fly(at, ring.warn)
	for i in ring.warn:
		if not await ticks(1):
			return
		if i == 20:
			b.scripted_anim = "cower"
	Audio.sfx("piano_drop", 0.0, 0.0)
	Audio.sfx("slam", 2.0)
	room.big_word("BOOM!", at + Vector2(0, -104), 1.0)
	room.shake(8)
	room.spawn_fx("shockwave", at, 0.0)
	for i in 4:
		room.spawn_fx("dust", at + Vector2(i * 26.0 - 39.0, 4), 0.0)
	crowd()
	if not await ticks(26):
		return
	_walter(4)
	if not await open_for(50, "cower"):
		return
	piano.go_home()

## Row i of the bubbles, said by the man at the keys, wherever he is just now.
func _walter(i: int) -> void:
	if is_instance_valid(piano) and is_instance_valid(piano.walter):
		room.call_out(piano.walter, Story.format_text(str(Content.bubbles[words][i][1])), 2.0)

## The upright on its board with casters, Walter on his stool, playing whatever happens. It carries him with it, counts the blows, and when
## it is told to go home it does that by itself. The painted one on the bandstand is not to be seen meanwhile. A try that is over takes
## it along.
class Upright extends Node2D:
	const HOME := Vector2(403, 214)      # .. and so high on the bandstand:
	const FLOOR := 62.0
	const KEYS := Vector2(8, 0)          # the piano on its board, and the man beside it
	const MAN := Vector2(-15, -0.5)
	var room: Room
	var who: Actor
	var walter: NPC
	var up := 0.0
	var number := 0:
		set(v):
			number = v
			queue_redraw()
	var sway := 0.0
	var jolt := 0
	var mode := "lift"                   # lift, held, down, fly, stand, home
	var from := Vector3.ZERO
	var to := Vector2.ZERO
	var t := 0
	var time := 1
	var run := 0
	var bare: Array = []

	static func take(r: Room, by: Actor) -> Upright:
		var u := Upright.new()
		u.room = r
		u.who = by
		u.run = After.parts.bigtop.run
		u.position = HOME
		u.up = FLOOR
		u.walter = r.spawn_npc("bt_walter", "walter", HOME, {"talk": false, "mode": "idle", "facing": 1})
		u.walter.set_meta("scripted_freeze", true)
		u.walter.frozen = true
		u.walter.no_shadow = true
		u.walter.scripted_anim = "play"
		r.add_thing(u)
		u._bandstand(false)
		u._follow()
		Audio.music_speed(0.97)
		return u

	func lift_off(k: float) -> void:
		var e := k * k * (3.0 - 2.0 * k)
		position = HOME.lerp(who.position + Vector2(0, 1), e)
		up = lerpf(FLOOR, _hands(), e) + 14.0 * sin(PI * e)
		if k >= 1.0:
			mode = "held"
		_follow()

	func _hands() -> float:
		return who.height * 0.98

	func _go(m: String, goal: Vector2, ticks: int) -> void:
		mode = m
		from = Vector3(position.x, position.y, up)
		to = goal
		time = maxi(ticks, 1)
		t = 0

	func put_down(at: Vector2, ticks: int) -> void:
		_go("down", at, ticks)

	func fly(at: Vector2, ticks: int) -> void:
		_go("fly", at + Vector2(0, 1), ticks)

	func go_home() -> void:
		if mode == "home":
			return
		number = 0
		sway = 0.0
		Audio.sfx("piano_run", -6.0, 0.0)
		_go("home", HOME, int(After.parts.bigtop.num("piano", "home", 120.0)))

	func tick() -> void:
		if After.parts.bigtop.run != run or not is_instance_valid(walter):
			gone()
			return
		t += 1
		var u := clampf(float(t) / time, 0.0, 1.0)
		match mode:
			"held":
				position = who.position + Vector2(0, 1)
				up = _hands() + who.z
			"down":
				var e := u * u * (3.0 - 2.0 * u)
				position = Vector2(from.x, from.y).lerp(to, e)
				up = lerpf(from.z, 0.0, e)
				if u >= 1.0:
					mode = "stand"
			"fly":                               # up, a long moment in which everybody can see where it will come down, and down
				var e := clampf((u - 0.12) / 0.88, 0.0, 1.0)
				position = Vector2(from.x, from.y).lerp(to, minf(e * 1.35, 1.0))
				up = lerpf(from.z, 0.0, e * e * e) + 4.0 * 34.0 * e * (1.0 - e)
				sway = sin(t * 0.35) * 0.09 * (1.0 - e)
				if u >= 1.0:
					mode = "stand"
					sway = 0.0
					jolt = 24
			"home":
				var roll := clampf(u / 0.8, 0.0, 1.0)
				position = Vector2(from.x, from.y).lerp(to, roll * roll * (3.0 - 2.0 * roll))
				var climb := clampf((u - 0.8) / 0.2, 0.0, 1.0)
				up = lerpf(from.z, 0.0, minf(u * 5.0, 1.0)) + FLOOR * climb + 12.0 * sin(PI * climb)
				if u >= 1.0:
					gone()
					return
		_follow()

	func _follow() -> void:
		if jolt > 0:
			jolt -= 1
		var hop := absf(sin(jolt * 0.9)) * minf(jolt, 10) * 0.35
		walter.position = position + Vector2(MAN.x, MAN.y).rotated(0.0)
		walter.z = up + 2.0 + hop - MAN.x * sin(sway)
		walter.vz = 0.0
		walter.lean = sway
		walter.facing = 1
		queue_redraw()

	func gone() -> void:
		if is_instance_valid(room):
			room.remove_thing(self)

	func _exit_tree() -> void:
		Audio.music_speed(1.0)
		_bandstand(true)
		if is_instance_valid(walter) and is_instance_valid(room):
			room.remove_npc(walter)

	## The painted Walter and his piano leave a bare place on the bandstand: the same wall, taken from where nothing stands before it.
	## Rows: [from x, to x, turned round, where it goes].
	func _bandstand(there: bool) -> void:
		for s in bare:
			if is_instance_valid(s):
				s.queue_free()
		bare.clear()
		if not is_instance_valid(room) or room.vis == null or room.vis.life == null:
			return
		for r in room.vis.life.reels:
			if r.name == "an_walter" and is_instance_valid(r.spr):
				r.spr.visible = there
		if there or room.vis.layers.is_empty() or room.vis.layers[0].node.get_child_count() == 0:
			return
		var base: Sprite2D = room.vis.layers[0].node.get_child(0)
		var k := base.scale.x
		for row in [[349.0, 368.5, true, 368.5], [428.6, 448.3, false, 388.6], [428.6, 448.3, true, 408.3]]:
			var s := Sprite2D.new()
			s.texture = base.texture
			s.centered = false
			s.region_enabled = true
			s.region_rect = Rect2(Vector2(row[0], 100.0) - base.position, Vector2(row[1] - row[0], 57.5))
			s.region_rect = Rect2(s.region_rect.position / k, s.region_rect.size / k)
			s.flip_h = row[2]
			s.scale = base.scale
			s.position = Vector2(row[3], 100.0)
			base.get_parent().add_child(s)
			bare.append(s)

	func _draw() -> void:
		var hop := absf(sin(jolt * 0.9)) * minf(jolt, 10) * 0.35
		if up < 40.0:
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.24))
			draw_circle(Vector2.ZERO, 32.0, Color(0.05, 0.0, 0.1, 0.34 * (1.0 - up / 40.0)))
		draw_set_transform(Vector2(0, -up - hop), sway)
		var ink := Color("2a1626")
		for x in [-24.0, 24.0]:
			draw_circle(Vector2(x, 1.2), 2.6, ink)
		draw_rect(Rect2(-31, -3.6, 62, 4.6), ink)
		draw_rect(Rect2(-30, -2.8, 60, 3.0), Color("9a6a3c"))
		draw_line(Vector2(MAN.x - 3, -3), Vector2(MAN.x - 2, -17), ink, 2.0)
		draw_line(Vector2(MAN.x + 4, -3), Vector2(MAN.x + 3, -17), ink, 2.0)
		if not SpriteLib.draw_thing(self, "walter_piano", 0, KEYS + Vector2(0, -3)):
			draw_rect(Rect2(KEYS + Vector2(-16, -46), Vector2(34, 43)), Color("7a3a1e"))
		if number > 0:
			draw_set_transform(Vector2(0, -up - hop))
			var at := Vector2(24, -16)              # beside the piano: above it stands what Walter says
			var big := 34 if jolt > 6 else 30
			draw_string_outline(UIKit.font_big, at, str(number), HORIZONTAL_ALIGNMENT_CENTER, 52, big, 9, ink)
			draw_string(UIKit.font_big, at, str(number), HORIZONTAL_ALIGNMENT_CENTER, 52, big, Color(1.0, 0.86, 0.32))
