extends Node
## Somebody leaves in the middle of whatever a suite is playing: every part of every suite that extends act4_base.gd is a situation to
## leave from. What the game's own code still does afterwards, with the street gone, is what this is about: a scene that waits for a
## second and then speaks to a room that no longer exists ends the whole game (outside of the editor a call on a freed object is a crash).
##
##   QUIT=<seed> HOW=title ONLY=<part> godot --headless --fixed-fps 60 res://tests/<suite>.tscn
##
##   HOW=title    pause menu, Quit to Title, yes; twelve seconds of the title; Continue
##   HOW=give_up  pause menu, the button of the evening's job (hang up, leave the ring, get off the train), yes
##   HOW=down     he is knocked out, and TRY AGAIN or the way to the hub if anybody asks
##   HOW=new      to the title as above, and there a new game: it has to begin like one that is begun in a game just opened
##   HOW=load     .. or another saved game (WITH=<file>, else the Underline save of 1.8.0)
##   BASE=<file>  what the inside of such a fresh game looks like (every variable of the autoloads and their parts); written by a run
##                without a suite: HOW=new BASE=<file> .. res://tests/fresh_start.tscn. The others print what differs as LEFT lines.
##   MOST=6000    the moment is drawn between 30 and so many of the ticks in which the pause menu can be opened; short ones more often
##
## Afterwards the game has to be there as if nothing had been: no job, no scene without an end, no dark, no veil, the sound as before, and
## Nico walks when a direction is held. The suite itself is gone by then, so nothing it does can be mistaken for the game.
## Prints QUITTESTS: n passed, m failed. A part that is over before the moment has come prints its own result and no QUIT line.

const TITLE := "res://scenes/title.tscn"

var suite: Node
var how := "title"
var wait := 0
var busy_only := true                # mostly he leaves while something is going on: a job, a scene, a fight
var passes := 0
var fails := 0
var where := ""
var _open := 0
var _begun := false
var _sound: Array = []
var _roots: Array = []

func of(t: Node) -> Node:
	suite = t
	name = "Quitter"
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.get_environment("HOW") != "":
		how = OS.get_environment("HOW")
	var r := RandomNumberGenerator.new()
	r.seed = hash("%s %s %s %s" % [OS.get_environment("QUIT"), t.name, OS.get_environment("ONLY"), how])
	var most := float(OS.get_environment("MOST")) if OS.get_environment("MOST") != "" else 6000.0
	wait = int(exp(lerpf(log(30.0), log(most), r.randf())))
	busy_only = r.randf() < 0.85
	return self

func _ready() -> void:
	if suite == null:
		_fresh()
		return
	_sound = _buses()
	for n in get_tree().root.get_children():
		if n != suite and n != self:
			_roots.append(n)

func _physics_process(_d: float) -> void:
	if _begun or suite == null or not is_instance_valid(suite):
		return
	var w = suite.get("w")
	if w == null or not is_instance_valid(w) or not w.is_inside_tree() or w.is_queued_for_deletion() or not w.can_open_menu():
		return
	if how == "give_up" and (After.job == null or After.job.quit_word() == ""):
		return
	if how == "down" and (w.room.player == null or not w.room.combat_active() and After.job == null):
		return
	if busy_only and After.job == null and not Story.busy and not w.room.combat_active():
		return
	_open += 1
	if _open >= wait:
		_begun = true
		_leave(w)

func check(c: bool, n: String) -> void:
	if c:
		passes += 1
	else:
		fails += 1
		print("FAIL: ", n, "   (left from: ", where, ")")

func _leave(w: Node) -> void:
	where = "%s, tick %d, %s, job %s %s, %s%s%s" % [how, _open, w.room.room_id, _name_of(After.job), _step_of(After.job), GameState.stage,
			", a scene" if Story.busy else "", ", a fight" if w.room.combat_active() else ""]
	print("QUIT ", where)
	suite.hands_off()
	SceneFlow.busy = false                    # suites keep the scenes of the city out that way
	get_tree().paused = false
	get_tree().current_scene = w
	suite.queue_free()
	await _ticks(2)
	if not is_instance_valid(w) or w.room == null:
		check(false, "the street is still there")
		return _end()
	match how:
		"title", "new", "load":
			if not await _to_the_title(w):
				return _end()
		"give_up":
			await _give_up(w)
		"down":
			await _down(w)
	if how == "title" and After.job != null and After.job == After.parts.get("opening"):
		await _the_day()
		return _end()
	await _calm(9000)
	if how == "title" and _goes_on():         # the line and the tent go on from their last pause: he gets off, and that is that
		where += ", and it went on as %s %s" % [_name_of(After.job), _step_of(After.job)]
		print("ON ", where)
		await _give_up(_world())
		await _calm(9000)
	if OS.get_environment("BASE") != "" and how in ["new", "load"]:
		_compare()
	_judge()
	await _walk()
	_end()

## False = there is no way on from the title: he has never been saved, or it did not come to that.
func _to_the_title(w: Node) -> bool:
	var m = await _pause(w)
	check(m is PauseMenu, "the pause menu opens")
	if not m is PauseMenu:
		return false
	m._quit()
	await _yes(w)
	check(await _till(func(): return get_tree().current_scene != null and get_tree().current_scene.scene_file_path == TITLE and not SceneFlow.busy, 1200), "the title comes")
	await _ticks(700)
	check(_veils().is_empty(), "nothing lies over the title: %s" % [_veils()])
	check(After.job == null, "no evening's job goes on behind the title (%s)" % _name_of(After.job))
	check(_loud().is_empty(), "the sound is as before at the title: %s" % [_loud()])
	if how == "title" and not SaveService.any_save():
		return false
	return await _from_the_title()

func _from_the_title() -> bool:
	var t = get_tree().current_scene
	match how:
		"title":
			t._continue()
		"new":
			t.start_new_game(3)
		"load":
			var from := OS.get_environment("WITH") if OS.get_environment("WITH") != "" else "res://tests/fixtures/saves_1_8_0/save_underline.json"
			var f := FileAccess.open(SaveService.slot_path(3), FileAccess.WRITE)
			f.store_string(FileAccess.get_file_as_string(from))
			f.close()
			check(SaveService.load_game(3), "the other game can be read")
			t.start_loaded_game()
	var back := await _till(func(): return _world() != null, 2400)
	check(back, "the street comes (%s)" % how)
	return back

# ---------------------------------------------------------------- another game in the same sitting
## A game just opened, and nothing before it.
func _fresh() -> void:
	how = OS.get_environment("HOW")
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	get_parent().remove_child.call_deferred(self)
	await tree_exited
	Engine.get_main_loop().root.add_child(self)
	get_tree().change_scene_to_file(TITLE)
	await _ticks(60)
	await _from_the_title()
	await _calm(9000)
	var f := FileAccess.open(OS.get_environment("BASE"), FileAccess.WRITE)
	f.store_string(JSON.stringify(_inside(), "  "))
	f.close()
	print("QUITTESTS: 1 passed, 0 failed")
	get_tree().quit()

func _compare() -> void:
	var base = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("BASE")))
	var now := _inside()
	for k in now:
		if not base.has(k):
			print("LEFT %s: (not there) | %s" % [k, str(now[k]).left(160)])
		elif str(base[k]) != str(now[k]):
			print("LEFT %s: %s | %s" % [k, str(base[k]).left(160), str(now[k]).left(160)])

## Every variable of a script behind an autoload or one of its parts, in words. A thing that lives is only its class, one that is gone "gone".
func _inside() -> Dictionary:
	for host in [Act4, After]:
		while host.warm_up():
			pass
	var out := {}
	for n in get_tree().root.get_children():
		if n != self and n != Content and n != get_tree().current_scene and not n.is_queued_for_deletion():
			_look_into(n, str(n.name), out, 0)
	return out

func _look_into(o: Object, path: String, out: Dictionary, depth: int) -> void:
	for p in o.get_property_list():
		if not p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
			continue
		var v = o.get(p.name)
		if is_instance_valid(v) and v is RefCounted and not v is Resource and v.get_script() != null and depth < 3:
			_look_into(v, path + "." + p.name, out, depth + 1)
		else:
			out[path + "." + p.name] = _word(v, 0)
	if o is Node and depth < 3:
		for c in o.get_children():
			if c.get_script() != null and not c.is_queued_for_deletion():
				_look_into(c, path + "/" + str(c.name).get_slice("@", 0) if not str(c.name).begins_with("@") else path + "/@" + str(c.get_script().resource_path).get_file(), out, depth + 1)

func _word(v, depth: int) -> String:
	match typeof(v):
		TYPE_OBJECT:
			if not is_instance_valid(v):
				return "null" if v == null else "gone"
			return "<%s>" % (str(v.get_script().resource_path).get_file() if v.get_script() != null else v.get_class())
		TYPE_CALLABLE, TYPE_SIGNAL, TYPE_RID:
			return "<%s>" % type_string(typeof(v))
		TYPE_ARRAY:
			return "[" + ", ".join(v.map(func(x): return _word(x, depth + 1))) + "]" if depth < 5 else "[..]"
		TYPE_DICTIONARY:
			var bits: Array = []
			if depth < 5:
				for k in v:
					bits.append(_word(k, depth + 1) + ": " + _word(v[k], depth + 1))
				bits.sort()
			return "{" + ", ".join(bits) + "}"
	return str(v)

## Opening Day has no way out but the evening: its step begins again, and it goes on from there (after_opening plays it to its end).
func _the_day() -> void:
	var from := int(After.parts.opening.book().get("day", 0))
	var seen := {}
	for i in 1800:
		if i % 8 == 7 and _world() != null:
			await _get_on(_world(), i + 1)
			seen[[_world().room.room_id, _world().dialogue.active, Story.busy, int(After.parts.opening.book().get("day", 0))]] = true
		await get_tree().physics_frame
	check(from > 0 and seen.size() > 1 and After.job == After.parts.opening, "the day goes on from its step %d (%s)" % [from, _state()])
	check(Story.world == get_tree().current_scene and not get_tree().paused, "and the story knows the street it is in")
	check(_loud().is_empty(), "the sound is as before: %s" % [_loud()])

func _give_up(w: Node) -> void:
	var m = await _pause(w)
	if not m is PauseMenu:
		return check(false, "the pause menu opens")
	if After.job == null or After.job.quit_word() == "":        # it was over just now
		w.close_all_menus()
		return
	m._give_up(After.job)
	await _yes(w)
	for i in 3600:                    # a sheet may want to be read first
		if After.job == null:
			break
		if i % 8 == 7 and _world() != null:
			await _get_on(_world(), i + 1)
		await get_tree().physics_frame
	check(After.job == null, "giving up ends the job (%s; %s)" % [_name_of(After.job), _state()])

func _down(w: Node) -> void:
	var p: Player = w.room.player
	p.invuln = 0
	p.hp = 0
	GameState.hp = 0
	p.take_damage_and_react(w.room.hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	var seen := false
	for i in 3600:                    # (whoever finds him may want to say something first)
		if not is_instance_valid(w):
			break
		seen = w.top_menu() is DefeatMenu or w.top_menu() is ResultSheet or w.room != null and w.room.player != null and w.room.player.hp > 0 and not w.defeated
		if seen:
			break
		if i % 8 == 7 and w.dialogue.active:
			await _get_on(w, i)
		await get_tree().physics_frame
	check(seen, "somebody sees to him (%s)" % _state())
	if not is_instance_valid(w):
		return
	if w.top_menu() is DefeatMenu:
		await _ticks(60)
		if int(OS.get_environment("QUIT")) % 2 == 0:
			w.respawn_at_hub(0)
		else:
			w.retry_here(0)
	await _ticks(60)

## The pause menu, as soon as it can be opened: the moment before, something may just have begun to speak.
func _pause(w: Node) -> Control:
	for i in 6000:
		if not is_instance_valid(w):
			return null
		if w.can_open_menu():
			w.open_pause()
			await _ticks(3)
			return w.top_menu()
		if i % 8 == 0:
			await _get_on(w, i)
		await get_tree().physics_frame
	return null

## What stands in his way is read, answered or put away.
func _get_on(w: Node, i: int) -> void:
	if w.dialogue.active and w.dialogue.choosing:
		w.dialogue._choose(0)
	elif w.dialogue.active:
		await _press("ui_accept")
	elif w.top_menu() != null and i % 40 == 0:
		if w.top_menu().has_method("hurry"):
			w.top_menu().hurry()
			await _ticks(2)
		for wait in ["armed_at", "_born"]:         # a quarter of a second by the clock on the wall: a paused test has 3600 ticks in less
			if w.top_menu() != null and w.top_menu().get(wait) != null:
				w.top_menu().set(wait, -9999)
		await _press("ui_cancel")

func _yes(w: Node) -> void:
	await _ticks(20)
	var c = w.top_menu() if is_instance_valid(w) else null
	check(c is ConfirmMenu, "he is asked whether he means it")
	if c is ConfirmMenu:
		c._answer(true)
	await _ticks(2)

# ---------------------------------------------------------------- until it is quiet
func _ticks(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func _till(cond: Callable, limit: int) -> bool:
	for i in limit:
		if cond.call():
			return true
		await get_tree().physics_frame
	return cond.call()

func _world() -> Node:
	var s := get_tree().current_scene
	return s if s != null and is_instance_valid(s) and s.scene_file_path.ends_with("world.tscn") and s.get("room") != null else null

## Text boxes are pressed away, menus closed; until thirty ticks have passed in which he could have opened the pause menu.
func _calm(limit: int) -> void:
	var still := 0
	var i := 0
	while i < limit and still < 30:
		var w := _world()
		if w != null and w.room != null and w.room.player != null and w.room.player.hp > 0:
			w.room.player.hp = w.room.player.max_hp      # he only stands there, and whoever fought him before is about again
		if w != null and w.can_open_menu() and (not Story.busy or how == "new" or _walks_her()) and not SceneFlow.is_black() and not SceneFlow.busy and (After.job == null or _goes_on()):
			still += 1
		else:
			still = 0
			if w != null and i % 8 == 0:
				await _get_on(w, i)
		await get_tree().physics_frame
		i += 1
	check(still >= 30, "it becomes quiet again (%s)" % _state())

## The walk home at sunrise is a scene in which his own stick moves the two of them: Story is busy, and the menu opens all the same.
func _walks_her() -> bool:
	return GameState.has_flag("a4_evening") and not GameState.has_flag("act4_done")

## A game that was closed in the middle of a job can begin there again (AfterPart.resumes). Once he has given it up it is over.
func _goes_on() -> bool:
	return how == "title" and After.job != null and After.job.quit_word() != "" and not ", and it went on" in where

func _press(a: String) -> void:
	for on in [true, false]:
		var ev := InputEventAction.new()
		ev.action = a
		ev.pressed = on
		ev.strength = 1.0 if on else 0.0
		Input.parse_input_event(ev)
		await get_tree().physics_frame

func _judge() -> void:
	check(After.job == null, "no job is left (%s)" % _name_of(After.job))
	check(Story.world == get_tree().current_scene, "the story knows the street it is in")
	check(After.get("world") == null or After.world == get_tree().current_scene, "and so does what comes after it")
	check(_veils().is_empty(), "no veil is left: %s" % [_veils()])
	check(_loud().is_empty(), "the sound is as before: %s" % [_loud()])
	check(Engine.time_scale == 1.0 and not get_tree().paused, "the clock runs as it should (%.2f)" % Engine.time_scale)
	var more: Array = get_tree().root.get_children().filter(func(n): return not n in _roots and n != self and n != get_tree().current_scene and not n.is_queued_for_deletion())
	check(more.is_empty(), "nothing is left lying about: %s" % [more])

## A direction held for a third of a second moves him, one way or the other. (He may sit: then the first one gets him up.)
func _walk() -> void:
	var moved := 0.0
	for a in ["move_left", "move_right", "move_down", "move_up", "move_left"]:
		var w := _world()
		if w == null or w.room.player == null:
			break
		var from: Vector2 = w.room.player.position
		Input.action_press(a)
		await _ticks(20)
		Input.action_release(a)
		await _ticks(4)
		if _world() != w or not is_instance_valid(w.room.player):         # through a door
			moved = 99.0
			break
		moved = maxf(moved, w.room.player.position.distance_to(from))
	check(moved > 8.0, "he walks when a direction is held (%.0f; %s)" % [moved, _state()])

func _end() -> void:
	print("QUITTESTS: %d passed, %d failed" % [passes, fails])
	get_tree().quit(1 if fails else 0)

# ---------------------------------------------------------------- what there is to see and to hear
## Anything of an autoload that covers the screen: the black of a call, of a service, of a room change.
func _veils() -> Array:
	var out: Array = []
	var line: Array = get_tree().root.get_children().filter(func(n): return n != get_tree().current_scene and n != self)
	var size := get_viewport().get_visible_rect().size
	while not line.is_empty():
		var n: Node = line.pop_back()
		if n is CanvasLayer and not n.visible or n is CanvasItem and not n.visible:
			continue
		if n is ColorRect and n.color.a * n.modulate.a > 0.05 and n.size.x >= size.x * 0.9 and n.size.y >= size.y * 0.9:
			out.append("%s (%.2f)" % [n.get_path(), n.color.a])
		line.append_array(n.get_children())
	return out

func _buses() -> Array:
	var out: Array = []
	for i in AudioServer.bus_count:
		var fx: Array = []
		for k in AudioServer.get_bus_effect_count(i):
			fx.append(AudioServer.is_bus_effect_enabled(i, k))
		out.append([AudioServer.get_bus_name(i), snappedf(AudioServer.get_bus_volume_db(i), 0.5), AudioServer.is_bus_mute(i), fx])
	return out

func _loud() -> Array:
	var now := _buses()
	var out: Array = []
	for i in maxi(now.size(), _sound.size()):
		if i >= now.size() or i >= _sound.size() or str(now[i]) != str(_sound[i]):
			out.append([_sound[i] if i < _sound.size() else null, now[i] if i < now.size() else null])
	return out

func _state() -> String:
	var w := _world()
	if w == null:
		return "no street, scene %s" % [get_tree().current_scene]
	return "room %s, stage %s, busy %s, cutscene %s, box %s, menu %s, black %.2f, under way %s, down %s, job %s, nico %s" % [w.room.room_id, GameState.stage, Story.busy, w.room.cutscene,
			w.dialogue.active, w.top_menu(), SceneFlow._rect.color.a, w.transitioning, w.defeated, _name_of(After.job),
			[w.room.player.position.round(), w.room.player.state, w.room.player.control_enabled] if w.room.player != null else null]

func _name_of(n) -> String:
	return "none" if n == null or not is_instance_valid(n) else str(n.name) if str(n.name) != "" and not str(n.name).begins_with("@") else str(n.get_script().resource_path).get_file().get_basename()

func _step_of(n) -> String:
	if n == null or not is_instance_valid(n):
		return ""
	var kind = n.get("kind")
	var out := str(n.get("step")) if n.get("step") != null else ""
	if kind is Node:
		out += " " + _name_of(kind)
	return out
