extends LineKit
## TEA: Mrs. Finch, her urn on wheels and the good chair. ACTION, a blow into the air or simply standing with her for a second: he sits,
## she pours, 45 percent of his health is back, and she says one of her ten sentences. There is a bun for the road. Who does not come
## to the tea gets it brought.

var finch: NPC
var urn: AfterThing
var _sit := false
var _near := 0
var _ring: CombatMarks.Zone
const CHAIR := 338.0

func setup() -> void:
	finch = figure("finch", "finch", at(300, 250), {"facing": 1})
	urn = thing("tea_urn", at(268, 246), {"size": Vector2(24, 40), "fps": 5.0})
	thing("armchair", at(CHAIR, 248), {"size": Vector2(52, 60)})
	_ring = mark(at(CHAIR, 262), 34.0, 12.0, 0.6)
	glow(at(300, 256), 96.0, 0.34)
	room.offer("tea", short("sx_act_tea"), short("sx_act_tea"), at(CHAIR, 262), func(): _sit = true, Vector2(62, 40))

func play() -> Dictionary:
	var came := await until(func(): return _sit, 900)
	if not alive():
		return {}
	room.withdraw("tea")
	_ring.visible = false
	if not came and not await _bring():
		return {}
	if came:
		nico.position = at(CHAIR + 2.0, 250)
		nico.facing = -1
	nico.set_calm({"speed": 0.0, "pose": "sit" if came else "", "keys": [], "act": false})
	nico.vel = Vector2.ZERO
	pose(finch, "pour")
	Audio.sfx("plates", -8.0)
	if not await wait(52):
		return {}
	pose(finch, "offer")
	Audio.sfx("heal")
	var cup := roundi(nico.max_hp * n("share", 0.45))
	nico.hp = mini(nico.max_hp, nico.hp + cup)
	GameState.hp = nico.hp
	room.float_text(nico.position + Vector2(0, -60), "+%d" % cup, Color(0.55, 1.0, 0.55))
	if not await wait(26):
		return {}
	var all: Array = line.own().finch
	await line.world.say_lines([all[(int(line.book("line_ever").get("services", 0)) + sec - 1) % all.size()]])
	if not alive():
		return {}
	nico.set_calm({})
	var letter: bool = line.letter_in("tea")
	if letter:                           # it has kept the urn from wobbling
		await urn.move_to(urn.position.x - 22.0, 60.0)
		if alive():
			await envelope()
	if not alive():
		return {}
	finch.scripted_anim = ""
	Audio.sfx("pickup", -6.0)
	room.float_text(nico.position + Vector2(0, -60), short("sx_a_bun"), UIKit.MUSTARD)
	var res := {"coins": 0, "bun": true}
	if letter:
		res["letter"] = true
	return res if await wait(24) else {}

func tick() -> void:
	super()
	if _sit:
		return
	var here := absf(nico.position.x - ox - CHAIR) < 60.0 and nico.position.y < 304.0
	_near = _near + 1 if here else 0
	_ring.look(CombatMarks.USE_COL, 34.0, 12.0, 0.4 + 0.6 * _near / 60.0)
	if _near >= 60 or (struck_air() and here):
		_sit = true

## He stands about: then she comes to him, urn and all.
func _bring() -> bool:
	for i in 600:
		var side := 1.0 if finch.position.x > nico.position.x else -1.0
		if step(finch, nico.position + Vector2(side * 26.0, 0.0), 80.0):
			break
		urn.position = finch.position + Vector2(side * 24.0, -2.0)
		if not await wait(1):
			return false
	finch.facing = 1 if nico.position.x > finch.position.x else -1
	nico.facing = -finch.facing
	return true
