extends Node
## What the test suites of Act IV's scenes have in common. A suite is a script with `extends "res://tests/act4_base.gd"`,
## a const PARTS := ["name", ..] and one function `_name()` for each part, plus a .tscn with that script on its root.
## Run: godot --headless --fixed-fps 60 res://tests/act4_west_tests.tscn        ONLY=a,b runs these parts alone
##
## The tests play the real world scene. Nico cannot fall while `god` is on, boxes are tapped away while `auto_dialogue` is
## on, and the first answer is taken when `answer` is 0 (the campaign bot does the same).

const ACT3 := ["boss_duke", "boss_pikes", "boss_otto", "boss_jett", "boss_sabine", "boss_kowal", "boss_rook", "act1_done", "act2_started",
	"act3_done", "met_jett", "mara_arrived", "tess_met", "tess_truth_told", "tess_roof_done", "tess_raid_done", "intro_done"]
## What each stage of the act may take for granted (docs/ACT_FOUR.md, 2). flags_until("a4_tower") adds them up.
const STAGES := {
	"a4_west": ["a4_west_seen"],
	"a4_pier": ["a4_hammer_seen", "a4_nails_done", "a4_fence_open"],
	"a4_uptown": ["a4_view_seen", "a4_lady_seen", "a4_late_seen", "a4_ladder_seen", "a4_ladder_done", "bw_gate_open", "boss_birdie"],
	"a4_tower": ["a4_nana_met", "a4_ride_done", "a4_model_seen"],
	"a4_tell": ["a4_cake_done", "a4_lobby_clear", "a4_bell_out", "a4_lift_done", "a4_paper_done", "boss_quill", "a4_line_dead", "a4_crown_seen"],
	"a4_fair": ["a4_told", "a4_frame_seen"],
	"a4_date": ["a4_crew_done", "a4_brk1", "a4_brk2", "a4_brk3", "a4_lights_done"],
	"a4_sunrise": ["a4_arch_done", "a4_booth_done", "a4_bottles_done", "a4_dance_done", "a4_date_done"],
	"epilogue": ["a4_four_seen", "boss_georgina", "a4_evening", "act4_done", "game_complete"]}
const KEYS := ["satchel", "manifest", "photo", "window_list", "payroll_pages", "count_book", "eviction_notice", "gate_key", "ledger", "rosie_deed", "rosie_mixtape"]

var w: Node
var fails := 0
var passes := 0
var god := true
var auto_dialogue := true
var answer := 0
var boxes: Array = []            # ids of the conversations that were shown, in order (see `heard`)
var _seen_box := ""

var now_part := ""               # the part that is running

## A suite that builds on another suite (and cannot have a second PARTS) says here which parts are its own.
func all_parts() -> Array:
	return get_script().get_script_constant_map().get("PARTS", [])

func _ready() -> void:
	await get_tree().process_frame
	Settings.show_hints = false
	Settings.difficulty = "normal"
	if OS.get_environment("TOUCH") != "":      # photographs (after_base.gd, snap) as they look on a tablet: the pad and the five buttons
		Settings.touch_controls = "on"
		InputPrompts.kind = "touch"
		InputPrompts.set_process_input(false)
	if OS.get_environment("LARGE") != "":
		Settings.large_text = true
		UIKit.build_theme()
	if OS.get_environment("QUIT") != "":       # somebody leaves in the middle of it (quitter.gd)
		get_tree().root.add_child.call_deferred(load("res://tests/quitter.gd").new().of(self))
	add_child(load("res://tests/black_watch.gd").new().of(self))
	if OS.get_environment("PHOTOS") != "" and DisplayServer.get_name() != "headless":
		add_child(load("res://tests/photographer.gd").new().of(self, OS.get_environment("PHOTOS")))
	var only := OS.get_environment("ONLY").split(",", false)
	for part in all_parts():
		if only.is_empty() or part in only:
			now_part = str(part)
			Settings.difficulty = "normal"
			god = true
			auto_dialogue = true
			answer = 0
			await call("_" + str(part))
	print("%s: %d passed, %d failed" % [name.to_upper(), passes, fails])
	get_tree().quit(1 if fails else 0)

func check(c: bool, n: String) -> void:
	if c:
		passes += 1
	else:
		fails += 1
		print("FAIL: ", n)

# ---------------------------------------------------------------- the world
## A new game that has come as far as `stage`, in room `id` at `spawn` ("west", "x:700", ..). `flags` come on top, "-flag" takes
## one away again. opts: level (14), cash, keys, quests, ng (New Game+ cycle), relaxed.
func start(id: String, spawn: String, stage: String, flags: Array = [], opts: Dictionary = {}) -> void:
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	hands_off()
	get_tree().paused = false
	SceneFlow.light()                      # the last game may have ended between two rooms, in the dark
	Settings.difficulty = "relaxed" if opts.get("relaxed", false) else "normal"
	GameState.reset_new_game()
	Story.busy = false
	for f in flags_until(stage) + flags:
		var on: bool = not str(f).begins_with("-")
		f = str(f).trim_prefix("-")
		GameState.set_flag(f, on)
		if f.begins_with("boss_"):
			if on:
				GameState.bosses[f.substr(5)] = true
			else:
				GameState.bosses.erase(f.substr(5))
	for k in opts.get("keys", KEYS):
		GameState.give_key(k)
	GameState.level = int(opts.get("level", 14))
	GameState.cash = int(opts.get("cash", 200))
	GameState.ng_cycle = int(opts.get("ng", 0))
	GameState.stage = stage
	GameState.room = id
	GameState.spawn = spawn
	GameState.hp = GameState.max_hp()
	SaveService.delete_slot(SaveService.current_slot)
	await _world()

func _world() -> void:
	w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	await get_tree().create_timer(0.6).timeout
	await frames(10)

func flags_until(stage: String) -> Array:
	var out: Array = ACT3.duplicate()
	if not STAGES.has(stage):       # "rook" and before
		return out
	for s in STAGES:
		out.append_array(STAGES[s])
		if s == stage:
			break
	return out

## The game is closed here and loaded again (what a browser does when the tab goes away): only what was saved counts.
func close_and_load() -> void:
	if w and is_instance_valid(w):
		w.queue_free()
		await get_tree().process_frame
		await get_tree().process_frame
	hands_off()
	get_tree().paused = false
	Story.busy = false
	SceneFlow.light()                      # a new game begins in the light, wherever the old one was closed
	check(SaveService.load_game(SaveService.current_slot), "close_and_load: there was a save (%s)" % SaveService.last_error)
	await _world()

## Nico goes down and the player picks TRY AGAIN (or the way back to the hub).
func lose(to_hub: bool = false) -> void:
	god = false
	var r := room()
	nico().hp = 0
	nico().take_damage_and_react(r.hazard_actor, {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
	await get_tree().create_timer(2.6).timeout
	god = true
	if w.top_menu():
		w.close_all_menus()
	get_tree().paused = false
	if to_hub:
		w.respawn_at_hub(0)
	else:
		w.retry_here(0)
	await until(func(): return room() != null and room() != r and nico() != null and not SceneFlow.is_black(), 600)

# ---------------------------------------------------------------- time and hands
func act(a: String, on: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = a
	ev.pressed = on
	ev.strength = 1.0 if on else 0.0
	Input.parse_input_event(ev)

func tap(a: String, ticks: int = 3) -> void:
	act(a, true)
	await frames(ticks)
	act(a, false)
	await frames(2)

func hands_off() -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "punch", "kick", "guard", "interact", "run", "jump", "ui_accept"]:
		act(a, false)

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
		if w == null or not is_instance_valid(w):
			continue
		if god and w.room and w.room.player:
			w.room.player.hp = w.room.player.max_hp
			GameState.hp = GameState.max_hp()
		if w.dialogue.active:
			if auto_dialogue and i % 4 == 0:
				if w.dialogue.choosing:
					var rows: int = w.dialogue.choice_box.get_child_count()
					if rows > 0 and i % 8 == 0:
						w.dialogue._choose(clampi(answer, 0, rows - 1))
					continue
				act("ui_accept", true)
				await get_tree().physics_frame
				act("ui_accept", false)

func until(cond: Callable, max_frames: int = 600) -> bool:
	var i := 0
	while i < max_frames:
		if cond.call():
			return true
		await frames(1)
		i += 1
	return cond.call()

## Waits until no scene, box, menu or fade is going on any more.
func quiet_moment(max_frames: int = 1800) -> bool:
	if await until(func(): return room() != null and nico() != null and not Story.busy and not room().cutscene and not w.dialogue.active and not SceneFlow.is_black(), max_frames):
		return true
	print("NOTE still going on: busy %s, cutscene %s, dialogue %s, black %s, room %s, stage %s" % [Story.busy, room() != null and room().cutscene,
		w.dialogue.active, SceneFlow.is_black(), room().room_id if room() else "none", GameState.stage])
	return false

# ---------------------------------------------------------------- people
func room() -> Room:
	return w.room if w and is_instance_valid(w) else null

func nico() -> Player:
	return w.room.player if room() else null

func put(x: float, y: float = 290.0) -> void:
	nico().position = room().clamp_ground(Vector2(x, y))
	await frames(2)

## Nico walks there with the stick held (props in his way: up or down around them). False when he does not arrive.
func walk(x: float, max_frames: int = 1500, run: bool = false) -> bool:
	var dir := "move_right" if x > nico().position.x else "move_left"
	act(dir, true)
	act("run", run)
	var r := room()
	var last := nico().position.x
	var side := false
	var held := false            # a scene held him since the last look: standing still is not being stuck
	var tries := 0
	for i in max_frames:
		await frames(1)
		if room() != r or nico() == null or (nico().position.x >= x) == (dir == "move_right"):
			break
		held = held or r.cutscene or Story.busy or not nico().control_enabled
		if i % 30 == 29:
			if absf(nico().position.x - last) < 4.0 and not held:
				side = not side
				tries += 1
				act("move_down" if side else "move_up", true)
				await frames(24 + 12 * tries)         # farther each time: round a sofa it takes a few steps
				act("move_down" if side else "move_up", false)
			last = nico().position.x
			held = false
	act(dir, false)
	act("run", false)
	return room() != r or (nico() != null and absf(nico().position.x - x) < 30.0)

func enemies() -> Array:
	return room().actors.filter(func(a): return a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY)

func kill_all() -> void:
	for e in enemies():
		if not (e is Boss) and not (e.hp <= 0 and e.state == "knockdown"):      # whoever is falling already has to land first
			e.hp = 0
			e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)

## Fells whoever comes until wave `wid` is over.
func clear_wave(wid: String, max_frames: int = 3000) -> bool:
	for i in max_frames:
		if room() == null or room().waves_done.has(wid):
			break
		if i % 10 == 0:
			kill_all()
		await frames(1)
	return room() != null and room().waves_done.has(wid)

func npc(id: String) -> NPC:
	return room().find_npc(id)

## Runs a scene to its end while the boxes are tapped away: await play(func(): await Story.boss_defeated(room(), cfg, [])).
## False when it did not come to an end in time.
func play(f: Callable, max_frames: int = 6000) -> bool:
	var done := [false]
	var run := func():
		await f.call()
		done[0] = true
	run.call()
	return await until(func(): return done[0], max_frames)

## Speaks to somebody, or uses the prop with that "talk", as ACTION beside it does.
func talk(id: String) -> bool:
	var n := npc(id)
	if n == null:
		check(false, "talk: nobody called %s in %s" % [id, room().room_id])
		return false
	return await play(func(): await room().talk_to(n))

func use(id: String) -> bool:
	for p in room().props:
		if is_instance_valid(p) and GameState.pick(p.talk, "") == id:
			return await play(func(): await Story.use_prop(room(), p))
	check(false, "use: no prop with talk %s in %s" % [id, room().room_id])
	return false

## An enemy that only stands there, for measuring.
func dummy(x: float, y: float, id: String = "desk_brawler") -> Enemy:
	var e: Enemy = room().spawn_enemy(id, Vector2(x, y), {"tier": 1})
	e.hold = true
	e.guard_chance = 0.0          # a test must not hang on a throw of the dice
	return e
