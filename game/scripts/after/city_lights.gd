class_name CityLights
extends Node2D
## The city from Tess's roof: one light for every lamp of the list that burns, where its district lies (docs/after_hours/6_art.md,
## section 7). The roof looks toward the sea, so the lamp map stands here the other way round. What has been lit since he was up here
## last comes on one after the other while he looks.
##
##   CityLights.hang(room)        once per visit of the roof, from the moment Eli has found the list
##   CityLights.on(room)          the lights of this roof, or null
##   lights.hold(id, x0, x1)      this lamp stays dark until light_up(), at a place between x0 and x1 where two people in chairs see it

const ROOM := "oq_roof"
const FAR := -14                    # between the painted city and whatever stands on the roof
const HEIGHT := {"uptown": [100, 140], "neon_mile": [133, 144], "ironworks": [136, 147], "canal_market": [138, 150], "floodgate": [138, 146],
	"underline": [152, 160], "old_quarter": [164, 180], "boardwalk": [135, 146], "big_top": [146, 157], "line_4": [134, 142]}
const WIDE := {"boardwalk": [546, 632], "big_top": [566, 634]}      # so many lamps in so small a place: they spread out along the shore
const EACH := 9                     # ticks between two that come on
const NEVER := 1 << 40

static var _known: Dictionary = {}  # burned when he left the roof last (this sitting: a loaded game shows them all at once)

var _dots: Array = []               # {at, col, on: tick it comes on, ph: its own beat, sea: it lies under water}
var _t := 0
var _new := 0                       # so many come on now, from tick _from
var _from := 0
var _flicker := 0
var _tex: Texture2D

static func on(r: Node) -> CityLights:
	for c in r.get_children():
		if c is CityLights:
			return c
	return null

static func hang(r: Node) -> CityLights:
	if r.room_id != ROOM:
		return null
	if on(r) != null:
		return on(r)
	var c := CityLights.new()
	r.add_child(c)
	return c

func _ready() -> void:
	z_index = FAR
	material = RoomVisuals.veil_material()
	_tex = SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
	_look(not _known.is_empty())

## A light for every lamp that burns and has none yet; `slowly` = one after the other.
func _look(slowly: bool) -> void:
	_new = 0
	_from = _t + (40 if _t == 0 else 0)
	for place in HEIGHT:
		var list: Array = After.lamps.in_place(place)
		if list.is_empty():
			continue
		var ys: Array = list.map(func(l): return float(l.at[1]))
		var lo: float = ys.min()
		var hi: float = ys.max()
		var xs: Array = list.map(func(l): return float(l.at[0]))
		var cols: Array = After.lamps.own().places[place].color
		for i in list.size():
			var l: Dictionary = list[i]
			if not After.lamps.burns(l.id) or _dots.any(func(d): return d.id == l.id):
				continue
			var y := lerpf(HEIGHT[place][0], HEIGHT[place][1], 0.5 if hi == lo else (float(l.at[1]) - lo) / (hi - lo))
			var x := 640.0 - 0.62 * float(l.at[0])
			if WIDE.has(place):
				x = remap(float(l.at[0]), xs.min(), xs.max(), WIDE[place][1], WIDE[place][0])
			var on := 0
			if slowly and not _known.has(l.id):
				_new += 1
				on = _from + _new * EACH
			_dots.append({"id": l.id, "at": Vector2(x, y), "col": Color(str(cols[i % cols.size()])), "on": on, "ph": float(hash(l.id) % 628) / 100.0,
				"sea": place == "line_4", "halo": 0.17 if WIDE.has(place) else 0.34})
			_known[l.id] = true

func hold(id: String, x0: float, x1: float) -> void:
	for d in _dots:
		if d.id == id:
			d.at = Vector2(clampf(d.at.x, x0, x1), 146.0)
			d.on = NEVER
			d.starts = true
	queue_redraw()

## It buzzes and flickers first, like every street lamp that has been off for nine years.
func light_up() -> void:
	for d in _dots:
		if d.on == NEVER:
			d.on = _t
	_flicker = _t + 60

func _physics_process(_d: float) -> void:
	_t += 1
	if _t % 30 == 0 and After.lamps.count() != _dots.size():        # one came on while he stands here
		_look(true)
	var coming := _t < _flicker or _new > 0 and _t <= _from + _new * EACH + 24
	if coming or _t % 6 == 0:
		queue_redraw()
	if _new > 0 and _new <= 24 and _t > _from and (_t - _from) % EACH == 0 and _t <= _from + _new * EACH:
		Audio.sfx("lamp_on", -22.0, 0.2)

func _draw() -> void:
	if _tex == null:
		return
	for d in _dots:
		if _t < d.on:
			continue
		var k := 1.0 + 0.7 * maxf(0.0, 1.0 - (_t - d.on) / 24.0) if d.on > 0 else 1.0        # it flares up once
		if d.has("starts"):
			var s: int = _t - d.on
			k = 1.6 * (smoothstep(0.0, 54.0, s) if Settings.steady() else 0.85 if s < 7 else 0.05 if s < 24 else 0.9 if s < 31 else 0.1 if s < 54 else 1.0)
		k *= 0.93 + 0.07 * sin(_t * 0.045 + d.ph)
		var c: Color = d.col
		if d.sea:                                                  # a light in deep water: wide, and without a point
			_glow(d.at, 13.0, c, 0.30 * k)
			_glow(d.at, 5.0, c, 0.42 * k)
		else:
			_glow(d.at, 8.0, c, float(d.halo) * k)
			_glow(d.at, 2.6, c.lerp(Color.WHITE, 0.4), 1.25 * k)

func _glow(at: Vector2, r: float, c: Color, k: float) -> void:
	draw_texture_rect(_tex, Rect2(at - Vector2(r, r), Vector2(r, r) * 2.0), false, Color(c.r * k, c.g * k, c.b * k, minf(1.0, 0.5 * k)))
