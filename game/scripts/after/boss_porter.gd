extends Act4Boss
## Wendell Boggs, Head Porter (docs/after_hours/3_line.md 8.1; words: BUBBLES boggs_* in inspectors.json; numbers: own.num.boggs in
## line.json). He has carried other people's bags all his life and cannot let one fall: any trunk that comes his way, he catches.
##
##   stalk    he walks up: a heavy punch, or he lifts Nico, carries him a few steps like a parcel and sets him down
##   fetch    he goes to the nearest trunk, picks it up, marks Nico's lane and rolls it
##   manners  one of the passengers of salt stands in that lane: he puts the trunk down again
##   loaded   he has caught one: no guard, no blow, short steps. A second one, and he has twice as long to carry
##   blind    the third: he sees nothing, walks into the nearest pillar and sits down. The trunks burst
##   all      at half health, and then now and again: all of them, in three lanes; the lane of a passenger stays empty
##
## A trunk stands in the way like any trunk. ACTION lifts it, and thrown it rolls; a PUNCH or a KICK slides it, a rolling one as well.
## Nobody has to: out of the lane, or behind a passenger, is an answer too, and plain hitting beats him.

const G := "boggs"
const START := [Vector2(520, 300), Vector2(760, 250), Vector2(980, 316)]
const PICS := ["trunk_a", "trunk_b", "trunk_c"]
const MOUNTAIN := Vector2(330, 232)          # LEFT LUGGAGE: where new ones come from
const PILLARS := [446.0, 497.0, 1203.0]
const LANES := [238.0, 268.0, 298.0, 328.0]
const HALF := 13.0                           # half the depth of a lane
const LIFTS := 118.0                         # how far he carries Nico

var mode := "stalk"
var step := ""
var clock := 0
var next := 210                              # ticks until he fetches one
var all_next := 0
var all_done := false
var helped := false
var arms := 0                                # how many he holds
var full := 0                                # ticks he still has to hold them
var trunks: Array = []
var mine: Trunk = null                       # the one he goes for, or has in his hands
var lane: LaneHazard = null
var lanes: Array = []                        # "all": [mark, trunk or null], in turn
var way := 1
var goal := Vector2.ZERO
var catches := 0
var took := 0
var said: Dictionary = {}
var _new := 0

func tip() -> String:
	return Act4Part.short("sx_tip_boggs")

static func n(key: String, fallback: float = 0.0) -> float:
	return After.parts.line.num(G, key, fallback)

# ---------------------------------------------------------------- what the body asks
func setup() -> void:
	b.guard_chance = 0.1
	b.kb_scale = 0.35
	b.half_w = 13.0
	b.keep = 52.0
	b.armor_light = true

func begin() -> void:
	for x in room.get_tree().get_nodes_in_group(LineManners.Rest.GROUP):
		if x.e != b and x.e is Boss:                 # he still sits there from the last time
			room.remove_actor(x.e)
	for i in START.size():
		if START[i].x > room.edge_west() + 20.0 and START[i].x < room.edge_east() - 20.0:
			_trunk(START[i])
	if After.parts.line.stop != null and After.parts.line.stop.get("kind") == "guard":
		line("boggs_again", 0)

func moves() -> Array:
	return [["e_heavy_punch", 3.0, 0, 46], ["boggs_lift", 2.0, 0, 30]]

func hurt(_attacker: Actor, d: Dictionary, raw: float) -> float:
	if str(d.get("weapon", "")) == "trunk":           # it has slipped through his hands, but it does not hurt him
		return -1.0
	match mode:                                       # a man like a post: with full arms he feels more of it, and sitting there blind the most
		"blind":
			return raw * n("open", 1.9)
		"loaded", "manners":
			return raw * n("arms", 1.3)
	return raw * n("plain", 0.7)

func soften(d: Dictionary) -> Dictionary:
	if mode == "stalk":
		return d
	var s := d.duplicate()
	s.erase("knockdown")
	s.erase("guard_break")
	s["kb"] = 0
	s["launch"] = 0
	return s

func attack_over(_id: String) -> void:
	next = maxi(next, 24)

func beaten() -> void:
	_put_down_nico(false)
	_clear()
	for x in trunks:
		if is_instance_valid(x):
			x.stop()
	b.scripted_anim = ""
	if mode != "down" and b.dead:              # he does not vanish: he sits down on a trunk, with tea
		mode = "down"
		var x := LineManners.Rest.put(room, b, "sit_tea", "", room.clamp_ground(b.position))
		x.stays = true

# ---------------------------------------------------------------- the clock
func tick() -> bool:
	clock += 1
	var p := nico()
	if p == null or p.dead:
		_put_down_nico(false)
		return true
	if b.hp <= 0:                                      # he is falling, perhaps with Nico on his arms
		if mode != "falls":
			_put_down_nico(false)
			_clear()
			b.scripted_anim = ""
			mode = "falls"
		return true
	_look_after_trunks()
	if mode != "stalk":
		b.combo_hits = 0
		if b.is_airborne():
			return false
	if not mode in ["blind", "all", "carry"]:
		_catch()
	match mode:
		"stalk":
			return _stalk()
		"fetch":
			_fetch()
		"aim":
			_aim()
		"manners":
			_wait_open(int(n("manners", 100.0)))
		"loaded":
			_loaded()
		"blind":
			_blind()
		"all":
			_all()
		"carry":
			_carry()
	if clock > 1200 and mode != "stalk":              # whatever went wrong: the fight goes on
		_done()
	return false

func _go(m: String) -> void:
	mode = m
	clock = 0
	step = ""
	b.pending_attack = ""
	b.scripted_anim = ""
	b.vel = Vector2.ZERO
	if b.state in ["attack", "guard", "hurt"]:
		b.set_state("idle")

func _done() -> void:
	_clear()
	arms = 0
	full = 0
	mine = null
	_go("stalk")
	next = int(n("roll", 330.0))

func _clear() -> void:
	if lane != null and is_instance_valid(lane):
		lane.cancel()
	lane = null
	for x in lanes:
		if is_instance_valid(x[0]):
			x[0].cancel()
	lanes = []

func _stalk() -> bool:
	next -= 1
	all_next -= 1
	if b.state == "attack":
		if b.atk_id == "boggs_lift" and b.atk_t == int(b.atk.get("startup", 24)):
			_lift()
			return mode == "stalk"
		return true
	if not b.state in ["idle", "walk", "run"]:
		return true
	if frac() <= 0.5 and (not all_done or all_next <= 0):
		_begin_all()
		return false
	# somebody who never lets go of him would never see a trunk: after a while he goes and fetches one all the same
	if next <= 0 and (absf(nico().position.x - b.position.x) > 90.0 or next < -240):
		mine = _nearest()
		if mine != null:
			_go("fetch")
			return false
		next = 60
	if LineManners.round_it(b, nico()):
		if LineManners.gave_up(b):             # no way to his side: one of the trunks in between, then
			next = mini(next, -240)
		return false
	if b.pending_attack == "boggs_lift" and _held_up():      # his arms do not reach over a trunk, his fist does
		b.pending_attack = "e_heavy_punch"
	return true

## Something solid lies between his feet and Nico's, and he is too far away to take hold of him.
func _held_up() -> bool:
	var dx := nico().position.x - b.position.x
	return absf(dx) > 27.0 and b._foot_at(b.position + Vector2(signf(dx) * 6.0, 0)).has_area()

# ---------------------------------------------------------------- trunks
func _trunk(at: Vector2) -> Trunk:
	var x := Trunk.at(room, at, PICS[_new % 3])
	_new += 1
	x.porter = b
	trunks.append(x)
	return x

func _look_after_trunks() -> void:
	trunks = trunks.filter(func(x): return is_instance_valid(x) and not x.broken)
	for pk in room.pickups.duplicate():                # thrown past him, or dropped: it is a trunk again
		if pk.kind == "weapon" and pk.weapon_id == "trunk" and not pk.collected:
			_trunk(pk.position)
			pk.collect()
	for pr in room.projectiles:
		if pr.weapon_id == "trunk" and not pr.done and LineSalt.passenger_at(room, pr.position + Vector2(signf(pr.vx) * 6.0, 0)) != null:
			pr._land()
	if trunks.size() + arms < (2 if mode == "blind" else 3) and nico().held != "trunk" and t % 80 == 0:
		var x := _trunk(room.clamp_ground(MOUNTAIN))      # there is always more in the back
		x.slide(1, 170.0 + 60.0 * (_new % 3), 150.0)
		x.drift = [262.0, 304.0, 326.0][_new % 3]

func _nearest() -> Trunk:
	var best: Trunk = null
	for x in trunks:
		if x.mode == Trunk.STANDS and (best == null or absf(x.position.x - b.position.x) < absf(best.position.x - b.position.x)):
			best = x
	return best

## Any trunk that comes his way: he steps into its lane and has it in his arms.
func _catch() -> void:
	if b.state in ["knockdown", "getup", "dizzy"] or b.is_airborne():
		return
	for x in trunks:
		if x.mode != Trunk.ROLLS or x.harm or x == mine or x.pushed_by == b:
			continue
		var ahead: float = (b.position.x - x.position.x) * x.dir
		if ahead < -8.0 or absf(b.position.y - x.position.y) > 34.0:
			continue
		if ahead < 120.0 and b.state != "attack":
			b.position.y = move_toward(b.position.y, x.position.y, 1.5)
		if ahead < 24.0 and absf(b.position.y - x.position.y) < 24.0:
			x.vanish()
			_got_it()
			return
	for pr in room.projectiles.duplicate():
		if pr.weapon_id != "trunk" or pr.done:
			continue
		var ahead2: float = (b.position.x - pr.position.x) * signf(pr.vx)
		if ahead2 > -8.0 and ahead2 < 34.0 and absf(b.position.y - pr.position.y) < 26.0:
			pr.finish()
			_got_it()
			return

func _got_it() -> void:
	catches += 1
	_clear()
	if mine != null and is_instance_valid(mine) and mine.mode == Trunk.HELD:      # he had one in his hands already
		mine.vanish()
		arms = maxi(arms, 1)
	mine = null
	arms += 1
	full += int(n("loaded", 160.0))
	Audio.sfx("grab")
	room.do_hitstop(3)
	room.spawn_fx("dust", b.position + Vector2(b.facing * 14.0, 0), 20.0)
	if arms >= 3:
		_go("blind")
		b.scripted_anim = "loaded3"
		line("boggs_catch", 2)
		return
	_go("loaded")
	line("boggs_catch", arms - 1)

func _loaded() -> void:
	full -= 1
	b.scripted_anim = "loaded%d" % clampi(arms, 1, 3)
	var d := nico().position - b.position
	b.facing = 1 if d.x > 0.0 else -1
	b.vel = Vector2(signf(d.x), clampf(d.y / 20.0, -1.0, 1.0) * 0.5) * 30.0 if absf(d.x) > 30.0 else Vector2.ZERO
	if clock % 40 == 10:
		room.spawn_fx("sweat", Vector2(8, -b.height), 0.0, b, 20)
	if full <= 0:                                      # he has found a place for them
		for i in arms:
			_trunk(room.clamp_ground(b.position + Vector2(b.facing * (24.0 + 30.0 * i), 4.0 - 8.0 * i)))
		Audio.sfx("land", -4.0)
		_done()

func _blind() -> void:
	match step:
		"":
			if clock >= 46:
				step = "walk"
				b.scripted_anim = "blind"
				var x := b.position.x
				goal = Vector2(PILLARS[0], room.walk_top + 4.0)
				for q in PILLARS:
					if absf(q - x) < absf(goal.x - x) and q > room.edge_west() and q < room.edge_east():
						goal.x = q
		"walk":
			var d := goal - b.position
			b.facing = 1 if d.x > 0.0 else -1
			b.position += d.limit_length(1.9)            # nothing stops him, and nobody is hurt by it
			if clock % 14 == 0:
				Audio.sfx("salt_step", -4.0, 0.1)
			if d.length() < 3.0 or clock > 420:
				step = "sit"
				clock = 0
				_crash()
		"sit":
			b.scripted_anim = "sit_wall"
			if clock % 40 == 1:
				room.spawn_fx("stars", Vector2(0, -34), 0.0, b, 40)
			if clock >= int(n("blind", 260.0)):
				_done()

func _crash() -> void:
	room.shake(6)
	Audio.sfx("slam")
	Audio.sfx("crate_break", -1.0)
	Audio.sfx("icicle", -6.0)
	for i in 3:
		room.spawn_debris("debris_wood", b.position + Vector2(-16 + 16 * i, -20 - 8 * i))
	for i in 2:
		LooseHat.fly(room, LineManners.HATS[(catches + i * 3) % LineManners.HATS.size()], b.position, 40.0, Vector2(70.0 - 140.0 * i, 20.0), 190.0)
	room.spawn_cash(20, b.position + Vector2(b.facing * -20.0, 16))
	arms = 0
	full = 0
	b.invuln = 0
	b.receive_hit(nico(), {"power": 0, "kb": 0, "hitstun": 10, "unblockable": true, "sfx": "weapon_hit_blunt", "fx": "hit_heavy", "hitstop": 6}, b.max_hp * n("crash", 0.05) / b.defense_factor(), b.facing)
	if b.hp > 0:
		b.set_state("idle")

# ---------------------------------------------------------------- he rolls one
func _fetch() -> void:
	if mine == null or not is_instance_valid(mine) or mine.broken or step == "" and mine.mode != Trunk.STANDS or clock > 300:
		_done()
		next = 90
		return
	match step:
		"":
			var side := 1.0 if b.position.x > mine.position.x else -1.0
			var to: Vector2 = room.clamp_ground(mine.position + Vector2(side * 23.0, 1.0))
			b.intent = "approach"
			b._move_toward(b._past(to), 92.0)
			if clock > 120:                            # something is in his way: he gets there all the same
				b.position = b.position.move_toward(to, 1.6)
			if b.position.distance_to(to) < 6.0:
				step = "lift"
				clock = 0
				b.vel = Vector2.ZERO
				b.facing = 1 if mine.position.x > b.position.x else -1
				b.set_state("idle")
				b.scripted_anim = "lift"
				mine.hold(b)
				line("boggs_roll")
		"lift":
			if clock >= 40:
				_mark_lane()

func _mark_lane() -> void:
	way = 1 if nico().position.x > b.position.x else -1
	b.facing = way
	var y := clampf(nico().position.y, room.walk_top + HALF, room.walk_bot - HALF)
	var by: Prop = LineSalt.between(room, y, HALF, b.position.x, nico().position.x)
	if by != null:
		mine.stand(room.clamp_ground(b.position + Vector2(way * 24.0, 3.0)))
		Audio.sfx("land", -5.0)
		_go("manners")
		b.scripted_anim = "cap_off"
		line("boggs_manners", 0 if by.type == "salt_lady" else 1)
		return
	_go("aim")
	b.scripted_anim = "carry" if not b.has_pose("lift") else "lift"
	goal = Vector2(b.position.x, y)
	lane = _lane(y, n("warn", 72.0))

func _lane(y: float, warn: float) -> LaneHazard:
	var x0 := b.position.x + way * 14.0
	var x1: float = room.edge_east() if way > 0 else room.edge_west()
	var by: Prop = LineSalt.between(room, y, HALF, b.position.x, x1)
	if by != null:
		x1 = by.position.x - way * 14.0
	return LaneHazard.strip(room, Rect2(minf(x0, x1), y - HALF, absf(x1 - x0), HALF * 2.0), {"warn": warn, "act": "mark", "active": 400, "arrow": Vector2(way, 0), "warn_sfx": "tell_heavy"})

func _aim() -> void:
	b.position.y = move_toward(b.position.y, goal.y, 1.7)
	if lane == null or not is_instance_valid(lane):
		_done()
		return
	if step == "" and lane.t >= lane.warn:
		step = "gone"
		clock = 0
		b.scripted_anim = "throw"
		mine.release(b.position + Vector2(way * 22.0, 0), way, n("speed", 190.0), n("share", 0.09))
		mine.pushed_by = b
		Audio.sfx("throw")
		Audio.sfx("barrel_roll", -4.0, 0.0)
	elif step == "gone":
		if clock > 16:
			b.scripted_anim = ""
		if clock > 40 and (mine == null or not is_instance_valid(mine) or mine.mode != Trunk.ROLLS) or clock > 300:
			_done()

func _wait_open(ticks: int) -> void:
	b.vel = Vector2.ZERO
	if clock >= ticks:
		_done()
		next = 120

# ---------------------------------------------------------------- all of it, then
func _begin_all() -> void:
	var first := not all_done
	all_done = true
	_go("all")
	line("boggs_all", 0)
	Audio.sfx("whistle", -4.0)
	if first and not helped:
		helped = true
		var s = After.parts.line.stop
		if s != null and is_instance_valid(s):           # one clerk comes to help, once
			s.send("insp_thrower", 1 if b.position.x < room.cam_x else -1)

func _all() -> void:
	match step:
		"":                                             # they come to him from all sides
			b.vel = Vector2.ZERO
			b.scripted_anim = "loaded%d" % clampi(1 + clock / 18, 1, 3)
			b.facing = 1 if nico().position.x > b.position.x else -1
			for x in trunks:
				if x.mode == Trunk.STANDS:
					x.fly_to(b)
			if clock >= 58:
				for x in trunks.duplicate():
					if x.mode == Trunk.FLIES:
						x.vanish()
				way = b.facing
				step = "mark"
				clock = 0
				lanes = []
				_choose_lanes()
		"mark":
			b.scripted_anim = "loaded3" if clock < 100 else ""
			for i in lanes.size():
				var l: Array = lanes[i]
				if l[0] == null and clock >= i * int(n("apart", 34.0)):
					l[0] = _lane(float(l[1]), n("warn_all", 84.0))
				elif l[0] != null and is_instance_valid(l[0]) and l[2] == null and l[0].t >= l[0].warn:
					var x := _trunk(b.position)
					x.release(Vector2(b.position.x + way * 22.0, float(l[1])), way, n("speed", 190.0), n("share", 0.09))
					x.pushed_by = b
					x.arc(b.position)
					l[2] = x
					b.scripted_anim = "throw"
					Audio.sfx("throw")
					if i == 0:
						Audio.sfx("barrel_roll", -4.0, 0.0)
				elif l[2] != null and l[0] != null and is_instance_valid(l[0]) and (not is_instance_valid(l[2]) or l[2].mode != Trunk.ROLLS):
					l[0].cancel()
			if clock > 120 and lanes.all(func(l): return l[2] != null and (not is_instance_valid(l[0]) or l[0].over_now)) or clock > 520 or lanes.is_empty():
				_clear()
				_go("manners")                          # out of breath
				all_next = int(n("all", 480.0))
				b.scripted_anim = "stand"

## Nico's own and the two next to it; where one of the passengers stands in the way the lane stays empty. One of the four is always free.
func _choose_lanes() -> void:
	var ys := LANES.duplicate()
	var y := nico().position.y
	ys.sort_custom(func(a, c): return absf(a - y) < absf(c - y))
	for v in ys.slice(0, 3):
		if LineSalt.between(room, v, HALF, b.position.x, nico().position.x) == null:
			lanes.append([null, v, null])
		elif not said.has("mind"):
			said["mind"] = true
			line("boggs_manners", 1)

# ---------------------------------------------------------------- like a parcel
func _lift() -> void:
	var p := nico()
	if not p.is_hittable() or p.is_airborne() or p.carried_actor != null or not b.overlaps_target(p, b.atk):
		return
	if p.is_carrying_heavy():
		p.drop_weapon()
	_go("carry")
	b.carried_actor = p
	b.carry_t = 0
	b.overhead = 44.0
	p.carrier = b
	p.lying = false
	p.scripted_anim = ""
	p.set_state("carried")
	Audio.sfx("grab")
	line("boggs_lift")
	var west: float = b.position.x - room.edge_west()
	var east: float = room.edge_east() - b.position.x
	way = b.facing if (east if b.facing > 0 else west) > LIFTS + 40.0 else -b.facing
	goal = Vector2(b.position.x + way * LIFTS, b.position.y)

func _carry() -> void:
	var p := nico()
	if p.state != "carried" or p.carrier != b:
		b.carried_actor = null
		b.overhead = 0.0
		_done()
		return
	b.set_state("carry")
	b.carry_t = 0
	b.facing = way
	b.vel = Vector2(way * LIFTS / 70.0 * 60.0, 0)
	if clock >= 70:
		_put_down_nico(true)
		b.set_state("idle")
		_go("manners")
		clock = int(n("manners", 100.0)) - 56
		b.scripted_anim = "salute"

func _put_down_nico(hurts: bool) -> void:
	var p := nico()
	if p == null or p.carrier != b:
		return
	b.carried_actor = null
	b.overhead = 0.0
	p.carrier = null
	p.position = room.clamp_ground(b.position + Vector2(b.facing * 26.0, 1.0))
	p.z = 0.0
	p.vz = 0.0
	if p.dead or p.hp <= 0:                            # beaten in his arms: he goes down like anybody else
		p.set_state("knockdown")
		return
	p.set_state("idle")
	if hurts:
		p.receive_hit(b, {"power": 9, "kb": 40, "hitstun": 22, "unblockable": true, "sfx": "land", "fx": "dust", "hitstop": 3}, 9.0 * b.power_mult, b.facing)

# ---------------------------------------------------------------- a trunk
## Stands, rolls, is held, or flies into his arms. Whoever strikes it sends it off, away from himself; it stops 14 units before a
## passenger, whoever sent it.
class Trunk extends AfterThing:
	const STANDS := "stands"
	const ROLLS := "rolls"
	const HELD := "held"
	const FLIES := "flies"
	const REACH := 150.0
	const SPEED := 200.0
	var mode := STANDS
	var dir := 1
	var speed := 0.0
	var left := INF                          # units it still rolls
	var harm := false
	var share := 0.0
	var pushed_by: Actor = null
	var porter: Enemy = null
	var drift := INF                         # the lane it bends into
	var hits := false                        # it has met Nico already
	var turn := 0.0
	var from := Vector2.INF

	static func at(r: Node, pos: Vector2, id: String) -> Trunk:
		var x := Trunk.new()
		x.room = r
		x.type = "thing"
		x.pic = id
		x.position = r.clamp_ground(pos)
		x.spr = Sprite2D.new()
		x.spr.visible = false
		x.add_child(x.spr)
		x.size = Vector2(26, 22)
		x.color = {"trunk_a": Color("7a5230"), "trunk_b": Color("3f6a4c"), "trunk_c": Color("8c3a34")}.get(id, x.color)
		x.half_w = 13.0
		x.depth_r = 10.0
		x.lift_weapon = "trunk"
		r.props.append(x)
		r.add_thing(x)
		x.stand(x.position)
		return x

	func label() -> String:
		return "Steamer Trunk"

	func stand(pos: Vector2) -> void:
		mode = STANDS
		position = pos
		footprint = Vector2(24, 8)
		liftable = true
		harm = false
		hits = false
		lift = 0.0
		turn = 0.0
		drift = INF
		pushed_by = null
		on_hit = _struck

	func stop() -> void:
		if mode != HELD:
			stand(room.clamp_ground(position))

	func hold(by: Enemy) -> void:
		mode = HELD
		porter = by
		footprint = Vector2.ZERO
		liftable = false
		on_hit = Callable()

	func fly_to(by: Enemy) -> void:
		hold(by)
		mode = FLIES

	func _struck(who: Node) -> void:
		if not who is Player:
			return
		var d: int = who.facing
		pushed_by = who
		Audio.sfx("weapon_hit_blunt", -2.0, 0.1)
		slide(d, REACH, SPEED)
		harm = false
		if porter != null and is_instance_valid(porter) and not porter.dead and (porter.position.x - position.x) * d > 0.0 and absf(porter.position.y - position.y) < 60.0:
			drift = porter.position.y        # towards him it goes as far as he is, within reason
			left = maxf(left, minf(absf(porter.position.x - position.x) + 10.0, 230.0))

	func slide(d: int, far: float, v: float) -> void:
		mode = ROLLS
		dir = d
		left = far
		speed = v
		footprint = Vector2.ZERO
		liftable = false
		on_hit = _struck

	func release(pos: Vector2, d: int, v: float, part: float) -> void:
		position = pos
		slide(d, INF, v)
		harm = true
		hits = false
		share = part

	## It comes out of his arms in a small bow.
	func arc(pos: Vector2) -> void:
		from = pos
		lift = 26.0

	func vanish() -> void:
		mode = HELD
		gone()

	func tick() -> void:
		match mode:
			HELD:
				if porter == null or not is_instance_valid(porter) or porter.dead:
					stand(room.clamp_ground(position))
					return
				var k := clampf(porter.state_t / 30.0, 0.0, 1.0)
				position = porter.position + Vector2(porter.facing * 16.0, 1.0)
				lift = lerpf(lift, 34.0 * k, 0.2)
			FLIES:
				if porter == null or not is_instance_valid(porter) or porter.dead:
					stand(room.clamp_ground(position))
					return
				var to := porter.position + Vector2(porter.facing * 14.0, 1.0)
				position = position.lerp(to, 0.09)
				lift = lerpf(lift, 36.0, 0.07)
			ROLLS:
				_roll()

	func _roll() -> void:
		if lift > 0.0 and from != Vector2.INF:
			lift = maxf(0.0, lift - 2.2)
		if drift != INF:
			position.y = move_toward(position.y, drift, 0.9)
		var x := dir * speed / 60.0
		left -= absf(x)
		turn += x
		lift = maxf(lift, absf(sin(turn * 0.12)) * 3.0)
		var to := position + Vector2(x, 0)
		if left <= 0.0 or to.x < room.edge_west() + 20.0 or to.x > room.edge_east() - 20.0 or LineSalt.passenger_at(room, to, dir) != null:
			Audio.sfx("land", -6.0, 0.1)
			stand(room.clamp_ground(position))
			return
		position = to
		if not harm or hits:
			return
		var p: Player = room.player
		if p.z < 12.0 and p.is_hittable() and absf(p.position.x - position.x) < p.half_w + 10.0 and absf(p.position.y - position.y) <= HALF:
			hits = true
			p.receive_hit(porter if is_instance_valid(porter) else room.hazard_actor, {"power": 0, "kb": 150, "launch": 170, "knockdown": true, "unblockable": true, "hitstun": 30,
					"sfx": "weapon_hit_blunt", "fx": "hit_heavy", "hitstop": 6, "shake": 3}, p.max_hp * share / p.defense_factor(), dir)

## The four people of salt, as everything that rolls along the floor sees them.
class LineSalt:
	const HALF_X := 11.0
	const KEEP := 14.0

	static func all(r: Node) -> Array:
		return r.props.filter(func(p): return is_instance_valid(p) and str(p.type).begins_with("salt_"))

	## The one in front of whose feet a trunk would have to stop here. `dir` = only those who lie ahead.
	static func passenger_at(r: Node, at: Vector2, dir: int = 0) -> Prop:
		for p in all(r):
			var dx: float = p.position.x - at.x
			if absf(dx) < HALF_X + KEEP and absf(p.position.y - 4.0 - at.y) < HALF + 4.0 and (dir == 0 or dx * dir > 0.0):
				return p
		return null

	## The first one who stands in this lane between two places.
	static func between(r: Node, y: float, half: float, x0: float, x1: float) -> Prop:
		var best: Prop = null
		for p in all(r):
			if (p.position.x - x0) * (p.position.x - x1) < 0.0 and absf(p.position.y - 4.0 - y) < half + 5.0:
				if best == null or absf(p.position.x - x0) < absf(best.position.x - x0):
					best = p
		return best
