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
const UP := Vector2(0, 26.63)  # the needle was photographed one metre above its foot
const COUNTER := Vector2(465, 156)          # the window with the number

var vis: RoomVisuals = null
var level := 1.0               # where the lift is; between two floors it is a fraction
var home: Node2D = null        # the leaves to the Atrium: they open on the ground floor and nowhere else
var _lit := -1                 # the 31 over the other door: 1 = it burns, 0 = dark
var _shaft := false
var _from := 1.0
var _to := 1.0
var _t := 0
var _of := 0

func _ready() -> void:
	_shaft = vis != null and vis.layers.any(func(L): return L.name == "shaft")
	_fall()
	_signs()

func _fall() -> void:
	if _shaft and is_instance_valid(vis):
		vis.set_rise(["shaft"], (level - 1.0) * FLOOR_U)

## What the picture says about the place of the lift: the lit 31 burns only while it stands there, and between two floors nobody
## looks into the Atrium.
func _signs() -> void:
	if is_instance_valid(home) and level > 1.2 and home._to > 0.0:
		home.slide(0.0)
	var on := int(level > TOP_FLOOR - 0.2)
	if on == _lit or not is_instance_valid(vis) or vis.life == null:
		return
	for P in vis.life.patches:
		if P.name == "thirtyone":            # it stutters when it comes on, as such tubes do
			P.merge({"pattern": "buzz", "off": false, "timer": 12.0, "burst": 0.7} if on else {"pattern": "slow", "off": true, "timer": INF}, true)
			if _lit < 0:
				P.merge({"a": 1.0 - on, "burst": 0.0}, true)
	_lit = on

func go(to: float, ticks: int) -> void:
	_from = level
	_to = to
	_t = 0
	_of = maxi(ticks, 1)

func _physics_process(_dt: float) -> void:
	_signs()
	if _t >= _of:
		return
	_t += 1
	level = lerpf(_from, _to, smoothstep(0.0, 1.0, float(_t) / _of))
	_fall()
	queue_redraw()

## One wheel of the counter: between two floors one digit goes up and the next one comes after it.
func _wheel(pic: Dictionary, x: float, at: float) -> void:
	var d := floori(at)
	var k := smoothstep(0.35, 1.0, at - d)
	var w: float = pic.w / pic.den
	var y := COUNTER.y - 4.2
	for i in 2:
		var part := 1.0 - k if i == 0 else k
		if part > 0.01:
			draw_texture_rect_region(pic.tex, Rect2(x - w * 0.5, y if i == 0 else y + 8.4 * (1.0 - k), w, 8.4 * part), Rect2((d + i) % 10 * pic.w, pic.h * k if i == 0 else 0.0, pic.w, pic.h * part))

func _draw_dial(a: float) -> void:
	var digits := SpriteLib.thing("dial_digit")
	if not digits.is_empty():
		_wheel(digits, COUNTER.x - 3.0, floorf(level / 10.0) + maxf(0.0, fposmod(level, 10.0) - 9.0))
		_wheel(digits, COUNTER.x + 3.0, fposmod(level, 10.0))
	draw_set_transform(DIAL + Vector2(0.7, 1.3), a)
	SpriteLib.draw_thing(self, "dial_needle", 0, UP, Color(0, 0, 0, 0.45))
	draw_set_transform(DIAL, a)
	SpriteLib.draw_thing(self, "dial_needle", 0, UP)
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	var a := lerpf(PI, TAU, clampf((level - 1.0) / (TOP_FLOOR - 1.0), 0.0, 1.0))
	if SpriteLib.has_thing("dial_needle"):
		_draw_dial(a)
	else:
		_draw_plain(a)
	if _t >= _of:
		return
	_draw_lights()

func _draw_plain(a: float) -> void:
	draw_arc(DIAL, 21.0, PI, TAU, 24, Color(0.86, 0.68, 0.36), 1.6, true)
	draw_line(DIAL, DIAL + Vector2(cos(a), sin(a)) * 18.0, Color(1.0, 0.93, 0.78), 1.6, true)
	draw_string(ThemeDB.fallback_font, DIAL + Vector2(-12, 10), str(roundi(level)), HORIZONTAL_ALIGNMENT_CENTER, 24.0, 9, Color(1.0, 0.86, 0.55))

func _draw_lights() -> void:
	var fall := fposmod(level * 1.5, 1.0)
	var c := Color(1.0, 0.90, 0.68, 0.34)
	for x in ([] if _shaft else WINDOWS):
		var y := lerpf(TOP - 22.0, FOOT, fall)
		var y0 := maxf(y, TOP)
		draw_rect(Rect2(x - HALF, y0, HALF * 2.0, maxf(minf(y + 22.0, FOOT) - y0, 0.0)), c)
	c.a = 0.08 * sin(fall * PI)
	var lx := LID.x + lerpf(-34.0, 34.0, fall)
	for i in 4:                  # soft at both ends
		var w := 8.0 - i * 1.7
		draw_colored_polygon(PackedVector2Array([Vector2(lx - w - 1, LID.y - 5), Vector2(lx + w - 3, LID.y - 5), Vector2(lx + w + 1, LID.y + 5), Vector2(lx - w + 3, LID.y + 5)]), c)
