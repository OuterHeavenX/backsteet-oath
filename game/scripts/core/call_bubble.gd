class_name CallBubble
extends Node2D
## A few words in a bubble over somebody's head while the fight goes on ("Allow me, sir."). It follows the speaker,
## leaves with them and never stops the game. Use `room.call_out(who, text)`; `room.call_from(point, text)` is a voice
## out of a window or from behind a door. Long lines are broken into two or three.

const PAD := Vector2(5, 2)
const LINE := 36                 # letters in a row

var who: Actor = null
var spot := Vector2.INF          # the tip of a voice that belongs to nobody in the room
var room: Node
var life := 60
var age := 0
var box := Vector2.ZERO
var paper := Color(0.99, 0.97, 0.90)
var _label: Label

func setup(speaker: Actor, text: String, ticks: int, col: Color) -> void:
	who = speaker
	life = ticks
	paper = col
	_label = Label.new()
	_label.text = broken(text)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.add_theme_constant_override("line_spacing", -2)
	_label.add_theme_color_override("font_color", Color(0.13, 0.09, 0.16))
	_label.add_theme_constant_override("outline_size", 0)
	_label.add_theme_font_size_override("font_size", UIKit.base_size() - 1)
	add_child(_label)
	box = _label.get_minimum_size() + PAD * 2.0
	_label.position = Vector2(-box.x * 0.5, -box.y) + PAD
	z_index = 30
	_follow()

## The same words in rows of about the same length.
static func broken(text: String) -> String:
	if text.length() <= LINE or text.contains("\n"):
		return text
	var rows := ceili(text.length() / float(LINE))
	var goal := ceili(text.length() / float(rows)) + 3
	var out := ""
	var n := 0
	for w in text.split(" "):
		if n > 0 and n + 1 + w.length() > goal:
			out += "\n"
			n = 0
		elif n > 0:
			out += " "
			n += 1
		out += w
		n += w.length()
	return out

func _physics_process(_dt: float) -> void:
	age += 1
	if age > life or (spot == Vector2.INF and (not is_instance_valid(who) or who.dead or who.state in ["knockdown", "removed"])):
		queue_free()
		return
	modulate.a = clampf(minf(age / 5.0, (life - age) / 8.0), 0.0, 1.0)
	_follow()

func _follow() -> void:
	var x := who.position.x if spot == Vector2.INF else spot.x
	var r = who.room if spot == Vector2.INF else room
	if r != null:       # stay readable at the edge of the screen
		x = clampf(x, r.vis_left() + box.x * 0.5 + 4.0, maxf(r.vis_left() + box.x * 0.5 + 4.0, r.vis_left() + r.screen_width() - box.x * 0.5 - 4.0))
	position = Vector2(x, who.position.y - who.z - who.cur_height() - who.overhead - 10.0 if spot == Vector2.INF else spot.y)
	queue_redraw()

func _draw() -> void:
	var r := Rect2(-box.x * 0.5, -box.y, box.x, box.y)
	var from := spot.x if spot != Vector2.INF else (who.position.x if is_instance_valid(who) else position.x)
	var tip := clampf(from - position.x, r.position.x + 7.0, r.end.x - 7.0)
	var ink := Color(0.13, 0.09, 0.16)
	for grow in [1.2, 0.0]:
		var c := ink if grow > 0.0 else paper
		draw_colored_polygon(PackedVector2Array([Vector2(tip - 3.5 - grow, -1.0), Vector2(tip + 3.5 + grow, -1.0), Vector2(tip, 5.0 + grow * 1.6)]), c)
		var s := StyleBoxFlat.new()
		s.bg_color = c
		s.set_corner_radius_all(4 + int(grow))
		s.anti_aliasing_size = 0.6
		draw_style_box(s, r.grow(grow))
