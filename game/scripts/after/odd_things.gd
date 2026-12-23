class_name OddThings
extends RefCounted
## What the odd calls put into the picture: things drawn with a few lines until they have a picture, props of other streets, light, and the
## sky over the Neon Mile.

## Something drawn by a function: OddThings.draw(room, at, func(n): n.draw_circle(..)). `live` = again in every tick. It can carry a light.
class Drawn extends Node2D:
	var paint := Callable()
	var live := false
	var z := 0.0                     # what RoomVisuals.add_follow_light asks of whoever it follows
	var facing := 1
	var dead := false
	func tick() -> void:
		if live:
			queue_redraw()
	func _draw() -> void:
		if paint.is_valid():
			paint.call(self)

## opts: live, under (another parent than the ground), stay (it is not taken away with the call), light [radius, color, energy]
static func draw(room: Node, at: Vector2, paint: Callable, opts: Dictionary = {}) -> Drawn:
	var n := Drawn.new()
	n.paint = paint
	n.live = opts.get("live", false)
	n.position = at
	if opts.get("stay", false):
		(opts.get("under", room.world_node) as Node).add_child(n)
	else:
		room.add_thing(n, opts.get("under", null))
	if opts.has("light"):
		room.vis.add_follow_light(n, opts.light[0], opts.light[1], opts.light[2], opts.get("light_at", Vector2.ZERO))
	return n

## The picture of a prop (a cone, a breaker box) that stands in no list of this street.
static func prop(room: Node, type: String, at: Vector2, opts: Dictionary = {}) -> Drawn:
	return draw(room, at, func(n: Drawn): prop_picture(n, type), opts)

static func prop_picture(n: CanvasItem, type: String, at: Vector2 = Vector2.ZERO) -> void:
	var info := SpriteLib.prop_info(type)
	var a: Array = info.anchor
	var t: Texture2D = info.texture
	n.draw_texture_rect(t, Rect2(at - Vector2(float(a[0]), float(a[1])), t.get_size() * float(info.scale)), false)

## A thing with its rendered picture; as long as that is missing `plain` draws it.
static func thing(n: CanvasItem, id: String, plain: Callable, frame: int = 0, at: Vector2 = Vector2.ZERO) -> void:
	if not SpriteLib.draw_thing(n, id, frame, at):
		plain.call()

static func ink_box(n: CanvasItem, r: Rect2, c: Color) -> void:
	n.draw_rect(r.grow(1.0), CombatMarks.INK)
	n.draw_rect(r, c)

static func ink_dot(n: CanvasItem, at: Vector2, rad: float, c: Color) -> void:
	n.draw_circle(at, rad + 1.0, CombatMarks.INK, true, -1.0, true)
	n.draw_circle(at, rad, c, true, -1.0, true)

## The stars over Bellwether. They slide down from above the picture as if one looked up (the camera cannot climb), everybody on the roof
## stays in sight below them. assets/fx2/stars.webp, 640 x 240 units; until it is there a sky of dots.
class StarSky extends CanvasLayer:
	const FOOT := 186.0              # where the sky ends, in units of the room: behind the parapet
	var room: Node
	var share := 0.0                 # 0 above the picture, 1 there
	var _want := 0.0
	var _dots: Array = []
	var _pic: Texture2D
	var _sheet := Drawn.new()
	var _t := 0.0
	func _init(r: Node) -> void:
		room = r
		layer = 4                    # above the street, below every word
		_pic = SpriteLib.tex("res://assets/fx2/stars.webp") if ResourceLoader.exists("res://assets/fx2/stars.webp") else null
		var dice := RandomNumberGenerator.new()
		dice.seed = 1988
		for i in 420:
			var far := dice.randf()
			var band := dice.randf() < 0.45       # nearly half of them lie in one bright river
			var x := dice.randf()
			var y := dice.randf()
			if band:
				y = clampf(0.72 - 0.5 * x + dice.randfn(0.0, 0.09), 0.0, 1.0)
			_dots.append([Vector2(x, y), 0.45 + 1.25 * far * far * far, dice.randf() * TAU, [Color("ffffff"), Color("cfe0ff"), Color("ffe9c4")][dice.randi() % 3]])
		_sheet.paint = _paint
		add_child(_sheet)
	func show_it(on: bool) -> void:
		_want = 1.0 if on else 0.0
	func gone() -> bool:
		return share <= 0.0 and _want <= 0.0
	func _process(d: float) -> void:
		if not is_instance_valid(room):
			return
		_t += d
		share = move_toward(share, _want, d)
		_sheet.queue_redraw()
	func _paint(n: Drawn) -> void:
		var size := n.get_viewport_rect().size
		var foot: float = (room.get_viewport().get_canvas_transform() * Vector2(0.0, FOOT)).y
		var up := (1.0 - ease(share, -2.0)) * foot
		if share <= 0.0:
			return
		if _pic != null:
			var big := maxf(size.x / _pic.get_width(), foot / _pic.get_height())
			var s := _pic.get_size() * big
			n.draw_texture_rect(_pic, Rect2((size.x - s.x) * 0.5, foot - s.y - up, s.x, s.y), false)
			return
		var soft := 34.0
		var deep := Color("070a24")
		var low := Color("1b2560")
		var rows := [[-up, deep], [foot - soft - up, low], [foot - up, Color(low, 0.0)]]
		for i in 2:
			n.draw_polygon(PackedVector2Array([Vector2(0, rows[i][0]), Vector2(size.x, rows[i][0]), Vector2(size.x, rows[i + 1][0]), Vector2(0, rows[i + 1][0])]),
				PackedColorArray([rows[i][1], rows[i][1], rows[i + 1][1], rows[i + 1][1]]))
		for s in _dots:
			var at := Vector2(s[0].x * size.x, s[0].y * (foot - soft * 0.5) - up)
			var a := 0.72 + 0.28 * sin(_t * 1.7 + float(s[2]))
			if s[1] > 1.2:
				n.draw_circle(at, float(s[1]) * 3.0, Color(s[3], 0.10 * a), true, -1.0, true)
			n.draw_circle(at, float(s[1]), Color(s[3], a), true, -1.0, true)
