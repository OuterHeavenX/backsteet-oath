class_name DropMark
extends Node2D
## Somebody is about to jump down here: a round shadow that grows on the ground, and dust that trickles from above.
## Waves with the key "drop" (ticks) announce every man this way.

signal over

var room: Node = null
var t := 0
var ticks := 45

static func put(r: Node, at: Vector2, n: int) -> DropMark:
	var m := DropMark.new()
	m.room = r
	m.ticks = maxi(1, n)
	m.position = at
	m.z_index = -1
	r.world_node.add_child(m)
	return m

func _physics_process(_d: float) -> void:
	if room == null or room.hitstop > 0 or (room.world and room.world.is_sim_paused()):
		return
	t += 1
	queue_redraw()
	if t >= ticks:
		over.emit()
		queue_free()

func _draw() -> void:
	var k := clampf(float(t) / ticks, 0.0, 1.0)
	var r := lerpf(5.0, 17.0, k)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.42))
	draw_circle(Vector2.ZERO, r + 2.5, Color(0.05, 0.03, 0.08, 0.16 + 0.12 * k), true, -1.0, true)
	draw_circle(Vector2.ZERO, r, Color(0.05, 0.03, 0.08, 0.24 + 0.26 * k), true, -1.0, true)
	draw_set_transform(Vector2.ZERO)
	for i in 7:
		var f := fposmod(float(t) * (0.021 + 0.004 * (i % 3)) + i * 0.37, 1.0)
		var x := sin(i * 2.4) * r * 0.8
		draw_circle(Vector2(x, lerpf(-120.0, -2.0, f)), 0.8 + 0.3 * (i % 2), Color(0.86, 0.78, 0.62, 0.55 * sin(f * PI)), true, -1.0, true)
