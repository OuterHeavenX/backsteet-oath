class_name LongShadow
extends Sprite2D
## The shadow somebody throws when the sun stands at the far end of the street: flat on the ground, away from the sun,
## twenty times as long as they are. LongShadow.cast(room, who) lays one down. It goes where they go, does what they do,
## and is gone when they are. Two of them become one when a couple's picture stands in for the two (Room.pair_start).

const SHADER := """shader_type canvas_item;
uniform float alpha = 0.3;
uniform float tall = 106.0;
uniform float near = 1.0;       // how wide it is at the feet, 1 = as wide as at the head
uniform vec4 cell;              // the piece of the sheet, in UV; the middle of the figure is the middle of it
uniform float fade = 0.55;      // what is left of the darkness at the head
varying float far;
void vertex() {
	far = clamp(-VERTEX.y / tall, 0.0, 1.0);
}
void fragment() {
	float x = ((UV.x - cell.x) / cell.z - 0.5) / mix(near, 1.0, far) + 0.5;
	float a = 0.0;
	if (abs(x - 0.5) < 0.5) {
		vec2 p = vec2(cell.x + x * cell.z, UV.y);
		a = texture(TEXTURE, p).a;
		if (near < 1.0) {       // the bodies are one dark thing, without the small gaps between their arms
			vec2 g = TEXTURE_PIXEL_SIZE * 5.0 * (1.0 - smoothstep(0.35, 0.6, far));
			a = max(a, max(max(texture(TEXTURE, p + vec2(g.x, 0.0)).a, texture(TEXTURE, p - vec2(g.x, 0.0)).a), max(texture(TEXTURE, p + vec2(0.0, g.y)).a, texture(TEXTURE, p - vec2(0.0, g.y)).a)));
		}
	}
	COLOR = vec4(0.06, 0.03, 0.10, a * alpha * mix(1.0, fade, far));
}
"""
static var _shader: Shader

var who: Actor
var reach := 930.0          # from the feet to the head, along the street
var slope := 20.0           # how much nearer to us the head lies than the feet
var depth := 0.55           # what is left of the figure's width when it lies on the ground
var strength := 0.34
var near := 1.0             # the feet end, as a part of that width: a wide head on a shadow that begins under its owner
var fade := 0.55
var _a := 0.0
var _tall := 0.0

static func cast(room: Node, a: Actor, tilt: float = 20.0, at_once: bool = true) -> LongShadow:
	var s := LongShadow.new()
	s.who = a
	s.slope = tilt
	s._a = s.strength if at_once else 0.0
	room.bg_root.add_child(s)
	s._process(0.0)
	return s

func _init() -> void:
	centered = false
	region_enabled = true
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
	var m := ShaderMaterial.new()
	m.shader = _shader
	material = m

func _process(dt: float) -> void:
	if not is_instance_valid(who) or who.is_queued_for_deletion():
		queue_free()
		return
	var b := who.body
	texture = b.texture
	region_rect = b.region_rect
	offset = b.offset
	# measured from the feet to the highest point of the drawing, so that whoever sits throws as long a shadow
	var top := maxf(-b.offset.y, 20.0)
	_tall = top if _tall == 0.0 else lerpf(_tall, top, minf(dt * 3.0, 1.0))
	transform = Transform2D(Vector2(0.0, b.scale.x * depth * float(who.vis_facing)), Vector2(-reach / _tall, -slope / _tall), who.position)
	_a = move_toward(_a, strength if who.visible else 0.0, dt * strength * 1.4)
	var m := material as ShaderMaterial
	m.set_shader_parameter("alpha", _a)
	m.set_shader_parameter("tall", _tall)
	m.set_shader_parameter("near", near)
	m.set_shader_parameter("fade", fade)
	if texture:
		var full := texture.get_size()
		m.set_shader_parameter("cell", Vector4(region_rect.position.x / full.x, region_rect.position.y / full.y, region_rect.size.x / full.x, region_rect.size.y / full.y))
