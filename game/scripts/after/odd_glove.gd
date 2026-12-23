extends OddCall
## NINE GLOVES (once): on the rail of the Steps sit nine single gloves, one for every winter the pier was shut. A lady has the tenth.

const FIRST := 355.0
const GAP := 31.0
const HERS := 4
const RAIL := 182.0
const TINTS := ["c8402c", "e8c868", "f0b43c", "8a5038", "f6ecd0", "4a9a5c", "f07a9a", "6a8ad0", "b83c30"]

var her: NPC
var _hand_has := -1                  # the glove Nico holds
var _show := 0.0                     # the bubble with her own glove, 0 to 1
var _big := 1.0
var _tried: Array = []
var _follows := false
var _with_her := false

static func post(i: int) -> Vector2:
	return Vector2(FIRST + GAP * i, RAIL)

func dress() -> void:
	her = person("nc_glove", "townd", Vector2(368, 246), {"facing": -1, "hat": "goodhat"})
	OddThings.draw(room, Vector2(0, 345), _paint, {"live": true})

func _paint(n: CanvasItem) -> void:
	var off := Vector2(0, -345)
	if _show > 0.02:                     # what she holds up: cream, two buttons, one missing
		var s := _show * _big
		var c := her.position + off + Vector2(0, -56.0 - 20.0 * s)
		n.draw_circle(c, 17.0 * s + 1.2, CombatMarks.INK, true, -1.0, true)
		n.draw_circle(c, 17.0 * s, Color(0.99, 0.97, 0.90), true, -1.0, true)
		n.draw_set_transform(c + Vector2(0, 9.0 * s), 0.0, Vector2(-1.5 * s, 1.5 * s))
		glove(n, HERS, Vector2.ZERO)
		n.draw_set_transform(Vector2.ZERO)
	if _hand_has >= 0:
		var who: Actor = her if _with_her else nico
		glove(n, _hand_has, who.position + off + Vector2(who.facing * 13.0, -22.0))

static func glove(n: CanvasItem, i: int, at: Vector2) -> void:
	if SpriteLib.draw_thing(n, "gloves_nine", i, at):
		return
	var c := Color(TINTS[i])
	var pts := [Rect2(-3, -7, 6, 7), Rect2(-3, -12, 1.4, 6), Rect2(-1.3, -13, 1.4, 6), Rect2(0.4, -12.6, 1.4, 6), Rect2(2.0, -11, 1.2, 5), Rect2(3, -7, 2.4, 1.6)]
	for r in pts:
		n.draw_rect(Rect2(at + r.position, r.size).grow(1.0), CombatMarks.INK)
	for r in pts:
		n.draw_rect(Rect2(at + r.position, r.size), c)
	n.draw_circle(at + Vector2(0, -2), 0.8, CombatMarks.INK, true, -1.0, true)

func play() -> bool:
	_show = 0.02
	if not await wait(150):              # she holds it up
		return false
	_show = 0.0
	_follows = true
	while alive():
		var left := range(9).filter(func(i): return not i in _tried and (_tried.size() < 4 or i == HERS))
		var i := await choose(left.map(func(j): return {"word": k.short("odd try"), "at": Vector2(post(j).x, 230), "reach": Vector2(GAP * 0.5, 60)}), left.find(HERS))
		if i < 0:
			return false
		if not await _try(left[i]):
			return false
		if left[i] == HERS:
			break
	return await _hers()

func _try(i: int) -> bool:
	Audio.sfx("cloth", -4.0)
	_hand_has = i
	still("offer")
	_follows = false
	var side := 1.0 if her.position.x > nico.position.x else -1.0
	if not await bring(her, nico.position + Vector2(side * 27.0, 2.0), 84.0):
		return false
	her.facing = int(-side)
	nico.facing = int(side)
	if not await wait(34):
		return false
	_with_her = true
	Audio.sfx("cloth", -8.0)
	if not await wait(36) or i == HERS:
		return alive()
	if not await bub(her, row.wrong[mini(_tried.size(), 3)][2]):
		return false
	_tried.append(i)
	_with_her = false
	_hand_has = -1
	Audio.sfx("cloth", -8.0)
	if _tried.size() == 2:               # once more, and larger
		_big = 1.7
		_show = 0.02
	calm()
	_follows = true
	return true

func _hers() -> bool:
	_show = 0.0
	still()
	if not await wait(60) or not await say(row.right) or not await wait(60):
		return false
	if not await say(row.walrus_done if GameState.has_flag("nc_odd_harold") else row.walrus_open) or not await say(row.together):
		return false
	if not await go(Vector2(post(HERS).x, 236)):
		return false
	if not await press(k.short("odd together"), Vector2(post(HERS).x, 232)):
		return false
	_hand_has = -1
	Audio.sfx("cloth")
	OddThings.draw(room, Vector2(post(HERS).x, 214.5), func(n): pair(n, Vector2(0, RAIL - 214.5)))
	return await wait(110)

## Two gloves, one in the other.
static func pair(n: CanvasItem, at: Vector2) -> void:
	if SpriteLib.draw_thing(n, "gloves_two", 0, at):
		return
	glove(n, HERS, at + Vector2(-2, 0))
	n.draw_set_transform(at + Vector2(3, 0), 0.0, Vector2(-1, 1))
	glove(n, HERS, Vector2.ZERO)
	n.draw_set_transform(Vector2.ZERO)

func finished() -> void:
	super.finished()
	part.book()["gloves"] = int(part.book().get("shows", 0))      # from here on every show brings a pair

func tick() -> void:
	if _show > 0.0:
		_show = move_toward(_show, 1.0, 0.07)
		if _big > 1.0 and _show >= 1.0:
			_big = maxf(_big - 0.004, 1.0)
	if _follows:
		var dx := her.position.x - nico.position.x
		var to := Vector2(nico.position.x + signf(dx) * 40.0, 246)
		trail(her, to if absf(dx) > 62.0 or her.scripted_anim == "walk" else her.position, 66.0, 3.0)

func after() -> void:
	part.caption(str(row.stay[0]), str(row.stay[2]))
	await quiet(190, 60)
