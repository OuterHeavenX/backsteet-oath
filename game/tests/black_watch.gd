extends Node
## Stands beside every suite of act4_base.gd. A menu that lies under something dark is a black screen for whoever plays, and a test that
## presses its buttons by their names never notices. A fade has a second to lift; after that it is a failure, told once for each menu.
## Without a menu the window may be dark while the next room is built or somebody talks in the dark; eight seconds of it are too many.

const LONG := 480

var test: Node
var dark_for := 0                 # ticks that something dark has been lying over the open menu
var _night := 0                   # ticks that the whole window has been black
var _told := 0                    # the menu that has been told already

func of(t: Node) -> Node:
	test = t
	name = "BlackWatch"
	process_mode = Node.PROCESS_MODE_ALWAYS
	return self

func _physics_process(_d: float) -> void:
	if Engine.get_physics_frames() % 10 != 0:
		return
	var w = test.w
	if w == null or not is_instance_valid(w) or not w.is_inside_tree():
		dark_for = 0
		_night = 0
		return
	var m = w.top_menu()
	if m == null or not is_instance_valid(m) or m.get_canvas_layer_node() == null:
		dark_for = 0
		_night = _night + 10 if _over(4, 0.95) != "" and not w.dialogue.active else 0
		if _night == LONG:
			test.check(false, "a black screen: %d seconds in %s, %s" % [LONG / 60, GameState.room, _over(4, 0.95)])
		return
	_night = 0
	var over := _over(m.get_canvas_layer_node().layer, 0.1)
	dark_for = dark_for + 10 if over != "" else 0
	if dark_for >= 60 and _told != m.get_instance_id():
		_told = m.get_instance_id()
		test.check(false, "a black screen: %s in %s lies under %s" % [m.get_script().get_global_name(), GameState.room, over])

## What covers the whole window above this layer with something dark ("" = nothing does).
func _over(layer: int, least: float) -> String:
	for l in get_tree().root.find_children("*", "CanvasLayer", true, false):
		if l.layer <= layer or not l.visible:
			continue
		for c in l.get_children():
			if c is ColorRect and c.visible and c.anchor_right >= 1.0 and c.anchor_bottom >= 1.0 and c.color.v < 0.4 and c.color.a * c.modulate.a > least:
				return "layer %d of %s (%d %%)" % [l.layer, l.get_parent().name, roundi(100.0 * c.color.a * c.modulate.a)]
	return ""
