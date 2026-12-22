extends Node2D
## The door of a lift: two brass leaves that slide apart, the light behind them, and between the two whoever waits in the
## doorway. It is drawn here because a painted wall cannot open. The room's picture only needs a frame around it, HALF wide to
## either side of the door's x and TALL high, standing on the foot of the wall.
## People at y 219 stand in the doorway: behind the leaves, in front of the light.
## glass = a gate of the round lifts in the Atrium: the cage and its light are painted, only two panes of glass slide.

const HALF := 26.0
const TALL := 68.0
const BRASS := Color(0.76, 0.58, 0.28)
const GROUND := 214.0                    # the foot of the wall: there its pictures were taken (tools/scenery/things/tower.py)
const CAGE_R := 25.34                    # a round lift: how far its gate stands from the middle, and the row of screen lines it stands on
const CAGE_Y := 203.44
## What falls out of each of the halls in the picture "lift_hall"
const SPILL := [Color(1.0, 0.72, 0.86), Color(1.0, 0.80, 0.56), Color(1.0, 0.84, 0.60), Color(0.80, 0.84, 1.0), Color(0.86, 1.0, 0.72), Color(1.0, 0.76, 0.46), Color(0.74, 1.0, 0.78)]

var light := Color(1.0, 0.86, 0.62)      # what falls in from outside
var hall := -1                           # what stands behind it: 0 the Atrium, 1 to 6 the floors 4, 8, 12, 20, 27, 31; -1 = only light
var glass := false
var _vis: RoomVisuals = null
var _mood := ""
var open := 0.0                          # 0 = shut, 1 = open
var _to := 0.0
var _step := 0.05
var _back := Node2D.new()

func setup(room: Node, x: float, is_open: bool) -> void:
	open = 1.0 if is_open else 0.0
	_to = open
	_vis = room.vis
	position = Vector2(x, 220.4)
	_back.position = Vector2(x, 217.0)
	_back.draw.connect(_draw_back)
	room.world_node.add_child(_back)
	room.world_node.add_child(self)

## To 1 (open) or 0 (shut) within so many seconds.
func slide(to: float, secs: float = 0.33) -> void:
	_to = to
	_step = 1.0 / maxf(secs * 60.0, 1.0)

func _physics_process(_dt: float) -> void:
	if glass and is_instance_valid(_vis) and _vis.mood != _mood:
		_mood = _vis.mood
		queue_redraw()
	if open == _to:
		return
	open = move_toward(open, _to, _step)
	queue_redraw()
	_back.queue_redraw()

func _draw_back() -> void:
	if open <= 0.01 or glass:
		return
	if hall >= 0 and SpriteLib.draw_thing(_back, "lift_hall", hall, Vector2(0, GROUND - _back.position.y)):
		for i in 5:                      # the light it throws on the carpet ends nowhere
			var c: Color = Color(SPILL[hall], 0.085 * open)
			var off := Color(c, 0.0)
			var near := HALF * open - i * 1.6
			if near < 1.0:
				break
			_back.draw_polygon(PackedVector2Array([Vector2(-near, -1), Vector2(near, -1), Vector2(near + 20.0 - i * 3.0, 40), Vector2(-near - 20.0 + i * 3.0, 40)]), PackedColorArray([c, c, off, off]))
		return
	_back.draw_rect(Rect2(-HALF, 1.0 - TALL, HALF * 2.0, TALL), Color(0.13, 0.09, 0.11))
	var glow := light
	for i in 4:                          # brighter towards the floor
		glow.a = 0.16 + 0.1 * i
		_back.draw_rect(Rect2(-HALF * open, 1.0 - TALL + TALL * 0.25 * i, HALF * 2.0 * open, TALL * 0.25), glow)
	glow.a = 0.2 * open
	_back.draw_colored_polygon(PackedVector2Array([Vector2(-HALF * open, 1), Vector2(HALF * open, 1), Vector2(HALF + 14, 32), Vector2(-HALF - 14, 32)]), glow)

func _draw() -> void:
	if glass and SpriteLib.has_thing("cage_door"):
		_gate()
		return
	var w := HALF * (1.0 - open)
	if w < 0.6:
		return
	var pic := {} if glass else SpriteLib.thing("lift_leaf")
	if not pic.is_empty():
		_leaves(pic, w)
		return
	for side in [-1, 1]:
		var leaf := Rect2(-HALF if side < 0 else HALF - w, -2.4 - TALL, w, TALL)
		if glass:
			_pane(leaf, side)
			continue
		draw_rect(leaf, BRASS)
		draw_rect(leaf.grow(-minf(3.0, w * 0.3)), BRASS.darkened(0.16))
		var edge: float = leaf.end.x if side < 0 else leaf.position.x
		draw_line(Vector2(edge, leaf.position.y), Vector2(edge, leaf.end.y), BRASS.darkened(0.55), 1.0)

## The two leaves go into the wall: of each one sees the w units next to the gap.
func _leaves(pic: Dictionary, w: float) -> void:
	var y: float = GROUND - position.y - pic.oy / pic.den
	var h: float = pic.h / pic.den
	var n: float = w * pic.den
	draw_texture_rect_region(pic.tex, Rect2(-HALF, y, w, h), Rect2(pic.ox - n, 0, n, pic.h))
	draw_texture_rect_region(pic.tex, Rect2(HALF - w, y, w, h), Rect2(pic.w + pic.ox, 0, n, pic.h))
	if open > 0.0:
		for s in [-1.0, 1.0]:
			draw_line(Vector2(s * (HALF - w), y), Vector2(s * (HALF - w), y + h), RecordsThings.INK, 1.2)
			for i in 4:                  # the shadow of the frame they slide behind
				draw_line(Vector2(s * (HALF - 0.5 - i), y), Vector2(s * (HALF - 0.5 - i), y + h), Color(RecordsThings.INK, 0.4 - 0.1 * i), 1.0)

## The gate of a round lift goes around the car as it opens. The glass is only what shines on it.
func _gate() -> void:
	SpriteLib.draw_thing(self, "cage_door_late" if _mood == "late" else "cage_door", roundi(open * 7.0), Vector2(0, GROUND - position.y))
	var at := func(a: float, z: float) -> Vector2: return Vector2(CAGE_R * sin(a), CAGE_Y - position.y + 7.83 * cos(a) - 26.63 * z)
	for s in [-1.0, 1.0]:
		for q in [[0.26, 0.44], [0.52, 0.58]]:
			var a: float = 0.012 + open * 0.96 + q[0]
			var b: float = a + q[1] - q[0]
			if b + 0.22 > 1.45:
				continue
			for k in 3:                  # softer at the edges
				var e: float = (b - a) * 0.12 * k
				draw_colored_polygon(PackedVector2Array([at.call(s * (a + e), 0.95), at.call(s * (b - e), 0.95), at.call(s * (b - e + 0.22), 2.22), at.call(s * (a + e + 0.22), 2.22)]), Color(1.0, 0.97, 0.90, 0.055))

func _pane(r: Rect2, side: int) -> void:
	draw_rect(r, Color(0.86, 0.93, 1.0, 0.13))
	var k := r.size.x / HALF
	var x := r.position.x + r.size.x * 0.32
	draw_colored_polygon(PackedVector2Array([Vector2(x, r.end.y - 6), Vector2(x + 5.0 * k, r.end.y - 6), Vector2(x + 11.0 * k, r.position.y + 5), Vector2(x + 6.0 * k, r.position.y + 5)]), Color(1, 1, 1, 0.16))
	draw_rect(r, BRASS, false, 1.4, true)
	draw_line(Vector2(r.position.x, r.position.y + TALL * 0.62), Vector2(r.end.x, r.position.y + TALL * 0.62), BRASS, 1.2, true)
	var edge: float = r.end.x if side < 0 else r.position.x
	draw_line(Vector2(edge, r.position.y), Vector2(edge, r.end.y), BRASS.lightened(0.25), 1.8, true)
	draw_circle(Vector2(edge - side * -3.0 * k, r.position.y + TALL * 0.55), 1.3, BRASS.lightened(0.45), true, -1.0, true)
