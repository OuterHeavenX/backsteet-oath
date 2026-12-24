extends OddCall
## FIVE FOOT TWO: a man in pajamas is locked out, and one of three open windows is his. Nico can lift things. He can also throw them.

const Painted := preload("res://scripts/act4/stall_things.gd")
const XS := [1338.0, 1401.0, 1463.0]
const SILL := 109.0                 # the painted sill
const ITEMS := ["plant", "trophy", "fish"]
const DOOR := Vector2(1381, 218)
const HANDS := 50.0
const WINDOWS := [1340.0, 1404.0, 1468.0]      # the middles of the painted windows; XS is where the marks lie below them
const THINGS := {"plant": "sill_plant", "trophy": "sill_trophy", "fish": "sill_fish"}
const BUST := 0.78                   # so much of a figure's size: the lit room shows on both sides of him
const INDOORS := Vector3(1.04, 0.95, 0.80)
const GIFTS := ["gift_cake", "gift_cards"]

var him: NPC
var his := 0                         # the window that is his
var left: Array = [0, 1, 2]
var misses := 0
var _held := false
var _rings: Array = []
var _gift_in_hand: Node2D = null

func dress() -> void:
	his = randi() % 3
	him = person("nc_tenant", "townb", Vector2(1330, 246), {"facing": -1, "hat": "nightcap"})
	him.scale = Vector2(0.88, 0.88)
	for i in 3:
		OddThings.draw(room, Vector2(WINDOWS[i], 215), func(n): _window(n, i), {"live": true, "light": [40.0, Color(1.0, 0.78, 0.42), 0.36], "light_at": Vector2(0, SILL - 227.0)})

## An open, lit window and what stands on its sill.
func _window(n: CanvasItem, i: int) -> void:
	var y := SILL - 215.0
	n.modulate = CallTwists.Panes.over(n.get_parent(), 0.8)      # it is lit from inside: the night of the calls stays out
	if SpriteLib.draw_thing(n, "sill_open", 0, Vector2(0, y)):
		sill_thing(n, ITEMS[i], Vector2(4.5, y + 0.5), room.ticks)
		return
	n.draw_rect(Rect2(-9, y - 28, 18, 27), CombatMarks.INK)
	n.draw_rect(Rect2(-8, y - 27, 16, 26), Color("ffd684"))
	n.draw_rect(Rect2(-8, y - 27, 16, 5), Color("fff0c0"))
	n.draw_rect(Rect2(-11, y - 1, 22, 3), Color("d8c4a8"))
	sill_thing(n, ITEMS[i], Vector2(4, y - 1))

static func sill_thing(n: CanvasItem, id: String, at: Vector2, ticks: int = 0) -> void:
	if Painted.Ink.draw(n, THINGS[id], 1 if ticks % 260 > 150 else 0, at, 0.7):       # (only the fish has a second picture: he turns round)
		return
	match id:
		"plant":
			OddThings.ink_box(n, Rect2(at + Vector2(-3, -5), Vector2(6, 5)), Color("b5562e"))
			for s in [Vector2(-5, -9), Vector2(-1, -13), Vector2(5, -8)]:
				n.draw_line(at + Vector2(0, -5), at + s, Color("8a8a3a"), 1.4, true)
		"trophy":
			OddThings.ink_box(n, Rect2(at + Vector2(-3, -3), Vector2(6, 3)), Color("6a4028"))
			OddThings.ink_box(n, Rect2(at + Vector2(-1, -7), Vector2(2, 4)), Color("e0b040"))
			OddThings.ink_dot(n, at + Vector2(0, -11), 3.4, Color("f4cc58"))
		"fish":
			OddThings.ink_box(n, Rect2(at + Vector2(-5, -9), Vector2(10, 9)), Color("7ac8e0"))
			n.draw_circle(at + Vector2(0, -4), 2.2, Color("ff7a2c"), true, -1.0, true)
			n.draw_line(at + Vector2(-2, -4), at + Vector2(-4, -6), Color("ff7a2c"), 1.6, true)

func play() -> bool:
	if not await say(row.meet + [row.hint[ITEMS[his]]]):
		return false
	while alive():
		if await choose([{"word": k.short("odd lift"), "at": him, "reach": Vector2(38, 50)}]) < 0:
			return false
		var i := await _throw()
		if i < 0:
			return false
		if i == his:
			return await _in(i)
		if not await _wrong(i):
			return false
	return false

# ---------------------------------------------------------------- up he goes
func _throw() -> int:
	Audio.sfx("grab")
	for b in room.bubbles:                     # what he said down here does not stay behind in the air
		if is_instance_valid(b) and b.who == him:
			b.queue_free()
	him.set_meta("scripted_freeze", true)      # (the room wakes everybody else in every tick)
	him.frozen = true
	him.scripted_anim = "lie"
	_held = true
	calm("carry", 52.0)
	_rings = left.map(func(i): return [i, _ring(Vector2(XS[i], 238))])
	var go_now := [false]
	var idle := 0
	room.offer("throw", k.short("odd throw"), k.short("odd throw").capitalize(), nico, func(): go_now[0] = true, Vector2(9999, 9999))
	var aim: int = left[0]
	while alive() and not go_now[0]:
		await get_tree().physics_frame
		if not alive() or get_tree().paused:
			continue
		idle = 0 if steering() else idle + 1
		nico.calm["pose"] = "carry_walk" if steering() else "carry"
		aim = left[0]
		for i in left:
			if absf(XS[i] - nico.position.x) < absf(XS[aim] - nico.position.x):
				aim = i
		for rg in _rings:
			rg[1].look(CombatMarks.USE_COL if rg[0] == aim else Color(CombatMarks.LANE_COL, 0.5), 22.0, 8.0, 1.0 if rg[0] == aim else 0.1)
		if pressed():
			go_now[0] = true
		if idle > 900:                     # he waits up there: Nico finds the window by himself
			aim = his
			nico.calm["pose"] = "carry_walk"
			if not await go(Vector2(XS[his], 246), 52.0):
				return -1
			go_now[0] = true
	if not alive():
		return -1
	room.withdraw()
	for rg in _rings:
		rg[1].queue_free()
	_rings = []
	_held = false
	calm()
	nico.facing = 1 if XS[aim] >= nico.position.x else -1
	return aim if await _fly(aim) else -1

func _fly(i: int) -> bool:
	Audio.sfx("throw")
	Audio.sfx("whoosh", -6.0)
	him.scripted_anim = "cower"
	var from := him.position
	var t := 0
	while alive() and t < 50:
		if not get_tree().paused:
			t += 1
			var s := t / 50.0
			him.position = from.lerp(Vector2(WINDOWS[i], 216.0), s)
			him.z = lerpf(HANDS, 216.0 - SILL, s) + sin(PI * s) * 34.0
			him.lean = s * TAU * (1.0 if XS[i] >= from.x else -1.0)
		await get_tree().physics_frame
	if not alive():
		return false
	him.visible = false
	him.lean = 0.0
	him.z = 0.0
	return true

func _wrong(i: int) -> bool:
	Audio.sfx("plates")
	left.erase(i)
	bub(Vector2(WINDOWS[i], SILL - 22.0), k.short("odd oh"), false)
	if not await wait(120):
		return false
	Audio.sfx("door", -4.0)
	him.position = DOOR
	him.visible = true
	him.remove_meta("scripted_freeze")
	him.frozen = false
	var n := misses
	misses += 1
	if _gift_in_hand != null and is_instance_valid(_gift_in_hand):
		_gift_in_hand.queue_free()                 # (the cake was good)
	var gift := OddThings.Drawn.new()
	_gift_in_hand = gift
	gift.paint = func(c): _gift(c, n)
	him.add_child(gift)
	if not await bring(him, Vector2(DOOR.x + 6.0, 246), 60.0):
		return false
	him.facing = 1 if nico.position.x > him.position.x else -1
	return await bub(him, row.wrong[n][2])

## A slice of cake, then a hand of cards.
func _gift(c: OddThings.Drawn, n: int) -> void:
	var x := 11.0 * him.facing
	c.draw_set_transform(Vector2(x, -25), 0.0, Vector2(him.facing, 1.0))
	var painted: bool = Painted.Ink.draw(c, GIFTS[mini(n, 1)], 0, Vector2.ZERO, 0.8)
	c.draw_set_transform(Vector2.ZERO)
	if painted:
		return
	if n == 0:
		var at := Vector2(x, -24)
		c.draw_colored_polygon(PackedVector2Array([at + Vector2(-8, 1), at + Vector2(8, 1), at + Vector2(8, -9)]), CombatMarks.INK)
		c.draw_colored_polygon(PackedVector2Array([at + Vector2(-5, 0), at + Vector2(7, 0), at + Vector2(7, -7)]), Color("f6d878"))
		c.draw_line(at + Vector2(-5, 0), at + Vector2(7, -7), Color("fff4e0"), 2.0, true)
		c.draw_line(at + Vector2(-9, 2), at + Vector2(10, 2), Color("e8e4f0"), 2.0)
	else:
		for i in 4:
			c.draw_set_transform(Vector2(x, -22), -0.5 + i * 0.32)
			OddThings.ink_box(c, Rect2(-3, -11, 6, 9), Color("fbf6e6"))
			c.draw_circle(Vector2(0, -7), 1.3, Color("c8323c") if i % 2 == 0 else CombatMarks.INK)
		c.draw_set_transform(Vector2.ZERO)

func _in(i: int) -> bool:
	Audio.sfx("lamp_on")
	him.visible = true
	him.scripted_anim = "idle"
	him.facing = -1
	await get_tree().physics_frame
	await get_tree().physics_frame
	if not alive():
		return false
	bust(room, him, Vector2(WINDOWS[i] - 2.5, SILL))
	him.visible = false
	if misses > 0:
		row["end"] = row.end_wrong
		GameState.set_flag("nc_odd_window_two")      # he has met Mrs. Dooley: from now on there are two heads up there
	var mouth := Vector2(WINDOWS[i], SILL - 40.0)
	if not await bub(mouth, row.right[0][2]) or not await wait(50):
		return false
	return await bub(mouth, row.keys[0][2])

func finished() -> void:
	super.finished()
	for i in 3:
		GameState.set_flag("nc_odd_window_at%d" % i, i == his)

## Somebody leans out of a window: head and shoulders of `who`, cut off at the sill, with the lamp of the room on them instead of the street's
## night. It lies behind whoever walks below.
static func bust(r: Node, who: Actor, at: Vector2, opts: Dictionary = {}) -> Node2D:
	var n := OddThings.draw(r, Vector2(at.x, 215.5), Callable(), opts)
	var s := who.still()
	var part_h := s.region_rect.size.y * 0.56
	s.region_rect.size.y = part_h
	s.scale *= BUST
	var sy := absf(s.scale.y) if s.scale.y != 0.0 else 1.0
	var foot: float = s.position.y + (s.offset.y + part_h) * sy
	s.position.y += at.y - 215.5 - foot
	if s.material is ShaderMaterial:
		s.material = s.material.duplicate()
		s.material.set_shader_parameter("light_tint", INDOORS)
		s.material.set_shader_parameter("rim_color", Color(1.0, 0.82, 0.48))
		s.material.set_shader_parameter("rim_strength", 0.5)
	n.add_child(s)
	n.modulate = CallTwists.Panes.over(n.get_parent(), 1.0, false)
	return n

func tick() -> void:
	if _held:
		him.position = nico.position + Vector2(0, 1)
		him.z = HANDS
		him.facing = nico.facing
