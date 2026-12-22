extends Node2D
## The machine of the last fight, behind the rail of the Wheel Pier: the barge, the arm, the lit cab with Georgina in it, the chain,
## the searchlight. Also what the fight puts on the planks: the light under the strings of lamps, the gold cross, the arrow east.
## boss_crane.gd says where the cab goes and where the ball is; crane.gd uses the rest for its scenes.
##
## Drawn by code. A picture takes the place of a drawing as soon as it is there: res://assets/bg2/bw_wheel/crane_<name>.png with two
## texels a unit, <name> = hull (its middle at the cab, its foot at y 189), cab and front (foot at y 200; `front` is in front of her).

const CAB_FOOT := 200.0
const CAB_TOP := 125.0
const CAB_HALF := 45.0
const HULL_FOOT := 189.0
const HER_Y := 198.0
const TOP := -70.0                       # up here the arm has left the picture long ago
const STRING_W := 63.3                   # twelve strings of lamps, the first one nearest home
const STRING_EAST := 1880.0
const HUB := Vector2(1500, -190)
const WHEEL_R := 400.0
const CROSS := Vector2(1440, 281)
const STEEL := Color(0.30, 0.31, 0.36)
const INK := Color(0.06, 0.05, 0.08)
const GOLD := Color(0.98, 0.80, 0.30)
const WARM := Color(1.0, 0.80, 0.45)

var room: Node
var ball: Boss
var her: NPC
var cab_x := 300.0
var cab_to := 300.0
var speed := 140.0
var window := 0.0                        # 1 = wound down
var tip_x := 300.0
var chain_on := true
var searching := false                   # the searchlight, on the mark or on Nico
var spot := Vector2(300, 285)
var strings := false                     # draw the strings of lamps (the room has no pictures of them yet)
var pools := false                       # their light on the planks
var cross := false
var east := false
var spokes := 0                          # how many of the wheel's spokes are lit
var turning := 0.0                       # radians a second
var angle := 0.0
var bend := 0.0                          # 1 = the arm lies on the planks at x 1150
var bat_at := Vector2.INF                # where Tess has leaned her bat
var clock := 0.0

var front: Node2D
var marks: Node2D
var above: Node2D
var chain: Node2D

func setup(r: Node, b: Boss, g: NPC) -> void:
	room = r
	ball = b
	her = g
	z_index = -8                          # before the painted room, behind everybody on the deck
	front = _layer(room.world_node, 0, _draw_front)
	front.position.y = HER_Y + 1.0        # sorted by depth: before her, behind whoever walks on the planks
	marks = _layer(self, 2, _draw_marks)
	above = _layer(room, 44, _draw_above)
	if ball:
		chain = _layer(ball, 0, _draw_chain)
	strings = not (room.vis and room.vis.gated.any(func(g2): return "a4_lamp" in str(g2.gate)))

func _layer(to: Node, z: int, how: Callable) -> Node2D:
	var n := Node2D.new()
	n.z_index = z
	n.draw.connect(how)
	to.add_child(n)
	return n

func _exit_tree() -> void:
	for n in [front, above, chain]:
		if n != null and is_instance_valid(n):
			n.queue_free()

func _process(dt: float) -> void:
	clock += dt
	angle += turning * dt
	cab_x = move_toward(cab_x, cab_to, speed * dt)
	if her and is_instance_valid(her):
		her.position = Vector2(cab_x + 4.0, HER_Y + bend * 8.0)
	if ball and is_instance_valid(ball):
		tip_x = lerpf(tip_x, clampf(ball.position.x, cab_x - 300.0, cab_x + 300.0), 1.0 - pow(0.02, dt))
		if not searching:
			spot = ball.position
	front.position.y = HER_Y + 1.0 + bend * 8.0
	queue_redraw()
	for n in [front, marks, above, chain]:
		if n != null and is_instance_valid(n):
			n.queue_redraw()

func _picture(on: Node2D, id: String, foot: Vector2) -> bool:
	var t := SpriteLib.tex("res://assets/bg2/bw_wheel/crane_%s.png" % id)
	if t == null:
		return false
	var s := t.get_size() * 0.5
	on.draw_texture_rect(t, Rect2(foot - Vector2(s.x * 0.5, s.y), s), false)
	return true

## The upper end of the chain.
func tip() -> Vector2:
	return Vector2(tip_x, TOP).lerp(Vector2(1150, 330), bend)

# ---------------------------------------------------------------- behind the rail
func _draw() -> void:
	var x := cab_x
	var sink := bend * 10.0
	if not _picture(self, "hull", Vector2(x, HULL_FOOT + sink)):
		var hull := PackedVector2Array([Vector2(x - 392, 146 + sink), Vector2(x - 366, 118 + sink), Vector2(x + 190, 118 + sink), Vector2(x + 232, 132 + sink),
			Vector2(x + 250, HULL_FOOT), Vector2(x - 380, HULL_FOOT)])
		draw_colored_polygon(hull, Color(0.07, 0.07, 0.10))
		draw_line(Vector2(x - 380, 126 + sink), Vector2(x + 205, 126 + sink), Color(0.30, 0.17, 0.15), 2.0, true)
		draw_string(ThemeDB.fallback_font, Vector2(x - 350, 164 + sink), "CRANE & DAUGHTER", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(0.62, 0.57, 0.50, 0.55))
		for i in 9:                          # portholes toward the bow
			draw_circle(Vector2(x + 76 + i * 14, 150 + sink), 2.4, Color(0.55, 0.45, 0.28, 0.5) if i % 3 == 0 else Color(0.13, 0.13, 0.17), true, -1.0, true)
	_draw_arm()
	if not _picture(self, "cab", Vector2(x, CAB_FOOT + sink)):
		draw_rect(Rect2(x - CAB_HALF, CAB_TOP + sink, CAB_HALF * 2.0, CAB_FOOT - CAB_TOP), Color(0.93, 0.76, 0.45))
		draw_rect(Rect2(x - CAB_HALF, CAB_TOP + sink, CAB_HALF * 2.0, 16), Color(1.0, 0.92, 0.70))
		draw_line(Vector2(x + 26, 172 + sink), Vector2(x + 31, 152 + sink), INK, 2.4, true)      # the lever
		draw_circle(Vector2(x + 31, 151 + sink), 2.8, Color(0.75, 0.16, 0.14), true, -1.0, true)
	if searching:
		var lamp := Vector2(x - 30, 120 + sink)
		var side := Vector2(46, 0)
		draw_colored_polygon(PackedVector2Array([lamp + Vector2(-2, 0), lamp + Vector2(2, 0), spot + side, spot - side]), Color(0.95, 0.97, 1.0, 0.10))
		draw_colored_polygon(_oval(spot, Vector2(50, 20)), Color(0.95, 0.97, 1.0, 0.13))
		draw_circle(lamp, 4.0, Color(1, 1, 1, 0.9), true, -1.0, true)

func _draw_arm() -> void:
	var a := Vector2(cab_x + (18.0 if tip_x >= cab_x else -18.0), 120.0 + bend * 10.0)
	var b := tip()
	var d := (b - a).normalized()
	var n := Vector2(-d.y, d.x) * 7.0
	for s in [1.0, -1.0]:
		draw_line(a + n * s, b + n * s * 0.6, INK, 4.6, true)
		draw_line(a + n * s, b + n * s * 0.6, STEEL, 2.4, true)
	var steps := int(a.distance_to(b) / 16.0)
	for i in steps:
		var p := a.lerp(b, float(i) / steps)
		var q := a.lerp(b, float(i + 1) / steps)
		draw_line(p + n * (1.0 if i % 2 == 0 else -1.0), q + n * (-1.0 if i % 2 == 0 else 1.0), STEEL.darkened(0.2), 1.6, true)

# ---------------------------------------------------------------- before her: the lower half of the cab, the pane
func _draw_front() -> void:
	var x := cab_x
	var o := -front.position.y + bend * 10.0
	if _picture(front, "front", Vector2(x, CAB_FOOT + o)):
		return
	front.draw_rect(Rect2(x - CAB_HALF - 2, CAB_TOP - 6 + o, CAB_HALF * 2 + 4, 7), Color(0.12, 0.20, 0.19))
	front.draw_rect(Rect2(x - CAB_HALF - 2, 172 + o, CAB_HALF * 2 + 4, 28), Color(0.12, 0.20, 0.19))
	front.draw_rect(Rect2(x - CAB_HALF - 4, 170 + o, CAB_HALF * 2 + 8, 3.4), Color(0.72, 0.60, 0.32))
	for px in [-CAB_HALF - 2, CAB_HALF - 2]:
		front.draw_rect(Rect2(x + px, CAB_TOP + o, 4, 46), Color(0.12, 0.20, 0.19))
	var pane := (1.0 - window) * 45.0
	if pane > 1.0:
		front.draw_rect(Rect2(x - CAB_HALF + 2, 171 - pane + o, CAB_HALF * 2 - 4, pane), Color(0.75, 0.90, 0.95, 0.16))
		front.draw_line(Vector2(x - 34, 170 + o), Vector2(x - 34 + pane * 0.4, 171 - pane + o), Color(1, 1, 1, 0.30), 2.0, true)

func _draw_chain() -> void:
	if not chain_on or ball == null or not is_instance_valid(ball) or not ball.visible:
		return
	var a := Vector2(0, -ball.z - ball.height + 4.0)
	var b := tip() - ball.position
	var n := int(a.distance_to(b) / 7.0)
	if n < 2 or n > 90:
		return
	for i in n:
		var p := a.lerp(b, float(i) / n)
		var q := a.lerp(b, float(i + 0.78) / n)
		chain.draw_line(p, q, INK, 4.4 if i % 2 == 0 else 2.8, true)
		chain.draw_line(p, q, STEEL.lightened(0.22), 2.4 if i % 2 == 0 else 1.2, true)

# ---------------------------------------------------------------- on the planks
static func _oval(at: Vector2, r: Vector2) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 28:
		pts.append(at + Vector2(cos(TAU * i / 28.0) * r.x, sin(TAU * i / 28.0) * r.y))
	return pts

## The place under string n: a ball that comes down here puts it out.
static func under(n: int) -> Vector2:
	return Vector2(STRING_EAST - STRING_W * n, STRING_EAST - STRING_W * (n - 1))

func _draw_marks() -> void:
	if pools:
		for n in range(1, 13):
			if GameState.has_flag("a4_lamp%d" % n):
				var u := under(n)
				marks.draw_colored_polygon(_oval(Vector2((u.x + u.y) * 0.5, 281), Vector2(STRING_W * 0.52, 62)), Color(WARM, 0.13))
	if cross:
		var k := 0.62 + 0.38 * sin(clock * 5.0) * Settings.flash
		for s in [[INK, 11.0], [GOLD, 7.0]]:
			var c := Color(s[0], 0.75 if s[1] > 10.0 else k)
			marks.draw_line(CROSS + Vector2(-26, -11), CROSS + Vector2(26, 11), c, s[1], true)
			marks.draw_line(CROSS + Vector2(26, -11), CROSS + Vector2(-26, 11), c, s[1], true)
		marks.draw_polyline(_oval(CROSS, Vector2(40, 17)), Color(GOLD, k), 1.6, true)
	if bat_at != Vector2.INF:
		marks.draw_line(bat_at, bat_at + Vector2(7, -31), INK, 5.0, true)
		marks.draw_line(bat_at, bat_at + Vector2(7, -31), Color(0.72, 0.50, 0.28), 3.0, true)

# ---------------------------------------------------------------- over everything: lamps, the arrow
func _draw_above() -> void:
	if strings and pools:
		for n in range(1, 13):
			var u := under(n)
			var on := GameState.has_flag("a4_lamp%d" % n)
			var last := Vector2(u.x, 142)
			for i in range(1, 7):
				var k := i / 6.0
				var p := Vector2(lerpf(u.x, u.y, k), 142.0 + sin(k * PI) * 13.0)
				above.draw_line(last, p, INK, 1.4, true)
				last = p
				if i < 6:
					if on:
						above.draw_circle(p + Vector2(0, 3), 7.0, Color(WARM, 0.25), true, -1.0, true)
					above.draw_circle(p + Vector2(0, 3), 2.6, Color(1.0, 0.92, 0.66) if on else Color(0.20, 0.18, 0.22), true, -1.0, true)
	for i in spokes:
		var d := Vector2.DOWN.rotated(angle + TAU * float(i) / 12.0)
		for r in range(110, int(WHEEL_R) + 1, 29):
			var p := HUB + d * float(r)
			if p.y > -10.0:
				above.draw_circle(p, 7.0, Color(WARM, 0.22), true, -1.0, true)
				above.draw_circle(p, 2.6, Color(1.0, 0.93, 0.70), true, -1.0, true)
	if east:
		var at := Vector2(minf(room.cam_right() - 66.0, room.width - 40.0) + 5.0 * sin(clock * 6.0), 262)
		for i in 3:
			var p := at + Vector2(i * 17.0 - 34.0, 0)
			var pts := PackedVector2Array([p + Vector2(-9, -15), p + Vector2(5, 0), p + Vector2(-9, 15)])
			above.draw_polyline(pts, Color(INK, 0.85), 10.0, true)
			above.draw_polyline(pts, Color(GOLD, 0.45 + 0.55 * clampf(sin(clock * 6.0 - i * 0.9) + 0.5, 0.0, 1.0)), 6.0, true)
