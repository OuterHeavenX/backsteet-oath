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

const LEVEL := 170.0             # the height the camera looks at meanwhile
const CLEAR := 48.0              # so far from whoever signs stands Nico

## Where the lamp hangs: [the middle of its glass from the x of the place, its height in the room, which post of its own it has (-1 = it hangs on
## what is there), how much of the cord over it shows, where the post stands]. The bubble of whoever signs reaches up to about 158, three lines to 145; on a tablet the
## picture begins at 80 while the camera is this near. No lamp hangs before a word or in the middle of a window.
const HANG := {
	"nc_old_quarter_1": [16, 108], "nc_old_quarter_2": [-16, 106], "nc_old_quarter_3": [14, 110],
	"nc_canal_market_1": [-62, 105], "nc_canal_market_2": [30, 104, 0], "nc_canal_market_3": [56, 142, 0, 99, 242],
	"nc_ironworks_1": [3, 153], "nc_ironworks_2": [38, 135], "nc_ironworks_3": [16, 129],
	"nc_neon_mile_1": [-62, 137], "nc_neon_mile_2": [58, 150], "nc_neon_mile_3": [57, 150],
	"nc_underline_1": [12, 106], "nc_underline_2": [0, 140], "nc_underline_3": [27, 112],
	"nc_floodgate_1": [-40, 108, 1], "nc_floodgate_2": [5, 134], "nc_floodgate_3": [20, 112],
	"nc_uptown_1": [6, 112], "nc_uptown_2": [-17, 101], "nc_uptown_3": [42, 108, 2],
	"nc_boardwalk_1": [-36, 118], "nc_boardwalk_2": [14, 150], "nc_boardwalk_3": [-80, 171, -1, 18]}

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
	room.focus_camera(at.x, 0.0, LEVEL)          # it looks up a little: on a touch screen the lamp would hang above the picture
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
	lamp.hang(l, spot.x - at.x)
	room.add_child(lamp)
	var strings := Night.strings(room)
	var nico: Actor = room.player
	var aside := _aside(room, nico, spot)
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
		if aside != Vector2.INF and is_instance_valid(nico) and nico.state in ["idle", "walk", "run"] and nico.z <= 0.0:
			nico.facing = 1 if aside.x > nico.position.x else -1
			nico.scripted_anim = "walk"
			nico.position = nico.position.move_toward(aside, 1.5)
			if nico.position == aside or t >= n(calls, "on", 120.0):
				aside = Vector2.INF
				nico.scripted_anim = ""
				nico.facing = 1 if spot.x > nico.position.x else -1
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
			lamp.watched_by(who, room)
			room.act("nico", "look_up", 1 if lamp.over() > room.player.position.x else -1)
		var tap := _tapped()
		if tap and t >= n(calls, "sign", 60.0) and still >= n(calls, "calm", 20.0):
			break
		still = 0 if tap or _held() else still + 1
	if aside != Vector2.INF and is_instance_valid(nico) and nico.scripted_anim == "walk":
		nico.scripted_anim = ""
	if calls.valid(room) and is_instance_valid(lamp):
		if not lamp.lit:
			lamp.on(calls, l)
		lamp.full()
		if is_instance_valid(who):
			who.position = spot
			lamp.watched_by(who, room)

## Where Nico goes when he stands right before whoever signs, or behind: the side he is on, if there is room. INF: he stays where he is.
static func _aside(room: Node, nico: Actor, spot: Vector2) -> Vector2:
	var off := nico.position.x - spot.x
	if absf(off) >= CLEAR or absf(nico.position.y - spot.y) > 66.0:
		return Vector2.INF
	var side := 1.0 if off > 0.0 else -1.0
	for way in [side, -side]:
		var to := Vector2(spot.x + way * (CLEAR + 4.0), nico.position.y)
		if room.clamp_ground(to).distance_to(to) < 1.0 and room.free_way(nico.position, to):
			return to
	return Vector2.INF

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

## The lamp itself. Every district has its own (tools/scenery/things/lamps.py; the ten small drawings of the map and the sheet show the same
## ones), dark for years, with its number from Greyline's list on a plate. It goes on like that: a tick, a flash, dark, a flash, and then it
## holds and grows for half a second. Its light is a cone with soft edges and a pool on the ground; dust hangs in it, and after a second the
## moths have heard of it.
class Bulb extends Node2D:
	const PICS := {"old_quarter": "lamp_old_quarter", "canal_market": "lamp_canal_market", "ironworks": "lamp_ironworks", "neon_mile": "lamp_neon_mile",
		"underline": "lamp_underline", "floodgate": "lamp_floodgate", "uptown": "lamp_uptown", "boardwalk": "lamp_boardwalk"}
	## The middle of the empty plate, from the middle of the glass.
	const TAG := {"old_quarter": Vector2(-15, 3.4), "canal_market": Vector2(-12.4, 10.2), "ironworks": Vector2(-15, 1.2), "neon_mile": Vector2(-13.4, 9.4),
		"underline": Vector2(9.4, 4.4), "floodgate": Vector2(-15, 1.4), "uptown": Vector2(-15, 3.8), "boardwalk": Vector2(-12.4, -0.8)}
	const ARM := 15.0                    # from the glass to the plate of its arm, where the post stands
	const POST_TOP := 123.0              # how high the painted post is
	const STEPS := [[0.05, 0.35], [0.16, 0.0], [0.24, 0.95], [0.42, 0.03], [0.47, 0.6], [0.55, 0.1]]      # until this second: this bright
	const GROWN := 1.1
	const SHINE := 0.9                   # on whoever stands under it; it lies behind them, or it would hang before their faces like mist
	const TIP := 0.105                   # so far back leans whoever has no picture of himself looking up
	const PALE := {"nc_boardwalk_3": 0.35}                   # the pier is bright enough already
	const MOTHS := [[16.0, 9.0, 2.3, 0.0], [11.0, 14.0, -3.1, 2.0], [19.0, 7.0, 1.7, 4.4]]
	var lit := false
	var k := 0.0                         # how bright it is now
	var s := 0.0                         # seconds since the switch
	var z := 0.0                         # its light follows it as it follows an actor (RoomVisuals.add_follow_light)
	var facing := 1
	var dead := false
	var pic := ""
	var tag := Vector2.ZERO
	var number := 0
	var glass := Vector2(0, -96)         # its middle, from the ground under the place
	var post := -1
	var foot := 222.0                    # where its post stands
	var cord := 99.0                     # how far over the glass its cord is seen: above that it is behind a sign
	var pool := Vector2(0, 4)            # the middle of the light on the ground
	var col := GLOW                      # of its light: the district's, warmed up a little
	var pure := GLOW
	var _light: Node2D
	var _front: Node2D
	var _bloom: Node2D
	var _glow := {}                      # the light on the people
	var _soft := 0.55                    # how much of its light a street takes over which hardly any night lies
	var _tips: Actor = null
	var _tips_at := Vector2.ZERO
	func _init() -> void:
		z_index = -4
	func _ready() -> void:
		_light = _child(-1, _draw_light)
		_front = _child(1, _draw_front)
		_bloom = _child(2, _draw_bloom)
		_light.material = RoomVisuals.veil_material()
		_bloom.material = RoomVisuals.veil_material()
	func _child(at_z: int, draws: Callable) -> Node2D:
		var n := Node2D.new()
		n.z_index = at_z
		n.draw.connect(draws)
		add_child(n)
		return n
	func hang(l: Dictionary, who_x: float) -> void:
		var place := str(l.place)
		var at: Array = HANG.get(l.id, [0, 140])
		pic = PICS.get(place, "")
		tag = TAG.get(place, Vector2.ZERO)
		number = After.lamps.number(l.id)
		_soft = PALE.get(l.id, 0.55)
		glass = Vector2(at[0], float(at[1]) - position.y)
		post = int(at[2]) if at.size() > 2 else -1
		cord = float(at[3]) if at.size() > 3 else 99.0
		foot = float(at[4]) if at.size() > 4 else 222.0
		pool = Vector2(lerpf(glass.x, who_x, 0.6), 4.0)         # it shines on whoever has asked for it
		var colors: Array = After.lamps.own().places.get(place, {}).get("color", [])
		if not colors.is_empty():
			pure = Color(str(colors[(int(str(l.id).right(1)) - 1) % colors.size()]))
			col = pure.lerp(GLOW, 0.5)
	func over() -> float:
		return position.x + glass.x
	func watched_by(who: Actor, _room: Node) -> void:
		who.facing = 1 if over() > who.position.x else -1
		who.scripted_anim = CallLamp._first_pose(who, ["look_up", "stand"])
		if who.scripted_anim != "look_up":
			_tips = who
			_tips_at = who.position
	## Back on his heels, chin up; when he goes on his way he is upright again.
	func _tip(d: float) -> void:
		if not is_instance_valid(_tips):
			return
		var stays := _tips.position.distance_to(_tips_at) < 1.0 and _tips.scripted_anim in ["", "stand"]
		_tips.lean = move_toward(_tips.lean, -TIP * _tips.facing if stays else 0.0, TIP * d * 5.0)
	func full() -> void:
		s = GROWN
		k = 1.0
	func on(calls: AfterPart, l: Dictionary) -> void:
		lit = true
		Audio.sfx("lamp_on", -2.0, 0.0)
		Audio.sfx("windows_on", -10.0)
		var room: Node = calls.world.room
		if room.vis != null:
			var had: int = room.vis.glows.size()
			var a := _awake()
			var warm := Color(col.r * a.r, col.g * a.g, col.b * a.b)          # the night over the street would make it gray
			var most := maxf(warm.r, maxf(warm.g, warm.b))
			room.vis.add_follow_light(self, 90.0, Color(warm.r / most, warm.g / most, warm.b / most), SHINE * _pale(), Vector2(pool.x, 0), true)
			if room.vis.glows.size() > had:
				_glow = room.vis.glows.back()
		for p in CallTwists.panes_of(calls, str(l["in"][0])):
			if absf(float(p[0]) - position.x) < 130.0:         # the nearest house notices
				var w := CallTwists.Panes.new()
				w.z_index = -13
				w.list = [{"at": Vector2(p[0], p[1]), "on": true, "head": true, "t": 0.0}]
				room.add_child(w)
				break
	func _process(d: float) -> void:
		_tip(d)
		if lit:
			s += d
			k = _bright()
			if not _glow.is_empty():
				_glow.energy = SHINE * _pale() * k
		queue_redraw()
		_light.queue_redraw()
		_front.queue_redraw()
		_bloom.queue_redraw()
	func _bright() -> float:
		if s < GROWN and Settings.steady():
			return smoothstep(0.0, GROWN, s)
		for i in STEPS.size():
			if s < STEPS[i][0]:
				return STEPS[i][1]
		if s < GROWN:
			return lerpf(0.35, 1.0, smoothstep(0.55, GROWN, s))
		return 1.0 - 0.025 * (0.5 + 0.5 * sin(s * 5.0)) * (0.5 + 0.5 * sin(s * 1.7))
	## The night over the street does not lie on what burns: this takes it off again.
	func _awake() -> Color:
		var night: Color = get_parent().modulate if get_parent() is CanvasItem else Color.WHITE
		return Color(1.0 / clampf(night.r, 0.3, 2.0), 1.0 / clampf(night.g, 0.3, 2.0), 1.0 / clampf(night.b, 0.3, 2.0))
	## Where hardly any night lies over the street its light would burn the ground out to white.
	func _pale() -> float:
		return _soft if _awake().r < 1.05 else 1.0
	func _draw() -> void:
		if post >= 0:
			_draw_post()
		if not SpriteLib.has_thing(pic):
			_draw_plain()
			return
		for i in 4:
			_piece(0, glass + Vector2.from_angle(TAU * (i + 0.5) / 4.0) * 0.55, Color(0.09, 0.06, 0.13))
		_piece(0, glass, Color.WHITE)
		var ink := Color("2a2236")
		if k > 0.0:
			var a := _awake()
			var m := self_modulate
			_piece(1, glass, Color(a.r / maxf(m.r, 0.3), a.g / maxf(m.g, 0.3), a.b / maxf(m.b, 0.3), minf(1.0, k * 1.15)))
		if number > 0:
			var f: Font = UIKit.font_num if UIKit.font_num else ThemeDB.fallback_font
			var wide := f.get_string_size(str(number), HORIZONTAL_ALIGNMENT_LEFT, -1, 48).x
			draw_set_transform(glass + tag, 0.0, Vector2.ONE * 0.125)
			draw_string(f, Vector2(-wide * 0.5, 17), str(number), HORIZONTAL_ALIGNMENT_LEFT, -1, 48, ink)
			draw_set_transform(Vector2.ZERO)
	## SpriteLib.draw_thing, but a cord may end where a sign begins.
	func _piece(frame: int, at: Vector2, tint: Color) -> void:
		if cord > 90.0:
			SpriteLib.draw_thing(self, pic, frame, at, tint)
			return
		var t := SpriteLib.thing(pic)
		var cut := maxf(0.0, float(t.oy) - cord * t.den)
		var cell := Rect2(frame * t.w, cut, t.w, t.h - cut)
		draw_texture_rect_region(t.tex, Rect2(at - Vector2(t.ox, t.oy - cut) / t.den, cell.size / t.den), cell, tint)
		SpriteLib.shade_thing(self)
	func _draw_post() -> void:
		var at := Vector2(glass.x - ARM, foot - position.y)
		var tall := (at.y - glass.y + 21.0) / POST_TOP
		draw_set_transform(at, 0.0, Vector2(1.0, 0.3))
		draw_circle(Vector2(1, 0), 13.0, Color(0.05, 0.03, 0.1, 0.35), true, -1.0, true)
		draw_set_transform(at, 0.0, Vector2(1.0, tall))
		if not SpriteLib.draw_thing(self, "lamp_own_post", post):
			draw_rect(Rect2(-1.5, -POST_TOP, 3, POST_TOP), Color("3a3444"))
		draw_set_transform(Vector2.ZERO)
	func _draw_plain() -> void:
		draw_line(glass + Vector2(0, -20), glass + Vector2(0, -8), Color("2a2030"), 2.0)
		draw_colored_polygon(PackedVector2Array([glass + Vector2(-3, -10), glass + Vector2(3, -10), glass + Vector2(11, -2), glass + Vector2(-11, -2)]), Color("35505a"))
		draw_circle(glass, 4.0, Color("fff0c4") if lit else Color("4a4654"), true, -1.0, true)
	## Light that lies over what is there: `veil` = how much of it covers.
	func _shine(e: float, veil: float = 0.15, c: Color = col) -> Color:
		var a := _awake()
		return Color(c.r * a.r * e, c.g * a.g * e, c.b * a.b * e, e * veil)
	func _draw_light() -> void:
		if k <= 0.0:
			return
		var soft := SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
		if soft:                                          # the wall behind it, and the pool on the ground
			for r in [[glass, 58.0, 58.0, 0.46], [pool, 96.0, 32.0, 0.34 * _pale()], [pool, 58.0, 19.0, 0.30 * _pale()]]:
				_light.draw_texture_rect(soft, Rect2(r[0] - Vector2(r[1], r[2]), Vector2(r[1], r[2]) * 2.0), false, _shine(r[3] * k))
		var points := PackedVector2Array()
		var colors := PackedColorArray()
		var order := PackedInt32Array()
		for row in 6:
			var v := row / 5.0
			for c in 13:
				var side := c / 6.0 - 1.0
				points.append(Vector2(lerpf(glass.x, pool.x, v) + side * lerpf(7.0, 74.0, v), lerpf(glass.y + 2.0, pool.y + 14.0 * sqrt(maxf(0.0, 1.0 - side * side)), v)))
				colors.append(_shine(k * 0.30 * pow(1.0 - side * side, 2.0) * lerpf(1.0, 0.0, pow(v, 1.4)), 0.08))
				if row < 5 and c < 12:
					var n := row * 13 + c
					order.append_array(PackedInt32Array([n, n + 1, n + 13, n + 1, n + 14, n + 13]))
		RenderingServer.canvas_item_add_triangle_array(_light.get_canvas_item(), order, points, colors)
	## Around the glass and before it. The bulb of the fair is painted white and takes its color from here.
	func _draw_bloom() -> void:
		var soft := SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
		if k <= 0.0 or soft == null:
			return
		var r := Vector2.ONE * 27.0
		_bloom.draw_texture_rect(soft, Rect2(glass - r, r * 2.0), false, _shine(0.26 * k, 0.2, pure))
		if pic == "lamp_boardwalk":
			_bloom.draw_texture_rect(soft, Rect2(glass + Vector2(-20, -18), Vector2.ONE * 40.0), false, _shine(0.22 * k, 0.4, pure))
			_draw_colored_glass()
	## Its glass from the middle to the rim: white where it burns, then its color, and at the rim so deep that it stays a bulb before a bright stall.
	func _draw_colored_glass() -> void:
		var deep := Color.from_hsv(pure.h, minf(1.0, pure.s * 1.4), pure.v)
		var rings := [[0.0, Color("fffaf0"), 1.0], [2.6, Color("fffaf0").lerp(pure, 0.12), 1.0], [5.2, pure.lerp(deep, 0.35), 1.0], [7.6, deep, 1.0], [8.5, deep.darkened(0.12), 0.9], [9.1, deep, 0.0]]
		var points := PackedVector2Array()
		var colors := PackedColorArray()
		var order := PackedInt32Array()
		for i in rings.size():
			for c in 32:
				points.append(glass + Vector2(0, 1.6) + Vector2.from_angle(TAU * c / 32.0) * rings[i][0])
				colors.append(_shine(rings[i][2] * k, 1.0, rings[i][1]))
				if i > 0:
					var n := i * 32 + c
					var m := i * 32 + (c + 1) % 32
					order.append_array(PackedInt32Array([n - 32, n, m, n - 32, m, m - 32]))
		RenderingServer.canvas_item_add_triangle_array(_bloom.get_canvas_item(), order, points, colors)
	func _draw_front() -> void:
		if k <= 0.0 or Settings.effects == "reduced":
			return
		var a := _awake()
		for i in 14:                                      # dust that has been waiting as well
			var v := fposmod(0.13 + i * 0.381 + s * (0.018 + 0.004 * (i % 4)), 1.0)
			var side := sin(i * 2.4 + s * 0.35) * 0.72
			var at := Vector2(lerpf(glass.x, pool.x, v) + side * lerpf(7.0, 60.0, v), lerpf(glass.y + 10.0, -6.0, v))
			var e := k * sin(v * PI) * (0.35 + 0.35 * sin(s * 1.3 + i * 1.9))
			if e > 0.02:
				_front.draw_circle(at, 0.55 + 0.25 * (i % 3), Color(minf(1.6, a.r), minf(1.6, a.g * 0.95), minf(1.6, a.b * 0.8), e), true, -1.0, true)
		if s < 1.0:
			return
		var here := clampf((s - 1.0) / 0.6, 0.0, 1.0)
		for m in MOTHS:
			var t: float = s * m[2] + m[3]
			var at := glass + Vector2(-5.0 * signf(tag.x), 0) + Vector2(cos(t) * m[0] + 3.0 * sin(t * 2.7), sin(t * 1.4) * m[1] + 2.0 * cos(t * 3.3)) * lerpf(2.4, 1.0, here)
			var flap := 0.35 + 0.65 * absf(sin(s * 27.0 + m[3]))
			var lean := 0.7 * sin(t * 1.9 + m[3])
			for w in [-1.0, 1.0]:
				var wing := PackedVector2Array()
				for q in [Vector2(0, -0.7), Vector2(2.1 * w * flap, -1.7), Vector2(2.4 * w * flap, -0.4), Vector2(1.2 * w * flap, 1.2), Vector2(0, 0.6)]:
					wing.append(at + q.rotated(lean))
				_front.draw_colored_polygon(wing, Color(a.r * 0.94, a.g * 0.84, a.b * 0.66, here))
			_front.draw_line(at + Vector2(0, -1.2).rotated(lean), at + Vector2(0, 1.5).rotated(lean), Color(0.36, 0.25, 0.26, here), 0.7)
