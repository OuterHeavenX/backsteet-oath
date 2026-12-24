extends AfterPart
## WHAT GOES ON MEANWHILE (docs/AFTER_HOURS.md, The story): every scene and every conversation of the evenings that is not a call, a
## bout or a ride. Data and words: data/after/story.json; the staging of every scene: docs/after_hours/4_story.md. This file has the
## beginnings, the moments at the booth, twenty-five, fifty and seventy-five lamps and what people say; callers.gd has the drummer and
## the stationmaster; opening.gd the letters, Opening Day, the roof and the wedding. All three write into one book, GameState.after.story.
##
## A scene is a function of its name, `func ah_list(room)`. Which one is due stands in own.due, [scene, room, condition], asked from the
## top; one scene at most in a visit. A scene sets its flag or its place in the book BEFORE its first box, so nobody who skips it or
## closes the game loses more than the words.
##
##   After.parts.story.due("int_records")          the scene that is due there now, "" = none
##   await After.parts.story.ah_visit(room)        plays it (the event of every room; NEXT CALL asks for it directly)
##   await After.parts.story.after_bout(room)      after every main event and every open ring, before the lights go up
##   After.parts.story.booth()                     the room she broadcasts from: the shop, or the roof in the middle of the story
##   After.parts.story.line3()                     the wordless card: the scene behind it, "" = nobody is on the line

const LETTERS := 12

# ---------------------------------------------------------------- what is due
## Nothing begins while somebody fights, runs or leads somebody by the hand.
func quiet(room) -> bool:
	return valid(room) and not GameState.quiet_streets() and not room.combat_active() and not Story.ladder_active and not Story.sparring \
		and not GameState.stage in ["a4_tell", "a4_date", "a4_sunrise"] and not Courier.active() and After.company(room) == null

func due(room_id: String) -> String:
	return _first(own().get("due", []).filter(func(row): return _place(row) == room_id and _may(str(row[0]), str(row[1]))), 2)

## While she sits on the roof the moments of the shop are due up there; the telephone still rings downstairs.
func _place(row: Array) -> String:
	return booth() if row[1] == "int_records" and row[0] != "ah_calls" else str(row[1])

func line3() -> String:
	return _first(own().get("line3", []), 1)

func _first(rows: Array, at: int) -> String:
	for row in rows:
		if After.wants(str(row[0])) and GameState.check(str(row[at])):
			return str(row[0])
	return ""

## Every visit to a room of the list, once he is in it. True = something was played.
func ah_visit(room) -> bool:
	_visits(room)
	if not quiet(room) or (After.job != null and After.job != After.parts.get("calls")):
		return false
	if room.get_meta("ah_stage", GameState.stage) != GameState.stage:
		return false                         # the story itself has just moved on in here (the raid is over): not a word until he comes in again
	if room.get_meta("ah_words", false):       # Dot has a word with him first; then he gets a moment for himself
		room.set_meta("ah_words", false)
		await until(room, func(): return has("postgame_welcomed") and not world.dialogue_active() and not Story.busy, 60.0)
		if not await wait(room, 2.0) or not quiet(room) or Story.busy or world.dialogue_active():
			return false
	var id := due(str(room.room_id))
	if id == "":
		_in_passing(room)
		return false
	return await After.on_event(room, id)

func after_bout(room) -> bool:
	var id := _first(own().get("after_bout", []), 1)
	return id != "" and await After.on_event(room, id)

# ---------------------------------------------------------------- what counts by itself
## So many visits, so many calls since something: conditions like ah:home>=4 wait for them. (On the way to the next call the room itself
## and calls.gd both ask in the same visit.)
func _visits(room) -> void:
	if room.has_meta("ah_counted"):
		return
	room.set_meta("ah_counted", true)
	for row in [["int_records", "home"], ["int_diner", "opened"]]:
		if room.room_id == row[0] and int(book().get(row[1], 0)) > 0:
			book()[row[1]] = int(book()[row[1]]) + 1

func _ready() -> void:
	var calls: Node = After.parts.get("calls")            # both stand before this one in After.PARTS
	if calls != null:
		calls.ended.connect(func(_won): _count_calls())
	if After.lamps != null:
		After.lamps.lit.connect(_one_more)

func _count_calls() -> void:
	for row in [[4, "since4"], [8, "since8"]]:
		if int(book().get("drum", 0)) >= row[0]:
			book()[row[1]] = int(book().get(row[1], 0)) + 1

## Letters: `found` and `given` are twelve bits each.
func letter(key: String, no: int) -> bool:
	return int(book().get(key, 0)) & (1 << (no - 1)) != 0

func set_letter(key: String, no: int) -> void:
	book()[key] = int(book().get(key, 0)) | (1 << (no - 1))

## The first letter that nobody has found yet, 0 = all are found. The twelfth is found when eleven are delivered (opening.gd).
func next_letter() -> int:
	for i in range(1, LETTERS):
		if not letter("found", i):
			return i
	return 0

## The way to a letter's lamp (the map asks here, see lamps.gd): opening.gd knows whose letter it is.
func lamp_way(l: Dictionary) -> Dictionary:
	var letters: Node = After.parts.get("opening")
	return letters.letter_way(l) if letters != null and letters.has_method("letter_way") else {}

# ---------------------------------------------------------------- words
func objective() -> String:
	for row in own().get("objectives", []):
		if GameState.check(str(row[0])):
			return _said(row)
	return ""

## A row with "her" in it needs Tess in the shop. While she is out with him to fetch Walter it says that this comes first.
func _said(row: Array) -> String:
	return short("ah_walter_%d" % (Quests.step("harold3") + 1)) if _she_is_out(row) else str(row[1])

func _she_is_out(row: Array) -> bool:
	return row.size() > 2 and Quests.is_active("harold3")

## The way to a lamp whose game is not open yet: the words of the next step that has `want` in its condition, and the bus there.
func step_way(want: String, to: Array) -> Dictionary:
	for row in own().get("objectives", []):
		if want in str(row[0]) and GameState.check(str(row[0])):
			if _she_is_out(row):
				to = After.lamps.own().steps.harold3[clampi(Quests.step("harold3"), 0, 1)]
			return {"text": After.lamps.by_bus(), "do": After.lamps.bus.bind(str(to[0]), int(to[1])), "says": _said(row)}
	return {}

func fill(text: String) -> String:
	var t := int(book().get("told_drum", 0))
	var n: int = After.lamps.count() if After.lamps != null else 0
	return text.replace("{told_drum}", "%d:%02d" % [t / 60, t % 60]).replace("{lamps}", _number(n, text.begins_with("{lamps}"))).replace("{lamps_less}", _number(maxi(n - 1, 0), text.begins_with("{lamps_less}")))

## People count in words: twenty-five. `first` = it begins the sentence.
static func _number(n: int, first: bool) -> String:
	const ONES := ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
		"seventeen", "eighteen", "nineteen"]
	const TENS := ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
	var res: String = "a hundred" if n >= 100 else (ONES[n] if n < 20 else TENS[n / 10] + ("-" + ONES[n % 10] if n % 10 > 0 else ""))
	return res.left(1).to_upper() + res.substr(1) if first else res

# ---------------------------------------------------------------- where she is
const BOOTH := Vector2(196, 238)         # before the pane of the booth; he stands in its door
const DOOR := Vector2(250, 240)
const COUNTER := Vector2(382, 254)
const UPSTAIRS := Vector2(318, 266)      # on the roof, as long as she broadcasts from there
const ARMCHAIR := Vector2(500, 222)
const STAIRS := Vector2(588, 170)        # a voice from the apartment
const AWAY := "stage==tess_raid | stage==a4_west | stage==a4_pier | stage==a4_tower | stage==a4_fair | stage==a4_date | stage==a4_sunrise | quest:harold3"
const CLOSE := 1.6                       # how near the camera comes when two people talk ..
const LEVEL := 212.0                     # .. and the height it looks at: heads above, the text box below them

func upstairs() -> bool:
	return GameState.check(Story.TESS_ON_ROOF)

## The room she has her microphone in: a moment between two songs plays there (calls.gd asks on the way to the next call).
func booth() -> String:
	return "oq_roof" if upstairs() else "int_records"

## What a row of own.due needs besides its condition: her, and that he comes back from something.
func _may(id: String, at: String) -> bool:
	if id == "ah_calls":
		return not GameState.stage in CallBoard.AWAY and (upstairs() or not GameState.check(AWAY))
	if at in ["int_records", "oq_roof"] and GameState.check(AWAY):
		return false
	if id.begins_with("ah_off") and id != "ah_off10" and After.parts.opening.note_hangs():
		return false                         # she sits on the roof already and has left a note: only her rehearsal comes before that
	return not id.begins_with("ah_off") or int(book().get("off_at", -1)) != _deeds()

## Grows with whatever he does in the evenings: two moments off the air never follow each other through the door.
func _deeds() -> int:
	return int(book("calls").get("won", 0)) + int(GameState.after.get("line_ever", {}).get("services", 0)) + (After.lamps.count() if After.lamps != null else 0)

# ---------------------------------------------------------------- what stays in the rooms, and small things that happen by themselves
func enter(room: Node) -> void:
	_tick = 0
	room.set_meta("ah_stage", GameState.stage)
	_bits.clear()
	if int(book().get("list", 0)) > 0 and not has("act4_done"):
		book()["again"] = 1                  # a new story has begun: Eli will have to find his list once more
	_tent_opens()
	match str(room.room_id):
		"int_records":
			if has("calls_told") and GameState.check("gate:calls"):
				room.vis.show_state("on_air", true)
			if int(book().get("bandage", 0)) > 0 and After.job == null:
				book()["bandage"] = int(book().bandage) - 1
				_bandage(room)
			_furnish(room)
			if After.job == null and _calls_up():
				gone(room, "tess")               # she is on the roof already
		"int_diner":
			room.set_meta("ah_words", GameState.check("act4_done & !postgame_welcomed"))
			if has("act4_done"):
				_curb(room, has("lamp_list"))

func _calls_up() -> bool:
	return due("int_records") == "" and due("oq_roof") == "ah_m25"

var _tick := 0

func _physics_process(_d: float) -> void:
	_tick += 1
	if _tick % 30 != 0 or world == null or not is_instance_valid(world) or not valid(world.room) or After.job != null:
		return
	_tent_opens()
	if _tick % 60 == 0:
		_they_stop_talking(world.room)

## Birdie has everything but a pianist; the day he is out of the elevator the tent is open.
func _tent_opens() -> void:
	if not has("bt_open") and GameState.check("act4_done & ah:tent & quest:harold3=done"):
		flag("bt_open")
		if world != null and world.hud != null:
			world.hud.refresh_objective()

## Since Tess has asked for witnesses: two who stand together and see him coming fall silent. Once in every room.
func _they_stop_talking(room: Node) -> void:
	if not GameState.check("act4_done & ah:m75 & !ah:roof") or not quiet(room) or room.cutscene or Story.busy or world.dialogue_active():
		return
	var told: Array = book().get("hush", [])
	if str(room.room_id) in told:
		return
	var near: Array = room.npcs.filter(func(n): return is_instance_valid(n) and not n.npc_id in ["tess", "biscuit"] and n.mode == "idle" \
		and room.on_screen(n, -20) and absf(n.position.x - room.player.position.x) < 170.0)
	for a in near:
		for b in near:
			if a != b and absf(a.position.x - b.position.x) < 90.0:
				told.append(str(room.room_id))
				book()["hush"] = told
				face_each_other(a, b)
				room.call_out(a, "...", 1.6)
				if await wait(room, 0.35) and is_instance_valid(b):
					room.call_out(b, "...", 1.4)
				return

## Nothing is due in this room: what may still be said when he comes in.
func _in_passing(room: Node) -> void:
	if After.job != null or room.room_id != "int_records":
		return
	if _calls_up():
		if await wait(room, 0.6):
			room.call_from(STAIRS, _words("ah_m25_up"), 5.0)
		return
	var t: NPC = room.find_npc("tess")
	if t == null or int(book().get("off", 0)) < 10:
		return
	if await until(room, func(): return not is_instance_valid(t) or absf(room.player.position.x - t.position.x) < 110.0 and quiet(room) and not Story.busy, 60.0) and is_instance_valid(t):
		var n := int(book().get("small", 0))
		book()["small"] = n + 1
		face(t, 1 if room.player.position.x > t.position.x else -1)
		await bubbles(room, "ah_small%d" % (n % 5 + 1))

func _words(id: String, row: int = 0) -> String:
	return Story.format_text(str(Content.bubbles[id][row][1]))

# ---------------------------------------------------------------- how a scene is made here
var _bits: Array = []            # what a scene has put into the room; it goes with the scene
var _tap := -99                  # the tick of the last press
var _scene := 0                  # counts up when a scene is over: whoever is still walking for it stops, his place is given

func _input(e: InputEvent) -> void:
	if e.is_pressed() and not e.is_echo() and (e is InputEventScreenTouch or e is InputEventMouseButton or e is InputEventKey or e is InputEventJoypadButton or e is InputEventAction):
		_tap = Engine.get_physics_frames()

## A press since `from`; the one that closed the last box does not count.
func _tapped(from: int) -> bool:
	return _tap > from + 10

func _open(room, x: float, zoom: float = CLOSE, level: float = LEVEL) -> void:
	var t: float = world.hud.card_t           # the name of the street does not lie across their faces: it goes, or never comes
	world.hud.card_t = 0.0 if t > 2.2 else minf(t, 0.4)
	open(room)
	_look(room, x, zoom, level)

func _look(room, x: float, zoom: float = CLOSE, level: float = LEVEL) -> void:
	if valid(room):
		room.focus_camera(x, zoom, level)

## Nobody says anything for a moment. A tap ends it. True while the room is there.
func _rest(room, secs: float) -> bool:
	var from := Engine.get_physics_frames()
	await until(room, func(): return _tapped(from), secs)
	return valid(room)

## Somebody walks there while the scene waits, straight and through everything; a tap brings him there at once.
func _go(room, who, to: Vector2, speed: float = 75.0, anim: String = "walk") -> bool:
	if not valid(room) or who == null or not is_instance_valid(who):
		return valid(room)
	var a: Actor = who
	var from := Engine.get_physics_frames()
	var here := _scene
	a.scripted_anim = anim
	while valid(room) and is_instance_valid(a) and here == _scene and a.position.distance_to(to) > speed / 60.0 and not _tapped(from):
		if not get_tree().paused:
			var d := (to - a.position).normalized()
			if absf(d.x) > 0.1:
				a.facing = int(signf(d.x))
			a.position += d * speed / 60.0
		await get_tree().physics_frame
	if is_instance_valid(a) and here == _scene:
		a.position = to
		a.scripted_anim = ""
	return valid(room)

## A conversation in which something is done meanwhile: {number of the box: Callable}. False = SKIP, or the room is gone; then the scene
## goes straight to where everybody stands at its end.
func _talk(room, id: String, cues: Dictionary = {}) -> bool:
	if not valid(room):
		return false
	var box: DialogueBox = world.dialogue
	var turn := func(_notes):
		if valid(room) and cues.has(box.idx):
			(cues[box.idx] as Callable).call()
	box.line_shown.connect(turn)
	await Story._say(id)
	box.line_shown.disconnect(turn)
	return valid(room) and box.idx >= box.lines.size()

## Something a scene draws: `paint` gets the node. opts: add (light), live (drawn anew every tick), on (an actor whose hand it lies in),
## stay (it belongs to the room, not to the scene), late (seconds until it is there).
class Bit extends Node2D:
	var paint: Callable
	var live := false
	var hand: Actor = null
	var t := 0.0
	func _process(d: float) -> void:
		t += d
		if hand != null:
			if not is_instance_valid(hand):
				queue_free()
				return
			var held := hand.scripted_anim.begins_with("hold_")       # also before whoever holds this hand, and she stands a step nearer to us
			var h := hand.hand_point() - Vector2(0, 2.6 if held else 0.0)
			position = hand.position + Vector2(0, 3.0 if held else 0.4)
			scale.x = hand.facing
			set_meta("at", h)
			queue_redraw()
		elif live:
			queue_redraw()
	func at_hand() -> Vector2:
		return get_meta("at", Vector2(10, -28))
	func _draw() -> void:
		paint.call(self)

func _bit(room, at: Vector2, paint: Callable, opts: Dictionary = {}) -> Bit:
	var b := Bit.new()
	b.paint = paint
	b.position = at
	b.live = opts.get("live", false)
	b.hand = opts.get("on")
	if opts.get("add", false):
		b.material = CanvasItemMaterial.new()
		b.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	elif not opts.get("own_light", false):              # a painted thing has its light in it
		b.modulate = room.light_at(Vector2(at.x, maxf(at.y, 220.0)))
	room.world_node.add_child(b)
	if not opts.get("stay", false):
		_bits.append(b)
	return b

func _icon(n: CanvasItem, id: String, at: Vector2, size: float) -> void:
	var tex := SpriteLib.icon(id)
	if tex != null:
		n.draw_texture_rect(tex, Rect2(at - Vector2(size * 0.5, size), Vector2(size, size)), false)

const INK := Color("1c1226")
const PAPER := Color("f2e6c8")

func _paper(n: CanvasItem, at: Vector2, size: Vector2, lines: int = 2) -> void:
	if SpriteLib.has_thing("request_card"):              # to be read from the left also when she looks that way
		n.draw_set_transform(at, 0.0, Vector2(signf((n as Node2D).scale.x), 1.0))
		SpriteLib.draw_thing(n, "request_card", 0 if size.y < 8.0 else (2 if size.y < 10.5 else 3))
		n.draw_set_transform(Vector2.ZERO)
		return
	n.draw_rect(Rect2(at - size * 0.5, size).grow(0.8), INK)
	n.draw_rect(Rect2(at - size * 0.5, size), PAPER)
	for i in lines:
		n.draw_line(at + Vector2(-size.x * 0.32, -size.y * 0.22 + i * 2.2), at + Vector2(size.x * (0.32 - 0.12 * i), -size.y * 0.22 + i * 2.2), Color("6a5a78"), 0.7)

## The scene is over: nobody walks on for it, and what it brought along goes.
func _done() -> void:
	_scene += 1
	_drop_bits()

func _drop_bits() -> void:
	for b in _bits:
		if is_instance_valid(b):
			b.queue_free()
	_bits.clear()

## Tess stands there and is nobody's shopkeeper for a while.
func _tess(room, at: Vector2, look: int) -> NPC:
	var t := person(room, "tess", at, {"facing": look})
	t.mode = "idle"
	t.rest_pose = ""
	t.scripted_anim = ""
	return t

## Where she is when the scene is over: at her lights, or behind the counter.
func _tess_stays(room, at: Vector2) -> void:
	var t: NPC = room.find_npc("tess")
	if t == null:
		return
	t.position = at
	t.home = at
	t.talkable = true
	t.scripted_anim = ""
	t.mode = "behind_counter" if at == COUNTER else "idle"
	t.rest_pose = "lean_on" if at == COUNTER else "headphones"
	t.facing = 1 if at == UPSTAIRS else -1

# ---------------------------------------------------------------- 1. how it begins
## Tess has three lines blinking and two hands. The first call starts out of it by itself. It belongs to the main story: New Game+ tells
## it again, and then the board opens instead (calls.gd, first_call).
func ah_calls(room) -> void:
	flag("calls_told")
	save()
	_open(room, 230.0)
	var p: Player = room.player
	var up := upstairs() or room.find_npc("tess") == null
	_bit(room, BOOTH + Vector2(0, -8), _blinking.bind(1 if up else 3), {"add": true, "live": true})
	if up:
		_bit(room, Vector2(424, 263), func(n): _radio(n, Vector2(0, -27)))
		_ring(room)
		if await _rest(room, 0.5):
			room.call_from(STAIRS, _words("ah_calls_up"), 4.0)
			await _rest(room, 1.6)
		await _go(room, p, DOOR + Vector2(-26, 0), 95.0)
		if valid(room):
			_ringing = false
			Audio.sfx("phone_click")
			room.act(p, "phone", -1)
		await _talk(room, "ah_calls_ring", {3: func(): _echo(room), 5: func(): room.act(p, "phone", 1)})
	else:
		var t := _tess(room, BOOTH, -1)
		room.act(t, "headphones", -1)
		await _go(room, p, DOOR, 95.0)
		if valid(room):
			face(p, -1)
		await _talk(room, "ah_calls_booth", {0: func(): room.act(t, "", 1), 1: func(): room.act(t, "headphones", -1), 2: func(): room.act(t, "", 1),
			4: func(): room.act(t, "headphones", 1)})
	_ringing = false
	_done()
	if not valid(room):
		return
	room.vis.show_state("on_air", true)
	if not up:
		_tess_stays(room, BOOTH)
	close(room)
	After.parts.calls.first_call()

var _ringing := false

func _ring(room) -> void:
	_ringing = true
	while valid(room) and _ringing:
		Audio.sfx("phone_ring", -4.0, 0.0)
		await wait(room, 1.5)

## The lines behind the pane: small lights, one after the other.
func _blinking(n: Bit, lines: int) -> void:
	for i in lines:
		if fmod(n.t + i * 0.23, 0.9) < 0.5:
			var at := Vector2(12 - i * 8, -52)
			n.draw_circle(at, 5.0, Color(1.0, 0.45, 0.2, 0.22))
			n.draw_circle(at, 1.8, Color(1.0, 0.75, 0.4, 0.95))

func _radio(n: CanvasItem, at: Vector2) -> void:
	if SpriteLib.draw_thing(n, "haul_radio", 0, at):
		return
	n.draw_line(at + Vector2(7, -12), at + Vector2(13, -24), INK, 1.4)
	n.draw_rect(Rect2(at + Vector2(-10, -13), Vector2(20, 13)).grow(1.0), INK)
	n.draw_rect(Rect2(at + Vector2(-10, -13), Vector2(20, 13)), Color("b0483c"))
	n.draw_circle(at + Vector2(-4, -6), 4.0, Color("2c2030"))
	n.draw_rect(Rect2(at + Vector2(2, -10), Vector2(6, 3)), Color("ffd890"))

## He hears himself, half a second late, out of the radio on the counter.
func _echo(room) -> void:
	room.act(room.player, "phone", 1)
	if await wait(room, 0.9):
		Audio.sfx("radio_static", -12.0)
		room.call_from(Vector2(424, 222), str(Content.lines("ah_calls_ring")[3][2]), 1.6)

## Eli has read Greyline's mail. One lamp goes on outside the window, and then the map shows all of them.
const FILES := Vector2(58, 250)          # the bench of the booth that looks into the room
func ah_list(room) -> void:
	book()["list"] = 1
	book().erase("again")
	flag("lamp_list")
	GameState.give_key("lamp_list")
	Story._note("ah_lamps")
	_new_list = true
	After.lamps.told(After.lamps.look())
	for m in After.lamps.own().get("milestones", []):      # the first map shows everything he has earned: no second one for the round number
		if After.lamps.count() >= int(m):
			flag("lamp_seen_%d" % int(m))
	_new_list = false
	save()
	_open(room, 156.0, 1.35, 201.0)
	_curb(room, false)
	var p: Player = room.player
	var eli := person(room, "eli", FILES, {"facing": 1})
	var mara := person(room, "mara", Vector2(136, 258), {"facing": -1})
	var dot: NPC = room.find_npc("dot")
	room.act(eli, "sit", 1)
	_bit(room, Vector2(80, 253), func(n):
		if SpriteLib.draw_thing(n, "gray_files", 0, Vector2(-2, -22)):
			return
		for i in 4:
			n.draw_rect(Rect2(-13 + (i % 2) * 2, -25 - i * 3, 22, 3).grow(0.6), INK)
			n.draw_rect(Rect2(-13 + (i % 2) * 2, -25 - i * 3, 22, 3), Color("8d93a0").darkened(0.08 * (i % 2))), {"own_light": true})
	await _go(room, p, Vector2(184, 270), 95.0)
	face(p, -1)
	var on: bool = await _talk(room, "ah_list_1", {3: func(): face(mara, 1), 4: func(): room.act(eli, "sit", 1), 5: func(): face(p, 1); face(mara, 1)})
	if on:
		await _go(room, dot, Vector2(300, 252), 110.0)
		await _go(room, dot, Vector2(222, 262), 110.0)
		if valid(room):
			face(p, 1)
			room.act(dot, "write", -1)
			Audio.sfx("paper", -6.0)
		await _rest(room, 1.3)
	if valid(room) and on:
		room.act(dot, "stand", -1)
		var lamp := _curb(room, true)
		lamp.set_meta("came", 0.0)               # it buzzes, it blinks twice, it stays
		Audio.sfx("lamp_on", -3.0, 0.0)
		face(p, -1)
		face(mara, -1)
		await _rest(room, 1.7)
		on = await _talk(room, "ah_list_2", {1: func(): face(p, 1)})
	if not valid(room):
		return
	_curb(room, true)
	var map := LampMenu.new()
	map.first = true
	world.push_menu(map)
	await map.closed
	if valid(room):
		var id := "ah_list_3" + ("" if GameState.check("quest:train4=done") else "_no9") + ("" if has("calls_told") else "_new")
		face(p, 1)
		if on:
			await _talk(room, id, {2: func(): room.act(eli, "sit", 1); face(p, -1), 3: func(): face(p, 1)})
		if valid(room):
			_done()
			_stands(eli, Vector2(150, 262), 1)
			_stands(mara, Vector2(200, 270), -1)
			_stands(dot, Vector2(380, 246), 1)
			face(p, 1)
			close(room)
			world.hud.refresh_objective()

## After a second ending: the list has not moved.
func ah_list_again(room) -> void:
	book().erase("again")
	_his_again()
	save()
	_open(room, 156.0, 1.35, 201.0)
	var eli: NPC = person(room, "eli", Vector2(150, 262), {"facing": 1})
	_bit(room, eli.position, func(n): _icon(n, "manifest", n.at_hand() + Vector2(3, 6), 14.0), {"on": eli})
	await _go(room, room.player, Vector2(198, 268), 95.0)
	face(room.player, -1)
	await _talk(room, "ah_list_again")
	if not valid(room):
		return
	_done()
	close(room)
	await After.lamps.open_map()

## A new story began with an empty bag and an empty notebook. What the evenings had put into them is his again with the list: a ticket that
## still has to be delivered, the letters, the brass key, and what he has written down about it.
func _his_again() -> void:
	for row in [["lamp_list", "ah:list"], ["mailbag", "ah:found"], ["ticket_one", "ah:arthur>=2"], ["white_bottle", "ah:l5b & !ah_letter_5"], ["lamp_key", "ah:m50"]]:
		if GameState.check(row[1]) and not GameState.has_key(row[0]):
			GameState.give_key(row[0])
	for row in [["ah_lamps", "ah:list"], ["ah_line", "ah:card"], ["ah_ticket", "ah:arthur>=2"], ["ah_drummer", "ah:drum>=6"], ["ah_open", "ah:opened"], ["ah_roof", "ah:roof"]]:
		if GameState.check(row[1]):
			GameState.add_note(row[0])

var _new_list := false

## A lamp has come on since the list: the roof waits for that one (ah:fresh).
func _one_more(_id: String) -> void:
	if int(book().get("list", 0)) > 0 and not _new_list:
		book()["fresh"] = 1

func _stands(n, at: Vector2, look: int) -> void:
	if n != null and is_instance_valid(n):
		n.position = at
		n.scripted_anim = ""
		n.facing = look

## The street lamp at the curb, seen through the diner's window; when it burns its light lies on the floor.
func _curb(room, on: bool) -> Bit:
	for c in room.world_node.get_children():
		if c is Bit and c.has_meta("curb"):
			c.free()
	var b := _bit(room, Vector2(131, 149), _draw_curb.bind(on), {"live": on, "stay": true})
	b.modulate = Color.WHITE
	b.set_meta("curb", true)
	if on:
		var f := _bit(room, Vector2(131, 200), func(n):
			var k := _strikes(b)
			for i in 9:                                 # soft: no ring to be seen
				n.draw_circle(Vector2(1, -98), 20.0 - i * 2.1, Color(1.0, 0.74, 0.38, 0.075 * k))
			n.draw_colored_polygon(PackedVector2Array([Vector2(-60, 34), Vector2(24, 34), Vector2(70, 128), Vector2(-46, 128)]), Color(1.0, 0.66, 0.30, 0.13 * k))
			n.draw_colored_polygon(PackedVector2Array([Vector2(-44, 40), Vector2(12, 40), Vector2(46, 112), Vector2(-30, 112)]), Color(1.0, 0.70, 0.34, 0.10 * k)),
			{"add": true, "live": true, "stay": true})
		f.set_meta("curb", true)
	return b

## 0 to 1: a lamp that has just been switched on (meta "came") blinks twice before it stays.
func _strikes(b) -> float:
	if not is_instance_valid(b) or not b.has_meta("came"):
		return 1.0
	var s: float = b.t
	return 0.85 if s < 0.12 else (0.05 if s < 0.40 else (0.9 if s < 0.52 else (0.1 if s < 0.90 else 1.0)))

func _draw_curb(n: Bit, on: bool) -> void:
	if SpriteLib.draw_thing(n, "curb_lamp", 1 if on and _strikes(n) >= 0.5 else 0):
		return
	n.draw_line(Vector2(0, 0), Vector2(0, -45), Color("241a30"), 2.2)
	n.draw_line(Vector2(0, -45), Vector2(3, -48), Color("241a30"), 1.8)
	n.draw_rect(Rect2(-3.5, -51, 9, 4), Color("241a30"))
	var k := _strikes(n) if on else 0.0
	n.draw_rect(Rect2(-2.5, -47, 7, 3), Color("4a4458").lerp(Color("fff0c0"), k))

## Birdie has found something in the loft. She has one end of it, he has the other, and it has about nine.
func bt_find(room) -> void:
	if GameState.check("ah:list & !ah:tent") and quiet(room):
		await ah_tent(room)

func talk_birdie(room, _npc) -> bool:
	if room.room_id != "bw_carousel" or not GameState.check("act4_done & ah:list & !bt_open"):
		return false
	if int(book().get("tent", 0)) == 0:
		await ah_tent(room)
	else:
		await say(room, "ah_tent_walter")
	return true

func ah_tent(room) -> void:
	book()["tent"] = 1
	_tent_opens()
	save()
	_open(room, 985.0, 1.45, 205.0)
	var p: Player = room.player
	var b := person(room, "birdie", Vector2(1010, 250), {"facing": -1})
	room.act(b, "hold", -1)
	var tent := _bit(room, Vector2(1010, 249.0), Callable(), {"live": true, "own_light": true})
	var held := [false]
	tent.paint = func(n): _canvas(n, b, p if held[0] else null)
	await _go(room, p, Vector2(944, 250), 95.0)
	if valid(room):
		face(p, 1)
	var pulled := func():
		held[0] = true
		room.act(p, "carry", 1)
		Audio.sfx("cloth", -4.0)
		await _go(room, p, Vector2(956, 250), 90.0, "carry_walk")      # it is heavier than he thought, and it moves
		if valid(room):
			room.act(p, "carry", 1)
	var on: bool = await _talk(room, "ah_tent", {1: pulled, 4: func(): Audio.sfx("cloth", -8.0)})
	if not valid(room):
		return
	held[0] = true
	if has("bt_open"):
		if on:
			b.scripted_anim = "carry_walk"
			_go(room, b, Vector2(1086, 250), 80.0, "carry_walk")
			await _go(room, p, Vector2(1030, 250), 80.0, "carry_walk")
		if not valid(room):
			return
		close(room)
		await world.change_room("bw_bigtop", "x:1090", true)      # they have put it up; bigtop.gd goes on from there
		if valid(room):                                           # it has not arrived yet, and he would rather wait outside
			_done()
			_stands(b, Vector2(1010, 238), -1)
		return
	if on:
		await _rest(room, 0.3)
	if valid(room):
		_done()
		p.scripted_anim = ""
		_stands(b, Vector2(1010, 238), -1)
		await _talk(room, "ah_tent_walter")
	if valid(room):
		close(room)
		world.hud.refresh_objective()

## A big top, folded since '69: from her shoulders to his hands, and one of its rope ends on the floor.
func _canvas(n: Bit, b, p) -> void:
	if not is_instance_valid(b):
		return
	var from: Vector2 = b.position - n.position + Vector2(26 * -b.facing, -60)
	var to: Vector2 = (p.position - n.position + Vector2(0, -52)) if p != null else b.position - n.position + Vector2(38 * b.facing, -34)
	if SpriteLib.has_thing("canvas_roll"):
		var tail := from + Vector2(5.0 * signf(to.x - from.x), 9.0)
		var out := -signf(to.x - from.x)
		var rope := PackedVector2Array()
		for i in 19:
			rope.append(tail.bezier_interpolate(Vector2(tail.x + out * 13, tail.y * 0.35), Vector2(tail.x + out * 6, 3), Vector2(tail.x + out * 38, 3), i / 18.0))
		n.draw_polyline(rope, INK, 3.2, true)
		n.draw_polyline(rope, Color("b8935a"), 1.8, true)
		n.draw_set_transform((from + to) * 0.5, (to - from).angle() if to.x > from.x else (from - to).angle(), Vector2(clampf((from.distance_to(to) + 14.0) / 84.0, 0.7, 1.3), 1.0))
		SpriteLib.draw_thing(n, "canvas_roll", 0 if p != null else 1)
		n.draw_set_transform(Vector2.ZERO)
		return
	var top: Array = []
	var low: Array = []
	for i in 13:
		var k := i / 12.0
		var at := from.lerp(to, k) + Vector2(0, sin(k * PI) * (9.0 if p != null else -10.0))
		var fat := 10.0 + 5.0 * sin(k * PI) + (1.6 if i % 2 == 0 else 0.0)
		top.append(at + Vector2(0, -fat))
		low.append(at + Vector2(0, fat * 0.8))
	n.draw_polyline(PackedVector2Array(top), INK, 2.6)
	n.draw_polyline(PackedVector2Array(low), INK, 2.6)
	for i in 12:
		n.draw_colored_polygon(PackedVector2Array([top[i], top[i + 1], low[i + 1], low[i]]), Color("c23a40") if i % 2 == 0 else Color("f0dfbc"))
	for i in 12:
		n.draw_line((top[i] as Vector2).lerp(low[i], 0.62), (top[i + 1] as Vector2).lerp(low[i + 1], 0.62), Color(0.2, 0.08, 0.16, 0.35), 1.6)
	var back := -signf(to.x - from.x)
	n.draw_polyline(PackedVector2Array([low[0], low[0] + Vector2(back * 7, 22), low[0] + Vector2(back * 10, 46), Vector2(low[0].x + back * 24, 1), Vector2(low[0].x + back * 38, 3)]), Color("b8935a"), 1.8)

## Otis kneels at the edge of the platform with a hand on the rail. It hums, and no train is on it.
func talk_otis(room, _npc) -> bool:
	if room.room_id != "ul_station" or not GameState.check("act4_done & ah:list & quest:train4=done & !ah:card") or not quiet(room):
		return await _news(room, "otis")
	await ah_card(room)
	return true

func talk_mara(room, _npc) -> bool:
	return await _news(room, "mara")

func talk_teddy(room, _npc) -> bool:
	return await _news(room, "teddy")

## Some have a trade and come to the point at once: they would never get to what is new in town. They say it first, each thing once,
## and then ask what they always ask (so this is always false).
func _news(room, id: String) -> bool:
	for row in Content.npc_talk.get(id, []):
		if str(row.say).begins_with("ah_") and GameState.check(str(row.get("if", ""))):
			var told: Array = book().get("told", [])
			if not row.say in told:
				told.append(row.say)
				book()["told"] = told
				await say(room, str(row.say))
			break
	return false

func ah_card(room) -> void:
	book()["card"] = 1
	Story._note("ah_line")
	save()
	_open(room, 462.0)
	var p: Player = room.player
	var o := person(room, "otis", Vector2(424, 226), {"facing": 1})
	room.act(o, "feel", 1)
	_bit(room, Vector2(500, 230), _bucket, {"live": true})
	await _go(room, p, Vector2(476, 228), 85.0)
	_hum(room)
	await _rest(room, 0.6)
	if valid(room):
		room.act(p, "feel", -1)
	await _talk(room, "ah_card", {2: func(): room.act(o, "feel", 1), 4: func(): room.act(o, "one_knee", 1),
		5: func(): room.act(p, "one_knee", -1), 6: func(): room.act(o, "feel", 1), 7: func(): room.act(o, "one_knee", 1)})
	_humming = false
	if not valid(room):
		return
	_done()
	_stands(o, Vector2(430, 232), 1)
	close(room)
	world.hud.refresh_objective()

var _humming := false

## So low that a small loudspeaker hardly has it: the water in the bucket shows it too.
func _hum(room) -> void:
	_humming = true
	while valid(room) and _humming:
		Audio.sfx("water_low", -6.0, 0.0, 0.5)
		await wait(room, 2.0)

func _bucket(n: Bit) -> void:
	if not SpriteLib.draw_thing(n, "bucket", 0):
		n.draw_colored_polygon(PackedVector2Array([Vector2(-9, -15), Vector2(9, -15), Vector2(7, 0), Vector2(-7, 0)]), INK)
		n.draw_colored_polygon(PackedVector2Array([Vector2(-7.6, -14), Vector2(7.6, -14), Vector2(5.8, -1), Vector2(-5.8, -1)]), Color("7c8690"))
	n.draw_set_transform(Vector2(0, -14), 0.0, Vector2(1.0, 0.34))
	n.draw_circle(Vector2.ZERO, 7.0, Color("23424c"))
	for i in 2:
		var k := fmod(n.t + i * 0.5, 1.0)
		n.draw_arc(Vector2.ZERO, 0.6 + 6.0 * k, 0.0, TAU, 20, Color(0.75, 0.95, 0.95, 0.9 * (1.0 - k)), 1.3)
	n.draw_set_transform(Vector2.ZERO)

# ---------------------------------------------------------------- 2. off the air
## Ten times two people who work nights and live over the shop. Each is over in fifteen seconds. The place in the book first; then the red
## lamp goes out, a long record runs, and nobody listens.
func _off(room, no: int) -> void:
	book()["off"] = 10 if no == 9 and int(book().get("roof", 0)) > 0 else no      # (nobody practises a question that has been asked)
	book()["off_at"] = _deeds()
	save()
	_open(room, 226.0 if room.room_id == "int_records" else 344.0)
	room.vis.show_state("on_air", false)
	_customer_leaves(room)
	music("late_piano", 1.2)

## The man at the listening post has gone home: the two are alone, until the next visit.
func _customer_leaves(room) -> void:
	if room.vis.life == null:
		return
	for r in room.vis.life.reels:
		if is_instance_valid(r.spr) and r.spr.texture != null and "an_listener.webp" in r.spr.texture.resource_path:
			r.spr.visible = false

## The last state of every one of them, also after SKIP: she is at her lights or behind the counter, he stands on his own feet.
func _off_end(room, she: Vector2 = BOOTH, he: Vector2 = Vector2.INF, board: bool = false) -> void:
	_done()
	if not valid(room):
		return
	var p: Player = room.player
	if he != Vector2.INF:
		p.position = he
	p.scripted_anim = ""
	_tess_stays(room, UPSTAIRS if room.room_id == "oq_roof" else she)
	if room.room_id == "int_records":
		_furnish(room)
	room.vis.show_state("on_air", GameState.check("gate:calls"))
	close(room)
	if After.job == null:
		music()
		if board and After.parts.calls.board.closed() == "":      # she has turned back to her lights: three of them blink
			After.parts.calls.open_board()

## Both stand where they talk: she at her microphone, he in the door of the booth; on the roof beside the mast.
func _at_the_booth(room) -> NPC:
	var up: bool = room.room_id == "oq_roof"
	var t := _tess(room, UPSTAIRS if up else BOOTH, -1)
	room.act(t, "headphones", -1)
	return t

func _door(room) -> Vector2:
	return UPSTAIRS + Vector2(50, 2) if room.room_id == "oq_roof" else DOOR

## He is out of breath and tries not to be.
func ah_off1(room) -> void:
	_off(room, 1)
	var p: Player = room.player
	var t := _at_the_booth(room)
	await _go(room, p, _door(room), 150.0, "run")
	if valid(room):
		room.act(p, "one_knee", -1)
		await _rest(room, 0.9)
	if valid(room):
		room.act(p, "lean" if room.room_id == "int_records" else "pockets", -1)
	var on: bool = await _talk(room, "ah_off1", {0: func(): room.act(t, "", 1), 1: func(): room.act(p, "", -1), 2: func(): room.act(t, "headphones", 1),
		3: func(): room.act(p, "laugh", -1)})
	if on:
		await _rest(room, 0.5)
	_off_end(room, BOOTH, Vector2.INF, true)

## It is nothing. It is nothing all over her request cards.
func ah_off2(room) -> void:
	_off(room, 2)
	book()["bandage"] = 2
	var up: bool = room.room_id == "oq_roof"
	var seat: Vector2 = Story.ROOF_CHAIRS[1] if up else ARMCHAIR
	if valid(room):
		_look(room, seat.x + 8.0)
	var p: Player = room.player
	p.position = seat
	room.act(p, "hold_still", 1)
	var t := _tess(room, seat + Vector2(25, 2), -1)
	room.act(t, "tend", -1)
	_bit(room, seat + Vector2(47, 7), func(n):             # the tin stands open on the floor, behind her feet
		n.draw_set_transform(Vector2(0, -1), 0.0, Vector2(1.0, 0.28))
		n.draw_circle(Vector2.ZERO, 9.5, Color(0.05, 0.02, 0.08, 0.3))
		n.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE * 0.82)
		if not SpriteLib.draw_thing(n, "aid_tin"):
			_icon(n, "bandage", Vector2(0, -7), 15.0), {"own_light": not up and SpriteLib.has_thing("aid_tin")})
	await _rest(room, 0.5)
	var on: bool = await _talk(room, "ah_off2", {2: func(): room.act(t, "tend", -1); _bandage(room)})
	if on:
		await _rest(room, 0.5)
		if valid(room):
			room.act(t, "hold_hand", -1)             # up again, and she has not let go of the hand yet
			room.act(p, "hold_hand", 1)
			var to := Vector2(seat.x, room.walk_top + 6.0)
			create_tween().tween_property(p, "position", to, 0.18)
			create_tween().tween_property(t, "position", to + Vector2(21, 0), 0.18)
		await _rest(room, 1.0)
	_off_end(room, BOOTH, Vector2(seat.x, room.walk_top + 6.0) if valid(room) else Vector2.INF)

## A strip of white round the hand he hits with.
func _bandage(room) -> void:
	for c in room.world_node.get_children():
		if c is Bit and c.has_meta("bandage"):
			return
	var b := _bit(room, room.player.position, func(n):
		var h: Vector2 = n.at_hand()
		var pose := str(n.hand.scripted_anim)
		var out := Vector2(0.76, 0.65) if pose.begins_with("hold_hand") else (Vector2(1, 0.1) if pose.begins_with("hold_") else Vector2(0.2, 1))
		var k := 0.74 if pose.begins_with("hold_hand") else 1.0                   # his hand in hers: only what looks out between the fingers and the cuff
		n.draw_set_transform(h - out * 0.9, out.angle(), Vector2(0.86, 1.0) * k)      # round the palm; his fingers look out of it
		n.draw_circle(Vector2.ZERO, 3.3, INK)
		n.draw_circle(Vector2.ZERO, 2.7, Color("f6f0e4"))
		for x in [-0.9, 0.8]:
			n.draw_line(Vector2(x - 0.5, -2.2), Vector2(x + 0.3, 2.2), Color("c2b49e"), 0.6)
		n.draw_set_transform(Vector2.ZERO), {"on": room.player, "stay": true})
	b.set_meta("bandage", true)

## His bag has stood by the street door since the ending. It is packed.
const BAG := Vector2(118, 228)
const HOOK := Vector2(560, 132)
func ah_off3(room) -> void:
	_off(room, 2)                                    # (the bag still stands there)
	_furnish(room)
	book()["off"] = 3
	save()
	var p: Player = room.player
	_look(room, 176.0)
	var t := _tess(room, Vector2(138, 243), 1)
	room.act(t, "stand", 1)
	await _go(room, p, Vector2(196, 250), 85.0)
	face(p, -1)
	var on: bool = await _talk(room, "ah_off3", {2: func(): face(t, -1), 3: func(): room.act(p, "shy", -1), 4: func(): face(t, 1), 5: func(): room.act(p, "", -1),
		6: func(): room.act(t, "laugh", 1)})
	if on:
		await _rest(room, 0.4)
		await _go(room, p, BAG + Vector2(22, 8), 80.0)
		if valid(room):
			room.act(t, "", 1)
			t.position = Vector2(170, 243)
			room.act(p, "pickup", -1)
		await _rest(room, 0.4)
		if valid(room):
			_furnish(room, true)
			_bit(room, p.position, func(n): _icon(n, "satchel", n.at_hand() + Vector2(1, 15), 19.0), {"on": p})
			Audio.sfx("cloth", -6.0)
			_look(room, 480.0)
		await _go(room, p, Vector2(HOOK.x - 4.0, 236), 150.0)
		if valid(room):
			_drop_bits()
			_furnish(room)
			Audio.sfx("lock_click", -5.0)            # the hook
		await _rest(room, 0.9)
	_off_end(room, BOOTH)

## The things that have come to stay: the bag at the door or on its hook, and a white feather on the counter.
func _furnish(room, between: bool = false) -> void:
	for c in room.world_node.get_children():
		if c is Bit and c.has_meta("furniture"):
			c.free()
	if GameState.check("gate:calls"):
		_bit(room, Vector2(221, 200), _photograph, {"stay": true, "own_light": true}).set_meta("furniture", true)
	if not has("act4_done"):
		return
	var no := int(book().get("off", 0))
	room.vis.show_state("bag_door", no < 3 and not between, true)
	room.vis.show_state("bag_hook", no >= 3 and not between, true)
	room.vis.show_state("feather", no >= 8)

## 1959, pinned to the pane of the booth: Rosie in front, five men in white jackets behind her.
func _photograph(n: CanvasItem) -> void:
	if SpriteLib.draw_thing(n, "photo_1959", 0, Vector2(0, -22)):
		return
	n.draw_set_transform(Vector2(0, -22), -0.05, Vector2.ONE)
	n.draw_rect(Rect2(-8, -6, 16, 12), INK)
	n.draw_rect(Rect2(-7.3, -5.3, 14.6, 10.6), Color("efe3c6"))
	n.draw_rect(Rect2(-6.3, -4.3, 12.6, 7.8), Color("6d5344"))
	for i in 5:
		var x := -4.8 + i * 2.4
		n.draw_rect(Rect2(x - 0.8, -0.8, 1.7, 3.2), Color("f3ead6"))
		n.draw_circle(Vector2(x, -1.7 + (0.5 if i == 3 else 0.0)), 0.8, Color("c79a78"))      # one of them looks down
	n.draw_rect(Rect2(-0.8, 0.2, 1.8, 3.2), Color("a8323e"))
	n.draw_circle(Vector2(0.1, -0.4), 0.9, Color("d8ab86"))
	n.draw_circle(Vector2(0, -5.6), 0.9, Color("d8a84a"))
	n.draw_set_transform(Vector2.ZERO)

func _feather(n: CanvasItem, at: Vector2, turn: float) -> void:
	n.draw_set_transform(at, turn, Vector2.ONE)
	if SpriteLib.draw_thing(n, "white_feather"):
		n.draw_set_transform(Vector2.ZERO)
		return
	n.draw_colored_polygon(PackedVector2Array([Vector2(-8, 0), Vector2(-3, -3), Vector2(5, -2.4), Vector2(9, 0), Vector2(4, 1.8), Vector2(-3, 2)]), INK)
	n.draw_colored_polygon(PackedVector2Array([Vector2(-7, 0), Vector2(-3, -2.2), Vector2(4.6, -1.6), Vector2(8, 0), Vector2(4, 1.1), Vector2(-3, 1.2)]), Color("fbf7ee"))
	n.draw_line(Vector2(-10, 0.6), Vector2(6, -0.2), Color("b9b2a8"), 0.7)
	n.draw_set_transform(Vector2.ZERO)

## The only one by day. He comes home, she gets up, and a telegram has been read twice.
func ah_off4(room) -> void:
	_off(room, 4)
	_bit(room, Vector2(0, 343), _daylight, {"add": true})
	_look(room, 500.0)
	var p: Player = room.player
	var t := _tess(room, Vector2(586, 226), -1)
	_bit(room, t.position, func(n): _paper(n, n.at_hand() + Vector2(2, -2), Vector2(8, 10)), {"on": t, "own_light": true})
	p.position = Vector2(330, 286)
	_go(room, t, Vector2(552, 242), 34.0)
	await _go(room, p, Vector2(476, 248), 85.0)
	face(p, 1)
	var on: bool = await _talk(room, "ah_off4", {0: func(): room.act(t, "", -1), 2: func(): room.act(t, "offer", -1), 3: func(): room.act(t, "", -1),
		4: func(): room.act(p, "shy", 1), 5: func(): room.act(t, "shy", -1)})
	if on:
		await _rest(room, 0.4)
		await _go(room, t, Vector2(500, 248), 60.0)
		if valid(room):                              # past him, to the coffee; two fingers on his sleeve on the way
			room.act(t, "hold_sleeve", -1)
			room.act(p, "", 1)
		await _rest(room, 1.0)
	_off_end(room, COUNTER)

## The night is over: the sky stands in the street window, and its light lies across the floor as far as the counter.
func _daylight(n: CanvasItem) -> void:
	n.draw_rect(Rect2(0, -371, 640, 416), Color(0.95, 0.76, 0.56, 0.17))
	n.draw_rect(Rect2(16, -297, 104, 78), Color(1.0, 0.82, 0.60, 0.42))
	for i in 2:
		var x := 18.0 + i * 52.0
		n.draw_colored_polygon(PackedVector2Array([Vector2(x, -220), Vector2(x + 48, -220), Vector2(x + 250, -26), Vector2(x + 168, -26)]), Color(1.0, 0.80, 0.50, 0.09))
		n.draw_colored_polygon(PackedVector2Array([Vector2(x + 126, -84), Vector2(x + 196, -84), Vector2(x + 250, -26), Vector2(x + 168, -26)]), Color(1.0, 0.80, 0.50, 0.11))

## He owns one record.
func ah_off5(room) -> void:
	_off(room, 5)
	var p: Player = room.player
	_look(room, 420.0)
	var t := _tess(room, COUNTER, 1)
	room.act(t, "lean_on", 1)
	await _go(room, p, Vector2(430, 274), 95.0)
	if not valid(room):
		return
	room.act(p, "offer", -1)
	Audio.sfx("paper_slide", -5.0)
	var disc := _bit(room, Vector2(406, 263), func(n): _icon(n, "the_record", Vector2(0, -23), 17.0))
	await _rest(room, 0.4)
	var on: bool = await _talk(room, "ah_off5", {0: func(): room.act(p, "", -1), 1: func(): room.act(t, "", 1), 4: func(): room.act(p, "pockets", -1),
		5: func(): room.act(t, "offer", 1)})
	if on and valid(room):
		if is_instance_valid(disc):
			disc.queue_free()
		_bit(room, t.position, func(n): _icon(n, "the_record", n.at_hand() + Vector2(2, 7), 15.0), {"on": t})
		_look(room, 480.0)
		_go(room, p, Vector2(544, 262), 110.0)
		await _go(room, t, Vector2(504, 246), 90.0)
		if valid(room):
			_drop_bits()
			Audio.play_music("polka", 0.05)
			room.act(t, "look_up", 1)
			room.act(p, "pockets", -1)
		await _rest(room, 2.6)
		if valid(room):
			room.act(t, "", 1)
			face(p, -1)
		await _rest(room, 1.8)
		on = await _talk(room, "ah_off5_b", {0: func(): room.act(t, "laugh", 1); room.act(p, "laugh", -1)})
		if on:
			_bit(room, t.position, func(n): _icon(n, "the_record", n.at_hand() + Vector2(2, 7), 15.0), {"on": t})
			await _go(room, t, UNCLES, 95.0)
			if valid(room):                          # U is on the second shelf from the bottom, as high as she can reach
				room.act(t, "point_up", -1)
				Audio.sfx("paper_slide", -8.0)
			await _rest(room, 0.9)
	_off_end(room, COUNTER)

const UNCLES := Vector2(394, 238)

## Ninety seconds of trumpet, and she looks at the clock.
func ah_off6(room) -> void:
	_off(room, 6)
	var p: Player = room.player
	var t := _at_the_booth(room)
	await _go(room, p, DOOR, 85.0)
	if valid(room):
		room.act(p, "lean", -1)
	var on: bool = await _talk(room, "ah_off6", {0: func(): room.act(t, "look_up", 1), 1: func(): room.act(p, "lean", -1), 2: func(): room.act(t, "", -1),
		3: func(): room.act(p, "", -1), 4: func(): room.act(t, "headphones", 1)})
	if on:
		await _rest(room, 0.5)
		if valid(room):                              # the red light comes on, and there is one
			room.vis.show_state("on_air", true)
			Audio.sfx("click", -6.0)
			room.act(t, "headphones", -1)
			room.act(p, "lean", -1)
		await _rest(room, 1.6)
	_off_end(room, BOOTH, Vector2.INF, true)

## Somebody has asked for Rosie. They look for the record, and nobody says anything.
func ah_off7(room) -> void:
	_off(room, 7)
	var p: Player = room.player
	var t := _at_the_booth(room)
	room.act(t, "", -1)
	_bit(room, t.position, func(n): _paper(n, n.at_hand() + Vector2(2, -2), Vector2(9, 7)), {"on": t, "own_light": true})
	await _go(room, p, DOOR, 85.0)
	face(p, -1)
	var on: bool = await _talk(room, "ah_off7", {0: func(): room.act(t, "offer", 1), 2: func(): room.act(t, "", -1), 4: func(): room.act(t, "", 1),
		5: func(): p.position.x = DOOR.x - 8.0})
	if on and valid(room):
		_drop_bits()
		_look(room, 306.0)
		_go(room, p, Vector2(327, 243), 75.0)
		await _go(room, t, Vector2(285, 243), 75.0)
		if valid(room):
			p.position = Vector2(327, 243)
			_bit(room, Vector2(307, 242), func(n): SpriteLib.draw_thing(n, "record_box", 1), {"own_light": true})      # N to Z: T, for trumpet
			room.act(t, "tend", 1)
			room.act(p, "kneel", -1)
			Audio.sfx("paper_slide", -12.0)
		await _rest(room, 3.0)
	_off_end(room, BOOTH, Vector2(320, 250) if on else Vector2.INF)

## The window over the shop has stuck since she was four. They are not fighting.
func ah_off8(room) -> void:
	_off(room, 7)
	_furnish(room)
	book()["off"] = 8
	save()
	var p: Player = room.player
	_look(room, 540.0)
	var t := _tess(room, Vector2(576, 238), -1)
	room.act(t, "bat", -1)
	await _go(room, p, Vector2(522, 242), 130.0)
	face(p, 1)
	if valid(room):
		Audio.sfx("gulls", -6.0)
		room.act(p, "look_up", 1)
	await _rest(room, 0.8)
	if valid(room):
		Audio.sfx("plates", -4.0)
		room.shake(3)
	await _rest(room, 0.7)
	var pad := func():
		room.act(t, "write", 1)
	var on: bool = await _talk(room, "ah_off8", {0: func(): room.act(p, "", 1), 3: func(): room.act(p, "pockets", 1), 5: pad, 6: func(): room.act(t, "write", -1),
		7: func(): room.act(p, "laugh", 1), 8: func(): room.act(t, "laugh", -1)})
	if on and valid(room):
		_bit(room, Vector2(549, 262), func(n):         # it comes down between them, from side to side
			var k := minf(n.t / 2.2, 1.0)
			_feather(n, Vector2(sin(n.t * 3.2) * 11.0 * (1.0 - k * 0.6), lerpf(-120.0, -4.0, k)), sin(n.t * 3.2) * 0.5), {"live": true, "own_light": true})
		await _rest(room, 0.5)
		if valid(room):
			room.act(t, "look_up", -1)
			room.act(p, "look_up", 1)
		await _rest(room, 2.2)
	_off_end(room, BOOTH)

## The 6:15 goes by, and he does not look.
func ah_off9(room) -> void:
	_off(room, 9)
	var p: Player = room.player
	_look(room, 190.0, 1.4)
	var t := _tess(room, Vector2(202, 240), -1)
	p.position = Vector2(112, 238)
	room.act(p, "lean_on", -1)
	room.act(t, "stand", -1)
	await _rest(room, 0.4)
	if valid(room):
		Audio.sfx("bus_arrive", -8.0)
		_bit(room, Vector2(0, 201), _bus_light, {"add": true, "live": true})
	await _rest(room, 1.7)
	if valid(room):
		Audio.sfx("bus_door", -10.0)
	await _rest(room, 0.8)
	if valid(room):
		Audio.sfx("bus_leave", -9.0)
	await _rest(room, 1.5)
	var on: bool = await _talk(room, "ah_off9", {1: func(): room.act(p, "", 1), 3: func(): room.act(p, "lean_on", -1), 4: func(): room.act(t, "shy", -1),
		5: func(): room.act(p, "lean_on", -1)})
	if on:
		await _go(room, t, Vector2(140, 240), 50.0)      # she comes and helps him look through J
		if valid(room):
			room.act(t, "lean_on", -1)
		await _rest(room, 1.4)
	_off_end(room, BOOTH)

## The windows of a bus, thrown on the wall: they come in with it, stand while it stands, and go with it.
func _bus_light(n: Bit) -> void:
	var s: float = n.t
	var x := 60.0 + 200.0 * (1.0 - pow(1.0 - minf(s / 1.6, 1.0), 2.0)) + (460.0 * pow(maxf(s - 2.6, 0.0) / 1.4, 2.0))
	for i in 4:
		var at := x - i * 52.0
		if at > -40.0 and at < 640.0:
			n.draw_colored_polygon(PackedVector2Array([Vector2(at, -118), Vector2(at + 34, -118), Vector2(at + 44, -6), Vector2(at + 10, -6)]), Color(1.0, 0.80, 0.48, 0.17))

## A microphone that is not plugged in, and somebody who is never early.
func ah_off10(room) -> void:
	_off(room, 10)
	var p: Player = room.player
	var t := _tess(room, BOOTH, -1)
	var cards := [true]
	_bit(room, t.position, func(n):
		var h: Vector2 = n.at_hand() if cards[0] else Vector2(-7, -22)
		_paper(n, h + Vector2(1, -5), Vector2(9, 7), 2), {"on": t, "own_light": true})
	_bit(room, BOOTH + Vector2(0, 6), _microphone, {"own_light": true})
	room.vis.show_state("mic_plug", false, true)          # there is only one of them
	p.position = Vector2(300, 262)
	room.act(t, "talk", -1)
	_go(room, p, DOOR + Vector2(10, 4), 40.0)
	await _rest(room, 0.7)
	var turned := func():
		cards[0] = false
		room.act(t, "", 1)
		Audio.sfx("paper", -8.0)
	var on: bool = await _talk(room, "ah_off10", {0: func(): room.act(t, "talk", -1), 1: turned, 3: func(): face(t, 1), 5: func(): face(t, -1),
		6: func(): room.act(p, "pockets", -1), 7: func(): room.act(t, "headphones", -1)})
	if on:
		await _rest(room, 0.9)
	_off_end(room, BOOTH, Vector2.INF, true)

## It stands before her, and its cable ends on the floor, right at his feet.
func _microphone(n: Bit) -> void:
	if SpriteLib.draw_thing(n, "mic_stand"):
		return
	var foot := Vector2(-17, 0)
	n.draw_polyline(PackedVector2Array([foot + Vector2(0, -2), foot + Vector2(8, 5), Vector2(8, 7), Vector2(24, 4), Vector2(38, 8), Vector2(45, 7)]), INK, 1.6)
	n.draw_rect(Rect2(45, 4.6, 7, 4.8), INK)
	n.draw_rect(Rect2(46, 5.6, 5, 2.8), Color("d8cfc0"))
	n.draw_line(Vector2(52, 6), Vector2(55, 6), Color("d8b060"), 1.0)
	n.draw_line(Vector2(52, 8), Vector2(55, 8), Color("d8b060"), 1.0)
	n.draw_rect(Rect2(foot + Vector2(-6, -2), Vector2(12, 3)), INK)
	n.draw_line(foot, foot + Vector2(0, -36), INK, 2.0)
	n.draw_circle(foot + Vector2(1, -39), 4.2, INK)
	n.draw_circle(foot + Vector2(1, -39), 3.2, Color("9aa0ac"))
	n.draw_line(foot + Vector2(-2, -39), foot + Vector2(4, -39), INK, 0.7)

# ---------------------------------------------------------------- 3. twenty-five, fifty, seventy-five
## A third of a sandwich, and a city with twenty-five lights in it.
func ah_m25(room) -> void:
	book()["m25"] = 1
	save()
	_open(room, 346.0, 1.3, 176.0)
	music("late_piano", 1.2)
	var p: Player = room.player
	var city := CityLights.on(room)
	if city != null:
		var burning: Dictionary = After.lamps.burning()
		city.hold(str(burning.find_key(burning.values().max())), 250.0, 420.0)      # the last one is still dark
	var t := _tess(room, Story.ROOF_CHAIRS[0], 1)
	room.act(t, "sit", 1)
	var plate := _bit(room, Vector2(346, 215), Callable(), {"own_light": true})
	var his := [false]
	plate.paint = func(n):
		SpriteLib.draw_thing(n, "plate_roof", 0, Vector2(0, -11))
		for i in 3:
			_sandwich(n, Vector2(-7 + i * 7, -13) if i < 2 or not his[0] else Vector2(12, -17), i)
	p.position = Vector2(240, 268)
	_bit(room, p.position, func(n): SpriteLib.draw_thing(n, "paper_cup", 0, n.at_hand() + Vector2(1, 33)), {"on": p})
	await _go(room, p, Vector2(366, 264), 90.0)
	if valid(room):
		p.position = Story.ROOF_CHAIRS[1]
		room.act(p, "sit", -1)
	await _rest(room, 0.8)
	if valid(room):
		his[0] = true
		plate.queue_redraw()
		Audio.sfx("paper", -10.0)
	await _rest(room, 0.7)
	var on: bool = await _talk(room, "ah_m25_1")
	if valid(room):
		room.act(t, "sit", 1)
		if on:
			await _rest(room, 0.7)
		if is_instance_valid(city):
			city.light_up()
		if on:
			await _rest(room, 1.0)
			if valid(room):
				Audio.sfx("lamp_on", -14.0, 0.0)      # light is faster than a buzz
			await _rest(room, 0.9)
			on = await _talk(room, "ah_m25_2")
			if on:
				await _rest(room, 4.0)
	if not valid(room):
		return
	# from here on he has the stick; whoever leaves it alone goes on sitting with her
	Story.busy = false
	room.release_camera()
	room.set_cutscene(false)
	room.act(t, "sit", 1)
	room.act(p, "sit", -1)
	p.control_enabled = false
	music()
	await until(room, func(): return not world.dialogue_active() and not Story.busy and _wants_up())
	if valid(room):
		_done()
		room.act(p, "")
		p.position = Vector2(Story.ROOF_CHAIRS[1].x, room.walk_top + 4.0)
		room._player_control()

func _wants_up() -> bool:
	return ["move_left", "move_right", "move_up", "move_down", "punch", "kick", "jump", "guard", "interact"].any(func(a): return Input.is_action_pressed(a))

func _sandwich(n: CanvasItem, at: Vector2, i: int) -> void:
	if SpriteLib.draw_thing(n, "third_sandwich", i, at + Vector2(0, 1)):
		return
	n.draw_rect(Rect2(at + Vector2(-3, -6), Vector2(6, 7)), INK)
	for row in [[-5.2, 1.6, "e8bd78"], [-3.6, 1.0, "7fae52"], [-2.6, 1.2, "c8503c"], [-1.4, 1.6, "e8bd78"]]:
		n.draw_rect(Rect2(at.x - 2.3 + 0.2 * i, at.y + float(row[0]), 4.4, float(row[1])), Color(str(row[2])))

## Dot has been to see somebody, and somebody has asked for seconds.
func ah_m50(room) -> void:
	book()["m50"] = 1
	GameState.give_key("lamp_key")
	After.lamps.give_key()
	save()
	_open(room, 366.0, 1.5, 232.0)
	var p: Player = room.player
	var dot := person(room, "dot", Vector2(380, 246), {"facing": -1})
	dot.apply_sheet(SpriteLib.character("dot_coat"))      # she has only just come from the bus
	_bit(room, Vector2(424, 263), func(n): _icon(n, "egg_basket", Vector2(0, -23), 24.0))
	await _go(room, p, Vector2(334, 284), 100.0)
	face(p, 1)
	var key: Array = []
	var plate := func():
		room.act(dot, "offer", -1)
		key.append(_bit(room, dot.position, func(n): _icon(n, "gate_key", Vector2(12, -17), 14.0), {"on": dot}))
		Audio.sfx("plates", -10.0)
	var taken := func():
		for b in key:
			if is_instance_valid(b):
				b.queue_free()
		room.act(dot, "", -1)
		Audio.sfx("pickup", -6.0)
	var on: bool = await _talk(room, "ah_m50", {1: plate, 2: func(): room.act(dot, "offer", -1), 3: taken, 4: func(): room.act(p, "look_up", 1), 5: func(): room.act(p, "", 1),
		6: func(): room.act(dot, "", 1), 7: func(): face(dot, -1)})
	if on:
		await _rest(room, 0.5)
	if valid(room):
		_done()
		_stands(dot, Vector2(380, 246), 1)
		close(room)

## Three people who were not talking about anything.
func ah_m75(room) -> void:
	book()["m75"] = 1
	save()
	_open(room, 296.0, 1.5, 232.0)
	var p: Player = room.player
	var dot := person(room, "dot", Vector2(380, 246), {"facing": -1})
	var eli := person(room, "eli", Vector2(300, 276), {"facing": 1})
	var price := person(room, "price", Vector2(336, 274), {"facing": -1})
	room.act(eli, "talk", 1)
	room.act(price, "notebook", -1)
	await _go(room, p, Vector2(228, 278), 90.0)
	if valid(room):
		for n in [eli, price, dot]:
			n.scripted_anim = ""
			n.facing = -1
			room.call_out(n, "...", 1.5)
		await _rest(room, 1.5)
	var on: bool = await _talk(room, "ah_m75", {1: func(): room.act(eli, "cower", -1), 2: func(): room.act(eli, "", -1), 3: func(): face(price, 1),
		4: func(): face(price, -1), 5: func(): face(price, 1), 6: func(): face(price, -1)})
	if on:
		_go(room, eli, Vector2(150, 330), 120.0)
		room.act(price, "wave", -1)              # after him, very friendly
		await _rest(room, 1.1)
	if valid(room):
		_done()
		_stands(eli, Vector2(150, 262), 1)
		_stands(price, Vector2(600, 258), -1)
		_stands(dot, Vector2(380, 246), 1)
		p.scripted_anim = ""
		close(room)

# ---------------------------------------------------------------- 5. New Game+
## The city says nothing about it before the second ending. Only Dot, once in a run: there are more lamps out there than she remembers.
func talk_dot(room, _npc) -> bool:
	if GameState.ng_cycle > 0 and GameState.check("lamps>=1 & !act4_done & !dot_counted") and room.room_id == "int_diner":
		flag("dot_counted")
		await say(room, "ah_ng_dot")
	return false                         # and then she asks what he wants, as always
