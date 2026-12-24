extends Node
## Stands beside every suite of act4_base.gd and looks for what no test notices that presses its buttons by their names: a menu that lies
## under something dark or is not there to be seen, a game that stands still without a menu, a window that stays black. Told once each.
## A fade has a second to lift. Without a menu the window may be dark while the next room is built or somebody talks in the dark; eight
## seconds of it are too many. And while he plays (no menu, no box, no scene) he has to see himself, what he holds and how he is, and
## time has to run: five seconds without one of them are told, or without the stick. A figure or a thing that has to be drawn as a plain
## block, because its picture is missing or it was called by a wrong name, is told at once.

const LONG := 480
const PLAY := 300

var test: Node
var dark_for := 0                 # ticks that the open menu could not be seen
var _night := 0                   # .. that the whole window has been black
var _still := 0                   # .. that the game has been paused for nothing
var _told := 0                    # the menu that has been told already
var _miss := {}                   # .. that something has been missing in free play: {what: ticks}
var _seen := 0                    # so many stand-ins have been told (plain blocks for a picture that is not there)

func of(t: Node) -> Node:
	test = t
	name = "BlackWatch"
	process_mode = Node.PROCESS_MODE_ALWAYS
	return self

func _physics_process(_d: float) -> void:
	if Engine.get_physics_frames() % 10 != 0:
		return
	while _seen < SpriteLib.stand_ins.size():
		_seen += 1
		if not "test_" in str(SpriteLib.stand_ins[_seen - 1]):      # (a test's own cake needs none)
			test.check(false, "a stand-in: no picture for %s (%s)" % [SpriteLib.stand_ins[_seen - 1], GameState.room])
	var w = test.w
	if w == null or not is_instance_valid(w) or not w.is_inside_tree():
		_miss.clear()
		dark_for = 0
		_night = 0
		_still = 0
		return
	var m = w.top_menu()
	_play(w, _lacks(w) if m == null else {})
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

## What is missing in free play, by name. Nothing is asked while something else has the screen: a menu, a box, a scene (Story.busy: the
## evening at the fair draws the two of them in one picture and hides the plate).
func _lacks(w) -> Dictionary:
	var r = w.room
	if get_tree().paused or Story.busy or w.transitioning or w.defeated or w.dialogue.active or r == null or not is_instance_valid(r) or r.cutscene or SceneFlow._rect.color.a > 0.05:
		return {}
	var p = r.player
	if p == null or not is_instance_valid(p) or p.dead:
		return {}
	var out := {}
	if not p.control_enabled:
		out["he cannot move, and nothing is going on"] = true
	if not p.is_visible_in_tree() or p.modulate.a * p.self_modulate.a * p.visual.modulate.a < 0.25:
		out["Nico is not to be seen"] = true
	if p.position.x < r.cam_left() - 4.0 or p.position.x > r.cam_right() + 4.0:
		out["Nico is outside of the picture"] = true
	if p.held != "" and not p.weapon_spr.visible:
		out["he holds something that is not to be seen (%s)" % p.held] = true
	if (not w.hud.is_visible_in_tree() or w.hud.plate.modulate.a < 0.5 or not w.hud.plate.visible) and not (w.hud.hush and After.job != null):      # (counting stars wants no plate)
		out["his health is not to be seen"] = true
	if Engine.time_scale < 0.95:
		out["time runs slowly"] = true
	if w.touch.hidden_for_menu or w.touch.visible and (w.touch.blocked or w.touch.fade < 0.9):
		out["the buttons on the screen are hidden"] = true
	return out

func _play(w, lacks: Dictionary) -> void:
	for what in _miss.keys():
		if not lacks.has(what):
			_miss.erase(what)
	for what in lacks:
		_miss[what] = int(_miss.get(what, 0)) + 10
		if _miss[what] == PLAY:
			test.check(false, "five seconds of play in %s, and %s (job %s, %s)" % [GameState.room, what, After.job.name if After.job != null else "none", w.room.player.state])

## What covers the whole window above this layer with something dark ("" = nothing does).
func _over(layer: int, least: float) -> String:
	for l in get_tree().root.find_children("*", "CanvasLayer", true, false):
		if l.layer <= layer or not l.visible:
			continue
		for c in l.get_children():
			if c is ColorRect and c.visible and c.anchor_right >= 1.0 and c.anchor_bottom >= 1.0 and c.color.v < 0.4 and c.color.a * c.modulate.a > least:
				return "layer %d of %s (%d %%)" % [l.layer, l.get_parent().name, roundi(100.0 * c.color.a * c.modulate.a)]
	return ""
