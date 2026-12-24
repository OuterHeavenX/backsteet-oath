extends Node
## Gameplay root: hosts the current Room, HUD, dialogue, menus, touch controls.
## Handles transitions, pausing (menus, focus loss, controller disconnect), defeat and autosave.

var room: Room
var room_holder: Node2D
var ui_layer: CanvasLayer
var menu_layer: CanvasLayer
var hud: HUD
var dialogue: DialogueBox
var touch: Node
var rotate_overlay: Control
var tutor: Tutor
var menus: Array = []
var transitioning := false
var sim_hold := false
var defeated := false
var retry_info: Dictionary = {}

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().root.theme = UIKit.build_theme()
	room_holder = Node2D.new()
	room_holder.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(room_holder)
	ui_layer = CanvasLayer.new()
	ui_layer.layer = 10
	add_child(ui_layer)
	hud = HUD.new()
	hud.world = self
	ui_layer.add_child(hud)
	dialogue = DialogueBox.new()
	ui_layer.add_child(dialogue)
	dialogue.line_shown.connect(_direct)
	dialogue.finished.connect(_direct.bind({}))
	touch = TouchControls.new()
	touch.world = self
	ui_layer.add_child(touch)
	ui_layer.move_child(touch, 0)   # controls/deck render beneath the HUD and dialogue
	touch.layout_changed.connect(_layout_ui)
	get_viewport().size_changed.connect(_layout_ui)
	menu_layer = CanvasLayer.new()
	menu_layer.layer = 20
	add_child(menu_layer)
	rotate_overlay = RotateOverlay.new()
	menu_layer.add_child(rotate_overlay)
	if OS.is_debug_build():
		var dbg := DebugOverlay.new()
		dbg.world = self
		add_child(dbg)
	tutor = Tutor.new()
	tutor.world = self
	add_child(tutor)
	GameState.leveled_up.connect(_on_leveled)
	GameState.striped.connect(func(n: int, tickets: int): hud.show_level_up(GameState.level, {"stripe": n, "tickets": tickets}))
	InputPrompts.pad_disconnected.connect(_on_pad_disconnected)
	Story.world = self
	After.drop()
	Quests.world = self
	Courier.world = self
	Chains.world = self
	Chains.paint_running = ""      # a game that was left in the middle of a mural, a bout, a round: nothing of it runs in this one
	Chains.night_run = false
	Story.ladder_active = false
	Story.sparring = false
	Story.held_weapon_for_cup = ""      # .. and what Big Mo or Benny held for him belongs to the game he left
	for f in ["cup_running", "ladder_running"]:      # nor from a save that was made between two rounds: Big Mo and Mae stand where they belong
		if GameState.has_flag(f):
			GameState.set_flag(f, false)
			if f == "cup_running":
				GameState.set_flag("cup_entry")          # .. and he has paid: it begins again when he comes into the alley
	_layout_ui()
	_load_room(GameState.room, GameState.spawn, true)
	if OS.has_feature("web"):
		_watch_page(true)
		var q = JavaScriptBridge.eval("window.location.search", true)
		debug_fps = q != null and "bo_debug" in str(q)
		# debug exports only (tools/webtest/shop_test.js): open this shop, with some cash, once the street is playable
		if debug_fps and OS.is_debug_build() and "bo_shop=" in str(q):
			_debug_shop = str(q).get_slice("bo_shop=", 1).get_slice("&", 0)
		# debug exports only (tools/webtest/rooms_test.js): walk through these rooms, a few seconds each
		if debug_fps and OS.is_debug_build() and "bo_rooms=" in str(q):
			_debug_rooms = str(q).get_slice("bo_rooms=", 1).get_slice("&", 0).split(",")
	else:
		debug_fps = "--bo-debug" in OS.get_cmdline_user_args()

var debug_fps := false
var _fps_t := 0.0
var _frame_max_ms := 0.0
var _dbg_talk := false
var _debug_shop := ""
var _debug_rooms: PackedStringArray = []
func _process(delta: float) -> void:
	if page_hidden:
		_come_back()
	if Engine.get_process_frames() % 8 == 0 and room != null and Audio.unlocked and not transitioning and not room.combat_active():
		Ahead.a_little()
	# count gameplay frames only: not paused, not mid-transition, and not the first second after a room loads
	PerfStats.tick(delta, not get_tree().paused and room != null and not transitioning and not SceneFlow.busy and room.ticks > 60)
	if PerfStats.struggling() and not Settings.slow_told and can_open_menu():
		_tell_what_helps()
	if not debug_fps:
		return
	var talking := dialogue != null and dialogue.active
	if talking != _dbg_talk:   # lets the web touch tests wait for a conversation instead of guessing with sleeps
		_dbg_talk = talking
		print("BO_TALK open" if talking else "BO_TALK closed")
	if _debug_shop != "" and can_open_menu() and room.player and room.ticks > 60:
		GameState.cash = maxi(GameState.cash, 200)
		open_shop(_debug_shop)
		_debug_shop = ""
	if not _debug_rooms.is_empty() and room and room.player and room.ticks > 240 and not room.cutscene and not transitioning and not SceneFlow.busy and not talking:
		var next := _debug_rooms[0]
		_debug_rooms.remove_at(0)
		change_room(next.trim_suffix("~"), "west", next.ends_with("~"))      # "cm_gate~": as through an exit, where he may stay if nothing arrives
	_fps_t += delta
	_frame_max_ms = maxf(_frame_max_ms, delta * 1000.0)
	if _fps_t >= 5.0:
		var fps := Engine.get_frames_per_second()
		var en := room.enemies_alive() if room else 0
		var pp: Vector2 = room.player.position if room and room.player else Vector2.ZERO
		print("BO_PERF fps=%d worst_frame_ms=%.1f room=%s enemies=%d actors=%d player=%d,%d state=%s touch=%s song=%.2f sounds=%s" % [fps, _frame_max_ms, room.room_id if room else "-", en, room.actors.size() if room else 0, int(pp.x), int(pp.y), room.player.state if room and room.player else "-", str(touch.visible), Audio.music_at(), Audio.in_memory()])
		_fps_t = 0.0
		_frame_max_ms = 0.0

## Said once per device, after a quarter of a minute of slow play: which setting makes the picture lighter.
func _tell_what_helps() -> void:
	var lighter := "Effects: Reduced" if Settings.effects_full() else ("Color grade & bloom: Off" if Settings.post_fx else "")
	Settings.slow_told = true
	Settings.save_settings()
	if lighter != "":
		hud.toast("Running slow here? Settings > Graphics > %s helps." % lighter, UIKit.CREAM, 7.0)

## The playfield is always 360 px tall. Taller screens (tablets, 16:10) get extra space: with touch
## controls it becomes a control deck under the street; otherwise the street is centered.
## Phones have no spare height, so with the deck layout the playfield moves UP (a negative top): the top of the
## picture (sky) is trimmed and the freed strip at the bottom becomes the control deck. Fighters, the street and
## the HUD keep their size; the buttons simply stop sitting on top of the fight.
func playfield_top() -> float:
	var h := get_viewport().get_visible_rect().size.y
	var extra := h - 360.0
	var touch_on: bool = touch != null and touch.active
	if touch_on and Settings.touch_layout == "deck":
		# the deck is the screen's spare height, topped up to a comfortable minimum by trimming the sky
		var deck := Content.tune("touch", "phone_deck", 120.0)
		return -floorf(maxf(deck - maxf(extra, 0.0), 0.0))
	if touch_on and extra >= 72.0:
		return 0.0
	if extra <= 0.5:
		return 0.0
	return floorf(extra * 0.5)

## Height of the part of the playfield that is actually on screen (360 unless the phone deck trims it).
func playfield_visible_h() -> float:
	return 360.0 + minf(playfield_top(), 0.0)

func camera_center_y() -> float:
	return get_viewport().get_visible_rect().size.y * 0.5 - playfield_top()

func _layout_ui() -> void:
	var vs := get_viewport().get_visible_rect().size
	var top := playfield_top()
	# HUD and dialogue cover the VISIBLE playfield, so bottom-anchored pieces (boss bar, dialogue panel,
	# letterbox) sit above the control deck rather than under the player's thumbs.
	for c in [hud, dialogue]:
		if c:
			c.set_anchors_preset(Control.PRESET_TOP_LEFT)
			c.position = Vector2(0, maxf(top, 0.0))
			c.size = Vector2(vs.x, playfield_visible_h())
	# Phone deck: conversations use the deck (its buttons are dimmed and ignored while anyone talks), so the
	# scene above stays in full view instead of losing its bottom third to the text box.
	if dialogue and top < 0.0:
		dialogue.position = Vector2.ZERO
		dialogue.size = vs

func _on_leveled(level: int, gains: Dictionary) -> void:
	if room and room.player:
		room.player.refresh_stats()
	hud.show_level_up(level, gains)

## With the card (HUD.show_level_up), which waits for the end of a scene.
func cheer_level() -> void:
	Audio.sfx("level_up")
	if room and room.player:
		room.spawn_fx("levelup_burst", Vector2(0, -24), 0.0, room.player)

func on_level_up() -> void:
	pass

# ---------------------------------------------------------------- rooms
func _load_room(id: String, spawn: String, first: bool = false) -> void:
	var t0 := Time.get_ticks_usec()
	if room:
		room.queue_free()
		room = null
	if dialogue and dialogue.active:      # a scene that began while its room was already being left: it ends here, see Story._say
		push_warning("the talk ended with its room: %s" % str(dialogue.lines[mini(dialogue.idx, dialogue.lines.size() - 1)][2]).left(60))
		dialogue.close()
	if not Content.rooms.has(id):
		id = "oq_kettle"
		spawn = "west"
	var stay: Array = After.job.cast() if After.job != null else []
	SpriteLib.clear_room_cache(str(Content.room(id).get("district", "")), stay if Content.room(id).has("after") else stay + RoomLife.PASSERS)
	if not first and not Act4.warm_up():      # the scenes of the later acts, one piece behind every curtain (PartsHost.parts)
		After.warm_up()
	if first:
		After.resume(id)      # the game was closed at a stop of the line: the ride goes on, so nobody else may think this is a quiet evening
	GameState.room = id
	GameState.spawn = spawn
	GameState.enter_room(id)
	var r := Room.new()
	r.process_mode = Node.PROCESS_MODE_PAUSABLE
	room_holder.add_child(r)
	r.build(id, spawn, self)
	room = r
	if not first:                      # (the first street of a game does that little by little, see _process)
		if r.vis.life != null:
			r.vis.life.fetch()
		if not Content.encounters.get(id, {}).get("waves", []).is_empty() or not Content.encounters.get(id, {}).get("boss", {}).is_empty():
			Ahead.fight()
	if debug_fps:
		print("BO_ROOM %s build_ms=%d tex_mb=%.1f" % [id, (Time.get_ticks_usec() - t0) / 1000, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0])
	var rd: Dictionary = Content.room(id)
	if rd.get("hub", false):
		GameState.hub_room = id
	if rd.get("bus_stop", false):
		GameState.bus_stops[id] = true
	Audio.settle()
	play_room_music(0.8)
	_songs_ahead(id)
	var tone: Array = rd.get("ambient_as", [1.0, -10.0])      # the same sound deeper, higher or further away: [pitch, dB]
	Audio.play_ambient(_ambient_for(rd), float(tone[1]), 0.0, float(tone[0]))
	hud.set_bosses([])
	hud.set_timer("")      # no counter (cup, ladder, shutter, lights) outlives the room it belonged to
	hud.refresh_objective()
	room.player.lock_input(12)
	After.dress(room)
	await Story.on_room_enter(room, first)
	if is_instance_valid(room) and room.room_id == id and not room.cutscene and not room.combat_active():
		autosave()

## What a scene in this room is going to play. A browser unpacks a song before the first note, for a good part of a second:
## better now, while the screen is black, than when a boss steps in or two people begin to dance.
const SCENE_SONGS := {
	"oq_kettle": [["stage==return_home", "setback"], ["stage==return_home", "boss"]],      # the empty street, and who waits there
	"int_records": [["stage==tess_raid", "boss"], ["quest:harold4=active", "walk_me_west"]],
	"bw_midway": [["stage==a4_fair", "fair"]],      # all lights at once
	"bw_carousel": [["stage==a4_date & !a4_dance_done", "walk_me_west"]],
	"bw_gondola": [["stage==a4_date", "walk_me_west"]],
}
func _songs_ahead(id: String) -> void:
	var boss: Dictionary = Content.encounters.get(id, {}).get("boss", {})
	if not boss.is_empty() and GameState.check(str(boss.get("requires", ""))):
		Audio.prepare_music(str(boss.get("music", "boss")))
	for row in SCENE_SONGS.get(id, []):
		if GameState.check(row[0]):
			Audio.prepare_music(row[1])

## The music of the present room. rooms.json "music_if": [[condition, track], ...], the first that holds wins; an empty name is silence.
func play_room_music(fade: float = 0.8) -> void:
	var rd: Dictionary = Content.room(GameState.room)
	var plain := str(rd.get("music", "old_quarter"))
	var id := GameState.pick(rd.music_if, plain) if rd.has("music_if") else plain
	if id == plain and After.prizes != null:
		id = After.prizes.song(rd, plain)      # a record he has bought, played by the whole street
	var song: String = After.job.plays() if After.job != null else ""
	if song != "":
		id = "" if song == "none" else song    # a call, a bout or a ride plays its own, from room to room
	if id == "":
		Audio.stop_music(fade)
	else:
		Audio.play_music(id, fade)

func _ambient_for(rd: Dictionary) -> String:
	if rd.has("ambient"):
		return str(rd.ambient)      # a room that sounds like nowhere else in its district (Number 9)
	if rd.get("kind", "") == "interior":
		return ""
	if rd.get("weather", "") == "rain":
		return "rain_loop"
	match rd.get("district", ""):
		"ironworks", "warehouse": return "industrial_loop"
		"neon_mile": return "neon_buzz_loop"
		"uptown", "boardwalk": return ""      # an outdoor room here names its own sound; the others are indoors
	return "street_loop"

## `may_stay`: nothing depends on this change (an exit, a door, the bus): without a connection the player may stay where he is.
func change_room(id: String, spawn: String, may_stay: bool = false) -> bool:
	if transitioning:
		return false
	transitioning = true
	if room and room.player:
		room.player.control_enabled = false
		GameState.hp = room.player.hp
	await SceneFlow.fade_out(0.22)
	if not await Packs.need(id, may_stay):
		transitioning = false
		if room and room.player:
			room._player_control()      # (a scene may have begun behind the waiting screen)
			room._bounce_back("The next district has not arrived yet.")
		await SceneFlow.fade_in(0.22)
		return false
	Story.on_room_exit(room)
	_load_room(id, spawn)
	await get_tree().process_frame
	transitioning = false
	await SceneFlow.fade_in(0.22)
	return true

## The bus. Whoever does not get there gets the fare back. The night bus pass of the fair makes it free.
func bus_fare() -> int:
	return 0 if GameState.has_prize("pass") else int(Content.services.bus.price)

func ride(stop: String, spawn: String, fare: int) -> void:
	if not await change_room(stop, spawn, true):
		GameState.cash += fare
		GameState.cash_changed.emit(GameState.cash, fare)

func autosave() -> void:
	if After.job != null and not After.job.saves_here():
		return      # in the middle of a call, a bout or a ride there is nothing to come back to
	if room and room.player and room.player.hp > 0:      # (whoever lies on the ground: GameState.to_dict)
		GameState.hp = room.player.hp
	SaveService.save_game()

func is_sim_paused() -> bool:
	return sim_hold

func dialogue_active() -> bool:
	return dialogue.active

func _direct(notes: Dictionary) -> void:
	if is_instance_valid(room):
		room.direct(notes)

# ---------------------------------------------------------------- dialogue helpers
func say(id: String) -> void:
	var lines := Content.lines(id)
	if lines.is_empty():
		push_warning("missing dialogue " + id)
		return
	await say_lines(lines)

func say_lines(lines: Array) -> void:
	var here := room
	var was_cut := room.cutscene if room else false
	if room and not was_cut:
		room.set_cutscene(true)
	await dialogue.play(lines)
	if room and room == here and not was_cut:
		room.set_cutscene(false)

func ask(line: Array, options: Array) -> int:
	var here := room
	var was_cut := room.cutscene if room else false
	if room and not was_cut:
		room.set_cutscene(true)
	var r := await dialogue.ask(line, options)
	if room and room == here and not was_cut:
		room.set_cutscene(false)
	return r

func toast(msg: String, col: Color = UIKit.CREAM) -> void:
	hud.toast(Story.format_text(msg), col)

func hint(msg: String, dur: float = 6.0) -> void:
	hud.show_hint(Story.format_text(msg), dur)

func bark(actor: Actor, line_id: String) -> void:
	var lines := Content.lines(line_id)
	if lines.is_empty():
		return
	var l: Array = lines[0]
	hud.toast("%s: %s" % [Content.character_name(l[0]), Story.format_text(l[2])], Color(1, 0.8, 0.6), 2.4)

var _carded: Dictionary = {}

func boss_bar(bosses) -> void:
	hud.set_bosses(bosses if bosses else [])
	if bosses and not bosses.is_empty():
		var names: Array = []
		var sub := ""
		for b in bosses:
			if not is_instance_valid(b):
				continue
			if names.find(b.display_name) < 0:
				names.append(b.display_name)
			var bid: String = str(b.get("boss_id")) if b.get("boss_id") != null else ""
			var bd: Dictionary = Content.enemies.get("bosses", {}).get(bid, {})
			if sub == "":
				sub = str(bd.get("title", b.get("title") if b.get("title") != null else ""))
		var key := " & ".join(names)
		if not _carded.has(key) and key != "":
			_carded[key] = true
			hud.show_card(key, sub)
			if room:
				room.impulse(Vector2(0, 1), 1.2)

## End-of-game card (run stats + device performance); returns when the player continues to the credits.
func show_run_summary() -> void:
	var m := RunSummaryMenu.new()
	push_menu(m)
	await m.closed

## Boss phase change: flash, a short slow-motion beat and a camera kick. Gameplay state is not altered.
func phase_beat() -> void:
	hud.screen_flash(0.75)
	if room:
		room.impulse(Vector2(0, 1), 2.5)
	if Settings.flash > 0.0:
		Engine.time_scale = 0.4
		await get_tree().create_timer(0.35, true, false, true).timeout
		Engine.time_scale = 1.0

# ---------------------------------------------------------------- menus
func push_menu(m: Control) -> void:
	if not menus.is_empty():
		menus[-1].remember_focus()
		# a dialog over a menu (Menu.over_parent) leaves that menu on screen behind it
		if not (m is Menu and m.over_parent):
			menus[-1].visible = false
	m.host = self
	menus.append(m)
	menu_layer.add_child(m)
	get_tree().paused = true
	touch.visible_for_menus(true)
	Audio.sfx("ui_open", -6.0, 0.0)

func pop_menu(m: Control) -> void:
	menus.erase(m)
	m.queue_free()
	if menus.is_empty():
		get_tree().paused = false
		touch.visible_for_menus(false)
		if room and room.player:
			room.player.lock_input(10)
	else:
		menus[-1].visible = true
		menus[-1].restore_focus()
	Audio.sfx("ui_close", -8.0, 0.0)

func top_menu() -> Control:
	return menus[-1] if not menus.is_empty() else null

func close_all_menus() -> void:
	for m in menus.duplicate():
		m.queue_free()
	menus.clear()
	get_tree().paused = false
	touch.visible_for_menus(false)

func can_open_menu() -> bool:
	return menus.is_empty() and not transitioning and not dialogue.active and not defeated and room != null and not room.cutscene

func _unhandled_input(event: InputEvent) -> void:
	if not can_open_menu():
		return
	if event.is_action_pressed("pause"):
		get_viewport().set_input_as_handled()
		open_pause()
	elif event.is_action_pressed("status"):
		get_viewport().set_input_as_handled()
		push_menu(StatusMenu.new())

func open_pause() -> void:
	if can_open_menu():
		push_menu(PauseMenu.new())

func open_shop(shop_id: String) -> void:
	var m := ShopMenu.new()
	m.shop_id = shop_id
	var cash0 := GameState.cash
	push_menu(m)
	await m.closed
	if GameState.cash < cash0:
		Playtest.once("first_purchase")
		Playtest.count("purchases")
		Playtest.count("spent", "", cash0 - GameState.cash)

func open_bus() -> void:
	if Courier.active():
		toast("No buses on a rush job. Bellwether pays for legs, not fares.")
		return
	if room and room.exits_locked:
		toast(room.lock_reason if room.lock_reason != "" else "You can't leave yet!")
		return
	if GameState.stage == "a4_date" and room and room.district == "boardwalk":
		toast(str(Content.short.get("a4_bus_date", "Not tonight.")))
		return
	if not GameState.check(Content.services.bus.get("requires", "")):
		toast("No buses are running. The Chain Dogs keep jumping the drivers.")
		return
	var m := MapMenu.new()
	m.bus_mode = true
	push_menu(m)

## The street closes (the title, the credits, another game). Whoever outlives it (the autoloads, their parts, scenes that wait for their next
## second) finds from now on that there is none, instead of holding on to a thing that is gone: a call on a freed object ends the whole game.
func _exit_tree() -> void:
	_watch_page(false)
	for it in [Story, Quests, Courier, Chains]:
		if it.world == self:
			it.world = null

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		if can_open_menu() and not OS.has_feature("editor_hint"):
			open_pause()

## A browser sends no word of the kind above when another tab or another app comes to the front (an iPad does it with every message that
## is tapped). It only stops drawing, and the fight went on under his nose the moment he came back.
var _hidden_word: JavaScriptObject = null       # whoever does not keep it is never called

func _watch_page(on: bool) -> void:
	if not OS.has_feature("web"):
		return
	var page := JavaScriptBridge.get_interface("document")
	if on and _hidden_word == null:
		_hidden_word = JavaScriptBridge.create_callback(func(_e): page_hidden = page_hidden or bool(page.hidden))
		page.addEventListener("visibilitychange", _hidden_word)
	elif not on and _hidden_word != null:
		page.removeEventListener("visibilitychange", _hidden_word)
		_hidden_word = null

var page_hidden := false                         # it was away: the first picture he sees again is the pause

func _come_back() -> void:
	page_hidden = false
	if can_open_menu():
		open_pause()

func _on_pad_disconnected() -> void:
	if can_open_menu():
		open_pause()
		toast("Controller disconnected. Game paused.")

# ---------------------------------------------------------------- defeat
func on_player_defeated() -> void:
	if defeated:
		return
	if (Story.ladder_active or Story.sparring) and room and room.player:
		# A ladder or sparring knockout ends the session (no defeat screen, no penalty): Nico gets back up at half HP.
		Story.ladder_knockout()
		var p: Player = room.player
		await get_tree().create_timer(1.0).timeout
		if is_instance_valid(p):
			p.get_up(GameState.hp)
		return
	if After.job != null:                  # a call, a bout or a ride: it ends in its own way
		defeated = true
		var here := room
		var seen_to: bool = await After.knocked_out(room)
		defeated = false
		if seen_to or not is_instance_valid(here):
			return
	defeated = true
	GameState.stats.deaths = int(GameState.stats.get("deaths", 0)) + 1
	Playtest.once("first_ko")
	Playtest.count("ko", room.room_id if room else "?")
	Audio.play_music("defeat", 0.3)
	var loss := GameState.defeat_penalty()
	await get_tree().create_timer(1.2).timeout
	var m := DefeatMenu.new()
	m.loss = loss
	m.boss_retry = room != null and room.boss_active
	m.retry_room = room.room_id if room else ""
	m.retry_enabled = Story.can_retry_here(room)
	push_menu(m)

func respawn_at_hub(loss: int) -> void:
	GameState.spend(loss)
	GameState.hp = GameState.max_hp()
	defeated = false
	close_all_menus()
	Story.on_defeat_reset()
	await SceneFlow.fade_out(0.3)
	await Packs.need(GameState.hub_room)
	_load_room(GameState.hub_room, "south")
	await get_tree().process_frame
	await SceneFlow.fade_in(0.4)
	toast("You came to at %s. Lost $%d." % [Content.room(GameState.hub_room).get("name", "the diner"), loss])

func retry_here(loss: int) -> void:
	GameState.spend(loss)
	GameState.hp = GameState.max_hp()
	defeated = false
	close_all_menus()
	var rid := room.room_id
	var spawn := Story.retry_spawn(room)
	Story.on_defeat_reset(true)
	await SceneFlow.fade_out(0.3)
	_load_room(rid, spawn)
	await get_tree().process_frame
	await SceneFlow.fade_in(0.4)

func quit_to_title() -> void:
	close_all_menus()
	get_tree().paused = false
	SceneFlow.to_title()
