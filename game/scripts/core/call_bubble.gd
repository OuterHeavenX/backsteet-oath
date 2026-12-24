class_name CallBubble
extends Node2D
## A few words in a bubble over somebody's head while the fight goes on ("Allow me, sir."). It follows the speaker,
## leaves with them and never stops the game. Use `room.call_out(who, text)`; `room.call_from(point, text)` is a voice
## out of a window or from behind a door. Long lines are broken into two or three. Where two would lie over each other, the
## later one goes above. Where the picture ends right above the speaker's head (a phone) it hangs beside his face instead of before it.

const PAD := Vector2(5, 2)
const LINE := 36                 # letters in a row
const BESIDE := 17.0             # from the middle of a head to a bubble beside it
const GAP := 7.0                 # between two bubbles, for the upper one's tail

var who: Actor = null
var spot := Vector2.INF          # the tip of a voice that belongs to nobody in the room
var room: Node
var life := 60
var age := 0
var box := Vector2.ZERO
var paper := Color(0.99, 0.97, 0.90)
var lift := 0.0                  # how far it has gone up (or down) for an older one
var beside := 0                  # 1 = to the right of his head, -1 = to the left, 0 = above it
var pane := 0.0                  # a voice out of a lit window: from the tip down to its sill. Without room above, the words hang below the sill, not before the face
var below := false
var under_card := -INF           # the lower edge of a name card that was out when these words began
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
	var w = Story.world
	if w != null and is_instance_valid(w) and w.hud.card_t > 0.3:
		under_card = w.hud.card.get_global_rect().position.y + w.hud.card_edge()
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
	if r != null:       # stay readable at the edge of the picture, also while the camera is close
		var half := box.x * 0.5 + 4.0
		x = clampf(x, r.cam_left() + half, maxf(r.cam_left() + half, r.cam_right() - half))
	position = Vector2(x, who.position.y - who.z - who.cur_height() - who.overhead - 10.0 if spot == Vector2.INF else spot.y)
	if spot != Vector2.INF and r != null:
		_step_aside(r)
	var sight := _in_sight()
	if pane > 0.0:
		var over := sight.x + box.y - spot.y
		below = over > (-4.0 if below else 4.0)
		if below:
			position.y = spot.y + pane + 7.0 + box.y
	if spot == Vector2.INF and r != null:
		var hides := sight.x + box.y - position.y       # so far it would come down over his face
		if hides < 8.0:
			beside = 0
		elif hides > 14.0 and beside == 0:
			beside = 1 if r.cam_right() - who.position.x >= who.position.x - r.cam_left() else -1
		if beside != 0:
			position.x = clampf(who.position.x + beside * (box.x * 0.5 + BESIDE), r.cam_left() + box.x * 0.5 + 4.0, r.cam_right() - box.x * 0.5 - 4.0)
			sight = _in_sight()
	position.y = clampf(position.y, sight.x + box.y, maxf(sight.x + box.y, sight.y))
	if r != null:
		var want := _make_way(r, sight.x)
		lift = want if age == 0 else lerpf(lift, want, 0.3)
		position.y -= lift
	queue_redraw()

## A voice next to the clock, the meters of the tent or a name that is being called out moves a little outward rather than down into the fight.
func _step_aside(r) -> void:
	var w = Story.world
	if w == null or not is_instance_valid(w) or not is_inside_tree():
		return
	var out := 4.0 if position.x > r.cam_x else -4.0
	var from := position.x
	for i in 12:
		var at := get_global_transform_with_canvas()
		var half: float = box.x * 0.5 * at.get_scale().x
		if w.hud.hangs_to(at.origin.x, half) == 0.0 and (under_card == -INF or at.origin.x - half >= w.hud.card_right()):
			return
		var next: float = position.x + out
		if next + box.x * 0.5 + 4.0 > r.cam_right() or next - box.x * 0.5 - 4.0 < r.cam_left():
			break
		position.x = next
	position.x = from

func rect() -> Rect2:
	return Rect2(position.x - box.x * 0.5, position.y - box.y, box.x, box.y)

## How far up it must go to leave the older bubbles readable; down where there is no picture left above them.
func _make_way(r, top: float) -> float:
	var up := 0.0
	var older: Array = []
	for b in r.bubbles:
		if b == self:
			break
		if is_instance_valid(b) and not b.is_queued_for_deletion() and absf(b.position.x - position.x) < (b.box.x + box.x) * 0.5 + 2.0:
			older.append(b.rect())
	for turn in older.size():
		for o in older:
			if position.y - up + GAP > o.position.y and position.y - up - box.y < o.end.y + GAP:
				up = position.y - (o.position.y - GAP)
	if position.y - up - box.y >= top - 0.5:
		return up
	var low := position.y
	for o in older:
		low = maxf(low, o.end.y + GAP + box.y)
	return position.y - low

## The highest and the lowest place where all of it can be read, in the room's own measure. Not above the picture nor under Nico's
## plate (a phone cuts the sky off, and up there is where Georgina Crane sits), and not behind a boss's bar.
func _in_sight() -> Vector2:
	var w = Story.world
	if w == null or not is_instance_valid(w) or not is_inside_tree():
		return Vector2(-INF, INF)
	var at := get_global_transform_with_canvas()
	var k := maxf(at.get_scale().y, 0.01)
	var low: float = 3.0 + (w.hud.bar_top.get_global_rect().end.y if w.hud.bar_top.visible else 0.0)
	for note in w.hud.toast_box.get_children() + [w.hud.hint_panel]:      # under a message, not behind it
		if note is Control and note.is_visible_in_tree() and note.modulate.a > 0.3 and absf(at.origin.x - note.get_global_rect().get_center().x) < box.x * 0.5 * k + note.size.x * 0.5 + 2.0:
			low = maxf(low, note.get_global_rect().end.y + 3.0)
	low = maxf(low, w.hud.hangs_to(at.origin.x, box.x * 0.5 * k) + 3.0)      # nor on the clock
	var plate: Control = w.hud.plate
	if plate.is_visible_in_tree() and plate.modulate.a > 0.1 and at.origin.x - box.x * 0.5 * k < plate.get_global_rect().end.x:
		low = maxf(low, maxf(plate.get_global_rect().end.y, w.hud.get_global_rect().position.y + w.hud.job.left_to()) + 3.0)
	if at.origin.x - box.x * 0.5 * k < w.hud.card_right():          # nor behind the name that has just been called out; there it stays until its end
		low = maxf(low, under_card + 3.0)
	var under: float = position.y + (w.hud.get_global_rect().end.y - 9.0 - at.origin.y) / k      # nor behind the strip with the buttons
	var bar: Control = w.hud.boss_box
	if bar.is_visible_in_tree() and absf(at.origin.x - bar.get_global_rect().get_center().x) < (box.x * k + bar.size.x) * 0.5 + 6.0:
		under = position.y + (bar.get_global_rect().position.y - 8.0 - at.origin.y) / k
	return Vector2(position.y + (low - at.origin.y) / k, under)

func _draw() -> void:
	var r := Rect2(-box.x * 0.5, -box.y, box.x, box.y)
	var from := spot.x if spot != Vector2.INF else (who.position.x if is_instance_valid(who) else position.x)
	var tip := clampf(from - position.x, r.position.x + 7.0, r.end.x - 7.0)
	var ink := Color(0.13, 0.09, 0.16)
	var mouth := 0.0
	var way := 1.0                     # the tail points down; up at a window whose voice had to go below the clock; from its very middle nowhere
	if spot != Vector2.INF and position.y - spot.y > 12.0:
		way = -1.0 if position.y - box.y > spot.y - 2.0 else 0.0
	if beside != 0 and is_instance_valid(who):
		mouth = clampf(who.position.y - who.z - who.cur_height() * 0.68 - position.y, 7.0 - box.y, -6.0)
	for grow in [1.2, 0.0]:
		var c := ink if grow > 0.0 else paper
		if beside != 0:
			var e := r.position.x + 1.0 if beside > 0 else r.end.x - 1.0
			draw_colored_polygon(PackedVector2Array([Vector2(e, mouth - 3.5 - grow), Vector2(e, mouth + 3.5 + grow), Vector2(e - beside * (6.0 + grow * 1.6), mouth)]), c)
		elif way != 0.0:
			var e := -1.0 if way > 0.0 else 1.0 - box.y
			draw_colored_polygon(PackedVector2Array([Vector2(tip - 3.5 - grow, e), Vector2(tip + 3.5 + grow, e), Vector2(tip, e + way * (6.0 + grow * 1.6))]), c)
		var s := StyleBoxFlat.new()
		s.bg_color = c
		s.set_corner_radius_all(4 + int(grow))
		s.anti_aliasing_size = 0.6
		draw_style_box(s, r.grow(grow))
