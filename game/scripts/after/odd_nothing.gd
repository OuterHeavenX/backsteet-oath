extends OddCall
## NOTHING TO REPORT: Officer Price does not know what to do with her hands. Two doughnuts, a lamp post, and how one leans on it.

const POST := 290.0
const SHOP := Vector2(236, 234)

var her: NPC
var _bag: OddThings.Drawn
var _nico_has := false
var _she_has := false

func dress() -> void:
	her = person("price", "price", Vector2(POST + 13.0, 230), {"facing": 1})
	her.scripted_anim = "idle"

func play() -> bool:
	if not await say(row.meet):
		return false
	for i in 3:                          # she looks over at the doughnut shop, three times
		her.facing = -1
		if not await wait(34):
			return false
		her.facing = 1
		if not await wait(26):
			return false
	if await choose([{"word": k.short("odd nuts"), "at": SHOP, "reach": Vector2(30, 60)}]) < 0:
		return false
	Audio.sfx("coin")
	GameState.add_cash(-mini(1, GameState.cash))
	_nico_has = true
	_bag = OddThings.draw(room, nico.position, _doughnuts, {"live": true})
	if await choose([{"word": k.short("odd nuts"), "at": her, "touch": true, "stand": Vector2(POST + 42.0, 238)}]) < 0:
		return false
	nico.facing = 1 if her.position.x > nico.position.x else -1
	still()
	_she_has = true
	if not await say(row.eat):
		return false
	Audio.sfx("eat", -6.0)
	calm()
	if await choose([{"word": k.short("odd lean"), "at": Vector2(POST - 6.0, 232), "reach": Vector2(46, 60), "stand": Vector2(POST - 8.0, 232)}]) < 0:
		return false
	if not await _lean():
		return false
	Audio.sfx("creak", -14.0)
	create_tween().tween_property(her, "lean", -0.045, 0.12)      # straight as a ruler
	if not await wait(50) or not await say(row.lean):
		return false
	nico.calm["pose"] = "stroll"
	if not await press(k.short("odd lean"), Vector2(POST - 8.0, 234)):
		return false
	nico.calm["pose"] = "lean"
	if not await wait(50):
		return false
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(her, "lean", -0.17, 1.3)      # now she has it
	return await wait(90) and await _nothing() and await say(row.note)

func _lean() -> bool:
	if not await go(Vector2(POST - 9.0, 232)):
		return false
	nico.facing = -1
	still("lean")
	return true

## A cat. A cab. A man who lifts his hat.
func _nothing() -> bool:
	var cat := AfterThing.put(room, "cat_walk", Vector2(room.cam_left() - 20.0, 322), {"size": Vector2(26, 24), "fps": 9.0, "color": Color("6a6478")})
	cat.move_to(room.cam_right() + 40.0, 74.0)
	var man: NPC = null
	var t := 0
	while alive() and t < 420:
		await get_tree().physics_frame
		if not alive() or get_tree().paused:
			continue
		t += 1
		if t == 90:
			Audio.sfx("car_pass", -8.0)
			_cab()
		if t == 130:
			man = person("star_a", "townb", Vector2(room.cam_right() + 20.0, 258), {"facing": -1, "hat": "bowler"})
		if man != null:
			trail(man, Vector2(-40, 258), 92.0)
			if man.position.x < POST + 70.0 and not man.has_meta("said"):
				man.set_meta("said", t)
				bub(man, k.short("odd officer"), false)
				man.wear_hat("")
				man.hat = ""
			if man.has_meta("said") and t == int(man.get_meta("said")) + 46:
				man.wear_hat("bowler")
	if not alive():
		return false
	her.scripted_anim = "notebook"
	return await wait(40)

func _cab() -> void:
	var cab := OddThings.draw(room, Vector2(room.cam_right() + 90.0, 352), func(n): OddThings.prop_picture(n, "car_parked"))
	cab.modulate = Color(1.7, 1.35, 0.35)
	create_tween().tween_property(cab, "position:x", room.cam_left() - 120.0, 2.6)

func _doughnuts(n: CanvasItem) -> void:
	for d in [[nico, _nico_has], [her, _she_has]]:
		var a: Actor = d[0]
		if d[1] and is_instance_valid(a):
			doughnut(n, a.position - _bag.position + Vector2(a.facing * 10.0, -25.0))

static func doughnut(n: CanvasItem, at: Vector2) -> void:
	OddThings.ink_dot(n, at, 3.6, Color("e87aa0"))
	n.draw_circle(at, 1.3, CombatMarks.INK, true, -1.0, true)

func tick() -> void:
	if is_instance_valid(_bag):
		_bag.position = Vector2(her.position.x, maxf(her.position.y, nico.position.y) + 1.0)
