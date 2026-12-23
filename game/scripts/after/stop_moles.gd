extends LineStop
## KNOCK FIRST: a hole in the wall, a heap beside it, and in a deck chair Ruth Kowal, retired. "This isn't work. It's a hobby." The hole
## goes straight to the next station; the stops it passes count as two coins each (result ahead). He walks in, or strikes the ring, or she
## tells him to: after a while he goes by himself.

const HOLE := 392.0
const CHAIR := 322.0

var hole: Hole = null
var kowal: NPC = null
var _ring: CombatMarks.Zone
var _go := false

func setup() -> void:
	hole = Hole.new()
	hole.put(room, at(HOLE, room.walk_top - 3.0), -7)
	kowal = room.spawn_npc("kowal", "kowal", at(CHAIR, 243), {"talk": false, "facing": 1})
	kowal.mode = "still"
	kowal.scripted_anim = "deck"
	for i in 2:
		var c := Chair.new()
		c.back = i == 0
		c.put(room, at(CHAIR, 242 + 2 * i), 0)
	_ring = CombatMarks.Zone.new()
	_ring.position = at(HOLE, room.walk_top + 12.0)
	_ring.look(CombatMarks.USE_COL, 32.0, 12.0, 0.8)
	_ring.z_index = -5
	room.add_child(_ring)

func play() -> Dictionary:
	var w: Array = LineProps.words(self, "talk")
	if not await until(func(): return s_of(nico) < HOLE + 110.0, 420) and not alive():
		return {}
	for k in 2:
		Audio.sfx("knock", -2.0)
		if not await wait(14):
			return {}
	room.call_out(kowal, str(w[0]), 1.6)
	room.offer("hole", short("sx_go_in"), short("sx_go_in"), _ring.position, func(): _go = true, Vector2(38, 24))
	kowal.scripted_anim = "deck_talk"
	if not await until(_in, 110) and not alive():
		return {}
	room.call_out(kowal, str(w[1]), 2.4)
	if not await until(_in, 170) and not alive():
		return {}
	kowal.scripted_anim = "deck"
	if not _go:
		kowal.scripted_anim = "deck_point"
		room.call_out(kowal, str(w[2]), 2.0)
		if not await until(_in, 200) and not alive():
			return {}
	return {"coins": 0, "ahead": true} if await _through() else {}

## He stands in it, or has pressed something beside it.
func _in() -> bool:
	var d := nico.position - _ring.position
	if absf(d.x) < 40.0 and absf(d.y) < 26.0 and nico.state == "attack":
		_go = true
	_go = _go or (absf(d.x) < 18.0 and d.y < 2.0)
	return _go

func _through() -> bool:
	room.withdraw("hole")
	line.open(room)
	nico.set_meta("cutscene_active", true)
	kowal.set_meta("cutscene_active", true)
	await line.walk(room, nico, _ring.position, 120.0, "run")
	if not alive():
		return false
	nico.facing = -1
	await line.walk(room, nico, at(HOLE, room.walk_top - 4.0), 40.0)
	Audio.sfx("crate_break", -6.0, 0.0, 0.6)
	var ok := await until(func():
		nico.modulate.a = maxf(0.0, nico.modulate.a - 0.05)
		return nico.modulate.a <= 0.0, 60)
	return ok and await wait(24)

func clear() -> void:
	room.withdraw("hole")
	nico.modulate.a = 1.0
	if room.cutscene:
		line.close(room)
	nico.position.y = maxf(nico.position.y, room.walk_top + 4.0)
	if is_instance_valid(_ring):
		_ring.queue_free()
	line.gone(room, "kowal")
	LineProps.sweep(room)

func tick() -> void:
	if hole.t % 95 == 40:                        # somebody in there is still at it
		hole.dirt = 34
		Audio.sfx("crate_break", -15.0, 0.05, 0.6)

## Through three rings of cast iron, neat as a door, with a miner's lamp on a nail.
class Hole extends LineProps.Drawn:
	var dirt := 0
	func tick() -> void:
		super()
		dirt = maxi(0, dirt - 1)
	func _edge(k: float) -> PackedVector2Array:
		var pts := PackedVector2Array([Vector2(-34 * k, 0)])
		for i in 15:
			var a := PI + PI * i / 14.0
			var r := 1.0 + 0.07 * sin(i * 2.6) + 0.04 * cos(i * 5.1)
			pts.append(Vector2(cos(a) * 35.0 * k * r, -24.0 * k + sin(a) * 50.0 * k * r))
		pts.append(Vector2(34 * k, 0))
		return pts
	func _draw() -> void:
		var painted := SpriteLib.draw_thing(self, "mole_hole")
		if not painted:
			draw_colored_polygon(_edge(1.13), Color("2a1c14"))
			draw_colored_polygon(_edge(1.05), Color("9a7044"))
			draw_colored_polygon(_edge(0.96), Color("5a3c26"))
			draw_colored_polygon(_edge(0.84), Color("1a100c"))
			draw_colored_polygon(_edge(0.60), Color("0a0607"))
		for i in 3:
			draw_circle(Vector2(2, -34), 9.0 + 6.0 * i + sin(t * 0.13), Color(1.0, 0.74, 0.32, 0.12), true, -1.0, true)
		draw_circle(Vector2(2, -34), 3.0, Color(1.0, 0.92, 0.66), true, -1.0, true)
		if dirt > 0:                                  # one more shovelful
			var k := 1.0 - dirt / 34.0
			for i in 9:
				draw_circle(Vector2(8.0 + (34.0 + 3.0 * i) * k, -22.0 - 90.0 * k * (1.0 - k) + 24.0 * k + 3.0 * sin(i * 2.0)), 2.2, Color("8a6238"), true, -1.0, true)
		if SpriteLib.draw_thing(self, "earth_heap", 0, Vector2(65, 7)):
			return
		for i in 7:                                   # the heap
			ellipse(Vector2(50.0 + 5.0 * i, 3.0 - 3.0 * (3 - absi(i - 3))), 12.0, 6.0 + 1.5 * (3 - absi(i - 3)), Color("7a5432").darkened(0.05 * (i % 3)))

## Striped canvas on a wooden frame, a thermos beside it, a blanket over her knees.
class Chair extends LineProps.Drawn:
	var back := false
	func tick() -> void:
		pass
	func _draw() -> void:
		if back:
			ellipse(Vector2(4, 5), 34, 7, Color(0.02, 0.01, 0.04, 0.45))
		if SpriteLib.draw_thing(self, "deck_chair", 0 if back else 1):
			return
		var wood := Color("b07a44")
		var seat := [Vector2(-25, -36), Vector2(-9, -8), Vector2(14, -14), Vector2(26, -15)]
		if back:                                      # the part behind her
			draw_line(Vector2(-29, -40), Vector2(20, 1), CombatMarks.INK, 5.0, true)
			draw_line(Vector2(-29, -40), Vector2(20, 1), wood, 3.0, true)
			draw_colored_polygon(PackedVector2Array([Vector2(-32, -44), Vector2(-20, -44), Vector2(2, -8), Vector2(-12, -5)]), Color("e8dcc0"))
			draw_colored_polygon(PackedVector2Array([Vector2(-28, -44), Vector2(-24, -44), Vector2(-3, -7), Vector2(-7, -6)]), Color("c8483c"))
			return
		for l in [[Vector2(28, -17), Vector2(-20, 3)], [Vector2(2, -14), Vector2(22, 3)]]:
			draw_line(l[0], l[1], CombatMarks.INK, 5.0, true)
			draw_line(l[0], l[1], wood, 3.0, true)
		for i in 3:                                   # the blanket: she has been here a while
			var a: Vector2 = seat[i]
			var b: Vector2 = seat[i + 1]
			if i == 0:
				continue
			for k in 3:
				var p := a.lerp(b, k / 3.0)
				var q := a.lerp(b, (k + 1) / 3.0)
				draw_colored_polygon(PackedVector2Array([p + Vector2(0, -11), q + Vector2(0, -9), q + Vector2(1, 8), p + Vector2(0, 9)]), Color("c8483c") if (k + i) % 2 == 0 else Color("e8dcc0"))
		draw_polyline(PackedVector2Array([seat[1] + Vector2(0, 9), seat[2] + Vector2(0, 9), seat[3] + Vector2(1, 8)]), CombatMarks.INK, 1.4, true)
		draw_rect(Rect2(-41, -13, 8, 15), CombatMarks.INK)
		draw_rect(Rect2(-40, -12, 6, 13), Color("5a8a78"))
		draw_rect(Rect2(-40, -15, 6, 4), Color("d8d0c0"))
