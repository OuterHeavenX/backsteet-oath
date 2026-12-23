class_name CallLamp
extends RefCounted
## A lamp goes on: four seconds between HANDLED. and the sheet (docs/AFTER_HOURS.md, Night Calls; 1_calls.md 8.2). The camera glides to
## the dark place, whoever signs for it walks in, signs on his knee, says his line, and the light comes up. Nobody says anything after
## that. A tap ends it (not the last blows of a thumb that is still punching).
##
##   await CallLamp.play(calls, ["nc_canal_market_1"], r)
##
## The lamp of this street comes first; if it hangs in another one the screen is black for a moment and he stands there. If that street
## cannot be loaded now, the enamel plate says it instead. It is written down by After.finish, and the sheet shows it once more: here it
## only looks lit already.

## What they look like: [sheet, hat, size]. Whoever stands there already (kind.keeper) comes as he is.
const LOOKS := {
	"nc_old_quarter_1": ["townb", ""], "nc_old_quarter_2": ["townd", "headscarf"], "nc_old_quarter_3": ["dogs_blocker", ""],
	"nc_canal_market_1": ["fong", ""], "nc_canal_market_2": ["townc", "goodhat"], "nc_canal_market_3": ["rats_weapon", ""],
	"nc_ironworks_1": ["hank", ""], "nc_ironworks_2": ["townc", "flatcap"], "nc_ironworks_3": ["yard_heavy", ""],
	"nc_neon_mile_1": ["rosa", ""], "nc_neon_mile_2": ["lacey", ""], "nc_neon_mile_3": ["saints_flanker", ""],
	"nc_underline_1": ["townb", "miner"], "nc_underline_2": ["moles_brawler", ""], "nc_underline_3": ["moles_heavy", ""],
	"nc_floodgate_1": ["townc", "motorman"], "nc_floodgate_2": ["teddy", "woolcap", 0.74], "nc_floodgate_3": ["grays_blocker", ""],
	"nc_uptown_1": ["townd", ""], "nc_uptown_2": ["clerk", ""], "nc_uptown_3": ["desk_brawler", ""],
	"nc_boardwalk_1": ["townd", "goodhat"], "nc_boardwalk_2": ["strands_flanker", ""], "nc_boardwalk_3": ["strands_brawler", ""]}
const GLOW := Color(1.0, 0.80, 0.50)

static func play(calls: AfterPart, ids: Array, r: int) -> void:
	if ids.is_empty() or not calls.mine(r):
		return
	var room: Node = calls.world.room
	var id: String = ids[0]
	for i in ids:
		if str(After.lamps.lamp(i).get("in", [""])[0]) == room.room_id:
			id = i
			break
	var l: Dictionary = After.lamps.lamp(id)
	if l.is_empty():
		return
	var keeper: Node2D = calls.kind.keeper if calls.kind != null and is_instance_valid(calls.kind.keeper) else null
	var at := Vector2(float(l["in"][1]), 236.0)
	if str(l["in"][0]) != room.room_id:
		if not calls.has_streets_ready(str(l["in"][0])) or not await calls.to_lamp(str(l["in"][0]), int(at.x), r):
			if calls.mine(r) and calls.valid(calls.world.room):
				await _plate(calls, l, r)
			return
		room = calls.world.room
		keeper = null
	await _scene(calls, room, l, at, keeper, r)
	if calls.valid(room):
		calls.world.hud.hush = false
		room.release_camera()
		room.set_cutscene(false)

static func n(calls: AfterPart, key: String, fallback: float) -> int:
	return int(calls.num("lamp", key, fallback))

static func _scene(calls: AfterPart, room: Node, l: Dictionary, at: Vector2, keeper: Node2D, r: int) -> void:
	calls.world.hud.hush = true
	calls.world.hud.set_timer("")
	calls.world.hud.job.bells([])
	room.set_cutscene(true)
	for a in room.actors:                        # whoever is on his way home goes on walking
		if a is Enemy:
			a.set_meta("cutscene_active", true)
	room.focus_camera(at.x)
	at = room.clamp_ground(at)
	var who: Actor = keeper as Actor
	if who == null:
		var look: Array = LOOKS.get(l.id, ["townb", ""])
		var from: float = -1.0 if at.x > 150.0 else 1.0
		who = calls.person(room, "keeper_" + str(l.id), at + Vector2(130.0 * from, 14.0), {"sprite": look[0], "mode": "idle", "talk": false})
		if str(look[1]) != "":
			who.wear_hat(str(look[1]))
		if look.size() > 2:
			who.scale = Vector2.ONE * float(look[2])
	var spot := at + Vector2(-14, 6)
	var lamp := Bulb.new()
	lamp.position = at
	room.add_child(lamp)
	var strings := Night.strings(room)
	var t := 0
	var still := 0                               # ticks without a thumb: only a fresh tap counts
	var pace := maxf(70.0, who.position.distance_to(spot) / (n(calls, "sign", 60.0) / 60.0))
	who.scripted_anim = "walk"
	while calls.mine(r) and calls.valid(room) and is_instance_valid(who) and t < n(calls, "end", 240.0):
		await calls.get_tree().physics_frame
		if calls.get_tree().paused:
			continue
		if not is_instance_valid(who):
			break
		t += 1
		if t < n(calls, "sign", 60.0):
			var d := spot - who.position
			if d.length() > pace / 60.0:
				who.facing = 1 if d.x > 0.0 else -1
				who.position += d.normalized() * pace / 60.0
			elif who.scripted_anim == "walk":
				who.scripted_anim = ""
		elif t == n(calls, "sign", 60.0):
			who.position = spot
			who.facing = 1
			who.scripted_anim = _first_pose(who, ["write", "notebook", "offer", "talk"])
			Audio.sfx("paper", -4.0)
			calls.make_room(room, who)
			room.call_out(who, str(l.says), 2.2)
		elif t == n(calls, "on", 120.0):
			lamp.on(calls, l)
			if strings != null:
				var c: Array = After.lamps.of(str(l.place))
				strings.share(clampf((float(c[0]) + 1.0) / maxf(1.0, c[1]), 0.0, 1.0), 1.0)
		elif t == n(calls, "up", 150.0):
			who.scripted_anim = _first_pose(who, ["look_up", "stand"])
			room.act("nico", "look_up")
		var tap := _tapped()
		if tap and t >= n(calls, "sign", 60.0) and still >= n(calls, "calm", 20.0):
			break
		still = 0 if tap or _held() else still + 1
	if calls.valid(room) and is_instance_valid(lamp):
		if not lamp.lit:
			lamp.on(calls, l)
		lamp.k = 1.0
		if is_instance_valid(who):
			who.position = spot
			who.scripted_anim = _first_pose(who, ["look_up", "stand"])

static func _first_pose(who: Actor, names: Array) -> String:
	for p in names:
		if who.has_pose(p):
			return p
	return ""

const KEYS := ["punch", "kick", "jump", "interact", "guard", "ui_accept"]
static func _tapped() -> bool:
	return KEYS.any(func(a): return Input.is_action_just_pressed(a))

static func _held() -> bool:
	return KEYS.any(func(a): return Input.is_action_pressed(a))

## Only the plate: the street with the lamp is not there yet.
static func _plate(calls: AfterPart, l: Dictionary, r: int) -> void:
	var by := str(l.keeper)
	calls.world.hud.job.lamp_plate(Act4Part.short("lamp plate", After.lamps.number(l.id)).replace("{name}", str(l.name).to_upper()),
		"%s: \"%s\"" % [by, str(l.says)], int(After.lamps.own().places[l.place].lamp))
	Audio.sfx("lamp_on", -4.0, 0.0)
	for i in n(calls, "on", 120.0):
		await calls.get_tree().physics_frame
		if not calls.mine(r) or (i > 40 and _tapped()):
			return

## The light itself: a bulb under its shade on the wall, its cone and the pool on the ground. It grows for half a second.
class Bulb extends Node2D:
	var lit := false
	var k := 0.0
	var z := 0.0                         # its light follows it as it follows an actor (RoomVisuals.add_follow_light)
	var facing := 1
	var dead := false
	func _init() -> void:
		z_index = -4
	func on(calls: AfterPart, l: Dictionary) -> void:
		lit = true
		Audio.sfx("lamp_on", -2.0, 0.0)
		Audio.sfx("windows_on", -10.0)
		var room: Node = calls.world.room
		if room.vis != null:
			room.vis.add_follow_light(self, 90.0, GLOW, 0.75, Vector2(0, -30))
		for p in CallTwists.panes_of(calls, str(l["in"][0])):
			if absf(float(p[0]) - position.x) < 130.0:         # the nearest house notices
				var w := CallTwists.Panes.new()
				w.z_index = -13
				w.list = [{"at": Vector2(p[0], p[1]), "on": true, "head": true, "t": 0.0}]
				room.add_child(w)
				break
	func _process(d: float) -> void:
		if lit and k < 1.0:
			k = minf(1.0, k + d * 2.0)
		queue_redraw()
	func _draw() -> void:
		var top := Vector2(0, -96)
		if lit:
			draw_colored_polygon(PackedVector2Array([top + Vector2(-6, 4), top + Vector2(6, 4), Vector2(62.0 * k, 12), Vector2(-62.0 * k, 12)]), Color(GLOW, 0.13 * k))
			draw_set_transform(Vector2(0, 12), 0.0, Vector2(1.0, 0.3))
			draw_circle(Vector2.ZERO, 90.0 * k, Color(GLOW, 0.10 * k), true, -1.0, true)
			draw_circle(Vector2.ZERO, 62.0 * k, Color(GLOW, 0.16 * k), true, -1.0, true)
			draw_set_transform(Vector2.ZERO)
		draw_line(top + Vector2(0, -16), top + Vector2(0, -6), Color("2a2030"), 2.0)
		draw_colored_polygon(PackedVector2Array([top + Vector2(-3, -7), top + Vector2(3, -7), top + Vector2(11, 1), top + Vector2(-11, 1)]), Color("35505a"))
		draw_circle(top + Vector2(0, 3), 4.0, Color("fff0c4") if lit else Color("4a4654"), true, -1.0, true)
