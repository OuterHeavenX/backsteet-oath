class_name LampCity
extends Control
## Bellwether by night (docs/AFTER_HOURS.md): the city map in the dark, and around every lamp that burns the same map with its
## lights on. `lamps` are places in texels of ui2/map_night.png; the control keeps the picture's shape and fills its width.
##
##   city.show_lamps([Vector2(196, 222), ..])       these burn
##   city.light(Vector2(330, 304))                  one more: it flickers, then it stays
##   city.at(Vector2(330, 304))                     where that is on this control

const SIZE := Vector2(960, 520)      # of the picture
const STEP := 4                      # one point of the mask is so many texels wide
const REACH := 46.0                  # as far as a lamp shines, in texels
const SHADER := """shader_type canvas_item;
uniform sampler2D lit : filter_linear;
uniform sampler2D mask : filter_linear;
uniform sampler2D fresh : filter_linear;
uniform float k = 0.0;
void fragment() {
	vec3 night = texture(TEXTURE, UV).rgb;
	vec3 day = texture(lit, UV).rgb;
	float m = max(texture(mask, UV).r, texture(fresh, UV).r * k);
	COLOR = vec4(mix(night, day, smoothstep(0.02, 0.62, m)), 1.0);
}
"""
static var _shader: Shader

var burning: Array = []              # Vector2, texels
var pic: TextureRect
var _mask: Image
var _fresh: Image
var _mask_tex: ImageTexture
var _fresh_tex: ImageTexture
var _tw: Tween

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	var sz := Vector2i(SIZE) / STEP
	_mask = Image.create(sz.x, sz.y, false, Image.FORMAT_L8)
	_fresh = Image.create(sz.x, sz.y, false, Image.FORMAT_L8)
	_mask_tex = ImageTexture.create_from_image(_mask)
	_fresh_tex = ImageTexture.create_from_image(_fresh)
	pic = TextureRect.new()
	pic.texture = SpriteLib.ui2("map_night")
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_SCALE
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("lit", SpriteLib.ui2("map_lit"))
	m.set_shader_parameter("mask", _mask_tex)
	m.set_shader_parameter("fresh", _fresh_tex)
	pic.material = m
	add_child(pic)

func _get_minimum_size() -> Vector2:
	return Vector2(0, 0)

## Where a place of the picture lies on this control.
func at(texel: Vector2) -> Vector2:
	return texel / SIZE * size

func texel(p: Vector2) -> Vector2:
	return p / size * SIZE

func show_lamps(list: Array) -> void:
	burning = list.duplicate()
	_mask.fill(Color.BLACK)
	for p in burning:
		_stamp(_mask, p)
	_mask_tex.update(_mask)
	_set_k(0.0)

## One more lamp: two false starts, then it burns.
func light(p: Vector2) -> void:
	if _tw and _tw.is_running():
		_tw.kill()
		show_lamps(burning)
	_fresh.fill(Color.BLACK)
	_stamp(_fresh, p)
	_fresh_tex.update(_fresh)
	burning.append(p)
	_tw = create_tween()
	for step in [[1.0, 0.8]] if Settings.steady() else [[0.75, 0.06], [0.1, 0.10], [0.0, 0.16], [0.9, 0.05], [0.25, 0.09], [1.0, 0.35]]:
		_tw.tween_method(_set_k, _k, step[0], step[1])
		_k = step[0]
	_tw.tween_callback(func(): show_lamps(burning))

var _k := 0.0
func _set_k(v: float) -> void:
	(pic.material as ShaderMaterial).set_shader_parameter("k", v)
	_k = v

static func _stamp(im: Image, p: Vector2) -> void:
	var c := p / STEP
	var r := REACH / STEP
	for y in range(maxi(0, int(c.y - r)), mini(im.get_height(), int(c.y + r) + 1)):
		for x in range(maxi(0, int(c.x - r)), mini(im.get_width(), int(c.x + r) + 1)):
			var d := Vector2(x + 0.5, y + 0.5).distance_to(c) / r
			if d < 1.0:
				var v := (1.0 - d * d) * (1.0 - d * d)
				im.set_pixel(x, y, Color(minf(1.0, im.get_pixel(x, y).r + v), 0, 0))
