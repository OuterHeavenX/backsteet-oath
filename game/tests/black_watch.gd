extends Node
## Stands beside every suite of act4_base.gd and looks for what no test notices that presses its buttons by their names: a menu that lies
## under something dark or is not there to be seen, a game that stands still without a menu, a window that stays black. Told once each.
## A fade has a second to lift. Without a menu the window may be dark while the next room is built or somebody talks in the dark; eight
## seconds of it are too many.

const LONG := 480

var test: Node
var dark_for := 0                 # ticks that the open menu could not be seen
var _night := 0                   # .. that the whole window has been black
var _still := 0                   # .. that the game has been paused for nothing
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
		_still = 0
		return
	var m = w.top_menu()
	if m == null or not is_instance_valid(m) or m.get_canvas_layer_node() == null:
		dark_for = 0
		_night = _night + 10 if _over(4, 0.95) != "" and not w.dialogue.active else 0
		_still = _still + 10 if get_tree().paused else 0
		if _night == LONG:
			test.check(false, "a black screen: %d seconds in %s, %s" % [LONG / 60, GameState.room, _over(4, 0.95)])
		if _still == 120:
			test.check(false, "a picture that stands still: paused in %s, and no menu is open" % GameState.room)
		return
	_night = 0
	_still = 0
	var why := _over(m.get_canvas_layer_node().layer, 0.1)
	if why != "":
		why = "lies under " + why
	elif not m.is_visible_in_tree() or m.modulate.a < 0.1:
		why = "is not to be seen"
	dark_for = dark_for + 10 if why != "" else 0
	if dark_for >= 60 and _told != m.get_instance_id():
		_told = m.get_instance_id()
		test.check(false, "a black screen: %s in %s %s" % [m.get_script().get_global_name(), GameState.room, why])

## What covers the whole window above this layer with something dark ("" = nothing does).
func _over(layer: int, least: float) -> String:
	for l in get_tree().root.find_children("*", "CanvasLayer", true, false):
		if l.layer <= layer or not l.visible:
			continue
		for c in l.get_children():
			if c is ColorRect and c.visible and c.anchor_right >= 1.0 and c.anchor_bottom >= 1.0 and c.color.v < 0.4 and c.color.a * c.modulate.a > least:
				return "layer %d of %s (%d %%)" % [l.layer, l.get_parent().name, roundi(100.0 * c.color.a * c.modulate.a)]
	return ""
