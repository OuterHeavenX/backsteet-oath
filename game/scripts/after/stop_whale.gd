extends LineStop
## The door without a name. Nobody is here, and nobody says a word.
##
## It is dark. He walks in along the whale, from her tail to her head, and every lamp on her spine goes on as he comes past, six of
## them. He turns round and looks up. The sea leans on the tube, and the bones hum, very low. Dust comes out of the joints. And then
## something outside, on the other side of the iron, goes slowly by, and answers. The lamps dim as it passes and come back. That is all.
## Then the records lie there, the whole shelf, and he may have any of them. Nothing is explained.
##
## 25 seconds. A tap brings up SKIP, a second one goes straight to the records.

const DateThings := preload("res://scripts/act4/date_things.gd")
const LAMPS := [520.0, 472.0, 424.0, 376.0, 328.0, 280.0]      # x in the room, from the tail on
const HEAD := 292.0                  # where he stops

var deep: Deep = null
var _skip := false
var _skipper: CanvasLayer = null
var _was := 1.0

func setup() -> void:
	_was = room.vis.darkness
	room.vis.set_darkness(0.22, 0.01)
	deep = Deep.new()
	deep.put(room, Vector2.ZERO, -8)
	Audio.hold_music(true)

func play() -> Dictionary:
	line.open(room, nico.position.x - 40.0, 1.0)
	_skipper = DateThings.Skipper.new()
	_skipper.quiet = true
	_skipper.room = room
	_skipper.pressed.connect(func(): _skip = true)
	room.add_child(_skipper)
	await _look()
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	if not alive():
		return {}
	line.pose(nico, "")
	for i in LAMPS.size():
		deep.on(i)
	room.vis.set_darkness(0.92, 1.2)
	Audio.hold_music(false)
	nico.position = Vector2(HEAD, 258)
	line.close(room)
	room.focus_camera(330.0)
	await _record()
	return {"coins": 0, "whale": true} if alive() else {}

## False = he has tapped it away, or this try is over.
func _beat(ticks: int) -> bool:
	return not await until(func(): return _skip, ticks) and alive()

func _look() -> void:
	nico.scripted_anim = "walk"
	nico.facing = -1
	var went := [0]
	var there := await until(func():
		went[0] += 1
		nico.position = nico.position.move_toward(Vector2(HEAD, 258), 1.05)
		room.focus_camera(maxf(nico.position.x - 46.0, 340.0), 1.0)
		for i in LAMPS.size():
			if nico.position.x < LAMPS[i] + 30.0 and deep.on(i):
				Audio.sfx("lamp_on", -8.0, 0.0, 0.8)
		return _skip or nico.position.x <= HEAD + 0.5, 900)
	nico.scripted_anim = ""
	if not there or _skip or not alive():
		return
	nico.facing = 1
	line.pose(nico, "stand")
	if not await _beat(70):
		return
	line.pose(nico, "look_up")
	room.focus_camera(350.0, 1.12, 150.0)
	Audio.sfx("creak", -6.0, 0.0, 0.6)
	room.shake(1)
	if not await _beat(50):
		return
	Audio.sfx("whale", 2.0, 0.0, 0.82)               # she
	deep.hum = 1.0
	if not await _beat(330):
		return
	deep.hum = 0.0
	if not await _beat(80):                              # nothing, for as long as one can bear it
		return
	Audio.sfx("whale", -5.0, 0.0, 1.12)              # and somebody out there
	deep.pass_by()
	if not await _beat(420):
		return
	await _beat(90)

## Any record of the whole shelf that is not on already.
func _record() -> void:
	var rows: Dictionary = line.records.rows()
	var cards: Array = line.records.offer(99).map(func(id): return {"id": id, "head": rows[id].shelf, "icon": SpriteLib.icon(rows[id].disc), "text": rows[id].does, "note": rows[id].by})
	if cards.is_empty():
		return
	var id: String = await CardBoard.ask(line.world, {"title": "Kettle Street After Dark", "sub": short("sx_hint_record"), "cards": cards})
	if id != "" and alive():
		line.records.put_on(id)
		await line.records._needle_down(id)      # the room does not change behind these doors: the new song has to be put on here

func clear() -> void:
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	Audio.hold_music(false)
	line.pose(nico, "")
	if room.cutscene:
		line.close(room)
	room.release_camera()
	room.vis.set_darkness(_was, 0.8)
	LineProps.sweep(room)

## Lamps, hum, dust, and the shadow that goes by. Between the wall and everybody who stands before it. The room is dark, and a lamp shows
## what it hangs over: a round piece of the painted wall as it is by day, bright in the middle and gone at the rim.
class Deep extends LineProps.Drawn:
	const PX := 3.0                          # texels to a unit, and how far above y 0 the picture begins
	const UP := 28.0
	var lit := [-1, -1, -1, -1, -1, -1]      # the tick in which each went on
	var hum := 0.0
	var _hum := 0.0
	var gone_by := -1.0                      # x of what passes outside, -1 = nobody
	var wall: Texture2D
	var pools: Array = []

	func on(i: int) -> bool:
		if lit[i] >= 0:
			return false
		lit[i] = t
		var p := [LAMPS[i], 262.0, 70.0, Color(0.95, 0.80, 0.58), 0.0]      # and whoever stands under it is lit
		room.vis.pools.append(p)
		pools.append(p)
		return true

	func _exit_tree() -> void:
		if is_instance_valid(room) and is_instance_valid(room.vis):
			for p in pools:
				room.vis.pools.erase(p)

	func pass_by() -> void:
		gone_by = 760.0

	func tick() -> void:
		super()
		_hum = move_toward(_hum, hum, 0.014)
		if gone_by > -400.0 and gone_by != -1.0:
			gone_by -= 2.3
		for i in pools.size():
			pools[i][4] = 0.75 * _light(LAMPS.find(pools[i][0]))

	func _light(i: int) -> float:
		if lit[i] < 0:
			return 0.0
		var k := minf(1.0, (t - lit[i]) / 50.0) * (0.95 + 0.05 * sin(t * 0.05 + i))
		k *= 1.0 - 0.16 * _hum * (0.5 + 0.5 * sin(t * 0.11 + i * 0.7))
		return k * (1.0 - 0.85 * _over(LAMPS[i]))

	## How much of the big shadow lies on x.
	func _over(x: float) -> float:
		return clampf(1.0 - absf(x - gone_by) / 170.0, 0.0, 1.0) if gone_by != -1.0 else 0.0

	## A piece of the wall round `at`, lit by `k`.
	func _show(at: Vector2, r: Vector2, k: float) -> void:
		var size := wall.get_size()
		var rims := [0.0, 0.45, 0.75, 1.0]
		var a := [1.0, 0.86, 0.36, 0.0]
		for ring in 3:
			for s in 28:
				var q := PackedVector2Array()
				var c := PackedColorArray()
				var uv := PackedVector2Array()
				for e in [[ring, s], [ring + 1, s], [ring + 1, s + 1], [ring, s + 1]]:
					if ring == 0 and e[0] == 0 and e[1] == s + 1:
						continue
					var p: Vector2 = at + Vector2(cos(TAU * e[1] / 28.0) * r.x, sin(TAU * e[1] / 28.0) * r.y) * rims[e[0]]
					q.append(p)
					c.append(Color(1.0, 0.97, 0.90, a[e[0]] * k))
					uv.append(Vector2(p.x * PX, (p.y + UP) * PX) / size)
				draw_polygon(q, c, uv, wall)

	func _draw() -> void:
		if wall == null:
			var m := str(room.vis.mood)
			wall = SpriteLib.tex("res://assets/bg2/sx_bore/%sbase_0.webp" % (m + "/" if m != "" else ""))
			if wall == null:
				return
		for i in 6:
			var k := _light(i)
			if k > 0.0:
				_show(Vector2(LAMPS[i], 132), Vector2(78, 74), k)
				_show(Vector2(LAMPS[i], 262), Vector2(74, 34), k * 0.55)
				for g in 3:
					draw_circle(Vector2(LAMPS[i], 101), 3.0 + 5.0 * g, Color(1.0, 0.84, 0.5, 0.30 * k), true, -1.0, true)
				draw_circle(Vector2(LAMPS[i], 101), 2.2, Color(1.0, 0.96, 0.8, k), true, -1.0, true)
		if gone_by != -1.0 and gone_by > -400.0:
			for k in 7:                               # so large that it has no edge
				ellipse(Vector2(gone_by, 118.0 + 8.0 * sin(t * 0.02)), 230.0 - 24.0 * k, 84.0 - 8.0 * k, Color(0.01, 0.02, 0.06, 0.10))
			for k in 4:                               # and the tail comes long after it
				ellipse(Vector2(gone_by + 270.0 - k * 6.0, 108.0 + 22.0 * sin(t * 0.045)), 62.0 - 11.0 * k, 26.0 - 5.0 * k, Color(0.01, 0.02, 0.06, 0.12))
		var stir := maxf(_hum, _over(365.0) * 0.8)
		if stir > 0.02:
			for i in 40:                              # dust out of the joints
				var f := fposmod(t * (0.005 + 0.003 * fposmod(i * 0.37, 1.0)) + i * 0.618, 1.0)
				draw_circle(Vector2(170.0 + 10.6 * i + 3.0 * sin(f * 6.0 + i), 50.0 + 158.0 * f * f), 0.8 + 0.6 * fposmod(i * 0.71, 1.0), Color(1.0, 0.86, 0.6, stir * sin(f * PI) * 0.75), true, -1.0, true)
