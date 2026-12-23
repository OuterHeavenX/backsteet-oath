extends LineStop
## TELEPHONE (docs/after_hours/3_line.md, 5; 4_story.md 6.7): a telephone on a shelf beside the pump rings, and it is for him. Walking up to
## it picks it up, and so does any button near it. Tess says one thing, then he may choose a record. Nobody fights here. If he walks past,
## or does nothing, it stops ringing after a while and the way is free.
##
## What she says is the story's: ah_tel1 to 8 and 13 once each, in this order, as soon as they are due; after that the small talk of POOL
## by turns, for ever. The book line_ever.tel = {"said": [ids], "n": how often small talk}.

const SPOT := 162.0                  # s of the telephone: the free wall between the pump and the shield
const FOOT := 188.0                  # y of the shelf it stands on
const FIRST := [["ah_tel1", ""], ["ah_tel2", ""], ["ah_tel3", ""], ["ah_tel4", ""], ["ah_tel5", ""], ["ah_tel6", "sx_hatch"],
	["ah_tel7", "sx_sea_open"], ["ah_tel8", "sx_day"], ["ah_tel13", "ah:drum>=8"]]
const POOL := ["ah_tel9", "ah_tel10", "sx_phone_4", "ah_tel11", "sx_phone_5", "ah_tel12", "sx_phone_7"]
const BELL := Vector2(0, FOOT - 241.0)      # where the ringing comes from
const RINGS := 130                   # ticks from one ring to the next
const GIVES_UP := 1560               # it has rung twelve times

var phone: Phone = null
var ring: CombatMarks.Zone = null
var _picked := false
var _from := 0

func setup() -> void:
	phone = hang(room, ox + SPOT)
	ring = CombatMarks.Zone.new()
	ring.position = at(SPOT, 236.0)
	ring.look(CombatMarks.USE_COL, 26.0, 10.0, 0.5)
	ring.z_index = -14
	room.add_child(ring)
	room.offer("phone", "ANSWER", "Answer the telephone", at(SPOT, 236.0), func(): _picked = true, Vector2(70, 60))
	_from = nico.tickc

## The telephone belongs to the wall: the bore has it from the first look (landing.gd), and it stays when the stop is over.
static func hang(r: Node, x: float) -> Phone:
	for c in r.world_node.get_children():
		if c is Phone and absf(c.position.x - x) < 1.0:
			return c
	var p := Phone.new()
	p.position = Vector2(x, 215.0)
	r.world_node.add_child(p)
	return p

func play() -> Dictionary:
	var t := [0]
	await until(func(): return _ringing(t), GIVES_UP)
	if not alive():
		return {}
	room.withdraw("phone")
	if is_instance_valid(ring):
		ring.queue_free()
	phone.rings = 0
	room.call_from(phone.position + BELL, "")
	if not _picked:
		Audio.sfx("phone_click", -8.0)
		return {"coins": 0}
	return {"coins": 0} if await _answer() and alive() else {}

## True as soon as he has it at his ear, or has gone past.
func _ringing(t: Array) -> bool:
	if t[0] % RINGS == 0:
		Audio.sfx("phone_ring", -2.0 if absf(s_of(nico) - SPOT) < 260.0 else -8.0)
		phone.rings = 62
		room.call_from(phone.position + BELL, "RRRING!", 1.0)
	t[0] += 1
	var off := absf(s_of(nico) - SPOT)
	if off < 90.0 and maxi(int(nico.last_press.punch), int(nico.last_press.kick)) > _from or off < 90.0 and nico.is_airborne() or off < 24.0:
		_picked = true
	return _picked or s_of(nico) < 34.0

func _answer() -> bool:
	nico.set_calm({"speed": 0.0, "act": false})
	nico.vel = Vector2.ZERO
	await until(func(): return not nico.is_airborne() and nico.state in ["idle", "walk", "run"], 90)
	if not alive() or not await part.walk(room, nico, at(SPOT - 25.0, 224.0), 130.0) or not alive():
		return false
	Audio.sfx("phone_click")
	phone.lifted = true
	nico.facing = 1
	nico.set_calm({"speed": 0.0, "pose": "phone", "act": false})
	if not await _tess() or not alive():
		return false
	await line.records.choose("phone")
	if not alive():
		return false
	phone.lifted = false
	Audio.sfx("phone_click", -4.0)
	nico.set_calm({})
	return true

func _tess() -> bool:
	var id := next_words()
	if Content.captions.has(id):
		await line.world.say_lines([[Content.captions[id][0][0], "neutral", Content.captions[id][0][1]]])
		return part.valid(room)
	return await part.say(room, id)

## The next thing she says; it counts as said.
func next_words() -> String:
	var ever: Dictionary = line.book("line_ever")
	var tel: Dictionary = ever.get("tel", {"said": [], "n": 0})
	ever["tel"] = tel
	for row in FIRST:
		if not row[0] in tel.said and GameState.check(row[1]):
			tel.said.append(row[0])
			return row[0]
	var id: String = POOL[int(tel.n) % POOL.size()]
	tel.n = int(tel.n) + 1
	return "ah_tel9_wed" if id == "ah_tel9" and GameState.check("ah:wed") else id

func clear() -> void:
	room.withdraw("phone")
	if is_instance_valid(ring):
		ring.queue_free()
	if is_instance_valid(phone):
		phone.rings = 0
		phone.lifted = false
	if nico != null and nico.calm.has("act"):
		nico.set_calm({})

## A small shelf on the wall and the telephone on it. `rings` = so many ticks more it shakes, `lifted` = the receiver is at his ear.
class Phone extends Node2D:
	var rings := 0:
		set(v):
			rings = v
			queue_redraw()
	var lifted := false:
		set(v):
			lifted = v
			queue_redraw()

	func _physics_process(_d: float) -> void:
		if rings > 0:
			rings -= 1

	func _draw() -> void:
		var y := FOOT - 215.0
		var now := 3 if lifted else (1 + rings / 3 % 2 if rings > 0 else 0)
		if SpriteLib.draw_thing(self, "line_phone", now, Vector2(0, y + 13)):
			return
		draw_rect(Rect2(-28, y, 56, 5), Color("1a1226"))
		draw_rect(Rect2(-27, y + 1, 54, 3), Color("8a5a34"))
		for x in [-20.0, 20.0]:
			draw_line(Vector2(x, y + 4), Vector2(x * 0.7, y + 13), Color("c9a24a"), 2.0, true)
		var hop := -1.0 if rings > 0 and rings % 6 < 3 else 0.0
		if not SpriteLib.draw_thing(self, "desk_phone", now, Vector2(0, y + hop)):
			draw_rect(Rect2(-14, y - 16 + hop, 28, 16), Color("20242c"))
