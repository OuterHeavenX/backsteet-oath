extends Node
## Finds what is loaded while somebody plays (a browser stands still for it). HOT=1 before a suite of `after_*` puts this node beside the
## world; together with `godot --verbose`, which names every file it loads, the lines that begin with @@ say when it was: @@ dark = the
## screen is black or a talk is on, @@ play <job> <piece> = he can be hit. Every job begins with empty shelves, as in a game that was
## just opened. A tick that took longer than HOT_MS (15) while he plays is named as well: @@ slow. What stands before a piece begins is
## added up: @@ curtain <the longest step> <all steps over 20 ms together>, in milliseconds.

var _was := ""
var _job := 0
var _t0 := 0
var _end: Node
var _last := 0                       # when the tick before this one began
var _longest := 0.0
var _sum := 0.0

class Last extends Node:
	var hot: Node
	func _physics_process(_d: float) -> void:
		hot.tick_over()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_physics_priority = -10000
	_end = Last.new()
	_end.hot = self
	_end.process_mode = Node.PROCESS_MODE_ALWAYS
	_end.process_physics_priority = 10000
	add_child(_end)

func where() -> String:
	var w: Node = Story.world
	if w == null or not is_instance_valid(w) or w.room == null or w.transitioning or SceneFlow.is_black():
		return "dark"
	var j: Node = After.job
	if j == null:
		return "dark" if w.dialogue_active() or w.top_menu() != null else "free %s" % w.room.room_id
	match str(j.name):
		"calls":
			return "play call %s %s" % [j.row.get("id", ""), j.row.get("kind", "")] if j.state == "call" and not w.dialogue_active() else ("late" if j.state == "over" else "dark")
		"bigtop":
			return "play tent %d %s" % [j.no, "bout%d" % j.bout] if j.state in ["bout", "guest", "ring"] else ("dark" if j.state == "curtain" else "late")
		"line":
			if j._black != null and j._black.get_child(0).color.a > 0.99:
				return "dark"
			return "play stop %s" % (j.stop.id if not j.stop is LinePlatform else "%s_%s" % [w.room.room_id, j.stop.kind]) if j.stop != null else "late"
	return "late"

func _physics_process(_d: float) -> void:
	var j := After.job.get_instance_id() if After.job != null else 0
	if j != _job:
		_job = j
		if j != 0:
			SpriteLib._tex.clear()
			SpriteLib._chars.clear()
			Audio._cache.clear()
			Ahead._held.clear()
			Ahead.start_over()
	var now := where()
	var step := (Time.get_ticks_usec() - _last) / 1000.0
	_last = Time.get_ticks_usec()
	if j != 0 and step > 20.0 and _was == "dark":
		_longest = maxf(_longest, step)
		_sum += step
	if now.begins_with("play") and _was == "dark":
		print("@@ curtain %.0f %.0f  %s" % [_longest, _sum, now])
		_longest = 0.0
		_sum = 0.0
	if now != _was:
		_was = now
		print("@@ ", now)
	_t0 = Time.get_ticks_usec()

func tick_over() -> void:
	var ms := (Time.get_ticks_usec() - _t0) / 1000.0
	if ms > float(OS.get_environment("HOT_MS") if OS.get_environment("HOT_MS") != "" else "15") and _was.begins_with("play"):
		print("@@ slow %.1f" % ms)
