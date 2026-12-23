extends CallWork
## MIND THE SHOP: the shutter of a shop has a hundred percent, and every second man who comes bashes at it until somebody hits him.
## It holds as long as the record plays: when the song is over nobody wants in any more. Nobody near it: ACTION puts Nico's back
## against it and eight percent of the dents come out again. Now and then the keeper opens the window upstairs ("WINDOW!"), and what
## the shop has in plenty comes down on a golden ring beside the door; whoever of them stands in it lies flat. Nico only gets wet.
## No form B. The second bell is not the record (that is the clock here) but how many have gone down.

const DOOR_Y := 226.0

var hp := 100.0
var x := 0.0
var _front: Front
var _sent := 0
var _side := 1
var _next := 0
var _window := 0
var _window_side := 1
var _group := 0
var _brace := 0                      # ticks he has had his back to it, 0 = he does not
var _hurt_at := 0

func dress(_r: Node) -> void:
	x = float(row.x[0])
	_next = int(n("first", 200.0))
	_window = int(n("window", 720.0) * 0.6)
	_front = Front.new()
	_front.position = Vector2(x, 217)
	_front.z_index = -8
	room.add_thing(_front, room)
	# two of them are at it already: one glance, and he knows what this is about
	var ids := crew(3)
	for i in 2:
		var e := put(ids[i], Vector2(x - 34.0 + i * 68.0, 250), {"group": 0, "loud": i == 1})
		_sent += 1
		if i == 0:
			_bash_at(e)
		else:
			e.hold = true
	EdgeMark.put(room, func(): return [[x, "%d%%" % _pct()]])

func play() -> String:
	if not await until(func(): return hp <= 0.0 or calls.clock <= 0):
		return "lost"
	_stop_brace()
	if hp > 0.0:
		return "won"
	Audio.sfx("shutter_rise")
	room.shake(6)
	_front.up = true
	for e in standing():
		off_work(e)
		e.hold = true
		e.scripted_anim = "victory"
	air(str(row.get("gone", "")).get_slice(".", 0) + ".")      # "Suds let them in after all."
	await wait(110)
	return "lost"

func _pct() -> int:
	return ceili(clampf(hp, 0.0, 100.0))

func _bash_at(e: Enemy) -> void:
	# two have room before it, the third one fights
	var left := standing().any(func(m): return m != e and job(m).get("side", 0) == -1)
	var right := standing().any(func(m): return m != e and job(m).get("side", 0) == 1)
	if left and right:
		return
	var s := -1 if (e.position.x < x and not left) or right else 1
	to_work(e, Vector2(x + s * 20.0, DOOR_Y), "swing" if e.held != "" else "punch_c", -s)
	job(e)["side"] = s

func _bash(e: Enemy) -> void:
	var how := "heavy" if e.arche_id == "heavy" else ("weapon" if e.arche_id == "weapon" else "hit")
	hp -= n(how, 3.0)
	_front.hit(hp)
	Audio.sfx("metal_clang", -9.0, 0.12)
	if hp < 40.0:
		tess("low")

func tick() -> void:
	var here := standing()
	var every := int(n("bash", 60.0))
	for e in here:
		if e.hold and room.ticks % 20 == 0 and absf(e.position.x - nico.position.x) < 150.0:
			notice()
		if at_work(e) and hp > 0.0:
			stroke(e, every)
			if int(job(e).t) % every == 9:
				_bash(e)
	_next -= 1
	if here.is_empty():
		_next = mini(_next, int(n("empty", 100.0)))
	if _next <= 0 and here.size() < most():
		_next = int(n("every_5" if heat >= 5 else "every", 420.0))
		_send()
	_window -= 1
	if _window <= 0 and calls.clock > 200:
		_window = int(n("window", 720.0))
		_open_window()
	_brace_tick(here)
	var left := float(calls.clock) / maxf(1.0, calls.long)
	if left < 0.5:
		tess("half")
	if calls.clock < 720:
		tess("last")

func _send() -> void:
	var ids := crew(3)
	if _sent % 4 == 0:
		_group += 1
	var e := send(ids[_sent % 3], _side, {"group": _group, "loud": _sent % 4 == 1})
	_side = -_side
	if _sent % 2 == 0:
		_bash_at(e)
	_sent += 1

# ---------------------------------------------------------------- his back against it
func _brace_tick(here: Array) -> void:
	var p := nico
	if _brace > 0:
		_brace += 1
		if p.hp < _hurt_at or not p.state in ["idle", "walk"]:
			_stop_brace()
		elif _brace > int(n("brace", 45.0)):
			hp = minf(hp + n("mend", 8.0), n("mend_to", 90.0))
			_front.mend(hp)
			Audio.sfx("metal_clang", -4.0, 0.0)
			room.float_text(p.position + Vector2(0, -60), "+%d%%" % int(n("mend", 8.0)), UIKit.CASHC)
			_stop_brace()
		return
	var free: bool = hp < n("mend_to", 90.0) and not here.any(func(e): return absf(e.position.x - x) < n("near", 70.0) and e.state != "knockdown")
	if not free:
		room.withdraw("brace")
	elif not room.offers.any(func(o): return o.id == "brace"):
		room.offer("brace", short("call brace"), short("call brace"), Vector2(x, 236), _begin_brace, Vector2(34, 24))

func _begin_brace() -> void:
	room.withdraw("brace")
	_brace = 1
	_hurt_at = nico.hp
	nico.position = room.clamp_ground(Vector2(x, 226))
	nico.facing = 1
	nico.set_calm({"speed": 0.0, "pose": "lean" if nico.has_pose("lean") else "guard", "act": false})

func _stop_brace() -> void:
	if _brace > 0 and nico != null:
		nico.set_calm({})
	_brace = 0

# ---------------------------------------------------------------- WINDOW!
func _open_window() -> void:
	var what := str(row.get("throws", ""))
	var at := Vector2(x + _window_side * randf_range(90.0, 130.0), randf_range(244.0, 268.0))
	at.x = clampf(at.x, 50.0, room.width - 50.0)
	_window_side = -_window_side
	_front.window = 150
	room.call_from(Vector2(x, 128), short("call window").replace("{what}", what.capitalize() if what == "" else what[0].to_upper() + what.substr(1)), 1.9, Color(1.0, 0.90, 0.55))
	Audio.sfx("windows_on")
	var open: Array = [n("window_open", 80.0), n("window_open", 80.0) * 1.35]
	var h := LaneHazard.ring(room, at, Vector2(44, 18), {"warn": [warn(open), warn(open)], "lock": 20, "look": "gold", "team": Actor.TEAM_ENEMY,
			"act": "hit", "share": n("window_hurt", 0.12), "jump": 0.0})
	h.locked.connect(func():
		if alive():
			room.add_thing(Falling.new().fill(room, what, at)))
	h.struck.connect(func(who): _landed(what, at, who))

func _landed(what: String, at: Vector2, who: Array) -> void:
	if not alive():
		return
	Audio.sfx(str(Falling.STUFF.get(what, Falling.STUFF["soup"])[4]))
	if not who.is_empty():
		room.shake(4)
		room.float_text(at + Vector2(0, -60), short("call window hit", who.size()), UIKit.MUSTARD)
	elif pow((nico.position.x - at.x) / 50.0, 2.0) + pow((nico.position.y - at.y) / 22.0, 2.0) < 1.0:
		room.call_from(Vector2(x, 128), short("call window nico"), 1.6)

# ---------------------------------------------------------------- the bells and the count
func share() -> float:
	return 1.0 - float(calls.clock) / maxf(1.0, calls.long) if hp > 0.0 else 0.0

func second() -> Array:
	var want := int(n("men", 8.0))
	return [short("call bell men", want), 2 if down() >= want else 1]

func care() -> Array:
	return [short("call bell shutter", int(n("keep", 70.0))), 1 if hp > n("keep", 70.0) else 0]

func counter() -> Array:
	return [short("call count shutter", _pct()), ""]

func clear() -> void:
	_stop_brace()

## The shutter itself: slats that bend where they are hit, the dents over it, and a light above when somebody opens the window.
class Front extends Node2D:
	const W := 46.0
	const H := 60.0
	var hp := 100.0
	var window := 0
	var up := false                  # it has been pushed up: he has lost
	var _shake := 0
	var _shine := 0
	var _lift := 0.0

	func _ready() -> void:             # it gets dark with the street, like everything that is painted
		add_to_group(SpriteLib.THINGS)
		SpriteLib.shade_thing(self)

	func hit(now: float) -> void:
		hp = now
		_shake = 8
		queue_redraw()

	func mend(now: float) -> void:
		hp = now
		_shine = 16
		queue_redraw()

	func tick() -> void:
		if _shake > 0 or _shine > 0 or window > 0 or up:
			_shake = maxi(0, _shake - 1)
			_shine = maxi(0, _shine - 1)
			window = maxi(0, window - 1)
			_lift = move_toward(_lift, 0.75, 0.03) if up else 0.0
			queue_redraw()

	func _draw() -> void:
		var off := Vector2(1.4 if _shake % 2 == 1 else 0.0, 0.0)
		var bend := clampf((100.0 - hp) / 100.0, 0.0, 1.0)
		draw_rect(Rect2(-W * 0.5 - 3, -H - 5, W + 6, H + 5), Color("171120"))
		if up:
			draw_rect(Rect2(-W * 0.5, -H, W, H), Color("e8b860"))          # the shop is open, whether it wants to or not
		var rows := 12
		var h := H / rows
		for i in rows:
			var y := -H + i * h
			if y + h > -H * _lift:
				continue
			var deep := bend * 5.0 * sin(PI * (i + 0.5) / rows)
			var c := Color("7b8494") if i % 2 == 0 else Color("6a7282")
			var pts := PackedVector2Array([off + Vector2(-W * 0.5, y), off + Vector2(0, y + deep), off + Vector2(W * 0.5, y),
				off + Vector2(W * 0.5, y + h - 0.8), off + Vector2(0, y + h - 0.8 + deep), off + Vector2(-W * 0.5, y + h - 0.8)])
			draw_colored_polygon(pts, c.darkened(0.25 * bend).lightened(0.3 * _shine / 16.0))
			draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2]]), Color(1, 1, 1, 0.22), 0.8)
		draw_rect(Rect2(-W * 0.5 - 4, -H - 9, W + 8, 7), Color("2c2438"))
		if not up and hp <= 80.0:
			var step := clampi(int((80.0 - hp) / 20.0), 0, 3)
			if SpriteLib.has_thing("shutter_dent"):
				SpriteLib.draw_thing(self, "shutter_dent", step, off)
			else:
				for i in (step + 1) * 2:
					var at := off + Vector2(-15.0 + (i * 17) % 32, -46.0 + (i * 23) % 38)
					draw_circle(at, 4.0, Color("454c5a"))
					draw_arc(at, 4.0, 0.4, 2.6, 8, Color(1, 1, 1, 0.35), 1.0)
		if window > 0:
			var a := minf(1.0, window / 20.0)
			draw_rect(Rect2(-13, -100, 26, 24), Color(0.09, 0.06, 0.12, a))
			draw_rect(Rect2(-11, -98, 22, 20), Color(1.0, 0.82, 0.45, a))
			draw_circle(Vector2(0, -87), 4.4, Color(0.16, 0.10, 0.18, a))
			draw_rect(Rect2(-7, -83, 14, 5), Color(0.16, 0.10, 0.18, a))

## What a shop has in plenty, on its way down.
class Falling extends Node2D:
	## color, width, height, how many, how it sounds
	const STUFF := {"wet towels": [Color("f2ead8"), 13.0, 7.0, 6, "splash"], "soup": [Color("d8963c"), 3.0, 9.0, 14, "splash"],
		"a sack of bolts": [Color("9aa4b4"), 4.0, 4.0, 16, "bolt_drop"], "umbrellas": [Color("8c2f45"), 3.0, 22.0, 6, "wood_knock"],
		"a bucket of minnows": [Color("b9d6e4"), 8.0, 3.0, 14, "tuna_slap"]}
	const FALL := 20
	var room: Node
	var bits: Array = []
	var t := 0
	var col := Color.WHITE
	var box := Vector2(6, 6)

	func fill(r: Node, what: String, at: Vector2) -> Falling:
		room = r
		var s: Array = STUFF.get(what, STUFF["soup"])
		position = at
		col = s[0]
		box = Vector2(s[1], s[2])
		for i in int(s[3]):
			bits.append([Vector2(randf_range(-36, 36), randf_range(-13, 13)), randf_range(0.0, 7.0), randf_range(-0.25, 0.25), randf_range(0, TAU)])
		return self

	func tick() -> void:
		t += 1
		if t > 150:
			modulate.a -= 0.04
		if modulate.a <= 0.0:
			room.remove_thing(self)
			return
		if t < 40 or t > 150:
			queue_redraw()

	func _draw() -> void:
		for b in bits:
			var k := clampf((t - float(b[1])) / FALL, 0.0, 1.0)
			var up := 130.0 * (1.0 - k * k)
			draw_set_transform(b[0] + Vector2(0, -up), float(b[3]) + float(b[2]) * minf(t, FALL + 6), Vector2(1.0, 1.0 if k < 1.0 else 0.6))
			draw_rect(Rect2(-box * 0.5 - Vector2(0.8, 0.8), box + Vector2(1.6, 1.6)), Color("1a1226"))
			draw_rect(Rect2(-box * 0.5, box), col)
		draw_set_transform(Vector2.ZERO)
