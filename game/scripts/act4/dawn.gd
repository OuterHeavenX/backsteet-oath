extends Act4Part
## The end of Act IV, from the first light over the pier to the credits.
##
##   a4_dawn      bw_wheel at sunrise: the fifth stamp, the names, fifteen cents, and the lamps go to bed
##   a4_walk      oq_kettle, the evening after: the stick only starts and stops the two of them
##   a4_shadows   the last picture, on the stoop of No. 31; then everything is settled and saved, and the cards run
##   a4_welcome   two steps into the diner afterwards
##
## Each of them begins from its room alone, so whoever closes the game sees at most the scene again that was running.

const Things := preload("res://scripts/act4/date_things.gd")
const Painted := preload("res://scripts/act4/stall_things.gd")
const WHEEL := "bw_wheel"
const STREET := "oq_kettle"
const SONG := "walk_me_west"
const STOOP := "x:150"           # the spawn of a save made on the stoop: the walk is behind them
const LANE := 285.0              # the line on the pavement they walk along
const ARM := 22.0                # from one to the other when they walk hand in hand
const PACE := 45.0
const LAMPS := 12
const HOLD := 24                 # ticks GUARD is held until he has her hand

var _day: Node                   # Wheel Pier with the sun up: a4_dawn plays in this one only
var _began: Node                 # the room whose scene is running, so that none begins twice
var _skipper: Node               # the SKIP button: of the sunrise, of the way west and of the last picture
var _leave := false              # it has been pressed on the way or in the last picture: the scene folds up
var _skips := 0                  # how often something was skipped in a row at sunrise: up to the next box, the second time to the end

func enter(room: Node) -> void:
	if room.room_id == WHEEL and GameState.check("boss_georgina & !a4_evening"):
		_day = room
	elif room.room_id == "int_diner" and GameState.check("act4_done & !act4_welcomed"):
		a4_welcome(room)

func leave(_room: Node) -> void:
	Audio.hush_ambient(false, 0.0)
	if world and is_instance_valid(world):
		world.hud.visible = true

# ---------------------------------------------------------------- small things
## The first of these poses that somebody has drawn for them. The last one always goes: the sheet knows what to show instead.
func _as(a, poses: Array, look: int = 0) -> void:
	if a == null or not is_instance_valid(a):
		return
	if look != 0:
		a.facing = look
	for n in poses:
		if n == poses[-1] or a.has_pose(n):
			a.scripted_anim = n
			return

## The first of these sounds that has been recorded.
func _sound(ids: Array, db: float = 0.0, vary: float = 0.04) -> void:
	if _skips > 0:
		return
	for id in ids:
		if Audio.has_sfx(id):
			Audio.sfx(id, db, vary)
			return

func _words(id: String, row: int) -> String:
	return Story.format_text(str(Content.bubbles[id][row][1]))

## Several stretches one after the other; the scene need not wait for it.
func _route(room, who: Actor, points: Array, speed: float, anim: String = "walk") -> void:
	for to in points:
		if not is_instance_valid(who) or not await walk(room, who, to, speed, anim):
			return

## Until somebody who was sent off has arrived and his walk has ended: as long as it runs it takes back the place, the look and
## the pose the scene gives him next. True while the room is there.
func _there(room, who: Actor, at: Vector2, limit: float = 10.0) -> bool:
	await until(room, func(): return not is_instance_valid(who) or (int(who.get_meta("walks", 0)) == 0 and who.position.distance_to(at) < 2.0), limit)
	if valid(room) and is_instance_valid(who):
		who.position = at
	return valid(room)

## Until somebody has passed `x` on the way east. True while the room is there.
func _past(room, who: Actor, x: float, limit: float = 10.0) -> bool:
	await until(room, func(): return not is_instance_valid(who) or who.position.x > x, limit)
	return valid(room)

## People who only cross the picture wear whatever there is.
func _extra(room, id: String, sheet: String, instead: String, at: Vector2) -> NPC:
	return person(room, id, at, {"sprite": sheet if SpriteLib.has_sheet(sheet) else instead, "facing": -1})

func _lamps(on: bool) -> void:
	for i in LAMPS:
		flag("a4_lamp%d" % (i + 1), on)

## Two coins, and the plate as large as it is to the two of them: a dime lies there, the nickel comes to it.
func _fifteen_cents(room) -> bool:
	if _skips > 0 or not SpriteLib.has_thing("dots_change"):
		return valid(room)
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	var c := Change.new()
	sheet.put(c)
	c.position = Vector2(get_viewport().get_visible_rect().size.x * 0.5, maxf(world.playfield_top(), 0.0) + world.playfield_visible_h() * 0.49)
	c.modulate.a = 0.0
	c.create_tween().tween_property(c, "modulate:a", 1.0, 0.2)
	if await wait(room, 0.75) and is_instance_valid(c):
		c.drop()
		_sound(["coin", "pickup"], -12.0, 0.0)
		if await wait(room, 1.35) and is_instance_valid(c):
			c.create_tween().tween_property(c, "modulate:a", 0.0, 0.25)
			await wait(room, 0.25)
	if is_instance_valid(sheet):
		sheet.queue_free()
	return valid(room)

class Change extends Control:
	const NICKEL := Vector2(21, 5)
	var fall := -1.0                     # 1 = the second coin is still above the plate, 0 = it lies there

	func drop() -> void:
		fall = 1.0
		create_tween().tween_property(self, "fall", 0.0, 0.42).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)

	func _process(_dt: float) -> void:
		queue_redraw()

	func _draw() -> void:
		draw_texture_rect(Things.glow(), Rect2(-230, -170, 460, 340), false, Color(0.05, 0.02, 0.08, 0.85))
		SpriteLib.draw_thing(self, "dots_change", 0)
		if fall < 0.0:
			return
		draw_set_transform(NICKEL + Vector2(3, 5) * (0.5 + fall), 0.0, Vector2(1.0, 0.86))
		draw_circle(Vector2.ZERO, 21.0, Color(0.16, 0.06, 0.20, 0.30 * (1.0 - fall * 0.7)))
		draw_set_transform(Vector2.ZERO)
		SpriteLib.draw_thing(self, "dots_change", 1, Vector2(0, -54.0 * fall))

# ---------------------------------------------------------------- sunrise on Wheel Pier
## Called right after the last fight, and an event for whoever comes back later. The sunrise is another picture of the room,
## and a room chooses its picture when it is loaded: so after the fight the pier comes back out of a second of white, and
## the event of the new room plays the scene.
func a4_dawn(room: Node) -> void:
	if not valid(room) or _began == room:
		return
	_began = room
	if room != _day:
		await _sun_up(room)
	else:
		_skips = 0
		_skipper = Things.Skipper.new()
		_skipper.quiet = true
		_skipper.room = room
		_skipper.pressed.connect(func(): _skips += 1)
		room.add_child(_skipper)
		var done := await _dawn(room)
		if is_instance_valid(_skipper):
			_skipper.queue_free()
		_skipper = null
		_skips = 0
		if not done:
			return
		Audio.stop_music(0.2)      # the song begins again on the street
		flag("a4_evening")
		await go(STREET, "x:1000", 0.05)

func _sun_up(room: Node) -> void:
	if not has("boss_georgina"):
		GameState.defeat_boss("georgina")
	open(room)
	Audio.stop_music(0.3)
	_lamps(true)
	await SceneFlow.fade_out(1.0, Color.WHITE)
	await Packs.need(WHEEL)
	if valid(room):
		room.set_cutscene(false)
		world._load_room(WHEEL, "x:1300")

## What Price reads out depends on how far the Cold Cases have come.
func _names() -> String:
	if GameState.check("quest:case3=done"):
		return "a4_dawn_names_lena"
	return "a4_dawn_names_ray" if GameState.check("quest:case2=done") else "a4_dawn_names"

func _dawn(room: Node) -> bool:
	var names := _names()
	var envelope := has("fell_paid")
	open(room, 1310.0, 1.15)
	if Breakfast.put(room):
		room.focus_camera(1590.0, 1.15)      # the first light falls on the table; from there the picture goes to him, along with Tess
	if not GameState.has_key("georgie_ticket"):
		GameState.give_key("georgie_ticket")
	flag("a4_dark", false)
	_lamps(true)
	room.vis.refresh_state(0.0)
	world.hud.set_bulbs(0, 0)
	Audio.stop_music(0.3)
	GameState.spawn = "x:1300"
	save()

	# 1. He looks at the crane. Steps on iron, and she does not stop in front of him.
	var p: Player = room.player
	p.position = Vector2(1300, 285)
	p.facing = -1
	var t := person(room, "tess", Vector2(1480, 226), {"facing": -1})
	var g := person(room, "georgina", Vector2(1156, 240), {"facing": 1})
	g.z = 16.0                   # on the arm of the crane, where it lies across the planks
	_as(g, ["slump", "cower"])
	var clerk := person(room, "clerk", Vector2(1730, 262), {"facing": -1})
	var eli := person(room, "eli", Vector2(1756, 262), {"facing": -1})
	_in_hand(eli, "ledger", 0, Vector2(1, -21))
	room._update_camera(true)
	_sound(["gulls"], -12.0)
	if SceneFlow.is_black():
		await dark(false, 1.2)
		if _skips == 0 and Breakfast.of(room) and not await wait(room, 1.1):
			return false
	room.focus_camera(1310.0, 1.15)
	for i in 3:
		_sound(["metal_clang"], -24.0, 0.12)
		if not await wait(room, 0.32):
			return false
	if not await walk(room, t, Vector2(1400, 266), 76.0):
		return false
	if not await walk(room, t, Vector2(1322, 285), 165.0, "run"):
		return false
	p.facing = 1
	room.pair_start("nico", "tess", "hug", Vector2(1311, 285))
	_route(room, clerk, [Vector2(1420, 262)], 74.0)
	_route(room, eli, [Vector2(1446, 262)], 74.0)
	if not await wait(room, 3.0):
		return false
	room.pair_end()
	if not await wait(room, 0.6) or not await walk(room, t, Vector2(1322, 285), 40.0):
		return false
	_as(t, ["hold_hand_back", ""], 1)          # both look at the clerk; her hand stays in his
	_as(p, ["hold_hand", ""], 1)

	# 2. The clerk, who has a stamp and an ink pad, and the fifth stamp of the plan
	if not await _there(room, clerk, Vector2(1420, 262)) or not await _there(room, eli, Vector2(1446, 262)):
		return false
	_as(eli, ["talk"], -1)
	_in_hand(eli, "ledger", 1, Vector2(10, -28))
	if not await bubble(room, eli, _words("a4_dawn_clerk", 0)):
		return false
	var noted := _words("a4_dawn_clerk", 1)
	if _skips == 0:
		room.call_out(clerk, noted, reading(noted))
	if not await wait(room, reading(noted) - 0.7):
		return false
	_as(clerk, ["stamp", "talk"])
	_in_hand(eli, "ledger", 2, Vector2(10, -28))
	if _skips == 0:
		world.hud.show_stamps(StampCard.WORDS, short("hud a4_stamp_five"), 2.6)
	var price := person(room, "price", Vector2(1690, 300), {"facing": -1})
	var first := _extra(room, "officer_a", "officer", "townb", Vector2(1718, 312))
	var last := _extra(room, "officer_b", "officer", "townd", Vector2(1740, 300))
	if not await wait(room, 2.7):
		return false
	pose(clerk, "")
	pose(eli, "")
	_in_hand(eli, "ledger", 0, Vector2(1, -21))

	# 3. Nobody helps her and nobody stops her
	if not await _step_down(room, g, Vector2(1200, 262)):
		return false
	_route(room, eli, [Vector2(1598, 246)], 66.0)             # those two have done their part, and the urn is still hot
	_route(room, clerk, [Vector2(1740, 250)], 66.0)
	_route(room, price, [Vector2(1432, 298)], 82.0)
	_route(room, first, [Vector2(1456, 312)], 82.0)
	_route(room, last, [Vector2(1478, 302)], 82.0)
	_as(g, ["look_down", ""])
	if not await wait(room, 1.4):
		return false
	pose(g, "")
	room.spawn_fx("coin_sparkle", g.position + Vector2(4, 1), 38.0)
	_sound(["ui_move"], -20.0)
	if not await wait(room, 0.8):
		return false

	# 4. The names
	pose(t, "")
	t.facing = -1
	pose(p, "")
	if not await _there(room, price, Vector2(1432, 298)) or not await bubbles(room, "a4_dawn_price"):
		return false
	p.facing = -1
	if envelope and not await bubbles(room, "a4_dawn_envelope"):
		return false
	room.focus_camera(1240.0, 1.25)
	_there(room, first, Vector2(1456, 312))
	_there(room, last, Vector2(1478, 302))
	if not await walk(room, t, Vector2(1312, 268), 62.0) or not await walk(room, t, Vector2(1262, 276), 62.0):
		return false
	if not await say(room, "a4_dawn_1"):
		return false
	_as(price, ["notebook", "talk"])
	if not await say(room, names) or not await wait(room, 1.5):
		return false
	pose(price, "")
	_as(g, ["brooch", ""])
	if not await wait(room, 0.7) or not await say(room, "a4_dawn_2"):
		return false

	# 5. Slippers on planks, and nothing else to hear
	Audio.hush_ambient(true, 1.6)
	if not await wait(room, 1.4):
		return false
	var dot := person(room, "dot", Vector2(1880, 268), {"facing": -1})
	_in_hand(dot, "dots_plate", 0, Vector2(11, -21), true)
	_in_hand(dot, "old_ticket")
	room.focus_camera(1330.0, 1.1)
	_slippers(room, dot)
	_route(room, dot, [Vector2(1240, 268)], 92.0)
	if not await until(room, func(): return dot.position.x < 1560.0, 8.0) and not valid(room):
		return false
	face(eli, -1)
	face(clerk, -1)
	_route(room, first, [Vector2(1456, 326)], 40.0)
	_route(room, last, [Vector2(1480, 331)], 40.0)
	_route(room, price, [Vector2(1434, 308)], 40.0)
	if not await until(room, func(): return dot.position.x < 1360.0, 8.0) and not valid(room):
		return false
	room.focus_camera(1240.0, 1.25)
	if not await _there(room, dot, Vector2(1240, 268)) or not await wait(room, 0.6):
		return false
	pose(g, "")
	g.facing = 1
	if not await say(room, "a4_dawn_3"):
		return false

	# 6. A dime and a nickel
	if not await wait(room, 1.4):
		return false
	for side in [-1, 1, -1]:
		_as(p, ["pockets", "shy"], side)
		_sound(["ui_move"], -22.0, 0.1)
		if not await wait(room, 0.5):
			return false
		pose(p, "")
		if not await wait(room, 0.14):
			return false
	# round to her other side: nobody stands in front of the plate between the two of them
	if not await walk(room, p, Vector2(1178, 284), 74.0):
		return false
	_as(p, ["offer"], 1)
	if not await wait(room, 0.4):
		return false
	face(g, -1)
	if not await wait(room, 0.6):
		return false
	_as(g, ["offer", "talk"])
	_sound(["pickup"], -16.0)
	room.spawn_fx("coin_sparkle", Vector2(1190, 285), 26.0)
	if not await wait(room, 0.5):
		return false
	pose(p, "")
	_as(g, ["look_down", ""])
	_route(room, price, [Vector2(1330, 250)], 60.0)
	if not await wait(room, 2.0):
		return false
	face(g, 1)
	_as(dot, ["offer"], -1)
	_in_hand(dot, "dots_plate", -1)            # the pose has it
	_in_hand(dot, "old_ticket", -1)            # and nothing in front of it
	_as(g, ["offer", "talk"])
	_in_hand(dot, "two_coins", 0, Vector2(12, -19.5))
	_sound(["coin", "pickup"], -14.0, 0.0)
	room.spawn_fx("coin_sparkle", Vector2(1230, 269), 27.0)
	if not await wait(room, 0.7) or not await _fifteen_cents(room):
		return false
	_in_hand(dot, "two_coins", 1, Vector2(12, -19.5))
	if not await wait(room, 0.6):
		return false
	pose(g, "")
	_as(dot, ["write", "talk"], -1)
	_in_hand(dot, "two_coins", -1)
	_in_hand(dot, "old_ticket", 1, Vector2(11, -25))
	_route(room, price, [Vector2(1172, 256)], 74.0)
	if not await walk(room, p, Vector2(1217, 284), 62.0) or not await wait(room, 0.4):       # it was his money
		return false
	_as(dot, ["offer", "talk"])
	_as(p, ["offer"], 1)
	_in_hand(dot, "old_ticket", -1)
	_in_hand(p, "old_ticket", 1, Vector2(13, -28))
	_sound(["pickup"], -12.0)
	if not await wait(room, 0.8):
		return false
	pose(dot, "")
	pose(p, "")
	_in_hand(p, "old_ticket", -1)
	_in_hand(dot, "dots_plate", 0, Vector2(11, -21), true)
	_route(room, p, [Vector2(1290, 286)], 74.0)          # out of the way: this is not about him any more
	if not await _there(room, price, Vector2(1172, 256)) or not await _there(room, p, Vector2(1290, 286)):
		return false
	face(p, -1)
	face(price, 1)
	face(g, -1)
	if not await bubbles(room, "a4_dawn_rights") or not await _led_away(room, g, price, first, last, dot):
		return false

	# 7. The strings go out one by one, from the city to the sea
	room.focus_camera(1310.0, 1.15)
	_route(room, dot, [Vector2(1720, 258)], 66.0)
	_route(room, p, [Vector2(1300, 285)], 60.0)
	if not await walk(room, t, Vector2(1322, 285), 60.0) or not await _there(room, p, Vector2(1300, 285)):
		return false
	face(p, -1)
	face(t, -1)
	if not await wait(room, 1.2):
		return false
	return await _lights_out(room, p, t)

## From the arm of the crane on to the planks.
func _step_down(room, who: Actor, to: Vector2) -> bool:
	var from := who.position
	var high := who.z
	who.scripted_anim = "walk"
	for i in 44:
		if _skips > 0:
			break
		var k := (i + 1) / 44.0
		who.position = from.lerp(to, k)
		who.z = high * (1.0 - k * k)
		await get_tree().physics_frame
		if not valid(room):
			return false
	who.position = to
	who.z = 0.0
	who.scripted_anim = ""
	_sound(["footstep_a"], -10.0)
	return true

## Her steps are the only sound: far away at first.
func _slippers(room, who: Actor) -> void:
	var left := true
	while valid(room) and who.position.x > 1244.0:
		_sound(["slippers", "footstep_a" if left else "footstep_b"], -9.0 - (who.position.x - 1240.0) * 0.024, 0.08)
		left = not left
		if not await wait(room, 0.38):
			return

## Price and Georgina walk off between the two officers, not fast. At the doors she looks back, and somebody waves.
func _led_away(room, g: NPC, price: NPC, first: NPC, last: NPC, dot: NPC) -> bool:
	Audio.hush_ambient(false, 6.0)
	room.focus_camera(1400.0, 1.1)
	_route(room, g, [Vector2(1240, 248), Vector2(1540, 270), Vector2(1856, 258)], 78.0)       # past the table, in front of it
	_route(room, price, [Vector2(1204, 250), Vector2(1512, 272), Vector2(1828, 262)], 78.0)
	if not await _past(room, g, 1310.0):
		return false
	face(dot, 1)
	_route(room, dot, [Vector2(1286, 268)], 40.0)
	_route(room, first, [Vector2(1470, 270), Vector2(1896, 262)], 78.0)
	if not await _past(room, price, 1470.0):
		return false
	room.focus_camera(1570.0, 1.0)
	_route(room, last, [Vector2(1500, 272), Vector2(1800, 268)], 78.0)
	if not await _past(room, first, 1886.0):
		return false
	gone(room, "officer_a")
	if not await _there(room, g, Vector2(1856, 258)):
		return false
	face(g, -1)
	if not await wait(room, 1.0):
		return false
	face(dot, 1)
	_as(dot, ["wave"])
	if not await wait(room, 2.0):
		return false
	pose(dot, "")
	if not await wait(room, 0.7) or not await walk(room, g, Vector2(1896, 250), 60.0):
		return false
	gone(room, "georgina")
	_route(room, last, [Vector2(1896, 264)], 78.0)
	if not await walk(room, price, Vector2(1896, 258), 78.0):
		return false
	gone(room, "price")
	if not await _past(room, last, 1886.0, 2.0):
		return false
	gone(room, "officer_b")
	return true

func _lights_out(room, p: Player, t: NPC) -> bool:
	for i in range(1, LAMPS + 1):
		if i == LAMPS:
			# he looks at his fists, and lowers them; then the last lamp
			if not await wait(room, 0.7):
				return false
			pose(p, "")
			if not await wait(room, 0.8):
				return false
		flag("a4_lamp%d" % i, false)
		room.vis.refresh_state(0.3)
		_sound(["lamp_off", "breaker", "ui_move"], -14.0, 0.02)
		match i:
			2:
				_as(p, ["guard"])
			3:
				_as(t, ["hold_sleeve", "hold_hand"], -1)
			4:
				if _skips == 0:
					room.call_out(t, _words("a4_dawn_bed", 0), 3.6)
		if not await wait(room, 0.4):
			return false
	pose(t, "")
	if not await wait(room, 0.8):
		return false
	if _skips == 0:
		music(SONG, 0.6)
	if not await wait(room, 3.0):
		return false
	await dark(true, 2.0 if _skips == 0 else 0.6)
	return valid(room)

# ---------------------------------------------------------------- the evening on Kettle Street
## Who is out: where they stand when the two set out, which way they look, and what they are doing. Duke has a ladder beside him,
## Mara her truck (x 584 to 745, on the road): whoever comes past it does so on the pavement.
const NEIGHBOURS := {
	"pip": [Vector2(1066, 238), -1, ""], "duke": [Vector2(870, 232), -1, ""], "alvarez": [Vector2(330, 262), 1, ""],
	"biscuit": [Vector2(306, 268), 1, ""], "mara": [Vector2(568, 264), 1, ""], "dot": [Vector2(460, 231), 1, ""],
	"birdie": [Vector2(24, 256), 1, "carry"]}
const AT_HOME := ["towna", "townd", "oq_busrider", "oq_stoop"]
const SONG_AT := {960.0: "a4_walk_1", 760.0: "a4_walk_2", 560.0: "a4_walk_3", 360.0: "a4_walk_4"}
## How far they have come when somebody sets out or lifts a hand: a few steps before they pass each other.
const MEET_AT := {904.0: "duke", 800.0: "alvarez", 694.0: "mara", 540.0: "birdie", 494.0: "dot"}

func a4_walk(room: Node) -> void:
	if not valid(room) or _began == room:
		return
	_began = room
	var first := not has("a4_walk_seen")
	var on_the_stoop: bool = not first and GameState.spawn == STOOP
	flag("a4_walk_seen")
	flag("a4_evening")
	room.fired_events["a4_shadows"] = true       # it begins where the walk ends, not at a mark on the ground
	open(room)
	if on_the_stoop:
		_street(room, true)
		await a4_shadows(room)
		return
	GameState.spawn = "x:1000"
	save()
	_street(room, false)
	lock(room, "lock oq_kettle a4_walk")
	var p: Player = room.player
	p.position = Vector2(1000, LANE)
	p.facing = 1
	var t := person(room, "tess", Vector2(1030, 226), {"facing": 1})
	_low_sun(room)
	room.focus_camera(940.0)
	room._update_camera(true)
	if SceneFlow.is_black():
		await dark(false, 1.2)
	if first:
		card(short("hud a4_first"))
	if not await wait(room, 0.5):
		return
	_as(t, ["lock_up", "pickup"])
	_sound(["door"], -8.0)
	if not await wait(room, 0.7):
		return
	pose(t, "")
	if not await wait(room, 0.3) or not await walk(room, t, Vector2(1000 + ARM, LANE), 60.0):
		return
	_as(t, ["hold_hand"], -1)
	_as(p, ["hold_hand"], 1)
	if not await wait(room, 1.1):
		return
	if await _stroll(room, p, t):
		await a4_shadows(room)

## Puts the neighbours in the street, and nothing else: nobody bends down for a bottle tonight. `after`: the two have passed
## them already.
func _street(room, after: bool) -> void:
	for q in room.pickups.duplicate():
		room.remove_pickup(q)
	for id in AT_HOME:
		gone(room, id)
	for id in NEIGHBOURS:
		var row: Array = NEIGHBOURS[id]
		var n := person(room, id, row[0], {"facing": row[1]})
		n.home = n.position
		n.scripted_anim = row[2]
	if after:
		_passed(room)
	Stand.put(room, "dukes_ladder", Vector2(889, 223))
	Stand.put(room, "tow_truck", Vector2(664, 262), PackedVector2Array([Vector2(-74, 1), Vector2(74, 1), Vector2(150, -7), Vector2(186, -14), Vector2(178, -21), Vector2(120, -20), Vector2(70, -17), Vector2(-74, -14)]))
	SeaBoard.put(room, after)
	if after and SpriteLib.has_thing("sea_board"):
		gone(room, "pip")                # he has run down to the sea

## Whoever crosses their way is where he goes afterwards.
func _passed(room) -> void:
	for row in [["alvarez", 780.0], ["biscuit", 806.0], ["birdie", 720.0]]:
		var n: NPC = room.find_npc(row[0])
		n.position = Vector2(row[1], 242)

## The sun stands at the end of the street: the usual short shadows make way for long ones.
func _low_sun(room) -> void:
	room.vis.cast_shadow = {}
	for a in room.actors:
		if is_instance_valid(a) and a is Actor:
			LongShadow.cast(room, a, 14.0 if a == room.player else (34.0 if a == room.find_npc("tess") else 22.0))

## The stick to the west walks them, letting go of it stops them, and that is all right. Nothing else does anything, but the
## menus open as always. Whoever knows the way holds GUARD (or taps SKIP): then they are there. True when they have come to the old bus stop.
func _stroll(room, p: Player, t: NPC) -> bool:
	room.set_cutscene(false)
	p.set_calm({"speed": 0.0, "pose": "stroll_hold_back", "act": false, "keys": ["interact"]})
	p.facing = -1
	_as(t, ["stroll_hold"], -1)
	_skipper = Things.Skipper.new()
	_skipper.quiet = true
	_skipper.room = room
	_skipper.pressed.connect(func(): _leave = true)
	room.add_child(_skipper)
	var song := SONG_AT.keys()
	var people := MEET_AT.keys()
	var wave := [0]              # ticks until he waves back; below zero while he does
	var turn := 0                # she turns him round
	var east := false
	var up := 0
	var told := 0
	while valid(room) and p.position.x > 150.0 and not _leave:
		await get_tree().physics_frame
		if get_tree().paused or not valid(room):
			continue
		var stick := p.move_input
		var going := false
		var how := "stroll_hold_back"
		if wave[0] > 1:
			wave[0] -= 1
			if wave[0] == 1:
				wave[0] = -48
		if wave[0] < 0:
			wave[0] += 1
			how = "wave"
		elif turn > 0:
			turn -= 1
			how = "hold_hand"
			p.facing = 1 if turn > 14 else -1
		elif stick.x > 0.3:
			if not east:
				turn = 44
				room.call_out(t, short("lock oq_kettle a4_walk east"), 1.3)
			east = true
		else:
			east = false
			going = stick.x < -0.25
		p.calm["pose"] = how
		p.led = Vector2(-PACE, 0.0) if going else Vector2.ZERO
		t.led = p.led
		p.position.y = LANE
		t.position = p.position + Vector2(ARM, 0.0)
		t.scripted_anim = "stroll_hold" if turn == 0 else "hold_hand"
		room.focus_camera(p.position.x - 60.0)
		while not song.is_empty() and p.position.x <= float(song[0]):
			captions(room, SONG_AT[song.pop_front()])
		while not people.is_empty() and p.position.x <= float(people[0]):
			_meet(room, MEET_AT[people.pop_front()], wave)
		up = up + 1 if stick.y < -0.6 and absf(stick.x) < 0.4 else 0
		told = maxi(told - 1, 0)
		if (p.consume("interact") or up > 8) and told == 0 and _way_out(room, p.position.x):
			told = 100
			toast("lock oq_kettle a4_walk")
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	_skipper = null
	var early := await _let_go()          # it ends the walk, not the scene
	if is_instance_valid(p):
		p.led = Vector2.ZERO
		p.set_calm({})
	if is_instance_valid(t):
		t.led = Vector2.ZERO
	if early and valid(room):             # the rest of the way, in the dark
		open(room)
		await dark(true, 0.4)
		if valid(room):
			world.hud.caption("", "", 0.0)
			for b in room.bubbles:
				if is_instance_valid(b):
					b.queue_free()
			p.position = Vector2(150, LANE)
			t.position = Vector2(150 + ARM, LANE)
			for id in NEIGHBOURS:             # nobody goes on waving, or walking on the spot
				var n: NPC = room.find_npc(id)
				if n:
					n.scripted_anim = NEIGHBOURS[id][2]
			_passed(room)
			room.focus_camera(90.0)
			room._update_camera(true)
			await dark(false, 0.6)
	return valid(room)

## A door or the bus within reach?
func _way_out(room, x: float) -> bool:
	for d in Content.room(room.room_id).get("doors", []):
		if absf(float(d.x) - x) < 40.0:
			return true
	return x < 200.0

## A neighbour says a word and lifts a hand, and Nico waves back a beat too late.
func _meet(room, id: String, wave: Array) -> void:
	var n: NPC = room.find_npc(id)
	if n == null:
		return
	match id:
		"alvarez":               # coming back from the sea; one of them is wet
			_route(room, room.find_npc("biscuit"), [Vector2(546, 268)], 44.0)
			if not await walk(room, n, Vector2(520, 262), 42.0) or not await _near(room, 600.0):
				return
			_as(n, ["wave"])
			_sound(["dog_bark"], -10.0)
			if not await wait(room, 1.6):
				return
			_route(room, room.find_npc("biscuit"), [Vector2(572, 246), Vector2(806, 244)], 42.0)
			_route(room, n, [Vector2(548, 242), Vector2(780, 242)], 40.0)
			return
		"birdie":                # up from the gate with a crate of bulbs, going the other way
			if not await walk(room, n, Vector2(256, 256), 54.0, "carry_walk") or not await _near(room, 350.0):
				return
		"duke":
			var pip: NPC = room.find_npc("pip")
			_as(pip, ["cheer"], -1)
	face(n, 1 if room.player.position.x > n.position.x else -1)
	room.call_out(n, _words("a4_walk_" + id, 0), reading(_words("a4_walk_" + id, 0)))
	if not await wait(room, 0.5):
		return
	var was := n.scripted_anim
	if id != "birdie":           # she has her hands full
		_as(n, ["wave"])
	wave[0] = 60
	if not await wait(room, 1.4):
		return
	n.scripted_anim = was
	if id == "duke":
		face(n, -1)
		pose(room.find_npc("pip"), "")
		_pip_runs(room)
	elif id == "birdie":
		if await wait(room, 1.2):
			_route(room, n, [Vector2(500, 246), Vector2(720, 242)], 54.0, "carry_walk")

func _near(room, x: float) -> bool:
	return await until(room, func(): return room.player.position.x <= x)

## Pip overtakes everybody on the pavement: the board at the gate still hangs on one nail. Then he is the first one at the sea.
func _pip_runs(room) -> void:
	var pip: NPC = room.find_npc("pip")
	var board := SeaBoard.of(room)
	if pip == null or board == null:
		return
	_in_hand(pip, "pips_hammer")
	if not await walk(room, pip, Vector2(107, 228), 150.0, "run") or not await _near(room, 405.0):
		return
	face(pip, -1)
	for i in 3:
		_as(pip, ["swing", "punch_a"], -1)
		pip.anim = ""                     # every knock from the beginning, not only the first
		_hammers(pip)
		if not await wait(room, 0.2):
			return
		board.knock(i == 2)
		_sound(["clack", "crate_break"], -9.0 + i, 0.05)
		if not await wait(room, 0.24):
			return
		pose(pip, "")
	_as(pip, ["cheer"], -1)
	if not await wait(room, 1.1):
		return
	pose(pip, "")
	_in_hand(pip, "pips_hammer", -1)
	if await walk(room, pip, Vector2(-30, 230), 150.0, "run"):
		gone(room, "pip")

# ---------------------------------------------------------------- the last picture
## Everything in there waits with valid() or wait(): while `_leave` is set they all say no, and the scene folds up by itself.
func valid(room) -> bool:
	return not _leave and super(room)

## His sheet has no blow of its own, only an arm that comes forward: the hammer in it goes up, and down on the nail after 0.2 s.
func _hammers(who: Node) -> void:
	for c in who.get_children():
		if c is Held and c.id == "pips_hammer":
			var tw: Tween = c.create_tween()
			tw.tween_property(c, "turn", -130.0, 0.11).set_trans(Tween.TRANS_SINE)
			tw.tween_property(c, "turn", -45.0, 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_interval(0.1)
			tw.tween_property(c, "turn", 0.0, 0.12)

## True when it has been pressed. The flag stands long enough for everybody who is on his way or waits for the two to see it:
## whoever wakes up after it has fallen would go on, into the last picture.
func _let_go() -> bool:
	var early := _leave
	if early:
		for i in 2:
			await get_tree().physics_frame
	_leave = false
	return early

func wait(room, sec: float) -> bool:
	if _skipper == null:
		return await super(room, sec)
	var t := maxi(int(sec * 60.0), 1)
	while t > 0 and valid(room):
		await get_tree().physics_frame
		if _skips > 0:                 # (at least one tick: somebody may be counting steps)
			break
		if not get_tree().paused:
			t -= 1
	return valid(room)

## At sunrise SKIP goes on to the next box: whoever is on his way is there, and nobody says anything over heads.
func walk(room, who, to: Vector2, speed: float = 70.0, anim: String = "walk") -> bool:
	var a: Actor = who if who is Actor else (figure(room, str(who)) if valid(room) else null)
	if a == null or not is_instance_valid(a):
		return valid(room)
	var was := a.scripted_anim if a.scripted_anim != anim else ""      # he was walking already: he does not go on walking on the spot
	a.scripted_anim = anim
	a.set_meta("walks", int(a.get_meta("walks", 0)) + 1)               # _there() waits for the end of it
	while valid(room) and is_instance_valid(a) and _skips == 0 and a.position.distance_to(to) > speed / 60.0:
		if not get_tree().paused:
			var d := (to - a.position).normalized()
			if absf(d.x) > 0.1:
				a.facing = int(signf(d.x))
			a.position += d * speed / 60.0
		await get_tree().physics_frame
	if is_instance_valid(a):
		a.set_meta("walks", int(a.get_meta("walks", 1)) - 1)
	if valid(room) and is_instance_valid(a):
		a.position = to
		a.scripted_anim = was
	return valid(room)

func bubble(room, who, text: String, secs: float = 0.0) -> bool:
	if _skips > 0:
		return valid(room)
	return await super(room, who, text, secs)

## A conversation that is skipped takes the pictures up to the next one along, and the second one in a row all the rest.
func say(room, id: String) -> bool:
	if room != _day or _skipper == null:
		return await super(room, id)
	if _skips < 2 and valid(room):
		await super(room, id)
		if valid(room):
			_skips = _skips + 1 if world.dialogue.idx < world.dialogue.lines.size() else 0
	return valid(room)

func a4_shadows(room: Node) -> void:
	if not valid(room):
		return
	open(room)
	if SeaBoard.put(room, true):
		gone(room, "pip")
	GameState.spawn = STOOP
	save()
	_skipper = Things.Skipper.new()
	_skipper.quiet = true
	_skipper.room = room
	_skipper.pressed.connect(func(): _leave = true)
	room.add_child(_skipper)
	await _last_picture(room)
	var early := await _let_go()
	if _skipper and is_instance_valid(_skipper):
		_skipper.queue_free()
	_skipper = null
	if not valid(room):
		return
	if early:
		Audio.stop_music(1.0)
		world.hud.caption("", "", 0.0)
	await SceneFlow.fade_out(1.2 if early else 2.0, Color.WHITE)
	if valid(room):
		await _ending()

func _last_picture(room: Node) -> void:
	var p: Player = room.player
	var t: NPC = room.find_npc("tess")
	if t == null:                # loaded on the stoop
		p.position = Vector2(150, LANE)
		t = person(room, "tess", Vector2(150 + ARM, LANE), {"facing": -1})
		_low_sun(room)
		room.focus_camera(237.0, 1.0)
		room._update_camera(true)
		if SceneFlow.is_black():
			await dark(false, 1.2)
	if not valid(room):
		return
	pose(p, "")
	pose(t, "")
	_route(room, t, [Vector2(120, 224)], 52.0)
	if not await walk(room, p, Vector2(102, 224), 60.0) or not await _there(room, t, Vector2(120, 224)):
		return
	p.position = Vector2(102, 220)
	t.position = Vector2(120, 220)
	_as(p, ["sit"], -1)
	_as(t, ["sit"], -1)
	if not await wait(room, 1.2):
		return

	# From the place where their two shadows end, down the whole street, to the people they belong to. The song has got to
	# its last line meanwhile, and through it. Whoever was still about has gone in when the picture comes back.
	room.focus_camera(1030.0, 1.35)
	room._update_camera(true)
	gone(room, "dot")
	if room.screen_width() / 1.35 > 540.0:       # the last picture shows a wide phone the street as far as Mara's truck
		gone(room, "mara")
	Worn.put(room)
	_last_line(room, 24.0)
	for i in 540:
		var k := smoothstep(0.0, 1.0, (i + 1) / 540.0)
		room.focus_camera(lerpf(1030.0, 237.0, k), 1.35)
		await get_tree().physics_frame
		if not valid(room):
			return
	if not await wait(room, 0.6) or not await say(room, "a4_shadows_1"):
		return
	# here she has turned it down every night at three
	Audio.stop_music(1.6)
	if not await wait(room, 1.8):
		return
	_closer(room)
	_sound(["tape_runout"], -8.0, 0.0)          # its key clicks with the last caption
	if not await captions(room, "a4_tape"):
		return
	if not await wait(room, 3.0):          # nothing but the sea: do not shorten this
		return
	p.facing = 1                           # he turns his head to look at her, and stands in her light
	if not await say(room, "a4_shadows_2"):
		return
	room.big_word(str(Content.bubbles.a4_ours[0][1]), Vector2(111, 132), 1.5)
	_sound(["ours", "level_up"], -6.0, 0.0)
	if not await wait(room, 1.4):
		return
	for ring in 5:                         # it bursts into small lights
		for i in 7:
			var way := Vector2.from_angle(TAU * (i + ring * 0.4) / 7.0) * (0.7 + ring * 0.22)
			room.spawn_fx("coin_sparkle", Vector2(111 + way.x * 44.0, 221), 88.0 + way.y * 22.0)
		if not await wait(room, 0.12):
			return
	if not await wait(room, 0.5):
		return
	_skipper.queue_free()                  # from here on GUARD means something else
	if not await _take_her_hand(room, p, t):
		return
	await wait(room, 4.0)

## Slowly, while the tape runs: until the sun, the gate, the board and the two of them fill the picture, and nothing else.
func _closer(room) -> void:
	for i in 660:
		var k := smoothstep(0.0, 1.0, (i + 1) / 660.0)
		room.focus_camera(lerpf(237.0, 186.0, k), lerpf(1.35, 1.72, k), lerpf(226.7, 196.0, k))
		await get_tree().physics_frame
		if not valid(room):
			return

## The song goes on with its last line, and never starts over.
func _last_line(room, secs: float) -> void:
	if Audio.current_music() != SONG:
		music(SONG, 0.1)
	Audio.cut_to_end(secs)
	if await wait(room, secs - 0.7) and Audio.current_music() == SONG:
		Audio.stop_music(0.6)

## The last input of the act, one icon: GUARD held, and he takes her hand. After six seconds she takes his.
func _take_her_hand(room, p: Player, t: NPC) -> bool:
	room.set_cutscene(false)     # the touch buttons sleep during a scene
	world.hud.visible = false
	p.set_calm({"speed": 0.0, "pose": "sit", "act": false, "keys": ["guard"]})
	_as(t, ["sit"], -1)
	var icon := Hand.new()
	icon.position = Vector2(111, 150)
	room.fx_root.add_child(icon)
	var ticks := 0
	while valid(room) and ticks < 360 and icon.held < HOLD:
		await get_tree().physics_frame
		if not get_tree().paused and valid(room):
			ticks += 1
			icon.held = icon.held + 1 if p.held_action("guard") else 0
	if not valid(room):
		return false
	icon.queue_free()
	p.set_calm({})
	open(room)
	world.hud.visible = true
	var both: Actor = room.pair_start("nico", "tess", "shoulder", Vector2(111, 220))
	if both:
		var one := LongShadow.cast(room, both, 33.0, false)      # shorter than the others, and dark: one shadow with two heads
		one.name = "Ours"
		one.reach = 163.0
		one.depth = 2.1
		one.near = 0.3
		one.strength = 0.62
		one.fade = 0.85
	else:
		_as(p, ["sit"], -1)
		_as(t, ["sit"], -1)
	return true

# ---------------------------------------------------------------- what stands about, and what goes from hand to hand
## Puts something into somebody's hands or turns a page of what they have there; a `frame` below zero takes it away. `at` is
## measured from the feet of somebody who looks to the right; without it the thing goes along with the hand.
func _in_hand(who, what: String, frame: int = 0, at: Vector2 = Vector2.INF, behind: bool = false) -> void:
	if who == null or not is_instance_valid(who) or not SpriteLib.has_thing(what):
		return
	var h: Held = null
	for c in who.get_children():
		if c is Held and c.id == what and not c.is_queued_for_deletion():
			h = c
	if frame < 0:
		if h:
			h.queue_free()
		return
	if h == null:
		h = Held.new()
		h.id = what
		h.who = who
		who.add_child(h)
	h.frame = frame
	h.at = at
	h.show_behind_parent = behind        # no z_index: whoever walks past in front stays in front
	h._process(0.0)

## On the last evening the letters of the bus stop can hardly be read any more: somebody's shadow lies there. It is the piece of the
## road next to them, laid over them with a soft edge.
class Worn extends Sprite2D:
	const ROAD := "res://assets/bg2/oq_kettle/evening/base_0.webp"
	const FROM := Rect2(206, 249, 74, 25)            # units of the room; the picture begins 28 above it, 3 points to a unit
	const TO := Vector2(133, 249)
	const EDGE := """shader_type canvas_item;
uniform vec4 cell;
void fragment() {
	vec2 p = (UV - cell.xy) / cell.zw;
	vec2 e = clamp(min(p, 1.0 - p) * vec2(9.0, 4.0), 0.0, 1.0);
	COLOR.a *= 0.95 * smoothstep(0.0, 1.0, e.x) * smoothstep(0.0, 1.0, e.y);
}
"""

	static func put(room) -> void:
		if not ResourceLoader.exists(ROAD):
			return
		var w := Worn.new()
		w.texture = load(ROAD)
		w.centered = false
		w.region_enabled = true
		w.region_rect = Rect2((FROM.position + Vector2(0, 28)) * 3.0, FROM.size * 3.0)
		w.scale = Vector2.ONE / 3.0
		w.position = TO
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = EDGE
		var full := w.texture.get_size()
		m.set_shader_parameter("cell", Vector4(w.region_rect.position.x / full.x, w.region_rect.position.y / full.y, w.region_rect.size.x / full.x, w.region_rect.size.y / full.y))
		w.material = m
		room.bg_root.add_child(w)
		for c in room.bg_root.get_children():        # on the road, under the shadows
			if c is LongShadow:
				room.bg_root.move_child(w, c.get_index())
				return

class Held extends Node2D:
	const FLIPS := ["pips_hammer"]       # everything else has something written on it, or looks the same from both sides
	var id := ""
	var who: Actor
	var frame := 0
	var at := Vector2.INF
	var turn := 0.0                      # degrees on top of what the hand does

	func _process(_dt: float) -> void:
		var f := float(who.facing)
		var p := who.hand_point() if at == Vector2.INF else at
		position = Vector2(p.x * f, p.y - who.z)
		if id in FLIPS:
			scale.x = f
			rotation = deg_to_rad(who.hand_angle() + turn) * f
		queue_redraw()

	func _draw() -> void:
		Painted.Ink.draw(self, id, frame, Painted.Ink.UP, 0.5)

## Something with a picture of its own that stands in the room; `dark` is its shadow. Null where there is no picture.
class Stand extends Node2D:
	var id := ""
	var dark: PackedVector2Array

	static func put(room, what: String, at: Vector2, shadow: PackedVector2Array = PackedVector2Array()) -> Stand:
		if not SpriteLib.has_thing(what):
			return null
		var s := Stand.new()
		s.id = what
		s.dark = shadow
		s.position = at
		room.world_node.add_child(s)
		return s

	## A shadow on the ground, laid down three times, each a little wider: that makes its edge soft.
	static func shade(on: CanvasItem, line: PackedVector2Array, c: Color) -> void:
		for wider in [-1.6, 0.0, 1.6]:
			for l in Geometry2D.offset_polygon(line, wider, Geometry2D.JOIN_ROUND):
				on.draw_colored_polygon(l, Color(c, c.a / 3.0))

	func _draw() -> void:
		if not dark.is_empty():
			shade(self, dark, Color(0.16, 0.06, 0.20, 0.30))
		SpriteLib.draw_thing(self, id)

## The table at the gate of the pier: everybody who carried a lamp has brought a cup. Its candle has burnt all night.
class Breakfast extends Node2D:
	const FLAME := Vector2(-12.8, -41.5)
	const URN := Vector2(28.5, -46.0)
	var clock := 0.0
	var halo := Sprite2D.new()

	static func of(room) -> Breakfast:
		for c in room.world_node.get_children():
			if c is Breakfast:
				return c
		return null

	static func put(room) -> Breakfast:
		if not SpriteLib.has_thing("breakfast"):
			return null
		var b := Breakfast.new()
		b.position = Vector2(1666, 238)
		b.halo.texture = Things.glow()
		b.halo.material = Things.shine()
		b.halo.position = FLAME
		b.add_child(b.halo)
		room.world_node.add_child(b)
		return b

	func _process(dt: float) -> void:
		clock += dt
		var k := 0.5 + 0.5 * sin(clock * 9.0) * sin(clock * 5.3)
		halo.scale = Vector2.ONE * (0.62 + 0.05 * k)
		halo.modulate = Color(1.0, 0.68, 0.30, 0.34 + 0.08 * k)
		queue_redraw()

	func _draw() -> void:
		Stand.shade(self, PackedVector2Array([Vector2(-46, 0), Vector2(46, 0), Vector2(47, -4), Vector2(14, -10), Vector2(-84, -10), Vector2(-90, -8)]), Color(0.20, 0.08, 0.16, 0.30))
		Painted.Ink.draw(self, "breakfast", int(clock * 3.0) % 4, Vector2.ZERO, 0.5)
		for i in 4:                          # the urn has only just been filled again
			var y := fposmod(clock * 5.0 + i * 5.0, 20.0)
			draw_circle(URN + Vector2(sin(clock * 1.3 + i * 1.9 + y * 0.18) * (0.6 + y * 0.14), -y), 1.4 + y * 0.16, Color(1.0, 0.97, 0.93, 0.22 * minf(y / 4.0, 1.0) * (1.0 - y / 20.0)), true, -1.0, true)

## TO THE SEA: two boards of the old fence at the pillar of the gate, on one nail until somebody drives in the second.
class SeaBoard extends Node2D:
	const NAIL := Vector2(0, -37.3)
	var hang := 0.30
	var speed := 0.0
	var fast := false

	static func of(room) -> SeaBoard:
		for c in room.world_node.get_children():
			if c is SeaBoard and not c.is_queued_for_deletion():
				return c
		return null

	static func put(room, straight: bool) -> SeaBoard:
		if not SpriteLib.has_thing("sea_board"):
			return null
		var b := of(room)
		if b == null:
			b = SeaBoard.new()
			b.position = Vector2(59, 217)
			room.world_node.add_child(b)
		if straight:
			b.fast = true
			b.hang = 0.0
		return b

	func knock(last: bool) -> void:
		speed += 0.05
		fast = fast or last

	func _physics_process(_dt: float) -> void:
		var to := 0.0 if fast else 0.30
		speed = (speed + (to - hang) * (0.16 if fast else 0.05)) * (0.72 if fast else 0.90)
		hang += speed
		queue_redraw()

	func _draw() -> void:
		SpriteLib.draw_thing(self, "sea_pots", 0, Vector2(15, 0))
		draw_set_transform(NAIL, hang)
		SpriteLib.draw_thing(self, "sea_board", 0, -NAIL)
		draw_set_transform(Vector2.ZERO)

## One icon, a hand, with the button it means; the ring closes while the button is held.
class Hand extends Node2D:
	var held := 0
	var age := 0.0

	func _process(dt: float) -> void:
		age += dt
		queue_redraw()

	func _draw() -> void:
		var a := clampf(age / 0.4, 0.0, 1.0)
		var r := 15.0 + sin(age * 3.0) * 0.8
		draw_circle(Vector2.ZERO, r, Color(0.08, 0.06, 0.12, 0.72 * a))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 40, Color(1.0, 0.86, 0.45, 0.35 * a), 1.4, true)
		if held > 0:
			draw_arc(Vector2.ZERO, r, -PI * 0.5, -PI * 0.5 + TAU * minf(held / float(HOLD), 1.0), 40, Color(1.0, 0.86, 0.45, a), 2.6, true)
		var pic := SpriteLib.ui("touch_btn_grab_bare")
		if pic:
			var s := pic.get_size() * (22.0 / maxf(pic.get_width(), 1.0))
			draw_texture_rect(pic, Rect2(-s * 0.5, s), false, Color(1, 1, 1, a))
		var key := InputPrompts.label("guard")
		var f := UIKit.body_font()
		var w := f.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
		draw_string_outline(f, Vector2(-w * 0.5, 26.0), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, 3, Color(0.08, 0.06, 0.12, a))
		draw_string(f, Vector2(-w * 0.5, 26.0), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.99, 0.97, 0.90, a))

# ---------------------------------------------------------------- the cards
## White. What holds from now on is settled and saved before the first card: whoever closes the game now has finished it.
func _ending() -> void:
	flag("act4_done")
	flag("game_complete")
	Story._note("a4_ending")
	GameState.set_stage("epilogue")
	_home()
	GameState.hp = GameState.max_hp()
	SaveService.save_game()
	await _over_the_sea()
	if world and is_instance_valid(world):
		await Story.ending_cards(cards(), true)

func _home() -> void:
	GameState.room = "int_diner"
	GameState.spawn = "south"

## The picture behind the cards: the street, the fair and the sea from the top of the wheel, with nobody in the cabin. The game
## itself stays in the diner; nothing is saved up here.
func _over_the_sea() -> void:
	await Packs.need("bw_gondola")
	if world == null or not is_instance_valid(world) or not valid(world.room):
		return
	world.room.set_cutscene(false)
	flag("a4_wide")
	world._load_room("bw_gondola", "x:480")
	Story.busy = true
	var top: Node = world.room
	top.set_cutscene(true)
	for ev in top.enc.get("events", []):
		top.fired_events[ev.id] = true
	top.player.visible = false
	top.focus_camera(480.0, 1.0)
	top._update_camera(true)
	world.hud.card_t = 0.0       # nobody has to be told where this is
	world.hud.card.visible = false
	flag("a4_wide", false)
	_home()

## The cards whose condition holds, as lines for the text box. The first two words of the note on the picture say who is
## shown with it, and in which mood.
func cards() -> Array:
	var out := []
	for row in Content.cards:
		if GameState.check(str(row[0])):
			var note := str(row[2]).split(" ")
			out.append([note[0], note[1].trim_suffix(".").trim_suffix(",") if note.size() > 1 else "neutral", str(row[1]),
				{"picture": str(row[3]) if row.size() > 3 else ""}])
	return out

# ---------------------------------------------------------------- and afterwards
## The first evening off, two steps into the diner. He keeps control; what the game has to say comes after Dot.
func a4_welcome(room: Node) -> void:
	if not await until(room, func(): return not Story.busy and not room.cutscene and not SceneFlow.is_black()):
		return
	var from: Vector2 = room.player.position
	await until(room, func(): return room.player.position.distance_to(from) > 24.0, 6.0)
	# he may have spoken to somebody else or sat down to eat meanwhile
	await until(room, func(): return not Story.busy and not room.cutscene and not world.dialogue_active() and world.top_menu() == null)
	if not valid(room) or has("act4_welcomed"):
		return
	var more := not has("postgame_welcomed")
	flag("act4_welcomed")
	flag("postgame_welcomed")
	save()
	if await say(room, "a4_welcome") and more:
		await say(room, "postgame_welcome")
