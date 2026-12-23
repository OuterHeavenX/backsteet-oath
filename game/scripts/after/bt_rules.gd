class_name BtRule
extends Node
## A rule of the Big Top (docs/after_hours/2_bigtop.md 6): what an evening plays by. bigtop.gd has one of these for every key in
## own.evenings[n].rules (in the open ring: of its block) as long as they are in force, and asks it every tick of a fight.
##
##   returns   their throws can be sent back           curb     whoever is knocked over the edge is out
##   above     blows from the air count double         lamps    no light, no applause
##   barrels   a barrel along his lane now and then    turns    after a hit by Tess everything is new
##   echo      only the guest of that evening          (own.num.<key> holds the numbers, own.short bt_hint_<n> the words)
##
## A rule is a class below with these functions; make() finds it by its key. A small answer to it is worth tent.show.small(key).
## begin() and end() may come at any moment of a round: what a rule has put into the ring it takes away in end().

var tent: AfterPart                  # bigtop.gd
var key := ""
var resting := false:                # the guest of the evening brings the same trick along: until he is out the rule keeps quiet
	set(v):
		if v != resting:
			resting = v
			rest(v)
var room: Node:
	get: return tent.world.room if tent != null and tent.world != null and is_instance_valid(tent.world) else null

static func make(k: String, t: AfterPart) -> BtRule:
	var x: BtRule = null
	match k:
		"returns": x = Returns.new()
		"curb": x = Curb.new()
		"above": x = Above.new()
		"lamps": x = Lamps.new()
		"barrels": x = Barrels.new()
		"turns": x = Turns.new()
		_:
			return null
	x.key = k
	x.tent = t
	x.name = "Rule_" + k
	return x

## The first bell of the evening, and again after AGAIN: the ring as this rule wants it.
func begin() -> void:
	pass

## Every tick of a bout or of a main event, unless it rests.
func tick() -> void:
	pass

## The evening is over, or the block: nothing of it stays behind.
func end() -> void:
	pass

## It has to keep quiet from now on (true), or it is in force again.
func rest(_on: bool) -> void:
	pass

## How much the points of this trick are worth under this rule: 0 nobody has seen it, 2 it came from above.
func worth(_what: String) -> float:
	return 1.0

## A trick has been counted: `men` = whom it hit.
func trick(_what: String, _men: int) -> void:
	pass

func n(k: String, fallback: float = 0.0) -> float:
	return tent.num(key, k, fallback)

func edges() -> Array:
	return tent.own().lists.ring

# ---------------------------------------------------------------- evening 2: what flies can fly back
class Returns extends BtRule:
	func begin() -> void:
		rest(false)
		room.trick.connect(_told)

	func rest(on: bool) -> void:
		if room != null:
			room.returns = {} if on else {"reach": n("reach", 64.0), "depth": n("lane", 12.0), "ticks": int(n("window", 14.0)),
				"speed": n("speed", 1.3), "power": n("power", 1.5)}

	func tick() -> void:
		if room.projectiles.any(func(p): return p.team == Actor.TEAM_ENEMY):
			tent.hint_once("bt_hint_2")

	func _told(what: String, _target: Node, _res: String, _floored: bool) -> void:
		if what == "return" and not resting:
			tent.show.small("return")
			tent.show.air("return")

	func end() -> void:
		if room != null:
			room.returns = {}
			if room.trick.is_connected(_told):
				room.trick.disconnect(_told)

# ---------------------------------------------------------------- evening 3: over the curb is out
class Curb extends BtRule:
	var lap := false                 # he lies in row A himself
	var gone: Array = []             # the pictures of those who are being passed along

	func tick() -> void:
		tent.hint_once("bt_hint_3")
		for a in room.actors.duplicate():
			if not is_instance_valid(a) or not a.is_airborne() or a.has_meta("scripted_freeze"):
				continue
			var side := -1 if a.position.x < 640.0 else 1
			var edge := float(edges()[0 if side < 0 else 1])
			if absf(edge - a.position.x) > n("edge", 34.0) or a.vel.x * side < 20.0:
				continue
			if a == room.player:
				if a.state == "knockdown" and a.hp > 0 and not lap:
					_nico(side)
			elif a is Enemy and not a.is_boss and not a.counted and a.team == Actor.TEAM_ENEMY and a.state in ["knockdown", "thrown"]:
				_over(a, side, edge)

	func _over(e: Enemy, side: int, edge: float) -> void:
		if e.state == "thrown" and e.thrower is Player:
			room.trick.emit("thrown_body", e, "hit", true)        # he would have told it when he came down
		var at := e.position
		var high := e.z
		var f := Flyer.new()
		var left: Node2D = room.take_out(e)
		left.get_parent().remove_child(left)
		left.position = Vector2.ZERO
		f.add_child(left)
		f.body = left
		f.from = Vector3(at.x, at.y, high)
		f.to = Vector2(edge + side * 62.0, at.y)
		f.side = side
		f.arc = int(n("arc", 34.0))
		f.position = at
		gone.append(f)
		room.add_thing(f)
		room.big_word("OUT!", Vector2(clampf(edge - side * 26.0, room.cam_left() + 40.0, room.cam_right() - 40.0), at.y - 90.0), 0.8, UIKit.MUSTARD, 20)
		Audio.sfx("crowd_ooh", -5.0)
		tent.show.count("out")
		tent.show.small("out")
		tent.show.air("out")

	func _nico(side: int) -> void:
		lap = true
		tent.show.add(-6.0)
		tent.show.air("lap")
		Audio.sfx("crowd_ooh", -2.0)
		# a narrow screen ends at the curb: it looks after him
		var there := float(edges()[0 if side < 0 else 1]) + side * 62.0
		var r: Node = room
		var narrow: bool = r.view_width() < 700.0
		if narrow:
			r.focus_camera(there - side * (r.view_width() * 0.5 - 60.0))
		await tent.over_the_curb(r.player, side, int(n("nico_back", 60.0)))
		if narrow and is_instance_valid(r):
			r.release_camera()
		lap = false

	func end() -> void:
		for f in gone:
			if is_instance_valid(f):
				if room != null:
					room.remove_thing(f)
				else:
					f.queue_free()
		gone.clear()

	## What the tiers catch: he flies in an arc, lies in their hands, and row A passes him along to the aisle.
	class Flyer extends Node2D:
		var body: Node2D
		var from := Vector3.ZERO
		var to := Vector2.ZERO
		var side := 1
		var arc := 34
		var t := 0

		func tick() -> void:
			t += 1
			if t <= arc:
				var u := float(t) / arc
				position = Vector2(from.x, from.y).lerp(to, u)
				body.position.y = -(lerpf(from.z, 26.0, u) + 232.0 * u * (1.0 - u))
				body.rotation = side * u * 0.5
				if t == arc:
					Audio.sfx("land", -4.0)
				return
			var k := t - arc
			position.x += side * 0.55
			body.position.y = -26.0 - 3.0 * absf(sin(k * 0.16))
			body.rotation = side * (0.5 + 0.12 * sin(k * 0.16))
			modulate.a = clampf((120 - k) / 30.0, 0.0, 1.0)
			if k >= 120:
				queue_free()

# ---------------------------------------------------------------- evening 4: from above counts double
class Above extends BtRule:
	const AIR := ["jump_punch", "jump_kick", "heel_drop", "slam_land", "dropkick"]
	var springs: Array = []
	var high: Dictionary = {}        # who is in the air: he is lifted once a jump

	func begin() -> void:
		for at in tent.own().lists.springs:
			var s := AfterThing.put(room, "trampoline", Vector2(float(at[0]), float(at[1])), {"size": Vector2(90, 24), "color": Color("3f6f8f"), "lift": -12.0})
			s.z_index = -6           # it lies on the ground, whoever stands on it stands before it
			springs.append(s)

	func tick() -> void:
		tent.hint_once("bt_hint_4")
		var p: Player = room.player
		if p.state == "attack" and p.atk_id in AIR and not p.atk.has("above"):
			p.atk = p.atk.merged({"above": true, "power": float(p.atk.get("power", 5)) * n("damage", 2.0)}, true)
		for a in room.actors:
			var id: int = a.get_instance_id()
			if not a.is_airborne():
				high.erase(id)
			elif not high.has(id) and a.vz > 0.0:
				high[id] = true
				if a.state in ["jump", "attack"]:
					_spring(a)
		for s in springs:
			s.set_meta("t", int(s.get_meta("t", 99)) + 1)
			var k: int = s.get_meta("t")
			s.frame = 1 if k < 5 else (2 if k < 12 else 0)

	func _spring(a: Actor) -> void:
		var r: Array = tent.own().lists.spring_r
		for s in springs:
			if absf(a.position.x - s.position.x) <= float(r[0]) and absf(a.position.y - s.position.y) <= float(r[1]):
				a.vz *= sqrt(n("jump", 1.6))      # so much higher, not so much faster
				s.set_meta("t", 0)
				Audio.sfx("spring", -3.0)
				room.spawn_fx("dust", s.position, 0.0)

	func worth(what: String) -> float:
		return n("points", 2.0) if what in AIR else 1.0

	func trick(what: String, men: int) -> void:
		if what in AIR:
			tent.show.count("above", men)
			tent.show.air("above")

	func end() -> void:
		for s in springs:
			if is_instance_valid(s):
				s.gone()
		springs.clear()

# ---------------------------------------------------------------- evening 5: the house cannot clap for what it cannot see
## Four work lamps along the back. A mole now and then has the errand to put one out; any blow or ACTION lights it again. The lamps stay
## where they are while the rule rests (Ruth Kowal puts them out herself): only the moles have the evening off.
class Lamps extends BtRule:
	var hits: Array = []             # for every lamp the thing that takes the blows
	var burns: Array = []            # as the rule saw them last
	var before := 1.0
	var clock := 0
	var mole: Enemy

	func begin() -> void:
		before = room.vis._dark_target if room.vis != null else 1.0
		room.setup_work_lights(tent.own().lists.lamps_x)
		for i in room.work_lights.size():
			var w: WorkLight = room.work_lights[i]
			w.position.y = n("y", 226.0)
			w.set_lit(true)
			burns.append(true)
			hits.append(AfterThing.put(room, "", w.position + Vector2(0, 1), {"size": Vector2(20, 46), "deep": 14.0, "hit": func(_who): light(i)}))
		clock = int(n("snuff_every", 300.0) * 0.6)
		Story.errand_calls["snuff"] = _snuffed
		_dim(0.6)

	func lit() -> int:
		return burns.count(true)

	## Somebody lights lamp `i` again.
	func light(i: int) -> void:
		var w: WorkLight = room.work_lights[i]
		if w.lit:
			return
		w.set_lit(true)
		Audio.sfx("save", -2.0)
		room.float_text(w.position + Vector2(0, -52), "Light on!", Color(1.0, 0.9, 0.6))
		if tent.fighting():
			tent.show.small("lamp")
			tent.show.air("relit")

	func put_out(i: int) -> void:
		var w: WorkLight = room.work_lights[i]
		if w.lit:
			w.set_lit(false)
			Audio.sfx("metal_clang", -3.0)
			room.spawn_debris("debris_glass", w.position + Vector2(0, -40))

	func _snuffed(_r: Node, _e: Enemy, event: String, _i: int) -> void:
		if event == "done" and is_instance_valid(mole) and mole.has_meta("lamp"):
			put_out(int(mole.get_meta("lamp")))

	## Whoever has put one out or lit it again, a mole, Ruth or he: the offers and the dark follow the lamps.
	func _physics_process(_d: float) -> void:
		if room == null or burns.size() != room.work_lights.size() or get_tree().paused:
			return
		var changed := false
		for i in burns.size():
			var w: WorkLight = room.work_lights[i]
			if w.lit == burns[i]:
				continue
			changed = true
			burns[i] = w.lit
			if w.lit:
				room.withdraw("bt_lamp%d" % i)
				continue
			room.offer("bt_lamp%d" % i, "LIGHT", "Switch on the work light", w.position + Vector2(0, 8), func(): light(i), Vector2(26, 22))
			tent.show.air("lamp")
			tent.hint_once("bt_hint_5")
		if changed:
			_dim(0.4)
			if lit() == 0:
				tent.show.air("dark")
		for i in burns.size():
			room.work_lights[i].set_guide(not burns[i], absf(room.player.position.x - room.work_lights[i].position.x) < 26.0 and room.player.position.y < 250.0, 0.5 + 0.5 * sin(room.ticks * 0.12))

	func _dim(secs: float) -> void:
		if room.vis != null:
			room.vis.set_darkness(1.0 - n("dark", 0.3) - n("dark_each", 0.08) * (burns.size() - lit()), secs)

	func tick() -> void:
		if is_instance_valid(mole) and not mole.dead and not mole.errand.is_empty():
			return
		mole = null
		clock -= 1
		if clock > 0 or tent.state != "bout" or lit() == 0:
			return
		var best := 0.0
		var goal := -1
		for e in tent.up():
			if e.is_boss or e.state not in ["idle", "walk"] or e.is_airborne():
				continue
			for i in burns.size():
				if not burns[i]:
					continue
				var far: float = room.player.position.distance_to(room.work_lights[i].position)
				var score: float = 1000.0 + far - e.position.distance_to(room.work_lights[i].position)
				if score > best:
					best = score
					goal = i
					mole = e
		if mole == null:
			return
		clock = int(n("snuff_every", 300.0))
		mole.set_meta("lamp", goal)
		room.errand_done.erase("snuff:0")
		mole.errand = {"kind": "snuff", "spots": [[room.work_lights[goal].position.x, 230]], "ticks": int(n("snuff_ticks", 40.0)), "anim": "attack_a"}
		mole.errand_spot = Vector2.INF
		mole.errand_t = 0

	func worth(_what: String) -> float:
		var list: Array = tent.own().lists.lamp_points
		return float(list[mini(lit(), list.size() - 1)])

	func end() -> void:
		if is_instance_valid(mole) and mole.errand.get("kind", "") == "snuff":
			mole.errand = {}
			mole.errand_spot = Vector2.INF
			mole.scripted_anim = ""
		mole = null
		Story.errand_calls.erase("snuff")
		if room != null and not burns.is_empty():
			for i in burns.size():
				room.withdraw("bt_lamp%d" % i)
			for w in room.work_lights:
				w.queue_free()
			room.work_lights.clear()
			if room.vis != null:
				room.vis.set_darkness(before if tent.state != "" else 1.0, 0.6)
		for h in hits:
			if is_instance_valid(h):
				h.gone()
		hits.clear()
		burns.clear()

# ---------------------------------------------------------------- evening 7: a barrel along his lane
class Barrels extends BtRule:
	var clock := 0
	var keg: Keg

	func begin() -> void:
		clock = int(n("every", 480.0) * 0.6)

	func tick() -> void:
		if is_instance_valid(keg) and not keg.done:
			return
		clock -= 1
		var p: Player = room.player
		if clock > 0 or p.hp <= 0 or p.has_meta("scripted_freeze"):
			return
		clock = int(n("every", 480.0))
		_roll(p)

	## Out of the curtain, down to his lane, and then along it towards him. While the strip fills up it hurts nobody.
	func _roll(p: Player) -> void:
		var lane := clampf(p.position.y, room.walk_top + 16.0, room.walk_bot - 8.0)
		var dir := 1 if p.position.x >= 640.0 else -1
		var x := 640.0 if absf(p.position.x - 640.0) >= 90.0 else p.position.x - dir * 130.0
		var out := float(edges()[1 if dir > 0 else 0])
		var half := n("lane", 14.0)
		var warn: Variant = tent.own().num.barrels.warn
		var long := absf(out - x)
		keg = Keg.new()
		keg.rule = self
		keg.place(room, Vector2(640, 224))
		keg.way(dir, lane, out)
		keg.speed = n("speed", 160.0)
		keg.roll(Vector2(x, lane), LaneHazard.warning(warn))
		keg.mark = LaneHazard.strip(room, Rect2(minf(x, out), lane - half, long, half * 2.0), {"warn": warn, "act": "mark",
				"active": int(long / keg.speed * 60.0) + 4, "lock": 24, "arrow": Vector2(dir, 0)})
		Audio.sfx("barrel_roll", -3.0)
		tent.hint_once("bt_hint_7")

	func rest(on: bool) -> void:
		if on:
			end()

	func end() -> void:
		if is_instance_valid(keg) and not keg.done:
			keg.smash()
		keg = null

	## The barrel of this rule. It floors everybody it meets, him and them. PUNCH or KICK in time sends it back; GUARD catches it, and the
	## next PUNCH or KICK sends it back out of his arms.
	class Keg extends "res://scripts/act4/rally_barrel.gd":
		const RUN := 9
		var rule: BtRule
		var mark: LaneHazard
		var dir_x := 1
		var end_x := 0.0
		var his := false
		var met: Array = []
		var held_t := 0

		func way(d: int, y: float, out: float) -> void:
			dir_x = d
			lane = y
			end_x = out

		func tick() -> void:
			if done:
				return
			if not rule.tent.fighting():
				smash()
				return
			var p: Player = room.player
			if mode == ROLL:
				super.tick()
				if left <= 0:
					mode = RUN
			elif mode == HELD:
				super.tick()
				held_t += 1
				var pressed: bool = p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) <= 1
				if pressed:
					_back(p)
				elif held_t > 100 or p.state in ["hurt", "knockdown", "dizzy"]:
					smash()
			else:
				_run(p)

		func _run(p: Player) -> void:
			life += 1
			position.x += dir_x * speed * Actor.DT
			position.y = move_toward(position.y, lane, 1.5)
			z = 0.0
			spr.rotation += dir_x * 0.2
			_show()
			if not his and _meets_fist(p):
				_back(p)
				return
			for a in room.actors.duplicate():
				if not is_instance_valid(a) or a.team == Actor.TEAM_NEUTRAL or a in met or (his and a.team == p.team):
					continue
				if a.z > 14.0 or absf(a.position.x - position.x) > 10.0 + a.half_w or absf(a.position.y - position.y) > 13.0 or not a.is_hittable():
					continue
				if a == p and p.state == "guard" and float(p.facing) == -float(dir_x):
					_caught(p)
					return
				_floor(a, p)
			if (position.x - end_x) * dir_x >= 0.0:
				smash()

		func _meets_fist(p: Player) -> bool:
			var ahead := (position.x - p.position.x) * p.facing
			return not p.dead and p.control_enabled and not p.is_airborne() and p.state != "knockdown" and p.facing == -dir_x \
					and ahead >= -4.0 and ahead <= 46.0 and absf(position.y - p.position.y) <= 15.0 \
					and p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) <= int(rule.tent.num("returns", "window", 14.0))

		func _caught(p: Player) -> void:
			hold(p)
			held_t = 0
			_no_mark()
			Audio.sfx("perfect_guard", -4.0)
			room.float_text(p.position + Vector2(0, -66), "CAUGHT!", Color(1.0, 0.86, 0.35))

		func _back(p: Player) -> void:
			his = true
			_let_go()
			mode = RUN
			dir_x = p.facing
			end_x = float(rule.edges()[1 if dir_x > 0 else 0])
			speed = rule.n("speed", 160.0) * rule.tent.num("returns", "speed", 1.3) * 1.3
			met.clear()
			_no_mark()
			Audio.sfx("weapon_hit_blunt", 0.0, 0.05)
			room.spawn_fx("hit_heavy", position + Vector2(0, -14), 0.0)
			room.float_text(p.position + Vector2(0, -66), "RETURN!", Color(1.0, 0.86, 0.35))
			room.do_hitstop(4)
			rule.tent.show.small("return")
			rule.tent.show.air("return")

		func _floor(a: Actor, p: Player) -> void:
			met.append(a)
			var part: float = rule.n("back", 0.3) if his else rule.n("hit", 0.08)
			var who: Actor = p if his else room.hazard_actor
			var res: String = a.receive_hit(who, {"power": 0.0, "kb": 120.0, "launch": 170.0, "knockdown": true, "unblockable": true, "hitstun": 30,
					"sfx": "weapon_hit_blunt", "fx": "hit_heavy", "hitstop": 4, "shake": 2}, a.max_hp * part / a.defense_factor(), dir_x)
			if his and res != "miss":
				room.trick.emit("thrown", a, res, true)

		func _no_mark() -> void:
			if is_instance_valid(mark):
				mark.cancel()
			mark = null

		func smash() -> void:
			_no_mark()
			super.smash()

		func _exit_tree() -> void:
			_no_mark()
			super._exit_tree()

# ---------------------------------------------------------------- evening 8: they take turns
class Turns extends BtRule:
	var heard: Dictionary = {}
	var cool := 0

	func tick() -> void:
		tent.hint_once("bt_hint_8")
		cool -= 1
		for a in room.actors:
			if a is Enemy and a.team == Actor.TEAM_ENEMY and not heard.has(a.get_instance_id()):
				heard[a.get_instance_id()] = a
				a.damaged.connect(_hurt)

	## Something has landed on one of them: was it hers? One swing of the bat is one turn, however many it meets.
	func _hurt(a: Actor, _amount: int) -> void:
		if cool > 0 or resting or not tent.fighting() or not a.last_attacker is NPC or a.last_attacker.npc_id != "tess":
			return
		cool = 12
		tent.show.turn()
		tent.show.add(tent.num("company", "tess_points", 3.0))

	func end() -> void:
		for a in heard.values():
			if is_instance_valid(a) and a.damaged.is_connected(_hurt):
				a.damaged.disconnect(_hurt)
		heard.clear()
