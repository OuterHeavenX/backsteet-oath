extends CallKind
## AFTER HIM!: somebody runs through three streets with something that is not his, and Nico after him (the stick alone runs). He is a
## little slower than Nico, and whatever he carries stops him now and then. One blow in every street makes him fall and lose something
## he wears; then he is too quick for the rest of that street. The third hold is the end of it. If he still runs when the last street is
## over, he turns round with two friends, weaker by a third for every hold. Now and then he rolls something back along his lane.
## When Nico is far behind he waits a moment, out of breath; whoever does not come at all has lost him.
##
## Form B, hide and seek: in the second street he is nowhere. He sits behind one of three things, and it sneezes.

const HATS := "woolcap"
const SHED := ["call shed 1", "call shed 2", "call shed 3"]
const ROLLS := {"uptown": "trunk", "floodgate": "tire", "ironworks": "tire", "underline": "trash_can", "old_quarter": "trash_can"}

var leg := 0
var dir := 1
var x0 := 0.0
var x1 := 0.0
var holds := 0
var held_here := false
var clean := true                    # the bell: a hold in every street so far
var lead := 150.0
var mode := ""                       # run, held (he lies there), spurt, gone (out of this street), corner, hide, away (lost)
var thief: Enemy = null
var loot: AfterThing = null
var bike: AfterThing = null
var _covers: Array = []              # form B: [thing, is he behind it, looked at]
var _lane := 281.0
var _stop := 0                       # ticks he stands because of what he carries
var _next_stop := 0
var _throw := 0
var _wait := 0                       # ticks he has waited for Nico in this street
var _gone_t := 0                       # ticks since he left this street
var _t := 0
var _stuck := 0
var _last_x := 0.0
var _thirds := 0
var _sign := 0
var _trail: Trail = null

func also() -> String:
	return "BF"

func quirk() -> String:
	return str(row.get("quirk", ""))

func dress(_r: Node) -> void:
	var way: Array = row.route[leg]
	x0 = float(way[1])
	x1 = float(way[2])
	dir = 1 if x1 > x0 else -1
	mode = "run"
	thief = null
	loot = null
	bike = null
	_covers = []
	held_here = false
	_stop = 20 if leg == 0 else 0    # he looks round first, and sees who has come
	_next_stop = int(n("stop_every", 300.0) * 0.55)
	_throw = int(n("throw", 240.0) * 0.7)
	_wait = 0
	_gone_t = 0
	_t = 0
	_stuck = 0
	_thirds = 0
	var p := nico
	p.always_run = true
	p.facing = dir
	if quirk() == "feathers":
		_trail = Trail.new()
		_trail.z_index = -6
		room.add_thing(_trail, room)
	if leg > 0:                      # two of his friends stand in the way, one lane each
		for i in 2:
			var at := Vector2(lerpf(x0, x1, (i + 1) / 3.0), [250.0, 312.0][(i + leg) % 2])
			put(crew(2)[i], at, {"hold": true, "group": 1 + leg})
	if leg == 1 and form() == "B" and str(row.get("hide", [""])[0]) == room.room_id:
		_hide()
	else:
		_enter(p.position.x + dir * (float(n("lead", 150.0)) if leg == 0 else clampf(lead, 130.0, 260.0)))
	EdgeMark.put(room, _where)

func _enter(x: float) -> void:
	x = clampf(x, 14.0, room.width - 14.0)
	_lane = _best_lane(Vector2(x, 281.0))
	thief = put(one("F"), Vector2(x, _lane), {"hp_mult": n("last_hp", 1.6), "hold": true, "group": 0, "drops": []})
	thief.facing = dir
	thief.liftable = false
	thief.min_hp = 1
	thief.lie_time = int(n("fall", 40.0))
	if thief.hat == "" and holds == 0:
		thief.wear_hat(HATS)
	elif holds > 0:
		thief.wear_hat("")
	var pic := "loot_" + str(row.get("loot", "")).get_slice(" ", str(row.get("loot", "")).get_slice_count(" ") - 1).to_lower()
	pic = {"loot_foghorn": "loot_horn", "loot_two": "loot_book"}.get(pic, pic)
	loot = AfterThing.put(room, pic, thief.position, {"size": {"loot_tuba": Vector2(34, 30), "loot_anchor": Vector2(24, 24), "loot_book": Vector2(16, 12),
			"loot_gloria": Vector2(20, 30), "loot_horn": Vector2(30, 22), "loot_portrait": Vector2(34, 42)}.get(pic, Vector2(24, 24)), "color": Color("c8963c")})
	if quirk() == "wheels":
		bike = AfterThing.put(room, "moved_bike", thief.position)
		bike.flip = dir < 0
	_carry()

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		if mode == "away":
			await wait(70)
			return "lost"
		if holds >= 3:
			return "won"
		if mode == "corner" and (thief == null or not is_instance_valid(thief) or thief.dead or thief.counted):
			return "won"
		if mode == "gone" and absf(nico.position.x - x1) < 60.0:
			lead = clampf(_gone_t * 0.5 + 120.0, 130.0, 260.0) if not held_here else n("lead", 150.0)
			clean = clean and held_here
			leg += 1
			var next: Array = row.route[leg]
			var from := 1 if float(next[2]) > float(next[1]) else -1
			if not await calls.go_on(str(next[0]), "x:%d" % int(float(next[1]) + from * 30.0), r):
				return "lost"
	return "lost"

# ---------------------------------------------------------------- the runner
func tick() -> void:
	_t += 1
	if mode == "hide":
		_hide_tick()
		return
	if mode == "gone":
		_gone_t += 1
		if _gone_t > int(n("give_up", 1200.0)):
			_away()
		return
	if thief == null or not is_instance_valid(thief) or mode in ["corner", "away"]:
		_carry()
		return
	lead = (thief.position.x - nico.position.x) * dir
	if mode == "run" and thief.state in ["hurt", "knockdown", "dizzy", "carried", "thrown"]:
		_hold()
	if mode == "held":
		thief.led = Vector2.ZERO
		if thief.state in ["idle", "walk"]:
			mode = "spurt"
			thief.team = Actor.TEAM_NEUTRAL
	if mode in ["run", "spurt"] and thief.state in ["idle", "walk", "run"]:
		_run()
	for e in standing(1 + leg):
		if e.hold and absf(e.position.x - nico.position.x) < 90.0:
			e.hold = false
	_carry()

func _run() -> void:
	thief.hold = true
	var speed := nico.run_speed * (n("spurt", 1.25) if mode == "spurt" else n("pace", 0.9))
	var rest := (x1 - thief.position.x) * dir
	if mode == "run":
		if _stop > 0:
			_stop -= 1
			_stand()
			return
		_next_stop -= 1
		if quirk() == "polite":
			if _thirds < 2 and rest < absf(x1 - x0) * (2 - _thirds) / 3.0:
				_thirds += 1
				_quirk_stop()
				return
		elif _next_stop <= 0:
			_next_stop = int(n("stop_every", 300.0))
			_quirk_stop()
			return
		if lead > n("waits_at", 300.0) and rest > 30.0:
			_wait += 1
			if _wait == 30:
				tess("far")
			if _wait > int(n("far_ticks", 300.0)):
				_away()
			_stand("dizzy" if _wait % 160 < 110 else "victory")
			thief.facing = -dir if _wait % 160 >= 110 else dir
			return
		_throw -= 1
		if _throw <= 0 and lead > 70.0 and lead < 290.0 and rest > 200.0:
			_throw = int(n("throw", 240.0))
			_roll_back()
	if rest <= 18.0:                 # as far as the wall of the street lets anybody go
		_end_of_street()
		return
	# his lane: he changes it now and then, and in time when something stands there
	if _t % (170 if mode == "run" else 90) == 0 and quirk() != "wheels":
		_lane = _best_lane(thief.position, true)
	elif _t % 8 == 0 and not _free(thief.position, _lane):
		_lane = _best_lane(thief.position)
	_stuck = _stuck + 1 if absf(thief.position.x - _last_x) < 0.4 else 0
	_last_x = thief.position.x
	if _stuck > 20:
		_lane = _best_lane(thief.position, true)
		thief.position.x += dir * 2.0
	thief.led = Vector2(dir * speed, clampf((_lane - thief.position.y) * 4.0, -70.0, 70.0))
	thief.facing = dir
	thief.scripted_anim = "idle" if quirk() == "wheels" else "run"
	_on_the_way()

func _stand(pose: String = "talk") -> void:
	thief.led = Vector2.ZERO
	thief.vel = Vector2.ZERO
	thief.scripted_anim = pose

func _free(from: Vector2, y: float) -> bool:
	return room.free_way(Vector2(from.x + dir * 6.0, y), Vector2(clampf(from.x + dir * 110.0, 12.0, room.width - 12.0), y), 9.0)

func _best_lane(from: Vector2, other: bool = false) -> float:
	var lanes := [250.0, 266.0, 282.0, 298.0, 312.0]
	lanes.sort_custom(func(a, b): return absf(a - from.y) < absf(b - from.y))
	var free := lanes.filter(func(y): return _free(from, y))
	if free.is_empty():
		return 282.0
	return free[randi() % free.size()] if other else free[0]

## What he carries stops him: the tuba wants to be tried, the book has a good page, somebody has to go first.
func _quirk_stop() -> void:
	var q := quirk()
	_stop = int(calls.num("chase", "stop_" + q, 45.0))
	match q:
		"honk":
			Audio.sfx("foghorn" if loot.pic == "loot_horn" else "tuba_blat", -2.0)
			loot.shake_t = _stop
		"wheels":
			Audio.sfx("metal_clang", -4.0)
			bike.shake_t = _stop
		"reads":
			Audio.sfx("metal_clang", -2.0)
			room.spawn_fx("stars", Vector2(0, -52), 0.0, thief, _stop)
		"feathers":
			Audio.sfx("cloth", -2.0)
			for i in 6:
				_trail.drop(thief.position + Vector2(randf_range(-14, 14), randf_range(-6, 6)))
	room.call_out(thief, short("call quirk " + q), 1.3)

func _on_the_way() -> void:
	match quirk():
		"honk":
			if _t % 44 == 0 and room.on_screen(thief, 0.0):
				Audio.sfx("tuba_blat" if loot.pic == "loot_tuba" else "bus_horn", -15.0, 0.2)
		"wheels":
			if _t % 60 == 0 and room.on_screen(thief, 0.0):
				Audio.sfx("car_bell", -10.0)
		"feathers":
			if _t % 11 == 0:
				_trail.drop(thief.position + Vector2(-dir * 8.0, randf_range(-3, 3)))
		"reads":
			loot.lift = 30.0 + thief.z

func _carry() -> void:
	if loot == null or not is_instance_valid(loot) or thief == null or not is_instance_valid(thief) or mode == "corner":
		return
	var low := thief.state in ["knockdown", "getup"]
	var in_front := quirk() in ["wheels", "reads"]
	loot.position = thief.position + Vector2(dir * (15.0 if quirk() == "wheels" else 12.0) if in_front else -dir * 6.0, 0.6)
	loot.lift = thief.z + (4.0 if low else ({"wheels": 20.0, "reads": 26.0}.get(quirk(), 38.0)))
	loot.flip = dir < 0
	if quirk() == "feathers":
		loot.frame = (_t / 24) % 2
	if bike != null and is_instance_valid(bike):
		bike.position = thief.position + Vector2(0, 0.4)
		bike.rotation = dir * 0.5 if low else (0.12 * sin(_t * 0.6) if _stop > 0 else 0.02 * sin(_t * 0.3))

## He has him: he falls, and something of his stays in the street.
func _hold() -> void:
	mode = "held"
	held_here = true
	holds += 1
	_stop = 0
	thief.led = Vector2.ZERO
	thief.scripted_anim = ""
	if not thief.state in ["knockdown", "carried", "thrown"]:
		thief.set_state("knockdown")
		thief.z = maxf(thief.z, 0.5)
		thief.vz = 110.0
		thief.vel = Vector2(dir * 90.0, 0.0)
	if thief.hat != "":
		thief.lose_hat(-dir)
	room.do_hitstop(8)
	room.shake(4)
	Audio.sfx("perfect_guard")
	if quirk() == "honk":
		Audio.sfx("tuba_blat" if loot.pic == "loot_tuba" else "foghorn", -4.0)
	room.big_word(short("call hold", holds), Vector2(room.cam_x, 150), 0.9)
	room.float_text(thief.position + Vector2(0, -62), short(SHED[mini(holds, 3) - 1]), UIKit.CREAM)
	if holds < 3:
		tess("hold" if holds == 1 else "hold2")

func _end_of_street() -> void:
	if leg + 1 < row.route.size():
		mode = "gone"
		if is_instance_valid(loot):
			loot.gone()
		if bike != null and is_instance_valid(bike):
			bike.gone()
		men.erase(thief)
		room.remove_actor(thief)
		thief = null
		return
	# nowhere left to run
	mode = "corner"
	clean = clean and held_here
	nico.always_run = false
	thief.led = Vector2.ZERO
	thief.scripted_anim = ""
	thief.team = Actor.TEAM_ENEMY
	thief.min_hp = 0
	thief.hold = false
	thief.facing = -dir
	thief.hp = maxi(1, int(thief.max_hp * (1.0 - holds / 3.0)))
	loot.position = room.clamp_ground(Vector2(x1 - dir * 6.0, 228.0))
	loot.lift = 0.0 if loot.pic != "loot_book" else 2.0
	if bike != null and is_instance_valid(bike):
		bike.position = loot.position + Vector2(-dir * 10.0, -1.0)
		bike.rotation = 0.0
	room.call_out(thief, short("call corner says"), 1.8)
	for i in 2:
		send(crew(2)[i], -dir, {"group": 9, "loud": i == 1})

func _away() -> void:
	mode = "away"
	if thief != null and is_instance_valid(thief):
		thief.led = Vector2(dir * nico.run_speed * 1.2, 0.0)
		thief.scripted_anim = "run"
	room.big_word(short("call away"), Vector2(room.cam_x, 150), 1.0)

## A bin or a tire comes back along his lane: over it, or out of its way.
func _roll_back() -> void:
	var y := thief.position.y
	var far := 400.0
	var from := nico.position.x + dir * 20.0
	var area := Rect2(minf(from, from + dir * far), y - 13.0, far, 26.0)
	var h := LaneHazard.strip(room, area, {"warn": [maxi(70, warn(n("throw_warn", 70.0))), 95], "front": 220.0, "arrow": Vector2(-dir, 0), "jump": 12.0,
			"team": Actor.TEAM_PLAYER, "share": 0.05, "kb": 60.0, "launch": 110.0, "warn_sfx": "tire_bounce"})
	room.add_thing(Rolling.new().after(h, str(ROLLS.get(place(), "tire"))))

# ---------------------------------------------------------------- form B: hide and seek
func _hide() -> void:
	mode = "hide"
	_sign = int(n("sign", 120.0))
	var kinds := ["barrel", "crate", "trash_can"]
	kinds.shuffle()
	var his := randi() % 3
	for i in 3:
		var at: Vector2 = room.clamp_ground(Vector2(float(row.hide[1][i]), 250.0))
		var c := AfterStand.put(room, kinds[i], at, {"hit": _look.bind(i)})
		c.depth_r = 12.0
		var ring := CombatMarks.Zone.new()
		ring.look(CombatMarks.USE_COL, 24.0, 9.0, 0.5)
		ring.show_behind_parent = true
		c.add_child(ring)
		_covers.append([c, i == his, false, ring])
		room.offer("cover%d" % i, short("call look"), short("call look"), c, _look.bind(null, i), Vector2(30, 24))

func _hide_tick() -> void:
	_sign -= 1
	for c in _covers:
		if not c[1]:
			continue
		if _sign <= 0:
			_sign = int(n("sign", 120.0))
			c[0].shake_t = 24
			room.call_from(c[0].position + Vector2(0, -30), short("call sneeze %d" % (1 + (_t / 120) % 3)), 1.0)
			Audio.sfx("tuba_blat" if quirk() == "honk" else ("car_bell" if quirk() == "wheels" else "wood_knock"), -6.0)
		if _t > int(n("bored", 1300.0)):       # nobody looks for him: he finds that rude
			_out(c[0].position)
			room.call_out(thief, short("call bored"), 1.8)
			return

func _look(_who, i: int) -> void:
	if mode != "hide" or _covers[i][2]:
		return
	var c: Array = _covers[i]
	c[2] = true
	c[3].queue_free()
	room.withdraw("cover%d" % i)
	c[0].on_hit = Callable()
	Audio.sfx("wood_knock")
	if c[1]:
		_out(c[0].position)
		thief.receive_hit(nico, {"power": 0.0, "kb": 120.0, "launch": 150.0, "knockdown": true, "unblockable": true, "hitstun": 30, "sfx": "punch_heavy", "hitstop": 6}, 1.0, dir)
		return
	match (i + leg + holds) % 3:
		0:
			room.call_from(c[0].position + Vector2(0, -34), short("call occupied"), 1.8)
			Audio.sfx("deny", -6.0)
		1:
			var e := put(one("B"), c[0].position + Vector2(dir * 26.0, 8.0), {"group": 1 + leg})
			room.call_out(e, short("call wrong man"), 1.6)
		2:
			for k in 5:
				room.add_thing(Pigeon.new().up(room, c[0].position + Vector2(k * 7.0 - 14.0, 0.0), k))
			Audio.sfx("cloth")

func _out(at: Vector2) -> void:
	for i in 3:
		room.withdraw("cover%d" % i)
		if is_instance_valid(_covers[i][3]) and not _covers[i][2]:
			_covers[i][3].queue_free()
		if is_instance_valid(_covers[i][0]):
			_covers[i][0].on_hit = Callable()
	mode = "run"
	_enter(at.x)
	thief.position = room.clamp_ground(at + Vector2(dir * 18.0, 14.0))
	_lane = thief.position.y

# ---------------------------------------------------------------- what stands at the top, the bell
func _where() -> Array:
	if mode == "hide":
		return _covers.filter(func(c): return not c[2]).map(func(c): return [c[0].position.x, "?"])
	if mode == "gone":
		return [[x1 + dir * 400.0, short("call this way")]]
	if thief != null and is_instance_valid(thief) and not thief.dead:
		return [[thief.position.x, short("call feet", int(absf(thief.position.x - nico.position.x) / 3.0))]]
	return []

func counter() -> Array:
	var loot_word := str(row.get("loot", ""))
	match mode:
		"hide":
			return [short("call count hide"), short("call has").replace("{loot}", loot_word)]
		"gone":
			return [short("call count next"), short("call has").replace("{loot}", loot_word)]
		"corner":
			return [short("call count corner end"), short("call has").replace("{loot}", loot_word)]
	return [short("call count lead", maxi(0, int(lead / 3.0))), short("call has").replace("{loot}", loot_word)]

func care() -> Array:
	return [short("call bell holds"), 2 if holds >= 3 else (1 if clean else 0)]

func share() -> float:
	return clampf((leg + holds) / 5.0, 0.0, 1.0)

func after(won: bool) -> void:
	if not won or loot == null or not is_instance_valid(loot):
		return
	mode = "corner"
	loot.position = room.clamp_ground(nico.position + Vector2(nico.facing * 30.0, 1.0))
	loot.lift = 0.0
	if quirk() == "honk":
		Audio.sfx("tuba_blat" if loot.pic == "loot_tuba" else "foghorn", -3.0)
	room.float_text(loot.position + Vector2(0, -48), str(row.get("loot", "")), UIKit.MUSTARD)
	await wait(40)

func clear() -> void:
	if nico != null:
		nico.always_run = false

# ---------------------------------------------------------------- what rolls, flutters and lies about
## The thing that runs along in front of the strip of a LaneHazard.
class Rolling extends Node2D:
	var h: LaneHazard
	var pic: Dictionary = {}
	var _turn := 0.0

	func after(hazard: LaneHazard, weapon: String) -> Rolling:
		h = hazard
		pic = SpriteLib.weapon_info(weapon)
		position = Vector2(h.front_x(), h.position.y + 1.0)
		visible = false
		return self

	func tick() -> void:
		if h == null or not is_instance_valid(h) or h.over_now:
			modulate.a -= 0.1
			if modulate.a <= 0.0:
				visible = false
			return
		visible = h.t > h.warn
		position = Vector2(h.front_x(), h.position.y + 1.0)
		_turn += 0.2 * signf(h.arrow.x)
		queue_redraw()

	func _draw() -> void:
		var t: Texture2D = pic.texture
		var size := t.get_size() * float(pic.scale)
		var r := maxf(size.x, size.y) * 0.5
		draw_set_transform(Vector2(0, -r * 0.8), _turn)
		draw_texture_rect(t, Rect2(-size * 0.5, size), false)
		draw_set_transform(Vector2.ZERO)

## Feathers in the street: they stay there till morning.
class Trail extends Node2D:
	var all: Array = []

	func drop(at: Vector2) -> void:
		all.append([at, randf() * TAU])
		queue_redraw()

	func tick() -> void:
		pass

	func _draw() -> void:
		for f in all:
			draw_set_transform(f[0], f[1], Vector2(1.0, 0.55))
			draw_line(Vector2(-4, 0), Vector2(4, 0), Color("1a1226", 0.5), 3.6)
			draw_line(Vector2(-3.4, 0), Vector2(3.4, 0), Color("e9e6f0"), 2.4)
		draw_set_transform(Vector2.ZERO)

class Pigeon extends Node2D:
	var room: Node
	var v := Vector2.ZERO
	var t := 0

	func up(r: Node, at: Vector2, i: int) -> Pigeon:
		room = r
		position = at
		v = Vector2(-90.0 + i * 45.0, -110.0 - i % 3 * 24.0)
		return self

	func tick() -> void:
		t += 1
		position += v / 60.0
		z_index = 20
		queue_redraw()
		if t > 200:
			room.remove_thing(self)

	func _draw() -> void:
		var w := 7.0 * sin(t * 0.7)
		draw_line(Vector2(-4, -8), Vector2(5, -9), Color("8f96a8"), 4.0)
		draw_polyline(PackedVector2Array([Vector2(-7, -9 - w), Vector2(0, -9), Vector2(7, -9 - w)]), Color("c3c8d4"), 2.4)
