extends AfterPart
## THE STORY, second file (see story.gd): the two who call. One says nothing and taps with his fingers: the drummer, from the first card
## without words to the breakfast table (ah_drum1 to ah_drum8, ah_home, ah_line3). The other one is a stationmaster, every evening at
## 6:15: the telephone in the winding house, what lies in each station, the hatch, Arthur, his bench, Ticket No. 1. Same data, same
## book: it says so in root(). What a scene is made of (camera, pauses, walks, talks with cues, things that are drawn) lies in story.gd: `st`.
##
##   await After.parts.callers.station_opened(room, "sx_kettle")     a guardian of the line has said his last word (line.gd). Kettle Street
##                                        and the pier end the service up in the daylight: the sheet comes there, and line.gd's ride is over
##   await After.parts.callers.before_bout(room)                     before the first bout of an evening in the tent (bigtop.gd)
##
## In the book: drum (the step he has reached), told_drum (seconds until Tess knew), drum_at (when Nico heard the name, as long as she
## does not), stand (0 beside her, 1 between them, 2 where she can see him), kid, home, phone, salt, canal, kettle, hatch, arthur, plaque,
## price, asked; frank_n and bench_n count the visits of those two, who are not always there.

const DateThings := preload("res://scripts/act4/date_things.gd")

func root() -> String:
	return "story"

## The first file of the story, with everything a scene is made of.
var st: Node:
	get: return After.parts.story

func _now(key: String) -> int:
	return int(book().get(key, 0))

## Saved, whatever runs: the tent and the line write the game in their own way, or he would wake up in the middle of a ring.
func _keep() -> void:
	if After.job == null:
		save()
	elif After.job == After.parts.get("bigtop"):
		After.job._write()
	elif After.job == After.parts.get("line"):
		After.job._save()

## A part of a conversation, because something happens in between: its lines from `from` up to, not including, `to`; `cues` count from the
## first line of the conversation. Whoever is `unseen` has a telephone for a face. False = SKIP, or the room is gone.
func _part(room, id: String, from: int, to: int = 99, cues: Dictionary = {}, unseen: String = "") -> bool:
	if not valid(room):
		return false
	var box: DialogueBox = world.dialogue
	var turn := func(_notes):
		if valid(room) and cues.has(box.idx + from):
			(cues[box.idx + from] as Callable).call()
	box.line_shown.connect(turn)
	var lines: Array = Content.lines(id).slice(from, to).duplicate(true)
	for l in lines:
		if l[0] == unseen:
			l[0] = "voice"
	await world.say_lines(lines)
	box.line_shown.disconnect(turn)
	return valid(room) and box.idx >= box.lines.size()

## One word on the button, and it waits for a thumb, any of the five; after `patience` seconds it happens by itself. False = the room is gone.
func _hand(room, word: String, patience: float) -> bool:
	if not valid(room):
		return false
	var p: Player = room.player
	var got := [false]
	p.set_calm({"speed": 0.0, "keys": ["punch", "kick", "jump", "guard"], "drop": false})
	var t := 0
	while valid(room) and not got[0] and t < int(patience * 60.0):
		if not get_tree().paused:
			t += 1
			if t < 14:
				p.buf.clear()
			elif t == 14:
				room.offer("hand", word, word, p, func(): got[0] = true, Vector2(9999, 9999))
			for a in ["punch", "kick", "jump", "guard"]:
				if t >= 14 and p.consume(a):
					got[0] = true
		await get_tree().physics_frame
	if valid(room):
		room.withdraw("hand")
		p.set_calm({})
	return valid(room)

## PUNCH and KICK do at an offered place what ACTION does there: a telephone, a gate that stands ajar.
func _struck(room, id: String) -> bool:
	var p: Player = room.player
	return p.control_enabled and p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) <= 1 and str(room.offer_for(p).get("id", "")) == id

## SKIP in the corner for a long stretch without words: true in the list once it was pressed.
func _skipper(room) -> Array:
	var gone_on := [false, null]
	var s := DateThings.Skipper.new()
	s.quiet = true
	s.room = room
	s.pressed.connect(func(): gone_on[0] = true)
	room.add_child(s)
	gone_on[1] = s
	return gone_on

func _no_skipper(s: Array) -> void:
	if is_instance_valid(s[1]):
		s[1].queue_free()

## Waits `secs`, or until SKIP. True while the room is there.
func _long(room, secs: float, s: Array) -> bool:
	await until(room, func(): return s[0], secs)
	return valid(room)

func _strip(room, id: String, on: bool) -> void:
	if room.vis != null and room.vis.life != null:
		for x in room.vis.life.reels:
			if x.name == id and is_instance_valid(x.spr):
				x.spr.visible = on

## The painter has drawn this state of the room already: then nothing has to be drawn over it.
func _painted(room, id: String) -> bool:
	return room.vis.gated.any(func(g): return g.name == id)

func _ring_at(room, at: Vector2) -> CombatMarks.Zone:
	var ring := CombatMarks.Zone.new()
	ring.position = at
	ring.look(CombatMarks.USE_COL, 26.0, 10.0, 0.5)
	ring.z_index = -14
	room.add_child(ring)
	return ring

func _away(n) -> void:
	if is_instance_valid(n):
		n.queue_free()

## To another room in the middle of a scene (see go() in part.gd), which has the room to itself.
var _bringing := false
func _bring(id: String, spawn: String, secs: float) -> Node:
	_bringing = true
	var room: Node = await go(id, spawn, secs)
	_bringing = false
	return room

# ---------------------------------------------------------------- the fingers
## Eight bars of a waltz on wood. The last beat of the eight begins at SHORT: whoever stops there leaves it out, and he always does.
const BEAT := 0.4545
const SHORT := 10.467
const WHOLE := 10.9
const START := 7.73                  # the last two bars
var _drum: AudioStreamPlayer = null
var _drum_till := 0
var _drum_again := false

func _fingers(from: float = 0.0, to: float = SHORT, db: float = -3.0, again: bool = false) -> void:
	_hush()
	if not Audio.unlocked or not Audio.has_sfx("fingers"):
		return
	_drum = AudioStreamPlayer.new()
	_drum.bus = "SFX"
	_drum.process_mode = Node.PROCESS_MODE_PAUSABLE
	_drum.stream = Audio._stream("res://assets/audio/sfx/fingers.ogg")
	_drum.volume_db = db
	add_child(_drum)
	_drum.play(from)
	_drum_till = Engine.get_physics_frames() + int((to - from) * 60.0)
	_drum_again = again

func _hush() -> void:
	_drum_again = false
	_away(_drum)
	_drum = null

# ---------------------------------------------------------------- what stays in the rooms, and what happens by itself
var _tick := 0
var _offered := ""                   # what offers itself at a station: the stairs of Kettle Street, the open door of the mail car
var _zone: CombatMarks.Zone = null   # the gold ring at a thing of the line that still waits for him

func leave(_room: Node) -> void:
	_hush()
	_zone = null

func enter(room: Node) -> void:
	_hush()
	if _bringing:
		Story.busy = true                  # nothing that is due in this room begins behind the dark, or two scenes would run at once
	_tick = 0
	_zone = null
	_offered = ""
	match str(room.room_id):
		"int_records":
			if GameState.spawn == "x:440" and has("sx_hatch"):
				Audio.sfx("desk_bell", -4.0)            # whoever comes up through the floor rings the bell of the counter
			_furnish_shop(room)
			_line_three(room)
		"int_diner":
			_now_and_then(room, "frank_n", 3, ["frank"], GameState.check("act4_done & ah:drum>=8"))
		"bw_steps":
			if not _now_and_then(room, "bench_n", 2, ["arthur", "birdie"], GameState.check("act4_done & ah:bench")):
				room.vis.show_state("bench_shoes", true, true)       # two pairs of shoes under it: the man who hated the sea is in it
			elif GameState.check("act4_done & ah:bench"):
				_on_the_bench(room)
		"ul_vault":
			_winding_house(room)
		"sx_sea":
			if After.job == null and has("sx_sea_open") and not has("sx_day") and not After.parts.opening.arthur_sits():
				After.parts.arthur.at_board(room)

## From the second evening to the sixth, in the last third of the main event, somebody drums along: brushes, very light, under Walter's
## piano. Whoever looks sees a man on the riser in the dark. Nobody says a word about it, and when the ring is empty his stool still turns.
var sits_in := false
func _drums_along(room) -> void:
	var b: Node = After.parts.bigtop
	var on: bool = After.job == b and room.room_id == "bw_bigtop" and b.company == null and int(b.no) >= 2 and int(b.no) <= 6 and not has("ah_drum_on") and b.state == "guest"
	if on and not sits_in:
		var left := 0.0
		var whole := 1.0
		for g in b.guests:
			if is_instance_valid(g.b):
				whole += float(g.b.max_hp)
				left += 0.0 if g.out else float(maxi(0, g.b.hp))
		on = whole > 1.0 and left < whole / 3.0
	if on == sits_in:
		return
	sits_in = on
	if room.room_id == "bw_bigtop":
		room.vis.show_state("drum_on", on)                      # the cloth is off, and somebody puts it back afterwards
		room.vis.show_state("an_drummer", on)
	if on:
		room.vis.life.play("an_drummer", "play")
		Audio.other_take("bigtop", "bigtop_drums", 2.4)
	else:
		Audio.other_take("bigtop_drums", "bigtop", 1.0)
		if room.room_id == "bw_bigtop":
			var s = st._bit(room, STOOL, _stool, {"live": true, "stay": true, "own_light": true})
			s.z_index = -2
			get_tree().create_timer(5.0).timeout.connect(_away.bind(s))

## They are not always there: on every `each`-th visit only, from the first. False = this time they are not (and would be otherwise).
func _now_and_then(room, key: String, each: int, who: Array, due: bool) -> bool:
	if not due:
		return true
	book()[key] = _now(key) + 1
	if _now(key) % each == 1 or each == 1:
		return true
	for id in who:
		gone(room, id)
	return false

## Whoever comes near the two of them on their bench hears what they are at. Once a visit.
func _on_the_bench(room) -> void:
	if await until(room, func():
			var a: NPC = room.find_npc("arthur")
			return a != null and absf(room.player.position.x - a.position.x) < 120.0 and After.job == null and st.quiet(room)):
		await bubbles(room, "ah_bench")

func _physics_process(_d: float) -> void:
	if _drum != null and Engine.get_physics_frames() >= _drum_till:
		if _drum_again and is_instance_valid(_drum):
			var db := _drum.volume_db
			_away(_drum)
			_drum = null
			_fingers_later(db)
		else:
			_hush()
	_tick += 1
	if _offered != "" and world != null and is_instance_valid(world) and valid(world.room) and _struck(world.room, _offered):
		_taken(world.room)
	if _tick % 20 == 0 and world != null and is_instance_valid(world) and valid(world.room):
		_still_waits(world.room)
		_drums_along(world.room)

func _fingers_later(db: float) -> void:
	var room: Node = world.room
	_drum_again = true
	if await wait(room, 0.8) and _drum == null and _drum_again:
		_fingers(0.0, SHORT, db, true)

## What a broken-off evening has left undone in a station: the bag in the mail car, the stairs, the ticket. Nothing of it can be missed for
## good, and none of it begins in a fight. A service closes the street, and in a closed street nobody can use a thing or a door: whatever
## waits here has to be an offer.
func _still_waits(room) -> void:
	var l: Node = After.parts.get("line")
	var free: bool = not Story.busy and not room.cutscene and not room.combat_active() and not world.transitioning and not world.dialogue_active() \
		and (After.job == null or After.job == l and l.lingers())
	var at := Vector2.INF
	match str(room.room_id):
		"sx_canal":
			if has("sx_canal_open") and _now("canal") == 0:
				at = MAILCAR + Vector2(0, 2)
		"sx_kettle":
			if has("sx_kettle_open") and not has("sx_hatch"):
				at = STAIRS
		"sx_sea":
			if has("sx_sea_open") and _now("arthur") == 1 and free:
				var a: NPC = After.parts.arthur.at_board(room)
				if absf(a.position.x - room.player.position.x) < 150.0:
					_sea_opened(room)
				return
	if at == Vector2.INF or not free:
		_away(_zone)
		_zone = null
		if _offered != "":
			room.withdraw(_offered)
			_offered = ""
		return
	if not is_instance_valid(_zone):
		_zone = _ring_at(room, at)
	if _offered == "" and room.room_id == "sx_kettle":
		_offered = "stairs"
		room.offer("stairs", short("sx_go_in"), _stair_label(), STAIRS, _taken.bind(room), Vector2(30, 34))
	elif _offered == "" and room.room_id == "sx_canal":
		_offered = "mailcar"
		room.offer("mailcar", short("call look"), short("sx_mailcar"), MAILCAR, _taken.bind(room), Vector2(38, 50))

func _taken(room) -> void:
	var what := _offered
	_offered = ""
	room.withdraw(what)
	if what == "stairs":
		_up_the_stairs(room)
	elif what == "mailcar" and not Story.busy and _now("canal") == 0:
		ah_canal(room)


# ================================================================ THE DRUMMER
const DESK := Vector2(790, 236)          # Tess in front of her desk in the tent
const STAND := Vector2(536, 228)         # where one steps down from the bandstand
const STOOL := Vector2(505, 157)
const MID := Vector2(640, 281)
const WALTER := Vector2(410, 172)

## While somebody is on line three and nobody opens the board, the telephone in the shop rings; ACTION answers it.
const PHONE := Vector2(226, 238)
func _line_three(room) -> void:
	await get_tree().physics_frame
	var free := func() -> bool: return valid(room) and st.quiet(room) and After.job == null and not Story.busy and not room.cutscene and not world.dialogue_active()
	if not valid(room) or st.line3() == "" or st.upstairs() or GameState.check(st.AWAY) or st.due("int_records") != "":
		return
	var id: String = st.line3()
	if id == "ah_line3" or not await wait(room, 1.4):         # his good night is on the board, and nowhere else
		return
	var got := [false]
	var t := 0
	while valid(room) and st.line3() == id:
		if get_tree().paused or not free.call():
			room.withdraw("line3")
		else:
			if room.offers.is_empty():
				room.offer("line3", short("sx_answer"), short("call line3"), PHONE, func(): got[0] = true, Vector2(34, 30))
			if t % 180 == 0 and t % 1500 < 700:                # six times, and a while later again
				Audio.sfx("phone_ring", -9.0, 0.0)
			t += 1
			got[0] = got[0] or _struck(room, "line3")
		if got[0]:
			room.withdraw("line3")
			await After.on_event(room, id)
			return
		await get_tree().physics_frame
	if valid(room):
		room.withdraw("line3")

## Both at the telephone in the booth: she before the pane, he in its door.
func _booth(room) -> NPC:
	st._open(room, 226.0)
	st._customer_leaves(room)
	var t: NPC = st._tess(room, st.BOOTH, -1)
	room.act(t, "headphones", -1)
	await st._go(room, room.player, st.DOOR, 95.0)
	if not valid(room):
		return t
	face(room.player, -1)
	return t

func _booth_end(room) -> void:
	_hush()
	st._done()
	if not valid(room):
		return
	room.vis.show_state("on_air", GameState.check("gate:calls"))
	room.player.scripted_anim = ""
	st._tess_stays(room, st.BOOTH)
	close(room)
	music()

func ah_drum1(room) -> void:
	if _now("drum") > 0:
		return
	book()["drum"] = 1
	_keep()
	var t: NPC = await _booth(room)
	var click := func():
		_hush()
		if await wait(room, 0.9) and Story.busy:
			_fingers(0.0, 2.6, -5.0)
	var off := func():
		_hush()
		Audio.sfx("phone_click")
		room.act(t, "", 1)
	await st._talk(room, "ah_drum1", {1: func(): _fingers(0.0, SHORT, -4.0, true), 2: func(): room.act(t, "headphones", -1), 3: click, 4: off, 5: func(): room.act(t, "", 1)})
	if valid(room):
		await st._rest(room, 0.5)
	_booth_end(room)

## One beat short, every time. She taps it on the microphone, and somebody taps it back.
func ah_drum2(room) -> void:
	if _now("drum") != 1:
		return
	book()["drum"] = 2
	_keep()
	var t: NPC = await _booth(room)
	_fingers(0.0, SHORT, -4.0, true)
	var on: bool = await st._talk(room, "ah_drum2", {0: func(): room.act(t, "", 1), 2: func(): room.act(t, "headphones", -1), 3: func(): room.act(t, "headphones", -1),
		4: func(): _fingers(START, SHORT, -1.0), 5: func(): room.act(t, "", 1)})
	_hush()
	if on:
		room.act(t, "offer", -1)
		Audio.sfx("wood_knock", -5.0, 0.0, 1.5)          # her pencil on the microphone, once
		if await st._rest(room, 0.5):
			room.act(t, "headphones", -1)
			Audio.sfx("radio_static", -20.0, 0.0)
		on = await st._rest(room, 2.5)
	if on:
		Audio.sfx("wood_knock", -11.0, 0.0, 0.85)
		on = await st._talk(room, "ah_drum2_b")
	if on:                                                # the photograph hangs on the pane. He looks a moment too long, and says nothing
		room.act(room.player, "look_up", -1)
		await st._rest(room, 0.7)
	_booth_end(room)

# ---------------------------------------------------------------- the name, and how long it takes to tell her
func _tent(room, x: float, zoom: float, level: float, dark_: float) -> void:
	st._open(room, x, zoom, level)
	Audio.stop_music(0.8)
	room.vis.set_darkness(dark_, 0.8)
	for id in ["crowd_w", "crowd_e", "front_heads"]:
		room.vis.life.play(id, "sit")

## The tent as the evening left it: Tess at her desk, its own light and its own song, and nobody in the ring who was not there before.
func _tent_end(room) -> void:
	_hush()
	st._done()
	if not valid(room):
		return
	for id in ["frank", "tess", "eli"]:
		if room.find_npc(id) != null:             # her light goes with her
			After.parts.bigtop._spots_off(room.find_npc(id))
		gone(room, id)
	After.parts.bigtop.painted("tess", true)
	room.vis.life.play("an_tess", "listen")
	room.vis.life.play("an_walter", "play")
	room.vis.set_darkness(After.parts.bigtop.num("lights", "dark", 0.7), 0.3)
	var p: Player = room.player
	p.scripted_anim = ""
	p.set_calm({})
	p.position = room.clamp_ground(Vector2(clampf(p.position.x, 380.0, 900.0), maxf(p.position.y, 240.0)))
	close(room)
	world.play_room_music(0.6)

## Tess has come out from behind her desk.
func _tess_in_ring(room, at: Vector2 = DESK, look: int = -1) -> NPC:
	After.parts.bigtop.painted("tess", false)
	var t: NPC = st._tess(room, at, look)
	t.talkable = false
	After.parts.bigtop.spot(t, After.parts.bigtop.WARM)
	return t

## A stool that somebody has just left. It has a patch, so one sees it turn.
func _stool(n) -> void:
	var a: float = 9.0 * (1.0 - pow(1.0 - minf(n.t / 5.0, 1.0), 2.2))
	if SpriteLib.draw_thing(n, "drum_stool", int(a / 3.0 * 4.0) % 4):
		return
	n.draw_line(Vector2(0, -2), Vector2(0, -9), st.INK, 2.4)
	for x in [-5.0, 5.0]:
		n.draw_line(Vector2(0, -4), Vector2(x, 0.5), st.INK, 1.6)
	n.draw_set_transform(Vector2(0, -10), 0.0, Vector2(1.0, 0.42))
	n.draw_circle(Vector2(0, 4), 8.0, st.INK)
	n.draw_circle(Vector2.ZERO, 8.0, st.INK)
	n.draw_circle(Vector2.ZERO, 6.9, Color("8e3038"))
	n.draw_circle(Vector2(cos(a * TAU / 3.0), sin(a * TAU / 3.0)) * 3.8, 2.2, Color("dcc8a0"))
	n.draw_set_transform(Vector2.ZERO)

func ah_drum3(room) -> void:
	if _now("drum") != 2:
		return
	book()["drum"] = 3
	book()["drum_at"] = int(Time.get_unix_time_from_system())
	_keep()
	_tent(room, 480.0, 1.5, 196.0, 0.42)
	var p: Player = room.player
	st._bit(room, STOOL, _stool, {"live": true, "own_light": true}).z_index = -2
	Audio.play_music("late_piano", 0.6)
	room.vis.life.play("an_walter", "play")
	await st._go(room, p, Vector2(556, 240), 95.0)
	if valid(room):
		room.act(p, "look_up", -1)
		await st._rest(room, 2.6)
		if not valid(room):
			return
		room.act(p, "", -1)
	await st._talk(room, "ah_drum3", {1: func(): room.vis.life.play("an_walter", "look", "play"), 2: func(): room.act(p, "point_up", -1), 3: func(): room.act(p, "", -1),
		4: func(): room.vis.life.play("an_walter", "play"), 8: func(): room.vis.life.play("an_walter", "look", "play")})
	if valid(room):
		await _clock(room)

## YOU HAVEN'T TOLD HER 0:00. Nothing is in his way but sawdust, and nobody says what to do. After three quarters of a minute she comes to him.
const WAITS := 45.0
func _clock(room) -> void:
	var p: Player = room.player
	st._drop_bits()
	var t := _tess_in_ring(room)
	st._bit(room, t.position, func(n): _cable(n, n.at_hand()), {"on": t, "own_light": true})
	p.scripted_anim = ""
	room.release_camera()
	room.set_cutscene(false)
	var ticks := 0
	while valid(room) and p.position.distance_to(t.position) > 44.0:
		if not get_tree().paused:
			var line := "%s %d:%02d" % [short("hud tell_clock"), ticks / 3600, ticks / 60 % 60]
			if world.hud.timer_label.text != line:
				world.hud.set_timer(line)
			ticks += 1
			if ticks > int(WAITS * 60.0):
				var d := (p.position - t.position).normalized()
				t.scripted_anim = "walk"
				t.facing = 1 if d.x > 0.0 else -1
				t.position += d * 1.4
			else:
				face(t, 1 if p.position.x > t.position.x else -1)
		await get_tree().physics_frame
	if not valid(room):
		return
	book()["told_drum"] = ticks / 60
	_she_knows()
	open(room)
	world.hud.set_timer("")
	await _told(room, t)
	if valid(room):
		await dark(true, 0.6)
		_tent_end(room)
		await dark(false, 0.4)

func _she_knows() -> void:
	book()["drum"] = 4
	book().erase("drum_at")
	_keep()

## A cable, half wound up.
func _cable(n: Node2D, h: Vector2) -> void:
	if SpriteLib.draw_thing(n, "cable_coil", 0, h):
		return
	for r in [7.0, 5.6]:
		n.draw_arc(h + Vector2(1, 5), r, 0.0, TAU, 20, st.INK, 1.7)
	n.draw_polyline(PackedVector2Array([h + Vector2(6, 9), h + Vector2(10, 18), Vector2(16, -1), Vector2(34, 1)]), st.INK, 1.7)

## At Rosie's, when he has left the tent without a word (the game was closed before he reached her). The clock has gone on.
func ah_drum4(room) -> void:
	if _now("drum") != 3:
		return
	var since := int(Time.get_unix_time_from_system()) - int(book().get("drum_at", 0))
	book()["told_drum"] = clampi(since, 13, 599999)
	_she_knows()
	st._open(room, 250.0, 1.5)
	st._customer_leaves(room)
	Audio.stop_music(0.8)
	var t: NPC = st._tess(room, Vector2(268, 262), -1)
	await st._go(room, room.player, Vector2(222, 262), 95.0)
	if not valid(room):
		return
	await _told(room, t)
	if valid(room):
		await dark(true, 0.6)
		st._done()
		room.player.scripted_anim = ""
		st._tess_stays(room, st.COUNTER)
		close(room)
		music()
		await dark(false, 0.4)

## He says it, she counts to three, and then she sweeps. Both rooms.
func _told(room, t: NPC) -> void:
	var p: Player = room.player
	var tent: bool = room.room_id == "bw_bigtop"
	face_each_other(p, t)
	room.act(t, "stand")
	st._look(room, (p.position.x + t.position.x) * 0.5, 1.6, 206.0)
	var on: bool = await st._talk(room, "ah_drum4_1")
	if on:
		await st._rest(room, 0.7)
		on = await st._talk(room, "ah_drum4_" + ("fast" if _now("told_drum") <= 12 else "slow"))
	if on:
		room.act(t, "", -p.facing)
		await st._rest(room, 0.9)
		on = await st._talk(room, "ah_drum4_2", {0: func(): room.act(t, "count" if t.has_pose("count") else "look_up"), 1: func(): room.act(t, ""), 2: func(): face_each_other(p, t),
			4: func(): room.act(t, "", 1)})
	if on:
		st._drop_bits()
		if tent:
			await _sweep(room, t, Vector2(836, 262), Vector2(548, 240), Vector2(700, 230), 9.0)
		else:
			await _sweep(room, t, Vector2(330, 286), Vector2(150, 286), Vector2(284, 246), 7.0)

## From one end to the other, and he sits where she can see him and does not help. In the ring she ends below the empty stool, looks up at it
## and leaves it as it is.
func _sweep(room, t: NPC, from: Vector2, to: Vector2, seat: Vector2, secs: float) -> void:
	var p: Player = room.player
	st._go(room, p, seat, 80.0)
	await st._go(room, t, from, 100.0)
	if not valid(room):
		return
	st._scene += 1                                         # whoever still walks has arrived
	p.position = seat
	room.act(p, "sit", 1 if from.x > seat.x else -1)
	st._bit(room, t.position, _broom, {"on": t, "own_light": true})
	if room.room_id == "bw_bigtop":
		st._bit(room, STOOL, _stool, {"live": true, "own_light": true}).z_index = -2
	t.scripted_anim = "broom"
	t.facing = -1
	var s := _skipper(room)
	var n := int(secs * 60.0)
	var i := 0
	while valid(room) and i < n and not s[0]:
		if not get_tree().paused:
			i += 1
			t.position = from.lerp(to, float(i) / n)
			room.cam_focus = clampf(t.position.x + 40.0, 0.0, room.width)
			face(p, 1 if t.position.x > p.position.x else -1)
			if i % 55 == 20:
				Audio.sfx("slippers", -9.0)
			if i == 180:
				bubbles(room, "ah_drum4")
		await get_tree().physics_frame
	if valid(room) and not s[0]:
		t.position = to
		room.act(t, "broom_up", -1)
		await _long(room, 1.8, s)
	_no_skipper(s)

## Down from her hand to the floor, to and fro.
func _broom(n: Node2D) -> void:
	var h: Vector2 = n.at_hand()
	var way := Vector2.from_angle(deg_to_rad(n.hand.hand_angle()))      # from the upper hand to the floor, as her sheet has it
	if way.y < 0.5:
		way = Vector2(0.5, 1.0).normalized()
	var foot: Vector2 = h + way * ((-1.0 - h.y) / way.y)
	var pic := SpriteLib.thing("broom")
	if not pic.is_empty():
		var far := foot.distance_to(h)
		n.draw_set_transform(foot, (-way).angle() + PI * 0.5)
		for part in [[-5.0, far - 10.4], [far - 6.8, far - 1.8], [far + 1.8, far + 4.0]]:      # her fists are closed round it
			var cut := Rect2(0, pic.oy - part[1] * pic.den, pic.w, (part[1] - part[0]) * pic.den)
			n.draw_texture_rect_region(pic.tex, Rect2(-pic.ox / pic.den, -part[1], pic.w / pic.den, part[1] - part[0]), cut)
		n.draw_set_transform(Vector2.ZERO)
		return
	for part in [[foot, h + way * 10.4], [h + way * 6.8, h + way * 1.8], [h - way * 1.8, h - way * 4.0]]:
		n.draw_line(part[0], part[1], st.INK, 3.4)
		n.draw_line(part[0], part[1], Color("b98a54"), 1.8)
	var side := Vector2(6.5, 0)
	n.draw_colored_polygon(PackedVector2Array([foot + Vector2(-3, -8), foot + Vector2(3, -8), foot + side + Vector2(1, 1), foot - side + Vector2(-1, 1)]), st.INK)
	n.draw_colored_polygon(PackedVector2Array([foot + Vector2(-2, -7), foot + Vector2(2, -7), foot + side, foot - side]), Color("d9b45c"))

# ---------------------------------------------------------------- four minutes
const ON_AIR := Vector2(193, 138)
func ah_drum5(room) -> void:
	if _now("drum") != 4:
		return
	book()["drum"] = 5
	_keep()
	var p: Player = room.player
	var t: NPC = await _booth(room)
	_fingers(0.0, SHORT, -5.0, true)
	var on: bool = await _part(room, "ah_drum5_1", 0, 1, {0: func(): room.act(t, "", 1)})
	if on:
		await st._go(room, p, Vector2(400, 248), 130.0)               # to the listening post; it is out of the picture
	if valid(room):
		_hush()
		Audio.stop_music(0.3)
		room.act(t, "offer", -1)
		if on:
			st._look(room, ON_AIR.x, 3.0, ON_AIR.y + 12.0)             # the lamp over her head, as large as it is to her
			await st._rest(room, 0.8)
	if valid(room):
		room.vis.show_state("on_air", false)
		Audio.sfx("click", 0.0, 0.0)
		if on:
			await st._rest(room, 0.9)
			_fingers(0.0, SHORT, -3.0, true)
			st._look(room, 226.0)
			room.act(t, "headphones", -1)
			st._go(room, p, st.DOOR, 95.0)
	var last := func():
		room.act(t, "headphones", -1)
		if await wait(room, 1.1):
			for i in 3:
				if not Story.busy or not valid(room):
					return
				Audio.sfx("wood_knock", -6.0, 0.0, 0.85)
				await wait(room, BEAT)
			if valid(room) and Story.busy:
				Audio.sfx("phone_click", -3.0)
	if on:
		on = await _part(room, "ah_drum5_1", 1, 7, {2: _hush, 3: func(): room.act(t, "phone", -1), 6: func(): face(p, -1)})
	if on:
		await st._rest(room, 1.0)
		on = await _part(room, "ah_drum5_1", 7, 8, {7: last})
	_hush()
	if on:
		await st._rest(room, 2.0)                                      # the receiver stays in her hand
		on = await st._talk(room, "ah_drum5_2", {0: func(): room.act(t, "phone", -1), 1: func(): room.act(t, "", 1), 2: func(): room.act(t, "", 1)})
	if on:
		await st._rest(room, 0.6)
	_booth_end(room)

# ---------------------------------------------------------------- the bench
## Somebody goes out through the flap, a pair of brushes in his back pocket. Nico goes after him, under the pier, and none of his three calls
## makes the man turn: he has to be overtaken. Then the bench on the pier, and the same evening Tess.
const FLAP := Vector2(958, 282)
func ah_drum6(room) -> void:
	if _now("drum") != 5:
		return
	book()["drum"] = 6
	Story._note("ah_drummer")
	_keep()
	_tent(room, 560.0, 1.25, 206.0, 0.42)
	var p: Player = room.player
	var f := person(room, "frank", STAND, {"facing": 1, "pose": ""})
	After.parts.bigtop.spot(f, After.parts.bigtop.WARM)
	room.vis.life.play("an_walter", "play")
	Audio.play_music("late_piano", 0.6)
	face(p, -1 if p.position.x > f.position.x else 1)
	if p.position.y > 296.0:                 # a phone would cut off his feet at the front of the ring
		st._go(room, p, Vector2(p.position.x, 290.0), 90.0)
	if await st._rest(room, 0.8):
		st._go(room, f, Vector2(690, 262), 60.0)
		await st._rest(room, 1.6)
	if not valid(room):
		return
	# from here on he has the stick; whoever does not follow is on his way after some seconds all the same
	room.release_camera()
	room.set_cutscene(false)
	st._scene += 1
	f.position = Vector2(maxf(f.position.x, 640.0), 262)
	var ticks := 0
	while valid(room) and p.position.x < 880.0 and ticks < 600:
		if not get_tree().paused:
			ticks += 1
			if is_instance_valid(f):
				f.scripted_anim = "walk"
				f.facing = 1
				f.position = f.position.move_toward(FLAP + Vector2(60, 0), 1.0)
				if f.position.x > FLAP.x + 40.0:
					gone(room, "frank")
		await get_tree().physics_frame
	if not valid(room):
		return
	var beach: Node = await _bring("bw_under", "x:930", 0.3)
	if beach != null:
		await _after_him(beach)

func _after_him(room) -> void:
	open(room)
	var p: Player = room.player
	var f := person(room, "frank", Vector2(862, 262), {"facing": -1})
	f.scripted_anim = "walk"
	p.position = Vector2(934, 264)
	p.facing = -1
	Audio.stop_music(0.5)
	room.set_arena(40, 1060)
	room.lock_exits(true, str(After.parts.bigtop.own().get("sheet", {}).get("locked", "")))
	await dark(false, 0.4)
	if not valid(room):
		return
	room.set_cutscene(false)
	var called := [0, 0]                              # how often, and when for the last time
	var t := [0]
	var cry := func():
		if called[0] < 3 and t[0] - called[1] > 50 or called[1] == 0:
			called[0] += 1
			called[1] = t[0]
			bubbles(room, "ah_drum6_" + ["a", "b", "c"][called[0] - 1])
	room.offer("cry", short("ah_call"), short("ah_call"), p, cry, Vector2(9999, 9999))
	while valid(room) and is_instance_valid(f):
		if not get_tree().paused:
			t[0] += 1
			if called[0] < 3:
				if _struck(room, "cry"):
					cry.call()
				if t[0] - called[1] >= 360 or called[1] == 0 and t[0] >= 360:
					cry.call()
				f.position.x = maxf(minf(f.position.x - 1.0, maxf(p.position.x - 70.0, f.position.x - 3.2)), 330.0)
			else:
				room.withdraw("cry")
				f.position.x = maxf(f.position.x - 0.8, 330.0)
				if p.position.x < f.position.x - 30.0:
					break
			f.scripted_anim = "walk" if f.position.x > 331.0 else ""
			f.facing = -1
			if called[0] >= 3 and (t[0] > 1200 or t[0] - called[1] > 480):
				break
		await get_tree().physics_frame
	if not valid(room):
		return
	room.withdraw("cry")
	open(room)
	f.scripted_anim = ""
	st._look(room, f.position.x - 20.0, 1.7, 206.0)
	if p.position.x > f.position.x - 30.0:                 # he has stopped by himself: a shadow has come up beside his
		await st._go(room, p, f.position + Vector2(-46, 0), 120.0)
	else:
		await st._go(room, p, Vector2(f.position.x - 46.0, f.position.y), 80.0)
	if not valid(room):
		return
	face(p, 1)
	f.facing = -1
	await st._rest(room, 0.5)
	var loses := func():                                    # he looks at the sea while he says it, and Frank has to bend to see his mouth
		room.act(p, "stand", -1)
		f.position.x -= 11.0
		room.act(f, "look_down", -1)
	var finds := func():
		room.act(p, "", 1)
		room.act(f, "", -1)
	var on: bool = await st._talk(room, "ah_drum6_1", {5: func(): room.act(p, "pockets", 1), 7: loses, 8: finds})
	if not valid(room):
		return
	if on:
		var pier: Node = await _bring("bw_wheel", "x:1006", 0.5)
		if pier != null:
			await _bench(pier)
	else:
		await _to_tess(room)

func _bench(room) -> void:
	st._open(room, 1022.0, 1.7, 196.0)
	Audio.stop_music(0.5)
	var p: Player = room.player
	var f := person(room, "frank", Vector2(1038, 227), {"facing": -1})
	room.act(f, "drum_air", -1)
	p.position = Vector2(1004, 227)
	room.act(p, "sit", 1)
	await dark(false, 0.5)
	if valid(room):
		_fingers(0.0, SHORT, -12.0, true)
		await st._rest(room, 1.4)
		await st._talk(room, "ah_drum6_2", {3: func(): room.act(f, "sit", 1), 5: func(): room.act(f, "sit", -1), 6: func(): room.act(f, "drum_air", -1)})
	_hush()
	if valid(room):
		await _to_tess(room)

## Back in through the flap: one lamp in the tent, and it is hers.
func _to_tess(_from) -> void:
	st._done()
	var room: Node = await _bring("bw_bigtop", "x:930", 0.5)
	if room == null:
		return
	After.parts.bigtop._crew(false)
	_tent(room, 860.0, 1.0, -1.0, 0.36)
	room.release_camera()
	var p: Player = room.player
	p.position = Vector2(924, 281)
	p.facing = -1
	var t := _tess_in_ring(room, DESK, 1)
	st._bit(room, t.position, func(n): _cable(n, n.at_hand()), {"on": t, "own_light": true})
	await dark(false, 0.5)
	if not valid(room):
		return
	room.set_cutscene(false)
	var ticks := 0
	while valid(room) and p.position.distance_to(t.position) > 46.0 and ticks < 720:
		if not get_tree().paused:
			ticks += 1
		await get_tree().physics_frame
	if not valid(room):
		return
	open(room)
	if p.position.distance_to(t.position) > 46.0:
		await st._go(room, p, t.position + Vector2(42, 6), 110.0)
	if not valid(room):
		return
	face_each_other(p, t)
	st._look(room, (p.position.x + t.position.x) * 0.5, 1.6, 206.0)
	await st._talk(room, "ah_drum6_tell", {1: func(): room.act(t, ""), 3: func(): st._drop_bits(), 5: func(): room.act(p, "pockets"), 7: func(): room.act(t, "look_up"), 9: func(): room.act(t, "")})
	if valid(room):
		_tent_end(room)

# ---------------------------------------------------------------- where Nico stands
const POOLS := [[Vector2(-26, 12), 22.0], [Vector2(22, 8), 17.0], [Vector2(92, 6), 26.0]]

## Three soft pools of light on the sawdust. They know who stands in them.
class Pools extends Node2D:
	var room: Node
	var k := [0.0, 0.0, 0.0]
	var on := 1.0
	func _init() -> void:
		material = CanvasItemMaterial.new()
		material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		z_index = -14
	func at() -> int:
		var best := -1
		for i in 3:
			var d: Vector2 = room.player.position - position - POOLS[i][0]
			if Vector2(d.x, d.y * 1.7).length() <= float(POOLS[i][1]) + 4.0 and (best < 0 or d.length() < (room.player.position - position - POOLS[best][0]).length()):
				best = i
		return best
	func _process(_d: float) -> void:
		if not is_instance_valid(room) or room.player == null:
			return
		var here := at()
		for i in 3:
			k[i] = move_toward(k[i], 1.0 if i == here else 0.0, 0.07)
		queue_redraw()
	func _draw() -> void:
		for i in 3:
			var r: float = POOLS[i][1]
			draw_set_transform(POOLS[i][0], 0.0, Vector2(1.0, 0.55))
			for j in 4:
				draw_circle(Vector2.ZERO, r * (1.15 - j * 0.2), Color(1.0, 0.86, 0.52, (0.07 + 0.13 * k[i]) * on))
			draw_arc(Vector2.ZERO, r, 0.0, TAU, 40, Color(1.0, 0.92, 0.66, (0.35 + 0.55 * k[i]) * on), 1.4, true)

func ah_drum7(room) -> void:
	if _now("drum") != 6:
		return
	book()["drum"] = 7
	book()["stand"] = 0
	flag("ah_drum_on")
	_keep()
	room.vis.show_state("an_drummer", false)          # he is in the ring yet, not behind his drums
	room.vis.show_state("drum_on", false)
	_tent(room, 600.0, 1.4, 212.0, 0.3)
	var p: Player = room.player
	p.position = Vector2(668, 330)
	p.facing = 1
	var f := person(room, "frank", STAND, {"facing": 1})
	var eli := person(room, "eli", Vector2(930, 236), {"facing": -1})
	st._bit(room, STOOL, _stool, {"live": true, "own_light": true}).z_index = -2
	Audio.play_music("late_piano", 0.6)
	room.vis.life.play("an_walter", "play")
	var on := true
	if await st._rest(room, 1.6):
		st._go(room, f, MID + Vector2(44, 0), 58.0)
		await st._rest(room, 2.5)
	if not valid(room):
		return
	st._scene += 1                                         # whatever a tap has done to his walk: here the light catches him
	f.position = MID + Vector2(44, 0)
	room.act(f, "stand", 1)
	room.vis.set_darkness(1.0, 0.0)
	Audio.sfx("breaker", 0.0, 0.0)
	Audio.stop_music(0.05)
	room.vis.life.play("an_walter", "look")
	st._look(room, 780.0, 1.15, 200.0)
	room.act(eli, "cheer", -1)
	room.shake(2)
	if await st._rest(room, 1.2):
		await bubbles(room, "ah_drum7_eli")
	if not valid(room):
		return
	st._look(room, 794.0, 2.8, 142.0)                      # the microphone, laid on the table
	await st._rest(room, 0.7)
	if not valid(room):
		return
	Audio.sfx("click", 0.0, 0.0)
	await st._rest(room, 0.7)
	if not valid(room):
		return
	var t := _tess_in_ring(room, Vector2(790, 232), -1)
	await _where(room, t, f)
	if not valid(room):
		return
	on = await _again(room, t, f)
	if valid(room):
		await _vacancy(room, t, f, on)

## She walks, slowly, and he has the stick as long as she does and three seconds more. No box asks him anything.
func _where(room, t: NPC, f: NPC) -> void:
	var p: Player = room.player
	var pools := Pools.new()
	pools.room = room
	pools.position = MID
	room.add_child(pools)
	st._look(room, MID.x + 40.0, 1.35, 226.0)
	room.set_cutscene(false)
	room.act(f, "stand", 1)
	room.act(eli_of(room), "stand", -1)
	hint("ah_where", 7.0)
	var way := [Vector2(712, 252), Vector2(640, 262), MID]
	var still := 0
	while valid(room) and still < 180:
		if not get_tree().paused:
			if way.is_empty():
				still += 1
				t.scripted_anim = "stand"
				t.facing = 1
			else:
				var d: Vector2 = way[0] - t.position
				if d.length() <= 0.6:
					way.pop_front()
				else:
					t.scripted_anim = "walk"
					t.facing = 1 if d.x > 0.0 else -1
					t.position += d.normalized() * minf(34.0 / 60.0, d.length())
				f.facing = 1 if t.position.x > f.position.x else -1
		await get_tree().physics_frame
	if not valid(room):
		_away(pools)
		return
	var here := maxi(pools.at(), 0)
	book()["stand"] = here
	_keep()
	open(room)
	f.facing = -1
	_away(pools)
	match here:
		0:
			await st._go(room, p, MID + Vector2(-22, 0), 70.0)
			if valid(room):
				room.act(t, "hold_hand_back", 1)
				room.act(p, "hold_hand", 1)
				await st._rest(room, 0.6)
		1:
			face(p, 1)
			await bubbles(room, "ah_drum7_a")
			if valid(room):                                  # by the sleeve, like a chair
				room.act(t, "hold_sleeve", 1)
				await st._go(room, p, MID + Vector2(-34, 4), 55.0)
			if valid(room):
				room.act(t, "stand", 1)
				room.act(p, "stand", 1)
		2:
			await st._go(room, p, MID + Vector2(92, 6), 60.0)
			if valid(room):
				room.act(p, "stand", -1)
				await st._rest(room, 0.4)
				if not valid(room):
					return
				room.act(t, "look_up", 1)                     # over his shoulder, once, and a nod
				await st._rest(room, 0.5)
				if not valid(room):
					return
				room.act(t, "stand", 1)

func eli_of(room) -> NPC:
	return room.find_npc("eli")

func _again(room, t: NPC, f: NPC) -> bool:
	st._look(room, MID.x + 34.0, 1.7, 226.0)
	room.act(f, "count", -1)
	var held: bool = _now("stand") == 0
	var pose_t := func(n: String):
		if not held:
			room.act(t, n, 1)
	var on: bool = await st._talk(room, "ah_drum7_1", {0: func(): room.act(f, "count", -1), 1: func(): pose_t.call("stand"), 6: func(): room.act(f, "phone" if f.has_pose("phone") else "look_down", -1),
		7: func(): room.act(f, "count", -1)})
	if not on:
		return false
	# She says it again. No words, nothing is explained: two people from the side, and a piano that is a little too loud for anybody else.
	Audio.play_music("late_piano", 0.6)
	room.vis.life.play("an_walter", "play")
	if held:
		room.act(t, "hold_hand_back", 1)
	else:
		room.act(t, "talk", 1)
	var s := _skipper(room)
	st._look(room, MID.x + 30.0, 2.0, 236.0)
	if await _long(room, 5.0, s):
		room.act(f, "stand", -1)                             # his fingers, which have never stopped, stop
	if valid(room):
		await _long(room, 3.0, s)
	_no_skipper(s)
	return valid(room) and not s[0]

func _vacancy(room, t: NPC, f: NPC, on: bool) -> void:
	st._look(room, MID.x + 30.0, 1.7, 226.0)
	if _now("stand") != 0:
		room.act(t, "stand", 1)
	on = await st._talk(room, "ah_drum7_2", {0: func(): face(f, -1)})
	if _now("stand") == 2:
		book()["kid"] = 1
		if on:
			await st._rest(room, 0.4)
			on = await st._talk(room, "ah_drum7_kid", {1: func(): room.act(f, "look_down", -1)})
	if not valid(room):
		return
	Audio.stop_music(1.2)
	st._look(room, 560.0, 1.4, 196.0)
	if on:
		await st._go(room, f, STAND, 85.0)
	if valid(room) and on:                                   # down onto the stool
		f.position = STOOL
		room.act(f, "sit_down", 1)
		await st._rest(room, 0.9)
	if valid(room):
		_strip(room, "an_drummer", true)                     # his jacket hangs over the stool, the cloth is off, and he sits
		if _reel(room, "an_drummer"):
			st._drop_bits()
			gone(room, "frank")
		else:                                                # with all the lamps on nobody is painted behind the drums: he stays himself
			f.position = STOOL
			room.act(f, "brushes", 1)
		room.vis.show_state("an_drummer", true)
		room.vis.show_state("drum_on", true)
		Audio.sfx("cloth", -6.0)
		if room.vis.life.play("an_drummer", "play"):
			_reel_still(room, "an_drummer", true)
		face(t, -1)
		face(room.player, -1)
		await st._rest(room, 1.5)
	if valid(room):
		_reel_still(room, "an_drummer", false)
		var there := is_instance_valid(f) and f.position == STOOL
		if there:
			room.act(f, "brush_beat", 1)
			await st._rest(room, 0.12)
		Audio.sfx("beat_last", 3.0, 0.0)                     # one single beat: the one that was always missing
		if await st._rest(room, 0.35):
			_reel_still(room, "an_drummer", true)
		if there and valid(room):
			room.act(f, "brushes", 1)
		await st._rest(room, 1.0)
	if valid(room):
		_reel_still(room, "an_drummer", false)
		st._look(room, 610.0, 1.4, 206.0)
		await bubbles(room, "ah_drum7_end")
	if valid(room) and is_instance_valid(f) and f.position == STOOL:      # the lamps go down, and he sits there in the dark
		room.vis.set_darkness(After.parts.bigtop.num("lights", "dark", 0.7), 0.5)
		f.create_tween().tween_property(f, "modulate:a", 0.0, 0.7)
		await st._rest(room, 0.7)
	if valid(room):
		_tent_end(room)

## The drums in the tent: a cloth, and afterwards a man who says what he thinks of where Nico stood.
func use_bt_drums(_room, _prop) -> void:
	if has("ah_drum_on"):
		await Story._say("ah_frank_%d" % _now("stand"))
	else:
		await world.say_lines([["narrator", "neutral", str(Content.looks["bt_drums"][0][1])]])

func _reel(room, id: String) -> bool:
	return room.vis.life.reels.any(func(x): return x.name == id and is_instance_valid(x.spr))

## The painted drummer holds his brushes still.
func _reel_still(room, id: String, on: bool) -> void:
	for x in room.vis.life.reels:
		if x.name == id and is_instance_valid(x.spr):
			x.spr.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
			if on:
				x.spr.frame = 0

# ---------------------------------------------------------------- hours, and breakfast
## She forgot to tell him something. She shouts it across the whole ring, on the next evening, before the first bout; then she walks over.
func before_bout(room) -> void:
	if _now("drum") < 7 or _now("kid") > 0 or room.room_id != "bw_bigtop" or After.job == null or int(After.job.get("no")) == 8:
		return
	book()["kid"] = 1
	_keep()
	st._open(room, 660.0, 1.2, 200.0)
	await st._rest(room, 0.6)
	if not valid(room):
		return
	var words: Array = Content.bubbles["ah_kid_1"]
	room.vis.life.play("an_tess", "talk", "look")
	if not await voice(room, Vector2(796, 112), str(words[0][1])) or not await voice(room, Vector2(519, 108), str(words[1][1])):
		return
	var t := _tess_in_ring(room, Vector2(780, 234), -1)
	st._look(room, 600.0, 1.4, 196.0)
	var s := _skipper(room)
	t.scripted_anim = "walk"
	while valid(room) and t.position.x > 548.0 and not s[0]:
		if not get_tree().paused:
			t.position.x -= 48.0 / 60.0
		await get_tree().physics_frame
	_no_skipper(s)
	if valid(room):
		t.position.x = 548.0
		room.act(t, "look_up", -1)
		words = Content.bubbles["ah_kid_2"]
		if await bubble(room, t, str(words[0][1])) and await voice(room, Vector2(519, 108), str(words[1][1])):
			await st._rest(room, 0.8)
	if valid(room):
		await dark(true, 0.3)
		_tent_end(room)
		room.player.position = Vector2(700, 296)
		await dark(false, 0.3)

func ah_home(room) -> void:
	if _now("home") > 0:
		return
	book()["home"] = 1                                       # from here on story.gd counts the visits
	save()
	st._open(room, 420.0)
	var p: Player = room.player
	var t: NPC = st._tess(room, st.COUNTER, 1)
	room.act(t, "lean_on", 1)
	await st._go(room, p, Vector2(430, 274), 95.0)
	if not valid(room):
		return
	face(p, -1)
	var n := _now("stand")
	var hand := func(): room.act(p, "shy", -1)
	var cues: Dictionary = [{0: func(): room.act(t, "", 1), 1: hand, 2: func(): room.act(p, "", -1), 5: func(): room.act(t, "shy", 1), 6: func(): room.act(t, "", 1)},
		{0: func(): room.act(t, "", 1), 1: func(): room.act(p, "pockets", -1), 4: func(): room.act(t, "laugh", 1), 5: func(): room.act(t, "", 1)},
		{0: func(): room.act(t, "", 1), 1: func(): room.act(p, "pockets", -1), 2: func(): room.act(t, "offer", 1)}][n]
	if await st._talk(room, "ah_home_%d" % n, cues):
		await st._rest(room, 0.7)
	st._done()
	if valid(room):
		p.scripted_anim = ""
		st._tess_stays(room, st.COUNTER)
		close(room)

## KNOCK ON THE BEAT, says the sign on the booth. Three bars, and the last beat too.
func ah_drum8(room) -> void:
	if _now("drum") != 7:
		return
	book()["drum"] = 8
	save()
	var p: Player = room.player
	st._open(room, 206.0, 2.0, 212.0)
	st._customer_leaves(room)
	Audio.stop_music(0.8)
	var t: NPC = st._tess(room, st.BOOTH, -1)
	room.act(t, "headphones", -1)
	await st._go(room, p, Vector2(226, 246), 95.0)
	if not valid(room):
		return
	face(p, -1)
	var f := person(room, "frank", Vector2(292, 242), {"facing": -1})
	room.act(f, "cap_hold", -1)
	await st._rest(room, 0.9)
	var from := Engine.get_physics_frames()
	for i in 9:
		if not valid(room) or st._tapped(from):
			break
		Audio.sfx("wood_knock", -1.0 if i % 3 == 0 else -5.0, 0.0, 0.95 if i % 3 == 0 else 1.08)
		if i == 5:
			room.act(t, "stand", -1)                          # she takes her hand off the switches, and does not turn round
		await until(room, func(): return st._tapped(from), BEAT)
	if not valid(room):
		return
	room.act(t, "stand", -1)
	await st._rest(room, 0.9)
	if not valid(room):
		return
	st._look(room, 246.0, 1.8, 212.0)
	face(p, 1)
	room.act(t, "stand", 1)
	var on: bool = await st._talk(room, "ah_drum8_1", {0: func(): room.act(t, "stand", 1), 2: func(): room.act(t, "", 1)})
	if on:
		music("late_piano", 1.2)
		st._look(room, 318.0, 1.7, 206.0)
		room.act(f, "")
		st._go(room, t, Vector2(312, 246), 62.0)
		st._go(room, p, Vector2(284, 256), 62.0)
		await st._go(room, f, Vector2(352, 242), 50.0)          # along the shelves, from A
		if valid(room):
			st._scene += 1
			t.scripted_anim = ""
			p.scripted_anim = ""
			t.position = Vector2(312, 246)
			p.position = Vector2(284, 256)
			face(t, 1)
			face(p, 1)
			room.act(f, "look_up", 1) if f.has_pose("look_up") else room.act(f, "stand", 1)
			await st._rest(room, 0.8)
		var taps := func():
			room.act(f, "count", 1)
			_fingers(0.0, WHOLE, -9.0)
		on = await st._talk(room, "ah_drum8_2", {0: func(): face(f, -1), 2: taps, 3: func(): room.act(t, "offer", 1), 5: func(): room.act(t, "", 1), 6: func(): room.act(f, "", -1), 7: func(): room.act(t, "laugh", 1)})
		if on:
			await st._rest(room, 0.8)
	_hush()
	st._done()
	if valid(room):
		p.scripted_anim = ""
		st._stands(f, Vector2(352, 242), 1)
		f.home = f.position
		f.talkable = true
		st._tess_stays(room, st.BOOTH)
		close(room)
		music()
		world.hud.refresh_objective()

## For ever, after every ten calls: the whole waltz now, and somebody wishes him a good night.
func ah_line3(room) -> void:
	if _now("since8") < 10:
		return
	book()["since8"] = 0
	Pay.give({"tickets": 1})
	_keep()
	var t: NPC = await _booth(room)
	if not valid(room):
		return
	var s := _skipper(room)
	_fingers(0.0, WHOLE, -2.0)
	if await _long(room, 6.0, s) and not s[0]:
		room.act(t, "shy", -1)
	await _long(room, WHOLE - 5.6, s)
	_no_skipper(s)
	if valid(room):
		room.act(t, "headphones", -1)
		await bubbles(room, "ah_line3")
		if not valid(room):
			return
		Audio.sfx("phone_click", -5.0)
	_booth_end(room)

# ================================================================ THE STATIONMASTER
const VAULT_PHONE := Vector2(334, 224)
const LEVER := Vector2(224, 224)
const CAGE := Vector2(86, 214)
var _bell := 0.0                 # the telephone in the winding house rings: seconds that are left of it

## The telephone and, once it is there, the cage; as long as the painter has not put them into the picture.
func _winding_house(room) -> void:
	if GameState.check("act4_done & ah:card"):
		_pull = 3 if _now("phone") > 0 else 0
		st._bit(room, LEVER + Vector2(13, -4.5), _long_lever, {"stay": true, "live": true, "own_light": SpriteLib.has_thing("long_lever")})
	if GameState.check("act4_done & ah:card") and not _painted(room, "phone"):
		st._bit(room, VAULT_PHONE, _wall_phone, {"stay": true, "live": true})
	if GameState.check("gate:line"):
		if not _painted(room, "lift_up"):
			st._bit(room, CAGE, func(n): _cage(n, 1.0), {"stay": true})

## The long lever on its iron post, before Otis pulls it and for ever after. Its handle goes where his hands go (Otis, pose "lever").
const HANDLE := [Vector2(10.1, -29.0), Vector2(10.3, -25.5), Vector2(11.9, -20.2), Vector2(13.1, -16.1)]
var _pull := 0
func _long_lever(n) -> void:
	var hub := Vector2(0, -15)
	var tip: Vector2 = hub + (HANDLE[_pull] - hub).normalized() * 21.0
	if SpriteLib.draw_thing(n, "long_lever"):
		n.draw_set_transform(hub, (tip - hub).angle() + PI * 0.5)
		SpriteLib.draw_thing(n, "lever_arm")
		n.draw_set_transform(Vector2.ZERO)
		return
	for w in [1.2, 0.0]:
		var iron: Color = st.INK if w > 0.0 else Color("4d6b70")
		n.draw_rect(Rect2(-6 - w, -2 - w, 12 + 2 * w, 2 + 2 * w), iron)
		n.draw_rect(Rect2(-2.2 - w, -15 - w, 4.4 + 2 * w, 14 + 2 * w), iron)
		n.draw_circle(hub, 5.0 + w, iron)
		n.draw_line(hub, tip, st.INK if w > 0.0 else Color("93a9ae"), 2.2 + 2 * w)
		n.draw_line(tip, tip + (hub - tip) * 0.32, st.INK if w > 0.0 else Color("c8483c"), 3.4 + 2 * w)
	n.draw_circle(hub, 1.6, Color("e8b84a"))

func _wall_phone(n) -> void:
	_bell = maxf(_bell - get_process_delta_time(), 0.0)
	var hop := -1.0 if fmod(_bell, 0.12) > 0.06 else 0.0
	var y := -62.0 + hop
	n.draw_rect(Rect2(-9, y, 18, 26), st.INK)
	n.draw_rect(Rect2(-7.6, y + 1.4, 15.2, 23.2), Color("b8863a"))
	n.draw_circle(Vector2(0, y + 9), 5.4, st.INK)
	n.draw_circle(Vector2(0, y + 9), 4.2, Color("e9d2a0"))
	n.draw_circle(Vector2(0, y + 9), 1.6, Color("6b4a22"))
	n.draw_rect(Rect2(-13, y + 1, 5, 19), st.INK)
	n.draw_rect(Rect2(-12, y + 2, 3, 17), Color("3a2c40"))
	n.draw_rect(Rect2(-8, y - 17, 16, 12), st.INK)
	n.draw_rect(Rect2(-7, y - 16, 14, 10), st.PAPER)
	n.draw_string(UIKit.font_big, Vector2(-9, y - 8.6), "6:15", HORIZONTAL_ALIGNMENT_CENTER, 18, 6, st.INK)
	var lit := _bell > 0.0 and fmod(_bell, 0.5) > 0.2
	n.draw_circle(Vector2(15, y - 3), 3.6, st.INK)
	n.draw_circle(Vector2(15, y - 3), 2.6, Color("ff6a3a") if lit else Color("5a2a2a"))
	if lit:
		n.draw_circle(Vector2(15, y - 3), 9.0, Color(1.0, 0.5, 0.25, 0.25))

## `up` = how far it has come out of the floor. A lamp burns in it, and nobody has switched it on.
func _cage(n: Node2D, up: float) -> void:
	var h := 92.0 * up
	if h < 6.0:
		return
	var top := -h
	n.draw_rect(Rect2(-36, top, 72, h), Color(0.13, 0.08, 0.13, 0.82))
	var lamp := Vector2(0, top + 20.0)
	if h > 24.0:
		for r in [30.0, 22.0, 13.0]:
			n.draw_circle(lamp, minf(r, h - 22.0), Color(1.0, 0.74, 0.36, 0.17))
		n.draw_line(Vector2(0, top), lamp, st.INK, 1.4)
		n.draw_circle(lamp, 4.4, st.INK)
		n.draw_circle(lamp, 3.2, Color("fff0c0"))
	var brass := Color("b08436")
	for i in 5:                                             # the folding gate
		var x := -36.0 + i * 14.4
		var low := maxf(top + 8.0, -84.0)
		for k in 3:
			var y0 := low + k * 28.0
			if y0 < -2.0:
				var y1 := minf(y0 + 28.0, 0.0)
				var part := (y1 - y0) / 28.0
				n.draw_line(Vector2(x, y0), Vector2(x + 14.4 * part, y1), brass, 1.1)
				n.draw_line(Vector2(x + 14.4, y0), Vector2(x + 14.4 * (1.0 - part), y1), brass, 1.1)
	for x in [-36.0, 33.0]:
		n.draw_rect(Rect2(x - 1.0, top, 5, h), st.INK)
		n.draw_rect(Rect2(x, top, 3, h), brass)
	n.draw_rect(Rect2(-39, top - 7.0, 78, 9), st.INK)
	n.draw_rect(Rect2(-37.6, top - 5.6, 75.2, 6), Color("c79a44"))

## The lamp over the painted telephone.
func _lamp_blinks(room, on: bool) -> void:
	for id in ["phone_ring", "phone_bell"]:
		room.vis.show_state(id, on, true)

## It rings until somebody picks it up. False = the room is gone.
func _rings(room) -> bool:
	var got := [false]
	var ring := _ring_at(room, VAULT_PHONE + Vector2(0, 4))
	_lamp_blinks(room, true)
	var t := 0
	while valid(room) and not got[0]:
		if not get_tree().paused and not world.dialogue_active():
			if room.combat_active():
				room.withdraw("phone")
			elif room.offers.is_empty():
				room.offer("phone", short("sx_answer"), short("sx_answer"), VAULT_PHONE, func(): got[0] = true, Vector2(34, 34))
			got[0] = got[0] or _struck(room, "phone")
			if t % 170 == 0:
				_bell = 1.4
				Audio.sfx("phone_ring", -4.0 - minf(absf(room.player.position.x - VAULT_PHONE.x) * 0.012, 9.0), 0.0, 0.92)
			t += 1
		await get_tree().physics_frame
	_away(ring)
	_bell = 0.0
	if not valid(room):
		return false
	_lamp_blinks(room, false)
	room.withdraw("phone")
	return true

## 6:15, and nobody has laid this wire.
func ah_phone(room) -> void:
	if _now("phone") > 0 or not await _rings(room):
		return
	var p: Player = room.player
	book()["phone"] = 1
	room.vis.show_state("lift_up", false)                    # the way is open, and nobody has seen it yet
	flag("sx_lift")
	flag("sx_mail_wait")
	save()
	st._open(room, 330.0)
	Audio.stop_music(0.8)
	await st._go(room, p, VAULT_PHONE + Vector2(12, 4), 95.0)
	if not valid(room):
		return
	Audio.sfx("phone_click")
	room.act(p, "phone", -1)
	var on := await _part(room, "ah_phone_1", 0, 4, {}, "arthur")
	if on:                                                    # a second and a half of line, and in it, small, a chair falls over
		Audio.sfx("radio_static", -17.0, 0.0)
		await st._rest(room, 0.8)
		if not valid(room):
			return
		Audio.sfx("crate_fall", -19.0, 0.0, 1.5)
		await st._rest(room, 0.8)
		on = await _part(room, "ah_phone_1", 4, 99, {}, "arthur")
	if not valid(room):
		return
	Audio.sfx("phone_click", -4.0)
	room.act(p, "", -1)
	var o := person(room, "otis", Vector2(300, 240) if not on else Vector2(150, 240), {"facing": 1})
	st._bit(room, o.position, _lantern, {"on": o, "own_light": true})
	if on:
		st._look(room, 290.0)
		await st._go(room, o, Vector2(286, 240), 75.0)
		on = await st._talk(room, "ah_phone_2", {0: func(): face(o, 1), 4: func(): face(o, -1)})
	if not valid(room):
		return
	st._look(room, 170.0, 1.3, 196.0)
	if on:
		await st._go(room, o, LEVER + Vector2(38, -4), 75.0)      # his hands at the painted lever
		if not valid(room):
			return
	face(o, -1)
	face(p, -1)
	var up := [1.0 if not on else 0.0]
	var cage = null
	if not _painted(room, "lift_up"):
		cage = st._bit(room, CAGE, func(n): _cage(n, up[0]), {"live": true, "stay": true})
	if on:                                                    # the engine of 1931, all of it
		room.act(o, "lever", -1)
		Audio.sfx("metal_clang", -5.0, 0.0, 0.7)
		var s := _skipper(room)
		for i in 300:
			if not valid(room) or s[0]:
				break
			_pull = mini(int(i / 12.0), 3)
			if i == 40:
				Audio.sfx("ride_motor", -3.0, 0.0, 0.7)
			if i == 130:
				room.act(o, "look_up", -1)
			if i in [60, 140, 220]:
				room.shake(2)
				Audio.sfx("chain_rise", -6.0, 0.04, 0.8)
			up[0] = smoothstep(80.0, 290.0, float(i))
			await get_tree().physics_frame
		_no_skipper(s)
	if not valid(room):
		return
	up[0] = 1.0
	_pull = 3
	room.act(o, "", -1)
	Audio.sfx("lift_bell", -3.0)
	room.vis.show_state("lift_up", true)
	if on:
		await st._rest(room, 0.7)
		await st._talk(room, "ah_phone_3", {1: func(): face(o, 1)})
	if valid(room):
		st._done()
		st._stands(o, LEVER + Vector2(38, 8), 1)
		p.scripted_anim = ""
		close(room)
		music()
		world.hud.refresh_objective()

## The same telephone after the line has opened: he reports, as he always has, and this time there is something to report.
func ah_phone_after(room) -> void:
	if _now("phone") >= 2 or not await _rings(room):
		return
	book()["phone"] = 2
	save()
	st._open(room, 330.0)
	var p: Player = room.player
	await st._go(room, p, VAULT_PHONE + Vector2(12, 4), 95.0)
	if valid(room):
		Audio.sfx("phone_click")
		room.act(p, "phone", -1)
		if await st._talk(room, "ah_phone_after"):
			await st._rest(room, 0.5)
	if valid(room):
		Audio.sfx("phone_click", -4.0)
		p.scripted_anim = ""
		close(room)

func _lantern(n: Node2D) -> void:
	var h: Vector2 = n.at_hand() if n.hand.scripted_anim != "lever" else Vector2(-13, -14)      # both hands: it stands on the floor
	for i in 8:                                      # soft: no ring to be seen
		n.draw_circle(h + Vector2(0, 9), 18.0 - i * 2.0, Color(1.0, 0.75, 0.35, 0.04))
	if SpriteLib.draw_thing(n, "hand_lantern", int(n.t * 7.0) % 2, h):
		return
	n.draw_rect(Rect2(h.x - 3, h.y + 3, 8, 11), st.INK)
	n.draw_rect(Rect2(h.x - 1.6, h.y + 5, 5.2, 7), Color("ffd67a"))

# ---------------------------------------------------------------- the mouth of the tunnel, and Salt Street
## His very first ride has not begun yet. Somebody down there has been waiting to ask that for forty-nine years.
const MOUTH := Vector2(58, 236)
func ah_salt(room) -> void:
	if _now("salt") > 0:
		return
	book()["salt"] = 1
	st._open(room, 150.0, 1.5, 200.0)
	Audio.stop_music(0.6)
	var p: Player = room.player
	p.position = Vector2(minf(p.position.x, 330.0), clampf(p.position.y, 236.0, 280.0))
	await st._go(room, p, Vector2(182, 256), 85.0)
	if not valid(room):
		return
	face(p, -1)
	await st._rest(room, 0.6)
	if not await bubbles(room, "ah_salt_hello"):
		return
	await st._rest(room, 0.5)
	if valid(room):
		await voice(room, Vector2(56, 150), st._words("ah_salt_echo"), 1.6)
	if not valid(room):
		return
	Audio.sfx("lamp_on", -6.0, 0.0)
	var i := person(room, "inspector", MOUTH, {"sprite": "insp_brawler", "facing": 1})
	st._bit(room, i.position, _lantern, {"on": i, "own_light": true})
	await st._go(room, i, Vector2(126, 252), 60.0)
	if not valid(room):
		return
	face(i, 1)
	await st._rest(room, 0.3)
	await st._talk(room, "ah_salt", {0: func(): room.act(i, "attention", 1), 1: func(): room.act(p, "", -1), 2: func(): room.act(i, "", 1), 7: func(): room.act(p, "pockets", -1),
		8: func(): room.act(i, "salute", 1); Audio.sfx("whistle", -5.0, 0.0, 1.1)})
	if valid(room):
		st._done()
		gone(room, "inspector")
		p.scripted_anim = ""
		p.position = Vector2(182, 256)
		close(room)
		music()
	var l: Node = After.parts.get("line")
	if l != null and After.job == l and not l.stopped.is_connected(_keep_left):
		l.stopped.connect(_keep_left.bind(l.run), CONNECT_ONE_SHOT)

## Over the last one down.
func _keep_left(_worth: Dictionary, of: int) -> void:
	var room: Node = world.room if world != null and is_instance_valid(world) else null
	if not valid(room) or room.room_id != "sx_bore" or of != int(After.parts.get("line").run):      # (another service, perhaps another game)
		return
	var who: Actor = null
	for a in room.actors:
		if a is Enemy and room.on_screen(a, 0) and (who == null or a.position.distance_to(room.player.position) < who.position.distance_to(room.player.position)):
			who = a
	if who != null:
		room.call_out(who, st._words("ah_salt_left"), 2.4)
	else:
		room.call_from(room.player.position + Vector2(-90, -20), st._words("ah_salt_left"), 2.4)

## White pillars, white dust. Two seconds of nothing.
func ah_salt_echo(room) -> void:
	if _now("salt") > 1:
		return
	book()["salt"] = 2
	var p: Player = room.player
	st._open(room, p.position.x - 90.0, 1.2, 190.0)
	Audio.stop_music(0.6)
	await st._go(room, p, p.position + Vector2(-46, 0), 55.0)
	await st._rest(room, 1.6)
	if await bubbles(room, "ah_salt_hello"):
		await st._rest(room, 0.4)
	var echo: Array = Content.bubbles["ah_salt_echo"]
	for i in 2:
		if valid(room):
			await voice(room, Vector2(p.position.x - [150.0, 230.0][i], [150.0, 128.0][i]), str(echo[i][1]), [1.5, 1.2][i])
	if valid(room):
		await st._rest(room, 0.4)
		if not valid(room):
			return
		close(room)
		music()

# ---------------------------------------------------------------- the mail car
const MAILCAR := Vector2(730, 240)
func use_sx_mailcar(room, _prop) -> void:
	if not has("sx_canal_open"):
		world.toast(short("odd door"))
	elif _now("canal") > 0:
		await world.say_lines(Content.lines("ah_canal").slice(0, 1))
	elif not Story.busy:
		await ah_canal(room)

func ah_canal(room) -> void:
	book()["canal"] = 1
	st.set_letter("found", 1)
	GameState.give_key("mailbag")
	flag("sx_mail_wait", false)
	_away(_zone)
	_keep()
	st._open(room, 742.0, 1.5, 196.0)
	Audio.stop_music(0.8)
	var p: Player = room.player
	await st._go(room, p, MAILCAR, 90.0)
	if not valid(room):
		return
	room.act(p, "look_up", 1)
	var i := person(room, "inspector", Vector2(800, 246), {"sprite": "insp_brawler", "facing": -1})      # his cap under his arm: this is a grave to him
	room.act(i, "cap_off", -1)
	var on: bool = await st._talk(room, "ah_canal", {2: func(): room.act(p, "", 1), 3: func(): room.act(p, "", -1)})
	if on:
		room.act(p, "pickup", -1)
		await st._rest(room, 0.4)
	if valid(room):
		Audio.sfx("cloth", -4.0)
		Audio.sfx("splash", -9.0)
		st._bit(room, p.position, _wet_bag, {"on": p, "own_light": true})
		room.act(p, "look_down" if p.has_pose("look_down") else "offer", 1)
		room.act(i, "salute", -1)
		await st._rest(room, 1.8 if on else 0.8)
	if valid(room):
		st._done()
		gone(room, "inspector")
		p.scripted_anim = ""
		close(room)
		music()

## The canvas bag off its hook, and the water runs out of it.
func _wet_bag(n: Node2D) -> void:
	var h: Vector2 = n.at_hand() + Vector2(1, 14)
	if not SpriteLib.draw_thing(n, "wet_sack", 0, h):
		st._icon(n, "mailbag", h, 20.0)
	for i in 5:
		var k := fmod(n.t * 1.8 + i * 0.21, 1.0)
		if n.t < 1.6:
			n.draw_line(h + Vector2(-5 + i * 2.6, k * 12.0), h + Vector2(-5 + i * 2.6, k * 12.0 + 3.0), Color(0.75, 0.92, 0.95, 0.9 * (1.0 - k)), 1.2)

## The picture leaves him for a moment: a yellow lamp in the open door of a car that goes down like a ship.
func _canal_opened(room) -> void:
	open(room)
	if room.player.position.distance_to(MAILCAR) > 200.0:
		await _slide(room, room.cam_x, MAILCAR.x, 1.6)
	if valid(room):
		await st._rest(room, 0.9)
	if valid(room):
		close(room)

## The camera goes along the wall by itself. A tap brings it there.
func _slide(room, from: float, to: float, secs: float, zoom: float = 1.0, level: float = -1.0) -> bool:
	var since := Engine.get_physics_frames()
	var t := 0.0
	while valid(room) and t < secs and not st._tapped(since):
		if not get_tree().paused:
			t += 1.0 / 60.0
			room.focus_camera(lerpf(from, to, smoothstep(0.0, 1.0, t / secs)), zoom, level)
		await get_tree().physics_frame
	if valid(room):
		room.focus_camera(to, zoom, level)
	return valid(room)

# ---------------------------------------------------------------- Kettle Street
const SIGN_X := 640.0
func ah_kettle(room) -> void:
	if _now("kettle") > 0:
		return
	book()["kettle"] = 1
	open(room)
	Audio.stop_music(0.5)
	var p: Player = room.player
	_ticking(room)
	await st._go(room, p, p.position + Vector2(-50, 0), 50.0)
	if await st._rest(room, 0.8):
		await _slide(room, room.cam_x, SIGN_X, 5.0, 1.42, 100.0)
	if valid(room):
		await st._rest(room, 1.3)
	await st._talk(room, "ah_kettle")
	_clock_on = false
	if valid(room):
		await _slide(room, SIGN_X, p.position.x, 1.0, 1.1, 150.0)
	if valid(room):
		p.scripted_anim = ""
		close(room)
		music()

var _clock_on := false
func _ticking(room) -> void:
	_clock_on = true
	while valid(room) and _clock_on:
		Audio.sfx("clack", -17.0, 0.0, 1.8)
		await wait(room, 1.0)

const STAIRS := Vector2(214, 226)
func _stair_label() -> String:
	for d in Content.room("sx_kettle").get("doors", []):
		if d.id == "hatch":
			return str(d.label)
	return ""

## Miss Crisp has said her last word. He has the stick: there is a gate that stands ajar. After a while he goes there by himself.
func _kettle_opened(room) -> void:
	if has("sx_hatch"):
		return
	toast("sx_open_kettle", UIKit.MUSTARD)
	for d in room.data.get("doors", []):
		if d.id == "hatch":
			world.hint(str(d.locked_text), 7.0)
	var p: Player = room.player
	var got := [false]
	var ring := _ring_at(room, STAIRS)
	room.clear_arena()
	room.offer("stairs", short("sx_go_in"), _stair_label(), STAIRS, func(): got[0] = true, Vector2(30, 34))
	await until(room, func(): return got[0] or _struck(room, "stairs") or p.position.distance_to(STAIRS) < 26.0, 16.0)
	_away(ring)
	if valid(room):
		room.withdraw("stairs")
		await _up_the_stairs(room)

func _up_the_stairs(room) -> void:
	if Story.busy or has("sx_hatch"):
		return
	open(room)
	_away(_zone)
	var p: Player = room.player
	await st._go(room, p, STAIRS + Vector2(0, 2), 110.0)
	if valid(room):
		await ah_hatch(room)

const LID := Vector2(440, 252)
## He knocks, and the picture is the shop by night with Tess in it: he is what she hears.
func ah_hatch(room) -> void:
	book()["hatch"] = 1
	flag("sx_hatch")
	_keep()
	Audio.sfx("door_iron", -6.0)
	Audio.stop_music(1.0)
	room.act(room.player, "climb", 1)
	var shop: Node = await _bring("int_records", "x:300", 0.6)
	if shop == null:
		return
	open(shop)
	var from := Engine.get_physics_frames()
	for i in 6:                                                # forty-one of them; one hears the last six
		Audio.sfx("footstep_a" if i % 2 == 0 else "footstep_b", -6.0, 0.0, 0.8)
		await until(shop, func(): return st._tapped(from), 0.26)
	if valid(shop):
		await _knocks(shop)

func _knocks(room) -> void:
	st._open(room, 250.0, 1.4, 214.0)
	st._customer_leaves(room)
	room.vis.show_state("hatch", false, true)
	room.vis.show_state("on_air", true)
	var p: Player = room.player
	p.visible = false
	p.position = LID
	music("late_piano", 1.0)
	Audio.duck_music(true)
	var t: NPC = st._tess(room, st.BOOTH, -1)
	t.talkable = false
	var up := [0]                                              # the lid: shut, a hand's breadth, against the shelf
	var lid: Node2D = st._bit(room, LID + Vector2(0, -8), func(n): _lid(n, up[0]), {"live": true})
	var case_: Node2D = st._bit(room, LID + Vector2(0, -7), _suitcase, {"own_light": true})
	var bell := func():
		Audio.sfx("wood_knock", 0.0, 0.0, 0.8)
		Audio.sfx("desk_bell", -14.0, 0.0, 1.2)
		room.shake(1)
		case_.position.y -= 2.0
		case_.create_tween().tween_property(case_, "position:y", LID.y - 7.0, 0.18)
	room.set_cutscene(false)
	room.act(t, "talk", -1)
	await dark(false, 0.6)
	var on := valid(room)
	# 1. from below: each knock is his, and she has an answer to each
	for i in 3:
		if not valid(room):
			return
		if on:
			if not await _hand(room, short("odd knock"), 8.0):
				return
		bell.call()
		if on:
			await st._rest(room, 0.35)
			if i == 1 and valid(room):
				room.act(t, "", -1)
			on = await _part(room, "ah_hatch_1", i, i + 1, {i: func(): room.act(t, ["talk", "stand", "headphones"][i], [-1, 1, -1][i])})
	if not valid(room):
		return
	# 2. the bat stands beside the counter
	room.set_cutscene(true)
	Audio.stop_music(1.5)
	st._look(room, 404.0, 1.6, 206.0)
	if on:
		await st._go(room, t, Vector2(330, 244), 110.0)
		await st._go(room, t, Vector2(402, 250), 60.0, "bat_walk")
	if valid(room):
		t.position = Vector2(402, 250)
		room.act(t, "bat", 1)
		if on:
			var face_: Control = world.dialogue.portrait           # his face down there is dark, hers is not
			var below := func(): face_.modulate = Color(0.34, 0.30, 0.46)
			var above := func(how: String):
				face_.modulate = Color.WHITE
				room.act(t, how, 1)
			on = await st._talk(room, "ah_hatch_2", {0: below, 1: above.bind("bat"), 2: below, 3: above.bind("bat_tap"), 4: below, 5: above.bind("bat"), 6: below, 7: above.bind("bat")})
			face_.modulate = Color.WHITE
	if not valid(room):
		return
	# 3. a hand's breadth each time; at the third she has a foot
	room.set_cutscene(false)
	room.act(t, "bat", 1)
	for i in 3:
		if on and not await _hand(room, short("ah_push"), 6.0) or not valid(room):
			return
		Audio.sfx("creak" if i < 2 else "crate_fall", -3.0)
		room.shake(2)
		if i < 2:
			up[0] = 1
			case_.position.y = LID.y - 19.0
			await st._rest(room, 0.22 if on else 0.02)
			if valid(room):
				up[0] = 0
				case_.position.y = LID.y - 7.0
				Audio.sfx("land", -6.0)
				await st._rest(room, 0.3 if on else 0.02)
	if not valid(room):
		return
	room.set_cutscene(true)
	room.act(t, "kick" if on else "bat", 1)
	Audio.sfx("cart", -8.0, 0.0, 0.8)
	case_.create_tween().tween_property(case_, "position:x", LID.x + 30.0, 0.8 if on else 0.05)
	await st._rest(room, 0.8 if on else 0.1)
	if not valid(room):
		return
	room.act(t, "bat", 1)
	up[0] = 2
	p.position = LID
	p.facing = -1
	p.z = -24.0
	p.visible = true
	room.spawn_fx("dust", LID + Vector2(0, -6), 0.0)
	Audio.sfx("jump", -6.0)
	for i in 34:                                              # head, shoulders, dust, and then he stands there like a shopkeeper
		if not valid(room):
			return
		p.z = -24.0 * (1.0 - smoothstep(8.0, 33.0, float(i)))
		await get_tree().physics_frame
	p.z = 0.0
	room.act(p, "lean_on", -1)
	if on:
		await st._rest(room, 0.4)
	var radio := func():
		room.act(t, "talk", -1)
		if await wait(room, 1.6) and Story.busy:                # the street has it on: a dog, somebody laughing
			Audio.sfx("dog_bark", -15.0)
			Audio.sfx("applause", -17.0, 0.0, 1.05)
	on = on and await st._talk(room, "ah_hatch_3", {0: func(): room.act(p, "lean_on", -1), 1: func(): room.act(t, "bat", 1), 2: func(): room.act(p, "", -1),
		5: func(): room.act(t, "", 1), 6: radio})
	if on:
		await st._rest(room, 1.2)
	if valid(room):
		st._done()
		room.vis.show_state("hatch", true, true)
		_furnish_shop(room)
		p.visible = true
		p.z = 0.0
		p.scripted_anim = ""
		p.set_calm({})
		p.position = Vector2(498, 258)
		p.facing = -1
		st._furnish(room)
		st._tess_stays(room, st.COUNTER)
		close(room)
		Audio.duck_music(false)
		music()
		await _sheet()

## The service has ended up here, in the daylight: its sheet comes where he stands, and afterwards he is at home.
func _sheet() -> void:
	var l: Node = After.parts.get("line")
	if l != null and After.job == l and l.service:
		await l._sheet("home", l.bag.take(), l.run)

## Three boards with a ring, seen from in front of the counter.
func _lid(n: CanvasItem, up: int) -> void:
	if SpriteLib.has_thing("hatch_lid"):
		SpriteLib.draw_thing(n, "hatch_lid", up)
		return
	var h: float = [4.0, 12.0, 34.0][up]
	n.draw_rect(Rect2(-17, -h, 34, h), st.INK)
	n.draw_rect(Rect2(-15.6, 1.2 - h, 31.2, h - 2.4), Color("7a4c2c"))
	if up == 1:                                                # a light from below, and two eyes would fit into it
		n.draw_rect(Rect2(-15.6, -5, 31.2, 4), Color("ffd98a"))
	elif up == 2:
		for y in [-23.0, -12.0]:
			n.draw_line(Vector2(-15, y), Vector2(15, y), Color("4e2e1c"), 1.2)
		n.draw_circle(Vector2(0, -28), 2.4, st.INK)
		n.draw_circle(Vector2(0, -28), 1.4, Color("d8a84a"))

func _suitcase(n: CanvasItem) -> void:
	if SpriteLib.draw_thing(n, "record_case"):
		return
	n.draw_arc(Vector2(0, -17), 4.0, PI, TAU, 10, st.INK, 2.0)
	n.draw_rect(Rect2(-14, -17, 28, 17), st.INK)
	n.draw_rect(Rect2(-12.8, -15.8, 25.6, 14.6), Color("9a5b34"))
	n.draw_rect(Rect2(-12.8, -10, 25.6, 1.6), Color("6b3b22"))
	for x in [-8.0, 6.0]:
		n.draw_rect(Rect2(x, -11.4, 3, 4), Color("e0b04a"))

## The hatch stands open for good behind the counter, and the suitcase stands beside it, not on it.
func _furnish_shop(room) -> void:
	if not _bringing and GameState.check("gate:line & sx_hatch & act4_done") and not _painted(room, "hatch") and not room.has_meta("ah_hatch"):
		room.set_meta("ah_hatch", true)
		st._bit(room, LID + Vector2(0, -8), func(n): _lid(n, 2), {"stay": true})
		st._bit(room, LID + Vector2(30, -7), _suitcase, {"stay": true, "own_light": true})

## Down again: the first time he reads what stands on it, afterwards it is a door like any other.
func use_hatch(room, _prop) -> void:
	if _now("hatch") < 2:
		book()["hatch"] = 2
		var text := str(Content.looks["hatch"][0][1])
		await world.say_lines([["narrator", "neutral", text]])
	if valid(room) and After.job == null:
		Audio.sfx("door_iron", -8.0)
		await world.change_room("sx_kettle", "x:250", true)

# ---------------------------------------------------------------- Arthur
const BOARD_X := 420.0
func ah_arthur(room) -> void:
	if _now("arthur") > 0:
		return
	book()["arthur"] = 1
	open(room)
	Audio.stop_music(0.5)
	var p: Player = room.player
	var a: NPC = After.parts.arthur.at_board(room)
	a.position = After.parts.arthur.BOARD
	room.act(a, "watch", -1)
	_ticking(room)
	await st._go(room, p, p.position + Vector2(-40, 0), 60.0)
	if await st._rest(room, 0.5):
		await _slide(room, room.cam_x, BOARD_X, 5.0)
	if not valid(room):
		return
	p.position = Vector2(690, 262)
	p.facing = -1
	var on: bool = await _part(room, "ah_arthur", 0, 1)
	st._look(room, 500.0, 1.5, 206.0)
	if on:
		await st._go(room, p, Vector2(536, 262), 85.0)
	if valid(room):
		p.position = Vector2(536, 262)
		face(p, -1)
		room.act(a, "stand", 1)
	if on:
		await _part(room, "ah_arthur", 1, 99, {3: func(): room.act(a, "attention", 1), 5: func(): room.act(a, "cap_off", 1), 6: func(): room.act(a, "stand", 1), 7: func(): room.act(a, "look_down", 1),
			8: func(): room.act(a, "watch", 1)})
	_clock_on = false
	if not valid(room):
		return
	await dark(true, 0.3)                                     # 5:45, and the platform is cleared
	if valid(room):
		p.scripted_anim = ""
		p.position = Vector2(1120, 281)
		a.position = Vector2(1000, 236)
		a.scripted_anim = ""
		close(room)
		room.focus_camera(1060.0)
		room.release_camera()
	await dark(false, 0.3)

## He sits. It is the first time in forty-nine years that he has nothing to do at this minute.
func ah_arthur_after(room) -> void:
	if _now("arthur") >= 2:
		return
	book()["arthur"] = 2
	GameState.give_key("ticket_one")
	Story._note("ah_ticket")
	_keep()
	open(room)
	Audio.stop_music(1.0)
	var p: Player = room.player
	var a: NPC = After.parts.arthur.at_board(room)
	var seat := Vector2(436, 236)             # beside his telephone, in the light of the office
	st._look(room, 462.0, 1.6, 206.0)
	st._bit(room, seat + Vector2(2, -1), _trunk, {"own_light": true})
	st._go(room, p, Vector2(504, 254), 90.0)
	await st._go(room, a, seat, 60.0)
	if valid(room):
		st._scene += 1
		p.scripted_anim = ""
		p.position = Vector2(504, 254)
		face(p, -1)
		room.act(a, "sit", 1)
		await st._rest(room, 1.5)
	var on: bool = await st._talk(room, "ah_arthur_after_1", {1: func(): room.act(a, "sit", 1), 3: func(): room.act(a, "sit_talk", 1)})
	if valid(room):
		room.act(a, "", -1)
		st._look(room, 390.0, 1.5, 200.0)
	if on:                                                   # to the desk behind the glass, and Nico goes along
		st._go(room, p, Vector2(396, 244), 62.0)
		await st._go(room, a, Vector2(350, 230), 60.0)
	if not valid(room):
		return
	st._scene += 1
	a.position = Vector2(350, 230)
	p.position = Vector2(396, 244)
	face(p, -1)
	p.scripted_anim = ""
	if on:
		room.act(a, "write_book", -1)                         # the lowest drawer; the one above it he opens too, and shuts it again
		Audio.sfx("lock_click", -6.0)
		await st._rest(room, 0.7)
		if not valid(room):
			return
		Audio.sfx("paper_slide", -9.0)
		await st._rest(room, 0.8)
		if not valid(room):
			return
		face(a, 1)
		await st._rest(room, 0.5)
		if not valid(room):
			return
		Audio.sfx("paper_slide", -6.0, 0.0, 0.8)
		room.act(a, "write_book", -1)
		await st._rest(room, 0.6)
		on = await st._talk(room, "ah_arthur_after_2", {1: func(): room.act(a, "stand", 1), 3: func(): room.act(a, "answer", 1), 5: func(): room.act(a, "look_down", 1), 7: func(): room.act(a, "stand", 1)})
	if valid(room):
		room.act(a, "offer", 1)
		room.act(p, "offer", -1)
		if on:
			await st._rest(room, 0.9)
		await _ticket(room, 3.0 if on else 1.2)
	if valid(room):
		st._done()
		room.act(a, "", 1)
		room.act(p, "", -1)
		close(room)
		music()
		world.hud.refresh_objective()

func _trunk(n: CanvasItem) -> void:
	if SpriteLib.draw_thing(n, "arthur_trunk"):
		return
	n.draw_rect(Rect2(-17, -15, 34, 15), st.INK)
	n.draw_rect(Rect2(-15.6, -13.6, 31.2, 12.2), Color("5a7048"))
	for x in [-9.0, 6.0]:
		n.draw_rect(Rect2(x, -13.6, 3, 12.2), Color("b98a54"))

## Ticket No. 1, as large as it is to him.
func _ticket(room, secs: float) -> void:
	var tex: Texture2D = load("res://assets/papers/paper_ticket.webp") if ResourceLoader.exists("res://assets/papers/paper_ticket.webp") else null
	if tex == null:
		return
	var sheet := DateThings.Sheet.new()
	var c := TextureRect.new()
	c.texture = tex
	c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	c.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	room.add_child(sheet)
	sheet.put(c)
	var vs := get_viewport().get_visible_rect().size
	c.size = Vector2(300, 132)
	c.position = Vector2(vs.x * 0.5 - 150.0, vs.y * 0.40 - 66.0)
	c.modulate.a = 0.0
	c.create_tween().tween_property(c, "modulate:a", 1.0, 0.25)
	Audio.sfx("paper", -6.0)
	await st._rest(room, secs)
	_away(sheet)

## Lamplight Pier is open. He has a ticket to deliver, and somebody takes him up his own stairs.
func _sea_opened(room) -> void:
	if _now("arthur") >= 2 or Story.busy:
		return
	toast("sx_open_sea", UIKit.MUSTARD)
	await ah_arthur_after(room)
	if not valid(room) or _now("plaque") > 0:
		await _sheet()
		return
	var a: NPC = room.find_npc("arthur")
	open(room)
	if a != null:
		await bubble(room, a, st._words("ah_arthur_way"))
		if valid(room):
			st._go(room, a, Vector2(214, 226), 70.0)
			await st._go(room, room.player, Vector2(262, 240), 75.0)
	if not valid(room):
		return
	Audio.sfx("door_iron", -8.0)
	var steps: Node = await _bring("bw_steps", "x:470", 0.5)
	if steps != null:
		steps.set_meta("ah_dark", true)
		await ah_plaque(steps)
		await _sheet()

const BENCH := Vector2(506, 226)
## It is brighter than he left it. Whoever comes up here alone later finds the two of them all the same.
func ah_plaque(room) -> void:
	if _now("plaque") > 0:
		return
	book()["plaque"] = 1
	if After.job == null:
		save()
	room.vis.show_state("plaque", false)
	st._open(room, 500.0, 1.5, 206.0)
	var p: Player = room.player
	p.position = Vector2(566, 256)
	p.facing = -1
	var a := person(room, "arthur", BENCH, {"facing": -1})
	room.act(a, "sit", -1)
	var b := person(room, "birdie", Vector2(330, 248), {"facing": 1})
	st._bit(room, b.position, func(n): _flowers(n, n.at_hand() + Vector2(3, 5)), {"on": b, "own_light": true})
	if room.has_meta("ah_dark"):
		await dark(false, 0.6)
	await st._rest(room, 0.8)
	var on: bool = await _part(room, "ah_plaque_1", 0, 1, {0: func(): room.act(a, "sit_talk", -1)})
	if on:
		await st._go(room, b, Vector2(456, 246), 62.0)
	if valid(room):
		b.position = Vector2(456, 246)
		room.act(b, "stand", 1)
		room.act(a, "sit", -1)
	if on:
		await st._rest(room, 0.5)
		on = await _part(room, "ah_plaque_1", 1, 99, {2: func(): room.act(a, "sit_talk", -1), 3: func(): room.act(b, "", 1), 5: func(): room.act(a, "sit", -1), 6: func(): room.act(a, "sit_talk", -1)})
	if not valid(room):
		return
	st._drop_bits()                                            # the flowers fall, and she picks him up, all of him
	st._bit(room, Vector2(474, 252), func(n): n.draw_set_transform(Vector2(0, -2), 1.4, Vector2.ONE); _flowers(n, Vector2.ZERO), {"own_light": true})
	Audio.sfx("cloth", -5.0)
	b.position = Vector2(478, 240)
	room.act(b, "cradle", 1)
	a.position = b.position + Vector2(13, -0.6)                # behind her arms: he sits on them, his boots in the air
	a.facing = 1
	room.act(a, "sit", 1)
	for i in 20:
		if not valid(room):
			return
		a.z = 11.0 * smoothstep(0.0, 19.0, float(i))
		await get_tree().physics_frame
	var hold := _holds(room, a)
	if on:
		await st._rest(room, 0.8)
		on = await st._talk(room, "ah_plaque_2", {1: func(): _look_at_tuck(room)})
	if on:
		await st._rest(room, 0.9)
		if not valid(room):
			return
	hold[0] = false
	if valid(room):
		st._done()
		a.z = 0.0
		st._stands(b, Vector2(546, 236), -1)
		st._stands(a, BENCH, 1)
		room.act(a, "")
		p.scripted_anim = ""
		p.position = Vector2(600, 262)
		room.vis.show_state("plaque", true)
		close(room)
		a.scripted_anim = "sit"
		b.home = b.position
		a.home = a.position
		if After.job == null:
			music()
			world.hud.refresh_objective()

func _look_at_tuck(room) -> void:
	st._look(room, 610.0, 1.3, 206.0)
	var t: NPC = room.find_npc("tuck")
	if t != null:
		face(t, -1)

## Whoever is carried does not fall.
func _holds(room, a: Actor) -> Array:
	var on := [true]
	(func():
		while on[0] and valid(room) and is_instance_valid(a):
			a.z = 15.0
			a.vz = 0.0
			await get_tree().physics_frame).call()
	return on

func _flowers(n: CanvasItem, at: Vector2) -> void:
	if SpriteLib.draw_thing(n, "hand_flowers", 0, at):
		return
	for i in 4:
		var c := at + Vector2(-5 + i * 3.4, -9 - (i % 2) * 3.0)
		n.draw_line(at + Vector2(0, 2), c, Color("4c7a3c"), 1.2)
		n.draw_circle(c, 3.0, st.INK)
		n.draw_circle(c, 2.2, [Color("f2d35c"), Color("e8705c"), Color("f6efe2"), Color("c78ad8")][i])

## He has made way, or said yes: what the board at his desk still owes somebody. Everything else he says is in the tables.
func talk_arthur(room, _npc) -> bool:
	if room.room_id != "sx_sea" or After.job != null or not has("sx_sea_open") or _now("arthur") >= 2:
		return false
	Story.busy = false
	await _sea_opened(room)
	return true

func station_opened(room: Node, where: String) -> void:
	match where:
		"sx_canal":
			await _canal_opened(room)
		"sx_kettle":
			await _kettle_opened(room)
		"sx_sea":
			await _sea_opened(room)

# ---------------------------------------------------------------- Ticket No. 1
func first_price(room, _npc) -> bool:
	if room.room_id != "int_diner" or not GameState.check("act4_done & ah:arthur>=2 & !ah:price") or not st.quiet(room):
		return false
	await ah_price(room)
	return true

func ah_price(room) -> void:
	book()["price"] = 1
	save()
	st._open(room, 500.0, 1.4, 216.0)
	var p: Player = room.player
	var price := person(room, "price", Vector2(600, 258), {"facing": -1})
	var dot: NPC = room.find_npc("dot")
	await st._go(room, p, Vector2(556, 266), 95.0)
	if not valid(room):
		return
	face_each_other(p, price)
	var paper: Array = []
	var shows := func():
		room.act(p, "offer", 1)
		paper.append(st._bit(room, p.position, func(n): st._icon(n, "ticket1", n.at_hand() + Vector2(4, 5), 15.0), {"on": p}))
	var away := func():
		for b in paper:
			_away(b)
		room.act(p, "", 1)
	if await st._talk(room, "ah_price", {1: func(): room.act(price, "notebook", -1), 2: shows, 3: func(): room.act(price, "", -1), 5: func(): away.call(); room.act(price, "notebook", -1), 6: func(): face(dot, 1); face(p, -1)}):
		await st._rest(room, 0.6)
	st._done()
	if valid(room):
		p.scripted_anim = ""
		price.scripted_anim = ""
		close(room)
		world.hud.refresh_objective()

func first_tess(room, _npc) -> bool:
	if room.room_id != "int_records" or not GameState.check("act4_done & ah:price & !ah:asked") or GameState.check(st.AWAY) or not st.quiet(room):
		return false
	await ah_ask_tess(room)
	return true

## She goes on sorting records while she says it, and one of them goes into the wrong box. After "I know." she takes it out again.
func ah_ask_tess(room) -> void:
	book()["asked"] = 1
	flag("sx_hatch")                                          # whatever was closed in between: on that Saturday there is a way down
	save()
	st._open(room, 410.0)
	var p: Player = room.player
	var t: NPC = st._tess(room, st.COUNTER, 1)
	var where := [0]                                          # the record: 0 in her hand, 1 in the wrong box, 2 where it belongs
	st._bit(room, Vector2(350, 263), _box.bind(Color("c8503c"), func(): return where[0] == 2), {"own_light": true})
	st._bit(room, Vector2(414, 263), _box.bind(Color("3f7f92"), func(): return where[0] == 1), {"own_light": true})
	var disc: Node2D = st._bit(room, t.position, func(n):
		if where[0] == 0:
			st._icon(n, "the_record", n.at_hand() + Vector2(2, 7), 14.0), {"on": t})
	await st._go(room, p, Vector2(456, 276), 95.0)
	if not valid(room):
		return
	face(p, -1)
	var puts := func(to: int, look: int):
		room.act(t, "offer", look)
		where[0] = to
		Audio.sfx("paper_slide", -8.0)
		for b in st._bits:
			if is_instance_valid(b):
				b.queue_redraw()
	room.act(t, "stand", -1)
	var on: bool = await st._talk(room, "ah_ask_tess", {1: func(): puts.call(1, 1), 2: func(): room.act(t, "stand", 1), 3: func(): puts.call(0, 1), 4: func(): room.act(p, "", -1), 5: func(): puts.call(2, -1)})
	if on:
		await st._rest(room, 0.9)
	_away(disc)
	st._done()
	if valid(room):
		p.scripted_anim = ""
		st._tess_stays(room, st.COUNTER)
		close(room)
		world.hud.refresh_objective()

## A box of records on the counter; `one` more stands out of it when it has just been put in.
func _box(n: CanvasItem, col: Color, one: Callable) -> void:
	if one.call():
		st._icon(n, "the_record", Vector2(2, -43), 14.0)
	if SpriteLib.draw_thing(n, "record_box", 0 if col.r > col.b else 1, Vector2(0, -28)):
		return
	for i in 5:
		n.draw_rect(Rect2(-10 + i * 4.0, -43, 3.2, 12), st.INK)
		n.draw_rect(Rect2(-9.4 + i * 4.0, -42.2, 2.0, 11), [Color("e8bd78"), Color("7fae52"), Color("c78ad8"), Color("e8705c"), Color("8fb8d8")][i])
	n.draw_rect(Rect2(-13, -37, 26, 14), st.INK)
	n.draw_rect(Rect2(-11.8, -35.8, 23.6, 11.6), col)
