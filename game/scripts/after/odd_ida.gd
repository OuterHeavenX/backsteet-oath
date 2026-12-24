extends OddCall
## GOOD NIGHT, IDA: a furnace wants to be fed and spoken to politely. Three shovels of coal while her door is open, two answers, and good
## night. The furnace man's wife hears everything on the telephone.

const DIAL := Vector2(600, 127)
const MOUTH := Rect2(664, 112, 112, 97)
const HEAP := Vector2(612, 234)
const STAND := Vector2(708, 234)

var mood := 0.0                      # 0 CROSS .. 1 SWEET
var run_from_her := 0                # ticks the needle stands on RUN
var fed := 0
var full := false
var _needle := 0.0
var _door_t := 0                     # 0 to 119: her door opens for the second half
var _feeding := false
var _shut := 0.0
var _misses := 0
var _asked := 0
var _gold := 0.0
var _coal: OddThings.Drawn

func dress() -> void:
	OddThings.draw(room, Vector2(DIAL.x, 214.5), func(n): dial(n, _angle(), DIAL - Vector2(DIAL.x, 214.5), room.light_at(DIAL)), {"live": true})
	OddThings.draw(room, Vector2(720, 214.6), func(n): _iron(n), {"live": true})
	OddThings.draw(room, HEAP, func(n): _heap(n), {})
	OddThings.draw(room, STAND + Vector2(-46, -14), func(n): _leaning(n), {"live": true})

## The needle of HER MOOD, over the painted one.
static func dial(n: CanvasItem, angle: float, at: Vector2, light: Color = Color.WHITE) -> void:
	n.draw_line(at + Vector2(-2.6, 3.0), at + Vector2(6.2, -7.2), Color("e9d9c4") * light, 3.6, true)
	n.draw_circle(at, 3.4, Color("e9d9c4") * light, true, -1.0, true)
	n.draw_line(at - Vector2.from_angle(angle) * 4.0, at + Vector2.from_angle(angle) * 13.0, CombatMarks.INK, 3.0, true)
	n.draw_line(at - Vector2.from_angle(angle) * 3.0, at + Vector2.from_angle(angle) * 12.0, Color("c8322c"), 1.6, true)
	n.draw_circle(at, 2.6, CombatMarks.INK, true, -1.0, true)

const SWEET := 2.95
const CROSS := 3.95
const RUN := 6.45
func _angle() -> float:
	return _needle

func _iron(n: CanvasItem) -> void:
	var m := Rect2(MOUTH.position - Vector2(720, 214.6), MOUTH.size)
	if _gold > 0.0:
		n.draw_rect(m, Color(1.0, 0.80, 0.34, 0.22 * _gold))
	if _shut <= 0.01:
		return
	var h := m.size.y * _shut
	n.draw_rect(Rect2(m.position, Vector2(m.size.x, h)), Color("241c2c"))
	n.draw_rect(Rect2(m.position + Vector2(2, 0), Vector2(m.size.x - 4, h - 2)), Color("4a3f4c"))
	for i in 5:
		var y := m.position.y + h - 14.0 - i * 20.0
		if y > m.position.y + 2.0:
			n.draw_line(Vector2(m.position.x + 2, y), Vector2(m.end.x - 2, y), Color("2e2634"), 2.0)
			for x in 7:
				n.draw_circle(Vector2(m.position.x + 10 + x * 15.4, y + 6), 1.5, Color("7a6a70"), true, -1.0, true)
	n.draw_rect(Rect2(m.position.x + 2, m.position.y + h - 4, m.size.x - 4, 3), Color("ff9a3c", 0.8))

func _heap(n: CanvasItem) -> void:
	for i in 9:
		var at := Vector2(-20 + (i % 5) * 9.5 + (4.0 if i > 4 else 0.0), -4 if i < 5 else -11)
		OddThings.ink_dot(n, at, 5.6, Color("3a3444"))
		n.draw_line(at + Vector2(-3, -2), at + Vector2(1, -4), Color("6a6078"), 1.2, true)

## The shovel leans there until he has it.
func _leaning(n: CanvasItem) -> void:
	if nico.held == "shovel" or _asked > 0:
		return
	var w := SpriteLib.weapon_info("shovel")
	var s: Vector2 = w.texture.get_size() * float(w.scale)
	n.draw_set_transform(Vector2.ZERO, PI * 0.5 + 0.17)      # the blade is at the right end of its picture: it stands on that
	n.draw_texture_rect(w.texture, Rect2(-s.x, -s.y * 0.5, s.x, s.y), false, room.light_at(STAND))

func play() -> bool:
	_needle = CROSS
	if not await radio(row.feed[0]):
		return false
	if await choose([{"word": k.short("odd shovel"), "at": STAND + Vector2(-46, -8), "reach": Vector2(26, 60)}]) < 0:
		return false
	nico.equip_weapon("shovel")
	Audio.sfx("pickup")
	_feeding = true
	while fed < 3:
		if await choose([{"word": k.short("odd coal"), "at": HEAP, "reach": Vector2(32, 60)}]) < 0:
			return false
		full = true
		Audio.sfx("crate_fall", -10.0, 0.0, 1.5)
		if await choose([{"word": k.short("odd feed"), "at": STAND + Vector2(6, 0), "reach": Vector2(34, 60), "stand": STAND}]) < 0:
			return false
		if (_misses >= 2 or helped) and not await _until_open():
			return false
		nico.facing = 1
		full = false
		if _door_open():
			fed += 1
			mood = fed * 0.12
			Audio.sfx("throw", -8.0)
			Audio.sfx("shockwave", -14.0, 0.0, 0.7)
			room.spawn_fx("spark_streak", Vector2(720, 200), 0.0)
			_gold = 1.0
		else:
			_misses += 1
			Audio.sfx("metal_clang")
			var at := STAND + Vector2(20, 4)
			OddThings.draw(room, at, func(n): _spilt(n))
			radio(["nc_idawife", "neutral", k.short("odd shut")], false)
	_feeding = false
	_asked = 1
	_drop_shovel()
	if not await go(STAND) or not await wait(30):
		return false
	nico.facing = 1
	for q in row.asks:
		if not await _ask(q):
			return false
	if not await press(k.short("odd ida"), STAND):
		return false
	mood = 1.0
	_asked = 9
	Audio.sfx("foghorn", -7.0, 0.0, 0.5)
	return await quiet(180, 120) and await radio(row.after[0])

func _until_open() -> bool:
	return await until(func(): return _door_open() and _door_t < 100)

func _spilt(n: CanvasItem) -> void:
	for p in [Vector2(-9, 0), Vector2(-2, 3), Vector2(6, -1), Vector2(11, 3)]:
		OddThings.ink_dot(n, p, 2.6, Color("3a3444"))

func _drop_shovel() -> void:
	nico.held = ""
	nico.weapon_spr.visible = false

## Two questions. RUN is a wrong answer: he does, a few steps, and thinks again.
func _ask(q: Array) -> bool:
	while alive():
		var i: int = await question(q.map(func(o): return o[0]))
		if not alive():
			return false
		var o: Array = q[clampi(i, 0, q.size() - 1)]
		if str(o[1]) != "RUN":
			mood = minf(mood + (0.12 if "half" in str(o[1]) else 0.25), 0.9)
			Audio.sfx("valve", -10.0)
			return await wait(40) and await say([o[2]]) and alive()
		run_from_her = 200
		var ring := LaneHazard.ring(room, nico.position, Vector2(44, 16), {"warn": [60, 80], "act": "mark"})
		Audio.sfx("valve", -2.0, 0.0, 0.8)
		if not await go(nico.position - Vector2(76, 0), 150.0):
			return false
		if is_instance_valid(ring):
			await until(func(): return not is_instance_valid(ring), 120)
		if not alive():
			return false
		for x in 4:
			room.spawn_fx("spark_streak", STAND + Vector2(x * 14.0 - 20.0, -4.0), 6.0)
		Audio.sfx("metal_clang", -8.0, 0.0, 1.4)
		if not await say([o[2]]) or not await go(STAND):
			return false
		nico.facing = 1
	return false

func _door_open() -> bool:
	return _door_t >= 60

func tick() -> void:
	_door_t = (_door_t + 1) % 120
	if _feeding:
		var was := _shut
		_shut = move_toward(_shut, 0.0 if _door_open() else 1.0, 0.16)
		if was == 1.0 and _shut < 1.0:
			Audio.sfx("door_iron", -14.0)
	else:
		_shut = move_toward(_shut, 0.0, 0.1)
	run_from_her -= 1
	var to := RUN + randf_range(-0.06, 0.06) if run_from_her > 0 else lerpf(CROSS, SWEET, mood)
	_needle = lerpf(_needle, to, 0.08)
	_gold = move_toward(_gold, 1.0 if _asked == 9 else 0.0, 0.02)
	if is_instance_valid(_coal):
		_coal.position = nico.position + Vector2(nico.facing * 20.0, 1.0)
	if full and not is_instance_valid(_coal):
		_coal = OddThings.draw(room, nico.position, func(n): OddThings.ink_dot(n, Vector2(0, -26), 4.6, Color("3a3444")))
	elif not full and is_instance_valid(_coal):
		room.remove_thing(_coal)
