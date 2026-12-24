class_name BigWord
extends Node2D
## A word in big letters in the middle of the street: 3, 2, 1, "OURS!". It lands with a bump, stays and rises away.
## Use `room.big_word(text, pos)`; pos is where its middle hangs, in room units.

var text := ""
var col := Color(1.0, 0.86, 0.32)
var size := 30
var life := 60
var age := 0

func _physics_process(_dt: float) -> void:
	age += 1
	if age > life:
		queue_free()
		return
	_come_down()
	queue_redraw()

## Where the picture is low (a phone cuts the sky off) the word hangs below the clock and the meters, all of it to be read.
func _come_down() -> void:
	var world = Story.world
	if world == null or not is_instance_valid(world) or world.hud == null:
		return
	var at := get_global_transform_with_canvas()
	var f: Font = UIKit.font_big if UIKit.font_big else UIKit.body_font()
	var k := maxf(at.get_scale().y, 0.01)
	var half := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x * 0.5 * k
	var top: float = world.hud.hangs_to(at.origin.x, half) + 2.0
	position.y += maxf(0.0, top + size * 0.55 * k - at.origin.y) / k

func _draw() -> void:
	var f: Font = UIKit.font_big if UIKit.font_big else UIKit.body_font()
	var hit := clampf(age / 7.0, 0.0, 1.0)
	var k := lerpf(1.7, 1.0, 1.0 - (1.0 - hit) * (1.0 - hit))
	var out := clampf((life - age) / 14.0, 0.0, 1.0)
	var a := minf(hit * 1.4, out)
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	draw_set_transform(Vector2(0, -(1.0 - out) * 9.0), deg_to_rad(-2.0), Vector2(k, k))
	var at := Vector2(-w * 0.5, size * 0.36)
	draw_string_outline(f, at + Vector2(1.5, 2.0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, int(size * 0.34), Color(0.07, 0.04, 0.10, a * 0.55))
	draw_string_outline(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, int(size * 0.28), Color(0.10, 0.06, 0.13, a))
	draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(col, a))
