class_name TitleStreet
extends Control
## Kettle Street at the last light, seen from the middle of the road: the picture behind the title and the ending cards.
## Two versions, painted by tools/scenery/title.py: "shut", the fence across the end of the street with a dead wheel
## behind it, and "sea", once the pier burns again. The canvas is 900 x 480, centred, and hangs on the lower edge.

const DIR := "res://assets/title/"
const CARS := 16

var open := false              # the version with the sea
var with_hero := true
var still := false             # no flicker (setting: fewer flashes)
var t := 0.0

var meta := {}
var canvas: Node2D
var far: Array = []            # [node, parallax]
var near: Node2D
var rays: Sprite2D
var rim: Sprite2D
var cars: Array = []
var hero: Sprite2D
var neon_off: Sprite2D
var glows: Array = []          # {node, kind, a}
var gulls: Array = []
var _dark := 0                 # ticks the neon stays out
var _next := 260
var _rng := RandomNumberGenerator.new()

static func exists() -> bool:
	return ResourceLoader.exists(DIR + "shut_street.webp") and ResourceLoader.exists(DIR + "sea_street.webp")

static func make(open_: bool, hero_ := true) -> TitleStreet:
	var s := TitleStreet.new()
	s.open = open_
	s.with_hero = hero_
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return s

func _ready() -> void:
	clip_contents = true
	var f := FileAccess.open(DIR + "title.json", FileAccess.READ)
	meta = JSON.parse_string(f.get_as_text()) if f else {}
	_rng.randomize()
	canvas = Node2D.new()
	add_child(canvas)
	near = Node2D.new()
	_layer(_pic("sky", 2.0), 0.25)
	_sun_behind()
	_wheel()
	_birds()
	canvas.add_child(near)
	near.add_child(_pic("street", 3.0))
	_neon()
	_lights()
	_steam()
	if with_hero:
		_hero()
	_motes()
	_process(0.0)

func _kind() -> String:
	return "sea" if open else "shut"

func _num(key: String, i: int) -> float:
	return float(meta.get(key, [0, 0, 0])[i])

func _pic(name_: String, den: float, shared := false) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(DIR + (name_ if shared else _kind() + "_" + name_) + ".webp")
	s.centered = false
	s.scale = Vector2.ONE / den
	return s

func _layer(n: Node2D, k: float) -> void:
	canvas.add_child(n)
	far.append([n, n.position, k])

static func _soft(c: Color, r: float) -> Sprite2D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.18, 0.5, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.14), Color(1, 1, 1, 0)])
	var gt := GradientTexture2D.new()
	gt.width = 96
	gt.height = 96
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	var s := Sprite2D.new()
	s.texture = gt
	s.scale = Vector2.ONE * (r / 48.0)
	s.modulate = c
	s.material = _add()
	return s

static func _add() -> CanvasItemMaterial:
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return m

func _sun_behind() -> void:
	rays = _pic("rays", 1.0, true)
	rays.centered = true
	rays.scale = Vector2.ONE * 1.25
	rays.position = Vector2(_num("sun", 0), _num("sun", 1))
	rays.material = _add()
	rays.modulate = Color(1.0, 0.78, 0.48, 0.34)
	_layer(rays, 0.25)

func _wheel() -> void:
	var w := Node2D.new()
	w.position = Vector2(_num("wheel", 0), _num("wheel", 1))
	var legs := _pic("legs", 3.0)
	legs.position = Vector2(-legs.texture.get_width() / 6.0, -5.0)
	w.add_child(legs)
	rim = _pic("rim", 3.0)
	rim.centered = true
	w.add_child(rim)
	var tex: Texture2D = load(DIR + _kind() + "_cars.webp")
	for i in CARS:
		var c := Sprite2D.new()
		c.texture = tex
		c.hframes = 4
		c.frame = i % 4
		c.centered = false
		c.offset = Vector2(-tex.get_width() / 8.0, -3.0)
		c.scale = Vector2.ONE / 3.0
		w.add_child(c)
		cars.append(c)
	_layer(w, 0.32)

func _birds() -> void:
	var b := Node2D.new()
	for i in 4:
		gulls.append({"x": _rng.randf_range(180, 760), "y": _rng.randf_range(150, 262), "v": _rng.randf_range(5, 11) * (1 if i % 2 else -1), "s": _rng.randf_range(2.6, 5.2), "p": _rng.randf() * 6.0})
	b.draw.connect(func():
		for g in gulls:
			var beat := sin(t * 4.2 + g.p) * clampf(sin(t * 0.7 + g.p) * 2.0, 0.0, 1.0)      # a few strokes, then a glide
			var y: float = g.y + sin(t * 0.5 + g.p) * 4.0
			var up: float = g.s * (0.32 + 0.45 * beat)
			b.draw_polyline(PackedVector2Array([Vector2(g.x - g.s, y - up), Vector2(g.x - g.s * 0.45, y - up * 0.95), Vector2(g.x, y), Vector2(g.x + g.s * 0.45, y - up * 0.95), Vector2(g.x + g.s, y - up)]),
				Color(0.24, 0.13, 0.30, 0.85), 0.9, true))
	b.set_meta("birds", true)
	_layer(b, 0.4)

func _neon() -> void:
	var m: Dictionary = meta.get(_kind(), {})
	if not m.has("neon") or not ResourceLoader.exists(DIR + _kind() + "_neon_off.webp"):
		return
	neon_off = _pic("neon_off", 3.0)
	neon_off.position = Vector2(float(m.neon[0]), float(m.neon[2]))
	neon_off.visible = false
	near.add_child(neon_off)

func _lights() -> void:
	for l in meta.get("lights", []) + meta.get(_kind(), {}).get("lights", []):
		var s := _soft(Color(str(l[3])), float(l[2]))
		s.position = Vector2(float(l[0]), float(l[1]))
		near.add_child(s)
		glows.append({"node": s, "kind": str(l[4]), "a": 0.16 if str(l[4]) == "buzz" else 0.42, "p": _rng.randf() * 6.0})      # buzz: a small sign that wants to be read
	var sun := _soft(Color(1.0, 0.72, 0.38), 230.0)
	sun.position = Vector2(_num("sun", 0), _num("sun", 1))
	near.add_child(sun)
	glows.append({"node": sun, "kind": "sun", "a": 0.36, "p": 0.0})

func _steam() -> void:
	var p := CPUParticles2D.new()
	p.position = Vector2(_num("steam", 0), _num("steam", 1))
	p.amount = 14
	p.lifetime = 5.0
	p.preprocess = 5.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(7, 1)
	p.direction = Vector2(-0.35, -1)
	p.spread = 9.0
	p.gravity = Vector2(-1.6, -1.0)
	p.initial_velocity_min = 7.0
	p.initial_velocity_max = 13.0
	p.texture = (_soft(Color.WHITE, 48.0)).texture
	p.scale_amount_min = 0.14
	p.scale_amount_max = 0.24
	var c := Curve.new()
	c.add_point(Vector2(0, 0.35))
	c.add_point(Vector2(1, 1.0))
	p.scale_amount_curve = c
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.18, 1.0])
	g.colors = PackedColorArray([Color(1.0, 0.80, 0.56, 0.0), Color(1.0, 0.80, 0.56, 0.34), Color(1.0, 0.86, 0.72, 0.0)])
	p.color_ramp = g
	near.add_child(p)

func _hero() -> void:
	var m: Dictionary = meta.get(_kind(), {})
	hero = _pic("hero", 3.0)
	hero.hframes = int(meta.get("cols", 4))
	hero.vframes = int(ceil(float(meta.get("frames", 8)) / hero.hframes))
	hero.position = Vector2(float(m.hero[0]), float(m.hero[1]))
	near.add_child(hero)

func _motes() -> void:
	var p := CPUParticles2D.new()
	p.position = Vector2(460, 330)
	p.amount = 34
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(330, 120)
	p.direction = Vector2(1, -0.3)
	p.spread = 50.0
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 1.5
	p.initial_velocity_max = 6.0
	p.texture = (_soft(Color.WHITE, 48.0)).texture
	p.scale_amount_min = 0.012
	p.scale_amount_max = 0.034
	p.material = _add()
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.3, 0.7, 1.0])
	g.colors = PackedColorArray([Color(1, 0.8, 0.5, 0), Color(1, 0.8, 0.5, 0.75), Color(1, 0.8, 0.5, 0.6), Color(1, 0.8, 0.5, 0)])
	p.color_ramp = g
	near.add_child(p)

func _process(delta: float) -> void:
	t += delta
	var vs := size if size.x > 1.0 else get_viewport_rect().size
	var W := float(meta.get("size", [900, 480])[0])
	var H := float(meta.get("size", [900, 480])[1])
	var fit := maxf(1.0, maxf((vs.x + 12.0) / W, vs.y / H))
	canvas.scale = Vector2.ONE * fit
	canvas.position = Vector2(vs.x * 0.5 - W * 0.5 * fit, vs.y - H * fit)
	# one long breath of the camera: the near things move more than the far ones
	var sway := sin(t * 0.13) * 5.0
	near.position.x = sway
	for f in far:
		f[0].position = f[1] + Vector2(sway * f[2], 0.0)
	if rays:
		rays.rotation = t * 0.012
		rays.modulate.a = 0.34 + 0.05 * sin(t * 0.6)
	var a := t * 0.07 if open else sin(t * 0.35) * 0.012       # alive, or only creaking in the wind
	rim.rotation = a
	var r := _num("wheel", 2)
	for i in cars.size():
		var q := a + TAU * i / float(cars.size())
		cars[i].position = Vector2(cos(q), sin(q)) * r
		cars[i].rotation = sin(t * 0.9 + i * 1.7) * (0.06 if open else 0.10)
	for g in gulls:
		g.x += g.v * delta
		if g.x > 840.0 or g.x < 60.0:
			g.v = -g.v
	for f in far:
		if f[0].has_meta("birds"):
			f[0].queue_redraw()
	if hero:
		hero.frame = int(t * 6.5) % int(meta.get("frames", 8))
	_flicker()

func _flicker() -> void:
	if not still and Engine.get_process_frames() % 2 == 0:
		_next -= 1
		if _dark > 0:
			_dark -= 1
		elif _next <= 0:
			_dark = _rng.randi_range(2, 7)
			_next = _rng.randi_range(4, 10) if _rng.randf() < 0.6 else _rng.randi_range(120, 420)
	if neon_off:
		neon_off.visible = _dark > 0
	for g in glows:
		var k := 1.0
		match g.kind:
			"rooms":
				k = 0.0 if _dark > 0 else 0.94 + 0.06 * sin(t * 31.0)
			"buzz":
				k = 0.93 + 0.07 * sin(t * 23.0 + g.p)
			_:
				k = 0.93 + 0.07 * sin(t * 0.9 + g.p)
		g.node.modulate.a = g.a * k
