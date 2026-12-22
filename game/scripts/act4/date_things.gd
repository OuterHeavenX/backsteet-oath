extends RefCounted
## Things the date needs and no room picture and no sheet has: the strip from the photo booth, its curtain and the shoes below it,
## the light on the dance floor, the rows of bulbs, the brass plate of the organ roll, two hands over a plush walrus, the wheel
## from the sea, a barge that switches on its lights. Used by date.gd. strip() is for everybody who wants to show the photo.
## Most of them have a picture by now (tools/scenery/things/date.py); what is drawn here with lines and boxes is what is left when one is missing.

static var _glow: Texture2D
static func glow() -> Texture2D:
	if _glow == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.45), Color(1, 1, 1, 0)])
		var t := GradientTexture2D.new()
		t.gradient = g
		t.fill = GradientTexture2D.FILL_RADIAL
		t.fill_from = Vector2(0.5, 0.5)
		t.fill_to = Vector2(1.0, 0.5)
		t.width = 64
		t.height = 64
		_glow = t
	return _glow

static func shine() -> CanvasItemMaterial:
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return m

## The plush walrus, standing on its node; `h` units high.
static func walrus(h: float = 18.0) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = SpriteLib.icon("walrus_plush")
	if s.texture:
		s.offset = Vector2(0, -s.texture.get_height() * 0.5)
		s.scale = Vector2.ONE * h / float(s.texture.get_height())
	return s

## Whoever stands in the light of the floor is not as dark as the hall. `k` = how much of it falls on them.
static func lit(room: Node, who: Array, k: float = 1.0) -> void:
	var up: float = maxf(0.95 / maxf(room.vis.darkness, 0.35), 1.0) if room.get("vis") else 1.0
	for a in who:
		if a != null and is_instance_valid(a):
			a.modulate = Color.WHITE.lerp(Color(up, up * 0.97, up * 0.9), k) if up > 1.0 else Color.WHITE

# ---------------------------------------------------------------- the photo booth
## The curtain and what can be seen below it: his shoes and hers, cut from the bottom of the drawings they are wearing.
class Curtain extends Node2D:
	const W := 15.0           # half the opening
	const TOP := -51.0
	const HEM := -11.0
	const LEFT := -17.5       # the painted booth: its opening is the left half, the other half is the machine
	const WIDE := 17.0
	var shut := 0.0           # 0 open .. 1 closed
	var want := 1.0
	var push := [0.0, 0.0]    # an elbow on the left, on the right
	var flash := 0.0
	var feet: Array = []      # [Sprite2D, Sprite2D]
	var lift := [0.0, 0.0]    # his feet, hers: how high they are
	var _light: Sprite2D
	var _through: Sprite2D    # what of the flash comes through the cloth
	var _gap: Control         # below the hem: nothing of a shoe is to be seen above it or beside the opening
	var _painted := false

	func setup(him: Actor, her: Actor) -> void:
		_painted = SpriteLib.has_thing("booth_curtain")
		var under: Node = self
		if _painted:
			_gap = Control.new()
			_gap.position = Vector2(LEFT, HEM - 0.4)
			_gap.size = Vector2(WIDE, 0.4 - HEM)
			_gap.clip_contents = true
			_gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
			add_child(_gap)
			under = _gap
		for a in [him, her]:
			var s := Sprite2D.new()
			var rects: Array = a.sheet.get("rects", [])
			if not rects.is_empty():
				var f: int = clampi(int(SpriteLib.anim_def(a.sheet, "stand" if a.has_pose("stand") else "idle").frames[0]), 0, rects.size() - 1)
				var r: Rect2 = rects[f]
				var sc := float(a.sheet.get("scale", 1.0))
				var cut := minf(9.0 / sc, r.size.y)
				s.texture = a.sheet.texture
				s.region_enabled = true
				s.region_rect = Rect2(r.position.x, r.end.y - cut, r.size.x, cut)
				s.centered = false
				s.offset = Vector2(a.sheet.offs[f].x, -cut)
				s.scale = Vector2(sc, sc)
			s.visible = false
			under.add_child(s)
			feet.append(s)
		_light = Sprite2D.new()
		_light.texture = load("res://scripts/act4/date_things.gd").glow()
		_light.material = load("res://scripts/act4/date_things.gd").shine()
		_light.position = Vector2(0, -8)
		_light.scale = Vector2(1.7, 0.8)
		_light.modulate = Color(1, 1, 1, 0)
		add_child(_light)
		if _painted:
			_light.position.x = LEFT + WIDE * 0.5
			_through = _light.duplicate()
			_through.position = Vector2(LEFT + WIDE * 0.5, -30)
			_through.scale = Vector2(0.62, 1.25)
			add_child(_through)

	## Where the four shoes are: x of his and of hers, and which way they point.
	func stand(his_x: float, his_way: int, her_x: float, her_way: int) -> void:
		for i in 2:
			var s: Sprite2D = feet[i]
			s.visible = true
			s.position.x = [his_x, her_x][i] * (0.42 if _painted else 1.0) + (WIDE * 0.5 if _painted else 0.0)
			s.scale.x = absf(s.scale.x) * [his_way, her_way][i]

	func _process(delta: float) -> void:
		shut = move_toward(shut, want, delta * 3.4)
		flash = move_toward(flash, 0.0, delta * 3.0)
		for i in 2:
			push[i] = move_toward(push[i], 0.0, delta * 1.6)
			if i < feet.size():
				feet[i].position.y = (-3.0 - _gap.position.y if _painted else -1.0) - lift[i]
		if _light:
			_light.modulate.a = flash * maxf(Settings.flash, 0.25)
		if _painted:
			_through.modulate.a = _light.modulate.a * 0.55 * shut
			_gap.visible = want > 0.0 or shut > 0.5     # they are out again
		queue_redraw()

	func _draw() -> void:
		if _painted:
			if shut > 0.02:       # it hangs on the left; what has not been pulled across yet stands there in folds
				var most := maxf(push[0], push[1])
				var f := 0 if most < 0.2 else (1 if push[0] >= push[1] else 3) + (1 if most > 0.6 else 0)
				draw_set_transform(Vector2(LEFT, 0), 0.0, Vector2(lerpf(0.42, 1.0, shut), 1.0))
				SpriteLib.draw_thing(self, "booth_curtain", f, Vector2(-LEFT, 0))
				draw_set_transform(Vector2.ZERO)
			return
		var inside := Color(0.10, 0.07, 0.12).lerp(Color(1, 0.98, 0.92), flash * maxf(Settings.flash, 0.3))
		draw_rect(Rect2(-W, HEM - 1.0, W * 2.0, -HEM + 1.0), inside)
		if shut <= 0.02:
			return
		var right := -W + W * 2.0 * shut
		var edge := PackedVector2Array()
		for i in 9:           # down on the right side, up on the left: an elbow pushes the cloth outwards
			var y := lerpf(TOP, HEM, i / 8.0)
			edge.append(Vector2(right + 5.0 * push[1] * sin(PI * i / 8.0), y))
		for i in 9:
			var y := lerpf(HEM, TOP, i / 8.0)
			edge.append(Vector2(-W - 5.0 * push[0] * sin(PI * i / 8.0), y))
		draw_colored_polygon(edge, Color(0.55, 0.14, 0.20))
		for k in 5:
			var x := lerpf(-W, right, (k + 0.5) / 5.0)
			draw_line(Vector2(x, TOP + 1.0), Vector2(x + 1.0, HEM - 1.0), Color(0.38, 0.08, 0.15), 1.2)
		edge.append(edge[0])
		draw_polyline(edge, Color(0.12, 0.08, 0.14), 1.0)

## The strip as it came out of the slot: four pictures, one below the other. `photo` has a letter for each: p a flex, k a boot,
## j only his shoes, anything else: he looks at her. GameState.stats.a4_photo keeps it.
static func strip(photo: String, thumb: int = -1) -> Control:
	var s := Strip.new()
	s.photo = photo
	s.thumb = thumb
	return s

class Strip extends Control:
	const CELL := Vector2(96, 58)
	const EDGE := 5.0
	var photo := "llll"
	var thumb := -1           # a thumb is held beside this picture
	var _paper: Control
	var _gloss: Control       # dust, a scratch, somebody's finger: on the pictures, not in them
	var _hand: Control

	func _init() -> void:
		custom_minimum_size = Vector2(CELL.x + EDGE * 2.0, (CELL.y + EDGE) * 4.0 + EDGE + 6.0)
		size = custom_minimum_size
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _ready() -> void:
		var sh := Shader.new()
		sh.code = "shader_type canvas_item;\nvoid fragment() {\n\tvec4 c = texture(TEXTURE, UV) * COLOR;\n\tfloat g = dot(c.rgb, vec3(0.32, 0.56, 0.12));\n\tCOLOR = vec4(mix(vec3(0.10, 0.08, 0.10), vec3(1.0, 0.97, 0.90), smoothstep(0.02, 0.95, g)), c.a);\n}\n"
		var m := ShaderMaterial.new()
		var painted := SpriteLib.has_thing("strip_l")
		if painted:               # a print from a machine: grain, corners that the flash did not reach, warm paper
			sh.code = "shader_type canvas_item;\nvarying vec2 at;\nvoid vertex() {\n\tat = VERTEX;\n}\nfloat dice(vec2 p) {\n\treturn fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);\n}\nvoid fragment() {\n\tvec4 c = texture(TEXTURE, UV) * COLOR;\n\tfloat g = dot(c.rgb, vec3(0.32, 0.56, 0.12));\n\tvec2 d = (at - vec2(46.0, 27.0)) / vec2(64.0, 44.0);\n\tg *= 1.12 - 0.34 * dot(d, d);\n\tg += (dice(floor(at * 5.0)) - 0.5) * 0.06;\n\tCOLOR = vec4(mix(vec3(0.085, 0.065, 0.085), vec3(1.0, 0.975, 0.91), mix(clamp(g, 0.0, 1.0), smoothstep(0.0, 0.92, g), 0.45)), c.a);\n}\n"
		m.shader = sh
		_paper = Control.new()
		if not SpriteLib.has_thing("strip_paper"):
			_paper.material = m
		_paper.size = size
		_paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_paper.draw.connect(_draw_paper)
		add_child(_paper)
		for i in 4:
			_picture(i, photo[i] if i < photo.length() else "l", m)
		_gloss = Control.new()
		_gloss.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_gloss.draw.connect(func(): SpriteLib.draw_thing(_gloss, "strip_gloss"))
		add_child(_gloss)
		_hand = Control.new()
		_hand.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_hand.draw.connect(_draw_hand)
		add_child(_hand)

	func point_at(i: int) -> void:
		thumb = i
		if _hand:
			_hand.queue_redraw()
			if is_inside_tree():
				_hand.position = Vector2(30, 14)
				_hand.modulate.a = 0.0
				var tw := create_tween().set_parallel(true)
				tw.tween_property(_hand, "position", Vector2.ZERO, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				tw.tween_property(_hand, "modulate:a", 1.0, 0.12)

	func _cell(i: int) -> Rect2:
		return Rect2(Vector2(EDGE, EDGE + i * (CELL.y + EDGE)), CELL)

	func _draw_paper() -> void:
		if SpriteLib.draw_thing(_paper, "strip_paper"):
			return
		_paper.draw_rect(Rect2(Vector2.ZERO, size), Color(0.97, 0.97, 0.97))
		for i in 4:
			_paper.draw_rect(_cell(i), Color(0.42, 0.42, 0.42))

	func _picture(i: int, kind: String, m: Material) -> void:
		var c := Control.new()
		c.position = _cell(i).position
		c.size = CELL
		c.clip_contents = true
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
		var p := Control.new()
		p.material = m
		p.size = CELL
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.draw.connect(func(): _draw_picture(p, i, kind))
		c.add_child(p)

	## She is on the left and looks at the lens (to the right), and so does he, unless he looks at her. Every place on the strip has its
	## own picture of that; whoever strikes the same pose again is not printed twice.
	func _draw_picture(ci: Control, i: int, kind: String) -> void:
		var pose := kind if kind in ["p", "k", "j"] else "l"
		if SpriteLib.draw_thing(ci, "strip_" + pose, i if pose == "l" else photo.left(i).count(pose), Vector2(CELL.x * 0.5, CELL.y)):
			return
		for k in 7:           # the curtain behind them
			ci.draw_rect(Rect2(k * 14.0, 0, 7.0, CELL.y), Color(0.52, 0.52, 0.52))
		var her_face: int = {"p": 1, "k": 3, "j": 3}.get(kind, [1, 0, 1, 1][i])
		_face(ci, "tess_fair", her_face, Rect2(2.0, 5.0 + (i % 2) * 2.0, 56, 56), false)
		match kind:
			"p":
				_face(ci, "nico", 2, Rect2(36, 6, 56, 56), false)
				# the arm that is meant to impress somebody
				var arm := PackedVector2Array([Vector2(74, 58), Vector2(72, 44), Vector2(80, 38), Vector2(90, 42), Vector2(92, 26),
					Vector2(85, 24), Vector2(83, 34), Vector2(76, 33), Vector2(66, 42), Vector2(64, 58)])
				ci.draw_colored_polygon(arm, Color(0.78, 0.78, 0.78))
				arm.append(arm[0])
				ci.draw_polyline(arm, Color(0.1, 0.1, 0.1), 1.6)
				ci.draw_circle(Vector2(87, 19), 6.5, Color(0.1, 0.1, 0.1))
				ci.draw_circle(Vector2(87, 19), 5.0, Color(0.66, 0.66, 0.66))
			"k":
				_face(ci, "nico", 1, Rect2(48, 0, 48, 48), false)
				var sole := PackedVector2Array([Vector2(50, 60), Vector2(47, 34), Vector2(52, 23), Vector2(62, 21), Vector2(69, 28),
					Vector2(71, 44), Vector2(68, 60)])
				ci.draw_colored_polygon(sole, Color(0.30, 0.30, 0.30))
				sole.append(sole[0])
				ci.draw_polyline(sole, Color(0.05, 0.05, 0.05), 2.0)
				for k in 5:
					ci.draw_line(Vector2(51, 31 + k * 6.0), Vector2(67, 30 + k * 6.0), Color(0.62, 0.62, 0.62), 2.0)
			"j":
				for x in [62.0, 78.0]:
					ci.draw_rect(Rect2(x, -2, 9, 12), Color(0.36, 0.36, 0.40))
					var shoe := PackedVector2Array([Vector2(x - 1, 9), Vector2(x + 10, 9), Vector2(x + 16, 15), Vector2(x + 16, 20), Vector2(x - 1, 20)])
					ci.draw_colored_polygon(shoe, Color(0.70, 0.70, 0.70))
					shoe.append(shoe[0])
					ci.draw_polyline(shoe, Color(0.08, 0.08, 0.08), 1.6)
			_:
				_face(ci, "nico", 5, Rect2(40, 5 + ((i + 1) % 2) * 2.0, 56, 56), true)

	func _face(ci: Control, who: String, emotion: int, r: Rect2, turned: bool) -> void:
		var t := SpriteLib.portrait(who)
		if t == null:
			return
		var h := float(t.get_height())
		var n := int(t.get_width() / h)
		var cut := Rect2(h * mini(emotion, n - 1), 0, h, h)
		if turned:
			ci.draw_set_transform(Vector2(r.position.x + r.size.x, r.position.y), 0.0, Vector2(-1, 1))
			ci.draw_texture_rect_region(t, Rect2(Vector2.ZERO, r.size), cut)
			ci.draw_set_transform(Vector2.ZERO)
		else:
			ci.draw_texture_rect_region(t, r, cut)

	func _draw_hand() -> void:
		if thumb < 0:
			return
		var at := Vector2(size.x - 5.0, _cell(thumb).get_center().y + 8.0)
		if SpriteLib.draw_thing(_hand, "strip_thumb", 0, at):
			return
		var pts := PackedVector2Array([Vector2(30, 14), Vector2(8, 9), Vector2(-7, 4), Vector2(-10, -2), Vector2(-6, -7), Vector2(6, -7), Vector2(30, -9)])
		for i in pts.size():
			pts[i] += at
		_hand.draw_colored_polygon(pts, Color(0.80, 0.55, 0.38))
		var line := PackedVector2Array(pts)
		_hand.draw_polyline(line, Color(0.12, 0.08, 0.14), 1.8)
		_hand.draw_arc(at + Vector2(-4, -1.5), 3.2, PI * 0.6, PI * 1.5, 8, Color(0.93, 0.72, 0.58), 1.6)

# ---------------------------------------------------------------- the walk through the fair
## Pepper's slate in the window of the taffy kitchen: eleven strokes, and the chalk beside it.
class Slate extends Node2D:
	var up := 0.0
	var want := 1.0

	func _process(delta: float) -> void:
		up = move_toward(up, want, delta * 3.0)
		if up <= 0.0 and want <= 0.0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var y := (1.0 - up) * 14.0
		var a := up
		if SpriteLib.draw_thing(self, "fair_slate", 0, Vector2(0, 17.0 + y), Color(1, 1, 1, a)):       # its picture was taken 18 units up in the window
			return
		draw_rect(Rect2(-13, -20 + y, 26, 19), Color(0.36, 0.22, 0.14, a))
		draw_rect(Rect2(-11, -18 + y, 22, 15), Color(0.10, 0.12, 0.13, a))
		var chalk := Color(0.95, 0.95, 0.90, a)
		for g in 2:
			var x := -9.0 + g * 8.5
			for k in 4:
				draw_line(Vector2(x + k * 1.6, -15 + y), Vector2(x + k * 1.6, -7 + y), chalk, 0.8)
			draw_line(Vector2(x - 1.0, -8 + y), Vector2(x + 6.0, -14 + y), chalk, 0.8)
		draw_line(Vector2(8, -15 + y), Vector2(8, -7 + y), chalk, 0.8)
		draw_circle(Vector2(-13, -4 + y), 2.6, Color(0.80, 0.55, 0.42, a))
		draw_circle(Vector2(15, -10 + y), 2.6, Color(0.80, 0.55, 0.42, a))
		draw_line(Vector2(15, -11 + y), Vector2(18, -15 + y), chalk, 1.4)

# ---------------------------------------------------------------- the dance
## The light on the floor, 96 by 36 units, and the beam it comes down in. beat() lets it swell for a moment.
class Spot extends Node2D:
	var power := 0.0
	var want := 1.0
	var pulse := 0.0

	func _init() -> void:
		z_index = -5
		material = CanvasItemMaterial.new()
		(material as CanvasItemMaterial).blend_mode = CanvasItemMaterial.BLEND_MODE_ADD

	func beat(k: float = 1.0) -> void:
		pulse = maxf(pulse, k)

	func _process(delta: float) -> void:
		power = move_toward(power, want, delta * 1.3)
		pulse = move_toward(pulse, 0.0, delta * 1.9)
		if power <= 0.0 and want <= 0.0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var k := 1.0 + 0.10 * pulse
		var t: Texture2D = load("res://scripts/act4/date_things.gd").glow()
		var warm := Color(1.0, 0.88, 0.66)
		draw_texture_rect(t, Rect2(Vector2(-62, -24) * k, Vector2(124, 48) * k), false, Color(warm, (0.55 + 0.30 * pulse) * power))
		draw_colored_polygon(_oval(48.0 * k, 18.0 * k), Color(warm, (0.10 + 0.10 * pulse) * power))
		var top := Color(warm, 0.0)
		var low := Color(warm, 0.10 * power)
		draw_polygon(PackedVector2Array([Vector2(-9, -250), Vector2(9, -250), Vector2(46 * k, 0), Vector2(-46 * k, 0)]), PackedColorArray([top, top, low, low]))

	func _oval(rx: float, ry: float) -> PackedVector2Array:
		var pts := PackedVector2Array()
		for i in 28:
			pts.append(Vector2(cos(TAU * i / 28.0) * rx, sin(TAU * i / 28.0) * ry))
		return pts

## Twelve rows of bulbs under the roof of the hall. Each dip and each twirl of the dance switches on another one.
class Bulbs extends Node2D:
	const ROWS := 12
	const EACH := 22
	var west := 330.0
	var east := 790.0
	var on: Array = []
	var level: Array = []

	func _init() -> void:
		z_index = -12
		material = CanvasItemMaterial.new()
		(material as CanvasItemMaterial).blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		for i in ROWS:
			on.append(i % 4 == 0)      # one row in four, as long as nobody dances
			level.append(1.0 if on[i] else 0.0)

	func lit() -> int:
		return on.count(true)

	func another() -> bool:
		for i in [6, 2, 10, 5, 9, 1, 7, 3, 11]:
			if not on[i]:
				on[i] = true
				return true
		return false

	func all_on() -> void:
		on.fill(true)

	func _process(delta: float) -> void:
		var moved := false
		for i in ROWS:
			var w := 1.0 if on[i] else 0.0
			if level[i] != w:
				level[i] = move_toward(level[i], w, delta * 2.6)
				moved = true
		if moved:
			queue_redraw()

	func _draw() -> void:
		var t: Texture2D = load("res://scripts/act4/date_things.gd").glow()
		for r in ROWS:
			var y := 24.0 + r * 7.0
			for i in EACH:
				var u := (i + 0.5 * (r % 2)) / float(EACH)
				var at := Vector2(lerpf(west, east, u), y + 9.0 * sin(PI * fposmod(u * 3.0, 1.0)))
				var l: float = level[r]
				draw_texture_rect(t, Rect2(at - Vector2(6, 6), Vector2(12, 12)), false, Color(1.0, 0.78, 0.42, 0.06 + 0.60 * l))
				draw_circle(at, 1.0, Color(1.0, 0.92, 0.75, 0.10 + 0.90 * l))

## A line of the song at the foot of the picture, with one word that becomes brighter than the rest.
class SongLine extends HBoxContainer:
	var _word: Label

	func setup(text: String, word: String) -> void:
		alignment = BoxContainer.ALIGNMENT_CENTER
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_theme_constant_override("separation", 0)
		UIKit.apply(self)
		UIKit.place(self, Control.PRESET_CENTER_BOTTOM, -190, -28, 380, 20)
		var cut := text.rfind(word) if word != "" else -1
		for part in ([text.substr(0, cut), word, text.substr(cut + word.length())] if cut >= 0 else [text]):
			var l := UIKit.outlined(UIKit.label(part, UIKit.CREAM), 6)
			add_child(l)
			if part == word:
				_word = l
		modulate.a = 0.0
		create_tween().tween_property(self, "modulate:a", 1.0, 0.18)

	func brighten() -> void:
		if _word:
			create_tween().tween_property(_word, "modulate", Color(1.5, 1.3, 0.55), 0.12)

	func go() -> void:
		var tw := create_tween()
		tw.tween_property(self, "modulate:a", 0.0, 0.3)
		tw.tween_callback(queue_free)

## The rusty lid of the organ, half a hundredweight of iron, carried like a tray.
class Lid extends Node2D:
	func _draw() -> void:
		if SpriteLib.draw_thing(self, "organ_lid", 0, Vector2(0, 34)):
			return
		var pts := PackedVector2Array([Vector2(-15, -5), Vector2(15, -5), Vector2(16, 4), Vector2(-16, 4)])
		draw_colored_polygon(pts, Color(0.42, 0.27, 0.20))
		pts.append(pts[0])
		draw_polyline(pts, Color(0.12, 0.08, 0.14), 1.4)
		for x in [-12, 12]:
			draw_circle(Vector2(x, -0.5), 1.2, Color(0.24, 0.15, 0.12))
		draw_line(Vector2(-9, -1.5), Vector2(6, -2.5), Color(0.55, 0.37, 0.27), 1.0)

## The brass plate inside the organ and the paper roll below it, large.
class Plate extends Control:
	func _init() -> void:
		size = Vector2(300, 150)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		if SpriteLib.has_thing("organ_plate"):
			draw_texture_rect(load("res://scripts/act4/date_things.gd").glow(), Rect2(-110, -90, 520, 330), false, Color(0.05, 0.02, 0.08, 0.85))
			SpriteLib.draw_thing(self, "organ_plate", 0, Vector2(150, 150))
			return
		draw_rect(Rect2(-6, -6, 312, 162), Color(0.08, 0.06, 0.08, 0.92))
		# the paper on its roll, with the holes that are the song
		draw_rect(Rect2(10, 72, 280, 74), Color(0.86, 0.79, 0.62))
		draw_rect(Rect2(10, 72, 280, 7), Color(0.66, 0.58, 0.42))
		draw_rect(Rect2(10, 139, 280, 7), Color(0.66, 0.58, 0.42))
		var tune := [3, 4, 5, 5, 7, 6, 4, 3, 2, 4, 6, 7, 5, 4, 3, 1, 2, 4, 5, 7, 6, 5, 3, 4]
		for i in tune.size():
			draw_rect(Rect2(18 + i * 11.2, 82 + (7 - tune[i]) * 2.6, 8.0 if i % 3 else 10.0, 2.2), Color(0.20, 0.14, 0.12))
		draw_set_transform(Vector2(168, 134), -0.13)
		var ink := Color(0.42, 0.20, 0.58)
		draw_string(UIKit.font_bold, Vector2.ZERO, "W. MOSS", HORIZONTAL_ALIGNMENT_LEFT, -1, 19, ink)
		draw_line(Vector2(-3, 4), Vector2(84, 2), Color(ink, 0.7), 1.2)
		draw_set_transform(Vector2.ZERO)
		# the plate, wiped with a thumb: the middle is bright, the corners are not
		draw_rect(Rect2(10, 6, 280, 58), Color(0.40, 0.28, 0.12))
		draw_rect(Rect2(12, 8, 276, 54), Color(0.72, 0.53, 0.22))
		draw_rect(Rect2(30, 14, 240, 42), Color(0.86, 0.68, 0.32))
		for at in [Vector2(19, 15), Vector2(281, 15), Vector2(19, 55), Vector2(281, 55)]:
			draw_circle(at, 3.0, Color(0.34, 0.23, 0.10))
			draw_line(at - Vector2(2, 1), at + Vector2(2, 1), Color(0.86, 0.68, 0.32), 0.8)
		var f := UIKit.font_big
		var w := f.get_string_size("WALK ME WEST", HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x
		draw_string(f, Vector2(151.5 - w * 0.5, 45.5), "WALK ME WEST", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(0.96, 0.82, 0.48))
		draw_string(f, Vector2(150 - w * 0.5, 44), "WALK ME WEST", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(0.24, 0.15, 0.06))

# ---------------------------------------------------------------- the top of the wheel
## Two arms that meet over the walrus: his from the left, hers from the right. `his` and `hers` run from 0 (in the lap) to 1.
class Hands extends Node2D:
	var a: Vector2            # his shoulder, seen from this node
	var b: Vector2            # hers
	var his := 0.0
	var hers := 0.0
	var want := [0.0, 0.0]
	var cloth := false        # her hand is on his jacket instead

	func _process(delta: float) -> void:
		his = move_toward(his, want[0], delta * 2.4)
		hers = move_toward(hers, want[1], delta * 2.4)
		queue_redraw()

	func _draw() -> void:
		if SpriteLib.has_thing("arm_his"):      # a drawing for every step of the way from the lap to the walrus
			if his > 0.0:
				SpriteLib.draw_thing(self, "arm_his", clampi(int(his * 8.0), 0, 7))
			if hers > 0.0:
				SpriteLib.draw_thing(self, "arm_cloth" if cloth else "arm_hers", clampi(int(hers * 8.0), 0, 7))
			return
		var meet := Vector2(0, -21)
		if his > 0.0:
			_arm(a, a.lerp(meet + Vector2(-1.5, 0), smoothstep(0.0, 1.0, his)), Color(0.86, 0.66, 0.24), Color(0.85, 0.62, 0.47))
		if hers > 0.0:
			_arm(b, b.lerp(a + Vector2(5, 3) if cloth else meet + Vector2(1.5, -1.0), smoothstep(0.0, 1.0, hers)), Color(0.85, 0.42, 0.52), Color(0.80, 0.55, 0.38))

	func _arm(from: Vector2, to: Vector2, sleeve: Color, skin: Color) -> void:
		var bend := (from + to) * 0.5 + Vector2(0, 5)
		var ink := Color(0.12, 0.08, 0.14)
		draw_polyline(PackedVector2Array([from, bend, to]), ink, 7.0)
		draw_circle(bend, 3.5, ink)
		draw_circle(to, 3.9, ink)
		draw_polyline(PackedVector2Array([from, bend, to]), sleeve, 5.0)
		draw_circle(bend, 2.5, sleeve)
		draw_circle(to, 3.0, skin)

## The one sign that asks for something up there: a hand. Hold GUARD, or a finger on it.
class HoldHere extends Node2D:
	signal done
	const TICKS := 20
	var held := 0.0
	var seen := 0.0
	var _finger := false
	var _over := false

	func _ready() -> void:
		z_index = 60

	func _input(event: InputEvent) -> void:
		if _over or not (event is InputEventScreenTouch or event is InputEventMouseButton):
			return
		var at: Vector2 = (make_input_local(event) as InputEvent).position
		_finger = event.pressed and at.length() < 46.0

	func _physics_process(_delta: float) -> void:
		seen = minf(seen + 1.0 / 40.0, 1.0)
		queue_redraw()
		if _over:
			return
		held = minf(held + 1.0, TICKS) if _finger or Input.is_action_pressed("guard") else maxf(held - 2.0, 0.0)
		if held >= TICKS:
			_over = true
			done.emit()

	func _draw() -> void:
		var bob := sin(Time.get_ticks_msec() * 0.004) * 1.5
		draw_circle(Vector2(0, bob), 15.0, Color(0.08, 0.06, 0.12, 0.62 * seen))
		draw_arc(Vector2(0, bob), 15.0, 0.0, TAU, 32, Color(0.98, 0.92, 0.78, 0.55 * seen), 1.4)
		if held > 0.0:
			draw_arc(Vector2(0, bob), 15.0, -PI * 0.5, -PI * 0.5 + TAU * held / TICKS, 32, Color(1.0, 0.78, 0.30, seen), 3.0)
		var t := SpriteLib.ui2("touch_btn_grab_bare")
		if t:
			draw_texture_rect(t, Rect2(-10, -10 + bob, 20, 20), false, Color(1, 1, 1, seen))
		if InputPrompts.kind != "touch":
			var tag := str(InputPrompts.tag("guard"))
			var w := UIKit.font_bold.get_string_size(tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
			draw_string_outline(UIKit.font_bold, Vector2(-w * 0.5, 26 + bob), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, 4, Color(0.06, 0.04, 0.08, seen))
			draw_string(UIKit.font_bold, Vector2(-w * 0.5, 26 + bob), tag, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(1, 0.94, 0.8, seen))

## A breath of mist on the glass beside her, and the hole she rubs into it.
class Mist extends Node2D:
	var hole := 0.0
	var want := 0.0
	var _rect: ColorRect

	func _ready() -> void:
		z_index = -6
		var sh := Shader.new()
		sh.code = "shader_type canvas_item;\nuniform float hole = 0.0;\nvoid fragment() {\n\tvec2 d = (UV - 0.5) * 2.0;\n\tfloat a = 1.0 - smoothstep(0.25, 1.0, length(d));\n\tfloat h = length(d * vec2(1.0, 0.72) + vec2(0.05, -0.04));\n\ta *= mix(1.0, smoothstep(hole * 0.75, hole + 0.02, h), step(0.01, hole));\n\tCOLOR = vec4(0.86, 0.90, 0.96, 0.24 * a);\n}\n"
		var m := ShaderMaterial.new()
		m.shader = sh
		_rect = ColorRect.new()
		_rect.size = Vector2(110, 80)
		_rect.position = -_rect.size * 0.5
		_rect.material = m
		_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_rect)

	func _process(delta: float) -> void:
		hole = move_toward(hole, want, delta * 0.45)
		(_rect.material as ShaderMaterial).set_shader_parameter("hole", hole)

## The lit wheel from the sea: two dark shapes in the gondola at the very top, and the bulbs that run round the rim from there down
## both sides. `bare` draws the wheel itself as well, for a room that has no such picture.
class FromTheSea extends Node2D:
	const R := 100.0
	var bare := false
	var one := 0.0            # 0 two people .. 1 one shape
	var one_want := 0.0
	var run := 0.0            # 0 none .. 1 the bulbs have met at the bottom
	var turn := 0.0
	var speed := 0.10

	func _process(delta: float) -> void:
		one = move_toward(one, one_want, delta * 1.1)
		turn += speed * delta
		queue_redraw()

	func _draw() -> void:
		if bare:
			draw_rect(Rect2(-520, -260, 1040, 420), Color(0.05, 0.06, 0.13))
			draw_rect(Rect2(-520, 118, 1040, 60), Color(0.03, 0.04, 0.09))
			for i in 12:
				var d := Vector2.from_angle(turn + TAU * i / 12.0)
				draw_line(Vector2.ZERO, d * R, Color(0.42, 0.36, 0.40), 1.2)
				if i > 0:
					draw_rect(Rect2(d * R + Vector2(-5, 1), Vector2(10, 9)), Color(0.40, 0.28, 0.30))
			draw_arc(Vector2.ZERO, R, 0, TAU, 64, Color(0.55, 0.46, 0.46), 2.0)
			draw_line(Vector2.ZERO, Vector2(-46, 122), Color(0.36, 0.30, 0.36), 4.0)
			draw_line(Vector2.ZERO, Vector2(46, 122), Color(0.36, 0.30, 0.36), 4.0)
			draw_rect(Rect2(-9, -R + 1, 18, 15), Color(0.62, 0.46, 0.24))
			draw_rect(Rect2(-7, -R + 3, 14, 7), Color(0.98, 0.84, 0.56))
		var t: Texture2D = load("res://scripts/act4/date_things.gd").glow()
		var n := 24
		for i in n + 1:           # from the top (0) down to the bottom (n)
			var u := i / float(n)
			var l := clampf((run - u) * 10.0, 0.0, 1.0)
			for s in [-1.0, 1.0]:
				var at := Vector2.from_angle(-PI * 0.5 + s * PI * u) * R
				if l > 0.0:
					draw_texture_rect(t, Rect2(at - Vector2(9, 9), Vector2(18, 18)), false, Color(1.0, 0.80, 0.42, 0.75 * l))
				draw_circle(at, 1.6, Color(1.0, 0.93, 0.74, 0.25 + 0.75 * l))
		if SpriteLib.draw_thing(self, "wheel_two", roundi(one * 4.0), Vector2(0, -R + 11.0)):
			return
		var dark := Color(0.07, 0.05, 0.09)
		for s in [-1.0, 1.0]:
			var x: float = s * lerpf(3.6, 0.9, smoothstep(0.0, 1.0, one))
			draw_circle(Vector2(x, -R + 6.0), 1.7, dark)
			draw_rect(Rect2(x - 1.8, -R + 7.0, 3.6, 4.0), dark)

## Far out on the black water a barge switches on its lights, one after the other, like somebody going through a house.
class Barge extends Node2D:
	var lamps := 0
	var _lit: Array = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var _hull: Node2D         # was there all the time; the more lamps, the more of it can be made out

	func _ready() -> void:
		z_index = -7
		material = CanvasItemMaterial.new()
		(material as CanvasItemMaterial).blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		_hull = Node2D.new()
		_hull.show_behind_parent = true
		_hull.modulate.a = 0.0
		_hull.draw.connect(func(): SpriteLib.draw_thing(_hull, "night_barge", 0, Vector2(0, 3)))
		add_child(_hull)

	func _process(delta: float) -> void:
		for i in _lit.size():
			_lit[i] = move_toward(_lit[i], 1.0 if i < lamps else 0.0, delta * 4.0)
		_hull.modulate.a = move_toward(_hull.modulate.a, 0.45 + 0.55 * lamps / 7.0, delta * 0.8)
		queue_redraw()

	func _draw() -> void:
		var t: Texture2D = load("res://scripts/act4/date_things.gd").glow()
		for i in _lit.size():
			var at := Vector2(i * 6.5 - 20.0, -4.0 if i == 4 else (-1.5 if i % 2 else 0.0))
			draw_texture_rect(t, Rect2(at - Vector2(4, 4), Vector2(8, 8)), false, Color(1.0, 0.82, 0.5, 0.7 * _lit[i]))
			draw_circle(at, 0.8, Color(1, 0.95, 0.8, _lit[i]))
			draw_line(at + Vector2(0, 5), at + Vector2(0, 10), Color(1.0, 0.8, 0.5, 0.18 * _lit[i]), 1.0)

# ---------------------------------------------------------------- over the picture
## A layer of its own for something shown large, or for words on the black screen (SceneFlow's black lies on 120).
class Sheet extends CanvasLayer:
	func _init(on: int = 12) -> void:
		layer = on

	func put(c: Control) -> void:
		UIKit.apply(c)
		add_child(c)

## SKIP for the stretches in which nobody is speaking, where the text box has its own. `quiet`: it only shows up for a few seconds
## after a touch or a key. Keyboard and pad: ESCAPE in a scene, hold GUARD while Nico can move.
class Skipper extends CanvasLayer:
	signal pressed
	var quiet := false
	var room: Node
	var _btn: Button
	var _seen := 0.0
	var _held := 0
	var _talked := -9          # the last frame with a text box on the screen

	func _ready() -> void:
		layer = 15
		_btn = Button.new()
		UIKit.apply(_btn)
		_btn.text = "SKIP >>"
		_btn.focus_mode = Control.FOCUS_NONE
		_btn.pressed.connect(func(): pressed.emit())
		add_child(_btn)
		_btn.visible = false
		_seen = 0.0 if quiet else 1.0

	func _live() -> bool:
		return is_instance_valid(room) and not room.cutscene

	func _input(event: InputEvent) -> void:
		if Engine.get_process_frames() - _talked < 3:       # that press belonged to a text box
			return
		if (event is InputEventScreenTouch or event is InputEventMouseButton or event is InputEventKey or event is InputEventJoypadButton or event is InputEventAction) and event.is_pressed():
			_seen = 1.0

	func _unhandled_input(event: InputEvent) -> void:
		if _live() or Story.world == null or Story.world.dialogue_active():
			return
		if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
			get_viewport().set_input_as_handled()
			if _btn.visible:            # in a quiet scene the first press only shows what the second one does
				pressed.emit()

	func _process(delta: float) -> void:
		var talking: bool = Story.world != null and Story.world.dialogue_active()
		if talking:
			_talked = Engine.get_process_frames()
			_seen = 0.0
		_seen = maxf(_seen - delta / 3.5, 0.0) if quiet else 1.0
		_btn.visible = _seen > 0.0 and not talking
		_btn.modulate.a = 0.85 if quiet else 0.5
		var touch := InputPrompts.kind == "touch"
		if _live() and not touch:
			_btn.text = "SKIP >> " + str(InputPrompts.tag("guard"))
		var w := maxf(_btn.get_minimum_size().x + 4.0, 64.0)
		# while Nico can move the pause button is up there on a touch screen
		UIKit.place(_btn, Control.PRESET_TOP_RIGHT, -(w + 12.0), 46.0 if _live() and touch else 8.0, w, 24.0)
		if _live() and Input.is_action_pressed("guard") and not touch:
			_held += 1
			if _held == 45:
				pressed.emit()
		else:
			_held = 0

## A title on the black screen, between two scenes.
class Title extends Control:
	func _init(text: String) -> void:
		set_anchors_preset(Control.PRESET_FULL_RECT)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var l := UIKit.label(text, UIKit.CREAM, 22, HORIZONTAL_ALIGNMENT_CENTER)
		l.add_theme_font_override("font", UIKit.font_big)
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(l)
		modulate.a = 0.0
