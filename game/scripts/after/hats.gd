extends AfterPart
## Where the eight men in hats stand afterwards (call_hat.gd is the call): each under his lamp, by day and at night, without the hat. He has
## three things to say, in turn, and once in every show he does something for Nico. The admiral gives his dollars back, one for every
## crossing; the number on his tin gets smaller. Four ducks have a table on Mr. Lisle's pond.
##
##   After.parts.hats.keeps("canal_market")        is he there already?
##
## Book (that of the calls): hats {id: how often he has been spoken to}, service {place: the show he has done his service in}, tin.

const TIN := 4000
const MIDDLE := 960.0                # of the footbridge
const POND := Rect2(1312, 203, 86, 5)

var _visit := 0                      # dollars of this visit
var _side := 0
var _here := ""

func root() -> String:
	return "calls"

func _map(key: String) -> Dictionary:
	if not book().get(key) is Dictionary:
		book()[key] = {}
	return book()[key]

func row_of(place: String) -> Dictionary:
	for h in own().get("hats", []):
		if h.place == place:
			return h
	return {}

func keeps(place: String) -> bool:
	var h := row_of(place)
	return not h.is_empty() and int(_map("best").get(h.id, [0, 0])[0]) > 0

func lamp_of(place: String) -> Array:
	return After.lamps.lamp("nc_%s_3" % place).get("in", ["", 0]) if After.lamps != null else ["", 0]

## Not while he is out there with his hat on.
func enter(room: Node) -> void:
	_visit = 0
	_side = 0
	_here = ""
	if not GameState.check("calls_told | act4_done"):      # a story told again: nobody has rung for them yet
		return
	for h in own().get("hats", []):
		var at := lamp_of(h.place)
		if str(at[0]) != room.room_id or not keeps(h.place) or After.job != null and After.job.get("row") is Dictionary and After.job.row.get("id", "") == h.id:
			continue
		var who := str(h.comes[0])
		if room.find_npc(who) != null:
			continue
		_here = h.place
		var x := float(at[1]) + 14.0
		room.spawn_npc(who, str(Content.enemies.bosses[who].sprite), room.clamp_ground(Vector2(x, room.walk_top + 10.0)), {"mode": "idle", "facing": -1})
		match str(h.place):
			"canal_market":
				var tin := Tin.new()
				tin.part = self
				tin.position = Vector2(x + 20.0, room.clamp_ground(Vector2(x, room.walk_top)).y + 3.0)
				room.world_node.add_child(tin)
			"uptown":
				var d := Ducks.new()
				d.room = room
				d.position = POND.position
				room.world_node.add_child(d)

# ---------------------------------------------------------------- what he does for him
func talk_nc_norbert(room, npc) -> bool: return await _talk(room, npc, "old_quarter")
func talk_nc_crisp(room, npc) -> bool: return await _talk(room, npc, "canal_market")
func talk_nc_olsen(room, npc) -> bool: return await _talk(room, npc, "ironworks")
func talk_nc_encore(room, npc) -> bool: return await _talk(room, npc, "neon_mile")
func talk_nc_norris(room, npc) -> bool: return await _talk(room, npc, "underline")
func talk_nc_binns(room, npc) -> bool: return await _talk(room, npc, "floodgate")
func talk_nc_reggie(room, npc) -> bool: return await _talk(room, npc, "boardwalk")
func talk_nc_lisle(room, npc) -> bool: return await _talk(room, npc, "uptown")

## The first of his lines belongs to the service; the other two take turns when he has done it.
func _talk(room, _npc, place: String) -> bool:
	var later: Array = row_of(place).get("later", [])
	if later.size() < 3:
		return false
	var id := str(row_of(place).id)
	var fresh: bool = int(_map("service").get(place, -1)) != int(book().get("shows", 0))
	if fresh:
		_map("service")[place] = int(book().get("shows", 0))
		await world.say_lines([later[0]])
		if valid(room):
			_serve(room, place)
	else:
		var k := int(_map("hats").get(id, 0))
		_map("hats")[id] = k + 1
		await world.say_lines([later[1 + k % 2]])
	return true

func _serve(room, place: String) -> void:
	var over: Vector2 = room.player.position + Vector2(0, -58)
	match place:
		"old_quarter": _food(room, 0.25)
		"neon_mile": _food(room, 0.15)
		"floodgate": _food(room, 0.40)
		"ironworks":
			After.parts.calls.gift("xp", 1)
			Audio.sfx("stamp")
			toast("hat got card")
		"underline":
			After.parts.calls.gift("candle", 1)
			Audio.sfx("pickup")
			toast("hat got candle")
		"boardwalk":
			Pay.add_tickets(1)
			Audio.sfx("ticket_punch")
			room.float_text(over, short("hat got ticket"), UIKit.MUSTARD)
		"uptown":
			After.parts.calls.board.shuffle()
			Audio.sfx("page_turn")
			toast("hat got lines")
	if world and After.job == null:
		save()

func _food(room, share: float) -> void:
	var p: Player = room.player
	var was := p.hp
	p.hp = mini(GameState.max_hp(), p.hp + int(ceil(GameState.max_hp() * share)))
	GameState.hp = p.hp
	Audio.sfx("drink" if share < 0.2 else "eat")
	Audio.sfx("heal", -6.0)
	room.float_text(p.position + Vector2(0, -58), "+%d" % (p.hp - was), Color(0.55, 0.95, 0.55))

# ---------------------------------------------------------------- the admiral's tin
func left() -> int:
	return int(book().get("tin", TIN))

## Every crossing brings a dollar back, ten in one visit.
func _physics_process(_d: float) -> void:
	if _here != "canal_market" or After.job != null or world == null or not is_instance_valid(world) or not valid(world.room):
		return
	var room: Node = world.room
	if room.room_id != "cm_canalwalk" or room.player == null or room.in_scene() or get_tree().paused:
		return
	var side := 1 if room.player.position.x > MIDDLE else -1
	if absf(room.player.position.x - MIDDLE) < 24.0:
		return
	var crossed := _side != 0 and side != _side
	_side = side
	if not crossed or _visit >= 10 or left() <= 0:
		return
	_visit += 1
	book()["tin"] = left() - 1
	GameState.add_cash(1)
	Audio.sfx("coin", -4.0)
	room.float_text(room.player.position + Vector2(0, -52), short("hat dollar back"), Color(0.98, 0.86, 0.40))
	if left() == TIN - 100:
		var him: NPC = room.find_npc("nc_crisp")
		if him != null:
			make_room(room, him)
			room.call_out(him, short("hat hundred"), reading(short("hat hundred")))

## His tin, and how many crossings are still in it. It belongs to the street like he does, not to a job.
class Tin extends Node2D:
	var part: Node
	var _was := -1

	func _physics_process(_d: float) -> void:
		if part.left() != _was:
			_was = part.left()
			queue_redraw()

	func _draw() -> void:
		if not SpriteLib.draw_thing(self, "tin_dollar"):
			draw_rect(Rect2(-9, -17, 18, 18), Color("1a1226"))
			draw_rect(Rect2(-8, -16, 16, 16), Color("9aa8b0"))
			draw_rect(Rect2(-8, -16, 16, 3), Color("c8d4d8"))
		var t := "%d,%03d" % [_was / 1000, _was % 1000] if _was >= 1000 else str(_was)
		draw_string_outline(UIKit.font_num, Vector2(-20, -21), t, HORIZONTAL_ALIGNMENT_CENTER, 40, 8, 3, Color("1a1226"))
		draw_string(UIKit.font_num, Vector2(-20, -21), t, HORIZONTAL_ALIGNMENT_CENTER, 40, 8, Color("f7ecd0"))

## A party of four. They had not called ahead.
class Ducks extends Node2D:
	var room: Node
	var x := 40.0
	var way := 1.0
	var _t := 0
	var _turned := 0

	func _physics_process(_d: float) -> void:
		if not is_instance_valid(room) or get_tree().paused:
			return
		_t += 1
		_turned = maxi(0, _turned - 1)
		x += way * 0.1
		var p: Player = room.player
		var near: bool = p != null and absf(p.position.x - (position.x + x)) < 70.0 and signf(p.position.x - (position.x + x)) == way
		if x < 6.0 and way < 0.0 or x > POND.size.x - 6.0 and way > 0.0 or near and _turned == 0 and x > 8.0 and x < POND.size.x - 8.0:
			way = -way
			_turned = 240
		if _t % 4 == 0:
			queue_redraw()

	func _draw() -> void:
		for i in 4:
			var size := 1.0 if i == 0 else 0.62
			var at := Vector2(clampf(x - way * (0.0 if i == 0 else 9.0 + i * 8.0), 0.0, POND.size.x), 2.0 + sin(_t * 0.05 + i) * 0.7)
			draw_set_transform(at, 0.0, Vector2(way * size, size))
			if SpriteLib.has_thing("duck_walk"):
				SpriteLib.draw_thing(self, "duck_walk", _t / 10 + i)
				continue
			draw_circle(Vector2(0, -4), 5.4, Color("1a1226"), true, -1.0, true)
			draw_circle(Vector2(0, -4), 4.6, Color("f4efe0"), true, -1.0, true)
			draw_circle(Vector2(5, -9), 3.6, Color("1a1226"), true, -1.0, true)
			draw_circle(Vector2(5, -9), 2.9, Color("f4efe0"), true, -1.0, true)
			draw_line(Vector2(7.5, -8.6), Vector2(11, -8), Color("e89030"), 2.0, true)
		draw_set_transform(Vector2.ZERO)
