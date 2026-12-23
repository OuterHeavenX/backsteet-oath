extends HatMan
## Norbert Pym, THE BURGER: two feet of foam. A blow from the front does a fifth of its worth and springs back, the third in a row goes through,
## and so does everything from behind, thrown, or heavy enough to knock somebody down. With every quarter of his health a layer tears
## off: he gets quicker, and happier. The layers stay in the street as cushions.

const LAYERS := ["burger", "burger_3", "burger_2", "burger_1"]
const TORN := ["burger_bun", "burger_lettuce", "burger_patty"]
const SPEED := [56.0, 70.0, 86.0, 104.0]

var layer := 0
var look := 1                        # where his front is: in all that foam he turns slowly
var _turn := 0
var _row := 0                        # blows from the front, one after the other
var _row_t := 0
var _spring := 0                     # ticks Nico is still pushed back
var _cushions: Array = []            # LooseHat
var _bounced := {}

func wears() -> String:
	return LAYERS[0]

func blows() -> Array:
	return [["nc_sign", 1.0]]

func due() -> int:
	return 420 - layer * 50

func start() -> void:
	look = b.facing
	super.start()

func speed() -> float:
	return SPEED[layer]

func tick() -> bool:
	_row_t = maxi(0, _row_t - 1)
	if _row_t == 0:
		_row = 0
	if _spring != 0 and fighting():
		nico().position = room.move_actor(nico(), Vector2(signf(_spring) * 3.0, 0.0))
		_spring = move_toward(_spring, 0, 1)
	_soft_landings()
	var res := super.tick()
	if fighting() and b.can_act():
		_front()
	return res

## The rest of him wants to look at Nico; the foam needs a moment.
func _front() -> void:
	if b.facing == look:
		_turn = 0
		return
	_turn += 1
	if _turn >= int(kind.n("oq_turn", 40.0)):
		_turn = 0
		look = b.facing
	else:
		b.facing = look

func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	raw = super.hurt(attacker, d, raw)
	if raw <= 0.0 or attacker == null or attacker == room.hazard_actor or d.get("thrown", false):
		return raw
	var side := signf(attacker.position.x - b.position.x)
	if side != float(b.facing) or b.lying:
		count("behind")
		return raw
	_row += 1
	_row_t = 110
	var through: bool = d.get("knockdown", false) or d.get("guard_break", false) or _row % 3 == 0
	if attacker == nico():
		_spring = int(side) * (10 if through else 2)
	room.spawn_fx("dust", b.position + Vector2(side * 14.0, 0), 26.0)
	Audio.sfx("spring", -9.0 if through else -14.0, 0.2)
	count("through" if through else "foam")
	return raw if through else raw * kind.n("oq_foam", 0.2)

## A foam that swallows a blow does not even let him wince.
func soften(d: Dictionary) -> Dictionary:
	if _row % 3 != 0 or d.get("knockdown", false):
		return d
	var res := d.duplicate()
	res["knockdown"] = true
	res["launch"] = 130
	return res

func was_hit(attacker: Actor, d: Dictionary) -> void:
	while layer < 3 and frac() <= 0.75 - layer * 0.25 and fighting():
		_tear()
	super.was_hit(attacker, d)

func _tear() -> void:
	var way := -1.0 if b.facing > 0 else 1.0
	var h := LooseHat.fly(room, TORN[layer], b.position, 52.0, Vector2(way * randf_range(30.0, 70.0), randf_range(-20.0, 26.0)), 200.0, -1)
	if h != null:
		_cushions.append(h)
	mid(layer)
	layer += 1
	b.wear_hat(LAYERS[layer])
	Audio.sfx("shred", -4.0)
	count("layer")

## Whoever falls onto a layer of the burger bounces once more.
func _soft_landings() -> void:
	for a in room.actors:
		var id: int = a.get_instance_id()
		if a.state != "knockdown" or not a.lying:
			if a.state != "knockdown":
				_bounced.erase(id)
			continue
		if a.state_t > 2 or _bounced.has(id) or a.dead or a.hp <= 1:
			continue
		for c in _cushions:
			if is_instance_valid(c) and c.down and absf(c.position.x - a.position.x) < 30.0 and absf(c.position.y - a.position.y) < 16.0:
				_bounced[id] = true
				a.lying = false
				a.z = 0.5
				a.vz = 170.0
				a.state_t = 0
				Audio.sfx("spring", -6.0, 0.1)
				count("bounce")
				break

## TWO FOR ONE: he throws himself forward, twice.
func trick() -> void:
	face(nico().position.x - b.position.x)
	look = b.facing
	kind.speak(b, Act4Part.short("hat two for one"))
	for id in ["nc_foam", "nc_foam2"]:
		if not await when(func(): return b.can_act() and open == 0, 90):
			return
		if id == "nc_foam":
			_face_now()
		strike(id)
		if not await when(func(): return b.state != "attack", 160):
			return
		if b.state in ["hurt", "knockdown"]:
			return

func _face_now() -> void:
	face(nico().position.x - b.position.x)
	look = b.facing

func flies() -> bool:
	return false

func end() -> void:
	_spring = 0

func rests() -> String:
	return "one_knee"

## The last bun falls to both sides, and a thin man stands in the steam.
func act(word: String) -> void:
	kind.hands(true, "offer")
	if not await kind.gesture(word, b.position):
		return
	Audio.sfx("shred", -2.0)
	if not await kind.wait(40):
		return
	b.wear_hat("")
	b.scripted_anim = "talk"
	for s in [-1.0, 1.0]:
		LooseHat.fly(room, "burger_bun", b.position + Vector2(s * 6.0, 0), 30.0, Vector2(s * 46.0, 8.0), 90.0, -1)
	Audio.sfx("cloth")
	for i in 5:
		room.spawn_fx("steam_puff", b.position + Vector2((i - 2) * 7.0, 1.0), 20.0 + (i % 2) * 14.0)
		if not await kind.wait(9):
			return
	await kind.wait(30)
