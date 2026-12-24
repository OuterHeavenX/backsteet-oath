class_name LampStrings
extends Node2D
## The string of lights over a street (docs/AFTER_HOURS.md, Strings of lights): one bay for every 160 units, and as many of them burn
## as the district has lamps lit. Everything is one picture (assets/lamps/str_<place>.png: dark above, burning below) and one draw
## call; the light on the ground is a second one. It hangs behind the people and before the houses.
##
##   LampStrings.hang(room)       once per room, from the moment Eli has found the list; null where nothing hangs
##   s.wave()                     a wave of light runs through, west to east, and what has been lit since burns at its end
##   s.share(0.5, 1.0)            half of the street burns whatever the lamps say (a blackout); share(-1) = the lamps decide

const BAY := 160.0
const PIC := Vector2(480, 132)
const FAR := -14                    # z: between the lights of the picture and the props

var room: Node
var place := ""
var bays := 0
var x0 := 0.0
var y := 30.0
var tint := Color.WHITE             # of the light on the ground
var ground := 0.25                  # how strong it is
var _tex: Texture2D
var _glow: Node2D
var _fixed := -1.0
var _lit := 0.0                     # bays that burn, as shown
var _wave := -1.0                   # x of the wave
var _skip: Array = []

static func rules() -> Dictionary:
	return Content.after.get("lamps", {}).get("strings", {})

## The place on the lamp map this room's street belongs to, "" = no string hangs here.
static func place_of(room_id: String) -> String:
	var rd: Dictionary = Content.room(room_id)
	if rd.get("kind", "") == "interior" or rd.has("after") or room_id in rules().get("none", []):
		return ""
	var d := str(rd.get("district", ""))
	return d if Content.after.get("lamps", {}).get("places", {}).has(d) else ""

static func hang(r: Node) -> LampStrings:
	var where := place_of(r.room_id)
	if where == "":
		return null
	for c in r.get_children():
		if c is LampStrings:          # a call hangs them before the night falls, the room asks once more when he has come in
			return c
	var s := LampStrings.new()
	s.room = r
	s.place = where
	r.add_child(s)
	return s

func _ready() -> void:
	z_index = FAR
	_tex = SpriteLib.tex("res://assets/lamps/str_%s.png" % place)
	var ex: Dictionary = rules().get("rooms", {}).get(room.room_id, {})
	y = float(ex.get("y", rules().get("y", 30.0)))
	# where the screen cuts off the sky (a phone, a small tablet) they hang so much lower that they can be seen
	y = maxf(y, 5.0 - minf(0.0, room.world.playfield_top()))
	_skip = ex.get("skip", [])
	bays = int(room.width / BAY)
	x0 = (room.width - bays * BAY) * 0.5
	var col: Array = After.lamps.own().places[place].color
	tint = Color(str(col[0]))
	ground = float(After.lamps.own().places[place].get("ground", 0.25))
	_glow = Node2D.new()
	_glow.z_index = -1
	_glow.z_as_relative = true
	_glow.material = RoomVisuals.veil_material()
	_glow.draw.connect(_draw_glow)
	add_child(_glow)
	_lit = want()
	_light_the_ground()

## As many bays burn as this share of the district's lamps, one at least as soon as one lamp does. The Underline counts the lamps of
## Line 4 as well, the boardwalk those of the Big Top; the pier's own twelve have their bulbs in the picture already.
func want() -> float:
	if _fixed >= 0.0:
		return ceilf(bays * _fixed)
	var n := 0
	var all := 0
	for l in After.lamps.list():
		if l.get("kind", "") == "pier" or not (l.place == place or l.place in rules().get("with", {}).get(place, [])):
			continue
		all += 1
		if After.lamps.burns(l.id):
			n += 1
	return ceilf(bays * n / float(all)) if all > 0 else 0.0

func wave() -> void:
	_wave = 0.0
	set_process(true)

func share(k: float, secs: float = 0.0) -> void:
	_fixed = k
	if secs > 0.0:
		wave()
	else:
		_lit = want()
		_light_the_ground()
		queue_redraw()

func strength(k: float) -> void:
	ground = k
	_light_the_ground()
	_glow.queue_redraw()

func _process(delta: float) -> void:
	if _wave < 0.0:
		set_process(false)
		return
	var was := int((_wave - x0) / BAY)
	_wave += delta * 960.0
	var now := int((_wave - x0) / BAY)
	if now != was and now >= 0 and now < bays:
		if now + 1 > int(_lit) and now + 1 <= int(want()):      # here one more begins to burn
			_lit = now + 1.0
			Audio.sfx("lamp_on", -9.0)
	if _wave > room.width + 220.0:
		_wave = -1.0
		_lit = want()
		_light_the_ground()
	queue_redraw()
	_glow.queue_redraw()

func bay_x(i: int) -> float:
	return x0 + BAY * i

func _draw() -> void:
	if _tex == null:
		return
	for i in bays:
		if i in _skip:
			continue
		var r := Rect2(bay_x(i), y, BAY, PIC.y / 3.0)
		var k := _burns(i)
		draw_texture_rect_region(_tex, r, Rect2(0, 0, PIC.x, PIC.y))
		if k > 0.0:
			draw_texture_rect_region(_tex, r, Rect2(0, PIC.y, PIC.x, PIC.y), Color(1, 1, 1, minf(1.0, k)))

## 0 = dark, 1 = burns; the wave makes a bay flare up for a moment.
func _burns(i: int) -> float:
	var k := 1.0 if i < int(_lit) else 0.0
	if _wave >= 0.0:
		var d := absf(_wave - (bay_x(i) + BAY * 0.5)) / 180.0
		k = maxf(k * 0.72, 1.0 - d)
	return k

func _draw_glow() -> void:
	var g := SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
	if g == null or ground <= 0.0:
		return
	for i in bays:
		var k := _burns(i) * ground
		if k <= 0.0 or i in _skip:
			continue
		var c := Color(tint.r * k, tint.g * k, tint.b * k, k)
		_glow.draw_texture_rect(g, Rect2(bay_x(i) + BAY * 0.5 - 84.0, 222.0 - 24.0, 168.0, 62.0), false, c)
		_glow.draw_texture_rect(g, Rect2(bay_x(i) + BAY * 0.5 - 70.0, y - 12.0, 140.0, 70.0), false, Color(c.r * 0.5, c.g * 0.5, c.b * 0.5, k * 0.5))

## Whoever walks through the light is lit by it (RoomVisuals.light_at).
func _light_the_ground() -> void:
	if room.vis == null:
		return
	room.vis.pools = []
	for i in int(_lit):
		if i < bays and not i in _skip:
			room.vis.pools.append([bay_x(i) + BAY * 0.5, 262.0, 84.0, tint, ground])
