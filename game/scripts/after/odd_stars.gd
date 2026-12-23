extends OddCall
## THERE'S ONLY SIGNS: Olly is seven, his book says there are stars. Nico goes from switch to switch, the roofs go dark a quarter at a
## time, then Tess asks the Neon Mile. And then nobody says anything for a while.

const SWITCHES := [170.0, 615.0, 850.0, 1185.0]
const PARTS := [[-80.0, 392.0], [392.0, 732.0], [732.0, 1018.0], [1018.0, 1700.0]]      # which roofs hang on which of them
const SCOPE := Vector2(1326, 236)
const BOXES := 219.0

var olly: NPC
var sky: OddThings.StarSky
var _off := [false, false, false, false]
var _veil := [0.0, 0.0, 0.0, 0.0]    # how dark each quarter is
var _mile := [0.0, 0.0, 0.0, 0.0, 0.0]
var _mile_off := 0                   # how many fifths of the skyline are out
var _curtain: OddThings.Drawn
var _seen := Vector2.ZERO            # the piece of the street the skyline was cut into
var _to_nico := false
var _boxes: Array = []

func dress() -> void:
	olly = person("nc_olly", "townc", SCOPE + Vector2(-16, 6), {"facing": 1})
	olly.scale = Vector2(0.72, 0.72)
	_curtain = OddThings.draw(room, Vector2.ZERO, _dark, {"live": true, "under": room.bg_root})
	for i in 4:
		_boxes.append(OddThings.draw(room, Vector2(SWITCHES[i], BOXES), func(n): _box(n, i), {"live": true}))

func _box(n: CanvasItem, i: int) -> void:
	OddThings.prop_picture(n, "breaker_box")
	OddThings.ink_dot(n, Vector2(0, -30), 2.4, Color("5a4a58") if _off[i] else Color("ffcf5a"))
	if not _off[i]:
		n.draw_circle(Vector2(0, -30), 7.0, Color(1.0, 0.8, 0.35, 0.18), true, -1.0, true)

## What has been switched off lies in the dark: over the walls and the skyline, behind everybody.
func _dark(n: CanvasItem) -> void:
	for i in 4:
		if _veil[i] > 0.0:
			_band(n, PARTS[i][0], PARTS[i][1], 0.62 * _veil[i])
	for i in 5:
		if _mile[i] > 0.0:
			var w := (_seen.y - _seen.x) / 5.0
			_band(n, _seen.x + w * i - (400.0 if i == 0 else 0.0), _seen.x + w * (i + 1) + (400.0 if i == 4 else 0.0), 0.72 * _mile[i])

func _band(n: CanvasItem, x0: float, x1: float, a: float) -> void:
	var c := Color(0.03, 0.02, 0.11, a)
	var clear_c := Color(c, 0.0)
	n.draw_rect(Rect2(x0 + 8, -40, x1 - x0 - 16, 254), c)
	for s in [[x0 - 8, x0 + 8, clear_c, c], [x1 - 8, x1 + 8, c, clear_c]]:
		n.draw_polygon(PackedVector2Array([Vector2(s[0], -40), Vector2(s[1], -40), Vector2(s[1], 214), Vector2(s[0], 214)]),
			PackedColorArray([s[2], s[3], s[3], s[2]]))

func play() -> bool:
	if not await say(row.meet):
		return false
	var n := 0
	while n < 4:
		var left := range(4).filter(func(i): return not _off[i])
		left.sort_custom(func(a, b): return absf(SWITCHES[a] - nico.position.x) < absf(SWITCHES[b] - nico.position.x))
		var i := await choose(left.map(func(j): return {"word": k.short("odd off"), "at": Vector2(SWITCHES[j], 232), "reach": Vector2(26, 60)}))
		if i < 0:
			return false
		_switch(left[i])
		if n < 3:
			_count(n)
		n += 1
	if not await wait(100):
		return false
	_count(3)
	if not await wait(210) or not await radio(row.mile[0]):
		return false
	_to_nico = true
	still()                              # he stands and looks at it
	nico.calm["pose"] = "look_up"
	Audio.stop_music(2.0)
	if not await wait(150):
		return false
	_seen = Vector2(room.cam_left(), room.cam_right())
	for i in 5:                          # from left to right, each lower than the last; the Low Light is the last one
		_mile_off = i + 1
		Audio.sfx("windows_off", -2.0 - i * 1.5, 0.0, 1.0 - i * 0.12)
		if not await wait(34 if i < 3 else 62):
			return false
	if not await until(func(): return not _to_nico, 900) and not alive():
		return false
	return await _look_up()

func _switch(i: int) -> void:
	_off[i] = true
	Audio.sfx("breaker_off", -8.0)
	Audio.sfx("lamp_off")
	for g in room.vis.glows:
		if not g.has("follow") and float(g.x) >= PARTS[i][0] and float(g.x) < PARTS[i][1]:
			g.energy = 0.0

## Olly counts. He has a loud voice for his size.
func _count(n: int) -> void:
	if room.on_screen(olly, -20.0):
		bub(olly, row.count[n], false)
	else:
		radio(["nc_olly", "neutral", row.count[n]], false)

func _look_up() -> bool:
	var home := [person("star_a", "towna", Vector2(nico.position.x - 118.0, 300), {"facing": 1}), person("star_b", "townd", Vector2(nico.position.x + 128.0, 292), {"facing": -1})]
	for a in room.npcs:                  # whoever happens to be up here stops, too
		a.mode = "idle"
		a.scripted_anim = "look_up"
	for a in home:
		a.modulate.a = 0.0
		create_tween().tween_property(a, "modulate:a", 1.0, 2.0)
	k.world_quiet(true)
	Audio.hush_ambient(true, 1.5)
	room.vis.set_darkness(0.3, 1.0)
	sky = OddThings.StarSky.new(room)
	room.add_child(sky)
	sky.show_it(true)
	if not await quiet(60 + 480, 300):       # nobody says anything
		return false
	if not await say(row.stars):
		return false
	if not await press(k.short("odd wave")):
		return false
	nico.calm["pose"] = "wave"
	olly.scripted_anim = "victory"
	if not await quiet(200, 120) or not await radio(row.lights[0]):
		return false
	sky.show_it(false)
	room.vis.set_darkness(0.8, 1.2)
	for i in 5:                          # and back, from right to left
		_mile_off = -(5 - i)
		Audio.sfx("windows_on", -8.0 + i, 0.0, 0.8 + i * 0.08)
		if not await wait(16):
			return false
	_off = [false, false, false, false]
	Audio.hush_ambient(false, 1.0)
	Audio.sfx("applause", -6.0)          # from below
	k.world_quiet(false)
	nico.calm["pose"] = "stroll"
	for a in room.npcs:
		a.scripted_anim = ""
	return await wait(110)

func tick() -> void:
	for i in 4:
		_veil[i] = move_toward(_veil[i], 1.0 if _off[i] else 0.0, 0.05)
	for i in 5:
		_mile[i] = move_toward(_mile[i], 1.0 if (_mile_off > i if _mile_off >= 0 else i < -_mile_off - 1) else 0.0, 0.09)
	if _to_nico:
		var side := 1.0 if olly.position.x > nico.position.x else -1.0
		if trail(olly, nico.position + Vector2(side * 28.0, -2.0), 150.0):
			_to_nico = false
			olly.scripted_anim = "look_up"

func clear() -> void:
	Audio.hush_ambient(false, 0.0)
	if is_instance_valid(sky):
		sky.queue_free()
