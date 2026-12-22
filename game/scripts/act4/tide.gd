extends Node2D
## The sea under the boards: encounters.json, "machines", kind "push" (rects = [x0, x1, y0, y1]). Every `every` ticks a foam
## line comes up the beach, and `warn` ticks later the water carries everybody on that part of the sand along. The mark on the
## ground and the push are a LaneHazard; this node keeps the time and draws the water. It stands still during boxes, menus and
## hit-stop like the room does, and no wave comes of itself while a scene runs.

signal shown                     # a foam line has just appeared

## Water on sand: the sheet that comes up, foam that is torn into lace behind its edge, streaks while it carries people along,
## glints of the light under the boards, and the dark wet sand it leaves.
const SHADER := """shader_type canvas_item;
uniform float edge = 340.0;     // the foam line, room units
uniform float line = 362.0;     // how far up the sand is wet
uniform float wet = 0.0;
uniform float k = 0.0;          // how much water there is, 0 to 1
uniform float t = 0.0;          // seconds
uniform float run = 0.0;        // how far the water has moved along the beach
uniform float rush = 0.0;       // it carries people along now
uniform vec3 light = vec3(1.0);
uniform vec3 glow = vec3(1.0, 0.70, 0.45);
varying vec2 at;

vec2 dice(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(12.71, 31.17)), dot(p, vec2(26.95, 18.33)))) * 4375.85);
}

// foam with round holes: how far the middle of the nearest hole is
float lace(vec2 p) {
	p += vec2(sin(p.y * 1.3 + t * 0.9), sin(p.x * 1.1 - t * 0.7)) * 0.30;
	vec2 c = floor(p);
	vec2 f = fract(p);
	float a = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 o = 0.5 + 0.36 * sin(t * 1.1 + 6.2831 * dice(c + g));
			a = min(a, length(g + o - f));
		}
	}
	return a;
}

float shore(float x) {
	return sin(x * 0.045 + t * 3.0) * 2.6 + sin(x * 0.017 - t * 1.8) * 2.2 + sin(x * 0.13 + t * 2.3) * 0.8;
}

void over(inout vec4 c, vec3 col, float a) {
	float o = a + c.a * (1.0 - a);
	c.rgb = o > 0.0 ? (col * a + c.rgb * c.a * (1.0 - a)) / o : col;
	c.a = o;
}

void vertex() {
	at = VERTEX;
}

void fragment() {
	float d = at.y - edge - shore(at.x);
	vec4 c = vec4(0.0);
	// the sand stays dark and shiny for a while
	float w = smoothstep(-1.0, 4.0, at.y - line - shore(at.x + 90.0) * 0.8) * wet;
	over(c, vec3(0.13, 0.08, 0.17), 0.34 * w);
	over(c, glow, 0.20 * w * smoothstep(0.55, 1.0, sin(at.x * 0.021 + at.y * 0.06) * 0.5 + 0.5));
	if (d > -4.0) {
		vec2 p = vec2(at.x - run, at.y - edge * 0.6);
		float tear = lace(p / vec2(15.0, 6.2));
		float fine = lace(p / vec2(7.0, 3.0) + 7.3);
		float depth = smoothstep(0.0, 44.0, d);
		float in_it = smoothstep(-0.6, 1.2, d);
		over(c, vec3(0.05, 0.03, 0.10), 0.26 * k * smoothstep(-4.0, 0.0, d) * (1.0 - in_it));      // a thin shadow in front of the edge
		over(c, mix(vec3(0.40, 0.60, 0.70), vec3(0.15, 0.22, 0.44), depth) * light, in_it * k * mix(0.36, 0.78, depth));
		// swells behind the edge
		float swell = sin(at.y * 0.42 - t * 2.6 + sin(at.x * 0.020 + t * 0.7) * 1.9);
		over(c, vec3(0.62, 0.76, 0.82) * light, in_it * k * 0.16 * smoothstep(0.45, 1.0, swell));
		// foam: thick at the edge, then torn, then only threads
		float torn = smoothstep(0.47 + 0.012 * d, 0.60 + 0.012 * d, tear) * exp(-max(d - 6.0, 0.0) / 20.0);
		float threads = smoothstep(0.50, 0.66, fine) * exp(-abs(d - 6.0) / 6.0) * 0.7;
		float second = (1.0 - smoothstep(1.0, 2.6, abs(d - 15.0 - sin(at.x * 0.031 - t) * 3.0))) * smoothstep(0.30, 0.50, tear) * 0.5;
		float lip = 1.0 - smoothstep(1.0 + fine * 2.6, 2.2 + fine * 3.2, abs(d - 1.4));
		float streak = rush * smoothstep(0.62, 0.95, sin(p.y * 1.7 + sin(p.x * 0.013) * 3.0) * 0.5 + sin(p.x * 0.031 + p.y * 0.9) * 0.5) * exp(-d / 34.0);
		float f = clamp(max(max(torn, threads), max(second, streak * 0.55)) * in_it + lip, 0.0, 1.0);
		over(c, vec3(1.0, 0.98, 0.94) * mix(vec3(1.0), light, 0.45), f * k * 0.92);
		// the light of the evening, or of the bulbs, on the small waves
		float g = sin(at.x * 0.23 + sin(at.y * 0.8 + t * 2.0) * 2.4 + t * 1.5) * sin(at.y * 1.25 + at.x * 0.03 - t * 2.2);
		over(c, glow, smoothstep(0.88, 1.0, g) * smoothstep(0.35, 0.9, sin(at.x * 0.013 + t * 0.35) * 0.5 + 0.5) * in_it * k * (1.0 - f) * 0.8);
	}
	COLOR = c;
}
"""
static var _shader: Shader

const BACK := 84                 # ticks the water needs to run off again

var room: Node = null
var row: Dictionary = {}
var area := Rect2()
var clock := 0
var t := -1                      # ticks since the foam line appeared, -1 = the sea is out
var warn := 70
var active := 60
var _run := 0.0                  # how far the water has moved along
var _wet := 0.0                  # the sand dries again long after the sea has gone
var _line := 0.0

static func put(r: Node, machine: Dictionary, first: int = 150) -> Node2D:
	var n: Node2D = load("res://scripts/act4/tide.gd").new()
	n.room = r
	n.row = machine
	var q: Array = machine.get("rects", [[0, 1440, 305, 344]])[0]
	n.area = Rect2(float(q[0]), float(q[2]), float(q[1]) - float(q[0]), float(q[3]) - float(q[2]))
	n.clock = int(machine.get("every", 540)) - first
	n.z_index = -6               # on the sand, under the mark and under everybody
	n._line = n.area.end.y + 18.0
	if Settings.effects_full():
		if _shader == null:
			_shader = Shader.new()
			_shader.code = SHADER
		var m := ShaderMaterial.new()
		m.shader = _shader
		n.material = m
	r.add_child(n)
	return n

func _physics_process(_d: float) -> void:
	if room == null or room.hitstop > 0 or (room.world and room.world.is_sim_paused()):
		return
	if t < 0:
		if _wet > 0.0:
			_wet = maxf(_wet - 0.004, 0.0)
			queue_redraw()
		if not room.cutscene:
			clock += 1
			if clock >= int(row.get("every", 540)):
				come_in()
		return
	t += 1
	_run += (float(row.get("push", 90)) / float(maxi(active, 1)) if t > warn and t <= warn + active else 0.12) * (1.0 if int(row.get("dir", 1)) >= 0 else -1.0)
	if t % 2 == 0:
		queue_redraw()
	if t > warn + active + BACK:
		t = -1
		queue_redraw()

## One wave. carries = false: only the water, for a scene that wants to hear it come and go.
func come_in(carries: bool = true) -> void:
	clock = 0
	if t >= 0:
		return
	t = 0
	warn = LaneHazard.warning(row.get("warn", 70))
	active = int(row.get("active", 60))
	if carries:
		var dir := 1.0 if int(row.get("dir", 1)) >= 0 else -1.0
		var h := LaneHazard.strip(room, area, {"warn": row.get("warn", 70), "act": "push", "over": active, "look": "water",
			"push": Vector2(float(row.get("push", 90)) * dir, 0.0), "arrow": Vector2(dir, 0.0), "jump": 0.0, "sfx": str(row.get("sfx", ""))})
		warn = h.warn
	shown.emit()

## How far up the beach the water is: 0 = out, 1 = at the line.
func reach() -> float:
	if t < 0:
		return 0.0
	if t <= warn:
		return smoothstep(0.0, 1.0, float(t) / float(maxi(warn, 1)))
	if t <= warn + active:
		return 1.0
	return 1.0 - smoothstep(0.0, 1.0, float(t - warn - active) / float(BACK))

func _draw() -> void:
	var k := reach()
	if k <= 0.0 and _wet <= 0.0:
		return
	var x0 := maxf(area.position.x, room.cam_left() - 24.0)
	var x1 := minf(area.end.x, room.cam_right() + 24.0)
	if x1 - x0 < 8.0:
		return
	var low := area.end.y + 18.0
	var top := lerpf(low, area.position.y, k)
	if material:
		_paint(k, top, x0, x1, low)
		return
	var drift := float(t) * 0.05
	var edge := PackedVector2Array()
	var n := int((x1 - x0) / 14.0) + 2
	for i in n:
		var x := minf(x0 + i * 14.0, x1)
		edge.append(Vector2(x, minf(top + sin(x * 0.045 + drift) * 2.6 + sin(x * 0.017 - drift * 0.6) * 2.2, low - 0.5)))
	var sheet := edge.duplicate()
	sheet.append(Vector2(x1, low))
	sheet.append(Vector2(x0, low))
	draw_colored_polygon(sheet, Color(0.25, 0.46, 0.55, 0.34 * k))
	draw_polyline(edge, Color(1.0, 0.97, 0.90, 0.30 * k), 6.0, true)
	draw_polyline(edge, Color(1.0, 0.98, 0.93, 0.85 * k), 2.0, true)

func _paint(k: float, top: float, x0: float, x1: float, low: float) -> void:
	if k > 0.0:
		if t <= warn:                                        # a new wave wets the sand as far as it comes
			_line = minf(_line, top) if _wet > 0.05 else top
			_wet = maxf(_wet, k)
		else:
			_wet = 1.0
	var m := material as ShaderMaterial
	m.set_shader_parameter("edge", top)
	m.set_shader_parameter("line", _line)
	m.set_shader_parameter("wet", _wet)
	m.set_shader_parameter("k", minf(k * 3.0, 1.0))
	m.set_shader_parameter("t", float(room.ticks) / 60.0)
	m.set_shader_parameter("run", _run)
	m.set_shader_parameter("rush", 1.0 if t > warn and t <= warn + active else 0.0)
	var l: Color = room.light_at(Vector2(clampf(room.cam_x, area.position.x, area.end.x), area.position.y + 10.0))
	m.set_shader_parameter("light", Vector3(l.r, l.g, l.b).clampf(0.35, 1.15))
	var y0 := minf(top, _line if _wet > 0.0 else top) - 12.0
	draw_rect(Rect2(x0, y0, x1 - x0, low - y0), Color.WHITE)
