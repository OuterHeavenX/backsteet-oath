extends BtGuest
## Ruth Kowal, a nightcap (docs/after_hours/2_bigtop.md 8.6). GOING DOWN!: she digs herself in, and a molehill runs after Nico until its
## ring turns red. Whoever stands there still flies; if nobody does, she comes up all the same and is stuck to the hips: "...Wrong floor."
## Between that she puts out the lamps of the tent as she did in the old vault: she walks to one and swings, and any blow stops her.

const HIPS := 21.0                   # so deep she sits in the sawdust
const FAST := 230.0
const REACH := 40.0                  # her shovel to the lamp

var ring: LaneHazard
var hill: AfterThing
var hole: Hole
var under := false                   # nobody sees her
var got := false                     # the molehill has met Nico
var lamp := -1                       # the one she goes for, -1 = none
var swings := false
var lamp_cd := 0
var lamp_t := 0

func setup() -> void:
	super()
	words = "bt_kowal"
	b.guard_chance = 0.2
	b.keep = 80.0

func begin() -> void:
	super()
	lamp_cd = int(tn("lamps", "kowal_every", 378.0) * 0.6 * pace)
	if visit < 0:
		_lamps_up()

func due() -> int:
	return clock_of("mole")

## The lamps are the rule of her evening. Until she is out they are hers, and the moles have the night off. Where that rule is not in force
## she brings it along; it goes with the other rules.
func _lamps_up() -> void:
	var r: BtRule = tent.rule("lamps")
	if r == null:
		r = BtRule.make("lamps", tent)
		tent.rules.append(r)
		tent.add_child(r)
		r.begin()
	r.resting = true

func tap_out() -> void:
	_leave_lamp(0)
	var r: BtRule = tent.rule("lamps")
	if r != null:
		r.resting = false
	super()

func clear() -> void:
	super()
	away(ring)
	away(hill)
	if is_instance_valid(hole):
		hole.leave()
	ring = null
	hill = null
	hole = null
	_come_out()

# ---------------------------------------------------------------- the lamps
func tick() -> bool:
	if not out and not trick_on and visit < 0 and tent.fighting():
		_lamp()
	return super()

func _lamp() -> void:
	var r: BtRule = tent.rule("lamps")
	if r == null or room.work_lights.is_empty():
		return
	if lamp < 0:
		lamp_cd -= 1
		if lamp_cd > 0 or act != "" or b.tired > 0 or clock < 90 or not b.state in ["idle", "walk"]:
			return
		lamp = _nearest()
		if lamp < 0:
			lamp_cd = 120
			return
		lamp_t = 0
		swings = false
		tell(2)
		act = "go"
		gait = b.ai_speed * 1.6
	var w: WorkLight = room.work_lights[lamp]
	lamp_t += 1
	if swings:
		if b.state == "attack" and b.atk_id == "kowal_snuff":
			if b.atk_t == int(b.atk.get("startup", 24)) + 1:
				r.put_out(lamp)
		else:
			_leave_lamp(int(tn("lamps", "kowal_every", 378.0) * pace))
			b.tired = 46
		return
	if not w.lit or lamp_t > 300:
		_leave_lamp(180)
		return
	var side := -1.0 if b.position.x < w.position.x else 1.0
	spot = room.clamp_ground(Vector2(w.position.x + side * REACH, room.walk_top + 14.0))
	if b.state in ["idle", "walk", "run"] and arrived():
		act = "off"
		b.vel = Vector2.ZERO
		b.facing = -int(side)
		b.scripted_anim = ""
		swings = b.start_attack("kowal_snuff")
		Audio.sfx("tell_heavy", -5.0, 0.0)

func _nearest() -> int:
	var best := -1
	for i in room.work_lights.size():
		var w: WorkLight = room.work_lights[i]
		if w.lit and (best < 0 or absf(w.position.x - b.position.x) < absf(room.work_lights[best].position.x - b.position.x)):
			best = i
	return best

func _leave_lamp(again: int) -> void:
	if lamp >= 0:
		lamp = -1
		swings = false
		lamp_cd = again
		act = ""

func was_hit(attacker: Actor, d: Dictionary) -> void:
	if lamp >= 0:
		if b.state != "attack" and room.work_lights[lamp].lit:
			room.float_text(room.work_lights[lamp].position + Vector2(0, -52), "Light saved!", Color(1.0, 0.9, 0.6))
			_leave_lamp(int(300 * pace))
	super(attacker, d)

func attack_over(what: String) -> void:
	super(what)
	if what == "kowal_snuff":
		b.tired = 46

# ---------------------------------------------------------------- GOING DOWN!
func trick() -> void:
	_leave_lamp(240)
	act = "off"
	firm = true
	b.set_state("idle")
	b.vel = Vector2.ZERO
	b.heavy = true
	tell(0)
	Audio.sfx("tell_heavy", -4.0, 0.0)
	hill = AfterThing.put(room, "molehill", b.position + Vector2(0, 1), {"size": Vector2(40, 16), "color": Color("7a5230")})
	hole = Hole.new()
	hole.who = b
	room.add_thing(hole)
	var dig := int(tn("mole", "dig", 40.0))
	for i in dig:
		if not await ticks(1):
			return
		if b.state in ["idle", "walk"]:
			b.vel = Vector2.ZERO
			b.scripted_anim = "dig"
		if i % 9 == 4:
			Audio.sfx("salt_step", -2.0, 0.2)
			room.spawn_debris("debris_wood", b.position + Vector2(randf_range(-10, 10), -8))
			room.spawn_fx("dust", b.position + Vector2(randf_range(-14, 14), 2), 0.0)
		if i > dig / 2:
			safe = true
			hole.down = (b.height + 26.0) * pow(float(i - dig / 2) / (dig - dig / 2), 1.5)
	_go_under()
	tent.hint_once("bt_hint_5b")
	if not await _run():
		return
	if got:
		await _up_and_out()
	else:
		await _wrong_floor()

func _go_under() -> void:
	under = true
	hole.down = 0.0
	b.set_state("idle")
	b.visible = false
	b.z = 1.0                            # nobody bumps into her down there
	b.set_meta("scripted_freeze", true)
	b.frozen = true
	b.scripted_anim = ""

## However it ends, she stands on the sawdust again, whole.
func _come_out() -> void:
	if under and is_instance_valid(b):
		b.visible = true
		b.z = 0.0
		b.vz = 0.0
		b.remove_meta("scripted_freeze")
		b.frozen = false
		b.invuln = 0
	under = false

## The molehill after him: gold while it follows, red when it has made up its mind. False = the fight is over.
func _run() -> bool:
	var r: Array = tent.own().lists.mole_r
	got = false
	ring = LaneHazard.ring(room, b.position, Vector2(float(r[0]), float(r[1])), {"warn": pair("mole", "warn"), "lock": int(tn("mole", "red", 48.0)),
			"follow": nico(), "speed": tn("mole", "speed", 95.0), "act": "launch", "share": tn("mole", "hit", 0.1), "skip": [b],
			"lock_sfx": "tell_break", "on_catch": func(a): got = got or a == nico()})
	while is_instance_valid(ring) and not ring.over_now:
		var runs := b.position.distance_to(ring.position) > 0.4
		b.position = ring.position
		# from the far end of the ring she digs faster: the red ring lies under him or hard on his heels, never somewhere else
		var time := maxi(ring.warn - ring.lock - ring.t - 20, 1)
		ring.speed = clampf(ring.position.distance_to(nico().position) / time * 60.0, tn("mole", "speed", 95.0), FAST)
		hill.position = ring.position + Vector2(0, 1)
		hill.frame = 1 if ring.hot() else 0
		hill.lift = absf(sin(ring.t * 0.5)) * (3.0 if ring.hot() else 1.5)
		if ring.t % 7 == 0 and runs:          # where she waits under him the clouds would pile up and hide the hill
			room.spawn_fx("dust", ring.position + Vector2(randf_range(-12, 12), 2), 0.0)
		if ring.t % 7 == 0:
			Audio.sfx("salt_step", -8.0, 0.2)
		if not await ticks(1):
			return false
	hill.lift = 0.0
	return true

func _burst() -> void:
	Audio.sfx("slam")
	room.shake(5)
	for i in 3:
		room.spawn_debris("debris_wood", b.position + Vector2(i * 12.0 - 12.0, -8))
	room.spawn_fx("land_dust", b.position, 0.0)

## She has him: out of the ground like a cork.
func _up_and_out() -> void:
	_come_out()
	_burst()
	hill.frame = 2
	crowd()
	await _hop(30.0)

func _hop(high: float) -> bool:
	b.scripted_anim = "jump"
	for i in 24:
		if not await ticks(1):
			return false
		var u := (i + 1.0) / 24.0
		b.vz = 0.0
		b.z = 4.0 * high * u * (1.0 - u)
	b.z = 0.0
	b.vz = 0.0
	b.scripted_anim = ""
	Audio.sfx("land")
	room.spawn_fx("land_dust", b.position, 0.0)
	return true

## Nobody there. She is stuck to the hips, and it is her turn to be hit; nothing knocks her over, because there is nothing left to fall.
func _wrong_floor() -> void:
	_come_out()
	_burst()
	hill.frame = 1
	hole.down = HIPS
	safe = false
	show.count("mole")
	show.answer("kowal")
	crowd()
	if not await open_for(16, "carry"):
		return
	tell(1)
	if not await open_for(int(tn("mole", "stuck", 150.0)) - 16, "stuck"):
		return
	hill.frame = 2
	hole.down = 0.0
	b.weapon_spr.visible = b.held != ""
	await _hop(18.0)

## The hole in the sawdust: whoever stands in it is cut off at the ground, `down` units below the feet.
class Hole extends Node2D:
	var who: Actor
	var down := 0.0

	func tick() -> void:
		if not is_instance_valid(who) or down <= 0.0:
			return
		var sc := who.body.scale.y
		var r := who.body.region_rect
		who.body.region_rect.size.y = clampf(-down / sc - who.body.offset.y, 0.0, r.size.y)
		who.visual.position.y += down
		who.weapon_spr.visible = down < HIPS * 0.5       # the shovel is down there somewhere
		who.cast.visible = false

	func leave() -> void:
		down = 0.0
		if is_instance_valid(who):
			who.weapon_spr.visible = who.held != ""
		who = null
		queue_free()
