extends Act4Part
## Seagate Steps, the beach under the boards and the Midway, up to the big ticket. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
## The waves s1, u1, u2 and m2 start by themselves (encounters.json). What people say in them is started by a watcher for
## each, set up in enter(): it waits for its wave as long as the room is there.

const Tide := preload("res://scripts/act4/tide.gd")

## From the carving under the boards until Birdie is beaten Tess is at his side, in every room of the pier he goes to.
const BESIDE := "stage==a4_pier & a4_late_seen & !boss_birdie"
## Who speaks for a cousin while they are fighters and not neighbours.
const CAST := {"strand_barker": "strands_brawler", "strand_tumbler": "strands_flanker", "strand_juggler": "strands_thrower",
	"strand_ed": "strands_heavy"}
const GATE := Vector2(90, 240)
const POSTER := Vector2(783, 238)
const UMBRELLA := Vector2(808, 242)
const HEART := Vector2(664, 244)          # where she stands beside the carving; he stops on the other side of the pile

var tide: Node2D = null
var _chatter := 0             # grows when a scene begins: whatever is still being said over a fight ends there
var _talking := false         # bubbles of a piece are on: the next piece waits for them
var _voices := false          # the two behind the gate
var _calls := 0               # how often he has picked up something to throw
var _plays := 0               # Double Plays so far
var _fell := Vector2.INF      # where the last barker of m2 was

# ---------------------------------------------------------------- the three rooms
func enter(room: Node) -> void:
	_hush()
	_voices = false
	tide = null
	if not has("a4_ladder_seen"):     # the lesson is still to come: a new game, another save
		_calls = 0
		_plays = 0
	match str(room.room_id):
		"bw_steps": _enter_steps(room)
		"bw_under": _enter_under(room)
		"bw_midway": _enter_midway(room)
	if GameState.check(BESIDE) and (room.district == "boardwalk" or room.room_id == "int_taffy"):
		_beside(room)

func leave(_room: Node) -> void:
	_hush()
	Audio.duck_music(false)

func defeat(_room: Node, _retrying: bool) -> void:
	_hush()
	Audio.duck_music(false)

## Lost to Little Ed: he gets up beside the carving and not at the foot of the stair.
func retry_bw_under() -> String:
	return "x:720" if GameState.stage == "a4_pier" and has("a4_late_seen") else ""

## Tess with her bat, and what she has to say about his throws. In the glass hall the lanes are Birdie's business.
func _beside(room) -> void:
	bat(room).strikes = true
	if room.room_id != "bw_carousel":
		_watch_throws(room)

func _enter_steps(room) -> void:
	if GameState.stage != "a4_pier":
		return
	if not has("a4_view_seen"):
		Audio.stop_music(0.5)
		_surf(room)
		var t: NPC = room.find_npc("tess")
		if t:                          # waiting against the shelter, or with her back to him and a hand on the fence
			t.rest_pose = "lean" if has("tess_roof_done") else "offer"
			t.facing = 1 if has("tess_roof_done") else -1
	if not room.waves_done.has("s1"):
		_s1(room)
	elif not has("a4_lady_seen"):
		_the_lady(room)

## First sight of the sea: eight seconds of surf and gulls before there is any music. While she talks to him there is none.
func _surf(room) -> void:
	if await wait(room, 8.0) and not Story.busy:
		music("", 4.0)

func _enter_under(room) -> void:
	for m in room.enc.get("machines", []):
		if m.get("kind", "") == "push":
			tide = Tide.put(room, m)
			if GameState.stage == "a4_pier" and not has("a4_tide_told"):
				tide.shown.connect(func():
					flag("a4_tide_told")
					hint("a4_hint_tide"), CONNECT_ONE_SHOT)
	if GameState.stage != "a4_pier":
		return
	var t: NPC = room.find_npc("tess")
	if t and not has("a4_late_seen"):
		t.rest_pose = "lean_on" if has("tess_roof_done") else "offer"
		t.facing = 1
		_bat_at_the_pile(room)
	if not room.waves_done.has("u1"):
		_u1(room)
	if not room.waves_done.has("u2"):
		_u2(room)

func _enter_midway(room) -> void:
	if GameState.stage != "a4_pier":
		return
	if has("a4_ladder_done"):
		if not has("a4_sheets_seen"):
			_sheets(room)
	elif has("a4_ladder_seen") and room.waves_done.has("m1"):
		_ladder_late(room)
	if not room.waves_done.has("m2"):
		_m2(room)

# ---------------------------------------------------------------- Seagate Steps
func a4_view(room: Node) -> void:
	var raid := has("tess_raid_done")
	flag("a4_view_seen")
	_begin(room, 1160.0)
	Audio.stop_music(1.0)
	var t := _tess(room, Vector2(1150, 240), 1)
	room.act(t, "lean", 1)
	if not await _nico_to(room, Vector2(1184, 268), -1) or not await wait(room, 0.6):
		return
	if not await say(room, "a4_view_j" if raid else "a4_view_late"):
		return
	if not raid:      # she laughs once, against her will, and covers it with her hand
		room.act(t, "laugh", 1)
		if not await wait(room, 0.8):
			return
		room.act(t, "shy", 1)
		if not await wait(room, 1.0):
			return
	if not await _where_the_houses_end(room, t):
		return
	await _the_sea(room, t)

## The same for a save that missed the roof. It begins with what he does not know yet.
func a4_catchup(room: Node) -> void:
	var raid := has("tess_raid_done")
	flag("a4_view_seen")
	_begin(room, 1160.0, 1.1)
	Audio.stop_music(1.0)
	var t := _tess(room, Vector2(1150, 240), -1)
	room.act(t, "offer", -1)
	if not await _nico_to(room, Vector2(1192, 268), -1) or not await wait(room, 1.0):
		return
	if not await say(room, "a4_catchup_1"):
		return
	if not raid and not await say(room, "a4_catchup_vault"):
		return
	if not await _where_the_houses_end(room, t) or not await say(room, "a4_catchup_2"):
		return
	# she looks at him, he looks at his shoes; then she looks away, and there is the sea
	room.act(t, "stand", "nico")
	room.act(room.player, "shy", -1)
	if not await wait(room, 2.5):
		return
	room.act(room.player, "stand", -1)
	face(t, -1)
	if not await wait(room, 0.4):
		return
	await _the_sea(room, t)

## Both go on west, she first, and stop in the middle of a step.
func _where_the_houses_end(room, t) -> bool:
	room.act(t, "")
	room.act(room.player, "")
	walk(room, t, Vector2(1064, 250), 45.0, "stroll")
	if not await wait(room, 0.45):
		return false
	if not await walk(room, room.player, Vector2(1100, 266), 45.0, "stroll"):
		return false
	face(t, -1)
	face(room.player, -1)
	return await wait(room, 0.3)

## The camera leaves them for the open sky, the sun on the water and the dark wheel. Nobody moves until it is back.
func _the_sea(room, t) -> void:
	if not await _glide(room, 480.0, 3.5) or not await wait(room, 1.5) or not await _glide(room, 1082.0, 1.5):
		return
	if not await say(room, "a4_view_sea"):
		return
	close(room)
	music("", 4.0)
	_to_the_gate(room, t)
	await _banter(room, "a4_view_go")

func _to_the_gate(room, t) -> void:
	if not is_instance_valid(t):
		return
	t.rest_pose = ""
	if await _send(room, t, GATE, 96.0) and is_instance_valid(t):
		t.facing = -1
		t.talkable = true

## Wave s1: nobody starts before the first barker has come up to him, lifted his boater and spoken. Whoever hits them first
## has not waited for that.
func _s1(room) -> void:
	if not await until(room, func(): return room.active_waves.has("s1")):
		return
	var first: Enemy = null
	var ticks := 0
	while valid(room) and room.active_waves.has("s1") and ticks < 330:
		var men := _men(room, "s1")
		if first == null:
			for m in men:
				if first == null and m.enemy_id == "strands_brawler":
					first = m
		if first != null and (not is_instance_valid(first) or not men.has(first)) or men.any(func(m): return m.hp < m.max_hp):
			break
		for m in men:
			if m == first:
				var p: Vector2 = room.player.position
				var side := 1.0 if m.position.x >= p.x else -1.0
				m.seek_spot = room.clamp_ground(Vector2(p.x + 90.0 * side, p.y))
			elif not m.entering and room.on_screen(m, -30.0):
				m.hold = true
		if first != null and not first.entering and first.position.distance_to(first.seek_spot) < 14.0:
			first.hold = true
			face(first, 1 if room.player.position.x > first.position.x else -1)
			first.scripted_anim = "bow" if first.has_pose("bow") else "victory"
			if not await wait(room, 0.45):
				return
			if is_instance_valid(first):
				first.scripted_anim = ""
			break
		ticks += 1
		await get_tree().physics_frame
	if not valid(room):
		return
	_let_go(room, "s1")
	_banter(room, "a4_s1")
	while valid(room) and room.active_waves.has("s1"):
		if _men(room, "s1").any(func(m): return m.bow_t > 0):
			hint("a4_hint_bow")
			return
		await get_tree().physics_frame

func clear_s1(room: Node) -> void:
	_hush()
	_voices = true
	if not has("a4_lady_seen"):
		_the_lady(room)
	if not await wait(room, 0.6):
		return
	for row in Content.bubbles.get("a4_s1_end", []):
		if not await voice(room, Vector2(40, 200), str(row[1])):
			return
	_voices = false

## She is there when he turns round after the fight, and he has not seen her come. [the lady, the man with the umbrella]
func _the_lady(room) -> Array:
	var two := []
	for row in [["georgina", POSTER, "look_up"], ["tuck", UMBRELLA, "idle"]]:      # (his "stand" has two empty hands, "idle" the umbrella of his name)
		var n: NPC = room.find_npc(row[0])
		if n == null:
			n = person(room, row[0], row[1], {"facing": -1, "pose": row[2]})
			if room.on_screen(n, 40.0):
				n.modulate.a = 0.0
				n.create_tween().tween_property(n, "modulate:a", 1.0, 0.7)
		two.append(n)
	return two

func a4_lady(room: Node) -> void:
	if not await _fight_is_over(room, "s1"):
		return
	flag("a4_lady_seen")
	_begin(room, 800.0, 1.15)
	Audio.duck_music(true)
	var two := _the_lady(room)
	var lady: NPC = two[0]
	# she looks at the girl on the poster, and he comes to stand on that side, whichever way he came: so she has both of them
	# before her, and her car behind her. She turns to it once ("Then it is doing its job.")
	face(lady, -1)
	face(two[1], -1)
	if not await _nico_to(room, Vector2(716.0, 284.0), 1):
		return
	await until(room, func(): return not _voices, 7.0)      # the two behind the gate have the last word first
	if not await wait(room, 0.7):
		return
	if not await _say_some(room, "a4_lady", 0, 5):
		return
	# a corner of the poster has come loose; then she looks along the rail to the sign TO THE BEACH
	room.act(lady, "offer", -1)
	if not await wait(room, 0.9):
		return
	room.act(lady, "", -1)
	if not await wait(room, 0.5) or not await _say_some(room, "a4_lady", 5, 6):
		return
	_ride_home(room, lady, two[1])
	await until(room, func(): return not is_instance_valid(lady) or lady.position.x > 850.0 + 30.0, 8.0)
	if valid(room):
		close(room)
		Audio.duck_music(false)

func _ride_home(room, lady, man) -> void:
	for n in [lady, man]:
		n.rest_pose = ""
	_send(room, man, Vector2(1284, 243), 40.0)
	if await _send(room, lady, Vector2(1270, 246), 40.0):
		gone(room, "georgina")
		gone(room, "tuck")
		_sound("car_door", "door", -16.0)

# ---------------------------------------------------------------- Under the Boards
## Wave u1: the planks creak, two voices come down through the gaps, then the shadows, the dust and the men.
func _u1(room) -> void:
	if not await until(room, func(): return room.active_waves.has("u1")):
		return
	_later(room, "u1", 150)
	var xs := [980.0, 1100.0]
	for row in Content.bubbles.get("a4_u1", []):
		var x: float = xs.pop_front() if not xs.is_empty() else 1040.0
		_sound("creak", "drop", -10.0)
		room.spawn_fx("dust", Vector2(x, 236), 96.0)
		if not await voice(room, Vector2(x, 172), str(row[1])):
			return

## The carving. Two people, one word, and everything they do not say about it.
func a4_late(room: Node) -> void:
	if not await _fight_is_over(room, "u1"):
		return
	if not has("tess_roof_done"):
		await a4_late_truth(room)
		return
	flag("a4_late_seen")
	_begin(room, 704.0, 1.25)
	Audio.duck_music(true)
	var p: Player = room.player
	var t := _tess(room, HEART, 1)
	room.act(t, "lean_on", 1)
	_steps_overhead(room, 610.0)
	if not await _nico_to(room, Vector2(742, 246), -1):
		return
	room.act(p, "look_up", -1)                   # he reads
	if not await wait(room, 1.6):
		return
	room.act(p, "stand", -1)
	if not await wait(room, 0.5) or not await say(room, "a4_late_1"):
		return
	room.act(p, "point_up", -1)                  # so tall he was; and the heart is at his chest now
	if not await wait(room, 0.9):
		return
	room.act(p, "offer", -1)
	if not await wait(room, 1.1):
		return
	room.act(p, "stand", -1)
	if not await wait(room, 0.4) or not await say(room, "a4_late_2"):
		return
	room.act(t, "offer", 1)                      # she rubs the salt out of the L, and it is the L she talks to
	if not await wait(room, 1.8) or not await say(room, "a4_late_3"):
		return
	room.act(t, "stand", "nico")                 # and holds his eye a little longer than the joke needs
	if not await wait(room, 1.7):
		return
	_takes_the_bat(room)
	close(room)
	Audio.duck_music(false)
	save()
	await _banter(room, "a4_late_go")

## The same place for a save that missed the roof: the truth, two years late.
func a4_late_truth(room: Node) -> void:
	flag("a4_late_seen")
	flag("tess_truth_told")                      # the door to the roof of Rosie's opens on it
	if not GameState.check("gear:rosie_mixtape"):
		GameState.give_gear("rosie_mixtape")
	_begin(room, 704.0, 1.25)
	Audio.stop_music(1.5)
	var p: Player = room.player
	var t := _tess(room, HEART, 1)
	room.act(t, "offer", 1)                      # her hand is flat on the word
	if not await _nico_to(room, Vector2(742, 246), -1):
		return
	room.act(p, "stand", -1)
	if not await wait(room, 1.8) or not await say(room, "a4_late_truth_1"):
		return
	room.act(t, "laugh", "nico")                 # one breath of a laugh, and it goes wrong halfway
	if not await wait(room, 0.6):
		return
	room.act(t, "shy", -1)
	if not await wait(room, 0.6):
		return
	room.act(t, "stand", -1)
	room.act(p, "stand", -1)
	if not await wait(room, 1.5) or not await say(room, "a4_late_truth_2"):
		return
	# three seconds without a word: a wave comes in and goes out again, somebody walks across the boards
	if tide and is_instance_valid(tide):
		tide.come_in(false)
	_sound("surf", "", -4.0)
	_steps_overhead(room, 590.0)
	if not await wait(room, 3.2) or not await say(room, "a4_late_truth_3"):
		return
	room.act(t, "")
	if not await walk(room, t, Vector2(p.position.x - 22.0, 246), 45.0, "stroll"):
		return
	room.act(t, "offer", 1)
	if not await wait(room, 0.8):
		return
	Audio.sfx("pickup", -6.0)
	room.act(t, "hold_hand", 1)                  # the cassette is in his hand; hers stays there half a second too long
	room.act(p, "hold_hand", -1)
	if not await wait(room, 1.3):
		return
	room.act(t, "stand", 1)
	room.act(p, "offer", -1)
	if not await wait(room, 0.6):
		return
	close(room)
	music("", 4.0)
	save()
	if is_instance_valid(t):                     # she talks on the way, and takes the bat when she has said it
		t.mode = "follow"
		t.walk_speed = 95.0
		t.follow_target = p
	var said := [false]
	var tell := func():
		await _banter(room, "a4_late_tape")
		said[0] = true
	tell.call()
	await until(room, func(): return said[0] or room.active_waves.has("u2"), 14.0)
	if not valid(room):
		return
	toast("a4_got_tape", UIKit.MUSTARD)
	_takes_the_bat(room)
	await _banter(room, "a4_late_go")

## Her bat stands against the wide pile, on the far side of her, until she takes it.
func _bat_at_the_pile(room) -> void:
	var info := SpriteLib.weapon_info("bat")
	var s := Sprite2D.new()
	s.name = "BatAtThePile"
	s.texture = info.texture
	s.scale = Vector2(info.scale, info.scale)
	s.centered = false
	s.offset = Vector2(0, -info.texture.get_height() * 0.5)
	s.rotation_degrees = -78.0
	s.position = Vector2(672, 238)
	room.world_node.add_child(s)

func _takes_the_bat(room) -> void:
	var s: Node = room.world_node.get_node_or_null("BatAtThePile")
	if s:
		s.queue_free()
	_beside(room)
	Audio.sfx("pickup", -4.0)
	toast("a4_tess_ally", UIKit.MUSTARD)
	toast("a4_goal_ladder")

## Somebody walks across the boards overhead, and a little sand comes down through the gaps.
func _steps_overhead(room, x: float) -> void:
	for i in 7:
		Audio.sfx("footstep_a" if i % 2 == 0 else "footstep_b", -13.0)
		room.spawn_fx("dust", Vector2(x + i * 27.0, 230), 92.0)
		if not await wait(room, 0.44):
			return

## Wave u2: Little Ed holds the ladder and says he is sorry; the others come while he does.
func _u2(room) -> void:
	if not await until(room, func(): return room.active_waves.has("u2")):
		return
	var ed := await _ed(room, "u2")
	if ed == null:
		return
	ed.hold = true
	ed.facing = 1
	await until(room, func(): return not _men(room, "u2").any(func(m): return m.hold and not room.on_screen(m, -14.0)), 4.0)
	await _banter(room, "a4_u2", _let_go.bind(room, "u2"))

# ---------------------------------------------------------------- the Midway
## Up the ladder: a street under dust sheets, and then the family.
func a4_ladder(room: Node) -> void:
	flag("a4_ladder_seen")
	_begin(room, 960.0, 1.0)
	var heads := _cousins(room)
	var sheet := _dust_sheet(room, Vector2(874, 218))
	var p: Player = room.player
	var t := bat(room)
	t.strikes = true
	t.position = Vector2(1000, 226)
	t.modulate.a = 0.0
	if not await _nico_to(room, Vector2(1000, 240), -1) or not await wait(room, 0.3):
		return
	t.create_tween().tween_property(t, "modulate:a", 1.0, 0.25)
	if not await walk(room, t, Vector2(1040, 250), 60.0):
		return
	face(t, -1)
	if not await wait(room, 1.5):
		return
	var rows: Array = Content.bubbles.get("a4_ladder_1", [])
	for i in rows.size():
		if i == 1:
			_show_time(room, sheet, heads)
		if not await bubble(room, _who(room, str(rows[i][0])), str(rows[i][1])):
			return
	close(room)
	room.start_wave("m1")
	_step_down(room, "m1", heads)
	face(p, -1)
	await _banter(room, "a4_ladder_2")

## The five of them, still out of sight: two on the left of the ladder, three on the right.
func _cousins(room) -> Array:
	var out := []
	for row in [["strand_barker", "strands_brawler", 860, 24.0], ["strand_tumbler", "strands_flanker", 716, 0.0], ["strand_juggler", "strands_thrower", 1086, 0.0],
			["strand_barker_2", "strands_brawler", 1162, 0.0], ["strand_tumbler_2", "strands_flanker", 1236, 0.0]]:
		var n: NPC = room.spawn_npc(row[0], row[1], Vector2(row[2], 223), {"mode": "idle", "talk": false, "facing": 1 if row[2] < 1000 else -1})
		n.z = row[3]                  # the first one stands on a soap box under the sheet
		n.modulate.a = 0.0
		out.append(n)
	return out

## The sheet comes off, a barker stands there with his arms wide, and four more straw boaters come up behind the stalls.
func _show_time(room, sheet: Sheet, heads: Array) -> void:
	_sound("cloth", "whiff", -4.0)
	if is_instance_valid(sheet):
		sheet.show_picture(1)
		var tw := sheet.create_tween()
		tw.tween_interval(0.16)
		tw.tween_callback(sheet.show_picture.bind(2))
		tw.tween_property(sheet, "scale:y", 1.0, 0.18).from(1.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for i in heads.size():
		var n: NPC = heads[i]
		if not is_instance_valid(n):
			continue
		n.scripted_anim = "cheer" if n.has_pose("cheer") else "victory"
		n.create_tween().tween_property(n, "modulate:a", 1.0, 0.15)
		if i > 0:
			n.scripted_anim = ""
			n.z = 0.0
			var y := n.position.y
			n.position.y = y - 5.0
			n.create_tween().tween_property(n, "position:y", y, 0.2)
			Audio.sfx("whiff", -14.0)
		if not await wait(room, 0.16):
			return

## Neighbours become fighters, everybody where he stands. New Game+ brings more of them, and those walk in.
func _step_down(room, wid: String, heads: Array) -> void:
	for n in heads:
		if not is_instance_valid(n):
			continue
		for q in room.wave_queue:
			if q[2] == wid and str(q[1].id) == n.char_id:
				room.wave_queue.erase(q)
				var o: Dictionary = q[1].duplicate()
				o["wave"] = wid
				var e: Enemy = room.spawn_enemy(str(q[1].id), room.clamp_ground(n.position), o)
				e.facing = n.facing
				e.leash = true
				e.z = n.z
				e.landing = n.z > 0.0
				break
		room.remove_npc(n)

## Wave m1 is down. If the game was closed or he went down with the last of them, the scene comes when he is back.
func clear_m1(room: Node) -> void:
	if GameState.stage != "a4_pier" or has("a4_ladder_done") or room.player.dead:
		return
	flag("a4_ladder_done")
	flag("bw_gate_open")
	var p: Player = room.player
	var x := clampf(p.position.x, 60.0, room.width - 90.0)
	_begin(room, x + 23.0, 1.15)
	if not await _on_his_feet(room) or not await wait(room, 0.4):
		return
	var t := bat(room)
	t.strikes = true
	var spot := Vector2(x + 46.0, p.position.y)
	if not await walk(room, t, spot, 92.0):
		return
	face_each_other(p, t)
	if not await wait(room, 0.9) or not await say(room, "a4_ladder_after_1"):
		return
	if not await walk(room, t, Vector2(minf(x + 330.0, 1850.0), 246), 105.0):
		return
	face(p, 1)
	# a bat against iron, a pause, a bat against iron harder, a long squeal, a heavy bolt on wood
	for row in [["metal_clang", "", -7.0, 0.8], ["metal_clang", "", 0.0, 0.5], ["gate_squeal", "chain_rattle", -3.0, 0.9], ["bolt_drop", "slam", -3.0, 0.4]]:
		_sound(row[0], row[1], row[2])
		if row[0] == "bolt_drop":
			room.shake(2)
		if not await wait(room, row[3]):
			return
	room.vis.refresh_state()
	var light := _evening_light(room, x - 210.0, minf(x + 420.0, room.width))
	if not await wait(room, 0.4) or not await walk(room, t, spot, 92.0):
		return
	face(t, -1)
	room.act(t, "offer", -1)                     # rust on her hands
	toast("a4_gate_open", UIKit.MUSTARD)
	if not await wait(room, 0.9):
		return
	room.act(t, "stand", -1)
	if not await say(room, "a4_ladder_after_2"):
		return
	room.act(p, "shy", 1)                        # he says nothing and looks very pleased
	if not await wait(room, 1.1):
		return
	room.act(p, "")
	room.act(t, "")
	if not await walk(room, t, Vector2(maxf(x - 44.0, 40.0), p.position.y + 8.0), 92.0):
		return
	if is_instance_valid(light):
		light.create_tween().tween_property(light, "modulate:a", 0.0, 5.0)
	toast("a4_goal_carousel", UIKit.MUSTARD)
	close(room)
	save()
	await _sheets(room)

func _ladder_late(room) -> void:
	if await until(room, func(): return room.ticks > 40 and not SceneFlow.is_black(), 8.0):
		await clear_m1(room)

## On the way to the organ: who is Wes? A fight in between only interrupts it, and so do another room and a closed game:
## how far they have come is in the save.
func _sheets(room) -> void:
	var id := "a4_sheets" if has("tess_roof_done") else "a4_sheets_tape"
	var rows: Array = Content.bubbles.get(id, [])
	if not await wait(room, 1.0):
		return
	while int(GameState.stats.get("a4_sheets", 0)) < rows.size():
		if not await until(room, func(): return not (room.combat_active() or room.cutscene or _talking or Story.busy or room.active_waves.has("m2"))):
			return
		var at := int(GameState.stats.get("a4_sheets", 0))
		var row: Array = rows[at]
		if not await bubble(room, _who(room, str(row[0])), str(row[1]), 2.0):
			return
		GameState.stats["a4_sheets"] = at + 1
	flag("a4_sheets_seen")
	GameState.stats.erase("a4_sheets")

## Wave m2: Little Ed again, out of the glass porch.
func _m2(room) -> void:
	if not await until(room, func(): return room.active_waves.has("m2")):
		return
	var ed := await _ed(room, "m2")
	if ed:
		ed.scale = Vector2(1.1, 1.1)
		ed.facing = 1
		ed.modulate.a = 0.0
		ed.create_tween().tween_property(ed, "modulate:a", 1.0, 0.35)
		ed.seek_spot = Vector2(178, 250)
	_banter(room, "a4_m2", _let_go.bind(room, "m2"))
	while valid(room) and room.active_waves.has("m2"):
		for m in room.actors:
			if is_instance_valid(m) and m is Enemy and m.wave_id == "m2" and m.enemy_id == "strands_brawler":
				_fell = m.position
		await get_tree().physics_frame

## The last barker gets into the porch on his hands and knees, and a warm voice answers from inside.
func clear_m2(room: Node) -> void:
	_hush()
	_talking = true               # who is Wes? has to wait for these two
	var mine := _chatter
	if not await wait(room, 1.0):
		return
	var at: Vector2 = room.clamp_ground(_fell if _fell != Vector2.INF else Vector2(190, 250))
	for m in room.actors.duplicate():
		if is_instance_valid(m) and m is Enemy and m.dead and m.wave_id == "m2" and m.position.distance_to(at) < 30.0:
			room.remove_actor(m)
	var b := person(room, "strand_barker", at, {"facing": -1})
	_crawl_home(room, b, at)
	var rows: Array = Content.bubbles.get("a4_m2_end", [])
	if rows.size() > 1 and await bubble(room, b, str(rows[0][1])):
		await voice(room, Vector2(40, 190), str(rows[1][1]))
	if mine == _chatter:
		_talking = false

func _crawl_home(room, b, from: Vector2) -> void:
	if await _send(room, b, Vector2(60, 230), clampf((from.x - 60.0) / 4.5, 26.0, 95.0), "crawl" if b.has_pose("crawl") else "dizzy") and is_instance_valid(b):
		var tw: Tween = b.create_tween()
		tw.tween_property(b, "modulate:a", 0.0, 0.3)
		await tw.finished
		gone(room, "strand_barker")

# ---------------------------------------------------------------- the Double Play
## Her calls when he picks up something to throw, one after the other; what she says when it goes through her, and when it
## passes her by. The first time also says how it is done.
func _watch_throws(room) -> void:
	var had := false
	var air := {}                 # his throws: instance id -> the side of it she stands on (0 = said something already)
	while valid(room):
		var t: NPC = room.batter if is_instance_valid(room.batter) else null
		if t != null and not room.cutscene and not get_tree().paused:
			var now := t.batting()
			if now and not had:
				if _calls == 0 or _plays == 0 and _calls < 3:      # until one of them has worked
					hint("a4_hint_play")
				_quip(room, "a4_play_call", _calls % 3, true)
				_calls += 1
			had = now
			for p in room.projectiles:
				if not is_instance_valid(p) or p.lob or p.team != Actor.TEAM_PLAYER or int(air.get(p.get_instance_id(), 1)) == 0:
					continue
				var id: int = p.get_instance_id()
				var side := int(signf(t.position.x - p.position.x))
				if p.pierce:
					air[id] = 0
					_plays += 1
					_quip(room, "a4_play_hit", 0)
					if _plays == 1:
						_quip(room, "a4_play_hit", 1)
				elif side != 0 and air.has(id) and int(air[id]) != side:
					air[id] = 0
					_quip(room, "a4_play_wide", 0)
				elif side != 0:
					air[id] = side
		await get_tree().physics_frame

## One line of the moment. It waits a little for whoever is talking; too late for it, it is not said.
func _quip(room, id: String, i: int, batting: bool = false) -> void:
	var rows: Array = Content.bubbles.get(id, [])
	if i >= rows.size():
		return
	if i > 0 and not await wait(room, 1.1):
		return
	if not await until(room, func(): return not _talking, 2.5):
		return
	if batting and (not is_instance_valid(room.batter) or not room.batter.batting()):
		return
	var a := _who(room, str(rows[i][0]))
	if a and not room.cutscene:
		make_room(room, a)
		room.call_out(a, Story.format_text(str(rows[i][1])), reading(str(rows[i][1])))

# ---------------------------------------------------------------- tools of this part
## A scene begins: nothing of what was still being said goes on over it. Everybody stands still in a scene, and so would the
## men on the floor: they leave now.
func _begin(room, x: float, zoom: float = 0.0) -> void:
	_hush()
	open(room, x, zoom)
	for a in room.actors:
		if is_instance_valid(a) and a is Enemy and a.dead:
			var tw: Tween = a.create_tween()
			tw.tween_property(a, "modulate:a", 0.0, 0.5)
			tw.tween_callback(room.remove_actor.bind(a))

func _hush() -> void:
	_chatter += 1
	_talking = false

## BUBBLES[id] over a fight: one piece at a time, and who says a line is looked up when it is due, because he may be down by
## then. `after_first` is called when the first line has been said, or when nobody can say it any more.
func _banter(room, id: String, after_first: Callable = Callable()) -> bool:
	var mine := _chatter
	await until(room, func(): return not _talking or mine != _chatter, 10.0)
	if valid(room) and mine == _chatter:
		_talking = true
		for row in Content.bubbles.get(id, []):
			var a := _who(room, str(row[0]))
			if a:
				await bubble(room, a, str(row[1]))
			if after_first.is_valid():
				after_first.call()
				after_first = Callable()
			if not valid(room) or mine != _chatter:
				break
	elif after_first.is_valid():
		after_first.call()
	if mine == _chatter:
		_talking = false
	return valid(room) and mine == _chatter

func _who(room, id: String) -> Actor:
	if not valid(room):
		return null
	var a := figure(room, id)
	if a:
		return a
	var other: Actor = null
	for e in room.actors:
		if is_instance_valid(e) and e is Enemy and not e.dead and e.team == Actor.TEAM_ENEMY:
			if e.enemy_id == str(CAST.get(id, "")):
				return e
			if other == null and CAST.has(id) and str(e.enemy_id).begins_with("strands"):
				other = e
	return other

## Some boxes of a conversation, for a piece with a gesture in the middle.
func _say_some(room, id: String, from: int, to: int) -> bool:
	if valid(room):
		await world.say_lines(Content.lines(id).slice(from, to))
	return valid(room)

func _tess(room, at: Vector2, look: int) -> NPC:
	var t := person(room, "tess", at, {"facing": look})
	t.rest_pose = ""
	return t

## Whoever of a wave still stands.
func _men(room, wid: String) -> Array:
	return room.actors.filter(func(a): return is_instance_valid(a) and a is Enemy and a.wave_id == wid and not a.dead)

## Whoever was held back or sent somewhere for a few words is free to fight.
func _let_go(room, wid: String) -> void:
	if valid(room):
		for m in _men(room, wid):
			m.hold = false
			m.seek_spot = Vector2.INF

## A quiet scene can be called while the last man is still falling. It waits until the fight counts as over, and the ways
## are open again.
func _fight_is_over(room, wid: String) -> bool:
	return await until(room, func(): return room.waves_done.has(wid))

func _ed(room, wid: String) -> Enemy:
	var found := func():
		for m in _men(room, wid):
			if m.enemy_id == "strands_heavy":
				return m
		return null
	await until(room, func(): return found.call() != null, 3.0)
	return found.call() if valid(room) else null

## Holds back whoever of a wave has not come in yet.
func _later(room, wid: String, ticks: int) -> void:
	for q in room.wave_queue:
		if q[2] == wid:
			q[0] = int(q[0]) + ticks

func _on_his_feet(room) -> bool:
	await until(room, func(): return room.player.state in ["idle", "walk", "run", "guard"], 2.5)
	return valid(room)

## Nico goes to his place, quicker when it is far, and looks to one side.
func _nico_to(room, to: Vector2, look: int) -> bool:
	if not await _on_his_feet(room):
		return false
	var v := clampf(room.player.position.distance_to(to) / 2.2, 58.0, 170.0)
	if not await walk(room, room.player, to, v, "run" if v > 105.0 else "walk"):
		return false
	face(room.player, look)
	return true

## Somebody goes his own way while the game goes on. He waits like everybody else while a menu or a box is open.
func _send(room, a, to: Vector2, speed: float, anim: String = "walk") -> bool:
	if not is_instance_valid(a):
		return false
	a.scripted_anim = anim
	while valid(room) and is_instance_valid(a) and a.position.distance_to(to) > speed / 60.0:
		if not get_tree().paused and not world.is_sim_paused():
			var d: Vector2 = (to - a.position).normalized()
			if absf(d.x) > 0.1:
				a.facing = int(signf(d.x))
			a.position += d * speed / 60.0
		await get_tree().physics_frame
	if not valid(room) or not is_instance_valid(a):
		return false
	a.position = to
	a.scripted_anim = ""
	return true

## The camera travels by itself, softly at both ends.
func _glide(room, x: float, secs: float) -> bool:
	var from: float = room.cam_x
	var zoom: float = room.cam_zoom
	var n := maxi(1, int(secs * 60.0))
	for i in n:
		if not valid(room):
			return false
		room.focus_camera(lerpf(from, x, smoothstep(0.0, 1.0, float(i + 1) / n)), zoom)
		await get_tree().physics_frame
	return valid(room)

## `id` if there is such a sound by now, otherwise what comes nearest to it ("" = silence).
func _sound(id: String, instead: String = "", db: float = 0.0) -> void:
	if Audio.has_sfx(id):
		Audio.sfx(id, db)
	elif instead != "":
		Audio.sfx(instead, db)

## A white dust sheet over the board one puts one's head through, until the man under it lets it go: 0 it hangs, 1 it slips,
## 2 it lies on the soap box he stands on, and there it stays.
func _dust_sheet(room, foot: Vector2) -> Sheet:
	var s := Sheet.new()
	s.position = foot
	room.world_node.add_child(s)
	return s

class Sheet extends Node2D:
	var i := 0

	func show_picture(n: int) -> void:
		i = n
		z_index = 1 if n == 1 else 0          # it slips down before him; then he stands on it
		queue_redraw()

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "dust_sheet", i):
			return
		var c := Color(0.86, 0.84, 0.82)
		if i == 0:
			draw_colored_polygon(PackedVector2Array([Vector2(-28, -78), Vector2(28, -78), Vector2(28, -4), Vector2(12, -2), Vector2(-10, -5), Vector2(-28, -2)]), c)
		else:
			draw_colored_polygon(PackedVector2Array([Vector2(-29, -20), Vector2(0, -20), Vector2(4, 0), Vector2(-33, 0)]), c)

## The gate is open: a strip of low sun lies down on the boards.
func _evening_light(room, x0: float, x1: float) -> Beam:
	var l := Beam.new()
	l.x0 = x0
	l.x1 = x1
	l.modulate.a = 0.0
	l.z_index = -5
	room.add_child(l)
	l.create_tween().tween_property(l, "modulate:a", 1.0, 0.8)
	return l

## Wide where it comes in, narrow and faint at its far end; no edge anywhere.
class Beam extends Node2D:
	const WARM := Color(1.0, 0.70, 0.36)
	const NX := 18
	const NY := 10
	var x0 := 0.0
	var x1 := 0.0

	func _ready() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = m

	func _draw() -> void:
		var pts := PackedVector2Array()
		var cols := PackedColorArray()
		var tris := PackedInt32Array()
		for i in NX + 1:
			var u := float(i) / NX
			var along := smoothstep(0.0, 0.7, u) * (1.0 - smoothstep(0.80, 1.0, u))
			for j in NY + 1:
				var v := float(j) / NY
				pts.append(Vector2(lerpf(x0, x1, u), lerpf(lerpf(264.0, 226.0, u), lerpf(292.0, 334.0, u), v)))
				var across := pow(sin(PI * v), 1.6) * (1.0 - 0.16 * sin(v * 17.0) * u)
				cols.append(Color(WARM, 0.30 * along * across))
				if i < NX and j < NY:
					var k := i * (NY + 1) + j
					tris.append_array([k, k + 1, k + NY + 1, k + 1, k + NY + 2, k + NY + 1])
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), tris, pts, cols)
