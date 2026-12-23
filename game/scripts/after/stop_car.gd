extends LineStop
## RUNAWAY: a fight on a handcar without brakes, through the whole bore, from x 1340 to the buffers at x 120. What happens, in order:
##
##   0 s    he stands in the middle of the deck, two of them pump the handle. It creaks, it starts.
##   2 s    "No brakes." The two let go of the handle and turn round. The car is slow, the lamps go by one at a time.
##   6 s    the first one jumps on from the wall; four more follow, one every five seconds, at whichever end has room.
##   8 s    the first trunk on the rails: the front of the deck turns red, the trunk comes nearer. Any blow there sends it to the wall;
##          otherwise a bump, everybody falls, and whoever stood at the back is left behind. Three more, each nearer to the last.
##   all the time it gets faster: the wheels sing higher, girders whip past in front, the light of the lamps sweeps over the deck.
##          Whoever lands beside the deck stays where he is, and minds the gap. Nico has a rail: he cannot fall off.
##   30 s   the buffers. Everything stops, except everybody. Whoever is still there has arrived.
##
## The deck is Room.carry_rect; it carries whoever stands on it, and this file carries Nico through the air as well, or he would jump off
## his own car. Whoever of them is in the air is not carried: that is how one gets rid of them. It cannot be lost except by lying down.

const FROM := 1340.0
const TO := 122.0
const HALF := 95.0                   # half the deck
const DEPTH := Vector2(252, 310)     # of the deck, on the ground plane
const TRUNKS := [1060.0, 800.0, 520.0, 270.0]
const EDGE := 48.0                   # as much of the deck is the front, for a blow at a trunk

var car: Car = null
var v := 0.0
var trunks: Array = []               # AfterThing, null = dealt with
var strip: LaneHazard = null
var going := false
var _walk := Vector2.ZERO
var _t := 0
var _sent := 0
var _team: Array = []
var _air: Array = []                 # those who are jumping on: they go with the car until they have landed
var _next := 0                       # which trunk

func setup() -> void:
	_walk = Vector2(room.walk_top, room.walk_bot)
	room.walk_top = DEPTH.x
	room.walk_bot = DEPTH.y
	car = Car.new()
	car.position = Vector2(FROM, DEPTH.x)
	car.place(room)
	nico.position = Vector2(FROM + 24.0, 286)
	nico.facing = -1
	for i in TRUNKS.size():
		var th := LineProps.thing(room, "trunk_%s" % ["a", "b", "c"][i % 3], Vector2(TRUNKS[i], 284), {"size": Vector2(26, 22), "deep": 40.0,
			"color": [Color("7a5030"), Color("4a7050"), Color("9a4038")][i % 3], "hit": func(_w): _away(i)})
		trunks.append(th)
	_team = ids(int(n("foes", 7.0)))
	for i in 2:
		var e := put(_team[i], Vector2(FROM - 34.0 + 62.0 * i, 262 + 34 * i), {"hold": true})
		e.facing = -1
		e.scripted_anim = "swing" if i == 0 else ""
	_sent = 2
	_frame()
	room._update_camera(true)
	Audio.play_ambient("handcar_loop", -9.0, 0.0, 0.7)

func play() -> Dictionary:
	if not await wait(40):
		return {}
	Audio.sfx("car_jerk")
	going = true
	if men.size() > 0:
		room.call_out(men[0], _say("brakes"), 1.8)
	await until(func(): return down() > 0 or _t > 80)
	notice()
	if not await until(func(): return not going):
		return {}
	var secs := _t / 60
	for e in standing():
		e.lose_heart()
	return {"coins": 3, "secs": secs} if await wait(80) else {}

func _say(key: String) -> String:
	return str(LineProps.words(self, key))

func tick() -> void:
	if car == null or not is_instance_valid(car) or not going:
		return
	_t += 1
	var way := (FROM - car.position.x) / (FROM - TO)
	v = minf(v + 0.5, n("speed", 36.0) * (0.72 + 0.95 * way))
	var step := v / 60.0
	car.position.x -= step
	car.v = v
	if nico.is_airborne():
		nico.position.x -= step
	nico.position.x = clampf(nico.position.x, car.position.x - HALF + 9.0, car.position.x + HALF - 9.0)
	for e in _air.duplicate():
		if not is_instance_valid(e) or e.dead or not e.is_airborne() or e.state != "jump":
			_air.erase(e)
		else:
			e.position.x -= step
	_frame()
	for e in standing():
		if not e.is_airborne() and absf(e.position.x - car.position.x) > HALF + 4.0:
			_left_behind(e)
	if _t % 30 == 0:
		Audio.play_ambient("handcar_loop", -9.0 + 5.0 * way, 0.0, 0.8 + 0.6 * way)
	if _t % 52 == 0:
		Audio.sfx("chain_rattle", -20.0)
		room.impulse(Vector2(0, 1), 0.5 + way)
	if _sent < _team.size() and _t >= int(n("every", 330.0)) * (_sent - 1) - 60 and standing().size() < 4:
		_board()
	_rails()
	if car.position.x <= TO:
		_buffers()

## Room, camera and ground go along. A little margin beside the deck, so that they can fall off it.
func _frame() -> void:
	var x := car.position.x
	room.set_arena(x - HALF - 46.0, x + HALF + 46.0)
	room.carry_rect = Rect2(x - HALF - 2.0, DEPTH.x - 8.0, HALF * 2.0 + 4.0, DEPTH.y - DEPTH.x + 20.0)
	room.carry_v = Vector2(-v, 0) if going else Vector2.ZERO
	room.focus_camera(x - 24.0 - v * 0.9)

func _board() -> void:
	var side := 1.0 if nico.position.x < car.position.x else -1.0
	var e := put(_team[_sent], Vector2(car.position.x + side * randf_range(30.0, 66.0), randf_range(DEPTH.x + 6.0, DEPTH.y - 8.0)))
	_sent += 1
	e.set_state("jump")
	e.z = 74.0
	e.vz = 40.0
	e.vel = Vector2.ZERO
	_air.append(e)
	Audio.sfx("jump", -4.0)
	if _sent == 3 or _sent == 6:
		room.call_out(e, _say("room"), 1.4)

func _left_behind(e: Enemy) -> void:
	if e.position.x < car.position.x:            # before the wheels: he steps aside, politely
		e.position.y = DEPTH.x - 26.0
	room.float_text(Vector2(clampf(e.position.x, room.cam_left() + 60.0, room.cam_right() - 60.0), e.position.y - 56.0), _say("gap"), UIKit.CREAM)
	Audio.sfx("coin", -10.0)
	e.lose_heart()

# ---------------------------------------------------------------- trunks on the rails
func _rails() -> void:
	if _next >= trunks.size():
		return
	var front := car.position.x - HALF
	var th = trunks[_next]
	if not is_instance_valid(th) or th.broken:
		_next += 1
		return
	var far: float = front - th.position.x - 13.0
	if strip == null and far <= v / 60.0 * LaneHazard.warning(n("warn", 90.0)) * room.warn_mult:
		strip = LaneHazard.strip(room, Rect2(front, DEPTH.x - 2.0, EDGE, DEPTH.y - DEPTH.x + 4.0), {"warn": int(n("warn", 90.0)), "act": "mark", "lock": 999, "active": 600, "arrow": Vector2.RIGHT, "warn_sfx": "car_bell"})
	if strip != null:
		strip.position.x = front + EDGE * 0.5
		if nico.state == "attack" and nico.facing < 0 and nico.position.x < front + EDGE + 6.0 and nico.attack_phase() >= 1 and far < 58.0:
			_away(_next)
			return
	if far <= 0.0:
		_bump(th)

## It flies against the wall and says where it was going.
func _away(i: int) -> void:
	var th: AfterThing = trunks[i]
	if not is_instance_valid(th) or i != _next:
		return
	trunks[i] = null
	_next += 1
	_no_strip()
	Audio.sfx("weapon_hit_blunt", 1.0)
	Audio.sfx("crate_break", -3.0, 0.04, 0.9)
	room.do_hitstop(5)
	room.spawn_debris("debris_wood", th.position + Vector2(0, -12))
	room.float_text(th.position + Vector2(20, -44), _say("away"), UIKit.MUSTARD)
	th.on_hit = Callable()
	var tw := th.create_tween().set_parallel(true)
	tw.tween_property(th, "position", Vector2(th.position.x - 70.0, 218), 0.45)
	tw.tween_property(th, "lift", 58.0, 0.22).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(th, "lift", 0.0, 0.23).set_delay(0.22).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)

func _no_strip() -> void:
	if is_instance_valid(strip):
		strip.cancel()
	strip = null

func _bump(th: AfterThing) -> void:
	trunks[_next] = null
	_next += 1
	if room.dry and is_instance_valid(strip):            # RAIN: no trunk touches him; the others fall as ever
		room.spared.emit(strip)
	_no_strip()
	room.spawn_debris("debris_wood", th.position + Vector2(0, -10))
	th.gone()
	Audio.sfx("car_jerk", 2.0)
	Audio.sfx("crate_break")
	room.shake(7)
	v *= 0.72
	_fall(n("share", 0.05), 150.0, [] if room.dry else [nico])

## Everybody on the deck falls, backwards.
func _fall(share: float, high: float, him: Array) -> void:
	for a in standing() + him:
		if a.is_airborne() or not a.is_hittable() or absf(a.position.x - car.position.x) > HALF + 6.0:
			continue
		a.receive_hit(room.hazard_actor, {"power": 0.0, "kb": 150, "launch": high, "knockdown": true, "unblockable": true, "hitstun": 30, "sfx": "punch_heavy", "hitstop": 3},
			a.max_hp * share / a.defense_factor(), 1)

func _buffers() -> void:
	going = false
	v = 0.0
	car.v = 0.0
	car.position.x = TO
	_frame()
	Audio.play_ambient("", 0.0, 0.5)
	Audio.sfx("gate_squeal", -2.0, 0.0, 0.8)
	Audio.sfx("car_jerk", 3.0)
	Audio.sfx("gong_soft", -6.0)
	room.shake(9)
	_fall(0.0, 170.0, [nico])
	room.big_word(_say("end"), Vector2(room.cam_x - 30.0, 150), 1.4)

func clear() -> void:
	_no_strip()
	going = false
	room.walk_top = _walk.x
	room.walk_bot = _walk.y
	room.carry_v = Vector2.ZERO
	room.carry_rect = Rect2()
	room.release_camera()
	var tone: Array = Content.room(room.room_id).get("ambient_as", [1.0, -10.0])
	Audio.play_ambient(str(Content.room(room.room_id).get("ambient", "")), float(tone[1]), 0.0, float(tone[0]))
	LineProps.sweep(room)

## The car: planks to stand on, behind them the handle and somebody's lunch, before them rail and wheels, and what flies past.
class Car extends LineProps.Drawn:
	const TOP := 152.0                   # texture row where the planks end and the red rail begins
	var v := 0.0
	var turn := 0.0
	var back: Part
	var lip: Part
	var rush: Rush

	func place(r: Node) -> void:
		var at := position
		put(r, at, -6)
		back = Part.new()
		back.put(r, at, 0)
		lip = Part.new()
		lip.front = true
		lip.put(r, at + Vector2(0, DEPTH.y - DEPTH.x + 4.0), 0)
		rush = Rush.new()
		rush.car = self
		rush.put(r, Vector2.ZERO, 24)

	func tick() -> void:
		super()
		turn += v / 60.0 * 0.16
		for p in [back, lip]:
			p.position.x = position.x
			p.frame = int(turn) % 8

	func _draw() -> void:
		var deep := DEPTH.y - DEPTH.x + 3.0
		ellipse(Vector2(0, deep + 15.0), HALF + 14.0, 9.0, Color(0.03, 0.02, 0.05, 0.6))
		var th := SpriteLib.thing("handcar")
		if th.is_empty():
			draw_rect(Rect2(-HALF, 0, HALF * 2.0, deep), Color("7a5232"))
		else:
			_boards(deep)
		for lx in [80, 240, 400, 560, 720, 880, 1040, 1200, 1360]:      # the lamps of the tunnel, one after the other
			var d: float = lx - position.x
			for k in 5:
				var w := 34.0 - k * 6.0
				var x0 := clampf(d - w, -HALF, HALF)
				var x1 := clampf(d + w, -HALF, HALF)
				if x1 > x0:
					draw_rect(Rect2(x0, 0, x1 - x0, deep), Color(1.0, 0.82, 0.45, 0.07))

	## Seen from above the boards run along the car, a little narrower at the back; the light falls on the near ones.
	func _boards(deep: float) -> void:
		var step := deep / 8.0
		for i in 8:
			var a := HALF - 7.0 + 7.0 * i / 8.0
			var b := HALF - 7.0 + 7.0 * (i + 1) / 8.0
			var y := step * i
			var c := Color("6e4a2e").lerp(Color("936640"), i / 7.0)
			draw_colored_polygon(PackedVector2Array([Vector2(-a, y), Vector2(a, y), Vector2(b, y + step), Vector2(-b, y + step)]), c.darkened(0.07 * ((i * 5) % 3)))
			draw_line(Vector2(-b, y + step), Vector2(b, y + step), Color(0.16, 0.09, 0.06, 0.85), 1.1, true)
			draw_line(Vector2(-a, y + 1.2), Vector2(a, y + 1.2), Color(1.0, 0.86, 0.6, 0.13), 1.0, true)
			for k in 2:                                       # where two boards meet, a nail on each side
				var x := -a + fposmod(i * 0.618 + k * 0.5, 1.0) * a * 2.0
				draw_line(Vector2(x, y + 1), Vector2(x, y + step), Color(0.16, 0.09, 0.06, 0.8), 1.1, true)
				draw_circle(Vector2(x - 3.0, y + step * 0.5), 0.8, Color(0.2, 0.13, 0.1), true, -1.0, true)
				draw_circle(Vector2(x + 3.0, y + step * 0.5), 0.8, Color(0.2, 0.13, 0.1), true, -1.0, true)

	class Part extends LineProps.Drawn:
		var front := false
		var frame := 0
		func _draw() -> void:
			var th := SpriteLib.thing("handcar")
			if th.is_empty():
				draw_rect(Rect2(-HALF, 0, HALF * 2.0, 15) if front else Rect2(-14, -40, 28, 40), Color("8a3428"))
				return
			var rows := Vector2(TOP, th.h - TOP) if front else Vector2(0, TOP)
			var up := 0.0 if front else -TOP / 3.0 + 9.0
			if front:                                     # the ends of the boards, then rail and wheels
				for i in 9:
					var w := HALF * 2.0 / 9.0
					draw_texture_rect_region(th.tex, Rect2(-HALF + i * w, -1.0, w + 0.3, 6.0), Rect2(366, 134, 62, 18))
				up = 5.0
			draw_texture_rect_region(th.tex, Rect2(-HALF, up, HALF * 2.0, rows.y / 3.0), Rect2(frame * th.w, rows.x, th.w, rows.y))

	## Speed: dust that streaks over the floor, and girders so near that they are only a shadow going by.
	class Rush extends LineProps.Drawn:
		var car: Car
		var run := 0.0
		func tick() -> void:
			super()
			run += car.v / 60.0
		func _draw() -> void:
			var fast := clampf(car.v / 58.0, 0.0, 1.0)
			if fast < 0.05:
				return
			var x0: float = room.cam_left() - 40.0
			var wide: float = room.cam_right() - x0 + 80.0
			for i in 34:
				var near := 0.4 + 0.6 * fposmod(i * 0.618, 1.0)
				var x := x0 + fposmod(i * 97.0 + run * (5.0 + 6.0 * near), wide)
				var y := 334.0 + 22.0 * fposmod(i * 0.37, 1.0) if i % 3 > 0 else 222.0 + 24.0 * fposmod(i * 0.53, 1.0)
				draw_line(Vector2(x, y), Vector2(x + (26.0 + 44.0 * near) * fast, y), Color(1.0, 0.90, 0.68, (0.10 + 0.16 * near) * fast), 1.4, true)
			for i in 2:
				var gx := x0 - 60.0 + fposmod(run * 8.0 + i * 410.0, 820.0 + 0.0 * wide)
				for k in 3:
					draw_rect(Rect2(gx - 11.0 + k * 4.0 - 14.0 * fast, -30, 30.0 + 28.0 * fast - k * 8.0, 420), Color(0.03, 0.02, 0.04, 0.17))
			if t % 9 < 4 and fast > 0.55:
				for s in [-64.0, 72.0]:                       # the wheels do not like it
					for k in 4:
						draw_line(Vector2(car.position.x + s + 6 * k, 326 - k), Vector2(car.position.x + s + 16 + 9 * k, 320 - 5.0 * fposmod(t * 0.37 + k * 0.4, 1.0)), Color(1.0, 0.85, 0.4, 0.8), 1.3, true)
