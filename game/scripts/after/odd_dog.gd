extends OddCall
## EIGHT INCHES: Major, night watch, takes Nico for a walk. He goes in front; whoever pulls has a dog that sits. A cone, a sign, and an
## empty guard booth that has been waiting for somebody like him.

const HOUSE := Vector2(1186, 202)          # the kennel in the picture, and the mat before it
const CONE := Vector2(1096, 250)
const SIGN := 820.0
const BOOTH := Vector2(418, 236)
const SILL := Vector2(418, 213)
const LEASH := 60.0

var dog: NPC
var cone: OddThings.Drawn
var _walks := false
var _goal := 0.0
var _sits := 0
var _idle := 0
var _along := 0
var _leash := false

func dress() -> void:
	dog = person("major", "biscuit", Vector2(HOUSE.x, 226), {"facing": 1})
	dog.scale = Vector2(0.55, 0.55)
	dog.scripted_anim = "sit"
	OddThings.draw(room, Vector2(HOUSE.x, 214.6), kennel)
	room.vis.add_follow_light(dog, 46.0, Color(1.0, 0.86, 0.6), 0.7, Vector2(0, -8), true)      # a small dog in a big night
	cone = OddThings.prop(room, "traffic_cone", CONE)
	OddThings.draw(room, Vector2(0, 0), _line, {"live": true})

## He is not in it: the one in the picture is painted there for good.
static func kennel(n: CanvasItem) -> void:
	n.draw_circle(Vector2(1.0, -13.0), 9.5, Color("171322"), true, -1.0, true)

func _line(n: CanvasItem) -> void:
	if not _leash:
		return
	var a := nico.position + Vector2(nico.facing * 9.0, -20.0)
	var b := dog.position + Vector2(dog.facing * 4.0, -8.0)
	var slack := clampf(1.0 - a.distance_to(b) / LEASH, 0.0, 1.0) * 14.0
	var pts := PackedVector2Array()
	for i in 13:
		var s := i / 12.0
		pts.append(a.lerp(b, s) + Vector2(0, sin(s * PI) * slack))
	n.draw_polyline(pts, CombatMarks.INK, 2.6, true)
	n.draw_polyline(pts, Color("c8323c"), 1.3, true)

func play() -> bool:
	if await choose([{"word": k.short("odd leash"), "at": Vector2(HOUSE.x, 236), "reach": Vector2(40, 60), "stand": Vector2(HOUSE.x + 32.0, 240)}]) < 0:
		return false
	_leash = true
	Audio.sfx("chain_rattle", -14.0, 0.0, 1.5)
	if not await _bark() or not await _stroll_to(CONE.x + 22.0):
		return false
	for i in 3:
		if not await _bark():
			return false
	Audio.sfx("wood_knock", -4.0)
	create_tween().set_trans(Tween.TRANS_BOUNCE).tween_property(cone, "rotation", -1.45, 0.4)
	if not await wait(50) or not await radio(row.cone[0]) or not await bub(nico, row.cone[1][2]):
		return false
	if not await _stroll_to(SIGN):
		return false
	dog.facing = -1                      # he reads it
	dog.scripted_anim = "sit"
	create_tween().tween_property(dog, "lean", -0.22, 0.4)
	if not await wait(110):
		return false
	dog.lean = 0.0
	still()
	dog.scripted_anim = "idle"
	create_tween().tween_property(dog, "lean", 0.3, 0.3)
	nico.facing = 1 if dog.position.x < nico.position.x else -1      # one does not watch
	if not await wait(70) or not await radio(row.sign[0]) or not await bub(nico, row.sign[1][2]):
		return false
	dog.lean = 0.0
	calm()
	if not await _stroll_to(BOOTH.x + 34.0):
		return false
	_leash = false
	still()
	if not await bring(dog, Vector2(BOOTH.x, BOOTH.y), 60.0):
		return false
	for i in 6:                          # he turns round three times
		dog.facing = -dog.facing
		Audio.sfx("slippers", -12.0, 0.0, 1.5)
		if not await wait(13):
			return false
	dog.visible = false
	AfterThing.put(room, "major_seat", Vector2(SILL.x, 233), {"size": Vector2(26, 26), "lift": 233.0 - SILL.y, "color": Color("a8743c")})
	Audio.sfx("cloth", -4.0)
	if not await go(Vector2(BOOTH.x + 30.0, 244)):
		return false
	nico.facing = -1
	return await press(k.short("odd good"), Vector2(BOOTH.x, 240)) and await _woof() and await wait(60)

## He walks there. The leash is short: whoever pulls stands still with him.
func _stroll_to(x: float) -> bool:
	_goal = x
	_walks = true
	await until(func(): return not _walks)
	dog.scripted_anim = "idle"
	return alive()

func _bark() -> bool:
	dog.scripted_anim = "bark"
	return await _woof()

func _woof() -> bool:
	Audio.sfx("dog_bark", -6.0, 0.03, 1.4)
	return await wait(44)

func tick() -> void:
	if not _walks:
		return
	_idle = 0 if steering() else _idle + 1
	_along -= 1
	if pressed():
		_along = 100
	_sits -= 1
	var gap := absf(nico.position.x - dog.position.x)
	if gap > LEASH and _sits < 0:
		_sits = 50
	if _sits > 0:
		dog.scripted_anim = "sit"
		if gap > LEASH - 16.0:               # until everybody has stopped pulling: Nico gives in, a step at a time
			_sits = maxi(_sits, 20)
			nico.position.x += signf(dog.position.x - nico.position.x) * 0.5
			nico.calm["speed"] = 0.0
		return
	nico.calm["speed"] = 46.0 if nico.move_input.x < 0.0 and nico.position.x < dog.position.x + 30.0 else PACE      # he goes in front
	if trail(dog, Vector2(_goal, clampf(nico.position.y - 5.0, 226.0, 262.0)), 50.0, 12.0):
		_walks = false
		return
	if (_idle > 40 or _along > 0) and nico.position.x > dog.position.x + 34.0:      # one goes along
		nico.position.x -= 50.0 / 60.0
		nico.facing = -1
