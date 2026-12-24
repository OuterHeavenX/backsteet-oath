extends Node
## PHOTOS=<folder>: photographs of whatever a suite of act4_base.gd does, taken by themselves: each kind of menu, scenes, boxes, jobs and
## free play. For looking at afterwards; what a test finds right can still look wrong. Needs a window (xvfb-run, without --headless).
## Between the photographs nothing is drawn, so a run is about as quick as one without a window.

const AGAIN := 1500              # ticks between two photographs of the same kind of thing
const MOST := 16                 # in one part of a suite

var test: Node
var folder := ""
var _part := ""
var _n := 0
var _what := ""                  # what is to be seen, and for how many ticks already
var _since := 0
var _last := {}                  # kind: tick of its last photograph
var _busy := false

func of(t: Node, to: String) -> Node:
	test = t
	folder = to
	name = "Photographer"
	process_mode = Node.PROCESS_MODE_ALWAYS
	return self

func _physics_process(_d: float) -> void:
	if _busy:
		return
	RenderingServer.render_loop_enabled = false
	if test.now_part != _part:
		_part = test.now_part
		_n = 0
		_last.clear()
	var what := _kind()
	_since = _since + 1 if what == _what else 0
	_what = what
	if what == "" or _n >= MOST or _since < (16 if what.begins_with("menu") else 70) or Engine.get_physics_frames() - int(_last.get(what, -AGAIN)) < AGAIN:
		return
	if not what.begins_with("menu") and test.get_node("BlackWatch")._over(4, 0.05) != "":
		_since = 60                  # a curtain is on its way
		return
	_last[what] = Engine.get_physics_frames()
	_n += 1
	_busy = true
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%s.%s.%02d.%s.jpg" % [folder, test.scene_file_path.get_file().trim_suffix("_tests.tscn"), _part, _n, what], 0.8)
	RenderingServer.render_loop_enabled = false
	_busy = false

func _kind() -> String:
	var w = test.w
	if w == null or not is_instance_valid(w) or not w.is_inside_tree() or w.room == null or not is_instance_valid(w.room):
		return ""
	var m = w.top_menu()
	if m != null and is_instance_valid(m):
		return "menu_%s" % m.get_script().get_global_name()
	if SceneFlow._rect.color.a > 0.05 or w.transitioning:
		return ""
	var where: String = GameState.room
	if w.dialogue.active:
		return "box_" + where
	if w.room.cutscene or Story.busy:
		return "scene_" + where
	return "%s_%s" % [After.job.name if After.job != null else "play", where]
