extends Node2D
## What moves while the lift does: the needle of the brass dial, the lights of the floors that fall past the three windows and
## slide over the lid of the piano. The picture of the room has the dial's plate, holes for windows and behind them the shaft
## with its thirty-one floors (layers named "shaft", tools/scenery/rooms/up_lift.py); without them lights fall past instead.

const DIAL := Vector2(465, 150)
const WINDOWS := [686.0, 740.0, 794.0]
const HALF := 20.0
const TOP := 118.0
const FOOT := 194.0
const LID := Vector2(240, 206)
const TOP_FLOOR := 31.0
const FLOOR_U := 64.0          # one floor of the painted shaft

var vis: RoomVisuals = null
var level := 1.0               # where the lift is; between two floors it is a fraction
var _shaft := false
var _from := 1.0
var _to := 1.0
var _t := 0
var _of := 0

func _ready() -> void:
	_shaft = vis != null and vis.layers.any(func(L): return L.name == "shaft")
	_fall()

func _fall() -> void:
	if _shaft and is_instance_valid(vis):
		vis.set_rise(["shaft"], (level - 1.0) * FLOOR_U)

func go(to: float, ticks: int) -> void:
	_from = level
	_to = to
	_t = 0
	_of = maxi(ticks, 1)

func _physics_process(_dt: float) -> void:
	if _t >= _of:
		return
	_t += 1
	level = lerpf(_from, _to, smoothstep(0.0, 1.0, float(_t) / _of))
	_fall()
	queue_redraw()

func _draw() -> void:
	var a := lerpf(PI, TAU, clampf((level - 1.0) / (TOP_FLOOR - 1.0), 0.0, 1.0))
	draw_arc(DIAL, 21.0, PI, TAU, 24, Color(0.86, 0.68, 0.36), 1.6, true)
	draw_line(DIAL, DIAL + Vector2(cos(a), sin(a)) * 18.0, Color(1.0, 0.93, 0.78), 1.6, true)
	draw_string(ThemeDB.fallback_font, DIAL + Vector2(-12, 10), str(roundi(level)), HORIZONTAL_ALIGNMENT_CENTER, 24.0, 9, Color(1.0, 0.86, 0.55))
	if _t >= _of:
		return
	var fall := fposmod(level * 1.5, 1.0)
	var c := Color(1.0, 0.90, 0.68, 0.34)
	for x in ([] if _shaft else WINDOWS):
		var y := lerpf(TOP - 22.0, FOOT, fall)
		var y0 := maxf(y, TOP)
		draw_rect(Rect2(x - HALF, y0, HALF * 2.0, maxf(minf(y + 22.0, FOOT) - y0, 0.0)), c)
	c.a = 0.22 * sin(fall * PI)
	var lx := LID.x + lerpf(-34.0, 34.0, fall)
	draw_colored_polygon(PackedVector2Array([Vector2(lx - 7, LID.y - 5), Vector2(lx + 5, LID.y - 5), Vector2(lx + 9, LID.y + 5), Vector2(lx - 3, LID.y + 5)]), c)
