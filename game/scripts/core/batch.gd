class_name Batch
extends RefCounted
## Many small round things as one polygon. draw_circle with a soft edge is two polygons, and the browser gets every one of them singly,
## with buffers of its own, each time the node is drawn anew: a row of twelve lamps is seventy-five.
## This looks the same (the soft edge is the engine's own, measured) and is sent once.
##   var b := Batch.new()
##   b.circle(at, 4.4, color)      as draw_circle(at, 4.4, color, true, -1.0, true); not for a radius under 1
##   b.rect(r, color)              as draw_rect(r, color)
##   b.draw(self)                  in the order in which they came

const SOFT := 1.25               # how wide the engine makes a soft edge, a quarter of it inside the shape
const ROUND := 64

static var _ring: PackedVector2Array        # a circle of ROUND points
static var _moved: Dictionary = {}          # first corner -> the triangles of a circle

var _at := PackedVector2Array()
var _colors := PackedColorArray()
var _tris := PackedInt32Array()

func circle(at: Vector2, r: float, c: Color) -> void:
	if _ring.is_empty():
		for i in ROUND:
			_ring.append(Vector2.from_angle(TAU * i / ROUND))
	_tris.append_array(_triangles(_at.size()))
	_at.append_array(Transform2D(0.0, Vector2.ONE * (r - SOFT * 0.25), 0.0, at) * _ring)
	_at.append_array(Transform2D(0.0, Vector2.ONE * (r + SOFT * 0.75), 0.0, at) * _ring)
	_fill(ROUND, c)
	_fill(ROUND, Color(c, 0.0))

func rect(r: Rect2, c: Color) -> void:
	var n := _at.size()
	_tris.append_array([n, n + 1, n + 2, n, n + 2, n + 3])
	_at.append_array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	_fill(4, c)

func draw(on: CanvasItem) -> void:
	if not _at.is_empty():
		RenderingServer.canvas_item_add_triangle_array(on.get_canvas_item(), _tris, _at, _colors)

func _fill(n: int, c: Color) -> void:
	var some := PackedColorArray()
	some.resize(n)
	some.fill(c)
	_colors.append_array(some)

static func _triangles(from: int) -> PackedInt32Array:
	if _moved.has(from):
		return _moved[from]
	var t := PackedInt32Array()
	for i in range(1, ROUND - 1):
		t.append_array([from, from + i, from + i + 1])
	for i in ROUND:
		var j := (i + 1) % ROUND
		t.append_array([from + i, from + ROUND + i, from + ROUND + j, from + i, from + ROUND + j, from + j])
	if _moved.size() < 400:
		_moved[from] = t
	return t
