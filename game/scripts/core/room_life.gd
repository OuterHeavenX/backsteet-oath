class_name RoomLife
extends Node
## Background life and atmosphere for v2 rooms (docs/visual/ASSET_CONTRACT_V2.md §2b): drifting clouds, lit windows
## with passing silhouettes and TV flicker, distant pedestrians and traffic, trains, pigeons that scatter, birds,
## swaying cloth and signs, animated water, light shafts, neon sign animation, atmospheric haze and a colour grade.
## Purely visual. Effects: Reduced keeps only the cheap, static-feeling parts (windows, signs, sway, water).
## Scenery from tools/scenery adds moving parts of its own: flicker (a lamp or neon sign going out: a small picture of the wall
## without it), reel (a few drawn frames: people talking behind glass), spin (wheels, fans) and drift (boats, blimps).

const HAZE_SHADER := """shader_type canvas_item;
uniform vec4 haze : source_color = vec4(0.8, 0.7, 0.7, 1.0);
uniform float amount = 0.0;
void fragment() {
	COLOR.rgb = mix(COLOR.rgb, haze.rgb, amount);
}
"""
## Colour grade + restrained bloom (docs/polish/PERF_REPORT.md has the measurements behind this layout).
## 1.3.0-rc1 did both in one pass that asked the engine for a mipmapped copy of the screen. That makes the renderer
## rebuild a 13-tap blur chain of the whole screen every frame, the single most expensive thing in the frame.
## Now:
##   1. GRADE_SHADER grades the screen from a plain (unblurred) copy.
##   2. BLOOM_DOWN_SHADER, drawn as the only child of a CanvasGroup, writes a small soft copy of the frame
##      (BLOOM_CELLS pixels) into the corner of the back buffer. It reads the frame straight from the viewport
##      texture, undoing the grade so the bloom threshold still sees the ungraded picture.
##   3. BLOOM_ADD_SHADER, the CanvasGroup's own material, stretches that small image over the screen and adds the
##      bloom. The grade is affine, so adding "grade's linear part x bloom" after the grade equals grading
##      "picture + bloom", which is what rc1 computed.
const GRADE_FUNCS := """
uniform vec3 lift = vec3(0.0);
uniform vec3 gain = vec3(1.0);
uniform float saturation = 1.0;
uniform float contrast = 1.0;
uniform float vignette = 0.2;
uniform float bloom = 0.35;
uniform float threshold = 0.8;
float vig(vec2 uv) {
	vec2 d = uv - 0.5;
	return 1.0 - vignette * smoothstep(0.25, 0.75, dot(d, d) * 1.6);
}
"""
const GRADE_SHADER := """shader_type canvas_item;
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
//FUNCS
uniform float grain = 0.012;
uniform float t = 0.0;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec3 c = texelFetch(screen_tex, ivec2(FRAGCOORD.xy), 0).rgb;
	c = (c - 0.5) * contrast + 0.5;
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l), c, saturation);
	c = lift + c * (gain - lift);
	c *= vig(SCREEN_UV);
	c += (hash(SCREEN_UV * 731.0 + t) - 0.5) * grain;
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""
const BLOOM_DOWN_SHADER := """shader_type canvas_item;
uniform sampler2D frame : filter_linear;
//FUNCS
uniform vec2 cells = vec2(160.0, 90.0);
// tap spacing in screen UV (8.3 px and 5.8 px at 1280x720) and the weight of the tight footprint: fitted against
// the rc1 pass on frozen frames with tests/grade_ab.tscn (mean difference <= 0.12 of 255 levels)
uniform vec2 tap_wide = vec2(0.0065, 0.01156);
uniform vec2 tap_tight = vec2(0.0045, 0.008);
uniform float tight_mix = 0.35;
void fragment() {
	// centre of this cell on the screen (the first and last cells sit exactly on the screen edges)
	vec2 uv = (UV * cells - 0.5) / (cells - 1.0);
	vec3 w = vec3(0.0);
	for (int j = 0; j < 5; j++) {
		for (int i = 0; i < 5; i++) {
			w += textureLod(frame, uv + (vec2(float(i), float(j)) - 2.0) * tap_wide, 0.0).rgb;
		}
	}
	vec3 n = vec3(0.0);
	for (int j = 0; j < 2; j++) {
		for (int i = 0; i < 2; i++) {
			n += textureLod(frame, uv + (vec2(float(i), float(j)) - 0.5) * tap_tight, 0.0).rgb;
		}
	}
	vec3 c = mix(w * 0.04, n * 0.25, tight_mix);
	// the frame is already graded: undo it (the grade is affine and preserves luma through the saturation step)
	c = (c / vig(uv) - lift) / max(gain - lift, vec3(0.001));
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = l + (c - l) / saturation;
	c = (c - 0.5) / contrast + 0.5;
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""
const BLOOM_ADD_SHADER := """shader_type canvas_item;
render_mode blend_premul_alpha;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
//FUNCS
uniform vec2 cells = vec2(160.0, 90.0);
void fragment() {
	// the small soft image sits in the top-left cells.x by cells.y pixels of the back buffer
	vec2 uv = (0.5 + SCREEN_UV * (cells - 1.0)) * SCREEN_PIXEL_SIZE;
	vec3 b = textureLod(screen_tex, uv, 0.0).rgb;
	// restrained bloom: only the brightest lights (neon, lamps, lit glass) bleed softly
	vec3 a = min(max(b - threshold, 0.0) * bloom * 1.8, vec3(0.18));
	// carry it through the linear part of the grade (contrast, saturation, gain, vignette)
	a *= contrast;
	float l = dot(a, vec3(0.299, 0.587, 0.114));
	a = l + (a - l) * saturation;
	a *= (gain - lift) * vig(SCREEN_UV);
	// premultiplied output with zero alpha = a pure add (canvas groups are always composited premultiplied)
	COLOR = vec4(max(a, vec3(0.0)), 0.0);
}
"""
## The 1.3.0-rc1 pass, kept only as the reference for before/after measurements and pixel comparisons
## (PerfDebug "fast_bloom" off selects it; the shipped game never does).
const GRADE_SHADER_LEGACY := """shader_type canvas_item;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec3 lift = vec3(0.0);
uniform vec3 gain = vec3(1.0);
uniform float saturation = 1.0;
uniform float contrast = 1.0;
uniform float vignette = 0.2;
uniform float grain = 0.012;
uniform float bloom = 0.35;
uniform float threshold = 0.8;
uniform float t = 0.0;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
	vec3 b = textureLod(screen_tex, SCREEN_UV, 2.5).rgb * 0.5 + textureLod(screen_tex, SCREEN_UV, 4.0).rgb * 0.5;
	c += min(max(b - threshold, 0.0) * bloom * 1.8, vec3(0.18));
	c = (c - 0.5) * contrast + 0.5;
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l), c, saturation);
	c = lift + c * (gain - lift);
	vec2 d = SCREEN_UV - 0.5;
	c *= 1.0 - vignette * smoothstep(0.25, 0.75, dot(d, d) * 1.6);
	c += (hash(SCREEN_UV * 731.0 + t) - 0.5) * grain;
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""
const BLOOM_CELLS := Vector2i(160, 90)
const WATER_SHADER := """shader_type canvas_item;
render_mode blend_add;
uniform sampler2D noise_tex : repeat_enable, filter_linear;
uniform sampler2D mask : hint_default_white, filter_linear;      // white = water; huts, boats and railings before it are black
uniform vec4 tint : source_color = vec4(0.7, 0.9, 1.0, 1.0);
uniform float alpha = 0.35;
uniform float speed = 0.02;
uniform float t = 0.0;
uniform vec2 scale = vec2(4.0, 1.0);
void fragment() {
	vec2 uv = UV * scale;
	float a = texture(noise_tex, uv * vec2(1.0, 3.0) + vec2(t * speed, 0.0)).r;
	float b = texture(noise_tex, uv * vec2(0.7, 2.2) - vec2(t * speed * 0.6, t * speed * 0.15)).r;
	float glint = smoothstep(0.62, 0.8, a * b * 1.9);
	float edge = smoothstep(0.0, 0.08, UV.y) * smoothstep(1.0, 0.85, UV.y);
	COLOR = vec4(tint.rgb, glint * alpha * edge * texture(mask, UV).r);
}
"""
const DIM_SHADER := """shader_type canvas_item;
render_mode blend_mul, unshaded;
uniform float amount = 0.0;
void fragment() {
	vec4 left = texture(TEXTURE, UV);
	COLOR = vec4(mix(vec3(1.0), left.rgb, left.a * amount), 1.0);
}
"""
const SIGN_SHADER := """shader_type canvas_item;
render_mode blend_add;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform vec4 col : source_color = vec4(1.0, 0.3, 0.7, 1.0);
uniform float t = 0.0;
uniform int pattern = 0;
uniform float energy = 0.55;
void fragment() {
	float k = 0.0;
	if (pattern == 0) {
		float band = fract(UV.x - t * 0.6);
		k = 0.25 + 0.75 * smoothstep(0.0, 0.1, band) * smoothstep(0.32, 0.12, band);
	} else if (pattern == 1) {
		k = step(0.45, fract(t * 0.9 + floor(UV.x * 5.0) * 0.17));
	} else {
		k = 0.5 + 0.5 * step(0.12, fract(sin(floor(t * 14.0)) * 43758.5));
	}
	vec3 s = texture(screen_tex, SCREEN_UV).rgb;
	float bright = max(s.r, max(s.g, s.b));
	float sat = bright - min(s.r, min(s.g, s.b));
	float tube = smoothstep(0.55, 0.85, bright) * smoothstep(0.12, 0.35, sat + (bright - 0.8) * 2.0);
	COLOR = vec4(mix(s, col.rgb, 0.35) * tube * k * energy, 1.0);
}
"""

var vis: RoomVisuals
var room: Node2D
var meta: Dictionary
var full := true
var t := 0.0
var lanes: Array = []          # [{node, parallax, kind, entry, timer, items:[]}]
var windows: Array = []        # [{root: Control, light: ColorRect or Polygon2D, sil: Sprite2D, kind, lit, state, timer, sil_t}]
var sways: Array = []          # [{spr, amp, speed, phase}]
var shaders_t: Array = []      # ShaderMaterials that need `t`
var patches: Array = []        # [{spr, pattern, name, a, ...}] lamps that go out
var lamps: Dictionary = {}     # name -> how bright the lamp of that patch is right now (1 on .. 0 out)
var reels: Array = []          # [{spr, cell, cols, order, fps, wait, t, pause, ...}] drawn animations
var spins: Array = []          # [{name, spr, speed, want, acc}]
var drifts: Array = []         # [{spr, home, to, ...}]
var stills: Dictionary = {}    # name -> Sprite2D (take_still)
var hosts: Dictionary = {}     # parallax -> Node2D for moving parts that belong to a distant layer
var pigeons: Array = []        # [{node, birds:[{spr, vel, flying, home}], x, y, timer}]
var shafts: Array = []         # [{spr, base}]
var grade_rect: ColorRect
var grade_layer: CanvasLayer
var bloom_group: CanvasGroup
var bloom_down: ColorRect
var base_front: Node2D         # drawn above the base layer (parallax 1), still behind actors
var sign_root: Node2D
var pass_timer := 4.0
var passers: Array = []
const PASS_DISTRICTS := ["old_quarter", "canal_market", "neon_mile", "ironworks"]
const PASSERS := ["towna", "townb", "townc", "townd"]
## life entry type -> PerfDebug switch name (profiling only)
const PROFILE_GROUP := {"window": "windows", "sway": "sway", "water": "water", "sign": "signs", "shaft": "shafts",
	"pigeons": "pigeons", "flicker": "signs", "anim": "sway", "spin": "sway", "drift": "sway", "pedestrians": "lanes", "traffic": "lanes", "train": "lanes", "birds": "lanes"}
var _passers_on := true
static var _haze_shader: Shader
static var _shaders: Dictionary = {}

static func _shader(code: String) -> Shader:
	if not _shaders.has(code):
		var s := Shader.new()
		s.code = code
		_shaders[code] = s
	return _shaders[code]

func build(v: RoomVisuals, m: Dictionary, bg_root: Node2D, fg_root: Node2D) -> void:
	vis = v
	room = v.room
	meta = m
	full = Settings.effects_full()
	base_front = Node2D.new()
	bg_root.add_child(base_front)
	_passers_on = not PerfDebug.off("passers")
	if not PerfDebug.off("haze"):
		_apply_haze()
	if meta.get("clouds") is Dictionary and full and not PerfDebug.off("clouds"):      # a closed hall says null
		_make_clouds(meta.clouds, bg_root)
	for e in meta.get("life", []):
		if typeof(e) != TYPE_DICTIONARY:
			continue
		if PerfDebug.off(str(PROFILE_GROUP.get(str(e.get("type", "")), ""))):
			continue
		match str(e.get("type", "")):
			"window": _make_window(e)
			"sway": _make_sway(e, fg_root)
			"flicker": _make_flicker(e)
			"anim": _make_reel(e)
			"spin": _make_spin(e)
			"still":                     # a picture that only has to lie in front of something that moves (`z`), or that a scene moves itself
				for s in _part(e):
					s.set_meta("entry", e)
					if e.has("name"):
						stills[str(e.name)] = s
			"drift": _make_drift(e)
			"water": _make_water(e)
			"sign": _make_sign(e)
			"shaft":
				if full: _make_shaft(e)
			"pigeons": _make_pigeons(e)
			"pedestrians", "traffic", "train", "birds":
				if full: _make_lane(e, bg_root)
	if meta.get("grade") is Dictionary and full and Settings.post_fx and not PerfDebug.off("grade"):
		_make_grade(meta.grade)

## Hands a picture of this room to a scene that moves it by itself (the barge of the last fight): from now on no story condition hides
## it. What room.json says about it is in its meta "entry". null when the room has none of that name.
func take_still(id: String) -> Sprite2D:
	var s = stills.get(id)
	if not is_instance_valid(s):
		return null
	vis.gated = vis.gated.filter(func(g): return g.node != s)
	s.visible = true
	return s

## The room is about to show another complete picture: this one's moving parts hang on nodes that fade out and go by themselves.
func leave() -> void:
	if grade_layer:
		grade_layer.queue_free()
	if room.get_viewport().size_changed.is_connected(_fit_bloom):
		room.get_viewport().size_changed.disconnect(_fit_bloom)
	queue_free()

# ------------------------------------------------------------------ atmosphere
func _apply_haze() -> void:
	var h: Dictionary = meta.get("haze", {})
	if h.is_empty():
		return
	var col := Color(str(h.get("color", "#c0a090")))
	for L in vis.layers:
		var amt := 0.0
		match str(L.get("name", "")):
			"far": amt = float(h.get("far", 0.0))
			"mid": amt = float(h.get("mid", 0.0))
		if amt <= 0.0:
			continue
		var mat := ShaderMaterial.new()
		mat.shader = _shader(HAZE_SHADER)
		mat.set_shader_parameter("haze", col)
		mat.set_shader_parameter("amount", amt)
		for s in (L.node as Node2D).get_children():
			if s is Sprite2D:
				s.material = mat

func _make_grade(g: Dictionary) -> void:
	grade_layer = CanvasLayer.new()
	grade_layer.layer = 5
	room.add_child(grade_layer)
	var legacy := PerfDebug.off("fast_bloom")
	var lift := Color(str(g.get("lift", "#000000")))
	var gain := Color(str(g.get("gain", "#ffffff")))
	var params := {
		"lift": Vector3(lift.r, lift.g, lift.b), "gain": Vector3(gain.r, gain.g, gain.b),
		"saturation": clampf(float(g.get("saturation", 1.0)), 0.8, 1.2),
		"contrast": clampf(float(g.get("contrast", 1.0)), 0.9, 1.15),
		"vignette": clampf(float(g.get("vignette", 0.2)), 0.0, 0.35),
		"bloom": clampf(float(g.get("bloom", 0.35)), 0.0, 0.6) * (1.0 if Settings.flash > 0.0 else 0.5)}
	grade_rect = ColorRect.new()
	grade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	grade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := _grade_material(GRADE_SHADER_LEGACY if legacy else GRADE_SHADER, params)
	grade_rect.material = mat
	grade_layer.add_child(grade_rect)
	shaders_t.append(mat)
	if legacy or PerfDebug.off("bloom") or float(params.bloom) <= 0.0:
		return
	bloom_group = CanvasGroup.new()
	bloom_group.fit_margin = 16384.0          # the group's own quad must cover the whole screen
	bloom_group.clear_margin = 0.0
	bloom_group.material = _grade_material(BLOOM_ADD_SHADER, params)
	grade_layer.add_child(bloom_group)
	bloom_down = ColorRect.new()
	bloom_down.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var dm := _grade_material(BLOOM_DOWN_SHADER, params)
	dm.set_shader_parameter("frame", room.get_viewport().get_texture())
	bloom_down.material = dm
	bloom_group.add_child(bloom_down)
	_fit_bloom()
	if not room.get_viewport().size_changed.is_connected(_fit_bloom):
		room.get_viewport().size_changed.connect(_fit_bloom)

func _grade_material(code: String, params: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _shader(code.replace("//FUNCS", GRADE_FUNCS))
	for k in params:
		m.set_shader_parameter(k, params[k])
	m.set_shader_parameter("cells", Vector2(BLOOM_CELLS))
	return m

## The small bloom image is BLOOM_CELLS physical pixels in the top-left corner, whatever the window size.
func _fit_bloom() -> void:
	if not is_instance_valid(bloom_down):
		return
	var k: Vector2 = room.get_viewport().get_final_transform().get_scale()
	bloom_down.position = Vector2.ZERO
	bloom_down.size = Vector2(BLOOM_CELLS) / Vector2(maxf(k.x, 0.01), maxf(k.y, 0.01))

# ------------------------------------------------------------------ clouds and parallax lanes
func _insert_at_parallax(bg_root: Node2D, node: Node2D, par: float) -> void:
	bg_root.add_child(node)
	var idx := bg_root.get_child_count() - 1
	for L in vis.layers:
		if float(L.parallax) > par:
			idx = (L.node as Node).get_index()
			break
	bg_root.move_child(node, idx)

func _make_clouds(c: Dictionary, bg_root: Node2D) -> void:
	var lane := {"node": Node2D.new(), "parallax": float(c.get("parallax", 0.08)), "kind": "clouds", "entry": c, "timer": 0.0, "items": []}
	_insert_at_parallax(bg_root, lane.node, lane.parallax)
	var files: Array = c.get("files", [])
	if files.is_empty():
		return
	var yr: Array = c.get("y", [10, 80])
	var sp: Array = c.get("speed", [3, 8])
	var tint := Color(str(c.get("tint", "#ffffff")), float(c.get("alpha", 0.85)))
	var span: float = float(room.view_width()) * 2.0 + 400.0
	for i in int(c.get("count", 5)):
		var tex := SpriteLib.tex(vis._path(str(files[i % files.size()])))
		if tex == null:
			continue
		var s := Sprite2D.new()
		s.texture = tex
		s.scale = Vector2.ONE / float(c.get("density", 2)) * randf_range(0.8, 1.15)
		s.modulate = tint
		s.position = Vector2(randf() * span, randf_range(float(yr[0]), float(yr[1])))
		lane.node.add_child(s)
		lane.items.append({"spr": s, "v": randf_range(float(sp[0]), float(sp[1]))})
	lanes.append(lane)

func _make_lane(e: Dictionary, bg_root: Node2D) -> void:
	var lane := {"node": Node2D.new(), "parallax": float(e.get("parallax", 0.5)), "kind": str(e.type), "entry": e, "timer": randf_range(0.0, 3.0), "items": []}
	if lane.kind == "birds":
		lane.parallax = float(e.get("parallax", 0.1))
	elif lane.kind == "pedestrians":
		_strolling = WALKERS.duplicate()
		_strolling.shuffle()
		_strolling.resize(3)
	_insert_at_parallax(bg_root, lane.node, lane.parallax)
	var hz: Dictionary = meta.get("haze", {})
	if not hz.is_empty() and lane.kind in ["pedestrians", "traffic"] and not PerfDebug.off("haze"):
		var mat := ShaderMaterial.new()
		mat.shader = _shader(HAZE_SHADER)
		mat.set_shader_parameter("haze", Color(str(hz.get("color", "#c0a090"))))
		mat.set_shader_parameter("amount", clampf(float(hz.get("mid", 0.12)) + 0.08, 0.0, 0.5))
		lane.node.material = mat
		lane.node.use_parent_material = false
	vis.add_gate(lane.node, e)
	lanes.append(lane)

const WALKERS := ["towna", "townb", "townc", "townd", "ines", "otis", "sal", "hank", "marv", "pip", "rosa", "teddy"]

var _strolling: Array = WALKERS            # who walks by over there today
var _ahead: Array = []                     # what fetch() has loaded: held as long as this street is there

## Whoever passes by, the train and the birds: loaded while the screen is black, and not when they come. Over there in the distance walk
## three of the twelve today; those who pass on the pavement go along from street to street (World._load_room).
func fetch() -> void:
	for lane in lanes:
		var f := str(lane.entry.get("file", ""))
		match lane.kind:
			"pedestrians":
				for who in _strolling:
					_ahead.append(SpriteLib.character(who))
			"train": _ahead.append([_facing(f, 1.0), _facing(f, -1.0)])
			"birds": _ahead.append(_animal(lane.entry, "bird"))
	if _passers_on and not room.interior and _passers_here():
		for who in PASSERS:
			_ahead.append(SpriteLib.character(who))

func _spawn_lane_item(lane: Dictionary, cam_left: float, view_w: float) -> void:
	var e: Dictionary = lane.entry
	var p: float = lane.parallax
	var left := cam_left * p - 80.0
	var right := cam_left * p + view_w + 80.0
	var dir := 1 if randf() < 0.5 else -1
	var x := left if dir > 0 else right
	match lane.kind:
		"pedestrians":
			var sheet := SpriteLib.character(_strolling[randi() % _strolling.size()])
			if not sheet.get("v2", false):
				return
			var s := Sprite2D.new()
			s.texture = sheet.texture
			s.centered = false
			s.region_enabled = true
			var k := float(e.get("scale", 0.55)) * float(sheet.scale)
			s.scale = Vector2(k * dir, k)
			s.position = Vector2(x, float(e.get("y", 212)))
			lane.node.add_child(s)
			lane.items.append({"spr": s, "v": randf_range(16.0, 28.0) * dir, "sheet": sheet, "cycle": randf(), "kind": "walker", "scale": k})
		"traffic":
			var files: Array = e.get("files", [])
			if files.is_empty():
				return
			var seen := _facing(str(files[randi() % files.size()]), dir)
			var tex: Texture2D = seen[0]
			if tex == null:
				return
			var front: float = seen[2]
			var s2 := Sprite2D.new()
			var ck := 1.0 / float(e.get("density", 2))
			s2.texture = tex
			s2.centered = false
			s2.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height())
			s2.scale = Vector2(ck * float(seen[1]), ck)
			s2.position = Vector2(x - dir * tex.get_width() * ck * 0.5, float(e.get("y", 196)))
			lane.node.add_child(s2)
			if e.get("lights", false):
				var tw := float(tex.get_width())
				var th := float(tex.get_height())
				_attach_glow(s2, Vector2(tw * 0.46 * front, -th * 0.35), 26.0, Color(1.0, 0.92, 0.7), 0.5)
				_attach_glow(s2, Vector2(-tw * 0.47 * front, -th * 0.37), 14.0, Color(1.0, 0.2, 0.15), 0.45)
			lane.items.append({"spr": s2, "v": randf_range(60.0, 110.0) * dir, "kind": "car"})
		"train":
			var seen2 := _facing(str(e.get("file", "")), dir)
			var tex2: Texture2D = seen2[0]
			if tex2 == null:
				return
			var s3 := Sprite2D.new()
			s3.texture = tex2
			s3.centered = false
			s3.offset = Vector2(-tex2.get_width() / 2.0, -tex2.get_height())
			var tk := float(e.get("scale", 1.0)) / float(e.get("density", 2))
			s3.scale = Vector2(tk * float(seen2[1]), tk)
			s3.position = Vector2(x - dir * tex2.get_width() * tk * 0.5, float(e.get("y", 120)))
			lane.node.add_child(s3)
			lane.items.append({"spr": s3, "v": 130.0 * dir, "kind": "train"})
		"birds":
			var fresh := _animal(e, "bird")
			var bt: Texture2D = fresh.tex
			if bt == null:
				return
			var yr: Array = e.get("y", [20, 80])
			var y0 := randf_range(float(yr[0]), float(yr[1]))
			for i in randi_range(2, 5):
				var b := Sprite2D.new()
				b.texture = bt
				b.hframes = 4
				b.scale = Vector2(dir, 1) * randf_range(0.7, 1.0) / float(fresh.density)
				b.position = Vector2(x - dir * i * randf_range(8, 16), y0 + randf_range(-8, 8))
				b.modulate = Color(str(e.get("tint", "#ffffff"))) if fresh.new else Color(0.15, 0.12, 0.18, 0.75)
				lane.node.add_child(b)
				lane.items.append({"spr": b, "v": randf_range(36.0, 48.0) * dir, "kind": "bird", "ph": randf() * 4.0})

## A lane may cross places without ground (`gap`: [x0, x1] or a list of such pairs, a bridge or open water): how much of a
## walker shows at x. He fades over the last 12 units before the edge and comes back on the other side.
static func _ground_under(gap: Array, x: float) -> float:
	var a := 1.0
	for g in (gap if gap.is_empty() or gap[0] is Array else [gap]):
		a = minf(a, maxf(float(g[0]) - x, x - float(g[1])) / 12.0)
	return clampf(a, 0.0, 1.0)

## What drives or rolls to the left: a picture "<name>_l" drawn for that way (its lettering reads the right way round), else the
## usual one mirrored. [texture, sign of its x scale, side of its front in the picture]
func _facing(f: String, dir: float) -> Array:
	if dir < 0.0:
		var t := SpriteLib.tex(vis._path("%s_l.%s" % [f.get_basename(), f.get_extension()]))
		if t:
			return [t, 1.0, -1.0]
	return [SpriteLib.tex(vis._path(f)), dir, 1.0]

func _attach_glow(parent: Node2D, pos: Vector2, r: float, col: Color, en: float) -> void:
	var g := vis.new_glow(r)
	g.position = pos   # local texel space of the parent sprite
	g.scale /= parent.scale.abs()
	vis.paint_glow(g, col, en)
	parent.add_child(g)

# ------------------------------------------------------------------ windows
func _make_window(e: Dictionary) -> void:
	var r: Array = e.get("rect", [0, 0, 0, 0])
	var rect := Rect2(float(r[0]), float(r[1]), float(r[2]), float(r[3]))
	if rect.size.x < 4 or rect.size.y < 4:
		return
	var root := Control.new()
	root.position = rect.position
	root.size = rect.size
	root.clip_contents = true
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	base_front.add_child(root)
	vis.add_gate(root, e)
	# What stands before the window (before = [[x, y, radius], ..]: a clipped tree) stays free of the dark, and a figure passes behind it.
	var pane := PackedVector2Array([Vector2.ZERO, Vector2(rect.size.x, 0), rect.size, Vector2(0, rect.size.y)])
	var free_h := rect.size.y
	for b in e.get("before", []):
		var disc := PackedVector2Array()
		for i in 24:
			disc.append(Vector2(float(b[0]), float(b[1])) - rect.position + Vector2.from_angle(i * TAU / 24.0) * float(b[2]))
		var rest := Geometry2D.clip_polygons(pane, disc)
		if not rest.is_empty():
			pane = rest[0]
		free_h = minf(free_h, float(b[1]) - float(b[2]) - rect.position.y)
	# White, drawn once and then only tinted (_tint): a polygon whose colour changes is built anew by the engine, every frame.
	var light: CanvasItem
	if pane.size() == 4 and not e.has("before"):
		light = ColorRect.new()
		light.size = rect.size
		light.mouse_filter = Control.MOUSE_FILTER_IGNORE
	else:
		light = Polygon2D.new()
		light.polygon = pane
	light.color = Color.WHITE
	_tint(light, Color(0, 0, 0, 0))
	root.add_child(light)
	var sil: Sprite2D = null
	var stex := SpriteLib.tex("res://assets/bg2/_life/silhouette.png")
	if stex:
		sil = Sprite2D.new()
		sil.texture = stex
		sil.hframes = 6
		var k := rect.size.y * 0.9 / (stex.get_height())
		sil.scale = Vector2(k, k)
		sil.centered = false
		sil.offset = Vector2(-stex.get_width() / 12.0, -stex.get_height())
		sil.position = Vector2(-999, rect.size.y + 2)
		sil.modulate = Color(0.05, 0.03, 0.06, 0.55)
		var clip := Control.new()
		clip.size = Vector2(rect.size.x, free_h)
		clip.clip_contents = true
		clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		root.add_child(clip)
		clip.add_child(sil)
	var kind := str(e.get("kind", "home"))
	var lit := bool(e.get("lit", true))
	windows.append({"root": root, "light": light, "sil": sil, "kind": kind, "lit": lit, "on": lit,
		"timer": randf_range(4.0, 20.0), "sil_x": -999.0, "sil_v": 0.0, "w": rect.size.x, "h": rect.size.y, "ph": randf() * 10.0})

func _tint(light: CanvasItem, c: Color) -> void:
	light.visible = c.a > 0.004
	light.self_modulate = c

## Windows of the kind "same" (the white houses of Velvet Street) never do anything by themselves: from now on all of them go out
## and on again within the same second, every `every` seconds. 0 = never again: each of them has an evening of its own, as at home.
var same_every := 0.0
var same_from := 0.0
func start_same(every: float) -> void:
	same_every = every
	same_from = t
	for W in windows:
		if every <= 0.0 and W.kind == "same":
			W.kind = "home"

## `n` of the windows that switch together go their own way from now on, the ones nearest to `x` first (one lamp, one window).
func stray(n: int, x: float) -> void:
	var same: Array = windows.filter(func(W): return W.kind == "same" and W.root.visible)
	var far := func(W) -> float: return absf(W.root.position.x + W.w * 0.5 - x)
	same.sort_custom(func(a, b): return far.call(a) < far.call(b))
	for W in same.slice(0, n):
		W.kind = "home"

func _update_windows(dt: float) -> void:
	var out := same_every > 0.0 and fmod(t - same_from, same_every) < 0.5
	for W in windows:
		var light: CanvasItem = W.light
		if W.kind == "same":
			_tint(light, Color(0.06, 0.05, 0.12, 0.62) if out else Color(0, 0, 0, 0))
			continue
		if W.kind == "tv":
			var f := 0.5 + 0.5 * sin(t * 9.0 + W.ph) * sin(t * 3.3 + W.ph * 2.0)
			_tint(light, Color(0.45, 0.6, 1.0, 0.12 + 0.18 * f))
		W.timer -= dt
		if W.timer <= 0.0:
			W.timer = randf_range(6.0, 22.0)
			var roll := randf()
			if W.kind != "tv" and W.kind != "shop" and roll < 0.35:
				W.on = not W.on
			elif W.on and W.sil != null and W.sil_v == 0.0:
				var dir := 1.0 if randf() < 0.5 else -1.0
				W.sil_v = dir * randf_range(10.0, 18.0)
				W.sil_x = -20.0 if dir > 0 else W.w + 20.0
		if W.kind != "tv":
			var target := Color(0, 0, 0, 0)
			if W.on and not W.lit:
				target = Color(1.0, 0.8, 0.5, 0.32)
			elif not W.on and W.lit:
				target = Color(0.06, 0.05, 0.12, 0.62)
			_tint(light, light.self_modulate.lerp(target, clampf(dt * 3.0, 0.0, 1.0)))
		if W.sil != null and W.sil_v != 0.0:
			W.sil_x += W.sil_v * dt
			var s: Sprite2D = W.sil
			s.position.x = W.sil_x
			s.scale.x = absf(s.scale.y) * signf(W.sil_v)
			s.frame = int(t * 8.0) % 6
			if W.sil_x < -40.0 or W.sil_x > W.w + 40.0:
				W.sil_v = 0.0

# ------------------------------------------------------------------ sway, water, signs, shafts
## A holder right behind the picture of the room: what is in it shows through every opening, in front of everything distant.
func behind() -> Node2D:
	return _host({"parallax": 0.9999})

## Where a moving part lives: right on the back wall, in front of the fight, or on a distant layer (`parallax`).
func _host(e: Dictionary, fg_root: Node2D = null) -> Node2D:
	if e.get("front", false) and fg_root:
		return fg_root
	var par := float(e.get("parallax", 1.0))
	if par == 1.0:
		return base_front
	if not hosts.has(par):
		var n := Node2D.new()
		_insert_at_parallax(vis.bg_root_ref, n, par)
		hosts[par] = n
	return hosts[par]

## Sprites for one moving part: one, or on a distant layer that repeats every `repeat` units as many as the room can show. A part wider
## than one picture may be comes in `pieces` (<name>_0.webp, <name>_1.webp ..), which stand side by side and turn about the same point.
const PIECE := 2046
func _part(e: Dictionary, fg_root: Node2D = null) -> Array:
	var out := []
	var tex := SpriteLib.tex(vis._path(str(e.get("file", ""))))
	if tex == null:
		return out
	var d := float(e.get("density", 2))
	var every := float(e.get("repeat", 0.0))
	var n := 1
	if every > 0.0:
		n = int(ceilf((float(room.width) * float(e.get("parallax", 1.0)) + 900.0) / every)) + 1
	var pieces := int(e.get("pieces", 1))
	for i in n * pieces:
		var k := i % pieces
		var s := Sprite2D.new()
		s.texture = tex if k == 0 else SpriteLib.tex(vis._path(str(e.file).replace("_0.webp", "_%d.webp" % k)))
		s.centered = false
		if e.has("pivot"):
			s.offset = -Vector2(float(e.pivot[0]), float(e.pivot[1]))
		s.offset.x += k * PIECE
		s.scale = Vector2.ONE / d
		@warning_ignore("integer_division")
		s.position = Vector2(float(e.get("x", 0)) + (i / pieces) * every, float(e.get("y", 0)))
		s.z_index = int(e.get("z", 0))
		_host(e, fg_root).add_child(s)
		vis.add_gate(s, e)
		out.append(s)
	return out

func _make_sway(e: Dictionary, fg_root: Node2D) -> void:
	var ph := randf() * TAU
	for s in _part(e, fg_root):
		if not e.has("pivot"):
			s.offset = Vector2(-s.texture.get_width() / 2.0, 0)
		sways.append({"spr": s, "amp": deg_to_rad(float(e.get("amp", 3.0))), "speed": float(e.get("speed", 1.0)), "ph": ph})

# ------------------------------------------------------------------ lamps that go out, drawn animations, wheels, boats
## The picture shows the wall with this lamp out; it is faded in over the lit base whenever the lamp fails. Where the story
## changes something under it, the picture only says how much light is left ("dim": true), and multiplies what is there.
## buzz: a tube that stutters now and then (every = [a, b] seconds) / blink: a sign (period, duty, phase) / chase: bulbs
## running round a sign (step of steps, period) / slow: somebody switches a light (every) / tv: a television in a dark room.
func _make_flicker(e: Dictionary) -> void:
	var pattern := str(e.get("pattern", "buzz"))
	var every: Array = e.get("every", [25.0, 70.0] if pattern == "slow" else [6.0, 20.0])
	for s in _part(e):
		var mat: ShaderMaterial = null
		if e.get("dim", false):
			mat = ShaderMaterial.new()
			mat.shader = _shader(DIM_SHADER)
			mat.set_shader_parameter("amount", 0.0)
			s.material = mat
		else:
			s.modulate.a = 0.0
		patches.append({"spr": s, "mat": mat, "pattern": pattern, "name": str(e.get("name", "")), "a": 0.0, "off": false,
			"every": every, "timer": randf_range(float(every[0]) * 0.3, float(every[1])), "burst": 0.0, "next": 0.0,
			"period": float(e.get("period", 2.4)), "duty": float(e.get("duty", 0.7)), "phase": float(e.get("phase", 0.0)),
			"step": int(e.get("step", 0)), "steps": maxi(1, int(e.get("steps", 1))), "ph": randf() * 10.0})

## How bright the lamp of the flicker entry called `n` is right now, for the glow that belongs to it.
func lamp(n: String) -> float:
	return float(lamps.get(n, 1.0))

func _update_patches(dt: float) -> void:
	var calm := Settings.flash <= 0.0        # flashing turned off in the settings: signs cross-fade slowly, nothing stutters
	for P in patches:
		var target := 0.0
		var rate := 30.0
		match P.pattern:
			"blink":
				var per := maxf(P.period, 4.0) if calm else float(P.period)
				target = 0.0 if fposmod(t / per + P.phase, 1.0) < P.duty else 1.0
				rate = 1.5 if calm else 18.0
			"chase":
				if not calm:
					target = 1.0 if int(fposmod(t / P.period, 1.0) * P.steps) % int(P.steps) == P.step else 0.0
			"slow":
				P.timer -= dt
				if P.timer <= 0.0:
					P.off = not P.off
					P.timer = randf_range(float(P.every[0]), float(P.every[1]))
				target = 1.0 if P.off else 0.0
				rate = 6.0
			"tv":
				target = 0.35 if calm else clampf(0.4 + 0.3 * sin(t * 5.1 + P.ph) * sin(t * 1.7 + P.ph * 2.0) + (0.25 if fmod(t * 0.6 + P.ph, 1.0) < 0.12 else 0.0), 0.0, 0.9)
				rate = 7.0
			_:
				if not calm:
					P.timer -= dt
					if P.timer <= 0.0:
						P.timer = randf_range(float(P.every[0]), float(P.every[1]))
						P.burst = randf_range(0.2, 0.7) if randf() < 0.75 else randf_range(0.9, 1.8)
					if P.burst > 0.0:
						P.burst -= dt
						P.next -= dt
						if P.next <= 0.0:
							P.off = not P.off
							P.next = randf_range(0.03, 0.12) if P.off else randf_range(0.02, 0.22)
						target = (0.9 if P.off else 0.1) if P.burst > 0.0 else 0.0
		var was: float = P.a
		P.a = move_toward(was, target, rate * dt)
		if P.mat == null:
			(P.spr as Sprite2D).modulate.a = P.a
		elif P.a != was:
			(P.mat as ShaderMaterial).set_shader_parameter("amount", P.a)
		if P.name != "":
			lamps[P.name] = 1.0 - float(P.a)

func _make_reel(e: Dictionary) -> void:
	var cell: Array = e.get("cell", [0, 0])
	var n := maxi(1, int(e.get("frames", 1)))
	var order: Array = range(n)
	if str(e.get("mode", "loop")) == "pingpong":
		for i in range(n - 2, 0, -1):
			order.append(i)
	var wait: Array = e.get("wait", [])
	var start := 0.0 if e.get("sync", false) else randf()
	for s in _part(e):
		s.region_enabled = true
		reels.append({"spr": s, "cw": float(cell[0]), "ch": float(cell[1]), "cols": maxi(1, int(e.get("cols", 1))), "order": order,
			"fps": float(e.get("fps", 6.0)), "wait": wait, "t": start * order.size(), "at": -1, "runs": 0,
			"pause": randf_range(0.0, float(wait[1])) if wait.size() == 2 else 0.0, "again": maxi(1, int(e.get("runs", 1))),
			"name": str(e.get("name", "")), "acts": e.get("acts", {}), "act": "", "then": ""})
		if e.has("acts"):
			_act(reels.back(), str(e.get("act", e.acts.keys()[0])))

## A strip that can do several things (`acts` in the set: {"sit": [0, 2, 3], "clap": [2, 6, 8]} = its first picture, the one after its last,
## pictures per second) does this one from now on. `then`: it does it once and goes on with that one. Asked again for what it does already
## it goes on undisturbed. False: this room has no such strip.
func play(id: String, act: String, then: String = "") -> bool:
	var found := false
	for R in reels:
		if R.name == id and R.acts.has(act):
			found = true
			if R.act != act:
				_act(R, act)
			R.then = then if R.acts.has(then) else ""
	return found

func _act(R: Dictionary, act: String) -> void:
	var a: Array = R.acts[act]
	R.act = act
	R.then = ""
	R.order = range(int(a[0]), int(a[1]))
	if a.size() > 2:
		R.fps = float(a[2])
	R.wait = []
	R.pause = 0.0
	R.t = 0.0

func _update_reels(dt: float) -> void:
	for R in reels:
		var i := 0
		if R.pause > 0.0:
			R.pause -= dt
			R.t = 0.0
		else:
			R.t += dt * R.fps
			var n: int = R.order.size()
			if R.t >= n and R.then != "":
				_act(R, R.then)
				n = R.order.size()
			elif R.t >= n:
				R.t = fmod(R.t, float(n))
				R.runs += 1
				if R.wait.size() == 2 and R.runs >= R.again:
					R.runs = 0
					R.pause = randf_range(float(R.wait[0]), float(R.wait[1]))
			i = R.order[int(R.t) % n]
		if i != R.at:
			R.at = i
			var s: Sprite2D = R.spr
			s.region_rect = Rect2((i % int(R.cols)) * R.cw, (i / int(R.cols)) * R.ch, R.cw, R.ch)

## Wheels and fans. The picture was taken from slightly above, so a wheel facing us is a little flat (`squash`): it is
## stretched round, turned, and flattened again. `copies`: the picture is one slice of the wheel, used that many times
## around (a big wheel does not fit into one picture). `name`: the story can change its speed with set_spin().
## `hang`: one thing or a list of things that travel on the rim and stay upright, see _make_gondolas().
func _make_spin(e: Dictionary) -> void:
	var q := float(e.get("squash", 1.0))
	for s in _part(e):
		var axle := Node2D.new()
		axle.position = s.position
		axle.scale = Vector2(1.0, q)
		s.get_parent().add_child(axle)
		s.reparent(axle, false)
		s.position = Vector2.ZERO
		s.scale.y /= q
		for i in range(1, int(e.get("copies", 1))):
			var c := Sprite2D.new()
			c.texture = s.texture
			c.centered = false
			c.offset = s.offset
			c.rotation = TAU * i / int(e.copies)
			s.add_child(c)
		var sp := deg_to_rad(float(e.get("speed", 20.0)))
		spins.append({"name": str(e.get("name", "")), "spr": s, "speed": sp, "want": sp, "acc": 0.0})
		s.rotation = deg_to_rad(float(e.get("turn", 0.0)))
		if e.has("hang"):
			for h in (e.hang if e.hang is Array else [e.hang]):
				_make_gondolas(h, axle, s, q)

## Lets a wheel of that name run up or down to a new speed (degrees per second, negative = the other way round).
func set_spin(wheel: String, speed: float, secs: float = 1.5) -> void:
	for S in spins:
		if S.name == wheel:
			S.want = deg_to_rad(speed)
			S.acc = absf(S.want - S.speed) / maxf(secs, 0.01)

## How far that wheel has turned (radians), for things that travel with it.
func spin_angle(wheel: String) -> float:
	for S in spins:
		if S.name == wheel and is_instance_valid(S.spr):
			return (S.spr as Sprite2D).rotation
	return 0.0

## Things on the rim: {files, count, r, density, pivot [px], phase, swing (radians)}. Gondolas only hang there. The horses of a
## carousel need more: `ring` true sorts them (the far half behind the middle, darker by `shade`), narrows those that
## run towards us or away (to `edge` of their width), and turns round those that run the other way; `bob` = [units, secs]
## moves them up and down; `skip` = places that stay empty; `z_near` and `z_far` say in front of which other parts of the
## ride (their `z`) they run: outer ring 4 and 0, inner ring 3 and 1, the mirrors in the middle 2, the canopy 4 after them.
## `right` = {file, pivot}: the picture for the half that runs to the right and is not mirrored, so that a name plate reads there too.
func _make_gondolas(h: Dictionary, axle: Node2D, wheel: Sprite2D, q: float) -> void:
	var files: Array = h.get("files", [])
	var n := int(h.get("count", 8))
	var bob: Array = h.get("bob", [0, 2])
	for i in n:
		if float(i) in h.get("skip", []) or i in h.get("skip", []):
			continue
		var tex := SpriteLib.tex(vis._path(str(files[i % files.size()]))) if not files.is_empty() else null
		if tex == null:
			return
		var s := Sprite2D.new()
		s.texture = tex
		s.centered = false
		var pv: Array = h.get("pivot", [tex.get_width() / 2.0, 0])
		s.offset = -Vector2(float(pv[0]), float(pv[1]))
		s.scale = Vector2.ONE / float(h.get("density", 2))
		s.scale.y /= q
		axle.add_child(s)
		vis.add_gate(s, h)
		var ring: bool = h.get("ring", false)
		drifts.append({"spr": s, "wheel": wheel, "r": float(h.get("r", 60.0)), "at": TAU * i / n + deg_to_rad(float(h.get("phase", 0.0))),
			"ph": randf() * TAU, "swing": float(h.get("swing", 0.0 if ring else 0.06)), "ring": ring, "sx": s.scale.x, "q": q,
			"edge": float(h.get("edge", 0.45)), "shade": float(h.get("shade", 0.6)), "bob": float(bob[0]), "bobt": maxf(0.1, float(bob[1])),
			"i": i, "z_near": int(h.get("z_near", 4)), "z_far": int(h.get("z_far", 0))})
		if h.has("right"):
			var other := SpriteLib.tex(vis._path(str(h.right.file)))
			if other:
				drifts[-1].sides = {true: [other, -Vector2(float(h.right.pivot[0]), float(h.right.pivot[1]))], false: [tex, s.offset]}

## Boats, blimps, balloons: to = [dx, dy] and period (there and back) or speed with mode "pass" (across, then wait = [a, b]
## seconds out of sight); bob = [units, seconds, degrees] on top of it. phase = 0..1 of the way at the start (default: anywhere):
## things of the same speed and the same fixed wait keep their distance, like goods on a belt.
func _make_drift(e: Dictionary) -> void:
	var to: Array = e.get("to", [0, 0])
	var bob: Array = e.get("bob", [0, 4, 0])
	var wait: Array = e.get("wait", [4, 12])
	var ph := float(e.get("phase", randf()))
	for s in _part(e):
		drifts.append({"spr": s, "home": s.position, "to": Vector2(float(to[0]), float(to[1])), "pass": str(e.get("mode", "swing")) == "pass",
			"period": maxf(0.1, float(e.get("period", 10.0))), "speed": float(e.get("speed", 12.0)), "bob": float(bob[0]), "bobt": maxf(0.1, float(bob[1])),
			"tilt": deg_to_rad(float(bob[2])), "ph": ph * TAU, "k": ph, "pause": 0.0, "wait": wait, "scale0": s.scale})

func wheel_speed(w: Sprite2D) -> float:
	for S in spins:
		if S.spr == w:
			return S.speed
	return 0.0

func _update_drifts(dt: float) -> void:
	for S in spins:
		if S.speed != S.want:
			S.speed = move_toward(S.speed, S.want, S.acc * dt)
		(S.spr as Sprite2D).rotation = fposmod((S.spr as Sprite2D).rotation + S.speed * dt, TAU)
	for D in drifts:
		var s: Sprite2D = D.spr
		if D.has("wheel"):
			var a: float = D.at + (D.wheel as Sprite2D).rotation
			s.position = Vector2(cos(a), sin(a)) * D.r
			s.rotation = D.swing * sin(t * 1.3 + D.ph)
			if D.ring:
				var near := sin(a)
				var way := -near * (1.0 if wheel_speed(D.wheel) >= 0.0 else -1.0)
				s.position.y += D.bob * sin(t * TAU / D.bobt + D.i * 2.4) / D.q
				s.scale.x = D.sx * lerpf(D.edge, 1.0, absf(near)) * (1.0 if way >= 0.0 else -1.0)
				if D.has("sides") and s.texture != D.sides[way >= 0.0][0]:
					s.texture = D.sides[way >= 0.0][0]
					s.offset = D.sides[way >= 0.0][1]
				var c := lerpf(D.shade, 1.0, near * 0.5 + 0.5)
				s.self_modulate = Color(c, c, c)
				var z: int = D.z_near if near > 0.0 else D.z_far
				if s.z_index != z:
					s.z_index = z
			continue
		var p: Vector2 = D.home
		if D.pass:
			if D.pause > 0.0:
				D.pause -= dt
				s.modulate.a = 0.0
				continue
			var dist := maxf((D.to as Vector2).length(), 1.0)
			D.k += D.speed * dt / dist
			if D.k >= 1.0:
				D.k = 0.0
				D.pause = randf_range(float(D.wait[0]), float(D.wait[1]))
			p += D.to * D.k
			s.modulate.a = clampf(minf(D.k, 1.0 - D.k) * dist / 24.0, 0.0, 1.0)
		else:
			p += D.to * (0.5 - 0.5 * cos(t * TAU / D.period + D.ph))
		p.y += D.bob * sin(t * TAU / D.bobt + D.ph)
		s.position = p
		s.rotation = D.tilt * sin(t * TAU / (D.bobt * 1.37) + D.ph)

static var _noise_tex: NoiseTexture2D
func _make_water(e: Dictionary) -> void:
	var r: Array = e.get("rect", [0, 0, 0, 0])
	if _noise_tex == null:
		var n := FastNoiseLite.new()
		n.seed = 7
		n.frequency = 0.03
		_noise_tex = NoiseTexture2D.new()
		_noise_tex.noise = n
		_noise_tex.seamless = true
		_noise_tex.width = 256
		_noise_tex.height = 256
	var c := ColorRect.new()
	c.position = Vector2(float(r[0]), float(r[1]))
	c.size = Vector2(float(r[2]), float(r[3]))
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = _shader(WATER_SHADER)
	mat.set_shader_parameter("noise_tex", _noise_tex)
	mat.set_shader_parameter("tint", Color(str(e.get("tint", "#bfe6f0"))))
	mat.set_shader_parameter("alpha", clampf(float(e.get("alpha", 0.35)), 0.0, 0.6))
	mat.set_shader_parameter("speed", float(e.get("speed", 12)) / 600.0)
	mat.set_shader_parameter("scale", Vector2(c.size.x / 160.0, maxf(1.0, c.size.y / 40.0)))
	if e.has("mask"):
		mat.set_shader_parameter("mask", SpriteLib.tex(vis._path(str(e.mask))))
	c.material = mat
	_host(e).add_child(c)                 # a sea that belongs to a distant layer glints behind the room (`parallax` a little under 1)
	vis.add_gate(c, e)
	shaders_t.append(mat)

func _make_sign(e: Dictionary) -> void:
	if not full:
		return
	if sign_root == null:
		sign_root = Node2D.new()
		base_front.add_child(sign_root)
		var bb := BackBufferCopy.new()
		bb.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
		sign_root.add_child(bb)
	var r: Array = e.get("rect", [0, 0, 0, 0])
	var c := ColorRect.new()
	c.position = Vector2(float(r[0]), float(r[1]))
	c.size = Vector2(float(r[2]), float(r[3]))
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = _shader(SIGN_SHADER)
	mat.set_shader_parameter("col", Color(str(e.get("color", "#ff4fa8"))))
	mat.set_shader_parameter("pattern", {"chase": 0, "blink": 1, "buzz": 2}.get(str(e.get("pattern", "chase")), 0))
	mat.set_shader_parameter("energy", 0.55 if Settings.flash > 0.0 else 0.3)
	c.material = mat
	sign_root.add_child(c)
	vis.add_gate(c, e)
	shaders_t.append(mat)

func _make_shaft(e: Dictionary) -> void:
	var tex := SpriteLib.tex("res://assets/fx2/light_cone.png")
	if tex == null:
		return
	var s := Sprite2D.new()
	s.texture = tex
	s.material = RoomVisuals.add_material()
	s.centered = false
	s.offset = Vector2(-tex.get_width() / 2.0, 0)
	s.position = Vector2(float(e.get("x", 0)), float(e.get("y", 0)))
	s.scale = Vector2(float(e.get("w", 90)) / tex.get_width(), float(e.get("h", 240)) / tex.get_height())
	s.rotation = deg_to_rad(float(e.get("angle", 0)))
	var col := Color(str(e.get("color", "#ffe0b0")))
	var en := clampf(float(e.get("energy", 0.18)), 0.0, 0.3)
	s.modulate = Color(col.r, col.g, col.b, en)
	if vis.glow_front_ref:
		vis.glow_front_ref.add_child(s)
	else:
		base_front.add_child(s)
	vis.add_gate(s, e)
	shafts.append({"spr": s, "base": en, "ph": randf() * 10.0})
	vis._make_ambient({"type": "dust_motes", "x": float(e.get("x", 0)), "y": float(e.get("y", 0)) + float(e.get("h", 240)) * 0.5,
		"w": float(e.get("w", 90)) * 0.8, "h": float(e.get("h", 240)) * 0.8, "rate": 0.6}, base_front, base_front)

# ------------------------------------------------------------------ pigeons
## Animals: pigeon = 8 frames (2 standing, 2 pecking, 4 flying), bird = 4 frames flying; "file" names another animal with the
## same frames (gulls at the harbour).
func _animal(e: Dictionary, kind: String) -> Dictionary:
	return {"tex": SpriteLib.tex(vis._path(str(e.get("file", "../_life/%s2.webp" % kind)))), "density": float(e.get("density", 3)), "new": true}

func _make_pigeons(e: Dictionary) -> void:
	var animal := _animal(e, "pigeon")
	var tex: Texture2D = animal.tex
	if tex == null:
		return
	var perch := Node2D.new()
	base_front.add_child(perch)
	vis.add_gate(perch, e)
	var flock := {"x": float(e.get("x", 0)), "y": float(e.get("y", 300)), "birds": [], "away": 0.0}
	for i in int(e.get("count", 4)):
		var s := Sprite2D.new()
		s.texture = tex
		s.hframes = 8
		s.centered = false
		s.offset = Vector2(-tex.get_width() / 16.0, -tex.get_height())
		s.scale = Vector2(1 if randf() < 0.5 else -1, 1) / float(animal.density)
		if animal.new:
			s.modulate = Color(str(e.get("tint", "#ffffff"))).darkened(randf() * 0.18)
		var home := Vector2(flock.x + randf_range(-22, 22), flock.y + randf_range(-6, 6))
		s.position = home
		perch.add_child(s)
		flock.birds.append({"spr": s, "home": home, "vel": Vector2.ZERO, "flying": false, "t": randf() * 3.0})
	pigeons.append(flock)

func _update_pigeons(dt: float) -> void:
	var p: Node2D = room.player if room.get("player") else null
	for F in pigeons:
		var near := p != null and p.position.distance_to(Vector2(F.x, F.y)) < 60.0
		if not F.get("scattered", false) and near:
			F.scattered = true
			F.away = randf_range(18.0, 35.0)
			for B in F.birds:
				var s0: Sprite2D = B.spr
				B.flying = true
				var away_dir := signf(s0.position.x - p.position.x)
				if away_dir == 0.0:
					away_dir = 1.0
				B.vel = Vector2(away_dir * randf_range(50, 90), randf_range(-90, -60))
				s0.scale.x = absf(s0.scale.x) * away_dir
		elif F.get("scattered", false):
			F.away -= dt
			if F.away <= 0.0 and not near:
				F.scattered = false
				for B in F.birds:
					B.flying = false
					(B.spr as Sprite2D).position = B.home
					(B.spr as Sprite2D).modulate.a = 1.0
		for B in F.birds:
			var s: Sprite2D = B.spr
			if B.flying:
				s.position += B.vel * dt
				B.vel.y -= 10.0 * dt
				s.frame = 4 + int(t * 14.0 + B.t) % 4
				s.modulate.a = maxf(0.0, s.modulate.a - dt * 0.4)
			else:
				B.t += dt
				s.frame = (2 + int(B.t * 3.0) % 2) if fmod(B.t, 5.0) > 3.6 else int(B.t * 1.5) % 2

# ------------------------------------------------------------------ per frame
func update(cam_left: float, view_w: float, dt: float) -> void:
	t += dt
	for m in shaders_t:
		(m as ShaderMaterial).set_shader_parameter("t", t)
	for L in lanes:
		var node: Node2D = L.node
		node.position.x = cam_left * (1.0 - float(L.parallax))
		var lo := cam_left * float(L.parallax) - 160.0
		var hi := cam_left * float(L.parallax) + view_w + 160.0
		if L.kind == "clouds":
			var span := view_w * 2.0 + 400.0
			for it in L.items:
				var s: Sprite2D = it.spr
				s.position.x += float(it.v) * dt
				if s.position.x > hi + 200.0:
					s.position.x -= span
				elif s.position.x < lo - 200.0:
					s.position.x += span
			continue
		var e: Dictionary = L.entry
		L.timer -= dt
		if L.timer <= 0.0:
			if L.kind == "train":
				var iv: Array = e.get("interval", [25, 45])
				L.timer = randf_range(float(iv[0]), float(iv[1]))
			else:
				L.timer = -log(maxf(randf(), 0.001)) / maxf(float(e.get("rate", 0.1)), 0.01)
			_spawn_lane_item(L, cam_left, view_w)
		for it in L.items.duplicate():
			var s2: Sprite2D = it.spr
			if not is_instance_valid(s2):
				L.items.erase(it)
				continue
			s2.position.x += float(it.v) * dt
			if e.has("gap"):
				s2.modulate.a = _ground_under(e.gap, s2.position.x)
			match it.kind:
				"walker":
					var sheet: Dictionary = it.sheet
					var ad := SpriteLib.anim_def(sheet, "walk")
					var fr: PackedInt32Array = ad.frames
					if fr.size() > 0:
						var stride := maxf(float(ad.get("stride", 36.0)) * float(it.scale) / float(sheet.scale), 6.0)
						it.cycle = fposmod(float(it.cycle) + absf(float(it.v)) * dt / stride, 1.0)
						var f := int(fr[int(float(it.cycle) * fr.size()) % fr.size()])
						s2.region_rect = sheet.rects[f]
						s2.offset = sheet.offs[f]
				"bird":
					it.ph = float(it.ph) + dt
					s2.frame = int(float(it.ph) * 10.0) % 4
			if s2.position.x < lo - 300.0 or s2.position.x > hi + 300.0:
				s2.queue_free()
				L.items.erase(it)
	for par in hosts:
		(hosts[par] as Node2D).position.x = cam_left * (1.0 - float(par))
	_update_windows(dt)
	_update_patches(dt)
	_update_reels(dt)
	_update_drifts(dt)
	for S in sways:
		(S.spr as Sprite2D).rotation = S.amp * sin(t * S.speed + S.ph) + S.amp * 0.3 * sin(t * S.speed * 2.3 + S.ph)
	for SH in shafts:
		var s3: Sprite2D = SH.spr
		s3.modulate.a = float(SH.base) * (0.85 + 0.15 * sin(t * 0.5 + SH.ph))
	_update_pigeons(dt)
	_update_passersby(dt)

## Townsfolk strolling along the back of the sidewalk when the street is quiet (neighbourhood districts only).
## Streets with strollers: whole districts, and single rooms whose data says when ("passers": "a4_lights_done").
func _passers_here() -> bool:
	var own: Variant = Content.room(room.room_id).get("passers")
	return GameState.check(str(own)) if own != null else str(room.district) in PASS_DISTRICTS

func _update_passersby(dt: float) -> void:
	passers = passers.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion())
	if not _passers_on or room.interior or not _passers_here() or room.cutscene or room.boss_active or room.combat_active():
		return
	if room.player == null or Story.busy:
		return
	# People stay indoors while a gang runs the district and come back out once its boss is beaten.
	var calm: bool = GameState.district_calm(str(room.district)) != ""
	var home: bool = str(room.district) == "old_quarter"
	var cap := 1
	if calm:
		cap = (4 if home else 3) if full else 2
	elif home:
		cap = 0
	pass_timer -= dt
	if pass_timer > 0.0 or passers.size() >= cap:
		return
	pass_timer = randf_range(4.0, 9.0) if calm else randf_range(14.0, 26.0)
	var dir := 1 if randf() < 0.5 else -1
	var x: float = room.cam_left() - 30.0 if dir > 0 else room.cam_right() + 30.0
	x = clampf(x, 16.0, room.width - 16.0)
	var y: float = room.walk_top + randf_range(3.0, 16.0)
	# nobody who is in the picture already: two of the same look like a copying error
	var seen: Array = room.npcs.filter(func(o): return is_instance_valid(o) and room.on_screen(o, -40.0)).map(func(o): return o.char_id)
	var others := PASSERS.filter(func(k): return not k in seen)
	if others.is_empty():
		return
	var who: String = others[randi() % others.size()]
	var n: NPC = room.spawn_npc("passerby", who, Vector2(x, y), {"mode": "pass", "talk": false, "facing": dir})
	n.pass_dir = dir
	n.walk_speed = randf_range(34.0, 46.0)
	passers.append(n)
