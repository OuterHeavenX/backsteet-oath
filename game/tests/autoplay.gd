extends Node
## Autoplay bot. Plays the main campaign using only InputMap actions (the same path as a
## keyboard or controller): no cheats, no teleports, no stat edits. Verifies completability and
## measures an efficient-player duration in game time. Run:
##   godot --headless --fixed-fps 60 res://tests/autoplay.tscn
## Writes a JSON report to user://autoplay_report.json (or $AUTOPLAY_REPORT).
##   AUTOPLAY_SAVE=res://tests/fixtures/saves_1_7_2/save_rook.json   starts from that save instead of a new game
##   AUTOPLAY_NG=1             begins a New Game+ with that save (one of a finished game)
##   AUTOPLAY_TO=act3_done     ends as soon as this flag is set (default: the end of the story, act4_done)
##   AUTOPLAY_MINUTES=60       gives up after that much game time (default 150)
##   AUTOPLAY_DIFF=relaxed     the difficulty (default: normal)
##   AUTOPLAY_SHOP=some        spends half of its cash on food with lasting bonuses, "all" = everything (default: buys nothing)
##   AUTOPLAY_KEEP=<folder>    keeps a save of the beginning of every stage there
##   AUTOPLAY_LATER=<file>     a list of export_web.py --list: complains when a file is shown before the browser version has it
##   AUTOPLAY_FILM=<folder>    photographs the game while it is played (tools/film.sh)

const TARGETS := {
	"intro": ["oq_kettle", 500.0],
	"find_mara": ["int_garage", 0.0],
	"chain_dogs": ["oq_chainlot", 1150.0],
	"tess_list": ["int_records", 0.0],
	"market": ["cm_canalwalk", 1380.0],
	"pikes": ["cm_pier", 800.0],
	"ironworks": ["int_switch", 0.0],
	"foundry": ["iy_foundry", 1000.0],
	"neon": ["int_arcade", 0.0],
	"rooftops": ["nm_rooftops", 1250.0],
	"tess_roof": ["int_records", 0.0],
	"underline": ["ul_vault", 700.0],
	"tess_raid": ["int_records", 0.0],
	"floodgate": ["fr_bridge", 700.0],
	"dockgate": ["fr_dockgate", 1000.0],
	"warehouse": ["rw_office", 520.0],
	"rook": ["rw_floor", 600.0],
	"a4_west": ["oq_kettle", 60.0],
	"a4_pier": ["bw_carousel", 650.0],
	"a4_uptown": ["up_lobby", 0.0],
	"a4_fair": ["bw_midway", 640.0],
	"a4_sunrise": ["bw_wheel", 500.0],
}
## Stages with several places in a row: the first row whose condition holds is where to go.
const STEPS := {
	"return_home": [["!setback_fought", "oq_brickrow", 700.0], ["", "int_garage", 0.0]],
	"a4_tower": [["!a4_lobby_clear", "up_lobby", 1180.0], ["!a4_lift_done", "up_lift", 870.0], ["!a4_paper_done", "up_archive", 560.0], ["!boss_quill", "up_archive", 570.0], ["", "up_crown", 650.0]],
	"a4_tell": [["!a4_told", "int_kitchen", 540.0], ["", "int_records", 560.0]],
	"a4_date": [["!a4_arch_done", "bw_steps", 960.0], ["!a4_booth_done", "bw_midway", 1380.0], ["!a4_bottles_done", "bw_midway", 400.0],
		["!a4_dance_done", "bw_carousel", 560.0], ["", "bw_gondola", 480.0]],
	"a4_sunrise": [["a4_evening", "oq_kettle", 90.0], ["", "bw_wheel", 500.0]],
}

var w: Node = null
var frames := 0
var held: Dictionary = {}
var stage_log: Array = []
var last_stage := ""
var deaths := 0
var counters := {"dialogue": 0, "cutscene": 0, "menu": 0, "combat": 0, "explore": 0, "loading": 0}
var menus := {}                 # which screens the ticks under "menu" were spent in, and at what point of the story
var room_time: Dictionary = {}
var last_pos := Vector2.ZERO
var still := 0
var punch_cd := 0
var combo_n := 0
var queue: Array = []   # [frame, action, pressed]
var done := false
var max_frames := 60 * 60 * 150
var notes: Array = []
var stuck_events := 0
var flag_log: Array = []          # when the story flags of bosses and of Act IV were set
var known_flags: Dictionary = {}
var goal_flag := "act4_done"

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	Audio.unlocked = true
	Settings.difficulty = OS.get_environment("AUTOPLAY_DIFF") if OS.get_environment("AUTOPLAY_DIFF") != "" else "normal"
	if OS.get_environment("AUTOPLAY_TO") != "":
		goal_flag = OS.get_environment("AUTOPLAY_TO")
	if OS.get_environment("AUTOPLAY_MINUTES") != "":
		max_frames = int(float(OS.get_environment("AUTOPLAY_MINUTES")) * 3600.0)
	GameState.reset_new_game()
	Story.new_game()
	Story.credits_return = "title"
	SaveService.current_slot = 3
	var from := OS.get_environment("AUTOPLAY_SAVE")
	if from != "":
		GameState.from_dict(JSON.parse_string(FileAccess.get_file_as_string(from)).data)
		if OS.get_environment("AUTOPLAY_NG") != "":
			GameState.start_new_game_plus()
			Story.new_game()
		for f in GameState.flags:
			known_flags[f] = true
	w = load("res://scenes/world.tscn").instantiate()
	get_tree().root.add_child.call_deferred(w)
	_film_ready()

func _act(a: String, on: bool, strength: float = 1.0) -> void:
	if bool(held.get(a, false)) == on and on:
		return
	held[a] = on
	var ev := InputEventAction.new()
	ev.action = a
	ev.pressed = on
	ev.strength = strength if on else 0.0
	Input.parse_input_event(ev)

func _tap(a: String) -> void:
	_act(a, true)
	queue.append([frames + 2, a, false])

func _release_all() -> void:
	for a in held.keys():
		if held[a]:
			_act(a, false)

var blocked_t := 0
var detour := 0.0
var detour_t := 0
func _move(dir: Vector2) -> void:
	var t := 0.25
	if w and w.room and w.room.player and absf(dir.x) > t:
		var p: Player = w.room.player
		if absf(p.position.x - last_pos.x) < 0.2 and p.state in ["idle", "walk", "run"]:        # a wall does not lower the speed, only the way made
			blocked_t += 1
		else:
			blocked_t = maxi(0, blocked_t - 2)
		if blocked_t > 12 and detour == 0.0:
			var mid: float = (w.room.walk_top + w.room.walk_bot) * 0.5
			detour = 1.0 if p.position.y < mid else -1.0
			detour_t = 0
		if detour != 0.0:
			dir.y = detour
			detour_t += 1
			if blocked_t <= 0:
				detour = 0.0
			elif detour_t % 100 == 0:        # no way round on this side: try the other
				detour = -detour
	else:
		detour = 0.0
	_set_axis("move_right", dir.x > t)
	_set_axis("move_left", dir.x < -t)
	_set_axis("move_down", dir.y > t)
	_set_axis("move_up", dir.y < -t)

func _set_axis(a: String, on: bool) -> void:
	if on != bool(held.get(a, false)):
		_act(a, on)

func _physics_process(_d: float) -> void:
	if done:
		return
	frames += 1
	for q in queue.duplicate():
		if frames >= int(q[0]):
			_act(q[1], q[2])
			queue.erase(q)
	if frames > max_frames:
		_finish("timeout")
		return
	if GameState.has_flag(goal_flag):
		_finish("complete")
		return
	if frames % 30 == 0:
		for f in GameState.flags:
			if not known_flags.has(f):
				known_flags[f] = true
				if str(f).begins_with("a4_") or str(f).begins_with("boss_") or str(f).begins_with("act"):
					flag_log.append([str(f), snappedf(frames / 60.0, 0.1)])
	if w == null or not is_instance_valid(w) or not w.is_inside_tree():
		return
	if GameState.stage != last_stage:
		_bot_shop()
		stage_log.append({"stage": GameState.stage, "t": snappedf(frames / 60.0, 0.1), "level": GameState.level, "deaths": deaths})
		print("[bot] t=%.1f stage=%s lvl=%d cash=%d deaths=%d" % [frames / 60.0, GameState.stage, GameState.level, GameState.cash, deaths])
		last_stage = GameState.stage
		_keep()
	var room: Node = w.room
	if room == null or w.transitioning:
		counters.loading += 1
		return
	room_time[room.room_id] = int(room_time.get(room.room_id, 0)) + 1
	if w.top_menu() != null:
		counters.menu += 1
		_handle_menu(w.top_menu())
		return
	if w.dialogue.active:
		counters.dialogue += 1
		_release_movement()
		if film != "" and (w.dialogue.is_talking() or film_box != _box()):
			return                       # a film shows every text box once its words are out
		if w.dialogue.choosing:
			_tap("ui_accept")
		elif frames % 5 == 0:
			_tap("punch")
		return
	if room.cutscene or Story.busy and room.player and not room.player.control_enabled:
		counters.cutscene += 1
		_release_movement()
		return
	var p: Player = room.player
	if p == null or p.dead:
		_release_all()
		return
	_watch_fight(room, p)
	_watch_files(room)
	var target := _pick_enemy(room, p)
	if _dodge(room, p):
		counters.combat += 1
	elif target:
		counters.combat += 1
		_fight(room, p, target)
	else:
		counters.explore += 1
		_act("guard", false)
		_navigate(room, p)
	# stuck watchdog
	if p.position.distance_to(last_pos) < 0.5 and not w.dialogue.active:
		still += 1
	else:
		still = 0
	last_pos = p.position
	if still > 60 * 8:
		stuck_events += 1
		notes.append("stuck in %s at %s (stage %s)" % [room.room_id, str(p.position), GameState.stage])
		still = 0
		_tap("jump")
		_move(Vector2(randf_range(-1, 1), randf_range(-1, 1)))

## A wave that does not end is the worst thing that can happen to a player: the ways are locked and nobody is left to hit.
## After two minutes the bot says who is still counted and what he is doing, then once a minute, five times at most.
var fight_t := 0
var fight_id := ""
func _watch_fight(room: Node, p: Player) -> void:
	var id := str(room.active_waves.keys()) if not room.active_waves.is_empty() else ""
	if id == "" or id != fight_id:
		fight_id = id
		fight_t = 0
		return
	fight_t += 1
	if fight_t < 7200 or fight_t % 3600 != 0 or fight_t > 7200 + 5 * 3600:
		return
	notes.append("fight of %d s in %s: %s" % [fight_t / 60, room.room_id, id])
	print("[bot] LONG FIGHT %d s in %s %s alive=%s queue=%s dropping=%d hazards=%s tokens=%d cam=%d..%d nico=%s hp=%d state=%s held=%s busy=%s cutscene=%s" % [fight_t / 60, room.room_id, id,
		str(room.wave_alive), str(room.wave_queue), room.dropping, str(room.hazards), room.tokens.size(), int(room.cam_left()), int(room.cam_right()), str(p.position.round()), p.hp, p.state, p.held, str(Story.busy), str(room.cutscene)])
	for a in room.actors:
		if a is Enemy:
			print("[bot]   %s %s wave=%s at %s z=%.1f vz=%.1f state=%s/%d hp=%d spent=%d lying=%s dead=%s frozen=%s invuln=%d team=%d hold=%s entering=%s landing=%s leash=%s spot=%s errand=%s intent=%s pending=%s token=%s calling=%d bow=%d anim=%s vel=%s counted=%s" % [
				a.enemy_id, a.name, a.wave_id, str(a.position.round()), a.z, a.vz, a.state, a.state_t, a.hp, a.spent_hits, str(a.lying), str(a.dead), str(a.frozen), a.invuln, a.team, str(a.hold), str(a.entering), str(a.landing),
				str(a.leash), str(a.seek_spot), str(a.errand), a.intent, a.pending_attack, str(a.token), a.calling, a.bow_t, a.scripted_anim, str(a.vel.round()), str(a.counted)])

## AUTOPLAY_LATER=<file of tools/export_web.py --list>: names every picture and every song that is asked for before the web
## version is sure to have it (packs.gd). Whoever shows up here belongs into index.pck, or the file has to come earlier.
var later: Array = []
var early := {}
func _watch_files(room: Node) -> void:
	if frames % 20 != 0 or OS.get_environment("AUTOPLAY_LATER") == "":
		return
	if later.is_empty():
		later = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("AUTOPLAY_LATER")))
		for p in later:
			p.has = {}
			for f in p.files:
				p.has["res://" + str(f)] = true
	for p in later:
		p.here = p.get("here", false) or room.room_id in p.rooms or (p.stage != "" and GameState.check("stage>=" + p.stage)) \
				or (str(p.get("need", "")) != "" and GameState.check(p.need))
		if p.here:              # once he has been there the file has come, for good
			continue
		for path in SpriteLib._tex.keys() + Audio._cache.keys():
			if p.has.has(path) and not early.has(path):
				early[path] = true
				notes.append("%s needed %s in stage %s" % [room.room_id, path, GameState.stage])
				print("[bot] TOO EARLY: %s (%s) in %s, stage %s" % [path, p.file, room.room_id, GameState.stage])

## AUTOPLAY_KEEP=<folder>: a save of every stage the bot reaches, so that a later run can start there (AUTOPLAY_SAVE).
func _keep() -> void:
	var folder := OS.get_environment("AUTOPLAY_KEEP")
	if folder == "" or frames < 2:
		return
	DirAccess.make_dir_recursive_absolute(folder)
	var f := FileAccess.open(folder.path_join("%s.json" % GameState.stage), FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify({"data": GameState.to_dict()}))

## AUTOPLAY_FILM=<folder>: a picture every few seconds (AUTOPLAY_FILM_EVERY, default 3), one shortly after every change of room and one of
## every text box; film.txt there names time, stage and room of each. Needs a window (xvfb-run, no --headless). Nothing is drawn between two pictures,
## so that the game runs nearly as fast as without a window.
var film := ""
var film_n := 0
var film_next := 90
var film_last := 0
var film_room := ""
var film_box := ""
var film_log: FileAccess
func _film_ready() -> void:
	film = OS.get_environment("AUTOPLAY_FILM")
	if film == "":
		return
	DirAccess.make_dir_recursive_absolute(film)
	film_log = FileAccess.open(film.path_join("film.txt"), FileAccess.WRITE)
	RenderingServer.render_loop_enabled = false
	get_tree().process_frame.connect(_film_frame)

func _box() -> String:
	return "%d %s: %s" % [w.dialogue.idx, w.dialogue.speaker, w.dialogue.full_text]

func _film_frame() -> void:
	if done or w == null or not is_instance_valid(w) or w.room == null:
		return
	var every := int(float(OS.get_environment("AUTOPLAY_FILM_EVERY")) * 60.0) if OS.get_environment("AUTOPLAY_FILM_EVERY") != "" else 180
	var why := ""
	if w.room.room_id != film_room:
		film_room = w.room.room_id
		film_next = mini(film_next, frames + 40)
	if w.dialogue.active:
		if film_box != _box() and not w.dialogue.is_talking():
			film_box = _box()
			why = "box"
	if why == "" and frames >= film_next:
		why = "time"
	if why == "":
		return
	film_next = frames + every
	RenderingServer.force_draw(true, (frames - film_last) / 60.0)
	film_last = frames
	film_n += 1
	get_viewport().get_texture().get_image().save_jpg(film.path_join("%05d.jpg" % film_n), 0.85)
	film_log.store_line("%05d\t%.1f\t%s\t%s\t%s\t%s" % [film_n, frames / 60.0, GameState.stage, w.room.room_id, why, film_box if why == "box" else ""])
	film_log.flush()

func _release_movement() -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "guard", "run"]:
		if held.get(a, false):
			_act(a, false)

func _handle_menu(m: Control) -> void:
	var kind := str(m.get_script().get_global_name()) if m.get_script() != null else m.get_class()
	var row := "%s at %s" % [kind if kind != "" else str(m.get_script().resource_path).get_file(), GameState.stage]
	menus[row] = int(menus.get(row, 0)) + 1
	_release_movement()
	if frames % 10 != 0:
		return
	if m is DefeatMenu:
		deaths += 1
		print("[bot] defeated in %s (stage %s, lvl %d)" % [w.room.room_id if w.room else "?", GameState.stage, GameState.level])
		_tap("ui_accept")
	else:
		_tap("ui_cancel")

func _pick_enemy(room: Node, p: Player) -> Actor:
	var best: Actor = null
	var bd := INF
	for a in room.actors:
		if not (a is Enemy) or a.team != Actor.TEAM_ENEMY or a.dead:
			continue
		if not room.on_screen(a, -20) and not room.exits_locked and not room.boss_active:
			continue
		if a.state in ["out", "bow"]:                 # lies there for the rest of the fight, or is taking a bow
			continue
		var d := absf(a.position.x - p.position.x) + absf(a.position.y - p.position.y) * 2.0
		if a.is_boss:
			d *= 0.6
		if d < bd:
			bd = d
			best = a
	return best

## Steps out of every warned place on the ground (falling crates, lanes, rings) by the shortest way.
func _dodge(room: Node, p: Player) -> bool:
	for h in room.hazards:
		var hp: Vector2 = h.pos
		var rx := float(h.get("rx", 22.0)) + 8.0
		var ry := float(h.get("ry", 14.0)) + 6.0
		var dx := p.position.x - hp.x
		var dy := p.position.y - hp.y
		if absf(dx) >= rx or absf(dy) >= ry:
			continue
		var ways: Array = []          # [distance, direction] of the ways that end inside the room
		if hp.y - ry > room.walk_top:
			ways.append([ry + dy, Vector2(0, -1)])
		if hp.y + ry < room.walk_bot:
			ways.append([ry - dy, Vector2(0, 1)])
		if hp.x - rx > 24.0:
			ways.append([(rx + dx) * 0.8, Vector2(-1, 0)])
		if hp.x + rx < room.width - 24.0:
			ways.append([(rx - dx) * 0.8, Vector2(1, 0)])
		if ways.is_empty():
			continue
		ways.sort_custom(func(a, b): return a[0] < b[0])
		_act("guard", false)
		_move(ways[0][1])
		_set_axis("run", false)
		return true
	return false

func _fight(room: Node, p: Player, e: Actor) -> void:
	# defend against wind-ups aimed at us
	for a in room.actors:
		if a is Enemy and a.team == Actor.TEAM_ENEMY and not a.dead and a.state == "attack" and a.attack_phase() == 0:
			var dx: float = p.position.x - a.position.x
			var close := absf(dx) < 80 and absf(p.position.y - a.position.y) < 26
			if not close:
				continue
			if a.atk.get("unblockable", false):
				if a.atk.get("low", false) and int(a.atk.get("startup", 10)) - a.atk_t <= 8 and p.can_act():
					_tap("jump")
					return
				_move(Vector2(-signf(dx) * -1.0, 1.0 if p.position.y < 290 else -1.0))
				return
			if signf(dx) == float(a.facing) and randf() < 0.85:
				if signf(a.position.x - p.position.x) != float(p.facing) and absf(dx) > 2:
					_move(Vector2(signf(a.position.x - p.position.x), 0))
				_act("guard", true)
				return
	_act("guard", false)
	if p.state == "guard":
		return
	var dx2 := e.position.x - p.position.x
	var dy2 := e.position.y - p.position.y
	var side := -signf(dx2) if dx2 != 0 else -1.0
	if e.position.x + side * 22.0 < room.edge_west() + 13.0 or e.position.x + side * 22.0 > room.edge_east() - 13.0:
		side = -side                 # he stands in the corner: from the open side
	var want_x := e.position.x + side * 22.0
	var mv := Vector2.ZERO
	if absf(dy2) > 3.0:
		mv.y = signf(dy2)
	if absf(p.position.x - want_x) > 6.0 and (absf(dx2) > 30 or absf(dx2) < 12):
		mv.x = signf(want_x - p.position.x)
	if mv != Vector2.ZERO:
		_move(mv)
	else:
		_move(Vector2.ZERO)
	# grab dizzy / downed enemies and throw them
	if (e.state == "dizzy" or e.lying) and e.liftable and absf(dx2) < 24 and absf(dy2) < 10 and p.carried_actor == null and p.can_act() and not e.is_boss:
		_tap("interact")
		return
	if p.carried_actor:
		_move(Vector2.ZERO)
		if frames % 20 == 0:
			_tap("punch")
		return
	punch_cd -= 1
	if absf(dy2) <= 5 and absf(dx2) <= 34 and absf(dx2) >= 6 and punch_cd <= 0:
		if signf(dx2) != float(p.facing):
			_move(Vector2(signf(dx2), 0))
			return
		combo_n += 1
		if combo_n % 4 == 0:
			_tap("kick")
			punch_cd = 22
		else:
			_tap("punch")
			punch_cd = 9
		if combo_n % 4 == 3:
			punch_cd = 10

func _navigate(room: Node, p: Player) -> void:
	var stage := GameState.stage
	var target_room := ""
	var target_x := 0.0
	if STEPS.has(stage):
		for row in STEPS[stage]:
			if row[0] == "" or GameState.check(row[0]):
				target_room = row[1]
				target_x = row[2]
				break
	elif TARGETS.has(stage):
		target_room = TARGETS[stage][0]
		target_x = TARGETS[stage][1]
	else:
		_move(Vector2.ZERO)
		return
	if room.room_id == target_room:
		var mid: float = (room.walk_top + room.walk_bot) * 0.5
		var tx := clampf(target_x, 20.0, room.width - 20.0)
		if target_x <= 0.0:
			_move(Vector2.ZERO)
			return
		var mv := Vector2(signf(tx - p.position.x) if absf(tx - p.position.x) > 3 else 0.0, signf(mid - p.position.y) if absf(mid - p.position.y) > 20 else 0.0)
		_move(mv)
		_set_axis("run", absf(tx - p.position.x) > 120)
		return
	var step := _next_step(room.room_id, target_room)
	if step.is_empty():
		notes.append("no path from %s to %s" % [room.room_id, target_room])
		_move(Vector2.ZERO)
		return
	match step.kind:
		"exit":
			match step.side:
				"west":
					_move(Vector2(-1, 0)); _set_axis("run", true)
				"east":
					_move(Vector2(1, 0)); _set_axis("run", true)
				"south":
					var cx: float = (float(step.x0) + float(step.x1)) * 0.5
					if absf(p.position.x - cx) > 10:
						_move(Vector2(signf(cx - p.position.x), 1))
					else:
						_move(Vector2(0, 1))
		"door":
			var dxp: float = float(step.x) - p.position.x
			if absf(dxp) > 8:
				_move(Vector2(signf(dxp), -1 if p.position.y > room.walk_top + 14 else 0))
				_set_axis("run", absf(dxp) > 120)
			else:
				_set_axis("run", false)
				_move(Vector2(0, -1))
				if frames % 20 == 0:
					_tap("interact")

## BFS over the room graph (exits + doors whose requirements are met).
func _next_step(from: String, to: String) -> Dictionary:
	var prev := {from: null}
	var first := {}
	var q := [from]
	while not q.is_empty():
		var cur: String = q.pop_front()
		if cur == to:
			break
		var r: Dictionary = Content.room(cur)
		var edges: Array = []
		for side in r.get("exits", {}):
			var e: Dictionary = r.exits[side]
			if e.has("requires") and not GameState.check(e.requires):
				continue
			edges.append([e.to, {"kind": "exit", "side": side, "x0": e.get("x0", 0), "x1": e.get("x1", 0)}])
		for d in r.get("doors", []):
			if d.has("requires") and not GameState.check(d.requires):
				continue
			edges.append([d.to, {"kind": "door", "x": d.x}])
		for ed in edges:
			var nxt: String = ed[0]
			if prev.has(nxt):
				continue
			prev[nxt] = cur
			first[nxt] = ed[1] if cur == from else first[cur]
			q.append(nxt)
	return first.get(to, {})

func _finish(result: String) -> void:
	done = true
	_release_all()
	var total := frames / 60.0
	var rep := {
		"result": result, "game_seconds": snappedf(total, 0.1), "minutes": snappedf(total / 60.0, 0.01),
		"deaths": deaths, "final_level": GameState.level, "cash": GameState.cash, "stage": GameState.stage,
		"breakdown_seconds": {}, "stages": stage_log, "room_seconds": {}, "flags": flag_log, "notes": notes, "stuck_events": stuck_events,
		"enemies_defeated": int(GameState.stats.get("defeated", 0)), "difficulty": Settings.difficulty,
		"engine": Engine.get_version_info().string,
		"shop_mode": OS.get_environment("AUTOPLAY_SHOP"), "shop_spent": shop_spent, "food_bonus": GameState.food.duplicate()
	}
	for k in counters:
		rep.breakdown_seconds[k] = snappedf(counters[k] / 60.0, 0.1)
	rep["menu_seconds"] = {}
	for k in menus:
		rep.menu_seconds[k] = snappedf(menus[k] / 60.0, 0.1)
	for k in room_time:
		rep.room_seconds[k] = snappedf(room_time[k] / 60.0, 0.1)
	var path := OS.get_environment("AUTOPLAY_REPORT")
	if path == "":
		path = "user://autoplay_report.json"
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(rep, "  "))
	f.close()
	print("[bot] FINISHED result=%s minutes=%.1f deaths=%d level=%d" % [result, total / 60.0, deaths, GameState.level])
	print(JSON.stringify(rep))
	get_tree().quit(0 if result == "complete" else 1)

## AUTOPLAY_SHOP=some|all: at each story stage the bot spends half / all of its cash on food with permanent
## bonuses from the hubs it has reached, through the game's own purchase calls. It models "a player who
## buys some upgrades" for difficulty measurements; it is not a claim about how people play.
var shop_spent := 0
func _bot_shop() -> void:
	var mode := OS.get_environment("AUTOPLAY_SHOP")
	if mode == "" or mode == "none":
		return
	var budget := GameState.cash if mode == "all" else int(GameState.cash * 0.5)
	var hubs := {"diner": "intro", "noodle": "market", "canteen": "ironworks", "snack": "neon", "bait": "floodgate", "taffy": "a4_uptown", "staff": "a4_tower"}
	var offers: Array = []
	for shop_id in hubs:
		if GameState.stage_index(GameState.stage) < GameState.stage_index(hubs[shop_id]):
			continue
		for id in Content.shops[shop_id].stock:
			var it: Dictionary = Content.item(id)
			for s in it.get("bonus", {}):
				offers.append({"shop": shop_id, "id": id, "stat": s, "price": GameState.price_for(shop_id, int(it.price)), "gain": int(it.bonus[s])})
	offers.sort_custom(func(a, b): return float(a.price) / a.gain < float(b.price) / b.gain)
	var bought := true
	while bought:
		bought = false
		# spread across stats: cheapest offer for the stat with the least food bonus so far (relative to its cap)
		var best: Dictionary = {}
		var best_fill := 2.0
		for o in offers:
			var cap := float(Content.food_caps.get(o.stat, 8))
			var fill := float(GameState.food.get(o.stat, 0)) / cap
			if fill >= 1.0 or int(o.price) > budget:
				continue
			if fill < best_fill:
				best_fill = fill
				best = o
		if not best.is_empty() and GameState.spend(int(best.price)):
			GameState.consume(best.id)
			budget -= int(best.price)
			shop_spent += int(best.price)
			bought = true
	if w and w.room and w.room.player:
		w.room.player.refresh_stats()
