extends RefCounted
## What the scenes of Kettle Street and Rosie's Records need and no room has in its picture: the 6:15 of the River Line, the light of a
## quarter past six, the card on the counter. Painted by tools/scenery/things/kettle.py. Used by story.gd.

## A soft patch of light or shade.
class Soft extends Node2D:
	func halo(at: Vector2, r: Vector2, c: Color) -> void:
		var tex := SpriteLib.tex("res://assets/fx2/glow_soft.png")
		if tex:
			draw_texture_rect(tex, Rect2(at - r, r * 2.0), false, c)

## The 6:15. It rolls west on the far lane and stops with its nose beside whoever waits at the bench. Its door is on the side of the
## kerb, away from us: we see the driver, and the light that falls out. Its position is the middle of the line its near wheels stand on.
class Bus extends Soft:
	const NOSE := -118.0
	const TAIL := 118.0
	const LANE := 267.0
	const HUBS := [Vector2(-47.0, -13.0), Vector2(38.6, -13.0)]
	const RADIAN := 13.2          # units it rolls while a wheel turns by one radian
	const TOWN := 170.0           # units per second down the street
	const BRAKING := 4.4          # seconds from there to the kerb
	var street: Node = null
	var sheet: Morning = null     # the light it stands in
	var dead := false             # these three a light asks for that follows somebody
	var facing := 1
	var z := 0.0
	var stop_x := 0.0
	var vx := 0.0
	var stands := false
	var gone := false
	var door := 0.0               # 0 shut, 1 open
	var _mode := ""
	var _press := 0.0             # how hard it brakes or pulls, units per second and second
	var _turn := 0.0
	var _nod := 0.0               # the body on its springs, radians: minus = the nose dives
	var _nod_v := 0.0
	var _t := 0.0
	var _came := 0.0              # seconds since it turned the corner
	var _puffs: Array = []        # [place in the street, age]
	var _low: Soft
	var _lamp: Soft

	func _ready() -> void:
		_low = Soft.new()
		_low.z_index = -10            # shadow and light lie on the ground, under everybody
		_low.z_as_relative = false
		_low.draw.connect(_draw_low)
		add_child(_low)
		_lamp = Soft.new()
		var add := CanvasItemMaterial.new()
		add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		_lamp.material = add
		_lamp.draw.connect(_draw_lamp)
		add_child(_lamp)

	## Somewhere down the street, out of the picture: only its lamps come round the corner first.
	func approach(room: Node, stop: float) -> void:
		street = room
		stop_x = stop
		position = Vector2(_edge(1.0) + 460.0, LANE)
		vx = -TOWN
		_mode = "coming"
		street.vis.add_follow_light(self, 120.0, Color(1.0, 0.93, 0.74), 0.5, Vector2(NOSE - 58.0, -22.0), true)
		street.vis.glows.back()["flicker"] = "none"

	## Into the picture and to the kerb, with the same pressure on the pedal all the way. `stands` when it is there.
	func roll_in() -> void:
		var way := maxf(position.x - stop_x, 1.0)
		vx = -2.0 * way / BRAKING
		_press = vx * vx / (2.0 * way)
		_mode = "braking"
		Audio.sfx("bus_arrive", -2.0)

	func open_door(on: bool) -> void:
		Audio.sfx("bus_door", -2.0)
		create_tween().tween_property(self, "door", 1.0 if on else 0.0, 0.45).set_delay(0.35 if on else 0.0)

	## On its way, west. `gone` when the whole of it has left the picture.
	func pull_away() -> void:
		open_door(false)
		_mode = "waiting"
		stands = false
		await get_tree().create_timer(0.7, false).timeout
		Audio.sfx("bus_leave", -2.0)
		_press = -50.0
		_mode = "leaving"

	func _edge(side: float) -> float:
		return street.cam_x + side * street.screen_width() * 0.5

	func _process(dt: float) -> void:
		_t += dt
		if street == null or not is_instance_valid(street):
			return
		var pull := 0.0
		match _mode:
			"coming":
				_came += dt
				if position.x <= _edge(1.0) - NOSE + 8.0:      # it waits for its cue outside the picture
					vx = 0.0
				position.x += vx * dt
			"braking":
				var way := position.x - stop_x
				vx = -maxf(sqrt(2.0 * _press * maxf(way, 0.0)), 5.0)
				position.x = maxf(position.x + vx * dt, stop_x)
				pull = _press
				if way <= 0.2:
					vx = 0.0
					stands = true
					_mode = "waiting"
			"leaving":
				vx = maxf(vx + _press * dt, -250.0)
				position.x += vx * dt
				pull = _press
				if randf() < dt * 13.0 and _puffs.size() < 24:
					_puffs.append([position + Vector2(TAIL - randf_range(2.0, 14.0), randf_range(-12.0, -6.0)), 0.0])
				if position.x + TAIL < _edge(-1.0) - 24.0:
					gone = true
		_turn += vx * dt / RADIAN
		_nod_v += ((-pull * 0.00011 - _nod) * 90.0 - _nod_v * 5.0) * dt
		_nod = clampf(_nod + _nod_v * dt, -0.02, 0.02)
		for p in _puffs:
			p[1] += dt
			p[0] += Vector2(10.0, -7.0) * dt
		_puffs = _puffs.filter(func(p): return p[1] < 1.6)
		# its lamps throw the shadows of the two along the pavement; before and after that a morning without sun has hardly any
		var near := clampf(1.0 - (position.x + NOSE - 200.0) / 330.0, 0.0, 1.0) if position.x + NOSE > 190.0 else 0.0
		street.vis.cast_shadow = {"dir": Vector2(-0.5, 0.2).lerp(Vector2(-1.5, 0.14), near), "alpha": lerpf(0.07, 0.26, near)}
		if is_instance_valid(sheet):
			(sheet.material as ShaderMaterial).set_shader_parameter("bus", Vector2(position.x + NOSE + 2.0, position.x + TAIL - 2.0))
		queue_redraw()
		_low.queue_redraw()
		_lamp.queue_redraw()

	func _draw() -> void:
		var shake := Vector2(0.0, sin(_t * 41.0) * 0.16 * Settings.screen_shake) if vx > -30.0 else Vector2.ZERO      # an old engine, standing
		draw_set_transform(shake, _nod)
		if not SpriteLib.has_thing("river_bus"):
			draw_rect(Rect2(-115, -40, 230, 32), Color(0.18, 0.42, 0.34))
			draw_rect(Rect2(-115, -82, 230, 42), Color(0.86, 0.80, 0.68))
			for i in 8:
				draw_rect(Rect2(-108 + i * 27, -62, 23, 20), Color(1.0, 0.86, 0.55))
			for h in HUBS:
				draw_circle(h, 13.0, Color(0.12, 0.10, 0.14))
			return
		SpriteLib.draw_thing(self, "river_bus")
		if door > 0.0:
			SpriteLib.draw_thing(self, "river_bus", 1, Vector2.ZERO, Color(1, 1, 1, door))
		for i in 2:
			draw_set_transform(HUBS[i] + shake * 0.3, _turn)
			SpriteLib.draw_thing(self, "river_wheel", i, Vector2(0.0, 0.5))
		draw_set_transform(Vector2.ZERO)
		for p in _puffs:
			var a: float = p[1] / 1.6
			halo(p[0] - position, Vector2(11, 7) * (1.0 + 2.4 * a), Color(0.82, 0.84, 0.90, 0.26 * (1.0 - a)))

	func _draw_low() -> void:
		_low.halo(Vector2(0, -6), Vector2(158, 24), Color(0.03, 0.03, 0.09, 0.55))
		for x in [-86.0, -4.0, 80.0]:
			_low.halo(Vector2(x, -5), Vector2(58, 13), Color(0.03, 0.02, 0.07, 0.85))
		_low.halo(Vector2(NOSE - 70.0, -8.0), Vector2(98, 18), Color(1.0, 0.93, 0.70, 0.50))
		if door > 0.0:            # what falls out of the door, on the pavement
			_low.halo(Vector2(NOSE - 4.0, -32.0), Vector2(70, 17), Color(1.0, 0.82, 0.48, 0.85 * door))

	func _draw_lamp() -> void:
		if _mode == "coming" and _came < 2.0:      # turning, it looks into every window of the street once
			var k := _came / 2.0
			var x := lerpf(_edge(1.0) + 60.0, _edge(-1.0) + 40.0, k * k * (3.0 - 2.0 * k)) - position.x
			_lamp.halo(Vector2(x, 150.0 - LANE), Vector2(120, 100), Color(1.0, 0.92, 0.72, 0.42 * sin(PI * k)))
		_lamp.halo(Vector2(NOSE + 7.0, -25.0), Vector2(10, 9), Color(1.0, 0.86, 0.58, 0.75))
		_lamp.halo(Vector2(NOSE - 24.0, -19.0), Vector2(48, 12), Color(1.0, 0.88, 0.62, 0.24))
		_lamp.halo(Vector2(TAIL - 2.0, -26.0), Vector2(8, 10), Color(1.0, 0.24, 0.16, 0.35 if _mode == "leaving" else 0.75))

## Kettle Street is painted in the low sun of an evening. This sheet lies over the whole picture and makes a quarter past six in the
## morning of it: the gold turns to milk, there is mist down the road, and no sun yet behind the fence.
class Morning extends ColorRect:
	const SHADER := """shader_type canvas_item;
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform vec2 origin = vec2(0.0);
uniform vec2 bus = vec2(-999.0);
varying vec2 at;
void vertex() { at = VERTEX + origin; }
void fragment() {
	vec3 c = texelFetch(screen_tex, ivec2(FRAGCOORD.xy), 0).rgb;
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	float warm = clamp((c.r - c.b) * 1.7, 0.0, 1.0);                    // what the evening sun has touched, and lamps
	float lamp = smoothstep(0.62, 0.92, max(c.r, c.g)) * warm;
	float road = smoothstep(234.0, 246.0, at.y);
	float on_bus = step(bus.x, at.x) * step(at.x, bus.y) * step(175.0, at.y) * step(at.y, 256.5);
	road *= 1.0 - on_bus;
	float violet = clamp((min(c.r, c.b) - c.g) * 4.0, 0.0, 1.0);
	float s = (mix(0.80, 0.62, warm) + 0.30 * lamp) * (1.0 - 0.5 * violet);
	s = mix(s, min(s, 0.42), road);
	vec3 m = mix(vec3(l), c, s) * mix(vec3(0.92, 1.02, 1.07), vec3(1.0, 1.0, 0.97), lamp);
	m = pow(clamp(m, 0.0, 1.0), vec3(0.74)) * 0.90 + vec3(0.040, 0.052, 0.066);
	m = mix(m, vec3(0.72, 0.79, 0.86), 0.08 + 0.09 * road);
	m += vec3(1.0, 0.80, 0.46) * 0.16 * l * smoothstep(180.0, 640.0, at.x) * (1.0 - smoothstep(150.0, 236.0, at.y));      // it will be a fine day, further east
	float fence = (1.0 - smoothstep(90.0, 95.0, at.x)) * (1.0 - smoothstep(206.0, 214.0, at.y)) * (1.0 - on_bus);
	m = mix(m, vec3(min(l, 0.5) * 0.7 + 0.10) * vec3(0.86, 1.0, 1.14), fence);
	float under = (1.0 - smoothstep(118.0, 150.0, at.x)) * smoothstep(204.0, 214.0, at.y) * (1.0 - smoothstep(250.0, 268.0, at.y)) * (1.0 - on_bus);
	m = mix(m, vec3(0.44, 0.48, 0.54), under * warm * smoothstep(0.26, 0.46, l));
	m *= mix(vec3(1.0), vec3(1.07, 1.03, 0.94), on_bus);
	COLOR = vec4(clamp(m, 0.0, 1.0), 1.0);
}
"""

	static func over(room: Node) -> Morning:
		var copy := BackBufferCopy.new()      # neon that reads the screen has had its picture before the people were in it: a new one
		copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
		copy.z_index = 4000
		room.add_child(copy)
		var s := Morning.new()
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		s.position = Vector2(-400, -400)
		s.size = Vector2(room.width + 800.0, 1200.0)
		s.z_index = 4000             # over the people and what stands before them, under the words
		var mat := ShaderMaterial.new()
		mat.shader = Shader.new()
		mat.shader.code = SHADER
		mat.set_shader_parameter("origin", s.position)
		s.material = mat
		room.add_child(s)
		return s

## UPSTAIRS. ON THE AIR. It stands on Rosie's counter as long as its owner is on the roof.
class Upstairs extends Node2D:
	func _draw() -> void:
		if SpriteLib.draw_thing(self, "upstairs", 0, Vector2(0, -26.5)):
			return
		draw_rect(Rect2(-17, -46, 34, 20), Color(0.95, 0.91, 0.80))
