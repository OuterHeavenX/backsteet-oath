extends Node2D
## The door of a lift: two brass leaves that slide apart, the light behind them, and between the two whoever waits in the
## doorway. It is drawn here because a painted wall cannot open. The room's picture only needs a frame around it, HALF wide to
## either side of the door's x and TALL high, standing on the foot of the wall.
## People at y 219 stand in the doorway: behind the leaves, in front of the light.
## glass = a gate of the round lifts in the Atrium: the cage and its light are painted, only two panes of glass slide.

const HALF := 26.0
const TALL := 68.0
const BRASS := Color(0.76, 0.58, 0.28)

var light := Color(1.0, 0.86, 0.62)      # what falls in from outside
var glass := false
var open := 0.0                          # 0 = shut, 1 = open
var _to := 0.0
var _step := 0.05
var _back := Node2D.new()

func setup(room: Node, x: float, is_open: bool) -> void:
	open = 1.0 if is_open else 0.0
	_to = open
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
	if open == _to:
		return
	open = move_toward(open, _to, _step)
	queue_redraw()
	_back.queue_redraw()

func _draw_back() -> void:
	if open <= 0.01 or glass:
		return
	_back.draw_rect(Rect2(-HALF, 1.0 - TALL, HALF * 2.0, TALL), Color(0.13, 0.09, 0.11))
	var glow := light
	for i in 4:                          # brighter towards the floor
		glow.a = 0.16 + 0.1 * i
		_back.draw_rect(Rect2(-HALF * open, 1.0 - TALL + TALL * 0.25 * i, HALF * 2.0 * open, TALL * 0.25), glow)
	glow.a = 0.2 * open
	_back.draw_colored_polygon(PackedVector2Array([Vector2(-HALF * open, 1), Vector2(HALF * open, 1), Vector2(HALF + 14, 32), Vector2(-HALF - 14, 32)]), glow)

func _draw() -> void:
	var w := HALF * (1.0 - open)
	if w < 0.6:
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
