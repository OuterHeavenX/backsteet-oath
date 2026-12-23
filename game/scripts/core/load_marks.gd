class_name LoadMarks
extends Node
## Debug-only timing markers for the load tests (tools/webtest/load_test.js). SceneFlow creates this node only
## when the page URL contains `bo_debug` (web) or the game is started with `-- --bo-debug` (desktop), so it
## costs players nothing. One console line per milestone, once per scene:
##   BO_MARK title_ready ms=<engine msec>    the title screen has drawn its first frames
##   BO_MARK world_ready ms=...              a room is built and has drawn its first frames
##   BO_MARK dialogue ms=...                 a dialogue box is open (the load test skips the intro here)
##   BO_MARK control ms=...                  the player can act: no fade, cutscene, dialogue, menu or input lock
## And whenever another menu has come to rest:
##   BO_MENU <class> [["words", x, y], ..]   what can be pressed in it, each with its middle in the game's units

var _scene_id := 0
var _frames := 0
var _done: Dictionary = {}
var _menu_id := 0
var _menu_t := 0

static func wanted() -> bool:
	if OS.has_feature("web"):
		var q = JavaScriptBridge.eval("window.location.search", true)
		return q != null and "bo_debug" in str(q)
	return "--bo-debug" in OS.get_cmdline_user_args()

## A marker from somewhere else in the game (the second file of the web version has arrived).
static func note(name: String) -> void:
	if wanted():
		print("BO_MARK %s ms=%d" % [name, Time.get_ticks_msec()])

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	# debug exports with the tests inside (tools/export_web.py --debug --tests): `bo_test=shots` starts that one instead of the title
	if OS.has_feature("web") and OS.is_debug_build():
		var q := str(JavaScriptBridge.eval("window.location.search", true))
		var path := "res://tests/%s.tscn" % q.get_slice("bo_test=", 1).get_slice("&", 0) if "bo_test=" in q else ""
		if path != "" and ResourceLoader.exists(path):
			var env = JSON.parse_string(str(JavaScriptBridge.eval("JSON.stringify(window.__env || {})", true)))      # what stands before a command elsewhere (ONLY=.. COUNT=..)
			if env is Dictionary:
				for k in env:
					OS.set_environment(str(k), str(env[k]))
			get_tree().change_scene_to_file.call_deferred(path)

func _mark(name: String) -> void:
	if _done.has(name):
		return
	_done[name] = true
	print("BO_MARK %s ms=%d" % [name, Time.get_ticks_msec()])

func _process(_d: float) -> void:
	var sc := get_tree().current_scene
	if sc == null:
		return
	if sc.get_instance_id() != _scene_id:
		_scene_id = sc.get_instance_id()
		_frames = 0
		_done.clear()
	_frames += 1
	if _frames < 3:          # let the scene draw before calling it ready
		return
	if sc.scene_file_path.ends_with("title.tscn"):
		_mark("title_ready")
		return
	var room = sc.get("room")
	if room == null or not is_instance_valid(room) or room.get("player") == null or room.player == null:
		return
	_mark("world_ready")
	_menu(sc.top_menu())
	if sc.dialogue_active():
		_mark("dialogue")
	var p = room.player
	if get_tree().paused or SceneFlow.busy or sc.transitioning or room.cutscene or sc.dialogue_active():
		return
	if not p.control_enabled or p.input_lock > 0 or not sc.menus.is_empty():
		return
	_mark("control")

func _menu(m: Control) -> void:
	var id := m.get_instance_id() if is_instance_valid(m) else 0
	_menu_t = _menu_t + 1 if id == _menu_id else 0
	_menu_id = id
	if id == 0 or _menu_t != 40:
		return
	var rows: Array = []
	for b in m.find_children("*", "BaseButton", true, false):
		if b.is_visible_in_tree() and not b.disabled:
			var c: Vector2 = b.get_global_rect().get_center()
			rows.append([str(b.get("text")), int(c.x), int(c.y)])
	var kind: Script = m.get_script()
	while kind.get_global_name() == &"" and kind.get_base_script() != null:      # a board of its own is still a CardBoard
		kind = kind.get_base_script()
	print("BO_MENU %s %s" % [kind.get_global_name(), JSON.stringify(rows)])
