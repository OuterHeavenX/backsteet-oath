extends Node
## Screen fades and top-level scene changes (title <-> world <-> credits).

var _layer: CanvasLayer
var _rect: ColorRect
var _wipe: ShaderMaterial        # the pattern the dark comes and goes in; light only fades
var busy := false
const WIPE_SHADER := """shader_type canvas_item;
uniform sampler2D mask : filter_linear;
void fragment() {
	float p = COLOR.a;
	float m = texture(mask, UV).r;
	float a = smoothstep(m - 0.12, m, p * 1.12);
	COLOR = vec4(COLOR.rgb, a);
}
"""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_layer = CanvasLayer.new()
	_layer.layer = 120
	add_child(_layer)
	_rect = ColorRect.new()
	_rect.color = Color(0.06, 0.04, 0.08, 0.0)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_layer.add_child(_rect)
	# Patterned wipe: the fade alpha drives a reveal threshold over a greyscale mask (ui2/wipe.png).
	var mask := SpriteLib.tex("res://assets/ui2/wipe.png")
	if mask:
		var sh := Shader.new()
		sh.code = WIPE_SHADER
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("mask", mask)
		_rect.material = m
		_wipe = m
	if LoadMarks.wanted():   # load-test timing markers (?bo_debug / -- --bo-debug only)
		add_child(LoadMarks.new())

const DARK := Color(0.06, 0.04, 0.08)

## `col` is another colour than the usual dark one: a scene that ends in light goes to white. fade_in opens out of the same colour.
func fade_out(t: float = 0.3, col: Color = DARK) -> void:
	_rect.color = Color(col, _rect.color.a)
	_rect.material = _wipe if col == DARK else null
	_rect.mouse_filter = Control.MOUSE_FILTER_STOP
	await _fade(1.0, t)

func fade_in(t: float = 0.3) -> void:
	if await _fade(0.0, t):
		_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE

## The light is on, now, whatever was about to get dark.
func light() -> void:
	_asked += 1
	_rect.color.a = 0.0
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE

## Only the fade that was asked for last paints. One that is still under way ends in its own time, because somebody waits for it, but
## it cannot make the screen dark again after a later one has brought the light back. True = it was the last.
var _asked := 0
func _fade(to: float, t: float) -> bool:
	_asked += 1
	var me := _asked
	var tw := create_tween()
	tw.tween_method(_paint.bind(me), _rect.color.a, to, t)
	await tw.finished
	return me == _asked

func _paint(a: float, who: int) -> void:
	if who == _asked:
		_rect.color.a = a

## For the one thing that is still to be seen when the screen is dark.
func top_layer() -> CanvasLayer:
	return _layer

func is_black() -> bool:
	return _rect.color.a > 0.99

## Leaves the game as it is, also while the screen is black between two rooms. An evening's job ends here and now: whatever still waits in
## it for its next second must not wake up when the street is gone.
func to_title() -> void:
	busy = false
	After.drop()
	goto("res://scenes/title.tscn", 0.0 if is_black() else 0.35)

func goto(scene_path: String, t: float = 0.35) -> void:
	if busy:
		return
	busy = true
	await fade_out(t)
	if scene_path.ends_with("world.tscn") and not await Packs.need(GameState.room, true):
		scene_path = "res://scenes/title.tscn"       # no connection, and the player does not want to wait for it
	get_tree().paused = false
	get_tree().change_scene_to_file(scene_path)
	await get_tree().process_frame
	await get_tree().process_frame
	busy = false
	await fade_in(t)
