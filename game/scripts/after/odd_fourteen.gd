extends OddCall
## NUMBER FOURTEEN (once): an old lady on his arm, slowly, across a lot where her street stood, to a door without a house. She locks it.

const DOOR := Vector2(712, 218)
const LOCK := Vector2(701, 158)
const MARKS := [200.0, 430.0, 540.0, 640.0]       # where she remembers something
const SLOW := 44.0

var her: NPC
var _said := 0
var _talks := 0                      # ticks her last line is still up
var _holds := 0                      # she has stopped: "We're walking."
var _nagged := 0
var _idle := 0
var _along := 0                      # a button without the stick: come along
var _arm := false
var _radio := false

func dress() -> void:
	her = person("nc_tully", "townd", Vector2(66, 250), {"facing": 1})
	OddThings.draw(room, Vector2(712, 214), func(_n): pass, {"light": [70.0, Color(1.0, 0.8, 0.5), 0.35], "light_at": Vector2(0, -40)})

func play() -> bool:
	Audio.stop_music(0.6)
	if await choose([{"word": k.short("odd arm"), "at": her, "reach": Vector2(52, 60)}]) < 0:
		return false
	_arm = true
	calm("stroll_hold", 48.0)
	nico.facing = 1
	await until(func(): return nico.position.x >= DOOR.x - 14.0)
	_arm = false
	if not alive():
		return false
	still()
	if not await bring(her, Vector2(DOOR.x + 14.0, DOOR.y + 2.0), SLOW) or not await go(Vector2(DOOR.x - 16.0, DOOR.y + 8.0)):
		return false
	her.facing = -1
	nico.facing = 1
	if not await say(row.door) or not await press(k.short("odd light"), DOOR + Vector2(0, 6)):
		return false
	nico.calm["pose"] = "offer"
	Audio.sfx("lamp_on", -8.0)
	OddThings.draw(room, LOCK + Vector2(0, 60), func(n): _light(n), {"light": [46.0, Color(1.0, 0.86, 0.55), 0.9], "light_at": Vector2(0, -60)})
	if not await wait(60):
		return false
	Audio.sfx("lock_click", 2.0, 0.0)
	if not await wait(90):               # nobody says anything
		return false
	nico.calm["pose"] = "stroll"
	finished()                           # the key is his before she says so: nothing is lost if the boxes are tapped away
	if not GameState.has_key("nc_key_fourteen"):
		GameState.give_key("nc_key_fourteen")
	return await say(row.locked)

func _light(n: CanvasItem) -> void:
	n.draw_circle(Vector2(0, -60), 5.0, Color(1.0, 0.9, 0.6, 0.35), true, -1.0, true)
	n.draw_circle(Vector2(0, -60), 2.0, Color(1.0, 0.96, 0.8), true, -1.0, true)

func tick() -> void:
	if _arm:
		_walk()

func _walk() -> void:
	_talks -= 1
	_holds -= 1
	_nagged -= 1
	_idle = 0 if steering() else _idle + 1
	if pressed():
		_along = 90
	_along -= 1
	var gap := absf(nico.position.x - her.position.x)
	if _said < MARKS.size() and her.position.x >= MARKS[_said] and _talks <= 0:
		_talks = int((AfterPart.reading(row.walk[_said][2]) + 0.4) * 60.0)
		bub(her, row.walk[_said][2], false)
		_said += 1
	var rests: bool = _said < MARKS.size() and _talks > 0 and her.position.x >= MARKS[_said]      # one thing after the other
	if gap > 32.0 and _holds <= 0:
		_holds = 100
		if _nagged <= 0:
			_nagged = 420
			bub(her, k.short("odd slow"), false)
			_talks = maxi(_talks, 90)
	nico.calm["speed"] = 0.0 if _holds > 0 or rests else 48.0
	if not rests and _holds <= 0 and (_idle > 240 or _along > 0):      # she knows the way
		nico.position.x += SLOW / 60.0
		nico.facing = 1
	var beside := Vector2(nico.position.x - 15.0 * nico.facing, nico.position.y - 3.0)
	trail(her, beside if _holds < 55 and not rests else her.position, SLOW, 2.5)
	if her.position.x > 540.0 and not _radio:
		_radio = true
		Audio.loudspeaker("safe_hub", 0.97, -17.0, "")      # a kitchen that is not there

func after() -> void:
	Audio.stop_music(2.5)
	await until(func(): return trail(her, Vector2(560, 250), SLOW), 150)
