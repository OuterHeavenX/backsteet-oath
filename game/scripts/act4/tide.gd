extends Node2D
## The sea under the boards: encounters.json, "machines", kind "push" (rects = [x0, x1, y0, y1]). Every `every` ticks a foam
## line comes up the beach, and `warn` ticks later the water carries everybody on that part of the sand along. The mark on the
## ground and the push are a LaneHazard; this node keeps the time and draws the water. It stands still during boxes, menus and
## hit-stop like the room does, and no wave comes of itself while a scene runs.

signal shown                     # a foam line has just appeared

const BACK := 84                 # ticks the water needs to run off again

var room: Node = null
var row: Dictionary = {}
var area := Rect2()
var clock := 0
var t := -1                      # ticks since the foam line appeared, -1 = the sea is out
var warn := 70
var active := 60

static func put(r: Node, machine: Dictionary, first: int = 150) -> Node2D:
	var n: Node2D = load("res://scripts/act4/tide.gd").new()
	n.room = r
	n.row = machine
	var q: Array = machine.get("rects", [[0, 1440, 305, 344]])[0]
	n.area = Rect2(float(q[0]), float(q[2]), float(q[1]) - float(q[0]), float(q[3]) - float(q[2]))
	n.clock = int(machine.get("every", 540)) - first
	n.z_index = -6               # on the sand, under the mark and under everybody
	r.add_child(n)
	return n

func _physics_process(_d: float) -> void:
	if room == null or room.hitstop > 0 or (room.world and room.world.is_sim_paused()):
		return
	if t < 0:
		if not room.cutscene:
			clock += 1
			if clock >= int(row.get("every", 540)):
				come_in()
		return
	t += 1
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
	if k <= 0.0:
		return
	var x0 := maxf(area.position.x, room.cam_left() - 24.0)
	var x1 := minf(area.end.x, room.cam_right() + 24.0)
	if x1 - x0 < 8.0:
		return
	var low := area.end.y + 18.0
	var top := lerpf(low, area.position.y, k)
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
