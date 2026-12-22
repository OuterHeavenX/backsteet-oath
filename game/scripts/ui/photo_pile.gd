class_name PhotoPile
extends Control
## The pictures of the ending cards: photographs with a white edge that fall on top of each other over the darkened view.
## One comes with every line whose fourth part names a picture ({"picture": "tess_wheel"}); a line without one leaves the
## pile as it is. Painted by tools/scenery (cards), 1280 x 800 pixels, shown 320 x 200 units large and more where there is room.

const DIR := "res://assets/cards/"
const PHOTO := Vector2(320, 200)
const EDGE := 7.0
const KEEP := 4                    # so many lie on the pile, the ones below cannot be seen
const TILT := [-1.6, 1.9, -0.7, 2.4, -2.2, 0.9]            # degrees, one after the other
const SHIFT := [Vector2(-3, 1), Vector2(5, -2), Vector2(-7, -1), Vector2(2, 2), Vector2(7, 1)]

var talk: DialogueBox              # whose lines bring the pictures; the pile lies in the middle of what is free above its panel
var still := false                 # setting "fewer flashes": the pictures change without falling
var pile: Array = []               # Photo
var shade: ColorRect
var count := 0
var _light: Sprite2D
var _foot := 0.0

static func has(id: String) -> bool:
	return id != "" and ResourceLoader.exists(DIR + id + ".webp")

static func picture_of(line: Array) -> String:
	return str(line[3].get("picture", "")) if line.size() > 3 and line[3] is Dictionary else ""

## Is there anything to show for these lines?
static func wanted(lines: Array) -> bool:
	return lines.any(func(l): return has(picture_of(l)))

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade = ColorRect.new()
	shade.color = Color(0.05, 0.03, 0.09, 0.0)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)

func follow(box: DialogueBox) -> void:
	talk = box
	box.line_shown.connect(_on_line)

func _on_line(_notes: Dictionary) -> void:
	if talk.idx < talk.lines.size():
		var id := picture_of(talk.lines[talk.idx])
		if has(id):
			put(id)

func put(id: String) -> void:
	if not pile.is_empty() and pile[-1].id == id:
		return
	var ph := Photo.new()
	ph.id = id
	ph.texture = load(DIR + id + ".webp")
	ph.tilt = deg_to_rad(TILT[count % TILT.size()])
	ph.shift = SHIFT[count % SHIFT.size()]
	ph.still = still
	add_child(ph)
	pile.append(ph)
	count += 1
	while pile.size() > KEEP:
		pile.pop_front().queue_free()
	_lay()
	Audio.sfx("paper", -7.0)

func _process(dt: float) -> void:
	shade.color.a = move_toward(shade.color.a, 0.5 if not pile.is_empty() else 0.0, dt * 0.8)
	_lay()

## The middle of the free space, as large as it allows.
func _lay() -> void:
	if talk and is_instance_valid(talk) and talk.panel.is_visible_in_tree():
		_foot = talk.panel.get_global_rect().position.y - get_global_rect().position.y
	elif _foot <= 0.0:
		_foot = size.y - 96.0
	var free := Vector2(size.x - 40.0, _foot - 14.0)
	var whole := PHOTO + Vector2(EDGE, EDGE) * 2.0 + Vector2(12, 16)         # with room for the tilt
	var k := clampf(minf(free.x / whole.x, free.y / whole.y), 0.6, 1.7)
	for ph in pile:
		ph.middle = Vector2(size.x * 0.5, 7.0 + (_foot - 14.0) * 0.5)
		ph.grow = k
		ph.place()

## One light in the last picture stays on while the screen goes black (`<id>_light.webp`: the same picture with nothing but
## the light). `layer` lies over the black.
func leave_a_light(layer: CanvasLayer) -> void:
	if pile.is_empty() or not has(pile[-1].id + "_light"):
		return
	var top: Photo = pile[-1]
	_light = Sprite2D.new()
	_light.texture = load(DIR + top.id + "_light.webp")
	var part := top.part()
	_light.region_enabled = true
	_light.region_rect = part
	_light.transform = top.get_global_transform().scaled_local(PHOTO / part.size)
	layer.add_child(_light)

func light_out(secs: float = 1.5) -> void:
	if _light == null or not is_instance_valid(_light):
		return
	await get_tree().create_timer(secs).timeout
	var tw := _light.create_tween()
	tw.tween_property(_light, "modulate:a", 0.0, 0.9)
	await tw.finished

func _exit_tree() -> void:
	if _light and is_instance_valid(_light):
		_light.queue_free()

## One photograph: paper, picture, a hair of shadow round it. The view creeps in while one looks at it.
class Photo extends Node2D:
	const FALL := 0.42

	var id := ""
	var texture: Texture2D
	var tilt := 0.0
	var shift := Vector2.ZERO
	var middle := Vector2.ZERO
	var grow := 1.0
	var still := false
	var t := 0.0
	var paper: StyleBoxFlat

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		paper = StyleBoxFlat.new()
		paper.bg_color = Color(0.985, 0.965, 0.925)
		paper.set_corner_radius_all(2)
		paper.shadow_color = Color(0.02, 0.01, 0.05, 0.45)
		paper.shadow_size = 7
		paper.shadow_offset = Vector2(1.5, 4)
		paper.anti_aliasing_size = 0.7

	func _process(dt: float) -> void:
		t += dt
		place()
		queue_redraw()

	func place() -> void:
		var f := 1.0 if still else clampf(t / FALL, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - f, 3.0)
		position = middle + shift * grow + Vector2(26.0, -34.0) * (1.0 - e)
		rotation = tilt + (1.0 - e) * 0.16
		scale = Vector2.ONE * grow * (1.0 + 0.16 * (1.0 - e))
		modulate.a = clampf(t / (0.5 if still else 0.16), 0.0, 1.0)

	## What is seen of the picture just now, in its own pixels.
	func part() -> Rect2:
		var whole := texture.get_size()
		var seen := whole * (1.0 if still else lerpf(1.0, 0.945, smoothstep(0.0, 14.0, t)))
		return Rect2((whole - seen) * 0.5, seen)

	func _draw() -> void:
		var half := PHOTO * 0.5
		draw_style_box(paper, Rect2(-half - Vector2(EDGE, EDGE), PHOTO + Vector2(EDGE, EDGE) * 2.0))
		if texture:
			draw_texture_rect_region(texture, Rect2(-half, PHOTO), part())
		# the picture's own edge: also smooths the steps of a tilted border
		draw_polyline(PackedVector2Array([-half, Vector2(half.x, -half.y), half, Vector2(-half.x, half.y), -half]), Color(0.16, 0.11, 0.20, 0.55), 0.8, true)
