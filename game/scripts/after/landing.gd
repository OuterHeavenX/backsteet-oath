extends AfterPart
## THE LOWER LANDING, `sx_landing`: a kitchen with a railway running into it, and a home a little more with every service (docs/after_hours/
## 6_art.md 6.1, 3_line.md 13 and 14). The painted states of the room come by themselves; this part brings the people, the tally, the mugs,
## the shelf with what the lost have left, the line board's glasses and its twenty little signs, and what everything answers.
## The board where a service begins (use_sx_board) is line.gd's. Words: own.landing, own.finch, own.notices, own.labels in line.json.
##
##   await After.parts.landing.wake(room, "sx_salt")      after a knock-out, right behind the change to this room: he lies on the bench with
##                                                        a blanket and a label; `place` = the room where he fell
##   After.parts.landing.notice()                         the newest notice that holds (here and in the bore)
##
## Who sits here: Mrs. Finch from the first service on, an inspector at lunch on every other one from the third, Mr. Boggs or Miss Reed when
## they are off duty, Ruth Kowal from the fifth. Never more than five people with Nico.

const Telephone := preload("res://scripts/after/stop_phone.gd")
const BENCH := Vector2(604, 209)       # he sits on it; he gets up on FLOOR
const FLOOR := Vector2(604, 222)
const STOVE := Vector2(546, 230)
const GLASS := {"sx_salt": 402.0, "sx_canal": 356.0, "sx_kettle": 310.0, "sx_sea": 268.0}
const HERE := ["finch", "insp_lunch", "boggs", "reed", "kowal"]

var _turn := {}                      # who says which of his sentences next
var _last_find := -1

func root() -> String:
	return "line"

func words() -> Dictionary:
	return own().get("landing", {})

func services() -> int:
	return int(book("line_ever").get("services", 0))

# ---------------------------------------------------------------- the room
func enter(room) -> void:
	if room.room_id == "sx_bore":
		_pin(room, 1555.0, Vector2(1555, 166), false)
		Telephone.hang(room, 760.0 + Telephone.SPOT)
	if room.room_id != "sx_landing":
		return
	furnish(room)

## Everything that is not in the picture; called again when a service has changed something.
func furnish(room) -> void:
	for id in HERE:
		gone(room, id)
	for c in room.get_children():
		if c is Wall:
			c.queue_free()
	for c in room.world_node.get_children():
		if c is Chair:
			c.queue_free()
	var n := services()
	var wall := Wall.new()
	wall.rows = _wall(n)
	wall.signs = _signs()
	wall.chalk = _first(words().get("chalk", []))
	wall.slate = "%d" % n if n > 0 else ""
	wall.z_index = -12
	room.add_child(wall)
	_pin(room, 144.0, Vector2(130, 82), true)
	_people(room, n)

func _wall(n: int) -> Array:
	var rows: Array = [["glass_green", Vector2(446, 122), 0]]
	var deepest := 446.0
	for st in GLASS:
		if GameState.has_flag(st + "_open"):
			rows.append(["glass_green", Vector2(GLASS[st], 122), 0])
			deepest = GLASS[st]
		elif GameState.has_flag(st + "_seen"):
			rows.append(["glass_amber", Vector2(GLASS[st], 122), 0])
	rows.append(["board_train", Vector2(deepest + 21.0, 122), 0])
	# twenty-five strokes fill the bricks over the tube, then somebody begins a second field
	var spots: Array = [Vector2(476, 48), Vector2(491, 48), Vector2(506, 48), Vector2(476, 58), Vector2(491, 58)]
	if n >= 25:
		rows.append(["more", Vector2(474, 14), 0])
		spots.append_array([Vector2(476, 35), Vector2(491, 35), Vector2(506, 35), Vector2(521, 35), Vector2(521, 25), Vector2(521, 15), Vector2(536, 15)])
	for i in spots.size():
		var k := mini(n - i * 5, 5)
		if k > 0:
			rows.append(["tally5", spots[i], k - 1])
	if n >= 10:
		rows.append(["mugs", Vector2(126, 122), 0])
	var found := _finds()
	var all: Array = own().get("lost", [])
	for i in all.size():
		if all[i].id in found:
			rows.append([str(all[i].leaves), Vector2(579.0 + 12.0 * (i % 5), 130.5 if i < 5 else 144.5), 0])
	return rows

func _finds() -> Array:
	return book("line_ever").get("lost", [])

func _signs() -> Array:
	var seen: Array = book("line_ever").get("seen", [])
	var stops: Dictionary = own().get("stops", {})
	return stops.keys().map(func(id): return [str(stops[id].get("icon", "")), id in seen])

func _seen() -> int:
	return _signs().filter(func(s): return s[1]).size()

## [[condition, words], ..]: the first that holds.
func _first(rows: Array) -> String:
	for row in rows:
		if GameState.check(str(row[0])):
			return str(row[1])
	return ""

## The notice and beside it the drawing of him. In the bore the board and the look spot are painted and in the data; here the paper hangs
## on a nail over the handcar.
func _pin(room, x: float, at: Vector2, paper: bool) -> void:
	if notice() == "":
		return
	var w := Wall.new()
	var n := services()
	w.rows = [["drawing_%d" % (3 if n >= 10 else (2 if n >= 3 else 1)), at + (Vector2(21, 1) if paper else Vector2(7, -8)), 0]]
	w.paper = at if paper else Vector2.INF
	w.z_index = -12
	room.add_child(w)
	if paper:
		_spot(room, Vector2(x, 222), "sx_notice", "Notice")
		_spot(room, Vector2(302, 222), "sx_signs", "Twenty little signs")

func _spot(room, at: Vector2, talk: String, label: String) -> void:
	if room.props.any(func(p): return p.talk is String and p.talk == talk):
		return
	var s := Prop.new()
	room.world_node.add_child(s)
	s.setup(room, "look_spot", at, 900, {})
	s.talk = talk
	s.use_label = label
	room.props.append(s)

# ---------------------------------------------------------------- who is there
func _people(room, n: int) -> void:
	if n >= 1:
		_sit(room, "finch", "finch", Vector2(520, 262), 1, "")
	if n >= 3 and n % 2 == 1:
		_sit(room, "insp_lunch", ["insp_brawler", "insp_flanker", "insp_heavy"][n / 2 % 3], Vector2(466, 231), 1, "sit")
	if GameState.has_flag("sx_salt_open") and (n % 3 != 2 or not GameState.has_flag("sx_canal_open")):
		_sit(room, "boggs", "boggs", Vector2(637, 224), -1, "sit_tea")
	elif GameState.has_flag("sx_canal_open"):
		_sit(room, "reed", "reed", Vector2(572, 250), -1, "")
	var kowal := n >= 5
	if kowal or _finds().size() >= 5:
		var c := Chair.new()
		c.position = Vector2(424, 246)
		room.world_node.add_child(c)
	if kowal:
		_sit(room, "kowal", "kowal", Vector2(426, 247), 1, "darn")
	if GameState.has_flag("sx_day"):
		_players(room)

func _sit(room, id: String, sprite: String, at: Vector2, dir: int, pose: String) -> void:
	var p := person(room, id, at, {"sprite": sprite, "talk": true, "label": short("land talk"), "facing": dir})
	p.facing = dir
	p.rest_pose = pose

## The two who play cards behind the handcar are painted; now and then one hears them.
func _players(room) -> void:
	var list: Array = words().get("players", [])
	if not list.is_empty() and await wait(room, 3.0) and not room.cutscene and After.job == null:
		room.call_from(Vector2(200, 164), _next("players", list), 2.2)

func _next(who: String, list: Array) -> String:
	var i: int = _turn.get(who, services())
	_turn[who] = i + 1
	return str(list[i % list.size()])

func _says(room, who: String, speaker: String, list: Array) -> bool:
	if room.room_id != "sx_landing" or list.is_empty():
		return false
	await world.say_lines([[speaker, "neutral", _next(who, list)]])
	return true

func talk_finch(room, _npc) -> bool:
	if room.room_id != "sx_landing":
		return false
	var list: Array = own().get("finch", [])
	var i: int = _turn.get("finch", services())
	_turn["finch"] = i + 1
	await world.say_lines([list[i % list.size()]])
	return true

func talk_insp_lunch(room, _npc) -> bool:
	return await _says(room, "lunch", "insp", words().get("lunch", []))

func talk_boggs(room, _npc) -> bool:
	return await _says(room, "boggs", "boggs", words().get("boggs_day" if GameState.has_flag("sx_day") else "boggs", []))

func talk_reed(room, _npc) -> bool:
	return await _says(room, "reed", "reed", words().get("reed", []))

func talk_kowal(room, _npc) -> bool:
	return await _says(room, "kowal", "kowal", words().get("kowal", []))

# ---------------------------------------------------------------- what everything answers
func _look(text: String) -> void:
	await world.say_lines([["narrator", "neutral", text]])

func notice() -> String:
	var res := ""
	for row in own().get("notices", []):
		if GameState.check(str(row[0])):
			res = str(row[1])
	return res

func use_sx_notice(_room, _prop) -> void:
	await _look(notice() if notice() != "" else str(words().get("no_notice", "")))

## His full health, as in every place that is safe, and a minute off his feet.
func use_sx_stove(room, _prop) -> void:
	if services() < 1:
		await _look(str(words().get("stove_cold", "")))
		return
	var p: Player = room.player
	p.position = STOVE
	p.facing = -1
	p.set_calm({"speed": 0.0, "pose": "sit", "act": false})
	Audio.sfx("heal", -6.0)
	GameState.heal(GameState.max_hp())
	p.hp = GameState.hp
	await _look(_next("stove", words().get("stove", [""])))
	if valid(room) and is_instance_valid(p):
		p.set_calm({})

## The slate at the brass tube: how it stands.
func use_sx_tube(_room, _prop) -> void:
	var b := book("line_ever")
	if services() < 1:
		await _look(str(words().get("slate_clean", "")))
		return
	await _look(str(words().get("slate", "")).replace("{n}", str(services())).replace("{d}", str(int(b.get("depth", 0)))).replace("{b}", str(int(b.get("bag", 0)))))

## The pigeonholes: how many of the twelve have been found and brought home (the story keeps the count).
func use_sx_letters(_room, _prop) -> void:
	var s: Node = After.parts.get("story")
	var found := 0
	var given := 0
	for i in range(1, 13):
		found += 1 if s != null and s.letter("found", i) else 0
		given += 1 if s != null and s.letter("given", i) else 0
	var id := "letters_none" if found == 0 else ("letters_all" if given >= 12 else "letters")
	await _look(str(words().get(id, "")).replace("{n}", str(found)).replace("{m}", str(given)))

## One thing of the shelf after the other, the newest first.
func use_sx_shelf(_room, _prop) -> void:
	var found := _finds()
	if found.is_empty():
		await _look(str(words().get("shelf_empty", "")))
		return
	_last_find = posmod(_last_find, found.size()) if _last_find >= 0 else found.size() - 1
	var id: String = found[_last_find]
	_last_find -= 1
	var row: Array = own().get("lost", []).filter(func(l): return l.id == id)
	if not row.is_empty():
		await _look(str(words().get("finds", {}).get(row[0].leaves, "")))
	if _last_find < 0 and found.size() >= own().get("lost", []).size() and valid(world.room):
		await _look(str(words().get("finds_all", "")))

func use_sx_signs(_room, _prop) -> void:
	var n := _seen()
	await _look(str(words().get("signs_all" if n >= _signs().size() else "signs", "")).replace("{n}", str(n)))

func use_sx_whale(_room, _prop) -> void:
	var text: String = Content.looks.sx_whale[0][1]
	await _look(text + (" " + str(words().get("whale_daily", "")) if services() >= 30 else ""))

# ---------------------------------------------------------------- waking up
## He has been knocked out down there, and somebody has carried him home: the bench, a blanket, a label. Then one sentence of whoever is
## there; what it has cost him stands on the sheet of the service. Any button takes the label off sooner.
func wake(room, place: String = "") -> void:
	if not valid(room) or room.room_id != "sx_landing":
		return
	var p: Player = room.player
	p.position = BENCH
	p.facing = -1
	p.set_calm({"speed": 0.0, "pose": "sit", "act": false, "keys": ["punch", "kick", "jump", "guard", "interact"]})
	var cover := Blanket.new()
	cover.position = BENCH + Vector2(0, 0.6)
	room.world_node.add_child(cover)
	var ever := book("line_ever")
	var i := int(ever.get("labels", 0))
	ever["labels"] = i + 1
	var list: Array = own().get("labels", [""])
	var tag := Tag.new()
	tag.text = str(list[i % list.size()]).replace("{place}", str(Content.room(place).get("name", place)) if place != "" else short("land somewhere"))
	world.hud.add_child(tag)
	Audio.sfx("paper", -2.0)
	await until(room, func(): return tag.shown > 0.5 and _any(p), 4.2)
	if not valid(room) or not is_instance_valid(tag):        # the game was closed while it hung there: it is gone with everything else
		return
	tag.leave()
	var who := ""
	for id in HERE:
		if room.find_npc(id) != null and (who == "" or i % 2 == 1):
			who = id
	var says: Dictionary = words().get("wake", {})
	var speaker := "insp" if who == "insp_lunch" else (who if who != "" else "narrator")
	await world.say_lines([[speaker, "neutral", _next("wake_" + who, says.get(who if who != "" else "nobody", [""]))]])
	if not valid(room):
		return
	cover.queue_free()
	p.position = FLOOR
	p.set_calm({})
	var worn := Worn.new()
	p.add_child(worn)

func _any(p: Player) -> bool:
	for a in ["punch", "kick", "jump", "guard", "interact"]:
		if p.consume(a):
			return true
	return false

# ---------------------------------------------------------------- drawn things
## What hangs on the wall: [picture, place, frame], the row of twenty signs, chalk, a paper on a nail.
class Wall extends Node2D:
	var rows: Array = []
	var signs: Array = []              # [picture, seen]
	var chalk := ""
	var slate := ""
	var paper := Vector2.INF

	func _draw() -> void:
		if paper != Vector2.INF and not SpriteLib.draw_thing(self, "notice_paper", 0, paper):
			var r := Rect2(paper + Vector2(-12, -15), Vector2(24, 30))
			draw_rect(Rect2(r.position + Vector2(1.5, 2), r.size), Color(0, 0, 0, 0.35))
			draw_rect(r, Color("e6dcc0"))
			draw_rect(Rect2(r.position + Vector2(3, 3), Vector2(18, 3)), Color("a03028"))
			for i in 6:
				draw_line(r.position + Vector2(3, 10 + i * 3), r.position + Vector2(20 - (i * 5) % 7, 10 + i * 3), Color("4a4038"), 0.9)
			draw_circle(paper + Vector2(0, -13.5), 1.2, Color("c9a24a"))
		for row in rows:
			if not SpriteLib.draw_thing(self, row[0], row[2], row[1]):
				_plain(row[0], row[1])
		for i in signs.size():
			var r := Rect2(257.5 + 10.3 * i, 180.0, 9.0, 9.0)
			draw_rect(r.grow(0.8), Color("1a1226"))
			draw_rect(r, Color("f0e4c0") if signs[i][1] else Color("28302e"))
			if signs[i][1]:
				draw_texture_rect(SpriteLib.icon(signs[i][0]), r.grow(-0.6), false)
		if chalk != "":
			draw_string(UIKit.font_bold, Vector2(572, 168), chalk, HORIZONTAL_ALIGNMENT_CENTER, 66, 6, Color(0.93, 0.91, 0.84, 0.85))
		if slate != "":
			draw_string(UIKit.font_bold, Vector2(486, 147), slate, HORIZONTAL_ALIGNMENT_CENTER, 24, 12, Color(0.95, 0.94, 0.88, 0.9))

	## A thing whose picture does not exist yet.
	func _plain(id: String, at: Vector2) -> void:
		var small := id.begins_with("find_")
		var r := Rect2(at + (Vector2(-5, -5) if small else Vector2(-7, -9)), Vector2(10, 10) if small else Vector2(14, 18))
		draw_rect(r.grow(0.8), Color("1a1226"))
		draw_rect(r, Color("d8b45c") if small else Color("efe6cc"))

## The armchair by the stove. It stands among the people, so whoever walks before it hides it.
class Chair extends Node2D:
	func _draw() -> void:
		if not SpriteLib.draw_thing(self, "armchair"):
			draw_rect(Rect2(-24, -52, 48, 52), Color("7a2430"))

## Red and white check over his knees.
class Blanket extends Node2D:
	func _draw() -> void:
		if SpriteLib.draw_thing(self, "blanket_lap", 0, Vector2(-6, -3)):
			return
		var q := PackedVector2Array([Vector2(-19, -21), Vector2(-10, -24), Vector2(2, -24), Vector2(8, -20), Vector2(9, -8), Vector2(4, -5), Vector2(-3, -7), Vector2(-10, -4), Vector2(-17, -6), Vector2(-21, -4)])
		draw_colored_polygon(q, Color("9c2f2a"))
		for i in 4:                                     # it hangs in folds: the stripes run with them
			var x := -16.0 + i * 6.4
			draw_polyline(PackedVector2Array([Vector2(x + 1.5, -22.5), Vector2(x, -14), Vector2(x - 1.5, -6.5)]), Color("ead9b8", 0.7), 1.5, true)
		for y in [-17.5, -11.5]:
			draw_polyline(PackedVector2Array([Vector2(-20, y + 1.5), Vector2(-9, y - 1.0), Vector2(8.5, y)]), Color("ead9b8", 0.5), 1.5, true)
		draw_polyline(PackedVector2Array([Vector2(-10, -23), Vector2(-11, -12), Vector2(-10, -5)]), Color(0.16, 0.04, 0.06, 0.4), 2.0, true)
		q.append(q[0])
		draw_polyline(q, Color("2a1418"), 1.1, true)

## The luggage label, large enough to read: it swings in from above on its string, and out again.
class Tag extends Control:
	var text := ""
	var shown := 0.0
	var _out := false

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func leave() -> void:
		_out = true

	func _process(d: float) -> void:
		shown = move_toward(shown, 0.0, d * 4.0) if _out else shown + d
		if _out and shown <= 0.0:
			queue_free()
		if _out:
			shown = minf(shown, 1.0)
		queue_redraw()

	func _draw() -> void:
		var k := clampf(shown * 2.6, 0.0, 1.0)
		k = 1.0 - pow(1.0 - k, 3.0)
		var w := 270.0
		var h := 84.0
		draw_set_transform(Vector2(size.x * 0.5 - 40.0, lerpf(-110.0, 62.0, k)), sin(minf(shown, 3.0) * 5.0) * 0.05 * exp(-shown * 1.4) - 0.02)
		var painted := SpriteLib.has_thing("lost_tag")
		draw_line(Vector2(0, -140), Vector2(0, -36 if painted else -2), Color("d8c8a0"), 2.0, true)
		var q := PackedVector2Array([Vector2(-w * 0.5 + 18, 0), Vector2(w * 0.5 - 18, 0), Vector2(w * 0.5, 16), Vector2(w * 0.5, h), Vector2(-w * 0.5, h), Vector2(-w * 0.5, 16)])
		draw_colored_polygon(Transform2D(0.0, Vector2(2, 4)) * q, Color(0, 0, 0, 0.45))
		if not SpriteLib.draw_thing(self, "lost_tag"):
			draw_colored_polygon(q, Color("e8d6a8"))
			q.append(q[0])
			draw_polyline(q, Color("6a4a2c"), 1.6, true)
			draw_circle(Vector2(0, 9), 5.5, Color("b0402c"), true, -1.0, true)
			draw_circle(Vector2(0, 9), 2.6, Color("1c1420"), true, -1.0, true)
		var dot := text.find(". ")
		var head := text.substr(0, dot + 1) if dot > 0 else text
		draw_string(UIKit.font_big, Vector2(-w * 0.5 + 10, 33), head, HORIZONTAL_ALIGNMENT_CENTER, w - 20.0, 14, Color("9c2c22"))
		draw_multiline_string(UIKit.font_bold, Vector2(-w * 0.5 + 12, 52), text.substr(dot + 2) if dot > 0 else "", HORIZONTAL_ALIGNMENT_CENTER, w - 24.0, 12, 2, Color("3a2a20"))
		draw_set_transform(Vector2.ZERO)

## .. and the same label on his jacket, until he leaves the room.
class Worn extends Node2D:
	func _process(_d: float) -> void:
		var p: Player = get_parent()
		position = Vector2(-4.0 * p.facing, -27.0 - p.z)
		rotation = clampf(-p.vel.x * 0.003, -0.5, 0.5)
		visible = p.state in ["idle", "walk", "run"]

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "worn_label"):
			return
		draw_line(Vector2(0, -3), Vector2(0, 1), Color("d8c8a0"), 0.9)
		draw_rect(Rect2(-3.6, 0.4, 7.2, 9.2), Color("2a1a18"))
		draw_rect(Rect2(-3, 1, 6, 8), Color("ecdcb0"))
		draw_line(Vector2(-1.8, 4), Vector2(1.8, 4), Color("9c2c22"), 1.0)
		draw_line(Vector2(-1.8, 6.4), Vector2(1.0, 6.4), Color("4a3a30"), 0.8)
