class_name TrainNine
extends Node2D
## NUMBER 9 as one thing (docs/after_hours/6_art.md, 6.6): the far wall with its seats, whoever rides, the near wall with its doors, the bars
## of light her windows throw on the platform and the red tail lamp all move together. She stands between the window wall and the platform:
## whoever walks there walks in front of her, whoever rides is seen through her windows, and behind them the sea. Left and right she is cut
## off where a tunnel or a wall begins (`lo`, `hi`).
##
##   var nine := TrainNine.put(room, 1174.0, 466.0, 1696.0)      her left end at x 1174
##   if not await nine.go(1204.0, 454.0, 4.2): return            she rolls in and stops to the inch
##   nine.door = 1.0  /  nine.open(true)                         the first door
##   nine.board(actor, nine.WINDOWS[0], "sit_back")              somebody rides, so many units from her left end; get_off(actor)
##   nine.pull_out()                                             she leaves: 6 units a second and 22.5 more every second; `gone` ticks since
##   nine.beams = 1.0  nine.glow = 0.0  nine.mirror = 1.0        light through her on the floor; lamps in her windows; her middle window is a mirror
##   nine.take_away()

const FOOT := 206.0
const EDGE := 214.0                      # of the platform: here the bars of light begin
const WINDOWS := [126.0, 183.0, 240.0, 297.0, 354.0]
const DOOR := 66.0                       # the middle of the first door; it has two leaves of 20
const LEAF := 20.0
const SILL := [29.0, 112.0]              # its upper and lower edge, from her roof down
const SEAT := 186.0

var room: Node
var x := 0.0:
	set(v):
		x = v
		_dirty = true
var lo := -INF
var hi := INF
var door := 0.0:
	set(v):
		door = v
		_dirty = true
var beams := 0.0:
	set(v):
		beams = v
		_dirty = true
var glow := 0.0:
	set(v):
		glow = v
		_dirty = true
var mirror := 0.0:
	set(v):
		mirror = v
		_dirty = true
var skin := Color.WHITE:                 # the light on her outside
	set(v):
		skin = v
		_dirty = true
var garland := false
var gone := -1                           # ticks since she has begun to pull out, -1 = she has not
var _from := 0.0
var _riders: Array = []                  # [who, units from her left end]
var _parts: Array = []
var _dirty := true

static func put(r: Node, at: float, left: float = -INF, right: float = INF) -> TrainNine:
	var n := TrainNine.new()
	n.room = r
	n.lo = left
	n.hi = right
	n.x = at
	n.y_sort_enabled = true
	for row in [["far", 181.0], ["near", FOOT], ["beams", EDGE]]:
		var p := Part.new()
		p.train = n
		p.what = str(row[0])
		p.position.y = float(row[1])
		if p.what == "beams":
			p.z_index = -13
			p.material = CanvasItemMaterial.new()
			p.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		n.add_child(p)
		n._parts.append(p)
	r.add_thing(n)
	return n

func take_away() -> void:
	for row in _riders.duplicate():
		get_off(row[0])
	if is_instance_valid(room):
		room.remove_thing(self)

# ---------------------------------------------------------------- she moves
## Rolls from one place to the other and brakes all the way. False = she is gone.
func go(from: float, to: float, secs: float) -> bool:
	var t := 0.0
	x = from
	while is_inside_tree() and t < secs:
		if not get_tree().paused:
			t += 1.0 / 60.0
			x = lerpf(to, from, pow(1.0 - minf(t / secs, 1.0), 2.0))
		await get_tree().physics_frame
	return is_inside_tree()

func pull_out() -> void:
	_from = x
	gone = 0

## How far she has gone `t` ticks after the first coupling.
static func way(t: int) -> float:
	var s := t / 60.0
	return 6.0 * s + 11.25 * s * s

func open(on: bool) -> void:
	Audio.sfx("bus_door", -4.0, 0.0, 0.9)
	create_tween().tween_property(self, "door", 1.0 if on else 0.0, 0.5)

# ---------------------------------------------------------------- who rides
func board(who: Node2D, dx: float, pose: String = "", look: int = 0) -> void:
	get_off(who)
	_riders.append([who, dx])
	if who is Actor:
		who.no_shadow = true
		who.scripted_anim = pose
		if look != 0:
			who.facing = look
	_carry()

func get_off(who: Node2D) -> void:
	for row in _riders.duplicate():
		if not is_instance_valid(row[0]) or row[0] == who:
			_riders.erase(row)
	if is_instance_valid(who):
		who.visible = true
		if who is Actor:
			who.no_shadow = false

## Walks through the car while she stands or rolls. -1 = he is not aboard.
func place_of(who: Node2D) -> float:
	for row in _riders:
		if is_instance_valid(row[0]) and row[0] == who:
			return row[1]
	return -1.0

func move_in(who: Node2D, dx: float) -> void:
	for row in _riders:
		if is_instance_valid(row[0]) and row[0] == who:
			row[1] = dx

func _carry() -> void:
	for row in _riders:
		if is_instance_valid(row[0]):
			var at := x + float(row[1])
			row[0].position = Vector2(at, SEAT)
			row[0].visible = at > lo + 10.0 and at < hi - 10.0

func tick() -> void:
	pass

func _physics_process(_d: float) -> void:
	if get_tree().paused:
		return
	if gone >= 0:
		gone += 1
		x = _from - way(gone)
	_carry()
	if _dirty:
		_dirty = false
		for p in _parts:
			p.queue_redraw()

# ---------------------------------------------------------------- her picture
class Part extends Node2D:
	var train: TrainNine
	var what := ""
	func _draw() -> void:
		train.paint(self, what)

func paint(on: Node2D, what: String) -> void:
	match what:
		"far":
			if glow > 0.0:
				for w in WINDOWS:
					_box(on, Rect2(w - 25.0, -66.0, 50.0, 46.0), 181.0 + 5.0, Color(1.0, 0.80, 0.42, glow))
			var t := _picture("train_far")
			if t.is_empty():
				_box(on, Rect2(4.0, -107.0, 472.0, 107.0), FOOT, Color("6b4a30"))
			else:
				_cut(on, t, Rect2(0, 0, 480, 120), FOOT, 0.0, skin.lerp(Color.WHITE, 0.55))
		"near":
			if mirror > 0.0:
				var at := x + WINDOWS[2]
				if at > lo + 30.0 and at < hi - 30.0:
					SpriteLib.draw_thing(on, "mirror_win", 0, Vector2(at, 139.0 - FOOT), Color(1, 1, 1, mirror))
			var t := _picture("train_near")
			if t.is_empty():
				_box(on, Rect2(0, -118, 480, 40), FOOT, Color("7a2430"))
				_box(on, Rect2(0, -46, 480, 46), FOOT, Color("7a2430"))
				return
			var left := DOOR - LEAF
			var right := DOOR + LEAF
			_cut(on, t, Rect2(0, 0, left, 118), FOOT, 0.0, skin)
			_cut(on, t, Rect2(right, 0, 480.0 - right, 118), FOOT, 0.0, skin)
			_cut(on, t, Rect2(left, 0, 2.0 * LEAF, SILL[0]), FOOT, 0.0, skin)
			_cut(on, t, Rect2(left, SILL[1], 2.0 * LEAF, 118.0 - SILL[1]), FOOT, 0.0, skin)
			_cut(on, t, Rect2(left, SILL[0], LEAF, SILL[1] - SILL[0]), FOOT, -door * (LEAF - 1.0), skin)
			_cut(on, t, Rect2(DOOR, SILL[0], LEAF, SILL[1] - SILL[0]), FOOT, door * (LEAF - 1.0), skin)
			if garland and x + 6.0 > lo and x + 6.0 < hi:
				_flowers(on, Vector2(x + 6.0, -35.0))
		"beams":
			var t := _picture("train_beams")
			if beams > 0.0 and not t.is_empty():
				_cut(on, t, Rect2(0, 0, 320, 60), EDGE, 0.0, Color(1, 1, 1, beams))

func _picture(id: String) -> Dictionary:
	return SpriteLib.thing(id)

## A piece of a picture, `src` in units from its upper left corner, `shift` units further along; what sticks out of the tunnel is not there.
func _cut(on: Node2D, t: Dictionary, src: Rect2, foot: float, shift: float, tint: Color) -> void:
	var den := float(t.den)
	var left := x - float(t.ox) / den + shift
	src.size.x = minf(src.size.x, float(t.w) / den - src.position.x)
	src.size.y = minf(src.size.y, float(t.h) / den - src.position.y)
	var a := maxf(left + src.position.x, lo)
	var b := minf(left + src.end.x, hi)
	if b - a < 0.1 or src.size.y <= 0.0:
		return
	var top := foot - float(t.oy) / den + src.position.y
	on.draw_texture_rect_region(t.tex, Rect2(a, top - on.position.y, b - a, src.size.y), Rect2((a - left) * den, src.position.y * den, (b - a) * den, src.size.y * den), tint)

func _box(on: Node2D, r: Rect2, foot: float, col: Color) -> void:
	var a := maxf(x + r.position.x, lo)
	var b := minf(x + r.end.x, hi)
	if b > a:
		on.draw_rect(Rect2(a, foot + r.position.y - on.position.y, b - a, r.size.y), col)

## Paper flowers round her head lamp. Mara has tied them on, Otis has counted them.
func _flowers(on: Node2D, at: Vector2) -> void:
	if SpriteLib.draw_thing(on, "lamp_wreath", 0, at):
		return
	for i in 9:
		var p := at + Vector2.from_angle(TAU * i / 9.0) * 8.5
		on.draw_circle(p, 3.2, Color("2a1626"))
		on.draw_circle(p, 2.5, [Color("f2b83a"), Color("e8647a"), Color("f4ead0")][i % 3])
		on.draw_circle(p, 0.9, Color("7a3a2c"))
